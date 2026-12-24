"""Statement 7 of unit F.6 (slow): the harness is built with the network unused, and writes its
sheets with no window.

A copy of the committed tree is made once for these tests and those of statement 10 (`f6_support.built`),
the application is built there from its lock file with the network unused and with PixiJS absent
(nothing is installed in the copy), and where `F6_FACE_DIR` is set the prepared face is copied into
the copy's `page/face/` first; nothing is fetched. Then:

- the package builds three executables from round 5b's code on, `f6-harness`, `f6-watcher` and `f6-restore`
  (none of the last two is started by any test), and the test takes `f6-harness`'s path among them; every
  run of every test is under `F6_CURSOR_TRAP=1`;
- `f6-harness --sheets-out DIR` writes `day.json`, `mid.json` and `full.json` into DIR, writes nothing
  under the copy's `data/`, makes no session, and ends with status 0. That no window is opened cannot
  be seen from outside, but a run that opened one would be a session, with a log under `data/`, and
  would not end by itself without the page: the run is held to end within five minutes.
- `f6-harness --scripted --into DIR`, with PixiJS absent, ends by itself within the scripted limit
  (the page finds that PixiJS is absent and the run ends), its last line is a folder under DIR, and
  nothing is written under the copy's `data/`. It presses no key and never puts the machine to sleep.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from f6_support import EXECUTABLES, SCRIPTED_LIMIT, SHEETS, TRAP, built, environment_without_network, said

REPLY = {"content_version", "tiles", "regions", "spans", "lanes", "threads"}
TILE = {"node", "kind", "ord", "i", "j", "w", "region", "written", "slots", "technical"}
REGION = {"region", "parent", "concept", "category", "marks", "x", "y"}
MARK = {"word", "asset"}
SPAN = {"region", "from", "to", "inner"}
LANE = {"tick", "begins"}
THREAD = {"a", "b", "slot_a", "slot_b", "stitch"}
FILE = {"sheet", "settings", "reply", "made", "counts", "checks"}
MADE = {"tile_build", "region_build"}


class BuildAndSheets(unittest.TestCase):
    def test_s007_built_offline_from_its_lock_file_with_pixijs_absent(self) -> None:
        # Wrong if: the build needs the network, an installed package, or a lock file that is not the app's own.
        tree = built().ready()
        self.assertEqual([], list(tree.rglob("node_modules")), "PixiJS is to be absent")
        self.assertTrue(Path(built().executable).is_file())
        self.assertEqual("f6-harness", Path(built().executable).name)

    def test_s007_the_package_builds_the_three_executables_and_the_tests_run_under_the_trap(self) -> None:
        # Wrong if: the package builds f6-harness alone (the watcher and the restore are not there), or any of the three
        # is not a file, or a run of a test is not under the cursor's trap.
        built().ready()
        self.assertEqual(set(EXECUTABLES), set(built().executables), "the package is to build f6-harness, f6-watcher and f6-restore")
        for name, path in built().executables.items():
            self.assertTrue(Path(path).is_file(), name)
            self.assertEqual(name, Path(path).name)
        self.assertEqual(built().executables["f6-harness"], built().executable)
        self.assertEqual("1", environment_without_network().get(TRAP))
        self.assertEqual("1", built().env.get(TRAP))

    def test_s007_sheets_out_writes_the_three_sheets_in_the_form_of_the_plan(self) -> None:
        # Wrong if: a file is missing or another is written, a key of a reply is not file 08 section 3.2's, or a window's session is made.
        ran = built().sheets()
        self.assertEqual(0, ran.done.returncode, "--sheets-out is to end with status 0: " + said(ran.done))
        self.assertEqual({f"{name}.json" for name in SHEETS}, {p.name for p in ran.into.iterdir()})
        for name in SHEETS:
            with self.subTest(sheet=name):
                sheet = json.loads((ran.into / f"{name}.json").read_text())
                self.assertEqual(FILE, set(sheet))
                self.assertEqual(name, sheet["sheet"])
                self.assertEqual(MADE, set(sheet["made"]))
                reply = sheet["reply"]
                self.assertEqual(REPLY, set(reply))
                self.assertTrue(reply["tiles"] and reply["regions"] and reply["spans"] and reply["lanes"] and reply["threads"])
                for rows, keys, what in (
                    (reply["tiles"], TILE, "tile"),
                    (reply["regions"], REGION, "region"),
                    (reply["spans"], SPAN, "span"),
                    (reply["lanes"], LANE, "lane"),
                    (reply["threads"], THREAD, "thread"),
                ):
                    wrong = [row for row in rows if set(row) != keys]
                    self.assertEqual([], wrong[:3], f"a {what} whose keys are not {sorted(keys)}")
                marks = [mark for region in reply["regions"] for mark in region["marks"]]
                self.assertTrue(marks)
                self.assertEqual([], [m for m in marks if set(m) != MARK][:3])
                self.assertEqual(len(reply["tiles"]), len(sheet["made"]["tile_build"]))

    def test_s007_sheets_out_opens_no_session_and_writes_nothing_under_data(self) -> None:
        ran = built().sheets()
        self.assertEqual(0, ran.done.returncode, said(ran.done))
        self.assertEqual([], built().written_under_data(), "--sheets-out wrote under the copy's data/")
        self.assertLess(ran.seconds, 300, "--sheets-out ends by itself, and in minutes")
        lines = [line for line in ran.done.stdout.splitlines() if line.strip()]
        self.assertFalse(
            [line for line in lines if (Path(line.strip()) / "session.log").exists()],
            "--sheets-out makes no session: its output names no folder of a log",
        )

    def test_s007_the_scripted_run_with_pixijs_absent_ends_by_itself_and_names_its_folder_under_dir(self) -> None:
        # Wrong if: the run does not end within the scripted limit, its last line is not the full path of a
        # folder under DIR, or it writes under data/ of the copy.
        ran = built().scripted()
        self.assertLessEqual(ran.seconds, SCRIPTED_LIMIT, "the run is to end by itself within the scripted limit")
        lines = [line for line in ran.done.stdout.splitlines() if line.strip()]
        self.assertTrue(lines, "the run printed nothing: " + said(ran.done))
        last = Path(lines[-1].strip())
        self.assertTrue(last.is_absolute(), f"the last line is a full path and nothing else: {lines[-1]!r}")
        self.assertTrue(last.is_dir(), f"the last line names no folder: {last}")
        self.assertIn(ran.into.resolve(), last.resolve().parents, "the session's folder is under DIR")
        self.assertTrue((last / "session.log").is_file(), f"no session.log in {last}")
        self.assertEqual([], built().written_under_data(), "the scripted run wrote under the copy's data/")


if __name__ == "__main__":
    unittest.main()
