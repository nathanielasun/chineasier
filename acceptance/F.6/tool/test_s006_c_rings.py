"""Statement 6 of unit F.6, the part for statement 13 of round 5c: the two rings and the tiles named with a tap.

Made-up sessions of round 5c in the form of `harness/F.6/SESSION.md` (`f6_sessions_c`), with the numbers worked out
by hand: the comments of `ring_rows` and `taps_named_rows` there say how. A comment of one line on a session
says which wrong reckoning it catches.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import S13, S13_12, S13_B, S13_TAPS, Reckoned
from f6_sessions_b import PAD_ON, good_b_12
from f6_sessions_c import held, named_c, ring_rows, session_c, taps_named_rows

PAD_OFF_PAGE = "pad on=0 cause=page trial=0 at=none"


def rings(rows1: list[dict] | None = None, rows2: list[dict] | None = None, **more: list[str]) -> dict[str, list[str]]:
    parts = {
        "named_rings_1": held(named_c("named-rings-1", ring_rows(1) if rows1 is None else rows1)),
        "named_rings_2": held(named_c("named-rings-2", ring_rows(2) if rows2 is None else rows2)),
    }
    parts.update(more)
    return session_c(**parts)


class Statement13(Reckoned):
    def test_s006_s013_the_two_rings_and_the_taps_give_the_numbers_of_the_form(self) -> None:
        # Wrong if: the rings are told apart by the parity of n or the order, not by the `ring` of the lines; a median is
        # over the wrong rows, or the leg named with a tap is mixed with the rings.
        out = self.only_c()
        s13 = self.form(out, "s013", "holds", S13 | S13_TAPS)
        self.numbers_are(s13, heavy_choices=20, heavy_right=19, heavy_right_share=0.95, heavy_lifts=20, heavy_median_ms=2025,
                         heavy_look_median_ms=500, heavy_slide_median_ms=1525, heavy_slid_share=1, heavy_off_units_median=10,
                         heavy_off_mm_median=7.0, heavy_mm_w_median=1.795, heavy_chars_1=10, heavy_chars_2=10, heavy_chars_3=0,
                         heavy_chars_4=0, heavy_chars_5_or_more=0)  # fmt: skip
        self.numbers_are(s13, thin_choices=20, thin_right=18, thin_right_share=0.9, thin_lifts=20, thin_median_ms=2125,
                         thin_look_median_ms=710, thin_slide_median_ms=1415, thin_slid_share=0, thin_off_units_median=11,
                         thin_off_mm_median=7.7, thin_mm_w_median=2.51, thin_chars_1=0, thin_chars_2=10, thin_chars_3=10,
                         thin_chars_4=0, thin_chars_5_or_more=0)  # fmt: skip
        self.numbers_are(s13, named_taps_choices=20, named_taps_right=19, named_taps_right_share=0.95, named_taps_lifts=20,
                         named_taps_median_ms=1525, named_taps_look_median_ms=300, named_taps_slide_median_ms=1225,
                         named_taps_slid_share=0.5, named_taps_off_units_median=10.5, named_taps_off_mm_median=5.25,
                         named_taps_mm_w_median=1.44, named_taps_chars_1=20, named_taps_chars_2=0)  # fmt: skip
        self.numbers_are(s13, char_height_pt=4.9, stage_width=1083.6, stage_height=657)

    def test_s006_s013_where_a_session_of_5b_is_given_its_figures_stand_beside_the_rings(self) -> None:
        # Wrong if: round 5b's named leg is left out of the figures beside, or is read as the ring's, or it carries 5b's commit.
        out = self.three(b=good_b_12())
        s13 = self.form(out, "s013", "holds", S13 | S13_TAPS | S13_B | S13_12)
        self.numbers_are(s13, owner_named_choices=20, owner_named_right=19, owner_named_median_ms=2050,
                         owner_named_off_mm_median=7.35, owner_named_mm_w_median=1.795, owner_named_char_height_pt=4.9,
                         owner_named_12_choices=20, owner_named_12_right=20, owner_named_12_median_ms=1500,
                         owner_named_12_off_mm_median=3.5, owner_named_12_mm_w_median=2.8,
                         heavy_choices=20, thin_choices=20)  # fmt: skip
        self.assertEqual(out.rounds["5c"][1], out.results["s013"]["commit"])

    def test_s006_s013_the_stage_is_the_last_stage_line_before_the_leg_of_named_rings_1(self) -> None:
        # Wrong if: the first stage line of the session is read, or the last of the file, or one after the leg.
        before = ["stage kind=file07 width=1200 height=700 ratio=2 window_width=1440 window_height=900 whole=1"]
        late = ["stage kind=counts width=1400 height=813 ratio=2 window_width=1440 window_height=900 whole=0"]
        parts = session_c()
        parts["trial-pad"] = parts["trial-pad"] + before
        parts["rings-confused"] = late + parts["rings-confused"]
        s13 = self.form(self.only_c(parts), "s013", "holds", S13 | S13_TAPS)
        self.numbers_are(s13, stage_width=1200, stage_height=700)

    def test_s006_s013_the_rings_are_told_apart_by_the_ring_of_a_line(self) -> None:
        # Wrong if: the heavy ring is the odd n, or the first of the two legs: with the labels swapped the figures swap.
        flipped1 = [{**r, "ring": "thin" if r["ring"] == "heavy" else "heavy"} for r in ring_rows(1)]
        flipped2 = [{**r, "ring": "thin" if r["ring"] == "heavy" else "heavy"} for r in ring_rows(2)]
        s13 = self.form(self.only_c(rings(flipped1, flipped2)), "s013", "holds", S13 | S13_TAPS)
        self.numbers_are(s13, heavy_right=18, heavy_median_ms=2125, heavy_mm_w_median=2.51, heavy_slid_share=0,
                         thin_right=19, thin_median_ms=2025, thin_mm_w_median=1.795, thin_slid_share=1)  # fmt: skip

    def test_s006_s013_nine_in_ten_of_the_heavy_ring_holds_and_one_less_fails_and_the_thin_ring_is_no_rule(self) -> None:
        # Wrong if: the share is over 0.9, is worked out in floats and 18 of 20 misses, or the thin ring's share is held to it.
        for right, verdict in ((18, "holds"), (17, "fails"), (20, "holds"), (0, "fails")):
            with self.subTest(right=right):
                flags = [1] * right + [0] * (20 - right)  # the heavy choices of the two legs, ten each
                r1 = ring_rows(1)
                r2 = ring_rows(2)
                heavy = iter(flags)
                for row in r1 + r2:
                    if row["ring"] == "heavy":
                        row["right"] = next(heavy)
                s13 = self.form(self.only_c(rings(r1, r2)), "s013", verdict, S13 | S13_TAPS)
                self.numbers_are(s13, heavy_right=right, heavy_right_share=right / 20, heavy_choices=20)
        thin_wrong = [{**r, "right": 0 if r["ring"] == "thin" else r["right"]} for r in ring_rows(1)]
        s13 = self.form(self.only_c(rings(thin_wrong)), "s013", "holds", S13 | S13_TAPS)
        self.numbers_are(s13, thin_right=9, thin_choices=20)

    def test_s006_s013_a_heavy_median_of_3000_fails_and_one_under_it_holds(self) -> None:
        # Wrong if: the bound is at most 3,000, or over it, or it is on the thin ring's median.
        for time, verdict in ((2999.9, "holds"), (3000, "fails"), (3000.1, "fails")):
            with self.subTest(time_ms=time):
                r1 = [{**r, "time_ms": time if r["ring"] == "heavy" else 100} for r in ring_rows(1)]
                r2 = [{**r, "time_ms": time if r["ring"] == "heavy" else 100} for r in ring_rows(2)]
                s13 = self.form(self.only_c(rings(r1, r2)), "s013", verdict, S13 | S13_TAPS)
                self.numbers_are(s13, heavy_median_ms=time, thin_median_ms=100)
        slow_thin = [{**r, "time_ms": 9000 if r["ring"] == "thin" else r["time_ms"]} for r in ring_rows(1)]
        self.form(self.only_c(rings(slow_thin)), "s013", "holds", S13 | S13_TAPS)

    def test_s006_s013_the_medians_are_of_the_lifts_and_a_cancel_counts_against_the_share_alone(self) -> None:
        # Wrong if: a cancelled choice is in a median (time, look or slide), or is left out of the twenty and the share.
        r1 = ring_rows(1)
        cancelled = [{**r, "how": "cancel", "right": 0, "time_ms": 99999, "look": 88888} if r["ring"] == "heavy" and r["off_units"] == 1 else r for r in r1]
        s13 = self.form(self.only_c(rings(cancelled)), "s013", "holds", S13 | S13_TAPS)
        # the cancel (n = 1 of the first leg) is one of the twenty and makes one wrong, beside the first leg's n = 7: 18 right
        # of 20; the lifts are nineteen heavy rows: the first leg's n = 3 .. 19 (nine) beside the second leg's ten.
        self.numbers_are(s13, heavy_choices=20, heavy_right=18, heavy_lifts=19)
        self.assertLess(s13["heavy_median_ms"], 3000)
        self.assertLess(s13["heavy_look_median_ms"], 1000)
        self.assertLess(s13["heavy_slide_median_ms"], 3000)

    def test_s006_s013_the_blocks_are_counted_by_their_characters_and_the_width_is_the_targets(self) -> None:
        # Wrong if: chars of 4 or of 6 are counted with the threes, or mm_w is of the choice lines or of the second leg only.
        r1 = ring_rows(1)
        heavy_first = [r for r in r1 if r["ring"] == "heavy"]
        for row, chars in zip(heavy_first, (4, 4, 6, 7, 5, 3, 1, 1, 2, 2)):
            row["chars"] = chars
            row["w"] = chars + 1
            row["mm_w"] = 3.0 + chars / 10
        s13 = self.form(self.only_c(rings(r1)), "s013", "holds", S13 | S13_TAPS)
        # the first leg's ten heavy blocks: 4, 4, 6, 7, 5, 3, 1, 1, 2, 2; the second leg's ten: five of 1 and five of 2.
        self.numbers_are(s13, heavy_chars_1=2 + 5, heavy_chars_2=2 + 5, heavy_chars_3=1, heavy_chars_4=2, heavy_chars_5_or_more=3)
        self.numbers_are(s13, heavy_choices=20)

    def test_s006_s013_a_touch_that_was_too_soon_is_no_choice(self) -> None:
        # Wrong if: an early-touch line is counted as a choice.
        for early in (0, 5, 20):
            with self.subTest(early=early):
                lines = named_c("named-rings-1", ring_rows(1), early=early)
                s13 = self.form(self.only_c(rings(None, None, named_rings_1=held(lines))), "s013", "holds", S13 | S13_TAPS)
                self.numbers_are(s13, heavy_choices=20, thin_choices=20)

    def test_s006_s013_a_leg_not_of_twenty_choices_has_no_result_naming_choices(self) -> None:
        # Wrong if: a leg of nineteen choices is read, or the twenty are counted over the two legs of a ring and not for each.
        r1 = ring_rows(1)[:19]  # the thin n = 20 is the one that is left out
        self.lacks(self.only_c(rings(r1)), "s013", "choices")
        r2 = ring_rows(2)[1:]  # the first heavy is left out: the heavy ring has nineteen, the legs thirty-nine
        self.lacks(self.only_c(rings(None, r2)), "s013", "choices")

    def test_s006_s013_a_choice_with_a_tap_or_a_tap_line_in_a_ring_leg_has_no_result_naming_taps(self) -> None:
        # Wrong if: a tap in a leg of the rings is read as a part of the figures, not as a leg that is no longer without them.
        tapped = [{**r, "taps": 1} if r["off_units"] == 5 else r for r in ring_rows(1)]
        self.lacks(self.only_c(rings(tapped)), "s013", "taps")
        tap_line = "tap seq=1 leg=named-rings-2 cause=tile pattern=alignment n=none kind=none run=none made=0 why=no_pad rx=1600000.0 touch_at=none late_ms=none call_us=0 held=1 touches=0"
        lines = named_c("named-rings-2", ring_rows(2))
        lines.insert(len(lines) - 3, tap_line)
        self.lacks(self.only_c(rings(None, None, named_rings_2=held(lines))), "s013", "taps")
        other = session_c(taps_free=session_c()["taps-free"] + [tap_line.replace("named-rings-2", "named-rings-1")])
        self.lacks(self.only_c(other), "s013", "taps")

    def test_s006_s013_of_a_ring_leg_run_again_the_choices_read_are_the_last_whole_leg_s_alone(self) -> None:
        # Wrong if: forty choices are read, or the first run's right ones are read.
        poor = named_c("named-rings-1", [{**r, "right": 0} for r in ring_rows(1)])
        fine = named_c("named-rings-1", [{**r, "right": 1} for r in ring_rows(1)])
        lines = [PAD_ON, *poor, "pad on=0 cause=focus trial=0 at=300.5", PAD_ON, *fine, PAD_OFF_PAGE]
        s13 = self.form(self.only_c(rings(None, None, named_rings_1=lines)), "s013", "holds", S13 | S13_TAPS)
        self.numbers_are(s13, heavy_choices=20, heavy_right=20, thin_choices=20, thin_right=19)
        lines = [PAD_ON, *fine, PAD_OFF_PAGE, PAD_ON, *poor, "pad on=0 cause=escape trial=0 at=300.5"]
        s13 = self.form(self.only_c(rings(None, None, named_rings_1=lines)), "s013", "holds", S13 | S13_TAPS)
        self.numbers_are(s13, heavy_right=20)


if __name__ == "__main__":
    unittest.main()
