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
"""

from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from documents import Failure

# The Rust packages of the program, which the formatter is given one by one: it has no way
# to leave the packages of the acceptance tests out but naming the others. A package of
# the workspace that is neither one of these nor an acceptance package fails the gate,
# so that none goes unformatted.
PROGRAM_CRATES = ("chineasier", "contracts", "graph", "learner", "lesson", "ink", "trackpad")
ACCEPTANCE_CRATES = "acceptance-*"
PYTHON_PACKAGES = ("pipeline", "speech")
# Where vitest leaves its report, inside `app/`. Git ignores the folder.
VITEST_REPORT = ".vitest/gate.json"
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
    uv = ("uv", "run", "--offline", "--no-sync")
    for package in PYTHON_PACKAGES:
        found += [
            Command(package, (*uv, "ruff", "format", "--check", "."), package),
            Command(package, (*uv, "ruff", "check", "--output-format=concise", "."), package),
            Command(package, (*uv, "mypy"), package),
            Command(package, (*uv, "pytest", "--tb=line", "-q", "-p", "no:cacheprovider"), package),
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


def check(root: Path) -> list[Failure]:
    """Runs the commands."""
    by_check: dict[str, list[Command]] = {}
    for command in commands():
        by_check.setdefault(command.check, []).append(command)
    # The four languages are run at once, and the commands of each one after another.
    with ThreadPoolExecutor(max_workers=len(by_check)) as pool:
        found = list(pool.map(lambda name: check_one(root, name, by_check[name]), by_check))
    return [failure for failures in found for failure in failures]


def check_one(root: Path, name: str, listed: list[Command]) -> list[Failure]:
    failures: list[Failure] = []
    environment = offline_environment()
    for command in listed:
        if tool_of(command) == "vitest":
            (root / command.folder / VITEST_REPORT).unlink(missing_ok=True)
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
