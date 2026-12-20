"""The checks of the role files.

`docs/orchestration/README.md` section 3 has a table of the roles, with the model and the
effort of each, and says that a role file sets one role down for the runner. The files are
in `.claude/agents/`. These checks hold each file to that table, so that a change made in
one place and not in the other is found.
"""

from __future__ import annotations

import re
from pathlib import Path

from documents import ORCHESTRATION, Document, Failure, split_row

ROLE_FILES = ".claude/agents"
OUTLINE = f"{ORCHESTRATION}/README.md"
CHECK = "roles"

# The role that is the session itself, and has no file.
LEAD = "Lead"
# The role with a file for each class of unit, and the word that names each class in the
# table's cell.
BY_CLASS = {"Builder": ("routine", "hard")}
# What every role file states, and all that one states: the runner knows other fields,
# and some of them would give an agent more than the outline gives its role.
FIELDS = ("name", "description", "model", "effort", "tools")
# The tools that start an agent, by the runner's name for them now and before. No role
# has one: only the lead starts agents.
STARTS_AGENTS = frozenset({"Agent", "Task"})
# The tools that a role file may name, none of which starts an agent. A tool that is not
# here fails the gate until it is added, so that none is let through under a name that
# the gate does not know.
TOOLS = frozenset({"Read", "Grep", "Glob", "Edit", "Write", "Bash", "WebSearch", "WebFetch"})
# How a role file lists its tools: names, with a comma and a space between.
TOOL_LIST = re.compile(r"^\w+(?:, \w+)*$")

# The models and the efforts that the table can give a role, as a role file writes them.
MODELS = ("mythos", "fable", "opus", "sonnet", "haiku")
EFFORTS = ("low", "medium", "high", "xhigh", "max")

# A line of the block that opens a role file: a field's name, a colon, and then a space
# and the value, all on that line. The runner reads the block as YAML, which has many
# other ways to write a field: a name in quotes, a value on the lines that follow, a list
# with a dash for each item, a value in quotes or with a comment after it. A role file
# uses none of them, so that what the gate reads is what the runner reads.
FIELD = re.compile(r"^([A-Za-z_]+):(?: (.*))?$")
FENCE = "---"
FORM = (
    "each line of a role file's opening block is a field's name, a colon, a space and "
    "the value, all on that line"
)
PLAIN = (
    "a value is written as YAML reads plain text: it opens with a letter or a digit, has "
    "no colon before a space and no space before a hash, and does not end with a colon"
)
# What stands in a text that was read as UTF-8 where its bytes were not.
NOT_TEXT = "\ufffd"


def reads_as_text(value: str) -> bool:
    """Whether YAML reads a value as the text that is written."""
    return (
        value[0].isalnum()
        and ": " not in value
        and " #" not in value
        and not value.endswith(":")
    )


Fields = dict[str, tuple[str, int]]


def frontmatter(text: str) -> tuple[Fields, list[tuple[str, int]], list[tuple[int, str]]] | None:
    """The fields between the two lines of dashes that open a role file.

    Each is given with its line. With them come the fields that the block states a second
    time, each with the line of that second time, and the lines that are not written in
    the form of a role file, each with what is asked of it. None means that the file does
    not open with such a block.
    """
    lines = text.split("\n")
    if lines[0] != FENCE:
        return None
    fields: Fields = {}
    again: list[tuple[str, int]] = []
    unread: list[tuple[int, str]] = []
    for number, line in enumerate(lines[1:], 2):
        if line == FENCE:
            return fields, again, unread
        found = FIELD.match(line)
        if found is None:
            unread.append((number, FORM))
            continue
        key, value = found.group(1), (found.group(2) or "").strip()
        if key in fields:
            again.append((key, number))
            continue
        if value and not reads_as_text(value):
            unread.append((number, PLAIN))
        fields[key] = (value, number)
    return None


def models_in(said: str) -> set[tuple[str, str]]:
    """The models that some words name, each with the version that follows its name."""
    named = re.findall(rf"\b({'|'.join(MODELS)})\b(?: (\d+(?:\.\d+)*))?", said, re.I)
    return {(family.lower(), version) for family, version in named}


def stated(said: str) -> tuple[str, str, str] | None:
    """The model, its version and the effort that some words of the table give.

    One model and one effort, or nothing. The version is empty where the words give none.
    """
    models = models_in(said)
    efforts = {
        found.lower() for found in re.findall(rf"\b({'|'.join(EFFORTS)}) effort\b", said, re.I)
    }
    if len(models) != 1 or len(efforts) != 1:
        return None
    (family, version), effort = models.pop(), efforts.pop()
    return family, version, effort


def role_table(outline: str) -> tuple[dict[str, tuple[str, int]], list[tuple[str, int]]]:
    """The roles of the outline's table: for each, the cell with its model and effort.

    The table is the one whose header begins with the cell "Role". Each role is given with
    the line of its row. With them come the roles that the table has a second time.
    """
    roles: dict[str, tuple[str, int]] = {}
    again: list[tuple[str, int]] = []
    inside = False
    for number, line in enumerate(outline.split("\n"), 1):
        if not line.lstrip().startswith("|"):
            inside = False
            continue
        cells = split_row(line)
        if not inside:
            inside = bool(cells) and cells[0] == "Role"
            continue
        if len(cells) >= 2 and not set(cells[0]) <= set("-: "):
            if cells[0] in roles:
                again.append((cells[0], number))
            else:
                roles[cells[0]] = (cells[1], number)
    return roles, again


def sentences(cell: str) -> list[str]:
    """The sentences of a cell. A semicolon ends a sentence here as a full stop does."""
    return re.split(r"(?<=[.;])\s+", cell)


def file_names(roles: dict[str, tuple[str, int]]) -> dict[str, tuple[str, str]]:
    """The role files that the table asks for.

    Each file's name is given with its role, and with the words of the role's cell that
    hold for the file: the whole cell, or for a role with a file for each class, the
    sentence that names the class.
    """
    wanted: dict[str, tuple[str, str]] = {}
    for role, (cell, _) in roles.items():
        if role == LEAD:
            continue
        stem = role.lower().replace(" ", "-")
        if role not in BY_CLASS:
            wanted[stem] = (role, cell)
            continue
        for word in BY_CLASS[role]:
            said = " ".join(s for s in sentences(cell) if re.search(rf"\b{word}\b", s))
            wanted[f"{stem}-{word}"] = (role, said)
    return wanted


def check_roles(outline: Document, files: dict[str, Document]) -> list[Failure]:
    """Holds the role files to the outline's table of roles.

    `files` has each role file by its name without the ending.
    """
    failures: list[Failure] = []
    roles, repeated = role_table(outline.text)
    if not roles:
        missing = 'no table whose header begins with "Role" was found'
        return [Failure(CHECK, outline.path, 0, missing)]
    wanted = file_names(roles)

    for role, line in repeated:
        message = f"the table has the role \"{role}\" a second time"
        failures.append(Failure(CHECK, outline.path, line, message))

    # A role with a file for each class gives each class a sentence of its cell. A
    # sentence that gives a model and names no class the gate knows would be a class with
    # no file asked for.
    for role, classes in BY_CLASS.items():
        cell, line = roles.get(role, ("", 0))
        for sentence in sentences(cell):
            if models_in(sentence) and not re.search(rf"\b(?:{'|'.join(classes)})\b", sentence):
                message = (
                    f"the cell of \"{role}\" gives a model in a sentence that names neither "
                    f"of its classes, {' and '.join(classes)}: {sentence}"
                )
                failures.append(Failure(CHECK, outline.path, line, message))

    for stem in sorted(set(wanted) - set(files)):
        role = wanted[stem][0]
        message = f"the role \"{role}\" has no file `{stem}.md`"
        failures.append(Failure(CHECK, outline.path, roles[role][1], message))

    # The table gives each file one model and one effort. Where its words give more or
    # fewer, the file cannot be held to them, and that is the table's fault.
    for stem in sorted(wanted):
        role, said = wanted[stem]
        if stated(said) is None:
            message = (
                f"the table must give `{stem}.md` one model and one effort, "
                f"and for it the cell of \"{role}\" says: {said or 'nothing'}"
            )
            failures.append(Failure(CHECK, outline.path, roles[role][1], message))

    for stem in sorted(files):
        found = files[stem]

        def fail(line: int, message: str) -> None:
            failures.append(Failure(CHECK, found.path, line, message))

        if stem not in wanted:
            fail(0, "the outline's table of roles has no role that this file is for")
            continue
        role, said = wanted[stem]
        if NOT_TEXT in found.text:
            fail(0, "the file is not text in UTF-8")
            continue
        opening = frontmatter(found.text)
        if opening is None:
            fail(
                1,
                "a role file opens with its fields, between two lines that hold three "
                "dashes and nothing else",
            )
            continue
        fields, again, unread = opening
        for line, message in unread:
            fail(line, message)
        for key, line in again:
            fail(line, f"a role file states its `{key}` once, and this is a second time")
        if unread:
            # The runner may read such a block otherwise than the gate does, so nothing
            # more is said of what it holds.
            continue
        for key in FIELDS:
            if not fields.get(key, ("", 0))[0]:
                fail(1, f"a role file states its `{key}`")
        if "name" in fields and fields["name"][0] != stem:
            given, line = fields["name"]
            fail(line, f"the file is `{stem}.md`, and its name is `{given}`")
        # A model is written by its family alone, as the runner's short names are, or in
        # full with the version that the table gives, as `claude-mythos-5-2`.
        family, version, effort = stated(said) or ("", "", "")
        full = f"claude-{family}-{version.replace('.', '-')}" if version else family
        for key, right in (("model", (family, full)), ("effort", (effort,))):
            value, line = fields.get(key, ("", 0))
            if family and value and value not in right:
                fail(
                    line,
                    f"its {key} is `{value}`, and the outline says of the role \"{role}\": {said}",
                )
        tools, line = fields.get("tools", ("", 0))
        if tools and not TOOL_LIST.match(tools):
            fail(line, "its tools are names with a comma and a space between, and nothing else")
        for tool in tools.split(", ") if TOOL_LIST.match(tools) else ():
            if tool in STARTS_AGENTS:
                fail(
                    line,
                    f"`{tool}` starts an agent, and no role starts another agent: "
                    f"only the lead does",
                )
            elif tool not in TOOLS:
                fail(
                    line,
                    f"`{tool}` is not among the tools that the gate knows to start no agent, "
                    f"which `TOOLS` in `tools/gate/roles.py` lists",
                )
        for key, (_, line) in fields.items():
            if key == "isolation":
                fail(
                    line,
                    "the lead makes each unit's working copy, "
                    "and no role file asks the runner for one",
                )
            elif key not in FIELDS:
                fail(
                    line,
                    f"a role file states its {', '.join(FIELDS[:-1])} and {FIELDS[-1]}, "
                    f"and `{key}` is none of them",
                )
    return failures


def check(root: Path) -> list[Failure]:
    """Runs the checks of the role files under `root`."""
    outline = root / OUTLINE
    if not outline.is_file():
        return [Failure(CHECK, OUTLINE, 0, "the file is missing")]
    # A folder is no role file, whatever its name. Bytes that are not UTF-8 are read as the
    # mark that `check_roles` looks for, so such a file is reported and nothing is raised.
    files = {
        path.stem: Document(
            path.name,
            f"{ROLE_FILES}/{path.name}",
            path.read_text(encoding="utf-8", errors="replace"),
        )
        for path in sorted((root / ROLE_FILES).glob("*.md"))
        if path.is_file()
    }
    return check_roles(Document("README.md", OUTLINE, outline.read_text()), files)
