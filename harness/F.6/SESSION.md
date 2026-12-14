# The log of a session of the harness `F.6`, and the reckoning that reads it

This file sets the form that the application writes and `reckon.py` reads. The tests of
statement 6 (`acceptance/F.6/tool/test_s006_reckoning.py`) write sessions in this form. Where
this file and a test differ, the test is read again by its writer; where the builder
finds a form here that cannot be written, the builder says so and does not choose.

## A session

A session is a folder. It holds one file, `session.log`, a text file in UTF-8 of one line
for each fact, in the order they were made. The application writes the folder under
`data/harness/F.6/`, and puts into the first line of the log the commit it was built on.

A line is a keyword, then fields, each `name=value`, all separated by single spaces. A
value has no space in it. A number is written in decimal, with a full stop where it has a
fraction, and never with a thousands mark. A truth is written `1` or `0`. A blank line, or
one that begins with `#`, is left out. A line of a keyword that this file does not list is
left out as well.

## The kinds of line

- `session commit=<40 hex digits> scripted=<0 or 1>`. The first line, once. `scripted=1`
  marks a run of an agent, which gives no result.
- `face <the name of the Chinese face the page drew with>`. The keyword and then the rest of
  the line, spaces and all. Once at most. It is not a field line.
- `leg name=<name> screen=<window or full> again=<0 or 1> width=<points> height=<points>
  ratio=<pixel ratio>`. All in one line; here broken for reading. Begins a leg. `screen`
  says where the leg was shown: in the window, or at full screen. `again` is 1 for a leg
  made again at full screen, outside every rule; it is 0 for a leg of the rule. A laptop whose own display
  cannot show 1,400 by 900 points under the menu bar makes its legs of the rule at full
  screen: they are `screen=full again=0`. The size is the drawing area's true size in
  points, and `ratio` the screen's pixel ratio. Every `frame` line that follows, up to the
  next `leg` line, is a frame of that leg.
- `frame at=<ms> ms=<ms> cell=<px> rects=<n> chars=<n> glyphs=<n> tiles=<n>`. One frame. `at`
  is the time in ms since the leg began, at which the frame came; `ms` is the frame's time,
  the time since the frame before it; `cell` is the cell's side on the screen in px; `rects`
  the rectangles drawn; `chars` the tiles drawn with characters; `glyphs` the characters
  drawn in that frame; `tiles` the tiles drawn in that frame, with their characters or
  not. A rectangle is not a tile: the lines between regions and the parts of a tile are
  rectangles too, so `rects` cannot say how many tiles were drawn. A `frame` line of an older
  log has no `tiles`: it is read for the other fields as before, and only the numbers of
  `tiles` (statement 1) cannot be given from it, as the reckoning's own paragraph says.
  Where the cell's side is under `lod_char_px` (the far batch, which has no characters),
  `rects` counts the whole batch, which is handed to the renderer in every frame, and
  `tiles` the tiles of that batch that lie at least partly on the stage: the sums are made
  from the tiles that were put into the batch, as they were put, and not from the camera and
  the grid alone. From `lod_char_px` on, both count what the near batch was given. So one
  number, `tiles`, shows both that the whole sheet went to the renderer and that the leg
  kept it on the stage.
- `answer name=<name> value=<0 or 1>`. The owner's answer, 1 for Y and 0 for N. The names are
  `stutter-far` (statement 1), `stutter-near` (statement 2), `sheet-back` (statement 4), and
  for statement 9, for each step of the steady part (below) its two answers
  `steady-<step>-flicker` and `steady-<step>-missing`, as `steady-near-over-flicker`.
- `atlas max_texture=<px> side_small=<px> side_large=<px> side_both=<px>
  side_small_alt=<px> side_large_alt=<px> side_both_alt=<px> canvas_made=<0/1>
  upload_error=<0/1> texture_bytes=<n> glyph_ok=<0/1> pages=<n> draw_ms=<ms> ratio=<r>`.
  All in one line; here broken for reading. Once, written after the atlas that the drawing
  uses has been drawn and sent to the GPU. `glyph_ok` is 1 where the glyph read
  back was not blank. `pages` is the count of textures of the largest size that both sizes
  need where one does not hold them, and 1 where one does. `draw_ms` is the time to draw
  the atlas that the drawing uses and to send it to the GPU, to the end of the upload: where
  one texture does not hold the atlas, that is the time of all the pages, and never 0 for
  want of a canvas of the one texture's side. **The sizes are of the atlas as drawn**, which
  from round four is the height at which a character is drawn (file 08 section 4.15's "one for a
  cell near `lod_char_px` and one four times larger"): a glyph of the smaller size is 14 points
  high and one of the larger 56, each times the pixel ratio, with two pixels between glyphs, and
  the atlas has mipmaps. So `side_small`, `side_large`, `side_both`, `texture_bytes`, `pages`,
  `draw_ms` and `glyph_ok` are of that atlas. The three `_alt` sides are of **the other reading**,
  the first build's, glyphs of 28 and 112 points: they are worked out and logged as before, only
  so that what the first build found is not lost, and they are in no rule.
- `ink small=<n> large=<n>`. Once, after the atlas is drawn. The count of ink pixels read
  back from a frame that draws one known glyph of the smaller size and one of the larger,
  each from the atlas in use, in pages where the atlas is in pages. `small` is the count
  for the glyph of the smaller size, the size that `full-28` draws.
- `context lost=<0/1> restored=<0/1> renewed=<0/1> renewed_ok=<0/1> pixel_ok=<0/1>
  lock_screen=<0/1> no_context=<0/1>`. All in one line. Once. `renewed` is 1 where the page
  had to make a new context; `renewed_ok` whether drawing again from scratch worked;
  `pixel_ok` whether the square of the known tile read back after waking has its colour;
  `no_context` is 1 where no context could be had.
- `alone part=sleep`. Once at most, anywhere after the first line. The machine slept with
  the squares alone and no atlas held: the sleep part was made without the atlas that
  statement 3 draws. Only the field `part=sleep` has a meaning; with any other value the
  line is left out as a line of an unlisted kind is. A session without it is of a sleep with
  the atlas held, as before.
- `display screen_width=<points> screen_height=<points> ratio=<r> panel_width=<px>
  panel_height=<px>`. All in one line. Once, at the start, outside every leg. The screen's size
  in points and the pixel ratio, beside the panel's own size in pixels (this laptop draws 2,880 by
  1,800 for a panel of 2,560 by 1,600, so a drawn pixel is 0.889 of a panel's, and no repair may
  count on a whole drawn pixel being a whole pixel of the screen). A `panel_width` or
  `panel_height` that could not be read is `0`.
- `precision mediump_range=<n> mediump_bits=<n> highp_range=<n> highp_bits=<n>`. Once, at the
  start. What the web view's `getShaderPrecisionFormat` gives for the `mediump` and `highp`
  floats of a fragment shader: `range` is `rangeMax` and `bits` is `precision`.
- `twice glyphs=<n> first=<n,n,...> second=<n,n,...> shift=<drawn px>`. Once, outside every leg.
  One view at a cell of 28 px is drawn twice, the second time moved by `shift` (half a drawn
  pixel, `0.5`), and the ink over the same known glyphs, `glyphs` of them, is read back each
  time, as the `ink` line's is. `first` and `second` hold one count for each glyph, in the same
  order, separated by commas and with no space.
- `quarters read=<n> blank=<n>`. Once, after the atlas is drawn. A glyph from each quarter of
  each page of the atlas in use (of the one texture, where one holds it) is read back, so that
  a page that is blank lower down is caught: `read` glyphs were read, which is 4 times the
  `pages` of the `atlas` line where every quarter was read, and `blank` of them had no ink.
- `rebuilt leg=<name> again=<0 or 1> small_under_max=<n> small_under_min=<n> small_fit_max=<n>
  small_fit_min=<n> small_over_max=<n> small_over_min=<n> large_under_max=<n>
  large_under_min=<n> large_fit_max=<n> large_fit_min=<n> large_over_max=<n> large_over_min=<n>
  bare_max=<n> bare_min=<n>`. All in one line. Once for each leg or half minute in which the near
  level is made again, written after the leg's last `frame`. Where the near level is made again,
  its glyphs are counted by the atlas size they are taken from (`small` or `large`) and by the
  ratio of the glyph's drawn height to its atlas height (`under` is under 1, `fit` is from 1
  to 1.25 and `over` is over 1.25), and `bare` is the tiles in view without characters; the
  line holds the most and the least that each count had in the leg (every count is of one
  making again).
- `step name=<step> kind=<hold or drift> cell=<px> drift=<px a frame> secs=<n>`. The steady part
  (below). One line at the start of each step: `cell` is the cell's side held, or, for a drift,
  the cell's side the drift is made at; `drift` is the distance the sheet moves in a frame, in
  drawn pixels, `0` for a hold; `secs` the length of the step.
- `seen what=<flicker or gone> leg=<name> at=<ms> cell=<px> x=<cells> y=<cells>`. The owner's
  eye. While any leg or half minute runs, the key F writes a line with `what=flicker` and the
  key G one with `what=gone`, one line for each press, written without costing a frame: `leg`
  is the leg's name (a half minute's too), `at` the time in ms since it began, `cell` the cell's
  side at that moment, and `x` and `y` the middle of the view, in cells from the sheet's. A line
  with another `what`, or with a `leg` that is none of the seven below, is left out. A key
  pressed where no leg runs writes none.
- `reply kind=<json or binary> ms=<ms> bytes=<n> rust_ms=<ms>`. One asking for the sheet.
  `ms` is the time from the asking to the reply held as an object by the page.

## The names of the legs

In a log, the legs of statement 1 are `far`, `pinch-far` and `owner-far` (the owner's half
minute); of statement 2, `full-28`, `pinch-near`, `pinch-through` and `owner-near`; and of
statement 4, `wake`, the ten seconds after waking. A leg of the rule is one with
`again=0`, whatever its `screen`.

## The reckoning

    python3 harness/F.6/reckon.py --session <folder of the session> --results <folder for the results>

Both are given, and both folders exist. With either left out, the command writes nothing
and ends with a status other than 0. It reads `<session>/session.log`, writes only into
the results folder, and ends with status 0 where it read the log, whatever the verdicts.

**A leg's numbers.** Frames with `at` under 1000 are left out of everything (a frame with
`at=1000` is in). Of the rest, in a leg with the name `pinch-far`, the numbers are named
with the leg's name where each hyphen is an underscore, then a name from this list, as
`pinch_far_median_ms`:

- `median_ms`: the median of the `ms`, which for an even count is the mean of the two in
  the middle.
- `p95_ms`, `p99_ms`: the percentile by rank: sort the `ms` and take the one at place
  ceiling of (p times the count over 100), counting from 1.
- `over_20_share`: the frames with `ms` over 20 (strictly), over the count, as a fraction
  from 0 to 1.
- `over_42_frames`: the count of frames with `ms` over 42 (strictly).
- `longest_ms`, `frames` (the count counted), `rects_max`, `rects_min`.

Besides these nine, the legs `far` and `pinch-far` with `again=0` have `tiles_min`, as
`far_tiles_min` and `pinch_far_tiles_min`: the least `tiles` among the frames counted. If any
frame counted of such a leg has no `tiles` (an older log), the leg has no `tiles_min`.

A leg with `again=1` has the same numbers, each name with `fullscreen_` before it, as
`fullscreen_far_median_ms`, and no `tiles_min`. It stands in for no leg of the rule that is missing.

**The frame rule** for a leg: `median_ms` at most 17, at most 5 in 100 of the frames over
20 ms (`over_20_share` times 100 at most 5, worked in whole numbers), and `over_42_frames`
at most 2.

**A result** is `<results>/sNNN.json` (`s001.json`), the form of `acceptance/README.md`: `unit`
is `"F.6"`, `statement` the number, `verdict` `holds` or `fails`, `commit` the session's, and
`numbers` an object of numbers only, truths as 0 and 1; each is a single number, never a list.
`note` is a sentence, where one is named below, and the Chinese face's name where `face` stood in
the log (statements 2 and 3). The files are `s001.json` to `s005.json` and `s009.json`.

**Lacking a part.** A statement is lacking where a leg or an answer or a line that it
needs is not in the session, or a leg of it has no frame at 1000 ms or later. It has no
result file, and the command prints a line beginning `sNNN no result` and the reason, on
its standard output. Statement 5 is lacking too where there are not ten `reply` lines of
each kind. Statement 1 is lacking too where a frame counted of `far` or of `pinch-far` has
no `tiles` (a log older than this form): it has no result file, and the line
`s001 no result` says in its reason that `tiles` is missing. A frame of the first second
without `tiles` does no harm, nor does one of `owner-far` or of any leg of statement 2.

**Statement 9's part** is lacking where the session lacks a step: for each of the eighteen
steps named under "Statement 9" below, its `step` line and both of its answers must be there. A
session that was left in the middle of the part, a scripted session (which writes the `step`
lines and no answer) and a session of the sleep part alone give no result for 9, and the command
prints `s009 no result steady` and the reason. The part's name, for a scripted session's line, is
`steady`.

**A scripted session** (`scripted=1`) gives no result file at all, and has no owner's part:
a scripted run has no half minute, no answer and no sleep. The command prints every number
that the lines present give, one line for each number, `sNNN <name> <value>`, as `s001
far_median_ms 16.0`, whether or not the statement is lacking some other part: the nine of
each leg present (and `far_tiles_min`, `pinch_far_tiles_min` where the frames counted of
those legs all have `tiles`), `stutter` or `sheet_back` where its answer is present, the numbers of
`full-28` and of `pinch-near` that statement 2 names where those legs are present, the
fields of the `atlas` line, of the `ink` line (`ink_small`, `ink_large`, under
`s002`), of the `quarters` line (under `s003`), the numbers of statement 9 that its lines
present give (below: the `step` lines' `<step>_cell`, the answers present, and the readings),
of the `context` line, and of the replies (each kind's four,
from the `reply` lines of that kind there are, where there is at least one). For each
part that is missing it prints one line `sNNN no result <part>`, where the part is a leg's
name, an answer's name, `atlas`, `ink`, `quarters`, `steady`, `context`, `reply-json` or `reply-binary`, or `far-tiles` or
`pinch-far-tiles` for a leg whose frames counted lack `tiles`; what follows
on the line is free. A leg with no frame at 1000 ms or later is a part that is missing. A
statement that is not lacking in a part is not given any such line.

### Statement 1

Needs the legs `far`, `pinch-far`, `owner-far` with `again=0`, and the answer
`stutter-far`. Numbers: the nine of each leg, and `stutter` (the answer). It holds when
`far` and `pinch-far` meet the frame rule, `far_tiles_min` is at least 60000, and
`stutter` is 0. `owner-far` is in no rule. The numbers of rectangles are given and are in
no rule: the 60,000 tiles drawn in every frame of `far` are the sheet, however many
rectangles they and the lines between regions come to. The numbers `far_tiles_min` and
`pinch_far_tiles_min` are given besides the nine of each leg; `pinch_far_tiles_min` is
in no rule, since the pinch ends on a few cells.

### Statement 2

Needs `full-28`, `pinch-near`, `pinch-through`, `owner-near`, the answer `stutter-near` and
the `ink` line. Numbers: the nine of each leg (`full_28_...`, `pinch_near_...`, `pinch_through_...`,
`owner_near_...`), `stutter`, `ink_small` and `ink_large` (the `ink` line's two), and these, all from
`full-28`:

- `chars_tiles_max`: the most `chars` of one frame; `chars_glyphs`: the largest `glyphs`
  among the frames that have that `chars`.
- `area_width`, `area_height`, `pixel_ratio`: of the leg's header.
- `chars_needed`: 1500 where `area_width` is at least 1400 and `area_height` is at least
  900, each compared by itself; otherwise `area_width` times `area_height`, over 784,
  times 0.93.

and, from `pinch-near`, `least_cell_px`: the least `cell` value `s` among the frames such
that the frames with `cell` at least `s` meet the frame rule (their own first second
being out as above); `-1` where there is none.

It holds when `full-28`, `pinch-near` and `pinch-through` meet the frame rule,
`chars_tiles_max` is at least `chars_needed`, `ink_small` is above 0, and `stutter` is 0.
`ink_large` is in no rule: a page of the atlas that came out blank is caught by the smaller
glyph, which is what the 1,500 tiles are drawn from.

### Statement 3

Needs the `atlas` line and the `quarters` line. Numbers: each field of the `atlas` line as its
own number, under its own name (`max_texture` to `ratio`), and the `quarters` line's two as
`quarters_read` and `quarters_blank`. It holds when `canvas_made` is 1, `upload_error` is 0,
`glyph_ok` is 1, **`quarters_blank` is 0 and `quarters_read` is 4 times `pages`** (a blank
quarter of a page is a glyph read back that is blank, which statement 3's "the glyph read back
is not blank" asks of every glyph read, and a quarter not read is one not shown to be there),
and `side_both` is at most `max_texture`.

**The new reading.** From round four statement 3 is measured on the atlas as drawn, glyphs of 14
and 56 points: the rule takes `side_both`, `max_texture`, `pages` and the rest of the
`atlas` line as they stand, which are of that atlas, and takes **none of the three `_alt`
numbers**: `side_small_alt`, `side_large_alt` and `side_both_alt` are of "the other reading"
(glyphs of 28 and 112 points, the first build's), are given as numbers under their own names,
and decide nothing. A session in which `side_both_alt` is over `max_texture` and `side_both` is
not holds; one in which `side_both` is over and `side_both_alt` is not fails. The numbers of the
first build and these are not comparable by name alone: the reader of a result is told by this
paragraph which is which.

### Statement 4

Needs the `context` line, the answer `sheet-back` and, except where `no_context` is 1, the
leg `wake`. Where `no_context` is 1 and the leg is missing, the statement is not lacking: it
fails, with the note of section 6 below, and its numbers are the eight of the context and
the answer without the three of the leg. Where the leg is there, its three are given as
usual, whatever `no_context` is. Numbers:
`context_lost`, `context_restored`, `context_renewed`, `renewed_ok`, `pixel_ok`,
`lock_screen`, `no_context`, `sheet_back` (the answer), and from the leg, `wake_median_ms`,
`wake_over_20_share`, `wake_longest_ms`. It holds when `sheet_back` is 1, `pixel_ok` is 1,
`context_renewed` is 0 and `no_context` is 0. Where `no_context` is 1 the note names
section 6 of file 08 and where `context_renewed` is 1 it names section 7. Where the session has
the line `alone part=sleep`, the note says besides that the machine slept with the squares
alone and no atlas held, in the words `squares alone` and `no atlas held`, whatever the
verdict; a session without the line has no such words in its note. The line adds to the note
and changes no number and no verdict.

### Statement 5

Needs ten `reply` lines of kind `json` and ten of kind `binary`. Numbers: for the `json`
ones `reply_median_ms` and `reply_longest_ms` (of `ms`), `reply_bytes` (the largest of
`bytes`) and `reply_rust_ms` (the median of `rust_ms`); the same four for `binary` as
`binary_median_ms`, `binary_longest_ms`, `binary_bytes`, `binary_rust_ms`. It holds when
`reply_longest_ms` is at most 250.

### Statement 9

**Characters hold steady while the sheet moves, and nothing blinks where a level begins.** It is
tried by the owner in a part of its own, the **steady part**, which comes after every leg and
half minute of statements 1 and 2 (and after the legs made again at full screen) and before the
sleep part. Its frames are counted in no frame rule and in no number of a leg. The part has
eighteen steps, in this order, each a hold or a drift. In a hold the page rests the sheet, its
middle at the sheet's, at a cell just under or just over a size at which something is drawn or
changes, reached by a glide from a smaller cell, and holds it still for 5 seconds. "Just under"
is the size less 0.1 px and "just over" the size plus 0.1 px. In a drift the page moves the sheet
a quarter of a drawn pixel a frame, along one line, at the cell named, for 5 seconds. The names,
and the cell each is made at (where `U` is the height in points at which a glyph passes to the
larger size of the atlas, the page's constant `SOURCE_UP_PX`):

| Step | Cell |
|---|---|
| `near-under`, `near-over` | 27.9 and 28.1 (the near level, from `lod_char_px`) |
| `chars-2-under`, `chars-2-over` | 34.9 and 35.1 (a pattern's characters, where its longest word has 1 or 2 characters) |
| `chars-3-under`, `chars-3-over` | 52.4 and 52.6 (the same, 3 characters) |
| `chars-4-under`, `chars-4-over` | 69.9 and 70.1 (the same, 4 characters) |
| `squares-under`, `squares-over` | 119.9 and 120.1 (a square for each character, from `lod_chars_px`) |
| `source-1-under`, `source-1-over` | `U` less 0.1 and `U` plus 0.1 (a one-character word changes its atlas size) |
| `source-2-under`, `source-2-over` | twice `U` less 0.1 and plus 0.1 (a word of 2 to 4 characters, half a cell high) |
| `drift-28`, `drift-32`, `drift-40`, `drift-60` | 28, 32, 40 and 60 (drifts) |

Each step writes one `step` line at its start (`kind=hold` with `drift=0`, or `kind=drift` with
`drift=0.25`, and `secs=5`), and after it the page asks two questions, each answered with Y or
N: "did the characters flicker or change their look?" and "was any tile's character missing?",
written as the two answers `steady-<step>-flicker` and `steady-<step>-missing`, 1 for Y. So the
part writes 18 `step` lines and 36 answers.

Needs all eighteen `step` lines and all 36 answers. Numbers: `steps` (the count of `step`
lines, 18), `yes_flicker` and `yes_missing` (the count of answers of each question that are 1),
and for each step, under its name with each hyphen an underscore (`near-over` is `near_over`,
`chars-2-under` is `chars_2_under`), `<step>_cell` (the `cell` of its `step` line),
`<step>_flicker` and `<step>_missing` (its two answers). It **holds where every answer of the
part is 0**. It **fails** where any answer is 1, and then the note names each step that was
answered 1 on either question, by the step's own name with its hyphens (`near-over`), and says
which question: the words `flicker` and `missing`. Where it holds the note, if any, names no step.
It has no other rule: the `seen` lines and every reading below are in no rule of it.

### Outside every rule

These numbers are given in the result of statement 9 (where that result is given) and in no rule
of any statement: no verdict of statements 1 to 5 or 9 turns on one of them, and a session with
any number of `seen` lines, or none, or with lines of the kinds below, gives the verdicts that
the same session without them gives.

- **The owner's eye (the `seen` lines).** For each of the seven legs of the rule, `far`,
  `pinch-far`, `owner-far`, `full-28`, `pinch-near`, `pinch-through` and `owner-near`, under the
  leg's name with each hyphen an underscore, and for each kind, `flicker` and `gone`: the count
  of `seen` lines of that kind and leg as `<leg>_seen_<kind>`, and, since a result's numbers are
  single numbers and no list, the least, the median and the greatest `cell` among those lines as
  `<leg>_seen_<kind>_cell_min`, `<leg>_seen_<kind>_cell_median` and `<leg>_seen_<kind>_cell_max`
  (the median as for a leg's frames: for an even count the mean of the two in the middle). Where
  the count is 0 the three sides are 0. A leg's lines are counted by its name whether it was
  made again at full screen or not. These 56 numbers are always in statement 9's result.
- **The reading of the display.** From the `display` line, where it is there: `screen_width`,
  `screen_height`, `display_ratio` (its `ratio`), `panel_width`, `panel_height`, and
  `panel_per_drawn`, which is `panel_width` over `screen_width` times `display_ratio` where
  `panel_width` is above 0 and `0` where it is not (2560 over 1440 times 2 is 0.8889: a drawn
  pixel in panel pixels).
- **The shader's precision.** From the `precision` line, where it is there: `mediump_range`,
  `mediump_bits`, `highp_range`, `highp_bits`.
- **One view, drawn twice.** From the `twice` line, where it is there: `twice_glyphs`,
  `twice_ink_first` and `twice_ink_second` (the sums of `first` and of `second`) and
  `twice_diff_share_max`: for each glyph the share |second - first| over first (where first is 0:
  0 if second is 0 too, and 1 if it is not), and the greatest of them.
- **The counts where the near level is made again.** From each `rebuilt` line, under the leg's name
  with underscores (and `fullscreen_` before it where `again` is 1): each of its fourteen fields
  as `<leg>_<field>`, as `pinch_near_small_fit_max`.

A line of any of these kinds that is not in the session gives none of its numbers and no
`no result`: they are not parts that a statement needs.

## What the page draws

This is the form of the drawing that round four asks, in the words that the tests of the page's
files read, and the numbers that the page holds as constants. A test reads the page's own files
for them, and does not run the page. Each constant is written as `const NAME = <number>;` in one
of the files under `harness/F.6/app/page/` with a plain number, not an expression, and once.

- **The atlas (P1).** `SMALL_PT = 14` and `LARGE_PT = 56` in `atlas.js`: the smaller size is the
  height of the character that most words have in a cell of 28 px, and the larger is four times
  it, each times the pixel ratio. `SMALL_ALT_PT = 28` and `LARGE_ALT_PT = 112` are the other
  reading's sizes. The atlas has mipmaps (`autoGenerateMipmaps: true`, and no
  `autoGenerateMipmaps: false` anywhere), and a glyph is never drawn smaller than the size it is
  taken from without them. The font is the same share of its box at both sizes, `FONT_SHARE`
  (in `atlas.js`, from 0.6 to 0.87: the ink then stays within 86 in 100 of the box and clear of a
  tile's thin outline at a half-cell box), used for both, and no `0.92` stands in the font's size.
- **Where a glyph changes its source (P2).** `SOURCE_UP_PX` and `SOURCE_DOWN_PX`, in points of
  the glyph's height on the screen: a glyph is taken from the smaller size up to `SOURCE_UP_PX`
  and from the larger above it, and goes back to the smaller only under `SOURCE_DOWN_PX`, which is
  at most 0.9 times `SOURCE_UP_PX`. `SOURCE_UP_PX` is chosen by the builder with the mipmaps in
  mind, from 14 to 56 (the sizes of the atlas), and the builder says why in a comment beside it.
  The share of the box is the same, so the character does not change size at the change. One
  rule serves every glyph.
- **Where a level begins and ends (P3).** Each in a pair with the smaller size at which it goes
  again, so that a hand resting on a line does not make it blink: the near level from
  `LOD_CHAR_PX = 28`, back under `NEAR_OUT_PX = 27`; a tile's characters (a pattern's, a long
  word's) from a height of `CHARS_IN_PX = 14` px, back under `CHARS_OUT_PX = 13`; the squares
  of single characters from `LOD_CHARS_PX = 120`, back under `SQUARES_OUT_PX = 118`. This
  changes no level of file 08: it is how a level is held.
- **The owner's pinch (P4).** In `main.js`, `OWNER_NEAR_MIN_PX = 28` and `OWNER_NEAR_MAX_PX =
  160`: the half minute among the characters runs from 28 to 160 px, so the level at 120 is passed
  and not rested on, and `ownerLeg` is given these two for `owner-near`.
- **What stands on a square of its own (P5).** From `LOD_CHARS_PX` a character whose own state
  has a value gets a square in the scale's colour; the square is the character's whole box, and
  a character that stands on such a square is drawn in full Ink and not in an unmet word's pale
  ink. (File 08 is of two minds here and the owner is asked, Q83: this is the lead's
  recommendation, built so that the owner sees it.) Not read by a test of the page's files.
- **A pattern's tile (P6).** It shows its corner marks alone until its characters are 14 px high,
  which is at a cell of 35, 52.5 or 70 px, as section 4.6 has it (the owner is asked, Q81). The
  sentence of the owner's half minute among the characters that said "The tiles keep their
  characters however far you go." is gone, and the page says, in one sentence, that **a pattern's
  tile, the one with corner marks, shows the marks alone until its characters are 14 px high**.
  A word under its size is drawn as a tile further out is, its ground and outline or its dot as
  file 08 section 4.7 gives for its state. Not read by a test of the page's files beyond the
  sentence.
- **The sweeping leg (P7).** `full-28` keeps its path. The text shown during it, and the sheet,
  say that **the characters cannot be read in this part, and that it is watched for stutter
  alone**.
- **The owner's eye (P8).** The text shown while any leg or half minute runs names both keys: F
  for characters that flicker or change their look, G for characters that are gone. That text is
  the note of `leg` (the function that runs every leg, the half minutes among them) and the panel
  of `ownerLeg`, both in `main.js`, each of which has the key F beside the word `flicker` and the
  key G beside the word `gone`. The page
  handles them in a listener of its own and writes a `seen` line with `what=flicker` or
  `what=gone` for each press.
- **The sheet (P11).** `harness/F.6/README.md` gives, for the owner, one command for the session
  and one for the sleep part alone, each on one line, whole, to be run from the top of the
  repository, as `harness/F.6/app/target/release/f6-harness` and the same with `--sleep`
  after it (the application takes `--sleep`: the sleep part alone, as the key S on the
  introduction does). The section on the reckoning keeps its heading `## Working out the
  results`, and stays, for the lead; everything of the sheet above that heading is the owner's.
  There, no command begins with `cd` (every command is whole and is run from the top of the
  repository), and the words `mkdir` and `reckon.py` do not stand. It asks the owner, in the words
  "Make no folder and run no reckoning", to do neither; says, in the words "tell the lead", to tell
  the lead when the session is done; and says to have the adapter in and Low Power Mode off. The harness's last
  line on its standard output, at every end it brings about itself, is the full path of the
  session's folder, and nothing else on the line.
