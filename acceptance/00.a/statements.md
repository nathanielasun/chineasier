# `00.a` The scaffold

1. **The folders of the layout are there**
   - test
2. **Nothing under `data/` is seen by git**
   - test
3. **What the tools leave behind is ignored**
   - test
4. **One Cargo workspace at the top**
   - test
5. **The Rust toolchain is pinned**
   - test
6. **The workspace builds with the network unused**
   - test
7. **Tauri is a release of version 2**
   - test
8. **The packages of the interface are required at exact versions**
   - test
9. **The learner crate requires what file 02 chose**
   - test
10. **The program is named `chineasier`**
   - test
11. **The window shows the static site that `app/` builds**
   - test
12. **The frame of the page carries no text**
   - test
13. **A content security policy is set**
   - test
14. **Svelte's components are compiled in runes mode**
   - test
15. **The types of the interface are generated from Rust**
   - test
16. **The built program, once started, is still running after five seconds**
   - test, slow
17. **`pipeline/` is a uv project that requires Python 3.15**
   - test
18. **`uv run --offline --no-sync pipeline --help`, run from `pipeline/`**
   - test
19. **`uv run --offline --no-sync --project speech python -u -c "import speech"`**
   - test
20. **`python3 tools/setup --offline` exits with status 0**
   - test
21. **`python3 tools/gate --checks` prints the commands**
   - test
22. **No command of that list can reach the network**
   - test
23. **Where the dependencies have not been installed, the gate gives no verdict**
   - test
24. **A Rust file that the formatter would change, a clippy warning, and a failing test of a crate**
   - test, slow
25. **A file under `app/` that prettier would change, an eslint error, a type error that svelte-check finds, and a failing vitest test**
   - test, slow
26. **In each Python package, a file that ruff would format, a lint error, a type error that mypy finds, and a failing pytest test**
   - test, slow
27. **A failing acceptance test in each of the folders `rust/`, `web/`, `pipeline/` and `speech/`**
   - test, slow
28. **An expression of licences is allowed**
   - test
29. **A dependency whose licence is not allowed fails the gate**
   - test
30. **The dependencies are read where they are locked and installed**
   - test
31. **A file under `data/` that git tracks fails the gate.**
   - test
32. **A content security policy that names a host fails the gate.**
   - test
33. **A crate that speaks to the network, among the workspace's dependencies, fails the gate**
   - test
34. **A Python module of either package that imports a module of the network fails the gate**
   - test
35. **The address of a host other than `localhost`, written in the program's own sources**
   - test
36. **A Rust test marked `should_panic` that passes is read as passed.**
   - test
37. **A runner that fails though every named test passed fails the gate.**
   - test
38. **An error inside the gate is no verdict.**
   - test
39. **The gate's git commands act on the folder they are given, whatever git's own variables say.**
   - test
40. **A file that no tool reads fails the gate.**
   - test, slow
41. **A source that is not UTF-8 fails the gate.**
   - test
42. **A slow test's result that was made on another tree is owed.**
   - test
43. **What the outline asks of the gate, and the gate does not yet do, is owed.**
   - test
44. **Each Python package requires its build backend as a range within one minor series of uv.**
   - test
45. **A file of the interface reaches `app/src/lib/` as `#lib/` and the file's name with its extension.**
   - test
46. **The settings of mypy, of pytest and of ruff have one home in each package.**
   - test
47. **At a terminal the gate says what it is doing.**
   - test
48. **A test that skips itself for a file under `data/` fails, unless the gate is told with `--no-data` that nothing was fetched and the file is not there: then it is owed.**
   - test
49. **Nothing that git is told to ignore is tracked.** A file that a rule of one of the
    repository's `.gitignore` files names, the one at the top or one in a folder, and that
    git tracks all the same, as one added with `git add --force` would be, fails the check
    `kept out`, wherever it lies. A rule kept outside those files, in the clone's
    `.git/info/exclude` or in an ignore file that the user's git configuration names
    (`core.excludesFile`, by default `~/.config/git/ignore`), does not count: it is no rule
    of the repository, and the gate's verdict is the same on every machine and in every
    clone. Nor does the case of the letters a to z count: a name that differs from a rule
    only in the case of those letters is named by it, whatever the clone's `core.ignorecase`
    says.
    `kept_out.check(root)` gives one failure to each such file: its path is the file's, from
    the top of the tree, its line is 0, and its message says that git is told to ignore the
    file. A file under `data/` keeps the one line that the check of `data/` gives it, and
    gets no second one.
    A session with a harness writes its log, and the trace of a hand in it, under `data/`.
    So that neither is tracked beside a harness either, `harness/.gitignore` tells git to
    ignore, anywhere under `harness/`, the files whose names end in `.log`, `.jsonl` or
    `.ndjson`, and one that git tracks all the same fails like any other. The rules reach no
    other folder, and name neither a harness's result (`sNNN.json`), nor its list of
    statements, nor its code.
   - test
50. **What a failing test printed is kept.** When a unit's tests fail in a runner, all that
    the runner printed, on standard output and on standard error, is written to
    `target/gate/<unit>-<runner>.log`, as `target/gate/00.b-rust.log`, in place of what an
    earlier run left there. Each failure that this run of the folder gives names the file
    in its message, by that path: the line of a failing test, the line of a folder that
    could not be run, and the line of a slow test that failed in this run. The file holds
    the message of each failing test as well, also where the runner as it is called today
    does not print it, as under `tool/` and under `web/`. What the gate writes under
    `target/gate/` is no change in git's eyes, also in a tree whose `.gitignore` does not
    name `target/`.
   - test
51. **The gate says how long each part took.** A run that gives a verdict, status 0 or 1,
    writes `target/gate/times.json`, in place of an earlier one: an object with
    `"self-test"`, the seconds of the gate's own trials; `"checks"`, the seconds of each
    check that ran, by its name, as `documents` or `licences`, and as `rust`, `web`,
    `pipeline` and `speech`, the four languages each for its own commands, though they are
    run at once; and `"tests"`, for each unit that had a folder
    of tests run, an object with the seconds of each runner that ran, as
    `{"00.b": {"rust": 41.2}}`. Seconds are numbers. With the flag `--times` the same is
    printed on standard error, at a terminal or not, one line to each:
    `gate: time: <name>: <seconds>`, where the name is `self-test`, a check's, or a unit
    and a runner with a space between, as `00.b rust`, and the seconds have a decimal
    point. Standard output is the same with the flag and without it, and without the flag
    nothing more is said on standard error. Here too git sees no change.
   - test
52. **The files of a `tool/` folder are run at once.** Where the gate runs a unit's `tool/`
    folder that holds two files of tests or more, each file runs in a process of its own,
    and several of them run at once. Each test of the folder is run once: a file's process
    runs the tests of that file, and none of another file's, also where a file of the same
    name lies in a package below it, and the tests written in a package's `__init__.py` are
    run once in a run of the folder. Why: the owner's decision P10. A quick gate took about
    200 s, and about 143 of them were the tests of `00.a` under `tool/`, run one after
    another in one process.
    No more run at once than the bound says. The bound is the environment variable
    `GATE_TOOL_JOBS`, a whole number of at least 1 written in digits and nothing beside
    them, so that `+2`, ` 2` and `1_0` are none. The gate hands it on to the runner of the
    folder, and the tests see it as the gate was given it, set or not, as does a gate that
    one of them starts. It is a variable and no option because the gate's
    options say what is checked and this says only how: what the gate concludes from what
    became of the tests is the same at every bound. Where it is unset or empty, the bound
    is half the processors that `os.cpu_count()` counts, rounded down, and at least 1 and
    at most 4. Why four at most:
    on the machine of eight processors, with the owner at work on it, the folder's quick
    tests as they stood at `b2298bb`, nine files of them, took 218 s in one process, 114 s
    at a bound of 2, 81 to 89 s at 4 in five runs and 82 s with all nine at once. Why half
    the processors: the processes slow each other, and the machine is used for other work
    meanwhile. `GATE_TOOL_JOBS=1` runs the files one after another, each still in a process
    of its own, for a machine short of memory and for looking into a failure that comes only
    in company. Any other value fails each `tool/` folder that the gate runs, whatever it
    holds, on a line that gives the variable's name and, in backticks, its value, and no
    test of the folder is run. The bound is one rule for the quick part and the slow part:
    no test under `tool/` holds a port, a lock of its own or a fixed path in the temporary
    directory, and each slow test of statements 24 to 27 and 40 works in a copy of the
    tree. The slow part costs more at once than one after another: the file of statements
    24 to 27 and that of statement 40 each set up a copy of their own, where one process
    set up one for both. Some tests of both parts build and set up in the working copy
    itself, as those of statements 11 and 45 both build the site into `app/build`, so two
    of them can be at work there together, and one can then fail that passes alone. That
    is a fault of those tests, and the gate takes the failure as it takes any other.
    What the gate concludes from a folder stays what it was. Two tests of one name are one
    test and take the worse outcome, across two files as within one. A file that cannot be
    loaded, and a class whose set-up fails, are told as before, and the statements that are
    left out are left out in every file. The runner's time is one figure for the folder. A
    folder with one file of tests behaves as it did, save for what is said above of the
    variable's value and, where its process ends without saying what became of its tests,
    that the line, which still says that the tests under `tool/` could not be run, holds
    the file's name and the words that are said below.
    The file that keeps what the runner printed (statement 50) holds what every process
    printed, on standard output and on standard error, whole. The parts stand in the order
    of the files' paths from the folder, each under a line of its own that names its file,
    as `--- file: test_tree.py ---`, and no line of one process stands in another's part. A
    folder with one file has no such line. Much output, and bytes that are no text, stop no
    run, and what stands before and after them is kept. In the kept file the mark of a byte
    that could not be read (U+FFFD) stands for each byte that is no text, save that the
    first bytes of a character that was cut short have one mark between them; and a carriage
    return, alone or before the end of a line, stands as the end of a line. These are the
    two things in which the file is not what was printed.
    A file's process that ends without saying what became of its tests, by a signal or by
    an end that runs nothing more, fails the folder. The gate's line holds the file's name
    in backticks and the words `ended without saying what became of its tests`, and each
    such file is named, whatever else fails in the folder: neither a failing test of
    another file nor a file that cannot be loaded takes the place of that line, and they
    are told as well. What the other files' processes say of their tests is still read,
    of those that are running when it ends and those that have not yet started too. The
    dead process has its part in the kept file as any other has, and a line that it left
    unfinished is ended before the next part's line.
    Where the gate, or the runner of a folder's tests, is ended by the signal that asks a
    process to stop, each file's process that is still at work is asked to stop, and none is
    left at work. Why: an agent stops its own runs by process id, and a gate stopped so would
    otherwise leave up to four processes at work, some of them in copies of the tree of
    three gigabytes.
    The gate runs nothing again, neither a test, a file nor the folder: a test that fails
    only in company fails, and so does one that would pass at a second try.
   - test
53. **With `--unit UNIT` the gate runs that unit's tests and those that wait for it.** The
    option is for the phases of one unit: its tests, build, review, proof and repair. Why:
    the owner's decision P10. A unit's agents waited at each run for the tests of every
    joined unit.
    Everything that is not a run of tests is as without the option: the gate's trial of
    itself, every check, and for every folder under `acceptance/` the rules that need no
    run, which are the list of statements, its coverage by tests, the keeping of the tests,
    the results made by hand and the stored results of slow tests. The tools of each
    language, which run the packages' own tests, are checks, and run whole.
    Of the acceptance tests it runs those of `UNIT`, and those of another unit's statements
    that wait for `UNIT`, wherever every other unit that such a statement waits for is
    joined. For choosing these, `UNIT` counts as joined, whether or not
    `acceptance/joined.tsv` has it, and for nothing else: a `UNIT` that is not joined and
    whose tests' commit was not given fails as without the option, and a test that waits for
    a `UNIT` which is not joined is run and is still given its owed line, that it waits for a
    unit which is not joined. Why: at the join such a
    test is run for the first time, and where it fails the join is undone, so it is run
    where the unit's builder can see it. With `--empty UNIT` the tests that wait for `UNIT`
    are not run: before the unit has code they could only fail. Where `UNIT` is not joined
    they are owed as without the option; where it is joined, their unit is counted and told
    as statement 54 has it.
    The option may be given with `--tests`. A `UNIT` that has no folder under `acceptance/`
    is told as `--tests` tells it. A run without the option runs what it ran before: every
    unit's tests but those that it owes, and no line of it says that tests were not run.
   - test
54. **What a run of one unit did not run is said.** Why: the verdict of such a run is of one
    unit, and nobody may take it for the whole's. It is said in three places and nowhere
    else. A unit's tests that are not run pass or fail no statement, no file of what a
    runner printed, no result and no time is written for them, and standard output stays
    empty where all that was run holds.
    First, a run with `--unit` that gives a verdict, status 0 or 1, writes one line on
    standard error, at a terminal or not:
    ``gate: a run of the unit `06.6` alone: other units with tests not run: 3; the whole is tried at the join``.
    The number counts the other units of which a test was not run that a run without the
    option would have run on this tree. So a unit whose tests would all be owed there, or
    are all run here, is not counted, and the number may be 0. A run that gives no verdict
    writes no such line.
    Second, under `--owed` each unit so counted has one owed line, in the JSON form too: the
    check `owed`, the path `acceptance/<unit>/statements.md`, the line 0, and the message
    ``the tests of `00.b` were not run: this run is of `06.6` alone``.
    Third, `target/gate/times.json` holds one field more, `"unit"`, the name of the unit
    that the run was of, as `{"unit": "06.6", ...}`. Without the option there is no such
    field.
   - test
55. **`--unit` is refused with `--slow`.** The gate gives no verdict: status 2, nothing on
    standard output, and one line on standard error,
    `gate: no verdict is given: --unit is not taken with --slow: the slow part is of the whole tree, and its results name the commit`.
    It is said before anything of the tree is looked at, and nothing is tried, run or
    written. Why: the slow part is of the whole tree, and its results name the commit.
    `--unit A` with `--empty B`, where A and B are two units, is refused in the same way,
    also where `--empty A` is given beside it, with the line
    `gate: no verdict is given: --unit 06.6 is not taken with --empty 00.b: the tests of 00.b itself would not be run`,
    in which the two names are those given. Why: B's own tests would not be run, so a trial
    of them against empty code would try nothing and pass. The
    option takes one unit: given twice it is a command that the gate does not understand,
    refused as any such command is, with status 2 and the usage, and nothing is run.
   - test
