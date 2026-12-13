"""Statement 19 for what the build's repair added to the form of a session (harness/F.1/SESSION.md):
a part done again is read from its last `start` mark (R5), the `rawscan` lines and the fields that the
`reader_ended` event gained (R3), the `note` lines (R2), and a rehearsal's session, which gives its
eighteen lines and no file.

Each session is made up in `f1.py` and worked out by hand in the comments; each says in a line which
wrong reckoning it catches. The sessions of the other files are reused through their modules, so that no
test of theirs is collected a second time here.
"""

from __future__ import annotations

import unittest

import test_reckon_capture as capture
import test_reckon_force as force
from f1 import Log, ReckonCase

MINUTE = 60000


class PartDoneAgain(ReckonCase):
    """R5: for every part but 18 the lines read are those after the part's last `start` mark."""

    def test_s019_start_s015_an_attempt_left_and_then_a_whole_one_is_read_from_the_last_start(self) -> None:
        # Catches reading both attempts (the reviewer's case: 30 minutes held, 13 with a touch, the pointer
        # 300 points off, one unasked end, 5 prompts). The first attempt, from rx 1000, is left after three
        # minutes with no end mark; the part is begun again 20 minutes later, from rx 1201000, and run whole.
        log = Log().devices()
        log.put("mark", 1000, part=15, name="begin")
        for k in range(3):
            log.touch_stroke(15, "loop", [0], t0=1000 + MINUTE * k + 30000)
        log.put("pointer", 101000, part=15, tag="loop", x=800, y=300, held=1)
        log.put("ask", 120000, part=15, tag="prompt", stroke=-1, answered=1)
        log.put("event", 170000, part=15, name="write_mode_ended", asked=0, cause="focus")
        begin = 1201000
        log.start(15, begin - 500)
        capture.Statement15.session(begin=begin, log=log)
        out = self.reckon(log)
        self.check(
            out, 15, "holds", capture.Statement15.NAMES,
            {
                "minutes_held": 10, "pointer_moved_max": 0, "minutes_with_touch": 10, "prompts_asked": 4,
                "prompts_answered": 3, "unasked_ends": 0, "pointer_seen": 0,
            },
        )

    def test_s019_start_s015_the_last_attempt_alone_decides_even_when_it_is_the_one_that_fails(self) -> None:
        # Catches reading the first attempt, which holds, or both (15.67 minutes held, 14 with a touch): a whole
        # first attempt from rx 1000, then one begun at rx 701000 that ends after 4 minutes, with a touch in
        # each. From the last start: 4 minutes held, 4 with a touch, and the rule fails.
        log = capture.Statement15.session()
        log.start(15, 700000)
        log.put("mark", 701000, part=15, name="begin")
        for k in range(4):
            log.touch_stroke(15, "loop", [0], t0=701000 + MINUTE * k + 30000)
        log.put("mark", 701000 + 4 * MINUTE, part=15, name="end")
        out = self.reckon(log)
        self.check(out, 15, "fails", values={"minutes_held": 4, "minutes_with_touch": 4})

    def test_s019_start_s010_a_part_whose_rule_is_on_a_count_done_twice_counts_the_last_time_alone(self) -> None:
        # Catches adding the attempts together: the first ring has three bad rim touches (fails, 3), the second,
        # begun at rx 20000, has one (holds, 1). Both would be 4; the first alone 3.
        log = capture.ring_log({"NE": ["missing"], "W": ["resting"], "SE": ["changed"]})
        log.start(10, 20000)
        capture.ring_log({"N": ["resting"]}, log=log, t=21000)
        out = self.reckon(log)
        self.check(
            out, 10, "holds",
            values={
                "rim_bad_total": 1, "N_rim_not_resting": 9, "NE_rim_not_resting": 10, "NE_rim_missing": 0,
                "W_rim_not_resting": 10, "SE_rim_changed": 0, "SE_rim_not_resting": 10,
            },
        )

    def test_s019_start_s018_a_part_is_read_whole_though_a_start_stands_in_its_middle(self) -> None:
        # Catches the rule of the other parts applied to part 18: the ring run is at rx 10000 to 12000, the
        # start mark at 20000, the stroke run at 30000 to 32000. Read from the start the ring run is lost
        # and there is no result; read whole the figures are those of the plain session.
        log = capture.Statement18.session()
        log.start(18, 20000)
        out = self.reckon(log)
        self.check(
            out, 18, "holds",
            values={"ring_pointer_moved": 100, "stroke_pointer_moved": 50, "ring_seen_moving": 1,
                    "stroke_seen_moving": 1, "unplanned_samples": 1},
        )

    def test_s019_start_s006_a_part_with_no_start_mark_is_read_whole_whatever_another_part_has(self) -> None:
        # Catches a last start of the log that cuts every part: part 8 has a start mark at rx 10000, between
        # the touches of part 6 before the switch (rx 1000) and after it (rx 20000). Part 6 has none: whole.
        log = capture.Statement6.session()
        log.start(8, 10000)
        out = self.reckon(log)
        self.check(out, 6, "holds", values={"began_before": 1, "ended_before": 1, "began_after": 1, "ended_after": 1})

    def test_s019_start_s006_a_part_begun_again_and_left_before_anything_is_done_gives_no_result(self) -> None:
        # Catches reading the earlier attempt where the last start has nothing after it: part 6 is done whole
        # and then begun again at rx 40000, with no line after.
        log = capture.Statement6.session()
        log.start(6, 40000)
        out = self.reckon(log)
        self.assertFalse(out.has(6), out.said())
        self.assertRegex(out.stdout, r"(?m)^s006 none\b")

    def test_s019_start_s006_a_start_mark_alone_does_not_put_a_part_in_the_session(self) -> None:
        # Catches a part counted present by a mark: part 7 has a start mark and no other line.
        log = capture.Statement6.session()
        log.start(7, 5000)
        out = self.reckon(log)
        self.assertFalse(out.has(7), out.said())
        self.assertRegex(out.stdout, r"(?m)^s007 none\b")
        self.says(out, 6, "holds")

    def test_s019_start_s007_each_of_the_two_parts_it_reads_is_read_from_its_own_last_start(self) -> None:
        # Catches a start of one part that cuts the other, and a part read whole. Each part has a left attempt
        # at 40 ms between samples and then one that is kept: part 1 (start at rx 13000) kept at 20 ms, part 7
        # (start at rx 22000, later) kept at 10 ms, hooks of 7 samples a mm apart. Kept, by neighbouring
        # moving samples: part 1 three strokes of 5 intervals of 20, part 7 two hooks of 5 of 10: 25 intervals,
        # ten of 10 then fifteen of 20; the median is the 13th, 20, the 95th percentile at position 22.8 is 20.
        # (Every line read: 50 intervals, median 30, percentile 40; part 1 whole: percentile 40; part 7 whole:
        # percentile 40; the later start cutting part 1: median 10.)
        log = Log().devices()
        for k in range(3):
            log.touch_stroke(1, "light", [1] * 6, t0=10000 + 1000 * k, dt=40)
        log.start(1, 13000)
        for k in range(3):
            log.touch_stroke(1, "light", [1] * 6, t0=14000 + 1000 * k, dt=20)
        for k in range(2):
            log.touch_stroke(7, "hook", [1] * 6, t0=20000 + 1000 * k, dt=40)
        log.start(7, 22000)
        for k in range(2):
            log.touch_stroke(7, "hook", [1] * 6, t0=23000 + 1000 * k, dt=10)
        out = self.reckon(log)
        self.check(
            out, 7, "fails",
            values={
                "interval_median_ms_documented": 20, "interval_p95_ms_documented": 20,
                "rate_hz_documented": 50, "hook_points_median_documented": 5,
            },
        )

    def test_s019_start_s008_the_fastest_delivery_is_over_every_line_whether_it_is_read_or_not(self) -> None:
        # Catches a fastest delivery taken over the lines read alone: the line that came 1 ms faster (rx minus
        # t of -101) is a touch of part 6 before part 6's start mark, so it is not read, and the figures are
        # still those of the session with it counted (15 and 87, as in the test of statement 8 that has it).
        touch = {"kind": "touch", "t": 5101, "rx": 5000, "part": 6, "tag": "before", "phase": "down", "stroke": 9,
                 "x": 0.5, "y": 0.5, "resting": 0, "fingers": 1}
        mark = {"kind": "mark", "t": 5500, "rx": 5500, "part": 6, "name": "start"}
        out = self.reckon(capture.Statement8.session(extra=[touch, mark]))
        self.check(out, 8, "holds", values={"latency_own_median_ms": 15, "latency_own_p95_ms": 87})


class RawScansAndNotes(ReckonCase):
    """R3 and R2: `rawscan` and `note` lines are left out of every number and of every part's presence."""

    def test_s019_rawscan_s001_lines_of_the_raw_only_reader_give_the_numbers_they_gave_without_them(self) -> None:
        # Catches a rawscan read as a contact: each carries a pressure of 1000 in its bytes, and the session's
        # own range is 8 to 40 (the figures of the plain session of statement 1).
        log = force.force_log()
        for k in range(6):
            log.rawscan(1, "firm", 2500 + 1000 * k, count=1 + k % 3)
        out = self.reckon(log)
        self.check(
            out, 1, "holds", values={"raw_min": 8, "raw_max": 40, "median_light": 10, "median_normal": 21.5,
                                     "median_firm": 30, "firm_light_ratio": 3.0, "moving_share_pressed": 1.0},
        )

    def test_s019_rawscan_s004_a_rawscan_is_no_stroke_and_no_scan_of_the_private_path(self) -> None:
        # Catches a rawscan counted as a scan or a stroke: the plain session of statement 4, one stroke of five
        # points on each path, all found, keeps one and one and five and five.
        log = force.paths_log()
        log.rawscan(1, "light", 1003, count=2)
        log.rawscan(1, "light", 1012, count=1)
        out = self.reckon(log)
        self.check(
            out, 4, "holds",
            values={"points_private": 5, "strokes_private": 1, "points_documented": 5, "strokes_documented": 1,
                    "strokes_only_private": 0, "matched_share": 1.0},
        )

    def test_s019_rawscan_s001_a_failed_check_with_its_bytes_still_fails_with_its_cause_in_the_note(self) -> None:
        # Catches a reader_ended that the new fields upset, or rawscan lines that make a part of touches alone
        # into one with contacts: touches, the event with its check, count, time, frame and bytes, then raw
        # scans. Statement 1 fails (no contact), and its note says why the reader ended.
        log = Log().devices()
        for k in range(3):
            log.touch_stroke(1, "light", [1] * 4, t0=1000 + 1000 * k)
        probe = Log().rawscan(1, "light", 1500, count=2)
        log.put(
            "event", 1500, part=1, name="reader_ended", cause="checks_failed",
            check="time moved backward in the second contact", count=2, cb_time=1.5, cb_frame=7,
            raw=probe.rows[0]["raw"],
        )
        for k in range(4):
            log.rawscan(1, "light", 1600 + 100 * k, count=1)
        out = self.reckon(log)
        data = self.check(out, 1, "fails")
        self.assertIn("checks_failed", data.get("note", ""))

    def test_s019_rawscan_and_note_lines_make_no_part_present(self) -> None:
        # Catches a part counted present by a line it has: raw scans of part 1, a note of part 5 and one of
        # the trial (part 0) are all the session has besides part 6.
        log = capture.Statement6.session()
        log.rawscan(1, "light", 3000, count=1)
        log.note(5, 3100, "block")
        log.note(0, 3200, "trial")
        out = self.reckon(log)
        self.says(out, 6, "holds")
        for number in (1, 5):
            self.assertFalse(out.has(number), f"s{number:03d}.json was written for a part with no line that is read")
            self.assertRegex(out.stdout, rf"(?m)^s{number:03d} none\b", out.said())

    def test_s019_note_s006_a_note_is_in_no_number(self) -> None:
        # Catches a note read as a touch or as a pointer reading: notes of part 6 stand among its lines.
        log = capture.Statement6.session()
        log.note(6, 1200, "switch")
        log.note(6, 20300, "pointer")
        out = self.reckon(log)
        self.check(
            out, 6, "holds",
            values={"began_before": 1, "moved_before": 2, "ended_before": 1, "began_after": 1, "moved_after": 2,
                    "ended_after": 1, "pointer_moved_held": 0, "pointer_moved_free": 60},
        )

    def test_s019_note_s015_a_part_whose_wait_was_passed_lacks_what_the_wait_would_have_given(self) -> None:
        # Catches a note made up into what the wait gives: part 15 with its marks and its notes but no touch
        # in the minutes after the first three has a minute with none, and fails by its numbers; nothing is
        # made up (3 minutes with a touch, 10 held).
        log = capture.Statement15.session(skip=None)
        log.rows = [row for row in log.rows if not (row["kind"] == "touch" and row["rx"] > 1000 + 3 * MINUTE)]
        for k in range(3, 10):
            log.note(15, 1000 + MINUTE * k + 100, "loop")
        out = self.reckon(log)
        self.check(out, 15, "fails", values={"minutes_held": 10, "minutes_with_touch": 3})

    def test_s019_planned_kill_s018_an_event_of_a_planned_kill_changes_no_number(self) -> None:
        # Catches a planned_kill read as a crash or as a run: one for each planned run, written before its
        # kill; the figures are those of the plain session (and unplanned_samples stays 1).
        log = capture.Statement18.session()
        log.put("event", 9990, part=18, tag="ring", name="planned_kill")
        log.put("event", 29990, part=18, tag="stroke", name="planned_kill")
        out = self.reckon(log)
        self.check(
            out, 18, "holds",
            values={"ring_pointer_moved": 100, "stroke_pointer_moved": 50, "unplanned_samples": 1,
                    "ring_watcher_helped": 0, "stroke_watcher_helped": 0},
        )


class Rehearsal(ReckonCase):
    """A session whose build.json says it is a rehearsal: its eighteen lines and no file."""

    def test_s019_rehearsal_a_rehearsals_session_prints_eighteen_lines_and_writes_no_file(self) -> None:
        # Catches a result file written for a rehearsal: the plain session of statement 6, which holds, and
        # seventeen statements without a part. The lines are those of any session, in order.
        out = self.reckon(capture.Statement6.session(), rehearsal=True)
        self.assertEqual(
            [line.split()[0] for line in out.lines()], [f"s{n:03d}" for n in range(1, 19)], out.said(),
        )
        self.says(out, 6, "holds")
        self.assertEqual(out.files(), [], "the reckoning wrote a file for a rehearsal\n" + out.said())

    def test_s019_rehearsal_the_shortened_times_of_a_rehearsal_are_not_known_to_the_reckoning(self) -> None:
        # Catches a rule softened for a rehearsal: part 15 held for two minutes only, as a rehearsal's
        # table would have it, is judged by the real ten and fails; still no file.
        out = self.reckon(capture.Statement15.session(minutes=2), rehearsal=True)
        self.says(out, 15, "fails")
        self.assertEqual(len(out.lines()), 18, out.said())
        self.assertEqual(out.files(), [], out.said())

    def test_s019_rehearsal_a_session_that_is_no_rehearsal_still_writes_its_results(self) -> None:
        # Catches a rehearsal taken for every session: the same session without the field writes s006.json.
        out = self.reckon(capture.Statement6.session())
        self.assertEqual(out.files(), ["s006.json"], out.said())


if __name__ == "__main__":
    unittest.main()
