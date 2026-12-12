"""The gate's checks of the documents.

`docs/architecture/README.md` lists them under "How the architecture files will be
checked": every section a file points to exists, every command is named in the file that
owns it and is called with the arguments that file gives it, and every row of a table has
the cells of its header.

Each check takes texts and returns the failures it found, so that `selftest.py` can run
it on a text with a fault put in.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

ARCHITECTURE = "docs/architecture"
ORCHESTRATION = "docs/orchestration"

# The records, which rule 6 of `AGENTS.md` leaves as they are. A record is not checked:
# what it says of a section or a command was true of an earlier text.
RECORDS = frozenset(
    {
        "01-07-consistency-check.md",
        "final-consistency-check.md",
        "history-before-git.md",
    }
)

MODULE_FILE = re.compile(r"^(\d\d)-[a-z0-9-]+\.md$")


@dataclass(frozen=True)
class Failure:
    """One thing that does not hold, and the place where it was found."""

    check: str
    path: str
    line: int
    message: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line}: {self.check}: {self.message}"


@dataclass(frozen=True)
class Document:
    """One file of the documents.

    `key` is `README` for the architecture's README and the two digits of a module file
    for the others, `00` to `09`. A file outside the architecture has its file name.
    """

    key: str
    path: str
    text: str


def load_architecture(root: Path) -> tuple[dict[str, Document], list[Failure]]:
    """Reads the README and the numbered files, and leaves the records out."""
    folder = root / ARCHITECTURE
    documents: dict[str, Document] = {}
    failures: list[Failure] = []
    readme = folder / "README.md"
    if readme.is_file():
        documents["README"] = Document("README", f"{ARCHITECTURE}/README.md", readme.read_text())
    else:
        failures.append(Failure("files", f"{ARCHITECTURE}/README.md", 0, "the file is missing"))
    for path in sorted(folder.glob("*.md")):
        match = MODULE_FILE.match(path.name)
        if not match or path.name in RECORDS:
            continue
        key = match.group(1)
        relative = f"{ARCHITECTURE}/{path.name}"
        if key in documents:
            message = f"a second file numbered {key}, beside {documents[key].path}"
            failures.append(Failure("files", relative, 0, message))
            continue
        documents[key] = Document(key, relative, path.read_text())
    return documents, failures


def load_orchestration(root: Path) -> list[Document]:
    """Reads the files that say how the program is built."""
    folder = root / ORCHESTRATION
    return [
        Document(path.name, f"{ORCHESTRATION}/{path.name}", path.read_text())
        for path in sorted(folder.glob("*.md"))
    ]


def flatten(text: str) -> tuple[str, list[int]]:
    """Makes every run of white space one space.

    A reference often breaks across two lines, and a pattern is simpler to write for a
    text in which it never does. The second value gives, for each character of the
    result, the number of the line it came from.
    """
    pieces: list[str] = []
    line_of: list[int] = []
    for number, line in enumerate(text.split("\n"), 1):
        for word in line.split():
            if pieces:
                pieces.append(" ")
                line_of.append(number)
            pieces.append(word)
            line_of.extend([number] * len(word))
    return "".join(pieces), line_of


# ---------------------------------------------------------------------------------------
# Sections
# ---------------------------------------------------------------------------------------

HEADING = re.compile(r"^#{2,4}\s+(\d+(?:\.\d+)*)\.?\s", re.M)

_NUMBER = r"\d+(?:\.\d+)*"
_SEVERAL = rf"{_NUMBER}(?:(?:, | and |, and ){_NUMBER})*"

# "file 07 section 4.11", "File 09 sections 4.7 and 4.17", "file 02's section 4.10".
NAMED_FILE = re.compile(rf"[Ff]ile (\d\d)(?:'s)? sections? ({_SEVERAL})")
# "file 01 has it in its sections 2.1 and 2.3": the file named last before "its".
ITS = re.compile(rf"[Ff]ile (\d\d)\b([^.;:|]{{0,120}}?)\bits sections? ({_SEVERAL})")
# "(4.13)" and "(4.5, 4.6)": a section of the file that the words stand in.
OWN = re.compile(r"\((\d\.\d+(?:(?:, | and )\d\.\d+)*)\)")
# "(section 7)" and "(sections 4 and 6)", as the files outside the architecture write it.
OWN_WHOLE = re.compile(r"\(sections? (\d+(?:(?:, | and | to )\d+)*)\)")


def headings(text: str) -> set[str]:
    """The numbers of a text's numbered headings, as `4` or `4.11`."""
    return set(HEADING.findall(text))


def check_sections(architecture: dict[str, Document], others: list[Document]) -> list[Failure]:
    """Every section that a file points to exists.

    Three ways of pointing are read: at a section of a file named by its number, at a
    section of the file the words stand in, and, in the files outside the architecture,
    at one of their own whole sections.
    """
    known = {key: headings(document.text) for key, document in architecture.items()}
    failures: list[Failure] = []

    def into_architecture(document: Document, flat: str, line_of: list[int]) -> None:
        for match in NAMED_FILE.finditer(flat):
            for number in re.findall(_NUMBER, match.group(2)):
                if number not in known.get(match.group(1), set()):
                    failures.append(
                        Failure(
                            "sections",
                            document.path,
                            line_of[match.start()],
                            f"file {match.group(1)} has no section {number}",
                        )
                    )
        for match in ITS.finditer(flat):
            if re.search(r"[Ff]ile \d\d", match.group(2)):
                continue
            for number in re.findall(_NUMBER, match.group(3)):
                if number not in known.get(match.group(1), set()):
                    failures.append(
                        Failure(
                            "sections",
                            document.path,
                            line_of[match.start()],
                            f"file {match.group(1)} has no section {number}",
                        )
                    )

    for key, document in architecture.items():
        flat, line_of = flatten(document.text)
        into_architecture(document, flat, line_of)
        if key == "README":
            continue
        for match in OWN.finditer(flat):
            for number in re.findall(_NUMBER, match.group(1)):
                if number not in known[key]:
                    failures.append(
                        Failure(
                            "sections",
                            document.path,
                            line_of[match.start()],
                            f"this file has no section {number}",
                        )
                    )

    for document in others:
        flat, line_of = flatten(document.text)
        into_architecture(document, flat, line_of)
        own = headings(document.text)
        for match in OWN_WHOLE.finditer(flat):
            numbers = [int(number) for number in re.findall(r"\d+", match.group(1))]
            if " to " in match.group(1):
                numbers = list(range(min(numbers), max(numbers) + 1))
            for number in numbers:
                if str(number) not in own:
                    failures.append(
                        Failure(
                            "sections",
                            document.path,
                            line_of[match.start()],
                            f"this file has no section {number}",
                        )
                    )
    return failures


# ---------------------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------------------

# A name written as code, with or without its arguments: `lesson_start` or
# `lesson_start(what, rect)`.
NAME = re.compile(r"`([a-z]+_[a-z0-9_]+)(\([^`]*\))?`")

# The file that owns each family of commands. File 00 section 9 has commands named
# `module_verb`, and each prefix here is one that the owning file's section 3 gives to
# its own commands.
FAMILIES = {
    "graph_": "01",
    "learner_": "02",
    "profile_": "02",
    "pad_": "03",
    "ink_": "03",
    "build_": "04",
    "spell_": "04",
    "pinyin_": "04",
    "audio_": "05",
    "voice_": "06",
    "speech_": "06",
    "lesson_": "07",
    "settings_": "07",
    "map_": "08",
    "field_": "09",
}

# Names that begin as a family of commands does and belong to another file, which must
# name them. An entry that the check no longer needs is itself a failure, so the table
# cannot outlive its reasons.
ELSEWHERE = {
    "field_near_max": "07",  # a value of file 07, in its section 9
    "voice_tie": "05",  # a value of file 05, in its section 9
    "voice_id": "05",  # a column of file 05's table `voice`
}


@dataclass(frozen=True)
class Use:
    """One place where a name is written, and the arguments written with it."""

    key: str
    path: str
    line: int
    arguments: tuple[str, ...] | None  # None where the name stands without brackets


def split_arguments(text: str) -> tuple[str, ...]:
    """Splits what stands between a call's brackets at the commas of the outer level."""
    text = text.strip()
    if not text:
        return ()
    depth = 0
    current = ""
    parts: list[str] = []
    for character in text:
        if character in "({[":
            depth += 1
        elif character in ")}]":
            depth -= 1
        if character == "," and depth == 0:
            parts.append(current.strip())
            current = ""
        else:
            current += character
    parts.append(current.strip())
    return tuple(parts)


def uses(documents: list[Document]) -> dict[str, list[Use]]:
    """Every name written as code in the documents, with each place it is written."""
    found: dict[str, list[Use]] = defaultdict(list)
    for document in documents:
        flat, line_of = flatten(document.text)
        for match in NAME.finditer(flat):
            arguments = None if match.group(2) is None else split_arguments(match.group(2)[1:-1])
            line = line_of[match.start()]
            found[match.group(1)].append(Use(document.key, document.path, line, arguments))
    return found


def family_owner(name: str) -> tuple[str, str] | None:
    """The prefix of the family a name belongs to, and the file that owns the family."""
    for prefix, owner in FAMILIES.items():
        if name.startswith(prefix):
            return prefix, owner
    return None


def section(text: str, number: str) -> str:
    """The text of one top-level section, from its heading to the next one."""
    match = re.search(rf"^## {re.escape(number)}\.\s.*$", text, re.M)
    if not match:
        return ""
    following = re.search(r"^## ", text[match.end() :], re.M)
    end = match.end() + following.start() if following else len(text)
    return text[match.start() : end]


Arguments = tuple[str, ...]


def defined_by_table(architecture: dict[str, Document]) -> dict[str, dict[str, set[Arguments]]]:
    """The names that a file's section 3 defines in a table, with their arguments.

    A row defines a name where its first cell writes the name with its brackets. The
    result maps a name to the files that define it, and each file to the lists of
    arguments it gives.
    """
    found: dict[str, dict[str, set[Arguments]]] = defaultdict(lambda: defaultdict(set))
    for key, document in architecture.items():
        if key == "README":
            continue
        for line in section(document.text, "3").split("\n"):
            if not line.startswith("|"):
                continue
            cells = split_row(line)
            if not cells:
                continue
            for match in NAME.finditer(cells[0]):
                if match.group(2) is not None:
                    found[match.group(1)][key].add(split_arguments(match.group(2)[1:-1]))
    return found


def counts_allowed(forms: set[tuple[str, ...]]) -> set[int]:
    """How many arguments a call may have, given the lists its owner writes.

    An argument that the owner marks with a question mark may be left out.
    """
    allowed: set[int] = set()
    for form in forms:
        required = sum(1 for argument in form if not argument.endswith("?"))
        allowed.update(range(required, len(form) + 1))
    return allowed


# A call written with dots in place of its arguments, which says nothing of them.
ELLIPSIS = frozenset({("…",), ("...",)})


def says_nothing(arguments: tuple[str, ...]) -> bool:
    """Whether a call is written without its arguments, as `name()` or `name(…)`."""
    return arguments == () or arguments in ELLIPSIS


def owner_of_two_minds(name: str, owner: str, places: list[Use]) -> list[Failure]:
    """The owner of a command writes it with one number of arguments.

    Where it writes two, another file cannot be held to either. An argument marked with
    a question mark may be left out, and a call written without its arguments is not
    counted.
    """
    own = [
        use
        for use in places
        if use.key == owner and use.arguments is not None and not says_nothing(use.arguments)
    ]
    forms = [(use, use.arguments or ()) for use in own]
    if any(argument.endswith("?") for _, form in forms for argument in form):
        return []
    lengths = sorted({len(form) for _, form in forms})
    if len(lengths) < 2:
        return []
    odd = next(use for use, form in forms if len(form) != len(forms[0][1]))
    return [
        Failure(
            "commands",
            odd.path,
            odd.line,
            f"file {owner} writes `{name}` with {' and with '.join(str(n) for n in lengths)} "
            f"arguments, and marks none as one that may be left out",
        )
    ]


def check_commands(
    architecture: dict[str, Document],
    others: list[Document],
    elsewhere: dict[str, str] | None = None,
) -> list[Failure]:
    """Every command is named in the file that owns it, with the arguments it gives.

    The owner of a command is the file that owns its family. A function with no family,
    such as those of file 01's `graph` crate, is owned by the file whose section 3
    defines it in a table.
    """
    elsewhere = ELSEWHERE if elsewhere is None else elsewhere
    everything = list(architecture.values()) + others
    written = uses(everything)
    tables = defined_by_table(architecture)
    failures: list[Failure] = []
    needed: set[str] = set()

    for name in sorted(written):
        places = written[name]
        family = family_owner(name)

        # Named by its owner.
        if family is not None:
            prefix, owner = family
            outside = [use for use in places if use.key != owner]
            if outside and not any(use.key == owner for use in places):
                home = elsewhere.get(name)
                if home is not None:
                    needed.add(name)
                    if not any(use.key == home for use in places):
                        failures.append(
                            Failure(
                                "commands",
                                outside[0].path,
                                outside[0].line,
                                f"`{name}` is listed as belonging to file {home}, "
                                f"which does not name it",
                            )
                        )
                else:
                    failures.append(
                        Failure(
                            "commands",
                            outside[0].path,
                            outside[0].line,
                            f"`{name}` is not named in file {owner}, "
                            f"which owns the names that begin `{prefix}`",
                        )
                    )

        # Called with its owner's arguments.
        if family is not None:
            owners = {family[1]}
            forms = {
                use.arguments for use in places if use.key in owners and use.arguments is not None
            }
        elif name in tables:
            owners = set(tables[name])
            forms = set().union(*tables[name].values())
        else:
            continue
        forms = {form for form in forms if form not in ELLIPSIS}
        allowed = counts_allowed(forms)
        if not allowed:
            continue
        if family is not None:
            failures += owner_of_two_minds(name, family[1], places)
        for use in places:
            if use.key in owners or use.arguments is None or says_nothing(use.arguments):
                continue
            if len(use.arguments) not in allowed:
                written_as = ", ".join(use.arguments)
                given = " or ".join(f"({', '.join(form)})" for form in sorted(forms))
                failures.append(
                    Failure(
                        "commands",
                        use.path,
                        use.line,
                        f"`{name}({written_as})` does not have the arguments that file "
                        f"{' and file '.join(sorted(owners))} gives it: {given}",
                    )
                )

    # Two files that define one name give it the same number of arguments.
    for name, by_file in sorted(tables.items()):
        if len(by_file) < 2:
            continue
        lengths = {key: {len(form) for form in forms} for key, forms in by_file.items()}
        if len({frozenset(value) for value in lengths.values()}) > 1:
            first = sorted(by_file)[0]
            failures.append(
                Failure(
                    "commands",
                    architecture[first].path,
                    0,
                    f"`{name}` is defined with different numbers of arguments in files "
                    f"{', '.join(sorted(by_file))}",
                )
            )

    for name in sorted(set(elsewhere) - needed):
        failures.append(
            Failure(
                "commands",
                "tools/gate/documents.py",
                0,
                f"`{name}` no longer needs its entry in ELSEWHERE",
            )
        )
    return failures


# ---------------------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------------------

UNESCAPED_BAR = re.compile(r"(?<!\\)\|")


def split_row(line: str) -> list[str]:
    """The cells of one row of a table.

    A bar divides cells wherever it stands, inside code too, unless a backslash comes
    before it. That is how GitHub reads a table.
    """
    cells = UNESCAPED_BAR.split(line.strip())
    if cells and not cells[0].strip():
        cells = cells[1:]
    if cells and not cells[-1].strip():
        cells = cells[:-1]
    return [cell.strip() for cell in cells]


def check_tables(documents: list[Document]) -> list[Failure]:
    """Every row of a table has as many cells as the table's header."""
    failures: list[Failure] = []
    for document in documents:
        fenced = False
        header: tuple[int, int] | None = None  # the header's line, and its cells
        for number, line in enumerate(document.text.split("\n"), 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                header = None
                continue
            if fenced or not line.startswith("|"):
                header = None
                continue
            cells = len(split_row(line))
            if header is None:
                header = (number, cells)
            elif cells != header[1]:
                failures.append(
                    Failure(
                        "tables",
                        document.path,
                        number,
                        f"this row has {cells} cells, and the header of its table, "
                        f"on line {header[0]}, has {header[1]}",
                    )
                )
    return failures


# ---------------------------------------------------------------------------------------


def check(root: Path) -> list[Failure]:
    """Runs every check of the documents on the repository at `root`."""
    architecture, failures = load_architecture(root)
    others = load_orchestration(root)
    failures += check_sections(architecture, others)
    failures += check_commands(architecture, others)
    failures += check_tables(list(architecture.values()) + others)
    return failures
