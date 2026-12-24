"""Statement 19 for statements 1 to 5 and 7: the reckoning of the pressure, the two paths and the rate.

Every session is made up in `f1.py`, small enough to work out by hand. A stroke is written as
the pressures of its samples, the first of which does not move (it has no speed), and the
steps in mm between samples; 10 ms between samples and 1 mm a step is 100 mm/s, which moves.
"""

from __future__ import annotations

import math
import unittest

from f1 import STAT1, Log, ReckonCase

LIGHT = [[c] * 5 for c in (8, 9, 10, 11, 12)]
NORMAL = [([20, 20, 21, 22, 40], [1, 2, 3, 4])]
FIRM = [[30] * 5] * 4 + [[40] * 5]
# Two strokes that never move: 1 mm in 100 ms is 10 mm/s, 1 mm in 50 ms is exactly 20 mm/s. Their
# pressures are 0, so a reckoning that counts them as moving lowers the share and the medians.
STILL = [([9, 0, 0, 0, 0], [1] * 4, 100), ([9, 0, 0, 0, 0], [1] * 4, 50)]


def force_log(light=LIGHT, normal=NORMAL, firm=FIRM, floats=None, private=(12800, 6400)) -> Log:
    """A stroke is its pressures, or (pressures, steps), or (pressures, steps, dt in ms). `floats` gives,
    for a tag, floats of the private record at other byte offsets."""
    log = Log().devices(private=private)
    t0 = 1000
    for tag, strokes in (("light", light), ("normal", normal), ("firm", firm)):
        for stroke in strokes:
            pressures, steps, dt = (stroke, None, 10) if not isinstance(stroke, tuple) else (*stroke, 10)[:3]
            log.contact_stroke(1, tag, pressures, steps=steps, t0=t0, dt=dt, floats=(floats or {}).get(tag))
            t0 += 1000
    return log


class Statement1(ReckonCase):
    """The pressure of the private framework while a finger moves.

    The hold session, by hand. Light: five strokes of constant pressure 8, 9, 10, 11 and 12,
    four moving samples each, so twenty samples of which the median is 10 (the tenth and the
    eleventh are both 10). Their medians are 8 to 12, the 80th percentile of which is at
    position 3.2, between 11 and 12: 11.2. Normal: one stroke whose moving samples are 20, 21,
    22 and 40 at 100, 200, 300 and 400 mm/s: median 21.5, changes 1, 1, 18 so roughness
    1 / 21.5, deviations 1.5, .5, .5, 18.5 so a spread of 1 / 21.5, and a rank correlation of 1
    where a Pearson correlation would be less. Firm: four strokes of 30
    and one of 40: twenty samples, sixteen of 30, median 30, ratio 3, every stroke median above 11.2.
    """

    def test_s019_s001_holds_with_every_name(self) -> None:
        out = self.reckon(force_log())
        self.says(out, 1, "holds")
        data = self.check(
            out, 1, "holds", STAT1 + ["b48_" + name for name in STAT1],
            {
                "moving_share_pressed": 1.0,
                "median_light": 10, "median_normal": 21.5, "median_firm": 30,
                "firm_light_ratio": 3.0, "firm_above_p80_share": 1.0,
                "roughness_light": 0, "roughness_normal": 1 / 21.5, "roughness_firm": 0,
                "spread_light": 0, "spread_normal": 1 / 21.5, "spread_firm": 0,
                "rank_corr_normal": 1.0, "rank_corr_light": 0, "rank_corr_firm": 0,
                "median_slow_normal": 20.5, "median_fast_normal": 31,
                "raw_min": 8, "raw_max": 40,
            },
        )
        # The float at byte 48 is twice the pressure in these sessions, under names of its own.
        numbers = data["numbers"]
        self.assertAlmostEqual(numbers["b48_median_firm"], 60)
        self.assertAlmostEqual(numbers["b48_median_light"], 20)
        self.assertAlmostEqual(numbers["b48_moving_share_pressed"], 1.0)

    def test_s019_s001_fails_when_moving_samples_have_no_pressure(self) -> None:
        # Four more moving samples of 0 in the normal set: 44 of 48 are above zero, 0.9167.
        out = self.reckon(force_log(normal=NORMAL + [[20, 0, 0, 0, 0]]))
        self.check(out, 1, "fails", values={"moving_share_pressed": 44 / 48})

    def test_s019_s001_fails_when_firm_is_not_twice_light(self) -> None:
        # Every firm stroke 15: ratio 1.5, and every other condition holds.
        out = self.reckon(force_log(firm=[[15] * 5] * 5))
        self.check(out, 1, "fails", values={"firm_light_ratio": 1.5, "firm_above_p80_share": 1.0})

    def test_s019_s001_fails_when_too_few_firm_strokes_are_above_the_light_ones(self) -> None:
        # Firm medians 30, 30, 30, 10, 10 against 11.2: three of five, 0.6. The pooled median
        # of the firm samples is still 30, the ratio still 3.
        out = self.reckon(force_log(firm=[[30] * 5] * 3 + [[10] * 5] * 2))
        self.check(out, 1, "fails", values={"firm_above_p80_share": 0.6, "firm_light_ratio": 3.0})

    def test_s019_s001_fails_when_the_light_set_is_rough(self) -> None:
        # Moving samples 10, 13, 10, 13: median 11.5, changes of 3, roughness 3 / 11.5, and
        # nothing else is wrong (ratio 30 / 11.5, firm strokes above 11.5).
        out = self.reckon(force_log(light=[[13, 10, 13, 10, 13]] * 5))
        self.check(out, 1, "fails", values={"roughness_light": 3 / 11.5, "roughness_normal": 1 / 21.5})

    def test_s019_s001_fails_when_the_normal_set_is_rough(self) -> None:
        # 20, 30, 20, 30: median 25, changes of 10, roughness 0.4.
        out = self.reckon(force_log(normal=[[30, 20, 30, 20, 30]]))
        self.check(out, 1, "fails", values={"roughness_normal": 0.4, "roughness_light": 0})

    def test_s019_s001_fails_when_the_firm_set_is_rough(self) -> None:
        # 30, 36, 30, 36: median 33, changes of 6, roughness 6 / 33.
        out = self.reckon(force_log(firm=[[36, 30, 36, 30, 36]] * 5))
        self.check(out, 1, "fails", values={"roughness_firm": 6 / 33, "median_firm": 33})

    def test_s019_s001_a_sample_at_20_mm_s_or_less_does_not_move(self) -> None:
        # Two strokes of pressure 0 at 10 mm/s and at exactly 20 mm/s join the light set: they have no
        # moving sample, so every figure is that of the holds session, not a share below 1.
        out = self.reckon(force_log(light=LIGHT + STILL))
        self.check(
            out, 1, "holds",
            values={
                "moving_share_pressed": 1.0, "median_light": 10, "firm_above_p80_share": 1.0,
                "firm_light_ratio": 3.0, "rank_corr_light": 0, "raw_min": 0, "raw_max": 40,
            },
        )

    def test_s019_s001_the_size_of_the_private_device_is_not_what_positions_are_read_by(self) -> None:
        # The private device line gives 13200 by 8200 in a unit nobody knows. Read by it, the strokes that
        # never move (STILL) would move at some thousands of mm/s and the figures would change.
        out = self.reckon(force_log(light=LIGHT + STILL, private=(13200, 8200)))
        self.check(
            out, 1, "holds",
            values={"moving_share_pressed": 1.0, "median_light": 10, "median_normal": 21.5},
        )

    def test_s019_s001_neighbouring_moving_samples_are_next_to_each_other_in_the_stroke(self) -> None:
        # Moving samples 10, 10, (still), 30, (still), 10, (still), 30: only the first two are neighbours,
        # so the change is 0 and the roughness 0. Taken neighbour to neighbour in the list of the moving
        # ones the changes are 0, 20, 20, 20 and the roughness 2, which would fail the set.
        stroke = ([5, 10, 10, 99, 30, 99, 10, 99, 30], [1, 1, 0, 1, 0, 1, 0, 1])
        out = self.reckon(force_log(normal=[stroke]))
        self.check(out, 1, "holds", values={"roughness_normal": 0, "median_normal": 10})

    def test_s019_s001_a_change_is_taken_without_its_sign(self) -> None:
        # Moving samples 10, 13, 10, 13, 10: changes +3, -3, +3, -3 (a signed median of 0), median 10:
        # roughness 0.3, which fails.
        out = self.reckon(force_log(normal=[([10, 10, 13, 10, 13, 10], [1] * 5)]))
        self.check(out, 1, "fails", values={"roughness_normal": 0.3, "median_normal": 10})

    def test_s019_s001_the_roughness_of_a_set_is_the_median_of_its_strokes(self) -> None:
        # Light strokes of roughness 0, 0 and 0.9 (10, 1, 10, 1, 10: changes of 9 on a median of 10): the
        # median is 0 and the set holds, where a mean of 0.3 would fail it.
        light = [[10] * 5, [10] * 5, ([10, 10, 1, 10, 1, 10], [1] * 5)]
        out = self.reckon(force_log(light=light))
        self.check(out, 1, "holds", values={"roughness_light": 0, "median_light": 10, "firm_above_p80_share": 1.0})

    def test_s019_s001_the_roughness_of_a_stroke_is_the_median_of_its_changes(self) -> None:
        # Moving samples 10, 10, 10, 10, 40: changes 0, 0, 0, 30, a median of 0 (a mean of 7.5), and
        # deviations 0, 0, 0, 0, 30 from the median 10: a spread of 0.
        out = self.reckon(force_log(normal=[([10, 10, 10, 10, 10, 40], [1] * 5)]))
        self.check(out, 1, "holds", values={"roughness_normal": 0, "spread_normal": 0, "median_normal": 10})

    def test_s019_s001_the_share_is_of_the_strokes_own_median_not_its_mean(self) -> None:
        # Moving samples 10, 10, 20, 30: median 15 (mean 17.5), changes 0, 10, 10: roughness 10 / 15 and a
        # spread of 5 / 15 (deviations 5, 5, 5, 15).
        out = self.reckon(force_log(normal=[([10, 10, 10, 20, 30], [1] * 4)]))
        self.check(out, 1, "fails", values={"roughness_normal": 10 / 15, "spread_normal": 5 / 15, "median_normal": 15})

    def test_s019_s001_a_rank_correlation_takes_the_mean_rank_of_tied_speeds(self) -> None:
        # Moving samples 100, 105, 102, 110 at 100, 100, 200, 300 mm/s. Ranks of speed 1.5, 1.5, 3, 4, of
        # pressure 1, 3, 2, 4: the correlation of the ranks is 3 / sqrt(22.5), and 0.8 or 0.4 if the tie
        # were broken. The median is 103.5, changes 5, 3, 8.
        out = self.reckon(force_log(normal=[([5, 100, 105, 102, 110], [1, 1, 2, 3])]))
        self.check(out, 1, "holds", values={"rank_corr_normal": 3 / math.sqrt(22.5), "median_normal": 103.5})

    def test_s019_s001_the_80th_percentile_of_the_light_strokes_is_the_cut(self) -> None:
        # Firm strokes of 11, 11.5, 30, 30, 30 against the light strokes' 80th percentile of 11.2: 11 is
        # not above it, 11.5 is, so four of five (the greatest light median, 12, would give three, the median,
        # 10, five). The pooled firm median is still 30: a ratio of 3.
        firm = [[11] * 5, [11.5] * 5, [30] * 5, [30] * 5, [30] * 5]
        out = self.reckon(force_log(firm=firm))
        self.check(out, 1, "holds", values={"firm_above_p80_share": 0.8, "firm_light_ratio": 3.0})

    def test_s019_s001_holds_with_19_of_20_moving_samples_pressed(self) -> None:
        # Four moving samples of light, four of normal, twelve of firm, one of them 0: 19 of 20.
        firm = [[30] * 5, [30] * 5, [30, 30, 30, 30, 0]]
        out = self.reckon(force_log(light=[[10] * 5], normal=[[20] * 5], firm=firm))
        self.check(out, 1, "holds", values={"moving_share_pressed": 0.95, "median_firm": 30})

    def test_s019_s001_holds_with_the_firm_median_exactly_twice_the_light(self) -> None:
        out = self.reckon(force_log(light=[[10] * 5] * 5, firm=[[20] * 5] * 5))
        self.check(out, 1, "holds", values={"firm_light_ratio": 2.0, "firm_above_p80_share": 1.0})

    def test_s019_s001_holds_with_a_roughness_of_exactly_0_15(self) -> None:
        # Moving samples 20, 23, 20, 23, 20: median 20, changes of 3: 3 / 20.
        out = self.reckon(force_log(normal=[([20, 20, 23, 20, 23, 20], [1] * 5)]))
        self.check(out, 1, "holds", values={"roughness_normal": 0.15})

    def test_s019_s001_gives_the_figures_of_every_other_float_of_the_record_that_varies(self) -> None:
        # A float at byte 20 of 1.5, 2.5 and 3.5 in the three sets, at byte 24 of 1, 1 and 2 (the medians of
        # the three sets are not all equal), and at byte 8 of 7 in all (they are: no names). The record's
        # own bytes are the only place these are.
        floats = {
            "light": {20: 1.5, 24: 1.0, 8: 7.0},
            "normal": {20: 2.5, 24: 1.0, 8: 7.0},
            "firm": {20: 3.5, 24: 2.0, 8: 7.0},
        }
        out = self.reckon(force_log(floats=floats))
        data = self.check(
            out, 1, "holds", ["b20_" + name for name in STAT1] + ["b24_" + name for name in STAT1],
            {
                "b20_median_light": 1.5, "b20_median_normal": 2.5, "b20_median_firm": 3.5,
                "b20_firm_light_ratio": 3.5 / 1.5, "b20_moving_share_pressed": 1.0, "b24_median_firm": 2.0,
                "b24_median_light": 1.0,
            },
        )
        for name in data["numbers"]:
            self.assertFalse(name.startswith(("b08_", "b52_", "b00_", "b12_")), f"{name} is for a float that does not vary")

    def test_s019_s001_fails_with_touches_and_no_contact_when_the_reader_ended(self) -> None:
        for cause in ("no_device", "checks_failed"):
            with self.subTest(cause):
                log = Log().devices()
                for k in range(3):
                    log.touch_stroke(1, "light", [1] * 4, t0=1000 + 1000 * k)
                log.put("event", 1500, part=1, name="reader_ended", cause=cause)
                out = self.reckon(log)
                data = self.check(out, 1, "fails")
                self.assertIn(cause, data.get("note", ""), "the note does not say why the reader ended")



class Statement2(ReckonCase):
    def test_s019_s002_holds_with_the_ninetieth_percentile_of_each_set(self) -> None:
        # Light: twenty sorted samples, position 17.1, both neighbours 12. Normal: 20, 21, 22,
        # 40, position 2.7, so 22 + 0.7 * 18 = 34.6. Firm: sixteen 30 and four 40, position 17.1: 40.
        out = self.reckon(force_log())
        self.check(
            out, 2, "holds", ["force_full_light", "force_full_normal", "force_full_firm"],
            {"force_full_light": 12, "force_full_normal": 34.6, "force_full_firm": 40},
        )

    def test_s019_s002_fails_when_statement_1_fails(self) -> None:
        out = self.reckon(force_log(firm=[[15] * 5] * 5))
        self.check(out, 2, "fails", values={"force_full_firm": 15, "force_full_light": 12})


def doc_log(light_events=(), normal_events=(), firm_events=(), clicks=True) -> Log:
    """The documented path: one stroke of five samples in each set, 10 ms apart from rx 1000 (so four
    moving samples at rx 1010 to 1040), its own clock 100 ms ahead of rx, and two clicks (`clicks` may be a number). An event is
    (rx, value, stroke) or (rx, value, stroke, stage), where stroke None means the set's own stroke."""
    log = Log().devices()
    ids = {}
    for tag, t0 in (("light", 1000), ("normal", 2000), ("firm", 3000)):
        ids[tag] = log.touch_stroke(1, tag, [1] * 4, t0=t0, own=100)
    for tag, events in (("light", light_events), ("normal", normal_events), ("firm", firm_events)):
        for rx, value, stroke, *stage in events:
            log.put(
                "pressure", rx, rx + 100, part=1, tag=tag, stroke=ids[tag] if stroke is None else stroke,
                value=value, stage=stage[0] if stage else 0,
            )
    if clicks:
        for t0 in range(5000, 5000 + 1000 * (2 if clicks is True else clicks), 1000):
            sid = log.touch_stroke(3, "click", [0], t0=t0, own=100)
            log.put("pressure", t0 - 5, t0 + 95, part=3, tag="click", stroke=sid, value=8, stage=1)
    return log


class Statement3(ReckonCase):
    NAMES = [
        "pressed_share_light", "pressed_share_normal", "pressed_share_firm", "pressure_events_no_click",
    ]

    def test_s019_s003_holds_when_no_pressure_comes_below_a_click(self) -> None:
        # Round six (Z4): `pressed_share_click` is no longer in the result (it was 1.0 here).
        out = self.reckon(doc_log())
        data = self.check(
            out, 3, "holds", self.NAMES,
            {
                "pressed_share_light": 0, "pressed_share_normal": 0, "pressed_share_firm": 0,
                "pressure_events_no_click": 0,
            },
        )
        self.assertNotIn("pressed_share_click", data["numbers"])

    def test_s019_s003_fails_when_pressure_comes_while_moving(self) -> None:
        # One event at rx 1015: the points at 1020, 1030 and 1040 have it, at ages 5, 15 and 25
        # (the last is not older than 25), the point at 1010 has none: 3 of 4.
        out = self.reckon(doc_log(light_events=[(1015, 3, None)]))
        data = self.check(out, 3, "fails", self.NAMES, {"pressed_share_light": 0.75, "pressure_events_no_click": 1})
        # The documented value is there, so the figures of statement 1 are given for it: the
        # light set's moving pressures are 0, 3, 3, 3. They are far from meeting statement 1's rule.
        for name in STAT1:
            self.assertIn("doc_" + name, data["numbers"])
        self.assertAlmostEqual(data["numbers"]["doc_median_light"], 3.0)
        self.assertEqual(data["numbers"]["doc_meets_rule"], 0)

    def test_s019_s003_says_that_the_documented_value_meets_statement_1s_rule(self) -> None:
        # Every moving point of each set has a pressure (events at 5 and 35 ms into the stroke, each
        # reaching 25 ms on): 10, 20 and 30, a ratio of 3, no roughness. Statement 3 fails, and the
        # documented value does meet statement 1's rule, which is what the text's "use it" rests on.
        events = {
            f"{tag}_events": [(t0 + 5, value, None), (t0 + 35, value, None)]
            for tag, t0, value in (("light", 1000, 10), ("normal", 2000, 20), ("firm", 3000, 30))
        }
        out = self.reckon(doc_log(**events))
        data = self.check(
            out, 3, "fails",
            values={
                "pressed_share_light": 1.0, "pressed_share_normal": 1.0, "pressed_share_firm": 1.0,
                "pressure_events_no_click": 6, "doc_moving_share_pressed": 1.0, "doc_median_firm": 30,
                "doc_firm_light_ratio": 3.0, "doc_meets_rule": 1,
            },
        )
        self.assertIn("doc_meets_rule", data["numbers"])

    def test_s019_s003_an_event_older_than_25_ms_gives_no_pressure(self) -> None:
        # At rx 1014 the point at 1040 is 26 ms after it: 2 of 4. The events are counted all the same.
        out = self.reckon(doc_log(light_events=[(1014, 3, None)]))
        self.check(out, 3, "fails", values={"pressed_share_light": 0.5, "pressure_events_no_click": 1})

    def test_s019_s003_events_that_are_not_a_pressure_of_the_touch_give_none(self) -> None:
        cases = {
            "a value of zero": [(1015, 0, None)],
            "another touch's event": [(1015, 3, 999)],
            "an event long before": [(900, 3, None)],
            "an event after every point": [(1045, 3, None)],
        }
        for name, events in cases.items():
            with self.subTest(name):
                out = self.reckon(doc_log(light_events=events))
                self.check(out, 3, "holds", values={"pressed_share_light": 0, "pressure_events_no_click": 1})

    def test_s019_s003_only_the_newest_event_of_a_touch_gives_its_pressure(self) -> None:
        # Events (1015, 3) and (1025, 0): the point at 1020 has the first, the points at 1030 and 1040 have
        # the second, which is 0, though the first is within 25 ms of the point at 1030 and 1040: 1 of 4.
        out = self.reckon(doc_log(light_events=[(1015, 3, None), (1025, 0, None)]))
        self.check(out, 3, "fails", values={"pressed_share_light": 0.25, "pressure_events_no_click": 2})

    def test_s019_s003_an_age_is_reckoned_on_the_time_of_receipt_not_the_path_own(self) -> None:
        # One stroke of five points whose own times t run 1100, 1110, 1120, 1130, 1140 and whose rx are
        # 1000, 1010, 1020, 1030 and 1100 (the last delivered late), and an event at own time 1115, rx 1015.
        # By rx the points at 1020 and 1030 are 5 and 15 ms after it, the last 85: 2 of 4. By own times
        # the last would be 25 after it, and 3 of 4 would have the pressure.
        log = Log().devices()
        sid = log.new_stroke()
        for i, rx in enumerate((1000, 1010, 1020, 1030, 1100)):
            phase = "down" if i == 0 else ("up" if i == 4 else "move")
            log.put(
                "touch", rx, 1100 + 10 * i, part=1, tag="light", phase=phase, stroke=sid, x=0.25 + i / 128, y=0.5,
                resting=0, fingers=1,
            )
        log.put("pressure", 1015, 1115, part=1, tag="light", stroke=sid, value=3, stage=0)
        for tag, t0 in (("normal", 2000), ("firm", 3000)):
            log.touch_stroke(1, tag, [1] * 4, t0=t0)
        for t0 in (5000, 6000):
            log.touch_stroke(3, "click", [0], t0=t0)
        out = self.reckon(log)
        self.check(out, 3, "fails", values={"pressed_share_light": 0.5, "pressure_events_no_click": 1})

    def test_s019_s003_a_click_inside_a_stroke_is_left_out(self) -> None:
        # The firm stroke clicks: an event of stage 1 and value 8 at rx 3015, which would give its moving
        # points a pressure and count as an event. The stroke has a click, so it is out of the share and the
        # event is not counted: the pad gave no pressure below a click, and statement 3 holds.
        out = self.reckon(doc_log(firm_events=[(3015, 8, None, 1)]))
        self.check(out, 3, "holds", values={"pressed_share_firm": 0, "pressure_events_no_click": 0})

    def test_s019_s003_a_click_in_a_stroke_takes_out_the_strokes_earlier_events_and_its_samples(self) -> None:
        # Wrong reckoning caught: dropping only the click's own event but keeping the stroke in the share and
        # counting its stage 0 events. The firm stroke has an event of stage 0 (rx 3012, value 0.4) and then the
        # click (rx 3015, stage 1): the stroke is out, so the share is 0 and no event is counted. A reckoning
        # that keeps the stroke gives 0.5 and 1.
        out = self.reckon(doc_log(firm_events=[(3012, 0.4, None, 0), (3015, 8, None, 1)]))
        self.check(out, 3, "holds", values={"pressed_share_firm": 0, "pressure_events_no_click": 0})

    def test_s019_s003_a_set_alone_is_enough_to_fail(self) -> None:
        for tag in ("normal", "firm"):
            with self.subTest(tag):
                events = {f"{tag}_events": [({"normal": 2015, "firm": 3015}[tag], 3, None)]}
                out = self.reckon(doc_log(**events))
                self.check(out, 3, "fails", values={f"pressed_share_{tag}": 0.75})

    def stage0_log(self) -> Log:
        """Pressure lines of stage 0 in strokes of both parts. Part 1: the light stroke (1) has two, of value 4 and 0, both
        long before its moving samples (so no point of it is pressed); the firm stroke (3) has a click (stage 1) and a
        stage 0 line of value 7; the normal stroke (2) has a line of stage 0 and value 3 whose stroke is -1. Part 3: the
        click strokes (4 and 5) have a stage 0 line each, of value 2 and 0, and one of stroke -1 and value 9."""
        log = doc_log(
            light_events=[(900, 4, None, 0), (910, 0, None, 0)],
            normal_events=[(1900, 3, -1, 0)],
            firm_events=[(2990, 5, None, 1), (2995, 7, None, 0)],
        )
        log.put("pressure", 5500, part=3, tag="click", stroke=4, value=2, stage=0)
        log.put("pressure", 6500, part=3, tag="click", stroke=5, value=0, stage=0)
        log.put("pressure", 6600, part=3, tag="click", stroke=-1, value=9, stage=0)
        return log

    def test_s019_x8_the_events_below_a_click_and_those_that_carry_a_value_are_counted_apart(self) -> None:
        # Stage 0 over parts 1 and 3, a line of stroke -1 included (round six, Z4: they were left out, 5 and 3): part 1: light 2
        # (one with a value), normal 1 (value 3, of stroke -1), firm 1 (7, in a stroke that has a click); part 3 three (values
        # 2, 0 and 9, the last of stroke -1): 7 events, 5 with a value. `pressure_events_no_click` is its own number: the
        # two of the light stroke and the one of stroke -1 (3), not the firm stroke's. Wrong reckoning caught: leaving the
        # lines of stroke -1 out (5 and 3), leaving the firm stroke's event out because the stroke has a click (6 and 4),
        # reading part 1 alone (4 and 3), or counting stage 1 or more.
        out = self.reckon(self.stage0_log())
        self.check(
            out, 3, "holds", ["stage0_events", "stage0_events_with_value"],
            {"stage0_events": 7, "stage0_events_with_value": 5, "pressure_events_no_click": 3},
        )

    def test_s019_x8_with_no_event_of_stage_0_both_numbers_are_there_and_nought(self) -> None:
        out = self.reckon(doc_log())
        self.check(out, 3, "holds", ["stage0_events", "stage0_events_with_value"], {"stage0_events": 0, "stage0_events_with_value": 0})


def paths_log(offsets=(3, 3, 3, 3, 3), extra_private=False, end="up", fingers=1) -> Log:
    """One documented stroke of five points, from rx 1000 (position 32 mm and a mm a step),
    and one private stroke of five scans from rx 995, each contact `offsets[j]` mm ahead of
    the point of the same index. The documented clock is 100 ms ahead of `rx`."""
    log = Log().devices()
    log.touch_stroke(1, "light", [1] * 4, t0=1000, own=100, end=end, fingers=fingers)
    xs = [0.25 + (j + offsets[j]) / 128 for j in range(5)]
    log.contact_stroke(1, "light", [10] * 5, t0=995, xs=xs)
    if extra_private:
        log.contact_stroke(1, "light", [10] * 5, t0=2000, x0=0.75)
    return log


def tight_log(points: int, far: int | None = None) -> Log:
    """Documented points every 100 ms from rx 1000 and 3 mm apart, scans every 100 ms from rx 975 (25 ms
    before the point of the same index, the newest scan of it), each contact 8 mm ahead of its point, or
    9 mm for the point of index `far`."""
    log = Log().devices()
    log.touch_stroke(1, "light", [3] * (points - 1), t0=1000, dt=100)
    xs = [0.25 + (3 * j + (9 if j == far else 8)) / 128 for j in range(points)]
    log.contact_stroke(1, "light", [10] * points, t0=975, dt=100, xs=xs)
    return log


class Statement4(ReckonCase):
    NAMES = [
        "matched_share", "distance_median_mm", "distance_p95_mm", "scan_age_median_ms", "clock_diff_median_ms",
        "points_documented", "strokes_documented", "points_private", "strokes_private", "strokes_only_documented",
        "strokes_only_private", "cancels_one_finger", "length_share_median",
    ]

    def test_s019_s004_holds_when_the_paths_agree(self) -> None:
        # Point i (rx 1000 + 10 i) has the scan i of rx 995 + 10 i as its newest, 5 ms old, 3 mm
        # away; the documented clock is 100 ms ahead of rx, so it is 105 ms ahead of the scan's.
        out = self.reckon(paths_log())
        self.check(
            out, 4, "holds", self.NAMES,
            {
                "matched_share": 1.0, "distance_median_mm": 3, "distance_p95_mm": 3, "scan_age_median_ms": 5,
                "clock_diff_median_ms": 105, "points_documented": 5, "strokes_documented": 1,
                "points_private": 5, "strokes_private": 1, "strokes_only_documented": 0,
                "strokes_only_private": 0, "cancels_one_finger": 0, "length_share_median": 1.0,
            },
        )

    def test_s019_s004_fails_when_too_few_points_find_a_contact_within_8_mm(self) -> None:
        # The contacts of the last three scans are 10 mm from their points: 2 of 5.
        # The distance, the age and the clock difference are over every point with a newest scan, the
        # unmatched too: distances 3, 3, 10, 10, 10 (median 10, 95th percentile 10).
        out = self.reckon(paths_log(offsets=(3, 3, 10, 10, 10)))
        self.check(
            out, 4, "fails",
            values={
                "matched_share": 0.4, "strokes_only_private": 0, "distance_median_mm": 10, "distance_p95_mm": 10,
                "scan_age_median_ms": 5,
            },
        )

    def test_s019_s004_fails_when_the_scans_are_too_old(self) -> None:
        # One scan, at rx 960, 3 mm ahead of the first point: every point is within 8 mm of it
        # and 40 ms or more after it. The figures are all the same given: distances 3, 2, 1, 0, 1 (median
        # 1, 95th percentile 2.8), ages 40 to 80 (median 60), a clock difference of 60.
        log = Log().devices()
        log.touch_stroke(1, "light", [1] * 4, t0=1000)
        log.contact_stroke(1, "light", [10], t0=960, xs=[0.25 + 3 / 128])
        out = self.reckon(log)
        self.check(
            out, 4, "fails",
            values={
                "matched_share": 0, "distance_median_mm": 1, "distance_p95_mm": 2.8, "scan_age_median_ms": 60,
                "clock_diff_median_ms": 60,
            },
        )

    def test_s019_s004_fails_when_the_only_scans_come_after_the_points(self) -> None:
        # Points every 100 ms; the scan of each comes 5 ms after it. As of a point, the newest
        # scan is the one before, 95 ms old, and the first point has none.
        log = Log().devices()
        log.touch_stroke(1, "light", [1] * 4, t0=1000, dt=100)
        xs = [0.25 + (j + 3) / 128 for j in range(5)]
        log.contact_stroke(1, "light", [10] * 5, t0=1005, dt=100, xs=xs)
        # The four points that have a newest scan are 2 mm from its contact and 95 ms after it.
        out = self.reckon(log)
        self.check(
            out, 4, "fails",
            values={"matched_share": 0, "distance_median_mm": 2, "scan_age_median_ms": 95, "clock_diff_median_ms": 95},
        )

    def test_s019_s004_holds_on_both_limits_at_once_and_with_19_of_20_matched(self) -> None:
        # Points every 100 ms and 3 mm (30 mm/s), each scan 25 ms before its point and its contact 8 mm
        # ahead: on the limits of 8 mm and 25 ms, all matched.
        out = self.reckon(tight_log(5))
        self.check(
            out, 4, "holds", values={"matched_share": 1.0, "distance_median_mm": 8, "scan_age_median_ms": 25}
        )
        # Twenty points, one of whose contacts is 9 mm ahead: 19 of 20.
        out = self.reckon(tight_log(20, far=7))
        self.check(out, 4, "holds", values={"matched_share": 0.95, "strokes_only_private": 0})

    def test_s019_s004_fails_when_the_private_path_has_a_stroke_the_documented_lacks(self) -> None:
        out = self.reckon(paths_log(extra_private=True))
        self.check(
            out, 4, "fails",
            values={"matched_share": 1.0, "strokes_only_private": 1, "strokes_private": 2, "points_private": 10},
        )

    def test_s019_s004_counts_a_cancel_with_one_finger_down(self) -> None:
        one = self.reckon(paths_log(end="cancel", fingers=1))
        self.check(one, 4, "holds", values={"cancels_one_finger": 1, "points_documented": 5})
        two = self.reckon(paths_log(end="cancel", fingers=2))
        self.check(two, 4, "holds", values={"cancels_one_finger": 0})

    def test_s019_s004_a_documented_stroke_shorter_than_the_private_one(self) -> None:
        # The documented stroke is 4 mm long, the private one 8 mm (steps of 2 mm).
        log = Log().devices()
        log.touch_stroke(1, "light", [1] * 4, t0=1000)
        xs = [0.25 + (2 * j + 1) / 128 for j in range(5)]
        log.contact_stroke(1, "light", [10] * 5, t0=995, xs=xs)
        out = self.reckon(log)
        self.check(out, 4, "holds", values={"length_share_median": 0.5, "matched_share": 1.0})


def block_log(
    down1, up1, down2, up2, counts=(2, 2, 2, 2), levels=(20, 20, 20, 20), still=False, swap_roles=False, palmed=None
) -> Log:
    """Blocks of `counts` strokes of the finger (identifier 1): twenty-five moving samples of constant pressure, 50 mm
    in all, 200 mm/s (round six, Z1: the strokes were three moving samples long, and a palm that stood beside every one
    of them was a palm-first stroke, which the rule leaves out; the strokes are longer so that four of them give the
    hundred palm-down samples that the rule asks, and the palm lands one sample after the finger). In the two blocks with
    the palm down, a palm (identifier 2, pressure 99) stands in the scans of each finger stroke from its second sample on
    and moves 24 mm, 100 mm/s, so that it too has moving samples that a reckoning which took it for the finger would
    count. No stroke has a palm-free sample, so the new rule compares nothing and holds. Then the slow stroke: the finger a contact every 10 ms from rx 5000
    to 5400, 1 mm in all, of pressure `levels[k]` in the 100 ms from rx 5000 + 100 k, with the palm arriving
    (identifier 2, pressure 50, not moving) in the scans of rx 5100, 5200 and 5300, five scans each, and an event
    for each; and touches, two arriving as resting. With `still`, the first block has two more finger strokes of
    pressure 0 at 10 mm/s and at exactly 20 mm/s. With `swap_roles` the finger is written `role` other and the
    palm `role` pen: `role` is not read. `palmed` gives, for the blocks down1 and down2, how many of their strokes (the
    first ones) have the palm beside them (all of them by default)."""
    log = Log().devices()
    t0 = 1000
    for (tag, p), count in zip((("down1", down1), ("up1", up1), ("down2", down2), ("up2", up2)), counts):
        for k in range(count):
            log.contact_stroke(5, tag, [p] * 26, steps=[2] * 25, t0=t0, identifier=1, role="other" if swap_roles else None)
            if tag in ("down1", "down2") and (palmed is None or k < palmed[0 if tag == "down1" else 1]):
                log.contact_stroke(
                    5, tag, [99] * 25, steps=[1] * 24, t0=t0 + 10, y=0.25, identifier=2, scans=list(log.last_scans[1:]),
                    role="pen" if swap_roles else None,
                )
            t0 += 500
        if tag == "down1" and still:
            log.contact_stroke(5, tag, [0] * 4, t0=t0, dt=100, identifier=1)
            log.contact_stroke(5, tag, [0] * 8, t0=t0 + 500, dt=50, identifier=1)
            t0 += 1000
    log.contact_stroke(
        5, "slow", [levels[min((rx - 5000) // 100, 3)] for rx in range(5000, 5401, 10)],
        steps=[1] + [0] * 39, t0=5000, identifier=1,
    )
    finger_scans = list(log.last_scans)
    for arrival in (5100, 5200, 5300):
        log.put("event", arrival, part=5, tag="slow", name="palm_arrives", arriving=2, touching=1)
        first = (arrival - 5000) // 10
        log.contact_stroke(
            5, "slow", [50] * 5, steps=[0] * 4, t0=arrival, y=0.25, identifier=2, scans=finger_scans[first:first + 5]
        )
    # Two touches that arrived as resting, one noted as stray, and one that did not.
    log.touch_stroke(5, "slow", [], t0=5000, resting=1)
    log.touch_stroke(5, "slow", [], t0=5100, resting=1, stray=1)
    log.touch_stroke(5, "slow", [], t0=5200)
    return log


class Statement5(ReckonCase):
    NAMES = [
        "median_down", "median_up", "median_down1", "median_up1", "median_down2", "median_up2",
        "block_diff_down", "block_diff_up", "kind_diff", "kind_diff_share", "block_diff_share",
        "arrival_change_median", "arrival_change_signed_median", "resting_arrived", "stray_noted",
        "palm_touching_share_down1", "palm_touching_share_down2", "palm_first_as_pen", "palm_arrivals_while_drawing",
    ]

    def test_s019_s005_holds_when_the_kinds_differ_by_less_than_15_in_100(self) -> None:
        # Palm down 22, up 20: a difference of 2, a tenth of the median with the palm up.
        out = self.reckon(block_log(22, 20, 22, 20))
        self.check(
            out, 5, "holds", self.NAMES,
            {
                "median_down": 22, "median_up": 20, "median_down1": 22, "median_up1": 20, "median_down2": 22,
                "median_up2": 20, "block_diff_down": 0, "block_diff_up": 0, "kind_diff": 2, "kind_diff_share": 0.1,
                "block_diff_share": 0, "arrival_change_median": 0, "arrival_change_signed_median": 0,
                "resting_arrived": 2, "stray_noted": 1,
            },
        )

    def test_s019_s005_holds_when_two_blocks_of_a_kind_differ_as_much(self) -> None:
        # Down 20 then 40, up 10 then 30: the kinds' medians are 30 and 20, a difference of 10, which is
        # 50 in 100 of 20, but each kind's two blocks differ by 20: 100 in 100 of 20.
        out = self.reckon(block_log(20, 10, 40, 30))
        self.check(
            out, 5, "holds",
            values={
                "median_down": 30, "median_up": 20, "kind_diff": 10, "block_diff_down": 20, "block_diff_up": 20,
                "kind_diff_share": 0.5, "block_diff_share": 1.0,
            },
        )

    def test_s019_s005_the_kinds_difference_is_a_number_beside_the_rule_not_the_rule(self) -> None:
        # Round six (Z1), changed from `fails_when_the_palm_changes_the_pressure`: down 30, up 20 in both blocks, a
        # difference of 10 while the blocks of one kind agree, which the four-block comparison of round five failed. The
        # rule now compares inside the palm-down blocks, so the verdict is not asked here; the numbers stay as numbers.
        out = self.reckon(block_log(30, 20, 30, 20))
        self.numbers(out, 5, values={"kind_diff": 10, "block_diff_down": 0, "block_diff_up": 0})

    def test_s019_s005_15_in_100_of_the_median_with_the_palm_up_is_the_kind_diff_share(self) -> None:
        # Round six (Z1), changed from `..._is_not_under_15_in_100` (which failed the rule): down 23, up 20: 3 is 0.15 of 20
        # (0.13 of 23), and the blocks agree. Only the numbers are asked.
        out = self.reckon(block_log(23, 20, 23, 20))
        self.numbers(out, 5, values={"kind_diff": 3, "kind_diff_share": 0.15, "block_diff_share": 0})

    def test_s019_s005_the_difference_is_a_share_of_the_median_with_the_palm_up(self) -> None:
        # Down 20, up 23: 3 is 0.13 of 23 (0.15 of the median with the palm down).
        out = self.reckon(block_log(20, 23, 20, 23))
        self.check(out, 5, "holds", values={"kind_diff": 3, "kind_diff_share": 3 / 23})

    def test_s019_s005_the_larger_of_the_two_kinds_block_differences_is_taken_as_a_share_of_the_up_median(self) -> None:
        # Down blocks 24 and 36 (median 30), up blocks 20 and 20: the kinds differ by 10, 0.5 of 20. The blocks
        # of down differ by 12, which is 0.6 of 20 (but 0.4 of 30), those of up by 0: the larger is 0.6 and
        # the kinds' 0.5 is no more than it.
        out = self.reckon(block_log(24, 20, 36, 20))
        self.check(
            out, 5, "holds",
            values={"median_down": 30, "kind_diff_share": 0.5, "block_diff_down": 12, "block_diff_share": 0.6},
        )

    def test_s019_s005_the_kinds_and_the_blocks_share_when_the_kinds_differ_by_more(self) -> None:
        # Round six (Z1), changed from `fails_when_the_kinds_differ_by_more_than_the_blocks_do`: down blocks 27 and 33
        # (median 30), up 20 and 20: 0.5 between the kinds, 0.3 between blocks. Only the numbers are asked.
        out = self.reckon(block_log(27, 20, 33, 20))
        self.numbers(out, 5, values={"kind_diff_share": 0.5, "block_diff_share": 0.3})

    def test_s019_s005_a_kinds_median_is_over_the_samples_of_both_its_blocks(self) -> None:
        # One stroke of 20 against three of 40 in the down blocks: three moving samples of 20 and nine of 40,
        # a median of 40 (the mean of the blocks' medians would be 30, the mean of the samples 35).
        out = self.reckon(block_log(20, 20, 40, 20, counts=(1, 2, 3, 2)))
        self.check(
            out, 5, "holds",
            values={"median_down": 40, "median_down1": 20, "median_down2": 40, "median_up": 20, "kind_diff": 20},
        )

    def test_s019_s005_a_sample_at_20_mm_s_or_less_does_not_move(self) -> None:
        # Wrong reckoning caught: 20 mm/s or more taken as moving (seven samples of 0 against six of 22 would
        # turn median_down1 to 0). Strokes of pressure 0 at 10 mm/s and at exactly 20 mm/s change nothing.
        out = self.reckon(block_log(22, 20, 22, 20, still=True))
        self.check(out, 5, "holds", values={"median_down": 22, "median_down1": 22, "kind_diff_share": 0.1})

    def test_s019_s005_the_larger_of_the_two_kinds_is_taken_whichever_kind_it_is_and_not_the_smaller(self) -> None:
        # Wrong reckoning caught: taking the smaller of the two kinds' block differences, or the down one only.
        # Down blocks 30 and 32 (median 31, differ by 2), up blocks 20 and 30 (median 25, differ by 10): the kinds
        # differ by 6, 0.24 of 25. Block shares 2 / 25 = 0.08 and 10 / 25 = 0.4: the larger, 0.4, is taken, so
        # the rule holds (the smaller or the down one alone, 0.08, would fail it).
        out = self.reckon(block_log(30, 20, 32, 30))
        self.check(
            out, 5, "holds",
            values={
                "median_down": 31, "median_up": 25, "kind_diff": 6, "kind_diff_share": 0.24,
                "block_diff_down": 2, "block_diff_up": 10, "block_diff_share": 0.4,
            },
        )

    def test_s019_s005_the_change_at_the_palms_arrival_is_a_share_of_the_pressure_before(self) -> None:
        # The finger's pressure is 20 until the first arrival, 24 until the second, 12 until the third, then 15:
        # changes of 4 / 20 = 0.2, -12 / 24 = -0.5 and 3 / 12 = 0.25. Their sizes have the median 0.25, with
        # their sign the median is 0.2. (The palm's own contacts are 50 throughout.)
        out = self.reckon(block_log(22, 20, 22, 20, levels=(20, 24, 12, 15)))
        self.check(
            out, 5, "holds",
            values={"arrival_change_median": 0.25, "arrival_change_signed_median": 0.2},
        )


def hook_log(doc_dts=None, doc_steps=None, private_dt=8, extras=False, rx_jitter=False, private_t_dt=None) -> Log:
    """Two hooks on each path, seven samples each, a step of 1 mm (or doc_steps). The documented
    clock is 100 ms ahead of rx. With `private_t_dt` the private samples are that far apart on `t` and `private_dt` on `rx`. With `extras`, three plain strokes of part 7 on each path that add no interval:
    one at 5 mm/s, one at exactly 20 mm/s, and one with a sample that stands still between moving ones. With
    `rx_jitter`, the documented samples of a hook come 5 and 15 ms apart by rx and 10 ms apart by t."""
    log = Log().devices()
    steps = doc_steps or [1] * 6
    for k in range(2):
        dts = doc_dts[k] if doc_dts else [10] * 6
        if rx_jitter:
            log.touch_stroke(7, "hook", steps, t0=1000 + 1000 * k, dts=[5, 15, 5, 15, 5, 15], t_dts=dts, own=100)
        else:
            log.touch_stroke(7, "hook", steps, t0=1000 + 1000 * k, dts=dts, own=100)
        log.contact_stroke(7, "hook", [10] * 7, t0=1000 + 1000 * k, dt=private_dt, t_dt=private_t_dt)
    if extras:
        for k, (dt, private_gap, plain_steps) in enumerate(
            ((200, 200, [1] * 6), (50, 50, [1] * 6), (10, 8, [1, 1, 0, 1, 1]))
        ):
            log.touch_stroke(7, "plain", plain_steps, t0=5000 + 1000 * k, dt=dt, own=100)
            log.contact_stroke(
                7, "plain", [10] * (len(plain_steps) + 1), steps=plain_steps, t0=5000 + 1000 * k, dt=private_gap
            )
    return log


class Statement7(ReckonCase):
    NAMES = [
        f"{name}_{path}"
        for path in ("documented", "private")
        for name in (
            "interval_median_ms", "rate_hz", "interval_p95_ms", "hook_points_median", "hook_speed_median",
        )
    ]

    def test_s019_s007_holds_when_points_are_quick_steady_and_a_hook_has_three(self) -> None:
        # Documented: 10 ms between samples, 100 Hz, 100 mm/s; the last 4 mm of a hook are the
        # last sample and the four 1 mm back, five points. Private: 8 ms, 125 Hz, 125 mm/s.
        out = self.reckon(hook_log())
        self.check(
            out, 7, "holds", self.NAMES,
            {
                "interval_median_ms_documented": 10, "rate_hz_documented": 100, "interval_p95_ms_documented": 10,
                "hook_points_median_documented": 5, "hook_speed_median_documented": 100,
                "interval_median_ms_private": 8, "rate_hz_private": 125, "interval_p95_ms_private": 8,
                "hook_points_median_private": 5, "hook_speed_median_private": 125,
            },
        )

    def test_s019_s007_fails_when_the_median_time_is_over_17_ms(self) -> None:
        out = self.reckon(hook_log(doc_dts=[[20] * 6, [20] * 6]))
        self.check(out, 7, "fails", values={"interval_median_ms_documented": 20, "rate_hz_documented": 50,
                                            "hook_points_median_documented": 5})

    def test_s019_s007_fails_when_the_rate_is_not_steady(self) -> None:
        # The second hook's last two gaps are 30 ms (33 mm/s, still moving): the intervals are
        # eight of 10 and two of 30, 95th percentile 30.
        out = self.reckon(hook_log(doc_dts=[[10] * 6, [10, 10, 10, 10, 30, 30]]))
        self.check(out, 7, "fails", values={"interval_median_ms_documented": 10, "interval_p95_ms_documented": 30})

    def test_s019_s007_fails_when_a_hook_holds_under_three_points_in_its_last_4_mm(self) -> None:
        # Steps of 3 mm: the last sample and the one 3 mm back are within 4 mm, the next is 6 mm back.
        out = self.reckon(hook_log(doc_steps=[3] * 6))
        self.check(out, 7, "fails", values={"hook_points_median_documented": 2, "hook_speed_median_documented": 300,
                                            "interval_median_ms_documented": 10})

    def test_s019_s007_reads_only_the_documented_path_for_the_verdict(self) -> None:
        # A slow private path (30 ms) does not change the verdict.
        out = self.reckon(hook_log(private_dt=30))
        self.check(out, 7, "holds", values={"interval_median_ms_private": 30})

    def test_s019_s007_the_first_gap_of_a_stroke_is_not_a_pair_of_moving_samples(self) -> None:
        # Wrong reckoning caught: counting every interval that ends at a moving sample, so a stroke's first gap.
        # Each hook begins with 2 mm in 40 ms (50 mm/s) and goes on at 10 ms: the first gap has no moving sample
        # before it, so the intervals are ten of 10 (with it counted the 95th percentile would be 40 and fail).
        out = self.reckon(hook_log(doc_dts=[[40, 10, 10, 10, 10, 10]] * 2, doc_steps=[2, 1, 1, 1, 1, 1]))
        self.check(
            out, 7, "holds",
            values={"interval_median_ms_documented": 10, "interval_p95_ms_documented": 10},
        )

    def test_s019_s007_holds_with_gaps_of_exactly_17_ms(self) -> None:
        out = self.reckon(hook_log(doc_dts=[[17] * 6, [17] * 6]))
        self.check(out, 7, "holds", values={"interval_median_ms_documented": 17, "rate_hz_documented": 1000 / 17})

    def test_s019_s007_holds_with_a_95th_percentile_of_exactly_twice_the_median(self) -> None:
        # Ten intervals of 10 and two of 20 (the second hook's last two gaps, 20 ms and 50 mm/s):
        # a median of 10, the 95th percentile at position 8.55 of 10, between two of 20.
        out = self.reckon(hook_log(doc_dts=[[10] * 6, [10, 10, 10, 10, 20, 20]]))
        self.check(out, 7, "holds", values={"interval_median_ms_documented": 10, "interval_p95_ms_documented": 20})

    def test_s019_s007_holds_with_exactly_three_points_in_the_last_4_mm_of_a_hook(self) -> None:
        # Steps of 2 mm: the last sample, 2 and 4 mm back, three; 200 mm/s.
        out = self.reckon(hook_log(doc_steps=[2] * 6))
        self.check(out, 7, "holds", values={"hook_points_median_documented": 3, "hook_speed_median_documented": 200})

    def test_s019_s007_strokes_that_do_not_move_and_neighbours_that_do_are_what_gives_a_time(self) -> None:
        # Plain strokes at 5 mm/s and at exactly 20 mm/s have no moving sample. In the third a sample stands
        # still between moving ones: two moving samples that are neighbours at 10 ms and two more, but not
        # the pair across the still one (20 ms). Every figure is that of the plain hooks.
        out = self.reckon(hook_log(extras=True))
        self.check(
            out, 7, "holds",
            values={
                "interval_median_ms_documented": 10, "interval_p95_ms_documented": 10,
                "interval_median_ms_private": 8, "interval_p95_ms_private": 8,
                "hook_points_median_documented": 5,
            },
        )

    def test_s019_s007_the_strokes_of_statement_1_are_in_the_times(self) -> None:
        # The two hooks at 10 ms (ten intervals) and three strokes of part 1 at 20 ms (five each, fifteen):
        # twenty-five intervals, the median the thirteenth, 20: too slow.
        log = hook_log()
        for k in range(3):
            log.touch_stroke(1, "light", [1] * 6, t0=20000 + 1000 * k, dt=20)
        out = self.reckon(log)
        self.check(
            out, 7, "fails",
            values={"interval_median_ms_documented": 20, "rate_hz_documented": 50, "interval_p95_ms_documented": 20},
        )

    def test_s019_s007_times_are_those_of_the_paths_own_clock_not_of_receipt(self) -> None:
        # The samples of a hook are 10 ms apart on t but 5 and 15 ms by rx: by rx the median would be 15.
        out = self.reckon(hook_log(rx_jitter=True))
        self.check(
            out, 7, "holds",
            values={"interval_median_ms_documented": 10, "interval_p95_ms_documented": 10, "rate_hz_documented": 100},
        )


if __name__ == "__main__":
    unittest.main()
