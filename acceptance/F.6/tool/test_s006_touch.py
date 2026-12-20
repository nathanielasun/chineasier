"""Statement 6 of unit F.6, the part for statements 13 and 14: the named tiles and the rest of the families.

Made-up sessions of round 5b in the form of `harness/F.6/SESSION.md` (`f6_sessions_b`), each beside the good
session of round 5a, with the numbers worked out by hand. A comment of one line on a session says which wrong
reckoning it catches.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import S13, S13_12, S14, Reckoned, session_b
from f6_sessions_b import (
    family_hand_line,
    good_b,
    held,
    hand_leg,
    named_12_rows,
    named_leg,
    named_rows,
    select_line,
    set_line,
)


def with_named(rows: list[dict], **more: list[str]) -> dict[str, list[str]]:
    return session_b(owner_named=held(named_leg(rows=rows)), **more)


class Statement13(Reckoned):
    def test_s006_s013_the_twenty_choices_give_the_numbers_of_the_form(self) -> None:
        # Wrong if: a number is read from the wrong lines (the target lines' mm_w, the leg's height times p, the stage line).
        out = self.both()
        s13 = self.form(out, "s013", "holds", S13)
        self.numbers_are(s13, owner_named_choices=20, owner_named_right=19, owner_named_right_share=0.95, owner_named_lifts=20,
                         owner_named_median_ms=2050, owner_named_slid_share=0.5, owner_named_off_units_median=10.5,
                         owner_named_off_mm_median=7.35, owner_named_mm_w_median=1.795, owner_named_mm_h_median=1.44,
                         owner_named_char_height_pt=4.9, stage_width=1083.6, stage_height=657)  # fmt: skip

    def test_s006_s013_nine_in_ten_right_holds_and_one_less_fails(self) -> None:
        # Wrong if: the share must be over 0.9, or is worked out in floats and 18 of 20 misses.
        for right, verdict in ((18, "holds"), (17, "fails"), (20, "holds"), (0, "fails")):
            with self.subTest(right=right):
                rows = named_rows(right=[1] * right + [0] * (20 - right))
                s13 = self.form(self.both(b=with_named(rows)), "s013", verdict, S13)
                self.numbers_are(s13, owner_named_right=right, owner_named_right_share=right / 20, owner_named_choices=20)

    def test_s006_s013_a_median_of_3000_fails_and_one_under_it_holds(self) -> None:
        # Wrong if: the bound is at most 3,000, or over it.
        for time, verdict in ((2999.9, "holds"), (3000, "fails"), (3000.1, "fails")):
            with self.subTest(time_ms=time):
                s13 = self.form(self.both(b=with_named(named_rows(time_ms=time))), "s013", verdict, S13)
                self.numbers_are(s13, owner_named_median_ms=time)

    def test_s006_s013_the_median_is_of_the_lifts_and_a_cancel_counts_against_the_share_alone(self) -> None:
        # Wrong if: a cancelled choice is in the median (the ten cancels of 100 ms would give 1,050), or not in the twenty.
        rows = named_rows(how=["lift"] * 10 + ["cancel"] * 10, right=[1] * 10 + [0] * 10, time_ms=[2000] * 10 + [100] * 10)
        s13 = self.form(self.both(b=with_named(rows)), "s013", "fails", S13)
        self.numbers_are(s13, owner_named_choices=20, owner_named_right=10, owner_named_right_share=0.5, owner_named_lifts=10,
                         owner_named_median_ms=2000)  # fmt: skip
        rows = named_rows(how=["lift"] * 18 + ["cancel"] * 2, right=[1] * 18 + [0] * 2, time_ms=[1000] * 18 + [9000] * 2)
        s13 = self.form(self.both(b=with_named(rows)), "s013", "holds", S13)
        self.numbers_are(s13, owner_named_right=18, owner_named_lifts=18, owner_named_median_ms=1000)

    def test_s006_s013_a_median_of_an_even_count_is_the_mean_of_the_two_in_the_middle(self) -> None:
        # Wrong if: the lower or the upper of the two is taken, or the cancels' 50 ms are in the median.
        times = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 9999, 50, 50]
        rows = named_rows(how=["lift"] * 18 + ["cancel"] * 2, right=[1] * 18 + [0] * 2, time_ms=times)
        s13 = self.form(self.both(b=with_named(rows)), "s013", "holds", S13)
        # eighteen lifts: the ninth and the tenth are 900 and 1,000, whose mean is 950.
        self.numbers_are(s13, owner_named_median_ms=950, owner_named_lifts=18)

    def test_s006_s013_a_touch_that_was_too_soon_is_no_choice(self) -> None:
        # Wrong if: an early-touch line is counted as a choice.
        for early in (0, 5, 20):
            with self.subTest(early=early):
                lines = named_leg(early=early)
                out = self.both(b=session_b(owner_named=held(lines)))
                self.numbers_are(self.form(out, "s013", "holds", S13), owner_named_choices=20)

    def test_s006_s013_fewer_than_twenty_choices_give_no_result_naming_the_choices(self) -> None:
        # Wrong if: four or nineteen choices are reckoned as if they were the twenty, or the leg is named instead.
        for count in (4, 19, 0):
            with self.subTest(count=count):
                out = self.both(b=with_named(named_rows()[:count]))
                self.lacks(out, "s013", "choices")
                self.others_hold(out, "s013")

    def test_s006_s013_the_leg_missing_is_named(self) -> None:
        # Wrong if: a missing leg passes, or the second leg of twenty is taken for the first.
        out = self.both(b=session_b(owner_named=None))
        self.lacks(out, "s013", "owner-named")
        self.others_hold(out, "s013")

    def test_s006_s013_the_stage_is_the_last_stage_line_before_the_leg(self) -> None:
        # Wrong if: the first stage line of the session is read, or the last of the file.
        before = ["stage kind=file07 width=1200 height=700 ratio=2 window_width=1440 window_height=900 whole=1"]
        late = ["stage kind=counts width=1400 height=813 ratio=2 window_width=1440 window_height=900 whole=0"]
        b = good_b()
        b["stutter-pad-most"] = b["stutter-pad-most"] + before
        b["done"] = late + b["done"]
        s13 = self.form(self.both(b=b), "s013", "holds", S13)
        self.numbers_are(s13, stage_width=1200, stage_height=700)

    def test_s006_s013_the_twelve_px_leg_gives_its_own_figures_and_is_in_no_rule(self) -> None:
        # Wrong if: its choices are read with the first leg's (forty choices), or the first leg's figures take its place.
        twelve = held(named_leg("owner-named-12", p=12, rows=named_12_rows()))
        b = good_b()
        done = b.pop("done")
        b["owner-named-12"] = twelve
        b["done"] = done
        out = self.both(b=b)
        s13 = self.form(out, "s013", "holds", S13 | S13_12)
        self.numbers_are(s13, owner_named_choices=20, owner_named_right=19, owner_named_mm_w_median=1.795, owner_named_char_height_pt=4.9)
        self.numbers_are(s13, owner_named_12_choices=20, owner_named_12_right=20, owner_named_12_right_share=1, owner_named_12_lifts=20,
                         owner_named_12_median_ms=1500, owner_named_12_slid_share=0, owner_named_12_off_units_median=5,
                         owner_named_12_off_mm_median=3.5, owner_named_12_mm_w_median=2.8, owner_named_12_mm_h_median=2.87,
                         owner_named_12_char_height_pt=9.6)  # fmt: skip

    def test_s006_s013_the_rule_reads_the_first_leg_whatever_the_twelve_px_leg_did(self) -> None:
        # Wrong if: the verdict follows the second leg, or both.
        bad_twelve = named_12_rows()
        for row in bad_twelve:
            row["right"] = 0
        for first, twelve, verdict in (
            (named_rows(), named_12_rows(), "holds"),
            (named_rows(), bad_twelve, "holds"),
            (named_rows(right=0), named_12_rows(), "fails"),
        ):
            with self.subTest(verdict=verdict):
                b = good_b()
                b["owner-named"] = held(named_leg(rows=first))
                done = b.pop("done")
                b["owner-named-12"] = held(named_leg("owner-named-12", p=12, rows=twelve))
                b["done"] = done
                self.form(self.both(b=b), "s013", verdict, S13 | S13_12)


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
