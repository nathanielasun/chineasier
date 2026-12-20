"""Statement 17 of unit F.6 (slow): a scripted run goes through every part with no hand and never calls on the cursor.

A copy of the committed tree is made for these tests, PixiJS's two browser files are copied into its `page/` from
the working tree (where the sheet's commands put them; a test that skips itself counts as failed, so that where they
are not there the test fails with the sentence that names the commands), the application is built there from its lock
file with the network unused, and every command of these tests runs under `F6_CURSOR_TRAP=1`, which
`f6_support.environment_without_network` sets for every run of every test. Then:

- the pure tests of the pad (`cargo test --locked --offline --test logic`) pass: they link no call on the pointer;
- `f6-harness --scripted --into DIR` ends with status 0, never 87, within the scripted limit; its last line is a
  folder under DIR whose `session.log` has `round=both`, a `panel` line for each panel of both rounds, frames in
  every leg that a scripted run makes, a `refused` line for the T it played, no `pad` line with `on=1`, no `answer`
  line, and ends with `done`; and a frame with `fam=1` exists, and every such frame has `uploads` of at least 1
  (the sign that the counter of uploads counts: statements 9 and 11 rest on its being 0 elsewhere);
- its folder holds `pad.jsonl` (the pad's own log, which the reckoning never reads) with played `touch` and `scroll`
  lines and no `cursor` line;
- `reckon.py`, given that folder, prints a number for each of statements 13, 14 and 15, numbers of 1, 2 and 9 drawn
  from the legs of both rounds, and every number that a scripted run of 5a gives, and writes no file;
- the log shows the parts of 5b played, and not their legs alone: a `kept` line and an `index` line for each sheet; a
  `family` line in each family leg (of 100 words or more in the first two); four named tiles and four choices in
  `owner-named`, with an `early-touch`, a cancelled choice and a right one; in `owner-family` the `set` lines 150, 120,
  150 and 180, a family lit by touch and one that never arrived in full; and `played` lines of events, touches and keys;
- the lines the run writes to check itself say right, each with at least one of its kind (`scroll-check` of a slide
  right and one down, `pinch-check` about a point off the stage's middle, `flip-check`, `hit-check`, `played-outside`,
  `marker-check`, `family-check`; SESSION.md, "The lines of a scripted run alone");
- the harness's source holds the calls on the pointer in `src/pad/cursor.rs` alone, and holds nowhere any call that
  posts an event to the system, makes a mouse, key or scroll event, taps the system's events, or hides, locks or moves
  the pointer otherwise (the plan's two lists).

Nothing here starts `--sitting`, `f6-watcher` or `f6-restore`, or runs code that moves, parks, detaches, hides or
shows the pointer: the executables other than `f6-harness` are built and never started.
"""

from __future__ import annotations

import json
import re
import sys
import time
import unittest
from collections import defaultdict
from pathlib import Path

from f6_support import (
    EXECUTABLES,
    PIXI,
    SCRIPTED_LIMIT,
    TRAP,
    MINUTE,
    Ran,
    app_manifest,
    build_all,
    copy_pixi,
    environment_without_network,
    make_copy,
    run,
    said,
    scratch,
)

# The legs a scripted run makes with frames: round 5a's but the owner's five and the sleep's, and round 5b's but the
# second named leg. `shader-check` runs by its reads and is held to its `leg` line alone (SESSION.md).
LEGS_A = ("owner-read", "far-60k", "pinch-60k", "most-13k", "most-60k", "most-wide", "slide-far", "slide-read", "slide-near", "pinch-steps")
LEGS_B = ("events-60k", "family-near", "family-far", "family-max", "pad-far", "pad-most", "owner-named", "owner-family")
# The titles of the panels are the builder's, so the test counts and places them and names none. Round 5a's scripted run
# passes 12 panels (intro 1, reading 3, speed 3, steadiness 2, marks 1, sleep 1, end 1: the build's return for 5a lists
# each); the end panel of the combined run is 5b's, so 11 are 5a's. Round 5b has parts 0 to 6 (plan section 2), each with
# at least one panel, the last being the end. The floor is the least that is certain, and the places below do the rest.
PANELS_5A_WITHOUT_END = 11
PARTS_5B = 7
PANELS_AT_LEAST = PANELS_5A_WITHOUT_END + PARTS_5B
# The first leg of each part of 5b that has a leg: the panel that asks for it stands between it and the leg before it.
FIRST_LEGS_5B = ("events-60k", "pad-far", "pad-most", "owner-named", "owner-family")

# The plan's section 6, "The static check". Both lists hold each name as the C function and as the crate's method.
IN_CURSOR_RS_ALONE = (
    "CGWarpMouseCursorPosition",
    "CGAssociateMouseAndMouseCursorPosition",
    "CGDisplayHideCursor",
    "CGDisplayShowCursor",
    "CGEventSource",
    "set_local_events_suppression_interval",
    "CGSetLocalEventsSuppressionInterval",
    "CGEvent::new",
    # Read in objc2-core-graphics 0.3.2: the C name of `CGEvent::new` (the reading of the pointer) and the calls that
    # change what the system does with the owner's events while the pointer is held, each by its C name and its method.
    "CGEventCreate",
    "CGEventSourceSetLocalEventsSuppressionInterval",
    "CGSetLocalEventsFilterDuringSuppressionState",
    "CGEventSourceSetLocalEventsFilterDuringSuppressionState",
    "set_local_events_filter_during_suppression_state",
)
NAMED_NOWHERE = (
    "CGEventPost", "CGEventPostToPid", "CGEventPostToPSN", "CGPostMouseEvent", "CGPostKeyboardEvent",
    "CGPostScrollWheelEvent", "CGEventCreateMouseEvent", "CGEventCreateKeyboardEvent", "CGEventCreateScrollWheelEvent",
    "CGEventTapCreate", "CGDisplayMoveCursorToPoint", "CGInhibitLocalEvents", "IOHIDPostEvent", "NSCursor",
    "postEvent", "sendEvent", "CGEvent::post", "post_to_pid", "post_to_psn", "tap_create", "new_mouse_event",
    "new_keyboard_event", "new_scroll_wheel_event", "set_cursor_grab", "set_cursor_visible", "set_cursor_position",
    "set_cursor_icon", "set_ignore_cursor_events",
    # The crate's taps for one process, which `CGEventTapCreate` and `tap_create` do not name by the word.
    "CGEventTapCreateForPid", "CGEventTapCreateForPSN", "tap_create_for_pid", "tap_create_for_psn",
)  # fmt: skip
# `cursor: none` in a style sheet, and the same set from script: `el.style.cursor = 'none'`, `style['cursor'] = 'none'`,
# `style.setProperty('cursor', 'none')`. A cursor set to another value hides nothing and is not named.
NAMED_NOWHERE_IN_PAGE = (
    r"requestPointerLock",
    r"cursor\s*:\s*none",
    r"style\s*(?:\.\s*cursor|\[\s*['\"]cursor['\"]\s*\])\s*=\s*['\"`]\s*none",
    r"setProperty\(\s*['\"`]cursor['\"`]\s*,\s*['\"`]\s*none",
)
COMMENTS = re.compile(r"/\*.*?\*/|//[^\n]*", re.S)
TEXT_SUFFIXES = {".rs", ".js", ".mjs", ".cjs", ".css", ".html"}


def word(name: str) -> re.Pattern[str]:
    return re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")


def sources(tree: Path) -> dict[str, str]:
    """The harness's source, `src/` (its binaries and `src/pad/` among it) and `page/` but for PixiJS's two files and
    the face, as text with its comments left out, by path under the app's folder."""
    app = tree / "harness" / "F.6" / "app"
    found: dict[str, str] = {}
    for top in (app / "src", app / "page"):
        for path in sorted(top.rglob("*")):
            relative = path.relative_to(app)
            if not path.is_file() or path.suffix not in TEXT_SUFFIXES or "face" in relative.parts or path.name in PIXI:
                continue
            found[relative.as_posix()] = COMMENTS.sub("", path.read_text(errors="replace"))
    return found


class Seventeen:
    """The copy, the build, the pure tests and the scripted run of this statement, each made once, on first use. A failure
    is kept and told to every test that asks."""

    def __init__(self) -> None:
        self.env = environment_without_network()
        self._made: dict[str, object] = {}
        self._failed: dict[str, str] = {}

    def once(self, key: str, make):  # noqa: ANN001, ANN201
        if key in self._failed:
            raise AssertionError(self._failed[key])
        if key not in self._made:
            try:
                self._made[key] = make()
            except Exception as error:  # noqa: BLE001 - kept to be told
                self._failed[key] = f"{type(error).__name__}: {error}" if not isinstance(error, AssertionError) else str(error)
                raise AssertionError(self._failed[key]) from error
        return self._made[key]

    def tree(self) -> Path:
        def make() -> Path:
            tree = make_copy()
            copy_pixi(tree)  # fails, with the sentence that names the commands, where PixiJS is not installed
            return tree

        return self.once("tree", make)  # type: ignore[return-value]

    def executables(self) -> dict[str, str]:
        return self.once("built", lambda: build_all(self.tree(), self.env, pixi=False))  # type: ignore[return-value]

    def logic(self):  # noqa: ANN201
        def make():  # noqa: ANN202
            self.executables()
            manifest = app_manifest(self.tree())
            return run(
                ["cargo", "test", "--locked", "--offline", "--test", "logic", "--manifest-path", str(manifest)],
                cwd=self.tree(),
                env=self.env,
                timeout=45 * MINUTE,
            )

        return self.once("logic", make)

    def scripted(self) -> Ran:
        def make() -> Ran:
            exe = self.executables()["f6-harness"]
            into = scratch("f6-seventeen-")
            where = scratch("f6-seventeen-cwd-")
            started = time.monotonic()
            done = run([exe, "--scripted", "--into", str(into)], cwd=where, env=self.env, timeout=SCRIPTED_LIMIT + 2 * MINUTE)
            return Ran(done, into, time.monotonic() - started)

        return self.once("scripted", make)  # type: ignore[return-value]

    def folder(self) -> Path:
        ran = self.scripted()
        lines = [x for x in ran.done.stdout.splitlines() if x.strip()]
        assert lines, "the run printed nothing: " + said(ran.done)
        return Path(lines[-1].strip())

    def log(self) -> list[tuple[str, dict[str, str]]]:
        text = (self.folder() / "session.log").read_text()
        out = []
        for line in text.splitlines():
            words = line.split()
            if words and not line.startswith("#"):
                out.append((words[0], dict(w.split("=", 1) for w in words[1:] if "=" in w)))
        return out


_seventeen: Seventeen | None = None


def seventeen() -> Seventeen:
    global _seventeen
    if _seventeen is None:
        _seventeen = Seventeen()
    return _seventeen


class Trap(unittest.TestCase):
    def test_s017_every_run_of_every_test_is_under_the_cursor_trap(self) -> None:
        # Wrong if: the shared environment leaves the variable out or sets it to another value, so that a run without
        # the pad would not end with 87 at its first call on the pointer.
        self.assertEqual("1", environment_without_network().get(TRAP))
        self.assertEqual("1", seventeen().env.get(TRAP))

    def test_s017_pixijs_is_copied_into_the_copy_and_the_test_fails_without_it(self) -> None:
        # Wrong if: the copy has no PixiJS and the build or the run goes on, or the failure does not name the commands.
        tree = seventeen().tree()
        for name in PIXI:
            self.assertTrue((tree / "harness" / "F.6" / "app" / "page" / name).is_file(), name)
        copy_missing = scratch("f6-no-pixi-")
        (copy_missing / "harness" / "F.6" / "app" / "page").mkdir(parents=True)
        # copy_pixi reads the working tree: where a file is not there it raises, naming the commands.
        import f6_support

        real = f6_support.ROOT
        try:
            f6_support.ROOT = copy_missing  # a working tree whose page/ holds no PixiJS
            with self.assertRaises(AssertionError) as caught:
                f6_support.copy_pixi(copy_missing)
        finally:
            f6_support.ROOT = real
        self.assertIn("pnpm --dir harness/F.6/app install --frozen-lockfile", str(caught.exception))


class Logic(unittest.TestCase):
    def test_s017_the_pure_tests_of_the_pad_pass(self) -> None:
        # Wrong if: the test target `logic` is not there, or one of its tests fails, or none runs.
        done = seventeen().logic()
        self.assertEqual(0, done.returncode, said(done))
        self.assertRegex(done.stdout, r"test result: ok\. [1-9]\d* passed; 0 failed")


class ScriptedRun(unittest.TestCase):
    def test_s017_the_three_executables_are_built_and_only_f6_harness_is_started(self) -> None:
        # Wrong if: the watcher or the restore is missing: the sheet's way out names them.
        self.assertEqual(set(EXECUTABLES), set(seventeen().executables()))

    def test_s017_the_run_ends_with_status_0_never_87_within_the_scripted_limit(self) -> None:
        # Wrong if: a call reached the pointer (status 87), or the run hangs, or it needs a hand.
        ran = seventeen().scripted()
        self.assertNotEqual(87, ran.done.returncode, "a call on the pointer ended the run: " + said(ran.done))
        self.assertEqual(0, ran.done.returncode, said(ran.done))
        self.assertLessEqual(ran.seconds, SCRIPTED_LIMIT, "the run is to end by itself within the scripted limit")

    def test_s017_its_last_line_is_a_folder_under_dir_with_a_log(self) -> None:
        # Wrong if: the last line is not the full path of a folder under DIR.
        ran = seventeen().scripted()
        folder = seventeen().folder()
        self.assertTrue(folder.is_absolute() and folder.is_dir(), f"the last line names no folder: {folder}")
        self.assertIn(ran.into.resolve(), folder.resolve().parents)
        self.assertTrue((folder / "session.log").is_file())

    def test_s017_the_session_says_round_both_and_goes_through_every_part_to_done(self) -> None:
        # Wrong if: a leg that a scripted run makes has no frame, the panels are not all passed, or the run does not end with done.
        log = seventeen().log()
        first = log[0]
        self.assertEqual("session", first[0])
        self.assertEqual("both", first[1].get("round"), first)
        self.assertEqual("1", first[1].get("scripted"))
        panels = [f for k, f in log if k == "panel"]
        self.assertGreaterEqual(len(panels), PANELS_AT_LEAST, "a panel line for each panel of both rounds")
        since_leg, seen_first = 0, set()
        for kind, fields in log:
            if kind == "panel":
                since_leg += 1
            elif kind == "leg":
                name = fields["name"]
                if name in FIRST_LEGS_5B and name not in seen_first:
                    seen_first.add(name)
                    self.assertGreaterEqual(since_leg, 1, f"no panel line between the leg before and {name}: its panel was not passed")
                since_leg = 0
        self.assertEqual(set(FIRST_LEGS_5B), seen_first, "a first leg of 5b is missing")
        frames: dict[str, int] = defaultdict(int)
        current = None
        for kind, fields in log:
            if kind == "leg":
                current = fields["name"]
                frames[current] += 0
            elif kind == "frame" and current is not None:
                frames[current] += 1
        for name in (*LEGS_A, *LEGS_B):
            with self.subTest(leg=name):
                self.assertGreaterEqual(frames.get(name, 0), 1, f"no frame in {name}: {dict(frames)}")
        self.assertIn("shader-check", frames, "the leg line of shader-check")
        for name in ("owner-far", "owner-most", "owner-steady", "owner-marks", "wake", "owner-named-12"):
            self.assertNotIn(name, frames, f"a scripted run makes no {name}")
        self.assertEqual("done", log[-1][0])

    def test_s017_the_folder_holds_the_pads_own_log_with_the_played_touches_and_scrolls_and_no_cursor_line(self) -> None:
        # Wrong if: pad.jsonl is not made in a scripted run, holds no played touch or scroll (they never crossed the
        # application's own functions), a scroll line lacks `precise`, or a `cursor` line says a call was made.
        path = seventeen().folder() / "pad.jsonl"
        self.assertTrue(path.is_file(), "pad.jsonl is made in every start with a window")
        lines = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
        kinds = [x.get("kind") for x in lines]
        self.assertIn("touch", kinds, "a played touch")
        self.assertIn("scroll", kinds, "a played scroll")
        self.assertNotIn("cursor", kinds, "a scripted run makes no call on the cursor")
        self.assertEqual([], [x for x in lines if x.get("kind") == "scroll" and "precise" not in x], "a scroll line has `precise`")

    def test_s017_the_played_t_is_refused_and_no_pad_is_held_and_nothing_is_answered(self) -> None:
        # Wrong if: no `refused` line follows the T it played, a hold was made, or an answer was written by no hand.
        log = seventeen().log()
        kinds = [k for k, _ in log]
        self.assertIn("refused", kinds)
        self.assertEqual([], [f for k, f in log if k == "pad" and f.get("on") == "1"], "a scripted run never holds the pad")
        self.assertNotIn("answer", kinds, "a scripted run writes no answer")

    @staticmethod
    def by_leg(log: list[tuple[str, dict[str, str]]]) -> dict[str, list[tuple[str, dict[str, str]]]]:
        """The lines of each leg, from its `leg` line to the next (a leg of 5b stands once in a scripted run)."""
        legs: dict[str, list[tuple[str, dict[str, str]]]] = {}
        current = None
        for kind, fields in log:
            if kind == "leg":
                current = fields["name"]
                legs[current] = []
            elif current is not None:
                legs[current].append((kind, fields))
        return legs

    def test_s017_the_start_of_5b_is_written_with_its_kept_line_and_both_indexes(self) -> None:
        # Wrong if: the `kept` line or an `index` line of either sheet is missing (plan section 8: the start of 5b).
        log = seventeen().log()
        self.assertEqual(1, len([1 for k, _ in log if k == "kept"]), "one `kept` line")
        self.assertEqual(["full", "mid"], sorted(f.get("sheet", "") for k, f in log if k == "index"), "an `index` line for each of mid and full")

    def test_s017_every_family_leg_lit_a_family_and_the_far_legs_lit_one_of_a_hundred_words(self) -> None:
        # Wrong if: a family leg holds no `family` line (the index, build and fade were never run), or the families of
        # family-near and family-far are under 100 words (the family nearest a hundred on `full`).
        legs = self.by_leg(seventeen().log())
        for name in ("family-near", "family-far", "family-max"):
            with self.subTest(leg=name):
                lit = [f for k, f in legs[name] if k == "family"]
                self.assertTrue(lit, f"no `family` line in {name}")
                if name != "family-max":
                    self.assertGreaterEqual(max(int(f["words"]) for f in lit), 100, f"{name}: {lit}")

    def test_s017_owner_named_played_four_choices_among_them_an_early_touch_a_cancel_and_a_right_one(self) -> None:
        # Wrong if: the played touches never went through the pen's rule into the page's choice: fewer than four targets
        # and choices, no `early-touch`, no choice ended by a second finger, no right one, or no `select` line.
        part = self.by_leg(seventeen().log())["owner-named"]
        kinds = [k for k, _ in part]
        choices = [f for k, f in part if k == "choice"]
        self.assertEqual(4, kinds.count("target"), "four named tiles")
        self.assertEqual(4, len(choices), "four choices")
        self.assertIn("early-touch", kinds)
        self.assertIn("select", kinds, "a played touch selects a tile")
        self.assertTrue([c for c in choices if c.get("how") == "cancel" and c.get("right") == "0"], "a cancelled choice, not right")
        self.assertTrue([c for c in choices if c.get("how") == "lift" and c.get("right") == "1"], "a choice right at the lift")

    def test_s017_owner_family_played_its_keys_its_lightings_and_a_lighting_cut_short(self) -> None:
        # Wrong if: `[` and `]` wrote no `set` lines of 150, 120, 150 and 180 in turn, no family was lit by touch, or no
        # lighting that never arrived in full (`whole=0`, `arrive_ms=none`) was written for the families cut at once.
        part = self.by_leg(seventeen().log())["owner-family"]
        values = [float(f["value"]) for k, f in part if k == "set" and f.get("name") == "family_rest_ms"]
        self.assertEqual([150.0, 120.0, 150.0, 180.0], values)
        lit = [f for k, f in part if k == "family"]
        self.assertTrue([f for f in lit if f.get("by") == "touch"], "no family lit by touch")
        self.assertTrue([f for f in lit if f.get("whole") == "0" and f.get("arrive_ms") == "none"], f"no lighting cut short: {lit}")

    def test_s017_the_harness_says_what_it_played(self) -> None:
        # Wrong if: no `played` line names events, touches and keys (plan section 8).
        played = {f.get("what") for k, f in seventeen().log() if k == "played"}
        self.assertLessEqual({"events", "touches", "key"}, played)

    def test_s017_a_frame_that_builds_a_family_writes_to_the_chip(self) -> None:
        # Wrong if: no frame has fam=1 (nothing was drawn), or one has uploads of 0 (the counter of uploads does not count).
        frames = [f for k, f in seventeen().log() if k == "frame"]
        lit = [f for f in frames if f.get("fam") == "1"]
        self.assertTrue(lit, "no frame with fam=1: the families were never built in a scripted run")
        self.assertEqual([], [f for f in lit if int(f.get("uploads", "0")) < 1], "a frame that builds a family has uploads of at least 1")


class SelfChecks(unittest.TestCase):
    """The lines that a scripted run writes to check itself (SESSION.md, "The lines of a scripted run alone"). Each is
    held to the value that says right, and at least one of each kind must be there: a run in which one says wrong, or
    in which none is written, does not pass."""

    @staticmethod
    def lines(kind: str) -> list[dict[str, str]]:
        return [f for k, f in seventeen().log() if k == kind]

    def test_s017_the_check_of_a_slide_to_the_right_says_right(self) -> None:
        # Wrong if: no `scroll-check` of `dx=100` was written, the event never came back, or the sheet's middle did not
        # move right for a positive `dx` (the sign of a slide).
        found = [f for f in self.lines("scroll-check") if "right" in f]
        self.assertTrue(found, "no `scroll-check` line with a `right` field")
        for f in found:
            with self.subTest(line=f):
                self.assertEqual("1", f.get("came"), f)
                self.assertEqual("1", f.get("right"), f)

    def test_s017_the_check_of_a_slide_down_says_the_sheet_moved_down(self) -> None:
        # Wrong if: no `scroll-check` of `dx=0 dy=100` was written (the page tries a slide's sign across alone), the
        # event never came back, or the sheet's middle did not move down on the stage for a positive `dy`.
        found = [f for f in self.lines("scroll-check") if "down" in f]
        self.assertTrue(found, "no `scroll-check` line with a `down` field: a slide up and down was never tried")
        for f in found:
            with self.subTest(line=f):
                self.assertEqual(0.0, float(f.get("dx", "nan")), f)
                self.assertEqual(100.0, float(f.get("dy", "nan")), f)
                self.assertEqual("1", f.get("came"), f)
                self.assertEqual("1", f.get("down"), f)
                self.assertGreater(float(f.get("moved_px", "nan")), 0, f)

    def test_s017_the_check_of_a_pinch_about_a_point_off_the_middle_holds_the_point(self) -> None:
        # Wrong if: no `pinch-check` line was written, its point is the stage's middle (or not a quarter of the stage's
        # width and height from it), the size did not change, or the sheet's point under the pinch's point moved by 1 px
        # or more.
        found = self.lines("pinch-check")
        self.assertTrue(found, "no `pinch-check` line: a pinch about a point that is not the stage's middle was never tried")
        for f in found:
            with self.subTest(line=f):
                self.assertAlmostEqual(0.25, abs(float(f.get("x", "nan")) - 0.5), places=6, msg=f"{f}")
                self.assertAlmostEqual(0.25, abs(float(f.get("y", "nan")) - 0.5), places=6, msg=f"{f}")
                self.assertNotEqual(float(f.get("p_before", "nan")), float(f.get("p_after", "nan")), f)
                self.assertLess(float(f.get("moved_px", "nan")), 1.0, f)
                self.assertEqual("1", f.get("held"), f)

    def test_s017_the_flip_check_says_the_touch_came_back_below_the_middle(self) -> None:
        # Wrong if: no `flip-check` line was written, or its `below` is not 1: a touch played low on the trackpad did
        # not come back low (the flip of y), or the tile under it does not lie below the stage's centre.
        found = self.lines("flip-check")
        self.assertTrue(found, "no `flip-check` line")
        for f in found:
            with self.subTest(line=f):
                self.assertEqual("1", f.get("below"), f)

    def test_s017_the_hit_check_finds_the_same_tile_as_a_search_of_the_whole_sheet_at_every_point(self) -> None:
        # Wrong if: no `hit-check` line was written, no point was tried, or the index and the plain search disagree
        # at a point (`agree` below `points`).
        found = self.lines("hit-check")
        self.assertTrue(found, "no `hit-check` line")
        for f in found:
            with self.subTest(line=f):
                self.assertGreater(int(f.get("points", "0")), 0, f)
                self.assertEqual(f.get("points"), f.get("agree"), f)

    def test_s017_a_lift_outside_a_block_on_paper_was_played(self) -> None:
        # Wrong if: no `played-outside` line was written, or its `paper` is not 1: no tile with paper beside it was found
        # to play the lift outside.
        found = self.lines("played-outside")
        self.assertTrue(found, "no `played-outside` line")
        for f in found:
            with self.subTest(line=f):
                self.assertEqual("1", f.get("paper"), f)

    def test_s017_every_marker_check_reads_azurite_for_the_ring_and_for_the_selected_tile(self) -> None:
        # Wrong if: no `marker-check` line was written for the ring or for the selected tile, or a pixel read back
        # differs from Azurite in any channel (`diff` not 0).
        found = self.lines("marker-check")
        self.assertEqual({"ring", "selected"}, {f.get("what") for f in found} & {"ring", "selected"}, f"{found}")
        for f in found:
            with self.subTest(line=f):
                self.assertEqual("0", f.get("diff"), f)

    def test_s017_every_family_check_that_was_made_reads_azurite(self) -> None:
        # Wrong if: no `family-check` line has a `diff`, or one has a `diff` that is not 0. A line with `got=none` (no bar
        # on the stage in that leg's first full frame) made no check, and says neither right nor wrong.
        made = [f for f in self.lines("family-check") if "diff" in f]
        self.assertTrue(made, "no `family-check` line with a `diff`")
        for f in made:
            with self.subTest(line=f):
                self.assertEqual("0", f.get("diff"), f)


class Reckoning(unittest.TestCase):
    def reckoned(self) -> dict[str, dict[str, float]]:
        folder = seventeen().folder()
        results = scratch("f6-seventeen-results-")
        elsewhere = scratch("f6-seventeen-reckon-")
        reckon = seventeen().tree() / "harness" / "F.6" / "reckon.py"
        done = run([sys.executable, str(reckon), "--session", str(folder), "--results", str(results)], cwd=elsewhere, timeout=300)
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual([], list(results.iterdir()), "the reckoning of a scripted run writes no file")
        printed: dict[str, dict[str, float]] = defaultdict(dict)
        for line in done.stdout.splitlines():
            words = line.split()
            if len(words) == 3 and re.fullmatch(r"s\d{3}", words[0]):
                try:
                    printed[words[0]][words[1]] = float(words[2])
                except ValueError:
                    pass
        return printed

    def test_s017_the_reckoning_prints_a_number_for_13_14_and_15_and_for_1_2_and_9_from_both_rounds(self) -> None:
        # Wrong if: a statement of 5b prints nothing, or 1, 2 and 9 take the legs of one round alone, or a file is written.
        printed = self.reckoned()
        for name in ("s013", "s014", "s015"):
            self.assertTrue(printed.get(name), f"no number printed for {name}")
        self.assertIn("events_60k_median_ms", printed["s001"])
        self.assertIn("pad_far_median_ms", printed["s001"])
        self.assertIn("far_60k_median_ms", printed["s001"])
        self.assertIn("pad_most_median_ms", printed["s002"])
        self.assertIn("most_13k_median_ms", printed["s002"])
        self.assertIn("seen_flicker_events_60k", printed["s009"])
        self.assertIn("seen_flicker_far_60k", printed["s009"])
        self.assertIn("upload_frames", printed["s009"])

    def test_s017_the_reckoning_gives_every_number_that_a_scripted_run_of_5a_gives(self) -> None:
        # Wrong if: a number of 5a's scripted reckoning is no longer printed.
        printed = self.reckoned()
        for name, wanted in {
            "s001": {"far_60k_median_ms", "pinch_60k_median_ms", "pinch_60k_far_frames", "pinch_60k_far_plates_min"},
            "s002": {"most_13k_median_ms", "most_60k_median_ms", "most_wide_median_ms", "slide_read_median_ms",
                     "most_wide_need", "most_wide_chars_need", "cover_missing"},
            "s003": {"max_texture", "page_side", "cell", "glyph_px", "height", "pages", "glyphs", "bytes", "bytes_per_page",
                     "face_loaded", "trial_r8_ok", "trial_mipmaps_ok"},
            "s005": {"reply_median_ms", "reply_longest_ms", "binary_median_ms", "mismatches"},
            "s009": {"slide_changed_frames", "slid_lines", "slid_not_ok", "cover_missing", "upload_frames", "pinch_steps_change_max"},
            "s011": {"corner_diff", "inside_diff", "s40_diff", "shader_ok_count", "uploads_max"},
            "s012": {"open_day_p", "open_day_whole_p", "open_day_read_high", "open_day_middle"},
        }.items():  # fmt: skip
            with self.subTest(statement=name):
                self.assertLessEqual(wanted, set(printed[name]), sorted(wanted - set(printed[name])))


class StaticCheck(unittest.TestCase):
    def test_s017_the_calls_on_the_pointer_stand_in_cursor_rs_alone(self) -> None:
        # Wrong if: `src/pad/cursor.rs` is not there, holds none of the calls, or one of them is named in another file.
        found = sources(seventeen().tree())
        cursor = "src/pad/cursor.rs"
        self.assertIn(cursor, found, "src/pad/cursor.rs is the one home of the calls on the pointer")
        self.assertTrue([n for n in IN_CURSOR_RS_ALONE if word(n).search(found[cursor])], "cursor.rs holds none of the calls")
        for name in IN_CURSOR_RS_ALONE:
            elsewhere = [path for path, text in found.items() if path != cursor and word(name).search(text)]
            self.assertEqual([], elsewhere, f"{name} is named outside cursor.rs")

    def test_s017_no_call_that_posts_an_event_or_hides_locks_or_moves_the_pointer_otherwise_stands_anywhere(self) -> None:
        # Wrong if: a name of the plan's second list is in the source or the page. (This half holds of empty code.)
        found = sources(seventeen().tree())
        self.assertTrue(found, "the harness has no source")
        for name in NAMED_NOWHERE:
            self.assertEqual([], [p for p, text in found.items() if word(name).search(text)], f"{name} stands in the source")
        for pattern in NAMED_NOWHERE_IN_PAGE:
            self.assertEqual(
                [], [p for p, text in found.items() if p.startswith("page/") and re.search(pattern, text)], f"{pattern} stands in the page"
            )


if __name__ == "__main__":
    unittest.main()
