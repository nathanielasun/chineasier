"""What the tests of unit F.1 share: made-up sessions in the form of harness/F.1/SESSION.md, and
a call of the reckoning on them.

Python's standard library alone. Nothing here starts the application or touches the pointer:
a session is a few lines of JSON written to a temporary folder outside the tree.

The pad of every made-up session is 128 by 64 mm, and positions are multiples of 1/128, so
that every distance in mm is exact and equal speeds are equal to the last bit.
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HARNESS = ROOT / "harness" / "F.1"
RECKON = HARNESS / "reckon.py"
COMMIT = "f1" * 20  # a commit that no real result has
W, H = 128.0, 64.0
X0 = 0.25  # 32 mm from the left

ANSWERS = {
    "s006_seen": 0,
    "s008_lag": 0,
    "s009_trial_alert_heard": 1,
    "s009_alert_sounded": 0,
    "s015_seen": 0,
    "s016_flash": 0,  # the answer before round five; nothing reads it now (W7)
    "s016_flash_move": 0,
    "s016_flash_resize": 0,
    "s016_flash_full_in": 0,
    "s016_flash_full_out": 0,
    "s017_seen_moving": 1,
    "s018_ring_seen_moving": 1,
    "s018_stroke_seen_moving": 1,
    "s018_unplanned1_seen_moving": 1,
}

STAT1 = [
    "moving_share_pressed",
    "median_light",
    "median_normal",
    "median_firm",
    "firm_light_ratio",
    "firm_above_p80_share",
    "roughness_light",
    "roughness_normal",
    "roughness_firm",
    "spread_light",
    "spread_normal",
    "spread_firm",
    "rank_corr_light",
    "rank_corr_normal",
    "rank_corr_firm",
    "median_slow_light",
    "median_slow_normal",
    "median_slow_firm",
    "median_fast_light",
    "median_fast_normal",
    "median_fast_firm",
    "raw_min",
    "raw_max",
]
PLACES = ["NW", "N", "NE", "E", "SE", "S", "SW", "W"]


def snapshot(folder: Path) -> dict[str, tuple[int, int]]:
    """Every file under a folder with its size and time, leaving out what a build leaves."""
    found: dict[str, tuple[int, int]] = {}
    for where, folders, files in os.walk(folder):
        folders[:] = [name for name in folders if name not in ("target", "node_modules", "__pycache__")]
        for name in files:
            path = Path(where) / name
            status = path.stat()
            found[str(path.relative_to(folder))] = (status.st_size, status.st_mtime_ns)
    return found


class Log:
    """The lines of a made-up session."""

    def __init__(self) -> None:
        self.rows: list[dict] = []
        self.strokes = 0
        self.scans = 0
        self.open: set[int] = set()  # parts that `lines()` gives no `done` line (left in their middle)
        self.current = 0  # the start that `put` writes in: 0 is the one before any first line
        self.owner: dict[int, int] = {}  # id of a row -> its start; a row put by hand with `rows.append` is in 0
        self.heads: set[int] = set()  # ids of the first lines of starts
        self.left_in: set[tuple[int, int]] = set()  # (start, part): left in its middle in that start only
        # With `windows` (the default) `lines()` holds the pad over the whole of each start: a `write_mode_began` before
        # its first line and a `write_mode_ended` after its last, as every contact that the reckoning reads stands
        # between the two (SESSION.md, "The lines that are read"). A test of that rule sets it False and puts its own.
        self.windows = True

    def put(self, kind: str, rx: float, t: float | None = None, **fields: object) -> None:
        row: dict = {"kind": kind, "t": rx if t is None else t, "rx": rx}
        row.update(fields)
        self.rows.append(row)
        self.owner[id(row)] = self.current

    def begin(self, rx: float, pid: int = 4242) -> "Log":
        """A new start of the application: its first line, `diag` with `name` `start`, as SESSION.md has it, at
        `rx` (which may be smaller than the lines of the start before: the machine was restarted). The lines
        put after it are the start's, and `lines()` keeps the starts in the order they were begun."""
        self.current += 1
        self.put("diag", rx, part=0, name="start", pid=pid, commit=COMMIT, dirty=False, rehearsal=0)
        self.heads.add(id(self.rows[-1]))
        return self

    def left(self, *parts: int) -> "Log":
        """Leave out the `done` line of these parts in the current start alone: left in their middle there."""
        self.left_in.update((self.current, part) for part in parts)
        return self

    def extend(self, rows: list[dict], shift: float = 0, skip: tuple[str, ...] = ("device", "done")) -> "Log":
        """Copies of other rows (a made-up session's), their times moved by `shift`, in the current start."""
        for row in rows:
            if row["kind"] in skip:
                continue
            copy = {k: v for k, v in row.items() if k not in ("kind", "t", "rx")}
            self.put(row["kind"], row["rx"] + shift, row["t"] + shift, **copy)
        return self

    def devices(
        self, width: float = W, height: float = H, private: tuple[float, float] = (12800, 6400)
    ) -> "Log":
        """The documented device in mm, the private one as the framework gave it (no unit, never read)."""
        self.put("device", 0, path="documented", width_mm=width, height_mm=height)
        self.put("device", 0, path="private", width=private[0], height=private[1])
        return self

    def start(self, part: int, rx: float) -> "Log":
        """The mark of a part begun from its beginning."""
        self.put("mark", rx, part=part, name="start")
        return self

    def note(self, part: int, rx: float, wait: str = "proceed") -> "Log":
        """A wait that the owner passed by the key of the foot of the screen. The default is the wait that
        carries on as Return does and changes nothing (SESSION.md, the convention on a finished part)."""
        self.put("note", rx, part=part, wait=wait)
        return self

    def done(self, part: int, rx: float) -> "Log":
        """A `done` line written by hand, where `lines()` is not to put it after the part's last line."""
        self.put("done", rx, part=part)
        return self

    def unfinished(self, *parts: int) -> "Log":
        """Leave out the `done` line that `lines()` gives each part: these parts were left in their middle."""
        self.open.update(parts)
        return self

    def pass_key(self, part: int, rx: float, wait: str) -> "Log":
        """What the application writes when the owner presses the pass key (P) in `part` at a wait: the
        native path's `nativekey` and the page's `pagekey` lines (a press and a release) of `KeyP`, then the
        `note` that names the wait. The `done` line, if the part is then finished, is `lines()`'s."""
        self.put("nativekey", rx, rx - 2, part=part, code="KeyP", repeat=0, shift=0)
        self.put("pagekey", rx + 0.25, part=part, code="KeyP", down=1, page_t=rx + 0.125)
        self.put("pagekey", rx + 0.5, part=part, code="KeyP", down=0, page_t=rx + 0.375)
        return self.note(part, rx + 0.75, wait)

    def hold(self, rx: float, part: int = 0, **fields: object) -> "Log":
        """The pad taken: a `write_mode_began` event, in the current start."""
        self.put("event", rx, part=part, name="write_mode_began", **fields)
        return self

    def release(self, rx: float, part: int = 0, asked: int = 1, cause: str = "end", **fields: object) -> "Log":
        """The pad given back: a `write_mode_ended` event, in the current start."""
        self.put("event", rx, part=part, name="write_mode_ended", asked=asked, cause=cause, **fields)
        return self

    def rawscan(self, part: int, tag: str, rx: float, count: int = 1, pressure: float = 1000.0) -> "Log":
        """A scan of the raw-only reader: `count` records, each with `pressure` (a value no real session
        has, so that a reckoning that read it would show) at byte 52 and twice it at byte 48."""
        record = bytearray(96)
        struct.pack_into("<f", record, 48, 2 * pressure)
        struct.pack_into("<f", record, 52, pressure)
        self.put(
            "rawscan", rx, part=part, tag=tag, count=count, cb_time=rx / 1000, cb_frame=7, raw=(record.hex() * count),
        )
        return self

    def new_stroke(self) -> int:
        self.strokes += 1
        return self.strokes

    def times(self, count: int, t0: float, dt: float, dts: list[float] | None) -> list[float]:
        gaps = dts if dts is not None else [dt] * (count - 1)
        out = [t0]
        for gap in gaps:
            out.append(out[-1] + gap)
        return out

    def touch_stroke(
        self,
        part: int,
        tag: str,
        steps: list[int],
        t0: float = 1000,
        dt: float = 10,
        dts: list[float] | None = None,
        x0: float = X0,
        y: float = 0.5,
        own: float = 0,
        t_dts: list[float] | None = None,
        end: str = "up",
        fingers: int = 1,
        resting: int = 0,
        resting_after: int = 0,
        stray: int = 0,
        pen: int | None = None,
    ) -> int:
        """A stroke of the documented path: a sample for each position, `steps` mm apart. The `rx` of the
        samples are `dt` or `dts` apart and `t` is `own` after `rx`, unless `t_dts` gives the gaps of `t`."""
        sid = self.new_stroke()
        cumulative = [0]
        for step in steps:
            cumulative.append(cumulative[-1] + step)
        times = self.times(len(cumulative), t0, dt, dts)
        own_times = [rx + own for rx in times]
        if t_dts is not None:
            own_times = self.times(len(cumulative), t0 + own, dt, t_dts)
        for i, (mm, rx) in enumerate(zip(cumulative, times)):
            phase = "down" if i == 0 else (end if i == len(cumulative) - 1 else "move")
            extra = {"stray": stray} if stray else {}
            if pen is not None:
                extra["pen"] = pen
            self.put(
                "touch", rx, own_times[i], part=part, tag=tag, phase=phase, stroke=sid,
                x=x0 + mm / W, y=y, resting=resting if i == 0 else resting_after, fingers=fingers, **extra,
            )
        return sid

    def contact_stroke(
        self,
        part: int,
        tag: str,
        pressures: list[float],
        steps: list[int] | None = None,
        t0: float = 1000,
        dt: float = 10,
        dts: list[float] | None = None,
        x0: float = X0,
        y: float = 0.5,
        role: str | None = None,
        xs: list[float] | None = None,
        floats: dict[int, float] | None = None,
        state: int | list[int | None] | None = 4,
        identifier: int | None = None,
        scans: list[int] | None = None,
        own: float = 0,
        t_dt: float | None = None,
        sid: int | None = None,
    ) -> int:
        """A stroke of the private path: a contact in a scan of its own for each pressure (or in the scans of
        `scans`, to stand beside another contact). The record's `raw` holds the pressure at byte 52, twice it at
        byte 48, and `floats` at their byte offsets. `state` is that of every contact, or one for each (4, touching,
        by default; None for a line of the form before this round, which has no `state`); `identifier` is the
        contact's own number. `t` is `own` after `rx`, or runs `t_dt` apart when that is given. `sid` gives the
        stroke a number that is not new (a stroke of the same `stroke` that stands in the log again)."""
        if sid is None:
            sid = self.new_stroke()
        count = len(pressures)
        steps = steps if steps is not None else [1] * (count - 1)
        cumulative = [0]
        for step in steps:
            cumulative.append(cumulative[-1] + step)
        times = self.times(count, t0, dt, dts)
        own_times = [rx + own for rx in times] if t_dt is None else self.times(count, t0 + own, t_dt, None)
        self.last_scans: list[int] = []
        for i, (p, rx) in enumerate(zip(pressures, times)):
            if scans is None:
                self.scans += 1
                scan = self.scans
            else:
                scan = scans[i]
            self.last_scans.append(scan)
            extra = {"role": role} if role else {}
            mine = state[i] if isinstance(state, list) else state
            if mine is not None:
                extra["state"] = mine
            if identifier is not None:
                extra["identifier"] = identifier
            record = bytearray(96)
            for offset, value in {**(floats or {}), 48: 2 * p, 52: p}.items():
                struct.pack_into("<f", record, offset, value)
            self.put(
                "contact", rx, own_times[i], part=part, tag=tag, scan=scan, stroke=sid,
                x=xs[i] if xs is not None else x0 + cumulative[i] / W, y=y,
                pressure=p, f48=2 * p, raw=record.hex(), **extra,
            )
        return sid

    def lines(self) -> list[dict]:
        """The log as the application leaves it: the starts in the order they were begun, each with its first
        line first and the rest in the order of `rx` (stable: ties keep their order), with the `done` line that
        the application writes at the end of each part (not the trial, part 0): 1 ms after the part's last
        line in that start, unless the part is in `open`, or in `left_in` for that start, or already has a
        `done` line after its last other line."""
        starts: dict[int, list[dict]] = {}
        for row in self.rows:
            starts.setdefault(self.owner.get(id(row), 0), []).append(row)
        out: list[dict] = []
        for number in sorted(starts):
            rows = [row for row in starts[number] if id(row) not in self.heads]
            for part in sorted({row["part"] for row in rows if "part" in row and row["part"] > 0}):
                if part in self.open or (number, part) in self.left_in:
                    continue
                mine = [row for row in rows if row.get("part") == part]
                others = [row["rx"] for row in mine if row["kind"] != "done"]
                if not others:
                    continue
                last = max(others)
                if any(row["kind"] == "done" and row["rx"] >= last for row in mine):
                    continue
                rows.append({"kind": "done", "t": last + 1, "rx": last + 1, "part": part})
            if self.windows and rows:
                first, last = min(row["rx"] for row in rows), max(row["rx"] for row in rows)
                rows.append({"kind": "event", "t": first - 1, "rx": first - 1, "part": 0, "name": "write_mode_began"})
                rows.append(
                    {"kind": "event", "t": last + 1, "rx": last + 1, "part": 0, "name": "write_mode_ended",
                     "asked": 1, "cause": "end"}
                )
            out += [row for row in starts[number] if id(row) in self.heads]
            out += sorted(rows, key=lambda row: row["rx"])
        return out


class Outcome:
    def __init__(self, done: subprocess.CompletedProcess[str], results: Path) -> None:
        self.status = done.returncode
        self.stdout = done.stdout
        self.stderr = done.stderr
        self.results = results

    def said(self) -> str:
        return f"status {self.status}\nstdout:\n{self.stdout[-2000:]}\nstderr:\n{self.stderr[-2000:]}"

    def path(self, number: int) -> Path:
        return self.results / f"s{number:03d}.json"

    def has(self, number: int) -> bool:
        return self.path(number).is_file()

    def files(self) -> list[str]:
        """Every file the reckoning wrote in the results folder, if it made one."""
        if not self.results.exists():
            return []
        return sorted(str(p.relative_to(self.results)) for p in self.results.rglob("*") if p.is_file())

    def lines(self) -> list[str]:
        """The lines of the reckoning's standard output that are for a statement (`sNNN ...`)."""
        return [line for line in self.stdout.splitlines() if re.match(r"s\d{3}\b", line)]


class ReckonCase(unittest.TestCase):
    """A test case that calls the reckoning and reads what it wrote."""

    def reckon(
        self,
        log: Log | list[dict],
        answers: dict | None = None,
        dirty: bool = False,
        commit: str = COMMIT,
        lines: list[str] | None = None,
        rehearsal: bool = False,
        before: dict[str, str] | None = None,
    ) -> Outcome:
        """Run the reckoning on a made-up session. With `before`, the results folder holds these files (name -> text)
        when the reckoning starts, as one that an earlier run left."""
        holder = Path(tempfile.mkdtemp(prefix="chineasier-f1-"))
        self.addCleanup(shutil.rmtree, holder, True)
        session = holder / "session"
        results = holder / "results"
        session.mkdir()
        if before is not None:
            results.mkdir()
            for name, text in before.items():
                (results / name).write_text(text)
        rows = log.lines() if isinstance(log, Log) else log
        (session / "log.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
        merged = {**ANSWERS, **(answers or {})}
        (session / "answers.json").write_text(json.dumps({k: v for k, v in merged.items() if v is not None}))
        build = {"commit": commit, "dirty": dirty, **({"rehearsal": True} if rehearsal else {})}
        (session / "build.json").write_text(json.dumps(build))
        before = snapshot(HARNESS)
        before_session = snapshot(session)
        done = subprocess.run(
            [sys.executable, str(RECKON), str(session), str(results)],
            cwd=holder, capture_output=True, text=True, timeout=120, check=False,
        )
        after = snapshot(HARNESS)
        out = Outcome(done, results)
        self.assertEqual(before, after, "the reckoning changed something under harness/F.1/\n" + out.said())
        self.assertEqual(before_session, snapshot(session), "the reckoning wrote in the session folder\n" + out.said())
        self.assertLessEqual(
            set(os.listdir(holder)), {"session", "results"}, "the reckoning wrote in the folder it is run in\n" + out.said()
        )
        self.assertEqual(out.status, 0, "the reckoning did not read the session\n" + out.said())
        return out

    def result(self, out: Outcome, number: int) -> dict:
        self.assertTrue(out.has(number), f"no result s{number:03d}.json\n" + out.said())
        data = json.loads(out.path(number).read_text())
        for field in ("unit", "statement", "verdict", "commit", "numbers"):
            self.assertIn(field, data)
        self.assertEqual(data["unit"], "F.1")
        self.assertEqual(data["statement"], number)
        self.assertIn(data["verdict"], ("holds", "fails"))
        self.assertEqual(data["commit"], COMMIT)
        self.assertIsInstance(data["numbers"], dict)
        for name, value in data["numbers"].items():
            self.assertIsInstance(name, str)
            self.assertTrue(
                isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value),
                f"{name} is not a number: {value!r}",
            )
        if "note" in data:
            self.assertIsInstance(data["note"], str)
        return data

    def check(
        self,
        out: Outcome,
        number: int,
        verdict: str,
        names: list[str] | None = None,
        values: dict[str, float] | None = None,
    ) -> dict:
        """The result is of this verdict, holds these names, and these values to 7 places."""
        data = self.result(out, number)
        self.assertEqual(data["verdict"], verdict, f"s{number:03d}: {json.dumps(data['numbers'])}")
        for name in names or []:
            self.assertIn(name, data["numbers"], f"s{number:03d} lacks {name}")
        for name, want in (values or {}).items():
            self.assertIn(name, data["numbers"], f"s{number:03d} lacks {name}")
            self.assertAlmostEqual(data["numbers"][name], want, places=6, msg=f"s{number:03d} {name}")
        return data

    def numbers(self, out: Outcome, number: int, names: list[str] | None = None, values: dict[str, float] | None = None) -> dict:
        """As `check`, with no verdict asked: the result is there, has these names, and these values to 7 places. For a test of
        a figure that stands beside a rule, where the verdict is the rule's and the test is not about it."""
        data = self.result(out, number)
        for name in names or []:
            self.assertIn(name, data["numbers"], f"s{number:03d} lacks {name}")
        for name, want in (values or {}).items():
            self.assertIn(name, data["numbers"], f"s{number:03d} lacks {name}")
            self.assertAlmostEqual(data["numbers"][name], want, places=6, msg=f"s{number:03d} {name}")
        return data

    def says(self, out: Outcome, number: int, word: str) -> None:
        self.assertRegex(out.stdout, rf"(?m)^s{number:03d} {word}\b", out.said())


def git(*words: str) -> list[str]:
    """The lines a git command prints in the tree, without git's variables of place."""
    environment = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    done = subprocess.run(["git", *words], cwd=ROOT, env=environment, capture_output=True, text=True, check=False)
    return [line for line in done.stdout.splitlines() if line]


def has_text(path: Path, pattern: str) -> bool:
    return re.search(pattern, path.read_text(errors="replace")) is not None
