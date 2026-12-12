"""Runs the tests of one `tool/` folder and says what became of each.

    python3 tools/gate/tool_tests.py acceptance/00.a/tool [number ...]

The numbers are those of statements whose tests are left out. The last line printed
begins with `MARK` and holds, as JSON, each test's name with `pass`, `fail` or `skip`,
and an error where the folder's files could not be loaded. `units.py` reads that line.
A test is named by its method, so two classes of one folder that give a method the same
name count as one test, which fails if either does.
"""

from __future__ import annotations

import json
import re
import sys
import unittest

MARK = "GATE-TOOL-TESTS "
NUMBER = re.compile(r"^test_s(\d{3})_")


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
        elif self.found.get(name) != "fail":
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
        self._set(test, "fail")

    def addUnexpectedSuccess(self, test: unittest.TestCase) -> None:
        self._set(test, "fail")

    def addSubTest(self, test: unittest.TestCase, subtest: unittest.TestCase, err: object) -> None:
        if err is not None:
            self._set(test, "fail")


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
    chosen.run(outcomes)
    broken = [str(error) for error in loader.errors] + outcomes.broken
    error = broken[0].strip().splitlines()[-1] if broken else None
    sys.stdout.flush()
    print(MARK + json.dumps({"tests": outcomes.found, "error": error}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
