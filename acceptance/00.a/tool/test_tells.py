"""Statements 49 to 51 of unit 00.a: an ignored file that git tracks, what a failing test
printed, and how long each part of the gate took.

The trees here are made for the test, as those of statement 48 are: small repositories that
hold the gate's files and one made-up unit `F.9`, in which only the tests of that unit, and
whatever a test patches back, are run."""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scaffold import ROOT, gate_module, gate_patched, run, said, write
from test_owed_data import ONLY_THE_TESTS, Trees

IDENTITY = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]

# ---------------------------------------------------------------------------------------
# 49: nothing that git is told to ignore is tracked
# ---------------------------------------------------------------------------------------


class Ignored(unittest.TestCase):
    def repository(self, files: dict[str, str], forced: tuple[str, ...], untracked: dict[str, str]) -> Path:
        """A made repository that tracks `files`, the ignore files among them, and the files
        `forced`, added with `--force`. The files of `untracked` are written and not added."""
        folder = Path(tempfile.mkdtemp(prefix="chineasier-00a-ignored-")).resolve()
        self.addCleanup(shutil.rmtree, folder, True)
        for relative, text in files.items():
            write(folder, relative, text)
        for relative in forced:
            write(folder, relative, "forced\n")
        self.git(folder, "init", "-q")
        self.git(folder, "add", "--all")
        if forced:
            self.git(folder, "add", "--force", "--", *forced)
        self.git(folder, *IDENTITY, "commit", "-q", "-m", "made")
        for relative, text in untracked.items():
            write(folder, relative, text)
        return folder

    def git(self, folder: Path, *words: str) -> None:
        done = run(["git", *words], cwd=folder)
        self.assertEqual(0, done.returncode, said(done))

    def lines(self, folder: Path) -> dict[str, list[str]]:
        """What the check `kept out` says of the repository, as the messages of each path."""
        found: dict[str, list[str]] = {}
        for failure in gate_module("kept_out").check(folder):
            self.assertEqual(("kept out", 0), (failure.check, failure.line), f"{failure}")
            found.setdefault(failure.path, []).append(failure.message)
        return found

    def test_s049_a_file_that_the_top_gitignore_names_and_git_tracks_fails_by_its_name(self) -> None:
        folder = self.repository(
            {".gitignore": "*.log\n!kept.log\n", "README.md": "a\n", "kept.log": "named again by `!`\n"},
            forced=("app/run.log", "crates/a file of é.log"),
            untracked={"other.log": "ignored, and not tracked\n"},
        )
        found = self.lines(folder)
        self.assertEqual({"app/run.log", "crates/a file of é.log"}, set(found), f"{found}")
        for path, messages in found.items():
            self.assertEqual(1, len(messages), f"{path}: {messages}")
            self.assertIn("ignore", messages[0], "the line does not say that git is told to ignore the file")

    def test_s049_a_file_that_a_gitignore_of_a_folder_names_fails_too(self) -> None:
        folder = self.repository(
            {"harness/X/.gitignore": "node_modules/\nbuild/\n", "harness/X/main.js": "a\n", "build/at-the-top": "a\n"},
            forced=("harness/X/node_modules/a/index.js", "harness/X/build/out.bin"),
            untracked={"harness/X/node_modules/b.js": "ignored, and not tracked\n"},
        )
        found = self.lines(folder)
        self.assertEqual({"harness/X/node_modules/a/index.js", "harness/X/build/out.bin"}, set(found), f"{found}")

    def test_s049_a_file_under_data_keeps_its_one_line(self) -> None:
        folder = self.repository(
            {".gitignore": "/data/\n*.log\n"}, forced=("data/words.csv", "run.log"), untracked={}
        )
        found = self.lines(folder)
        self.assertEqual({"data/words.csv", "run.log"}, set(found), f"{found}")
        self.assertEqual(1, len(found["data/words.csv"]), f"the file under data/ has two lines: {found}")
        self.assertIn("data/", found["data/words.csv"][0])

    def only_the_repository_s_rule_counts(self, folder: Path, outside: str) -> None:
        """Of a tree that tracks `run.log`, which its `.gitignore` names, and `notes.txt`,
        which only a rule kept outside the repository's files names, the first alone fails."""
        asked = run(["git", "check-ignore", "--no-index", "-q", "notes.txt"], cwd=folder)
        self.assertEqual(0, asked.returncode, f"git does not read the rule of {outside} here: {said(asked)}")
        found = self.lines(folder)
        self.assertEqual({"run.log"}, set(found), f"{found}")

    def test_s049_a_file_that_only_the_clone_s_info_exclude_names_gets_no_line(self) -> None:
        folder = self.repository(
            {".gitignore": "*.log\n", "notes.txt": "a\n"}, forced=("run.log",), untracked={}
        )
        write(folder, ".git/info/exclude", "notes.txt\n")
        self.only_the_repository_s_rule_counts(folder, ".git/info/exclude")

    def test_s049_a_file_that_only_the_user_s_excludes_file_names_gets_no_line(self) -> None:
        folder = self.repository(
            {".gitignore": "*.log\n", "notes.txt": "a\n"}, forced=("run.log",), untracked={}
        )
        # The file lies in `.git/`, out of the way of what the tree holds, and git is told of
        # it through this process's environment, which the check's own git inherits. No
        # configuration of the user's is written.
        write(folder, ".git/the-users-ignore", "notes.txt\n")
        told = {
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.excludesFile",
            "GIT_CONFIG_VALUE_0": str(folder / ".git" / "the-users-ignore"),
        }
        with mock.patch.dict(os.environ, told):
            self.only_the_repository_s_rule_counts(folder, "core.excludesFile")

    # A session's log, or a trace, beside a harness: the rules of `harness/.gitignore`.

    def rule_of(self, path: str) -> str | None:
        """The file whose rule tells git to ignore `path` in this tree, or None where git is
        not told to. The user's own excludes file is left out; the clone's `info/exclude` is
        read by git all the same, and is what is returned where its rule is the one."""
        words = ["git", "-c", f"core.excludesFile={os.devnull}", "check-ignore", "--no-index", "-v", path]
        done = run(words, cwd=ROOT)
        self.assertIn(done.returncode, (0, 1), said(done))
        if done.returncode == 1:
            return None
        source, _, pattern = done.stdout.split("\t")[0].split(":", 2)
        return None if pattern.startswith("!") else source

    def test_s049_a_log_or_a_trace_beside_a_harness_is_ignored_by_the_rules_of_harness(self) -> None:
        for path in (
            "harness/X.9/pad.jsonl",
            "harness/X.9/log.jsonl",
            "harness/X.9/app/session.log",
            "harness/X.9/deep/log.ndjson",
        ):
            with self.subTest(path):
                self.assertEqual("harness/.gitignore", self.rule_of(path), f"git is not told by it to ignore {path}")

    # Passes with no rule at all: it holds what the rules may not reach.
    def test_s049_the_rules_of_harness_reach_no_result_list_code_or_other_folder(self) -> None:
        for path in (
            "harness/X.9/s001.json",
            "harness/X.9/statements.md",
            "harness/X.9/app/main.js",
            # Code that is named for a log, which a wider rule, as `log.*`, would name.
            "harness/X.9/app/src/log.rs",
            "harness/X.9/app/page/log.js",
            "acceptance/X.9/tool/trace.jsonl",
            "pipeline/x.jsonl",
        ):
            with self.subTest(path):
                source = self.rule_of(path)
                self.assertFalse(
                    source is not None and Path(source).name == ".gitignore",
                    f"a rule of {source} tells git to ignore {path}",
                )

    def test_s049_a_trace_tracked_beside_a_harness_gets_its_line_and_a_result_none(self) -> None:
        rules = ROOT / "harness" / ".gitignore"
        self.assertTrue(rules.is_file(), "there is no `harness/.gitignore`")
        folder = self.repository(
            {"harness/.gitignore": rules.read_text(), "harness/X.9/s001.json": "{}\n"},
            forced=("harness/X.9/pad.jsonl",),
            untracked={},
        )
        found = self.lines(folder)
        self.assertEqual({"harness/X.9/pad.jsonl"}, set(found), f"{found}")
        self.assertEqual(1, len(found["harness/X.9/pad.jsonl"]), f"{found}")

    # A name that differs from a rule only in the case of its letters, in a clone whose git
    # tells the case apart, as it does on a file system that does.

    def one_line_in_a_clone_that_tells_case(self, files: dict[str, str], path: str) -> None:
        """In a made repository with `files` and the force-added `path`, whose own
        configuration sets `core.ignorecase` to false, `path` alone gets one line. Git,
        asked without that option, has to leave `path` unnamed first."""
        folder = self.repository(files, forced=(path,), untracked={})
        self.git(folder, "config", "core.ignorecase", "false")
        asked = run(["git", "ls-files", "-ci", "--exclude-per-directory=.gitignore"], cwd=folder)
        self.assertEqual(0, asked.returncode, said(asked))
        self.assertEqual(
            "",
            asked.stdout,
            "git names the file here with no option given: either something outside the repository sets "
            "`core.ignorecase`, or the rules themselves name either case, and this test would show nothing",
        )
        found = self.lines(folder)
        self.assertEqual({path}, set(found), f"{found}")
        self.assertEqual(1, len(found[path]), f"{found}")

    def test_s049_a_name_in_another_case_than_a_rule_s_fails_where_the_clone_tells_case(self) -> None:
        self.one_line_in_a_clone_that_tells_case({".gitignore": "*.tmp\n", "README.md": "a\n"}, "notes.TMP")

    def test_s049_a_trace_in_another_case_fails_where_the_clone_tells_case(self) -> None:
        rules = ROOT / "harness" / ".gitignore"
        self.assertTrue(rules.is_file(), "there is no `harness/.gitignore`")
        self.one_line_in_a_clone_that_tells_case({"harness/.gitignore": rules.read_text()}, "harness/X.9/Trace.JSONL")


# ---------------------------------------------------------------------------------------
# What 50 and 51 share
# ---------------------------------------------------------------------------------------


def a_tool_test(body: str, name: str = "test_s001_tried") -> str:
    lines = "".join(f"        {line}\n" for line in body.splitlines())
    return (
        "import os\nimport sys\nimport time\nimport unittest\nfrom pathlib import Path\n\n\n"
        f"class Made(unittest.TestCase):\n    def {name}(self) -> None:\n{lines}"
    )


def pytest_test(body: str, name: str = "test_s001_tried") -> str:
    lines = "".join(f"    {line}\n" for line in body.splitlines())
    return f"import sys\nimport time\n\n\ndef {name}() -> None:\n{lines}"


FAILS = 'print("zz-printed-out")\nprint("zz-printed-err", file=sys.stderr)\nraise AssertionError("zz-the-" + "message")'
PRINTED = ("zz-printed-out", "zz-printed-err", "zz-the-message")


class Runs(Trees):
    """Made trees and the gate run in them. It has no test of its own."""

    def committed(self, made: tuple[Path, str], files: dict[str, str]) -> tuple[Path, str]:
        """The made tree with these files too, by their paths from its top, committed."""
        folder, _ = made
        for relative, text in files.items():
            write(folder, relative, text)
        for words in (["add", "-A"], [*IDENTITY, "commit", "-q", "-m", "more"]):
            done = run(["git", *words], cwd=folder)
            self.assertEqual(0, done.returncode, said(done))
        return folder, run(["git", "rev-parse", "HEAD"], cwd=folder).stdout.strip()

    def assert_named(self, lines: list[dict], log: str) -> None:
        """There is a failure of the check `tests`, and every one names the file."""
        mine = [line for line in lines if line["check"] == "tests"]
        self.assertTrue(mine, f"no failure of the tests: {lines}")
        for line in mine:
            self.assertIn(log, line["message"], "the failure does not name the file of what was printed")

    def printed(self, folder: Path, log: str) -> str:
        self.assertTrue((folder / log).is_file(), f"`{log}` was not written")
        return (folder / log).read_text()


# ---------------------------------------------------------------------------------------
# 50: what a failing test printed is kept
# ---------------------------------------------------------------------------------------


class Printed(Runs):
    def test_s050_what_the_runner_of_tool_printed_is_kept_with_the_failure_s_message(self) -> None:
        body = 'for n in range(3000):\n    print("zz-line", n)\nos.write(1, b"zz-written-straight\\n")\nos.write(2, b"zz-written-to-error\\n")\n' + FAILS
        made = self.tree(["test"], {"tool/test_made.py": a_tool_test(body)})
        _, lines = self.run_gate(made)
        log = "target/gate/F.9-tool.log"
        self.assert_named(lines, log)
        text = self.printed(made[0], log)
        for wanted in (*PRINTED, "zz-written-straight", "zz-written-to-error", "zz-line 0\n", "zz-line 2999\n"):
            self.assertIn(wanted, text, "the file does not hold all that the runner printed")

    def test_s050_each_unit_s_runner_has_its_own_file_and_one_of_pytest_is_kept(self) -> None:
        made = self.tree(
            ["test", "test"],
            {
                "tool/test_made.py": a_tool_test('self.fail("zz-of-tool")'),
                "speech/test_made.py": pytest_test(FAILS, "test_s002_tried"),
            },
        )
        _, lines = self.run_gate(made)
        for statement, log in ((1, "target/gate/F.9-tool.log"), (2, "target/gate/F.9-speech.log")):
            mine = [line["message"] for line in lines if line["message"].startswith(f"statement {statement}:")]
            self.assertTrue(mine, f"{lines}")
            self.assertTrue(all(log in message for message in mine), f"not named in: {mine}")
        speech = self.printed(made[0], "target/gate/F.9-speech.log")
        for wanted in PRINTED:
            self.assertIn(wanted, speech)
        self.assertNotIn("zz-of-tool", speech, "the file holds what another runner printed")
        tool = self.printed(made[0], "target/gate/F.9-tool.log")
        self.assertIn("zz-of-tool", tool)
        self.assertNotIn("zz-the-message", tool, "the file holds what another runner printed")

    def test_s050_what_the_runner_of_rust_printed_is_kept(self) -> None:
        package = '[package]\nname = "acceptance-F-9"\nversion = "0.0.0"\nedition = "2024"\npublish = false\n'
        source = (
            "#[test]\nfn s001_tried() {\n    println!(\"zz-printed-{}\", \"out\");\n"
            "    panic!(\"zz-the-{}\", \"message\");\n}\n"
        )
        made = self.tree(["test"], {"rust/Cargo.toml": package, "rust/src/lib.rs": source})
        folder = made[0]
        write(folder, "Cargo.toml", '[workspace]\nresolver = "3"\nmembers = ["acceptance/F.9/rust"]\n')
        write(folder, "rust-toolchain.toml", (ROOT / "rust-toolchain.toml").read_text())
        done = run(["cargo", "generate-lockfile", "--offline"], cwd=folder)
        self.assertEqual(0, done.returncode, said(done))
        ignore = (folder / ".gitignore").read_text() + "target/\n"
        made = self.committed(made, {".gitignore": ignore})
        _, lines = self.run_gate(made)
        log = "target/gate/F.9-rust.log"
        self.assert_named(lines, log)
        text = self.printed(folder, log)
        for wanted in ("zz-printed-out", "zz-the-message"):
            self.assertIn(wanted, text)

    def test_s050_the_message_of_a_failing_test_of_vitest_is_kept(self) -> None:
        source = (
            'import { expect, test } from "vitest";\n\n'
            'test("s001 tried", () => {\n  expect("zz-the-" + "message").toBe("another");\n});\n'
        )
        made = self.tree(["test"], {"web/made.test.ts": source})
        folder = made[0]
        # The tree has the interface's installed packages, and a `pnpm` that runs the vitest
        # among them from `app/`, as `pnpm --dir app exec vitest` does.
        (folder / "app").mkdir()
        (folder / "app" / "node_modules").symlink_to(ROOT / "app" / "node_modules")
        shim = folder.parent / "bin" / "pnpm"
        write(
            folder.parent,
            "bin/pnpm",
            f"#!{sys.executable}\nimport os\nimport sys\n\n"
            f"os.chdir({str(folder / 'app')!r})\n"
            "tool = os.path.join('node_modules', '.bin', 'vitest')\n"
            "os.execv(tool, [tool, *sys.argv[sys.argv.index('vitest') + 1 :]])\n",
        )
        shim.chmod(0o755)
        ignore = (folder / ".gitignore").read_text() + "/app/node_modules\n.vite/\n"
        made = self.committed(made, {".gitignore": ignore, "app/package.json": (ROOT / "app" / "package.json").read_text()})
        _, lines = self.run_gate(made)
        log = "target/gate/F.9-web.log"
        self.assert_named(lines, log)
        text = self.printed(folder, log)
        self.assertIn("zz-the-message", text, "the file does not say why the test failed")

    def test_s050_a_folder_that_cannot_be_run_names_the_file_too(self) -> None:
        made = self.tree(["test"], {"tool/test_made.py": 'raise RuntimeError("zz-cannot-load")\n\n\ndef test_s001_x():\n    pass\n'})
        _, lines = self.run_gate(made)
        log = "target/gate/F.9-tool.log"
        self.assert_named(lines, log)
        self.assertIn("zz-cannot-load", self.printed(made[0], log))

    def test_s050_a_later_run_s_file_takes_the_place_of_an_earlier_one_s(self) -> None:
        body = 'self.fail((Path(__file__).parents[3] / "data" / "word").read_text())'
        made = self.tree(["test"], {"tool/test_made.py": a_tool_test(body)})
        log = "target/gate/F.9-tool.log"
        for word in ("zz-first-run", "zz-second-run"):
            write(made[0], "data/word", word)
            self.run_gate(made)
            text = self.printed(made[0], log)
            self.assertIn(word, text)
        self.assertNotIn("zz-first-run", text, "an earlier run's output is still in the file")

    def test_s050_the_line_of_a_slow_test_that_failed_in_this_run_names_the_file(self) -> None:
        made = self.tree(["test, slow"], {"tool/test_made.py": a_tool_test(FAILS)})
        _, lines = self.run_gate(made, "--slow")
        log = "target/gate/F.9-tool.log"
        mine = [line for line in lines if "fails, by its result" in line["message"]]
        self.assertTrue(mine, f"{lines}")
        self.assert_named(lines, log)
        self.assertIn("zz-the-message", self.printed(made[0], log))

    def test_s050_the_file_is_no_change_to_git_where_target_is_not_ignored(self) -> None:
        made = self.tree(["test"], {"tool/test_made.py": a_tool_test(FAILS)})
        self.run_gate(made)
        self.printed(made[0], "target/gate/F.9-tool.log")
        done = run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=made[0])
        self.assertEqual("", done.stdout, "git sees what the gate wrote")


# ---------------------------------------------------------------------------------------
# 51: how long each part took
# ---------------------------------------------------------------------------------------

TIMES = "target/gate/times.json"
# The checks that a run of the gate has today. Each runs in the runs below, so each has its
# seconds, the ones whose figures no test reads too. A check that the gate gains later is one
# more among the keys, and fails nothing.
NAMED = {
    "documents",
    "work list",
    "roles",
    "rust",
    "web",
    "pipeline",
    "speech",
    "seams",
    "licences",
    "kept out",
    "network",
    "english",
}

# The four languages have a command each that only sleeps, so that each has a time of its own.
# The self-test and the check of licences sleep as well. These seconds are for the runs whose
# figures a test reads. Every later run of the gate runs these tests, so the other runs have
# the same parts and do not sleep.
SLEEPING = {"self-test": 0.6, "licences": 0.1, "rust": 0.1, "web": 0.9, "pipeline": 0.1, "speech": 0.1}
QUICK = dict.fromkeys(SLEEPING, 0.0)


def sleeping(seconds: dict[str, float]) -> str:
    """The patches that put these parts in the gate's place, each sleeping its seconds."""
    languages = {name: seconds[name] for name in ("rust", "web", "pipeline", "speech")}
    return (
        "import sys, time\n"
        "import importlib\n"
        "importlib.reload(toolchain)\n"
        "toolchain.ready = lambda root: None\n"
        "for _name in ('check_unread', 'check_skipped', 'check_settings'):\n"
        "    setattr(toolchain, _name, lambda *a, **k: [])\n"
        "toolchain.commands = lambda: [\n"
        "    toolchain.Command(name, (sys.executable, '-c', f'import time; time.sleep({seconds})'), '')\n"
        f"    for name, seconds in {languages!r}.items()\n"
        "]\n"
        f"selftest.run = lambda: time.sleep({seconds['self-test']}) or []\n"
        f"licences.check = lambda *a, **k: time.sleep({seconds['licences']}) or []\n"
    )


TOLD = re.compile(r"^gate: time: (.+): (\d+\.\d+)$", re.M)


class Times(Runs):
    def made(self, failing: bool = False) -> tuple[Path, str]:
        word = "self.fail('zz')" if failing else "pass"
        return self.tree(
            ["test", "test"],
            {
                "tool/test_made.py": a_tool_test("time.sleep(0.1)\n" + word),
                "speech/test_made.py": pytest_test("pass", "test_s002_tried"),
            },
        )

    def plain(self, made: tuple[Path, str], *arguments: str, seconds: dict[str, float] = QUICK):
        """The gate with the sleeping commands, its standard output as it is."""
        folder, commit = made
        env = dict(os.environ)
        env["PATH"] = f"{folder.parent / 'bin'}{os.pathsep}{env['PATH']}"
        words = [*arguments, "--tests", f"F.9={commit}"]
        return gate_patched(folder, words, env=env, patches=ONLY_THE_TESTS + sleeping(seconds))

    def times(self, folder: Path) -> dict:
        self.assertTrue((folder / TIMES).is_file(), f"`{TIMES}` was not written")
        return json.loads((folder / TIMES).read_text())

    def assert_shape(self, times: dict) -> None:
        self.assertEqual({"self-test", "checks", "tests"}, set(times), f"{times}")
        self.assertLessEqual(NAMED, set(times["checks"]), f"{times}")
        self.assertEqual({"F.9"}, set(times["tests"]), f"{times}")
        self.assertEqual({"tool", "speech"}, set(times["tests"]["F.9"]), f"{times}")
        every = [times["self-test"], *times["checks"].values(), *times["tests"]["F.9"].values()]
        self.assertTrue(all(isinstance(s, (int, float)) and s >= 0 for s in every), f"{times}")

    def test_s051_a_file_holds_the_seconds_of_each_part(self) -> None:
        made = self.made()
        done = self.plain(made, seconds=SLEEPING)
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual("", done.stdout, "something was printed to standard output")
        self.assertEqual("", done.stderr, "without --times nothing is said where there is no terminal")
        times = self.times(made[0])
        self.assert_shape(times)
        # Each lower bound rests on a sleep, so it holds however loaded the machine is. Each
        # comparison is between a part that sleeps at least 0.6 s longer and one that does not.
        self.assertGreaterEqual(times["self-test"], 0.55)
        self.assertGreaterEqual(times["checks"]["licences"], 0.09)
        self.assertLess(times["checks"]["documents"], times["self-test"], f"documents has not a time of its own: {times}")
        self.assertGreaterEqual(times["checks"]["web"], 0.85)
        for name in ("rust", "pipeline", "speech"):
            self.assertGreaterEqual(times["checks"][name], 0.09, f"{times}")
            self.assertLess(times["checks"][name], times["checks"]["web"], f"{name} has not a time of its own: {times}")
        self.assertGreaterEqual(times["tests"]["F.9"]["tool"], 0.09)
        status = run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=made[0])
        self.assertEqual("", status.stdout, "git sees what the gate wrote")

    def test_s051_a_run_that_fails_writes_it_too_and_takes_the_place_of_an_earlier_one_s(self) -> None:
        made = self.made(failing=True)
        write(made[0], TIMES, '{"zz": "of an earlier run"}\n')
        done = self.plain(made)
        self.assertEqual(1, done.returncode, said(done))
        self.assert_shape(self.times(made[0]))

    def test_s051_the_flag_times_prints_the_same_on_standard_error(self) -> None:
        made = self.made(failing=True)
        without = self.plain(made)
        done = self.plain(made, "--times", seconds=SLEEPING)
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual(without.stdout, done.stdout, "standard output differs with --times")
        times = self.times(made[0])
        wanted = {"self-test": times["self-test"], **times["checks"]}
        for unit, runners in times["tests"].items():
            wanted.update({f"{unit} {runner}": seconds for runner, seconds in runners.items()})
        told = TOLD.findall(done.stderr)
        self.assertEqual(len(wanted), len(told), f"not one line to each time: {done.stderr}")
        self.assertEqual(set(wanted), {name for name, _ in told}, f"{done.stderr}")
        for name, seconds in told:
            self.assertAlmostEqual(wanted[name], float(seconds), delta=0.051, msg=f"{name}: {done.stderr}")


if __name__ == "__main__":
    unittest.main()
