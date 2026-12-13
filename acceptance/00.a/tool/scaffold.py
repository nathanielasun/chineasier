"""What the tests of unit 00.a share: the tree, commands, and throwaway copies of it.

Python's standard library alone. A copy of the tree is made with `git worktree add
--detach` into a temporary folder and removed again whatever happened.
"""

from __future__ import annotations

import atexit
import importlib
import json
import os
import pty
import re
import shutil
import subprocess
import threading
import sys
import tempfile
import tomllib
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[3]
GATE = ROOT / "tools" / "gate"
MINUTE = 60


def gate_module(name: str) -> ModuleType:
    """One of the gate's files, imported by its bare name as the gate does."""
    if str(GATE) not in sys.path:
        sys.path.insert(0, str(GATE))
    return importlib.import_module(name)


# Git's variables of place (statement 39): a hook sets them, and in a linked working copy they
# point at the real repository, so a git command given them acts on the wrong one.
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


def without_git_place(env: dict[str, str] | os._Environ[str] | None = None) -> dict[str, str]:
    """An environment, by default this process's, without git's variables of place."""
    return {key: value for key, value in (os.environ if env is None else env).items() if key not in GIT_PLACE}


def run(
    words: list[str],
    cwd: Path = ROOT,
    env: dict[str, str] | None = None,
    timeout: float = 20 * MINUTE,
) -> subprocess.CompletedProcess[str]:
    if words and words[0] == "git":
        env = without_git_place(env)
    return subprocess.run(
        words,
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def said(done: subprocess.CompletedProcess[str]) -> str:
    return f"status {done.returncode}\nstdout:\n{done.stdout[-3000:]}\nstderr:\n{done.stderr[-3000:]}"


def toml(path: Path) -> dict:
    with path.open("rb") as handle:
        return tomllib.load(handle)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text())


# ---------------------------------------------------------------------------------------
# Throwaway copies of the tree
# ---------------------------------------------------------------------------------------

_copies: list[Path] = []


def make_copy() -> Path:
    """A copy of the committed tree, where nothing has been installed."""
    holder = Path(tempfile.mkdtemp(prefix="chineasier-00a-"))
    folder = holder / "tree"
    _copies.append(folder)
    done = run(["git", "worktree", "add", "--detach", str(folder), "HEAD"], timeout=5 * MINUTE)
    if done.returncode != 0:
        raise RuntimeError("no copy of the tree could be made: " + said(done))
    return folder


def remove_copy(folder: Path) -> None:
    if folder in _copies:
        _copies.remove(folder)
    run(["git", "worktree", "remove", "--force", str(folder)], timeout=5 * MINUTE)
    shutil.rmtree(folder.parent, ignore_errors=True)
    run(["git", "worktree", "prune"])


def remove_all_copies() -> None:
    for folder in list(_copies):
        remove_copy(folder)


atexit.register(remove_all_copies)


class Copy:
    """A copy made for one test and removed when it ends, whatever happened."""

    def __enter__(self) -> Path:
        self.folder = make_copy()
        return self.folder

    def __exit__(self, *_: object) -> None:
        remove_copy(self.folder)


_set_up: Path | None = None
_base: str = ""


def set_up_copy() -> Path:
    """One copy, with `python3 tools/setup --offline` run in it, shared by slow tests.

    Each user puts a fault in, and calls `reset` afterwards. `remove_all_copies` removes
    it when the process ends.
    """
    global _set_up, _base
    if _set_up is None or not _set_up.exists():
        folder = make_copy()
        done = run([sys.executable, "tools/setup", "--offline"], cwd=folder)
        if done.returncode != 0:
            raise RuntimeError("tools/setup --offline failed in the copy: " + said(done))
        _set_up = folder
        _base = run(["git", "rev-parse", "HEAD"], cwd=folder).stdout.strip()
    return _set_up


def reset(folder: Path) -> None:
    """Takes back every fault put in a copy, and any commit made in it; what is ignored (installed) stays."""
    run(["git", "reset", "--hard", "-q", _base or "HEAD"], cwd=folder)
    run(["git", "clean", "-fdq"], cwd=folder)


def write(folder: Path, relative: str, text: str) -> None:
    path = folder / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def gate_failures(folder: Path, *arguments: str) -> tuple[int, list[dict]]:
    """Runs the gate in a copy with `--json`. Returns the status and the failures."""
    done = run([sys.executable, "tools/gate", "--json", *arguments], cwd=folder)
    if done.returncode not in (0, 1):
        raise AssertionError("the gate gave no verdict: " + said(done))
    return done.returncode, json.loads(done.stdout)


def without_own_tests(folder: Path) -> None:
    """A copy's gate must not run this unit's own tests again."""
    shutil.rmtree(folder / "acceptance" / "00.a", ignore_errors=True)


def without_any_tests(folder: Path) -> None:
    """A copy's gate runs the acceptance tests of no unit: each unit's list and folders of
    tests go, but its `rust/` package stays, since the workspace names it as a member."""
    for unit in (folder / "acceptance").iterdir():
        if not unit.is_dir():
            continue
        for entry in unit.iterdir():
            if entry.name == "rust":
                continue
            shutil.rmtree(entry) if entry.is_dir() else entry.unlink()


# ---------------------------------------------------------------------------------------
# Reading the tree
# ---------------------------------------------------------------------------------------


def git_ls(*paths: str, cwd: Path = ROOT) -> list[str]:
    done = run(["git", "ls-files", "--", *paths], cwd=cwd)
    return [line for line in done.stdout.splitlines() if line]


def ignored(path: str, cwd: Path = ROOT) -> bool:
    return run(["git", "check-ignore", "-q", "--", path], cwd=cwd).returncode == 0


def workspace_dependencies() -> dict:
    return toml(ROOT / "Cargo.toml").get("workspace", {}).get("dependencies", {})


def manifests() -> list[Path]:
    """The manifests of the workspace's members: the root, src-tauri and the crates."""
    found = [ROOT / "Cargo.toml", ROOT / "src-tauri" / "Cargo.toml"]
    found += sorted((ROOT / "crates").glob("*/Cargo.toml"))
    return [path for path in found if path.is_file()]


def requirements(name: str) -> list[tuple[str, dict]]:
    """Every requirement of one crate, as the version string and the features.

    Read from `[workspace.dependencies]` and from the members' own tables, where a
    member's `workspace = true` is the workspace's entry.
    """
    found: list[tuple[str, dict]] = []
    shared = workspace_dependencies().get(name)
    if shared is not None:
        found.append(("workspace", shared if isinstance(shared, dict) else {"version": shared}))
    for path in manifests():
        data = toml(path)
        tables = [data.get(key, {}) for key in ("dependencies", "build-dependencies", "dev-dependencies")]
        for table in tables:
            entry = table.get(name)
            if entry is None:
                continue
            spec = entry if isinstance(entry, dict) else {"version": entry}
            if spec.get("workspace"):
                found.append((str(path.relative_to(ROOT)), {"inherits": True, **spec}))
            else:
                found.append((str(path.relative_to(ROOT)), spec))
    return found


def exact(version: object) -> bool:
    """A requirement that names one release: `=` and a full version."""
    return isinstance(version, str) and re.fullmatch(r"=\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?", version) is not None


def features_of(name: str, member: str) -> set[str]:
    """The features that `member` asks of `name`, with those of the workspace's entry."""
    features: set[str] = set()
    for where, spec in requirements(name):
        if where in ("workspace", member):
            features.update(spec.get("features", []))
    return features


# ---------------------------------------------------------------------------------------
# Python's version specifiers, enough for `requires-python`
# ---------------------------------------------------------------------------------------


def _version(text: str) -> tuple[int, ...]:
    return tuple(int(part) for part in text.split("."))


def _pad(version: tuple[int, ...], length: int = 3) -> tuple[int, ...]:
    return version + (0,) * (length - len(version))


def satisfies(specifier: str, version: tuple[int, int, int]) -> bool:
    for clause in specifier.split(","):
        clause = clause.strip()
        if not clause:
            continue
        match = re.fullmatch(r"(===|==|!=|~=|>=|<=|>|<)\s*([0-9][0-9.]*)(\.\*)?", clause)
        if match is None:
            raise ValueError(f"a specifier this test cannot read: {clause!r}")
        operator, number, star = match.groups()
        wanted = _version(number)
        if star:
            same = version[: len(wanted)] == wanted
            ok = same if operator == "==" else not same
        elif operator in ("==", "==="):
            ok = _pad(version) == _pad(wanted)
        elif operator == "!=":
            ok = _pad(version) != _pad(wanted)
        elif operator == ">=":
            ok = version >= _pad(wanted)
        elif operator == "<=":
            ok = version <= _pad(wanted)
        elif operator == ">":
            ok = version > _pad(wanted)
        elif operator == "<":
            ok = version < _pad(wanted)
        else:  # ~=
            keep = max(len(wanted) - 1, 1)
            ok = version >= _pad(wanted) and version[:keep] == _pad(wanted)[:keep]
        if not ok:
            return False
    return True


def only_python(specifier: str, minor: int) -> bool:
    """Python 3.<minor> satisfies the specifier, and no other minor release does."""
    inside = [(3, minor, 0), (3, minor, 2)]
    outside = [(3, other, patch) for other in (minor - 2, minor - 1, minor + 1, minor + 2) for patch in (0, 9)]
    return all(satisfies(specifier, v) for v in inside) and not any(satisfies(specifier, v) for v in outside)


# ---------------------------------------------------------------------------------------
# The site that `app/` builds, built once for the tests that read it
# ---------------------------------------------------------------------------------------

_built: subprocess.CompletedProcess[str] | None = None


def build_site() -> subprocess.CompletedProcess[str]:
    global _built
    if _built is None:
        _built = run(["pnpm", "--dir", "app", "build"], timeout=10 * MINUTE)
    return _built


def environment_without_network() -> dict[str, str]:
    env = dict(os.environ)
    for key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[key] = "http://127.0.0.1:9"
    env["CARGO_NET_OFFLINE"] = "true"
    env["UV_OFFLINE"] = "1"
    env["npm_config_offline"] = "true"
    return env


# ---------------------------------------------------------------------------------------
# The gate's main(), run in a copy with the slow tools left out
# ---------------------------------------------------------------------------------------


def gate_patched(
    folder: Path,
    arguments: list[str],
    env: dict[str, str] | None = None,
    patches: str = "",
    real_selftest: bool = False,
    terminal: bool = False,
) -> subprocess.CompletedProcess[str]:
    """Runs the gate's `__main__.py` of `folder` as `python3 tools/gate` would, with these
    changes made first: the check that everything is installed says yes, the tools of each
    language are not run (the check `toolchain` finds nothing), and, unless `real_selftest`,
    the self-test finds no problem. `patches` is Python source run after those, in which
    `GATE_DIR` and `raiser(filename, message)` (a function that raises, as if from that
    file) are known. The gate's own checks of everything else run as they are. With `terminal`,
    the gate's standard error is a pseudo-terminal, and what it wrote there is returned as `stderr`.
    """
    gate_dir = folder / "tools" / "gate"
    script = (
        "import runpy, sys\n"
        f"GATE_DIR = {str(gate_dir)!r}\n"
        "sys.path.insert(0, GATE_DIR)\n"
        "import toolchain, selftest, units, kept_out, network, licences\n"
        + (
            "selftest.run = lambda: []\n"
            if not real_selftest
            else "_ready, _check, _trial = toolchain.ready, toolchain.check, selftest.run\n"
            "def _run_trials():\n"
            "    patched = (toolchain.ready, toolchain.check)\n"
            "    toolchain.ready, toolchain.check = _ready, _check\n"
            "    try:\n"
            "        return _trial()\n"
            "    finally:\n"
            "        toolchain.ready, toolchain.check = patched\n"
            "selftest.run = _run_trials\n"
        )
        + "toolchain.ready = lambda root: None\n"
        "toolchain.check = lambda root: []\n"
        + "def raiser(filename, message):\n"
        "    names = {}\n"
        "    exec(compile('def f(*a, **k):\\n    raise RuntimeError(%r)\\n' % message, filename, 'exec'), names)\n"
        "    return names['f']\n"
        + patches
        + "\n"
        f"sys.argv = [{str(gate_dir / '__main__.py')!r}] + {arguments!r}\n"
        f"runpy.run_path({str(gate_dir / '__main__.py')!r}, run_name='__main__')\n"
    )
    holder = Path(tempfile.mkdtemp(prefix="chineasier-00a-script-"))
    try:
        path = holder / "run_gate.py"
        path.write_text(script)
        words = [sys.executable, str(path)]
        chosen = env if env is not None else dict(os.environ)
        if terminal:
            return run_with_terminal_for_stderr(words, folder, chosen, 10 * MINUTE)
        return run(words, cwd=folder, env=chosen, timeout=10 * MINUTE)
    finally:
        shutil.rmtree(holder, ignore_errors=True)


def run_with_terminal_for_stderr(
    words: list[str], cwd: Path, env: dict[str, str], timeout: float
) -> subprocess.CompletedProcess[str]:
    """Runs a command whose standard error is a pseudo-terminal and whose standard output is a
    pipe. What was written on the terminal comes back as `stderr`, line ends as `\\n`."""
    master, slave = pty.openpty()
    chunks: list[bytes] = []

    def pump() -> None:
        while True:
            try:
                data = os.read(master, 4096)
            except OSError:
                return
            if not data:
                return
            chunks.append(data)

    reader = threading.Thread(target=pump, daemon=True)
    try:
        process = subprocess.Popen(
            words, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=slave, text=True
        )
        os.close(slave)
        reader.start()
        try:
            out, _ = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            process.kill()
            raise
        reader.join(10)
    finally:
        os.close(master)
    err = b"".join(chunks).decode(errors="replace").replace("\r\n", "\n")
    return subprocess.CompletedProcess(words, process.returncode, out, err)
