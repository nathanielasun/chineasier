"""The command `fetch`: brings each source and model file the lock pins into its place.

This is the one module of the pipeline that may import a module of the network
(`tools/gate/network.py`).
"""

from __future__ import annotations

from pathlib import Path


class FetchError(Exception):
    """`fetch` did not end with every entry pinned and kept. The message names the entry, or
    the entries that are not pinned yet."""


def fetch(lock_file: Path, archive: Path, models: Path) -> None:
    """Holds every entry of the lock to what is kept, and downloads what is not kept.

    A source is kept at `{archive}/{id}/{version}/{file}` and a model file at
    `{models}/{file}`. One line for each entry is printed on standard output, and for a new
    entry the two lines to write into it. Raises `lock.LockError` where the lock is at
    fault, before anything is downloaded, and `FetchError` otherwise.
    """
    raise NotImplementedError
