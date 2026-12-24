"""Statement 6 of unit F.6, the part for statement 14: the rest of the families. (Statement 13, the named tiles, is round
5c's now: `test_s006_c_rings.py`.)

Made-up sessions of round 5b in the form of `harness/F.6/SESSION.md` (`f6_sessions_b`), each beside the good
session of round 5a, with the numbers worked out by hand. A comment of one line on a session says which wrong
reckoning it catches.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import S14, Reckoned, session_b
from f6_sessions_b import (
    family_hand_line,
    good_b,
    held,
    hand_leg,
    named_leg,
    select_line,
    set_line,
)


class Statement14(Reckoned):
    def test_s006_s014_the_good_leg_gives_the_numbers_of_the_form(self) -> None:
        # Wrong if: a count is made over the wrong lines: a cancel or a script's selection counted as a finger's, or a touch lighting not.
        out = self.both()
        s14 = self.form(out, "s014", "holds", S14)
        self.numbers_are(s14, rest_kept=180, rest_presses=2, select_moves=4, finger_selects=5, touch_families=2, touch_share=0.4,
                         rest_not_late=1, slide_lit_nothing=1)  # fmt: skip
        self.assertNotIn("to become", out.results["s014"].get("note", ""))

    def test_s006_s014_each_of_the_two_answers_decides_it(self) -> None:
        # Wrong if: one answer alone decides it, or either is read the wrong way up.
        for late, slid, verdict in ((1, 1, "holds"), (0, 1, "fails"), (1, 0, "fails"), (0, 0, "fails")):
            with self.subTest(rest_not_late=late, slide_lit_nothing=slid):
                answers = ["answer name=family_rest_ms value=180", f"answer name=rest_not_late value={late}", f"answer name=slide_lit_nothing value={slid}"]
                s14 = self.form(self.both(b=session_b(answers_family=answers)), "s014", verdict, S14)
                self.numbers_are(s14, rest_not_late=late, slide_lit_nothing=slid)

    def test_s006_s014_a_rest_kept_that_is_not_180_is_told_in_the_note(self) -> None:
        # Wrong if: the note is missing the words, or stands at 180, or the number is read from the set lines and not the answer.
        answers = ["answer name=family_rest_ms value=210", "answer name=rest_not_late value=1", "answer name=slide_lit_nothing value=1"]
        out = self.both(b=session_b(owner_family=held(hand_leg(sets=[set_line(210, 31250.4)])), answers_family=answers))
        s14 = self.form(out, "s014", "holds", S14)
        self.numbers_are(s14, rest_kept=210, rest_presses=1)
        note = self.note(out, "s014")
        for words in ("section 4.16", "family_rest_ms", "to become", "the value kept", "210"):
            self.assertIn(words, note)
        out = self.both(b=session_b(answers_family=answers[1:]))
        self.numbers_are(self.form(out, "s014", "holds", S14), rest_kept=180)
        self.assertNotIn("to become", out.results["s014"].get("note", ""))

    def test_s006_s014_a_leg_with_no_slide_by_a_finger_gives_no_result(self) -> None:
        # Wrong if: the leg passes where the finger never slid: a down, a cancel and the script's own selections are no slide.
        selects = [select_line(3000, "tile", "down", "w01"), select_line(3400, "tile", "cancel", "w01"), select_line(4400, "none", "script")]
        out = self.both(b=session_b(owner_family=held(hand_leg(selects=selects))))
        self.lacks(out, "s014", "slide")
        self.others_hold(out, "s014")

    def test_s006_s014_a_leg_with_no_lighting_by_the_finger_gives_no_result(self) -> None:
        # Wrong if: the script's lightings stand for the finger's.
        out = self.both(b=session_b(owner_family=held(hand_leg(families=[family_hand_line(5000, "script")]))))
        self.lacks(out, "s014", "touch-family")
        self.others_hold(out, "s014")
        out = self.both(b=session_b(owner_family=held(hand_leg(families=[]))))
        self.lacks(out, "s014", "touch-family")

    def test_s006_s014_a_move_over_paper_is_a_slide_and_selects_no_tile(self) -> None:
        # Wrong if: only a move onto a tile is a slide, or the count of selections of a tile includes a move over paper.
        selects = [select_line(3000, "none", "move"), select_line(3100, "none", "move")]
        s14 = self.form(self.both(b=session_b(owner_family=held(hand_leg(selects=selects)))), "s014", "holds", S14)
        self.numbers_are(s14, select_moves=2, finger_selects=0, touch_families=2, touch_share=0)

    def test_s006_s014_the_parts_are_named_in_the_order_the_statement_lists_them(self) -> None:
        # Wrong if: a missing part passes, or an answer is named before the leg or the floor.
        cases = [
            ("owner-family", dict(owner_family=None)),
            ("owner-family", dict(owner_family=None, answers_family=[])),
            ("slide", dict(owner_family=held(hand_leg(selects=[select_line(3000, "tile", "down", "w01")])), answers_family=[])),
            ("touch-family", dict(owner_family=held(hand_leg(families=[])))),
            ("rest_not_late", dict(answers_family=["answer name=slide_lit_nothing value=1"])),
            ("slide_lit_nothing", dict(answers_family=["answer name=rest_not_late value=1"])),
            ("rest_not_late", dict(answers_family=["answer name=family_rest_ms value=180"])),
        ]
        for part, change in cases:
            with self.subTest(part=part, dropped=sorted(change)):
                out = self.both(b=session_b(**change))
                self.lacks(out, "s014", part)
                self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s014 no result ")]), out.stdout)

    def test_s006_s014_the_lines_of_another_leg_are_not_the_legs_even_with_its_name_in_them(self) -> None:
        # Wrong if: the select and family lines are taken by their leg= field, wherever they stand.
        stray = [select_line(100 * i, "tile", "move", f"w7{i}") for i in range(5)] + [family_hand_line(900, "touch")] * 3 + [set_line(240, 5)] * 2
        b = good_b()
        b["owner-named"] = [*held(named_leg())[:-1], *stray, held(named_leg())[-1]]
        s14 = self.form(self.both(b=b), "s014", "holds", S14)
        self.numbers_are(s14, select_moves=4, finger_selects=5, touch_families=2, rest_presses=2)


if __name__ == "__main__":
    unittest.main()
