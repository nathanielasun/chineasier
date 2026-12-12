"""The gate's check of the licences of every dependency. Check name: `licences`.

Interface only: the bodies are written by the unit's builder.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from documents import Failure


@dataclass(frozen=True)
class Package:
    where: str  # "cargo", "app", "pipeline" or "speech"
    name: str
    version: str
    licence: str | None  # the SPDX expression it states, if it states one


@dataclass(frozen=True)
class Excepted:
    where: str
    name: str
    licence: str
    reason: str


def allows(expression: str, allowed: frozenset[str]) -> bool:
    raise NotImplementedError


def check_packages(
    packages: list[Package], allowed: frozenset[str], excepted: list[Excepted]
) -> list[Failure]:
    raise NotImplementedError


def packages(root: Path) -> list[Package]:
    raise NotImplementedError


def check(root: Path) -> list[Failure]:
    raise NotImplementedError
