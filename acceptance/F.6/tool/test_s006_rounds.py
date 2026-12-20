"""Statement 6 of unit F.6, the part for several sessions: a session of round 5a and one of round 5b together.

Made-up sessions in the form of `harness/F.6/SESSION.md`, each in a folder named by its stamp, with the numbers
worked out by hand. A comment of one line on a made-up session says which wrong reckoning it catches. Statements
13 to 15 are in `test_s006_touch.py` and `test_s006_families.py`.
"""

from __future__ import annotations

import json
import re
import unittest

from f6_reckon_case import NAMES, RESULT_FILES, ROUND_A_ONLY, Reckoned, session, session_b
from f6_sessions import ATLAS, COMMIT, cover, fields, good, leg
from f6_sessions_b import (
    COMMIT_B,
    PAD_ON,
    STAMP_A,
    STAMP_B,
    STAMP_BOTH,
    STAMP_SLEEP,
    family_hand_line,
    good_b,
    hand_leg,
    leg_b,
    named_leg,
    named_rows,
    scripted,
    select_line,
)

FROM_BOTH = ("s001", "s002", "s009")


def before_done(parts: dict[str, list[str]], name: str, lines: list[str]) -> dict[str, list[str]]:
    """A part put in just before `done`, so that its lines are not read as the lines after the end."""
    done = parts.pop("done")
    parts[name] = lines
    parts["done"] = done
    return parts


class TwoSessions(Reckoned):
    def test_s006_a_session_of_each_round_gives_twelve_results_each_with_the_commit_it_draws_on(self) -> None:
        # Wrong if: a result of 13 to 15 is not written, or a commit is the 5a session's where the statement draws on 5b.
        out = self.both()
        self.assertEqual([f"{n}.json" for n in RESULT_FILES], out.files)
        for name in RESULT_FILES:
            self.form(out, name, "holds")
        for name in FROM_BOTH + ("s013", "s014", "s015"):
            self.assertEqual(COMMIT_B, out.results[name]["commit"], name)
        for name in ROUND_A_ONLY:
            self.assertEqual(COMMIT, out.results[name]["commit"], name)
        self.assertEqual([], [x for x in out.stdout.splitlines() if " no result " in x], out.stdout)

    def test_s006_the_order_of_the_session_words_decides_nothing_and_the_rounds_do(self) -> None:
        # Wrong if: the last session given is the one that is read, or the first.
        one = self.go([(STAMP_A, good()), (STAMP_B, good_b())])
        other = self.go([(STAMP_B, good_b()), (STAMP_A, good())])
        self.assertEqual(one.files, other.files)
        for name in one.files:
            self.assertEqual(one.results[name[:4]], other.results[name[:4]], name)

    def test_s006_a_result_of_two_sessions_says_so_in_its_note_and_counts_two_sessions(self) -> None:
        # Wrong if: the stamps or the commits are not the sessions' own, or the sentence stands on a result of one session.
        out = self.both()
        want = f"Its parts come from two sessions: round 5a's of {STAMP_A} on {COMMIT} and round 5b's of {STAMP_B} on {COMMIT_B}."
        for name in FROM_BOTH:
            with self.subTest(statement=name):
                self.assertTrue(self.note(out, name).startswith(want), self.note(out, name))
                self.assertEqual(2, out.results[name]["numbers"]["sessions"])
        for name in RESULT_FILES:
            if name not in FROM_BOTH:
                with self.subTest(statement=name):
                    self.assertNotIn("two sessions", out.results[name].get("note", ""))
                    self.assertNotIn("sessions", out.results[name]["numbers"])

    def test_s006_a_note_that_was_there_follows_the_sentence_of_the_two_sessions(self) -> None:
        # Wrong if: the sentence takes the place of the note's own words.
        note = self.note(self.both(), "s001")
        self.assertIn("mains power", note)
        self.assertIn("mains power", self.note(self.both(), "s002"))

    def test_s006_a_scripted_run_prints_no_count_of_sessions(self) -> None:
        # Wrong if: the number `sessions` is printed for one session of both rounds. (A statement that something is
        # never printed: the 5a reckoning, which has no such number, passes it.)
        out = self.reckon(scripted())
        for name in FROM_BOTH:
            self.assertNotIn("sessions", out.printed[name])

    def test_s006_a_session_of_5a_that_names_its_round_is_read_as_one_without(self) -> None:
        # Wrong if: a session line that says round=5a is read as no round at all, and refused or missed.
        parts = good()
        parts["head"][0] += " round=5a"
        out = self.both(parts)
        self.assertEqual([f"{n}.json" for n in RESULT_FILES], out.files)
        self.assertEqual(COMMIT, out.results["s003"]["commit"])


class FromTheRoundsTheRulesName(Reckoned):
    def test_s006_a_leg_of_5a_is_read_in_the_session_of_5a_and_not_in_the_one_that_happens_to_hold_it(self) -> None:
        # Wrong if: the last session's leg of that name wins, or the 5b session's far-60k is read for statement 1.
        stray = before_done(good_b(), "far-60k", leg("far-60k", [300] * 100, sheet="full", plates=1))
        out = self.both(b=stray)
        s1 = self.form(out, "s001", "holds")
        self.numbers_are(s1, far_60k_median_ms=16, far_60k_plates_min=60000)

    def test_s006_a_leg_of_5b_is_read_in_the_session_of_5b_and_not_in_the_one_that_happens_to_hold_it(self) -> None:
        # Wrong if: the first session's leg of that name wins, or the 5a session's events-60k is read.
        stray = before_done(good(), "events-60k", leg("events-60k", [300] * 100, sheet="full", plates=1))
        s1 = self.form(self.both(a=stray), "s001", "holds")
        self.numbers_are(s1, events_60k_median_ms=16, events_60k_far_plates_min=60000)

    def test_s006_an_answer_is_read_in_the_session_of_its_round(self) -> None:
        # Wrong if: a stutter answer is read in whichever session holds it.
        a = good()
        a["stutter-far"] = a["stutter-far"] + ["answer name=stutter_pad_far value=1", "answer name=stutter_pad_most value=1"]
        out = self.both(a=a)
        s1 = self.form(out, "s001", "holds")
        self.numbers_are(s1, stutter_far=0, stutter_pad_far=0)
        self.form(out, "s002", "holds")
        b = good_b()
        b["stutter-pad-far"] = b["stutter-pad-far"] + ["answer name=stutter_far value=1"]
        b["stutter-pad-most"] = b["stutter-pad-most"] + ["answer name=stutter_most value=1"]
        out = self.both(b=b)
        self.numbers_are(self.form(out, "s001", "holds"), stutter_far=0, stutter_pad_far=0)
        self.numbers_are(self.form(out, "s002", "holds"), stutter_most=0, stutter_pad_most=0)

    def test_s006_the_other_statements_of_5a_are_read_in_the_session_of_5a(self) -> None:
        # Wrong if: the atlas, the face or the shader are read in the session of 5b, whose atlas says 0.8.
        out = self.both()
        s3 = self.form(out, "s003", "holds")
        self.numbers_are(s3, height=0.92, cell=100, glyph_px=88.32)
        self.assertIn("0.92 units", self.note(out, "s012"))

    def test_s006_a_seen_line_counts_for_a_leg_in_the_session_of_that_legs_round(self) -> None:
        # Wrong if: a seen line of a 5b leg is counted in the session of 5a, or of a 5a leg in the session of 5b.
        a = good()
        a["seen"] = a["seen"] + ["seen what=flicker leg=events-60k at=5 p=1 cx=0 cy=0", "seen what=late leg=owner-family at=5 p=1 cx=0 cy=0"]
        b = good_b()
        b["events-60k"] = b["events-60k"] + [
            "seen what=flicker leg=events-60k at=5 p=1 cx=0 cy=0",
            "seen what=flicker leg=events-60k at=6 p=1 cx=0 cy=0",
            "seen what=late leg=owner-family at=7 p=1 cx=0 cy=0",
            "seen what=late leg=owner-steady at=8 p=1 cx=0 cy=0",
            "seen what=flicker leg=owner-named-12 at=9 p=1 cx=0 cy=0",
        ]
        s9 = self.form(self.both(a=a, b=b), "s009", "holds")
        self.assertEqual(50, len([n for n in s9 if n.startswith("seen_")]))
        counted = {n: v for n, v in s9.items() if n.startswith("seen_") and v}
        self.assertEqual(
            {"seen_late_owner_steady": 2, "seen_flicker_owner_steady": 1, "seen_flicker_pinch_steps": 1,
             "seen_flicker_events_60k": 2, "seen_late_owner_family": 1, "seen_flicker_owner_named_12": 1},
            counted,
        )  # fmt: skip

    def test_s006_a_round_not_given_is_named_and_writes_nothing(self) -> None:
        # Wrong if: a result of 1, 2 or 9 is written from one session, or the missing round is not named in the words.
        out = self.reckon(session())
        self.assertEqual([f"{n}.json" for n in ROUND_A_ONLY], out.files)
        for name in FROM_BOTH + ("s013", "s014", "s015"):
            self.assertEqual(["round-5b"], out.missing[name], name)
            self.assertIn(f"{name} no result round-5b (no session of round 5b was given)", out.stdout)
        out = self.go([(STAMP_B, good_b())])
        self.assertEqual(["s013.json", "s014.json", "s015.json"], out.files)
        for name in FROM_BOTH + ROUND_A_ONLY:
            self.assertEqual(["round-5a"], out.missing[name], name)
            self.assertIn(f"{name} no result round-5a (no session of round 5a was given)", out.stdout)

    def test_s006_statement_4_is_read_in_the_session_of_the_sleep_where_one_is_given(self) -> None:
        # Wrong if: the context line of the session of 5a is read where a sleep session was given, or its commit is.
        sleep = {
            "head": [f"session commit={'1' * 40} scripted=0 round=sleep", *good()["head"][1:]],
            "context": ["context lost=1 restored=0 renewed=1 renewed_ok=1 pixel_ok=1 lock_screen=0 no_context=0"],
            "alone": ["alone part=sleep"],
            "wake": good()["wake"],
            "sheet-back": good()["sheet-back"],
            "done": ["done"],
        }
        out = self.go([(STAMP_A, good()), (STAMP_B, good_b()), (STAMP_SLEEP, sleep)])
        s4 = self.form(out, "s004", "fails")
        self.assertEqual("1" * 40, out.results["s004"]["commit"])
        self.assertEqual(1, s4["context_renewed"])
        self.assertIn("squares alone", self.note(out, "s004"))
        self.assertEqual(COMMIT, out.results["s003"]["commit"])
        self.assertNotIn("two sessions", self.note(out, "s004"))


class Refused(Reckoned):
    def refused(self, sessions: list) -> None:
        out = self.go(sessions, status=2)
        self.assertEqual([], out.files, "a refusal writes nothing")
        self.assertTrue(out.done.stderr.strip(), "a refusal says why, in a sentence on standard error")
        self.assertEqual([], [x for x in out.stdout.splitlines() if re.match(r"^s\d{3} (holds|fails|unchanged|kept) ", x)], out.stdout)

    def test_s006_two_sessions_of_one_round_are_refused(self) -> None:
        # Wrong if: the second session of a round is read in place of the first, or beside it.
        self.refused([(STAMP_A, good()), ("2026-12-22T08-00-00Z", good())])
        self.refused([(STAMP_B, good_b()), ("2026-12-22T08-00-00Z", good_b())])

    def test_s006_a_scripted_session_beside_any_other_is_refused(self) -> None:
        # Wrong if: a scripted run is reckoned with a session by hand, of either round.
        self.refused([(STAMP_BOTH, scripted()), (STAMP_A, good())])
        self.refused([(STAMP_B, good_b()), (STAMP_BOTH, scripted())])
        self.refused([(STAMP_A, good()), (STAMP_B, good_b()), (STAMP_BOTH, scripted())])

    def test_s006_a_session_of_both_rounds_that_was_not_scripted_is_refused(self) -> None:
        # Wrong if: round=both with scripted=0 is reckoned, as a session by hand or as a scripted one.
        parts = scripted()
        parts["head"][0] = parts["head"][0].replace("scripted=1", "scripted=0")
        self.refused([(STAMP_BOTH, parts)])

    def test_s006_a_scripted_session_alone_and_a_sleep_beside_the_two_rounds_are_no_refusal_and_two_sleeps_are(self) -> None:
        # Wrong if: a scripted session alone is refused, or a sleep session beside the other two is taken for a second of one round.
        out = self.reckon(scripted())
        self.assertEqual([], out.files)
        sleep = {"head": [f"session commit={COMMIT} scripted=0 round=sleep"], "context": good()["context"], "done": ["done"]}
        self.go([(STAMP_A, good()), (STAMP_B, good_b()), (STAMP_SLEEP, sleep)])
        self.refused([(STAMP_SLEEP, sleep), ("2026-12-22T09-00-00Z", sleep)])


class Replace(Reckoned):
    def path(self, out, name: str) -> str:
        return str(out.folder / f"{name}.json")

    def test_s006_a_result_that_is_new_is_written_and_told_by_its_verdict(self) -> None:
        # Wrong if: the line opens with another word, or has no path.
        out = self.both()
        for name in RESULT_FILES:
            self.assertEqual(f"{name} holds {self.path(out, name)}", out.verdicts[name])

    def test_s006_the_same_reckoning_again_leaves_every_file_and_says_unchanged(self) -> None:
        # Wrong if: a file is rewritten with the same words, or the line does not give the verdict.
        first = self.both()
        before = {n: (first.folder / n).stat().st_mtime_ns for n in first.files}
        text = {n: (first.folder / n).read_text() for n in first.files}
        again = self.go([(STAMP_A, good()), (STAMP_B, good_b())], results=first.folder)
        for name in RESULT_FILES:
            self.assertEqual(f"{name} unchanged {self.path(first, name)} (holds)", again.verdicts[name])
        self.assertEqual(before, {n: (first.folder / n).stat().st_mtime_ns for n in first.files})
        self.assertEqual(text, {n: (first.folder / n).read_text() for n in first.files})

    def test_s006_a_result_that_differs_is_kept_unless_the_statement_is_named_and_the_others_are_as_they_were(self) -> None:
        # Wrong if: a differing file is written over, or --replace of one statement writes another, or a number is not read as a number.
        first = self.both()
        slow = session_b(events_60k=leg_b("events-60k", [18] * 100, sheet="full", p=[0.697] * 50 + [12] * 50, plates=[60000] * 50 + [8000] * 50))
        sessions = [(STAMP_A, good()), (STAMP_B, slow)]
        old = (first.folder / "s001.json").read_text()
        kept = self.go(sessions, results=first.folder)
        self.assertRegex(kept.verdicts["s001"], rf"^s001 kept {re.escape(self.path(first, 's001'))} \(it differs from this reckoning; give --replace 0*1 to write it\)$")
        self.assertEqual(old, (first.folder / "s001.json").read_text())
        for name in RESULT_FILES:
            if name != "s001":
                self.assertTrue(kept.verdicts[name].startswith(f"{name} unchanged "), kept.verdicts[name])
        named = self.go(sessions, results=first.folder, replace="13")
        self.assertTrue(named.verdicts["s013"].startswith("s013 unchanged "), "naming a statement that does not differ writes and tells nothing new")
        self.assertTrue(named.verdicts["s001"].startswith("s001 kept "), "naming another statement does not write this one")
        self.assertEqual(old, (first.folder / "s001.json").read_text())
        written = self.go(sessions, results=first.folder, replace="1")
        self.assertEqual(f"s001 fails {self.path(first, 's001')}", written.verdicts["s001"])
        self.assertEqual("fails", json.loads((first.folder / "s001.json").read_text())["verdict"])
        for name in RESULT_FILES:
            if name != "s001":
                self.assertTrue(written.verdicts[name].startswith(f"{name} unchanged "), written.verdicts[name])

    def test_s006_replace_takes_a_list_of_numbers_with_or_without_their_leading_zeros(self) -> None:
        # Wrong if: only the first number of the list is read, or 009 is not a number.
        first = self.both()
        wrong_b = session_b(
            events_60k=leg_b("events-60k", [18] * 100, sheet="full", p=[0.697] * 50 + [12] * 50, plates=[60000] * 50 + [8000] * 50),
            owner_named=[PAD_ON, *named_leg(rows=named_rows(right=[0] * 4 + [1] * 16)), "pad on=0 cause=page trial=0 at=none"],
        )
        sessions = [(STAMP_A, good()), (STAMP_B, wrong_b)]
        for words in ("1,13", "001,013", "13,1"):
            with self.subTest(replace=words):
                base = self.both()
                out = self.go(sessions, results=base.folder, replace=words)
                self.assertEqual(f"s001 fails {self.path(base, 's001')}", out.verdicts["s001"])
                self.assertRegex(out.verdicts["s013"], r"^s013 fails ")
        kept = self.go(sessions, results=first.folder)
        self.assertTrue(kept.verdicts["s001"].startswith("s001 kept "))
        self.assertTrue(kept.verdicts["s013"].startswith("s013 kept "))

    def test_s006_a_statement_with_no_result_leaves_the_file_that_is_there(self) -> None:
        # Wrong if: a file is removed or emptied where its statement now lacks a part.
        first = self.both()
        old = (first.folder / "s001.json").read_text()
        out = self.go([(STAMP_A, good()), (STAMP_B, session_b(stutter_pad_far=None))], results=first.folder, replace="1")
        self.assertEqual(["stutter_pad_far"], out.missing["s001"])
        self.assertNotIn("s001", out.verdicts)
        self.assertEqual(old, (first.folder / "s001.json").read_text())


class ForTheLead(Reckoned):
    def test_s006_the_two_looks_answers_are_printed_where_they_were_given(self) -> None:
        # Wrong if: an answer is turned the wrong way, or a line is printed where the session holds none.
        out = self.both()
        self.assertEqual("1", out.read["readable_kept"])
        self.assertEqual("1", out.read["marks_far_clear"])
        b = good_b()
        b["look"] = ["look sheet=mid p=7", "answer name=readable_kept value=0", "look sheet=day p=3.5", "answer name=marks_far_clear value=0"]
        out = self.both(b=b)
        self.assertEqual(("0", "0"), (out.read["readable_kept"], out.read["marks_far_clear"]))
        b["look"] = ["look sheet=mid p=7", "look sheet=day p=3.5", "answer name=marks_far_clear value=1"]
        out = self.both(b=b)
        self.assertNotIn("readable_kept", out.read)
        self.assertEqual("1", out.read["marks_far_clear"])
        self.assertEqual("holds", out.results["s001"]["verdict"], "no statement reads them")

    def test_s006_the_largest_gap_of_a_first_frame_is_printed(self) -> None:
        # Wrong if: the first, the last or a sum is printed in place of the largest.
        b = good_b()
        b["family-near"] = b["family-near"] + ["first leg=family-near gap_ms=31.2 script_ms=4.8"]
        b["pad-far"] = b["pad-far"][:-1] + ["first leg=pad-far gap_ms=4.5 script_ms=1.1", b["pad-far"][-1]]
        out = self.both(b=b)
        self.assertAlmostEqual(31.2, float(out.read["first_gap_max_ms"]))
        out = self.both(b=session_b(events_60k=leg_b("events-60k", [16] * 90 + [18] * 10, sheet="full", p=[0.697] * 50 + [12] * 50, plates=[60000] * 50 + [8000] * 50)))
        self.assertNotIn("first_gap_max_ms", out.read)

    def test_s006_the_largest_lag_of_each_leg_of_5b_is_printed_from_all_its_frames(self) -> None:
        # Wrong if: the lag of the first second is left out, the legs are mixed, a frame with no lag is not 0, or a leg of 5a is printed.
        slow = leg_b("events-60k", [16] * 90 + [18] * 10, sheet="full", p=[0.697] * 50 + [12] * 50,
                     plates=[60000] * 50 + [8000] * 50, lag=[9.1] + [0.4] * 99)  # fmt: skip
        pad = leg_b("pad-far", [16] * 45 + [19] * 5, sheet="full", hand=1, secs=30, plates=60000, lag=[0.1] * 49 + [2.5])
        out = self.both(b=session_b(events_60k=slow, pad_far=[PAD_ON, *pad, "pad on=0 cause=page trial=0 at=none"]))
        self.assertAlmostEqual(9.1, float(out.read["lag_max_ms_events_60k"]))
        self.assertAlmostEqual(2.5, float(out.read["lag_max_ms_pad_far"]))
        self.assertAlmostEqual(0, float(out.read["lag_max_ms_family_near"]))
        self.assertAlmostEqual(0, float(out.read["lag_max_ms_owner_named"]))
        self.assertNotIn("lag_max_ms_far_60k", out.read)
        self.assertNotIn("lag_max_ms_owner_named_12", out.read, "a leg that was not run is not printed")

    def test_s006_the_lines_for_the_lead_are_printed_for_a_scripted_run_too(self) -> None:
        # Wrong if: the lines stand only where results are written.
        out = self.reckon(scripted())
        self.assertAlmostEqual(0.0, float(out.read["lag_max_ms_pad_most"]))
        self.assertAlmostEqual(17.2, float(out.read["first_gap_max_ms"]))
        self.assertNotIn("readable_kept", out.read)


class Cut(Reckoned):
    ESCAPE = "pad on=0 cause=escape trial=0 at=14210.6"

    def run_of_family(self, **more: list[str]) -> list[str]:
        return hand_leg(**more)

    def test_s006_of_a_leg_run_again_the_second_is_read_and_its_lines_are_not_joined_to_the_first(self) -> None:
        # Wrong if: both runs are read together, or the first (whose lines are all by a move) is read.
        first = hand_leg(
            selects=[select_line(3000 + 100 * i, "tile", "move", f"w9{i}") for i in range(6)],
            families=[family_hand_line(3500, "touch")] * 4,
            sets=[],
        )
        lines = [PAD_ON, *first, self.ESCAPE, PAD_ON, *hand_leg(), "pad on=0 cause=page trial=0 at=none"]
        s14 = self.form(self.both(b=session_b(owner_family=lines)), "s014", "holds")
        self.numbers_are(s14, select_moves=4, finger_selects=5, touch_families=2, rest_presses=2, touch_share=0.4)

    def test_s006_where_the_last_run_was_cut_short_the_last_that_was_not_is_read(self) -> None:
        # Wrong if: the last leg of the name is read whatever it ended with.
        second = hand_leg(selects=[select_line(3000, "tile", "move", "w91")], families=[family_hand_line(3500, "touch")], sets=[])
        lines = [PAD_ON, *hand_leg(), "pad on=0 cause=page trial=0 at=none", PAD_ON, *second, "pad on=0 cause=focus trial=0 at=20000.5"]
        s14 = self.form(self.both(b=session_b(owner_family=lines)), "s014", "holds")
        self.numbers_are(s14, select_moves=4, touch_families=2, rest_presses=2)

    def test_s006_a_leg_that_was_cut_short_and_not_run_again_is_a_part_missing(self) -> None:
        # Wrong if: a cut leg is reckoned, or its absence takes the other results.
        for cause in ("escape", "idle", "focus", "sleep", "closed", "exit", "watcher_lost"):
            with self.subTest(cause=cause):
                lines = [PAD_ON, *hand_leg(), f"pad on=0 cause={cause} trial=0 at=14210.6"]
                out = self.both(b=session_b(owner_family=lines))
                self.lacks(out, "s014", "owner-family")
                self.others_hold(out, "s014")

    def test_s006_a_pad_line_with_no_time_or_with_the_cause_page_cuts_nothing(self) -> None:
        # Wrong if: any pad line with on=0 cuts a leg, or the cause page does with a number, or a line at=none does.
        for end in (
            "pad on=0 cause=escape trial=0 at=none",
            "pad on=0 cause=trial trial=1 at=none",
            "pad on=0 cause=page trial=0 at=14210.6",
            "pad on=1 cause=key trial=0 at=14210.6",
        ):
            with self.subTest(line=end):
                lines = [PAD_ON, *hand_leg(), end]
                self.form(self.both(b=session_b(owner_family=lines)), "s014", "holds")

    def test_s006_a_cut_leg_is_not_in_the_uploads_or_the_frame_rule_of_the_leg_taken(self) -> None:
        # Wrong if: the frames of the first run of pad-far (slow, and with writes) count beside those of the second.
        cut = leg_b("pad-far", [100] * 50, sheet="full", hand=1, secs=30, plates=1, uploads=3)
        whole = leg_b("pad-far", [16] * 45 + [19] * 5, sheet="full", hand=1, secs=30, p_from=0.697, p_to=5.25, plates=60000)
        lines = [PAD_ON, *cut, "pad on=0 cause=escape trial=0 at=14210.6", PAD_ON, *whole, "pad on=0 cause=page trial=0 at=none"]
        out = self.both(b=session_b(pad_far=lines))
        self.numbers_are(self.form(out, "s001", "holds"), pad_far_median_ms=16, pad_far_frames=50, pad_far_plates_min=60000)
        self.numbers_are(self.form(out, "s009", "holds"), upload_frames=0)

    def test_s006_a_leg_of_5a_with_a_cut_line_is_cut_short_as_well(self) -> None:
        # Wrong if: the rule of a leg cut short is kept for the legs of 5b: it is for every leg.
        parts = session()
        parts["owner-far"] = parts["owner-far"] + ["pad on=0 cause=escape trial=0 at=100.5"]
        self.lacks(self.both(parts), "s001", "owner-far")

    def test_s006_of_a_leg_of_owner_named_run_again_the_choices_read_are_the_last_whole_leg_s_alone(self) -> None:
        # Wrong if: forty choices are read, or the first run's right ones are read.
        poor = named_leg(rows=named_rows(right=0))
        good_run = named_leg(rows=named_rows(right=1))
        lines = [PAD_ON, *poor, "pad on=0 cause=focus trial=0 at=300.5", PAD_ON, *good_run, "pad on=0 cause=page trial=0 at=none"]
        s13 = self.form(self.both(b=session_b(owner_named=lines)), "s013", "holds")
        self.numbers_are(s13, owner_named_choices=20, owner_named_right=20)
        lines = [PAD_ON, *good_run, "pad on=0 cause=page trial=0 at=none", PAD_ON, *poor, "pad on=0 cause=escape trial=0 at=300.5"]
        s13 = self.form(self.both(b=session_b(owner_named=lines)), "s013", "holds")
        self.numbers_are(s13, owner_named_right=20)


class Statement1Widened(Reckoned):
    def test_s006_s001_the_numbers_of_the_two_legs_of_5b_are_the_lines_of_those_legs(self) -> None:
        # Wrong if: a number of events-60k or pad-far is worked over the wrong legs, or the far frames are not those under read_low.
        s1 = self.form(self.both(), "s001", "holds")
        self.numbers_are(s1, events_60k_median_ms=16, events_60k_p95_ms=18, events_60k_p99_ms=18, events_60k_over_20_share=0,
                         events_60k_over_42_frames=0, events_60k_longest_ms=18, events_60k_frames=100, events_60k_plates_min=8000,
                         events_60k_chars_max=0, events_60k_far_frames=50, events_60k_far_plates_min=60000)  # fmt: skip
        self.numbers_are(s1, pad_far_median_ms=16, pad_far_p95_ms=19, pad_far_p99_ms=19, pad_far_over_20_share=0,
                         pad_far_longest_ms=19, pad_far_frames=50, pad_far_plates_min=60000, stutter_pad_far=0, stutter_far=0,
                         sessions=2)  # fmt: skip
        self.assertEqual(NAMES["s001"], set(s1))

    def test_s006_s001_each_of_the_two_legs_of_5b_meets_the_frame_rule_or_it_fails(self) -> None:
        # Wrong if: a leg of 5b is left out of the rule, as 5a's owner-far could be.
        for name, extra in (("events-60k", dict(p=[0.697] * 50 + [12] * 50, plates=[60000] * 50 + [8000] * 50)), ("pad-far", dict(hand=1, plates=60000))):
            key = name.replace("-", "_")
            with self.subTest(leg=name):
                lines = leg_b(name, [18] * 100, sheet="full", **extra)
                lines = [PAD_ON, *lines, "pad on=0 cause=page trial=0 at=none"] if name == "pad-far" else lines
                s1 = self.form(self.both(b=session_b(**{key: lines})), "s001", "fails")
                self.numbers_are(s1, **{f"{key}_median_ms": 18})

    def test_s006_s001_the_far_frames_of_the_pinch_by_events_hold_all_60000_plates(self) -> None:
        # Wrong if: events-60k's plates are judged over every frame, or the bound is at most and not under, or no far frame passes.
        cases = [
            ([0.697] * 49 + [5.2499] + [12] * 50, [60000] * 49 + [59999] + [8000] * 50, "fails", 50, 59999),
            ([0.697] * 49 + [5.25] + [12] * 50, [60000] * 49 + [100] + [8000] * 50, "holds", 49, 60000),
            ([12] * 100, [8000] * 100, "fails", 0, 0),
        ]
        for p, plates, verdict, frames, least in cases:
            with self.subTest(frames=frames, least=least):
                lines = leg_b("events-60k", [16] * 100, sheet="full", p=p, plates=plates)
                s1 = self.form(self.both(b=session_b(events_60k=lines)), "s001", verdict)
                self.numbers_are(s1, events_60k_far_frames=frames, events_60k_far_plates_min=least)

    def test_s006_s001_the_plates_of_the_pad_leg_are_in_no_rule(self) -> None:
        # Wrong if: pad-far is held to 60,000 plates as far-60k is.
        lines = leg_b("pad-far", [16] * 50, sheet="full", hand=1, plates=100)
        s1 = self.form(self.both(b=session_b(pad_far=[PAD_ON, *lines, "pad on=0 cause=page trial=0 at=none"])), "s001", "holds")
        self.numbers_are(s1, pad_far_plates_min=100)

    def test_s006_s001_a_stutter_of_the_pad_fails_it_whichever_answer_it_is(self) -> None:
        # Wrong if: one of the two answers is not read, or read the wrong way up.
        out = self.both(b=session_b(stutter_pad_far=["answer name=stutter_pad_far value=1"]))
        self.numbers_are(self.form(out, "s001", "fails"), stutter_pad_far=1, stutter_far=0)
        self.others_hold(out, "s001")
        out = self.both(a=session(stutter_far=["answer name=stutter_far value=1"]))
        self.numbers_are(self.form(out, "s001", "fails"), stutter_far=1, stutter_pad_far=0)

    def test_s006_s001_each_part_of_5b_is_named_in_the_order_the_statement_lists_them(self) -> None:
        # Wrong if: a missing part passes, or another is named, or a part of 5b is named before one of 5a.
        cases = [
            ("events-60k", dict(events_60k=None)),
            ("pad-far", dict(pad_far=None)),
            ("stutter_pad_far", dict(stutter_pad_far=None)),
            ("events-60k", dict(events_60k=None, pad_far=None, stutter_pad_far=None)),
            ("pad-far", dict(pad_far=None, stutter_pad_far=None)),
            ("events-60k", dict(events_60k=leg("events-60k", [], sheet="full"))),
        ]
        for part, change in cases:
            with self.subTest(part=part, dropped=sorted(change)):
                out = self.both(b=session_b(**change))
                self.lacks(out, "s001", part)
                self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s001 no result ")]), out.stdout)
        out = self.both(a=session(far_60k=None), b=session_b(events_60k=None))
        self.lacks(out, "s001", "far-60k")


class Statement2Widened(Reckoned):
    def test_s006_s002_the_numbers_of_pad_most_are_the_lines_of_that_leg(self) -> None:
        # Wrong if: pad-most's numbers are owner-most's, or its cover lines are not read.
        s2 = self.form(self.both(), "s002", "holds")
        self.numbers_are(s2, pad_most_median_ms=16, pad_most_p95_ms=17, pad_most_p99_ms=17, pad_most_longest_ms=17,
                         pad_most_frames=30, pad_most_plates_min=60000, pad_most_chars_max=8300, pad_most_tiles_need_max=4100,
                         pad_most_chars_need_max=9100, owner_most_tiles_need_max=4000, owner_most_chars_need_max=9000,
                         owner_most_chars_max=8200, cover_missing=0, stutter_most=0, stutter_pad_most=0, sessions=2)  # fmt: skip

    def test_s006_s002_pad_most_is_in_the_rule_by_its_frames_its_cover_lines_and_its_answer(self) -> None:
        # Wrong if: pad-most is left out of any of the three conditions, or the missing of its cover line is not in the sum.
        slow = leg_b("pad-most", [18] * 30, sheet="full", hand=1, secs=30, plates=60000, chars=8300) + [cover("1500.2", 4100, 9100)]
        s2 = self.form(self.both(b=session_b(pad_most=[PAD_ON, *slow, "pad on=0 cause=page trial=0 at=none"])), "s002", "fails")
        self.numbers_are(s2, pad_most_median_ms=18)
        for kind in ("tiles", "chars", "squares", "stitches"):
            with self.subTest(missing=kind):
                lines = leg_b("pad-most", [16] * 30, sheet="full", hand=1, secs=30, plates=60000, chars=8300) + [
                    cover("500.1", 4000, 9000), cover("1500.2", 4100, 9100, {kind: 2})]  # fmt: skip
                s2 = self.form(self.both(b=session_b(pad_most=[PAD_ON, *lines, "pad on=0 cause=page trial=0 at=none"])), "s002", "fails")
                self.assertEqual(2, s2["cover_missing"])
        out = self.both(b=session_b(stutter_pad_most=["answer name=stutter_pad_most value=1"]))
        self.numbers_are(self.form(out, "s002", "fails"), stutter_pad_most=1, stutter_most=0)
        self.others_hold(out, "s002")

    def test_s006_s002_the_note_keeps_its_words_and_the_two_sessions_come_first(self) -> None:
        # Wrong if: the sentence of the two sessions takes the place of the note's words.
        note = self.note(self.both(), "s002")
        self.assertTrue(note.startswith("Its parts come from two sessions:"))
        for words in ("what the stage itself touches", "at its centre", "3,708", "7,976", "the most over the trial's slide", "with a margin"):
            self.assertIn(words, note)

    def test_s006_s002_each_part_of_5b_is_named_in_the_order_the_statement_lists_them(self) -> None:
        # Wrong if: pad-most without a cover line is not told as cover, or the answer is named before the leg.
        bare = leg_b("pad-most", [16] * 30, sheet="full", hand=1, secs=30, plates=60000)
        cases = [
            ("pad-most", dict(pad_most=None)),
            ("cover", dict(pad_most=[PAD_ON, *bare, "pad on=0 cause=page trial=0 at=none"])),
            ("stutter_pad_most", dict(stutter_pad_most=None)),
            ("pad-most", dict(pad_most=None, stutter_pad_most=None)),
            ("cover", dict(pad_most=[PAD_ON, *bare, "pad on=0 cause=page trial=0 at=none"], stutter_pad_most=None)),
        ]
        for part, change in cases:
            with self.subTest(part=part, dropped=sorted(change)):
                out = self.both(b=session_b(**change))
                self.lacks(out, "s002", part)
                self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s002 no result ")]), out.stdout)
        out = self.both(a=session(stutter_most=None), b=session_b(pad_most=None))
        self.lacks(out, "s002", "pad-most")
        out = self.both(a=session(owner_most=None), b=session_b(stutter_pad_most=None))
        self.lacks(out, "s002", "owner-most")


class Statement9Widened(Reckoned):
    def lines(self, **fields: object) -> list[str]:
        return [PAD_ON, *leg_b("pad-far", [16] * 20, sheet="full", hand=1, secs=30, plates=60000, **fields), "pad on=0 cause=page trial=0 at=none"]

    def test_s006_s009_a_write_to_the_chip_in_a_leg_of_5b_counts_unless_the_frame_changes_the_selection_or_builds_a_family(self) -> None:
        # Wrong if: a frame with sel=1 or fam=1 counts, or any frame with a write counts for none, or an absent field is not 0.
        cases = [
            ("a write, no sel, no fam", dict(uploads=[0] * 19 + [3]), 1),
            ("a write in a frame that changes the selection", dict(uploads=[0] * 19 + [3], sel=[0] * 19 + [1]), 0),
            ("a write in a frame that builds a family", dict(uploads=[0] * 19 + [3], fam=[0] * 19 + [1]), 0),
            ("a write in the frame before the one that changes the selection", dict(uploads=[0] * 18 + [3, 0], sel=[0] * 19 + [1]), 1),
            ("a frame that changes the selection and writes nothing", dict(sel=[0] * 19 + [1]), 0),
            ("a write in a frame of the first second", dict(warm=dict(uploads=2)), 4),
            ("a write in the first second in a frame that builds a family", dict(warm=dict(uploads=2, fam=1)), 0),
        ]
        for why, fields, count in cases:
            with self.subTest(why=why):
                s9 = self.form(self.both(b=session_b(pad_far=self.lines(**fields))), "s009", "fails" if count else "holds")
                self.assertEqual(count, s9["upload_frames"])

    def test_s006_s009_the_sparing_of_sel_and_fam_is_for_the_legs_of_5a_too(self) -> None:
        # Wrong if: the frames with sel=1 or fam=1 are spared in the legs of 5b alone.
        lines = leg("far-60k", [16] * 100, sheet="full", plates=60000, uploads=[0] * 99 + [2], sel=[0] * 99 + [1])
        s9 = self.form(self.both(a=session(far_60k=lines)), "s009", "holds")
        self.assertEqual(0, s9["upload_frames"])

    def test_s006_s009_a_write_in_each_leg_of_5b_is_counted_in_the_session_of_5b(self) -> None:
        # Wrong if: the reckoning keeps a list of legs and leaves one of 5b's out (the family legs and owner-named among them).
        names = [n for n in good_b() if n in ("events-60k", "pad-far", "pad-most", "owner-named", "owner-family", "family-near", "family-far", "family-max")]
        self.assertEqual(8, len(names), names)
        for name in names:
            with self.subTest(leg=name):
                lines = list(good_b()[name])
                at = next(k for k, x in enumerate(lines) if x.startswith("frame at=") and float(x.split()[1][3:]) >= 1000 and " fam=1" not in x)
                lines[at] = lines[at].replace(" uploads=0 ", " uploads=1 ")
                self.assertIn(" uploads=1 ", lines[at])
                s9 = self.form(self.both(b=session_b(**{name.replace("-", "_"): lines})), "s009", "fails")
                self.assertEqual(1, s9["upload_frames"])

    def test_s006_s009_the_family_frames_of_the_good_session_write_and_are_not_counted(self) -> None:
        # Wrong if: the writes of a lighting (fam=1, uploads=2 in each of the fourteen lightings) are counted.
        b = good_b()
        written = [x for x in b["family-near"] + b["family-far"] + b["family-max"] if x.startswith("frame") and " uploads=2 " in x]
        self.assertEqual(14, len(written))
        self.assertTrue(all(" fam=1" in x for x in written))
        self.assertEqual(0, self.form(self.both(), "s009", "holds")["upload_frames"])


class Power(Reckoned):
    def test_s006_a_session_of_5b_off_mains_power_bars_the_speed_and_the_families_and_no_other(self) -> None:
        # Wrong if: 15 is not barred, 13 or 14 or 9 is, or a session of one round is read for the other's power.
        for line in ("power source=battery low_power=0 low_power_by=foundation", "power source=ac low_power=1 low_power_by=foundation", None):
            with self.subTest(power=line):
                b = good_b()
                b["head"] = [x for x in b["head"] if not x.startswith("power ")]
                if line:
                    b["head"].insert(1, line)
                out = self.both(b=b)
                for name in ("s001", "s002", "s015"):
                    self.assertEqual(["power"], out.missing.get(name), (name, out.stdout))
                self.assertEqual([f"{n}.json" for n in RESULT_FILES if n not in ("s001", "s002", "s015")], out.files)
                for name in ("s003", "s004", "s005", "s009", "s011", "s012", "s013", "s014", "s016"):
                    self.form(out, name, "holds")

    def test_s006_a_session_of_5a_off_mains_power_bars_1_and_2_and_not_15(self) -> None:
        # Wrong if: 15 follows the session of 5a, which it does not draw on.
        parts = good()
        parts["head"] = [x.replace("source=ac", "source=battery") for x in parts["head"]]
        out = self.both(a=parts)
        self.assertEqual(["power"], out.missing.get("s001"))
        self.assertEqual(["power"], out.missing.get("s002"))
        self.assertNotIn("s015", out.missing)
        self.form(out, "s015", "holds")

    def test_s006_power_is_told_before_a_part_that_is_missing_in_5b(self) -> None:
        # Wrong if: a session off mains power and short of a part names the part.
        b = session_b(family_near=None)
        b["head"] = [x.replace("source=ac", "source=battery") for x in b["head"]]
        out = self.both(b=b)
        self.assertEqual(["power"], out.missing.get("s015"), out.stdout)


class NoSession(Reckoned):
    def test_s006_a_log_without_the_session_line_has_no_result_for_the_twelve(self) -> None:
        # Wrong if: a log that is no session's is reckoned all the same, or 13 to 15 are left out of the twelve.
        parts = good_b()
        parts["head"] = parts["head"][1:]
        out = self.go([(STAMP_B, parts)])
        self.assertEqual([], out.files)
        self.assertEqual({name: ["session"] for name in RESULT_FILES}, out.missing, out.stdout)


class Notes(Reckoned):
    def test_s006_s004_the_note_says_where_no_context_was_lost(self) -> None:
        # Wrong if: the sentence is missing where lost=0, or stands where lost=1, or it changes a number or the verdict.
        for lost, restored in ((0, 0), (1, 1)):
            with self.subTest(lost=lost):
                context = "context " + f"lost={lost} restored={restored} renewed=0 renewed_ok=1 pixel_ok=1 lock_screen=0 no_context=0"
                out = self.reckon(session(context=[context]))
                s4 = self.form(out, "s004", "holds")
                self.numbers_are(s4, context_lost=lost, context_restored=restored)
                note = self.note(out, "s004")
                if lost:
                    self.assertNotIn("No context was lost in the session", note)
                    self.assertNotIn("forced loss", note)
                else:
                    self.assertIn("No context was lost in the session", note)
                    self.assertIn("forced loss", note)

    def test_s006_s004_the_sentence_of_a_context_not_lost_leaves_the_other_notes_as_they_were(self) -> None:
        # Wrong if: the sentence takes the place of the squares-alone words or of a section of file 08.
        out = self.reckon(session(context=["context lost=0 restored=0 renewed=1 renewed_ok=1 pixel_ok=1 lock_screen=0 no_context=0"]))
        self.form(out, "s004", "fails")
        note = self.note(out, "s004")
        self.assertIn("section 7", note)
        self.assertIn("No context was lost in the session", note)
        self.assertNotIn("section 6", note)

    def test_s006_s012_the_note_says_the_height_the_atlas_was_drawn_at_from_its_line(self) -> None:
        # Wrong if: the height of the note is a constant of 0.92, or is read from another line.
        for height, words, not_words in ((0.8, "0.8 units", "0.92 units"), (0.92, "0.92 units", "0.8 units")):
            with self.subTest(height=height):
                atlas = [fields("atlas", {**ATLAS, "height": height, "cell": 92, "glyph_px": 76.8})]
                out = self.reckon(session(atlas=atlas))
                note = self.note(out, "s012")
                self.assertIn(words, note)
                self.assertNotIn(not_words, note)
                self.assertIn("quad", note)


if __name__ == "__main__":
    unittest.main()
