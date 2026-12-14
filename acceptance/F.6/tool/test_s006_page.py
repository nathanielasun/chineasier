"""Statement 6 of unit F.6, round four: what a reading of the page's files can hold.

No test runs the page. The page needs a web view and the library it draws with, and the gate's
tests under `tool/` are Python's standard library alone, so these tests read the text of the
files under `harness/F.6/app/page/`, of `harness/F.6/app/src/main.rs` and of the sheet,
`harness/F.6/README.md`, for the constants and the sentences that the form (`harness/F.6/SESSION.md`,
the sections "What the page draws" and "Outside every rule") fixes. What cannot be reached
this way (how a square and its ink are drawn, whether a level really holds from one size and
lets go at another) is left to the owner's next sitting and said so by the test writer.

The tests are named for statement 6, since the gate holds a test to the number of a statement
that a test tries.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

from f6_support import HARNESS

PAGE = HARNESS / "app" / "page"
SHEET = HARNESS / "README.md"
NUMBER = r"-?[0-9]+(?:\.[0-9]+)?"


def page_texts() -> dict[str, str]:
    """The page's own scripts, not the library's bundles (`pixi.js`, `pixi-unsafe-eval.js`)."""
    return {p.name: p.read_text() for p in sorted(PAGE.glob("*.js")) if not p.name.startswith("pixi")}


def plain(text: str) -> str:
    """The text as a reader of the panel sees it: no tags, one space between words, plain apostrophes."""
    text = re.sub(r"<[^>]+>", "", text)
    text = text.replace("\\'", "'").replace("&#39;", "'").replace("&rsquo;", "'").replace("’", "'")
    return re.sub(r"\s+", " ", text)


class Page(unittest.TestCase):
    def texts(self) -> dict[str, str]:
        texts = page_texts()
        self.assertTrue({"main.js", "draw.js", "atlas.js"} <= set(texts), f"the page's scripts are not where they were: {sorted(texts)}")
        return texts

    def constant(self, name: str) -> float:
        """The number that `const NAME = <number>;` gives, found once among the page's scripts."""
        found = []
        for file, text in self.texts().items():
            for match in re.finditer(rf"^\s*(?:export\s+)?const {name}\s*=\s*({NUMBER})\s*;", text, re.M):
                found.append((file, float(match.group(1))))
        self.assertEqual(1, len(found), f"`const {name} = <a plain number>;` stands once in the page's scripts: {found}")
        return found[0][1]

    def function(self, name: str) -> str:
        """The text of `async function NAME(` up to the closing brace at the start of a line, in main.js."""
        text = self.texts()["main.js"]
        match = re.search(rf"^(?:async )?function {name}\(.*?^}}$", text, re.M | re.S)
        self.assertIsNotNone(match, f"main.js has no function `{name}`")
        return match.group(0)


class Atlas(Page):
    def test_s006_p1_the_atlas_is_made_at_the_heights_it_is_drawn_at(self) -> None:
        # Wrong if: the smaller size is still the cell's height (28 points) and the larger 112.
        self.assertEqual((14, 56), (self.constant("SMALL_PT"), self.constant("LARGE_PT")))

    def test_s006_p1_the_first_reading_is_kept_as_the_other_one(self) -> None:
        # Wrong if: the first build's sizes (28 and 112) are no longer worked out, so that what it found is lost.
        self.assertEqual((28, 112), (self.constant("SMALL_ALT_PT"), self.constant("LARGE_ALT_PT")))

    def test_s006_p1_the_atlas_has_mipmaps_and_nothing_turns_them_off(self) -> None:
        # Wrong if: the pages are still given to the renderer with the linear filter and no mipmaps.
        texts = self.texts()
        self.assertRegex(texts["atlas.js"], r"autoGenerateMipmaps:\s*true")
        for file, text in texts.items():
            self.assertNotRegex(text, r"autoGenerateMipmaps:\s*false", file)

    def test_s006_p1_the_font_is_one_share_of_its_box_at_both_sizes_and_leaves_the_outline_clear(self) -> None:
        # Wrong if: the share is rounded apart at the two sizes (52 in 56 and 206 in 224), left at
        # 0.92, or made so small that the character is lost. 0.87 leaves the ink within 86 in 100 of the box.
        share = self.constant("FONT_SHARE")
        self.assertTrue(0.6 <= share <= 0.87, share)
        atlas = self.texts()["atlas.js"]
        self.assertNotIn("0.92", atlas)
        self.assertGreaterEqual(len(re.findall(r"\bFONT_SHARE\b", atlas)), 2, "FONT_SHARE is defined and used")


class Levels(Page):
    def test_s006_p2_a_glyph_changes_its_source_up_at_one_height_and_back_at_a_lower_one(self) -> None:
        # Wrong if: the one line at 56 stays for both directions, or the way back is not a tenth lower.
        up, down = self.constant("SOURCE_UP_PX"), self.constant("SOURCE_DOWN_PX")
        self.assertTrue(14 <= up <= 56, f"SOURCE_UP_PX {up} is to lie between the atlas's two sizes")
        self.assertLessEqual(down, 0.9 * up, "back only below a height at least a tenth smaller")
        self.assertGreater(down, 0)
        for file, text in self.texts().items():
            self.assertNotIn("LARGE_FROM_PX", text, f"{file}: the single line for both directions")

    def test_s006_p2_the_builder_says_why_beside_the_height_chosen(self) -> None:
        # Wrong if: SOURCE_UP_PX stands with no comment of the builder's reasons.
        for file, text in self.texts().items():
            lines = text.splitlines()
            for at, line in enumerate(lines):
                if re.match(r"\s*(?:export\s+)?const SOURCE_UP_PX\b", line):
                    above = lines[max(0, at - 6) : at]
                    comment = " ".join(l.strip(" /*") for l in above if l.strip().startswith(("//", "*", "/*")))
                    self.assertGreaterEqual(len(comment.split()), 8, f"{file}: say why the height was chosen, in a comment above it")
                    return
        self.fail("SOURCE_UP_PX is not defined")

    def test_s006_p3_every_line_has_a_smaller_size_at_which_it_goes_again(self) -> None:
        # Wrong if: a level comes at one size and goes at the same one, so that a hand resting on the line makes it blink.
        pairs = {
            "near level": (("LOD_CHAR_PX", 28), ("NEAR_OUT_PX", 27)),
            "a tile's characters": (("CHARS_IN_PX", 14), ("CHARS_OUT_PX", 13)),
            "squares of single characters": (("LOD_CHARS_PX", 120), ("SQUARES_OUT_PX", 118)),
        }
        for what, ((came, came_at), (went, went_at)) in pairs.items():
            with self.subTest(level=what):
                self.assertEqual(came_at, self.constant(came), came)
                self.assertEqual(went_at, self.constant(went), went)
                self.assertLess(self.constant(went), self.constant(came))

    def test_s006_p4_the_owners_pinch_among_the_characters_runs_from_28_to_160_and_does_not_stop_on_a_line(self) -> None:
        # Wrong if: it stops at 120, which is the line of the squares of single characters.
        low, high = self.constant("OWNER_NEAR_MIN_PX"), self.constant("OWNER_NEAR_MAX_PX")
        self.assertEqual((28, 160), (low, high))
        self.assertGreater(high, self.constant("LOD_CHARS_PX"))
        main = self.texts()["main.js"]
        self.assertRegex(
            main,
            r'ownerLeg\(\s*"owner-near"[^;]*OWNER_NEAR_MIN_PX[^;]*OWNER_NEAR_MAX_PX',
            "ownerLeg is given the two constants for owner-near",
        )

    def test_s006_p12_what_does_not_change_stands_as_it_was(self) -> None:
        # Passes on the code as it stands: the legs' lengths, the path of the sweeping leg, the wait
        # for a restored context and the near level's size, so that the next sitting's numbers
        # answer the statements as written.
        for name, value in {
            "LEG_S": 20,
            "OWNER_S": 30,
            "WAKE_S": 10,
            "REPLIES": 10,
            "RESTORE_WAIT_MS": 5000,
            "FULL_28_REACH": 110,
            "LOD_CHAR_PX": 28,
            "LOD_CHARS_PX": 120,
        }.items():
            self.assertEqual(value, self.constant(name), name)
        self.assertRegex(self.function("full28Path"), r"cell:\s*LOD_CHAR_PX")


class Sentences(Page):
    def test_s006_p6_the_old_sentence_about_tiles_keeping_their_characters_is_gone(self) -> None:
        # Wrong if: the untrue sentence stays on the panel or the sheet.
        for file, text in self.texts().items():
            self.assertNotRegex(plain(text), r"keep their characters however far", file)
        self.assertNotRegex(plain(SHEET.read_text()), r"keep their characters however far")

    def test_s006_p6_the_panel_says_what_a_patterns_tile_does(self) -> None:
        # Wrong if: no sentence says that the tile with corner marks shows the marks alone until its characters are 14 px high.
        main = plain(self.texts()["main.js"])
        self.assertRegex(main, r"(?i)a pattern's tile[^.]*corner marks[^.]*marks alone[^.]*14 px")

    def test_s006_p7_the_panel_of_the_sweeping_leg_says_it_is_for_stutter_alone(self) -> None:
        # Wrong if: nothing tells the owner that the characters cannot be read in `full-28`.
        main = plain(self.texts()["main.js"])
        self.assertRegex(main, r"(?i)characters cannot be read in this part[^.]*stutter alone")

    def test_s006_p7_the_sheet_says_the_same(self) -> None:
        sheet = plain(SHEET.read_text())
        self.assertRegex(sheet, r"(?i)characters cannot be read in this part[^.]*stutter alone")

    def test_s006_p8_every_leg_and_the_half_minutes_name_the_two_keys(self) -> None:
        # Wrong if: a leg's note or a half minute's panel does not name F beside `flicker` and G beside `gone`.
        for name in ("leg", "ownerLeg"):
            with self.subTest(function=name):
                body = plain(self.function(name))
                self.assertRegex(body, r"(?i)\bF\b[^.]{0,60}flicker|flicker[^.]{0,60}\bF\b", "the key F and `flicker`")
                self.assertRegex(body, r"(?i)\bG\b[^.]{0,60}gone|gone[^.]{0,60}\bG\b", "the key G and `gone`")

    def test_s006_p8_the_keys_write_a_seen_line_of_each_kind(self) -> None:
        # Wrong if: one key writes both kinds, or a key is read where the frame is made (costing it).
        main = self.texts()["main.js"]
        self.assertRegex(main, r'line\(\s*"seen"')
        self.assertRegex(main, r'what:\s*"flicker"')
        self.assertRegex(main, r'what:\s*"gone"')
        self.assertRegex(main, r"""['"]f['"]""")
        self.assertRegex(main, r"""['"]g['"]""")
        leg = self.function("leg")
        self.assertNotRegex(leg, r'"seen"', "the line is written by a listener of its own, outside the leg's frames")


class Sheet(Page):
    """P11: the sheet for the owner."""

    def owners(self) -> str:
        """The sheet above its section on the reckoning, which stays for the lead."""
        text = SHEET.read_text()
        heading = re.search(r"^## Working out the results\s*$", text, re.M)
        self.assertIsNotNone(heading, "the section on the reckoning keeps its heading `## Working out the results`")
        return text[: heading.start()]

    @staticmethod
    def commands(text: str) -> list[str]:
        return [line[4:] for line in text.splitlines() if re.match(r"^    \S", line)]

    def test_s006_p11_one_whole_command_for_the_session_from_the_top_of_the_repository(self) -> None:
        # Wrong if: the owner is still sent into harness/F.6/app, or the command is split over two.
        commands = self.commands(self.owners())
        session = [c for c in commands if re.fullmatch(r"(?:\./)?harness/F\.6/app/target/release/f6-harness", c.strip())]
        self.assertEqual(1, len(session), commands)

    def test_s006_p11_one_whole_command_for_the_sleep_part_alone(self) -> None:
        commands = self.commands(self.owners())
        sleep = [c for c in commands if re.fullmatch(r"(?:\./)?harness/F\.6/app/target/release/f6-harness --sleep", c.strip())]
        self.assertEqual(1, len(sleep), commands)
        main_rs = (HARNESS / "app" / "src" / "main.rs").read_text()
        self.assertIn('"--sleep"', main_rs, "the application takes --sleep")

    def test_s006_p11_no_command_of_the_sheet_sends_the_owner_elsewhere(self) -> None:
        # Wrong if: a command begins with `cd`, so that the next one is run from the wrong folder.
        for command in self.commands(self.owners()):
            self.assertFalse(command.startswith("cd "), command)

    def test_s006_p11_the_owner_makes_no_folder_and_runs_no_reckoning(self) -> None:
        owners = self.owners()
        self.assertRegex(owners, r"Make no folder and run no reckoning")
        self.assertNotIn("mkdir", owners)
        self.assertNotIn("reckon.py", owners)

    def test_s006_p11_the_owner_is_told_to_tell_the_lead_when_the_session_is_done(self) -> None:
        self.assertRegex(plain(self.owners()), r"(?i)tell the lead[^.]*(?:done|finished|over|ends)")

    def test_s006_p11_the_adapter_and_low_power_mode(self) -> None:
        owners = plain(self.owners())
        self.assertRegex(owners, r"(?i)adapter")
        self.assertRegex(owners, r"Low Power Mode")

    def test_s006_p11_the_sheet_keeps_its_section_on_the_reckoning_for_the_lead(self) -> None:
        text = SHEET.read_text()
        self.assertRegex(text, r"(?s)## Working out the results.*reckon\.py")


if __name__ == "__main__":
    unittest.main()
