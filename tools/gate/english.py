"""The gate's check that no English for an everyday word reaches the web view. Check name:
`english`.

File 01 section 3.3 has the rule: the Rust core never sends `concept.label_en` to the UI,
and sends a word's English only when the word is technical, and then only as the shown
English that file 09 section 4.5 makes of `word.gloss_en`. That English crosses under names
of its own, such as the `english` and `unmarked` of file 09 section 3.2. So the two columns
that hold English for a word of everyday vocabulary are never named in what the web view is
built from, and that is what a script can hold: no file under `app/src/` names either, in
comments or in code, as the column is written or in the form that the generated bindings
give a field (`COLUMNS`). `app/src/lib/bindings.ts` is among those files. It holds every
command, event and type that crosses from the Rust core to the web view, so a type that
carried a column across would be found there.

The check does not find English that crosses under another name: the tests of the units that
build the commands of file 01 section 3.3 and of file 09 section 3 try what each command
sends. It does not read the review pages of the pipeline either, which name a concept in
English for the curator (file 00 section 12) and are no part of the web view.

The files are read as the check `network` reads the program's sources: a picture, a font or
a sound is not read, and any other file that is not UTF-8 fails by name.
"""

from __future__ import annotations

import re
from pathlib import Path

import network
from documents import Failure

CHECK = "english"
FOLDER = "app/src"

# The columns that hold English for a word of everyday vocabulary, each by the names that a
# file may give it: its own, and the one it has as a field of a generated type. With each
# stands what the core does with it.
COLUMNS = {
    ("label_en", "labelEn"): "`concept.label_en`, which the Rust core never sends to the web view",
    ("gloss_en", "glossEn"): (
        "`word.gloss_en`, of which the Rust core sends the web view only the shown English of a technical word, "
        "under another name"
    ),
}
MEANT = {name: column for names, column in COLUMNS.items() for name in names}
# A name is matched as a whole word: `gloss_english` is another name.
NAMED = re.compile(r"\b(?:" + "|".join(MEANT) + r")\b")


def check_names(path: str, text: str) -> list[Failure]:
    """A failure for each place where a file of the web view names one of the columns."""
    return [
        Failure(
            CHECK,
            path,
            text.count("\n", 0, match.start()) + 1,
            f"`{match.group()}` names {MEANT[match.group()]} (docs/architecture/01-knowledge-graph.md section 3.3)",
        )
        for match in NAMED.finditer(text)
    ]


def check(root: Path) -> list[Failure]:
    """`check_names` on every file under `FOLDER` that git tracks or would track."""
    failures: list[Failure] = []
    for path, text, unread in network.texts(root, [FOLDER], CHECK):
        failures += unread + check_names(path, text)
    return failures
