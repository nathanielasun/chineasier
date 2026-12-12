"""The gate's check of the tools of each language: `rust`, `web`, `pipeline` and `speech`.

Interface only: the bodies are written by the unit's builder.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from documents import Failure


@dataclass(frozen=True)
class Command:
    check: str  # "rust", "web", "pipeline" or "speech"
    words: tuple[str, ...]  # the command, word by word
    folder: str  # where it is run, from the top of the tree; "" is the top


def commands() -> list[Command]:
    """What `--checks` prints, in the order run."""
    raise NotImplementedError


def ready(root: Path) -> str | None:
    """Nothing when all is installed, else the reason."""
    raise NotImplementedError


def check(root: Path) -> list[Failure]:
    """Runs the commands."""
    raise NotImplementedError
