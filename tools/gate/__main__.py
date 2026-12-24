"""The gate: one command that runs every check a script can make.

    python3 tools/gate

It prints one line for each thing that does not hold, as `path:line: check: message`, and
exits with status 1. When everything holds it prints nothing on standard output and exits
with status 0.
Status 2 means that no verdict is given: one of the checks no longer finds the fault that
`selftest.py` puts before it, the dependencies have not been installed, a file could not
be read, a tool that the tests need is not installed, the command was not understood, the
Python that runs it is older than the gate needs, or the gate itself raised an exception
that it does not expect, in a check or in a trial.
The reason is then on standard error, one line of it for an exception, and nothing is
printed to standard output.

What is owed fails nothing and is printed only when `--owed` asks for it, after the
failures, as lines whose check is `owed`: the tests of the units that are owed.

With `--unit UNIT` the gate runs, of the acceptance tests, those of that unit and those that
wait for it, and everything else as without it, and says on standard error how many other
units' tests it did not run (`units.py`). With `--slow`, or with `--empty` of another unit,
it is refused, as no verdict.

A test that skips itself for a fetched file fails, unless `--no-data` says that the tree has
nothing fetched and the file is not there (`units.py`).

At a terminal the gate says what it is doing: where standard error is a terminal, a line
there names each part of the work as it begins, and one more at the end gives the time it
took and the verdict in words (`progress.py`). Where it is no terminal, nothing of this is
written, and standard output is the same either way.

A run that gives a verdict writes the seconds of each part to `target/gate/times.json`, and
`--times` prints them on standard error too (`progress.py`). What a runner of a unit's tests
printed is kept beside them (`units.py`).

`docs/orchestration/README.md` section 6 says what the gate decides and which parts it
gains as the program is built. Today it has the checks of the documents, of the work
list, of the role files, of the acceptance tests and of the seams, which are the commands
that one unit builds and another calls, those that the scaffold brought, which are the
tools of each language, the licences of the dependencies, what is kept out of git, and the
network, and the check that no English for an everyday word reaches the web view.
`--checks` prints the commands of the tools of each language, and runs none.
"""

import sys

# The gate reads TOML with `tomllib`, which Python has had since 3.11. An older Python is told
# so, as no verdict, before anything else is imported, and this file is written so that any
# Python 3 can read it: it has no f-string, and no annotation that is evaluated before here.
NEEDED = (3, 11)
if sys.version_info < NEEDED:
    sys.stderr.write(
        "gate: no verdict is given: the gate needs Python %d.%d or later, which reads TOML with "
        "`tomllib`, and this is Python %d.%d.%d\n" % (NEEDED + tuple(sys.version_info[:3]))
    )
    sys.exit(2)

import argparse
import json
from dataclasses import asdict
from pathlib import Path

import documents
import english
import errors
import kept_out
import licences
import network
import progress
import roles
import seams
import selftest
import toolchain
import units
import worklist


def main(arguments: list[str] | None = None) -> int:
    """The command. An exception that the gate does not expect, in a check or in a trial,
    gives no verdict: one line on standard error says what was raised and where. At a
    terminal, the line of the end follows whatever the status."""
    told = progress.Progress(sys.stderr)
    try:
        status = gate(arguments, told)
    except Exception as error:
        line = errors.describe(error, Path(__file__).resolve().parent)
        print("gate: no verdict is given: an error inside the gate, " + line, file=sys.stderr)
        status = 2
    told.end(status)
    return status


def gate(arguments: list[str] | None, told: progress.Progress) -> int:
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
        help="for a unit that is not joined yet, the commit that holds its acceptance tests; "
        "the unit is held to its seams as well",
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
        "--no-data",
        action="store_true",
        help="the tree has nothing fetched: a test that skips for a file under data/ which is not there "
        "does not fail",
    )
    parser.add_argument(
        "--checks",
        action="store_true",
        help="print the commands of the tools of each language, one to a line, and run none",
    )
    parser.add_argument(
        "--times",
        action="store_true",
        help="print the seconds of each part on standard error, as target/gate/times.json holds them",
    )
    parser.add_argument(
        "--unit",
        action="append",
        default=[],
        metavar="UNIT",
        help="run, of the acceptance tests, only those of the unit and those that wait for it; "
        "the trials and every check are run as without it",
    )
    options = parser.parse_args(arguments)
    in_flight = {}  # type: dict[str, str]
    for pair in options.tests:
        unit, equals, commit = pair.partition("=")
        if not unit or not equals or not commit:
            parser.error("--tests takes UNIT=COMMIT, and was given %r" % pair)
        in_flight[unit] = commit
    if len(options.unit) > 1:
        parser.error("--unit takes one unit, and was given %d" % len(options.unit))
    alone = options.unit[0] if options.unit else None
    if alone is not None and options.slow:
        print(
            "gate: no verdict is given: --unit is not taken with --slow: the slow part is of the whole tree, "
            "and its results name the commit",
            file=sys.stderr,
        )
        return 2
    others = [unit for unit in options.empty if unit != alone]
    if alone is not None and others:
        print(
            "gate: no verdict is given: --unit %s is not taken with --empty %s: the tests of %s itself would "
            "not be run" % (alone, others[0], others[0]),
            file=sys.stderr,
        )
        return 2

    if options.checks:
        for command in toolchain.commands():
            print(command)
        return 0

    told.begin()
    root = Path(__file__).resolve().parents[2]
    if options.slow:
        # The slow part's results name the commit they were made on, which must be the tree.
        told.part("whether every change is committed, since the slow tests' results name the commit")
        try:
            changed = units.uncommitted(root)
        except units.NoVerdict as error:
            changed = str(error)
        if changed is not None:
            print("gate: no verdict is given: " + changed, file=sys.stderr)
            return 2
    told.part("whether the dependencies are installed")
    reason = toolchain.ready(root)
    if reason is not None:
        print("gate: no verdict is given: " + reason, file=sys.stderr)
        return 2

    told.part("its own trials: a fault put before each check, which the check must find")
    times = progress.Times()
    problems = times.take(progress.SELF_TEST, selftest.run)
    if problems:
        for problem in problems:
            print("gate: a check failed its own trial: " + problem, file=sys.stderr)
        return 2

    languages = ", ".join(dict.fromkeys(command.check for command in toolchain.commands()))
    try:
        told.part("the documents")
        failures = times.take("documents", documents.check, root)
        told.part("the work list")
        failures += times.take(worklist.CHECK, worklist.check, root)
        told.part("the role files")
        failures += times.take(roles.CHECK, roles.check, root)
        told.part("the tools of each language, run at once: " + languages)
        failures += toolchain.check(root)
        times.parts.update(toolchain.seconds)
        if options.no_data:
            failures = [line for line in failures if not isinstance(line, toolchain.Unfetched)]
        told.part("the seams: each command that a joined unit, or one in flight, builds")
        failures += times.take(seams.CHECK, seams.check, root, in_flight)
        told.part("the licences of the dependencies")
        failures += times.take(licences.CHECK, licences.check, root)
        told.part("what is kept out of git")
        failures += times.take(kept_out.CHECK, kept_out.check, root)
        told.part("the network")
        failures += times.take(network.CHECK, network.check, root)
        told.part("the English that may not reach the web view")
        failures += times.take(english.CHECK, english.check, root)
        report = units.check(
            root, in_flight, frozenset(options.empty), options.slow, told.part, options.no_data, alone
        )
    except (OSError, UnicodeError) as error:
        print("gate: a file could not be read, and no verdict is given: %s" % error, file=sys.stderr)
        return 2
    except units.NoVerdict as error:
        print("gate: no verdict is given: %s" % error, file=sys.stderr)
        return 2
    failures += report.failures
    told.found(len(failures))
    times.tests = report.seconds
    times.unit = alone
    times.write(root)
    if options.times:
        for line in times.lines():
            print(line, file=sys.stderr)
    if alone is not None:
        print(
            "gate: a run of the unit `%s` alone: other units with tests not run: %d; the whole is tried at the join"
            % (alone, len(report.unrun)),
            file=sys.stderr,
        )

    printed = failures + (report.owed if options.owed else [])
    if options.json:
        print(json.dumps([asdict(line) for line in printed], ensure_ascii=False, indent=2))
    else:
        for line in printed:
            print(line)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
