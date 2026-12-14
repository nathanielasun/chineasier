"""Statement 7 of unit F.6 (slow): the harness is built with the network unused, and its
made-up sheet is the one the brief describes.

A copy of the committed tree is made, the application is built there from its lock file
with the network unused and with PixiJS absent (nothing is installed in the copy), and it is
started with `--sheet` and the name of a file. That opens no window. One test, of round four's
last line, starts the application with `--scripted`, which opens its window for the moment that
the page takes to find that PixiJS is absent, and ends by itself: it presses no key and never
puts the machine to sleep.
"""

from __future__ import annotations

import json
import math
import tempfile
import tomllib
import unittest
from pathlib import Path

from f6_support import MINUTE, Copy, environment_without_network, run, said

DISC = 19097  # x squared plus y squared under it: 59,981 cells; equal to it: 24 cells


def angle(x: int, y: int) -> float:
    """From straight up, clockwise, in turns; x grows right and y grows down."""
    return (math.atan2(x, -y) / (2 * math.pi)) % 1.0


def expected_cells() -> set[tuple[int, int]]:
    reach = int(math.isqrt(DISC)) + 1
    inside = {(x, y) for x in range(-reach, reach + 1) for y in range(-reach, reach + 1) if x * x + y * y < DISC}
    edge = sorted(
        ((x, y) for x in range(-reach, reach + 1) for y in range(-reach, reach + 1) if x * x + y * y == DISC),
        key=lambda cell: angle(*cell),
    )
    assert len(inside) == 59981 and len(edge) == 24, (len(inside), len(edge))
    return inside | set(edge[:19])


def app_manifest(tree: Path) -> Path:
    """The one Cargo manifest under harness/F.6/app/ that is a package with a workspace of its own."""
    found = []
    for path in (tree / "harness" / "F.6" / "app").rglob("Cargo.toml"):
        if {"target", "node_modules"} & set(path.relative_to(tree).parts):
            continue
        with path.open("rb") as handle:
            data = tomllib.load(handle)
        if "package" in data and "workspace" in data:
            found.append(path)
    return found[0] if len(found) == 1 else Path("<found %d>" % len(found))


def build(case: unittest.TestCase, tree: Path, env: dict[str, str]) -> str:
    """Builds the application in the copy from its lock file, offline, and returns its executable."""
    manifest = app_manifest(tree)
    case.assertTrue(manifest.is_file(), f"no one package with a workspace of its own under harness/F.6/app/: {manifest}")
    case.assertTrue((manifest.parent / "Cargo.lock").is_file(), "no lock file of its own beside the manifest")
    case.assertEqual([], list(tree.rglob("node_modules")), "PixiJS is to be absent")
    done = run(
        ["cargo", "build", "--locked", "--offline", "--message-format=json", "--manifest-path", str(manifest)],
        cwd=tree,
        env=env,
        timeout=45 * MINUTE,
    )
    case.assertEqual(0, done.returncode, said(done)[-3000:])
    executables = []
    for line in done.stdout.splitlines():
        try:
            message = json.loads(line)
        except ValueError:
            continue
        if (
            message.get("reason") == "compiler-artifact"
            and message.get("executable")
            and Path(message["manifest_path"]) == manifest
        ):
            executables.append(message["executable"])
    case.assertEqual(1, len(executables), "the package is to build one executable: " + repr(executables))
    return executables[0]


class BuildAndSheet(unittest.TestCase):
    def test_s007_p11_the_last_line_of_a_run_is_the_full_path_of_the_sessions_folder(self) -> None:
        # A scripted run in a copy with PixiJS absent ends by itself, by the error of the page. Wrong
        # if: the last line is a sentence, or a path from the top of the repository, or not the folder
        # that the session's log is in. The run is from a folder that is not the top of the copy.
        env = environment_without_network()
        with Copy() as tree:
            executable = build(self, tree, env)
            where = Path(tempfile.mkdtemp(prefix="f6-last-"))
            done = run([executable, "--scripted"], cwd=where, env=env, timeout=10 * MINUTE)
            lines = [line for line in done.stdout.splitlines() if line.strip()]
            self.assertTrue(lines, "the run printed nothing: " + said(done))
            last = lines[-1].strip()
            self.assertTrue(Path(last).is_absolute(), f"the last line is a full path and nothing else: {last!r}")
            folder = Path(last)
            self.assertTrue((folder / "session.log").is_file(), f"no session.log in {folder}: " + said(done))
            sessions = (tree / "data" / "harness" / "F.6").resolve()
            self.assertEqual(sessions, folder.resolve().parent, "the session is under data/harness/F.6/ at the top of the repository")

    def test_s007_built_offline_from_its_lock_file_and_the_sheet_it_writes(self) -> None:
        env = environment_without_network()
        with Copy() as tree:
            executable = build(self, tree, env)
            where = Path(tempfile.mkdtemp(prefix="f6-sheet-"))
            files = [where / "first.json", where / "second.json"]
            for path in files:
                done = run([executable, "--sheet", str(path)], cwd=where, env=env, timeout=5 * MINUTE)
                self.assertEqual(0, done.returncode, "--sheet is to end by itself: " + said(done))
                self.assertTrue(path.is_file(), "--sheet wrote no file: " + said(done))
            self.assertEqual(files[0].read_bytes(), files[1].read_bytes(), "a second run draws another sheet")
            sheet = json.loads(files[0].read_text())
        self.assertEqual({"content_version", "tiles", "regions", "spans"}, set(sheet))
        tiles = sheet["tiles"]
        self.assertEqual(60000, len(tiles))
        cells = [(tile["x"], tile["y"]) for tile in tiles]
        self.assertEqual(60000, len(set(cells)), "two tiles stand in one cell")
        inside = [c for c in cells if c[0] ** 2 + c[1] ** 2 < DISC]
        edge = [c for c in cells if c[0] ** 2 + c[1] ** 2 == DISC]
        self.assertEqual(60000, len(inside) + len(edge), "a cell beyond 19,097")
        self.assertEqual(19, len(edge))
        self.assertEqual(expected_cells(), set(cells), "not the cells of smallest angle at 19,097")
        regions = sheet["regions"]
        named_as_parent = {r["parent"] for r in regions if r["parent"] not in (None, "")}
        wedges = [r for r in regions if r["region"] not in named_as_parent]
        self.assertEqual(90, len(wedges), "ninety regions of the lowest level")
        self.assertEqual(len(wedges), len({r["region"] for r in wedges}))
        children: dict[str, int] = {}
        for region in wedges:
            children[region["parent"]] = children.get(region["parent"], 0) + 1
        self.assertEqual(9, len(children), "nine parents")
        self.assertEqual({10}, set(children.values()), "ten regions to each parent")
        for region in regions:
            if region["region"] in named_as_parent:
                self.assertIn(region["parent"], (None, ""), "a parent of the top level has no parent")


if __name__ == "__main__":
    unittest.main()
