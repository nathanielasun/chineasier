"""The gate: one command that runs every check a script can make.

    python3 tools/gate

It prints one line for each thing that does not hold, as `path:line: check: message`, and
exits with status 1. When everything holds it prints nothing and exits with status 0.
Status 2 means that no verdict is given: one of the checks no longer finds the fault that
`selftest.py` puts before it, the dependencies have not been installed, a file could not
be read, a tool that the tests need is not installed, the command was not understood, or
the gate itself raised an exception that it does not expect, in a check or in a trial.
The reason is then on standard error, one line of it for an exception, and nothing is
printed to standard output.

What is owed fails nothing and is printed only when `--owed` asks for it, after the
failures, as lines whose check is `owed`.

`docs/orchestration/README.md` section 6 says what the gate decides and which parts it
gains as the program is built. Today it has the checks of the documents, of the work
list, of the role files and of the acceptance tests, and those that the scaffold brought:
the tools of each language, the licences of the dependencies, what is kept out of git,
and the network. `--checks` prints the commands of the tools of each language, and runs
none.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

import documents
import errors
import kept_out
import licences
import network
import roles
import selftest
import toolchain
import units
import worklist


def main(arguments: list[str] | None = None) -> int:
    """The command. An exception that the gate does not expect, in a check or in a trial,
    gives no verdict: one line on standard error says what was raised and where."""
    try:
        return gate(arguments)
    except Exception as error:
        line = errors.describe(error, Path(__file__).resolve().parent)
        print(f"gate: no verdict is given: an error inside the gate, {line}", file=sys.stderr)
        return 2


def gate(arguments: list[str] | None) -> int:
    parser = argparse.ArgumentParser(
        prog="python3 tools/gate",
        description="Runs every check a script can make, and prints what does not hold.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print the failures as a JSON list, which is empty when everything holds",
    )
    parser.add_argument(
        "--owed",
        action="store_true",
        help="print what is owed as well, after the failures; it changes no status",
    )
    parser.add_argument(
        "--tests",
        action="append",
        default=[],
        metavar="UNIT=COMMIT",
        help="for a unit that is not joined yet, the commit that holds its acceptance tests",
    )
    parser.add_argument(
        "--empty",
        action="append",
        default=[],
        metavar="UNIT",
        help="try the unit's tests before it has code: each must fail, or be marked as passing",
    )
    parser.add_argument(
        "--slow",
        action="store_true",
        help="run the slow tests as well, and write their results",
    )
    parser.add_argument(
        "--checks",
        action="store_true",
        help="print the commands of the tools of each language, one to a line, and run none",
    )
    options = parser.parse_args(arguments)
    in_flight: dict[str, str] = {}
    for pair in options.tests:
        unit, equals, commit = pair.partition("=")
        if not unit or not equals or not commit:
            parser.error(f"--tests takes UNIT=COMMIT, and was given {pair!r}")
        in_flight[unit] = commit

    if options.checks:
        for command in toolchain.commands():
            print(command)
        return 0

    root = Path(__file__).resolve().parents[2]
    reason = toolchain.ready(root)
    if reason is not None:
        print(f"gate: no verdict is given: {reason}", file=sys.stderr)
        return 2

    problems = selftest.run()
    if problems:
        for problem in problems:
            print(f"gate: a check failed its own trial: {problem}", file=sys.stderr)
        return 2

    try:
        failures = documents.check(root) + worklist.check(root) + roles.check(root)
        failures += toolchain.check(root)
        failures += licences.check(root)
        failures += kept_out.check(root)
        failures += network.check(root)
        report = units.check(root, in_flight, frozenset(options.empty), options.slow)
    except (OSError, UnicodeError) as error:
        print(f"gate: a file could not be read, and no verdict is given: {error}", file=sys.stderr)
        return 2
    except units.NoVerdict as error:
        print(f"gate: no verdict is given: {error}", file=sys.stderr)
        return 2
    failures += report.failures

    printed = failures + (report.owed if options.owed else [])
    if options.json:
        print(json.dumps([asdict(line) for line in printed], ensure_ascii=False, indent=2))
    else:
        for line in printed:
            print(line)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
