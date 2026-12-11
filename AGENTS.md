# Rules for changing this repository

These apply to every author, person or model.

## The architecture documents (`docs/architecture/`)

1. **`main` holds the accepted text.** Never commit to `main` directly. A file counts as
   accepted only when its text is on `main`.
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
6. **Records are left as they are.** `final-consistency-check.md`,
   `01-07-consistency-check.md`, `archived-checks/` and `history-before-git.md` are not
   edited. A new check is a branch and its description, not a new file in this folder.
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

## Everything else

- No application code, scaffolding or feasibility tests until the owner says the
  architecture is accepted.
- Nothing is pushed and no pull request is opened without the owner's say.
- Nothing may depend on a hosted service: the program is fully local.
