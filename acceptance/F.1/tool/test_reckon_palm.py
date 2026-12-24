"""Statement 19 for round six, decision Z1: statement 5 compares inside the palm-down blocks (the form is
harness/F.1/SESSION.md, statement 5: palm-first strokes, palm-down and palm-free samples, `palm_change_share`,
`free_block_diff_share`, the rule, and the `none` of its two floors).

Every session is made up in `f1.py` and its numbers are worked out by hand in the comments, as literals. A comment on each
test names the wrong reckoning that it catches. Nothing here is a line, a point or a figure of the owner's sittings: the
sessions only have the shape of what the second sitting showed (a heel that lands after the finger, a finger that reads
lower beside a heel that was planted first).

The sessions: `heel_log` is the plain log of `block_log` (the slow stroke and the touches, and two strokes of 26 samples in
each up block at pressure `up`) with its palm-down blocks made here, one stroke at a time by `heel_stroke`.
"""

from __future__ import annotations

import unittest

from f1 import Log, ReckonCase
from test_reckon_force import block_log
from test_reckon_private import arrives, slow_block, slow_contact

LINE = r"(?m)^s005 none: part 5 had no palm set down beside a drawing finger$"


def heel_stroke(
    log: Log, tag: str, t0: int, n: int, heel_from: int, before: float, after: float, heel: float = 7, identifier: int = 1,
) -> None:
    """A finger stroke of `n` samples, 10 ms and 1 mm apart (100 mm/s, so every sample but the first moves), pressure
    `before` up to the sample of index `heel_from` and `after` from it; and a heel (identifier 2, pressure `heel`, not
    moving, 16 mm from the finger) in the scans of the finger's samples from index `heel_from` on. With `heel_from` 0 the
    heel is on the pad in the scan of the finger's first sample: the stroke is palm-first. The moving samples are those of
    index 1 to `n` - 1: `heel_from` - 1 of them have no heel beside them (none where `heel_from` is 0 or 1) and the rest
    have."""
    pressures = [before if i < heel_from else after for i in range(n)]
    log.contact_stroke(5, tag, pressures, steps=[1] * (n - 1), t0=t0, identifier=identifier)
    scans = list(log.last_scans)[heel_from:]
    if scans:
        log.contact_stroke(
            5, tag, [heel] * len(scans), steps=[0] * (len(scans) - 1), t0=t0 + 10 * heel_from, y=0.25, identifier=2,
            scans=scans,
        )


def heel_log(
    blocks: tuple[list[tuple], list[tuple]], up: float = 40, heel: tuple[float, float] = (7, 7)
) -> Log:
    """The log of `block_log` with no stroke in its palm-down blocks and two in each up block, at pressure `up`; then the
    palm-down blocks, each a list of strokes `(count, n, heel_from, before, after)`: `count` strokes of `n` samples whose
    heel lands at the sample `heel_from`, the finger reading `before` until it and `after` from it (see `heel_stroke`).
    `heel` is the heel's pressure in each block. The strokes of a block are 100 ms beyond one another's ends, from rx 10000
    (`down1`) and 50000 (`down2`)."""
    log = block_log(up, up, up, up, counts=(0, 2, 0, 2))
    for tag, first, strokes, weight in (("down1", 10000, blocks[0], heel[0]), ("down2", 50000, blocks[1], heel[1])):
        t0 = first
        for count, n, heel_from, before, after in strokes:
            for _ in range(count):
                heel_stroke(log, tag, t0, n, heel_from, before, after, weight)
                t0 += 10 * n + 100
    return log


def same(count: int, n: int, heel_from: int, before: float, after: float) -> tuple[list[tuple], list[tuple]]:
    """`count` strokes alike in each palm-down block."""
    return [(count, n, heel_from, before, after)], [(count, n, heel_from, before, after)]


NEW = [
    "median_palm_down", "median_palm_free", "median_palm_free_down1", "median_palm_free_down2", "palm_down_samples",
    "palm_down_strokes", "palm_change_share", "palm_change_signed", "free_block_diff_share", "palm_first_samples",
    "median_palm_first", "palm_pressure_median", "heel_down_change_median",
]


class Rule(ReckonCase):
    """The rule: holds where `palm_change_share` is under 0.15 or no more than `free_block_diff_share`, else fails."""

    def test_s019_z1_a_heel_that_lands_late_with_the_finger_unchanged_holds_where_the_old_bar_gave_none(self) -> None:
        # (a) Ten strokes of 15 samples in each palm-down block (14 moving), the heel landing at the 10th sample: 8 moving
        # samples without it and 6 with it, the finger at 40 throughout. The heel is beside 6 of 14 of the finger's moving
        # samples (0.43: under the old bar of one half, which gave `none`). 20 strokes, 120 palm-down samples at 40
        # against 160 palm-free at 40: no change. Wrong reckoning caught: the bar on the share of the finger's samples
        # with a palm touching.
        out = self.reckon(heel_log(same(10, 15, 9, 40, 40)))
        self.check(
            out, 5, "holds", NEW,
            {
                "palm_down_samples": 120, "palm_down_strokes": 20, "median_palm_down": 40, "median_palm_free": 40,
                "palm_change_share": 0, "palm_change_signed": 0, "free_block_diff_share": 0, "palm_first_samples": 0,
                "median_palm_first": 0, "palm_touching_share_down1": 6 / 14,
            },
        )

    def test_s019_z1_a_heel_a_third_of_the_way_in_with_the_finger_unchanged_holds(self) -> None:
        # (a) again with the heel landing at the 6th sample of 15 (a third of the way in): 4 moving samples without it and
        # 10 with it in each of 20 strokes: 200 palm-down samples and 80 palm-free ones, all at 40.
        out = self.reckon(heel_log(same(10, 15, 5, 40, 40)))
        self.check(
            out, 5, "holds", NEW,
            {
                "palm_down_samples": 200, "palm_down_strokes": 20, "median_palm_down": 40, "median_palm_free": 40,
                "palm_change_share": 0, "palm_touching_share_down1": 10 / 14,
            },
        )

    def test_s019_z1_a_finger_a_quarter_lower_under_the_heel_fails_with_the_blocks_alike(self) -> None:
        # (b) The session of (a) with the finger at 30 once the heel is down and 40 before it, in both blocks alike: the
        # palm-down median 30 against the palm-free 40: a change of 0.25 (-0.25 with its sign), and the two blocks' palm-free
        # medians are both 40, so the difference between them is 0. 0.25 is not under 0.15 and is more than 0. Wrong
        # reckoning caught: the old bar (`none` at 0.43), or a comparison of the kinds (the up blocks are at 40 too).
        out = self.reckon(heel_log(same(10, 15, 9, 40, 30)))
        self.check(
            out, 5, "fails", NEW,
            {
                "palm_down_samples": 120, "median_palm_down": 30, "median_palm_free": 40, "palm_change_share": 0.25,
                "palm_change_signed": -0.25, "free_block_diff_share": 0,
            },
        )

    def test_s019_z1_the_same_fall_with_the_heel_a_third_of_the_way_in_fails_too(self) -> None:
        # (b) with the heel at the 6th sample: 200 palm-down samples at 30, 80 palm-free at 40.
        out = self.reckon(heel_log(same(10, 15, 5, 40, 30)))
        self.check(
            out, 5, "fails", NEW,
            {"palm_down_samples": 200, "median_palm_down": 30, "median_palm_free": 40, "palm_change_share": 0.25},
        )

    def test_s019_z1_a_rise_under_the_heel_is_a_change_with_its_sign_and_fails_too(self) -> None:
        # The finger at 40 before the heel and 50 after: 0.25 and +0.25. Wrong reckoning caught: a signed share compared
        # with 0.15 (a rise would hold).
        out = self.reckon(heel_log(same(10, 15, 9, 40, 50)))
        self.check(out, 5, "fails", values={"palm_change_share": 0.25, "palm_change_signed": 0.25})

    def test_s019_z1_blocks_drawn_harder_throughout_with_the_palm_changing_nothing_hold(self) -> None:
        # (f) The palm-down blocks are drawn at 60 from the first sample to the last and the up blocks at 40; the heel
        # lands at the 6th sample of 15. The four-block comparison of round five fails this (the kinds' medians are 60
        # and 40: 0.5 of 40, the blocks agree) and the rule of round six compares inside the blocks: 60 against 60. The old
        # numbers are still given and still say so. Wrong reckoning caught: the comparison of the kinds.
        out = self.reckon(heel_log(same(10, 15, 5, 60, 60), up=40))
        self.check(
            out, 5, "holds", NEW + ["median_down", "median_up", "kind_diff_share", "block_diff_share"],
            {
                "palm_change_share": 0, "median_palm_down": 60, "median_palm_free": 60, "median_down": 60,
                "median_up": 40, "kind_diff_share": 0.5, "block_diff_share": 0,
            },
        )

    def blocks_apart(self, down1_palm: float, down2_palm: float):
        """Ten strokes of 15 samples in each block, the heel at the 10th sample: palm-free samples at 40 in `down1` and at
        60 in `down2` (80 of each, a palm-free median of 50 over the two and a block difference of 20 over 50: 0.4), and
        palm-down samples (60 in each block) at `down1_palm` and at `down2_palm`: 120 samples, 20 strokes."""
        return self.reckon(
            heel_log(([(10, 15, 9, 40, down1_palm)], [(10, 15, 9, 60, down2_palm)]))
        )

    def test_s019_z1_a_change_above_15_in_100_but_not_above_the_difference_of_the_free_blocks_holds(self) -> None:
        # (e) The palm-down samples at 28 and 42 (sixty of each, a median of 35) against palm-free 40 and 60 (eighty of
        # each, a median of 50): a change of 15 over 50 is 0.3 (-0.3 with its sign), above 0.15; the free blocks differ
        # by 20 over 50, 0.4; 0.3 is not above it. Wrong reckoning caught: the bar of 0.15 alone (fails).
        out = self.blocks_apart(28, 42)
        self.check(
            out, 5, "holds", NEW,
            {
                "median_palm_down": 35, "median_palm_free": 50, "median_palm_free_down1": 40,
                "median_palm_free_down2": 60, "palm_change_share": 0.3, "palm_change_signed": -0.3,
                "free_block_diff_share": 0.4, "palm_down_samples": 120,
            },
        )

    def test_s019_z1_a_change_equal_to_the_difference_of_the_free_blocks_holds(self) -> None:
        # (e) Palm-down at 20 and 40 (median 30): 20 over 50 is 0.4, the free blocks' 0.4: not above it. Wrong reckoning
        # caught: `under` taken for `no more than`.
        out = self.blocks_apart(20, 40)
        self.check(out, 5, "holds", values={"palm_change_share": 0.4, "free_block_diff_share": 0.4})

    def test_s019_z1_a_change_above_the_difference_of_the_free_blocks_fails(self) -> None:
        # Palm-down at 10 and 40 (median 25): 25 over 50 is 0.5, above 0.4.
        out = self.blocks_apart(10, 40)
        self.check(out, 5, "fails", values={"palm_change_share": 0.5, "free_block_diff_share": 0.4})

    def test_s019_z1_the_medians_are_over_the_two_blocks_together_and_not_the_mean_of_the_blocks(self) -> None:
        # `down1` has twenty strokes and `down2` ten, the heel at the 10th sample of 15: palm-free 160 samples at 40 in
        # `down1` and 80 at 60 in `down2` (a median over the 240 of 40; the mean of the blocks' medians would be 50), and
        # palm-down 120 at 30 and 60 at 42 (a median over the 180 of 30; the mean of the blocks' medians 36). The change is
        # 10 over 40, 0.25, and the free blocks differ by 20 over 40, 0.5: it holds. Wrong reckoning caught: the mean of
        # the blocks' medians (50 and 36), or the medians over the blocks one at a time.
        log = heel_log(([(20, 15, 9, 40, 30)], [(10, 15, 9, 60, 42)]))
        out = self.reckon(log)
        self.check(
            out, 5, "holds", NEW,
            {
                "median_palm_free": 40, "median_palm_free_down1": 40, "median_palm_free_down2": 60,
                "median_palm_down": 30, "palm_change_share": 0.25, "free_block_diff_share": 0.5,
                "palm_down_samples": 180, "palm_down_strokes": 30,
            },
        )

    def test_s019_z1_exactly_15_in_100_is_not_under_it(self) -> None:
        # The finger at 40 before the heel and 34 after, the blocks alike: 6 over 40 is 0.15 and no free-block
        # difference: fails. At 35 it is 0.125: holds. Wrong reckoning caught: `under 0.15` taken as `at most`.
        out = self.reckon(heel_log(same(10, 15, 9, 40, 34)))
        self.check(out, 5, "fails", values={"palm_change_share": 0.15, "free_block_diff_share": 0})
        out = self.reckon(heel_log(same(10, 15, 9, 40, 35)))
        self.check(out, 5, "holds", values={"palm_change_share": 0.125, "palm_change_signed": -0.125})

    def test_s019_z1_with_no_palm_free_sample_the_shares_are_nought_and_it_holds(self) -> None:
        # A choice that the form's convention makes (a share of nothing is 0): every moving sample of every stroke has the
        # heel beside it (it lands at the second sample), so there is nothing to compare with. 4 strokes of 26 samples: 100
        # palm-down samples at 22.
        out = self.reckon(heel_log(same(2, 26, 1, 22, 22), up=22))
        self.check(
            out, 5, "holds", NEW,
            {"palm_down_samples": 100, "median_palm_free": 0, "palm_change_share": 0, "free_block_diff_share": 0},
        )


def mixed() -> Log:
    """Ten ordinary strokes in each palm-down block (15 samples, the heel at the 10th, the finger at 40 throughout:
    120 palm-down samples, 160 palm-free) and, in each block, three palm-first strokes of 15 samples at 28 (14 moving
    samples each: 84 in all), and three more whose heel touches the first scan alone and goes (a finger at 10: 84 more
    palm-first samples, and no palm beside the rest of the stroke)."""
    log = heel_log(same(10, 15, 9, 40, 40))
    for tag, t0 in (("down1", 20000), ("down2", 60000)):
        for k in range(3):
            heel_stroke(log, tag, t0 + 500 * k, 15, 0, 28, 28)
        for k in range(3):
            start = t0 + 5000 + 500 * k
            log.contact_stroke(5, tag, [10] * 15, steps=[1] * 14, t0=start, identifier=1)
            scans = list(log.last_scans[:1])
            log.contact_stroke(5, tag, [7], t0=start, y=0.25, identifier=2, scans=scans)
    return log


class PalmFirst(ReckonCase):
    """A stroke whose first touching sample has a palm touching in its scan is palm-first: its samples are in no number of
    the rule, and are counted beside it."""

    def test_s019_z1_every_heel_down_before_its_finger_gives_none_with_the_new_line_whatever_the_pressures(self) -> None:
        # (c) Twenty strokes of 15 samples with the heel on the pad from the first scan: all palm-first. First with the
        # finger at 25 (the up blocks 40: the old rule failed it by 0.375), then at 40 (the old rule held it). Wrong
        # reckoning caught: the old line (`had no palm on the pad`) or a verdict over strokes that were palm-first.
        for pressure in (25, 40):
            with self.subTest(pressure=pressure):
                out = self.reckon(heel_log(same(10, 15, 0, pressure, pressure)))
                self.assertRegex(out.stdout, LINE, out.said())
                self.assertFalse(out.has(5))

    def test_s019_z1_palm_first_samples_are_counted_beside_the_rule_and_are_in_no_number_of_it(self) -> None:
        # Six palm-first strokes of 28 (14 moving samples each: 84) and six of 10 whose heel is there for the first scan
        # alone (84): 168 palm-first samples, of median 19 (the middle of 84 at 10 and 84 at 28). The ordinary strokes are as
        # in (a): 120 palm-down and 160 palm-free samples at 40, no change. Wrong reckoning caught: a palm-first stroke's
        # samples among the palm-down ones (median 40 still, but 20 strokes become 26 and the samples 288), or among the
        # palm-free ones (the palm-free median would be 28 or 10, and the change 0.3 or more).
        out = self.reckon(mixed())
        self.check(
            out, 5, "holds", NEW,
            {
                "palm_first_samples": 168, "median_palm_first": 19, "palm_down_samples": 120, "palm_down_strokes": 20,
                "median_palm_down": 40, "median_palm_free": 40, "palm_change_share": 0,
            },
        )

    def test_s019_z1_a_session_of_palm_first_strokes_and_a_few_others_gives_none_by_the_floors(self) -> None:
        # Twenty strokes palm-first and two others with 14 palm-down samples each (28 in 2 strokes): under both floors.
        out = self.reckon(heel_log(([(10, 15, 0, 30, 30), (1, 15, 1, 40, 40)], [(10, 15, 0, 30, 30), (1, 15, 1, 40, 40)])))
        self.assertRegex(out.stdout, LINE, out.said())
        self.assertFalse(out.has(5))


class Floors(ReckonCase):
    """None, with the new line, where `palm_down_samples` is under 100 or `palm_down_strokes` under 3."""

    def stroke(self, down: int) -> tuple:
        """A stroke with `down` palm-down samples after 5 palm-free ones, at 40 throughout (6 + `down` samples)."""
        return (1, 6 + down, 6, 40, 40)

    def test_s019_z1_palm_down_samples_in_two_strokes_only_give_none(self) -> None:
        # (d) One stroke in each block, with 60 palm-down samples: 120 samples in 2 strokes, under the 3 strokes. Wrong
        # reckoning caught: the floor of samples alone.
        out = self.reckon(heel_log(([self.stroke(60)], [self.stroke(60)])))
        self.assertRegex(out.stdout, LINE, out.said())
        self.assertFalse(out.has(5))

    def test_s019_z1_99_palm_down_samples_in_three_strokes_give_none(self) -> None:
        # (d) 33 samples in each of 3 strokes (two in `down1`, one in `down2`): 99, one under the floor.
        out = self.reckon(heel_log(([self.stroke(33), self.stroke(33)], [self.stroke(33)])))
        self.assertRegex(out.stdout, LINE, out.said())
        self.assertFalse(out.has(5))

    def test_s019_z1_exactly_100_palm_down_samples_in_4_strokes_are_enough(self) -> None:
        # Four strokes of 25 palm-down samples (and 5 palm-free ones each). Wrong reckoning caught: `at least 100` taken as
        # `above 100`.
        out = self.reckon(heel_log(([self.stroke(25), self.stroke(25)], [self.stroke(25), self.stroke(25)])))
        self.check(out, 5, "holds", NEW, {"palm_down_samples": 100, "palm_down_strokes": 4})

    def test_s019_z1_exactly_three_strokes_are_enough(self) -> None:
        # Three strokes of 40 palm-down samples (120): the floor of strokes is met by 3. Wrong reckoning caught: `at least
        # 3` taken as `above 3`.
        out = self.reckon(heel_log(([self.stroke(40), self.stroke(40)], [self.stroke(40)])))
        self.check(out, 5, "holds", NEW, {"palm_down_samples": 120, "palm_down_strokes": 3})

    def test_s019_z1_a_part_with_no_heel_at_all_gives_the_new_line(self) -> None:
        # No palm touches beside any finger of the two blocks (the slow stroke has its own heels, which are no part of the
        # floors): the old line said `had no palm on the pad`. Wrong reckoning caught: the old line.
        out = self.reckon(block_log(22, 20, 22, 20, palmed=(0, 0)))
        self.assertRegex(out.stdout, LINE, out.said())
        self.assertFalse(out.has(5))
        self.assertNotIn("had no palm on the pad", out.stdout)

    def test_s019_z1_none_for_the_floors_says_a_part_not_finished_first(self) -> None:
        # Passes now: the order of the checks (a part left in its middle comes before the floors).
        log = heel_log(same(10, 15, 0, 40, 40))
        log.unfinished(5)
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s005 none: part 5 was not finished$", out.said())

    def test_s019_z1_the_floors_cost_the_verdict_of_a_pass_of_palms_nothing_else(self) -> None:
        # A pass of the wait `palms` over a part whose floors are met gives the verdict (Y2 under the new rule), and over
        # one whose floors are not gives the new line.
        log = heel_log(same(10, 15, 9, 40, 40))
        log.pass_key(5, 90000, "palms")
        out = self.reckon(log)
        data = self.check(out, 5, "holds", values={"palm_down_samples": 120})
        self.assertIn("the wait palms was passed in part 5 with 3 arrivals counted", data["note"])
        log = heel_log(same(10, 15, 0, 40, 40))
        log.pass_key(5, 90000, "palms")
        out = self.reckon(log)
        self.assertRegex(out.stdout, LINE, out.said())


class Numbers(ReckonCase):
    """The figures beside the rule: the palm's pressure, the slow stroke's change under the heel, and the note."""

    def test_s019_z1_the_palms_pressure_median_is_over_its_touching_samples_in_the_two_blocks(self) -> None:
        # The heel's pressure is 6 in `down1` and 10 in `down2`, equal numbers of samples (60 of each: the middle of the
        # two is 8). The slow stroke's heels (50) and nothing of the up blocks are in it. Wrong reckoning caught: the slow
        # stroke's palm counted too (the median would be 10), or only one block's.
        out = self.reckon(heel_log(same(10, 15, 9, 40, 40), heel=(6, 10)))
        self.check(out, 5, "holds", ["palm_pressure_median"], {"palm_pressure_median": 8})

    def slow(self, second: bool = False) -> Log:
        """The plain session (a) with its slow stroke made here: the finger (identifier 1) from rx 5000 to 6500, a contact
        every 10 ms, at 40 until 5599, 36 from 5600 to 5900 and 50 after; a heel (identifier 2, pressure 50, not moving)
        from 5600 to 5900, its arrival an event at 5600. With `second`, another heel from 6300 to 6450 with its event, the
        finger lifting at 6500: it has 5 samples after the heel's last, under the 10 that the figure asks."""
        log = slow_block(heel_log(same(10, 15, 9, 40, 40)))
        slow_contact(log, 1, 5000, 6500, lambda rx: 40 if rx < 5600 else 36 if rx <= 5900 else 50, 0.5, 0.5)
        first = slow_contact(log, 2, 5600, 5900, 50, 0, 0.25)
        arrives(log, 5600, 2, 1, first)
        if second:
            again = slow_contact(log, 2, 6300, 6450, 50, 0, 0.25)
            arrives(log, 6300, 2, 1, again)
        return log

    def test_s019_z1_the_change_of_the_finger_under_the_heel_is_against_the_mean_of_the_two_sides(self) -> None:
        # One arrival: the finger's median from 5600 to the heel's last sample (5900) is 36; the 300 ms before (5300 to 5590)
        # are 40 and the 300 ms after the heel's last sample (5910 to 6200) are 50: the mean of the medians is 45 and the
        # change is -9 over 45, -0.2. Wrong reckoning caught: the pressure before alone (-0.1), the after alone (-0.28), a
        # window of 100 ms (the finger is at 36 for the 100 ms after the arrival and 40 for the 100 ms before it: -0.1).
        out = self.reckon(self.slow())
        self.check(
            out, 5, "holds", ["heel_down_change_median", "palm_arrivals_while_drawing"],
            {"heel_down_change_median": -0.2, "palm_arrivals_while_drawing": 1},
        )

    def test_s019_z1_an_arrival_with_fewer_than_10_finger_samples_after_the_heel_is_left_out(self) -> None:
        # The second heel (6300 to 6450) has 5 finger samples after its last (6460 to 6500): left out, though it is one of
        # the arrivals that the finger's pressure around it is read for (50 throughout: its change would be 0, and the
        # median of -0.2 and 0 is -0.1). Wrong reckoning caught: leaving no arrival out.
        out = self.reckon(self.slow(second=True))
        self.check(
            out, 5, "holds", ["heel_down_change_median"],
            {"heel_down_change_median": -0.2, "palm_arrivals_while_drawing": 2},
        )

    def test_s019_z1_with_no_arrival_the_change_is_nought(self) -> None:
        # The finger alone in the slow stroke: no arrival, and the number is there and 0.
        log = slow_block(heel_log(same(10, 15, 9, 40, 40)))
        slow_contact(log, 1, 5000, 6500, 40, 0.5, 0.5)
        out = self.reckon(log)
        self.check(out, 5, "holds", ["heel_down_change_median"], {"heel_down_change_median": 0})

    def test_s019_z1_the_note_says_what_the_verdict_is_over(self) -> None:
        # Session (a): 120 palm-down samples in 20 strokes, none palm-first; the heel's pressure is 7.
        out = self.reckon(heel_log(same(10, 15, 9, 40, 40)))
        data = self.check(out, 5, "holds")
        for sentence in (
            "The verdict is over 120 palm-down samples in 20 strokes.",
            "0 moving samples were palm-first.",
            "palm_pressure_median says how heavy a palm was tried.",
        ):
            self.assertIn(sentence, data["note"])

    def test_s019_z1_the_note_counts_the_palm_first_samples(self) -> None:
        # `PalmFirst.mixed`: 168 palm-first samples.
        out = self.reckon(mixed())
        data = self.check(out, 5, "holds")
        self.assertIn("168 moving samples were palm-first.", data["note"])
        self.assertIn("The verdict is over 120 palm-down samples in 20 strokes.", data["note"])

    def test_s019_z1_the_numbers_of_the_old_rule_are_still_given_and_in_no_check(self) -> None:
        # The names of the old rule, with the palm-down blocks at 60 and the up at 40: all there (see the session of (f)).
        out = self.reckon(heel_log(same(10, 15, 5, 60, 60), up=40))
        data = self.result(out, 5)
        for name in (
            "median_down", "median_up", "median_down1", "median_up1", "median_down2", "median_up2", "block_diff_down",
            "block_diff_up", "kind_diff", "kind_diff_share", "block_diff_share", "palm_touching_share_down1",
            "palm_touching_share_down2",
        ):
            self.assertIn(name, data["numbers"])
        self.assertEqual(data["verdict"], "holds")


if __name__ == "__main__":
    unittest.main()
