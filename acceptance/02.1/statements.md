# `02.1` Profile store

1. **Create, duplicate, export and import.** A profile is created, copied under a new ID,
   written to one file and read back from it, and a dialog that the learner leaves with no
   choice changes nothing.
   - test
2. **An exported and re-imported profile replays** to identical derived state.
   - test, waits for `02.3`
3. **Every attempt row in a duplicate or an export has its capture.**
   - test
4. **An import file that names a path outside its folder**, or holds a database newer than
   the program, is refused and nothing is unpacked.
   - test
5. **So is one that lacks the capture of an attempt** whose `capture_path` is not null.
   - test
6. **One that holds an attempt with no capture and a capture that no attempt names is taken.**
   - test
7. **So is an export of a profile with a voice check**, made without the captures that no
   attempt names.
   - test
8. **A capture with no row is left where it is and read by nothing.** `learner captures`,
   one of the tools that study raw captures, counts it.
   - test
9. **A guest folder left behind is removed at start.**
   - test
10. **A duplicate stopped after its database is copied and before its captures are** is in
    no list of profiles, and its folder is gone after the next start.
   - test
11. **A failed migration leaves the original intact.**
   - test
