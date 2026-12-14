"""Statement 6 of unit F.6, round four: the reckoning of the steady part (statement 9), of the
owner's eye (`seen`), of the readings of pixels, and of statement 3 under the new reading.

The tests are named for statement 6, since statement 9 is tried by hand and the gate holds a
test to the number of a statement that a test tries. As in `test_s006_reckoning.py`, each test
writes a made-up session in the form of `harness/F.6/SESSION.md`, runs the reckoning on it, and
reads what it wrote. The numbers are worked out by hand and written as literals; the comment
above a test says which wrong reckoning it catches.
"""

from __future__ import annotations

import unittest

from test_s006_reckoning import (
    ATLAS,
    COMMIT,
    CONTEXT,
    NAMES,
    Outcome,
    Reckoned,
    fields,
    good,
    leg,
)

# The eighteen steps of the steady part, in order, with the cell each is made at, for a page
# whose SOURCE_UP_PX is 40: a hold just under or just over a size is the size less or plus 0.1.
STEPS: list[tuple[str, str, float]] = [
    ("near-under", "hold", 27.9),
    ("near-over", "hold", 28.1),
    ("chars-2-under", "hold", 34.9),
    ("chars-2-over", "hold", 35.1),
    ("chars-3-under", "hold", 52.4),
    ("chars-3-over", "hold", 52.6),
    ("chars-4-under", "hold", 69.9),
    ("chars-4-over", "hold", 70.1),
    ("squares-under", "hold", 119.9),
    ("squares-over", "hold", 120.1),
    ("source-1-under", "hold", 39.9),
    ("source-1-over", "hold", 40.1),
    ("source-2-under", "hold", 79.9),
    ("source-2-over", "hold", 80.1),
    ("drift-28", "drift", 28),
    ("drift-32", "drift", 32),
    ("drift-40", "drift", 40),
    ("drift-60", "drift", 60),
]
STEP_NAMES = [name for name, _, _ in STEPS]
SEEN_LEGS = ("far", "pinch-far", "owner-far", "full-28", "pinch-near", "pinch-through", "owner-near")


def under(name: str) -> str:
    return name.replace("-", "_")


STEADY_NAMES = {"steps", "yes_flicker", "yes_missing"} | {
    f"{under(name)}_{what}" for name in STEP_NAMES for what in ("cell", "flicker", "missing")
}
SEEN_SUFFIXES = ("", "_cell_min", "_cell_median", "_cell_max")
SEEN_NAMES = {
    f"{under(leg_name)}_seen_{kind}{suffix}"
    for leg_name in SEEN_LEGS
    for kind in ("flicker", "gone")
    for suffix in SEEN_SUFFIXES
}
S9_BASE = STEADY_NAMES | SEEN_NAMES
NAMES["s009"] = S9_BASE

REBUILT_FIELDS = (
    "small_under_max small_under_min small_fit_max small_fit_min small_over_max small_over_min "
    "large_under_max large_under_min large_fit_max large_fit_min large_over_max large_over_min "
    "bare_max bare_min"
).split()


def steady(yes: tuple[str, ...] = (), skip: tuple[str, ...] = (), lines: bool = True) -> list[str]:
    """The steady part's lines: for each step its `step` line and its two answers. `yes` names
    the answers that are Y as `<step>:flicker` or `<step>:missing`; `skip` the answers left out
    as `<step>:flicker`; with `lines` false no `step` line is written."""
    out = []
    for name, kind, cell in STEPS:
        if lines:
            out.append(
                f"step name={name} kind={kind} cell={cell} drift={0.25 if kind == 'drift' else 0} secs=5"
            )
        for what in ("flicker", "missing"):
            key = f"{name}:{what}"
            if key in skip:
                continue
            out.append(f"answer name=steady-{name}-{what} value={1 if key in yes else 0}")
    return out


def seen(what: str, leg_name: str, cell: float, at: int = 5000) -> str:
    return f"seen what={what} leg={leg_name} at={at} cell={cell} x=1.5 y=-2"


def good9(**changes: list[str]) -> dict[str, list[str]]:
    parts = good()
    parts["steady"] = steady()
    for key, lines in changes.items():
        parts[key.replace("_", "-")] = lines
    return parts


class Steady(Reckoned):
    def s9(self, outcome: Outcome, verdict: str, names: set[str] | None = None) -> dict:
        if names is None:
            return self.form(outcome, "s009", verdict)
        return self.form_without(outcome, "s009", verdict, names)

    def no_result(self, outcome: Outcome, statement: str) -> list[str]:
        self.assertNotIn(statement, outcome.results, outcome.describe())
        lines = [l for l in outcome.stdout.splitlines() if l.startswith(f"{statement} no result")]
        self.assertTrue(lines, f"no line `{statement} no result`:\n{outcome.stdout}")
        return lines

    def test_s006_s009_every_answer_n_holds_with_the_numbers_of_each_step(self) -> None:
        # Wrong if: a step's cell, or its two answers, are not given under the step's own name
        # with each hyphen an underscore; or the part's counts are not those of the answers.
        out = self.reckon(good9())
        self.assertEqual(["s001.json", "s002.json", "s003.json", "s004.json", "s005.json", "s009.json"], out.files)
        s9 = self.s9(out, "holds")
        self.assertEqual((18, 0, 0), (s9["steps"], s9["yes_flicker"], s9["yes_missing"]))
        for name, _, cell in STEPS:
            self.assertAlmostEqual(cell, s9[f"{under(name)}_cell"], places=6, msg=name)
            self.assertEqual((0, 0), (s9[f"{under(name)}_flicker"], s9[f"{under(name)}_missing"]), name)
        self.assertEqual(0, sum(v for k, v in s9.items() if "_seen_" in k))
        self.verdicts(out, s001="holds", s002="holds", s003="holds", s004="holds", s005="holds")

    def test_s006_s009_a_holding_result_names_no_step(self) -> None:
        # Wrong if: the note lists the steps whatever their answers.
        out = self.reckon(good9())
        note = out.results["s009"].get("note", "")
        for name in STEP_NAMES:
            self.assertNotIn(name, note)

    def test_s006_s009_one_y_fails_and_names_its_step_and_question(self) -> None:
        # Wrong if: the verdict follows the last answer or the first, a step other than the one
        # answered Y is named, or the Y of one question stands for the other.
        for name in STEP_NAMES:
            for what, other in (("flicker", "missing"), ("missing", "flicker")):
                with self.subTest(step=name, question=what):
                    out = self.reckon(good9(steady=steady(yes=(f"{name}:{what}",))))
                    s9 = self.s9(out, "fails")
                    self.assertEqual(1, s9[f"{under(name)}_{what}"])
                    self.assertEqual(0, s9[f"{under(name)}_{other}"])
                    self.assertEqual((1, 0) if what == "flicker" else (0, 1), (s9["yes_flicker"], s9["yes_missing"]))
                    note = out.results["s009"].get("note", "")
                    self.assertIn(name, note)
                    self.assertIn(what, note)
                    for second in STEP_NAMES:
                        if second != name:
                            self.assertNotIn(second, note, f"the note names {second}")
                    self.verdicts(out, s001="holds", s002="holds", s003="holds", s004="holds", s005="holds")

    def test_s006_s009_several_y_name_every_step_answered_y(self) -> None:
        # Wrong if: only the first or the last Y step is named, or a step is counted once for two answers.
        yes = ("drift-32:flicker", "near-over:missing", "chars-4-under:flicker", "chars-4-under:missing")
        out = self.reckon(good9(steady=steady(yes=yes)))
        s9 = self.s9(out, "fails")
        self.assertEqual((2, 2), (s9["yes_flicker"], s9["yes_missing"]))
        note = out.results["s009"]["note"]
        for name in ("drift-32", "near-over", "chars-4-under"):
            self.assertIn(name, note)
        for name in ("drift-28", "near-under", "chars-4-over", "squares-over"):
            self.assertNotIn(name, note)

    def test_s006_s009_the_part_not_reached_gives_no_result(self) -> None:
        # Wrong if: a session without the part gives a result (a part not reached holds because no
        # answer is Y), or the other statements are lost with it.
        out = self.reckon(good())
        self.assertEqual(["s001.json", "s002.json", "s003.json", "s004.json", "s005.json"], out.files)
        self.no_result(out, "s009")

    def test_s006_s009_a_part_left_in_the_middle_gives_no_result_whatever_was_answered(self) -> None:
        # Wrong if: the steps answered are judged as though they were all: a missing answer, a
        # missing `step` line or a part cut short gives a verdict, even where an answer is Y.
        cuts = {
            "last answer missing": steady(skip=("drift-60:missing",)),
            "an answer missing in the middle": steady(skip=("squares-over:flicker",)),
            "no step lines": steady(lines=False),
            "cut after nine steps": steady()[: 9 * 3],
            "cut, with a Y": steady(yes=("near-under:flicker",))[:20],
            "a step line missing": [l for l in steady() if not l.startswith("step name=drift-40 ")],
        }
        for what, lines in cuts.items():
            with self.subTest(cut=what):
                out = self.reckon(good9(steady=lines))
                self.no_result(out, "s009")
                self.verdicts(out, s001="holds", s002="holds", s003="holds", s004="holds", s005="holds")

    def test_s006_s009_a_session_of_the_sleep_part_alone_gives_no_result_for_it_as_for_the_others(self) -> None:
        # What the sleep part alone writes: the head, the line that says so, the context, the leg
        # after waking and its answer. Wrong if: statement 9 gives a result, or `no result` is not said for it.
        parts = {
            "head": [f"session commit={COMMIT} scripted=0"],
            "alone": ["alone part=sleep"],
            "context": [fields("context", CONTEXT)],
            "wake": leg("wake", [16] * 95 + [25] * 5),
            "sheet-back": ["answer name=sheet-back value=1"],
        }
        out = self.reckon(parts)
        self.assertEqual(["s004.json"], out.files)
        said = {line.split()[0] for line in out.stdout.splitlines() if line.startswith("s") and " no result" in line}
        self.assertEqual({"s001", "s002", "s003", "s005", "s009"}, said, out.stdout)

    def test_s006_s009_a_scripted_session_prints_its_numbers_and_writes_no_file(self) -> None:
        # A scripted run writes the `step` lines and no answer. Wrong if: a result file is written,
        # the steps' cells are not printed, or the missing part is not named `steady`.
        parts = good9(steady=steady(lines=True, skip=tuple(f"{n}:{w}" for n in STEP_NAMES for w in ("flicker", "missing"))))
        parts["head"] = [f"session commit={COMMIT} scripted=1"]
        for name in ("owner-far", "stutter-far", "owner-near", "stutter-near", "context", "wake", "sheet-back"):
            del parts[name]
        out = self.reckon(parts)
        self.assertEqual([], out.files)
        printed = {}
        for line in out.stdout.splitlines():
            words = line.split()
            if len(words) == 3 and words[0] == "s009":
                printed[words[1]] = words[2]
        for name, _, cell in STEPS:
            self.assertAlmostEqual(cell, float(printed[f"{under(name)}_cell"]), places=6, msg=name)
        self.assertNotIn("near_over_flicker", printed)
        missing = [l.split() for l in out.stdout.splitlines() if l.startswith("s009 no result")]
        self.assertEqual([["s009", "no", "result", "steady"]], [m[:4] for m in missing], out.stdout)


class Eye(Reckoned):
    """The `seen` lines: counts by leg and kind and the sides of the cell at which they fell."""

    LINES = (
        [seen("flicker", "far", c) for c in (30, 10, 40, 20)]
        + [seen("gone", "pinch-near", c) for c in (90, 28.5, 35)]
        + [seen("flicker", "pinch-near", 60)]
        + [seen("flicker", "owner-near", 40.5)]
        + [seen("gone", "full-28", 28), seen("gone", "full-28", 28)]
        + [seen("flicker", "pinch-through", c) for c in (118, 120, 119)]
        # Left out: a kind that is neither, a leg that is none of the seven.
        + [seen("wrong", "far", 5), seen("flicker", "wake", 5), seen("gone", "nowhere", 5)]
    )
    EXPECTED = {
        "far_seen_flicker": 4,
        "far_seen_flicker_cell_min": 10,
        "far_seen_flicker_cell_median": 25,
        "far_seen_flicker_cell_max": 40,
        "pinch_near_seen_gone": 3,
        "pinch_near_seen_gone_cell_min": 28.5,
        "pinch_near_seen_gone_cell_median": 35,
        "pinch_near_seen_gone_cell_max": 90,
        "pinch_near_seen_flicker": 1,
        "pinch_near_seen_flicker_cell_min": 60,
        "pinch_near_seen_flicker_cell_median": 60,
        "pinch_near_seen_flicker_cell_max": 60,
        "owner_near_seen_flicker": 1,
        "owner_near_seen_flicker_cell_median": 40.5,
        "full_28_seen_gone": 2,
        "full_28_seen_gone_cell_min": 28,
        "full_28_seen_gone_cell_median": 28,
        "full_28_seen_gone_cell_max": 28,
        "pinch_through_seen_flicker": 3,
        "pinch_through_seen_flicker_cell_min": 118,
        "pinch_through_seen_flicker_cell_median": 119,
        "pinch_through_seen_flicker_cell_max": 120,
    }

    def test_s006_p8_the_counts_by_leg_and_kind_and_the_sides_they_fell_at(self) -> None:
        # Wrong if: the kinds are run together, a leg's presses go to another leg, the median is of
        # the lines in their order and not of the sorted sides (30, 10, 40, 20 give 25), or a line
        # of a kind or a leg that the form leaves out is counted.
        parts = good9()
        parts["seen"] = self.LINES
        out = self.reckon(parts)
        s9 = self.form(out, "s009", "holds")
        for name in SEEN_NAMES:
            self.assertAlmostEqual(self.EXPECTED.get(name, 0), s9[name], places=6, msg=name)

    def test_s006_p8_where_the_count_is_0_the_three_sides_are_0(self) -> None:
        out = self.reckon(good9())
        s9 = self.form(out, "s009", "holds")
        for suffix in SEEN_SUFFIXES:
            self.assertEqual(0, s9["owner_far_seen_gone" + suffix])

    def test_s006_p8_no_verdict_turns_on_a_seen_line(self) -> None:
        # Outside every rule. Wrong if: any number of `seen` lines, on a leg that holds or on one that
        # fails, changes a verdict or a number of statements 1 to 5 or 9 (apart from the seen counts).
        many = [seen(w, leg_name, 10 + i % 50, at=1000 + i) for i in range(40) for w in ("flicker", "gone") for leg_name in SEEN_LEGS]
        for label, make in (("holding", lambda: good9()), ("failing", self.failing)):
            with self.subTest(session=label):
                plain = self.reckon(make())
                parts = make()
                parts["seen"] = many
                marked = self.reckon(parts)
                self.assertEqual(sorted(plain.results), sorted(marked.results))
                for name in plain.results:
                    self.assertEqual(plain.results[name]["verdict"], marked.results[name]["verdict"], name)
                    keep = lambda n: {k: v for k, v in n.items() if "_seen_" not in k}  # noqa: E731
                    self.assertEqual(keep(plain.results[name]["numbers"]), keep(marked.results[name]["numbers"]), name)
        out = self.reckon(self.failing())
        self.assertEqual(
            {"s001": "fails", "s002": "holds", "s003": "fails", "s004": "holds", "s005": "holds", "s009": "fails"},
            {k: v["verdict"] for k, v in out.results.items()},
        )

    @staticmethod
    def failing() -> dict[str, list[str]]:
        parts = good9(steady=steady(yes=("near-over:flicker",)))
        parts["stutter-far"] = ["answer name=stutter-far value=1"]
        parts["atlas"] = [fields("atlas", {**ATLAS, "canvas_made": 0})]
        return parts


class Readings(Reckoned):
    """P10: what a reading of pixels says without a person, outside every rule."""

    def test_s006_p10_the_display_the_panel_and_the_share_of_a_panel_pixel(self) -> None:
        # Wrong if: the share is the ratio or the points over the pixels (it is the panel's width over
        # the drawn width, 2560 over 1440 times 2), or an unread panel (0) divides by zero or is guessed.
        cases = [
            ("display screen_width=1440 screen_height=900 ratio=2 panel_width=2560 panel_height=1600", 1440, 900, 2, 2560, 1600, 2560 / 2880),
            ("display screen_width=1400 screen_height=868 ratio=2 panel_width=2560 panel_height=1600", 1400, 868, 2, 2560, 1600, 2560 / 2800),
            ("display screen_width=1440 screen_height=900 ratio=2 panel_width=0 panel_height=0", 1440, 900, 2, 0, 0, 0),
        ]
        names = S9_BASE | {"screen_width", "screen_height", "display_ratio", "panel_width", "panel_height", "panel_per_drawn"}
        for line, w, h, ratio, pw, ph, share in cases:
            with self.subTest(line=line):
                out = self.reckon(good9(display=[line]))
                s9 = self.form_without(out, "s009", "holds", names)
                self.assertEqual((w, h, ratio, pw, ph), tuple(s9[k] for k in ("screen_width", "screen_height", "display_ratio", "panel_width", "panel_height")))
                self.assertAlmostEqual(share, s9["panel_per_drawn"], places=6)

    def test_s006_p10_the_shaders_precision(self) -> None:
        names = S9_BASE | {"mediump_range", "mediump_bits", "highp_range", "highp_bits"}
        # A web view that gives half-precision floats to `mediump` (range 15, 10 bits) and full ones to `highp`.
        out = self.reckon(good9(precision=["precision mediump_range=15 mediump_bits=10 highp_range=127 highp_bits=23"]))
        s9 = self.form_without(out, "s009", "holds", names)
        self.assertEqual((15, 10, 127, 23), tuple(s9[k] for k in ("mediump_range", "mediump_bits", "highp_range", "highp_bits")))

    def test_s006_p10_one_view_drawn_twice_and_its_greatest_difference_as_a_share(self) -> None:
        # Glyph 1: 60 of 1200 is 0.05; glyph 2: none; glyph 3: 300 of 2000 is 0.15. Wrong if: the
        # difference is of the sums (240 of 4200, 0.057), over the second, or the least is taken.
        names = S9_BASE | {"twice_glyphs", "twice_ink_first", "twice_ink_second", "twice_diff_share_max"}
        out = self.reckon(good9(twice=["twice glyphs=3 first=1200,1000,2000 second=1140,1000,2300 shift=0.5"]))
        s9 = self.form_without(out, "s009", "holds", names)
        self.assertEqual((3, 4200, 4440), (s9["twice_glyphs"], s9["twice_ink_first"], s9["twice_ink_second"]))
        self.assertAlmostEqual(0.15, s9["twice_diff_share_max"], places=6)
        # A glyph with no ink the first time: 0 where it has none the second time either, 1 where it has.
        for line, share in (
            ("twice glyphs=2 first=0,100 second=0,100 shift=0.5", 0),
            ("twice glyphs=2 first=0,100 second=7,100 shift=0.5", 1),
            ("twice glyphs=1 first=400 second=0 shift=0.5", 1),
        ):
            with self.subTest(line=line):
                out = self.reckon(good9(twice=[line]))
                s9 = self.form_without(out, "s009", "holds", names)
                self.assertAlmostEqual(share, s9["twice_diff_share_max"], places=6)

    def test_s006_p10_the_counts_where_the_near_level_is_made_again(self) -> None:
        # Wrong if: a line goes to another leg, a leg made again at full screen is mixed with the leg
        # of the rule, or a field is lost for its name.
        values = (10, 1, 2000, 0, 300, 0, 7, 0, 800, 5, 900, 6, 186, 23)
        again = (11, 2, 2001, 1, 301, 1, 8, 1, 801, 6, 901, 7, 187, 24)
        lines = [
            "rebuilt leg=pinch-near again=0 " + " ".join(f"{k}={v}" for k, v in zip(REBUILT_FIELDS, values)),
            "rebuilt leg=pinch-near again=1 " + " ".join(f"{k}={v}" for k, v in zip(REBUILT_FIELDS, again)),
        ]
        names = S9_BASE | {f"pinch_near_{f}" for f in REBUILT_FIELDS} | {f"fullscreen_pinch_near_{f}" for f in REBUILT_FIELDS}
        out = self.reckon(good9(rebuilt=lines))
        s9 = self.form_without(out, "s009", "holds", names)
        for field, value, second in zip(REBUILT_FIELDS, values, again):
            self.assertEqual(value, s9[f"pinch_near_{field}"], field)
            self.assertEqual(second, s9[f"fullscreen_pinch_near_{field}"], field)

    def test_s006_p10_lines_that_are_not_there_give_no_numbers_and_no_missing_part(self) -> None:
        # Wrong if: a reading is made a part that a statement needs.
        out = self.reckon(good9())
        self.assertEqual(S9_BASE, set(out.results["s009"]["numbers"]))
        self.assertNotIn("no result", out.stdout)


class QuartersAndTheReading(Reckoned):
    """P10's quarters of the atlas's pages, and P1/P12: statement 3 on the atlas as drawn."""

    def atlas(self, quarters: str, **changes: object) -> Outcome:
        parts = good9()
        parts["atlas"] = [fields("atlas", {**ATLAS, **changes})]
        parts["quarters"] = [quarters]
        return self.reckon(parts)

    def test_s006_s003_a_blank_quarter_fails_it_and_a_quarter_not_read_does_too(self) -> None:
        # Wrong if: the quarters are read and not ruled on, 1 blank among 4 is let pass, or fewer read
        # than 4 for each page does (a page not shown to be whole).
        cases = [
            ("quarters read=4 blank=0", {}, "holds"),
            ("quarters read=4 blank=1", {}, "fails"),
            ("quarters read=4 blank=4", {}, "fails"),
            ("quarters read=3 blank=0", {}, "fails"),
            ("quarters read=0 blank=0", {}, "fails"),
            ("quarters read=8 blank=0", {"pages": 2, "side_both": 16000}, "holds"),
            ("quarters read=8 blank=1", {"pages": 2, "side_both": 16000}, "fails"),
            ("quarters read=4 blank=0", {"pages": 2, "side_both": 16000}, "fails"),
        ]
        for line, changes, verdict in cases:
            with self.subTest(line=line, changes=changes):
                out = self.atlas(line, **changes)
                read, blank = (int(w.split("=")[1]) for w in line.split()[1:])
                numbers = self.form(out, "s003", verdict)
                self.assertEqual((read, blank), (numbers["quarters_read"], numbers["quarters_blank"]))

    def test_s006_s003_a_blank_quarter_leaves_the_other_statements_as_they_were(self) -> None:
        out = self.atlas("quarters read=4 blank=2")
        self.verdicts(out, s001="holds", s002="holds", s003="fails", s004="holds", s005="holds", s009="holds")

    def test_s006_s003_the_quarters_line_stands_anywhere_after_the_head(self) -> None:
        # Wrong if: the line is read only where it follows the ink line.
        parts = good9()
        parts["quarters"] = []
        parts["json"] = parts["json"] + ["quarters read=4 blank=1"]
        self.form(self.reckon(parts), "s003", "fails")

    def test_s006_s003_the_rule_takes_the_atlas_as_drawn_and_not_the_other_reading(self) -> None:
        # As drawn (14 and 56 points) one texture holds it, the other reading (28 and 112) does not:
        # it holds. Wrong if: a `_alt` side stands for the side of the rule.
        drawn = {"side_small": 3400, "side_large": 7600, "side_both": 10716}
        other = {"side_small_alt": 6800, "side_large_alt": 15200, "side_both_alt": 21222}
        out = self.atlas("quarters read=4 blank=0", **drawn, **other)
        numbers = self.form(out, "s003", "holds")
        for key, value in {**drawn, **other}.items():
            self.assertEqual(value, numbers[key], key)

    def test_s006_s003_the_other_readings_fit_does_not_hold_what_the_drawn_atlas_fails(self) -> None:
        # The converse. Wrong if: the rule takes the least of the two, or the other reading's.
        drawn = {"side_small": 9000, "side_large": 17000, "side_both": 18000}
        other = {"side_small_alt": 3000, "side_large_alt": 7000, "side_both_alt": 9000}
        out = self.atlas("quarters read=4 blank=0", **drawn, **other)
        numbers = self.form(out, "s003", "fails")
        self.assertEqual((18000, 9000), (numbers["side_both"], numbers["side_both_alt"]))

    def test_s006_s003_a_scripted_session_prints_the_quarters(self) -> None:
        parts = good9()
        parts["head"] = [f"session commit={COMMIT} scripted=1"]
        for name in ("owner-far", "stutter-far", "owner-near", "stutter-near", "context", "wake", "sheet-back", "steady"):
            del parts[name]
        out = self.reckon(parts)
        self.assertEqual([], out.files)
        printed = {l.split()[1]: l.split()[2] for l in out.stdout.splitlines() if len(l.split()) == 3 and l.startswith("s003 ")}
        self.assertEqual(("4", "0"), (printed["quarters_read"], printed["quarters_blank"]))
        parts["quarters"] = []
        out = self.reckon(parts)
        self.assertTrue(any(l.startswith("s003 no result quarters") for l in out.stdout.splitlines()), out.stdout)


if __name__ == "__main__":
    unittest.main()
