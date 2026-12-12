"""The tables of file 00 that unit 00.b's statements name, read from the text itself.

Python's standard library alone. A table is found by its heading and by the column names
of its first row, never by a line number. Run as a script it prints what it read as JSON,
which the Rust tests take, so that no test holds a copy of a table.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCUMENT = ROOT / "docs" / "architecture" / "00-contracts.md"

TICKED = re.compile(r"`([^`]+)`")


def lines() -> list[str]:
    return DOCUMENT.read_text(encoding="utf-8").splitlines()


def table(heading: str, columns: list[str]) -> list[list[str]]:
    """The body rows of the table, under the heading, whose first row names the columns."""
    text = lines()
    start = next(i for i, line in enumerate(text) if heading in line and not line.startswith("|"))
    for i in range(start + 1, len(text)):
        if text[i].startswith("#") and i > start:
            break
        cells = split(text[i])
        if cells == columns:
            rows: list[list[str]] = []
            for line in text[i + 2 :]:
                if not line.startswith("|"):
                    break
                rows.append(split(line))
            return rows
    raise LookupError(f"no table under {heading!r} with the columns {columns!r}")


def split(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def ticked(cell: str) -> list[str]:
    return TICKED.findall(cell)


def paragraph(opening: str) -> str:
    """The paragraph that opens with these words, on one line."""
    text = lines()
    start = next(i for i, line in enumerate(text) if line.startswith(opening))
    end = start
    while end < len(text) and text[end].strip():
        end += 1
    return " ".join(line.strip() for line in text[start:end])


def read() -> dict[str, object]:
    kinds = [ticked(row[0])[0] for row in table("2.1 Kinds", ["Kind", "What it is", "Example"])]

    edges: list[dict[str, object]] = []
    for row in table("## 3. Edges", ["Edge", "From → to", "Meaning"]):
        ends = re.split(r"[→↔]", row[1])
        edges.append({"edge": ticked(row[0])[0], "from": ticked(ends[0]), "to": ticked(ends[1])})

    skills = [ticked(row[0])[0] for row in table("## 4. Skills", ["Skill", "Given", "The learner produces"])]

    families = [
        {"family": row[0].lower(), "skills": ticked(row[1])}
        for row in table("Skill families", ["Family", "Skills"])
    ]

    tracked: dict[str, list[str]] = {}
    for row in table("## 4. Skills", ["Kind", "Tracked skills"]):
        named = [name for name in ticked(row[1]) if name in skills]
        ordered = [name for name in skills if name in named]
        for kind in ticked(row[0]):
            tracked[kind] = ordered
    skills_of_kind = [{"kind": kind, "skills": tracked[kind]} for kind in kinds]

    needs_text = paragraph("**What a node needs.**").split("A node **needs**")[0]
    needs: list[str] = []
    for name in ticked(needs_text):
        if name not in needs:
            needs.append(name)
    evidence = paragraph("- **Indirect evidence.**")
    after = evidence.split("Evidence follows the three containment edges only,")[1]
    containment = ticked(after.split("and from a phrase")[0])

    signals = [ticked(row[0])[0] for row in table("### 5.6 Passive signals", ["Signal", "Meaning"])]

    return {
        "signals": signals,
        "node_kinds": kinds,
        "edges": edges,
        "skills": skills,
        "families": families,
        "skills_of_kind": skills_of_kind,
        "needs": needs,
        "containment": containment,
    }


if __name__ == "__main__":
    json.dump(read(), sys.stdout, ensure_ascii=False)
