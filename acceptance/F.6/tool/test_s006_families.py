"""Statement 6 of unit F.6, the part for statement 15: a family of about a hundred words arrives within `fade_ms`.

Made-up sessions of round 5b in the form of `harness/F.6/SESSION.md` (`f6_sessions_b`), each beside the good
session of round 5a. The family legs carry every frame, those of the first second included, with the lightings'
arrivals in them; the numbers are worked out by hand and written where they are used. A comment of one line on a
session says which wrong reckoning it catches.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import S15, S15_MAX, Reckoned, session_b
from f6_sessions_b import (
    FAR_BUILDS,
    LIT_AT,
    NEAR_BUILDS,
    family_leg,
    far_lights,
    max_lights,
    near_lights,
)

ALL = S15 | S15_MAX


def near(lights: list | None = None, over: dict | None = None) -> dict:
    return dict(family_near=family_leg("family-near", near_lights() if lights is None else lights, p=12, over=over))


def far(lights: list | None = None, over: dict | None = None) -> dict:
    return dict(family_far=family_leg("family-far", far_lights() if lights is None else lights, p=0.697, over=over))


class Statement15(Reckoned):
    def test_s006_s015_the_ten_lightings_give_the_numbers_of_the_form(self) -> None:
        # Wrong if: a number is worked over the wrong legs: family-max's lines in the ten, or its own left out.
        s15 = self.form(self.both(), "s015", "holds", ALL)
        self.numbers_are(s15, lightings=10, words_min=100, arrive_max_ms=165, build_max_ms=3.3, never_arrived=0, lost_frames=0,
                         max_lightings=4, max_arrive_max_ms=172, max_build_max_ms=9.5)  # fmt: skip

    def test_s006_s015_the_numbers_of_the_largest_family_are_given_only_where_the_leg_was_run(self) -> None:
        # Wrong if: the leg's absence is a part missing, or numbers of it are given where it is not there.
        out = self.both(b=session_b(family_max=None))
        s15 = self.form(out, "s015", "holds", S15)
        self.numbers_are(s15, lightings=10, build_max_ms=3.3)

    def test_s006_s015_the_largest_family_is_in_no_rule(self) -> None:
        # Wrong if: family-max's words, arrival or lost frames decide the verdict.
        slow = family_leg("family-max", [(180, 400, 20, 437, 40)], p=12, over={200: 90})
        out = self.both(b=session_b(family_max=slow))
        s15 = self.form(out, "s015", "holds", ALL)
        self.numbers_are(s15, max_lightings=1, max_arrive_max_ms=400, max_build_max_ms=40, lost_frames=0, lightings=10)

    def test_s006_s015_90_words_hold_and_89_fail(self) -> None:
        # Wrong if: the least is over 90, or under 89.
        for words, verdict in ((90, "holds"), (89, "fails")):
            with self.subTest(words=words):
                lights = [(at, 160, 16, words if i == 2 else 100, b) for i, (at, b) in enumerate(zip(LIT_AT, NEAR_BUILDS))]
                s15 = self.form(self.both(b=session_b(**near(lights))), "s015", verdict, ALL)
                self.numbers_are(s15, words_min=words)

    def test_s006_s015_the_words_of_each_lighting_are_read_in_both_legs(self) -> None:
        # Wrong if: only the near leg's words are read.
        lights = [(at, 165, 15, 89 if i == 4 else 100, b) for i, (at, b) in enumerate(zip(LIT_AT, FAR_BUILDS))]
        s15 = self.form(self.both(b=session_b(**far(lights))), "s015", "fails", ALL)
        self.numbers_are(s15, words_min=89)

    def test_s006_s015_an_arrival_of_175_ms_holds_and_one_over_it_fails(self) -> None:
        # Wrong if: the bound is under 175, or at 175 and a tenth.
        for arrive, step, verdict in ((175, 17.5, "holds"), (175.1, 17.51, "fails"), (174.9, 17.49, "holds")):
            with self.subTest(arrive_ms=arrive):
                lights = [(at, arrive if i == 1 else 160, step if i == 1 else 16, 100, b) for i, (at, b) in enumerate(zip(LIT_AT, NEAR_BUILDS))]
                s15 = self.form(self.both(b=session_b(**near(lights))), "s015", verdict, ALL)
                self.numbers_are(s15, arrive_max_ms=max(arrive, 165))

    def test_s006_s015_a_family_that_never_arrived_fails_it_and_is_counted(self) -> None:
        # Wrong if: none is read as 0 and passes, or is left out of the count, or takes the longest arrival to a number.
        lights = [(at, None if i == 3 else 160, 16, 100, b) for i, (at, b) in enumerate(zip(LIT_AT, NEAR_BUILDS))]
        s15 = self.form(self.both(b=session_b(**near(lights))), "s015", "fails", ALL)
        self.numbers_are(s15, never_arrived=1, lightings=10, arrive_max_ms=165, lost_frames=0)

    def test_s006_s015_a_frame_over_20_ms_in_an_arrival_is_a_lost_frame(self) -> None:
        # Wrong if: the bound is at 20 or under, or a frame of the arrival's end is left out, or the frame of the build counts.
        # The second lighting of the near leg: the build frame at 1330, arrival frames 1346 to 1490 in steps of 16.
        cases = [
            ("a frame of 21 ms in the middle", {1410: 21}, "fails", 1),
            ("a frame of 20 ms is not lost", {1410: 20}, "holds", 0),
            ("the frame that draws the family in full is in the arrival", {1490: 21}, "fails", 1),
            ("the frame in which the rest ended is not", {1330: 90}, "holds", 0),
            ("a frame after the arrival is not", {1506: 90}, "holds", 0),
            ("a frame between two lightings is not", {800: 90}, "holds", 0),
            ("the first frame after the build is in", {1346: 22}, "fails", 1),
            ("two frames of one arrival are two", {1362: 25, 1394: 30}, "fails", 2),
        ]
        for why, over, verdict, lost in cases:
            with self.subTest(why=why):
                s15 = self.form(self.both(b=session_b(**near(over=over))), "s015", verdict, ALL)
                self.numbers_are(s15, lost_frames=lost)

    def test_s006_s015_a_frame_of_the_first_second_counts_where_the_first_lighting_comes(self) -> None:
        # Wrong if: the frames of the first second are left out of the arrivals, as 5a's counts leave them.
        s15 = self.form(self.both(b=session_b(**near(over={300: 40}))), "s015", "fails", ALL)
        self.numbers_are(s15, lost_frames=1)
        s15 = self.form(self.both(b=session_b(**far(over={255: 40}))), "s015", "fails", ALL)
        self.numbers_are(s15, lost_frames=1)

    def test_s006_s015_the_arrivals_of_the_two_legs_each_have_their_own_frames(self) -> None:
        # Wrong if: the lost frames of the near leg are counted against the lightings of the far leg, or the other way.
        s15 = self.form(self.both(b=session_b(**near(over={1410: 21}), **far(over={2555: 22}))), "s015", "fails", ALL)
        self.numbers_are(s15, lost_frames=2)

    def test_s006_s015_the_end_of_an_arrival_is_worked_out_on_the_decimals_as_written(self) -> None:
        # Wrong if: lit_at plus arrive_ms is worked out in floats: 2480.7 + 150.2 is 2630.8999999999996, and a
        # frame written at 2630.9, the frame that draws the family in full, would be left out of the arrival.
        lights = [(2480.7 if i == 2 else at, 150.2 if i == 2 else 160, 15.02 if i == 2 else 16, 100, b) for i, (at, b) in enumerate(zip(LIT_AT, NEAR_BUILDS))]
        s15 = self.form(self.both(b=session_b(**near(lights, over={2630.9: 21}))), "s015", "fails", ALL)
        self.numbers_are(s15, lost_frames=1, arrive_max_ms=165)

    def test_s006_s015_the_lines_of_a_lighting_are_the_legs_own_and_not_the_other_ones(self) -> None:
        # Wrong if: the family lines of the far leg are read in the near leg, so that a leg with one line too few passes with five.
        out = self.both(b=session_b(**near(near_lights()[:4])))
        self.lacks(out, "s015", "lightings")
        out = self.both(b=session_b(**far(far_lights() + [(5930, 165, 15, 100, 3.0)])))
        self.lacks(out, "s015", "lightings")
        self.others_hold(out, "s015")

    def test_s006_s015_each_part_it_needs_is_named_in_the_order_the_statement_lists_them(self) -> None:
        # Wrong if: a missing leg passes, or the lightings are named before a leg.
        cases = [
            ("family-near", dict(family_near=None)),
            ("family-far", dict(family_far=None)),
            ("family-near", dict(family_near=None, family_far=None)),
            ("lightings", near(near_lights()[:2])),
            ("family-far", dict(family_far=None, **near(near_lights()[:2]))),
        ]
        for part, change in cases:
            with self.subTest(part=part, dropped=sorted(change)):
                out = self.both(b=session_b(**change))
                self.lacks(out, "s015", part)
                self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s015 no result ")]), out.stdout)

    def test_s006_s015_the_by_of_a_lighting_is_in_no_rule(self) -> None:
        # Wrong if: only the lightings by the script are read.
        lines = [x.replace("by=script", "by=touch") if x.startswith("family ") else x for x in family_leg("family-near", near_lights(), p=12)]
        out = self.both(b=session_b(family_near=lines))
        self.numbers_are(self.form(out, "s015", "holds", ALL), lightings=10)


if __name__ == "__main__":
    unittest.main()
