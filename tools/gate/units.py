"""The gate's checks of the acceptance tests.

`acceptance/README.md` is the home of how a unit's tests are written down, and
`docs/orchestration/README.md` sections 4 and 6 say why they are kept as they are. This
file holds a unit's folder to both: the list of statements is well formed, every
statement has its test, the opening words stand in the unit's build step, the folder is
what the test writer committed, and the tests pass.

What is owed fails nothing, and is returned apart from the failures: a test that waits
for a unit not yet joined, a slow test with no result, a slow test whose result was made on
another tree than the one that stands, a check by hand with no result, a test that skipped
itself for a fetched file which is not there, and in a run of one unit (`--unit`) each other
unit of which a test that the whole gate runs was not run. A slow test's result names the commit it
was made on, and says nothing of a tree that differs from that commit outside `RESULTS`, where
the results are committed after it.

A test under `pipeline/` or `speech/` that needs a file under `data/` looks for it first, and
where it is not there skips itself with the reason `needs data: ` and the file's path from
the top of the tree: letters and digits of ASCII, `.`, `_`, `-` and `/`, beginning `data/`,
with no part `..`, and nothing after it but white space, which pytest leaves out of its report.
Such a skip fails, so that a tree where a file was not fetched does not pass in silence. Only
where the gate is told with `--no-data` that the tree has nothing fetched, and it finds nothing
at the path when it looks itself, is the test owed: it counts neither as passed nor as failed,
its statement is owed unless one of its tests failed, and the slow part writes no result for
it. Where something is at the path, the test failed, with the option or without it.

Every other skip is a failure: one with a reason of another form, a skip of a whole module as
it is collected (`allow_module_level`), and any skip under `tool/`, `rust/` or `web/`. A mark
over a test or over a module (`pytestmark`) is judged test by test, by its reason. A test that
pytest reports as an expected failure is no skip: under `acceptance/` it fails, with `--no-data`
or without, and among a package's own tests it is left to pass. In the trial of an empty
interface, a test of pytest that skipped never counts as one that failed on empty code: it did
not run, and that fails the trial unless the test is owed. The tests of a package's own are read
by `toolchain.py`.

All that a folder's runner printed in a run is kept under `target/gate/` (`kept`), with the
message of each failing test where the runner gives it only in its report, and each failure that
the run gives names that file, so that whoever reads a failure need not run the tests again.
"""

from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ElementTree
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from pathlib import Path

import progress
import tool_tests
import toolchain
import worklist
from documents import Document, Failure, flatten, load_architecture

CHECK = "tests"
OWED = "owed"
ACCEPTANCE = "acceptance"
LIST = "statements.md"
JOINED = f"{ACCEPTANCE}/joined.tsv"
RESULTS = "tools/gate/results"
HARNESSES = "harness"

# The folders of a unit's tests, one for each way of running them.
RUNNERS = ("tool", "pipeline", "speech", "rust", "web")

HEADING = re.compile(r"^# `([^`]+)` (\S.*)$")
ITEM = re.compile(r"^(\d{1,4})\. \*\*(.+?)\*\*")
HOW = re.compile(r"^   - (\S.*)$")
MORE = re.compile(r"^     (\S.*)$")
UNITS = r"`[^`]+`(?:, `[^`]+`)*"
TEST = re.compile(
    r"^test"
    r"(?:, passes on empty code: (?P<empty>.+?))?"
    rf"(?:, waits for (?P<waits>{UNITS}))?"
    r"(?P<slow>, slow)?$"
)
# A reason that itself holds a mark is a line whose marks are out of their order.
MARK_IN_REASON = re.compile(r", (?:slow\b|waits for `)")
BY_HAND = re.compile(r"^by hand: (?P<reason>.+)\. Result: `(?P<result>[^`]+)`$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")
STEP_LINE = re.compile(r"^(\d+)\. \*\*")

# How a test is found in a file of each kind, and how its name gives its number.
PYTHON_TEST = re.compile(r"^[ \t]*(?:async[ \t]+)?def[ \t]+(test\w*)[ \t]*\(", re.M)
RUST_TEST = re.compile(
    r"#\[(?:\w+::)*test\b[^\]]*\]\s*(?:#\[[^\]]*\]\s*)*"
    r"(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?fn\s+(\w+)"
)
WEB_TEST = re.compile(r"\b(?:test|it)(?:\.[a-z]+)*\(\s*(['\"`])((?:(?!\1).)*)\1")
PYTHON_NUMBER = re.compile(r"^test_s(\d{3})_\w")
RUST_NUMBER = re.compile(r"^s(\d{3})_\w")
WEB_NUMBER = re.compile(r"^s(\d{3}) \S")


class NoVerdict(Exception):
    """The gate cannot say whether the tests pass: a tool it needs is not there."""


@dataclass(frozen=True)
class Statement:
    """One statement of a unit's list, and how it is tried."""

    number: int
    line: int
    opening: str
    result: str | None = None  # for a check by hand, the file of its result
    empty: bool = False  # the test passes on code that does nothing
    waits: tuple[str, ...] = ()
    slow: bool = False

    @property
    def by_hand(self) -> bool:
        return self.result is not None


@dataclass(frozen=True)
class Test:
    """One test, as its file names it."""

    runner: str
    path: str
    line: int
    name: str
    number: int | None  # nothing where the name is not that of a statement


@dataclass
class Report:
    """What does not hold, and what is owed, and the seconds that each unit's each runner took.
    `unrun` holds, in a run of one unit, each other unit with a test that was not run."""

    failures: list[Failure] = field(default_factory=list)
    owed: list[Failure] = field(default_factory=list)
    seconds: dict[str, dict[str, float]] = field(default_factory=dict)
    unrun: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Skipped:
    """A test of pytest of which no case failed and at least one skipped."""

    paths: frozenset[str]  # The files that its cases skipped themselves for.
    other: bool = False  # Whether a case skipped with a reason of another form.


@dataclass(frozen=True)
class Unsaid:
    """The error of a `tool/` folder of which the process of a file, or more, ended without
    saying what became of its tests: a sentence for each such file, which is told whatever
    else fails in the folder, and the folder's other error, if it has one."""

    ended: tuple[str, ...]
    error: str | None = None

    def __str__(self) -> str:
        return "; ".join(self.ended + ((self.error,) if self.error is not None else ()))


# What ran a folder's tests gives back: each test's name with whether it passed, or that it
# skipped, and an error where the tests could not be run at all.
Outcome = tuple[dict[str, bool | Skipped], str | Unsaid | None]
Runner = Callable[[Path, str, str, list[int]], Outcome]
# What is given a line naming each part of the work as it begins: in the gate, `Progress.part`
# of `progress.py`, which writes it where standard error is a terminal.
Teller = Callable[[str], None]


def untold(line: str) -> None:
    """Gives the line to nobody, as for a run that no one watches."""


# ---------------------------------------------------------------------------------------
# The list of statements
# ---------------------------------------------------------------------------------------


def parse_list(path: str, text: str, unit: str) -> tuple[str, list[Statement], list[Failure]]:
    """Reads a unit's list. Returns the title in its heading, the statements, the faults."""
    failures: list[Failure] = []

    def fail(line: int, message: str) -> None:
        failures.append(Failure(CHECK, path, line, message))

    lines = text.split("\n")
    title = ""
    statements: list[Statement] = []
    start = 0
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        match = HEADING.match(line)
        start = number
        if match is None:
            fail(number, "the list opens with a heading: the unit in backticks, then its title")
            start = number - 1  # The line may be the first statement.
        elif match.group(1) != unit:
            fail(number, f"the heading names `{match.group(1)}`, and the folder is `{unit}`'s")
        else:
            title = match.group(2).strip()
        break
    else:
        fail(1, "the list is empty")
        return title, statements, failures

    # Each item runs from its numbered line to the line before the next one.
    items: list[tuple[int, re.Match[str], list[tuple[int, str]]]] = []
    for number, line in enumerate(lines[start:], start + 1):
        match = ITEM.match(line)
        if match is not None:
            items.append((number, match, []))
        elif re.match(r"^\d+\. ", line):
            fail(number, "a statement's line is its number, a full stop, and its opening words in bold")
        elif items:
            items[-1][2].append((number, line))
        elif line.strip():
            fail(number, "nothing stands between the heading and the first statement")

    for place, (at, match, body) in enumerate(items, 1):
        if int(match.group(1)) != place:
            fail(at, f"the statements are numbered from 1 with none left out: this is number {place}")
        hows = [(number, HOW.match(line)) for number, line in body]
        found = [(number, how.group(1)) for number, how in hows if how is not None]
        if len(found) != 1:
            fail(at, "under a statement stands exactly one line that says how it is tried")
            continue
        how_at, how = found[0]
        # A line that says how may go on, on lines indented two spaces further.
        going_on = True
        for number, line in body:
            if number <= how_at:
                continue
            more = MORE.match(line)
            if more is not None and going_on:
                how = f"{how} {more.group(1)}"
            elif line.strip():
                fail(number, "after the line that says how a statement is tried comes the next statement")
                break
            else:
                going_on = False
        statement = read_how(place, at, match.group(2).strip(), how, unit, lambda m: fail(how_at, m))
        if statement is not None:
            statements.append(statement)
    if not items:
        fail(max(start, 1), "the list has no statement")
    return title, statements, failures


def read_how(
    number: int, line: int, opening: str, how: str, unit: str, fail: Callable[[str], None]
) -> Statement | None:
    """Reads the line that says how a statement is tried."""
    match = TEST.match(how)
    if match is not None and MARK_IN_REASON.search(match.group("empty") or ""):
        fail(
            "the reason for passing on empty code holds `, slow` or `, waits for`, which reads as "
            "a mark out of its order: word the reason without them"
        )
        return None
    if match is not None:
        waits = tuple(re.findall(r"`([^`]+)`", match.group("waits") or ""))
        if unit in waits:
            fail("a unit does not wait for itself")
        return Statement(
            number,
            line,
            opening,
            empty=match.group("empty") is not None,
            waits=waits,
            slow=match.group("slow") is not None,
        )
    match = BY_HAND.match(how)
    if match is not None:
        result = match.group("result")
        if not result.startswith(f"{HARNESSES}/{unit}/") or ".." in result.split("/"):
            fail(f"the result of a check by hand is a file under `{HARNESSES}/{unit}/`")
        return Statement(number, line, opening, result=result)
    fail(
        "a statement is tried by `test`, with its marks in their order, or `by hand: `, "
        "the reason, a full stop, and `Result: ` with the file in backticks"
    )
    return None


def step_text(document: Document, step: str) -> str | None:
    """The text of one build step of a file's section 8, as one line."""
    inside = False
    taking = False
    taken: list[str] = []
    for line in document.text.split("\n"):
        if line.startswith("## "):
            if taking:
                break
            inside = line.startswith("## 8.")
            continue
        if not inside:
            continue
        match = STEP_LINE.match(line)
        if match is not None:
            if taking:
                break
            taking = match.group(1) == step
        if taking:
            taken.append(line)
    return flatten("\n".join(taken))[0] if taken else None


def check_opening(path: str, statements: list[Statement], step: str) -> list[Failure]:
    """Each statement's opening words stand in the step, in the order of the list."""
    failures: list[Failure] = []
    reached = 0
    for statement in statements:
        words = flatten(statement.opening)[0]
        at = step.find(words, reached)
        if at >= 0:
            reached = at + len(words)
        elif words in step:
            message = "its opening words stand in the build step before those of the statement above"
            failures.append(Failure(CHECK, path, statement.line, f"statement {statement.number}: {message}"))
        else:
            message = "its opening words are not in the unit's build step"
            failures.append(Failure(CHECK, path, statement.line, f"statement {statement.number}: {message}"))
    return failures


# ---------------------------------------------------------------------------------------
# The tests of a folder
# ---------------------------------------------------------------------------------------


def tests_in(runner: str, path: str, text: str) -> list[Test]:
    """The tests that one file holds."""
    found: list[Test] = []
    if runner == "rust":
        pattern, numbered, group = RUST_TEST, RUST_NUMBER, 1
    elif runner == "web":
        pattern, numbered, group = WEB_TEST, WEB_NUMBER, 2
    else:
        pattern, numbered, group = PYTHON_TEST, PYTHON_NUMBER, 1
    for match in pattern.finditer(text):
        name = match.group(group)
        number = numbered.match(name)
        line = text.count("\n", 0, match.start(group)) + 1
        found.append(Test(runner, path, line, name, int(number.group(1)) if number else None))
    return found


def discover(root: Path, unit: str) -> tuple[list[Test], list[Failure]]:
    """Reads a unit's folder: its tests, and whatever has no place in it."""
    folder = root / ACCEPTANCE / unit
    tests: list[Test] = []
    failures: list[Failure] = []
    for link in sorted(path for path in folder.rglob("*") if path.is_symlink()):
        message = "a unit's folder holds no link: what a link points at could change unseen"
        failures.append(Failure(CHECK, link.relative_to(root).as_posix(), 0, message))
    for entry in sorted(folder.iterdir()):
        relative = f"{ACCEPTANCE}/{unit}/{entry.name}"
        if entry.is_symlink():
            continue
        if entry.name == LIST and entry.is_file():
            continue
        if entry.name not in RUNNERS or not entry.is_dir():
            message = f"a unit's folder holds `{LIST}` and a folder for each way of running its tests"
            failures.append(Failure(CHECK, relative, 0, message))
            continue
        runner = entry.name
        if runner == "rust":
            files = sorted(entry.rglob("*.rs"))
        elif runner == "web":
            files = sorted(entry.rglob("*.test.ts"))
        else:
            files = sorted(entry.rglob("test_*.py"))
        for file in files:
            if "target" in file.relative_to(entry).parts or file.is_symlink() or not file.is_file():
                continue
            path = file.relative_to(root).as_posix()
            tests.extend(tests_in(runner, path, file.read_text()))
    return tests, failures


def check_coverage(path: str, statements: list[Statement], tests: list[Test]) -> list[Failure]:
    """Every statement tried by a test has one, and every test has a statement."""
    failures: list[Failure] = []
    tried = {statement.number for statement in statements if not statement.by_hand}
    for test in tests:
        if test.number is None:
            message = f"`{test.name}` is not named by the number of a statement, as `s007`"
            failures.append(Failure(CHECK, test.path, test.line, message))
        elif test.number not in tried:
            message = f"`{test.name}` has the number of no statement that a test tries"
            failures.append(Failure(CHECK, test.path, test.line, message))
    named: set[tuple[str, str]] = set()
    for test in tests:
        if test.runner != "rust" and (test.path, test.name) in named:
            message = f"`{test.name}` names two tests of this file, and only one of them would be run"
            failures.append(Failure(CHECK, test.path, test.line, message))
        named.add((test.path, test.name))
    numbers = {test.number for test in tests}
    for statement in statements:
        if not statement.by_hand and statement.number not in numbers:
            message = f"statement {statement.number} has no test"
            failures.append(Failure(CHECK, path, statement.line, message))
    return failures


def command(unit: str, runner: str, left_out: list[int], report: Path) -> list[str]:
    """The command that runs one folder of a unit's tests, with the network unused."""
    folder = f"{ACCEPTANCE}/{unit}/{runner}"
    names = [f"s{number:03d}" for number in left_out]
    if runner == "tool":
        driver = Path(tool_tests.__file__).resolve()
        return [sys.executable, str(driver), folder, *[str(number) for number in left_out]]
    if runner in ("pipeline", "speech"):
        words = ["uv", "run", "--project", runner, "--offline", "--no-sync", "pytest", folder]
        words += ["-q", "-p", "no:cacheprovider", f"--junitxml={report}"]
        if names:
            words += ["-k", "not (" + " or ".join(f"test_{name}_" for name in names) + ")"]
        return words
    if runner == "rust":
        package = "acceptance-" + unit.replace(".", "-")
        words = ["cargo", "test", "--locked", "--offline", "--package", package, "--"]
        for name in names:
            words += ["--skip", f"{name}_"]
        return words
    # Vitest looks for tests under the folder that `--dir` names, which for `app/` itself is
    # `app/src/`: the unit's folder is outside `app/`, and no pattern of its own would reach it.
    words = ["pnpm", "--dir", "app", "exec", "vitest", "run", "--dir", f"../{folder}"]
    words += ["--reporter=json", f"--outputFile={report}"]
    if names:
        words += ["-t", "^(?!.*\\bs(?:" + "|".join(name[1:] for name in names) + ") )"]
    return words


def run_tests(root: Path, unit: str, runner: str, left_out: list[int]) -> Outcome:
    """Runs one folder of a unit's tests, and reads what became of each."""
    with tempfile.TemporaryDirectory() as scratch:
        report = Path(scratch) / "report"
        words = command(unit, runner, left_out, report)
        try:
            done = subprocess.run(
                words,
                cwd=root,
                env=toolchain.offline_environment(),
                capture_output=True,
                text=True,
                errors="replace",
                check=False,
            )
        except FileNotFoundError as error:
            raise NoVerdict(f"`{words[0]}` is not installed, and the tests need it") from error
        messages = vitest_messages(report.read_text()) if runner == "web" and report.is_file() else ""
        progress.keep(root, kept(unit, runner), printed(words, done, messages))
        last = (done.stderr.strip() or done.stdout.strip() or "it printed nothing").splitlines()[-1]
        if runner == "tool":
            return read_tool(done.stdout, last)
        if runner == "rust":
            found, error = read_cargo(done.stdout, done.returncode, last)
        elif not report.is_file():
            found, error = {}, last
        else:
            found, error = (read_vitest if runner == "web" else read_junit)(report.read_text())
        return found, error or failing_status(f"{ACCEPTANCE}/{unit}/{runner}", done.returncode, last)


def kept(unit: str, runner: str) -> str:
    """The file under `progress.FOLDER` that keeps all that a folder's runner printed in the
    last run, as `00.b-rust.log`. Each failure of that run names it."""
    return f"{unit}-{runner}.log"


def printed(words: list[str], done: subprocess.CompletedProcess[str], messages: str) -> str:
    """What is kept of one run of a folder's tests: the command, its status, all that it
    printed on standard output and on standard error, and `messages`, those of the failing
    tests where the runner gives them only in its report, as vitest's does."""
    text = f"{shlex.join(words)}\nended with status {done.returncode}\n\n"
    text += f"--- standard output ---\n{done.stdout}\n--- standard error ---\n{done.stderr}\n"
    if messages:
        text += f"--- the messages of the failing tests, from the runner's report ---\n{messages}\n"
    return text


def vitest_messages(text: str) -> str:
    """The message of each failing test in vitest's report, and of each file of tests that
    could not be run, which vitest's reporter of JSON leaves out of what it prints."""
    told: list[str] = []
    try:
        for file in json.loads(text)["testResults"]:
            for test in file.get("assertionResults") or []:
                if test.get("status") == "failed":
                    said = "\n".join(str(message) for message in test.get("failureMessages") or [])
                    told.append(f"{file.get('name', '')}: {test.get('title', '')}\n{said}")
            if file.get("status") == "failed" and file.get("message"):
                told.append(f"{file.get('name', '')}\n{file['message']}")
    except (ValueError, KeyError, TypeError, AttributeError):
        return "the report that vitest left could not be read"
    return "\n\n".join(told)


def failing_status(folder: str, status: int, last: str) -> str | None:
    """The error of a runner that ended with a failing status, which its report may not
    explain: a doc test that failed, or a test whose name the gate does not find in the
    source. Nothing for status 0, and for `tool_tests.py`, which always ends with it."""
    if status == 0:
        return None
    return f"the runner of `{folder}/` ended with status {status}: {last}"


def read_tool(printed: str, last: str) -> Outcome:
    at = printed.rfind(tool_tests.MARK)
    if at < 0:
        return {}, last
    try:
        told = json.loads(printed[at + len(tool_tests.MARK) :].splitlines()[0])
    except (ValueError, IndexError):
        return {}, "what the tests' runner printed could not be read"
    ended = tuple(told.get("ended") or ())
    found = {name: word == "pass" for name, word in told["tests"].items()}
    return found, Unsaid(ended, told["error"]) if ended else told["error"]


# A line of what `cargo test` prints for one test: `test NAME ... ok`, or for a test marked
# `should_panic`, `test NAME - should panic ... ok`.
CARGO_TEST = re.compile(r"^test (\S+)(?: - should panic)? \.\.\. (ok|FAILED|ignored)", re.M)


def read_cargo(printed: str, status: int, last: str) -> Outcome:
    """What became of each test, by what `cargo test` printed, and the last line it printed
    as the error where it failed and printed no test. `run_tests` adds the error of a
    failing status that the tests read here may not explain."""
    found: dict[str, bool] = {}
    for match in CARGO_TEST.finditer(printed):
        name = match.group(1).rsplit("::", 1)[-1]
        found[name] = found.get(name, True) and match.group(2) == "ok"
    return found, (last if status != 0 and not found else None)


def read_junit(text: str) -> Outcome:
    """What became of each test, by pytest's report. The cases of a parametrised test are one
    test: it failed where one of them did, and otherwise skipped where one of them did."""
    found: dict[str, bool | Skipped] = {}
    try:
        cases = list(ElementTree.fromstring(text).iter("testcase"))
    except ElementTree.ParseError:
        return {}, "the report that pytest left could not be read"
    for case in cases:
        name = (case.get("name") or "").split("[", 1)[0]
        marks = sum(child.tag in ("failure", "error", "skipped") for child in case)
        reason = toolchain.skip_reason(case)
        before = found.get(name, True)
        if reason is not None and marks == 1:
            if before is not False:
                was = before if isinstance(before, Skipped) else Skipped(frozenset())
                path = toolchain.data_needed(reason)
                found[name] = Skipped(was.paths | ({path} if path else set()), was.other or path is None)
        else:
            found[name] = False if marks else before
    return found, None


def read_vitest(text: str) -> Outcome:
    found: dict[str, bool] = {}
    try:
        for file in json.loads(text)["testResults"]:
            for test in file["assertionResults"]:
                name = test["title"]
                found[name] = found.get(name, True) and test["status"] == "passed"
    except (ValueError, KeyError, TypeError):
        return {}, "the report that vitest left could not be read"
    return found, None


# ---------------------------------------------------------------------------------------
# What is kept, what is joined, and the results
# ---------------------------------------------------------------------------------------


def git(root: Path, *words: str) -> tuple[int, str]:
    try:
        done = subprocess.run(
            ["git", *words], cwd=root, env=toolchain.git_environment(), capture_output=True, text=True, check=False
        )
    except FileNotFoundError as error:
        raise NoVerdict("`git` is not installed, and the keeping of the tests needs it") from error
    return done.returncode, done.stdout.strip()


def read_joined(text: str) -> tuple[dict[str, str], list[Failure]]:
    """The joined units with the tree of each one's folder, in the order of the file."""
    joined: dict[str, str] = {}
    failures: list[Failure] = []
    for number, line in enumerate(text.split("\n"), 1):
        if not line:
            continue
        cells = line.split("\t")
        if len(cells) != 2 or not cells[0] or not COMMIT.match(cells[1]):
            message = "a line is a unit's name, a tab, and the git tree of its folder"
            failures.append(Failure(CHECK, JOINED, number, message))
        elif cells[0] in joined:
            failures.append(Failure(CHECK, JOINED, number, f"`{cells[0]}` has a line already"))
        else:
            joined[cells[0]] = cells[1]
    return joined, failures


def check_kept(root: Path, unit: str, tree: str | None, commit: str | None) -> list[Failure]:
    """The folder is what was joined, or what the test writer's commit holds.

    A commit given to the gate is held to before the record of joined units is. A joined
    unit gains a test when a finding about it is proved, and its record is written again
    only as the repair is joined. The join itself is checked with no commit given.
    """
    folder = f"{ACCEPTANCE}/{unit}"
    path = f"{folder}/{LIST}"
    if commit is not None:
        if git(root, "cat-file", "-e", f"{commit}^{{commit}}")[0] != 0:
            return [Failure(CHECK, path, 0, f"`{commit}` is no commit of this repository")]
        differs = git(root, "diff", "--quiet", commit, "--", folder)[0] != 0
        whose = f"the test writer's commit, {commit[:12]}"
    elif tree is not None:
        differs = git(root, "rev-parse", f"HEAD:{folder}")[1] != tree
        differs = differs or git(root, "diff", "--quiet", "HEAD", "--", folder)[0] != 0
        whose = f"`{JOINED}`"
    else:
        message = f"the unit is not joined, and the gate was not given its tests' commit, as `--tests {unit}=<commit>`"
        return [Failure(CHECK, path, 0, message)]
    stray = git(root, "ls-files", "--others", "--exclude-standard", "--", folder)[1]
    if differs or stray:
        return [Failure(CHECK, path, 0, f"the folder is not what {whose} holds")]
    return []


def read_result(
    path: str, text: str, unit: str, statement: Statement
) -> tuple[dict[str, object] | None, list[Failure]]:
    """Reads the result of a check by hand or of a slow test: the result, where it has the
    form that `acceptance/README.md` gives it, else nothing and the fault of its form. A
    result whose verdict is `fails` has that form; what it says is the caller's to read."""

    def fail(message: str) -> tuple[dict[str, object] | None, list[Failure]]:
        return None, [Failure(CHECK, path, 0, message)]

    try:
        result = json.loads(text)
    except ValueError:  # Not JSON, or a number too long to be read.
        return fail("a result is a JSON file")
    if not isinstance(result, dict):
        return fail("a result is a JSON object")
    number = result.get("statement")
    if result.get("unit") != unit or type(number) is not int or number != statement.number:
        return fail(f"the result is not that of statement {statement.number} of `{unit}`")
    if not isinstance(result.get("commit"), str) or not COMMIT.match(result["commit"]):
        return fail("a result names the commit it was made on, in full")
    numbers = result.get("numbers")
    if not isinstance(numbers, dict) or not all(type(value) in (int, float) for value in numbers.values()):
        return fail("a result has its `numbers`, as an object of names and numbers that may be empty")
    if not isinstance(result.get("note", ""), str):
        return fail("a result's `note` is a sentence")
    if result.get("verdict") not in ("holds", "fails"):
        return fail("a result's `verdict` is `holds` or `fails`")
    return result, []


def changed_since(root: Path, commit: str) -> str | None:
    """The first file outside `RESULTS` in which the tree as it stands differs from `commit`,
    whether git tracks it or not, or nothing where the two are the same outside `RESULTS`.
    The results are left out because they are committed after the commit they name."""
    outside = ("--", ".", f":(exclude){RESULTS}")
    tracked = ("diff", "--name-only", commit, *outside)
    untracked = ("ls-files", "--others", "--exclude-standard", *outside)
    for words in (tracked, untracked):
        status, printed = git(root, *words)
        if status != 0:
            raise NoVerdict(f"`git {' '.join(words[:2])}` could not compare the tree with {commit}")
        if printed:
            return printed.splitlines()[0]
    return None


def made_elsewhere(root: Path, commit: str) -> str | None:
    """Why a slow test's result, made on `commit`, says nothing of the tree as it stands:
    the repository does not know the commit, or a file outside `RESULTS` differs from it.
    Nothing where the result was made on this tree."""
    if git(root, "cat-file", "-e", f"{commit}^{{commit}}")[0] != 0:
        return f"it names {commit[:12]}, which the repository does not know"
    changed = changed_since(root, commit)
    if changed is not None:
        return f"it was made on {commit[:12]}, and the tree differs from it, as in `{changed}`"
    return None


def uncommitted(root: Path) -> str | None:
    """Why the slow part gives no verdict on the tree as it stands: it holds a change outside
    `RESULTS` that is not committed, so the results would name a commit that the tree is
    not. Nothing where the tree is its last commit outside `RESULTS`."""
    changed = changed_since(root, "HEAD")
    if changed is None:
        return None
    return (
        f"the tree holds a change that is not committed, as in `{changed}`, and the slow part's results would name "
        f"a commit that the tree is not: commit everything outside `{RESULTS}/` first"
    )


# ---------------------------------------------------------------------------------------
# One unit, and all of them
# ---------------------------------------------------------------------------------------


def check_unit(
    root: Path,
    unit: str,
    title: str | None,
    step: str | None,
    known: set[str],
    joined: Mapping[str, str],
    commit: str | None,
    empty: bool,
    slow: bool,
    run: Runner,
    tell: Teller = untold,
    no_data: bool = False,
    alone: str | None = None,
    alone_empty: bool = False,
) -> Report:
    """Holds one unit's folder to `acceptance/README.md`, and runs its tests. Each folder of
    tests is told as it is run, by the unit's name and the runner's, with its slow tests
    named as such where they are among those run. Where the run is of the unit `alone`, and
    this is another, only its tests that wait for `alone` are run, unless `alone_empty`
    says that `alone` has no code yet, and then none, and each other unit of which a test
    that the whole gate runs was not run is owed (statements 53 and 54 of `00.a`)."""
    report = Report()
    path = f"{ACCEPTANCE}/{unit}/{LIST}"
    file = root / path
    if not file.is_file():
        report.failures.append(Failure(CHECK, path, 0, "the unit's list of statements is missing"))
        return report
    headed, statements, failures = parse_list(path, file.read_text(), unit)
    report.failures += failures
    if title is None:
        report.failures.append(Failure(CHECK, path, 1, f"`{unit}` is no unit of the work list"))
    elif headed and headed != title:
        message = f"the heading's title is not that of the unit's entry, which is {title!r}"
        report.failures.append(Failure(CHECK, path, 1, message))
    for statement in statements:
        for other in statement.waits:
            if other not in known:
                message = f"statement {statement.number} waits for `{other}`, which is no unit of the work list"
                report.failures.append(Failure(CHECK, path, statement.line, message))
    tests, stray = discover(root, unit)
    report.failures += stray
    report.failures += check_kept(root, unit, joined.get(unit), commit)
    if failures:
        # A list that cannot be read says nothing of which tests there should be.
        return report
    report.failures += check_coverage(path, statements, tests)
    if step is not None:
        report.failures += check_opening(path, statements, step)

    def owe(statement: Statement, message: str) -> None:
        report.owed.append(Failure(OWED, path, statement.line, f"statement {statement.number}: {message}"))

    def fail(statement: Statement, message: str) -> None:
        report.failures.append(Failure(CHECK, path, statement.line, f"statement {statement.number}: {message}"))

    def result_of(statement: Statement, where: str, what: str, stored: bool = False) -> None:
        """Reads a result. One that is `stored`, a slow test's left by an earlier run of the
        slow part, is owed where it was made on another tree, and its verdict is not read."""
        if not (root / where).is_file():
            owe(statement, f"{what}, and its result, `{where}`, is not there yet")
            return
        result, faults = read_result(where, (root / where).read_text(), unit, statement)
        report.failures += faults
        if result is None:
            return
        elsewhere = made_elsewhere(root, str(result["commit"])) if stored else None
        if elsewhere is not None:
            owe(statement, f"{what}, and its result, `{where}`, says nothing of this tree: {elsewhere}")
        elif result["verdict"] == "fails":
            message = f"statement {statement.number} of `{unit}` fails, by its result"
            report.failures.append(Failure(CHECK, where, 0, message))

    def name_printed(since: int, logs: list[str]) -> None:
        """Each failure from the index `since` on names the files that keep what the runners
        of this run printed."""
        if logs:
            whose = "the runner" if len(logs) == 1 else "the runners"
            told = f"; what {whose} printed is in {' and '.join(f'`{log}`' for log in logs)}"
            report.failures[since:] = [replace(line, message=line.message + told) for line in report.failures[since:]]

    left_out: list[int] = []
    for statement in statements:
        missing = [other for other in statement.waits if other not in joined]
        if statement.by_hand:
            assert statement.result is not None
            result_of(statement, statement.result, "it is checked by hand")
        elif missing:
            left_out.append(statement.number)
            names = ", ".join(f"`{other}`" for other in missing)
            owe(statement, f"its test waits for {names}, which is not joined")
        elif statement.slow and not slow:
            left_out.append(statement.number)
            if empty:
                owe(statement, "its test is slow, and was not tried before the unit has code")
            else:
                result_of(statement, slow_result(unit, statement), "its test is slow", stored=True)

    by_number = {statement.number: statement for statement in statements}
    if alone is not None and unit != alone:
        # Of another unit, a run of one unit runs the tests that wait for it where every other
        # unit they wait for is joined: for choosing them it counts as joined, and for nothing else.
        whole = {test.number for test in tests if test.number in by_number and test.number not in left_out}
        chosen = {
            statement.number
            for statement in statements
            if alone in statement.waits
            and all(other in joined for other in statement.waits if other != alone)
            and not (statement.by_hand or statement.slow or alone_empty)
        }
        left_out = [statement.number for statement in statements if statement.number not in chosen]
        if whole - chosen:
            report.unrun.append(unit)
            message = f"the tests of `{unit}` were not run: this run is of `{alone}` alone"
            report.owed.insert(0, Failure(OWED, path, 0, message))
    passed: dict[int, bool] = {}
    failed: set[int] = set()  # The statements with a test that failed.
    needed: dict[int, set[str]] = {}  # For each statement, the files that are not there.
    logs: dict[int, list[str]] = {}  # For each statement, the files of what its runners printed.
    for runner in RUNNERS:
        mine = [test for test in tests if test.runner == runner and test.number in by_number]
        mine = [test for test in mine if test.number not in left_out]
        if not mine:
            continue
        numbers = {test.number for test in mine}
        among = ", the slow ones among them" if any(s.slow and s.number in numbers for s in statements) else ""
        tell(f"the acceptance tests of {unit} under {runner}/{among}")
        since = len(report.failures)
        log = f"{progress.FOLDER}/{kept(unit, runner)}"
        started = time.monotonic()
        outcomes, error = run(root, unit, runner, sorted(left_out))
        report.seconds.setdefault(unit, {})[runner] = round(time.monotonic() - started, 3)
        for number in numbers:
            assert number is not None
            logs.setdefault(number, []).append(log)
        read = [test for test in mine if test.name in outcomes]
        if error is not None and not read:
            message = f"the tests under `{runner}/` could not be run: {error}"
            report.failures.append(Failure(CHECK, path, 1, message))
            for test in mine:
                assert test.number is not None
                passed[test.number] = False
                failed.add(test.number)
            name_printed(since, [log])
            continue
        if isinstance(error, Unsaid):
            # A file's process that ended without saying fails the folder, whatever else fails.
            for sentence in error.ended:
                report.failures.append(Failure(CHECK, path, 1, f"the tests under `{runner}/` failed: {sentence}"))
            for test in mine:
                assert test.number is not None
                passed[test.number] = False
                failed.add(test.number)
            error = error.error
        # A runner that ran the tests and still says that something failed, by its status or
        # its error, fails the folder, unless a test of a statement failed and says why: a doc
        # test may have failed, or a test whose name the gate does not find in the source.
        if error is not None and all(outcomes[test.name] for test in read):
            message = f"the tests under `{runner}/` failed, and no test of a statement there says why: {error}"
            report.failures.append(Failure(CHECK, path, 1, message))
            for test in mine:
                assert test.number is not None
                passed[test.number] = False
                failed.add(test.number)
        seen: set[str] = set()
        for test in mine:
            assert test.number is not None
            if test.name in seen:
                continue  # Two tests of one name are one to the runner.
            seen.add(test.name)
            statement = by_number[test.number]
            if test.name not in outcomes:
                fail(statement, f"`{test.name}` was not run")
                passed[test.number] = False
                failed.add(test.number)
                continue
            good = outcomes[test.name]
            if isinstance(good, Skipped):
                # The gate looks for each file itself, and trusts nothing the test says beyond
                # its path.
                there = sorted(path for path in good.paths if toolchain.is_there(root, path))
                if no_data and not good.other and not there:
                    needed.setdefault(test.number, set()).update(good.paths)
                    continue
                if there or not good.other:
                    told = toolchain.skip_told(there, sorted(good.paths))
                else:
                    told = "skipped"
                if empty:
                    message = f"`{test.name}` did not run, so it has not failed on empty code: it {told}"
                elif there or not good.other:
                    message = f"`{test.name}` {told}"
                else:
                    message = f"`{test.name}` fails"
                fail(statement, message)
                passed[test.number] = False
                failed.add(test.number)
                continue
            passed[test.number] = passed.get(test.number, True) and good
            if not good:
                failed.add(test.number)
            if empty:
                if good and not statement.empty:
                    fail(statement, f"`{test.name}` passes before the unit has code, and is not marked as passing on empty code")
                elif not good and statement.empty:
                    fail(statement, f"`{test.name}` is marked as passing on empty code, and fails there")
            elif not good and not (slow and statement.slow):
                fail(statement, f"`{test.name}` fails")
        name_printed(since, [log])

    for number, paths in sorted(needed.items()):
        if number not in failed:
            names = ", ".join(f"`{path}`" for path in sorted(paths))
            owe(by_number[number], f"it needs what has not been fetched: {names}")

    if slow and not empty:
        head = git(root, "rev-parse", "HEAD")[1]
        for statement in statements:
            owed_for_data = statement.number in needed and statement.number not in failed
            if statement.slow and statement.number in passed and not owed_for_data:
                where = root / slow_result(unit, statement)
                where.parent.mkdir(parents=True, exist_ok=True)
                result = {
                    "unit": unit,
                    "statement": statement.number,
                    "verdict": "holds" if passed[statement.number] else "fails",
                    "commit": head,
                    "numbers": {},
                }
                where.write_text(json.dumps(result, indent=2) + "\n")
                since = len(report.failures)
                result_of(statement, slow_result(unit, statement), "its test is slow")
                name_printed(since, logs.get(statement.number, []))
    return report


def slow_result(unit: str, statement: Statement) -> str:
    return f"{RESULTS}/{unit}/s{statement.number:03d}.json"


def check_units(
    root: Path,
    titles: Mapping[str, str],
    steps: Mapping[str, str | None],
    tests: Mapping[str, str] | None = None,
    empty: frozenset[str] = frozenset(),
    slow: bool = False,
    run: Runner = run_tests,
    tell: Teller = untold,
    no_data: bool = False,
    alone: str | None = None,
) -> Report:
    """Holds every unit's folder under `acceptance/` to its rules.

    `titles` gives each unit of the work list its entry's title, and `steps` the text of
    its build step where it has one. `tests` names, for a unit in flight, the commit that
    holds its tests, and `empty` the units whose tests are tried before they have code.
    `tell` is told each folder of tests as it is run. `no_data` says that the tree has nothing
    fetched. `alone` names the unit that a run of one unit is of, as `--unit` gives it.
    """
    report = Report()
    tests = tests or {}
    folder = root / ACCEPTANCE
    joined: dict[str, str] = {}
    if (root / JOINED).is_file():
        joined, failures = read_joined((root / JOINED).read_text())
        report.failures += failures
    entries = sorted(folder.iterdir()) if folder.is_dir() else []
    found = [entry.name for entry in entries if entry.is_dir() and not entry.is_symlink()]
    for entry in entries:
        if entry.is_symlink():
            message = "nothing under `acceptance/` is a link: what a link points at could change unseen"
            report.failures.append(Failure(CHECK, f"{ACCEPTANCE}/{entry.name}", 0, message))
    for unit in joined:
        if unit not in found:
            message = f"`{unit}` is joined, and has no folder under `{ACCEPTANCE}/`"
            report.failures.append(Failure(CHECK, JOINED, 0, message))
    given = list(tests) + sorted(empty)
    for unit in given + ([alone] if alone is not None and alone not in given else []):
        if unit not in found:
            message = f"the gate was given `{unit}`, which has no folder under `{ACCEPTANCE}/`"
            report.failures.append(Failure(CHECK, f"{ACCEPTANCE}/{unit}", 0, message))
    for unit in found:
        one = check_unit(
            root,
            unit,
            titles.get(unit),
            steps.get(unit),
            set(titles),
            joined,
            tests.get(unit),
            unit in empty,
            slow,
            run,
            tell,
            no_data,
            alone,
            alone in empty,
        )
        report.failures += one.failures
        report.owed += one.owed
        report.seconds.update(one.seconds)
        report.unrun += one.unrun
    return report


def check(
    root: Path,
    tests: Mapping[str, str] | None = None,
    empty: frozenset[str] = frozenset(),
    slow: bool = False,
    tell: Teller = untold,
    no_data: bool = False,
    alone: str | None = None,
) -> Report:
    """Runs the checks of the acceptance tests on the repository at `root`, and tells
    `tell` each folder of tests as it is run. `alone` is the unit of `--unit`."""
    architecture, _ = load_architecture(root)
    path = root / worklist.WORK_LIST
    if not path.is_file():
        return Report()  # The checks of the work list say that it is missing.
    entries, _ = worklist.parse(Document(path.name, worklist.WORK_LIST, path.read_text()))
    titles = {entry.name: entry.title for entry in entries}
    steps = steps_of(list(titles), architecture)
    return check_units(root, titles, steps, tests, empty, slow, tell=tell, no_data=no_data, alone=alone)


def steps_of(names: list[str], architecture: Mapping[str, Document]) -> dict[str, str | None]:
    """The text of each unit's build step, for the units that have one."""
    steps: dict[str, str | None] = {}
    for name in names:
        match = worklist.STEP_UNIT.match(name)
        if match is not None and match.group(1) in architecture:
            steps[name] = step_text(architecture[match.group(1)], match.group(2))
    return steps
