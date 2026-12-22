"""The reader of the lock file, which pins every source and model file the pipeline reads.

The file holds two lists of tables, `[[source]]` and `[[model]]` (file 01 section 2.1).
"""

from __future__ import annotations

import datetime
import ipaddress
import re
import tomllib
from dataclasses import dataclass, fields
from pathlib import Path
from urllib.parse import urlsplit

# A name that can name a folder or a file and can never lead out of its place. None begins
# with a full stop, so that a temporary name that does is never an entry's own file.
_PLAIN = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9._-]*")
_CHECKSUM = re.compile(r"[0-9a-f]{64}")
_DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# The two fields that a new entry is written without (file 01 section 2.1).
_PINS = ("sha256", "retrieved_on")


@dataclass(frozen=True)
class Entry:
    """One table of the lock file, its fields under their own names.

    `sha256` and `retrieved_on` are None, both together, in a new entry that is not pinned
    yet.
    """

    id: str
    name: str
    version: str
    url: str
    file: str
    sha256: str | None
    licence: str
    retrieved_on: str | None


@dataclass(frozen=True)
class Lock:
    """The entries of a lock file, each list in the file's order."""

    sources: tuple[Entry, ...]
    models: tuple[Entry, ...]


class LockError(ValueError):
    """The lock file is at fault. The message names the entry, by its ID, and the field."""


def read(path: Path) -> Lock:
    """Reads the lock file at `path`, or raises `LockError`."""
    try:
        written = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise LockError(f"the lock file {path} cannot be read: {error}") from error
    for name in written:
        if name not in ("source", "model"):
            raise LockError(f"the lock file has {name!r}, which is no list of it")
    seen: set[str] = set()
    sources = _entries(written, "source", seen)
    models = _entries(written, "model", seen)
    # macOS's disk takes two names that differ only by capitals for one.
    files: set[str] = set()
    for model in models:
        if model.file.casefold() in files:
            raise LockError(f"{model.id}: field file names another model's file")
        files.add(model.file.casefold())
    return Lock(sources, models)


def is_allowed_address(url: str) -> bool:
    """Whether a download may be made from `url`: an `https:` address, or an `http:` one
    of a loopback host."""
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError:
        return False
    if not host:
        return False
    if parts.scheme == "https":
        return True
    if parts.scheme != "http":
        return False
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def _entries(
    written: dict[str, object], kind: str, seen: set[str]
) -> tuple[Entry, ...]:
    """The entries of one list, whose IDs are added to `seen`."""
    tables = written.get(kind, [])
    if not isinstance(tables, list):
        raise LockError(f"the lock file's {kind!r} is not a list of tables")
    entries = []
    for number, table in enumerate(tables, start=1):
        if not isinstance(table, dict):
            raise LockError(f"{kind} entry {number} is not a table")
        entry = _entry(f"{kind} entry {number}", table)
        if entry.id.casefold() in seen:
            raise LockError(f"{entry.id}: field id is that of an earlier entry")
        seen.add(entry.id.casefold())
        entries.append(entry)
    return tuple(entries)


def _entry(position: str, table: dict[str, object]) -> Entry:
    """One table as an entry. `position` names it where it has no ID to be named by."""
    if "id" not in table:
        raise LockError(f"{position}: field id is missing")
    ident = table["id"]
    if not isinstance(ident, str):
        raise LockError(f"{position} ({ident!r}): field id is not a text")
    if not _PLAIN.fullmatch(ident):
        raise LockError(f"{position}: field id is no plain name: {ident!r}")

    names = [field.name for field in fields(Entry)]
    for name in table:
        if name not in names:
            raise LockError(f"{ident}: field {name} is not one an entry has")
    new = not any(name in table for name in _PINS)
    texts: dict[str, str] = {}
    for name in names:
        if new and name in _PINS:
            continue
        if name not in table:
            raise LockError(f"{ident}: field {name} is missing")
        value = table[name]
        if not isinstance(value, str):
            raise LockError(f"{ident}: field {name} is not a text")
        texts[name] = value

    for name in ("name", "licence"):
        if not texts[name]:
            raise LockError(f"{ident}: field {name} is empty")
    version, file = texts["version"], texts["file"]
    for name in ("version", "file"):
        if not _PLAIN.fullmatch(texts[name]):
            raise LockError(f"{ident}: field {name} is no plain name: {texts[name]!r}")
    if not is_allowed_address(texts["url"]):
        raise LockError(f"{ident}: field url is no https: address: {texts['url']!r}")
    sha256, retrieved_on = texts.get("sha256"), texts.get("retrieved_on")
    if sha256 is not None and not _CHECKSUM.fullmatch(sha256):
        raise LockError(f"{ident}: field sha256 is not 64 small hexadecimal digits")
    if retrieved_on is not None and not _is_day(retrieved_on):
        raise LockError(f"{ident}: field retrieved_on is no day as YYYY-MM-DD")

    return Entry(
        id=ident,
        name=texts["name"],
        version=version,
        url=texts["url"],
        file=file,
        sha256=sha256,
        licence=texts["licence"],
        retrieved_on=retrieved_on,
    )


def _is_day(text: str) -> bool:
    if not _DAY.fullmatch(text):
        return False
    try:
        datetime.date.fromisoformat(text)
    except ValueError:
        return False
    return True
