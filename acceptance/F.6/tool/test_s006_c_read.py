"""Statement 6 of unit F.6, the `read <name> <value>` lines that round 5c adds for the lead (SESSION.md, "Lines for the
lead"). They are no statement's and no result file holds them, so each is tried on made-up sessions of round 5c in the form
of `f6_sessions_c`, with the values worked out by hand from `good_c`: it asks for 47 taps in all (seqs 1 to 47 with none
missing), the greatest `call_us` of them being 412, and has three stops, each tapped and made; the owner answered yes to
`felt_free`, no to `rings_confused` and `tap_heard`, and `taps-off` stands nowhere.
"""

from __future__ import annotations

import re
import unittest

from f6_reckon_case import Reckoned
from f6_sessions_c import held, owner_taps_lines, session_c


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


if __name__ == "__main__":
    unittest.main()
