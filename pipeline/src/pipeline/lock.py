"""The reader of the lock file, which pins every source and model file the pipeline reads.

The file holds two lists of tables, `[[source]]` and `[[model]]` (file 01 section 2.1).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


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
    raise NotImplementedError
