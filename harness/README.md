# Harnesses

A statement that no test can try, because the owner has to hold the trackpad, listen or
speak, is checked by hand. What is built for such a statement is its harness: code that
lets the owner make the check, and that writes the result to a file in the repository, as
numbers and verdicts, with the commit it was made on (`docs/orchestration/README.md`,
section 4).

Each unit with such a statement has a folder here of its unit's name, such as
`harness/03.2/`. The folder holds the harness and the file of its result, under the name
that the unit's list of statements gives it. The result is a JSON file with the fields
that `acceptance/README.md` sets out.

The program does not depend on a harness, and no recording of a voice or trace of a hand
is kept here: they stay out of git, as `AGENTS.md` has it, and `harness/.gitignore` names
the files of a log or a trace that git is told to ignore here.
