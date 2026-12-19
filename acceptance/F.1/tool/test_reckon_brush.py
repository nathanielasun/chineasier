"""Statement 19 for round seven, decisions N1, N2 and N6, and round eight, R1 to R6: the reckoning's nineteenth line, `s023`, over
made-up sessions of part 19 (the brush). The form is harness/F.1/SESSION.md: the section of statement 23, the rows of `brush`,
`brush_set`, `brush_redrawn` and `brush_kept` in the table of lines, and "The brush's width (N3, as round eight's R1 to R5 changed it)",
whose worked strokes give the literals of `brush19.py`. Round eight changed every width below (the rule is `g = F^0.7 x (1 - 0.4 S)`,
the width `0.15 + (hi - 0.15) x g`), gave each `brush` line a `full`, and added the tests of `full`, of the page's redraw and of the new numbers.

Statement 23 is by hand, so no test here carries its number (the gate counts a `test_s023_` as the test of no statement that a
test tries): the reckoning's reading of the part is statement 19's, and each test is named `test_s019_n6_...` or `test_s019_n1_...`.
A comment on each test names the wrong reckoning it catches. Nothing here is a line, a point or a figure of the owner's sittings.

Every session is made up. The default one is 30 strokes, 26 plain and 4 worked (see `brush19.py`), kept over nine steps, with
322 `ink` lines at 10 ms, one for each `brush` line (N12). Its moving points are 260 + 4 x 7 = 288, of which 8 have no force; its figures are worked in
`DEFAULT`.
"""

from __future__ import annotations

import unittest

from f1 import Log, ReckonCase
from brush19 import (
    LAG, MIXED, MIXED_FULL, PART, PLAIN_G, PLAIN_MIDDLE_MM, STILL, WORKED, WORKED_120, WORKED_150, WORKED_320, WORKED_MIDDLE_MM,
    add_stroke,
    brush_lines, even, ink, kept, paint_all, redrawn, session, table_strokes, TABLE_R5,
)

import test_reckon_capture as capture

BRUSH_LINES = 26 * 11 + 4 * 9  # the default session's `brush` lines, and so its `ink` lines
INK_BAR_MS = 50  # statement 8's bar, `ink_bar_ms` in SESSION.md's section of statement 8, which is where it is given

# The default session, worked by hand. Moving points: plain strokes 10 each (260), worked strokes 7 each (28: points 1 to 5, 7
# and 8; point 6 moves 1 mm in 100 ms, 10 mm/s, and point 0 has no speed); 288 in all. Without a force: points 4 and 7 of a
# worked stroke, 8 in all, so 280 have one and `force_share` is 280 / 288. Of those 280: 260 + 4 at 85 (plain, and point 2),
# 4 at 170, and the lows 8.5 (point 8), 25.5 (point 5), 51 (point 1) four times each, 12 in all; sorted: 12 lows, 264 at 85, 4
# at 170. So the median (position 139.5), the 90th (251.1) and the 95th (265.05) are 85, the greatest is 170, and the share at
# 85 or more is (264 + 4) / 280.
DEFAULT = {
    "force_share": 280 / 288, "force_median": 85, "force_p90": 85, "force_p95": 85, "force_max": 170,
    "force_at_full_share": 268 / 280, "strokes_kept": 30, "characters_kept": 9, "brush_points": 26 * 11 + 4 * 9,
    "brush_strokes": 30, "kept_weight_1": 0, "kept_weight_2": 9, "kept_weight_3": 0, "kept_ends_thin": 9,
    "kept_ends_full": 0, "right": 1, "seen": 0, "lag_seen": 0, "g_mismatch": 0, "click_strokes": 0,
    "ink_points": 322, "ink_before_receipt": 0, "ink_median_ms": 10, "ink_p95_ms": 10, "age_ms_median": 4, "dist_mm_median": 0.4, "frame_ms_median": 20,
    "second_contact_scans": 0, "kept_full_120": 0, "kept_full_200": 9, "kept_full_320": 0, "redrawn_points": 0,
}
NAMES = list(DEFAULT) + ["width_median_mm", "width_p05_mm", "width_p95_mm"]


class Statement23(ReckonCase):
    def reckon23(self, log: Log, **answers: object):
        return self.reckon(log, answers={**LAG, **answers})

    def none23(self, out, words: str) -> None:
        self.assertFalse(out.has(23), "s023.json was written for a `none`\n" + out.said())
        self.assertRegex(out.stdout, rf"(?m)^s023 none: {words}$", out.said())

    def test_s019_n6_a_session_of_the_brush_with_force_ink_in_time_and_no_lag_holds(self) -> None:
        # The whole default session: its numbers as worked above. Changed (R1): the widths at weight 2 with thinning ends are
        # 0.15 + 3.65 x g. A plain stroke's middle point (index 5 of 11) has g 0.478080863, so 1.894995149; a worked stroke's (index
        # 4 of 9) 0.645861306, so 2.507393766; 26 of the one and 4 of the other, the plain ones the lesser now: the median
        # (position 14.5) and the 5th (position 1.45) are 1.894995149, the 95th (position 27.55, between two of the worked ones)
        # is 2.507393766. Catches the old widths (3.4496 and 3.1429: the floor and the range of round seven) and the width of
        # `g_full`, of weight 1 or 3.
        out = self.reckon23(session())
        self.check(
            out, 23, "holds", NAMES,
            {**DEFAULT, "width_median_mm": PLAIN_MIDDLE_MM, "width_p05_mm": PLAIN_MIDDLE_MM, "width_p95_mm": WORKED_MIDDLE_MM},
        )

    def test_s019_n6_the_reckoning_rewrites_the_rule_and_reads_the_touchs_own_time_and_both_axes(self) -> None:
        # Every `rx` of the session is 2, 3 or 4 ms after the point's `t` in turn, and the worked stroke moves in both axes
        # on a pad that is 128 by 64 mm. A reckoning that took `rx` for the time (the pause of 100 ms would be 99 or 102), or
        # the same scale for x and y, or the capped time for the speed, or any other reading of the form's words, gives a
        # mismatch at a worked point: the plain strokes do not move off one axis or pause, so only these four strokes show it.
        out = self.reckon23(session(plain=0, worked=30))
        self.numbers(out, 23, ["g_mismatch"], {"g_mismatch": 0})

    def test_s019_n6_one_logged_g_that_the_rule_does_not_give_fails_and_is_counted(self) -> None:
        # Point 4 of the first extra worked stroke carries 0.655861306 (0.01 above the rule). Wrong reckoning caught: no
        # check of `g` at all, or a tolerance that lets 0.01 through.
        out = self.reckon23(session(extra=[(WORKED, {"g": {4: 0.655861306}})]))
        self.check(out, 23, "fails", values={"g_mismatch": 1})

    def test_s019_n6_a_g_full_that_the_rule_does_not_give_is_counted_too(self) -> None:
        # Point 5 of an extra stroke: `g_full` 0.509355363 (0.01 under the rule), `g` right. Catches a reckoning that checks `g` and leaves
        # `g_full` alone.
        out = self.reckon23(session(extra=[(WORKED, {"g_full": {5: 0.509355363}})]))
        self.check(out, 23, "fails", values={"g_mismatch": 1})

    def test_s019_n6_two_wrong_points_are_two_and_a_stroke_is_not_counted_whole(self) -> None:
        # Two points of one stroke, one wrong in `g` and the other in `g_full`: 2, not 1 (a stroke) and not 4.
        out = self.reckon23(session(extra=[(WORKED, {"g": {2: 0.9}, "g_full": {6: 0.6}})]))
        self.check(out, 23, "fails", values={"g_mismatch": 2})

    def test_s019_n6_a_difference_inside_a_thousandth_is_no_mismatch(self) -> None:
        # 0.0005 above and below at two points: within 0.001, so 0 and the session holds. Catches a test for equality.
        out = self.reckon23(session(extra=[(WORKED, {"g": {3: 0.688376864 + 0.0005}, "g_full": {8: 0.432434321 - 0.0005}})]))
        self.check(out, 23, "holds", values={"g_mismatch": 0})

    def test_s019_n6_a_point_whose_line_lacks_a_width_is_a_mismatch(self) -> None:
        # One `brush` line without `g_full`. A reckoning that skips what it cannot compare gives 0; the form counts it.
        log = session()
        row = next(r for r in log.rows if r["kind"] == "brush")
        del row["g_full"]
        out = self.reckon23(log)
        self.check(out, 23, "fails", values={"g_mismatch": 1})

    def test_s019_n6_a_force_missing_from_more_than_one_moving_point_in_twenty_fails(self) -> None:
        # 30 plain strokes: 300 moving points. No force on the last 10 points of one stroke and the last 5 of another (15:
        # exactly 0.95, which holds), and on 6 of the second (16: 284 / 300 = 0.9466..., which fails). A point with no force
        # takes the last force, 85, so `g` does not change and `g_mismatch` stays 0. Catches a bar at 0.95 exclusive, or at
        # another figure.
        holds = self.reckon23(session(plain=30, worked=0, no_force={0: 10, 1: 5}))
        self.check(holds, 23, "holds", values={"force_share": 0.95, "g_mismatch": 0})
        fails = self.reckon23(session(plain=30, worked=0, no_force={0: 10, 1: 6}))
        self.check(fails, 23, "fails", values={"force_share": 284 / 300, "g_mismatch": 0})

    def test_s019_n6_a_point_that_does_not_move_is_no_part_of_the_force_share(self) -> None:
        # Twenty strokes of six points that stay still with no force are added to the default session: no point of them is
        # a moving point, so `force_share` is what it was. Catches a share taken over every point (288 + 0 of 288 + 120).
        out = self.reckon23(session(extra=[(STILL, {})] * 20))
        self.check(out, 23, "holds", values={"force_share": 280 / 288, "g_mismatch": 0, "brush_points": 322 + 120})

    def test_s019_n6_the_ink_late_by_the_bar_of_statement_8_fails(self) -> None:
        # Changed (N12): 322 `ink` lines, one for each `brush` line, where there were 101 (101 is under nine tenths of 322, which is
        # now `none`). The 95th percentile is at position 0.95 x 321 = 304.95 of the sorted 322, between the values at 304 and 305.
        # Sixteen late ones (positions 306 to 321) leave it at 10 (holds); seventeen (305 to 321) put it at 10 + 0.95 x 80 = 86
        # (fails): the figure is the 95th percentile by linear interpolation, not the greatest (one line at 400 ms holds) and not
        # the median. At the bar itself (all at 50) it holds, a half millisecond over it fails.
        late = lambda n, lag: [10.0] * (BRUSH_LINES - n) + [lag] * n  # noqa: E731
        for name, latencies, verdict, p95 in (
            ("sixteen late", late(16, 90.0), "holds", 10),
            ("seventeen late", late(17, 90.0), "fails", 86),
            ("one very late", late(1, 400.0), "holds", 10),
            ("at the bar", [float(INK_BAR_MS)] * BRUSH_LINES, "holds", INK_BAR_MS),
            ("over the bar", [INK_BAR_MS + 0.5] * BRUSH_LINES, "fails", INK_BAR_MS + 0.5),
        ):
            with self.subTest(name):
                out = self.reckon23(session(latencies=latencies))
                self.check(out, 23, verdict, values={"ink_p95_ms": p95})

    PAINTED = "part 19 painted fewer points than it drew"

    def test_s019_n12_a_part_with_no_ink_line_at_all_gives_none(self) -> None:
        # N12: two noughts were within the bar and the statement held with nothing painted. The default session without its
        # `ink` lines (322 `brush` lines, no `ink`): `none`, with the line of its own, and no file. Catches the old hold.
        log = session()
        log.rows = [r for r in log.rows if r["kind"] != "ink"]
        self.none23(self.reckon23(log), self.PAINTED)

    def test_s019_n12_the_ink_lines_of_another_part_or_an_earlier_attempt_are_not_the_parts_ink(self) -> None:
        # Part 8's `ink` lines (400 of them, with the same stroke and frames) and the first attempt's, which stand before the
        # last `start` mark, are not the part's own: with no other `ink` line the part is `none`. Catches a count of every
        # `ink` line of the log.
        log = session()
        log.rows = [r for r in log.rows if r["kind"] != "ink"]
        for k in range(400):
            log.put("ink", 95000 + 20 * k, 95000 + 20 * k, part=8, stroke=1, frame=95010 + 20 * k)
        for k in range(400):
            log.put("ink", 500 + k, 500 + k, part=PART, stroke=1, frame=510 + k)  # before the `start` mark at 9000
        self.none23(self.reckon23(log), self.PAINTED)

    def test_s019_n12_ink_lines_for_exactly_nine_tenths_of_the_brush_lines_give_a_verdict_and_one_fewer_gives_none(self) -> None:
        # 30 plain strokes: 330 `brush` lines, so 297 is nine tenths exactly (10 x 297 = 9 x 330) and 296 is under it. Catches
        # a bar that is exclusive, a bar of another share (one in two, 19 in 20), and a test in floating point that loses the edge.
        at = self.reckon23(session(plain=30, worked=0, latencies=[10.0] * 297))
        self.check(at, 23, "holds", values={"ink_points": 297, "brush_points": 330, "ink_before_receipt": 0})
        under = self.reckon23(session(plain=30, worked=0, latencies=[10.0] * 296))
        self.none23(under, self.PAINTED)

    def test_s019_n12_more_ink_lines_than_brush_lines_are_no_hindrance(self) -> None:
        # A point painted twice (a redraw logs a line again) gives more `ink` lines than `brush` lines: 400 for 330, a verdict.
        out = self.reckon23(session(plain=30, worked=0, latencies=[10.0] * 400))
        self.check(out, 23, "holds", values={"ink_points": 400})

    def test_s019_n12_frames_before_their_receipt_fail_at_just_over_one_in_a_hundred_and_not_at_one_in_a_hundred(self) -> None:
        # 400 `ink` lines (330 `brush` lines): four whose frame is 5 ms before the line's `rx` are exactly one in a hundred
        # and hold; five are over and fail. A frame equal to its `rx` is not before it: 400 at 0 ms hold with none counted.
        # Everything else is right (the other bars hold), so the verdict turns on this alone. Catches a bar that is exclusive
        # or at another share, a count of the frames at or before the receipt, and a count that is not in the result.
        def run(before: int, others: float = 10.0):
            return self.reckon23(session(plain=30, worked=0, latencies=[-5.0] * before + [others] * (400 - before)))

        self.check(run(4), 23, "holds", values={"ink_points": 400, "ink_before_receipt": 4})
        self.check(run(5), 23, "fails", values={"ink_points": 400, "ink_before_receipt": 5, "g_mismatch": 0, "lag_seen": 0})
        self.check(run(0, 0.0), 23, "holds", values={"ink_points": 400, "ink_before_receipt": 0, "ink_p95_ms": 0})

    def test_s019_n12_a_clock_wrong_for_every_point_fails_though_the_95th_percentile_is_within_the_bar(self) -> None:
        # Every frame 20 ms before its receipt: `ink_p95_ms` is -20, which is at most the bar, as with no ink; the count is what
        # fails it. The case of the read: a wrong clock offset.
        out = self.reckon23(session(latencies=[-20.0] * BRUSH_LINES))
        self.check(out, 23, "fails", values={"ink_before_receipt": BRUSH_LINES, "ink_p95_ms": -20})

    def test_s019_n12_the_reasons_for_none_are_given_in_the_forms_order(self) -> None:
        # Where no ink line was drawn and another reason also holds, the other reason is the one printed: an answer missing
        # first, then too few kept strokes, and the want of ink last.
        bare = session(per_step=[1] * 9)
        bare.rows = [r for r in bare.rows if r["kind"] != "ink"]
        self.none23(self.reckon23(bare, s023_right=None), "no answer s023_right")
        self.none23(self.reckon23(bare), "part 19 kept fewer than 20 pen strokes")

    def test_s019_n6_the_ink_is_reckoned_from_receipt_not_from_the_touchs_own_clock(self) -> None:
        # The `ink` lines' own time `t` is 500 ms after their `rx`; their frames are 10 ms after `rx`. Statement 8's figure
        # from Rust is `frame - rx` (10 here); from the touch's own clock it would be -490. Catches the wrong subtraction.
        log = session()
        log.rows = [r for r in log.rows if r["kind"] != "ink"]
        ink(log, [10.0] * BRUSH_LINES, own_ahead=500)  # changed (N12): 322 lines, as the brush lines
        out = self.reckon23(log)
        self.check(out, 23, "holds", values={"ink_p95_ms": 10, "ink_median_ms": 10})

    def test_s019_n6_lag_seen_fails_and_nothing_else_does(self) -> None:
        out = self.reckon23(session(), s023_lag=1)
        self.check(out, 23, "fails", values={"lag_seen": 1, "g_mismatch": 0, "force_share": 280 / 288})

    def test_s019_n6_the_verdict_does_not_turn_on_the_weight_the_ends_or_the_other_two_answers(self) -> None:
        # Every step ended on weight 3 with full ends, or on weight 1 with thin; the owner said the brush was not right and
        # saw the pointer. Still holds: those are numbers beside the rule. Catches a verdict that reads them.
        for name, weights, ends, right, seen in (
            ("weight 3, full", [3] * 9, ["full"] * 9, 1, 0),
            ("weight 1, thin", [1] * 9, ["thin"] * 9, 1, 0),
            ("mixed, not right, pointer seen", [1, 2, 3, 1, 2, 3, 1, 2, 3], ["thin", "full"] * 4 + ["thin"], 0, 1),
        ):
            with self.subTest(name):
                out = self.reckon23(session(weights=weights, ends=ends), s023_right=right, s023_seen=seen)
                self.check(out, 23, "holds", values={"right": right, "seen": seen})

    def test_s019_n13_nineteen_kept_strokes_give_none_and_twenty_hold(self) -> None:
        # Changed (N13): the bar was 30 (29 gave none, 30 held) and is 20. The kept strokes are the `strokes` of the `brush_kept`
        # lines added up, whatever the `brush` lines are: here 30 strokes of lines and 19 kept (none), and 20 kept (holds). The
        # old figures are tried too: 29 and 25 kept hold now. Catches a count of `brush` strokes, of characters, a bar of 20
        # exclusive, and the old bar of 30.
        none = self.reckon23(session(per_step=[3, 2, 2, 2, 2, 2, 2, 2, 2]))
        self.none23(none, "part 19 kept fewer than 20 pen strokes")
        holds = self.reckon23(session(per_step=[3, 3, 2, 2, 2, 2, 2, 2, 2]))
        self.check(holds, 23, "holds", values={"strokes_kept": 20})
        for kept_strokes in (25, 29):
            with self.subTest(kept_strokes):
                out = self.reckon23(session(per_step=even(kept_strokes)))
                self.check(out, 23, "holds", values={"strokes_kept": kept_strokes})

    def test_s019_n13_the_eight_characters_as_printed_hold_33_strokes_and_a_character_in_fewer_give_a_verdict(self) -> None:
        # The eight characters hold 33 strokes as printed (the form's N13). One character joined in fewer strokes and a Return on
        # a cleared stage (a step that keeps 0) cost four strokes here and still leave 29 kept: a verdict, as the owner's fair
        # sitting must give.
        out = self.reckon23(session(per_step=[2, 0, 4, 3, 3, 4, 5, 4, 4]))
        self.numbers(out, 23, values={"strokes_kept": 29})
        self.assertNotRegex(out.stdout, r"(?m)^s023 none", out.said())

    def test_s019_n6_the_kept_strokes_are_the_pages_count_not_the_number_of_brush_lines(self) -> None:
        # Two strokes of lines and kept lines that say 20: the verdict is not `none`. Catches a reckoning that counts the
        # strokes of the `brush` lines for the bar. Changed (N13): the kept lines said 30, and now say 20, the bar itself.
        out = self.reckon23(session(plain=2, worked=0, per_step=even(20)))
        self.numbers(out, 23, ["strokes_kept"], {"strokes_kept": 20, "brush_strokes": 2})

    def test_s019_n6_an_answer_that_is_missing_gives_none_naming_the_first_in_the_forms_order(self) -> None:
        # Each of the three alone, then lag and right together: the first missing in the order lag, right, seen.
        for gone in (("s023_lag",), ("s023_right",), ("s023_seen",), ("s023_right", "s023_lag")):
            with self.subTest(gone):
                out = self.reckon23(session(), **{name: None for name in gone})
                first = next(name for name in ("s023_lag", "s023_right", "s023_seen") if name in gone)
                self.none23(out, f"no answer {first}")

    def test_s019_n6_a_session_without_part_19_has_s023_none_and_its_older_lines_as_before(self) -> None:
        # The capture tests' statement 6 session: s006 holds, the other seventeen of the old eighteen are `none`, and the
        # nineteenth line is s023, `none` for want of the part. Only the last line is new. Catches a line missing or out of
        # order, and a result file for a part that is not there.
        out = self.reckon(capture.Statement6.session())
        self.assertEqual(
            [line.split()[0] for line in out.lines()], [f"s{n:03d}" for n in [*range(1, 19), 23]], out.said(),
        )
        self.says(out, 6, "holds")
        for number in [n for n in range(1, 19) if n != 6]:
            self.assertRegex(out.stdout, rf"(?m)^s{number:03d} none\b", out.said())
        self.none23(out, "no part 19 in the session")
        self.assertEqual(out.files(), ["s006.json"], out.said())

    def test_s019_n6_a_session_of_part_19_alone_gives_its_one_result_and_eighteen_nones(self) -> None:
        # The eighteen older lines are `none` and no file of theirs is written. The folder held the stale files of an earlier
        # run (`s005.json`, `s018.json` and `s023.json`) and `s019.json`, which the rule does not remove: after the run
        # `s019.json` is there as it was, and `s023.json` is the new run's. The stale `s005.json` and `s018.json` are removed,
        # as they are by any run (the form's rule on the results folder), and no `s0NN.json` of statements 1 to 18 is written.
        before = {"s005.json": "x", "s018.json": "x", "s023.json": '{"stale": 1}', "s019.json": "keep"}
        out = self.reckon(session(), answers=dict(LAG), before=before)
        self.assertEqual([line.split()[0] for line in out.lines()], [f"s{n:03d}" for n in [*range(1, 19), 23]], out.said())
        for number in range(1, 19):
            self.assertRegex(out.stdout, rf"(?m)^s{number:03d} none\b", out.said())
        self.says(out, 23, "holds")
        self.assertEqual(out.files(), ["s019.json", "s023.json"], out.said())
        data = self.check(out, 23, "holds")
        self.assertNotIn("stale", data)

    def test_s019_n1_the_results_folder_rule_names_s023_and_still_not_s019_to_s022(self) -> None:
        # A session with no part 19 and a folder that holds an `s023.json` of an earlier run: the file goes (a `none` leaves
        # none), and `s019.json` to `s022.json`, `s000.json` and other names stay. Catches a rule that stops at s018.
        keep = {f"s0{n}.json": "keep" for n in (19, 20, 21, 22)} | {"s000.json": "keep", "other.txt": "keep"}
        out = self.reckon(capture.Statement6.session(), before={**keep, "s023.json": '{"stale": 1}', "s006.json": "x"})
        self.assertEqual(out.files(), sorted([*keep, "s006.json"]), out.said())

    def test_s019_n1_a_rehearsals_part_19_gives_its_nineteen_lines_and_writes_and_removes_no_file(self) -> None:
        # A session that is a rehearsal: its nineteen lines, s023 among them with its verdict, and no file; a stale
        # `s023.json` of the folder stays. Catches a result file for a rehearsal and a removal for one.
        out = self.reckon(session(), answers=dict(LAG), rehearsal=True, before={"s023.json": "keep", "s005.json": "keep"})
        self.assertEqual([line.split()[0] for line in out.lines()], [f"s{n:03d}" for n in [*range(1, 19), 23]], out.said())
        self.says(out, 23, "holds")
        self.assertEqual(out.files(), ["s005.json", "s023.json"], out.said())

    def test_s019_n6_a_part_19_left_in_its_middle_or_with_a_wait_passed_gives_none(self) -> None:
        # The convention for every part: no `done` line (unfinished) is `none: part 19 was not finished`; a wait passed (the
        # `note` line of `hold`) is `none: part 19 had a wait passed: hold`.
        log = session().unfinished(PART)
        self.none23(self.reckon23(log), "part 19 was not finished")
        log = session()
        log.note(PART, 50000, "hold")
        self.none23(self.reckon23(log), "part 19 had a wait passed: hold")

    def test_s019_n6_only_the_last_attempt_at_part_19_is_read(self) -> None:
        # The convention for every part but 18: a part begun again is read from its last `start` mark. The first attempt
        # (30 strokes, kept 30) stands before a second start mark; the second attempt keeps 5 strokes: `none` (under 20, N13).
        # Catches the whole part read.
        log = session()
        log.start(PART, 200000)
        add_stroke(log, 210000, WORKED)
        kept(log, 215000, [1, 1, 1, 1, 1, 0, 0, 0, 0])
        ink(log, [10.0] * 5, rx0=220000)
        self.none23(self.reckon23(log), "part 19 kept fewer than 20 pen strokes")


class Round8(ReckonCase):
    """Round eight, R2 and R6: the force taken as full on each line, the page's redraw after F (`brush_redrawn`), and the new
    numbers. Every session is made up on the default one of `brush19.session`."""

    def reckon23(self, log: Log):
        return self.reckon(log, answers=dict(LAG))

    def with_stroke(self, spec: list[tuple], **keywords: object) -> tuple[Log, int]:
        """The default session and one more stroke after it (its own `ink` lines are added), and the stroke's number."""
        log = session()
        sid = add_stroke(log, 31000, spec, **keywords)
        paint_all(log)
        return log, sid

    def test_s019_r5_the_reckonings_rule_gives_the_forms_table_of_forces_at_rest_and_at_250_mm_s(self) -> None:
        # The reckoning's own rule against the form's R5 examples: force 0, 20, 60, 200 and 400 for each of the three `full`, a stroke at rest and one
        # moving at 250 mm/s (each point's `g` worked in the form), 30 strokes logged with their table's values: 0 mismatches. Catches a power other
        # than 0.7, the old floor, a `full` that is not the line's, a share not cut at 1 (400 over 120 and 200), and a speed term of another size.
        strokes = table_strokes()
        self.assertEqual(len(strokes), 2 * len(TABLE_R5))
        log = session(plain=0, worked=0, extra=strokes, per_step=even(30))
        self.check(self.reckon23(log), 23, "holds", values={"g_mismatch": 0, "brush_points": 180})

    def test_s019_r5_one_value_of_the_table_wrong_by_more_than_a_thousandth_is_counted(self) -> None:
        # The table's row 3 (`full` 120, force 200): its fast stroke's last point (index 5) and its rest stroke's point 3, each 0.01 under the form's
        # on both widths: 2 mismatches (a point counts once whatever is wrong with it).
        strokes = table_strokes()
        for index, point in ((7, 5), (6, 3)):  # the strokes of row k are 2k (at rest) and 2k + 1 (fast)
            spec, keywords = strokes[index]
            row = list(spec[point])
            row[4] -= 0.01
            row[5] -= 0.01
            spec = list(spec)
            spec[point] = tuple(row)
            strokes[index] = (spec, keywords)
        log = session(plain=0, worked=0, extra=strokes, per_step=even(30))
        self.check(self.reckon23(log), 23, "fails", values={"g_mismatch": 2})

    def test_s019_r2_each_line_is_reckoned_with_its_own_full(self) -> None:
        # The worked stroke at `full` 120 and at 320 (the form's rule, g worked for each), each logged with its `full`: 0. The
        # same stroke at 200 logged with `full` 120 is wrong at every one of its nine points (g and g_full both differ by more
        # than 0.001 at each), so 9, and a point counts once. Catches a reckoning that forgets `full` (the old 85, or 200 for every
        # line), and one that counts a stroke whole or a width twice.
        for name, spec, full in (("120", WORKED_120, 120), ("320", WORKED_320, 320), ("150", WORKED_150, 150)):
            with self.subTest(name):
                log, _ = self.with_stroke(spec, full=full)
                self.check(self.reckon23(log), 23, "holds", values={"g_mismatch": 0})
        log, _ = self.with_stroke(WORKED, full=120)
        self.check(self.reckon23(log), 23, "fails", values={"g_mismatch": 9})

    def test_s019_r2_a_stroke_whose_full_changed_is_reckoned_with_the_full_of_each_point(self) -> None:
        # The form's second worked stroke: `full` 200 at points 0 to 4 and 120 at points 5 to 8, logged so: 0. The same widths
        # logged with 200 on every line are wrong at points 5 to 8: 4. Catches a `full` taken from the first line, the last, or
        # the stroke's most common, and a raw share taken from the last SHARE and not the last force at the point's own `full`
        # (point 7 has no force).
        log, _ = self.with_stroke(MIXED, fulls=MIXED_FULL)
        self.check(self.reckon23(log), 23, "holds", values={"g_mismatch": 0})
        log, _ = self.with_stroke(MIXED)
        self.check(self.reckon23(log), 23, "fails", values={"g_mismatch": 4})

    def test_s019_r2_a_line_with_no_full_or_a_full_that_is_no_number_above_zero_is_a_mismatch_counted_once(self) -> None:
        # Point 3 of an extra worked stroke at `full` 120 (all else right at 120): its line lacks `full`, or holds 0, a negative number,
        # or the word `wide`. Each is one mismatch though g and g_full are right at 120 (R11: the point is reckoned at 120, the start `FORCE_FULL`,
        # which is this stroke's own `full`, so the points after it stay right; at the old default, 200, the points after it would be wrong too and the
        # count would be more than one). Catches a reckoning that skips what it cannot compare, one that stops at the first, a default that is not the
        # start, and a `full` of 0 that divides by nothing.
        for name, keywords in (
            ("lacks full", {"gone": {3: "full"}}), ("zero", {"fulls": {3: 0}}), ("negative", {"fulls": {3: -120}}),
            ("a word", {"fulls": {3: "wide"}}),
        ):
            with self.subTest(name):
                log, _ = self.with_stroke(WORKED_120, full=120, **keywords)
                self.check(self.reckon23(log), 23, "fails", values={"g_mismatch": 1})

    def test_s019_r2_the_pages_redraw_after_f_is_reckoned_in_groups_of_one_press_and_one_stroke(self) -> None:
        # One stroke on the stage and two presses of F: the page logs it again at `full` 320 (redraw 1) and at `full` 120
        # (redraw 2), each with the widths that its own rule gives. Both are right: g_mismatch 0, and `redrawn_points` is 18. A
        # reckoning that groups by stroke alone would run the two redraws together as one stroke whose time goes back, and gives
        # a mismatch; one that does not read the lines gives `redrawn_points` 0.
        log, sid = self.with_stroke(WORKED)
        redrawn(log, 31000, WORKED_320, sid, 1, 320)
        redrawn(log, 31000, WORKED_120, sid, 2, 120)
        out = self.reckon23(log)
        self.check(out, 23, "holds", values={"g_mismatch": 0, "redrawn_points": 18})

    def test_s019_r2_a_redrawn_point_that_the_rule_does_not_give_is_counted(self) -> None:
        # Point 4 of a redraw at 320 carries g 0.01 above the rule; point 5 of a redraw at 120 carries a g_full 0.01 under it;
        # one line lacks `g_full` and the last point of another lacks `full` (two more redraws, 4 points in all; the point with no `full` is
        # the stroke's last, so that no later point follows from the 120 that the form has it reckoned at). Four lines, four mismatches. Catches a
        # reckoning that checks the `brush` lines alone, that skips a line it cannot compare, or one that checks `g` and not `g_full`.
        log, sid = self.with_stroke(WORKED)
        redrawn(log, 31000, WORKED_320, sid, 1, 320, g={4: 0.474788398})
        redrawn(log, 31000, WORKED_120, sid, 2, 120, g_full={5: 0.585851500})
        redrawn(log, 31000, WORKED_320, sid, 3, 320, gone={6: "g_full"})
        redrawn(log, 31000, WORKED_120, sid, 4, 120, gone={8: "full"})
        self.check(self.reckon23(log), 23, "fails", values={"g_mismatch": 4, "redrawn_points": 36})

    def test_s019_r2_a_redraw_at_the_wrong_full_for_its_widths_is_all_mismatch(self) -> None:
        # The widths of `full` 200 logged as a redraw at 120: every one of the stroke's nine points is wrong. Catches a page that
        # redrew with the old widths while saying the new `full` (a key that changed nothing), which is what the line is for.
        log, sid = self.with_stroke(WORKED)
        redrawn(log, 31000, WORKED, sid, 1, 120)
        self.check(self.reckon23(log), 23, "fails", values={"g_mismatch": 9})

    def test_s019_r2_a_redrawn_line_is_no_point_of_the_part(self) -> None:
        # With the redraws, the counts over the `brush` lines are as without: `brush_points`, `brush_strokes`, `force_share`, the
        # widths and the ink bar (the redraws have no `ink` line, and the part is still painted: 331 `brush` lines have 331 `ink`).
        # Catches a redraw counted as a point, which would add 18 points (and make a part of 331 painted lines `none`), and 18
        # to the strokes' middle widths.
        plain, _ = self.with_stroke(WORKED)
        log, sid = self.with_stroke(WORKED)
        redrawn(log, 31000, WORKED_320, sid, 1, 320)
        redrawn(log, 31000, WORKED_120, sid, 2, 120)
        base = self.numbers(self.reckon23(plain), 23)["numbers"]
        out = self.numbers(self.reckon23(log), 23)["numbers"]
        for name in ("brush_points", "brush_strokes", "force_share", "width_median_mm", "width_p05_mm", "width_p95_mm", "ink_points",
                     "force_median", "age_ms_median"):
            self.assertAlmostEqual(out[name], base[name], places=9, msg=name)
        self.assertEqual(out["brush_points"], 331)

    def test_s019_r6_numbers_how_many_steps_ended_on_each_full_and_the_note_names_the_most_often(self) -> None:
        # Steps ended on 120 twice, 200 three times and 320 four times. The note's own sentence names 320, and the sentence of
        # the weight and the ends stays as it was. A step whose `full` is another number (150) or has none is in none of the three.
        log = session(fulls=[120, 120, 200, 200, 200, 320, 320, 320, 320])
        data = self.numbers(self.reckon23(log), 23, values={"kept_full_120": 2, "kept_full_200": 3, "kept_full_320": 4})
        self.assertIn("The force taken as full kept most often was 320.", data.get("note", ""))
        self.assertIn("The weight kept most often was 2 and the ends kept most often were thin.", data.get("note", ""))
        other = session(fulls=[120, 200, 320, 150, 150, 150, 150, 150, 150])
        data = self.numbers(self.reckon23(other), 23, values={"kept_full_120": 1, "kept_full_200": 1, "kept_full_320": 1})
        self.assertIn("The force taken as full kept most often was 120.", data.get("note", ""))

    def test_s019_r6_the_note_names_the_least_full_where_the_fulls_tie(self) -> None:
        # 120, 200 and 320 each at three steps: a three-way tie, and the least, 120, is named (as the weight is). Catches a tie
        # broken toward the start, 200, or the last.
        log = session(fulls=[320, 320, 320, 200, 200, 200, 120, 120, 120])
        data = self.numbers(self.reckon23(log), 23, values={"kept_full_120": 3, "kept_full_200": 3, "kept_full_320": 3})
        self.assertIn("The force taken as full kept most often was 120.", data.get("note", ""))

    def test_s019_r6_the_sentence_of_the_full_is_left_out_where_no_step_has_a_full(self) -> None:
        # A part whose `brush_kept` lines have no `full` (a log of the older kind): the three numbers are 0 and the note has the
        # sentence of the weight and the ends alone.
        log = session()
        for row in log.rows:
            if row["kind"] == "brush_kept":
                del row["full"]
        data = self.numbers(self.reckon23(log), 23, values={"kept_full_120": 0, "kept_full_200": 0, "kept_full_320": 0})
        self.assertNotIn("force taken as full", data.get("note", ""))
        self.assertIn("The weight kept most often was 2", data.get("note", ""))

    def test_s019_r6_the_verdict_does_not_turn_on_the_full_kept(self) -> None:
        # Every step ended on 120, or on 320: the verdict is the rule's and holds. Catches a verdict that reads the number.
        for full in (120, 320):
            with self.subTest(full):
                out = self.reckon23(session(fulls=[full] * 9))
                self.check(out, 23, "holds", values={f"kept_full_{full}": 9})

    def test_s019_r1_the_width_numbers_are_the_hair_and_the_weights_greatest_width_at_weight_two(self) -> None:
        # A stroke whose middle point is g 0 gives `width` 0.15 (the hair) and one at g 1 gives 3.8, at weight 2 with thinning ends:
        # three strokes of five points each, the middle (index 2) at 0, 1 and 0.5. Only these are in the figure (the rest of the
        # session is made of 2-point strokes), so the 5th, the median and the 95th percentile are 0.15 + 0.1 x 3.65 x ...:
        # sorted [0.15, 1.975, 3.8]; position 0.1 is 0.15 + 0.1 x 1.825 = 0.3325, the median is 1.975 and position 1.9 is
        # 1.975 + 0.9 x 1.825 = 3.6175. Catches a floor under the width (round seven's 1.1) and a hair of another size.
        log = session(plain=0, worked=0, per_step=even(30))
        for mid in (0.0, 1.0, 0.5):
            add_stroke(log, 31000 + 1000 * int(mid * 2), [(10 * i, 10.0, 10.0, 85.0, mid if i == 2 else 0.2, 0.2) for i in range(5)])
        paint_all(log)
        self.numbers(
            self.reckon23(log), 23,
            values={"width_median_mm": 1.975, "width_p05_mm": 0.3325, "width_p95_mm": 3.6175},
        )


class Numbers(ReckonCase):
    """The numbers outside the rule of statement 23, each by itself, on sessions worked by hand."""

    def reckon23(self, log: Log):
        return self.reckon(log, answers=dict(LAG))

    def one_stroke(self, forces: dict[int, float], **keywords: object) -> Log:
        """A session of one plain stroke whose logged forces are changed (its `g` need not agree: these numbers are not in
        the verdict) and 30 strokes kept by the page's count."""
        log = session(plain=0, worked=0, per_step=even(30))
        add_stroke(log, 30000, [(10 * i, 10.0 + i, 30.0, 85.0, 1.0, 1.0) for i in range(11)], force=forces, **keywords)
        return paint_all(log)  # changed (N12): the stroke is painted, so that the verdict is not `none` for want of ink lines

    def test_s019_n6_numbers_the_strokes_and_characters_kept_and_the_points_of_the_brush(self) -> None:
        # Kept per step 3, 0, 5, 1, 1, 6, 4, 8, 2 = 30: nine lines, eight with a stroke on the stage.
        out = self.reckon23(session(per_step=[3, 0, 5, 1, 1, 6, 4, 8, 2]))
        self.numbers(out, 23, values={"strokes_kept": 30, "characters_kept": 8, "brush_points": 322, "brush_strokes": 30})

    def test_s019_n6_numbers_how_many_steps_ended_on_each_weight_and_ends_and_the_note_names_the_most_often(self) -> None:
        # Weights 1, 2, 2, 3, 3, 3, 2, 1, 3: two ones, three twos, four threes. Ends full at steps 2, 4 and 6 and thin at the
        # other six. The note: weight 3 and thin.
        out = self.reckon23(
            session(weights=[1, 2, 2, 3, 3, 3, 2, 1, 3], ends=["thin", "full", "thin", "full", "thin", "full", "thin", "thin", "thin"])
        )
        data = self.numbers(
            out, 23, values={"kept_weight_1": 2, "kept_weight_2": 3, "kept_weight_3": 4, "kept_ends_thin": 6, "kept_ends_full": 3}
        )
        self.assertIn("The weight kept most often was 3 and the ends kept most often were thin.", data.get("note", ""))

    def test_s019_n6_the_note_names_the_least_weight_where_the_weights_tie(self) -> None:
        # Weights 1, 2 and 3 each at three steps: a three-way tie, and the least weight, 1, is named. The ends are full at
        # four steps and thin at five (nine steps cannot tie two ways): thin. Catches a tie broken toward the last weight.
        out = self.reckon23(session(weights=[1, 1, 1, 2, 2, 2, 3, 3, 3], ends=["full"] * 4 + ["thin"] * 5))
        data = self.numbers(out, 23)
        self.assertIn("The weight kept most often was 1 and the ends kept most often were thin.", data.get("note", ""))

    def test_s019_n6_numbers_the_answers_right_and_seen(self) -> None:
        out = self.reckon(session(), answers={**LAG, "s023_right": 0, "s023_seen": 1})
        self.numbers(out, 23, values={"right": 0, "seen": 1, "lag_seen": 0})

    def test_s019_n6_numbers_the_force_of_the_moving_points_that_have_one(self) -> None:
        # One stroke of 11 points, moving from the second on (ten moving points, 1 to 10), with the forces -1, 17, 34, 51, 68,
        # 85, 102, 119, 136, 340 at points 1 to 10. Point 1 has none, so 9 of the 10 have one: force_share 0.9. Sorted: 17,
        # 34, 51, 68, 85, 102, 119, 136, 340. The median (position 4) is 85; the 90th (position 7.2) is 136 + 0.2 x 204 =
        # 176.8; the 95th (position 7.6) is 136 + 0.6 x 204 = 258.4; the greatest is 340. Point 0 (85) is not moving and is in
        # none of them. Catches a median over every point, the -1 counted as a force, or a percentile taken by rank.
        forces = {1: -1, 2: 17, 3: 34, 4: 51, 5: 68, 6: 85, 7: 102, 8: 119, 9: 136, 10: 340}
        out = self.reckon23(self.one_stroke(forces))
        self.numbers(
            out, 23, values={"force_share": 0.9, "force_median": 85, "force_p90": 176.8, "force_p95": 258.4, "force_max": 340},
        )

    def test_s019_n6_numbers_the_share_of_force_at_full_and_above(self) -> None:
        # Moving forces 84, 85, 86 and the rest -1: three have one, two at 85 or more: 2 / 3. Catches a bar above 85.
        forces = {i: -1 for i in range(1, 11)} | {1: 84, 2: 85, 3: 86}
        out = self.reckon23(self.one_stroke(forces))
        self.numbers(out, 23, values={"force_at_full_share": 2 / 3, "force_median": 85})

    def test_s019_n6_numbers_the_strokes_that_clicked(self) -> None:
        # `pressure` lines of the part: stroke 7 at stages 1 and 2 (once), stroke 8 at stage 0 (no), stroke -1 at stage 1 (no
        # stroke), stroke 9 at stage 3: 2. A line of another part's stroke 10 at stage 1 is not of the part.
        log = session()
        for sid, stage in ((7, 1), (7, 2), (8, 0), (-1, 1), (9, 3)):
            log.put("pressure", 60000 + sid, part=PART, stroke=sid, value=8, stage=stage)
        log.put("pressure", 61000, part=17, stroke=10, value=8, stage=1)
        out = self.reckon23(log)
        self.numbers(out, 23, values={"click_strokes": 2})

    def test_s019_n6_numbers_the_median_age_and_distance_of_the_scan_leaving_out_what_was_not_measured(self) -> None:
        # Age 2, 4, 6 and distance 0.1, 0.3, 0.5, and a point at -1 for both: medians 4 and 0.3. Catches a median with the
        # -1 in it (3 and 0.2).
        log = session()
        log.rows = [r for r in log.rows if r["kind"] != "brush"]
        sid = log.new_stroke()
        for i, (age, dist) in enumerate(((2, 0.1), (4, 0.3), (6, 0.5), (-1, -1))):
            log.put("brush", 30000 + 10 * i, part=PART, stroke=sid, x=0.1, y=0.1, force=85.0 if age > 0 else -1,
                    age_ms=age, dist_mm=dist, g=1.0, g_full=1.0)
        paint_all(log)  # changed (N12): one ink line for each of the four brush lines
        out = self.reckon23(log)
        self.numbers(out, 23, values={"age_ms_median": 4, "dist_mm_median": 0.3})

    def test_s019_n6_numbers_the_middle_width_of_the_strokes_at_weight_two_with_thinning_ends(self) -> None:
        # Changed (R1): one worked stroke and three plain: the middle widths are 2.507393766 (index 4 of 9, g 0.645861306) and
        # 1.894995149 three times (index 5 of 11, g 0.478080863); sorted, the 5th (position 0.15) and the median (position 1.5)
        # are 1.894995149 and the 95th (position 2.85) is 1.894995149 + 0.85 x 0.612398617 = 2.415534... A stroke of two points is
        # no stroke of the figure. Catches the width of `g_full`, of weight 1 or 3, of the first or last point, and the old
        # `1.1 + 2.7 g`.
        log = session(plain=0, worked=0, per_step=even(30))
        add_stroke(log, 30000, WORKED)
        for k in range(3):
            add_stroke(log, 31000 + 1000 * k, [(10 * i, 10.0 + i, 30.0, 85.0, g, 0.5) for i, g in enumerate(PLAIN_G)])
        add_stroke(log, 40000, [(0, 5.0, 5.0, 85.0, 0.1, 0.1), (10, 6.0, 5.0, 85.0, 0.1, 0.1)])
        paint_all(log)  # changed (N12): the strokes are painted
        out = self.reckon23(log)
        self.numbers(
            out, 23, values={
                "width_median_mm": PLAIN_MIDDLE_MM, "width_p05_mm": PLAIN_MIDDLE_MM,
                "width_p95_mm": PLAIN_MIDDLE_MM + 0.85 * (WORKED_MIDDLE_MM - PLAIN_MIDDLE_MM),
            },
        )

    def test_s019_n6_numbers_the_time_between_frames(self) -> None:
        # Frames 1000, 1016, 1033, 1033, 1050, 1066: distinct and sorted, the gaps are 16, 17, 17, 16: median 16.5. A
        # frame that two points share is one frame. Catches the gaps of the lines (0 twice) or of the unsorted file order.
        # Changed (N11): the six lines were at `rx` 900 to 905, before the `start` mark of part 19 at 9000, where the form says
        # they are not read, so the figure was 0; they stand after the mark now, as `brush19.ink` puts its lines (at 90000).
        # Changed (N12): the frames are 90000 more, so that each is after its line's `rx` (5 ms before: no frame before its
        # receipt), the gaps being the same; and 290 more lines on the frame 91033 stand beside the six, since the part's `ink`
        # lines are to be nine tenths of its 322 `brush` lines (a frame that two points share is still one frame).
        log = session()
        log.rows = [r for r in log.rows if r["kind"] != "ink"]
        frames = [91033, 91000, 91066, 91016, 91033, 91050] + [91033] * 290
        for k, frame in enumerate(frames):
            log.put("ink", frame - 5, frame - 5, part=PART, stroke=1, frame=frame)
        out = self.reckon23(log)
        self.numbers(out, 23, values={"frame_ms_median": 16.5, "ink_points": 296, "ink_before_receipt": 0})

    def test_s019_n6_numbers_the_scans_with_two_contacts_touching(self) -> None:
        # Scan 9001 has two touching contacts, 9002 one, 9003 two touching and one hovering (state 2: still two), 9004 one
        # touching and one hovering (one): 2 scans. Catches a count of contacts, or of the hovering ones as touching.
        log = session()
        for scan, states in ((9001, (4, 4)), (9002, (4,)), (9003, (4, 4, 2)), (9004, (4, 2))):
            for k, state in enumerate(states):
                log.contact_stroke(PART, "x", [30], steps=[], t0=70000 + scan, scans=[scan], state=state, x0=0.2 + 0.1 * k)
        out = self.reckon23(log)
        self.numbers(out, 23, values={"second_contact_scans": 2})


if __name__ == "__main__":
    unittest.main()
