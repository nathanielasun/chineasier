"""Statement 6 of unit F.6, the `read <name> <value>` lines that round 5c adds for the lead (SESSION.md, "Lines for the
lead"). They are no statement's and no result file holds them, so each is tried on made-up sessions of round 5c in the form
of `f6_sessions_c`, with the values worked out by hand from `good_c`: it asks for 47 taps in all (seqs 1 to 47 with none
missing), the greatest `call_us` of them being 412, and has three stops, each tapped and made; the owner answered yes to
`felt_free`, no to `rings_confused` and `tap_heard`, and `taps-off` stands nowhere.
"""

from __future__ import annotations

import re
import unittest

from f6_reckon_case import Reckoned, session_b
from f6_sessions_b import STAMP_B, good_b
from f6_sessions_c import STAMP_ALL, STAMP_C, good_c, held, owner_taps_lines, scripted_all, session_c


def scripted_all_taps_free_run_again() -> dict[str, list[str]]:
    """`scripted_all()` as a run writes it where the page was hidden once in `taps-free`: the first try, whose asks are
    seq 1 to 3, then the `again` line, then the second try, whose asks are seq 4 to 6. The `seq` run on through the run,
    so every later ask is moved on by 3. Every ask is answered by its `tap` line."""
    parts = scripted_all()
    withdrawn = list(parts["taps-free"])
    for key in ("taps-free", "taps-held", "taps-kinds", "owner-taps"):
        parts[key] = [re.sub(r" seq=(\d+)", lambda m: f" seq={int(m[1]) + 3}", x) for x in parts[key]]
    parts["taps-free"] = [*withdrawn, "again leg=taps-free try=2 allow_ms=4000", *parts["taps-free"]]
    return parts


def without_tap(lines: list[str], seq: int) -> list[str]:
    """The lines without the one `tap` line of that `seq`."""
    out = [x for x in lines if not x.startswith(f"tap seq={seq} ")]
    assert len(out) == len(lines) - 1, seq
    return out


class ReadLines(Reckoned):
    def test_s006_the_answers_of_5c_that_are_read_for_the_lead_are_printed_as_given(self) -> None:
        # Wrong if: `felt_free`, `rings_confused` or `tap_heard` is not printed, or is printed the wrong way round.
        out = self.only_c()
        self.assertEqual(("1", "0", "0"), (out.read["felt_free"], out.read["rings_confused"], out.read["tap_heard"]))

    def test_s006_an_answer_the_session_does_not_hold_is_not_printed(self) -> None:
        # Wrong if: a missing answer is printed as 0.
        out = self.only_c(session_c(rings_confused=[]))
        self.assertNotIn("rings_confused", out.read)
        self.assertEqual("1", out.read["felt_free"])

    def test_s006_the_greatest_call_and_the_stops_made_are_over_the_tap_lines_of_the_whole_log(self) -> None:
        # Wrong if: the call is read over one leg only, or a stop not made is counted.
        out = self.only_c()
        self.assertAlmostEqual(412, float(out.read["tap_call_us_max"]))
        self.assertEqual("3", out.read["stops_made"])
        unmade = lambda lines: [x.replace(" made=1 why=made ", " made=0 why=no_pad ") if x.startswith("tap ") and " cause=stop " in x and " seq=26 " in x else x for x in lines]  # noqa: E731
        out = self.only_c(session_c(owner_taps=held(unmade(owner_taps_lines()))))
        self.assertEqual("2", out.read["stops_made"])

    def test_s006_where_no_tap_line_stands_the_greatest_call_is_0(self) -> None:
        # Wrong if: no figure is printed where there is no `tap` line, or it is not 0.
        bare = lambda lines: [x for x in lines if not x.startswith("tap ")]  # noqa: E731
        parts = session_c()
        for key in ("taps-free", "taps-held", "taps-kinds", "owner-taps", "named-taps"):
            parts[key] = bare(parts[key])
        out = self.only_c(parts)
        self.assertAlmostEqual(0, float(out.read["tap_call_us_max"]))
        self.assertEqual("0", out.read["stops_made"])

    def test_s006_the_taps_off_line_is_read_as_none_slow_or_not_felt(self) -> None:
        # Wrong if: `taps_off` is missing where there is no line, or is the line's `why` read wrongly.
        self.assertEqual("none", self.only_c().read["taps_off"])
        not_felt = session_c(owner_taps=None, felt_held=["answer name=felt_held value=0", "taps-off why=not_felt at=none call_us=none"])
        self.assertEqual("not_felt", self.only_c(not_felt).read["taps_off"])
        slow = session_c(owner_taps=None, felt_free=["answer name=felt_free value=1", "taps-off why=slow at=5000 call_us=62000"])
        self.assertEqual("slow", self.only_c(slow).read["taps_off"])

    def test_s006_the_unanswered_asks_are_the_numbers_from_1_to_the_greatest_that_no_tap_line_carries(self) -> None:
        # Wrong if: a gap in the `seq` is not counted, or a ask after the greatest named is, or the figure is not 0 for a whole log.
        self.assertEqual("0", self.only_c().read["taps_unanswered"])
        gone = lambda lines: [x for x in lines if not (x.startswith("tap ") and re.search(r" seq=(20|21) ", x))]  # noqa: E731
        out = self.only_c(session_c(owner_taps=held(gone(owner_taps_lines()))))
        self.assertEqual("2", out.read["taps_unanswered"])

    def test_s006_the_taps_of_a_withdrawn_try_that_were_answered_are_not_counted_as_unanswered(self) -> None:
        # Wrong if: the `tap` lines are read after the withdrawn try is left out, so that its answered asks count.
        out = self.go([(STAMP_ALL, scripted_all_taps_free_run_again())])
        self.assertEqual("0", out.read["taps_unanswered"], out.stdout)

    def test_s006_an_ask_of_the_last_try_that_no_tap_line_answers_is_counted_where_a_leg_was_run_again(self) -> None:
        # Wrong if: 0 is printed for a log with a leg run again, whatever it holds. Seq 5 is the second ask of the last try.
        parts = scripted_all_taps_free_run_again()
        parts["taps-free"] = without_tap(parts["taps-free"], 5)
        out = self.go([(STAMP_ALL, parts)])
        self.assertEqual("1", out.read["taps_unanswered"], out.stdout)

    def test_s006_an_ask_of_a_withdrawn_try_that_no_tap_line_answers_is_counted_too(self) -> None:
        # Wrong if: the count is made on the last tries alone, the asks of the withdrawn try left out of it. Seq 2 is the
        # second ask of the first try.
        parts = scripted_all_taps_free_run_again()
        parts["taps-free"] = without_tap(parts["taps-free"], 2)
        out = self.go([(STAMP_ALL, parts)])
        self.assertEqual("1", out.read["taps_unanswered"], out.stdout)

    def test_s006_the_four_settings_of_the_trackpad_line_are_printed_as_written_and_none_included(self) -> None:
        # Wrong if: `none` is printed as 0 or left out, or a setting is not printed under its own name.
        read = self.only_c().read
        self.assertEqual(
            {"force_suppressed": "0", "actuate_detents": "1", "actuation_strength": "none", "first_click_threshold": "0"},
            {k: read.get(f"trackpad_{k}") for k in ("force_suppressed", "actuate_detents", "actuation_strength", "first_click_threshold")},
        )
        changed = session_c(trackpad=["trackpad force_suppressed=1 actuate_detents=0 actuation_strength=2 first_click_threshold=1"])
        read = self.only_c(changed).read
        self.assertEqual(("1", "0", "2", "1"), tuple(read[f"trackpad_{k}"] for k in ("force_suppressed", "actuate_detents", "actuation_strength", "first_click_threshold")))

    def test_s006_the_largest_lag_of_each_leg_of_5c_is_printed_from_all_its_frames(self) -> None:
        # Wrong if: a leg of 5c is not printed, a frame without `lag` is not 0, or the lag is read over the wrong leg.
        read = self.only_c().read
        for name in ("family_long", "named_rings_1", "named_rings_2", "owner_taps", "named_taps"):
            self.assertAlmostEqual(0, float(read[f"lag_max_ms_{name}"]), msg=name)
        slow = lambda lines: [x + " lag=7.5" if x.startswith("frame at=600 ") else x for x in lines]  # noqa: E731
        read = self.only_c(session_c(owner_taps=held(slow(owner_taps_lines())))).read
        self.assertAlmostEqual(7.5, float(read["lag_max_ms_owner_taps"]))
        self.assertAlmostEqual(0, float(read["lag_max_ms_named_taps"]))

    def test_s006_the_first_call_that_made_a_tap_is_printed_as_tap_first_call_us(self) -> None:
        # Wrong if: the greatest call is printed in its place, or the line of a later tap, or no line at all (lead's decision 13).
        # Session 1 (first call small, a later one greater) is the one that a reckoning printing the greatest call fails; session 2
        # (first call slow, later ones small) is the one that a reckoning printing a later call fails, and is the case the decision
        # repairs: the first call never sets the breaker, however long it takes.
        def calls(**by_seq: int):
            def edit(lines: list[str]) -> list[str]:
                out = []
                for x in lines:
                    m = re.match(r"tap seq=(\d+) ", x)
                    if m and f"s{m.group(1)}" in by_seq:
                        x = re.sub(r" call_us=\d+ ", f" call_us={by_seq[f's{m.group(1)}']} ", x)
                    out.append(x)
                return out
            return edit

        parts = session_c()
        parts["taps-free"] = calls(s1=412, s2=900, s4=61000)(parts["taps-free"])
        out = self.only_c(parts)
        self.assertEqual("412", out.read["tap_first_call_us"])
        self.assertEqual("61000", out.read["tap_call_us_max"])
        parts = session_c()
        parts["taps-free"] = calls(s1=61234, s2=900)(parts["taps-free"])
        out = self.only_c(parts)
        self.assertEqual("61234", out.read["tap_first_call_us"])
        self.assertEqual("61234", out.read["tap_call_us_max"])
        self.assertEqual("412", self.only_c().read["tap_first_call_us"])

    def test_s006_the_first_tap_line_with_made_1_is_the_first_call_and_a_count_is_not_a_call(self) -> None:
        # Wrong if: the first `tap` line is read whether made or not (its call_us is 0 and it is a count), or the greatest made
        # call is read in place of the first made one. Seq 1 is not made, seq 2 is the first made (900), seq 4 is greater (61,000).
        def edit(lines: list[str]) -> list[str]:
            out = []
            for x in lines:
                if x.startswith("tap seq=1 "):
                    x = x.replace(" made=1 why=made ", " made=0 why=rate ").replace(" call_us=412 ", " call_us=0 ")
                elif x.startswith("tap seq=2 "):
                    x = x.replace(" call_us=90 ", " call_us=900 ")
                elif x.startswith("tap seq=4 "):
                    x = x.replace(" call_us=90 ", " call_us=61000 ")
                out.append(x)
            return out

        parts = session_c()
        parts["taps-free"] = edit(parts["taps-free"])
        out = self.only_c(parts)
        self.assertEqual("900", out.read["tap_first_call_us"])
        self.assertEqual("61000", out.read["tap_call_us_max"])

    def test_s006_tap_first_call_us_is_none_where_no_tap_was_made(self) -> None:
        # Wrong if: no line is printed where none was made, or it says 0, or a scripted run (every tap counted) has a number.
        bare = lambda lines: [x for x in lines if not x.startswith("tap ")]  # noqa: E731
        parts = session_c()
        for key in ("taps-free", "taps-held", "taps-kinds", "owner-taps", "named-taps"):
            parts[key] = bare(parts[key])
        self.assertEqual("none", self.only_c(parts).read["tap_first_call_us"])
        self.assertEqual("none", self.go([(STAMP_ALL, scripted_all())]).read["tap_first_call_us"])

    def test_s006_lag_max_of_a_leg_both_rounds_have_is_printed_twice_5bs_first(self) -> None:
        # Satisfied by the code as it stands (it pins the order of decision 18). Wrong if: only one of the two is printed, or 5c's comes first, or a lag of one round is read into the other's line.
        add = lambda lag: lambda lines: [x + f" lag={lag}" if x.startswith("frame at=196 ") else x for x in lines]  # noqa: E731
        b = session_b(family_near=add(3.5)(good_b()["family-near"]))
        c = session_c(family_near=add(7.5)(good_c()["family-near"]))
        out = self.go([(STAMP_B, b), (STAMP_C, c)])
        lines = [x for x in out.stdout.splitlines() if x.startswith("read lag_max_ms_family_near ")]
        self.assertEqual(["read lag_max_ms_family_near 3.5", "read lag_max_ms_family_near 7.5"], lines, out.stdout)
        # 5c's legs that 5b has not are printed once.
        self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("read lag_max_ms_owner_taps ")]))


if __name__ == "__main__":
    unittest.main()
