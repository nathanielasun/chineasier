# The log of a session of the harness `F.6`, and the reckoning that reads it (rounds 5a, 5b and 5c)

This file sets the form that the application writes and `reckon.py` reads, for the sheet of
file 08 as drawn from round five. It is the builder's contract: the tests of statement 6
(`acceptance/F.6/tool/test_s006_*.py`) write sessions in this form and read what the reckoning
makes of them, and the tests of statements 7, 8 and 10 read what the build and `--sheets-out`
write. Where this file and a test differ, the test is read again by its writer; where the builder
finds a form here that cannot be written, the builder says so and does not choose another. The
plan (`round-five-plan.md`, with this round's brief) says why each statement is what it is. The
earlier design's lines (`rebuilt`, `step`, `quarters`, `twice`, `ink`) and its legs are gone, and
the answers' names are written with underscores. Round 5b adds lines of its own, the statements 13
to 15, and the reckoning of several sessions at once. Round 5c (the plan `round-five-c-plan.md` and its log
form, folded in below under "Round 5c's lines") adds the tap, its lines, the statements 18 and 19, the
reckoning of three sessions at once, and moves statements 13 and 15 to its legs; statements 17 and 20 are
tests and have no number here. Where a paragraph says "round 5a's", "round 5b's" or "round 5c's" it names the
round of the session that holds the lines it reads (the first line of every session says which). Where a line
of round 5c changes one of 5a's or 5b's, the older paragraph says so in a sentence of its own, and "Round 5c's
lines" holds the rest.

## A session and its lines

A session is a folder that holds `session.log`: text in UTF-8, one line for each
fact, in the order the facts were made. The owner's sessions are written under
`data/harness/F.6/`. A scripted run started with `--into DIR` writes its folder under `DIR`. From round 5b's
code on the folder holds `pad.jsonl` too (below), which the reckoning reads for statement 18 alone. A
made-up session of the tests is a folder named by its stamp that holds `session.log`, and `pad.jsonl` as well
where the statement it is made for reads it (18); a made-up folder without `pad.jsonl` stands for a session
that has none.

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

**`session commit=<40 hex digits> scripted=<0 or 1> round=<5a, 5b, 5c, both, all or sleep>`.** The first
line, once. `commit` is the commit the harness was built on. `scripted=1` marks an agent's run,
which gives no result file. `round` says which round the session is of: `5a` for `--sitting 5a`,
`5b` for `--sitting 5b`, `5c` for `--sitting 5c`, `all` for `--scripted`, which goes through the parts of
5a, then 5b, then 5c, and `sleep` for `--sleep`. `both` is no longer written, and is still read as before
(a scripted run of 5a and 5b), so that the scripted folders kept from round 5b still reckon. A line without
`round` is read as `5a`, so that the log of the 5a sitting stays valid. `round=both` and `round=all` are
written only with `scripted=1`; the reckoning refuses either paired with `scripted=0`. A session's **stamp** is the name of its folder, the moment it began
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
leg of 5b is written only once the pad is held, after its `pad on=1` line. Round 5c's names are
`family-long`, `named-rings-1`, `named-rings-2`, `taps-free`, `taps-held`, `taps-kinds`, `owner-taps` and
`named-taps`, with `family-near`, `family-far` and `family-max` written again under 5b's names (below, "Round
5c's lines": the `leg` line).
`leg name=slide-read sheet=mid hand=0 read_low=6 read_high=8 height=0.92 unmet=0.5 p_from=7 p_to=7 secs=20`
`leg name=owner-family sheet=mid hand=1 read_low=5.25 read_high=7 height=0.8 unmet=0.3 p_from=6.125 p_to=48 secs=90 rest_ms=180`

**`frame at=<ms> ms=<ms> p=<p> cx=<units> cy=<units> calls=<n> plates=<n> chars=<n>
squares=<n> stitches=<n> signs=<n> marks=<n> uploads=<n> script_ms=<ms> sr=<0 to 1>
sm=<0 to 1> sq=<0 to 1> mk=<n> mkd=<0 to 1> mk_on=<n> mk_mid=<n> events=<n> touches=<n>
sel=<0 or 1> fam=<0 or 1> lag=<ms> taps=<n>`.** One for each frame after the leg's first. `at` is the time since the leg's first frame and `ms` the time since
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
main thread that was busy from a frame that the display gave late. No rule reads `lag`. `taps` is round
5c's: the count of taps the page asked for since the frame before (by a `pass`, a `stop`, a probe or a kind of
part 3), whether the application made them or only counted them; a `frame` line without it is read as having
0, so that every line of 5a and 5b stays valid.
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
`p` then; a press at either end, which changes nothing, writes no line. Since the rest now starts at 150, the
scripted run's `owner-family`, which presses `[` twice and `]` twice, writes the values 120, 90, 120 and 150,
where it wrote 150, 120, 150 and 180.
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
that name it. Round 5c's names are in "Round 5c's lines", under `answer`.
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
5b part of a scripted run. No statement reads it. A session of 5c writes it once, among its start lines; a
scripted run of `all` writes it twice, as its 5b parts begin and again as its 5c parts begin. From round 5c's
code on its `family_rest_ms` is 150, file 08 section 4.16's value, in every round, the scripted run's 5b parts
among them.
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
Round 5c adds one field at the end, `ring=<thin or heavy>`: `thin` where the tile is ringed as file 08
section 4.6 rings a route's tile (0.11 units outside the plate, `clamp(0.045 p, 1.5, 3)` px wide) and `heavy`
where it is ringed 0.11 units outside the plate and 3 px wide at every size; the `n` of a round 5c leg runs from 1
to 20 in each named leg, every target of `named-taps` is `heavy`, and a `target` line without `ring` (round 5b's)
is read as `thin`.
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
gives them and works none of them out again. Round 5c adds two fields at the end, `ring=<thin or heavy>`, the
ring of its target, and `taps=<0 to 3>`, the form of the taps in force while the choice was made (0 in
`named-rings-1` and `named-rings-2`, where the trackpad never taps); a `choice` line without them is read as
`ring=thin taps=0`.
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

## Round 5c's lines

The kinds below are written by a session of round 5c and by the 5c part of a scripted run, with the changes to
5a's and 5b's lines that the paragraphs above name. The plan `round-five-c-plan.md` says what each is for. Where
this file settles something that the plan and the form of 5c left open, it says so, and the commit that folds it
in says which.

**What stays, and the rules added.**

- Every rule of 5a's and 5b's forms stands. Unknown keywords and fields are left out by the reader, so a reader
  of round 5b reads a session of 5c without failing.
- **Three more fields on the application's clock.** `rx` of a `tap` line (the application's clock read just
  before the call), `touch_at` of the `tap`, `pass` and `stop` lines (the `at` of the channel's message that
  caused the tap), and `at` of a `press` line, the one field named `at` that is not on the page's clock: it is
  the key event's own time on the application's clock. `late_ms`, `stood` and `since_tap` are differences of two
  such fields and measure no time within a leg. Only differences of two fields of one clock mean anything.
  `lit_at` of the `family` line stays on the page's clock.
- **A tap's number.** Every tap the page asks for has a number, `seq`, counted from 1 through the whole session.
  A `pass`, `stop` or probe that asks for a tap names it; the application's reply names it again, and the page
  writes the `tap` line from that reply. A `pass` or `stop` that asks for no tap has `seq=none`.
- **A line belongs to the leg whose `leg` line it follows**, as for every kind: a leg's lines run from its `leg`
  line to the next. The `leg=` field of a `tap` line names the leg that asked for the tap, which is the leg the
  line stands in except where the application's reply came after the leg ended (the line is then written under
  the next `leg` line and still names the leg that asked). The reckoning reads a leg's `tap` lines by their
  position and by `leg=` as the paragraph of each statement says, and where a made-up session is written the two
  agree.
- **`pad.jsonl` is read by the reckoning for one statement**, 18 (below, "Statement 18"). Every other statement
  reads `session.log` alone. A folder without `pad.jsonl`, or a `pad.jsonl` without a `device` line, gives
  statement 18 no result and changes nothing else.
- **Names of patterns.** A pattern of the tap is `generic`, `alignment` or `levelChange`, AppKit's three
  (`NSHapticFeedbackPattern` 0, 1 and 2). The owner sees them only as kinds 1, 2 and 3, in that order.
- **The forms of the taps.** `0`, no tap; `1`, every tile with the main pattern; `2`, tiles reached slowly with
  the main pattern and tiles crossed fast with the soft one; `3`, fast crossings thinned to one tap for each
  `gap_ms`.
- **A tile is named by its node** as the sheet gives it, which holds no space; `none` stands for no tile.

**`leg`.** 5a's form, with the names above, each with its sheet, `hand`, `p_from`, `p_to` and `secs` as the
plan's section 3 gives them. Each leg of round 5c runs on the constants 5.25, 7, 0.8 and 0.3. The named legs and
`taps-kinds` have `secs=0`, since they end by count; `taps-free` has `secs=24`, the longest it can run (two
seconds, five gaps of at most four, and two seconds), and `taps-held` has `secs=40`, the page's own bound (the
plan said 40 for both; a note of its second reading asked for the one it can reach, and nothing reads `secs`). The
`leg` line of `owner-taps` and of `named-taps` gains the taps in force as it begins: `form=<0 to 3>
slow_ms=<ms> gap_ms=<ms> stops=<0 or 1>`. The `leg` line of an owner's leg with the pad is written only once the pad
is held, after its `pad on=1` line, as in 5b; `taps-free` holds no pad, and its `leg` line follows the Return that
begins it. A scripted run's `owner-taps` opens at 12 px to a unit, so that a pinch of +300 per cent reaches 48
exactly, and its `leg` line keeps `p_from=6.125` and `p_to=48` as the leg's plan has them; a scripted run's `leg`
lines differ from a session's in length and opening size alone.
`leg name=owner-taps sheet=full hand=1 read_low=5.25 read_high=7 height=0.8 unmet=0.3 p_from=6.125 p_to=48 secs=180 form=1 slow_ms=100 gap_ms=60 stops=0`

**`answer`.** The new names, each 1 for Y and 0 for N unless said otherwise: `felt_free` and `felt_held`
(whether a tap was felt with the pad free and held), `patterns_differ`, `softest` (1, 2 or 3, the kind felt
softest in the quick runs; only where `patterns_differ` is 1), `main_kind` (1, 2 or 3, the kind the owner wants
each time a finger reaches one word; only where `patterns_differ` is 1), `tap_form` (0 to 3, the form in force at
the end of `owner-taps`), `tap_value` (in ms: `slow_ms` where `tap_form` is 2, `gap_ms` where it is 3, and 0
otherwise), `stop_taps` (whether the taps at the stops were on at the end), `tap_late`, `tap_too_many` and
`fast_softer` (whether, with the taps as left, crossing many words quickly felt softer than reaching one slowly;
these three only where `tap_form` is not 0), `tap_heard`, `keep_stop_taps` (only where a tap at a stop was asked
for during the leg, whether or not the application made it) and `rings_confused` (whether the thick ring was ever
hard to tell from the line under the finger, asked after `named-rings-2`). `trial_vanished` and `trial_back` are
written again, from the trial of round 5c's start. `tap_form`, `tap_value` and `stop_taps` are written before the
questions that name them.
`answer name=tap_form value=3`

**`marker-check`.** In a scripted run alone, with four more values of `what`, read in `named-rings-1` and
`named-rings-2`: `ring-heavy`, a pixel in the middle of the heavier ring's width on the right side of the first
target with `ring=heavy` (1.5 px beyond the ring's inner edge); `ring-heavy-outer`, a pixel 2.25 px beyond that
ring's inner edge; `ring-thin`, a pixel in the middle of the thin ring's width on the right side of the first
target with `ring=thin` (0.75 px beyond its inner edge); and `ring-thin-outer`, a pixel 2.25 px beyond the thin
ring's inner edge. `expect` is Azurite in all four, `30,90,168`, and `diff` is the greatest difference of a channel
between `got` and it. The first three are right at `diff=0`. `ring-thin-outer` is right at `diff` of 100 or more,
since that pixel lies 0.75 px beyond the thin ring's outer edge, on paper, where the shader draws nothing: Paper,
`243,244,242`, differs from Azurite by 213 in its red, and a pixel half covered would differ by about 107, so
no `diff` under 100 is right. Each of the two legs writes the four, each read in the frame that first draws its
target, before any selection, so a scripted run writes eight. They are read at 6.125 px to a unit. The test of
statement 17 holds `diff=0` for every `marker-check` line but `ring-thin-outer`, which it holds to 100 or more.
`marker-check what=ring-heavy-outer tile=w02207 got=30,90,168 expect=30,90,168 diff=0`
`marker-check what=ring-thin-outer tile=w03019 got=243,244,242 expect=30,90,168 diff=213`

**`trackpad force_suppressed=<value or none> actuate_detents=<value or none> actuation_strength=<value or none>
first_click_threshold=<value or none>`.** Once, among the start lines after the three `sheet` lines, in every start
with a window (a scripted run of `all` writes it among its start lines too, once): four of the system's settings of
the trackpad as `/usr/bin/defaults read com.apple.AppleMultitouchTrackpad <key>` prints them (the keys
`ForceSuppressed`, `ActuateDetents`, `ActuationStrength` and `FirstClickThreshold`), each a whole number as
printed, or `none` where the key is absent or the read failed or took more than two seconds. No rule reads it; the
reckoning prints its values as `read` lines.
`trackpad force_suppressed=0 actuate_detents=1 actuation_strength=1 first_click_threshold=1`

**`tap seq=<n> leg=<name or none> cause=<tile, stop, probe or kind> pattern=<generic, alignment or levelChange>
n=<n or none> kind=<1, 2, 3 or none> run=<0, 1 or none> made=<0 or 1> why=<made, no_pad, rate or breaker>
rx=<core ms> touch_at=<core ms or none> late_ms=<ms or none> call_us=<µs> held=<0 or 1> touches=<n>`.** One for
each tap the page asked for, written when the application's reply (`tapped`, on the channel) comes. `cause` is
`tile` for a `pass`, `stop` for a `stop`, `probe` for a tap of `taps-free` or `taps-held`, and `kind` for a tap of
`taps-kinds`. `n` is the tap's number within its leg for a probe or a kind, and `none` otherwise; `kind` is the
kind played (1 `generic`, 2 `alignment`, 3 `levelChange`) and `run` is 1 for a tap of a quick run and 0 for a
single tap, for a kind alone. `made` is 1 where the application called AppKit to make the tap, and `why` says why
not where it did not: `no_pad` in every run without the pad, `rate` where a tap was made less than 8 ms before,
`breaker` once the breaker is set in this start. **The breaker**: the first call that makes a tap in a start never
sets it, however long it takes (AppKit may make its performer ready in that call, and no agent can measure it), and
its `call_us` is written on its `tap` line like any other; from the second call made in the start on, a call of more
than 50 ms (more than 50,000 µs: exactly 50,000 does not) sets it, and it is never reset within a start. `rx` is the
application's clock read just before the call (or before the count, where none was made). `touch_at` is the `at` of the channel's message that caused
the tap, and `none` for a probe or a kind; `late_ms` is `rx − touch_at`, or `none`. `call_us` is how long the call
took, in whole microseconds, and 0 where none was made. `held` is 1 where the pad was held as the call was made,
and `touches` the count of touches down then, resting ones among them. A tap asked for whose reply never comes
writes no `tap` line.
`tap seq=412 leg=owner-taps cause=tile pattern=alignment n=none kind=none run=none made=1 why=made rx=81301122.31 touch_at=81301118.90 late_ms=3.41 call_us=87 held=1 touches=1`

**`press at=<core ms> leg=<name> key=Space`.** One for each press of Space in the legs `taps-free` and
`taps-held`, repeats left out. `at` is the key event's own time on the application's clock (in a scripted run, the
application's clock read as the page plays the press). A press elsewhere writes no line.
`press at=81242210.04 leg=taps-held key=Space`

**`taps-off why=<slow or not_felt> at=<ms or none> call_us=<µs or none>`.** Once at most, where the taps are
turned off for the rest of the session: `slow` where the application says that a call took more than 50 ms (with
that call's `call_us`; the first call made in a start is never one, since it never sets the breaker, as the `tap`
line's paragraph says), and `not_felt` where the owner answered N to `felt_held` and no `taps-off` line stands
before it. A cause that comes once a `taps-off` line stands writes nothing more. `at` is the leg's time where a
leg runs, else `none`. After it, no part asks for a tap: the leg in which a `slow` line comes goes on to its end
with no tap and its questions are asked as usual, and the parts still to come that need a tap are left out (the
plan's section 2, "Where a tap call takes too long").
`taps-off why=not_felt at=none call_us=none`

**`taps form=<0 to 3> slow_ms=<ms> gap_ms=<ms> stops=<0 or 1> main=<pattern> soft=<pattern or none> at=<ms>
by=<start or key>`.** At the start of `owner-taps` and of `named-taps` (`by=start`, `at=0`), and in `owner-taps` at
each key that changes one of them (`by=key`): `1`, `2`, `3` and `0` the form, `[` and `]` the value of the form in
force (`slow_ms` in form 2, `gap_ms` in form 3, each from 30 to 300 ms in steps of 10), and `S` the taps at the
stops. `main` and `soft` are the patterns of the forms as part 3 settled them: `main` the kind of `main_kind`, or
`alignment` where it was not asked; `soft` the kind of `softest`, and `none` where the owner found the kinds alike
or named for one word the kind found softest, or `taps-kinds` was left out, and form 2 is then refused, which
writes no line. A press that changes nothing writes no line.
`taps form=2 slow_ms=110 gap_ms=60 stops=1 main=alignment soft=levelChange at=40122.7 by=key`

**`pass seq=<n or none> at=<ms> touch_at=<core ms> leg=<name> sheet=<mid or full> tile=<node> from=<node or none>
by=<down or move> stood=<ms or none> since_tap=<ms or none> frame=<n> form=<0 to 3> slow_ms=<ms> gap_ms=<ms>
tap=<main, soft or none> why=<tapped, off, frame or gap> p=<p>`.** One for each passing in `owner-taps` and
`named-taps`: each time the pen's `down` or `move` changes the selection to a tile other than the one selected just
before (the plan's section 5, "The rule of a tap"). `at` is the leg's time and `touch_at` the pen's message's own
`at`. `stood` is `touch_at` less the `touch_at` of the last change of the selection by this touch, or of its `down`,
and `none` for a passing made by a `down`. `since_tap` is `touch_at` less the `touch_at` of the last tap the page
asked for in this leg (by a `pass` or a `stop`), or `none` before the first. `frame` is the page's count of frames
at the passing. `tap` and `why` are the rule's verdict, the first case that applies: `none` with `off` (form 0, or
every tap off by `taps-off`); `none` with `gap` (form 3, `since_tap` a number under `gap_ms`); `none` with `frame`
(a tap was already asked for in this frame, which is to say that an earlier `pass` or `stop` line of the leg with
`why=tapped` carries the same `frame`); `soft` with `tapped` (form 2, `stood` a number under `slow_ms`); else
`main` with `tapped`. A change of the selection by a `cancel`, by the page's script, or to paper writes no `pass`
line, nor does a `down` onto the tile already selected; a move back from paper onto a tile writes one. A `pass`
line stands directly after the `select` line of its change (5b's `select` line, with `by=down` or `by=move` and
`what=tile`), with no line between, and names the same `tile`; so every such `select` line of `owner-taps` and
`named-taps` is followed by a `pass` line, and no other `select` line is.
`pass seq=413 at=40188.3 touch_at=81301140.62 leg=owner-taps sheet=full tile=w51022 from=w51021 by=move stood=21.72 since_tap=21.72 frame=2410 form=2 slow_ms=110 gap_ms=60 tap=soft why=tapped p=6.4`

**`stop kind=<near, far or edge> seq=<n or none> at=<ms> touch_at=<core ms> leg=<name> frame=<n> form=<0 to 3>
stops=<0 or 1> tap=<main or none> why=<tapped, off, stops_off or frame> p=<p>`.** One for each stop in
`owner-taps`: `near` where a `magnify` brings `p` from under the nearest view (48) to it, `far` where one brings it
from over the furthest view of the leg (6.125) to it, and `edge` where a `scroll` moves the stage's centre onto the
edge of the disc that holds it on the sheet from inside it, once for each arrival at the edge. The keys `=` and
`-` make no stop. Written whether or not the taps at the stops are on, so that the count of stops is known:
`why=stops_off` where they were off, `off` in form 0, `frame` where a tap was already asked for in this frame.
`stop kind=near seq=520 at=61002.9 touch_at=81321951.20 leg=owner-taps frame=3612 form=3 stops=1 tap=main why=tapped p=48`

**`show sheet=<mid or full> at=<ms> p=<p>`.** In `owner-taps`, at its start (`at=0`) and at each `C`, which
changes the sheet shown between `full` and `mid`. Each sheet keeps its own camera across the changes, and the
selection of the sheet left is cleared by the page's script before the other is shown: where a tile was selected,
that writes a `select … what=none tile=none by=script` line, and no `pass` line.
`show sheet=mid at=52210.0 p=6.125`

## The order of a session of round 5c

A session of `round=5c` holds, in this order: `session`, `build`, `power`, `display`, `precision`, `stage`, `face`,
the three `sheet` lines, `trackpad`, the scene's `trial` lines, `atlas`, `kept`, the two `index` lines; the `pad`
lines of the pad's trial and the answers `trial_vanished` and `trial_back`; the legs `family-near`, `family-far`,
`family-max` and `family-long`; `named-rings-1` and `named-rings-2`, each between a `pad on=1 cause=key at=none`
line and a `pad on=0 cause=page at=none` line, with their twenty `target` and `choice` lines, and the answer
`rings_confused` after the second; `taps-free`, with no `pad` line, its `tap` and `press` lines, and the answer
`felt_free`; then, unless a `taps-off` line stands before it, `taps-held`, between its `pad` pair, with its `tap` and
`press` lines, and the answer `felt_held`; then, unless a `taps-off` line stands before it, `taps-kinds` between its
`pad` pair with its `tap` lines and the answers `patterns_differ` and, where that is 1, `softest` and `main_kind`;
then, unless a `taps-off` line stands before it, `owner-taps` between its `pad` pair, with its `taps`, `show`,
`select`, `pass`, `stop`, `tap` and `family` lines, followed by the answers `tap_form`, `tap_value` and `stop_taps`,
then, where `tap_form` is not 0, `tap_late`, `tap_too_many` and `fast_softer`, then `tap_heard` and, where a tap at a
stop was asked for, `keep_stop_taps`; `named-taps` between its `pad` pair, with its `taps` line, twenty `target` and
`choice` lines, and its `pass` and `tap` lines where taps are on; and `done`. A `taps-off why=not_felt` line follows
the answer `felt_held` where that is 0 and no `taps-off` line stands before it. A `taps-off why=slow` line may stand
wherever a reply said so, with what follows it as its paragraph says: the questions of the leg in which it came
are written as usual, and every later part that needs a tap is left out. Where a `taps-off` line stands before
`named-taps`, that leg is sat with no tap and writes no `pass` or `tap` line; the form of its `taps` line is left
to the build. A leg cut short is followed by its `pad on=0`
line with a number for `at`, and then, where the owner runs it again, by a `pad on=1 cause=key at=none` line and the
whole leg once more, as in 5b; where the owner leaves it out, by none of its answers: no `rings_confused` after a
`named-rings-2` left out, no `felt_held` after a `taps-held` left out, and so on (a `taps-held` left out is followed
by the kinds and part 4 with the taps on, since nothing has shown that a tap is not felt; a `taps-kinds` left out by
none of its three answers). A `refused` line may stand wherever the owner pressed T where no panel asked for it. No
`reply`, `shader-check`, `look` or `events-60k` is written in 5c.

A scripted run (`round=all`) holds 5a's lines and 5b's as before (with `owner-family`'s `set` lines now 120, 90, 120
and 150), then the lines of 5c in the order above, with the short legs of the plan's section 9: no `pad on=1` line,
no `answer` line, `played` lines, `panel` lines, every `tap` line with `made=0` and `why=no_pad`, `press` lines of
the Space presses it plays, and the `marker-check` lines above; no `taps-off` line. The `trackpad` line is written
once, among the start lines after the `sheet` lines. The `kept` line stands at the start of 5b's parts and again at
the start of 5c's. In the scripted run `named-rings-1` and `named-rings-2` name two tiles each, one `ring=thin` and
one `ring=heavy`; `taps-free` and `taps-held` hold three `tap` lines with `cause=probe` and a played touch kept still
(so that `touches` is 1) and a `press` after each; `taps-kinds` plays one round of three blocks; `owner-taps` plays
the path below; `named-taps` names two heavy tiles with the taps of form 1 asked for and counted. The panel of
`keep_stop_taps` is shown where a tap at a stop was asked for, whether or not it was made, so that a scripted run
passes it.

**The played path of `owner-taps` in a scripted run** (the plan's section 9). The page's script finds, nearest the
stage's centre, a row of thirteen word tiles each next to the one before, A0 to A12, and the nearest point of paper
beside A9. For each of the forms 1, 2, 3 and 0 in turn (the leg opens in form 1 at 12 px, and the keys 2, 3 and 0 are
played between), one touch, each step played by the first frame at or after its time from the touch's start: a `down`
at A0's centre at 0 ms; a `move` to A1 at 300 and to A2 at 600; one batch of `move`s to A3, A4, A5 and A6 at 900; one
batch to A7 and A8 at 940; a `move` to A9 at 1,250; a `move` onto the paper beside A9 at 1,550 and back onto A9 at
1,850; and the `up` at 2,150; then 300 ms before the next key. Then, still in form 0, a fresh touch: a `down` onto A9,
which is already selected and writes no `pass` line; a `move` onto A10 300 ms later, a passing (`why=off`); 300 ms later
a second played touch, which cancels the first, so that the selection goes back to A9 with a `select … by=cancel`
line and no `pass` line; and 100 ms later the `ended` of both touches. Then the key 1; the key S; a played `magnify`
of +300 per cent about the middle, which brings `p` to 48 (`stop kind=near` with a tap), and one more, at the bound
(no `stop`); a played `magnify` of −95 per cent, which brings `p` to 6.125 (`stop kind=far`); played `scroll`s of 2,000
points to the left until the centre is held at the disc's edge (`stop kind=edge` with a tap at the first, none at the
next); the key C, which clears the selection of `full`, A9, by the page's script (a `select … what=none by=script`
line and no `pass` line) and writes `show sheet=mid`; on `mid` a fresh touch, a `down` and two `move`s onto tiles,
which write `pass` lines, and its `up`; and the leg ends. In form 1 the batch at 900 gives one tap and three
`why=frame`; in form 2 the `move` to A7, 40 ms after A6, is `soft`; in form 3 the second and later of the batch at 900
are `why=gap`; in form 0 every passing is `why=off`. These follow from the rule whatever the frames' lengths but for
form 2's `soft`, which needs the two batches to fall in different frames, so frames under 40 ms: statement 20's test
asks of form 2 only that one `soft` stands, and works every line's verdict out from its own fields.

**The questions of a scripted run** are passed by keys chosen so that every part is played: `felt_free` by N,
`felt_held` by Y, `patterns_differ` by Y, `softest` by 3 and `main_kind` by 2 (so that `soft` is `levelChange` and
`main` is `alignment` and form 2 can be chosen), and every question of part 4 and `rings_confused` by N.

## The legs

The names are the plan's (section 3), and the reckoning reads these and no other: `shader-check`,
`owner-read`, `far-60k`, `pinch-60k`, `most-13k`, `most-60k`, `most-wide`, `owner-far`,
`owner-most`, `slide-far`, `slide-read`, `slide-near`, `pinch-steps`, `owner-steady`,
`owner-marks` and `wake`, and round 5b's `events-60k`, `family-near`, `family-far`, `family-max`,
`pad-far`, `pad-most`, `owner-named`, `owner-named-12` and `owner-family`, and round 5c's `family-long`,
`named-rings-1`, `named-rings-2`, `taps-free`, `taps-held`, `taps-kinds`, `owner-taps` and `named-taps`. A leg of
round 5a stands once in a session. A leg of round 5b may stand more than once: an owner's leg that the pad was let go in is
run again whole, from a new `leg` line of the same name, and the reckoning takes one of them (below). In
a number's name a hyphen is written as an underscore: `far-60k` is `far_60k`, `slide-read` is
`slide_read`, `owner-named-12` is `owner_named_12`, `named-rings-1` is `named_rings_1`.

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

A session of `round=5c` and a scripted run of `round=all` are in "The order of a session of round 5c", above.

A scripted run (`round=both`, as round 5b's code wrote it) holds 5a's lines as now, with the `session` line saying `round=both`
and `scripted=1`; then 5b's lines in the order above from the `kept` line on, in their short forms: the
legs of the plan's section 8, the `look` lines with no answer, `played` lines, a `refused` line after the
played T, `panel` lines, no `pad on=1`, no `answer`; then `done`. The start lines (`session` to `atlas`)
are written once.

## The reckoning

    python3 harness/F.6/reckon.py --session <folder> [--session <folder> ...] --results <folder> [--replace N[,N...]]

`--session` is given once for each session, one at least, and `--results` once; the folders exist. With
either left out, the command writes nothing and ends with a status other than 0. It reads
`<session>/session.log` of each (and, for statement 18 alone, `<session>/pad.jsonl`), writes only into the
results folder, changes nothing under `harness/F.6/`, nothing in the folder it is run from and nothing in a
session's folder, and ends with status 0 where it read the logs, whatever the verdicts. It covers statements 1 to
5, 9, 11 to 16, 18 and 19. A log with no `session` line has no result for any statement: for each of those sixteen
the command prints `sNNN no result session`.

### Several sessions

**The rounds.** Each session's `session` line gives its round (`5a` where it has none), and a session's
stamp is its folder's name. The command refuses, with status 2, a sentence on standard error, nothing
written to the results folder and nothing printed as a result: a session that names a round that is none of
`5a`, `5b`, `5c`, `both`, `all` and `sleep`; two sessions of one round, 5c among them; a scripted
session (`scripted=1`) beside any other session; and a session of `round=both` or `round=all` with `scripted=0`
(its sentence says that it is of all the rounds and was not scripted: only a scripted run is). The
order of the `--session` words decides nothing: the rounds do. A session of round 5c is told by `round=5c` on its
`session` line and by nothing else.

**What each statement takes from which round.**

| Statements | Parts from |
|---|---|
| 3, 5, 11, 12, 16 | round 5a (a scripted run's 5a parts in a run of `both`) |
| 4 | the session of round `sleep` where one is given, else round 5a |
| 1, 2, 9 | round 5a and round 5b, as their rules say: a 5a leg and answer from the session of 5a, a 5b leg and answer from the session of 5b, and nothing from whichever session happens to hold a line of that name |
| 14 | round 5b |
| 13, 15, 18, 19 | round 5c, with round 5b's figures beside 13 and 15 where a session of 5b is given |

Statements 13 and 15 were round 5b's and are round 5c's now: a session of 5a and one of 5b together give no result
for them. A statement whose round is not among those given prints `sNNN no result round-5b (no session of round 5b
was given)` (or `round-5a` or `round-5c`, naming the first round that is lacking, 5a before 5b before 5c) and
writes nothing. A scripted session of `round=all` stands for 5a, 5b and 5c at once, and one of `round=both` for 5a
and 5b (so that a scripted folder of round 5b still reckons, and prints `no result round-5c` for 13, 15, 18 and
19); neither gives a result file (below).

**Power** bars statements 1, 2 and 15 (see "Mains power") where any session by hand that they draw on
was off mains power or had Low Power Mode on, or has no `power` line.

**The commit and the note.** A result's `commit` is that of the session of the last round its statement draws
on, in the order 5a, 5b, 5c, but for statement 4 with a sleep session (the order of the rounds decides, and neither
the clock nor the order of commits in git): 5b's for 1, 2, 9 and 14, 5a's for 3, 5, 11, 12 and 16, 5c's for 13, 15,
18 and 19. Where a result draws on two sessions (statements 1, 2 and 9 when
a session of each round is given), its note begins "Its parts come from two sessions: round 5a's of
{stamp} on {commit} and round 5b's of {stamp} on {commit}." with each stamp and each commit as the
sessions have them, and its numbers gain `sessions`, 2. A result drawn from one session has no
`sessions` number, and none is printed in a scripted run. Statements 13 and 15 add, where a session of 5b is given,
a sentence to their note: "Round 5b's figures beside it come from {stamp} on {commit}." with the 5b session's stamp
and commit.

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
field), with the leg's hyphens written as underscores. Round 5c adds `read lag_max_ms_<leg> <ms>` for each leg of
5c that is present, and, where a session of 5c is given: `read felt_free <0 or 1>`, `read rings_confused <0 or 1>`
and `read tap_heard <0 or 1>`, each where the session holds an answer of that name; `read taps_off <none, slow or
not_felt>`, from the session's `taps-off` line; `read taps_unanswered <n>`, a lower bound, the count of `seq`
numbers from 1 to the greatest named by any `pass`, `stop` or `tap` line that no `tap` line carries (the page's own
set of asks not yet answered is not logged, so that a last ask of a probe or a kind that never came back is not
seen); `read tap_call_us_max <µs>`, the greatest `call_us` among all the `tap` lines (0 where there is none); `read
stops_made <n>`, the count of `tap` lines with `cause=stop` and `made=1`; and `read trackpad_<key> <value>` for each
of the four settings of the `trackpad` line (`force_suppressed`, `actuate_detents`, `actuation_strength`,
`first_click_threshold`), the value as written, `none` included; and `read tap_first_call_us <µs or none>`, the
`call_us` of the session's first `tap` line with `made=1` (first as the lines stand in the log), or `none` where
there is none (a scripted run has none, since it makes no tap). Where sessions of 5b and 5c are given apart, `read
lag_max_ms_<leg>` of a leg that both rounds have (`family-near`, `family-far` and `family-max`) is printed twice,
5b's first.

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
of it is at 1000 ms. The legs of round 5c that statements 13, 18 and 19 read (`named-rings-1`, `named-rings-2`,
`named-taps`, `taps-free`, `taps-held` and `owner-taps`) are present by their `leg` line alone, as the legs they read
are for their `choice`, `tap`, `press`, `pass` and `stop` lines: the leg taken is the last of its name not cut short
that has a `leg` line, whatever frames it has (a leg that was run through in under a second has none at 1000 ms).
Statement 15's `family-long` is read whole as the other family legs are.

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
to `s005.json`, `s009.json`, `s011.json` to `s016.json`, `s018.json` and `s019.json`; statements 17 and 20 are
tests and have no result of the reckoning. A result is written once its statement is not lacking a part; a verdict of `fails` is a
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
and 2 draw on both sessions and are barred by either; 15 draws on the session of round 5c alone. The
other statements do not read the `power` line.

**A scripted session** (`scripted=1`, a run of `round=both` or `round=all`) gives no result file at all and has no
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

Round 5c's (it was 5b's, and a session of 5b alone gives no result for it now). Needs the legs `named-rings-1` and
`named-rings-2`, each the last of its name that was not cut short; the parts are named `named-rings-1`,
`named-rings-2`, `choices` and `taps`, in that order. The choices of a leg are its `choice` lines; an `early-touch`
line is no choice and is not counted. `choices` is lacking where either leg has not twenty `choice` lines, or where
the `choice` lines with `ring=heavy` of the two legs together are not twenty. `taps` is lacking where a `choice`
line of either leg has a `taps` other than 0, or a `tap` line stands among the leg's lines or names it by `leg=`
(the choices were not made as the rule says).

**A ring's figures.** For each ring `heavy` and `thin`, from the `choice` lines of the two legs with that `ring`
and the `target` lines of the two legs with that `ring`, the numbers are named with the ring and then a name from
this list, as `heavy_median_ms`: `choices` (the count), `right` (the count with `right` 1), `right_share` (`right`
over `choices`), `lifts` (the count with `how=lift`), `median_ms` (the median of `time_ms` over the lifts, the mean
of the two in the middle for an even count, 0 where there is none), `look_median_ms` and `slide_median_ms` (the
medians, over the lifts, of `first_at` less `shown_at` and of `end_at` less `first_at`, worked out on the decimals as
written, 0 where there is none), `slid_share` (the count with `slid` 1 over `choices`), `off_units_median` and
`off_mm_median` (the medians of `off_units` and `off_mm` over every choice of the ring), `mm_w_median` (the median
of `mm_w` over the ring's `target` lines), and `chars_1`, `chars_2`, `chars_3`, `chars_4` and `chars_5_or_more`, the
count of the ring's `target` lines whose `chars` is that number (or five and over). The same sixteen numbers of
the leg `named-taps` (the last not cut short, where it is present and has at least one `choice` line) are named
`named_taps_<name>`; its absence is no part missing, and its figures are in no rule. Besides: `char_height_pt`, the
`height` of the `leg` line of `named-rings-1` times its `p_from`; and `stage_width` and `stage_height`, those of
the last `stage` line before that `leg` line. Where a session of round 5b is given and holds the leg `owner-named`
(the last not cut short, with at least one `choice` line), eleven more numbers of its own, `owner_named_choices`,
`owner_named_right`, `owner_named_right_share`, `owner_named_lifts`, `owner_named_median_ms`,
`owner_named_slid_share`, `owner_named_off_units_median`, `owner_named_off_mm_median`, `owner_named_mm_w_median`,
`owner_named_mm_h_median` and `owner_named_char_height_pt`, worked out as round 5b's statement 13 worked them out
(the `mm_h` and the height in points from that leg's lines), and the same eleven for `owner-named-12` as
`owner_named_12_<name>`; their absence is no part missing, and they are in no rule.

It **holds** where `heavy_choices` is 20, `heavy_right` times 10 is at least 9 times `heavy_choices` (in whole
numbers: at least 18 of 20), and `heavy_median_ms` is under 3000 (strictly). A choice that ends at a cancel is not
right and counts in `choices`, not in `lifts` and not in the medians. The thin ring's choices, `named-taps` and
round 5b's are in no rule. The note says, where a session of 5b is given, "Round 5b's figures beside it come from
{stamp} on {commit}."

### Statement 14: a rest of `family_rest_ms` is right

Round 5b's, whose wording and code do not change: its rest by default stays 180 here, since the session of 5b it
reads began at 180 (its `kept` line says so), while the page now starts at 150. Needs the leg `owner-family` (the last not cut short); in it at least one `select` line with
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

Round 5c's, on the rule of round 5b (it was 5b's). Needs the legs `family-near` and `family-far` (each the last not
cut short), each with five `family` lines (the part `lightings` otherwise: a scripted run's two); the parts are
named `family-near`, `family-far` and `lightings`. Of the ten lines, all counted whatever their `by`: each has
`words` of at least 90 and an `arrive_ms` that is a number of at most 175; `arrive_ms=none` is a lighting that never
arrived in full. A lighting's **arrival frames** are the `frame` lines of its leg, every frame of the leg included
(those of the first second among them), whose `at` is more than the lighting's `lit_at` and at most `lit_at` plus
`arrive_ms`, worked out on the decimals as written and rounded to nine places (so that the frame drawn in full is
in, and the frame in which the rest ended is not); a lighting that never arrived has none. A frame is lost where its
`ms` is over 20 (strictly). Numbers: `lightings` (the count of the ten lines); `words_min`; `arrive_max_ms` (the
greatest `arrive_ms` that is a number, 0 where none is); `build_max_ms`; `never_arrived`; `lost_frames` (the count of
arrival frames, over the ten lightings, that are lost); where the leg `family-max` is present (the last not cut
short), `max_lightings`, `max_arrive_max_ms` and `max_build_max_ms`; where the leg `family-long` is present (the last
not cut short), `long_lightings` (its `family` lines), `long_arrive_max_ms` (the greatest `arrive_ms` that is a
number, 0 where none is), `long_frames_in` and `long_over_20_in` (its arrival frames over all its lightings, and the
count of them that are lost), and `long_frames_out` and `long_over_20_out` (every other `frame` line of the leg,
the frame in which a lighting was built among them, and the count of them with `ms` over 20); and, where a session of
round 5b is given and holds its legs `family-near` and `family-far` (each the last not cut short), `b_lost_frames`,
the count of lost arrival frames in those two legs, worked as above from that session's lines. These are given beside
the rule and are in none; the absence of `family-max`, `family-long` or the session of 5b is no part missing.

It **holds** where `lightings` is 10, `words_min` is at least 90, `arrive_max_ms` is at most 175, `never_arrived` is 0
and `lost_frames` is 0. Power bars it (see "Mains power"), and it draws on the session of round 5c alone. The note
says, whatever sessions are given: "Round 5b's run of this statement failed on one frame of 34 ms, 84 ms into the
second lighting of family-far (session 2026-12-20T20-52-55Z, commit 7c92f6e); that run's result is not in git." Where
a session of round 5b is given, the note says besides what that session's lines give: "Round 5b's session {stamp} had
no frame over 20 ms within its arrivals." where `b_lost_frames` is 0, and else, for each such frame in the order of
the legs `family-near`, `family-far` and of the lines, "Round 5b's session {stamp} had a frame over 20 ms within an
arrival: {leg} at {at} ms, {ms} ms long, {into} ms into lighting {k}." with `{at}` the frame's `at`, `{ms}` its `ms`,
`{into}` its `at` less the `lit_at` of its lighting, `{k}` the lighting's place among the leg's `family` lines from 1,
each number as written in the line or worked out on the decimals as written and written without a needless `.0`.
And it says, where a session of 5b is given, "Round 5b's figures beside it come from {stamp} on {commit}."

### Statement 16: the marks' clutter

Needs the leg `owner-marks` (present, as above) and the answer `marks_clear`; the parts are named
`owner-marks` and `marks_clear`. Numbers: `marks_clear` (the answer); `mk_on_max` and `mk_mid_max`:
the greatest `mk_on` and the greatest `mk_mid` among every `frame` line of the leg (the first second
included). It **holds** where `marks_clear` is 1. The note says, in the words `stand-in pictures`,
that the marks are the designer's stand-in pictures.

### Statement 18: a tap is felt with the pad held

Round 5c's. Needs the leg `taps-held` (the last not cut short), at least six `tap` lines of it with `made=1`,
`held=1` and `touches` of at least 1 (**the six** are the first six of them, by their place in the leg), the answer
`felt_held`, and the session's `pad.jsonl` with a `device` line; the parts are named `taps-held`, `taps`,
`felt_held` and `pad.jsonl`, in that order, and `pad.jsonl` is named where the folder holds no such file or the
file holds no `device` line (`s018 no result pad.jsonl (the session of round 5c has no pad.jsonl, or it has no
device line)`).

**A tap's press** is the first `press` line of the leg whose `at` is after the tap's `rx` and at most 1,500 ms after
it (`rx < at <= rx + 1500`): a press at the tap's own `rx`, or 1,500.1 ms after it, is not its press. A tap's
press is looked for over every `tap` line of the leg with `made=1` (those after the sixth and those with `touches`
0 among them). **A stray** is a `press` line of the leg that is the press of no such tap: a second press within one
tap's 1,500 ms is a stray, since only the first is its press. The six taps' times are their `rx` in `session.log`;
the `tap` lines of `pad.jsonl` are not read for their times.

**The lines read from `pad.jsonl`** are its `touch`, `click`, `pressure` and `tap` lines whose `tag` is `taps-held`,
by their `t` (the application's clock), and its one `device` line (it stands wherever the session's first touch put
it, and has no `part` and no `tag`), whose `width_mm` and `height_mm` give the trackpad's size. A `touch` line's `x`
and `y` are fractions of the trackpad's width and height, and its `stroke` names the finger. **A touch's movement in
a window** is the greatest distance, in millimetres, from its place as the window begins to where any of its `touch`
lines within the window puts it, the distance worked out as the square root of (the difference of `x` times
`width_mm`) squared plus (the difference of `y` times `height_mm`) squared; its place as the window begins is where
the last `touch` line of the same `stroke` before the window put it, or, where the leg has none, where its first
`touch` line within the window puts it. A window in which no touch has a line has no movement. **The window after a
tap** runs from the tap's `rx` to 100 ms after it, and **the window before** from 700 ms before the tap to 600 ms
before it, each closed at both ends. The movement of a window is the greatest over the touches that have lines in it.

Numbers, the rule's: `taps` (6, the count of the six), `matched` (of the six, the count that have a press),
`strays` (over the leg), `felt_held` (the answer), `clicks_near` (the count of `click` lines of the leg that fall in
a window after any of the six), `moved_after` (the count of the six after which a touch moved more than 0.25 mm in
the window after) and `moved_before` (the count of the six windows before in which a touch moved more than 0.25
mm). Beside the rule: `free_taps` (the `tap` lines of the leg `taps-free`, the last not cut short, with `made=1`; 0
where the leg is not there), `free_matched` (of them, the count that have a press of that leg), `free_strays`,
`felt_free` (the answer, 0 where there is none), `match_median_ms` and `match_max_ms` (the median and the greatest of
`at` less `rx` over the matched of the six, 0 where none), `move_after_max_mm` and `move_before_max_mm` (the greatest
movement in the windows after and before the six, 0 where none), `pressure_after` and `pressure_before` (the count
of `pressure` lines in the windows after and before the six) and `call_us_max` (the greatest `call_us` of the `tap`
lines of the two legs). The values of the `trackpad` line are in the `read` lines, since a value can be `none`.

It **holds** where `matched` is at least 5, `strays` is at most 1, `felt_held` is 1, `clicks_near` is 0 and
`moved_after` is at most `moved_before` plus 1. A session with no such leg, or whose leg has fewer than six such
taps, gives no result, and so does one whose folder holds no `pad.jsonl` or whose `pad.jsonl` holds no `device` line.
The free stretch has no movement half. In a scripted run the command prints `taps`, `matched`, `strays`, `free_taps`,
`free_matched`, `free_strays`, `match_median_ms`, `match_max_ms` and `call_us_max` from `session.log`, and the numbers
that need `pad.jsonl` only where its `device` line is there.

### Statement 19: the taps kept

Round 5c's. Needs the leg `owner-taps` (the last not cut short; a session with a `taps-off why=not_felt` line, in
which the leg was not run, has no result for it), the answers `tap_form` and `tap_value`, `pass` lines of the leg on
both sheets (`sheet=mid` and `sheet=full`), at least twenty kept taps, a kept `pass` with `stood` under 50, and, where
`tap_form` is not 0, the answers `tap_late`, `tap_too_many` and `fast_softer`; the parts are named `owner-taps`,
`tap_form`, `tap_value`, `sheets`, `kept-taps`, `kept-fast`, `tap_late`, `tap_too_many` and `fast_softer`, in that
order. A `pass` line is **of the kept form** where its `form` is `tap_form` and, in form 2, its `slow_ms` is
`tap_value`, or, in form 3, its `gap_ms` is `tap_value`. **A kept tap** is a `tap` line of the leg with `cause=tile`
and `made=1` whose `seq` is the `seq` of a `pass` line of the kept form. `kept-taps` is lacking where there are fewer
than twenty kept taps; `kept-fast` where no `pass` line of the kept form has a `stood` that is a number under 50 (a
`stood` of `none` is not under 50).

Numbers, the rule's: `tap_form`, `tap_value`, `kept_passes` (the `pass` lines of the kept form), `kept_taps`,
`kept_fast` (the `pass` lines of the kept form with `stood` under 50), `taps_off_slow` (1 where a `taps-off` line
with `why=slow` stands anywhere in the session, else 0), and the answers `tap_late`, `tap_too_many` and `fast_softer`
where they were given. Beside the rule: `stop_taps` and the answers `keep_stop_taps`, `tap_heard`,
`patterns_differ`, `softest` and `main_kind`, each where given; `stops_near`, `stops_far` and `stops_edge` (the
leg's `stop` lines of each kind); for each form k from 0 to 3, `form_<k>_secs`, `form_<k>_passes` and
`form_<k>_taps` (the leg's time in the form, in seconds, the count of its `pass` lines of that `form`, and the count
of kept-style taps named by them: `tap` lines with `cause=tile` and `made=1` whose `seq` is that of a `pass` line of
that `form`; the seconds from the `taps` lines, each form's stretch running from a `taps` line's `at` to the next's,
and the last to the `at` of the leg's last `frame` line, divided by 1000); `late_median_ms` and `late_max_ms` (over the
`tap` lines of the leg whose `late_ms` is a number, 0 where none); `call_us_max` (over all the `tap` lines of the
leg); `passings_back` (the count of `pass` lines whose `tile` is the `from` of the `pass` line before them in the leg,
where the line before them asked for a tap (`seq` a number) and their `touch_at` is at most 100 ms after its
`touch_at`); and `over_20_share_taps` and `over_20_share_free` (the share of the leg's `frame` lines with `ms` over 20
among those with `taps` of 1 or more, and among those with none, each 0 where there are no such frames).

It **fails** where a `taps-off` line with `why=slow` stands anywhere in the session, since a call to make a tap took
more than 50 ms: with or without the leg `owner-taps` and the answer `tap_form`, since the harness leaves the leg out
after a slow call in `taps-free`, `taps-held` or `taps-kinds`, and the taps did not come in time all the same. It
also **fails** where `tap_form` is 0 (the owner does not want the taps); for that verdict alone the leg and the answer
`tap_form` must be there (otherwise no result, naming the first part lacking). Where a slow line stands and the leg
`owner-taps` is not there, the numbers are `taps_off_slow` (1) and, each where the session holds the answer,
`patterns_differ`, `softest` and `main_kind`; the others need the leg or its answers and are not given. Where the leg
is there, a slow line fails it likewise, with the numbers that the leg and its answers give. Otherwise it **holds** where `kept_taps` is at
least 20, `kept_fast` is at least 1, the `pass` lines of the leg stand on both sheets, `tap_late` and `tap_too_many` are
0 and `fast_softer` is 1; and **fails** where those parts are there and one of the three answers is the other way. In
a scripted run the command prints the numbers that need no answer: `taps_off_slow`, `stops_*`, `form_*`, `late_*`,
`call_us_max`, `passings_back` and `over_20_share_*`.

**A slow call in `taps-free`, and statements 13, 15 and 18.** The session a slow call in `taps-free` leaves is one
the harness can write: the line `taps-off why=slow` stands in `taps-free` (its leg goes on with no tap, and
`felt_free` is answered as usual), no `taps-held`, `taps-kinds` or `owner-taps` follows and none of their answers,
and `named-taps` is sat with no tap (`taps form=0`, its choices `taps=0`, no `pass` or `tap` line). Its statement 19
**fails**, with `taps_off_slow` for its one number. Its statements 13 and 15 read their own legs, which the slow
line does not touch, and give the verdict that those legs give. Its statement 18 gives no result, naming
`taps-held`, since the leg is not there. A slow call in `taps-held` leaves the same, except that the leg
`taps-held` and the answer `felt_held` stand (with the taps made until the call); `taps-kinds`, its three answers and
`owner-taps` do not. The kinds' answers are among the numbers of statement 19 only where the call came in
`taps-kinds`. Statement 19 fails in the same way, and statement 18 is worked as its rule says, which gives no result
naming `taps` where fewer than six taps were made with the pad held and a touch down (the harness asks for no more
after the slow call).

## `pad.jsonl`, beside `session.log`

Every session folder made by a start with a window from round 5b's code on, a scripted run's among them,
holds `pad.jsonl` as well as `session.log`: the application's own log of the pad, which the reckoning reads
for statement 18 alone ("Statement 18") and for nothing else (the 5a sitting's folder, made before, has none; a
made-up session of the tests holds `session.log`, and `pad.jsonl` where statement 18 is to be reckoned). It is one JSON object a line, each with `kind`, `t` (the event's time where there is one; a played
event's is the moment it was played), `rx` (the moment the application took it), `part` and `tag` (the part's
number, 0 to 6, and the leg's name, as the page gives them through `pad_part`), and the fields of its kind:
`event`, `cursor` (one for each call on the cursor, with `call` and `result`), `nativekey`, `touch` (with
AppKit's own `x` and `y`, `y` from the lower left: the channel sends `y` flipped), `scroll` (with `dx`, `dy`,
`phase`, `momentum`, `after_lift`, `fingers` and `precise`, 1 where AppKit says its deltas are points, as a
trackpad gives them, and 0 where they are lines), `magnify` (with `magnification`, `phase`, the `x` and `y`
sent and `mid`), `click` (with `edge`, `stroke` and `stage`), `pressure` (with `stroke`, `value` and `stage`), `diag`, and
the watcher's own lines. A `touch` line has `phase`, `stroke`, `x`, `y`, `resting` and `fingers`, and the one `device`
line, written once at the first touch of a start with no `part` and no `tag`, has `width_mm` and `height_mm`. Round
5c adds the `tap` kind, written by `src/pad/tap.rs` for each tap asked for, in every run with a window:
`{"kind": "tap", "t": <core ms>, "rx": <core ms>, "part": <n>, "tag": "<leg>", "seq": <n>, "pattern": "<pattern>",
"cause": "<cause>", "touch_at": <core ms or null>, "made": <0 or 1>, "why": "<why>", "call_us": <µs>, "held": <0 or
1>, "touches": <n>}`, whose `t` and `rx` are both the application's clock read just before the call, and whose other
fields are those of the `tap` line of `session.log`; `part` is round 5c's part number (0 the start, 1 to 5 the
parts, 6 the end) where a session of 5c or the 5c parts of a scripted run are in hand. The channel's `key` message
gains `at`, the key event's own time on the application's clock, which the page writes as a `press` line's `at`;
nothing in `pad.jsonl` changes for it. A scripted run starts no watcher
and makes no call on the cursor, so its file has no `cursor` line, and its `touch`, `scroll` and `magnify`
lines are the played ones.

## What a scripted run must show (the tests of statements 17 and 20 read it)

`f6-harness --scripted --into DIR`, with `F6_CURSOR_TRAP=1` set, ends with status 0 (never 87) within
420 seconds, and its last line on standard output is the session's folder under `DIR`. That folder's
`session.log` has `round=all` in its `session` line; a `panel` line for each panel of the three rounds (the
test counts at least 18 and looks for one before each of 5b's and 5c's first legs, the titles being the builder's);
frames in every leg that a scripted run makes, which are the legs of 5a but `owner-far`, `owner-most`,
`owner-steady`, `owner-marks` and `wake`, those of 5b but `owner-named-12`, and every leg of 5c (the leg
`shader-check`, which runs by its reads, is held to its `leg` line alone); a `refused` line for the T it played; no
`pad` line with `on=1`; no `answer` line; and ends with `done`. The parts of 5b are played and not their legs alone (the plan's section 8), and the log shows it: a
`kept` line and an `index` line for each of `mid` and `full`; a `family` line in each of `family-near`,
`family-far` and `family-max`, with `words` of 100 or more in the first two; in `owner-named` four `target`
lines and four `choice` lines, at least one `select` line, an `early-touch` line, a `choice` with `how=cancel`
(not right) and a `choice` with `how=lift` and `right=1`; in `owner-family` the `set name=family_rest_ms`
lines with the values 120, 90, 120 and 150 in turn, a `family` line with `by=touch`, and a `family` line
with `whole=0` and `arrive_ms=none` (the lighting that the next selection cut short); and `played` lines for
`events`, `touches` and `key`. The parts of 5c are played too: a `trackpad` line; a `kept` line with
`family_rest_ms=150`; a `family` line in each of `family-near`, `family-far`, `family-max` and `family-long` (of
100 words or more but in `family-max`; three in `family-long`); two `target` and two `choice` lines in each of
`named-rings-1` and `named-rings-2`, one with each `ring`, and two with `ring=heavy` in `named-taps`; in each of
`taps-free` and `taps-held` three `tap` lines with `cause=probe` and three `press` lines; in `taps-kinds` a `tap`
line of each pattern, single and in a run; in `owner-taps` a `taps` line for each of the forms 1, 2, 3 and 0,
`pass` lines under each, a `stop` line of each of `near`, `far` and `edge`, and a `show` line of each sheet; every
`tap` line says `made=0` and `why=no_pad`, and `pad.jsonl` holds a `tap` line for each `tap` line of the log, each
with `made=0` and `why=no_pad`. `reckon.py` given that folder prints a number for each of statements 13, 14, 15, 18
and 19, the numbers of 1, 2 and 9 drawn from the legs of rounds 5a and 5b, and every number that a scripted run of
5a gives, and writes no file. Beside `session.log` the folder holds `pad.jsonl`, with at least one `touch` line and
one `scroll` line (the played ones, the scroll with its `precise` field) and no `cursor` line. Statement 20's test
holds the lines of `owner-taps` to the plan's rule of a tap (its claims are in the test's own file). The `atlas` line of the run says `height=0.8`, and the counts of statement 3's
`atlas` line follow it (`cell=92 glyph_px=76.8 pages=3`).

### What statement 20 holds the taps of a scripted run to

Statement 20's test reads the scripted run that statement 17's test makes (one run, made once). It works each
verdict out from the line's own fields and holds the fields to the played path:

- Each `pass` line's `tap` and `why` are what the rule gives from its own `form`, `stood`, `since_tap`, `frame`,
  `slow_ms` and `gap_ms`, the first case that applies: form 0, none and `off`; form 3 with `since_tap` a number under
  `gap_ms`, none and `gap`; an earlier `pass` or `stop` line of the leg with `why=tapped` and the same `frame` (the
  `frame` case is worked out from those lines, since a line's own `frame` cannot say it), none and `frame`; form 2 with
  `stood` a number under `slow_ms`, `soft`; else `main`. `seq` is a number exactly where `why` is `tapped`.
- The fields are what the played path makes them: a passing made by a `down` has `stood=none`; in each touch of the
  path (a touch begins with a `pass` line `by=down`) the passings to A1, A2 and A3 have `stood` within 50 ms of 300, and
  so does the move back from paper onto A9, since the move onto paper counts as a change; the second and later passings
  of a batch (A4, A5 and A6 of the batch at 900 ms, A8 of the batch at 940 ms) have `stood` under 10 ms; and
  `since_tap` is `none` until the leg's first tap and, on every later passing, equals its `touch_at` less that of the
  last `pass` or `stop` line before it whose `seq` is not `none`.
- No two `pass` or `stop` lines of the leg with a number for `seq` share a `frame`. Form 1 has a `pass` line with
  `why=frame`, form 2 one with `tap=soft` and form 3 one with `why=gap` (a form is the `form` of the line).
- In `owner-taps` and `named-taps` each `pass` line stands directly after a `select` line with `by=down` or
  `by=move`, `what=tile` and the same `tile`; each such `select` line is followed by a `pass` line, and no other
  `select` line is. The played cancel (a `select` with `by=cancel` and `what=tile`), the page's clearing of the
  selection at C (`by=script`, `what=none`), the move onto paper (`by=move`, `what=none`) and the `down` onto the tile
  already selected (no `pass` line has its `tile` equal to its `from`) write no `pass` line; the move back from paper
  onto a tile writes one, with `from=none`.
- The first pinch to each bound and the first slide onto the edge write a `stop` line each of `near`, `far` and
  `edge`, with a tap (`tap=main`, `why=tapped` and a number for `seq`); the later pinches and slides at the bound
  write none, so the leg holds exactly one `stop` line of each kind.
- Every `seq` named by a `pass` or `stop` line has its `tap` line, whose `cause` is `tile` for a `pass` and `stop`
  for a `stop`, and whose `pattern` is the `main` of the last `taps` line before the naming line where the verdict is
  `main`, and that line's `soft` where it is `soft`. The `tap` lines' `seq` of the whole log run from 1 with none
  missing.
  Every `tap` line of `owner-taps` and of `named-taps` with `cause` tile or stop is named by a `pass` or `stop` line of
  its leg, so that no ask is made outside a passing or a stop. Every `taps` line of a scripted run says
  `main=alignment` and `soft=levelChange`.
- `named-rings-1` and `named-rings-2` have no `tap` line and every `choice` of theirs has `taps=0`.
- Every `tap` line of the log, and every `tap` line of `pad.jsonl`, says `made=0` and `why=no_pad`.
- In the harness's source, read as statement 17's check reads it (comments left out, each name found whole between
  characters that cannot stand in a name): `src/pad/tap.rs` holds `NSHapticFeedbackManager`,
  `performFeedbackPattern_performanceTime`, `ends_at_tap` and `breaks` (the guard of the one function that makes the
  call, and the pure function that decides whether a call sets the breaker, which `tap.rs` is to call and not repeat
  inline; the last two are added to the plan's two names, since no other test holds that they are there); no other file holds any
  of `NSHapticFeedbackManager`, `NSHapticFeedbackPerformer`, `NSHapticFeedbackPattern`,
  `NSHapticFeedbackPerformanceTime`, `defaultPerformer`, `performFeedbackPattern_performanceTime` and
  `performFeedbackPattern`; and `MultitouchSupport`, `MTActuatorCreateFromDeviceID`, `MTActuatorOpen`,
  `MTActuatorActuate`, `MTActuatorClose`, `CGSActuateDeviceWithPattern`, `dlopen` and `dlsym` stand nowhere.
- The pure tests of `tests/logic.rs` pass (statement 17's run of them) and `tests/logic.rs` tries the tap's decision:
  it holds the names `decide` and `ends_at_tap`, the three reasons as quoted words (`"no_pad"`, `"breaker"` and
  `"rate"`), `Decision::Count` and `Decision::Make`, a call 7.9 ms after the last made (written `7.9`, or `7900` in
  microseconds) and one 8 ms after (a number 8, or `FLOOR_MS`), and `ends_at_tap(false)` and `ends_at_tap(true)` It also tries the
  breaker's decision, the pure function `breaks(call_us, first)` of `rules.rs`, which takes the call's microseconds
  (a `u64`) and whether it is the first call that makes a tap in the start, and says whether the call sets the
  breaker: false for a first call of any length, true for a later call of more than 50,000, false for one of exactly
  50,000. `tests/logic.rs` holds the name `breaks` and calls of it as `breaks(<microseconds>, true)` for a first call and
  `breaks(<microseconds>, false)` for a later one (`_` in the number and a `u64` suffix allowed), among them a first
  call of more than 50,000 (200,000 is the lead's case), a later one of more than 50,000 (50,001) and a later one of exactly
  50,000 (`breaks(50_000, false)`, so that a `>=` is seen). The test reads
  them by text, as it reads the other names; the cases are tried by the pure tests that pass.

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
Round 5c's `named-rings-1` and `named-rings-2` write four more of these each (`ring-heavy`, `ring-heavy-outer`,
`ring-thin` and `ring-thin-outer`; "Round 5c's lines", under `marker-check`), of which `ring-thin-outer` is right at a
`diff` of 100 or more and not at 0.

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
