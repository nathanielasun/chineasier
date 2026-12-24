"""Statement 20: the harness is built with the network unused, and its self-check never reaches the cursor.

Slow. The test builds the application in a copy of the committed tree, from its lock file, with
every route to the network pointed at a port nothing listens on. It starts the application with
`--self-check`, which makes no call on the cursor, and with the variable that makes the one
function calling the cursor end the process with the status 87 before any call
(harness/F.1/SESSION.md, last section).

The only starts a test may make are `--self-check` alone, `--plan` before the flags, and (statement 22, in
test_rehearse.py) `--rehearse` once `--plan --rehearse` has printed `rehearsal` and ended with 0. `--plan`
reads the arguments as a real start would and prints one word (`self-check`, `session` or
`refused`) and ends, making no window, no lock, no watcher and no call; the refusal of the two flags
together is tried that way, and no test starts anything with `--hold-the-pointer` unless `--plan`
stands before it (harness/F.1/SESSION.md, last section). The application is the executable named
`f1-harness`; the package has two more, `f1-watcher` and `f1-restore`, that no test starts.
"""

from __future__ import annotations

import atexit
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from f1 import ROOT

TRAP_STATUS = 87
APPLICATION = "f1-harness"
MINUTE = 60

_copy: Path | None = None
_copies: list[Path] = []
_executable: Path | None = None
_failure: Exception | None = None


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


def remove_copies() -> None:
    global _copy
    for copy in _copies:
        git("worktree", "remove", "--force", str(copy))
        shutil.rmtree(copy.parent, ignore_errors=True)
    if _copies:
        git("worktree", "prune")
    _copies.clear()
    _copy = None


atexit.register(remove_copies)


def built() -> Path:
    """The application's executable, built once in a copy of the committed tree. A failure of that one
    build is kept, and every later call raises it again without another copy or another build."""
    global _executable, _failure
    if _executable is not None:
        return _executable
    if _failure is not None:
        raise _failure
    try:
        _executable = build_in_a_copy()
    except Exception as error:
        _failure = error
        raise
    return _executable


def build_in_a_copy() -> Path:
    global _copy
    holder = Path(tempfile.mkdtemp(prefix="chineasier-f1-build-"))
    _copy = holder / "tree"
    _copies.append(_copy)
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
    found: list[Path] = []
    for line in done.stdout.splitlines():
        try:
            message = json.loads(line)
        except ValueError:
            continue
        if message.get("reason") == "compiler-artifact" and message.get("executable"):
            target = message.get("target", {})
            if "bin" in target.get("kind", []) and target.get("name") == APPLICATION:
                found.append(Path(message["executable"]))
    assert len(found) == 1, f"the build made {len(found)} executables named {APPLICATION}, not one"
    assert found[0].is_file(), f"{found[0]} is not there"
    return found[0]


def start(*arguments: str, trap: bool) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(built()), *arguments], cwd=_copy, env=environment(trap), capture_output=True, text=True,
        timeout=60, check=False,
    )


def tree() -> Path:
    """The copy of the committed tree that the application was built in (statement 22 reads its sessions there)."""
    built()
    assert _copy is not None
    return _copy


_plan_known: list[str] | None = None


def plan_is_known() -> str | None:
    """The one start `--plan --self-check`, made once. It is the first start of any test that carries
    `--hold-the-pointer`: None if it printed `self-check` and ended with status 0, else what is wrong. A build
    that does not know `--plan` is then never given `--hold-the-pointer`."""
    global _plan_known
    if _plan_known is None:
        done = start("--plan", "--self-check", trap=True)
        if done.stdout.strip() == "self-check" and done.returncode == 0:
            _plan_known = [""]
        else:
            _plan_known = [f"`--plan --self-check` printed {done.stdout.strip()[:200]!r} and ended with {done.returncode}"]
    return _plan_known[0] or None


_self_check: list[subprocess.CompletedProcess[str]] = []


def self_checked() -> subprocess.CompletedProcess[str]:
    """One `--self-check` start (the trap variable set), made once for the tests that read its report."""
    if not _self_check:
        _self_check.append(start("--self-check", trap=True))
    return _self_check[0]


def said(done: subprocess.CompletedProcess[str]) -> str:
    return f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"


class Helper(unittest.TestCase):
    """The helper `built()` alone. The copy's making and the build's command are stand-ins: no worktree,
    no cargo and no start of the harness."""

    def test_s020_a_build_that_fails_is_tried_once_and_its_copy_is_removed(self) -> None:
        this = sys.modules[__name__]
        added: list[Path] = []
        removed: list[Path] = []
        builds: list[list[str]] = []

        def stand_in_git(*words: str, cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
            if words[:2] == ("worktree", "add"):
                copy = Path(words[-2])
                added.append(copy)
                app = copy / "harness" / "F.1" / "app"
                app.mkdir(parents=True)
                (app / "Cargo.toml").write_text("[workspace]\n")
                (app / "Cargo.lock").write_text("")
            elif words[:2] == ("worktree", "remove"):
                removed.append(Path(words[-1]))
            return subprocess.CompletedProcess(words, 0, "", "")

        def stand_in_build(command: list[str], **_: object) -> subprocess.CompletedProcess[str]:
            builds.append(command)
            return subprocess.CompletedProcess(command, 101, "", "the stand-in build fails")

        # What the other tests of this file have built, or failed to build, is put back afterwards.
        with mock.patch.multiple(this, _copy=None, _copies=[], _executable=None, _failure=None, git=stand_in_git), \
                mock.patch.object(subprocess, "run", stand_in_build):
            self.addCleanup(lambda: [shutil.rmtree(copy.parent, ignore_errors=True) for copy in added])
            with self.assertRaises(AssertionError) as first:
                built()
            with self.assertRaises(AssertionError) as second:
                built()
            self.assertIs(second.exception, first.exception, "the second call did not raise the first failure")
            self.assertIn("the stand-in build fails", str(second.exception))
            self.assertEqual((len(added), len(builds)), (1, 1), "copies made and builds run")
            self.assertTrue(added[0].parent.is_dir())
            remove_copies()  # the function of the exit hook
            self.assertEqual(removed, added)
            self.assertFalse(added[0].parent.exists(), "the copy's folder is still there")


class Build(unittest.TestCase):
    def test_s020_the_harness_builds_and_its_self_check_ends_by_itself_without_the_cursor(self) -> None:
        built()  # fails here if the build needs the network or its lock file is missing
        done = start("--self-check", trap=True)
        said = f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"
        self.assertEqual(done.returncode, 0, said)
        self.assertNotEqual(done.returncode, TRAP_STATUS, "the self-check reached the function on the cursor")
        self.assertTrue(done.stdout.strip(), "the self-check wrote no report to standard output\n" + said)

    def test_s020_the_two_flags_together_are_refused(self) -> None:
        # Only the start that reads its arguments: `--plan` stands before the flags, so that nothing can
        # become a session on the machine this runs on.
        wrong = plan_is_known()
        if wrong:
            self.fail("no start with `--hold-the-pointer` was made, since " + wrong)
        done = start("--plan", "--self-check", "--hold-the-pointer", trap=True)
        said = f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"
        self.assertEqual(done.stdout.strip(), "refused", said)
        self.assertNotEqual(done.returncode, 0, "the two flags together were accepted\n" + said)
        self.assertNotEqual(done.returncode, TRAP_STATUS, "the refusal came only at the cursor function\n" + said)

    def test_s020_each_flag_alone_is_read_for_what_it_is(self) -> None:
        for flags, word in ((("--self-check",), "self-check"), (("--hold-the-pointer",), "session")):
            with self.subTest(flags):
                if "--hold-the-pointer" in flags:
                    wrong = plan_is_known()
                    if wrong:
                        self.fail("no start with `--hold-the-pointer` was made, since " + wrong)
                done = start("--plan", *flags, trap=True)
                said = f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"
                self.assertEqual(done.stdout.strip(), word, said)
                self.assertEqual(done.returncode, 0, said)

    def test_s020_a_rehearsal_is_read_for_what_it_is(self) -> None:
        # `--plan` makes no window, no lock, no watcher and no call: `--plan --rehearse` is the start that
        # statement 22's test makes first.
        done = start("--plan", "--rehearse", trap=True)
        said = f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"
        self.assertEqual(done.stdout.strip(), "rehearsal", said)
        self.assertEqual(done.returncode, 0, said)

    def test_s020_a_rehearsal_is_refused_with_either_other_flag(self) -> None:
        # A build that does not know `--rehearse` refuses it with any flag, so the refusal means something only
        # where the flag alone is known: the start that tells the two apart is made first.
        known = start("--plan", "--rehearse", trap=True)
        self.assertEqual(known.stdout.strip(), "rehearsal", "`--plan --rehearse` is not read as a rehearsal: " + known.stdout)
        for flag in ("--self-check", "--hold-the-pointer"):
            with self.subTest(flag):
                if flag == "--hold-the-pointer":
                    wrong = plan_is_known()
                    if wrong:
                        self.fail("no start with `--hold-the-pointer` was made, since " + wrong)
                done = start("--plan", "--rehearse", flag, trap=True)
                said = f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"
                self.assertEqual(done.stdout.strip(), "refused", said)
                self.assertNotIn(done.returncode, (0, 75, TRAP_STATUS), said)

    def test_s020_the_lock_is_one_place_for_every_copy_outside_the_copy_it_runs_from(self) -> None:
        # The self-check prints `lock: <state> (<absolute path>)`. The test's copy of the tree is under a
        # temporary folder, so a lock that stays under the copy is the lock of that copy alone; neither the
        # copy nor the working copy that runs this test may hold it.
        done = start("--self-check", trap=True)
        said = f"status {done.returncode}\nstdout:\n{done.stdout[-2000:]}\nstderr:\n{done.stderr[-2000:]}"
        self.assertEqual(done.returncode, 0, said)
        lines = [line for line in done.stdout.splitlines() if line.startswith("lock")]
        self.assertEqual(len(lines), 1, "the self-check does not print one line that begins `lock`\n" + said)
        paths = re.findall(r"(/[^\s()]+)", lines[0])
        self.assertTrue(paths, "the line of the lock names no absolute path\n" + said)
        lock = Path(paths[0]).resolve()
        for held_by in (tree().resolve(), ROOT.resolve()):
            self.assertFalse(
                lock == held_by or held_by in lock.parents, f"the lock is under {held_by}, a working copy\n" + said
            )


class Round5(unittest.TestCase):
    """W1 and W2 of the brief's last section: a mouse event through `capture::click`, and the flag `--parts`."""

    def test_s020_w1_the_self_check_passes_a_mouse_event_through_the_function_that_reads_a_click(self) -> None:
        # AppKit refuses `stage` on a mouse-down or a mouse-up and raises; the rehearsal plays clicks into the function
        # under `click`, so it never ran that path. The self-check makes a mouse-down and a mouse-up in memory, hands
        # each to `click`, and says what it read (SESSION.md, "The self-check passes a mouse event through
        # `capture::click`"). Fails while `click` reads `stage` on a mouse event: the process raises before the line.
        done = self_checked()
        self.assertEqual(done.returncode, 0, said(done))
        self.assertRegex(done.stdout, r"(?m)^click: down stage 1, up stage 0$", said(done))

    def test_s020_w1_the_self_check_makes_no_event_that_could_be_posted(self) -> None:
        # Passes now. The event is made in memory and never posted: no `postEvent`, no `sendEvent`, no `CGEventPost`, no
        # `CGEvent` in any source of the application but the one that reads the pointer's place (`cursor.rs`, which
        # makes a `CGEvent` for its location and posts nothing), nor in the application's own tests. Read in the working
        # copy, so that this needs no build.
        source = ROOT / "harness" / "F.1" / "app"
        forbidden = re.compile(r"postEvent|post_event|sendEvent|send_event|CGEvent")
        files = [*source.joinpath("src").rglob("*.rs"), *source.joinpath("tests").rglob("*.rs")]
        self.assertTrue(files, "no Rust source found in the working copy")
        for file in files:
            if file.name == "cursor.rs":
                continue
            for number, line in enumerate(file.read_text().splitlines(), 1):
                code = line.split("//", 1)[0]
                self.assertIsNone(forbidden.search(code), f"{file.name}:{number} posts or makes an event: {line.strip()}")

    def test_s020_w2_a_rehearsal_with_parts_is_read_for_what_it_is(self) -> None:
        # `--plan` takes `--parts` as any other flag: it reads the list and prints the word of the start. Where a build
        # does not know `--parts` it refuses the flag, which is what this fails on.
        for flags in (
            ("--rehearse", "--parts", "3,5,11"),
            ("--rehearse", "--parts", "5,3,12", "--session", "rehearsal-parts-test"),
            ("--rehearse", "--parts", "17"),
        ):
            with self.subTest(flags):
                done = start("--plan", *flags, trap=True)
                self.assertEqual(done.stdout.strip(), "rehearsal", said(done))
                self.assertEqual(done.returncode, 0, said(done))

    def test_s020_w2_parts_with_18_in_the_list_is_refused_with_status_2(self) -> None:
        # Part 18's kills belong to a whole session. Only where the list without 18 is known (the first start here) does
        # the refusal mean something: the same flags with another list are read for what they are.
        known = start("--plan", "--rehearse", "--parts", "3,5", trap=True)
        self.assertEqual(known.stdout.strip(), "rehearsal", "`--parts` is not known: " + said(known))
        for parts in ("18", "3,18", "18,3", "5,18,12"):
            with self.subTest(parts):
                done = start("--plan", "--rehearse", "--parts", parts, trap=True)
                self.assertEqual(done.stdout.strip(), "refused", said(done))
                self.assertEqual(done.returncode, 2, said(done))

    def test_s020_w2_parts_goes_with_the_flag_of_a_session_and_18_is_refused_there_too(self) -> None:
        # Only with `--plan` before the flags, and only after `--plan --self-check` has printed `self-check`.
        wrong = plan_is_known()
        if wrong:
            self.fail("no start with `--hold-the-pointer` was made, since " + wrong)
        known = start("--plan", "--rehearse", "--parts", "3,5", trap=True)
        self.assertEqual(known.stdout.strip(), "rehearsal", "`--parts` is not known: " + said(known))
        done = start("--plan", "--hold-the-pointer", "--parts", "3,5,11", trap=True)
        self.assertEqual(done.stdout.strip(), "session", said(done))
        self.assertEqual(done.returncode, 0, said(done))
        done = start("--plan", "--hold-the-pointer", "--parts", "3,18", trap=True)
        self.assertEqual(done.stdout.strip(), "refused", said(done))
        self.assertEqual(done.returncode, 2, said(done))

    def session_folder(self, name: str, build: dict) -> None:
        """A session's folder in the test's copy of the tree (under a temporary folder that is removed at the end), with
        the `build.json` that an earlier start of that session left."""
        folder = tree() / "data" / "harness" / "F.1" / name
        folder.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, folder, True)
        (folder / "build.json").write_text(json.dumps({"commit": "f1" * 20, "dirty": False, **build}))

    def test_s020_x10_a_session_keeps_its_parts_and_plan_says_refused_for_another_list(self) -> None:
        # Only `--plan` before the flags makes a start here. The folder and its `build.json` are made by the test, in the
        # copy of the tree that the application was built in, which is where the application looks (`data/harness/F.1/NAME/`).
        # Where `--parts` or `--session` is not known the first start fails, and nothing more is tried.
        known = start("--plan", "--rehearse", "--parts", "3,5", "--session", "x10-no-such-folder", trap=True)
        self.assertEqual(known.stdout.strip(), "rehearsal", "`--parts` is not known: " + said(known))
        pid = os.getpid()
        self.session_folder(f"x10-parts-{pid}", {"rehearsal": True, "parts": [3, 5]})
        self.session_folder(f"x10-whole-{pid}", {"rehearsal": True})
        refused = (
            ("--parts", "3,5,11"), ("--parts", "3"), ("--parts", "5,11"), (),  # other lists, and none, for a list of 3,5
        )
        for flags in refused:
            with self.subTest(folder="parts", flags=flags):
                done = start("--plan", "--rehearse", "--session", f"x10-parts-{pid}", *flags, trap=True)
                self.assertEqual(done.stdout.strip(), "refused", said(done))
                self.assertEqual(done.returncode, 2, said(done))
        for flags in (("--parts", "3,5"), ("--parts", "3")):
            with self.subTest(folder="whole", flags=flags):
                done = start("--plan", "--rehearse", "--session", f"x10-whole-{pid}", *flags, trap=True)
                self.assertEqual(done.stdout.strip(), "refused", said(done))
                self.assertEqual(done.returncode, 2, said(done))

    def test_s020_x10_the_same_list_or_no_folder_is_not_refused(self) -> None:
        # Passes now: a start with the list the file holds (given as the file has it), a whole session taken up again
        # whole, and a session with no folder are not refused for this. Where `--parts` is not known the first start
        # fails.
        known = start("--plan", "--rehearse", "--parts", "3,5", "--session", "x10-no-such-folder", trap=True)
        self.assertEqual(known.stdout.strip(), "rehearsal", "`--parts` is not known: " + said(known))
        pid = os.getpid()
        self.session_folder(f"x10-same-{pid}", {"rehearsal": True, "parts": [3, 5]})
        self.session_folder(f"x10-all-{pid}", {"rehearsal": True})
        for name, flags in (
            (f"x10-same-{pid}", ("--parts", "3,5")), (f"x10-all-{pid}", ()), (f"x10-new-{pid}", ("--parts", "11,12")),
        ):
            with self.subTest(name=name, flags=flags):
                done = start("--plan", "--rehearse", "--session", name, *flags, trap=True)
                self.assertEqual(done.stdout.strip(), "rehearsal", said(done))
                self.assertEqual(done.returncode, 0, said(done))

    def test_s020_x10_a_session_of_the_owners_kind_keeps_its_parts_too(self) -> None:
        # The same for `--hold-the-pointer`, with `--plan` before it and only after `--plan --self-check` printed
        # `self-check`: no start here carries the flag in any other way.
        wrong = plan_is_known()
        if wrong:
            self.fail("no start with `--hold-the-pointer` was made, since " + wrong)
        pid = os.getpid()
        self.session_folder(f"x10-owner-{pid}", {"parts": [3, 5]})
        same = start("--plan", "--hold-the-pointer", "--session", f"x10-owner-{pid}", "--parts", "3,5", trap=True)
        self.assertEqual(same.stdout.strip(), "session", said(same))
        for flags in (("--parts", "3,5,11"), ()):
            with self.subTest(flags=flags):
                done = start("--plan", "--hold-the-pointer", "--session", f"x10-owner-{pid}", *flags, trap=True)
                self.assertEqual(done.stdout.strip(), "refused", said(done))
                self.assertEqual(done.returncode, 2, said(done))


class Round7(unittest.TestCase):
    """Round seven, N8: `--parts` takes 19, the last part of the sheet's order. Only `--plan` before the flags makes a start."""

    def test_s020_n8_parts_takes_19_alone_or_in_a_list_in_both_kinds_of_start(self) -> None:
        # Catches a list of parts that stops at 17 (a start that refuses 19). `--plan` prints the word of the start.
        wrong = plan_is_known()
        if wrong:
            self.fail("no start with `--hold-the-pointer` was made, since " + wrong)
        for parts in ("19", "3,19", "19,3", "5,12,19"):
            with self.subTest(kind="rehearsal", parts=parts):
                done = start("--plan", "--rehearse", "--parts", parts, trap=True)
                self.assertEqual(done.stdout.strip(), "rehearsal", said(done))
                self.assertEqual(done.returncode, 0, said(done))
            with self.subTest(kind="owner's", parts=parts):
                done = start("--plan", "--hold-the-pointer", "--parts", parts, trap=True)
                self.assertEqual(done.stdout.strip(), "session", said(done))
                self.assertEqual(done.returncode, 0, said(done))

    def test_s020_n8_part_18_is_still_refused_beside_19(self) -> None:
        # Part 18's rule (never among chosen parts) does not change. Only where 19 is known does the refusal mean something.
        known = start("--plan", "--rehearse", "--parts", "19", trap=True)
        self.assertEqual(known.stdout.strip(), "rehearsal", "`--parts 19` is not known: " + said(known))
        for parts in ("18,19", "19,18", "3,18,19"):
            with self.subTest(parts):
                done = start("--plan", "--rehearse", "--parts", parts, trap=True)
                self.assertEqual(done.stdout.strip(), "refused", said(done))
                self.assertEqual(done.returncode, 2, said(done))

    def test_s020_x10_a_session_of_part_19_alone_is_refused_another_list(self) -> None:
        # The second pass's rule holds for 19 too: a folder whose `build.json` holds `parts` [19] refuses 3,19 and none.
        known = start("--plan", "--rehearse", "--parts", "19", "--session", "n8-no-such-folder", trap=True)
        self.assertEqual(known.stdout.strip(), "rehearsal", "`--parts 19` is not known: " + said(known))
        folder = tree() / "data" / "harness" / "F.1" / f"n8-parts-{os.getpid()}"
        folder.mkdir(parents=True)
        self.addCleanup(shutil.rmtree, folder, True)
        (folder / "build.json").write_text(json.dumps({"commit": "f1" * 20, "dirty": False, "rehearsal": True, "parts": [19]}))
        for flags, word, status in ((("--parts", "19"), "rehearsal", 0), (("--parts", "3,19"), "refused", 2), ((), "refused", 2)):
            with self.subTest(flags=flags):
                done = start("--plan", "--rehearse", "--session", folder.name, *flags, trap=True)
                self.assertEqual(done.stdout.strip(), word, said(done))
                self.assertEqual(done.returncode, status, said(done))


if __name__ == "__main__":
    sys.exit(unittest.main())
