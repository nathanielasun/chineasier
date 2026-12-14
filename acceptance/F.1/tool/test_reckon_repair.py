"""Statement 19 for what the build's repair added to the form of a session (harness/F.1/SESSION.md):
a part done again is read from its last `start` mark (R5), the `rawscan` lines and the fields that the
`reader_ended` event gained (R3), the `note` lines (R2), and a rehearsal's session, which gives its
nineteen lines (round seven: s023 after s018) and no file, a statement given only over a part that was finished with no wait passed (S1), and
the order of the log, which is that of `rx` (S2).

Each session is made up in `f1.py` and worked out by hand in the comments; each says in a line which
wrong reckoning it catches. The sessions of the other files are reused through their modules, so that no
test of theirs is collected a second time here.
"""

from __future__ import annotations

import unittest

import test_reckon_capture as capture
import test_reckon_force as force
from f1 import PLACES, Log, ReckonCase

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

    def test_s019_order_s008_an_ink_line_of_a_left_attempt_written_after_the_next_start_is_not_read(self) -> None:
        # Catches the order of the file used for the last start: part 8 is begun again at rx 600, and an `ink`
        # line of the left attempt (rx 500, its latency 5000 from the touch and from Rust) is written after the
        # mark, as the page's batches do. By `rx` it is before the mark: not read, and the figures are those of
        # the plain session of statement 8 (10 and 82, 10 and 77.2). Its delivery, -96, is the least already.
        log = capture.Statement8.session()
        log.start(8, 600)
        log.put("ink", 500, 596, part=8, stroke=2, frame=5500)
        rows = log.lines()
        stale = rows.pop([i for i, row in enumerate(rows) if row["kind"] == "ink" and row["rx"] == 500][0])
        rows.insert([i for i, row in enumerate(rows) if row["kind"] == "mark"][0] + 1, stale)
        out = self.reckon(rows)
        self.check(
            out, 8, "holds",
            values={"latency_own_median_ms": 10, "latency_own_p95_ms": 82, "latency_rust_median_ms": 10,
                    "latency_rust_p95_ms": 77.2},
        )

    def test_s019_order_s008_an_ink_line_written_before_the_start_with_an_rx_after_it_is_read(self) -> None:
        # Catches the order of the file used for the last start: part 8 is begun again at rx 800 and an `ink`
        # line of rx 1400 (frame 1406, its touch's time brought to 1396: 10 from the touch, 6 from Rust) is
        # written before the mark. It is read: own 10, 10, 10, 10, 10, 100 give the median 10 and the 95th
        # percentile at position 4.75, 10 + 0.75 * 90 = 77.5; from Rust 6, 6, 8, 10, 10, 94 give the median 9
        # and 10 + 0.75 * 84 = 73.
        log = capture.Statement8.session()
        log.start(8, 800)
        log.put("ink", 1400, 1492, part=8, stroke=2, frame=1406)
        rows = log.lines()
        late = rows.pop([i for i, row in enumerate(rows) if row["kind"] == "ink" and row["rx"] == 1400][0])
        rows.insert([i for i, row in enumerate(rows) if row["kind"] == "mark"][0], late)
        out = self.reckon(rows)
        self.check(
            out, 8, "holds",
            values={"latency_own_median_ms": 10, "latency_own_p95_ms": 77.5, "latency_rust_median_ms": 9,
                    "latency_rust_p95_ms": 73},
        )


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
        # Catches a note read as a touch or as a pointer reading: notes of part 6 stand among its lines. They
        # are of `proceed`, which changes nothing (a note of another wait gives no verdict, as S1 has it).
        log = capture.Statement6.session()
        log.note(6, 1200, "proceed")
        log.note(6, 20300, "proceed")
        out = self.reckon(log)
        self.check(
            out, 6, "holds",
            values={"began_before": 1, "moved_before": 2, "ended_before": 1, "began_after": 1, "moved_after": 2,
                    "ended_after": 1, "pointer_moved_held": 0, "pointer_moved_free": 60},
        )

    def test_s019_note_s015_a_part_whose_waits_were_passed_is_given_no_verdict_and_nothing_made_up(self) -> None:
        # Catches a verdict over a part that lacks what its waits would have given: part 15 with its marks and
        # its notes of `loop` but no touch in the minutes after the first three would fail by its numbers (3
        # minutes with a touch, 10 held); the statement is `none` instead, and no file is written.
        log = capture.Statement15.session(skip=None)
        log.rows = [row for row in log.rows if not (row["kind"] == "touch" and row["rx"] > 1000 + 3 * MINUTE)]
        for k in range(3, 10):
            log.note(15, 1000 + MINUTE * k + 100, "loop")
        out = self.reckon(log)
        line = FinishedParts.none_line(self, out, 15)
        self.assertRegex(line, r"\bpart 15\b", line)
        self.assertIn("loop", line)
        self.assertFalse(out.has(15), out.said())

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


class StartsInOrder(ReckonCase):
    """U2: the order is that of the starts in the file and, within a start, that of `rx`, which begins again
    at a restart of the machine. Each made-up start has its first line (`diag`, `start`), by `Log.begin`."""

    def session6(self, log: Log) -> Log:
        """The plain session of statement 6 (rx 1000 to 31000, which holds) as the start now written to."""
        return log.start(6, 500).extend(capture.Statement6.session().rows)

    def test_s019_boots_s006_a_part_left_in_one_boot_and_done_whole_in_the_next_is_read_from_the_last_start(self) -> None:
        # Catches ordering by rx alone: the first boot leaves part 6 at rx 5,000,000 (its start mark, a stroke
        # of four moves, a held pointer reading 260 points off, no done); the second, begun at the smaller rx
        # 400, does it whole. By rx the last mark is the left attempt's: none, not finished. By starts the
        # figures are the plain session's alone: 2 moves, held 0, free 60 (not 4 moves, not 260).
        log = Log().begin(4_999_000).devices()
        log.start(6, 5_000_000)
        log.touch_stroke(6, "before", [1, 1, 1, 1, 1], t0=5_001_000)
        log.put("pointer", 5_002_000, part=6, tag="held", x=900, y=400, held=1)
        log.left(6)
        self.session6(log.begin(400))
        out = self.reckon(log)
        self.check(
            out, 6, "holds",
            values={"began_before": 1, "moved_before": 2, "ended_before": 1, "began_after": 1, "moved_after": 2,
                    "ended_after": 1, "pointer_moved_held": 0, "pointer_moved_free": 60},
        )

    def test_s019_boots_s006_where_the_times_of_two_boots_overlap_the_last_start_is_the_later_boots(self) -> None:
        # Catches ordering by rx alone where the boots overlap: the left attempt has its start mark at rx 20,000
        # (after the second boot's mark at 500) with a stroke of four moves at 20,500 and a held reading 260
        # points off at 22,000. By rx the mark of 20,000 is the last and the lines read are a mix of both boots
        # (held 260, three strokes). By starts: the plain session's figures, 2 moves, held 0, free 60.
        log = Log().begin(19_000).devices()
        log.start(6, 20_000)
        log.touch_stroke(6, "before", [1, 1, 1, 1, 1], t0=20_500)
        log.put("pointer", 22_000, part=6, tag="held", x=900, y=400, held=1)
        log.left(6)
        self.session6(log.begin(400))
        out = self.reckon(log)
        self.check(
            out, 6, "holds",
            values={"began_before": 1, "moved_before": 2, "ended_before": 1, "began_after": 1, "moved_after": 2,
                    "ended_after": 1, "pointer_moved_held": 0, "pointer_moved_free": 60},
        )

    def test_s019_boots_s006_lines_before_any_first_line_are_one_start_and_the_later_start_is_the_last(self) -> None:
        # Catches ordering by rx alone, and lines with no first line left out of the order: the log begins with
        # a whole part 6 and its mark at rx 5,000,000 and no first line (one start), then a start at rx 300
        # that begins part 6 again (mark at 400, one stroke at 1000) and leaves it. The last start is the later
        # one: part 6 not finished, no result. By rx alone the first, whole, would be given (holds).
        log = Log().start(6, 4_999_000)
        log.extend(capture.Statement6.session().rows, shift=5_000_000, skip=("done",))
        log.begin(300).start(6, 400)
        log.touch_stroke(6, "before", [1, 1, 1], t0=1000)
        log.left(6)
        out = self.reckon(log)
        self.assertRegex(out.stdout, r"(?m)^s006 none: .*\bpart 6\b.*not finished", out.said())
        self.assertFalse(out.has(6), out.said())


class FinishedParts(ReckonCase):
    """S1: a statement is given only over a part that was finished (a `done` line after its last `start`)
    with no wait passed (no `note` whose wait is not `proceed`); else its line is `none`, naming the part,
    with no verdict and no file."""

    def none_line(self, out, number: int) -> str:
        found = [line for line in out.lines() if line.startswith(f"s{number:03d} ")]
        self.assertEqual(len(found), 1, out.said())
        self.assertTrue(found[0].startswith(f"s{number:03d} none: "), f"not a none line with its reason: {found[0]}\n" + out.said())
        return found[0]

    def not_finished(self, out, number: int, part: int) -> None:
        line = self.none_line(out, number)
        self.assertRegex(line, rf"\bpart {part}\b", line)
        self.assertIn("not finished", line)
        self.assertFalse(out.has(number), out.said())

    def waits_passed(self, out, number: int, part: int, *waits: str) -> None:
        line = self.none_line(out, number)
        self.assertRegex(line, rf"\bpart {part}\b", line)
        self.assertIn("passed", line)
        for wait in waits:
            self.assertIn(wait, line)
        self.assertFalse(out.has(number), out.said())

    @staticmethod
    def rim_touches(log: Log, places: list[str], count: int = 10) -> Log:
        """`count` rim touches at each place, 1 mm from the edge, each asked for: none is at fault."""
        t = 1000
        for place in places:
            for _ in range(count):
                tag = f"{place}/rim"
                sid = log.touch_stroke(10, tag, [], t0=t, x0=0.5, y=1 / 64)
                log.put("ask", t, part=10, tag=tag, stroke=sid)
                t += 100
        return log

    def test_s019_done_s006_a_part_after_the_pass_key_is_given_no_verdict(self) -> None:
        # Catches a verdict over a part whose wait was passed: the plain session of statement 6 (which holds),
        # with the lines the application leaves for the pass key in part 6 (KeyP native, page press and
        # release, the note of the wait `touch`); the part has its start mark and its done line.
        log = capture.Statement6.session()
        log.start(6, 500)
        log.pass_key(6, 1500, "touch")
        out = self.reckon(log)
        self.waits_passed(out, 6, 6, "touch")

    def test_s019_done_s010_a_ring_with_a_place_passed_and_no_fault_is_given_no_verdict(self) -> None:
        # Catches a rule that counts faults holding over what was never asked: seventy rim touches, ten at each
        # of seven places, none at fault (rim_bad_total 0), the eighth place (W) passed at the wait `touch`.
        log = self.rim_touches(Log().devices(), PLACES[:7])
        log.start(10, 500)
        log.note(10, 8000, "touch")
        out = self.reckon(log)
        self.waits_passed(out, 10, 10, "touch")

    def test_s019_done_s010_a_part_left_in_its_middle_is_given_no_verdict(self) -> None:
        # Catches a verdict over a part with no `done` line: five rim touches of one place, none at fault, and
        # the part left there.
        log = self.rim_touches(Log().devices(), ["NW"], count=5).unfinished(10)
        out = self.reckon(log)
        self.not_finished(out, 10, 10)

    def test_s019_done_s006_a_note_of_proceed_alone_reads_as_it_does_without_the_note(self) -> None:
        # Catches a pass of `proceed` taken for a wait passed: the plain session of statement 6 with notes of
        # `proceed` gives the same verdict and numbers as without them.
        plain = self.reckon(capture.Statement6.session())
        log = capture.Statement6.session()
        log.note(6, 1200, "proceed")
        log.note(6, 20300, "proceed")
        out = self.reckon(log)
        self.assertEqual(self.check(out, 6, "holds")["numbers"], self.check(plain, 6, "holds")["numbers"])

    def test_s019_done_s006_a_part_begun_again_is_judged_by_its_last_attempt_alone(self) -> None:
        # Catches a note of the first attempt held against the last: part 6 was begun at rx 100, a wait was
        # passed (rx 400) and it was finished (rx 500); it was begun again at rx 800 and finished with no wait
        # passed. It is given, by its last attempt: one touch began before (the first attempt's would be two).
        log = Log().devices()
        log.start(6, 100)
        log.touch_stroke(6, "before", [1, 1, 1], t0=300)
        log.note(6, 400, "touch")
        log.done(6, 500)
        log.start(6, 800)
        for row in capture.Statement6.session().rows:
            if row["kind"] != "device":
                log.rows.append(row)
        out = self.reckon(log)
        self.check(out, 6, "holds", values={"began_before": 1, "ended_before": 1, "began_after": 1})

    def test_s019_done_s006_a_part_finished_before_it_was_begun_again_and_left_is_not_finished(self) -> None:
        # Catches a `done` line looked for in the whole part: the first attempt (rx 100 to 500) was finished,
        # the part was begun again at rx 800 and left after the plain session's lines, with no done line after
        # that mark.
        log = Log().devices()
        log.start(6, 100)
        log.touch_stroke(6, "before", [1, 1, 1], t0=300)
        log.done(6, 500)
        log.start(6, 800)
        for row in capture.Statement6.session().rows:
            if row["kind"] != "device":
                log.rows.append(row)
        log.unfinished(6)
        out = self.reckon(log)
        self.not_finished(out, 6, 6)

    def test_s019_done_s003_a_statement_that_reads_two_parts_names_the_one_with_the_wait_passed(self) -> None:
        # Catches a check made on one part of two: statement 3 reads part 1 and part 3; part 1 is finished and
        # clean and a wait of part 3 (`clicks`) was passed.
        log = force.doc_log()
        log.note(3, 5500, "clicks")
        out = self.reckon(log)
        self.waits_passed(out, 3, 3, "clicks")

    def test_s019_done_s018_part_18_is_read_whole_for_its_notes_though_a_start_stands_in_its_middle(self) -> None:
        # Catches the last start applied to part 18's notes: a wait of the ring run (`kill_stroke`, at rx
        # 11000) is passed, and a start mark stands at rx 20000, after it. Part 18 is read whole: no verdict.
        log = capture.Statement18.session()
        log.start(18, 20000)
        log.note(18, 11000, "kill_stroke")
        out = self.reckon(log)
        self.waits_passed(out, 18, 18, "kill_stroke")


class Rehearsal(ReckonCase):
    """A session whose build.json says it is a rehearsal: its nineteen lines and no file."""

    def test_s019_rehearsal_a_rehearsals_session_prints_nineteen_lines_and_writes_no_file(self) -> None:
        # Catches a result file written for a rehearsal: the plain session of statement 6, which holds, and
        # seventeen statements without a part, and 23 (round seven, N1: "all the lines" is nineteen, s023 after s018, so a
        # reckoning that stops at s018 fails here). The lines are those of any session, in order.
        out = self.reckon(capture.Statement6.session(), rehearsal=True)
        self.assertEqual(
            [line.split()[0] for line in out.lines()], [f"s{n:03d}" for n in [*range(1, 19), 23]], out.said(),
        )
        self.says(out, 6, "holds")
        self.assertEqual(out.files(), [], "the reckoning wrote a file for a rehearsal\n" + out.said())

    def test_s019_rehearsal_the_shortened_times_of_a_rehearsal_are_not_known_to_the_reckoning(self) -> None:
        # Catches a rule softened for a rehearsal: part 15 held for two minutes only, as a rehearsal's
        # table would have it, is judged by the real ten and fails; still no file.
        out = self.reckon(capture.Statement15.session(minutes=2), rehearsal=True)
        self.says(out, 15, "fails")
        self.assertEqual(len(out.lines()), 19, out.said())  # N1: eighteen and s023, which is `none` for want of part 19
        self.assertEqual(out.files(), [], out.said())

    def test_s019_rehearsal_a_session_that_is_no_rehearsal_still_writes_its_results(self) -> None:
        # Catches a rehearsal taken for every session: the same session without the field writes s006.json.
        out = self.reckon(capture.Statement6.session())
        self.assertEqual(out.files(), ["s006.json"], out.said())


if __name__ == "__main__":
    unittest.main()
