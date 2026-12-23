# Feasibility test 1: the trackpad

> **The sittings of this test are over.** Four were sat, and the results are the files named
> `sNNN.json` in this folder. Statements 1 to 18 were decided by the first two sittings, on
> commits `f819e81` and `fe41af3`. Their logs are no longer on the machine they were sat on, so
> those results stand as they were reckoned and cannot be reckoned again. `s023.json` is the
> result of the fourth sitting, on commit `3dc636b`: it has replaced the third's, which the last
> paragraph of this sheet still speaks of as standing until then. The text below is kept as it was
> written for the sittings, except where the section on a rehearsal says what a rehearsal shows
> on the screen today. The tests and the gate's runs that the text speaks of are no longer
> made: the tests stand at commit `53c0ef2` (the outline, `docs/orchestration/README.md`,
> section 4).

This folder holds a small application that lets you check, with your own hand on the
trackpad, whether the program can read the trackpad as a writing surface. While you work
in it, the pointer is frozen in the middle of its window and hidden, and the trackpad is
read finger by finger. The application writes down everything it receives; afterwards one
command turns that record into results, one file for each thing checked.

The session takes about an hour and a quarter, and you can stop after any part and go on
another day. The page leads you through every part in plain words and is worked by keys
alone, since the pointer is frozen for most of it.

## Before you start anything

- **Save and close what you cannot lose.** The last step of the way out below logs you out
  of the machine, which closes every application.
- **Keep the terminal that starts the harness open, behind its window.** It is one step of
  the way out, and after one part the harness asks you a question there.
- **Add two keyboards now**, in System Settings, Keyboard, Text Input, Edit: a second layout,
  either Dvorak or French, and the Chinese pinyin input source. Part 9 asks you to switch to
  each.
- **Turn the sound up.** Part 9 asks whether the machine sounds its alert.
- **Run on mains power**, not on the battery.
- **Start nothing else of the build meanwhile**: no build, no test, no other copy of the
  harness. A second start of the harness while a session runs ends at once by itself, from
  this copy of the repository or from any other: the session holds one lock for all of them,
  the file `~/Library/Caches/f1-harness-lock/session.lock`, outside every copy.

## The way out

When the pad is held, the pointer is frozen and hidden. The page shows the first four steps
at the top of every screen. If one step does not give you the pointer back, take the next.
What is said here of the keys of macOS comes from Apple's own pages, except where a step
says that it does not; none of it was tried on this machine.

1. Press **Escape**. The harness lets go of the pad and gives the pointer back, at every
   press.
2. **Wait 60 seconds** without touching the trackpad or pressing a key: the harness lets go
   by itself.
3. While the harness's window is still in front, press **Option-Shift-Command-Escape**.
   Apple's page says that this quits the application in front at once. Apple says to press
   it; some other pages say to hold it for about three seconds, so press it and hold it that
   long.
4. Press **Command-Tab** to the terminal that started the harness (the harness lets go when
   its window is no longer in front), and press **Control-C** there. Apple's guide to the
   Terminal says that Control-C ends most commands that run in it, and it ends the harness,
   which gives the pointer back before it ends. The terminal's window must have the
   keyboard.
5. Press **Option-Command-Escape**: Apple's page says that this opens the Force Quit window.
   Apple's page goes on with the pointer; that the **arrow keys** choose f1-harness in its
   list and that **Return** then forces it to quit comes only from other pages, and whether
   it asks you to confirm, and by which key, is not known.
6. In a terminal where `F1_CURSOR_TRAP` is `1` (the trap, a variable that the build's checks set
   so that nothing they start can touch the pointer), the command of this step ends with status 87
   and gives nothing back, since in this harness the trap ends every process at its one function on
   the pointer, this command among them. So unset the variable first, with
   `unset F1_CURSOR_TRAP`.
   In the terminal, from the top folder of the repository, run the short command that
   attaches and shows the pointer and ends:

       harness/F.1/app/target/debug/f1-restore

7. Press **Option-Shift-Command-Q**. Apple's page says that this logs you out at once,
   without asking, which closes every application. Shift-Command-Q logs you out as well,
   but asks you to confirm first; that Return confirms it is not on Apple's page.
8. Hold the **power button** until the machine turns off.

An external mouse does not help: the pointer is detached from every pointing device at once.

A watcher runs beside the harness the whole time. If the harness ends while it holds the
pointer, or stops answering, the watcher checks whether the pointer moves and, if it does
not, gives it back itself. It prints what it does in the terminal.

## Build the harness

From the top folder of the repository, in the terminal:

    cargo build --locked --offline --manifest-path harness/F.1/app/Cargo.toml

This builds the application and the two small commands beside it (the watcher and
`f1-restore`) without the network. It takes a minute the first time.

Then, to see that it starts on this machine, run its self-check. It opens nothing you can
see, does not touch the pointer, and ends by itself within a few seconds:

    harness/F.1/app/target/debug/f1-harness --self-check

It prints what it found: the window, the view that reads the trackpad, the trackpad's
devices and their sizes, and the line `self-check: done`.

## A rehearsal: the harness plays the session to itself

The harness can play the whole session to itself, without your hand and without touching the
pointer: every part, in the session's order, with made-up touches, keys and answers. It is how
the session's own path was tried before your sitting, and you need not run it. From the top
folder of the repository:

    harness/F.1/app/target/debug/f1-harness --rehearse

There is no window to watch. For about two minutes, all that the rehearsal shows is a square of
24 points at the lower left of the screen: the corner of its window, which floats above the
windows you work in while the rest of it lies off the screen. Where the Dock is shown, a strip of
the window also lies in the Dock's band. The square takes no key, and you can leave it alone and
go on working; a click on it can make the harness the application in front, until you click
elsewhere. Nothing in the rehearsal holds the pad, hides the pointer or puts the machine to sleep.
As in your session, part 18 ends the harness on purpose, twice: each time the square goes, run
the same command again, and the rehearsal goes on where it stood, answering the watcher's
question by itself. After the third start it ends by itself, and the square goes.

Its record is in `data/harness/F.1/rehearsal-1/`, apart from your session's. The lead runs the
reckoning now. The command stays here as the record of how the first two sittings were
reckoned; to see the lines the results would give, it was:

    python3 harness/F.1/reckon.py data/harness/F.1/rehearsal-1 data/harness/F.1/rehearsal-1-results

It prints its nineteen lines and writes no file, since a rehearsal gives no result. Three of them
say `fails` by design: the rehearsal shortens part 15's ten minutes; it plays part 17's sleep,
which lasts no time, while the rule asks for at least a second asleep; and its watcher reads no
pointer after part 18's kills. To rehearse again from the beginning, give another name, as
`--rehearse --session rehearsal-2`. A folder holds one kind of session: a rehearsal is refused
in your session's folder, and your session in a rehearsal's. A folder keeps its parts too: a
start in it whose `--parts` differ from those it was begun with, or that gives none where it
was begun with a list, or a list where it was begun with none, is refused.

## Start the session

    harness/F.1/app/target/debug/f1-harness --hold-the-pointer

A window opens. The keys it uses:

- **T** holds the pad: the pointer jumps to the middle of the window, freezes and vanishes.
  Nothing else holds it. Press T once and let go: the pad is then held. Holding T down does
  nothing more.
- **Escape** lets the pad go, always, and gives the pointer back at every press, even when
  the pad is not held.
- **Return** goes on; **Y** and **N** answer the page's questions; **1** and **2** choose
  where the page offers a choice.
- **V**, while the pad is held in parts 6, 15 and 16, notes that you saw the pointer, at the
  moment you see it. It costs nothing, and the foot of the screen names it in those parts.
- **P** passes the wait on the screen, when the page waits for something that does not
  come: a stroke that is not taken, a key or a window that does not answer, a question you
  would rather not answer. The foot of the screen shows it whenever a wait can be passed,
  and, in a part, says what the pass costs there. What is left of that step is left out, and the part
  goes on with its next step. The record notes the pass, and the things checked from that
  part then give no verdict: the reckoning prints `none` for them, naming the part and the
  wait you passed, and the lead reads from the record what the part did give. Only where
  the foot of the screen asks you to press Return does P cost nothing: there it goes on as
  Return does, and the foot says so. No part uses P for anything else. To do the part again
  in place of passing, close the harness with Command-Q and start it again, as the foot of
  the screen says: the next start begins the part again (see "Stopping and going on"
  below).

Every start begins with a **trial of five seconds**: press T once and let go, touch the trackpad once near
its lower left corner, and the pointer comes back by itself. A touch in the first second after
the screen asks for it is not judged, so read the screen before you touch. It shows that freezing and
giving back the pointer work before any part relies on them. The page then asks two
questions apart: whether the pointer vanished, and whether it came back. If it did not come
back, the page begins no part, the harness no longer holds the pad, and the page shows the
keys that close the harness. Once it has closed, the watcher watches the pointer for ten
seconds and gives it back itself if it does not move, as after any end; the next start asks
you one question about it in the terminal. If you pass the trial's wait with P, the trial is
not made, and no part begins in that start either: the pad was never held and the pointer
never taken, and the harness will not hold the pad until it is closed. Close it with
Command-Q and start it again with the same command; the next start begins with the trial.

## Stopping and going on

You can stop after any part: press Command-Q to close the window. Start again with the same
command; after the trial, the page goes on with the first part not yet done. A part left in
the middle, by Command-Q or by any other end, is done again from its beginning, and only
that last attempt is read: a wait passed in an attempt that you left is not counted. Part 18
is the one exception. A run of it whose kill was made is not made again: the next start
takes the part up at the run that was not made, from that run's beginning. And part 18 is
read whole, so a wait passed in it counts whatever came after. Once a part has come to its
end, it is done, and no later start offers it again, even where a wait was passed in it. A part 9 left during its second or third round is begun again with the keyboard
still on the other layout: if the keyboard is not your usual one, switch it back before you
go on, as part 9's first screen says.

For a second, separate session, add a name: `--hold-the-pointer --session session-2`. The
first session's name is `session-1`. The second sitting has a section of its own below.

## The parts

The parts come in this order. The times are rough.

| Part | What it asks | Minutes |
|---|---|---|
| 1 | Ninety strokes: thirty light, as a brush that barely touches; thirty as you write; thirty firm. Slow and fast in turn. | 8 |
| 3 | Ten clicks of the trackpad. | 1 |
| 5 | Four blocks of ten strokes with the heel of your hand resting on the trackpad and lifted, in turn; then a slow stroke while you set it down and lift it five times. The finger always goes down first. | 5 |
| 18 | The harness kills itself twice, once while you hold the pad without touching and once while you draw. Each time, move a finger on the trackpad for ten seconds after the window vanishes and watch for the pointer; then start the harness again with the same command and answer its question in the terminal. | 4 |
| 6 | Draw for thirty seconds; switch to another application and back with Command-Tab, moving the pointer there; draw for thirty seconds more. | 3 |
| 7 | Twenty short strokes ending in a small hook. | 2 |
| 8 | Write freely for thirty seconds and watch whether the ink keeps up with your finger. | 1 |
| 9 | The alert sounds once; then taps of each Shift and a few keys, under your usual keyboard, under Dvorak or French, and under pinyin; Escape last. | 7 |
| 10 | Touches at each corner and edge of the trackpad, found by feel against its rim, then a little inward. | 6 |
| 11 | Choose a marked place on a ring of eight by touching the trackpad and sliding until the light is on the mark: in a small window, at full screen, then on two rows. | 6 |
| 12 | Choose a marked word in a paragraph of Chinese characters the same way, in a small window and at full screen. | 5 |
| 13 | Choose a marked tile in a grid the same way, at four sizes. | 8 |
| 14 | Five slides with two fingers and five pinches. | 2 |
| 15 | Ten minutes holding the pad, answering in turn a place, a character, a key and a short wait. | 11 |
| 16 | Keys of the harness move the window, change its size, and send it to full screen and back while you hold the pad; touch after each. | 3 |
| 17 | A key of the harness puts the machine to sleep; wait a full minute in the dark, wake it, move a finger for ten seconds, and take the pad again. | 4 |
| 19 | The brush: write eight example characters and then anything you like, and see the ink drawn as a brush whose width comes from how firmly you press; keys change its weight and its ends. | 5 |

In every part where you choose something, look at the screen and never at your hand.

## The second sitting: eight parts again

The first sitting showed faults of the harness in eight parts, and they were mended. The
second sitting is those eight parts alone: 3, 5, 11, 12, 13, 15, 16 and 17, about three
quarters of an hour. Build the harness again first (the command in "Build the harness"), then
start it from the top folder of the repository:

    harness/F.1/app/target/debug/f1-harness --hold-the-pointer --session session-2 --parts 3,5,11,12,13,15,16,17

The trial comes first, as at every start. Then the page runs those eight parts, in the order
of the table above, and ends. A session of chosen parts has no part 18: the harness never
kills itself in it, and a list of parts with 18 in it is refused. To stop and go on another
time, start it again with exactly the same command, `--parts` and its list included, as it
was written: the page goes on with the first of the eight parts not yet done. A session keeps
its parts: a start of `session-2` with another list, the same parts in another order, or no
`--parts` at all is refused and starts nothing.

Four things, plainly:

- **Press T once.** Press it and let go: the pad is then held. Do not hold it down.
- **In the choices, keep the finger down and slide.** Touch the pad, keep the finger on it,
  slide until the light is on the mark, and only then lift.
- **In part 5, the finger first, and the heel of your hand on the pad's surface.** Put the
  finger down and start to draw; then rest the heel of your hand on the trackpad's own
  surface, on its lower part, not on the case beside it.
- **In part 17, wait a full minute in the dark.** After S, the screen goes dark. Wait until it
  has been dark for a full minute, pressing nothing and touching nothing, and only then wake
  the machine.

What is new in each part:

- **Part 3, ten clicks.** The page counts each click when you let go of it (`3 of 10 clicks
  counted`), and the part ends at the tenth release. In the first sitting it counted none, for
  a fault of the harness that is mended. Click until ten are counted; the screen no longer
  sends you to P.
- **Part 5, a resting palm.** The finger goes down first and starts to draw; then the heel of
  your hand rests on the trackpad's surface, on its lower part, and stays there while the
  finger draws. In the first sitting the palm came down first, or never touched the
  surface. In the slow stroke the finger keeps drawing while you set the heel of your hand
  down on the surface and lift it, five times; the page counts each time. The count rises only
  while the finger is moving. Cross the pad in about three to four seconds, and begin a new
  stroke when you reach the edge.
- **Parts 11, 12 and 13, choosing by touch.** The screen has the trackpad's shape. For every
  choice: touch the pad and keep the finger down; a light shows where the finger is; slide
  until the light is on the mark; then lift. The first touch need not be on the mark. In
  the first sitting every choice was a quick tap. After the lift, the place chosen stays lit
  beside the mark for a moment. A finger already down when a mark appears, or set down in the
  first third of a second after, makes no choice and gets no light; while it stays down, the
  line under the screen's pad says "Too soon. Lift and touch again." Lift, and touch again.
- **Part 15, ten minutes held.** The question about the pointer now comes while the pad is
  still held, before the pointer is given back: "While the pad was held, before this question
  appeared, did you see the pointer?" Answer it with Y or N as soon as it appears: the pad is
  still held, and a minute with no touch and no key gives the pointer back by itself. Throughout
  the part, press V whenever you see the pointer.
- **Part 16, the window moved.** The same question comes after each of the four changes (the
  move, the size, full screen in, full screen out), before the next, while the pad is held.
  Answer each as soon as it appears, as in part 15. Press V whenever you see the pointer.
  After the window leaves full screen, the harness now sets its usual size again and gives
  the page the keyboard back. That was mended without your hand, so this part's record is
  what says whether it works.
- **Part 17, sleep.** Press S once and let go: the screen goes dark. Wait until it has been dark
  for a full minute, and press nothing and touch nothing before. In the first sitting the
  machine was woken two seconds after the screen went dark, before it had slept. Then wake it,
  log in if it asks, and come back to the harness's window.

When the eight parts were done, the results came as for the first sitting, from the second
sitting's folder. The lead runs the reckoning now. The command stays as the record of how the
second sitting was reckoned:

    python3 harness/F.1/reckon.py data/harness/F.1/session-2 data/harness/F.1/session-2-results

Eleven of its eighteen lines say `none: no part N in the session`: those of statements 1 to 4,
6 to 10, 14 and 18, whose parts are not in this sitting. Statement 3 is among them, since it
reads part 1 as well as part 3; the lead reads part 3's clicks from the record. The other seven
lines are those of the parts you sat.

## The third sitting: the brush, part 19 alone

The third sitting is part 19 alone, and takes about five minutes. The ink is drawn as a brush
whose width comes from how firmly you press, thinned a little where the stroke is fast, and you
see it as you write eight example characters and then anything you like.

- **Plug in the power adapter** before you start: the machine runs on mains power, not on the
  battery.
- **Sit as you write**: at a table, the trackpad in front of you. Sit and hold your hand as you
  did in the earlier sittings, with the heel of your hand off the trackpad; if no ink comes,
  lift the whole hand and touch again.
- **Build the harness again first**, with the command in "Build the harness" above.

Then start it from the top folder of the repository, with this one command as it stands:

    harness/F.1/app/target/debug/f1-harness --hold-the-pointer --session session-3 --parts 19

The trial comes first, as at every start. Then press T once and let go: the pad is held. A
character stands above the stage; write it with your finger. While it stands, these keys change
how the same writing is drawn, and the strokes after it:

- <kbd>1</kbd>, <kbd>2</kbd> and <kbd>3</kbd>: the brush's weight, 0.8 to 2.9 mm, 1.1 to 3.8 mm
  (the start) and 1.4 to 5.0 mm wide on the trackpad.
- <kbd>E</kbd>: the strokes' ends, thinning as the finger lifts (the start), or full to the end.
- <kbd>Space</kbd>: clears the stage, to write the character again.
- <kbd>Return</kbd>: goes on to the next character. After the eighth, a ninth step asks you to
  write anything you like, and Return ends it too.

Write each character whole. Press <kbd>Return</kbd> while the writing is still on the stage.
On the free page, write a good deal.

The foot of the screen shows the weight and the ends that stand. Try each, and go on from each
character with the weight and the ends that look right to you: the record keeps them. Three
questions follow, with the pad still held: whether the ink trailed behind your finger, whether
this is how the brush should look, and whether you saw the pointer. Answer each with Y or N.

When the page says that the session is complete, close the window with Command-Q. The harness
then prints the session folder's full path as its last line in the terminal. Make no folder and
run nothing else: tell the lead that the part is done, with that path, and the lead copies the
session's folder out of the repository and reckons it.

## The fourth sitting: the brush again, its width from nearly nothing

The fourth sitting is part 19 alone again, and takes about five minutes. Since the third
sitting the brush's width follows how firmly you press from nearly nothing: the lightest touch
draws a hair, 0.15 mm on the trackpad, and the weight is now the width the brush reaches when you
press firmly.

- **Plug in the power adapter** before you start: the machine runs on mains power, not on the
  battery.
- **Sit as you write**: at a table, the trackpad in front of you.
- **Build the harness again first**, with the command in "Build the harness" above.

What is new is one key: <kbd>F</kbd> steps the force taken as full through 120, 200 and 320.
That is how firmly you press for the brush to reach the weight's full width: 120 at the start,
for a lighter hand, and 200 and 320 for a firmer one. Like the other keys, it draws the writing
on the stage again and holds for the strokes after it, and the foot of the screen shows it,
after `Full at`, beside the weight and the ends. If your ordinary strokes look too thin or too
thick, press <kbd>F</kbd>: the foot shows the force taken as full.

The keys of the part, while a character stands:

- <kbd>1</kbd>, <kbd>2</kbd> and <kbd>3</kbd>: the brush's weight, up to 2.9 mm, up to 3.8 mm
  (the start) and up to 5.0 mm wide on the trackpad.
- <kbd>E</kbd>: the strokes' ends, thinning as the finger lifts (the start), or full to the end.
- <kbd>F</kbd>: the force taken as full, 120 (the start), 200 or 320.
- <kbd>Space</kbd>: clears the stage, to write the character again.
- <kbd>Return</kbd>: goes on to the next character. After the eighth, a ninth step asks you to
  write anything you like, and Return ends it too.

Write each character whole. Press <kbd>Return</kbd> while the writing is still on the stage.
On the free page, write a good deal. Sit and hold your hand as you did in the earlier sittings,
with the heel of your hand off the trackpad; if no ink comes, lift the whole hand and touch
again.

Then start it from the top folder of the repository, with this one command as it stands:

    harness/F.1/app/target/debug/f1-harness --hold-the-pointer --session session-4 --parts 19

The trial comes first, as at every start. Then press T once and let go: the pad is held. Try
each key, and go on from each character with the weight, the ends and the force taken as full
that look right to you: the record keeps them. Three questions follow, with the pad still held:
whether the ink trailed behind your finger, whether this is how the brush should look, and
whether you saw the pointer. Answer each with Y or N.

When the page says that the session is complete, close the window with Command-Q. The harness
then prints the session folder's full path as its last line in the terminal. Make no folder and
run nothing else: tell the lead that the part is done, with that path, and the lead copies the
session's folder out of the repository and reckons it.

## The results

The lead runs the reckoning now. The command stays here as the record of how the first
sitting was reckoned, once the session was complete and its window closed, from the top folder
of the repository:

    python3 harness/F.1/reckon.py data/harness/F.1/session-1 data/harness/F.1/session-1-results

It prints one line for each of the nineteen things checked, `holds`, `fails`, or `none` with
the reason: a part not done, a part left in its middle, a part with a wait passed by P, or
an answer missing. A `none` writes no file. The results are the files
`data/harness/F.1/session-1-results/s001.json` to `s018.json` and `s023.json`; the record of the session
itself is in `data/harness/F.1/session-1/`. Git ignores both folders: the record holds the
traces of your hand and stays on this machine. Tell the lead that the session is done; the
lead reads the results and decides what goes into the repository.

The results folder given to the reckoning is never `harness/F.1/` itself, which holds the results
of several sittings and from which the reckoning, before it writes, would remove every result of
statements 1 to 18 and 23; the lead copies a result over from the folder of a reckoning.

## If something is not as described

- **The start says that another session is running.** One lock serves every copy of the
  repository on this machine, and only a running process holds it. Each of these does: a
  harness left open, started from this copy of the repository or from any other; a
  rehearsal; a test of the harness that is running anywhere on this machine, such as the
  build's checks, which make whole rehearsals; and the watcher, for some seconds after the
  harness ends, and for about half a minute where it watches the pointer. Close a harness
  left open, or wait until the rehearsal or the test has ended, or, for the watcher, wait
  half a minute; then start again. The self-check prints the lock's state on its line
  `lock:`.
- **The page says that write mode was refused.** It says why. If it says the watcher is not
  running, close the window and start the harness again.
- **A touch or a key is not counted.** Where the page says so, press Return to go on: the
  record keeps the touch as asked for and not arrived, which is what the test measures.
  Anywhere else, or to leave out the rest of a step, press P, though the things checked from
  that part then give no verdict.

## The two sittings

The results of statements 1 to 18 come from two sittings. The first, all eighteen parts on commit `f819e81`,
decides statements 1, 2, 3, 4, 6, 7, 8, 9, 10, 14 and 18. The second, eight parts on commit
`fe41af3`, decides statements 5, 11, 12, 13, 15, 16 and 17. Each result names the commit its
sitting was made on, and both sittings are reckoned by the reckoning of the head, the
`reckon.py` of the branch's latest commit. Nothing between the two commits changed how the
first sitting's eleven were measured, but that the private framework's contacts are now read
in write mode alone, which is what made statement 4 hold.

The second sitting adds to statement 3 its ten `click` lines: the first pressure line of each
click is of stage 1 and value 0, 8 to 22 ms before the mouse-down. It left untried a heavy
palm, or one wholly on the glass, for statement 5, and one long sleep for statement 17.

The third sitting, part 19 alone, decided statement 23 by the rule of round seven: its result
stands in `harness/F.1/s023.json` until the fourth sitting's result replaces it, and the third
sitting's log is not reckoned by a later reckoning, whose rule for statement 23 is another.
