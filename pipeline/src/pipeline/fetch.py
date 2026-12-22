"""The command `fetch`: brings each source and model file the lock pins into its place.

This is the one module of the pipeline that may import a module of the network
(`tools/gate/network.py`).
"""

from __future__ import annotations

import contextlib
import datetime
import fcntl
import hashlib
import http.client
import os
import shutil
import urllib.request
from collections.abc import Iterator
from pathlib import Path
from typing import IO

from pipeline import lock

# What a server is told the caller is: a general word, which says nothing of this project.
_AGENT = "downloader"
# Seconds that a server may stay silent before the download counts as failed.
_SILENCE = 60.0
_BLOCK = 1 << 20
# The file in the archive's folder that a run holds its lock on. It is never deleted, since
# a run that locked a file of the same name made anew would not see this one's lock. No
# source's folder has its name, as no plain name begins with a full stop.
_RUN_LOCK = ".fetch.lock"


class FetchError(Exception):
    """`fetch` did not end with every entry pinned and kept. The message names the entry, or
    the entries that are not pinned yet."""


def fetch(lock_file: Path, archive: Path, models: Path) -> None:
    """Holds every entry of the lock to what is kept, and downloads what is not kept.

    A source is kept at `{archive}/{id}/{version}/{file}` and a model file at
    `{models}/{file}`. One line for each entry is printed on standard output, and for a new
    entry the two lines to write into it and the file's size. Raises `lock.LockError` where
    the lock is at fault, before anything is written or downloaded, and `FetchError`
    otherwise, and at once where another `fetch` is at work on the archive.
    """
    read = lock.read(lock_file)
    kept = [
        *(
            (entry, archive / entry.id / entry.version / entry.file)
            for entry in read.sources
        ),
        *((entry, models / entry.file) for entry in read.models),
    ]
    with _alone(archive):
        unpinned = []
        for number, (entry, place) in enumerate(kept):
            # A source's folder is this command's own. The models folder is shared.
            _put_aside(entry, place, own_folder=number < len(read.sources))
            _bring(entry, place)
            if entry.sha256 is None:
                unpinned.append(entry.id)
        if unpinned:
            raise FetchError(
                "not pinned yet, so write the lines printed above into the lock file: "
                + ", ".join(unpinned)
            )


@contextlib.contextmanager
def _alone(archive: Path) -> Iterator[None]:
    """Holds the run's lock on the archive, or raises `FetchError` at once where another
    run holds it. The system drops the lock when its holder ends, however it ends."""
    try:
        archive.mkdir(parents=True, exist_ok=True)
        held = (archive / _RUN_LOCK).open("a")
    except OSError as error:
        raise FetchError(f"the archive cannot be used: {error}") from error
    with held:
        try:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise FetchError(
                f"another fetch is at work on {archive}, so this one did nothing"
            ) from error
        except OSError as error:
            raise FetchError(f"the archive cannot be locked: {error}") from error
        yield


def _part(place: Path) -> Path:
    """The name a download for `place` is written under until it is whole and proven."""
    return place.with_name(f".{place.name}.part")


def _put_aside(entry: lock.Entry, place: Path, own_folder: bool) -> None:
    """Removes what a dead run left beside `place`: in a source's folder whatever is not
    the kept file, and in a folder shared with others the temporary name alone. Only one
    run is at work, so none of it is in use."""
    try:
        if not own_folder:
            _part(place).unlink(missing_ok=True)
        elif place.parent.is_dir():
            for other in place.parent.iterdir():
                # By the name and not the file: a second name of the kept file goes too,
                # and the kept file stays however the disk has its capitals.
                if other.name.casefold() == place.name.casefold():
                    continue
                if other.is_dir() and not other.is_symlink():
                    shutil.rmtree(other)
                else:
                    other.unlink()
    except OSError as error:
        raise FetchError(
            f"{entry.id}: what an earlier run left cannot be removed: {error}"
        ) from error


def _bring(entry: lock.Entry, place: Path) -> None:
    """Proves that the entry's file is kept at `place`, downloading it first if nothing is
    there, and says which of the two it was."""
    # A link that leads nowhere is something there too, and is not written over.
    there = os.path.lexists(place)
    if there:
        try:
            found = _checksum(place)
        except OSError as error:
            raise FetchError(
                f"{entry.id}: the kept file cannot be read: {error}"
            ) from error
        _hold(entry, found, "kept")
    else:
        found = _download(entry, place)
    print(f"{entry.id}: {'already there' if there else 'downloaded'}", flush=True)
    if entry.sha256 is None:
        print(f'sha256 = "{found}"')
        print(f'retrieved_on = "{datetime.date.today().isoformat()}"')
        # A server that gives no length and closes early cannot be told from a whole file,
        # so a person holds the size to a published one. A comment, if pasted with the rest.
        print(f"# size: {place.stat().st_size} bytes", flush=True)


def _hold(entry: lock.Entry, found: str, which: str) -> None:
    """Holds a checksum to the lock's, where the entry has one."""
    if entry.sha256 is not None and found != entry.sha256:
        raise FetchError(
            f"{entry.id}: the checksum of the {which} file differs from the lock's: "
            f"expected {entry.sha256}, found {found}"
        )


def _checksum(path: Path) -> str:
    with path.open("rb") as kept:
        return hashlib.file_digest(kept, "sha256").hexdigest()


def _download(entry: lock.Entry, place: Path) -> str:
    """Downloads into a file beside `place`, which is given the name of `place` only when
    it has come whole and with the lock's checksum. Returns the checksum."""
    part = _part(place)
    try:
        place.parent.mkdir(parents=True, exist_ok=True)
        try:
            with part.open("xb") as into:
                found = _receive(entry.url, into)
                into.flush()
                os.fsync(into.fileno())
            _hold(entry, found, "downloaded")
            # A link, unlike a renaming, fails where the name has been taken meanwhile.
            os.link(part, place)
        finally:
            part.unlink(missing_ok=True)
    except (OSError, http.client.HTTPException, ValueError) as error:
        raise FetchError(f"{entry.id}: the download failed: {error}") from error
    return found


class _Redirects(urllib.request.HTTPRedirectHandler):
    """Holds the address a server sends the download on to by the rule of the lock's."""

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: http.client.HTTPMessage,
        newurl: str,
    ) -> urllib.request.Request | None:
        if not lock.is_allowed_address(newurl):
            raise OSError(f"the server sends the download on to {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _receive(url: str, into: IO[bytes]) -> str:
    """Writes what `url` serves into `into` and returns its checksum."""
    opener = urllib.request.build_opener(_Redirects)
    request = urllib.request.Request(url, headers={"User-Agent": _AGENT})
    digest = hashlib.sha256()
    received = 0
    with opener.open(request, timeout=_SILENCE) as response:
        if response.status != 200:
            raise OSError(f"the server answers with status {response.status}")
        length = response.headers.get("Content-Length")
        while block := response.read(_BLOCK):
            into.write(block)
            digest.update(block)
            received += len(block)
    # A connection closed early ends the reading without an error of its own.
    if length is not None and received != int(length):
        raise OSError(f"only {received} of the {length} bytes came")
    return digest.hexdigest()
