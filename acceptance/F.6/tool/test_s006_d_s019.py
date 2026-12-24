"""Statement 6 of unit F.6, the part for statement 19 of round 5d: the taps as kept (form 3 at 60 ms on both sheets of `free`).

The good session's `free` is worked out by hand in `f6_sessions_d.free_leg`: `mid` from 0 to 75,000 ms with 25 tapped passings and three
`why=gap`, `full` from 75,000 to the last frame at 150,000 with 24 tapped, two `why=gap` and one `why=frame`. Each test says in one line
which wrong reckoning it catches. All fail until the builder writes the reckoning of 5d.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import S19, S19_ANSWERS, S19_LEG, Reckoned
from f6_sessions_d import good_d, session_d

QUESTIONS = ["answer name=tap_late value=0", "answer name=tap_too_many value=0", "answer name=line_jumped value=1", "answer name=click_wrong value=0"]


def answers(**values: int) -> list[str]:
    base = {"tap_late": 0, "tap_too_many": 0, "line_jumped": 1, "click_wrong": 0}
    base.update(values)
    return [f"answer name={k} value={v}" for k, v in base.items()] + ["answer name=mark_kept value=2"]


def with_free(change) -> dict[str, list[str]]:  # noqa: ANN001
    parts = good_d()
    parts["free"] = change(parts["free"])
    return parts


class Statement19(Reckoned):
    def test_s006_s019_the_good_session_holds_with_the_numbers_of_the_leg_and_the_four_answers(self) -> None:
        # Wrong if: a half's seconds are not from the `show` and `frame` lines, or `why=frame` is counted a gap, or a late or a
        # slow call is not read over the leg's taps.
        s19 = self.form(self.only_d(), "s019", "holds", S19)
        self.numbers_are(
            s19, mid_secs=75, mid_passes=28, mid_taps=25, mid_why_tapped=25, mid_why_off=0, mid_why_frame=0, mid_why_gap=3,
            full_secs=75, full_passes=27, full_taps=24, full_why_tapped=24, full_why_off=0, full_why_frame=1, full_why_gap=2,
            late_median_ms=3, late_max_ms=9.5, call_us_max=412, passings_back=2, wrong_lines=2, taps_off_slow=0,
            tap_late=0, tap_too_many=0, line_jumped=1, click_wrong=0,
        )  # fmt: skip

    def test_s006_s019_the_shares_of_frames_over_20_ms_are_told_by_whether_a_tap_was_made_in_them(self) -> None:
        # Wrong if: the shares are of all the frames, or `taps` of 1 or more is not the line between them.
        s19 = self.form(self.only_d(), "s019", "holds", S19)
        self.numbers_are(s19, over_20_share_taps=0.1, over_20_share_free=0.0125)

    def test_s006_s019_the_four_answers_are_numbers_only_where_the_session_holds_them(self) -> None:
        # Wrong if: an answer not asked is a number 0, or one asked is left out.
        parts = good_d()
        parts["questions"] = ["answer name=tap_late value=0", "answer name=tap_too_many value=0", "answer name=mark_kept value=2"]
        s19 = self.form(self.only_d(parts), "s019", "holds", S19_LEG | {"tap_late", "tap_too_many"})
        self.numbers_are(s19, tap_late=0, tap_too_many=0)

    def test_s006_s019_a_late_tap_fails_it_and_so_does_too_many_and_the_other_answers_decide_nothing(self) -> None:
        # Wrong if: `line_jumped` or `click_wrong` fails it, or `tap_late` or `tap_too_many` of 1 does not.
        for name, verdict in (("tap_late", "fails"), ("tap_too_many", "fails"), ("line_jumped", "holds"), ("click_wrong", "holds")):
            with self.subTest(answer=name):
                parts = good_d()
                parts["questions"] = answers(**{name: 1})
                s19 = self.form(self.only_d(parts), "s019", verdict, S19)
                self.numbers_are(s19, **{name: 1})

    def test_s006_s019_a_slow_line_anywhere_fails_it_first_with_the_numbers_beside(self) -> None:
        # Wrong if: a slow line fails nothing where the rest is good, or it is only read in the leg `free`.
        for leg in ("marks", "click-mid-2", "free"):
            with self.subTest(leg=leg):
                parts = good_d()
                parts[leg] = parts[leg][:-1] + ["taps-off why=slow at=4500 call_us=61000", parts[leg][-1]]
                s19 = self.form(self.only_d(parts), "s019", "fails", S19)
                self.numbers_are(s19, taps_off_slow=1, mid_taps=25, full_taps=24)

    def test_s006_s019_a_late_tap_fails_it_before_a_part_that_is_lacking_is_named(self) -> None:
        # Wrong if: a missing part is named where an answer of 1 stands.
        parts = good_d()
        parts["questions"] = ["answer name=tap_late value=1", "answer name=mark_kept value=2"]
        out = self.only_d(parts)
        self.assertEqual("fails", out.results["s019"]["verdict"], out.describe())
        parts = good_d()
        parts["questions"] = ["answer name=tap_too_many value=1", "answer name=mark_kept value=2"]
        parts["free"] = [x for x in parts["free"] if not x.startswith("taps ")]
        out = self.only_d(parts)
        self.assertEqual("fails", out.results["s019"]["verdict"], out.describe())

    def test_s006_s019_the_leg_free_missing_gives_no_result_naming_free(self) -> None:
        # Wrong if: a missing leg is a failure.
        self.lacks(self.only_d(session_d(free=None)), "s019", "free")

    def test_s006_s019_a_taps_line_not_form_3_at_60_ms_with_no_stops_gives_no_result_naming_taps(self) -> None:
        # Wrong if: the form, the gap or the stops are not each read, or the `taps` line of another leg is.
        for old, new in (("form=3", "form=2"), ("gap_ms=60", "gap_ms=70"), ("stops=0", "stops=1")):
            with self.subTest(field=new):
                parts = with_free(lambda free: [x.replace(old, new) if x.startswith("taps ") else x for x in free])
                self.lacks(self.only_d(parts), "s019", "taps")

    def test_s006_s019_pass_lines_on_one_sheet_alone_give_no_result_naming_sheets(self) -> None:
        # Wrong if: one sheet is enough, or the sheet is told by the `show` lines and not the `pass` lines.
        parts = with_free(lambda free: [x for x in free if " sheet=full " not in x])
        self.lacks(self.only_d(parts), "s019", "sheets")

    def test_s006_s019_nineteen_taps_on_a_sheet_give_no_result_naming_kept_taps_and_twenty_hold(self) -> None:
        # Wrong if: the least is nineteen or twenty-one, or a tap not made, or of cause `key`, is a tap of the sheet.
        # The good session's `free` has 25 tapped passings on `mid` (the taps of seq 1 to 25) and 24 on `full` (seq 26 to 49), so
        # spoiling `lose` of a sheet's taps leaves 25 - lose and 24 - lose: nineteen where lose is 6 (mid) or 5 (full), twenty at one less.
        spoilt = {
            "not made": lambda x: x.replace("made=1", "made=0").replace("why=made", "why=no_pad").replace("held=1", "held=0"),
            "cause key": lambda x: x.replace("cause=tile", "cause=key"),
        }
        for how, spoil in spoilt.items():
            for sheet, first, left in (("mid", 1, 25), ("full", 26, 24)):
                for kept, verdict in ((19, None), (20, "holds")):
                    with self.subTest(how=how, sheet=sheet, kept=kept):
                        lose = left - kept
                        gone = set(range(first, first + lose))

                        def spoil_taps(free: list[str], gone: set[int] = gone, spoil=spoil) -> list[str]:  # noqa: ANN001
                            out = []
                            for x in free:
                                if x.startswith("tap seq=") and int(x.split()[1].split("=")[1]) in gone:
                                    x = spoil(x)
                                out.append(x)
                            return out

                        out = self.only_d(with_free(spoil_taps))
                        if verdict is None:
                            self.assertEqual(["kept-taps"], out.missing.get("s019"), out.describe())
                            self.assertNotIn("s019", out.results)
                        else:
                            self.assertNotIn("s019", out.missing, out.describe())
                            self.assertEqual("holds", out.results["s019"]["verdict"], out.describe())

    def test_s006_s019_a_sheet_with_no_passing_by_gap_gives_no_result_naming_kept_fast(self) -> None:
        # Wrong if: `why=frame` is read as a `gap`, or only one sheet needs one.
        for sheet, other in (("mid", "gap"), ("full", "gap")):
            with self.subTest(sheet=sheet):
                parts = with_free(lambda free, sheet=sheet: [x.replace("why=gap", "why=frame") if x.startswith("pass ") and f" sheet={sheet} " in x else x for x in free])
                self.lacks(self.only_d(parts), "s019", "kept-fast")

    def test_s006_s019_each_answer_missing_is_named_and_the_first_lacking_part_alone(self) -> None:
        # Wrong if: a missing answer is a failure, or the later of two is named, or the order is not tap_late, tap_too_many.
        for name, left in (("tap_late", "tap_late"), ("tap_too_many", "tap_too_many")):
            with self.subTest(missing=name):
                parts = good_d()
                parts["questions"] = [x for x in answers() if f"name={name} " not in x]
                self.lacks(self.only_d(parts), "s019", left)
        parts = good_d()
        parts["questions"] = ["answer name=mark_kept value=2"]
        out = self.only_d(parts)
        self.lacks(out, "s019", "tap_late")
        self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s019 no result ")]), out.stdout)

    def test_s006_s019_a_leg_that_lacks_two_parts_names_the_first_in_the_order_of_the_statement(self) -> None:
        # Wrong if: `taps` is named after `sheets`, or the answers before the leg's parts.
        parts = with_free(lambda free: [x.replace("gap_ms=60", "gap_ms=70") if x.startswith("taps ") else x for x in free if " sheet=full " not in x])
        parts["questions"] = []
        self.lacks(self.only_d(parts), "s019", "taps")

    def test_s006_s019_the_taps_of_a_sheet_are_told_by_the_seq_of_the_pass_line_and_so_are_the_why_counts(self) -> None:
        # Wrong if: the taps are counted by the `show` line a tap came after, not by the sheet of its pass.
        parts = with_free(lambda free: [x for x in free if not (x.startswith("show sheet=full"))])
        s19 = self.form(self.only_d(parts), "s019", "holds", S19)
        self.numbers_are(s19, mid_taps=25, full_taps=24, full_passes=27, mid_secs=0, full_secs=0)

    def test_s006_s019_the_answers_of_5d_are_not_those_of_a_session_of_5c(self) -> None:
        # Wrong if: a session of 5c that has `tap_late` is read for 19 beside a session of 5d that has none.
        parts = good_d()
        parts["questions"] = [x for x in answers() if "name=tap_late " not in x]
        from f6_sessions_c import STAMP_C, good_c

        c = good_c()
        c["taps-kinds"] = c["taps-kinds"] + ["answer name=tap_late value=0"]
        out = self.go([(STAMP_C, c), ("2026-12-22T14-00-00Z", parts)])
        self.lacks(out, "s019", "tap_late")


_unused = (QUESTIONS, S19_ANSWERS, session_d)

if __name__ == "__main__":
    unittest.main()
