"""Statement 22: a rehearsal goes through every part of a session without a hand and without the cursor.

Slow. The harness is built as in statement 20 (the build and the copy of the tree are shared with
test_build.py). The test then makes exactly these starts of `f1-harness`, and no other:

1. `--plan --rehearse`, which reads its arguments and ends. If it does not print `rehearsal` and end with
   0 (a build that does not know the flag refuses it), nothing more is started.
2. `--rehearse --session NAME`, with `F1_CURSOR_TRAP=1` in its environment, each with a timeout of four
   minutes, again after each end by a signal (a planned kill of part 18) and at most five times in all.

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
import unittest
from pathlib import Path

from f1 import RECKON
from test_build import TRAP_STATUS, built, environment, start, tree

LOCK_STATUS = 75
LIMIT = 4 * 60  # seconds, for each start
MOST = 5  # starts in all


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
        for number in range(1, MOST + 1):
            with open(holder / f"{number}.out", "wb") as out, open(holder / f"{number}.err", "wb") as err:
                process = subprocess.Popen(
                    [str(built()), "--rehearse", "--session", name], cwd=tree(), env=environment(True),
                    stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                )
                try:
                    status = process.wait(timeout=LIMIT)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    self.fail(f"start {number} of the rehearsal did not end within {LIMIT} seconds; statuses {statuses}")
            standard_error = (holder / f"{number}.err").read_text(errors="replace")[-2000:]
            said = f"statuses {statuses + [status]}\nstderr of the last start:\n{standard_error}"
            statuses.append(status)
            self.assertNotEqual(status, TRAP_STATUS, "the rehearsal reached the function on the cursor\n" + said)
            if status == LOCK_STATUS:
                self.fail(
                    "the lock is held and a session may be running: the rehearsal was not started again\n" + said
                )
            if status >= 0:
                break  # 0 is the end; a positive status that is not 0 is a part that did not come to its end
        self.assertEqual(statuses[-1], 0, f"the last start did not end with 0 (a status below 0 is a signal)\n{said}")

        session = tree() / "data" / "harness" / "F.1" / name
        self.assertTrue((session / "log.jsonl").is_file(), f"the rehearsal left no log at {session}\n{said}")
        build = json.loads((session / "build.json").read_text())
        self.assertIs(build.get("rehearsal"), True, "build.json does not say that this is a rehearsal")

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


if __name__ == "__main__":
    sys.exit(unittest.main())
