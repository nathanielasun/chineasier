# `F.1` The trackpad

1. **The private framework reports a steady, usable pressure while a finger moves lightly.**
   - by hand: the owner has to hold the trackpad and draw thirty strokes at each of three forces. Result: `harness/F.1/s001.json`
2. **A value for `force_full` is found from the owner's own firm strokes.**
   - by hand: the owner has to hold the trackpad and draw the firm strokes. Result: `harness/F.1/s002.json`
3. **The documented path gives no pressure below a click.**
   - by hand: the owner has to hold the trackpad, draw strokes and make ten clicks. Result: `harness/F.1/s003.json`
4. **Both paths, logged side by side, agree, and a contact is matched to the pen by position.**
   - by hand: the owner has to hold the trackpad so that both paths see the same strokes. Result: `harness/F.1/s004.json`
5. **A resting palm does not change the pressure reported for the writing finger.**
   - by hand: the owner has to hold the trackpad and rest a palm on it. Result: `harness/F.1/s005.json`
6. **Touches reach the native view while the cursor is parked, frozen and hidden.**
   - by hand: the owner has to hold the trackpad, switch applications and say whether the pointer was seen. Result: `harness/F.1/s006.json`
7. **The trackpad delivers points fast enough to keep small hooks, and at a steady rate.**
   - by hand: the owner has to hold the trackpad and draw strokes and hooks. Result: `harness/F.1/s007.json`
8. **Ink through a channel to a canvas keeps up with the finger.**
   - by hand: the owner has to hold the trackpad and say whether the ink lagged behind the finger. Result: `harness/F.1/s008.json`
9. **A tap of Shift is reported cleanly to the web view, and the pad's keys sound no alert.**
   - by hand: the owner has to press the keys with the pad held, change the keyboard layout and listen for the system's alert. Result: `harness/F.1/s009.json`
10. **Touches at the corners and edges arrive as touches, and not as resting.**
   - by hand: the owner has to hold the trackpad and touch its corners and edges without looking. Result: `harness/F.1/s010.json`
11. **Choosing a place on the ring is quick and accurate.**
   - by hand: the owner has to hold the trackpad and choose places by touch without looking at the hand. Result: `harness/F.1/s011.json`
12. **One word is chosen by touch in a paragraph of 150 characters.**
   - by hand: the owner has to hold the trackpad and choose words by touch without looking at the hand. Result: `harness/F.1/s012.json`
13. **A tile of the map is chosen by touch.**
   - by hand: the owner has to hold the trackpad and choose tiles by touch without looking at the hand. Result: `harness/F.1/s013.json`
14. **Scrolling and pinching still arrive while the cursor is frozen.**
   - by hand: the owner has to slide two fingers and pinch on the trackpad. Result: `harness/F.1/s014.json`
15. **The trackpad is held through a whole loop.**
   - by hand: the owner has to hold the trackpad for ten minutes and say whether the pointer was seen. Result: `harness/F.1/s015.json`
16. **The window is moved and resized from the keyboard while the pad is held.**
   - by hand: the owner has to hold the trackpad, touch after each change and say whether the pointer flashed. Result: `harness/F.1/s016.json`
17. **After sleep the pad is taken again and touches arrive.**
   - by hand: the owner has to put the machine to sleep, wake it and touch the trackpad. Result: `harness/F.1/s017.json`
18. **The cursor comes back after the application is killed.**
   - by hand: the owner has to move a finger on the trackpad after each kill and say whether the pointer was seen. Result: `harness/F.1/s018.json`
19. **The reckoning gives each result from a session's log.** A part done again from its beginning is read from its last `start` mark (part 18 whole); `note` and `rawscan` lines are left out; a session whose `build.json` says it is a rehearsal gets its eighteen lines and no file.
   - test
20. **The harness is built with the network unused, and its self-check never reaches the cursor.** The self-check names one lock for every copy of the repository, outside the copy it runs from, and the three `--plan` starts that carry `--rehearse` print `rehearsal`, or `refused` with either other flag.
   - test, slow
21. **The harness keeps no trace of a hand in git.**
   - test, passes on empty code: an empty folder holds no log either
22. **A rehearsal goes through every part of a session without a hand and without the cursor.** The harness, built as for statement 20, started with `--rehearse` and the trap variable set, again after each end by a planned kill and at most five times in all, ends the last start with 0, never with 87, and the reckoning on its session prints `holds` or `fails`, never `none`, for each of the statements 1 to 18, and writes no file.
   - test, slow
