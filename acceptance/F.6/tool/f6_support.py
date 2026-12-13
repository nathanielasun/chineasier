"""What the tests of unit F.6 share: the tree, commands, and a throwaway copy of it.

Python's standard library alone. The copy is made with `git worktree add --detach` into a
temporary folder and removed again whatever happened.
"""

from __future__ import annotations

import atexit
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HARNESS = ROOT / "harness" / "F.6"
RECKON = HARNESS / "reckon.py"
MINUTE = 60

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
    for key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[key] = "http://127.0.0.1:9"
    env["CARGO_NET_OFFLINE"] = "true"
    env["npm_config_offline"] = "true"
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
