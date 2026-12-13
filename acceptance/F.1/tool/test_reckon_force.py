"""Statement 19 for statements 1 to 5 and 7: the reckoning of the pressure, the two paths and the rate.

Every session is made up in `f1.py`, small enough to work out by hand. A stroke is written as
the pressures of its samples, the first of which does not move (it has no speed), and the
steps in mm between samples; 10 ms between samples and 1 mm a step is 100 mm/s, which moves.
"""

from __future__ import annotations

import unittest

from f1 import STAT1, Log, ReckonCase

LIGHT = [[c] * 5 for c in (8, 9, 10, 11, 12)]
NORMAL = [([20, 20, 21, 22, 23], [1, 2, 3, 4])]
FIRM = [[30] * 5] * 4 + [[40] * 5]


def force_log(light=LIGHT, normal=NORMAL, firm=FIRM) -> Log:
    log = Log().devices()
    t0 = 1000
    for tag, strokes in (("light", light), ("normal", normal), ("firm", firm)):
        for stroke in strokes:
            pressures, steps = stroke if isinstance(stroke, tuple) else (stroke, None)
            log.contact_stroke(1, tag, pressures, steps=steps, t0=t0)
            t0 += 1000
    return log


class Statement1(ReckonCase):
    """The pressure of the private framework while a finger moves.

    The hold session, by hand. Light: five strokes of constant pressure 8, 9, 10, 11 and 12,
    four moving samples each, so twenty samples of which the median is 10 (the tenth and the
    eleventh are both 10). Their medians are 8 to 12, the 80th percentile of which is at
    position 3.2, between 11 and 12: 11.2. Normal: one stroke whose moving samples are 20, 21,
    22 and 23 at 100, 200, 300 and 400 mm/s: median 21.5, changes 1, 1, 1 so roughness
    1 / 21.5, deviations 1.5, .5, .5, 1.5 so a spread of 1 / 21.5. Firm: four strokes of 30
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
                "median_slow_normal": 20.5, "median_fast_normal": 22.5,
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


class Statement2(ReckonCase):
    def test_s019_s002_holds_with_the_ninetieth_percentile_of_each_set(self) -> None:
        # Light: twenty sorted samples, position 17.1, both neighbours 12. Normal: 20, 21, 22,
        # 23, position 2.7, so 22.7. Firm: sixteen 30 and four 40, position 17.1: 40.
        out = self.reckon(force_log())
        self.check(
            out, 2, "holds", ["force_full_light", "force_full_normal", "force_full_firm"],
            {"force_full_light": 12, "force_full_normal": 22.7, "force_full_firm": 40},
        )

    def test_s019_s002_fails_when_statement_1_fails(self) -> None:
        out = self.reckon(force_log(firm=[[15] * 5] * 5))
        self.check(out, 2, "fails", values={"force_full_firm": 15, "force_full_light": 12})


def doc_log(light_events=(), normal_events=(), firm_events=(), clicks=True) -> Log:
    """The documented path: one stroke of five samples in each set, 10 ms apart from rx 1000
    (so four moving samples at rx 1010 to 1040), and two clicks. An event is (rx, value, stroke)
    where stroke None means the set's own stroke."""
    log = Log().devices()
    ids = {}
    for tag, t0 in (("light", 1000), ("normal", 2000), ("firm", 3000)):
        ids[tag] = log.touch_stroke(1, tag, [1] * 4, t0=t0)
    for tag, events in (("light", light_events), ("normal", normal_events), ("firm", firm_events)):
        for rx, value, stroke in events:
            log.put("pressure", rx, part=1, tag=tag, stroke=ids[tag] if stroke is None else stroke, value=value)
    if clicks:
        for t0 in (5000, 6000):
            sid = log.touch_stroke(3, "click", [0], t0=t0)
            log.put("pressure", t0 - 5, part=3, tag="click", stroke=sid, value=8)
    return log


class Statement3(ReckonCase):
    NAMES = [
        "pressed_share_light", "pressed_share_normal", "pressed_share_firm", "pressed_share_click",
        "pressure_events_no_click",
    ]

    def test_s019_s003_holds_when_no_pressure_comes_below_a_click(self) -> None:
        out = self.reckon(doc_log())
        self.check(
            out, 3, "holds", self.NAMES,
            {
                "pressed_share_light": 0, "pressed_share_normal": 0, "pressed_share_firm": 0,
                "pressed_share_click": 1.0, "pressure_events_no_click": 0,
            },
        )

    def test_s019_s003_fails_when_pressure_comes_while_moving(self) -> None:
        # One event at rx 1015: the points at 1020, 1030 and 1040 have it, at ages 5, 15 and 25
        # (the last is not older than 25), the point at 1010 has none: 3 of 4.
        out = self.reckon(doc_log(light_events=[(1015, 3, None)]))
        data = self.check(out, 3, "fails", self.NAMES, {"pressed_share_light": 0.75, "pressure_events_no_click": 1})
        # The documented value is there, so the figures of statement 1 are given for it: the
        # light set's moving pressures are 0, 3, 3, 3.
        for name in STAT1:
            self.assertIn("doc_" + name, data["numbers"])
        self.assertAlmostEqual(data["numbers"]["doc_median_light"], 3.0)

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

    def test_s019_s003_a_set_alone_is_enough_to_fail(self) -> None:
        for tag in ("normal", "firm"):
            with self.subTest(tag):
                events = {f"{tag}_events": [({"normal": 2015, "firm": 3015}[tag], 3, None)]}
                out = self.reckon(doc_log(**events))
                self.check(out, 3, "fails", values={f"pressed_share_{tag}": 0.75})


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
        out = self.reckon(paths_log(offsets=(3, 3, 10, 10, 10)))
        self.check(out, 4, "fails", values={"matched_share": 0.4, "strokes_only_private": 0, "distance_median_mm": 3})

    def test_s019_s004_fails_when_the_scans_are_too_old(self) -> None:
        # One scan, at rx 960, 3 mm ahead of the first point: every point is within 8 mm of it
        # and 40 ms or more after it.
        log = Log().devices()
        log.touch_stroke(1, "light", [1] * 4, t0=1000)
        log.contact_stroke(1, "light", [10], t0=960, xs=[0.25 + 3 / 128])
        self.check(self.reckon(log), 4, "fails", values={"matched_share": 0})

    def test_s019_s004_fails_when_the_only_scans_come_after_the_points(self) -> None:
        # Points every 100 ms; the scan of each comes 5 ms after it. As of a point, the newest
        # scan is the one before, 95 ms old, and the first point has none.
        log = Log().devices()
        log.touch_stroke(1, "light", [1] * 4, t0=1000, dt=100)
        xs = [0.25 + (j + 3) / 128 for j in range(5)]
        log.contact_stroke(1, "light", [10] * 5, t0=1005, dt=100, xs=xs)
        self.check(self.reckon(log), 4, "fails", values={"matched_share": 0})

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


def block_log(down1, up1, down2, up2) -> Log:
    """Blocks of two strokes, three moving samples of constant pressure each, a palm's own
    stroke (role other, pressure 99) in two of them, then the slow stroke and the palm."""
    log = Log().devices()
    t0 = 1000
    for tag, p in (("down1", down1), ("up1", up1), ("down2", down2), ("up2", up2)):
        for _ in range(2):
            log.contact_stroke(5, tag, [p] * 4, t0=t0)
            t0 += 500
        if tag in ("down1", "up1"):
            log.contact_stroke(5, tag, [99] * 4, t0=t0, role="other")
            t0 += 500
    # The finger drawn slowly: a contact every 10 ms of pressure 20, not moving, rx 5000 to 5300.
    log.contact_stroke(5, "slow", [20] * 31, steps=[0] * 30, t0=5000)
    for arrival in (5100, 5200):
        log.put("event", arrival, part=5, tag="slow", name="palm_arrives")
        log.contact_stroke(5, "slow", [50] * 5, steps=[0] * 4, t0=arrival, role="other")
    # Two touches that arrived as resting, one noted as stray, and one that did not.
    log.touch_stroke(5, "slow", [], t0=5000, resting=1)
    log.touch_stroke(5, "slow", [], t0=5100, resting=1, stray=1)
    log.touch_stroke(5, "slow", [], t0=5200)
    return log


class Statement5(ReckonCase):
    NAMES = [
        "median_down", "median_up", "median_down1", "median_up1", "median_down2", "median_up2",
        "block_diff_down", "block_diff_up", "kind_diff", "arrival_change_median", "resting_arrived", "stray_noted",
    ]

    def test_s019_s005_holds_when_the_kinds_differ_by_less_than_15_in_100(self) -> None:
        # Palm down 22, up 20: a difference of 2, a tenth of the one and a ninth of the other.
        out = self.reckon(block_log(22, 20, 22, 20))
        self.check(
            out, 5, "holds", self.NAMES,
            {
                "median_down": 22, "median_up": 20, "median_down1": 22, "median_up1": 20, "median_down2": 22,
                "median_up2": 20, "block_diff_down": 0, "block_diff_up": 0, "kind_diff": 2,
                "arrival_change_median": 0, "resting_arrived": 2, "stray_noted": 1,
            },
        )

    def test_s019_s005_holds_when_two_blocks_of_a_kind_differ_as_much(self) -> None:
        # Down 20 then 40, up 10 then 30: the kinds' medians are 30 and 20, a difference of 10, which is
        # 50 in 100 of 20, but each kind's two blocks differ by 20.
        out = self.reckon(block_log(20, 10, 40, 30))
        self.check(
            out, 5, "holds",
            values={"median_down": 30, "median_up": 20, "kind_diff": 10, "block_diff_down": 20, "block_diff_up": 20},
        )

    def test_s019_s005_fails_when_the_palm_changes_the_pressure(self) -> None:
        # Down 30, up 20 in both blocks: a difference of 10 while the blocks of one kind agree.
        out = self.reckon(block_log(30, 20, 30, 20))
        self.check(out, 5, "fails", values={"kind_diff": 10, "block_diff_down": 0, "block_diff_up": 0})


def hook_log(doc_dts=None, doc_steps=None, private_dt=8) -> Log:
    """Two hooks on each path, seven samples each, a step of 1 mm (or doc_steps). The documented
    clock is 100 ms ahead of rx."""
    log = Log().devices()
    steps = doc_steps or [1] * 6
    for k in range(2):
        dts = doc_dts[k] if doc_dts else [10] * 6
        log.touch_stroke(7, "hook", steps, t0=1000 + 1000 * k, dts=dts, own=100)
        log.contact_stroke(7, "hook", [10] * 7, t0=1000 + 1000 * k, dt=private_dt)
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
        # eight of 10 and two of 30 whether or not the first gap of a stroke counts, 95th percentile 30.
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


if __name__ == "__main__":
    unittest.main()
