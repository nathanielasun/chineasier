"""Statements 21 to 27 of unit 00.a: the gate and the tools of each language."""

from __future__ import annotations

import os
import shlex
import shutil
import stat
import sys
import tempfile
import unittest
from pathlib import Path

from scaffold import (
    Copy,
    ROOT,
    gate_failures,
    gate_module,
    reset,
    run,
    said,
    set_up_copy,
    without_any_tests,
    without_own_tests,
    write,
)

CHECKS = ("rust", "web", "pipeline", "speech")
BANNED = {"install", "add", "sync", "fetch", "update", "upgrade", "dlx", "npx", "pip", "i", "ci", "init", "create"}


def by_check() -> dict[str, list]:
    found: dict[str, list] = {name: [] for name in CHECKS}
    for command in gate_module("toolchain").commands():
        found.setdefault(command.check, []).append(command)
    return found


def position(commands: list, *needles: str) -> int:
    """The place of the first command with every needle as one of its words, or -1."""
    for place, command in enumerate(commands):
        if all(any(word == needle or word.endswith("/" + needle) for word in command.words) for needle in needles):
            return place
    return -1


class Checks(unittest.TestCase):
    def test_s021_checks_prints_the_commands_and_runs_none(self) -> None:
        found = by_check()
        self.assertEqual(set(CHECKS), {name for name, commands in found.items() if commands})
        rust = found["rust"]
        places = [
            position(rust, "fmt"),
            position(rust, "clippy"),
            position(rust, "test", "--workspace"),
            position(rust, "bindings", "--check"),
        ]
        self.assertTrue(all(place >= 0 for place in places), f"a command of rust is missing: {places}")
        self.assertEqual(sorted(places), places, "the commands of rust are not in the order formatter, clippy, tests, bindings")
        self.assertIn("--check", rust[places[0]].words, "the formatter must only check")
        clippy = rust[places[1]].words
        self.assertTrue(
            any(word in ("-Dwarnings", "--deny=warnings") for word in clippy)
            or any(a in ("-D", "--deny") and b == "warnings" for a, b in zip(clippy, clippy[1:])),
            "clippy does not refuse warnings",
        )
        tests = rust[places[2]].words
        excluded = [b for a, b in zip(tests, tests[1:]) if a == "--exclude"]
        self.assertTrue(any(name.startswith("acceptance-") for name in excluded), "the acceptance packages are not left out")
        for tool in ("prettier", "eslint", "svelte-check", "vitest"):
            self.assertGreaterEqual(position(found["web"], tool), 0, f"web has no {tool}")
        self.assertEqual(
            sorted(position(found["web"], tool) for tool in ("prettier", "eslint", "svelte-check", "vitest")),
            [position(found["web"], tool) for tool in ("prettier", "eslint", "svelte-check", "vitest")],
        )
        for name in ("pipeline", "speech"):
            commands = found[name]
            order = [position(commands, "ruff", "format"), position(commands, "ruff", "check"), position(commands, "mypy"), position(commands, "pytest")]
            self.assertTrue(all(place >= 0 for place in order), f"{name} lacks a command: {order}")
            self.assertEqual(sorted(order), order, f"{name} is not in the order ruff format, ruff check, mypy, pytest")

        # What the command prints: one line to a command, "name: command", and nothing run.
        shims = Path(tempfile.mkdtemp(prefix="shims-"))
        marker = shims / "ran"
        try:
            for name in ("cargo", "pnpm", "uv", "npx", "node", "rustfmt", "ruff", "mypy", "pytest", "prettier", "eslint", "vitest"):
                shim = shims / name
                shim.write_text(f"#!/bin/sh\necho {name} >> {shlex.quote(str(marker))}\nexit 0\n")
                shim.chmod(shim.stat().st_mode | stat.S_IEXEC)
            git = shutil.which("git")
            self.assertIsNotNone(git)
            env = dict(os.environ)
            env["PATH"] = f"{shims}{os.pathsep}{Path(str(git)).parent}"
            done = run([sys.executable, "tools/gate", "--checks"], env=env)
            self.assertEqual(0, done.returncode, said(done))
            self.assertFalse(marker.exists(), "--checks ran a tool: " + (marker.read_text() if marker.exists() else ""))
        finally:
            shutil.rmtree(shims, ignore_errors=True)
        lines = [line for line in done.stdout.splitlines() if line.strip()]
        listed = [command for name in CHECKS for command in found[name]]
        self.assertEqual(len(listed), len(lines), "--checks does not print one line to a command")
        for line in lines:
            name, colon, rest = line.partition(": ")
            self.assertEqual(": ", colon, f"not 'name: command': {line!r}")
            self.assertIn(name, CHECKS)
        for command in listed:
            words = list(command.words)
            hit = False
            for line in lines:
                name, _, rest = line.partition(": ")
                try:
                    printed = shlex.split(rest)
                except ValueError:
                    continue
                for start in range(len(printed) - len(words) + 1):
                    if name == command.check and printed[start : start + len(words)] == words:
                        hit = True
            self.assertTrue(hit, f"{command.check}: {words} is not printed")

    def test_s022_no_command_of_that_list_can_reach_the_network(self) -> None:
        found = by_check()
        total = 0
        for name, commands in found.items():
            for command in commands:
                total += 1
                words = command.words
                shown = f"{name}: {' '.join(words)}"
                self.assertFalse(BANNED & set(words[1:3]), f"{shown} installs something")
                if words[0] == "cargo":
                    verb = next(word for word in words[1:] if not word.startswith("+"))
                    if verb != "fmt":
                        self.assertIn("--locked", words, shown)
                        self.assertIn("--offline", words, shown)
                if words[0] == "uv":
                    self.assertIn("--offline", words, shown)
                    self.assertIn("--no-sync", words, shown)
                self.assertNotIn(words[0], ("npx", "pip", "pip3"), shown)
        self.assertGreaterEqual(total, 4 + 4 + 4 + 4, "the list holds fewer commands than the statement names")

    def test_s023_where_the_dependencies_have_not_been_installed_the_gate_gives_no_verdict(self) -> None:
        with Copy() as folder:
            # The copy's gate would otherwise run this very test again, and so without end.
            without_own_tests(folder)
            for options in ([], ["--json"]):
                done = run([sys.executable, "tools/gate", *options], cwd=folder)
                self.assertEqual(2, done.returncode, said(done))
                self.assertIn("python3 tools/setup", done.stderr)
                self.assertEqual("", done.stdout, "something was printed to standard output")
            reason = gate_module("toolchain").ready(folder)
            self.assertIsInstance(reason, str)
            self.assertTrue(reason)
        self.assertIsNone(gate_module("toolchain").ready(ROOT), "the working tree is installed, and ready says not")

    # -- Slow: each puts a fault into a copy of the tree, where setup has been run. -------

    # What the gate said of the shared copy before any fault, with the copy it was said of.
    # One run serves every fault: see `_faulted` and `tearDownClass`.
    _clean: tuple[Path, list[dict]] | None = None

    @staticmethod
    def _bare_copy() -> Path:
        """The shared copy as it was set up, with the acceptance tests of no unit: statements
        24 to 27 are of the tools and of a unit the test writes itself, and the tests of the
        joined units would only be run again in every run of the copy's gate."""
        folder = set_up_copy()
        reset(folder)
        without_any_tests(folder)
        return folder

    def _faulted(self, files: dict[str, str], check: str, appended: bool = False) -> None:
        """Puts a fault into a copy where setup has been run. With `appended`, each text is
        added to the end of the file, which must be there already. A copy has nothing
        fetched, which the gate is told.

        The gate is run on the copy without a fault once for the process, and not once for
        each fault. `reset` keeps what is ignored, so an earlier fault can leave something in
        a cache. Two things keep that from passing for a later fault's failure: the line must
        be on the file the fault was put into, and `tearDownClass` runs the copy without a
        fault once more, after the last of them."""
        folder = self._bare_copy()
        try:
            if Checks._clean is None or Checks._clean[0] != folder:
                Checks._clean = (folder, gate_failures(folder, "--no-data")[1])
            before = Checks._clean[1]
            self.assertEqual([], [f for f in before if f["check"] == check], "the copy fails before the fault")
            for relative, text in files.items():
                if appended:
                    text = (folder / relative).read_text() + text
                write(folder, relative, text)
            status, after = gate_failures(folder, "--no-data")
            self.assertEqual(1, status)
            mine = [f for f in after if f["check"] == check]
            self.assertTrue(mine, f"no line of check {check!r} for the fault")
            on_file = [f for f in mine if f["path"] in files]
            self.assertTrue(on_file, f"no line is on the file of the fault: {mine}")
            if check == "rust":
                # The fault is in a file that the crate compiles, so one line is both on that
                # file and a tool's own, and not the one that says that no target compiles it.
                tools = [f for f in on_file if "compiles this file" not in f["message"]]
                self.assertTrue(tools, f"no tool's own line is on the file of the fault: {mine}")
        finally:
            reset(folder)

    @classmethod
    def tearDownClass(cls) -> None:
        """Where a fault was put in: the copy, with every fault taken back, still fails no
        check of a language. A failure here fails the whole folder of tests."""
        if Checks._clean is None:
            return
        Checks._clean = None
        folder = cls._bare_copy()
        try:
            _, after = gate_failures(folder, "--no-data")
        finally:
            reset(folder)
        left = [f for f in after if f["check"] in CHECKS]
        if left:
            raise AssertionError(f"after the faults were taken back the copy still fails: {left}")

    LESSON = "crates/lesson/src/lib.rs"

    def test_s024_a_rust_file_that_the_formatter_would_change(self) -> None:
        self._faulted({self.LESSON: "\npub   fn   ugly ( )  ->  u8 {   1   }\n"}, "rust", appended=True)

    def test_s024_a_clippy_warning(self) -> None:
        text = "\npub fn length(items: &Vec<u8>) -> usize {\n    items.len()\n}\n"
        self._faulted({self.LESSON: text}, "rust", appended=True)

    def test_s024_a_failing_test_of_a_crate(self) -> None:
        text = (
            "\n#[cfg(test)]\nmod fault {\n    fn two() -> u8 {\n        2\n    }\n\n"
            "    #[test]\n    fn fails() {\n        assert_eq!(two(), 3);\n    }\n}\n"
        )
        self._faulted({self.LESSON: text}, "rust", appended=True)

    def test_s025_a_file_that_prettier_would_change(self) -> None:
        self._faulted({"app/src/lib/ugly.ts": "export   const    ugly  =   1\n"}, "web")

    def test_s025_an_eslint_error(self) -> None:
        self._faulted({"app/src/lib/lint.ts": "debugger;\nexport const lint = 1;\n"}, "web")

    def test_s025_a_type_error_that_svelte_check_finds(self) -> None:
        self._faulted({"app/src/lib/typed.ts": 'export const typed: number = "text";\n'}, "web")

    def test_s025_a_failing_vitest_test(self) -> None:
        text = 'import { expect, test } from "vitest";\n\ntest("fails", () => {\n  expect(1 + 1).toBe(3);\n});\n'
        self._faulted({"app/src/lib/broken.test.ts": text}, "web")

    def _python_faults(self, package: str) -> dict[str, dict[str, str]]:
        source = f"{package}/src/{package}"
        return {
            "format": {f"{source}/ugly.py": "ugly: int   =  1\n"},
            "lint": {f"{source}/lint.py": "import os\n"},
            "type": {f"{source}/typed.py": 'typed: int = "text"\n'},
            "test": {f"{package}/tests/test_fault.py": "def test_fault() -> None:\n    assert 1 + 1 == 3\n"},
        }

    def test_s026_pipeline_a_file_that_ruff_would_format(self) -> None:
        self._faulted(self._python_faults("pipeline")["format"], "pipeline")

    def test_s026_pipeline_a_lint_error(self) -> None:
        self._faulted(self._python_faults("pipeline")["lint"], "pipeline")

    def test_s026_pipeline_a_type_error_that_mypy_finds(self) -> None:
        self._faulted(self._python_faults("pipeline")["type"], "pipeline")

    def test_s026_pipeline_a_failing_pytest_test(self) -> None:
        self._faulted(self._python_faults("pipeline")["test"], "pipeline")

    def test_s026_speech_a_file_that_ruff_would_format(self) -> None:
        self._faulted(self._python_faults("speech")["format"], "speech")

    def test_s026_speech_a_lint_error(self) -> None:
        self._faulted(self._python_faults("speech")["lint"], "speech")

    def test_s026_speech_a_type_error_that_mypy_finds(self) -> None:
        self._faulted(self._python_faults("speech")["type"], "speech")

    def test_s026_speech_a_failing_pytest_test(self) -> None:
        self._faulted(self._python_faults("speech")["test"], "speech")

    def test_s027_failing_acceptance_tests_in_the_four_folders_fail_the_gate(self) -> None:
        folder = self._bare_copy()
        try:
            lines = self._put_unit(folder, passing=False)
            status, failures = gate_failures(folder, "--no-data", "--tests", f"99.1={self._commit(folder)}")
            mine = [f for f in failures if f["path"].startswith("acceptance/99.1")]
            self.assertEqual(1, status)
            for number in (1, 2, 3, 4):
                self.assertTrue(
                    [f for f in mine if f["line"] == lines[number] and f["check"] == "tests"],
                    f"no failure on the line of statement {number}: {mine}",
                )
            self.assertFalse([f for f in mine if f["line"] == lines[5]], "a test that waits was run")
        finally:
            reset(folder)

    def test_s027_the_same_tests_passing_fail_nothing(self) -> None:
        folder = self._bare_copy()
        try:
            self._put_unit(folder, passing=True)
            _, failures = gate_failures(folder, "--no-data", "--tests", f"99.1={self._commit(folder)}")
            mine = [f for f in failures if f["path"].startswith("acceptance/99.1")]
            self.assertEqual([], mine)
        finally:
            reset(folder)

    @staticmethod
    def _commit(folder: Path) -> str:
        words = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        run(["git", "add", "-A", "acceptance/99.1", "Cargo.toml"], cwd=folder)
        done = run([*words, "commit", "-q", "-m", "tests of 99.1", "--", "acceptance/99.1", "Cargo.toml"], cwd=folder)
        assert done.returncode == 0, said(done)
        return run(["git", "rev-parse", "HEAD"], cwd=folder).stdout.strip()

    @staticmethod
    def _put_unit(folder: Path, passing: bool) -> dict[int, int]:
        """Writes the list of unit 99.1 and puts it, and the unit `99.2` that its fifth statement
        waits for, into the copy's work list: the real work list holds no unit of these names and,
        by its naming, never will, so that the joining of a real unit changes nothing here. The
        list has a test in each of the four folders for statements 1 to 4 and a test of statement 5
        that waits for a unit not joined. Returns the line of each statement. A test of the
        statements that wait always fails."""
        outcome = "true" if passing else "false"
        titles = ["rust", "web", "pipeline", "speech"]
        text = "# `99.1` A trial of the four folders\n\n"
        lines: dict[int, int] = {}
        for number, name in enumerate(titles, 1):
            lines[number] = text.count("\n") + 1
            text += f"{number}. **A test in {name}** runs.\n   - test\n"
        lines[5] = text.count("\n") + 1
        text += "5. **A test that waits** is not run.\n   - test, waits for `99.2`\n"
        write(folder, "acceptance/99.1/statements.md", text)
        entry = "- reads: README: \"Feasibility tests\"\n- writes: `harness/99.1/`\n- needs: `00.a`\n- class: routine\n"
        listing = folder / "docs/orchestration/work-list.md"
        added = f"### `99.1` A trial of the four folders\n\n{entry}\n### `99.2` A unit not joined\n\n{entry}\n"
        listing.write_text(listing.read_text().replace("### `F.7`", added + "### `F.7`", 1))
        write(
            folder,
            "acceptance/99.1/rust/Cargo.toml",
            '[package]\nname = "acceptance-99-1"\nversion = "0.0.0"\nedition = "2024"\npublish = false\n',
        )
        body = (
            f"#[test]\nfn s001_runs() {{\n    assert!({outcome});\n}}\n\n"
            "#[test]\nfn s005_waits() {\n    assert!(false);\n}\n"
        )
        write(folder, "acceptance/99.1/rust/src/lib.rs", body)
        ts = (
            'import { expect, test } from "vitest";\n\n'
            f'test("s002 runs", () => {{\n  expect({outcome}).toBe(true);\n}});\n\n'
            'test("s005 waits", () => {\n  expect(false).toBe(true);\n});\n'
        )
        write(folder, "acceptance/99.1/web/trial.test.ts", ts)
        for number, package in ((3, "pipeline"), (4, "speech")):
            py = (
                f"def test_s00{number}_runs() -> None:\n    assert {outcome.capitalize()}\n\n\n"
                "def test_s005_waits() -> None:\n    assert False\n"
            )
            write(folder, f"acceptance/99.1/{package}/test_trial.py", py)
        manifest = (folder / "Cargo.toml").read_text()
        (folder / "Cargo.toml").write_text(manifest.replace("members = [", 'members = [\n    "acceptance/99.1/rust",', 1))
        run(["cargo", "metadata", "--offline", "--format-version", "1"], cwd=folder)  # puts the lock file right
        return lines
