"""Round seven, N5, N8, N10, N13 and N14, and round eight, R1, R2 and R7: the page's words of part 19 (the brush) and the sheet's
sections for the third and the fourth sitting. Round eight changed the words of the weights (a weight is its greatest width alone), named
the key F, gave the foot the force taken as full, and added the fourth sitting's section.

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
COMMAND_4 = "harness/F.1/app/target/debug/f1-harness --hold-the-pointer --session session-4 --parts 19"
OLD_WEIGHTS = ("0.8 to 2.9 mm", "1.1 to 3.8 mm", "1.4 to 5.0 mm")  # R1: gone from the page and from the fourth sitting's section
NEW_WEIGHTS = ("up to 2.9 mm", "up to 3.8 mm", "up to 5.0 mm")
CLOSING_SENTENCE = (  # R14, in the plain text (the backticks of the form's file are taken out by `plain`)
    "The third sitting, part 19 alone, decided statement 23 by the rule of round seven: its result stands in harness/F.1/s023.json "
    "until the fourth sitting's result replaces it, and the third sitting's log is not reckoned by a later reckoning, "
    "whose rule for statement 23 is another."
)
F_SENTENCE = "If your ordinary strokes look too thin or too thick, press F: the foot shows the force taken as full."  # R11: the first screen and the fourth sitting, whole
F_WORDS = "F steps the force taken as full through 120, 200 and 320"  # R2: the plain text of the key's element and its sentence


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


def fourth_sitting() -> str:
    sections = [text for heading, text in sheet_sections().items() if heading.startswith("## The fourth sitting")]
    assert len(sections) == 1, f"the sheet has {len(sections)} sections whose heading begins `## The fourth sitting`, not one"
    return sections[0]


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
        # The weights 1, 2 and 3, the ends E, the force taken as full F (R2), Space to clear and Return to go on: each is a `<kbd>`
        # of the part's own screen.
        source = part_source()
        for key in ("1", "2", "3", "E", "F", "Space", "Return"):
            with self.subTest(key):
                self.assertRegex(source, rf"<kbd>\s*{key}\s*</kbd>", f"the screen does not name {key} in a <kbd> element")

    def test_s019_r1_the_three_weights_are_written_as_their_greatest_width_in_millimetres(self) -> None:
        # Changed (R1): a weight is its greatest width alone, so the screen says `up to 2.9 mm`, `up to 3.8 mm`, `up to 5.0 mm`, and
        # the round-seven ranges (0.8 to 2.9 mm and the others), which the brush no longer has, are gone from the whole page.
        text = plain(part_source())
        for words in NEW_WEIGHTS:
            with self.subTest(words):
                self.assertIn(words, text)
        for words in OLD_WEIGHTS:
            with self.subTest(words):
                self.assertNotIn(words, page_text())

    def test_s019_r2_the_screen_says_what_f_does(self) -> None:
        # The key F in its element, and its sentence in the form's words: it steps the force taken as full through 120, 200 and 320.
        # Catches a key that is named and not explained, or explained with other values.
        text = plain(part_source())
        self.assertIn(F_WORDS, text)

    def test_s019_r11_the_first_screen_says_what_f_is_for(self) -> None:
        # FAILS on the code as it stands. R11: the force taken as full starts at 120, which the owner may find too thin or too thick, so the screen says,
        # whole and in the form's words, that F is the remedy and where its value is shown.
        self.assertIn(F_SENTENCE, plain(part_source()))

    def test_s019_r11_the_first_screen_no_longer_says_that_the_start_is_200(self) -> None:
        # FAILS on the code as it stands (it says `200 at the start`). The part starts at 120: neither the first screen nor the foot may name 200 as the start.
        self.assertNotRegex(plain(part_source()), r"200 (?:is |at |as )?(?:the )?start")

    def test_s019_r2_the_foot_shows_the_weight_the_ends_and_the_force_taken_as_full_in_words(self) -> None:
        # Changed (R2): the foot says `Full at` beside `Weight` and `Ends`, and the three values stand in the part's file.
        text = part_source()
        for word in ("Weight", "Ends", "Full at", "thinning", "full", "120", "200", "320"):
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

    def test_s019_r7_the_fourth_sitting_says_five_minutes_the_adapter_sitting_the_keys_and_the_new_key(self) -> None:
        # The section follows the third sitting's, names the keys (F among them, in its element or in backticks) and says what F does
        # in the form's words. Catches a section without the new key or with its words altered.
        raw = fourth_sitting()
        headings = list(sheet_sections())
        fourth = next(i for i, heading in enumerate(headings) if heading.startswith("## The fourth sitting"))
        third = next(i for i, heading in enumerate(headings) if heading.startswith("## The third sitting"))
        self.assertGreater(fourth, third, "the fourth sitting's section stands after the third's")
        text = plain(raw)
        for word in ("five minutes", "adapter", "sit", "--parts 19"):
            with self.subTest(word):
                self.assertIn(word, text)
        for key in ("1", "2", "3", "E", "F", "Space", "Return"):
            with self.subTest(key):
                self.assertRegex(raw, rf"<kbd>\s*{key}\s*</kbd>|`{key}`", f"the section does not name the key {key}")
        self.assertIn(F_WORDS, text)

    def test_s019_r11_the_fourth_sitting_says_what_f_is_for(self) -> None:
        # FAILS on the code as it stands. The same sentence as the first screen's, whole, in the section that the owner reads before the sitting.
        self.assertIn(F_SENTENCE, plain(fourth_sitting()))

    def test_s019_r11_the_fourth_sitting_does_not_say_that_the_start_is_200(self) -> None:
        # The start is 120. Catches a sheet whose sentence on F still names 200 as where the part begins.
        self.assertNotRegex(plain(fourth_sitting()), r"200 (?:is |at |as )?(?:the )?start")

    def test_s019_r7_the_fourth_sitting_gives_one_command_for_session_four_whole_from_the_top_of_the_repository(self) -> None:
        # One indented line starts the harness and it is the form's command, with the session's name `session-4` and not `session-3`
        # (a second start of session-3 would be refused or would take up the part again); nothing `cd`s into the application's folder.
        raw = fourth_sitting()
        starts = [line for line in raw.splitlines() if "f1-harness" in line]
        self.assertEqual([line.strip() for line in starts], [COMMAND_4], "the one command, given whole")
        self.assertTrue(starts[0].startswith("    ") and not starts[0].startswith("     "), "the command is a line indented four spaces")
        self.assertNotRegex(raw, r"\bcd\b")
        self.assertNotIn("session-3", raw)

    def test_s019_r7_the_fourth_sitting_asks_for_no_folder_and_no_reckoning_and_says_who_reckons(self) -> None:
        raw = fourth_sitting()
        for word in ("mkdir", "reckon.py", "python3"):
            with self.subTest(word):
                self.assertNotIn(word, raw)
        text = plain(raw)
        self.assertIn("full path", text)
        self.assertIn("last line", text)
        self.assertRegex(text, r"tell the lead", "the section says to tell the lead")
        self.assertRegex(text, r"copies .{0,40}session's folder out of the repository and reckons it")

    def test_s019_r7_the_fourth_sitting_has_the_three_sentences_of_a_fair_sitting_and_the_heel(self) -> None:
        # As the third sitting's section has them, in the same words: nothing of the sitting's way is lost by the new section.
        text = plain(fourth_sitting())
        for sentence in (*FAIR, SHEET_HEEL):
            with self.subTest(sentence):
                self.assertIn(sentence, text)

    def test_s019_r7_the_fourth_sitting_does_not_give_the_weights_as_ranges_with_a_floor(self) -> None:
        # R1: the brush has no floor but the hair, so the section says none of the round-seven ranges. (The third sitting's section
        # is the record of that sitting and keeps them.)
        text = plain(fourth_sitting())
        for words in OLD_WEIGHTS:
            with self.subTest(words):
                self.assertNotIn(words, text)

    def test_s019_r14_the_closing_section_says_which_sitting_stands_for_statement_23(self) -> None:
        # FAILS on the code as it stands (the section says that a third sitting "decides statement 23", which the fourth sitting's result will
        # replace). The sentence is the form's, word for word (SESSION.md, "The closing section"): the third sitting's result stands in s023.json until the
        # fourth's replaces it, and the third's log is not reckoned by a later reckoning, whose rule is another. The old sentence is gone.
        text = plain(SHEET.read_text())
        found = re.search(r"## The two sittings", text)
        self.assertIsNotNone(found, "the sheet has no section `The two sittings`")
        section = text[found.start():]
        self.assertIn(CLOSING_SENTENCE, section)
        self.assertNotIn("decides statement 23", section, "the old sentence on the third sitting is still there")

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
