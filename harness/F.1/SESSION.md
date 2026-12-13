# The log of a session, and the reckoning's command (unit `F.1`)

This file is the interface between the harness's application, which writes a session, and
`reckon.py`, which reads it. The acceptance tests of statement 19 build made-up sessions in
this form. The brief's statements say what is measured and by which rule; this file says
how it is written down and what the result files are called. Where it fixes a point that
the brief leaves open, the point is named as such.

## The command

    python3 harness/F.1/reckon.py <session folder> <results folder>

Both folders are given by the caller, and the reckoning has no place of its own to fall
back on. The session folder is only read. The results folder is made if it is not there.
Nothing is written anywhere else, and in particular nothing under `harness/F.1/`.

The status is 0 whenever the session was read, whatever the verdicts, and 2 when the
session folder or its log could not be read, in which case nothing is written. On standard
output there is one line for each of the statements 1 to 18, in order, as one of:

    s001 holds
    s002 fails
    s003 none: no part 3 in the session
    s006 none: no answer s006_seen

`none` means that no result file was written for the statement, and the words after the
colon say why: the session lacks the statement's part, or an answer it needs.

## The session folder

- `build.json`: `{"commit": "<40 hex digits>", "dirty": true}`. `dirty` is true when the
  tree had changes under `harness/F.1/` when the application was built. The `commit` of
  every result is this one. When `dirty` is true, every result's `note` contains the words
  `changes under harness/F.1/`, and when it is false no note does.
- `log.jsonl`: one JSON object on each line, in the order of `rx`.
- `answers.json`: one object. Each owner's answer is a number, 0 or 1, under the name given
  with its statement below.

## A line of the log

Every line has `kind`, `t` and `rx`, both times in milliseconds. `t` is the time of the
path that made the line (the documented path's event time, or the private framework's scan
time). `rx` is the moment the process received the line, on one monotonic clock of the
application. A line that no path made, such as a reading of the pointer, has `t` equal to
`rx`. A touch's age, or a time between the two paths, is reckoned on `rx`; a touch's speed
and the time between its own samples on `t`.

Every line except `device` has a `part`, a whole number: the number of the statement whose
part of the session asked for it, so that `part` 1 is the strokes of statement 1, which
statements 2, 3, 4 and 7 read as well. A part is in the session when some line has its
number. It also has a `tag`, a string, where the part has sets or blocks. Positions `x`
and `y` run from 0 to 1 from the lower left corner of the pad on both paths.

| `kind` | Other fields |
|---|---|
| `device` | `path` (`documented` or `private`), `width_mm`, `height_mm` |
| `touch` | the documented path's sample: `phase` (`down`, `move`, `up`, `cancel`), `stroke` (a whole number, one for each touch), `x`, `y`, `resting` (0 or 1), `fingers` (how many are down, this one included), and optionally `stray` (1 where the harness noted it as stray) |
| `contact` | the private framework's contact in one scan: `scan` (a whole number, one for each scan), `stroke`, `x`, `y`, `pressure` (the float at byte 52), `f48` (the float at byte 48), `raw` (the 96 bytes in hexadecimal) and optionally `role` (`pen` or `other`, `pen` where absent) |
| `pressure` | the documented path's pad-level pressure event: `stroke` (the touch it was said for, -1 for none), `value` |
| `pointer` | a reading of the pointer, in points: `x`, `y`, and optionally `held` (1 while the pad was held), `cx`, `cy` (the middle of the native view) |
| `ask` | something the page asked for: `stroke` (the touch it produced, -1 if none arrived), and optionally `answered` (0 or 1, for a prompt) |
| `scroll` | `after_lift` (1 for one that came after the fingers lifted) |
| `magnify` | none |
| `ink` | `frame`: the time of the page's frame that drew a point, on the application's clock. `t` is the touch's own time and `rx` when Rust had it |
| `tap` | a tap of Shift asked for: `reported` (1 if the page heard a press and a release), `held_ms` |
| `keyhit` | a key pressed in part 9: `key` (the physical code that was pressed), `layout`, `code` (the physical code the page reported, an empty string if none) |
| `choice` | `target`, `chosen` (an empty string for a choice withdrawn or cancelled), `first_on_target` (0 or 1), `t_first_ms`, `t_lift_ms`, and where they apply `crossed` (words the light crossed), `slid` (0 or 1), `off_tiles` (distance in tiles from where the finger landed to the target) |
| `layout` | numbers that the page knows: any of `row_height_pt`, `char_height_pt`, `word_width_mm`, `tile_side_mm`, `stage_width_pt`, `stage_height_pt` |
| `event` | `name`, and the fields of the name: `palm_arrives`; `write_mode_ended` (`asked` 0 or 1, `cause`); `watcher_helped` (`worked` 0 or 1); `crash_unplanned` |
| `mark` | `name`: `begin` or `end` of a part that is timed |

## Conventions of the reckoning

- A sample of the documented path is a `touch` line, of the private one a `contact` line.
  Its stroke is its path and its `stroke` field. Its position in millimetres is `x` times
  the width and `y` times the height of that path's `device`.
- A sample's speed, in mm/s, is the distance in mm from the stroke's previous sample, over
  the difference of their `t`, times 1000. A stroke's first sample has no speed. A sample
  moves when its speed is above 20.
- A percentile is taken by linear interpolation: of `n` values sorted, the position is
  `(n - 1) * p / 100`, and the value is interpolated between the two values around it. The
  median is the 50th percentile.
- A share is a number from 0 to 1. The median, percentile or ratio of nothing, and a
  share of nothing, is 0. A stroke whose median pressure is 0 has the roughness 0. A rank
  correlation with no variation in speed or in pressure is 0, and tied values take the
  mean of their ranks (Spearman's).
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
samples of the three sets together. A stroke's roughness is the median of the change in
pressure between neighbouring moving samples, as a share of the stroke's median, and a
set's is the median over its strokes. A stroke's spread is the median absolute deviation
of its moving samples from its own median, as a share of that median; a set's is the median
over its strokes. The slower half of a set's moving samples are the first `n // 2` by
speed (stable), the faster half the last `n // 2`. `raw_min` and `raw_max` are over all
samples of the three sets. `firm_light_ratio` is firm over light, 0 when the light median
is 0, and the rule's condition is judged as `median_firm >= 2 * median_light`. The
reckoning may add further names `bNN_...` for other floats of `raw`.

**2** (part 1): `force_full_light`, `force_full_normal`, `force_full_firm`: the 90th
percentile of pressure over the moving samples of each set.

**3** (documented path, parts 1 and 3): `pressed_share_light`, `pressed_share_normal`,
`pressed_share_firm`, `pressed_share_click`, `pressure_events_no_click`. A `pressure` line
is for a touch's point when its `stroke` is the point's, its `rx` is not after the point's
and is the newest such, and the point's `rx` minus the event's is at most 25 (`force_stale_ms`);
the point has a pressure when that event's `value` is above 0. The share of a set is over
the moving `touch` samples of its strokes in part 1. `pressed_share_click` is over all
the `touch` samples of the strokes of part 3 (`tag` `click`), since a click does not
move. `pressure_events_no_click` counts the `pressure` lines of part 1. The rule holds when
each set's share is under 0.01. When some moving sample of part 1 has a pressure, the
figures of statement 1 are also given for the documented path, each name of statement 1
(without `b48_`) with the prefix `doc_`, a sample with no pressure counting as 0.

**4** (part 1, both paths): `matched_share`, `distance_median_mm`, `distance_p95_mm`,
`scan_age_median_ms`, `clock_diff_median_ms`, `points_documented`, `strokes_documented`,
`points_private`, `strokes_private`, `strokes_only_documented`, `strokes_only_private`,
`cancels_one_finger`, `length_share_median`. The newest scan of a point is the scan with
the newest `rx` that is not after the point's `rx`; the contact nearest to the point in it,
in mm by the documented device's size, is found when it is within 8 mm and the scan's age
(the point's `rx` minus the scan's) is at most 25 ms. `matched_share` is over all the
documented points of part 1. The distance, the age and `clock_diff_median_ms` (the point's
`t` minus the contact's `t`) are medians (the distance also a 95th percentile) over the
points that found their contact. A documented stroke is paired with the private stroke
that most of its found contacts belong to; `strokes_only_documented` are documented
strokes that found no contact, `strokes_only_private` private strokes that no documented
stroke is paired with. A stroke's length is the sum of the distances between its samples,
and `length_share_median` is the median over pairs of the documented length over the private
one. `cancels_one_finger` counts `touch` lines of part 1 with `phase` `cancel` and
`fingers` 1. The rule holds when `matched_share` is at least 0.95 and
`strokes_only_private` is 0.

**5** (part 5, `tag` `down1`, `up1`, `down2`, `up2`, `slow`; the finger is the `contact`
lines whose `role` is `pen`): `median_down`, `median_up`, `median_down1`, `median_up1`,
`median_down2`, `median_up2`, `block_diff_down`, `block_diff_up`, `kind_diff`,
`arrival_change_median`, `resting_arrived`, `stray_noted`. A kind's median is over the
moving samples of both its blocks together; `block_diff_down` is the absolute difference of
`median_down1` and `median_down2`, `kind_diff` that of `median_down` and `median_up`.
`arrival_change_median` is, for each `event` named `palm_arrives` of part 5, the median of
the finger's `contact` pressures (tag `slow`, any speed) in the 100 ms from the arrival,
less that in the 100 ms before it, by `rx`; and the median over the arrivals.
`resting_arrived` counts `touch` lines of part 5 with `phase` `down` and `resting` 1,
`stray_noted` those with `stray` 1.

**6** (part 6, `tag` `before` or `after`, `touch` lines; `pointer` lines with `held`; the
answer `s006_seen`): `began_before`, `moved_before`, `ended_before`, `began_after`,
`moved_after`, `ended_after` (the `touch` lines whose `phase` is `down`, `move`, `up`),
`position_share_in_range` (over all `touch` lines of the part, both `x` and `y` from 0 to
1), `device_width_mm`, `device_height_mm` (the documented device), `pointer_moved_held`,
`pointer_moved_free`, `seen_pointer`. A pointer's moving is the greatest distance of a
reading from the first of its group, the group being the readings with `held` 1 or those
with `held` 0 of the part. "Has not moved" is a distance of at most 1, "has moved" above 1.

**7** (parts 7 and 1, both paths; hooks are the strokes of part 7 with `tag` `hook`):
`interval_median_ms_documented`, `rate_hz_documented`, `interval_p95_ms_documented`,
`hook_points_median_documented`, `hook_speed_median_documented`, and the same five with
`_private`. The interval is on `t`. The points of a hook "in the last 4 mm" are the
samples whose distance along the stroke back from the last is at most 4 mm, the last
included; the speed is the median speed of those that have one. The rate is 1000 over the
median interval, 0 where there is none.

**8** (part 8, `ink` lines; answer `s008_lag`): `latency_own_median_ms`,
`latency_own_p95_ms` (`frame` minus `t`), `latency_rust_median_ms`, `latency_rust_p95_ms`
(`frame` minus `rx`), `lag_seen`. Holds when `lag_seen` is 0.

**9** (part 9, `tap`, `keyhit`; answers `s009_trial_alert_heard`, `s009_alert_sounded`):
`taps_asked`, `taps_reported`, `tap_held_median_ms`, `tap_held_max_ms`, `shift_tap_max_ms`
(800), `keys_pressed`, `keys_same_code` (the `keyhit` lines whose `code` equals their
`key`), `trial_alert_heard`, `alert_sounded`.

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
`t_lift_ms`); and `rows_place_height_pt` (the `row_height_pt` of the `layout`). The rule
holds when for each tag `T_right / T_choices` is at least 0.95 and `T_lift_median_ms` is
under 1500.

**12** (part 12, `tag` `min`, `full`): for each tag `S`: `S_choices`, `S_right`,
`S_first_on_target_share`, `S_words_crossed_median` (of `crossed`), `S_time_median_ms`,
`S_time_p90_ms` (of `t_lift_ms`), `S_char_height_pt` (the `layout`'s); and
`word_width_mm`. The rule holds when for each tag the right share is at least 0.9 and the
median time is under 3000.

**13** (part 13, `tag` `mm_small`, `px_small`, `mm_double`, `px_double`): for each tag `T`:
`T_choices`, `T_right`, `T_slid_share`, `T_off_tiles_median`, `T_time_median_ms` (of
`t_lift_ms`), `T_tile_side_mm`, `T_stage_width_pt`, `T_stage_height_pt` (the `layout`'s).
The rule holds when for `mm_small` and `px_small` alone the right share is at least 0.9
and the median time is under 3000.

**14** (part 14; an `ask` of `tag` `slide1` to `slide5` or `pinch1` to `pinch5` for each
asked; `scroll` and `magnify` lines of the same `tag`; the `touch` lines of the part):
`slide1_scroll` and so on for each slide asked, `pinch1_magnify` and so on, `scroll_after_lift`
(the `scroll` lines with `after_lift` 1), `second_finger_cancels` (the `touch` lines with
`phase` `cancel`). The rule holds when each slide has a `scroll` and each pinch a `magnify`.

**15** (part 15, with `mark` lines `begin` and `end`; `pointer` readings; `touch` lines;
`ask` lines of `tag` `prompt`; `event` lines `write_mode_ended`; answer `s015_seen`):
`minutes_held` (`rx` of `end` minus `begin`, over 60000), `pointer_moved_max`,
`minutes_with_touch` (how many of the minutes after `begin`, counted from 0, hold a
`touch` line), `prompts_asked`, `prompts_answered`, `unasked_ends` (the `write_mode_ended`
lines with `asked` 0), `pointer_seen`. The rule holds when `minutes_held` is at least 10,
`pointer_moved_max` at most 1, `unasked_ends` 0, every minute from 0 to 9 holds a touch, and
`pointer_seen` is 0.

**16** (part 16, kinds `move`, `resize`, `full_in`, `full_out` as `tag`; an `ask` and its
`touch` lines for each touch asked; a `pointer` reading with `cx`, `cy` for each kind;
answer `s016_flash`): for each kind `K`: `K_asked`, `K_arrived` (the `touch` lines of its
tag whose `phase` is `down`), `K_parked_distance_pt` (of the last reading of the tag from
`cx`, `cy`); and `unasked_ends`, `pointer_flashed`. The rule holds when for every kind
asked at least one touch arrived and all asked arrived, every parked distance is at most
1, and `pointer_flashed` is 0.

**17** (part 17: an `event` `write_mode_ended` with `cause` `sleep`; `pointer` readings of
the ten seconds after waking; `touch` lines of `tag` `retaken`; answer `s017_seen_moving`):
`ended_at_sleep`, `pointer_moved_after_wake`, `seen_moving`, `touches_arrived`, the first
and last being 0 or 1. The rule holds when `ended_at_sleep` is 1, `pointer_moved_after_wake`
above 1, `seen_moving` 1 and `touches_arrived` 1.

**18** (part 18, runs `ring` and `stroke` as `tag`: `pointer` readings of the ten seconds
after the kill, and `event` `watcher_helped` where the watcher attached and showed the
cursor; answers `s018_ring_seen_moving`, `s018_stroke_seen_moving`): for each run `R`:
`R_pointer_moved`, `R_watcher_helped`, `R_watcher_worked`, `R_seen_moving`; and
`unplanned_samples` (the `event` lines `crash_unplanned`). Both runs are needed for a
result. The rule holds when for both runs the pointer moved (above 1), the watcher did not
help, and the answer is 1.

## For the tests of statement 20: the application's command line

The application is the package of `harness/F.1/app/`. `--self-check` makes no call on the
cursor and writes its report to standard output; `--hold-the-pointer` is refused with it.
The variable `F1_CURSOR_TRAP`, when set to `1`, makes the one function that calls the
cursor end the process with the status 87 before any call.
