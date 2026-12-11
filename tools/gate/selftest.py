"""The gate tries its own checks before it trusts them.

A check that cannot fail checks nothing. Each case here runs one check on a small text
with one fault put in, and says which failures must come back. A case with no fault says
that none may. The gate runs the cases first, every time, and refuses to give a verdict
if one of its checks has stopped finding its fault.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import documents
from documents import Document, Failure

# A small architecture with no fault in it. File 01 defines a function in a table, file
# 07 defines three commands, and file 09 calls them and points at sections that exist.
CLEAN = {
    "README": "# Overview\n\nFile 07 section 3.1 has the commands.\n",
    "01": (
        "# Graph\n\n"
        "## 3. Interfaces\n\n"
        "### 3.2 The crate\n\n"
        "| Function | Returns |\n|---|---|\n"
        "| `words_using(node)` | The words that use a node. |\n"
    ),
    "07": (
        "# Lessons\n\n"
        "## 3. Interfaces\n\n"
        "### 3.1 Commands\n\n"
        "| Command | Does |\n|---|---|\n"
        "| `lesson_start(what, rect)` | Starts a lesson. |\n"
        "| `lesson_more(n?)` | Asks for more. |\n"
        "| `lesson_leave()` | Leaves. |\n\n"
        "## 4. Design\n\n"
        "### 4.1 Steps\n\n"
        "A step is started by a command (3.1).\n"
    ),
    "09": (
        "# Fields\n\n"
        "## 3. Interfaces\n\n"
        'A reading is started by `lesson_start("reading", rect)`, which file 07\n'
        "section 3.1 defines, and `lesson_more()` and `lesson_more(3)` ask for more.\n"
        "The words come from `words_using(term)`. File 07 has it in its section 4.1.\n\n"
        "## 4. Design\n\n"
        "### 4.2 Readings\n\n"
        "A reading has sentences (4.2). `lesson_leave` ends it.\n"
    ),
}

OUTLINE = (
    "# Outline\n\n"
    "## 1. One\n\nSee file 07 section 4.1 (section 2).\n\n"
    "## 2. Two\n\nAs said (sections 1 and 2).\n"
)


def architecture(**changed: str) -> dict[str, Document]:
    """The clean architecture, with the texts given by key put in place of its own."""
    texts = {**CLEAN, **changed}
    return {key: Document(key, f"{key}.md", text) for key, text in texts.items()}


def with_line(key: str, line: str) -> dict[str, Document]:
    """The clean architecture with one more line at the end of one file."""
    return architecture(**{key: CLEAN[key] + "\n" + line + "\n"})


def outline(text: str = OUTLINE) -> list[Document]:
    return [Document("outline.md", "outline.md", text)]


def sections(found: dict[str, Document], others: list[Document] | None = None) -> list[Failure]:
    return documents.check_sections(found, outline() if others is None else others)


def commands(found: dict[str, Document], elsewhere: dict[str, str] | None = None) -> list[Failure]:
    return documents.check_commands(found, [], {} if elsewhere is None else elsewhere)


def tables(text: str) -> list[Failure]:
    return documents.check_tables([Document("table.md", "table.md", text)])


@dataclass(frozen=True)
class Case:
    """One trial of a check: what is run, and the failures that must come back.

    Each entry of `expect` is a piece of a failure's message. The trial holds when the
    check returns exactly as many failures as there are entries, one for each.
    """

    name: str
    run: Callable[[], list[Failure]]
    expect: tuple[str, ...] = ()


CASES = [
    # Sections.
    Case("sections: a clean text", lambda: sections(architecture())),
    Case(
        "sections: a section of a named file that is not there",
        lambda: sections(with_line("09", "File 07 section 3.9 says more.")),
        ("file 07 has no section 3.9",),
    ),
    Case(
        "sections: one of several named sections is not there",
        lambda: sections(with_line("09", "See file 07 sections 3.1, 4.1 and 4.4.")),
        ("file 07 has no section 4.4",),
    ),
    Case(
        "sections: a reference broken across two lines",
        lambda: sections(with_line("09", "This rests on file 07 section\n5.2, as before.")),
        ("file 07 has no section 5.2",),
    ),
    Case(
        "sections: a file that is not there",
        lambda: sections(with_line("09", "See file 05 section 2.1.")),
        ("file 05 has no section 2.1",),
    ),
    Case(
        "sections: 'its section' after a named file",
        lambda: sections(with_line("09", "File 07 gives the rule in its section 6.3.")),
        ("file 07 has no section 6.3",),
    ),
    Case(
        "sections: a section of the same file, in brackets",
        lambda: sections(with_line("09", "A sentence is marked (4.7).")),
        ("this file has no section 4.7",),
    ),
    Case(
        "sections: a whole section of a file outside the architecture",
        lambda: sections(architecture(), outline(OUTLINE + "\nAnd later (section 5).\n")),
        ("this file has no section 5",),
    ),
    Case(
        "sections: a range of whole sections",
        lambda: sections(architecture(), outline(OUTLINE + "\nAll of it (sections 1 to 3).\n")),
        ("this file has no section 3",),
    ),
    Case(
        "sections: a file outside the architecture points into it",
        lambda: sections(architecture(), outline(OUTLINE + "\nSee file 07 section 8.8.\n")),
        ("file 07 has no section 8.8",),
    ),
    # Commands.
    Case("commands: a clean text", lambda: commands(architecture())),
    Case(
        "commands: a name its owner does not have",
        lambda: commands(with_line("09", "Then `lesson_begin` is called.")),
        ("`lesson_begin` is not named in file 07",),
    ),
    Case(
        "commands: an argument left out",
        lambda: commands(with_line("09", 'It calls `lesson_start("reading")` again.')),
        ("does not have the arguments that file 07 gives it",),
    ),
    Case(
        "commands: an argument too many, where one may be left out",
        lambda: commands(with_line("09", "It calls `lesson_more(3, 4)`.")),
        ("`lesson_more(3, 4)` does not have the arguments",),
    ),
    Case(
        "commands: a comma inside an argument does not divide it",
        lambda: commands(with_line("09", "It calls `lesson_start({ node, skill }, rect)`.")),
    ),
    Case(
        "commands: dots written by the owner do not stand for one argument",
        lambda: commands(
            architecture(
                **{
                    "07": CLEAN["07"] + "\nThen `lesson_start(…)` runs.\n",
                    "09": CLEAN["09"] + "\nIt calls `lesson_start(what)`.\n",
                }
            )
        ),
        ("`lesson_start(what)` does not have the arguments",),
    ),
    Case(
        "commands: a function that a table defines",
        lambda: commands(with_line("09", "It calls `words_using(term, 3)`.")),
        ("does not have the arguments that file 01 gives it",),
    ),
    Case(
        "commands: two files define one name differently",
        lambda: commands(
            architecture(
                **{
                    "09": CLEAN["09"].replace(
                        "## 3. Interfaces\n\n",
                        "## 3. Interfaces\n\n"
                        "| Function | Returns |\n|---|---|\n"
                        "| `words_using(node, limit)` | Words. |\n\n",
                    )
                }
            )
        ),
        ("`words_using` is defined with different numbers of arguments",),
    ),
    Case(
        "commands: the owner writes its own command in two ways",
        lambda: commands(with_line("07", "Then `lesson_start(what)` is called.")),
        ("file 07 writes `lesson_start` with 1 and with 2 arguments",),
    ),
    Case(
        "commands: a name that belongs elsewhere, as the table says",
        lambda: commands(
            architecture(
                **{
                    "09": CLEAN["09"] + "\nIts value is `lesson_gap`.\n",
                    "01": CLEAN["01"] + "\nSee `lesson_gap`.\n",
                }
            ),
            {"lesson_gap": "09"},
        ),
    ),
    Case(
        "commands: a name listed as belonging to a file that does not name it",
        lambda: commands(with_line("01", "See `lesson_gap`."), {"lesson_gap": "09"}),
        ("`lesson_gap` is listed as belonging to file 09, which does not name it",),
    ),
    Case(
        "commands: an entry of the table that nothing needs",
        lambda: commands(architecture(), {"lesson_gap": "09"}),
        ("`lesson_gap` no longer needs its entry",),
    ),
    # Tables.
    Case(
        "tables: a clean table",
        lambda: tables(
            "| A | B |\n|---|---|\n| 1 | 2 |\n| a \\| b | `c` |\n\n"
            "Text.\n\n"
            "| X |\n|---|\n| 1 |\n"
        ),
    ),
    Case(
        "tables: a row with a cell too few",
        lambda: tables("| A | B |\n|---|---|\n| 1 |\n"),
        ("this row has 1 cells",),
    ),
    Case(
        "tables: a bar inside code divides the cell",
        lambda: tables("| A | B |\n|---|---|\n| `a | b` | 2 |\n"),
        ("this row has 3 cells",),
    ),
    Case(
        "tables: a row inside a fenced block is not a table's",
        lambda: tables("```\n| A | B |\n| 1 |\n```\n"),
    ),
]


def run() -> list[str]:
    """Runs every case and returns a line for each that did not hold."""
    problems: list[str] = []
    for case in CASES:
        found = case.run()
        messages = [str(failure) for failure in found]
        unmatched = list(messages)
        missing = []
        for piece in case.expect:
            hit = next((message for message in unmatched if piece in message), None)
            if hit is None:
                missing.append(piece)
            else:
                unmatched.remove(hit)
        if missing or unmatched:
            problems.append(
                f"{case.name}: expected {list(case.expect)}, and the check returned {messages}"
            )
    return problems
