"""The gate's check of what is kept out of git. Check name: `kept out`.

Interface only: the bodies are written by the unit's builder.
"""

from __future__ import annotations

from pathlib import Path

from documents import Failure


def check_tracked(paths: list[str]) -> list[Failure]:
    raise NotImplementedError


def check(root: Path) -> list[Failure]:
    raise NotImplementedError
