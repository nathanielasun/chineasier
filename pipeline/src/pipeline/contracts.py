"""The shared names of file 00 (`docs/architecture/00-contracts.md`), in Python.

This file stands twice, as `pipeline/src/pipeline/contracts.py` and as
`speech/src/speech/contracts.py`, since the two packages never meet. The two copies are held
the same, byte for byte, by a test of unit 00.b: a change is made to both at once. Its model
is the crate `contracts` (`crates/contracts/`), which is read first where the two differ.
It uses Python's standard library alone.

The code checks form, and form alone. It says whether a text has the shape of an ID, not
whether a node of that ID exists: `char:a` and `sound:zzz1` are read, and the content
database says that neither is taught. Text that is not in NFC is refused and never
normalised on the way in, since an ID that was silently changed would be a second spelling
of the same thing. A digit is `0` to `9` and a letter `a` to `z`, and nothing else:
`str.isdigit`, `str.isalpha` and `int()` each accept more.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from typing import TypedDict

# --- Names (sections 2 to 8), each list in file 00's order --------------------------------

# The seven kinds of node (section 2.1).
NODE_KINDS: tuple[str, ...] = (
    "char",
    "comp",
    "word",
    "sound",
    "concept",
    "pattern",
    "domain",
)

# The twelve edges (section 3): for each, the kinds it may leave from and those it may
# arrive at. `near` runs both ways, and file 01 says how such a pair is stored.
EDGES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "built_from": (("char",), ("char", "comp")),
    "form_of": (("comp",), ("char",)),
    "variant_of": (("char",), ("char",)),
    "spelled_with": (("word",), ("char",)),
    "said_with": (("word",), ("sound",)),
    "uses": (("pattern",), ("word",)),
    "made_of": (("word",), ("word",)),
    "means": (("word", "char", "comp"), ("concept",)),
    "kind_of": (("concept",), ("concept",)),
    "near": (("concept",), ("concept",)),
    "in_domain": (("concept",), ("domain",)),
    "sub_domain": (("domain",), ("domain",)),
}

# The six edges through which a node needs another (section 3, "What a node needs").
NEEDS: tuple[str, ...] = (
    "built_from",
    "spelled_with",
    "said_with",
    "uses",
    "made_of",
    "form_of",
)
# The three containment edges, which indirect evidence follows (section 3).
CONTAINMENT: tuple[str, ...] = ("built_from", "spelled_with", "said_with")

# The seven skills (section 4). `spell`, the tool skill, belongs to no family.
SKILLS: tuple[str, ...] = (
    "listen",
    "read",
    "read_aloud",
    "speak",
    "write",
    "assemble",
    "spell",
)

# The three families of skills (section 4), in lowercase as files 02 and 08 write them.
FAMILIES: dict[str, tuple[str, ...]] = {
    "reading": ("read", "read_aloud"),
    "writing": ("write", "assemble"),
    "oral": ("listen", "speak"),
}

# The most that a kind of node can track: the skills its row of section 4's second table
# names, whatever the conditions, in the order of SKILLS. Which of them a given node
# tracks turns on its data (file 01).
SKILLS_OF_KIND: dict[str, tuple[str, ...]] = {
    "char": ("read", "write", "assemble"),
    "comp": ("read", "write"),
    "word": ("listen", "read", "read_aloud", "speak", "write"),
    "sound": ("listen", "speak", "spell"),
    "concept": (),
    "pattern": ("listen", "read"),
    "domain": (),
}

# The values an attempt record may carry (sections 1, 5.6, 6 and 8.1).
CONTEXTS: tuple[str, ...] = (
    "loop",
    "review",
    "cold",
    "diagnosis",
    "free",
    "reading",
    "practice",
)
CAPTURE_KINDS: tuple[str, ...] = ("strokes", "audio")
DEVICES: tuple[str, ...] = ("trackpad", "mouse", "keys")
PROFILE_KINDS: tuple[str, ...] = ("learner", "guest", "simulated")
PACES: tuple[str, ...] = ("careful", "natural", "single")

# How many tries a question allows (section 5.3).
MAX_TRIES: int = 3

# The files and folders of the installed program (section 8), each one name.
CONTENT: str = "content"
CONTENT_NEW: str = "content.new"
CONTENT_OLD: str = "content.old"
CONTENT_DB: str = "content.db"
MEDIA: str = "media"
PROFILES: str = "profiles"
PROFILE_JSON: str = "profile.json"
USER_DB: str = "user.db"
CAPTURES: str = "captures"
SPEECH: str = "speech"
MODELS: str = "models"
INSTALLED_JSON: str = "installed.json"
PROOF_JSON: str = "proof.json"
SETTINGS_JSON: str = "settings.json"
RUN_LOCK: str = "run.lock"

# The files and folders of development, inside the repository and kept out of git (section
# 8), in that section's order. Each is a path relative to the top of the tree, with `/`
# between its parts and none at its end.
DATA_SOURCES: str = "data/sources"
DATA_WORK: str = "data/work"
DATA_ORDER_TSV: str = "data/order.tsv"
DATA_TEXTS: str = "data/texts"
DATA_CLIPS: str = "data/clips"
DATA_BUILD: str = "data/build"
DATA_SPEECH: str = "data/speech"


# --- Text (sections 2.2 and 11) -------------------------------------------------------------


class IdError(ValueError):
    """The text is no ID, or the parts would make none."""


def is_nfc(text: str) -> bool:
    """Whether the text is in NFC (section 11), by this Python's tables of Unicode.

    Each reader of IDs checks by its own tables, which may be of different versions: the
    crate by its normaliser's data, the pipeline and the speech service each by its Python's
    `unicodedata`. They differ only on text that holds a character the older tables lack,
    such as a combining mark assigned since, which no text of the program holds; the
    pipeline makes every ID, so its verdict is the one content is held to.
    """
    return unicodedata.is_normalized("NFC", text)


# Unicode's categories of a space or a control character, which no ID holds (section 2.2).
# `str.isspace` would not do: it counts four codepoints more.
_NOT_IN_AN_ID = frozenset({"Zs", "Zl", "Zp", "Cc"})

# Unicode's category of a surrogate. Python's text can hold one alone, as `json.loads` makes
# of an escaped surrogate with no partner, and UTF-8 cannot. An ID is UTF-8 (section 2.2),
# so no ID holds one: the crate cannot even be given such text.
_SURROGATE = "Cs"

# A scorer's numbers are 32 bits wide in the crate, and so here, so that the two agree.
_LARGEST_NUMBER = 2**32 - 1


def _is_plain(text: str) -> bool:
    """Whether the text could stand in an ID: UTF-8, in NFC, and with no space or control
    character."""
    categories = {unicodedata.category(c) for c in text}
    return (
        _SURROGATE not in categories
        and categories.isdisjoint(_NOT_IN_AN_ID)
        and is_nfc(text)
    )


def _is_letter(c: str) -> bool:
    return "a" <= c <= "z"


def _is_digits(text: str) -> bool:
    """Whether the text is one digit or more, each from `0` to `9`."""
    return text != "" and all("0" <= c <= "9" for c in text)


def _is_code(text: str, letter: str, digits: int) -> bool:
    """Whether the text is a registry code: its kind's letter and a fixed count of digits."""
    return len(text) == digits + 1 and text[0] == letter and _is_digits(text[1:])


def _is_slug(text: str) -> bool:
    """Whether the text is a domain's slug: one part or several joined by single full stops,
    each of lowercase letters and digits, and beginning with a letter."""
    return all(
        part != ""
        and _is_letter(part[0])
        and all(_is_letter(c) or "0" <= c <= "9" for c in part)
        for part in text.split(".")
    )


def _syllables(text: str) -> tuple[str, ...] | None:
    """The syllables of a reading in the notation of an ID, or None if it is not one.

    A syllable is lowercase letters and then one tone digit from 1 to 5. `v` stands for ü
    and is written only straight after `n` or `l`. No syllable is looked up in an inventory:
    whether it is one of Mandarin's is file 01's table of sounds.
    """
    found: list[str] = []
    at = 0
    while at < len(text) or not found:
        start = at
        while at < len(text) and _is_letter(text[at]):
            if text[at] == "v" and not (at > start and text[at - 1] in ("n", "l")):
                return None
            at += 1
        if at == start or at == len(text) or text[at] not in ("1", "2", "3", "4", "5"):
            return None
        at += 1
        found.append(text[start:at])
    return tuple(found)


# --- Readings -------------------------------------------------------------------------------


def parse_reading(text: str) -> tuple[str, ...]:
    """The syllables of a reading as an ID writes it, with nothing between them (`ni3hao3`)."""
    found = _syllables(text)
    if found is None:
        raise IdError(f"{text!r} is not a reading as an ID writes it")
    return found


def spaced(reading: str) -> str:
    """A reading as an ID writes it (`ni3hao3`), as data writes it (`ni3 hao3`)."""
    return " ".join(parse_reading(reading))


def unspaced(reading: str) -> str:
    """A reading as data writes it (`ni3 hao3`), as an ID writes it (`ni3hao3`).

    As data a reading has exactly one space between two syllables and none at either end.
    """
    words = reading.split(" ")
    for word in words:
        found = _syllables(word)
        if found is None or len(found) != 1:
            raise IdError(f"{reading!r} is not a reading as data, its syllables spaced")
    return "".join(words)


# --- IDs ------------------------------------------------------------------------------------


@dataclass(frozen=True)
class NodeId:
    """The ID of a node: its kind, a colon and its key (section 2.2)."""

    kind: str
    key: str
    written: str | None  # a word's written form, else None
    reading: str | None  # a word's reading in the notation of an ID, else None

    def __str__(self) -> str:
        return f"{self.kind}:{self.key}"


def parse_id(text: str) -> NodeId:
    """Reads a node's ID. A word's key is split at its last colon."""
    kind, colon, key = text.partition(":")
    if not colon or kind not in NODE_KINDS or not _is_plain(text):
        raise IdError(f"{text!r} is not a node's ID")
    written: str | None = None
    reading: str | None = None
    if kind == "char":
        well_formed = len(key) == 1
    elif kind == "comp":
        well_formed = len(key) == 1 or _is_code(key, "x", 4)
    elif kind == "word":
        written, colon, reading = key.rpartition(":")
        well_formed = (
            bool(colon)
            and written != ""
            and ":" not in written
            and _syllables(reading) is not None
        )
    elif kind == "sound":
        found = _syllables(key)
        well_formed = found is not None and len(found) == 1
    elif kind == "concept":
        well_formed = _is_code(key, "c", 6)
    elif kind == "pattern":
        well_formed = _is_code(key, "g", 4)
    else:
        well_formed = _is_slug(key)
    if not well_formed:
        raise IdError(f"{text!r} is not a node's ID")
    return NodeId(kind, key, written, reading)


def make_id(kind: str, key: str) -> NodeId:
    """Makes an ID from a kind and a key, refusing the parts that would make a malformed one."""
    if kind not in NODE_KINDS:
        raise IdError(f"{kind!r} is not a kind of node")
    return parse_id(f"{kind}:{key}")


def word_id(written: str, reading: str) -> NodeId:
    """Makes a word's ID from its written form and its reading as an ID writes it."""
    return make_id("word", f"{written}:{reading}")


def _code_after(text: str, kind: str, letter: str) -> str:
    """The registry code of an ID of a kind that names no node: `p` or `t` and six digits."""
    name, colon, code = text.partition(":")
    if name != kind or not colon or not _is_code(code, letter, 6):
        raise IdError(f"{text!r} is not a {kind}'s ID")
    return code


def parse_phrase_id(text: str) -> str:
    """The code of a phrase's ID, `p000123` of `phrase:p000123` (section 2.1)."""
    return _code_after(text, "phrase", "p")


def parse_passage_id(text: str) -> str:
    """The code of a passage's ID, `t000123` of `passage:t000123` (section 2.1)."""
    return _code_after(text, "passage", "t")


def parse_piece(text: str) -> tuple[str, str]:
    """The character and the path of a piece's label, `piece:你:1.0` (section 2.1).

    The character is held to what a `char` key is held to, and the path is one number or
    more joined by single full stops (file 01 section 2.4).
    """
    name, colon, rest = text.partition(":")
    character, path = rest[:1], rest[2:]
    if (
        name != "piece"
        or not colon
        or character == ""
        or rest[1:2] != ":"
        or not _is_plain(text)
        or not all(_is_digits(number) for number in path.split("."))
    ):
        raise IdError(f"{text!r} is not a piece's label")
    return character, path


# --- Versions (section 10) ------------------------------------------------------------------


def _version_number(text: str) -> int | None:
    """One number of a version: `0`, or digits that do not begin with `0`."""
    if not _is_digits(text) or (text != "0" and text.startswith("0")) or len(text) > 10:
        return None
    number = int(text)
    return number if number <= _LARGEST_NUMBER else None


def parse_scorer_version(text: str) -> tuple[int, int]:
    """A scorer's version, `major.minor`, as two numbers, which compare as versions do."""
    major, dot, minor = text.partition(".")
    numbers = (_version_number(major), _version_number(minor))
    if not dot or numbers[0] is None or numbers[1] is None:
        raise IdError(f"{text!r} is not a scorer's version")
    return numbers[0], numbers[1]


# --- What crosses a boundary (section 9) ----------------------------------------------------


class BoundaryError(TypedDict):
    """An error that crosses a boundary (section 9), as the crate's `BoundaryError` writes
    it: a code of the form `module.reason`, a message, and a detail whose shape its module
    gives, None where it has none."""

    code: str
    message: str
    detail: object


def boundary_error(code: str, message: str, detail: object = None) -> BoundaryError:
    """Makes an error that crosses a boundary: its keys are `code`, `message` and `detail`,
    in that order, so that `json.dumps` writes it as the crate writes its `BoundaryError`.

    The detail is kept as given. Nothing of the code's form is checked, as the crate checks
    none: a code or a message that is not text is refused, since JSON would write it as
    something else.
    """
    for name, value in (("code", code), ("message", message)):
        if not isinstance(value, str):
            raise TypeError(f"an error's {name} is text, not {type(value).__name__}")
    return {"code": code, "message": message, "detail": detail}
