"""Statement 6 of unit F.6, the part for statement 21 of round 5d: a click made for a named tile comes in under 3 s
at the median, right or wrong.

The sessions are those of `f6_sessions_d`, whose sixty choices (`click-mid-1`, `click-mid-2` and `click-full`) are worked out by hand in
that module's head: 57 right, 59 timed, a median of 1,650 ms, and a count for each candidate of its own. Each test says in one line
which wrong reckoning it catches. The rule holds the median alone: the count of right choices is reported, since the half that asked for
57 of the sixty failed in the owner's sitting (statement 21's words).
"""

from __future__ import annotations

import re
import unittest

from f6_reckon_case import S21, S21_C, S21_SLIP, Reckoned
from f6_sessions_b import PAD_ON
from f6_sessions_c import COMMIT_C, STAMP_C, good_c
from f6_sessions_d import LEG_BASE, SPECIAL, STAMP_ALL_D, STAMP_D, good_d, scripted_all_d, session_d, with_changes

LEGS = ("click-mid-1", "click-mid-2", "click-full")
# The sentence the note says first, whatever sessions are given (SESSION.md, "Statement 21"): the half that failed, with the
# session and the commit of the sitting it failed in. These are the words of the statement and no figure of a made-up log.
FAILED = (
    "Round 5d asked as well that at least 57 of the sixty choices pick the named tile, and 54 did: that half failed "
    "(session 2026-12-22T19-36-44Z, commit d4022b4), and the design was changed on it (file 08 section 4.8)."
)


def none_right() -> dict[str, dict[int, dict[str, object]]]:
    """Every one of the sixty wrong: each picks the neighbour, and the tap-to-click, which picks its target whatever it says,
    has a `why` that picks nothing."""
    out: dict[str, dict[int, dict[str, object]]] = {leg: {n: {"picked": "X"} for n in range(1, 21)} for leg in LEGS}
    out["click-mid-2"][5] = {"why": "no_touch", "picked": None, "effect": "none"}
    return out


def times(ms: float, **but: float) -> dict[str, dict[int, dict[str, object]]]:
    """Every choice of the three legs at `ms`, the choices in `but` (a leg and number, as `click_mid_2_3`) at the time given."""
    out: dict[str, dict[int, dict[str, object]]] = {leg: {n: {"time_ms": ms} for n in range(1, 21)} for leg in LEGS}
    for key, value in but.items():
        leg, n = key.rsplit("_", 1)
        out[leg.replace("_", "-")][int(n)] = {"time_ms": value}
    return out


def passed(ago: float, tile: str = "X", frm: str | None = "T", stood: object = 450, **more: object) -> dict[str, object]:
    """A `pass` line `ago` ms before the press: the line came onto `tile` from `frm`, where it had stood `stood` ms."""
    return dict(ago=ago, tile=tile, frm=frm, stood=stood, **more)


def slid(since: float = 40, *passes: dict[str, object], **more: object) -> dict[str, object]:
    """A press on the neighbour `X`, `since` ms after the line came onto it; the `pass` lines given, or one from the target."""
    return dict(at_press="X", picked="X", since_ms=since, passes=list(passes) or [passed(since)], **more)


class Statement21(Reckoned):
    def test_s006_s021_the_good_session_holds_with_the_numbers_of_the_rule_and_the_legs(self) -> None:
        # Wrong if: 60 choices are not counted, fingers is timed, a wrong choice is right, or the median is of the sixty or the mean.
        out = self.only_d()
        s21 = self.form(out, "s021", "holds", S21)
        self.numbers_are(
            s21, choices=60, right=57, timed=59, median_ms=1650,
            click_mid_1_choices=20, click_mid_1_right=19, click_mid_1_timed=20, click_mid_1_median_ms=1525,
            click_mid_2_choices=20, click_mid_2_right=18, click_mid_2_timed=19, click_mid_2_median_ms=1650,
            click_full_choices=20, click_full_right=20, click_full_timed=20, click_full_median_ms=1725,
        )  # fmt: skip
        # The `time_ms` of the sixty run 1,050 to 2,200, so their median (the mean of the 30th and 31st, 1,600 and 1,650) is 1,625; the
        # `first_at` less `shown_at` of the 57 that have one is 400 + 10 n, median 510; three have none (`NO_FIRST`).
        self.numbers_are(s21, press_median_ms=1625, look_median_ms=510, look_none=3)

    def test_s006_s021_each_candidate_is_counted_by_its_own_field_and_a_candidate_with_no_tile_is_not_right(self) -> None:
        # Wrong if: one count stands for two candidates, the release is read from the down line, or `none` counts as a hit.
        s21 = self.form(self.only_d(), "s021", "holds", S21)
        self.numbers_are(
            s21, cand_at_press=56, cand_at_release=55, cand_back300=54, cand_back150=53, cand_back100=52, cand_longest=51,
            cand_raw=50, choices_tap=1, choices_no_up=1,
        )  # fmt: skip

    def test_s006_s021_the_choices_where_the_take_back_would_differ_are_counted_by_which_candidate_was_right(self) -> None:
        # Wrong if: `back_differs` is read from the candidates' own difference, or the right ones are counted over all sixty.
        s21 = self.form(self.only_d(), "s021", "holds", S21)
        self.numbers_are(s21, back_differs=4, back_differs_press_right=3, back_differs_back_right=1)

    def test_s006_s021_a_lift_is_read_from_the_lift_line_that_names_the_click_whenever_it_came(self) -> None:
        # Wrong if: the lift is read from the `choice` line's `lift_*` fields, which a lift 2 s later leaves `none`.
        s21 = self.form(self.only_d(), "s021", "holds", S21)
        self.numbers_are(s21, lifted=56, lifted_right=55)

    def test_s006_s021_the_choices_that_picked_nothing_are_told_by_why(self) -> None:
        # Wrong if: a choice with no touch or two fingers is counted as one that picked a wrong tile.
        s21 = self.form(self.only_d(), "s021", "holds", S21)
        self.numbers_are(s21, nothing_fingers=1, nothing_no_record=1, nothing_no_touch=0)

    def test_s006_s021_the_kinds_of_every_click_of_the_session_are_counted(self) -> None:
        # Wrong if: only the sixty are counted, or an `unknown` is a press, or the tap-to-click is not one.
        s21 = self.form(self.only_d(), "s021", "holds", S21)
        self.numbers_are(s21, clicks_press=97, clicks_tap=1, clicks_unknown=1)

    def test_s006_s021_the_legs_beside_the_three_are_counted_by_leg_and_by_what_the_choice_carries(self) -> None:
        # Wrong if: `click-tempt`, `click-12` or `click-48` are among the sixty, or the marks are counted by leg alone.
        s21 = self.form(self.only_d(), "s021", "holds", S21)
        self.numbers_are(
            s21, click_tempt_choices=12, click_tempt_right=10, click_tempt_median_ms=2125,
            tempt_edge_choices=6, tempt_edge_right=6, tempt_edge_median_ms=2100,
            tempt_touching_choices=6, tempt_touching_right=4, tempt_touching_median_ms=2150,
            click_12_choices=6, click_12_right=5, click_12_median_ms=2350,
            click_48_choices=6, click_48_right=6, click_48_median_ms=2550,
            marks_plate_choices=6, marks_plate_right=6, marks_plate_median_ms=2100, marks_plate_value_median=0.62,
            marks_ring_choices=6, marks_ring_right=5, marks_ring_median_ms=2200, marks_ring_value_median=0.64,
            mark_seen=1, mark_kept=2,
        )  # fmt: skip

    def test_s006_s021_the_count_of_right_choices_decides_nothing(self) -> None:
        # Wrong if: a least count of right choices is still held (57, or any other), so that 56 or none right fails, or the count
        # is no longer reported.
        s21 = self.form(self.only_d(with_changes({"click-mid-1": {1: {"picked": "X"}}})), "s021", "holds", S21)
        self.numbers_are(s21, choices=60, right=56)
        s21 = self.form(self.only_d(with_changes(none_right())), "s021", "holds", S21)
        self.numbers_are(s21, choices=60, right=0, timed=59, median_ms=1650)

    def test_s006_s021_a_session_with_no_timed_choice_fails_and_does_not_hold_on_a_median_of_0(self) -> None:
        # Wrong if: the 0 that stands for no median is read as a median under 3,000. All sixty are made with two fingers down.
        gone = dict(fingers=2, why="fingers", picked=None, effect="none", lift=None)
        changes = {leg: {n: dict(gone) for n in range(1, 21)} for leg in LEGS}
        s21 = self.form(self.only_d(with_changes(changes)), "s021", "fails", S21)
        self.numbers_are(s21, choices=60, right=0, timed=0, median_ms=0)

    def test_s006_s021_the_note_says_first_that_the_half_on_the_count_failed_whatever_the_verdict(self) -> None:
        # Wrong if: the note lacks the sentence, words it otherwise, says it only where the count is short or the verdict is one
        # way, or puts the figures of 5c before it.
        five_c = f"Round 5c's figures beside it come from {STAMP_C} on {COMMIT_C}."
        for label, parts, verdict in (("holds", good_d(), "holds"), ("fails", with_changes(times(3000)), "fails")):
            with self.subTest(label):
                out = self.only_d(parts)
                self.assertIn("s021", out.results, out.describe())
                self.assertEqual(verdict, out.results["s021"]["verdict"])
                self.assertTrue(self.note(out, "s021").startswith(FAILED), self.note(out, "s021"))
        note = self.note(self.go([(STAMP_C, good_c()), (STAMP_D, good_d())]), "s021")
        self.assertTrue(note.startswith(FAILED), note)
        self.assertIn(five_c, note[len(FAILED):], note)

    def test_s006_s021_a_median_of_2999_holds_and_3000_fails(self) -> None:
        # Wrong if: the limit is 2,999 or 3,001, or inclusive.
        s21 = self.form(self.only_d(with_changes(times(2999))), "s021", "holds", S21)
        self.numbers_are(s21, median_ms=2999)
        s21 = self.form(self.only_d(with_changes(times(3000))), "s021", "fails", S21)
        self.numbers_are(s21, median_ms=3000, right=57)

    def test_s006_s021_the_median_of_an_even_count_of_timed_choices_is_the_mean_of_the_two_middle_times(self) -> None:
        # Wrong if: the upper or the lower of the two middle times is taken. Two choices made with two fingers (mid-1 7 is made one, so
        # that the 57 right stay 57) leave 58 timed: 29 at `low` and 29 at `high`, so the median is their mean. 2,998 and 3,000 give 2,999
        # and hold (the upper would fail); 2,999 and 3,001 give 3,000 and fail (the lower would hold).
        fingers = {**SPECIAL[("click-mid-2", 3)], "back_differs": 0, "time_ms": 90000}
        for low, high, verdict, median in ((2998, 3000, "holds", 2999), (2999, 3001, "fails", 3000)):
            with self.subTest(low=low, high=high):
                changes = times(high)
                for n in range(1, 21):
                    changes["click-mid-1"][n] = {"time_ms": low}
                for n in (1, 2, 4, 5, 6, 7, 8, 9, 10, 11):  # ten choices of mid-2 (the third is made with two fingers, already)
                    changes["click-mid-2"][n] = {"time_ms": low}
                changes["click-mid-1"][7] = dict(fingers)
                s21 = self.form(self.only_d(with_changes(changes)), "s021", verdict, S21)
                self.numbers_are(s21, choices=60, right=57, timed=58, median_ms=median, click_mid_1_timed=19)

    def test_s006_s021_the_choice_with_two_fingers_is_not_timed_but_the_one_with_no_record_is(self) -> None:
        # Wrong if: the time of the two-finger choice (90,000 here) is in the median, or the no-record choice's is left out.
        s21 = self.form(self.only_d(with_changes(times(2999, click_mid_2_3=90000))), "s021", "holds", S21)
        self.numbers_are(s21, timed=59, median_ms=2999)
        # 29 choices at 100 and the no-record one at 90,000 among 59: the median is the 30th, so the 90,000 only counts as one value.
        s21 = self.form(self.only_d(with_changes(times(100, click_mid_2_9=90000))), "s021", "holds", S21)
        self.numbers_are(s21, timed=59, median_ms=100, click_mid_2_timed=19)

    def test_s006_s021_a_rule_that_is_not_at_press_gives_no_result_naming_rule(self) -> None:
        # Wrong if: choices made under another rule are counted, or the field that is read is the lift's.
        parts = good_d()
        done = False
        out = []
        for x in parts["click-mid-1"]:
            if not done and x.startswith("click n=") and " edge=down " in x:
                x = x.replace("rule=at_press", "rule=back300")
                done = True
            out.append(x)
        parts["click-mid-1"] = out
        self.lacks(self.only_d(parts), "s021", "rule")

    def test_s006_s021_a_choice_naming_no_down_click_of_its_own_leg_gives_no_result_naming_rule(self) -> None:
        # Satisfied by the code as it stands, if it reads the click of the choice's own leg (it pins what must stay).
        # Wrong if: a choice with no click to read its rule from is counted as made by the rule, or the click of another leg whose number
        # the choice names stands for its own, or an up line stands for the down. Each of the three legs, choice 5, four ways.
        for leg in LEGS:
            other = LEGS[(LEGS.index(leg) + 1) % 3]
            for how in ("unknown", "none", "other_leg", "up_only"):
                with self.subTest(leg=leg, how=how):
                    parts = good_d()
                    choice = next(x for x in parts[leg] if x.startswith("choice n=5 "))
                    own = re.search(r" click_n=(\d+)", choice).group(1)  # type: ignore[union-attr]
                    theirs = re.search(r" click_n=(\d+)", next(x for x in parts[other] if x.startswith("choice n=5 "))).group(1)  # type: ignore[union-attr]
                    lines = parts[leg]
                    if how == "unknown":
                        lines = [x.replace(f" click_n={own} ", " click_n=999999 ") if x == choice else x for x in lines]
                    elif how == "none":
                        lines = [x.replace(f" click_n={own} ", " click_n=none ") if x == choice else x for x in lines]
                    elif how == "other_leg":
                        lines = [x.replace(f" click_n={own} ", f" click_n={theirs} ") if x == choice else x for x in lines]
                    else:  # the down line of its click is gone, its up line stays
                        lines = [x for x in lines if not (x.startswith(f"click n={own} ") and " edge=down " in x)]
                    self.assertNotEqual(parts[leg], lines, "the case changes the leg")
                    parts[leg] = lines
                    self.lacks(self.only_d(parts), "s021", "rule")

    def test_s006_s021_choices_of_a_leg_not_twenty_give_no_result_naming_choices(self) -> None:
        # Wrong if: nineteen are enough, or twenty-one are cut to twenty.
        for count in (19, 21):
            with self.subTest(count=count):
                self.lacks(self.only_d(with_changes(counts={"click-full": count})), "s021", "choices")

    def test_s006_s021_a_taps_form_other_than_3_in_a_choice_gives_no_result_naming_taps(self) -> None:
        # Wrong if: the `taps` field of the leg line is read, or the field is read only of the first choice.
        parts = good_d()
        parts["click-mid-2"] = [
            x.replace(" taps=3 ", " taps=0 ") if x.startswith("choice n=20 ") else x for x in parts["click-mid-2"]
        ]
        self.lacks(self.only_d(parts), "s021", "taps")

    def test_s006_s021_each_leg_missing_is_named_in_the_order_of_the_statement(self) -> None:
        # Wrong if: a missing leg is a failure, or two are named, or the order is not mid-1, mid-2, full.
        for leg in LEGS:
            with self.subTest(leg=leg):
                self.lacks(self.only_d(session_d(**{leg.replace("-", "_"): None})), "s021", leg)
        out = self.only_d(session_d(click_mid_2=None, click_full=None))
        self.lacks(out, "s021", "click-mid-2")
        self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s021 no result ")]), out.stdout)

    def test_s006_s021_a_leg_run_again_is_read_in_its_last_standing_and_one_cut_short_is_passed_over(self) -> None:
        # Wrong if: the first standing is read, a standing cut short is read, or one that is only cut short hides the whole one.
        leg = "click-mid-1"
        whole = good_d()[leg]
        cut = [PAD_ON, *with_changes(counts={leg: 5})[leg][1:-1], "pad on=0 cause=focus trial=0 at=300.5"]  # five choices, then cut short
        bare = [PAD_ON, whole[1], "pad on=0 cause=focus trial=0 at=300.5"]  # the leg line alone, then cut short
        for lines in (cut + [PAD_ON] + whole[1:], whole + cut, whole + bare, bare + whole):
            with self.subTest(first=lines[1][:20], n=len(lines)):
                parts = good_d()
                parts[leg] = lines
                s21 = self.form(self.only_d(parts), "s021", "holds", S21)
                self.numbers_are(s21, choices=60, right=57, click_mid_1_choices=20, click_mid_1_right=19)
        # Two whole standings that differ: the last is read, not the first.
        worse = with_changes({leg: {1: {"picked": "X"}}})[leg]
        for first, last, right in ((whole, worse, 56), (worse, whole, 57)):
            with self.subTest(right=right):
                parts = good_d()
                parts[leg] = first + last
                s21 = self.form(self.only_d(parts), "s021", "holds", S21)
                self.numbers_are(s21, choices=60, right=right, click_mid_1_choices=20)

    def test_s006_s021_a_session_of_5c_beside_it_adds_the_heavier_ring_figures_and_a_note(self) -> None:
        # Wrong if: the figures of 5c are named differently, or are given where no session of 5c is, or the note is not the form's.
        out = self.go([(STAMP_C, good_c()), (STAMP_D, good_d())])
        s21 = self.form(out, "s021", "holds", S21 | S21_C)
        self.numbers_are(s21, c_heavy_choices=20, c_heavy_right=19, c_heavy_median_ms=2025)
        self.assertIn(f"Round 5c's figures beside it come from {STAMP_C} on {COMMIT_C}.", self.note(out, "s021"))
        self.form(self.only_d(), "s021", "holds", S21)

    # -----------------------------------------------------------------------------------
    # The candidate `slip` (SESSION.md, "Statement 21")
    # -----------------------------------------------------------------------------------

    def one(self, row: dict[str, object], leg: str = "click-mid-1", n: int = 1) -> dict:
        """The numbers of the good session with the one choice changed. Unchanged, the choice is a right press with no `pass`
        line, so `cand_at_press` and `cand_slip` are 56; with `at_press` the neighbour, `cand_at_press` is 55."""
        out = self.only_d(with_changes({leg: {n: row}}))
        return self.form(out, "s021", "holds", S21)

    def test_s006_s021_with_no_pass_line_slip_is_the_tile_at_the_press_and_a_tap_gives_no_tile(self) -> None:
        # Wrong if: a press with no `pass` line gives no tile, or the tap-to-click is counted (57 of the sixty, or 96 presses).
        # Of the 96 choices 95 were made by a press; the tile at the press is the target in 88 of them.
        s21 = self.form(self.only_d(), "s021", "holds", S21)
        self.numbers_are(s21, cand_slip=56, slip_press_choices=95, slip_press_right=88, slip_free_changed=0)

    def test_s006_s021_a_slip_under_100_ms_before_the_press_from_a_tile_stood_on_100_ms_gives_that_tile(self) -> None:
        # Wrong if: the slip is not forgiven, a press by `unknown` is not a press, or either limit is on the wrong side: since_ms
        # 99.999 and a stand of exactly 100 are within; a `touch_at` 0.004 ms off the reckoned time is the same time.
        for label, row in (
            ("held long enough", slid()),
            ("how unknown", slid(how="unknown", pressure_ms=None)),
            ("just inside 100 ms", slid(99.999)),
            ("stood exactly 100", slid(40, passed(40, stood=100))),
            ("touch_at 0.004 off", slid(40, passed(40, off=0.004))),
        ):
            with self.subTest(label):
                self.numbers_are(self.one(row), cand_at_press=55, cand_slip=56)

    def test_s006_s021_a_press_that_is_no_slip_gives_the_tile_at_the_press(self) -> None:
        # Wrong if: a stand under 100 ms is forgiven, since_ms of 100 is within, a landing (`by=down`) or the line's coming from
        # nothing (`from=none`) is taken for a slide, or a `stood` that is no number is read.
        for label, row in (
            ("stood too briefly", slid(40, passed(40, stood=60))),
            ("stood just under", slid(40, passed(40, stood=99.999))),
            ("at exactly 100 ms", slid(100)),
            ("a landing on another tile", slid(67, passed(67, by="down", stood=None))),
            (
                "a landing on blank space",
                slid(20, passed(20, frm=None, stood=300), before_click=["select at=1 leg=click-mid-1 what=none by=down p=6.125"]),
            ),
            ("no stood", slid(40, passed(40, stood=None))),
        ):
            with self.subTest(label):
                self.numbers_are(self.one(row), cand_at_press=55, cand_slip=55)

    def test_s006_s021_after_a_second_fingers_cancel_the_look_back_stays_within_the_new_touch(self) -> None:
        # Wrong if: the stay on a tile of the touch before the cancel is added, or the target of that touch is what `slip` gives.
        cancel = "select at=1 leg=click-mid-1 what=tile tile=w10001 by=cancel p=6.125"
        landed = slid(20, passed(60, tile="Q", frm="T", stood=None, by="down"), passed(20, tile="X", frm="Q", stood=40), before_click=[cancel])
        self.numbers_are(self.one(landed), cand_at_press=55, cand_slip=55)
        on_the_line = slid(20, passed(20, stood=50), before_click=[cancel])
        self.numbers_are(self.one(on_the_line), cand_at_press=55, cand_slip=55)

    def test_s006_s021_a_pass_line_that_is_not_the_one_of_the_change_gives_the_tile_at_the_press(self) -> None:
        # Wrong if: any `pass` line near the time is read: none at the reckoned time, one onto another tile, one of another leg,
        # or one 0.01 ms off.
        for label, row in (
            ("no pass at that time", slid(40, passed(400))),
            ("another tile's", slid(40, passed(40, tile="Q"))),
            ("another leg's", slid(40, passed(40, leg="click-mid-2"))),
            ("0.01 ms off", slid(40, passed(40, off=0.01))),
            ("0.01 ms off the other way", slid(40, passed(40, off=-0.01))),
        ):
            with self.subTest(label):
                self.numbers_are(self.one(row), cand_at_press=55, cand_slip=55)

    def test_s006_s021_a_slip_that_spoils_a_right_choice_counts_against_the_candidate(self) -> None:
        # Wrong if: the candidate is given the target wherever the press or the tile slid from is it.
        row = dict(since_ms=40, passes=[passed(40, tile="T", frm="Q")])
        self.numbers_are(self.one(row), cand_at_press=56, cand_slip=55, slip_press_right=87)

    def test_s006_s021_the_candidate_is_read_whatever_the_clicks_why(self) -> None:
        # Wrong if: a press that picked nothing is given no tile, unlike the other candidates.
        row = slid(fingers=2, why="fingers", effect="none")
        row["picked"] = None
        s21 = self.one(row)
        self.numbers_are(s21, right=56, cand_at_press=55, cand_slip=56)

    def test_s006_s021_the_named_choices_by_a_press_count_the_legs_beside_the_sixty(self) -> None:
        # Wrong if: `slip_press_*` are of the sixty alone, a choice of `marks` or `click-12` is not counted, or a tap-to-click is
        # a press. The fifth of `click-12` and the fourth of `marks` are wrong presses; each is a slip here.
        changes = {"click-12": {5: slid()}, "marks": {4: slid()}}
        s21 = self.form(self.only_d(with_changes(changes)), "s021", "holds", S21)
        self.numbers_are(s21, cand_slip=56, slip_press_choices=95, slip_press_right=90)
        tap = dict(how="tap", pressure_ms=None, at_press=None, since_ms=None, tap_lift=True, lift=None)
        s21 = self.form(self.only_d(with_changes({"marks": {1: tap}})), "s021", "holds", S21)
        self.numbers_are(s21, slip_press_choices=94, slip_press_right=87)
        out = self.only_d(session_d(marks=None, click_tempt=None, click_12=None, click_48=None))
        self.assertIn("s021", out.results, out.describe())
        self.numbers_are(out.results["s021"]["numbers"], slip_press_choices=59, slip_press_right=56)

    def test_s006_s021_slip_free_changed_counts_the_presses_of_free_that_would_pick_another_tile(self) -> None:
        # Wrong if: a press that picked nothing is counted, a press that is no slip is, an `unknown` is not a press, or the number
        # is given where the session has no `free`.
        def freed(*cases: tuple[int, str, int]) -> dict[str, list[str]]:
            parts = good_d()
            lines = list(parts["free"])
            for k, why, stood in cases:  # the k-th click of `free`, made 40 ms after a slide from another tile
                at = next(i for i, x in enumerate(lines) if x.startswith("click n=") and " edge=down " in x
                          and f" down_at={LEG_BASE['free'] + 20_000 * k} " in x)  # fmt: skip
                line = lines[at].replace(" since_ms=500 ", " since_ms=40 ").replace(" why=none ", f" why={why} ")
                if why != "none":
                    line = re.sub(r" picked=\S+ effect=\S+ ", " picked=none effect=none ", line)
                slide = (
                    f"pass seq=none at={2000 * k - 40} touch_at={LEG_BASE['free'] + 20_000 * k - 40} leg=free sheet=mid "
                    f"tile=w{70000 + k - 1} from=w79999 by=move stood={stood} since_tap=none frame={9000 + k} form=3 slow_ms=100 "
                    "gap_ms=60 tap=none why=gap p=6.125"
                )
                lines[at : at + 1] = [slide, line]
            parts["free"] = lines
            return parts

        for label, cases, changed in (
            ("one slip", ((1, "none", 450),), 1),
            ("one too brief", ((1, "none", 60),), 0),
            ("a slip that picked nothing beside one that picked", ((1, "none", 450), (2, "fingers", 450)), 1),
            ("an unknown press too", ((1, "none", 450), (3, "none", 450)), 2),
        ):
            with self.subTest(label):
                s21 = self.form(self.only_d(freed(*cases)), "s021", "holds", S21)
                self.numbers_are(s21, slip_free_changed=changed)
        out = self.only_d(session_d(free=None))
        self.assertIn("s021", out.results, out.describe())
        numbers = out.results["s021"]["numbers"]
        self.assertEqual(S21_SLIP - {"slip_free_changed"}, {n for n in numbers if n.startswith("slip_")}, numbers)

    # -----------------------------------------------------------------------------------
    # A leg run again: the reckoning reads the last try (SESSION.md, "What a reader takes")
    # -----------------------------------------------------------------------------------

    def test_s006_s021_of_a_scripted_run_with_a_leg_run_again_the_reckoning_reads_the_last_try(self) -> None:
        # Wrong if: a line of the withdrawn try is read: its clicks counted among `clicks_press`, its frames or choices among the
        # numbers of any statement.
        plain = self.go([(STAMP_ALL_D, scripted_all_d())])
        parts = scripted_all_d()
        for leg in ("click-mid-1-d", "click-full-d"):
            name = leg[: -len("-d")]
            withdrawn = [re.sub(r" (n|click_n|lift_n|after_click)=(\d+)", r" \1=9\2", x) for x in parts[leg]]
            parts[leg] = withdrawn + [f"again leg={name} try=2 allow_ms=4000"] + parts[leg]
        again = self.go([(STAMP_ALL_D, parts)])
        self.assertEqual(plain.printed["s021"]["clicks_press"], again.printed["s021"]["clicks_press"])
        self.assertEqual(dict(plain.printed), dict(again.printed), again.stdout)
        self.assertEqual(plain.missing, again.missing, again.stdout)

    def test_s006_s021_a_taps_off_line_of_a_withdrawn_try_is_still_read(self) -> None:
        # Satisfied by the code as it stands (it pins what must stay).
        # Wrong if: the whole of a withdrawn try is left out, so that a slow call to make a tap in it no longer fails 19.
        parts = good_d()
        free = parts["free"]
        withdrawn = [free[0], free[1], "taps-off why=slow at=5000 call_us=62000"]
        parts["free"] = [*withdrawn, "again leg=free try=2 allow_ms=4000", *free[1:]]
        out = self.only_d(parts)
        self.assertEqual("fails", out.results.get("s019", {}).get("verdict"), out.describe())


if __name__ == "__main__":
    unittest.main()
