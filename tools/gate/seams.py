"""The gate's check of the seams. Check name: `seams`.

A seam is a command that one unit builds and another calls. `docs/orchestration/README.md`
section 6 has the rule: every command that a joined unit builds, by the work list, exists
in the code under the name, and with the arguments, that section 3 of its file gives it.
The check looks at the units that have a line in `acceptance/joined.tsv`, and at those in
flight that `--tests` names in this run as well. That goes beyond the outline's sentence,
by the lead's decision: a builder's own run of the gate then finds a command that is
missing or misnamed, and the join is not the first to find it. The signatures are in place
before the unit's first test is written, so the check holds of empty bodies too. A unit
that is neither joined nor in flight is not looked at.

Where a command is looked for depends on the folder that the unit writes in, and on how
section 3 of its file writes the command. Three kinds are taught.

- **A sub-command of the pipeline** (`PIPELINE`): the unit writes in `pipeline/`, alone or
  among other folders, and the tables of section 3.1 of its file, which is headed
  "Pipeline", give the command. So `build` of `01.9`, which writes in `src-tauri/` too, is
  one. The cell is read word by word: a word in small letters is a step of the path of
  sub-commands, a word in capitals an argument given by place, which a call may leave out
  where it stands in square brackets, and a word that begins with two hyphens an option.
  The code is read by making the parser that `parser()` of `CLI` returns. The path exists,
  its arguments by place open with those of the text, in their order, each option of the
  text exists, and nothing is required that the text does not give, by this sub-command or
  by a parser above it on the path, whether as one argument or as one of a group of which a
  call must give one. A parser above takes nothing by place but the sub-command, since a
  word of the call would be taken for it. Any other option or argument passes, since the
  text does not list them all in one place.
- **A function of the speech package** (`FUNCTION`): the unit writes in `speech/` alone,
  and section 3 writes the name with brackets after it, as `track(audio, range)`. The first
  such place gives the arguments. One function of that name is defined at the top level of
  a module under `MODULES`, and not with `async def`; its parameters open with those of the
  text, in their order, and any other has a default.
- **An operation of the speech service** (`OPERATION`): the unit writes in `speech/` alone,
  and section 3 writes the name with no brackets and as one word, as `ping`. The operation
  is a key of the dictionary `OPERATIONS`, which `SERVICE` writes out in place at its top
  level. The check sets that convention, so that a script can read which operations the
  service has. The fields of a request are given in prose, and are not held: the unit's
  tests try them.

Every other kind (`UNTAUGHT`) fails, so that no command passes unseen because the gate did
not know its kind: a hook of the pipeline's `build`, and whatever a unit that writes in
`crates/`, `src-tauri/` or `app/` builds, but for the sub-commands of the pipeline above.
That holds of a unit that writes in `speech/` too, since a name with brackets may then be a
command of the Rust core. The check is taught the kind before the unit is joined.
"""

from __future__ import annotations

import ast
import json
import re
import subprocess
from collections.abc import Callable, Collection, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

import network
import toolchain
import units
import worklist
from documents import Document, Failure, flatten, load_architecture, section, split_arguments

CHECK = "seams"
CLI = "pipeline/src/pipeline/cli.py"
MODULES = "speech/src/speech"
SERVICE = f"{MODULES}/service.py"

# The kinds of command, as the docstring has them.
PIPELINE = "a sub-command of the pipeline"
FUNCTION = "a function of the speech package"
OPERATION = "an operation of the speech service"
UNTAUGHT = "a kind not taught"

# Section 3.1 of a file whose section 3.1 gives commands of the pipeline, within the text of
# its section 3. Files 01, 05, 08 and 09 have one. Under any other heading a section 3.1
# gives commands of the Rust core, as file 04's does, which has a unit that writes in
# `pipeline/` too.
PIPELINE_SECTION = re.compile(r"^### 3\.1 Pipeline\b.*?(?=^### |\Z)", re.M | re.S)

# Run in the pipeline's environment: prints, as JSON, each path of sub-commands of the
# parser with its arguments, each by the fields of `Argument`. Its name is the one that the
# parser's help gives it. Sub-commands are an argument by place of the parser that has them,
# as argparse keeps them.
#
# The check takes what is printed as said in good faith. A module that prints a parser of
# its own making as it is imported, and ends the process, would pass: that is a builder
# deceiving the gate, and the review of the unit's code is there to find it.
PRINT_COMMANDS = """\
import argparse, json
from pipeline.cli import parser

def walk(made, path, found):
    groups = [group._group_actions for group in made._mutually_exclusive_groups if group.required]
    found[" ".join(path)] = [
        {
            "name": action.metavar if isinstance(action.metavar, str) else action.dest.upper(),
            "options": list(action.option_strings),
            "required": bool(action.required),
            "steps": isinstance(action, argparse._SubParsersAction),
            "one_of": next((number for number, group in enumerate(groups, 1) if action in group), 0),
        }
        for action in made._actions
    ]
    for action in made._actions:
        if isinstance(action, argparse._SubParsersAction):
            for word, under in action.choices.items():
                walk(under, [*path, word], found)
    return found

print(json.dumps(walk(parser(), [], {})))
"""
# The parser is made in a moment. A `parser()` that takes longer than this, in seconds, is
# stopped, and could not be made.
TIME_LIMIT = 300


@dataclass(frozen=True)
class Seam:
    """One command that a unit builds, and how section 3 of the unit's file writes it."""

    unit: str
    line: int  # the line of the unit's `builds` in the work list
    name: str
    kind: str
    written: str  # with its arguments, where the text gives them
    folders: tuple[str, ...]  # those the unit writes in, its harness left out


@dataclass(frozen=True)
class Argument:
    """One argument of a sub-command, as the parser has it."""

    name: str
    options: tuple[str, ...] = ()  # empty for an argument given by place
    required: bool = True
    steps: bool = False  # whether it is the place of the next word of the path
    # The number of the group it is in, where a call must give one of the group, or 0.
    # argparse calls no argument of such a group required.
    one_of: int = 0


# The arguments of each sub-command, by its path: `clips ingest`. The empty path is that of
# the command `pipeline` itself.
Commands = Mapping[str, list[Argument]]


class NoParser(Exception):
    """The parser of the command `pipeline` cannot be made, for the reason given."""


# ---------------------------------------------------------------------------------------
# What the text gives
# ---------------------------------------------------------------------------------------


def read_seams(architecture: Mapping[str, Document], work_list: Document, looked_at: Collection[str]) -> list[Seam]:
    """The commands that the units of `looked_at` build, by the work list, each with its
    kind and as section 3 of the unit's file writes it."""
    seams: list[Seam] = []
    entries, _ = worklist.parse(work_list)
    for entry in entries:
        if entry.name not in looked_at:
            continue
        document = architecture.get(entry.file or "")
        text = section(document.text, "3") if document is not None else ""
        folders = tuple(folder for folder in entry.spans("writes") if not folder.startswith(worklist.HARNESSES))
        for name in entry.spans("builds"):
            kind, written = kind_of(name, folders, text)
            seams.append(Seam(entry.name, entry.at("builds"), name, kind, written, folders))
    return seams


def kind_of(name: str, folders: tuple[str, ...], text: str) -> tuple[str, str]:
    """The kind of a command, by the folders that its unit writes in and by `text`, section 3
    of the unit's file, and the command as that section writes it."""
    if any(folder.startswith("pipeline/") for folder in folders):
        found = PIPELINE_SECTION.search(text)
        for _, cell in worklist.command_cells(found.group()) if found is not None else ():
            for span in re.findall(r"`([^`]+)`", cell):
                # The cell of a hook, "The `layout` hook", has no span that is the hook's name.
                if worklist.bare(span) == name:
                    return PIPELINE, span
    elif folders and all(folder.startswith("speech/") for folder in folders):
        flat, _ = flatten(worklist.without_fences(text))
        call = re.search(rf"`({re.escape(name)}\([^`]*\))`", flat)
        if call is not None:
            return FUNCTION, call.group(1)
        if re.fullmatch(r"[a-z][a-z0-9_]*", name) and name in worklist.written_in(text):
            return OPERATION, name
    return UNTAUGHT, name


# ---------------------------------------------------------------------------------------
# What the code has. Each of these gives what is wrong with one command, or nothing, as the
# end of a sentence that begins with the unit and the command.
# ---------------------------------------------------------------------------------------


def listing(names: Iterable[str]) -> str:
    """The names as code with commas between, or the word none where there is none."""
    return ", ".join(f"`{name}`" for name in names) or "none"


def unmet(shown: str, arguments: list[Argument], given: list[Argument]) -> str | None:
    """What the parser of the sub-command `shown` requires beyond the arguments that a call
    gives it, as the text writes the command."""

    def names(some: list[Argument]) -> str:
        return listing(argument.options[-1] if argument.options else argument.name for argument in some)

    single = [argument for argument in arguments if argument.required and argument not in given]
    needs = [names(single)] if single else []
    for number in sorted({argument.one_of for argument in arguments} - {0, *(argument.one_of for argument in given)}):
        needs.append("one of " + names([argument for argument in arguments if argument.one_of == number]))
    if not needs:
        return None
    return (
        f"the parser of `{CLI}` requires {' and '.join(needs)} of `{shown}`, which a call may leave out as the "
        "text writes the command"
    )


def wrong_subcommand(written: str, commands: Commands) -> str | None:
    """Holds a sub-command of the pipeline to the text, by the parser's own arguments."""
    words = written.split(" ")
    path = [word for word in words if re.match(r"[a-z]", word)]
    options = [word for word in words if word.startswith("--")]
    places = [word for word in words if word not in path and word not in options]
    if " ".join(path) not in commands:
        above = path[:-1]
        while " ".join(above) not in commands:
            above.pop()
        under = [other.split(" ")[-1] for other in commands if other and other.split(" ")[:-1] == above]
        where = f"`{' '.join(['pipeline', *above])}`"
        return f"the parser of `{CLI}` has no such sub-command: under {where} it has {listing(under)}"

    shown = f"`{' '.join(path)}`"
    arguments = commands[" ".join(path)]
    by_place = [argument for argument in arguments if not argument.options]
    wanted = [word.strip("[]") for word in places]
    have = [argument.name for argument in by_place]
    if have[: len(wanted)] != wanted:
        return (
            f"the text gives it the arguments by place {listing(wanted)}, in that order, "
            f"where the parser of `{CLI}` gives {shown} {listing(have)}"
        )
    known = [option for argument in arguments for option in argument.options]
    lacking = [option for option in options if option not in known]
    if lacking:
        return f"the parser of `{CLI}` gives {shown} no option {listing(lacking)}: it has {listing(known)}"

    # Each parser above it on the path, which the call gives the next word of the path alone.
    for end in range(len(path)):
        higher = commands[" ".join(path[:end])]
        group = " ".join(["pipeline", *path[:end]])
        strays = [argument.name for argument in higher if not argument.options and not argument.steps]
        if strays:
            return (
                f"the parser of `{CLI}` has `{group}` take {listing(strays)} by place beside the sub-command, "
                "where the text writes no such word"
            )
        wrong = unmet(group, higher, [argument for argument in higher if argument.steps])
        if wrong is not None:
            return wrong
    given = [argument for argument, word in zip(by_place, places) if not word.startswith("[")]
    given += [argument for argument in arguments if set(argument.options) & set(options)]
    return unmet(" ".join(["pipeline", *path]), arguments, given)


def tree_of(text: str) -> ast.Module | None:
    """A module as Python reads it, or nothing where it cannot: the package's own tools say
    what is wrong with it."""
    try:
        return ast.parse(text)
    except (SyntaxError, ValueError):
        return None


def wrong_function(written: str, modules: Mapping[str, str]) -> str | None:
    """Holds a function of the speech package to the text, by the modules' own source."""
    name, _, rest = written.partition("(")
    wanted = list(split_arguments(rest.removesuffix(")")))
    found: list[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]] = []
    unread: list[str] = []
    for path, text in modules.items():
        tree = tree_of(text)
        if tree is None:
            unread.append(path)
            continue
        functions = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        found += [(path, node) for node in functions if node.name == name]
    if not found:
        wrong = f"no module under `{MODULES}/` defines a function of that name at its top level"
        return wrong + (f", and {listing(unread)} cannot be read as Python" if unread else "")
    if len(found) > 1:
        places = ", ".join(f"`{path}` line {node.lineno}" for path, node in found)
        return f"{len(found)} functions of that name are defined under `{MODULES}/`, where one is looked for: {places}"

    path, node = found[0]
    where = f"`{path}` line {node.lineno}"
    if isinstance(node, ast.AsyncFunctionDef):
        return f"{where} defines it with `async def`, so that a plain call, as the text writes it, gives no result"
    by_place = [*node.args.posonlyargs, *node.args.args]
    have = [parameter.arg for parameter in by_place]
    if have[: len(wanted)] != wanted:
        return (
            f"the text gives it the parameters {listing(wanted)}, in that order, "
            f"where {where} gives it {listing(have)}"
        )
    required = have[: len(have) - len(node.args.defaults)]
    required += [
        parameter.arg
        for parameter, default in zip(node.args.kwonlyargs, node.args.kw_defaults, strict=True)
        if default is None
    ]
    more = [parameter for parameter in required if parameter not in wanted]
    if more:
        return f"{where} gives it {listing(more)} with no default, so the call that the text writes is not a whole one"
    return None


def wrong_operation(name: str, modules: Mapping[str, str]) -> str | None:
    """Holds an operation of the speech service to the table that the service keeps them in."""
    if SERVICE not in modules:
        return f"there is no `{SERVICE}`, whose table `OPERATIONS` would hold the operation"
    tree = tree_of(modules[SERVICE])
    if tree is None:
        return f"`{SERVICE}`, whose table `OPERATIONS` would hold the operation, cannot be read as Python"
    assigned: list[ast.expr] = []
    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        if any(isinstance(target, ast.Name) and target.id == "OPERATIONS" for target in targets) and node.value is not None:
            assigned.append(node.value)
    if not assigned:
        return f"`{SERVICE}` assigns no `OPERATIONS` at its top level, the table that would hold the operation"
    table = assigned[-1]  # The last is what stands once the module is loaded.
    if not isinstance(table, ast.Dict):
        return (
            f"`OPERATIONS` of `{SERVICE}` line {table.lineno} is no dictionary written out in place, "
            "so a script cannot read which operations the service has"
        )
    keys = [key.value for key in table.keys if isinstance(key, ast.Constant) and isinstance(key.value, str)]
    if name not in keys:
        return (
            f"`OPERATIONS` of `{SERVICE}` line {table.lineno} has no key of that name written as a plain string: "
            f"it has {listing(keys)}"
        )
    return None


def wrong_kind(folders: tuple[str, ...]) -> str:
    return (
        "the check has not been taught where to find a command of this kind, of a unit that writes in "
        f"{listing(folders)}: tools/gate/seams.py is taught the kind before the unit is joined"
    )


# ---------------------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------------------


def check_seams(seams: list[Seam], commands: Callable[[], Commands], modules: Mapping[str, str]) -> list[Failure]:
    """A failure for each command that the code does not have as the text gives it, on the
    line of its unit's `builds`.

    `commands` makes the parser of the pipeline. It is called once, and only where one of the
    commands is the pipeline's. Where it raises `NoParser`, that is one failure on `CLI`, and
    nothing is said of the pipeline's commands. `modules` holds the text of each module under
    `MODULES`, by its path."""
    failures: list[Failure] = []
    made: Commands | None = None
    if any(seam.kind == PIPELINE for seam in seams):
        try:
            made = commands()
        except NoParser as error:
            message = f"the parser of the command `pipeline` cannot be made, so no sub-command can be looked for: {error}"
            failures.append(Failure(CHECK, CLI, 0, message))
    for seam in seams:
        if seam.kind == PIPELINE:
            wrong = wrong_subcommand(seam.written, made) if made is not None else None
        elif seam.kind == FUNCTION:
            wrong = wrong_function(seam.written, modules)
        elif seam.kind == OPERATION:
            wrong = wrong_operation(seam.name, modules)
        else:
            wrong = wrong_kind(seam.folders)
        if wrong is not None:
            failures.append(Failure(CHECK, worklist.WORK_LIST, seam.line, f"`{seam.unit}` builds `{seam.name}`, and {wrong}"))
    return failures


def read_commands(folder: Path, python: tuple[str, ...] = (*toolchain.UV, "python")) -> Commands:
    """The sub-commands of the parser that `parser()` of `pipeline.cli` returns, each with its
    arguments. `folder` is the package's, and `python` what runs a line of Python in its
    environment, offline. Raises `NoParser` with the last line printed where that fails.

    `-I` keeps the folder itself off the path that modules are found on, where `-c` would put
    it first: a `pipeline/pipeline/` or a `pipeline/json.py` would be read in place of the
    package that is installed or of Python's own module, which `uv run pipeline` does not do.
    The lines are given no standard input, so that a package that asks for some as it is
    imported fails at once and does not wait."""
    try:
        done = subprocess.run(
            [*python, "-I", "-c", PRINT_COMMANDS],
            cwd=folder,
            env=toolchain.offline_environment(),
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
            timeout=TIME_LIMIT,
        )
    except OSError as error:
        raise NoParser(f"`{python[0]}` could not be run: {error.strerror or error}") from error
    except subprocess.TimeoutExpired as error:
        raise NoParser(f"it did not end within {TIME_LIMIT // 60} minutes") from error
    try:
        printed = json.loads(done.stdout.splitlines()[-1])
    except (IndexError, ValueError):
        printed = None
    if done.returncode != 0 or not isinstance(printed, dict):
        raise NoParser((done.stderr.strip() or done.stdout.strip() or "it printed nothing").splitlines()[-1])
    return {
        path: [Argument(**{**fields, "options": tuple(fields["options"])}) for fields in arguments]
        for path, arguments in printed.items()
    }


def check(root: Path, in_flight: Collection[str] = ()) -> list[Failure]:
    """Runs the check on the repository at `root`, for the units that are joined and for
    those of `in_flight`."""
    path = root / worklist.WORK_LIST
    if not path.is_file():
        return []  # The checks of the work list say that it is missing.
    record = root / units.JOINED
    # A line of the record that cannot be read is reported by the checks of the tests.
    joined = units.read_joined(record.read_text())[0] if record.is_file() else {}
    architecture, _ = load_architecture(root)
    work_list = Document(path.name, worklist.WORK_LIST, path.read_text())
    seams = read_seams(architecture, work_list, {*joined, *in_flight})
    # The check `network` names a module that is not UTF-8.
    modules = {
        name: network.read(root, name)[0] for name in toolchain.files_of(root, [MODULES]) if name.endswith(".py")
    }
    return check_seams(seams, lambda: read_commands(root / "pipeline"), modules)
