"""Statement 6 of unit F.6, the part for statement 19 of round 5c: the taps kept.

Made-up sessions of round 5c in the form of `harness/F.6/SESSION.md` (`f6_sessions_c`), with the numbers worked out by
hand: `owner_taps_lines` there describes the leg `owner-taps` and the count of what it holds. The kept form is 2 with a
`slow_ms` of 100: twenty-five passings (fifteen on `full`, ten on `mid`), each tapped, one of them with `stood` 30; the
leg runs form 1 for 8 s, form 3 for 8 s and form 2 for 44 s (a `taps` line of form 2 stands twice, the second turning
the stops on). A comment of one line on a session says which wrong reckoning it catches.
"""

from __future__ import annotations

import re
import unittest
from collections.abc import Callable

from f6_reckon_case import S19, S19_RULE, Reckoned
from f6_sessions_c import held, owner_taps_lines, session_c

OPTIONAL = {"tap_late", "tap_too_many", "fast_softer"}


def edit(change: Callable[[list[str]], list[str]], **more: object) -> dict:
    return session_c(owner_taps=held(change(owner_taps_lines())), **more)


def answer(name: str, value: object) -> Callable[[list[str]], list[str]]:
    def go(lines: list[str]) -> list[str]:
        return [f"answer name={name} value={value}" if x.startswith(f"answer name={name} ") else x for x in lines]

    return go


def without(*names: str) -> Callable[[list[str]], list[str]]:
    return lambda lines: [x for x in lines if not any(x.startswith(f"answer name={n} ") for n in names)]


def replaced(old: str, new: str, only: str = "pass ") -> Callable[[list[str]], list[str]]:
    return lambda lines: [x.replace(old, new) if x.startswith(only) else x for x in lines]


def kept_seqs(lines: list[str]) -> list[str]:
    return [m.group(1) for x in lines if x.startswith("pass ") and " form=2 " in x and (m := re.search(r" seq=(\d+) ", x))]


def unmake(count: int) -> Callable[[list[str]], list[str]]:
    """The tile taps of the first `count` kept passes say `made=0`."""

    def go(lines: list[str]) -> list[str]:
        seqs = set(kept_seqs(lines)[:count])
        return [
            x.replace(" made=1 why=made ", " made=0 why=no_pad ") if x.startswith("tap ") and " cause=tile " in x and re.search(r" seq=(\d+) ", x).group(1) in seqs else x  # type: ignore[union-attr]
            for x in lines
        ]

    return go


class Statement19(Reckoned):
    def test_s006_s019_the_leg_gives_the_numbers_of_the_form(self) -> None:
        # Wrong if: a count is over the wrong passes or taps (the stop taps in the kept ones, the other forms'), the seconds of a
        # form are not between its `taps` lines, a `stood` of none is under 50, or a share is over the wrong frames.
        s19 = self.form(self.only_c(), "s019", "holds", S19)
        self.numbers_are(s19, tap_form=2, tap_value=100, kept_passes=25, kept_taps=25, kept_fast=1, taps_off_slow=0, tap_late=0,
                         tap_too_many=0, fast_softer=1)  # fmt: skip
        self.numbers_are(s19, stop_taps=1, keep_stop_taps=1, tap_heard=0, patterns_differ=1, softest=3, main_kind=2,
                         stops_near=1, stops_far=1, stops_edge=1)  # fmt: skip
        self.numbers_are(s19, form_0_secs=0, form_0_passes=0, form_0_taps=0, form_1_secs=8, form_1_passes=3, form_1_taps=3,
                         form_2_secs=44, form_2_passes=25, form_2_taps=25, form_3_secs=8, form_3_passes=4, form_3_taps=2)  # fmt: skip
        self.numbers_are(s19, late_median_ms=3, late_max_ms=9.5, call_us_max=412, passings_back=1,
                         over_20_share_taps=0.1, over_20_share_free=0.0125)  # fmt: skip

    def test_s006_s019_twenty_kept_taps_hold_and_nineteen_have_no_result_naming_kept_taps(self) -> None:
        # Wrong if: the least is over twenty, or a tap not made (or of a pass not kept) is counted.
        s19 = self.form(self.only_c(edit(unmake(5))), "s019", "holds", S19)
        self.numbers_are(s19, kept_passes=25, kept_taps=20)
        self.lacks(self.only_c(edit(unmake(6))), "s019", "kept-taps")

    def test_s006_s019_the_form_and_the_value_the_owner_kept_decide_which_passes_are_kept(self) -> None:
        # Wrong if: the value is compared with slow_ms in every form, or any pass of form 2 is kept, or the form is not read.
        self.lacks(self.only_c(edit(answer("tap_value", 110))), "s019", "kept-taps")
        self.lacks(self.only_c(edit(answer("tap_form", 1))), "s019", "kept-taps")
        sheets = lambda lines: [x.replace("slow_ms=100", "slow_ms=90") if x.startswith("pass ") and "sheet=mid" in x else x for x in lines]  # noqa: E731
        self.lacks(self.only_c(edit(sheets)), "s019", "kept-taps")
        to_three = replaced("form=2 slow_ms=100 gap_ms=60", "form=3 slow_ms=100 gap_ms=60")
        both = lambda lines: answer("tap_form", 3)(answer("tap_value", 60)(to_three(lines)))  # noqa: E731
        s19 = self.form(self.only_c(edit(both)), "s019", "holds", S19)
        self.numbers_are(s19, tap_form=3, tap_value=60, kept_passes=29, kept_taps=27, kept_fast=3)

    def test_s006_s019_a_kept_pass_of_stood_under_50_is_needed_and_none_is_not_under_it(self) -> None:
        # Wrong if: the bound is at most 50, or a `stood` of none is read as 0, or a pass of another form gives it.
        for stood, verdict_kept in ((49.9, 1), (50, 0), (200, 0)):
            with self.subTest(stood=stood):
                out = self.only_c(edit(replaced(" stood=30 since_tap=1400 frame=230 form=2", f" stood={stood} since_tap=1400 frame=230 form=2")))
                if verdict_kept:
                    self.numbers_are(self.form(out, "s019", "holds", S19), kept_fast=1)
                else:
                    self.lacks(out, "s019", "kept-fast")

    def test_s006_s019_the_passes_must_stand_on_both_sheets(self) -> None:
        # Wrong if: a leg on one sheet alone passes, or the sheet of the leg line is read, not that of each pass.
        self.lacks(self.only_c(edit(replaced("sheet=mid", "sheet=full"))), "s019", "sheets")
        self.lacks(self.only_c(edit(replaced("sheet=full", "sheet=mid"))), "s019", "sheets")

    def test_s006_s019_no_taps_wanted_fails_and_the_three_answers_are_not_asked_then(self) -> None:
        # Wrong if: form 0 holds or has no result, or the three answers are needed where the owner did not want the taps.
        s19 = self.form(self.only_c(edit(lambda lines: without(*OPTIONAL)(answer("tap_form", 0)(lines)))), "s019", "fails", S19 - OPTIONAL)
        self.numbers_are(s19, tap_form=0, kept_passes=0, kept_taps=0)
        s19 = self.form(self.only_c(edit(answer("tap_form", 0))), "s019", "fails", S19)
        self.numbers_are(s19, tap_form=0)

    def test_s006_s019_a_taps_off_slow_line_fails_wherever_it_stands(self) -> None:
        # Wrong if: only the leg's own lines are read, or the failure is none where the rest holds. Each session is one the harness
        # can write: a slow call in `owner-taps` still writes `tap_form` and the rest, and one in `named-taps` follows the leg. A slow
        # call in `taps-held` is followed by no `owner-taps`, and is tried in `test_s006_c_slow.py`.
        line = "taps-off why=slow at=12345 call_us=61000"
        for where in ("owner-taps", "named-taps"):
            with self.subTest(part=where):
                parts = session_c()
                parts[where] = parts[where][:-1] + [line] + parts[where][-1:]
                s19 = self.form(self.only_c(parts), "s019", "fails", S19)
                self.numbers_are(s19, taps_off_slow=1, kept_taps=25)

    def test_s006_s019_each_answer_the_other_way_fails_and_a_missing_one_has_no_result_naming_it(self) -> None:
        # Wrong if: an answer is not in the rule, or is read the wrong way, or a missing one is no part missing.
        for name, value, key in (("tap_late", 1, "tap_late"), ("tap_too_many", 1, "tap_too_many"), ("fast_softer", 0, "fast_softer")):
            with self.subTest(answer=name):
                s19 = self.form(self.only_c(edit(answer(name, value))), "s019", "fails", S19)
                self.numbers_are(s19, **{key: value})
            with self.subTest(missing=name):
                self.lacks(self.only_c(edit(without(name))), "s019", name)
        out = self.only_c(edit(without("tap_late", "tap_too_many", "fast_softer")))
        self.lacks(out, "s019", "tap_late")
        self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s019 no result ")]), out.stdout)

    def test_s006_s019_each_part_it_needs_is_named_in_the_order_the_statement_lists_them(self) -> None:
        # Wrong if: a missing part passes, or two are named, or the order is not leg, tap_form, tap_value, sheets, kept-taps, kept-fast.
        self.lacks(self.only_c(session_c(owner_taps=None)), "s019", "owner-taps")
        self.lacks(self.only_c(edit(without("tap_form", "tap_value"))), "s019", "tap_form")
        self.lacks(self.only_c(edit(without("tap_value"))), "s019", "tap_value")
        both = lambda lines: replaced("sheet=mid", "sheet=full")(without("tap_value")(lines))  # noqa: E731
        self.lacks(self.only_c(edit(both)), "s019", "tap_value")
        all_gone = lambda lines: replaced("sheet=mid", "sheet=full")(unmake(25)(lines))  # noqa: E731
        self.lacks(self.only_c(edit(all_gone)), "s019", "sheets")

    def test_s006_s019_a_session_in_which_the_leg_was_not_run_for_the_taps_not_felt_has_no_result_naming_the_leg(self) -> None:
        # Wrong if: the leg's absence after `taps-off why=not_felt` is read as a pass, or as a failure.
        parts = session_c(owner_taps=None, felt_held=["answer name=felt_held value=0", "taps-off why=not_felt at=none call_us=none"])
        self.lacks(self.only_c(parts), "s019", "owner-taps")

    def test_s006_s019_the_figures_beside_the_rule_are_of_the_leg_alone(self) -> None:
        # Wrong if: the late and call figures are read over the other legs' tap lines, or a tap with no late_ms is a zero.
        def slower(lines: list[str]) -> list[str]:
            return [x.replace("late_ms=3 ", "late_ms=none ") if x.startswith("tap ") and "cause=tile" in x else x for x in lines]

        s19 = self.form(self.only_c(edit(slower)), "s019", "holds", S19)
        self.numbers_are(s19, late_median_ms=4, late_max_ms=9.5)
        parts = session_c()
        parts["taps-held"] = [x.replace("call_us=87", "call_us=99999") for x in parts["taps-held"]]
        self.numbers_are(self.form(self.only_c(parts), "s019", "holds", S19), call_us_max=412)

    def test_s006_s019_a_frame_of_two_taps_counts_as_one_with_taps_and_the_shares_are_by_frame(self) -> None:
        # Wrong if: only frames of taps=1 are read, or a frame with none is in the first share, or the shares are by time.
        def twice(lines: list[str]) -> list[str]:
            return [x.replace("taps=1", "taps=2").replace("ms=16 ", "ms=30 ") if x.startswith("frame at=17400 ") else x for x in lines]

        s19 = self.form(self.only_c(edit(twice)), "s019", "holds", S19)
        self.numbers_are(s19, over_20_share_taps=3 / 20, over_20_share_free=0.0125)

    def test_s006_s019_a_passing_back_is_a_pass_to_the_tile_the_last_one_came_from_within_100_ms(self) -> None:
        # Wrong if: any pass to an earlier tile counts, or the 100 ms is not read, or the pass before must not have asked.
        late = replaced("touch_at=50029680.0", "touch_at=50029700.1")
        self.numbers_are(self.form(self.only_c(edit(late)), "s019", "holds", S19), passings_back=0)
        edge = replaced("touch_at=50029680.0", "touch_at=50029700.0")
        self.numbers_are(self.form(self.only_c(edit(edge)), "s019", "holds", S19), passings_back=1)


if __name__ == "__main__":
    unittest.main()
