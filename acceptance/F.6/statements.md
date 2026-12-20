# `F.6` The map at full size

1. **The 60,000 plates of the largest sheet are drawn at a steady 60 frames a second, far out and through a pinch to the nearest view.** Reworded.
   - by hand: the owner has to slide and pinch the sheet with two fingers, on mains power with
     Low Power Mode off, and say whether it stuttered. Result: `harness/F.6/s001.json`
2. **At the size that puts the most characters on the stage, every tile whose block touches the stage is drawn with its characters and stitches, at a steady 60 frames a second.** Reworded.
   - by hand: the owner has to slide the sheet with two fingers, on mains power with Low Power
     Mode off, and say whether it stuttered. Result: `harness/F.6/s002.json`
   - its note says that `most_wide_need` and `most_wide_chars_need` are what the stage itself touches with
     the sheet's middle at its centre, and that file 08 section 4.7's 3,708 and 7,976 are the most over the
     trial's slide, counted with a margin; it does not call them the same view (statement 6 holds it to that)
3. **The atlas of one channel, drawn once from the bundled face, fits the largest texture the web view allows, takes the pages and the memory that file 08 section 4.15 works out, and the web view makes its mipmaps.** Reworded.
   - by hand: it is measured in the window's own web view with the machine at rest, which a run
     of the gate beside other work is not. Result: `harness/F.6/s003.json`
4. **A lost context comes back after sleep.** Kept.
   - by hand: the owner has to wake the machine from the harness's sleep and say whether the
     sheet was there when the screen came back. Result: `harness/F.6/s004.json`
5. **The reply that holds every tile and thread of the largest sheet, in the shape of file 08 section 3.2, arrives without a visible wait.** Reworded.
   - by hand: it is measured in the window's own web view with the machine at rest, which a run
     of the gate beside other work is not. Result: `harness/F.6/s005.json`
6. **The reckoning gives each result from a session's log.** Reworded: it covers statements 1 to 5, 9, 11, 12 and 16, and 5b adds 13 to 15.
   - test
7. **The harness is built with the network unused, and writes its sheets with no window.** Reworded.
   - test, slow
8. **The harness keeps no log, no installed package and no face in git.** Reworded.
   - test, passes on empty code: an empty folder holds none of them
9. **Nothing blinks and nothing comes late: while the sheet only slides nothing on it changes and nothing is made again, and through a pinch every strength fades.** Reworded.
   - by hand: the owner's eye has to watch the sheet slide and pinch, with the strengths
     logged as file 08 section 8 step 3 has them and the pixels read back. Result: `harness/F.6/s009.json`
10. **The made-up sheets are placed by file 08 sections 4.3 and 4.4 and threaded by section 4.18.** New.
   - test, slow
   - check (i), as the repair of round 5a words it: the stage's counts on `mid` are the most over the trial's
     slide (240 positions, the sheet's middle at x = (2t - 1) x reach x 0.8, y = sin(9t) x reach x 0.3 units,
     the stage widened by `1 + 16/p` units, strict inequalities): 3,708 tiles and 7,976 characters at 7 px, 2,860
     and 6,156 at 8 px, 544 tiles at 20 px, each within two per cent; `mid`'s stitches are held by check (g)
     alone and not to 376; `full` reaches 525 units within two per cent, or five where `settings.pool` is widened
11. **The scene's batches take a shader of our own, which rounds a plate's corners and works a strength out from `p`.** New.
   - by hand: it is measured in the window's own web view with the machine at rest, which a run
     of the gate beside other work is not. Result: `harness/F.6/s011.json`
12. **The owner reads the bundled face, pale characters included, and sets `read_px`, the height of a character and `unmet_ink` by eye.** New.
   - by hand: the owner has to judge by eye what can be read. Result: `harness/F.6/s012.json`
   - its rule gains the `look` line (part `look`, the last of several): its `p` equals the answer `read_px_high`,
     compared as decimals as written with the difference rounded to nine places; absent, it is `s012 no result
     look`, and another `p` fails the statement (statement 6 holds the reckoning to that)
13. **A named tile is found by the finger at the smallest size at which a touch selects a tile.** New. Waits for round 5b, which is not built: no test or part of the sitting yet.
   - by hand: the owner has to touch the named tile twenty times, and round 5b, which draws the
     selection, is not built yet. Result: `harness/F.6/s013.json`
14. **A rest of `family_rest_ms` is right: a finger sliding across the sheet lights nothing, and one that rests is not kept waiting.** New. Waits for round 5b, which is not built: no test or part of the sitting yet.
   - by hand: the owner has to slide and rest a finger, and round 5b, which draws the families, is
     not built yet. Result: `harness/F.6/s014.json`
15. **A family of about a hundred words arrives within `fade_ms` with no frame lost.** New. Waits for round 5b, which is not built: no test or part of the sitting yet.
   - by hand: it is measured in the window's own web view with the machine at rest on mains
     power, and round 5b, which draws the families, is not built yet. Result: `harness/F.6/s015.json`
16. **Marks that half give way to a neighbour do not read as clutter at the furthest view of a sheet of 13,000 tiles.** New.
   - by hand: the owner has to look at the marks and say whether they read as clutter. Result: `harness/F.6/s016.json`
17. **A scripted run goes through every part with no hand and never calls on the cursor.** New. Waits for round 5b, which is not built: its test is a slow one that round 5b's builder will need, and none is written before that code.
   - by hand: no test can be written before round 5b's code, which holds the trap that the run
     goes under, so the lead reads the scripted run's folder when 5b is built. Result: `harness/F.6/s017.json`
