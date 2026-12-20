# The log of a session of the harness `F.6`, and the reckoning that reads it (rounds 5a and 5b)

This file sets the form that the application writes and `reckon.py` reads, for the sheet of
file 08 as drawn from round five. It is the builder's contract: the tests of statement 6
(`acceptance/F.6/tool/test_s006_*.py`) write sessions in this form and read what the reckoning
makes of them, and the tests of statements 7, 8 and 10 read what the build and `--sheets-out`
write. Where this file and a test differ, the test is read again by its writer; where the builder
finds a form here that cannot be written, the builder says so and does not choose another. The
plan (`round-five-plan.md`, with this round's brief) says why each statement is what it is. The
earlier design's lines (`rebuilt`, `step`, `quarters`, `twice`, `ink`) and its legs are gone, and
the answers' names are written with underscores. Round 5b adds lines of its own, the statements 13
to 15, and the reckoning of several sessions at once; statement 17 is a test and has no number here. Where a
paragraph says "round 5a's" or "round 5b's" it names the round of the session that holds the lines it reads
(the first line of every session says which).

## A session and its lines

A session is a folder that holds one file, `session.log`: text in UTF-8, one line for each
fact, in the order the facts were made. The owner's sessions are written under
`data/harness/F.6/`. A scripted run started with `--into DIR` writes its folder under `DIR`.

- A line is a keyword, then fields, each `name=value`, separated by single spaces. A value
  holds no space: a space in a text, such as a face's name, is written `_`.
- A number is written in decimal with a full stop for a fraction, and never with a
  thousands mark or an exponent. A truth is `1` or `0`. A list is its items separated by
  commas, with no space.
- A blank line, a line that begins with `#`, a line of a keyword this form does not list,
  and a field this form does not list are all left out by the reader. The harness also
  writes lines for whoever reads the log (`renderer`, `error`, `context-event`, `input`,
  `sleep` and others), and the reckoning reads none of them.
- **Units.** `ms` is milliseconds. `px` is CSS px, which are points in the web view. A
  device px is a pixel of the screen, which has `ratio` of them to a px. `p` is the count
  of px that one unit of the sheet takes (file 08 sections 4.1, 4.6 and 4.7). A colour's
  channel is a level from 0 to 255.
- **A leg's lines.** A `leg` line begins a leg. Every `frame`, `cover` and `slid` line after
  it, up to the next `leg` line or the `done` line, belongs to that leg. Lines of other kinds
  may stand among them without ending the leg.

## The lines, in the order they first appear

Each kind is given with its fields, then what they mean, then one example line. The numbers
of the examples are made up, but for those the text itself gives (file 08 sections 4.7,
4.15 and 4.16), and the commit and the digest are placeholders of the right length.

**`session commit=<40 hex digits> scripted=<0 or 1> round=<5a, 5b, both or sleep>`.** The first
line, once. `commit` is the commit the harness was built on. `scripted=1` marks an agent's run,
which gives no result file. `round` says which round the session is of: `5a` for `--sitting 5a`,
`5b` for `--sitting 5b`, `both` for `--scripted`, which goes through the parts of 5a and then of 5b,
and `sleep` for `--sleep`. A line without `round` is read as `5a`, so that the log of the 5a sitting
stays valid. `round=both` is written only with `scripted=1`; the reckoning refuses a session that
pairs `both` with `scripted=0`. A session's **stamp** is the name of its folder, the moment it began
in UTC (`2026-12-20T13-35-25Z`), with `-2`, `-3` and so on after it where a folder of that name was
already there, and `-scripted` last for a scripted run. No line holds it. The reckoning names a
session by it in a result's note, and the made-up sessions of the tests are folders named by such a
stamp.
`session commit=d24f107e0c1b2a3948576a6b7c8d9e0f1a2b3c4d scripted=0 round=5b`

**`build tree_clean=<0 or 1>`.** Once. Whether the built tree held no uncommitted change.
`build tree_clean=1`

**`power source=<ac, battery or unknown> low_power=<1, 0 or unknown>
low_power_by=<foundation, pmset or none>`.** Once, as now. What was read as the harness
started: the power source, whether Low Power Mode is on, and where that came from. A session
by hand is on mains power with Low Power Mode off only where it says `source=ac low_power=0`.
`power source=ac low_power=0 low_power_by=foundation`

**`display screen_width=<px> screen_height=<px> ratio=<device px to a px>
panel_width=<pixels> panel_height=<pixels>`.** Once, as now. The screen and the panel's own
size, 0 where it could not be read.
`display screen_width=1440 screen_height=900 ratio=2 panel_width=2560 panel_height=1600`

**`precision mediump_range=<n> mediump_bits=<n> highp_range=<n> highp_bits=<n>`.** Once, as
now: `rangeMax` and `precision` of a fragment shader's `mediump` and `highp` floats.
`precision mediump_range=15 mediump_bits=10 highp_range=127 highp_bits=23`

**`stage kind=<file07 or counts> width=<px> height=<px> ratio=<r> window_width=<px>
window_height=<px> whole=<0 or 1>`.** Whenever the stage changes, before the legs drawn on
it. `kind=file07` is the stage of file 07 section 4.1, laid out in the window as unit F.1's
page lays it out, with the band beneath it. `kind=counts` is the stage of 1,400 by 813 px of
file 08 section 4.7, on which `most-wide` is drawn. `window_width` and `window_height` are
the window's own size, and `whole` is 1 where the window holds the stage whole. Every leg is
drawn on the stage of the last `stage` line before it.
`stage kind=file07 width=1083.6 height=657 ratio=2 window_width=1440 window_height=900 whole=1`

**`face name=<the face's name> file=<file name or none> bytes=<n> sha256=<64 hex digits or
none> glyphs=<n> covered=<n> missing=<n> loaded=<0 or 1> stand_in=<0 or 1>`.** Once.
`name` is the face the atlas was drawn with. `file` and `bytes` are the bundled face's file
and its size as the page loaded it; `sha256`, its digest, and `glyphs`, its count of
glyphs, are read from the note `face.txt` that `face.py` writes beside it. `covered` is the
count of code points from U+3400 to U+9FFF in `covered.txt`, and `missing` the count of
distinct characters of the three sheets that are not among them, or -1 where there is no
`covered.txt`. `loaded` is 1 where
the bundled face loaded and `document.fonts.check` found it. `stand_in` is 1 where a
scripted run, lacking the bundled face, drew with the system's face `PingFang SC` instead.
`face name=AR_PL_UKai_CN file=ukai-cn.ttf bytes=17153864 sha256=0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef glyphs=21436 covered=20531 missing=0 loaded=1 stand_in=0`

**`sheet name=<day, mid or full> tiles=<n> chars=<n> distinct=<n> squares=<n> threads=<n>
stitches=<n> marks=<n> regions=<n> lanes=<n> reach=<units> pool=<n> family_max=<n>
family_near=<n> faults=<n> make_ms=<ms> version=<12 hex digits>`.** Once for each sheet, as
Rust made it. `chars` counts the slots that hold a character; `distinct` the different
characters; `squares` the characters of words of two characters or more, which are the most
characters' own squares the sheet can have; `threads` and `stitches` as file 08 section 4.18
has them; `marks` the regions that have a mark; `regions` and `lanes` the rows of each;
`reach` the greatest distance from the middle to a corner of a block, in units; `pool` the
characters the made-up words were drawn from at the last build; `family_max` the most tiles
of one family, and `family_near` the size of the family whose size is nearest 100 (the
smaller of two). `faults` is the sum of the counts under `checks` in the sheet's file of
`--sheets-out`, which is 0 for a sheet placed without fault. `version` is the reply's
`content_version`.
`sheet name=mid tiles=13000 chars=29089 distinct=822 squares=28237 threads=28134 stitches=376 marks=47 regions=50 lanes=16 reach=213.9 pool=822 family_max=412 family_near=101 faults=0 make_ms=640 version=3f9a0c1e7b22`

**`trial what=<r8, mipmaps, instanced, range or cull> ok=<0 or 1> how=<word> ms=<ms>
frames=<n>`.** Once for each `what`, at every start (the plan's step 1). `r8`: a page of
4,096 by 4,096 in one channel was uploaded with no error. `mipmaps`: the web view made its
mipmaps, and levels 1 and 2 read back are within 4 levels of the means of level 0 over
squares of 2 and 4. `instanced`: one instanced batch of 60,000 rounded plates drew with a
shader of our own, with no error, and a pixel at the centre of a plate read back has its
colour. `range`: a run of instances was drawn from an offset, and only that run was drawn;
`how` names the first means that worked, in the plan's order (section 5): `texture` where
the shader read the instances from a texture at `gl_InstanceID` plus the run's first,
`attrib` where the attributes' offsets were set for the draw, and `none` where neither
worked. `cull`: the whole batch drawn with the shader putting what lies off the stage
outside the clip space. `ms` is the median frame time over `frames` frames of the means the
line names, 0 where it was not measured. `how` is `none` for the other kinds.
`trial what=range ok=1 how=texture ms=16.7 frames=120`

**`atlas max_texture=<device px> page_side=<device px> cell=<device px> glyph_px=<device px>
height=<units> pages=<n> glyphs=<n> bytes=<n> draw_ms=<ms> upload_ms=<ms> upload_ok=<0 or 1>
glyph_ok=<0 or 1> glyphs_read=<n> mip_ok=<0 or 1> mip_diff=<levels> ratio=<r>`.** Once.
`max_texture` is WebGL's `MAX_TEXTURE_SIZE`. `page_side` is the side of each page in device
px: 4,096, or `max_texture` where that is less. `cell` is the side of a glyph's cell in
device px, at most 105, so that 4,501 glyphs take three pages. `pages` counts the pages.
`upload_ok` is 1 where every page was uploaded and WebGL's `getError` gave none after it.
`glyph_px` is the size each glyph is drawn at,
`p_near` times `height` times `ratio`, and `height` the character's height it was drawn for:
0.92 units in a session of 5a as it was sat, and the constant 0.8 in every start from round 5b's
code on, when `glyph_px` is 76.8 and `cell` 92 on a screen of ratio 2. `glyphs` counts the glyphs drawn, the solid cell of statement 11 included.
`bytes` is what was uploaded for every page with its mipmaps, worked out from the format
and the sizes given to WebGL. `draw_ms` is the time of Canvas 2D's drawing, and
`upload_ms` that of the upload and the mipmaps. `glyph_ok` is 1 where `glyphs_read` glyphs,
one from each quarter of each page, read back at level 0 through their red channel, equal
the canvas's alpha within 1 level at every pixel. `mip_ok` is 1 where `mip_diff`, the
largest of the mean differences between levels 1 and 2 read back and the means of the
canvas's alpha over squares of 2 and 4, is at most 4.
`atlas max_texture=16384 page_side=4096 cell=100 glyph_px=88.32 height=0.92 pages=3 glyphs=4501 bytes=67108863 draw_ms=2310 upload_ms=95 upload_ok=1 glyph_ok=1 glyphs_read=12 mip_ok=1 mip_diff=1.3 ratio=2`

**`reply sheet=<mid or full> kind=<json or binary> ms=<ms> bytes=<n> rust_ms=<ms>
tiles=<n> threads=<n> same=<0 or 1>`.** One for each asking: ten of each kind for `mid` and
for `full`. `ms` is from the asking to the reply held as an object by the page; `bytes` the
reply's size; `rust_ms` the time in Rust from the command entered to its reply handed to
Tauri. `tiles` and `threads` are counted in the reply as the page holds it. `same` is 1
where the reply holds the same sheet as the first JSON reply of that sheet.
`reply sheet=full kind=json ms=212.4 bytes=16834410 rust_ms=31.2 tiles=60000 threads=128702 same=1`

**`open sheet=<day or mid> p=<p> whole_p=<p> how=<whole or middle> read_high=<p>
kept=<0 or 1>`.** How the sheet opens by file 08 section 4.7, on the stage in force and at
the values in force: written when the reading part first shows the sheet (`kept=0`), and
again for both sheets when the owner keeps the values (`kept=1`). `whole_p` is the whole
sheet's size, `read_high` the upper end of `read_px`, and `p` the size it opens at.
`open sheet=day p=8 whole_p=6.84 how=middle read_high=8 kept=0`

**`leg name=<name> sheet=<day, mid or full> hand=<0 or 1> read_low=<p> read_high=<p>
height=<units> unmet=<0 to 1> p_from=<p> p_to=<p> secs=<s> [rest_ms=<ms>]`.** Begins a leg. `hand` is 1
for a leg of the owner's fingers. `read_low` and `read_high` are the ends of `read_px` in
force, `height` the character's height and `unmet` the value of `unmet_ink`. `p_from` and
`p_to` are the leg's least and greatest `p`, as planned. `secs` is the leg's length: 0 for
a leg that runs by its frames or its reads (`pinch-steps`, `shader-check`), and the longest
allowed for `owner-read`, 600. The names are the plan's (section 3):
`owner-read`, `far-60k`, `pinch-60k`, `most-13k`, `most-60k`, `most-wide`, `owner-far`,
`owner-most`, `slide-far`, `slide-read`, `slide-near`, `pinch-steps`, `owner-steady`,
`owner-marks`, `shader-check` and `wake`. Round 5b's names are `events-60k`, `family-near`,
`family-far`, `family-max`, `pad-far`, `pad-most`, `owner-named`, `owner-named-12` and
`owner-family`, each with the sheet, `hand`, `p` and `secs` of the plan's section 3; in each
`read_low`, `read_high`, `height` and `unmet` are the constants 5.25, 7, 0.8 and 0.3.
`owner-named` and `owner-named-12` have `secs=0`, since they end by count. The line of `owner-family`
gains `rest_ms`, the value of `family_rest_ms` in force as the leg begins. The `leg` line of an owner's
leg of 5b is written only once the pad is held, after its `pad on=1` line.
`leg name=slide-read sheet=mid hand=0 read_low=6 read_high=8 height=0.92 unmet=0.5 p_from=7 p_to=7 secs=20`
`leg name=owner-family sheet=mid hand=1 read_low=5.25 read_high=7 height=0.8 unmet=0.3 p_from=6.125 p_to=48 secs=90 rest_ms=180`

**`frame at=<ms> ms=<ms> p=<p> cx=<units> cy=<units> calls=<n> plates=<n> chars=<n>
squares=<n> stitches=<n> signs=<n> marks=<n> uploads=<n> script_ms=<ms> sr=<0 to 1>
sm=<0 to 1> sq=<0 to 1> mk=<n> mkd=<0 to 1> mk_on=<n> mk_mid=<n> events=<n> touches=<n>
sel=<0 or 1> fam=<0 or 1> lag=<ms>`.** One for each frame after the leg's first. `at` is the time since the leg's first frame and `ms` the time since
the frame before, as the web view's frames give them. `cx` and `cy` are the point of the
sheet at the stage's centre. `calls` counts the frame's draw calls. `plates`, `chars`,
`squares`, `stitches`, `signs` and `marks` count the instances the frame's draws included,
batch by batch (file 08 section 4.15). `uploads` counts the frame's writes to a vertex or
index buffer or to a texture; writes to a uniform buffer are uniforms and are not counted.
`script_ms` is the script's time in the frame. `sr`, `sm` and `sq` are the strengths of the
characters by `read_px`, of all marks by `marks_px` and of the own squares by `squares_px`
(section 4.7). A mark's own strength is what is left of it after it gives way to its
neighbours by 4.7's rule, and its strength as drawn is `sm` times that. `mk` is the sum, over
every mark of the sheet, of its strength as drawn; `mkd` the largest change of one mark's strength as drawn
since the frame before; `mk_on` the marks with a strength over 0 whose disc touches the
stage; `mk_mid` those of them whose own strength lies strictly between 0.1 and 0.9. The last five are
round 5b's, and a `frame` line without one of them is read as having 0 there, so that every line of 5a
stays valid. `events` counts the channel's `scroll` and `magnify` messages that the page applied since
the frame before, the trackpad's or played; `touches` counts the pen's messages (`down`, `move`,
`up`, `cancel`) applied since the frame before; `sel` is 1 where the selection that this frame draws
differs from the one the frame before drew; `fam` is 1 where a family's lines were built and written to
the graphics chip in this frame, the one frame whose `uploads` a lighting may make over 0. `lag` is the
time from the frame's own timestamp to the moment its callback began, in ms to one decimal: it tells a
main thread that was busy from a frame that the display gave late. No rule reads `lag`.
`frame at=1016.7 ms=16.7 p=7 cx=12.25 cy=-3.5 calls=14 plates=5230 chars=11410 squares=0 stitches=212 signs=640 marks=0 uploads=0 script_ms=1.9 sr=0.5 sm=0 sq=0 mk=0 mkd=0 mk_on=0 mk_mid=0 events=0 touches=0 sel=0 fam=0 lag=0.4`

**`cover at=<ms> p=<p> tiles_need=<n> tiles_missing=<n> chars_need=<n> chars_missing=<n>
squares_need=<n> squares_missing=<n> stitches_need=<n> stitches_missing=<n>`.** For every
30th frame of a leg, written after the leg from the camera and the runs that frame drew,
which the page kept. `at` is that frame's. `tiles_need` counts the tiles whose block touches
the stage, found by testing every tile of the sheet and not through the squares of 4.15;
`chars_need` the slots of those tiles that hold a character, where `sr` is over 0;
`squares_need` their characters that have an own square, where `sq` is over 0;
`stitches_need` the stitches one of whose two tiles is among them, where `sr` is over 0.
Each `_missing` counts those needed that the frame's draws did not include.
`cover at=500.1 p=6.06 tiles_need=4912 tiles_missing=0 chars_need=10571 chars_missing=0 squares_need=0 squares_missing=0 stitches_need=270 stitches_missing=0`

**`slid at=<ms> what=<glyph, square, stitch, plate or mark> moved=<device px>
diff_max=<levels> ok=<0 or 1>`.** In the three `slide-` legs only, which move the sheet by a
whole number of device px in each frame. In the first frame at or after 1,000 ms and in
every 60th frame after it, the page reads back squares of 8 by 8 device px, one centred on a
thing of each kind `what` near the stage's centre, and compares each with the same square of
the sheet read in the read before, at the place the slide has moved it to. The first read of
a leg writes no line. `moved` is how far across the square moved between the two reads, in device px (the
slide also moves it half as far down), `diff_max`
the largest difference of one channel of one pixel, and `ok` is 1 where `diff_max` is at
most 3. A square about to leave the stage is replaced by another, whose first read writes no
line.
`slid at=2016.7 what=glyph moved=120 diff_max=1 ok=1`

**`shader what=<corner, inside, s20, s25, s30 or s40> p=<p> expect=<r,g,b> got=<r,g,b>
diff=<levels> ok=<0 or 1>`.** In the leg `shader-check` (statement 11). `corner` is a pixel
whose centre lies 0.03 units in from both sides of a plate's corner, and `expect` is Paper;
`inside` one 0.15 units in from both sides, and `expect` is the plate's own colour. `s20` to
`s40` are the centre of the atlas's solid cell drawn on a one-character word of the
frontier at 20, 25, 30 and 40 px to a unit, with `read_px` set to 20 to 40 for the check,
and `expect` is the plate's colour mixed toward Ink by the strength (255, 215, 128 and 0
on a Blank plate). `diff` is the largest difference of one channel; `ok` is 1 where it is at
most 3 for `corner` and `inside`, and at most 5 for the others.
`shader what=s25 p=25 expect=215,215,215 got=214,214,214 diff=1 ok=1`

**`look sheet=<mid or day> p=<p>`.** In a session that has the reading part, by hand or scripted, one
line: when Return ends the leg `owner-read` and the values are kept, and before the first of the two
questions (`readable` and `pale_readable`), the page shows the sheet `mid` on its middle, drawn still,
at the kept upper end of `read_px`, and writes this line, `sheet=mid` and `p` the `p` at which it is
drawn. Both questions are asked on that view. Statement 12 compares `p` with the answer
`read_px_high`. A session of round 5b writes up to two more, after its two `index` lines, each asked of
the owner by a question that statements do not read: `look sheet=mid p=7`, the sheet `mid` still on
its middle at 7 px to a unit, drawn from the atlas of 0.8, followed by the answer `readable_kept`; and
`look sheet=day p=3.5`, the sheet `day` on its middle at `p_far`, drawn still, followed by the answer
`marks_far_clear`. A scripted run writes both with no answer. The reckoning prints the two answers
(below) and no result reads them.
`look sheet=mid p=7.67`
`look sheet=day p=3.5`

**`set name=<read_px_low, char_height, unmet_ink, sheet or family_rest_ms> value=<number or day or
mid> at=<ms> p=<p>`.** One for each key that changed a value in the reading part: the new value,
the time since its leg's first frame, as a `frame` line's `at` counts, and `p` then. The
first frame after a `set` line is the first `frame` line after it in the file. A change of sheet has the sheet's name as its
value. In round 5b, `family_rest_ms` is written once for each press of `[` or `]` in `owner-family`
that changed the value: the new value, from 60 to 600 in steps of 30, `at` on the page's clock and
`p` then; a press at either end, which changes nothing, writes no line.
`set name=read_px_low value=5.75 at=48210.3 p=7.6`
`set name=family_rest_ms value=210 at=31250.4 p=12`

**`answer name=<name> value=<number>`.** Only in a session by hand. The owner's answers are
1 for Y and 0 for N: `readable`, `pale_readable`, `stutter_far`, `stutter_most`, `steady`,
`marks_clear` and `sheet_back`. The values kept at the end of the reading part are numbers:
`read_px_low`, `read_px_high` (in px to a unit), `char_height` (in units) and `unmet_ink`
(from 0 to 1). Round four's names were written with hyphens (`sheet-back`); every name is
now written with underscores, as the reckoning's numbers are. Round 5b's names, each 1 for Y and 0
for N, are `readable_kept`, `marks_far_clear`, `trial_vanished`, `trial_back`, `escape_back`,
`stutter_pad_far`, `stutter_pad_most`, `rest_not_late` and `slide_lit_nothing`, and one number,
`family_rest_ms`, the value kept at the end of `owner-family` in ms, written before the two questions
that name it.
`answer name=pale_readable value=1`
`answer name=family_rest_ms value=210`

**`seen what=<flicker or late> leg=<name> at=<ms> p=<p> cx=<units> cy=<units>`.** One for
each press of F (`flicker`: something blinks or flickers) or G (`late`: something comes
late, or appears or goes while the sheet only slides) while a leg runs. `at` is the time
since that leg began. Its `leg` may be any leg of 5b as well.
`seen what=late leg=owner-steady at=31207.5 p=33.1 cx=-40.25 cy=17`

**`context lost=<0 or 1> restored=<0 or 1> renewed=<0 or 1> renewed_ok=<0 or 1>
pixel_ok=<0 or 1> lock_screen=<0 or 1> no_context=<0 or 1>`.** Once, after the sleep part,
as now. `lost` is 1 where a `webglcontextlost` event was seen. `restored` is 1 where a
`webglcontextrestored` event came and the context is not lost. `renewed` is 1 where the
context was lost and not restored, so that the page made a new canvas, a new context and
the scene again from the arrays it keeps. `renewed_ok` is 1 where no renewal was needed, or
the renewed scene drew and `pixel_ok` is 1. `pixel_ok` compares a plate's pixel and a
glyph's pixel read back before the sleep and after it, each within 3 levels. `lock_screen`
is 1 where the page was hidden when it woke and was shown again later, as behind a lock
screen. `no_context` is 1 where no context could be had at all. The page writes them all.
`context lost=1 restored=1 renewed=0 renewed_ok=1 pixel_ok=1 lock_screen=0 no_context=0`

**`alone part=sleep`.** Once at most, as now: the session was the sleep part alone.
`alone part=sleep`

**Round 5b's lines.** The kinds that follow are written by a session of round 5b, and by the
5b part of a scripted run. Two clocks stand in them. A field named `at` or `lit_at`, or ending in
`_ms`, that measures a time within a leg is on the page's clock, counted from the leg's first frame,
as a `frame` line's `at` is. A field ending in `_at` that is said to be on the core's clock
(`shown_at`, `first_at`, `end_at`, `down_at`) is in ms on the application's clock, the clock of the
channel's events, and only differences of two such fields mean anything. A tile is named by its `node`
as `map_sheet`'s reply gives it, which holds no space; `none` stands for no tile. Lines made during a
leg (`select`, `target`, `early-touch`, `choice`, `family`, `pad`, `set`, `seen`, `played`, `first`)
stand among its `frame` lines in the order they were made. Lines made while no leg runs (the `pad` lines
of the trial, of the second short hold and of the hold before and the let-go after an owner's leg, a
`refused` line, a panel's answer) stand among the lines of the leg before them, by the rule of a leg's
lines, and say by their `at=none`, where they have an `at`, that no leg ran.

**`kept read_low=<p> read_high=<p> height=<units> unmet=<0 to 1> marks_low=<p> marks_high=<p>
p_far=<p> family_rest_ms=<ms> fade_ms=<ms>`.** Once, as 5b's parts begin, in a session of `5b` and
in a scripted run alike: the constants in force for every leg of 5b. It is the line that begins the
5b part of a scripted run. No statement reads it.
`kept read_low=5.25 read_high=7 height=0.8 unmet=0.3 marks_low=3.5 marks_high=5.25 p_far=3.5 family_rest_ms=180 fade_ms=150`

**`index sheet=<mid or full> steps=<n> hit_ms=<ms> chars=<n> family_ms=<ms> capacity=<n>
buffers_ms=<ms> near=<n> near_tile=<node> max=<n> max_tile=<node>`.** Once for each of `mid` and
`full`, as 5b's start makes its scenes: the size of the table of which tile holds each step and the
time to build it, the count of characters that have a family and the time to build the families'
index, the most lines that any one tile's families need and the time to make the buffers at that size,
the count of words of the family nearest a hundred and the tile the legs `family-near` and `family-far`
select, and the same of the largest family. No statement reads it.
`index sheet=full steps=530450 hit_ms=21.4 chars=4500 family_ms=96.2 capacity=1406 buffers_ms=1.8 near=100 near_tile=w04711 max=437 max_tile=w00012`

**`first leg=<name> gap_ms=<ms> script_ms=<ms>`.** One in each leg of round 5b, written when the leg's
second frame has come: `gap_ms` is the time from the leg's first frame callback to its second, and
`script_ms` the script's own time in the first. A frame's line is written only from a leg's second
frame, so that a stall where a leg begins would be invisible without it. No rule reads it; the
reckoning prints the largest `gap_ms` of the sessions it is given.
`first leg=family-far gap_ms=31.2 script_ms=4.8`

**`pad on=<1 or 0> cause=<word> trial=<0 or 1> at=<ms or none>`.** Whenever the application says on the
channel that the pad was held or let go, as the page hears it. `cause` with `on=1` is `key` (the key
T); with `on=0` it is `escape`, `trial`, `idle`, `focus`, `sleep`, `page`, `closed`, `exit` or
`watcher_lost`. `trial` is 1 for the trial's hold and its end. `at` is the time on the page's clock where
a leg runs, else `none`: the trial's lines, those of the second short hold, and the `on=1 cause=key`
before an owner's leg and the `on=0 cause=page` after its last frame are written while no leg runs and
say `at=none`. Only a line with `on=0`, a number for `at` and a cause other than `page` cuts a leg short
(below). A scripted run never writes `on=1`.
`pad on=0 cause=escape trial=0 at=14210.6`
`pad on=0 cause=page trial=0 at=none`

**`refused why=<text>`.** Where the application refused a hold, with its reason, spaces as `_`
(`the_page_did_not_ask_for_the_pad` for a T pressed where no panel asked for it). In a scripted run it
follows the T played into the key monitor's function. No statement reads it.
`refused why=the_page_did_not_ask_for_the_pad`

**`select at=<ms> leg=<name> what=<tile or none> tile=<node or none> by=<down, move, cancel or script>
p=<p>`.** At each change of the selection, in a leg. `by` is what changed it: the pen's `down` or `move`,
a `cancel` that put back what was selected when the touch began, or the page's own `script`, which
selects the tile in the family legs, lets it go there, and clears the selection (`what=none`) before
each named tile is shown. An `up` never changes the selection and writes none. A touch that lands on the
tile already selected writes none.
`select at=5210.4 leg=owner-family what=tile tile=w01188 by=move p=12`

**`target n=<1 to 20> leg=<owner-named or owner-named-12> tile=<node> chars=<n> w=<units> h=<units>
mm_w=<mm> mm_h=<mm> shown_at=<core ms> p=<p>`.** When a named tile is shown. `chars` is the count of its
characters, `w` and `h` its block's width and height in units (`h` is always 2), `mm_w` and `mm_h` the
same in millimetres of the trackpad, whose 127 by 77 mm the stage stands for (`w x p x 127 / stage
width` and `h x p x 77 / stage height`), and `shown_at` the application's clock, asked after the frame
that shows the tile was presented.
`target n=3 leg=owner-named tile=w05521 chars=2 w=3 h=2 mm_w=2.154 mm_h=1.437 shown_at=812455.2 p=6.125`

**`early-touch n=<1 to 20> leg=<name> down_at=<core ms> shown_at=<core ms> why=<soon or down>`.** A touch
too soon to be a choice: `soon` where its `down` came under 300 ms after `shown_at`, `down` where the pen
was already down when the tile was shown. It is no choice, and the reckoning counts no such line.
`early-touch n=3 leg=owner-named down_at=812601.0 shown_at=812455.2 why=soon`

**`choice n=<1 to 20> leg=<name> target=<node> selected=<node or none> right=<0 or 1> how=<lift or
cancel> shown_at=<core ms> first_at=<core ms> end_at=<core ms> time_ms=<ms> slid=<0 or 1>
first=<node or none> off_units=<units> off_mm=<mm> p=<p>`.** Once a choice ends. `selected` is what the
selection held when it ended: what the lift kept, or for a cancel what the selection went back to.
`right` is 1 where `how` is `lift` and `selected` is `target`; a cancel is never right. `time_ms` is
`end_at` less `shown_at`. `slid` is 1 where the selection changed between the `down` and the end.
`first` is what the `down` selected. `off_units` is the distance from the `down`'s point to the nearest
point of the target's block, in units (0 inside it), and `off_mm` the same in millimetres of the
trackpad. The reckoning reads `right`, `how`, `time_ms`, `slid`, `off_units` and `off_mm` as the line
gives them and works none of them out again.
`choice n=3 leg=owner-named target=w05521 selected=w05521 right=1 how=lift shown_at=812455.2 first_at=813020.7 end_at=814388.1 time_ms=1932.9 slid=1 first=w05470 off_units=14.2 off_mm=10.2 p=6.125`

**`family lit_at=<ms> arrive_ms=<ms or none> build_ms=<ms> leg=<name> tile=<node> families=<n>
words=<n> threads=<n> bars=<n> knots=<n> rest_ms=<ms> p=<p> by=<touch or script> whole=<0 or 1>`.** One
for each lighting, written when its families arrive in full or when they begin to leave before that.
`lit_at` is the page's time of the frame in which the rest ended and the lines were built (the same
clock as a `frame` line's `at`); `arrive_ms` the `at` of the first frame drawn with the families at full
strength, less `lit_at`, or `none` where they never were (`whole=0`); `build_ms` the script's time to
build the lines and write them to the chip; `families` the count of the tile's characters whose
families lit; `words` the count of distinct tiles in them together, the selected one included;
`threads`, `bars` and `knots` the lines built; `rest_ms` the `family_rest_ms` in force and `p` the
frame's; `by` is `touch` where a finger made the selection and `script` in the family legs.
`family lit_at=1480.3 arrive_ms=150.2 build_ms=2.4 leg=family-far tile=w04711 families=1 words=100 threads=99 bars=99 knots=181 rest_ms=180 p=0.697 by=script whole=1`

**`played what=<events, touches or key> leg=<name or none> n=<n>`.** Where the harness made something up,
once for each batch it played. For whoever reads the log; no statement reads it.
`played what=events leg=events-60k n=2400`

**`panel title=<the panel's title> key=<key>`.** Only in a scripted run: a panel passed by
itself, by the key named. The titles are the builder's, and no statement of 5a reads them.
`panel title=Speed:_the_largest_sheet key=Enter`

**`done`.** The last line of a session that went through to its end. It has no field.
`done`

**Two lines for whoever reads the log, which no statement reads.**
**`input leg=<name> slides=<n> pinches=<n> [touches=<n>]`.** Once at the end of a leg of the owner's
fingers, and of `owner-read`: how many slides and how many pinches the leg took. The line of a leg with
the pad (`pad-far` and `pad-most`) has `touches` as well, how many of the pen's messages (`down`, `move`,
`up`, `cancel`) the leg took, since that leg's hook counts them; the other lines have no such field.
`input leg=pad-far slides=212 pinches=95 touches=2`
**`trial-touch touched=<0 or 1> [x=<0 to 1> y=<0 to 1> after_ms=<ms>]`.** Once, in the trial: after the
pad is held, the screen asks for one touch near the trackpad's lower left corner. A touch in the first
`trial_grace_ms` (1,000 ms) after the screen is shown is not judged, and the first judged `down` after
that gives `touched=1`, with its `x` and `y` (pad coordinates from the upper left, as the channel gives
them) and `after_ms`, the time from the screen shown to the touch; where none came before the hold ended,
the line is `touched=0` alone. Only a session by hand has it, since a scripted run's T is refused.
`trial-touch touched=1 x=0.12 y=0.86 after_ms=2310.4`

## The legs

The names are the plan's (section 3), and the reckoning reads these and no other: `shader-check`,
`owner-read`, `far-60k`, `pinch-60k`, `most-13k`, `most-60k`, `most-wide`, `owner-far`,
`owner-most`, `slide-far`, `slide-read`, `slide-near`, `pinch-steps`, `owner-steady`,
`owner-marks` and `wake`, and round 5b's `events-60k`, `family-near`, `family-far`, `family-max`,
`pad-far`, `pad-most`, `owner-named`, `owner-named-12` and `owner-family`. A leg of round 5a stands once
in a session. A leg of round 5b may stand more than once: an owner's leg that the pad was let go in is
run again whole, from a new `leg` line of the same name, and the reckoning takes one of them (below). In
a number's name a hyphen is written as an underscore: `far-60k` is `far_60k`, `slide-read` is
`slide_read`, `owner-named-12` is `owner_named_12`.

## The order of a session

A session of `round=5a` is as the 5a sitting wrote it (the `look` line before the two questions of the
reading part, the sleep part last but `done`). A session of `round=5b` holds, in this order: `session`,
`build`, `power`, `display`, `precision`, `stage`, `face`, the three `sheet` lines, the `trial` lines,
`atlas`, `kept`, the two `index` lines; with the owner's yes to the plan's question O5, a `look` line and
the answer `readable_kept`; the second `look` (the sheet `day`) and the answer `marks_far_clear`; the
legs `events-60k`, `family-near`, `family-far` and `family-max`; the `pad` lines of the trial and the
answers `trial_vanished` and `trial_back` (and with O2 a second `pad` pair and `escape_back`); the leg
`pad-far` with the answer `stutter_pad_far`; `pad-most` with `stutter_pad_most`; `owner-named` with its
twenty `target` and `choice` lines (and `owner-named-12` with O1); `owner-family` with its `set` lines
and the answers `family_rest_ms`, `rest_not_late` and `slide_lit_nothing`; and `done`. Each leg of the
owner's is preceded by a `pad on=1 cause=key at=none` line and followed by a `pad on=0 cause=page at=none`
line. A leg cut short is followed by its `pad on=0` line with a number for `at`, and then, where the
owner runs it again, by a `pad on=1 cause=key at=none` line and the whole leg once more. A `refused` line
may stand wherever the owner pressed T where no panel asked for it. No `reply` line and no `shader-check`
leg is written in 5b.

A scripted run (`round=both`) holds 5a's lines as now, with the `session` line saying `round=both`
and `scripted=1`; then 5b's lines in the order above from the `kept` line on, in their short forms: the
legs of the plan's section 8, the `look` lines with no answer, `played` lines, a `refused` line after the
played T, `panel` lines, no `pad on=1`, no `answer`; then `done`. The start lines (`session` to `atlas`)
are written once.

## The reckoning

    python3 harness/F.6/reckon.py --session <folder> [--session <folder> ...] --results <folder> [--replace N[,N...]]

`--session` is given once for each session, one at least, and `--results` once; the folders exist. With
either left out, the command writes nothing and ends with a status other than 0. It reads
`<session>/session.log` of each, writes only into the results folder, changes nothing under
`harness/F.6/`, nothing in the folder it is run from and nothing in a session's folder, and ends with
status 0 where it read the logs, whatever the verdicts. It covers statements 1 to 5, 9 and 11 to 16. A
log with no `session` line has no result for any statement: for each of those twelve the command prints
`sNNN no result session`.

### Several sessions

**The rounds.** Each session's `session` line gives its round (`5a` where it has none), and a session's
stamp is its folder's name. The command refuses, with status 2, a sentence on standard error, nothing
written to the results folder and nothing printed as a result: two sessions of one round; a scripted
session (`scripted=1`) beside any other session; and a session of `round=both` with `scripted=0`. The
order of the `--session` words decides nothing: the rounds do.

**What each statement takes from which round.**

| Statements | Parts from |
|---|---|
| 3, 5, 11, 12, 16 | round 5a (a scripted run's 5a parts in a run of `both`) |
| 4 | the session of round `sleep` where one is given, else round 5a |
| 1, 2, 9 | round 5a and round 5b, as their rules say: a 5a leg and answer from the session of 5a, a 5b leg and answer from the session of 5b, and nothing from whichever session happens to hold a line of that name |
| 13, 14, 15 | round 5b |

A statement whose round is not among those given prints `sNNN no result round-5b (no session of round 5b
was given)` (or `round-5a`, naming the first round that is lacking, 5a before 5b) and writes nothing. A
session of `round=both` stands for both rounds, and gives no result file (below).

**Power** bars statements 1, 2 and 15 (see "Mains power") where any session by hand that they draw on
was off mains power or had Low Power Mode on, or has no `power` line.

**The commit and the note.** A result's `commit` is that of the session of round 5b where the statement
draws on one, else that of the one session it draws on (the order of the rounds decides, and neither the
clock nor the order of commits in git). Where a result draws on two sessions (statements 1, 2 and 9 when
a session of each round is given), its note begins "Its parts come from two sessions: round 5a's of
{stamp} on {commit} and round 5b's of {stamp} on {commit}." with each stamp and each commit as the
sessions have them, and its numbers gain `sessions`, 2. A result drawn from one session has no
`sessions` number, and none is printed in a scripted run.

**A leg cut short.** The reckoning takes, of each leg name, the last leg that is present (it has at
least one frame counted) and was not cut short. A leg is cut short where, among its lines (every line from
its `leg` line to the next `leg` line or `done`, whatever field `leg=` a line carries), stands a `pad` line
with `on=0`, a number for `at` and a cause other than `page`. A `pad` line with `at=none`, whatever its
cause, cuts nothing: the `on=1 cause=key` before an owner's leg, its `on=0 cause=page` after the last
frame, the trial's lines and those of the second short hold. A leg cut short is run again whole, so
that no leg's lines are joined to another's: each statement reads the lines of the one leg it takes,
the `select`, `target`, `choice`, `family` and `set` lines included, and every other leg of that name is
as if it were not in the log. Where every leg of a name was cut short or is not present, the part is
missing. This holds for every leg, those of 5a (each of which stands once) among them.

**Existing results.** The command writes no result over a file that differs from it unless the statement
is named in `--replace`, a list of statement numbers separated by commas, each written with or without
leading zeros (`9`, `009`, `9,13`). For each statement that has a result the line printed is:

- `sNNN holds <path>` or `sNNN fails <path>` where no file was there, or where the statement is named
  and the file differs: the result is written;
- `sNNN unchanged <path> (<verdict>)` where the file's JSON, read, equals this reckoning's result: the
  file is left;
- `sNNN kept <path> (it differs from this reckoning; give --replace NNN to write it)` where the file
  differs and the statement is not named: the file is left. `NNN` is the statement's number in three
  digits.

`<path>` is the result file's path under the results folder as it was given. The words `holds` and
`fails` open a line only where a verdict was written. A statement with no result prints its `no result`
line and leaves any file that is there. Statements 3, 4, 5, 11, 12 and 16 come out the same from the
same session.

**Lines for the lead.** After every other line, in a run that wrote results and in a scripted run alike,
the command prints these lines, `read <name> <value>`, which no statement reads and no result file
holds: `read readable_kept <0 or 1>` and `read marks_far_clear <0 or 1>`, each where a session holds an
answer of that name; `read first_gap_max_ms <ms>`, the largest `gap_ms` among the `first` lines of the
sessions given, where there is one; and, for each leg of round 5b that is taken, `read
lag_max_ms_<leg> <ms>`, the largest `lag` among all the frame lines of that leg (0 where none has the
field), with the leg's hyphens written as underscores.

**A leg's numbers.** Frames with `at` under 1000 are left out of everything but what a rule below
says of "every frame" (a frame with `at=1000` is in). Of the rest, in a leg named `far-60k`, the
numbers are named with the leg's name, a hyphen written as an underscore, and then a name from
this list, as `far_60k_median_ms`:

- `median_ms`: the median of the `ms`, which for an even count is the mean of the two in the middle.
- `p95_ms`, `p99_ms`: the percentile by rank: sort the `ms` and take the one at place ceiling of
  (p times the count over 100), counting from 1.
- `over_20_share`: the frames with `ms` over 20 (strictly), over the count, as a fraction from 0 to 1.
- `over_42_frames`: the count of frames with `ms` over 42 (strictly).
- `longest_ms`, and `frames` (the count counted).
- `plates_min`: the least `plates`, and `chars_max`: the most `chars`, among the frames counted.

A leg is **present** where it has a `leg` line and at least one frame counted. A leg with no frame
at 1000 ms or later is a part that is missing. The exceptions are said where they are: the lightings of
statement 15 read every frame, those of the first second among them, and so its family legs
(`family-near`, `family-far` and `family-max`) are read whole: the leg taken is the last not cut short that
is present and, where none of its name is, the last not cut short with its `leg` line and the frames it has,
of whatever `at`. A family leg therefore counts as present by its `leg` line and one frame, though no frame
of it is at 1000 ms.

**The frame rule** for a leg: `median_ms` at most 17, at most 5 in 100 of the frames over 20 ms
(the count over 20 ms times 100 at most 5 times the count of frames, in whole numbers), and
`over_42_frames` at most 2. Where a rule says that a leg "meets the frame rule", that is all it
asks of the times.

**Decimals.** A change between two written values is worked out on the decimals as written and
rounded to nine places before it is compared with a bound, so that 0.7 and 0.8 differ by 0.1 and
not by 0.10000000000000009.

**A result** is `<results>/sNNN.json` (`s001.json`), the form of `acceptance/README.md`: `unit` is
`"F.6"`, `statement` the number, `verdict` `holds` or `fails`, `commit` the session's, and
`numbers` an object of numbers only, truths as 0 and 1, each a single number and never a list.
`note` is a sentence, where one is named below. The files that the reckoning writes are `s001.json`
to `s005.json`, `s009.json`, `s011.json` to `s016.json`; statement 17 is a test and has no result of
the reckoning. A result is written once its statement is not lacking a part; a verdict of `fails` is a
result too.

**Lacking a part.** A statement is lacking where a part that it needs, which each statement
below names, is not in the session. It has no result file. For a session by hand the command
prints, for each lacking statement, one line `sNNN no result <part> (<the reason>)` on its
standard output, naming the first part missing in the order the statement lists them; what
follows the part is free. The other statements are reckoned as they were, so a session that
lacks one part of statement 1 still gives the rest their results.

**Mains power** (statements 1, 2 and 15). A session by hand whose `power` line does not say
`source=ac low_power=0`, or that has none, has no result for the statements that draw on it among 1, 2
and 15, whatever its other lines: the command prints `s001 no result power (...)`, `s002 no result power
(...)` and `s015 no result power (...)`, and this comes before any part that is missing. Statements 1
and 2 draw on both sessions and are barred by either; 15 draws on the session of round 5b alone. The
other statements do not read the `power` line.

**A scripted session** (`scripted=1`, a run of `round=both`) gives no result file at all and has no
owner's part: it runs no owner's leg but `owner-read`, which it plays by presses that write the `set`
lines and the `open` lines (plan section 9), and it writes no answer and does not sleep; of round 5b
it runs the short legs of the plan's section 8. The command prints the numbers of
every statement as far as the lines present give them, one line for each number, `sNNN <name>
<value>`, as `s001 far_60k_median_ms 16.0`, whatever the `power` line says and whether or not
the statement is lacking some other part: where a number is worked out over several legs or
lines (`cover_missing`, `uploads_max`), it is worked over the ones present. For each part that
is missing it prints one line `sNNN no result <part> (...)`, where the part is as the statement
names it. It prints no line `no result power`. The statements and the names of the numbers are
those of the result, a statement's numbers being printed even where its verdict could not be
given.

### Statement 1: the largest sheet drawn far out

Needs, from round 5a, the legs `far-60k`, `pinch-60k` and `owner-far` and the answer `stutter_far`, and,
from round 5b, the legs `events-60k` and `pad-far` and the answer `stutter_pad_far`; the parts are named
`far-60k`, `pinch-60k`, `owner-far`, `stutter_far`, `events-60k`, `pad-far` and `stutter_pad_far`, in
that order. Numbers: the nine of each of the five legs; `stutter_far` and `stutter_pad_far` (the answers);
`pinch_60k_far_frames`, the count of frames counted of `pinch-60k` whose `p` is under the `read_low` of
the leg's `leg` line (strictly), and `pinch_60k_far_plates_min`, the least `plates` among those frames, 0
where there are none; `events_60k_far_frames` and `events_60k_far_plates_min`, the same of `events-60k`
by its own `read_low`; and `sessions`, 2.

It **holds** where the five legs each meet the frame rule, `far_60k_plates_min` is 60000,
`pinch_60k_far_frames` and `events_60k_far_frames` are each at least 1, `pinch_60k_far_plates_min` and
`events_60k_far_plates_min` are each 60000 (the plates of `pad-far` and of `owner-far` are in no rule),
and `stutter_far` and `stutter_pad_far` are each 0. Otherwise it fails. The note says that the speed was
measured on mains power with Low Power Mode off. Where the `trial` line of `range` has `ok=0`, the note
says besides, in the words `culled in the shader` and `not 4.15's means`, that the batches were drawn
whole and culled in the shader, which is not file 08 section 4.15's means, and that the lead tells the
owner. Where it has `ok=1`, or there is no such line, those words are not in the note.

### Statement 2: the most characters on the stage

Needs, from round 5a, the legs `most-13k`, `most-60k`, `most-wide` and `owner-most` and the answer
`stutter_most`, and, from round 5b, the leg `pad-most` and the answer `stutter_pad_most`, each of the
five legs with at least one `cover` line (the part `cover` otherwise, where a leg that is present has
none); the parts are named `most-13k`, `most-60k`, `most-wide`, `owner-most`, `pad-most`, `cover`,
`stutter_most` and `stutter_pad_most`, in that order. Numbers:

- the nine of each of the five legs;
- for each of the five legs, `<leg>_tiles_need_max` and `<leg>_chars_need_max`: the most
  `tiles_need` and the most `chars_need` of its `cover` lines (all of them, whatever their `at`);
- `most_wide_need` and `most_wide_chars_need`: `tiles_need` and `chars_need` of the first
  `cover` line of `most-wide` in the file, to be set beside file 08 section 4.7's 3,708 tiles and
  7,976 characters;
- `cover_missing`: the sum, over every `cover` line of the five legs, of the four fields
  `tiles_missing`, `chars_missing`, `squares_missing` and `stitches_missing`;
- `stutter_most` and `stutter_pad_most` (the answers);
- `sessions`, 2;
- the nine numbers of the leg `slide_read`, where that leg is present. They are in no rule, and
  the leg's absence is no part missing.

It **holds** where the five legs each meet the frame rule, `cover_missing` is 0 and `stutter_most` and
`stutter_pad_most` are each 0. The note says that the speed was measured on mains power with Low Power Mode off, and, as
for statement 1, the words `culled in the shader` and `not 4.15's means` where the `trial` line of
`range` has `ok=0`. It says besides, in every case, that `most_wide_need` and `most_wide_chars_need`
are `what the stage itself touches` with the sheet's middle `at its centre`, and that file 08 section
4.7's `3,708` tiles and `7,976` characters are `the most over the trial's slide`, counted `with a
margin` round the stage. It does not call the two the same view: the words `same view` and `per cent`
are not in it.

### Statement 3: the atlas

Needs the `face` line, the `trial` lines of `r8` and of `mipmaps`, and the `atlas` line; the parts
are named `face`, `trial` and `atlas`. Numbers: each of the sixteen fields of the `atlas` line
under its own name (`max_texture`, `page_side`, `cell`, `glyph_px`, `height`, `pages`, `glyphs`,
`bytes`, `draw_ms`, `upload_ms`, `upload_ok`, `glyph_ok`, `glyphs_read`, `mip_ok`, `mip_diff`,
`ratio`); `bytes_per_page`, which is `bytes` over `pages` (0 where `pages` is 0); `face_loaded`,
`face_stand_in` and `face_missing` (the `loaded`, `stand_in` and `missing` of the `face` line);
and `trial_r8_ok` and `trial_mipmaps_ok`.

It **holds** where `max_texture` is at least 4096, `page_side` is 4096, `glyphs` is at least 3000,
`pages` is at least 1 and at most 3, `bytes_per_page` is at most 23000000, `upload_ok`,
`glyph_ok` and `mip_ok` are 1, `trial_r8_ok` and `trial_mipmaps_ok` are 1, `face_loaded` is 1,
`face_stand_in` is 0 and `face_missing` is 0. The note names the face as the `face` line has
it, with each `_` written as a space (`AR PL UKai CN`), and says, in the words `worked out from
what was uploaded`, that `bytes` is worked out from what was uploaded, since a page cannot read
the web view's own memory.

### Statement 4: a lost context after sleep (kept)

Needs the `context` line, the answer `sheet_back` and, except where `no_context` is 1, the leg
`wake`; the parts are named `context`, `sheet_back` and `wake`. Where `no_context` is 1 and the
leg is missing, the statement is not lacking: it fails, with the note below, and its numbers are
the eight of the context and the answer without the three of the leg. Where the leg is there, its
three are given as usual, whatever `no_context` is. Numbers: `context_lost`, `context_restored`,
`context_renewed`, `renewed_ok`, `pixel_ok`, `lock_screen`, `no_context` and `sheet_back` (the
answer); and from the leg `wake_median_ms`, `wake_over_20_share` and `wake_longest_ms`. It **holds**
where `sheet_back` is 1, `pixel_ok` is 1, `context_renewed` is 0 and `no_context` is 0. The leg is
in no rule. Where `no_context` is 1 the note names section 6 of file 08, and where `context_renewed`
is 1 it names section 7 (in the words `section 6` and `section 7`). Those words stand in the note
only in the cases named: `section 6` only where `no_context` is 1, `section 7` only where
`context_renewed` is 1, and where neither is 1 the note has no `section` in it. Where the session has the line
`alone part=sleep`, the note says besides, in the words `squares alone` and `no atlas held`,
whatever the verdict, that the machine slept with the squares alone and no atlas held; a session
without it has no such words, and a line with another `part` is as no line. That line adds to the
note and changes no number and no verdict. Where the `context` line has `lost=0`, the note says besides,
in the words `No context was lost in the session` and `forced loss`, that no context was lost in the
session, so that the coming back of a lost one rests on the scripted run's forced loss; a line with
`lost=1` has neither phrase in the note. That sentence too changes no number and no verdict. Where a
session of round `sleep` is given, statement 4 reads that session's lines alone (its commit is that
session's); its `alone part=sleep` line says `squares alone` as before.

### Statement 5: the reply of the largest sheet

Needs the `sheet` line of `full` and ten `reply` lines of `sheet=full` for each kind, `json` and
`binary`; the parts are named `sheet`, `reply-json` and `reply-binary`. Numbers, for the `json`
lines of `full`: `reply_median_ms` and `reply_longest_ms` (of `ms`; the median of an even count is
the mean of the two in the middle), `reply_bytes` (the largest `bytes`) and `reply_rust_ms` (the
median of `rust_ms`); the same four for `binary` as `binary_median_ms`, `binary_longest_ms`,
`binary_bytes` and `binary_rust_ms`; the same eight of `mid`'s lines, each with `mid_` before it, as
`mid_reply_median_ms`, for each kind of which `mid` has at least one line (they are in no rule,
and their absence is no part missing); and `mismatches`, the count of the `full` lines (twenty
counted at most, of both kinds) whose `tiles` or `threads` is not that of the `sheet` line of
`full`, or whose `same` is not 1. A line beyond the tenth of a kind is read too.

It **holds** where `mismatches` is 0 and `reply_longest_ms` is at most 250. The note says, in the
words `widened pool`, that `full` is made from the widened pool of characters and `mid` and `day`
are not.

### Statement 9: nothing blinks, nothing comes late

Needs a session of each round (no leg of 5b is a part of it: `upload_frames` and the `seen` counts take
the legs of 5b that are there), the legs `slide-far`, `slide-read` and `slide-near`, each with at least one `slid` line
(the part `slid` otherwise), the leg `pinch-steps` with at least two `frame` lines of any `at`,
and the answer `steady`; the parts are named `slide-far`, `slide-read`, `slide-near`, `slid`,
`pinch-steps` and `steady`. A **slide leg** is one of the first three. Numbers:

- `slide_changed_frames`: over the frames counted of the three slide legs, the count of those
  whose `sr`, `sm`, `sq` or `mk` differs from the leg's first frame counted, or whose `mkd` is not 0;
- `slid_lines`, `slid_not_ok` and `slid_diff_max`: over every `slid` line of the three slide legs,
  their count, the count with `ok` not 1, and the greatest `diff_max` (0 where there is none);
- `cover_missing`: the sum, over every `cover` line of the three slide legs, of the four `_missing`
  fields, as for statement 2;
- `upload_frames`: over every `frame` line of every leg of both rounds but `wake` (the frames of the
  first second included; the legs of 5a from the session of 5a and those of 5b from the session of 5b),
  the count of those with `uploads` over 0, except in the leg `owner-read` the first `frame` line after
  each `set` line of `name=sheet`, and except in any leg the frames with `sel=1` or `fam=1` (the frames
  in which the selection changes or a family's lines are built);
- `pinch_steps_change_max`: over successive `frame` lines of `pinch-steps` (all of them), the
  greatest absolute change of `sr`, `sm` or `sq` from one to the next; and `pinch_steps_mkd_max`,
  the greatest `mkd` of the leg's frames;
- `steady` (the answer);
- `sessions`, 2;
- `seen_<kind>_<leg>`, for each kind `flicker` and `late` and each of the twenty-five legs of both
  rounds, the leg's name with underscores: the count of `seen` lines of that kind and leg (50 numbers,
  each 0 where there is none), the lines of a leg of 5a read in the session of 5a and those of a leg of 5b
  in the session of 5b. A `seen` line with another kind or another leg is left out.

It **holds** where `slide_changed_frames`, `slid_not_ok`, `cover_missing` and `upload_frames` are
each 0, `pinch_steps_change_max` and `pinch_steps_mkd_max` are each at most 0.1, and `steady` is 1.
The `seen` lines and `slid_diff_max` are reported and are in no rule: a session with any number of
`seen` lines gives the verdict that it gives without them.

### Statement 11: the shader

Needs the leg `shader-check` (a `leg` line is enough; it may have no frame) and the six `shader`
lines, one of each `what` (where a `what` stands twice the last stands); the parts are named
`shader-check` and `shader`. Numbers: for each of `corner`, `inside`, `s20`, `s25`, `s30` and `s40`,
`<what>_diff` and `<what>_ok` (the line's `diff` and `ok`); `shader_ok_count`, the count of the six
whose `ok` is 1; and `uploads_max`, the greatest `uploads` of the frames of `shader-check`, all of
them, 0 where there is none. It **holds** where `shader_ok_count` is 6 and `uploads_max` is 0. The
reckoning reads `ok` as the line gives it and does not work it out again.

### Statement 12: the face and the reading

Needs the answers `read_px_low`, `read_px_high`, `char_height`, `unmet_ink`, `readable` and
`pale_readable`, the `face` line, an `open` line with `sheet=day kept=1` (the last of them, where
there are several) and a `look` line (the last of them, where there are several); the parts are named for the six answers by their names, then `face`, `open` and `look`.
Numbers: the six answers under their names; from the `open` line `open_day_p`, `open_day_whole_p`
and `open_day_read_high`, and `open_day_middle`, 1 where its `how` is `middle` and 0 where it is
`whole`; and, worked out from `read_px_low`, `marks_px_high`, which is the same number (`marks_px`
ends where `read_px` begins), `marks_px_low`, which is two thirds of it, and `p_far`, which is
`marks_px_low` (file 08 section 4.16: `p_far` is the lower end of `marks_px`). It **holds** where
`readable` and `pale_readable` are both 1 and the `look` line's `p` equals the answer `read_px_high`;
where the line is there and its `p` is another number, it fails (no number is added for it). The two
are compared as the decimals as written, as the form's rule of decimals has it: both are read as written
and their difference is rounded to nine places, and they are equal where that is 0, so that `7.6`
and `7.60` are equal and `7.67` and `7.68` are not. The note: names the face as the `face` line has it,
each `_` a space; says whether the first day's sheet opens whole or on its middle at the kept values, in the
words `opens whole` where the `open` line's `how` is `whole` and `opens on its middle` where it is
`middle` (the other phrase is not in the note), with its whole size against the upper end of
`read_px`; says that `marks_px` and `p_far` followed `read_px`; says, in the words `two thirds`
and `a reading`, that the lower end of `marks_px` at two thirds of its upper end is a reading,
since file 08 section 4.16 ties only the upper end; and says that the
atlas was drawn at `{height} units`, the `height` of the session's `atlas` line as written (`0.92 units`
in a session of 5a as it was sat, `0.8 units` where the atlas was drawn at 0.8), and that a height set by
eye scaled the glyph's quad, where the program will draw its atlas at the height that is set.

### Statement 13: a named tile is found by the finger

Round 5b's. Needs the leg `owner-named` (the last not cut short) and, in it, twenty `choice` lines; the
parts are named `owner-named` and `choices` (a leg whose `choice` lines are not twenty: a scripted run's
four). The choices of the leg are its `choice` lines; an `early-touch` line is no choice and is not
counted. Numbers, each named with the leg's name, `owner_named_`, and then: `choices` (the count, 20),
`right` (the count with `right` 1), `right_share` (`right` over `choices`), `lifts` (the count with
`how=lift`), `median_ms` (the median of `time_ms` over the lines with `how=lift` alone, the mean of the
two in the middle for an even count, 0 where there is none), `slid_share` (the count with `slid` 1 over
`choices`), `off_units_median` and `off_mm_median` (the medians of `off_units` and `off_mm` over every
choice), `mm_w_median` and `mm_h_median` (the medians of `mm_w` and `mm_h` over the `target` lines of
the leg), and `char_height_pt`, the `height` of the leg's `leg` line times its `p_from`: a character's
height in points (CSS px); and `stage_width` and `stage_height`, those of the last `stage` line before
the leg's `leg` line. Where the leg `owner-named-12` is present (the last not cut short, with its own
`choice` lines), the same eleven numbers of its own, `owner_named_12_choices` and the rest, from that
leg's lines alone; its absence is no part missing, and its figures are in no rule.

It **holds** where `owner_named_choices` is 20, `owner_named_right_share` is at least 0.9 (the count
`right` times 10 at least 9 times `choices`, in whole numbers) and `owner_named_median_ms` is under 3000
(strictly). A choice that ends at a cancel is not right and counts in `choices`, not in `lifts` and not
in the median. The `choice` lines of `owner-named-12` are in no rule.

### Statement 14: a rest of `family_rest_ms` is right

Round 5b's. Needs the leg `owner-family` (the last not cut short); in it at least one `select` line with
`by=move`, and at least one `family` line with `by=touch`; and the answers `rest_not_late` and
`slide_lit_nothing`; the parts are named `owner-family`, `slide`, `touch-family`, `rest_not_late` and
`slide_lit_nothing`, in that order. Numbers: `rest_kept` (the answer `family_rest_ms`, or 180 where the
session has none); `rest_presses` (the count of `set` lines with `name=family_rest_ms` in the leg);
`select_moves` (the leg's `select` lines with `by=move`, whatever their `what`); `finger_selects` (its
`select` lines with `what=tile` and `by=down` or `by=move`); `touch_families` (its `family` lines with
`by=touch`); `touch_share`, `touch_families` over `finger_selects` (0 where there is none);
`rest_not_late` and `slide_lit_nothing` (the answers).

It **holds** where `rest_not_late` and `slide_lit_nothing` are both 1; a leg with no slide or no
lighting by the finger gives no result, since the owner did not try what the questions ask. Where
`rest_kept` is not 180, the note says, in the words `section 4.16`, `family_rest_ms`, `to become` and
`the value kept` (with the value as it is written in the answer), that file 08 section 4.16's
`family_rest_ms` is to become the value kept, the fallback of section 7; where it is 180, none of those
phrases is in the note.

### Statement 15: a family of about a hundred words arrives within `fade_ms`

Round 5b's. Needs the legs `family-near` and `family-far` (each the last not cut short), each with five
`family` lines (the part `lightings` otherwise: a scripted run's two); the parts are named `family-near`,
`family-far` and `lightings`. Of the ten lines, all counted whatever their `by`: each has `words` of at
least 90 and an `arrive_ms` that is a number of at most 175; `arrive_ms=none` is a lighting that never
arrived in full. A lighting's **arrival frames** are the `frame` lines of its leg, every frame of the leg
included (those of the first second among them), whose `at` is more than the lighting's `lit_at` and
at most `lit_at` plus `arrive_ms`, worked out on the decimals as written and rounded to nine places as
the form's rule of decimals has it (so that the frame drawn in full is in, and the frame in which the rest
ended is not); a lighting that never arrived has none. A frame is lost where its `ms` is over 20
(strictly). Numbers: `lightings` (the count of the ten lines); `words_min` (the least `words`);
`arrive_max_ms` (the greatest `arrive_ms` that is a number, 0 where none is); `build_max_ms` (the greatest
`build_ms`); `never_arrived` (the lightings with `arrive_ms=none`); `lost_frames` (the count of arrival
frames, over the ten lightings, that are lost); and, where the leg `family-max` is present (the last not
cut short), `max_lightings` (its `family` lines), `max_arrive_max_ms` and `max_build_max_ms`, which are
given beside the rule and are in none; the absence of that leg is no part missing.

It **holds** where `lightings` is 10, `words_min` is at least 90, `arrive_max_ms` is at most 175,
`never_arrived` is 0 and `lost_frames` is 0. Power bars it (see "Mains power").

### Statement 16: the marks' clutter

Needs the leg `owner-marks` (present, as above) and the answer `marks_clear`; the parts are named
`owner-marks` and `marks_clear`. Numbers: `marks_clear` (the answer); `mk_on_max` and `mk_mid_max`:
the greatest `mk_on` and the greatest `mk_mid` among every `frame` line of the leg (the first second
included). It **holds** where `marks_clear` is 1. The note says, in the words `stand-in pictures`,
that the marks are the designer's stand-in pictures.

## `pad.jsonl`, beside `session.log`

Every session folder made by a start with a window from round 5b's code on, a scripted run's among them,
holds `pad.jsonl` as well as `session.log`: the application's own log of the pad, which the reckoning never
reads (the 5a sitting's folder, made before, has none; a made-up session of the tests holds `session.log`
alone). It is one JSON object a line, each with `kind`, `t` (the event's time where there is one; a played
event's is the moment it was played), `rx` (the moment the application took it), `part` and `tag` (the part's
number, 0 to 6, and the leg's name, as the page gives them through `pad_part`), and the fields of its kind:
`event`, `cursor` (one for each call on the cursor, with `call` and `result`), `nativekey`, `touch` (with
AppKit's own `x` and `y`, `y` from the lower left: the channel sends `y` flipped), `scroll` (with `dx`, `dy`,
`phase`, `momentum`, `after_lift`, `fingers` and `precise`, 1 where AppKit says its deltas are points, as a
trackpad gives them, and 0 where they are lines), `magnify` (with `magnification`, `phase`, the `x` and `y`
sent and `mid`), `click`, `pressure`, `diag`, and the watcher's own lines. A scripted run starts no watcher
and makes no call on the cursor, so its file has no `cursor` line, and its `touch`, `scroll` and `magnify`
lines are the played ones.

## What a scripted run must show (statement 17's test reads it)

`f6-harness --scripted --into DIR`, with `F6_CURSOR_TRAP=1` set, ends with status 0 (never 87) within
420 seconds, and its last line on standard output is the session's folder under `DIR`. That folder's
`session.log` has `round=both` in its `session` line; a `panel` line for each panel of both rounds (the
test counts at least 18, and looks for one before each of 5b's first legs, the titles being the builder's); frames in every leg that a scripted run makes,
which are the legs of 5a but `owner-far`, `owner-most`, `owner-steady`, `owner-marks` and `wake`, and those
of 5b but `owner-named-12` (the leg `shader-check`, which runs by its reads, is held to its `leg` line
alone); a `refused` line for the T it played; no `pad` line with `on=1`; no `answer` line; and ends with
`done`. The parts of 5b are played and not their legs alone (the plan's section 8), and the log shows it: a
`kept` line and an `index` line for each of `mid` and `full`; a `family` line in each of `family-near`,
`family-far` and `family-max`, with `words` of 100 or more in the first two; in `owner-named` four `target`
lines and four `choice` lines, at least one `select` line, an `early-touch` line, a `choice` with `how=cancel`
(not right) and a `choice` with `how=lift` and `right=1`; in `owner-family` the `set name=family_rest_ms`
lines with the values 150, 120, 150 and 180 in turn, a `family` line with `by=touch`, and a `family` line
with `whole=0` and `arrive_ms=none` (the lighting that the next selection cut short); and `played` lines for
`events`, `touches` and `key`. `reckon.py` given that folder prints a number for each of statements 13, 14 and 15, the numbers
of 1, 2 and 9 drawn from the legs of both rounds, and every number that a scripted run of 5a gives, and
writes no file. Beside `session.log` the folder holds `pad.jsonl`, with at least one `touch` line and one
`scroll` line (the played ones, the scroll with its `precise` field) and no `cursor` line. The `atlas` line of the run says `height=0.8`, and the counts of statement 3's
`atlas` line follow it (`cell=92 glyph_px=76.8 pages=3`).

### The lines of a scripted run alone

A scripted run writes lines that check itself: it plays something, reads back what the page made of it, and
writes whether that is right. The reckoning reads none of them, and a session by hand has none. Statement
17's test holds each to the value that says right, and wants at least one of each kind, whose fields are
below. Each is written with the legs' lines, among them, and ends no leg.

**`scroll-check dx=<points> came=<0 or 1> moved_px=<px> right=<0 or 1>`.** Once, before `events-60k`: one
`scroll` event of `dx=100` and no `dy`, played and applied as `events-60k` applies its slides. `came` is 1
where the event came back on the channel within two seconds; `moved_px` is how far the sheet's middle moved
right on the stage (a content that follows the fingers moves right for a positive `dx`, so a positive number);
`right` is 1 where `moved_px` is over 0. Right is `came=1 right=1`.
`scroll-check dx=100 came=1 moved_px=100 right=1`

**`scroll-check dx=0 dy=<points> came=<0 or 1> moved_px=<px> down=<0 or 1>`.** Once, beside the one above:
one `scroll` event of `dx=0 dy=100`, played and applied in the same way. A slide moves the content with the
fingers (file 08 section 4.8, file 03 section 4.1), so the sheet's middle moves down on the stage: `moved_px`
is how far it moved down, as the stage's y grows downward, and `down` is 1 where it is over 0. Right is
`came=1 down=1`. It is told from the one above by its `dy` field and its `down` field in place of `right`.
`scroll-check dx=0 dy=100 came=1 moved_px=100 down=1`

**`pinch-check x=<0 to 1> y=<0 to 1> p_before=<p> p_after=<p> moved_px=<px> held=<0 or 1>`.** Once, after the
scroll checks: one `magnify` event played about a point of the stage a quarter of the stage's width and a
quarter of its height away from the stage's middle (`x` and `y` are the point's place in the stage from its
upper left, 0.75 and 0.75 or 0.25 and 0.25 and so on, never 0.5). `p_before` and `p_after` are `p` before and
after (the pinch changes it). `moved_px` is how far, in px on the stage, the sheet's point that lay under
the point before the pinch lies from it after: the point of the sheet under the fingers stays under them.
`held` is 1 where `moved_px` is under 1 and `p_after` differs from `p_before`. Right is `held=1`. A pinch
about the middle, or one that left the size as it was, does not try what this line is for.
`pinch-check x=0.75 y=0.75 p_before=12 p_after=18 moved_px=0.0 held=1`

**`flip-check sent_y=<0 to 1> got_y=<0 to 1 or none> tile=<node or none> below=<0 or 1>`.** Once, before
`owner-named`: a touch played low on the trackpad, from its lower left as AppKit gives it, comes back from the
pen's rule as a `down` from the upper left; `tile` is the one under it on `mid` at the named tiles' size, and
`below` is 1 where that tile lies below the stage's centre. Right is `below=1`.
`flip-check sent_y=0.15 got_y=0.85 tile=w00417 below=1`

**`hit-check leg=<name> points=<n> agree=<n>`.** Once, at the end of `owner-named`: the played touches'
points (every `down` and `move`) tried, and in how many of them the index's tile under the point is the
tile that a plain search of the whole sheet gives. Right is `agree` equal to `points`, with `points` over 0.
`hit-check leg=owner-named points=31 agree=31`

**`played-outside leg=<name> paper=<0 or 1>`.** Once, at the end of `owner-named`: 1 where a played lift
fell outside a tile's block on paper beside it (half a millimetre of the trackpad out), so that the lift's
own position, which is not read, was tried. Right is `paper=1`.
`played-outside leg=owner-named paper=1`

**`marker-check what=<ring or selected> tile=<node> got=<r,g,b> expect=<r,g,b> diff=<0 to 255>`.** In
`owner-named`, once for each `what`: a pixel read back from the middle of the width of the ring round the
first named tile, in the first frame that draws it (`ring`), and of the line round the first tile
selected (`selected`). `expect` is Azurite, and `diff` the greatest difference of a channel between `got` and
it. Right is `diff=0`.
`marker-check what=ring tile=w00417 got=30,90,168 expect=30,90,168 diff=0`

**`family-check leg=<name> what=bar p=<p> got=<r,g,b> diff=<0 to 255>`.** Once in each family leg, in the
first frame that draws the family in full where a bar of it is on the stage: the pixel at the middle of a bar,
to be Azurite. Right is `diff=0`. Where no bar is on the stage the line is `family-check leg=<name> what=bar
got=none`, with no `diff` and no `p`: the check was not made, which says neither right nor wrong.
`family-check leg=family-near what=bar p=12 got=30,90,168 diff=0`

## The files of `--sheets-out`, and the commands that the tests of 7 and 10 run

`f6-harness --sheets-out DIR` makes, with no window and no session, and writes nothing under
`data/`, the three made-up sheets and writes `DIR/day.json`, `DIR/mid.json` and `DIR/full.json`,
and ends with status 0. Each is one JSON object, whose parts are these. The `reply` is exactly what
`map_sheet` returns as JSON for that sheet, with the fields that file 08 section 3.2 gives; `i`, `j`
and `w` are in steps (4.1), `from` and `to` in ticks, `inner` and `begins` are distance numbers
(file 08 section 2.1), and `x` and `y` are in units. A slot holds a character's ID of file 00's
form, or null for a gap. A mark's `asset` is `stand-in:` and the place of its picture. Two runs write
the same bytes. Statement 10's test reads these files, and the `sheet` lines of every session give
the same counts again.

**What statement 10's check (i) counts on `mid`.** Its tiles, characters, squares, threads, reach, marks and
regions are the trial's (file 08 sections 4.15 and 4.16), and its stitches are held by check (g) alone, the
threads worked out again by section 4.18, and not to the trial's 376, which belong to the trial's order of
placing (section 4.15). What the stage shows is the most over the trial's slide (section 4.7): the slide has
240 positions, and for n from 0 to 239 and t = n / 239 the middle of the stage stands on the sheet at
x = (2t - 1) x reach x 0.8 and y = sin(9t) x reach x 0.3 units (the sine of 9t radians, the reach as the file's
`counts` gives it, x and y as the file's tiles have them: a block reaches from `i` to `i + w` across and from
`2j` to `2j + 2` down). On a stage of 1,400 by 813 px a tile is counted where its block touches the stage widened
on every side by `1 + 16/p` units, by strict inequalities, and its characters are its slots that hold one; the
most tiles and the most characters are each taken over the 240 positions. The figures are 3,708 tiles and
7,976 characters at 7 px to a unit, 2,860 and 6,156 at 8 px, and 544 tiles at 20 px, each within two per
cent. A count with the sheet's middle at the stage's centre alone is not that count (it is the number that the
log's `cover` line gives, `most_wide_need`). `full` reaches 525 units within two per cent where `settings.pool`
is not widened and within five per cent where it is (it reaches 513.4 widened).

| Part | JSON type | What it holds | Example |
|---|---|---|---|
| `sheet` | string | `day`, `mid` or `full` | `"mid"` |
| `settings` | object | The values of 4.16 that the placement used, and how the words were made: `seed`, `builds` (the tiles after each build), `pool` (the characters of the pool at the last build), `widened_from` (the build from which it was widened, or null) and `covered_sha256` (of the `covered.txt` read, as `face.txt` gives it, or null) | `{"region_min":8,"span_min":80,"top_span_min":300,"lane":1.4,"slice_raise":4,"pattern_max":7,"stitch_max":5,"lane_room":3.4,"mark_count":3,"seed":20261218,"builds":[667,1400,2800,5600,9000,13000],"pool":822,"widened_from":null,"covered_sha256":null}` |
| `reply` | object | 3.2's `{content_version, tiles, regions, spans, lanes, threads}` | `{"content_version":"3f9a0c1e7b22","tiles":[…],"regions":[…],"spans":[…],"lanes":[…],"threads":[…]}` |
| `reply.tiles[]`, a word | object | One tile, in the order of `ord` | `{"node":"word:你好:ni3hao3","kind":"word","ord":41,"i":-5,"j":0,"w":3,"region":"r0012","written":"你好","slots":["char:你","char:好"],"technical":false}` |
| `reply.tiles[]`, a pattern | object | `written` is the list of the words it uses, and a gap's slot is null (4.6) | `{"node":"pattern:g0003","kind":"pattern","ord":2,"i":1,"j":1,"w":4,"region":"r0002","written":["是","的"],"slots":["char:是",null,"char:的"],"technical":false}` |
| `reply.regions[]` | object | One region; `marks` holds its one stand-in mark, or is empty; `x` and `y` are the centre of the mark's tile | `{"region":"r0031","parent":"r0007","concept":"concept:c000031","category":null,"marks":[{"word":"word:好:hao3","asset":"stand-in:4"}],"x":3,"y":-5}` |
| `reply.spans[]` | object | One region's span | `{"region":"r0031","from":1210,"to":1290,"inner":0}` |
| `reply.lanes[]` | object | One lane | `{"tick":2400,"begins":2699}` |
| `reply.threads[]` | object | `a` is the later tile's node and `b` the earlier's (2.2) | `{"a":"word:你好:ni3hao3","b":"word:好:hao3","slot_a":1,"slot_b":0,"stitch":false}` |
| `made.tile_build` | list of whole numbers | By `ord`, the build that brought each tile, 1 for the first day | `[1,1,1,2,2,6]` |
| `made.region_build` | object of whole numbers | The build that made each region | `{"r0001":1,"r0031":1,"r0063":5}` |
| `counts` | object of numbers | The counts of the `sheet` line, by the same names and with the same meanings (the form) | `{"tiles":13000,"chars":29089,"squares":28237,"threads":28134,"stitches":376,"marks":47,"regions":50,"reach":213.9}` |
| `checks` | object of whole numbers | The harness's own counts of faults, each 0 for a sheet placed without fault | `{"overlaps":0,"no_own_step":0,"in_lane":0,"span_faults":0,"unplaced":0}` |

Where the sheets are checked, a tile's `w` is its count of slots and one more; a region with no
parent has `parent` null; `made.tile_build` has one entry for each tile, by `ord`, and
`made.region_build` one for each region, with 1 for the first day; and `rest`, the own wedge of
the top level, is a region of the top level with the greatest `from` among those of build 1, as
file 08 section 4.2 has it.

`f6-harness --scripted --into DIR` writes its session folder under `DIR` and nothing under `data/`
of the tree it was built in, ends by itself within 420 seconds, and its last line on standard
output is the full path of that folder and nothing else (statement 7).
