"""Statement 48 of unit 00.a: a test that skips itself for a fetched file which is not there.

Each test makes a small tree of its own: a repository that holds a copy of the gate, a work
list with the made-up unit `F.9`, and that unit's folder. The gate's own `main` is run there
through `gate_patched`, with the checks of everything but the acceptance tests left out.

The made-up unit's tests under `pipeline/` and `speech/` are run by the real pytest, so that
the report the gate reads is pytest's own. Nothing is installed for it: a stand-in for `uv`,
first on the path, hands the gate's command to the pytest that this tree's package already
has.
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
package = words[words.index("--project") + 1]
python = os.path.join({str(ROOT)!r}, package, ".venv", "bin", "python")
os.execv(python, [python, "-m", "pytest", *words[words.index("pytest") + 1 :]])
"""

# The other checks of the gate say nothing of a tree as small as these.
ONLY_THE_TESTS = (
    "import documents, worklist, roles, seams, english\n"
    "for module in (documents, worklist, roles, seams, english, licences, kept_out, network):\n"
    "    module.check = lambda *a, **k: []\n"
)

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


class Made(unittest.TestCase):
    def tree(
        self,
        statements: list[str],
        files: dict[str, str],
        there: tuple[str, ...] = (),
    ) -> tuple[Path, str]:
        """A made tree with one statement for each of `statements`, each the line that says
        how it is tried, the files of tests, and the files `there`. Returns it with the
        commit that holds it."""
        holder = Path(tempfile.mkdtemp(prefix="chineasier-00a-data-")).resolve()
        self.addCleanup(shutil.rmtree, holder, True)
        folder = holder / "tree"
        shutil.copytree(
            ROOT / "tools" / "gate",
            folder / "tools" / "gate",
            ignore=shutil.ignore_patterns("__pycache__", "results"),
        )
        write(folder, ".gitignore", "/data/\n__pycache__/\n")
        write(folder, "docs/orchestration/work-list.md", f"## Made\n\n### `F.9` {TITLE}\n")
        listed = "".join(
            f"{number}. **Case {number}** holds.\n   - {how}\n" for number, how in enumerate(statements, 1)
        )
        write(folder, "acceptance/F.9/statements.md", f"# `F.9` {TITLE}\n\n{listed}")
        for relative, text in files.items():
            write(folder, f"acceptance/F.9/{relative}", text)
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

    def gate(
        self, made: tuple[Path, str], *arguments: str, patches: str = ""
    ) -> tuple[subprocess.CompletedProcess[str], dict[int, list[str]], dict[int, list[str]]]:
        """Runs the gate in a made tree. Returns how it ended, the failures and what is owed,
        each as the messages of each statement."""
        folder, commit = made
        env = dict(os.environ)
        env["PATH"] = f"{folder.parent / 'bin'}{os.pathsep}{env['PATH']}"
        words = ["--json", "--owed", "--tests", f"F.9={commit}", *arguments]
        done = gate_patched(folder, words, env=env, patches=ONLY_THE_TESTS + patches)
        self.assertIn(done.returncode, (0, 1), said(done))
        failures: dict[int, list[str]] = {}
        owed: dict[int, list[str]] = {}
        for line in json.loads(done.stdout):
            match = re.match(r"statement (\d+): (.*)", line["message"], re.S)
            self.assertIsNotNone(match, f"a line that is of no statement: {line}")
            assert match is not None
            self.assertEqual("acceptance/F.9/statements.md", line["path"], f"{line}")
            into = owed if line["check"] == "owed" else failures
            into.setdefault(int(match.group(1)), []).append(match.group(2))
        return done, failures, owed

    def assert_owed_for(self, owed: dict[int, list[str]], number: int, path: str) -> None:
        lines = owed.get(number, [])
        self.assertEqual(1, len(lines), f"not one owed line for statement {number}: {owed}")
        self.assertIn(path, lines[0], "the owed line does not name the path that is needed")

    def test_s048_a_file_that_is_not_there_makes_the_statement_owed_and_the_line_names_it(self) -> None:
        model = "data/speech/models/missing.onnx"
        table = "data/sources/missing.tsv"
        folder = "data/missing/deeper/clip.opus"
        marked = (
            f"\n\n@pytest.mark.skipif(not (ROOT / {folder!r}).is_file(), reason='needs data: {folder}')\n"
            "def test_s003_marked() -> None:\n    raise AssertionError('not to be run')\n"
        )
        made = self.tree(
            ["test", "test", "test"],
            {
                "speech/test_one.py": HEAD + skips("test_s001_model", f"needs data: {model}") + marked,
                "pipeline/test_two.py": HEAD + skips("test_s002_table", f"needs data: {table}"),
            },
        )
        done, failures, owed = self.gate(made)
        self.assertEqual({}, failures)
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual({1, 2, 3}, set(owed))
        self.assert_owed_for(owed, 1, model)
        self.assert_owed_for(owed, 2, table)
        self.assert_owed_for(owed, 3, folder)

    def test_s048_a_skip_for_a_file_that_is_there_fails_and_the_line_says_so(self) -> None:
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
        done, failures, owed = self.gate(made)
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual({1, 2}, set(failures), f"{failures}")
        self.assertEqual({3}, set(owed), f"{owed}")
        for number, name in ((1, "test_s001_model"), (2, "test_s002_table")):
            text = " ".join(failures[number])
            self.assertIn(name, text)
            self.assertRegex(text, r"skip", "the line does not say that the test skipped")
            self.assertRegex(text, r"is there", "the line does not say that the file is there")
            self.assertNotIn("not there", text)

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
        done, failures, owed = self.gate(made, patches=f"import os\nos.chdir({str(elsewhere)!r})\n")
        self.assertEqual({1}, set(failures), said(done))
        self.assert_owed_for(owed, 2, "data/elsewhere.bin")
        self.assertEqual({2}, set(owed))

    def assert_each_fails(self, reasons: list[str], there: tuple[str, ...] = ()) -> None:
        """Statement 1 is owed, and each reason after it is that of a statement which fails.
        The first shows that the gate tells the two apart."""
        source = HEAD + skips("test_s001_control", "needs data: data/missing.bin")
        for number, reason in enumerate(reasons, 2):
            source += skips(f"test_s{number:03d}_reason", reason)
        made = self.tree(["test"] * (len(reasons) + 1), {"speech/test_one.py": source}, there=there)
        done, failures, owed = self.gate(made)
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
        done, failures, owed = self.gate(made)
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
        done, failures, owed = self.gate(made)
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
        done, failures, owed = self.gate(made)
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual({1}, set(failures), f"{failures}")
        self.assertEqual({2}, set(owed), f"{owed}")

    def test_s048_before_the_unit_has_code_an_owed_test_counts_neither_as_passed_nor_as_failed(self) -> None:
        reason = "needs data: data/missing.bin"
        empty = "test, passes on empty code: nothing is done"
        made = self.tree(
            ["test", empty, empty, "test"],
            {
                "speech/test_one.py": HEAD
                + skips("test_s001_unmarked", reason)
                + skips("test_s002_marked", reason)
                + passes("test_s003_passes")
                + skips("test_s003_owed", reason)
                + fails("test_s004_control"),
            },
        )
        done, failures, owed = self.gate(made, "--empty", "F.9")
        self.assertEqual({}, failures)
        self.assertEqual(0, done.returncode, said(done))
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
        done, failures, owed = self.gate(made, "--slow")
        self.assertEqual({}, failures)
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual({1}, set(owed))
        self.assert_owed_for(owed, 1, "data/missing.bin")
        results = made[0] / "tools" / "gate" / "results" / "F.9"
        self.assertTrue((results / "s002.json").is_file(), "the slow part wrote no result at all")
        self.assertFalse((results / "s001.json").exists(), "a result was written for a statement that is owed")


if __name__ == "__main__":
    unittest.main()
