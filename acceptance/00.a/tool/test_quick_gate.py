"""Statements 52 to 55 of unit 00.a: the files of a `tool/` folder run at once, and the gate
of one unit.

The trees are made for the test, as those of statements 48 to 51 are: small repositories that
hold the gate's files and made-up units, in which only the tests of those units, and whatever
a test patches back, are run. A made-up test leaves its mark under the made tree's `data/`,
which git ignores, so that a mark is no change of the tree.

No test here hangs on the clock. Where two made-up tests have to be running together, each
leaves a mark and waits, for a bounded time, for the marks of the others: one that gives up
takes its own mark away, so that a test which runs after it cannot find it, and one that met
the others leaves its mark for them."""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import sys
import tempfile
import threading
import time
import unittest
from collections.abc import Callable
from pathlib import Path
from unittest import mock

from scaffold import gate_patched, run, said, write
from test_owed_data import ONLY_THE_TESTS, TITLE
from test_tells import Runs, a_tool_test, pytest_test

AT_ONCE = "GATE_TOOL_JOBS"
TIMES = "target/gate/times.json"

# How long a made-up test waits for the others where they are to come, and where it is to
# give up. Only the second is ever waited out by a gate that does what it should, so it is
# short: it bounds how far apart two files may start and still be found running together.
COMES = 20.0
ALONE = 1.0


def default_bound() -> int:
    """The most files run at once where `GATE_TOOL_JOBS` says nothing, as statement 52 has it."""
    return max(1, min(4, (os.cpu_count() or 1) // 2))


# ---------------------------------------------------------------------------------------
# What a made-up test does
# ---------------------------------------------------------------------------------------


def marked(kind: str, name: str) -> str:
    """The lines that leave the file `data/<kind>/<name>`, which holds the process's id."""
    return (
        f'left = Path(__file__).resolve().parents[3] / "data" / "{kind}"\n'
        "left.mkdir(parents=True, exist_ok=True)\n"
        f'(left / "{name}").write_text(str(os.getpid()))\n'
    )


def meets(name: str, wanted: int, wait: float) -> str:
    """The lines of a made-up test that passes only where `wanted` of them run together."""
    return marked("came", name) + (
        f"deadline = time.monotonic() + {wait}\n"
        f"while len(list(left.iterdir())) < {wanted}:\n"
        "    if time.monotonic() > deadline:\n"
        f'        (left / "{name}").unlink()\n'
        '        raise AssertionError("zz-alone")\n'
        "    time.sleep(0.02)\n"
    )


def waits_for(kind: str, name: str, wait: float) -> str:
    """The lines that wait, for a bounded time, for the file `data/<kind>/<name>`, and go on
    whether or not it came."""
    return (
        f'awaited = Path(__file__).resolve().parents[3] / "data" / "{kind}" / "{name}"\n'
        f"deadline = time.monotonic() + {wait}\n"
        "while not awaited.exists() and time.monotonic() < deadline:\n"
        "    time.sleep(0.02)\n"
    )


KILLED = "import signal\nos.kill(os.getpid(), signal.SIGKILL)\ntime.sleep(60)"
ENDED = "ended without saying what became of its tests"


def marks(folder: Path, kind: str) -> dict[str, str]:
    """Each mark of this kind that the made-up tests left, with the process that left it."""
    where = folder / "data" / kind
    return {path.name: path.read_text() for path in where.iterdir()} if where.is_dir() else {}


def meeting(files: int, wanted: int, wait: float) -> dict[str, str]:
    """That many files of tests, `tool/test_a.py` and on, each with one test of its own
    statement that waits for `wanted` of them to run together."""
    return {
        f"tool/test_{letter}.py": a_tool_test(
            marked("pids", letter) + meets(letter, wanted, wait), f"test_s{number:03d}_{letter}"
        )
        for number, letter in enumerate("abcdefghijklmnopqrstuvwxyz"[:files], 1)
    }


def within(seconds: float, holds: Callable[[], bool]) -> bool:
    """Whether `holds` comes to say so before that many seconds are over."""
    deadline = time.monotonic() + seconds
    while not holds():
        if time.monotonic() > deadline:
            return False
        time.sleep(0.02)
    return True


def alive(process: int) -> bool:
    try:
        os.kill(process, 0)
    except ProcessLookupError:
        return False
    return True


def kill_if_alive(process: int) -> None:
    if alive(process):
        os.kill(process, signal.SIGKILL)


# ---------------------------------------------------------------------------------------
# 52: the files of a tool/ folder are run at once
# ---------------------------------------------------------------------------------------


class AtOnce(Runs):
    def gate_at(self, made: tuple[Path, str], bound: str | None, *arguments: str) -> tuple[int, list[dict]]:
        """Runs the gate in a made tree with `GATE_TOOL_JOBS` as `bound`, or unset, and with
        no mark left from an earlier run. Returns the status and the lines."""
        shutil.rmtree(made[0] / "data", ignore_errors=True)
        with mock.patch.dict(os.environ):
            os.environ.pop(AT_ONCE, None)
            if bound is not None:
                os.environ[AT_ONCE] = bound
            done, lines = self.run_gate(made, *arguments)
        return done.returncode, lines

    def made(self, files: dict[str, str], statements: int) -> tuple[Path, str]:
        return self.tree(["test"] * statements, files)

    def failed(self, lines: list[dict]) -> set[int]:
        """The statements that a failure names."""
        found = (re.match(r"statement (\d+):", line["message"]) for line in lines if line["check"] == "tests")
        return {int(match.group(1)) for match in found if match}

    def assert_apart(self, folder: Path, files: int) -> None:
        """Each of the files left its mark from a process of its own."""
        pids = marks(folder, "pids")
        self.assertEqual(files, len(pids), f"not every file left its mark: {pids}")
        self.assertEqual(files, len(set(pids.values())), f"files were run in one process: {pids}")

    def test_s052_by_default_two_files_of_tests_are_run_at_once(self) -> None:
        wanted = min(2, default_bound())
        made = self.made(meeting(2, wanted, COMES), 2)
        status, lines = self.gate_at(made, None)
        self.assertEqual((0, []), (status, lines), "the two files did not run together")
        times = json.loads((made[0] / TIMES).read_text())
        self.assertEqual({"F.9": {"tool"}}, {unit: set(runners) for unit, runners in times["tests"].items()})

    def test_s052_with_the_bound_at_one_no_two_files_run_at_once(self) -> None:
        made = self.made(meeting(2, 2, ALONE), 2)
        status, lines = self.gate_at(made, "1")
        self.assertEqual((1, {1, 2}), (status, self.failed(lines)), f"two files ran together: {lines}")
        self.assert_apart(made[0], 2)
        # A run that must pass has a tree of its own, whose tests wait as long as `COMES`.
        status, lines = self.gate_at(self.made(meeting(2, 2, COMES), 2), "2")
        self.assertEqual((0, []), (status, lines), "with the bound at two they do not run together")

    def test_s052_the_bound_is_how_many_files_run_together_and_no_more(self) -> None:
        two = self.made(meeting(3, 2, COMES), 3)
        self.assertEqual((0, []), self.gate_at(two, "2"), "two of three files do not run together")
        three = self.made(meeting(3, 3, ALONE), 3)
        status, lines = self.gate_at(three, "2")
        self.assertEqual((1, {1, 2, 3}), (status, self.failed(lines)), f"more than two files ran together: {lines}")
        together = self.made(meeting(3, 3, COMES), 3)
        self.assertEqual((0, []), self.gate_at(together, "3"), "with the bound at three the three do not run together")

    def test_s052_without_the_variable_the_bound_is_half_the_processors_and_at_most_four(self) -> None:
        # A `sitecustomize` of the test's own, which every Python reads as it starts, sets
        # what `os.cpu_count()` counts in the gate and in every process that it starts.
        site = Path(tempfile.mkdtemp(prefix="chineasier-00a-site-")).resolve()
        self.addCleanup(shutil.rmtree, site, True)
        path = os.pathsep.join(filter(None, (str(site), os.environ.get("PYTHONPATH"))))
        for processors, bound in ((16, 4), (7, 3), (2, 1), (1, 1)):
            write(site, "sitecustomize.py", f"import os\nos.cpu_count = os.process_cpu_count = lambda: {processors}\n")
            # No compiled file of the last count is read for this one.
            shutil.rmtree(site / "__pycache__", ignore_errors=True)
            with self.subTest(processors=processors), mock.patch.dict(os.environ, PYTHONPATH=path):
                counted = run([sys.executable, "-c", "import os; print(os.cpu_count())"])
                self.assertEqual(f"{processors}\n", counted.stdout, "the count of processors was not set")
                files = bound + 1
                reached = self.made(meeting(files, bound, COMES), files)
                self.assertEqual((0, []), self.gate_at(reached, None), f"{bound} files do not run together")
                self.assert_apart(reached[0], files)
                passed = self.made(meeting(files, files, ALONE), files)
                status, lines = self.gate_at(passed, None)
                self.assertEqual(1, status, f"more than {bound} files ran together: {lines}")
                self.assertEqual(set(range(1, files + 1)), self.failed(lines), f"{lines}")

    def test_s052_a_variable_that_is_no_whole_number_of_at_least_one_fails_the_folder(self) -> None:
        passing = marked("ran", "one")
        two = {
            "tool/test_a.py": a_tool_test(passing, "test_s001_a"),
            "tool/test_b.py": a_tool_test("pass", "test_s002_b"),
        }
        folders = {"two files": self.made(two, 2), "one file": self.made({"tool/test_a.py": two["tool/test_a.py"]}, 1)}
        for folder, made in folders.items():
            for value in ("0", "-1", "two", "1.5", "+2", " 2", "1_0"):
                with self.subTest(folder, value=value):
                    status, lines = self.gate_at(made, value)
                    self.assertEqual(1, status, f"`{value}` was taken: {lines}")
                    told = [line["message"] for line in lines if AT_ONCE in line["message"]]
                    self.assertTrue(told, f"no line names {AT_ONCE}: {lines}")
                    self.assertIn(f"`{value}`", told[0], "the line does not give the value")
                    self.assertEqual({}, marks(made[0], "ran"), "tests were run with a value that means nothing")
        # An empty value is as an unset one, so two files are run together.
        together = min(2, default_bound())
        met = self.made(meeting(2, together, COMES), 2)
        self.assertEqual((0, []), self.gate_at(met, ""), "an empty value is not as an unset one")

    def test_s052_the_tests_see_the_variable_as_the_gate_was_given_it(self) -> None:
        def file(letter: str) -> str:
            body = marked("pids", letter) + marked("seen", letter)
            body = body.rsplit("(left / ", 1)[0]
            body += f'(left / "{letter}").write_text(repr(os.environ.get("{AT_ONCE}")))\n'
            return a_tool_test(body, f"test_s00{1 if letter == 'a' else 2}_{letter}")

        made = self.made({"tool/test_a.py": file("a"), "tool/test_b.py": file("b")}, 2)
        for given in (None, "", "1", "3"):
            with self.subTest(given=given):
                self.assertEqual((0, []), self.gate_at(made, given))
                self.assert_apart(made[0], 2)
                self.assertEqual({"a": repr(given), "b": repr(given)}, marks(made[0], "seen"))

    def test_s052_two_tests_of_one_name_in_two_files_take_the_worse_outcome(self) -> None:
        def file(tests: list[tuple[str, str]]) -> str:
            """A file of tests whose first test marks the file's process."""
            text = a_tool_test(marked("pids", "@") + tests[0][1], tests[0][0])
            text = text.replace('left / "@"', "left / Path(__file__).name")
            for name, body in tests[1:]:
                text += f"\n    def {name}(self) -> None:\n        {body}\n"
            return text

        fails = 'self.fail("zz")'
        skips = 'self.skipTest("zz")'
        made = self.made(
            {
                "tool/test_a.py": file([("test_s001_first", "pass"), ("test_s003_skipped", "pass")]),
                "tool/test_b.py": file([("test_s001_first", fails), ("test_s004_passes", "pass")]),
                "tool/test_c.py": file([("test_s002_last", fails), ("test_s003_skipped", skips)]),
                "tool/test_d.py": file([("test_s002_last", "pass")]),
            },
            4,
        )
        status, lines = self.gate_at(made, "4")
        self.assertEqual((1, {1, 2, 3}), (status, self.failed(lines)), f"{lines}")
        self.assertEqual(3, len(lines), f"not one line to each name: {lines}")
        self.assert_apart(made[0], 4)

    def test_s052_a_file_that_cannot_be_loaded_is_told_as_today_and_the_others_are_read(self) -> None:
        unloadable = (
            "import os\nfrom pathlib import Path\n\n"
            + marked("pids", "a")
            + 'raise RuntimeError("zz-cannot-load")\n\n\n'
            + "class Made:\n    def test_s001_a(self) -> None:\n        pass\n"
        )
        made = self.made(
            {"tool/test_a.py": unloadable, "tool/test_b.py": a_tool_test(marked("pids", "b"), "test_s002_b")}, 2
        )
        status, lines = self.gate_at(made, None)
        self.assertEqual((1, {1}), (status, self.failed(lines)), f"{lines}")
        self.assertTrue([line for line in lines if "zz-cannot-load" in line["message"]], f"{lines}")
        self.assert_apart(made[0], 2)

    def test_s052_a_class_whose_set_up_fails_is_told_as_today_and_the_others_are_read(self) -> None:
        set_up = "\n    @classmethod\n    def setUpClass(cls) -> None:\n"
        set_up += "".join(f"        {line}\n" for line in marked("pids", "a").splitlines())
        set_up += '        raise RuntimeError("zz-set-up")\n'
        made = self.made(
            {
                "tool/test_a.py": a_tool_test("pass", "test_s001_a") + set_up,
                "tool/test_b.py": a_tool_test(marked("pids", "b"), "test_s002_b"),
            },
            2,
        )
        status, lines = self.gate_at(made, None)
        self.assertEqual((1, {1}), (status, self.failed(lines)), f"{lines}")
        self.assertTrue([line for line in lines if "zz-set-up" in line["message"]], f"{lines}")
        self.assert_apart(made[0], 2)

    def test_s052_the_statements_that_are_left_out_are_left_out_in_every_file(self) -> None:
        def file(letter: str) -> str:
            text = a_tool_test(marked("pids", letter), f"test_s001_{letter}")
            body = "".join(f"        {line}\n" for line in marked("ran", letter).splitlines())
            return text + f"\n    def test_s002_{letter}(self) -> None:\n{body}"

        made = self.tree(["test", "test, slow"], {"tool/test_a.py": file("a"), "tool/test_b.py": file("b")})
        status, lines = self.gate_at(made, None)
        self.assertEqual((0, ["owed"]), (status, [line["check"] for line in lines]), f"{lines}")
        self.assertEqual({}, marks(made[0], "ran"), "a test that is left out was run")
        self.assert_apart(made[0], 2)

    def test_s052_what_every_process_printed_is_kept_whole_in_the_files_order_each_under_a_line(self) -> None:
        def file(letter: str, number: int, pause: float) -> str:
            """A file whose test meets the others, then writes to both streams while they do,
            and fails. The longer it pauses, the later it ends."""
            body = meets(letter, 3, COMES) + (
                f"time.sleep({pause})\n"
                "for n in range(300):\n"
                f'    os.write(1, ("zz-{letter}-out-%d\\n" % n).encode())\n'
                f'    os.write(2, ("zz-{letter}-err-%d\\n" % n).encode())\n'
                "    if n % 50 == 0:\n"
                "        time.sleep(0.02)\n"
                f'self.fail("zz-said-" + "{letter}")'
            )
            return a_tool_test(body, f"test_s{number:03d}_{letter}")

        made = self.made(
            {"tool/test_c.py": file("c", 3, 0), "tool/test_a.py": file("a", 1, 0.6), "tool/test_b.py": file("b", 2, 0)},
            3,
        )
        status, lines = self.gate_at(made, "3")
        self.assertEqual((1, {1, 2, 3}), (status, self.failed(lines)), f"{lines}")
        kept = (made[0] / "target/gate/F.9-tool.log").read_text().splitlines()
        heads = [f"--- file: test_{letter}.py ---" for letter in "abc"]
        self.assertEqual(heads, [line for line in kept if line.startswith("--- file: ")], "the lines that name the files")
        starts = [kept.index(head) for head in heads] + [len(kept)]
        for place, letter in enumerate("abc"):
            part = kept[starts[place] + 1 : starts[place + 1]]
            for wanted in (f"zz-{letter}-out-0", f"zz-{letter}-out-299", f"zz-{letter}-err-0", f"zz-{letter}-err-299"):
                self.assertIn(wanted, part, f"not under the line of test_{letter}.py")
            self.assertIn(f"AssertionError: zz-said-{letter}", part, f"the failure of test_{letter}.py is not with its file")
            whole = [line for line in kept if re.fullmatch(rf"zz-{letter}-(out|err)-\d+", line)]
            self.assertEqual(600, len(whole), f"not every line of test_{letter}.py is kept whole")
            self.assertEqual(whole, [line for line in part if line in set(whole)], "lines of a file stand apart from it")

        # A folder with one file of tests is kept as it was before: no line names the file.
        one = self.made({"tool/test_a.py": a_tool_test('self.fail("zz")', "test_s001_a")}, 1)
        self.gate_at(one, None)
        text = (one[0] / "target/gate/F.9-tool.log").read_text()
        self.assertNotIn("--- file: ", text)

    def test_s052_much_output_and_bytes_that_are_no_text_stop_no_run_and_are_kept(self) -> None:
        def file(letter: str) -> str:
            """A test that writes to each stream a megabyte, then bytes that are no text, a
            character cut short and carriage returns."""
            body = (
                "for stream in (1, 2):\n"
                f'    start = f"zz-{letter}-{{stream}}-first\\n".encode()\n'
                f'    end = f"\\nzz-{letter}-{{stream}}-last\\n".encode()\n'
                '    odd = b"\\xff\\xfe\\n\\xe2\\x82\\nq\\r\\nr\\rs"\n'
                '    left = start + (b"x" * 63 + b"\\n") * 16384 + odd + end\n'
                "    while left:\n"
                "        left = left[os.write(stream, left):]\n"
                'self.fail("zz")'
            )
            return a_tool_test(body, f"test_s00{1 if letter == 'a' else 2}_{letter}")

        made = self.made({"tool/test_a.py": file("a"), "tool/test_b.py": file("b")}, 2)
        status, lines = self.gate_at(made, None)
        self.assertEqual((1, {1, 2}), (status, self.failed(lines)), f"{lines}")
        whole = (made[0] / "target/gate/F.9-tool.log").read_bytes()
        self.assertNotIn(b"\xff\xfe", whole)
        self.assertNotIn(b"\r", whole)
        kept = whole.split(b"\n")
        first, second = (kept.index(f"--- file: test_{letter}.py ---".encode()) for letter in "ab")
        mark = "\ufffd".encode()
        for letter, part in (("a", kept[first:second]), ("b", kept[second:])):
            for stream in (1, 2):
                self.assertIn(f"zz-{letter}-{stream}-first".encode(), part, f"not in the part of test_{letter}.py")
                end = f"zz-{letter}-{stream}-last".encode()
                self.assertIn(end, part, f"not in the part of test_{letter}.py")
                at = part.index(end)
                self.assertEqual([mark * 2, mark, b"q", b"r", b"s"], part[at - 5 : at], f"stream {stream}")

    def test_s052_a_process_that_ends_without_saying_fails_the_folder_and_is_named(self) -> None:
        # The signal that asks a process to stop, the one that kills it, and an end of the
        # process that runs nothing more. None of them leaves a crash report.
        endings = {
            "asked to stop": "import signal\nos.kill(os.getpid(), signal.SIGTERM)\ntime.sleep(60)",
            "killed": "import signal\nos.kill(os.getpid(), signal.SIGKILL)\ntime.sleep(60)",
            "gone with status 0": "os._exit(0)",
        }
        for name, ending in endings.items():
            with self.subTest(name):
                made = self.made(
                    {
                        "tool/test_a.py": a_tool_test(ending, "test_s001_a"),
                        "tool/test_b.py": a_tool_test(marked("ran", "b"), "test_s002_b"),
                    },
                    2,
                )
                status, lines = self.gate_at(made, None)
                self.assertEqual((1, {1}), (status, self.failed(lines)), f"{lines}")
                self.assertEqual({"b"}, set(marks(made[0], "ran")))
                told = [line["message"] for line in lines if "`test_a.py`" in line["message"]]
                self.assertTrue(told, f"no failure names the file: {lines}")
                self.assertIn("ended without saying what became of its tests", told[0])
                self.assertNotIn("test_b.py", told[0])

    def test_s052_each_process_that_ends_without_saying_is_named(self) -> None:
        ending = "import signal\nos.kill(os.getpid(), signal.SIGKILL)\ntime.sleep(60)"
        made = self.made(
            {
                "tool/test_a.py": a_tool_test(ending, "test_s001_a"),
                "tool/test_b.py": a_tool_test("pass", "test_s002_b"),
                "tool/test_c.py": a_tool_test(ending, "test_s003_c"),
            },
            3,
        )
        status, lines = self.gate_at(made, None)
        self.assertEqual((1, {1, 3}), (status, self.failed(lines)), f"{lines}")
        text = " ".join(line["message"] for line in lines)
        for file in ("`test_a.py`", "`test_c.py`"):
            self.assertIn(file, text, f"{lines}")

    def test_s052_each_test_of_the_folder_is_run_once_where_packages_lie_below_it(self) -> None:
        def adds(label: str, up: int) -> str:
            """The lines that add a line, with the process's id, to `data/ran/<label>`, in a
            file that lies `up` folders below the tree's own."""
            return (
                f'left = Path(__file__).resolve().parents[{up}] / "data" / "ran"\n'
                "left.mkdir(parents=True, exist_ok=True)\n"
                f'with open(left / "{label}", "a") as ran:\n'
                '    ran.write(f"{os.getpid()}\\n")\n'
            )

        # A file of the same name lies below another, and a package has a test of its own,
        # which the gate's rules of coverage do not read and its runner does run.
        made = self.made(
            {
                "tool/test_x.py": a_tool_test(adds("upper", 3), "test_s001_upper"),
                "tool/sub/__init__.py": a_tool_test(adds("package", 4), "test_s001_package"),
                "tool/sub/test_x.py": a_tool_test(adds("lower", 4), "test_s002_lower"),
            },
            2,
        )
        status, lines = self.gate_at(made, None)
        self.assertEqual((0, []), (status, lines))
        ran = {label: len(text.splitlines()) for label, text in marks(made[0], "ran").items()}
        self.assertEqual({"upper": 1, "lower": 1, "package": 1}, ran, "how many times each test was run")

    def test_s052_nothing_is_run_again(self) -> None:
        def first_time(then: str) -> str:
            """A test that does `then` where it has not been run before in this run of the gate."""
            body = marked("pids", "a") + 'before = left.parent / "once"\n'
            body += "if not before.exists():\n    before.write_text('')\n"
            return body + "".join(f"    {line}\n" for line in then.splitlines())

        for name, then in {"it fails once": 'self.fail("zz-once")', "it dies once": KILLED}.items():
            with self.subTest(name):
                made = self.made(
                    {
                        "tool/test_a.py": a_tool_test(first_time(then), "test_s001_a"),
                        "tool/test_b.py": a_tool_test(marked("pids", "b"), "test_s002_b"),
                    },
                    2,
                )
                status, lines = self.gate_at(made, None)
                self.assertEqual((1, {1}), (status, self.failed(lines)), f"it was tried again: {lines}")
                self.assert_apart(made[0], 2)
                if then == KILLED:
                    self.assert_dead(lines, "test_a.py")

    def test_s052_the_dead_process_of_a_folder_with_one_file_is_named_too(self) -> None:
        made = self.made({"tool/test_a.py": a_tool_test(KILLED, "test_s001_a")}, 1)
        status, lines = self.gate_at(made, None)
        self.assertEqual(1, status, f"{lines}")
        self.assert_dead(lines, "test_a.py")
        self.assertIn("the tests under `tool/` could not be run", lines[0]["message"])

    def test_s052_a_gate_or_a_runner_that_is_asked_to_stop_leaves_no_file_at_work(self) -> None:
        def file(letter: str) -> str:
            """A test that leaves its process's id and the runner's, and goes on for longer
            than it is waited for. Asked to stop, by either signal that asks, it says so."""
            body = (
                "import signal\n"
                'data = Path(__file__).resolve().parents[3] / "data"\n'
                'for kind in ("pids", "asked"):\n'
                "    (data / kind).mkdir(parents=True, exist_ok=True)\n"
                "def asked(number, frame):\n"
                f'    (data / "asked" / "{letter}").write_text("")\n'
                "    os._exit(0)\n"
                "signal.signal(signal.SIGINT, asked)\n"
                "signal.signal(signal.SIGTERM, asked)\n"
                f'(data / "{letter}.part").write_text(f"{{os.getpid()}} {{os.getppid()}}")\n'
                f'(data / "{letter}.part").replace(data / "pids" / "{letter}")\n'
                "time.sleep(40)"
            )
            return a_tool_test(body, f"test_s00{1 if letter == 'a' else 2}_{letter}")

        made = self.made({"tool/test_a.py": file("a"), "tool/test_b.py": file("b")}, 2)
        folder, commit = made
        # The gate is ended before it can remove its own temporary folder, which is given a
        # place that goes with the made tree.
        scratch = folder.parent / "scratch"
        scratch.mkdir()
        gate_id = folder.parent / "gate-id"
        patches = f"{ONLY_THE_TESTS}import os\nopen({str(gate_id)!r}, 'w').write(str(os.getpid()))\n"
        env = dict(os.environ, TMPDIR=str(scratch), **{AT_ONCE: "2"})
        for ended in ("the gate", "the runner"):
            with self.subTest(ended):
                shutil.rmtree(folder / "data", ignore_errors=True)
                gate_id.unlink(missing_ok=True)
                run_of_gate = threading.Thread(
                    target=gate_patched,
                    args=(folder, ["--json", "--tests", f"F.9={commit}"]),
                    kwargs={"env": env, "patches": patches},
                )
                run_of_gate.start()
                self.addCleanup(run_of_gate.join)
                self.assertTrue(within(COMES, lambda: len(marks(folder, "pids")) == 2), "the two files did not start")
                ids = [[int(word) for word in text.split()] for text in marks(folder, "pids").values()]
                files = [own for own, _ in ids]
                gate, runner = int(gate_id.read_text()), ids[0][1]
                # Whatever this test finds, nothing that it started is left.
                for process in (*files, runner, gate):
                    self.addCleanup(kill_if_alive, process)
                os.kill(gate if ended == "the gate" else runner, signal.SIGTERM)
                gone = within(10.0, lambda: not any(map(alive, files)))
                left = [process for process in files if alive(process)]
                for process in left:
                    kill_if_alive(process)
                self.assertTrue(gone, f"still at work after {ended} was ended: {left}")
                self.assertEqual({"a", "b"}, set(marks(folder, "asked")), "a file's process was not asked to stop")
                run_of_gate.join(COMES)
                self.assertFalse(run_of_gate.is_alive(), "the gate did not end")

    def assert_dead(self, lines: list[dict], file: str) -> None:
        """A line names the file as that of a process that ended without saying."""
        told = [line["message"] for line in lines if f"`{file}`" in line["message"] and ENDED in line["message"]]
        self.assertTrue(told, f"no line says of {file} that its process {ENDED}: {lines}")

    def test_s052_a_dead_process_is_named_whatever_else_fails_in_the_folder(self) -> None:
        with self.subTest("a test of another file fails"):
            made = self.made(
                {
                    "tool/test_a.py": a_tool_test(KILLED, "test_s001_a"),
                    "tool/test_b.py": a_tool_test('self.fail("zz")', "test_s002_b"),
                },
                2,
            )
            status, lines = self.gate_at(made, None)
            self.assertEqual((1, {1, 2}), (status, self.failed(lines)), f"{lines}")
            self.assert_dead(lines, "test_a.py")
        with self.subTest("another file cannot be loaded"):
            made = self.made(
                {
                    "tool/test_a.py": 'raise RuntimeError("zz-cannot-load")\n\n\n'
                    "class Made:\n    def test_s001_a(self) -> None:\n        pass\n",
                    "tool/test_b.py": a_tool_test(KILLED, "test_s002_b"),
                    "tool/test_c.py": a_tool_test("pass", "test_s003_c"),
                },
                3,
            )
            status, lines = self.gate_at(made, None)
            self.assertEqual((1, {1, 2}), (status, self.failed(lines)), f"{lines}")
            self.assert_dead(lines, "test_b.py")
            self.assertTrue([line for line in lines if "zz-cannot-load" in line["message"]], f"{lines}")

    def test_s052_the_other_files_are_still_run_and_read_after_a_process_has_died(self) -> None:
        with self.subTest("a file that has not started"):
            made = self.made(
                {
                    "tool/test_a.py": a_tool_test(KILLED, "test_s001_a"),
                    "tool/test_b.py": a_tool_test(marked("ran", "b"), "test_s002_b"),
                },
                2,
            )
            status, lines = self.gate_at(made, "1")
            self.assertEqual((1, {1}), (status, self.failed(lines)), f"{lines}")
            self.assertEqual({"b"}, set(marks(made[0], "ran")))
            self.assert_dead(lines, "test_a.py")
        with self.subTest("a file that is running"):
            # The first dies only once the second has started, and the second goes on for a
            # while after that.
            dies = waits_for("started", "b", 8.0) + marked("dying", "a") + KILLED
            stays = marked("started", "b") + waits_for("dying", "a", 8.0) + "time.sleep(1.0)\n" + marked("ran", "b")
            made = self.made(
                {
                    "tool/test_a.py": a_tool_test(dies, "test_s001_a"),
                    "tool/test_b.py": a_tool_test(stays, "test_s002_b"),
                },
                2,
            )
            status, lines = self.gate_at(made, "2")
            self.assertEqual((1, {1}), (status, self.failed(lines)), f"{lines}")
            self.assertEqual({"b"}, set(marks(made[0], "ran")), "the file that was running did not end its test")
            self.assert_dead(lines, "test_a.py")

    def test_s052_a_dead_process_has_its_part_in_the_kept_file(self) -> None:
        unfinished = 'os.write(1, b"zz-unfinished")\n' + KILLED
        made = self.made(
            {
                "tool/test_a.py": a_tool_test(unfinished, "test_s001_a"),
                "tool/test_b.py": a_tool_test('os.write(1, b"zz-b-said\\n")', "test_s002_b"),
            },
            2,
        )
        status, lines = self.gate_at(made, None)
        self.assertEqual((1, {1}), (status, self.failed(lines)), f"{lines}")
        kept = (made[0] / "target/gate/F.9-tool.log").read_text().splitlines()
        heads = [f"--- file: test_{letter}.py ---" for letter in "ab"]
        self.assertEqual(heads, [line for line in kept if "--- file: " in line], "the lines that name the files")
        first, second = (kept.index(head) for head in heads)
        self.assertIn("zz-unfinished", kept[first + 1 : second], "what the dead process printed is not in its part")
        self.assertIn("zz-b-said", kept[second + 1 :])


# ---------------------------------------------------------------------------------------
# What 53, 54 and 55 share: a tree of several made-up units
# ---------------------------------------------------------------------------------------

# Each made-up unit's statements. Where a test is run, it leaves the mark `<unit>-s<number>`
# under `data/ran`. `F.6` is in the work list, has no folder and is not joined.
NAMES = ("F.6", "F.7", "F.8", "F.9")
IDENTITY = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
F9 = [("test", True), ("test, waits for `F.6`", False)]
# Two tests of one unit, so that what is counted by units is not counted by tests.
F8 = [("test", False), ("test", False)]
F7 = [
    ("test", False),
    ("test, waits for `F.9`", True),
    ("test, waits for `F.9`, `F.6`", False),
    ("test, waits for `F.9`, `F.8`", True),
    ("test, waits for `F.6`", False),
]
# What a run of `F.9` alone runs of those.
OF_F9 = {"F.9-s001", "F.7-s002", "F.7-s004"}


def unit_files(unit: str, statements: list[tuple[str, bool]]) -> dict[str, str]:
    """The list and the file of tests of a made-up unit. Each of `statements` is the line
    that says how it is tried, and whether its test passes. One tried by hand has no test."""
    listed = "".join(f"{n}. **Case {n}** holds.\n   - {how}\n" for n, (how, _) in enumerate(statements, 1))
    files = {f"acceptance/{unit}/statements.md": f"# `{unit}` {TITLE}\n\n{listed}"}
    text = "import os\nimport unittest\nfrom pathlib import Path\n\n\nclass Made(unittest.TestCase):\n"
    for number, (how, passes) in enumerate(statements, 1):
        if how.startswith("by hand"):
            continue
        body = marked("ran", f"{unit}-s{number:03d}") + ("" if passes else 'self.fail("zz")\n')
        text += f"    def test_s{number:03d}_tried(self) -> None:\n"
        text += "".join(f"        {line}\n" for line in body.splitlines())
    if "def test_" in text:
        files[f"acceptance/{unit}/tool/test_made.py"] = text
    return files


class OneUnit(Runs):
    """Made trees of several units. It has no test of its own."""

    def units(
        self, units: dict[str, list[tuple[str, bool]]], joined: tuple[str, ...], more: dict[str, str] | None = None
    ) -> tuple[Path, str]:
        """A made tree with these units, those of `joined` recorded as joined, and the files
        `more`. Returns it with its last commit, which holds every unit's folder."""
        work = "## Made\n\n" + "".join(f"### `{name}` {TITLE}\n\n" for name in NAMES)
        files = {"docs/orchestration/work-list.md": work, **(more or {})}
        for unit, statements in units.items():
            files.update(unit_files(unit, statements))
        made = self.committed(self.tree([], {}), files)
        record = ""
        for unit in joined:
            done = run(["git", "rev-parse", f"HEAD:acceptance/{unit}"], cwd=made[0])
            self.assertEqual(0, done.returncode, said(done))
            record += f"{unit}\t{done.stdout.strip()}\n"
        return self.committed(made, {"acceptance/joined.tsv": record})

    def three(self, **changed: list[tuple[str, bool]]) -> tuple[Path, str]:
        """`F.9` in flight, and `F.8` and `F.7` joined."""
        units = {"F.9": F9, "F.8": F8, "F.7": F7}
        units.update({name.replace("_", "."): statements for name, statements in changed.items()})
        return self.units(units, ("F.8", "F.7"))

    def alone(self, made: tuple[Path, str], *arguments: str, patches: str = "", terminal: bool = False):
        """The gate as it is run by hand, with `--tests` for `F.9` and these arguments, its
        standard output as it is."""
        folder, commit = made
        shutil.rmtree(folder / "data", ignore_errors=True)
        words = [*arguments, "--tests", f"F.9={commit}"]
        return gate_patched(folder, words, patches=ONLY_THE_TESTS + patches, terminal=terminal)

    def ran(self, made: tuple[Path, str]) -> set[str]:
        return set(marks(made[0], "ran"))

    def of_unit(self, made: tuple[Path, str], *arguments: str, patches: str = "") -> tuple[int, list[str], list[dict]]:
        """`run_gate` with no mark left from an earlier run: the status, the failures as
        `path: message`, and the lines that are owed."""
        shutil.rmtree(made[0] / "data", ignore_errors=True)
        done, lines = self.run_gate(made, *arguments, patches=patches)
        failures = [f"{line['path']}: {line['message']}" for line in lines if line["check"] != "owed"]
        return done.returncode, failures, [line for line in lines if line["check"] == "owed"]


# ---------------------------------------------------------------------------------------
# 53: what the gate of one unit runs
# ---------------------------------------------------------------------------------------


# The gate's modules that each have a check, the tools of each language among them.
CHECKS = ("documents", "worklist", "roles", "toolchain", "seams", "licences", "kept_out", "network", "english")


class Chosen(OneUnit):
    def test_s053_the_units_own_tests_and_those_that_wait_for_it_are_run_and_no_other(self) -> None:
        made = self.three()
        status, failures, owed = self.of_unit(made, "--unit", "F.9")
        self.assertEqual((0, []), (status, failures))
        self.assertEqual(OF_F9, self.ran(made))
        # `F.9` is not joined: a test that waits for it is run, and is owed all the same.
        line = "statement 2: its test waits for `F.9`, which is not joined"
        self.assertIn(("acceptance/F.7/statements.md", line), [(one["path"], one["message"]) for one in owed])

    def test_s053_a_run_without_the_option_runs_what_it_ran_before(self) -> None:
        made = self.three()
        _, _, owed = self.of_unit(made)
        self.assertEqual({"F.9-s001", "F.8-s001", "F.8-s002", "F.7-s001"}, self.ran(made))
        self.assertEqual([], [line for line in owed if "were not run" in line["message"]])

    def test_s053_the_same_once_the_unit_is_joined(self) -> None:
        made = self.units({"F.9": F9, "F.8": F8, "F.7": F7}, ("F.8", "F.7", "F.9"))
        status, failures, _ = self.of_unit(made, "--unit", "F.9")
        self.assertEqual((0, []), (status, failures))
        self.assertEqual(OF_F9, self.ran(made))

    def test_s053_a_test_that_waits_for_the_unit_and_fails_fails_the_run(self) -> None:
        f7 = [F7[0], ("test, waits for `F.9`", False), *F7[2:]]
        made = self.three(F_7=f7)
        status, failures, _ = self.of_unit(made, "--unit", "F.9")
        self.assertEqual(1, status)
        self.assertEqual(1, len(failures), f"{failures}")
        self.assertRegex(failures[0], r"^acceptance/F\.7/statements\.md: statement 2: `test_s002_tried` fails")

    def test_s053_a_unit_that_is_not_joined_is_still_held_to_the_keeping_of_its_tests(self) -> None:
        made = self.three()
        shutil.rmtree(made[0] / "data", ignore_errors=True)
        done = gate_patched(made[0], ["--json", "--unit", "F.9"], patches=ONLY_THE_TESTS)
        self.assertEqual(1, done.returncode, said(done))
        self.assertEqual(
            ["the unit is not joined, and the gate was not given its tests' commit, as `--tests F.9=<commit>`"],
            [line["message"] for line in json.loads(done.stdout)],
        )

    def test_s053_before_the_unit_has_code_the_tests_that_wait_for_it_are_not_run_and_are_owed(self) -> None:
        made = self.three(F_9=[("test", False), F9[1]])
        status, failures, owed = self.of_unit(made, "--unit", "F.9", "--empty", "F.9")
        self.assertEqual((0, []), (status, failures))
        self.assertEqual({"F.9-s001"}, self.ran(made))
        waiting = [line["message"] for line in owed if line["path"] == "acceptance/F.7/statements.md"]
        for number in (2, 3, 4):
            self.assertTrue(
                [m for m in waiting if m.startswith(f"statement {number}: its test waits for `F.9`")],
                f"statement {number} of F.7 is not owed as today: {waiting}",
            )

    def test_s053_before_code_a_waiting_tests_unit_is_counted_only_where_the_unit_is_joined(self) -> None:
        # Every test of `F.7` waits, so it is counted only for the one that waits for `F.9`.
        units = {"F.9": [("test", False), F9[1]], "F.8": F8, "F.7": [F7[1], F7[4]]}
        waits = "statement 1: its test waits for `F.9`, which is not joined"
        for joined, others in (((), 1), (("F.9",), 2)):
            with self.subTest(joined=joined):
                made = self.units(units, ("F.8", "F.7", *joined))
                done = self.alone(made, "--unit", "F.9", "--empty", "F.9", "--json", "--owed")
                self.assertEqual(0, done.returncode, said(done))
                self.assertEqual({"F.9-s001"}, self.ran(made))
                self.assertIn(f"other units with tests not run: {others};", done.stderr)
                lines = json.loads(done.stdout)
                self.assertEqual(bool(joined), not_run("F.7") in lines, f"{lines}")
                self.assertEqual(not joined, waits in [line["message"] for line in lines], f"{lines}")

    def test_s053_the_checks_the_trial_and_the_rules_that_need_no_run_hold_for_every_unit(self) -> None:
        def result(number: int, verdict: str, commit: str) -> str:
            given = {"unit": "F.8", "statement": number, "verdict": verdict, "commit": commit, "numbers": {}}
            return json.dumps(given) + "\n"

        # `F.8`: a result by hand and a stored slow result that fail, and a statement with no
        # test. `F.7`: its folder is changed after it was recorded as joined.
        f8 = [
            ("test", False),
            ("by hand: the owner has to listen. Result: `harness/F.8/s002.json`", False),
            ("test, slow", False),
        ]
        made = self.units(
            {"F.9": F9, "F.8": f8, "F.7": F7},
            ("F.8", "F.7"),
            more={"harness/F.8/s002.json": result(2, "fails", "0" * 40)},
        )
        folder = made[0]
        listed = folder / "acceptance/F.8/statements.md"
        record = (folder / "acceptance/joined.tsv").read_text()
        listed.write_text(listed.read_text() + "4. **Case 4** holds.\n   - test\n")
        made = self.committed(made, {"acceptance/F.7/tool/notes.py": "# added after the join\n"})
        tree = run(["git", "rev-parse", "HEAD:acceptance/F.8"], cwd=folder).stdout.strip()
        record = re.sub(r"(?m)^F\.8\t.*$", f"F.8\t{tree}", record)
        made = self.committed(made, {"acceptance/joined.tsv": record})
        write(folder, "tools/gate/results/F.8/s003.json", result(3, "fails", made[1]))

        patches = (
            "from documents import Failure\n"
            + "".join(
                f"{name}.check = lambda *a, **k: [Failure('{name}', 'docs/x.md', 1, 'zz-ran-{name}')]\n"
                for name in CHECKS
            )
            + f"selftest.run = lambda: open({str(folder.parent / 'tried')!r}, 'w').write('x') and []\n"
        )
        status, failures, _ = self.of_unit(made, "--unit", "F.9", patches=patches)
        text = "\n".join(failures)
        self.assertEqual(1, status)
        self.assertTrue((folder.parent / "tried").is_file(), "the gate's trial of itself was not run")
        for name in CHECKS:
            self.assertIn(f"docs/x.md: zz-ran-{name}", failures, f"the check of `{name}` was not run")
        for wanted in (
            r"harness/F\.8/s002\.json: statement 2 of `F\.8` fails, by its result",
            r"tools/gate/results/F\.8/s003\.json: statement 3 of `F\.8` fails, by its result",
            r"acceptance/F\.8/statements\.md: statement 4 has no test",
            r"acceptance/F\.7/statements\.md: the folder is not what `acceptance/joined\.tsv` holds",
        ):
            self.assertRegex(text, wanted)
        self.assertEqual(4 + len(CHECKS), len(failures), f"{failures}")
        self.assertEqual(OF_F9, self.ran(made))

    def test_s053_a_unit_with_no_folder_is_told_as_tests_tells_it(self) -> None:
        made = self.three()
        status, failures, _ = self.of_unit(made, "--unit", "F.5")
        self.assertEqual(1, status)
        self.assertEqual(
            ["acceptance/F.5: the gate was given `F.5`, which has no folder under `acceptance/`"], failures
        )
        self.assertEqual(set(), self.ran(made))


# ---------------------------------------------------------------------------------------
# 54: what a run of one unit says of what it did not run
# ---------------------------------------------------------------------------------------


def notice(unit: str, others: int) -> str:
    return (
        f"gate: a run of the unit `{unit}` alone: other units with tests not run: {others}; "
        "the whole is tried at the join"
    )


def not_run(unit: str) -> dict:
    return {
        "check": "owed",
        "path": f"acceptance/{unit}/statements.md",
        "line": 0,
        "message": f"the tests of `{unit}` were not run: this run is of `F.9` alone",
    }


class SaidOfTheRest(OneUnit):
    def test_s054_one_line_on_standard_error_and_nothing_on_standard_output(self) -> None:
        made = self.three()
        done = self.alone(made, "--unit", "F.9")
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual("", done.stdout)
        self.assertEqual(notice("F.9", 2) + "\n", done.stderr)

    def test_s054_the_line_is_written_at_a_terminal_too_and_by_a_run_that_fails(self) -> None:
        made = self.three(F_9=[("test", False), F9[1]])
        for terminal in (False, True):
            with self.subTest(terminal=terminal):
                done = self.alone(made, "--unit", "F.9", terminal=terminal)
                self.assertEqual(1, done.returncode, said(done))
                self.assertEqual(1, done.stderr.splitlines().count(notice("F.9", 2)), said(done))

    def test_s054_a_run_that_gives_no_verdict_does_not_write_it(self) -> None:
        made = self.three()
        done = self.alone(made, "--unit", "F.9", patches="selftest.run = lambda: ['zz-trial']\n")
        self.assertEqual(2, done.returncode, said(done))
        self.assertIn("a check failed its own trial: zz-trial", done.stderr)
        self.assertNotIn("a run of the unit", done.stderr)

    def test_s054_a_unit_is_counted_where_a_test_that_the_whole_gate_runs_was_not_run(self) -> None:
        # Every test of `F.7` that the whole gate would run waits for `F.9`, and is run here;
        # `F.8` has none that the whole gate would run either: by hand, slow, and waiting.
        f7 = [("test, waits for `F.9`", True), ("test, waits for `F.6`", False)]
        f8 = [
            ("by hand: the owner has to listen. Result: `harness/F.8/s001.json`", False),
            ("test, slow", False),
            ("test, waits for `F.6`", False),
        ]
        made = self.units({"F.9": F9, "F.8": f8, "F.7": f7}, ("F.8", "F.7"))
        done = self.alone(made, "--unit", "F.9")
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual(notice("F.9", 0) + "\n", done.stderr)
        _, _, owed = self.of_unit(made, "--unit", "F.9")
        self.assertEqual([], [line for line in owed if "were not run" in line["message"]])

    def test_s054_under_owed_one_line_to_each_unit_with_tests_not_run(self) -> None:
        # `F.8` has two tests under `tool/` and one under another runner's folder, which is
        # not run, and so needs none of that runner's tools.
        elsewhere = {"acceptance/F.8/pipeline/test_more.py": pytest_test("pass", "test_s001_elsewhere")}
        made = self.units({"F.9": F9, "F.8": F8, "F.7": F7}, ("F.8", "F.7"), more=elsewhere)
        status, failures, owed = self.of_unit(made, "--unit", "F.9")
        self.assertEqual((0, []), (status, failures))
        told = [line for line in owed if "were not run" in line["message"]]
        self.assertEqual([not_run("F.7"), not_run("F.8")], sorted(told, key=lambda line: line["path"]))

        plain = self.alone(made, "--unit", "F.9", "--owed")
        self.assertEqual(0, plain.returncode, said(plain))
        line = not_run("F.8")
        self.assertIn(f"{line['path']}:0: owed: {line['message']}", plain.stdout.splitlines())

        without = self.alone(made, "--unit", "F.9")
        self.assertEqual("", without.stdout, "an owed line was printed without --owed")

    def test_s054_the_times_name_the_unit_that_the_run_was_of(self) -> None:
        made = self.three()
        done = self.alone(made, "--unit", "F.9")
        self.assertEqual(0, done.returncode, said(done))
        times = json.loads((made[0] / TIMES).read_text())
        self.assertEqual({"self-test", "checks", "tests", "unit"}, set(times), f"{times}")
        self.assertEqual("F.9", times["unit"])
        self.assertEqual({"F.9", "F.7"}, set(times["tests"]), "a unit whose tests were not run has a time")
        self.alone(made)
        self.assertNotIn("unit", json.loads((made[0] / TIMES).read_text()), "a whole run names a unit")

    def test_s054_nothing_else_is_written_of_a_unit_whose_tests_were_not_run(self) -> None:
        made = self.three()
        done = self.alone(made, "--unit", "F.9")
        self.assertEqual(0, done.returncode, said(done))
        kept = {path.name for path in (made[0] / "target/gate").iterdir()}
        self.assertEqual({".gitignore", "times.json", "F.9-tool.log", "F.7-tool.log"}, kept)
        self.assertFalse((made[0] / "tools/gate/results/F.8").exists())
        status = run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=made[0])
        self.assertEqual("", status.stdout)


# ---------------------------------------------------------------------------------------
# 55: what is refused
# ---------------------------------------------------------------------------------------

REFUSED = (
    "gate: no verdict is given: --unit is not taken with --slow: the slow part is of the whole tree, "
    "and its results name the commit"
)


class Refused(OneUnit):
    def marker(self, made: tuple[Path, str]) -> str:
        """The patches that leave a file where the trial of the gate is run."""
        return f"selftest.run = lambda: open({str(made[0].parent / 'tried')!r}, 'w').write('x') and []\n"

    def assert_nothing_ran(self, made: tuple[Path, str]) -> None:
        self.assertFalse((made[0].parent / "tried").exists(), "the gate's trial was run")
        self.assertEqual(set(), self.ran(made))
        self.assertFalse((made[0] / TIMES).exists())
        self.assertFalse((made[0] / "tools/gate/results").exists())

    def test_s055_unit_with_slow_gives_no_verdict_and_runs_nothing(self) -> None:
        made = self.three()
        for more in ((), ("--json", "--owed")):
            with self.subTest(more=more):
                done = self.alone(made, "--unit", "F.9", "--slow", *more, patches=self.marker(made))
                self.assertEqual((2, "", REFUSED + "\n"), (done.returncode, done.stdout, done.stderr), said(done))
                self.assert_nothing_ran(made)

    def test_s055_the_refusal_comes_before_the_tree_is_looked_at(self) -> None:
        made = self.three()
        write(made[0], "docs/orchestration/changed.txt", "not committed\n")
        # Nor is it asked first whether the dependencies are installed.
        missing = "toolchain.ready = lambda root: 'zz-not-installed'\n"
        done = self.alone(made, "--slow", "--unit", "F.9", patches=self.marker(made) + missing)
        self.assertEqual((2, "", REFUSED + "\n"), (done.returncode, done.stdout, done.stderr), said(done))

    def test_s055_unit_with_empty_of_another_unit_gives_no_verdict_and_runs_nothing(self) -> None:
        made = self.three()
        # A changed file, and dependencies that are not installed: neither is looked at.
        write(made[0], "docs/orchestration/changed.txt", "not committed\n")
        patches = self.marker(made) + "toolchain.ready = lambda root: 'zz-not-installed'\n"
        line = (
            "gate: no verdict is given: --unit F.9 is not taken with --empty F.8: "
            "the tests of F.8 itself would not be run\n"
        )
        for arguments in (
            ("--unit", "F.9", "--empty", "F.8"),
            ("--empty", "F.9", "--empty", "F.8", "--unit", "F.9", "--json", "--owed"),
        ):
            with self.subTest(arguments=arguments):
                done = self.alone(made, *arguments, patches=patches)
                self.assertEqual((2, "", line), (done.returncode, done.stdout, done.stderr), said(done))
                self.assert_nothing_ran(made)

    def test_s055_unit_given_twice_is_a_command_that_is_not_understood(self) -> None:
        made = self.three()
        for second in ("F.8", "F.9"):
            with self.subTest(second=second):
                done = self.alone(made, "--unit", "F.9", "--unit", second, patches=self.marker(made))
                self.assertEqual((2, ""), (done.returncode, done.stdout), said(done))
                self.assertIn("usage:", done.stderr)
                self.assertIn("--unit", done.stderr.splitlines()[-1])
                self.assert_nothing_ran(made)
        done = self.alone(made, "--unit", "F.9")
        self.assertEqual(0, done.returncode, "given once it is understood: " + said(done))


if __name__ == "__main__":
    unittest.main()
