# The acceptance tests

Each unit of the build has a folder here, under the name the work list gives it:
`acceptance/02.14/`, `acceptance/06.11a/`, `acceptance/00.a/`, `acceptance/F.2/`. The
folder holds the unit's numbered list of statements and one test or more for each.
`docs/orchestration/README.md`, called the outline here, says why the tests are kept
apart from the code and who writes them (its section 4). This file is the home of how
they are written down, so that the gate can read them. A feasibility test that is
finished has no folder here (the outline's section 4).

Only a test writer writes in a unit's folder, and only the lead writes `joined.tsv`. No
builder writes anywhere under `acceptance/`.

## The list of statements

`statements.md` opens with one heading, the unit's name in backticks and the title of its
entry in the work list. After it comes one item for each statement, numbered from 1 with
no number left out, in the order of the text:

    # `02.14` Replay

    1. **A record of attempts replayed twice** gives the same state both times.
       - test
    2. **Nothing is written to the profile** while a replay runs.
       - test, passes on empty code: empty code writes nothing either
    3. **Every scorer is run again** on the captures it scored.
       - test, waits for `03.9`, `06.5`
    4. **The replay of the full record** ends within the limit.
       - test, slow
    5. **The pressure during a light stroke** is above the floor.
       - by hand: the owner has to hold the trackpad. Result: `harness/F.1/s005.json`

A statement's first line is its number, a full stop, and its **opening words in bold**.
Where the unit has a build step, the opening words are the step's own, letter for letter,
so that a script can find them in the step. The rest of the statement may follow, on that
line and on lines after it.

Under each statement stands exactly one line that says how it is tried. It is indented by
three spaces and begins with a hyphen. Where it is too long for one line it goes on, on
the lines straight after it, each indented by five spaces. It has one of two forms.

- `test`, which may be followed by any of these marks, each after a comma, in this order:
  - `passes on empty code: ` and the reason. The statement holds of code that does
    nothing, as a statement that something never happens can. The reason is worded
    without `, slow` and without `, waits for`, which would read as the marks below.
  - `waits for ` and the units, each in backticks, that the test cannot be run without
    (the outline's section 4, "A unit that waits").
  - `slow`. The test takes minutes or hours and belongs to the slow part of the gate.
    A test carries the mark when it installs the tree's dependencies in a copy of the
    tree, builds the program, or runs the tools of every language there. The quick part
    is run in every phase of every unit, so a test without the mark ends within seconds.
- `by hand: `, the reason that no test can try it, a full stop, and then `Result: ` with
  the path of the file that its result is written to, in backticks. The file is in the
  unit's folder under `harness/`.

## The tests

A test is named by the number of its statement, written with three digits: statement 7 is
`s007`. A statement may have several tests. Every test has the number of one statement of
the list.

Tests stand in a folder for each way of running them, and a unit has only the folders it
needs.

| Folder | Holds | Run by | A test is named |
|---|---|---|---|
| `tool/` | Tests that try the tree or a command from outside, with Python's standard library alone, in files named `test_*.py` | `python3 -m unittest`, with the Python that runs the gate | a method `test_s007_…` |
| `pipeline/` | Tests of the `pipeline/` package, in files named `test_*.py` | `pytest`, in that package's environment | a function `test_s007_…` |
| `speech/` | Tests of the `speech/` package, in files named `test_*.py` | `pytest`, in that package's environment | a function `test_s007_…` |
| `rust/` | A Cargo package of its own, named `acceptance-` and the unit's name with each full stop written as a hyphen, and listed among the workspace's members | `cargo test` on that package | a function `s007_…` |
| `web/` | Tests of what is under `app/`, in files named `*.test.ts` | `vitest`, as `app/` has it set up | a test whose title begins `s007 ` |

A test fails on code that does not do what its statement says. A test that needs a
network is a fault of the tests: the gate is meant to be run with the network unused. A
test that skips itself counts as one that failed, and the next paragraph has the one case
where the gate can be told otherwise. So does a test under `tool/` that is a
generator, or a coroutine outside a class made to run one
(`unittest.IsolatedAsyncioTestCase`): its body would never run. In one file of tests a
name is used once, since the second test of a name would stand in place of the first.

A file of tests has to load before any test of it is run. So a test that waits for a
later unit calls what that unit builds inside the test itself, or through the signature
that the lead has put in place (the outline's section 4), and never at the top of its
file.

## What the gate holds a folder to

- **The list is well formed**, as above.
- **Coverage.** Every statement tried by a test has at least one test of its number, and
  no test has a number that the list lacks.
- **The opening words.** Where the unit has a build step, each statement's opening words
  stand in that step of the unit's file, and in the list's order.
- **The tests pass**, apart from those that are owed.
- **The tests are kept.** For a joined unit the folder is, bit for bit, what `joined.tsv`
  records. For a unit in flight the gate is given the test writer's commit, as
  `--tests 02.14=<commit>`, and the folder must be what that commit holds. A folder that
  is neither joined nor named in this way fails. A joined unit is in flight again while
  a finding about it is repaired: its folder has gained a test, and the gate is given
  that test's commit, which is then held to in place of the record. The join is checked
  with no commit given.
- **Nothing else is in the folder.** It holds the list and the folders of tests, and no
  link, since what a link points at could change unseen. The folder is no link either.

**A test that needs a fetched file.** Nothing under `data/` is in git: what is there was
brought by `pipeline fetch`. A test under `pipeline/` or `speech/` that needs such a file
looks for it first and, where it is not there, skips itself with the reason `needs data: `
and the file's path from the top of the tree, as in `needs data:
data/speech/models/swift_f0.onnx`. The gate fails that test like any other that skipped,
and its line names the path. The option `--no-data` tells the gate that the tree has
nothing fetched: the gate then looks for the path itself, reports the test's statement as
owed where the path is not there, and still fails the test where it is. The option is for
a tree that cannot have the files, such as the fresh copies that the slow tests of `00.a`
make. A unit's gate and a join are never run with it (the outline's section 4), so a test
that needs a file is always run before its unit is joined. A skip for any other cause
fails with the option as without it.

**The gate of one unit.** In a unit's phases before its join the gate is run with
`--unit 02.14`, which runs, of the tests, those of `02.14` and those of other units that
wait for it (statement 53 of `00.a`). At a join the gate is run without the option, so no
unit's tests are left out there. The outline's section 6 says how a repair is gated.

**Owed.** Five things are reported as owed and fail nothing: a test that waits for a unit
which is not joined yet, a slow test whose result is not there, a check by hand whose
result is not there, only under `--no-data`, a test that skipped for a fetched file which
is not there, and, only under `--unit`, each other unit's tests that the run did not run
(statement 54 of `00.a`). Once the unit is joined the test is run like any other, and once a
result is there the gate reads its verdict. One kind of test is run before its unit is
joined: under `--unit UNIT` a test that waits for `UNIT` is run though `UNIT` is not
joined, keeps its owed line, and fails the run where it fails (statement 53 of `00.a`). A
slow test's result counts only for the tree it was made on. The test is owed again where
anything outside `tools/gate/results/` differs between the commit that the result names and
the tree as it stands, or where the repository does not know that commit. So the slow part
is run on the head that a stage's pull request offers, and its results are committed last.

**Before the unit has code**, the gate is asked with `--empty 02.14` whether the tests
are fit to build against: each must fail, unless its statement is marked as passing on
empty code, and then it must pass. A slow test is tried in this way only when the slow
part is asked for as well. Otherwise it is reported as owed.

## The record of joined units

`joined.tsv` has a line for each joined unit, in the order they were joined: the unit's
name, a tab, and the git tree of its folder here as it was joined
(`git rev-parse unit/02.14:acceptance/02.14` at the join, read from the unit's branch
since the line is written before the join is committed, and
`git rev-parse HEAD:acceptance/02.14` on the stage's branch once a later proof is
committed there). The lead adds the line as it joins the unit, and
writes it again when a proof adds a test to a joined unit's folder. A unit is joined, for
the gate, exactly when it has a line. A feasibility test that is finished has none, and
counts as joined for the units that need it (the outline's section 4).

## A result

A check by hand and a slow test each leave a result: a JSON file with these fields.

| Field | Holds |
|---|---|
| `unit` | The unit's name |
| `statement` | The statement's number |
| `verdict` | `holds` or `fails` |
| `commit` | The commit the check was made on, in full |
| `numbers` | What was measured, as an object of names and numbers. It may be empty. |
| `note` | Optional: a sentence on anything the numbers do not say |

A check by hand writes its result where its statement says. The slow part of the gate
writes the result of statement 4 of unit `02.14` to `tools/gate/results/02.14/s004.json`.
