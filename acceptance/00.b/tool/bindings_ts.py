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


def uncommented(source: str) -> str:
    """The source with its block and line comments taken out, and its strings left as they are."""
    out: list[str] = []
    i, n = 0, len(source)
    while i < n:
        ch = source[i]
        if ch in "\"'`":
            j = i + 1
            while j < n and source[j] != ch:
                j += 2 if source[j] == "\\" else 1
            out.append(source[i : j + 1])
            i = j + 1
        elif source.startswith("//", i):
            end = source.find("\n", i)
            i = n if end < 0 else end
        elif source.startswith("/*", i):
            end = source.find("*/", i + 2)
            out.append(" ")
            i = n if end < 0 else end + 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def text() -> str:
    return uncommented(BINDINGS.read_text(encoding="utf-8"))


def constant(name: str, source: str | None = None) -> Any:
    """The value of `export const <name> = <json> as const;`."""
    found = re.search(rf"^[ \t]*export const {re.escape(name)}\s*=\s*(.*?)\s+as const;", text() if source is None else uncommented(source), re.M | re.S)
    assert found, f"bindings.ts has no constant `{name}` written as `export const {name} = … as const;`"
    return json.loads(found.group(1))


def definition(name: str, source: str | None = None) -> str:
    """What follows `export type <name>` and its `=`, up to the `;` that ends it."""
    source = text() if source is None else uncommented(source)
    found = re.search(rf"^[ \t]*export type {re.escape(name)}\b(?:<[^>]*>)?\s*=\s*", source, re.M)
    assert found, f"bindings.ts has no type `{name}`"
    body = source[found.end() :]
    depth = 0
    for index, char in enumerate(body):
        if char in "{[(<":
            depth += 1
        elif char in "}])>":
            depth -= 1
        elif char == ";" and depth == 0:
            return body[:index]
    raise AssertionError(f"the type `{name}` is not ended by a `;`")


def union(name: str, source: str | None = None) -> list[str]:
    """The names of a type that is a union of string literals and nothing else."""
    body = definition(name, source)
    left = re.sub(r'"(?:[^"\\]|\\.)*"|\||\s', "", body)
    assert left == "", f"`{name}` is not a union of text names alone: {body!r}"
    return re.findall(r'"((?:[^"\\]|\\.)*)"', body)


def fields(name: str, source: str | None = None) -> dict[str, str]:
    """The fields of an object type, each with its type written without spaces."""
    body = definition(name, source).strip()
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
