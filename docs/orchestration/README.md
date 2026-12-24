# Building the program with several models: an outline

## 1. What this is

The files under `docs/architecture/` say what the program is. This file says how its code
is to be written: by several models, each given the work it does well for its price, under
one that plans, reviews and answers to the owner. It is an outline. It names the roles,
the unit of work, the phases a unit passes through, the checks that decide whether a unit
is done, and what stays with the owner. The work list and the role files are written from
it, and are in the repository with it (sections 2 and 3). The briefs, and the scripts that
start a unit's agents (section 5), are written as the build goes, a unit at a time.

Nothing here runs until the owner says so. `AGENTS.md` allows no code before the
architecture is accepted, and no agent is started for the build until the owner has opened
the part of it that the agent works on (section 10).

There are three reasons for not giving the whole program to one model.

- **The judgment is already spent.** The architecture has made nearly every decision. What
  is left is mostly carrying out a written text, and a lighter model does that well when
  its task is bounded and can be checked.
- **Nobody reviews their own work well.** A model reads what it meant to write. Fresh
  readers err the other way: of 56 findings that four independent readers reported on one
  branch of these documents, 20 held. So a builder's work is read by another model, and a
  reader's finding counts only once it is proved.
- **Price.** Section 12 has the figures. Token for token, the model that reviews costs
  twice what the model that builds a hard unit does, four times what the model that builds
  a routine one does, and eighty times what the model that looks things up does.

## 2. The work, and its unit

Each of the nine module files has a section 8 of build steps. There are 127 in all. Each
step carries its acceptance checks: some 500 bullets, many of which hold several
statements that a test can try or a person can check by hand. The architecture's own
README, `docs/architecture/README.md`, is called the README below. Its build order has ten
entries, numbered 0 to 9, which the files call its steps. This outline calls them
**stages**, to keep them apart from the build steps of the sections 8. The README also
names seven feasibility tests, each of which decides something that the build then rests
on, and it lists some forty rare cases, each with a starting default, under "Settled
during the build".

**A unit** is one build step of one file, and it is the smallest thing that is planned,
built, reviewed and joined to the rest. A unit is named by its file and step: `02.14` is
step 14 of file 02. A step is cut into parts, lettered from `a`, where its file divides it
between two stages: file 06 divides its step 11, which gives `06.11a` and `06.11b`. A step
that proves too large for one builder to hold is cut in the same way. The pilot did not show
how large that is: its largest unit, `06.6`, was held by one builder (section 12). A part is a unit.

Nine pieces of work have no build step behind them: the seven feasibility tests, the
scaffold of stage 0, and the shared names of file 00 written as code. Each has an entry in
the work list and a name all the same: `F.1` to `F.7`, `00.a` and `00.b`. For these the
lead writes the numbered statements into the brief, from what the README says a
feasibility test measures and from file 00, and that list stands where a step's would. A
few commands are in the same case: a section 3 defines them, and no statement of their own
file's build steps tries them. `audio_stretched` of file 05 is one, which only a statement
of file 09 tries. The work list gives each to a unit, or to a part of one where its file
builds the command at a stage of its own, and the lead writes its statements into the
brief, from what the file says the command does.

**The work list** is the file `work-list.md` beside this one, with an entry for each unit.
The entries stand under a heading for each stage, and those of the feasibility tests under
a heading of their own, so a unit's stage is the heading it stands under. Not every step
of a file belongs to the file's own stage: file 08's first two steps are built with stage
1. Under a heading the entries are in an order in which they can be built. An entry's
heading holds the unit's name and the title of its build step. Below it come the lines of
this table, in this order, each as the field's name, a colon and what it holds, and a line
with nothing to hold is left out. The list holds pointers and no rules, since a rule's
home is the architecture file that states it.

| Field | Holds |
|---|---|
| `part` | For a unit that is a part of a step, which part of it |
| `reads` | The sections a builder must read, by file: those of the owning file first, and then those of the others. The scaffold and the feasibility tests read headings of the README as well. The rows of "Settled during the build" are not listed. Each of them names its place, and the lead adds those that apply when it writes the brief. |
| `builds` | The commands of its own file that it builds, each by its name in section 3 of that file. Every command that a section 3 defines is built by one unit. Where a later step adds to what a command does or returns, the command stays with the unit that first built it: the later unit is built on that one, and does not list the command again. |
| `calls` | The commands of other files that it calls, by file, each by its name in section 3 of that file |
| `writes` | The folders it may change. Two units that run at once never share one. Until the scaffold has made the tree these are folders of the README's layout, which are too wide to keep two units of a stage apart, and the lead narrows them once it has. Two folders are not of that layout: the harness folder of a unit that is checked by hand (section 4), and the whole tree, written `./`, which is the scaffold's alone. |
| `needs` | The units it is built on directly, each of which must be joined before it can start (a finished feasibility test counts as joined, section 4). Every unit of stages 1 to 9 is built on `00.a` and `00.b`, and none lists them. |
| `waits` | The later units that it cannot be finished without: those whose commands it calls, and those that a statement of its step cannot be tried without (section 4) |
| `class` | Who builds it: `routine`, or `hard`, where the text leaves the approach open or a mistake would be costly to find later. After that come the marks that apply: `by hand`, where a check needs the owner's hands, ears or voice, and `long job`, where a check waits on hours of work by the machine. Section 4 says what becomes of a unit with a mark. |
| `open` | A point that the text leaves to whoever builds the unit, in whole sentences. The brief settles it. |

A command that one unit builds and another calls is a **seam** between the two.

The lead cut the work list from the sections 8 before the first stage. Where the build
shows an entry to be wrong, the lead corrects it in a commit of its own on the stage's
branch, so that the stage's pull request shows the change.

## 3. The roles

| Role | Model and effort | What it does | What it is given |
|---|---|---|---|
| Lead | The session's own model, which the owner chooses | Cuts the work into units and writes each brief. Writes the script that starts the agents for a unit or for a batch of them (section 5). Decides what no test can settle, joins units, corrects the text where the code shows it wrong, and puts to the owner what is the owner's. | Everything |
| Reviewer | Mythos 5.2, high effort | The primary review of every unit: reads its tests and then its code against the sections it implements, and reports faults. For a unit that is stuck it finds the cause (section 7). It writes no code of the program. | The brief, the unit's tests with their list, the diff of its code, and the gate's result. Never the builder's own account of the work. |
| Builder | Sonnet 5.6 at medium effort for a routine unit. Opus 5.5 at xhigh effort for a hard one, by the owner's decision. | Writes the code of one unit, in a working copy of its own, until the gate passes. | The brief, and the unit's interface and tests |
| Test writer | Sonnet 5.6, medium effort | Writes a unit's interface and turns its acceptance checks into tests, before its code exists. Later it turns a reviewer's finding into a test. | The brief, at a time when the unit has no code. For a finding: the finding and the code. |
| Gate runner | Haiku 5.5, low effort | Runs the gate, or a unit's tests alone, in a unit's working copy and returns what failed, as data. It judges nothing and changes nothing. | The working copy and the command |
| Scout | Haiku 5.5, medium effort | Looks one thing up and returns it with its source: a library's documentation, a licence, a file format, a call of the operating system, or the place in the architecture where a rule lives. It changes nothing. | One question |

**A brief** is what an agent starts from: the unit's entry in the work list, what is in
scope and what is not, and what it must return. It points at sections and does not copy
them. The architecture runs to about 240,000 words, and an agent given all of it pays to
read what it does not need.

**A working copy** is a git worktree: a second checkout of the repository in a folder of
its own, so that two builders never write to the same files. The lead makes one for each
unit, cut from the stage's branch, and every agent of the unit works in it. The runner can
make a working copy for an agent by itself, and that way is not used: it cuts the copy
from the repository's default branch, which does not hold the units already joined to the
stage.

**A role file** sets one role down for the runner: its name, a description that says when
the role is used, its model, its effort, the tools it may use and its standing
instructions. The files are in `.claude/agents/`. There is one for each role that an agent
fills, and two for the builder, whose model and effort differ by the unit's class. The
lead has none, since it is the session itself.

The efforts of the reviewer and of the routine builder follow the maker's advice: high for
Mythos 5.2, above which the gains are uneven, and medium for Sonnet 5.5 on coding work
with tools. For Opus 5.5 the maker advises starting at medium and raising the effort where
a gain is measured. The owner has set xhigh for a hard unit, and section 12 has what
that cost in the pilot. Sonnet 5.5 and Opus 5.5 held the builders' and the test writer's
roles until Sonnet 5.6 and Opus 5.6 came, on 21 December 2026. The new models took those
roles at the same efforts, by the owner's decision and not by any advice read for them.
On 22 December 2026 the owner held Opus 5.6 back from every role, for faults of alignment
it was found to have, and gave the hard builder's role back to Opus 5.5 for the time
being. That role's file names its model in full, as the reviewer's does, since the short
name means the newest model of the family.
The gate runner works at low effort, since it runs a command and hands on what was
printed. The scout works at medium, since it must tell what its source says from what it
would have guessed.

The structure is flat. Only the lead starts agents, by hand or through a script, and no
agent starts another.

## 4. The life of a unit

A unit passes through eight **phases**. The table names the role that does the work of
each, and the condition that ends it. Where the condition is a run of the gate or of the
tests, the lead makes that run itself when it starts a unit's agents by hand: it starts the
command in the background and reads the exit status and the lines printed. Inside a script, which cannot run a command (section 5), the gate runner makes it.

| Phase | Who | What happens | It passes when |
|---|---|---|---|
| Brief | Lead | The brief is written from the unit's entry, with the rows of "Settled during the build" whose place is among the sections it reads. What the entry gives as open the lead settles in the brief, or lists there as a fact for a scout to find. For a hard unit the lead adds a plan: the approach, the order of work and the traps. The decision is then the lead's, and the carrying out is the builder's. | The lead has checked every section and command it names |
| Look-ups | Scouts | Only where the brief lists a fact that is not yet known. | Each fact comes with its source |
| Tests | Test writer | First the unit's interface: the signatures of its commands, taken from section 3 of the owning file, with empty bodies. Then the list of the step's acceptance statements, numbered in order, and one test for each, named by its number. A statement that no test can try is listed as "by hand", with the reason and with the file that its result is written to, which is in the unit's harness folder. | The tests compile against the empty interface. Each fails there, or is marked as one that empty code passes, as a statement that something never happens does. |
| Build | Builder | The code behind the interface, in the unit's own folders, in small commits of one reason each. For a statement that the unit's list of statements gives as "by hand", the builder writes its harness. The builder may run the gate as often as it likes, for its one unit as section 6 has it. | The gate passes when the lead or the gate runner runs it. The builder's word is not taken for it. |
| Review | Reviewer | The reviewer first reads the step, notes what it expects of each statement, and checks that the list has every one. Then it reads the tests against the text, and then the code: the failure cases that section 6 of the owning file lists, the seams, the standing rules (section 9), and anything simpler that would do. | It reports findings, each with the sentence of the text it rests on |
| Proof | Test writer | A finding about the code becomes a test that fails on the code as it stands. A finding about the text quotes the two sentences that cannot both hold, or the one that leaves the case open, and goes the way of section 7. A finding that no test can try, such as a simpler way to the same end, is the lead's to take or leave. A finding that could be tried and is not proved is dropped. | Every finding is proved, decided by the lead, or dropped |
| Repair | Builder | The new tests are made to pass. The reviewer then reads the repair's own diff, once. | The gate passes. After two rounds without that, the unit goes to the lead (section 7). |
| Join | Lead | The unit is merged into its stage's branch. | The gate passes on the merged whole |

**Where the tests live.** A unit's acceptance tests, with its numbered list of statements,
are kept in a folder apart from its code, and no builder's `writes` includes it. The test
writer returns the commit that holds them. The gate is run with that commit, and fails if
the folder differs from it. A builder that thinks a test wrong says so, and the lead
decides. The one exception to where they are kept is a feasibility test that is finished:
its tests leave the tree, and its list moves into its harness's folder (below).

**A check by hand, and a long job.** Some statements no test can try: the owner has to
hold the trackpad, listen or speak. A unit with such a statement is marked `by hand`. It
passes through the same phases, and what is built for that statement is its **harness**:
code that lets the owner make the check and that writes the result to a file in the
repository, as numbers and verdicts, with the commit it was made on. A harness is kept
under `harness/`, in a folder of its unit's name. That folder stands among the unit's
`writes`, and the result's file is in it, under the name that the unit's list of
statements gives it. The recordings and the traces themselves stay out of git, by the
standing rules, and the program does not depend on a harness. A `long job` is a check that
the machine works at for hours. It belongs to the slow part of the gate (section 6), which
writes such a file too, in a folder of the gate's own that the scaffold makes: no builder
writes there. The gate reads the file as the result of the check. Until the file is there
the gate reports the check as **owed**, and fails nothing for it.

**A feasibility test that is finished.** A feasibility test is finished when the owner's
checks of it are over and its results are written into the text. Its acceptance tests
then leave the tree, and the gate runs nothing of it. Its list of statements moves into
its harness's folder, as `harness/<unit>/statements.md`. The files of its results stay
where they were written, each naming the commit it was made on. Its line leaves
`acceptance/joined.tsv`, and it counts as joined for the units that need it. Its
harness's code stays in the tree as a reference until the units that build its matter
again are joined, and is removed then; the list and the results stay. Those units are,
for `F.1`, the writing pad's (stage 4; its capture layer, `03.1`, comes at stage 3) and,
for `F.6`, the map's (stage 5). The owner's decision.

**A unit that waits.** A step can ask for more than can be tried when its unit is built.
`learner rescore` of file 02 belongs to stage 2 and runs every scorer again, and the
scorers are built at stages 4, 6, 7 and 9. The work list names such later units under
`waits`. The unit is built and joined without them. A test that needs one of them is
written with the unit's other tests, and says which unit it waits for. Until that unit is
joined the gate reports the test as owed, and before then it is run only by the gate of
that unit alone, where every other unit it waits for is joined (section 6, and statement
53 of `00.a`). From then on the gate runs it, and a failure is repaired as a failure after
the join is. No reading of the steps finds every such unit
beforehand: a test writer that finds a statement to need a later unit which the entry does
not name writes the test in the same way and says so, and the lead adds the unit to the
entry. Where the unit's code calls a command that is not built yet, the lead first puts
that command's signature in place with an empty body, from section 3 of its file, in a
commit of its own on the stage's branch. The signature is the beginning of the later
unit's interface, and that unit's test writer finds it there.

**Joined, and done.** A unit is **joined** when its Join phase has passed, and later
units can then be built on it. It is **done** when it is joined and nothing of its own is
owed. A stage's pull request lists what is still owed. A feasibility test that is finished
counts as joined (above).

**A working copy has the fetched files.** What `pipeline fetch` brings is in no commit, so
a working copy cut for a unit has none of it. The lead copies `data/` into each working
copy when it cuts it, the stage's own included. The gate fails a test that skipped for
want of a fetched file, and can be told with `--no-data` that a tree has nothing fetched
(`acceptance/README.md`, "A test that needs a fetched file"). No agent gives that option
to a unit's gate, and the lead gives it to no join: under it a test that needs a file is
owed and not run, and a unit would be joined untried.

**How a unit is joined.** In the stage's working copy the lead merges the unit's branch,
which is named `unit/` and the unit's name, without committing, adds the unit's line to `acceptance/joined.tsv` (`acceptance/README.md`
gives its form), commits the two together, and only then runs the gate. The line holds the tree of the
unit's folder of tests as the unit's branch has it. The gate holds a
joined unit's tests to what the last commit holds, so a run made before the commit fails on
that one line whatever the code is like. If the gate fails on the merged whole, the lead
removes the join's commit from the stage's branch, which is not the same as reverting it,
and merges the stage's branch into the unit's, so that the
builder has the merged tree in the unit's own working copy for the round of repair
(section 8). A change made to the
stage's branch while a unit is being built, such as a dependency or a row of the text,
reaches the unit's working copy by a merge of the stage's branch into the unit's.

**A failure after the join.** The gate can fail for a unit that is already joined: when a
later unit is joined, when the slow part is run, or when the sweep at the end of a stage
finds a fault (section 5). The failing test is then the proof. The lead says which unit
the fault belongs to, and it is repaired as a finding is: by a builder, in a working copy
cut from the stage's branch, with a run of the gate, a review of the repair's diff and a
join. A repair that does not pass goes the way of section 7.

**Why the tests are another agent's.** A builder who writes both the test and the code
reads the text once, and a misreading passes its own test. Two agents read it twice. Where
their readings differ the gate fails, somebody looks at the sentence, and an unclear
sentence is found at the cheapest moment there is. Two agents of one model can still share
a misreading. So the reviewer, which is another model, notes what it expects before it
opens the tests. For a hard unit the builder's model is not the test writer's either, and
the lead has read the step for its plan.

**Why a finding must be proved.** The reviews of the architecture did not converge: four
rounds each ended in a branch of 64 to 81 corrections. What did converge was what a script
could check. A test settles a finding in a way that a second reader's agreement does not.

**Why the repair is reviewed.** Corrections bring faults of their own, at a falling rate.
On the last branch of the architecture, 59 commits left 20 faults, the 17 that corrected
them left 5, and the 5 that corrected those left none.

**What a repair is asked to do.** The lead's instruction for a repair is the smallest
change that closes the finding. Where the lead answers a finding with a rule of its own
that reaches further than the finding did, the reviewer reads that rule before a builder
builds it. In the pilot both routine units took a second round of repair, and in both the
second round took back what the lead's first instruction had asked for beyond the finding:
that no failure of the log, at any moment, should stop the service or lose an answer,
where the finding was that the service ended when it next wrote to its log after the log's
reader had gone; and the
removal of every leftover file, where one temporary name had been left behind.

## 5. A workflow is put together for each unit

**A workflow** is a script that starts agents and decides, from what each returns, which
to start next. The tool that runs it is called the runner below: today, the workflow tool
of Claude Code, in which the lead's session runs.

The lead does not run one fixed script. For each unit, or for a batch of them, it writes
the script from the phases above, leaves out what the unit does not need, and widens what
it does. A script carried out once is a **run**.

| Shape | When | Agents |
|---|---|---|
| Plain | A routine unit | Test writer, builder, gate runner and reviewer, and then one round of repair: test writer for the proofs, builder, gate runner and reviewer. Eight in one run. |
| Look-ups first | The brief lists open facts | One to three scouts, in a run of their own. What they find goes into the brief before the tests are written. |
| Two builds | A hard unit for which the text allows two approaches | As plain, with two builders on different plans and the gate run on each: ten in one run. The reviewer says which stands. |
| Batch | Several routine units that share no folder | Each unit passes through the plain shape by itself, and none waits for another to be built. They are joined one at a time (section 8). |
| Second repair | The first round of repair left the gate failing, or its review found a fault | Test writer, builder, gate runner and reviewer again: four, in a run of their own |
| Sweep | The end of a stage | Three reviewers read the stage's whole diff, each for one thing: the seams, the failure cases, the standing rules. Their findings are proved and repaired as a unit's are (section 4). |

Every agent returns its result as data in a fixed form: a builder's commits and open
questions, a reviewer's findings, a gate's failures. The script decides what happens next
from that data, and no model does.

The runner sets some limits that the shapes must fit. A script can start agents, and
cannot itself read a file or run a command, so the gate is run by the gate runner, or by
the lead between two scripts. At most 16 agents run at once, and fewer on a machine with
few cores. A script may start more than that, and the rest wait their turn. A run that
stops can be taken up again in the same session, and what its agents had finished is not
done twice.

## 6. The gate

**The gate** is one command in the repository that runs every check a script can make, and
exits with nothing to say when all of them hold. Whether a unit passes is the gate's to
say, and no reader's opinion stands in for it.

- **The tools of each language**: the formatter, the linter and the type checker for Rust,
  for Svelte and TypeScript, and for Python.
- **The tests**: each unit's own, the acceptance tests of every unit joined so far (a
  finished feasibility test has none, section 4), and the replays that the architecture
  asks for, such as a record of attempts that must give the same state twice.
- **Coverage of the checks**: every statement in a unit's list under `acceptance/` has a
  test of its number, or an entry "by hand" that names the file its result is written
  to. A result that is not there yet is reported as owed, and so is a test that waits
  for a unit not yet joined (section 4). A script compares the list with the tests.
  Where the list was taken from a build step, it also compares each statement's opening
  words with the step, so that a statement changed in the text is noticed.
- **The keeping of the tests**: a unit's acceptance tests are as the test writer committed
  them.
- **The seams**: every command that a joined unit builds, by the work list, exists in the
  code under the name, and with the arguments, that section 3 of its file gives it. A
  script reads both. It holds a unit that is not joined yet to the same, from the
  moment the gate is given that unit's tests, so that a builder sees a wrong name before
  the join.
- **The standing rules** (section 9), as far as a script can check them: the program as it
  runs calls nothing on the network; no English for an everyday word passes the boundary
  that file 01 section 3.3 sets; every dependency's licence is on the list of those
  allowed; nothing that file 01 keeps out of git is in it, nor anything else that a
  `.gitignore` of the repository tells git to ignore, such as a session's log beside a
  harness.
- **The documents**: the scripted checks that the README lists under "How the architecture
  files will be checked", and the checks of the work list: that each section, command,
  folder and unit an entry names is there. A role file is held to section 3: its model and
  effort are those the table gives its role, and none of its tools starts an agent.

The gate has a quick part and a slow part. The quick part runs in every phase of a unit,
and where this outline says that the gate passes, it means that part. In a unit's phases
before its join it is run with `--unit` and the unit's name, and its verdict is then of
that one unit: of the acceptance tests it runs that unit's and those that wait for it, and
the rest of what such a run does and says is in statements 53 to 55 of `00.a`. The use of
the option is the owner's decision (P10), made because a unit's agents waited at each run
for the tests of every joined unit. At a join the gate is run without the option, on the
merged whole. So it is for the repair of a failure after the join (section 4): the unit is
joined then, and the test that failed may be any unit's. The repair of a unit whose own
join failed is gated both ways. The run of one unit leaves out the other units' acceptance
tests that do not wait for it, one of which may be what failed, and the run without the
option leaves out a test that waits for the unit, which is not joined then. The slow part
holds what takes minutes or hours: the long replays and every long job, such as the proof
of the speech scorer. The lead starts it outside any agent's turn: before a stage's pull
request is opened, and earlier where a unit that waits needs its result. It writes its
results to files, as a check by hand does, and until a result is there the quick part
reports the check as owed. A result counts only for the tree it was made on, as
`acceptance/README.md` has it under "Owed", so the lead commits the results after
everything else of the stage. A run that fails for want of memory or time is the machine's
failure, and is not counted as a round of repair.

The gate is begun before the first unit, with the checks of the documents, of the work
list and of the role files. It gains each language's tools with the scaffold, and each
unit's tests with the unit. It does every check that this section names. A check added
to this section is built in the change that adds it.

## 7. When a unit is stuck, and when the text is at fault

**A unit that does not pass.** After two rounds of repair the lead reads the failure. A
routine unit that has failed two rounds is treated as a hard one from then on, whatever
the work list said, and the builder of a hard unit takes it. If the fault is in the
approach, the lead writes a new plan into the brief and the unit is built again. If the
cause is not understood, the failure goes to the reviewer as a question of its own: it finds
the cause and writes no code, and the unit's builder repairs it from what was found. So no
unit is reviewed by the model that built it. A unit that still does not pass is put to the
owner with what is known.

**A text that is wrong, silent or of two minds.** A builder never guesses and never edits
the architecture: it returns the question. The lead then does one of three things.

1. The text answers the question in another place. The lead points the brief there.
2. The text is at fault on a technical point. The lead corrects it in a commit of its own,
   alongside the code, or notes a rare case as one row of "Settled during the build". This
   is the rule that the README's status section gives for whatever a later read finds. The
   correction goes on the stage's own branch, so that one pull request shows the code and
   the sentence it corrected. That is the owner's decision, and rule 2 of `AGENTS.md`
   allows it.
3. The answer would change what the learner sees or does. The lead puts it to the owner as
   a numbered question with a recommendation. The unit waits, and the units that do not
   depend on it go on.

A stage's pull request lists every change made to the architecture's text, apart from the
code, each with a line on why it does not change what the learner sees or does. The owner
can then overrule the lead's reading of a change as technical.

## 8. Several units at once

Units of one stage whose `needs` are met and whose `writes` do not overlap are built at
the same time, each in a working copy. The lead joins them one by one in the order of the
work list and runs the gate on the whole after each. A unit that fails there is not
joined: it goes back to a builder with the merged tree, as a round of repair (section 4).

How many run at once is set by the machine more than by the runner. Each working copy
compiles the Rust core for itself, and an M1 with 16 GB will not do that six times over.
The pilot did not measure it. Its three units were built one after another, beside one other
session of the owner's that compiled and ran a harness on the same machine, and the gate's
quick part took about two minutes in a working copy already compiled: between 104 and 137
seconds in the lead's runs. The starting width stays
two until a stage with units that do not depend on one another tries more.

**Files that belong to no unit.** The workspace's manifests and lock files and the
migrations of the two databases are shared by every unit. A builder that needs a change
there makes it in its own working copy, in a commit that holds nothing else, and names
that commit in what it returns. Its gate can then pass. A new dependency is the exception: the builder returns the need
for it, and the lead reads the dependency and adds it (`AGENTS.md`, "A dependency that
sends"). At the join the lead takes the
commit, or makes the change another way where two units ask for different things, and
makes the lock files again from the manifests. The code of file 00's names is shared too.
Unit `00.b` writes it, and once that unit is joined only the lead changes it: a builder
that finds a name missing or wrong returns the question, as for a text at fault (section
7).

**The generated bindings.** `app/src/lib/bindings.ts` is generated from the Rust code and
follows it, so it belongs to no unit either. A unit that gives the interface a command, an
event or a type lists it in `interface()`, in `src-tauri/src/lib.rs`, and writes the file
again with `cargo run --package chineasier --bin bindings`, in a commit that holds nothing
else. It does so whether or not its entry's `writes` name `app/`. The function
`shared_names()` in the same file is part of the code of file 00's names, and stays the
lead's.

## 9. Standing rules for every agent

The rules that hold for every agent of the build, whatever its role, are in `AGENTS.md`,
under "Building the program". Every agent is given that file, so no brief repeats them.
Where this outline speaks of the standing rules, it means those.

## 10. What stays with the owner

- **What the learner sees and does**, as `AGENTS.md` has it.
- **The checks by hand.** Four of the seven feasibility tests cannot be made without the
  owner at the machine: the trackpad, the owner's voice, the owner's handwriting and the
  map at full size. Others need the owner's eye or ear in part. For each, agents build
  the harness and write out what to do, the owner does it, and the result is kept as data.
- **The passes over the content.** A unit builds a page on which content is reviewed, and
  its tests need only enough content to try the page. Going through the real content is no
  unit. Files 01 and 05 call the pages for the pictures, the earlier forms and the clips
  the learner's, so those passes are the owner's, and so is the listening that the second
  pass over the audio asks for at stage 6. The bank of passages is written and reviewed
  outside the program (the README's stage 8), and no run for a unit makes it. A later
  stage runs on real content only once the passes before it are made, so the lead says
  with each stage's pull request which of them the next stage waits for.
- **Merging.** One pull request for each stage of the build order and one for the two
  feasibility tests that share a branch of their own (section 13), and a large stage in
  two or three parts. The lead asks before it pushes a stage's branch and opens the pull
  request, and the owner reviews and merges it. The order of that review is the owner's:
  the work is built and committed to its branch, the owner tries it on this machine, and
  then approves the pull request or rejects it with reasons, after which the build goes on
  or repairs what the reasons name. Inside a stage the lead joins units without asking.
  The owner's decision.
- **Opening a stage.** Nothing of a stage, or of the feasibility tests, is run until the
  owner opens it. From then on the lead may run workflows for that stage's units without
  asking again: at most ten agents in one run for one unit, and no more units at once than
  section 8 allows. A wider run is asked for first. The owner's decision.
- **Spending.** The owner gives a token target with each stage. The lead keeps its runs
  within it, reports against it, and stops at it.
- **A second opinion from another maker's model**, as the carbon review of the
  architecture was. A stage's pull request is the natural place for one.

## 11. Keeping the thread across sessions

A build of this size outlasts any one session, and a model's memory of it does not. The
thread is kept in files, in a folder outside the repository, which `AGENTS.md` names with
the standing rules.

- **A state file**, short and rewritten as things change: the objective, the owner's
  standing directions in the owner's own words, the units in flight with their agents,
  what is blocked, and what comes next.
- **A progress file**, added to and never rewritten: each stage opened, each decision and
  its consequence, each block and how it ended.
- **For each agent, its brief and its report.**

The repository holds what stays true: the program's code and tests, the results of the
checks made by hand, the documents, the gate, the role files and the work list. What is
true only for a while, such as which unit is in flight, is kept in the folder. A session
that takes the work up reads the owner's directions first, then checks the state against
git and the gate before it trusts either.

## 12. What it costs

List prices for a million tokens, in US dollars, as the maker's page of prices gave them
on 22 December 2026. Each model that came during the build costs what the one it replaced
did: Mythos 5.2 what Fable 5.2 did, Opus 5.6 what Opus 5.5 did, and Sonnet 5.6 what
Sonnet 5.5 did. A subscription meters use in its own way, and in the same order.

| Model | Read | Written | Role here |
|---|---|---|---|
| Mythos 5.2 | 8.00 | 40.00 | Reviewer, and the lead where the session runs on it |
| Opus 5.5 | 4.00 | 20.00 | Builder of a hard unit. Opus 5.6 held the role on 21 and 22 December 2026, at the same price. |
| Sonnet 5.6 | 2.00 | 10.00 | Builder of a routine unit, and test writer |
| Haiku 5.5 | 0.10 | 0.50 | Scout and gate runner |

Four things keep a unit's cost down: a brief that points at sections; tests written first,
so that what a test can find is found by the gate; look-ups by the cheapest model; and a
limit of two rounds of repair.

**What the pilot measured.** The pilot was run on 22 December 2026, in under three hours
by the clock, on units `06.11a`, `01.1` and `06.6`, with the two checks of the gate that
stage 1 needed first. The figures below are summed from the record that Claude Code keeps
of every request an agent made. An agent sends what it has read so far again with each
request, and the maker keeps that part ready, so that it is read back at a lower price:
that is a **cached read**, and nine tokens in ten of the pilot were of that kind. The cost
is worked out at the list prices above, with a cached read at a tenth of the price of
reading. The first keeping of a text costs one and a quarter times that price where it is
kept for five minutes, as the agents' was, and twice that price where it is kept for an
hour, as the lead's was. That is the maker's usual rule, and it is not in the table above,
so the dollars are an estimate. A subscription is not billed this way, and the figures say
where the work went more than what was paid.

| Work | Class | Rounds of repair | Tokens, millions | Of them written | Test writer | Builder | Reviewer | Others | All, in dollars |
|---|---|---|---|---|---|---|---|---|---|
| `06.11a`, the service | routine | 2 | 8.9 | 0.18 | 1.32 | 1.73 | 11.12 | 0.00 | 14.17 |
| `01.1`, lock and fetch | routine | 2 | 7.6 | 0.20 | 1.84 | 1.19 | 7.36 | 0.05 | 10.44 |
| `06.6`, pitch | hard | 0 | 11.9 | 0.28 | 1.56 | 5.97 | 6.36 | 0.04 | 13.93 |
| The gate's checks of the seams and of English | | 1 | 13.0 | 0.14 | 0.42 | 10.09 | | 0.85 | 11.36 |
| For the pilot as a whole | | | 4.4 | 0.07 | | | | 2.64 | 2.64 |
| All the agents, up to the first check of this section | | | 45.8 | 0.87 | 5.14 | 18.98 | 24.84 | 3.58 | 52.54 |
| The lead's own session, to the same moment | | | 46.0 | 0.30 | | | | | 62.12 |

The columns from the test writer's to the last are dollars. "Others" are the scouts, the
gate runner, two agents that were asked which model a short name stands for, and the
agents that read a text and reported on it without a role of section 3: a check of the two
gate checks, a check of two briefs before they were used, and a check of this section
against the pilot's records. The row for the pilot as a whole holds those last two and
the look-ups that served no one unit. The gate's two checks were built by one agent on
Opus 5.6, which is counted as their builder.

What the figures show is this.

- **A unit cost between 10 and 14 dollars of agents' work**, and between 7.6 and 11.9
  million tokens. The hard unit, which took no round of repair, cost as much as the dearer
  of the two routine ones, which took two.
- **The reviewer is the largest cost of every unit**, and nearly half of all the agents'
  cost. Five of its seven reads found faults that the gate had passed, twelve findings
  about the code in all, and the two reads that found nothing were the last of their
  units.
- **The lead cost more than all its agents together.** Each of its 200 requests read again
  what the session then held, about 230,000 tokens on average, so the length of a session
  is a cost of its own.
- **A long run by one agent costs in the same way.** The gate's two checks were built by
  one agent in 48 requests, over a first task and its repair, and cost as much as a unit.
- **A round of repair cost between 1.4 and 6.0 dollars**, where a unit's first tests, build
  and review cost 4.5 dollars for `06.11a` and 5.3 for `01.1`. The two rounds together cost
  about as much as that first pass for `01.1` and about twice as much for `06.11a`, and
  most of each round was the reviewer's read.
- **The builder of a hard unit**, at xhigh effort, cost between three and five times what a
  routine builder with two repairs did: 5.97 dollars against 1.73 and 1.19. It stopped
  once before it wrote code, as its brief told it to do if the model's runtime reached for
  the network, on finding that the runtime sent telemetry.
- **Look-ups cost almost nothing**: twelve scouts, a tenth of a dollar in all.
- **The briefs of `01.1` and `06.6` were read by a second model before any agent started
  from them**, for 0.83 dollars. It returned ten findings and the briefs were written
  again. The pilot cannot say what that saved: `01.1` still took two rounds of repair.
- **The gate runner lost the exit status in its one run**, through a name that the shell
  keeps for itself. Its role file now gives the line to use, and section 4 gives the run
  to the lead where agents are started by hand.
- **A working copy passed from one agent to the next as commits on the unit's branch.**
  An agent that was taken up again for a repair kept what it had read and needed no new
  brief. One agent's run grew so long that Claude Code cut what it held down to a summary:
  the builder of the gate's two checks, during its repair. No unit's builder came to
  that, and the builder of the largest unit, `06.6`, ended with about 250,000 tokens in
  view.
- **The owner was asked nothing while the pilot ran.** What the pilot left for the owner
  goes into the stage's pull request.

The message that Claude Code shows when an agent ends gives one number of tokens. That
number is the size of the agent's last request, and not the sum of its requests. The lead
took it for the sum while the pilot ran. Over all the pilot's agents the sums are ten
times the numbers shown.

The pilot's agents were started by hand, one unit at a time, so it did not try the scripts
of section 5.

Haiku 5.5's price holds for a request of up to 100,000 tokens and is five times that
beyond, which is one more reason to ask a scout one small question at a time.

## 13. Order of work

1. The owner merges the architecture into `main`, which is what accepts it (the README's
   status section).
2. The gate is begun, with the checks of the documents, of the work list and of the role
   files. The work list is cut. The role files are written (section 3). None of the three
   holds code of the program, and by the owner's decision they may be added before step 1
   is complete. The scaffold, the feasibility tests and every unit wait for the merge.
3. Stage 0, the scaffold, and the unit that writes the shared names of file 00 as code, so
   that every later unit meets the others at fixed seams. It comes before the feasibility
   tests because those that read the trackpad or draw the map need a window of the
   scaffold's kind. The owner's decision.
4. The feasibility tests, as units marked `by hand`. Each has a harness of its own, kept
   apart from the program's code as every harness is: what it shows to work is built again
   as a unit, under the gate. A test that needs part of a stage is run when that part is
   built, as the test of the voices is run once tier 1's words are selected, so items 4 to
   6 overlap. What a test decides is written into the text before the units that rest on
   it are built. It goes the way of a text at fault (section 7), on the branch that holds
   the test's harness.
5. **The pilot**: three units of stage 1 whose needs are met early, chosen to differ in
   kind and with a hard one among them, built by this outline and measured: tokens by
   role, how many findings held, how many rounds of repair, how many units ran at once,
   and how long the owner's part took. It also shows what an outline cannot: how a working
   copy passes from one agent to the next, and whether the lightest model runs the gate
   reliably. This outline is corrected from what the pilot shows before the rest is begun.
   Section 12 has what the pilot measured. What it changed is in sections 2, 4 and 8, in
   two rules of `AGENTS.md` (a dependency that sends, and no crash report), in
   `acceptance/README.md`, in the work list's opening, and in the role files of the gate
   runner and of the two builders.
6. Stages 1 to 9 in the README's order.

Stage 0 and each later stage have a branch of their own, to which the lead joins the
units. It is named `build/<stage>-<topic>`. The two feasibility tests that need the
scaffold alone, the trackpad and the map at full size, share one branch, with `tests` for
the stage, and one pull request. Each of the other five needs units of a stage, as the
work list shows, and picture coverage and the handwriting thresholds decide what a later
unit of that same stage rests on. The harness of such a test is built on its stage's
branch, once the units it needs are joined, and its result is seen in that stage's pull
request.

## 14. Decided by the owner

Fourteen choices in this outline were the owner's to make, and each was put as a numbered
question. The decision is written into the place named in the last column, which is its
home, and this table only points there.

| Question | Asked | Decided |
|---|---|---|
| 59 | Who builds a hard unit | Opus at xhigh effort builds it, and the reviewer reviews it: Opus 5.5 when this was decided, Opus 5.6 from question 139, and Opus 5.5 again from question 150 (section 3). |
| 60 | How often the owner reviews and merges | One pull request for each stage, and a large stage in parts (section 10) |
| 61 | What the lead may run without asking again | Within a stage that the owner has opened: runs of at most ten agents for one unit, for no more units at once than section 8 allows, inside the token target given with the stage (section 10) |
| 62 | What of the owner's recordings an agent may read | No recording of the voice goes to a hosted model, and none goes into git. A trace of handwriting may be read (`AGENTS.md`, with the standing rules). |
| 63 | What may be added before the architecture is on `main` | The gate with its checks of the documents, the role files and the work list. Nothing of the program (section 13). |
| 64 | Which branch a correction to the text goes on during the build | The stage's own branch, as a commit of its own. Rule 2 of `AGENTS.md` allows it (section 7). |
| 65 | Whether the scaffold is built before the feasibility tests | Yes: the tests that read the trackpad or draw the map need its window (section 13). |
| 66 | Whether a trace of the owner's handwriting may be committed | No trace of anyone's handwriting goes into git: the repository is the same whoever uses the program, and a hand is formed by practising in it (`AGENTS.md`, with the standing rules). |
| 67 | Where the five feasibility tests that need units of a stage are reviewed | Each in the pull request of the stage it is built on, by the order the owner gave for every review: built, committed to its branch, tried by the owner on this machine, and then the pull request approved or rejected with reasons (sections 10 and 13). |
| 109 | Which model reviews every unit | Mythos 5.2 at high effort, in the place of Fable 5.2, which reviewed the scaffold and the first rounds of the feasibility tests (section 3) |
| 139 | Which roles Opus 5.6 and Sonnet 5.6 take | The roles and efforts stay as they were, on the new models: Opus 5.6 where Opus 5.5 was and Sonnet 5.6 where Sonnet 5.5 was. Haiku 5.5 and Mythos 5.2 keep theirs (section 3). |
| 150 | Who builds a hard unit once Opus 5.6 is held back | Opus 5.5 at xhigh effort, for the time being, with Mythos 5.2 reviewing as before. No agent runs on Opus 5.6: the owner found it to have faults of alignment. Sonnet 5.6 keeps its roles (section 3). |
| P1, P2, P9 | What becomes of a finished feasibility test. P numbers a second series of questions, begun on 23 December 2026. | Its tests leave the gate and are deleted, and its harness's code stays for a time as a reference (section 4). |
| P10 | How the gate is run in the phases of one unit | With `--unit` and the unit's name: every check, that unit's tests and those that wait for it. The whole is run at the join (section 6). |
