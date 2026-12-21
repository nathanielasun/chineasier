"""Statement 6 of unit F.6, the part for the four rounds together: a session of each of 5a to 5d, one of 5d beside others, and a scripted run
of all four rounds.

Round 5d gives statements 19 and 21 (SESSION.md, "Round 5d's lines" and the table of the rounds); 18 stays with 5c, so the four sessions
give fifteen results. A comment of one line on a test says which wrong reckoning it catches. All fail until the builder writes the
reckoning of 5d.
"""

from __future__ import annotations

import json
import re
import unittest

from f6_reckon_case import (
    ALL_FILES,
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
    S21,
    S21_C,
    Reckoned,
)
from f6_sessions import COMMIT, good
from f6_sessions_b import STAMP_A, STAMP_B, good_b, good_b_12
from f6_sessions_c import STAMP_C, good_c, scripted_all, session_c
from f6_sessions_d import STAMP_ALL_D, STAMP_D, good_d, scripted_all_d, session_d

ALL_NAMES = {"s013": S13 | S13_TAPS | S13_B | S13_12, "s015": S15 | S15_MAX | S15_LONG | S15_B, "s021": S21 | S21_C}


def without(*keys: str) -> dict[str, list[str]]:
    """The scripted run of all four rounds with those parts of 5d taken away."""
    parts = scripted_all_d()
    for key in keys:
        del parts[key]
    return parts


class Four(Reckoned):
    def test_s006_a_session_of_each_of_the_four_rounds_gives_fifteen_results_each_with_the_commit_it_draws_on(self) -> None:
        # Wrong if: 19 or 21 has the commit of 5c, 18 has 5d's, or one of the twelve earlier is not written.
        out = self.four(b=good_b_12())
        self.assertEqual([f"{n}.json" for n in ALL_FILES], out.files)
        self.assertEqual(15, len(out.files))
        for name in ALL_FILES:
            self.form(out, name, "holds", ALL_NAMES.get(name))
        for name in FROM_D:
            self.assertEqual(out.rounds["5d"][1], out.results[name]["commit"], name)
        for name in FROM_C:
            self.assertEqual(out.rounds["5c"][1], out.results[name]["commit"], name)
        for name in ("s001", "s002", "s009", "s014"):
            self.assertEqual(out.rounds["5b"][1], out.results[name]["commit"], name)
        for name in ROUND_A_ONLY:
            self.assertEqual(COMMIT, out.results[name]["commit"], name)
        self.assertEqual([], [x for x in out.stdout.splitlines() if " no result " in x], out.stdout)

    def test_s006_a_session_of_5d_alone_gives_19_and_21_and_names_the_other_rounds_for_the_rest(self) -> None:
        # Wrong if: 18 is read from 5d, or 13 or 15 is written from it, or the round named is not the first lacking in the order of the rounds.
        out = self.only_d()
        self.assertEqual([f"{n}.json" for n in sorted(FROM_D)], out.files)
        for name in ("s001", "s002", "s009", "s014") + ROUND_A_ONLY:
            self.assertEqual(["round-5a"] if name != "s014" else ["round-5b"], out.missing[name], name)
        for name in FROM_C:
            self.assertEqual(["round-5c"], out.missing[name], name)
            self.assertIn(f"{name} no result round-5c (no session of round 5c was given)", out.stdout)

    def test_s006_a_session_of_5c_off_mains_power_does_not_bar_19_and_21(self) -> None:
        # Wrong if: 19 or 21 follows the session of 5c for its power.
        c = session_c()
        c["head"] = [x.replace("source=ac", "source=battery") for x in c["head"]]
        out = self.four(b=good_b_12(), c=c)
        self.assertEqual(["power"], out.missing.get("s015"), out.stdout)
        self.form(out, "s019", "holds")
        self.form(out, "s021", "holds", S21 | S21_C)

    def test_s006_the_results_of_19_and_21_that_differ_are_kept_unless_named_and_then_written(self) -> None:
        # Wrong if: 21 is written for --replace 19, or a number is read as one only, or the other thirteen are rewritten.
        first = self.four(b=good_b_12())
        worse = session_d()
        worse["questions"] = [x.replace("tap_late value=0", "tap_late value=1") for x in worse["questions"]]
        sessions = [(STAMP_A, good()), (STAMP_B, good_b_12()), (STAMP_C, good_c()), (STAMP_D, worse)]
        kept = self.go(sessions, results=first.folder)
        self.assertRegex(
            kept.verdicts["s019"],
            rf"^s019 kept {re.escape(self.path(first, 's019'))} \(it differs from this reckoning; give --replace 0*19 to write it\)$",
        )
        for name in ALL_FILES:
            if name != "s019":
                self.assertTrue(kept.verdicts[name].startswith(f"{name} unchanged "), kept.verdicts[name])
        other = self.go(sessions, results=first.folder, replace="21")
        self.assertTrue(other.verdicts["s019"].startswith("s019 kept "))
        written = self.go(sessions, results=first.folder, replace="019,21")
        self.assertEqual(f"s019 fails {self.path(first, 's019')}", written.verdicts["s019"])
        self.assertEqual("fails", json.loads((first.folder / "s019.json").read_text())["verdict"])
        self.assertTrue(written.verdicts["s021"].startswith("s021 unchanged "))

    def test_s006_two_sessions_of_5d_are_refused_and_so_is_a_scripted_run_of_all_four_beside_another(self) -> None:
        # Wrong if: a second session of the round is taken as a repeat, or a scripted `all` is read beside a session by hand.
        for sessions in (
            [(STAMP_D, good_d()), ("2026-12-22T16-00-00Z", good_d())],
            [(STAMP_ALL_D, scripted_all_d()), (STAMP_D, good_d())],
            [(STAMP_C, good_c()), (STAMP_ALL_D, scripted_all_d())],
        ):
            with self.subTest(n=len(sessions)):
                out = self.go(sessions, status=2)
                self.assertEqual([], out.files, "a refusal writes nothing")
                self.assertTrue(out.done.stderr.strip())
                self.assertNotIn("none of", out.done.stderr, "a round of 5d is a round the reckoning knows")


class ScriptedAll(Reckoned):
    def test_s006_a_scripted_run_of_all_four_rounds_gives_no_file_and_prints_the_numbers_of_each(self) -> None:
        # Wrong if: a file is written, or a statement of 5d is left out of what is printed.
        out = self.reckon_all(scripted_all_d())
        self.assertEqual([], out.files)
        self.assertEqual([], [x for x in out.stdout.splitlines() if " holds " in x or " fails " in x], out.stdout)
        for name in ("s001", "s002", "s003", "s009", "s011", "s013", "s014", "s015", "s018", "s019", "s021"):
            self.assertIn(name, out.printed, name)

    def test_s006_a_scripted_run_of_all_four_prints_for_21_what_its_short_legs_give(self) -> None:
        # Wrong if: the short legs of 5d are counted as the twenty of the owner's, or the rule is held to the scripted choices.
        s21 = self.reckon_all(scripted_all_d()).printed["s021"]
        # click-mid-1 has two choices (the second picked by a take-back), click-mid-2 two (fingers, then a tap), click-full two.
        self.assertEqual(6, s21["choices"])
        self.assertEqual(2, s21["click_mid_1_choices"])
        self.assertEqual(2, s21["click_mid_2_choices"])
        self.assertEqual(2, s21["click_full_choices"])
        self.assertEqual(1, s21["nothing_fingers"])
        self.assertEqual(1, s21["choices_tap"])
        self.assertEqual(1, s21["back_differs"])

    def test_s006_a_scripted_run_of_all_four_prints_for_19_the_numbers_that_need_no_answer_and_none_that_do(self) -> None:
        # Wrong if: an answer's number is printed where a scripted run has none, or the seconds are not between the `show` lines.
        s19 = self.reckon_all(scripted_all_d()).printed["s019"]
        self.assertFalse({"tap_late", "tap_too_many", "line_jumped", "click_wrong"} & set(s19), s19)
        self.assertEqual(10, s19["mid_secs"])
        self.assertEqual(3, s19["mid_passes"])
        self.assertEqual(2, s19["full_passes"])
        self.assertEqual(5, s19["full_secs"])
        self.assertEqual(0, s19["taps_off_slow"])

    def test_s006_a_scripted_run_of_all_made_with_5d_legs_names_no_part_for_the_statements_it_prints(self) -> None:
        # Wrong if: 19 or 21 is a `no result` where the scripted run has the legs.
        out = self.reckon_all(scripted_all_d())
        for name in ("s019", "s021"):
            self.assertNotIn(name, out.missing, out.stdout)

    def test_s006_a_scripted_run_with_a_leg_of_5d_missing_names_that_leg_alone_and_never_a_part_of_the_owners_counts(self) -> None:
        # Satisfied by the code as it stands, if it reads the parts of a scripted run so (it pins what must stay). Wrong if: a scripted run
        # that has no `free` names `kept-taps`, `kept-fast` or an answer for 19 (it makes no tap and has no answer), one that lacks a
        # leg of 21 names `choices` (its legs hold two choices, not twenty), or a statement names two parts or the part that comes later.
        # The run made before round 5d has none of 5d's legs, and one made with them but not `free` or `click-full` lacks that one.
        cases = (
            ("made before 5d", scripted_all(), {"s019": ["free"], "s021": ["click-mid-1"]}),
            ("no free", without("free-d"), {"s019": ["free"]}),
            ("no click-full", without("click-full-d"), {"s021": ["click-full"]}),
            ("no click-mid-2", without("click-mid-2-d"), {"s021": ["click-mid-2"]}),
            ("none of the three", without("click-mid-1-d", "click-mid-2-d", "click-full-d"), {"s021": ["click-mid-1"]}),
        )
        for label, parts, expected in cases:
            with self.subTest(label):
                out = self.reckon_all_with(parts)
                self.assertEqual(expected, {k: v for k, v in out.missing.items() if k in FROM_D}, out.stdout)
                for name in ("s019", "s021"):
                    lines = [x for x in out.stdout.splitlines() if x.startswith(f"{name} no result ")]
                    self.assertEqual(1 if name in expected else 0, len(lines), out.stdout)
                    if name not in expected:
                        self.assertIn(name, out.printed, out.stdout)
                self.assertEqual([], out.files)

    def reckon_all_with(self, parts: dict[str, list[str]]):  # noqa: ANN201
        return self.go([(STAMP_ALL_D, parts)])

    def reckon_all(self, parts: dict[str, list[str]]):  # noqa: ANN201
        return self.go([(STAMP_ALL_D, parts)])


def taps_off_lines(out) -> list[str]:  # noqa: ANN001
    """The values of the `read taps_off` lines the command printed, in the order they stand."""
    return [x.split()[2] for x in out.stdout.splitlines() if x.startswith("read taps_off ")]


def d_with_taps_off(why: str):  # noqa: ANN201
    """The good session of 5d with a `taps-off` line of that `why` in `marks`, before the leg's last line."""
    parts = good_d()
    parts["marks"] = parts["marks"][:-1] + [f"taps-off why={why} at=4500 call_us=61000", parts["marks"][-1]]
    return parts


class TapsOff(Reckoned):
    def test_s006_read_taps_off_is_printed_once_for_each_session_of_5c_and_of_5d_5cs_first(self) -> None:
        # Wrong if: one line stands for both sessions (the last or the first wins), the line of 5d comes before 5c's, or a value is taken
        # from the other session's `taps-off` line.
        c_slow = session_c(owner_taps=None, felt_free=["answer name=felt_free value=1", "taps-off why=slow at=5000 call_us=62000"])
        c_not_felt = session_c(owner_taps=None, felt_held=["answer name=felt_held value=0", "taps-off why=not_felt at=none call_us=none"])
        for c, d, expected in (
            (c_slow, good_d(), ["slow", "none"]),
            (good_c(), d_with_taps_off("slow"), ["none", "slow"]),
            (c_not_felt, d_with_taps_off("slow"), ["not_felt", "slow"]),
            (good_c(), good_d(), ["none", "none"]),
        ):
            with self.subTest(expected=expected):
                out = self.go([(STAMP_D, d), (STAMP_C, c)])  # given 5d first: the order of the rounds decides
                self.assertEqual(expected, taps_off_lines(out), out.stdout)

    def test_s006_read_taps_off_is_printed_once_for_a_session_of_5c_or_of_5d_alone(self) -> None:
        # Wrong if: the line is left out where only one of the two rounds is given, or printed twice.
        self.assertEqual(["none"], taps_off_lines(self.only_c()))
        self.assertEqual(["slow"], taps_off_lines(self.only_d(d_with_taps_off("slow"))))
        self.assertEqual(["none"], taps_off_lines(self.only_d()))

    def test_s006_sessions_of_5a_and_5b_give_no_read_taps_off_line(self) -> None:
        # Satisfied by the code as it stands, if it prints the line for 5c alone (it pins what must stay). Wrong if: a line is printed
        # for a round that makes no tap.
        out = self.go([(STAMP_A, good()), (STAMP_B, good_b())])
        self.assertEqual([], taps_off_lines(out), out.stdout)
        out = self.go([(STAMP_A, good()), (STAMP_B, good_b()), (STAMP_C, good_c())])
        self.assertEqual(["none"], taps_off_lines(out), out.stdout)

    def test_s006_a_scripted_run_of_all_four_prints_read_taps_off_once(self) -> None:
        # Wrong if: the scripted run, which stands for 5c and 5d at once, prints the line for each of them.
        out = self.go([(STAMP_ALL_D, scripted_all_d())])
        self.assertEqual(1, len(taps_off_lines(out)), out.stdout)


_unused = (unittest,)

if __name__ == "__main__":
    unittest.main()
