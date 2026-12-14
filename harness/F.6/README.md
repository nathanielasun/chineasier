# The harness of F.6: the map at full size

This is a small application that is not part of the program. It finds out whether the map
that file 08 of the architecture designs can be drawn on this laptop as the file assumes:

1. all 60,000 tiles of a full sheet drawn as plain squares, at a steady 60 frames a second;
2. about 1,600 tiles drawn with their Chinese characters, at a steady 60 frames a second;
3. the atlas of characters held in one texture of the graphics card;
4. the drawing still there after the machine has slept;
5. the sheet's reply, which holds every tile, arriving without a visible wait.

The sheet it draws is made up: the same 60,000 tiles every time, with characters taken in
order from the common ones. The application measures, writes what it measured into a log,
and a script then works out from the log whether each of the five holds. You sit one
session of about ten minutes. Most of it needs nothing but waiting, and the window says
when it needs you.

## Before the session

- The laptop is on mains power, not on its battery.
- Low Power Mode is off: in System Settings, under Battery, Low Power Mode is set to Never.
  macOS can keep it on with the power adapter plugged in too, and it may slow the drawing.
- The session is shown on the laptop's own display. Unplug any other display.
- Other applications are closed.
- Nothing of the build is running: no agent at work, no build, no tests. The numbers are
  about what the laptop can do at rest.

The harness reads, as it starts, whether the laptop is on mains power and whether Low Power
Mode is on, and writes both into the session's log. Where either is not as asked above, or
could not be read, the window's introduction says so. You may put it right, close the
harness and start again, or go on all the same: what was read stays in the log beside the
results.

## Installing, building and starting

Open a terminal at the top of the repository, the folder that holds `AGENTS.md`, and go
into the harness's application:

    cd harness/F.6/app

The first time only, install PixiJS, the library the page draws with. This is the one
thing the harness fetches from the network: one pinned release, from the npm registry, as
the lock file `pnpm-lock.yaml` names it. It needs pnpm 12, the release it was installed
with.

    pnpm install --frozen-lockfile

Then copy PixiJS's two browser files into the page's folder, where git ignores them. The
application takes its page into itself when it is built, so this comes before the build.

    cp node_modules/pixi.js/dist/pixi.min.js page/pixi.js && cp node_modules/pixi.js/dist/packages/unsafe-eval.min.js page/pixi-unsafe-eval.js

Build the application. It uses the network for nothing: every crate it needs is the
release the program itself uses, already on this machine. The first build takes a minute
or two.

    cargo build --release --locked --offline

Start the session:

    ./target/release/f6-harness

A window opens with a short introduction. Where the screen cannot show the window's drawing
area of 1,400 by 900 points under its menu bar, as on this laptop, the window goes to full
screen for the whole session. Where it can, the legs are drawn in the window and then made
again at full screen, and the session has one part more.

## The session, part by part

Stay with the window while it runs, and do not switch to another application: a window
that is not in front is not drawn, and its numbers would say nothing.

- **The introduction.** Press Return to begin. It also offers the key S, which you press
  only where an earlier session's sleep part went wrong, as the section after this list
  says.
- **The sheet asked for.** Nothing to do. The page asks the application for the whole
  sheet ten times as text and ten times as bytes, which takes about ten seconds.
- **The whole sheet as squares.** For forty seconds the page moves the map by itself: it
  slides the whole sheet from side to side, then comes nearer until the squares are almost
  large enough for characters, and goes back. Watch it. Then the window asks for you: press
  Return, and for thirty seconds move about the sheet with two fingers on the trackpad,
  sliding to move and pinching to come nearer or go further. The tiles stay squares
  however near you come. Then it asks whether the drawing stuttered at any time in this
  part, meaning a jerk or a pause in the movement that you could see. Press Y for yes or N
  for no.
- **The atlas of characters.** Nothing to do for up to a minute, while all 8,105
  characters are drawn at two sizes and sent to the graphics card.
- **The tiles with their characters.** For a minute the page moves the map by itself:
  first held near enough for every tile to show its characters, then nearer still and
  back, then from the whole sheet to the nearest and back. In the first twenty seconds the
  page sweeps the sheet so fast that the characters cannot be read in this part, and it is
  watched for stutter alone. Then your thirty seconds with two fingers, as before, now among
  the characters, and the same question about stuttering.
- **The same at full screen.** Only where the window was shown first: two minutes of
  waiting while the page moves the map again at full screen.
- **Sleep.** The sheet is drawn behind a box low on the screen. Press S, and the harness
  puts the laptop to sleep. When the screen has gone dark, wait about ten seconds, then wake
  the laptop with a key and unlock it if it asks. Look at once whether the sheet is there.
  Then wait about fifteen seconds while the page checks the drawing and moves the map, and
  answer two questions with Y or N: whether the sheet was there, drawn as before, when the
  screen came back, and whether the lock screen came between. If macOS refuses to let the
  harness put it to sleep, the box says so: put the laptop to sleep yourself from the Apple
  menu with Sleep, and go on in the same way. If the laptop does not sleep at all, press N to
  leave this part out.
- **The end.** The window shows where the session's log is and the two commands that work
  out the results. Their text can be selected and copied with Command and C, and the
  terminal that started the harness shows the session's folder too, at the start and again
  at the end. Then press Return to close the harness.

If something goes wrong, the window says what, and the log keeps what was measured until
then. Close the window with Command and Q and start again: each start makes a new session.
If the window says that PixiJS is not on the page, run the copy command above and build
again.

## If the sleep part goes wrong

If the laptop did not sleep or wake as it should, or a key of the sleep part was pressed by
mistake, you need not sit the whole session again: what came before the sleep is already in
the log. Start the harness again, from the same folder:

    ./target/release/f6-harness

and on the introduction press S in place of Return. The page asks for the sheet once, draws
it, and goes straight to the sleep part, which you then take as the list above says. It
takes about two minutes and makes a session of its own, which holds that part alone. Then
run the reckoning, as the next section says, on each session, the first and this one: each
gives a result for the statements whose parts it holds, and a line `no result` for the
others. The result of the sleep from this session says in its note that the laptop slept
with the squares alone and no atlas held, since this part draws no characters. Tell the
lead both results folders.

## Working out the results

Each session is a folder under `data/harness/F.6/` at the top of the repository, which
git ignores. It is named by the moment it began, in UTC, such as
`data/harness/F.6/2026-12-14T09-30-00Z`, and holds one file, `session.log`. The terminal
that started the harness prints the folder too. From the top of the repository, with that
name in place of the example, make a folder for the results beside the session and run
the reckoning:

    mkdir -p data/harness/F.6/2026-12-14T09-30-00Z-results

    python3 harness/F.6/reckon.py --session data/harness/F.6/2026-12-14T09-30-00Z --results data/harness/F.6/2026-12-14T09-30-00Z-results

It prints one line for each statement, `holds` or `fails`, with the file it wrote:
`s001.json` to `s005.json` in the results folder. Each file holds the verdict, the commit
the harness was built on, and every number measured. A statement whose part the session
lacks, for instance after a session that was left before its end or a session of the sleep
part alone, has no file, and the line says `no result` and which part is missing. A verdict of `fails` is a finding about the
architecture's assumption, with a fallback that file 08 names, and not a fault of the
harness or of the laptop.

Tell the lead where the results folder is. The lead, and nobody else, puts results into
`harness/F.6/`.

## Other ways to start it

These are for the agents who build the harness, and you do not need them.

- `./target/release/f6-harness --scripted` makes the parts that need no person, in legs of
  three seconds, and ends by itself within four minutes. It shows each panel of your session
  that a key passes (the introduction, the two questions, the first panel of the sleep part
  and the last) for a moment, and passes it as the key would, the sleep part by N. It makes
  no half minute, writes no answer, never goes to full screen and never puts the laptop to
  sleep. Its session is marked as scripted and gives no result: the reckoning only prints
  its numbers.
- `./target/release/f6-harness --sheet FILE` writes the made-up sheet's reply to FILE as
  JSON and ends without opening a window.
