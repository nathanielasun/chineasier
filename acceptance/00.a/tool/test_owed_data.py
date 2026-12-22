"""Statement 48 of unit 00.a: a test that skips itself for a fetched file.

Such a test fails. Only where the gate is told with `--no-data` that the tree has nothing
fetched, and the file is not there, is it owed; and a package's own test is then passed over.
Each case is tried on one tree twice, without the option and with it.

Each test makes a small tree of its own: a repository that holds a copy of the gate, a work
list with the made-up unit `F.9`, and that unit's folder, or, for the packages' own tests,
the two packages with their tests and no unit. The gate's own `main` is run there
through `gate_patched`, with the checks of everything but the acceptance tests left out.

The made-up unit's tests under `pipeline/` and `speech/` are run by the real pytest, so that
the report the gate reads is pytest's own. Nothing is installed for it: a stand-in for `uv`,
first on the path, hands the gate's command to the pytest that this tree's package already
has. For the packages' own tests the gate's check of the tools is left in, and of its
commands only the two that run pytest.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scaffold import ROOT, gate_patched, run, said, write

TITLE = "A made-up unit"

SHIM = f"""#!{sys.executable}
import os
import sys

words = sys.argv[1:]
# The acceptance tests are run from the top with `--project`, a package's own from its folder.
if "--project" in words:
    package = words[words.index("--project") + 1]
else:
    package = os.path.basename(os.getcwd())
python = os.path.join({str(ROOT)!r}, package, ".venv", "bin", "python")
os.execv(python, [python, "-m", "pytest", *words[words.index("pytest") + 1 :]])
"""

# The other checks of the gate say nothing of a tree as small as these.
ONLY_THE_TESTS = (
    "import documents, worklist, roles, seams, english\n"
    "for module in (documents, worklist, roles, seams, english, licences, kept_out, network):\n"
    "    module.check = lambda *a, **k: []\n"
)

# The check of the tools is put back, which `gate_patched` had taken out, with the commands of
# pytest alone.
THE_PACKAGES_TESTS = (
    "import importlib\n"
    "importlib.reload(toolchain)\n"
    "toolchain.ready = lambda root: None\n"
    "listed = toolchain.commands()\n"
    "toolchain.commands = lambda: [c for c in listed if 'pytest' in c.words]\n"
)

PACKAGES = ("pipeline", "speech")

HEAD = """from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
"""


def skips(name: str, reason: str) -> str:
    return f"\n\ndef {name}() -> None:\n    pytest.skip({reason!r})\n"


def passes(name: str) -> str:
    return f"\n\ndef {name}() -> None:\n    pass\n"


def fails(name: str) -> str:
    return f"\n\ndef {name}() -> None:\n    raise AssertionError('it does not hold')\n"


def cases(name: str, *what: str) -> str:
    """A parametrised test with a case for each of `what`, in that order: `pass`, `fail`, or
    the reason that the case skips with."""
    return (
        f"\n\n@pytest.mark.parametrize('what', {list(what)!r})\n"
        f"def {name}(what: str) -> None:\n"
        "    if what == 'fail':\n"
        "        raise AssertionError('it does not hold')\n"
        "    if what != 'pass':\n"
        "        pytest.skip(what)\n"
    )


class Trees(unittest.TestCase):
    """What makes the trees and runs the gate in them. It has no test of its own."""

    def tree(
        self,
        statements: list[str],
        files: dict[str, str],
        there: tuple[str, ...] = (),
        packages: dict[str, str] | None = None,
    ) -> tuple[Path, str]:
        """A made tree with one statement for each of `statements`, each the line that says
        how it is tried, the files of tests, and the files `there`. With `packages`, each
        of its files is one of a package's own, and each package has a test that passes
        as well. Returns it with the commit that holds it."""
        holder = Path(tempfile.mkdtemp(prefix="chineasier-00a-data-")).resolve()
        self.addCleanup(shutil.rmtree, holder, True)
        folder = holder / "tree"
        shutil.copytree(
            ROOT / "tools" / "gate",
            folder / "tools" / "gate",
            ignore=shutil.ignore_patterns("__pycache__", "results"),
        )
        write(folder, ".gitignore", "/data/\n__pycache__/\n.pytest_cache/\n")
        write(folder, "docs/orchestration/work-list.md", f"## Made\n\n### `F.9` {TITLE}\n")
        listed = "".join(
            f"{number}. **Case {number}** holds.\n   - {how}\n" for number, how in enumerate(statements, 1)
        )
        if statements:
            write(folder, "acceptance/F.9/statements.md", f"# `F.9` {TITLE}\n\n{listed}")
        for relative, text in files.items():
            write(folder, f"acceptance/F.9/{relative}", text)
        if packages is not None:
            for package in PACKAGES:
                write(folder, f"{package}/pyproject.toml", (ROOT / package / "pyproject.toml").read_text())
                write(folder, f"{package}/tests/test_passing.py", "def test_passing() -> None:\n    pass\n")
            for relative, text in packages.items():
                write(folder, relative, text)
        for relative in there:
            write(folder, relative, "there\n")
        shim = holder / "bin" / "uv"
        write(holder, "bin/uv", SHIM)
        shim.chmod(0o755)
        identity = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        for words in (["init", "-q"], ["add", "-A"], [*identity, "commit", "-q", "-m", "made"]):
            done = run(["git", *words], cwd=folder)
            self.assertEqual(0, done.returncode, said(done))
        return folder, run(["git", "rev-parse", "HEAD"], cwd=folder).stdout.strip()

    def run_gate(
        self, made: tuple[Path, str], *arguments: str, patches: str = ""
    ) -> tuple[subprocess.CompletedProcess[str], list[dict]]:
        """Runs the gate in a made tree. Returns how it ended and the lines it printed."""
        folder, commit = made
        env = dict(os.environ)
        env["PATH"] = f"{folder.parent / 'bin'}{os.pathsep}{env['PATH']}"
        words = ["--json", "--owed", *arguments]
        if (folder / "acceptance" / "F.9").is_dir():
            words += ["--tests", f"F.9={commit}"]
        done = gate_patched(folder, words, env=env, patches=ONLY_THE_TESTS + patches)
        self.assertIn(done.returncode, (0, 1), said(done))
        return done, json.loads(done.stdout)

    def gate(
        self, made: tuple[Path, str], *arguments: str, patches: str = ""
    ) -> tuple[subprocess.CompletedProcess[str], dict[int, list[str]], dict[int, list[str]]]:
        """Runs the gate on the made-up unit. Returns how it ended, the failures and what is
        owed, each as the messages of each statement."""
        done, lines = self.run_gate(made, *arguments, patches=patches)
        failures: dict[int, list[str]] = {}
        owed: dict[int, list[str]] = {}
        for line in lines:
            # A slow test's failure is told by its result, on the result's own file.
            match = re.match(r"statement (\d+)(?: of `F\.9`)?:?,? (.*)", line["message"], re.S)
            self.assertIsNotNone(match, f"a line that is of no statement: {line}")
            assert match is not None
            self.assertRegex(line["path"], r"^(acceptance|tools/gate/results)/F\.9/", f"{line}")
            into = owed if line["check"] == "owed" else failures
            into.setdefault(int(match.group(1)), []).append(match.group(2))
        return done, failures, owed

    def assert_needed(self, failures: dict[int, list[str]], number: int, path: str) -> None:
        """The line of a failure without the option, for a file that is not there."""
        text = " ".join(failures.get(number, []))
        self.assertIn(path, text, f"statement {number} fails with no line that names what is needed: {failures}")
        self.assertIn("--no-data", text, "the line does not say that the gate may be told nothing is fetched")
        self.assertNotIn("is there", text)

    def assert_there(self, failures: dict[int, list[str]], number: int, name: str) -> None:
        text = " ".join(failures.get(number, []))
        self.assertIn(name, text, f"{failures}")
        self.assertRegex(text, r"skip", "the line does not say that the test skipped")
        self.assertRegex(text, r"is there", "the line does not say that the file is there")
        self.assertNotIn("not there", text)

    def assert_fails_without_the_option(self, made: tuple[Path, str], numbers: set[int]) -> dict[int, list[str]]:
        done, failures, owed = self.gate(made)
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual(numbers, set(failures), f"without --no-data: {failures}")
        self.assertEqual({}, owed, "without --no-data nothing is owed for data")
        return failures

    def assert_owed_for(self, owed: dict[int, list[str]], number: int, path: str) -> None:
        lines = owed.get(number, [])
        self.assertEqual(1, len(lines), f"not one owed line for statement {number}: {owed}")
        self.assertIn(path, lines[0], "the owed line does not name the path that is needed")


class Made(Trees):
    def test_s048_a_file_that_is_not_there_fails_and_is_owed_only_with_no_data(self) -> None:
        model = "data/speech/models/missing.onnx"
        table = "data/sources/missing.tsv"
        made = self.tree(
            ["test", "test"],
            {
                "speech/test_one.py": HEAD + skips("test_s001_model", f"needs data: {model}"),
                "pipeline/test_two.py": HEAD + skips("test_s002_table", f"needs data: {table}"),
            },
        )
        failures = self.assert_fails_without_the_option(made, {1, 2})
        self.assert_needed(failures, 1, model)
        self.assert_needed(failures, 2, table)
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual({}, failures)
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual({1, 2}, set(owed))
        self.assert_owed_for(owed, 1, model)
        self.assert_owed_for(owed, 2, table)

    def test_s048_a_skip_for_a_file_that_is_there_fails_with_the_option_and_without(self) -> None:
        model = "data/speech/models/there.onnx"
        table = "data/sources/there.tsv"
        made = self.tree(
            ["test", "test", "test"],
            {
                "speech/test_one.py": HEAD
                + skips("test_s001_model", f"needs data: {model}")
                + skips("test_s003_control", "needs data: data/missing.bin"),
                "pipeline/test_two.py": HEAD + skips("test_s002_table", f"needs data: {table}"),
            },
            there=(model, table),
        )
        without = self.assert_fails_without_the_option(made, {1, 2, 3})
        self.assert_needed(without, 3, "data/missing.bin")
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual({1, 2}, set(failures), f"{failures}")
        self.assertEqual({3}, set(owed), f"{owed}")
        for lines in (without, failures):
            self.assert_there(lines, 1, "test_s001_model")
            self.assert_there(lines, 2, "test_s002_table")

    def test_s048_the_gate_looks_from_the_top_of_the_tree_wherever_it_is_started(self) -> None:
        made = self.tree(
            ["test", "test"],
            {
                "speech/test_one.py": HEAD
                + skips("test_s001_in_the_tree", "needs data: data/in-the-tree.bin")
                + skips("test_s002_elsewhere", "needs data: data/elsewhere.bin"),
            },
            there=("data/in-the-tree.bin",),
        )
        elsewhere = made[0].parent / "elsewhere"
        write(elsewhere, "data/elsewhere.bin", "there\n")
        moved = f"import os\nos.chdir({str(elsewhere)!r})\n"
        _, failures, owed = self.gate(made, patches=moved)
        self.assertEqual({1, 2}, set(failures), f"{failures}")
        self.assertEqual({}, owed)
        self.assert_there(failures, 1, "test_s001_in_the_tree")
        self.assert_needed(failures, 2, "data/elsewhere.bin")
        done, failures, owed = self.gate(made, "--no-data", patches=moved)
        self.assertEqual({1}, set(failures), said(done))
        self.assert_owed_for(owed, 2, "data/elsewhere.bin")
        self.assertEqual({2}, set(owed))

    def assert_each_fails(self, reasons: list[str], there: tuple[str, ...] = ()) -> None:
        """Statement 1 is owed with `--no-data`, and each reason after it is that of a
        statement which fails. The first shows that the gate tells the two apart."""
        source = HEAD + skips("test_s001_control", "needs data: data/missing.bin")
        for number, reason in enumerate(reasons, 2):
            source += skips(f"test_s{number:03d}_reason", reason)
        made = self.tree(["test"] * (len(reasons) + 1), {"speech/test_one.py": source}, there=there)
        every = set(range(1, len(reasons) + 2))
        self.assert_needed(self.assert_fails_without_the_option(made, every), 1, "data/missing.bin")
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual(1, done.returncode, said(done))
        passed_over = [reason for number, reason in enumerate(reasons, 2) if number not in failures]
        self.assertEqual([], passed_over, "these reasons did not fail their statement")
        self.assertNotIn(1, failures)
        self.assertEqual({1}, set(owed), f"owed beside the control: {owed}")

    def test_s048_a_reason_of_another_form_fails_as_a_skip_does(self) -> None:
        self.assert_each_fails(
            [
                "the model is missing",
                "data/speech/models/missing.onnx",
                "needs data:data/missing.bin",
                "Needs data: data/missing.bin",
                "needs  data: data/missing.bin",
                "needs a file: data/missing.bin",
                "the model: needs data: data/missing.bin",
                "needs data: ",
                "",
            ]
        )

    def test_s048_words_after_a_path_fail(self) -> None:
        # Spaces and line ends at the very end of a reason are not in pytest's report.
        self.assert_each_fails(
            [
                "needs data: data/x.onnx, run fetch",
                "needs data: data/missing.bin (run fetch)",
                "needs data: data/missing.bin and data/other.bin",
                "needs data: data/missing.bin\nrun fetch",
            ]
        )

    def test_s048_a_path_that_does_not_begin_data_or_is_absolute_fails(self) -> None:
        self.assert_each_fails(
            [
                "needs data: models/missing.bin",
                "needs data: speech/data/missing.bin",
                "needs data: datafiles/missing.bin",
                "needs data: ./data/missing.bin",
                "needs data: data",
                "needs data: data\\missing.bin",
                "needs data: /data/missing.bin",
                "needs data: /nowhere/data/missing.bin",
            ]
        )

    def test_s048_a_path_with_dots_that_climb_fails(self) -> None:
        self.assert_each_fails(
            [
                "needs data: data/../missing.bin",
                "needs data: data/speech/../../missing.bin",
                "needs data: data/speech/../missing.bin",
                "needs data: data/..",
                "needs data: data/speech/../there.bin",
            ],
            there=("data/there.bin",),
        )

    def test_s048_a_folder_a_broken_link_and_a_file_through_a_link_are_there(self) -> None:
        paths = ["data/folder", "data/broken.bin", "data/link.bin", "data/linked/held.bin"]
        source = HEAD + skips("test_s001_control", "needs data: data/missing.bin")
        for number, path in enumerate(paths, 2):
            source += skips(f"test_s{number:03d}_there", f"needs data: {path}")
        made = self.tree(["test"] * 5, {"speech/test_one.py": source}, there=("data/folder/inside.bin",))
        data = made[0] / "data"
        kept = made[0].parent / "kept"
        write(kept, "held.bin", "there\n")
        (data / "broken.bin").symlink_to(made[0].parent / "nowhere")
        (data / "link.bin").symlink_to(kept / "held.bin")
        (data / "linked").symlink_to(kept, target_is_directory=True)
        without = self.assert_fails_without_the_option(made, {1, 2, 3, 4, 5})
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual({2, 3, 4, 5}, set(failures), said(done))
        self.assertEqual({1}, set(owed), f"{owed}")
        for number in (2, 3, 4, 5):
            for lines in (without, failures):
                self.assert_there(lines, number, f"test_s{number:03d}_there")

    def test_s048_an_expected_failure_with_the_reason_fails_as_today(self) -> None:
        reason = "needs data: data/missing.bin"
        marked = (
            f"\n\n@pytest.mark.xfail(reason={reason!r})\n"
            "def test_s002_marked() -> None:\n    raise AssertionError('it does not hold')\n"
        )
        called = f"\n\ndef test_s003_called() -> None:\n    pytest.xfail({reason!r})\n"
        made = self.tree(
            ["test"] * 3,
            {"speech/test_one.py": HEAD + skips("test_s001_control", reason) + marked + called},
        )
        self.assert_fails_without_the_option(made, {1, 2, 3})
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual({2, 3}, set(failures), said(done))
        self.assertEqual({1}, set(owed), f"{owed}")

    def test_s048_two_files_of_one_statement_give_one_owed_line_with_each_once_in_order(self) -> None:
        first, last = "data/a-first.bin", "data/z-last.bin"
        made = self.tree(
            ["test"],
            {
                "pipeline/test_one.py": HEAD + skips("test_s001_z", f"needs data: {last}"),
                "speech/test_two.py": HEAD
                + skips("test_s001_a", f"needs data: {first}")
                + skips("test_s001_again", f"needs data: {last}")
                + cases("test_s001_cases", f"needs data: {first}", "pass", f"needs data: {first}"),
            },
        )
        failures = self.assert_fails_without_the_option(made, {1})
        text = " ".join(failures[1])
        self.assertIn(first, text)
        self.assertIn(last, text)
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual({}, failures, said(done))
        self.assertEqual(1, len(owed.get(1, [])), f"not one owed line: {owed}")
        line = owed[1][0]
        self.assertEqual((1, 1), (line.count(first), line.count(last)), line)
        self.assertLess(line.index(first), line.index(last), f"not in the order of the alphabet: {line}")

    def test_s048_a_skip_by_a_mark_or_over_a_module_is_judged_test_by_test(self) -> None:
        def marked(name: str, path: str) -> str:
            return (
                f"\n\n@pytest.mark.skip(reason='needs data: {path}')\n"
                f"def {name}() -> None:\n    raise AssertionError('not to be run')\n"
            )

        module = (
            "\n\npytestmark = pytest.mark.skip(reason='needs data: data/missing.bin')\n"
            "\n\ndef test_s003_first() -> None:\n    raise AssertionError('not to be run')\n"
            "\n\ndef test_s004_second() -> None:\n    raise AssertionError('not to be run')\n"
        )
        made = self.tree(
            ["test"] * 4,
            {
                "speech/test_one.py": HEAD
                + marked("test_s001_absent", "data/missing.bin")
                + marked("test_s002_there", "data/there.bin"),
                "speech/test_module.py": HEAD + module,
            },
            there=("data/there.bin",),
        )
        without = self.assert_fails_without_the_option(made, {1, 2, 3, 4})
        for number in (1, 3, 4):
            self.assert_needed(without, number, "data/missing.bin")
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual({2}, set(failures), said(done))
        self.assert_there(failures, 2, "test_s002_there")
        self.assertEqual({1, 3, 4}, set(owed), f"{owed}")

    def test_s048_a_skip_after_a_failed_assertion_fails_without_the_option(self) -> None:
        # pytest reports these as it reports a plain skip, so nothing is asked of them with
        # `--no-data`.
        skip = "pytest.skip('needs data: data/missing.bin')"
        inside_except = (
            "\n\ndef test_s001_except() -> None:\n    try:\n        raise AssertionError('it does not hold')\n"
            f"    except AssertionError:\n        {skip}\n"
        )
        inside_finally = (
            "\n\ndef test_s002_finally() -> None:\n    try:\n        raise AssertionError('it does not hold')\n"
            f"    finally:\n        {skip}\n"
        )
        made = self.tree(["test"] * 2, {"speech/test_one.py": HEAD + inside_except + inside_finally})
        self.assert_fails_without_the_option(made, {1, 2})

    def test_s048_a_test_owed_in_one_case_or_beside_tests_that_pass_is_owed(self) -> None:
        reason = "needs data: data/missing.bin"
        made = self.tree(
            ["test", "test", "test"],
            {
                "speech/test_one.py": HEAD
                + cases("test_s001_owed_first", reason, "pass", "pass")
                + cases("test_s002_owed_last", "pass", "pass", reason)
                + passes("test_s003_passes")
                + skips("test_s003_owed", reason),
            },
        )
        failures = self.assert_fails_without_the_option(made, {1, 2, 3})
        for number in (1, 2, 3):
            self.assert_needed(failures, number, "data/missing.bin")
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual({}, failures)
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual({1, 2, 3}, set(owed))
        for number in (1, 2, 3):
            self.assert_owed_for(owed, number, "data/missing.bin")

    def test_s048_a_statement_with_a_failing_test_fails_whatever_else_is_owed(self) -> None:
        reason = "needs data: data/missing.bin"
        made = self.tree(
            ["test"] * 6,
            {
                "speech/test_one.py": HEAD
                + skips("test_s001_owed", reason)
                + fails("test_s001_fails")
                + cases("test_s002_cases", reason, "fail")
                + cases("test_s003_cases", "fail", reason)
                + cases("test_s004_cases", reason, "needs data: data/there.bin", reason)
                + cases("test_s005_cases", "no model here", reason)
                + skips("test_s006_control", reason),
            },
            there=("data/there.bin",),
        )
        self.assert_fails_without_the_option(made, {1, 2, 3, 4, 5, 6})
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual({1, 2, 3, 4, 5}, set(failures), f"{failures}")
        self.assertEqual({6}, set(owed), "a statement that fails is not owed beside it")

    def test_s048_a_test_under_tool_that_skips_with_that_reason_still_fails(self) -> None:
        tool = (
            "import unittest\n\n\n"
            "class T(unittest.TestCase):\n"
            "    def test_s001_tool(self) -> None:\n"
            "        self.skipTest('needs data: data/missing.bin')\n"
        )
        made = self.tree(
            ["test", "test"],
            {
                "tool/test_one.py": tool,
                "speech/test_two.py": HEAD + skips("test_s002_control", "needs data: data/missing.bin"),
            },
        )
        self.assert_fails_without_the_option(made, {1, 2})
        done, failures, owed = self.gate(made, "--no-data")
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual({1}, set(failures), f"{failures}")
        self.assertEqual({2}, set(owed), f"{owed}")

    def test_s048_before_the_unit_has_code_an_owed_test_counts_neither_as_passed_nor_as_failed(self) -> None:
        reason = "needs data: data/missing.bin"
        empty = "test, passes on empty code: nothing is done"
        made = self.tree(
            ["test", empty, empty, "test", "test"],
            {
                "speech/test_one.py": HEAD
                + skips("test_s001_unmarked", reason)
                + skips("test_s002_marked", reason)
                + passes("test_s003_passes")
                + skips("test_s003_owed", reason)
                + fails("test_s004_control")
                + skips("test_s005_other_form", "no model here"),
            },
        )

        def did_not_run(failures: dict[int, list[str]], number: int) -> None:
            self.assertIn("did not run", " ".join(failures.get(number, [])), f"statement {number}: {failures}")

        # A test that skipped did not run, so it has not failed on empty code: only the
        # control, which did fail, is what the trial wants from an unmarked statement.
        done, failures, owed = self.gate(made, "--empty", "F.9")
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual({1, 2, 3, 5}, set(failures), f"{failures}")
        did_not_run(failures, 1)
        did_not_run(failures, 5)
        self.assertEqual({}, owed)
        # With the option an owed test fails nothing, and a skip of another form still does.
        done, failures, owed = self.gate(made, "--empty", "F.9", "--no-data")
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual({5}, set(failures), f"{failures}")
        did_not_run(failures, 5)
        self.assertEqual({1, 2, 3}, set(owed))

    def test_s048_the_slow_part_writes_no_result_for_a_statement_that_is_owed(self) -> None:
        reason = "needs data: data/missing.bin"
        made = self.tree(
            ["test, slow", "test, slow"],
            {
                "speech/test_one.py": HEAD
                + passes("test_s001_passes")
                + skips("test_s001_owed", reason)
                + passes("test_s002_control"),
            },
        )
        results = made[0] / "tools" / "gate" / "results" / "F.9"
        done, failures, owed = self.gate(made, "--slow")
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual({1}, set(failures), f"{failures}")
        self.assertEqual({}, owed)
        if (results / "s001.json").exists():
            self.assertEqual("fails", json.loads((results / "s001.json").read_text())["verdict"])
        shutil.rmtree(results, ignore_errors=True)
        done, failures, owed = self.gate(made, "--slow", "--no-data")
        self.assertEqual({}, failures)
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual({1}, set(owed))
        self.assert_owed_for(owed, 1, "data/missing.bin")
        self.assertTrue((results / "s002.json").is_file(), "the slow part wrote no result at all")
        self.assertFalse((results / "s001.json").exists(), "a result was written for a statement that is owed")


class Packages(Trees):
    """The packages' own tests, which are held to no statement of any unit and are read by
    the checks `pipeline` and `speech`."""

    def own(self, packages: dict[str, str], there: tuple[str, ...] = ()) -> tuple[Path, str]:
        return self.tree([], {}, there=there, packages=packages)

    def checks(self, made: tuple[Path, str], *arguments: str) -> dict[str, list[str]]:
        """The lines of the checks `pipeline` and `speech`, by the check. The check `web` has
        lines too, since a made tree has no interface, and they are not read."""
        _, lines = self.run_gate(made, *arguments, patches=THE_PACKAGES_TESTS)
        found: dict[str, list[str]] = {}
        for line in lines:
            if line["check"] in PACKAGES:
                found.setdefault(line["check"], []).append(f"{line['path']}: {line['message']}")
        return found

    def test_s048_a_packages_own_skip_fails_its_check_and_is_passed_over_only_with_no_data(self) -> None:
        for package in PACKAGES:
            with self.subTest(package=package):
                made = self.own(
                    {
                        f"{package}/tests/test_model.py": "import pytest\n"
                        + skips("test_model", "needs data: data/missing.bin")
                        + cases("test_cases", "pass", "needs data: data/sources/missing.tsv")
                        + "\n\n@pytest.mark.skip(reason='needs data: data/missing.bin')\n"
                        "def test_marked() -> None:\n    raise AssertionError('not to be run')\n",
                    }
                )
                self.assertEqual({package}, set(self.checks(made)), "without --no-data a skip fails its package")
                self.assertEqual({}, self.checks(made, "--no-data"))

    def test_s048_a_packages_own_skip_for_a_file_that_is_there_fails_with_the_option_too(self) -> None:
        made = self.own(
            {
                "speech/tests/test_model.py": "import pytest\n" + skips("test_model", "needs data: data/there.bin"),
                "pipeline/tests/test_table.py": "import pytest\n"
                + cases("test_cases", "pass", "needs data: data/missing.bin", "needs data: data/there.bin"),
            },
            there=("data/there.bin",),
        )
        for arguments in ((), ("--no-data",)):
            found = self.checks(made, *arguments)
            self.assertEqual(set(PACKAGES), set(found), f"{arguments}: {found}")
            for package in PACKAGES:
                self.assertRegex(" ".join(found[package]), r"is there", "the line does not say the file is there")

    def test_s048_a_packages_own_skip_of_another_form_fails_with_no_data_too(self) -> None:
        for reason in (
            "no model here",
            "needs data: data/missing.bin, run fetch",
            "needs data: /data/missing.bin",
            "needs data: data/../missing.bin",
        ):
            with self.subTest(reason=reason):
                made = self.own(
                    {
                        "speech/tests/test_model.py": "import pytest\n"
                        + skips("test_other", reason)
                        + skips("test_model", "needs data: data/missing.bin"),
                        "pipeline/tests/test_table.py": "import pytest\n"
                        + skips("test_table", "needs data: data/missing.bin"),
                    }
                )
                self.assertEqual(set(PACKAGES), set(self.checks(made)))
                self.assertEqual({"speech"}, set(self.checks(made, "--no-data")))

if __name__ == "__main__":
    unittest.main()
