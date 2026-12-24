"""Statement 17 of unit F.6 (slow): a scripted run goes through every part with no hand and never calls on the cursor.

A copy of the committed tree is made for these tests, PixiJS's two browser files are copied into its `page/` from
the working tree (where the sheet's commands put them; a test that skips itself counts as failed, so that where they
are not there the test fails with the sentence that names the commands), the application is built there from its lock
file with the network unused, and every command of these tests runs under `F6_CURSOR_TRAP=1`, which
`f6_support.environment_without_network` sets for every run of every test. Then:

- the pure tests of the pad (`cargo test --locked --offline --test logic`) pass: they link no call on the pointer;
- the binary's own unit tests (`cargo test --locked --offline --bin f6-harness`) pass: they hold, among other things, the
  words and the starts that the binary takes and refuses;
- a start with `F6_HIDE_IN` set that is not `--scripted`, here `--sheets-out DIR`, which opens no window, ends with status
  2, says why on standard error and makes no folder;
- `f6-harness --scripted --into DIR` ends with status 0, never 87, within the scripted limit, lengthened by what the log's
  `again` lines allow; its last line is a
  folder under DIR whose `session.log` has `round=all`, a `panel` line for each panel of the four rounds, frames in
  every leg that a scripted run makes, a `refused` line for the T it played, no `pad` line with `on=1`, no `answer`
  line, and ends with `done`; and a frame with `fam=1` exists, and every such frame has `uploads` of at least 1
  (the sign that the counter of uploads counts: statements 9 and 11 rest on its being 0 elsewhere);
- the window of the run stands aside, so that the run goes on while the owner works: its log has one `window` line with
  `placed=aside` whose window cannot take the keyboard (`focusable=0`), stands at the floating level (`level=floating`), stands on every Space (`spaces=all`) and has no title bar (`titled=0`), each read back from the window, and
  shows a `seen` (as the form defines it) of no more than 26 by 26 points (`seen_width` and `seen_height` of 26 or less; the corner asked for is 24 and 2 points are for rounding), and no `window` line with
  `placed=moved`; no leg's last try had the page hidden (a leg that a `page-hidden` line fell within is run again, and every
  reading of a leg here is of its last try, `f6_scripted.last_tries`; where a last try was hidden the run is made again, and the
  message says in which leg); and a `stray` line stands just before `done`, counting no key;
- the run is started with `F6_HIDE_IN=click-mid-2:600`, and the log as written holds the made span, the `again` line and a
  second try with the tiles of the first;
- its folder holds `pad.jsonl` (the pad's own log, which the reckoning reads for statement 18 alone) with played
  `touch`, `scroll`, `pressure` and `click` lines, a `tap` line for each `tap` line of the log (each `made=0`,
  `why=no_pad`) and no `cursor` line;
- `reckon.py`, given that folder, prints a number for each of statements 13, 14, 15, 18, 19 and 21, numbers of 1, 2 and 9
  drawn from the legs of rounds 5a and 5b, and every number that a scripted run of 5a gives, and writes no file;
- the log shows the parts of 5b played, and not their legs alone: a `kept` line and an `index` line for each sheet; a
  `family` line in each family leg (of 100 words or more in the first two); four named tiles and four choices in
  `owner-named`, with an `early-touch`, a cancelled choice and a right one; in `owner-family` the `set` lines 120, 90,
  120 and 150, a family lit by touch and one that never arrived in full; the parts of 5c played too (a `trackpad` line;
  a `kept` line with `family_rest_ms=150`; its family legs, `family-long` with three lightings; two targets and two
  choices in each ring leg, one of each `ring`, and two heavy in `named-taps`; three `tap` lines with `cause=probe` and
  three `press` lines in each of `taps-free` and `taps-held`; a tap of each pattern in `taps-kinds`; and in `owner-taps`
  a `taps` line for each form, `pass` lines under each, a `stop` line of each kind and a `show` line of each sheet);
  and, of 5d, a `trackpad` line with `clicking` and `clicking_bt`, two targets and two choices by click in `marks` (one
  with each `mark`), in each of `click-mid-1`, `click-mid-2`, `click-tempt` and `click-full` (those of `click-tempt` one
  `edge` and one `touching`), one in each of `click-12` and `click-48`, and in `free` a `show` line of each sheet and the
  `click`, `pick`, `lift`, `mark` and `wrong` lines of its played path), and `played` lines of events, touches, keys and
  clicks;
- the lines the run writes to check itself say right, each with at least one of its kind (`scroll-check` of a slide
  right and one down, `pinch-check` about a point off the stage's middle, `flip-check`, `hit-check`, `played-outside`,
  `marker-check` with the four readings of 5c's rings in each ring leg, the nine readings of 5d's marks in `marks` and the six
  of the blue plate before it, each of which reads Azurite at the pixel of `pick-plate` too,
  `family-check`; SESSION.md, "The lines of a scripted run alone");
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

import f6_blue as B
import f6_taps as T
from f6_scripted import (
    SEAM_LEG,
    SEAM_MS,
    allowed_seconds,
    hidden_problems,
    last_tries,
    legs_of,
    pad_lines,
    seam_problems,
    seventeen,
    sources,
    system_repeats,
    word,
)
from f6_support import (
    EXECUTABLES,
    HIDE_IN,
    MINUTE,
    PIXI,
    SCRIPTED_LIMIT,
    TRAP,
    environment_without_network,
    run,
    said,
    scratch,
)

# The legs a scripted run makes with frames: round 5a's but the owner's five and the sleep's, round 5b's but the
# second named leg, and every leg of round 5c. `shader-check` runs by its reads and is held to its `leg` line alone
# (SESSION.md).
LEGS_A = ("owner-read", "far-60k", "pinch-60k", "most-13k", "most-60k", "most-wide", "slide-far", "slide-read", "slide-near", "pinch-steps")
LEGS_B = ("events-60k", "family-near", "family-far", "family-max", "pad-far", "pad-most", "owner-named", "owner-family")
LEGS_C = ("family-long", "named-rings-1", "named-rings-2", "taps-free", "taps-held", "taps-kinds", "owner-taps", "named-taps")
LEGS_D = ("marks", "click-mid-1", "click-mid-2", "click-tempt", "click-full", "click-12", "click-48", "free")
# Round 5d's panels (the plan's section 9): a panel stands before each leg of 5d, and the panels from the leg `named-taps` to
# `done` are, at the least certain, those of the six parts of 5d (the way out, marks, the click legs, free, the questions, the end)
# and the questions `mark_seen`, `mark_kept`, `tap_late`, `tap_too_many`, `line_jumped` and `click_wrong`.
PANELS_5D_AT_LEAST = 12
# The titles of the panels are the builder's, so the test counts and places them and names none. Round 5a's scripted run
# passes 12 panels (intro 1, reading 3, speed 3, steadiness 2, marks 1, sleep 1, end 1: the build's return for 5a lists
# each); the end panel of the combined run is 5b's, so 11 are 5a's. Round 5b has parts 0 to 6 (plan section 2), each with
# at least one panel, the last being the end. The floor is the least that is certain, and the places below do the rest.
PANELS_5A_WITHOUT_END = 11
PARTS_5B = 7
# Round 5c's parts add panels of their own, which the floor does not count: it is kept at the least that is certain.
PANELS_AT_LEAST = PANELS_5A_WITHOUT_END + PARTS_5B
# Round 5c's panels and questions, each a `panel` line in a scripted run (the plan's section 9: "some twenty-two panels and
# questions"), counted from the `leg` line of `owner-family`, the last of 5b, to `done`: the way out 1, part 1 1, part 2 2
# (its panel and `rings_confused`), part 3 six (its three panels and `felt_free`, `felt_held`, `patterns_differ`), part 4 six
# (its panel and the questions `tap_late`, `tap_too_many`, `fast_softer`, `tap_heard`, `keep_stop_taps`), part 5 1 and the
# end 1, which is 18; the floor leaves one for a question the page does not ask in a scripted run.
PANELS_5C_AT_LEAST = 17
# Between the last `stop` line and the `leg` line of `named-taps`: the five questions of part 4 and the panel of part 5.
PANELS_AFTER_THE_STOPS_AT_LEAST = 6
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
    # Round 5d's played clicks go into the capture's own functions, and no mouse event is made to be handed to a view.
    "mouseEventWithType", "otherEventWithType", "mouseEventWithEventRef",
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

    def test_s017_the_unit_tests_of_the_binary_pass(self) -> None:
        # Satisfied by the code as it stands.
        # Wrong if: one of them fails, or none runs, or the one that holds the refusal of `F6_HIDE_IN` outside a scripted
        # run, a sitting among them, is gone.
        done = seventeen().binary_tests()
        self.assertEqual(0, done.returncode, said(done))
        self.assertRegex(done.stdout, r"test result: ok\. [1-9]\d* passed; 0 failed")
        self.assertRegex(done.stdout, r"the_made_hidden_page_is_a_scripted_runs_alone_and_in_its_one_form \.\.\. ok")


class SeamRefused(unittest.TestCase):
    def test_s017_the_word_of_the_made_hidden_page_is_refused_by_a_start_that_is_not_scripted_and_no_folder_is_made(self) -> None:
        # Satisfied by the code as it stands.
        # Wrong if: a start that is not `--scripted` takes the word: it ends with another status, says nothing of the word,
        # or does what it was started for. `--sheets-out` is the one such start that a test may make, since it opens no
        # window; no test starts `--sitting`.
        exe = seventeen().executables()["f6-harness"]
        folder = scratch("f6-seam-refused-") / "sheets"
        env = {**seventeen().env, HIDE_IN: f"{SEAM_LEG}:{SEAM_MS}"}
        self.assertEqual("1", env.get(TRAP))
        done = run([exe, "--sheets-out", str(folder)], cwd=folder.parent, env=env, timeout=MINUTE)
        self.assertEqual(2, done.returncode, said(done))
        self.assertIn(HIDE_IN, done.stderr, said(done))
        self.assertIn("--scripted", done.stderr, said(done))
        self.assertFalse(folder.exists(), "the refused start made the folder")


class ScriptedRun(unittest.TestCase):
    def test_s017_the_three_executables_are_built_and_only_f6_harness_is_started(self) -> None:
        # Wrong if: the watcher or the restore is missing: the sheet's way out names them.
        self.assertEqual(set(EXECUTABLES), set(seventeen().executables()))

    def test_s017_the_run_ends_with_status_0_never_87_within_the_scripted_limit(self) -> None:
        # Wrong if: a call reached the pointer (status 87), or the run hangs, or it needs a hand.
        ran = seventeen().scripted()
        self.assertNotEqual(87, ran.done.returncode, "a call on the pointer ended the run: " + said(ran.done))
        self.assertEqual(0, ran.done.returncode, said(ran.done))
        allowed = allowed_seconds(seventeen().raw_log())
        self.assertLessEqual(ran.seconds, SCRIPTED_LIMIT + allowed, "the run is to end by itself within the limit and what its repeats allow")

    def test_s017_the_window_stood_aside_and_the_page_was_never_hidden(self) -> None:
        # Wrong if: a `page-hidden` line that names a leg stands in that leg's last try (the page's frames paused while its window
        # was covered, and the timings after the pause are not sound: the run is to be made again, and the harness is not at fault,
        # unless the line says it was made); or the log has no `window placed=aside`
        # line, or it has more than one, or its window could take the keyboard (`focusable` not 0), stood at another level than
        # `floating`, did not stand on every Space (`spaces` not `all`), had a title bar (`titled` not 0), or had a `seen`, as the form defines it, of more than 26 by 26 points (`seen_width` or `seen_height` over 26); or a `window
        # placed=moved` line stands; or no `stray` line stands just before `done`, or it counts a key.
        log = seventeen().raw_log()
        self.assertEqual([], hidden_problems(log))
        windows = [f for k, f in log if k == "window"]
        aside = [f for f in windows if f.get("placed") == "aside"]
        self.assertEqual(1, len(aside), f"one `window placed=aside` line is wanted: {windows}")
        self.assertEqual([], [f for f in windows if f.get("placed") == "moved"], "the system moved or resized the window during the run")
        window = aside[0]
        self.assertEqual("0", window.get("focusable"), f"the window could take the keyboard, or its state could not be read: {window}")
        self.assertEqual("floating", window.get("level"), f"the window stood at another level, or its level could not be read: {window}")
        self.assertEqual("0", window.get("titled"), f"the window had a title bar, or its state could not be read: {window}")
        self.assertEqual("all", window.get("spaces"), f"the window did not stand on every Space, or could not be read: {window}")
        for side in ("seen_width", "seen_height"):
            self.assertIn(side, window, window)
            self.assertLessEqual(float(window[side]), 26.0, f"the window's `seen` (as the form defines it) was more than 26 by 26 points: {window}")
        self.assertGreaterEqual(len(log), 2)
        self.assertEqual("done", log[-1][0])
        self.assertEqual("stray", log[-2][0], "a `stray` line stands just before `done`")
        self.assertEqual("0", log[-2][1].get("keys"), f"a real key reached the page: {log[-2][1]}")

    def test_s017_the_made_hidden_page_has_the_leg_run_again_with_the_same_tiles(self) -> None:
        # Wrong if: the word made no span, or one outside the first try of the leg, or one under its time; no `again` line
        # follows with try=2; the second try names other tiles (what the try had changed was not put back).
        raw = seventeen().raw_log()
        for _, f in system_repeats(raw):
            print(f"the system hid the page: the leg {f.get('leg')} was run again (try {f.get('try')})", file=sys.stderr)
        self.assertEqual([], seam_problems(raw), SEAM_LEG)

    def test_s017_its_last_line_is_a_folder_under_dir_with_a_log(self) -> None:
        # Wrong if: the last line is not the full path of a folder under DIR.
        ran = seventeen().scripted()
        folder = seventeen().folder()
        self.assertTrue(folder.is_absolute() and folder.is_dir(), f"the last line names no folder: {folder}")
        self.assertIn(ran.into.resolve(), folder.resolve().parents)
        self.assertTrue((folder / "session.log").is_file())

    def test_s017_the_session_says_round_all_and_goes_through_every_part_to_done(self) -> None:
        # Wrong if: a leg that a scripted run makes has no frame, the panels are not all passed, or the run does not end with done.
        log = seventeen().log()
        first = log[0]
        self.assertEqual("session", first[0])
        self.assertEqual("all", first[1].get("round"), first)
        self.assertEqual("1", first[1].get("scripted"))
        panels = [f for k, f in log if k == "panel"]
        self.assertGreaterEqual(len(panels), PANELS_AT_LEAST, "a panel line for each panel of the three rounds")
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
        # Round 5c starts at the second `family-near`: a panel stands between the leg before it and that one.
        panels_before, count, last_5b = 0, 0, None
        for kind, fields in log:
            if kind == "panel":
                panels_before += 1
            elif kind == "leg":
                if fields["name"] == "family-near":
                    count += 1
                    if count == 2:
                        last_5b = panels_before
                        break
                panels_before = 0
        self.assertEqual(2, count, "family-near stands once in 5b and once in 5c")
        self.assertGreaterEqual(last_5b or 0, 1, "no panel line before round 5c's first leg")
        frames: dict[str, int] = defaultdict(int)
        current = None
        for kind, fields in log:
            if kind == "leg":
                current = fields["name"]
                frames[current] += 0
            elif kind == "frame" and current is not None:
                frames[current] += 1
        for name in (*LEGS_A, *LEGS_B, *LEGS_C, *LEGS_D):
            with self.subTest(leg=name):
                self.assertGreaterEqual(frames.get(name, 0), 1, f"no frame in {name}: {dict(frames)}")
        self.assertIn("shader-check", frames, "the leg line of shader-check")
        for name in ("owner-far", "owner-most", "owner-steady", "owner-marks", "wake", "owner-named-12"):
            self.assertNotIn(name, frames, f"a scripted run makes no {name}")
        self.assertEqual("done", log[-1][0])

    def test_s017_a_panel_stands_before_each_leg_of_5d_and_the_panels_after_named_taps_are_at_least_twelve(self) -> None:
        # Wrong if: a leg of 5d starts with no panel passed since the leg before it, or fewer than 12 panels stand between the leg
        # `named-taps` and `done`.
        log = seventeen().log()
        since_leg, previous = 0, None
        for kind, fields in log:
            if kind == "panel":
                since_leg += 1
            elif kind == "leg":
                name = fields["name"]
                if name in LEGS_D and previous != name:
                    self.assertGreaterEqual(since_leg, 1, f"no panel line between the leg before and {name}")
                since_leg, previous = 0, name
        named = max(i for i, (k, f) in enumerate(log) if k == "leg" and f.get("name") == "named-taps")
        done = max(i for i, (k, f) in enumerate(log) if k == "done")
        self.assertGreaterEqual(len([1 for k, _ in log[named:done] if k == "panel"]), PANELS_5D_AT_LEAST)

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
        self.assertIn("pressure", kinds, "a played pressure line (round 5d's clicks)")
        self.assertIn("click", kinds, "a played click line (round 5d's clicks)")
        taps = [x for x in lines if x.get("kind") == "tap"]
        in_log = [f for k, f in seventeen().raw_log() if k == "tap"]
        self.assertTrue(in_log, "the log holds `tap` lines")
        self.assertEqual(len(in_log), len(taps), "a `tap` line of pad.jsonl for each `tap` line of the log")
        self.assertEqual(sorted(int(f["seq"]) for f in in_log), sorted(int(x["seq"]) for x in taps))
        for x in taps:
            with self.subTest(seq=x.get("seq")):
                self.assertEqual((0, "no_pad"), (x.get("made"), x.get("why")), x)

    def test_s017_the_played_t_is_refused_and_no_pad_is_held_and_nothing_is_answered(self) -> None:
        # Wrong if: no `refused` line follows the T it played, a hold was made, or an answer was written by no hand.
        log = seventeen().log()
        kinds = [k for k, _ in log]
        self.assertIn("refused", kinds)
        self.assertEqual([], [f for k, f in log if k == "pad" and f.get("on") == "1"], "a scripted run never holds the pad")
        self.assertNotIn("answer", kinds, "a scripted run writes no answer")

    @staticmethod
    def by_leg(log: list[tuple[str, dict[str, str]]]) -> dict[str, list[tuple[str, dict[str, str]]]]:
        """The lines of each leg, from its `leg` line to the next: the first standing of a leg (round 5b's, where a family
        leg stands twice)."""
        return {name: segments[0] for name, segments in legs_of(log).items()}

    @staticmethod
    def by_leg_c(log: list[tuple[str, dict[str, str]]]) -> dict[str, list[tuple[str, dict[str, str]]]]:
        """The lines of each leg's last standing: round 5c's, for the legs that stand in it."""
        return {name: segments[-1] for name, segments in legs_of(log).items()}

    def test_s017_the_start_of_5b_is_written_with_its_kept_line_and_both_indexes(self) -> None:
        # Wrong if: the `kept` line of either start or an `index` line of either sheet is missing (plan section 8: the start of 5b
        # and of 5c).
        log = seventeen().log()
        kept = [f for k, f in log if k == "kept"]
        self.assertEqual(2, len(kept), "a `kept` line at the start of 5b's parts and one at the start of 5c's")
        self.assertEqual("150", kept[-1].get("family_rest_ms"), "round 5c's `kept` line has `family_rest_ms=150`")
        self.assertEqual({"full", "mid"}, {f.get("sheet", "") for k, f in log if k == "index"}, "an `index` line for each of mid and full")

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
        # Wrong if: `[` and `]` wrote no `set` lines of 120, 90, 120 and 150 in turn, no family was lit by touch, or no
        # lighting that never arrived in full (`whole=0`, `arrive_ms=none`) was written for the families cut at once.
        part = self.by_leg(seventeen().log())["owner-family"]
        values = [float(f["value"]) for k, f in part if k == "set" and f.get("name") == "family_rest_ms"]
        self.assertEqual([120.0, 90.0, 120.0, 150.0], values)
        lit = [f for k, f in part if k == "family"]
        self.assertTrue([f for f in lit if f.get("by") == "touch"], "no family lit by touch")
        self.assertTrue([f for f in lit if f.get("whole") == "0" and f.get("arrive_ms") == "none"], f"no lighting cut short: {lit}")

    def test_s017_the_harness_says_what_it_played(self) -> None:
        # Wrong if: no `played` line names events, touches, keys and clicks (plan sections 8 and 9).
        played = {f.get("what") for k, f in seventeen().log() if k == "played"}
        self.assertLessEqual({"events", "touches", "key", "clicks"}, played)

    def test_s017_a_frame_that_builds_a_family_writes_to_the_chip(self) -> None:
        # Wrong if: no frame has fam=1 (nothing was drawn), or one has uploads of 0 (the counter of uploads does not count).
        frames = [f for k, f in seventeen().log() if k == "frame"]
        lit = [f for f in frames if f.get("fam") == "1"]
        self.assertTrue(lit, "no frame with fam=1: the families were never built in a scripted run")
        self.assertEqual([], [f for f in lit if int(f.get("uploads", "0")) < 1], "a frame that builds a family has uploads of at least 1")


class Round5c(unittest.TestCase):
    """The parts of round 5c played, and not their legs alone (SESSION.md, "The order of a session of round 5c")."""

    @staticmethod
    def leg(name: str) -> list[tuple[str, dict[str, str]]]:
        return ScriptedRun.by_leg_c(seventeen().log())[name]

    def test_s017_the_trackpad_line_stands_among_the_start_lines(self) -> None:
        # Wrong if: no `trackpad` line was written, or it stands after the first leg.
        log = seventeen().log()
        kinds = [k for k, _ in log]
        self.assertEqual(1, kinds.count("trackpad"), "one `trackpad` line")
        self.assertLess(kinds.index("trackpad"), kinds.index("leg"), "among the start lines")

    def test_s017_the_family_legs_of_5c_lit_families_and_family_long_three(self) -> None:
        # Wrong if: a family leg of 5c holds no `family` line, near and far under 100 words, or family-long not three.
        for name in ("family-near", "family-far", "family-max", "family-long"):
            with self.subTest(leg=name):
                lit = [f for k, f in self.leg(name) if k == "family"]
                self.assertTrue(lit, f"no `family` line in 5c's {name}")
                if name in ("family-near", "family-far"):
                    self.assertGreaterEqual(max(int(f["words"]) for f in lit), 100, f"{name}: {lit}")
                if name == "family-long":
                    self.assertEqual(3, len(lit), lit)

    def test_s017_each_ring_leg_names_two_tiles_one_of_each_ring_and_named_taps_two_heavy_ones(self) -> None:
        # Wrong if: a ring leg has not two targets and two choices, or not one of each ring, or named-taps not two heavy ones.
        for name in ("named-rings-1", "named-rings-2"):
            part = self.leg(name)
            with self.subTest(leg=name):
                self.assertEqual(2, len([1 for k, _ in part if k == "target"]))
                self.assertEqual(2, len([1 for k, _ in part if k == "choice"]))
                self.assertEqual(["heavy", "thin"], sorted(f["ring"] for k, f in part if k == "target"))
        part = self.leg("named-taps")
        self.assertEqual(["heavy", "heavy"], [f["ring"] for k, f in part if k == "target"])
        self.assertEqual(2, len([1 for k, _ in part if k == "choice"]))
        self.assertEqual("1", [f for k, f in part if k == "taps"][0].get("form"), "the taps of form 1")

    def test_s017_the_probe_legs_hold_three_probe_taps_with_a_touch_down_and_three_presses(self) -> None:
        # Wrong if: a probe leg has not three `tap` lines with `cause=probe` and a touch down (`touches` 1) and three `press` lines.
        for name in ("taps-free", "taps-held"):
            part = self.leg(name)
            with self.subTest(leg=name):
                taps = [f for k, f in part if k == "tap"]
                self.assertEqual(3, len(taps))
                self.assertEqual({"probe"}, {f["cause"] for f in taps})
                self.assertEqual({"1"}, {f["touches"] for f in taps}, "a played touch kept still")
                self.assertEqual(3, len([1 for k, _ in part if k == "press"]))

    def test_s017_taps_kinds_plays_a_tap_of_each_pattern_single_and_in_a_run(self) -> None:
        # Wrong if: a pattern is not tapped, or no tap is single (`run=0`) or none is in a quick run (`run=1`).
        taps = [f for k, f in self.leg("taps-kinds") if k == "tap"]
        self.assertEqual({"generic", "alignment", "levelChange"}, {f["pattern"] for f in taps})
        self.assertEqual({"0", "1"}, {f["run"] for f in taps})
        self.assertEqual({"kind"}, {f["cause"] for f in taps})

    def test_s017_owner_taps_has_a_taps_line_for_each_form_passes_under_each_a_stop_of_each_kind_and_each_sheet(self) -> None:
        # Wrong if: a form 0 to 3 has no `taps` line or no `pass` line under it, a kind of stop is missing, or a sheet not shown.
        part = self.leg("owner-taps")
        forms = {f["form"] for k, f in part if k == "taps"}
        self.assertEqual({"0", "1", "2", "3"}, forms)
        self.assertEqual({"0", "1", "2", "3"}, {f["form"] for k, f in part if k == "pass"}, "a passing in each form")
        self.assertEqual(["edge", "far", "near"], sorted(f["kind"] for k, f in part if k == "stop"))
        self.assertEqual({"full", "mid"}, {f["sheet"] for k, f in part if k == "show"})

    def test_s017_the_panels_of_round_5c_are_each_passed_and_the_one_of_keep_stop_taps_stands_between_the_last_stop_and_named_taps(self) -> None:
        # Wrong if: panels of parts 1 to 5 are left out (fewer than the plan lists), or the panels after the last stop and before
        # the leg of `named-taps` are fewer than the questions of part 4 and the panel of part 5, so that the panel of
        # `keep_stop_taps`, shown where a tap at a stop was asked for, is not one of them.
        log = seventeen().log()
        owner_family = max(i for i, (k, f) in enumerate(log) if k == "leg" and f.get("name") == "owner-family")
        done = max(i for i, (k, f) in enumerate(log) if k == "done")
        self.assertGreaterEqual(len([1 for k, _ in log[owner_family:done] if k == "panel"]), PANELS_5C_AT_LEAST, "a panel line for each panel of 5c")
        last_stop = max(i for i, (k, f) in enumerate(log) if k == "stop")
        named = next(i for i, (k, f) in enumerate(log) if i > last_stop and k == "leg" and f.get("name") == "named-taps")
        self.assertGreaterEqual(len([1 for k, _ in log[last_stop:named] if k == "panel"]), PANELS_AFTER_THE_STOPS_AT_LEAST,
                                "a panel after the last stop for each question of part 4 (keep_stop_taps among them) and the one of part 5")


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
        # differs from Azurite in any channel (`diff` not 0), but `ring-thin-outer`, whose pixel lies on paper, and those of
        # 5d's marks (`pick-*`), which the tests below read.
        found = self.lines("marker-check")
        self.assertEqual({"ring", "selected"}, {f.get("what") for f in found} & {"ring", "selected"}, f"{found}")
        for f in found:
            if f.get("what") == "ring-thin-outer" or str(f.get("what", "")).startswith("pick-"):
                continue
            with self.subTest(line=f):
                self.assertEqual("0", f.get("diff"), f)

    def test_s017_the_nine_readings_of_the_marks_in_marks_find_the_blue_plate_its_white_characters_and_the_blue_ring(self) -> None:
        # Wrong if: `marks` has not exactly one line of each of the nine; the pixel just past the ring's inner edge is within 40 of
        # Azurite (a ring wider than it is to be); the picked plate does not read Azurite, with and without the
        # line; a character on it does not read nearer Blank than Ink (124 or less from Blank); a pixel inside the plate's edge is no
        # mix of Azurite and Blank; the ring or the line's own pixel does not read Azurite; no pixel inside the ring reads the plate's
        # own colour; an `expect` is other than the form's; a `diff` is not that of its `got` and `expect`; a reading of the marks
        # stands in another leg; or a reading is not of the target with its mark (the plate's on P, the ring's and the line's on R).
        log = seventeen().log()
        part = ScriptedRun.by_leg_c(log)["marks"]
        found = [f for k, f in part if k == "marker-check" and f.get("what", "").startswith("pick-")]
        self.assertEqual([], B.reading_problems(found, B.PICK_IN_MARKS))
        in_log = [f for k, f in log if k == "marker-check" and f.get("what", "") in B.PICK_IN_MARKS]
        self.assertEqual(len(B.PICK_IN_MARKS), len(in_log), "the nine stand in `marks` and nowhere else")
        marked = {f["mark"]: f["tile"] for k, f in part if k == "target"}
        for f in found:
            with self.subTest(what=f["what"]):
                mark = "plate" if f["what"].startswith("pick-plate") else "ring"
                self.assertEqual(marked.get(mark), f.get("tile"), f)

    def test_s017_the_blue_plate_is_read_on_a_tile_of_each_state_and_on_a_pattern_before_marks(self) -> None:
        # Wrong if: the log has not exactly one line of each of the six; one found no tile (`got=none`); a pixel inside a picked
        # plate is no mix of Azurite and Blank (a scale's colour, a square, a band or an Ink edge left showing); an `expect` is no
        # such mix; the pixel that `pick-plate` reads is not Azurite (a plate left unfilled, or filled with Blank); a line stands after the `leg` line of `marks`; or two of the six were read on one tile.
        log = seventeen().log()
        at = [i for i, (k, f) in enumerate(log) if k == "marker-check" and f.get("what", "").startswith("pick-state-")]
        found = [log[i][1] for i in at]
        self.assertEqual([], B.reading_problems(found, B.PICK_STATES))
        first_marks = next(i for i, (k, f) in enumerate(log) if k == "leg" and f.get("name") == "marks")
        self.assertTrue(all(i < first_marks for i in at), "the six stills stand before the `leg` line of `marks`")
        self.assertEqual(6, len({f.get("tile") for f in found} - {"none"}), found)

    def test_s017_the_four_readings_of_the_rings_are_made_in_each_ring_leg(self) -> None:
        # Wrong if: a ring leg lacks one of the four readings, the three on the ring are not Azurite, the pixel beyond the
        # thin ring's outer edge reads as the ring (diff under 100: it lies on paper), or a reading is not of the right target.
        log = seventeen().log()
        legs = ScriptedRun.by_leg_c(log)
        for name in ("named-rings-1", "named-rings-2"):
            part = legs[name]
            checks = {f["what"]: f for k, f in part if k == "marker-check" and f.get("what", "").startswith("ring-")}
            self.assertEqual({"ring-heavy", "ring-heavy-outer", "ring-thin", "ring-thin-outer"}, set(checks), f"{name}: {checks}")
            for what, f in checks.items():
                with self.subTest(leg=name, what=what):
                    if what == "ring-thin-outer":
                        self.assertGreaterEqual(int(f["diff"]), 100, f)
                    else:
                        self.assertEqual("0", f["diff"], f)
            rings = {f["tile"]: f.get("ring") for k, f in part if k == "target"}
            self.assertEqual("heavy", rings.get(checks["ring-heavy"]["tile"]), f"{name}: the heavy reading is on a heavy target")
            self.assertEqual("thin", rings.get(checks["ring-thin"]["tile"]), f"{name}: the thin reading is on a thin target")

    def test_s017_every_family_check_that_was_made_reads_azurite(self) -> None:
        # Wrong if: no `family-check` line has a `diff`, or one has a `diff` that is not 0. A line with `got=none` (no bar
        # on the stage in that leg's first full frame) made no check, and says neither right nor wrong.
        made = [f for f in self.lines("family-check") if "diff" in f]
        self.assertTrue(made, "no `family-check` line with a `diff`")
        for f in made:
            with self.subTest(line=f):
                self.assertEqual("0", f.get("diff"), f)


class ReadersOnMadeUpReadings(unittest.TestCase):
    """The reader of the marks' readings tried on lines made up by hand (no run)."""

    @staticmethod
    def lines(**changed: dict[str, str]) -> list[dict[str, str]]:
        right = {
            "pick-plate": ("30,90,168", "30,90,168", "0"), "pick-plate-line": ("30,90,168", "30,90,168", "0"),
            "pick-plate-char": ("180,200,226", "255,255,255", "75"), "pick-plate-rest": ("143,174,212", "143,173,212", "1"),
            "pick-ring": ("30,90,168", "30,90,168", "0"), "pick-ring-line": ("30,90,168", "30,90,168", "0"),
            "pick-ring-inside": ("175,191,104", "175,191,104", "0"), "pick-line-outer": ("30,90,168", "30,90,168", "0"),
            "pick-ring-width": ("30,90,168", "30,90,168", "0"),
        }  # fmt: skip
        out = {w: {"what": w, "got": g, "expect": e, "diff": d} for w, (g, e, d) in right.items()}
        out["pick-ring-width"].update(past="175,191,104", past_diff="145")
        for name, fields in changed.items():
            out[name.replace("_", "-")].update(fields)
        return list(out.values())

    def test_s017_the_reader_of_the_readings_passes_the_right_ones_and_names_each_fault(self) -> None:
        # Wrong if: nine right readings are named, or one missing, one twice, the lighter plate of the first form with `diff=0`, a
        # character not drawn or drawn in Ink, a scale's colour left on the plate, a ring that fills the plate, a wrong `diff`, no
        # reading, a diff over its bound, a ring so wide that the pixel past it reads Azurite or nearly, or a line of the width with
        # no `past` is passed.
        self.assertEqual([], B.reading_problems(self.lines(), B.PICK_IN_MARKS))
        right = self.lines()
        self.assertTrue(B.reading_problems(right[1:], B.PICK_IN_MARKS), "one missing")
        self.assertTrue(B.reading_problems(right + right[:1], B.PICK_IN_MARKS), "one twice")
        veiled = {"got": "142,172,212", "expect": "142,172,212", "diff": "0"}
        for name, faulty in {
            "the first form's plate": self.lines(pick_plate=veiled),
            "the light blue ring": self.lines(pick_ring=veiled),
            "no character": self.lines(pick_plate_char={"got": "30,90,168", "diff": "225"}),
            "an Ink character": self.lines(pick_plate_char={"got": "0,0,0", "diff": "255"}),
            "a scale's colour left": self.lines(pick_plate_rest={"got": "175,191,104", "expect": "175,191,104", "diff": "0"}),
            "the ring fills the plate": self.lines(pick_ring_inside={"got": "30,90,168", "expect": "30,90,168", "diff": "0"}),
            "a diff that is not got less expect": self.lines(pick_line_outer={"got": "31,90,168"}),
            "no reading": self.lines(pick_ring_line={"got": "none", "expect": "none", "diff": "none"}),
            "over its bound": self.lines(pick_plate_rest={"got": "146,173,212", "diff": "3"}),
            "a wide ring": self.lines(pick_ring_width={"past": "30,90,168", "past_diff": "0"}),
            "a wide ring's edge": self.lines(pick_ring_width={"past": "69,90,168", "past_diff": "39"}),
            "a past_diff that is not past less Azurite": self.lines(pick_ring_width={"past_diff": "146"}),
            "no past": self.lines(pick_ring_width={"past": "none", "past_diff": "none"}),
        }.items():  # fmt: skip
            with self.subTest(fault=name):
                self.assertTrue(B.reading_problems(faulty, B.PICK_IN_MARKS), name)

    def test_s017_the_reader_of_the_readings_holds_the_six_states_to_their_names_and_to_a_mix(self) -> None:
        # Wrong if: six right readings are named, or a state missing, or one with no tile found, is passed.
        six = [{"what": w, "got": "30,90,168", "expect": "30,90,168", "diff": "0", "low": "30,90,168", "low_expect": "30,90,168",
                "low_diff": "0"} for w in B.PICK_STATES]  # fmt: skip
        self.assertEqual([], B.reading_problems(six, B.PICK_STATES))
        self.assertTrue(B.reading_problems(six[:5], B.PICK_STATES))
        self.assertTrue(B.reading_problems(six[:5] + [{"what": B.PICK_STATES[5], "got": "none", "expect": "none", "diff": "none"}], B.PICK_STATES))
        for name, fields in {
            "a Blank plate with Blank characters": dict(got="255,255,255", expect="255,255,255", low="255,255,255", low_diff="225"),
            "a low_diff that is not low less Azurite": dict(low="31,90,168"),
            "a low_expect that is the colour found": dict(low="255,255,255", low_expect="255,255,255"),
            "no second reading": dict(low="none", low_expect="none", low_diff="none"),
        }.items():
            with self.subTest(fault=name):
                self.assertTrue(B.reading_problems(six[:5] + [{**six[5], **fields}], B.PICK_STATES), name)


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

    def test_s017_the_reckoning_prints_a_number_for_13_14_15_18_19_and_21_and_for_1_2_and_9_from_both_rounds(self) -> None:
        # Wrong if: a statement of 5b, 5c or 5d prints nothing, or 1, 2 and 9 take the legs of one round alone, or a file is written.
        printed = self.reckoned()
        for name in ("s013", "s014", "s015", "s018", "s019", "s021"):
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


def made_up(text: str) -> list[tuple[str, dict[str, str]]]:
    """Lines of a log made up by hand, one a line."""
    return [(w[0], dict(x.split("=", 1) for x in w[1:])) for w in (line.split() for line in text.splitlines()) if w]


HIDDEN = "page-hidden at=900 leg=click-mid-2 part=2"
SHOWN = "page-shown at=1500 after_ms=600.4"


def seam_log(*, made: str = " made=1", again: str = "again leg=click-mid-2 try=2 allow_ms=5000", tiles: str = "a b", after: str = "600.4") -> str:
    """A run whose first try of `click-mid-2` had the page hidden and whose second had not."""
    second = "\n".join(f"target n={n} leg=click-mid-2 tile={t}" for n, t in enumerate(tiles.split(), 1))
    return f"""
window placed=aside
leg name=click-mid-2
target n=1 leg=click-mid-2 tile=a
{HIDDEN}{made}
page-shown at=1500 after_ms={after}{made}
target n=2 leg=click-mid-2 tile=b
{again}
leg name=click-mid-2
{second}
leg name=click-tempt
done
"""


class RepeatsOnMadeUpLogs(unittest.TestCase):
    """The readers of a leg run again, tried on logs made up by hand (no run)."""

    def test_s017_a_withdrawn_try_is_left_out_but_for_what_is_kept_and_a_log_with_no_again_line_is_unchanged(self) -> None:
        # Wrong if: a line of the withdrawn try stays, a `window`, `error`, `pad`, `answer`, `refused` or `taps-off` line of it or
        # another leg's `tap` is lost, an earlier standing of the same leg is left out too, or a log with no `again` is touched.
        text = """
leg name=family-near
family words=1
leg name=family-near
family words=2
tap seq=1 leg=family-near
tap seq=2 leg=other
window placed=moved
error at=1
pad on=1
answer name=x value=1
refused what=t
taps-off why=slow
frame at=0
again leg=family-near try=2 allow_ms=10
leg name=family-near
family words=3
done
"""
        got = last_tries(made_up(text))
        self.assertEqual(
            ["leg", "family", "tap", "window", "error", "pad", "answer", "refused", "taps-off", "leg", "family", "done"],
            [k for k, _ in got],
        )
        self.assertEqual(["1", "3"], [f["words"] for k, f in got if k == "family"])
        self.assertEqual(["other"], [f["leg"] for k, f in got if k == "tap"])
        self.assertEqual(["1", "3"], [f["words"] for part in legs_of(got)["family-near"] for k, f in part if k == "family"])
        plain = made_up("leg name=free\npage-hidden at=1 leg=free part=1\ndone")
        self.assertEqual(plain, last_tries(plain))

    def test_s017_a_leg_run_again_after_the_system_hid_it_passes_and_a_last_try_still_hidden_fails(self) -> None:
        # Wrong if: the hidden first try fails the run, a hidden last try passes, or a line that names no leg is held to one.
        passes = made_up(seam_log(made=""))
        self.assertEqual([], hidden_problems(passes))
        self.assertEqual(["click-mid-2"], [f["leg"] for _, f in system_repeats(passes)])
        self.assertEqual(5.0, allowed_seconds(passes))
        third = made_up(f"leg name=free\n{HIDDEN}\nagain leg=free try=2 allow_ms=100000\nleg name=free\n"
                        "page-hidden at=2 leg=free part=1\nagain leg=free try=3 allow_ms=100000\nleg name=free\n"
                        "page-hidden at=3 leg=free part=1\ndone")  # fmt: skip
        found = hidden_problems(third)
        self.assertEqual(1, len(found), found)
        self.assertIn("leg free", found[0])
        self.assertIn("made again", found[0])
        self.assertEqual(180, allowed_seconds(third), "the allowance is held to 180 s")
        self.assertEqual([], hidden_problems(made_up("page-hidden at=1 leg=none part=1\ndone")))

    def test_s017_a_made_hidden_page_is_not_taken_for_the_systems(self) -> None:
        # Wrong if: a made span counts among the legs the system hid, or one left in a last try is told as the system's doing.
        run_again = made_up(seam_log())
        self.assertEqual([], hidden_problems(run_again))
        self.assertEqual([], system_repeats(run_again))
        left = hidden_problems(made_up(f"leg name=click-mid-2\n{HIDDEN} made=1\ndone"))
        self.assertEqual(1, len(left), left)
        self.assertIn("F6_HIDE_IN", left[0])
        self.assertNotIn("made again", left[0])

    def test_s017_the_reader_of_the_seam_passes_the_right_log_and_names_each_fault(self) -> None:
        # Wrong if: a right log is named, or a span not marked made, too short, with no `again` or try=3, or a second try with
        # other tiles, in another order or with none, or a second made span, is passed.
        self.assertEqual([], seam_problems(made_up(seam_log())))
        twice = seam_log().replace("leg name=click-tempt", f"leg name=click-tempt\n{HIDDEN} made=1\n{SHOWN} made=1")
        for name, text in {
            "nothing made": seam_log(made=""),
            "too short": seam_log(after="599"),
            "not run again": seam_log(again="played what=key"),
            "try 3": seam_log(again="again leg=click-mid-2 try=3 allow_ms=5000"),
            "other tiles": seam_log(tiles="c d"),
            "another order": seam_log(tiles="b a"),
            "no tiles": seam_log(tiles=""),
            "a second made span": twice,
        }.items():
            with self.subTest(fault=name):
                self.assertTrue(seam_problems(made_up(text)), name)

    def test_s017_the_seq_of_the_taps_is_counted_over_the_withdrawn_tries_too(self) -> None:
        # Wrong if: the numbers from 1 are asked of the last tries alone, in which the taps of a withdrawn try are not.
        raw = made_up("leg name=a\ntap seq=1 leg=a cause=probe\nagain leg=a try=2 allow_ms=1\nleg name=a\n"
                      "tap seq=2 leg=a cause=probe\ndone")  # fmt: skip
        self.assertEqual([], T.tap_problems(last_tries(raw), [], raw))
        self.assertTrue(T.tap_problems(last_tries(raw), []))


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


    def test_s017_no_name_that_starts_one_of_the_three_mouse_event_selectors_stands_in_the_source(self) -> None:
        # Wrong if: a crate's method for the selector (`mouseEventWithType_location_modifierFlags_...`, which continues the name with an
        # underscore) stands anywhere: the names of the plan's list are also looked for as the start of a name.
        found = sources(seventeen().tree())
        self.assertTrue(found, "the harness has no source")
        for start in ("mouseEventWithType", "otherEventWithType", "mouseEventWithEventRef"):
            pattern = re.compile(r"(?<![A-Za-z0-9_])" + start)
            self.assertEqual([], [p for p, text in found.items() if pattern.search(text)], f"{start}... stands in the source")


class Round5d(unittest.TestCase):
    """The parts of round 5d played, and not their legs alone (SESSION.md, "The played path of a scripted run in round 5d")."""

    @staticmethod
    def leg(name: str) -> list[tuple[str, dict[str, str]]]:
        return ScriptedRun.by_leg_c(seventeen().log())[name]

    def test_s017_the_one_trackpad_line_carries_clicking_and_clicking_bt(self) -> None:
        # Wrong if: the `trackpad` line has no `clicking` or `clicking_bt`, or there is more than one of the line.
        found = [f for k, f in seventeen().log() if k == "trackpad"]
        self.assertEqual(1, len(found), found)
        self.assertIn("clicking", found[0])
        self.assertIn("clicking_bt", found[0])

    def test_s017_marks_has_two_targets_and_two_choices_by_click_one_with_each_mark(self) -> None:
        # Wrong if: `marks` has not two targets and two choices, a choice is not by click, or the two targets are not marked one plate and
        # one ring.
        part = self.leg("marks")
        targets = [f for k, f in part if k == "target"]
        choices = [f for k, f in part if k == "choice"]
        self.assertEqual(2, len(targets))
        self.assertEqual(2, len(choices))
        self.assertEqual({"click"}, {f["how"] for f in choices})
        self.assertEqual(["plate", "ring"], sorted(f["mark"] for f in targets))

    def test_s017_each_click_leg_has_two_targets_and_two_choices_by_click_and_click_tempt_one_of_each_tempt(self) -> None:
        # Wrong if: a leg of the clicks has not two targets and two choices by click, or `click-tempt` has not one `edge` and one
        # `touching`, or `click-12` and `click-48` have not one each.
        for name in ("click-mid-1", "click-mid-2", "click-tempt", "click-full"):
            part = self.leg(name)
            with self.subTest(leg=name):
                self.assertEqual(2, len([1 for k, _ in part if k == "target"]))
                choices = [f for k, f in part if k == "choice"]
                self.assertEqual(2, len(choices))
                self.assertEqual({"click"}, {f["how"] for f in choices})
        self.assertEqual(["edge", "touching"], sorted(f["tempt"] for k, f in self.leg("click-tempt") if k == "target"))
        for name in ("click-12", "click-48"):
            part = self.leg(name)
            with self.subTest(leg=name):
                self.assertEqual(1, len([1 for k, _ in part if k == "target"]))
                self.assertEqual(1, len([1 for k, _ in part if k == "choice"]))

    def test_s017_free_shows_each_sheet_and_writes_the_click_pick_lift_mark_and_wrong_lines_of_its_path(self) -> None:
        # Wrong if: the half of `full` is never shown (the page's change of sheet), or the leg lacks a kind of line its played path writes.
        part = self.leg("free")
        self.assertEqual({"mid", "full"}, {f["sheet"] for k, f in part if k == "show"})
        kinds = {k for k, _ in part}
        for kind in ("click", "pick", "lift", "mark", "wrong"):
            self.assertIn(kind, kinds, f"no `{kind}` line in free")


if __name__ == "__main__":
    unittest.main()
