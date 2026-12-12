"""Reading `app/src/lib/bindings.ts` as text, as unit 00.b's statements ask: its types and
its constants are tried on what the file says, with no TypeScript tool in between.

Python's standard library alone.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BINDINGS = ROOT / "app" / "src" / "lib" / "bindings.ts"


def text() -> str:
    return BINDINGS.read_text(encoding="utf-8")


def constant(name: str) -> Any:
    """The value of `export const <name> = <json> as const;`."""
    found = re.search(rf"^export const {re.escape(name)}\s*=\s*(.*?)\s+as const;", text(), re.M | re.S)
    assert found, f"bindings.ts has no constant `{name}` written as `export const {name} = … as const;`"
    return json.loads(found.group(1))


def definition(name: str) -> str:
    """What follows `export type <name>` and its `=`, up to the `;` that ends it."""
    found = re.search(rf"^export type {re.escape(name)}\b(?:<[^>]*>)?\s*=\s*", text(), re.M)
    assert found, f"bindings.ts has no type `{name}`"
    body = text()[found.end() :]
    depth = 0
    for index, char in enumerate(body):
        if char in "{[(<":
            depth += 1
        elif char in "}])>":
            depth -= 1
        elif char == ";" and depth == 0:
            return body[:index]
    raise AssertionError(f"the type `{name}` is not ended by a `;`")


def union(name: str) -> list[str]:
    """The names of a type that is a union of string literals and nothing else."""
    body = definition(name)
    left = re.sub(r'"(?:[^"\\]|\\.)*"|\||\s', "", body)
    assert left == "", f"`{name}` is not a union of text names alone: {body!r}"
    return re.findall(r'"((?:[^"\\]|\\.)*)"', body)


def fields(name: str) -> dict[str, str]:
    """The fields of an object type, each with its type written without spaces."""
    body = definition(name).strip()
    assert body.startswith("{") and body.endswith("}"), f"`{name}` is not an object type: {body!r}"
    inner = body[1:-1]
    found: dict[str, str] = {}
    depth = 0
    piece = ""
    pieces: list[str] = []
    for char in inner:
        if char in "{[(<":
            depth += 1
        elif char in "}])>":
            depth -= 1
        if char in ";," and depth == 0:
            pieces.append(piece)
            piece = ""
        else:
            piece += char
    pieces.append(piece)
    for item in pieces:
        item = item.strip()
        if not item:
            continue
        key, _, kind = item.partition(":")
        found[key.strip().rstrip("?").strip('"')] = re.sub(r"\s+", "", kind).replace(",", ";")
    return found
