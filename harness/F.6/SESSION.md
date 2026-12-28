# The log of a session of the harness `F.6`, and the reckoning that reads it (rounds 5a, 5b, 5c and 5d, and round 6, which it leaves out)

The acceptance tests that this file names, and their files, were taken out of the tree when the test was finished
(`docs/orchestration/README.md`, section 4). They stand at commit `53c0ef2` under `acceptance/F.6/tool/`. What this file says of tests
describes them as they stood at that commit.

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
reckoning of three sessions at once, and moves statements 13 and 15 to its legs. Round 5d (the plan
`round-five-d-plan.md` and its log form, folded in below under "Round 5d's lines") adds the click that picks a
word, the line kept over blank space, the take-back at the lift and the two marks of a picked word, the statements
21 and 22, the reckoning of four sessions at once, rewords statements 18 and 19 and moves 19 to its own `free`; statements 17, 20 and 22 are
tests and have no number here. Round 6 (under "Round 6: free use after the test" below) came after the test was finished,
adds the leg `six` and its lines, gives no result and changes no statement. Where a paragraph says "round 5a's", "round 5b's", "round 5c's" or "round 5d's" it names the
round of the session that holds the lines it reads (the first line of every session says which). Where a line
of round 5c or 5d changes one of an earlier round's, the older paragraph says so in a sentence of its own, and "Round 5c's
lines" and "Round 5d's lines" hold the rest.

The plans and their log forms that this form names (`round-five-plan.md`, `round-five-c-plan.md`, `round-five-d-plan.md`,
`round-five-d-log-form.md` and the plan of round 5b among them), and the choices and decisions cited as L, O, D and "risk",
were the lead's working papers for each round and are kept outside the repository. This form and the list of statements
(`harness/F.6/statements.md`) hold every rule that was taken from them. A citation of one says where a reason was
written down and gives no rule to look up.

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
  may stand among them without ending the leg. In a scripted run an `again` line withdraws a try of a leg, and every reader takes
  the last try ("The lines of a scripted run alone").

## The lines, in the order they first appear

Each kind is given with its fields, then what they mean, then one example line. The numbers
of the examples are made up, but for those the text itself gives (file 08 sections 4.7,
4.15 and 4.16), and the commit and the digest are placeholders of the right length.

**`session commit=<40 hex digits> scripted=<0 or 1> round=<5a, 5b, 5c, 5d, 6, both, all or sleep>`.** The first
line, once. `commit` is the commit the harness was built on. `scripted=1` marks an agent's run,
which gives no result file. `round` says which round the session is of: `5a` for `--sitting 5a`,
`5b` for `--sitting 5b`, `5c` for `--sitting 5c`, `5d` for `--sitting 5d`, `all` for `--scripted`, which goes through the
parts of 5a, then 5b, then 5c, then 5d, `6` for `--sitting 6` (`scripted=0`) and for `--scripted-6` (`scripted=1`), which
"Round 6: free use after the test" describes and the reckoning leaves out, and `sleep` for `--sleep`. `both` is no longer written, and is still read as before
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
`how` names the first means that worked, in the plan's order (section 5), `texture` tried first and then `attrib`: `texture` where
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
`p_to` are the leg's least and greatest `p`, as planned (the table under "The legs" gives them), except in `family-max`,
whose `leg` line writes its first size, 12, as `p_from` and its second, the furthest view and the smaller of the two, as
`p_to`. `secs` is the leg's length: 0 for
a leg that runs by its frames or its reads (`pinch-steps`, `shader-check`), and the longest
allowed for `owner-read`, 600. The names are the plan's (section 3):
`owner-read`, `far-60k`, `pinch-60k`, `most-13k`, `most-60k`, `most-wide`, `owner-far`,
`owner-most`, `slide-far`, `slide-read`, `slide-near`, `pinch-steps`, `owner-steady`,
`owner-marks`, `shader-check` and `wake`. Round 5b's names are `events-60k`, `family-near`,
`family-far`, `family-max`, `pad-far`, `pad-most`, `owner-named`, `owner-named-12` and
`owner-family`, each with the sheet, `hand`, `p` and `secs` of the plan's section 3, which the table under "The legs" gives; in each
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
Round 5c adds one field at the end, `ring=<thin or heavy>`: `thin` where the tile's ring is
0.11 units outside the plate and `clamp(0.045 p, 1.5, 3)` px wide, which was file 08 section 4.6's ring for a route's tile
when round 5c was sat (file 08 section 7 gives it so), and `heavy`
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
plan's section 3 gives them, which the table under "The legs" sets out. Each leg of round 5c runs on the constants 5.25, 7, 0.8 and 0.3. The named legs and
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
target, before any selection, so a scripted run writes eight. They are read at 6.125 px to a unit. The test of statement 17 holds `diff=0` for every `marker-check` line of rounds 5b and 5c but `ring-thin-outer`, which it holds to 100 or more; the lines of round 5d it holds as "Round 5d's lines" says.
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
Round 5d's code writes two fields more at its end, `clicking` and `clicking_bt` ("Round 5d's lines"); a made-up session of
5c keeps its four, and a reader leaves out what it does not know.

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
and 150), then the lines of 5c in the order above, with the short legs of the plan's section 9, as the table under "The legs" has them: no `pad on=1` line,
no `answer` line, `played` lines, `panel` lines, every `tap` line with `made=0` and `why=no_pad`, `press` lines of
the Space presses it plays, and the `marker-check` lines above; no `taps-off` line. The `trackpad` line is written
once, among the start lines after the `sheet` lines. The `kept` line stands at the start of 5b's parts and again at
the start of 5c's. In the scripted run `named-rings-1` and `named-rings-2` name two tiles each, one `ring=thin` and
one `ring=heavy`; `taps-free` and `taps-held` hold three `tap` lines with `cause=probe` and a played touch kept still
(so that `touches` is 1) and a `press` after each; `taps-kinds` plays one round of three blocks (a block is one kind's single taps and then its quick run of taps 25 ms apart:
by hand, six blocks, kinds 1, 2 and 3 and then the three again, each of three single taps 800 ms apart and a run of twelve; in a
scripted run, one single tap and a run of three); `owner-taps` plays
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

## Round 5d's lines

The kinds below are written by a session of round 5d and by the 5d part of a scripted run, with the changes to
5a's, 5b's and 5c's lines that "The lines of 5a to 5c that change" names. The plan `round-five-d-plan.md` says what
each is for, and its form of the log (`round-five-d-log-form.md`) is folded in here. Where this file settles
something that the plan and the form left open, it says so, and the commit that folds it in says which. Every
rule of the forms of 5a, 5b and 5c stands for every line that this section does not name.

### What stays, and the rules added

- **A session's files.** A session is still a folder with `session.log` and `pad.jsonl`. Each holds one line for each fact, in the order the facts were made. Each line is a keyword and fields of the form `name=value`, with no space in a value (a space is written `_`). Numbers are decimal, with a full stop, and truths are `1` and `0`. A tile is named by its node, as in 5b (`w:4411`), or by `none`. A reader leaves out unknown keywords and fields, so a reader of round 5c reads a session of 5d without failing.
- **Clocks.** As before, a field named `at`, or ending in `_ms`, that measures a time within a leg is on the page's clock, counted from the leg's first frame. A field ending in `_at` that is said to be on the core's clock is in ms on the application's clock (`CLOCK_UPTIME_RAW`, the clock of the channel's events and of `pad.jsonl`'s `t` and `rx`). Round 5d adds two such fields:
  - `down_at` of a `click` line with `edge=down`, which is the click message's `at`;
  - `up_at` of a `click` line with `edge=up`, and of a `lift` line, which is the `at` of the click's up or of the pen's `up`.

  Some fields measure no time within a leg. `since_ms`, `lift_ms` and `pressure_ms` are differences of two times on the application's clock. `ago_ms` is a difference of two times on the page's clock. `time_ms` of a `choice` stays `end_at − shown_at`. Only differences of two fields of one clock mean anything.
- **Distances.** `path_mm`, `depth_mm` and `slid_mm` are in millimetres of the trackpad. A distance across is a fraction of the trackpad multiplied by `plan.pad_width_mm`, and a distance down by `plan.pad_height_mm`, as `off_mm` is reckoned. Each is written with at most three decimals, cut and not rounded, and the cut is defined here and nowhere else: the value written is the greatest number of three decimals that is not above the measure plus 0.000000001 (a millionth of a thousandth), so 0.19996 is written `0.199`, and a measure that is a bound in the figures and is held in floating point as a little under it (0.2 held as 0.19999999999999998) is written as the bound. The take-back compares the measures as written. Its bounds, 1.5 and 0.2, have no more than three decimals, so a measure is under a bound as written exactly where the measure plus 0.000000001 is under it, and a reader can work the verdict out again from the line at every value: a measure written as the bound does not act. The page's `num()` in `log.js`, which writes a number with at most three decimals, then prints it.
- **Numbering.** A click's number, `n` on its `click` lines, counts from 1 through the whole session, and is shared by a down and its up. A lift's number, `n` on its `lift` line, counts from 1 through the whole session, in round 5d's legs.
- **Where round 5d's rules apply.** The line kept over paper, the take-back at the lift, the `lift` line and the pick apply in round 5d's legs alone: `marks`, `click-mid-1`, `click-mid-2`, `click-tempt`, `click-full`, `click-12`, `click-48` and `free`. Every leg of 5a to 5c writes exactly what it wrote.
- **The touch in hand** is the touch the page is following: from the pen's `down` to its `up` or `cancel`, and forgotten at the start of every leg. Its record is every sample the page took of it, each with its camera, as the plan's section 2 gives it. In `free`, the record is emptied, and the touch kept in hand, as the page changes the sheet.
- **`pad.jsonl` is not read by the reckoning for round 5d.** The reckoning reads it for statement 18 alone, from round 5c's leg `taps-held`, as 5c's form says. Statement 22's test reads its `click` and `pressure` lines in a scripted run.

### The lines of 5a to 5c that change

**`session commit=<40 hex digits> scripted=<0 or 1> round=<5a, 5b, 5c, 5d, both, all or sleep>`.** `5d` is new, for `--sitting 5d`. `all` now stands for the scripted run of the four rounds, in the order 5a, 5b, 5c and 5d. A scripted folder of `all` made before round 5d is still read: it has no legs of 5d, and statements 19 and 21 give it no result. `round=all` and `round=both` are written only with `scripted=1`.

`session commit=d24f107e0c1b2a3948576a6b7c8d9e0f1a2b3c4d scripted=0 round=5d`

**`trackpad … clicking=<1, 0 or none> clicking_bt=<1, 0 or none>`.** 5c's line, with two fields more at the end. Each is the setting `Clicking` (tap to click) as `/usr/bin/defaults read` prints it: `clicking` from `com.apple.AppleMultitouchTrackpad`, and `clicking_bt` from `com.apple.driver.AppleBluetoothMultitouch.trackpad`. Each is `none` where the key is absent, or the read failed or took more than two seconds. No rule reads them. The line is written once in every start with a window, as 5c's is, so a session of any round made after round 5d's build carries the two fields, and a reader that does not know them leaves them out. A scripted run has one `trackpad` line, among its start lines.

`trackpad force_suppressed=0 actuate_detents=1 actuation_strength=none first_click_threshold=0 clicking=1 clicking_bt=none`

**`leg`.** 5a's form. The new names are `marks`, `click-mid-1`, `click-mid-2`, `click-tempt`, `click-full`, `click-12`, `click-48` and `free`.

- Every one has `hand=1` and runs on `KEPT`.
- `sheet` is `mid` in each but `click-full`, where it is `full`. `free` opens on `mid` and writes `sheet=mid`; its change to `full` is written as a `show` line.
- The legs that end by count have `secs=0`. `free` has `secs=150`, and `secs=15` in a scripted run, whose halves are 10 s and 5 s.
- `p_from` and `p_to` are 6.125 in `marks`, `click-mid-1`, `click-mid-2`, `click-tempt` and `click-full`, 12 in `click-12`, and 48 in `click-48`. In `free`, `p_from` is 6.125 and `p_to` is 48.
- Every `leg` line of 5d carries `form=3 slow_ms=100 gap_ms=60 stops=0` at its end.
- Each is written only once the pad is held, after its `pad on=1` line. Each hold holds one leg.

`leg name=click-tempt sheet=mid hand=1 read_low=5.25 read_high=7 height=0.8 unmet=0.3 p_from=6.125 p_to=6.125 secs=0 form=3 slow_ms=100 gap_ms=60 stops=0`

**`taps`.** 5c's line. At the start of every leg of 5d it is written once, as `form=3 slow_ms=100 gap_ms=60 stops=0 main=alignment soft=levelChange at=0 by=start`, and never with `by=key`: no key of 5d changes the taps.

**`target … ring=<thin, heavy or none> mark=<plate, ring or none> tempt=<none, edge or touching> from=<node or none> plate=<filled, guide, unmet, inferred or frontier> value=<number or none>`.** 5c's line, with five fields more at the end. `n` runs from 1 to 12 in `marks` and `click-tempt`, from 1 to 20 in `click-mid-1`, `click-mid-2` and `click-full`, and from 1 to 6 in `click-12` and `click-48`. A scripted run has the counts of the plan's section 6: two targets in each of those legs but `click-12` and `click-48`, which have one.

- `ring` is `heavy` in every `click-*` leg, and `none` in `marks`, where the target has no ring.
- `mark` is the mark drawn on a target of `marks` (`plate` or `ring`), and `none` in the other legs.
- `tempt` is the kind of a target of `click-tempt`, and `none` elsewhere, and on a target of `click-tempt` whose place found no tile of either kind (the plan's section 6).
- `from` is, for a `touching` target, the tile it was drawn beside: the tile the line stood on when the target was chosen, or, where the line stood on none, the tile left by the leg's last lift. It is `none` otherwise.
- `plate` is the plate's state: `filled` with a scale value, `guide` (met with no value), `unmet`, `inferred`, or `frontier`. Every target of `marks` is `filled`.
- `value` is the scale value, from 0 to 1, where the plate has one, and `none` otherwise.

A `target` line without these fields is read as `mark=none tempt=none from=none`.

`target n=4 leg=marks tile=w:3307 chars=2 w=3 h=2 mm_w=2.154 mm_h=1.437 shown_at=81233412.5 p=6.125 ring=none mark=plate tempt=none from=none plate=filled value=0.71`

**`select … by=<down, move, cancel, script or lift>`.** 5b's line, with one value more. `by=lift` is written where the take-back at a lift moves the line, directly after its `lift` line. Four more rules hold in round 5d's legs:

- At the start of every leg of 5d, in its first frame and before the leg takes any message of the pen, a `select … what=none tile=none by=script` line is written where the line stood on a tile, so that every leg begins with the line on nothing. The line is not cleared between targets.
- No `select` line has `by=move` with `what=none`, since paper keeps the line.
- A `select … what=none by=down` line is written where a touch begins on paper while the line stood on a tile.
- In `free`, as the page changes the sheet, a `select … what=none tile=none by=script` line is written where the line stood on a tile, as in 5c's `owner-taps`, and no `pass` line.

**`pass`, `tap` and `family`.** 5c's lines, written now in round 5d's legs as follows.

- A `pass` line is written for each passing in all eight legs, as it was in `owner-taps` and `named-taps`, with `form=3 slow_ms=100 gap_ms=60`. 5c's rule stands: each `select` line with `by=down` or `by=move` and `what=tile` is followed directly by its `pass` line, and no other `select` line is. So a `select` line with `by=lift`, `by=script` or `by=cancel`, or with `what=none`, is followed by none.
- Paper keeps the line in these legs, so 5c's sentence "a move back from paper onto a tile writes one" holds here only of a move onto a tile other than the line's. A move back from paper onto the line's own tile changes nothing, and writes neither a `select` line nor a `pass` line. A `pass` line's `from` is the line's tile before the change.
- Each `tap` line of round 5d's legs has `cause=tile`, and is written as 5c's form says, when the reply to a tap that a `pass` line asked for comes.
- `family` lines are written in `free` alone, with `by=touch`, as in 5c's `owner-taps`. The counted legs light no family.

**`choice … ring=<thin, heavy or none> taps=<0 to 3> click_n=<n or none> at_press=<node or none> back_differs=<0 or 1> mark=<plate, ring or none> tempt=<none, edge or touching> lift_left=<node or none> lift_acted=<0, 1 or none> lift_ms=<ms or none>`.** 5c's line, with these fields and these meanings in round 5d's counted legs:

- `how` is `click`.
- `selected` is the tile the click picked: the `picked` of the `click` line numbered `click_n`, or `none`.
- `right` is 1 where `selected` is the `target`, and 0 otherwise.
- `end_at` is that click's `down_at`, on the core's clock, and `time_ms` is `end_at − shown_at`.
- `first_at` is the `at` of the first pen message after `shown_at`, on the core's clock. It is `none` where the finger made none before the click, having rested still since before the showing.
- `first` is the line's tile after that message, or `none`.
- `slid` is 1 where the line's tile changed between `shown_at` and `end_at`.
- `off_units` and `off_mm` run from the finger's point at `first_at` (or, where `first_at` is `none`, at the showing) to the named tile, as in 5b.
- `taps` is 3.
- `at_press` repeats the click's `at_press`, the tile the line stood on at the press. `back_differs` is 1 where the click's `back300` is a tile other than its `at_press`, so that the take-back reckoned back from the press, a candidate and not in force, would have picked otherwise, and 0 otherwise. Neither says which rule picked: the reckoning reads that from the `rule` of the `click` line numbered `click_n`.
- `mark` and `tempt` repeat the target's.
- `lift_left` and `lift_acted` are those of the first `lift` line after the click and before this line is written, and `lift_ms` is that lift's `up_at` less the click's `down_at`. All three are `none` where the finger had not lifted by then. They are written for the reader of the log. The reckoning takes the lift after a choice from the `lift` line whose `after_click` is the choice's `click_n`, whenever it came.

The line is written as the next target is shown, 500 ms after the click, or at the leg's end after the last choice. A choice is the first click whose `down_at` is 300 ms or more after `shown_at`, and an earlier click is no choice. From a choice's click until the next target is shown, and after the last choice of a leg until the leg ends, no target is in hand: a click then picks as any click does, but is no choice, and its `early` is 0. A choice whose click picked nothing, whatever the click line's `why`, has `selected=none` and `right=0`. The reckoning reads that `why` from the `click` line numbered `click_n`.

`choice n=12 leg=click-mid-1 target=w:4411 selected=w:4411 right=1 how=click shown_at=81233412.5 first_at=81233880.1 end_at=81235501.0 time_ms=2088.5 slid=1 first=w:4532 off_units=18.0 off_mm=12.9 p=6.125 ring=heavy taps=3 click_n=57 at_press=w:4411 back_differs=1 mark=none tempt=none lift_left=w:4411 lift_acted=0 lift_ms=151.2`

**`show sheet=<mid or full> at=<ms> p=<p>`.** 5c's line, written now in `free` as it was in `owner-taps`: at its first frame (`sheet=mid at=0`), and as the page changes the sheet to `full` at 75 s, or at 10 s in a scripted run. Before the `show` line of `full`, the page's script clears the line and the pick, with their `select … by=script` and `pick … by=script` lines where there was something to clear, and writes no `pass` line. The page also forgets the down in hand and the last lift there, with no line (items 7 and 8 of the pick). Each sheet opens on its middle at 6.125 px to a unit, with its own camera, so `p` is 6.125 in both.

`show sheet=full at=75000.0 p=6.125`

**`answer name=<name> value=<number>`.** Only in a session by hand, as before, and still a number. The new names, each 1 for Y and 0 for N unless said otherwise:

- `mark_seen`: 1 for P (the blue plate) and 2 for R (the blue ring). Asked after `marks`, and only where it was not left out.
- `mark_kept`: 1 or 2, in the same way. Always asked, last.
- `line_jumped`: whether the blue line ever jumped at a lift or a click in a way that seemed wrong.
- `click_wrong`: whether a click ever picked a word not meant.
- `tap_late` and `tap_too_many`, as in 5c, asked now of 5d's taps.

The four Y/N answers are asked only where free use was sat. `trial_vanished` and `trial_back` are written again, from the trial of 5d's start.

`answer name=mark_kept value=2`

**`marker-check what=<what> tile=<node> got=<r,g,b> expect=<r,g,b> diff=<n>`.** 5b's line, in a scripted run alone, with fifteen more values of `what`: nine read in round 5d's `marks`, and six read before it. A session by hand writes none. In each, `got` is the colour of a pixel read back, `expect` the colour it is to be, and `diff` the greatest difference of a channel between the two. A **mix** of Azurite and Blank is `A + a × (B − A)` with one `a` from 0 to 1 for all three channels, A being Azurite `30,90,168` and B Blank `255,255,255`; the mix nearest a pixel is found with `a` in steps of 1/255, as the one whose greatest difference of a channel from the pixel is least.

**In `marks`**, each in the frame that first draws its case. The first target has P and the second R ("The two marks", under `mark`).

| `what` | Read on | At | `expect` | Right at |
|---|---|---|---|---|
| `pick-plate` | the first target, before any touch | the pixel at the plate's middle across, 0.15 units above its lower edge | `30,90,168` | `diff` 0 |
| `pick-plate-line` | the same target, once the line is on it | the same pixel | `30,90,168` | `diff` 0 |
| `pick-plate-char` | the first target, with `pick-plate` | the lightest pixel in the boxes of its characters (0.8 units square about each one's centre): the one whose least channel is greatest | `255,255,255` | `diff` of 124 or less |
| `pick-plate-rest` | the first target, with `pick-plate` | of all device pixels 1 px or more inside the plate's rounded edge, the one furthest from every mix of Azurite and Blank | the mix nearest to it | `diff` of 2 or less |
| `pick-ring` | the second target, before the touch that finds it | the pixel at the plate's middle across, half the ring's width below its upper edge | `30,90,168` | `diff` 0 |
| `pick-ring-width` | the second target, with `pick-ring`, before the touch; its line is the one with `past` (below) | `got`: the plate's middle across, the ring's width less 0.5 px below its upper edge; `past`: the same column, the width plus 0.5 px below that edge | `30,90,168` | `diff` 0, and `past_diff` of 40 or more |
| `pick-ring-line` | the same target, once the line is on it | the same pixel | `30,90,168` | `diff` 0 |
| `pick-ring-inside` | the second target, with `pick-ring` | of all device pixels 0.5 px or more inside the ring's inner edge, the one nearest to the plate's own colour | the plate's own colour | `diff` of 2 or less |
| `pick-line-outer` | the second target, with `pick-ring-line` | the plate's middle across, 0.07 p + 1.5 px above its upper edge, inside the line | `30,90,168` | `diff` 0 |

Both marks lie wholly inside the plate, so at `pick-line-outer` only the line under the finger can be blue.

`pick-ring-width` holds the blue ring's width, which the other readings of the ring leave open, a ring wider than it is to be passing them. Its line carries two pixels of one frame, and its shape is `marker-check what=pick-ring-width tile=<node> got=<r,g,b> expect=30,90,168 diff=<n> past=<r,g,b> past_diff=<n>`: `got` lies just inside the ring's inner edge and is to read Azurite; `past` lies just beyond it, on the plate, and `past_diff`, its greatest difference of a channel from Azurite, is 40 or more. At 6.125 px to a unit the ring is 2 px wide, so the two lie 1.5 px and 2.5 px below the plate's upper edge. A character's ink over the past point would read as not Azurite too, so the reading holds a wide ring on the tile's ground and not under ink.

**Before `marks`**, in the start of round 5d and before the `leg` line of `marks`: six still frames of the sheet `mid` at 48 px to a unit, outside every leg, each centred on its tile with P on it, and read twice from its one frame: as `pick-plate-rest` is read, into `got`, `expect` and `diff`, and at the pixel that `pick-plate` reads (the plate's middle across, 0.15 units above its lower edge), into `low`, `low_expect` and `low_diff`. The line is `marker-check what=pick-state-<s> tile=<node> got=<r,g,b> expect=<r,g,b> diff=<n> low=<r,g,b or none> low_expect=<30,90,168 or none> low_diff=<n or none>`. It is right only where `diff` is 2 or less and `low_diff` is 0: the first reading alone would pass a Blank plate with Blank characters. No `leg`, `frame`, `mark` or `pick` line goes with them. The tile of each is the one of `mid` nearest the sheet's middle that is as this table says:

| `what` | The tile |
|---|---|
| `pick-state-filled`, `pick-state-guide`, `pick-state-unmet`, `pick-state-frontier`, `pick-state-inferred` | a word of two characters or more, with at least one square behind a character of its own, whose plate is in the state the name ends in, as `plate=` of a `target` line words it |
| `pick-state-pattern` | a pattern, whatever its state |

Where the page finds no such tile, it writes the line with `tile=none got=none expect=none diff=none low=none low_expect=none low_diff=none`, which is not right.

So a scripted run writes nine in `marks` and six before it.

`marker-check what=pick-ring-line tile=w:2207 got=30,90,168 expect=30,90,168 diff=0`

**`played what=clicks leg=<name> n=<n>`.** The `played` line of 5b, with one value more for `what`: a batch of played clicks, written as the page asks `play_clicks`. A played click down that has its pressure is played with it (the plan's section 3).

### The new lines, in the order they first appear

**The two marks.** A picked tile is marked in one of two ways, which `which=` of a `mark` line, `mark=` of a `target` line and `drawn=` of a `pick` line name `plate` and `ring`. Azurite is `#1E5AA8` and Blank `#FFFFFF`.

- `plate` is P, **the blue plate**. The tile's plate is filled with Azurite over its whole area, whatever the tile's state: a plate with a scale value, a met tile with no value, an unmet tile, a tile on the frontier, an inferred tile, and a pattern's tile. Nothing in a colour of the scale shows on it, and no edge, band or square behind a character. Its characters, and a pattern's corner marks and dots, are drawn in Blank at full strength from 6.125 px to a unit up, the smallest size of round 5d's legs, `unmet_ink` not applied.
- `ring` is R, **the blue ring**: a ring just inside the plate's edge, flush with it on every tile, in Azurite at full strength, `clamp(0.3 p, 2, 3)` px wide at `p` px to a unit, which is 2 px at 6.125 and 3 px from 10 up.

**`mark which=<plate or ring> by=<start, answer or key> at=<ms or none> leg=<name or none>`.** The mark of the pick in force. It is written:

- at the start of each leg of 5d but `marks` (`by=start`, `at=0`);
- after the answer `mark_seen` (`by=answer`, `at=none`, `leg=none`);
- at each M in `free` (`by=key`).

In `marks` each target carries its own mark on its `target` line, the pick is not drawn, and no `mark` line is written. Until `mark_seen` is answered, and in a scripted run until its key, the mark is `ring`. After an M the pick in hand is drawn with the new mark, by the rule of `drawn` below, and no `pick` line is written for it.

`mark which=plate by=key at=41022.4 leg=free`

**`click n=<n> leg=<name or none> edge=down at=<ms or none> down_at=<core ms> how=<press, tap or unknown> fingers=<n> pressure_ms=<ms or none> early=<0 or 1> before=<node or none> at_press=<node or none> raw=<node or none> earlier=<node or none> young=<0, 1 or none> path_mm=<mm or none> depth_mm=<mm or none> since_ms=<ms or none> cam=<0, 1 or none> rule=<at_press or back300> back300=<node or none> back150=<node or none> back100=<node or none> longest=<node or none> lift_n=<n or none> picked=<node or none> effect=<select, move, keep, clear or none> why=<none, fingers, no_record, no_touch or leg> p=<p or none>`.** One for each click down that reaches the page, written as the page takes the channel's `click` message. A click while no leg of 5d runs writes `leg=none` and `why=leg`, and changes nothing. A down with no leg running of any round writes `at=none` and `p=none`, since no leg's clock and no leg's size is in hand to give them; where a leg of 5d runs, `at` and `p` are numbers. Nothing is reckoned for it: every field from `at_press` to `longest` is `none` but `rule`, and `lift_n` is `none`. The fields:

- `at` is the leg's time, and `down_at` the message's `at`, called T below.
- `how`, `fingers` and `pressure_ms` are the message's (the plan's section 3): `fingers` counts the touches down that do not rest, and `pressure_ms` is the down's time less that of the last `pressure` line before it. `how` is `press` where a `pressure` line of `pad.jsonl` stands at or before the down and no more than 50 ms before it; `tap` where none does and no touch that does not rest is live; and `unknown` otherwise. `pressure_ms` is `none` where no pressure line has come in the session. In the last sitting, round 5d's, every one of the 52 downs with `how=unknown` was a press whose pressure line was received after its click, though stamped before it. The harness's own naming is left as it is, since no sitting follows.
- `early` is 1 where `down_at` is less than `early_touch_ms` after the `shown_at` of the target in hand. `early_touch_ms` is 300 ms, the durations table's (`src/pad/durations.rs`), which the page has from `pad_hello`. It is 0 in `free`, where `leg=none`, and where no target is in hand, which is from a choice's click until the next target is shown and after a leg's last choice (the `choice` line, below). No `early-touch` line is written in round 5d's legs.
- `before` is the tile picked before the click.
- **For a press** (`how=press` or `unknown`) while the page holds a touch in hand whose record holds a sample, the fields are of that touch, reckoned at T as the plan's section 2 gives them:
  - `at_press` is the take-back's `shown`: the line's tile after the last sample at or before T, or after the first sample where T comes before it;
  - `raw` is the tile under that sample's point, with paper not kept, so `none` over paper;
  - `earlier`, `young`, `path_mm`, `depth_mm` and `cam` are the take-back's measures, with W of 300 ms. `depth_mm` is `none` where `earlier` is `none`. `cam` is 1 where the camera of the frame on the stage at T is not that of the window's first sample;
  - `since_ms` is T less the `at` of the sample at which the line last changed within the touch, or `none` where it has not changed within it;
  - `back300`, `back150` and `back100` are what the take-back gives with W of 300, 150 and 100 ms (X 1.5 mm and E 0.2 mm in each). They are candidates, as "The candidates" below says: none picks unless `rule` names it, and only `back300` can be named;
  - `longest` is the tile the line stood on longest in the 600 ms before T;
  - `lift_n` is `none`.
- **For a press with nothing to reckon from**, while the page holds no touch in hand or the touch in hand has an empty record, `why` is `no_record`, or `fingers` where two fingers were down, since the second finger's cancel ends the touch in hand. `at_press` is the line's tile at T, which may be left from before. Where the touch in hand has an empty record, as in `free` after the change of sheet before the finger has moved, the take-back's first step gives `young=1 path_mm=0 cam=0`, the candidates as below, and `none` for `raw`, `earlier`, `depth_mm`, `since_ms` and `longest`. Where the page holds no touch in hand, every field from `raw` to `longest` is `none` but `rule`. `lift_n` is `none`.
- **For a tap-to-click** (`how=tap`), every field from `at_press` to `longest` is `none` but `rule`. `lift_n` names the last `lift` line, where its `up_at` is no more than 300 ms before `down_at`, and is `none` otherwise, and so where the page changed the sheet after that lift (the lift is forgotten there, item 7 of the pick).
- **The candidates** `back300`, `back150` and `back100`, in one place. They are reckoned for a press in a leg of 5d while the page holds a touch in hand, whether its record holds samples or is empty, and whatever the line's `why`; `path_mm` is then a number. On every other down line they are `none`, and so is `path_mm`: with no touch in hand, for a tap-to-click, and where `why=leg`. Where they are reckoned, `back300` can be worked out again from the line's own fields: it is `earlier` where `earlier` is a tile other than `at_press`, `path_mm` is under 1.5 and `depth_mm` under 0.2, and `at_press` otherwise. So with an empty record, where `earlier` is `none`, all three are `at_press`.
- **The rule in force.** `rule` is the value of `CLICK_RULE` (the plan's section 1) under which the click was taken, written on every down whatever its `how` and its `why`: `at_press`, the tile the line stands on at the press, or `back300`, the take-back reckoned back from the press. In the owner's sitting every down of 5d's legs says `CLICK_RULE`'s value, which is `at_press`. A scripted run's `click-tempt` says the other value, and every other down of its 5d legs `CLICK_RULE`'s. A down with `leg=none` says `CLICK_RULE`'s value.
- **The pick.** `picked` is what the click picks:
  - for a press, the tile its `rule` names: its `at_press` where `rule=at_press`, and its `back300` where `rule=back300`;
  - for a tap-to-click, the `left` of the lift `lift_n`;
  - `none` where `why` is not `none`, or where these give `none`.
- **The effect.** `effect` is `none` wherever `why` is not `none`. Otherwise it follows from `before` and `picked`: `select` where `before` is `none` and `picked` a tile; `move` where `picked` is another tile; `keep` where it is `before`; `clear` where `picked` is `none` and `before` a tile; and `none` otherwise.
- **The reason.** `why` is the first of these that holds:
  - `leg` where no leg of 5d runs;
  - `fingers` where `fingers` is 2 or more;
  - `no_record` for a press while the page holds no touch in hand, or while the touch in hand has an empty record;
  - `no_touch` for a tap-to-click whose `lift_n` is `none`;
  - `none` otherwise.

The page keeps the down in hand until its up, and forgets it where item 8 of the pick (the plan's section 2, in "Round 5d's rules") says. A down is written in the same way whatever was in hand.

`click n=57 leg=click-mid-1 edge=down at=33120.6 down_at=81235501.0 how=press fingers=1 pressure_ms=15.5 early=0 before=w:3307 at_press=w:4411 raw=w:4411 earlier=w:4410 young=0 path_mm=0.68 depth_mm=0.058 since_ms=179.0 cam=0 rule=at_press back300=w:4410 back150=w:4411 back100=w:4411 longest=w:4410 lift_n=none picked=w:4411 effect=move why=none p=6.125`

In this example the finger crossed `w:4410`, stopped 0.058 mm into the block of the named `w:4411`, and pressed 179 ms later. The rule in force picks `w:4411`, which the line was on; the take-back from the press would have picked `w:4410`.

**`click n=<n> leg=<name or none> edge=up at=<ms or none> up_at=<core ms> at_release=<node or none> slid_mm=<mm or none> stage_max=<n> late=<n>`.** One for each click up whose down is in hand, numbered as that down. An up with no down in hand writes no line here; `pad.jsonl` keeps its line. An up that comes after a leg's last frame, with no leg running, writes `at=none`: the leg's clock has ended, and the `at` of an up is a number only while a leg runs.

- `at_release` is the line's tile after the last sample at or before `up_at`, in the record of the touch that was in hand at the down, which the page keeps for 300 ms after that touch ends; it is `none` where no touch was in hand at the down, as for a tap-to-click.
- `slid_mm` is the path of the touch that was in hand at the down, over its samples from `down_at` to `up_at`, or `none` where no touch was in hand at the down.
- `stage_max` is the message's.
- `late` is the count of pen messages that came after the down's message with an `at` at or before `down_at`, and so missed its reckoning.

An up never picks.

`click n=57 leg=click-mid-1 edge=up at=33231.0 up_at=81235611.4 at_release=w:4411 slid_mm=0 stage_max=1 late=0`

**`pick at=<ms> leg=<name> what=<tile or none> tile=<node or none> by=<click or script> click_n=<n or none> drawn=<plate, ring or none> plate=<filled, guide, unmet, inferred, frontier or none> p=<p>`.** Each change of the pick. `what` is the word `tile` or `none`, as on a `select` line, and `tile` names the tile picked, or `none`.

- It is written directly after the `click` line whose effect is `select`, `move` or `clear` (`by=click`), with `tile` that click's `picked` (`none` for `clear`) and `click_n` its `n`, and after no other `click` line.
- It is also written where the page's script clears the pick: at the start of every leg of 5d, in its first frame and before the leg takes any message of the pen, before each target of `marks` and of the `click-*` legs, and as `free` changes the sheet (`by=script`, `click_n=none`). Nothing is written where there was nothing to clear.
- `plate` is the state of the picked tile's plate, as on a `target` line, and `none` where `what=none`.
- `drawn` is the mark drawn on the picked tile as the line is written. It is `none` where `what=none` and in `marks`, where the pick is not drawn. Elsewhere it is the mark in force, the `which` of the last `mark` line before it, whatever `plate` says.

`pick at=33120.6 leg=click-mid-1 what=tile tile=w:4411 by=click click_n=57 drawn=plate plate=filled p=6.125`

**`lift n=<n> leg=<name> at=<ms> up_at=<core ms> under=<node or none> earlier=<node or none> young=<0 or 1> path_mm=<mm> depth_mm=<mm or none> since_ms=<ms or none> cam=<0 or 1> acted=<0 or 1> left=<node or none> after_click=<n or none> p=<p>`.** One for each `up` of the touch in hand in a leg of 5d. A `cancel` writes none, and so does an `up` while the page holds no touch in hand.

- `under` is the take-back's `shown` at `up_at`: the line's tile after the last sample at or before it. The `up`'s own point is not read.
- `earlier`, `young`, `path_mm`, `depth_mm`, `since_ms` and `cam` are the take-back's, reckoned at `up_at`, as on the `click` line. Where the record is empty, as in `free` after the change of sheet before the finger has moved, they are `young=1 path_mm=0 cam=0` and `none` for `earlier`, `depth_mm` and `since_ms`.
- `acted` is 1 where it acts: `earlier` is a tile other than `under`, `path_mm` is under 1.5, and `depth_mm` is under 0.2.
- `left` is `earlier` where it acted, and `under` otherwise.
- `after_click` is the number of the last click whose down came within this touch, or `none`.

Where `acted` is 1, a `select … by=lift` line naming `left` follows directly.

`lift n=31 leg=free at=50210.3 up_at=81302290.7 under=w:51022 earlier=w:51021 young=0 path_mm=0.41 depth_mm=0.12 since_ms=96.4 cam=0 acted=1 left=w:51021 after_click=none p=6.125`

**`wrong at=<ms> leg=<name> after=<click, lift or none> n=<n or none> ago_ms=<ms or none>`.** One for each W in `free`, repeats left out.

- `after` names whichever came last before the key: the last click down or the last lift of the leg.
- `n` is that click's or lift's number.
- `ago_ms` is the key's `at` less that line's `at`.

W elsewhere writes nothing.

`wrong at=101200.0 leg=free after=lift n=48 ago_ms=820.5`

### `pad.jsonl`, and the channel (round 5d)

**The `click` line** of 5b gains fields, as the channel's message has them. A down carries `how`, `fingers` and `pressure_ms` (`null` where no pressure line has come in the session), and an up carries `stage_max`:

`{"kind": "click", "t": <core ms>, "rx": <core ms>, "part": <n>, "tag": "<leg>", "edge": "down", "stroke": <n or -1>, "stage": 1, "how": "press", "fingers": 1, "pressure_ms": 15.5}`

Every click of the pad's view writes one, whether or not its down is in hand in the page.

**In a scripted run**, a played click down that has its pressure writes a `pressure` line, with `value` 0 and `stage` 1, at the same `t` as its `click` line and just before it. So its `pressure_ms` is 0, and its `how` is `press`. A played down without pressure is `unknown` while a played touch is live, and `tap` otherwise.

**One new line**, written by `view.rs` through `capture.rs` where the system sends the pad's view `quickLookWithEvent:`. The view passes nothing on. No rule reads the line, and the lead reads it by hand.

`{"kind": "quicklook", "t": <core ms>, "rx": <core ms>, "part": <n>, "tag": "<leg>", "stroke": <n or -1>}`

`part` is now the number of round 5d's part where 5d is in hand: 0 for the start and its trial, 1 to 4 for the parts, and 5 for the end. So `marks` has 1, the six `click-*` legs 2, and `free` 3.

**The channel** gains one message, sent by `capture::take_click` for every click, real or played:

- `{"kind": "click", "edge": "down", "at": <core ms>, "rx": <core ms>, "how": "press" | "tap" | "unknown", "fingers": <n>, "pressure_ms": <ms or null>}`
- `{"kind": "click", "edge": "up", "at": <core ms>, "rx": <core ms>, "stage_max": <n>}`

`at` is `event.timestamp() × 1000` for a real click, and the application's clock read as it is played for a played one. These are the clocks of the pen's messages in each case. The message carries nothing of the pen's rule (the plan's L18).

## Round 5d's rules: the line, the take-back and the pick

In this section, "section N", "L..", "O..", "D.." and "risk N" name sections, choices, decisions and risks of the plan `round-five-d-plan.md`.

Both states are reckoned in the page, from the pen's messages and from the new `click` message (section 3). They apply in 5d's legs alone: `marks`, the six `click-*` legs and `free`.

**The touch's record.** For the touch in hand, `Finger` keeps every `down` and `move` it takes, from the touch's `down` to its `up` or `cancel`. Nothing of the touch is dropped while it is down, however long it rests. The take-back must find the sample at or before T − 300 ms even after a rest of many seconds, since a finger that rests sends no sample, and a touch of a minute at 120 samples a second is under 10,000 samples. For each sample `Finger` keeps five things:

- its `at`, on the application's clock;
- its point on the trackpad, as `x` and `y` from 0 to 1;
- the camera of the frame on the stage when it was taken (`cx`, `cy` and `p`, as `onPen` reads `running.camera`);
- the tile under its point at that camera, or paper (`raw`);
- the line's tile after it.

After the touch's `up` or `cancel`, `Finger` keeps the touch's record for a further 300 ms, so that a click's up that comes after its touch has lifted still finds there its `at_release` and `slid_mm` (item 3 of the pick, below). A tap-to-click reads no record: it takes the `left` of the last `lift` line (item 7). The record is emptied when a new touch begins and at the start of every leg (`finger.reset()`, as now). In `free`, as the page changes the sheet, `Finger.restart()` empties the record but keeps the touch in hand. The script has just cleared the line, and the touch's next `move` puts the line on the tile of the new sheet under it, or leaves it on nothing over paper (section 5, part 3).

Every distance is in millimetres of the trackpad. Across, a fraction is multiplied by `plan.pad_width_mm`, and down by `plan.pad_height_mm`. This is how `off_mm` is reckoned today, since the pad maps onto the stage along each axis on its own (`padToSheet`). The take-back's `path_mm` and `depth_mm`, and a click's `slid_mm`, are cut to three decimals before they are compared or written, by the cut that the form's "Distances" bullet defines (it also gives what is added to a measure before the cut, and where a measure is under a bound).

**The line, under the finger.**

1. **A `down`.** A `down` over a tile puts the line on that tile. A `down` over paper puts the line on nothing: a touch that begins on paper has no tile until it reaches one. It writes `select … what=none by=down` where a tile was under the line before.
2. **A `move`.** A `move` over a tile other than the line's puts the line on that tile. A `move` over the line's own tile, or over paper, leaves the line where it is: within a touch, paper keeps the last tile, at any distance. So a move onto paper writes no `select` line, and a move back onto the tile left writes none either.
3. **Taps.** A tap is asked for where the line changes to a tile by a `down` or a `move`, through 5c's `passing`, in form 3 at 60 ms. A tap is never asked for:
   - for a move over paper;
   - on coming back to the tile left;
   - at the lift's take-back;
   - at a click.
4. **Families.** The rest clock starts again at each change of the line and at each `move` sample whose point lies over paper (the lead's D13), so a finger crossing paper lights nothing, as in 5b and 5c, and a finger that rests, on a tile or on paper beside it, lights the line's families after `family_rest_ms`. In free use, families light after `family_rest_ms`, as in 5c's `owner-taps`. In `marks` and the `click-*` legs, families do not light, as in 5c's named legs.
5. **A `cancel`.** A second finger cancels the touch, by the pen's rule. The `cancel` puts the line back where it stood before the touch, as now (`began`).
6. **The `up`.** At the `up`, at time U, the take-back is reckoned at U from the touch's record. The `up`'s own point is not read. File 07 section 4.3 says the lift's position is not read, and the readers found that point 0.18 mm from the last sample at the median, which is enough to turn one of 5c's touches wrong. Where the take-back acts, the line goes to the tile it gives and writes a `select … by=lift` line. The line rests there, and in free use its families light `family_rest_ms` after the lift. Every `up` of the touch in hand in 5d's legs writes a `lift` line, whether the take-back acts or not. An `up` that comes while the page holds no touch in hand, as when a leg began with the finger already down, writes none, as `Finger.take` already ignores it.

**The take-back, exactly.** It is given the touch's record and a moment T, and works in five steps. It is reckoned at every lift, where it is in force, and at every press made while the page holds a touch in hand, where it gives the candidates `back300`, `back150` and `back100` and decides nothing unless the rule in force names it (below). On every other down line the candidates are `none` (the form, "The candidates").

1. Where the record holds no sample, which happens only after a restart and before the finger has moved, the take-back gives the line's tile and does not act. Its line says `young=1`, `path_mm` 0, `cam=0` and `none` for `earlier`, `depth_mm` and `since_ms`.
2. `shown` is the line's tile after the last sample at or before T. Where T comes before the record's first sample, as a click's time may lead its touch's own by a few ms, the first sample stands for T. `shown` is `none` where the line stood on nothing.
3. The window begins at the last sample at or before T − 300 ms. Where the touch has no sample so early (it began less than 300 ms before T), the window begins at the touch's first sample, and the line written says `young=1`. `earlier` is the line's tile after the window's first sample.
4. Two measures are taken over the window:
   - `path_mm` is the sum of the straight distances between successive samples, from the window's first sample to the last at or before T.
   - `depth_mm` is the greatest distance, over the same samples, from a sample's point to the nearest point of `earlier`'s block. The block runs from i to i + w across and from 2j to 2j + 2 down, in units. For each sample it is taken onto the trackpad as `sheetToPad` takes it, with that sample's own camera. A point inside the block has a distance of 0.

   Measured so, a change of camera within the window is not taken for a movement of the finger. In `free` the camera can change while a finger is down, by the keys `=` and `-` and by a slide's momentum. The line written says `cam=1` where the camera of the frame on the stage at T is not that of the window's first sample, and `cam=0` otherwise.
5. The take-back acts where all four of these hold: `earlier` is a tile; `earlier` differs from `shown`; `path_mm` is under 1.5; and `depth_mm` is under 0.2. Where it acts it gives `earlier`, and otherwise it gives `shown`.

   A touch younger than the window is held to the same rule. Its window is cut to the touch's first sample (step 3), so `earlier` is the tile the line stood on after that sample, and where the finger has crept onto a neighbour within the touch, by a path under 1.5 mm and a depth under 0.2 mm, the take-back acts and gives the tile the touch began on, with `young=1` on its line. Only an empty record (step 1) does not act.

This is the readers' replay exactly: `window` and `out_mm` in `sitting-5c-rule-scripts/rules.py`, which keep the whole touch and clamp a young touch to its first sample, and `final_checks.py`, whose test is `depth < E and path < X`. The replay took one camera for each touch. Where the camera stood still within the window, as it did in every named leg, the per-sample camera gives the same figures. So the figures of 5c are figures of this rule: 99 right of 100, and 3 acts in 148 lifts. W, X and E stand in `page/kept.js` as `TAKE_BACK` and are starting values (Q125).

What E means on the sheet, at each size:

| Size | A unit across, on the trackpad | E in units | What that is |
|---|---|---|---|
| 6.125 px to a unit | about 0.72 mm (5c's `off_mm` over `off_units`) | 0.28 units | just under the 0.3 units of gutter that a block holds outside its plate, so the take-back acts only where the finger never reached the next tile's plate |
| 12 px | about 1.41 mm | 0.14 units | a thinner slice of the gutter |
| 48 px | about 5.6 mm | 0.04 units | a thinner slice still |

**The pick, made by a click.**

1. **When.** A press picks at its down, at time T, which is the `click` message's `at`. It never picks at its up. It picks the tile that the rule in force gives at T, which in 5d is the tile the line stands on at T (below, "The rule in force for a click, and why").
2. **Effects.** These follow from the tile the rule gives (`picked`) and the tile picked before (`before`):
   - `select`: the rule gives a tile, and nothing was picked;
   - `move`: the rule gives a tile other than the one picked;
   - `keep`: the rule gives the tile already picked, and nothing changes, so a click does not toggle;
   - `clear`: the rule gives nothing, because the touch in hand has reached no tile, and a tile was picked. The touch began on paper and has crossed only paper since, or in `free` the sheet changed under it and it has moved only over paper since. The owner then sees no line, and the click clears the pick;
   - `none`: the rule gives nothing and nothing was picked, or the click picks nothing for the reason in its `why`.

   The owner agreed to these effects as they stand (Q134).
3. **A press held along a slide** picks once, at its down. Its up picks nothing. The `click … edge=up` line says where the line stood at the release (`at_release`) and how far the finger slid (`slid_mm`). Risk 14 says why this may matter.
4. **Two fingers.** A click with two or more fingers down that do not rest picks nothing (`why=fingers`), whatever the page holds. The message's `fingers` counts them (section 3).
5. **No touch in hand.** A press while the page holds no touch in hand, or while the touch in hand has an empty record, picks nothing and clears nothing (`why=no_record`). The page then has nothing to reckon from, and any line the owner sees is left from before and does not follow this finger. Four cases lead there:
   - a finger put down before the hold, since every entry into a hold forgets the touches down (`mode.rs`, `forget_touches`), and such a finger is not the pen until it lifts;
   - a finger put down before the leg began, since the leg's start forgets the touch in hand (`finger.reset()`), and the page drops the pen's messages between legs;
   - a touch cancelled by a second finger, since the pen's rule then holds every touch off until all have lifted, so that a click after the second finger has lifted again comes here and not under item 4;
   - in `free`, a finger that stayed down as the sheet changed and has not moved since.

   So the panels' "Your finger may stay on the trackpad between words" holds within a leg. Across a hold or a leg, the finger must lift once.
6. **The second stage of a press** makes no `click` message. The application sees only pressure lines then, and keeps them in `pad.jsonl`. So the second stage picks nothing, and the up's `stage_max` says that it came.
7. **A tap-to-click** is a click with `how=tap`: no pressure line in the 50 ms before its down, and no touch down that does not rest (section 3). It picks the tile that the last touch left, after that touch's lift and its take-back, where that touch lifted no more than 300 ms before, whatever the rule in force (Q135). Where no touch lifted so lately, it picks nothing (`why=no_touch`) and clears nothing (L6). The page forgets the last lift at `free`'s change of sheet, as it forgets the down in hand (item 8), so a tap-to-click whose touch lifted before the change, even less than 300 ms before it, has `lift_n=none` and `why=no_touch`. A click whose kind cannot be told (`how=unknown`: no pressure line, but a touch down) is taken as a press. A tap-to-click whose down came before its touch's end would be such a click. It then picks the tile the line stands on at its down, which differs from what the lift leaves only where the lift's take-back acts (3 lifts in 148 in 5c).
8. **The down in hand.** The page keeps the click down in hand from its down until its up. It forgets it at every `mode` message with `on=0`, at the start of every leg of 5d, at `free`'s change of sheet (where the page's script clears the line and the pick), and when another down comes, since an up was then lost. At the change of sheet the sheet that the press was made on is gone, so an up that comes after the change writes no line, as an up with no down in hand does, and `pad.jsonl` keeps its line. The played path holds one press across the change (step 15 of `free`), so that this is tried. While the pad is held the system sends the up to the view that took the down, but a let-go between the two, by Command-Tab for one, may send the up elsewhere, and a down that stayed in hand for ever would spoil every later click. A down is reckoned as any down, whatever was in hand. An up with no down in hand writes no line in the session's log; `pad.jsonl` keeps its line.
9. **A click outside a leg.** In the way out's trial no leg runs, and a click writes its `click` line with `why=leg` and changes nothing.
   - With the pad free, the pad's view is not hit (`view.rs`, `hit_test`), and the web view has no mouse listener. A click then does nothing anywhere in the harness.
   - The click that takes the pad again, in file 08 section 4.8, is not built (U17).
10. **What the pick lights.** The pick is drawn with its mark (section 4). It lights no family. The line, its families and the taps go on following the finger as before.
11. **How long a pick and the line stay.** Each leg of 5d begins with the line and the pick on nothing. In the leg's first frame, before the leg takes any message of the pen, the page's script clears each that stands on a tile, with its `select … what=none tile=none by=script` line or its `pick … what=none by=script` line. So nothing is left from the leg before: legs that share a sheet, as `click-mid-1` and `click-mid-2` share `mid`, begin alike, and a cancel of a leg's first touch puts the line back on nothing. `free` opens on `mid`, but `full` is a scene of its own, and `click-full` has left a line and a pick on it. As `free` begins, the line and the pick of `full` are put on nothing too, with no line written, since `full` is not on the stage and the owner sees nothing of it change; so the change of sheet finds `full` clear. A pick then stays until a click moves or clears it, or until the page's script clears it again: before each new target of `marks` and of the `click-*` legs, and as `free` changes the sheet, each time with its `pick … what=none by=script` line where there was a pick to clear. The line is not cleared between targets: it follows the finger (L16).

**The rule in force for a click, and why.** A press picks the tile the line stands on at T. That is the candidate `at_press`, which is the take-back's `shown` at T (step 2 of "The take-back, exactly", above). It is the lead's decision D1. The take-back reckoned back from the press is not in force. It is reckoned on every press that has a touch in hand to reckon from, and written on the click's line as the candidate `back300`, beside every other candidate below, and the reckoning counts each candidate on the same choices.

There are three reasons, from the readers' figures and from the text.

1. **A press by a resting finger does not move the reported point.** All 14 named presses of 5c came after a pause, and no pen sample came between 100 ms before the press and its release. The last sample came 126 to 711 ms before the press, with a median of 299 ms. So at a press the line was standing still, and the reason for a take-back at the press, a point moved by the press itself, is gone.
2. **The one touch that favours the take-back is one in fourteen, and probably the touch its values were fitted on.** On the 14 presses the tile at the press got 13 right, and so did the tile at the release, the take-back of 150 or of 100 ms, the tile that stood longest in the 300 ms before the press, and the lift alone. The take-back of 300 ms got 14, and so did the tile that stood longest in the 450 or the 600 ms before the press. The cross-check replayed the last on the readers' own code, and this plan's author ran that replay again: 13, 14 and 14 for 300, 450 and 600 ms. One touch alone separates them, closed touch 13. The finger entered the 1.44 mm tile 475 ms before the press, crossed it at about 4.9 mm/s, and left it 179 ms before the press. It stopped 0.058 mm past the tile's edge, with a path of 0.68 mm and a depth of 0.058 mm in the 300 ms. So on this touch any W from about 180 to 475 ms rescues the press, and the 300 ms of Q125 was probably tuned on it.
3. **With the take-back in force, the mark could stand on one word and the line on another at the moment of the press.** File 07 section 4.3 has it that "what is chosen is the place that was lit when the finger lifted", and that "nothing is chosen without being seen first". Under `at_press` the mark goes to the word the line is on as the press is felt.

These are 14 presses in 13 touches, by one person, in one sitting, so they settle nothing for good. The take-back stays on every click's line because the sitting may hold presses that it would have put right, as it would have put right closed touch 13. Its known danger runs the other way. Where a press comes within 300 ms of a shallow entry into a neighbour's block, with the finger still in the gutter, it would pick the tile before while the line already shows the neighbour. The leg `click-tempt` puts that case to it, through its `touching` targets (section 6).

**One kept value names the rule.** The rule in force is `CLICK_RULE` in `page/kept.js` (section 1), whose two values are `at_press` and `back300`. Every `click … edge=down` line names the rule it was picked by, as `rule`. The picker takes the rule of each press from one function, `ruleOf(leg)`. It gives the other value of `CLICK_RULE` only where `plan.scripted` is true and the leg's entry in `ROUND_D_PARTS` carries `scriptedRule: "other"`, which `click-tempt`'s entry alone does. In every other case it gives `CLICK_RULE`. Nothing else reads `scriptedRule`, and no key, panel or leg changes the rule, so in the owner's sitting every leg runs on `CLICK_RULE`. A scripted run plays `click-tempt` under the other value, `back300` while `CLICK_RULE` is `at_press`, so that clicks are played under each value and neither is code that never ran (section 9, and statement 22). That the sitting never takes the other value is shown three ways: step 3's script tries `ruleOf` with `plan.scripted` false and true (section 9), the reviewer of step 3 reads that `scriptedRule` is read in `ruleOf` alone, and the reckoning of the sitting prints `read click_rule_back300 0` (section 8).

**What the owner is told.** The lead tells the owner of this decision before the sitting (O2), and the owner may reverse it then. A reversal sets `CLICK_RULE` to `back300`, and changes statement 21's sentence on what a click picks to the take-back from the press and the value its condition on `rule` names to `back300`. Nothing else changes: every candidate is logged as before, and the scripted run then plays `click-tempt` under `at_press`.

Every click's line carries what each candidate would give, where it has something to reckon from (a candidate is otherwise `none`, the form's "The candidates"), so that the reckoning can print how many of the same choices each would have got right:

| Candidate | What it picks |
|---|---|
| `at_press` | the tile the line stands on at the press: the rule in force |
| `at_release` | the tile at the release |
| `back300` | the take-back at 300 ms, reckoned back from the press: a candidate, in force only in a scripted run's `click-tempt` |
| `back150`, `back100` | the take-back at 150 and at 100 ms, reckoned back from the press |
| `longest` | the tile the line stood on longest in the 600 ms before the press, as in 5c's replay of the lifts (`sitting-5c-rule-scripts/rules.py`, which looked over 2W); the readers of the presses looked over 300 ms |
| `raw` | the tile under the last sample, with paper not kept |
| `lift_left` | the tile left by the first lift after the click, where the finger lifted before it clicked again: the `left` of the `lift` line whose `after_click` names the click, whenever it came |
| `slip` | the rule the owner adopted after the sitting, reckoned by the reckoning from the `click` and `pass` lines and written on no line: see "Statement 21" |

A click on a moving finger is untested, since no press of 5c came without a pause before it. Each click line's `path_mm` and `since_ms` show whether 5d's presses did. Under the rule in force the mark goes where the line stands at the press, so at a press the two never part. They part afterwards only as the finger moves on, or where the lift's take-back moves the line back. The reckoning counts the lifts after which they parted so (`read lift_parts_pick`, section 8). The questions `line_jumped` and `click_wrong`, and the key W, say whether either was felt as wrong.

## The legs of round 5d, their targets and their lines

In this section too, "section N", "L..", "O..", "D.." and "risk N" name sections and choices of the plan `round-five-d-plan.md`.

The log's form of 5d is `round-five-d-log-form.md`, and the rules of the 5c plan's section 3 stand: a leg is written as in 5a and 5b (its `leg` line, a `frame` line for each frame after the first, a `cover` line for every thirtieth frame, and the lines it occasions, up to the next `leg` line or `done`); in a leg where the sheet stands still the page applies no `scroll`, `magnify`, `=` or `-`; where it moves, in `free` as in 5c's `owner-taps`, the stage's centre is held on the disc of the sheet's reach; and a second finger only cancels the touch in hand, by the pen's rule. Every leg of 5d runs on `KEPT`, with the taps of `TAPS_D`. Each `leg` line of 5d carries `form=3 slow_ms=100 gap_ms=60 stops=0`, and each leg begins with a `taps … by=start` line. The sheet stands still in every leg but `free`, so those legs' frames count `events` 0. In `pad.jsonl`, `setPadPart` gives each leg the number of its part in section 5: 1 for `marks`, 2 for the six `click-*` legs and 3 for `free`, with 0 for the start and its trial, 4 for the questions and 5 for the end (the form, "`pad.jsonl`, and the channel").

| Leg | Sheet | Size `p` | Path | By hand | Scripted | Statements |
|---|---|---|---|---|---|---|
| `marks` | `mid` | 6.125, fixed | 12 targets, each marked, 6 with P and 6 with R; the choice is the first click | about 50 s | 2 targets, P then R, about 6 s | 21 (beside) |
| `click-mid-1` | `mid` | 6.125 | 20 named, heavier ring, word in the band; the first click | about 70 s | 2 targets, about 6 s | 21 |
| `click-mid-2` | `mid` | 6.125 | as `click-mid-1` | about 70 s | 2 targets, about 5 s | 21 |
| `click-tempt` | `mid` | 6.125 | 12: 6 `edge` and 6 `touching` | about 45 s | 2 targets, one of each, about 6 s | 21 (beside) |
| `click-full` | `full` | 6.125 | as `click-mid-1` | about 70 s | 2 targets, about 5 s | 21 |
| `click-12` | `mid` | 12 | 6 named | about 25 s | 1 target, about 3 s | 21 (beside) |
| `click-48` | `mid` | 48 | 6 named | about 25 s | 1 target, about 3 s | 21 (beside) |
| `free` | `mid`, then `full` | 6.125 to 48, each half opening at 6.125 | the owner's hand: one finger and the click, two fingers moving, `=` and `-`; two halves of 75 s, the page changing the sheet at the first half's end | 150 s | the played path below, in halves of 10 s and 5 s | 19 |

The legs that end by count write `secs=0`, and `free` writes `secs=150`, or 15 in a scripted run.

**A choice in 5d's counted legs.** A choice is the first click whose down comes `early_touch_ms` or more after the target was shown (`shown_at`). The click's down is its `down_at`, on the application's clock. `early_touch_ms` is 300 ms, the value of the durations table (`src/pad/durations.rs`), which `pad_hello` gives the page with the rest of the table as `hello.durations`. 5d's legs read it there. 5b's and 5c's legs keep the page's own constant `EARLY_MS`, of the same value, as built. A click earlier than that picks as any click does, but is written with `early=1` and is no choice: no one can aim at a target in less time, and F.1's statement 13 counts a touch so early as no choice in the same way. This is a small addition to the lead's "first click" (L4).

No `early-touch` line is written in 5d's legs. That line of 5b and 5c judges a touch, and in 5d a touch chooses nothing, so no touch is too soon; an early click is told on its own `click` line. From an early click until the next click, the band says "Too soon to count: click again." beneath the named word, as 5b's and 5c's band said "Too soon to count: lift, and touch again." of an early touch (`sayTooSoon`).

- A choice that picks nothing, whatever its `why`, counts as a choice that did not pick the target.
- From a choice's click until the next target is shown, 500 ms later, and after the last choice of a leg until the leg ends, no target is in hand. A click then, as the second press of a double press, picks as any click does, has `early=0`, is no choice, and leaves the band as it was. Its pick is cleared by the script as the next target is shown.
- 500 ms after the click, the next target is shown, and the `choice` line is written then. For the reader of the log it repeats the lift that followed the click, where that lift came within those 500 ms, and otherwise says `lift_left=none`. Every lift has its own `lift` line besides, whose `after_click` names the last click of its touch. The reckoning reads the lift after a choice from those `lift` lines, whenever it came, and not from the `choice` line. In 5c the lift came 105 to 157 ms after 11 of the 14 named presses, so most will stand on both.
- The finger may stay down between targets, within a leg.

**How the targets are made.** `chooseTargets` (in `choices.js`) gains two arguments. `fit(tile)` is a filter. `apart` is the distance a target stands from the target before it. It is 15 units at 6.125 px to a unit, and at another size 15 × 6.125 / p units, so that the finger crosses the same distance on the trackpad: 7.66 units at 12 and 1.91 at 48.

The attempt's number counts on across 5d's legs, from 1 for `marks`, and every tile named earlier in the session is among the `excluded`. Each stream of numbers is `generator(seed + attempt)`. The seeds stand 1,000 apart, and 1,000 or more from 5b's and 5c's (20261220 to 20261222), so that no seed and attempt of one use meets those of another, since no session comes near 1,000 attempts. Seeds one apart would let streams meet: with `TEMPT_SEED` one below `CLICK_SEED`, `click-mid-2` (attempt 3) and `click-tempt` (attempt 4) would draw from one stream, and with one seed for both, `markTargets` would draw again the numbers that chose its tiles.

| Seed | Name | For |
|---|---|---|
| 20262000 | `MARK_SEED` | `marks`: its tiles, by `chooseTargets` |
| 20263000 | `MARK_ORDER_SEED` | `marks`: its marks and its order, by `markTargets` |
| 20264000 | `TEMPT_SEED` | `click-tempt`: its order and its places |
| 20265000 | `CLICK_SEED` | `click-mid-1`, `click-mid-2`, `click-full`, `click-12` and `click-48`, by `chooseTargets` |

- **`marks`** takes twelve tiles by `chooseTargets` with `fit` = a filled plate with a scale value: met, with a value, and not inferred. `chooseTargets` already gives them the mix of word lengths that the fitting tiles have. A new function, `markTargets`, then gives each its mark and their order, so that the two marks have the same mix of lengths and nearly the same values. It is 5c's `ringTargets` with its two labels P and R, its first and third steps as they are, and its second step changed:
  1. The targets are taken by the length of their word, each length's tiles by `ord`, as `ringTargets` takes them.
  2. Within each length, the tiles are put in order of value (by `ord` where two are equal) and taken two by two. For each pair, `generator(MARK_ORDER_SEED + attempt)`'s next number gives the first tile to P where it is under 0.5 and to R otherwise, and the other tile to the other mark. A tile left over, where a length's count is odd, goes by turns, from the shortest length, to P, R and so on. So each mark has six, every length is given to the two alike or one apart, and the values of the two marks' targets differ only within pairs of neighbours.
  3. The order is three blocks of four, each block one of the six orders of two P and two R, chosen by `floor(6 × next())`. Each place takes its mark's next tile that stands `apart` from the target before it, or the first not yet named, as in `ringTargets`, so that the distance from one target to the next is alike for the two.

  The targets are not split by band of value. On `mid`'s stage no fitting plate is under 1/3 (section 4), so a split at 1/3 would leave one band empty, and pairs by value balance the marks more closely than any split. 1,341 tiles fit on that stage, so twelve are always found. Where `fit` leaves fewer than the count, as it could on another stage, the leg takes those there are, and a mark whose tiles are all named gives its place to the other, as in `ringTargets`. A scripted run does not call `markTargets`, as it does not call `ringTargets` in 5c (`main.js` gives its two targets their rings in order): the first of the two tiles that `chooseTargets` gives takes P, and the second R. `markTargets` is tried instead by step 5's script (section 9).
- **The named legs** take their tiles by `chooseTargets` alone, with `CLICK_SEED`, every one with the heavier ring (`ring=heavy`, Q131) and the word in the band.
- **`click-tempt`** uses one stream, `generator(TEMPT_SEED + attempt)`. The order comes first, at the leg's start: three blocks of four, each one of the six orders of two E (`edge`) and two T (`touching`), chosen by `floor(6 × next())`. Each place is then drawn as its target is shown, in order, with one number of the same stream, `next()`, which the place uses whichever of the cases below it falls to. A `touching` place cannot be drawn sooner, since it depends on where the finger left the line, and an `edge` place after it depends on it in turn through `apart`.
  - **An `edge` place** takes, among the word tiles wholly on the stage (`onStage`) that are not yet named, those with paper beside them. A tile has paper beside it where at least one of the four points 0.5 units outside the middle of a side of its block lies in no block, by `HitTable.at`. Of those that stand `apart` from the target before, the place takes the one at `floor(n × next())`. Where none stands apart, it draws among all of them. Where there is none at all, the place becomes `touching`.
  - **A `touching` place.** Among the tiles whose block shares a stretch of side with the block of the line's tile at that moment, wholly on the stage and not yet named, it takes the one at `floor(n × next())`. The line's tile is `scene.selected`; where there is none, it is the tile left by the last lift of the leg; where there is none, the place becomes `edge`. Blocks share a stretch of side where they are in one row and meet end to end, or in rows next to each other with spans across that overlap. `apart` does not apply here. The `target` line's `from` names the tile the place was drawn beside: the line's tile, or the tile left by the leg's last lift.
  - **Neither.** Where a place has become the other kind and finds no tile there either, it takes, among the word tiles wholly on the stage not yet named, the one at `floor(n × next())`, and its `target` line says `tempt=none`.

  The order and the places are functions of `choices.js`, beside `markTargets`, so that a script can try them. The stream gives the same numbers in the same order on every run, but which tile a `touching` place takes depends on the finger, so a test holds a `touching` target to its `from` (their blocks share a side), not to the seed. A scripted run draws no order: its two places are E and then T.

  The `touching` kind is the case of a short move and a quick press, in which the rule in force and the take-back from the press can part: the take-back would undo a deliberate move onto the target (section 2). The `edge` kind is the case in which a lift or a press over paper is tempted.

**What the new and changed lines are for.** Their fields are in the form.

## The order of a session of round 5d

A session of `round=5d` holds, in this order:

1. `session`, `build`, `power`, `display`, `precision`, `stage`, `face`, the three `sheet` lines, `trackpad`, the scene's `trial` lines, `atlas`, `kept` (with `family_rest_ms=150`), and the two `index` lines.
2. The `pad` lines of the pad's trial, and the answers `trial_vanished` and `trial_back`.
3. `marks`, between a `pad on=1 cause=key at=none` line and a `pad on=0 cause=page at=none` line. It holds its `taps` line, twelve `target` and `choice` lines, and its `click`, `pick`, `lift`, `select`, `pass` and `tap` lines. Then the answer `mark_seen` and a `mark … by=answer` line.
4. `click-mid-1`, `click-mid-2`, `click-tempt`, `click-full`, `click-12` and `click-48`, each between its own `pad` pair, with its `taps` and `mark` lines, and its `target` and `choice` lines (twenty, twenty, twelve, twenty, six and six) among the same kinds of line.
5. `free`, between its own `pad` pair, with its `taps`, `mark`, two `show`, `click`, `pick`, `lift`, `select`, `pass`, `tap`, `family` and `wrong` lines.
6. The answers `tap_late`, `tap_too_many`, `line_jumped` and `click_wrong`, then `mark_kept`.
7. `done`.

A leg cut short is followed by its `pad on=0` line with a number for `at`. Then, where the owner runs it again, comes a `pad on=1 cause=key at=none` line and the whole leg once more, `free` with both its halves. Where the owner leaves it out, none of its answers follow. A `taps-off why=slow` line may stand wherever a reply said so, and after it no tap is asked for. A `refused` line may stand wherever the owner pressed T where no panel asked for it. No `reply` line, `shader-check`, `look`, `press`, `stop`, `early-touch` or `events-60k` is written in 5d.

A scripted run (`round=all`) holds 5a's, 5b's and 5c's lines as before, its one `trackpad` line, among its start lines, carrying the two new fields. Then come round 5d's lines in the order above, with the played paths of the plan's section 9. It writes no `kept` line for round 5d: the `kept` line that stands at the start of 5c's parts ("The order of a session of round 5c") stands for it, and a session of 5d by hand writes one (item 1 of that order, with `family_rest_ms=150`). It has no `pad on=1` line and no `answer` line. It has `played` lines of touches and clicks, `panel` lines, every `tap` line with `made=0` and `why=no_pad`, and the six `marker-check` lines of the start of round 5d and the eight of `marks`. Its `free` has halves of 10 s and 5 s, so its `show` line of `full` has `at=10000.0`. Its `mark` lines follow the keys it plays: `mark_seen` is passed by P, so a `mark which=plate by=answer` line, and its M a `mark which=ring by=key` line. The `click` lines of its `click-tempt` say `rule=back300`, and every other `click` line of its 5d legs `rule=at_press`, so that clicks are played under each value while `CLICK_RULE` is `at_press`.

## Round 6: free use after the test

Round 6 came after the test was finished, by the owner's decision, to try by hand what file 08 gained from the sitting of round
5d. It measures nothing, gives no result and changes no statement. Its plan, `round-six-plan.md`, was the lead's working paper and
is kept outside the repository, as the plans of round five are; this section holds what the log needs of it. The round's rules
are in `page/six.js` and in round 6's part of `page/main.js`, whose comments cite the plan's sections.

**Two starts share the round's word.** `--sitting 6` is the owner's sitting, with the pad. `--scripted-6`, alone or followed by
`--into DIR`, is an agent's scripted pass, without the pad: it stands aside and never goes to full screen, as `--scripted` does,
and plays two stretches by itself. Both write `round=6` on the `session` line, the sitting with `scripted=0` and the pass with
`scripted=1`, and the pass's folder ends in `-scripted`, as every scripted run's does. `--scripted` is as it was: it goes through
the parts of 5a to 5d and writes no line of this section.

**The reckoning leaves a session of round 6 out.** As the first thing it does with the sessions given, `reckon.py` leaves out
every one whose `session` line says `round=6`, and prints for each:

    left out <stamp> (a session of round 6, free use after the test, which gives no result)

Nothing after that sees it: not the count of the sessions given, not the refusals of "Several sessions", not the choice of a
scripted reckoning. So a session of round 6 given beside sessions of round five leaves their results as they are.

### Where the round's rules apply

Every new rule is taken in the leg `six` alone, a sibling of `free` whose entry carries the round's switch, and every leg of 5a to
5d writes exactly what it wrote. The leg `six` is a **stretch**: the owner uses one sheet in it, from its first frame until the pad
is let go or until its ceiling. Each stretch opens with nothing picked, the line on no tile, nothing lit, and the sheet's middle at
the stage's centre at 6.125 px to a unit; the distance runs from 6.125 to 48 px to a unit, and the stage's centre is held on the
disc of the sheet's reach, which in round 6 gives way to a kept middle and to a glide, and never jumps the sheet back.

The leg writes what `free` writes, each with `leg=six` where the line has the field (`taps … by=start`, `mark`, `show`,
`select`, `pass`, `tap`, `lift`, `click`, `pick`, `family`, `wrong`, `first`, `frame` and `cover`), changed as the next part says,
and the new lines below. It writes no `choice`, `target` or `marker-check` line.

### The lines of round 5d that change in `six`

**`leg name=six sheet=<mid or full> hand=1 read_low=<p> read_high=<p> height=<units> unmet=<0 to 1> p_from=6.125 p_to=48 secs=<s>
form=<n> slow_ms=<ms> gap_ms=<ms> stops=<n>`.** The `leg` line of `free`, with its fields of the taps. `sheet` is the stretch's sheet, which S changes on the stretch's panel; there is no change of sheet within a stretch, so the leg
writes one `show` line, at its first frame. `secs` is the ceiling: 300 in the owner's sitting, and in the scripted pass 60 for the
first stretch and 40 for the second.

**`mark which=plate by=start at=0 leg=six`.** At the first frame of every stretch: the mark of the pick is the plate in round 6,
and the leg has no key M, so every `pick … what=tile` line of `six` says `drawn=plate`.

**`click … edge=down … why=<none, fingers, no_record, tap or leg> slip_from=<node or none> slip_onto=<node or none> p=<p>`.**
5d's line, with `slip_from` and `slip_onto` after `why` and before `p`, and these changes.

- **A light tap picks nothing.** For a tap-to-click (`how=tap`) `why` is the new word `tap`, whatever the count of fingers;
  `picked` and every field from `at_press` to `longest` are `none` but `rule`, `lift_n` is `none` and `effect` is `none`. So
  `why=no_touch` is not written in `six`. A click with `how=unknown` is still taken as a press, field for field.
- **A slip.** Where a press with a touch in hand picks (`why=none`), and the line came onto its tile less than `press_settle_ms`
  (100 ms, `PRESS_SETTLE_MS` of `kept.js`) before T from a tile on which it had stood within that touch for 100 ms or more, the
  press picks the tile it came from. In the touch's record, the change onto the tile is the last sample at or before T that
  changed the line, and it is neither the touch's first sample nor a take-back's (below); the stand runs from the last sample
  before it that changed the line, a take-back's among them, or from the touch's first. Then `rule` is `slip`, `picked` is the
  tile it came from, `effect` is worked out again from `before` and that tile as 5d's effects are (so a pick already on the tile
  slipped onto moves), and `slip_from` and `slip_onto` name the two tiles. `at_press` and every candidate still say what the
  line's tile at the press gave. On every other down `slip_from` and `slip_onto` are `none` and `rule` is `at_press`. The
  reckoning's candidate `slip` (under "Statement 21") is the same rule over the `click` and `pass` lines.
- **The take-back after a slip.** Where the line still stands on the tile slipped onto, it goes back to the tile it came from, by
  a `select … by=press` line directly after the slip's `pick` line, and the touch's record gains the take-back as a sample at the
  later of T and its last sample's time, so that a later press of the same touch, and the `at_release` of the click's up, find the
  tile shown. The line then holds the tile slipped onto: a `move` on it moves no line and writes nothing, one over paper keeps the
  hold, and one on any other tile ends the hold and is taken as any move is. Where a later sample had already put the line on a
  third tile, the line stays there and no `select` line is written.

**`select … by=<down, move, cancel, script or press>`.** `by=press` is new: the take-back after a slip, above. No `pass` line
follows it, and it asks for no tap. `by=lift` is never written in `six`.

**`lift … acted=0 left=<node or none>`.** 5d's line. Round 6 takes nothing back at a lift: `acted` is always 0, `left` is `under`,
the tile the line stands on, and no `select … by=lift` line follows. `earlier`, `path_mm`, `depth_mm` and the other measures are
still the take-back's, so the line says where round 5d's take-back would have acted.

**`pick … by=<click, script or key> …`.** `by=key` is new: the key X lets the pick go, with `what=none tile=none click_n=none
drawn=none plate=none`. The owner's answer to Q188 gave X, for this trial only, the letting go that Escape has in the text; in the
program Escape lets a selection go, and here Escape gives the pointer back and ends the stretch. X with nothing picked, a repeat
of X, and X with Command, Control or Option write nothing. A press with the line on no tile clears the pick as in 5d
(`effect=clear`, then `pick … what=none by=click`).

**`family … rest_ms=<0 or 150> … by=<touch or pick> …`.** With a word picked, its families light at once and stay while it is
picked, wherever the line goes, and no other word lights: such a lighting's line says `rest_ms=0 by=pick`. With no word picked, a
word lights only where a finger rests on the line's word for 150 ms (`rest_ms=150 by=touch`); what is lit stays after the lift
and goes out as the line leaves. A pick made on a word that a rest has lit writes no new `family` line. As before, a `family` line
is written as a lighting arrives in full, or with `arrive_ms=none` as one leaves before it has, and none as an arrived one leaves:
the `let-go` line says whether a let-go pick's threads left.

### The new lines

Each is written in the leg `six` alone. A tile is named by its node, or by `none`.

**`keep at=<ms> by=<key or pinch> case=<pick, glide, line or free> tile=<node or none> mx=<units or none> my=<units or none> p=<p>`.**
A change of the distance and what it kept: one for each press or repeat of `=` or `-` that changes the distance or starts a glide,
and one for each pinch, at its first `magnify`, whose case holds until the pinch ends. `case` is the first of these that holds,
of the camera as it stands: `pick`, a pick whose middle is on the stage, which is kept; `glide`, a pick whose middle is off the
stage, to which a glide begins; `line`, no pick and the line on a tile whose middle is on the stage, which is kept; `free`,
otherwise, the stage's centre kept by a key and the point between the fingers by a pinch. `tile` is the word kept or glided to,
and `mx`, `my` its middle in units (`ti + tw / 2` across and `2 tj + 1` down); with `case=free` the three are `none`, as the leg's
other lines write a tile that is none. `p` is the distance as it stood when the case was asked. A press or a repeat at a limit,
which changes nothing, writes no line, and nor does a repeat where the case is `glide`; a press while a glide runs belongs to that
glide and writes a `glide` line alone, and a repeat then writes nothing. A pinch whose first `magnify` comes while a glide runs (one
that no `down` has ended) still writes its `keep` line with the case as asked, `glide` among them, but belongs to the running glide:
it begins no glide of its own and keeps no middle while that glide runs, and changes the distance alone.

`keep at=41210.5 by=pinch case=line tile=w:3307 mx=101.5 my=-23 p=9.188`

**`glide at=<ms> by=<key or pinch> tile=<node> mx=<units> my=<units> p_from=<p> p_to=<p or none> off_x=<px> off_y=<px>`.** At a
glide's start and at each new start. A glide takes the pick's middle in a straight line on the stage to the stage's centre over
400 ms, the distance changing by equal ratios. `p_from` is the distance it goes from, and `p_to` the distance it goes to, or `none`
where the fingers have the distance (a pinch's glide, until a key gives it one). `off_x` and `off_y` are the middle's offset from
the stage's centre in px at the start. A press of `=` or `-` while a glide runs gives it a new start, `by=key`, from where the view
stands.

`glide at=52031.2 by=key tile=w:51022 mx=12.5 my=7 p_from=12 p_to=18 off_x=691.75 off_y=-40.2`

**`glide-end at=<ms> tile=<node> why=<arrived, touch, slide, pick or leg> p=<p> cx=<units> cy=<units>`.** A glide's end, with the
camera where it stands: `arrived`, the middle at the centre (and the distance at `p_to` where it had one); `touch`, the pen's
`down` that is no brush of a lifting pinch, which stops a key's glide whole, its distance with its place; `slide`, a `scroll` with
a delta while a pinch's glide runs, which then slides the sheet; `pick`, the pick moved or let go; `leg`, the stretch's end. The
plan's `hands`, a glide ended as the camera is given to the hands again, is never written: the leg does that once, as it begins,
before any glide.

`glide-end at=52431.9 tile=w:51022 why=arrived p=18 cx=12.5 cy=7`

**`drop at=<ms> on=<1 or 0> why=<glide, down, gap or end>`.** The dropping of a slide's coasting, so that it does not carry the
sheet off the word a key's glide has come to. `on=1 why=glide` as a key's glide begins, or a key gives one a new
start, 100 ms or less after the last `scroll` on the application's clock, the key's time being its press's; `on=0` as it ends: `down` at the pen's `down`, `gap` at a `scroll` that came more than 100 ms after the one before it, and `end` at
one that came more than 30 ms after one of both deltas zero. While it lasts, every `scroll` is as if it had not come; the one that
ends it is applied.

`drop at=53110.4 on=1 why=glide`

**`let-go at=<ms> tile=<node> by=<key or click> lights=<left or kept>`.** As a pick is let go, by X or by a press with the line on
no tile, written in the frame after, where what the stage shows is decided. `at` and `tile` are the moment and the word of the
let-go. `lights=kept` where a finger has rested 150 ms on that word and its threads stay, now the resting finger's; `left` where
they leave.

`let-go at=60120.7 tile=w:3307 by=key lights=left`

**`stretch n=<n> sheet=<mid or full> ended=<cause or ceiling> secs=<s>`.** After each stretch, once its pad is let go. `n` counts
the stretches from 1. `ended` is the cause of the let-go that ended it, as its `pad on=0` line names it (`escape`, `idle` and the
others), or `ceiling` where it ran to its `secs`. `secs` is its length, from its first frame to its last, and 0 where it never ran.

`stretch n=1 sheet=mid ended=escape secs=182.4`

### The order of a session of round 6

A session of `round=6` by hand holds, in this order:

1. The start lines of a session of round 5d by hand (item 1 of "The order of a session of round 5d"), with its `kept` line.
2. The `pad` lines of the pad's trial, and the answers `trial_vanished` and `trial_back`, as in 5d.
3. For each stretch: a `pad on=1 cause=key at=none` line, its leg `six` with its lines, its `pad on=0` line (with a number for `at`
   where the pad was let go during the leg, and `cause=page at=none` where the stretch ran to its ceiling), and its `stretch` line.
   The owner sits as many stretches as they like; one left out by N ends the session.
4. `done`. No `answer` line is written: nothing is asked at the end.

The scripted pass, `--scripted-6`, holds the same start lines with the six `marker-check what=pick-state-<s>` lines of a scripted
run's start of round 5d; `panel` lines where the session by hand waits for a key, and no `pad on=1` line and no answer; and two
stretches, the first on `mid` and the second on `full`. It plays S while the second stretch's panel waits (a `played what=key
leg=none n=1` line), so that the second names the other sheet. The first stretch ends by the let-go its last step makes (`pad on=0
cause=escape` with a number for `at`, then `stretch n=1 sheet=mid ended=escape`), and the second runs to its ceiling (`stretch n=2
sheet=full ended=ceiling`). Its `played` lines name `leg=six`, and its `script-step` lines ("The lines of a scripted run alone")
name its steps. `stray` and `done` end it.

### Known and left

- A tap whose click arrives while its touch is still live is `how=unknown`, and is taken as a press, which picks (item 7 of "Round
  5d's rules"). Telling it apart needs the application, which this round does not change.
- **Comments written before round 6, and left.** The files that hold them are not changed in this round, so that the list of
  changed files shows the pointer's files untouched. Each names the runs with the pad, or the scripted runs, as they were before
  round 6, and `--sitting 6` is now a run with the pad and `--scripted-6` a scripted run: `pad/run.rs`, its list of the runs with
  the pad and without and of the sittings whose permit `mode::enter` reads; `pad/cursor.rs`, which sittings are given the permit;
  `pad/commands.rs`, the permit, in the comment on the pad's half of a start; `pad/rules.rs`, the comment on `Entry::permit` and
  the words of the refusal without a permit, "the application was not started with --sitting 5b, 5c or 5d", which `--sitting 6`
  never meets, since it holds the permit; `aside.rs`, which says that only `Round::All` reaches it, where `--scripted-6` does too;
  `session.rs`, its list of the words a session's `round` may be, which `6` joins; and in `main.rs`, the comment beside
  `run::set`, which names the sittings of 5b, 5c and 5d.

## The legs

The names are the plan's (section 3), and the reckoning reads these and no other: `shader-check`,
`owner-read`, `far-60k`, `pinch-60k`, `most-13k`, `most-60k`, `most-wide`, `owner-far`,
`owner-most`, `slide-far`, `slide-read`, `slide-near`, `pinch-steps`, `owner-steady`,
`owner-marks` and `wake`, and round 5b's `events-60k`, `family-near`, `family-far`, `family-max`,
`pad-far`, `pad-most`, `owner-named`, `owner-named-12` and `owner-family`, and round 5c's `family-long`,
`named-rings-1`, `named-rings-2`, `taps-free`, `taps-held`, `taps-kinds`, `owner-taps` and `named-taps`, and round 5d's
`marks`, `click-mid-1`, `click-mid-2`, `click-tempt`, `click-full`, `click-12`, `click-48` and `free`. Round 6's leg
`six` is read by no reckoning. A leg of round 5a stands once in a session. A scripted run may run a leg again after an `again` line, and only its last try counts. A leg of round 5b may stand more than once: an owner's leg that the pad was let go in is
run again whole, from a new `leg` line of the same name, and the reckoning takes one of them (below). In
a number's name a hyphen is written as an underscore: `far-60k` is `far_60k`, `slide-read` is
`slide_read`, `owner-named-12` is `owner_named_12`, `named-rings-1` is `named_rings_1`, `click-mid-1` is `click_mid_1`.

**The legs of rounds 5a, 5b and 5c.** Their sheet, `hand`, `p` and `secs`, which the plans set; round 5d's are in the table
under "The legs of round 5d, their targets and their lines". The furthest view of a sheet is the smaller of its whole size
on the stage and two thirds of the lower end of `read_px`; `p_near` is 48 px to a unit; `read_px` is the one the owner set in
a session of 5a, and 5.25 to 7 in 5b and 5c, but for `most-wide`, which is on 6 to 8. A `p` given as "A to B" is `p_from` to
`p_to`, and one figure is both. The last column is what a scripted run makes of the leg: its `secs`, or for a leg that ends
by count, the count.

| Leg | Sheet | `hand` | `p` | `secs` | Scripted |
|---|---|---|---|---|---|
| `shader-check` | `mid` | 0 | 20 to 48 | 0 (by its reads) | 0 |
| `owner-read` | `day`, then `day` or `mid` by the key Q | 1 | the least furthest view of `day` and `mid` that the reading can reach (`read_px`'s lower end at its least, 3) to 48 | 600 at most | 600 at most, ended by a played Return |
| `far-60k` | `full` | 0 | the furthest view | 20 | 3 |
| `pinch-60k` | `full` | 0 | the furthest view to 48 | 20 | 3 |
| `most-13k`, `most-60k` | `mid`, `full` | 0 | 1.01 times the lower end of `read_px` | 20 | 3 |
| `most-wide` | `mid` | 0 | 7 | 20 | 3 |
| `owner-far` | `full` | 1 | the furthest view to the lower end of `read_px` | 30 | not run |
| `owner-most` | `full` | 1 | `read_px`, opening at 1.01 times its lower end | 30 | not run |
| `slide-far`, `slide-read`, `slide-near` | `mid` | 0 | the middle of `marks_px` (from two thirds of the lower end of `read_px` to that end), of `read_px`, and of `squares_px` (28 to 40) | 20 | 3 |
| `pinch-steps` | `mid` | 0 | the furthest view to 48 | 0 (by its frames) | 0 |
| `owner-steady` | `mid` | 1 | the furthest view to 48 | 60 | not run |
| `owner-marks` | `mid` | 1 | the furthest view to the lower end of `read_px` | 30 | not run |
| `wake` | `mid` | 0 | where the camera stands after waking | 10 | not run |
| `events-60k` | `full` | 0 | the furthest view to 48 | 20 | 3 |
| `family-near` | `full` | 0 | 12 | 0 (five lightings) | two lightings |
| `family-far` | `full` | 0 | the furthest view | 0 (five lightings) | two lightings |
| `family-max` | `full` | 0 | `p_from` 12, `p_to` the furthest view | 0 (two lightings at each) | one lighting at each |
| `family-long` | `full` | 0 | the furthest view | 0 (thirty lightings) | three lightings |
| `pad-far` | `full` | 1 | the furthest view to 5.25 | 30 | 3 |
| `pad-most` | `full` | 1 | 5.25 to 7, opening at 5.303 | 30 | 3 |
| `owner-named` | `mid` | 1 | 6.125 | 0 (twenty targets) | four targets |
| `owner-named-12` | `mid` | 1 | 12 | 0 (twenty targets) | not run |
| `owner-family` | `mid` | 1 | 6.125 to 48, opening at 12 | 90 | 5 |
| `named-rings-1`, `named-rings-2` | `mid` | 1 | 6.125 | 0 (twenty targets) | two targets |
| `taps-free` | `mid` | 1 | 12 | 24 | 24 (three taps) |
| `taps-held` | `mid` | 1 | 12 | 40 | 40 (three taps) |
| `taps-kinds` | `mid` | 1 | 12 | 0 (six blocks) | three blocks |
| `owner-taps` | `full`, and `mid` after C | 1 | 6.125 to 48, opening at 6.125 (12 in a scripted run) | 180 at most | 30 at most |
| `named-taps` | `mid` | 1 | 6.125 | 0 (twenty targets) | two targets |

## The order of a session

A session of `round=5a` is as the 5a sitting wrote it (the `look` line before the two questions of the
reading part, the sleep part last but `done`). A session of `round=5b` holds, in this order: `session`,
`build`, `power`, `display`, `precision`, `stage`, `face`, the three `sheet` lines, the `trial` lines,
`atlas`, `kept`, the two `index` lines; with a yes to the plan's question O5, a `look` line and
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
leg is written in 5b. The lead decided O1, O2 and O5 each yes, and they were built as parts of the sitting, so every sitting of 5b writes what they add: by O5 the
first `look` line (the sheet `mid` at 7 px to a unit, to ask whether the characters drawn at the kept height can still be read),
by O2 a second short hold that the owner ends by Escape, and by O1 the leg `owner-named-12`, twenty more named tiles at 12 px
to a unit.

A session of `round=5c` and a scripted run of `round=all` are in "The order of a session of round 5c", above; a session of
`round=5d` and the 5d part of a scripted run of `round=all` are in "The order of a session of round 5d", below.

A scripted run (`round=both`, as round 5b's code wrote it) holds 5a's lines as now, with the `session` line saying `round=both`
and `scripted=1`; then 5b's lines in the order above from the `kept` line on, in their short forms: the
legs of the plan's section 8 (every leg of 5b but `owner-named-12`, made as the last column of the table under "The legs" says), the `look` lines with no answer, `played` lines, a `refused` line after the
played T, `panel` lines, no `pad on=1`, no `answer`; then `done`. The start lines (`session` to `atlas`)
are written once.

## The reckoning

    python3 harness/F.6/reckon.py --session <folder> [--session <folder> ...] --results <folder> [--replace N[,N...]]

`--session` is given once for each session, one at least, and `--results` once; the folders exist. With
either left out, the command writes nothing and ends with a status other than 0. It reads
`<session>/session.log` of each (and, for statement 18 alone, `<session>/pad.jsonl`), writes only into the
results folder, changes nothing under `harness/F.6/`, nothing in the folder it is run from and nothing in a
session's folder, and ends with status 0 where it read the logs, whatever the verdicts. It covers statements 1 to
5, 9, 11 to 16, 18, 19 and 21. Of a scripted run it reads the last try of each leg, leaving out the lines that an `again` line
withdraws ("The lines of a scripted run alone"); a log with no `again` line, as that of every session by hand, is read as it is
written. A log with no `session` line has no result for any statement: for each of those fifteen
the command prints `sNNN no result session`.

### Several sessions

**The rounds.** Each session's `session` line gives its round (`5a` where it has none), and a session's
stamp is its folder's name. A session of round 6 is left out before anything below is read, with one printed line
("Round 6: free use after the test"). The command refuses, with status 2, a sentence on standard error, nothing
written to the results folder and nothing printed as a result: a session that names a round that is none of
`5a`, `5b`, `5c`, `5d`, `both`, `all` and `sleep`; two sessions of one round, 5d among them; a scripted
session (`scripted=1`) beside any other session; and a session of `round=both` or `round=all` with `scripted=0`
(its sentence says that it is of all the rounds and was not scripted: only a scripted run is). The
order of the `--session` words decides nothing: the rounds do. A session of round 5c is told by `round=5c` on its
`session` line, and one of round 5d by `round=5d`, and by nothing else. A session of each of the four rounds may be given together.

**Which session is round 5d's** is one sat on the two marks as "The two marks" has them (under `mark`, in "Round 5d's lines"). The two
sessions of 22 December 2026, `2026-12-22T13-23-04Z` and `2026-12-22T13-25-31Z`, were sat on the first form of the marks and stopped in
part 1: neither is round 5d's. They are kept outside the repository as records and are not given to the reckoning.

**What each statement takes from which round.**

| Statements | Parts from |
|---|---|
| 3, 5, 11, 12, 16 | round 5a (a scripted run's 5a parts in a run of `both`) |
| 4 | the session of round `sleep` where one is given, else round 5a |
| 1, 2, 9 | round 5a and round 5b, as their rules say: a 5a leg and answer from the session of 5a, a 5b leg and answer from the session of 5b, and nothing from whichever session happens to hold a line of that name |
| 14 | round 5b |
| 13, 15, 18 | round 5c, with round 5b's figures beside 13 and 15 where a session of 5b is given |
| 19, 21 | round 5d, with round 5c's heavier-ring figures beside 21 where a session of 5c is given |

Statements 13 and 15 were round 5b's and are round 5c's now: a session of 5a and one of 5b together give no result
for them. Statement 19 was round 5c's and is round 5d's now, with 21: a session of 5a, one of 5b and one of 5c give no
result for them. A statement whose round is not among those given prints `sNNN no result round-5b (no session of round 5b
was given)` (or `round-5a`, `round-5c` or `round-5d`, naming the first round that is lacking, 5a before 5b before 5c before
5d) and writes nothing. A scripted session of `round=all` stands for 5a, 5b, 5c and 5d at once, and one of `round=both` for 5a
and 5b (so that a scripted folder of round 5b still reckons, and prints `no result round-5c` for 13, 15 and 18 and `no result
round-5d` for 19 and 21); neither gives a result file (below). A scripted folder of `round=all` made before round 5d has no legs of
5d: it gives 19 and 21 no result by their rules (`s019 no result free (...)` and `s021 no result click-mid-1 (...)`).

**Power** bars statements 1, 2 and 15 (see "Mains power") where any session by hand that they draw on
was off mains power or had Low Power Mode on, or has no `power` line.

**The commit and the note.** A result's `commit` is that of the session of the last round its statement draws
on, in the order 5a, 5b, 5c, 5d, but for statement 4 with a sleep session (the order of the rounds decides, and neither
the clock nor the order of commits in git): 5b's for 1, 2, 9 and 14, 5a's for 3, 5, 11, 12 and 16, 5c's for 13, 15
and 18, 5d's for 19 and 21. Where a result draws on two sessions (statements 1, 2 and 9 when
a session of each round is given), its note begins "Its parts come from two sessions: round 5a's of
{stamp} on {commit} and round 5b's of {stamp} on {commit}." with each stamp and each commit as the
sessions have them, and its numbers gain `sessions`, 2. A result drawn from one session has no
`sessions` number, and none is printed in a scripted run. Statements 13 and 15 add, where a session of 5b is given,
a sentence to their note: "Round 5b's figures beside it come from {stamp} on {commit}." with the 5b session's stamp
and commit. Statement 21 adds, where a session of 5c is given, "Round 5c's figures beside it come from {stamp} on {commit}."
with the 5c session's stamp and commit. Statement 18's note is its fixed sentence (below) whatever sessions are given.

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
numbers from 1 to the greatest named by any `pass`, `stop` or `tap` line that no `tap` line carries (the count is made
on the log as written, the lines of a withdrawn try included, since the `seq` run on through a leg run again; the
page's own set of asks not yet answered is not logged, so that a last ask of a probe or a kind that never came back is
not seen); `read tap_call_us_max <µs>`, the greatest `call_us` among all the `tap` lines (0 where there is none); `read
stops_made <n>`, the count of `tap` lines with `cause=stop` and `made=1`; and `read trackpad_<key> <value>` for each
of the four settings of the `trackpad` line (`force_suppressed`, `actuate_detents`, `actuation_strength`,
`first_click_threshold`), the value as written, `none` included; and `read tap_first_call_us <µs or none>`, the
`call_us` of the session's first `tap` line with `made=1` (first as the lines stand in the log), or `none` where
there is none (a scripted run has none, since it makes no tap). Where sessions of 5b and 5c are given apart, `read
lag_max_ms_<leg>` of a leg that both rounds have (`family-near`, `family-far` and `family-max`) is printed twice,
5b's first.

Round 5d adds, where a session of round 5d (or a scripted run of `all`) is given, these `read` lines, which no statement reads:
`read lag_max_ms_<leg>` for each leg of 5d that is present (`marks`, `click-mid-1`, `click-mid-2`, `click-tempt`, `click-full`,
`click-12`, `click-48` and `free`, each hyphen written as an underscore), worked as for 5c's legs; `read clicking` and `read
clicking_bt`, the values of the `trackpad` line as written, `none` included (left out where the line lacks the field); `read
mark_seen`, `read mark_kept`, `read line_jumped` and `read click_wrong`, each where the session holds the answer, as given;
`read wrong_keys`, the count of the `wrong` lines of the session; `read click_rule_at_press` and `read click_rule_back300`, the counts
of the `click` lines with `edge=down` of 5d's legs (a `leg` other than `none`) whose `rule` is that value; `read lift_acted`, the
`lift` lines of 5d's legs with `acted=1`; `read press_back_differs`, the `click` lines with `edge=down` of 5d's legs whose `back300`
is a tile other than their `at_press` (where `back300` is `none` it differs from nothing); `read cam_acted`, the `lift` lines with
`acted=1` and `cam=1` together with the `click` lines counted by `press_back_differs` that have `cam=1` (the lines on which the camera
moved within the window of a take-back that decided or would have decided); `read lift_parts_pick`, the `lift` lines of 5d's legs
whose `after_click` names a click that picked a tile (the `click` line with that `n` and `edge=down` has a `picked` other than `none`) and
whose `left` is another tile than that `picked`, but leaving out a lift of `free` whose `after_click` names a click that stands before the leg's `show` line with `sheet=full` while the lift stands after that line, since the script cleared that click's pick at the change of sheet, so that no pick of it was left for the lift to part from; and `read letgo_<cause>`, for each cause that stands on a `pad` line with `on=0` in the
session of 5d, the count of those lines of that cause, whatever their `at`. `read tap_call_us_max` and the other `read` lines of 5b
and 5c are still printed as they were.

**`read taps_off` is printed once for each session that can hold a `taps-off` line.** Both a session of round 5c and a session of
round 5d can, since the taps are made in both, so one `read taps_off <none, slow or not_felt>` line is printed for each of them that is
given, its value worked out from that session's own `taps-off` line alone (`none` where it holds none), and the line of the session of
5c comes first, the order of the rounds. A session of 5a or of 5b is given no line, since neither makes a tap. Where a session of 5c
and one of 5d are both given the command prints two lines, and where one of them is given, one. A scripted run of `all` is one
session and prints the line once, its value that of the one session's `taps-off` line, `none` where it holds none.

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
of it is at 1000 ms. The legs of round 5c that statements 13 and 18 read (`named-rings-1`, `named-rings-2`,
`named-taps`, `taps-free` and `taps-held`) and the legs of round 5d that statements 19 and 21 read (`free`, `click-mid-1`, `click-mid-2`,
`click-full`, and for 21's figures beside the rule `marks`, `click-tempt`, `click-12` and `click-48`) are present by their `leg` line alone, as the legs they read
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
to `s005.json`, `s009.json`, `s011.json` to `s016.json`, `s018.json`, `s019.json` and `s021.json`; statements 17, 20 and 22 are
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

**A scripted session** (`scripted=1`, a run of `round=both` or `round=all`; `all` is the four rounds) gives no result file at all and has no
owner's part: it runs no owner's leg but `owner-read`, which it plays by presses that write the `set`
lines and the `open` lines (plan section 9: each of the three values of the reading one step up and back, Q twice, R once,
then Return), and it writes no answer and does not sleep; of round 5b
it runs the short legs of the plan's section 8, which the table under "The legs" gives. The command prints the numbers of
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

### Statement 18: a tap made with the pad held moves no touch it is made under

Round 5c's, reworded in round 5d (the plan's L3, way (c), the lead's decision D3). Round 5c's rule asked as well that a
tap be felt through a finger at rest, and that half failed (3 of 6 taps matched by a press where 5 were asked: session
`2026-12-21T11-58-18Z`, commit `10816db`). It is no part of the rule now: the finding is kept in the statement's words,
in the fixed sentence of the note below and in the numbers, and nothing of the design rests on it (Q127). What
stays is the movement half, on the bounds that were set before that sitting. Needs the leg `taps-held` (the last not cut
short), at least six `tap` lines of it with `made=1`, `held=1` and `touches` of at least 1 (**the six** are the first six of
them, by their place in the leg), and the session's `pad.jsonl` with a `device` line; the parts are named `taps-held`,
`taps` and `pad.jsonl`, in that order. **The answer `felt_held` is no part of it**: a session without it still gives the
result. `pad.jsonl` is named where the folder holds no such file or the file holds no `device` line (`s018 no result
pad.jsonl (the session of round 5c has no pad.jsonl, or it has no device line)`).

**A tap's press**, **a stray**, **the lines read from `pad.jsonl`**, **a touch's movement in a window**, **the window after a
tap** and **the window before** are as round 5c's form has them (they are the definitions that stood in this
section before the rewording, and they stand unchanged): a tap's press is the first `press` line of the leg whose `at`
is after the tap's `rx` and at most 1,500 ms after it (`rx < at <= rx + 1500`), looked for over every `tap` line of the
leg with `made=1`; a stray is a `press` line of the leg that is the press of no such tap; the lines read from
`pad.jsonl` are its `touch`, `click`, `pressure` and `tap` lines whose `tag` is `taps-held`, by their `t`, and its one `device`
line; a touch's movement in a window is the greatest distance in millimetres from its place as the window begins to where
any of its `touch` lines within the window puts it, its place as the window begins being where the last `touch` line of the
same `stroke` before the window put it or, where the leg has none, where its first `touch` line within the window puts it,
and a window in which no touch has a line has no movement; the window after a tap runs from its `rx` to 100 ms after it
and the window before from 700 ms before to 600 ms before it, each closed at both ends.

Numbers, the rule's: `taps` (6), `clicks_near` (the count of `click` lines of the leg that fall in a window after any of the six),
`moved_after` (the count of the six after which a touch moved more than 0.25 mm in the window after) and `moved_before` (the
count of the six windows before in which a touch moved more than 0.25 mm). Beside the rule, and whatever the verdict (so
that the failed half's figures stand beside it): `matched` (of the six, the count that have a press), `strays` (over the leg),
`felt_held` (the answer, **0 where the session has none**), `free_taps`, `free_matched`, `free_strays`, `felt_free`,
`match_median_ms`, `match_max_ms`, `move_after_max_mm`, `move_before_max_mm`, `pressure_after`, `pressure_before` and
`call_us_max`, each as 5c's form has it. The set of the result's numbers is the one 5c's was.

It **holds** where `clicks_near` is 0 and `moved_after` is at most `moved_before` plus 1; it **fails** otherwise. It does not
read `matched`, `strays`, `felt_held` or `felt_free`: a session in which only 3 of the 6 taps are matched, or in which the
owner answered that nothing was felt, still holds. A session with no such leg, or whose leg has fewer than six such taps,
gives no result, and so does one whose folder holds no `pad.jsonl` or whose `pad.jsonl` holds no `device` line. **The note**
of every result written for 18, whatever sessions are given and whatever the verdict, is this sentence and nothing else:

> Round 5c's trial of whether a tap made with the pad held is felt through a finger at rest matched 3 of 6 taps where 5 were asked, and failed (session 2026-12-21T11-58-18Z, commit 10816db); the design does not rest on it.

(The sentence is fixed in `reckon.py`, as statement 15's sentence on round 5b's run is.) In a scripted run the command prints
`taps`, `matched`, `strays`, `free_taps`, `free_matched`, `free_strays`, `match_median_ms`, `match_max_ms` and `call_us_max`
from `session.log`, and the numbers that need `pad.jsonl` only where its `device` line is there, as before.

**A slow call** (the plan of round 5c, "Where a tap call takes too long"; unchanged). The session that a slow call in `taps-free` leaves
has no `taps-held`: statement 18 gives no result, naming `taps-held`. One in `taps-held` leaves the leg with the taps made until the
call: statement 18 is worked as its rule says, which gives no result naming `taps` where fewer than six taps were made with the pad
held and a touch down. Statements 13 and 15 read their own legs, which a slow line does not touch, and give the verdict that those
legs give.

Statement 18 draws on the session of round 5c alone, and its commit is 5c's.

### Statement 19: the taps as kept

Round 5d's, reworded (round 5c's leg `owner-taps` was used on one sheet and gave no result, and the owner kept form 3 at 60 ms
for every word, Q127). Draws on the session of round 5d alone. Needs the leg `free` (the last not cut short; present by its
`leg` line alone, as the legs of round 5c that statements 13, 18 and 19 read were) and, in this order, the parts named
`free`, `taps`, `sheets`, `kept-taps`, `kept-fast`, `tap_late` and `tap_too_many`:

- `free` is lacking where the leg is not in the session, or every standing of it was cut short.
- `taps` is lacking where a `taps` line of the leg says a `form` other than 3, a `gap_ms` other than 60 or `stops` other than 0.
- `sheets` is lacking where the leg's `pass` lines do not stand on both `sheet=mid` and `sheet=full`. The leg's two halves are told
  apart by the `sheet` of its `pass` lines: **a tap of a sheet** is a `tap` line of the leg with `cause=tile` and `made=1` whose
  `seq` is the `seq` of a `pass` line of that sheet.
- `kept-taps` is lacking where either sheet has fewer than twenty taps.
- `kept-fast` is lacking where either sheet has no `pass` line with `why=gap` (a second tile came within `gap_ms` of a tap).
- `tap_late` and `tap_too_many` are the answers of part 4, each lacking where the session has none.

It **fails**, first and whatever else is lacking, where a `taps-off` line with `why=slow` stands anywhere in the session (a call
to make a tap then took more than 50 ms and no tap was made after it), or where `tap_late` or `tap_too_many` is 1, each as soon
as the session holds that answer: with or without the leg `free`, and with or without the other parts. Otherwise a session with a
part lacking gives no result, naming the first lacking part in the order above; and otherwise it **holds**, since both answers
are 0 and each sheet has its twenty taps and a `why=gap` passing.

Numbers. Where the leg is there, all of these, whatever the verdict (each sheet is `mid` or `full`, written `<S>`):
`<S>_secs` (the seconds of the half with the pad held, from the leg's `show` lines: `mid_secs` is the `at` of the `show` line of
`full` less the `at` of the `show` line of `mid`, and `full_secs` the `at` of the leg's last `frame` line less the `at` of the
`show` line of `full`, each over 1,000, and 0 where the line it needs is not there); `<S>_passes` (the leg's `pass` lines of the
sheet); `<S>_taps` (the taps of the sheet); `<S>_why_tapped`, `<S>_why_off`, `<S>_why_frame` and `<S>_why_gap` (the leg's
`pass` lines of the sheet with that `why`); `late_median_ms` and `late_max_ms` (over the leg's `tap` lines whose `late_ms` is a number,
0 where none); `call_us_max` (over all the `tap` lines of the leg, 0 where none); `passings_back` (the count of `pass` lines whose
`tile` is the `from` of the `pass` line before them in the leg, where the line before them asked for a tap (`seq` a number) and
their `touch_at` is at most 100 ms after its `touch_at`); `over_20_share_taps` and `over_20_share_free` (the share of the leg's
`frame` lines with `ms` over 20 among those with `taps` of 1 or more, and among those with none, each 0 where there are none);
`wrong_lines` (the leg's `wrong` lines); and `taps_off_slow` (1 where a `taps-off` line with `why=slow` stands anywhere in
the session, else 0). Each of `tap_late`, `tap_too_many`, `line_jumped` and `click_wrong` is a number of the result only where the
session holds that answer. Where the leg is not there (a `fails` without it), the numbers are `taps_off_slow` and each of the four
answers the session holds. In a scripted run the command prints every number above that needs no answer, which is every number but the
four answers.

**A scripted run is not held to the owner's counts and answers.** It makes no tap, so no sheet has its twenty taps made or a passing
the owner crossed fast, and it has no answer. So in a scripted run statement 19 names none of the parts `kept-taps`, `kept-fast`,
`tap_late` and `tap_too_many`, and prints its numbers wherever its leg `free` stands with the `taps` and `sheets` parts there. Where the
leg of 5d that it needs is missing (a scripted run made before round 5d has none, or one whose `free` was left out), it names that leg
alone: `s019 no result free (...)`, once, and no other part.

**A slow call.** The session that a slow call leaves is one the harness can write (the plan's "Where a tap call takes too long"): the
line `taps-off why=slow` stands in the leg in which the call came; the leg goes on with no tap, and every part still to come that
needs a tap is left out. A `free` that followed has each sheet short of twenty, and 19 still **fails**, with the numbers above. A
`taps-off` line in the session of round 5c does not touch statement 19, which reads the session of round 5d alone; `read taps_off`
still reads it from the session of 5c and from that of 5d, each on its own line.

### Statement 21: a click made for a named tile comes in under 3 s at the median

Round 5d's, new. Draws on the session of round 5d alone, with round 5c's heavier-ring figures beside it where a session of 5c is
given. Needs the legs `click-mid-1`, `click-mid-2` and `click-full`, each the last of its name not cut short (present by its `leg`
line alone), and, in this order, the parts named `click-mid-1`, `click-mid-2`, `click-full`, `choices`, `taps` and `rule`:

- a leg part is lacking where the leg is not there or every standing of it was cut short;
- `choices` is lacking where a leg has not twenty `choice` lines;
- `taps` is lacking where a `choice` line of the three legs has a `taps` other than 3;
- `rule` is lacking where the `click` line with `edge=down` that a `choice` line names by `click_n` (its `n`) has a `rule` other
  than `at_press`, since those choices were not made as the rule says. It is lacking too where a `choice` line of the three legs
  names by `click_n` no `click` line with `edge=down` among the lines of its own leg (the `click` lines from its `leg` line to the
  next, so a click of another leg, which the number may name since the numbers run through the session, does not stand for it, nor does a number that only a `click` line with `edge=up` carries), or says
  `click_n=none`: the rule that the pick came by cannot be read, so the choice cannot be taken as made by the rule.

**The choices** are the `choice` lines of the three legs, sixty of them. A choice is **right** where its `right` is 1 (its `selected`
is its `target`); a choice whose click picked nothing (the `click` line's `why` is not `none`: `fingers`, `no_record` or `no_touch`)
has `selected=none` and is not right. **Timed** are the choices that were not made with two fingers down, that is, whose `click` line
has not `why=fingers`; a choice with `why=no_record` or `why=no_touch` is timed, right or wrong, and its `time_ms` counts. The
**median** is of the `time_ms` of the timed choices, the mean of the two in the middle for an even count (statement 13's convention,
over the choices that end by their press), 0 where there is none.

Numbers, the rule's: `choices` (the count of the sixty), `right`, `timed` and `median_ms`. Beside the rule:

- for each of the three legs, `click_mid_1_`, `click_mid_2_` and `click_full_` followed by `choices`, `right`, `timed` and
  `median_ms`;
- how many of the sixty each **candidate** would have got right, `cand_at_press`, `cand_at_release`, `cand_back300`,
  `cand_back150`, `cand_back100`, `cand_longest` and `cand_raw`: the choice's `click` line's `at_press`, `back300`, `back150`,
  `back100`, `longest` and `raw` equal to the `target`, and for `cand_at_release` the `at_release` of the `click` line with
  `edge=up` and the same `n` (none where that up never came). A candidate that gives no tile (`none`) counts as not right, as every
  candidate does on a click made of a tap, whose fields are all `none`; the candidates are read from the `click` lines whatever the
  `why`; `choices_tap` (the choices whose click has `how=tap`) and `choices_no_up` (those whose click has no `edge=up` line);
- what the candidate `slip` ("The candidate `slip`", below) would have picked: `cand_slip`, how many of the sixty it gets right (its
  tile equal to the `target`); `slip_press_choices`, of the choices of the legs `marks`, `click-mid-1`, `click-mid-2`, `click-tempt`,
  `click-full`, `click-12` and `click-48` (each the last not cut short, where present), those whose click was made by a press (`how` is
  `press` or `unknown`); `slip_press_right`, how many of those it gets right; and, where the leg `free` is present (the last not cut
  short), `slip_free_changed`, of its `click` lines with `edge=down`, `how` `press` or `unknown` and `why=none`, the count whose
  candidate is not the line's `picked` (a press whose `why` is not `none` picks nothing under either rule and is not counted);
- `back_differs` (the choices whose `choice` line says `back_differs=1`), `back_differs_press_right` (of those, the count whose
  `at_press` is the target) and `back_differs_back_right` (of those, the count whose `back300` is the target);
- `lifted` (the choices after which the finger lifted before it clicked again: those for which a `lift` line has `after_click`
  equal to the choice's `click_n`, whenever the lift came, and not read from the `choice` line's `lift_*` fields), and
  `lifted_right` (of those, the count whose lift's `left` is the target);
- `nothing_fingers`, `nothing_no_record` and `nothing_no_touch` (the choices whose click has that `why`);
- `look_median_ms` (the median of `first_at` less `shown_at` over the sixty choices whose `first_at` is not `none`, on the decimals
  as written, 0 where there is none), `look_none` (the count whose `first_at` is `none`) and `press_median_ms` (the median of
  `time_ms` over all sixty, including those made with two fingers);
- where the leg is present (the last not cut short): for `click-tempt`, `click-12` and `click-48` the numbers `click_tempt_`, `click_12_`
  and `click_48_` followed by `choices`, `right` and `median_ms` (the median over the timed choices of the leg), and for
  `click-tempt` by the `tempt` of the choices, `tempt_edge_` and `tempt_touching_` followed by the same three; for `marks`, for each
  `mark` of its choices (`plate` and `ring`), `marks_<mark>_choices`, `marks_<mark>_right`, `marks_<mark>_median_ms` and
  `marks_<mark>_value_median` (the median of the `value` of the `target` lines of that mark, over those with a number, 0 where none);
  the absence of one of these legs is no part missing and they are in no rule;
- `mark_seen` and `mark_kept` (the answers, where the session has them);
- `clicks_press`, `clicks_tap` and `clicks_unknown` (the `click` lines with `edge=down` of round 5d's legs, that is, with a `leg`
  other than `none`, by their `how`);
- where a session of round 5c is given: `c_heavy_choices`, `c_heavy_right` and `c_heavy_median_ms`, which are 5c's statement 13
  figures `heavy_choices`, `heavy_right` and `heavy_median_ms` of that session (choosing by lift).

It **holds** where `median_ms` is under 3000 (strictly) and at least one choice is timed; it **fails** where those parts are there and
it is not so. Where no choice is timed there is no median, and the statement fails. `right` and `choices` are numbers only, which
no rule holds. Round 5d asked as well that at least 57 of the sixty be right, and that half failed (statement 21's words), so its
note says, first and whatever sessions are given and whatever the verdict: "Round 5d asked as well that at least 57 of the sixty choices pick the named tile, and 54 did: that half failed (session 2026-12-22T19-36-44Z, commit d4022b4), and the design was changed on it (file 08 section 4.8)." Where a
session of 5c is given, the note says after it "Round 5c's figures beside it come from {stamp} on {commit}." with the 5c session's stamp and
commit. In a scripted run the command prints every number above as far as its lines give it.

**The candidate `slip`** is the rule the owner adopted after the sitting, replayed on the choices: a press forgives a slip (file 08
section 4.8). It reads two kinds of line, the choice's `click` line with `edge=down`, `c`, and the `pass` lines of the same standing of
its leg. The `click` line alone says when the line last changed within the touch (`since_ms`) and what it stands on (`at_press`), but
not the tile the line came from nor how long it had stood there; the `pass` line of that change says both, in `from` and `stood`. It
needs no `select` line and no `pad.jsonl`, and rebuilds no history. The steps, on the decimals as written:

1. No `c`: no tile.
2. `c`'s `how` is neither `press` nor `unknown` (a tap-to-click): no tile.
3. `X` is `c`'s `at_press` (`none` is no tile). Where its `since_ms` is no number, or is 100 or more: **`X`**.
4. `C` is `c`'s `down_at` less its `since_ms`, both on the application's clock. The line read is the last `pass` line of the leg with
   `tile=X` whose `touch_at` differs from `C` by 0.005 at most. Where there is none: **`X`**.
5. Where that line's `by` is not `move`, or its `from` is `none`, or its `stood` is no number or is under 100: **`X`**.
6. Otherwise: **its `from`**.

`stood` is the right figure because it is the stay within the touch. The page keeps one time, at which it sets the line's last change:
it sets it at every change of the line by a `down` or a `move`, and also at every touch's `down`, whether or not the down changed the
line. The `stood` of a pass made by a move is the change's time less that one, so it is the time since the later of "the line came onto
`from`" and "this touch came down": how long the line had stood on `from` within the touch, the time the finger spent over paper
(when the line kept its tile) counted. So the look back never crosses the beginning of a touch, a second finger's cancel (the next
down sets the time anew) or a change the script made (the line is put on nothing, so the next change says `from=none`). The candidate
is read whatever the click's `why`, as the other candidates are.

**A scripted run is not held to the owner's counts.** Its legs of 5d have two choices each, not twenty, so in a scripted run statement 21
does not name `choices`, and prints its numbers. Where a leg of 5d that it needs is missing, it names that leg alone, the first in the
order of the statement (`s021 no result click-mid-1 (...)` for a run with none), once, and no other part.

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
nothing in `pad.jsonl` changes for it. Round 5d gives the `click` kind more fields, adds the `quicklook` kind and makes `part` the
number of 5d's part (below, "`pad.jsonl`, and the channel (round 5d)"). A scripted run starts no watcher
and makes no call on the cursor, so its file has no `cursor` line, and its `touch`, `scroll` and `magnify`
lines are the played ones.

## What a scripted run must show (the tests of statements 17, 20 and 22 read it)

`f6-harness --scripted --into DIR`, with `F6_CURSOR_TRAP=1` set, ends with status 0 (never 87) within
420 seconds and the seconds its `again` lines allow, 180 at the most, and its last line on standard output is the session's folder under `DIR`. That folder's
`session.log` has `round=all` in its `session` line; a `panel` line for each panel of the four rounds (the
test counts at least 18 and looks for one before each of 5b's, 5c's and 5d's first legs, and before each leg of 5d, the titles being the builder's);
frames in every leg that a scripted run makes, which are the legs of 5a but `owner-far`, `owner-most`,
`owner-steady`, `owner-marks` and `wake`, those of 5b but `owner-named-12`, and every leg of 5c and of 5d (the leg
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
with `made=0` and `why=no_pad`. The parts of 5d are played too: `clicking` and `clicking_bt` on the session's one `trackpad` line; in
`marks` two `target` and two `choice` lines (`how=click`), one with each `mark`; in each of `click-mid-1`, `click-mid-2`, `click-tempt`
and `click-full` two `target` and two `choice` lines (those of `click-tempt` one `tempt=edge` and one `tempt=touching`), and one in each of
`click-12` and `click-48`; in `free` a `show` line of each sheet and the `click`, `pick`, `lift`, `mark` and `wrong` lines of its
played path; and `played` lines of `events`, `touches`, `key` and `clicks`. `pad.jsonl` holds played `pressure` and `click` lines too.
`reckon.py` given that folder prints a number for each of statements 13, 14, 15, 18, 19 and 21, the numbers of 1, 2 and 9 drawn from the legs of rounds 5a and 5b, and every number that a scripted run of
5a gives, and writes no file. Beside `session.log` the folder holds `pad.jsonl`, with at least one `touch` line and
one `scroll` line (the played ones, the scroll with its `precise` field) and no `cursor` line. Statement 20's test
holds the lines of `owner-taps` to the plan's rule of a tap (its claims are in the test's own file), and statement 22's holds the
lines of 5d's legs to the rules of "Round 5d's rules" ("What statements 17 and 22 hold the scripted run of round 5d to", below). The `atlas` line of the run says `height=0.8`, and the counts of statement 3's
`atlas` line follow it (`cell=92 glyph_px=76.8 pages=3`).

A scripted run's window stands aside (the next section), and so its log has one `window` line with `placed=aside`, which says that its
window stood aside (`seen_width` and `seen_height` of 26 or less, the corner asked for being 24 and 2 points allowed for rounding, `level=floating`, `focusable=0`), and no `window` line with
`placed=moved`. A leg that a `page-hidden` line fell within is run again, at most twice more (the `again` line, below), since a page
that was hidden for a moment has frames that paused and timings that are not sound. No `page-hidden` line that names a leg stands
in that leg's last try; where one does, the run fails and is made again. The test's run is started with
`F6_HIDE_IN=click-mid-2:600` (below). It has a `stray` line just before `done`, whose `keys` is 0. A scripted run ends with one of
these statuses: 0, where it went through every part and wrote `done`; 3, where its own clock ended it, at 420 seconds and the time allowed to its repeats; 4, where its
window could not be kept aside, so that it ended rather than cover the screen (the next section), with no `done` line; and 87, where
the cursor's guard ended it, which never happens in a run that is right.
Where the run's clock ends it (status 3), the clock asks the application to end, and the process ends by itself, with status 3, no later
than five seconds after the clock goes off (the thread that ends it is started before the clock says or asks anything), even if the application's main thread does not answer, and it writes nothing as it does so. This
holds while the main thread has not begun its own end: once the application's loop has returned and the main thread is ending the run in the ordinary way, nothing watches that end. It holds in a scripted run
alone, and a sitting's end is as it was. A scripted run holds no pointer, so nothing is left to give back when it ends so.

### The window of a scripted run stands aside

This holds for a scripted run (`--scripted`, `round=all`) alone, so that an agent's run goes on while the owner works at the machine.
In a sitting (`--sitting` with any word) none of it holds: the window is as it was, built visible and focused, centred or full
screen, with its menu and its keys, and writes none of the four lines at the end of "The lines of a scripted run alone".

- **The window is never activated and takes no key.** The application does not become the active application when the run starts,
  and the window can never become the key window or the main window, whatever is clicked. So no key of the person at the machine is
  sent to it.
- **No Dock icon and no menu.** The application has no icon in the Dock and no menu bar of its own, so that no key of the menu
  (quit, hide, close, minimise) acts on it.
- **The window floats on every desktop.** Its level is the floating level. It stands on every Space and over full-screen
  applications, is left out of the cycle of windows and of Mission Control's rearranging, is not hidden by "Hide Others", and cannot
  be moved or resized by the person.
- **The window has no title bar** and no border, since the system brings a titled window back onto the screen and leaves a
  borderless one where it is put. It is built unresizable (`.resizable(false)` on the builder, in the scripted branch alone), since a borderless window of this toolkit keeps an edge that can be dragged unless it is built so.
- **The window keeps the inner size it had**, which is the page's size, so that the stage is the same as before (the `screen` line's
  `shown_width` and `shown_height`, the stage's width and height are unchanged). With no title bar the window's frame and its inner
  area are the same size, and so a scripted run's `frame_width` and `frame_height` on the `screen` line are 0.
- **A placing is tried unseen.** The window is transparent (alpha 0) from before it is first ordered in, and it is made opaque
  (alpha 1) only once its frame, read back, has a `seen` (defined below) of no more than 26 points on each side. The order the run is
  held to is: made transparent; ordered in and placed (the form does not say whether the move to the corner comes before the
  ordering in or after it, and the `window placed=aside` line says that the placing held); the frame read back; and, only where the
  read-back is within the bound, shown. Where the read-back is over the bound the window is hidden while it is still transparent, so
  that a refused window is never seen.
- **Only a corner of it is placed on the screen.** Its upper right corner, which with no title bar is the page's own upper right corner, a square of 24 by 24 points (the corner), lies at the lower left
  corner of the main screen's working area (the screen less the menu bar and the Dock), and the rest of the window lies off the
  working area, to the left and below. The part of the window that is seen is `seen`, which is defined here and nowhere else: on the main
  screen, the part of the window's frame that lies on that screen's working area (the screen less the menu bar and the Dock); on any
  other attached screen, the part that lies on that screen's whole frame; `seen` is the largest of these parts, its width and its
  height in points. With the Dock shown at the bottom or the left of the main screen, the corner stands at the lower left of the
  working area, and the part of the window that lies in the Dock's band is 24 points one way and as long as the Dock is thick the other way (for example 24 by 45 below the square, or
  64 by 24 beside it). The window floats above ordinary windows but below the Dock, and the Dock draws only as long as its icons, so that strip shows wherever the Dock's own tile does not
  cover it. `seen` does not count it, and so the bound of 26 does not bound it. With the Dock hidden, the working area is the whole screen and the square is all there is. A frame brought back onto the main screen is still caught, since the working area is nearly all of it. It is reckoned when the window is placed, again whenever the window's
  frame changes, and again whenever the screens change (one is joined, removed or moved). 
  A run does not start its page, and refuses to go on, where `seen_width` or `seen_height` is over 26 (the corner and 2 points for the rounding of a frame to
  whole pixels): it hides the window, says so on the terminal, writes a `window` line with `placed=moved` and the frame found, and ends
  with status 4, without a `done` line. A window that the system moves or resizes after it was placed writes a `window` line with
  `placed=moved` where its frame differs from the last one written, and is hidden and ends the run with status 4 where `seen` is
  then over 26; the run never moves it back. After the placing, a frame that came to lie in the Dock's band alone would have a `seen` of 0 by 0 and would not be refused.
- **The page drops the input of the person at the machine and counts it.** Every key, scroll, pinch, click and context menu that
  comes to the page from a person, and not from the script, is stopped before the page acts on it. The script's own keys and events
  are not stopped. The counts are written in the `stray` line.
- **The page says when it is hidden.** Where the web view stops showing the page (the display sleeps or the screen is locked, or the
  window is wholly covered after all), the page writes a `page-hidden` line at once and sends it, without waiting for a frame, so
  that it stands in the log even in a run that then stalls; when it is shown again it writes a `page-shown` line in the same way. A leg that a `page-hidden` line fell within is run again as
  it ends ("`again`", in "The lines of a scripted run alone").

### The played path of a scripted run in round 5d

**What the scripted run must exercise**, in round 5d's part of one session of `round=all`, under `F6_CURSOR_TRAP=1`. The terms used: a "slide and click" is a played touch put down three tiles to the left of the target, moved to its centre in three steps 100 ms apart, resting 400 ms, then a played click down with its pressure, its up 110 ms later, and the touch's up 35 ms after that. Every played click down has its pressure but the tap-to-click of `click-mid-2` and the last click of `free`. "Past an edge by d" means to a point d mm outside a block, across a side that it shares with a neighbour. Where a path below rests "by a side", it rests at a point 0.5 mm inside that shared side, so that its path to the side and past it is 0.55 mm, under 1.5, whatever the length of the word.

- **`marks`:** P then R, each found by a slide and click, with the eight readings.
- **`click-mid-1`:** the first target by a slide and click. The second is made where the take-back from the press parts from the rule in force. The touch rests 400 ms on the target by its side shared with a neighbour, moves in three steps over 150 ms to 0.05 mm past that side into the neighbour, and clicks 100 ms later. Its `at_press` is the neighbour and its `back300` the target. Under `at_press`, in force here, it picks the neighbour, and the choice is wrong. The lift after it acts and leaves the line on the target, so the pick and the line part after the lift, as the owner may see them part.
- **`click-mid-2`:** two targets, two clicks.
  1. The first target, from its showing: a slide as in a slide and click, but at the 300th ms of its rest a second played touch is put down 2 tiles away, and the click comes 100 ms after it. The second touch cancels the first by the pen's rule. The click has `how=press`, `fingers=2` and `why=fingers`, and is the first choice, which picks nothing. Both touches lift 35 ms after the click's up.
  2. The second target is shown 500 ms after that click. 600 ms after its showing, a played touch of 48 ms is put down on its centre. 8 ms after that touch's up comes a click without pressure, with its up 14 ms later. With no touch live and no pressure, it has `how=tap`, its `lift_n` names the short touch's lift, whose `up_at` is 8 ms before the click's `down_at`, and it picks the target, as the second choice.
- **`click-tempt`:** played under the value of `CLICK_RULE` that the other legs are not played under, `back300` while `CLICK_RULE` is `at_press`, so that the scripted run plays clicks under each value (section 2). An `edge` target by a slide and click: both rules pick it. Then a `touching` target, next to the tile the line was left on. A touch goes down on that tile by the side it shares with the target, rests 400 ms, moves over 200 ms to 0.05 mm inside the target's block, and clicks 50 ms later. Its `at_press` is the target and its `back300` the first tile. Under `back300` the take-back acts, picks the first tile, and the choice is wrong. This puts the take-back's known danger in the log, under the rule that would carry it.
- **`click-full`, `click-12` and `click-48`:** each target by a slide and click.
- **`free`:** in a scripted run its halves are 10 s and 5 s. The page's script finds, near the stage's centre on `mid`, tiles A and B in one row with paper between them, and a tile N that shares a side with A. A's plate is filled with a scale value and B's is not, so that the picks of steps 6 and 13, made under the blue plate, try it on both: each says `drawn=plate`. Each point is reckoned at the camera of its time. Then, from the leg's first frame:
  1. a `down` on A, at 500 ms;
  2. moves onto the paper, at 800 ms;
  3. back onto A, at 1,100 ms: no `select` line and no `pass` line;
  4. onto the paper, at 1,400 ms;
  5. onto B, at 1,700 ms: `select` and `pass`;
  6. a click at 2,100 ms (`select`), and its up at 2,210 ms;
  7. at 2,500 ms, a click on B held while the touch moves over 300 ms to A (`keep`), with its up at 2,900 ms (`slid_mm` more than 1, `at_release` A);
  8. the touch's up at 2,950 ms;
  9. a new touch put down on the paper at 3,300 ms (the line on nothing), clicked at 3,700 ms (`clear`), with the click's up at 3,810 ms and the touch's at 3,900 ms;
  10. a touch on A by its side shared with N at 4,200 ms, that rests until 4,600 ms, moves over 150 ms to 0.05 mm past that side into N, and lifts at 4,850 ms: the take-back acts;
  11. the same from 5,200 ms with a depth of 0.5 mm, lifting at 5,850 ms: it does not act;
  12. a touch put down on A at 6,200 ms, the key `=` at 6,550 ms while it rests, and its lift at 6,700 ms: its `lift` line has `cam=1`;
  13. a touch put down on A at 7,000 ms, clicked at 7,500 ms (`select`), with the click's up 110 ms later;
  14. the key W at 7,700 ms, while that touch is still down (a `wrong` line with `after=click`), then the touch's up at 7,900 ms, and then the key M at 8,100 ms (a `mark` line);
  15. a touch put down on B at 9,600 ms that stays down across the change of sheet at 10,000 ms, with three presses: the first held across the change, the second made while the touch has not moved since it, the third after it has moved onto `full`. The touch's `down` puts the line on B (`select … by=down` and its `pass`, as in step 1). The pick in force is A's, made at step 13: the keys W and M of step 14 change no pick.
     1. At 9,800 ms, with the touch resting on B (200 ms old: a young touch), a click down with its pressure: the press held across the change. Its up is not played until after the change (below). The down writes:
        - `click n=N+4 leg=free edge=down … how=press fingers=1 pressure_ms=0 early=0 before=A at_press=B raw=B earlier=B young=1 path_mm=0 depth_mm=0 since_ms=200 cam=0 rule=at_press back300=B back150=B back100=B longest=B lift_n=none picked=B effect=move why=none p=<the size after step 12's key =>`, where N is the number of the first click of `free` (step 6), so that the held press is the fifth click of the leg. `young=1` because the touch has no sample 300 ms before the press and its window is cut to its first sample, and so `earlier`, `path_mm` 0 and `depth_mm` 0 (the only sample lies inside B's block). `back300` is `at_press` since `earlier` is not another tile. `since_ms` is the press's time less the `down`'s, about 200, since the `down` changed the line from A to B. `longest` is read over the touch's record alone, where the line stood on B throughout. The test holds none of `since_ms`, `longest` and `p` to a value;
        - directly after it, `pick … leg=free what=tile tile=B by=click click_n=N+4 drawn=ring plate=<B's plate, not filled> p=<the same>`: the mark in force after step 14's M is `ring`;
        - no `tap` line, no `family` line and no `select` line (a click asks for no tap, lights no family and does not move the line). `pad.jsonl` holds a `pressure` line and a `click` line with `edge=down` at the same `t`.
     2. At 10,000 ms the page changes the sheet. It clears the line and the pick with, in this order, `select … leg=free what=none tile=none by=script` (B to nothing), `pick … leg=free what=none tile=none by=script click_n=none drawn=none plate=none` (B to nothing), and then `show sheet=full at=10000.0 p=6.125`. It forgets the down in hand (item 8 of the pick) and the last lift (item 7), and empties the touch's record, keeping the touch in hand. These last write no line.
     3. At 10,100 ms the up of the press of part 1 (100 ms after the change, 50 ms before the next click's down). It writes no line in `session.log`: no `click … edge=up` line of number N+4 stands anywhere in the log, and no `lift` line comes of it, as the touch has not lifted. `pad.jsonl` holds its `click` line with `edge=up` (and `stage_max` 1). The test reads the pad's `click` lines, and the up lies after the down of part 1 and before the down of part 4.
     4. At 10,150 ms a click down with its pressure while the touch has not moved since the change, with its up 110 ms later (10,260 ms): `click n=N+5 … how=press fingers=1 pressure_ms=0 before=none at_press=none raw=none earlier=none young=1 path_mm=0 depth_mm=none since_ms=none cam=0 back300=none back150=none back100=none longest=none lift_n=none picked=none effect=none why=no_record`, with its up line. It is the sixth click of the leg. It is made at 10,150 ms, since a press cannot begin while another is down, and the up of part 3 lies before it.
     5. At 10,300 ms the touch moves onto a tile of `full` (a `select` line with `by=move`, and its `pass`).
     6. At 10,700 ms a click without pressure while the touch is down (`click n=N+6 … how=unknown`, reckoned as a press, `before=none`, `effect=select`), with its up 110 ms later. Its `pressure_ms` is the time since the pressure of part 4, a number. It is the seventh click of the leg, and it is the last.
     7. The touch then crosses two more tiles and lifts at 11,500 ms: its `lift` line says `after_click=N+6`.

     What the script clears at the change is B's line and pick; A's pick stood until the press of part 1 moved it to B. The later clicks of the step are numbered N+5 and N+6, and the lift's `after_click` is N+6. The no-record click has `before=none`, since the pick was cleared at the change, and the click at 10,700 ms has `before=none` and `effect=select`. The step tries a touch across the change, the script's clearing before the `show` line, the click that finds no record, the move onto `full`, and a click with no pressure. The played path holds seven click downs in `free` and six click ups in `session.log`, since the held press's up writes none; its click downs in round 5d's legs number 19, and the click ups in `session.log` 18.

  The leg ends at 15,000 ms.
- **The questions** are passed by keys chosen so that both marks are drawn: `mark_seen` by P, so that P is the pick's mark in parts 2 and 3 until M, and `mark_kept` by R. Every Y/N question is passed by N.

### What statements 17 and 22 hold the scripted run of round 5d to

Statement 22's test reads the scripted run that statement 17's test makes (one run, made once), and works every verdict out
from the line's own fields, as statement 20's does, and holds the fields to the played path below. Statement 17's test holds the
parts of 5d to be played (its list is in "What a scripted run must show"). The claims of 22, each a test of its own:

- No `select` line of round 5d's legs has `by=move` and `what=none`. The played move back from paper onto the tile it left (steps
  2 to 3 of `free`'s path) writes no `select` line and no `pass` line; the move from paper onto the other tile (steps 4 to 5) writes
  both, the `pass` line directly after its `select` line. Each `select` line with `by=down` or `by=move` and `what=tile` in a leg of
  5d is followed directly by its `pass` line with the same `tile`, and no other `select` line is.
- Each `lift` line's `acted` and `left` are what the take-back gives from the line's own `under`, `earlier`, `path_mm` and
  `depth_mm`: `acted=1` where `earlier` is a tile other than `under`, `path_mm` is under 1.5 and `depth_mm` is a number under 0.2
  (`depth_mm=none` where `earlier` is `none`: it does not act), and `left` is `earlier` where it acted and `under` otherwise. The
  played lift made to act (step 10 of `free`) has `acted=1` and the one made not to (step 11) has `acted=0`. The lift after the sheet was
  brought nearer (step 12) has `cam=1`, and every other played lift of 5d's legs has `cam=0`. A `select` line with `by=lift`, whose
  `tile` is the `left` of the `lift` line before it, stands directly after each `lift` line with `acted=1`, and after no other line.
- Each `click` line with `edge=down` of 5d's legs names a `rule`, `at_press` or `back300`. Where its `path_mm` is a number, its
  `back300` is what the take-back gives from its own `at_press` (as `under`), `earlier`, `path_mm` and `depth_mm`, and where its
  `path_mm` is `none` its `back300` is `none`. Its `picked` is the tile its `rule` names (its `at_press` where `rule=at_press`, its
  `back300` where `rule=back300`), but `none` where `why` is `fingers`, `no_record`, `no_touch` or `leg`; and where `how=tap`,
  whatever its `rule`, `picked` is the `left` of the `lift` line that `lift_n` names, where that lift's `up_at` is no more than 300 ms
  before the click's `down_at`, and `none` where it is more. The `click` lines of `click-tempt` name one `rule` and every other `click`
  line with `edge=down` of 5d's legs the other (the one `CLICK_RULE` names is not held: the test stands whichever it is).
- Each click's `effect` is `none` wherever `why` is not `none`; otherwise `select` where `before` is `none` and `picked` is a tile,
  `move` where `picked` is another tile than `before`, `keep` where it is `before`, `clear` where `picked` is `none` and `before` is a
  tile, and `none` otherwise. A `pick` line with `by=click` whose `tile` is the click's `picked` (`none` for `clear`) and whose
  `click_n` is the click's `n` stands directly after each `click` line whose effect is `select`, `move` or `clear`, and after no other
  `click` line. Each `pick` line's `drawn` is `none` where its `what` is `none` and in `marks`, and elsewhere the `which` of the last `mark`
  line before it, whatever the `pick` line's own `plate` says.
- The played clicks of `free` give, in their order, the effects `select`, `keep`, `clear`, `select`, `move`, `none` and `select`,
  the fifth the press held across the change of sheet, the sixth with `why=no_record`, the last with `how=unknown`, and every
  other with `how=press`; its first and fourth picks, made
  under the blue plate, both say `drawn=plate`, the first on B, a plate that is not filled, and the fourth on A, a filled one. `free`'s played
  press along a slide has one `click` line with `edge=down` and one with `edge=up` (the same `n`) whose `at_release` differs from the
  down's `at_press` and whose `slid_mm` is more than 1. The touch kept down across the change of sheet writes, at its first move onto a
  tile of `full`, a `select` line with `by=move` and `what=tile`, after the `show` line of `full`; and before that `show` line the page's
  script wrote a `select` line (`what=none`, `by=script`) and a `pick` line (`what=none`, `by=script`).
- The press held across the change of sheet (step 15, part 1: the fifth click down of `free`) has its `click` line with `edge=down`,
  before the `show` line of `full` (its `at` is less than the `show` line's), and no `click` line with `edge=up` of its number stands in
  `session.log`, while each of the other six click downs of `free` has one. `pad.jsonl` holds both its edges: a `click` line with
  `edge=down` at its `down_at` and one with `edge=up` after it and before the down of the click that follows it, which lies after the
  change (the test works its time on the page's clock out from the next click's own `at` and `down_at`, and finds it after the `show`
  line's `at`). The log holds no `error` line.
- The click downs of round 5d's legs number 19, the played path's sum: two in `marks`, two in each of `click-mid-1`, `click-mid-2`,
  `click-tempt` and `click-full`, one in each of `click-12` and `click-48`, and seven in `free`. The test holds the sum exactly.
- `click-mid-2`'s first choice has `how=press`, `fingers=2`, `why=fingers` and the effect `none`; its second has `how=tap`, a `lift_n`
  that names the lift of the short touch before it (the `lift` line whose `n` it is, with `up_at` at or before the click's `down_at` and
  no more than 300 ms before it: the plan plays it 8 ms before, and the test does not hold the played gap to the frame it fell in), and `picked` its target. `click-mid-1`'s second choice has `at_press` the neighbour of its target and `back300`
  its target, each with `picked` the one of the two that its `rule` names; `click-tempt`'s `touching` choice has `at_press` its target and
  `back300` the `from` of its target, with `picked` likewise, so that a click is played under each value of the rule where the two
  rules part.
- Each `choice` line of round 5d's legs has `how=click`, its `selected` is the `picked` of the `click` line numbered by its `click_n`,
  and its `right` is 1 exactly where `selected` is its `target`.
- No `tap` line of round 5d's legs has a `cause` other than `tile`, and every `taps` line of them says `form=3 gap_ms=60 stops=0`.
- Each `click` line with `edge=down` of the log has, as its `down_at`, the `t` of a `click` line of `pad.jsonl` (equal to within
  0.05 ms, since the log writes at most three decimals: `num()` in the page's `log.js` prints `toFixed(3)` with its trailing zeros left off), and each one with `how=press` a `pressure` line of `pad.jsonl` whose `t` is at most 50
  ms before that `t`, or at most 0.05 ms after it: a played press has its pressure at the same `t` as its click, and the log's `down_at`
  is written to three decimals, so that it may lie a little below the pressure's `t`.

**The static check** of statement 17 gains names found nowhere in `src/`, its binaries and `page/`: `mouseEventWithType`,
`otherEventWithType`, `mouseEventWithEventRef` and `CGEventCreateMouseEvent`, so that a mouse event made and handed to a view by
`NSEvent` or by Core Graphics has no name to be made by. The test also looks for each of the three `NSEvent` names as the start of a
name (the crate's methods carry the rest of the selector after an underscore, as `mouseEventWithType_location_modifierFlags_…`), so that
the full method names are caught too. The played clicks go into `capture::take_pressure` and `capture::take_click`, which take real
ones, and nowhere else.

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
Round 5d writes fifteen more, six in its start and nine in `marks`; "Round 5d's lines", under `marker-check`, names them and says
what is right.
Round 5c's `named-rings-1` and `named-rings-2` write four more of these each (`ring-heavy`, `ring-heavy-outer`,
`ring-thin` and `ring-thin-outer`; "Round 5c's lines", under `marker-check`), of which `ring-thin-outer` is right at a
`diff` of 100 or more and not at 0.

**`family-check leg=<name> what=bar p=<p> got=<r,g,b> diff=<0 to 255>`.** Once in each family leg, in the
first frame that draws the family in full where a bar of it is on the stage: the pixel at the middle of a bar,
to be Azurite. Right is `diff=0`. Where no bar is on the stage the line is `family-check leg=<name> what=bar
got=none`, with no `diff` and no `p`: the check was not made, which says neither right nor wrong.
`family-check leg=family-near what=bar p=12 got=30,90,168 diff=0`

A scripted run also writes four lines about its window and about the person at the machine (the section "The window of a scripted
run stands aside", above, says what they are for). They check nothing, the reckoning reads none of them, and a session by hand has none.

Every number in them is written as the form's numbers are, with at most three decimals, and a minus sign before a negative one.

**`window placed=<aside or moved> left=<pt> top=<pt> width=<pt> height=<pt> seen_width=<pt> seen_height=<pt> level=<floating, a number or none> focusable=<0, 1 or none> spaces=<all, current or none> titled=<0, 1 or none>`.**
No field of it is a time. `left` and `top` are the upper left of the window's frame in points, measured from the upper left of the main
screen with `top` growing downward, so that each is negative where the frame lies left of or above the screen. For a working area at 0 and 0 of 1440 by 900 points and a
frame of 1440 by 868 the corner puts the frame at `left=-1416` and `top=876`. `width` and `height` are the frame's size. `seen_width` and `seen_height` are the size of `seen`, as "The window of a scripted run stands aside" defines it, 0 on a side where they do not meet. `level`, `focusable` and `spaces` are read back from the window itself after it is placed, and not written from what was asked
for. `level` is `floating` where the window's level is the floating level, or else the level's number as a whole number, or `none`
where it could not be read. `focusable` is 1 where the window can become the key window and 0 where it cannot, or `none` where it
could not be read. `spaces` is `all` where the window stands on every Space, `current` where it stands on the current Space alone, or
`none` where it could not be read. `titled` is 1 where the window has a title bar and 0 where it has none, read back from the window in the same way (`none` where it
could not be read). A run that is right has `level=floating`, `focusable=0`, `spaces=all` and `titled=0`: the window floats, cannot
take the keyboard, stands on every Space and has no title bar. `placed=aside` is written once, directly after the
`power` line, when the window has been placed and its `seen` is within 26 on each side. `placed=moved` is written when the frame
changes after that, or when the window could not be placed (above), and carries the frame then found; where it stands, the run's
tests fail (statement 17).
`window placed=aside left=-1416 top=876 width=1440 height=868 seen_width=24 seen_height=24 level=floating focusable=0 spaces=all titled=0`

**`page-hidden at=<ms> leg=<name or none> part=<n> [made=1]`.** Written at once each time the page's visibility state becomes hidden. `at` is the
page's own clock, in ms since the page loaded (not counted from a leg's first frame, as a field named `at` is in the legs' lines; this
is the one exception, and it is the same clock as the `at` of `page-shown`). `leg` is the leg that was running, or `none` where no leg
ran. `part` is the part number that the page then holds (the number that `pad.jsonl`'s lines carry as `part` at that moment). The
line also goes to the terminal. `made=1` stands on a line that the word `F6_HIDE_IN` made (below) and on no other: a line without
it is the system's doing. A leg that one fell in is run again; statement 17 fails a run where one that names a leg stands in that
leg's last try.
`page-hidden at=61240.8 leg=pinch-steps part=2`

**`page-shown at=<ms> after_ms=<ms> [made=1]`.** Written at once each time the page's visibility state becomes visible after having been
hidden. `at` is the page's clock as for `page-hidden`; `after_ms` is `at` less the `at` of the `page-hidden` line it ends. It has
`made=1` where that line has.
`page-shown at=61312.4 after_ms=71.6`

**`stray keys=<n> scrolls=<n> gestures=<n> clicks=<n>`.** Written once, just before `done`, in a run that ends with `done`. Whole numbers: the
person's key presses (`keys`, always 0, since the window can never take the keyboard), scroll events (`scrolls`), pinches (`gestures`) and
clicks and context menus (`clicks`) that reached the page and were stopped. No field is a time.
`stray keys=0 scrolls=0 gestures=0 clicks=0`

**`again leg=<name> try=<2 or 3> allow_ms=<ms>`.** A scripted run runs a leg again where the page was hidden in it, since the person
at the machine works while the run is made. A **try** of a leg begins at its `leg` line, and its frames end where the leg's run is
over. It **was hidden** where a `page-hidden` line was written between the two, whatever that line's `leg` says. A page hidden while
a panel stands, before the `leg` line, pauses no frame of the leg and counts for nothing. When a hidden try has ended, and every
line that belongs to it has been written (`input`, `hit-check` and `played-outside` among them, and the `tap` lines of its asks),
the run writes this line and runs the leg again from its beginning: with the same tiles named, and with what the try changed (the
taps' form, `family_rest_ms`, the mark, the values that a played key changes) put back as it was. The numbers that run through the
session (the `seq` of the taps, the counts of clicks and lifts) are not put back. `try` is the number of the try about to begin. A
leg is run at most three times: after a third hidden try no `again` line is written, and the try stands with its `page-hidden`
line. `allow_ms` is the whole time of the try replaced, in ms, by which the run's clock is lengthened.
`again leg=click-mid-2 try=2 allow_ms=5120`

**What a reader takes** is the last try of each leg. For each `again` line naming a leg, the lines from the last `leg name=` line of
that leg before it up to the `again` line, and the `again` line itself, are left out, **but** for the `window`, `error`, `pad`,
`answer`, `refused` and `taps-off` lines among them and every `tap` line whose `leg=` names another leg, which stay. What is said
of the run as a whole is held on the log **as written**: its `window` and `stray` lines, that it has no `error` line, that the
`tap` lines' `seq` run from 1 with none missing, and that `pad.jsonl` has a `tap` line for each `tap` line. The reckoning, and the
tests of statements 17, 20 and 22, read so.

A line that a try writes before its `leg` line stands before the lines that an `again` line leaves out, so that it stays,
and it stands once for each try: the `shader-tiles` line of `shader-check` (a line that this form does not otherwise
list) and the `stage` line that `most-wide` writes as it lays out its stage of 1,400 by 813 px. No reader counts them:
the reckoning takes of the `stage` lines only the last before a `leg` line, and reads no `shader-tiles` line.

**The word `F6_HIDE_IN=<leg>:<ms>`**, a variable of the environment, makes a hidden page in a scripted run, so that the running
again can be tried. `<leg>` is of lower-case letters, digits and hyphens, and `<ms>` a whole number from 1 to 5000. In the first
try of the leg named, once in a run and at its first standing, at the first frame whose `at` is 500 or more and is not the leg's
last, the page writes `page-hidden` with `made=1`, holds that the try was hidden, sends its lines, waits `<ms>` before it asks for
the next frame, and writes `page-shown` with `made=1`. So the leg's frames pause as under a hidden page, and nothing of the window
or the pointer is touched. A start with the word that is not `--scripted`, `--sitting` among them, or with a word of another form,
prints why and ends with status 2 before it takes the lock, makes a folder or opens a window. Without the word every start runs as
it did.

**`script-step id=<step> stretch=<1 or 2> at=<ms> t=<core ms> [part=<name>] [<fields>]`.** In round 6's scripted pass alone
(`--scripted-6`), in the leg `six`. One as each step of the pass begins: `id` is the step's number in the plan of round 6,
section 5 (`1` to `18`, with `5a`, `5b` and `10a`), `pick` for the second stretch's first pick, and `end` once the second
stretch's steps are done. One more with `part` for each later moment of a step that its reading needs. `at` is the leg's clock,
and `t` the application's, read as the line is written. The other fields name the step's tiles by their nodes (`a`, `b`, `c`,
`d`, `e`, `f`, `g`, `h`, `j`, `n`, `p`, `q` and `w`, the letters the step's words give them), a tile's middle in units (`wx`,
`wy`), the disc's radius in units (`reach`), whether what a part needed was found (`found=0` or `1`), and moments on the
application's clock (`made_at`, the `at` of step 5's made click; `key_at`, the time a key was played at). `id=tiles found=0` is
written where a stretch's tiles were not found, and `id=error why=<text>` where the pass stopped; a pass that is right has neither.
No statement reads the line: the script that reads the pass, kept outside the repository with the round's other scripts, does.
`script-step id=9 stretch=2 at=8120.4 t=2045933.817 part=key key_at=2045933.512`

**The run's clock.** A scripted run is ended by its own clock at 420 seconds and the sum of the `allow_ms` of its `again` lines,
that sum held to 180 seconds, so that no run lasts longer than 600 seconds. A sitting runs no leg again and has no such allowance.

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
