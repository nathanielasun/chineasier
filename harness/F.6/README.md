# The harness of F.6: the map at full size

This is a small application that is not part of the program. It finds out whether the map
that file 08 of the architecture designs can be drawn on this laptop as the file assumes.
It draws made-up sheets of the map as design C2 has them: the tiles with their colours, the
characters in the bundled Chinese face, the squares of words, the stitches between them and
the marks of the regions. It asks:

1. whether the largest sheet, of 60,000 words, is drawn at a steady 60 frames a second
   when seen from far out;
2. whether the view with the most characters on the screen is drawn at that speed too;
3. whether every character of the sheets fits on the graphics card in the bundled face;
4. whether the drawing is still there after the laptop has slept;
5. whether the largest sheet arrives from the application without a visible wait;
6. whether nothing blinks, and nothing comes late, while the sheet slides and while it comes
   nearer;
7. at what size the characters begin to show and become readable, and how tall and how pale
   they are, set by your eye;
8. whether the marks of the regions read as marks, and not as clutter.

Only the sheet is drawn. Routes, cards and the detail view are not drawn, a click selects
nothing, and no family of words lights up: those come later. The words are made up, and the
pictures of the marks are stand-ins drawn for the design, not the program's own.

The application measures and writes what it measured into a log, from which the lead works
out the results. You sit one session of about fifteen to twenty-five minutes, in five parts.
Most of it needs nothing but waiting or watching, and the window says when it needs you.

## Before the session

- The laptop's power adapter is plugged in, so that it runs on mains power and not on its
  battery. On the battery the drawing can be held to thirty frames a second, which says
  nothing of the map.
- Low Power Mode is off: in System Settings, under Battery, Low Power Mode is set to Never.
  macOS can keep it on with the power adapter plugged in too, and it slows the drawing.
- The session is shown on the laptop's own display. Unplug any other display.
- Other applications are closed.
- Nothing of the build is running: no agent at work, no build, no tests. The numbers are
  about what the laptop can do at rest.

The harness reads, as it starts, whether the laptop is on mains power and whether Low Power
Mode is on, and writes both into the session's log. Where either is not as asked above, or
could not be read, the window says so before anything else. Put it right, close the harness
with Command and Q, and start it again: it reads both only as it starts. You may also press
Return to go on all the same, but then the two results about speed have no verdict.

## Installing, building and starting

Open a terminal at the top of the repository, the folder that holds `AGENTS.md`. Every
command below is run there, as it stands, whole: none of them needs you to go into another
folder first.

The first time only, install PixiJS, the library the page draws with. This is the one
thing the harness fetches from the network: one pinned release, from the npm registry, as
the lock file `harness/F.6/app/pnpm-lock.yaml` names it. It needs pnpm 12, the release it
was installed with.

    pnpm --dir harness/F.6/app install --frozen-lockfile

Then copy PixiJS's two browser files into the page's folder, where git ignores them.

    cp harness/F.6/app/node_modules/pixi.js/dist/pixi.min.js harness/F.6/app/page/pixi.js && cp harness/F.6/app/node_modules/pixi.js/dist/packages/unsafe-eval.min.js harness/F.6/app/page/pixi-unsafe-eval.js

Then copy the bundled Chinese face into the page's folder, where git ignores it too. The
lead has prepared it in `data/faces/ar-pl-ukai/prepared`: the face AR PL UKai CN, its
licence, and two small notes that say what it holds. The application takes its page into
itself when it is built, so both copies come before the build.

    mkdir -p harness/F.6/app/page/face && cp data/faces/ar-pl-ukai/prepared/* harness/F.6/app/page/face/

Build the application. It uses the network for nothing: every crate it needs is the
release the program itself uses, already on this machine. The first build takes a minute
or two.

    cargo build --release --locked --offline --manifest-path harness/F.6/app/Cargo.toml

Start the session with this one command:

    harness/F.6/app/target/release/f6-harness

A window opens with a short introduction. When you press Return it goes to full screen for
the whole session.

Make no folder and run no reckoning: the harness writes the session's folder itself, and
the lead works out the results from it. When the harness has closed, the terminal shows the
session's folder, its full path, as its last line. Tell the lead when the session is done,
and give that line.

If the window says that the bundled face is missing, the copy of the face did not reach
the page: the session ends there. Press Return to close the harness, and tell the lead.

## The session, part by part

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

## If the sleep part goes wrong

If the laptop did not sleep or wake as it should, or a key of the sleep part was pressed by
mistake, you need not sit the whole session again: what came before the sleep is already in
the log. Start the sleep part alone with this one command, from the top of the repository:

    harness/F.6/app/target/release/f6-harness --sleep

The window opens on a short introduction; press Return, and it goes to full screen. The
page asks for the sheet of 13,000 words once, draws its tiles without their characters,
and goes straight to the sleep part, which you then take as
the list above says. It takes about two minutes and makes a session of its own, which holds
that part alone, and the terminal shows its folder as its last line when the harness has
closed. Here too, make no folder and run no reckoning: tell the lead when it is done, and
give both sessions' folders, the first one and this one.

## Working out the results

Each session is a folder under `data/harness/F.6/` at the top of the repository, which
git ignores. It is named by the moment it began, in UTC, such as
`data/harness/F.6/2026-12-20T09-30-00Z`, and holds one file, `session.log`. The terminal
that started the harness prints the folder too. From the top of the repository, with that
name in place of the example, make a folder for the results beside the session and run
the reckoning:

    mkdir -p data/harness/F.6/2026-12-20T09-30-00Z-results

    python3 harness/F.6/reckon.py --session data/harness/F.6/2026-12-20T09-30-00Z --results data/harness/F.6/2026-12-20T09-30-00Z-results

This section is the lead's: the owner makes no folder and runs no reckoning. The reckoning
follows `harness/F.6/SESSION.md`. It prints one line for each statement, `holds` or `fails`,
with the file it wrote: `s001.json` to `s005.json`, `s009.json`, `s011.json`, `s012.json`
and `s016.json` in the results folder. Each file holds the verdict, the commit the harness
was built on, and every number measured. A statement whose part the session lacks, for
instance after a session that was left before its end or a session of the sleep part alone,
has no file, and the line says `no result` and which part is missing. A session that was not
on mains power with Low Power Mode off has no result for statements 1 and 2, and the line
says `no result power`. A verdict of `fails` is a finding about the architecture's
assumption, with a fallback that file 08 names, and not a fault of the harness or of the
laptop.

The lead, and nobody else, puts results into `harness/F.6/`.

## Other ways to start it

These are for the agents who build the harness, and you do not need them.

- `harness/F.6/app/target/release/f6-harness --scripted` makes the session with no person,
  in legs of three seconds, and ends by itself within seven minutes. With `--into DIR` after
  it, its session's folder is made under DIR and not under `data/`, as the tests have it. It
  plays the reading part by presses of its keys, each value one step up and back, Q twice
  and R once, and keeps the values as they began. It shows each panel that a key passes for
  a moment and passes it as the key would, a question by N and the sleep part by N, and
  writes a `panel` line for each. It makes no leg of yours and writes no answer. In place of
  the sleep it loses the drawing's context by WebGL's own means and restores it, then loses
  it again and makes the drawing anew, and compares pixels before and after each time. It
  never goes to full screen and never puts the laptop to sleep. Its session is marked as
  scripted and gives no result: the reckoning only prints its numbers.
- `harness/F.6/app/target/release/f6-harness --sheets-out DIR` writes the three made-up
  sheets, `day`, `mid` and `full`, into DIR as `day.json`, `mid.json` and `full.json` in the
  form of `SESSION.md`, prints their `sheet` lines, and ends without opening a window.
