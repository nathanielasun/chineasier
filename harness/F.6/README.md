# The harness of F.6: the map at full size

> **The sittings of this test are over.** Round 5d, the last, was sat on 22 December 2026,
> on the marks in blue. The results are the files named `sNNN.json` in this folder. The harness
> stays as a reference until the map is built (the outline, `docs/orchestration/README.md`,
> section 4), and nothing more of the test is asked of you. After it, by your decision, comes
> round 6: free use of the map, which gives no result. Its section is next. The text after it
> is kept as it was written for the sittings. The tests and the gate's runs that it speaks of
> are no longer made: the tests stand at commit `53c0ef2`.

## Round 6: free use after the test

Round 6 came after the test was finished, by your decision, so that you can try by hand what
file 08 gained from the sitting of round 5d, which no sitting has tried. It is free use only:
nothing is measured, nothing is asked at the end, it gives no result, and it changes no
statement of the test. Use the map for as long as you like.

**What is in**, each as file 08 now has it:

1. **The picked word keeps its threads.** A word you pick lights its families at once and
   keeps them, wherever your finger goes, and no other word lights anything meanwhile.
2. **A light tap picks nothing.** Only a press of the trackpad, down until it clicks, picks a
   word. A light tap only moves the blue line.
3. **A press forgives a slip, and a lift takes nothing back.** If your finger slips onto the
   next word just as you press, the press picks the word it came from. Lifting your finger
   never moves the blue line.
4. **A change of distance goes by a word**: by the picked word where there is one, and with
   none by the word the blue line is round. Where the picked word is off the stage, the view
   glides to it.
5. **Letting go of the picked word**: a press by a touch that began on paper and has reached
   no word.
6. **With no word picked, threads come only to a finger that rests** on a word. They stay
   when you lift, and go when the blue line leaves the word.

**What is not in:**

- **Escape.** In file 08, Escape lets a selection go. Here it gives the pointer back at every
  press, which is the way out, and it is not touched. In its place, for this trial only, the
  key **X** lets the picked word go. That is your decision (Q188), for this trial only: it
  decides nothing for the program or for the text, where Escape lets a selection go.
- Cards, regions, the detail view, the arrow keys, search and attempts: the made-up sheets
  have none of them.
- A view further out than round 5d's free use went. A stretch opens at that furthest view.
- Reduced motion.
- Anything measured.

The press on paper is often not there to make. Paper is a place with no tile, not the line
between two plates, and close in there is often none on the stage, above all on the sheet of
60,000 words. `-`, or a slide to the sheet's edge, finds some. That is why X is there.

### Before you start

- **Save and close what you cannot lose.** The last step of the way out logs you out of the
  machine, as it always has.
- **Keep the terminal that starts the harness open, behind its window.** It is a step of the
  way out.
- "Force Click and haptic feedback" stays on, as for round 5d, and every other setting of the
  trackpad as it is.
- The lead builds the harness for this round in its own copy of the repository. Start it from
  that copy's top folder, as below, and do not build there yourself between the lead's build
  and your session.
- A second start while another session of the harness runs ends at once by itself, an
  agent's scripted run among them. Wait until it has ended, and start again.

### The command

The lead gives you this round's two commands by their whole paths. The harness is started
from the top folder of the copy `.worktrees/F.6`, which lies in the top folder of the
repository:

    cd .worktrees/F.6
    harness/F.6/app/target/release/f6-harness --sitting 6

The way out is as before ("The way out", below). Its sixth step, `f6-restore`, is run from
that same copy's top folder:

    harness/F.6/app/target/release/f6-restore

If the harness ends at once with a sentence that names `F6_CURSOR_TRAP`, run `unset
F6_CURSOR_TRAP` in that terminal and start it again, as for round 5d. Make no folder and run
no reckoning. When the harness has closed, the terminal shows the session's folder as its
last line: tell the lead, and give that line.

### The keys

The keys are read by their place on the keyboard, as an English keyboard marks them:

- **Return** goes on. **Y** and **N** answer the two questions of the trial.
- **T** holds the pad, where a panel asks for it, and nowhere else.
- **S**, on the panel of a stretch, changes the sheet for that stretch, between the sheets of
  13,000 words and of 60,000.
- **N**, on the panel of a stretch, ends the session.
- **Escape** lets the pad go and gives the pointer back, at every press. It also ends the
  stretch, and it is the best way to end one, since a stretch's lines are written as it ends.
- **X** lets the picked word go (above).
- **W**: press it each time a press picks a word you did not mean.
- **=** and **-** bring the sheet nearer and further.

### The session

- **The introduction.** Press Return. The window goes to full screen.
- **The start** (about half a minute). Nothing to do but wait. Then the way out, whole, once
  more: press Return when you have read it. Then the trial of five seconds, as in round 5d:
  press T once, the pointer jumps to the middle of the window, stops and vanishes; touch the
  trackpad once near its lower left corner; after five seconds the pointer comes back by
  itself. Then the two questions, did the pointer vanish and did it come back. If you answer
  that it did not come back, no stretch begins, and the window gives the keys that close the
  harness.
- **The stretches, as many as you like.** A panel says what the hand does, and the band
  beneath the map names the sheet that is next, with that sheet drawn behind the panel. S
  changes it. Press T to hold the pad and use the map. One finger moves the blue line, and
  the trackpad taps as the line comes onto a word. A press picks the word the blue line is
  round, and the picked word turns into a blue plate. Two fingers slide and pinch. The
  stretch ends when the pad is let go: by Escape, by sixty seconds without a touch or a key,
  or by anything else that lets it go. It also ends by itself after five minutes at the
  most. Then the panel comes back, for the next stretch. Each stretch begins with nothing
  picked, the blue line on no word, nothing lit, and the sheet's middle at the middle of the
  stage at its furthest view.
- **The end.** Press N on the panel of a stretch. The window says that the session is done
  and shows its folder. Press Return to close the harness.

## Round 5d's session (done)

What follows, up to "Other ways to start it", is the sheet of round 5d as it was written for
its sitting. Its parts "Before the session", "The way out" and "Installing, building and
starting" are also the ones that round 6's section refers to.

The plans that the harness's form (`SESSION.md`) and its files name were the lead's working
papers for each round and are kept outside the repository. The form and the list of statements
(`harness/F.6/statements.md`) hold every rule that was taken from them, so a citation of a
plan says where a reason was written down and gives no rule to look up.

This is a small application that is not part of the program. It finds out whether the map
that file 08 of the architecture designs can be drawn and used on this laptop as the file
assumes. It draws made-up sheets of the map as design C2 has them: the tiles with their
colours, the characters in the bundled Chinese face, the squares of words, the stitches
between them and the marks of the regions.

Rounds 5a, 5b and 5c, the first three sessions, are done. Their texts stay at the end of this
sheet as their records, under "Round 5c's session (done)", "Round 5b's session (done)" and
"Round 5a's session (done)". The session now is round 5d. It tries three things on the map:

1. picking a word with a click of the trackpad, at the smallest size at which a touch selects
   a word;
2. two ways of marking the word you pick: the blue plate, where the whole tile turns blue with
   its characters in white, and the blue ring, which runs just inside the tile's edge;
3. how the map feels in use, with a tap of the trackpad each time the blue line reaches a new
   word.

A first try at this session, on 22 December, stopped in part 1, since the marks could not be
found: they were a lighter plate and a light blue ring. This is the session with the marks in
blue. It is sat whole, from its beginning.

A press of the trackpad picks the word the blue line is on at the moment you press down, even
if your finger goes on sliding while you hold the press. The blue line now stays on the last
word while your finger crosses empty space, and lifting your finger usually no longer moves it
onto a word you only brushed.

A route, a card and the detail view are not drawn: those come later. The words are made up,
and the pictures of the marks are stand-ins drawn for the design, not the program's own.

For parts of this session the harness holds the trackpad. While it is held, the pointer is
frozen in the middle of the window and hidden, and the trackpad is read finger by finger. While
it is held the trackpad also taps under your finger each time the blue line reaches a new
word: a tap is a small pulse of the trackpad's glass, which you feel and do not see. The way
out, below, gives the pointer back; read it before you build or start anything.

The application measures and writes what it measured into a log, from which the lead works
out the results. The session takes about twelve minutes, in four parts after its start, and
the window says when it needs you.

## Before the session

- **Save and close what you cannot lose.** The last step of the way out below logs you out
  of the machine, which closes every application.
- **Keep the terminal that starts the harness open, behind its window.** It is a step of the
  way out, and the watcher beside the harness writes there.
- The laptop's power adapter is plugged in, so that it runs on mains power and not on its
  battery. On the battery the drawing can be held to thirty frames a second, which says
  nothing of the map.
- Low Power Mode is off: in System Settings, under Battery, Low Power Mode is set to Never.
  macOS can keep it on with the power adapter plugged in too, and it slows the drawing.
- The session is shown on the laptop's own display. Unplug any other display.
- Other applications are closed.
- Nothing of the build is running: no agent at work, no build, no tests. The numbers are
  about what the laptop can do at rest. A second start of the harness while a session runs
  ends at once by itself, from this copy of the repository or from any other: the session
  holds one lock for all of them, the file `~/Library/Caches/f6-harness-lock/session.lock`,
  outside every copy.
- In System Settings, under Trackpad, see that "Force Click and haptic feedback" is on.
  If it is off, turn it on for the session, and tell the lead that it was off. Leave every
  other setting of the trackpad as it is.
- Leave "Tap to click" under Trackpad as it is: the session records whether it is on.

The harness reads, as it starts, whether the laptop is on mains power and whether Low Power
Mode is on, and writes both into the session's log. Where either is not as asked above, or
could not be read, the window says so before anything else. Put it right, close the harness
with Command and Q, and start it again: it reads both only as it starts. You may also press
Return to go on all the same: the results of this round then keep their verdicts, but the
times of the frames and of the taps given beside them may differ from the earlier rounds'.

## The way out

When the trackpad is held (the page calls it "the pad"), the pointer is frozen and hidden.
While it is held, the band beneath the map shows the first three steps. If one step does not
give you the pointer back, take the next. What is said here of the keys of macOS comes from
Apple's own pages, except where a step says that it does not; none of it was tried on this
machine.

1. Press **Escape**. The harness lets the pad go and gives the pointer back, at every press.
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
   Apple's page goes on with the pointer; that the **arrow keys** choose f6-harness in its
   list and that **Return** then forces it to quit comes only from other pages, and whether
   it asks you to confirm, and by which key, is not known.
6. In the terminal, from the top folder of the repository, run the short command that
   attaches and shows the pointer and ends:

       harness/F.6/app/target/release/f6-restore

7. Press **Option-Shift-Command-Q**. Apple's page says that this logs you out at once,
   without asking, which closes every application. Shift-Command-Q logs you out as well,
   but asks you to confirm first; that Return confirms it is not on Apple's page.
8. Hold the **power button** until the machine turns off.

An external mouse does not help: the pointer is detached from every pointing device at once.

A watcher runs beside the harness the whole time. If the harness ends while it holds the
pointer, or stops answering, the watcher reads the pointer for ten seconds and, if it has not
moved, gives it back itself. It says what it did in the terminal. If that happens, tell the
lead whether the pointer came back.

## Installing, building and starting

Open a terminal at the top of the repository, the folder that holds `AGENTS.md`. Every
command below is run there, as it stands, whole: none of them needs you to go into another
folder first.

The first time only, install PixiJS, the library the page draws with. This is the one
thing the harness fetches from the network: one pinned release, from the npm registry, as
the lock file `harness/F.6/app/pnpm-lock.yaml` names it. It needs pnpm 12, the release it
was installed with. If round 5a's, 5b's or 5c's session was sat from this copy of the
repository, this and the two copies below are done already, and you may go on to the build.

    pnpm --dir harness/F.6/app install --frozen-lockfile

Then copy PixiJS's two browser files into the page's folder, where git ignores them.

    cp harness/F.6/app/node_modules/pixi.js/dist/pixi.min.js harness/F.6/app/page/pixi.js && cp harness/F.6/app/node_modules/pixi.js/dist/packages/unsafe-eval.min.js harness/F.6/app/page/pixi-unsafe-eval.js

Then copy the bundled Chinese face into the page's folder, where git ignores it too. The
lead has prepared it in `data/faces/ar-pl-ukai/prepared`: the face AR PL UKai CN, its
licence, and two small notes that say what it holds. The application takes its page into
itself when it is built, so both copies come before the build.

    mkdir -p harness/F.6/app/page/face && cp data/faces/ar-pl-ukai/prepared/* harness/F.6/app/page/face/

Where the face came from: the collection `ukai.ttc` comes from the source archive
`fonts-arphic-ukai_0.2.20080216.2.orig.tar.bz2` of the Debian distribution (its pool, under
`main/f/fonts-arphic-ukai`), whose sha256 is
`b4968d73519f4f8747e85548fb85d21b665da1bf1ba900a7c499976e6a8ae3d2`, the figure in the
distribution's own `.dsc`. `ukai.ttc` is 17,151,049 bytes with sha256
`cfc758e69386a21bade8cb3b373fda20d7f2fac6e8904ced2ded98588b63e274`. The face cut from it by
`harness/F.6/face.py`, `ukai-cn.ttf`, has sha256
`5216e3941c68e7ed6bcff1da01b940441d1857b46fe7365d0a6aad943215910a`. Its licence is the Arphic
Public License, whose text (`ARPHICPL.TXT`) lies beside the face. It was fetched once, by the
owner's yes, is kept out of git, and is read and never run.

Build the application. It uses the network for nothing: every crate it needs is the
release the program itself uses, already on this machine. It builds three programs: the
harness, `f6-harness`; the watcher, `f6-watcher`, which the harness starts beside itself and
which you never start; and `f6-restore`, the sixth step of the way out. Build again before the
session even if you built for round 5c or for the first try at round 5d: the marks are new. The
build takes a minute or two.

    cargo build --release --locked --offline --manifest-path harness/F.6/app/Cargo.toml

Start the session with this one command:

    harness/F.6/app/target/release/f6-harness --sitting 5d

A window opens with a short introduction. When you press Return it goes to full screen for
the whole session.

If the harness ends at once with a sentence that names `F6_CURSOR_TRAP`, that variable is
set in this terminal: the agents set it so that no run of theirs can touch the pointer, and it
stops the harness before it holds anything. Run this, and start the session again:

    unset F6_CURSOR_TRAP

`f6-restore` works whether or not the variable is set.

Make no folder and run no reckoning: the harness writes the session's folder itself, and
the lead works out the results from it. When the harness has closed, the terminal shows the
session's folder, its full path, as its last line. Tell the lead when the session is done,
and give that line.

If the window says that the bundled face is missing, the copy of the face did not reach
the page: the session ends there. Press Return to close the harness, and tell the lead.

## The session, part by part

Stay with the window while it runs, and do not switch to another application: a window
that is not in front is not drawn, and switching lets the pad go.

The keys are read by their place on the keyboard, as an English keyboard marks them,
whatever the keyboard's layout:

- **Return** goes on. **Y** and **N** answer the page's questions.
- **T** holds the pad, where a panel asks for it, and nowhere else: a T pressed on any other
  screen is refused and changes nothing. Press T once and let go.
- **Escape** lets the pad go and gives the pointer back, at every press.
- **P** and **R** answer the two questions that ask which mark: P for the blue plate, and R for
  the blue ring.
- **W**, in part 3: press it each time a click or a lift lands on a word you did not mean.
- **M**, in part 3, changes the mark of the picked word between the blue plate and the blue
  ring.
- **=** and **-**, in part 3, bring the sheet nearer and further by a step.

To click is to press the trackpad down until it clicks. A click picks a word only while the
pad is held.

The pad is held only where a panel asks for T: for the trial in the start, and for eight
stretches after it, each of which holds one leg: the marks of part 1, each of the six sets of
named words of part 2, and the use of the map in part 3. The page gives the pad back itself
after each, so that the pointer is yours for every question and every panel. If the pad is
let go during a stretch by anything else (Escape, the sixty seconds, the window losing the
keyboard, the machine going to sleep), the stretch ends at once; the window says what let it
go, and offers T to run it again from its beginning, whole, or N to leave it out. Leaving a
stretch out leaves its result out too, and the questions that would follow it are not asked.

- **The introduction.** Press Return to begin. The window goes to full screen.
- **The start** (about a minute). Nothing to do but wait at first. The page tries its means
  of drawing, draws every character of the sheets in the bundled face and sends them to the
  graphics card, and prepares the sheets. Then the window shows the way out whole, as above,
  once more; press Return when you have read it. Then a trial of five seconds, before any
  other hold: press T once, and the pointer jumps to the middle of the window, stops and
  vanishes. While it is gone, touch the trackpad once, near its lower left corner; a touch in
  the first second after the window asks for it is not judged, so read the window before you
  touch. After five seconds the pointer comes back by itself. Then two questions apart: did
  the pointer vanish, and did it come back. If you answer that the pointer did not come back,
  no other part begins, the harness holds the pad no more, and the window gives the keys that
  close the harness; once it has closed, the watcher watches the pointer for ten seconds and
  gives it back itself if it does not move.
- **Part 1 of 4: two marks** (about a minute). The sheet of 13,000 words, still. Press T.
  One word on the sheet is marked, twelve times, one after another. Some words have the blue
  plate: the whole tile is blue, with its characters in white. Others have the blue ring, which
  runs just inside the tile's edge. Nothing is written beneath the sheet. Touch the trackpad: a
  thick blue line goes round the word under your finger, just outside its tile. Slide until the
  line is on the marked word, then press the trackpad down until it clicks. The click picks the
  word, and the next one is marked. Your finger may stay on the trackpad between words. The
  trackpad taps each time the line reaches a new word. The page gives the pad back by itself
  after the twelfth. Then one question: which mark was easier to find? Press P for the blue
  plate, or R for the blue ring. The word you pick in parts 2 and 3 shows the mark you choose
  here.
- **Part 2 of 4: named words, picked by a click** (about five and a half minutes, in six
  stretches, each after its own T). The sheet of 13,000 words, still. Press T. A word is named
  twenty times, one after another: its tile gets a thick blue ring, and the word is written
  beneath the sheet. Slide until the blue line is on the ringed tile, and click. The first
  click after a word is named is your answer, so click only when the line is where you want
  it. A click in the first third of a second after a word is named is too soon to count: the
  band beneath the sheet says "Too soon to count: click again.", and your next click is the
  answer. Your finger may stay on the trackpad between words. The word you pick shows the mark
  you chose in part 1: the blue plate, its whole tile blue with its characters in white, or the
  blue ring just inside its tile's edge. Two fingers and the keys do not move the sheet here.
  The trackpad taps each time the line reaches a new word. The page gives the pad back by
  itself after the twentieth. Then, each after its own T: twenty more in the same way; twelve
  more in the same way; twenty more on the sheet of 60,000 words; six words with the sheet
  nearer; and six more with the sheet nearer still. The page asks nothing in this part.
- **Part 3 of 4: use the map** (about two and three quarter minutes). The sheet of 13,000
  words. Press T. For two and a half minutes, use the sheet as you like: one finger moves
  the blue line, a click picks a word, and two fingers slide and pinch. The trackpad taps
  each time the line reaches a new word. When your finger rests, the words that share the
  characters of the word under the blue line light up in blue after a moment, as on the map.
  Where one of them has the blue plate, that light cannot be seen on it: tell the lead if
  you miss it there. After a minute and a quarter the page changes by itself from the sheet
  of 13,000 words to that of 60,000; if your finger is on the trackpad then, the blue line
  leaves the word, and comes back on the new sheet as your finger moves. Press W each time a
  click or a lift lands on a word you did not mean. Press M to change the mark of the picked
  word between the blue plate and the blue ring. `=` and `-` bring the sheet nearer and
  further. The band shows which sheet is shown, the mark in force, and the two keys. The
  page gives the pad back by itself at the end.
- **Part 4 of 4: questions** (about half a minute). Each is answered by Y or N, one at a
  time: did a tap ever come late, after the blue line had already moved on; were there ever
  too many taps; did the blue line ever jump, as you lifted your finger or clicked, in a way
  that seemed wrong; and did a click ever pick a word you did not mean. These four are not
  asked if you left part 3 out. Then the last: which mark should the map keep for a picked
  word? Press P for the blue plate, or R for the blue ring.
- **The end.** The pad is let go if it is held. The window says that the session is done and
  shows its folder, whose text can be selected and copied with Command and C. Press Return to
  close the harness; the window leaves full screen. The terminal then shows the same folder
  as its last line. Tell the lead that the session is done, and give that folder.

If the window says that the taps are off for the rest of the session because one took too
long, press Return: the session goes on, and every part still to come is sat with no tap.

If something goes wrong, the window says what, and the pad is let go. You may close the
window at any time with Command and Q, which lets the pad go too. The log then keeps every
part that was finished and every answer you gave. Start again with the same command: each
start makes a new session, from its beginning. Tell the lead the folders of both. If the
window says that PixiJS is not on the page, run the two copy commands and the build command
above again.

## Working out the results

Each session is a folder under `data/harness/F.6/` at the top of the repository, which
git ignores. It is named by the moment it began, in UTC, such as
`data/harness/F.6/2026-12-22T09-30-00Z`, and holds two files: `session.log`, and `pad.jsonl`,
the application's own record of the pad. The terminal that started the harness prints the
folder too. From the top of the repository, with the names of the sessions of rounds 5a, 5b,
5c and 5d in place of the examples, one of each round, make a folder for the results and run
the reckoning on the four sessions at once:

    mkdir -p data/harness/F.6/results

    python3 harness/F.6/reckon.py --session data/harness/F.6/2026-12-17T09-30-00Z --session data/harness/F.6/2026-12-20T09-30-00Z --session data/harness/F.6/2026-12-21T09-30-00Z --session data/harness/F.6/2026-12-22T09-30-00Z --results data/harness/F.6/results

This section is the lead's: the owner makes no folder and runs no reckoning. The reckoning
follows `harness/F.6/SESSION.md`, which says which statement draws on which round and how a
leg cut short is passed over; for one statement, whether a tap made with the pad held moves
the touch it is made under, it reads the `pad.jsonl` of the session of round 5c as well. It
prints one line for each statement, `holds` or `fails`, with the file it wrote, `s001.json` to
`s005.json`, `s009.json`, `s011.json` to `s016.json`, `s018.json`, `s019.json` and
`s021.json` in the results folder, or `no result` and which part or round is missing. It
writes no result over a file that differs from it unless the statement is named in
`--replace`. Each file holds the verdict, the commit the harness was built on, and every
number measured. A verdict of `fails` is a finding about the architecture's assumption, with
a fallback that file 08 names, or, for the taps and the click, a finding for the owner, and
not a fault of the harness or of the laptop.

The lead, and nobody else, puts results into `harness/F.6/`.

## Other ways to start it

These are for the agents who build the harness, and you do not need them. Each of them runs
with `F6_CURSOR_TRAP=1` set in the same command, and none of them can hold the pad, make the
trackpad tap or click anything.

- `harness/F.6/app/target/release/f6-harness --scripted` makes a session with no person,
  through round 5a's parts, then round 5b's, then round 5c's, then round 5d's, in short legs,
  and ends by itself within seven minutes, or within ten where a leg is run again because the
  page was hidden. With `--into DIR` after it, its session's folder is
  made under DIR and not under `data/`, as the tests have it. It shows each panel that a key
  passes for a moment and passes it as the key would, a question by the key that lets every
  later part be played, and writes a `panel` line for each. It plays the reading part of 5a by
  presses of its keys, and in place of the sleep it loses the drawing's context by WebGL's own
  means and restores it. In rounds 5b to 5d it moves the sheet by made-up slides and pinches
  and plays made-up touches through the application's rule of the finger; in round 5b it also
  plays T and Escape into the application's own function of the keys, where T is refused,
  since such a run never holds the pad. In rounds 5c and 5d it plays the rule of a tap with
  made-up touches and asks the application for each tap that the rule gives; the application
  counts each, writes it and answers, and makes none: a run without the pad never calls the
  system to tap. In round 5d it plays its clicks inside the harness: made-up clicks, and their
  pressure, go into the application's own functions that take the trackpad's clicks, and no
  event is ever posted to the system. It makes no leg of yours and writes no answer. It never
  goes to full screen and never puts the laptop to sleep. An agent or the gate may make such a
  run while you work, and what you may see of it, for a few minutes, is a small square at the
  lower left corner of the screen, in front of your windows. Where the Dock is kept shown, the
  square stands at the corner just above the Dock or just right of it, and a strip of the
  window lies below or beside it, in the Dock's band: 24 points wide one way and as long as the
  Dock is thick the other (for example 24 points by 45 below the square, or 64 by 24 beside
  it). The window is in front of your windows but behind the Dock, and the Dock draws only as
  long as its icons, so you may see that strip wherever the Dock's own tile does not cover it.
  With the Dock hidden, the square is all there is. The square takes no key and can be left
  alone, it cannot be moved or resized, nor quit from the keyboard, and it goes by itself when
  the run ends.
  A click on it makes the harness the active application, with nothing in it to type into,
  until you click back into your own window. Its session is marked as scripted and gives no
  result: the reckoning only prints its numbers.
- `harness/F.6/app/target/release/f6-harness --scripted-6` makes a session of round 6 with no
  person, under the same conditions as `--scripted`: `F6_CURSOR_TRAP=1` in the same command,
  `--into DIR` after it where its folder is to be made under DIR, the same small square at the
  lower left corner of the screen, no full screen, no hold of the pad, no tap made and nothing
  clicked. It passes round 6's panels, its start and its way out as `--scripted` passes round
  5d's, and makes no trial. Then it plays two stretches, the first on the sheet of 13,000
  words and the second on that of 60,000: made-up touches through the application's rule of
  the finger, made-up clicks and their pressure into the application's own functions, slides
  and pinches made up as in round 5b, and the keys of round 6 played inside the page. It lets
  the pad go at the end of its first stretch by handing the page the message that the
  application sends, which touches no pointer. It ends by itself within about three minutes.
  Its session says `round=6` and is marked as scripted, and the reckoning leaves it out with a
  printed line.
- `harness/F.6/app/target/release/f6-harness --sheets-out DIR` writes the three made-up
  sheets, `day`, `mid` and `full`, into DIR as `day.json`, `mid.json` and `full.json` in the
  form of `SESSION.md`, prints their `sheet` lines, and ends without opening a window.

## Round 5c's session (done)

The text that follows is round 5c's sheet from its part "The session, part by part", kept
word for word as its record, with the command that started the session taken out, so that
nobody starts round 5c again from this sheet by habit. Its session was sat, and its results
are with the lead.

### The session, part by part

Stay with the window while it runs, and do not switch to another application: a window
that is not in front is not drawn, and switching lets the pad go.

The keys are read by their place on the keyboard, as an English keyboard marks them,
whatever the keyboard's layout:

- **Return** goes on. **Y** and **N** answer the page's questions.
- **T** holds the pad, where a panel asks for it, and nowhere else: a T pressed on any other
  screen is refused and changes nothing. Press T once and let go.
- **Escape** lets the pad go and gives the pointer back, at every press.
- **Space**, in part 3: press it each time you feel the trackpad tap under your finger.
- **1**, **2** and **3**, in part 3, answer the two questions that ask which kind of tap. In
  part 4 they choose the way of tapping, and **0** there turns every tap off.
- **[** and **]**, in part 4, make the value of the way of tapping in force shorter and
  longer: the divide between slow and fast in way 2, or the least time between taps in way
  3. The band shows it.
- **S**, in part 4, turns on a tap when a pinch reaches the nearest or the furthest view, or
  a slide reaches the edge of the sheet, and S again turns it off.
- **C**, in part 4, changes between the sheet of 60,000 words and that of 13,000.
- **=** and **-**, in part 4, bring the sheet nearer and further by a step. They never make
  the tap of S.

The pad is held only where a panel asks for T: for the trial in the start, and for six
stretches after it, the two of named tiles in part 2, the second and the third stretch of
part 3, the use of the sheet in part 4 and the named tiles of part 5. The page gives the pad
back itself after each, so that the pointer is yours for every question and every panel. If
the pad is let go during a stretch by anything else (Escape, the sixty seconds, the window
losing the keyboard, the machine going to sleep), the stretch ends at once; the window says
what let it go, and offers T to run it again from its beginning, or N to leave it out.
Leaving a stretch out leaves its result out too, and the questions that would follow it are
not asked.

- **The introduction.** Press Return to begin. The window goes to full screen.
- **The start** (about two and a half minutes). Nothing to do but wait at first, for about a
  minute. The page tries its means of drawing, draws every character of the sheets in the
  bundled face and sends them to the graphics card, and prepares the sheets.
  Then the window shows the way out whole, as above, once more; press Return when you have
  read it. Then a trial of five seconds, before any other hold: press T once, and the pointer
  jumps to the middle of the window, stops and vanishes. While it is gone, touch the trackpad
  once, near its lower left corner; a touch in the first second after the window asks for it
  is not judged, so read the window before you touch. After five seconds the pointer comes
  back by itself. Then two questions apart: did the pointer vanish, and did it come back. If
  you answer that the pointer did not come back, no other part begins, the harness holds the
  pad no more, and the window gives the keys that close the harness; once it has closed, the
  watcher watches the pointer for ten seconds and gives it back itself if it does not move.
- **Part 1 of 5: families, by themselves** (about a minute and a half, hands off, the pad
  free). Press Return to begin. The largest sheet stands still, and the words of one family
  light up in blue and go out again, over and over: that coming and going is meant. Watch,
  or rest.
- **Part 2 of 5: the named tiles** (about four to five minutes). The sheet of 13,000 words,
  still. Press T. A word is named twenty times, one after another: its tile gets a blue ring,
  thin for some words and thick for others, and the word is written beneath the sheet. Touch
  the trackpad: the tile under your finger gets a thick blue line round it. Slide until your
  line is on the ringed tile, where it takes the ring's place, and lift. Two fingers and the
  keys do not move the sheet here, and a second finger on the pad ends that word's try as
  missed. Keep your finger off the trackpad until the ring is there. A finger that is already
  down when the ring comes, or that comes down in its first third of a second, is not
  counted, and the band beneath the sheet says so. If a lift seems to have done nothing,
  touch again. The trackpad does not tap in this part. Then twenty more in the same way, with
  thin and thick rings mixed as before, after a second T. Then one question, Y or N: was the
  thick ring ever hard to tell from the line under your finger?
- **Part 3 of 5: is a tap felt?** (about three minutes). The sheet of 13,000 words, still;
  a finger on the trackpad selects nothing here. In this part the trackpad may tap under your
  finger, now and then, at uneven times. Press Space each time you feel a tap, and press
  nothing when you feel nothing. There are three stretches.
  - First with the pointer yours: the pad is free. Rest one finger of one hand on the
    trackpad, anywhere, and keep it there, still, without pressing. Then press Return with
    the other hand. For about twenty-five seconds the trackpad may tap under your finger;
    press Space each time you feel a tap. The pointer may move a little under your finger;
    that does not matter. Then one question: did you feel the trackpad tap under your
    finger?
  - Then the same with the pad held. Press T to hold the pad; then rest one finger on the
    trackpad, still, as before, and for about twenty-five seconds press Space with your other
    hand each time you feel a tap. The page gives the pad back by itself when the taps are
    done. Then one question: did you feel the trackpad tap under your finger while the pad
    was held? If you answer no, the rest of the session has no taps: the window says so, the
    third stretch and part 4 are left out, and part 5 is sat with no tap.
  - Then three kinds of tap. Press T to hold the pad, and rest one finger on the trackpad as
    before. The trackpad plays three kinds of tap in turn, numbered 1, 2 and 3 in the band,
    and then the three again. Each kind is three single taps and then a quick run of taps,
    such as a finger crossing words fast would give. Press nothing: only feel them. It takes
    about thirty seconds, and the page gives the pad back by itself. Then: did the three
    kinds feel different from one another? If you answer yes, two more questions, each
    answered with 1, 2 or 3: in the quick runs, which kind felt softest; and which kind would
    you want each time your finger reaches one word.

  If the window says that the taps are off for the rest of the session because one took too
  long, press Return: the session goes on with no tap, and every stretch and part still to
  come that needs a tap is left out.
- **Part 4 of 5: taps in use** (about three minutes; left out where the taps are off). The
  sheet of 60,000 words. Press T to hold the pad. Then use the sheet as you like, one finger
  to select and two to slide and pinch: every word your finger passes onto taps. Three ways
  of giving a fast crossing can be switched at any time. 1: every word taps alike, with the
  kind you chose for one word. 2: words reached slowly tap with that kind, and words crossed
  fast with the kind you found softest. 3: words crossed fast are thinned to fewer taps. Where
  in part 3 no kind felt softer than the one that taps for one word, 2 is left out: the
  window says so, and the band says so for two seconds if you press 2. `[` and `]` make the
  divide between slow and fast (in 2), or the least time between taps (in 3), shorter and
  longer. S turns on a tap when a pinch reaches the nearest or the furthest view, or a slide
  reaches the edge of the sheet, and S again turns it off. C changes between the sheet of
  60,000 words and that of 13,000; on either, the sheet goes no further out than the size at
  which a finger still picks out one word. `=` and `-` bring the sheet nearer and further. 0
  turns every tap off, and 1, 2 or 3 turns them on again. When a finger rests on a word, the
  words that share its characters light up in blue after a moment, as on the map. The band
  shows the way of tapping in force, whether the taps at the stops are on, and which sheet is
  shown. Use what you keep for a while before you finish: what is in force when you finish is
  what is kept. Press Return to finish, from one minute on; after three minutes the page
  finishes by itself. Then the page gives the pad back and asks, each Y or N and apart, of
  the taps as you left them: did a tap ever come late, after the line round the word had
  already moved on; were there ever too many taps; and did crossing many words quickly feel
  softer than reaching one word slowly. Those three are not asked if you finished with every
  tap off. Then: did you hear the taps, as a sound? And, only if a tap at a stop came during
  the part: keep a tap when a pinch reaches the nearest or the furthest view, or a slide the
  edge of the sheet?
- **Part 5 of 5: the named tiles once more** (about two and a half minutes). The sheet of
  13,000 words, still. Press T. Twenty words are named one after another as in part 2, every
  ring thick, and the trackpad taps as you left it in part 4, or not at all where the taps are
  off. Touch, slide until your line is on the ringed tile, and lift. Keep your finger off the
  trackpad until the ring is there.
- **The end.** The pad is let go if it is held. The window says that the session is done and
  shows its folder, whose text can be selected and copied with Command and C. Press Return to
  close the harness; the window leaves full screen. The terminal then shows the same folder
  as its last line. Tell the lead that the session is done, and give that folder.

If something goes wrong, the window says what, and the pad is let go. You may close the
window at any time with Command and Q, which lets the pad go too. The log then keeps every
part that was finished and every answer you gave. Start again with the same command: each
start makes a new session, from its beginning. Tell the lead the folders of both. If the
window says that PixiJS is not on the page, run the two copy commands and the build command
above again.

## Round 5b's session (done)

The text that follows is round 5b's sheet from its part "The session, part by part", kept
word for word as its record, with the command that started the session taken out, so that
nobody starts round 5b again from this sheet by habit. Its session was sat, and its results
are with the lead.

### The session, part by part

Stay with the window while it runs, and do not switch to another application: a window
that is not in front is not drawn, and switching lets the pad go.

The keys are read by their place on the keyboard, as an English keyboard marks them,
whatever the keyboard's layout:

- **Return** goes on. **Y** and **N** answer the page's questions.
- **T** holds the pad, where a panel asks for it, and nowhere else: a T pressed on any other
  screen is refused and changes nothing. Press T once and let go.
- **Escape** lets the pad go and gives the pointer back, at every press.
- **F** and **G** mark what you see while the map moves, at the moment you see it: F the
  moment something blinks or flickers, G the moment something comes late, or appears or
  goes while the sheet only slides. Each press writes the moment and the distance into the
  log, and costs the drawing nothing. Press them as often as you see it; there is no wrong
  press.
- **=** and **-** bring the sheet nearer and further by a step, where the sheet may move.
- **[** and **]** make the rest before a word's families light shorter and longer, in part 5.

The pad is held only where a panel asks for T: for the trial, for one short hold ended by
Escape, and for each of your legs. The page gives the pad back itself after each leg, so
that the pointer is yours for every question and every panel. If the pad is let go during a
leg by anything else (Escape, the sixty seconds, the window losing the keyboard, the machine
going to sleep), the leg ends at once; the window says what let it go, and offers T to run
the leg again from its beginning, or N to leave it out. Leaving a leg out leaves its result
out too.

- **The introduction.** Press Return to begin. The window goes to full screen.
- **The start** (about a minute and a half). Nothing to do but wait at first. The page tries
  its means of drawing, draws every character of the sheets in the bundled face and sends
  them to the graphics card, and prepares the sheets. Then two looks, each a sheet drawn
  still with a question low beneath it, Y or N. First, the sheet of 13,000 words at the
  height you kept in round 5a: can the characters still be read? Second, the first day's
  sheet from as far out as it can be seen: are the regions' pictures clear, and not crowded
  together?
- **Part 1 of 5: families and events** (about a minute, hands off). Press Return to begin.
  First the page moves the largest sheet by itself. Then the sheet stands still and the
  words of one family light up in blue and go out again, over and over: that coming and
  going is meant. Watch it all, with F and G at hand.
- **Part 2 of 5: the way out, and a trial** (about two minutes). The window shows the way out
  whole, as above; press Return when you have read it. Then a trial of five seconds, before
  any other hold: press T once, and the pointer jumps to the middle of the window, stops and
  vanishes. While it is gone, touch the trackpad once, near its lower left corner; a touch in
  the first second after the window asks for it is not judged, so read the window before you
  touch. After five seconds the pointer comes back by itself. Then two questions apart: did
  the pointer vanish, and did it come back. Then a second short hold: press T, and then
  Escape, and the pointer comes back at once; one question, whether Escape gave it back. If
  you answer that the pointer did not come back, after the trial or after Escape, no other
  part begins, the harness holds the pad no more, and the window gives the keys that close
  the harness; once it has closed, the watcher watches the pointer for ten seconds and gives
  it back itself if it does not move.
- **Part 3 of 5: moving with the pad held** (about two and a half minutes). The largest sheet
  at its furthest view: press T, and for thirty seconds move about the sheet with two
  fingers: slide to move, and pinch to come nearer, as far as the page lets you, and further
  again. One finger does nothing here. Then the page lets the pad go and asks whether the
  sheet stuttered, meaning a jerk or a pause in the movement that you could see: Y or N. Then
  the same sheet at the size with the most characters on the screen: press T, slide it for
  thirty seconds and pinch a little, and answer the same question.
- **Part 4 of 5: the named tiles** (about three minutes). The sheet of 13,000 words, still.
  Press T. A word is named twenty times, one after another: its tile gets a thin blue ring
  on the sheet, and the word is written beneath the sheet. Touch the trackpad: the tile under
  your finger gets a thick blue line round it. Slide until the thick line is on the ringed
  tile, where it takes the ring's place, and lift. Two fingers and the keys do not move the
  sheet here, and a second finger on the pad ends that word's try as missed. Keep your finger
  off the trackpad until the ring is there. A finger that is already down when the ring
  comes, or that comes down in its first third of a second, is not counted, and the band
  beneath the sheet says so. If a lift seems to have done nothing, touch again. Then twenty
  more in the same way, at a larger size, after a second T.
- **Part 5 of 5: families by hand** (about two and a half minutes). The sheet of 13,000
  words, near. Press T, and for ninety seconds use the sheet as you like: touch a word, slide
  across words, rest on one, lift; slide and pinch with two fingers. When a finger rests on
  a word, the words that share its characters light up in blue after a moment. `[` and `]`
  make that moment shorter and longer, by 30 ms a press, and the band shows it. The value at
  the end of the ninety seconds is the one kept. Then two questions apart, each naming that
  value: when you rested a finger on a word, did its families come without keeping you
  waiting; and when you slid a finger across words, did no family light?
- **The end.** The pad is let go if it is held. The window says that the session is done and
  shows its folder, whose text can be selected and copied with Command and C. Press Return to
  close the harness; the window leaves full screen. The terminal then shows the same folder
  as its last line. Tell the lead that the session is done, and give that folder.

If something goes wrong, the window says what, and the pad is let go. You may close the
window at any time with Command and Q, which lets the pad go too. The log then keeps every
part that was finished and every answer you gave. Start again with the same command: each
start makes a new session, from its beginning. Tell the lead the folders of both. If the
window says that PixiJS is not on the page, run the two copy commands and the build command
above again.

## Round 5a's session (done)

The text that follows is round 5a's sheet, kept word for word as its record, with the
commands that started it taken out, so that nobody starts round 5a again from this sheet by
habit. Its session was sat, and its results are with the lead.

### The session, part by part

Stay with the window while it runs, and do not switch to another application: a window
that is not in front is not drawn, and its numbers would say nothing.

The keys are read by their place on the keyboard, as an English keyboard marks them,
whatever the keyboard's layout.

While the map moves, by itself or by your fingers, two keys mark what you see, at the
moment you see it. Press F the moment something blinks or flickers, and G the moment
something comes late, or appears or goes while the sheet only slides. Each press writes the
moment and the distance into the log, and costs the drawing nothing. Press them as often as
you see it; there is no wrong press.

You move the sheet with two fingers on the trackpad: slide to move it, and pinch to come
nearer or go further. The keys `=` and `-` bring it nearer and further by a step as well.

- **The introduction.** Press Return to begin. The window goes to full screen.
- **The start.** Nothing to do for about a minute. The page tries its means of drawing,
  draws every character of the sheets in the bundled face and sends them to the graphics
  card, asks the application for the largest sheets ten times as text and ten times as
  bytes, and checks a few pixels of its own drawing.
- **Part 1 of 5: reading.** The first day's sheet is on the screen, and the panel stands
  in the middle of the window over it until you press Return: this first Return begins the
  reading. Then read the sheet as you like, for
  up to ten minutes. Set three values by eye, so that the smallest characters can still be
  read:
  - `[` and `]` lower and raise the size at which characters begin to show, by a quarter
    of a pixel to a unit of the sheet. They are drawn in full a third above that size.
  - `;` and `'` make each character smaller and larger.
  - `9` and `0` make the characters of unmet words, on the white tiles, paler and darker.
  - R brings the sheet to the size at which characters are first drawn in full.
  - Q changes between the first day's sheet and a sheet of 13,000 words, and back. Each
    keeps its place when you leave it.

  The band beneath the sheet shows the three values and how near the sheet is. Before you
  keep the values, press R on each of the two sheets, the first day's and the sheet of
  13,000 words, and look at its characters there: R brings the sheet to the size at which
  the two questions below ask you to read.

  If you set the size at which characters begin low, you may see faint specks between the
  small characters. Go on with the session all the same, and afterwards tell the lead that
  you saw them and at about what size: they are worth a word.

  When the values are as you want them, press Return again: this later Return keeps them
  for the rest of the session. A Return in the first two seconds after the one that began
  the reading does nothing, so a second press by habit does not end the reading.

  After that Return the page shows the larger sheet, of 13,000 words, on its middle and
  still, at the size at which the range you kept draws characters in full: the size the two
  questions speak of. The questions stand low on the screen beneath it, each answered with
  Y for yes or N for no. First: at the size where the range you set draws characters in
  full, they can be read. Second: at that size, the pale characters of an unmet word are
  plainly paler than the black ones, and can still be read.
- **Part 2 of 5: speed.** Press Return to begin. For about two minutes the page moves the
  map by itself: the sheet of 60,000 words from far out, then coming nearer and going back,
  then the sizes at which the most characters are on the screen, the last of them for
  twenty seconds on a larger drawing area. Watch it. Then the window
  asks for you twice. First, the largest sheet at its furthest view: press Return, and for
  thirty seconds move about it with two fingers, coming as near as the page lets you and
  going back. Then it asks whether the sheet stuttered, meaning a jerk or a pause in the
  movement that you could see: Y or N. Second, the same sheet at the size with the most
  characters on the screen: press Return, slide it for thirty seconds and pinch a little,
  and answer the same question.
- **Part 3 of 5: steadiness.** Press Return to begin. For about a minute the page slides the
  sheet of 13,000 words slowly at three sizes, then brings it from the furthest view to the
  nearest and back. Watch it, with F and G at hand. Then press Return, and for sixty seconds
  move about the sheet yourself: slide it, and pinch from the furthest view to the nearest
  and back, resting at sizes of your choice. Then one question, Y or N: nothing blinked,
  nothing came late, and nothing came or went while the sheet only slid.
- **Part 4 of 5: the marks.** The sheet of 13,000 words at its furthest view, with the
  marks of its regions, each a picture on a round disc. Press Return, and for thirty seconds
  look at them; you may slide, and pinch a little nearer, but the page stops you before the
  characters. Then one question, Y or N: the marks read as marks, and not as clutter.
- **Part 5 of 5: sleep.** The sheet is drawn behind a box low on the screen. Press S, and
  the harness puts the laptop to sleep. When the screen has gone dark, wait about ten
  seconds, then wake the laptop with a key and unlock it if it asks. Look at once whether
  the sheet is there. Then wait about fifteen seconds while the page checks its drawing and
  draws the sheet still, and answer one question, Y or N: when the screen came back, the
  sheet was there, drawn as it was before the sleep. If macOS refuses to let the harness put
  it to sleep, the box says so: put the laptop to sleep yourself from the Apple menu with
  Sleep, and go on in the same way. If the laptop does not sleep at all, press N to leave
  this part out.
- **The end.** The window says that the session is done and shows its folder, whose text
  can be selected and copied with Command and C. Press Return to close the harness. The
  terminal then shows the same folder as its last line. Tell the lead that the session is
  done, and give that folder.

If something goes wrong, the window says what. You may close the window at any time with
Command and Q. The log then keeps every part that was finished and every answer you gave,
but the lines of the stretch under way, while the sheet was moving by itself or under your
fingers, are lost. In part 1 the reading is such a stretch until the Return that keeps the
values: press that Return, wait until the sheet of 13,000 words and the first question
stand on the screen, and only then close the window, or the values you set are lost with it.
The values are written to the log a moment after that Return, once the page has worked out and
sent the lines of the leg. Start again with the same command: each start makes a new session. If the window
says that PixiJS is not on the page, run the two copy commands and the build command above
again.

### If the sleep part goes wrong

If the laptop did not sleep or wake as it should, or a key of the sleep part was pressed by
mistake, you need not sit the whole session again: what came before the sleep is already in
the log. Start the sleep part alone with this one command, from the top of the repository:

(The command is taken out of this record, so that the part is not started again by habit.)

The window opens on a short introduction; press Return, and it goes to full screen. The
page asks for the sheet of 13,000 words once, draws its tiles without their characters,
and goes straight to the sleep part, which you then take as
the list above says. It takes about two minutes and makes a session of its own, which holds
that part alone, and the terminal shows its folder as its last line when the harness has
closed. Here too, make no folder and run no reckoning: tell the lead when it is done, and
give both sessions' folders, the first one and this one.
