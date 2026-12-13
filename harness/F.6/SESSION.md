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
- `answer name=<name> value=<0 or 1>`. The owner's answer. The names are `stutter-far`
  (statement 1), `stutter-near` (statement 2) and `sheet-back` (statement 4).
- `atlas max_texture=<px> side_small=<px> side_large=<px> side_both=<px>
  side_small_alt=<px> side_large_alt=<px> side_both_alt=<px> canvas_made=<0/1>
  upload_error=<0/1> texture_bytes=<n> glyph_ok=<0/1> pages=<n> draw_ms=<ms> ratio=<r>`.
  All in one line; here broken for reading. Once, written after the atlas that the drawing
  uses has been drawn and sent to the GPU. `glyph_ok` is 1 where the glyph read
  back was not blank. `pages` is the count of textures of the largest size that both sizes
  need where one does not hold them, and 1 where one does. `draw_ms` is the time to draw
  the atlas that the drawing uses and to send it to the GPU, to the end of the upload: where
  one texture does not hold the atlas, that is the time of all the pages, and never 0 for
  want of a canvas of the one texture's side.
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
`numbers` an object of numbers only, truths as 0 and 1. `note` is a sentence, where one is
named below, and the Chinese face's name where `face` stood in the log (statements 2 and 3).

**Lacking a part.** A statement is lacking where a leg or an answer or a line that it
needs is not in the session, or a leg of it has no frame at 1000 ms or later. It has no
result file, and the command prints a line beginning `sNNN no result` and the reason, on
its standard output. Statement 5 is lacking too where there are not ten `reply` lines of
each kind. Statement 1 is lacking too where a frame counted of `far` or of `pinch-far` has
no `tiles` (a log older than this form): it has no result file, and the line
`s001 no result` says in its reason that `tiles` is missing. A frame of the first second
without `tiles` does no harm, nor does one of `owner-far` or of any leg of statement 2.

**A scripted session** (`scripted=1`) gives no result file at all, and has no owner's part:
a scripted run has no half minute, no answer and no sleep. The command prints every number
that the lines present give, one line for each number, `sNNN <name> <value>`, as `s001
far_median_ms 16.0`, whether or not the statement is lacking some other part: the nine of
each leg present (and `far_tiles_min`, `pinch_far_tiles_min` where the frames counted of
those legs all have `tiles`), `stutter` or `sheet_back` where its answer is present, the numbers of
`full-28` and of `pinch-near` that statement 2 names where those legs are present, the
fields of the `atlas` line, of the `ink` line (`ink_small`, `ink_large`, under
`s002`), of the `context` line, and of the replies (each kind's four,
from the `reply` lines of that kind there are, where there is at least one). For each
part that is missing it prints one line `sNNN no result <part>`, where the part is a leg's
name, an answer's name, `atlas`, `ink`, `context`, `reply-json` or `reply-binary`, or `far-tiles` or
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

Needs the `atlas` line. Numbers: each field of the line as its own number, under its own
name (`max_texture` to `ratio`). It holds when `canvas_made` is 1, `upload_error` is 0,
`glyph_ok` is 1, and `side_both` is at most `max_texture`.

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
