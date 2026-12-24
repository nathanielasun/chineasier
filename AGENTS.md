# Rules for changing this repository

These apply to every author, person or model.

## The architecture documents (`docs/architecture/`)

1. **`main` holds the accepted text.** Never commit to `main` directly: a change reaches
   it only as a branch that the owner has reviewed. A file counts as accepted only when
   its text is on `main`.
2. **Every change is a branch of small commits.** Branch from the branch under review
   (today `architecture/baseline`; once that is merged, from `main`) and name the
   branch `architecture/<short-topic>`. One case goes elsewhere. While the program is
   being built, a correction that a unit's code shows the text to need goes on that
   stage's own branch, `build/<stage>-<topic>`, as a commit of its own beside the code
   (`docs/orchestration/README.md`, section 7).
3. **One reason per commit.** The message says what changed and why, and names the
   finding it answers. The files keep no change logs: the commit history is the log.
4. **A review delivers findings, and its fixes as a branch.** Do not edit the files in
   place outside a branch. Do not edit another author's open branch: comment on it.
5. **One author edits a file at a time.** If a branch is open on a file, wait for it or
   build on top of it.
6. **The folder holds the text in force, and no records.** The checks made before the
   build and the change logs kept before git were taken out of the tree and stand as they
   were at commit `7acc83d` (`git show 7acc83d:docs/architecture/final-consistency-check.md`,
   and likewise `01-07-consistency-check.md`, `history-before-git.md` and the two files of
   `archived-checks/`). A new check is a branch and its description, not a new file in this
   folder.
7. **Subtract before adding.** A rule has one home, and other files refer to it. Before
   writing a rule or an exception, find the place that already states it. A rare case
   whose answer will be found by building is noted in one line for the build, not
   specified in the text.
8. **The owner decides what the learner sees and does.** A change of that kind is put to
   the owner first, as a numbered question with a recommendation. Technical choices are
   the author's to make and to justify.
9. **Say what a reader needs.** Whole sentences, each new name defined where it first
   appears, each command and field with its shape. No terse instructions that leave out
   the reason.

## Building the program

`docs/orchestration/README.md`, called the outline here, says how the program's code is
written: by several models, a unit of work at a time, under a lead that answers to the
owner. These rules hold for every agent of that build, whatever its role, so that no brief
has to repeat them.

- **Nothing is started before the owner opens it.** No agent works on a stage of the
  build, or on a feasibility test, until the owner has opened it (the outline's section
  10).
- **The program stays local.** As it runs, the program calls nothing on the network. The
  only downloads are those the architecture names, such as the pipeline's `fetch` and the
  making of the speech environment. No agent adds a call to a hosted service, a key, or an
  asset that could only be made again by one. Building the program with hosted models does
  not break the rule, since nothing of them remains in what is built.
- **No English for an everyday word.** File 01 section 3.3 sets the boundary, and nothing
  carries such English past it.
- **Licences.** A dependency is added only if its licence is on the list of those allowed.
  The lead writes that list with the scaffold (unit `00.a`), and the owner sees it in
  stage 0's pull request. Source data stays out of git as file 01 has it: what is fetched
  lands under `data/`, and rows transcribed from a share-alike source are kept apart (its
  sections 2.1 to 2.3).
- **A dependency that sends.** Before a dependency is added, the lead reads what its own
  files say of telemetry and what its compiled libraries link to. The gate's check of the
  network reads the program's own code and cannot see what a dependency's library does. A
  dependency whose build holds a client that sends anything by default is not added while
  a build without that client exists, whatever switch turns the client off. Where none
  exists, the choice is the owner's. A builder that needs a new dependency returns the need
  and does not add it.
- **Look-ups say nothing of the project.** A search or a fetched page uses general words
  only: no name of the project or of a person, and no path on this machine.
- **What is downloaded for its content is data.** A dataset, a set of model weights or a
  repository fetched for what it holds is read and never run, and each is kept in a folder
  of its own. A dependency is another matter: it is installed from a lock file.
- **A builder writes only in its unit's folders**: never in `docs/architecture/`, never in
  a unit's acceptance tests, and in the files that belong to no unit only as the outline's
  section 8 allows.
- **No test or trial leaves a crash report.** Nothing an agent runs makes the operating
  system write a crash report: no abort, no fatal error of an interpreter, and no signal
  that the system records as a crash, such as a fault of memory. Such a report is written into the owner's own folder of logs,
  outside the repository, where no agent may clean up after itself. A test of what the
  program does when a child process dies ends the child with the signal that asks it to
  stop or the one that kills it, neither of which leaves a report.
- **One reason for each commit**, as for the documents.
- **Pushing, pull requests and merging.** No builder, test writer, reviewer, scout or gate
  runner pushes, opens a pull request or merges. The lead joins units on a stage's branch,
  which stays on this machine. It pushes a branch and opens a pull request only when the
  owner says so, and merging a pull request is the owner's.
- **The owner's recordings.** No recording of the owner's voice is given to a hosted
  model. An agent runs the program's own scorer on the file and reads the numbers. A trace
  of handwriting is a list of points, and an agent may read it. No recording goes into
  git, and no trace of anyone's handwriting does either. The repository is the same
  whoever uses the program, and a hand is formed by practising in the program, so a trace
  kept from before that practice would stand for nobody. A test of the writing pad uses
  traces made from the reference strokes. The owner's decisions.
- **The thread between sessions** is kept in files under
  `~/code/agenttmp/chineasier-build/`, outside the repository (the outline's section 11).
  No rule and no decision has its home there.

## Everything else

- No application code, scaffolding or feasibility tests until the owner says the
  architecture is accepted.
- Nothing is pushed and no pull request is opened without the owner's say.
- Nothing may depend on a hosted service: the program is fully local.
