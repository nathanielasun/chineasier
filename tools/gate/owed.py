"""What the outline asks of the gate, and the gate does not do yet. Check name: `owed`.

`docs/orchestration/README.md` section 6 gives the gate a check of the seams, that every
command a joined unit builds exists in the code under the name and with the arguments that
section 3 of its file gives it, and a check that no English for an everyday word passes
the boundary that file 01 section 3.3 sets. Neither is built yet. Until each is, `--owed`
prints a line for it, as for any other thing owed: it fails nothing. Both are to be built
before the first unit of stage 1 that builds a command is joined, and the line of each
goes from `NOT_BUILT` when its check comes.
"""

from __future__ import annotations

from pathlib import Path

from documents import ORCHESTRATION, Failure

CHECK = "owed"
OUTLINE = f"{ORCHESTRATION}/README.md"
SECTION = "## 6."

# Each check that section 6 gives the gate and that is not built: words of the section's
# line that names it, by which the line is found, and what is owed.
NOT_BUILT = (
    (
        "**The seams**",
        "section 6 gives the gate a check of the seams, that every command a joined unit builds exists in the code "
        "under the name and with the arguments that section 3 of its file gives it, and the check is not built yet",
    ),
    (
        "no English for an everyday word",
        "section 6 gives the gate a check that no English for an everyday word passes the boundary that file 01 "
        "section 3.3 sets, and the check is not built yet",
    ),
)


def check(root: Path) -> list[Failure]:
    """A line of what is owed for each check of `NOT_BUILT`, on the line of section 6 that
    names it, or on line 0 where the outline cannot be read or does not name it there."""
    try:
        lines = (root / OUTLINE).read_text(encoding="utf-8").split("\n")
    except (OSError, UnicodeDecodeError):
        lines = []
    start = next((index for index, line in enumerate(lines) if line.startswith(SECTION)), len(lines))
    section: list[tuple[int, str]] = []
    for number, line in enumerate(lines[start + 1 :], start + 2):
        if line.startswith("## "):
            break
        section.append((number, line))
    return [
        Failure(CHECK, OUTLINE, next((number for number, line in section if words in line), 0), message)
        for words, message in NOT_BUILT
    ]
