"""The gate tries its own checks before it trusts them.

A check that cannot fail checks nothing. Each case here runs one check on a small text
with one fault put in, and says which failures must come back. A case with no fault says
that none may. The gate runs the cases first, every time, and refuses to give a verdict
if one of its checks has stopped finding its fault.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import venv
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import documents
import english
import errors
import kept_out
import licences
import network
import progress
import roles
import seams
import tool_tests
import toolchain
import units
import worklist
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


# A small architecture with build steps, for the checks of the work list. File 01 has two
# steps, and file 07 has one that its heading divides between two stages.
BUILT = {
    "README": (
        "# Overview\n\n"
        "## Architecture\n\n"
        "```\n"
        "app/          The interface\n"
        "src-tauri/    The shell\n"
        "crates/       graph, lesson (what a loop does next),\n"
        "              ink\n"
        "pipeline/     The pipeline\n"
        "data/         Not in git\n"
        "docs/architecture/   These files\n"
        "```\n\n"
        "## Feasibility tests (after the architecture)\n\n"
        "1. The trackpad.\n"
        "2. The voices.\n\n"
        "## Build order\n\n"
        "0. Scaffold.\n"
        "1. Graph.\n"
    ),
    "01": (
        "# Graph\n\n"
        "## 3. Interfaces\n\n"
        "### 3.1 The pipeline\n\n"
        "| Command | Does |\n|---|---|\n"
        "| `fetch` | Fetches. |\n"
        "| `clips make VOICE` | Makes clips. |\n"
        "| The `layout` hook | Runs inside `build`. |\n"
        "| `map_place` (file 08) | Places the fields too. |\n\n"
        "```json\n{ \"id\": \"k17\" }\n```\n\n"
        "### 3.2 The crate\n\n"
        "| Function | Returns |\n|---|---|\n"
        "| `node(id)` | A node. |\n"
        "| `words_using(node)` | The words that use a node. |\n\n"
        "## 4. Design\n\n"
        "### 4.1 Stages\n\n"
        "Text.\n\n"
        "## 8. Build steps and acceptance checks\n\n"
        "1. **Lock and fetch.** A second `fetch` adds nothing.\n"
        "2. **Read side**, on a made-up build.\n"
        "   - `node` returns a node.\n\n"
        "## 9. Carried forward\n\n"
        "1. **Not a step.** This list is outside section 8.\n"
    ),
    "07": (
        "# Lessons\n\n"
        "## 3. Interfaces\n\n"
        "### 3.1 Commands\n\n"
        "| Command | Does |\n|---|---|\n"
        "| `lesson_start(what, rect)` | Starts a lesson. |\n"
        "| `lesson_typed(text)` | Takes letters. |\n\n"
        "## 4. Design\n\n"
        "### 4.2 Keys\n\n"
        "Text.\n\n"
        "## 8. Build steps and acceptance checks\n\n"
        "1. **Keys** (step 3; the typing keys at step 9). Every key works.\n"
    ),
}

# The fenced block of file 01's section 3, in place of which one trial puts a table.
FENCED = "```json\n{ \"id\": \"k17\" }\n```"
assert BUILT["01"].count(FENCED) == 1

# A row of file 01's table of commands, after which two trials put a row of their own.
ROW = "| `fetch` | Fetches. |\n"
assert BUILT["01"].count(ROW) == 1

# The mark of file 07's step, which three trials write in another way.
MARK = "(step 3; the typing keys at step 9)"
assert BUILT["07"].count(MARK) == 1

# The list is in four pieces, since two trials move the entry of a whole step or the
# entry of a part to another place.
OPENING = (
    "# The work list\n\n"
    "What stands before the first heading is not read.\n\n"
    "## Stage 0\n\n"
    "### `00.a` The scaffold\n\n"
    '- reads: README: "Architecture", "Build order"\n'
    "- writes: `./`\n"
    "- class: hard\n\n"
    "### `00.b` The shared names\n\n"
    '- reads: README: "Architecture"\n'
    "- writes: `crates/`\n"
    "- needs: `00.a`\n"
    "- class: hard\n\n"
    "## The feasibility tests\n\n"
    "### `F.1` The trackpad\n\n"
    '- reads: README: "Feasibility tests"\n'
    "- writes: `harness/F.1/`\n"
    "- needs: `00.a`\n"
    "- class: hard, by hand\n\n"
    "### `F.2` The voices\n\n"
    '- reads: README: "Feasibility tests"; 01: 4.1\n'
    "- writes: `harness/F.2/`\n"
    "- needs: `01.1`\n"
    "- class: routine, by hand, long job\n\n"
    "## Stage 1\n\n"
)
FIRST = (
    "### `01.1` Lock and fetch\n\n"
    "- reads: 01: 3.1, 4.1\n"
    "- builds: `fetch`, `clips make`,\n"
    "  `layout hook`\n"
    "- writes: `pipeline/`\n"
    "- waits: `01.2`\n"
    "- class: routine\n"
    "- open: The step names no source.\n\n"
)
MIDDLE = (
    "### `01.2` Read side\n\n"
    "- reads: 01: 3.2\n"
    "- builds: `node`, `words_using`\n"
    "- writes: `crates/graph/`, `src-tauri/`\n"
    "- class: hard\n\n"
    "## Stage 2\n\n"
    "## Stage 3\n\n"
    "### `07.1a` Keys\n\n"
    "- part: all but the typing keys\n"
    "- reads: 07: 3.1, 4.2; 01: 3.2\n"
    "- builds: `lesson_start`\n"
    "- calls: 01: `node`\n"
    "- writes: `crates/lesson/`, `app/`, `harness/07.1a/`\n"
    "- needs: `01.2`, `F.1`\n"
    "- waits: `07.1b`\n"
    "- class: routine, by hand\n\n"
    "## Stage 4\n\n## Stage 5\n\n## Stage 6\n\n## Stage 7\n\n## Stage 8\n\n"
    "## Stage 9\n\n"
)
LAST = (
    "### `07.1b` Keys\n\n"
    "- part: the typing keys\n"
    "- reads: 07: 3.1\n"
    "- builds: `lesson_typed`\n"
    "- writes: `crates/lesson/`\n"
    "- needs: `07.1a`\n"
    "- class: routine\n"
)
LIST = OPENING + FIRST + MIDDLE + LAST


def built(**changed: str) -> dict[str, Document]:
    """The architecture with build steps, with the texts given by key put in place."""
    texts = {**BUILT, **changed}
    return {key: Document(key, f"{key}.md", text) for key, text in texts.items()}


def listed(
    old: str = "",
    new: str = "",
    found: dict[str, Document] | None = None,
    same_name: dict[str, frozenset[str]] | None = None,
) -> list[Failure]:
    """Checks the work list after one piece of it, which must be there, is exchanged.

    The list of the trials has no name that two files share, unless `same_name` gives one.
    """
    if old and LIST.count(old) != 1:
        raise ValueError(f"the list of the trials does not hold {old!r} once")
    text = LIST.replace(old, new) if old else LIST
    found = built() if found is None else found
    shared = {} if same_name is None else same_name
    return worklist.check_work_list(found, Document("list.md", "list.md", text), shared)


# File 07 with a section 3 that writes `node`, which is file 01's, as code.
NAMES_NODE = BUILT["07"].replace("Takes letters. |", "Takes letters, as `node` does. |")


# An outline with a table of roles, and a file for each role but the lead.
ROLES = (
    "# Outline\n\n"
    "## 3. The roles\n\n"
    "| Role | Model and effort | What it does |\n|---|---|---|\n"
    "| Lead | The session's own model | Plans. |\n"
    "| Reviewer | Fable 5.2, high effort | Reviews. |\n"
    "| Builder | Sonnet 5.5 at medium effort for a routine unit. Opus 5.5 at xhigh effort"
    " for a hard one. | Builds. |\n"
    "| Scout | Haiku 5.5, low effort | Looks up. |\n"
)
ROLE_FILES = {
    "reviewer": ("fable", "high"),
    "builder-routine": ("sonnet", "medium"),
    "builder-hard": ("opus", "xhigh"),
    "scout": ("haiku", "low"),
}
REVIEWER = "---\nname: reviewer\ndescription: Does one thing.\nmodel: fable\n"


def role_file(name: str, model: str, effort: str, tools: str = "Read, Bash") -> str:
    """The text of a role file."""
    return (
        f"---\nname: {name}\ndescription: Does one thing.\nmodel: {model}\n"
        f"effort: {effort}\ntools: {tools}\n---\n\nStanding instructions.\n"
    )


def roled(outline_text: str = ROLES, **changed: str | None) -> list[Failure]:
    """Checks the role files, with the texts given by name put in place or taken away.

    A name is written with `_` where the file has `-`.
    """
    texts: dict[str, str | None] = {
        name: role_file(name, model, effort) for name, (model, effort) in ROLE_FILES.items()
    }
    texts.update({name.replace("_", "-"): text for name, text in changed.items()})
    files = {
        name: Document(f"{name}.md", f"agents/{name}.md", text)
        for name, text in texts.items()
        if text is not None
    }
    return roles.check_roles(Document("README.md", "outline.md", outline_text), files)


def reviewer(old: str, new: str) -> list[Failure]:
    """Checks the role files after one piece of the reviewer's file is exchanged."""
    text = role_file("reviewer", "fable", "high")
    if text.count(old) != 1:
        raise ValueError(f"the reviewer's file does not hold {old!r} once")
    return roled(reviewer=text.replace(old, new))


def with_roles(**more: str | None) -> list[Failure]:
    """Runs the whole check of the role files on a folder made for it.

    The folder has the outline and a file for each role. `more` adds a file by its name,
    or with None a folder of that name.
    """
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / roles.OUTLINE).parent.mkdir(parents=True)
        (root / roles.OUTLINE).write_text(ROLES)
        agents = root / roles.ROLE_FILES
        agents.mkdir(parents=True)
        for name, (model, effort) in ROLE_FILES.items():
            (agents / f"{name}.md").write_text(role_file(name, model, effort))
        for name, text in more.items():
            if text is None:
                (agents / f"{name}.md").mkdir()
            else:
                (agents / f"{name}.md").write_bytes(text.encode("latin-1"))
        return roles.check(root)


def described(source: str) -> list[Failure]:
    """What the gate says of the exception that `source` raises, run as if it were the first
    line of `kept_out.py`: a failure whose message is the line, or none where nothing is
    raised."""
    folder = Path(kept_out.__file__).resolve().parent
    try:
        exec(compile(source, str(folder / "kept_out.py"), "exec"), {"json": json})
    except Exception as error:
        return [Failure("trial", "", 0, errors.describe(error, folder))]
    return []


def started_on(version: tuple[int, int, int] | None) -> list[Failure]:
    """What the opening of `__main__.py` does on a Python that says it is of `version`, or on
    this one: a failure for what it printed, with its status, where it printed something or
    ended with a status other than 0. The file is run in a process of its own, under a name
    that is not `__main__`, so that the command itself does not start, with the gate's
    folder first on the path, as `python3 tools/gate` puts it."""
    path = Path(__file__).resolve().parent / "__main__.py"
    script = f"import runpy, sys\nsys.path.insert(0, {str(path.parent)!r})\n"
    if version is not None:
        script += f"sys.version_info = {(*version, 'final', 0)!r}\n"
    script += f"runpy.run_path({str(path)!r}, run_name='opened')\n"
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run([sys.executable, "-c", script], cwd=folder, capture_output=True, text=True, check=False)
    said = (done.stdout + done.stderr).strip()
    if done.returncode == 0 and not said:
        return []
    return [Failure("trial", "", done.returncode, said or "it printed nothing")]


def uncommitted_after(changes: dict[str, str]) -> list[Failure]:
    """Why the slow part would give no verdict on a repository of one commit, after these
    files are written over it, as a failure, or none where it would give one."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        words = ["git", "-c", "user.name=gate", "-c", "user.email=gate@localhost", "-c", "commit.gpgsign=false"]
        environment = toolchain.git_environment()
        (root / "README.md").write_text("A tree.\n")
        (root / units.RESULTS / "02.14").mkdir(parents=True)
        (root / units.RESULTS / "02.14" / "s002.json").write_text("{}\n")
        subprocess.run(["git", "init", "--quiet"], cwd=root, env=environment, check=True)
        subprocess.run([*words, "add", "--all"], cwd=root, env=environment, check=True)
        subprocess.run([*words, "commit", "--quiet", "-m", "one"], cwd=root, env=environment, check=True)
        for name, text in changes.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text)
        reason = units.uncommitted(root)
    return [Failure("trial", "", 0, reason)] if reason is not None else []


def with_nothing(check: Callable[[Path], list[Failure]]) -> list[Failure]:
    """Runs a whole check on a folder that holds none of the files it reads."""
    with tempfile.TemporaryDirectory() as folder:
        return check(Path(folder))


# ---------------------------------------------------------------------------------------
# The acceptance tests
# ---------------------------------------------------------------------------------------

# One unit's folder with no fault in it: a list of one statement, and its test.
STATEMENTS = (
    "# `02.14` Replay\n\n"
    "1. **A record replayed twice** gives the same state both times.\n"
    "   - test\n"
)


def tool_test(*methods: tuple[str, bool]) -> str:
    """A file of tests for a `tool/` folder: each method by its name, passing or not."""
    text = "import unittest\n\n\nclass Tried(unittest.TestCase):\n"
    for name, passes in methods:
        text += f"    def {name}(self):\n        self.assertTrue({passes})\n\n"
    return text


def result(verdict: str = "holds", statement: int = 2, **changed: object) -> str:
    """The result of a check by hand or of a slow test, made on the commit that `{head}`
    stands for where `tried` writes it."""
    fields: dict[str, object] = {
        "unit": "02.14",
        "statement": statement,
        "verdict": verdict,
        "commit": "{head}",
        "numbers": {},
    }
    fields.update(changed)
    return json.dumps(fields)


def tried(
    files: dict[str, str] | None = None,
    *,
    later: dict[str, str] | None = None,
    later_committed: bool = False,
    results: dict[str, str] | None = None,
    joined: str | None = "as it is",
    named: bool = False,
    empty: bool = False,
    slow: bool = False,
    step: str | None = None,
    title: str = "Replay",
    leaves: str | None = None,
    lacks: str | None = None,
    given: dict[str, str] | None = None,
    links: dict[str, str] | None = None,
    run: units.Runner = units.run_tests,
    told: bool = False,
    no_data: bool = False,
    alone: str | None = None,
) -> list[Failure]:
    """Runs the checks of the acceptance tests on a small repository made for the trial.

    `files` are written under `acceptance/`, over those of the faultless unit, and
    committed. `later` are written under the repository's top after that, and committed
    too if `later_committed` says so. `joined` is the text of `acceptance/joined.tsv`:
    by default a line for each unit, with its folder's tree as first committed. `named`
    gives the gate the first commit as that of the tests of `02.14`. `leaves` is a file
    that the run has to leave behind, and `lacks` one that it must not. `given` names
    further commits to the gate, as `--tests` does, where `later` stands for the commit
    made last. `links` are made under `acceptance/` before the first commit, each to the
    path it is given. `results` are written under `tools/gate/results/` after every commit,
    and are not committed, as the slow part leaves them. In a text of `later` or of
    `results`, `{head}` stands for the commit that is the head as it is written. `run`
    stands in for what runs a folder's tests. What is owed comes back after the failures,
    and after both, where `told` asks for them, the lines that the run gave its teller.
    `alone` is the unit that a run of one unit is of, as `--unit` gives it.
    """
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)

        def git(*words: str) -> str:
            given = ["git", "-c", "user.name=gate", "-c", "user.email=gate@localhost"]
            given += ["-c", "commit.gpgsign=false", *words]
            environment = toolchain.git_environment()
            done = subprocess.run(given, cwd=root, env=environment, check=True, capture_output=True, text=True)
            return done.stdout.strip()

        def write(name: str, text: str) -> None:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text.replace("{head}", git("rev-parse", "HEAD")) if "{head}" in text else text)

        git("init", "--quiet")
        first = {
            "02.14/statements.md": STATEMENTS,
            "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True)),
        }
        first.update(files or {})
        for name, text in first.items():
            write(f"acceptance/{name}", text)
        for name, target in (links or {}).items():
            (root / "acceptance" / name).parent.mkdir(parents=True, exist_ok=True)
            (root / "acceptance" / name).symlink_to(target)
        git("add", "--all")
        git("commit", "--quiet", "--message", "tests")
        commit = git("rev-parse", "HEAD")
        if joined == "as it is":
            names = sorted({name.split("/")[0] for name in first})
            joined = "".join(f"{name}\t{git('rev-parse', f'HEAD:acceptance/{name}')}\n" for name in names)
        if joined is not None:
            write("acceptance/joined.tsv", joined)
        for name, text in (later or {}).items():
            write(name, text)
        if later_committed:
            git("add", "--all")
            git("commit", "--quiet", "--message", "later")
        for name, text in (results or {}).items():
            write(f"{units.RESULTS}/{name}", text)
        commits = {"02.14": commit} if named else {}
        for unit, which in (given or {}).items():
            commits[unit] = git("rev-parse", "HEAD") if which == "later" else which
        lines: list[str] = []
        report = units.check_units(
            root,
            {"02.14": title, "03.9": "Scoring"},
            {"02.14": step},
            commits,
            frozenset({"02.14"}) if empty else frozenset(),
            slow,
            run,
            lines.append,
            no_data,
            alone,
        )
        found = report.failures + report.owed
        if told:
            found += [Failure("trial", "", 0, f"told {line!r}") for line in lines]
        if leaves is not None and not (root / leaves).is_file():
            found.append(Failure("trial", leaves, 0, "the run did not leave the file behind"))
        if lacks is not None and (root / lacks).exists():
            found.append(Failure("trial", lacks, 0, "the run left a file that it should not have"))
        return found


def listed_as(text: str, **more: object) -> list[Failure]:
    """The faultless unit with another list of statements."""
    return tried({"02.14/statements.md": text}, **more)  # type: ignore[arg-type]


def read_by(reader: Callable[[str], units.Outcome], text: str) -> list[Failure]:
    """What a reader of a runner's report makes of a text: a failure for each test that did
    not pass, which says for one that skipped which files it skipped for, and one for the
    error."""
    outcomes, error = reader(text)
    found = [Failure("trial", name, 0, "did not pass") for name, good in outcomes.items() if not good]
    for name, good in outcomes.items():
        if isinstance(good, units.Skipped):
            named = ", ".join(sorted(good.paths)) or "no file"
            found.append(Failure("trial", name, 0, f"skipped for {named}{', and otherwise' if good.other else ''}"))
    return found + ([Failure("trial", "report", 0, error)] if error is not None else [])


def cargo_read(printed: str, status: int) -> list[Failure]:
    """What `read_cargo` makes of what `cargo test` printed: a failure for each test it read,
    named by the test and saying whether it passed, and one for the error."""
    found, error = units.read_cargo(printed, status, "error")
    read = [Failure("trial", name, 0, "passed" if good else "failed") for name, good in sorted(found.items())]
    return read + ([Failure("trial", "report", 0, error)] if error is not None else [])


def ended_with(status: int, passes: bool) -> units.Runner:
    """Stands in for a runner that read the faultless unit's one test, which passed or not,
    and ended with `status`, as `run_tests` reads them."""

    def run(root: Path, unit: str, runner: str, left_out: list[int]) -> units.Outcome:
        error = units.failing_status(f"acceptance/{unit}/{runner}", status, "test result: FAILED.")
        return {"test_s001_same_state": passes}, error

    return run


def skipped_case(name: str, reason: str, kind: str = "pytest.skip") -> str:
    """A case of pytest's report that was skipped with this reason, as pytest writes one."""
    return f'<testcase name="{name}"><skipped type="{kind}" message="{reason}">{reason}</skipped></testcase>'


def reported(*cases: str) -> list[Failure]:
    """What `read_junit` makes of a report of these cases."""
    return read_by(units.read_junit, f"<testsuite>{''.join(cases)}</testsuite>")


def skipped_for(*paths: str, other: bool = False, slow: bool = False, **more: object) -> list[Failure]:
    """The faultless unit, whose one test skipped itself for these files, as a runner that
    stands in for pytest says it did."""

    def run(root: Path, unit: str, runner: str, left_out: list[int]) -> units.Outcome:
        return {"test_s001_same_state": units.Skipped(frozenset(paths), other)}, None

    if slow:
        more["files"] = {"02.14/statements.md": STATEMENTS.replace("- test", "- test, slow")}
    return tried(run=run, slow=slow, **more)  # type: ignore[arg-type]


def own_skipped(*cases: str, there: tuple[str, ...] = (), no_data: bool = False) -> list[Failure]:
    """What `skipped_in` finds in a report of these cases of the package `speech`, on a tree
    that holds the files `there` and the module `tests/test_model.py`, less what `--no-data`
    leaves out where `no_data` says so."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for name in ("speech/tests/test_model.py", *there):
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text("there\n")
        found = toolchain.skipped_in(root, "speech", f"<testsuite>{''.join(cases)}</testsuite>")
    return [line for line in found if not (no_data and isinstance(line, toolchain.Unfetched))]


def own_case(name: str, reason: str, kind: str = "pytest.skip") -> str:
    """A skipped case of a report of a package's own tests."""
    return skipped_case(name, reason, kind).replace("<testcase ", '<testcase classname="tests.test_model" ')


def status_read(status: int) -> list[Failure]:
    """The error that `failing_status` gives a runner of the faultless unit that ended with
    `status`, as a failure."""
    error = units.failing_status("acceptance/02.14/rust", status, "test result: FAILED.")
    return [Failure("trial", "", 0, error)] if error is not None else []


def none_run(root: Path, unit: str, runner: str, left_out: list[int]) -> units.Outcome:
    """Stands in for a runner that ran nothing and said nothing of it."""
    return {}, None


def only_tool(root: Path, unit: str, runner: str, left_out: list[int]) -> units.Outcome:
    """Runs the `tool/` folder for real, and cannot run any other."""
    if runner == "tool":
        return units.run_tests(root, unit, runner, left_out)
    return {}, "it is not installed"


def stepped(text: str) -> str | None:
    """The step 14 that `units.py` finds for unit `02.14` in a file 02 with this section 8."""
    file = Document("02", "02.md", "# Learner\n\n## 7. Assumptions\n\n14. **Not this.** A record replayed twice.\n\n" + text)
    return units.steps_of(["02.14", "F.1"], {"02": file}).get("02.14")


def kept_of(passes: bool) -> list[Failure]:
    """What `run_tests` keeps of the faultless unit's `tool/` folder, whose one test passes or
    does not: a failure for each line of the file kept that begins `AssertionError`, as the
    traceback of a failing test ends, or one that says that no file was kept."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "acceptance/02.14/tool").mkdir(parents=True)
        (root / "acceptance/02.14/tool/test_replay.py").write_text(tool_test(("test_s001_same_state", passes)))
        units.run_tests(root, "02.14", "tool", [])
        kept = root / progress.FOLDER / units.kept("02.14", "tool")
        if not kept.is_file():
            return [Failure("trial", "", 0, "no file was kept")]
        return [Failure("trial", "", 0, line) for line in kept.read_text().splitlines() if line.startswith("AssertionError")]


def killed(name: str) -> str:
    """A file of tests for a `tool/` folder whose one test leaves a line unfinished, then kills
    its own process, by the signal that leaves no crash report."""
    return (
        "import os\nimport signal\nimport unittest\n\n\nclass Killed(unittest.TestCase):\n"
        f"    def {name}(self):\n        os.write(1, b'unfinished')\n        os.kill(os.getpid(), signal.SIGKILL)\n"
    )


def meets(name: str, mine: str, other: str, wait: float) -> str:
    """A file of tests for a `tool/` folder whose one test leaves the mark `mine` beside the
    folder and passes only where the mark `other` comes within `wait` seconds. One that gives
    up takes its own mark away."""
    return (
        "import time\nimport unittest\nfrom pathlib import Path\n\n\nclass Met(unittest.TestCase):\n"
        f"    def {name}(self):\n"
        "        marks = Path(__file__).resolve().parents[1] / 'marks'\n"
        "        marks.mkdir(exist_ok=True)\n"
        f"        (marks / '{mine}').write_text('')\n"
        f"        deadline = time.monotonic() + {wait}\n"
        f"        while not (marks / '{other}').exists():\n"
        "            if time.monotonic() > deadline:\n"
        f"                (marks / '{mine}').unlink()\n"
        "                self.fail('alone')\n"
        "            time.sleep(0.02)\n"
    )


def driven(files: dict[str, str], jobs: str) -> list[Failure]:
    """What `tool_tests.py` says of a `tool/` folder of these files, with `GATE_TOOL_JOBS` as
    `jobs`: a failure for each test that did not pass, one for the error, and one for each
    line of what it printed that names a file."""
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch) / "tool"
        folder.mkdir()
        for name, text in files.items():
            (folder / name).write_text(text)
        environment = {**toolchain.offline_environment(), tool_tests.JOBS: jobs}
        words = [sys.executable, str(Path(tool_tests.__file__).resolve()), str(folder)]
        done = subprocess.run(words, cwd=scratch, env=environment, capture_output=True, text=True, errors="replace", check=False)
        outcomes, error = units.read_tool(done.stdout, "it printed nothing")
        found = [Failure("trial", name, 0, "did not pass") for name, good in sorted(outcomes.items()) if not good]
        found += [Failure("trial", "", 0, str(error))] if error is not None else []
        return found + [Failure("trial", "", 0, line) for line in done.stdout.splitlines() if line.startswith("--- file: ")]


# A report of vitest's in which one test failed and one file of tests could not be run.
VITEST_FAILED = json.dumps(
    {
        "testResults": [
            {
                "name": "/tree/acceptance/02.14/web/replay.test.ts",
                "status": "failed",
                "assertionResults": [
                    {"title": "s001 same state", "status": "passed", "failureMessages": []},
                    {"title": "s002 scorers", "status": "failed", "failureMessages": ["AssertionError: expected 1 to be 2"]},
                ],
            },
            {"name": "/tree/acceptance/02.14/web/more.test.ts", "status": "failed", "message": "Failed to load", "assertionResults": []},
        ]
    }
)


def kept_unseen() -> list[Failure]:
    """What `git status` says, a failure to each line, of a repository that has no
    `.gitignore`, once the gate has kept a file under `target/gate/`."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        tracking(root)
        progress.keep(root, "02.14-tool.log", "printed\n")
        words = ["git", "status", "--porcelain", "--untracked-files=all"]
        done = subprocess.run(words, cwd=root, env=toolchain.git_environment(), capture_output=True, text=True, check=True)
        return [Failure("trial", "", 0, line) for line in done.stdout.splitlines()]


BY_HAND_TWO = "   - by hand: the owner has to listen. Result: `harness/02.14/s002.json`\n"
CHANGED = tool_test(("test_s001_same_state", True)) + "# Changed.\n"

TWO = (
    "# `02.14` Replay\n\n"
    "1. **A record replayed twice** gives the same state both times.\n"
    "   - test\n"
    "2. **Every scorer is run again** on the captures it scored.\n"
)
OTHER_UNIT = {
    "03.9/statements.md": "# `03.9` Scoring\n\n1. **A stroke is scored** once.\n   - test\n",
    "03.9/tool/test_scoring.py": tool_test(("test_s001_scored", True)),
}
TWO_TESTS = tool_test(("test_s001_same_state", True), ("test_s002_scorers", True))
# The faultless unit with a second statement, whose test is slow.
SLOW_TWO = {"02.14/statements.md": TWO + "   - test, slow\n", "02.14/tool/test_replay.py": TWO_TESTS}


# ---------------------------------------------------------------------------------------
# What the gate says at a terminal
# ---------------------------------------------------------------------------------------


class Screen(io.StringIO):
    """A stream that says whether it is a terminal, as the gate's standard error does."""

    def __init__(self, terminal: bool) -> None:
        super().__init__()
        self.terminal = terminal

    def isatty(self) -> bool:
        return self.terminal


def watched(
    terminal: bool,
    status: int,
    failures: int | None = None,
    seconds: float = 65.4,
    parts: tuple[str, ...] = (),
    begun: bool = True,
) -> list[Failure]:
    """What a run of the gate writes on a standard error that is a terminal, or is not, as it
    tells these parts and ends with `status` after `seconds`, having found `failures`: a
    failure for each line, which gives the line whole, its end included."""
    times = iter((100.0, 100.0 + seconds))
    screen = Screen(terminal)
    told = progress.Progress(screen, clock=lambda: next(times))
    if begun:
        told.begin()
    for part in parts:
        told.part(part)
    if failures is not None:
        told.found(failures)
    told.end(status)
    return [Failure("trial", "", 0, f"wrote {line!r}") for line in screen.getvalue().splitlines(keepends=True)]


def timed() -> list[Failure]:
    """What `times.json` holds, and the lines that `--times` prints, a failure to each, for a
    run whose self-test took 0.62 seconds and its documents 0.04, by a clock made for the
    trial, whose rust took 61.26 and whose unit `00.b` had its tests under `rust/` run for 41.2."""
    readings = iter((10.0, 10.62, 20.0, 20.04))
    times = progress.Times(clock=lambda: next(readings))
    times.take(progress.SELF_TEST, lambda: [])
    times.take("documents", lambda root: [], Path("."))
    times.parts.update({"rust": 61.26})
    times.tests = {"00.b": {"rust": 41.2}}
    held = [Failure("trial", "", 0, f"holds {json.dumps(times.as_json())}")]
    return held + [Failure("trial", "", 0, f"wrote {line!r}") for line in times.lines()]


def alone_timed() -> dict[str, object]:
    """What `times.json` holds of a run of the unit `06.6` alone in which nothing was timed."""
    times = progress.Times()
    times.unit = "06.6"
    return times.as_json()


# ---------------------------------------------------------------------------------------
# The tools of each language, the licences, what is kept out of git, and the network
# ---------------------------------------------------------------------------------------


def ran(tool: str, out: str = "", err: str = "", status: int = 1, report: str | None = None) -> list[Failure]:
    """What the gate reads from the first command of the toolchain that runs `tool`, had it
    printed `out` and `err` and ended with `status`. `{root}` in a text stands for the top
    of the tree, which a tool that prints whole paths names. `report` is what vitest left."""
    command = next(command for command in toolchain.commands() if toolchain.tool_of(command) == tool)
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch).resolve()
        if report is not None:
            path = root / command.folder / toolchain.VITEST_REPORT
            path.parent.mkdir(parents=True)
            path.write_text(report.replace("{root}", str(root)))
        said = toolchain.Ran(command, status, out.replace("{root}", str(root)), err.replace("{root}", str(root)))
        return toolchain.read(root, said)


def clippy_said(path: str, line: int, message: str, code: str) -> str:
    """One message of clippy, as `--message-format=json` prints it."""
    span = {"file_name": path, "line_start": line, "is_primary": True}
    told = {"level": "error", "message": message, "code": {"code": code}, "spans": [span]}
    return json.dumps({"reason": "compiler-message", "message": told})


# The dependency file that the compiler leaves beside what clippy built for a library, as
# it is on this tree. `{deps}` stands for the folder of both, and the second argument for
# the Rust files that the library was made from.
DEPENDENCY_FILE = (
    "{deps}/lesson-0dacce9a722adf2e.d: {sources} Cargo.toml\n\n"
    "{deps}/liblesson-0dacce9a722adf2e.rmeta: {sources} Cargo.toml\n\n"
    "{each}Cargo.toml:\n\n# env-dep:CLIPPY_ARGS=\n# env-dep:CLIPPY_CONF_DIR\n"
)


def dependency_file(deps: Path, *sources: str) -> str:
    each = "".join(f"{source}:\n" for source in sources)
    return DEPENDENCY_FILE.format(deps=deps, sources=" ".join(sources), each=each)


def dependencies_read(files: dict[str, str], built: str) -> list[Failure]:
    """What `dependencies_of` reads for `built`, in a folder of what the compiler made that
    holds these files: a failure for each Rust file, or one that says it found none."""
    with tempfile.TemporaryDirectory() as folder:
        deps = Path(folder).resolve()
        for name, text in files.items():
            (deps / name).write_text(text.replace("{deps}", str(deps)))
        found = toolchain.dependencies_of(deps / built)
    if found is None:
        return [Failure("trial", "", 0, "no dependency file")]
    return [Failure("trial", path, 0, "read") for path in sorted(found)]


def built_by_clippy(sources: dict[str, str], compiled: list[str] | None) -> list[Failure]:
    """`check_built` on a small repository that holds the package `lesson` with these files,
    and what clippy printed for it: the library, made from `compiled` as its dependency file
    says, or with no dependency file where `compiled` is nothing. Clippy also built `serde`,
    which is no package of the workspace and whose dependency file names every file."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        subprocess.run(["git", "init", "--quiet"], cwd=root, env=toolchain.git_environment(), check=True)
        (root / ".gitignore").write_text("target/\n")
        for path, text in {"crates/lesson/Cargo.toml": '[package]\nname = "lesson"\n', **sources}.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text(text)
        deps = root / "target" / "debug" / "deps"
        deps.mkdir(parents=True)
        lesson = deps / "liblesson-0dacce9a722adf2e.rmeta"
        serde = deps / "libserde-1d2c3b4a59687706.rmeta"
        lesson.write_text("")
        serde.write_text("")
        if compiled is not None:
            (deps / "lesson-0dacce9a722adf2e.d").write_text(dependency_file(deps, *compiled))
        (deps / "serde-1d2c3b4a59687706.d").write_text(f"{deps}/serde-1d2c3b4a59687706.d: {' '.join(sources)}\n")
        identifier = f"path+file://{root}/crates/lesson#0.1.0"
        manifest = str(root / "crates" / "lesson" / "Cargo.toml")
        source = str(root / "crates" / "lesson" / "src" / "lib.rs")
        target = {"kind": ["lib"], "crate_types": ["lib"], "name": "lesson", "src_path": source}
        printed = [
            {
                "reason": "compiler-artifact",
                "package_id": f"{CRATES_IO}serde@1.0.230",
                "filenames": [str(serde)],
                "fresh": True,
            },
            {
                "reason": "compiler-artifact",
                "package_id": identifier,
                "manifest_path": manifest,
                "target": target,
                "features": [],
                "filenames": [str(lesson)],
                "executable": None,
                "fresh": False,
            },
            {"reason": "build-finished", "success": True},
        ]
        packages: list[dict[str, object]] = [{"name": "lesson", "id": identifier, "manifest_path": manifest}]
        return toolchain.check_built(root, packages, "\n".join(json.dumps(line) for line in printed) + "\n")


# A package's settings of mypy and pytest, and the interface's of TypeScript, as on this tree.
PYPROJECT = (
    '[project]\nname = "pipeline"\n\n[tool.mypy]\nstrict = true\nfiles = ["src", "tests"]\n\n'
    '[tool.pytest.ini_options]\ntestpaths = ["tests"]\n'
)
TSCONFIG = '{"extends": "$app/tsconfig", "include": ["src", "*"], "exclude": ["src/service-worker"]}\n'
# The files of a package and of `app/` that each tool reads.
READ_PYTHON = ["pipeline/pyproject.toml", "pipeline/src/pipeline/cli.py", "pipeline/tests/test_cli.py"]
READ_WEB = ["app/vite.config.ts", "app/eslint.config.js", "app/src/routes/+page.svelte", "app/src/routes/page.test.ts"]


def pytest_reported(*tests: tuple[str, str]) -> str:
    """A report of pytest in JUnit's XML, as it leaves one, that names these tests, each by
    its `classname` and its `name`."""
    cases = "".join(f'<testcase classname="{classname}" name="{name}" time="0.001" />' for classname, name in tests)
    return (
        '<?xml version="1.0" encoding="utf-8"?><testsuites name="pytest tests"><testsuite name="pytest">'
        f"{cases}</testsuite></testsuites>"
    )


# What pytest reports of the file of tests of `READ_PYTHON`.
REPORTED = pytest_reported(("tests.test_cli", "test_help"))


def vitest_ran(*paths: str) -> list[Failure]:
    """What the gate makes of the files of `READ_WEB` and these, where vitest's report says it
    ran `app/src/routes/page.test.ts`, which a whole path names, as vitest prints it."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        report = json.dumps({"testResults": [{"name": str(root / "app/src/routes/page.test.ts"), "assertionResults": []}]})
        return toolchain.unread_by_vitest(root, report, [*READ_WEB, *paths])


def ready_in_nothing() -> list[Failure]:
    """The reason that `ready` gives in a folder where nothing is installed, as a failure."""
    with tempfile.TemporaryDirectory() as folder:
        reason = toolchain.ready(Path(folder))
    return [Failure("toolchain", "", 0, reason)] if reason is not None else []


TRIAL_LICENCES = frozenset({"MIT", "ISC", "Apache-2.0 WITH LLVM-exception"})


def judged(*expressions: str) -> list[Failure]:
    """A failure for each expression of licences that the list of the trial refuses."""
    return [
        Failure("trial", "", 0, f"refused `{expression}`")
        for expression in expressions
        if not licences.allows(expression, TRIAL_LICENCES)
    ]


def excepting(*excepted: licences.Excepted) -> list[Failure]:
    """Three dependencies, one of whose licence is allowed, held to the trial's list."""
    found = [
        licences.Package("cargo", "fine", "1.0.0", "MIT"),
        licences.Package("cargo", "copyleft", "2.0.0", "GPL-3.0-only"),
        licences.Package("app", "silent", "0.1.0", None),
    ]
    return licences.check_packages(found, TRIAL_LICENCES, list(excepted))


def licence_list(text: str) -> list[Failure]:
    """What the gate makes of `licences.toml` with this text."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / licences.LIST).parent.mkdir(parents=True)
        (root / licences.LIST).write_text(text)
        return licences.read_list(root)[2]


def installed_python(*metadata: str) -> list[Failure]:
    """What the check makes of a Python environment with these distributions in it."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        for number, text in enumerate(metadata):
            info = root / f"pipeline/.venv/lib/python3.15/site-packages/one{number}-1.0.dist-info"
            info.mkdir(parents=True)
            (info / "METADATA").write_text(text)
        return licences.check_packages(licences.python_packages(root, "pipeline"), TRIAL_LICENCES, [])


def cargo_printed(faults: bool) -> list[Failure]:
    """What the check makes of a short sample of what `cargo metadata --format-version 1`
    prints: two members of the workspace, one of which states no licence, and two
    dependencies as they are. With `faults`, one dependency more whose licence is not
    allowed and one that states none."""
    registry = "registry+https://github.com/rust-lang/crates.io-index"

    def package(name: str, version: str, licence: str | None, member: bool = False) -> dict[str, object]:
        identifier = f"path+file:///top/{name}#{name}@{version}" if member else f"{registry}#{name}@{version}"
        return {
            "name": name,
            "version": version,
            "id": identifier,
            "license": licence,
            "license_file": None if licence or member else "LICENSE",
            "source": None if member else registry,
            "manifest_path": f"/top/{name}/Cargo.toml",
        }

    packages = [
        package("chineasier", "0.1.0", "MIT", member=True),
        package("acceptance-F-6", "0.0.0", None, member=True),
        package("itoa", "1.0.19", "MIT OR Apache-2.0"),
        package("r-efi", "5.3.0", "MIT OR Apache-2.0 OR LGPL-2.1-or-later"),
    ]
    if faults:
        packages += [package("copyleft", "2.0.0", "GPL-3.0-only"), package("unstated", "0.1.0", None)]
    printed = json.dumps(
        {
            "packages": packages,
            "workspace_members": [item["id"] for item in packages[:2]],
            "resolve": {"nodes": [], "root": None},
            "target_directory": "/top/target",
            "version": 1,
            "workspace_root": "/top",
        }
    )
    return licences.check_packages(licences.read_cargo_metadata(printed), TRIAL_LICENCES, [])


def pnpm_printed(faults: bool) -> list[Failure]:
    """What the check makes of a short sample of what `pnpm licenses list --json` prints: the
    packages under each licence, one of them in two versions. With `faults`, a package in
    two versions whose licence is not allowed, and one that pnpm puts under `Unknown`."""

    def package(name: str, licence: str, *versions: str) -> dict[str, object]:
        paths = [f"/top/app/node_modules/.pnpm/{name}@{version}/node_modules/{name}" for version in versions]
        return {"name": name, "versions": list(versions), "paths": paths, "license": licence, "description": name}

    listing: dict[str, list[dict[str, object]]] = {
        "MIT": [package("cookie", "MIT", "2.0.2"), package("globals", "MIT", "16.5.0", "17.15.0")],
        "MIT OR Apache-2.0": [package("either", "MIT OR Apache-2.0", "1.0.0")],
    }
    if faults:
        listing["GPL-3.0-only"] = [package("copyleft", "GPL-3.0-only", "1.0.0", "1.1.0")]
        listing["Unknown"] = [package("mystery", "Unknown", "0.0.1")]
    return licences.check_packages(licences.read_pnpm_licences(json.dumps(listing)), TRIAL_LICENCES, [])


def tracking(root: Path, *paths: str) -> None:
    """A repository at `root`, where these files are added by force."""
    root.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "--quiet"], cwd=root, env=toolchain.git_environment(), check=True)
    for path in paths:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text("1\n")
    if paths:
        subprocess.run(["git", "add", "--force", "--", *paths], cwd=root, env=toolchain.git_environment(), check=True)


def tracked_by_git(*paths: str) -> list[Failure]:
    """The check of what is kept out, in a repository where these files are added by force."""
    with tempfile.TemporaryDirectory() as folder:
        tracking(Path(folder), *paths)
        return kept_out.check(Path(folder))


def ignored_and_tracked(ignores: dict[str, str], *paths: str) -> list[Failure]:
    """The check of what is kept out, in a repository with these files of ignore rules, by
    their paths and texts, where these files are added by force."""
    with tempfile.TemporaryDirectory() as folder:
        for name, text in ignores.items():
            (Path(folder) / name).parent.mkdir(parents=True, exist_ok=True)
            (Path(folder) / name).write_text(text)
        tracking(Path(folder), *paths)
        return kept_out.check(Path(folder))


def ignored_outside() -> list[Failure]:
    """The check of what is kept out, in a repository that tracks three files, each named by
    one rule: `run.log` by its `.gitignore`, `notes.txt` by its `.git/info/exclude`, and
    `todo.txt` by the ignore file that its configuration names as `core.excludesFile`."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / ".gitignore").write_text("*.log\n")
        tracking(root, "run.log", "notes.txt", "todo.txt")
        (root / ".git" / "info").mkdir(exist_ok=True)
        (root / ".git" / "info" / "exclude").write_text("notes.txt\n")
        (root / ".git" / "the-users-ignore").write_text("todo.txt\n")
        words = ["git", "config", "core.excludesFile", str(root / ".git" / "the-users-ignore")]
        subprocess.run(words, cwd=root, env=toolchain.git_environment(), check=True)
        return kept_out.check(root)


# Run in a process of its own: the check of what is kept out on the repository that the first
# argument names, with the gate's files found in the folder of the second, printed as JSON.
KEPT_OUT_ELSEWHERE = (
    "import json, sys\n"
    "from dataclasses import asdict\n"
    "from pathlib import Path\n"
    "sys.path.insert(0, sys.argv[2])\n"
    "import kept_out\n"
    "print(json.dumps([asdict(failure) for failure in kept_out.check(Path(sys.argv[1]))]))\n"
)


def kept_out_elsewhere(faulty: bool) -> list[Failure]:
    """The check of what is kept out, run on one repository while git's variables of place
    point at another, as they do in a hook of a linked working copy. With `faulty`, the
    repository checked tracks a file under `data/` and the other does not; without, the
    other way round. The variables are set for a process of its own, since the trials run
    at once and share this one's environment."""
    with tempfile.TemporaryDirectory() as folder:
        checked, other = Path(folder) / "checked", Path(folder) / "other"
        tracking(checked, "data/x.csv" if faulty else "notes/x.csv")
        tracking(other, "notes/x.csv" if faulty else "data/x.csv")
        environment = toolchain.git_environment()
        environment.update(
            {
                "GIT_DIR": str(other / ".git"),
                "GIT_WORK_TREE": str(other),
                "GIT_INDEX_FILE": str(other / ".git" / "index"),
                "GIT_OBJECT_DIRECTORY": str(other / ".git" / "objects"),
            }
        )
        words = [sys.executable, "-c", KEPT_OUT_ELSEWHERE, str(checked), str(Path(__file__).resolve().parent)]
        done = subprocess.run(words, cwd=folder, env=environment, capture_output=True, text=True, check=False)
        if done.returncode != 0:
            return [Failure("trial", "", 0, (done.stderr.strip() or "it printed nothing").splitlines()[-1])]
        return [Failure(**item) for item in json.loads(done.stdout)]


def configured(security: object) -> list[Failure]:
    """What the gate makes of the policies of a `tauri.conf.json` whose `app.security` is
    this."""
    return configured_as({"app": {"security": security}})


def configured_as(config: object) -> list[Failure]:
    """What the gate makes of the policies of a `tauri.conf.json` that holds this."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        path = root / network.POLICY
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(config, indent=2))
        return network.check_config(root)


def sources_holding(
    files: dict[str, str | bytes], check: Callable[[Path], list[Failure]] = network.check_sources
) -> list[Failure]:
    """The check of the addresses in the program's own sources, or another check, in a
    repository that holds these files, each a text or its bytes. Git lists them, so a file
    that is not added counts too."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        subprocess.run(["git", "init", "--quiet"], cwd=root, env=toolchain.git_environment(), check=True)
        for path, text in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            if isinstance(text, bytes):
                (root / path).write_bytes(text)
            else:
                (root / path).write_text(text)
        return check(root)


def configs_beside(paths: list[str]) -> list[Failure]:
    """The check that the configuration has one file, in a repository that holds these
    files, each with an empty object in it. Git lists them, so a file that is not added
    counts too."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        subprocess.run(["git", "init", "--quiet"], cwd=root, env=toolchain.git_environment(), check=True)
        for path in paths:
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_text("{}\n")
        return network.check_one_config(root)


CRATES_IO ="registry+https://github.com/rust-lang/crates.io-index#"


def cargo_metadata(edge: bool, hyper_listed: bool = True) -> dict[str, object]:
    """A short sample of what `cargo metadata --format-version 1 --filter-platform …`
    prints, with the fields that the gate reads. `reqwest` and `hyper` are among the
    packages, and `tauri` requires `reqwest` only with `edge`, as Cargo leaves the edge out
    for a platform that does not need it. Without `hyper_listed`, `hyper` is missing from
    `packages`, and only its ID names it."""
    app = "path+file:///top/src-tauri#chineasier@0.1.0"
    lesson = "path+file:///top/crates/lesson#0.1.0"
    tauri, serde, reqwest, hyper = (
        CRATES_IO + name for name in ("tauri@2.13.0", "serde@1.0.230", "reqwest@0.13.5", "hyper@1.13.1")
    )

    def package(identifier: str, name: str, version: str, source: str | None) -> dict[str, object]:
        return {"name": name, "version": version, "id": identifier, "license": "MIT", "source": source}

    def node(identifier: str, *requires: str) -> dict[str, object]:
        kinds = [{"kind": None, "target": None}]
        deps = [{"name": item.split("#")[1].split("@")[0], "pkg": item, "dep_kinds": kinds} for item in requires]
        return {"id": identifier, "dependencies": list(requires), "deps": deps, "features": ["default"]}

    registry = CRATES_IO.rstrip("#")
    packages = [
        package(app, "chineasier", "0.1.0", None),
        package(lesson, "lesson", "0.1.0", None),
        package(tauri, "tauri", "2.13.0", registry),
        package(serde, "serde", "1.0.230", registry),
        package(reqwest, "reqwest", "0.13.5", registry),
    ]
    if hyper_listed:
        packages.append(package(hyper, "hyper", "1.13.1", registry))
    nodes = [
        node(app, tauri, serde),
        node(lesson),
        node(tauri, serde, *([reqwest] if edge else [])),
        node(serde),
        node(reqwest, hyper),
        node(hyper),
    ]
    return {
        "packages": packages,
        "workspace_members": [app, lesson],
        "resolve": {"nodes": nodes, "root": None},
        "target_directory": "/top/target",
        "version": 1,
        "workspace_root": "/top",
    }


# What Cargo's own resolution for the target would hold for the workspace of
# `cargo_metadata`: its members and the crates that the program builds. The second holds
# `reqwest` and `hyper` too, as it would if Tauri required `reqwest` on that target.
RESOLVED = frozenset({"chineasier", "lesson", "tauri", "serde"})
RESOLVED_WITH_REQWEST = RESOLVED | {"reqwest", "hyper"}

# A short sample of what `network.TREE` prints, as it is on this tree: a member of the
# workspace with its folder in brackets, a procedural macro, a package given a second time
# with `(*)`, and a blank line before the next member.
TREE_PRINTED = (
    "chineasier v0.1.0 (/top/src-tauri)\n"
    "serde v1.0.230\n"
    "serde_core v1.0.230\n"
    "serde_derive v1.0.230 (proc-macro)\n"
    "proc-macro2 v1.0.107\n"
    "specta v2.0.0-rc.29\n"
    "tauri v2.13.0\n"
    "serde v1.0.230 (*)\n"
    "\n"
    "lesson v0.1.0 (/top/crates/lesson)\n"
)


def tree_read(printed: str) -> list[Failure]:
    """A failure for each name that the gate reads in what `cargo tree` printed, or one that
    gives the reason it cannot read it."""
    try:
        names = network.read_tree(printed)
    except ValueError as error:
        return [Failure("trial", "", 0, f"cannot be read: {error}")]
    return [Failure("trial", "", 0, f"read `{name}`") for name in sorted(names)]


def chained() -> list[Failure]:
    """The path by which the workspace requires a crate, as a failure."""
    names = {"a": "app", "t": "tauri", "r": "reqwest", "s": "serde"}
    requires = {"a": ["s", "t"], "t": ["r", "s"], "r": [], "s": []}
    return [Failure("trial", "", 0, " → ".join(network.chain(names, requires, ["a"], "reqwest")))]


# ---------------------------------------------------------------------------------------
# The seams
# ---------------------------------------------------------------------------------------

# A file whose section 3.1 gives commands of the pipeline and whose section 3.2 a function
# of a crate; a file whose section 3.1 gives commands of the Rust core; and a file of the
# speech package, which writes `track` with its arguments across two lines, and later with
# fewer.
SEAMS_01 = (
    "# Graph\n\n## 3. Interfaces\n\n"
    "### 3.1 Pipeline commands (developer-facing)\n\n"
    "| Command | Does |\n|---|---|\n"
    "| `fetch` | Fetches. |\n"
    "| `clips check` / `clips ingest VOICE` | Work on clips. |\n"
    "| `review clips --speaker` | Shows the clips to a speaker. |\n"
    "| `texts prove MODEL [DIR]` | Proves a reviewer. |\n"
    "| The `layout` hook | Runs inside `build`. |\n\n"
    "### 3.2 The crate\n\n"
    "| Function | Returns |\n|---|---|\n| `node(id)` | A node. |\n\n"
    "## 4. Design\n"
)
SEAMS_04 = (
    "# Building\n\n## 3. Interfaces\n\n### 3.1 Spelling\n\n"
    "| Command | Does |\n|---|---|\n| `spell_next` | Gives the next letter. |\n\n## 4. Design\n"
)
SEAMS_06 = (
    "# Speech\n\n## 3. Interfaces\n\n"
    "The package has the function `track(audio,\nrange)`, and `track(audio)` takes the usual range. "
    "`judge(curve)` judges.\nOperations: `ping`, and `clip_tone`. `speech install` installs.\n\n"
    "## 4. Design\n"
)
# Files of the Rust core. File 02 writes `learner_record_attempt` with no brackets before the
# place that gives its arguments, and a developer tool across two lines; file 03 writes
# `pad_enter` with fewer arguments after the place that gives them; file 07 has an event,
# and the name of another only inside a longer span of code.
SEAMS_02 = (
    "# Learner\n\n## 3. Interfaces\n\n### 3.1 Profile commands (UI)\n\n"
    "| Command | Successful result |\n|---|---|\n"
    "| `profile_list()` / `profile_open(id)` | The profiles, and the one now open. |\n\n"
    "### 3.2 Learner commands\n\n`learner_record_attempt` is never opened to the web view.\n\n"
    "| Command | Returns |\n|---|---|\n"
    "| `learner_record_attempt(attempt, parts)` | Stores the attempt. |\n"
    "| `learner_calibration(id?)` | The calibration of that ID, or the one in force. |\n"
    "| `learner_loop(loop)` | The loop as planned. |\n\n"
    "### 3.4 Developer tools\n\n`learner replay` (rebuilds the state) and `learner\ncaptures` (counts the captures).\n\n"
    "## 4. Design\n"
)
SEAMS_03 = (
    "# Pad\n\n## 3. Interfaces\n\n### 3.1 Pad commands (UI to Rust)\n\n"
    "| Command | Does |\n|---|---|\n"
    "| `pad_enter(rect, gestures)` | Starts write mode. |\n"
    "| `pad_stream(channel)` | Opens the channel. |\n\n"
    "A lesson calls `pad_enter(rect)` alone.\n\n## 4. Design\n"
)
SEAMS_07 = (
    "# Lessons\n\n## 3. Interfaces\n\n### 3.1 Lesson commands (UI to Rust)\n\n"
    "Events: `lesson:step`, when the step in hand changes. A step that waits sends `lesson:busy { step, why }`.\n\n"
    "## 4. Design\n"
)
# The units of the trials of the seams. `01.1` builds each form of a sub-command, and each
# unit from `02.1` on one command of the core, a tool, an event or a kind not taught. The
# `builds` of the first unit stands on line 5 of the list, and that of each one after it 5
# lines on.
SEAMS_LIST = "## Stage 1\n\n" + "\n".join(
    f"### `{name}` A unit\n\n- builds: {builds}\n- writes: {writes}\n"
    for name, builds, writes in (
        ("01.1", "`fetch`, `clips ingest`, `review clips --speaker`, `texts prove`", "`pipeline/`"),
        ("01.2", "`layout hook`", "`pipeline/`"),
        ("01.3", "`node`", "`crates/graph/`"),
        ("01.4", "`fetch`, `node`", "`pipeline/`, `src-tauri/`"),
        ("06.1", "`track`", "`speech/`, `harness/06.1/`"),
        ("06.2", "`ping`, `clip_tone`", "`speech/`"),
        ("06.3", "`speech install`", "`speech/`"),
        ("06.4", "`judge`", "`speech/`, `src-tauri/`"),
        ("04.9", "`spell_next`", "`crates/lesson/`, `pipeline/`"),
        ("02.1", "`profile_list`", "`crates/learner/`, `src-tauri/`"),
        ("02.5", "`profile_open`", "`crates/learner/`, `src-tauri/`"),
        ("02.2", "`learner_record_attempt`", "`crates/learner/`, `src-tauri/`"),
        ("02.4", "`learner_calibration`", "`crates/learner/`, `src-tauri/`"),
        ("03.1", "`pad_enter`", "`crates/trackpad/`, `src-tauri/`, `harness/03.1/`"),
        ("03.2", "`pad_stream`", "`crates/trackpad/`, `src-tauri/`"),
        ("02.3", "`learner captures`", "`crates/learner/`, `src-tauri/`"),
        ("07.1", "`lesson:step`", "`crates/lesson/`, `src-tauri/`, `app/`"),
        ("06.14", "`speech install`", "`speech/`, `src-tauri/`"),
        ("01.5", "`layout hook`", "`pipeline/`, `crates/graph/`"),
        ("02.12", "`learner_loop`", "`crates/learner/`, `src-tauri/`"),
        ("07.12", "`lesson:busy`", "`crates/lesson/`, `src-tauri/`, `app/`"),
    )
)
HELP = seams.Argument("HELP", ("-h", "--help"), False)
GROUP = [HELP, seams.Argument("COMMAND", (), False, steps=True)]
# What the parser of a pipeline gives in which every sub-command of `01.1` is there, one with
# an argument and an option more that a call may leave out.
SUBCOMMANDS = {
    "": GROUP,
    "fetch": [HELP],
    "clips": GROUP,
    "clips ingest": [
        HELP,
        seams.Argument("VOICE"),
        seams.Argument("LIMIT", (), False),
        seams.Argument("AGAIN", ("--again",), False),
    ],
    "review": GROUP,
    "review clips": [HELP, seams.Argument("SPEAKER", ("--speaker",), False)],
    "texts": GROUP,
    "texts prove": [HELP, seams.Argument("MODEL"), seams.Argument("DIR", (), False)],
}
PITCH = "speech/src/speech/pitch.py"
# A speech package in which the function of `06.1` and the operations of `06.2` are there.
SPEECH = {
    PITCH: "def track(audio, range, step=10, *, quiet=False):\n    return []\n",
    seams.SERVICE: 'OPERATIONS: dict[str, object] = {\n    "ping": len,\n    "clip_tone": len,\n}\n',
}


COMMANDS = "src-tauri/src/commands.rs"
STORE = "crates/learner/src/store.rs"
TRACKPAD = "crates/trackpad/src/lib.rs"
PROGRAM = "crates/learner/src/bin/learner.rs"
# The root file of the program `learner`, which writes out the words of its sub-commands.
LEARNER_TOOL = (
    "fn main() -> ExitCode {\n"
    "    match env::args().nth(1).as_deref() {\n"
    '        Some("replay") => replay(),\n'
    '        Some("captures") => captures(),\n'
    "        _ => ExitCode::from(2),\n"
    "    }\n"
    "}\n"
)
# The bindings as the generating crate writes them, with one event that the interface collects.
GENERATED = (
    "// This file has been generated by Tauri Specta. Do not edit this file manually.\n\n"
    "/** Events */\n"
    "export const events = {\n"
    '\tlessonStep: makeEvent<{ step: Step }>("lesson:step"),\n'
    "};\n\n"
    "/** Built-in Tauri events */\n"
    "export const tauriEvents = {\n"
    "\t/** A window's size changed. */\n"
    '\twindowResized: makeEvent<{ width: number; height: number }>("tauri://resize"),\n'
    "};\n"
)
# Code of the Rust core in which every command, tool and event of the units from `02.1` to
# `07.1` is there as the text gives it.
CORE_CODE = {
    COMMANDS: (
        "#[tauri::command]\n#[specta::specta]\n"
        "pub async fn profile_list(state: State<'_, Core>) -> Vec<Profile> {\n    Vec::new()\n}\n\n"
        "pub fn profile_open(id: String) {}\n\n"
        "pub fn learner_calibration(id: Option<String>) {}\n\n"
        "pub fn pad_enter(window: Window, rect: Rect, gestures: bool) -> Device {}\n"
    ),
    STORE: "impl Store {\n    pub fn learner_record_attempt(&mut self, attempt: Attempt, parts: Vec<Part>) {}\n}\n",
    TRACKPAD: "pub fn pad_stream(channel: Channel) {}\n",
    PROGRAM: LEARNER_TOOL,
    seams.BINDINGS: GENERATED,
}


def seamed(
    *looked_at: str,
    commands: dict[str, list[seams.Argument]] | None = SUBCOMMANDS,
    modules: dict[str, str] = SPEECH,
    sources: dict[str, str] = CORE_CODE,
) -> list[Failure]:
    """The check of the seams for these units, with the parser's sub-commands, the speech
    package's modules, and the files of the Rust core and the bindings as given. With no
    `commands` the parser cannot be made."""
    texts = {"01": SEAMS_01, "02": SEAMS_02, "03": SEAMS_03, "04": SEAMS_04, "06": SEAMS_06, "07": SEAMS_07}
    found = {key: Document(key, f"{key}.md", text) for key, text in texts.items()}
    listed = Document("list.md", "list.md", SEAMS_LIST)

    def made() -> dict[str, list[seams.Argument]]:
        if commands is None:
            raise seams.NoParser("ImportError: a trial")
        return commands

    return seams.check_seams(seams.read_seams(found, listed, looked_at), made, modules, sources)


def cored(unit: str, sources: dict[str, str]) -> list[Failure]:
    """The check of the seams for one unit of the Rust core, whose code is these files alone."""
    return seamed(unit, sources=sources)


def subcommanded(path: str, *arguments: seams.Argument) -> list[Failure]:
    """The seams of `01.1` where the sub-command at `path` takes these arguments."""
    return seamed("01.1", commands={**SUBCOMMANDS, path: list(arguments)})


def small_package(folder: Path, files: dict[str, str]) -> None:
    """Makes `folder` a small project `pipeline` that holds these files, with an environment
    of the Python that runs the trial, where what is under `src/` is installed as uv installs
    the pipeline: by its path. Nothing is fetched."""
    files = {"pyproject.toml": '[project]\nname = "pipeline"\nversion = "0"\nrequires-python = ">=3.11"\n', **files}
    for name, text in files.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text)
    venv.EnvBuilder(symlinks=True, with_pip=False).create(folder / ".venv")
    installed = next((folder / ".venv").glob("lib/python*/site-packages"))
    (installed / "pipeline.pth").write_text(f"{folder / 'src'}\n")


def parser_printed(cli: str, beside: dict[str, str] | None = None, tool: str | None = None) -> list[Failure]:
    """What the gate reads of the parser of a small package `pipeline` whose `cli.py` is this:
    a failure for each argument of each sub-command, or one for the reason why the parser
    cannot be made. `beside` are further files of the project's folder. The package's Python
    is started as the gate starts it, or with `tool`."""
    with tempfile.TemporaryDirectory() as folder:
        small_package(Path(folder), {"src/pipeline/cli.py": cli, **(beside or {})})
        try:
            commands = seams.read_commands(Path(folder), *([(tool,)] if tool is not None else []))
        except seams.NoParser as error:
            return [Failure("trial", "", 0, f"no parser: {error}")]
    found: list[Failure] = []
    for path, arguments in commands.items():
        for argument in arguments:
            if argument.name != "HELP":
                said = [argument.name, *argument.options, "required" if argument.required else "free"]
                said += ["sub-command"] if argument.steps else []
                said += [f"group {argument.one_of}"] if argument.one_of else []
                found.append(Failure("trial", path, 0, " ".join(said) + "."))
    return found


def seams_of_a_repository(cli: str) -> list[Failure]:
    """The whole check of the seams on a repository where `01.4`, a unit that writes in
    `pipeline/`, is in flight, and whose pipeline is a small package with this `cli.py`."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        tracking(root)
        for name, text in {
            "docs/orchestration/work-list.md": SEAMS_LIST,
            "docs/architecture/01-graph.md": SEAMS_01,
        }.items():
            (root / name).parent.mkdir(parents=True)
            (root / name).write_text(text)
        small_package(root / "pipeline", {"src/pipeline/cli.py": cli})
        return seams.check(root, {"01.4"})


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
    # The work list: its form.
    Case("work list: a clean list", lambda: listed()),
    Case(
        "work list: a heading that is not an entry's",
        lambda: listed("### `00.b` The shared names", "### 00.b The shared names"),
        ("an entry's heading is the unit's name as code", "`00.b` has no entry"),
    ),
    Case(
        "work list: a stage left out",
        lambda: listed("## Stage 5\n\n", ""),
        ("the headings of the list are",),
    ),
    Case(
        "work list: a field that is not one",
        lambda: listed("- open: The step names no source.", "- note: The step names no source."),
        ("`note` is not a field of an entry",),
    ),
    Case(
        "work list: a field twice",
        lambda: listed("- class: routine\n- open:", "- class: routine\n- class: hard\n- open:"),
        ("`01.1` has the field `class` twice",),
    ),
    Case(
        "work list: fields out of order",
        lambda: listed(
            "- writes: `pipeline/`\n- waits: `01.2`\n", "- waits: `01.2`\n- writes: `pipeline/`\n"
        ),
        ("the fields of `01.1` are not in the order of the list",),
    ),
    Case(
        "work list: a field that every entry has, left out",
        lambda: listed("- writes: `pipeline/`\n", ""),
        ("`01.1` has no field `writes`",),
    ),
    Case(
        "work list: a field with nothing in it",
        lambda: listed("- calls: 01: `node`", "- calls: "),
        ("`07.1a`: `calls` holds nothing, and a line with nothing to hold is left out",),
    ),
    Case(
        "work list: a field with nothing after its colon",
        lambda: listed("- reads: 01: 3.2\n- builds", "- reads:\n- builds"),
        ("`01.2`: `reads` holds nothing",),
    ),
    Case(
        "work list: a field whose value begins on the next line",
        lambda: listed(
            "- reads: 07: 3.1, 4.2; 01: 3.2", "- reads:\n  07: 3.1, 4.2;\n  01: 3.2"
        ),
    ),
    Case(
        "work list: a feasibility test whose class is empty",
        lambda: listed("- needs: `00.a`\n- class: hard, by hand", "- needs: `00.a`\n- class: "),
        ("`F.1`: `class` holds nothing",),
    ),
    Case(
        "work list: a feasibility test with no class",
        lambda: listed("- needs: `00.a`\n- class: hard, by hand\n", "- needs: `00.a`\n"),
        ("`F.1` has no field `class`",),
    ),
    Case(
        "work list: a unit checked by hand that writes nothing",
        lambda: listed("- writes: `crates/lesson/`, `app/`, `harness/07.1a/`", "- writes: "),
        ("`07.1a`: `writes` holds nothing",),
    ),
    Case(
        "work list: a unit checked by hand with no line for what it writes",
        lambda: listed("- writes: `crates/lesson/`, `app/`, `harness/07.1a/`\n", ""),
        ("`07.1a` has no field `writes`",),
    ),
    Case(
        "work list: a unit that builds nothing in a line of its own",
        lambda: listed("- builds: `lesson_typed`", "- builds: "),
        (
            "`07.1b`: `builds` holds nothing",
            "`lesson_typed`, which file 07 section 3 defines, is built by no unit",
        ),
    ),
    Case(
        "work list: a unit that needs nothing in a line of its own",
        lambda: listed("- needs: `07.1a`", "- needs: "),
        ("`07.1b`: `needs` holds nothing",),
    ),
    Case(
        "work list: a unit that waits for nothing in a line of its own",
        lambda: listed("- waits: `01.2`", "- waits: "),
        ("`01.1`: `waits` holds nothing",),
    ),
    Case(
        "work list: an open point with nothing in it",
        lambda: listed("- open: The step names no source.", "- open: "),
        ("`01.1`: `open` holds nothing",),
    ),
    Case(
        "work list: a line that is no field",
        lambda: listed("- class: hard\n\n## Stage 2", "- class: hard\nBuilt last.\n\n## Stage 2"),
        ("this line of `01.2` is not a field",),
    ),
    Case(
        "work list: a second entry for one unit",
        lambda: listed(
            "## Stage 2\n\n",
            "## Stage 2\n\n### `01.2` Read side\n\n- reads: 01: 3.2\n"
            "- writes: `crates/graph/`\n- class: hard\n\n",
        ),
        ("`01.2` has a second entry",),
    ),
    # The work list: units and steps.
    Case(
        "work list: a step with no entry",
        lambda: listed(
            found=built(
                **{"01": BUILT["01"].replace("\n\n## 9.", "\n3. **Words.** Text.\n\n## 9.")}
            )
        ),
        ("step 3 of file 01 has no entry",),
    ),
    Case(
        "work list: an entry with no step",
        lambda: listed(
            "## Stage 2\n\n",
            "## Stage 2\n\n### `01.3` Words\n\n- reads: 01: 3.2\n"
            "- writes: `pipeline/`\n- class: routine\n\n",
        ),
        ("file 01 has no step 3",),
    ),
    Case(
        "work list: a title that is not the step's",
        lambda: listed("### `01.2` Read side", "### `01.2` The read side"),
        ('`01.2` is titled "The read side"',),
    ),
    Case(
        "work list: a step with an entry and parts as well",
        lambda: listed(
            "## Stage 4\n\n",
            "## Stage 4\n\n### `07.1` Keys\n\n- reads: 07: 3.1\n"
            "- writes: `app/`\n- class: routine\n\n",
        ),
        ("step 1 of file 07 has an entry and parts as well", "is marked for stage 3 and 9"),
    ),
    Case(
        "work list: parts not lettered from a on",
        lambda: listed("### `07.1b` Keys", "### `07.1c` Keys"),
        ("lettered a, c", "`07.1a` waits for `07.1b`, which has no entry"),
    ),
    Case(
        "work list: a part at a stage its step is not marked for",
        lambda: listed("## Stage 9\n\n" + LAST, LAST + "\n## Stage 9\n"),
        ("is marked for stage 3 and 9, and its entries stand at 3 and 8",),
    ),
    Case(
        "work list: a step marked for two stages in one phrase",
        lambda: listed(found=built(**{"07": BUILT["07"].replace(MARK, "(steps 3 and 8)")})),
        ("is marked for stage 3 and 8, and its entries stand at 3 and 9",),
    ),
    Case(
        "work list: a step marked for three stages, with a comma",
        lambda: listed(found=built(**{"07": BUILT["07"].replace(MARK, "(steps 3, 5 and 8)")})),
        ("is marked for stage 3 and 5 and 8, and its entries stand at 3 and 9",),
    ),
    Case(
        "work list: a step marked for three stages, with a comma before the and",
        lambda: listed(found=built(**{"07": BUILT["07"].replace(MARK, "(steps 3, 5, and 8)")})),
        ("is marked for stage 3 and 5 and 8, and its entries stand at 3 and 9",),
    ),
    Case(
        "work list: a step marked for a run of stages",
        lambda: listed(found=built(**{"07": BUILT["07"].replace(MARK, "(steps 3 to 5, and 8)")})),
        ("is marked for stage 3 and 4 and 5 and 8, and its entries stand at 3 and 9",),
    ),
    Case(
        "work list: a step's mark that begins with a capital letter",
        lambda: listed(
            found=built(**{"07": BUILT["07"].replace(MARK, "(Step 3; typing at Stage 8)")})
        ),
        ("is marked for stage 3 and 8, and its entries stand at 3 and 9",),
    ),
    Case(
        "work list: a step marked by the word stage",
        lambda: listed(
            found=built(**{"07": BUILT["07"].replace(MARK, "(stage 3; typing at stage 8)")})
        ),
        ("is marked for stage 3 and 8, and its entries stand at 3 and 9",),
    ),
    Case(
        "work list: a bracket inside the bracket of a step's mark",
        lambda: listed(
            found=built(
                **{"07": BUILT["07"].replace(MARK, "(step 3 (all but typing); typing at step 8)")}
            )
        ),
        ("is marked for stage 3 and 8, and its entries stand at 3 and 9",),
    ),
    Case(
        "work list: a step's mark that is wrapped onto the next line",
        lambda: listed(
            found=built(
                **{"07": BUILT["07"].replace(MARK, "(step 3; the typing\n   keys at step 9)")}
            )
        ),
    ),
    Case(
        "work list: a step's mark whose bracket is never closed",
        lambda: listed(
            found=built(
                **{
                    "07": BUILT["07"].replace(
                        MARK, "(step 3; the typing\n   keys at step 8\n\n   Not step 5)"
                    )
                }
            )
        ),
        ("is marked for stage 3 and 8, and its entries stand at 3 and 9",),
    ),
    Case(
        "work list: a part that does not say which part it is",
        lambda: listed("- part: the typing keys\n", ""),
        ("`07.1b`: a part of a step says which part it is",),
    ),
    Case(
        "work list: a build step under no stage",
        lambda: listed("## Stage 1\n\n" + FIRST, FIRST + "## Stage 1\n\n"),
        ("`01.1` is a build step, and stands under no stage",),
    ),
    Case(
        "work list: a wrapped line of the README that begins with a number is no test",
        lambda: listed(
            found=built(
                README=BUILT["README"].replace(
                    "2. The voices.\n",
                    "2. The voices.\n\nWhat the second test fits is used again at build step\n"
                    "6. No spoken answer is judged before then.\n",
                )
            )
        ),
    ),
    Case(
        "work list: a feasibility test with no entry",
        lambda: listed(
            found=built(
                README=BUILT["README"].replace("2. The voices.\n", "2. The voices.\n3. Pictures.\n")
            )
        ),
        ("`F.3` has no entry",),
    ),
    Case(
        "work list: a name that is no unit's",
        lambda: listed(
            '### `F.2` The voices\n\n- reads: README: "Feasibility tests"; 01: 4.1\n'
            "- writes: `harness/F.2/`",
            '### `G.2` The voices\n\n- reads: README: "Feasibility tests"; 01: 4.1\n'
            "- writes: `harness/G.2/`",
        ),
        ("`G.2` is not the name of a unit", "`F.2` has no entry"),
    ),
    Case(
        "work list: a feasibility test that is not checked by hand",
        lambda: listed("- class: hard, by hand\n", "- class: hard\n"),
        (
            "`F.1` is a feasibility test, and is checked by hand",
            "`F.1` has no check by hand, and so no harness to write",
        ),
    ),
    # The work list: what an entry points at.
    Case(
        "work list: a section that is not there",
        lambda: listed("- reads: 07: 3.1, 4.2; 01: 3.2", "- reads: 07: 3.1, 4.2; 01: 3.9"),
        ("file 01 has no section 3.9",),
    ),
    Case(
        "work list: a heading of the README that is not there",
        lambda: listed('"Architecture", "Build order"', '"Architecture", "Order"'),
        ('the README has not one heading that begins "Order"',),
    ),
    Case(
        "work list: a heading of the README that another heading begins like",
        lambda: listed(found=built(README=BUILT["README"] + "\n## Build order of the tests\n")),
        ('the README has not one heading that begins "Build order"',),
    ),
    Case(
        "work list: sections written in another form",
        lambda: listed("- reads: 01: 3.2\n- builds", "- reads: 01 3.2\n- builds"),
        ('"01 3.2" does not name sections of a file', "`01.2` reads no section of file 01"),
    ),
    Case(
        "work list: a unit that reads nothing of its own file",
        lambda: listed(
            "- reads: 07: 3.1\n- builds: `lesson_typed`",
            "- reads: 01: 3.2\n- builds: `lesson_typed`",
        ),
        ("`07.1b` reads no section of file 07",),
    ),
    Case(
        "work list: a command that its file's section 3 does not write",
        lambda: listed("- builds: `node`, `words_using`", "- builds: `node`, `words_with`"),
        (
            "`words_with` is not written in section 3 of file 01",
            "`words_using`, which file 01 section 3 defines, is built by no unit",
        ),
    ),
    Case(
        "work list: a command built by two units",
        lambda: listed(
            "- builds: `fetch`, `clips make`,", "- builds: `fetch`, `node`, `clips make`,"
        ),
        ("`node` of file 01 is built by `01.1` and by `01.2`",),
    ),
    Case(
        "work list: a command built by steps of two files",
        lambda: listed(
            "- builds: `lesson_typed`",
            "- builds: `lesson_typed`, `node`",
            built(**{"07": NAMES_NODE}),
        ),
        ("`node` is built by `01.2` for file 01 and by `07.1b` for file 07",),
    ),
    Case(
        "work list: a name that two files each give to a command, as the table says",
        lambda: listed(
            "- builds: `lesson_typed`",
            "- builds: `lesson_typed`, `node`",
            built(**{"07": NAMES_NODE}),
            {"node": frozenset({"01", "07"})},
        ),
    ),
    Case(
        "work list: a name built for two files where the table gives it to three",
        lambda: listed(
            "- builds: `lesson_typed`",
            "- builds: `lesson_typed`, `node`",
            built(**{"07": NAMES_NODE}),
            {"node": frozenset({"01", "07", "08"})},
        ),
        (
            "`node` is built by `01.2` for file 01 and by `07.1b` for file 07",
            "the entry is for files 01 and 07 and 08, and the list has it built for file 01 "
            "and file 07",
        ),
    ),
    Case(
        "work list: an entry of the table of shared names that nothing needs",
        lambda: listed(same_name={"node": frozenset({"01", "07"})}),
        (
            "`node` no longer needs its entry among the names that two files share: the entry "
            "is for files 01 and 07, and the list has it built for file 01",
        ),
    ),
    Case(
        "work list: a command twice in what one unit builds",
        lambda: listed(
            "- builds: `node`, `words_using`", "- builds: `node`, `node`, `words_using`"
        ),
        ("`01.2` has `node` twice under `builds`",),
    ),
    Case(
        "work list: a section twice in what one unit reads",
        lambda: listed("- reads: 07: 3.1, 4.2; 01: 3.2", "- reads: 07: 3.1, 3.1, 4.2; 01: 3.2"),
        ("`07.1a` has section 3.1 of file 07 twice under `reads`",),
    ),
    Case(
        "work list: a file twice in what one unit reads",
        lambda: listed("- reads: 07: 3.1, 4.2; 01: 3.2", "- reads: 07: 3.1; 07: 4.2; 01: 3.2"),
        ("`07.1a` has file 07 twice under `reads`",),
    ),
    Case(
        "work list: a command twice in what one unit calls",
        lambda: listed("- calls: 01: `node`", "- calls: 01: `node`, `node`"),
        ("`07.1a` has `node` of file 01 twice under `calls`",),
    ),
    Case(
        "work list: a folder twice in what one unit writes",
        lambda: listed(
            "- writes: `crates/graph/`, `src-tauri/`",
            "- writes: `crates/graph/`, `crates/graph/`, `src-tauri/`",
        ),
        ("`01.2` has `crates/graph/` twice under `writes`",),
    ),
    Case(
        "work list: a unit twice in what one unit needs",
        lambda: listed("- needs: `01.2`, `F.1`", "- needs: `01.2`, `01.2`, `F.1`"),
        ("`07.1a` has `01.2` twice under `needs`",),
    ),
    Case(
        "work list: a unit twice in what one unit waits for",
        lambda: listed("- waits: `07.1b`", "- waits: `07.1b`, `07.1b`"),
        ("`07.1a` has `07.1b` twice under `waits`",),
    ),
    Case(
        "work list: a file twice in what one unit calls",
        lambda: listed("- calls: 01: `node`", "- calls: 01: `node`; 01: `words_using`"),
        ("`07.1a` has file 01 twice under `calls`",),
    ),
    Case(
        "work list: a command that a table defines and no unit builds",
        lambda: listed("`clips make`,\n  `layout hook`", "`layout hook`"),
        (
            "01.md:10: work list: `clips make`, which file 01 section 3 defines, "
            "is built by no unit",
        ),
    ),
    Case(
        "work list: a table inside a fenced block defines no command",
        lambda: listed(
            found=built(
                **{
                    "01": BUILT["01"].replace(
                        FENCED, "```\n| Command | Does |\n|---|---|\n| `ghost` | Nothing. |\n```"
                    )
                }
            )
        ),
    ),
    Case(
        "work list: a table of section 3 that is not one of commands defines none",
        lambda: listed(
            found=built(
                **{
                    "01": BUILT["01"].replace(
                        "### 3.2 The crate\n\n",
                        "### 3.2 The crate\n\n"
                        "| Field | Holds |\n|---|---|\n| `ghost` | A value. |\n\n",
                    )
                }
            )
        ),
    ),
    Case(
        "work list: what stands after a command's name in its row is no part of the name",
        lambda: listed(
            found=built(
                **{"01": BUILT["01"].replace(ROW, "| `fetch [--all] <source>` | Fetches. |\n")}
            )
        ),
    ),
    Case(
        "work list: a command whose name has a colon",
        lambda: listed(
            found=built(**{"01": BUILT["01"].replace(ROW, ROW + "| `lesson:step` | Steps. |\n")})
        ),
        ("`lesson:step`, which file 01 section 3 defines, is built by no unit",),
    ),
    Case(
        "work list: a command whose name has a flag",
        lambda: listed(
            found=built(
                **{"01": BUILT["01"].replace(ROW, ROW + "| `review clips --speaker` | Is. |\n")}
            )
        ),
        ("`review clips --speaker`, which file 01 section 3 defines, is built by no unit",),
    ),
    Case(
        "work list: a row that names a command and something that cannot be read",
        lambda: listed(
            found=built(
                **{"01": BUILT["01"].replace(ROW, ROW + "| `store` and `Zed.y` | Both. |\n")}
            )
        ),
        (
            "`store`, which file 01 section 3 defines, is built by no unit",
            "file 01 section 3 has `Zed.y` in a table of commands",
        ),
    ),
    Case(
        "work list: a row of a table of commands whose name cannot be read",
        lambda: listed(
            found=built(**{"01": BUILT["01"].replace(ROW, ROW + "| `Fetch.all(x)` | Fetches. |\n")})
        ),
        ("01.md:10: work list: file 01 section 3 has `Fetch.all(x)` in a table of commands",),
    ),
    Case(
        "work list: a row of a table of commands that names none",
        lambda: listed(
            found=built(**{"01": BUILT["01"].replace(ROW, ROW + "| Fetching again | Fetches. |\n")})
        ),
        ('file 01 section 3 has "Fetching again" in a table of commands',),
    ),
    Case(
        "work list: a hook is not the command of the same name",
        lambda: listed("`clips make`,\n  `layout hook`", "`clips make`,\n  `layout`"),
        ("`layout hook`, which file 01 section 3 defines, is built by no unit",),
    ),
    Case(
        "work list: a unit that is no build step and builds a command",
        lambda: listed("- writes: `./`", "- builds: `fetch`\n- writes: `./`"),
        ("`00.a` is no build step, and builds no command",),
    ),
    Case(
        "work list: a called command that its file does not write",
        lambda: listed("- calls: 01: `node`", "- calls: 01: `nodes`"),
        ("`nodes` is not written in section 3 of file 01", "no unit of file 01 builds `nodes`"),
    ),
    Case(
        "work list: a called command of the unit's own file",
        lambda: listed("- calls: 01: `node`", "- calls: 01: `node`; 07: `lesson_typed`"),
        ("`07.1a` lists commands of its own file among those it calls",),
    ),
    Case(
        "work list: a called command whose unit is neither needed nor waited for",
        lambda: listed("- needs: `01.2`, `F.1`", "- needs: `F.1`"),
        ("`07.1a` calls `node`, which `01.2` builds, and neither needs that unit nor waits",),
    ),
    Case(
        "work list: a called command whose unit is needed only through another",
        lambda: listed(
            "- builds: `lesson_typed`\n", "- builds: `lesson_typed`\n- calls: 01: `node`\n"
        ),
        ("`07.1b` calls `node`, which `01.2` builds, and neither needs that unit nor waits",),
    ),
    Case(
        "work list: a crate that the layout names on its second line",
        lambda: listed(
            "- writes: `crates/lesson/`\n- needs: `07.1a`",
            "- writes: `crates/ink/`\n- needs: `07.1a`",
        ),
    ),
    Case(
        "work list: a folder that is not in the layout",
        lambda: listed("`crates/graph/`, `src-tauri/`", "`crates/grap/`, `src-tauri/`"),
        ("`crates/grap/` is not a folder of the README's layout",),
    ),
    Case(
        "work list: a folder that no unit writes in",
        lambda: listed("- writes: `crates/lesson/`\n", "- writes: `crates/lesson/`, `data/`\n"),
        ("`data/` is not a folder of the README's layout",),
    ),
    Case(
        "work list: the whole tree, written by a unit that is not the scaffold",
        lambda: listed("- writes: `crates/`\n- needs: `00.a`", "- writes: `./`\n- needs: `00.a`"),
        ("`./` is the whole tree, which only the scaffold writes, and `00.b` is not",),
    ),
    Case(
        "work list: a unit checked by hand with no folder for its harness",
        lambda: listed("`crates/lesson/`, `app/`, `harness/07.1a/`", "`crates/lesson/`, `app/`"),
        ("`07.1a` is checked by hand, and `harness/07.1a/` is not among what it writes",),
    ),
    Case(
        "work list: the folder of another unit's harness",
        lambda: listed("`app/`, `harness/07.1a/`", "`app/`, `harness/07.1/`"),
        ("`harness/07.1/` is not the folder of the unit's own harness, `harness/07.1a/`",),
    ),
    Case(
        "work list: a harness for a unit with no check by hand",
        lambda: listed("`crates/graph/`, `src-tauri/`", "`crates/graph/`, `harness/01.2/`"),
        ("`01.2` has no check by hand, and so no harness to write",),
    ),
    Case(
        "work list: a list that is not written as one",
        lambda: listed("- needs: `07.1a`", "- needs: 07.1a"),
        ("`07.1b`: `needs` is a list of units, each as code",),
    ),
    # The work list: needs and waits.
    Case(
        "work list: a need that has no entry",
        lambda: listed("- needs: `07.1a`", "- needs: `07.1a`, `07.3`"),
        ("`07.1b` needs `07.3`, which has no entry",),
    ),
    Case(
        "work list: a need that stands later",
        lambda: listed("- waits: `01.2`\n", "- needs: `01.2`\n"),
        ("`01.1` needs `01.2`, which stands later in the list",),
    ),
    Case(
        "work list: the scaffold needs a unit of a stage",
        lambda: listed(
            "- writes: `./`\n- class: hard", "- writes: `./`\n- needs: `01.1`\n- class: hard"
        ),
        ("`00.a` needs `01.1`, which stands later in the list",),
    ),
    Case(
        "work list: a feasibility test needs a later test",
        lambda: listed(
            "- writes: `harness/F.1/`\n- needs: `00.a`",
            "- writes: `harness/F.1/`\n- needs: `00.a`, `F.2`",
        ),
        ("`F.1` needs `F.2`, which stands later in the list",),
    ),
    Case(
        "work list: a unit needs a test that is built on a later unit",
        lambda: listed(
            "- needs: `01.1`\n- class: routine, by hand, long job\n\n## Stage 1\n\n"
            "### `01.1` Lock and fetch\n\n- reads: 01: 3.1, 4.1\n"
            "- builds: `fetch`, `clips make`,\n  `layout hook`\n- writes: `pipeline/`\n",
            "- needs: `01.2`\n- class: routine, by hand, long job\n\n## Stage 1\n\n"
            "### `01.1` Lock and fetch\n\n- reads: 01: 3.1, 4.1\n"
            "- builds: `fetch`, `clips make`,\n  `layout hook`\n- writes: `pipeline/`\n"
            "- needs: `F.2`\n",
        ),
        (
            "`01.1` needs `F.2`, which is built on `01.2`, and that stands later in the list",
            "`01.1` waits for `01.2`, which is joined before it starts",
        ),
    ),
    Case(
        "work list: a unit needs a test that is built on an earlier unit and a later one",
        lambda: listed(
            "- needs: `01.1`\n- class: routine, by hand, long job\n\n## Stage 1\n\n"
            "### `01.1` Lock and fetch\n\n- reads: 01: 3.1, 4.1\n"
            "- builds: `fetch`, `clips make`,\n  `layout hook`\n- writes: `pipeline/`\n",
            "- needs: `F.1`, `01.2`\n- class: routine, by hand, long job\n\n## Stage 1\n\n"
            "### `01.1` Lock and fetch\n\n- reads: 01: 3.1, 4.1\n"
            "- builds: `fetch`, `clips make`,\n  `layout hook`\n- writes: `pipeline/`\n"
            "- needs: `F.2`\n",
        ),
        (
            "`01.1` needs `F.2`, which is built on `01.2`, and that stands later in the list",
            "`01.1` waits for `01.2`, which is joined before it starts",
        ),
    ),
    Case(
        "work list: a unit needs a test that needs nothing",
        lambda: listed(
            "- writes: `harness/F.1/`\n- needs: `00.a`\n", "- writes: `harness/F.1/`\n"
        ),
    ),
    Case(
        "work list: a unit of a stage that lists the scaffold",
        lambda: listed("- needs: `01.2`, `F.1`", "- needs: `00.a`, `01.2`, `F.1`"),
        ("every unit of stages 1 to 9 is built on `00.a`",),
    ),
    Case(
        "work list: needs that lead back",
        lambda: listed(
            "- writes: `pipeline/`\n- waits: `01.2`",
            "- writes: `pipeline/`\n- needs: `F.2`\n- waits: `01.2`",
        ),
        ("the needs of `01.1` lead back to it", "the needs of `F.2` lead back to it"),
    ),
    Case(
        "work list: a wait for a unit that is joined before",
        lambda: listed("- waits: `07.1b`", "- waits: `01.2`"),
        ("`07.1a` waits for `01.2`, which is joined before it starts",),
    ),
    Case(
        "work list: a wait for a unit that stands earlier",
        lambda: listed(
            "- needs: `07.1a`\n- class: routine",
            "- needs: `07.1a`\n- waits: `01.1`\n- class: routine",
        ),
        ("`07.1b` waits for `01.1`, which stands earlier in the list",),
    ),
    Case(
        "work list: a unit that waits for itself",
        lambda: listed("- waits: `07.1b`", "- waits: `07.1a`"),
        ("`07.1a` waits for itself",),
    ),
    Case(
        "work list: a unit that needs itself",
        lambda: listed("- needs: `07.1a`\n- class: routine", "- needs: `07.1b`\n- class: routine"),
        ("`07.1b` needs itself", "the needs of `07.1b` lead back to it"),
    ),
    Case(
        "work list: a feasibility test under a stage",
        lambda: listed(
            "- class: hard\n\n## The feasibility tests\n\n### `F.1` The trackpad\n\n"
            '- reads: README: "Feasibility tests"\n- writes: `harness/F.1/`\n- needs: `00.a`\n'
            "- class: hard, by hand\n\n",
            "- class: hard\n\n### `F.1` The trackpad\n\n"
            '- reads: README: "Feasibility tests"\n- writes: `harness/F.1/`\n- needs: `00.a`\n'
            "- class: hard, by hand\n\n## The feasibility tests\n\n",
        ),
        ('`F.1` stands under "The feasibility tests"',),
    ),
    Case(
        "work list: a unit with no step that is called a part",
        lambda: listed(
            '- reads: README: "Architecture", "Build order"',
            '- part: the first half\n- reads: README: "Architecture", "Build order"',
        ),
        ("`00.a` is no part of a step",),
    ),
    Case(
        "work list: commands built, not written as a list",
        lambda: listed("- builds: `lesson_typed`", "- builds: lesson_typed"),
        (
            "`07.1b`: what it builds is a list of names, each as code",
            "`lesson_typed`, which file 07 section 3 defines, is built by no unit",
        ),
    ),
    Case(
        "work list: commands called, not written by their file",
        lambda: listed("- calls: 01: `node`", "- calls: `node`"),
        ('"`node`" does not name commands of a file',),
    ),
    Case(
        "work list: folders not written as a list",
        lambda: listed("- writes: `./`", "- writes: the whole tree"),
        ("`00.a`: what it writes is a list of folders, each as code",),
    ),
    Case(
        "work list: a class that is not one",
        lambda: listed(
            "- class: routine, by hand, long job", "- class: routine, long job, by hand"
        ),
        ("`F.2`: a class is `routine` or `hard`",),
    ),
    Case(
        "work list: an open point that ends inside a bracket",
        lambda: listed(
            "- open: The step names no source.",
            "- open: The step names no source (the report lists what it found.)",
        ),
    ),
    Case(
        "work list: an open point that ends with a question",
        lambda: listed(
            "- open: The step names no source.",
            "- open: Which source does the step name?",
        ),
    ),
    Case(
        "work list: an open point that ends with an exclamation",
        lambda: listed("- open: The step names no source.", "- open: The step names no source!"),
    ),
    Case(
        "work list: an open point that ends inside straight quotation marks",
        lambda: listed("- open: The step names no source.", "- open: The step says \"no source.\""),
    ),
    Case(
        "work list: an open point that ends inside curled quotation marks",
        lambda: listed("- open: The step names no source.", "- open: The step says “no source.”"),
    ),
    Case(
        "work list: an open point that is not a sentence",
        lambda: listed("- open: The step names no source.", "- open: no source"),
        ("`01.1`: what is open is said in whole sentences",),
    ),
    Case(
        "work list: the list is not there",
        lambda: with_nothing(worklist.check),
        ("work list: the file is missing",),
    ),
    # The role files.
    Case("roles: a file for each role but the lead", lambda: roled()),
    Case(
        "roles: a later table of the outline is not the table of roles",
        lambda: roled(ROLES + "\nText.\n\n| Shape | When |\n|---|---|\n| Plain | A unit |\n"),
    ),
    Case(
        "roles: the outline is not there",
        lambda: with_nothing(roles.check),
        ("roles: the file is missing",),
    ),
    Case(
        "roles: a role with no file",
        lambda: roled(builder_hard=None),
        ('the role "Builder" has no file `builder-hard.md`',),
    ),
    Case(
        "roles: a file that is for no role",
        lambda: roled(helper=role_file("helper", "haiku", "medium")),
        ("the outline's table of roles has no role that this file is for",),
    ),
    Case(
        "roles: a model that is not the role's",
        lambda: roled(reviewer=role_file("reviewer", "opus", "high")),
        ("agents/reviewer.md:4: roles: its model is `opus`",),
    ),
    Case(
        "roles: an effort that is not the role's",
        lambda: roled(builder_hard=role_file("builder-hard", "opus", "high")),
        ("its effort is `high`",),
    ),
    Case(
        "roles: the routine builder with the hard builder's model",
        lambda: roled(builder_routine=role_file("builder-routine", "opus", "medium")),
        ("its model is `opus`",),
    ),
    Case(
        "roles: a model that is a word of the role's cell, and not its model",
        lambda: roled(reviewer=role_file("reviewer", "high", "high")),
        ("its model is `high`",),
    ),
    Case(
        "roles: a model written in full",
        lambda: roled(reviewer=role_file("reviewer", "claude-fable-5-2", "high")),
    ),
    Case(
        "roles: a table that gives the reviewer the family that came after",
        lambda: roled(
            ROLES.replace("Fable 5.2, high effort", "Mythos 5.2, high effort"),
            reviewer=role_file("reviewer", "claude-mythos-5-2", "high"),
        ),
    ),
    Case(
        "roles: a reviewer's file left on the family that the table has moved from",
        lambda: roled(ROLES.replace("Fable 5.2, high effort", "Mythos 5.2, high effort")),
        ("its model is `fable`",),
    ),
    Case(
        "roles: a model written in full with another version",
        lambda: roled(reviewer=role_file("reviewer", "claude-fable-5-1", "high")),
        ("its model is `claude-fable-5-1`",),
    ),
    Case(
        "roles: a model written in full with more after its version",
        lambda: roled(reviewer=role_file("reviewer", "claude-fable-5-2-fast", "high")),
        ("its model is `claude-fable-5-2-fast`",),
    ),
    Case(
        "roles: a model written with a capital",
        lambda: roled(reviewer=role_file("reviewer", "Fable", "high")),
        ("its model is `Fable`",),
    ),
    Case(
        "roles: the lowest of the models and of the efforts",
        lambda: roled(scout=role_file("scout", "haiku", "medium")),
        ("agents/scout.md:5: roles: its effort is `medium`",),
    ),
    Case(
        "roles: the highest of the efforts",
        lambda: roled(
            ROLES.replace("Fable 5.2, high effort", "Fable 5.2, max effort"),
            reviewer=role_file("reviewer", "fable", "max"),
        ),
    ),
    Case(
        "roles: a value in quotes",
        lambda: reviewer("model: fable", 'model: "fable"'),
        ("agents/reviewer.md:4: roles: a value is written as YAML reads plain text",),
    ),
    Case(
        "roles: a value with a comment after it",
        lambda: reviewer("effort: high", "effort: high # as the outline has it"),
        ("agents/reviewer.md:5: roles: a value is written as YAML reads plain text",),
    ),
    Case(
        "roles: a description with a colon and a space in it",
        lambda: reviewer("Does one thing.", "Reviews: one unit."),
        ("agents/reviewer.md:3: roles: a value is written as YAML reads plain text",),
    ),
    Case(
        "roles: a description that ends with a colon",
        lambda: reviewer("Does one thing.", "Does one thing:"),
        ("a value is written as YAML reads plain text",),
    ),
    Case(
        "roles: a description that opens with a mark of YAML",
        lambda: reviewer("Does one thing.", "*Does* one thing."),
        ("a value is written as YAML reads plain text",),
    ),
    Case(
        "roles: a description with a colon, a hash and a dash that YAML reads as text",
        lambda: reviewer("Does one thing.", "1 thing - see docs/a.md:3, issue#12, a:b."),
    ),
    Case(
        "roles: a field whose name is in quotes",
        lambda: reviewer("tools:", '"isolation": worktree\ntools:'),
        ("agents/reviewer.md:6: roles: each line of a role file's opening block is",),
    ),
    Case(
        "roles: a field whose name has a hyphen",
        lambda: reviewer("tools:", "run-in-background: true\ntools:"),
        ("each line of a role file's opening block is",),
    ),
    Case(
        "roles: a field written as a key of its own line",
        lambda: reviewer("tools:", "? isolation\ntools:"),
        ("each line of a role file's opening block is",),
    ),
    Case(
        "roles: tools written as a list on the lines that follow",
        lambda: reviewer("tools: Read, Bash", "tools:\n  - Read\n  - Agent"),
        (
            "agents/reviewer.md:7: roles: each line of a role file's opening block is",
            "agents/reviewer.md:8: roles: each line of a role file's opening block is",
        ),
    ),
    Case(
        "roles: a field that is indented",
        lambda: reviewer("effort: high", "  effort: high"),
        ("each line of a role file's opening block is",),
    ),
    Case(
        "roles: an empty line in the opening block",
        lambda: reviewer("effort: high\n", "effort: high\n\n"),
        ("each line of a role file's opening block is",),
    ),
    Case(
        "roles: a field with no space after its colon",
        lambda: reviewer("effort: high", "effort:high"),
        ("each line of a role file's opening block is",),
    ),
    Case(
        "roles: an opening line of dashes that is indented",
        lambda: roled(reviewer="  " + role_file("reviewer", "fable", "high")),
        ("agents/reviewer.md:1: roles: a role file opens with its fields",),
    ),
    Case(
        "roles: a closing line of dashes that is indented",
        lambda: reviewer("tools: Read, Bash\n---", "tools: Read, Bash\n  ---"),
        ("a role file opens with its fields",),
    ),
    Case(
        "roles: a closing line of dashes with something after it",
        lambda: reviewer("tools: Read, Bash\n---", "tools: Read, Bash\n--- #"),
        ("a role file opens with its fields",),
    ),
    Case(
        "roles: a file that is not text in UTF-8",
        lambda: with_roles(reviewer=REVIEWER + "effort: high\ntools: Read\n---\n\nCaf\xe9\n"),
        (".claude/agents/reviewer.md:0: roles: the file is not text in UTF-8",),
    ),
    Case(
        "roles: a folder with the name of a role file",
        lambda: with_roles(notes=None),
    ),
    Case(
        "roles: every tool that a role file may name",
        lambda: roled(
            reviewer=role_file(
                "reviewer",
                "fable",
                "high",
                "Read, Grep, Glob, Edit, Write, Bash, WebSearch, WebFetch",
            )
        ),
    ),
    Case(
        "roles: no line for the tools",
        lambda: reviewer("tools: Read, Bash\n", ""),
        ("a role file states its `tools`",),
    ),
    Case(
        "roles: a line for the tools with none on it",
        lambda: reviewer("tools: Read, Bash", "tools:"),
        ("agents/reviewer.md:1: roles: a role file states its `tools`",),
    ),
    Case(
        "roles: both of the tools that start an agent",
        lambda: roled(reviewer=role_file("reviewer", "fable", "high", "Agent, Task")),
        (
            "`Agent` starts an agent, and no role starts another agent",
            "`Task` starts an agent, and no role starts another agent",
        ),
    ),
    Case(
        "roles: a cell of the table with two models and one effort",
        lambda: roled(ROLES.replace("Fable 5.2, high", "Fable 5.2 or Opus 5.5, high")),
        ("outline.md:8: roles: the table must give `reviewer.md` one model and one effort",),
    ),
    Case(
        "roles: a cell of the table with one model and two efforts",
        lambda: roled(ROLES.replace("5.2, high effort", "5.2, high effort or medium effort")),
        ("the table must give `reviewer.md` one model and one effort",),
    ),
    Case(
        "roles: a cell of the table with an effort and not the word",
        lambda: roled(ROLES.replace("Fable 5.2, high effort", "Fable 5.2 (high)")),
        ("the table must give `reviewer.md` one model and one effort",),
    ),
    Case(
        "roles: a cell of the table that names a model inside another word",
        lambda: roled(ROLES.replace("Fable 5.2, high effort", "Fable 5.2, high effort, no haikus")),
    ),
    Case(
        "roles: a role that the table has twice",
        lambda: roled(ROLES + "| Scout | Haiku 5.5, medium effort | Looks up again. |\n"),
        ('outline.md:11: roles: the table has the role "Scout" a second time',),
    ),
    Case(
        "roles: a third class of builder, which has no file",
        lambda: roled(
            ROLES.replace(
                "for a hard one.", "for a hard one. Haiku 5.5 at low effort for a small one."
            )
        ),
        (
            'the cell of "Builder" gives a model in a sentence that names neither of its '
            "classes, routine and hard: Haiku 5.5 at low effort for a small one.",
        ),
    ),
    Case(
        "roles: a class of builder that the table does not name",
        lambda: roled(ROLES.replace("for a hard one.", "for the other kind.")),
        (
            'and for it the cell of "Builder" says: nothing',
            'the cell of "Builder" gives a model in a sentence that names neither',
        ),
    ),
    Case(
        "roles: a field stated twice",
        lambda: roled(
            reviewer=role_file("reviewer", "fable", "high").replace(
                "tools: Read, Bash\n", "tools: Read, Bash\ntools: Read, Agent\n"
            )
        ),
        ("a role file states its `tools` once, and this is a second time",),
    ),
    Case(
        "roles: the two classes of builder divided by a semicolon",
        lambda: roled(
            ROLES.replace("for a routine unit. Opus", "for a routine unit; Opus"),
            builder_routine=role_file("builder-routine", "opus", "xhigh"),
        ),
        ("its model is `opus`", "its effort is `xhigh`"),
    ),
    Case(
        "roles: a sentence of the table that names both classes of builder",
        lambda: roled(ROLES.replace("for a hard one.", "for a hard one, or a routine one twice.")),
        ("the table must give `builder-routine.md` one model and one effort",),
    ),
    Case(
        "roles: a file that does not open with its fields",
        lambda: roled(reviewer="Standing instructions.\n"),
        ("a role file opens with its fields",),
    ),
    Case(
        "roles: a field left out",
        lambda: roled(
            reviewer=role_file("reviewer", "fable", "high").replace("effort: high\n", "")
        ),
        ("a role file states its `effort`",),
    ),
    Case(
        "roles: a name that is not the file's",
        lambda: roled(reviewer=role_file("review", "fable", "high")),
        ("the file is `reviewer.md`, and its name is `review`",),
    ),
    Case(
        "roles: a role that can start an agent",
        lambda: roled(reviewer=role_file("reviewer", "fable", "high", "Read, Agent")),
        ("no role starts another agent",),
    ),
    Case(
        "roles: the tool that starts an agent, under its older name",
        lambda: roled(reviewer=role_file("reviewer", "fable", "high", "Read, Task")),
        ("no role starts another agent",),
    ),
    Case(
        "roles: tools that are not listed in the form of the role files",
        lambda: roled(reviewer=role_file("reviewer", "fable", "high", "Read,Agent")),
        ("its tools are names with a comma and a space between",),
    ),
    Case(
        "roles: a tool with something written after its name",
        lambda: roled(reviewer=role_file("reviewer", "fable", "high", "Read, Agent(scout)")),
        ("its tools are names with a comma and a space between",),
    ),
    Case(
        "roles: a tool that the gate does not know",
        lambda: roled(reviewer=role_file("reviewer", "fable", "high", "Read, Fork")),
        ("`Fork` is not among the tools that the gate knows to start no agent",),
    ),
    Case(
        "roles: a role file that asks the runner for a working copy",
        lambda: roled(
            reviewer=role_file("reviewer", "fable", "high").replace(
                "tools:", "isolation: worktree\ntools:"
            )
        ),
        ("no role file asks the runner for one",),
    ),
    Case(
        "roles: a field that the outline does not give a role file",
        lambda: roled(
            reviewer=role_file("reviewer", "fable", "high").replace(
                "tools:", "permissionMode: bypassPermissions\ntools:"
            )
        ),
        ("and `permissionMode` is none of them",),
    ),
    Case(
        "roles: a field with a space before its colon",
        lambda: reviewer("tools:", "isolation : worktree\ntools:"),
        ("each line of a role file's opening block is",),
    ),
    Case(
        "roles: an outline with no table of roles",
        lambda: roled("# Outline\n\nNo table.\n"),
        ('no table whose header begins with "Role" was found',),
    ),
    # The acceptance tests.
    Case("tests: a unit's folder with no fault", lambda: tried()),
    Case(
        "tests: a statement's number is left out",
        lambda: listed_as(STATEMENTS.replace("1. **", "2. **")),
        ("numbered from 1 with none left out",),
    ),
    Case(
        "tests: a statement with no line that says how it is tried",
        lambda: listed_as(STATEMENTS.replace("   - test\n", "")),
        ("exactly one line that says how it is tried",),
    ),
    Case(
        "tests: a mark that the list does not know",
        lambda: listed_as(STATEMENTS.replace("- test", "- test, quick")),
        ("a statement is tried by `test`, with its marks in their order",),
    ),
    Case(
        "tests: marks out of their order",
        lambda: listed_as(STATEMENTS.replace("- test", "- test, slow, waits for `03.9`")),
        ("a statement is tried by `test`, with its marks in their order",),
    ),
    Case(
        "tests: a check by hand with no file for its result",
        lambda: listed_as(STATEMENTS.replace("- test", "- by hand: the owner has to listen.")),
        ("a statement is tried by `test`, with its marks in their order",),
    ),
    Case(
        "tests: a check by hand whose result is outside the unit's harness",
        lambda: listed_as(
            STATEMENTS.replace("- test", "- by hand: the owner listens. Result: `harness/F.1/s001.json`")
        ),
        ("a file under `harness/02.14/`",),
    ),
    Case(
        "tests: a heading that names another unit",
        lambda: listed_as(STATEMENTS.replace("`02.14`", "`02.15`")),
        ("the heading names `02.15`",),
    ),
    Case(
        "tests: a title that is not the entry's",
        lambda: tried(title="Replaying"),
        ("the heading's title is not that of the unit's entry",),
    ),
    Case(
        "tests: a statement with no test",
        lambda: listed_as(TWO + "   - test\n"),
        ("statement 2 has no test",),
    ),
    Case(
        "tests: a test with the number of no statement",
        lambda: tried({"02.14/tool/test_replay.py": TWO_TESTS}),
        ("`test_s002_scorers` has the number of no statement",),
    ),
    Case(
        "tests: a test that is not named by a number",
        lambda: tried(
            {"02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True), ("test_more", True))}
        ),
        ("`test_more` is not named by the number of a statement",),
    ),
    Case(
        "tests: a test with a number of two digits",
        lambda: tried({"02.14/tool/test_replay.py": tool_test(("test_s01_same_state", True))}),
        ("`test_s01_same_state` is not named by the number", "statement 1 has no test"),
    ),
    Case(
        "tests: a test that fails",
        lambda: tried({"02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False))}),
        ("statement 1: `test_s001_same_state` fails",),
    ),
    Case(
        "tests: a file of tests that cannot be loaded",
        lambda: tried({"02.14/tool/test_replay.py": "import nothing_of_the_kind\n" + tool_test(("test_s001_same_state", True))}),
        ("the tests under `tool/` could not be run",),
    ),
    Case(
        "tests: a file that has no place in a unit's folder",
        lambda: tried({"02.14/notes.txt": "A note.\n"}),
        ("a unit's folder holds `statements.md` and a folder for each way",),
    ),
    Case(
        "tests: a test changed after the unit was joined, and not committed",
        lambda: tried(later={"acceptance/02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True)) + "# Changed.\n"}),
        ("the folder is not what `acceptance/joined.tsv` holds",),
    ),
    Case(
        "tests: a test changed after the unit was joined, and committed",
        lambda: tried(
            later={"acceptance/02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True)) + "# Changed.\n"},
            later_committed=True,
        ),
        ("the folder is not what `acceptance/joined.tsv` holds",),
    ),
    Case(
        "tests: a file added to a joined unit's folder",
        lambda: tried(later={"acceptance/02.14/tool/test_more.py": tool_test(("test_s001_again", True))}),
        ("the folder is not what `acceptance/joined.tsv` holds",),
    ),
    Case(
        "tests: a unit that is neither joined nor named to the gate",
        lambda: tried(joined=None),
        ("the unit is not joined, and the gate was not given its tests' commit",),
    ),
    Case("tests: a unit in flight whose folder is as its commit has it", lambda: tried(joined=None, named=True)),
    Case(
        "tests: a unit in flight whose tests were changed after their commit",
        lambda: tried(
            joined=None,
            named=True,
            later={"acceptance/02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True)) + "# Changed.\n"},
            later_committed=True,
        ),
        ("the folder is not what the test writer's commit",),
    ),
    Case(
        "tests: a line of the record of joined units that is not one",
        lambda: tried(joined="02.14 a tree\n"),
        ("a line is a unit's name, a tab, and the git tree", "the unit is not joined"),
    ),
    Case(
        "tests: a joined unit with no folder",
        lambda: tried(later={"acceptance/joined.tsv": "07.1\t" + "0" * 40 + "\n"}),
        ("`07.1` is joined, and has no folder", "the unit is not joined"),
    ),
    Case(
        "tests: a test that waits for a unit not yet joined is owed, and is not run",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, waits for `03.9`\n",
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True), ("test_s002_scorers", False)),
            }
        ),
        ("owed: statement 2: its test waits for `03.9`, which is not joined",),
    ),
    Case(
        "tests: a test that waited is run once the unit it waited for is joined",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, waits for `03.9`\n",
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True), ("test_s002_scorers", False)),
                **OTHER_UNIT,
            }
        ),
        ("statement 2: `test_s002_scorers` fails",),
    ),
    Case(
        "tests: a statement that waits for something that is no unit",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, waits for `03.99`\n",
                "02.14/tool/test_replay.py": TWO_TESTS,
            }
        ),
        ("waits for `03.99`, which is no unit of the work list", "owed: statement 2"),
    ),
    Case(
        "tests: a check by hand with no result yet is owed",
        lambda: listed_as(TWO + "   - by hand: the owner has to listen. Result: `harness/02.14/s002.json`\n"),
        ("owed: statement 2: it is checked by hand, and its result",),
    ),
    Case(
        "tests: a check by hand whose result holds",
        lambda: listed_as(
            TWO + "   - by hand: the owner has to listen. Result: `harness/02.14/s002.json`\n",
            later={"harness/02.14/s002.json": result()},
        ),
    ),
    Case(
        "tests: a check by hand whose result fails",
        lambda: listed_as(
            TWO + "   - by hand: the owner has to listen. Result: `harness/02.14/s002.json`\n",
            later={"harness/02.14/s002.json": result("fails")},
        ),
        ("statement 2 of `02.14` fails, by its result",),
    ),
    Case(
        "tests: a result that is another statement's",
        lambda: listed_as(
            TWO + "   - by hand: the owner has to listen. Result: `harness/02.14/s002.json`\n",
            later={"harness/02.14/s002.json": result(statement=1)},
        ),
        ("the result is not that of statement 2 of `02.14`",),
    ),
    Case(
        "tests: a result with a verdict that is neither",
        lambda: listed_as(
            TWO + "   - by hand: the owner has to listen. Result: `harness/02.14/s002.json`\n",
            later={"harness/02.14/s002.json": result("passes")},
        ),
        ("a result's `verdict` is `holds` or `fails`",),
    ),
    Case(
        "tests: a result that names no commit",
        lambda: listed_as(
            TWO + "   - by hand: the owner has to listen. Result: `harness/02.14/s002.json`\n",
            later={"harness/02.14/s002.json": result(commit="today")},
        ),
        ("a result names the commit it was made on",),
    ),
    Case(
        "tests: a slow test is not run by the quick part, and is owed until it has a result",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, slow\n",
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True), ("test_s002_scorers", False)),
            }
        ),
        ("owed: statement 2: its test is slow, and its result",),
    ),
    Case(
        "tests: the slow part runs a slow test and leaves its result, which fails",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, slow\n",
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True), ("test_s002_scorers", False)),
            },
            slow=True,
            leaves="tools/gate/results/02.14/s002.json",
        ),
        ("statement 2 of `02.14` fails, by its result",),
    ),
    Case(
        "tests: what a folder's runner printed is kept, the traceback of a failing test among it",
        lambda: kept_of(False),
        ("AssertionError: False is not true",),
    ),
    Case("tests: what a folder's runner printed is kept where its tests pass too", lambda: kept_of(True)),
    Case(
        "tests: the messages of vitest's failing tests, which it does not print, are kept",
        lambda: [Failure("trial", "", 0, line) for line in units.vitest_messages(VITEST_FAILED).splitlines() if line],
        (
            "/tree/acceptance/02.14/web/replay.test.ts: s002 scorers",
            "AssertionError: expected 1 to be 2",
            "/tree/acceptance/02.14/web/more.test.ts",
            "Failed to load",
        ),
    ),
    Case("tests: what the gate keeps under `target/gate/` is no change to git", kept_unseen),
    Case(
        "tests: a failure of a folder's run names the file that keeps what its runner printed",
        lambda: tried({"02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False))}),
        ("statement 1: `test_s001_same_state` fails; what the runner printed is in `target/gate/02.14-tool.log`",),
    ),
    Case(
        "tests: a slow test that failed in this run names the file that keeps what its runner printed",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, slow\n",
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True), ("test_s002_scorers", False)),
            },
            slow=True,
        ),
        ("statement 2 of `02.14` fails, by its result; what the runner printed is in `target/gate/02.14-tool.log`",),
    ),
    Case(
        "tests: the slow part runs a slow test and leaves its result, which holds",
        lambda: tried(
            {"02.14/statements.md": TWO + "   - test, slow\n", "02.14/tool/test_replay.py": TWO_TESTS},
            slow=True,
            leaves="tools/gate/results/02.14/s002.json",
        ),
    ),
    Case(
        "tests: a slow test's stored result, made on the tree that stands, holds",
        lambda: tried(SLOW_TWO, later_committed=True, results={"02.14/s002.json": result()}),
    ),
    Case(
        "tests: a slow test's stored result, made on the tree that stands, fails",
        lambda: tried(SLOW_TWO, later_committed=True, results={"02.14/s002.json": result("fails")}),
        ("statement 2 of `02.14` fails, by its result",),
    ),
    Case(
        "tests: a slow test's stored result, made on a commit that the tree has moved on from, is owed",
        lambda: tried(
            SLOW_TWO,
            later={f"{units.RESULTS}/02.14/s002.json": result("fails"), "notes.txt": "A note.\n"},
            later_committed=True,
        ),
        ("owed: statement 2: its test is slow, and its result, `tools/gate/results/02.14/s002.json`, says nothing of this tree: it was made on",),
    ),
    Case(
        "tests: a slow test's stored result, made on the last commit of a tree with a change not committed, is owed",
        lambda: tried(SLOW_TWO, results={"02.14/s002.json": result()}),
        ("owed: statement 2: its test is slow, and its result, `tools/gate/results/02.14/s002.json`, says nothing of this tree: it was made on",),
    ),
    Case(
        "tests: a slow test's stored result, made on a commit that the repository does not know, is owed",
        lambda: tried(SLOW_TWO, later_committed=True, results={"02.14/s002.json": result(commit="1" * 40)}),
        ("owed: statement 2: its test is slow, and its result, `tools/gate/results/02.14/s002.json`, says nothing of this tree: it names 111111111111, which the repository does not know",),
    ),
    Case(
        "tests: the slow part on a tree with a change that is not committed",
        lambda: uncommitted_after({"README.md": "A tree, changed.\n", "notes.txt": "A note.\n"}),
        ("the tree holds a change that is not committed, as in `README.md`",),
    ),
    Case(
        "tests: the slow part on a tree with a file that git does not track",
        lambda: uncommitted_after({"notes.txt": "A note.\n"}),
        ("the tree holds a change that is not committed, as in `notes.txt`",),
    ),
    Case(
        "tests: the slow part on a tree whose results alone have changed",
        lambda: uncommitted_after({f"{units.RESULTS}/02.14/s002.json": "[]\n", f"{units.RESULTS}/02.14/s003.json": "[]\n"}),
    ),
    Case(
        "tests: before the unit has code, a test that passes and is not marked so",
        lambda: tried(joined=None, named=True, empty=True),
        ("`test_s001_same_state` passes before the unit has code",),
    ),
    Case(
        "tests: before the unit has code, a test that fails as it should",
        lambda: tried(
            {"02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False))},
            joined=None,
            named=True,
            empty=True,
        ),
    ),
    Case(
        "tests: before the unit has code, a test marked as passing that fails",
        lambda: tried(
            {
                "02.14/statements.md": STATEMENTS.replace("- test", "- test, passes on empty code: nothing is written"),
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False)),
            },
            joined=None,
            named=True,
            empty=True,
        ),
        ("`test_s001_same_state` is marked as passing on empty code, and fails there",),
    ),
    Case(
        "tests: a test marked as passing on empty code passes with the code too",
        lambda: listed_as(STATEMENTS.replace("- test", "- test, passes on empty code: nothing is written")),
    ),
    Case(
        "tests: opening words that are not in the build step",
        lambda: tried(step="14. **Replay.** A record replayed again gives the same state."),
        ("statement 1: its opening words are not in the unit's build step",),
    ),
    Case(
        "tests: opening words in the build step, across a line's end",
        lambda: tried(step=documents.flatten("14. **Replay.** A record\nreplayed twice gives the same state.")[0]),
    ),
    Case(
        "tests: opening words out of the build step's order",
        lambda: tried(
            {
                "02.14/statements.md": TWO.replace("A record replayed twice", "Every scorer runs").replace(
                    "Every scorer is run again", "A record replayed twice"
                ).replace("Every scorer runs", "Every scorer is run again")
                + "   - test\n",
                "02.14/tool/test_replay.py": TWO_TESTS,
            },
            step="14. **Replay.** A record replayed twice gives one state. Every scorer is run again.",
        ),
        ("statement 2: its opening words stand in the build step before",),
    ),
    # The acceptance tests: what a review of the checks proved, and what it found untried.
    Case(
        "tests: a slow statement one of whose folders could not be run leaves a result that fails",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, slow\n",
                "02.14/tool/test_replay.py": TWO_TESTS,
                "02.14/pipeline/test_more.py": "def test_s002_more():\n    assert True\n",
            },
            slow=True,
            run=only_tool,
            leaves="tools/gate/results/02.14/s002.json",
            lacks="tools/gate/results/02.14/s001.json",
        ),
        ("the tests under `pipeline/` could not be run: it is not installed", "statement 2 of `02.14` fails, by its result"),
    ),
    Case(
        "tests: a mark out of its order after the reason for passing on empty code",
        lambda: listed_as(STATEMENTS.replace("- test", "- test, passes on empty code: nothing, slow, waits for `03.9`")),
        ("the reason for passing on empty code holds `, slow` or `, waits for`",),
    ),
    Case(
        "tests: text after a statement, with an empty line before it",
        lambda: listed_as(STATEMENTS + "\nA note on the list.\n"),
        ("after the line that says how a statement is tried comes the next statement",),
    ),
    Case(
        "tests: a line that says how, going on over two lines",
        lambda: listed_as(
            TWO + "   - by hand: the owner has to listen, and nothing else can.\n     Result: `harness/02.14/s002.json`\n",
            later={"harness/02.14/s002.json": result()},
        ),
    ),
    Case(
        "tests: a line that goes on after an empty line",
        lambda: listed_as(TWO + "   - by hand: the owner has to listen.\n\n     Result: `harness/02.14/s002.json`\n"),
        ("a statement is tried by `test`, with its marks in their order", "after the line that says how"),
    ),
    Case(
        "tests: a joined unit under repair, named to the gate with the commit of its changed tests",
        lambda: tried(later={"acceptance/02.14/tool/test_replay.py": CHANGED}, later_committed=True, given={"02.14": "later"}),
    ),
    Case(
        "tests: before the unit has code a slow test is not tried, and that is owed",
        lambda: tried(
            {"02.14/statements.md": TWO + "   - test, slow\n", "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False), ("test_s002_scorers", True))},
            joined=None,
            named=True,
            empty=True,
        ),
        ("owed: statement 2: its test is slow, and was not tried before the unit has code",),
    ),
    Case(
        "tests: before the unit has code the slow part tries a slow test too",
        lambda: tried(
            {"02.14/statements.md": TWO + "   - test, slow\n", "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False), ("test_s002_scorers", True))},
            joined=None,
            named=True,
            empty=True,
            slow=True,
            lacks="tools/gate/results/02.14/s002.json",
        ),
        ("`test_s002_scorers` passes before the unit has code",),
    ),
    Case(
        "tests: a result whose numbers are not numbers",
        lambda: listed_as(TWO + BY_HAND_TWO, later={"harness/02.14/s002.json": result(numbers={"rate": "fast"})}),
        ("a result has its `numbers`, as an object of names and numbers",),
    ),
    Case(
        "tests: a result whose numbers are no object",
        lambda: listed_as(TWO + BY_HAND_TWO, later={"harness/02.14/s002.json": result(numbers=[1])}),
        ("a result has its `numbers`, as an object of names and numbers",),
    ),
    Case(
        "tests: a result whose statement is not a whole number",
        lambda: listed_as(TWO + BY_HAND_TWO, later={"harness/02.14/s002.json": result(statement=2.0)}),
        ("the result is not that of statement 2 of `02.14`",),
    ),
    Case(
        "tests: a result of another unit",
        lambda: listed_as(TWO + BY_HAND_TWO, later={"harness/02.14/s002.json": result(unit="03.9")}),
        ("the result is not that of statement 2 of `02.14`",),
    ),
    Case(
        "tests: a result whose note is no sentence",
        lambda: listed_as(TWO + BY_HAND_TWO, later={"harness/02.14/s002.json": result(note=5)}),
        ("a result's `note` is a sentence",),
    ),
    Case(
        "tests: a result whose commit is no text",
        lambda: listed_as(TWO + BY_HAND_TWO, later={"harness/02.14/s002.json": result(commit=7)}),
        ("a result names the commit it was made on",),
    ),
    Case(
        "tests: a result that is not JSON",
        lambda: listed_as(TWO + BY_HAND_TWO, later={"harness/02.14/s002.json": "holds\n"}),
        ("a result is a JSON file",),
    ),
    Case(
        "tests: a result that is JSON and no object",
        lambda: listed_as(TWO + BY_HAND_TWO, later={"harness/02.14/s002.json": "[]\n"}),
        ("a result is a JSON object",),
    ),
    Case(
        "tests: a result's path that climbs out of the unit's harness",
        lambda: listed_as(TWO + "   - by hand: the owner listens. Result: `harness/02.14/../s002.json`\n"),
        ("a file under `harness/02.14/`",),
    ),
    Case(
        "tests: a report of pytest that was cut off",
        lambda: read_by(units.read_junit, "<testsuite><testcase name='test_s001_a'>"),
        ("the report that pytest left could not be read",),
    ),
    Case(
        "tests: a report of pytest with a test that failed, one skipped and one passed",
        lambda: read_by(
            units.read_junit,
            "<testsuite><testcase name='test_s001_a'><failure/></testcase>"
            "<testcase name='test_s002_b'><skipped/></testcase><testcase name='test_s003_c'/></testsuite>",
        ),
        ("test_s001_a", "test_s002_b"),
    ),
    Case(
        "tests: a report of pytest with tests that skipped themselves for files, one in two cases beside one that passed",
        lambda: reported(
            skipped_case("test_s001_a[1]", "needs data: data/b.bin"),
            '<testcase name="test_s001_a[2]" />',
            skipped_case("test_s001_a[3]", "needs data: data/a/a_1-2.bin"),
        ),
        ("test_s001_a:0: trial: skipped for data/a/a_1-2.bin, data/b.bin",),
    ),
    Case(
        "tests: a report of pytest with a test of which a case failed and a case skipped for a file, in either order",
        lambda: reported(
            skipped_case("test_s001_a[1]", "needs data: data/b.bin"),
            '<testcase name="test_s001_a[2]"><failure /></testcase>',
            '<testcase name="test_s002_b[1]"><failure /></testcase>',
            skipped_case("test_s002_b[2]", "needs data: data/b.bin"),
        ),
        ("test_s001_a:0: trial: did not pass", "test_s002_b:0: trial: did not pass"),
    ),
    Case(
        "tests: a report of pytest with skips for no file under data/, and an expected failure",
        lambda: reported(
            skipped_case("test_s001_a", "needs data: data/b.bin, and more"),
            skipped_case("test_s002_b", "needs data: data/../b.bin"),
            skipped_case("test_s003_c", "needs data: /data/b.bin"),
            skipped_case("test_s004_d", "needs data: other/b.bin"),
            skipped_case("test_s005_e", "needs data: data/b.bin", "pytest.xfail"),
        ),
        (
            *(f"test_s00{n}:0: trial: skipped for no file, and otherwise" for n in ("1_a", "2_b", "3_c", "4_d")),
            "test_s005_e:0: trial: did not pass",
        ),
    ),
    Case(
        "tests: a test that skipped itself for a file that is not there fails",
        lambda: skipped_for("data/b.bin", "data/a.bin"),
        ("statement 1: `test_s001_same_state` skipped for a file that is not there, `data/a.bin`, `data/b.bin`: the gate may be told with `--no-data`",),
    ),
    Case(
        "tests: with `--no-data`, a test that skipped itself for a file that is not there is owed",
        lambda: skipped_for("data/b.bin", "data/a.bin", no_data=True),
        ("owed: statement 1: it needs what has not been fetched: `data/a.bin`, `data/b.bin`",),
    ),
    Case(
        "tests: with `--no-data`, a test that skipped itself for a file that is there fails",
        lambda: skipped_for("data/a.bin", "data/b.bin", no_data=True, later={"data/b.bin": "there\n"}),
        ("statement 1: `test_s001_same_state` skipped for a file that is there, `data/b.bin`",),
    ),
    Case(
        "tests: with `--no-data`, a test with a case that skipped for another reason fails",
        lambda: skipped_for("data/a.bin", other=True, no_data=True),
        ("statement 1: `test_s001_same_state` fails",),
    ),
    Case(
        "tests: before the unit has code, a test that skipped has not failed",
        lambda: skipped_for(other=True, empty=True),
        ("statement 1: `test_s001_same_state` did not run, so it has not failed on empty code: it skipped",),
    ),
    Case(
        "tests: before the unit has code, a test that skipped for a file that is not there has not failed",
        lambda: skipped_for("data/a.bin", empty=True),
        ("statement 1: `test_s001_same_state` did not run, so it has not failed on empty code: it skipped for a file that is not there",),
    ),
    Case(
        "tests: before the unit has code, with `--no-data`, such a test is owed",
        lambda: skipped_for("data/a.bin", empty=True, no_data=True),
        ("owed: statement 1: it needs what has not been fetched: `data/a.bin`",),
    ),
    Case(
        "tests: with `--no-data`, the slow part writes no result for a test that skipped for a file that is not there",
        lambda: skipped_for("data/a.bin", slow=True, no_data=True, lacks=f"{units.RESULTS}/02.14/s001.json"),
        ("owed: statement 1: it needs what has not been fetched: `data/a.bin`",),
    ),
    Case(
        "speech: a package's own test that skipped, for a file or for another reason, one line for its cases",
        lambda: own_skipped(
            own_case("test_a[1]", "needs data: data/a.bin"),
            own_case("test_a[2]", "needs data: data/a.bin"),
            own_case("test_b", "needs data: data/b.bin"),
            own_case("test_c", "no model"),
            own_case("test_d", "no model", "pytest.xfail"),
            there=("data/b.bin",),
        ),
        (
            "speech/tests/test_model.py:0: speech: the test `test_a` skipped for a file that is not there, `data/a.bin`",
            "the test `test_b` skipped for a file that is there, `data/b.bin`",
            "the test `test_c` skipped, and a package's own test may skip only",
        ),
    ),
    Case(
        "speech: with `--no-data`, a package's own skip for a file that is not there is passed over, and no other",
        lambda: own_skipped(
            own_case("test_a", "needs data: data/a.bin"),
            own_case("test_b", "needs data: data/b.bin"),
            there=("data/b.bin",),
            no_data=True,
        ),
        ("the test `test_b` skipped for a file that is there",),
    ),
    Case(
        "tests: a report of vitest that was cut off",
        lambda: read_by(units.read_vitest, '{"testResults": [{"assertionResults": [{"title": "s001 a"'),
        ("the report that vitest left could not be read",),
    ),
    Case(
        "tests: a report of vitest with a test that failed and one that passed",
        lambda: read_by(
            units.read_vitest,
            '{"testResults": [{"assertionResults": [{"title": "s001 a", "status": "failed"}, {"title": "s002 b", "status": "passed"}]}]}',
        ),
        ("s001 a",),
    ),
    Case(
        "tests: two tests of one name in a Rust package, of which one fails",
        lambda: read_by(
            lambda text: units.read_cargo(text, 101, "error"),
            "test first::s001_same ... FAILED\ntest second::s001_same ... ok\ntest s002_other ... ok\n",
        ),
        ("s001_same",),
    ),
    Case(
        "tests: tests of a Rust package marked `should_panic`, which panic, and one that does not",
        lambda: cargo_read(
            "test s001_plain ... ok\ntest checks::s002_panics - should panic ... ok\n"
            "test s003_quiet - should panic ... FAILED\n",
            101,
        ),
        ("s001_plain:0: trial: passed", "s002_panics:0: trial: passed", "s003_quiet:0: trial: failed"),
    ),
    Case(
        "tests: a runner that ended with a failing status names its folder and the status",
        lambda: status_read(101),
        ("the runner of `acceptance/02.14/rust/` ended with status 101: test result: FAILED.",),
    ),
    Case("tests: a runner that ended with status 0 has no error", lambda: status_read(0)),
    Case(
        "tests: a runner that failed though every test of a statement passed",
        lambda: tried(run=ended_with(101, passes=True)),
        ("the tests under `tool/` failed, and no test of a statement there says why: the runner of "
         "`acceptance/02.14/tool/` ended with status 101",),
    ),
    Case(
        "tests: a runner that failed with a test of a statement that failed",
        lambda: tried(run=ended_with(101, passes=False)),
        ("statement 1: `test_s001_same_state` fails",),
    ),
    Case("tests: a runner that passed, with status 0", lambda: tried(run=ended_with(0, passes=True))),
    Case(
        "tests: a Rust package whose tests did not compile",
        lambda: read_by(lambda text: units.read_cargo(text, 101, "error: could not compile"), ""),
        ("error: could not compile",),
    ),
    Case(
        "tests: a test that is a coroutine, whose body would never run",
        lambda: tried(
            {"02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True)).replace("    def ", "    async def ")}
        ),
        ("statement 1: `test_s001_same_state` fails",),
    ),
    Case(
        "tests: a test that is a generator, whose body would never run",
        lambda: tried(
            {"02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True)) + "        yield\n"}
        ),
        ("statement 1: `test_s001_same_state` fails",),
    ),
    Case(
        "tests: a link in a unit's folder",
        lambda: tried(links={"02.14/tool/test_linked.py": "../../../elsewhere.py"}),
        ("a unit's folder holds no link",),
    ),
    Case(
        "tests: a test that leaves a line unfinished on the standard output",
        lambda: tried(
            {
                "02.14/tool/test_replay.py": "import os\n"
                + tool_test(("test_s001_same_state", True)).replace("self.assertTrue(True)", 'self.assertTrue(os.write(1, b"unfinished"))')
            }
        ),
    ),
    Case(
        "tests: a statement's number too long to be one",
        lambda: listed_as(STATEMENTS.replace("1. **", "1" * 5000 + ". **")),
        (
            "a statement's line is its number, a full stop, and its opening words in bold",
            "nothing stands between the heading and the first statement",
            "the list has no statement",
        ),
    ),
    Case(
        "tests: two files that give a test one name, one of which skips it",
        lambda: tried(
            {
                "02.14/tool/test_again.py": "import unittest\n\n\nclass Again(unittest.TestCase):\n"
                "    @unittest.skip('later')\n    def test_s001_same_state(self):\n        pass\n"
            }
        ),
        ("statement 1: `test_s001_same_state` fails",),
    ),
    Case(
        "tests: a statement with two tests, one of which fails",
        lambda: tried({"02.14/tool/test_replay.py": tool_test(("test_s001_same_state", True), ("test_s001_again", False))}),
        ("statement 1: `test_s001_again` fails",),
    ),
    Case(
        "tests: a test that was found and that the runner did not run",
        lambda: tried(run=none_run),
        ("statement 1: `test_s001_same_state` was not run",),
    ),
    Case(
        "tests: a file of a test that waits cannot be loaded, and its folder fails",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, waits for `03.9`\n",
                "02.14/tool/test_later.py": "import what_03_9_builds\n" + tool_test(("test_s002_scorers", True)),
            }
        ),
        ("owed: statement 2: its test waits for `03.9`", "the tests under `tool/` failed, and no test of a statement there says why: ModuleNotFoundError"),
    ),
    Case(
        "tool tests: two files of a folder are run at once, as the bound lets them",
        lambda: driven({"test_a.py": meets("test_s001_a", "a", "b", 20.0), "test_b.py": meets("test_s002_b", "b", "a", 20.0)}, "2"),
        ("--- file: test_a.py ---", "--- file: test_b.py ---"),
    ),
    Case(
        "tool tests: with the bound at one, no two files are run at once",
        lambda: driven({"test_a.py": meets("test_s001_a", "a", "b", 0.5), "test_b.py": meets("test_s002_b", "b", "a", 0.5)}, "1"),
        ("test_s001_a:0: trial: did not pass", "test_s002_b:0: trial: did not pass", "--- file: test_a.py ---", "--- file: test_b.py ---"),
    ),
    Case(
        "tool tests: a bound that is no whole number written in digits alone",
        lambda: driven({"test_a.py": tool_test(("test_s001_a", True))}, "+2"),
        ("the environment variable `GATE_TOOL_JOBS` is `+2`",),
    ),
    Case(
        "tool tests: a bound of nought",
        lambda: driven({"test_a.py": tool_test(("test_s001_a", True))}, "0"),
        ("the environment variable `GATE_TOOL_JOBS` is `0`",),
    ),
    Case(
        "tool tests: a file whose process is killed after it left a line unfinished, beside one whose test fails",
        lambda: driven({"test_a.py": killed("test_s001_a"), "test_b.py": tool_test(("test_s002_b", False))}, "2"),
        (
            "test_s002_b:0: trial: did not pass",
            "the process of `test_a.py` ended without saying what became of its tests, by the signal SIGKILL",
            "--- file: test_a.py ---",
            "--- file: test_b.py ---",
        ),
    ),
    Case(
        "tests: a file of a `tool/` folder whose process is killed, beside a file whose test fails",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test\n",
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False)),
                "02.14/tool/test_scorers.py": killed("test_s002_scorers"),
            }
        ),
        (
            "statement 1: `test_s001_same_state` fails",
            "statement 2: `test_s002_scorers` was not run",
            "the tests under `tool/` failed: the process of `test_scorers.py` ended without saying what became of its tests",
        ),
    ),
    Case(
        "tests: a folder of one file whose process is killed",
        lambda: tried({"02.14/tool/test_replay.py": killed("test_s001_same_state")}),
        ("the tests under `tool/` could not be run: the process of `test_replay.py` ended without saying",),
    ),
    Case(
        "tests: the step that a unit's opening words are looked for in",
        lambda: tried(step=stepped("## 8. Build steps\n\n14. **Replay.** A record\n   replayed twice gives one state.\n15. **Next.** More.\n")),
    ),
    Case(
        "tests: opening words that stand in the next step, and not in the unit's own",
        lambda: tried(step=stepped("## 8. Build steps\n\n14. **Replay.** A record is kept.\n15. **Next.** A record replayed twice.\n")),
        ("statement 1: its opening words are not in the unit's build step",),
    ),
    Case(
        "tests: opening words that stand after section 8 has ended",
        lambda: tried(step=stepped("## 8. Build steps\n\n14. **Replay.** A record is kept.\n\n## 9. More\n\nA record replayed twice.\n")),
        ("statement 1: its opening words are not in the unit's build step",),
    ),
    Case(
        "tests: opening words written with two spaces where the step has one",
        lambda: tried(
            {"02.14/statements.md": STATEMENTS.replace("A record replayed", "A record  replayed")},
            step="14. **Replay.** A record replayed twice gives one state.",
        ),
    ),
    Case(
        "tests: a list with no heading",
        lambda: listed_as(STATEMENTS.split("\n\n", 1)[1]),
        ("the list opens with a heading",),
    ),
    Case("tests: a list with nothing in it", lambda: listed_as("\n"), ("the list is empty",)),
    Case(
        "tests: a list with a heading and no statement",
        lambda: listed_as("# `02.14` Replay\n"),
        ("the list has no statement",),
    ),
    Case(
        "tests: a statement whose opening words are not in bold",
        lambda: listed_as(STATEMENTS + "2. Every scorer is run again.\n   - test\n"),
        ("a statement's line is its number, a full stop, and its opening words in bold", "exactly one line that says how"),
    ),
    Case(
        "tests: text between the heading and the first statement",
        lambda: listed_as(STATEMENTS.replace("\n\n1. ", "\n\nThese are the statements.\n\n1. ")),
        ("nothing stands between the heading and the first statement",),
    ),
    Case(
        "tests: a statement with two lines that say how it is tried",
        lambda: listed_as(STATEMENTS + "   - test, slow\n"),
        ("exactly one line that says how it is tried",),
    ),
    Case(
        "tests: a statement that waits for its own unit",
        lambda: listed_as(STATEMENTS.replace("- test", "- test, waits for `02.14`")),
        ("a unit does not wait for itself",),
    ),
    Case(
        "tests: a folder in a unit's folder that is no way of running tests",
        lambda: tried({"02.14/notes/test_note.py": tool_test(("test_s001_note", True))}),
        ("a unit's folder holds `statements.md` and a folder for each way",),
    ),
    Case(
        "tests: a file named as a folder of tests is",
        lambda: tried({"02.14/web": "No folder.\n"}),
        ("a unit's folder holds `statements.md` and a folder for each way",),
    ),
    Case(
        "tests: what a build leaves in a Rust package's folder holds no tests",
        lambda: tried({"02.14/rust/target/debug/built.rs": "#[test]\nfn left_behind() {}\n"}),
    ),
    Case(
        "tests: a test with the number of a statement that is checked by hand",
        lambda: tried(
            {"02.14/statements.md": TWO + BY_HAND_TWO, "02.14/tool/test_replay.py": TWO_TESTS},
            later={"harness/02.14/s002.json": result()},
        ),
        ("`test_s002_scorers` has the number of no statement that a test tries",),
    ),
    Case(
        "tests: a line of the record whose tree is not one",
        lambda: tried(joined="02.14\tabc\n"),
        ("a line is a unit's name, a tab, and the git tree", "the unit is not joined"),
    ),
    Case(
        "tests: a line of the record with no unit",
        lambda: tried(later={"acceptance/joined.tsv.more": ""}, joined="\t" + "0" * 40 + "\n"),
        ("a line is a unit's name, a tab, and the git tree", "the unit is not joined"),
    ),
    Case(
        "tests: a line of the record with a third cell",
        lambda: tried(joined="02.14\t" + "0" * 40 + "\tjoined\n"),
        ("a line is a unit's name, a tab, and the git tree", "the unit is not joined"),
    ),
    Case(
        "tests: a unit with two lines in the record",
        lambda: tried(joined="02.14\t" + "0" * 40 + "\n02.14\t" + "1" * 40 + "\n"),
        ("`02.14` has a line already", "the folder is not what `acceptance/joined.tsv` holds"),
    ),
    Case(
        "tests: a commit given to the gate that is none",
        lambda: tried(joined=None, given={"02.14": "f" * 40}),
        ("is no commit of this repository",),
    ),
    Case(
        "tests: the gate is given a unit that has no folder",
        lambda: tried(given={"07.1": "later"}),
        ("the gate was given `07.1`, which has no folder",),
    ),
    Case(
        "tests: a run of one unit runs, of another unit, the tests that wait for it, and owes that unit a line for the rest",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, waits for `03.9`\n",
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False), ("test_s002_scorers", False)),
                **OTHER_UNIT,
            },
            alone="03.9",
        ),
        ("statement 2: `test_s002_scorers` fails", "owed: the tests of `02.14` were not run: this run is of `03.9` alone"),
    ),
    Case(
        "tests: a run of one unit not yet joined counts it as joined to choose the tests that wait for it, and for nothing else",
        lambda: tried(
            {
                "02.14/statements.md": TWO + "   - test, waits for `03.9`\n",
                "02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False), ("test_s002_scorers", False)),
                **OTHER_UNIT,
            },
            joined=None,
            given={"03.9": "later"},
            alone="03.9",
        ),
        (
            "statement 2: `test_s002_scorers` fails",
            "owed: statement 2: its test waits for `03.9`, which is not joined",
            "owed: the tests of `02.14` were not run",
            "the unit is not joined, and the gate was not given its tests' commit",
        ),
    ),
    Case(
        "tests: a run of one unit before it has code runs none of the tests that wait for it",
        lambda: tried(
            {
                "03.9/statements.md": "# `03.9` Scoring\n\n1. **A stroke is scored** once.\n   - test, waits for `02.14`\n",
                "03.9/tool/test_scoring.py": tool_test(("test_s001_scored", False)),
            },
            empty=True,
            alone="02.14",
        ),
        (
            "statement 1: `test_s001_same_state` passes before the unit has code",
            "owed: the tests of `03.9` were not run: this run is of `02.14` alone",
        ),
    ),
    Case(
        "tests: a run of one unit that has no folder",
        lambda: tried(alone="07.1"),
        ("the gate was given `07.1`, which has no folder", "owed: the tests of `02.14` were not run: this run is of `07.1` alone"),
    ),
    Case(
        "tests: a unit's folder with no list of statements",
        lambda: tried({"03.9/tool/test_scoring.py": tool_test(("test_s001_scored", True))}),
        ("the unit's list of statements is missing",),
    ),
    Case(
        "tests: a folder under `acceptance/` that is no unit's",
        lambda: tried(
            {
                "99.9/statements.md": "# `99.9` Nothing\n\n1. **Nothing** is tried.\n   - test\n",
                "99.9/tool/test_nothing.py": tool_test(("test_s001_nothing", True)),
            }
        ),
        ("`99.9` is no unit of the work list",),
    ),
    # The tools of each language: what each one prints, read into failures.
    Case(
        "rust: a file that the formatter would change",
        lambda: ran("fmt", out="Diff in {root}/crates/lesson/src/lib.rs:3:\n-pub   fn x() {}\n+pub fn x() {}\n"),
        ("crates/lesson/src/lib.rs:3: rust: rustfmt would change this file",),
    ),
    Case(
        "rust: a warning of clippy, given twice for two targets, is one failure",
        lambda: ran(
            "clippy",
            out=clippy_said("crates/lesson/src/lib.rs", 2, "writing `&Vec` instead of `&[_]`", "clippy::ptr_arg")
            + "\n"
            + clippy_said("crates/lesson/src/lib.rs", 2, "writing `&Vec` instead of `&[_]`", "clippy::ptr_arg")
            + '\n{"reason":"build-finished","success":false}\n',
        ),
        ("crates/lesson/src/lib.rs:2: rust: writing `&Vec` instead of `&[_]` (clippy::ptr_arg)",),
    ),
    Case(
        "rust: a failing test, at the line where it panicked",
        lambda: ran(
            "test",
            out="test fault::fails ... FAILED\n\n---- fault::fails stdout ----\n\n"
            "thread 'fault::fails' (4242) panicked at crates/lesson/src/lib.rs:5:9:\n"
            "assertion `left == right` failed\n  left: 2\n right: 3\n",
            status=101,
        ),
        ("crates/lesson/src/lib.rs:5: rust: the test `fault::fails` fails",),
    ),
    Case(
        "pipeline: files that git tracks and that neither mypy nor pytest reads",
        lambda: toolchain.unread_python(
            "pipeline",
            PYPROJECT,
            [*READ_PYTHON, "pipeline/extra/typed.py", "pipeline/src/pipeline/test_inside.py", "pipeline/extra/check_test.py"],
            REPORTED,
        ),
        (
            "pipeline/extra/typed.py:0: pipeline: mypy does not read this file",
            "pipeline/src/pipeline/test_inside.py:0: pipeline: it is named as a file of tests, and pytest does not collect it",
            "pipeline/extra/check_test.py:0: pipeline: mypy does not read this file",
            "pipeline/extra/check_test.py:0: pipeline: it is named as a file of tests, and pytest does not collect it",
        ),
    ),
    Case(
        "pipeline: every file that git tracks read by mypy and pytest",
        lambda: toolchain.unread_python("pipeline", PYPROJECT, READ_PYTHON, REPORTED),
    ),
    Case(
        "pipeline: settings that name no folders for mypy and pytest",
        lambda: toolchain.unread_python("pipeline", '[project]\nname = "pipeline"\n', READ_PYTHON, REPORTED),
        ("`files` of `[tool.mypy]` names no folder", "`testpaths` of `[tool.pytest.ini_options]` names no folder"),
    ),
    Case(
        "pipeline: `exclude` in the settings of mypy, which takes files away from it",
        lambda: toolchain.unread_python(
            "pipeline", PYPROJECT.replace("[tool.mypy]\n", '[tool.mypy]\nexclude = ["hidden"]\n'), READ_PYTHON, REPORTED
        ),
        ("pipeline/pyproject.toml:0: pipeline: `exclude` of `[tool.mypy]` takes files away from mypy",),
    ),
    Case(
        "pipeline: files of tests under `testpaths` of which pytest's report names no test",
        lambda: toolchain.unread_python(
            "pipeline",
            PYPROJECT,
            [
                *READ_PYTHON,
                "pipeline/tests/build/test_never.py",
                "pipeline/tests/test_empty.py",
                "pipeline/tests/sub/test_class.py",
                "pipeline/tests/sub/test_broken.py",
            ],
            pytest_reported(
                ("tests.test_cli", "test_help"),
                ("tests.sub.test_class.Short", "test_given[1.5]"),
                ("", "tests.sub.test_broken"),
            ),
        ),
        (
            "pipeline/tests/build/test_never.py:0: pipeline: it is named as a file of tests, and the report that pytest "
            "left names no test of it",
            "pipeline/tests/test_empty.py:0: pipeline: it is named as a file of tests, and the report that pytest left "
            "names no test of it",
        ),
    ),
    Case(
        "pipeline: the tests of a module in a folder are not taken for those of the module of its name",
        lambda: toolchain.unread_python(
            "pipeline",
            PYPROJECT,
            ["pipeline/tests/test_cli.py", "pipeline/tests/test_cli/test_more.py"],
            pytest_reported(("tests.test_cli.test_more", "test_help")),
        ),
        ("pipeline/tests/test_cli.py:0: pipeline: it is named as a file of tests, and the report that pytest left",),
    ),
    Case(
        "pipeline: no report of pytest to read",
        lambda: toolchain.unread_python("pipeline", PYPROJECT, READ_PYTHON, None),
        ("pipeline/.pytest_cache/gate.xml:0: pipeline: pytest left no report that the gate can read",),
    ),
    Case(
        "pipeline: no report of pytest, and no file of tests to look for",
        lambda: toolchain.unread_python("pipeline", PYPROJECT, ["pipeline/src/pipeline/cli.py"], None),
    ),
    Case(
        "python: files that mypy, pytest or ruff can read in place of a package's `pyproject.toml`",
        lambda: toolchain.settings_elsewhere(
            [
                *READ_PYTHON,
                "speech/pyproject.toml",
                "pipeline/mypy.ini",
                "speech/setup.cfg",
                "pipeline/tests/ruff.toml",
                "speech/Tox.INI",
                "pytest.toml",
                "tools/pyproject.toml",
                "acceptance/02.14/pipeline/.pytest.ini",
            ]
        ),
        (
            "pipeline/mypy.ini:0: pipeline: mypy can read a file of this name in place of the settings in "
            "`pipeline/pyproject.toml`: the settings of mypy, of pytest and of ruff have one home in each package",
            "speech/setup.cfg:0: speech: mypy and pytest can read a file of this name in place of the settings in "
            "`speech/pyproject.toml`",
            "pipeline/tests/ruff.toml:0: pipeline: ruff can read a file of this name",
            "speech/Tox.INI:0: speech: pytest can read a file of this name in place of the settings in "
            "`speech/pyproject.toml`, as `tox.ini`, on a disk that does not tell capitals from small letters",
            "pytest.toml:0: python: pytest can read a file of this name in place of the settings in "
            "`pipeline/pyproject.toml` or `speech/pyproject.toml`",
            "tools/pyproject.toml:0: python: mypy, pytest and ruff can read a file of this name",
            "acceptance/02.14/pipeline/.pytest.ini:0: python: pytest can read a file of this name",
        ),
    ),
    Case(
        "python: the settings in each package's `pyproject.toml` alone, beside files of other names",
        lambda: toolchain.settings_elsewhere(
            [
                *READ_PYTHON,
                "speech/pyproject.toml",
                "pipeline/setup.py",
                "pipeline/tests/conftest.py",
                "pipeline/mypy.ini.orig",
                "docs/ruff.toml.md",
                "speech/pytest/notes.txt",
            ]
        ),
    ),
    Case(
        "python: a file of settings that git would track counts, and one that it ignores does not",
        lambda: sources_holding(
            {
                "pipeline/pyproject.toml": "[tool.mypy]\n",
                "speech/.ruff.toml": "line-length = 200\n",
                "speech/.venv/lib/setup.cfg": "[mypy]\n",
                ".gitignore": "/speech/.venv/\n",
            },
            toolchain.check_settings,
        ),
        ("speech/.ruff.toml:0: speech: ruff can read a file of this name",),
    ),
    Case(
        "web: files that git tracks and that svelte-check does not read",
        lambda: toolchain.unread_by_svelte_check(
            TSCONFIG, [*READ_WEB, "app/extra/typed.ts", "app/extra/view.svelte", "app/src/service-worker/index.ts", "app/notes.md"]
        ),
        (
            "app/extra/typed.ts:0: web: svelte-check does not read this file",
            "app/extra/view.svelte:0: web: svelte-check does not read this file",
            "app/src/service-worker/index.ts:0: web: svelte-check does not read this file, and no tool type-checks it: "
            "`include` of app/tsconfig.json names `src`, `*`, and `exclude` names `src/service-worker`",
        ),
    ),
    Case("web: every file that git tracks read by svelte-check", lambda: toolchain.unread_by_svelte_check(TSCONFIG, READ_WEB)),
    Case(
        "web: files of tests that vitest did not run",
        lambda: vitest_ran("app/extra/never.test.ts", "app/direct.test.ts"),
        (
            "app/extra/never.test.ts:0: web: it is named as a file of tests, and vitest did not run it",
            "app/direct.test.ts:0: web: it is named as a file of tests, and vitest did not run it",
        ),
    ),
    Case("web: every file of tests run by vitest", lambda: vitest_ran()),
    Case(
        "web: no report of vitest to read",
        lambda: toolchain.unread_by_vitest(Path("."), None, READ_WEB),
        ("vitest left no report that the gate can read",),
    ),
    Case(
        "rust: a test marked `should_panic` that does not panic",
        lambda: ran(
            "test",
            out="test fault::panics - should panic ... FAILED\n\n---- fault::panics stdout ----\n"
            "note: test did not panic as expected at crates/lesson/src/lib.rs:7:8\n",
            status=101,
        ),
        ("Cargo.toml:0: rust: the test `fault::panics` fails",),
    ),
    Case(
        "rust: a test that does not compile",
        lambda: ran(
            "test",
            err="error[E0425]: cannot find value `y` in this scope\n  --> crates/lesson/src/lib.rs:4:5\n",
            status=101,
        ),
        ("crates/lesson/src/lib.rs:4: rust: cannot find value `y` in this scope",),
    ),
    Case(
        "rust: bindings that differ from what the Rust code generates",
        lambda: ran("bindings", err="bindings: {root}/app/src/lib/bindings.ts differs from what the Rust code generates\n"),
        ("app/src/lib/bindings.ts:0: rust: ",),
    ),
    Case(
        "web: a file that prettier would change",
        lambda: ran(
            "prettier",
            err="[warn] src/lib/ugly.ts\n[warn] Code style issues found in the above file. Run Prettier with --write to fix.\n",
        ),
        ("app/src/lib/ugly.ts:0: web: prettier would change this file",),
    ),
    Case(
        "web: an error of eslint",
        lambda: ran(
            "eslint",
            out=json.dumps(
                [
                    {"filePath": "{root}/app/src/lib/fine.ts", "messages": []},
                    {
                        "filePath": "{root}/app/src/lib/lint.ts",
                        "messages": [{"line": 1, "ruleId": "no-debugger", "message": "Unexpected 'debugger' statement."}],
                    },
                ]
            ),
        ),
        ("app/src/lib/lint.ts:1: web: Unexpected 'debugger' statement. (no-debugger)",),
    ),
    Case(
        "web: a type error that svelte-check finds",
        lambda: ran(
            "svelte-check",
            out='1797043218735 START "{root}/app"\n'
            '1797043218736 ERROR "src/lib/typed.ts" 1:14 "Type \\"string\\" is not assignable to type \\"number\\"."\n'
            "1797043218737 COMPLETED 222 FILES 1 ERRORS 0 WARNINGS 1 FILES_WITH_PROBLEMS\n",
        ),
        ('app/src/lib/typed.ts:1: web: Type "string" is not assignable to type "number".',),
    ),
    Case(
        "web: a failing test of vitest, at the line of its stack",
        lambda: ran(
            "vitest",
            report=json.dumps(
                {
                    "testResults": [
                        {
                            "name": "{root}/app/src/lib/broken.test.ts",
                            "status": "failed",
                            "assertionResults": [
                                {
                                    "title": "fails",
                                    "status": "failed",
                                    "failureMessages": [
                                        "AssertionError: expected 2 to be 3\n    at {root}/app/src/lib/broken.test.ts:4:17"
                                    ],
                                },
                                {"title": "passes", "status": "passed", "failureMessages": []},
                            ],
                        }
                    ]
                }
            ),
        ),
        ("app/src/lib/broken.test.ts:4: web: the test `fails` fails: AssertionError: expected 2 to be 3",),
    ),
    Case(
        "web: a file of vitest's tests that cannot be run",
        lambda: ran(
            "vitest",
            report=json.dumps(
                {
                    "testResults": [
                        {
                            "name": "{root}/app/src/lib/broken.test.ts",
                            "status": "failed",
                            "message": "Transform failed",
                            "assertionResults": [],
                        }
                    ]
                }
            ),
        ),
        ("app/src/lib/broken.test.ts:0: web: Transform failed",),
    ),
    Case(
        "pipeline: a file that ruff would format",
        lambda: ran("ruff format", out="unformatted: File would be reformatted\n --> src/pipeline/ugly.py:1:1\n"),
        ("pipeline/src/pipeline/ugly.py:1: pipeline: ruff would format this file",),
    ),
    Case(
        "pipeline: an error of ruff's linter",
        lambda: ran("ruff check", out="src/pipeline/lint.py:1:8: F401 [*] `os` imported but unused\nFound 1 error.\n"),
        ("pipeline/src/pipeline/lint.py:1: pipeline: F401 [*] `os` imported but unused",),
    ),
    Case(
        "pipeline: a type error that mypy finds",
        lambda: ran(
            "mypy",
            out='src/pipeline/typed.py:1: error: Incompatible types in assignment (expression has type "str", '
            'variable has type "int")  [assignment]\nFound 1 error in 1 file (checked 4 source files)\n',
        ),
        ("pipeline/src/pipeline/typed.py:1: pipeline: Incompatible types in assignment",),
    ),
    Case(
        "pipeline: a failing test of pytest",
        lambda: ran(
            "pytest",
            out="{root}/pipeline/tests/test_fault.py:2: assert (1 + 1) == 3\n"
            "FAILED tests/test_fault.py::test_fault - assert (1 + 1) == 3\n1 failed in 0.01s\n",
        ),
        ("pipeline/tests/test_fault.py:2: pipeline: assert (1 + 1) == 3",),
    ),
    Case(
        "the tools: a command that passed fails nothing, whatever it printed",
        lambda: ran("mypy", out="src/pipeline/typed.py:1: error: not this time\n", status=0),
    ),
    Case(
        "the tools: a command that failed and named no file fails on its manifest",
        lambda: ran("mypy", err="mypy: can't read file 'src': No such file or directory\n", status=2),
        ("pipeline/pyproject.toml:0: pipeline: `uv run --offline --no-sync mypy` failed: status 2",),
    ),
    Case(
        "rust: a package of the workspace that is neither the program's nor an acceptance package",
        lambda: toolchain.check_named(["chineasier", "graph", "acceptance-F-6", "stray"]),
        ("the package `stray`",),
    ),
    Case(
        "rust: a Rust file that no target compiles",
        lambda: toolchain.check_compiled(
            ["crates/lesson/src/lib.rs", "crates/lesson/src/a b.rs", "crates/lesson/src/ugly.rs"],
            {
                path.removeprefix("/top/")
                for path in toolchain.sources_in(
                    "/top/x.rmeta: /top/crates/lesson/src/lib.rs /top/crates/lesson/src/a\\ b.rs\n\n"
                    "/top/crates/lesson/src/lib.rs:\n"
                )
            },
        ),
        ("crates/lesson/src/ugly.rs:0: rust: no target of the workspace compiles this file",),
    ),
    Case(
        "rust: every Rust file compiled",
        lambda: toolchain.check_compiled(
            ["crates/lesson/src/lib.rs", "crates/lesson/src/a b.rs"],
            {"crates/lesson/src/lib.rs", "crates/lesson/src/a b.rs"},
        ),
    ),
    Case(
        "rust: the dependency file of a library that clippy built",
        lambda: dependencies_read(
            {
                "liblesson-0dacce9a722adf2e.rmeta": "",
                "lesson-0dacce9a722adf2e.d": dependency_file(
                    Path("{deps}"), "crates/lesson/src/lib.rs", "crates/lesson/src/a\\ b.rs"
                ),
            },
            "liblesson-0dacce9a722adf2e.rmeta",
        ),
        ("crates/lesson/src/a b.rs:0: trial: read", "crates/lesson/src/lib.rs:0: trial: read"),
    ),
    Case(
        "rust: the dependency file of a build script",
        lambda: dependencies_read(
            {
                "build-script-build": "",
                "build_script_build-2e7a1b63a4c5b92d.d": (
                    "{deps}/build_script_build-2e7a1b63a4c5b92d.d: src-tauri/build.rs\n\nsrc-tauri/build.rs:\n"
                ),
            },
            "build-script-build",
        ),
        ("src-tauri/build.rs:0: trial: read",),
    ),
    Case(
        "rust: something that clippy built with no dependency file beside it",
        lambda: dependencies_read({"libgraph-5e6f7a8b9c0d1e2f.rmeta": ""}, "libgraph-5e6f7a8b9c0d1e2f.rmeta"),
        ("no dependency file",),
    ),
    Case(
        "rust: a Rust file that the artifacts of clippy show no target compiles",
        lambda: built_by_clippy(
            {
                "crates/lesson/src/lib.rs": "pub mod util;\n",
                "crates/lesson/src/util.rs": "",
                "crates/lesson/src/ugly.rs": "",
            },
            ["crates/lesson/src/lib.rs", "crates/lesson/src/util.rs"],
        ),
        ("crates/lesson/src/ugly.rs:0: rust: no target of the workspace compiles this file",),
    ),
    Case(
        "rust: every Rust file compiled, as the artifacts of clippy show",
        lambda: built_by_clippy(
            {"crates/lesson/src/lib.rs": "pub mod util;\n", "crates/lesson/src/util.rs": ""},
            ["crates/lesson/src/lib.rs", "crates/lesson/src/util.rs"],
        ),
    ),
    Case(
        "rust: no dependency file beside what clippy built for the workspace",
        lambda: built_by_clippy({"crates/lesson/src/lib.rs": ""}, None),
        ("Cargo.toml:0: rust: no dependency file was found beside what clippy built",),
    ),
    Case("the tools: nothing installed", ready_in_nothing, ("`python3 tools/setup` installs them",)),
    # The licences.
    Case(
        "licences: expressions allowed",
        lambda: judged(
            "MIT",
            "MIT OR GPL-3.0-only",
            "GPL-3.0-only OR MIT",
            "MIT AND ISC",
            "Apache-2.0 WITH LLVM-exception",
            "(MIT OR GPL-3.0-only) AND ISC",
            "GPL-3.0-only OR MIT AND ISC",
            "MIT/GPL-3.0-only",
            "((MIT))",
        ),
    ),
    Case(
        "licences: expressions refused",
        lambda: judged(
            "MIT-0",
            "GPL-3.0-only",
            "MIT AND GPL-3.0-only",
            "MIT WITH LLVM-exception",
            "GPL-3.0-only AND (MIT OR ISC)",
            "MIT OR GPL-3.0-only AND LGPL-2.1-only AND ISC AND LGPL-3.0-only AND",
            "(MIT",
            "",
        ),
        (
            "refused `MIT-0`",
            "refused `GPL-3.0-only`",
            "refused `MIT AND GPL-3.0-only`",
            "refused `MIT WITH LLVM-exception`",
            "refused `GPL-3.0-only AND (MIT OR ISC)`",
            "refused `MIT OR GPL-3.0-only AND LGPL-2.1-only AND ISC AND LGPL-3.0-only AND`",
            "refused `(MIT`",
            "refused ``",
        ),
    ),
    Case(
        "licences: a licence not allowed, and one not stated",
        excepting,
        (
            "copyleft 2.0.0, required in cargo, carries GPL-3.0-only",
            "silent 0.1.0, required in app, states no licence",
        ),
    ),
    Case(
        "licences: exceptions that name the packages let them pass",
        lambda: excepting(
            licences.Excepted("cargo", "copyleft", "GPL-3.0-only", "read by a person"),
            licences.Excepted("app", "silent", "MIT", "the licence is in its readme"),
        ),
    ),
    Case(
        "licences: an exception of another place, and one that gives no reason",
        lambda: excepting(
            licences.Excepted("app", "copyleft", "GPL-3.0-only", "read by a person"),
            licences.Excepted("app", "silent", "MIT", " "),
        ),
        (
            "copyleft 2.0.0, required in cargo",
            "silent 0.1.0, required in app",
            "the exception for copyleft in app is needed by no dependency",
            "the exception for silent in app gives no reason",
        ),
    ),
    Case(
        "licences: an exception that records another licence than the package states",
        lambda: excepting(
            licences.Excepted("cargo", "copyleft", "AGPL-3.0-only", "read by a person"),
            licences.Excepted("app", "silent", "MIT", "the licence is in its readme"),
        ),
        (
            "copyleft 2.0.0, required in cargo, carries GPL-3.0-only, which tools/gate/licences.toml does not allow; "
            "the exception for it records AGPL-3.0-only",
        ),
    ),
    Case(
        "licences: an exception that records the licence as the package writes it, but for case and spaces",
        lambda: excepting(
            licences.Excepted("cargo", "copyleft", "gpl-3.0-only ", "read by a person"),
            licences.Excepted("app", "silent", "MIT", "the licence is in its readme"),
        ),
    ),
    Case(
        "licences: an exception for a package whose licence is allowed",
        lambda: excepting(licences.Excepted("cargo", "fine", "MIT", "not needed")),
        (
            "copyleft 2.0.0, required in cargo",
            "silent 0.1.0, required in app",
            "the exception for fine in cargo is needed by no dependency",
        ),
    ),
    Case(
        "licences: an exception for a package that states no licence, in a version that states one",
        lambda: licences.check_packages(
            [licences.Package("app", "silent", "0.1.0", None), licences.Package("app", "silent", "0.2.0", "GPL-3.0-only")],
            TRIAL_LICENCES,
            [licences.Excepted("app", "silent", "CC-BY-4.0", "the licence is in its readme")],
        ),
        (
            "silent 0.2.0, required in app, carries GPL-3.0-only, which tools/gate/licences.toml does not allow; "
            "the exception for it records CC-BY-4.0",
        ),
    ),
    Case(
        "licences: the list with an exception that lacks its reason",
        lambda: licence_list(
            'allowed = ["MIT"]\n\n[[exception]]\nwhere = "cargo"\nname = "copyleft"\nlicence = "GPL-3.0-only"\n'
        ),
        ("an exception gives its place",),
    ),
    Case(
        "licences: a list with no fault",
        lambda: licence_list(
            'allowed = ["MIT"]\n\n[[exception]]\nwhere = "cargo"\nname = "copyleft"\n'
            'licence = "GPL-3.0-only"\nreason = "read by a person"\n'
        ),
    ),
    Case(
        "licences: Python's metadata, read by expression, by field and by one classifier",
        lambda: installed_python(
            "Name: one\nVersion: 1.0\nLicense-Expression: MIT\n",
            "Name: two\nVersion: 2.0\nLicense: ISC\n",
            "Name: three\nVersion: 3.0\nClassifier: License :: OSI Approved :: MIT License\n",
            "Name: four\nVersion: 4.0\nLicense: The MIT License, of which a copy follows\n"
            "Classifier: License :: OSI Approved :: MIT License\n",
            "Name: five\nVersion: 5.0\nClassifier: License :: OSI Approved :: MIT License\n"
            "Classifier: License :: OSI Approved :: Apache Software License\n",
            "Name: six\nVersion: 6.0\nLicense-Expression: GPL-3.0-only\n",
        ),
        ("five 5.0, required in pipeline, states no licence", "six 6.0, required in pipeline, carries GPL-3.0-only"),
    ),
    Case(
        "licences: what `cargo metadata` prints",
        lambda: cargo_printed(faults=True),
        ("copyleft 2.0.0, required in cargo, carries GPL-3.0-only", "unstated 0.1.0, required in cargo, states no licence"),
    ),
    Case("licences: what `cargo metadata` prints, with no fault", lambda: cargo_printed(faults=False)),
    Case(
        "licences: what pnpm lists",
        lambda: pnpm_printed(faults=True),
        (
            "copyleft 1.0.0, required in app, carries GPL-3.0-only",
            "copyleft 1.1.0, required in app, carries GPL-3.0-only",
            "mystery 0.0.1, required in app, states no licence",
        ),
    ),
    Case("licences: what pnpm lists, with no fault", lambda: pnpm_printed(faults=False)),
    Case(
        "licences: nothing to read",
        lambda: with_nothing(licences.check),
        (
            "the list cannot be read",
            "the dependencies of cargo could not be read",
            "the dependencies of app could not be read",
            "no dependency of pipeline was found",
            "no dependency of speech was found",
        ),
    ),
    # What is kept out of git.
    Case(
        "kept out: files under `data/` that git tracks",
        lambda: kept_out.check_tracked(["README.md", "data/words.csv", "database/x.py", "app/src/data.ts", "data/a/b"]),
        ("data/words.csv:0: kept out:", "data/a/b:0: kept out:"),
    ),
    Case("kept out: a file under `data/` added by force", lambda: tracked_by_git("data/x.csv"), ("data/x.csv",)),
    Case("kept out: nothing under `data/`", lambda: tracked_by_git("datasets/x.csv")),
    Case(
        "kept out: files that a `.gitignore` names, at the top or in a folder, added by force",
        lambda: ignored_and_tracked(
            {".gitignore": "*.log\n!kept.log\n", "app/x/.gitignore": "build/\n"},
            "app/run.log",
            "app/x/build/out.bin",
            "build/top.bin",
            "kept.log",
            "notes/x.csv",
        ),
        ("app/run.log:0: kept out: git tracks this file, and a rule of the repository's", "app/x/build/out.bin:0: kept out:"),
    ),
    Case(
        "kept out: a file under `data/` that `.gitignore` names fails once",
        lambda: ignored_and_tracked({".gitignore": "/data/\n"}, "data/x.csv"),
        ("data/x.csv:0: kept out: git tracks a file under `data/`",),
    ),
    Case(
        "kept out: no file that git tracks is named by a rule of a `.gitignore`",
        lambda: ignored_and_tracked({".gitignore": "*.log\n!kept.log\n"}, "kept.log", "notes/x.csv"),
    ),
    Case(
        "kept out: a rule of `.git/info/exclude` or of the user's ignore file is no rule of the repository",
        ignored_outside,
        ("run.log:0: kept out:",),
    ),
    Case(
        "kept out: git's variables of place point at another repository, which tracks nothing under `data/`",
        lambda: kept_out_elsewhere(faulty=True),
        ("data/x.csv",),
    ),
    Case(
        "kept out: git's variables of place point at another repository, which tracks a file under `data/`",
        lambda: kept_out_elsewhere(faulty=False),
    ),
    # The network.
    Case(
        "network: a policy that names hosts",
        lambda: network.check_policy(
            "policy",
            "default-src 'self' cdn.example.org; connect-src ipc: http://ipc.localhost https://api.example.com "
            "http://localhost.example.com; img-src https:; script-src *",
        ),
        ("`cdn.example.org`", "`https://api.example.com`", "`http://localhost.example.com`", "`https:`", "`*`"),
    ),
    Case(
        "network: a policy with no host but this machine's",
        lambda: network.check_policy(
            "policy",
            "default-src 'self'; connect-src ipc: http://ipc.localhost http://localhost:1420 ws://localhost:1420; "
            "img-src 'self' data: blob: asset: http://asset.localhost; style-src 'self' 'unsafe-inline'",
        ),
    ),
    Case(
        "network: policies that restrict nothing",
        lambda: network.check_policy("policy", " ; ") + network.check_policy("policy", "img-src 'self'; connect-src ipc:"),
        ("the content security policy is empty", "has no `default-src`"),
    ),
    Case(
        "network: the policy in use names no host, not even this machine's",
        lambda: network.check_no_host(
            "policy",
            "default-src 'self'; connect-src ipc: http://localhost:1420 http://ipc.localhost https://example.com *",
        ),
        ("`http://localhost:1420`, a host: the policy in use names none", "`http://ipc.localhost`, a host"),
    ),
    Case(
        "network: the policy in use with no host",
        lambda: network.check_no_host("policy", "default-src 'self'; connect-src 'self' ipc:; img-src data: asset:"),
    ),
    Case("network: a config with no policy", lambda: configured({}), ("no content security policy is set",)),
    Case(
        "network: a config whose policy names this machine",
        lambda: configured({"csp": "default-src 'self'; connect-src http://localhost:1420"}),
        ("csp: `connect-src` names `http://localhost:1420`, a host: the policy in use names none",),
    ),
    Case(
        "network: a policy written as an object, and one for development, that name other hosts",
        lambda: configured(
            {
                "csp": {"default-src": "'self'", "connect-src": ["'self'", "https://example.com"]},
                "devCsp": "default-src 'self'; connect-src https://example.org",
            }
        ),
        ("csp: `connect-src` names `https://example.com`", "devCsp: `connect-src` names `https://example.org`"),
    ),
    Case(
        "network: a policy written as an object with no host, and one for development that names this machine",
        lambda: configured(
            {
                "csp": {"default-src": ["'self'"], "connect-src": "'self' ipc:"},
                "devCsp": "default-src 'self'; connect-src http://localhost:1420 ws://localhost:1420",
            }
        ),
    ),
    Case(
        "network: a config whose `app` is null",
        lambda: configured_as({"app": None}),
        ("tauri.conf.json:2: network: `app` is null, where an object is read, so Tauri would not read the file",),
    ),
    Case(
        "network: a config whose `app.security` is null",
        lambda: configured(None),
        ("tauri.conf.json:3: network: `app.security` is null, where an object is read",),
    ),
    Case(
        "network: a config that holds no object",
        lambda: configured_as(["app"]),
        ("tauri.conf.json:1: network: the file holds a list, where an object is read",),
    ),
    Case(
        "network: a policy written as an object, one of whose directives gives null",
        lambda: configured({"csp": {"default-src": None}}),
        ("csp: the policy is not of a shape that Tauri reads, and restricts nothing: its directive `default-src` gives null",),
    ),
    Case(
        "network: a policy for development that is a number, beside a policy in use with no host",
        lambda: configured({"csp": "default-src 'self'", "devCsp": 5}),
        ("devCsp: the policy is not of a shape that Tauri reads, and restricts nothing: it is a number",),
    ),
    Case(
        "network: a policy for development that is null, beside a policy in use with no host",
        lambda: configured({"csp": "default-src 'self'", "devCsp": None}),
    ),
    Case(
        "network: a source that is not UTF-8, with an address after the stray byte",
        lambda: sources_holding({"app/src/routes/hosted.ts": b'// \xff\nconst u = "https://example.com/x";\n'}),
        (
            "app/src/routes/hosted.ts:1: network: the file is not UTF-8",
            "app/src/routes/hosted.ts:2: network: `https://example.com/x` is the address",
        ),
    ),
    Case(
        "network: a source in UTF-8 whose text is not all ASCII",
        lambda: sources_holding({"app/src/routes/words.ts": 'export const word = "\u4f60\u597d";\n'.encode()}),
    ),
    Case(
        "network: a picture, a font and a sound that are not UTF-8 are not read, and an SVG is",
        lambda: sources_holding(
            {
                "app/src/lib/assets/mark.png": b"\x89PNG\r\n\x1a\n\xff https://example.com/x",
                "app/src/lib/assets/Mark.JPEG": b"\xff\xd8\xff",
                "app/src/lib/assets/kai.woff2": b"wOF2\xff",
                "app/src/lib/assets/tone.Opus": b"OggS\xff",
                "app/src/lib/assets/mark.SVG": b"<svg>\xff</svg>\n",
            }
        ),
        ("app/src/lib/assets/mark.SVG:1: network: the file is not UTF-8",),
    ),
    Case(
        "network: a Python module that is not UTF-8 and imports a module of the network",
        lambda: sources_holding({"speech/src/speech/odd.py": b"import socket  # \xff\n"}, network.check_modules),
        ("speech/src/speech/odd.py:1: network: the file is not UTF-8", "it imports `socket`"),
    ),
    Case(
        "network: a config that is not UTF-8",
        lambda: sources_holding(
            {network.POLICY: b'{"app": {"security": {"csp": "default-src \'self\'"}}, "x": "\xff"}\n'},
            network.check_config,
        ),
        ("src-tauri/tauri.conf.json:1: network: the file is not UTF-8",),
    ),
    Case(
        "network: files beside the config that Tauri reads as configuration, whatever they hold",
        lambda: configs_beside(
            [
                network.POLICY,
                "src-tauri/tauri.macos.conf.json",
                "src-tauri/Tauri.toml",
                "src-tauri/tauri.conf.json5",
                "src-tauri/tauri.ios.conf.json5",
                "src-tauri/Tauri.windows.toml",
                "src-tauri/tauri.linux.conf.json",
            ]
        )
        + configs_beside([network.POLICY, "src-tauri/Tauri.MacOS.Conf.JSON"])
        + configs_beside(["src-tauri/Tauri.conf.json"]),
        (
            "src-tauri/tauri.macos.conf.json:0: network: Tauri lays this file over `src-tauri/tauri.conf.json` when it "
            "builds for macOS: the configuration has one file",
            "src-tauri/Tauri.toml:0: network: Tauri reads this file as its configuration where",
            "src-tauri/tauri.conf.json5:0: network: Tauri reads this file as its configuration where",
            "src-tauri/tauri.ios.conf.json5:0: network: Tauri lays this file over `src-tauri/tauri.conf.json` when "
            "it builds for iOS",
            "src-tauri/Tauri.windows.toml:0: network: Tauri lays this file over `src-tauri/tauri.conf.json` when it "
            "builds for Windows",
            "src-tauri/tauri.linux.conf.json:0: network: Tauri lays this file over `src-tauri/tauri.conf.json` when "
            "it builds for Linux",
            "src-tauri/Tauri.MacOS.Conf.JSON:0: network: Tauri lays this file over `src-tauri/tauri.conf.json` when "
            "it builds for macOS, as `tauri.macos.conf.json`, on a disk that does not tell capitals",
            "src-tauri/Tauri.conf.json:0: network: its name differs from `tauri.conf.json`'s in capitals alone",
        ),
    ),
    Case(
        "network: the config alone, beside files that Tauri does not read as configuration",
        lambda: configs_beside(
            [
                network.POLICY,
                "src-tauri/notes.json",
                "src-tauri/tauri.conf.json.orig",
                "src-tauri/tauri.macos.json",
                "src-tauri/capabilities/default.json",
                "src-tauri/gen/tauri.macos.conf.json",
                "app/tauri.macos.conf.json",
                "Tauri.toml",
            ]
        ),
    ),
    Case(
        "network: crates that speak to the network",
        lambda: network.check_crates(
            ["serde", "reqwest", "hyper", "h2", "uuid"],
            {"hyper": "a reason", "h2": "", "ureq": "no longer required"},
        ),
        ("`reqwest` speaks to the network", "`h2` speaks to the network", "the exception for `ureq`"),
    ),
    Case("network: no crate that speaks to the network", lambda: network.check_crates(["serde", "tokio", "uuid"], {})),
    Case("network: the path by which a crate is required", chained, ("app → tauri → reqwest",)),
    Case(
        "network: the crates that a member of the workspace reaches and the target builds, one named by its ID alone",
        lambda: network.check_metadata(cargo_metadata(edge=True, hyper_listed=False), RESOLVED_WITH_REQWEST, {}),
        ("; required by chineasier → tauri → reqwest → hyper", "`reqwest` speaks to the network"),
    ),
    Case(
        "network: crates that Cargo lists and that no member of the workspace reaches",
        lambda: network.check_metadata(cargo_metadata(edge=False), RESOLVED, {}),
    ),
    Case(
        "network: crates of the list that the metadata reaches and the target's own resolution lacks",
        lambda: network.check_metadata(cargo_metadata(edge=True), RESOLVED, {}),
    ),
    Case(
        "network: an exception for a crate that the target's own resolution lacks",
        lambda: network.check_metadata(cargo_metadata(edge=True), RESOLVED, {"reqwest": "a reason"}),
        ("the exception for `reqwest` is needed by no dependency",),
    ),
    Case(
        "network: crates that the target's own resolution holds and that no member reaches in the metadata",
        lambda: network.check_metadata(cargo_metadata(edge=False), RESOLVED | {"reqwest", "zlib-rs"}, {}),
        (
            "`reqwest` is among what Cargo resolves for aarch64-apple-darwin, but no member of the workspace reaches it",
            "`zlib-rs` is among what Cargo resolves for aarch64-apple-darwin, but no member",
        ),
    ),
    Case(
        "network: the packages in what `cargo tree` prints",
        lambda: tree_read(TREE_PRINTED),
        (
            "read `chineasier`",
            "read `lesson`",
            "read `proc-macro2`",
            "read `serde`",
            "read `serde_core`",
            "read `serde_derive`",
            "read `specta`",
            "read `tauri`",
        ),
    ),
    Case(
        "network: what `cargo tree` prints that names no package",
        lambda: tree_read("chineasier v0.1.0 (/top/src-tauri)\n├── tauri v2.13.0\n")
        + tree_read("[build-dependencies]\n")
        + tree_read("\n\n"),
        (
            "cannot be read: line 2 of what `cargo tree` printed names no package: '├── tauri v2.13.0'",
            "cannot be read: line 1 of what `cargo tree` printed names no package: '[build-dependencies]'",
            "cannot be read: `cargo tree` printed no package",
        ),
    ),
    Case(
        "network: imports of the network in Python",
        lambda: network.check_python(
            "speech/src/speech/x.py",
            "import os\nimport requests\nfrom urllib import request\n\n\ndef f():\n    import http.client\n\n\n"
            "import importlib\nimportlib.import_module('httpx.sync')\n",
        ),
        ("x.py:2: network: it imports `requests`", "x.py:3:", "x.py:7:", "x.py:11:"),
    ),
    Case(
        "network: sockets, the servers of the standard library, and the hub of models",
        lambda: network.check_python(
            "pipeline/src/pipeline/x.py",
            "import socket\nfrom ssl import SSLContext\nimport socketserver\nfrom http import server\n"
            "from http.server import HTTPServer\nimport huggingface_hub.file_download\n",
        ),
        ("x.py:1: network: it imports `socket`", "x.py:2:", "x.py:3:", "x.py:4:", "x.py:5:", "x.py:6:"),
    ),
    Case(
        "network: modules beside those of the network",
        lambda: network.check_python(
            "speech/src/speech/x.py", "import http\nfrom http import HTTPStatus\nimport socketlike\nimport sslib\n"
        ),
    ),
    Case(
        "network: Python that names the network but does not import it",
        lambda: network.check_python(
            "pipeline/src/pipeline/x.py", "# import requests\nimport urllib.parse\nx = 'import httpx'\nimport httpxyz\n"
        ),
    ),
    Case(
        "network: a file that is not Python, which its package's tools fail",
        lambda: network.check_python("pipeline/src/pipeline/x.py", 'pub const URL: &str = "https://example.com";\n'),
    ),
    Case(
        "network: only the pipeline's `fetch` may import it",
        lambda: network.check_python("pipeline/src/pipeline/fetch.py", "import urllib.request\n")
        + network.check_python("pipeline/src/pipeline/sub/fetch.py", "import urllib.request\n"),
        ("pipeline/src/pipeline/sub/fetch.py:1:",),
    ),
    Case(
        "network: addresses of hosts in a source",
        lambda: network.check_addresses(
            "app/src/lib/x.ts",
            "const a = 'https://example.com/api';\n// wss://stream.example.org\n"
            "const b = 'http://192.168.1.5:8080';\nconst c = `https://${host}/x`;\nconst d = 'http://' + host;\n",
        ),
        ("x.ts:1:", "x.ts:2:", "x.ts:3:", "x.ts:4:", "x.ts:5: network: `http://` begins an address"),
    ),
    Case(
        "network: addresses of this machine, and none",
        lambda: network.check_addresses(
            "src-tauri/src/main.rs",
            '"http://localhost:1420" (ws://localhost) http://ipc.localhost tauri://drag "no address"\n',
        ),
    ),
    Case(
        "network: addresses of this machine by its number",
        lambda: network.check_addresses("app/src/lib/x.ts", "'http://127.0.0.1:1420' 'ws://[::1]:1420/'\n"),
        ("`http://127.0.0.1:1420` is the address", "`ws://[::1]:1420/` is the address"),
    ),
    Case(
        "network: the names of XML namespaces, written whole",
        lambda: network.check_addresses(
            "app/src/lib/x.svelte",
            '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"></svg>\n'
            '<math xmlns="http://www.w3.org/1998/Math/MathML"></math>\n'
            "// http://www.w3.org/1999/xhtml, http://www.w3.org/XML/1998/namespace and http://www.w3.org/2000/xmlns/.\n",
        ),
    ),
    Case(
        "network: what only begins as the name of a namespace",
        lambda: network.check_addresses(
            "app/src/lib/x.ts",
            "'http://www.w3.org/2000/svgx' 'http://www.w3.org/' 'http://www.w3.org/2000/svg/x' 'https://www.w3.org/2000/svg'\n",
        ),
        ("`http://www.w3.org/2000/svgx`", "`http://www.w3.org/`", "`http://www.w3.org/2000/svg/x`", "`https://www.w3"),
    ),
    Case(
        "network: addresses in the program's config, in a capability, and in a comment of its code",
        lambda: sources_holding(
            {
                "src-tauri/tauri.conf.json": '{\n  "build": { "devUrl": "http://example.com:1420" }\n}\n',
                "src-tauri/capabilities/default.json": '{ "remote": { "urls": ["https://example.org/*"] } }\n',
                "crates/graph/src/lib.rs": "// See https://example.net/docs.\n",
                "app/outside.ts": "const u = 'https://example.com';\n",
            }
        ),
        (
            "src-tauri/tauri.conf.json:2: network: `http://example.com:1420`",
            "src-tauri/capabilities/default.json:1: network: `https://example.org/*`",
            "crates/graph/src/lib.rs:1: network: `https://example.net/docs`",
        ),
    ),
    Case(
        "network: the program's config with no address but this machine's",
        lambda: sources_holding(
            {
                "src-tauri/tauri.conf.json": '{\n  "build": { "devUrl": "http://localhost:1420" }\n}\n',
                "src-tauri/capabilities/default.json": '{ "windows": ["main"], "permissions": ["core:default"] }\n',
            }
        ),
    ),
    # The English that may not reach the web view.
    Case(
        "english: the two columns, by their own names and as the bindings give them, in code and in a comment",
        lambda: sources_holding(
            {
                "app/src/lib/bindings.ts": "export type Concept = {\n  id: string,\n  labelEn: string,\n};\n",
                "app/src/lib/Card.svelte": "<!-- word.gloss_en -->\n<p>{word.glossEn}</p>\n",
                "app/src/routes/map.ts": 'const column = "label_en";\n',
            },
            english.check,
        ),
        (
            "app/src/lib/bindings.ts:3: english: `labelEn` names `concept.label_en`, which the Rust core never sends",
            "app/src/lib/Card.svelte:1: english: `gloss_en` names `word.gloss_en`, of which the Rust core sends",
            "app/src/lib/Card.svelte:2: english: `glossEn` names `word.gloss_en`",
            "app/src/routes/map.ts:1: english: `label_en` names `concept.label_en`",
        ),
    ),
    Case(
        "english: the shown English of a technical word, other names, and the columns outside the web view",
        lambda: sources_holding(
            {
                "app/src/lib/term.ts": "export const shown = [term.english, term.unmarked, item.shown_english];\n",
                "app/src/lib/other.ts": "const gloss_english = 1, labelEnd = 2, my_label_en = 3;\n",
                "app/notes.ts": "// label_en stays in the core.\n",
                "crates/graph/src/lib.rs": "pub struct Concept { label_en: String }\n",
                "pipeline/src/pipeline/review.py": 'COLUMN = "gloss_en"\n',
            },
            english.check,
        ),
    ),
    Case(
        "english: a file that is not UTF-8, with a column after the stray byte, and a picture, which is not read",
        lambda: sources_holding(
            {
                "app/src/lib/odd.ts": b"// \xff\nword.gloss_en;\n",
                "app/src/lib/assets/mark.png": b"\x89PNG\xff label_en",
            },
            english.check,
        ),
        ("app/src/lib/odd.ts:1: english: the file is not UTF-8", "app/src/lib/odd.ts:2: english: `gloss_en` names"),
    ),
    # The seams: the sub-commands of the pipeline.
    Case("seams: units whose commands are all there", lambda: seamed("01.1", "06.1", "06.2")),
    Case(
        "seams: units that are neither joined nor in flight are left alone",
        lambda: seamed("06.1", commands=None, modules={PITCH: SPEECH[PITCH]}),
    ),
    Case(
        "seams: a sub-command that is missing",
        lambda: seamed("01.1", commands={path: SUBCOMMANDS[path] for path in SUBCOMMANDS if path != "fetch"}),
        (
            "docs/orchestration/work-list.md:5: seams: `01.1` builds `fetch`, and the parser of "
            "`pipeline/src/pipeline/cli.py` has no such sub-command: under `pipeline` it has `clips`, `review`, `texts`",
        ),
    ),
    Case(
        "seams: a sub-command under another name",
        lambda: seamed(
            "01.1", commands={path.replace("ingest", "take"): arguments for path, arguments in SUBCOMMANDS.items()}
        ),
        (
            "`01.1` builds `clips ingest`, and the parser of `pipeline/src/pipeline/cli.py` has no such sub-command: "
            "under `pipeline clips` it has `take`",
        ),
    ),
    Case(
        "seams: a sub-command whose group is missing too",
        lambda: seamed("01.1", commands={path: SUBCOMMANDS[path] for path in SUBCOMMANDS if "texts" not in path}),
        ("has no such sub-command: under `pipeline` it has `fetch`, `clips`, `review`",),
    ),
    Case(
        "seams: a sub-command with an argument missing",
        lambda: subcommanded("clips ingest", HELP),
        ("the text gives it the arguments by place `VOICE`, in that order, where the parser of `pipeline/src/pipeline/cli.py` gives `clips ingest` none",),
    ),
    Case(
        "seams: a sub-command with its arguments in another order",
        lambda: subcommanded("texts prove", seams.Argument("DIR"), seams.Argument("MODEL")),
        ("the arguments by place `MODEL`, `DIR`, in that order, where the parser of `pipeline/src/pipeline/cli.py` gives `texts prove` `DIR`, `MODEL`",),
    ),
    Case(
        "seams: a sub-command with an argument more that is required",
        lambda: subcommanded("fetch", HELP, seams.Argument("SOURCE")),
        ("requires `SOURCE` of `pipeline fetch`, which a call may leave out as the text writes the command",),
    ),
    Case(
        "seams: a sub-command that requires an argument that the text puts in brackets",
        lambda: subcommanded("texts prove", seams.Argument("MODEL"), seams.Argument("DIR")),
        ("requires `DIR` of `pipeline texts prove`",),
    ),
    Case(
        "seams: a sub-command that requires an option that the text does not give",
        lambda: subcommanded("clips ingest", seams.Argument("VOICE"), seams.Argument("PACE", ("-p", "--pace"))),
        ("requires `--pace` of `pipeline clips ingest`",),
    ),
    Case(
        "seams: a group of sub-commands that requires an option",
        lambda: subcommanded("clips", *GROUP, seams.Argument("STORE", ("--store",))),
        ("requires `--store` of `pipeline clips`",),
    ),
    Case(
        "seams: a sub-command that requires one of a group of options, and another option",
        lambda: subcommanded(
            "fetch",
            seams.Argument("ALL", ("--all",), False, one_of=1),
            seams.Argument("ONE", ("--one",), False, one_of=1),
            seams.Argument("STORE", ("--store",)),
        ),
        ("requires `--store` and one of `--all`, `--one` of `pipeline fetch`, which a call may leave out",),
    ),
    Case(
        "seams: a sub-command that requires one of a group, where the text gives one of them",
        lambda: subcommanded(
            "review clips",
            seams.Argument("SPEAKER", ("--speaker",), False, one_of=1),
            seams.Argument("LEARNER", ("--learner",), False, one_of=1),
        ),
    ),
    Case(
        "seams: a group of sub-commands that requires one of a group of options",
        lambda: subcommanded("clips", *GROUP, seams.Argument("ALL", ("--all",), False, one_of=1)),
        ("requires one of `--all` of `pipeline clips`",),
    ),
    Case(
        "seams: a group of sub-commands that takes an argument by place, which it requires",
        lambda: subcommanded("clips", HELP, seams.Argument("STORE"), *GROUP[1:]),
        ("`01.1` builds `clips ingest`, and the parser of `pipeline/src/pipeline/cli.py` has `pipeline clips` take `STORE` by place",),
    ),
    Case(
        "seams: a group of sub-commands that takes an argument by place, which a call may leave out",
        lambda: subcommanded("clips", HELP, seams.Argument("STORE", (), False), *GROUP[1:]),
        ("has `pipeline clips` take `STORE` by place beside the sub-command, where the text writes no such word",),
    ),
    Case(
        "seams: a command `pipeline` that takes an argument by place before every sub-command",
        lambda: subcommanded("", HELP, seams.Argument("STORE"), *GROUP[1:]),
        ("has `pipeline` take `STORE` by place beside the sub-command",) * 4,
    ),
    Case(
        "seams: a sub-command that requires a sub-command of its own",
        lambda: subcommanded("fetch", HELP, seams.Argument("COMMAND", steps=True)),
        ("requires `COMMAND` of `pipeline fetch`",),
    ),
    Case(
        "seams: an option of the name that a parser above requires as well",
        lambda: subcommanded("review", *GROUP, seams.Argument("SPEAKER", ("--speaker",))),
        ("requires `--speaker` of `pipeline review`",),
    ),
    Case(
        "seams: a sub-command without the option of its name",
        lambda: subcommanded("review clips", HELP),
        ("gives `review clips` no option `--speaker`: it has `-h`, `--help`",),
    ),
    Case(
        "seams: a sub-command that requires the option of its name",
        lambda: subcommanded("review clips", seams.Argument("SPEAKER", ("--speaker",))),
    ),
    Case(
        "seams: the parser cannot be made, which is said once for all the commands of two units",
        lambda: seamed("01.1", "01.4", commands=None),
        (
            "pipeline/src/pipeline/cli.py:0: seams: the parser of the command `pipeline` cannot be made, so no "
            "sub-command can be looked for: ImportError: a trial",
            "`01.4` builds `node`, and no file ending `.rs` in a folder `src` under `src-tauri/` writes",
        ),
    ),
    Case(
        "seams: what is printed of a parser",
        lambda: parser_printed(
            "import argparse\n\n\ndef parser():\n"
            "    made = argparse.ArgumentParser(prog='pipeline')\n"
            "    first = made.add_subparsers(dest='command', metavar='COMMAND')\n"
            "    flags = first.add_parser('flags')\n"
            "    flags.add_argument('path', metavar='FILE')\n"
            "    second = first.add_parser('clips').add_subparsers(dest='clips', required=True)\n"
            "    ingest = second.add_parser('ingest')\n"
            "    ingest.add_argument('voice')\n"
            "    ingest.add_argument('limit', nargs='?')\n"
            "    ingest.add_argument('-p', '--pace', required=True)\n"
            "    ingest.add_mutually_exclusive_group().add_argument('--dry')\n"
            "    group = ingest.add_mutually_exclusive_group(required=True)\n"
            "    group.add_argument('--all', action='store_true')\n"
            "    group.add_argument('--one')\n"
            "    return made\n"
        ),
        (
            ":0: trial: COMMAND free sub-command.",
            "flags:0: trial: FILE required.",
            "clips:0: trial: CLIPS required sub-command.",
            "clips ingest:0: trial: VOICE required.",
            "clips ingest:0: trial: LIMIT free.",
            "clips ingest:0: trial: PACE -p --pace required.",
            "clips ingest:0: trial: DRY --dry free.",
            "clips ingest:0: trial: ALL --all free group 1.",
            "clips ingest:0: trial: ONE --one free group 1.",
        ),
    ),
    Case(
        "seams: files in the package's folder that have the names of the package and of Python's modules",
        lambda: parser_printed(
            "import argparse\n\n\ndef parser():\n"
            "    made = argparse.ArgumentParser()\n    made.add_argument('--installed')\n    return made\n",
            beside={
                "pipeline/__init__.py": "",
                "pipeline/cli.py": "raise RuntimeError('the folder of the package')\n",
                "json.py": "raise RuntimeError('the file json.py')\n",
                "argparse.py": "raise RuntimeError('the file argparse.py')\n",
            },
        ),
        (":0: trial: INSTALLED --installed free.",),
    ),
    Case(
        "seams: a package that asks for a line as it is imported",
        lambda: parser_printed("input()\n"),
        ("no parser: EOFError",),
    ),
    Case(
        "seams: a package whose import fails",
        lambda: parser_printed("import nothing_of_this_name\n"),
        ("no parser: ModuleNotFoundError: No module named 'nothing_of_this_name'",),
    ),
    Case(
        "seams: a parser that raises",
        lambda: parser_printed("def parser():\n    raise ValueError('two of one name')\n"),
        ("no parser: ValueError: two of one name",),
    ),
    Case(
        "seams: a package that ends the process before anything is printed",
        lambda: parser_printed("raise SystemExit(0)\n"),
        ("no parser: it printed nothing",),
    ),
    Case(
        "seams: a parser that ends the process with a line of its own printed",
        lambda: parser_printed("def parser():\n    print(0)\n    raise SystemExit(0)\n"),
        ("no parser: 0",),
    ),
    Case(
        "seams: the tool that starts the package's Python is not there",
        lambda: parser_printed("", tool="no-tool-of-this-name"),
        ("no parser: `no-tool-of-this-name` could not be run",),
    ),
    # The seams: the functions of the speech package.
    Case(
        "seams: a function under another name, and one of the name that is a method",
        lambda: seamed("06.1", modules={PITCH: "def follow(audio, range):\n    pass\n\n\nclass Pitch:\n    def track(self):\n        pass\n"}),
        (
            "docs/orchestration/work-list.md:25: seams: `06.1` builds `track`, and no module under "
            "`speech/src/speech/` defines a function of that name at its top level",
        ),
    ),
    Case(
        "seams: a function looked for where a module cannot be read as Python",
        lambda: seamed("06.1", modules={PITCH: "def track(audio, range:\n"}),
        ("defines a function of that name at its top level, and `speech/src/speech/pitch.py` cannot be read as Python",),
    ),
    Case(
        "seams: a function with a parameter missing",
        lambda: seamed("06.1", modules={PITCH: "def track(audio):\n    pass\n"}),
        ("the text gives it the parameters `audio`, `range`, in that order, where `speech/src/speech/pitch.py` line 1 gives it `audio`",),
    ),
    Case(
        "seams: a function with its parameters in another order",
        lambda: seamed("06.1", modules={PITCH: "def track(range, audio):\n    pass\n"}),
        ("where `speech/src/speech/pitch.py` line 1 gives it `range`, `audio`",),
    ),
    Case(
        "seams: a function with parameters more that have no default, one of them given by name",
        lambda: seamed("06.1", modules={PITCH: "def track(audio, range, step, *, quiet, loud=1):\n    pass\n"}),
        ("gives it `step`, `quiet` with no default, so the call that the text writes is not a whole one",),
    ),
    Case(
        "seams: a function that is there as `async def`",
        lambda: seamed("06.1", modules={PITCH: "async " + SPEECH[PITCH]}),
        ("`06.1` builds `track`, and `speech/src/speech/pitch.py` line 1 defines it with `async def`, so that a plain call",),
    ),
    Case(
        "seams: two functions of one name",
        lambda: seamed("06.1", modules={**SPEECH, "speech/src/speech/other.py": "\n" + SPEECH[PITCH]}),
        ("2 functions of that name are defined under `speech/src/speech/`, where one is looked for: `speech/src/speech/pitch.py` line 1, `speech/src/speech/other.py` line 2",),
    ),
    # The seams: the operations of the speech service.
    Case(
        "seams: an operation that is not in the table, and one whose key is no plain string",
        lambda: seamed("06.2", modules={seams.SERVICE: 'TONE = "clip_tone"\nOPERATIONS = {TONE: len, "score": len}\n'}),
        (
            "docs/orchestration/work-list.md:30: seams: `06.2` builds `ping`, and `OPERATIONS` of "
            "`speech/src/speech/service.py` line 2 has no key of that name written as a plain string: it has `score`",
            "`06.2` builds `clip_tone`, and `OPERATIONS`",
        ),
    ),
    Case(
        "seams: a table of operations that is not written out in place",
        lambda: seamed("06.2", modules={seams.SERVICE: "OPERATIONS = dict(ping=len, clip_tone=len)\n"}),
        ("`OPERATIONS` of `speech/src/speech/service.py` line 1 is no dictionary written out in place",) * 2,
    ),
    Case(
        "seams: a service with no table of operations at its top level",
        lambda: seamed("06.2", modules={seams.SERVICE: 'def main():\n    OPERATIONS = {"ping": len, "clip_tone": len}\n'}),
        ("`speech/src/speech/service.py` assigns no `OPERATIONS` at its top level",) * 2,
    ),
    Case(
        "seams: a service that cannot be read as Python",
        lambda: seamed("06.2", modules={seams.SERVICE: "OPERATIONS = {\n"}),
        ("`speech/src/speech/service.py`, whose table `OPERATIONS` would hold the operation, cannot be read as Python",) * 2,
    ),
    Case(
        "seams: no service",
        lambda: seamed("06.2", modules={PITCH: SPEECH[PITCH]}),
        ("there is no `speech/src/speech/service.py`",) * 2,
    ),
    # The seams: the commands of the Rust core.
    Case(
        "seams: units of the Rust core whose commands, tool and event are all there",
        lambda: seamed("02.1", "02.5", "02.2", "02.4", "03.1", "03.2", "02.3", "07.1"),
    ),
    Case(
        "seams: a command of the core found as a free function, with attributes above it",
        lambda: cored(
            "02.1",
            {COMMANDS: "#[tauri::command]\n#[specta::specta]\npub async fn profile_list() -> Vec<Profile> {\n    Vec::new()\n}\n"},
        ),
    ),
    Case(
        "seams: a command of the core found as a method with a receiver",
        lambda: cored(
            "02.2",
            {STORE: "impl Store {\n    pub(crate) fn learner_record_attempt(&'a mut self, attempt: Attempt, parts: Vec<Part>) {}\n}\n"},
        ),
    ),
    Case(
        "seams: a command of the core with a parameter before its arguments, a pattern and `mut` among them, and one after",
        lambda: cored(
            "02.2",
            {
                COMMANDS: (
                    "fn learner_record_attempt(\n    core: State<'_, Core>,\n    State(store): State<'_, Store>,\n"
                    "    attempt: Attempt,\n    mut parts: Vec<Part>,\n    window: Window,\n) {}\n"
                )
            },
        ),
    ),
    Case(
        "seams: a command of the core whose parameter is written `_id`",
        lambda: cored("02.5", {STORE: "impl Profiles {\n    fn profile_open(&self, _id: &str) {}\n}\n"}),
    ),
    Case(
        "seams: a command of the core whose parameter has an attribute before it",
        lambda: cored("02.5", {COMMANDS: "pub fn profile_open(#[allow(unused)] id: Id) {}\n"}),
    ),
    Case(
        "seams: a command of the core whose parameter is a keyword of Rust, written as a raw identifier",
        lambda: cored("02.12", {COMMANDS: "pub fn learner_loop(r#loop: LoopId) {}\n"}),
    ),
    Case(
        "seams: a command of the core whose argument the text marks as one that a call may leave out",
        lambda: cored("02.4", {COMMANDS: "pub fn learner_calibration(id: Option<String>) -> Option<Row> {\n    None\n}\n"}),
    ),
    Case(
        "seams: a command of the core that is missing, beside names that begin as its does",
        lambda: cored("02.1", {COMMANDS: "pub fn profile_lists() {}\nfn profile_list_all() {}\nfn other(profile_list: u8) {}\n"}),
        (
            "docs/orchestration/work-list.md:50: seams: `02.1` builds `profile_list`, and no file ending `.rs` in a "
            "folder `src` under `crates/learner/`, `src-tauri/` writes a function of that name, as a definition or as "
            "a trait's declaration of it, comments and string literals left out",
        ),
    ),
    Case(
        "seams: a command of the core named only in comments, one of them nested in another",
        lambda: cored(
            "02.1",
            {COMMANDS: "// fn profile_list() {}\n/// fn profile_list() {}\n/* Gone:\n   /* nested */\n   fn profile_list() {}\n*/\nfn other() {}\n"},
        ),
        ("`02.1` builds `profile_list`, and no file ending `.rs` in a folder `src` under",),
    ),
    Case(
        "seams: a command of the core named only in strings, plain and of bytes, one with an escaped quotation mark",
        lambda: cored(
            "02.1",
            {
                COMMANDS: (
                    'const HELP: &str = "see fn profile_list() {}";\nconst BYTES: &[u8] = b"fn profile_list()";\n'
                    'const QUOTED: &str = "a \\" fn profile_list() {} \\"";\n'
                )
            },
        ),
        ("`02.1` builds `profile_list`, and no file ending `.rs` in a folder `src` under",),
    ),
    Case(
        "seams: a command of the core named only in raw strings",
        lambda: cored(
            "02.1",
            {
                COMMANDS: (
                    'const TEXT: &str = r#"\nA quotation mark " fn profile_list() {}\n"#;\n'
                    'const BYTES: &[u8] = br"fn profile_list()";\nconst LAST: &str = r"fn profile_list() {}";\n'
                )
            },
        ),
        ("`02.1` builds `profile_list`, and no file ending `.rs` in a folder `src` under",),
    ),
    Case(
        "seams: a command of the core after character literals, one of them a quotation mark, and lifetimes",
        lambda: cored(
            "02.1",
            {
                COMMANDS: (
                    "const QUOTE: char = '\"';\nconst TICK: char = '\\'';\n"
                    "fn first<'a>(text: &'a str) -> &'a str {\n    text\n}\npub fn profile_list() {}\n"
                )
            },
        ),
    ),
    Case(
        "seams: a command of the core with an argument missing",
        lambda: cored("03.1", {COMMANDS: "pub fn pad_enter(window: Window, rect: Rect) -> Device {}\n"}),
        (
            "docs/orchestration/work-list.md:70: seams: `03.1` builds `pad_enter`, and the text gives it the arguments "
            "`rect`, `gestures`, in that order, which do not stand in that order among the names of the parameters of "
            "`src-tauri/src/commands.rs` line 1: `window`, `rect`",
        ),
    ),
    Case(
        "seams: a command of the core with two arguments in the wrong order",
        lambda: cored("03.1", {COMMANDS: "pub fn pad_enter(gestures: bool, rect: Rect) {}\n"}),
        ("in that order among the names of the parameters of `src-tauri/src/commands.rs` line 1: `gestures`, `rect`",),
    ),
    Case(
        "seams: a second function of the command's name that lacks an argument",
        lambda: cored(
            "02.2",
            {
                COMMANDS: "fn learner_record_attempt(attempt: Attempt, parts: Vec<Part>) {}\n",
                STORE: "impl Store {\n\n    fn learner_record_attempt(&self, attempt: Attempt) {}\n}\n",
            },
        ),
        (
            "`02.2` builds `learner_record_attempt`, and the text gives it the arguments `attempt`, `parts`, in that "
            "order, which do not stand in that order among the names of the parameters of "
            "`crates/learner/src/store.rs` line 3: `attempt`",
        ),
    ),
    Case(
        "seams: two functions of the command's name that differ from the text, told in one failure",
        lambda: cored(
            "02.2",
            {
                COMMANDS: "fn learner_record_attempt(parts: Vec<Part>, attempt: Attempt) {}\n",
                STORE: "impl Store {\n    fn learner_record_attempt(&self, attempt: Attempt) {}\n}\n",
            },
        ),
        (
            "of the parameters of `crates/learner/src/store.rs` line 2: `attempt`; nor of "
            "`src-tauri/src/commands.rs` line 1: `parts`, `attempt`",
        ),
    ),
    Case(
        "seams: a command of the core with generics and a lifetime",
        lambda: cored("03.2", {TRACKPAD: "pub fn pad_stream<'a, R: Runtime>(window: Window<R>, channel: Channel<'a>) {}\n"}),
    ),
    Case(
        "seams: a command of the core with an arrow in a type, among its generics and among its parameters",
        lambda: cored(
            "03.2",
            {TRACKPAD: "pub fn pad_stream<F: Fn(u8) -> u8>(on: impl Fn(Event) -> Result<(), Error>, channel: Channel) {}\n"},
        ),
    ),
    Case(
        "seams: a command of the core defined outside `src/` and in a file that is no Rust, which are not read",
        lambda: cored(
            "02.1",
            {
                "crates/learner/tests/store.rs": "fn profile_list() {}\n",
                "src-tauri/build.rs": "fn profile_list() {}\n",
                "crates/learner/src/notes.md": "fn profile_list() {}\n",
            },
        ),
        ("`02.1` builds `profile_list`, and no file ending `.rs` in a folder `src` under",),
    ),
    Case(
        "seams: a command of the core defined in a crate of another unit, which is not read",
        lambda: cored("02.1", {"crates/lesson/src/lib.rs": "pub fn profile_list() {}\n"}),
        ("`02.1` builds `profile_list`, and no file ending `.rs` in a folder `src` under",),
    ),
    Case(
        "seams: a function of a crate, and names with brackets of units that write in `pipeline/` and `speech/`, "
        "each looked for in the Rust core of its own unit",
        lambda: seamed("01.3", "01.4", "06.4", sources={"crates/graph/src/lib.rs": "pub fn node(id: NodeId) -> Node {}\n"}),
        (
            "docs/orchestration/work-list.md:20: seams: `01.4` builds `node`, and no file ending `.rs` in a folder "
            "`src` under `src-tauri/` writes",
            "docs/orchestration/work-list.md:40: seams: `06.4` builds `judge`, and no file ending `.rs` in a folder "
            "`src` under `src-tauri/` writes",
        ),
    ),
    # The seams: the developer tools of the Rust core.
    Case(
        "seams: a developer tool whose root file is `src/bin/<program>.rs`",
        lambda: cored("02.3", {PROGRAM: LEARNER_TOOL}),
    ),
    Case(
        "seams: a developer tool whose root file is `src/bin/<program>/main.rs`",
        lambda: cored("02.3", {"src-tauri/src/bin/learner/main.rs": LEARNER_TOOL}),
    ),
    Case(
        "seams: a developer tool with no root file",
        lambda: cored(
            "02.3",
            {
                "crates/learner/src/bin/learners.rs": LEARNER_TOOL,
                "crates/learner/src/main.rs": LEARNER_TOOL,
                "crates/lesson/src/bin/learner.rs": LEARNER_TOOL,
            },
        ),
        (
            "docs/orchestration/work-list.md:80: seams: `02.3` builds `learner captures`, and no root file of a program "
            "`learner`, from which Cargo would build a binary of that name, is among the files that git tracks or would "
            "track: none of `crates/learner/src/bin/learner.rs`, `crates/learner/src/bin/learner/main.rs`, "
            "`src-tauri/src/bin/learner.rs`, `src-tauri/src/bin/learner/main.rs` is there",
        ),
    ),
    Case(
        "seams: a developer tool whose word is only in comments",
        lambda: cored("02.3", {PROGRAM: 'fn main() {\n    // "captures" is to come.\n    /* "captures" */\n    if word == "replay" {}\n}\n'}),
        (
            "`02.3` builds `learner captures`, and `crates/learner/src/bin/learner.rs`, the root file of the program "
            "`learner`, holds no plain string literal `\"captures\"` outside its comments, which is how the program "
            "writes out the word of each of its sub-commands for this check: of one word in small letters it holds "
            "`replay`",
        ),
    ),
    Case(
        "seams: a developer tool whose word is part of longer literals, or in literals that are not plain",
        lambda: cored(
            "02.3",
            {
                PROGRAM: (
                    'const WORDS: [&str; 3] = ["captures-all", "learner captures", "Captures"];\n'
                    'const RAW: &str = r"captures";\nconst BYTES: &[u8] = b"captures";\n'
                )
            },
        ),
        ("holds no plain string literal `\"captures\"` outside its comments, which is how",),
    ),
    Case(
        "seams: a developer tool with two root files, in two folders",
        lambda: cored("02.3", {PROGRAM: LEARNER_TOOL, "src-tauri/src/bin/learner.rs": LEARNER_TOOL}),
        (
            "`02.3` builds `learner captures`, and the program `learner` has 2 root files, "
            "`crates/learner/src/bin/learner.rs`, `src-tauri/src/bin/learner.rs`, where one is looked for",
        ),
    ),
    Case(
        "seams: a developer tool with two root files, of both forms in one folder",
        lambda: cored("02.3", {PROGRAM: LEARNER_TOOL, "crates/learner/src/bin/learner/main.rs": LEARNER_TOOL}),
        ("has 2 root files, `crates/learner/src/bin/learner.rs`, `crates/learner/src/bin/learner/main.rs`",),
    ),
    # The seams: the events of the Rust core.
    Case("seams: an event that the bindings name", lambda: cored("07.1", {seams.BINDINGS: GENERATED})),
    Case(
        "seams: an event where there are no bindings",
        lambda: cored("07.1", {}),
        (
            "docs/orchestration/work-list.md:85: seams: `07.1` builds `lesson:step`, and there is no "
            "`app/src/lib/bindings.ts`, the types generated from the Rust code, which would name the event",
        ),
    ),
    Case(
        "seams: an event named only in comments of the bindings",
        lambda: cored(
            "07.1",
            {
                seams.BINDINGS: (
                    "/** Sent as \"lesson:step\", when the step's changed. */\n// 'lesson:step'\n"
                    'export const events = {\n\tlessonBusy: makeEvent<null>("lesson:busy"),\n};\n'
                )
            },
        ),
        (
            "`07.1` builds `lesson:step`, and `app/src/lib/bindings.ts`, the types generated from the Rust code, holds "
            "no string literal `\"lesson:step\"` outside its comments, as it would where the interface collects the "
            "event: of an event's form it holds `lesson:busy`",
        ),
    ),
    Case(
        "seams: an event whose name is part of longer literals",
        lambda: cored(
            "07.1",
            {
                seams.BINDINGS: (
                    'export const events = {\n\tlessonStep: makeEvent<null>("lesson:steps"),\n'
                    "\tother: makeEvent<null>('tauri://lesson:step'),\n};\n"
                )
            },
        ),
        (
            "holds no string literal `\"lesson:step\"` outside its comments, as it would where the interface collects "
            "the event: of an event's form it holds `lesson:steps`",
        ),
    ),
    Case(
        "seams: an event's name that section 3 writes only inside a longer span of code, which is no event",
        lambda: seamed("07.12"),
        (
            "docs/orchestration/work-list.md:105: seams: `07.12` builds `lesson:busy`, and the check has not been "
            "taught where to find a command of this kind, of a unit that writes in `crates/lesson/`, `src-tauri/`, `app/`",
        ),
    ),
    # The seams: the kinds that are not taught, and the whole check.
    Case(
        "seams: kinds of command that the check has not been taught",
        lambda: seamed("01.2", "04.9", "06.3", "06.14", "01.5"),
        (
            "docs/orchestration/work-list.md:10: seams: `01.2` builds `layout hook`, and the check has not been taught "
            "where to find a command of this kind, of a unit that writes in `pipeline/`",
            "`04.9` builds `spell_next`, and the check has not been taught where to find a command of this kind, of a "
            "unit that writes in `crates/lesson/`, `pipeline/`",
            "`06.3` builds `speech install`, and the check has not been taught",
            "docs/orchestration/work-list.md:90: seams: `06.14` builds `speech install`, and the check has not been "
            "taught where to find a command of this kind, of a unit that writes in `speech/`, `src-tauri/`",
            "docs/orchestration/work-list.md:95: seams: `01.5` builds `layout hook`, and the check has not been taught "
            "where to find a command of this kind, of a unit that writes in `pipeline/`, `crates/graph/`",
        ),
    ),
    Case(
        "seams: a joined unit and one in flight, read from a repository",
        lambda: sources_holding(
            {
                "docs/orchestration/work-list.md": SEAMS_LIST,
                "docs/architecture/06-speech.md": SEAMS_06,
                "acceptance/joined.tsv": f"06.1\t{'0' * 40}\n",
                PITCH: "def track(audio):\n    pass\n",
                seams.SERVICE: 'OPERATIONS = {"ping": len}\n',
            },
            lambda root: seams.check(root, {"06.2"}),
        ),
        ("`06.1` builds `track`, and the text gives it", "`06.2` builds `clip_tone`, and `OPERATIONS`"),
    ),
    Case(
        "seams: a unit of the pipeline in flight, held to the parser of the repository's own package",
        lambda: seams_of_a_repository(
            "import argparse\n\n\ndef parser():\n"
            "    made = argparse.ArgumentParser()\n"
            "    made.add_subparsers().add_parser('fetch').add_argument('source')\n"
            "    return made\n"
        ),
        (
            "requires `SOURCE` of `pipeline fetch`",
            "`01.4` builds `node`, and no file ending `.rs` in a folder `src` under `src-tauri/` writes",
        ),
    ),
    Case(
        "seams: units of the Rust core, one joined and two in flight, read from a repository that ignores one file",
        lambda: sources_holding(
            {
                "docs/orchestration/work-list.md": SEAMS_LIST,
                "docs/architecture/02-learner.md": SEAMS_02,
                "docs/architecture/03-pad.md": SEAMS_03,
                "docs/architecture/07-lessons.md": SEAMS_07,
                "acceptance/joined.tsv": f"02.1\t{'0' * 40}\n",
                ".gitignore": "/crates/learner/src/bin/learner/\n",
                COMMANDS: "pub fn profile_list() {}\npub fn pad_enter(rect: Rect) {}\n",
                "src-tauri/build.rs": "fn pad_enter(rect: Rect, gestures: bool) {}\n",
                "crates/graph/src/lib.rs": "pub fn pad_enter(rect: Rect, gestures: bool) {}\n",
                PROGRAM: 'fn main() {\n    let _ = "replay";\n}\n',
                "crates/learner/src/bin/learner/main.rs": LEARNER_TOOL,
                seams.BINDINGS: GENERATED,
            },
            lambda root: seams.check(root, {"03.1", "02.3", "07.1"}),
        ),
        (
            "docs/orchestration/work-list.md:70: seams: `03.1` builds `pad_enter`, and the text gives it the arguments "
            "`rect`, `gestures`, in that order, which do not stand in that order among the names of the parameters of "
            "`src-tauri/src/commands.rs` line 2: `rect`",
            "docs/orchestration/work-list.md:80: seams: `02.3` builds `learner captures`, and "
            "`crates/learner/src/bin/learner.rs`, the root file of the program `learner`, holds no plain string literal",
        ),
    ),
    Case(
        "seams: a unit in flight that builds a developer tool and no command of the core, read from a repository",
        lambda: sources_holding(
            {
                "docs/orchestration/work-list.md": SEAMS_LIST,
                "docs/architecture/02-learner.md": SEAMS_02,
                PROGRAM: 'fn main() {\n    let _ = "replay";\n}\n',
            },
            lambda root: seams.check(root, {"02.3"}),
        ),
        (
            "docs/orchestration/work-list.md:80: seams: `02.3` builds `learner captures`, and "
            "`crates/learner/src/bin/learner.rs`, the root file of the program `learner`, holds no plain string literal "
            "`\"captures\"` outside its comments, which is how the program writes out the word of each of its "
            "sub-commands for this check: of one word in small letters it holds `replay`",
        ),
    ),
    Case(
        "seams: a unit in flight that builds only an event, read from a repository",
        lambda: sources_holding(
            {
                "docs/orchestration/work-list.md": SEAMS_LIST,
                "docs/architecture/07-lessons.md": SEAMS_07,
                seams.BINDINGS: GENERATED.replace("lesson:step", "lesson:busy"),
            },
            lambda root: seams.check(root, {"07.1"}),
        ),
        (
            "docs/orchestration/work-list.md:85: seams: `07.1` builds `lesson:step`, and `app/src/lib/bindings.ts`, the "
            "types generated from the Rust code, holds no string literal `\"lesson:step\"` outside its comments, as it "
            "would where the interface collects the event: of an event's form it holds `lesson:busy`",
        ),
    ),
    Case("seams: nothing to read", lambda: with_nothing(seams.check)),
    # An error inside the gate.
    Case(
        "errors: an exception raised in one of the gate's files",
        lambda: described("raise RuntimeError('a fault\\nof two lines')"),
        ("RuntimeError: a fault of two lines, raised at tools/gate/kept_out.py, line 1",),
    ),
    Case(
        "errors: an exception raised in a module of Python's, called from one of the gate's files",
        lambda: described("json.loads('{')"),
        (", called from tools/gate/kept_out.py, line 1",),
    ),
    Case("errors: nothing raised", lambda: described("pass")),
    Case(
        "errors: a Python older than the gate needs",
        lambda: started_on((3, 9, 6)),
        (":2: trial: gate: no verdict is given: the gate needs Python 3.11 or later, which reads TOML with `tomllib`, and this is Python 3.9.6",),
    ),
    Case("errors: a Python that the gate can run on", lambda: started_on(None)),
    Case(
        "network: nothing to read",
        lambda: with_nothing(network.check),
        (
            "the file is missing",
            "the workspace's dependencies could not be read",
            "what Cargo resolves for aarch64-apple-darwin could not be read",
        ),
    ),
    # The acceptance tests: what one more read of the repairs showed.
    Case(
        "tests: a result with a number too long to be read",
        lambda: listed_as(
            TWO + BY_HAND_TWO,
            later={"harness/02.14/s002.json": result().replace("{}", '{"rate": ' + "9" * 5000 + "}")},
        ),
        ("a result is a JSON file",),
    ),
    Case(
        "tests: a unit's folder that is itself a link",
        lambda: tried(links={"03.9": "02.14"}),
        ("nothing under `acceptance/` is a link",),
    ),
    Case(
        "tests: two tests of one name in one file, of which only the second would be run",
        lambda: tried({"02.14/tool/test_replay.py": tool_test(("test_s001_same_state", False), ("test_s001_same_state", True))}),
        ("`test_s001_same_state` names two tests of this file",),
    ),
    Case(
        "tests: a reason for passing on empty code that reads as a mark",
        lambda: listed_as(STATEMENTS.replace("- test", "- test, passes on empty code: nothing runs at all, slow or not")),
        ("the reason for passing on empty code holds `, slow` or `, waits for`",),
    ),
    # What the gate says at a terminal.
    Case(
        "terminal: each part as it begins, then the time it took and the verdict in words",
        lambda: watched(True, 1, failures=3, parts=("the documents", "the network")),
        (
            "wrote 'gate: the documents\\n'",
            "wrote 'gate: the network\\n'",
            "wrote 'gate: failed in 1 minute 5 seconds: 3 things do not hold\\n'",
        ),
    ),
    Case(
        "terminal: nothing is written where standard error is no terminal",
        lambda: watched(False, 1, failures=3, parts=("the documents", "the network")),
    ),
    Case(
        "terminal: a run that passes, in seconds to a tenth",
        lambda: watched(True, 0, failures=0, seconds=4.24),
        ("wrote 'gate: passed in 4.2 seconds: everything holds\\n'",),
    ),
    Case(
        "terminal: a run that fails on one thing, in minutes and seconds",
        lambda: watched(True, 1, failures=1, seconds=856.4),
        ("wrote 'gate: failed in 14 minutes 16 seconds: 1 thing does not hold\\n'",),
    ),
    Case(
        "terminal: a run that gives no verdict, a few hundredths short of a minute",
        lambda: watched(True, 2, seconds=59.97),
        ("wrote 'gate: no verdict is given, after 1 minute 0 seconds, for the reason above\\n'",),
    ),
    Case(
        "terminal: a command that does no work, as `--checks`, ends with nothing more",
        lambda: watched(True, 0, begun=False),
    ),
    Case(
        "times: the seconds of each part, as the file holds them and `--times` prints them",
        timed,
        (
            'holds {"self-test": 0.62, "checks": {"documents": 0.04, "rust": 61.26}, "tests": {"00.b": {"rust": 41.2}}}',
            "wrote 'gate: time: self-test: 0.6'",
            "wrote 'gate: time: documents: 0.0'",
            "wrote 'gate: time: rust: 61.3'",
            "wrote 'gate: time: 00.b rust: 41.2'",
        ),
    ),
    Case(
        "times: the file names the unit that a run of one unit was of",
        lambda: [Failure("trial", "", 0, f"holds {json.dumps(alone_timed())}")],
        ('holds {"unit": "06.6", "self-test": 0.0, "checks": {}, "tests": {}}',),
    ),
    Case(
        "terminal: each folder of tests is told with its unit's name as it is run",
        lambda: tried(OTHER_UNIT, told=True),
        ("told 'the acceptance tests of 02.14 under tool/'", "told 'the acceptance tests of 03.9 under tool/'"),
    ),
    Case(
        "terminal: a folder whose slow tests are run says so",
        lambda: tried(SLOW_TWO, slow=True, told=True, leaves="tools/gate/results/02.14/s002.json"),
        ("told 'the acceptance tests of 02.14 under tool/, the slow ones among them'",),
    ),
    Case(
        "terminal: a folder whose slow tests are left out does not name them",
        lambda: tried(SLOW_TWO, later_committed=True, results={"02.14/s002.json": result()}, told=True),
        ("told 'the acceptance tests of 02.14 under tool/'",),
    ),
    Case(
        "tests: a test that prints what is no text",
        lambda: tried(
            {
                "02.14/tool/test_replay.py": "import os\n"
                + tool_test(("test_s001_same_state", True)).replace("self.assertTrue(True)", 'self.assertTrue(os.write(1, b"\\xff\\xfe"))')
            }
        ),
    ),
]


def run() -> list[str]:
    """Runs every case and returns a line for each that did not hold."""
    problems: list[str] = []
    # Many trials start a process or two, so they are run several at a time. Each works in
    # a folder of its own, and what is reported keeps the order of the cases. They run the
    # files of a `tool/` folder at the bound that a trial sets, whatever bound the gate was
    # given, which reaches the folders of the tree only.
    given = os.environ.pop(tool_tests.JOBS, None)
    try:
        with ThreadPoolExecutor(max_workers=8) as pool:
            returned = list(pool.map(lambda case: case.run(), CASES))
    finally:
        if given is not None:
            os.environ[tool_tests.JOBS] = given
    for case, found in zip(CASES, returned, strict=True):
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
