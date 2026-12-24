"""What the tests of unit F.6 share: the tree, commands, and a throwaway copy of it.

Python's standard library alone. The copy is made with `git worktree add --detach` into a
temporary folder and removed again whatever happened.
"""

from __future__ import annotations

import atexit
import json
import os
import shutil
import subprocess
import tempfile
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HARNESS = ROOT / "harness" / "F.6"
RECKON = HARNESS / "reckon.py"
MINUTE = 60
FACE_ENV = "F6_FACE_DIR"
FACE_UNSET = "F6_FACE_DIR is unset: the prepared face is needed"
TRAP = "F6_CURSOR_TRAP"  # set to 1 for every run of every test, so that no run can reach the pointer
EXECUTABLES = ("f6-harness", "f6-watcher", "f6-restore")  # what the package builds from round 5b's code on
PIXI = ("pixi.js", "pixi-unsafe-eval.js")
MISSING_PIXI = (
    "PixiJS is not in harness/F.6/app/page/ of the working tree, so that the test cannot copy it in: install it with "
    "`pnpm --dir harness/F.6/app install --frozen-lockfile` and the two cp commands under 'Installing, building and "
    "starting' in harness/F.6/README.md (they copy the two browser files into page/), then run the test again"
)
SCRIPTED_LIMIT = 420  # seconds, as the plan's section 5 and SESSION.md have it
SHEETS = ("day", "mid", "full")
REPEAT_CAP = 180  # seconds by which a scripted run's clock is lengthened at the most, for legs run again
HIDE_IN = "F6_HIDE_IN"  # the seam of a made hidden page: set for the one scripted run of statement 17, and for the one start of `--sheets-out` that is to be refused

# Git's variables of place: a hook sets them, and in a linked working copy they point at the
# real repository, so a git command given them acts on the wrong one.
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


def run(
    words: list[str],
    cwd: Path = ROOT,
    env: dict[str, str] | None = None,
    timeout: float = 20 * MINUTE,
) -> subprocess.CompletedProcess[str]:
    if words and words[0] == "git":
        env = {key: value for key, value in (os.environ if env is None else env).items() if key not in GIT_PLACE}
    return subprocess.run(words, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout, check=False)


def said(done: subprocess.CompletedProcess[str]) -> str:
    return f"status {done.returncode}\nstdout:\n{done.stdout[-3000:]}\nstderr:\n{done.stderr[-3000:]}"


def environment_without_network() -> dict[str, str]:
    env = dict(os.environ)
    env.pop(HIDE_IN, None)  # a word left in the shell would reach every start, and a start other than `--scripted` refuses it
    for key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[key] = "http://127.0.0.1:9"
    env["CARGO_NET_OFFLINE"] = "true"
    env["npm_config_offline"] = "true"
    env[TRAP] = "1"  # the cursor's trap: any call on the pointer by a run without the pad ends the run with status 87
    return env


_copies: list[Path] = []


def make_copy() -> Path:
    """A copy of the committed tree, where nothing has been installed."""
    holder = Path(tempfile.mkdtemp(prefix="chineasier-f6-"))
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


# ---------------------------------------------------------------------------------------
# The built application, once for each run of the tests
# ---------------------------------------------------------------------------------------


def face_dir() -> Path | None:
    """The folder that `face.py` wrote the prepared face to, where `F6_FACE_DIR` names it."""
    value = os.environ.get(FACE_ENV)
    return Path(value) if value else None


def copy_face(tree: Path) -> None:
    """Copies the prepared face into the copy's `page/face/`, where the app takes it into itself when built."""
    source = face_dir()
    if source is None:
        return
    shutil.copytree(source, tree / "harness" / "F.6" / "app" / "page" / "face", dirs_exist_ok=True)


def app_manifest(tree: Path) -> Path:
    """The one Cargo manifest under harness/F.6/app/ that is a package with a workspace of its own."""
    found = []
    for path in (tree / "harness" / "F.6" / "app").rglob("Cargo.toml"):
        if {"target", "node_modules"} & set(path.relative_to(tree).parts):
            continue
        with path.open("rb") as handle:
            data = tomllib.load(handle)
        if "package" in data and "workspace" in data:
            found.append(path)
    if len(found) != 1:
        raise RuntimeError(f"no one package with a workspace of its own under harness/F.6/app/: found {len(found)}")
    return found[0]


def copy_pixi(tree: Path) -> None:
    """Copies PixiJS's two browser files from the working tree's `page/` (where the sheet's commands put them) into
    the copy's. Fails with the sentence that names the commands where they are not there: a test that skips itself
    counts as failed."""
    source = ROOT / "harness" / "F.6" / "app" / "page"
    missing = [name for name in PIXI if not (source / name).is_file()]
    if missing:
        raise AssertionError(MISSING_PIXI + " (missing: " + ", ".join(missing) + ")")
    for name in PIXI:
        shutil.copy2(source / name, tree / "harness" / "F.6" / "app" / "page" / name)


def build_all(tree: Path, env: dict[str, str], pixi: bool = False) -> dict[str, str]:
    """Builds the application in the copy from its lock file, offline, with PixiJS absent (or copied in, where `pixi`
    is set), and returns the package's executables by name. Raises where anything is not as it should be: the
    package builds `f6-harness` alone (round 5a's code) or the three of round 5b's."""
    manifest = app_manifest(tree)
    if not (manifest.parent / "Cargo.lock").is_file():
        raise RuntimeError("no lock file of its own beside the manifest")
    if list(tree.rglob("node_modules")):
        raise RuntimeError("PixiJS is to be absent from the copy")
    if pixi:
        copy_pixi(tree)
    copy_face(tree)
    done = run(
        ["cargo", "build", "--locked", "--offline", "--message-format=json", "--manifest-path", str(manifest)],
        cwd=tree,
        env=env,
        timeout=45 * MINUTE,
    )
    if done.returncode != 0:
        raise RuntimeError("the build ended with status " + said(done)[-3000:])
    found: list[str] = []
    for line in done.stdout.splitlines():
        try:
            message = json.loads(line)
        except ValueError:
            continue
        if (
            message.get("reason") == "compiler-artifact"
            and message.get("executable")
            and Path(message["manifest_path"]) == manifest
        ):
            found.append(message["executable"])
    executables = {Path(path).name: path for path in found}
    if len(found) != len(executables) or set(executables) not in ({"f6-harness"}, set(EXECUTABLES)):
        raise RuntimeError("the package is to build f6-harness, with f6-watcher and f6-restore: " + repr(found))
    return executables


def build(tree: Path, env: dict[str, str]) -> str:
    """`build_all` with PixiJS absent, and the executable of `f6-harness`, which every test of 7 and 10 starts."""
    return build_all(tree, env)["f6-harness"]


_scratch: list[Path] = []


def scratch(prefix: str) -> Path:
    """A new empty folder outside the tree, removed when the tests end."""
    path = Path(tempfile.mkdtemp(prefix=prefix))
    _scratch.append(path)
    return path


atexit.register(lambda: [shutil.rmtree(p, ignore_errors=True) for p in _scratch])


@dataclass
class Ran:
    """One run of the application: what it ended with, the folder it was given, and how long it took."""

    done: subprocess.CompletedProcess[str]
    into: Path
    seconds: float


class Built:
    """A copy of the committed tree with the application built in it. Made once, on first use, by
    the tests of statements 7 and 10 together, and removed when the tests end. A failure of the
    build is kept, and every test that asks is told it."""

    def __init__(self) -> None:
        self.env = environment_without_network()
        self.error: str | None = None
        self.tree: Path | None = None
        self.executable = ""
        self.executables: dict[str, str] = {}
        self._runs: dict[str, object] = {}
        try:
            self.tree = make_copy()
            self.executables = build_all(self.tree, self.env)
            self.executable = self.executables["f6-harness"]
        except Exception as error:  # noqa: BLE001 - kept to be told
            self.error = f"{type(error).__name__}: {error}"

    def ready(self) -> Path:
        if self.error is not None or self.tree is None:
            raise AssertionError("the application could not be built in the copy: " + str(self.error))
        return self.tree

    def _go(self, words: list[str], timeout: float) -> tuple[subprocess.CompletedProcess[str], float]:
        self.ready()
        where = scratch("f6-run-")  # not the copy's top, and not under it
        started = time.monotonic()
        done = run([self.executable, *words], cwd=where, env=self.env, timeout=timeout)
        return done, time.monotonic() - started

    def sheets(self, which: int = 0) -> Ran:
        """`--sheets-out` into a new folder; run twice, for the second the same way, so that a test of
        the bytes may compare them."""
        key = f"sheets{which}"
        if key not in self._runs:
            into = scratch("f6-sheets-")
            done, seconds = self._go(["--sheets-out", str(into)], 5 * MINUTE)
            self._runs[key] = Ran(done, into, seconds)
        return self._runs[key]  # type: ignore[return-value]

    def scripted(self) -> Ran:
        if "scripted" not in self._runs:
            into = scratch("f6-scripted-")
            done, seconds = self._go(["--scripted", "--into", str(into)], SCRIPTED_LIMIT + 2 * MINUTE)
            self._runs["scripted"] = Ran(done, into, seconds)
        return self._runs["scripted"]  # type: ignore[return-value]

    def written_under_data(self) -> list[str]:
        """What stands under the copy's `data/`, which no run of these tests may have written."""
        folder = self.ready() / "data"
        return sorted(str(p.relative_to(folder)) for p in folder.rglob("*")) if folder.exists() else []


_built: Built | None = None


def built() -> Built:
    global _built
    if _built is None:
        _built = Built()
    return _built
