# The gate

One command that runs every check a script can make:

    python3 tools/gate

It prints one line for each thing that does not hold, as `path:line: check: message`, and
exits with status 1. When everything holds it prints nothing and exits with status 0.
With `--json` it prints the failures as a JSON list, which is empty when everything holds.
It needs only Python's standard library, and is run here on Python 3.15.

`docs/orchestration/README.md` section 6 says what the gate decides and which parts it
gains as the program is built. Today it has the checks of the documents. This file says
how its code is laid out.

| File | Holds |
|---|---|
| `__main__.py` | The command. It runs the trials, then the checks, and prints the failures. |
| `documents.py` | The checks of the documents, which `docs/architecture/README.md` lists under "How the architecture files will be checked". |
| `selftest.py` | A trial for each check: a small text with one fault put in, and the failure that must come back. |

**A check is tried before it is trusted.** The gate runs every trial each time, before
the checks. If a check no longer finds the fault put before it, the gate gives no verdict
and exits with status 2.

**To add a check**, write a function that takes texts and returns a list of `Failure`,
call it from `check` in the file it belongs to, and give `selftest.py` one case with a
fault that it must find and one without.

**The records are not checked.** The files that rule 6 of `AGENTS.md` leaves as they are
say what was true of an earlier text.

**Two tables in `documents.py` hold what the checks cannot read from the documents.**
`FAMILIES` gives the file that owns each family of commands, by the prefix of their
names. `ELSEWHERE` lists the names that begin as a family's do and belong to another
file. An entry of `ELSEWHERE` that is no longer needed fails the gate, so the table
cannot outlive its reasons.
