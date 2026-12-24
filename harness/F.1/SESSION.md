# The log of a session, and the reckoning's command (unit `F.1`)

The acceptance tests that this file names, and their files, were taken out of the tree when the test was finished
(`docs/orchestration/README.md`, section 4). They stand at commit `53c0ef2` under `acceptance/F.1/tool/`. The list of
statements is `statements.md` beside this file. What this file says of tests describes them as they stood
at that commit.

This file is the interface between the harness's application, which writes a session, and
`reckon.py`, which reads it. The acceptance tests of statement 19 build made-up sessions in
this form. The brief's statements say what is measured and by which rule; this file says
how it is written down and what the result files are called. Where it fixes a point that
the brief leaves open, the point is named as such.

The brief that this form cites for reasons was the lead's working paper for this unit. It is not
in the repository. Where this form does not give in full the rule by which a statement holds,
the rule is the one that `reckon.py` applies for that statement. Its source is the function of
`reckon.py` named after the statement's number (`s001` to `s018`, and `s023`), with the
functions that it calls.

## The command

    python3 harness/F.1/reckon.py <session folder> <results folder>

Both folders are given by the caller, and the reckoning has no place of its own to fall
back on. The session folder is only read. The results folder is made if it is not there.
Nothing is written anywhere else, and in particular nothing under `harness/F.1/`.

**The results folder holds one run (Z5, and N1 of round seven).** Before it writes a result, the reckoning removes from the results
folder every file named `s001.json` to `s018.json`, and `s023.json`, so that a statement that gives `none` leaves no file of an
earlier run (a `fails` of the old reckoning stayed in the first sitting's folder). It removes nothing else: a file of any other
name, `s019.json`, `s020.json`, `s021.json`, `s022.json` and `s000.json` included, stays. That is the whole of what it removes,
whichever statements the session has parts for: a session of part 19 alone removes a stale `s005.json` as any run does, and
writes `s023.json` and no other `s0NN.json`. A session that cannot be read (status 2, where nothing is written) removes nothing, and a rehearsal's session,
which writes no file, removes none either.

The status is 0 whenever the session was read, whatever the verdicts, and 2 when the
session folder or its log could not be read, in which case nothing is written. On standard
output there is one line for each of the statements 1 to 18 and then 23, in that order (nineteen lines, and
no other: `s001` to `s018` as before and `s023` after `s018`; statements 19 to 22 are about the reckoning and the harness and have
no line), as one of:

    s001 holds
    s002 fails
    s003 none: no part 3 in the session
    s006 none: no answer s006_seen
    s010 none: part 10 was not finished
    s006 none: part 6 had a wait passed: touch
    s005 none: part 5 had no palm set down beside a drawing finger
    s017 none: part 17 has no measure of the sleep
    s023 none: no part 19 in the session
    s023 none: no answer s023_lag
    s023 none: part 19 kept fewer than 20 pen strokes
    s023 none: part 19 painted fewer points than it drew

`none` means that no result file was written for the statement, and the words after the
colon say why: the session lacks the statement's part, or an answer it needs, or a part that
it reads was not finished or had a wait passed (the convention "A statement is given only
over a part that was finished" below). For a part not finished the line is `none: part N was not finished`, with the
part's number. For a wait passed it is `none: part N had a wait passed: W`, or `had waits
passed: W1, W2` for more than one, each wait named once, by its name in the `note` line, in
the order of the reckoning (see the session folder). Where both are so, the line says that the part was not finished
alone. Where a statement reads two parts and each is at fault, the line names the first of
them in the statement's own order (the order in which its section below names them).

**A rehearsal gives no result.** Where `build.json` has `"rehearsal": true`, the session is a
made-up one that the application played to itself (the last section). The reckoning reads it
as any session, prints its nineteen lines, and writes no file at all: no result, and nothing
else in the results folder. It does not know of the shortened times of a rehearsal: it applies
every rule with its real figure to the log as it is, so that a rehearsal's part 15 fails by its
minutes, which is expected.

## The session folder

- `build.json`: `{"commit": "<40 hex digits>", "dirty": true}`, and in a rehearsal also
  `"rehearsal": true` (a session of the owner's has no such field, or has it false). `dirty`
  is true when the tree had changes under `harness/F.1/` when the application was built. A session of chosen parts (`--parts`, in the section on the command line) also has `"parts"`: the list of part numbers as it was given, and a whole session lacks the field. The
  `commit` of every result is this one. When `dirty` is true, every result's `note` contains the words
  `changes under harness/F.1/`, and when it is false no note does.
- `log.jsonl`: one JSON object on each line, in the order in which the lines were written. That
  is not the order of `rx` within a start: the page sends its `ink` lines in batches, so an `ink`
  line can stand after the lines of a later `rx`, and lines of two threads can stand a few
  milliseconds out of order. Nothing is reckoned from a line's place in the file, but for the place of its start
  (the next paragraph). Where an order is needed, it is the order of the starts in the file and,
  within a start, the order of `rx` (lines of the same `rx` keep the order in which they stand in
  the file).
- **The starts.** One start of the application at a time writes the file, since the lock lets in
  one, and the session may be stopped and taken up again on another day, after the machine was
  restarted. `rx` is the machine's uptime, which begins again at a restart, so it is no order
  across starts: two starts' times may be far apart in either direction or may overlap. Each
  start of the application writes, as the first line that it writes, a line of the kind `diag`
  with `name` `start` (the first line of a start: its other fields are `pid`, `commit`, `dirty`
  and `rehearsal`, 0 or 1). The lines of a start are those from its first line up to the line
  before the next start's first line; the watcher's lines after an end of the process stand
  before the next start's first line, and so belong to the start that ended. Lines that stand
  before any start's first line are one start of their own (a log with no first line at all is one
  start). The order of the reckoning is the order of the starts as they stand in the file, and
  within a start that of `rx`. A line's start is therefore its place among the first lines, and
  nothing else of its place in the file counts.
- `answers.json`: one object. Each owner's answer is a number, 0 or 1, under the name given
  with its statement below.

## A line of the log

Every line has `kind`, `t` and `rx`, both times in milliseconds. `t` is the time of the
path that made the line (the documented path's event time, or the private framework's scan
time). `rx` is the moment the process received the line, on one monotonic clock of the
application, which outlives the process (a second start of the application, and the watcher,
append to the same `log.jsonl` on that clock, which is the machine's uptime and begins again at a
restart of the machine: it orders the lines of one start, and no two starts). A line that no path made, such as a reading
of the pointer, has `t` equal to `rx`. A touch's age, or a time between the two paths, is
reckoned on `rx`; a touch's speed and the time between its own samples on `t`.

The lines of the documented path are the `touch`, `pressure` and `ink` lines, those of the
private path the `contact` lines. A path's own clock is brought to the application's by
adding to its `t` the least of `rx` minus `t` over all that path's lines of the whole session,
whatever their part: the path's fastest delivery, which is taken to have taken no time. Only
statement 8 uses this, and its note says so, in the words `fastest delivery`.

Every line except `device` has a `part`, a whole number: the number of the statement whose
part of the session asked for it, so that `part` 1 is the strokes of statement 1, which
statements 2, 3, 4 and 7 read as well. Part 0 is the trial of five seconds, which no
statement reads. A part is in the session when some line that is read has its number and is
of a kind other than `mark`, `note`, `rawscan` and `done`: a part with nothing but marks, notes,
raw scans and `done` lines, or with nothing after its last `start` mark, is not in the session. It also has a `tag`, a string, where the part has sets or blocks. Positions `x`
and `y` run from 0 to 1 from the lower left corner of the pad on both paths.

| `kind` | Other fields |
|---|---|
| `device` | `path`: `documented` with `width_mm`, `height_mm` (the size in mm as that path reports it) and `width_pt`, `height_pt` (the same size in points, as the touch's `deviceSize` gives it; the two in mm are these at 72 points to the inch), written once in a start, at the first touch the documented path takes; `private` with `width`, `height`, the two numbers as the framework gave them, in a unit that is not known and that nothing here reads, and `rows`, `cols` (the sensor's dimensions, as `MTDeviceGetSensorDimensions` gives them), `family` (as `MTDeviceGetFamilyID` gives it), `driver` (as `MTDeviceGetDriverType` gives it), `built_in` (0 or 1, as `MTDeviceIsBuiltIn` gives it), `devices_listed` (how many devices the framework listed) and `chosen_by` (how the reader chose its device among them, in words: `the built-in device with the largest surface`, `the device with the largest surface, none being built in` or `the framework's default device, none being listed`), written once in a start, at the reader's first start. A rehearsal's private line is made up: `built_in` 1, `devices_listed` 0, `chosen_by` saying so, and no `rows`, `cols`, `family` or `driver` |
| `touch` | the documented path's sample: `phase` (`down`, `move`, `up`, `cancel`), `stroke` (a whole number, one for each touch), `x`, `y`, `resting` (0 or 1), `fingers` (how many are down, this one included), `pen` (0 or 1: whether the harness took the touch for the pen, as file 03 picks it; absent counts as 0), and optionally `stray` (1 where the harness noted it as stray). A finger still down when write mode ends goes on for a few lines under a new `stroke` with `pen` 0, since the table of live touches is emptied at the end (`touches_forgotten`, under `diag`) |
| `contact` | the private framework's contact in one scan: `scan` (a whole number, one for each scan), `stroke` (the numbers of `scan` and `stroke` run on across the starts of the reader within one start of the application; the application gives a contact the `stroke` of the contact before it that has the same `identifier` while the pad keeps sensing it, hovering included, so one `stroke` can hold touching samples, hovering ones and touching again), `x`, `y`, `pressure` (the float at byte 52), `f48` (the float at byte 48), `raw` (the 96 bytes as the framework gave them, in hexadecimal, 192 digits, holding `pressure` as a little-endian 32-bit float at byte 52 and `f48` at byte 48), `state`, `identifier` and `frame` (below), and optionally `role` (`pen` or `other`, `pen` where absent; the application still writes it, and **nothing reads it**: statement 5 tells a finger from a palm by their paths) |
| `pressure` | the documented path's pad-level pressure event: `stroke` (the touch it was said for, -1 for none), `value`, `stage` (the event's stage: 0 below a click, 1 or more where the pad clicked) |
| `pointer` | a reading of the pointer, in points: `x`, `y`, and optionally `held` (1 while the pad was held), `cx`, `cy` (the middle of the native view), and `per_frame` (1 for a reading made at a frame of the page: for two seconds after each change of part 16 the pointer is read at every frame, with the `tag` of the change; statement 16 keeps such readings apart from the others of their tag and gives two numbers of their own for them) |
| `ask` | something the page asked for: `stroke` (the touch it produced, -1 if none arrived), and optionally `answered` (0 or 1, for a prompt) |
| `scroll` | `after_lift` (1 for one that came after the fingers lifted) |
| `magnify` | none |
| `ink` | `frame`: the time of the page's frame that drew a point, on the application's clock. `t` is the touch's own time on the documented path's clock and `rx` when Rust had it. Part 8 writes them; part 19 writes them too (N4: the time each point of the brush is first painted, logged as part 8 does, so that statement 23's ink is reckoned as statement 8's) |
| `clock` | `offset_ms` (the page's clock less the application's) and `round_trip_ms` (the round trip by which it was found). Parts 8 and 19 each write one, before the part's first point is painted |
| `brush` | part 19 (N2): one line for each touch message of the pen (`down`, `move`, `up`) while the reader runs, so that the pen's every point has one: `stroke` (the pen's stroke number, the `stroke` of the `touch` lines), `x`, `y` (0 to 1 from the lower left, as a `touch` line has them), `force` (the pressure of the private contact that the point was given, as the `contact` line has it in `pressure`, or **-1** for none), `age_ms` (the touch's `rx` less the `rx` of the scan that gave the contact, -1 where no scan was in reach), `dist_mm` (the distance in mm from the touch to that contact, -1 as for `age_ms`), `full` (round eight, R2: the force taken as full that stood when the point came, 120, 200 or 320, the value that the application's function was given for this point), `g` and `g_full` (the two widths of the rule, "The brush's width (N3)" below, as the application's function gave them for that `full`). The line's own `t` and `rx` are the touch's. A point has a force only when the scan was received no more than 30 ms before the touch and its contact lies within 5 mm of it; otherwise `force` is -1 (the contact's `age_ms` and `dist_mm` are written all the same). **The line of a stroke's first point is written when the stroke's second point has come, or when the stroke ends if there is none**, with the `g` and `g_full` that the whole stroke's function gives (the first point takes its second point's share): so the lines of a stroke give, from `t`, `x`, `y`, `force` and `full` alone (each point's own `full`), every `g` and `g_full` that the function gives for that stroke. Its `rx` is still the touch's, so the line may stand after lines of a later `rx`, as an `ink` line may |
| `brush_set` | part 19 (N5, R2): the owner changed how the writing is drawn: `weight` (1, 2 or 3), `ends` (`thin` or `full`) and `full` (the force taken as full: 120, 200 or 320), all three as they stand after the change. One line for each key of weight, of ends or of force (the key F) that is pressed |
| `brush_clear` | part 19 (N5): the owner cleared the stage by Space. No field beyond the common ones |
| `brush_redrawn` | part 19 (R2): one line for each point that the page works out again and draws again when the key F changes the force taken as full, for every point of every stroke on the stage, the strokes in the order they were written and each stroke's points in order: `redraw` (a whole number, 1 for the first press of F in the part's start and one more for each press after it), `stroke` (as on the `brush` line), `x`, `y`, `force` (as on the `brush` line, -1 for none), `full` (the new value, the same for every line of one `redraw`), and `g`, `g_full` (the two widths that the page's own rule gave it for that `full` and drew). The line's `t` is the point's own `t` and its `rx` the moment the page's line was received. It is no touch and no point: it is in no count of the touches, the points, the strokes or the ink |
| `brush_kept` | part 19 (N5): the owner went on by Return from a step: `step` (1 to 9), `char` (the step's character, or an empty string for step 9, "Write anything you like"), `weight`, `ends` and `full` (as for `brush_set`, the ones that stood), and `strokes` (a whole number: the strokes that were on the stage at that Return). Written once at each Return, so a finished part has nine |
| `tap` | a tap of Shift asked for: `reported` (1 if the page heard a press and a release), `held_ms` |
| `keyhit` | a key pressed in part 9: `key` (the physical code that was pressed, `Escape` for the last), `layout`, `code` (the physical code the page reported, an empty string if none) |
| `choice` | `target`, `chosen` (an empty string for a choice withdrawn or cancelled), `cancelled` (0 or 1), `first_on_target` (0 or 1), `t_first_ms`, `t_lift_ms`, and where they apply `crossed` (words the light crossed), `slid` (0 or 1), `off_tiles` (distance in tiles from where the finger landed to the target), `lift_rx_minus_shown_ms` (the `rx` of the touch that ended the choice less the `rx` at which the page reported the target shown: the time of `t_lift_ms` on the application's clock alone); and, in parts 11 to 13 and in part 15, six positions **in mm on the pad from its lower left corner** (so no device size is needed to read them): `target_x_mm`, `target_y_mm` (the centre of the target's place), `first_x_mm`, `first_y_mm` (the point of the first touch) and `lift_x_mm`, `lift_y_mm` (the point of the lift; a choice cancelled has none) |
| `layout` | numbers that the page knows: any of `row_height_pt`, `char_height_pt`, `span_height_pt` (part 12: the height of the box of the paragraph's first word on the screen, where `char_height_pt` is the size of the face), `word_width_mm`, `tile_side_mm`, `tile_side_pt` (part 13: the tile's side on the screen, as `tile_side_mm` is its side on the pad), `stage_width_pt`, `stage_height_pt` (part 19 writes these two as parts 11 to 13 do, when it fixes the stage, N4; nothing reads them), and for part 12 `face` (a name, the face the page set the paragraph in) |
| `event` | `name`, and the fields of the name: `palm_arrives` (`arriving` and `touching`: the `identifier`s of the contact that came into a touching state and of the contact that was touching when it did; optionally `stroke`, the `stroke` of the arriving contact's lines. The application writes it in the slow stroke of part 5 alone, and only when the contact that was already touching has travelled at least 4 mm in the 200 ms before the other came into touch (Y1: at 2 mm a resting heel's own jitter passed the bar a third of the time), so that the finger's own landing beside a resting heel, which has not travelled, is no arrival (X2); and not again within 300 ms); `early_touch` (`stroke`, in parts 11 to 13 and in part 15, whose ring is chosen in the same way (Y5): a touch that is no choice because it was too soon, which is one of two: a finger that was already down when the application was told that the target is shown, or one that began less than 300 ms after that report. Both get no light and make no choice, and the page shows under the stage of parts 11 to 13 alone, while that finger stays down, `Too soon. Lift and touch again.` (X6; in part 15 the event is written and nothing is shown); its `tag` is the block's); `pointer_sighted` (`asking`: a string naming what the page was asking when the owner pressed the sight key, `V`; the key costs nothing and is read while the pad is held in parts 6, 15 and 16); `will_sleep` and `did_wake` (`wall_ms`: the wall clock in milliseconds since the epoch, which goes on in sleep where `rx` stops); `window_key`, `window_full_screen` and `app_active` (each with `on`, 1 or 0: the window gained or lost the keyboard, entered or left full screen, the application came in front or went behind; written whether or not the pad is held; the reckoning reads none of them); `write_mode_began` (`trial`, 1 for the trial's hold and 0 for another; `cx`, `cy`, the middle of the native view, where the pointer is parked, in points from the top left of the main display; `first_responder`, as on `nativekey`; and `before_x`, `before_y` and `after_x`, `after_y`, the pointer read before the switch turned and after it, each pair absent where it could not be read); `write_mode_ended` (`asked` 0 or 1, `cause`, and `trial`, 1 where the hold that ended was the trial's and 0 for another; the line written on a panic or a signal has no `trial`); `reparked` (`why`, `moved` or `resized`, the window's change; `cx`, `cy`, the new middle of the native view; and optionally `error`: the pointer parked again, while the pad is held, after the window moved or changed its size, and in a rehearsal also for the played key `M`, the last section; statement 16 says what it reads of it); `reader_started` and `reader_stopped` (`status`, the number that the framework's `MTDeviceStart` or `MTDeviceStop` gave; in a rehearsal, which starts nothing of the framework, `status` 0 and `played` 1: the reader of the private framework switched on or off by the page, or off as the application ends); `attached_at_start` (`result`, in the words the application prints it, the answer to the attach of the cursor that every start makes); `watcher_started` (`pid`, the watcher's process number, once the application has started it) and `watcher_ready` (no field: the watcher has said that it listens, and until then write mode is refused); `sleep_asked` (no field: the key S of part 17, written before the application asks the machine to sleep); `watcher_helped` (`worked` 0 or 1); `crash_unplanned`; `reader_ended` (`cause`: `no_device` or `checks_failed`, for the reader of the private framework switching itself off; with `checks_failed` also `check`, a sentence saying which check failed, and `count`, `cb_time`, `cb_frame` and `raw` of the scan that failed it, as a `rawscan` line has them); `planned_kill` (`tag`: the run of part 18, written by the application for a planned kill of part 18 before it sends itself the signal; the reckoning reads nothing of it) |
| `mark` | `name`: `start` (a part begun from its beginning, not one taken up again where it stood), or `begin`, `end` of a part that is timed |
| `rawscan` | one scan of the private framework, written after the reader has switched itself off on a failed check and goes on in a raw-only way for the rest of that start of the reader, with no field read: `count` (the callback's count of contacts), `cb_time`, `cb_frame` (the callback's time and frame as given) and `raw` (the bytes as given, hexadecimal, `count` times 192 digits) |
| `nativekey` | a key as the application's own key events give it, written for every key-down, whatever the page hears: `code` (the physical code, such as `KeyT`), `repeat` (0 for the first press, 1 for an auto-repeat), `shift` (0 or 1), `first_responder` (the type name of the window's first responder when the key came: one that holds `WryWebView` is the web view, which is where the page hears keys, and one that holds `TaoWindow` is the window itself, which gives the page none) and `t`, the event's own time. A key pressed with Command reached the monitor twice in the second sitting, as two lines of one `t`, both with `repeat` 0 (Command-Q, the only such key pressed there) |
| `pagekey` | a key as the page heard it, for each press and each release: `code`, `down` (1 for a press, 0 for a release) and `page_t` (the page's own time in ms). The page hears no release of the key that asks for a change of full screen: that key has a line with `down` 1 and none with `down` 0 |
| `question` | a question put to the owner, written when it is asked, by the page (parts 15, 16 and 19 ask while the pad is held; part 19 asks `s023_lag`, `s023_right` and `s023_seen`) or by the terminal after a kill: `name` (the answer's name in `answers.json`) and `text` (the question's words) |
| `click` | a click of the pad on the native view, in write mode: `edge` (`down` or `up`), `stroke` (the pen's touch at that moment, -1 for none) and `stage` (1 for a down and 0 for an up, or what the event's `pressure` gives; **never read from the event's `stage`**, which AppKit refuses on an event that is not a pressure event) |
| `light` | the page painted a light on a place in a part that chooses by touch: `place` (its name) and `frame` (the time of the frame that painted it, on the application's clock), so that a later reader knows a light was on the screen |
| `cursor` | a call on the cursor and what it gave: `call` (`park`, `detach`, `attach`, `hide` or `show`), `result` (`ok`, or the words of the refusal), and for `park` the point, `x` and `y`. The application writes one for every call it makes, in a session |
| `done` | a part came to its end: `part`, and `tag` (the tag in force). The page writes it once, when the part's run is over and the part's last step has been taken (`h.done`), so a part left in its middle has none after its `start` mark. Part 18 has one `done` line, after both its runs, since a run of it is ended by its kill. It is in no number, in no path's fastest delivery, and makes no part present. The last section of "Conventions of the reckoning" says what is read of it |
| `diag` | a note of the application to whoever reads the log, with `name`. The one the form relies on is `name` `start`: the first line of every start of the application (see the session folder), with `pid`, `commit`, `dirty`, `rehearsal` and `wall_ms` (the wall clock in milliseconds since the epoch, as `will_sleep` has it). The part of the line is 0. The reckoning reads no other field of it, and no other `diag`: they are in no number and are not a start's first line. A rehearsal also writes the lines of its window and its page, `window_aside`, `page_hidden`, `page_shown` and `stray`, which the last section defines. Two more `diag` lines are named here for the rehearsal's test to read, and the reckoning reads neither: `trial_touch` (written once when the trial is over, part 0: `not_judged`, a whole number, how many touches began within the trial's grace of its second screen (one second; W9) and were judged by nothing, 0 where none did; and either `x`, `y` and `lower_left_is_origin` (0 or 1) for the first touch that was judged, or `arrived` 0 where none was), and `touches_forgotten` (X11; W10: the table of live touches is emptied at every entry into write mode and at every end of it, and the application writes this line each time, after the switch has turned: `at`, `entry` or `end`, and `count`, a whole number, how many touches the table held and forgot, 0 where it held none). Others that a session writes, which nothing reads: `native_view` (`lines`, a list of sentences on the native view as made: whether it stands above every other view of the window's content, the touch types it allows, whether it wants resting touches, and its pressure behaviour), `key_monitor` (`installed`, 1 where the application's monitor of keys was put in place, which a rehearsal never does, and `rehearsal` 0 or 1) and `watcher_listening` (the watcher's own line, part 0: `pid`, its process number, and `app`, the application's), each once in a start; `first_touch_of_entry` (the first touch that the documented path takes since the start or the last entry into write mode: `first_responder`, as on `nativekey`, `event_time_ms`, the touch's own time, which is its `t`, and `rx_minus_t_ms`, its `rx` less that); `window` (`window`, the kind of window the page asked for: `least`, `normal` or `full`); `window_size_set` (after an exit from full screen where a size was asked meanwhile, that size set: `window`, its kind, `after` `full_screen_left`, and `ok` 0 or 1); `keyboard_given` (after each exit from full screen, the web view given the keyboard again: `ok` 0 or 1, and `first_responder` after it; a rehearsal writes `keyboard_not_given` instead); `answer` (an owner's answer recorded: `answer`, its name in `answers.json`, and `value`); and `exit` (no field: the application ends, after write mode is left and the reader stopped) |
| `note` | a wait that the owner passed by the key the foot of the screen shows, in any part or in the trial (part 0): `wait`, the name of the wait: `hold`, `strokes`, `choice`, `choices`, `touch`, `device`, `answer:<name>`, `proceed`, `clicks`, `palms`, `focus_away`, `focus_back`, `taps`, `keys`, `keyboard_second`, `keyboard_pinyin`, `escape`, `window_<kind>`, `sleep`, `wake`, `ten_minutes`, `kill_stroke`. A pass of `proceed` carries on as the key Return does and changes nothing. A wait for the key Return alone, which gives nothing that the pass would leave out, is a `proceed`: the end of part 9 and part 17's return after waking are of this kind |

**The fields `state`, `identifier` and `frame` of a `contact` line.** `state` is the framework's own number for what the pad
makes of the contact in that scan; the names are those of the open sources' header, which is all the text has of it: 0 not
tracked; 1 begins to be in range; 2 hovering in range (the finger is near, not touching); **3 makes touch; 4 touching; 5
breaks touch**; 6 lingers in range; 7 out of range. States 3, 4 and 5 are *touching* and the others are not. `identifier` is the
framework's whole number for the contact: it is kept while the pad senses the finger, hovering included, and it is given
again to a later touch, so it tells two contacts of one scan apart and says nothing across scans. `frame` is the frame number
that the framework's callback gave; nothing reads it. A `contact` line made before this round has none of the three, and is
read as the conventions below read it.

## Conventions of the reckoning

- **The lines that are read.** The reckoning leaves out every `rawscan`, `note` and `done` line from
  the numbers: they are in no number, in no path's fastest delivery, and they make no part present.
  A part that is done again from its beginning is reckoned from its last beginning. The log is
  read in the order of the starts and, within a start, of `rx` (the section on the session folder),
  not in the order of the file and not by `rx` alone, which begins again at a restart of the machine.
  A part's last `start` mark is the last in that order, and for every part but 18 the lines that are
  read are the lines of that part (by `part`) from that mark on in that order: the lines of its
  start whose `rx` is not before the mark's, and every line of that part in a later start; a part
  with no `start` mark is read whole. Part 18 is read whole always, whatever `start` marks it has
  (its runs are taken up again where they stood). Each part has its own last `start`: a statement
  that reads two parts, as statements 3 and 4 and 7 do, reads each from its own, and the
  `start` mark of one part says nothing of another. The `begin` and `end` marks of a timed part
  keep their meaning among the lines that are read. The path's fastest delivery (statement 8)
  stays over every line of the path in the whole session, read or not. A part may be left out
  wholly by this rule: a part begun again and left before any line of it, has no result.
- **A statement is given only over a part that was finished, with no wait passed.** This is
  looked at before the numbers, for each part that the statement reads, and in the lines of that
  part that are read (so for part 18, in the whole session). Where the part has no `done` line
  among them, the statement is `none` and its line says that the part was not finished. Where
  the part has a `note` line among them whose `wait` is not `proceed`, the statement is `none` and
  its line says each wait that was passed. A `note` of `proceed` is as if it were not there. Such
  a statement gives neither `holds` nor `fails` and writes no result file; the sentences are in
  the section on the command. The check is for a part that is in the session: a part that is
  not in it is `none` for that reason, as before. A `done` line of an attempt before the part's
  last `start` mark says nothing of the last.
- **A pass of the wait `palms` in part 5 costs statement 5 nothing (Y2).** Statement 5's rule reads the four blocks alone, and
  the slow stroke's numbers stand beside it, so the pass leaves the verdict as it was. The wait `palms` is left out of the waits
  passed (any other wait of part 5 still costs the verdict, and the line names those), and the note says `the wait palms was
  passed in part 5 with N arrivals counted`, N being the number of `event` lines `palm_arrives` of part 5 among the lines read
  (the application's own count, whether or not the reckoning counts each as an arrival), with the noun unchanged for 1 (`with 1
  arrivals counted`) and N 0 where there is none. The checks that come after the waits stand: `s005 none: part 5 had no palm set
  down beside a drawing finger` is the line where the floors of the rule are not met (Z1), a pass of `palms` or not.
- **Write mode (R1).** The reckoning reads a `contact` line only if it was received while write mode was on: between a
  `write_mode_began` and the next `write_mode_ended` in the order of the reckoning (the windows are found over every line of the log in that order, whatever part the events carry and whether or not an event's own part is read from a later `start` mark),
  or, where no `write_mode_ended` follows in that start, to the end of that start: a start that was killed in write mode
  leaves nothing open in the next. The page starts the reader of the private framework before the pad is held, so a touch
  made in between is on the private path alone, and is no stroke of any statement. A session with no `write_mode_began`
  in a start has no contact line read in it.
- **Touching samples (R2).** The private path keeps one identifier while the pad senses the finger, hovering included, so a
  `stroke` of its lines can hold samples of the pad's near-sensing that nobody touched. A `contact` line counts, in any
  statement, only in a touching state: its `state` is 3, 4 or 5. A line with no `state` (a session made before this
  round) is touching when its `pressure` is above 0. The other lines are left out before anything is reckoned from them:
  a scan with no touching contact is no scan, and they make no part present. A **private stroke** is a maximal run of
  touching samples of one `stroke` that no line of that `stroke` which is not touching comes in the middle of (among the
  lines of that `stroke` received in write mode, in the order of the reckoning), so a `stroke` whose states run 4, 4, 2, 2, 4
  is two strokes, of two samples and of one. A `stroke` with no touching sample is no stroke. Statements 1, 2, 4, 5, 7 and the part-15 figure of statement 2 read the private path through these two rules.
- A sample of the documented path is a `touch` line, of the private one a `contact` line.
  Its stroke is its path and its `stroke` field (for the private path, the run above). Its position in millimetres, on both paths,
  is `x` times the `width_mm` and `y` times the `height_mm` of the documented path's `device`
  (the brief: "from the device's size as the documented path reports it"). The private
  `device` line's `width` and `height` are never read.
- A sample's speed, in mm/s, is the distance in mm from the stroke's previous sample, over
  the difference of their `t`, times 1000. A stroke's first sample has no speed. A sample
  moves when its speed is above 20: a speed of exactly 20, or of 0, does not move.
- Two neighbouring moving samples are two samples of one touch, one straight after the other
  in the stroke, that both move. A sample that does not move between two that do separates
  them: they are not neighbours. (Statements 1 and 7.)
- A stroke with no moving sample is left out of every figure that is taken for each stroke.
- A percentile is taken by linear interpolation: of `n` values sorted, the position is
  `(n - 1) * p / 100`, and the value is interpolated between the two values around it. The
  median is the 50th percentile.
- A share is a number from 0 to 1. The median, percentile or ratio of nothing, and a
  share of nothing, is 0. A stroke whose median pressure is 0 has the roughness 0. A rank
  correlation with no variation in speed or in pressure is 0, and tied values take the
  mean of their ranks (Spearman's).
- A change between two samples is taken without its sign (its absolute value).
- "At least 95 in 100" is a share of 0.95 or more; "under 1 in 100" is under 0.01.
- The `numbers` of a result are flat: each name is a number, with no `null`, no text, no
  truth value.
- A set of statement 1 is the strokes of one `tag` of part 1 (`light`, `normal`, `firm`), a
  stroke's pressures are those of its moving samples, and a set's median pressure is that
  of all its strokes' moving samples together.

## The parts, and the numbers of each result

A result is `sNNN.json` in the results folder, with the fields of `acceptance/README.md`:
`unit` `"F.1"`, `statement`, `verdict`, `commit`, `numbers`, `note`. The numbers are
those of the statement as the brief names them, under these names. Statements 1 to 5 read
part 1 (statement 3 also part 3, statement 5 part 5); statement 7 reads part 7, and the
moving samples of part 1 as well when it has them. Where more than one part is named, the
result is not given unless all are in the session.

**1** (private path, part 1, `tag` `light`, `normal`, `firm`). Names, each also with the
prefix `b48_` for the float at byte 48: `moving_share_pressed`, `median_light`,
`median_normal`, `median_firm`, `firm_light_ratio`, `firm_above_p80_share`,
`roughness_light`, `roughness_normal`, `roughness_firm`, `spread_light`, `spread_normal`,
`spread_firm`, `rank_corr_light`, `rank_corr_normal`, `rank_corr_firm`, `median_slow_light`,
`median_slow_normal`, `median_slow_firm`, `median_fast_light`, `median_fast_normal`,
`median_fast_firm`, `raw_min`, `raw_max`. `moving_share_pressed` is over the moving
samples of the three sets together. A stroke's roughness is the median of the absolute change in
pressure between neighbouring moving samples, as a share of the stroke's median, and a
set's is the median over its strokes. A stroke's spread is the median absolute deviation
of its moving samples from its own median, as a share of that median; a set's is the median
over its strokes. The slower half of a set's moving samples are the first `n // 2` by
speed (stable), the faster half the last `n // 2`. `raw_min` and `raw_max` are over all
samples of the three sets. `firm_light_ratio` is firm over light, 0 when the light median
is 0, and the rule's condition is judged as `median_firm >= 2 * median_light`. The
reckoning gives, for every other float of `raw` that varies, each name of statement 1 with the
prefix `bNN_`, where `NN` is the float's byte offset as two digits (`b08_`, `b20_`). The floats
are the little-endian 32-bit floats at the offsets 0, 4, ... 92 of `raw`, but 48 and 52, whose
names are `b48_` and the unprefixed ones. A float varies when its medians over the moving
samples of the three sets are not all equal; one that does not vary gets no names. When a
`reader_ended` `event` of part 1 is in the session, the note of the result says its `cause`
(`no_device` or `checks_failed`) and that this is the text's fallback, ink from speed alone.
With touches and no contact the result is `fails`.

**2** (part 1): `force_full_light`, `force_full_normal`, `force_full_firm`: the 90th
percentile of pressure over the moving samples of each set. The rule is as it was. The lead wants
to offer the text a `force_full` better than one that only a double click reaches (R6), so the
result gains, from the private path's touching samples (R1, R2):

- **Where part 15 is in the session**, the pressure of writing with no force asked for:
  `writing_p50`, `writing_p90`, `writing_p95` and `writing_p99`, the percentiles of the `pressure` of
  every touching private sample of part 15 (the reader runs there in its character steps alone, so
  these are the samples of those steps), moving or not. Where part 15 is not in the session, the
  four names are not given.
- **From part 1**, `stage1_at_median` and `stage2_at_median`: the private pressure at each rise of the
  documented path's stage. A *rise to 1* is a `pressure` line of part 1 whose `stage` is 1 or more and
  whose predecessor among the `pressure` lines of the same `stroke` (in the order of the reckoning)
  has a stage below 1, or has none; a *rise to 2* the same with 2. **A `pressure` line whose `stroke` is -1 is no rise** (it is for no
  touch), whatever its stage and whatever stands before it, and it is no predecessor of any line (X9). The private pressure at a rise is
  the greatest `pressure` among the touching contacts of the scan of part 1 whose `rx` (the greatest
  of its contacts') is nearest the line's **`t`**, the earlier scan where two are as near: the line's own time, which the reader's
  receipt matches to a third of a millisecond, and not its `rx`, which comes late (the scan's own `rx` is its time of receipt, on the
  same clock). The numbers
  are the medians over the rises to 1 and to 2 (0 where there is none). They are given with part 1 whether
  or not part 15 is in the session.

**3** (documented path, parts 1 and 3): `pressed_share_light`, `pressed_share_normal`,
`pressed_share_firm`, `pressure_events_no_click`, `stage0_events`, `stage0_events_with_value` and `click_strokes`. A `pressure` line
is for a touch's point when its `stroke` is the point's, its `rx` is not after the point's
and is the newest such, and the point's `rx` minus the event's is at most 25 (`force_stale_ms`);
the point has a pressure when that event's `value` is above 0. A `pressure` line of part 1
whose `stage` is 1 or more is a click's: it is left out altogether (it is no event for a point
and is not counted), and a stroke of part 1 that has one is a stroke with a click and is left
out of the shares. The share of a set is over the moving `touch` samples of its strokes in
part 1 that have no click. (`pressed_share_click`, which round five gave, is dropped from the result (Z4): it was over two samples
a click and turned on whether the release's line came before the touch's `up`, so that the same ten clicks gave 0.58 in one sitting
and 0.0 in the other.) `pressure_events_no_click` counts the `pressure` lines of part 1 whose stage is 0, in strokes
that have no click. The rule holds when
each set's share is under 0.01.

Three numbers outside the rule (X8, Z4) count pressures and tell whether the pad's pressure events carry a value below a click at all:
`stage0_events` counts every `pressure` line of parts 1 and 3 whose `stage` is 0, the lines of `stroke` -1 included (Z4: they were left
out until round six), and `stage0_events_with_value` those of them whose `value` is above 0. Unlike `pressure_events_no_click` they are over every
stroke of the two parts, the strokes that have a click included. `click_strokes` is the number of distinct strokes of part 3, none of them
-1, that have a `pressure` line of `stage` 1 or more (among the lines read: a stroke with two such lines is one, and a line of stroke -1
makes none). The rule does not change, and statement 3 still asks for part 1: a session without it gives `none`.

A `pressure` line whose `stroke` is -1 is for no touch, and **never makes -1 a stroke with a click**: a line of
stage 1 or more with `stroke` -1 takes nothing out, and a line of stage 0 with `stroke` -1 is counted by
`pressure_events_no_click` like any other line of stage 0 (it is no event for any point). The note says, for each
set, how many moving samples and how many strokes the share is over, in these words and no others (the nouns do not
change with the number): `pressed_share_light is over 4 moving samples in 1 strokes.`; where the share is over no
moving sample the sentence is `pressed_share_firm is over no moving sample, so it says nothing.` (a set whose
strokes all had a click). A stroke is counted when it is kept (it has no click) and has a moving sample.

**A pass of the wait `clicks` in part 3** costs the statement nothing where part 3 (among the lines read) holds at
least ten distinct strokes, none of them -1, that each have a `pressure` line of stage 1 or more: the clicks that the
statement reads are then all there, and only the page's count of them failed (W1). The wait `clicks` is then left out
of the waits passed (any other wait of part 3 still costs the verdict, and the line names those), and the note
says `the wait clicks was passed in part 3`. With fewer than ten such strokes the pass costs the verdict as any
pass does (`none: part 3 had a wait passed: clicks`). When some moving sample of part 1 has a pressure, the
figures of statement 1 are also given for the documented path, each name of statement 1
(without `b48_`) with the prefix `doc_`, a sample with no pressure counting as 0, and `doc_meets_rule`, 1 where
those figures meet statement 1's rule (its four conditions, read on the documented figures) and 0
where not.

**4** (part 1, both paths): `matched_share`, `distance_median_mm`, `distance_p95_mm`,
`scan_age_median_ms`, `clock_diff_median_ms`, `points_documented`, `strokes_documented`,
`points_private`, `strokes_private`, `strokes_only_documented`, `strokes_only_private`,
`cancels_one_finger`, `length_share_median`, `receipt_diff_median_ms`. The newest scan of a point is the scan with
the newest `rx` that is not after the point's `rx`; the contact nearest to the point in it,
in mm by the documented device's size, is found when it is within 8 mm and the scan's age
(the point's `rx` minus the scan's) is at most 25 ms. `matched_share` is over all the
documented points of part 1. The distance, the age and `clock_diff_median_ms` (the point's
`t` minus the contact's `t`, both own clocks, not brought together) are medians (the
distance also a 95th percentile) over every documented point of part 1 that has a newest
scan, whatever its distance and its age; this is a point the brief leaves open, fixed so that
the lead can judge `force_match_max` and `force_stale_ms` again. A point with no newest scan
is in none of the three. `receipt_diff_median_ms` is the median, over the documented points that found a
contact (those within 8 mm of it and 25 ms after it, as `matched_share` has them), of the point's `t` less the
`rx` of the contact it found: both on the application's clock. The two paths' own clocks drift apart (the
private one counts 8 ms a scan while 8.18 pass), so `clock_diff_median_ms` is no constant: the note says that it is
**the middle of a ramp** and that `receipt_diff_median_ms` is the difference on the time of receipt. A documented stroke is paired with the private stroke
that most of its found contacts belong to; `strokes_only_documented` are documented
strokes that found no contact, `strokes_only_private` private strokes that no documented
stroke is paired with. A stroke's length is the sum of the distances between its samples,
and `length_share_median` is the median over pairs of the documented length over the private
one. `cancels_one_finger` counts `touch` lines of part 1 with `phase` `cancel` and
`fingers` 1. The rule holds when `matched_share` is at least 0.95 and
`strokes_only_private` is 0.

**5** (part 5, `tag` `down1`, `up1`, `down2`, `up2`, `slow`). **The finger and the palm are told apart by where
their strokes go, and `role` is not read** (W5: in the first sitting the palm came down first and was taken as the pen).
A *block* is the lines of one `tag` of part 5 that are read, and the *extent* of a private stroke (R2) is the length in
mm of the diagonal of the smallest box, with sides along the pad's own axes, that holds the positions of the stroke's
touching samples (the square root of the width squared plus the height squared, both in mm): how far the contact went,
whatever its path. A resting heel's own jitter makes a long path over a small extent, so the extent is what counts and
the length of the path is not read (Y3). In each scan of a block with two or more touching contacts, the contact whose
stroke has the greatest extent is the finger and each other is a palm; where two extents are equal the stroke whose first
sample has the smaller `rx` is the finger. A stroke is a palm when it is a palm in any scan, and every other stroke is a
finger (a stroke that is alone in all its scans is a finger).
Everything below that says "the finger's" is read over the finger strokes, and "a palm touching" is a scan in which a palm
stroke has a touching contact.

**Palm-first strokes, palm-down samples and palm-free samples (Z1).** The sheet asks for the finger first and the heel after, so
the heel lands a quarter of a second or more into a stroke of about a second, and the rule compares inside the palm-down
blocks, one manner of hand against itself. A finger stroke of `down1` or `down2` is **palm-first** where a palm stroke has a
touching contact in the scan of the finger stroke's first touching sample (the scan with the same `scan` number): the heel
was on the pad when the finger came. The samples of a palm-first stroke are in no number of the rule, because a heel planted
before the finger goes with a lighter, quicker hand and the log cannot tell that from the pad. They are counted beside it:
`palm_first_samples` (the moving samples of the palm-first strokes of the two blocks) and `median_palm_first` (their median
pressure). Of the other finger strokes of the two blocks, the **palm-down samples** are the moving samples that stand in a
scan where a palm is touching, and the **palm-free samples** the other moving samples. A sample moves by the convention
above (a speed above 20 mm/s on `t`).

Names of the rule: `median_palm_down` and `median_palm_free` (the median pressure of the palm-down samples and of the
palm-free samples of the two blocks together), `median_palm_free_down1` and `median_palm_free_down2` (the median of the
palm-free samples of each block), `palm_down_samples` (the count of palm-down samples) and `palm_down_strokes` (the count of
finger strokes that have at least one), `palm_change_share`, `palm_change_signed` and `free_block_diff_share`.
`palm_change_share` is `abs(median_palm_down - median_palm_free) / median_palm_free`, and `palm_change_signed` the same
without the absolute value (negative where the finger reads lower with the palm down). `free_block_diff_share` is
`abs(median_palm_free_down1 - median_palm_free_down2) / median_palm_free`. A median of nothing is 0 and so is a share of
nothing: where `median_palm_free` is 0 the three shares are 0.

- **The rule (Z1).** The statement holds where `palm_change_share` is under 0.15, or is no more than `free_block_diff_share`;
  else it fails (a share of exactly 0.15 is not under it).
- **None (Z1).** Where `palm_down_samples` is under 100 or `palm_down_strokes` is under 3, the statement is `none` and its
  line is `s005 none: part 5 had no palm set down beside a drawing finger`: no file, and nothing of it is judged. A count of
  exactly 100 samples or 3 strokes is enough. This comes after the check that part 5 was finished with no wait passed, and
  before the numbers.
- **The numbers of the old rule stay as numbers and are in no check:** `median_down`, `median_up`, `median_down1`,
  `median_up1`, `median_down2`, `median_up2` (the medians of the finger's moving samples of each block, and of each kind's two
  blocks together), `block_diff_down`, `block_diff_up`, `kind_diff`, `kind_diff_share`, `block_diff_share` (as the earlier text
  of this paragraph had them: `block_diff_down` is the absolute difference of `median_down1` and `median_down2`, `kind_diff`
  that of `median_down` and `median_up`, `kind_diff_share` is `kind_diff` over `median_up`, and `block_diff_share` is the
  larger, of the two kinds, of `block_diff_down` and `block_diff_up`, each over `median_up`, 0 where it is 0), then
  `arrival_change_median`, `arrival_change_signed_median`, `resting_arrived`, `stray_noted`, `palm_touching_share_down1`,
  `palm_touching_share_down2`, `palm_first_as_pen`, `palm_arrivals_while_drawing` and `palm_arrivals_cut_short`.
  `palm_touching_share_down1` (and `_down2`) is the share of the finger's moving samples of the block `down1` (`down2`) that
  stand in a scan where a palm is touching (0 of no moving sample); it is no bar any more.
- `palm_pressure_median` is the median `pressure` of the touching samples (any speed) of the palm strokes of the blocks `down1`
  and `down2` (0 where there is none): it says how heavy a palm was tried.
- `heel_down_change_median` (of the slow stroke): for each arrival counted by `palm_arrivals_while_drawing` that is not cut
  short, the median of the finger's `contact` pressures (finger strokes of the block `slow`, any speed) from the arrival to the
  arriving palm stroke's last touching sample (by `rx`, both ends included), against the mean of two medians of the finger's
  pressures: that of the 300 ms before the arrival (from 300 ms before, up to but not including the arrival) and that of the 300 ms
  after that last sample (after it, up to and including 300 ms after). The change is the first less the mean, over the mean, with
  its sign (0 where the mean is 0). An arrival with fewer than 10 finger samples in either of those two windows is left out.
  `heel_down_change_median` is the median of the changes of the arrivals that remain (0 where none does).
- **The note** of the result says in these words (the nouns do not change with the number): `The verdict is over 120 palm-down
  samples in 20 strokes.`, `14 moving samples were palm-first.` and `palm_pressure_median says how heavy a palm was tried.` It
  keeps the sentences that other rules ask of it (the pass of `palms`, the changes under `harness/F.1/`).
- **A pass of the wait `palms` costs this statement nothing** (Y2; the convention "A pass of the wait `palms` in part 5" above
  has the note's sentence and the count of arrivals). Any other wait of part 5 costs the verdict as before.
- `palm_first_as_pen` is the number of `touch` lines of part 5 with `phase` `down` and `pen` 1 whose found contact (as
  statement 4 finds it: the nearest contact of the newest scan not after the line's `rx`, within 8 mm and 25 ms) is of a palm
  stroke: a palm that came down first and was taken for the pen.
- `palm_arrivals_while_drawing` is the number of `event` lines `palm_arrives` of part 5 that are a palm's arrival while the finger
  draws (X2): the event's *arriving contact belongs to a palm stroke*, and a finger stroke of the `slow` block has a touching sample
  whose `rx` is in the 100 ms before the event's (from 100 ms before, up to but not including the event's `rx`). The arriving
  contact's stroke is the event's `stroke` where it has one, and otherwise the `stroke` of the contact with the event's `arriving`
  identifier in the scan whose `rx` is nearest the event's. An event for the finger's own landing, whose arriving contact is of a
  finger stroke, is no arrival, **even where an earlier finger stroke has a sample in the 100 ms before it** (the finger had lifted and
  landed again beside a resting heel). The finger's sample is all that is asked of the finger before the event: how many it has
  after the event is asked below.
- `palm_arrivals_cut_short` is the number of those arrivals that have fewer than three finger samples in the 100 ms after them (the
  finger's touching samples of the `slow` block whose `rx` is from the event's, included, up to but not including 100 ms after it):
  the page's reading was cut off, or the finger lifted. Such an arrival is still counted in `palm_arrivals_while_drawing`, and is left
  out of the two medians below. Three samples are enough; two are fewer.
- The change at an arrival is taken for each of the arrivals counted by `palm_arrivals_while_drawing`, less those that are cut short,
  and for them alone: it is the
  median of the finger's `contact` pressures (finger strokes of the block `slow`, any speed) in the 100 ms from the arrival (from
  it, not after it) less that in the 100 ms before it (from 100 ms before, up to but not
  including the arrival), by `rx`, as a share of the latter (0 where that is 0).
  `arrival_change_median` is the median over those arrivals of the change taken without its
  sign; `arrival_change_signed_median` the median of the changes with their sign (0 where there is none).
- `resting_arrived` counts `touch` lines of part 5 with `phase` `down` and `resting` 1,
  `stray_noted` those with `stray` 1.

**6** (part 6, `tag` `before` or `after`, `touch` lines; `pointer` lines with `held`; the
answer `s006_seen`): `began_before`, `moved_before`, `ended_before`, `cancelled_before`, `began_after`,
`moved_after`, `ended_after`, `cancelled_after` (the `touch` lines whose `phase` is `down`,
`move`, `up`, `cancel`: a touch that ended in `cancel` is not one that ended),
`position_share_in_range` (over all `touch` lines of the part, both `x` and `y` from 0 to
1), `device_width_mm`, `device_height_mm` (the documented device), `pointer_moved_held`,
`pointer_moved_free`, `seen_pointer`, and `sightings` (W7). A pointer's moving is the greatest distance of a
reading from the first of its group, the group being the readings with `held` 1 or those
with `held` 0 of the part. "Has not moved" is a distance of at most 1, "has moved" above 1.
`sightings` is the count of `event` lines `pointer_sighted` of part 6 (and likewise in statements 15 and 16): a key of the
harness, `V`, that the owner presses at any moment while the pad is held in those parts, when the pointer is seen. It costs
nothing: it is in no rule. The note says, for each sighting in the order of the reckoning, what the page was asking: the sentence
`The pointer was sighted while the page was asking: <asking>.` with the event's `asking`.

**7** (part 7, and the strokes of part 1 where the session has them; both paths; hooks are the strokes of part 7 with `tag` `hook`):
`interval_median_ms_documented`, `rate_hz_documented`, `interval_p95_ms_documented`,
`hook_points_median_documented`, `hook_speed_median_documented`, and the same five with
`_private`. The interval is, on the documented path, on `t`; on the private path it is on `rx` (R5: its `t` is a nominal count
that runs 8 ms a scan while 8.18 pass, so the interval and the rate of the private path are those of the time of
receipt; the pairs are still the neighbouring moving samples that `t` gives, and a sample's speed stays on `t`). It is
taken between neighbouring moving samples of one stroke, over every such pair of the
strokes of part 7 and of part 1 together. The points of a hook "in the last 4 mm" are the
samples whose distance along the stroke back from the last is at most 4 mm, the last
included; the speed is the median speed of those that have one. The rate is 1000 over the
median interval, 0 where there is none.

**8** (part 8, `ink` lines, a `clock` line; answer `s008_lag`): `latency_own_median_ms`,
`latency_own_p95_ms` (`frame` minus the line's `t` brought to the application's clock),
`latency_rust_median_ms`, `latency_rust_p95_ms` (`frame` minus `rx`), `lag_seen`. Holds when
`lag_seen` is 0. The note says that the documented path's clock was brought to the
application's by its fastest delivery (the words `fastest delivery`); it quotes the `clock`
line's `offset_ms` and `round_trip_ms` as the page's offset and the round trip it was found by
(the words `round trip`); and it says that the figure ends at the page's frame and leaves out
the screen (the word `screen`).

**The bar beside statement 8 (N6).** The brief's own words for statement 8 name 50 ms for the 95th percentile, "a number for the
lead", and the form gives no rule on it: statement 8 holds where `lag_seen` is 0, as it did. This is where the figure is fixed, as
**`ink_bar_ms`, 50**, and nowhere else is it written as a number. It is the bar that statement 23 holds the ink to (that section
refers to it and does not give it again): the ink *kept up* where the 95th percentile of the time from the application's receipt
of a point to the page's first frame that painted it, the figure that statement 8 has as `latency_rust_p95_ms`, is at most
`ink_bar_ms`. Statement 8's own result, its numbers and its rule do not change.

**9** (part 9, `tap`, `keyhit`; answers `s009_trial_alert_heard`, `s009_alert_sounded`):
`taps_asked`, `taps_reported`, `tap_held_median_ms`, `tap_held_max_ms`, `shift_tap_max_ms`
(800), `keys_pressed`, `keys_same_code` (the `keyhit` lines whose `code` equals their
`key`), and for each `layout` that a `keyhit` names, `keys_pressed_<layout>` and
`keys_same_code_<layout>`; `escape_reported`, `trial_alert_heard`, `alert_sounded`. The
`keyhit` lines of `Escape` are not among the keys' counts. `escape_reported` is 1 when the part
has an `event` `write_mode_ended` with `cause` `escape` and a `keyhit` of `Escape` whose `code`
is `Escape`, each a line of its own, and 0 otherwise. The rule holds when every tap is
reported, `keys_same_code` equals `keys_pressed`, `escape_reported` is 1, the trial alert was
heard and none sounded.

**10** (part 10, `tag` `<place>/rim` or `<place>/inward`, the places `NW`, `N`, `NE`, `E`,
`SE`, `S`, `SW`, `W`; one `ask` for each touch asked, with its `stroke`, and the `touch`
lines): for each place, `<place>_rim_not_resting`, `<place>_rim_missing`,
`<place>_rim_changed`, `<place>_edge_min_mm`, `<place>_inward_not_resting`; and
`rim_bad_total`. A touch is not resting when its `down` line has `resting` 0; it is missing
when its `ask` has `stroke` -1; it changed when it began resting and a later line of its
stroke has `resting` 0. `<place>_edge_min_mm` is the least, over the rim touches that began
not resting, of the distance of the touch from the nearest edge of the pad in mm, -1 where
there is none. A rim touch is bad when it was missing or began resting, and
`rim_bad_total` counts them over all places. The rule holds when `rim_bad_total` is at most
2 and no place has more than 1.

**11** (part 11, `tag` `ring_min`, `ring_full`, `rows`, `choice` lines, and a `layout`
line for `rows`; answers none): for each tag `T`: `T_choices`, `T_right` (`chosen` equals
`target`), `T_withdrawn` (`chosen` empty), `T_first_on_target_share`,
`T_first_touch_median_ms` (of `t_first_ms`), `T_lift_median_ms`, `T_lift_p90_ms` (of
`t_lift_ms`), and the five numbers of the slide (W6, below, for each tag of parts 11, 12 and 13); and
`rows_place_height_pt` (the `row_height_pt` of the `layout`). A choice
withdrawn or cancelled (`chosen` empty) counts among the choices and is not right; the times
(`T_first_touch_median_ms`, `T_lift_median_ms`, `T_lift_p90_ms`, and the times of 12 and 13)
are over the choices that were made, right or wrong, so not over those. The rule
holds when for each tag `T_right / T_choices` is at least 0.95 and `T_lift_median_ms` is
under 1500.

**12** (part 12, `tag` `min`, `full`): for each tag `S`: `S_choices`, `S_right`,
`S_first_on_target_share`, `S_words_crossed_median` (of `crossed`), `S_time_median_ms`,
`S_time_p90_ms` (of `t_lift_ms`), `S_char_height_pt` and `S_word_width_mm` (the `layout`'s of that tag: so
`min_word_width_mm` and `full_word_width_mm`, which **replace** the one `word_width_mm`, no longer given), and the five numbers of the
slide. The `note` quotes the `face` of the `layout` of part 12, as the name the page gave. The rule holds when for each tag the right share is at least 0.9 and the
median time is under 3000.

**13** (part 13, `tag` `mm_small`, `px_small`, `mm_double`, `px_double`): for each tag `T`:
`T_choices`, `T_right`, `T_slid_share`, `T_off_tiles_median`, `T_time_median_ms` (of
`t_lift_ms`), `T_tile_side_mm`, `T_stage_width_pt`, `T_stage_height_pt` (the `layout`'s), and the other four numbers of the slide
(`T_slid_share` is already here).
The rule holds when for `mm_small` and `px_small` alone the right share is at least 0.9
and the median time is under 3000.

**The numbers of the slide (W6), for each tag `T` of parts 11, 12 and 13.** The second sitting asks the owner to touch, keep the
finger down, slide until the light is on the mark, and lift, so that what is measured is a slide and not a blind first touch.
`T_slid_share` is the share, over all the tag's choices, of those whose `slid` is 1. `T_held_median_ms` is the median, over the
choices that were made, of `t_lift_ms` less `t_first_ms`: the time the finger was down. `T_landing_error_median_mm` is the median,
over the choices that were made and have the positions, of the distance in mm between (`first_x_mm`, `first_y_mm`) and
(`target_x_mm`, `target_y_mm`); `T_lift_error_median_mm` the same between (`lift_x_mm`, `lift_y_mm`) and the target.
`T_early_touches` is the number of `event` lines `early_touch` of the part with the tag (both kinds of too soon, X6). None of the five is in a rule, and
the medians of nothing are 0, **but for the two errors** (X8): `T_landing_error_median_mm` and `T_lift_error_median_mm` are given only
where at least one made choice of the tag has its positions, and the two names are absent where none has (a session made before
this round has neither name; a tag whose only choices with positions were withdrawn or cancelled has neither). A median of nothing
would read as a perfect landing. The `layout` lines of these parts (written when the first target of a block is shown and again
whenever the stage's size changes, the rings of part 11 included) are read as before: for a tag the last that has the name.

**14** (part 14; an `ask` of `tag` `slide1` to `slide5` or `pinch1` to `pinch5` for each
asked; `scroll` and `magnify` lines of the same `tag`; the `touch` lines of the part):
`slide1_scroll` and so on for each slide asked, `pinch1_magnify` and so on, `scroll_after_lift`
(the `scroll` lines with `after_lift` 1), `second_finger_cancels` (the `touch` lines with
`phase` `cancel`). The rule holds when each slide has a `scroll` and each pinch a `magnify`.

**15** (part 15, read from its last `start` mark, with `mark` lines `begin` and `end`; `pointer` readings; `touch` lines;
`ask` lines of `tag` `prompt`; `event` lines `write_mode_ended` and `pointer_sighted`; answer `s015_seen`, given by a key
to the question `While the pad was held, before this question appeared, did you see the pointer?`, which the page asks while the pad is
still held, and a `question` line records):
`minutes_held` (`rx` of `end` minus `begin`, over 60000), `pointer_moved_max`,
`minutes_with_touch` (how many of the minutes after `begin`, counted from 0 at the `rx` of
the `begin` mark and not from the session's start, hold a `touch` line), `prompts_asked`, `prompts_answered`, `unasked_ends` (the `write_mode_ended`
lines with `asked` 0 that stand **before the `end` mark**, in the order of the reckoning), `ends_after_end_mark` (the `write_mode_ended`
lines with `asked` 0 that stand after it, a number only, outside the rule), `pointer_seen`, `sightings` (statement 6 has it). The page
asks the question after the `end` mark, with the pad still held, and the idle rule (60 seconds with no touch and no key, a guard that stays)
goes on running while it waits: an owner who is slow to answer may be ended by it, and that end is not a fault of the ten minutes (X5).
`pointer_readings` (Z3) is the number of the part's `pointer` lines whose `rx` stands between the `begin` mark and the `end` mark (the readings of the hold's ten minutes; 0 where there is no pair of marks), and `questions_while_held` (below) is given too; both are outside the rule. **`questions_while_held`** (Z3, statements 15 and 16) is the number of `question` lines of the part that stand between a `write_mode_began` and the next `write_mode_ended` of the part (events whose `part` is the part's, in the order of the reckoning; a `write_mode_began` that no `write_mode_ended` of the part follows is open to the end of its start): the question, not its answer, so that an answer which the idle end overtakes still counts its question, and a question asked after the hold's end is not counted. It is outside the rule.
The rule holds when `minutes_held` is at least 10,
`pointer_moved_max` at most 1, `unasked_ends` 0, every minute from 0 to 9 holds a touch, and
`pointer_seen` is 0.

**16** (part 16, kinds `move`, `resize`, `full_in`, `full_out` as `tag`; an `ask` and its
`touch` lines for each touch asked; a `pointer` reading with `cx`, `cy` for each kind;
four answers `s016_flash_move`, `s016_flash_resize`, `s016_flash_full_in` and `s016_flash_full_out`, each given by a key, 1
or 0, to the question `While the pad was held, before this question appeared, did you see the pointer?` that the page asks
while the pad is still held, after that change and before the next; a `question` line records each; `nativekey` and
`pagekey` lines; the `event` `window_changed`): for each kind `K`: `K_asked`, `K_arrived` (the number of `ask` lines of the tag whose
`stroke` is not -1: a touch asked for and given a number, whether or not a `touch` line says more of it),
`K_unasked_touches` (the `touch` lines of the tag with `phase` `down` whose `stroke` no `ask` of the tag has: a touch that answers no ask,
a number only, outside the rule), `K_parked_distance_pt` (the greatest distance of a reading of the tag from
`cx`, `cy`, over the readings of the tag that have no `per_frame` 1: one with `per_frame` 0 or none is of them; where there is none the number is 0), `K_frame_distance_max_pt`, `K_frame_readings`, `K_frame_gap_max_ms` and `K_reparked_ms`, all four outside the rule: between a change of the window and the move that parks the pointer again it stands where it was parked before, hidden and detached, and that is no fault. The first three are over the readings of the tag with `per_frame` 1, taken in the order of the reckoning: `K_frame_distance_max_pt` is the greatest distance of such a reading from its own `cx`, `cy`, 0 where there is none; `K_frame_readings` is their count; `K_frame_gap_max_ms` is the greatest gap of `rx` between two of them that follow one another (0 where there are fewer than two; across a change of full screen nothing reads the pointer for about 600 ms, and that shows here). `K_reparked_ms` (Z3) is the `rx` of the first `event` `reparked` of the tag (a line of part 16 with `tag` `K` that the application writes with `why`, `cx` and `cy` each time it parks the pointer again) less the `rx` of the `event` `window_changed` of that change (a line of part 16 with `tag` `K` and `change` `K`), and -1 where the tag has no `reparked` event or no `window_changed` event (up to round five it was counted from the first reading at a frame, and so was 0 by construction); and `unasked_ends` (the `write_mode_ended` lines of part 16 with `asked` 0; a number only, outside the rule: if the pad was lost by such an end, the touches asked for after the change do not arrive and the rule fails by that),
`flash_move`, `flash_resize`, `flash_full_in`, `flash_full_out` (the four answers), `pointer_flashed` (1 when any of the four is 1, else 0),
`sightings` (statement 6 has it), and `keys_unheard_after_full_out`: the number of `nativekey` lines of part 16 with `repeat` 0 whose `rx`
is after that of the first `event` `window_changed` with `change` `full_out`, and which no `pagekey` line of the part with
the same `code`, `down` 1 and an `rx` from the key's own to 300 ms after it (300 included) follows: the keys that the web
view did not hear after the exit from full screen (the program needs the same repair, and this number says whether it works;
it is outside the rule). `keys_after_full_out` (Z3) is the number of `nativekey` lines that this count is over (the keys of part 16 with `repeat` 0 after the first `window_changed` of change `full_out`), heard or not, so that a count of 0 unheard can be read against it; it is outside the rule. `questions_while_held` (Z3; as in statement 15) is outside the rule too. A missing answer gives no result: `none: no answer s016_flash_move`, naming the first missing in
the order above. The rule holds when for every kind asked every touch asked arrived
(`K_arrived` at least `K_asked`, and at least 1), every parked distance is at most
1, and `pointer_flashed` is 0 (the four answers are all 0).

**17** (part 17: an `event` `write_mode_ended` with `cause` `sleep`; `pointer` readings of
the ten seconds after waking; `touch` lines of `tag` `retaken`; the events `will_sleep` and `did_wake` with `wall_ms`; answer `s017_seen_moving`):
`ended_at_sleep`, `pointer_moved_after_wake`, `seen_moving`, `touches_arrived`, `between_notices_s` and `asleep_s`, of which
`ended_at_sleep`, `seen_moving` and `touches_arrived` are 0 or 1. The two notices are the last `will_sleep` and the first `did_wake` that follows it (in the order of the
reckoning). **`between_notices_s`** (Z2) is `wall_ms` of the `did_wake` less that of the `will_sleep`, over 1000: the time between the two
notices on the wall clock, which is how long the screen was dark and not how long the machine slept, since the system may wake in the
dark and sleep again with no new notice (one pair of notices can span several sleeps). **`asleep_s`** is the time asleep by the clock that
stops: `between_notices_s` less the difference of the two lines' `rx` (the `did_wake`'s less the `will_sleep`'s) over 1000. `rx`
stands still while the machine sleeps and the wall clock goes on, so the difference of the two is what the machine slept
(a notice pair 84 s apart on the wall and 68.5 s apart on `rx` has `asleep_s` 15.5). Where part 17 has no such pair, or a line of the pair
has no `wall_ms`, the statement is `none` and its line is `s017 none: part 17 has no measure of the sleep`. This comes after the
check that the part was finished with no wait passed and before the numbers. The rule holds when `ended_at_sleep` is 1,
`pointer_moved_after_wake` above 1, `seen_moving` 1, `touches_arrived` 1 and `asleep_s` at least 1: the machine slept (the first
sitting's did not). Any stop of the clock of a second or more is a sleep of the system, far above what two clocks
differ by over a minute (W8 had asked 30 seconds, of the wrong quantity: its purpose was to tell a machine that slept from one that did
not). The note says in these words what was not tried: `Not tried: one unbroken sleep of a minute, standby, a closed lid.`

**18** (part 18, runs as `tag`: `ring` and `stroke`, the planned kills, and `unplanned1`,
`unplanned2`, ..., one for each crash that nobody planned; `pointer` readings of the ten seconds
after the kill; `event` `watcher_helped` where the watcher attached and showed the cursor;
`event` `crash_unplanned` with the `tag` of its run; answers `s018_ring_seen_moving`,
`s018_stroke_seen_moving` and `s018_unplanned1_seen_moving` and so on): for each run `R`:
`R_pointer_moved`, `R_pointer_moved_after_help`, `R_watcher_helped`, `R_watcher_worked`,
`R_seen_moving`; and `unplanned_samples` (the `event` lines `crash_unplanned`). The readings
of a run before its `watcher_helped` (by `rx`; all of them where there is none) are the first
group, the ones after it the second; `R_pointer_moved` is the greatest distance of a reading
of the first group from the first of that group, `R_pointer_moved_after_help` the same for the
second group, from the first of that group (0 where there is none). An unplanned run's
`_seen_moving` is given only when its answer is. Both planned runs are needed for a result.
The rule holds when for both planned runs the pointer moved (above 1), the watcher did not
help, and the answer is 1; the unplanned runs are further samples and are not in the rule.

**23** (part 19, "The brush"; the lines `brush`, `brush_set`, `brush_clear`, `brush_redrawn`, `brush_kept`, `ink`, `clock`, `contact` and `pressure`
of the part; answers `s023_lag`, `s023_right`, `s023_seen`, given by a key to the questions `Did the ink trail behind your finger?`,
`Is this how the brush should look?` and, while the pad is still held, `While the pad was held, before this question appeared, did
you see the pointer?`, each recorded by a `question` line; the order of the answers below is that order). Part 19 is the last part
of the sheet's order and the last of the session's lines: a whole session has nineteen parts; `--parts 19` alone is a session of
chosen parts like any other. The statement reads the part from its last `start` mark, as every part but 18, and is given only
where the part was finished with no wait passed (the convention above).

*A point* is a `brush` line of the part; *the points of a stroke* are the `brush` lines of one `stroke`, in the order of the
reckoning; the position of a point in mm is `x` times the `width_mm` and `y` times the `height_mm` of the documented device, as
everywhere. A point is *moving* when it has a point before it in its stroke and its speed from that point, by the convention above
(the distance in mm over the difference of their `t`, times 1000), is above 20 mm/s. **The statement holds** where all of the four rules below hold and `ink_before_receipt` is not more than one in a hundred of
`ink_points` (that is, `100 x ink_before_receipt` is at most `ink_points`: exactly one in a hundred is not more). It **fails** where a
verdict is given and it does not hold. **The four rules:**

- `force_share` is at least 0.95: of the moving points of the part, the share whose `force` is not -1 (0 where there is no moving
  point). A share of exactly 0.95 holds.
- The ink kept up: `ink_p95_ms` is at most `ink_bar_ms`, the bar that statement 8's section gives (it is not given again here).
  `ink_p95_ms` is the 95th percentile of `frame` less `rx` over the `ink` lines of the part; `ink_median_ms` is their median. No
  `ink` line makes both 0, which is within the bar, and that is why two more numbers are counted (N12): `ink_points`
  is the number of `ink` lines of the part, and `ink_before_receipt` the number of those whose `frame` is less than their `rx` (a
  frame that stands before the point's receipt, as a wrong clock offset would give; a `frame` equal to the `rx` is not before it).
- `lag_seen` is 0: the owner's answer `s023_lag`.
- `g_mismatch` is 0: the number of points whose logged `g` or `g_full` is not within 0.001 of what the rule of "The brush's width
  (N3, as round eight's R1 to R5 changed it)" gives, reckoned again by the reckoning from the form's words alone, over the points of each stroke
  in order, from the logged `t` and `x`, `y` (in mm) and `force` (-1 meaning none) and each point's own `full`. It is counted over the `brush` lines
  grouped by `stroke` and over the `brush_redrawn` lines grouped by (`redraw`, `stroke`), as that section's "Where the page works the widths out
  again" says (R2). A difference of exactly 0.001 is within; a point whose line lacks `g` or `g_full`, or has one that is no number, or lacks `full`, or
  has one that is no number or not above 0, is a mismatch, counted once. The reckoning does not import the application's code.

**None.** Where the part is not in the session the line is `s023 none: no part 19 in the session`; where it was not finished, or
had a wait passed, the lines of the convention above; then, in the order `s023_lag`, `s023_right`, `s023_seen`, `s023 none: no
answer s023_lag` naming the first that is missing; then, where the `strokes` of the part's `brush_kept` lines add up to under 20
(strokes kept at a Return), `s023 none: part 19 kept fewer than 20 pen strokes` (exactly 20 is enough; N13: the eight characters hold 33
strokes as printed, so a fair sitting is not `none` for one character joined in fewer strokes or one Return on a cleared stage); then,
where `ink_points` is under nine tenths of `brush_points` (the part's `brush` lines), `s023 none: part 19 painted fewer points than it
drew` (N12). The test is made in whole numbers, `10 x ink_points < 9 x brush_points`: exactly nine tenths is enough, and no `ink` line at
all is `none` wherever the part has a `brush` line. A part that has no `brush` line is not `none` for this. The order of the
reasons is the one written here, the first that applies being the one printed. `none` writes no file.

**The numbers** (every number of the result, those of the four rules among them: `force_share`, `ink_median_ms`, `ink_p95_ms`, `lag_seen` and `g_mismatch`, and `ink_points` (in the `none` above) and `ink_before_receipt` (in the verdict, beside the four rules); the others
stand beside the verdict and are in none of it. The medians, percentiles and
shares are of nothing 0, the percentiles are by linear interpolation as above):

- `strokes_kept` (the sum of `strokes` over the part's `brush_kept` lines, the page's own count) and `characters_kept` (the number
  of `brush_kept` lines whose `strokes` is 1 or more); `brush_points` (the part's `brush` lines) and `brush_strokes` (the distinct
  `stroke` among them).
- `kept_weight_1`, `kept_weight_2`, `kept_weight_3` (how many `brush_kept` lines have that `weight`, whatever their `strokes`) and
  `kept_ends_thin`, `kept_ends_full` (how many have that `ends`); and (R6) `kept_full_120`, `kept_full_200`, `kept_full_320` (how many have that `full`;
  a line with another `full`, or none, is in none of the three).
- `redrawn_points` (R2): the number of the part's `brush_redrawn` lines.
- `right` and `seen` (the answers; `lag_seen` stands beside them).
- Of the force of the moving points that have one (`force` not -1): `force_median`, `force_p90`, `force_p95`, `force_max`, and
  `force_at_full_share` (the share of them whose `force` is 85 or more: 85 was `force_full` of the first three sittings and the number stays
  at it, so that the sittings can be set side by side; it is not the share at the `full` that stood).
- `click_strokes`: the number of distinct strokes, other than -1, that a `pressure` line of the part with `stage` 1 or more is for.
- `age_ms_median` and `dist_mm_median`: of the `age_ms` and the `dist_mm` of the part's `brush` lines, leaving out the lines where
  it is -1.
- `width_median_mm`, `width_p05_mm`, `width_p95_mm`: for each stroke of 3 points or more, its *middle width at weight 2 with
  thinning ends*: `0.15 + (3.8 - 0.15) x g` (round eight, R1; it was `1.1 + (3.8 - 1.1) x g`), with the logged `g` of the stroke's point of index `n // 2` (counting from 0, in the
  order of the reckoning, `n` the stroke's points). The median and the 5th and 95th percentiles of these over the strokes.
- `frame_ms_median`: the median of the differences between neighbouring values of the distinct `frame` of the part's `ink` lines,
  sorted (0 with fewer than two): about 16.7 for sixty frames a second and 33.3 for thirty.
- `second_contact_scans`: the number of distinct `scan` among the part's `contact` lines (read as contacts are, in write mode and
  in touching states) that has two or more such lines.
- `ink_median_ms`, `ink_p95_ms` (above), `force_share`, `g_mismatch`, `lag_seen`.
- `ink_points` and `ink_before_receipt` (N12, above), given in every result whatever its verdict. `ink_points` is in the `none` above
  and `ink_before_receipt` in the verdict: the only two numbers of this list that are in the verdict and are not of the four rules.

**The note** has, in these words, `The weight kept most often was W and the ends kept most often were E.` with `W` the weight 1, 2
or 3 of most `brush_kept` lines (the least on a tie) and `E` `thin` or `full` (`thin` on a tie), and then, as a sentence of its own, `The force taken as full kept most often was V.` with `V` the `full` 120, 200 or 320 of most `brush_kept` lines
(the least on a tie; R6), and the sentences that other rules
ask of it (the changes under `harness/F.1/`). Where no `brush_kept` line is read the first sentence is left out, and where none of them has a `full` the second is.

## The brush's width (N3, as round eight's R1 to R5 changed it)

**The file, and how it is tried.** The rule of the brush's width is one pure function in `harness/F.1/app/src/brush.rs`. Pure
means that the file uses `std` and nothing else, names nothing of the crate (`crate::`, `super::`), has no `extern` and no `unsafe`
and makes no call on the system, so that `rustc --edition 2024 --test` compiles a file that takes it in by its path and nothing
more. `acceptance/F.1/tool/rust/brush_rule.rs` does that (`#[path = "../../../../harness/F.1/app/src/brush.rs"] mod brush;`) and
`acceptance/F.1/tool/test_brush.py` compiles and runs it in a folder outside the tree, as `test_places.py` does for `places.rs`;
the application declares the module in `lib.rs` (`pub mod brush;`) and the application and the log use the one function (the page keeps a copy of the rule of its own, below). The items that
the file gives, and the tests use, are these, with the constants at their values (round eight changed `FORCE_FULL`, gave `Point` a
field `full`, and added `FORCE_FULLS`, `BRUSH_GAMMA`, `BRUSH_HAIR_MM`, `WEIGHT_HI_MM` and `width_mm`):

    pub const BRUSH_STEP_CAP_MS: f64 = 50.0;    // brush_step_cap_ms
    pub const BRUSH_FIRST_DT_MS: f64 = 8.0;     // the time counted for a stroke's first point
    pub const FORCE_FULL: f64 = 120.0;          // force_full as the part starts (R11; was 85 up to round seven and 200 in round eight's first build)
    pub const FORCE_FULLS: [f64; 3] = [120.0, 200.0, 320.0];  // the three values of force_full, in the order of the key F
    pub const BRUSH_NO_FORCE: f64 = 0.6;        // brush_no_force, a SHARE and not a force
    pub const BRUSH_RISE_MS: f64 = 10.0;        // brush_rise_ms
    pub const BRUSH_FALL_MS: f64 = 10.0;        // brush_fall_ms, ends that thin
    pub const BRUSH_FALL_FULL_MS: f64 = 80.0;   // brush_fall_ms, ends that stay full
    pub const BRUSH_SPEED_MS: f64 = 30.0;       // brush_speed_ms
    pub const BRUSH_FAST: f64 = 250.0;          // brush_fast, mm/s
    pub const BRUSH_GAMMA: f64 = 0.7;           // the power that the followed force share is raised to
    pub const BRUSH_HAIR_MM: f64 = 0.15;        // the width of a touch with no force, in every weight
    pub const WEIGHT_HI_MM: [f64; 3] = [2.9, 3.8, 5.0];       // the greatest width of weights 1, 2, 3 (key 2 is the start)

    #[derive(Clone, Copy, Debug, PartialEq)]
    pub struct Point { pub t: f64, pub x_mm: f64, pub y_mm: f64, pub force: Option<f64>, pub full: f64 }
    #[derive(Clone, Copy, Debug, PartialEq)]
    pub struct Width { pub g: f64, pub g_full: f64 }
    /// The widths of the points of one stroke, in order: one for each point, none for none.
    pub fn widths(points: &[Point]) -> Vec<Width>
    /// A width in mm of the pad: BRUSH_HAIR_MM + (hi_mm - BRUSH_HAIR_MM) x g.
    pub fn width_mm(hi_mm: f64, g: f64) -> f64

`t` is in ms (the touch's own time, the `t` of the log line), `x_mm` and `y_mm` are the place in mm of the pad, `force` is the
device's number as the `contact` line has it, `None` for none (the log's -1), and `full` is the force taken as full *at that point*
(the value of the key F when the point came: 120, 200 or 320; the function takes any number above 0). **A weight is its greatest
width alone**: `hi` is 2.9 mm for weight 1, 3.8 for weight 2 (the start) and 5.0 for weight 3, the keys 1, 2, 3 as before, and the
width of the pad's brush at a point is `width_mm(hi, g)`, that is `0.15 + (hi - 0.15) x g` mm of the pad, with `g` for ends that thin and
`g_full` for ends that stay full. A `g` of 0 is the hair, 0.15 mm, so that a touch with almost no force leaves a trace; a `g` of 1 is `hi`.
The round-seven pair `lo`, `hi` (0.8 to 2.9, 1.1 to 3.8, 1.4 to 5.0) is gone.

**The rule**, for the points of one stroke in order (round eight, R1: steps 2 and 5 are changed, step 6 is new, and the rest is as it was):

1. `dt` of a point is the time since the stroke's point before, never counted as more than `brush_step_cap_ms` (50) (the pad sends
   nothing while the finger is still, so after a pause the width picks up where it left off); for the first point it is 8 (it has
   no effect: nothing is followed at the first point).
2. The *raw share* of a point is `min(1, force / full)` with the point's own `full`. A point with no force takes the last *force* the
   stroke had (and so that force over its own `full`, which is not the last raw share when `full` changed in between), and the raw
   share 0.6 (`brush_no_force`) if the stroke has had none. **The stroke's first point is read before the
   finger has settled: it takes the raw share of the second point when that arrives, and until then its own** (a stroke of one point
   keeps its own; a stroke so far of two or more has the first point at the second's). The second point's share is its own, or, with
   no force, the last force's over the second's `full`, which is the first point's own force where it had one.
3. `F` follows the raw share: `F += (1 - exp(-dt / tau)) x (raw - F)`, with `tau` `brush_rise_ms` (10) where the raw share is above
   `F`, and `brush_fall_ms` where it is below (equal: `F` does not change). `brush_fall_ms` is 10 for ends that thin and 80 for ends
   that stay full. The two are followed side by side, each from its own `F`. At the first point `F` is the raw share.
4. `v`, the speed, is the distance in mm from the point before (both axes) over the *uncapped* time between the two points, times
   1000, in mm/s (0 at the first point, and 0 where the time between is not above 0). `V` follows it with the time constant
   `brush_speed_ms` (30) over the capped `dt`: `V += (1 - exp(-dt / 30)) x (v - V)`, from `V` 0 at the first point. `S = min(1,
   V / brush_fast)` with `brush_fast` 250.
5. `g = F^0.7 x (1 - 0.4 S)`, with the `F` of thinning ends, and `g_full` the same with the `F` of full ends and the same `S`
   (`BRUSH_GAMMA` 0.7: the share that light pressure gives is raised, so that a tenth of the force is already a fifth of the way up;
   there is no floor under `g`: round seven's `(0.4 + 0.6 F)` is gone, and a `F` of 0 gives a `g` of 0).
6. The width in mm of the pad at the point is `width_mm(hi, g)` for the weight's `hi`, or with `g_full`. That is the width the rule gives and the log holds. The page
   draws no piece of a stroke narrower than one point of the screen (two pixels on a Retina display), so a width under that is drawn at that one; the logged
   `g` and `g_full`, and the widths that the page's copy of the rule works out again, are always the rule's.

Two consequences the tests rely on: `g` and `g_full` are equal at every point of a stroke that only rises or holds, and differ
only from the first fall on; and the widths of a stroke so far equal those of the whole stroke from the second point on.

**One stroke, worked by hand, at `full` 200.** Force and time are those of the stroke; `raw` is the share after rule 2 (point 0 takes
point 1's 0.255). Point 6 comes 100 ms after point 5: its `dt` is 50 and its `v` is over 100 ms. Distances: 0.5 (point 1), 1.0, 1.0, 3.75
(2.25 across and 3.0 up), 3.75, 1.0, 0.5, 0.5 mm. `v`, `V` and `S` are the same as in round seven (they do not depend on force); `F`
and `g` are new.

| i | t | x, y (mm) | force | full | raw | F (thin) | F (full) | v | V | S | g | g_full |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 10, 20 | 8.5 | 200 | 0.255000000 | 0.255000000 | 0.255000000 | 0.000000000 | 0.000000000 | 0.000000000 | 0.384218371 | 0.384218371 |
| 1 | 10 | 10.5, 20 | 51 | 200 | 0.255000000 | 0.255000000 | 0.255000000 | 50.000000000 | 14.173434471 | 0.056693738 | 0.375505261 | 0.375505261 |
| 2 | 20 | 11.5, 20 | 85 | 200 | 0.425000000 | 0.362460495 | 0.362460495 | 100.000000000 | 38.502578520 | 0.154010314 | 0.461177983 | 0.461177983 |
| 3 | 30 | 12.5, 20 | 170 | 200 | 0.850000000 | 0.670644239 | 0.670644239 | 100.000000000 | 55.935171990 | 0.223740688 | 0.688376864 | 0.688376864 |
| 4 | 40 | 14.75, 23 | none | 200 | 0.850000000 | 0.784018703 | 0.784018703 | 375.000000000 | 146.380060628 | 0.585520243 | 0.645861306 | 0.645861306 |
| 5 | 50 | 17, 26 | 25.5 | 200 | 0.127500000 | 0.369019734 | 0.706875722 | 375.000000000 | 211.186655218 | 0.844746621 | 0.329502860 | 0.519355363 |
| 6 | 150 | 18, 26 | 17 | 200 | 0.085000000 | 0.086913710 | 0.417866087 | 10.000000000 | 47.999250787 | 0.191997003 | 0.166977580 | 0.501213025 |
| 7 | 160 | 18.5, 26 | none | 200 | 0.085000000 | 0.085704015 | 0.378753291 | 50.000000000 | 48.566400544 | 0.194265602 | 0.165184802 | 0.467432344 |
| 8 | 170 | 19, 26 | 8.5 | 200 | 0.042500000 | 0.058393869 | 0.339242488 | 50.000000000 | 48.972781103 | 0.195891124 | 0.126188583 | 0.432434321 |

Worked at point 2: `F` is 0.255 and the raw share 0.425 is above it, so `tau` is 10 and `dt` 10: `F = 0.255 + (1 - e^-1) x 0.17 = 0.362460`;
`V = 14.1734 + (1 - e^(-1/3)) x (100 - 14.1734) = 38.5026`; `S = 0.154010`; `g = 0.362460^0.7 x (1 - 0.4 x 0.154010) = 0.461178`.
Worked at point 5, a fall: the raw share 0.1275 is below `F` 0.784019, so for thinning ends `F = 0.784019 + (1 - e^-1) x (0.1275 - 0.784019)
= 0.369020`, and for full ends `tau` is 80 and `F = 0.784019 + (1 - e^(-1/8)) x (0.1275 - 0.784019) = 0.706876`. Worked at point 6, the pause:
`dt` is 50 (not 100), so the thinning `F` falls by `1 - e^-5` of the way to 0.085 (0.086914) and the full `F` by `1 - e^(-5/8)` (0.417866);
`v` is 1.0 mm over 100 ms, 10 mm/s (20 over the capped time would be wrong), and `V` falls toward it over the capped 50 ms:
`V = 211.1867 + (1 - e^(-5/3)) x (10 - 211.1867) = 47.9993`.

**The same stroke with the force taken as full changed halfway** (an example of the rule, which takes any `full` at each point, and not of the key's order: the key goes from 120 to 200 to 320). `full` is 200 at
points 0 to 4 and 120 at points 5 to 8. Points 0 to 4 are as above. From point 5 each raw share is the force (or the last force, 17
at point 7) over 120.

| i | t | x, y (mm) | force | full | raw | F (thin) | F (full) | v | V | S | g | g_full |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 10, 20 | 8.5 | 200 | 0.255000000 | 0.255000000 | 0.255000000 | 0.000000000 | 0.000000000 | 0.000000000 | 0.384218371 | 0.384218371 |
| 1 | 10 | 10.5, 20 | 51 | 200 | 0.255000000 | 0.255000000 | 0.255000000 | 50.000000000 | 14.173434471 | 0.056693738 | 0.375505261 | 0.375505261 |
| 2 | 20 | 11.5, 20 | 85 | 200 | 0.425000000 | 0.362460495 | 0.362460495 | 100.000000000 | 38.502578520 | 0.154010314 | 0.461177983 | 0.461177983 |
| 3 | 30 | 12.5, 20 | 170 | 200 | 0.850000000 | 0.670644239 | 0.670644239 | 100.000000000 | 55.935171990 | 0.223740688 | 0.688376864 | 0.688376864 |
| 4 | 40 | 14.75, 23 | none | 200 | 0.850000000 | 0.784018703 | 0.784018703 | 375.000000000 | 146.380060628 | 0.585520243 | 0.645861306 | 0.645861306 |
| 5 | 50 | 17, 26 | 25.5 | 120 | 0.212500000 | 0.422749981 | 0.716863485 | 375.000000000 | 211.186655218 | 0.844746621 | 0.362395664 | 0.524481285 |
| 6 | 150 | 18, 26 | 17 | 120 | 0.141666667 | 0.143560591 | 0.449547337 | 10.000000000 | 47.999250787 | 0.191997003 | 0.237258088 | 0.527520280 |
| 7 | 160 | 18.5, 26 | none | 120 | 0.141666667 | 0.142363403 | 0.413370405 | 50.000000000 | 48.566400544 | 0.194265602 | 0.235639516 | 0.496943296 |
| 8 | 170 | 19, 26 | 8.5 | 120 | 0.070833333 | 0.097147775 | 0.373121238 | 50.000000000 | 48.972781103 | 0.195891124 | 0.180204648 | 0.462229828 |

**The table of R5: force 0, 20, 60, 200 and 400, at rest and at 250 mm/s, for each weight and each `full`.** One stroke of six points 10 ms apart,
every point at one force and one `full`. At rest the six points stay in one place. At 250 mm/s they move 2.5 mm along the pad's width in each 10 ms.
The figures are those of the sixth point. Because the force is steady, the first point takes the second's share and `F` never moves, so `g` and `g_full` are
equal and, at rest, are `min(1, force / full)^0.7` at every point; at 250 mm/s `V` has had five steps of 10 ms toward 250, `V = 250 (1 - e^(-5/3))
= 202.78`, `S = 0.811124` and `g` is the rest value times `1 - 0.4 S = 0.675550`. The widths are `0.15 + (hi - 0.15) x g` for the
`hi` of each weight (2.9, 3.8, 5.0 mm). Force 0 is the hair, 0.15 mm, in every weight, still or fast. At rest, force 200 at a `full` of 120 or of 200, and force 400 at
any `full`, are the weight's greatest width.

`full` 120:

| force | g at rest | g at 250 mm/s | weight 1 at rest | weight 2 at rest | weight 3 at rest | weight 1 at 250 | weight 2 at 250 | weight 3 at 250 |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.000000000 | 0.000000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 |
| 20 | 0.285294977 | 0.192731090 | 0.934561186 | 1.191326664 | 1.533680636 | 0.680010498 | 0.853468479 | 1.084745788 |
| 60 | 0.615572207 | 0.415849953 | 1.842823568 | 2.396838554 | 3.135525202 | 1.293587370 | 1.667852327 | 2.166872270 |
| 200 | 1.000000000 | 0.675550241 | 2.900000000 | 3.800000000 | 5.000000000 | 2.007763163 | 2.615758380 | 3.426418670 |
| 400 | 1.000000000 | 0.675550241 | 2.900000000 | 3.800000000 | 5.000000000 | 2.007763163 | 2.615758380 | 3.426418670 |

`full` 200:

| force | g at rest | g at 250 mm/s | weight 1 at rest | weight 2 at rest | weight 3 at rest | weight 1 at 250 | weight 2 at 250 | weight 3 at 250 |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.000000000 | 0.000000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 |
| 20 | 0.199526231 | 0.134789994 | 0.698697137 | 0.878270745 | 1.117702223 | 0.520672483 | 0.641983477 | 0.803731470 |
| 60 | 0.430511620 | 0.290832229 | 1.333906956 | 1.721367414 | 2.237981358 | 0.949788629 | 1.211537635 | 1.560536310 |
| 200 | 1.000000000 | 0.675550241 | 2.900000000 | 3.800000000 | 5.000000000 | 2.007763163 | 2.615758380 | 3.426418670 |
| 400 | 1.000000000 | 0.675550241 | 2.900000000 | 3.800000000 | 5.000000000 | 2.007763163 | 2.615758380 | 3.426418670 |

`full` 320:

| force | g at rest | g at 250 mm/s | weight 1 at rest | weight 2 at rest | weight 3 at rest | weight 1 at 250 | weight 2 at 250 | weight 3 at 250 |
|---|---|---|---|---|---|---|---|---|
| 0 | 0.000000000 | 0.000000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 | 0.150000000 |
| 20 | 0.143587294 | 0.097000431 | 0.544865060 | 0.674093624 | 0.846398378 | 0.416751186 | 0.504051574 | 0.620452092 |
| 60 | 0.309813894 | 0.209294851 | 1.001988209 | 1.280820713 | 1.652597386 | 0.725560840 | 0.913926206 | 1.165080027 |
| 200 | 0.719641189 | 0.486153778 | 2.129013268 | 2.776690338 | 3.640259764 | 1.486922891 | 1.924461291 | 2.507845825 |
| 400 | 1.000000000 | 0.675550241 | 2.900000000 | 3.800000000 | 5.000000000 | 2.007763163 | 2.615758380 | 3.426418670 |

**The edges** that `brush_rule.rs` tries, each with its own literals: no points (no widths); one point (force 100 at `full` 200 gives
0.5^0.7 = 0.615572, 20 gives 0.1^0.7 = 0.199526, 400 gives 1.0, 0 gives 0, none 0.6^0.7 = 0.699368, and 60 at `full` 120 gives the same 0.615572 as
100 at 200); a first point that takes its second's share (20 then 200: the first is 1.0; none then 40: the first is 0.2^0.7 =
0.324131); the stroke so far equal to the whole from the second point on; a gap of 40 ms against 50, 60 and 1000 ms (the last three alike); the speed over a pause of
1000 ms taken over the whole second; no force at all (0.6^0.7, so g 0.699368 where still); a point with no force after 100 (0.5) and
after 40 (0.2) and not at 0.6; force above `full` (200, 400 and 800 alike); the two ways, equal on a rise and apart from the fall on;
force 0 at every point (g 0); the force taken as full changing halfway (the second worked stroke); and the table above.

**What the log holds of it.** The application calls this one function; the page does not, but keeps a copy of the rule of its own, written again from the sentences above, which the `brush_redrawn` lines below hold to the rule. The `brush` line of each point carries the
`full` and the `g` and `g_full` that the function gives for the whole stroke (the line of the first point is written once the second has come, see the row of
`brush`). The reckoning writes the rule again in Python from the sentences above, and the two are held together by `g_mismatch`.

**Where the page works the widths out again, and how `g_mismatch` counts it (R2).** The application gives each point the `full` that stood
when the point came and sends the page its `g` and `g_full`. When the owner presses F, the page takes `full` to the next of `FORCE_FULLS`
(120 to 200 to 320, and from 320 back to 120; the part starts at 120, `FORCE_FULL`, so that the first press gives 200), writes a `brush_set` line, and works the widths of every point of every stroke on the stage
out again with its own copy of the rule, from the forces it holds and the new `full` for every point, and draws the stage again with them; it keeps
the new `full` for the strokes that follow, and the application is told it, so that the `full` of its next point and its `g` are the new one's.
A redraw by the key 1, 2, 3 or E works no width again (the page holds both `g` and `g_full` and the weight is a width) and logs no `brush_redrawn` line.
The page writes, for each point it works out again, one `brush_redrawn` line (above), so that the page's rule, and not only the application's, is reckoned.
**`g_mismatch` is the number of points where the logged `g` or `g_full` is not within 0.001 of what the rule gives, counted over two kinds of line:** the
`brush` lines of the part, grouped by `stroke`, and the `brush_redrawn` lines of the part, grouped by (`redraw`, `stroke`), so that each press of F is a
fresh reckoning of every stroke of the stage and no stroke's points of one redraw are mixed with another's. In each group the points are in the order of the
reckoning and the rule is applied to their logged `t`, `x`, `y` (in mm, as everywhere) and `force` (-1 for none), each point with the `full` of its own line (so a stroke whose `full`
changed between two points is reckoned with the two). A point is also a mismatch where its line lacks `full`, where `full` is no number or is not above 0
(the point is then reckoned at 120, the start `FORCE_FULL`, and the points after it in its stroke follow from that), or where `g` or `g_full` is missing or no number; a point counts once whatever it lacks. A
`brush_redrawn` line is no touch and no point: `brush_points`, `brush_strokes`, `force_share` and the other numbers of statement 23 are over the `brush` lines alone, and
`redrawn_points` (the `brush_redrawn` lines of the part) is a number of its own.

**A stroke's first point (N16, R10).** The reader names the pen's contact only while the documented pen is down, so a landing has no force of
its own, and the application's first `brush` line of a stroke is written when the second point has come (or when the stroke ends). What the page
draws of a stroke's first point, by the stroke's state:

- A stroke of **one point that has not ended** is drawn at the hair: a disc `BRUSH_HAIR_MM` (0.15 mm of the pad) wide, never under one point of the screen
  (step 6 above), whatever the weight and the ends. It is not drawn at the share of no force, which would be a blob where the owner's finger has only
  landed. This holds for a point that came with a force as for one that came without.
- When the stroke's **second point comes**, the first point is settled: the stroke is drawn as the rule has it from then on, the first point at the
  second's share (rule 2), and no longer at the hair.
- A stroke that **ends with no point that carries a force** (a tap: a dot is a stroke of a character, and its two points, the landing and the lift, have none, or the
  stroke is ended with one point alone) is drawn as a disc at the share of no force (`brush_no_force`, 0.6, so `g` of 0.6^0.7 at rest), as the rule has it.
- Where the reader does not run at all, every point of every stroke comes with no width and no `brush` line is written for it. A point is then drawn at the rule's
  value for no force (the same share of 0.6), and a stroke of one point that has not ended is drawn at the hair as above.

The log, the rule, the reckoning and `g_mismatch` do not change for this sentence: it says what the page draws, which only the page's own drawing shows. It is tried
by `test_s019_r10_*` in `acceptance/F.1/tool/test_page_landing.py`, which runs the page's file in `node` against a made-up page that records what is drawn.


## The page's and the sheet's words of part 19 (N5, N8, N10)

`acceptance/F.1/tool/test_page_brush.py` reads these as text, in the manner of `test_page.py` (the markup taken out, the white space
made one space): only what this section fixes is tried, and the rest of the wording is the builder's. Nothing is started.

**The page.** Part 19's screen is `harness/F.1/app/page/parts/p19.js`, registered as part 19 and loaded by `index.html` after
`parts/p17.js` and before `start.js`, as the other parts are.

- The eight characters stand in that file in the brief's order, `十 三 小 口 日 永 好 我`, as one string or as a list of eight (the test
  takes quotes, commas, brackets and spaces out and looks for `十三小口日永好我`), and the ninth step's words, `Write anything you
  like`, stand after them. Each step ends with Return.
- The screen names each key in a `<kbd>` element: `1`, `2`, `3`, `E`, `F` (round eight, R2), `Space` and `Return`, with what each does in words (weight, ends,
  the force taken as full, clears the stage, goes on). The sentence of `F` is, in these words, after its element: `steps the force taken as full through 120, 200 and 320`
  (so that the plain text reads `F steps the force taken as full through 120, 200 and 320`).
- **The first screen says what F is for (R11).** After the sentence of `F`, the first screen holds, whole and in these words, `If your ordinary strokes look too thin or too thick, press F: the foot shows the force taken as full.`
- The three weights are written in millimetres of the pad, in these words and no others (round eight, R1: a weight is its greatest width alone, so the
  words `0.8 to 2.9 mm`, `1.1 to 3.8 mm` and `1.4 to 5.0 mm` are gone from the page and from the fourth sitting's section of the sheet; the third sitting's section is the
  record of that sitting and keeps them): `up to 2.9 mm`, `up to 3.8 mm`, `up to 5.0 mm`.
- The foot shows the weight, the ends and the force taken as full, all in force, in words: its text holds `Weight`, `Ends` and `Full at` (round eight, R2:
  the number follows `Full at`, which is 120, 200 or 320, 120 at the start), and names the ends `thinning` and `full`. The three values 120, 200 and 320 stand in `p19.js`.
- The character is shown through the text section (`h.say`, or the prompt that `h.padStage` is given), which stands above the stage in
  `index.html` (the section `text` before the section `stage`), and never as a mark or any element inside the stage: nothing of it
  can lie under the ink. The element of the character carries `lang="zh-Hans"` (or `zh`), so that the system's own Chinese font is
  taken, and the page declares no font file: no `@font-face` anywhere in it.
- The three questions are asked in the part, in this order, by name and in these words: `s023_lag` `Did the ink trail behind your
  finger?`, `s023_right` `Is this how the brush should look?`, `s023_seen` `While the pad was held, before this question appeared, did
  you see the pointer?`. The part uses `h.padStage`, as parts 11 to 13 do.
- **The key F (round eight, R2), natively.** `harness/F.1/app/src/keys.rs` gives the page the key `F` by name in part 19 alone, as it gives `E`: by the
  function `brush_key`, which returns `Some("E")` for the key of virtual code 14 and `Some("F")` for the key of virtual code 3 and only while the part is part 19
  (`crate::force::PART`), and `None` otherwise. `page_key`, whose keys every part has, does not name `F`; and `armable` keeps its `3 => "F"` for the parts that arm that key, so that
  in every part but 19 the key is what it was. `test_s019_r2_*` in `acceptance/F.1/tool/test_keys_brush.py` reads the file as text (the function bodies, the code of each key as a
  literal or as a `const` of this file) and starts nothing. What the page does with the key (the step of `full`, the line, the redraw) is the rehearsal's to show.
- No key of part 19 sounds the system's alert: tried by hand at the sitting (statement 9's concern), not by a test.
- **What a fair sitting is (N13).** The part's first screen, `p19.js`, holds these three sentences, each whole in the text and in these
  words: `Write each character whole.` `Press Return while the writing is still on the stage.` `On the free page, write a good deal.`
  The sheet's section for the third sitting holds the same three, in the same words.
- **The heel (N14).** The sheet's old sentence, `your hand as it would be to write on paper`, invited the heel of the hand onto the glass,
  where it is the pen whenever it lands first and the finger then draws nothing. It is gone from the sheet and the page: neither holds
  the words `as it would be to write on paper`. The sheet's section for the third sitting holds, whole, `Sit and hold your hand as you
  did in the earlier sittings, with the heel of your hand off the trackpad; if no ink comes, lift the whole hand and touch again.`
  The part's first screen holds its second half whole, as a sentence of its own: `If no ink comes, lift the whole hand and touch again.`

**The sheet** (`harness/F.1/README.md`, N8 and N10).

- The table of the parts gains a row `| 19 |` after the row of 17, whose words name the brush.
- A section whose heading begins `## The third sitting` gives, in this order: that it is part 19 alone and takes about five minutes
  (`five minutes`); that the adapter is to be plugged in (`adapter`); to sit as you write (`sit`); the keys of the part, each in a
  `<kbd>` element or in backticks (`1`, `2`, `3`, `E`, `Space`, `Return`); and the one command, given whole from the top folder of the
  repository, on a line indented four spaces:

      harness/F.1/app/target/debug/f1-harness --hold-the-pointer --session session-3 --parts 19

  The section holds no other line that starts the harness, no `cd`, no `mkdir`, no `reckon.py` and no `python3`: it asks the owner to
  make no folder and to run no reckoning. It says that the harness prints the session folder's full path as its last line, and that,
  when the part is done, the owner is to tell the lead, who copies the session's folder out of the repository and reckons it.
- **The fourth sitting (round eight, R7).** A section whose heading begins `## The fourth sitting` follows the third sitting's, which stays as the record of
  that sitting and is not changed. It gives, in this order: that it is part 19 alone and takes about five minutes (`five minutes`); that the adapter is to be
  plugged in (`adapter`); to sit as you write (`sit`); what is new, in these words after the element of its key, `F steps the force taken as full through 120, 200
  and 320` (the plain text of `<kbd>F</kbd>` and the sentence); then, whole, `If your ordinary strokes look too thin or too thick, press F: the foot shows the force taken as full.` (R11); the keys of the part, each in a
  `<kbd>` element or in backticks (`1`, `2`, `3`, `E`, `F`, `Space`, `Return`); the three sentences of a fair sitting and the sentence of the heel, whole and
  in the third sitting's words (`Write each character whole.` `Press Return while the writing is still on the stage.` `On the free page, write a good deal.` and
  `Sit and hold your hand as you did in the earlier sittings, with the heel of your hand off the trackpad; if no ink comes, lift the whole hand and touch again.`);
  and the one command, given whole from the top folder of the repository, on a line indented four spaces:

      harness/F.1/app/target/debug/f1-harness --hold-the-pointer --session session-4 --parts 19

  The section holds no other line that starts the harness, no `cd`, no `mkdir`, no `reckon.py` and no `python3`, and none of the words `0.8 to 2.9 mm`, `1.1 to
  3.8 mm`, `1.4 to 5.0 mm`. It says that the harness prints the session folder's full path as its last line, and that, when the part is done, the owner is
  to tell the lead, who copies the session's folder out of the repository and reckons it. The words are fixed by `test_s019_r7_*` in `test_page_brush.py`.
- **The first screen of part 19 (R7)** names the key F, as the bullet of the keys above says, and holds the three sentences of a fair sitting and the heel's second half as
  before. The words of the weights and of the foot are those above.
- **The closing section, `## The two sittings` (R14).** Which sitting decides statement 23 is said there in one sentence, in these words, whole (the plain text of the section holds it):
  `The third sitting, part 19 alone, decided statement 23 by the rule of round seven: its result stands in harness/F.1/s023.json until the fourth sitting's result replaces it, and the third sitting's log is not reckoned by a later reckoning, whose rule for statement 23 is another.`
  The section's older sentence `A third sitting, part 19 alone, decides statement 23.` is gone, and the section says nothing else of a third sitting that the sentence above does not. The section stays the sheet's last, and keeps what
  `test_s019_z7_*` read of it.
- Every other section of the sheet that gives the reckoning's command (an indented line that holds `reckon.py`: today those of the section on a rehearsal,
  "The second sitting" and "The results") has, before that command and in the same section,
  the sentence `The lead runs the reckoning now.`


## For the tests of statement 20: the application's command line

The application is the package of `harness/F.1/app/`, one Cargo package with three `bin`
targets, named `f1-harness` (the application, the one the test starts), `f1-watcher` and
`f1-restore` (the short command that attaches and shows the cursor and ends). `--self-check`
makes no call on the cursor and writes its report to standard output.
The variable `F1_CURSOR_TRAP`, when set to `1`, makes the one function that calls the
cursor end the process with the status 87 before any call.

`f1-harness --plan <flags>` reads the arguments as a real start would, through the same
function, prints one word and ends, making no window, no lock, no watcher and no call:
`self-check` for the flag `--self-check`, `session` for `--hold-the-pointer`, and `refused`
for the two together, with a status that is not 0 (the other two end in 0).
`--hold-the-pointer` is refused with `--self-check`.

**`--parts` (W2).** A flag `--parts` takes one argument, the numbers of the parts to sit, whole numbers separated by commas and
nothing else (`--parts 3,5,11,12,13,15,16,17`). After the trial, the session runs those parts alone, in the order of the sheet (the numeric order of
the parts: part 19, the last, comes after 17) whatever order they were given in, and ends; a part that is not named writes no line (the trial is part 0 and always runs). Part 18's kills
belong to a whole session: **`--parts` with 18 in the list is refused with the status 2**, and `--plan` prints `refused` for it
and ends with 2 as well; a start that is not `--plan` makes no window, no lock and no call, and ends with 2. `--parts` goes with `--hold-the-pointer` (`--plan --hold-the-pointer --parts 3,5` prints `session`) and
with `--rehearse` (`--plan --rehearse --parts 3,5` prints `rehearsal`, ending with 0), and is read as any flag by `--plan`;
`--self-check` takes no parts. The session folder's `build.json` gains `"parts"`, the list as it was given (an array of whole
numbers, in the order given), and a whole session lacks the field. A rehearsal with `--parts` plays only those parts and
gives no result, as any rehearsal.

**Part 19 (round seven).** `--parts 19` is read as any list of parts that may be sat on their own: `--plan --hold-the-pointer --parts 19` prints `session`
and `--plan --rehearse --parts 19` prints `rehearsal`, each ending with 0, and 19 may stand in a longer list (`3,19`). A whole session
has nineteen parts; part 18's rule (never among chosen parts) is as it was.

**The last line (N10).** When the application ends by its own exit (the end of the session or of the chosen parts, and a rehearsal's
end with 0), the last line it writes to standard output is the full path of the session's folder, the absolute path alone, with no
other word on the line, so that whoever started it can copy the folder out of the repository. A planned kill of part 18, a
signal and a rehearsal that ends with 4 or 5 print nothing of it.

**A session keeps its parts (X10).** A session's folder is `data/harness/F.1/NAME/` of the tree the harness was built in (`NAME` from
`--session`). Where that folder holds a `build.json`, a start of that session (`--hold-the-pointer` or `--rehearse`) is refused with the
status 2 if the `parts` that it is given differ from the `parts` that the file holds, a list missing on either side included: a start
with `--parts` where the file has none (a whole session), and a start without it where the file has a list. `--plan` says the same: it
prints `refused` and ends with 2. A start whose `--parts` list is the file's own, as given, is not refused for this (`--plan` prints
`session` or `rehearsal` and ends with 0), and neither is a start in a folder that has no `build.json`. The point is that a session
taken up again with another list, or with none, could run parts not yet done, part 18 and its kills among them.

**The self-check passes a mouse event through `capture::click` (W1).** In a session, AppKit refuses `stage` on a mouse-down
or a mouse-up and raises, so `click` must never read it there. To try the function with an event object that is real, `--self-check`
makes, in memory and with AppKit's own constructor, one `NSEvent` of the type mouse-down (with pressure 1.0) and one of the type
mouse-up (with pressure 0.0), hands each straight to the function `click` that a session uses, and never posts either: no
`postEvent`, no `sendEvent`, no `CGEventPost`, no `CGEvent` at all in the self-check's code. Its report holds one more line, exactly

    click: down stage 1, up stage 0

which says that the function read the two events without raising and gave the down stage 1 and the up stage 0. Without the line
(or with the process raising before it) the self-check fails.

No test starts anything with `--hold-the-pointer` unless `--plan` stands before it, and none unless a first start, `--plan
--self-check`, made once, printed `self-check` and ended in 0; `--self-check` alone is the one
start a test makes without `--plan`.

`f1-harness` writes the line `lock: <state> (<path>)` in its self-check report, where `<path>` is
the absolute path of the lock file. There is one lock for every copy of the repository on this
machine, for this user, in a place outside every working copy, so that a self-check started
from a test's copy of the tree also ends at once while the owner's session runs. Any start
that finds the lock held, `--self-check` and `--rehearse` among them, ends at once with the
status 75. Sessions stay under `data/harness/F.1/<name>/` of the tree the harness was built in.

## For the tests of statement 22: the rehearsal's command line

    f1-harness --rehearse [--session NAME]

A rehearsal goes through the whole session without a hand and without the cursor: the lock,
the session's folder (`data/harness/F.1/NAME/` of the tree the harness was built in) and
its `build.json` (with `"rehearsal": true`), the watcher, the window and the page, the trial
and every part in the session's order, and the log, as the owner's session does them; what a
hand, the keyboard or the system would give is played by the application to itself. It makes
no call on the cursor, no key or pointer event, no change of power (but that its activity holds off the machine's idle sleep,
"A rehearsal's window stands aside", below) and no full screen. A rehearsal
without `--session` has a name that is not `session-1`, which is the owner's; the builder
chooses it and says which.

- **The cursor function ends a rehearsal with 87** whether or not `F1_CURSOR_TRAP` is set, in
  the application and in the watcher alike.
- **Part 18's kills are real.** The application ends itself with the signal that cannot be
  caught, so that the process's status is a signal's (negative, to a caller in Python); the
  same command, with the same `--session NAME`, started again takes the session up where it
  stood, as it does for the owner.
- **Part 19 is played too (N7).** The made-up hand writes the nine steps of part 19 with strokes whose private contacts carry a
  pressure, presses a key of each kind once (a weight, the ends, Space, Return) and answers the three questions, by the paths the
  owner's hand goes and none of its own, so that the rehearsal's log holds, for part 19, a `layout` line, `brush` lines, at least
  one `brush_set`, one `brush_clear` and `brush_kept` lines for the steps 1 to 9, `ink` lines and a `clock` line. At least 30 strokes
  are kept in all, so that statement 23 is never `none` for the rehearsal. The reckoning of a rehearsal's session prints a verdict
  `holds` or `fails` for statements 1 to 18 **and 23**, and writes no file; with the rehearsal's flag taken out of a copy of the
  session's `build.json`, it gives `g_mismatch` 0 for statement 23, the application's `g` and the reckoning's being one rule.
  **Round eight (R8).** The made-up hand presses F too, so that each of the three values of the force taken as full is kept at a Return at least once and the
  rehearsal's log holds, for part 19: `brush_set` lines of the key F whose `full` follows the order of `FORCE_FULLS` from the start, 120 (R11: the first press gives 200, then 320, then 120; each press moves it to the next
  of 120, 200, 320 and from 320 to 120; a `brush_set` of another key keeps the `full` it had); `brush_kept` lines whose `full` is 120 at one step or more, 200 at one or more and 320 at one or
  more; `brush` lines of all three values of `full` (each one of the three, so that the application's `g` is worked at the value in force); and `brush_redrawn`
  lines (F is pressed with strokes on the stage at least once), each with a `redraw` from 1 to the number of presses of F, one of the three values for `full`, and
  one `full` for all the lines of a `redraw`. The made-up hand's forces span 0 to 400: of the `brush` lines that have a force, the least is at most 10 and the greatest at least 400, so that the hair
  and the full width are both drawn; and its `g`, over the `brush` lines, has a value under 0.05 and a value over 0.5 (R12: the made-up force is held at 2 over the last three samples of one stroke in three, so that the hair is drawn; the bar was 0.3, which a stroke that was merely thin met). So the log of the rehearsal holds, among the `brush` lines of a stroke taken in the order of their `t`, three or more in a row whose `force` is at most 2 (and not -1). The reckoning on the rehearsal's session, with
  the rehearsal's flag taken out, still gives `g_mismatch` 0, now over the `brush_redrawn` lines as well, so that the page's rule and the application's and the
  reckoning's are one rule.
- **A rehearsal is run with the display awake and the screen unlocked (N17).** A page that is not shown gets no frames from the web view
  and has its timers slowed, so that a rehearsal made with the screen locked or the display off shows nothing of part 19's painting and
  can run past a part's time. The statement's slow tests (20 and 22) are run so, and a result of a rehearsal made otherwise is not
  taken for theirs. A page whose window other windows wholly cover gets no frames either; a rehearsal's window stands aside
  ("A rehearsal's window stands aside", below), so that nobody has to leave it uncovered and the owner may go on working.
- **Time is short.** The waits that are long for the owner are shortened by one table of
  durations that the page and the application share, so that all of a rehearsal, with its
  kills and restarts, takes under four minutes. The reckoning does not know of that table.
- **The statuses.** 0 when every part is done; a signal's when it ended by a planned kill;
  75 while the lock is held; 87 when the cursor function was reached; 4, with a sentence on standard
  error, when a part did not come to its end within its time in the table; 5 when the window could not
  be kept aside ("A rehearsal's window stands aside", below). Any other status that is not 0 is a
  start that could not be made or could not go on for another reason (2 where it is refused).
- **`--plan --rehearse`** (also with `--session NAME` and with `--parts`, as above) prints `rehearsal` and ends with 0, making no window, no lock, no
  watcher and no call. `--rehearse` together with `--self-check`, or together with
  `--hold-the-pointer`, is refused: `--plan` with them prints `refused` and ends with a status
  that is not 0, and not 75 or 87; a real start with them makes no window, no lock and no call
  and ends the same way.
- **The only starts a test makes** are `--self-check` alone; `--plan` before any flags; and
  `--rehearse`, with or without `--session` and `--parts`, which it makes only after `--plan --rehearse`
  with the same flags has printed `rehearsal` and ended with 0. The statement 22 test makes no other, and starts
  neither `f1-watcher` nor `f1-restore`.

### A rehearsal's window stands aside

This holds for a rehearsal (`--rehearse`) alone, so that an agent's rehearsal goes on while the owner works at the machine. A
session by hand and the self-check make the calls on the window that they made before, in the same order, and write none of the
lines of "The lines of a rehearsal's window and page", below.

**The words of this section.** The **corner** is a square of 24 by 24 points. The **bound** is 26 points, the corner and 2 for
the rounding of a frame to whole pixels; a `seen` is **over the bound** where its width or its height is over 26. **`seen`** is
the part of the window that is seen, and is defined here and nowhere else: on the main screen (the one with the menu bar), the
part of the window's frame that lies on that screen's working area (the screen less the menu bar and the Dock); on any other
attached screen, the part that lies on that screen's whole frame; `seen` is the largest of these parts by its area, a part that is
over the bound being taken before any that is not; it is given by its width and its height in points, 0 by 0 where the frame lies
on none. It is reckoned from AppKit's own frames, in points (`NSWindow`'s `frame`, `NSScreen`'s `visibleFrame` and `frame`).

**The corner rule.** A window of width `w` and height `h` has its upper left at `left = work.left + 24 - w` and
`top = work.top + work.height - 24`, where `work` is the main screen's working area as it stands at that moment, and `left` and
`top` are in points from the main screen's upper left, `top` growing downward. So the window lies off the working area but for its
upper right corner, the corner, at the working area's lower left. With the Dock shown at the bottom or the left, a strip of the
window (24 points one way, as long as the Dock is thick the other) also lies in the Dock's band; `seen` does not count it.

**The fitted size** is the inner size the page had in the titled window: 1,100 by 720 points cut to the main screen's working
area less what a titled frame adds to its content (AppKit's `frameRectForContentRect:styleMask:` for a titled, closable,
miniaturizable and resizable window). Its width is the lesser of 1,100 and `work.width` less the added width, and its height the
lesser of 720 and `work.height` less the added height. It is read once in a start, before the window is built.

**As it is built.** In a rehearsal the window's builder is given the fitted size as its inner size, the place of the corner rule
as its position, and no title bar (`decorations(false)`), unresizable (`resizable(false)`), no shadow, hidden
(`visible(false)`), not focused and not focusable. It is not centred.

**The placing**, once in each start, in `setup`, on the main thread, in this order:

1. the window is made transparent (AppKit's `alphaValue` 0) before it is first ordered in; where something had already ordered it
   in, the window is refused (below);
2. it is given the collection behaviour: every Space, stationary, out of the cycle of windows, over full-screen applications
   (`CanJoinAllSpaces`, `Stationary`, `IgnoresCycle`, `FullScreenAuxiliary`, `CanJoinAllApplications`);
3. it is set not to be hidden with its application and not to be movable by a person;
4. it is set to AppKit's floating level by `NSWindow`'s own setter (the builder's `always_on_top` is not used, since it gives
   another level);
5. it is moved to the place of the corner rule, only where its built frame is not already there;
6. it is ordered in without being made key (`orderFrontRegardless`);
7. its frame is read back and `seen` reckoned: where `seen` is over the bound, the window is refused while it is still
   transparent; otherwise, and only here, it is made opaque (`alphaValue` 1);
8. the `window_aside` line with `placed` `aside` is written, and the screens are watched from then on.

Where the window or the screens cannot be read during the placing, the window is refused.

**The window is never activated and takes no key.** The application is not activated at its launch, and the window can never
become the key window, whatever is clicked. The application has no icon in the Dock at any moment of a rehearsal, and no menu of
its own (no default menu either), so that Command-Q and its like have nothing to act on where a click on the corner makes the
application the active one. For the length of the rehearsal the application holds an activity of the process, user-initiated and
latency-critical, so that the system does not slow an application that is not in front. While it is held, for the rehearsal's
length, the machine does not go to idle sleep; the display dims and sleeps and the screen locks as the owner set them: the
activity keeps the display neither awake nor unlocked. It is left out only where `Cargo.lock` would have to change for it.

**The harness's own changes of the window keep the corner.**

- **A size** is set at three places: `set_window` with `least` or `normal`; the size held over a played full screen, set in
  `left_full_screen`; and the armed key `R`. At each, the size is set together with the place that the corner rule gives it, in
  one change of the window's frame on the main thread (`NSWindow`'s `setFrame:display:` on the rehearsal's own window, whose frame,
  with no title bar, is its content), and never as a size followed by a move, so that at no moment between is more of the window on
  the working area than the corner, or nothing of it. `least` is 960 by 600. `normal` is the fitted size. `R` sets 1,000 by 640
  where the inner width is over 1,050 and the fitted size otherwise. The page gets the real new size, and the lines and messages
  of a size (`window`, `window_size_set`, `window_set`) are written and sent as before. After each such change the frame is read
  back and `seen` reckoned: where it is over the bound the window is refused, and otherwise a `window_aside` line with `placed`
  `kept` is written, whether or not the size differs from the one before. Where the screens cannot be read before a change of size,
  or the window or the screens after it, the window is refused. A change to full screen is played, changes no window and writes no
  such line.
- **`R` in order:** the tag is set to `resize` and the `window_changed` line is written; then the frame is changed, so that a
  `reparked` line of this change stands after that line, under the tag `resize`; then the message `window`, the settling and the
  `pointer` line, as before.
- **The move of `M` is played.** No window is moved, and no `window_aside` line is written. The tag is set to `move`; the
  `window_changed` line is written with `change` `move` and `played` 1, a number; then the harness calls what the window's `Moved`
  notice calls (`repark` with `why` `moved`), so that the `reparked` line is written as before where the pad is held, after the
  `window_changed` line and under the tag `move`; then the message `window`, the settling and the `pointer` line, as before. The
  `window_changed` lines of `resize`, `full_in` and `full_out` gain no field.

**The looks.** The window's `Moved`, `Resized` and `CloseRequested` events go on to call what they call today. In addition, the
window is **looked at** when it reports that it was moved or resized or that its scale changed, and when AppKit tells that the
screens changed (`NSApplicationDidChangeScreenParametersNotification`): its frame and the screens are read again and `seen`
reckoned. Where `seen` is over the bound, the window is refused. Otherwise, where the frame differs from the frame of the last
`window_aside` line, a line with `placed` `moved` is written; otherwise nothing is written. The harness's own changes of the frame
never give a `moved` line, whether the system's notice of one comes within the call that makes it or after. A look at which the
window or the screens cannot be read does nothing. Before the placing's line is written, and once the window is refused, a look
does nothing. The harness never moves the window back after a change that it did not make, so that it never fights the system. A `seen` of 0 by 0 is not refused (a frame can come to lie in the Dock's band alone): a
rehearsal whose page then stalls is ended by its part's clock, and the page's own lines say why.

**A window refused** ends the rehearsal with **status 5**, the window could not be kept aside. The window is made transparent and
hidden at once; the `window_aside` line with `placed` `refused` is written; and the rehearsal ends as a late part ends with 4:
write mode left (the `write_mode_ended` line's `cause` is `window_refused`), the reader switched off, the `made_up_cursor` line
written, the watcher told, the log flushed. One sentence is written to standard error and nothing to standard output, so that the
last line of standard output is the session folder's path only where a rehearsal ended with 0. A window is refused at most once.

**An end that cannot hang.** A floating window on every Space that takes no key cannot be closed by the person at the machine. So
each of the three ends of a rehearsal (its own end with 0, a late part with 4, a refusal with 5) is watched: before that end says
or does anything else (for its own end, before the application is asked to end), a thread is started that, five seconds later,
ends the process itself (`_exit`) with the same status, writing nothing, where the process has not ended by then.

**The page says when it is not seen.** In a rehearsal alone, the page writes a `page_hidden` line when its visibility state
becomes `hidden`, a `page_shown` line when it is visible again after that, and, once as it starts, a `page_hidden` line where it
is hidden already. Each is sent to the application at once, waiting for no frame and no timer, so that it stands in the log even
in a rehearsal that then stalls.

**The page stops the input of the person at the machine.** In a rehearsal alone, every event that the system gives the page from a
person (`isTrusted` true) of a type in the list below is stopped at the window, in the capture phase and before any other listener
of the page hears it: it goes no further and its default action is prevented. An event that the page makes itself is not stopped.
The rehearsal's own keys and touches enter below the page, in the application, and are no such events. The types, each with the
`input` that its `stray` line names: `key` (`keydown`, `keyup`, `keypress`), `wheel` (`wheel`), `gesture` (`gesturestart`,
`gesturechange`, `gestureend`), `pointer` (`pointerdown`, `pointerup`, `pointermove`, `pointercancel`, `pointerover`,
`pointerout`, `pointerenter`, `pointerleave`), `mouse` (`mousedown`, `mouseup`, `mousemove`, `mouseover`, `mouseout`,
`mouseenter`, `mouseleave`), `click` (`click`, `dblclick`, `auxclick`) and `contextmenu` (`contextmenu`). For the first event of
each `input` in each part of a start, the page writes one `stray` line, at once; the part is the one that the page last set, 0
before it set one.

What a rehearsal's page does of these two paragraphs is given to the rehearsal's web view alone, and its script does not lie
in the page's folder (`harness/F.1/app/page/`), since every file of that folder goes into the application's executable
(`f1-harness`), which a session by hand, the self-check and a rehearsal all run, and every script there into the header served
with every page; the pages of a session by hand and of the self-check, and what is served with them, are those of before.

### The lines of a rehearsal's window and page

Each is a line of the kind `diag` with the `name` given here, and has the common fields of every line. The reckoning reads none of
them; a session by hand and the self-check write none of them. The first line of every start stays the `start` line.

**`window_aside`**: one in each start at the placing, one after each change of size that the harness makes, one where a look finds
the frame changed by anything else, and one at a refusal. The line of the placing (`aside`, or `refused` where the placing fails)
stands after the start's `start` line and before any line of that start of a part other than 0; its `part` is 0 and it has no
`tag`. Every other such line has the `part` and `tag` in force. Its fields, each read back from the window itself and the screens
at the moment of the line, and never written from what was asked:

| field | JSON type | what it is |
|---|---|---|
| `placed` | string | `aside` (the placing held), `kept` (after a change of size by the harness), `moved` (a look found the frame changed) or `refused` |
| `left`, `top` | number or `null` | the upper left of the window's frame, in points from the main screen's upper left, `top` growing downward; `null` where the frame could not be read |
| `width`, `height` | number or `null` | the frame's size in points; `null` where the frame could not be read |
| `seen_width`, `seen_height` | number or `null` | the width and height of `seen`; `null` where the frame or the screens could not be read |
| `level` | string, number or `null` | `"floating"` where the window's level is AppKit's floating level, and else the level as a number; `null` where the window could not be read |
| `focusable` | number or `null` | 1 where the window can become the key window, 0 where it cannot; `null` where the window could not be read |
| `spaces` | string or `null` | `all` where the window stands on every Space (`CanJoinAllSpaces`), `current` where it does not; `null` where the window could not be read |
| `titled` | number or `null` | 1 where the window has a title bar (the style mask holds `Titled`), 0 where it has none; `null` where the window could not be read |

In a rehearsal where all is right, every one of these lines has `level` `floating`, `focusable` 0, `spaces` `all`, `titled` 0 and
a `seen` above 0 and not over the bound, and no line is `moved` or `refused`.

**`page_hidden`**: `page_t` (number: the page's clock, `performance.now()`, in ms, when it saw the state) and `at_start` (number:
1 where the page was hidden already as it started, 0 where its visibility changed).

**`page_shown`**: `page_t` (number, as above) and `after_ms` (number: this `page_t` less that of the `page_hidden` line it ends).

**`stray`**: `input` (string: `key`, `wheel`, `gesture`, `pointer`, `mouse`, `click` or `contextmenu`) and `event_type` (string:
the type of the event, as the DOM names it). A right rehearsal has no `stray` line of the `input` `key`, since its window takes no
key; a `stray` line of another `input` can be written, where the person at the machine touches the corner.
