"""Round eight, R2: the key F in `harness/F.1/app/src/keys.rs`, read as text (the form's "The key F (round eight, R2), natively").

The file is Rust that links AppKit, so it is not compiled here; nothing is started and no key is made. What is tried is where the key is
named: the function `brush_key` gives the page `E` and `F` in part 19 alone, `page_key` (the keys of every part) does not name `F`, and
`armable` keeps its `F` for the parts that arm it, so that in no other part is the key changed (round seven's N9, kept by R9).
"""

from __future__ import annotations

import re
import unittest

from f1 import HARNESS

KEYS = HARNESS / "app" / "src" / "keys.rs"
KEY_CODE_E = 14  # the virtual key code of E, as `code_of` has it (14 => "KeyE")
KEY_CODE_F = 3  # and of F (3 => "KeyF")


def source() -> str:
    assert KEYS.is_file(), "harness/F.1/app/src/keys.rs does not exist"
    return "\n".join(line.split("//", 1)[0] for line in KEYS.read_text().splitlines())


def body(name: str) -> str:
    """The text of the function `name` from its `fn` to its closing brace, comments left out."""
    text = source()
    found = re.search(rf"\bfn {name}\b", text)
    assert found, f"keys.rs has no function {name}"
    start = text.index("{", text.index(")", found.end()))
    depth = 0
    for i in range(start, len(text)):
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        if depth == 0:
            return text[start : i + 1]
    raise AssertionError(f"the function {name} is not closed")


def constants() -> dict[str, int]:
    """The `const NAME: u16 = N;` items of the file."""
    return {name: int(value) for name, value in re.findall(r"\bconst (\w+): u16 = (\d+);", source())}


def names_code(text: str, code: int) -> bool:
    """The text names the virtual key code, as the number or through a `const` of the file that holds it."""
    text = re.sub(r'"[^"]*"', '""', text)  # the names the page is given are strings, and "3" is the key 3's name, not a code
    if re.search(rf"(?<![\w.]){code}(?![\w.])", text):
        return True
    return any(value == code and re.search(rf"\b{name}\b", text) for name, value in constants().items())


class KeyF(unittest.TestCase):
    def test_s019_r2_the_brush_key_function_gives_the_page_e_and_f_in_part_19_alone(self) -> None:
        # Catches F left out of the function (the page never hears it), F given in every part (the condition of the part lost), and a
        # key given the wrong name. The part is the one `E` is read in, `crate::force::PART` (19).
        text = body("brush_key")
        self.assertIn('"E"', text)
        self.assertIn('"F"', text, "brush_key does not give the page the key F")
        self.assertTrue(names_code(text, KEY_CODE_E), "brush_key does not read the key of code 14 (E)")
        self.assertTrue(names_code(text, KEY_CODE_F), "brush_key does not read the key of code 3 (F)")
        self.assertRegex(text, r"force::PART|\b19\b", "brush_key does not look at the part")

    def test_s019_r2_f_is_in_the_keys_of_no_other_part(self) -> None:
        # `page_key` is the keys that every part has: it names neither E nor F. Catches F added there, which would send it to the page in
        # every part and change what a part that does not use it hears.
        text = body("page_key")
        self.assertNotIn('"F"', text)
        self.assertNotIn('"E"', text)
        self.assertFalse(names_code(text, KEY_CODE_F), "page_key reads the key of code 3 (F)")

    def test_s019_r2_the_key_f_that_a_part_may_arm_is_kept(self) -> None:
        # Passes on the code as it stands: the keys a part arms (the key F among them, as `3 => "F"`) are not changed by round eight.
        text = body("armable")
        self.assertTrue(re.search(r'\b3 => "F"', text) or re.search(r'KEY_F\s*=>\s*"F"', text), "armable no longer has the key F")


if __name__ == "__main__":
    unittest.main()
