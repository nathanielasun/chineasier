"""Round eight's second pass, R10 and (for the page's side) R11: what part 19's page draws of a stroke's first point, and where the
force taken as full starts.

`harness/F.1/app/page/parts/p19.js` is run in `node` against a made-up page (`p19_drive.js`): canvases that record each disc they are
asked to draw, and a harness object with the few methods the part calls. Nothing of the application is started and nothing is drawn
on a screen. The numbers asked for are the form's (`harness/F.1/SESSION.md`, "A stroke's first point (N16, R10)" and rule step 6):
the hair is `BRUSH_HAIR_MM` 0.15 mm of the pad across, and no piece is drawn narrower than one point of the screen.

The made-up stage is 128 mm across the pad. At 1,280 pixels and one pixel to the point a millimetre is 10 pixels, so the hair's
radius is 0.75 and a width of share `g` at weight 2 (greatest width 3.8 mm) has the radius `(0.15 + 3.65 g) / 2 x 10`. At 320
pixels and two pixels to the point a millimetre is 2.5 pixels, so the hair's radius would be 0.19 and the one point of the
screen, 1 pixel of radius, takes its place.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import unittest
from pathlib import Path

from f1 import HARNESS

DRIVER = Path(__file__).resolve().parent / "p19_drive.js"
PART = HARNESS / "app" / "page" / "parts" / "p19.js"
NO_FORCE = 0.6**0.7  # the share of no force, as the rule has it at rest
HAIR_PX = 0.15 / 2 * 10  # large stage: 10 px to the mm
HAIR_SMALL_PX = 1.0  # small stage at 2 px to the point: the hair (0.19 px) is under one point of the screen, so its half


def rule_px(g: float) -> float:
    """The radius in pixels, on the large stage, of a point of share `g` at weight 2."""
    return (0.15 + 3.65 * g) / 2 * 10


def driven() -> dict:
    node = shutil.which("node")
    assert node, "node is not on the path: the page's drawing cannot be tried"
    assert PART.is_file(), "harness/F.1/app/page/parts/p19.js is not there"
    done = subprocess.run([node, str(DRIVER), str(PART)], capture_output=True, text=True, timeout=120, check=False)
    assert done.returncode == 0, f"the made-up page failed: {done.stderr[-2000:]}"
    return json.loads(done.stdout)


class Landing(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.out = driven()

    def radii(self, name: str, canvas: str) -> list[float]:
        return self.out[name][canvas]

    def assertRadii(self, got: list[float], want: list[float], note: str) -> None:
        self.assertEqual(len(got), len(want), f"{note}: radii drawn {got}, wanted {want}")
        for a, b in zip(got, want):
            self.assertAlmostEqual(a, b, places=6, msg=f"{note}: radii drawn {got}, wanted {want}")

    def test_s019_r10_a_stroke_of_one_point_that_has_not_ended_is_drawn_at_the_hair(self) -> None:
        # FAILS on the code as it stands (it draws the landing at the share of no force, a disc 2.7 mm across). The landing is one disc, as
        # wide as the hair (0.15 mm: radius 0.75 px here), on the canvas of strokes being written, and nothing is on the ink yet. A landing
        # whose point came with a force is drawn so too: the stroke has one point and has not ended.
        self.assertRadii(self.radii("landing", "wet"), [HAIR_PX], "a landing with no force")
        self.assertRadii(self.radii("landing", "ink"), [], "a landing is not on the ink")
        self.assertRadii(self.radii("landing_with_force", "wet"), [HAIR_PX], "a landing whose point came with a force")

    def test_s019_r10_the_hair_is_never_drawn_under_one_point_of_the_screen(self) -> None:
        # FAILS on the code as it stands. On the small stage at two pixels to the point the hair is 0.19 px in radius: the disc is
        # one point of the screen across (radius 1 px), as step 6 of the rule has it, and no less.
        self.assertRadii(self.radii("landing_small_stage", "wet"), [HAIR_SMALL_PX], "the least piece drawn")

    def test_s019_r10_a_taps_landing_is_the_hair_until_its_lift_comes(self) -> None:
        # FAILS on the code as it stands. A tap is a landing and a lift: between them the stroke has one point and has not ended.
        self.assertRadii(self.radii("tap_landing", "wet"), [HAIR_PX], "a tap's landing, before its lift")

    def test_s019_r10_from_the_second_point_the_stroke_is_drawn_as_the_rule_has_it(self) -> None:
        # Passes on the code as it stands: it keeps the fix from drawing the whole stroke at the hair. The second point has come with
        # share 0.8 and so has settled the first at 0.8 (`g0`): two discs of the same radius, the rule's, 15.35 px, none at the hair.
        self.assertRadii(self.radii("second_point", "wet"), [rule_px(0.8), rule_px(0.8)], "after the second point")

    def test_s019_r10_a_stroke_that_ends_with_no_force_is_a_disc_at_the_share_of_no_force(self) -> None:
        # Passes on the code as it stands: the form keeps what is drawn "as now". A tap's lift ends the stroke with both points
        # without force: on the ink, one disc (the two points are in one place) at the share of no force, 0.6^0.7, radius 13.51 px,
        # and nothing left on the canvas of strokes being written. A stroke of one point whose touch is cancelled is the same.
        self.assertRadii(self.radii("tap_lift", "ink"), [rule_px(NO_FORCE)], "a tap, at its lift")
        self.assertRadii(self.radii("tap_lift", "wet"), [], "a finished tap is not on the wet canvas")
        self.assertRadii(self.radii("cancelled", "ink"), [rule_px(NO_FORCE)], "a stroke of one point, ended")
        self.assertRadii(self.radii("cancelled", "wet"), [], "an ended stroke is not on the wet canvas")


class Start(unittest.TestCase):
    """R11: the force taken as full starts at 120 on the page and the key F steps it 200, 320, 120, 200."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.out = driven()

    def test_s019_r11_the_page_starts_at_120_and_the_key_f_steps_it_through_200_320_and_120(self) -> None:
        # FAILS on the code as it stands (it starts at 200: the first press gives 320). The foot shows `Full at N` for the value that
        # stands, the application is told each value (`brush_full`, first the start's), and `brush_set` names the new one at each press.
        presses = self.out["f_presses"]
        self.assertEqual([x["foot"] for x in presses], [120, 200, 320, 120, 200], f"the foot's `Full at` after 0 to 4 presses: {presses}")
        self.assertEqual([x["set"] for x in presses], [None, 200, 320, 120, 200], f"the `full` of the latest `brush_set` after each press: {presses}")
        self.assertEqual(self.out["brush_full_calls"], [120, 200, 320, 120, 200], "the values the application is told, the start's first")


if __name__ == "__main__":
    unittest.main()
