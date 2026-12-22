"""Statement 6 of unit F.6, the part for statement 18 of round 5c, as round 5d rewords it: a tap made with the pad held moves no touch
it is made under. The felt half (five of six taps matched by a press, at most one stray, the answer `felt_held`) is no part of the rule
now: it stands beside it in the numbers, and a session that matched 3 of 6 still holds. What decides it is a click within 100 ms after a
tap and the movement after the taps against the movement before them.

Made-up sessions of round 5c in the form of `harness/F.6/SESSION.md` (`f6_sessions_c`), with a made-up `pad.jsonl`
beside `session.log`. The numbers are worked out by hand: the six taps of the held stretch are at 3,000 ms apart from
3,000 ms after its base; the presses that follow the first five are 400, 600, 800, 1,000 and 1,200 ms after them
(median 800, greatest 1,200), a press 8,200 ms after the base (2,200 ms after the second tap, 800 before the third's
tap) is the one stray, and the sixth has no press. The finger that rests moves 0.4 mm in the windows after the second
and fourth taps and in the window before the fifth, and pressure lines stand by the windows after the first and the
third and before the sixth. A comment of one line on a session says which wrong reckoning it catches.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import S18, Reckoned
from f6_sessions_c import (
    FREE_BASE,
    FREE_PRESSES,
    FREE_TAPS,
    HELD_BASE,
    HELD_PRESSES,
    HELD_TAPS,
    held,
    held_pad,
    probe_leg,
    session_c,
)

PRESS_MATCHED = [3400, 6600, 8200, 9800, 13000, 16200]


def held_leg(presses: list[int] | None = None, taps: list[tuple] | None = None) -> list[str]:
    return held(probe_leg("taps-held", HELD_BASE, HELD_TAPS if taps is None else taps, HELD_PRESSES if presses is None else presses, seq0=7, secs=40))


def with_presses(presses: list[int], **more: object) -> dict:
    return session_c(taps_held=held_leg(presses), **more)


class Statement18(Reckoned):
    def test_s006_s018_the_six_taps_give_the_numbers_of_the_form(self) -> None:
        # Wrong if: a count is over the wrong lines: the free stretch's in the six, a press matched by another window, or a
        # time taken from pad.jsonl or from the press's own place.
        s18 = self.form(self.only_c(), "s018", "holds", S18)
        self.numbers_are(s18, taps=6, matched=5, strays=1, felt_held=1, clicks_near=0, moved_after=2, moved_before=1,
                         free_taps=6, free_matched=4, free_strays=1, felt_free=1, match_median_ms=800, match_max_ms=1200,
                         move_after_max_mm=0.4, move_before_max_mm=0.4, pressure_after=2, pressure_before=1,
                         call_us_max=412)  # fmt: skip

    def test_s006_s018_taps_matched_by_a_press_are_counted_beside_the_rule_and_decide_nothing(self) -> None:
        # Wrong if: the least matched is five, or six (the felt half failed in 5c and is out of the rule), or the free stretch's are counted.
        presses = list(HELD_PRESSES)
        s18 = self.form(self.only_c(with_presses(presses[:3] + presses[4:])), "s018", "holds", S18)
        self.numbers_are(s18, matched=4, strays=1)
        s18 = self.form(self.only_c(with_presses(presses[:1])), "s018", "holds", S18)
        self.numbers_are(s18, matched=1, strays=0)
        s18 = self.form(self.only_c(with_presses([])), "s018", "holds", S18)  # 3 of 6 would do as well: none at all does
        self.numbers_are(s18, matched=0, strays=0, match_median_ms=0, match_max_ms=0)
        s18 = self.form(self.only_c(with_presses(presses + [18400])), "s018", "holds", S18)
        self.numbers_are(s18, matched=6, strays=1, match_median_ms=700, match_max_ms=1200)  # 400, 400, 600, 800, 1000, 1200

    def test_s006_s018_strays_are_counted_by_the_press_that_is_the_first_within_a_taps_1500_ms_and_decide_nothing(self) -> None:
        # Wrong if: a second press within a tap's 1,500 ms is a second tap's press, or a stray fails the statement.
        s18 = self.form(self.only_c(with_presses(PRESS_MATCHED + [3600])), "s018", "holds", S18)
        self.numbers_are(s18, matched=5, strays=2)
        s18 = self.form(self.only_c(with_presses([x for x in PRESS_MATCHED if x != 8200])), "s018", "holds", S18)
        self.numbers_are(s18, matched=5, strays=0)

    def test_s006_s018_a_press_is_after_the_tap_and_within_1500_ms_of_it_and_the_first_of_them_alone(self) -> None:
        # Wrong if: a press at the tap's own rx is its press, or one 1,500.1 ms after, or one at 1,500 is not.
        s18 = self.form(self.only_c(with_presses([3000, 6600, 8200, 9800, 13000, 16200])), "s018", "holds", S18)
        self.numbers_are(s18, matched=4, strays=2)
        s18 = self.form(self.only_c(with_presses([3400, 6600, 8200, 9800, 13000, 16500.1])), "s018", "holds", S18)
        self.numbers_are(s18, matched=4, strays=2)
        s18 = self.form(self.only_c(with_presses([3400, 6600, 8200, 9800, 13000, 16500])), "s018", "holds", S18)
        self.numbers_are(s18, matched=5, strays=1, match_max_ms=1500, match_median_ms=800)

    def test_s006_s018_a_press_after_a_seventh_tap_is_no_stray_and_the_six_are_the_first_six(self) -> None:
        # Wrong if: a press of a tap after the sixth is a stray, or the seventh tap is among the six.
        taps = HELD_TAPS + [(21000, 1, 1, 0, 87)]
        s18 = self.form(self.only_c(session_c(taps_held=held_leg(HELD_PRESSES + [21400], taps))), "s018", "holds", S18)
        self.numbers_are(s18, taps=6, matched=5, strays=1)

    def test_s006_s018_fewer_than_six_such_taps_give_no_result_naming_taps(self) -> None:
        # Wrong if: a tap with touches 0, one not made, or one not held is among the six, or five are enough.
        for why, taps in (
            ("five", HELD_TAPS[:5]),
            ("the sixth touches 0", HELD_TAPS[:5] + [(18000, 1, 1, 0, 87)]),
            ("the sixth not made", HELD_TAPS[:5] + [(18000, 0, 1, 1, 87)]),
            ("the sixth not held", HELD_TAPS[:5] + [(18000, 1, 0, 1, 87)]),
        ):
            with self.subTest(why=why):
                self.lacks(self.only_c(session_c(taps_held=held_leg(taps=taps))), "s018", "taps")

    def test_s006_s018_each_part_it_needs_is_named_in_the_order_the_statement_lists_them(self) -> None:
        # Wrong if: a missing leg or file passes, or two are named, or the answer `felt_held` is still a part it needs (it is none now).
        self.lacks(self.only_c(session_c(taps_held=None)), "s018", "taps-held")
        s18 = self.form(self.only_c(session_c(felt_held=None)), "s018", "holds", S18)
        self.numbers_are(s18, felt_held=0, matched=5)
        self.lacks(self.only_c(session_c(pad_jsonl=None)), "s018", "pad.jsonl")
        self.lacks(self.only_c(session_c(pad_jsonl=held_pad()[1:])), "s018", "pad.jsonl")
        out = self.only_c(session_c(taps_held=None, felt_held=None, pad_jsonl=None))
        self.lacks(out, "s018", "taps-held")
        self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s018 no result ")]), out.stdout)
        self.assertIn("s018 no result pad.jsonl (the session of round 5c has no pad.jsonl, or it has no device line)", self.only_c(session_c(pad_jsonl=None)).stdout)
        self.others_hold(self.only_c(session_c(pad_jsonl=None)), "s018")

    def test_s006_s018_the_answer_that_it_was_not_felt_is_beside_the_rule_and_does_not_fail_it(self) -> None:
        # Wrong if: the answer is in the rule.
        s18 = self.form(self.only_c(session_c(felt_held=["answer name=felt_held value=0"])), "s018", "holds", S18)
        self.numbers_are(s18, felt_held=0, matched=5)

    def test_s006_s018_a_click_in_the_window_after_a_tap_fails_and_one_outside_does_not(self) -> None:
        # Wrong if: a click is counted over the whole leg, or the window is not closed at 100 ms, or the tag is not read.
        for offset, clicks, verdict in ((3060, 1, "fails"), (3100, 1, "fails"), (3100.5, 0, "holds"), (2999, 0, "holds")):
            with self.subTest(at=offset):
                s18 = self.form(self.only_c(session_c(pad_jsonl=held_pad(clicks=(offset,)))), "s018", verdict, S18)
                self.numbers_are(s18, clicks_near=clicks)
        other = held_pad() + [{"kind": "click", "t": HELD_BASE + 3050, "rx": HELD_BASE + 3050, "part": 2, "tag": "taps-free", "edge": "down", "stroke": 7, "stage": 1}]
        self.numbers_are(self.form(self.only_c(session_c(pad_jsonl=other)), "s018", "holds", S18), clicks_near=0)

    def test_s006_s018_the_movement_after_is_held_against_the_movement_before_with_one_to_spare(self) -> None:
        # Wrong if: the windows are not told apart, or the allowance is none or two.
        cases = [
            ("two after and one before", (2, 4), (5,), "holds", 2, 1),
            ("three after and one before", (2, 4, 6), (5,), "fails", 3, 1),
            ("two after and none before", (2, 4), (), "fails", 2, 0),
            ("one after and none before", (2,), (), "holds", 1, 0),
            ("none after and three before", (), (1, 3, 5), "holds", 0, 3),
        ]
        for why, after, before, verdict, moved_after, moved_before in cases:
            with self.subTest(why=why):
                pad = held_pad(after=after, before=before)
                s18 = self.form(self.only_c(session_c(pad_jsonl=pad)), "s018", verdict, S18)
                self.numbers_are(s18, moved_after=moved_after, moved_before=moved_before)

    def test_s006_s018_a_move_is_over_a_quarter_of_a_millimetre_and_is_worked_in_millimetres(self) -> None:
        # Wrong if: the bound is in fractions of the pad (0.0025 of the width is 0.4 mm, of 160 mm), or at 0.25 and under it.
        pad = held_pad()
        small = []
        for line in pad:
            line = dict(line)
            if line["kind"] == "touch" and line.get("phase") == "moved" and line["stroke"] == 7:
                line["x"], line["y"] = 0.5 + (line["x"] - 0.5) * 0.5, 0.5 + (line["y"] - 0.5) * 0.5
            small.append(line)
        # halved, the moves are of 0.2 mm each way: none over 0.25 mm.
        s18 = self.form(self.only_c(session_c(pad_jsonl=small)), "s018", "holds", S18)
        self.numbers_are(s18, moved_after=0, moved_before=0, move_after_max_mm=0.2, move_before_max_mm=0.2)

    def test_s006_s018_a_finger_that_begins_in_the_window_is_measured_from_its_first_line_there(self) -> None:
        # Wrong if: a touch's place before its window is taken as the pad's corner, so that a new finger that moves 0.1 mm
        # counts as moving across the pad.
        s18 = self.form(self.only_c(session_c(pad_jsonl=held_pad(quiet_begins=(3, 6)))), "s018", "holds", S18)
        self.numbers_are(s18, moved_after=2, move_after_max_mm=0.4)
        s18 = self.form(self.only_c(session_c(pad_jsonl=held_pad(after=(), before=(), quiet_begins=(3,)))), "s018", "holds", S18)
        self.numbers_are(s18, moved_after=0, move_after_max_mm=0.1)

    def test_s006_s018_the_pressure_lines_are_counted_in_the_two_windows(self) -> None:
        # Wrong if: pressure lines are counted over the leg, or the windows' ends are open.
        pad = held_pad(pressure_after=(1, 1, 2), pressure_before=(3, 4))
        s18 = self.form(self.only_c(session_c(pad_jsonl=pad)), "s018", "holds", S18)
        self.numbers_are(s18, pressure_after=3, pressure_before=2)

    def test_s006_s018_the_free_stretch_is_beside_the_rule_and_its_absence_is_no_part_missing(self) -> None:
        # Wrong if: the free stretch decides the verdict, or its absence is a part missing.
        free = probe_leg("taps-free", FREE_BASE, FREE_TAPS, [], seq0=1, secs=24)
        s18 = self.form(self.only_c(session_c(taps_free=free, felt_free=["answer name=felt_free value=0"])), "s018", "holds", S18)
        self.numbers_are(s18, free_taps=6, free_matched=0, free_strays=0, felt_free=0)
        s18 = self.form(self.only_c(session_c(taps_free=None, felt_free=None)), "s018", "holds", S18)
        self.numbers_are(s18, free_taps=0, free_matched=0, free_strays=0, felt_free=0, call_us_max=87)

    def test_s006_s018_the_free_stretch_counts_only_the_taps_made(self) -> None:
        # Wrong if: a tap not made is in free_taps.
        taps = list(FREE_TAPS)
        taps[4] = (taps[4][0], 0, 0, 0, 0)
        free = probe_leg("taps-free", FREE_BASE, taps, FREE_PRESSES, seq0=1, secs=24)
        s18 = self.form(self.only_c(session_c(taps_free=free)), "s018", "holds", S18)
        self.numbers_are(s18, free_taps=5, free_matched=4)

NOTE_18 = (
    "Round 5c's trial of whether a tap made with the pad held is felt through a finger at rest matched 3 of 6 taps where 5 were asked, "
    "and failed (session 2026-12-21T11-58-18Z, commit 10816db); the design does not rest on it."
)


class Statement18Note(Reckoned):
    def test_s006_s018_its_note_is_the_fixed_sentence_alone_whether_it_holds_or_fails_and_whatever_sessions_are_given(self) -> None:
        # Wrong if: the note is left out or worded otherwise, carries more, or depends on the verdict or on the sessions given.
        held_ok = self.only_c()
        self.assertEqual("holds", held_ok.results["s018"]["verdict"])
        self.assertEqual(NOTE_18, self.note(held_ok, "s018"))
        failing = self.only_c(session_c(pad_jsonl=held_pad(clicks=(3060,))))
        self.assertEqual("fails", failing.results["s018"]["verdict"])
        self.assertEqual(NOTE_18, self.note(failing, "s018"))
        # a session that matched 3 of 6 taps (the same figures as the note) still holds, with the same note
        presses = list(HELD_PRESSES)
        three = self.only_c(with_presses(presses[:3]))
        self.assertEqual(NOTE_18, self.note(three, "s018"))
        # with sessions of the other rounds beside it
        for out in (self.three(), self.four()):
            self.assertEqual(NOTE_18, self.note(out, "s018"))


if __name__ == "__main__":
    unittest.main()
