"""What the tests of statement 6 share: run the reckoning on a made-up session, read what it made.

Each test writes a session in the form of `harness/F.6/SESSION.md` into a folder outside the tree,
runs `python3 harness/F.6/reckon.py --session <folder> --results <folder>`, and reads the result
files and the lines it printed. The reckoning is held to write nothing under `harness/F.6/` and
nothing in the folder it is run from.
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

from f6_sessions import COMMIT, LEG_STATS, text
from f6_support import HARNESS, RECKON, ROOT, run, said

RESULT_FILES = ("s001", "s002", "s003", "s004", "s005", "s009", "s011", "s012", "s016")


def leg_names(*legs: str) -> set[str]:
    return {f"{leg}_{stat}" for leg in legs for stat in LEG_STATS}


def seen_names() -> set[str]:
    from f6_sessions import LEGS

    return {f"seen_{kind}_{leg.replace('-', '_')}" for kind in ("flicker", "late") for leg in LEGS}


S1 = leg_names("far_60k", "pinch_60k", "owner_far") | {"stutter_far", "pinch_60k_far_frames", "pinch_60k_far_plates_min"}
S2_LEGS = ("most_13k", "most_60k", "most_wide", "owner_most")
S2 = (
    leg_names(*S2_LEGS)
    | {f"{leg}_{kind}_need_max" for leg in S2_LEGS for kind in ("tiles", "chars")}
    | {"most_wide_need", "most_wide_chars_need", "cover_missing", "stutter_most"}
)
S2_SLIDE_READ = leg_names("slide_read")
S3 = {
    "max_texture", "page_side", "cell", "glyph_px", "height", "pages", "glyphs", "bytes", "draw_ms", "upload_ms",
    "upload_ok", "glyph_ok", "glyphs_read", "mip_ok", "mip_diff", "ratio",
    "bytes_per_page", "face_loaded", "face_stand_in", "face_missing", "trial_r8_ok", "trial_mipmaps_ok",
}  # fmt: skip
S4_WAKE = {"wake_median_ms", "wake_over_20_share", "wake_longest_ms"}
S4 = {
    "context_lost", "context_restored", "context_renewed", "renewed_ok", "pixel_ok", "lock_screen", "no_context",
    "sheet_back",
} | S4_WAKE  # fmt: skip
_REPLY = ("reply_median_ms", "reply_longest_ms", "reply_bytes", "reply_rust_ms", "binary_median_ms", "binary_longest_ms", "binary_bytes", "binary_rust_ms")
S5 = set(_REPLY) | {f"mid_{name}" for name in _REPLY} | {"mismatches"}
S9 = {
    "slide_changed_frames", "slid_lines", "slid_not_ok", "slid_diff_max", "cover_missing", "upload_frames",
    "pinch_steps_change_max", "pinch_steps_mkd_max", "steady",
} | seen_names()  # fmt: skip
S11 = {f"{what}_{kind}" for what in ("corner", "inside", "s20", "s25", "s30", "s40") for kind in ("diff", "ok")} | {
    "shader_ok_count",
    "uploads_max",
}
S12 = {
    "read_px_low", "read_px_high", "char_height", "unmet_ink", "readable", "pale_readable", "open_day_p",
    "open_day_whole_p", "open_day_read_high", "open_day_middle", "marks_px_high", "marks_px_low", "p_far",
}  # fmt: skip
S16 = {"marks_clear", "mk_on_max", "mk_mid_max"}
NAMES = {"s001": S1, "s002": S2 | S2_SLIDE_READ, "s003": S3, "s004": S4, "s005": S5, "s009": S9, "s011": S11, "s012": S12, "s016": S16}


class Outcome:
    def __init__(self, done, results: dict[str, dict], files: list[str]) -> None:
        self.done = done
        self.stdout = done.stdout
        self.results = results
        self.files = files
        self.printed: dict[str, dict[str, float]] = defaultdict(dict)
        self.missing: dict[str, list[str]] = {}
        for line in done.stdout.splitlines():
            words = line.split()
            if len(words) >= 4 and words[1:3] == ["no", "result"]:
                self.missing.setdefault(words[0], []).append(words[3])
            elif len(words) == 3 and words[0] in NAMES:
                try:
                    self.printed[words[0]][words[1]] = float(words[2])
                except ValueError:
                    pass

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
        (session / "session.log").write_text(text(parts))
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
            self.assertRegex(name, r"^s(001|002|003|004|005|009|011|012|016)\.json$", "a file that is no result")
            found[name[:4]] = json.loads((results / name).read_text())
        return Outcome(done, found, files)

    @staticmethod
    def snapshot() -> dict[str, object]:
        """What a reckoning could have written under harness/F.6/ or changed there: each file with
        its size and time of change (its bytes, for those directly in the folder), each folder by
        name. The folders of a build or an install are not walked."""
        found: dict[str, object] = {}
        if not HARNESS.exists():
            return found
        skipped = {"__pycache__", "target", "node_modules", "gen", "face"}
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

    def form(self, outcome: Outcome, name: str, verdict: str, names: set[str] | None = None) -> dict:
        """Checks the result's fields and the names of its numbers, and returns its numbers."""
        self.assertIn(name, outcome.results, f"no result {name}\n" + outcome.describe())
        result = outcome.results[name]
        self.assertTrue({"unit", "statement", "verdict", "commit", "numbers"} <= set(result), result)
        self.assertLessEqual(set(result), {"unit", "statement", "verdict", "commit", "numbers", "note"})
        self.assertEqual("F.6", result["unit"])
        self.assertEqual(int(name[1:]), result["statement"])
        self.assertIs(int, type(result["statement"]))
        self.assertEqual(COMMIT, result["commit"])
        self.assertEqual(verdict, result["verdict"], f"{name}: {result}")
        numbers = result["numbers"]
        wanted = NAMES[name] if names is None else names
        self.assertEqual(wanted, set(numbers), f"{name}: names of the numbers")
        for key, value in numbers.items():
            self.assertIn(type(value), (int, float), f"{name}.{key} is no number: {value!r}")
            self.assertTrue(math.isfinite(value), f"{name}.{key}")
        if "note" in result:
            self.assertIsInstance(result["note"], str)
        return numbers

    def numbers_are(self, numbers: dict, **expected: float) -> None:
        for name, value in expected.items():
            self.assertIn(name, numbers, f"no number {name}")
            self.assertAlmostEqual(value, numbers[name], places=6, msg=name)

    def note(self, outcome: Outcome, name: str) -> str:
        self.assertIn(name, outcome.results, outcome.describe())
        return outcome.results[name].get("note", "")

    def lacks(self, outcome: Outcome, name: str, part: str) -> None:
        self.assertNotIn(name, outcome.results, outcome.describe())
        self.assertEqual([part], outcome.missing.get(name), outcome.describe())

    def others_hold(self, outcome: Outcome, but: str) -> None:
        for name in RESULT_FILES:
            if name != but:
                self.form(outcome, name, "holds")



def session(**changes: object) -> dict[str, list[str]]:
    """The good session with parts changed: a keyword is a part's name with each hyphen written as an
    underscore (`far_60k` is the part `far-60k`); a list replaces the part, `None` takes it away."""
    from f6_sessions import good

    parts = good()
    for key, lines in changes.items():
        name = key.replace("_", "-")
        if lines is None:
            del parts[name]
        else:
            assert name in parts, name
            parts[name] = lines  # type: ignore[assignment]
    return parts
