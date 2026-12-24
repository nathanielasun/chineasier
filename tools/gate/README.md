# The gate

One command that runs every check a script can make:

    python3 tools/gate

It prints one line for each thing that does not hold, as `path:line: check: message`, and
exits with status 1. When everything holds it prints nothing on standard output and exits
with status 0.
With `--json` it prints the failures as a JSON list, which is empty when everything holds.
It needs only Python's standard library, and is run here on Python 3.15. It needs Python
3.11 or later, which reads TOML with `tomllib`: an older Python gets no verdict, status 2,
and a line on standard error that names the version needed, before anything else is
imported, so `__main__.py` is written in a form that any Python 3 can read.

`docs/orchestration/README.md` section 6 says what the gate decides and which parts it
gains as the program is built. Today it has the checks of the documents, of the work
list, of the role files, of the acceptance tests and of the seams, which are the commands
that one unit builds and another calls; the tools of each language; and the standing rules
of `AGENTS.md` that a script can check: the licences of the dependencies, what is kept out
of git, the network, and that no English for an everyday word reaches the web view. This
file says how its code is laid out.

The tools of each language need the dependencies installed, which `python3 tools/setup`
does from the lock files. The gate itself installs nothing and uses no network.

**Git acts on the folder it is given.** Git sets variables of place for a hook, such as
`GIT_DIR` and `GIT_INDEX_FILE`, and in a linked working copy they point at the real
repository: a git command given them acts there, whatever folder it is run in, and a
trial's `git commit` would write onto the branch that is checked out. Every git command
that the gate and its trials start, and every tool, is given an environment without them
(`GIT_PLACE` in `toolchain.py`).

**At a terminal the gate says what it is doing.** A whole run takes minutes, most of them
in the tools of each language and in the acceptance tests, and a gate that wrote nothing
until the end could be taken for stuck. So where its standard error is a terminal, the
gate writes a line there, beginning `gate: `, as each part of its work begins, naming the
part: whether every change is committed (with `--slow` alone), whether the dependencies
are installed, its own trials, the documents, the work list, the role files, the tools of
each language (run at once, so that one line names them all), the seams, the licences,
what is kept out of git, the network, the English that may not reach the web view, and
then each folder of a unit's tests as it is run, by the unit's name and the folder's, as
`the acceptance tests of 00.b under rust/`, with `, the slow ones among them` added where
slow tests are among those run. When it ends it writes one more line, with its verdict in
words and the time it took: `passed in 1 minute 32 seconds: everything holds`, `failed in
4.2 seconds: 3 things do not hold`, or `no verdict is given, after 4.2 seconds, for the
reason above`. Under a minute the time is in seconds to a tenth, and otherwise in minutes
and seconds. A command that does no work, `--checks` or one that is not understood,
writes none of this. Nothing of it goes to standard output, and where standard error is
no terminal, as for a script, an agent or the gate runner, nothing of it is written at
all: what they read, with `--json` or without, is byte for byte what it was
(`progress.py`).

| Option | Does |
|---|---|
| `--json` | Prints what it would print as a JSON list. |
| `--owed` | Prints what is owed as well, after the failures, as lines whose check is `owed`: the tests of the units that are owed, among them, with `--no-data`, those that need a fetched file which is not there. What is owed never changes the status. |
| `--no-data` | Says that the tree has nothing fetched, as a fresh copy has not. A test that skips itself with the reason `needs data: ` and a path under `data/` fails without this option, so that a missing file never passes in silence. With it, such a test is owed where nothing is at the path, which the gate looks for itself, and one of a package's own tests is passed over. Where something is at the path, and for every other skip, the option changes nothing. |
| `--tests UNIT=COMMIT` | Names the commit that holds the acceptance tests of a unit in flight: one that is not joined yet, or a joined one whose folder has gained a test for a finding under repair. The unit's folder under `acceptance/` must be what that commit holds, and for that unit the record of joined units is not consulted. The commands that the unit builds are held to the text as a joined unit's are (`seams.py`). It may be given once for each such unit. A join is checked without it. |
| `--empty UNIT` | Tries the unit's tests before the unit has code, as the Tests phase asks: a test must fail, unless its statement is marked as passing on empty code, and then it must pass. A slow test is tried so only with `--slow`, and is otherwise reported as owed. A test of pytest that skipped has not run, and never counts as one that failed: it fails the trial, unless `--no-data` is given and it skipped for a file under `data/` that is not there, when it is owed. |
| `--slow` | Runs the slow tests as well, and writes each one's result under `tools/gate/results/`, naming the commit it was made on. It gives no verdict, and runs nothing, where the tree holds a change outside `tools/gate/results/` that is not committed, since the results would name a commit that the tree is not. Without it, a slow test's stored result is read only where nothing outside `tools/gate/results/` differs between the commit it names and the tree as it stands; otherwise, or where the repository does not know that commit, the test is owed and fails nothing. The lead runs the slow part on the head that a stage's pull request offers, and commits the results last. |
| `--checks` | Prints the commands of the tools of each language, in the order they are run, and runs none: one to a line, as the check's name, a colon, a space and the command. A command run in a folder of the tree is printed as `cd` to that folder and `&&` before it, so that each line can be run from the top of the tree. |
| `--times` | Prints on standard error, at a terminal or not, the seconds of each part of a run that gives a verdict, as `target/gate/times.json` holds them: one line to each, as `gate: time: 00.b rust: 41.2`. Standard output is the same with it and without it. |
| `--unit UNIT` | For the phases of one unit. Of the acceptance tests it runs only those of the unit, and those of another unit's statements that wait for it where every other unit they wait for is joined: for that choice alone the unit counts as joined. With `--empty UNIT` none of those that wait for it is run. The trials, every check, the tools of each language among them, and every rule of a unit's folder that needs no run are as without it. A run that gives a verdict says on standard error how many other units have a test that the whole gate would run and this run did not, `--owed` gives each such unit an owed line, and `target/gate/times.json` names the unit. It is given once, and with `--slow`, or with `--empty` of another unit, it is refused, as no verdict. A join is checked without it. |

| File | Holds |
|---|---|
| `__main__.py` | The command. It asks `toolchain.py` whether the dependencies are installed, runs the trials, then the checks, and prints the failures. It tells `progress.py` each part of the work as it begins, and the status it ends with. |
| `progress.py` | What the gate says at a terminal: `Progress` writes a line on standard error for each part of the work that it is told of, and one at the end with the verdict in words and the time since it was made, all where standard error is a terminal, and nothing where it is not. Its line of the end is written only once `begin` says that the command was understood and its work begins. `keep` writes a file under `target/gate/`, with a file of that folder's own that tells git to ignore all of it, so that a run is no change in git's eyes. `Times` holds the seconds of each part of a run, which a run that gives a verdict writes to `target/gate/times.json`. |
| `errors.py` | The one line that the gate prints, with status 2, for an exception it does not expect: what was raised, and where, as the innermost place and, where that is outside the gate's files, the innermost place among them. |
| `documents.py` | The checks of the documents, which `docs/architecture/README.md` lists under "How the architecture files will be checked". |
| `worklist.py` | The checks of the work list, `docs/orchestration/work-list.md`: each thing an entry points at is there. |
| `roles.py` | The checks of the role files in `.claude/agents/`. Each opens with a block of fields between two lines of three dashes. The runner reads that block as YAML, and the gate holds it to one way of writing a field: its name, a colon, a space and a plain value, all on one line. Anything else that YAML allows fails, so that the gate reads what the runner reads. Each file states its name, its description, its model, its effort and its tools, and no other field. The model and the effort are those that the outline's table of roles gives its role. A model is written by its family, as `opus`, or in full with the version that the table gives, as `claude-opus-5-5`. Every tool is on a list, kept in this file, of those that start no agent. That is all the gate holds of a role's rights. It does not hold what the outline says a role may change, as that a reviewer writes no code, and it reads a tool's name and not what the tool can be made to do: a role with a shell can write a file or start a program. A role's own text forbids those, and whoever changes a role file reads its tools. |
| `units.py` | The checks of the acceptance tests, which are under `acceptance/`. `acceptance/README.md` is the home of how a unit's tests are written down, and of what the gate holds a unit's folder to. This file reads a folder by those rules, runs its tests, and returns what is owed apart from what fails. A skip fails; the head of `units.py` says when a test that skips for a fetched file is owed instead, and which paths are taken. It names each folder of tests as it is run to the teller it is given, which in the gate is `progress.py`'s. |
| `tool_tests.py` | Runs the tests of one `tool/` folder and prints what became of each, after the traceback of each that failed. `units.py` starts it, in a process of its own for each folder. It runs each file of tests in a process of its own, as many at once as the environment variable `GATE_TOOL_JOBS` says, a whole number of at least 1, or where it is unset or empty half the processors, at least 1 and at most 4; any other value fails each `tool/` folder and runs none of its tests. `GATE_TOOL_JOBS=1` runs the files one after another, for a machine short of memory or a failure that comes only in company. What the gate concludes from what became of the tests is the same at every bound. |
| `seams.py` | The check `seams`: every command that a unit builds, by the work list, exists in the code under the name, and with the arguments, that section 3 of its file gives it. It looks at the units that `acceptance/joined.tsv` has a line for, and at those in flight that `--tests` names, so that a builder's own run finds a command that is missing or misnamed. It holds of empty bodies too. Where a command is looked for depends on its kind, and three are taught. A sub-command of the pipeline, which the tables of a section 3.1 headed "Pipeline" give to a unit that writes in `pipeline/`, alone or among other folders, is looked for in the parser that `parser()` of `pipeline/src/pipeline/cli.py` returns, made at most once in a run, in that package's environment and offline: its path is there, its arguments by place open with those of the text, each option of the text is there, and nothing is required that the text does not give, by it or by a parser above it on the path. A parser that cannot be made is one failure on `cli.py`. The two kinds of the speech package are those of a unit that writes in `speech/` alone. A function, which section 3 writes with its arguments, as `track(audio, range)`, is defined once at the top level of the modules under `speech/src/speech/`, and its parameters open with those of the text, any other having a default. An operation of the service, which section 3 writes as one word with no brackets, as `ping`, is a key, written as a plain string, of the dictionary `OPERATIONS` that `speech/src/speech/service.py` writes out in place at its top level. That is a convention of this check: the service keeps its operations in that one table so that a script can read them. The fields of a request are not held, since the text gives them in prose and the unit's tests try them. A command of any other kind fails until this file is taught where to find it: a hook of the pipeline, and whatever a unit that writes in `crates/`, `src-tauri/` or `app/` builds, but for the sub-commands of the pipeline that a section 3.1 gives it, as it gives `build` to `01.9`. Each failure is on the line of the unit's `builds` in the work list. |
| `toolchain.py` | The check of the tools of each language, under the check names `rust`, `web`, `pipeline` and `speech`, and `python` for a file of settings of Python's tools outside both packages: for each language, its formatter, its linter, its type checker and its tests, run as `--checks` prints them. Every cargo command but the formatter is run `--locked --offline` and every uv command `--offline --no-sync`, and each tool is given an environment that tells it once more to use no network and to fetch no version of itself. The four languages are run at once. What each tool prints is read into failures at the file and line it gives; a command that fails and names nothing readable fails on its language's manifest, with the last line it printed. The packages of the acceptance tests are left out of the formatter, clippy and the tests: `units.py` runs them. A test of a package's own that skipped fails its package's check, by the report that pytest leaves; `--no-data` passes over one that skipped for a file under `data/` which is not there, as `units.py` has it of a unit's tests. Two more checks of `rust` follow clippy: every package of the workspace is the program's, and named to the formatter, or an acceptance package; and every Rust file of the program's packages is compiled by a target of the workspace, as the compiler's dependency files beside what clippy built say. A file that no target compiles is read by neither clippy nor the tests, so it fails. Where no dependency file is found beside anything that clippy built for the workspace, the gate cannot tell which files are compiled, and that fails too. Of the other languages, a file that git tracks and that no tool reads fails as well, once the commands have run, on its language's check: a `.py` file of a package that mypy does not read, by `files` of `[tool.mypy]` in the package's `pyproject.toml`, where `exclude` of `[tool.mypy]` fails on that file whatever it holds, since it takes files away from mypy by patterns that the gate does not follow; a file named as pytest names a test (`test_*.py`, `*_test.py`, or as `python_files` says) that pytest does not collect, by `testpaths` of `[tool.pytest.ini_options]`, and under those folders by the report that pytest leaves in the package at `.pytest_cache/gate.xml`, which git ignores, so that a file of which the report names no test fails, as one in a folder that pytest does not enter (`norecursedirs`, `build` among them by default) or one that holds no test does (pytest is run with `--continue-on-collection-errors`, so that a file that cannot be collected does not keep the others' tests from being run and named); a `.ts`, `.js` or `.svelte` file of `app/` that svelte-check does not read, by `include` and `exclude` of `app/tsconfig.json`, where a wildcard names files and no folder, so that `*` is the files directly in `app/`; and a file named as vitest names a test (`*.test.ts`) that vitest did not run, by the report it left. The folders are read from each tool's own settings, so that the check and the tools do not part; a setting that the gate cannot read fails on its file. So the settings of mypy, of pytest and of ruff have one home in each package, its `pyproject.toml`, and a file that one of these tools can read in its place fails by its name, whatever it holds and wherever it is in the repository, among the files that git tracks or would track: `mypy.ini`, `.mypy.ini`, `setup.cfg`, `tox.ini`, `pytest.ini`, `.pytest.ini`, `pytest.toml`, `.pytest.toml`, `ruff.toml`, `.ruff.toml`, and a `pyproject.toml` other than `pipeline/pyproject.toml` and `speech/pyproject.toml`. Each tool takes one such file and merges nothing, and ruff takes the closest for each file, so that a `ruff.toml` in a folder under a package governs the files of that folder alone. A name is held the same in capitals and small letters, as macOS's disk holds it by default. The failure is put on the file itself: under `pipeline` or `speech` where the file is in that package's folder, and otherwise under the check `python`, since such a file would govern a tool of Python but not plainly one package's. `ready` says whether the dependencies are installed, and the gate gives no verdict until they are. |
| `licences.py` | The check `licences`. It reads every dependency where it is locked and installed, with the network unused: Cargo's from `cargo metadata` for every platform, the interface's from pnpm's own listing, and each Python package's from the metadata of its environment, by its `License-Expression`, else a `License` field that is an expression, else its one licence classifier. Each licence is read as an SPDX expression and held to `licences.toml`: `OR` passes when one side does, `AND` when both do and binds more tightly, a licence `WITH` an exception only when the list has the two whole, and brackets group. A `/` is read as `OR`, as Cargo's older manifests meant it. A package that states no licence the check can read fails, and so does one whose licence is not allowed, unless an exception of `licences.toml` names it with its place and a reason, and records the licence that the package states: an exception does not hold for a package that has changed its licence since a person read it. For a package that states none, the exception records the licence a person read elsewhere. An exception that no dependency needs fails, as one for a package whose licence is allowed does. |
| `licences.toml` | The licences a dependency may carry, and the exceptions. The lead writes it, and `licences.py` reads it. |
| `kept_out.py` | The check `kept out`: no file that git tracks is under `data/`, which `.gitignore` keeps out of git (file 00 section 8, file 01 sections 2.1 and 2.2), and none is a file that a rule of the repository's `.gitignore` files names, wherever it lies, as `git ls-files -ci --exclude-per-directory=.gitignore` lists them. A rule of `.git/info/exclude` or of the user's own ignore file does not count, and the case of the letters a to z does not count either, so that the verdict is the same in every clone. |
| `network.py` | The check `network`. The content security policy of `src-tauri/tauri.conf.json` is set, has a `default-src`, and names no host. A policy that restricts nothing fails, as one that is empty or has no `default-src` does, or one of a shape that Tauri does not read, such as `"app": null` or a directive that gives null, and so does one that allows a scheme of the network whole (`https:`) or `*`. The policy for development (`devCsp`), where there is one, is held to the same, except that it may name `localhost` and the names that end in `.localhost`. The policy is read from `src-tauri/tauri.conf.json` alone, so no other file in `src-tauri/` that Tauri reads as configuration may be among those git tracks, whatever it holds: `tauri.conf.json5` and `Tauri.toml`, which Tauri reads where `tauri.conf.json` is missing, and the file of each platform in its three forms, such as `tauri.macos.conf.json`, which Tauri lays over it, so that the program would be built with a policy that is not the one checked. The names are those of tauri-utils' `src/config/parse.rs`, held the same in capitals and small letters, as macOS's disk holds them by default. No crate of its list of those that speak to the network, `mio` and `socket2` among them, is among the workspace's dependencies, unless its table of exceptions names it with a reason; a failure names the path by which the crate is required. The dependencies are read for the one target that the program is built for, macOS on Apple silicon (`docs/architecture/README.md`): a crate that the lock file holds for another platform only, as Tauri requires `reqwest` on Android and iOS alone, is never built into the program. They are the crates of Cargo's own resolution for that target, `cargo tree --target aarch64-apple-darwin`, which works the features out for it alone; each is one that a member of the workspace reaches (`built`) in what `cargo metadata --filter-platform aarch64-apple-darwin` prints, which gives the path of a failure. The metadata alone would not do: it leaves out the edges declared for another platform but works the features out across all of them, so `reqwest`, required on Android and iOS, turns on tokio's `net`, and the metadata gives tokio edges to `mio` and `socket2` that no build for macOS compiles. A crate that the target's resolution holds and the metadata does not reach fails, since the two readings disagree, and so does a resolution that cannot be run or read. The licence check reads every platform. No Python module of `pipeline/` or `speech/` imports a module of its list of those of the network, at the top or inside a function: the sockets (`socket`, `ssl`), the clients and servers of a protocol, among them `socketserver` and `http.server`, and `huggingface_hub`, which fetches models. That holds for every file but those it lists as allowed to import one: today the pipeline's `fetch.py`. No address of a scheme of the network names a host other than `localhost`, or none, in the program's own sources under `app/src/`, `src-tauri/src/` and `crates/`, in `src-tauri/tauri.conf.json` or under `src-tauri/capabilities/`, comments included; a loopback number such as `127.0.0.1` is such a host. The names of the XML namespaces that a page uses, such as `http://www.w3.org/2000/svg`, pass when they are written whole. A file of those the check reads, the configuration, the Python modules and the sources, that cannot be read or is not UTF-8 fails by name: it is read all the same, each stray byte taken as a mark of its own, so that one byte hides no address and no import in the rest of the file. A file of the sources that is a picture, a font or a sound by its name is not text, and is not read: `.png`, `.jpg`, `.jpeg`, `.webp`, `.avif`, `.gif`, `.ico`, `.woff`, `.woff2`, `.ttf`, `.otf`, `.flac`, `.wav`, `.mp3`, `.ogg` and `.opus`, in small letters or capitals, as a component may import a picture from `app/src/lib/assets/`. Every other file must be UTF-8, an `.svg` among them. |
| `english.py` | The check `english`: no file under `app/src/` that git tracks or would track names `label_en` or `gloss_en`, the two columns that hold English for a word of everyday vocabulary, or `labelEn` or `glossEn`, the form that the generated bindings give a field, in code or in a comment. A name is matched as a whole word. File 01 section 3.3 has the rule, by which neither column crosses from the Rust core to the web view as it is. `app/src/lib/bindings.ts` is among the files, and holds every type that crosses. The check does not find English that crosses under another name: the tests of the units that build the commands of file 01 section 3.3 and of file 09 section 3 try what each command sends. Nor does it read the review pages of the pipeline, which name a concept in English for the curator (file 00 section 12) and are no part of the web view. The files are read as `network.py` reads the program's sources, so a picture, a font or a sound is not read, and any other file that is not UTF-8 fails by name. |
| `selftest.py` | A trial for each check: a small text with one fault put in, and the failure that must come back. A trial of the acceptance tests makes a small repository for itself. The trials are run several at a time. |

**A check is tried before it is trusted.** The gate runs every trial each time, before the
checks. If a check no longer finds the fault put before it, the gate gives no verdict and
exits with status 2. It gives none either where the dependencies have not been installed,
and then names `python3 tools/setup`, which installs them; where a file cannot be read;
where a tool that the tests need is not installed; where the command is not understood;
or where the gate itself raises an exception that it does not expect, in a check or in a
trial, which is no failure of the tree. With status 2 the reason is on standard error and
nothing is printed to standard output, with `--json` or without. An exception is told on
one line, which names what was raised and where (`errors.py`), and no traceback.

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

**How a unit's tests are run in each folder.** `units.py` runs a unit's `tool/` folder
with `tool_tests.py`; its `rust/` folder as the workspace's package `acceptance-<unit>`
with `cargo test`; its `web/` folder with the interface's vitest, named by `--dir`, since
vitest looks only under `app/src/` otherwise; and its `pipeline/` and `speech/` folders
with pytest from that package's environment. Each is run with the environment of
`toolchain.py` that uses no network. The runner's own status is read as well as what it
says of each test: one that ends with a failing status though no test of a statement
failed, as when a doc test fails or a test whose name the gate does not find in the source,
fails the folder on a line that names the folder and the status. All that a runner printed,
with the messages of vitest's failing tests from its report, is kept in
`target/gate/<unit>-<runner>.log` until the folder is run again, and each failure of the run
names that file.
