# `F.6` The map at full size

1. **The whole sheet of 60,000 tiles is drawn as plain squares at a steady 60 frames a second.**
   - by hand: the owner has to slide and pinch the sheet with two fingers and say whether
     it stuttered. Result: `harness/F.6/s001.json`
2. **About 1,600 tiles are drawn with their characters at a steady 60 frames a second.**
   - by hand: the owner has to slide and pinch the sheet with two fingers and say whether
     it stuttered. Result: `harness/F.6/s002.json`
3. **The largest texture the web view allows holds the atlas of characters.**
   - by hand: it is measured in the window's own web view with the machine at rest, which
     a run of the gate beside other work is not. Result: `harness/F.6/s003.json`
4. **A lost context comes back after sleep.**
   - by hand: the owner has to wake the machine from the harness's sleep and say whether
     the sheet was there when the screen came back. Result: `harness/F.6/s004.json`
5. **The reply that holds every tile arrives without a visible wait.**
   - by hand: it is measured in the window's own web view with the machine at rest, which
     a run of the gate beside other work is not. Result: `harness/F.6/s005.json`
6. **The reckoning gives each result from a session's log.** For each of statements 1 to 5 and 9, a
   made-up session that should hold and one that should fail give those verdicts, with the numbers the
   statement names, in a file of the right name and form, in the folder the test names, which is outside
   the tree. A session marked as scripted gives no result file.
   - test
7. **The harness is built with the network unused, and its made-up sheet is the one this brief describes.**
   - test, slow
8. **The harness keeps no log and no installed package in git.**
   - test, passes on empty code: an empty folder holds neither
9. **Characters hold steady while the sheet moves, and nothing blinks where a level begins.**
   - by hand: the owner has to watch the sheet held still just under and just over each size at which something changes, and drifting, and say by Y or N after each whether the characters flickered or changed their look and whether a tile's character was missing. Result: `harness/F.6/s009.json`
