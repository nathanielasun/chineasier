"""W6, the pure part of choosing by touch: the places of `harness/F.1/app/src/places.rs` on the pad's rim, and a touch that
begins less than 300 ms after a target is shown.

The unit's acceptance tests reach the application's own code only through a start of the application, and no start tries a
place on the rim: a rehearsal plays touches that are made up inside the pad. So `places.rs`, which is pure (it makes no
call of any kind and links nothing), is taken in by its path into `rust/places_rim.rs`, which is compiled here by
`rustc --test` alone, in a folder outside the tree, and run. Each Rust test is one sub-test below. Nothing of AppKit or of
the cursor is compiled or run.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "rust" / "places_rim.rs"
NAMES = [
    "a_place_that_reaches_the_pads_edge_holds_the_edge",
    "a_ring_place_on_the_top_row_holds_the_top_rim",
    "an_edge_shared_by_two_places_belongs_to_one_of_them_only",
    "a_place_that_does_not_reach_the_edge_does_not_hold_its_far_side",
    "tiles_that_cover_the_pad_exactly_hold_its_edge",
    "a_touch_that_begins_under_300_ms_after_the_target_is_shown_is_no_choice",
    "after_an_early_touch_the_next_touch_still_chooses_and_300_ms_exactly_is_not_early",
]


class Places(unittest.TestCase):
    def test_s019_w6_places_on_the_rim_and_early_touches(self) -> None:
        rustc = shutil.which("rustc")
        self.assertIsNotNone(rustc, "rustc is not on the path")
        folder = Path(tempfile.mkdtemp(prefix="chineasier-f1-places-"))
        self.addCleanup(shutil.rmtree, folder, True)
        binary = folder / "places_rim"
        built = subprocess.run(
            [rustc, "--edition", "2024", "--test", "-o", str(binary), str(SOURCE)],
            cwd=folder, capture_output=True, text=True, timeout=300, check=False,
        )
        self.assertEqual(built.returncode, 0, "places.rs and the test did not compile:\n" + built.stderr[-3000:])
        done = subprocess.run([str(binary)], cwd=folder, capture_output=True, text=True, timeout=120, check=False)
        results = dict(re.findall(r"(?m)^test (\w+) \.\.\. (\w+)", done.stdout))
        for name in NAMES:
            with self.subTest(name):
                self.assertEqual(results.get(name), "ok", f"{name}: {results.get(name)}\n{done.stdout[-3000:]}")


if __name__ == "__main__":
    unittest.main()
