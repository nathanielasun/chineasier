"""Statement 22 of unit F.6 (slow): the blue line stays on the last tile over paper, a lift settles it by the take-back, and a click picks at
its press by the rule its line names.

It reads the scripted run that statement 17's test makes (`f6_scripted.seventeen()`: one run, made once for all three slow statements), and
works each verdict out from the line's own fields (`f6_blue.py`), holding the fields to the played path of round 5d's legs (SESSION.md, "The
played path of a scripted run in round 5d" and "What statements 17 and 22 hold the scripted run of round 5d to"). Each claim of the plan's
statement 22 is a test of its own. A click's pick is held to the rule its own line names, so that every test stands whichever value
`CLICK_RULE` has. No claim depends on the frame a played step fell in.

Nothing here starts anything but the scripted run, under `F6_CURSOR_TRAP=1`.
"""

from __future__ import annotations

import unittest

import f6_blue as B
import f6_taps as T
from f6_scripted import legs_of, pad_lines, seventeen

Line = tuple[str, dict[str, str]]
LOG_ERRORS = "the scripted run has no leg {} of round 5d"


def log() -> list[Line]:
    return seventeen().log()


def leg(name: str, whole: list[Line] | None = None) -> list[Line]:
    """The last standing of a leg of 5d, from its `leg` line to the next."""
    segments = legs_of(whole if whole is not None else log()).get(name)
    assert segments, LOG_ERRORS.format(name)
    return segments[-1]


def five_d(whole: list[Line]) -> list[Line]:
    lines = B.d_lines(whole)
    assert lines, "the scripted run has no leg of round 5d"
    return lines


class Selection(unittest.TestCase):
    def test_s022_no_select_line_of_5d_has_by_move_and_what_none(self) -> None:
        # Wrong if: the line is cleared when the finger crosses paper, as it was before round 5d.
        lines = five_d(log())
        self.assertTrue([f for k, f in lines if k == "select"], "round 5d's legs hold a `select` line")
        self.assertEqual([], [f for k, f in lines if k == "select" and f.get("by") == "move" and f.get("what") == "none"])

    def test_s022_the_move_back_onto_the_tile_it_left_writes_nothing_and_the_move_onto_the_other_tile_writes_select_and_pass(self) -> None:
        # Wrong if: a move across paper and back onto A writes a `select` or a `pass` (the line never left A), or the move from paper onto
        # B writes no `select` (by=move, what=tile, a tile other than A) with its `pass` directly after it.
        part = leg("free")
        selects = [(i, f) for i, (k, f) in enumerate(part) if k == "select" and f.get("what") == "tile" and f.get("by") in ("down", "move")]
        self.assertGreaterEqual(len(selects), 2, "the `down` on A and the move onto B")
        (_, first), (at, second) = selects[0], selects[1]
        self.assertEqual("down", first["by"])
        self.assertEqual("move", second["by"])
        self.assertNotEqual(first["tile"], second["tile"], "the move onto paper and back onto A wrote a select; the next is B's")
        self.assertEqual(("pass", second["tile"]), (part[at + 1][0], part[at + 1][1].get("tile")), "B's `pass` directly after its `select`")
        passes = [f for k, f in part if k == "pass"]
        self.assertEqual([first["tile"], second["tile"]], [f["tile"] for f in passes[:2]], "no `pass` for the move back onto A")

    def test_s022_each_tile_select_by_down_or_move_is_followed_directly_by_its_pass_and_no_other_select_is(self) -> None:
        # Wrong if: a `pass` stands without its `select`, a tile `select` by down or move has no `pass` directly after, another `select`
        # (by lift, cancel or script) is followed by one, or a `pass` has its own tile for `from`.
        for name in B.LEGS_D:
            with self.subTest(leg=name):
                self.assertEqual([], T.select_problems(leg(name)))


class Lifts(unittest.TestCase):
    def test_s022_each_lift_line_says_what_the_take_back_gives_from_its_own_fields(self) -> None:
        # Wrong if: `acted` is not (earlier a tile other than under, path_mm under 1.5, depth_mm a number under 0.2), or `left` is not
        # `earlier` where it acted and `under` otherwise.
        lines = five_d(log())
        self.assertTrue([1 for k, _ in lines if k == "lift"], "round 5d's legs hold `lift` lines")
        self.assertEqual([], B.lift_problems(lines))

    def test_s022_the_lift_made_to_act_has_acted_1_and_the_one_made_not_to_acted_0(self) -> None:
        # Wrong if: the played lifts of steps 10 and 11 of `free` (a little past a side by 0.05 mm, at a depth of 0.5 mm in the second)
        # are not the third and fourth of the leg's seven, or step 10's does not act, or step 11's does.
        lifts = [f for k, f in leg("free") if k == "lift"]
        self.assertGreaterEqual(len(lifts), 7, "the lifts of steps 8, 9, 10, 11, 12, 14 and 15")
        self.assertEqual(("1", "0"), (lifts[2]["acted"], lifts[3]["acted"]), [f["acted"] for f in lifts])

    def test_s022_the_lift_after_the_sheet_was_brought_nearer_has_cam_1_and_every_other_played_lift_cam_0(self) -> None:
        # Wrong if: `cam` is 1 on another lift, or 0 on the lift of step 12 (the key `=` while the touch rests).
        whole = log()
        lines = five_d(whole)
        lifts = [f for k, f in leg("free", whole) if k == "lift"]
        self.assertEqual("1", lifts[4]["cam"], [f["cam"] for f in lifts])
        self.assertEqual(1, len([f for k, f in lines if k == "lift" and f.get("cam") == "1"]))
        self.assertEqual({"0", "1"}, {f["cam"] for k, f in lines if k == "lift"})

    def test_s022_a_select_by_lift_naming_its_left_stands_directly_after_each_acted_lift_and_after_no_other_line(self) -> None:
        # Wrong if: an acted lift has no `select` by=lift of its `left`, or one stands after a lift that did not act or after another line.
        lines = five_d(log())
        self.assertTrue([1 for k, f in lines if k == "lift" and f.get("acted") == "1"], "an acted lift was played")
        self.assertEqual([], B.lift_select_problems(lines))


class Clicks(unittest.TestCase):
    def test_s022_each_click_down_names_a_rule_at_press_or_back300(self) -> None:
        # Wrong if: a click line has no `rule`, or one that is neither value.
        lines = five_d(log())
        self.assertTrue(B.downs(lines), "round 5d's legs hold click lines")
        self.assertEqual([], B.click_rule_problems(lines))

    def test_s022_the_back300_of_a_click_is_the_take_back_from_its_own_fields_and_none_where_no_path_was_read(self) -> None:
        # Wrong if: `back300` is not what the take-back gives from `at_press` (as under), `earlier`, `path_mm` and `depth_mm`, or is a
        # tile where `path_mm` is `none`.
        lines = five_d(log())
        self.assertEqual([], B.back300_problems(lines))
        self.assertTrue([f for f in B.downs(lines) if T.number(f.get("path_mm")) is not None], "a click with a path was played")
        self.assertTrue([f for f in B.downs(lines) if f.get("path_mm") == "none"], "a click with no path (two fingers, a tap) was played")

    def test_s022_a_click_picks_the_tile_its_own_rule_names_and_nothing_where_it_picked_nothing(self) -> None:
        # Wrong if: `picked` is `at_press` where the rule says `back300` or the other way, or a tile where `why` is fingers, no_record,
        # no_touch or leg, or a tap-to-click picks by its rule rather than by the lift before it.
        self.assertEqual([], B.picked_problems(five_d(log())))

    def test_s022_a_tap_to_click_picks_the_left_of_the_last_lift_within_300_ms_whatever_its_rule(self) -> None:
        # Wrong if: no click of `how=tap` was played, or its `picked` is not the `left` of the lift its `lift_n` names, or the lift came
        # later than the click's down less 300 ms and it picked all the same.
        lines = five_d(log())
        taps = [f for f in B.downs(lines) if f.get("how") == "tap"]
        self.assertTrue(taps, "a tap-to-click was played in click-mid-2")
        lifts = {f["n"]: f for k, f in lines if k == "lift"}
        for f in taps:
            with self.subTest(click=f["n"]):
                lift = lifts[f["lift_n"]]
                gap = float(f["down_at"]) - float(lift["up_at"])
                self.assertTrue(0 <= gap <= 300, f"the lift is {gap} ms before the click")
                self.assertEqual(lift["left"], f["picked"])

    def test_s022_the_clicks_of_click_tempt_name_one_rule_and_every_other_click_of_5d_the_other(self) -> None:
        # Wrong if: a click is played under one rule only, or click-tempt shares its rule with the other legs. (Which of the two values
        # each is, is not held: the test stands whichever `CLICK_RULE` is.)
        lines = five_d(log())
        tempt = {f["rule"] for f in B.downs(leg("click-tempt"))}
        others = {f["rule"] for name in B.LEGS_D if name != "click-tempt" for f in B.downs(leg(name))}
        self.assertEqual(1, len(tempt), tempt)
        self.assertEqual(1, len(others), others)
        self.assertEqual({"at_press", "back300"}, tempt | others)
        self.assertTrue(lines)

    def test_s022_each_clicks_effect_follows_from_its_why_before_and_picked(self) -> None:
        # Wrong if: `effect` is not none wherever why is not none, select where nothing was picked before and a tile is picked, move for
        # another tile, keep for the same, clear where nothing is picked over a tile picked before, else none.
        self.assertEqual([], B.effect_problems(five_d(log())))

    def test_s022_a_pick_line_by_click_stands_directly_after_each_click_that_selects_moves_or_clears_and_after_no_other(self) -> None:
        # Wrong if: a `keep` or `none` click is followed by a `pick`, a select/move/clear is not, or the pick's `tile` or `click_n` is not
        # the click's `picked` (none for clear) or `n`.
        lines = five_d(log())
        self.assertTrue([1 for k, _ in lines if k == "pick"], "round 5d's legs hold `pick` lines")
        self.assertEqual([], B.pick_problems(lines))

    def test_s022_each_pick_is_drawn_as_the_mark_in_force_says_and_not_at_all_in_marks_or_where_nothing_is_picked(self) -> None:
        # Wrong if: `drawn` is not none where `what` is none and in `marks`, or elsewhere not the `which` of the last `mark` line, as
        # where a pick under the blue plate on a plate that is not filled is still drawn as the ring.
        whole = log()
        self.assertEqual([], B.drawn_problems(five_d(whole), whole))

    def test_s022_each_choice_of_5d_is_by_click_selects_what_its_click_picked_and_is_right_where_it_is_the_target(self) -> None:
        # Wrong if: a `choice` line has another `how`, or its `selected` is not the `picked` of the click numbered by its `click_n`, or
        # `right` is not 1 exactly where `selected` is its `target`.
        lines = five_d(log())
        self.assertGreaterEqual(len([1 for k, _ in lines if k == "choice"]), 12, "the choices of the legs of 5d")
        self.assertEqual([], B.choice_problems(lines))


class PlayedPath(unittest.TestCase):
    def test_s022_the_click_downs_of_5d_s_legs_are_the_played_paths_19_and_free_s_are_7(self) -> None:
        # Wrong if: a click is played that the path does not give, or one is missing: marks 2, click-mid-1 2, click-mid-2 2, click-tempt 2,
        # click-full 2, click-12 1, click-48 1 and free 7 (steps 6, 7, 9, 13 and the three presses of step 15), 19 in all.
        whole = log()
        played = {"marks": 2, "click-mid-1": 2, "click-mid-2": 2, "click-tempt": 2, "click-full": 2, "click-12": 1, "click-48": 1, "free": 7}
        self.assertEqual(19, sum(played.values()))
        self.assertEqual(19, len(B.downs(five_d(whole))), {name: len(B.downs(leg(name, whole))) for name in played})
        self.assertEqual(7, len(B.downs(leg("free", whole))))

    def test_s022_the_played_clicks_of_free_give_the_effects_select_keep_clear_select_move_none_select_in_order(self) -> None:
        # Wrong if: a played click of `free` is missing, or its effect is other than the path of steps 6, 7, 9, 13 and 15 gives (the fifth
        # click is the press held across the change of sheet, which moves the pick from A to B).
        clicks = B.downs(leg("free"))
        self.assertEqual(["select", "keep", "clear", "select", "move", "none", "select"], [f["effect"] for f in clicks])

    def test_s022_the_sixth_click_of_free_has_why_no_record_the_last_how_unknown_and_the_others_how_press(self) -> None:
        # Wrong if: the click while the touch has not moved since the change of sheet picks (it has no record), or the click with no
        # pressure played is not `unknown` (it is a press: reckoned as one), or another is not a press.
        clicks = B.downs(leg("free"))
        self.assertEqual(["none"] * 5 + ["no_record", "none"], [f["why"] for f in clicks])
        self.assertEqual("unknown", clicks[6]["how"])
        self.assertEqual(["press"] * 6, [f["how"] for f in clicks[:6]])

    def test_s022_the_first_and_fourth_clicks_of_free_are_drawn_plate_on_a_plate_not_filled_and_on_a_filled_one(self) -> None:
        # Wrong if: a pick made under the blue plate is not drawn with it on a tile whatever its state: B (not filled) and A (filled)
        # both say plate.
        part = leg("free")
        picks = {f["click_n"]: f for k, f in part if k == "pick" and f.get("by") == "click"}
        clicks = B.downs(part)
        first, fourth = picks[clicks[0]["n"]], picks[clicks[3]["n"]]
        self.assertEqual(("plate", False), (first["drawn"], first["plate"] == "filled"), first)
        self.assertEqual(("plate", True), (fourth["drawn"], fourth["plate"] == "filled"), fourth)

    def test_s022_the_press_along_a_slide_has_one_down_and_one_up_with_a_release_elsewhere_and_a_slide_over_1_mm(self) -> None:
        # Wrong if: the click held while the touch moves from B to A writes no `edge=up` line of its number, or its `at_release` is the
        # down's `at_press`, or `slid_mm` is 1 or less.
        part = leg("free")
        down = B.downs(part)[1]
        ups = [f for k, f in part if k == "click" and f.get("edge") == "up" and f.get("n") == down["n"]]
        self.assertEqual(1, len(ups), ups)
        self.assertNotEqual(down["at_press"], ups[0]["at_release"])
        self.assertGreater(float(ups[0]["slid_mm"]), 1.0)

    def test_s022_the_touch_kept_down_across_the_change_of_sheet_selects_by_move_on_full_and_the_script_cleared_before(self) -> None:
        # Wrong if: the touch's first move onto a tile of `full` writes no `select` by=move (what=tile) after the `show` line of `full`, or
        # the page's script wrote no `select` and `pick` (what=none, by=script) before it.
        part = leg("free")
        show = next(i for i, (k, f) in enumerate(part) if k == "show" and f.get("sheet") == "full")
        before, after = part[:show], part[show:]
        self.assertTrue([f for k, f in before if k == "select" and f.get("by") == "script" and f.get("what") == "none"], "the line cleared by the script")
        self.assertTrue([f for k, f in before if k == "pick" and f.get("by") == "script" and f.get("what") == "none"], "the pick cleared by the script")
        self.assertTrue([f for k, f in after if k == "select" and f.get("by") == "move" and f.get("what") == "tile"], "the first move onto `full`")

    def test_s022_the_press_held_across_the_change_of_sheet_has_its_down_line_and_no_up_line_with_both_edges_in_pad_jsonl_and_the_log_no_error(self) -> None:
        # Wrong if: the press of step 15 held across the change (the fifth click down of `free`, at 9,800 ms, its up at 10,100 ms) writes
        # a `click` line with `edge=up` of its number (the down in hand was to be forgotten at the change, so the up has none), or another
        # click of `free` lacks its up, or `pad.jsonl` lacks either edge of the press, or its up is not between its down and the next click's
        # down, or came before the change of sheet (so that it was not held across it), or the log holds an `error` line.
        whole = log()
        part = leg("free", whole)
        clicks = B.downs(part)
        self.assertEqual(7, len(clicks), "the seven click downs of `free`")
        held, after = clicks[4], clicks[5]
        show = next(f for k, f in part if k == "show" and f.get("sheet") == "full")
        self.assertLess(float(held["at"]), float(show["at"]), "its down comes before the change of sheet")
        ups = [f["n"] for k, f in part if k == "click" and f.get("edge") == "up"]
        self.assertNotIn(held["n"], ups, "the up that comes after the change writes no line")
        self.assertEqual(sorted(f["n"] for i, f in enumerate(clicks) if i != 4), sorted(ups), "each other click down of `free` has its one up")
        pad = [x for x in pad_lines(seventeen().folder()) if x.get("kind") == "click" and "t" in x]
        down_t = float(held["down_at"])
        self.assertTrue([x for x in pad if x.get("edge") == "down" and abs(float(x["t"]) - down_t) <= 0.05], "pad.jsonl holds the press's down")
        between = [float(x["t"]) for x in pad if x.get("edge") == "up" and down_t < float(x["t"]) < float(after["down_at"])]
        self.assertEqual(1, len(between), "pad.jsonl holds the press's up, after its down and before the next click's down")
        # The up on the page's clock, from the next click's own `at` and `down_at`: after the `show` line of `full`.
        up_at = float(after["at"]) - (float(after["down_at"]) - between[0])
        self.assertGreater(up_at, float(show["at"]), "the up comes after the change of sheet")
        self.assertEqual([], [f for k, f in whole if k == "error"], "the log holds no `error` line")

    def test_s022_click_mid_2_first_choice_is_made_with_two_fingers_and_picks_nothing_its_second_is_a_tap_to_click(self) -> None:
        # Wrong if: the first choice's click is not `how=press fingers=2 why=fingers effect=none`, or the second is not `how=tap` with a
        # `lift_n` naming a lift (up at or before its down, 300 ms at most) and `picked` its target.
        part = leg("click-mid-2")
        clicks = B.downs(part)
        targets = [f for k, f in part if k == "target"]
        self.assertEqual(2, len(clicks), clicks)
        first, second = clicks
        self.assertEqual(("press", "2", "fingers", "none"), (first["how"], first["fingers"], first["why"], first["effect"]))
        self.assertEqual("tap", second["how"])
        lift = next(f for k, f in part if k == "lift" and f["n"] == second["lift_n"])
        self.assertLessEqual(float(lift["up_at"]), float(second["down_at"]))
        self.assertLessEqual(float(second["down_at"]) - float(lift["up_at"]), 300)
        self.assertEqual(targets[1]["tile"], second["picked"])

    def test_s022_click_mid_1_second_choice_parts_the_rules_the_neighbour_at_the_press_and_the_target_by_the_take_back(self) -> None:
        # Wrong if: the click played a little past the target's edge has `at_press` the target (it should be the neighbour) or `back300`
        # the neighbour (the take-back should give the target), or `picked` is not the tile its `rule` names.
        part = leg("click-mid-1")
        targets = [f for k, f in part if k == "target"]
        second = B.downs(part)[1]
        self.assertNotEqual(targets[1]["tile"], second["at_press"], "the press is on the neighbour")
        self.assertEqual(targets[1]["tile"], second["back300"], "the take-back from the press gives the target")
        self.assertEqual(second[second["rule"]], second["picked"])

    def test_s022_click_tempt_touching_choice_parts_the_rules_the_target_at_the_press_and_the_tile_rested_on_by_the_take_back(self) -> None:
        # Wrong if: the `touching` choice has `at_press` another tile than its target, or `back300` the target (it should be the `from`
        # tile its finger rested on), or `picked` is not the tile its `rule` names.
        part = leg("click-tempt")
        touching = next(f for k, f in part if k == "target" and f.get("tempt") == "touching")
        choice = next(f for k, f in part if k == "choice" and f.get("tempt") == "touching")
        click = next(f for f in B.downs(part) if f["n"] == choice["click_n"])
        self.assertEqual(touching["tile"], click["at_press"])
        self.assertEqual(touching["from"], click["back300"])
        self.assertNotEqual("none", touching["from"])
        self.assertEqual(click[click["rule"]], click["picked"])

    def test_s022_no_tap_line_of_5d_has_a_cause_other_than_tile_and_every_taps_line_says_form_3_gap_60_stops_0(self) -> None:
        # Wrong if: a probe or stop tap is asked for in round 5d's legs, or a `taps` line says another form, gap or stops.
        lines = five_d(log())
        self.assertEqual([], [f for k, f in lines if k == "tap" and f.get("cause") != "tile"])
        taps_lines = [f for k, f in lines if k == "taps"]
        self.assertGreaterEqual(len(taps_lines), len(B.LEGS_D), "a `taps` line at the start of each leg")
        for f in taps_lines:
            with self.subTest(line=f):
                self.assertEqual(("3", "60", "0"), (f.get("form"), f.get("gap_ms"), f.get("stops")))


class PadJsonl(unittest.TestCase):
    def test_s022_each_click_down_has_the_t_of_a_click_line_of_pad_jsonl_and_each_press_a_pressure_line_before_it(self) -> None:
        # Wrong if: a `click` line's `down_at` is not the `t` of a `click` line of `pad.jsonl` (to 0.05 ms: the log writes at most three decimals, as `num()` of `log.js` has it), or a
        # click with `how=press` has no `pressure` line of `pad.jsonl` whose `t` is within the 50 ms before it, or more than 0.05 ms after it
        # (a played press has its pressure at its click's own `t`, and the log's `down_at` is cut to three decimals, so it may lie just below).
        downs_ = B.downs(five_d(log()))
        pad = pad_lines(seventeen().folder())
        clicks = [float(x["t"]) for x in pad if x.get("kind") == "click" and "t" in x]
        pressures = [float(x["t"]) for x in pad if x.get("kind") == "pressure" and "t" in x]
        self.assertTrue(clicks, "pad.jsonl holds `click` lines")
        self.assertTrue(pressures, "pad.jsonl holds `pressure` lines")
        for f in downs_:
            with self.subTest(click=f["n"]):
                at = float(f["down_at"])
                self.assertTrue([t for t in clicks if abs(t - at) <= 0.05], f"no click line of pad.jsonl at {at}")
                if f["how"] == "press":
                    self.assertTrue([t for t in pressures if -0.05 <= at - t <= 50], f"no pressure line within 50 ms before {at}, or 0.05 ms after it")


# ---------------------------------------------------------------------------------------
# The readers tried on logs made up by hand (no run: a reader that finds nothing, or the wrong thing, is seen here)
# ---------------------------------------------------------------------------------------


def lift_line(n: str = "1", under: str = "A", earlier: str = "B", path: str = "0.2", depth: str = "0.01", acted: str = "1", left: str = "B", **more: str) -> Line:
    return ("lift", {"n": n, "under": under, "earlier": earlier, "path_mm": path, "depth_mm": depth, "acted": acted, "left": left, **more})


def click_down(n: str = "1", **more: str) -> Line:
    fields = {
        "n": n, "edge": "down", "how": "press", "rule": "at_press", "at_press": "A", "earlier": "A", "path_mm": "0", "depth_mm": "0",
        "back300": "A", "picked": "A", "before": "none", "effect": "select", "why": "none", "lift_n": "none", "down_at": "1000",
    }
    fields.update(more)
    return ("click", fields)


def pick_line(click_n: str = "1", tile: str = "A", **more: str) -> Line:
    return ("pick", {"by": "click", "click_n": click_n, "tile": tile, "what": "tile" if tile != "none" else "none", "leg": "click-full", **more})


class ReadersOnMadeUpLogs(unittest.TestCase):
    def test_s022_the_reader_of_the_take_back_names_a_lift_off_by_one_limit_a_wrong_left_or_a_wrong_acted(self) -> None:
        # Wrong if: a lift that disagrees with the take-back (path 1.5 or depth 0.2 that acted, one under both that did not, a left other
        # than earlier, earlier equal to under or none that acted) is passed, or a right one is named.
        right = (lift_line(), lift_line(path="1.49", depth="0.19"), lift_line(path="1.5", acted="0", left="A"), lift_line(depth="0.2", acted="0", left="A"),
                 lift_line(depth="none", acted="0", left="A"), lift_line(earlier="A", acted="0", left="A"), lift_line(earlier="none", acted="0", left="A"))  # fmt: skip
        self.assertEqual([], B.lift_problems(list(right)))
        for name, fault in {
            "path 1.5 acted": lift_line(path="1.5"), "depth 0.2 acted": lift_line(depth="0.2"), "depth none acted": lift_line(depth="none"),
            "under 1.49 not acted": lift_line(path="1.49", acted="0", left="A"), "left wrong": lift_line(left="A"),
            "same tile acted": lift_line(earlier="A", left="A"), "earlier none acted": lift_line(earlier="none", left="none"),
        }.items():  # fmt: skip
            with self.subTest(fault=name):
                self.assertTrue(B.lift_problems([fault]), name)

    def test_s022_the_reader_of_the_select_after_a_lift_names_a_missing_a_stray_and_a_wrong_select(self) -> None:
        # Wrong if: an acted lift with no `select` by=lift directly after it, a `select` by=lift after a lift that did not act, or one that
        # names another tile, is passed.
        sel = ("select", {"by": "lift", "tile": "B", "what": "tile", "at": "5"})
        self.assertEqual([], B.lift_select_problems([lift_line(), sel]))
        self.assertEqual([], B.lift_select_problems([lift_line(acted="0", left="A")]))
        self.assertTrue(B.lift_select_problems([lift_line()]), "no select")
        self.assertTrue(B.lift_select_problems([lift_line(acted="0", left="A"), sel]), "a select after a lift that did not act")
        self.assertTrue(B.lift_select_problems([lift_line(), ("select", {**sel[1], "tile": "A"})]), "the wrong tile")
        self.assertTrue(B.lift_select_problems([("click", {"edge": "down"}), sel]), "a select by lift after no lift")

    def test_s022_the_reader_of_back300_names_a_wrong_tile_and_a_tile_where_no_path_was_read(self) -> None:
        # Wrong if: the take-back from the press (path under 1.5 mm) is not what `back300` is held to, or a tile where `path_mm` is none.
        self.assertEqual([], B.back300_problems([click_down(earlier="B", back300="B"), click_down("2", path_mm="none", depth_mm="none", back300="none")]))
        self.assertTrue(B.back300_problems([click_down(earlier="B", back300="A")]), "the take-back acts")
        self.assertTrue(B.back300_problems([click_down(earlier="B", path_mm="1.5", back300="B")]), "the path is 1.5 mm")
        self.assertTrue(B.back300_problems([click_down(path_mm="none", depth_mm="none", back300="A")]), "no path read")

    def test_s022_the_reader_of_the_rule_names_a_rule_that_is_neither_value(self) -> None:
        # Wrong if: a click with `rule=raw` or no rule is passed.
        self.assertEqual([], B.click_rule_problems([click_down(), click_down("2", rule="back300")]))
        self.assertTrue(B.click_rule_problems([click_down(rule="raw")]))
        self.assertTrue(B.click_rule_problems([("click", {"n": "1", "edge": "down"})]))

    def test_s022_the_reader_of_the_pick_names_a_tile_other_than_its_rule_s_and_one_where_nothing_was_to_be_picked(self) -> None:
        # Wrong if: `picked` held to the other rule's tile, a tile with why=fingers, or a tap-to-click picking by its rule, is passed.
        both = dict(at_press="A", back300="B", earlier="B")
        self.assertEqual([], B.picked_problems([click_down(picked="A", **both), click_down("2", rule="back300", picked="B", **both)]))
        self.assertTrue(B.picked_problems([click_down(picked="B", **both)]), "at_press says A")
        self.assertTrue(B.picked_problems([click_down(rule="back300", picked="A", **both)]), "back300 says B")
        self.assertTrue(B.picked_problems([click_down(why="fingers", picked="A")]), "two fingers pick nothing")
        self.assertEqual([], B.picked_problems([click_down(why="no_record", picked="none")]))
        lift = lift_line("7", left="B", up_at="800")
        self.assertEqual([], B.picked_problems([lift, click_down(how="tap", lift_n="7", down_at="1100", picked="B", **both)]), "300 ms is within")
        self.assertTrue(B.picked_problems([lift, click_down(how="tap", lift_n="7", down_at="1100.5", picked="B", **both)]), "over 300 ms: nothing")
        self.assertTrue(B.picked_problems([lift, click_down(how="tap", lift_n="7", down_at="1100", picked="A", **both)]), "by the rule, not the lift")

    def test_s022_the_reader_of_the_effect_names_each_wrong_word_for_what_was_before_and_what_is_picked(self) -> None:
        # Wrong if: select, move, keep, clear and none are not each held to their case, or an effect other than none stands over a `why`.
        for before, picked, why, effect in (("none", "A", "none", "select"), ("B", "A", "none", "move"), ("A", "A", "none", "keep"),
                                            ("A", "none", "none", "clear"), ("none", "none", "none", "none"), ("A", "A", "fingers", "none")):  # fmt: skip
            with self.subTest(effect=effect):
                self.assertEqual([], B.effect_problems([click_down(before=before, picked=picked, why=why, effect=effect)]))
                other = "keep" if effect != "keep" else "move"
                self.assertTrue(B.effect_problems([click_down(before=before, picked=picked, why=why, effect=other)]))

    def test_s022_the_reader_of_the_pick_line_names_a_missing_a_stray_and_a_wrongly_named_one(self) -> None:
        # Wrong if: a select with no `pick` directly after, a `pick` after a keep or after no click, a pick of another tile or click, or a
        # pick of a clear that does not say none, is passed.
        self.assertEqual([], B.pick_problems([click_down(), pick_line()]))
        self.assertEqual([], B.pick_problems([click_down(effect="clear", picked="none", before="A"), pick_line(tile="none")]))
        self.assertEqual([], B.pick_problems([click_down(effect="keep", before="A")]))
        self.assertTrue(B.pick_problems([click_down()]), "no pick after a select")
        self.assertTrue(B.pick_problems([click_down(effect="keep", before="A"), pick_line()]), "a pick after a keep")
        self.assertTrue(B.pick_problems([click_down(), pick_line(tile="B")]), "another tile")
        self.assertTrue(B.pick_problems([click_down(), pick_line(click_n="2")]), "another click")
        self.assertTrue(B.pick_problems([click_down(effect="clear", picked="none", before="A"), pick_line(tile="A")]), "a clear names a tile")
        self.assertTrue(B.pick_problems([pick_line()]), "a pick after no click")

    def test_s022_the_reader_of_the_drawing_names_a_pick_drawn_by_the_wrong_mark_and_one_drawn_in_marks(self) -> None:
        # Wrong if: plate and ring are not told by the last `mark` line alone, whatever the pick's `plate` says, or `marks` and a pick of
        # nothing are drawn.
        def log_of(mark: str, **more: str) -> tuple[list[Line], list[Line]]:
            pick = pick_line(**{"plate": "filled", "drawn": "plate", **more})
            whole = [("mark", {"which": mark}), pick]
            return [pick], whole

        for mark, more, ok in (
            *(("plate", {"plate": state}, "plate") for state in ("filled", "guide", "unmet", "inferred", "frontier")),
            ("ring", {"plate": "filled"}, "ring"), ("ring", {"plate": "unmet"}, "ring"), ("plate", {"leg": "marks"}, "none"),
            ("plate", {"tile": "none", "what": "none"}, "none"),
        ):  # fmt: skip
            with self.subTest(mark=mark, more=more):
                lines, whole = log_of(mark, **more)
                lines[0][1]["drawn"] = ok
                self.assertEqual([], B.drawn_problems(lines, whole))
                lines[0][1]["drawn"] = "ring" if ok != "ring" else "plate"
                self.assertTrue(B.drawn_problems(lines, whole))

    def test_s022_the_reader_of_the_choice_names_another_how_a_selected_that_is_not_the_pick_and_a_wrong_right(self) -> None:
        # Wrong if: a choice of how=tap, one whose `selected` is not its click's `picked`, a wrong `right` or one naming no click is passed.
        def choice(**more: str) -> Line:
            return ("choice", {"n": "1", "leg": "click-full", "click_n": "1", "how": "click", "selected": "A", "target": "A", "right": "1", **more})

        down = click_down(leg="click-full")
        self.assertEqual([], B.choice_problems([down, choice()]))
        self.assertEqual([], B.choice_problems([down, choice(target="B", right="0")]))
        for name, fault in {"how": choice(how="tap"), "selected": choice(selected="B", right="0"), "right": choice(right="0"),
                            "right 1 for a wrong tile": choice(target="B"), "no click": choice(click_n="9")}.items():  # fmt: skip
            with self.subTest(fault=name):
                self.assertTrue(B.choice_problems([down, fault]), name)

    def test_s022_the_lines_of_5d_are_the_legs_of_5d_from_their_leg_line_to_the_next(self) -> None:
        # Wrong if: a line before the first leg of 5d, or a leg of another round, is among them, or a panel between two legs is left out.
        whole: list[Line] = [("x", {}), ("leg", {"name": "far-60k"}), ("y", {}), ("leg", {"name": "marks"}), ("z", {}), ("panel", {}),
                             ("leg", {"name": "named-taps"}), ("w", {}), ("leg", {"name": "free"}), ("v", {})]  # fmt: skip
        self.assertEqual(["leg", "z", "panel", "leg", "v"], [k for k, _ in B.d_lines(whole)])


if __name__ == "__main__":
    unittest.main()
