# The harness of F.6: the map at full size

This is a small application that is not part of the program. It finds out whether the map
that file 08 of the architecture designs can be drawn and used on this laptop as the file
assumes. It draws made-up sheets of the map as design C2 has them: the tiles with their
colours, the characters in the bundled Chinese face, the squares of words, the stitches
between them and the marks of the regions.

Round 5a, the first session, is done. Its text stays at the end of this sheet as its record,
under "Round 5a's session (done)". The session now is round 5b. It asks four things:

1. whether the largest sheet, of 60,000 words, still moves at 60 frames a second when the
   trackpad is held and the sheet is moved through the program's own path;
2. whether a named word can be found by the finger at the smallest size at which a touch
   selects a tile;
3. whether the rest before a word's families light up is right: long enough that a finger
   sliding across words lights nothing, short enough that a finger resting on a word does
   not wait;
4. whether a family of about a hundred words comes in without a lost frame.

A click still chooses nothing, and a route, a card and the detail view are not drawn: those
come later. The words are made up, and the pictures of the marks are stand-ins drawn for the
design, not the program's own.

For parts of this session the harness holds the trackpad. While it is held, the pointer is
frozen in the middle of the window and hidden, and the trackpad is read finger by finger. The
way out, below, gives the pointer back; read it before you build or start anything.

The application measures and writes what it measured into a log, from which the lead works
out the results. The session takes about fifteen minutes, in five parts after its start. Much
of it needs nothing but waiting or watching, and the window says when it needs you.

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

The harness reads, as it starts, whether the laptop is on mains power and whether Low Power
Mode is on, and writes both into the session's log. Where either is not as asked above, or
could not be read, the window says so before anything else. Put it right, close the harness
with Command and Q, and start it again: it reads both only as it starts. You may also press
Return to go on all the same, but then the results about speed have no verdict.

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
was installed with. If round 5a's session was sat from this copy of the repository, this and
the two copies below are done already, and you may go on to the build.

    pnpm --dir harness/F.6/app install --frozen-lockfile

Then copy PixiJS's two browser files into the page's folder, where git ignores them.

    cp harness/F.6/app/node_modules/pixi.js/dist/pixi.min.js harness/F.6/app/page/pixi.js && cp harness/F.6/app/node_modules/pixi.js/dist/packages/unsafe-eval.min.js harness/F.6/app/page/pixi-unsafe-eval.js

Then copy the bundled Chinese face into the page's folder, where git ignores it too. The
lead has prepared it in `data/faces/ar-pl-ukai/prepared`: the face AR PL UKai CN, its
licence, and two small notes that say what it holds. The application takes its page into
itself when it is built, so both copies come before the build.

    mkdir -p harness/F.6/app/page/face && cp data/faces/ar-pl-ukai/prepared/* harness/F.6/app/page/face/

Build the application. It uses the network for nothing: every crate it needs is the
release the program itself uses, already on this machine. It builds three programs: the
harness, `f6-harness`; the watcher, `f6-watcher`, which the harness starts beside itself and
which you never start; and `f6-restore`, the sixth step of the way out. Build again before the
session even if you built for round 5a: the harness of round 5b is new. The build takes a
minute or two.

    cargo build --release --locked --offline --manifest-path harness/F.6/app/Cargo.toml

Start the session with this one command:

    harness/F.6/app/target/release/f6-harness --sitting 5b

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

## Working out the results

Each session is a folder under `data/harness/F.6/` at the top of the repository, which
git ignores. It is named by the moment it began, in UTC, such as
`data/harness/F.6/2026-12-20T09-30-00Z`, and holds two files: `session.log`, and `pad.jsonl`,
the application's own record of the pad. The terminal that started the harness prints the
folder too. From the top of the repository, with the names of the session of round 5a and of
round 5b in place of the examples, make a folder for the results and run the reckoning on
both sessions at once:

    mkdir -p data/harness/F.6/results

    python3 harness/F.6/reckon.py --session data/harness/F.6/2026-12-17T09-30-00Z --session data/harness/F.6/2026-12-20T09-30-00Z --results data/harness/F.6/results

This section is the lead's: the owner makes no folder and runs no reckoning. The reckoning
follows `harness/F.6/SESSION.md`, which says which statement draws on which round and how a
leg cut short is passed over. It prints one line for each statement, `holds` or `fails`, with
the file it wrote, `s001.json` to `s005.json`, `s009.json` and `s011.json` to `s016.json` in
the results folder, or `no result` and which part or round is missing. It writes no result
over a file that differs from it unless the statement is named in `--replace`. Each file
holds the verdict, the commit the harness was built on, and every number measured. A verdict
of `fails` is a finding about the architecture's assumption, with a fallback that file 08
names, and not a fault of the harness or of the laptop.

The lead, and nobody else, puts results into `harness/F.6/`.

## Other ways to start it

These are for the agents who build the harness, and you do not need them. Each of them runs
with `F6_CURSOR_TRAP=1` set in the same command, and none of them can hold the pad.

- `harness/F.6/app/target/release/f6-harness --scripted` makes a session with no person,
  through round 5a's parts and then round 5b's, in short legs, and ends by itself within
  seven minutes. With `--into DIR` after it, its session's folder is made under DIR and not
  under `data/`, as the tests have it. It shows each panel that a key passes for a moment
  and passes it as the key would, a question by N, and writes a `panel` line for each. It
  plays the reading part of 5a by presses of its keys, and in place of the sleep it loses
  the drawing's context by WebGL's own means and restores it. In round 5b it moves the sheet
  by made-up slides and pinches, plays made-up touches through the application's rule of the
  finger, and plays T and Escape into the application's own function of the keys, where T is
  refused, since such a run never holds the pad. It makes no leg of yours and writes no
  answer. It never goes to full screen and never puts the laptop to sleep. Its session is
  marked as scripted and gives no result: the reckoning only prints its numbers.
- `harness/F.6/app/target/release/f6-harness --sheets-out DIR` writes the three made-up
  sheets, `day`, `mid` and `full`, into DIR as `day.json`, `mid.json` and `full.json` in the
  form of `SESSION.md`, prints their `sheet` lines, and ends without opening a window.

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
