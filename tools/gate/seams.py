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

Where a command is looked for depends on the folders that the unit writes in, its harness
left out, and on how section 3 of its file writes the command. Six kinds are taught, and
`kind_of` asks them in the order they are given here: the first that fits is the kind.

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

The other three are of a unit that writes in `crates/` or `src-tauri/` (`CORE_FOLDERS`), and
are looked for in the files of those folders and in the bindings, of those that git tracks
or would track. Each such file is read with its comments left out, so that a doc comment
that names a command is not taken for it, and a function of Rust is looked for outside the
string literals too, so that a message that names one is not taken for the function.

- **A command of the Rust core** (`CORE`): section 3 writes the name with brackets after
  it, as `pad_enter(rect, gestures)`, and the first such place gives the arguments. A
  question mark after an argument, as in `learner_calibration(id?)`, says that a call may
  leave it out, and is no part of its name. File 00 section 9 names the commands that the
  web view calls, and file 02 section 3.2 some that the core alone calls. Both are Rust
  functions of the command's name, and a script cannot read from the text which are opened
  to the web view, so one kind holds both: what crosses is tried by each unit's tests. The
  code is every file ending `.rs` that has a folder `src` on its path, under the unit's own
  folders of `CORE_FOLDERS`: `crates/learner/src/store.rs` and
  `src-tauri/src/bin/bindings.rs` are read, and `src-tauri/build.rs`, a crate's
  `tests/` and the crates of other units are not. At least one function of the name is
  written there, free or a method, as a definition or as a trait's declaration of it with
  no body, and every one takes the text's arguments: their names stand among the names of
  its parameters, in the text's order. A declaration with nothing behind it passes here,
  and fails the unit's tests at once. Other parameters may stand
  before, between and after them, since the core hands a function what no caller writes,
  such as Tauri's state or window. A parameter's name is what stands before its first
  colon, read without `mut`, without the `r#` of a raw identifier, as Rust writes `r#loop`
  for a name that is one of its keywords, and without leading underscores, as Rust writes
  `_id` for a name not used yet. A receiver, `self` in any of its forms, is no parameter
  here, and a pattern, as `State(core): State<'_, Core>`, has no name and is passed over.
- **A developer tool** (`TOOL`): the name is two words in small letters, a program and its
  sub-command, as `learner captures`, and section 3 writes the two words as one span of
  code. A hook of the pipeline, which the text writes as "the `layout` hook", is therefore
  no tool. The unit writes in no folder under `speech/`, since the speech package's own
  program has sub-commands of two words, as `speech install`. A program of the Rust core is
  a binary that Cargo finds by itself, whose root file is `src/bin/<program>.rs` or
  `src/bin/<program>/main.rs` in one of the unit's folders of `CORE_FOLDERS`. One such file
  is there, and it writes the sub-command's word out as a whole plain string literal, as
  `"captures"`. That is a convention of this check, as `OPERATIONS` is, so that a script
  can read which sub-commands a program has.
- **An event** (`EVENT`): the name is one word, a colon and one word, as `lesson:step`,
  and section 3 writes it whole as code. File 00 section 9 has the types that cross to the
  web view defined in Rust and generated for it, into `BINDINGS`, and the crate that
  generates them writes each event that the interface collects into the constant `events`
  of that file, under its name as a string literal. The file is there and holds the name as
  a whole string literal. Where in the file it stands is not held, since the form of the
  file is the generating crate's; a test of `00.b` holds that the file is what the Rust
  code generates.

Whatever fits none of these (`UNTAUGHT`) fails, so that no command passes unseen because
the gate did not know its kind. Among them are a hook of the pipeline's `build`; a name of
two words of a unit that writes in `speech/`, alone or among other folders; a name of a
unit that writes in `crates/` or `src-tauri/` that section 3 writes in none of the three
forms above, as one word with no brackets; and whatever a unit builds that writes in none
of `pipeline/`, `speech/`, `crates/` and `src-tauri/`. The check is taught the kind before
the unit is joined.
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
# The folders of the Rust core, of which a unit of the last three kinds writes in one.
CORE_FOLDERS = ("crates/", "src-tauri/")
# The types that are generated from the Rust code for the web view.
BINDINGS = "app/src/lib/bindings.ts"

# The kinds of command, as the docstring has them, in the order that `kind_of` asks them.
PIPELINE = "a sub-command of the pipeline"
FUNCTION = "a function of the speech package"
OPERATION = "an operation of the speech service"
CORE = "a command of the Rust core"
TOOL = "a developer tool"
EVENT = "an event"
UNTAUGHT = "a kind not taught"

# The forms of the names of a developer tool and of an event, which tell them from the
# other kinds; and the form of the word of a sub-command, by which the failure of a tool
# lists the literals that a root file holds.
TOOL_NAME = re.compile(r"[a-z]+ [a-z]+")
EVENT_NAME = re.compile(r"[a-z][a-z0-9_]*:[a-z][a-z0-9_]*")
WORD = re.compile(r"[a-z]+")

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
    flat, _ = flatten(worklist.without_fences(text))
    # The first place that writes the name with brackets after it, which gives the arguments.
    call = re.search(rf"`({re.escape(name)}\([^`]*\))`", flat)
    if any(folder.startswith("pipeline/") for folder in folders):
        found = PIPELINE_SECTION.search(text)
        for _, cell in worklist.command_cells(found.group()) if found is not None else ():
            for span in re.findall(r"`([^`]+)`", cell):
                # The cell of a hook, "The `layout` hook", has no span that is the hook's name.
                if worklist.bare(span) == name:
                    return PIPELINE, span
    elif folders and all(folder.startswith("speech/") for folder in folders):
        if call is not None:
            return FUNCTION, call.group(1)
        if re.fullmatch(r"[a-z][a-z0-9_]*", name) and name in worklist.written_in(text):
            return OPERATION, name
    if core_folders(folders):
        if call is not None:
            return CORE, call.group(1)
        spans = set(re.findall(r"`([^`]+)`", flat))
        speech = any(folder.startswith("speech/") for folder in folders)
        if TOOL_NAME.fullmatch(name) and name in spans and not speech:
            return TOOL, name
        if EVENT_NAME.fullmatch(name) and name in spans:
            return EVENT, name
    return UNTAUGHT, name


def core_folders(folders: Iterable[str]) -> tuple[str, ...]:
    """Those of the folders that are of the Rust core."""
    return tuple(folder for folder in folders if folder.startswith(CORE_FOLDERS))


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


# ---------------------------------------------------------------------------------------
# Reading the code of the Rust core and the bindings
# ---------------------------------------------------------------------------------------

# Where a comment or a literal of Rust may begin: a comment of either form; a raw string,
# with any number of `#`, or a byte or C string, each with a prefix that begins a word, as
# `r#"`, `br"` or `b"`; a plain string; and a quotation mark, which opens a character
# literal or a lifetime.
RUST_OPENS = re.compile(r'//|/\*|(?<!\w)(?:[bc]?r(#*)"|[bc]")|"|\'')
# A character literal where a quotation mark opens one: `'a'`, `'"'`, `'\''`, `'\u{7FFF}'`.
# Anything else it opens is a lifetime or a label, `'a`, `'_` or `'static`, which is code.
RUST_CHARACTER = re.compile(r"'(?:\\[^\n]+?|[^\\'\n])'")
# What a string literal holds, up to the quotation mark that closes it.
RUST_STRING = re.compile(r'(?:[^"\\]|\\.)*', re.S)
# The marks of a block comment, which nest in Rust.
RUST_COMMENT = re.compile(r"/\*|\*/")
NOT_NEWLINE = re.compile(r"[^\n]")


@dataclass(frozen=True)
class Rust:
    """A file of Rust as the check reads it."""

    code: str  # its comments and literals blanked, line for line, so a place in it is one of the file
    plain: tuple[str, ...]  # what each plain string literal holds, as written between its quotes


def blank(text: str) -> str:
    """The text with every character but a newline made a space."""
    return NOT_NEWLINE.sub(" ", text)


def read_rust(text: str) -> Rust:
    """A file of Rust with its comments and literals left out, and its plain strings."""
    kept: list[str] = []
    plain: list[str] = []
    place = 0
    while (found := RUST_OPENS.search(text, place)) is not None:
        kept.append(text[place : found.start()])
        start, opened = found.start(), found.group()
        if opened == "//":
            end = text.find("\n", start)
            end = len(text) if end < 0 else end
        elif opened == "/*":
            depth, end = 0, len(text)
            for mark in RUST_COMMENT.finditer(text, start):
                depth += 1 if mark.group() == "/*" else -1
                if depth == 0:
                    end = mark.end()
                    break
        elif opened == "'":
            character = RUST_CHARACTER.match(text, start)
            if character is None:
                kept.append(opened)  # a lifetime, which is code
                place = found.end()
                continue
            end = character.end()
        elif found.group(1) is not None:
            close = text.find('"' + found.group(1), found.end())
            end = len(text) if close < 0 else close + 1 + len(found.group(1))
        else:
            inside = RUST_STRING.match(text, found.end())
            assert inside is not None  # it matches the empty text
            end = min(inside.end() + 1, len(text))
            if opened == '"':
                plain.append(inside.group())
        kept.append(blank(text[start:end]))
        place = end
    kept.append(text[place:])
    return Rust("".join(kept), tuple(plain))


# The brackets of Rust's code, of all four kinds, and its commas and colons, with two marks
# that hold the sign of one and are neither: the arrow `->` of a type, as in
# `impl Fn(u8) -> u8`, which closes no angle bracket, and the two colons of a path.
RUST_MARKS = re.compile(r"->|::|[()\[\]{}<>,:]")
OPENING = frozenset("([{<")
CLOSING = frozenset(")]}>")
# A receiver of a method: `self`, `mut self`, `&self`, `&mut self`, `&'a mut self`. It stands
# before a colon where its type is given, as `self: Box<Self>`.
RECEIVER = re.compile(r"(?:&\s*(?:'\w+\s*)?)?(?:mut\s+)?self")
IDENTIFIER = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
NOT_SPACE = re.compile(r"\S")


def beyond_space(code: str, place: int) -> int:
    """The first place from `place` on that is not white space, or the end of the code."""
    found = NOT_SPACE.search(code, place)
    return found.start() if found is not None else len(code)


def closing(code: str, start: int) -> int:
    """The place just after the bracket that closes the one that opens at `start`, or the
    end of the code where none does."""
    depth = 0
    for mark in RUST_MARKS.finditer(code, start):
        if mark.group() in OPENING:
            depth += 1
        elif mark.group() in CLOSING:
            depth -= 1
            if depth == 0:
                return mark.end()
    return len(code)


def outside(code: str, wanted: str) -> list[int]:
    """The places of `wanted`, a comma or a colon, that stand outside every bracket."""
    depth = 0
    places: list[int] = []
    for mark in RUST_MARKS.finditer(code):
        if mark.group() in OPENING:
            depth += 1
        elif mark.group() in CLOSING:
            depth -= 1
        elif mark.group() == wanted and depth == 0:
            places.append(mark.start())
    return places


def parameter_name(parameter: str) -> str | None:
    """The name of one parameter of a function, or nothing where it is a receiver or a
    pattern that is no plain name."""
    parameter = parameter.strip()
    while parameter.startswith("#") and "[" in parameter:  # an attribute
        parameter = parameter[closing(parameter, parameter.index("[")) :].strip()
    colons = outside(parameter, ":")
    before = parameter[: colons[0]].strip() if colons else parameter
    if not colons or RECEIVER.fullmatch(before):
        return None
    name = re.sub(r"^mut\s+", "", before).removeprefix("r#").lstrip("_")
    return name if IDENTIFIER.fullmatch(name) else None


def definitions(name: str, code: str) -> list[tuple[int, list[str]]]:
    """Each function of that name that the code writes, as a definition or as a trait's
    declaration of it, by its line, with the names of its parameters in order: `fn` and the
    name, an optional list of generics in angle brackets, and the parameters in brackets."""
    found: list[tuple[int, list[str]]] = []
    for match in re.finditer(rf"\bfn\s+{re.escape(name)}\b", code):
        place = beyond_space(code, match.end())
        if code.startswith("<", place):
            place = beyond_space(code, closing(code, place))
        if not code.startswith("(", place):
            continue
        listed = code[place + 1 : closing(code, place) - 1]
        cuts = [-1, *outside(listed, ","), len(listed)]
        names = [parameter_name(listed[cut + 1 : after]) for cut, after in zip(cuts, cuts[1:])]
        found.append((code.count("\n", 0, match.start()) + 1, [name for name in names if name is not None]))
    return found


# Where a comment or a literal of TypeScript may begin. A template literal is passed over
# to its closing mark, and a regular expression is not told from a division: the generated
# bindings hold neither a template in a template nor a regular expression.
SCRIPT_OPENS = re.compile(r"//|/\*|[\"'`]")
SCRIPT_STRINGS = {mark: re.compile(rf"(?:[^{mark}\\]|\\.)*", re.S) for mark in "\"'`"}


def script_strings(text: str) -> list[str]:
    """What each string literal of a file of TypeScript holds, as written between its
    quotes, its comments left out."""
    strings: list[str] = []
    place = 0
    while (found := SCRIPT_OPENS.search(text, place)) is not None:
        opened = found.group()
        if opened == "//":
            end = text.find("\n", found.end())
            place = len(text) if end < 0 else end
        elif opened == "/*":
            end = text.find("*/", found.end())
            place = len(text) if end < 0 else end + 2
        else:
            inside = SCRIPT_STRINGS[opened].match(text, found.end())
            assert inside is not None  # it matches the empty text
            place = min(inside.end() + 1, len(text))
            if opened != "`":
                strings.append(inside.group())
    return strings


def reads(seam: Seam, path: str) -> bool:
    """Whether the check reads the file at `path` for the command `seam`, of the last three
    kinds: a source of the Rust core, the root file of a program, or the bindings."""
    folders = core_folders(seam.folders)
    if seam.kind == CORE:
        return path.endswith(".rs") and any(
            path.startswith(folder) and "src" in path[len(folder) :].split("/")[:-1] for folder in folders
        )
    if seam.kind == TOOL:
        return path in roots(seam)
    return seam.kind == EVENT and path == BINDINGS


def roots(seam: Seam) -> list[str]:
    """The paths at which Cargo would find the root file of the program of a developer tool,
    in the folders of the Rust core that its unit writes in."""
    program = seam.name.split(" ")[0]
    return [f"{folder}src/bin/{program}{end}" for folder in core_folders(seam.folders) for end in (".rs", "/main.rs")]


def wrong_core(seam: Seam, sources: Mapping[str, Rust]) -> str | None:
    """Holds a command of the Rust core to the text, by the sources of its unit's folders."""
    name, _, rest = seam.written.partition("(")
    wanted = [argument.removesuffix("?").strip() for argument in split_arguments(rest.removesuffix(")"))]
    found = [
        (path, line, names)
        for path, read in sorted(sources.items())
        if reads(seam, path)
        for line, names in definitions(name, read.code)
    ]
    if not found:
        return (
            f"no file ending `.rs` in a folder `src` under {listing(core_folders(seam.folders))} writes a "
            "function of that name, as a definition or as a trait's declaration of it, comments and string "
            "literals left out"
        )

    def in_order(names: list[str]) -> bool:
        left = iter(names)
        return all(argument in left for argument in wanted)

    wrong = [f"`{path}` line {line}: {listing(names)}" for path, line, names in found if not in_order(names)]
    if not wrong:
        return None
    return (
        f"the text gives it the arguments {listing(wanted)}, in that order, which do not stand in that order "
        f"among the names of the parameters of {'; nor of '.join(wrong)}"
    )


def wrong_tool(seam: Seam, sources: Mapping[str, Rust]) -> str | None:
    """Holds a developer tool to the root file of its program."""
    program, word = seam.name.split(" ")
    looked = roots(seam)
    there = [path for path in looked if path in sources]
    if not there:
        return (
            f"no root file of a program `{program}`, from which Cargo would build a binary of that name, is among "
            f"the files that git tracks or would track: none of {listing(looked)} is there"
        )
    if len(there) > 1:
        return (
            f"the program `{program}` has {len(there)} root files, {listing(there)}, where one is looked for, "
            "and the check cannot tell which of them is the program's"
        )
    plain = sources[there[0]].plain
    if word in plain:
        return None
    words = listing(dict.fromkeys(literal for literal in plain if WORD.fullmatch(literal)))
    return (
        f"`{there[0]}`, the root file of the program `{program}`, holds no plain string literal `\"{word}\"` "
        "outside its comments, which is how the program writes out the word of each of its sub-commands for "
        f"this check: of one word in small letters it holds {words}"
    )


def wrong_event(name: str, bindings: list[str] | None) -> str | None:
    """Holds an event to the string literals of the bindings, or to nothing where the file
    is not there."""
    if bindings is None:
        return f"there is no `{BINDINGS}`, the types generated from the Rust code, which would name the event"
    if name in bindings:
        return None
    events = listing(dict.fromkeys(literal for literal in bindings if EVENT_NAME.fullmatch(literal)))
    return (
        f"`{BINDINGS}`, the types generated from the Rust code, holds no string literal `\"{name}\"` outside its "
        f"comments, as it would where the interface collects the event: of an event's form it holds {events}"
    )


def wrong_kind(folders: tuple[str, ...]) -> str:
    return (
        "the check has not been taught where to find a command of this kind, of a unit that writes in "
        f"{listing(folders)}: tools/gate/seams.py is taught the kind before the unit is joined"
    )


# ---------------------------------------------------------------------------------------
# The check
# ---------------------------------------------------------------------------------------


def check_seams(
    seams: list[Seam], commands: Callable[[], Commands], modules: Mapping[str, str], sources: Mapping[str, str]
) -> list[Failure]:
    """A failure for each command that the code does not have as the text gives it, on the
    line of its unit's `builds`.

    `commands` makes the parser of the pipeline. It is called once, and only where one of the
    commands is the pipeline's. Where it raises `NoParser`, that is one failure on `CLI`, and
    nothing is said of the pipeline's commands. `modules` holds the text of each module under
    `MODULES`, by its path. `sources` holds the text of each file of the Rust core and of the
    bindings that is there, by its path: each command of the last three kinds is looked for
    in those of them that `reads` gives it."""
    failures: list[Failure] = []
    made: Commands | None = None
    if any(seam.kind == PIPELINE for seam in seams):
        try:
            made = commands()
        except NoParser as error:
            message = f"the parser of the command `pipeline` cannot be made, so no sub-command can be looked for: {error}"
            failures.append(Failure(CHECK, CLI, 0, message))
    rust = {path: read_rust(text) for path, text in sources.items() if path.endswith(".rs")}
    bindings = script_strings(sources[BINDINGS]) if BINDINGS in sources else None
    for seam in seams:
        if seam.kind == PIPELINE:
            wrong = wrong_subcommand(seam.written, made) if made is not None else None
        elif seam.kind == FUNCTION:
            wrong = wrong_function(seam.written, modules)
        elif seam.kind == OPERATION:
            wrong = wrong_operation(seam.name, modules)
        elif seam.kind == CORE:
            wrong = wrong_core(seam, rust)
        elif seam.kind == TOOL:
            wrong = wrong_tool(seam, rust)
        elif seam.kind == EVENT:
            wrong = wrong_event(seam.name, bindings)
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
    # Only what the kinds in hand are looked for in is read. The check `network` names a file
    # of these that is not UTF-8.
    kinds = {seam.kind for seam in seams}
    python = toolchain.files_of(root, [MODULES]) if kinds & {FUNCTION, OPERATION} else []
    modules = {name: network.read(root, name)[0] for name in python if name.endswith(".py")}
    folders = sorted({folder for seam in seams if seam.kind in (CORE, TOOL) for folder in core_folders(seam.folders)})
    core = toolchain.files_of(root, folders) + (toolchain.files_of(root, [BINDINGS]) if EVENT in kinds else [])
    sources = {
        name: network.read(root, name)[0]
        for name in dict.fromkeys(core)
        if any(reads(seam, name) for seam in seams) and (root / name).is_file()
    }
    return check_seams(seams, lambda: read_commands(root / "pipeline"), modules, sources)
