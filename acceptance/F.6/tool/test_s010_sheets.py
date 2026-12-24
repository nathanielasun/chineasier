"""Statement 10 of unit F.6 (slow): the made-up sheets are placed by file 08 sections 4.3 and 4.4 and
threaded by section 4.18.

The test reads the three files that `f6-harness --sheets-out DIR` writes (`SESSION.md` and the plan's
section 6 give their shape), in the copy of the tree that `f6_support.built` builds, and holds each to a
check written from the text of file 08 alone (`f6_sheet.py`), by the letters of the plan:

(a) `ord` and `w`; (b) no two blocks share a step; (c) each block has a step that is its region's own;
(d) no block lies in a lane, asked twice; (e) the spans; (f) the nearest free block, on every tile of `day`
and on 1,000 tiles of each of `mid` and `full` chosen by a fixed seed; (g) the threads worked out again, on
`day` and `mid` whole and on that sample of `full`; (h) two runs write the same bytes; (i) the trial's
counts (the stage's counts the most over the trial's slide, and `mid`'s stitches left to (g)); (j) the rows of `full` that are `mid`'s; (k) the regions' marks. Where `F6_FACE_DIR` is set a
further test reads the pool of `full` and the digest of the face's `covered.txt`; where it is not, that test
is skipped with the plan's reason (the gate counts a skip as a failure, and the lead sets the variable).

Before each check is trusted, it is tried on a small sheet placed by brute force and on sheets that are each
wrong in one way (`f6_sheet_model.py`): a check that does not find its fault fails the test.
"""

from __future__ import annotations

import hashlib
import json
import math
import time
import unittest
from pathlib import Path

import f6_sheet as fs
import f6_sheet_model as model
from f6_support import FACE_UNSET, SHEETS, built, face_dir, said

CHECK_MINUTES = 15
_clock: list[float] = []
_loaded: dict[str, fs.Sheet] = {}
_sound: list[str] = []


def check_sound() -> list[str]:
    """Tries every check on the small model, once: the good sheet gives no fault, and each mutant is found by the
    check of its letter. Returns what is wrong with the checks."""
    if _sound:
        return [m for m in _sound if m != "ok"]
    found: list[str] = []
    good = fs.Sheet(model.place())
    ords = list(range(len(good.tiles)))
    runs = {
        "a": lambda s: fs.check_a(s), "b": lambda s: fs.check_b(s), "c": lambda s: fs.check_c(s),
        "d": lambda s: fs.check_d(s), "L": lambda s: fs.check_lanes(s), "e": lambda s: fs.check_e(s), "f": lambda s: fs.check_f(s, ords),
        "g": lambda s: fs.check_g(s, None), "i": lambda s: fs.check_i(s), "k": lambda s: fs.check_k(s),
    }  # fmt: skip
    for letter, check in runs.items():
        faults = check(good)
        if faults:
            found.append(f"check ({letter}) finds a fault in a sheet that is right: {faults[:2]}")
    slice_sheet = fs.Sheet(model.with_slice())
    for letter in "cde":
        faults = runs[letter](slice_sheet)
        if faults:
            found.append(f"check ({letter}) finds a fault in a sheet with a later slice that is right: {faults[:2]}")
    for name, (letter, sheet) in model.mutants().items():
        if not runs[letter](fs.Sheet(sheet)):
            found.append(f"check ({letter}) does not find: {name}")
    # The sums of the trial's counts, tried on a hand case: one tile of one slot at i=-1, j=-1 (a block from
    # -1 to 1 across and -2 to 0 down) and one far away at i=200.
    hand = fs.Sheet({
        "sheet": "hand", "settings": {}, "reply": {"tiles": [
            {"i": -1, "j": -1, "w": 2, "slots": ["char:a"], "kind": "word"},
            {"i": 104, "j": 0, "w": 2, "slots": ["char:b"], "kind": "word"},
            {"i": 103, "j": 0, "w": 2, "slots": [None], "kind": "pattern"}],
            "regions": [], "spans": [], "lanes": [], "threads": []},
        "made": {"tile_build": [], "region_build": {}}, "counts": {}, "checks": {},
    })  # fmt: skip
    # At 7 px the stage reaches 700 / 7 + 1 + 16 / 7 = 103.29 units each way across: the tile at 104 is out,
    # the one at 103 (a block from 103 to 105) is in, and each is a block of one row.
    if fs.stage_count(hand, 7) != (2, 1):
        found.append(f"stage_count is {fs.stage_count(hand, 7)}, not (2, 1)")
    # The slide (the trial's 240 positions, the sheet's reach 100 units): at 20 px the stage, widened, is 73.6 by
    # 44.2 units across and down. At the slide's first position its middle stands at x = -80, y = 0, where three
    # tiles of one character each stand (a block from -82 to -80 across, in three rows); one more stands at the
    # sheet's centre. A count with the middle at the centre alone finds that one (1, 1); the slide's most is (3, 3).
    slide = fs.Sheet({
        "sheet": "slide", "settings": {}, "reply": {"tiles": [
            {"i": 0, "j": 0, "w": 2, "slots": ["char:o"], "kind": "word"},
            {"i": -82, "j": 0, "w": 2, "slots": ["char:a"], "kind": "word"},
            {"i": -82, "j": 1, "w": 2, "slots": ["char:b"], "kind": "word"},
            {"i": -82, "j": -1, "w": 2, "slots": ["char:c"], "kind": "word"}],
            "regions": [], "spans": [], "lanes": [], "threads": []},
        "made": {"tile_build": [], "region_build": {}}, "counts": {"reach": 100}, "checks": {},
    })  # fmt: skip
    if fs.stage_count(slide, 20) != (1, 1):
        found.append(f"the count at the centre of the slide sheet is {fs.stage_count(slide, 20)}, not (1, 1)")
    if fs.slide_most(slide, 20, 100) != (3, 3):
        found.append(f"slide_most is {fs.slide_most(slide, 20, 100)}, not (3, 3): a count at the centre alone is not caught")
    if len(fs.slide_middles(100)) != 240 or fs.slide_middles(100)[0] != (-80.0, 0.0):
        found.append("the slide does not have 240 positions, the first at x = -80, y = 0")
    last = fs.slide_middles(100)[-1]
    if abs(last[0] - 80) > 1e-9 or abs(last[1] - 30 * math.sin(9)) > 1e-9:
        found.append(f"the slide's last position is {last}, not (80, 30 sin 9)")
    if abs(fs.whole_size(hand, 1400, 813) - min(700 / 107, 406.5 / 3)) > 1e-9:
        found.append(f"whole_size is {fs.whole_size(hand, 1400, 813)}")
    _sound.extend(found or ["ok"])
    return found


def sheet_named(name: str, which: int = 0) -> fs.Sheet:
    key = f"{which}:{name}"
    if key not in _loaded:
        ran = built().sheets(which)
        path = ran.into / f"{name}.json"
        _loaded[key] = fs.Sheet(json.loads(path.read_text()))
    return _loaded[key]


class Placement(unittest.TestCase):
    def ready(self) -> None:
        self.assertEqual([], check_sound(), "the checks are not sound")
        ran = built().sheets()
        self.assertEqual(0, ran.done.returncode, "--sheets-out is to end with status 0: " + said(ran.done))
        if not _clock:
            _clock.append(time.monotonic())

    def each(self, check, names=SHEETS) -> None:
        self.ready()
        for name in names:
            with self.subTest(sheet=name):
                self.assertEqual([], check(sheet_named(name)))

    def test_s010_a_ord_runs_from_0_with_no_gap_and_w_is_the_slots_and_one(self) -> None:
        self.each(fs.check_a)

    def test_s010_b_no_two_blocks_share_a_step(self) -> None:
        self.each(fs.check_b)

    def test_s010_c_every_block_has_a_step_that_is_its_regions_own(self) -> None:
        self.each(fs.check_c)

    def test_s010_d_no_block_lies_in_a_lane_asked_twice(self) -> None:
        self.each(fs.check_d)

    def test_s010_e_the_spans_cover_the_turn_and_keep_to_their_least_widths(self) -> None:
        self.each(fs.check_e)

    def test_s010_f_no_free_block_nearer_than_a_tiles_own_that_its_region_could_give(self) -> None:
        self.ready()
        for name in SHEETS:
            with self.subTest(sheet=name):
                sheet = sheet_named(name)
                ords = fs.sample_of(len(sheet.tiles), whole=name == "day")
                self.assertEqual([], fs.check_f(sheet, ords))

    def test_s010_g_the_threads_worked_out_again_by_4_18_are_the_files(self) -> None:
        self.ready()
        for name in SHEETS:
            with self.subTest(sheet=name):
                sheet = sheet_named(name)
                ords = None if name != "full" else fs.sample_of(len(sheet.tiles), whole=False)
                self.assertEqual([], fs.check_g(sheet, ords))

    def test_s010_h_two_runs_write_the_same_bytes(self) -> None:
        self.ready()
        second = built().sheets(1)
        self.assertEqual(0, second.done.returncode, said(second.done))
        first = built().sheets(0)
        for name in SHEETS:
            with self.subTest(sheet=name):
                self.assertEqual((first.into / f"{name}.json").read_bytes(), (second.into / f"{name}.json").read_bytes())

    def test_s010_i_the_trials_counts(self) -> None:
        self.each(fs.check_i)

    def test_s010_j_the_rows_of_full_under_13000_and_its_early_regions_are_mids(self) -> None:
        self.ready()
        self.assertEqual([], fs.check_j(sheet_named("full"), sheet_named("mid")))

    def test_s010_k_each_mark_stands_on_the_tile_nearest_its_regions_mean(self) -> None:
        self.each(fs.check_k)

    def test_s010_l_with_the_face_full_is_widened_to_4500_and_names_the_digest_of_its_covered_text(self) -> None:
        folder = face_dir()
        if folder is None:
            self.skipTest(FACE_UNSET)
        self.ready()
        settings = sheet_named("full").settings
        self.assertEqual(4500, settings["pool"])
        digest = hashlib.sha256((folder / "covered.txt").read_bytes()).hexdigest()
        self.assertEqual(digest, settings["covered_sha256"])

    def test_s010_z_the_checks_end_within_15_minutes(self) -> None:
        # Wrong if: the whole test takes more than fifteen minutes on this machine, the build left out.
        self.ready()
        self.assertTrue(_clock, "no check ran before this")
        self.assertLessEqual(time.monotonic() - _clock[0], CHECK_MINUTES * 60)


if __name__ == "__main__":
    unittest.main()
