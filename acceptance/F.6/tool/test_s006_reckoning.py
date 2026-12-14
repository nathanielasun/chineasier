"""Statement 6 of unit F.6: the reckoning gives each result from a session's log.

Each test writes a made-up session in the form of `harness/F.6/SESSION.md` into a temporary
folder outside the tree, runs `python3 harness/F.6/reckon.py --session <folder> --results
<folder>`, and reads what it wrote. The numbers that are expected are worked out by hand and
written as literals. No test writes under `harness/F.6/`, and each checks that nothing
appeared there.
"""

from __future__ import annotations

import json
import math
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from f6_support import HARNESS, RECKON, ROOT, run, said

COMMIT = "0123456789abcdef0123456789abcdef01234567"
STATEMENTS = ("s001", "s002", "s003", "s004", "s005")
LEG_STATS = (
    "median_ms",
    "p95_ms",
    "p99_ms",
    "over_20_share",
    "over_42_frames",
    "longest_ms",
    "frames",
    "rects_max",
    "rects_min",
)

ATLAS = {
    "max_texture": 16384,
    "side_small": 3000,
    "side_large": 9000,
    "side_both": 10000,
    "side_small_alt": 1500,
    "side_large_alt": 4500,
    "side_both_alt": 5000,
    "canvas_made": 1,
    "upload_error": 0,
    "texture_bytes": 400000000,
    "glyph_ok": 1,
    "pages": 1,
    "draw_ms": 412.5,
    "ratio": 2,
}
# The atlas as drawn (glyphs of 14 and 56 points) is what `side_*` says; `side_*_alt` is the other reading.
CONTEXT = {"lost": 1, "restored": 1, "renewed": 0, "renewed_ok": 0, "pixel_ok": 1, "lock_screen": 0, "no_context": 0}


def leg_names(*legs: str) -> set[str]:
    return {f"{leg}_{stat}" for leg in legs for stat in LEG_STATS}


S1_NAMES = leg_names("far", "pinch_far", "owner_far") | {"stutter", "far_tiles_min", "pinch_far_tiles_min"}
S2_NAMES = leg_names("full_28", "pinch_near", "pinch_through", "owner_near") | {
    "stutter",
    "chars_tiles_max",
    "chars_glyphs",
    "area_width",
    "area_height",
    "pixel_ratio",
    "chars_needed",
    "least_cell_px",
    "ink_small",
    "ink_large",
}
QUARTERS = {"read": 4, "blank": 0}
S3_NAMES = set(ATLAS) | {"quarters_read", "quarters_blank"}
S4_NAMES = {
    "context_lost",
    "context_restored",
    "context_renewed",
    "renewed_ok",
    "pixel_ok",
    "lock_screen",
    "no_context",
    "sheet_back",
    "wake_median_ms",
    "wake_over_20_share",
    "wake_longest_ms",
}
S4_WAKE = {"wake_median_ms", "wake_over_20_share", "wake_longest_ms"}
S5_NAMES = {
    "reply_median_ms",
    "reply_longest_ms",
    "reply_bytes",
    "reply_rust_ms",
    "binary_median_ms",
    "binary_longest_ms",
    "binary_bytes",
    "binary_rust_ms",
}
NAMES = {"s001": S1_NAMES, "s002": S2_NAMES, "s003": S3_NAMES, "s004": S4_NAMES, "s005": S5_NAMES}


def pick(value: object, index: int) -> object:
    return value[index] if isinstance(value, list) else value


def leg(
    name: str,
    times: list[int],
    *,
    screen: str = "window",
    again: int = 0,
    width: int = 1400,
    height: int = 900,
    ratio: int = 2,
    rects: object = 60000,
    cell: object = 10,
    chars: object = 0,
    glyphs: object = 0,
    tiles: object = 60000,
    warm_rects: int = 5,
    warm_cell: int = 1,
    warm_tiles: int = 5,
) -> list[str]:
    """A leg's lines: four frames of its first second, each of a time and a count that would
    spoil every number if they were counted, then one frame for each time, from `at=1000`."""
    out = [f"leg name={name} screen={screen} again={again} width={width} height={height} ratio={ratio}"]
    for at in (0, 300, 600, 999):
        out.append(f"frame at={at} ms=300 cell={warm_cell} rects={warm_rects} chars=9999 glyphs=99999 tiles={warm_tiles}")
    for index, ms in enumerate(times):
        out.append(
            f"frame at={1000 + 17 * index} ms={ms} cell={pick(cell, index)} rects={pick(rects, index)}"
            f" chars={pick(chars, index)} glyphs={pick(glyphs, index)} tiles={pick(tiles, index)}"
        )
    return out


def without_tiles(lines: list[str], only: str = "all") -> list[str]:
    """The lines as an older log has them: no `tiles` on a frame. `only` is "warm" for the
    frames of the first second alone, "counted" for the frames from `at=1000` alone."""
    out = []
    for line in lines:
        if line.startswith("frame "):
            late = int(line.split()[1][3:]) >= 1000
            if only == "all" or (only == "counted") == late:
                line = " ".join(word for word in line.split() if not word.startswith("tiles="))
        out.append(line)
    return out


def fields(line: str, values: dict[str, object]) -> str:
    return line + " " + " ".join(f"{key}={value}" for key, value in values.items())


def replies(kind: str, ms: list[int], size: list[int], rust: list[int]) -> list[str]:
    return [f"reply kind={kind} ms={a} bytes={b} rust_ms={c}" for a, b, c in zip(ms, size, rust)]


def good() -> dict[str, list[str]]:
    """A session in which all five statements hold. Parts are named, so that a test may take
    one away or put another in its place."""
    parts: dict[str, list[str]] = {}
    parts["head"] = [f"session commit={COMMIT} scripted=0"]
    parts["face"] = ["face PingFang SC"]
    parts["far"] = leg("far", [16] * 100)
    parts["pinch-far"] = leg(
        "pinch-far", [16] * 90 + [18] * 10, rects=[100] * 50 + [60000] * 50, tiles=[100] * 50 + [60000] * 50
    )
    # Lines that are left out: a blank one, a note, and a keyword the form does not list.
    parts["left-out"] = ["", "# a note", "window width=1400 height=900"]
    parts["owner-far"] = leg("owner-far", [30] * 50)
    parts["stutter-far"] = ["answer name=stutter-far value=0"]
    parts["full-28"] = leg(
        "full-28",
        [16] * 100,
        cell=28,
        rects=1700,
        chars=[1000] * 98 + [1600, 1600],
        glyphs=[2000] * 98 + [3000, 3100],
    )
    # These three have more tiles with characters than `full-28` has, to tell a reckoning that
    # takes the most from `full-28` alone from one that takes it from any leg.
    parts["pinch-near"] = leg(
        "pinch-near", [16] * 100, cell=[28] * 50 + [120] * 50, rects=1700, chars=1700, glyphs=4000
    )
    parts["pinch-through"] = leg("pinch-through", [16] * 100, rects=1700, chars=1800, glyphs=5000)
    parts["owner-near"] = leg("owner-near", [25] * 30, rects=1700, chars=1900, glyphs=6000)
    parts["stutter-near"] = ["answer name=stutter-near value=0"]
    parts["atlas"] = [fields("atlas", ATLAS)]
    parts["ink"] = ["ink small=1200 large=17000"]
    parts["quarters"] = [fields("quarters", QUARTERS)]
    parts["context"] = [fields("context", CONTEXT)]
    parts["wake"] = leg("wake", [16] * 95 + [25] * 5)
    parts["sheet-back"] = ["answer name=sheet-back value=1"]
    parts["json"] = replies(
        "json",
        [30, 10, 20, 50, 40, 60, 90, 70, 80, 200],
        [7000000] * 9 + [7000001],
        [4, 9, 2, 7, 5, 3, 8, 6, 1, 100],
    )
    parts["binary"] = replies(
        "binary",
        [3, 1, 2, 5, 4, 9, 7, 8, 6, 40],
        [3999000] * 9 + [4000000],
        [1] * 9 + [3],
    )
    return parts


class Outcome:
    def __init__(self, done, results: dict[str, dict], files: list[str]) -> None:
        self.done = done
        self.status = done.returncode
        self.stdout = done.stdout
        self.results = results
        self.files = files

    def describe(self) -> str:
        return said(self.done)


class Reckoned(unittest.TestCase):
    def folder(self, prefix: str) -> Path:
        path = Path(tempfile.mkdtemp(prefix=prefix))
        self.addCleanup(shutil.rmtree, path, True)
        self.assertFalse(ROOT in path.resolve().parents, "the test's folders are to be outside the tree")
        return path

    def reckon(self, parts: dict[str, list[str]]) -> Outcome:
        session = self.folder("f6-session-")
        results = self.folder("f6-results-")
        elsewhere = self.folder("f6-cwd-")
        (session / "session.log").write_text("\n".join(line for lines in parts.values() for line in lines) + "\n")
        before = self.snapshot()
        done = run(
            [sys.executable, str(RECKON), "--session", str(session), "--results", str(results)],
            cwd=elsewhere,
            timeout=120,
        )
        self.assertEqual(before, self.snapshot(), "something appeared under harness/F.6/ (or went)")
        self.assertEqual([], list(elsewhere.iterdir()), "the reckoning wrote into the folder it was run in")
        self.assertEqual(["session.log"], [p.name for p in session.iterdir()], "the session's folder was changed")
        self.assertEqual(0, done.returncode, said(done))
        files = sorted(p.name for p in results.iterdir())
        found = {}
        for name in files:
            self.assertRegex(name, r"^(s00[1-5]|s009)\.json$", "a file that is no result")
            found[name[:4]] = json.loads((results / name).read_text())
        return Outcome(done, found, files)

    @staticmethod
    def snapshot() -> dict[str, object]:
        """What a reckoning could have written under harness/F.6/ or changed there: each file
        with its size and time of change (its bytes, for those directly in the folder), each
        folder by name. The folders of a build or an install are not walked."""
        found: dict[str, object] = {}
        if not HARNESS.exists():
            return found
        skipped = {"__pycache__", "target", "node_modules", "gen"}
        for top, folders, names in os.walk(HARNESS):
            folders[:] = sorted(f for f in folders if f not in skipped)
            for folder in folders:
                found[str(Path(top, folder))] = "folder"
            for name in names:
                path = Path(top, name)
                if path.parent == HARNESS:
                    found[str(path)] = path.read_bytes()
                else:
                    info = path.stat()
                    found[str(path)] = (info.st_size, info.st_mtime_ns)
        return found

    def form_without(self, outcome: Outcome, name: str, verdict: str, names: set[str]) -> dict:
        """As `form`, for a result whose numbers are the given names and no others."""
        saved = NAMES[name]
        NAMES[name] = names
        try:
            return self.form(outcome, name, verdict)
        finally:
            NAMES[name] = saved

    def form(self, outcome: Outcome, name: str, verdict: str) -> dict:
        """Checks the result's fields and names of numbers, and returns its numbers."""
        self.assertIn(name, outcome.results, "no result " + name + "\n" + outcome.describe())
        result = outcome.results[name]
        self.assertTrue({"unit", "statement", "verdict", "commit", "numbers"} <= set(result), result)
        self.assertLessEqual(set(result), {"unit", "statement", "verdict", "commit", "numbers", "note"})
        self.assertEqual("F.6", result["unit"])
        self.assertEqual(int(name[1:]), result["statement"])
        self.assertIs(int, type(result["statement"]))
        self.assertEqual(COMMIT, result["commit"])
        self.assertEqual(verdict, result["verdict"], f"{name}: {result}")
        numbers = result["numbers"]
        self.assertEqual(NAMES[name], set(numbers), f"{name}: names of the numbers")
        for key, value in numbers.items():
            self.assertIn(type(value), (int, float), f"{name}.{key} is no number: {value!r}")
            self.assertTrue(math.isfinite(value), f"{name}.{key}")
        if "note" in result:
            self.assertIsInstance(result["note"], str)
        return numbers

    def leg_is(self, numbers: dict, leg_name: str, **expected: float) -> None:
        for stat, value in expected.items():
            self.assertAlmostEqual(value, numbers[f"{leg_name}_{stat}"], places=6, msg=f"{leg_name}_{stat}")

    def verdicts(self, outcome: Outcome, **by_name: str) -> None:
        for name, verdict in by_name.items():
            self.form(outcome, name, verdict)


FAST = dict(
    median_ms=16,
    p95_ms=16,
    p99_ms=16,
    over_20_share=0,
    over_42_frames=0,
    longest_ms=16,
    frames=100,
    rects_max=60000,
    rects_min=60000,
)


class Holds(Reckoned):
    def test_s006_a_session_that_holds_gives_five_results_that_hold(self) -> None:
        out = self.reckon(good())
        self.assertEqual([f"{name}.json" for name in STATEMENTS], out.files)
        s1 = self.form(out, "s001", "holds")
        self.leg_is(s1, "far", **FAST)
        self.assertEqual((60000, 100), (s1["far_tiles_min"], s1["pinch_far_tiles_min"]))
        self.assertEqual(1200, self.form(out, "s002", "holds")["ink_small"])
        self.leg_is(
            s1,
            "pinch_far",
            median_ms=16,
            p95_ms=18,
            p99_ms=18,
            over_20_share=0,
            over_42_frames=0,
            longest_ms=18,
            frames=100,
            rects_max=60000,
            rects_min=100,
        )
        self.leg_is(
            s1,
            "owner_far",
            median_ms=30,
            p95_ms=30,
            p99_ms=30,
            over_20_share=1,
            over_42_frames=0,
            longest_ms=30,
            frames=50,
            rects_max=60000,
            rects_min=60000,
        )
        self.assertEqual(0, s1["stutter"])
        s2 = self.form(out, "s002", "holds")
        self.leg_is(s2, "full_28", **{**FAST, "rects_max": 1700, "rects_min": 1700})
        self.leg_is(s2, "pinch_near", **{**FAST, "rects_max": 1700, "rects_min": 1700})
        self.leg_is(s2, "owner_near", median_ms=25, over_20_share=1, longest_ms=25, frames=30)
        self.assertEqual(1600, s2["chars_tiles_max"])
        self.assertEqual(3100, s2["chars_glyphs"])
        self.assertEqual((1400, 900, 2, 1500), (s2["area_width"], s2["area_height"], s2["pixel_ratio"], s2["chars_needed"]))
        self.assertEqual(28, s2["least_cell_px"])
        self.assertEqual((1200, 17000), (s2["ink_small"], s2["ink_large"]))
        self.assertEqual(0, s2["stutter"])
        s3 = self.form(out, "s003", "holds")
        for key, value in ATLAS.items():
            self.assertAlmostEqual(value, s3[key], places=6, msg=key)
        self.assertEqual((4, 0), (s3["quarters_read"], s3["quarters_blank"]))
        s4 = self.form(out, "s004", "holds")
        self.assertEqual((1, 1, 0, 0, 1, 0, 0, 1), tuple(s4[k] for k in (
            "context_lost", "context_restored", "context_renewed", "renewed_ok", "pixel_ok",
            "lock_screen", "no_context", "sheet_back")))
        self.assertAlmostEqual(16, s4["wake_median_ms"])
        self.assertAlmostEqual(0.05, s4["wake_over_20_share"])
        self.assertAlmostEqual(25, s4["wake_longest_ms"])
        s5 = self.form(out, "s005", "holds")
        self.assertEqual(
            dict(
                reply_median_ms=55,
                reply_longest_ms=200,
                reply_bytes=7000001,
                reply_rust_ms=5.5,
                binary_median_ms=5.5,
                binary_longest_ms=40,
                binary_bytes=4000000,
                binary_rust_ms=1,
            ),
            {k: s5[k] for k in S5_NAMES},
        )

    def test_s006_a_context_that_was_never_lost_holds_too(self) -> None:
        parts = good()
        parts["context"] = [fields("context", {**CONTEXT, "lost": 0, "restored": 0})]
        out = self.reckon(parts)
        s4 = self.form(out, "s004", "holds")
        self.assertEqual((0, 0), (s4["context_lost"], s4["context_restored"]))

    def test_s006_the_face_is_named_in_the_notes_of_statements_2_and_3(self) -> None:
        out = self.reckon(good())
        for name in ("s002", "s003"):
            self.form(out, name, "holds")
            self.assertIn("PingFang SC", out.results[name].get("note", ""), name)


class Numbers(Reckoned):
    def test_s006_percentiles_median_and_counts_by_the_rules_of_the_form(self) -> None:
        parts = good()
        # 100 frames of 1 to 100 ms in a scrambled order; 5 frames; 4 frames.
        parts["far"] = leg("far", [(i * 37) % 100 + 1 for i in range(100)])
        parts["pinch-far"] = leg("pinch-far", [50, 10, 30, 20, 40])
        parts["owner-far"] = leg("owner-far", [10, 1, 3, 2])
        out = self.reckon(parts)
        s1 = self.form(out, "s001", "fails")
        self.leg_is(
            s1,
            "far",
            median_ms=50.5,
            p95_ms=95,
            p99_ms=99,
            over_20_share=0.8,
            over_42_frames=58,
            longest_ms=100,
            frames=100,
        )
        self.leg_is(
            s1,
            "pinch_far",
            median_ms=30,
            p95_ms=50,
            p99_ms=50,
            over_20_share=0.6,
            over_42_frames=1,
            longest_ms=50,
            frames=5,
        )
        self.leg_is(
            s1,
            "owner_far",
            median_ms=2.5,
            p95_ms=10,
            p99_ms=10,
            over_20_share=0,
            over_42_frames=0,
            longest_ms=10,
            frames=4,
        )

    def test_s006_the_first_second_is_left_out_and_a_frame_at_1000_is_in(self) -> None:
        parts = good()
        parts["far"] = [
            "leg name=far screen=window again=0 width=1400 height=900 ratio=2",
            "frame at=0 ms=900 cell=1 rects=60000 chars=0 glyphs=0 tiles=1",
            "frame at=999 ms=500 cell=1 rects=60000 chars=0 glyphs=0 tiles=2",
            "frame at=1000 ms=50 cell=1 rects=2 chars=0 glyphs=0 tiles=60000",
            "frame at=1017 ms=10 cell=1 rects=3 chars=0 glyphs=0 tiles=60001",
        ]
        s1 = self.form(self.reckon(parts), "s001", "fails")
        self.leg_is(s1, "far", frames=2, longest_ms=50, median_ms=30, rects_min=2, rects_max=3, over_42_frames=1)
        self.assertEqual(60000, s1["far_tiles_min"])

    def test_s006_a_leg_made_again_at_full_screen_is_kept_beside_and_outside_the_rule(self) -> None:
        parts = good()
        # Wrong if: a leg with screen=full is taken for the rule's, whatever its `again`.
        parts["far-full"] = leg("far", [100] * 40, screen="full", again=1, width=1512, height=982, rects=59000, tiles=59000)
        out = self.reckon(parts)
        numbers = out.results["s001"]["numbers"]
        self.assertEqual("holds", out.results["s001"]["verdict"])
        self.assertEqual(S1_NAMES | {f"fullscreen_far_{stat}" for stat in LEG_STATS}, set(numbers))
        self.leg_is(numbers, "fullscreen_far", median_ms=100, frames=40, over_20_share=1, over_42_frames=40, rects_max=59000)
        self.leg_is(numbers, "far", **FAST)

    def test_s006_a_leg_made_again_does_not_stand_in_for_one_that_is_missing(self) -> None:
        parts = good()
        parts["far"] = leg("far", [16] * 100, screen="full", again=1)
        out = self.reckon(parts)
        self.assertNotIn("s001", out.results)
        self.assertTrue(any(line.startswith("s001 no result") for line in out.stdout.splitlines()), out.stdout)


    def test_s006_the_legs_of_the_rule_made_at_full_screen_are_the_rules_legs(self) -> None:
        # Wrong if: `screen=full` is taken to mean outside the rule (this laptop's own case).
        parts = {
            key: [line.replace("screen=window", "screen=full").replace("width=1400", "width=1440") for line in lines]
            for key, lines in good().items()
        }
        out = self.reckon(parts)
        self.verdicts(out, s001="holds", s002="holds", s003="holds", s004="holds", s005="holds")
        self.assertEqual(S1_NAMES, set(out.results["s001"]["numbers"]))
        s2 = out.results["s002"]["numbers"]
        self.assertEqual((1440, 900, 1500), (s2["area_width"], s2["area_height"], s2["chars_needed"]))
        self.leg_is(out.results["s001"]["numbers"], "far", **FAST)


class Statement1(Reckoned):
    # Each case holds or fails the frame rule on its own condition: 100 frames, `times`.
    RULE = [
        ([17] * 100, "holds"),
        ([17] * 50 + [18] * 50, "fails"),  # the median is 17.5
        ([16] * 95 + [21] * 5, "holds"),  # 5 in 100 are over 20
        ([16] * 94 + [21] * 6, "fails"),
        ([16] * 90 + [20] * 10, "holds"),  # 20 is not over 20
        ([16] * 98 + [43] * 2, "holds"),
        ([16] * 97 + [43] * 3, "fails"),  # 3 over 42
        ([16] * 97 + [42] * 3, "holds"),  # 42 is not over 42
        # Wrong if: the mean stands for the median. Median 16, 4 over 20, 2 over 42, mean 19.78.
        ([16] * 96 + [21] * 2 + [200] * 2, "holds"),
    ]

    def test_s006_s001_the_frame_rule_in_each_of_its_conditions_for_each_leg(self) -> None:
        for name in ("far", "pinch-far"):
            for times, verdict in self.RULE:
                with self.subTest(leg=name, times=times[:1] + times[-1:], verdict=verdict):
                    parts = good()
                    parts[name] = leg(name, times)
                    self.verdicts(self.reckon(parts), s001=verdict)

    def test_s006_s001_the_whole_sheet_must_have_been_drawn_in_every_frame_of_far(self) -> None:
        # Wrong if: rectangles stand for tiles. Every case draws 127,640 rectangles, far above 60,000.
        cases = [(59999, "fails"), (60000, "holds"), (60001, "holds")]
        for tiles, verdict in cases:
            with self.subTest(tiles=tiles):
                parts = good()
                parts["far"] = leg("far", [16] * 100, rects=127640, tiles=tiles)
                s1 = self.form(self.reckon(parts), "s001", verdict)
                self.assertEqual(tiles, s1["far_tiles_min"])
                self.assertEqual(127640, s1["far_rects_max"])

    def test_s006_s001_a_rectangle_is_not_a_tile_so_few_rectangles_do_not_fail_the_sheet(self) -> None:
        # Wrong if: the old condition on `far_rects_max` is kept beside the new one.
        parts = good()
        parts["far"] = leg("far", [16] * 100, rects=59999, tiles=60000)
        s1 = self.form(self.reckon(parts), "s001", "holds")
        self.assertEqual((59999, 60000), (s1["far_rects_max"], s1["far_tiles_min"]))

    def test_s006_s001_it_is_the_least_tiles_of_the_frames_counted_not_the_most(self) -> None:
        # Wrong if: the most, or the mean (59,999.5 here), stands for the least.
        parts = good()
        parts["far"] = leg("far", [16] * 100, rects=127640, tiles=[60000] * 99 + [59999])
        s1 = self.form(self.reckon(parts), "s001", "fails")
        self.assertEqual(59999, s1["far_tiles_min"])

    def test_s006_s001_the_first_second_does_not_count_as_drawing_the_sheet(self) -> None:
        parts = good()
        parts["far"] = leg("far", [16] * 100, rects=127640, tiles=59999, warm_tiles=60000)
        self.verdicts(self.reckon(parts), s001="fails")
        # Wrong if: the frames of the first second are in `tiles_min` (a slow, small first second).
        parts["far"] = leg("far", [16] * 100, rects=127640, tiles=60000, warm_tiles=100)
        self.assertEqual(60000, self.form(self.reckon(parts), "s001", "holds")["far_tiles_min"])

    def test_s006_s001_the_tiles_of_the_pinch_are_a_number_and_in_no_rule(self) -> None:
        # Wrong if: pinch-far must draw all the tiles in every frame, or its least is not given.
        parts = good()
        parts["pinch-far"] = leg("pinch-far", [16] * 100, tiles=[7] + [60000] * 99)
        s1 = self.form(self.reckon(parts), "s001", "holds")
        self.assertEqual(7, s1["pinch_far_tiles_min"])

    def test_s006_s001_a_log_older_than_the_tiles_is_a_log_it_cannot_be_given_from(self) -> None:
        # Wrong if: a frame line without `tiles` is taken as 0 tiles (fails) or as all of them (holds).
        for part in ("far", "pinch-far"):
            with self.subTest(leg=part):
                parts = good()
                parts[part] = without_tiles(parts[part])
                out = self.reckon(parts)
                self.assertNotIn("s001", out.results, out.describe())
                lines = [l for l in out.stdout.splitlines() if l.startswith("s001 no result")]
                self.assertEqual(1, len(lines), out.describe())
                self.assertIn("tiles", lines[0])
                for other in ("s002", "s003", "s004", "s005"):
                    self.form(out, other, "holds")

    def test_s006_s001_a_missing_tiles_is_only_a_fault_where_the_frame_is_counted(self) -> None:
        # Wrong if: the first second, the owner's leg or a leg of statement 2 must carry `tiles`.
        parts = good()
        parts["far"] = without_tiles(parts["far"], "warm")
        parts["owner-far"] = without_tiles(parts["owner-far"])
        parts["full-28"] = without_tiles(parts["full-28"])
        parts["pinch-through"] = without_tiles(parts["pinch-through"])
        self.verdicts(self.reckon(parts), s001="holds", s002="holds")

    def test_s006_s001_a_stutter_fails_it_and_the_owners_leg_is_in_no_rule(self) -> None:
        parts = good()
        parts["stutter-far"] = ["answer name=stutter-far value=1"]
        out = self.reckon(parts)
        self.assertEqual(1, self.form(out, "s001", "fails")["stutter"])
        # Wrong if: either stutter fails both statements.
        self.verdicts(out, s001="fails", s002="holds")
        parts = good()
        parts["owner-far"] = leg("owner-far", [200] * 50)
        self.verdicts(self.reckon(parts), s001="holds")

    def test_s006_s001_a_failing_session_leaves_the_other_results_as_they_were(self) -> None:
        parts = good()
        parts["far"] = leg("far", [30] * 100)
        self.verdicts(self.reckon(parts), s001="fails", s002="holds", s003="holds", s004="holds", s005="holds")


class Statement2(Reckoned):
    def full28(self, chars: int, **size: int) -> list[str]:
        return leg("full-28", [16] * 100, cell=28, rects=1700, chars=[100] * 99 + [chars], glyphs=2000, **size)

    def test_s006_s002_the_count_of_tiles_with_characters_for_the_size_of_the_area(self) -> None:
        cases = [
            (1400, 900, 1500, "holds", 1500),
            (1400, 900, 1499, "fails", 1500),
            (1600, 1000, 1500, "holds", 1500),
            (1440, 900, 1500, "holds", 1500),  # this laptop's full screen
            (1000, 700, 831, "holds", 700000 / 784 * 0.93),  # 830.357...
            (1000, 700, 830, "fails", 700000 / 784 * 0.93),
            # Wrong if: the product of the sides is compared with 1400 times 900, not each side
            # with its own. Both areas are over 1,260,000 and one side is short.
            (1512, 860, 1543, "holds", 1512 * 860 / 784 * 0.93),  # 1542.43
            (1512, 860, 1542, "fails", 1512 * 860 / 784 * 0.93),
            (1300, 1000, 1543, "holds", 1300000 / 784 * 0.93),  # 1542.09
            (1300, 1000, 1542, "fails", 1300000 / 784 * 0.93),
        ]
        for width, height, chars, verdict, needed in cases:
            with self.subTest(area=(width, height), chars=chars):
                parts = good()
                parts["full-28"] = self.full28(chars, width=width, height=height)
                out = self.reckon(parts)
                s2 = self.form(out, "s002", verdict)
                self.assertAlmostEqual(needed, s2["chars_needed"], places=6)
                self.assertEqual((width, height), (s2["area_width"], s2["area_height"]))
                self.assertEqual(chars, s2["chars_tiles_max"])

    def test_s006_s002_the_frame_rule_in_each_of_its_conditions_for_each_leg(self) -> None:
        for name in ("full-28", "pinch-near", "pinch-through"):
            for times, verdict in Statement1.RULE[1:2] + Statement1.RULE[3:4] + Statement1.RULE[6:7] + Statement1.RULE[7:8] + Statement1.RULE[8:9]:
                with self.subTest(leg=name, verdict=verdict, times=times[-1]):
                    parts = good()
                    old = parts[name]
                    if name == "full-28":
                        parts[name] = leg(
                            name, times, cell=28, rects=1700, chars=[1000] * 99 + [1600], glyphs=2000
                        )
                    elif name == "pinch-near":
                        parts[name] = leg(name, times, cell=[28] * 50 + [120] * 50, rects=1700)
                    else:
                        parts[name] = leg(name, times, rects=1700)
                    self.assertNotEqual(old, parts[name])
                    self.verdicts(self.reckon(parts), s002=verdict)

    def test_s006_s002_the_owners_half_minute_is_in_no_rule_and_a_stutter_fails(self) -> None:
        parts = good()
        parts["owner-near"] = leg("owner-near", [200] * 30)
        self.verdicts(self.reckon(parts), s002="holds")
        parts = good()
        parts["stutter-near"] = ["answer name=stutter-near value=1"]
        out = self.reckon(parts)
        self.assertEqual(1, self.form(out, "s002", "fails")["stutter"])
        self.verdicts(out, s001="holds", s002="fails")

    def test_s006_s002_the_most_tiles_with_characters_and_the_characters_of_that_frame(self) -> None:
        parts = good()
        parts["full-28"] = leg(
            "full-28",
            [16] * 6,
            cell=28,
            rects=1700,
            chars=[10, 1600, 20, 1600, 1599, 30],
            glyphs=[1, 3000, 9000, 3100, 99999, 2],
        )
        s2 = self.form(self.reckon(parts), "s002", "holds")
        self.assertEqual(1600, s2["chars_tiles_max"])
        self.assertEqual(3100, s2["chars_glyphs"])

    def ink(self, line: str) -> Outcome:
        parts = good()
        parts["ink"] = [line]
        return self.reckon(parts)

    def test_s006_s002_a_blank_page_of_the_atlas_fails_it_by_the_ink_of_the_smaller_glyph(self) -> None:
        # Wrong if: `ink_large` stands for `ink_small` (the large glyph is on a page that is not
        # the small glyph's), or the ink is not read at all; 1 is the edge, 0 a step past it.
        cases = [
            ("ink small=1 large=0", "holds", 1, 0),
            ("ink small=0 large=17000", "fails", 0, 17000),
            ("ink small=0 large=0", "fails", 0, 0),
            ("ink small=250000 large=1", "holds", 250000, 1),
        ]
        for line, verdict, small, large in cases:
            with self.subTest(line=line):
                s2 = self.form(self.ink(line), "s002", verdict)
                self.assertEqual((small, large), (s2["ink_small"], s2["ink_large"]))

    def test_s006_s002_a_blank_page_leaves_the_other_results_as_they_were(self) -> None:
        self.verdicts(self.ink("ink small=0 large=0"), s001="holds", s002="fails", s003="holds", s004="holds", s005="holds")

    def test_s006_s002_the_ink_line_stands_anywhere_after_the_head(self) -> None:
        # Wrong if: the ink line is read only where it follows the atlas line.
        parts = good()
        parts["ink"] = []
        parts["json"] = parts["json"] + ["ink small=3 large=4"]
        s2 = self.form(self.reckon(parts), "s002", "holds")
        self.assertEqual((3, 4), (s2["ink_small"], s2["ink_large"]))

    def pinch_near(self, cells: list[int], times: list[int]) -> Outcome:
        parts = good()
        # The four frames of the first second stand at a cell above every cell of the cases, and
        # are slow: wrong if a reckoning for `least_cell_px` leaves them in.
        parts["pinch-near"] = leg("pinch-near", times, cell=cells, rects=1700, warm_cell=200)
        return self.reckon(parts)

    def test_s006_s002_the_least_cell_from_which_the_frame_rule_is_met(self) -> None:
        # 2 slow frames at 28 among 100 meet the rule as they stand: the least cell is 28.
        out = self.pinch_near([28] * 10 + [60] * 90, [50, 50] + [16] * 98)
        self.assertEqual(28, self.form(out, "s002", "holds")["least_cell_px"])
        # From 28 there are 5 slow frames, from 30 two among 90, which meet; the frames of 30
        # alone have 2 in 10 slow and would not, and the fast frames of 28 are no answer.
        cells = [28] * 10 + [30] * 10 + [60] * 80
        times = [50, 50, 50] + [16] * 7 + [50, 50] + [16] * 8 + [16] * 80
        out = self.pinch_near(cells, times)
        s2 = self.form(out, "s002", "fails")
        self.assertEqual(30, s2["least_cell_px"])
        self.leg_is(s2, "pinch_near", over_42_frames=5, frames=100)
        # No cell qualifies: the number is -1.
        out = self.pinch_near([28] * 50 + [40] * 50, [50] * 100)
        self.assertEqual(-1, self.form(out, "s002", "fails")["least_cell_px"])


class Statement3(Reckoned):
    def atlas(self, **changes: object) -> Outcome:
        parts = good()
        parts["atlas"] = [fields("atlas", {**ATLAS, **changes})]
        parts["quarters"] = [f"quarters read={4 * int(changes.get('pages', 1))} blank=0"]
        return self.reckon(parts)

    def test_s006_s003_each_condition_of_the_rule(self) -> None:
        cases = [
            ({"canvas_made": 0}, "fails"),
            ({"upload_error": 1}, "fails"),
            ({"glyph_ok": 0}, "fails"),
            ({"side_both": 16385}, "fails"),
            ({"side_both": 16384}, "holds"),
            ({"max_texture": 8192, "side_both": 11000, "pages": 2}, "fails"),
        ]
        for changes, verdict in cases:
            with self.subTest(changes=changes):
                numbers = self.form(self.atlas(**changes), "s003", verdict)
                for key, value in {**ATLAS, **changes}.items():
                    self.assertAlmostEqual(value, numbers[key], places=6, msg=key)


class AtlasInPages(Reckoned):
    PAGES = dict(canvas_made=0, upload_error=1, glyph_ok=0, pages=2, side_both=21222, draw_ms=3200.5)

    def test_s006_s003_the_time_of_the_pages_is_the_time_to_draw_the_atlas(self) -> None:
        # Wrong if: `draw_ms` is made to be 0 for want of a canvas of the one texture's side, or
        # the line is taken from its place. The atlas line stands last in the log here.
        parts = good()
        del parts["atlas"]
        parts["atlas"] = [fields("atlas", {**ATLAS, **self.PAGES})]
        parts["quarters"] = ["quarters read=8 blank=0"]  # 4 for each of the 2 pages
        s3 = self.form(self.reckon(parts), "s003", "fails")
        self.assertAlmostEqual(3200.5, s3["draw_ms"], places=6)
        self.assertEqual(2, s3["pages"])


class Statement4(Reckoned):
    def context(self, answer: int = 1, **changes: int) -> Outcome:
        parts = good()
        parts["context"] = [fields("context", {**CONTEXT, **changes})]
        parts["sheet-back"] = [f"answer name=sheet-back value={answer}"]
        return self.reckon(parts)

    def test_s006_s004_each_condition_of_the_rule(self) -> None:
        cases = [
            (dict(answer=0), "fails"),
            (dict(pixel_ok=0), "fails"),
            (dict(renewed=1, restored=0, renewed_ok=1), "fails"),
            (dict(renewed=1, restored=0, renewed_ok=0), "fails"),
            (dict(no_context=1), "fails"),
            (dict(lock_screen=1), "holds"),
        ]
        for changes, verdict in cases:
            with self.subTest(changes=changes):
                out = self.context(**changes)
                numbers = self.form(out, "s004", verdict)
                self.assertEqual(changes.get("answer", 1), numbers["sheet_back"])
                self.assertEqual(changes.get("renewed", 0), numbers["context_renewed"])
                self.assertEqual(changes.get("renewed_ok", 0), numbers["renewed_ok"])
                self.assertEqual(changes.get("lock_screen", 0), numbers["lock_screen"])
                self.assertEqual(changes.get("pixel_ok", 1), numbers["pixel_ok"])

    def no_wake(self, **changes: int) -> Outcome:
        parts = good()
        parts["context"] = [fields("context", {**CONTEXT, **changes})]
        del parts["wake"]
        return self.reckon(parts)

    def test_s006_s004_no_context_fails_without_the_leg_and_gives_no_numbers_of_it(self) -> None:
        out = self.no_wake(no_context=1, lost=1, restored=0, renewed=1, renewed_ok=0, pixel_ok=0)
        s4 = self.form_without(out, "s004", "fails", S4_NAMES - S4_WAKE)
        self.assertIn("section 6", out.results["s004"].get("note", ""))
        self.assertEqual((1, 1, 1), (s4["no_context"], s4["sheet_back"], s4["context_lost"]))
        self.assertFalse([l for l in out.stdout.splitlines() if l.startswith("s004 no result")], out.stdout)

    def test_s006_s004_without_the_leg_and_with_a_context_it_is_still_lacking(self) -> None:
        # Wrong if: the leg is left out of the need for every context, not for `no_context` 1 alone.
        for changes in ({"no_context": 0}, {"no_context": 0, "lost": 0, "restored": 0}, {"no_context": 0, "pixel_ok": 0}):
            with self.subTest(changes=changes):
                out = self.no_wake(**changes)
                self.assertNotIn("s004", out.results, out.describe())
                self.assertTrue(any(l.startswith("s004 no result") for l in out.stdout.splitlines()), out.stdout)

    def test_s006_s004_no_context_without_the_leg_still_needs_the_answer_and_the_line(self) -> None:
        # Wrong if: `no_context` 1 gives a result whatever else is missing.
        for drop in ("sheet-back", "context"):
            with self.subTest(drop=drop):
                parts = good()
                parts["context"] = [fields("context", {**CONTEXT, "no_context": 1})]
                del parts["wake"]
                del parts[drop]
                out = self.reckon(parts)
                self.assertNotIn("s004", out.results, out.describe())
                self.assertTrue(any(l.startswith("s004 no result") for l in out.stdout.splitlines()), out.stdout)

    def test_s006_s004_no_context_with_the_leg_gives_its_three_numbers_as_before(self) -> None:
        out = self.context(no_context=1)
        s4 = self.form(out, "s004", "fails")
        self.assertAlmostEqual(25, s4["wake_longest_ms"])

    def test_s006_s004_where_no_context_could_be_had_the_note_names_section_6(self) -> None:
        out = self.context(no_context=1)
        self.form(out, "s004", "fails")
        self.assertIn("section 6", out.results["s004"].get("note", ""))

    def test_s006_s004_where_a_new_context_had_to_be_made_the_note_names_section_7(self) -> None:
        out = self.context(renewed=1, restored=0, renewed_ok=1)
        self.form(out, "s004", "fails")
        self.assertIn("section 7", out.results["s004"].get("note", ""))

    def alone(self, line: str = "alone part=sleep", **changes: int) -> Outcome:
        parts = good()
        parts["context"] = [fields("context", {**CONTEXT, **changes})]
        parts["alone"] = [line]
        return self.reckon(parts)

    def test_s006_s004_a_sleep_with_the_squares_alone_says_so_in_the_note(self) -> None:
        # Wrong if: the line `alone part=sleep` is left out as an unlisted keyword, or is said only in a number.
        out = self.alone()
        s4 = self.form(out, "s004", "holds")
        note = out.results["s004"].get("note", "")
        self.assertIn("squares alone", note)
        self.assertIn("no atlas held", note)
        self.assertEqual(1, s4["sheet_back"])

    def test_s006_s004_a_sleep_without_the_line_has_no_such_words_in_the_note(self) -> None:
        # Wrong if: the sentence is written for every session.
        for changes in ({}, {"no_context": 1}, {"renewed": 1, "restored": 0, "renewed_ok": 1}):
            with self.subTest(changes=changes):
                out = self.context(**changes)
                self.assertNotIn("squares alone", out.results["s004"].get("note", ""))
                self.assertNotIn("no atlas held", out.results["s004"].get("note", ""))

    def test_s006_s004_the_line_for_another_part_is_left_out(self) -> None:
        # Wrong if: any `alone` line, whatever its part, gives the sentence.
        out = self.alone("alone part=pinch")
        self.form(out, "s004", "holds")
        self.assertNotIn("squares alone", out.results["s004"].get("note", ""))

    def test_s006_s004_the_line_adds_to_the_notes_and_changes_no_verdict(self) -> None:
        # Wrong if: the sentence replaces the section named for a failure, or a verdict follows the line.
        out = self.alone(no_context=1)
        self.form(out, "s004", "fails")
        note = out.results["s004"]["note"]
        self.assertIn("section 6", note)
        self.assertIn("squares alone", note)
        out = self.alone(renewed=1, restored=0, renewed_ok=1)
        self.form(out, "s004", "fails")
        note = out.results["s004"]["note"]
        self.assertIn("section 7", note)
        self.assertIn("squares alone", note)

    def test_s006_s004_the_line_is_read_where_the_leg_after_waking_is_missing(self) -> None:
        # Wrong if: the sentence is added only where the leg `wake` is read.
        parts = good()
        parts["context"] = [fields("context", {**CONTEXT, "no_context": 1})]
        parts["alone"] = ["alone part=sleep"]
        del parts["wake"]
        out = self.reckon(parts)
        self.form_without(out, "s004", "fails", S4_NAMES - S4_WAKE)
        self.assertIn("squares alone", out.results["s004"].get("note", ""))

    def test_s006_s004_the_leg_after_waking_is_in_no_rule(self) -> None:
        parts = good()
        parts["wake"] = leg("wake", [100] * 50)
        s4 = self.form(self.reckon(parts), "s004", "holds")
        self.assertAlmostEqual(100, s4["wake_median_ms"])
        self.assertAlmostEqual(1, s4["wake_over_20_share"])
        self.assertAlmostEqual(100, s4["wake_longest_ms"])


class Statement5(Reckoned):
    def json_replies(self, ms: list[int]) -> Outcome:
        parts = good()
        parts["json"] = replies("json", ms, [7000000] * 10, [5] * 10)
        return self.reckon(parts)

    def test_s006_s005_the_longest_json_reply_at_most_250_ms(self) -> None:
        cases = [([10] * 9 + [250], "holds"), ([10] * 9 + [251], "fails"), ([250] * 10, "holds")]
        for ms, verdict in cases:
            with self.subTest(longest=max(ms)):
                s5 = self.form(self.json_replies(ms), "s005", verdict)
                self.assertEqual(max(ms), s5["reply_longest_ms"])

    def test_s006_s005_the_reply_as_bytes_is_in_no_rule(self) -> None:
        parts = good()
        parts["binary"] = replies("binary", [900] * 10, [4000000] * 10, [800] * 10)
        s5 = self.form(self.reckon(parts), "s005", "holds")
        self.assertEqual((900, 900, 4000000, 800), tuple(s5[k] for k in (
            "binary_median_ms", "binary_longest_ms", "binary_bytes", "binary_rust_ms")))


class Lacking(Reckoned):
    """A session that lacks a statement's part gives no result for it and says so."""

    def lacking(self, name: str, change) -> None:
        parts = good()
        change(parts)
        out = self.reckon(parts)
        self.assertNotIn(name, out.results, out.describe())
        self.assertIn(
            name,
            [line.split()[0] for line in out.stdout.splitlines() if line.startswith(f"{name} no result")],
            out.describe(),
        )
        for other in STATEMENTS:
            if other != name:
                self.form(out, other, "holds")

    def test_s006_a_statement_whose_part_is_missing_has_no_result_and_the_rest_have(self) -> None:
        def drop(*names: str):
            return lambda parts: [parts.pop(n) for n in names]

        def only_warm_up(part: str, name: str):
            def change(parts):
                parts[part] = leg(name, [])
            return change

        cases = {
            "s001": [drop("pinch-far"), drop("stutter-far"), drop("owner-far"), only_warm_up("far", "far")],
            "s002": [drop("pinch-through"), drop("stutter-near"), drop("owner-near"), drop("full-28"), drop("pinch-near"), drop("ink")],
            "s003": [drop("atlas"), drop("quarters")],
            "s004": [drop("context"), drop("wake"), drop("sheet-back")],
            "s005": [drop("json"), drop("binary"), lambda p: p.update(json=p["json"][:9]), lambda p: p.update(binary=p["binary"][:9])],
        }
        for name, changes in cases.items():
            for index, change in enumerate(changes):
                with self.subTest(statement=name, change=index):
                    self.lacking(name, change)


class Scripted(Reckoned):
    def test_s006_a_scripted_session_gives_no_result_file_and_prints_its_numbers(self) -> None:
        # What a scripted run writes: no owner's half minute, no answer, no sleep. Wrong if: a
        # statement lacking a part prints none of the numbers that the lines present give.
        parts = good()
        parts["head"] = [f"session commit={COMMIT} scripted=1"]
        for name in ("owner-far", "stutter-far", "owner-near", "stutter-near", "context", "wake", "sheet-back"):
            del parts[name]
        out = self.reckon(parts)
        self.assertEqual([], out.files)
        printed = {}
        missing: dict[str, list[str]] = {}
        for line in out.stdout.splitlines():
            words = line.split()
            if len(words) >= 4 and words[0] in STATEMENTS and words[1:3] == ["no", "result"]:
                missing.setdefault(words[0], []).append(words[3])
            elif len(words) == 3 and words[0] in STATEMENTS:
                printed[(words[0], words[1])] = words[2]
        for key, value in {
            ("s001", "far_median_ms"): 16,
            ("s001", "pinch_far_p95_ms"): 18,
            ("s002", "chars_tiles_max"): 1600,
            ("s002", "chars_glyphs"): 3100,
            ("s002", "least_cell_px"): 28,
            ("s002", "ink_small"): 1200,
            ("s002", "ink_large"): 17000,
            ("s001", "far_tiles_min"): 60000,
            ("s001", "pinch_far_tiles_min"): 100,
            ("s003", "max_texture"): 16384,
            ("s005", "reply_longest_ms"): 200,
            ("s005", "binary_rust_ms"): 1,
        }.items():
            self.assertIn(key, printed, out.stdout)
            self.assertAlmostEqual(value, float(printed[key]), places=6)
        names = lambda statement: {k[1] for k in printed if k[0] == statement}  # noqa: E731
        self.assertEqual(leg_names("far", "pinch_far") | {"far_tiles_min", "pinch_far_tiles_min"}, names("s001"))
        self.assertEqual(
            leg_names("full_28", "pinch_near", "pinch_through")
            | {"chars_tiles_max", "chars_glyphs", "area_width", "area_height", "pixel_ratio", "chars_needed", "least_cell_px"}
            | {"ink_small", "ink_large"},
            names("s002"),
        )
        self.assertEqual(S3_NAMES, names("s003"))
        self.assertEqual(set(), names("s004"))
        self.assertEqual(S5_NAMES, names("s005"))
        # One line for each part that is missing, and none for a statement that lacks nothing.
        self.assertEqual({"s001": ["owner-far", "stutter-far"], "s002": ["owner-near", "stutter-near"],
                          "s004": ["context", "sheet-back", "wake"]},
                         {k: sorted(v) for k, v in missing.items()}, out.stdout)


class ScriptedParts(Reckoned):
    def scripted(self, **changes) -> Outcome:
        parts = good()
        parts["head"] = [f"session commit={COMMIT} scripted=1"]
        for name in ("owner-far", "stutter-far", "owner-near", "stutter-near", "context", "wake", "sheet-back"):
            del parts[name]
        for name, lines in changes.items():
            if lines is None:
                del parts[name]
            else:
                parts[name.replace("_", "-")] = lines
        return self.reckon(parts)

    @staticmethod
    def lines(out: Outcome, statement: str) -> tuple[set[str], list[str]]:
        printed, missing = set(), []
        for line in out.stdout.splitlines():
            words = line.split()
            if words[:1] == [statement] and words[1:3] == ["no", "result"]:
                missing.append(words[3])
            elif len(words) == 3 and words[0] == statement:
                printed.add(words[1])
        return printed, missing

    def test_s006_a_scripted_session_without_the_ink_line_says_so_and_prints_the_rest(self) -> None:
        # Wrong if: the missing ink line costs the numbers of statement 2, or is not named.
        out = self.scripted(ink=None)
        self.assertEqual([], out.files)
        printed, missing = self.lines(out, "s002")
        self.assertTrue({"chars_tiles_max", "least_cell_px"} <= printed and not {"ink_small", "ink_large"} & printed, out.stdout)
        self.assertEqual(["ink", "owner-near", "stutter-near"], sorted(missing), out.stdout)

    def test_s006_a_scripted_session_of_an_older_log_prints_what_it_can_without_the_tiles(self) -> None:
        # Wrong if: a frame without `tiles` costs a leg its nine numbers, or the missing numbers are not named.
        parts = good()
        out = self.scripted(far=without_tiles(parts["far"]), pinch_far=without_tiles(parts["pinch-far"]))
        printed, missing = self.lines(out, "s001")
        self.assertEqual(leg_names("far", "pinch_far"), printed, out.stdout)
        self.assertEqual(["far-tiles", "owner-far", "pinch-far-tiles", "stutter-far"], sorted(missing), out.stdout)
        self.assertEqual([], out.files)


class Told(Reckoned):
    def test_s006_both_folders_are_given_and_nothing_is_assumed(self) -> None:
        self.assertEqual([f"{n}.json" for n in STATEMENTS], self.reckon(good()).files)
        session = self.folder("f6-session-")
        results = self.folder("f6-results-")
        elsewhere = self.folder("f6-cwd-")
        (session / "session.log").write_text("\n".join(line for lines in good().values() for line in lines) + "\n")
        before = self.snapshot()
        for words in ([], ["--session", str(session)], ["--results", str(results)]):
            with self.subTest(words=words):
                done = run([sys.executable, str(RECKON), *words], cwd=elsewhere, timeout=120)
                self.assertNotEqual(0, done.returncode, said(done))
                self.assertEqual(before, self.snapshot(), "something under harness/F.6/ changed")
                self.assertEqual([], list(elsewhere.iterdir()))
                self.assertEqual([], list(results.iterdir()))
                self.assertEqual(["session.log"], [p.name for p in session.iterdir()])


if __name__ == "__main__":
    unittest.main()
