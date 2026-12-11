"""The gate: one command that runs every check a script can make.

    python3 tools/gate

It prints one line for each thing that does not hold, as `path:line: check: message`, and
exits with status 1. When everything holds it prints nothing and exits with status 0.
Status 2 means that no verdict is given: one of the checks no longer finds the fault that
`selftest.py` puts before it, a file could not be read, or the command was not understood.
The reason is then on standard error, and nothing is printed to standard output.

`docs/orchestration/README.md` section 6 says what the gate decides and which parts it
gains as the program is built. Today it has the checks of the documents, of the work
list and of the role files.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

import documents
import roles
import selftest
import worklist


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python3 tools/gate",
        description="Runs every check a script can make, and prints what does not hold.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="print the failures as a JSON list, which is empty when everything holds",
    )
    options = parser.parse_args(arguments)

    problems = selftest.run()
    if problems:
        for problem in problems:
            print(f"gate: a check failed its own trial: {problem}", file=sys.stderr)
        return 2

    root = Path(__file__).resolve().parents[2]
    try:
        failures = documents.check(root) + worklist.check(root) + roles.check(root)
    except (OSError, UnicodeError) as error:
        print(f"gate: a file could not be read, and no verdict is given: {error}", file=sys.stderr)
        return 2

    if options.json:
        print(json.dumps([asdict(failure) for failure in failures], ensure_ascii=False, indent=2))
    else:
        for failure in failures:
            print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
