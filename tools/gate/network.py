"""The gate's check that the program uses no network. Check name: `network`.

Interface only: the bodies are written by the unit's builder.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from documents import Failure


def check_policy(path: str, policy: str) -> list[Failure]:
    raise NotImplementedError


def check_crates(names: list[str], excepted: Mapping[str, str]) -> list[Failure]:
    raise NotImplementedError


def check_python(path: str, text: str) -> list[Failure]:
    raise NotImplementedError


def check_addresses(path: str, text: str) -> list[Failure]:
    raise NotImplementedError


def check(root: Path) -> list[Failure]:
    raise NotImplementedError
