# The gate

One command that runs every check a script can make:

    python3 tools/gate

It prints one line for each thing that does not hold, as `path:line: check: message`, and
exits with status 1. When everything holds it prints nothing and exits with status 0.
With `--json` it prints the failures as a JSON list, which is empty when everything holds.
It needs only Python's standard library, and is run here on Python 3.15.

`docs/orchestration/README.md` section 6 says what the gate decides and which parts it
gains as the program is built. Today it has the checks of the documents, of the work
list, of the role files and of the acceptance tests. This file says how its code is laid
out.

| Option | Does |
|---|---|
| `--json` | Prints what it would print as a JSON list. |
| `--owed` | Prints what is owed as well, after the failures, as lines whose check is `owed`. What is owed never changes the status. |
| `--tests UNIT=COMMIT` | Names the commit that holds the acceptance tests of a unit in flight: one that is not joined yet, or a joined one whose folder has gained a test for a finding under repair. The unit's folder under `acceptance/` must be what that commit holds, and for that unit the record of joined units is not consulted. It may be given once for each such unit. A join is checked without it. |
| `--empty UNIT` | Tries the unit's tests before the unit has code, as the Tests phase asks: a test must fail, unless its statement is marked as passing on empty code, and then it must pass. A slow test is tried so only with `--slow`, and is otherwise reported as owed. |
| `--slow` | Runs the slow tests as well, and writes each one's result under `tools/gate/results/`. |

| File | Holds |
|---|---|
| `__main__.py` | The command. It runs the trials, then the checks, and prints the failures. |
| `documents.py` | The checks of the documents, which `docs/architecture/README.md` lists under "How the architecture files will be checked". |
| `worklist.py` | The checks of the work list, `docs/orchestration/work-list.md`: each thing an entry points at is there. |
| `roles.py` | The checks of the role files in `.claude/agents/`. Each opens with a block of fields between two lines of three dashes. The runner reads that block as YAML, and the gate holds it to one way of writing a field: its name, a colon, a space and a plain value, all on one line. Anything else that YAML allows fails, so that the gate reads what the runner reads. Each file states its name, its description, its model, its effort and its tools, and no other field. The model and the effort are those that the outline's table of roles gives its role. A model is written by its family, as `opus`, or in full with the version that the table gives, as `claude-opus-5-5`. Every tool is on a list, kept in this file, of those that start no agent. That is all the gate holds of a role's rights. It does not hold what the outline says a role may change, as that a reviewer writes no code, and it reads a tool's name and not what the tool can be made to do: a role with a shell can write a file or start a program. A role's own text forbids those, and whoever changes a role file reads its tools. |
| `units.py` | The checks of the acceptance tests, which are under `acceptance/`. `acceptance/README.md` is the home of how a unit's tests are written down, and of what the gate holds a unit's folder to. This file reads a folder by those rules, runs its tests, and returns what is owed apart from what fails. |
| `tool_tests.py` | Runs the tests of one `tool/` folder and prints what became of each. `units.py` starts it, in a process of its own for each folder. |
| `licences.toml` | The licences a dependency may carry. The lead writes it, and the scaffold brings the check that reads it. |
| `selftest.py` | A trial for each check: a small text with one fault put in, and the failure that must come back. A trial of the acceptance tests makes a small repository for itself. The trials are run several at a time. |

**A check is tried before it is trusted.** The gate runs every trial each time, before the
checks. If a check no longer finds the fault put before it, the gate gives no verdict and
exits with status 2. It gives none either where a file cannot be read, where a tool that
the tests need is not installed, or where the command is not understood. With status 2
the reason is on standard error and nothing is printed to standard output, with `--json`
or without.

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

**One table in `worklist.py` does the same.** `SAME_NAME` lists the names that two files
each give to a command of their own, as files 03 and 06 each have a `score`. Every other
name has one builder in the whole list. An entry that is no longer needed fails the gate
here too.

**What the checks of the work list hold it to.** `docs/orchestration/README.md` section 2
says what each line of an entry means. The checks take that meaning and compare the list
with the architecture's files:

- Every build step of every section 8 has one entry, or parts lettered from `a`, and an
  entry's title is its step's. Where a step's heading says at which stages it is built, as
  file 07's do, its entries stand at those stages. The mark is read in the bracket after
  the step's title, as "step 3", "steps 6 and 7", "Stage 4" or "steps 3 to 5", which names
  each stage from 3 to 5. The bracket may be closed on a later line, since the files are
  wrapped. The two units of stage 0 and one unit for each feasibility test that the README
  lists are there too.
- Every section under `reads` is a heading of its file.
- Every command under `builds` is written in section 3 of the unit's own file, and under
  `calls` in section 3 of the file named. A command has one builder in the whole list.
  Every command that a section 3 defines in a table has one, unless its row names another
  file, as file 09's row for "`layout place` (file 08)" does. Such a table is one whose
  first column is headed Command, Call or Function, and stands outside any block fenced by
  three backticks. No line of an entry names a thing twice. A row of such a table whose
  first cell the gate cannot read as a command's name is reported, since the gate would
  otherwise never ask who builds it. Of a name under `builds` the checks ask only that
  section 3 of the unit's file writes it as code. More than thirty commands are defined
  there in prose and in no table, so the gate cannot tell a command from another name of
  that section. Nor can it ask that the unit's file be the one whose table defines the
  command: three commands are defined in one file's table and built by a unit of another.
  So a command given to a unit of the wrong file passes wherever that file's section 3
  writes the name too. Whoever reads the list has to.
- A unit needs, or waits for, the unit that builds each command it calls.
- Every folder under `writes` is one of the README's layout, or the folder of the unit's
  own harness, which a unit has when it is checked by hand and only then. The scaffold
  alone writes `./`, the whole tree.
- A unit's needs stand before it in the list and do not lead back to it. A feasibility
  test is the one exception: it may need units of a stage, which stand after it. A unit
  that needs such a test then has every unit the test is built on before it. What a unit
  waits for stands after it, and is not among its needs.

**What is not yet tried.** Of the five ways of running a unit's tests, only `tool/` can be
run before the scaffold is there. The commands for `pipeline/`, `speech/`, `rust/` and
`web/` are written in `units.py` as the scaffold is planned, and unit `00.a` tries each
on a test that fails and puts right what it finds.
