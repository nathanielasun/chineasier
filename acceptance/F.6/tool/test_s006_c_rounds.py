"""Statement 6 of unit F.6, the part for the first three rounds together: a session of 5a, one of 5b and one of 5c, and a
scripted run of all three rounds (one made before round 5d, which has none of 5d's legs). Round 5d moved statement 19 to its own
leg `free` and added 21, so that these sessions give thirteen results and name round 5d for 19 and 21; the four rounds together are in
`test_s006_d_rounds.py`.

Made-up sessions in the form of `harness/F.6/SESSION.md`, each in a folder named by its stamp. A comment of one line on
a test says which wrong reckoning it catches.
"""

from __future__ import annotations

import json
import re
import unittest

from f6_reckon_case import (
    ABC_FILES,
    FROM_C,
    FROM_D,
    ROUND_A_ONLY,
    S13,
    S13_12,
    S13_B,
    S13_TAPS,
    S15,
    S15_B,
    S15_LONG,
    S15_MAX,
    Reckoned,
    session_b,
)
from f6_sessions import COMMIT, good
from f6_sessions_b import STAMP_A, STAMP_B, good_b, good_b_12, scripted
from f6_sessions_c import STAMP_ALL, STAMP_C, good_c, held_pad, scripted_all, session_c

ALL_NAMES = {"s013": S13 | S13_TAPS | S13_B | S13_12, "s015": S15 | S15_MAX | S15_LONG | S15_B}


class Three(Reckoned):
    def test_s006_a_session_of_each_of_the_three_rounds_gives_thirteen_results_each_with_the_commit_it_draws_on(self) -> None:
        # Wrong if: 13, 15 or 18 is not written, or has the commit of 5a or 5b, or 14 has 5c's, or 19 or 21 is written from 5c.
        out = self.three(b=good_b_12())
        self.assertEqual([f"{n}.json" for n in ABC_FILES], out.files)
        self.assertEqual(13, len(out.files))
        for name in ABC_FILES:
            self.form(out, name, "holds", ALL_NAMES.get(name))
        for name in FROM_C:
            self.assertEqual(out.rounds["5c"][1], out.results[name]["commit"], name)
        for name in ("s001", "s002", "s009", "s014"):
            self.assertEqual(out.rounds["5b"][1], out.results[name]["commit"], name)
        for name in ROUND_A_ONLY:
            self.assertEqual(COMMIT, out.results[name]["commit"], name)
        self.assertEqual(
            sorted(f"{name} no result round-5d (no session of round 5d was given)" for name in FROM_D),
            sorted(x for x in out.stdout.splitlines() if " no result " in x),
            out.stdout,
        )

    def test_s006_the_order_the_sessions_are_given_in_makes_no_difference(self) -> None:
        # Wrong if: the round of a session is taken from its place on the command line.
        a = self.go([(STAMP_A, good()), (STAMP_B, good_b()), (STAMP_C, good_c())])
        b = self.go([(STAMP_C, good_c()), (STAMP_A, good()), (STAMP_B, good_b())])
        self.assertEqual(a.files, b.files)
        self.assertEqual(a.results, b.results)

    def test_s006_a_session_of_5c_alone_gives_the_three_results_and_names_the_other_rounds_for_the_rest(self) -> None:
        # Wrong if: 1, 2 or 9 is read from 5c, or 14 or a result of 5a is written, or 19 or 21 is, or the round named is the wrong one.
        out = self.only_c()
        self.assertEqual([f"{n}.json" for n in FROM_C], out.files)
        for name in FROM_C:
            self.form(out, name, "holds", ALL_NAMES.get(name, None) and (ALL_NAMES[name] - (S13_B | S13_12 | S15_B)))
        for name in ("s001", "s002", "s009") + ROUND_A_ONLY:
            self.assertEqual(["round-5a"], out.missing[name], name)
            self.assertIn(f"{name} no result round-5a (no session of round 5a was given)", out.stdout)
        self.assertEqual(["round-5b"], out.missing["s014"])
        self.assertIn("s014 no result round-5b (no session of round 5b was given)", out.stdout)
        for name in FROM_D:
            self.assertEqual(["round-5d"], out.missing[name], name)
            self.assertIn(f"{name} no result round-5d (no session of round 5d was given)", out.stdout)

    def test_s006_a_session_of_5a_and_one_of_5c_give_nine_results_and_name_5b_for_the_four_that_need_it(self) -> None:
        # Wrong if: a statement of 5b is written without it, or a statement of 5c is held up by the missing 5b, or the first
        # lacking round is not named: 5b for 1, 2, 9 and 14, 5d for 19 and 21.
        out = self.go([(STAMP_A, good()), (STAMP_C, good_c())])
        self.assertEqual([f"{n}.json" for n in sorted(ROUND_A_ONLY + FROM_C)], out.files)
        for name in ("s001", "s002", "s009", "s014"):
            self.assertEqual(["round-5b"], out.missing[name], name)
        for name in FROM_D:
            self.assertEqual(["round-5d"], out.missing[name], name)
        self.assertEqual({"s001", "s002", "s009", "s014"} | set(FROM_D), set(out.missing))

    def test_s006_a_session_of_5b_and_one_of_5c_name_5a_for_what_draws_on_it(self) -> None:
        # Wrong if: 1, 2 or 9 is written without 5a, or the missing round named for a statement lacking two is 5c's.
        out = self.go([(STAMP_B, good_b()), (STAMP_C, good_c())])
        self.assertEqual([f"{n}.json" for n in sorted(("s014",) + FROM_C)], out.files)
        for name in ("s001", "s002", "s009") + ROUND_A_ONLY:
            self.assertEqual(["round-5a"], out.missing[name], name)
        for name in FROM_D:
            self.assertEqual(["round-5d"], out.missing[name], name)

    def test_s006_two_sessions_of_5c_are_refused_and_so_is_a_scripted_run_of_all_three_beside_another(self) -> None:
        # Wrong if: a second session of the round is taken as a repeat, or a scripted `all` is read beside a session by hand.
        for sessions in (
            [(STAMP_C, good_c()), ("2026-12-22T12-00-00Z", good_c())],
            [(STAMP_ALL, scripted_all()), (STAMP_C, good_c())],
            [(STAMP_A, good()), (STAMP_ALL, scripted_all())],
        ):
            with self.subTest(n=len(sessions)):
                out = self.go(sessions, status=2)
                self.assertEqual([], out.files, "a refusal writes nothing")
                self.assertTrue(out.done.stderr.strip())
                self.assertNotIn("none of", out.done.stderr, "a round of 5c is a round the reckoning knows")

    def test_s006_a_session_of_all_three_rounds_that_was_not_scripted_is_refused(self) -> None:
        # Wrong if: round=all with scripted=0 is reckoned, by hand or as a scripted run.
        parts = scripted_all()
        parts["head"][0] = parts["head"][0].replace("scripted=1", "scripted=0")
        out = self.go([(STAMP_ALL, parts)], status=2)
        self.assertEqual([], out.files)
        self.assertNotIn("none of", out.done.stderr, "the round all is a round the reckoning knows")
        self.assertTrue(out.done.stderr.strip())

    def test_s006_a_session_of_5c_off_mains_power_bars_15_alone_of_the_three_it_gives_and_a_session_of_5b_does_not_bar_it(self) -> None:
        # Wrong if: power bars only 15 (the plan named 1, 2 and 15 before 5c), or follows the wrong session. 19 and 21 draw on round 5d, which
        # is not given, so they are the other two statements without a result.
        c = session_c()
        c["head"] = [x.replace("source=ac", "source=battery") for x in c["head"]]
        out = self.three(b=good_b_12(), c=c)
        self.assertEqual(["power"], out.missing.get("s015"), out.stdout)
        self.assertEqual({"s015", "s019", "s021"}, set(out.missing), out.stdout)
        for name in FROM_D:
            self.assertEqual(["round-5d"], out.missing[name], name)
        for name in ("s013", "s018"):
            self.form(out, name, "holds", ALL_NAMES.get(name))
        b = session_b()
        b["head"] = [x.replace("source=ac", "source=battery") for x in b["head"]]
        out = self.three(b=b)
        self.assertNotIn("s015", out.missing)
        self.form(out, "s015", "holds", ALL_NAMES["s015"])

    def test_s006_a_session_of_5c_in_which_a_leg_it_needs_is_short_names_the_part_of_its_statement(self) -> None:
        # Wrong if: a part missing for one statement holds up another of 5c.
        out = self.only_c(session_c(taps_held=None))
        self.lacks(out, "s018", "taps-held")
        for name in ("s013", "s015"):
            self.form(out, name, "holds", ALL_NAMES.get(name, None) and (ALL_NAMES[name] - (S13_B | S13_12 | S15_B)))

    def test_s006_the_result_of_18_that_differs_is_kept_unless_named_and_then_written(self) -> None:
        # Wrong if: 18 is written without --replace, or --replace 15 writes it, or 13 is rewritten with it. (Statement 18 fails here
        # by a click within 100 ms after a tap, the one thing that fails it now.)
        first = self.three()
        worse = session_c(pad_jsonl=held_pad(clicks=(3060,)))
        sessions = [(STAMP_A, good()), (STAMP_B, good_b()), (STAMP_C, worse)]
        kept = self.go(sessions, results=first.folder)
        self.assertRegex(kept.verdicts["s018"], rf"^s018 kept {re.escape(self.path(first, 's018'))} \(it differs from this reckoning; give --replace 0*18 to write it\)$")
        for name in ABC_FILES:
            if name != "s018":
                self.assertTrue(kept.verdicts[name].startswith(f"{name} unchanged "), kept.verdicts[name])
        other = self.go(sessions, results=first.folder, replace="15")
        self.assertTrue(other.verdicts["s018"].startswith("s018 kept "))
        both = self.go(sessions, results=first.folder, replace="018")
        self.assertEqual(f"s018 fails {self.path(first, 's018')}", both.verdicts["s018"])
        self.assertEqual("fails", json.loads((first.folder / "s018.json").read_text())["verdict"])


class ScriptedAll(Reckoned):
    def test_s006_a_scripted_run_of_all_made_before_round_5d_gives_no_file_and_prints_the_numbers_of_each_of_5c(self) -> None:
        # Wrong if: a file is written, a statement of 5c is not printed, or one that draws on 5c's legs is left out of 13, or 19 and 21,
        # which that run has no legs for, are given numbers.
        out = self.reckon(scripted_all())
        self.assertEqual([], out.files)
        self.assertEqual([], [x for x in out.stdout.splitlines() if " holds " in x or " fails " in x], out.stdout)
        for name in ("s001", "s002", "s003", "s009", "s011", "s013", "s014", "s015", "s018"):
            self.assertIn(name, out.printed, name)
        for name in FROM_D:
            self.assertNotIn(name, out.printed, name)
            self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith(f"{name} no result ")]), out.stdout)
        s13 = out.printed["s013"]
        self.numbers_are(s13, heavy_choices=2, thin_choices=2, named_taps_choices=2)
        s15 = out.printed["s015"]
        self.numbers_are(s15, lightings=4, words_min=100, never_arrived=0, lost_frames=0, long_lightings=3, long_frames_in=30,
                         long_frames_out=3, long_over_20_in=0, long_over_20_out=0, max_lightings=2)  # fmt: skip

    def test_s006_a_scripted_run_of_all_prints_of_18_the_numbers_of_the_log_and_none_that_need_a_pad_without_one(self) -> None:
        # Wrong if: a number that needs pad.jsonl is printed where the folder has none, or the taps are told apart by their leg wrongly.
        s18 = self.reckon(scripted_all()).printed["s018"]
        self.assertEqual({"taps", "matched", "strays", "free_taps", "free_matched", "free_strays", "match_median_ms", "match_max_ms", "call_us_max"}, set(s18))
        self.assertEqual(0, s18["call_us_max"])

    def test_s006_a_scripted_run_of_both_rounds_has_no_number_for_the_statements_of_5c_and_5d(self) -> None:
        # Wrong if: a scripted run of 5a and 5b is read for 13, 15, 18, 19 or 21, which draw on the legs of 5c and 5d.
        out = self.reckon(scripted())
        for name in FROM_C:
            self.assertNotIn(name, out.printed, name)
            self.assertEqual(["round-5c"], out.missing[name], name)
        for name in FROM_D:
            self.assertNotIn(name, out.printed, name)
            self.assertEqual(["round-5d"], out.missing[name], name)
        self.assertIn("s014", out.printed)


if __name__ == "__main__":
    unittest.main()
