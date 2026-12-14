"""Statement 19 for statements 6 and 8 to 18, and for the reckoning's own behaviour: what it says
of a part that is not in the session, of a tree with changes, and of a session it cannot read.

Each session is made up in `f1.py` and worked out by hand in the comments.
"""

from __future__ import annotations

import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from f1 import HARNESS, PLACES, RECKON, Log, ReckonCase, snapshot


def choices(
    log: Log, part: int, tag: str, n: int = 20, wrong: int = 0, withdrawn: int = 0, lifts: list[int] | None = None,
) -> None:
    """`n` choices of one set. The last `withdrawn` are withdrawn and the `wrong` before them
    chose another place. The lift of choice i is 500 + 100 i ms unless `lifts` says; the first
    touch is at 300 ms; the finger landed on the target at once in the even ones; `crossed`
    and `off_tiles` are i mod 3, and `slid` is 1 in every fourth."""
    lifts = lifts or [500 + 100 * i for i in range(n)]
    for i in range(n):
        chosen = "N"
        if i >= n - withdrawn:
            chosen = ""
        elif i >= n - withdrawn - wrong:
            chosen = "E"
        log.put(
            "choice", 1000 + 100 * i, part=part, tag=tag, target="N", chosen=chosen,
            first_on_target=1 if i % 2 == 0 else 0, t_first_ms=300, t_lift_ms=lifts[i], crossed=i % 3,
            slid=1 if i % 4 == 0 else 0, off_tiles=i % 3,
        )


class Statement6(ReckonCase):
    NAMES = [
        "began_before", "moved_before", "ended_before", "began_after", "moved_after", "ended_after",
        "position_share_in_range", "device_width_mm", "device_height_mm", "pointer_moved_held",
        "pointer_moved_free", "seen_pointer",
    ]

    @staticmethod
    def session(
        after=True, outside=False, held=((640, 400),) * 3, free=((640, 400), (700, 400)), before=True, cancel=False
    ) -> Log:
        log = Log().devices()
        if before:
            log.touch_stroke(6, "before", [1, 1, 1], t0=1000)  # down, move, move, up
        if after:
            log.touch_stroke(6, "after", [1, 1, 1], t0=20000)
        if cancel:  # a touch that began and ended in cancel on each side
            log.touch_stroke(6, "before", [0], t0=1600, end="cancel")
            log.touch_stroke(6, "after", [0], t0=20600, end="cancel")
        if outside:
            log.touch_stroke(6, "before", [], t0=1500, x0=1.2)  # one touch, beyond the pad
        for i, (x, y) in enumerate(held):
            log.put("pointer", 2000 + 1000 * i, part=6, tag="held", x=x, y=y, held=1)
        for i, (x, y) in enumerate(free):
            log.put("pointer", 30000 + 1000 * i, part=6, tag="free", x=x, y=y, held=0)
        return log

    def test_s019_s006_holds(self) -> None:
        out = self.reckon(self.session())
        self.check(
            out, 6, "holds", self.NAMES,
            {
                "began_before": 1, "moved_before": 2, "ended_before": 1, "began_after": 1, "moved_after": 2,
                "ended_after": 1, "position_share_in_range": 1.0, "device_width_mm": 128, "device_height_mm": 64,
                "pointer_moved_held": 0, "pointer_moved_free": 60, "seen_pointer": 0,
            },
        )

    def test_s019_s006_a_touch_ended_in_cancel_is_counted_apart_from_those_that_ended(self) -> None:
        out = self.reckon(self.session(cancel=True))
        self.check(
            out, 6, "holds", ["cancelled_before", "cancelled_after"],
            {
                "began_before": 2, "moved_before": 2, "ended_before": 1, "cancelled_before": 1,
                "began_after": 2, "moved_after": 2, "ended_after": 1, "cancelled_after": 1,
            },
        )

    def test_s019_s006_fails_when_touches_arrive_after_the_switch_and_none_before_it(self) -> None:
        out = self.reckon(self.session(before=False))
        self.check(out, 6, "fails", values={"began_before": 0, "began_after": 1, "ended_after": 1})

    def test_s019_s006_a_move_of_one_point_is_not_a_move(self) -> None:
        out = self.reckon(self.session(held=((640, 400), (641, 400), (640, 400))))
        self.check(out, 6, "holds", values={"pointer_moved_held": 1})

    def test_s019_s006_fails_when_no_touch_arrives_after_the_switch(self) -> None:
        out = self.reckon(self.session(after=False))
        self.check(out, 6, "fails", values={"began_before": 1, "began_after": 0})

    def test_s019_s006_fails_when_a_position_is_off_the_pad(self) -> None:
        # Nine touch lines, the ninth at x = 1.2: eight of nine are in range.
        out = self.reckon(self.session(outside=True))
        self.check(out, 6, "fails", values={"position_share_in_range": 8 / 9})

    def test_s019_s006_fails_when_the_pointer_moved_while_the_pad_was_held(self) -> None:
        out = self.reckon(self.session(held=((640, 400), (650, 400), (640, 400))))
        self.check(out, 6, "fails", values={"pointer_moved_held": 10})

    def test_s019_s006_fails_when_the_pointer_did_not_move_when_free(self) -> None:
        for free in (((640, 400), (640, 400)), ((640, 400), (641, 400))):
            with self.subTest(free):
                out = self.reckon(self.session(free=free))
                self.check(out, 6, "fails")

    def test_s019_s006_fails_when_the_owner_saw_the_pointer(self) -> None:
        out = self.reckon(self.session(), answers={"s006_seen": 1})
        self.check(out, 6, "fails", values={"seen_pointer": 1})


class Statement8(ReckonCase):
    NAMES = [
        "latency_own_median_ms", "latency_own_p95_ms", "latency_rust_median_ms", "latency_rust_p95_ms", "lag_seen",
    ]

    @staticmethod
    def session(own_ahead=100, extra=()) -> Log:
        """Five ink lines. The documented path's own clock runs `own_ahead` ms ahead of rx, and delivery to
        Rust takes 4, 6, 4, 8 and 10 ms beyond the fastest (4 ms): so the least of rx minus t is 4 - 100 = -96,
        and the touch's own time brought to the application's clock is t - 96. The frames come 10, 10, 10, 10
        and 100 ms after it. `extra` are further lines of the log (the path's lines of other parts count)."""
        log = Log().devices() if extra else Log()
        log.put("clock", 900, part=8, offset_ms=1234, round_trip_ms=17)
        for k, (latency, delay) in enumerate(zip((10, 10, 10, 10, 100), (4, 6, 4, 8, 10))):
            t = 1000 + own_ahead + 100 * k
            rx = t - own_ahead + delay
            log.put("ink", rx, t, part=8, stroke=1, frame=t - own_ahead + 4 + latency)
        for row in extra:
            log.rows.append(row)
        return log

    def test_s019_s008_holds_when_the_owner_saw_no_lag(self) -> None:
        # From the touch: 10, 10, 10, 10, 100: median 10, 95th percentile at position 3.8: 10 + 0.8 * 90 = 82.
        # From Rust, which had it 0, 2, 0, 4 and 6 ms later than the fastest: 10, 8, 10, 6, 94, sorted 6, 8, 10,
        # 10, 94: median 10, 10 + 0.8 * 84 = 77.2.
        out = self.reckon(self.session())
        self.check(
            out, 8, "holds", self.NAMES,
            {
                "latency_own_median_ms": 10, "latency_own_p95_ms": 82, "latency_rust_median_ms": 10,
                "latency_rust_p95_ms": 77.2, "lag_seen": 0,
            },
        )

    def test_s019_s008_the_note_says_how_the_clocks_were_brought_together(self) -> None:
        out = self.reckon(self.session())
        note = self.result(out, 8).get("note", "").lower()
        for words in ("fastest delivery", "round trip", "screen", "1234", "17"):
            self.assertIn(words, note, f"the note of s008 lacks {words!r}: {note}")

    def test_s019_s008_the_own_clock_is_brought_over_whatever_its_offset(self) -> None:
        # The same session with the documented clock 100 ms behind rx, and with it level: the same figures.
        for ahead in (-100, 0):
            with self.subTest(ahead):
                out = self.reckon(self.session(own_ahead=ahead))
                self.check(out, 8, "holds", values={"latency_own_median_ms": 10, "latency_own_p95_ms": 82})

    def test_s019_s008_the_fastest_delivery_is_the_least_over_all_the_paths_lines_and_only_its_own(self) -> None:
        # A touch line of another part delivered 1 ms faster (rx minus t of -101) moves the offset to -101, and
        # every own latency is 5 ms more than the frame's distance from the brought time: 15 and 105 (median 15,
        # 15 + 0.8 * 90 = 87). A line of the private path that came 500 ms faster does not count.
        touch = {"kind": "touch", "t": 5101, "rx": 5000, "part": 6, "tag": "before", "phase": "down", "stroke": 9,
                 "x": 0.5, "y": 0.5, "resting": 0, "fingers": 1}
        record = bytearray(96)
        struct.pack_into("<f", record, 48, 2.0)
        struct.pack_into("<f", record, 52, 1.0)
        contact = {"kind": "contact", "t": 5500, "rx": 5000, "part": 1, "tag": "light", "scan": 1, "stroke": 8,
                   "x": 0.5, "y": 0.5, "pressure": 1.0, "f48": 2.0, "raw": record.hex()}
        out = self.reckon(self.session(extra=[touch, contact]))
        self.check(out, 8, "holds", values={"latency_own_median_ms": 15, "latency_own_p95_ms": 87})

    def test_s019_s008_fails_when_the_owner_saw_lag(self) -> None:
        out = self.reckon(self.session(), answers={"s008_lag": 1})
        self.check(out, 8, "fails", values={"lag_seen": 1, "latency_own_median_ms": 10})


class Statement9(ReckonCase):
    NAMES = [
        "taps_asked", "taps_reported", "tap_held_median_ms", "tap_held_max_ms", "shift_tap_max_ms", "keys_pressed",
        "keys_same_code", "keys_pressed_us", "keys_same_code_us", "keys_pressed_dvorak", "keys_same_code_dvorak",
        "keys_pressed_pinyin", "keys_same_code_pinyin", "escape_reported", "trial_alert_heard", "alert_sounded",
    ]

    @staticmethod
    def session(unreported_tap=False, wrong_code=False, silent_key=False, silent_escape=False, no_end=False) -> Log:
        log = Log()
        # Twenty taps, nineteen held 100 ms and one 700 ms: median 100 (a mean would be 130), longest 700.
        for i in range(20):
            reported = 0 if (unreported_tap and i == 0) else 1
            log.put("tap", 1000 + 100 * i, part=9, tag="shift", reported=reported, held_ms=700 if i == 19 else 100)
        # Four keys under each of three layouts: twelve, and Escape last.
        t = 5000
        for layout in ("us", "dvorak", "pinyin"):
            for key in ("KeyZ", "Backspace", "KeyQ", "Slash"):
                code = key
                if wrong_code and layout == "dvorak" and key == "KeyZ":
                    code = "KeyY"
                if silent_key and layout == "pinyin" and key == "Slash":
                    code = ""
                log.put("keyhit", t, part=9, tag="keys", layout=layout, key=key, code=code)
                t += 100
        log.put("keyhit", t, part=9, tag="keys", layout="us", key="Escape", code="" if silent_escape else "Escape")
        if not no_end:
            log.put("event", t + 1, part=9, name="write_mode_ended", asked=1, cause="escape")
        return log

    def test_s019_s009_holds(self) -> None:
        out = self.reckon(self.session())
        self.check(
            out, 9, "holds", self.NAMES,
            {
                "taps_asked": 20, "taps_reported": 20, "tap_held_median_ms": 100, "tap_held_max_ms": 700,
                "shift_tap_max_ms": 800, "keys_pressed": 12, "keys_same_code": 12, "keys_pressed_us": 4,
                "keys_same_code_us": 4, "keys_pressed_dvorak": 4, "keys_same_code_dvorak": 4,
                "keys_pressed_pinyin": 4, "keys_same_code_pinyin": 4, "escape_reported": 1, "trial_alert_heard": 1,
                "alert_sounded": 0,
            },
        )

    def test_s019_s009_fails_when_a_tap_is_not_reported(self) -> None:
        out = self.reckon(self.session(unreported_tap=True))
        self.check(out, 9, "fails", values={"taps_reported": 19, "taps_asked": 20})

    def test_s019_s009_fails_when_a_key_has_another_code_under_a_layout(self) -> None:
        out = self.reckon(self.session(wrong_code=True))
        self.check(
            out, 9, "fails",
            values={"keys_same_code": 11, "keys_pressed": 12, "keys_same_code_dvorak": 3, "keys_same_code_us": 4,
                    "keys_same_code_pinyin": 4, "keys_pressed_dvorak": 4},
        )

    def test_s019_s009_fails_when_a_key_is_not_reported(self) -> None:
        out = self.reckon(self.session(silent_key=True))
        self.check(out, 9, "fails", values={"keys_same_code": 11, "keys_same_code_pinyin": 3, "keys_same_code_us": 4})

    def test_s019_s009_fails_when_escape_was_not_heard_by_the_page(self) -> None:
        out = self.reckon(self.session(silent_escape=True))
        self.check(out, 9, "fails", values={"escape_reported": 0, "keys_same_code": 12})

    def test_s019_s009_fails_when_the_page_heard_escape_and_write_mode_did_not_end(self) -> None:
        out = self.reckon(self.session(no_end=True))
        self.check(out, 9, "fails", values={"escape_reported": 0, "keys_same_code": 12})

    def test_s019_s009_fails_when_the_trial_alert_was_not_heard(self) -> None:
        out = self.reckon(self.session(), answers={"s009_trial_alert_heard": 0})
        self.check(out, 9, "fails", values={"trial_alert_heard": 0})

    def test_s019_s009_fails_when_an_alert_sounded(self) -> None:
        out = self.reckon(self.session(), answers={"s009_alert_sounded": 1})
        self.check(out, 9, "fails", values={"alert_sounded": 1})


def ring_log(bad: dict[str, list[str]] | None = None, log: Log | None = None, t: int = 1000) -> Log:
    """Ten rim touches and five inward at each of the eight places. `bad` gives, for a place, the
    modes of its first rim touches: `missing` (an ask with no touch), `resting` (begins resting and
    stays so) or `changed` (begins resting and later is not). Rim touches are 1 mm from the pad's
    edge (3 mm at S), inward ones 16 mm. With `log`, the ring is added to it from rx `t` (a ring takes 12000 ms)."""
    bad = bad or {}
    log = log if log is not None else Log().devices()
    for place in PLACES:
        modes = bad.get(place, [])
        for i in range(10):
            mode = modes[i] if i < len(modes) else "ok"
            tag = f"{place}/rim"
            y = 3 / 64 if place == "S" else 1 / 64
            if mode == "missing":
                log.put("ask", t, part=10, tag=tag, stroke=-1)
            else:
                if mode == "ok":
                    sid = log.touch_stroke(10, tag, [], t0=t, x0=0.5, y=y)
                elif mode == "resting":
                    sid = log.touch_stroke(10, tag, [], t0=t, x0=0.5, y=y, resting=1)
                else:
                    sid = log.touch_stroke(10, tag, [0], t0=t, x0=0.5, y=y, resting=1, resting_after=0)
                log.put("ask", t, part=10, tag=tag, stroke=sid)
            t += 100
        for _ in range(5):
            sid = log.touch_stroke(10, f"{place}/inward", [], t0=t, x0=0.5, y=0.25)
            log.put("ask", t, part=10, tag=f"{place}/inward", stroke=sid)
            t += 100
    return log


class Statement10(ReckonCase):
    NAMES = [
        f"{place}_{name}"
        for place in PLACES
        for name in ("rim_not_resting", "rim_missing", "rim_changed", "edge_min_mm", "inward_not_resting")
    ] + ["rim_bad_total"]

    def test_s019_s010_holds_with_two_bad_touches_in_two_places(self) -> None:
        out = self.reckon(ring_log({"NE": ["missing"], "W": ["resting"]}))
        self.check(
            out, 10, "holds", self.NAMES,
            {
                "NE_rim_not_resting": 9, "NE_rim_missing": 1, "NE_rim_changed": 0,
                "W_rim_not_resting": 9, "W_rim_missing": 0, "W_rim_changed": 0,
                "N_rim_not_resting": 10, "N_edge_min_mm": 1, "S_edge_min_mm": 3, "S_inward_not_resting": 5,
                "N_inward_not_resting": 5, "rim_bad_total": 2,
            },
        )

    def test_s019_s010_fails_with_three_bad_touches_in_three_places(self) -> None:
        out = self.reckon(ring_log({"NE": ["missing"], "W": ["resting"], "SE": ["changed"]}))
        self.check(out, 10, "fails", values={"rim_bad_total": 3, "SE_rim_changed": 1, "SE_rim_not_resting": 9})

    def test_s019_s010_fails_when_one_place_has_two(self) -> None:
        out = self.reckon(ring_log({"W": ["resting", "resting"]}))
        self.check(out, 10, "fails", values={"rim_bad_total": 2, "W_rim_not_resting": 8})

    def test_s019_s010_fails_with_two_missing_in_one_place(self) -> None:
        out = self.reckon(ring_log({"E": ["missing", "missing"]}))
        self.check(out, 10, "fails", values={"E_rim_missing": 2})


class Statement11(ReckonCase):
    SETS = ("ring_min", "ring_full", "rows")

    @classmethod
    def session(cls, **faults: dict) -> Log:
        """Each set 20 choices. ring_full has one withdrawn (the last), which still leaves 19 of 20."""
        log = Log()
        for tag in cls.SETS:
            options = {"withdrawn": 1} if tag == "ring_full" else {}
            options.update(faults.get(tag, {}))
            choices(log, 11, tag, **options)
        log.put("layout", 900, part=11, tag="rows", row_height_pt=74.5)
        return log

    def test_s019_s011_holds(self) -> None:
        # Lifts 500 to 2400: median 1450, the 90th percentile at position 17.1 between 2200 and 2300: 2210.
        names = [f"{tag}_{name}" for tag in self.SETS for name in (
            "choices", "right", "withdrawn", "first_on_target_share", "first_touch_median_ms", "lift_median_ms",
            "lift_p90_ms")] + ["rows_place_height_pt"]
        out = self.reckon(self.session())
        self.check(
            out, 11, "holds", names,
            {
                "ring_min_choices": 20, "ring_min_right": 20, "ring_min_withdrawn": 0,
                "ring_min_first_on_target_share": 0.5, "ring_min_first_touch_median_ms": 300,
                "ring_min_lift_median_ms": 1450, "ring_min_lift_p90_ms": 2210,
                "ring_full_right": 19, "ring_full_withdrawn": 1, "rows_place_height_pt": 74.5,
            },
        )

    def test_s019_s011_fails_when_a_set_is_under_95_in_100_right(self) -> None:
        # One wrong and one withdrawn: 18 of 20.
        for tag in self.SETS:
            with self.subTest(tag):
                out = self.reckon(self.session(**{tag: {"wrong": 1, "withdrawn": 1}}))
                self.check(out, 11, "fails", values={f"{tag}_right": 18})

    def test_s019_s011_fails_when_a_median_to_the_lift_is_not_under_1500(self) -> None:
        # Lifts 550 to 2450: the median is exactly 1500, which is not under it.
        for tag in self.SETS:
            with self.subTest(tag):
                lifts = [550 + 100 * i for i in range(20)]
                out = self.reckon(self.session(**{tag: {"lifts": lifts, "withdrawn": 0}}))
                self.check(out, 11, "fails", values={f"{tag}_lift_median_ms": 1500})


    def test_s019_s011_the_times_are_over_the_choices_that_were_made(self) -> None:
        # The withdrawn choice of ring_full has a lift of 99999 ms: the 19 made ones, 500 to 2300, have the
        # median 1400 and the 90th percentile at position 16.2 between 2100 and 2200: 2120. (Over all twenty
        # the median would be 1450.)
        lifts = [500 + 100 * i for i in range(19)] + [99999]
        out = self.reckon(self.session(ring_full={"withdrawn": 1, "lifts": lifts}))
        self.check(
            out, 11, "holds",
            values={"ring_full_choices": 20, "ring_full_right": 19, "ring_full_lift_median_ms": 1400,
                    "ring_full_lift_p90_ms": 2120},
        )

    def test_s019_s011_one_slow_choice_moves_a_median_little_and_a_mean_much(self) -> None:
        # Nineteen lifts of 500 to 2300 and one of 60000: the median is 1450, under 1500 (the mean, 4330, is not).
        lifts = [500 + 100 * i for i in range(19)] + [60000]
        for tag in self.SETS:
            with self.subTest(tag):
                out = self.reckon(self.session(**{tag: {"lifts": lifts, "withdrawn": 0}}))
                self.check(out, 11, "holds", values={f"{tag}_lift_median_ms": 1450})


class Statement12(ReckonCase):
    SIZES = ("min", "full")

    @classmethod
    def session(cls, **faults: dict) -> Log:
        log = Log()
        for size in cls.SIZES:
            options = dict(faults.get(size, {}))
            choices(log, 12, size, **options)
            # An earlier layout of the tag (the stage's size was another then) is not the one that stands: the last is.
            log.put("layout", 800, part=12, tag=size, char_height_pt=15.0, word_width_mm=8.0, face="Songti SC")
            log.put("layout", 900, part=12, tag=size, char_height_pt=17.5 if size == "min" else 26.0,
                    word_width_mm=9.5 if size == "min" else 12.25, face="Songti SC")
        return log

    def test_s019_s012_holds(self) -> None:
        # crossed is i mod 3: seven 0, seven 1, six 2, median 1.
        names = [f"{s}_{name}" for s in self.SIZES for name in (
            "choices", "right", "first_on_target_share", "words_crossed_median", "time_median_ms", "time_p90_ms",
            "char_height_pt", "word_width_mm")]
        out = self.reckon(self.session())
        self.check(
            out, 12, "holds", names,
            {
                "min_choices": 20, "min_right": 20, "full_right": 20, "min_first_on_target_share": 0.5,
                "min_words_crossed_median": 1, "min_time_median_ms": 1450, "min_time_p90_ms": 2210,
                "min_char_height_pt": 17.5, "full_char_height_pt": 26, "min_word_width_mm": 9.5,
                "full_word_width_mm": 12.25,
            },
        )
        # The one `word_width_mm` of the form before round five is replaced by the two (W6).
        self.assertNotIn("word_width_mm", self.result(out, 12)["numbers"])

    def test_s019_s012_the_note_quotes_the_face_the_paragraph_was_set_in(self) -> None:
        out = self.reckon(self.session())
        note = self.result(out, 12).get("note", "")
        self.assertIn("Songti SC", note, f"the note of s012 lacks the face: {note!r}")

    def test_s019_s012_holds_at_exactly_90_in_100_right(self) -> None:
        out = self.reckon(self.session(min={"wrong": 2}, full={"wrong": 2}))
        self.check(out, 12, "holds", values={"min_right": 18, "full_right": 18})

    def test_s019_s012_fails_when_a_size_is_under_90_in_100_right(self) -> None:
        for size in self.SIZES:
            with self.subTest(size):
                out = self.reckon(self.session(**{size: {"wrong": 3}}))
                self.check(out, 12, "fails", values={f"{size}_right": 17})

    def test_s019_s012_fails_when_a_median_time_is_not_under_3000(self) -> None:
        # Lifts 2050 to 3950: the median is exactly 3000.
        for size in self.SIZES:
            with self.subTest(size):
                lifts = [2050 + 100 * i for i in range(20)]
                out = self.reckon(self.session(**{size: {"lifts": lifts}}))
                self.check(out, 12, "fails", values={f"{size}_time_median_ms": 3000})


    def test_s019_s012_the_times_are_over_the_choices_that_were_made(self) -> None:
        # One withdrawn, with a lift of 99999: the made ones are 500 to 2300, a median of 1400. And 19 of 20
        # right.
        lifts = [500 + 100 * i for i in range(19)] + [99999]
        out = self.reckon(self.session(min={"withdrawn": 1, "lifts": lifts}))
        self.check(out, 12, "holds", values={"min_choices": 20, "min_right": 19, "min_time_median_ms": 1400})

    def test_s019_s012_one_slow_choice_moves_a_median_little_and_a_mean_much(self) -> None:
        lifts = [500 + 100 * i for i in range(19)] + [60000]
        for size in self.SIZES:
            with self.subTest(size):
                out = self.reckon(self.session(**{size: {"lifts": lifts}}))
                self.check(out, 12, "holds", values={f"{size}_time_median_ms": 1450})


class Statement13(ReckonCase):
    TAGS = ("mm_small", "px_small", "mm_double", "px_double")

    @classmethod
    def session(cls, **faults: dict) -> Log:
        log = Log()
        for tag in cls.TAGS:
            options: dict = {}
            if tag == "mm_double":  # the larger sides may fail without changing the verdict
                options = {"wrong": 10, "lifts": [9999] * 20}
            options.update(faults.get(tag, {}))
            choices(log, 13, tag, **options)
            log.put(
                "layout", 900, part=13, tag=tag, tile_side_mm=2.6 if tag == "mm_small" else 5.2,
                stage_width_pt=1400, stage_height_pt=870,
            )
        return log

    def test_s019_s013_holds_though_the_larger_sides_fail(self) -> None:
        # slid is 1 in i = 0, 4, ... 16: five of 20. off_tiles is i mod 3: median 1.
        names = [f"{t}_{name}" for t in self.TAGS for name in (
            "choices", "right", "slid_share", "off_tiles_median", "time_median_ms", "tile_side_mm",
            "stage_width_pt", "stage_height_pt")]
        out = self.reckon(self.session())
        self.check(
            out, 13, "holds", names,
            {
                "mm_small_choices": 20, "mm_small_right": 20, "mm_small_slid_share": 0.25,
                "mm_small_off_tiles_median": 1, "mm_small_time_median_ms": 1450, "mm_small_tile_side_mm": 2.6,
                "px_small_right": 20, "mm_double_right": 10, "mm_double_time_median_ms": 9999,
                "mm_small_stage_width_pt": 1400, "mm_small_stage_height_pt": 870,
            },
        )

    def test_s019_s013_holds_at_exactly_90_in_100_right(self) -> None:
        out = self.reckon(self.session(mm_small={"wrong": 2}, px_small={"wrong": 2}))
        self.check(out, 13, "holds", values={"mm_small_right": 18, "px_small_right": 18})

    def test_s019_s013_fails_when_a_smaller_side_is_under_90_in_100_right(self) -> None:
        for tag in ("mm_small", "px_small"):
            with self.subTest(tag):
                out = self.reckon(self.session(**{tag: {"wrong": 3}}))
                self.check(out, 13, "fails", values={f"{tag}_right": 17})

    def test_s019_s013_fails_when_a_smaller_side_has_a_median_time_of_3000(self) -> None:
        for tag in ("mm_small", "px_small"):
            with self.subTest(tag):
                lifts = [2050 + 100 * i for i in range(20)]
                out = self.reckon(self.session(**{tag: {"lifts": lifts}}))
                self.check(out, 13, "fails", values={f"{tag}_time_median_ms": 3000})


    def test_s019_s013_the_times_are_over_the_choices_that_were_made(self) -> None:
        lifts = [500 + 100 * i for i in range(19)] + [99999]
        out = self.reckon(self.session(mm_small={"withdrawn": 1, "lifts": lifts}))
        self.check(out, 13, "holds", values={"mm_small_choices": 20, "mm_small_right": 19, "mm_small_time_median_ms": 1400})

    def test_s019_s013_one_slow_choice_moves_a_median_little_and_a_mean_much(self) -> None:
        lifts = [500 + 100 * i for i in range(19)] + [60000]
        for tag in ("mm_small", "px_small"):
            with self.subTest(tag):
                out = self.reckon(self.session(**{tag: {"lifts": lifts}}))
                self.check(out, 13, "holds", values={f"{tag}_time_median_ms": 1450})


class Statement14(ReckonCase):
    @staticmethod
    def session(no_scroll: int | None = None, no_magnify: int | None = None) -> Log:
        """Slide i gives i + 2 scroll events, pinch i gives i + 2 magnify events. The first slide's last
        scroll and the third's last two came after the lift: three. One touch ended in cancel."""
        log = Log()
        t = 1000
        for i in range(1, 6):
            log.put("ask", t, part=14, tag=f"slide{i}", stroke=-1)
            count = 0 if no_scroll == i else i + 2
            for k in range(count):
                late = (i == 1 and k == count - 1) or (i == 3 and k >= count - 2)
                log.put("scroll", t + 10 + k, part=14, tag=f"slide{i}", after_lift=1 if late else 0)
            t += 1000
        for i in range(1, 6):
            log.put("ask", t, part=14, tag=f"pinch{i}", stroke=-1)
            count = 0 if no_magnify == i else i + 2
            for k in range(count):
                log.put("magnify", t + 10 + k, part=14, tag=f"pinch{i}")
            t += 1000
        log.touch_stroke(14, "slide2", [1], t0=t, end="cancel", fingers=2)
        return log

    def test_s019_s014_holds(self) -> None:
        names = [f"slide{i}_scroll" for i in range(1, 6)] + [f"pinch{i}_magnify" for i in range(1, 6)]
        out = self.reckon(self.session())
        self.check(
            out, 14, "holds", names + ["scroll_after_lift", "second_finger_cancels"],
            {
                "slide1_scroll": 3, "slide2_scroll": 4, "slide5_scroll": 7, "pinch1_magnify": 3, "pinch4_magnify": 6,
                "scroll_after_lift": 3, "second_finger_cancels": 1,
            },
        )

    def test_s019_s014_fails_when_a_slide_gives_no_scroll(self) -> None:
        out = self.reckon(self.session(no_scroll=3))
        self.check(out, 14, "fails", values={"slide3_scroll": 0, "slide2_scroll": 4})

    def test_s019_s014_fails_when_a_pinch_gives_no_magnify(self) -> None:
        out = self.reckon(self.session(no_magnify=2))
        self.check(out, 14, "fails", values={"pinch2_magnify": 0, "pinch1_magnify": 3})


class Statement15(ReckonCase):
    MINUTE = 60000

    @classmethod
    def session(cls, minutes=10, skip=None, move=0, unasked=False, begin=1000, into=30000, log=None) -> Log:
        """A part from rx `begin` for `minutes` minutes; a touch `into` ms into each minute but `skip`; the pointer
        read at (500, 300) and once at (500 + move, 300); four prompts, three answered. With `log`, the part is
        added to it."""
        log = log if log is not None else Log().devices()
        log.put("mark", begin, part=15, name="begin")
        for k in range(minutes):
            if k != skip:
                log.touch_stroke(15, "loop", [0], t0=begin + cls.MINUTE * k + into)
        for k, shift in enumerate((0, 0, move, 0)):
            log.put("pointer", begin + 100000 * (k + 1), part=15, tag="loop", x=500 + shift, y=300, held=1)
        for k in range(4):
            log.put("ask", begin + 150000 * (k + 1), part=15, tag="prompt", stroke=-1, answered=0 if k == 3 else 1)
        if unasked:
            log.put("event", begin + 300000, part=15, name="write_mode_ended", asked=0, cause="focus")
        log.put("event", begin + cls.MINUTE * minutes, part=15, name="write_mode_ended", asked=1, cause="end")
        log.put("mark", begin + cls.MINUTE * minutes, part=15, name="end")
        return log

    NAMES = [
        "minutes_held", "pointer_moved_max", "minutes_with_touch", "prompts_asked", "prompts_answered",
        "unasked_ends", "pointer_seen",
    ]

    def test_s019_s015_holds(self) -> None:
        out = self.reckon(self.session())
        self.check(
            out, 15, "holds", self.NAMES,
            {
                "minutes_held": 10, "pointer_moved_max": 0, "minutes_with_touch": 10, "prompts_asked": 4,
                "prompts_answered": 3, "unasked_ends": 0, "pointer_seen": 0,
            },
        )

    def test_s019_s015_minutes_are_counted_from_the_beginning_of_the_part(self) -> None:
        # The part begins at rx 45000, so a touch 20 s into each minute is at 65000 + 60000 k: in the minutes 1
        # to 10 of the session's clock, but in each of the minutes 0 to 9 of the part.
        out = self.reckon(self.session(begin=45000, into=20000))
        self.check(out, 15, "holds", values={"minutes_held": 10, "minutes_with_touch": 10})

    def test_s019_s015_fails_when_the_ten_minutes_do_not_pass(self) -> None:
        out = self.reckon(self.session(minutes=9))
        self.check(out, 15, "fails", values={"minutes_held": 9, "minutes_with_touch": 9})

    def test_s019_s015_fails_when_the_pointer_moved(self) -> None:
        out = self.reckon(self.session(move=10))
        self.check(out, 15, "fails", values={"pointer_moved_max": 10})

    def test_s019_s015_fails_when_write_mode_ended_unasked(self) -> None:
        out = self.reckon(self.session(unasked=True))
        self.check(out, 15, "fails", values={"unasked_ends": 1})

    def after_the_end_mark(self, log: Log, rx: int, asked: int = 0, cause: str = "idle") -> Log:
        """An end of write mode that stands after the `end` mark (at `begin` 1000 the mark is at rx 601000): the owner
        was slow to answer the question that the page asks with the pad still held."""
        log.put("event", rx, part=15, name="write_mode_ended", asked=asked, cause=cause)
        return log

    def test_s019_x5_an_idle_end_after_the_end_mark_is_outside_the_rule(self) -> None:
        # The ten minutes were whole and the question waited longer than the idle minute: an end with `asked` 0 at rx
        # 661000, a minute after the mark, then the asked end that follows the answer. Wrong reckoning caught: counting
        # every end with `asked` 0 as unasked (the rule would fail by 1), or counting the asked end after the mark.
        log = self.after_the_end_mark(self.session(), 661000)
        self.after_the_end_mark(log, 670000, asked=1, cause="end")
        out = self.reckon(log)
        self.check(
            out, 15, "holds", self.NAMES + ["ends_after_end_mark"], {"unasked_ends": 0, "ends_after_end_mark": 1},
        )

    def test_s019_x5_an_unasked_end_before_the_mark_still_fails_and_one_after_it_is_counted_apart(self) -> None:
        # One end with `asked` 0 at rx 301000 (before the mark) and one at 661000 (after it). Wrong reckoning caught:
        # taking both as unasked (2), or only the later one.
        log = self.after_the_end_mark(self.session(unasked=True), 661000)
        out = self.reckon(log)
        self.check(out, 15, "fails", values={"unasked_ends": 1, "ends_after_end_mark": 1})

    def test_s019_x5_with_no_end_after_the_mark_the_number_is_there_and_nought(self) -> None:
        out = self.reckon(self.session())
        self.check(out, 15, "holds", ["ends_after_end_mark"], {"ends_after_end_mark": 0, "unasked_ends": 0})

    def test_s019_s015_fails_when_a_minute_has_no_touch(self) -> None:
        out = self.reckon(self.session(skip=4))
        self.check(out, 15, "fails", values={"minutes_with_touch": 9, "minutes_held": 10})

    def test_s019_s015_fails_when_the_owner_saw_the_pointer(self) -> None:
        out = self.reckon(self.session(), answers={"s015_seen": 1})
        self.check(out, 15, "fails", values={"pointer_seen": 1})


class Statement16(ReckonCase):
    KINDS = ("move", "resize", "full_in", "full_out")

    @classmethod
    def session(cls, missing=None, off=None, half=None, twice=None, unasked=False) -> Log:
        """Two touches asked after each kind of change, each arriving (the second of kind `half` does not,
        both of kind `missing` do not); the pointer read once, parked at the middle (500, 300), or `off` kind 24
        and 32 points away from it (a distance of 40); for kind `twice` read twice, first 40 away, then at the
        middle."""
        log = Log().devices()
        t = 1000
        for kind in cls.KINDS:
            for k in range(2):
                if kind == missing or (kind == half and k == 1):
                    log.put("ask", t, part=16, tag=kind, stroke=-1)
                else:
                    sid = log.touch_stroke(16, kind, [], t0=t)
                    log.put("ask", t, part=16, tag=kind, stroke=sid)
                t += 500
            offsets = [(24, 32), (0, 0)] if kind == twice else [(24, 32) if kind == off else (0, 0)]
            for dx, dy in offsets:
                log.put("pointer", t, part=16, tag=kind, x=500 + dx, y=300 + dy, cx=500, cy=300)
                t += 500
        if unasked:
            log.put("event", t, part=16, tag="move", name="write_mode_ended", asked=0, cause="focus")
        return log

    NAMES = (
        [f"{k}_{n}" for k in KINDS for n in ("asked", "arrived", "parked_distance_pt")]
        + ["unasked_ends", "pointer_flashed"]
    )

    def test_s019_s016_holds(self) -> None:
        out = self.reckon(self.session())
        self.check(
            out, 16, "holds", self.NAMES,
            {
                "move_asked": 2, "move_arrived": 2, "resize_parked_distance_pt": 0, "full_out_arrived": 2,
                "unasked_ends": 0, "pointer_flashed": 0,
            },
        )

    def test_s019_s016_fails_when_no_touch_arrives_after_a_change(self) -> None:
        out = self.reckon(self.session(missing="full_in"))
        self.check(out, 16, "fails", values={"full_in_asked": 2, "full_in_arrived": 0, "move_arrived": 2})

    def test_s019_s016_fails_when_one_of_two_touches_asked_does_not_arrive(self) -> None:
        out = self.reckon(self.session(half="resize"))
        self.check(out, 16, "fails", values={"resize_asked": 2, "resize_arrived": 1, "move_arrived": 2})

    def test_s019_s016_fails_when_the_pointer_is_not_parked_again_at_the_middle(self) -> None:
        out = self.reckon(self.session(off="resize"))
        self.check(out, 16, "fails", values={"resize_parked_distance_pt": 40, "move_parked_distance_pt": 0})

    def test_s019_s016_the_greatest_distance_of_a_kind_is_the_one_kept(self) -> None:
        # Read twice after one kind of change, the first 40 points off the middle and the second at it.
        out = self.reckon(self.session(twice="full_out"))
        self.check(out, 16, "fails", values={"full_out_parked_distance_pt": 40, "full_in_parked_distance_pt": 0})

    def test_s019_s016_counts_the_times_write_mode_ended_unasked(self) -> None:
        out = self.reckon(self.session(unasked=True))
        data = self.result(out, 16)
        self.assertEqual(data["numbers"].get("unasked_ends"), 1)

    def test_s019_s016_an_end_not_asked_for_is_a_number_outside_the_rule(self) -> None:
        # Wrong reckoning caught: failing the rule on unasked_ends alone. Every touch arrives, so it holds.
        out = self.reckon(self.session(unasked=True))
        self.check(out, 16, "holds", values={"unasked_ends": 1})

    def test_s019_s016_an_end_not_asked_for_fails_by_the_touches_that_do_not_arrive(self) -> None:
        # The pad was lost at the end, so the touches asked for after the next change do not arrive.
        out = self.reckon(self.session(unasked=True, missing="resize"))
        self.check(out, 16, "fails", values={"unasked_ends": 1, "resize_arrived": 0})

    @classmethod
    def with_frames(cls, kind, frames, plain=()) -> Log:
        """The session at its best (every kind read once at the middle (500, 300)), with `frames` for `kind`: pairs
        of (rx, (x, y)) put as readings with `per_frame` 1 and the same `cx`, `cy`; and `plain` ones the same
        without it, as (rx, (x, y), per_frame or None)."""
        log = cls.session()
        for rx, (x, y) in frames:
            log.put("pointer", rx, part=16, tag=kind, x=x, y=y, cx=500, cy=300, per_frame=1)
        for rx, (x, y), flag in plain:
            extra = {} if flag is None else {"per_frame": flag}
            log.put("pointer", rx, part=16, tag=kind, x=x, y=y, cx=500, cy=300, **extra)
        return log

    def test_s019_s016_a_reading_at_a_frame_far_from_the_middle_is_outside_the_rule(self) -> None:
        # W7: the pointer stands where it was parked before until the move that parks it again. Distances from
        # (500, 300): 400, 200, 0.5 (a reading at 500.3, 300.4), 300. The first is at rx 10000, the first within 1
        # at 10250. Wrong reckoning caught: failing the rule (or the parked distance) on a reading at a frame.
        frames = [
            (10000, (900, 300)), (10100, (700, 300)), (10250, (500.3, 300.4)), (10300, (800, 300)),
        ]
        out = self.reckon(self.with_frames("resize", frames))
        self.check(
            out, 16, "holds",
            [f"{k}_{n}" for k in self.KINDS for n in ("frame_distance_max_pt", "reparked_ms")],
            {
                "resize_parked_distance_pt": 0, "resize_frame_distance_max_pt": 400, "resize_reparked_ms": 250,
                "move_parked_distance_pt": 0,
            },
        )

    def test_s019_s016_a_kind_with_no_reading_at_a_frame_has_no_distance_and_no_reparking(self) -> None:
        out = self.reckon(self.with_frames("resize", [(10000, (900, 300))]))
        self.check(
            out, 16, "holds", values={
                "move_frame_distance_max_pt": 0, "move_reparked_ms": -1,
                "full_out_frame_distance_max_pt": 0, "full_out_reparked_ms": -1,
            },
        )

    def test_s019_s016_reparked_is_0_where_the_first_reading_at_a_frame_is_already_within_1(self) -> None:
        # The later readings are far, and the number is still 0: it is the first that counts.
        frames = [(10000, (500.3, 300.4)), (10100, (700, 300)), (10200, (500, 300))]
        out = self.reckon(self.with_frames("full_in", frames))
        self.check(
            out, 16, "holds",
            values={"full_in_reparked_ms": 0, "full_in_frame_distance_max_pt": 200, "full_in_parked_distance_pt": 0},
        )

    def test_s019_s016_reparked_is_minus_1_where_no_reading_at_a_frame_is_within_1(self) -> None:
        frames = [(10000, (600, 300)), (10100, (700, 300)), (10200, (500, 303))]
        out = self.reckon(self.with_frames("move", frames))
        self.check(out, 16, "holds", values={"move_reparked_ms": -1, "move_frame_distance_max_pt": 200})

    def test_s019_s016_reparked_counts_from_the_first_reading_at_a_frame_of_the_tag(self) -> None:
        # Other kinds' readings at frames are not the tag's: the first of `full_out` is at 20000, of `move` at 10000.
        log = self.with_frames("move", [(10000, (700, 300)), (10040, (500, 300))])
        for rx, xy in ((20000, (650, 300)), (20500, (500, 300))):
            log.put("pointer", rx, part=16, tag="full_out", x=xy[0], y=xy[1], cx=500, cy=300, per_frame=1)
        out = self.reckon(log)
        self.check(
            out, 16, "holds",
            values={
                "move_reparked_ms": 40, "move_frame_distance_max_pt": 200,
                "full_out_reparked_ms": 500, "full_out_frame_distance_max_pt": 150,
            },
        )

    def test_s019_s016_a_reading_that_is_not_at_a_frame_far_from_the_middle_still_fails(self) -> None:
        # `per_frame` 0 and an absent `per_frame` are both readings of the parked distance.
        for flag in (0, None):
            with self.subTest(per_frame=flag):
                log = self.with_frames("resize", [(10000, (700, 300))], plain=[(11000, (500, 340), flag)])
                out = self.reckon(log)
                self.check(
                    out, 16, "fails",
                    values={"resize_parked_distance_pt": 40, "resize_frame_distance_max_pt": 200},
                )

    def test_s019_s016_fails_when_the_pointer_flashed_after_any_change(self) -> None:
        # W7: the page asks after each of the four changes, and `pointer_flashed` is 1 when any answer is 1.
        for kind in self.KINDS:
            with self.subTest(kind):
                out = self.reckon(self.session(), answers={f"s016_flash_{kind}": 1})
                self.check(
                    out, 16, "fails",
                    [f"flash_{k}" for k in self.KINDS],
                    {"pointer_flashed": 1, **{f"flash_{k}": 1 if k == kind else 0 for k in self.KINDS}},
                )


class Statement17(ReckonCase):
    NAMES = ["ended_at_sleep", "pointer_moved_after_wake", "seen_moving", "touches_arrived", "asleep_s"]

    @staticmethod
    def session(ended=True, move=(30, 40), touches=True, slept_ms=60_000, wall=True, rx=(900, 4000)) -> Log:
        """The notices `slept_ms` apart by the wall clock and `rx` apart by the machine's own (`rx` stops in sleep, so
        the difference of the two is what the machine slept: by default 60 s on the wall and 3.1 s on `rx`, 56.9 s
        asleep); with `wall` False the two lines have no `wall_ms`. The readings after waking and the touch follow the
        second notice by the same times whatever `rx` it has."""
        log = Log().devices()
        walls = (lambda ms: {"wall_ms": 1_700_000_000_000 + ms}) if wall else (lambda ms: {})
        log.put("event", rx[0], part=17, tag="sleep", name="will_sleep", **walls(0))
        log.put("event", rx[1], part=17, tag="sleep", name="did_wake", **walls(slept_ms))
        if ended:
            log.put("event", rx[0] + 100, part=17, name="write_mode_ended", asked=0, cause="sleep")
        for k, (dx, dy) in enumerate(((0, 0), move, move)):
            log.put("pointer", rx[1] + 1000 + 1000 * k, part=17, tag="wake", x=100 + dx, y=100 + dy, held=0)
        if touches:
            log.touch_stroke(17, "retaken", [1], t0=rx[1] + 16000)
        return log

    def test_s019_s017_holds(self) -> None:
        # Round six (Z2): `asleep_s` is 56.9, the 60 s between the notices on the wall less the 3.1 s that `rx` ran (it was 60,
        # the wall time between the notices, in round five).
        out = self.reckon(self.session())
        self.check(
            out, 17, "holds", self.NAMES,
            {
                "ended_at_sleep": 1, "pointer_moved_after_wake": 50, "seen_moving": 1, "touches_arrived": 1,
                "asleep_s": 56.9,
            },
        )

    def test_s019_s017_fails_when_write_mode_did_not_end(self) -> None:
        out = self.reckon(self.session(ended=False))
        self.check(out, 17, "fails", values={"ended_at_sleep": 0})

    def test_s019_s017_fails_when_the_pointer_did_not_move(self) -> None:
        out = self.reckon(self.session(move=(0, 0)))
        self.check(out, 17, "fails", values={"pointer_moved_after_wake": 0})

    def test_s019_s017_fails_when_the_owner_could_not_see_it_move(self) -> None:
        out = self.reckon(self.session(), answers={"s017_seen_moving": 0})
        self.check(out, 17, "fails", values={"seen_moving": 0})

    def test_s019_s017_fails_when_no_touch_arrives_once_the_pad_is_taken(self) -> None:
        out = self.reckon(self.session(touches=False))
        self.check(out, 17, "fails", values={"touches_arrived": 0})


class Statement18(ReckonCase):
    RUNS = ("ring", "stroke", "unplanned1")
    NAMES = [
        f"{run}_{name}" for run in RUNS for name in
        ("pointer_moved", "pointer_moved_after_help", "watcher_helped", "watcher_worked", "seen_moving")
    ] + ["unplanned_samples"]

    @staticmethod
    def session(
        ring_move=(60, 80), stroke_move=(30, 40), unplanned_move=(20, 0), helped=None, only=None, help_moves=(70, 0)
    ) -> Log:
        """After each kill the pointer is read at the run's base point, then twice `move` away: the ring run
        moves 100 points, the stroke run 50, the crash nobody planned 20. Where the watcher helped, that is
        logged 5 s after the kill and followed by two readings, the second `help_moves` away from the first."""
        log = Log().devices()
        for run, move, base, start in (
            ("ring", ring_move, 100, 10000), ("stroke", stroke_move, 200, 30000), ("unplanned1", unplanned_move, 300, 50000),
        ):
            if only and run != only and run != "unplanned1":
                continue
            for k, (dx, dy) in enumerate(((0, 0), move, move)):
                log.put("pointer", start + 1000 * k, part=18, tag=run, x=base + dx, y=base + dy, held=0)
            if helped == run:
                log.put("event", start + 5000, part=18, tag=run, name="watcher_helped", worked=1)
                for k, (dx, dy) in enumerate(((0, 0), help_moves)):
                    log.put("pointer", start + 6000 + 1000 * k, part=18, tag=run, x=base + dx, y=base + dy, held=0)
        log.put("event", 49000, part=18, tag="unplanned1", name="crash_unplanned")
        return log

    def test_s019_s018_holds(self) -> None:
        out = self.reckon(self.session())
        self.check(
            out, 18, "holds", self.NAMES,
            {
                "ring_pointer_moved": 100, "stroke_pointer_moved": 50, "ring_pointer_moved_after_help": 0,
                "ring_watcher_helped": 0, "ring_watcher_worked": 0, "stroke_watcher_helped": 0,
                "ring_seen_moving": 1, "stroke_seen_moving": 1, "unplanned_samples": 1,
                "unplanned1_pointer_moved": 20, "unplanned1_pointer_moved_after_help": 0,
                "unplanned1_watcher_helped": 0, "unplanned1_watcher_worked": 0, "unplanned1_seen_moving": 1,
            },
        )

    def test_s019_s018_a_crash_nobody_planned_is_a_further_sample_not_in_the_rule(self) -> None:
        out = self.reckon(
            self.session(unplanned_move=(0, 0)), answers={"s018_unplanned1_seen_moving": 0},
        )
        self.check(
            out, 18, "holds", values={"unplanned1_pointer_moved": 0, "unplanned1_seen_moving": 0, "unplanned_samples": 1},
        )

    def test_s019_s018_fails_when_the_pointer_did_not_move_after_a_kill(self) -> None:
        for run in ("ring", "stroke"):
            with self.subTest(run):
                out = self.reckon(self.session(**{f"{run}_move": (0, 0)}))
                self.check(out, 18, "fails", values={f"{run}_pointer_moved": 0})

    def test_s019_s018_the_pointer_moved_is_over_the_readings_before_the_watcher_helped(self) -> None:
        # The pointer did not move for the first ten seconds, the watcher helped, and the readings after it are
        # 70 points apart: R_pointer_moved is 0, and the 70 is kept beside it.
        for run in ("ring", "stroke"):
            with self.subTest(run):
                out = self.reckon(self.session(helped=run, **{f"{run}_move": (0, 0)}))
                self.check(
                    out, 18, "fails",
                    values={f"{run}_pointer_moved": 0, f"{run}_pointer_moved_after_help": 70,
                            f"{run}_watcher_helped": 1, f"{run}_watcher_worked": 1},
                )

    def test_s019_s018_fails_when_the_watcher_had_to_help_even_if_the_pointer_moved_before(self) -> None:
        for run in ("ring", "stroke"):
            with self.subTest(run):
                out = self.reckon(self.session(helped=run))
                self.check(out, 18, "fails", values={f"{run}_watcher_helped": 1, f"{run}_pointer_moved": 100 if run == "ring" else 50})

    def test_s019_s018_fails_when_the_owner_could_not_see_the_pointer(self) -> None:
        for run in ("ring", "stroke"):
            with self.subTest(run):
                out = self.reckon(self.session(), answers={f"s018_{run}_seen_moving": 0})
                self.check(out, 18, "fails", values={f"{run}_seen_moving": 0})

    def test_s019_s018_gives_no_result_with_one_run_only(self) -> None:
        out = self.reckon(self.session(only="ring"))
        self.assertFalse(out.has(18), out.said())
        self.assertRegex(out.stdout, r"(?m)^s018 none\b")


class TheReckoning(ReckonCase):
    """What the reckoning does whatever the statement."""

    def test_s019_a_part_that_is_not_in_the_session_gives_no_result_and_says_so(self) -> None:
        out = self.reckon(Statement6.session())
        self.says(out, 6, "holds")
        for number in range(1, 19):
            if number != 6:
                self.assertFalse(out.has(number), f"s{number:03d}.json was written for a part that is not there")
                self.assertRegex(out.stdout, rf"(?m)^s{number:03d} none\b", out.said())

    def test_s019_a_statement_that_needs_two_parts_has_no_result_with_one(self) -> None:
        # Statement 3 reads the strokes of part 1 and the clicks of part 3; here are the strokes alone.
        log = Log().devices()
        log.touch_stroke(1, "light", [1] * 4, t0=1000)
        out = self.reckon(log)
        self.assertFalse(out.has(3), out.said())
        self.assertRegex(out.stdout, r"(?m)^s003 none\b")

    def test_s019_an_answer_that_is_not_there_gives_no_result_and_says_so(self) -> None:
        out = self.reckon(Statement6.session(), answers={"s006_seen": None})
        self.assertFalse(out.has(6), out.said())
        self.assertRegex(out.stdout, r"(?m)^s006 none\b")

    def test_s019_a_tree_with_changes_says_so_in_every_note(self) -> None:
        log = Statement6.session()
        for row in Statement8.session().lines():
            log.rows.append(row)
        dirty = self.reckon(log, dirty=True)
        clean = self.reckon(log, dirty=False)
        for number in (6, 8):
            data = self.result(dirty, number)
            self.assertIn("changes under harness/F.1/", data.get("note", ""))
            self.assertNotIn("changes under harness/F.1/", self.result(clean, number).get("note", ""))

    def test_s019_the_results_folder_is_made_and_written_to_alone(self) -> None:
        out = self.reckon(Statement6.session())
        self.assertEqual(sorted(p.name for p in out.results.iterdir()), ["s006.json"])

    def test_s019_a_session_that_cannot_be_read_gives_status_2_and_writes_nothing(self) -> None:
        # A session that can be read is read (a missing command would end in status 2 as well).
        self.assertTrue(self.reckon(Statement6.session()).has(6))
        holder = Path(tempfile.mkdtemp(prefix="chineasier-f1-"))
        self.addCleanup(shutil.rmtree, holder, True)
        results = holder / "results"
        before = snapshot(HARNESS)
        done = subprocess.run(
            [sys.executable, str(RECKON), str(holder / "no-session"), str(results)],
            cwd=holder, capture_output=True, text=True, timeout=60, check=False,
        )
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertFalse(results.exists() and any(results.iterdir()))
        self.assertEqual(before, snapshot(HARNESS))


if __name__ == "__main__":
    unittest.main()
