"""N3: the brush's width rule of `harness/F.1/app/src/brush.rs`, compiled and run alone.

The unit's acceptance tests reach the application's own code only through a start of the application, and no start draws
a stroke by hand: a rehearsal plays points that are made up. So `brush.rs`, which is pure (std only: it makes no call of
any kind, links nothing and names nothing of the crate), is taken in by its path into `rust/brush_rule.rs`, which is compiled
here by `rustc --test` alone, in a folder outside the tree, and run, as `places.rs` is in `test_places.py`. Each Rust test
is one sub-test below. Nothing of AppKit or of the cursor is compiled or run, and the application is not started.

The file and its signature are fixed by `harness/F.1/SESSION.md`, "The brush's width (N3)". At the time these tests were
written `brush.rs` did not exist, so every sub-test fails on the compile.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from f1 import HARNESS

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "rust" / "brush_rule.rs"
BRUSH = HARNESS / "app" / "src" / "brush.rs"
NAMES = [
    "the_constants_are_the_briefs",
    "the_worked_stroke_gives_g_and_g_full_at_every_point",
    "the_force_taken_as_full_belongs_to_each_point_and_a_point_with_no_force_uses_its_own",
    "an_empty_stroke_has_no_widths",
    "a_stroke_of_one_point_has_its_own_share_to_the_power_and_no_speed",
    "the_first_point_takes_the_share_of_the_second_when_it_arrives",
    "from_the_second_point_on_a_stroke_so_far_gives_the_widths_of_the_whole_stroke",
    "a_pause_over_the_cap_counts_as_the_cap_for_the_width_and_the_filters",
    "the_speed_over_a_pause_is_the_distance_over_the_whole_time",
    "no_force_at_all_is_a_share_of_point_six_to_the_power",
    "a_point_with_no_force_takes_the_last_force_the_stroke_had",
    "a_force_above_the_force_taken_as_full_is_a_full_share_and_no_more",
    "the_two_ways_differ_only_after_a_fall",
    "a_touch_with_no_force_at_all_is_nothing_and_a_touch_of_a_tenth_already_shows",
    "the_form_s_table_of_forces_at_rest_and_at_250_mm_s_for_each_full",
    "a_width_in_mm_is_the_hair_plus_the_rest_of_the_weight_times_g_for_each_weight_and_full",
]


class Brush(unittest.TestCase):
    def test_s019_n3_the_width_rule_of_the_brush_on_the_worked_stroke_and_its_edges(self) -> None:
        rustc = shutil.which("rustc")
        self.assertIsNotNone(rustc, "rustc is not on the path")
        self.assertTrue(BRUSH.is_file(), "harness/F.1/app/src/brush.rs does not exist")
        folder = Path(tempfile.mkdtemp(prefix="chineasier-f1-brush-"))
        self.addCleanup(shutil.rmtree, folder, True)
        binary = folder / "brush_rule"
        built = subprocess.run(
            [rustc, "--edition", "2024", "--test", "-o", str(binary), str(SOURCE)],
            cwd=folder, capture_output=True, text=True, timeout=300, check=False,
        )
        self.assertEqual(built.returncode, 0, "brush.rs and the test did not compile:\n" + built.stderr[-3000:])
        done = subprocess.run([str(binary)], cwd=folder, capture_output=True, text=True, timeout=120, check=False)
        results = dict(re.findall(r"(?m)^test (\w+) \.\.\. (\w+)", done.stdout))
        for name in NAMES:
            with self.subTest(name):
                self.assertEqual(results.get(name), "ok", f"{name}: {results.get(name)}\n{done.stdout[-3000:]}")

    def test_s019_n3_brush_rs_is_pure_so_that_it_can_be_taken_in_by_its_path(self) -> None:
        # The file is compiled alone, with nothing of the crate around it: a line that names `crate::` or `super::`, an
        # `extern`, or a `use` of anything that is not std would not compile there, and would link a call on the system
        # into a test that must not hold one. Read as text, with the comments left out.
        self.assertTrue(BRUSH.is_file(), "harness/F.1/app/src/brush.rs does not exist")
        for number, line in enumerate(BRUSH.read_text().splitlines(), 1):
            code = line.split("//", 1)[0]
            self.assertNotRegex(code, r"\b(crate|super)::|\bextern\b|\bunsafe\b", f"brush.rs:{number}: {line.strip()}")
            use = re.match(r"\s*(?:pub\s+)?use\s+(\w+)", code)
            if use:
                self.assertIn(use.group(1), ("std", "core"), f"brush.rs:{number} uses {use.group(1)}")


if __name__ == "__main__":
    unittest.main()
