"""Statement 19 for round five: what the reckoning reads of the private path, and the figures it gains
(decisions R1 to R6 and W5 of the brief's last section; the form is harness/F.1/SESSION.md).

Every session is made up in `f1.py` and worked out by hand in the comments. A comment on each test names the wrong
reckoning that it catches. None of it is a line, a point or a figure of the owner's first sitting: each session only
has the same shape as something that sitting showed.

A test that the reckoning as it stands already passes says so in its comment ("passes now"): it guards a fix that
would go too far.
"""

from __future__ import annotations

import unittest

from f1 import H, W, X0, Log, ReckonCase
from test_reckon_force import block_log, doc_log, force_log, hook_log, paths_log


def matching(log: Log, x0: float, t0: int) -> None:
    """A documented stroke of five points from rx `t0` at `x0` (a mm a step, its clock 100 ms ahead of rx) and
    the private stroke that matches it: five scans from rx `t0` - 5, each contact 3 mm ahead of its point."""
    log.touch_stroke(1, "light", [1] * 4, t0=t0, x0=x0, own=100)
    log.contact_stroke(1, "light", [10] * 5, t0=t0 - 5, xs=[x0 + (j + 3) / W for j in range(5)])


class WriteMode(ReckonCase):
    """R1: a contact line is read only if it was received while write mode was on."""

    def test_s019_r1_a_private_stroke_made_before_the_pad_was_held_is_no_stroke(self) -> None:
        # The page starts the reader before the pad is held, so a touch made in between is on the private path
        # alone. Wrong reckoning caught: counting it, which gives the private path a stroke the documented path
        # lacks and fails statement 4.
        log = paths_log()
        log.windows = False
        log.hold(500)
        log.release(5000)
        log.contact_stroke(1, "light", [10] * 5, t0=100, x0=0.75)  # before the hold: rx 100 to 140
        out = self.reckon(log)
        self.check(out, 4, "holds", values={"strokes_private": 1, "strokes_only_private": 0, "points_private": 5})

    def test_s019_r1_a_stroke_after_write_mode_ended_is_not_read_and_a_second_window_is(self) -> None:
        # Two windows, [500, 2000] and [4000, 6000], each with a documented stroke and its private stroke; a third
        # private stroke at rx 3000, between them. Wrong reckoning caught: reading from the first
        # `write_mode_began` to the end of the log, or only the first window.
        log = Log().devices()
        log.windows = False
        log.hold(500)
        matching(log, X0, 1000)
        log.release(2000)
        log.contact_stroke(1, "light", [10] * 5, t0=3000, x0=0.75)
        log.hold(4000)
        matching(log, 0.5, 4500)
        log.release(6000)
        out = self.reckon(log)
        self.check(
            out, 4, "holds",
            values={"strokes_private": 2, "points_private": 10, "strokes_only_private": 0, "points_documented": 10},
        )

    def test_s019_r1_a_start_killed_in_write_mode_leaves_nothing_open_in_the_next(self) -> None:
        # The first start holds the pad and is killed (no `write_mode_ended`). The second start, after a restart of
        # the machine (its times are smaller), makes a private stroke at rx 100 before it holds the pad at 300.
        # Wrong reckoning caught: a window that runs on from one start into the next.
        log = Log().devices()
        log.windows = False
        log.begin(10)
        log.hold(20)
        matching(log, X0, 1000)
        log.begin(5)
        log.contact_stroke(1, "light", [10] * 5, t0=100, x0=0.75)
        log.hold(300)
        log.release(400)
        out = self.reckon(log)
        self.check(out, 4, "holds", values={"strokes_private": 1, "strokes_only_private": 0, "points_private": 5})

    def test_s019_r1_the_windows_are_found_over_every_line_not_only_over_those_read(self) -> None:
        # Part 1 is begun again: its `start` mark stands after the first window's `write_mode_began` (which carries
        # part 1) in the order of the log, so a reckoning that found the windows only among the lines it reads, from
        # the last mark of the part, would not see that window begin and would read no contact. Wrong reckoning
        # caught: that. (Passes now: the reckoning as it stands reads contacts everywhere.)
        log = Log().devices()
        log.windows = False
        log.hold(500, part=1)
        log.start(1, 600)
        matching(log, X0, 1000)
        log.release(5000, part=1)
        out = self.reckon(log)
        self.check(out, 4, "holds", values={"strokes_private": 1, "points_private": 5})


def sets_log(light, normal, firm) -> Log:
    """The three sets of part 1 on the private path; a stroke is (pressures, options of `contact_stroke`)."""
    log = Log().devices()
    t0 = 1000
    for tag, strokes in (("light", light), ("normal", normal), ("firm", firm)):
        for pressures, options in strokes:
            log.contact_stroke(1, tag, pressures, t0=t0, **options)
            t0 += 1000
    return log


BASE_LIGHT = [([c] * 5, {}) for c in (8, 9, 10, 11, 12)]
BASE_NORMAL = [([20, 20, 21, 22, 40], {"steps": [1, 2, 3, 4]})]
BASE_FIRM = [([30] * 5, {})] * 4 + [([40] * 5, {})]
SAME_AS_BASE = {
    "moving_share_pressed": 1.0, "median_light": 10, "median_normal": 21.5, "median_firm": 30,
    "firm_light_ratio": 3.0, "firm_above_p80_share": 1.0, "roughness_light": 0, "roughness_firm": 0, "raw_max": 40,
}


class TouchingSamples(ReckonCase):
    """R2: only touching samples count, and a private stroke is a run of them."""

    def test_s019_r2_hovering_samples_around_a_touch_are_no_moving_samples_without_pressure(self) -> None:
        # Each light stroke is two hovering samples (state 2, pressure 0), five touching ones at its pressure
        # and two hovering again. Wrong reckoning caught: counting the hovering ones, which are moving samples of
        # pressure 0: the share pressed falls and the roughness of the light set rises, so statement 1 fails.
        light = [([0, 0] + [c] * 5 + [0, 0], {"state": [2, 2, 4, 4, 4, 4, 4, 2, 2]}) for c in (8, 9, 10, 11, 12)]
        out = self.reckon(sets_log(light, BASE_NORMAL, BASE_FIRM))
        self.check(out, 1, "holds", values=SAME_AS_BASE)

    def test_s019_r2_the_states_3_4_and_5_touch_and_the_others_do_not(self) -> None:
        # One stroke through the states 0 to 7, every contact at pressure 10: three samples touch (3, 4, 5), in
        # one run, so `points_private` is 3 and `strokes_private` 1. Wrong reckoning caught: any other set of
        # states, or counting a hovering contact that has a pressure.
        log = Log().devices()
        log.contact_stroke(1, "light", [10] * 8, state=[0, 1, 2, 3, 4, 5, 6, 7])
        log.touch_stroke(1, "light", [1] * 2, t0=1030, x0=X0 + 3 / W, own=100)
        out = self.reckon(log)
        numbers = self.result(out, 4)["numbers"]
        self.assertEqual(numbers["points_private"], 3, numbers)
        self.assertEqual(numbers["strokes_private"], 1, numbers)

    def test_s019_r2_a_stroke_that_hovers_between_two_touches_is_two_strokes(self) -> None:
        # One `stroke` whose states are 4 4 4 2 2 4 4 4: two private strokes of three, matched by two documented
        # strokes. Wrong reckoning caught: one stroke for each `stroke` field, which gives `strokes_private` 1.
        log = Log().devices()
        log.contact_stroke(1, "light", [10] * 8, t0=995, state=[4, 4, 4, 2, 2, 4, 4, 4])
        log.touch_stroke(1, "light", [1, 1], t0=1000, own=100)  # the points at mm 0, 1, 2, as the first run
        log.touch_stroke(1, "light", [1, 1], t0=1050, x0=X0 + 5 / W, own=100)  # mm 5, 6, 7, as the second
        out = self.reckon(log)
        self.check(
            out, 4, "holds",
            values={"strokes_private": 2, "points_private": 6, "strokes_only_private": 0, "strokes_documented": 2},
        )

    def test_s019_r2_a_stroke_with_no_touching_sample_is_no_stroke(self) -> None:
        # A hovering finger that never touches: one `stroke` of non-touching samples (states 1, 2 and 6, 7), beside
        # a touch that the documented path has too. Wrong reckoning caught: a private stroke for it, which no
        # documented stroke is paired with.
        log = Log().devices()
        matching(log, X0, 1000)
        log.contact_stroke(1, "light", [0] * 6, t0=3000, x0=0.75, state=[1, 2, 2, 2, 6, 7])
        out = self.reckon(log)
        self.check(out, 4, "holds", values={"strokes_private": 1, "strokes_only_private": 0, "points_private": 5})

    def test_s019_r2_a_line_with_no_state_is_touching_when_its_pressure_is_above_0(self) -> None:
        # A session made before this round: no `state`. A light stroke of four moving samples of pressure 0 is left
        # out (its samples do not touch), where a state 4 would count them. Wrong reckoning caught: a line without
        # a state that always counts, which brings the share of moving samples pressed to 44 of 48, under 0.95.
        light = BASE_LIGHT + [([0] * 5, {"state": None})]
        out = self.reckon(sets_log(light, BASE_NORMAL, BASE_FIRM))
        self.check(out, 1, "holds", values=SAME_AS_BASE)

    def test_s019_r2_without_a_state_anywhere_every_sample_with_a_pressure_counts(self) -> None:
        # Passes now. The same base sets with no `state` on any line: every sample has a pressure, so every one counts
        # and the figures are the base's. Wrong reckoning caught: reading no sample where there is no `state`.
        bare = lambda strokes: [(pressures, {**options, "state": None}) for pressures, options in strokes]  # noqa: E731
        out = self.reckon(sets_log(bare(BASE_LIGHT), bare(BASE_NORMAL), bare(BASE_FIRM)))
        self.check(out, 1, "holds", values=SAME_AS_BASE)

    def test_s019_r2_the_hovering_contacts_of_a_scan_are_no_part_of_it(self) -> None:
        # Each scan holds the touching contact 3 mm from the point and a hovering one at the point itself. Wrong
        # reckoning caught: the nearest contact of the scan taken whatever its state, which gives a distance of 0.
        log = paths_log()
        for j in range(5):
            log.put(
                "contact", 995 + 10 * j, part=1, tag="light", scan=j + 1, stroke=900, state=2, identifier=9,
                x=X0 + j / W, y=0.5, pressure=0.0, f48=0.0, raw="00" * 96,
            )
        out = self.reckon(log)
        self.check(out, 4, "holds", values={"distance_median_mm": 3, "points_private": 5, "strokes_private": 1})


class Statement3Round5(ReckonCase):
    """R3."""

    def test_s019_r3_a_stroke_of_minus_1_never_makes_a_stroke_with_a_click(self) -> None:
        # Two `pressure` lines of no touch: stage 1 and then stage 0. Wrong reckoning caught: taking -1 as a
        # stroke with a click, which leaves the stage 0 line out of `pressure_events_no_click` (0, not 1).
        out = self.reckon(doc_log(light_events=[(1010, 5, -1, 1), (1020, 7, -1, 0)]))
        self.check(out, 3, "holds", values={"pressure_events_no_click": 1, "pressed_share_light": 0})

    def test_s019_r3_the_note_says_what_each_share_is_over(self) -> None:
        # One stroke of four moving samples in the light and the normal set; the firm stroke has a click, so the
        # firm share is over nothing. Wrong reckoning caught: a share of nothing given as if it were of something.
        out = self.reckon(doc_log(firm_events=[(3010, 5, None, 1)]))
        data = self.check(out, 3, "holds", values={"pressed_share_firm": 0})
        note = data["note"]
        self.assertIn("pressed_share_light is over 4 moving samples in 1 strokes.", note)
        self.assertIn("pressed_share_normal is over 4 moving samples in 1 strokes.", note)
        self.assertIn("pressed_share_firm is over no moving sample, so it says nothing.", note)

    def test_s019_r3_a_pass_of_clicks_costs_nothing_with_ten_clicked_strokes(self) -> None:
        # Ten strokes of part 3, each with a `pressure` line of stage 1: the clicks are all there and only the page's
        # count failed (W1). Wrong reckoning caught: the pass of `clicks` taken as any pass, which gives no verdict.
        log = doc_log(clicks=10)
        log.pass_key(3, 20000, "clicks")
        out = self.reckon(log)
        data = self.check(out, 3, "holds", values={"click_strokes": 10})  # round six (Z4): was `pressed_share_click` 1.0
        self.assertRegex(data["note"], r"the wait clicks was passed in part 3")

    def test_s019_r3_a_pass_of_clicks_with_nine_clicked_strokes_gives_no_verdict(self) -> None:
        # Passes now: nine is not ten, and the pass costs the verdict as any pass does.
        log = doc_log(clicks=9)
        log.pass_key(3, 20000, "clicks")
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s003 none: part 3 had a wait passed: clicks$", out.said())
        self.assertFalse(out.has(3))

    def test_s019_r3_ten_clicks_forgive_the_wait_clicks_and_no_other(self) -> None:
        # Passes now: ten clicked strokes and a pass of the wait `touch` as well: that one still costs the verdict.
        log = doc_log(clicks=10)
        log.pass_key(3, 20000, "touch")
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s003 none: part 3 had a wait passed: touch$", out.said())

    def test_s019_r3_ten_pressure_lines_of_no_touch_are_no_ten_clicked_strokes(self) -> None:
        # Passes now: ten `pressure` lines of stage 1 whose stroke is -1 are for no touch, so not ten strokes.
        log = doc_log(clicks=2)
        for k in range(10):
            log.put("pressure", 8000 + k, part=3, tag="click", stroke=-1, value=8, stage=1)
        log.pass_key(3, 20000, "clicks")
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s003 none: part 3 had a wait passed: clicks$", out.said())


class Statement4Round5(ReckonCase):
    """R4."""

    def test_s019_r4_the_difference_on_receipt_beside_the_difference_of_the_paths_own_clocks(self) -> None:
        # Five documented points, their own clock 100 ms ahead of rx, at rx 1000 + 10 i; the contact each finds is
        # of the scan at rx 995 + 10 i, whose own clock is 3000 ms behind its rx. By the own clocks the difference
        # is 1100 - (995 - 3000) = 3105; on receipt 1100 - 995 = 105. Wrong reckoning caught: the point's `rx` less
        # the contact's `rx` (5), or the two own times (3105) under the new name.
        log = Log().devices()
        log.touch_stroke(1, "light", [1] * 4, t0=1000, own=100)
        log.contact_stroke(1, "light", [10] * 5, t0=995, own=-3000, xs=[X0 + (j + 3) / W for j in range(5)])
        out = self.reckon(log)
        data = self.check(
            out, 4, "holds", ["receipt_diff_median_ms"],
            {"receipt_diff_median_ms": 105, "clock_diff_median_ms": 3105},
        )
        self.assertRegex(data["note"], r"middle of a ramp")


class Statement7Round5(ReckonCase):
    """R5."""

    def test_s019_r5_the_private_interval_and_rate_are_on_rx_and_its_speed_on_t(self) -> None:
        # Private samples 10 ms apart on rx and 8 ms apart on t (a nominal count), 1 mm a step: the interval is 10
        # and the rate 100 (on t they would be 8 and 125); the speed of a hook's last samples is still 125 mm/s, by
        # t. The documented figures are as before. Wrong reckoning caught: any private interval on t.
        out = self.reckon(hook_log(private_dt=10, private_t_dt=8))
        self.check(
            out, 7, "holds",
            values={
                "interval_median_ms_private": 10, "rate_hz_private": 100, "interval_p95_ms_private": 10,
                "hook_speed_median_private": 125, "interval_median_ms_documented": 10,
            },
        )


class Statement2Round5(ReckonCase):
    """R6."""

    @staticmethod
    def writing(log: Log) -> Log:
        """Part 15's private samples: a stroke of five touching ones, none moving, of pressure 10 to 50, between two
        hovering ones of pressure 90."""
        log.contact_stroke(
            15, "loop", [90, 10, 20, 30, 40, 50, 90], steps=[0] * 6, t0=60000, state=[2, 4, 4, 4, 4, 4, 2]
        )
        return log

    def test_s019_r6_the_pressure_of_writing_over_the_touching_samples_of_part_15(self) -> None:
        # Five values 10 .. 50, moving or not: p50 = 30, p90 at position 3.6 = 46, p95 at 3.8 = 48, p99 at 3.96 =
        # 49.6. The hovering 90s are no sample. Wrong reckoning caught: the moving samples only (none move), the
        # hovering ones counted (p99 would be 90), or another percentile.
        out = self.reckon(self.writing(force_log()))
        self.check(
            out, 2, "holds",
            ["writing_p50", "writing_p90", "writing_p95", "writing_p99"],
            {"writing_p50": 30, "writing_p90": 46, "writing_p95": 48, "writing_p99": 49.6},
        )

    def test_s019_r6_without_part_15_the_writing_numbers_are_not_given(self) -> None:
        # Passes now.
        out = self.reckon(force_log())
        numbers = self.check(out, 2, "holds")["numbers"]
        for name in ("writing_p50", "writing_p90", "writing_p95", "writing_p99"):
            self.assertNotIn(name, numbers)

    def test_s019_r6_the_private_pressure_at_the_scan_nearest_each_rise_of_the_stage(self) -> None:
        # Ten scans of one stroke (tag `stage`, so in no set) every 10 ms from rx 50000, pressures 100, 200 .. 1000.
        # The documented path's stages, in two touches: 0 at 50020, 1 at 50033 (a rise to 1: the nearest scan is
        # that of rx 50030, 400), 2 at 50061 (a rise to 2: scan 50060, 700), 2 at 50070 (no rise); and 1 at 50085
        # (the first line of its touch: a rise to 1; 5 ms from the scans at 50080 and 50090, the earlier: 900) and 2
        # at 50095 (a rise to 2: scan 50090, 1000). Medians: to 1 of 400 and 900 is 650, to 2 of 700 and 1000 is 850.
        # Wrong reckoning caught: the later scan on a tie (1000 for the 900: the median to 1 would be 700), a line
        # that is no rise counted (50070 would add a 2 of 800), a first line of stage 1 not counted as a rise.
        log = force_log()
        log.contact_stroke(1, "stage", [100 * k for k in range(1, 11)], t0=50000, steps=[0] * 9)
        for rx, stroke, stage in (
            (50020, 9001, 0), (50033, 9001, 1), (50061, 9001, 2), (50070, 9001, 2), (50085, 9002, 1), (50095, 9002, 2),
        ):
            log.put("pressure", rx, part=1, tag="stage", stroke=stroke, value=3.0, stage=stage)
        self.writing(log)
        out = self.reckon(log)
        self.check(
            out, 2, "holds", ["stage1_at_median", "stage2_at_median"],
            {"stage1_at_median": 650, "stage2_at_median": 850},
        )

    def test_s019_r6_three_rises_to_1_have_their_median_and_not_their_mean(self) -> None:
        # Rises to 1 at the scans of 100 (rx 50001), 200 (50011) and 900 (50081): the median 200, where the mean is 400;
        # to 2 at 300 (50021): 300.
        log = force_log()
        log.contact_stroke(1, "stage", [100 * k for k in range(1, 11)], t0=50000, steps=[0] * 9)
        for rx, stroke, stage in ((50001, 9001, 1), (50011, 9002, 1), (50021, 9002, 2), (50081, 9003, 1)):
            log.put("pressure", rx, part=1, tag="stage", stroke=stroke, value=3.0, stage=stage)
        out = self.reckon(log)
        self.check(out, 2, "holds", values={"stage1_at_median": 200, "stage2_at_median": 300})

    @staticmethod
    def scans_and_rises(log: Log, minus_one: bool = False) -> Log:
        """Ten scans of one stroke (tag `stage`, so in no set) every 10 ms from rx 50000, pressures 100, 200 .. 1000. Three
        `pressure` lines whose own time `t` is well before the `rx` at which they were received (the pad's event is
        received late): the stroke 9001 rises to stage 1 at t 50033 (rx 50095) and to stage 2 at t 50061 (rx 50096),
        and the stroke 9002 rises to stage 1 at t 50085 (rx 50099), as far from the scan of 50080 as from that of 50090.
        With `minus_one`, two more lines of stroke -1, stage 1 at t 50081 and stage 2 at t 50091."""
        log.contact_stroke(1, "stage", [100 * k for k in range(1, 11)], t0=50000, steps=[0] * 9)
        for rx, t, stroke, stage in (
            (50095, 50033, 9001, 1), (50096, 50061, 9001, 2), (50099, 50085, 9002, 1),
        ):
            log.put("pressure", rx, t, part=1, tag="stage", stroke=stroke, value=3.0, stage=stage)
        if minus_one:
            log.put("pressure", 50097, 50081, part=1, tag="stage", stroke=-1, value=3.0, stage=1)
            log.put("pressure", 50098, 50091, part=1, tag="stage", stroke=-1, value=3.0, stage=2)
        return log

    def test_s019_x9_the_scan_of_a_rise_is_the_one_nearest_the_lines_own_time_and_not_its_receipt(self) -> None:
        # By `t`: the rise to 1 at 50033 is nearest the scan of 50030 (400), the rise to 1 at 50085 is as near the scans of
        # 50080 and 50090 and takes the earlier (900), the rise to 2 at 50061 is nearest 50060 (700): the medians 650 and
        # 700. By `rx` (50095, 50099, 50096) every rise would take the scan of 50090 (1000). Wrong reckoning caught: the
        # scan nearest `rx`, or the later scan of two as near.
        out = self.reckon(self.scans_and_rises(force_log()))
        self.check(
            out, 2, "holds", ["stage1_at_median", "stage2_at_median"], {"stage1_at_median": 650, "stage2_at_median": 700}
        )

    def test_s019_x9_a_line_of_stroke_minus_1_is_no_rise(self) -> None:
        # The same session with a line of stroke -1 at stage 1 (t 50081, which would take 900) and one at stage 2 (t 50091,
        # which would take 1000): they are for no touch and change nothing. Wrong reckoning caught: taking -1 as a stroke
        # (the medians would be 900 and 850).
        out = self.reckon(self.scans_and_rises(force_log(), minus_one=True))
        self.check(
            out, 2, "holds", ["stage1_at_median", "stage2_at_median"], {"stage1_at_median": 650, "stage2_at_median": 700}
        )

    def test_s019_x9_lines_of_stroke_minus_1_alone_give_no_rise(self) -> None:
        # Stage 0, 1 and 2 lines of stroke -1: a rise on each of the later two if -1 were a stroke. Both numbers are 0
        # (the median of none).
        log = force_log()
        log.contact_stroke(1, "stage", [100 * k for k in range(1, 11)], t0=50000, steps=[0] * 9)
        for rx, stage in ((50033, 0), (50041, 1), (50061, 2)):
            log.put("pressure", rx, part=1, tag="stage", stroke=-1, value=3.0, stage=stage)
        out = self.reckon(log)
        self.check(out, 2, "holds", values={"stage1_at_median": 0, "stage2_at_median": 0})


class Statement5Round5(ReckonCase):
    """W5: the finger and the palm are told apart by their paths."""

    NEW = ["palm_touching_share_down1", "palm_touching_share_down2", "palm_first_as_pen", "palm_arrivals_while_drawing"]

    @staticmethod
    def palm_first_log() -> Log:
        """The palm lands first in each palm-down block (two strokes each): the palm is a contact of identifier 2
        (pressure 99) that stands six scans, moves 5 mm (1 mm a scan from the second) and is alone in the first
        two; the finger (identifier 1) comes into the third scan and moves 9 mm in four, 300 mm/s, at 22 in the
        blocks with the palm down and 20 in the others. Then the slow stroke: the palm stands from rx 5000 to 5090 and
        the finger comes down at 5050 (an arrival that is the finger's own landing), the palm comes again for five
        scans at 5200 and at 5300 (arrivals while the finger draws, which is of 20 before rx 5200, 30 until 5300 and 10
        after). Documented touches in the block `down1`: the pen on the palm's contact, the pen on the finger's, and
        one that is not the pen on the palm's."""
        log = Log().devices()
        t0 = 1000
        for tag, p in (("down1", 22), ("up1", 20), ("down2", 22), ("up2", 20)):
            for _ in range(2):
                if tag in ("down1", "down2"):
                    log.contact_stroke(5, tag, [p] * 4, steps=[3, 3, 3], t0=t0 + 20, identifier=1)
                    scans = [log.scans + 1, log.scans + 2] + log.last_scans
                    log.scans += 2
                    log.contact_stroke(5, tag, [99] * 6, steps=[1] * 5, t0=t0, y=0.25, identifier=2, scans=scans)
                else:
                    log.contact_stroke(5, tag, [p] * 4, steps=[3, 3, 3], t0=t0, identifier=1)
                t0 += 500
        # The first palm-down block begins at rx 1000: its palm's first scan is at rx 1000, its finger's first at 1020;
        # the palm and the finger are 16 mm apart in y.
        log.touch_stroke(5, "down1", [], t0=1005, x0=X0, y=0.25, pen=1)  # on the palm, alone in the scan of rx 1000
        log.touch_stroke(5, "down1", [], t0=1045, x0=X0 + 6 / W, y=0.5, pen=1)  # on the finger: the scan of rx 1040
        log.touch_stroke(5, "down1", [], t0=1005, x0=X0, y=0.25, pen=0)  # on the palm, but not the pen
        slow = [20 if rx < 5200 else 30 if rx < 5300 else 10 for rx in range(5050, 5401, 10)]
        log.contact_stroke(5, "slow", slow, steps=[1] + [0] * 34, t0=5050, identifier=1)
        finger_scans = list(log.last_scans)
        first = [log.scans + k for k in range(1, 6)]
        log.scans += 5
        log.contact_stroke(
            5, "slow", [50] * 10, steps=[0] * 9, t0=5000, y=0.25, identifier=2, scans=first + finger_scans[:5]
        )
        for arrival in (5200, 5300):
            index = (arrival - 5050) // 10
            log.contact_stroke(
                5, "slow", [50] * 5, steps=[0] * 4, t0=arrival, y=0.25, identifier=2, scans=finger_scans[index:index + 5]
            )
        for arrival in (5050, 5200, 5300):
            log.put("event", arrival, part=5, tag="slow", name="palm_arrives", arriving=2, touching=1)
        log.touch_stroke(5, "slow", [], t0=5000, resting=1)
        log.touch_stroke(5, "slow", [], t0=5100, resting=1, stray=1)
        log.touch_stroke(5, "slow", [], t0=5200)
        # Round six (Z1): the strokes above are all palm-first, which the rule leaves out, so each palm-down block has
        # three more finger strokes (pressure 22, twenty-five moving samples of 2 mm) with the palm (99) landing one sample
        # after the finger and standing on to the end: 150 palm-down samples in six strokes, no palm-free sample, and the
        # numbers of the old rule are those they were (a median of 22, every moving sample with a palm touching).
        for first, tag in ((10000, "down1"), (20000, "down2")):
            for k in range(3):
                log.contact_stroke(5, tag, [22] * 26, steps=[2] * 25, t0=first + 500 * k, identifier=1)
                log.contact_stroke(
                    5, tag, [99] * 25, steps=[1] * 24, t0=first + 500 * k + 10, y=0.25, identifier=2,
                    scans=list(log.last_scans[1:]),
                )
        return log

    def test_s019_w5_a_palm_that_lands_first_is_the_palm_and_the_finger_is_the_longer_path(self) -> None:
        # Each palm-down block: six moving finger samples of 22 (three a stroke, 300 mm/s over 9 mm) beside the
        # palm's ten of 99 (path 5 mm). Wrong reckoning caught: the contact that touched first taken as the pen
        # (the palm's 99 enter the medians and the finger's samples leave them), or the palm's own moving samples
        # counted.
        out = self.reckon(self.palm_first_log())
        self.check(
            out, 5, "holds", self.NEW,
            {
                "median_down": 22, "median_up": 20, "median_down1": 22, "median_down2": 22, "kind_diff": 2,
                "kind_diff_share": 0.1, "palm_touching_share_down1": 1.0, "palm_touching_share_down2": 1.0,
                "resting_arrived": 2, "stray_noted": 1,
            },
        )

    def test_s019_w5_a_palm_first_taken_for_the_pen_is_counted(self) -> None:
        # Of the three documented touches of the block down1, only the one that is the pen and lies on the palm's
        # contact counts: the second is the pen on the finger's contact, and the third is not the pen. Wrong
        # reckoning caught: counting every pen touch, or every touch on a palm.
        out = self.reckon(self.palm_first_log())
        self.check(out, 5, "holds", values={"palm_first_as_pen": 1})

    def test_s019_w5_arrivals_count_only_while_the_finger_draws_and_the_change_is_over_those(self) -> None:
        # Three `palm_arrives`: at 5050 the finger's own landing (it has no sample before: not counted), at 5200 and
        # 5300. At 5200 the finger's pressure was 20 in the 100 ms before and is 30 in the 100 ms from it: +0.5; at
        # 5300 it was 30 and is 10: -2/3. The sizes 0.5 and 2/3 have the median 7/12, with their signs -1/12.
        # Wrong reckoning caught: counting the landing as an arrival (its change is 0, and the three would give 0.5
        # and 0).
        out = self.reckon(self.palm_first_log())
        self.check(
            out, 5, "holds",
            values={
                "palm_arrivals_while_drawing": 2, "arrival_change_median": 7 / 12,
                "arrival_change_signed_median": -1 / 12,
            },
        )

    def test_s019_w5_the_role_field_is_not_read(self) -> None:
        # The finger written `role` other and the palm `role` pen, in the same blocks: the numbers are the finger's
        # by the paths. Wrong reckoning caught: reading `role`.
        out = self.reckon(block_log(22, 20, 22, 20, swap_roles=True))
        self.check(
            out, 5, "holds", self.NEW,
            {"median_down": 22, "median_up": 20, "kind_diff_share": 0.1, "palm_touching_share_down1": 1.0},
        )

    def test_s019_w5_the_palm_touching_shares_and_the_plain_session(self) -> None:
        # block_log has a palm beside every finger stroke of the palm-down blocks, so both shares are 1; its slow
        # stroke has the palm arrive three times, at rx 5100, 5200 and 5300, while the finger draws; no documented
        # touch is a pen.
        out = self.reckon(block_log(22, 20, 22, 20))
        self.check(
            out, 5, "holds", self.NEW,
            {
                "palm_touching_share_down1": 1.0, "palm_touching_share_down2": 1.0, "palm_first_as_pen": 0,
                "palm_arrivals_while_drawing": 3,
            },
        )

    def none_line(self, out) -> None:
        self.assertRegex(out.stdout, r"(?m)^s005 none: part 5 had no palm set down beside a drawing finger$", out.said())
        self.assertFalse(out.has(5), "a result file was written for a part with no palm set down beside a drawing finger")

    def test_s019_w5_a_block_with_no_palm_on_the_pad_gives_no_verdict(self) -> None:
        # Round six (Z1): the line is now `part 5 had no palm set down beside a drawing finger` (it said `had no palm on
        # the pad`). The second palm-down block has no palm in any of its strokes, the first two strokes with a palm: 50
        # palm-down samples in 2 strokes, under both floors. Wrong reckoning caught: a verdict (holds, here) over a part whose
        # palm stood beside the finger too little, or the old line.
        out = self.reckon(block_log(22, 20, 22, 20, palmed=(2, 0)))
        self.none_line(out)

    def test_s019_w5_a_palm_beside_one_stroke_in_three_is_no_bar_any_more(self) -> None:
        # Round six (Z1), changed from `a_share_of_one_third_is_under_one_half_and_gives_no_verdict`: six strokes in each
        # palm-down block, the palm beside two (each block's share is a third, which the bar of 0.5 turned away): 100
        # palm-down samples in 4 strokes, and 200 palm-free samples, all of pressure 22. The change is 0 and the rule
        # holds. Wrong reckoning caught: the old bar on the share of the finger's samples.
        out = self.reckon(block_log(22, 20, 22, 20, counts=(6, 2, 6, 2), palmed=(2, 2)))
        self.check(
            out, 5, "holds", self.NEW,
            {
                "palm_touching_share_down1": 1 / 3, "palm_touching_share_down2": 1 / 3, "palm_down_samples": 100,
                "palm_down_strokes": 4, "median_palm_down": 22, "median_palm_free": 22, "palm_change_share": 0,
            },
        )

    def test_s019_w5_a_share_of_exactly_one_half_is_given_with_the_samples_the_rule_asks(self) -> None:
        # Round six (Z1), changed from `a_share_of_exactly_one_half_is_given`: four strokes in each palm-down block, the
        # palm beside two: a share of one half, and exactly 100 palm-down samples in 4 strokes, which is enough.
        out = self.reckon(block_log(22, 20, 22, 20, counts=(4, 2, 4, 2), palmed=(2, 2)))
        self.check(
            out, 5, "holds", self.NEW,
            {
                "palm_touching_share_down1": 0.5, "palm_touching_share_down2": 0.5, "median_down": 22,
                "palm_down_samples": 100, "palm_down_strokes": 4,
            },
        )

    def test_s019_w5_a_part_that_was_not_finished_says_that_first(self) -> None:
        # Passes now: no palm on the pad, and the part left in its middle: the line says that the part was not finished.
        log = block_log(22, 20, 22, 20, palmed=(0, 0))
        log.unfinished(5)
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s005 none: part 5 was not finished$", out.said())


def scan_of(rx: int) -> int:
    """One scan number for every contact received at one `rx` (the scans of these sessions are 10 ms apart)."""
    return 90000 + rx // 10


def slow_block(log: Log) -> Log:
    """The log of `block_log` with the contacts and the `palm_arrives` events of its slow stroke taken out, for a test
    to put its own slow stroke in (the palm-down blocks and the touches stay)."""
    log.rows = [
        row for row in log.rows
        if not (row.get("part") == 5 and row.get("tag") == "slow" and row["kind"] in ("contact", "event"))
    ]
    return log


def slow_contact(log: Log, identifier: int, first: int, last: int, pressure, steps: int, y: float) -> int:
    """A contact of the slow stroke every 10 ms from rx `first` to `last`, in the scan of its `rx`; `pressure` is a number
    or a function of `rx`; `steps` mm a sample along the pad (0 for a heel at rest). Gives the stroke's number."""
    rxs = list(range(first, last + 1, 10))
    values = [pressure(rx) if callable(pressure) else pressure for rx in rxs]
    return log.contact_stroke(
        5, "slow", values, steps=[steps] * (len(rxs) - 1), t0=first, identifier=identifier, y=y,
        x0=X0 + (first - 5000) * steps / 10 / W, scans=[scan_of(rx) for rx in rxs],
    )


def arrives(log: Log, rx: int, arriving: int, touching: int, stroke: int) -> None:
    log.put("event", rx, part=5, tag="slow", name="palm_arrives", arriving=arriving, touching=touching, stroke=stroke)


class Statement5Arrivals(ReckonCase):
    """X2: an arrival is counted by the arriving contact's stroke and the finger's sample before it; one with fewer than
    three finger samples after it is cut short."""

    NAMES = ["palm_arrivals_while_drawing", "palm_arrivals_cut_short", "arrival_change_median"]

    def test_s019_x2_the_fingers_landing_beside_a_resting_heel_is_no_arrival_even_after_an_earlier_stroke(self) -> None:
        # The finger draws 5000 to 5390 (pressure 20, then 30 from 5100); a heel (identifier 2, not moving) lands at 5100
        # (a palm's arrival: +10 over 20 is 0.5) and rests to 5590; the finger lifts after its sample of 5390, and a new
        # finger stroke (identifier 3, pressure 60) lands at 5400 beside the heel, with an event written for it (the
        # contact that comes into touch is the finger's). That one has a finger sample in the 100 ms before it (A's) but
        # its arriving contact is a finger's, so it is no arrival. Wrong reckoning caught: counting any event with a
        # finger sample before it (two arrivals, the medians 0.75 where the finger's landing gives 1.0 against A's 30).
        log = slow_block(block_log(22, 20, 22, 20))
        slow_contact(log, 1, 5000, 5390, lambda rx: 20 if rx < 5100 else 30, 1, 0.5)
        heel = slow_contact(log, 2, 5100, 5590, 50, 0, 0.25)
        landing = slow_contact(log, 3, 5400, 5590, 60, 1, 0.5)
        arrives(log, 5100, 2, 1, heel)
        arrives(log, 5400, 3, 2, landing)
        out = self.reckon(log)
        self.check(
            out, 5, "holds", self.NAMES,
            {
                "palm_arrivals_while_drawing": 1, "palm_arrivals_cut_short": 0, "arrival_change_median": 0.5,
                "arrival_change_signed_median": 0.5,
            },
        )

    def cut_short(self, finger_end: int):
        """The finger draws to `finger_end` (pressure 20, 30 from 5100, 60 from 5300); a heel (identifier 2) arrives at 5100
        and stays ten samples, and again (a new stroke) at 5300, beside the finger for the samples that the finger has from
        5300 to `finger_end`: one, two or three."""
        log = slow_block(block_log(22, 20, 22, 20))
        slow_contact(log, 1, 5000, finger_end, lambda rx: 20 if rx < 5100 else 30 if rx < 5300 else 60, 1, 0.5)
        first = slow_contact(log, 2, 5100, 5190, 50, 0, 0.25)
        second = slow_contact(log, 2, 5300, finger_end, 50, 0, 0.25)
        arrives(log, 5100, 2, 1, first)
        arrives(log, 5300, 2, 1, second)
        return self.reckon(log)

    def test_s019_x2_three_finger_samples_after_an_arrival_are_enough(self) -> None:
        # The finger has 5300, 5310 and 5320 in the 100 ms after the second arrival. The changes: at 5100 from 20 to 30 is
        # 0.5; at 5300 from 30 (5200 to 5290) to 60 is 1.0; median 0.75. Wrong reckoning caught: dropping an arrival that
        # has three (a cut short at 0.5, or at `fewer than four`).
        out = self.cut_short(5320)
        self.check(
            out, 5, "holds", self.NAMES,
            {
                "palm_arrivals_while_drawing": 2, "palm_arrivals_cut_short": 0, "arrival_change_median": 0.75,
                "arrival_change_signed_median": 0.75,
            },
        )

    def test_s019_x2_two_finger_samples_after_an_arrival_cut_it_short(self) -> None:
        # Two samples (5300, 5310): the arrival is still one of the arrivals while the finger draws, is counted as cut
        # short, and is left out of both medians, which are those of the first alone: 0.5. Wrong reckoning caught: the
        # median over both (0.75), or the cut-short arrival left out of the count of arrivals (1).
        out = self.cut_short(5310)
        self.check(
            out, 5, "holds", self.NAMES,
            {
                "palm_arrivals_while_drawing": 2, "palm_arrivals_cut_short": 1, "arrival_change_median": 0.5,
                "arrival_change_signed_median": 0.5,
            },
        )

    def test_s019_x2_one_finger_sample_after_an_arrival_cuts_it_short_too(self) -> None:
        # One sample (5300), as at the fifth count when the page stopped the reader at once.
        out = self.cut_short(5300)
        self.check(
            out, 5, "holds", self.NAMES,
            {"palm_arrivals_while_drawing": 2, "palm_arrivals_cut_short": 1, "arrival_change_median": 0.5},
        )

    def test_s019_x2_with_no_cut_short_arrival_the_name_is_there_and_nought(self) -> None:
        # The plain session of `block_log`: its three arrivals have forty-odd finger samples each after them.
        out = self.reckon(block_log(22, 20, 22, 20))
        self.check(out, 5, "holds", ["palm_arrivals_cut_short"], {"palm_arrivals_cut_short": 0})


def trace(log: Log, tag: str, first: int, points: list[tuple[float, float]], pressure: float, identifier: int) -> int:
    """A contact of part 5 every 10 ms from rx `first`, at each of `points` (x and y in mm: the pad is 128 by 64), in the
    scan of its `rx` (`scan_of`), one stroke of one pressure. Gives the stroke's number."""
    sid = None
    for k, (x, y) in enumerate(points):
        rx = first + 10 * k
        sid = log.contact_stroke(
            5, tag, [pressure], t0=rx, x0=x / W, y=y / H, identifier=identifier, scans=[scan_of(rx)], sid=sid
        )
    assert sid is not None
    return sid


class Statement5Extent(ReckonCase):
    """Y3: the finger of a scan with two touching contacts is the stroke of the greater extent (the diagonal of the box
    around its touching samples, in mm), not the longer path, and on equal extents the stroke that began earlier."""

    NAMES = ["median_down", "median_up", "kind_diff_share", "palm_touching_share_down1", "palm_touching_share_down2"]

    @staticmethod
    def pair(log: Log, tag: str, first: int, finger: list, heel: list, finger_p: float = 22, heel_p: float = 99) -> None:
        """A finger stroke (identifier 1, pressure `finger_p`) and a heel stroke (identifier 2, `heel_p`) of `trace`'s kind,
        the heel one scan after the finger (round six, Z1: a heel that is beside the finger's first sample makes the stroke
        palm-first, which the rule leaves out)."""
        trace(log, tag, first, finger, finger_p, 1)
        trace(log, tag, first + 10, heel, heel_p, 2)

    @staticmethod
    def rest_log() -> Log:
        """The up blocks of `block_log` (two strokes each, pressure 20, fifty samples a stroke), and in each palm-down block
        three finger strokes of pressure 22 (identifier 1) of 31 samples, 1 mm a sample along the pad, 30 mm in all, 300 ms
        long and 500 ms apart, each with a heel (identifier 2, pressure 99) that lands one sample after it: a stroke of 30
        samples whose position goes 0, 2, 0, 2 mm in x and so on at every sample, a path of 58 mm over an extent of 2 mm,
        100 mm/s like the fingers'. 90 palm-down samples a block, 180 in all. The blocks begin at rx 3000 and 8000.
        (Round six, Z1: the heel was one stroke that rested through all three finger strokes, so that every one of them
        was palm-first; and its path was 130 mm against 30.)"""
        log = block_log(22, 20, 22, 20, counts=(0, 2, 0, 2))
        for tag, first in (("down1", 3000), ("down2", 8000)):
            for n in range(3):
                start = first + 500 * n
                heel = [(40.0 + (0, 2)[k % 2], 16.0) for k in range(30)]
                Statement5Extent.pair(log, tag, start, [(32.0 + k, 32.0) for k in range(31)], heel)
        return log

    def test_s019_y3_a_heel_whose_path_is_longer_than_the_fingers_is_the_palm_all_the_same(self) -> None:
        # Changed in round six (Z1) from `a_heel_that_rests_through_several_strokes_...`: each heel's path is 58 mm and each
        # finger stroke's is 30, but the heel's extent is 2 mm and the finger's 30. Wrong reckoning caught: the longer path
        # taken for the finger (the heel's 99 would be the block's median and the finger's 22 would go; the kinds would
        # differ by 79 over 20).
        out = self.reckon(self.rest_log())
        self.check(
            out, 5, "holds", self.NAMES + ["palm_down_samples"],
            {
                "median_down": 22, "median_up": 20, "kind_diff_share": 0.1, "palm_touching_share_down1": 1.0,
                "palm_touching_share_down2": 1.0, "palm_down_samples": 180, "palm_down_strokes": 6,
                "median_palm_down": 22,
            },
        )

    def test_s019_y3_the_extent_is_the_diagonal_of_the_box_in_both_axes(self) -> None:
        # In each palm-down block thirteen finger strokes of five samples go 6 mm along the pad and 8 mm across it (extent
        # 10, pressure 22) beside a palm that goes 9 mm along it and not across (extent 9, pressure 99, a path of 9 against
        # 10): the finger is the first, though its width (6) and its larger side (8) are under the palm's 9. 104 palm-down
        # samples (round six, Z1: one stroke of five samples a block gave too few, and the palm landed with the finger).
        # Wrong reckoning caught: the extent taken as the width alone, or as the larger side, which take the palm for the
        # finger (the medians 99).
        log = block_log(22, 20, 22, 20, counts=(0, 2, 0, 2))
        for tag, first in (("down1", 3000), ("down2", 8000)):
            for n in range(13):
                self.pair(
                    log, tag, first + 100 * n,
                    [(32.0 + 1.5 * k, 32.0 + 2.0 * k) for k in range(5)], [(60.0 + 2.25 * k, 16.0) for k in range(5)],
                )
        out = self.reckon(log)
        self.check(
            out, 5, "holds", self.NAMES + ["palm_down_samples"],
            {
                "median_down": 22, "median_up": 20, "kind_diff_share": 0.1, "palm_touching_share_down1": 1.0,
                "palm_down_samples": 104, "median_palm_down": 22,
            },
        )

    def test_s019_y3_two_equal_extents_are_told_by_the_earlier_first_rx(self) -> None:
        # In each palm-down block nine pairs of strokes each go 6 mm along the pad (extent 6), the first (pressure 22,
        # straight, path 6) and the second (pressure 99, back and forth, path 36) 10 ms after it: the earlier is the finger.
        # 108 palm-down samples (round six, Z1: more strokes, for the floors). Wrong reckoning caught: the tie left to the
        # longer path (the later stroke, the medians 99), or to the later start.
        log = block_log(22, 20, 22, 20, counts=(0, 2, 0, 2))
        for tag, first in (("down1", 3000), ("down2", 8000)):
            for n in range(9):
                self.pair(
                    log, tag, first + 100 * n, [(32.0 + k, 32.0) for k in range(7)],
                    [(60.0 + 6 * (k % 2), 16.0) for k in range(7)],
                )
        out = self.reckon(log)
        self.check(
            out, 5, "holds", self.NAMES + ["palm_down_samples"],
            {
                "median_down": 22, "median_up": 20, "kind_diff_share": 0.1, "palm_touching_share_down1": 1.0,
                "palm_down_samples": 108, "median_palm_down": 22,
            },
        )


class Statement5Palms(ReckonCase):
    """Y2: a pass of the wait `palms` costs statement 5 nothing, and its note says that it was passed and how many
    arrivals were counted; any other wait of part 5 still costs the verdict."""

    def test_s019_y2_a_pass_of_palms_gives_the_verdict_with_the_note(self) -> None:
        # The plain session of `block_log` (three `palm_arrives` events) with the wait `palms` passed after its last line.
        # Wrong reckoning caught: the pass of `palms` taken as any pass (`none: part 5 had a wait passed: palms`).
        log = block_log(22, 20, 22, 20)
        log.pass_key(5, 6000, "palms")
        out = self.reckon(log)
        data = self.check(out, 5, "holds", values={"median_down": 22, "palm_arrivals_while_drawing": 3})
        self.assertIn("the wait palms was passed in part 5 with 3 arrivals counted", data["note"])

    def test_s019_y2_the_note_counts_the_events_the_application_wrote(self) -> None:
        # No `palm_arrives` event in the slow stroke: the note says 0.
        log = slow_block(block_log(22, 20, 22, 20))
        log.pass_key(5, 6000, "palms")
        out = self.reckon(log)
        data = self.check(out, 5, "holds", values={"palm_arrivals_while_drawing": 0})
        self.assertIn("the wait palms was passed in part 5 with 0 arrivals counted", data["note"])

    def test_s019_y2_a_pass_of_another_wait_of_part_5_still_gives_none(self) -> None:
        # Passes now: the wait `touch` passed in part 5 costs the verdict as before.
        log = block_log(22, 20, 22, 20)
        log.pass_key(5, 6000, "touch")
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s005 none: part 5 had a wait passed: touch$", out.said())
        self.assertFalse(out.has(5))

    def test_s019_y2_with_palms_and_another_wait_passed_the_line_names_the_other_alone(self) -> None:
        # Wrong reckoning caught: the line naming `palms` too (`had waits passed: palms, touch`).
        log = block_log(22, 20, 22, 20)
        log.pass_key(5, 6000, "palms")
        log.pass_key(5, 6100, "touch")
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s005 none: part 5 had a wait passed: touch$", out.said())
        self.assertFalse(out.has(5))

    def test_s019_y2_a_pass_of_palms_where_the_second_block_has_no_palm_gives_the_no_palm_line(self) -> None:
        # The second palm-down block has no palm in any stroke (the lead's expectation of the first sitting). Round six
        # (Z1): the line is the new one, `part 5 had no palm set down beside a drawing finger` (two strokes with a palm, 50
        # palm-down samples). Wrong reckoning caught: the pass of `palms` taken as any pass, whose line says the wait was
        # passed.
        log = block_log(22, 20, 22, 20, palmed=(2, 0))
        log.pass_key(5, 6000, "palms")
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s005 none: part 5 had no palm set down beside a drawing finger$", out.said())
        self.assertFalse(out.has(5))


if __name__ == "__main__":
    unittest.main()
