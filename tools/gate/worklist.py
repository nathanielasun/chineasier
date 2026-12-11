"""The gate's checks of the work list.

`docs/orchestration/work-list.md` has one entry for each unit of the build, and section 2
of `docs/orchestration/README.md` says what each field of an entry holds. An entry holds
pointers and no rules. So each check here compares a pointer with what it points at: a
unit with the build step it is named after, a section with its file, a command with
section 3 of the file that owns it, and a unit named in an entry with that unit's own
entry.

Like the checks of the documents, each takes texts and returns the failures it found, so
that `selftest.py` can run it on a list with a fault put in.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from documents import (
    Document,
    Failure,
    flatten,
    headings,
    load_architecture,
    section,
    split_row,
)

WORK_LIST = "docs/orchestration/work-list.md"
CHECK = "work list"

# The fields of an entry, in the order they are written in.
FIELDS = ("part", "reads", "builds", "calls", "writes", "needs", "waits", "class", "open")
# The fields that every entry has.
ALWAYS = ("reads", "writes", "class")

TESTS = "The feasibility tests"
# The headings under which the entries stand, in order. A unit's stage is its heading.
SECTIONS = ("Stage 0", TESTS) + tuple(f"Stage {number}" for number in range(1, 10))

ENTRY = re.compile(r"^### `([^`]+)` (\S.*)$")
FIELD = re.compile(r"^- ([a-z]+):(?: (.*))?$")
STEP_UNIT = re.compile(r"^(0[1-9])\.(\d+)([a-z]?)$")
SCAFFOLD = ("00.a", "00.b")
TEST_UNIT = re.compile(r"^F\.(\d+)$")

SPANS = re.compile(r"^`[^`]+`(?:, `[^`]+`)*$")
NUMBERS = re.compile(r"^\d+(?:\.\d+)*(?:, \d+(?:\.\d+)*)*$")
QUOTED = re.compile(r'^"[^"]+"(?:, "[^"]+")*$')
CLASS = re.compile(r"^(routine|hard)(, by hand)?(, long job)?$")
# How a text of whole sentences ends: the mark of a sentence, and then at most a bracket
# or a double quotation mark that closes with it.
SENTENCE_END = re.compile(r"[.?!][)\"”]*$")

# The whole tree, which is outside the README's layout. The scaffold makes the tree, and
# it alone has this among what it writes.
WHOLE_TREE = "./"
# The folder that holds every harness. A unit's own is the folder of its name there.
HARNESSES = "harness/"
# The folders of the README's layout that no unit writes in.
NOT_WRITTEN = frozenset({"data/", "docs/architecture/"})
# The first cell of the header of a table that defines commands, in a file's section 3.
COMMAND_TABLES = frozenset({"Command", "Call", "Function"})
# The names that two files each give to a command of their own, with those files. Every
# other name has one builder in the whole list. An entry that is no longer needed fails the
# gate, so the table cannot outlive its reasons.
SAME_NAME = {"score": frozenset({"03", "06"})}


@dataclass
class Entry:
    """One unit, as the work list has it."""

    name: str
    title: str
    heading: str  # the `##` heading it stands under
    line: int
    place: int  # its place in the list, counted from 0
    fields: dict[str, tuple[int, str]] = field(default_factory=dict)  # line and value

    def value(self, key: str) -> str:
        return self.fields[key][1] if key in self.fields else ""

    def at(self, key: str) -> int:
        return self.fields[key][0] if key in self.fields else self.line

    def holds(self, key: str) -> bool:
        """Whether the entry has the field with something in it."""
        return bool(self.value(key))

    def spans(self, key: str) -> list[str]:
        return re.findall(r"`([^`]+)`", self.value(key))

    @property
    def file(self) -> str | None:
        """The two digits of the file whose step the unit is, or nothing."""
        match = STEP_UNIT.match(self.name)
        return match.group(1) if match else None


@dataclass(frozen=True)
class Step:
    """One build step of a file's section 8."""

    number: str
    title: str
    line: int
    stages: frozenset[str]  # the stages its heading marks it for, if it marks any


# ---------------------------------------------------------------------------------------
# Reading the list and the files
# ---------------------------------------------------------------------------------------


def parse(document: Document) -> tuple[list[Entry], list[Failure]]:
    """Reads the entries of the list, and reports what is not in the form of one."""
    entries: list[Entry] = []
    failures: list[Failure] = []

    def fail(line: int, message: str) -> None:
        failures.append(Failure(CHECK, document.path, line, message))

    found: list[tuple[int, str]] = []
    heading: str | None = None
    entry: Entry | None = None
    key: str | None = None  # the field that a line of continuation belongs to
    for number, line in enumerate(document.text.split("\n"), 1):
        if line.startswith("## "):
            heading = line[3:].strip()
            found.append((number, heading))
            entry = key = None
            continue
        if line.startswith("### "):
            key = None
            match = ENTRY.match(line)
            if match is None or heading is None:
                entry = None
                fail(number, "an entry's heading is the unit's name as code, then its title")
                continue
            entry = Entry(match.group(1), match.group(2).strip(), heading, number, len(entries))
            entries.append(entry)
            continue
        if entry is None:
            continue
        if not line.strip():
            key = None
            continue
        match = FIELD.match(line)
        if match is not None:
            key = match.group(1)
            if key not in FIELDS:
                fail(number, f"`{key}` is not a field of an entry")
                key = None
            elif key in entry.fields:
                fail(number, f"`{entry.name}` has the field `{key}` twice")
                key = None
            else:
                entry.fields[key] = (number, (match.group(2) or "").strip())
            continue
        if line.startswith("  ") and key is not None:
            first, value = entry.fields[key]
            entry.fields[key] = (first, f"{value} {line.strip()}".strip())
            continue
        fail(number, f"this line of `{entry.name}` is not a field")

    if tuple(name for _, name in found) != SECTIONS:
        line = next(
            (number for (number, name), wanted in zip(found, SECTIONS) if name != wanted),
            found[-1][0] if found else 0,
        )
        fail(line, "the headings of the list are " + ", ".join(SECTIONS) + ", in that order")

    for entry in entries:
        written = [key for key in entry.fields]
        if written != [key for key in FIELDS if key in entry.fields]:
            fail(entry.line, f"the fields of `{entry.name}` are not in the order of the list")
        for key in ALWAYS:
            if key not in entry.fields:
                fail(entry.line, f"`{entry.name}` has no field `{key}`")
        # A value may begin on the line after its field's name, so a field is looked at
        # once its lines are joined.
        for key in entry.fields:
            if not entry.holds(key):
                fail(
                    entry.at(key),
                    f"`{entry.name}`: `{key}` holds nothing, "
                    f"and a line with nothing to hold is left out",
                )
    return entries, failures


# The stages named in the bracket after a step's title, as "step 3", "steps 6 and 7",
# "Stage 4" or "steps 3 to 5". The files call a stage of the build order one of its steps.
JOINS = r", and |, | and | to "
MARKED = re.compile(rf"\b(?:step|stage)s? (\d(?:(?:{JOINS})\d)*)\b", re.I)


def stages_of(mark: str) -> set[str]:
    """The stages that the numbers of a mark name. "3 to 5" names 3, 4 and 5."""
    parts = re.split(f"({JOINS})", mark)
    found = set(parts[::2])
    for place in range(2, len(parts), 2):
        if parts[place - 1] == " to ":
            found.update(str(n) for n in range(int(parts[place - 2]), int(parts[place])))
    return found


def bracket(text: str) -> str | None:
    """What stands in the bracket that a text opens with: empty where it opens with none.

    The bracket ends where it is closed, so a bracket inside it does not cut it short.
    Where the text ends before the bracket is closed, there is no answer yet.
    """
    text = text.lstrip()
    if not text.startswith("("):
        return ""
    depth = 0
    for place, letter in enumerate(text):
        depth += (letter == "(") - (letter == ")")
        if depth == 0:
            return text[1:place]
    return None


def steps(document: Document) -> dict[str, Step]:
    """The build steps of a file's section 8, by their numbers."""
    found: dict[str, Step] = {}
    inside = False
    lines = document.text.split("\n")
    for number, line in enumerate(lines, 1):
        if line.startswith("## "):
            inside = line.startswith("## 8.")
            continue
        if not inside:
            continue
        match = re.match(r"^(\d+)\. \*\*(.+?)\*\*(.*)$", line)
        if match is None:
            continue
        title = match.group(2).strip()
        title = title[:-1] if title.endswith(".") else title
        # The files are wrapped, so the bracket may be closed on a later line of the step's
        # first paragraph. One that is never closed is read as far as that paragraph goes.
        after = match.group(3)
        marked = bracket(after)
        for more in lines[number:]:
            if marked is not None or not more.strip():
                break
            after = f"{after} {more.strip()}"
            marked = bracket(after)
        marks = MARKED.findall(after.lstrip()[1:] if marked is None else marked)
        stages = frozenset(stage for mark in marks for stage in stages_of(mark))
        found[match.group(1)] = Step(match.group(1), title, number, stages)
    return found


def without_fences(text: str) -> str:
    """A text without its fenced blocks, whose marks would be read as the marks of code."""
    kept: list[str] = []
    fenced = False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            kept.append("")
        else:
            kept.append("" if fenced else line)
    return "\n".join(kept)


def bare(span: str) -> str:
    """A command's name without its arguments.

    `node(id)` is `node`, and `clips make VOICE` is `clips make`. A flag is part of the
    name, so `review clips --speaker` stays as it is.
    """
    call = re.match(r"^([a-z][a-z0-9_:]*)\(", span)
    if call is not None:
        return call.group(1)
    words = span.split(" ")
    while len(words) > 1 and (words[-1].isupper() or words[-1][:1] in "[<"):
        words.pop()
    return " ".join(words)


def written_in(text: str) -> set[str]:
    """The names that a text writes as code, with and without their arguments.

    A hook is written as "the `layout` hook", and is named `layout hook` here, since the
    word `layout` alone names something else.
    """
    flat, _ = flatten(without_fences(text))
    spans = set(re.findall(r"`([^`]+)`", flat))
    hooks = {f"{name} hook" for name in re.findall(r"`([^`]+)` hook\b", flat)}
    return spans | {bare(span) for span in spans} | hooks


# The form of a command's name: `node`, `lesson:step`, `clips make`, `review clips --speaker`.
COMMAND_NAME = re.compile(r"^[a-z][a-z0-9_:]*(?: [a-z-]+)*$")


def command_cells(text: str) -> list[tuple[int, str]]:
    """The first cell of each row of the tables of a section 3 that define commands.

    Each is given with its line, counted from the start of `text`. A row that names another
    file, as "`layout place` (file 08)" does in file 09, says what this file adds to that
    file's command. It defines none of its own, and is left out.
    """
    found: list[tuple[int, str]] = []
    defines = False
    in_table = False
    for number, line in enumerate(without_fences(text).split("\n"), 1):
        if not line.startswith("|"):
            in_table = False
            continue
        cells = split_row(line)
        if not in_table:
            in_table = True
            defines = bool(cells) and cells[0] in COMMAND_TABLES
            continue
        if not defines or not cells or set(cells[0]) <= set("-: "):
            continue
        if not re.search(r"\(file \d\d\)", cells[0]):
            found.append((number, cells[0]))
    return found


def names_in(cell: str) -> tuple[list[str], list[str]]:
    """The commands that such a cell names, and what it holds that the gate cannot read.

    A cell that names no command at all is itself what cannot be read.
    """
    hook = re.search(r"`([^`]+)` hook\b", cell)
    if hook is not None:
        return [f"{hook.group(1)} hook"], []
    spans = re.findall(r"`([^`]+)`", cell)
    names = [bare(span) for span in spans if COMMAND_NAME.match(bare(span))]
    unread = [f"`{span}`" for span in spans if not COMMAND_NAME.match(bare(span))]
    return names, unread if spans else [f'"{cell}"']


def defined_in(text: str) -> dict[str, int]:
    """The commands that the tables of a section 3 define, each with the line of its row."""
    found: dict[str, int] = {}
    for number, cell in command_cells(text):
        for name in names_in(cell)[0]:
            found.setdefault(name, number)
    return found


def unread_in(text: str) -> list[tuple[int, str]]:
    """What the first cells of those tables hold that is not a command's name, with its line."""
    return [
        (number, unread)
        for number, cell in command_cells(text)
        for unread in names_in(cell)[1]
    ]


def folders(readme: str) -> set[str]:
    """The folders of the README's layout, with one for each crate it names."""
    found: set[str] = set()
    fenced = False
    crates = ""
    in_crates = False
    for line in readme.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            in_crates = False
            continue
        if not fenced:
            continue
        match = re.match(r"^([a-z][a-z-]*(?:/[a-z-]+)*/)\s+(.*)$", line)
        if match is not None:
            found.add(match.group(1))
            in_crates = match.group(1) == "crates/"
            if in_crates:
                crates = match.group(2)
        elif in_crates and line.startswith(" "):
            crates += " " + line.strip()
        else:
            in_crates = False
    for name in re.sub(r"\([^)]*\)", "", crates).split(","):
        if name.strip():
            found.add(f"crates/{name.strip()}/")
    return found


def tests_named(readme: str) -> int:
    """How many feasibility tests the README lists.

    They are numbered from 1, in order. A line of running text may begin with a number and
    a full stop where a sentence is wrapped, and it is a test only if its number is the next.
    """
    match = re.search(r"^## Feasibility tests.*$", readme, re.M)
    if match is None:
        return 0
    following = re.search(r"^## ", readme[match.end() :], re.M)
    end = match.end() + following.start() if following else len(readme)
    count = 0
    for number in re.findall(r"^(\d+)\. ", readme[match.end() : end], re.M):
        if int(number) == count + 1:
            count += 1
    return count


# ---------------------------------------------------------------------------------------
# The checks
# ---------------------------------------------------------------------------------------


def check_work_list(
    architecture: dict[str, Document],
    document: Document,
    same_name: dict[str, frozenset[str]] | None = None,
) -> list[Failure]:
    """Every pointer of the work list points at something that is there.

    `same_name` stands in for `SAME_NAME` where a trial needs another table.
    """
    entries, failures = parse(document)

    def fail(line: int, message: str) -> None:
        failures.append(Failure(CHECK, document.path, line, message))

    # A unit has one entry. A second is reported, and is left out of what follows.
    by_name: dict[str, Entry] = {}
    for entry in entries:
        if entry.name in by_name:
            fail(entry.line, f"`{entry.name}` has a second entry")
        else:
            by_name[entry.name] = entry
    entries = list(by_name.values())

    failures += units_and_steps(architecture, document, entries)
    failures += pointers(architecture, document, entries)

    # What each unit builds, and who builds each command. A command has one builder. Where
    # the list gives it two, that is reported once, and either stands in what follows.
    builders: dict[tuple[str, str], list[Entry]] = {}
    for entry in entries:
        for name in dict.fromkeys(entry.spans("builds")):
            if entry.file is None:
                fail(entry.at("builds"), f"`{entry.name}` is no build step, and builds no command")
                break
            others = builders.setdefault((entry.file, name), [])
            if others:
                fail(
                    entry.at("builds"),
                    f"`{name}` of file {entry.file} is built by `{others[0].name}` "
                    f"and by `{entry.name}`",
                )
            others.append(entry)

    # A name is one file's. Steps of two files build the same name only where each file
    # gives it to a command of its own, and the table lists those names.
    shared = SAME_NAME if same_name is None else same_name
    owners: dict[str, list[str]] = {}
    for key, name in sorted(builders):
        owners.setdefault(name, []).append(key)
    for name, keys in sorted(owners.items()):
        if len(keys) > 1 and frozenset(keys) != shared.get(name):
            first, second = (builders[(key, name)][0] for key in keys[:2])
            fail(
                second.at("builds"),
                f"`{name}` is built by `{first.name}` for file {keys[0]} "
                f"and by `{second.name}` for file {keys[1]}",
            )
    for name, keys in sorted(shared.items()):
        have = owners.get(name, [])
        if frozenset(have) != keys:
            fail(
                0,
                f"`{name}` no longer needs its entry among the names that two files share: "
                f"the entry is for files {' and '.join(sorted(keys))}, and the list has "
                f"it built for {' and '.join(f'file {key}' for key in have) or 'none'}",
            )

    # Every command that a file's section 3 defines in a table is built by a unit. A row
    # of such a table that the gate cannot read would be a command it never asks for.
    # Each is reported at the row's own line of its file, since that is where the fault is
    # or where the command is found.
    built = {name for _, name in builders}
    for key in sorted(architecture):
        if key in ("README", "00"):
            continue
        found = architecture[key]
        defining = section(found.text, "3")
        above = found.text[: found.text.find(defining)].count("\n") if defining else 0
        rows = [
            (number, f"`{name}`, which file {key} section 3 defines, is built by no unit")
            for name, number in sorted(defined_in(defining).items())
            if name not in built
        ] + [
            (
                number,
                f"file {key} section 3 has {unread} in a table of commands, "
                f"and the gate cannot read it as a command's name",
            )
            for number, unread in unread_in(defining)
        ]
        failures += [Failure(CHECK, found.path, above + number, said) for number, said in rows]

    def needed(entry: Entry, seen: set[str] | None = None) -> set[str]:
        """Every unit that must be joined before this one, through the needs of its needs."""
        seen = set() if seen is None else seen
        for name in entry.spans("needs"):
            if name not in seen and name in by_name:
                seen.add(name)
                needed(by_name[name], seen)
        return seen

    for entry in entries:
        needs = entry.spans("needs")
        waits = entry.spans("waits")
        staged = entry.heading != TESTS and entry.heading != SECTIONS[0]

        # A command it calls is built by a unit that it needs or waits for.
        for group in filter(None, entry.value("calls").split("; ")):
            owner, _, names = group.partition(": ")
            for name in re.findall(r"`([^`]+)`", names):
                makers = [maker.name for maker in builders.get((owner, name), [])]
                if not makers:
                    fail(entry.at("calls"), f"no unit of file {owner} builds `{name}`")
                elif not any(maker in needs or maker in waits for maker in makers):
                    fail(
                        entry.at("calls"),
                        f"`{entry.name}` calls `{name}`, which `{makers[0]}` builds, "
                        f"and neither needs that unit nor waits for it",
                    )

        for name in needs:
            other = by_name.get(name)
            if other is None:
                fail(entry.at("needs"), f"`{entry.name}` needs `{name}`, which has no entry")
            elif other is entry:
                fail(entry.at("needs"), f"`{entry.name}` needs itself")
            elif staged and name in SCAFFOLD:
                fail(
                    entry.at("needs"),
                    f"every unit of stages 1 to 9 is built on `{name}`, "
                    f"and `{entry.name}` need not list it",
                )
            elif other.place > entry.place and not (entry.heading == TESTS and other.file):
                # A feasibility test may need build steps, and those stand after it. Nothing
                # else needs a unit that stands later.
                fail(
                    entry.at("needs"),
                    f"`{entry.name}` needs `{name}`, which stands later in the list",
                )
            elif staged and other.heading == TESTS:
                # A unit that needs such a test is built on what the test needs as well.
                # Of those that stand later, the last is named.
                built_on = [by_name[far] for far in needed(other)] or [other]
                far = max(built_on, key=lambda unit: unit.place)
                if far.place > entry.place:
                    fail(
                        entry.at("needs"),
                        f"`{entry.name}` needs `{name}`, which is built on `{far.name}`, "
                        f"and that stands later in the list",
                    )
        if entry.name in needed(entry):
            fail(entry.at("needs"), f"the needs of `{entry.name}` lead back to it")

        before = needed(entry)
        for name in waits:
            other = by_name.get(name)
            if other is None:
                fail(entry.at("waits"), f"`{entry.name}` waits for `{name}`, which has no entry")
            elif other is entry:
                fail(entry.at("waits"), f"`{entry.name}` waits for itself")
            elif name in before:
                fail(
                    entry.at("waits"),
                    f"`{entry.name}` waits for `{name}`, which is joined before it starts",
                )
            elif other.place < entry.place:
                fail(
                    entry.at("waits"),
                    f"`{entry.name}` waits for `{name}`, which stands earlier in the list",
                )
    return failures


def units_and_steps(
    architecture: dict[str, Document], document: Document, entries: list[Entry]
) -> list[Failure]:
    """Every build step has its unit, and every unit its place.

    A step has one entry under its own name, or parts lettered from `a`. An entry's title
    is its step's. Where a step's heading says at which stages it is built, its entries
    stand at those stages. The scaffold's two units and the feasibility tests, which have
    no step, are each there once.
    """
    failures: list[Failure] = []

    def fail(line: int, message: str) -> None:
        failures.append(Failure(CHECK, document.path, line, message))

    by_step: dict[tuple[str, str], list[Entry]] = {}
    tests = tests_named(architecture["README"].text) if "README" in architecture else 0
    wanted = set(SCAFFOLD) | {f"F.{number}" for number in range(1, tests + 1)}
    for entry in entries:
        match = STEP_UNIT.match(entry.name)
        if match is not None:
            by_step.setdefault((match.group(1), match.group(2)), []).append(entry)
            if not re.match(r"^Stage [1-9]$", entry.heading):
                fail(
                    entry.line,
                    f"`{entry.name}` is a build step, and stands under no stage of 1 to 9",
                )
            if bool(match.group(3)) != ("part" in entry.fields):
                fail(
                    entry.line,
                    f"`{entry.name}`: a part of a step says which part it is, "
                    f"and a whole step does not",
                )
            continue
        if entry.name not in wanted:
            fail(entry.line, f"`{entry.name}` is not the name of a unit")
            continue
        wanted.discard(entry.name)
        home = SECTIONS[0] if entry.name in SCAFFOLD else TESTS
        if entry.heading != home:
            fail(entry.line, f"`{entry.name}` stands under \"{home}\"")
        if "part" in entry.fields:
            fail(entry.at("part"), f"`{entry.name}` is no part of a step")
        # A class that is missing or empty is reported where the list is read, and once.
        stated = entry.holds("class")
        if entry.heading == TESTS and stated and ", by hand" not in entry.value("class"):
            fail(entry.at("class"), f"`{entry.name}` is a feasibility test, and is checked by hand")
    for name in sorted(wanted):
        fail(0, f"`{name}` has no entry")

    for key in sorted(architecture):
        if key in ("README", "00"):
            continue
        found = steps(architecture[key])
        for number, step in sorted(found.items(), key=lambda item: int(item[0])):
            units = by_step.pop((key, number), [])
            if not units:
                fail(0, f"step {number} of file {key} has no entry")
                continue
            letters = sorted(STEP_UNIT.match(unit.name).group(3) for unit in units)
            if len(units) > 1 and "" in letters:
                fail(units[0].line, f"step {number} of file {key} has an entry and parts as well")
            elif letters != [""] and letters != [chr(97 + n) for n in range(len(letters))]:
                fail(
                    units[0].line,
                    f"the parts of step {number} of file {key} are lettered "
                    f"{', '.join(letters)}, and not from a on",
                )
            for unit in units:
                if unit.title != step.title:
                    fail(
                        unit.line,
                        f"`{unit.name}` is titled \"{unit.title}\", and its step, on line "
                        f"{step.line} of file {key}, \"{step.title}\"",
                    )
            stages = {unit.heading.removeprefix("Stage ") for unit in units}
            if step.stages and stages != set(step.stages):
                fail(
                    units[0].line,
                    f"step {number} of file {key} is marked for stage "
                    f"{' and '.join(sorted(step.stages))}, and its entries stand at "
                    f"{' and '.join(sorted(stages))}",
                )
    for (key, number), units in sorted(by_step.items()):
        fail(units[0].line, f"`{units[0].name}`: file {key} has no step {number}")
    return failures


def pointers(
    architecture: dict[str, Document], document: Document, entries: list[Entry]
) -> list[Failure]:
    """What an entry reads, builds, calls and writes is there, and is written in its form."""
    failures: list[Failure] = []

    def fail(line: int, message: str) -> None:
        failures.append(Failure(CHECK, document.path, line, message))

    known = {key: headings(found.text) for key, found in architecture.items()}
    readme = architecture["README"].text if "README" in architecture else ""
    titles = re.findall(r"^#{2,3} (.+)$", readme, re.M)
    allowed = folders(readme) - NOT_WRITTEN
    written = {
        key: written_in(section(found.text, "3"))
        for key, found in architecture.items()
        if key != "README"
    }

    def once(entry: Entry, field: str, names: list[str], of: str = "{}") -> None:
        """No list of an entry names a thing twice. `of` says what a name is."""
        for name in sorted({name for name in names if names.count(name) > 1}):
            fail(entry.at(field), f"`{entry.name}` has {of.format(name)} twice under `{field}`")

    for entry in entries:
        for field in ("builds", "writes", "needs", "waits"):
            once(entry, field, entry.spans(field), "`{}`")
        for field in ("reads", "calls"):
            groups = [group.partition(": ") for group in entry.value(field).split("; ")]
            once(entry, field, [key for key, _, _ in groups if key], "file {}")
            for key, _, items in groups:
                if field == "reads":
                    once(entry, field, items.split(", "), "section {} of file " + key)
                else:
                    once(entry, field, re.findall(r"`([^`]+)`", items), "`{}` of file " + key)

        # reads
        own = False
        for group in filter(None, entry.value("reads").split("; ")):
            key, _, items = group.partition(": ")
            if key == "README" and QUOTED.match(items):
                for title in re.findall(r'"([^"]+)"', items):
                    if sum(1 for heading in titles if heading.startswith(title)) != 1:
                        fail(
                            entry.at("reads"),
                            f"the README has not one heading that begins \"{title}\"",
                        )
            elif re.match(r"^\d\d$", key) and NUMBERS.match(items):
                own = own or key == entry.file
                for number in items.split(", "):
                    if number not in known.get(key, set()):
                        fail(entry.at("reads"), f"file {key} has no section {number}")
            else:
                fail(
                    entry.at("reads"),
                    f"`{entry.name}`: \"{group}\" does not name sections of a file",
                )
        if entry.file is not None and entry.holds("reads") and not own:
            fail(entry.at("reads"), f"`{entry.name}` reads no section of file {entry.file}")

        # builds
        if entry.holds("builds") and not SPANS.match(entry.value("builds")):
            fail(
                entry.at("builds"),
                f"`{entry.name}`: what it builds is a list of names, each as code",
            )
        if entry.file is not None:
            for name in entry.spans("builds"):
                if name not in written.get(entry.file, set()):
                    fail(
                        entry.at("builds"),
                        f"`{name}` is not written in section 3 of file {entry.file}",
                    )

        # calls
        for group in filter(None, entry.value("calls").split("; ")):
            key, _, items = group.partition(": ")
            if not re.match(r"^\d\d$", key) or not SPANS.match(items):
                fail(
                    entry.at("calls"),
                    f"`{entry.name}`: \"{group}\" does not name commands of a file",
                )
                continue
            if key == entry.file:
                fail(
                    entry.at("calls"),
                    f"`{entry.name}` lists commands of its own file among those it calls: "
                    f"the unit that builds them is one of its needs",
                )
            for name in re.findall(r"`([^`]+)`", items):
                if name not in written.get(key, set()):
                    fail(entry.at("calls"), f"`{name}` is not written in section 3 of file {key}")

        # writes
        if entry.holds("writes") and not SPANS.match(entry.value("writes")):
            fail(
                entry.at("writes"),
                f"`{entry.name}`: what it writes is a list of folders, each as code",
            )
        # Where the class or what is written is missing or empty, that alone is reported,
        # and nothing is said of the harness that it would have decided.
        own = f"{HARNESSES}{entry.name}/"
        by_hand = ", by hand" in entry.value("class")
        harnesses = [folder for folder in entry.spans("writes") if folder.startswith(HARNESSES)]
        if by_hand and not harnesses and entry.holds("writes"):
            fail(
                entry.at("writes"),
                f"`{entry.name}` is checked by hand, and `{own}` is not among what it writes",
            )
        for folder in entry.spans("writes"):
            if folder == WHOLE_TREE:
                if entry.name != SCAFFOLD[0]:
                    fail(
                        entry.at("writes"),
                        f"`{WHOLE_TREE}` is the whole tree, which only the scaffold writes, "
                        f"and `{entry.name}` is not the scaffold",
                    )
            elif folder not in harnesses:
                if folder not in allowed:
                    fail(entry.at("writes"), f"`{folder}` is not a folder of the README's layout")
            elif folder != own:
                fail(
                    entry.at("writes"),
                    f"`{folder}` is not the folder of the unit's own harness, `{own}`",
                )
            elif not by_hand and entry.holds("class"):
                fail(
                    entry.at("writes"),
                    f"`{entry.name}` has no check by hand, and so no harness to write",
                )

        # needs and waits
        for key in ("needs", "waits"):
            if entry.holds(key) and not SPANS.match(entry.value(key)):
                fail(entry.at(key), f"`{entry.name}`: `{key}` is a list of units, each as code")

        # class, and the two fields of free text
        if entry.holds("class") and not CLASS.match(entry.value("class")):
            fail(
                entry.at("class"),
                f"`{entry.name}`: a class is `routine` or `hard`, then `by hand`, "
                f"then `long job`, with commas between",
            )
        if entry.holds("open") and not SENTENCE_END.search(entry.value("open")):
            fail(entry.at("open"), f"`{entry.name}`: what is open is said in whole sentences")
    return failures


# ---------------------------------------------------------------------------------------


def check(root: Path) -> list[Failure]:
    """Runs the checks of the work list on the repository at `root`."""
    architecture, _ = load_architecture(root)
    path = root / WORK_LIST
    if not path.is_file():
        return [Failure(CHECK, WORK_LIST, 0, "the file is missing")]
    return check_work_list(architecture, Document(path.name, WORK_LIST, path.read_text()))
