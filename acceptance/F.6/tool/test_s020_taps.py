"""Statement 20 of unit F.6 (slow): a tap is asked for exactly where the rule of its form says, and only a run with the pad
calls the system to make one.

It reads the scripted run that statement 17's test makes (`f6_scripted.seventeen()`: one run, made once for both, which
ends with status 0 and never 87, as statement 17's test holds). Each claim of the plan's statement 20 is a test of its own,
and the readings that make them are in `f6_taps.py`, pure functions of the log's lines. No claim depends on the frame a
played step fell in, beyond those that the plan says hold for frames under 40 ms (a form 2's `soft`, which needs the two
batches to fall in different frames, is asked of one passing and the rest worked out from each line's own fields).

Nothing here starts anything but the scripted run, under `F6_CURSOR_TRAP=1`; the AppKit call that makes a tap is read in the
source and never run.
"""

from __future__ import annotations

import re
import unittest

import f6_taps as T
from f6_scripted import COMMENTS, legs_of, pad_lines, seventeen, sources, word

OWN_HOME = "src/pad/tap.rs"
IN_TAP_RS = ("NSHapticFeedbackManager", "performFeedbackPattern_performanceTime", "ends_at_tap", "breaks")
IN_TAP_RS_ALONE = (
    "NSHapticFeedbackManager",
    "NSHapticFeedbackPerformer",
    "NSHapticFeedbackPattern",
    "NSHapticFeedbackPerformanceTime",
    "defaultPerformer",
    "performFeedbackPattern_performanceTime",
    "performFeedbackPattern",
)
NAMED_NOWHERE = (
    "MultitouchSupport",
    "MTActuatorCreateFromDeviceID",
    "MTActuatorOpen",
    "MTActuatorActuate",
    "MTActuatorClose",
    "CGSActuateDeviceWithPattern",
    "dlopen",
    "dlsym",
)


def log() -> list[T.Line]:
    return seventeen().log()


def written() -> list[T.Line]:
    """The log as written: what is said of the run as a whole is held on it, the withdrawn tries counted in."""
    return seventeen().raw_log()


def leg(name: str) -> list[T.Line]:
    """The last standing of a leg of 5c, from its `leg` line to the next."""
    segments = legs_of(log()).get(name)
    assert segments, f"the log has no leg {name}"
    return segments[-1]


def owner() -> list[T.Line]:
    part = leg("owner-taps")
    assert T.passings(part), "no `pass` line in owner-taps: the leg's taps were never asked for"
    return part


class Rule(unittest.TestCase):
    def test_s020_each_pass_line_says_what_the_rule_gives_from_its_own_fields(self) -> None:
        # Wrong if: a verdict is not the first case that applies: form 0 off, form 3 under gap_ms gap, a tap already asked for in
        # the frame, form 2 with stood under slow_ms soft, else main; or `seq` is a number where no tap was asked for.
        self.assertEqual([], T.rule_problems(owner()))

    def test_s020_the_tiles_named_with_a_tap_follow_the_rule_of_form_1(self) -> None:
        # Wrong if: named-taps asks for taps by another rule than its form's, or has no passing, or is not in form 1.
        part = leg("named-taps")
        self.assertGreaterEqual(len(T.passings(part)), 2, "named-taps: a passing for each of its two named tiles")
        self.assertEqual([], T.rule_problems(part))
        self.assertEqual({"1"}, {f["form"] for f in T.passings(part)})

    def test_s020_no_two_taps_of_the_leg_share_a_frame_and_each_form_shows_its_own_case(self) -> None:
        # Wrong if: two lines with a number for `seq` carry one frame, or form 1 has no why=frame, form 2 no soft, form 3 no gap.
        self.assertEqual([], T.frame_problems(owner()))


class PlayedPath(unittest.TestCase):
    def test_s020_the_fields_are_what_the_played_path_makes_them(self) -> None:
        # Wrong if: a down has a `stood`, the passings to A1, A2, A3 or the move back from paper are not 300 ms (within 50) after
        # the change before, a batch's second and later are not under 10 ms, or `since_tap` is not the gap to the last tap.
        self.assertEqual([], T.path_problems(owner()))

    def test_s020_the_first_since_tap_is_none_and_the_later_ones_are_the_gap_between_touch_ats(self) -> None:
        # Wrong if: `since_tap` is worked from `at` (the leg's time) or from a frame's clock, or not `none` before the first tap.
        part = owner()
        first = next(f for f in T.passings(part) if T.number(f.get("seq")) is not None)
        before = [f for f in T.passings(part)[: T.passings(part).index(first)]]
        self.assertEqual({"none"}, {f["since_tap"] for f in before + [first]}, "none until the leg's first tap, that one included")
        later = [f for f in T.passings(part) if f is not first and f not in before]
        self.assertTrue([f for f in later if f["since_tap"] != "none"], "a later passing has a `since_tap` that is a number")

    def test_s020_the_four_touches_of_the_forms_and_the_touch_on_mid_were_played(self) -> None:
        # Wrong if: a form's touch is missing, so that a claim above holds of nothing: five touches of 11, 11, 11, 12 and 3 passings.
        sizes = [len(g) for g in T.groups(owner())]
        self.assertGreaterEqual(len(sizes), 5, sizes)
        self.assertEqual([11, 11, 11, 12], sizes[:4])
        self.assertEqual(3, sizes[-1], "a `down` and two `move`s on the sheet `mid`")
        self.assertEqual({"mid"}, {f["sheet"] for f in T.groups(owner())[-1]})


class Selection(unittest.TestCase):
    def test_s020_each_pass_stands_directly_after_the_select_of_its_change_and_no_other_select_is_followed_by_one(self) -> None:
        # Wrong if: a `pass` stands without its `select`, a tile `select` has no `pass`, the cancel, the page's clearing or the
        # move onto paper writes a `pass`, or a `down` onto the selected tile (no `select`) does.
        for name in ("owner-taps", "named-taps"):
            with self.subTest(leg=name):
                self.assertEqual([], T.select_problems(owner() if name == "owner-taps" else leg(name)))

    def test_s020_the_played_cancel_the_clearing_at_c_and_the_move_onto_paper_each_wrote_a_select_and_no_pass(self) -> None:
        # Wrong if: the path never played them (the claim above would then hold of nothing).
        part = owner()
        selects = [f for k, f in part if k == "select"]
        self.assertTrue([f for f in selects if f.get("by") == "cancel" and f.get("what") == "tile"], "a played cancel")
        self.assertTrue([f for f in selects if f.get("by") == "script" and f.get("what") == "none"], "the clearing at C")
        self.assertTrue([f for f in selects if f.get("by") == "move" and f.get("what") == "none"], "a move onto paper")
        back = [f for f in T.passings(part) if f.get("from") == "none" and f.get("by") == "move"]
        self.assertTrue(back, "the move back from paper onto a tile writes a `pass` with from=none")


class Stops(unittest.TestCase):
    def test_s020_the_first_pinch_to_each_bound_and_the_first_slide_onto_the_edge_write_one_stop_each_with_a_tap(self) -> None:
        # Wrong if: a kind of stop is missing or written twice (the pinches and slides that follow write none), or a stop has no tap.
        self.assertEqual([], T.stop_problems(owner()))


class TapLines(unittest.TestCase):
    def test_s020_every_seq_named_has_its_tap_line_of_the_cause_and_the_pattern_of_the_verdict(self) -> None:
        # Wrong if: a `seq` has no `tap` line, a `pass` has a cause but tile, a `stop` one but stop, or a pattern is not the
        # `main` of the last `taps` line before the naming line (the `soft` of it where the verdict is soft).
        for name in ("owner-taps", "named-taps"):
            with self.subTest(leg=name):
                self.assertEqual([], T.tap_problems(log(), owner() if name == "owner-taps" else leg(name), written()))

    def test_s020_the_seq_of_the_tap_lines_run_from_1_with_none_missing(self) -> None:
        # Wrong if: an ask was lost unseen (a gap in the `seq` of the whole log), or the numbers start elsewhere.
        seqs = sorted(int(f["seq"]) for k, f in written() if k == "tap")
        self.assertTrue(seqs, "no `tap` line in the log")
        self.assertEqual(list(range(1, len(seqs) + 1)), seqs)

    def test_s020_the_ring_legs_have_no_tap_line_and_every_choice_of_theirs_has_taps_0(self) -> None:
        # Wrong if: a ring leg asked for a tap, or a choice of theirs says taps other than 0.
        for name in ("named-rings-1", "named-rings-2"):
            part = leg(name)
            with self.subTest(leg=name):
                self.assertEqual([], [f for k, f in part if k == "tap"])
                choices = [f for k, f in part if k == "choice"]
                self.assertTrue(choices, f"{name} has no choice")
                self.assertEqual({"0"}, {f.get("taps") for f in choices})

    def test_s020_every_tap_line_of_the_log_and_of_pad_jsonl_says_made_0_and_no_pad(self) -> None:
        # Wrong if: a scripted run made a tap, or says it did, in the log or in the pad's own log.
        lines = pad_lines(seventeen().folder())
        self.assertTrue([x for x in lines if x.get("kind") == "tap"], "pad.jsonl has `tap` lines")
        self.assertEqual([], T.never_made(written(), lines))


class Source(unittest.TestCase):
    def test_s020_tap_rs_holds_the_haptic_call_and_the_guard_that_ends_a_run_without_the_pad(self) -> None:
        # Wrong if: the one home of the call is not there, or does not hold the manager, the one method, the guard `ends_at_tap` or
        # `breaks` (decision 13: the pure function is what the call's path asks, so that the pure tests try the rule that runs).
        found = sources(seventeen().tree())
        self.assertIn(OWN_HOME, found, "src/pad/tap.rs is the one home of the call that makes a tap")
        for name in IN_TAP_RS:
            self.assertTrue(word(name).search(found[OWN_HOME]), f"{name} is not in tap.rs")

    def test_s020_no_other_file_holds_a_name_of_the_haptic_call(self) -> None:
        # Wrong if: a name of the plan's list stands in the source or the page outside src/pad/tap.rs.
        found = sources(seventeen().tree())
        for name in IN_TAP_RS_ALONE:
            elsewhere = [p for p, text in found.items() if p != OWN_HOME and word(name).search(text)]
            self.assertEqual([], elsewhere, f"{name} is named outside tap.rs")

    def test_s020_no_other_way_to_make_a_tap_stands_anywhere(self) -> None:
        # Wrong if: a private framework's call, a loader of symbols or an actuator's name stands in the source or the page.
        found = sources(seventeen().tree())
        for name in NAMED_NOWHERE:
            self.assertEqual([], [p for p, text in found.items() if word(name).search(text)], f"{name} stands in the source")


class PureTests(unittest.TestCase):
    def test_s020_the_pure_tests_of_the_taps_decision_pass_and_try_the_run_without_the_pad_the_rate_and_the_breaker(self) -> None:
        # Wrong if: tests/logic.rs does not try the plan's cases of `decide` (the reasons no_pad, breaker and rate as quoted
        # words, 7.9 ms and 8 ms, Make and Count) and `ends_at_tap` with false and true, or the pure tests (run once, for statement 17) do not pass.
        done = seventeen().logic()
        self.assertEqual(0, done.returncode, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"test result: ok\. [1-9]\d* passed; 0 failed")
        path = seventeen().tree() / "harness" / "F.6" / "app" / "tests" / "logic.rs"
        self.assertTrue(path.is_file(), "tests/logic.rs")
        text = COMMENTS.sub("", path.read_text(errors="replace"))
        for name in ("decide", "ends_at_tap"):
            self.assertTrue(word(name).search(text), f"tests/logic.rs does not try {name}")
        # The plan's section 5 names the cases: a run without the pad, a call after the breaker and a call 7.9 ms after the last
        # made, each counted with its reason, a call 8 ms after, made, and `ends_at_tap` with both values. A word standing in a
        # name (`enumerate`) is no test of the floor, so the reasons are looked for as the quoted words of `Decision::Count`.
        for reason in ("no_pad", "breaker", "rate"):
            self.assertRegex(text, r'"' + reason + r'"', f"tests/logic.rs does not expect the reason {reason} of a count")
        self.assertRegex(text, r"Decision::Count", "tests/logic.rs does not expect a count")
        self.assertRegex(text, r"Decision::Make", "tests/logic.rs does not expect a made tap")
        self.assertRegex(text, r"(?<![0-9.])7(\.9)?(?![0-9.])|(?<![0-9])7_?900(?![0-9])", "tests/logic.rs does not try a call just under 8 ms (7.9) after the last made")
        self.assertRegex(text, r"(?<![0-9.])8(\.0+)?(?![0-9.])|FLOOR_MS", "tests/logic.rs does not try a call 8 ms after the last made")
        for value in ("false", "true"):
            self.assertRegex(text, r"ends_at_tap\(\s*" + value + r"\s*\)", f"tests/logic.rs does not try ends_at_tap({value})")

    def test_s020_the_pure_tests_try_that_the_first_call_made_in_a_start_never_breaks_and_a_later_one_over_50_ms_does(self) -> None:
        # Wrong if: tests/logic.rs does not try `breaks` with a first call of over 50,000 microseconds (200,000 in the lead's
        # decision 13), a later one of over 50,000 (50,001) and a later one of exactly 50,000 (false), so that a first call that sets the breaker, a
        # breaker that never sets, or a `>=` in place of the `>`, would pass unseen. The cases pass or fail with the run of the pure tests, held by the test above.
        path = seventeen().tree() / "harness" / "F.6" / "app" / "tests" / "logic.rs"
        self.assertTrue(path.is_file(), "tests/logic.rs")
        text = COMMENTS.sub("", path.read_text(errors="replace"))
        self.assertEqual([], T.breaks_tried(text))


if __name__ == "__main__":
    unittest.main()
