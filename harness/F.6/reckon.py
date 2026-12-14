#!/usr/bin/env python3
"""The reckoning of unit F.6: each statement's result from a session's log.

    python3 harness/F.6/reckon.py --session <folder of the session> --results <folder for the results>

It reads `<session>/session.log`, in the form that `harness/F.6/SESSION.md` sets, works out the
numbers of statements 1 to 5 and 9, applies each statement's rule, and writes `sNNN.json` into
the results folder, in the form of `acceptance/README.md`. A statement whose part is missing from
the session has no result, and a line `sNNN no result <part> (...)` says so. A session marked
as scripted gives no result at all: its numbers are printed, one line `sNNN <name> <value>`
each, with a line for each part that is missing.

Both folders are given; nothing is read or written anywhere else. With either left out the
command writes nothing and ends with status 2. It ends with status 0 where it read the log,
whatever the verdicts, and with 1 where there was no log to read. Python's standard library
alone.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

UNIT = "F.6"
NUMBER = re.compile(r"^-?\d+(\.\d+)?$")

LEG_STATS = (
    "median_ms",
    "p95_ms",
    "p99_ms",
    "over_20_share",
    "over_42_frames",
    "longest_ms",
    "frames",
    "rects_max",
    "rects_min",
)
FRAME_FIELDS = ("at", "ms", "cell", "rects", "chars", "glyphs")
#: A field of a frame line that a log older than the form lacks: the frame is read without it.
FRAME_TILES = "tiles"
#: The legs of statement 1 that give the least tiles of a frame, `<leg>_tiles_min`.
TILES_LEGS = ("far", "pinch-far")
#: The tiles of the whole sheet, which statement 1 asks to be drawn in every frame of `far`.
SHEET_TILES = 60000
ATLAS_FIELDS = (
    "max_texture",
    "side_small",
    "side_large",
    "side_both",
    "side_small_alt",
    "side_large_alt",
    "side_both_alt",
    "canvas_made",
    "upload_error",
    "texture_bytes",
    "glyph_ok",
    "pages",
    "draw_ms",
    "ratio",
)
#: The ink read back from a glyph of each size of the atlas in use.
INK_FIELDS = ("small", "large")
#: A glyph from each quarter of each page of the atlas, read back, and how many were blank.
QUARTERS_FIELDS = ("read", "blank")
#: The readings outside every rule, given in statement 9's result where their line is there.
DISPLAY_FIELDS = ("screen_width", "screen_height", "ratio", "panel_width", "panel_height")
PRECISION_FIELDS = ("mediump_range", "mediump_bits", "highp_range", "highp_bits")
REBUILT_FIELDS = tuple(
    f"{name}_{side}"
    for name in ("small_under", "small_fit", "small_over", "large_under", "large_fit", "large_over", "bare")
    for side in ("max", "min")
)
CONTEXT_FIELDS = ("lost", "restored", "renewed", "renewed_ok", "pixel_ok", "lock_screen", "no_context")
REPLY_FIELDS = ("ms", "bytes", "rust_ms")
#: The legs each statement needs, and their answers.
LEGS = {1: ("far", "pinch-far", "owner-far"), 2: ("full-28", "pinch-near", "pinch-through", "owner-near"), 4: ("wake",)}
ANSWERS = {1: "stutter-far", 2: "stutter-near", 4: "sheet-back"}
#: The frame rule: the median at most 17 ms, at most 5 in 100 frames over 20 ms, and at
#: most 2 frames over 42 ms.
MEDIAN_MOST = 17
OVER_20_IN_100 = 5
OVER_42_MOST = 2
#: The tiles with characters that statement 2 asks for on a stage of 1,400 by 900 points.
CHARS_FULL = 1500
REPLIES = 10
REPLY_LONGEST_MOST = 250
#: The eighteen steps of the steady part (statement 9), in their order, and its two questions.
STEPS = (
    "near-under",
    "near-over",
    "chars-2-under",
    "chars-2-over",
    "chars-3-under",
    "chars-3-over",
    "chars-4-under",
    "chars-4-over",
    "squares-under",
    "squares-over",
    "source-1-under",
    "source-1-over",
    "source-2-under",
    "source-2-over",
    "drift-28",
    "drift-32",
    "drift-40",
    "drift-60",
)
QUESTIONS = ("flicker", "missing")
#: The owner's eye: the legs whose `seen` lines are counted, and the two kinds of press.
SEEN_LEGS = ("far", "pinch-far", "owner-far", "full-28", "pinch-near", "pinch-through", "owner-near")
SEEN_KINDS = ("flicker", "gone")


def number(text: str) -> int | float | None:
    """A value of the log as a number: whole where it has no fraction."""
    if not NUMBER.match(text):
        return None
    return int(text) if "." not in text else float(text)


def fields_of(words: list[str]) -> dict[str, str]:
    out = {}
    for word in words:
        name, sign, value = word.partition("=")
        if sign:
            out[name] = value
    return out


def numbers_in(text: str) -> list[int | float] | None:
    """A field of numbers separated by commas, as `1200,1000,2000`, or None where one is no number."""
    values = [number(word) for word in text.split(",")] if text else []
    return None if any(v is None for v in values) else values


def numbers_of(found: dict[str, str], names: tuple[str, ...]) -> dict[str, int | float] | None:
    """The fields `names` of a line as numbers, or None where one is missing or no number."""
    out = {}
    for name in names:
        value = number(found.get(name, ""))
        if value is None:
            return None
        out[name] = value
    return out


class Leg:
    def __init__(self, name: str, screen: str, again: int, width, height, ratio) -> None:
        self.name = name
        self.screen = screen
        self.again = again
        self.width = width
        self.height = height
        self.ratio = ratio
        self.frames: list[dict[str, int | float]] = []

    @property
    def counted(self) -> list[dict[str, int | float]]:
        """The frames from the leg's first second on: `at` of 1000 and more."""
        return [f for f in self.frames if f["at"] >= 1000]


class Session:
    """What a log holds, line by line, as SESSION.md reads it."""

    def __init__(self, text: str) -> None:
        self.commit: str | None = None
        self.scripted = False
        self.face: str | None = None
        self.legs: list[Leg] = []
        self.answers: dict[str, int | float] = {}
        self.atlas: dict[str, int | float] | None = None
        self.ink: dict[str, int | float] | None = None
        self.quarters: dict[str, int | float] | None = None
        self.display: dict[str, int | float] | None = None
        self.precision: dict[str, int | float] | None = None
        #: The `twice` line: its count of glyphs, and the ink over each, the first time and the second.
        self.twice: tuple[int | float, list[int | float], list[int | float]] | None = None
        #: The `rebuilt` lines: each one's fields, by leg and `again`.
        self.rebuilt: dict[tuple[str, int], dict[str, int | float]] = {}
        self.context: dict[str, int | float] | None = None
        #: Whether the machine slept with the squares alone and no atlas held: `alone part=sleep`.
        self.alone = False
        self.replies: dict[str, list[dict[str, int | float]]] = {"json": [], "binary": []}
        #: The `step` lines of the steady part: each step's cell, by its name.
        self.steps: dict[str, int | float] = {}
        #: The owner's presses of F and G: the cell of each, by leg and kind.
        self.seen: dict[tuple[str, str], list[int | float]] = {}
        leg: Leg | None = None
        for raw in text.splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            keyword, _, rest = line.partition(" ")
            if keyword == "face":
                if self.face is None and rest.strip():
                    self.face = rest.strip()
                continue
            found = fields_of(rest.split())
            if keyword == "session":
                if self.commit is None:
                    self.commit = found.get("commit", "")
                    self.scripted = found.get("scripted") == "1"
            elif keyword == "leg":
                size = numbers_of(found, ("again", "width", "height", "ratio"))
                if "name" in found and size is not None:
                    leg = Leg(found["name"], found.get("screen", ""), int(size["again"]), size["width"], size["height"], size["ratio"])
                    self.legs.append(leg)
                else:
                    leg = None
            elif keyword == "frame":
                frame = numbers_of(found, FRAME_FIELDS)
                if leg is not None and frame is not None:
                    tiles = number(found.get(FRAME_TILES, ""))
                    if tiles is not None:
                        frame[FRAME_TILES] = tiles
                    leg.frames.append(frame)
            elif keyword == "answer":
                value = number(found.get("value", ""))
                if "name" in found and value is not None:
                    self.answers[found["name"]] = value
            elif keyword == "atlas":
                self.atlas = numbers_of(found, ATLAS_FIELDS) or self.atlas
            elif keyword == "ink":
                self.ink = numbers_of(found, INK_FIELDS) or self.ink
            elif keyword == "quarters":
                self.quarters = numbers_of(found, QUARTERS_FIELDS) or self.quarters
            elif keyword == "display":
                self.display = numbers_of(found, DISPLAY_FIELDS) or self.display
            elif keyword == "precision":
                self.precision = numbers_of(found, PRECISION_FIELDS) or self.precision
            elif keyword == "twice":
                glyphs = number(found.get("glyphs", ""))
                first = numbers_in(found.get("first", ""))
                second = numbers_in(found.get("second", ""))
                if glyphs is not None and first is not None and second is not None and len(first) == len(second):
                    self.twice = (glyphs, first, second)
            elif keyword == "rebuilt":
                counts = numbers_of(found, REBUILT_FIELDS)
                again = number(found.get("again", ""))
                if "leg" in found and counts is not None and again in (0, 1):
                    self.rebuilt[(found["leg"], int(again))] = counts
            elif keyword == "context":
                self.context = numbers_of(found, CONTEXT_FIELDS) or self.context
            elif keyword == "alone":
                # Only `part=sleep` has a meaning; with any other value the line is left out.
                if found.get("part") == "sleep":
                    self.alone = True
            elif keyword == "reply":
                reply = numbers_of(found, REPLY_FIELDS)
                if found.get("kind") in self.replies and reply is not None:
                    self.replies[found["kind"]].append(reply)
            elif keyword == "step":
                cell = number(found.get("cell", ""))
                if found.get("name") in STEPS and cell is not None:
                    self.steps[found["name"]] = cell
            elif keyword == "seen":
                # A line of another kind, or of a leg that is none of the seven, is left out.
                cell = number(found.get("cell", ""))
                if found.get("what") in SEEN_KINDS and found.get("leg") in SEEN_LEGS and cell is not None:
                    self.seen.setdefault((found["leg"], found["what"]), []).append(cell)

    def leg(self, name: str, again: int = 0) -> Leg | None:
        """The last leg of that name and kind that has a frame from its first second on."""
        for leg in reversed(self.legs):
            if leg.name == name and leg.again == again and leg.counted:
                return leg
        return None


# ---------------------------------------------------------------- the numbers


def median(values: list) -> int | float:
    ordered = sorted(values)
    n = len(ordered)
    middle = n // 2
    return ordered[middle] if n % 2 else (ordered[middle - 1] + ordered[middle]) / 2


def by_rank(ordered: list, p: int):
    """The percentile by rank: the value at place ceiling(p times n over 100), from 1."""
    return ordered[max(1, -(-p * len(ordered) // 100)) - 1]


def leg_numbers(frames: list[dict[str, int | float]]) -> dict[str, int | float]:
    times = sorted(f["ms"] for f in frames)
    rects = [f["rects"] for f in frames]
    n = len(times)
    return {
        "median_ms": median(times),
        "p95_ms": by_rank(times, 95),
        "p99_ms": by_rank(times, 99),
        "over_20_share": sum(1 for t in times if t > 20) / n,
        "over_42_frames": sum(1 for t in times if t > 42),
        "longest_ms": times[-1],
        "frames": n,
        "rects_max": max(rects),
        "rects_min": min(rects),
    }


def meets_rule(frames: list[dict[str, int | float]]) -> bool:
    if not frames:
        return False
    times = [f["ms"] for f in frames]
    over_20 = sum(1 for t in times if t > 20)
    over_42 = sum(1 for t in times if t > 42)
    return median(times) <= MEDIAN_MOST and over_20 * 100 <= OVER_20_IN_100 * len(times) and over_42 <= OVER_42_MOST


def named(leg_name: str, stats: dict[str, int | float], prefix: str = "") -> dict[str, int | float]:
    base = prefix + leg_name.replace("-", "_")
    return {f"{base}_{stat}": stats[stat] for stat in LEG_STATS}


def least_cell(frames: list[dict[str, int | float]]) -> int | float:
    """The least cell `s` such that the frames with a cell of at least `s` meet the rule; -1 if none."""
    for s in sorted({f["cell"] for f in frames}):
        if meets_rule([f for f in frames if f["cell"] >= s]):
            return s
    return -1


def chars_needed(width, height) -> int | float:
    if width >= 1400 and height >= 900:
        return CHARS_FULL
    return width * height / 784 * 0.93


# ---------------------------------------------------------------- the statements


class Reckoning:
    """One statement's numbers, the parts it lacks, and where it has them all, its verdict."""

    def __init__(self, statement: int) -> None:
        self.statement = statement
        self.numbers: dict[str, int | float] = {}
        self.missing: list[tuple[str, str]] = []
        self.holds = False
        self.notes: list[str] = []

    def lack(self, part: str, reason: str) -> None:
        self.missing.append((part, reason))


def legs_part(session: Session, r: Reckoning, names: tuple[str, ...]) -> dict[str, Leg]:
    present = {}
    for name in names:
        leg = session.leg(name)
        if leg is None:
            r.lack(name, "the leg is not in the session, or has no frame from 1000 ms on")
            continue
        present[name] = leg
        r.numbers.update(named(name, leg_numbers(leg.counted)))
    return present


def again_part(session: Session, r: Reckoning, names: tuple[str, ...]) -> None:
    """The legs made again at full screen: numbers kept beside, outside the rule."""
    for name in names:
        leg = session.leg(name, again=1)
        if leg is not None:
            r.numbers.update(named(name, leg_numbers(leg.counted), prefix="fullscreen_"))


def answer_part(session: Session, r: Reckoning, name: str, number_name: str) -> int | float | None:
    if name not in session.answers:
        r.lack(name, "the owner's answer is not in the session")
        return None
    r.numbers[number_name] = session.answers[name]
    return session.answers[name]


def face_note(session: Session, r: Reckoning) -> None:
    if session.face:
        r.notes.append(f"The characters were drawn in the Chinese face {session.face}.")


def tiles_part(r: Reckoning, legs: dict[str, Leg]) -> None:
    """The least tiles of a frame counted, for the legs of the rule `far` and `pinch-far`. A leg
    one of whose frames counted has no `tiles`, as in a log older than the form, gives no such
    number, and its part `<leg>-tiles` is missing."""
    for name in TILES_LEGS:
        leg = legs.get(name)
        if leg is None:
            continue
        frames = leg.counted
        if all(FRAME_TILES in f for f in frames):
            r.numbers[f"{name.replace('-', '_')}_tiles_min"] = min(f[FRAME_TILES] for f in frames)
        else:
            r.lack(f"{name}-tiles", f"a frame counted of {name} has no `tiles`: the log is older than its form")


def statement_1(session: Session) -> Reckoning:
    r = Reckoning(1)
    legs = legs_part(session, r, LEGS[1])
    tiles_part(r, legs)
    again_part(session, r, LEGS[1])
    stutter = answer_part(session, r, ANSWERS[1], "stutter")
    if not r.missing:
        # The rectangles are numbers in no rule: a tile is drawn as one to three of them, and
        # the lines between regions are rectangles too.
        r.holds = (
            meets_rule(legs["far"].counted)
            and meets_rule(legs["pinch-far"].counted)
            and r.numbers["far_tiles_min"] >= SHEET_TILES
            and stutter == 0
        )
    return r


def statement_2(session: Session) -> Reckoning:
    r = Reckoning(2)
    legs = legs_part(session, r, LEGS[2])
    again_part(session, r, LEGS[2])
    stutter = answer_part(session, r, ANSWERS[2], "stutter")
    full = legs.get("full-28")
    if full is not None:
        frames = full.counted
        most = max(f["chars"] for f in frames)
        r.numbers["chars_tiles_max"] = most
        r.numbers["chars_glyphs"] = max(f["glyphs"] for f in frames if f["chars"] == most)
        r.numbers["area_width"] = full.width
        r.numbers["area_height"] = full.height
        r.numbers["pixel_ratio"] = full.ratio
        r.numbers["chars_needed"] = chars_needed(full.width, full.height)
    near = legs.get("pinch-near")
    if near is not None:
        r.numbers["least_cell_px"] = least_cell(near.counted)
    if session.ink is None:
        r.lack("ink", "the ink line is not in the session")
    else:
        r.numbers["ink_small"] = session.ink["small"]
        r.numbers["ink_large"] = session.ink["large"]
    face_note(session, r)
    if not r.missing:
        # `ink_large` is in no rule: a page of the atlas that came out blank is caught by the
        # glyph of the smaller size, which is what the tiles of `full-28` are drawn from.
        r.holds = (
            all(meets_rule(legs[name].counted) for name in ("full-28", "pinch-near", "pinch-through"))
            and r.numbers["chars_tiles_max"] >= r.numbers["chars_needed"]
            and r.numbers["ink_small"] > 0
            and stutter == 0
        )
    return r


def statement_3(session: Session) -> Reckoning:
    """On the atlas as drawn, glyphs of 14 and 56 points: the three `_alt` sides, of the other
    reading, are given and decide nothing. A glyph from each quarter of each page is read back,
    and a blank one, or a quarter not read, fails it."""
    r = Reckoning(3)
    atlas = session.atlas
    quarters = session.quarters
    if atlas is None:
        r.lack("atlas", "the atlas line is not in the session")
    else:
        r.numbers.update(atlas)
    if quarters is None:
        r.lack("quarters", "the quarters line is not in the session")
    else:
        r.numbers["quarters_read"] = quarters["read"]
        r.numbers["quarters_blank"] = quarters["blank"]
    face_note(session, r)
    if r.missing:
        return r
    whole = quarters["blank"] == 0 and quarters["read"] == 4 * atlas["pages"]
    fits = atlas["side_both"] <= atlas["max_texture"]
    r.holds = atlas["canvas_made"] == 1 and atlas["upload_error"] == 0 and atlas["glyph_ok"] == 1 and whole and fits
    if not fits:
        r.notes.append(
            "One texture does not hold the atlas: it goes into pages, the fallback that file 08 section 7 names."
        )
    if not whole:
        r.notes.append(
            f"Of {4 * atlas['pages']} quarters of the atlas's pages, {quarters['read']} were read back and"
            f" {quarters['blank']} of those were blank."
        )
    return r


def statement_4(session: Session) -> Reckoning:
    r = Reckoning(4)
    context = session.context
    if context is None:
        r.lack("context", "the context line is not in the session")
    else:
        r.numbers.update(
            {
                "context_lost": context["lost"],
                "context_restored": context["restored"],
                "context_renewed": context["renewed"],
                "renewed_ok": context["renewed_ok"],
                "pixel_ok": context["pixel_ok"],
                "lock_screen": context["lock_screen"],
                "no_context": context["no_context"],
            }
        )
    sheet_back = answer_part(session, r, ANSWERS[4], "sheet_back")
    wake = session.leg("wake")
    # Where no context could be had, the page has nothing to draw a leg with: the statement
    # fails without it, and the leg's three numbers are left out.
    no_context = context is not None and context["no_context"] == 1
    if wake is None:
        if not no_context:
            r.lack("wake", "the leg is not in the session, or has no frame from 1000 ms on")
    else:
        stats = leg_numbers(wake.counted)
        r.numbers.update({f"wake_{k}": stats[k] for k in ("median_ms", "over_20_share", "longest_ms")})
    if context is not None:
        if context["no_context"] == 1:
            r.notes.append("No context could be had after waking: the failure case of file 08 section 6.")
        if context["renewed"] == 1:
            ok = "worked" if context["renewed_ok"] == 1 else "did not work"
            r.notes.append(
                f"A new context had to be made, and drawing again from scratch {ok}: the fallback of file 08 section 7."
            )
    if session.alone:
        # The sleep part made alone, from the introduction's key S: it adds to the note and
        # changes no number and no verdict.
        r.notes.append(
            "The machine slept with the squares alone and no atlas held: the sleep part was made alone,"
            " without the atlas of statement 3."
        )
    if not r.missing:
        r.holds = (
            sheet_back == 1 and context["pixel_ok"] == 1 and context["renewed"] == 0 and context["no_context"] == 0
        )
    return r


def statement_5(session: Session) -> Reckoning:
    r = Reckoning(5)
    for kind, prefix, part in (("json", "reply", "reply-json"), ("binary", "binary", "reply-binary")):
        replies = session.replies[kind]
        if replies:
            r.numbers[f"{prefix}_median_ms"] = median([x["ms"] for x in replies])
            r.numbers[f"{prefix}_longest_ms"] = max(x["ms"] for x in replies)
            r.numbers[f"{prefix}_bytes"] = max(x["bytes"] for x in replies)
            r.numbers[f"{prefix}_rust_ms"] = median([x["rust_ms"] for x in replies])
        if len(replies) < REPLIES:
            r.lack(part, f"{len(replies)} reply lines of kind {kind}, not {REPLIES}")
    if not r.missing:
        r.holds = r.numbers["reply_longest_ms"] <= REPLY_LONGEST_MOST
    return r


def statement_9(session: Session) -> Reckoning:
    """The steady part: each step's `step` line and its two answers, 1 for Y. It holds where every
    answer is 0, and fails where any is 1, the note naming each such step and its question."""
    r = Reckoning(9)
    lines = [name for name in STEPS if name in session.steps]
    answers = [f"steady-{name}-{q}" for name in STEPS for q in QUESTIONS]
    absent = [a for a in answers if a not in session.answers]
    if len(lines) < len(STEPS) or absent:
        r.lack(
            "steady",
            f"{len(STEPS) - len(lines)} of the {len(STEPS)} step lines and {len(absent)} of the"
            f" {len(answers)} answers are not in the session",
        )
    r.numbers["steps"] = len(lines)
    for q in QUESTIONS:
        r.numbers[f"yes_{q}"] = sum(1 for name in STEPS if session.answers.get(f"steady-{name}-{q}") == 1)
    for name in STEPS:
        base = name.replace("-", "_")
        if name in session.steps:
            r.numbers[f"{base}_cell"] = session.steps[name]
        for q in QUESTIONS:
            answer = session.answers.get(f"steady-{name}-{q}")
            if answer is not None:
                r.numbers[f"{base}_{q}"] = answer
    seen_numbers(session, r)
    readings(session, r)
    if not r.missing:
        said = []
        for name in STEPS:
            yes = [q for q in QUESTIONS if session.answers[f"steady-{name}-{q}"] == 1]
            if yes:
                said.append(f"{name} ({' and '.join(yes)})")
        r.holds = not said
        if said:
            r.notes.append(
                "Answered Y after these steps of the steady part, with the question: " + ", ".join(said) + "."
            )
    return r


def seen_numbers(session: Session, r: Reckoning) -> None:
    """Outside every rule: the owner's presses, by leg and kind, and the least, the median and the
    greatest cell they fell at, 0 where there were none. The 56 numbers are always given."""
    for leg_name in SEEN_LEGS:
        for kind in SEEN_KINDS:
            cells = session.seen.get((leg_name, kind), [])
            base = f"{leg_name.replace('-', '_')}_seen_{kind}"
            r.numbers[base] = len(cells)
            r.numbers[f"{base}_cell_min"] = min(cells) if cells else 0
            r.numbers[f"{base}_cell_median"] = median(cells) if cells else 0
            r.numbers[f"{base}_cell_max"] = max(cells) if cells else 0


def readings(session: Session, r: Reckoning) -> None:
    """Outside every rule, and only where their lines are there: the display beside the panel,
    the shader's precision, one view drawn twice, and the counts where the near level is made
    again."""
    display = session.display
    if display is not None:
        drawn = display["screen_width"] * display["ratio"]
        r.numbers.update(
            {
                "screen_width": display["screen_width"],
                "screen_height": display["screen_height"],
                "display_ratio": display["ratio"],
                "panel_width": display["panel_width"],
                "panel_height": display["panel_height"],
                # A drawn pixel in panel pixels: 2560 over 1440 times 2 is 0.8889.
                "panel_per_drawn": display["panel_width"] / drawn if display["panel_width"] > 0 and drawn > 0 else 0,
            }
        )
    if session.precision is not None:
        r.numbers.update(session.precision)
    if session.twice is not None:
        glyphs, first, second = session.twice
        shares = [abs(s - f) / f if f else (0 if s == 0 else 1) for f, s in zip(first, second)]
        r.numbers.update(
            {
                "twice_glyphs": glyphs,
                "twice_ink_first": sum(first),
                "twice_ink_second": sum(second),
                "twice_diff_share_max": max(shares) if shares else 0,
            }
        )
    for (leg_name, again), counts in session.rebuilt.items():
        prefix = ("fullscreen_" if again == 1 else "") + leg_name.replace("-", "_")
        r.numbers.update({f"{prefix}_{field}": value for field, value in counts.items()})


def scripted_extras(session: Session, reckonings: list[Reckoning]) -> None:
    """In a scripted session, the nine numbers of the wake leg rather than its three, as for every leg present."""
    wake = session.leg("wake")
    if wake is not None:
        r = reckonings[3]
        for key in ("wake_median_ms", "wake_over_20_share", "wake_longest_ms"):
            r.numbers.pop(key, None)
        r.numbers.update(named("wake", leg_numbers(wake.counted)))


# ---------------------------------------------------------------- the command


def shown(value: int | float) -> str:
    if isinstance(value, float) and value.is_integer():
        return f"{value:.1f}"
    return repr(round(value, 6)) if isinstance(value, float) else str(value)


def main(words: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="reckon.py", description="The results of statements 1 to 5 and 9 of unit F.6 from a session's log."
    )
    parser.add_argument("--session", required=True, type=Path, help="the folder of the session, which holds session.log")
    parser.add_argument("--results", required=True, type=Path, help="the folder the results are written into")
    told = parser.parse_args(words)
    log = told.session / "session.log"
    try:
        text = log.read_text(encoding="utf-8")
    except OSError as error:
        print(f"reckon.py: the log could not be read: {error}", file=sys.stderr)
        return 1
    session = Session(text)
    reckonings = [
        statement_1(session),
        statement_2(session),
        statement_3(session),
        statement_4(session),
        statement_5(session),
        statement_9(session),
    ]
    if session.commit is None:
        for r in reckonings:
            print(f"s{r.statement:03d} no result session (the log has no session line)")
        return 0
    if session.scripted:
        scripted_extras(session, reckonings)
        for r in reckonings:
            name = f"s{r.statement:03d}"
            for key, value in r.numbers.items():
                print(f"{name} {key} {shown(value)}")
            for part, reason in r.missing:
                print(f"{name} no result {part} ({reason})")
        return 0
    told.results.mkdir(parents=True, exist_ok=True)
    for r in reckonings:
        name = f"s{r.statement:03d}"
        if r.missing:
            for part, reason in r.missing:
                print(f"{name} no result {part} ({reason})")
            continue
        result = {
            "unit": UNIT,
            "statement": r.statement,
            "verdict": "holds" if r.holds else "fails",
            "commit": session.commit,
            "numbers": {k: v for k, v in r.numbers.items() if math.isfinite(v)},
        }
        if r.notes:
            result["note"] = " ".join(r.notes)
        path = told.results / f"{name}.json"
        path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{name} {result['verdict']} {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
