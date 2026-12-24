"""Runs the tests of one `tool/` folder and says what became of each.

    python3 tools/gate/tool_tests.py acceptance/00.a/tool [number ...]

The numbers are those of statements whose tests are left out. The last line printed
begins with `MARK` and holds, as JSON, each test's name with `pass`, `fail` or `skip`,
and an error where the folder's files could not be loaded. `units.py` reads that line.
Before it comes the traceback of each test that failed, which `units.py` keeps with the
rest of what was printed.
A test is named by its method, so two classes of one folder that give a method the same
name count as one test: it fails if either does, and is skipped if either is. A method
that is a generator fails, since calling it would run none of its body, and so does a
coroutine in a class that is no `unittest.IsolatedAsyncioTestCase`.
"""

from __future__ import annotations

import inspect
import json
import re
import sys
import unittest

MARK = "GATE-TOOL-TESTS "
NUMBER = re.compile(r"^test_s(\d{3})_")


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


def flat(suite: unittest.TestSuite) -> list[unittest.TestCase]:
    tests: list[unittest.TestCase] = []
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            tests.extend(flat(item))
        else:
            tests.append(item)
    return tests


def main(arguments: list[str]) -> int:
    folder = arguments[0]
    left_out = {int(number) for number in arguments[1:]}
    loader = unittest.TestLoader()
    suite = loader.discover(folder, pattern="test_*.py", top_level_dir=folder)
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
    print("\n" + MARK + json.dumps({"tests": outcomes.found, "error": error}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
