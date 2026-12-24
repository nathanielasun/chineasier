"""Statement 19 for round six, decisions Z3, Z4, Z5 and Z7: the numbers beside statements 15 and 16, the pressures of
statement 3, the results folder that holds one run, and the sheet's section on the two sittings. (Z1 is `test_reckon_palm.py`,
Z2 the class `Sleep` of `test_reckon_slide.py`.) The form is harness/F.1/SESSION.md.

Every session is made up in `f1.py`; a comment on each test names the wrong reckoning that it catches. Nothing here is a line,
a point or a figure of the owner's sittings.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from f1 import RECKON, Log, ReckonCase
from test_page import SHEET, plain
from test_reckon_force import block_log, doc_log

import test_reckon_capture as capture


def holds_only(log: Log) -> Log:
    """The log with no write-mode window of its own, so that a `write_mode_began` and a `write_mode_ended` that a test puts
    are the only holds (the part 0 events that `f1.Log` puts round every start are no hold of a part)."""
    log.windows = False
    return log


def asked(log: Log, rx: float, part: int, name: str = "s016_flash_move") -> None:
    log.put("question", rx, part=part, name=name, text="While the pad was held, before this question appeared, did you see the pointer?")


class Statement16Numbers(ReckonCase):
    """Z3: `K_reparked_ms` from the two events, `K_frame_readings`, `K_frame_gap_max_ms`, `keys_after_full_out`,
    `questions_while_held`. None is in the rule."""

    KINDS = capture.Statement16.KINDS

    def test_s019_z3_reparked_is_counted_from_the_window_change_to_the_first_reparked_event_of_the_tag(self) -> None:
        # `resize`: the change at rx 10000 and a first `reparked` at 10036 (a second at 10100 is not the first); `full_out`:
        # the change at 20000 and the repark at 20008; `move`: a change and no `reparked`; `full_in`: neither. The readings at
        # frames of `resize` have one within 1 of the middle at 10250, which the number of round five counted from (250 from
        # the first reading at 10000). Wrong reckoning caught: counting from the first reading at a frame, the second
        # `reparked` event, or the `reparked` of another tag; and 0 or an error where the tag has none (-1).
        log = capture.Statement16.with_frames(
            "resize", [(10000, (900, 300)), (10100, (700, 300)), (10250, (500.3, 300.4)), (10300, (800, 300))]
        )
        log.put("event", 10000, part=16, tag="resize", name="window_changed", change="resize")
        log.put("event", 10036, part=16, tag="resize", name="reparked", why="moved", cx=500, cy=300)
        log.put("event", 10100, part=16, tag="resize", name="reparked", why="moved", cx=500, cy=300)
        log.put("event", 20000, part=16, tag="full_out", name="window_changed", change="full_out")
        log.put("event", 20008, part=16, tag="full_out", name="reparked", why="moved", cx=500, cy=300)
        log.put("event", 30000, part=16, tag="move", name="window_changed", change="move")
        out = self.reckon(log)
        self.check(
            out, 16, "holds", [f"{k}_reparked_ms" for k in self.KINDS],
            {"resize_reparked_ms": 36, "full_out_reparked_ms": 8, "move_reparked_ms": -1, "full_in_reparked_ms": -1},
        )

    def test_s019_z3_the_frame_readings_and_their_greatest_gap(self) -> None:
        # `full_in` has five readings at frames, at rx 10000, 10033, 10066, 10666 and 10700 (a pause of 600 ms between the
        # third and the fourth, as across a change of full screen); a reading of the tag with no `per_frame` at 10300 and
        # one of another tag at a frame at 10400 stand in the pause and are not of the number. `resize` has one reading at a
        # frame (a gap of nothing: 0); `move` has none (0 and 0). Wrong reckoning caught: counting the readings without
        # `per_frame` 1 or of other tags (the gap would be 366), a gap taken from the first reading to the last (700), a
        # gap of nothing that is not 0.
        log = capture.Statement16.session()
        for rx in (10000, 10033, 10066, 10666, 10700):
            log.put("pointer", rx, part=16, tag="full_in", x=500, y=300, cx=500, cy=300, per_frame=1)
        log.put("pointer", 10300, part=16, tag="full_in", x=500, y=300, cx=500, cy=300, per_frame=0)
        log.put("pointer", 10400, part=16, tag="full_out", x=500, y=300, cx=500, cy=300, per_frame=1)
        log.put("pointer", 10500, part=16, tag="resize", x=500, y=300, cx=500, cy=300, per_frame=1)
        out = self.reckon(log)
        self.check(
            out, 16, "holds", [f"{k}_{n}" for k in self.KINDS for n in ("frame_readings", "frame_gap_max_ms")],
            {
                "full_in_frame_readings": 5, "full_in_frame_gap_max_ms": 600, "resize_frame_readings": 1,
                "resize_frame_gap_max_ms": 0, "full_out_frame_readings": 1, "move_frame_readings": 0,
                "move_frame_gap_max_ms": 0,
            },
        )

    def test_s019_z3_a_session_with_no_frame_reading_and_no_event_holds_all_the_same(self) -> None:
        # Outside the rules: the plain session has none of the new figures' lines, and its verdict is the rule's.
        out = self.reckon(capture.Statement16.session())
        self.check(
            out, 16, "holds",
            [f"{k}_{n}" for k in self.KINDS for n in ("frame_readings", "frame_gap_max_ms", "reparked_ms")]
            + ["keys_after_full_out", "questions_while_held"],
            {"move_frame_readings": 0, "move_reparked_ms": -1, "keys_after_full_out": 0, "questions_while_held": 0},
        )

    def test_s019_z3_the_keys_after_the_exit_are_counted_whether_the_page_heard_them_or_not(self) -> None:
        # The exit is the first `window_changed` of change `full_out` at rx 30000. After it, five key-downs with `repeat` 0
        # (Y, N, Z, A and D, of which only Y and D are heard in time), and an auto-repeat at 30900. Before it, one at
        # 29000. `keys_after_full_out` is 5 and `keys_unheard_after_full_out` 3: N, Z (heard at 301 ms) and A (the page
        # heard another key). Wrong reckoning caught: counting the repeat or the key before the exit (7 and 6), or the heard
        # keys alone (2).
        log = capture.Statement16.session()
        log.put("event", 30000, part=16, tag="full_out", name="window_changed", change="full_out")

        def native(rx: float, code: str, repeat: int = 0) -> None:
            log.put("nativekey", rx, rx - 2, part=16, code=code, repeat=repeat, shift=0, first_responder="WryWebView")

        def heard(rx: float, code: str) -> None:
            log.put("pagekey", rx, part=16, code=code, down=1, page_t=rx - 1)

        native(29000, "KeyQ")
        native(30200, "KeyY")
        heard(30250, "KeyY")
        native(30400, "KeyN")
        native(30500, "KeyZ")
        heard(30801, "KeyZ")
        native(30600, "KeyA")
        heard(30650, "KeyB")
        native(30700, "KeyD")
        heard(31000, "KeyD")
        native(30900, "KeyE", repeat=1)
        out = self.reckon(log)
        self.check(
            out, 16, "holds", ["keys_after_full_out", "keys_unheard_after_full_out"],
            {"keys_after_full_out": 5, "keys_unheard_after_full_out": 3},
        )

    def test_s019_z3_a_question_is_counted_inside_a_hold_and_not_before_it_or_after_its_end(self) -> None:
        # The first hold of part 16 is from rx 500 to 8000 (an asked end), with questions at 2000 and 5000 inside it, one at
        # 100 before it and one at 9000 after its end. The second hold begins at 9500 and is ended by the idle minute at
        # 9800 (`asked` 0): its question at 9600 is asked inside it, and its answer would come after the end: the question
        # counts. A question of part 15 inside the first hold is not part 16's. 3 in all. Wrong reckoning caught: every
        # question of the part (5), or only those whose end is asked for (2), or those that stand in the part 0 windows.
        log = holds_only(capture.Statement16.session())
        log.hold(500, part=16)
        log.release(8000, part=16)
        log.hold(9500, part=16)
        log.release(9800, part=16, asked=0, cause="idle")
        for rx in (100, 2000, 5000, 9000, 9600):
            asked(log, rx, 16)
        asked(log, 3000, 15, "s015_seen")
        out = self.reckon(log)
        self.check(out, 16, "holds", ["questions_while_held"], {"questions_while_held": 3, "unasked_ends": 1})

    def test_s019_z3_no_question_in_any_hold_still_holds_with_the_number_nought(self) -> None:
        # A verdict does not turn on it: a question asked while no hold was on is not counted, and the rule is as before.
        log = holds_only(capture.Statement16.session())
        log.hold(500, part=16)
        log.release(900, part=16)
        asked(log, 5000, 16)
        out = self.reckon(log)
        self.check(out, 16, "holds", ["questions_while_held"], {"questions_while_held": 0})


class Statement15Numbers(ReckonCase):
    """Z3: `pointer_readings` and `questions_while_held` of part 15, outside its rule."""

    @staticmethod
    def held(begin_hold: int = 500) -> Log:
        """Part 15 as `capture.Statement15.session` has it (marks `begin` at rx 1000 and `end` at 601000, four readings of
        the pointer, an asked end at 601000) with a `write_mode_began` of the part at `begin_hold`, and no hold of its own
        besides."""
        log = holds_only(capture.Statement15.session())
        log.hold(begin_hold, part=15)
        return log

    def test_s019_z3_a_question_inside_the_hold_is_counted_and_one_after_its_end_is_not(self) -> None:
        # The hold is from rx 500 to its asked end at 601000. Questions at 200 (before), 600500 (inside) and 650000 (after
        # the end). Wrong reckoning caught: counting every question of the part (3).
        log = self.held()
        for rx in (200, 600500, 650000):
            asked(log, rx, 15, "s015_seen")
        out = self.reckon(log)
        self.check(out, 15, "holds", ["questions_while_held", "pointer_readings"], {"questions_while_held": 1})

    def test_s019_z3_a_question_that_the_idle_end_overtakes_is_counted_and_costs_the_rule_nothing(self) -> None:
        # X5: the page asks after the `end` mark with the pad held, and a slow owner is ended by the idle minute. The
        # hold has no asked end: the question is at 601500 and the end, `asked` 0, at 661000, after the `end` mark. The
        # question is inside the hold, the answer (no line) would have come after it. Wrong reckoning caught: counting a
        # question only where an asked end or an answer follows (0), or failing the rule on the idle end (X5).
        log = self.held()
        log.rows = [row for row in log.rows if not (row["kind"] == "event" and row.get("name") == "write_mode_ended")]
        asked(log, 601500, 15, "s015_seen")
        log.release(661000, part=15, asked=0, cause="idle")
        out = self.reckon(log)
        self.check(
            out, 15, "holds", ["questions_while_held", "ends_after_end_mark"],
            {"questions_while_held": 1, "ends_after_end_mark": 1, "unasked_ends": 0},
        )

    def test_s019_z3_the_readings_between_the_marks_are_counted(self) -> None:
        # The session has four readings between its marks (rx 101000 to 401000). One at 500 is before `begin` (rx 1000), one at
        # 700000 after `end` (rx 601000), and one of part 16 at 300000 is of another part. Wrong reckoning caught: counting
        # the readings of the whole part (6) or of every part (7).
        log = self.held()
        log.put("pointer", 500, part=15, tag="loop", x=500, y=300, held=1)
        log.put("pointer", 700000, part=15, tag="loop", x=500, y=300, held=1)
        log.put("pointer", 300000, part=16, tag="move", x=500, y=300, cx=500, cy=300)
        out = self.reckon(log)
        self.check(out, 15, "holds", ["pointer_readings"], {"pointer_readings": 4})

    def test_s019_z3_with_no_reading_and_no_question_the_numbers_are_nought_and_the_verdict_is_the_rules(self) -> None:
        # Outside the rule: the part holds as it did with none of the new figures' lines (round five's reckoning gave the
        # same verdict on a session with no reading at all). Wrong reckoning caught: a failure by a count of nothing.
        log = self.held()
        log.rows = [row for row in log.rows if row["kind"] != "pointer"]
        out = self.reckon(log)
        self.check(
            out, 15, "holds", ["pointer_readings", "questions_while_held"],
            {"pointer_readings": 0, "questions_while_held": 0},
        )


class Statement3Numbers(ReckonCase):
    """Z4: `pressed_share_click` is gone, `click_strokes` counts the strokes that clicked."""

    def test_s019_z4_the_strokes_of_part_3_that_have_a_click_are_counted_once_each(self) -> None:
        # Three clicked strokes of part 3 (stage 1) of `doc_log`, and: a second stage 1 line for the first of them (still one
        # stroke), a stroke whose only line has stage 2 (counts: stage 1 or more), a stroke with a line of stage 0 alone
        # (no), and a line of stage 1 whose stroke is -1 (no). 4 in all. Wrong reckoning caught: counting lines (5, or 6 with
        # the -1 one), only stage 1 (3), or the stage 0 stroke.
        log = doc_log(clicks=3)
        first = [row["stroke"] for row in log.rows if row["kind"] == "pressure" and row["part"] == 3][0]
        log.put("pressure", 5300, 5400, part=3, tag="click", stroke=first, value=9, stage=1)
        two = log.touch_stroke(3, "click", [0], t0=9000, own=100)
        log.put("pressure", 8995, 9095, part=3, tag="click", stroke=two, value=8, stage=2)
        none = log.touch_stroke(3, "click", [0], t0=10000, own=100)
        log.put("pressure", 9995, 10095, part=3, tag="click", stroke=none, value=3, stage=0)
        log.put("pressure", 11000, 11100, part=3, tag="click", stroke=-1, value=8, stage=1)
        out = self.reckon(log)
        data = self.check(out, 3, "holds", ["click_strokes"], {"click_strokes": 4})
        self.assertNotIn("pressed_share_click", data["numbers"])

    def test_s019_z4_a_click_in_part_1_is_no_stroke_of_part_3(self) -> None:
        # The firm stroke of part 1 clicks (stage 1) and part 3 has its two clicked strokes: 2. Wrong reckoning caught:
        # counting the strokes of part 1 (3).
        out = self.reckon(doc_log(firm_events=[(3015, 8, None, 1)]))
        self.check(out, 3, "holds", ["click_strokes"], {"click_strokes": 2})

    def test_s019_z4_part_3_with_no_click_has_none_and_the_rule_is_unchanged(self) -> None:
        # Outside the rule: a stroke of part 3 with a line of stage 0 alone is no click; `click_strokes` is 0 and statement 3
        # holds on part 1's pressures as before.
        log = doc_log(clicks=False)
        sid = log.touch_stroke(3, "click", [0], t0=5000, own=100)
        log.put("pressure", 4995, 5095, part=3, tag="click", stroke=sid, value=2, stage=0)
        out = self.reckon(log)
        self.check(out, 3, "holds", ["click_strokes"], {"click_strokes": 0})

    def test_s019_z4_a_session_without_part_1_still_gives_none(self) -> None:
        # Passes now: statement 3 still asks for part 1 (the first sitting decides it).
        log = Log().devices()
        for t0 in range(5000, 15000, 1000):
            sid = log.touch_stroke(3, "click", [0], t0=t0, own=100)
            log.put("pressure", t0 - 5, t0 + 95, part=3, tag="click", stroke=sid, value=8, stage=1)
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s003 none: no part 1 in the session$", out.said())
        self.assertFalse(out.has(3))


class ResultsFolder(ReckonCase):
    """Z5: the reckoning removes `s001.json` to `s018.json` from the results folder before it writes, and nothing else."""

    STALE = {
        "s005.json": '{"stale": 1}', "s010.json": '{"stale": 1}', "s018.json": '{"stale": 1}',
        "s019.json": "keep", "s000.json": "keep", "s5.json": "keep", "other.txt": "keep", "notes.json": "keep",
    }

    def test_s019_z5_a_statement_that_gives_none_leaves_no_file_of_an_earlier_run(self) -> None:
        # The session has part 5 only, with no heel beside its finger: statement 5 gives `none` (new line), and statements
        # 10 and 18 `none` for want of their parts. The folder held an `s005.json`, an `s010.json` and an `s018.json` of an
        # earlier run, and files of other names (`s019.json`, `s000.json`, `s5.json`, `other.txt`, `notes.json`). The three
        # are gone and the five are there. Wrong reckoning caught: leaving the old file of a `none`, or removing more.
        out = self.reckon(block_log(22, 20, 22, 20, palmed=(0, 0)), before=dict(self.STALE))
        self.assertRegex(out.stdout, r"(?m)^s005 none\b", out.said())
        self.assertEqual(out.files(), sorted(["s019.json", "s000.json", "s5.json", "other.txt", "notes.json"]), out.said())

    def test_s019_z5_a_file_of_a_statement_that_gives_a_result_is_the_new_result(self) -> None:
        # A stale `s005.json` and a session whose statement 5 holds (the plain log): the file is the new run's, not the old.
        out = self.reckon(block_log(22, 20, 22, 20), before={"s005.json": '{"stale": 1}', "other.txt": "keep"})
        data = self.check(out, 5, "holds")
        self.assertNotIn("stale", data)
        self.assertIn("other.txt", out.files())

    def test_s019_z5_a_rehearsals_session_removes_nothing(self) -> None:
        # Passes now: a session that is a rehearsal writes no file and removes none either.
        out = self.reckon(block_log(22, 20, 22, 20), rehearsal=True, before=dict(self.STALE))
        self.assertEqual(out.files(), sorted(self.STALE), out.said())

    def test_s019_z5_a_session_that_cannot_be_read_removes_nothing(self) -> None:
        # Passes now: status 2, and nothing is written, a removal included (the form's sentence on the command).
        holder = Path(tempfile.mkdtemp(prefix="chineasier-f1-"))
        self.addCleanup(lambda: __import__("shutil").rmtree(holder, True))
        results = holder / "results"
        results.mkdir()
        (results / "s005.json").write_text("keep")
        done = subprocess.run(
            [sys.executable, str(RECKON), str(holder / "no-session"), str(results)],
            cwd=holder, capture_output=True, text=True, timeout=120, check=False,
        )
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(sorted(os.listdir(results)), ["s005.json"])


class TwoSittings(unittest.TestCase):
    """Z7: the sheet's last section says which sitting decides what. Only its facts are tried, not its wording."""

    @staticmethod
    def section() -> str:
        text = SHEET.read_text()
        found = re.search(r"(?m)^#{1,6} The two sittings[ \t]*$", text)
        assert found, "the sheet has no section `The two sittings`"
        return plain(text[found.end():])

    @staticmethod
    def raw_after() -> str:
        text = SHEET.read_text()
        found = re.search(r"(?m)^#{1,6} The two sittings[ \t]*$", text)
        assert found
        return text[found.end():]

    def test_s019_z7_the_sheet_has_the_section_as_its_last(self) -> None:
        self.section()
        self.assertNotRegex(self.raw_after(), r"(?m)^#{1,6} ", "a heading follows `The two sittings`: it is not the last section")

    def test_s019_z7_it_names_the_two_commits_and_the_two_lists_of_statements(self) -> None:
        # Each commit stands nearer the list of its own sitting than the other's: the first sitting (all eighteen parts, on
        # f819e81) decides 1, 2, 3, 4, 6, 7, 8, 9, 10, 14 and 18; the second (eight parts, on fe41af3) decides 5, 11, 12, 13,
        # 15, 16 and 17.
        text = self.section()
        first_list = "1, 2, 3, 4, 6, 7, 8, 9, 10, 14 and 18"
        second_list = "5, 11, 12, 13, 15, 16 and 17"
        for needle in ("f819e81", "fe41af3", first_list, second_list):
            self.assertIn(needle, text)
        at = {needle: text.index(needle) for needle in ("f819e81", "fe41af3", first_list, second_list)}
        self.assertLess(abs(at["f819e81"] - at[first_list]), abs(at["f819e81"] - at[second_list]))
        self.assertLess(abs(at["fe41af3"] - at[second_list]), abs(at["fe41af3"] - at[first_list]))

    def test_s019_z7_it_says_that_the_head_reckons_both_and_what_changed_between_the_commits(self) -> None:
        # Both are reckoned by the reckoning of the head; nothing between the commits changed how the first sitting's eleven
        # were measured, but that contacts are read in write mode alone (R1), which made statement 4 hold.
        text = self.section().lower()
        self.assertRegex(text, r"reckoning of the head|head's reckoning|reckoned by the head")
        self.assertIn("write mode", text)
        self.assertRegex(text, r"statement 4")

    def test_s019_z7_it_says_what_the_second_sitting_adds_to_statement_3_and_what_it_left_untried(self) -> None:
        text = self.section().lower()
        self.assertRegex(text, r"ten `?click`? lines|ten click lines")
        self.assertIn("8 to 22 ms", text)
        self.assertIn("a heavy palm", text)
        self.assertIn("one long sleep", text)


if __name__ == "__main__":
    unittest.main()
