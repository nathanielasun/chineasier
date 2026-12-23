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
statements 1 to 18 and (round seven, N7) 23, and write no file. Round seven also makes one more start, of `--rehearse --parts 19`, for
statement 20's last line (N10): seven rehearsal starts at most in all, five of statement 22's whole rehearsal, one of chosen parts
(W2) and this one.

Round eight (R8) adds no start: the log of the whole rehearsal is read for the key F (the made-up hand presses it so that each value of the force
taken as full is kept at a Return, and the page's redraw is logged) and for forces from 0 to 400. As statement 22 is, it is slow and is run with the
display awake and the screen unlocked (N17).

After the stage's slow gate (SESSION.md, "A rehearsal's window stands aside") a rehearsal's window stands aside, so that the
owner's windows cannot cover it. No start is added: the two tests of statement 22 read in the log of their own rehearsal that
each start wrote the `window_aside` line of its placing, before any line of a part other than 0, that every `window_aside` line
reads back a window that takes no key, floats on every Space and has no title bar, with a `seen` above 0 and not over the bound,
that none says `moved` or `refused`, that there is one after a change of size, that no `stray` line is of a key, and, in the
whole rehearsal, that the move of part 16 was played. They hold the sizes too: each `kept` line is 960 by 600, 1,000 by 640 or the
fitted size of its start's placing, at least one is 960 by 600, and in the whole rehearsal the one after the key R has the size
that R's rule gives. A page that was hidden does not fail a test by itself; but where the log
holds a `page_hidden` line, every failure of each of the three tests that make a rehearsal says so first, since such a failure
alone does not say that the harness is at fault. Where the log holds a `window_aside` line that says `moved` or `refused`, or
one with nothing seen (`seen_width` or `seen_height` 0 or null), every such failure names those lines before anything else, since
they say its cause.

The output of a start goes to files, not to pipes: the watcher is a process of its own that outlives a
killed application, and would hold a pipe open.
"""

from __future__ import annotations

import functools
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
CORNER_BOUND = 26  # points: neither side of `seen` is over it (SESSION.md, "A rehearsal's window stands aside")
LEAST_SIZE = (960, 600)  # the size that `set_window` with `least` asks for, in points (the same section)
R_SIZE = (1000, 640)  # the size the key R sets from a window over R_FROM_OVER wide (the same section)
R_FROM_OVER = 1050
SIZE_TOLERANCE = 0.5  # points, on each of a `window_aside` line's `width` and `height`


def diag_lines(log_file: Path | None, name: str) -> list[tuple[int, dict]]:
    """The log's `diag` lines of one name, each with its line number counted from 1. None where there is no log to read. A
    line that cannot be read is passed over here: the test that reads the log says so itself."""
    if log_file is None or not log_file.is_file():
        return []
    found = []
    for number, text in enumerate(log_file.read_text(errors="replace").splitlines(), 1):
        try:
            line = json.loads(text)
        except ValueError:
            continue
        if isinstance(line, dict) and line.get("kind") == "diag" and line.get("name") == name:
            found.append((number, line))
    return found


def hidden_sentence(log_file: Path | None) -> str:
    """What a failure says where the rehearsal's page was hidden: how often, and in which part first. Empty where the log
    holds no `page_hidden` line, or there is no log to read."""
    hidden = [line for _, line in diag_lines(log_file, "page_hidden")]
    if not hidden:
        return ""
    return (
        f"THE PAGE WAS HIDDEN {len(hidden)} time(s), first in part {hidden[0].get('part')} (tag {hidden[0].get('tag', '')!r}): "
        "make the rehearsal again with the display on and the screen unlocked. This alone does not say that the harness is at "
        "fault."
    )


def window_sentence(log_file: Path | None) -> str:
    """What a failure says where a `window_aside` line of the log says that the window was moved or refused, or that nothing of
    it was seen: how many such lines there are, and the first three of them. Empty where there is none."""
    told = [
        (number, line)
        for number, line in diag_lines(log_file, "window_aside")
        if line.get("placed") in ("moved", "refused") or any(line.get(side) in (0, None) for side in ("seen_width", "seen_height"))
    ]
    if not told:
        return ""
    printed = "".join(
        f"\nline {number} of the log: {json.dumps(line, sort_keys=True, ensure_ascii=False)[:600]}" for number, line in told[:3]
    )
    return (
        f"THE REHEARSAL'S WINDOW: {len(told)} `window_aside` line(s) say that it was moved or refused, or that nothing of it was "
        f"seen; the first {len(told[:3])}:{printed}"
    )


def hidden_said_first(test):
    """Puts `window_sentence` and then `hidden_sentence`, each where it is not empty, at the head of every failure of a test
    that makes a rehearsal; the test names the log it reads in `self.rehearsal_log`."""

    @functools.wraps(test)
    def run(self: unittest.TestCase) -> None:
        self.rehearsal_log = None
        try:
            test(self)
        except self.failureException as error:
            head = [say for say in (window_sentence(self.rehearsal_log), hidden_sentence(self.rehearsal_log)) if say]
            if head:
                error.args = ("\n".join([*head, str(error)]),)
            raise

    return run


class Rehearsal(unittest.TestCase):
    @hidden_said_first
    def test_s022_a_rehearsal_goes_through_every_part_and_the_reckoning_judges_all_nineteen(self) -> None:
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
        self.rehearsal_log = tree() / "data" / "harness" / "F.1" / name / "log.jsonl"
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
                # 0 is the end; a positive status that is not 0 is a late part (4), a window that could not be kept aside (5),
                # or a start that could not be made or could not go on.
                break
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
        # Round seven, N1 and N7: "every statement" is now the eighteen and 23 (the reckoning's nineteen lines), so a rehearsal
        # that plays no part 19, or plays it without the strokes that 30 kept ones need, gives 23 `none` and fails here.
        for statement in [*range(1, 19), 23]:
            self.assertRegex(
                done.stdout, rf"(?m)^s{statement:03d} (holds|fails)\b",
                f"statement {statement} has neither holds nor fails\n{reckoned}",
            )
            self.assertNotRegex(done.stdout, rf"(?m)^s{statement:03d} none\b", reckoned)
        written = [p for p in results.rglob("*") if p.is_file()] if results.exists() else []
        self.assertEqual(written, [], "the reckoning wrote a file for a rehearsal\n" + reckoned)
        lines = [json.loads(line) for line in (session / "log.jsonl").read_text().splitlines() if line.strip()]
        self.window_aside_held(lines, reckoned, whole=True)
        self.round7_part_19(lines, reckoned)
        self.round8_the_force_taken_as_full(lines, reckoned)
        self.round7_one_rule(session, holder, reckoned)

    def round7_part_19(self, lines: list[dict], said: str) -> None:
        """N7, statement 22's round seven: the log of the whole rehearsal holds part 19's lines (SESSION.md, "Part 19 is played
        too"): a `layout` line and a `clock` line, `brush` lines, at least one `brush_set` and one `brush_clear`, a `brush_kept`
        line for each of the steps 1 to 9, `ink` lines, and at least 30 strokes kept in all."""
        of = lambda kind: [line for line in lines if line.get("kind") == kind and line.get("part") == 19]  # noqa: E731
        for kind in ("layout", "clock", "brush", "brush_set", "brush_clear", "ink"):
            self.assertTrue(of(kind), f"the rehearsal's part 19 wrote no `{kind}` line\n" + said)
        kept = of("brush_kept")
        self.assertEqual(sorted(line.get("step") for line in kept), list(range(1, 10)), "a `brush_kept` line for each step 1 to 9\n" + said)
        self.assertGreaterEqual(sum(line.get("strokes", 0) for line in kept), 30, "fewer than 30 strokes kept\n" + said)
        self.assertEqual(
            "".join(line.get("char", "?") for line in sorted(kept, key=lambda line: line["step"])), "十三小口日永好我",
            "the steps' characters in the form's order, and an empty one for the ninth\n" + said,
        )

    def round8_the_force_taken_as_full(self, lines: list[dict], said: str) -> None:
        """R8 (SESSION.md, "Part 19 is played too", round eight): the made-up hand presses F as it presses the other keys, and its
        forces run from 0 to 400. Read in the log of the whole rehearsal that the test already makes; it is slow, and is made with the
        display awake and the screen unlocked (N17), so that the page's redraw is painted."""
        of = lambda kind: [line for line in lines if line.get("kind") == kind and line.get("part") == 19]  # noqa: E731
        cycle = {120: 200, 200: 320, 320: 120}
        sets = of("brush_set")
        before, presses = 120, 0  # R11: the part starts at 120, so the first press gives 200, then 320, then 120
        for line in sets:
            self.assertIn(line.get("full"), cycle, f"a `brush_set` line without a `full` of 120, 200 or 320: {line}\n" + said)
            if line["full"] != before:
                self.assertEqual(line["full"], cycle[before], f"F moved `full` from {before} to {line['full']}, not to the next\n" + said)
                presses += 1
            before = line["full"]
        self.assertGreaterEqual(presses, 2, "the rehearsal pressed F fewer than twice, so a value of `full` cannot have been kept\n" + said)
        kept = {line.get("full") for line in of("brush_kept")}
        self.assertEqual(kept & set(cycle), set(cycle), f"each `full` is kept at a Return at least once; kept: {sorted(map(str, kept))}\n" + said)
        brush = of("brush")
        self.assertEqual({line.get("full") for line in brush}, set(cycle), "the `brush` lines hold each of the three values of `full`\n" + said)
        forces = [line["force"] for line in brush if isinstance(line.get("force"), (int, float)) and line["force"] != -1]
        self.assertTrue(forces, "no `brush` line has a force\n" + said)
        self.assertLessEqual(min(forces), 10, "the made-up hand's forces do not reach down to 0 (the hair)\n" + said)
        self.assertGreaterEqual(max(forces), 400, "the made-up hand's forces do not reach up to 400\n" + said)
        gs = [line["g"] for line in brush if isinstance(line.get("g"), (int, float))]
        # R12: the bar is 0.05 (it was 0.3, which a merely thin stroke met): the made-up force is held at 2 over the last three samples of one
        # stroke in three, so the hair is drawn. FAILS on the build at ed49e06, whose forces fall to 2 at the last sample only.
        self.assertLess(min(gs), 0.05, "no point is drawn at the hair: the least g among the `brush` lines is not under 0.05\n" + said)
        by_stroke: dict[object, list[dict]] = {}
        for line in brush:
            by_stroke.setdefault(line.get("stroke"), []).append(line)
        held = False
        for points in by_stroke.values():
            run = 0
            for line in sorted(points, key=lambda row: row.get("t", 0)):
                run = run + 1 if isinstance(line.get("force"), (int, float)) and 0 <= line["force"] <= 2 else 0
                held = held or run >= 3
        self.assertTrue(held, "no stroke has three `brush` lines in a row with a force of at most 2: the made-up force is not held at 2\n" + said)
        self.assertGreater(max(gs), 0.5, "no point is drawn broad\n" + said)
        redrawn = of("brush_redrawn")
        self.assertTrue(redrawn, "F was pressed with no stroke on the stage each time: no `brush_redrawn` line\n" + said)
        per_redraw: dict[object, set] = {}
        for line in redrawn:
            self.assertIsInstance(line.get("redraw"), int, f"`redraw` is not a whole number: {line}")
            self.assertTrue(1 <= line["redraw"] <= presses, f"`redraw` {line['redraw']} is outside 1 to {presses} presses\n" + said)
            self.assertIn(line.get("full"), cycle)
            for name in ("g", "g_full", "x", "y", "stroke", "force"):
                self.assertIn(name, line, f"a `brush_redrawn` line without {name}: {line}")
            per_redraw.setdefault(line["redraw"], set()).add(line["full"])
        for number, values in per_redraw.items():
            self.assertEqual(len(values), 1, f"redraw {number} has more than one `full`: {sorted(values)}\n" + said)

    def round7_one_rule(self, session: Path, holder: Path, said: str) -> None:
        """N7: the rehearsal's session, with the rehearsal's flag taken out of a copy of its `build.json`, is reckoned for
        statement 23 with `g_mismatch` 0: the application's `g` and the reckoning's are one rule. Round eight: the count is over the page's `brush_redrawn`
        lines as well as the `brush` lines, so the page's rule is the same rule too."""
        copy = holder / "copy"
        shutil.copytree(session, copy)
        build = json.loads((copy / "build.json").read_text())
        build.pop("rehearsal", None)
        (copy / "build.json").write_text(json.dumps(build))
        results = holder / "results-of-the-copy"
        done = subprocess.run(
            [sys.executable, str(RECKON), str(copy), str(results)],
            cwd=holder, capture_output=True, text=True, timeout=120, check=False,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        result = results / "s023.json"
        self.assertTrue(result.is_file(), "the copy's reckoning wrote no s023.json\n" + done.stdout[-2000:] + said)
        self.assertEqual(json.loads(result.read_text())["numbers"]["g_mismatch"], 0, "the application's g and the reckoning's differ\n" + said)

    def window_aside_held(self, lines: list[dict], said: str, whole: bool) -> None:
        """Statement 22's clause on the window (SESSION.md, "A rehearsal's window stands aside" and "The lines of a
        rehearsal's window and page"), read in the log of a rehearsal that the test already makes. Each start has one line of
        the placing, between its `start` line and the next, before the first line of a part other than 0; every `window_aside`
        line reads back the window as it is to be and a `seen` above 0 and not over the bound; none says `moved` or `refused`;
        every `kept` line has one of the three sizes the form allows (960 by 600, 1,000 by 640, or the fitted size, which is the
        size on the placing's line of the same start), and at least one is 960 by 600, since parts 11 and 12 ask for `least`
        (the rehearsal of parts 5, 3 and 12 has part 12); no `stray` line is of a key; and in a `whole` rehearsal the move of
        part 16 is played, with the pointer parked again after it, and the size after the key R is the one R's rule gives from
        the size before it. A failure names the line of the log, counted from 1, and prints it."""
        of = lambda name: [(i, line) for i, line in enumerate(lines) if line.get("kind") == "diag" and line.get("name") == name]  # noqa: E731
        printed = lambda i: f"line {i + 1} of the log: {json.dumps(lines[i], sort_keys=True, ensure_ascii=False)[:600]}"  # noqa: E731
        number = lambda value: isinstance(value, (int, float)) and not isinstance(value, bool)  # noqa: E731
        size = lambda i: (lines[i]["width"], lines[i]["height"])  # noqa: E731
        near = lambda i, wanted: all(abs(got - want) <= SIZE_TOLERANCE for got, want in zip(size(i), wanted))  # noqa: E731

        asides = of("window_aside")
        self.assertTrue(asides, "the log has no `window_aside` line: no start wrote that its window stood aside\n" + said)
        for i, line in asides:
            self.assertNotIn(
                line.get("placed"), ("moved", "refused"),
                f"the window was moved by something else than the harness, or refused\n{printed(i)}\n{said}",
            )
            self.assertIn(line.get("placed"), ("aside", "kept"), f"`placed` is none of the four of the form\n{printed(i)}\n{said}")
            for field, wanted in (("level", "floating"), ("focusable", 0), ("spaces", "all"), ("titled", 0)):
                value = line.get(field)
                self.assertTrue(
                    value == wanted and not isinstance(value, bool),
                    f"`{field}` is read back as {value!r}, not {wanted!r}\n{printed(i)}\n{said}",
                )
            for field in ("left", "top", "width", "height"):
                self.assertTrue(number(line.get(field)), f"the line has no number `{field}`\n{printed(i)}\n{said}")
            for field in ("seen_width", "seen_height"):
                value = line.get(field)
                self.assertTrue(
                    number(value) and 0 < value <= CORNER_BOUND,
                    f"`{field}` is {value!r}: `seen` is to be above 0 and at most {CORNER_BOUND} on each side\n{printed(i)}\n{said}",
                )

        starts = [i for i, _ in of("start")]
        self.assertTrue(starts, "the log has no first line of a start\n" + said)
        self.assertEqual(starts[0], 0, f"the log's first line is not the first line of a start\n{printed(0)}\n{said}")
        for start_at, end in zip(starts, [*starts[1:], len(lines)]):
            placings = [i for i, line in asides if start_at < i < end and line.get("placed") == "aside"]
            self.assertEqual(
                len(placings), 1,
                f"{len(placings)} lines of a placing, not one, between this start's first line and the next start's\n"
                f"{printed(start_at)}\n" + "".join(printed(i) + "\n" for i in placings) + said,
            )
            placing = placings[0]
            self.assertEqual(lines[placing].get("part"), 0, f"the line of the placing is not of part 0\n{printed(placing)}\n{said}")
            fitted = size(placing)
            for i, line in asides:
                if start_at < i < end and line.get("placed") == "kept":
                    self.assertTrue(
                        any(near(i, wanted) for wanted in (LEAST_SIZE, R_SIZE, fitted)),
                        f"the size of a `kept` line is none of {LEAST_SIZE}, {R_SIZE} and the fitted size {fitted} of this start's "
                        f"placing\n{printed(i)}\n{printed(placing)}\n{said}",
                    )
            earlier = [i for i, _ in asides if start_at < i < placing]
            self.assertFalse(earlier, f"a `window_aside` line stands before the placing's\n{printed(earlier[0] if earlier else 0)}\n{said}")
            other = next((i for i in range(start_at, end) if lines[i].get("part") not in (None, 0)), None)
            if other is not None:
                self.assertLess(
                    placing, other,
                    f"a line of a part other than 0 stands before the line of the placing\n{printed(other)}\n{printed(placing)}\n{said}",
                )

        kept = [i for i, line in asides if line.get("placed") == "kept"]
        self.assertTrue(
            any(near(i, LEAST_SIZE) for i in kept),
            f"no `window_aside` line with `placed` `kept` is {LEAST_SIZE[0]} by {LEAST_SIZE[1]}, though part 12 asks for the "
            f"least window; the {len(kept)} `kept` lines:\n" + "".join(printed(i) + "\n" for i in kept) + said,
        )
        for i, line in of("stray"):
            self.assertNotEqual(
                line.get("input"), "key",
                f"a real key reached the page: the window was to take none\n{printed(i)}\n{said}",
            )
        if not whole:
            return
        event = lambda i, name: lines[i].get("kind") == "event" and lines[i].get("name") == name  # noqa: E731
        moves = [i for i in range(len(lines)) if event(i, "window_changed") and lines[i].get("change") == "move"]
        self.assertTrue(moves, "no `window_changed` line of the move of part 16\n" + said)
        for i in moves:
            value = lines[i].get("played")
            self.assertTrue(
                value == 1 and not isinstance(value, bool),
                f"the move was not played: its `window_changed` line has no `played` 1\n{printed(i)}\n{said}",
            )
            self.assertTrue(
                any(
                    event(j, "reparked") and lines[j].get("why") == "moved" and lines[j].get("tag") == "move"
                    for j in range(i + 1, len(lines))
                ),
                f"no `reparked` line (`why` `moved`, tag `move`) follows the played move\n{printed(i)}\n{said}",
            )
        resizes = [i for i in range(len(lines)) if event(i, "window_changed") and lines[i].get("change") == "resize"]
        self.assertTrue(resizes, "no `window_changed` line of the change of size of part 16\n" + said)
        for i in resizes:
            start_at = max(j for j in starts if j < i)
            end = next((j for j in starts if j > i), len(lines))
            before = [j for j, _ in asides if start_at < j < i]
            after = [j for j, _ in asides if i < j < end]
            self.assertTrue(before, f"no `window_aside` line stands before the key R in its start\n{printed(i)}\n{said}")
            self.assertTrue(after, f"no `window_aside` line follows the key R in its start\n{printed(i)}\n{said}")
            self.assertEqual(
                lines[after[0]].get("placed"), "kept",
                f"the first `window_aside` line after the key R is not `kept`\n{printed(i)}\n{printed(after[0])}\n{said}",
            )
            placing = next(j for j, line in asides if start_at < j < end and line.get("placed") == "aside")
            wanted = R_SIZE if lines[before[-1]]["width"] > R_FROM_OVER else size(placing)
            self.assertTrue(
                near(after[0], wanted),
                f"after the key R the window is not {wanted[0]} by {wanted[1]}, which R's rule gives from the size before it\n"
                f"{printed(before[-1])}\n{printed(i)}\n{printed(after[0])}\n{said}",
            )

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

    @hidden_said_first
    def test_s022_w2_a_rehearsal_of_chosen_parts_writes_only_those_parts(self) -> None:
        """W2: `--rehearse --parts 5,3,12`: after the trial the parts named, in the sheet's order, and a part not named
        writes no line; `build.json` has `parts`; the reckoning gives a verdict for the statements whose parts are all
        in the session and `none` for the rest. One more start of a rehearsal, with no part 18 in it and so no kill:
        the unit's tests make at most seven rehearsal starts in all, five of statement 22's whole rehearsal, this one
        and one of statement 20's (of part 19), a start that found the lock held and was made again not counted."""
        built()  # fails here if the build fails
        flags = ["--rehearse", "--parts", "5,3,12", "--session", f"rehearsal-parts-test-{os.getpid()}"]
        self.rehearsal_log = tree() / "data" / "harness" / "F.1" / flags[-1] / "log.jsonl"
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
        self.window_aside_held(lines, said, whole=False)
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
        # Round seven: the list has no part 19, so 23 is `none` with the other sixteen (N1, N7); "all" is nineteen lines.
        for statement in [*range(1, 19), 23]:
            if statement in (5, 12):
                self.assertRegex(reckoned.stdout, rf"(?m)^s{statement:03d} (holds|fails)\b", text)
            else:
                self.assertRegex(reckoned.stdout, rf"(?m)^s{statement:03d} none\b", text)
        written = [p for p in results.rglob("*") if p.is_file()] if results.exists() else []
        self.assertEqual(written, [], "the reckoning wrote a file for a rehearsal\n" + text)


    @hidden_said_first
    def test_s020_n10_a_rehearsal_of_part_19_ends_with_the_session_folders_full_path_as_its_last_line(self) -> None:
        """N10: the last line of the application's standard output at its own exit is the session folder's absolute path and
        nothing else. A rehearsal of part 19 alone (no part 18, so no kill) is the start; it ends with 0 and its session is
        reckoned for 23, which `--parts 19` alone gives a verdict (N1)."""
        built()  # fails here if the build fails
        name = f"rehearsal-n10-test-{os.getpid()}"
        flags = ["--rehearse", "--parts", "19", "--session", name]
        self.rehearsal_log = tree() / "data" / "harness" / "F.1" / name / "log.jsonl"
        plan = start("--plan", *flags, trap=True)
        if plan.stdout.strip() != "rehearsal" or plan.returncode != 0:
            self.fail(f"no start was made, since `--plan --rehearse --parts 19` printed {plan.stdout.strip()[:200]!r} and ended with {plan.returncode}")
        holder = Path(tempfile.mkdtemp(prefix="chineasier-f1-rehearsal-n10-"))
        self.addCleanup(shutil.rmtree, holder, True)
        statuses: list[int] = []
        for attempt in range(1, RETRIES + 2):
            with open(holder / f"{attempt}.out", "wb") as out, open(holder / f"{attempt}.err", "wb") as err:
                process = subprocess.Popen(
                    [str(built()), *flags], cwd=tree(), env=environment(True), stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                )
                try:
                    status = process.wait(timeout=LIMIT)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                    self.fail(f"the rehearsal of part 19 did not end within {LIMIT} seconds")
            statuses.append(status)
            self.assertNotEqual(status, TRAP_STATUS, "the rehearsal reached the function on the cursor")
            if status != LOCK_STATUS:
                break
            time.sleep(RETRY_AFTER)
        written = (holder / f"{len(statuses)}.out").read_text(errors="replace")
        said = f"statuses {statuses}\nstdout:\n{written[-2000:]}"
        self.assertEqual(statuses[-1], 0, "the rehearsal of part 19 did not end with 0\n" + said)
        session = tree() / "data" / "harness" / "F.1" / name
        last = written.rstrip("\n").split("\n")[-1]
        self.assertEqual(last, str(session), "the last line is not the session folder's full path\n" + said)
        self.assertTrue(Path(last).is_absolute() and Path(last).is_dir(), said)
        done = subprocess.run(
            [sys.executable, str(RECKON), str(session), str(holder / "results")],
            cwd=holder, capture_output=True, text=True, timeout=120, check=False,
        )
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(done.stdout, r"(?m)^s023 (holds|fails)\b", done.stdout)
        for statement in range(1, 19):
            self.assertRegex(done.stdout, rf"(?m)^s{statement:03d} none\b", done.stdout)


if __name__ == "__main__":
    sys.exit(unittest.main())
