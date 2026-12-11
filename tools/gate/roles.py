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
# What every role file states.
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

FIELD = re.compile(r"^([a-z_]+):\s*(.*)$")


def frontmatter(text: str) -> dict[str, tuple[str, int]] | None:
    """The fields between the two lines of dashes that open a role file.

    Each is given with its line. None means that the file does not open with such a block.
    """
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, tuple[str, int]] = {}
    for number, line in enumerate(lines[1:], 2):
        if line.strip() == "---":
            return fields
        found = FIELD.match(line)
        if found:
            fields.setdefault(found.group(1), (found.group(2).strip(), number))
    return None


def role_table(outline: str) -> dict[str, tuple[str, int]]:
    """The roles of the outline's table: for each, the cell with its model and effort.

    The table is the one whose header begins with the cell "Role". Each role is given with
    the line of its row.
    """
    roles: dict[str, tuple[str, int]] = {}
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
            roles[cells[0]] = (cells[1], number)
    return roles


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
        sentences = re.split(r"(?<=\.)\s+", cell)
        for word in BY_CLASS[role]:
            said = " ".join(s for s in sentences if re.search(rf"\b{word}\b", s))
            wanted[f"{stem}-{word}"] = (role, said)
    return wanted


def check_roles(outline: Document, files: dict[str, Document]) -> list[Failure]:
    """Holds the role files to the outline's table of roles.

    `files` has each role file by its name without the ending.
    """
    failures: list[Failure] = []
    roles = role_table(outline.text)
    if not roles:
        missing = 'no table whose header begins with "Role" was found'
        return [Failure(CHECK, outline.path, 0, missing)]
    wanted = file_names(roles)

    for stem in sorted(set(wanted) - set(files)):
        role = wanted[stem][0]
        message = f"the role \"{role}\" has no file `{stem}.md`"
        failures.append(Failure(CHECK, outline.path, roles[role][1], message))

    for stem in sorted(files):
        found = files[stem]

        def fail(line: int, message: str) -> None:
            failures.append(Failure(CHECK, found.path, line, message))

        if stem not in wanted:
            fail(0, "the outline's table of roles has no role that this file is for")
            continue
        role, said = wanted[stem]
        fields = frontmatter(found.text)
        if fields is None:
            fail(1, "a role file opens with its fields, between two lines of three dashes")
            continue
        for key in FIELDS:
            if not fields.get(key, ("", 0))[0]:
                fail(1, f"a role file states its `{key}`")
        if "name" in fields and fields["name"][0] != stem:
            given, line = fields["name"]
            fail(line, f"the file is `{stem}.md`, and its name is `{given}`")
        for key in ("model", "effort"):
            value, line = fields.get(key, ("", 0))
            wording = rf"\b{re.escape(value)}\b" + (r" effort\b" if key == "effort" else "")
            if value and not re.search(wording, said, re.I):
                fail(
                    line,
                    f"its {key} is `{value}`, and the outline says of the role \"{role}\": {said}",
                )
        tools, line = fields.get("tools", ("", 0))
        if tools and not TOOL_LIST.match(tools):
            fail(line, "its tools are names with a comma and a space between, and nothing else")
        for tool in tools.split(", ") if TOOL_LIST.match(tools) else ():
            if tool in STARTS_AGENTS:
                fail(line, "no role starts another agent: only the lead does")
            elif tool not in TOOLS:
                fail(line, f"`{tool}` is not among the tools that the gate knows to start no agent")
        if "isolation" in fields:
            fail(
                fields["isolation"][1],
                "the lead makes each unit's working copy, and no role file asks the runner for one",
            )
    return failures


def check(root: Path) -> list[Failure]:
    """Runs the checks of the role files under `root`."""
    outline = root / OUTLINE
    if not outline.is_file():
        return [Failure(CHECK, OUTLINE, 0, "the file is missing")]
    files = {
        path.stem: Document(path.name, f"{ROLE_FILES}/{path.name}", path.read_text())
        for path in sorted((root / ROLE_FILES).glob("*.md"))
    }
    return check_roles(Document("README.md", OUTLINE, outline.read_text()), files)
