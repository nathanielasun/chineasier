# The log of a session of the harness `F.6`, and the reckoning that reads it (round 5a)

This file sets the form that the application writes and `reckon.py` reads, for the sheet of
file 08 as drawn from round five. It is the builder's contract: the tests of statement 6
(`acceptance/F.6/tool/test_s006_*.py`) write sessions in this form and read what the reckoning
makes of them, and the tests of statements 7, 8 and 10 read what the build and `--sheets-out`
write. Where this file and a test differ, the test is read again by its writer; where the builder
finds a form here that cannot be written, the builder says so and does not choose another. The
plan (`round-five-plan.md`, with this round's brief) says why each statement is what it is. The
earlier design's lines (`rebuilt`, `step`, `quarters`, `twice`, `ink`) and its legs are gone, and
the answers' names are written with underscores. Round 5b adds lines and statements 13 to 15 and
17 of its own.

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

**`session commit=<40 hex digits> scripted=<0 or 1>`.** The first line, once. `commit` is
the commit the harness was built on. `scripted=1` marks an agent's run, which gives no
result file.
`session commit=d24f107e0c1b2a3948576a6b7c8d9e0f1a2b3c4d scripted=0`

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
`p_near` times `height` times `ratio`, and `height` the character's height it was drawn for,
0.92 units. `glyphs` counts the glyphs drawn, the solid cell of statement 11 included.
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
height=<units> unmet=<0 to 1> p_from=<p> p_to=<p> secs=<s>`.** Begins a leg. `hand` is 1
for a leg of the owner's fingers. `read_low` and `read_high` are the ends of `read_px` in
force, `height` the character's height and `unmet` the value of `unmet_ink`. `p_from` and
`p_to` are the leg's least and greatest `p`, as planned. `secs` is the leg's length: 0 for
a leg that runs by its frames or its reads (`pinch-steps`, `shader-check`), and the longest
allowed for `owner-read`, 600. The names are the plan's (section 3):
`owner-read`, `far-60k`, `pinch-60k`, `most-13k`, `most-60k`, `most-wide`, `owner-far`,
`owner-most`, `slide-far`, `slide-read`, `slide-near`, `pinch-steps`, `owner-steady`,
`owner-marks`, `shader-check` and `wake`.
`leg name=slide-read sheet=mid hand=0 read_low=6 read_high=8 height=0.92 unmet=0.5 p_from=7 p_to=7 secs=20`

**`frame at=<ms> ms=<ms> p=<p> cx=<units> cy=<units> calls=<n> plates=<n> chars=<n>
squares=<n> stitches=<n> signs=<n> marks=<n> uploads=<n> script_ms=<ms> sr=<0 to 1>
sm=<0 to 1> sq=<0 to 1> mk=<n> mkd=<0 to 1> mk_on=<n> mk_mid=<n>`.** One for each frame
after the leg's first. `at` is the time since the leg's first frame and `ms` the time since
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
stage; `mk_mid` those of them whose own strength lies strictly between 0.1 and 0.9.
`frame at=1016.7 ms=16.7 p=7 cx=12.25 cy=-3.5 calls=14 plates=5230 chars=11410 squares=0 stitches=212 signs=640 marks=0 uploads=0 script_ms=1.9 sr=0.5 sm=0 sq=0 mk=0 mkd=0 mk_on=0 mk_mid=0`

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

**`look sheet=<mid> p=<p>`.** One in a session that has the reading part, by hand or scripted. When Return
ends the leg `owner-read` and the values are kept, and before the first of the two questions
(`readable` and `pale_readable`), the page shows the sheet `mid` on its middle, drawn still, at the kept
upper end of `read_px`, and writes this line: `sheet` is always `mid`, and `p` is the `p` at which it is
drawn. Both questions are asked on that view. Statement 12 compares `p` with the answer `read_px_high`.
`look sheet=mid p=7.67`

**`set name=<read_px_low, char_height, unmet_ink or sheet> value=<number or day or mid>
at=<ms> p=<p>`.** One for each key that changed a value in the reading part: the new value,
the time since its leg's first frame, as a `frame` line's `at` counts, and `p` then. The
first frame after a `set` line is the first `frame` line after it in the file. A change of sheet has the sheet's name as its
value.
`set name=read_px_low value=5.75 at=48210.3 p=7.6`

**`answer name=<name> value=<number>`.** Only in a session by hand. The owner's answers are
1 for Y and 0 for N: `readable`, `pale_readable`, `stutter_far`, `stutter_most`, `steady`,
`marks_clear` and `sheet_back`. The values kept at the end of the reading part are numbers:
`read_px_low`, `read_px_high` (in px to a unit), `char_height` (in units) and `unmet_ink`
(from 0 to 1). Round four's names were written with hyphens (`sheet-back`); every name is
now written with underscores, as the reckoning's numbers are.
`answer name=pale_readable value=1`

**`seen what=<flicker or late> leg=<name> at=<ms> p=<p> cx=<units> cy=<units>`.** One for
each press of F (`flicker`: something blinks or flickers) or G (`late`: something comes
late, or appears or goes while the sheet only slides) while a leg runs. `at` is the time
since that leg began.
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

**`panel title=<the panel's title> key=<key>`.** Only in a scripted run: a panel passed by
itself, by the key named. The titles are the builder's, and no statement of 5a reads them.
`panel title=Speed:_the_largest_sheet key=Enter`

**`done`.** The last line of a session that went through to its end. It has no field.
`done`

## The legs

The names are the plan's (section 3), and the reckoning reads these and no other: `shader-check`,
`owner-read`, `far-60k`, `pinch-60k`, `most-13k`, `most-60k`, `most-wide`, `owner-far`,
`owner-most`, `slide-far`, `slide-read`, `slide-near`, `pinch-steps`, `owner-steady`,
`owner-marks` and `wake`. A leg's name stands once in a session. In a number's name a hyphen is
written as an underscore: `far-60k` is `far_60k`, `slide-read` is `slide_read`.

## The reckoning

    python3 harness/F.6/reckon.py --session <folder of the session> --results <folder for the results>

Both are given, and both folders exist. With either left out, the command writes nothing and ends
with a status other than 0. It reads `<session>/session.log`, writes only into the results folder,
changes nothing under `harness/F.6/` and nothing in the folder it is run from, and ends with
status 0 where it read the log, whatever the verdicts. A log with no `session` line has no
result for any statement: for each of statements 1 to 5, 9, 11, 12 and 16 the command prints
`sNNN no result session`.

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
at 1000 ms or later is a part that is missing.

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
to `s005.json`, `s009.json`, `s011.json`, `s012.json` and `s016.json`; those of 13 to 15 and 17
wait for round 5b. A result is written once its statement is not lacking a part; a verdict of
`fails` is a result too.

**Lacking a part.** A statement is lacking where a part that it needs, which each statement
below names, is not in the session. It has no result file. For a session by hand the command
prints, for each lacking statement, one line `sNNN no result <part> (<the reason>)` on its
standard output, naming the first part missing in the order the statement lists them; what
follows the part is free. The other statements are reckoned as they were, so a session that
lacks one part of statement 1 still gives the rest their results.

**Mains power** (statements 1 and 2). A session by hand whose `power` line does not say
`source=ac low_power=0`, or that has none, has no result for statements 1 and 2, whatever its
other lines: the command prints `s001 no result power (...)` and `s002 no result power (...)`,
and this comes before any part that is missing. The other statements do not read the `power`
line.

**A scripted session** (`scripted=1`) gives no result file at all and has no owner's part: it
runs no owner's leg but `owner-read`, which it plays by presses that write the `set` lines and
the `open` lines (plan section 9), and it writes no answer and does not sleep. The command prints the numbers of
every statement as far as the lines present give them, one line for each number, `sNNN <name>
<value>`, as `s001 far_60k_median_ms 16.0`, whatever the `power` line says and whether or not
the statement is lacking some other part: where a number is worked out over several legs or
lines (`cover_missing`, `uploads_max`), it is worked over the ones present. For each part that
is missing it prints one line `sNNN no result <part> (...)`, where the part is as the statement
names it. It prints no line `no result power`. The statements and the names of the numbers are
those of the result, a statement's numbers being printed even where its verdict could not be
given.

### Statement 1: the largest sheet drawn far out

Needs the legs `far-60k`, `pinch-60k` and `owner-far`, and the answer `stutter_far`; the parts
are named `far-60k`, `pinch-60k`, `owner-far` and `stutter_far`. Numbers: the nine of each of the
three legs; `stutter_far` (the answer); `pinch_60k_far_frames`, the count of frames counted of
`pinch-60k` whose `p` is under the `read_low` of the leg's `leg` line (strictly); and
`pinch_60k_far_plates_min`, the least `plates` among those frames, 0 where there are none.

It **holds** where `far-60k`, `pinch-60k` and `owner-far` each meet the frame rule,
`far_60k_plates_min` is 60000, `pinch_60k_far_frames` is at least 1 and
`pinch_60k_far_plates_min` is 60000, and `stutter_far` is 0. Otherwise it fails. The note says
that the speed was measured on mains power with Low Power Mode off. Where the `trial` line of
`range` has `ok=0`, the note says besides, in the words `culled in the shader` and `not 4.15's
means`, that the batches were drawn whole and culled in the shader, which is not file 08
section 4.15's means, and that the lead tells the owner. Where it has `ok=1`, or there is no such
line, those words are not in the note.

### Statement 2: the most characters on the stage

Needs the legs `most-13k`, `most-60k`, `most-wide` and `owner-most`, each with at least one
`cover` line (the part `cover` otherwise, where a leg that is present has none), and the answer
`stutter_most`; the parts are named `most-13k`, `most-60k`, `most-wide`, `owner-most`, `cover` and
`stutter_most`. Numbers:

- the nine of each of the four legs;
- for each of the four legs, `<leg>_tiles_need_max` and `<leg>_chars_need_max`: the most
  `tiles_need` and the most `chars_need` of its `cover` lines (all of them, whatever their `at`);
- `most_wide_need` and `most_wide_chars_need`: `tiles_need` and `chars_need` of the first
  `cover` line of `most-wide` in the file, to be set beside file 08 section 4.7's 3,708 tiles and
  7,976 characters;
- `cover_missing`: the sum, over every `cover` line of the four legs, of the four fields
  `tiles_missing`, `chars_missing`, `squares_missing` and `stitches_missing`;
- `stutter_most` (the answer);
- the nine numbers of the leg `slide_read`, where that leg is present. They are in no rule, and
  the leg's absence is no part missing.

It **holds** where the four legs each meet the frame rule, `cover_missing` is 0 and `stutter_most`
is 0. The note says that the speed was measured on mains power with Low Power Mode off, and, as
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
note and changes no number and no verdict.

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

Needs the legs `slide-far`, `slide-read` and `slide-near`, each with at least one `slid` line
(the part `slid` otherwise), the leg `pinch-steps` with at least two `frame` lines of any `at`,
and the answer `steady`; the parts are named `slide-far`, `slide-read`, `slide-near`, `slid`,
`pinch-steps` and `steady`. A **slide leg** is one of the first three. Numbers:

- `slide_changed_frames`: over the frames counted of the three slide legs, the count of those
  whose `sr`, `sm`, `sq` or `mk` differs from the leg's first frame counted, or whose `mkd` is not 0;
- `slid_lines`, `slid_not_ok` and `slid_diff_max`: over every `slid` line of the three slide legs,
  their count, the count with `ok` not 1, and the greatest `diff_max` (0 where there is none);
- `cover_missing`: the sum, over every `cover` line of the three slide legs, of the four `_missing`
  fields, as for statement 2;
- `upload_frames`: over every `frame` line of every leg of the session but `wake` (the frames of
  the first second included), the count of those with `uploads` over 0, except in the leg
  `owner-read` the first `frame` line after each `set` line of `name=sheet`;
- `pinch_steps_change_max`: over successive `frame` lines of `pinch-steps` (all of them), the
  greatest absolute change of `sr`, `sm` or `sq` from one to the next; and `pinch_steps_mkd_max`,
  the greatest `mkd` of the leg's frames;
- `steady` (the answer);
- `seen_<kind>_<leg>`, for each kind `flicker` and `late` and each of the sixteen legs, the leg's
  name with underscores: the count of `seen` lines of that kind and leg (32 numbers, each 0 where
  there is none). A `seen` line with another kind or another leg is left out.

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
atlas was drawn at `0.92 units` and that a height set by eye scaled the glyph's quad, where the
program will draw its atlas at the height that is set.

### Statement 16: the marks' clutter

Needs the leg `owner-marks` (present, as above) and the answer `marks_clear`; the parts are named
`owner-marks` and `marks_clear`. Numbers: `marks_clear` (the answer); `mk_on_max` and `mk_mid_max`:
the greatest `mk_on` and the greatest `mk_mid` among every `frame` line of the leg (the first second
included). It **holds** where `marks_clear` is 1. The note says, in the words `stand-in pictures`,
that the marks are the designer's stand-in pictures.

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
