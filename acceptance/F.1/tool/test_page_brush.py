"""Round seven, N5, N8, N10, N13 and N14: the page's words of part 19 (the brush) and the sheet's section for the third sitting.

Read as text, in the manner of `test_page.py`: the markup is taken out and the white space made one space. Only what the form fixes
(harness/F.1/SESSION.md, "The page's and the sheet's words of part 19") is tried; the rest of the wording is the builder's. Nothing is
started. What the page does when the owner presses a key, and that no key sounds the alert, is for the sitting.
"""

from __future__ import annotations

import re
import unittest

from test_page import PAGE, SHEET, page_text, plain

PART = PAGE / "parts" / "p19.js"
FAIR = (  # N13: a fair sitting, on the page and on the sheet, in these words (the form's "What a fair sitting is")
    "Write each character whole.",
    "Press Return while the writing is still on the stage.",
    "On the free page, write a good deal.",
)
OLD_HAND = "as it would be to write on paper"  # N14: gone from the sheet and the page
SHEET_HEEL = (
    "Sit and hold your hand as you did in the earlier sittings, with the heel of your hand off the trackpad; "
    "if no ink comes, lift the whole hand and touch again."
)
PAGE_HEEL = "If no ink comes, lift the whole hand and touch again."
COMMAND = "harness/F.1/app/target/debug/f1-harness --hold-the-pointer --session session-3 --parts 19"


def part_source() -> str:
    assert PART.is_file(), "harness/F.1/app/page/parts/p19.js is not there"
    return PART.read_text()


def sheet_sections() -> dict[str, str]:
    """The sheet's sections by their heading line (`## ...`), each with its text as written."""
    found: dict[str, str] = {}
    heading = ""
    for line in SHEET.read_text().splitlines(keepends=True):
        if line.startswith("## "):
            heading = line.strip()
            found[heading] = ""
        elif heading:
            found[heading] += line
    return found


def third_sitting() -> str:
    sections = [text for heading, text in sheet_sections().items() if heading.startswith("## The third sitting")]
    assert len(sections) == 1, f"the sheet has {len(sections)} sections whose heading begins `## The third sitting`, not one"
    return sections[0]


class Page(unittest.TestCase):
    def test_s019_n5_the_eight_characters_stand_in_order_and_the_ninth_step_is_free_writing(self) -> None:
        # Catches the characters in another order, one missing, or a ninth step worded otherwise or put before them.
        source = re.sub(r"""[\s"'`,\[\]]""", "", part_source())
        self.assertIn("十三小口日永好我", source, "the eight characters are not in the brief's order in p19.js")
        text = plain(part_source())
        self.assertIn("Write anything you like", text)

    def test_s019_n5_the_ninth_step_comes_after_the_eight_characters(self) -> None:
        # The first character's place in the file is before the ninth step's words.
        source = part_source()
        self.assertLess(source.index("十"), source.index("Write anything you like"))
        self.assertLess(source.index("我"), source.index("Write anything you like"))

    def test_s019_n5_each_key_is_named_in_a_kbd_element(self) -> None:
        # The weights 1, 2 and 3, the ends E, Space to clear and Return to go on: each is a `<kbd>` of the part's own screen.
        source = part_source()
        for key in ("1", "2", "3", "E", "Space", "Return"):
            with self.subTest(key):
                self.assertRegex(source, rf"<kbd>\s*{key}\s*</kbd>", f"the screen does not name {key} in a <kbd> element")

    def test_s019_n5_the_three_weights_are_written_in_millimetres(self) -> None:
        text = plain(part_source())
        for words in ("0.8 to 2.9 mm", "1.1 to 3.8 mm", "1.4 to 5.0 mm"):
            with self.subTest(words):
                self.assertIn(words, text)

    def test_s019_n5_the_foot_shows_the_weight_and_the_ends_in_words(self) -> None:
        text = part_source()
        for word in ("Weight", "Ends", "thinning", "full"):
            with self.subTest(word):
                self.assertIn(word, text)

    def test_s019_n5_the_character_stands_above_the_stage_and_never_in_it(self) -> None:
        # The text section comes before the stage in index.html; part 19 shows the character through `h.say` or the prompt
        # of `h.padStage`, and makes no mark (`h.mark`, which paints inside the stage). Its element is of the Chinese language,
        # so that the system's own Chinese font is taken, and the page names no font file.
        html = (PAGE / "index.html").read_text()
        self.assertLess(html.index('id="text"'), html.index('id="stage"'))
        source = part_source()
        self.assertRegex(source, r"h\.(say|padStage)\(")
        self.assertIn("h.padStage(", source)
        self.assertNotIn("h.mark(", source)
        self.assertRegex(source, r"""lang=["']?zh""")
        for path in sorted(PAGE.rglob("*")):
            if path.is_file() and path.suffix in (".js", ".html", ".css"):
                self.assertNotIn("@font-face", path.read_text(), f"{path.name} names a font file")

    def test_s019_n5_part_19_is_loaded_last_among_the_parts(self) -> None:
        scripts = re.findall(r'<script src="([^"]+)"', (PAGE / "index.html").read_text())
        self.assertIn("parts/p19.js", scripts)
        self.assertGreater(scripts.index("parts/p19.js"), scripts.index("parts/p17.js"))
        self.assertLess(scripts.index("parts/p19.js"), scripts.index("start.js"))
        self.assertIn("part: 19", part_source())

    def test_s019_n5_the_three_questions_are_asked_in_their_words_and_in_order(self) -> None:
        # Lag, then right, then the pointer's question, each by its name and with its words.
        source = part_source()
        text = plain(source)
        asked = (
            ("s023_lag", "Did the ink trail behind your finger?"),
            ("s023_right", "Is this how the brush should look?"),
            ("s023_seen", "While the pad was held, before this question appeared, did you see the pointer?"),
        )
        last = -1
        for name, words in asked:
            with self.subTest(name):
                self.assertIn(words, text)
                self.assertIn(name, source)
                here = source.index(name)
                self.assertGreater(here, last, "the questions are not in the order lag, right, seen")
                last = here

    def test_s019_n13_the_first_screen_says_how_a_fair_sitting_is_written(self) -> None:
        # Write each character whole, press Return while the writing is on the stage, and write a good deal on the free page:
        # each sentence whole. Catches one of the three missing or worded otherwise.
        text = plain(part_source())
        for sentence in FAIR:
            with self.subTest(sentence):
                self.assertIn(sentence, text)

    def test_s019_n14_the_first_screen_says_to_lift_the_whole_hand_if_no_ink_comes(self) -> None:
        # The heel of the hand is the pen where it lands first and the finger then draws nothing: the screen says the way out.
        self.assertIn(PAGE_HEEL, plain(part_source()))

    def test_s019_n14_the_page_no_longer_has_the_hand_as_on_paper(self) -> None:
        # Passes on the code as it stands (the page never had the sentence): it keeps the sentence from being put there.
        self.assertNotIn(OLD_HAND, page_text())


class Sheet(unittest.TestCase):
    def test_s019_n8_the_table_of_the_parts_has_a_row_for_19_after_17(self) -> None:
        rows = [line for line in SHEET.read_text().splitlines() if re.match(r"\| \d+ \|", line)]
        numbers = [int(re.match(r"\| (\d+) \|", row).group(1)) for row in rows]  # type: ignore[union-attr]
        self.assertIn(19, numbers)
        self.assertEqual(numbers[-1], 19, "the row of 19 is the last")
        self.assertEqual(numbers[-2], 17)
        self.assertRegex(rows[-1].lower(), r"brush")

    def test_s019_n8_the_third_sitting_says_five_minutes_the_adapter_sitting_and_the_keys(self) -> None:
        raw = third_sitting()
        text = plain(raw)
        for word in ("five minutes", "adapter", "sit", "--parts 19"):
            with self.subTest(word):
                self.assertIn(word, text)
        for key in ("1", "2", "3", "E", "Space", "Return"):
            with self.subTest(key):
                self.assertRegex(raw, rf"<kbd>\s*{key}\s*</kbd>|`{key}`", f"the section does not name the key {key}")

    def test_s019_n10_the_third_sitting_gives_one_command_whole_from_the_top_of_the_repository(self) -> None:
        # One indented line starts the harness and it is the form's command; nothing `cd`s into the application's folder.
        raw = third_sitting()
        starts = [line for line in raw.splitlines() if "f1-harness" in line]
        self.assertEqual([line.strip() for line in starts], [COMMAND], "the one command, given whole")
        self.assertTrue(starts[0].startswith("    ") and not starts[0].startswith("     "), "the command is a line indented four spaces")
        self.assertNotRegex(raw, r"\bcd\b")

    def test_s019_n10_the_third_sitting_asks_for_no_folder_and_no_reckoning(self) -> None:
        raw = third_sitting()
        for word in ("mkdir", "reckon.py", "python3"):
            with self.subTest(word):
                self.assertNotIn(word, raw)
        text = plain(raw)
        self.assertIn("full path", text)
        self.assertIn("last line", text)
        self.assertRegex(text, r"tell the lead", "the section says to tell the lead")
        self.assertRegex(text, r"copies .{0,40}session's folder out of the repository and reckons it")

    def test_s019_n10_every_older_section_that_gives_the_reckoning_says_the_lead_runs_it_now(self) -> None:
        # The older commands stay for the record: each section that has `reckon.py` says, before the first, the sentence.
        sentence = "The lead runs the reckoning now."
        seen = 0
        for heading, text in sheet_sections().items():
            # A section gives the command where an indented line holds it; prose that names the file (the last section does) is no command.
            command = re.search(r"(?m)^    .*reckon\.py", text)
            if command and not heading.startswith("## The third sitting"):
                seen += 1
                with self.subTest(heading):
                    self.assertIn(sentence, plain(text[: command.start()]))
        self.assertGreaterEqual(seen, 3, "the sheet's older sections that give the reckoning's command were not found")

    def test_s019_n13_the_third_sitting_says_how_a_fair_sitting_is_written(self) -> None:
        # The same three sentences as the page's, in the third sitting's section. Catches a sheet that tells the owner less.
        text = plain(third_sitting())
        for sentence in FAIR:
            with self.subTest(sentence):
                self.assertIn(sentence, text)

    def test_s019_n14_the_third_sitting_keeps_the_heel_off_the_trackpad(self) -> None:
        # The new sentence stands whole in the section.
        self.assertIn(SHEET_HEEL, plain(third_sitting()))

    def test_s019_n14_the_old_sentence_on_the_hand_is_gone_from_the_whole_sheet(self) -> None:
        # Gone, not only moved out of the third sitting's section: the second sitting's section must not carry it either.
        self.assertNotIn(OLD_HAND, plain(SHEET.read_text()))


if __name__ == "__main__":
    unittest.main()
