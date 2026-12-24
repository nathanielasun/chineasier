"""The gate's check of the tools of each language: `rust`, `web`, `pipeline` and `speech`.

For each language the gate runs its formatter, its linter, its type checker and its tests,
as the commands that `commands()` lists in the order they are run, and reads what each
tool prints into failures, with the file and the line where the tool gives them.

Nothing is installed here and the network is unused. Every cargo command but the
formatter is run `--locked --offline`, every uv command `--offline --no-sync`, and pnpm
runs only what is installed. The environment that the commands are given says the same to
each tool once more, and stops two of them from fetching a version of themselves: rustup,
the toolchain that `rust-toolchain.toml` pins, and pnpm, the release that `packageManager`
names. Where the dependencies have not been installed, `ready` says what is missing, and
the gate gives no verdict: `python3 tools/setup` installs them.

The workspace's own tests are run without the packages of the acceptance tests, which
`units.py` runs, and so are the linter and the formatter: those packages are the test
writer's, and the gate holds them to `acceptance/README.md` alone.

Two more checks of `rust` follow clippy. Every package of the workspace is one of the
program's, which the formatter is given by name, or an acceptance package. And every Rust
file of the program's packages is compiled by some target of the workspace: a file that no
`mod` declares is read neither by clippy nor by the tests, and would pass whatever it held.

Of the other languages, a file that git tracks and that no tool reads fails as well, once
the commands have run (`check_unread`). mypy reads the folders that `files` of `[tool.mypy]`
names in each package's `pyproject.toml`, and `exclude` there, which takes files away from
mypy by patterns that the gate does not follow, fails on that file; pytest collects a file
named as a test only under `testpaths` of `[tool.pytest.ini_options]`, and its report says
which of them it ran; svelte-check reads what `include` of `app/tsconfig.json` names, and
vitest runs what its report says it ran.
A `.py` file of a package that mypy does not read fails, as does a file named as a test
that pytest does not collect; and a `.ts`, `.js` or `.svelte` file of `app/` that
svelte-check does not read, as does a file named as a test that vitest did not run.

Since the gate reads those settings from each package's `pyproject.toml`, that file is
their one home: a file that mypy, pytest or ruff can read in its place, such as a
`mypy.ini` or a `ruff.toml`, fails by its name wherever it is in the repository, among the
files that git tracks or would track (`check_settings`). It fails on the check of the
package whose folder holds it, and outside both packages on the check `python`.
"""

from __future__ import annotations

import json
import os
import re
import fnmatch
import shlex
import shutil
import subprocess
import time
import tomllib
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree

from documents import Failure

# The Rust packages of the program, which the formatter is given one by one: it has no way
# to leave the packages of the acceptance tests out but naming the others. A package of
# the workspace that is neither one of these nor an acceptance package fails the gate,
# so that none goes unformatted.
PROGRAM_CRATES = ("chineasier", "contracts", "graph", "learner", "lesson", "ink", "trackpad")
ACCEPTANCE_CRATES = "acceptance-*"
PYTHON_PACKAGES = ("pipeline", "speech")
# What runs a tool in the environment of the Python package in whose folder it is started,
# with nothing fetched and nothing installed. `seams.py` starts the pipeline's Python with it.
UV = ("uv", "run", "--offline", "--no-sync")
# Where vitest leaves its report, inside `app/`, and pytest its report in JUnit's XML,
# inside each Python package. Git ignores both folders: `app/.vitest/` by its name, and
# `.pytest_cache/`, pytest's own folder, wherever it is.
VITEST_REPORT = ".vitest/gate.json"
PYTEST_REPORT = ".pytest_cache/gate.xml"
REPORTS = {"vitest": VITEST_REPORT, "pytest": PYTEST_REPORT}
# The file where a failure is put when the tool names none.
MANIFESTS = {
    "rust": "Cargo.toml",
    "web": "app/package.json",
    "pipeline": "pipeline/pyproject.toml",
    "speech": "speech/pyproject.toml",
}
# A tool that runs for longer than this is stopped, and its check fails.
TIME_LIMIT = 60 * 60
SETUP = "python3 tools/setup"


@dataclass(frozen=True)
class Command:
    check: str  # "rust", "web", "pipeline" or "speech"
    words: tuple[str, ...]  # the command, word by word
    folder: str  # where it is run, from the top of the tree; "" is the top

    def __str__(self) -> str:
        """The command as `--checks` prints it, to be run from the top of the tree."""
        shown = shlex.join(self.words)
        return f"{self.check}: cd {self.folder} && {shown}" if self.folder else f"{self.check}: {shown}"


def commands() -> list[Command]:
    """What `--checks` prints, in the order run."""
    offline = ("--locked", "--offline")
    named = tuple(word for crate in PROGRAM_CRATES for word in ("--package", crate))
    program = ("--workspace", "--exclude", ACCEPTANCE_CRATES)
    found = [
        Command("rust", ("cargo", "fmt", "--check", *named), ""),
        Command(
            "rust",
            ("cargo", "clippy", *program, "--all-targets", *offline, "--message-format=json", "--", "-D", "warnings"),
            "",
        ),
        Command("rust", ("cargo", "test", *program, "--no-fail-fast", *offline), ""),
        Command("rust", ("cargo", "run", *offline, "--package", "chineasier", "--bin", "bindings", "--", "--check"), ""),
        Command("web", ("pnpm", "exec", "prettier", "--check", "."), "app"),
        Command("web", ("pnpm", "exec", "eslint", "--max-warnings=0", "--format=json", "."), "app"),
        Command("web", ("pnpm", "exec", "svelte-kit", "sync"), "app"),
        Command(
            "web",
            ("pnpm", "exec", "svelte-check", "--tsconfig", "./tsconfig.json", "--output", "machine", "--fail-on-warnings"),
            "app",
        ),
        Command("web", ("pnpm", "exec", "vitest", "run", "--reporter=json", f"--outputFile={VITEST_REPORT}"), "app"),
    ]
    # pytest leaves a report of every test it ran, which `check_unread` holds the files of
    # tests against; and it runs what it collected even where a file of tests cannot be
    # collected, so that the report names every file that it could.
    pytest = ("pytest", "--tb=line", "-q", "-p", "no:cacheprovider", "--continue-on-collection-errors")
    for package in PYTHON_PACKAGES:
        found += [
            Command(package, (*UV, "ruff", "format", "--check", "."), package),
            Command(package, (*UV, "ruff", "check", "--output-format=concise", "."), package),
            Command(package, (*UV, "mypy"), package),
            Command(package, (*UV, *pytest, f"--junitxml={PYTEST_REPORT}"), package),
        ]
    return found


# Git's variables of place. Git sets them for a hook, and in a linked working copy they point
# at the real repository, so that a git command given them acts there, whatever folder it is
# run in: a trial's `git commit` would write onto the branch that is checked out. Every git
# command that the gate starts is given an environment without them, and so is every tool.
GIT_PLACE = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_NAMESPACE",
    "GIT_PREFIX",
)


def git_environment() -> dict[str, str]:
    """This process's environment without git's variables of place (`GIT_PLACE`): a git
    command given it acts on the folder it is run in."""
    return {key: value for key, value in os.environ.items() if key not in GIT_PLACE}


def offline_environment() -> dict[str, str]:
    """The environment of every tool the gate runs: no network, no fetching, no colour, and
    none of git's variables of place."""
    environment = git_environment()
    # A Python environment that is active where the gate is started is not the package's.
    environment.pop("VIRTUAL_ENV", None)
    environment.pop("FORCE_COLOR", None)
    environment.update(
        {
            "CARGO_NET_OFFLINE": "true",
            "CARGO_TERM_COLOR": "never",
            "RUSTUP_AUTO_INSTALL": "0",
            "UV_OFFLINE": "1",
            "UV_PYTHON_DOWNLOADS": "never",
            "npm_config_offline": "true",
            "npm_config_manage_package_manager_versions": "false",
            "NO_COLOR": "1",
        }
    )
    return environment


# ---------------------------------------------------------------------------------------
# Whether everything is installed
# ---------------------------------------------------------------------------------------

# What each place must hold once `tools/setup` has run.
INSTALLED = {
    "app": [f"app/node_modules/.bin/{tool}" for tool in ("prettier", "eslint", "svelte-kit", "svelte-check", "vitest")],
    **{
        package: [f"{package}/.venv/bin/{tool}" for tool in ("python", "ruff", "mypy", "pytest")]
        for package in PYTHON_PACKAGES
    },
}


def ready(root: Path) -> str | None:
    """Nothing when all is installed, else the reason."""
    missing: list[str] = []
    for tool in ("cargo", "pnpm", "uv"):
        if shutil.which(tool) is None:
            missing.append(f"`{tool}` is not on the path")
    if not missing:
        environment = offline_environment()
        if run_quietly(["cargo", "--version"], root, environment) != 0:
            missing.append("the Rust toolchain that `rust-toolchain.toml` pins is not installed")
        elif run_quietly(["cargo", "metadata", "--locked", "--offline", "--format-version", "1"], root, environment) != 0:
            missing.append("the crates that `Cargo.lock` names have not been fetched")
    for place, paths in INSTALLED.items():
        if not all((root / path).exists() for path in paths):
            missing.append(f"the packages of `{place}/` are not installed")
    if not missing:
        return None
    return (
        "the dependencies are not installed: "
        + "; ".join(missing)
        + f". `{SETUP}` installs them from the lock files, and `{SETUP} --offline` from the tools' caches."
    )


def run_quietly(words: list[str], root: Path, environment: dict[str, str]) -> int:
    try:
        done = subprocess.run(words, cwd=root, env=environment, capture_output=True, check=False, timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return -1
    return done.returncode


# ---------------------------------------------------------------------------------------
# Running the commands
# ---------------------------------------------------------------------------------------


@dataclass(frozen=True)
class Ran:
    """What one command left: its status and what it printed."""

    command: Command
    status: int
    out: str
    err: str


# The seconds that the commands of each language took in the last run of `check`, by the
# language's name, which the gate keeps among the times of its parts (`progress.py`).
seconds: dict[str, float] = {}


def check(root: Path) -> list[Failure]:
    """Runs the commands, and keeps the seconds of each language's in `seconds`."""
    by_check: dict[str, list[Command]] = {}
    for command in commands():
        by_check.setdefault(command.check, []).append(command)
    seconds.clear()

    def timed(name: str) -> list[Failure]:
        started = time.monotonic()
        found = check_one(root, name, by_check[name])
        seconds[name] = round(time.monotonic() - started, 3)
        return found

    # The four languages are run at once, and the commands of each one after another.
    with ThreadPoolExecutor(max_workers=len(by_check)) as pool:
        found = list(pool.map(timed, by_check))
    failures = [failure for failures in found for failure in failures]
    return failures + check_unread(root) + check_skipped(root) + check_settings(root)


def check_one(root: Path, name: str, listed: list[Command]) -> list[Failure]:
    failures: list[Failure] = []
    environment = offline_environment()
    for command in listed:
        # A report that an earlier run left is not this run's.
        report = REPORTS.get(tool_of(command))
        if report is not None:
            (root / command.folder / report).unlink(missing_ok=True)
        try:
            done = subprocess.run(
                command.words,
                cwd=root / command.folder,
                env=environment,
                capture_output=True,
                text=True,
                errors="replace",
                check=False,
                timeout=TIME_LIMIT,
            )
        except FileNotFoundError:
            failures.append(failed(command, f"`{command.words[0]}` is not installed"))
            continue
        except subprocess.TimeoutExpired:
            failures.append(failed(command, f"it did not end within {TIME_LIMIT // 60} minutes"))
            continue
        ran = Ran(command, done.returncode, done.stdout, done.stderr)
        failures += read(root, ran)
        if tool_of(command) == "clippy" and ran.status == 0:
            failures += check_rust_files(root, ran.out, environment)
    return failures


def failed(command: Command, why: str) -> Failure:
    return Failure(command.check, MANIFESTS[command.check], 0, f"`{shlex.join(command.words)}` failed: {why}")


def tool_of(command: Command) -> str:
    """The tool that a command runs, by the name that `READERS` gives it."""
    words = command.words
    if words[0] == "cargo":
        return "bindings" if "bindings" in words else words[1]
    if words[0] == "pnpm" and "exec" in words:
        return words[words.index("exec") + 1]
    if words[0] == "uv" and "--no-sync" in words:
        rest = words[words.index("--no-sync") + 1 :]
        return " ".join(rest[:2]) if rest[0] == "ruff" else rest[0]
    return words[0]


def read(root: Path, ran: Ran) -> list[Failure]:
    """The failures in what one command printed. A command that failed and named nothing
    the gate can read fails on its manifest, with the last line it printed."""
    if ran.status == 0:
        return []
    command = ran.command
    base = root / command.folder
    reader = READERS.get(tool_of(command))
    found: list[Failure] = []
    seen: set[tuple[str, int, str]] = set()
    for path, line, message in reader(ran, root) if reader is not None else ():
        place = relative(root, base, path)
        key = (place, line, message)
        if key not in seen:
            seen.add(key)
            found.append(Failure(command.check, place, line, message))
    if not found:
        printed = (ran.err.strip() or ran.out.strip() or "it printed nothing").splitlines()[-1]
        found.append(failed(command, f"status {ran.status}: {printed}"))
    return found


def relative(root: Path, base: Path, path: str) -> str:
    """A path that a tool printed, from the top of the tree."""
    if path.startswith("file://"):
        path = path[len("file://") :]
    given = Path(path)
    whole = given if given.is_absolute() else base / given
    try:
        return Path(os.path.normpath(whole)).relative_to(root.resolve()).as_posix()
    except ValueError:
        try:
            return Path(os.path.normpath(whole)).relative_to(root).as_posix()
        except ValueError:
            return path


# ---------------------------------------------------------------------------------------
# What each tool prints. Each reader gives the path, the line and a message for each fault.
# ---------------------------------------------------------------------------------------

RUSTFMT = re.compile(r"^Diff in (.+?)(?::(\d+):| at line (\d+):)", re.M)


def read_rustfmt(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    for match in RUSTFMT.finditer(ran.out + "\n" + ran.err):
        yield match.group(1), int(match.group(2) or match.group(3)), "rustfmt would change this file"


def read_clippy(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    for line in ran.out.splitlines():
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(message, dict) or message.get("reason") != "compiler-message":
            continue
        told = message.get("message") or {}
        if told.get("level") not in ("error", "warning"):
            continue
        spans = [span for span in told.get("spans") or [] if span.get("is_primary")]
        code = (told.get("code") or {}).get("code")
        text = told.get("message", "")
        for span in spans[:1]:
            yield span["file_name"], int(span.get("line_start") or 0), f"{text} ({code})" if code else text
    yield from read_rustc_errors(ran.err)


RUSTC_ERROR = re.compile(r"^(?:error|warning)(?:\[\w+\])?: (.+)\n\s*--> (.+?):(\d+):\d+", re.M)


def read_rustc_errors(text: str) -> Iterable[tuple[str, int, str]]:
    for match in RUSTC_ERROR.finditer(text):
        yield match.group(2), int(match.group(3)), match.group(1)


CARGO_FAILED = re.compile(r"^test (\S+)(?: - should panic)? \.\.\. FAILED", re.M)
PANIC = re.compile(r"^thread '([^']+)'(?: \(\d+\))? panicked at (.+?):(\d+):\d+:\n(.*)", re.M)


def read_cargo_test(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    printed = ran.out + "\n" + ran.err
    panics = {match.group(1): match for match in PANIC.finditer(printed)}
    for match in CARGO_FAILED.finditer(printed):
        name = match.group(1)
        panic = panics.get(name)
        if panic is not None:
            yield panic.group(2), int(panic.group(3)), f"the test `{name}` fails: {panic.group(4).strip()}"
        else:
            yield MANIFESTS["rust"], 0, f"the test `{name}` fails"
    yield from read_rustc_errors(ran.err)


def read_bindings(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    for line in (ran.err + "\n" + ran.out).splitlines():
        if line.startswith("bindings: "):
            yield "app/src/lib/bindings.ts", 0, line[len("bindings: ") :]
    yield from read_rustc_errors(ran.err)


PRETTIER_WARN = re.compile(r"^\[warn\] (?!Code style issues)(.+)$", re.M)
PRETTIER_ERROR = re.compile(r"^\[error\] (.+?): (.+?)(?: \((\d+):\d+\))?$", re.M)


def read_prettier(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    printed = ran.out + "\n" + ran.err
    for match in PRETTIER_WARN.finditer(printed):
        yield match.group(1).strip(), 0, "prettier would change this file"
    for match in PRETTIER_ERROR.finditer(printed):
        yield match.group(1), int(match.group(3) or 0), match.group(2)


def read_eslint(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    try:
        files = json.loads(ran.out)
    except json.JSONDecodeError:
        return
    for file in files if isinstance(files, list) else []:
        for message in file.get("messages") or []:
            rule = message.get("ruleId")
            text = message.get("message", "")
            yield file.get("filePath", ""), int(message.get("line") or 0), f"{text} ({rule})" if rule else text


SVELTE_CHECK = re.compile(r'^\d+ (ERROR|WARNING) "(.+?)" (\d+):\d+ "(.*)"$', re.M)


def read_svelte_check(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    for match in SVELTE_CHECK.finditer(ran.out):
        yield match.group(2), int(match.group(3)), match.group(4).replace('\\"', '"')


def read_vitest(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    report = root / ran.command.folder / VITEST_REPORT
    try:
        results = json.loads(report.read_text())["testResults"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError):
        return
    for file in results:
        name = file.get("name", "")
        failing = [test for test in file.get("assertionResults") or [] if test.get("status") == "failed"]
        for test in failing:
            told = "\n".join(test.get("failureMessages") or [])
            where = re.search(re.escape(name) + r":(\d+):\d+", told)
            line = int(where.group(1)) if where else int((test.get("location") or {}).get("line") or 0)
            first = told.strip().splitlines()[0] if told.strip() else "it fails"
            yield name, line, f"the test `{test.get('title', '')}` fails: {first}"
        if file.get("status") == "failed" and not failing:
            yield name, 0, (file.get("message") or "the file of tests could not be run").strip().splitlines()[0]


RUFF_FORMAT = re.compile(r"^(?:Would reformat: (.+)|\s*--> (.+?):(\d+):\d+)$", re.M)


def read_ruff_format(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    for match in RUFF_FORMAT.finditer(ran.out + "\n" + ran.err):
        path = match.group(1) or match.group(2)
        yield path.strip(), int(match.group(3) or 0), "ruff would format this file"


PATH_LINE = re.compile(r"^(\S.*?\.pyi?):(\d+):(?:\d+:)? (.+)$", re.M)


def read_ruff_check(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    for match in PATH_LINE.finditer(ran.out):
        yield match.group(1), int(match.group(2)), match.group(3)


def read_mypy(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    for match in PATH_LINE.finditer(ran.out):
        if match.group(3).startswith("error:"):
            yield match.group(1), int(match.group(2)), match.group(3)[len("error:") :].strip()


PYTEST_SUMMARY = re.compile(r"^(?:FAILED|ERROR) (\S+?\.py)(?:::(\S+))?(?: - (.*))?$", re.M)


def read_pytest(ran: Ran, root: Path) -> Iterable[tuple[str, int, str]]:
    found = False
    for match in PATH_LINE.finditer(ran.out):
        found = True
        yield match.group(1), int(match.group(2)), match.group(3)
    if not found:
        for match in PYTEST_SUMMARY.finditer(ran.out):
            what = f"the test `{match.group(2)}`" if match.group(2) else "the file"
            yield match.group(1), 0, f"{what} fails: {match.group(3) or ''}".rstrip(": ")
    if ran.status == 5:
        yield ".", 0, "pytest collected no test"


# The reader of each tool, by the name that `tool_of` gives it. `svelte-kit sync` has none:
# it fails only where its files cannot be written.
READERS: dict[str, Callable[[Ran, Path], Iterable[tuple[str, int, str]]]] = {
    "fmt": read_rustfmt,
    "clippy": read_clippy,
    "test": read_cargo_test,
    "bindings": read_bindings,
    "prettier": read_prettier,
    "eslint": read_eslint,
    "svelte-check": read_svelte_check,
    "vitest": read_vitest,
    "ruff format": read_ruff_format,
    "ruff check": read_ruff_check,
    "mypy": read_mypy,
    "pytest": read_pytest,
}


# ---------------------------------------------------------------------------------------
# Rust: the packages that the formatter names, and the files that no crate compiles
# ---------------------------------------------------------------------------------------


def workspace(root: Path, environment: dict[str, str]) -> list[dict[str, object]] | None:
    """The workspace's own packages, as `cargo metadata` reads them."""
    words = ["cargo", "metadata", "--no-deps", "--locked", "--offline", "--format-version", "1"]
    done = subprocess.run(words, cwd=root, env=environment, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        return None
    try:
        packages = json.loads(done.stdout)["packages"]
    except (json.JSONDecodeError, KeyError):
        return None
    return packages if isinstance(packages, list) else None


def is_acceptance(name: str) -> bool:
    return name.startswith(ACCEPTANCE_CRATES.rstrip("*"))


def check_rust_files(root: Path, printed: str, environment: dict[str, str]) -> list[Failure]:
    """Every package of the workspace is the program's and named to the formatter, or is
    an acceptance package; and every Rust file of the program's packages is compiled.

    A Rust file that no target of the workspace compiles is read neither by clippy nor by
    the tests, so the gate would pass whatever it holds. What each target compiles is read
    from the dependency files that the compiler leaves beside what clippy built, as
    clippy's own messages name them.
    """
    packages = workspace(root, environment)
    if packages is None:
        return [Failure("rust", MANIFESTS["rust"], 0, "the workspace's packages could not be read")]
    return check_named([str(package["name"]) for package in packages]) + check_built(root, packages, printed)


def check_built(root: Path, packages: list[dict[str, object]], printed: str) -> list[Failure]:
    """Every Rust file of the program's packages is compiled by some target, as the
    dependency files beside what clippy built for the workspace's packages say. `packages`
    is what `cargo metadata --no-deps` gives for them, and `printed` what clippy printed.

    Where no dependency file is found beside anything that clippy built, the gate cannot
    tell which files are compiled, and that fails: it would otherwise pass every file."""
    members = {str(package["id"]) for package in packages}
    compiled: set[str] = set()
    found = False
    for built in artifacts(printed, members):
        sources = dependencies_of(built)
        if sources is not None:
            found = True
            compiled |= sources
    if not found:
        message = (
            "no dependency file was found beside what clippy built for the workspace, so the gate cannot tell "
            "which Rust files a target compiles"
        )
        return [Failure("rust", MANIFESTS["rust"], 0, message)]
    top = root.resolve()
    folders = [
        Path(str(package["manifest_path"])).resolve().parent.relative_to(top).as_posix()
        for package in packages
        if not is_acceptance(str(package["name"]))
    ]
    listed = [path for path in files_of(root, folders) if path.endswith(".rs")]
    return check_compiled(listed, {relative(root, root, path) for path in compiled})


def artifacts(printed: str, members: set[str]) -> list[Path]:
    """What clippy built for the packages of `members`, as the `compiler-artifact` messages
    of `--message-format=json` name it. A message is printed for what was built before
    as well, as `fresh`."""
    found: list[Path] = []
    for line in printed.splitlines():
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(message, dict) and message.get("reason") == "compiler-artifact":
            if message.get("package_id") in members:
                found += [Path(str(name)) for name in message.get("filenames") or []]
    return found


def check_named(names: list[str]) -> list[Failure]:
    return [
        Failure(
            "rust",
            MANIFESTS["rust"],
            0,
            f"the package `{name}` is neither one of the program's, which tools/gate/toolchain.py names "
            "to the formatter, nor an acceptance package",
        )
        for name in names
        if name not in PROGRAM_CRATES and not is_acceptance(name)
    ]


def check_compiled(files: list[str], compiled: set[str]) -> list[Failure]:
    return [
        Failure(
            "rust",
            path,
            0,
            "no target of the workspace compiles this file, so neither clippy nor the tests read it: "
            "a module is declared with `mod`",
        )
        for path in sorted(files)
        if path not in compiled
    ]


def dependencies_of(built: Path) -> set[str] | None:
    """The source files that the compiler read for one thing it built, from its `.d` file,
    or nothing where no such file is found or it cannot be read.

    The file is beside what was built, under the same name: `libgraph-<hash>.rmeta` has
    `graph-<hash>.d`. A build script, which Cargo copies to `build-script-build`, has
    `build_script_build-<hash>.d` in the same folder.
    """
    stem = built.name.split(".", 1)[0]
    names = [f"{stem}.d", f"{stem.removeprefix('lib')}.d"]
    if stem == "build-script-build":
        names += sorted(path.name for path in built.parent.glob("build_script_build-*.d"))
    for name in names:
        made = built.parent / name
        if made.is_file():
            try:
                text = made.read_text(errors="replace")
            except OSError:
                return None
            return sources_in(text)
    return None


def sources_in(text: str) -> set[str]:
    """The Rust files that a `.d` file names: each line is a target, a colon and a space,
    and the files it was made from, with a space in a name escaped by a backslash."""
    found: set[str] = set()
    for line in text.replace("\\\n", " ").splitlines():
        _, colon, rest = line.partition(": ")
        if not colon:
            continue
        for word in re.split(r"(?<!\\) ", rest.strip()):
            if word.endswith(".rs"):
                found.add(word.replace("\\ ", " "))
    return found


def files_of(root: Path, folders: list[str]) -> list[str]:
    """The files under the folders that git tracks or would track: what it ignores is left out."""
    if not folders:
        return []
    words = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", *folders]
    done = subprocess.run(words, cwd=root, env=git_environment(), capture_output=True, check=False)
    if done.returncode != 0:
        return []
    return sorted({path for path in done.stdout.decode(errors="replace").split("\0") if path})


# ---------------------------------------------------------------------------------------
# The files that no tool reads
# ---------------------------------------------------------------------------------------

# How pytest names a file of tests where `python_files` does not say, and how vitest does.
PYTEST_FILES = ("test_*.py", "*_test.py")
VITEST_FILE = re.compile(r"\.(?:test|spec)\.[cm]?[jt]sx?$")
# The files of `app/` that svelte-check reads, by their extensions.
WEB_SOURCES = (".ts", ".js", ".svelte")
TSCONFIG = "app/tsconfig.json"


def check_unread(root: Path) -> list[Failure]:
    """A failure for each file that git tracks and that no tool of `pipeline`, `speech` or
    `web` reads, as each tool's own configuration has it, and the reports of pytest and of
    vitest of the tests they ran. Run after the commands, since it reads those reports."""
    tracked = tracked_files(root, ["app", *PYTHON_PACKAGES])
    failures: list[Failure] = []
    for package in PYTHON_PACKAGES:
        mine = [path for path in tracked if path.startswith(f"{package}/")]
        pyproject = read_text(root / MANIFESTS[package])
        failures += unread_python(package, pyproject, mine, read_text(root / package / PYTEST_REPORT))
    web = [path for path in tracked if path.startswith("app/")]
    failures += unread_by_svelte_check(read_text(root / TSCONFIG), web)
    failures += unread_by_vitest(root, read_text(root / "app" / VITEST_REPORT), web)
    return failures


def tracked_files(root: Path, folders: list[str]) -> list[str]:
    """The files under the folders that git tracks, from the top of the tree."""
    words = ["git", "ls-files", "-z", "--", *folders]
    done = subprocess.run(words, cwd=root, env=git_environment(), capture_output=True, check=False)
    return sorted(path for path in done.stdout.decode(errors="replace").split("\0") if path)


def read_text(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def words_of(value: object) -> list[str] | None:
    """A setting that is a list of texts, or one text of them parted by commas or spaces, as
    mypy and pytest each read theirs; nothing for a setting of another shape."""
    if isinstance(value, str):
        return [word for word in re.split(r"[\s,]+", value) if word]
    if isinstance(value, list) and all(isinstance(word, str) for word in value):
        return list(value)
    return None


def glob_pattern(pattern: str) -> re.Pattern[str]:
    """A pattern of paths as TypeScript and mypy read one: `**/` stands for any folders,
    `*` for any part of one name and `?` for one character of it."""
    found = ""
    index = 0
    while index < len(pattern):
        if pattern.startswith("**/", index):
            found, index = found + "(?:.*/)?", index + 3
        elif pattern.startswith("**", index):
            found, index = found + ".*", index + 2
        elif pattern[index] == "*":
            found, index = found + "[^/]*", index + 1
        elif pattern[index] == "?":
            found, index = found + "[^/]", index + 1
        else:
            found, index = found + re.escape(pattern[index]), index + 1
    return re.compile(found)


def named(path: str, entry: str) -> bool:
    """`path` is named by `entry` of a list of paths: as the file itself, as a folder that
    holds it, or by a pattern that matches it, both from the same folder."""
    entry = entry.removeprefix("./").rstrip("/")
    if entry in ("", "."):
        return True
    if not any(mark in entry for mark in "*?"):
        return path == entry or path.startswith(f"{entry}/")
    return glob_pattern(entry).fullmatch(path) is not None


def unread_python(package: str, pyproject: str | None, paths: list[str], report: str | None) -> list[Failure]:
    """A failure for each `.py` file of `paths`, those that git tracks in the package, that
    mypy does not read, and for each file named as a test that pytest does not collect: one
    outside the folders that `testpaths` names, as `pyproject` has them, and one under them
    of which `report`, what pytest left at `PYTEST_REPORT`, names no test (`unread_by_pytest`).
    A setting the gate cannot read fails on the manifest, and so does `exclude` of
    `[tool.mypy]`, which takes files away from mypy by patterns that the gate does not
    follow."""
    manifest = MANIFESTS[package]
    try:
        tool = tomllib.loads(pyproject or "").get("tool", {})
    except tomllib.TOMLDecodeError:
        tool = None
    if pyproject is None or not isinstance(tool, dict):
        message = "the file could not be read, so the gate cannot tell which files mypy and pytest read"
        return [Failure(package, manifest, 0, message)]
    mypy = tool.get("mypy", {})
    pytest = tool.get("pytest", {})
    options = pytest.get("ini_options", {}) if isinstance(pytest, dict) else None
    files = words_of(mypy.get("files")) if isinstance(mypy, dict) else None
    testpaths = words_of(options.get("testpaths")) if isinstance(options, dict) else None
    names = words_of(options.get("python_files", list(PYTEST_FILES))) if isinstance(options, dict) else None
    failures: list[Failure] = []
    if files is None:
        message = "`files` of `[tool.mypy]` names no folder, so the gate cannot tell which files mypy reads"
        failures.append(Failure(package, manifest, 0, message))
    if isinstance(mypy, dict) and "exclude" in mypy:
        message = (
            "`exclude` of `[tool.mypy]` takes files away from mypy, and the gate does not follow it, so a file it "
            "leaves out would be type-checked by no tool: mypy reads every file under the folders that `files` names"
        )
        failures.append(Failure(package, manifest, 0, message))
    if testpaths is None or names is None:
        message = (
            "`testpaths` of `[tool.pytest.ini_options]` names no folder, so the gate cannot tell which files pytest "
            "collects"
        )
        failures.append(Failure(package, manifest, 0, message))
    held: list[str] = []
    for path in paths:
        inside = path.removeprefix(f"{package}/")
        if not path.endswith(".py"):
            continue
        if files is not None and not any(named(inside, entry) or named_under(inside, entry) for entry in files):
            shown = ", ".join(f"`{entry}`" for entry in files)
            message = (
                f"mypy does not read this file, and no tool type-checks it: `files` of `[tool.mypy]` in {manifest} "
                f"names {shown}"
            )
            failures.append(Failure(package, path, 0, message))
        test = names is not None and any(fnmatch.fnmatchcase(path.rpartition("/")[2], name) for name in names)
        if not test or testpaths is None:
            continue
        if any(named(inside, entry) for entry in testpaths):
            held.append(path)
            continue
        shown = ", ".join(f"`{entry}`" for entry in testpaths)
        message = (
            f"it is named as a file of tests, and pytest does not collect it, so no test of it is run: `testpaths` "
            f"of `[tool.pytest.ini_options]` in {manifest} names {shown}"
        )
        failures.append(Failure(package, path, 0, message))
    return failures + unread_by_pytest(package, report, held)


def unread_by_pytest(package: str, report: str | None, paths: list[str]) -> list[Failure]:
    """A failure for each file of `paths`, the files named as tests under `testpaths` that
    git tracks in the package, of which `report`, the report in JUnit's XML that pytest
    left, names no test. pytest does not enter a folder that `norecursedirs` names, which by
    default holds `build`, `dist` and every name that begins with a dot, and a file that
    holds no test has none to name. A report that cannot be read fails, where there is such
    a file to look for.

    The report names each test by its module, as the path from the package with dots for
    its slashes and without `.py`, then its classes and its name: `tests/test_cli.py::Help::
    test_short` is `classname="tests.test_cli.Help" name="test_short"`, and a module that
    could not be collected is `classname="" name="tests.test_cli"`. A test is put to the file
    whose module is the longest of those that begin its name, so that the tests of
    `tests/test_cli/test_more.py` are not taken for those of `tests/test_cli.py`."""
    if not paths:
        return []
    try:
        cases = list(ElementTree.fromstring(report or "").iter("testcase"))
    except ElementTree.ParseError:
        message = "pytest left no report that the gate can read, so it cannot tell which files of tests pytest collected"
        return [Failure(package, f"{package}/{PYTEST_REPORT}", 0, message)]
    modules = {path.removeprefix(f"{package}/").removesuffix(".py").replace("/", "."): path for path in paths}
    reported: set[str] = set()
    for case in cases:
        classname, name = case.get("classname") or "", case.get("name") or ""
        parts = (f"{classname}.{name}" if classname else name).split(".")
        for end in range(len(parts), 0, -1):
            module = ".".join(parts[:end])
            if module in modules:
                reported.add(modules[module])
                break
    message = (
        "it is named as a file of tests, and the report that pytest left names no test of it, so none is run: pytest "
        "does not enter a folder that `norecursedirs` names, `build`, `dist` and every name that begins with a dot "
        "among them by default, and a file that holds no test has none to name"
    )
    return [Failure(package, path, 0, message) for path in paths if path not in reported]


# ---------------------------------------------------------------------------------------
# Tests that skip themselves for a fetched file
# ---------------------------------------------------------------------------------------

# The reason with which a test of pytest says that it skipped itself for a fetched file.
NEEDS_DATA = re.compile(r"needs data: (data/[A-Za-z0-9._/-]*)")


class Unfetched(Failure):
    """The failure of a package's own test that skipped itself for a file under `data/` which
    is not there: the one failure that the gate leaves out when it is told `--no-data`."""


def skip_reason(case: ElementTree.Element) -> str | None:
    """The reason with which a case of pytest's report skipped, or nothing where it did not.
    An expected failure is a `skipped` of the type `pytest.xfail`, and is no skip here."""
    for child in case:
        if child.tag == "skipped" and child.get("type") == "pytest.skip":
            return child.get("message") or ""
    return None


def data_needed(reason: str) -> str | None:
    """The file that a skip's reason says is needed, where the reason has the form."""
    match = NEEDS_DATA.fullmatch(reason)
    if match is None or ".." in match.group(1).split("/"):
        return None
    return match.group(1)


def is_there(root: Path, path: str) -> bool:
    """Whether anything is at the path from the top of the tree, a link that leads nowhere
    too."""
    return os.path.lexists(root / path)


def skip_told(there: list[str], missing: list[str]) -> str:
    """What a line says of a skip for these files: for those that are there where there are
    any, else for those that are not."""
    if there:
        return "skipped for a file that is there, " + ", ".join(f"`{path}`" for path in there)
    names = ", ".join(f"`{path}`" for path in missing)
    return (
        f"skipped for a file that is not there, {names}: the gate may be told with `--no-data` that this "
        "tree has nothing fetched"
    )


def check_skipped(root: Path) -> list[Failure]:
    """A failure for each test of a package's own that skipped itself, by the reports that
    pytest left. Run after the commands, as `check_unread` is."""
    return [
        failure
        for package in PYTHON_PACKAGES
        for failure in skipped_in(root, package, read_text(root / package / PYTEST_REPORT))
    ]


def skipped_in(root: Path, package: str, report: str | None) -> list[Failure]:
    """What `check_skipped` finds in one package's report. A report that is not there or
    cannot be read says nothing here: `unread_by_pytest` fails it."""
    try:
        cases = list(ElementTree.fromstring(report or "").iter("testcase"))
    except ElementTree.ParseError:
        return []
    found: dict[tuple[str, str], Failure] = {}  # The cases of one test give one line.
    for case in cases:
        reason = skip_reason(case)
        if reason is None:
            continue
        classname, name = case.get("classname") or "", case.get("name") or ""
        parts = (f"{classname}.{name}" if classname else name).split("[", 1)[0].split(".")
        place = MANIFESTS[package]
        for end in range(len(parts), 0, -1):
            module = f"{package}/{'/'.join(parts[:end])}.py"
            if (root / module).is_file():
                place = module
                break
        what = f"the test `{name.split('[', 1)[0]}`"
        needed = data_needed(reason)
        kind: type[Failure] = Failure
        if needed is None:
            message = (
                f"{what} skipped, and a package's own test may skip only for a file under `data/` that is not "
                f"there, when the gate is given `--no-data`: {' '.join(reason.split())}"
            )
        elif is_there(root, needed):
            message = f"{what} {skip_told([needed], [])}"
        else:
            message = f"{what} {skip_told([], [needed])}"
            kind = Unfetched
        found[place, message] = kind(package, place, 0, message)
    return list(found.values())


def named_under(path: str, entry: str) -> bool:
    """`path` is under a folder that a pattern of mypy's `files` matches: mypy reads a
    folder that a pattern names, and every file under it."""
    if not any(mark in entry for mark in "*?"):
        return False
    parts = path.split("/")
    return any(named("/".join(parts[:end]), entry) for end in range(1, len(parts)))


def unread_by_svelte_check(tsconfig: str | None, paths: list[str]) -> list[Failure]:
    """A failure for each `.ts`, `.js` or `.svelte` file of `paths`, those that git tracks
    in `app/`, that svelte-check does not read: one that neither `include` nor `files` of
    `tsconfig` names, or that `exclude` does. A wildcard names files there and no folder,
    as TypeScript has it, so `*` is the files directly in `app/`."""
    try:
        config = json.loads(tsconfig or "")
    except json.JSONDecodeError:
        config = None
    if not isinstance(config, dict):
        message = "the file could not be read as JSON, so the gate cannot tell which files svelte-check reads"
        return [Failure("web", TSCONFIG, 0, message)]
    include = words_of(config.get("include", [] if "files" in config else ["**/*"]))
    exclude = words_of(config.get("exclude", []))
    files = words_of(config.get("files", []))
    if include is None or exclude is None or files is None:
        message = (
            "`include`, `exclude` or `files` is not a list of paths, so the gate cannot tell which files svelte-check "
            "reads"
        )
        return [Failure("web", TSCONFIG, 0, message)]
    failures: list[Failure] = []
    for path in paths:
        inside = path.removeprefix("app/")
        if not path.endswith(WEB_SOURCES) or inside in [entry.removeprefix("./") for entry in files]:
            continue
        message = f"svelte-check does not read this file, and no tool type-checks it: `include` of {TSCONFIG} names "
        message += ", ".join(f"`{entry}`" for entry in include)
        if not any(named(inside, entry) for entry in include):
            failures.append(Failure("web", path, 0, message))
        elif any(named(inside, entry) for entry in exclude):
            message += ", and `exclude` names " + ", ".join(f"`{entry}`" for entry in exclude)
            failures.append(Failure("web", path, 0, message))
    return failures


def unread_by_vitest(root: Path, report: str | None, paths: list[str]) -> list[Failure]:
    """A failure for each file of `paths`, those that git tracks in `app/`, that is named as
    vitest names a file of tests and that vitest did not run, as the report that it left
    says. A report that cannot be read fails, where there is such a file to look for."""
    tests = [path for path in paths if VITEST_FILE.search(path)]
    if not tests:
        return []
    try:
        ran = {relative(root, root / "app", str(file["name"])) for file in json.loads(report or "")["testResults"]}
    except (json.JSONDecodeError, KeyError, TypeError):
        message = "vitest left no report that the gate can read, so it cannot tell which files of tests vitest ran"
        return [Failure("web", f"app/{VITEST_REPORT}", 0, message)]
    return [
        Failure(
            "web",
            path,
            0,
            "it is named as a file of tests, and vitest did not run it, so no test of it is run: vitest looks under "
            "`dir` and by `include` of `test` in app/vite.config.ts",
        )
        for path in tests
        if path not in ran
    ]


# ---------------------------------------------------------------------------------------
# The one home of the settings of Python's tools
# ---------------------------------------------------------------------------------------

# The names of the files that mypy, pytest or ruff can read in place of the settings of a
# package's `pyproject.toml`, and the tools that read each. Each tool takes one file and
# merges nothing: mypy the first in a folder of `mypy.ini`, `.mypy.ini`, `pyproject.toml`
# and `setup.cfg`; pytest the first of `pytest.toml`, `.pytest.toml`, `pytest.ini`,
# `.pytest.ini`, `pyproject.toml`, `tox.ini` and `setup.cfg`, where a `pytest.toml` or a
# `pytest.ini` wins even when empty; and ruff, for each file, the closest of `.ruff.toml`,
# `ruff.toml` and `pyproject.toml`, so that one in a folder under a package governs the
# files of that folder. The gate reads which files mypy and pytest read from the package's
# `pyproject.toml` (`check_unread`), and would part from the tools if they read another.
SETTINGS = {
    "mypy.ini": "mypy",
    ".mypy.ini": "mypy",
    "setup.cfg": "mypy and pytest",
    "tox.ini": "pytest",
    "pytest.ini": "pytest",
    ".pytest.ini": "pytest",
    "pytest.toml": "pytest",
    ".pytest.toml": "pytest",
    "ruff.toml": "ruff",
    ".ruff.toml": "ruff",
    "pyproject.toml": "mypy, pytest and ruff",
}
# The one home of those settings in each package.
HOMES = tuple(MANIFESTS[package] for package in PYTHON_PACKAGES)
# The check of a file of settings outside both packages: it would govern a tool of Python,
# and not plainly one package's.
PYTHON_CHECK = "python"


def check_settings(root: Path) -> list[Failure]:
    """The files of settings out of place (`settings_elsewhere`) among every file of the
    repository that git tracks or would track."""
    return settings_elsewhere(files_of(root, ["."]))


def settings_elsewhere(paths: list[str]) -> list[Failure]:
    """A failure for each file of `paths`, from the top of the tree, that mypy, pytest or
    ruff can read in place of a package's `pyproject.toml` (`SETTINGS`), wherever it is and
    whatever it holds: the rule is on the name alone. A name is held the same in capitals
    and small letters, as macOS's disk holds it by default. The failure is put on the file,
    under the check of the package whose folder holds it, and under `PYTHON_CHECK` where it
    is outside both packages."""
    names = {name.casefold(): name for name in SETTINGS}
    failures: list[Failure] = []
    for path in paths:
        name = path.rpartition("/")[2]
        known = names.get(name.casefold())
        if known is None or path in HOMES:
            continue
        package = next((package for package in PYTHON_PACKAGES if path.startswith(f"{package}/")), None)
        home = f"`{MANIFESTS[package]}`" if package is not None else " or ".join(f"`{home}`" for home in HOMES)
        message = f"{SETTINGS[known]} can read a file of this name in place of the settings in {home}"
        if name != known:
            message += (
                f", as `{known}`, on a disk that does not tell capitals from small letters, as macOS's by default "
                "does not"
            )
        message += (
            ": the settings of mypy, of pytest and of ruff have one home in each package, its `pyproject.toml`, "
            "which the gate reads to tell which files the tools read, so a file of this name fails wherever it is "
            "and whatever it holds"
        )
        failures.append(Failure(package or PYTHON_CHECK, path, 0, message))
    return failures
