"""The shared names of file 00, in Python: the interface of unit 00.b with empty bodies.

The two copies of this file, in the pipeline and in the speech service, are held the same
by a test, and the crate `contracts` is its model. Every function raises, every list is
empty, every number is 0 and every text is empty, until the unit's builder fills them in.
"""

from __future__ import annotations

from dataclasses import dataclass

NODE_KINDS: tuple[str, ...] = ()
EDGES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {}
NEEDS: tuple[str, ...] = ()
CONTAINMENT: tuple[str, ...] = ()
SKILLS: tuple[str, ...] = ()
FAMILIES: dict[str, tuple[str, ...]] = {}
SKILLS_OF_KIND: dict[str, tuple[str, ...]] = {}
CONTEXTS: tuple[str, ...] = ()
CAPTURE_KINDS: tuple[str, ...] = ()
DEVICES: tuple[str, ...] = ()
PROFILE_KINDS: tuple[str, ...] = ()
PACES: tuple[str, ...] = ()
MAX_TRIES: int = 0

CONTENT: str = ""
CONTENT_NEW: str = ""
CONTENT_OLD: str = ""
CONTENT_DB: str = ""
MEDIA: str = ""
PROFILES: str = ""
PROFILE_JSON: str = ""
USER_DB: str = ""
CAPTURES: str = ""
SPEECH: str = ""
MODELS: str = ""
INSTALLED_JSON: str = ""
PROOF_JSON: str = ""
SETTINGS_JSON: str = ""
RUN_LOCK: str = ""


class IdError(ValueError):
    """The text is no ID, or the parts would make none."""


def is_nfc(text: str) -> bool:
    raise NotImplementedError


@dataclass(frozen=True)
class NodeId:
    kind: str
    key: str
    written: str | None
    reading: str | None

    def __str__(self) -> str:
        raise NotImplementedError


def parse_id(text: str) -> NodeId:
    raise NotImplementedError


def make_id(kind: str, key: str) -> NodeId:
    raise NotImplementedError


def word_id(written: str, reading: str) -> NodeId:
    raise NotImplementedError


def parse_reading(text: str) -> tuple[str, ...]:
    raise NotImplementedError


def spaced(reading: str) -> str:
    raise NotImplementedError


def unspaced(reading: str) -> str:
    raise NotImplementedError


def parse_phrase_id(text: str) -> str:
    raise NotImplementedError


def parse_passage_id(text: str) -> str:
    raise NotImplementedError


def parse_piece(text: str) -> tuple[str, str]:
    raise NotImplementedError


def parse_scorer_version(text: str) -> tuple[int, int]:
    raise NotImplementedError
