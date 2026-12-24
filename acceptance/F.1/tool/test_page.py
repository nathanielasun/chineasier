"""The page's words that the brief's round five gives word for word (W3, W4, W6, W7, W9), and the sheet's.

Only those sentences are tried: wording that the brief leaves to the builder is not. The page is read as text: every file
under `harness/F.1/app/page/`, with the markup taken out and the white space made one space, so that a sentence may stand
across lines or have a key's `<kbd>` tag inside it; each sentence must stand whole in one string, as the brief gives it.
Nothing is started: the page is read in the working copy.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from f1 import HARNESS

PAGE = HARNESS / "app" / "page"
SHEET = HARNESS / "README.md"


def plain(text: str) -> str:
    text = re.sub(r"<[^>]*>", "", text)
    text = text.replace("&nbsp;", " ").replace("`", "").replace("**", "")
    return re.sub(r"\s+", " ", text)


def page_text() -> str:
    return plain("\n".join(path.read_text() for path in sorted(PAGE.rglob("*")) if path.is_file() and path.suffix in (".js", ".html")))


def part_text(name: str) -> str:
    return plain((PAGE / "parts" / name).read_text())


class Sentences(unittest.TestCase):
    def test_s019_w3_the_two_counting_waits_no_longer_send_the_owner_to_p(self) -> None:
        # Part 3's text and part 5's said to press P if the clicks or the palms were not counted, while the foot says
        # that P costs the verdict. Both sentences go.
        three = part_text("p03.js")
        five = part_text("p05.js")
        self.assertNotRegex(three, r"[Pp]ress P\b", "part 3's text still sends the owner to P")
        self.assertNotIn("If the clicks are not counted", three)
        self.assertNotRegex(five, r"[Pp]ress P\b", "part 5's text still sends the owner to P")

    def test_s019_w4_every_screen_that_asks_for_t_says_press_t_once_and_let_go(self) -> None:
        # The owner held T down through all of part 1 because the screen said "Press T to hold the pad".
        text = page_text()
        self.assertIn("Press T once and let go: the pad is then held.", text)
        self.assertNotRegex(text, r"[Pp]ress T (?!once and let go)", "a screen still asks for T in other words")

    def test_s019_w4_the_sheet_says_the_same(self) -> None:
        self.assertIn("Press T once and let go: the pad is then held.", plain(SHEET.read_text()))

    def test_s019_w6_the_choice_of_the_slide_is_asked_in_these_words(self) -> None:
        self.assertIn(
            "Touch the pad and keep the finger down. Slide until the light is on the mark. Then lift.", page_text()
        )

    def test_s019_w7_the_question_of_parts_15_and_16_says_while_the_pad_was_held(self) -> None:
        # The pointer was given back before a question that did not say "while the pad was held".
        text = page_text()
        self.assertIn("While the pad was held, before this question appeared, did you see the pointer?", text)

    def test_s019_w9_the_trial_says_what_was_seen_and_no_more(self) -> None:
        text = part_text("trial.js")
        self.assertIn("That touch was not in the lower left quarter of the pad.", text)
        self.assertNotIn("does not count from its lower left", text, "the trial's old warning is still there")

    def test_s019_x6_a_finger_that_is_down_too_soon_is_told_so_under_the_stage(self) -> None:
        # A finger already down when a target is reported, or set down in the 300 ms after, makes no choice and got no
        # light, and nothing said so. The page now shows this sentence under the stage while that finger stays down. Only
        # the words are tried here: that it shows under the stage and goes when the finger lifts is the page's behaviour.
        self.assertIn("Too soon. Lift and touch again.", page_text())


PACE = (
    "The count rises only while the finger is moving. Cross the pad in about three to four seconds, "
    "and begin a new stroke when you reach the edge."
)


class SlowStrokePace(unittest.TestCase):
    def test_s019_y1_part_5_tells_the_owner_that_the_count_rises_only_while_the_finger_moves(self) -> None:
        # The count of the slow stroke rises only if the finger has moved 4 mm in the 200 ms before the heel touches, and
        # nothing told the owner to keep it moving. The sentence stands in part 5's own screen, whole.
        self.assertIn(PACE, part_text("p05.js"))

    def test_s019_y1_the_sheet_says_the_same(self) -> None:
        self.assertIn(PACE, plain(SHEET.read_text()))


if __name__ == "__main__":
    unittest.main()
