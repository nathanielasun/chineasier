"""Statement 20: the harness is built with the network unused, and its self-check never reaches the cursor.

Slow. The test builds the application in a copy of the committed tree, from its lock file, with
every route to the network pointed at a port nothing listens on. It starts the application with
`--self-check`, which makes no call on the cursor, and with the variable that makes the one
function calling the cursor end the process with the status 87 before any call
(harness/F.1/SESSION.md, last section).

The brief says that the only start a test may make is `--self-check` alone, and statement 20
says that the start with `--hold-the-pointer` as well is refused. The second start is made in
its own test, `test_s020_the_self_check_refuses_to_hold_the_pointer`, with the variable set, so
that if the refusal were missing the process would still end before a call on the cursor.
"""

from __future__ import annotations

import atexit
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from f1 import ROOT

TRAP_STATUS = 87
MINUTE = 60

_copy: Path | None = None
_executable: Path | None = None


def environment(trap: bool) -> dict[str, str]:
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    for key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        env[key] = "http://127.0.0.1:9"
    env["CARGO_NET_OFFLINE"] = "true"
    if trap:
        env["F1_CURSOR_TRAP"] = "1"
    return env


def git(*words: str, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *words], cwd=cwd, env=environment(False), capture_output=True, text=True, check=False
    )


def remove_copy() -> None:
    global _copy
    if _copy is not None:
        git("worktree", "remove", "--force", str(_copy))
        shutil.rmtree(_copy.parent, ignore_errors=True)
        git("worktree", "prune")
        _copy = None


atexit.register(remove_copy)


def built() -> Path:
    """The application's executable, built once in a copy of the committed tree."""
    global _copy, _executable
    if _executable is not None:
        return _executable
    holder = Path(tempfile.mkdtemp(prefix="chineasier-f1-build-"))
    _copy = holder / "tree"
    done = git("worktree", "add", "--detach", str(_copy), "HEAD")
    assert done.returncode == 0, "no copy of the tree: " + done.stderr
    manifest = _copy / "harness" / "F.1" / "app" / "Cargo.toml"
    assert manifest.is_file(), "harness/F.1/app/Cargo.toml is not in the committed tree"
    assert (manifest.parent / "Cargo.lock").is_file(), "the application has no lock file of its own"
    assert "[workspace]" in manifest.read_text(), "the application is to have a [workspace] table of its own"
    done = subprocess.run(
        ["cargo", "build", "--locked", "--offline", "--message-format=json", "--manifest-path", str(manifest)],
        cwd=_copy, env=environment(False), capture_output=True, text=True, timeout=60 * MINUTE, check=False,
    )
    assert done.returncode == 0, "the build failed with the network unused:\n" + done.stderr[-3000:]
    found = None
    for line in done.stdout.splitlines():
        try:
            message = json.loads(line)
        except ValueError:
            continue
        if message.get("reason") == "compiler-artifact" and message.get("executable"):
            if "bin" in message.get("target", {}).get("kind", []):
                found = Path(message["executable"])
    assert found is not None and found.is_file(), "the build made no executable"
    _executable = found
    return found


def start(*arguments: str, trap: bool) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(built()), *arguments], cwd=_copy, env=environment(trap), capture_output=True, text=True,
        timeout=60, check=False,
    )


class Build(unittest.TestCase):
    def test_s020_the_harness_builds_and_its_self_check_ends_by_itself_without_the_cursor(self) -> None:
        built()  # fails here if the build needs the network or its lock file is missing
        done = start("--self-check", trap=True)
        said = f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"
        self.assertEqual(done.returncode, 0, said)
        self.assertNotEqual(done.returncode, TRAP_STATUS, "the self-check reached the function on the cursor")
        self.assertTrue(done.stdout.strip(), "the self-check wrote no report to standard output\n" + said)

    def test_s020_the_self_check_refuses_to_hold_the_pointer(self) -> None:
        done = start("--self-check", "--hold-the-pointer", trap=True)
        said = f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"
        self.assertNotEqual(done.returncode, 0, "the two flags together were accepted\n" + said)
        self.assertNotEqual(done.returncode, TRAP_STATUS, "the refusal came only at the cursor function\n" + said)
        self.assertTrue(done.stderr.strip(), "the refusal gave no reason\n" + said)


if __name__ == "__main__":
    sys.exit(unittest.main())
