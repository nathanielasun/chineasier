"""Statement 22: a rehearsal goes through every part of a session without a hand and without the cursor.

Slow. The harness is built as in statement 20 (the build and the copy of the tree are shared with
test_build.py). The test then makes exactly these starts of `f1-harness`, and no other:

1. `--plan --rehearse`, which reads its arguments and ends. If it does not print `rehearsal` and end with
   0 (a build that does not know the flag refuses it), nothing more is started.
2. `--rehearse --session NAME`, with `F1_CURSOR_TRAP=1` in its environment, each with a timeout of four
   minutes, again after each end by a signal (a planned kill of part 18) and at most five times in all.
   The watcher holds the lock for some tens of milliseconds after a planned kill, so a start that ends
   with 75 straight after a start that ended by a signal is tried again after a second, at most ten times
   for each such end, and is not counted among the five. A 75 at the first start, or after a start that
   ended in any other way, fails the test.

It starts neither `f1-watcher` nor `f1-restore`, and runs nothing that moves, detaches or hides the pointer or
that makes key or pointer events. A rehearsal makes no call on the cursor (harness/F.1/SESSION.md, last
section); a start that ends with 87 reached the function on the cursor, and a start that ends with 75 found the
lock held. Then it runs the reckoning on the rehearsal's session, which must give a verdict for each of the
statements 1 to 18 and write no file.

The output of a start goes to files, not to pipes: the watcher is a process of its own that outlives a
killed application, and would hold a pipe open.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from f1 import RECKON
from test_build import TRAP_STATUS, built, environment, start, tree

LOCK_STATUS = 75
LIMIT = 4 * 60  # seconds, for each start
MOST = 5  # starts in all, those that found the lock held after a planned kill not counted
RETRIES = 10  # for each end by a signal
RETRY_AFTER = 1  # second


class Rehearsal(unittest.TestCase):
    def test_s022_a_rehearsal_goes_through_every_part_and_the_reckoning_judges_all_eighteen(self) -> None:
        built()  # fails here if the build fails
        plan = start("--plan", "--rehearse", trap=True)
        if plan.stdout.strip() != "rehearsal" or plan.returncode != 0:
            self.fail(
                "no start with `--rehearse` was made, since `--plan --rehearse` printed "
                f"{plan.stdout.strip()[:200]!r} and ended with {plan.returncode}"
            )
        holder = Path(tempfile.mkdtemp(prefix="chineasier-f1-rehearsal-"))
        self.addCleanup(shutil.rmtree, holder, True)
        name = f"rehearsal-test-{os.getpid()}"
        statuses: list[int] = []
        said = ""
        counted = 0  # starts that count among the five
        tries = 0  # starts made, for the names of the output files
        retries = 0  # starts again after the last end by a signal
        after_signal = False  # the last start that counted ended by a signal
        while counted < MOST:
            tries += 1
            with open(holder / f"{tries}.out", "wb") as out, open(holder / f"{tries}.err", "wb") as err:
                process = subprocess.Popen(
                    [str(built()), "--rehearse", "--session", name], cwd=tree(), env=environment(True),
                    stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                )
                try:
                    status = process.wait(timeout=LIMIT)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    self.fail(f"start {tries} of the rehearsal did not end within {LIMIT} seconds; statuses {statuses}")
            standard_error = (holder / f"{tries}.err").read_text(errors="replace")[-2000:]
            said = f"statuses {statuses + [status]}\nstderr of the last start:\n{standard_error}"
            statuses.append(status)
            self.assertNotEqual(status, TRAP_STATUS, "the rehearsal reached the function on the cursor\n" + said)
            if status == LOCK_STATUS:
                if after_signal and retries < RETRIES:
                    retries += 1  # the watcher of a planned kill still holds the lock: again, not counted
                    time.sleep(RETRY_AFTER)
                    continue
                self.fail(
                    "the lock is held and a session may be running: the rehearsal was not started again\n" + said
                )
            counted += 1
            after_signal = status < 0
            retries = 0
            if status >= 0:
                break  # 0 is the end; a positive status that is not 0 is a part that did not come to its end
        self.assertEqual(statuses[-1], 0, f"the last start did not end with 0 (a status below 0 is a signal)\n{said}")

        session = tree() / "data" / "harness" / "F.1" / name
        self.assertTrue((session / "log.jsonl").is_file(), f"the rehearsal left no log at {session}\n{said}")
        build = json.loads((session / "build.json").read_text())
        self.assertIs(build.get("rehearsal"), True, "build.json does not say that this is a rehearsal")
        self.assertNotIn("parts", build, "a whole session's build.json has no `parts` (W2)")

        results = holder / "results"
        done = subprocess.run(
            [sys.executable, str(RECKON), str(session), str(results)],
            cwd=holder, capture_output=True, text=True, timeout=120, check=False,
        )
        reckoned = f"status {done.returncode}\nstdout:\n{done.stdout[-3000:]}\nstderr:\n{done.stderr[-1000:]}"
        self.assertEqual(done.returncode, 0, "the reckoning did not read the rehearsal's session\n" + reckoned)
        for statement in range(1, 19):
            self.assertRegex(
                done.stdout, rf"(?m)^s{statement:03d} (holds|fails)\b",
                f"statement {statement} has neither holds nor fails\n{reckoned}",
            )
            self.assertNotRegex(done.stdout, rf"(?m)^s{statement:03d} none\b", reckoned)
        written = [p for p in results.rglob("*") if p.is_file()] if results.exists() else []
        self.assertEqual(written, [], "the reckoning wrote a file for a rehearsal\n" + reckoned)

    def round5_trial_and_table(self, lines: list[dict], said: str) -> None:
        """X11, one check each for W9 and W10, read in the log of the rehearsal that the test already makes (SESSION.md, the
        row for `diag`). W9: the trial writes one `trial_touch` line with the count `not_judged` of the touches that began
        within its grace of the second screen, and a touch it judged has its place. W10: the table of live touches is emptied
        at every entry into write mode and every end of it, and a `touches_forgotten` line says so each time, with its
        `count` (0 where the table was empty); so the lines at an entry are as many as the `write_mode_began` events, and
        those at an end as many as the `write_mode_ended` ones."""
        number = lambda value: isinstance(value, (int, float)) and not isinstance(value, bool)  # noqa: E731
        whole = lambda value: isinstance(value, int) and not isinstance(value, bool) and value >= 0  # noqa: E731
        trials = [line for line in lines if line.get("kind") == "diag" and line.get("name") == "trial_touch"]
        self.assertEqual(len(trials), 1, "the trial of one start writes one `trial_touch` line\n" + said)
        trial = trials[0]
        self.assertTrue(whole(trial.get("not_judged")), f"the trial's `trial_touch` has no whole `not_judged`: {trial}")
        if trial.get("arrived") is None:
            for name in ("x", "y"):
                self.assertTrue(number(trial.get(name)), f"a judged touch of the trial has no {name}: {trial}")
            self.assertIn(trial.get("lower_left_is_origin"), (0, 1), f"a judged touch says nothing of the origin: {trial}")
        else:
            self.assertEqual(trial["arrived"], 0, f"the trial's `arrived` is for no touch judged: {trial}")
        forgotten = [line for line in lines if line.get("kind") == "diag" and line.get("name") == "touches_forgotten"]
        for line in forgotten:
            self.assertIn(line.get("at"), ("entry", "end"), f"a `touches_forgotten` line has no `at`: {line}")
            self.assertTrue(whole(line.get("count")), f"a `touches_forgotten` line has no whole `count`: {line}")
        events = lambda name: [line for line in lines if line.get("kind") == "event" and line.get("name") == name]  # noqa: E731
        began, ended = events("write_mode_began"), events("write_mode_ended")
        self.assertTrue(began and ended, "the rehearsal wrote no entry into write mode, or no end\n" + said)
        self.assertEqual(
            len([line for line in forgotten if line.get("at") == "entry"]), len(began),
            "the table of touches was not emptied, and said so, at every entry into write mode\n" + said,
        )
        self.assertEqual(
            len([line for line in forgotten if line.get("at") == "end"]), len(ended),
            "the table of touches was not emptied, and said so, at every end of write mode\n" + said,
        )

    def test_s022_w2_a_rehearsal_of_chosen_parts_writes_only_those_parts(self) -> None:
        """W2: `--rehearse --parts 5,3,12`: after the trial the parts named, in the sheet's order, and a part not named
        writes no line; `build.json` has `parts`; the reckoning gives a verdict for the statements whose parts are all
        in the session and `none` for the rest. One more start of a rehearsal, with no part 18 in it and so no kill:
        the unit's tests make at most six rehearsal starts in all, five of statement 22's and this one."""
        built()  # fails here if the build fails
        flags = ["--rehearse", "--parts", "5,3,12", "--session", f"rehearsal-parts-test-{os.getpid()}"]
        plan = start("--plan", *flags, trap=True)
        if plan.stdout.strip() != "rehearsal" or plan.returncode != 0:
            self.fail(
                "no start with `--rehearse` was made, since `--plan --rehearse --parts` printed "
                f"{plan.stdout.strip()[:200]!r} and ended with {plan.returncode}"
            )
        holder = Path(tempfile.mkdtemp(prefix="chineasier-f1-rehearsal-parts-"))
        self.addCleanup(shutil.rmtree, holder, True)
        statuses: list[int] = []
        for attempt in range(1, RETRIES + 2):
            # The watcher of the rehearsal before this one (statement 22's) may still hold the lock for some tens of
            # milliseconds: a start that finds it held is made again after a second, at most ten times.
            with open(holder / f"{attempt}.out", "wb") as out, open(holder / f"{attempt}.err", "wb") as err:
                process = subprocess.Popen(
                    [str(built()), *flags], cwd=tree(), env=environment(True),
                    stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                )
                try:
                    status = process.wait(timeout=LIMIT)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    self.fail(f"the rehearsal of chosen parts did not end within {LIMIT} seconds")
            statuses.append(status)
            self.assertNotEqual(status, TRAP_STATUS, "the rehearsal reached the function on the cursor")
            if status != LOCK_STATUS:
                break
            time.sleep(RETRY_AFTER)
        said = f"statuses {statuses}\nstderr of the last start:\n{(holder / f'{len(statuses)}.err').read_text(errors='replace')[-2000:]}"
        self.assertEqual(statuses[-1], 0, "the rehearsal of chosen parts did not end with 0\n" + said)

        session = tree() / "data" / "harness" / "F.1" / flags[-1]
        build = json.loads((session / "build.json").read_text())
        self.assertIs(build.get("rehearsal"), True)
        self.assertEqual(sorted(build.get("parts", [])), [3, 5, 12], "build.json lacks the list of parts given")
        lines = [json.loads(line) for line in (session / "log.jsonl").read_text().splitlines() if line.strip()]
        parts_written = {line["part"] for line in lines if isinstance(line.get("part"), int)}
        self.assertLessEqual(parts_written, {0, 3, 5, 12}, "a part that was not named wrote a line\n" + said)
        self.assertEqual({3, 5, 12} & parts_written, {3, 5, 12}, "a part that was named wrote no line\n" + said)
        done = {line["part"] for line in lines if line.get("kind") == "done"}
        self.assertEqual(done & {3, 5, 12}, {3, 5, 12}, "a named part has no `done` line\n" + said)
        marks = sorted(
            (line["rx"], line["part"]) for line in lines if line.get("kind") == "mark" and line.get("name") == "start"
            and line["part"] in (3, 5, 12)
        )
        self.assertEqual([part for _, part in marks], [3, 5, 12], "the parts did not run in the sheet's order\n" + said)

        # What the application writes of the form of round five (SESSION.md): the first line of a start has the wall clock
        # (W8); the private path's lines have `state` and `identifier` (W11); a `palm_arrives` has the two identifiers
        # (W5); part 12 writes a `light` line when it has painted a light (`place`, `frame`), a `layout` line with the
        # stage's size and a word's width, and `choice` lines with the six positions in mm (W6).
        number = lambda value: isinstance(value, (int, float)) and not isinstance(value, bool)  # noqa: E731
        firsts = [line for line in lines if line.get("kind") == "diag" and line.get("name") == "start"]
        self.assertTrue(firsts, "no first line of a start (`diag` named `start`)\n" + said)
        for line in firsts:
            self.assertTrue(number(line.get("wall_ms")) and line["wall_ms"] > 1e12, f"a start's first line lacks `wall_ms`: {line}")
        for line in (line for line in lines if line.get("kind") == "contact"):
            self.assertIn("state", line, "a contact line has no `state`")
            self.assertIn("identifier", line, "a contact line has no `identifier`")
        for line in (line for line in lines if line.get("name") == "palm_arrives"):
            self.assertIn("arriving", line)
            self.assertIn("touching", line)
        lights = [line for line in lines if line.get("kind") == "light" and line.get("part") == 12]
        self.assertTrue(lights, "part 12 wrote no `light` line\n" + said)
        for line in lights:
            self.assertIsInstance(line.get("place"), str)
            self.assertTrue(number(line.get("frame")), f"a `light` line has no frame: {line}")
        layouts = [line for line in lines if line.get("kind") == "layout" and line.get("part") == 12]
        self.assertTrue(layouts, "part 12 wrote no `layout` line\n" + said)
        for line in layouts:
            for name in ("stage_width_pt", "stage_height_pt", "word_width_mm"):
                self.assertTrue(number(line.get(name)), f"a `layout` line of part 12 lacks {name}: {line}")
        choices = [line for line in lines if line.get("kind") == "choice" and line.get("part") == 12]
        self.assertTrue(choices, "part 12 wrote no `choice` line\n" + said)
        for line in choices:
            for name in ("target_x_mm", "target_y_mm", "first_x_mm", "first_y_mm"):
                self.assertTrue(number(line.get(name)), f"a `choice` line lacks {name}: {line}")
            if line.get("chosen"):
                for name in ("lift_x_mm", "lift_y_mm"):
                    self.assertTrue(number(line.get(name)), f"a `choice` line that chose lacks {name}: {line}")

        self.round5_trial_and_table(lines, said)

        results = holder / "results"
        reckoned = subprocess.run(
            [sys.executable, str(RECKON), str(session), str(results)],
            cwd=holder, capture_output=True, text=True, timeout=120, check=False,
        )
        text = f"status {reckoned.returncode}\nstdout:\n{reckoned.stdout[-3000:]}\nstderr:\n{reckoned.stderr[-1000:]}"
        self.assertEqual(reckoned.returncode, 0, text)
        for statement in range(1, 19):
            if statement in (5, 12):
                self.assertRegex(reckoned.stdout, rf"(?m)^s{statement:03d} (holds|fails)\b", text)
            else:
                self.assertRegex(reckoned.stdout, rf"(?m)^s{statement:03d} none\b", text)
        written = [p for p in results.rglob("*") if p.is_file()] if results.exists() else []
        self.assertEqual(written, [], "the reckoning wrote a file for a rehearsal\n" + text)


if __name__ == "__main__":
    sys.exit(unittest.main())
