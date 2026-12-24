"""Runs the tests of one `tool/` folder and says what became of each.

    python3 tools/gate/tool_tests.py acceptance/00.a/tool [number ...]

The numbers are those of statements whose tests are left out. The last line printed
begins with `MARK` and holds, as JSON, each test's name with `pass`, `fail` or `skip`,
an error where the folder's files could not be loaded, and under `ended` a sentence for
each file whose process ended without saying what became of its tests. `units.py` reads
that line. Before it comes the traceback of each test that failed, which `units.py` keeps
with the rest of what was printed.

Each file of tests is run in a process of its own, as `tool_tests.py --file test_tree.py
FOLDER [number ...]`, and several at once, as statement 52 of `00.a` has it: no more than
`GATE_TOOL_JOBS` says, or where it is unset or empty half the processors, at least 1 and at
most 4. What each process prints goes to files of its own, so that none waits on a full
pipe, and is printed once all have ended, in the order of the files' paths, each part under
a line that names its file where the folder has more than one. A process that the runner
leaves running, where it ends before them, as when the gate that started it is gone, is
asked to stop as Ctrl-C would ask it, by its own process id, and killed `GRACE` seconds
later; and a file's process whose runner is gone stops itself the same way.
Known and left untried: Ctrl-C at a terminal, which reaches every process at once; a second
interrupt; a cleanup cut short by the kill at `GRACE`, such as a long removal of a copy of
the tree; and the processes that a file's tests start, which the runner never asks to stop.

Each test of the folder is run once: a file's process runs that file's tests and no other
file's, and the tests written in a package's `__init__.py` run in the first file's process.

A test is named by its method, so two classes of one folder that give a method the same
name count as one test: it fails if either does, and is skipped if either is. A method
that is a generator fails, since calling it would run none of its body, and so does a
coroutine in a class that is no `unittest.IsolatedAsyncioTestCase`.
"""

from __future__ import annotations

import fnmatch
import inspect
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.loader
from pathlib import Path
from types import ModuleType
from typing import BinaryIO

MARK = "GATE-TOOL-TESTS "
NUMBER = re.compile(r"^test_s(\d{3})_")
# The word before a file's path that makes this a run of that one file's tests.
FILE = "--file"
# The environment variable that bounds how many files' processes run at once.
JOBS = "GATE_TOOL_JOBS"
ENDED = "ended without saying what became of its tests"
# Seconds between two looks at whether a process has ended, and whether its parent is gone.
LOOK = 0.05
# Seconds that a file's process is given to stop, once asked, before it is killed.
GRACE = 60.0


# Of two tests with one name, the worse outcome is kept.
RANK = {"pass": 0, "skip": 1, "fail": 2}


class Outcomes(unittest.TestResult):
    """Keeps one word for each test that was run."""

    def __init__(self) -> None:
        super().__init__()
        self.buffer = True
        self.found: dict[str, str] = {}
        self.broken: list[str] = []

    def _set(self, test: unittest.TestCase, word: str, error: object = None) -> None:
        name = getattr(test, "_testMethodName", None)
        if name is None:
            # A file that could not be loaded, or a class whose set-up failed.
            self.broken.append(f"{test}: {error}")
        elif RANK[word] > RANK[self.found.get(name, "pass")] or name not in self.found:
            self.found[name] = word

    def addSuccess(self, test: unittest.TestCase) -> None:
        self._set(test, "pass")

    def addFailure(self, test: unittest.TestCase, err: object) -> None:
        super().addFailure(test, err)  # type: ignore[arg-type]
        self._set(test, "fail", self.failures[-1][1])

    def addError(self, test: unittest.TestCase, err: object) -> None:
        super().addError(test, err)  # type: ignore[arg-type]
        self._set(test, "fail", self.errors[-1][1])

    def addSkip(self, test: unittest.TestCase, reason: str) -> None:
        self._set(test, "skip")

    def addExpectedFailure(self, test: unittest.TestCase, err: object) -> None:
        super().addExpectedFailure(test, err)  # type: ignore[arg-type]
        self._set(test, "fail")

    def addUnexpectedSuccess(self, test: unittest.TestCase) -> None:
        super().addUnexpectedSuccess(test)
        self._set(test, "fail")

    def addSubTest(self, test: unittest.TestCase, subtest: unittest.TestCase, err: object) -> None:
        super().addSubTest(test, subtest, err)  # type: ignore[arg-type]
        if err is not None:
            self._set(test, "fail")

    def print_errors(self) -> None:
        """Prints the traceback of each test that failed, as unittest's own runner does, so
        that the message of a failure is among what the gate keeps of the run."""
        unexpected = [(test, "it is marked as an expected failure, and passed\n") for test in self.unexpectedSuccesses]
        for word, listed in (
            ("FAIL", self.failures),
            ("ERROR", self.errors),
            ("EXPECTED FAILURE", self.expectedFailures),
            ("UNEXPECTED SUCCESS", unexpected),
        ):
            for test, traceback in listed:
                print(f"\n{'=' * 70}\n{word}: {test}\n{'-' * 70}\n{traceback}")


# A package that defines `load_tests` is not handled, and no folder of tests has one.
class OneFile(unittest.TestLoader):
    """The discovery of one file's tests. Discovery by the file's bare name would also load a
    file of that name in each package below, and the tests written in the `__init__.py` of
    each package that it passes through: those are loaded only where `packages` is true."""

    def __init__(self, path: str, packages: bool) -> None:
        super().__init__()
        self.path = path
        self.packages = packages

    def _match_path(self, path: str, full_path: str, pattern: str) -> bool:
        return os.path.abspath(full_path) == self.path

    def loadTestsFromModule(self, module: ModuleType, *, pattern: str | None = None) -> unittest.TestSuite:
        if hasattr(module, "__path__") and not self.packages:
            return self.suiteClass()
        return super().loadTestsFromModule(module, pattern=pattern)


def flat(suite: unittest.TestSuite) -> list[unittest.TestCase]:
    tests: list[unittest.TestCase] = []
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            tests.extend(flat(item))
        else:
            tests.append(item)
    return tests


def main(arguments: list[str]) -> int:
    if arguments[0] == FILE:
        return run_file(arguments[2], arguments[1], {int(number) for number in arguments[3:]})
    return run_folder(arguments[0], arguments[1:])


def run_folder(folder: str, left_out: list[str]) -> int:
    """Runs each file of tests of the folder in a process of its own, as many at once as the
    bound says, and prints what each printed and one mark for them all."""
    given = os.environ.get(JOBS, "")
    if given and not (re.fullmatch("[0-9]+", given) and int(given) >= 1):
        error = (
            f"the environment variable `{JOBS}` is `{given}`, and it is to be a whole number of at "
            "least 1, written in digits, or unset or empty"
        )
        print("\n" + MARK + json.dumps({"tests": {}, "error": error, "ended": []}))
        return 0
    # Half the processors, at most 4: statement 52 of `00.a` gives the figures that chose it.
    bound = int(given) if given else max(1, min(4, (os.cpu_count() or 1) // 2))
    files = files_of(Path(folder))
    # Stopped by its process id, the runner stops the files' processes before it ends.
    signal.signal(signal.SIGTERM, lambda number, frame: sys.exit(128 + number))
    gate = os.getppid()
    with tempfile.TemporaryDirectory(prefix="gate-tool-tests-") as scratch:
        held = Path(scratch)
        waiting = list(range(len(files)))
        running: dict[int, subprocess.Popen[bytes]] = {}
        status: dict[int, int] = {}
        try:
            while waiting or running:
                while waiting and len(running) < bound:
                    index = waiting.pop(0)
                    words = [sys.executable, os.path.abspath(__file__), FILE, files[index], folder, *left_out]
                    with open(held / f"{index}.out", "wb") as out, open(held / f"{index}.err", "wb") as err:
                        running[index] = subprocess.Popen(words, stdout=out, stderr=err)
                for index, process in list(running.items()):
                    if process.poll() is not None:
                        status[index] = process.returncode
                        del running[index]
                if os.getppid() != gate:
                    return 1  # The gate is gone, and nobody reads what would be printed.
                time.sleep(LOOK)
        finally:
            stop(list(running.values()))
        found: dict[str, str] = {}
        errors: list[tuple[bool, str]] = []
        unsaid: list[str] = []
        sys.stdout.flush()
        for index, file in enumerate(files):
            out = (held / f"{index}.out").read_bytes()
            if len(files) > 1:
                sys.stdout.buffer.write(f"--- file: {file} ---\n".encode())
            relay(out, sys.stdout.buffer)
            relay((held / f"{index}.err").read_bytes(), sys.stdout.buffer if len(files) > 1 else sys.stderr.buffer)
            told = said(out)
            if told is None:
                unsaid.append(f"the process of `{file}` {ENDED}, {how(status[index])}")
                continue
            for name, word in told["tests"].items():
                if name not in found or RANK[word] > RANK[found[name]]:
                    found[name] = word
            if told["error"] is not None:
                errors.append((bool(told.get("loading")), told["error"]))
        sys.stdout.buffer.flush()
        sys.stderr.buffer.flush()
    # As in one process, an error of loading is told before one of a class's set-up.
    error = next((text for loading, text in errors if loading), errors[0][1] if errors else None)
    print("\n" + MARK + json.dumps({"tests": found, "error": error, "ended": unsaid}))
    return 0


def files_of(folder: Path, inside: str = "") -> list[str]:
    """The files of tests that `unittest`'s discovery would load from the folder, by their
    paths from it: each named `test_*.py` as a module is named, there and in each folder below
    it that is a package."""
    found: list[str] = []
    for entry in sorted((folder / inside).iterdir()):
        relative = f"{inside}{entry.name}"
        if entry.is_dir() and (entry / "__init__.py").is_file():
            found += files_of(folder, relative + "/")
        elif entry.is_file() and fnmatch.fnmatch(entry.name, "test_*.py"):
            if unittest.loader.VALID_MODULE_NAME.match(entry.name):
                found.append(relative)
    return sorted(found)


def stop(processes: list[subprocess.Popen[bytes]]) -> None:
    """Stops the files' processes that are still running where the runner ends before them:
    each is asked to stop as Ctrl-C would ask it, by its own process id, and one that has not
    ended `GRACE` seconds later is killed."""
    for process in processes:
        process.send_signal(signal.SIGINT)
    deadline = time.monotonic() + GRACE
    for process in processes:
        try:
            process.wait(max(0.0, deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def relay(printed: bytes, stream: BinaryIO) -> None:
    """Writes what a file's process printed, and ends a last line that it left unfinished."""
    stream.write(printed)
    if printed and not printed.endswith(b"\n"):
        stream.write(b"\n")


def said(printed: bytes) -> dict | None:
    """What a file's process said of its tests in its mark, or nothing where it said nothing
    that can be read."""
    at = printed.rfind(MARK.encode())
    if at < 0:
        return None
    try:
        told = json.loads(printed[at + len(MARK) :].split(b"\n", 1)[0])
    except ValueError:
        return None
    return told if isinstance(told, dict) and isinstance(told.get("tests"), dict) else None


def how(status: int) -> str:
    """How a process ended, by its status as `subprocess` gives it."""
    if status >= 0:
        return f"with status {status}"
    try:
        return f"by the signal {signal.Signals(-status).name}"
    except ValueError:
        return f"by the signal {-status}"


def interrupted(number: int, frame: object) -> None:
    """Ctrl-C, or the runner's asking a file's process to stop. It is raised once, so that a
    second does not cut short the `finally` blocks and the functions run at exit, which are
    all that runs of what the tests clean up: `unittest` lets it pass by `tearDown`."""
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    raise KeyboardInterrupt


def stop_when_orphaned() -> None:
    """Interrupts this process, as Ctrl-C would, once the runner that started it is gone."""
    runner = os.getppid()
    main = threading.main_thread().ident
    assert main is not None

    def watch() -> None:
        while os.getppid() == runner:
            time.sleep(10 * LOOK)
        signal.pthread_kill(main, signal.SIGINT)

    threading.Thread(target=watch, daemon=True).start()


def run_file(folder: str, file: str, left_out: set[int]) -> int:
    """Runs the tests of one file of the folder, in this process, and prints its mark."""
    signal.signal(signal.SIGINT, interrupted)
    stop_when_orphaned()
    loader = OneFile(os.path.abspath(Path(folder, file)), files_of(Path(folder))[:1] == [file])
    suite = loader.discover(folder, pattern=Path(file).name, top_level_dir=folder)
    chosen = unittest.TestSuite()
    for test in flat(suite):
        match = NUMBER.match(getattr(test, "_testMethodName", ""))
        if match is None or int(match.group(1)) not in left_out:
            chosen.addTest(test)
    outcomes = Outcomes()
    never_run: list[str] = []
    for test in flat(chosen):
        name = getattr(test, "_testMethodName", "")
        method = getattr(test, name, None) if name else None
        plain = not isinstance(test, unittest.IsolatedAsyncioTestCase)
        if method is not None and (
            (plain and inspect.iscoroutinefunction(method))
            or inspect.isgeneratorfunction(method)
            or inspect.isasyncgenfunction(method)
        ):
            never_run.append(name)
    chosen.run(outcomes)
    for name in never_run:
        outcomes.found[name] = "fail"
    broken = [str(error) for error in loader.errors] + outcomes.broken
    error = broken[0].strip().splitlines()[-1] if broken else None
    sys.stdout.flush()
    outcomes.print_errors()
    # A test, or a process it started, may have left a line unfinished.
    print("\n" + MARK + json.dumps({"tests": outcomes.found, "error": error, "loading": bool(loader.errors)}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
