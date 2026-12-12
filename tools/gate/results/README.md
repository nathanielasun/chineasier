# The results of the slow part of the gate

`python3 tools/gate --slow` runs the slow tests, which take minutes or hours, and writes
each one's result here: the result of statement 4 of unit `02.14` is
`tools/gate/results/02.14/s004.json`, a JSON file with the fields that
`acceptance/README.md` sets out. The quick part of the gate reads the file as the result
of the check, and until it is here reports the check as owed
(`docs/orchestration/README.md`, sections 4 and 6).

The lead starts the slow part, and commits what it writes. No builder writes here.
