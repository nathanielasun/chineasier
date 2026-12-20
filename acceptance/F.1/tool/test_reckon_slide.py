"""Statement 19 for round five: the slide of parts 11 to 13 (W6), what the owner saw while the pad was held (W7) and
the sleep's wall time (W8). The form is harness/F.1/SESSION.md; every session is made up in `f1.py`.

A comment on each test names the wrong reckoning that it catches. Nothing here is a line, a point or a figure of
the owner's first sitting.
"""

from __future__ import annotations

import unittest

from f1 import Log, ReckonCase

import test_reckon_capture as capture


def slide_choices(log: Log, part: int, tag: str, early: int = 0) -> None:
    """Seven choices of one tag, the target's centre at (60, 40) mm on the pad. Five were made, from a first touch
    that was 5, 10, 0, 13 and 15 mm from the target (the offsets (3, 4), (6, 8), (0, 0), (5, 12), (9, 12)) and lifted
    1, 2, 5, 3 and 0 mm from it; they were down for 500, 590, 680, 770 and 860 ms and the finger slid in the second
    and the fourth. One was withdrawn (a lift on nothing, 100 mm from the target, after a slide) and one cancelled
    (no lift). `early` touches that began less than 300 ms after a target was shown, each an `early_touch` event of
    the tag; one more of another tag of the part and one of another part, which are not counted."""
    landing = [(3, 4), (6, 8), (0, 0), (5, 12), (9, 12)]
    lifts = [(0, 1), (0, 2), (3, 4), (0, 3), (0, 0)]
    for i in range(5):
        log.put(
            "choice", 1000 + 100 * i, part=part, tag=tag, target="N", chosen="N", cancelled=0,
            first_on_target=1 if i == 2 else 0, t_first_ms=200 + 10 * i, t_lift_ms=700 + 100 * i, crossed=0,
            slid=1 if i in (1, 3) else 0, off_tiles=0,
            target_x_mm=60.0, target_y_mm=40.0,
            first_x_mm=60.0 + landing[i][0], first_y_mm=40.0 + landing[i][1],
            lift_x_mm=60.0 + lifts[i][0], lift_y_mm=40.0 + lifts[i][1],
        )
    log.put(
        "choice", 1600, part=part, tag=tag, target="N", chosen="", cancelled=0, first_on_target=0, t_first_ms=300,
        t_lift_ms=1500, crossed=1, slid=1, off_tiles=0, target_x_mm=60.0, target_y_mm=40.0, first_x_mm=160.0,
        first_y_mm=40.0, lift_x_mm=160.0, lift_y_mm=40.0,
    )
    log.put(
        "choice", 1700, part=part, tag=tag, target="N", chosen="", cancelled=1, first_on_target=0, t_first_ms=300,
        t_lift_ms=400, crossed=0, slid=0, off_tiles=0, target_x_mm=60.0, target_y_mm=40.0, first_x_mm=160.0,
        first_y_mm=40.0,
    )
    for k in range(early):
        log.put("event", 900 + k, part=part, tag=tag, name="early_touch", stroke=7000 + k)
    log.put("event", 950, part=part, tag="elsewhere", name="early_touch", stroke=7100)
    log.put("event", 951, part=part + 1, tag=tag, name="early_touch", stroke=7101)


SLIDE = {
    "slid_share": 3 / 7, "held_median_ms": 680, "landing_error_median_mm": 10, "lift_error_median_mm": 2,
    "early_touches": 2,
}


class Slide(ReckonCase):
    """W6: the numbers of the slide, for each tag of parts 11, 12 and 13."""

    def numbers(self, tag: str, positions: bool = True) -> list[str]:
        # X8: the two errors are given only where a made choice of the tag has its positions.
        return [
            f"{tag}_{name}" for name in SLIDE
            if positions or name not in ("landing_error_median_mm", "lift_error_median_mm")
        ]

    def test_s019_w6_statement_11_gives_the_slide_of_each_ring_and_of_the_rows(self) -> None:
        # Medians over the five made choices: landing errors 0, 5, 10, 13, 15 -> 10; lift errors 0, 1, 2, 3, 5 -> 2;
        # times down 500 .. 860 -> 680. The share that slid is over all seven choices: the withdrawn one slid too,
        # 3 of 7. A choice withdrawn or cancelled is in no median. Wrong reckoning caught: a median over all the
        # choices (the withdrawn one's 100 mm would move the first), a share of the choices made (3 of 5 would be
        # 0.4 with the withdrawn one left out and 2 of 5 as slid), a count of the early touches of any tag or part.
        # Five of seven choices right is under 95 in 100, so the result fails: these tests are of the numbers.
        log = Log()
        slide_choices(log, 11, "ring_min", early=2)
        capture.choices(log, 11, "ring_full")
        capture.choices(log, 11, "rows")
        log.put("event", 940, part=11, tag="ring_full", name="early_touch", stroke=7200)
        log.put("layout", 900, part=11, tag="rows", row_height_pt=74.5)
        out = self.reckon(log)
        self.check(
            out, 11, "fails", self.numbers("ring_min") + self.numbers("ring_full", positions=False),
            {f"ring_min_{name}": value for name, value in SLIDE.items()},
        )
        numbers = self.result(out, 11)["numbers"]
        self.assertEqual(numbers["ring_full_early_touches"], 1)
        self.assertEqual(numbers["rows_early_touches"], 0)
        # X8: the choices of `ring_full` carry no positions, so the two errors are absent and not a perfect 0.
        self.assertNotIn("ring_full_landing_error_median_mm", numbers)
        self.assertNotIn("ring_full_lift_error_median_mm", numbers)
        self.assertEqual(numbers["ring_full_held_median_ms"], 1150, "the other medians of nothing are still given")

    def test_s019_x8_the_two_errors_are_absent_where_only_a_withdrawn_choice_has_positions(self) -> None:
        # The made choices of `ring_min` have no positions (a session made before round five); a choice withdrawn and a
        # choice cancelled do, and they are no made choice. Wrong reckoning caught: giving the two names whenever any
        # choice of the tag has positions, or giving them as 0 for a median of nothing.
        log = Log()
        capture.choices(log, 11, "ring_min")
        log.put(
            "choice", 1900, part=11, tag="ring_min", target="N", chosen="", cancelled=0, first_on_target=0,
            t_first_ms=300, t_lift_ms=1500, crossed=1, slid=1, off_tiles=0, target_x_mm=60.0, target_y_mm=40.0,
            first_x_mm=63.0, first_y_mm=44.0, lift_x_mm=160.0, lift_y_mm=40.0,
        )
        capture.choices(log, 11, "ring_full")
        capture.choices(log, 11, "rows")
        log.put("layout", 900, part=11, tag="rows", row_height_pt=74.5)
        out = self.reckon(log)
        numbers = self.result(out, 11)["numbers"]
        for name in ("ring_min_landing_error_median_mm", "ring_min_lift_error_median_mm"):
            self.assertNotIn(name, numbers)
        self.assertIn("ring_min_held_median_ms", numbers)
        self.assertIn("ring_min_slid_share", numbers)

    def test_s019_x8_a_made_choice_without_positions_is_no_zero_among_those_that_have_them(self) -> None:
        # Passes now. Three made choices, the target at (60, 40) mm: two with positions, landing 5 and 10 mm away and
        # lifting 1 and 3 mm away, and one with none. The medians are over the two: 7.5 and 2 (a missing position read as
        # a distance of 0 would give 5 and 1).
        log = Log()
        for i, (first, lift) in enumerate((((3, 4), (0, 1)), ((6, 8), (0, 3)), (None, None))):
            extra = {}
            if first:
                extra = {
                    "target_x_mm": 60.0, "target_y_mm": 40.0, "first_x_mm": 60.0 + first[0], "first_y_mm": 40.0 + first[1],
                    "lift_x_mm": 60.0 + lift[0], "lift_y_mm": 40.0 + lift[1],
                }
            log.put(
                "choice", 1000 + 100 * i, part=11, tag="ring_min", target="N", chosen="N", cancelled=0,
                first_on_target=0, t_first_ms=300, t_lift_ms=800, crossed=0, slid=0, off_tiles=0, **extra,
            )
        capture.choices(log, 11, "ring_full")
        capture.choices(log, 11, "rows")
        log.put("layout", 900, part=11, tag="rows", row_height_pt=74.5)
        out = self.reckon(log)
        self.check(
            out, 11, "holds", values={"ring_min_landing_error_median_mm": 7.5, "ring_min_lift_error_median_mm": 2}
        )

    def test_s019_w6_statement_12_gives_the_slide_of_each_size(self) -> None:
        log = Log()
        slide_choices(log, 12, "min", early=2)
        capture.choices(log, 12, "full")
        log.put("layout", 900, part=12, tag="min", char_height_pt=17.5, word_width_mm=9.5, face="Songti SC")
        log.put("layout", 900, part=12, tag="full", char_height_pt=26.0, word_width_mm=12.25, face="Songti SC")
        out = self.reckon(log)
        self.check(
            out, 12, "fails", self.numbers("min") + self.numbers("full", positions=False),
            {f"min_{name}": value for name, value in SLIDE.items()},
        )
        numbers = self.result(out, 12)["numbers"]
        for name in ("full_landing_error_median_mm", "full_lift_error_median_mm"):
            self.assertNotIn(name, numbers)

    def test_s019_w6_statement_13_gives_the_slide_of_each_tile_side(self) -> None:
        log = Log()
        slide_choices(log, 13, "mm_small", early=2)
        for tag in ("px_small", "mm_double", "px_double"):
            capture.choices(log, 13, tag)
        for tag in ("mm_small", "px_small", "mm_double", "px_double"):
            log.put("layout", 900, part=13, tag=tag, tile_side_mm=2.6, stage_width_pt=1400, stage_height_pt=870)
        out = self.reckon(log)
        self.check(
            out, 13, "fails", self.numbers("mm_small") + self.numbers("px_double", positions=False),
            {f"mm_small_{name}": value for name, value in SLIDE.items()},
        )
        numbers = self.result(out, 13)["numbers"]
        for name in ("px_double_landing_error_median_mm", "px_double_lift_error_median_mm"):
            self.assertNotIn(name, numbers)


class Sightings(ReckonCase):
    """W7: a key of the harness, while the pad is held in parts 6, 15 and 16, writes `pointer_sighted` and costs nothing."""

    def sight(self, log: Log, rx: float, part: int, asking: str) -> None:
        log.put("event", rx, part=part, name="pointer_sighted", asking=asking)

    def test_s019_w7_part_6_counts_its_sightings_and_the_note_says_what_the_page_was_asking(self) -> None:
        # Two sightings, in the order of the reckoning, one while the page asked for the drawing and one while it
        # asked for the switch back. The key costs nothing: the verdict is that of the rule, which holds. Wrong
        # reckoning caught: a sighting that ends the part, or that is not counted, or a note that does not say what
        # the page was asking.
        log = capture.Statement6.session()
        self.sight(log, 3000, 6, "draw for thirty seconds")
        self.sight(log, 2500, 6, "switch back")
        out = self.reckon(log)
        data = self.check(out, 6, "holds", ["sightings"], {"sightings": 2})
        first = data["note"].index("The pointer was sighted while the page was asking: switch back.")
        second = data["note"].index("The pointer was sighted while the page was asking: draw for thirty seconds.")
        self.assertLess(first, second, "the note names the sightings in the order of the reckoning (by rx)")

    def test_s019_w7_part_6_with_no_sighting_has_none_and_no_sentence(self) -> None:
        out = self.reckon(capture.Statement6.session())
        data = self.check(out, 6, "holds", ["sightings"], {"sightings": 0})
        self.assertNotIn("sighted", data.get("note", ""))

    def test_s019_w7_part_15_and_part_16_count_theirs_too(self) -> None:
        log15 = capture.Statement15.session()
        self.sight(log15, 5000, 15, "the ring")
        self.sight(log15, 6000, 15, "a character")
        self.sight(log15, 7000, 15, "a key")
        data = self.check(self.reckon(log15), 15, "holds", ["sightings"], {"sightings": 3})
        self.assertIn("The pointer was sighted while the page was asking: a character.", data["note"])
        log16 = capture.Statement16.session()
        self.sight(log16, 1100, 16, "touch after the resize")
        data = self.check(self.reckon(log16), 16, "holds", ["sightings"], {"sightings": 1})
        self.assertIn("The pointer was sighted while the page was asking: touch after the resize.", data["note"])

    def test_s019_w7_a_sighting_of_another_part_is_not_counted(self) -> None:
        log = capture.Statement6.session()
        self.sight(log, 3000, 15, "the ring")
        out = self.reckon(log)
        self.check(out, 6, "holds", ["sightings"], {"sightings": 0})


class Statement16Round5(ReckonCase):
    """W7: the four answers, the touches asked, the keys the page did not hear after the exit from full screen."""

    def test_s019_w7_a_missing_answer_gives_no_result_and_names_the_first_missing(self) -> None:
        out = self.reckon(capture.Statement16.session(), answers={"s016_flash_full_in": None, "s016_flash_move": None})
        self.assertRegex(out.stdout, r"(?m)^s016 none: no answer s016_flash_move$", out.said())
        self.assertFalse(out.has(16))
        out = self.reckon(capture.Statement16.session(), answers={"s016_flash_resize": None})
        self.assertRegex(out.stdout, r"(?m)^s016 none: no answer s016_flash_resize$", out.said())

    def test_s019_w7_the_four_answers_are_kept_and_the_old_answer_is_not_read(self) -> None:
        # The old `s016_flash` answer is 1 and the four are 0: the result holds, since nothing reads the old one.
        out = self.reckon(capture.Statement16.session(), answers={"s016_flash": 1})
        self.check(
            out, 16, "holds",
            ["flash_move", "flash_resize", "flash_full_in", "flash_full_out", "pointer_flashed"],
            {"pointer_flashed": 0, "flash_full_out": 0},
        )

    def test_s019_w7_an_arrival_is_an_ask_that_was_given_a_touch_and_a_touch_that_was_not_asked_is_apart(self) -> None:
        # After the resize one more touch arrives that answers no ask (its stroke is no ask's): `resize_arrived`
        # is still 2 and `resize_unasked_touches` is 1. After the move a third ask is given a stroke number: it
        # counts as arrived (3 of 3). Wrong reckoning caught: counting the touches that arrived (3, for the
        # resize), and a count of arrivals that leaves the unasked touches out of sight.
        log = capture.Statement16.session()
        log.touch_stroke(16, "resize", [], t0=900)
        log.put("ask", 950, part=16, tag="move", stroke=777)
        out = self.reckon(log)
        self.check(
            out, 16, "holds", ["resize_unasked_touches", "move_unasked_touches"],
            {
                "resize_asked": 2, "resize_arrived": 2, "resize_unasked_touches": 1,
                "move_asked": 3, "move_arrived": 3, "move_unasked_touches": 0, "full_in_unasked_touches": 0,
            },
        )

    def test_s019_w7_the_keys_that_the_page_did_not_hear_after_the_exit_from_full_screen(self) -> None:
        # The exit is the first `window_changed` of change `full_out`, at rx 30000. After it: KeyY at 30200 heard
        # at 30250; KeyN at 30400 never heard (its release at 30410 is no press); KeyZ at 30500 heard at 30801,
        # 301 ms after (late); KeyA at 30600 whose page heard KeyB instead; KeyD at 30700 heard at 31000, 300 ms
        # after (in time). Not counted: a key before the exit (rx 29000), an auto-repeat (`repeat` 1). Three keys
        # are unheard: N, Z and A. Wrong reckoning caught: counting the keys before the exit or the repeats,
        # counting a release as a hearing, 300 taken as too late, a hearing of another code.
        log = capture.Statement16.session()
        log.put("event", 30000, part=16, tag="full_out", name="window_changed", change="full_out")

        def native(rx: float, code: str, repeat: int = 0) -> None:
            log.put("nativekey", rx, rx - 2, part=16, code=code, repeat=repeat, shift=0, first_responder="TaoWindow")

        def heard(rx: float, code: str, down: int = 1) -> None:
            log.put("pagekey", rx, part=16, code=code, down=down, page_t=rx - 1)

        native(29000, "KeyQ")
        native(30200, "KeyY")
        heard(30250, "KeyY")
        native(30400, "KeyN")
        heard(30410, "KeyN", down=0)
        native(30500, "KeyZ")
        heard(30801, "KeyZ")
        native(30600, "KeyA")
        heard(30650, "KeyB")
        native(30700, "KeyD")
        heard(31000, "KeyD")
        native(30900, "KeyE", repeat=1)
        out = self.reckon(log)
        self.check(out, 16, "holds", ["keys_unheard_after_full_out"], {"keys_unheard_after_full_out": 3})

    def test_s019_w7_no_key_after_the_exit_gives_0_and_no_exit_gives_0(self) -> None:
        out = self.reckon(capture.Statement16.session())
        self.check(out, 16, "holds", ["keys_unheard_after_full_out"], {"keys_unheard_after_full_out": 0})


class Sleep(ReckonCase):
    """W8, changed in round six (Z2): part 17 holds only with a second of sleep by the clock that stops, and says what the
    notices were apart by on the wall besides."""

    NAMES = ["between_notices_s", "asleep_s"]

    def test_s019_z2_a_second_stopped_is_asleep_and_less_is_not(self) -> None:
        # Changed from `w8_29_999_seconds_is_not_asleep_and_30_is` (the bar was 30 on the wall time between the notices).
        # The notices are 4 s apart on the wall and 3 s on `rx` (rx 1000 and 4000): 1 s asleep, which is enough; at 3.999 s on
        # the wall it is 0.999 s, which is not. Wrong reckoning caught: `at least 1` taken as above 1, or the bar kept at
        # 30, or on the wall time alone (4 s and 3.999 s both pass it).
        out = self.reckon(capture.Statement17.session(slept_ms=4_000, rx=(1000, 4000)))
        self.check(out, 17, "holds", self.NAMES, {"between_notices_s": 4, "asleep_s": 1})
        out = self.reckon(capture.Statement17.session(slept_ms=3_999, rx=(1000, 4000)))
        self.check(
            out, 17, "fails", values={"between_notices_s": 3.999, "asleep_s": 0.999, "ended_at_sleep": 1, "touches_arrived": 1},
        )

    def test_s019_z2_notices_84_s_apart_on_the_wall_and_68_5_s_on_rx_have_15_5_s_asleep(self) -> None:
        # The second sitting's shape: the machine slept in short naps with dark wakes between, and only the clock that stops
        # tells. The wall clock has 84 s between the notices and `rx` 68.5 s (will_sleep at rx 900, did_wake at 69400):
        # 15.5 s asleep, which is more than 1: it holds. Wrong reckoning caught: `asleep_s` as the wall time between the
        # notices (84, which is the number the round-five reckoning gave).
        out = self.reckon(capture.Statement17.session(slept_ms=84_000, rx=(900, 69_400)))
        self.check(out, 17, "holds", self.NAMES, {"between_notices_s": 84, "asleep_s": 15.5, "touches_arrived": 1})

    def test_s019_z2_notices_60_s_apart_on_both_clocks_are_a_machine_that_did_not_sleep(self) -> None:
        # 60 s on the wall and 60 s on `rx` (900 and 60900): 0 s asleep. Chosen with the form's older words for W8 (the
        # first sitting's machine did not sleep, `asleep_s` was under the bar, and the statement failed with its figures
        # given): `fails`, with `between_notices_s` 60 and `asleep_s` 0, not `none`. Wrong reckoning caught: a verdict from
        # the wall time (60 passes any bar of seconds).
        out = self.reckon(capture.Statement17.session(slept_ms=60_000, rx=(900, 60_900)))
        self.check(
            out, 17, "fails", self.NAMES,
            {"between_notices_s": 60, "asleep_s": 0, "ended_at_sleep": 1, "touches_arrived": 1, "seen_moving": 1},
        )

    def test_s019_z2_the_note_says_what_was_not_tried(self) -> None:
        out = self.reckon(capture.Statement17.session())
        data = self.check(out, 17, "holds")
        self.assertIn("Not tried: one unbroken sleep of a minute, standby, a closed lid.", data["note"])

    def test_s019_w8_a_session_with_no_wall_clock_gives_no_result(self) -> None:
        out = self.reckon(capture.Statement17.session(wall=False))
        self.assertRegex(out.stdout, r"(?m)^s017 none: part 17 has no measure of the sleep$", out.said())
        self.assertFalse(out.has(17))

    def test_s019_w8_the_wake_is_the_first_that_follows_the_last_sleep(self) -> None:
        # An earlier sleep of 10 s (rx 100 and 200) before the one of 40 s (rx 900 and 4000). Wrong reckoning caught:
        # the first will_sleep with the last did_wake (240 s), or the last with the first (negative). Round six (Z2): the
        # figures are the later pair's, 40 s between the notices on the wall and 3.1 s on `rx`: 36.9 s asleep (a reckoning
        # that took the `rx` of the first sleep and the last wake would say 40 - 3.9 = 36.1).
        log = capture.Statement17.session(slept_ms=40_000)
        log.put("event", 100, part=17, tag="sleep", name="will_sleep", wall_ms=1_699_999_000_000)
        log.put("event", 200, part=17, tag="sleep", name="did_wake", wall_ms=1_699_999_010_000)
        out = self.reckon(log)
        self.check(out, 17, "holds", values={"between_notices_s": 40, "asleep_s": 36.9})

    def test_s019_w8_a_part_not_finished_says_that_first(self) -> None:
        # Passes now: the order of the checks, the part's finishing before the measure of the sleep.
        log = capture.Statement17.session(wall=False)
        log.unfinished(17)
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s017 none: part 17 was not finished$", out.said())


if __name__ == "__main__":
    unittest.main()
