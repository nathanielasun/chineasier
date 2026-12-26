#!/usr/bin/env python3
"""The reckoning of unit F.6: each statement's result from the logs of one session or several.

    python3 harness/F.6/reckon.py --session <folder> [--session <folder> ...] --results <folder> [--replace N[,N...]]

It reads `<session>/session.log` of each session given, in the form that `harness/F.6/SESSION.md`
sets, and for statement 18 alone the session's `pad.jsonl` besides, works out the numbers of
statements 1 to 5, 9, 11 to 16, 18, 19 and 21, applies each statement's rule, and writes `sNNN.json` into
the results folder, in the form of `acceptance/README.md`.

Each session's `session` line names its round (`5a` where it names none): `5a`, `5b`, `5c`, `5d`, `all` (a
scripted run, which goes through the parts of the four; one made by round 5c's code went through the first three),
`both` (a scripted run of round 5b's code, which went through the parts of 5a and 5b) or `sleep`. A session of each
of the four rounds may be given together. Each statement takes its parts from the rounds
its rule names: 3, 5, 11, 12 and 16 from round 5a; 4 from the session of `sleep` where one is given,
else from round 5a; 1, 2 and 9 from round 5a and round 5b, each leg and answer from the session of its
own round; 14 from round 5b; 13, 15 and 18 from round 5c, with round 5b's figures beside 13
and 15 where a session of 5b is given apart from 5c's; 19 and 21 from round 5d, with round 5c's figures of its heavier
ring beside 21 where a session of 5c is given. Statement 21 holds its median time alone: how many of its choices are
right is reported, and held by no rule. A result carries the commit of the session of
the last round it draws on. A statement whose round was not given has no result, and says which.
Two sessions of one round, a scripted session beside any other, and a session of `both` or `all`
that is not scripted are refused with status 2, and nothing is written.

A statement that lacks a part has no result, and one line `sNNN no result <part> (...)` names the
first part missing in the order the statement lists them. A session by hand that was not on mains
power with Low Power Mode off has no result for those of statements 1, 2 and 15 that draw on it.
Of a scripted run it reads the last try of each leg: the lines that an `again` line withdraws are left out.
Of each leg's name the reckoning reads the last leg that is present and was not cut short; a family
leg, a leg of round 5c that statements 13 and 18 read, and a leg of round 5d, is taken by its `leg` line alone. A
result is written where no file was there, or where the statement is named in `--replace`; a file
whose JSON equals the result is left and told `unchanged`, and one that differs is left and told
`kept`. A scripted session gives no result at all: its numbers are printed, one line
`sNNN <name> <value>` each, with a line for each part that is missing, but that statements 19 and 21 do not name
the counts and answers of an owner's legs, which a scripted run's short legs of round 5d never have. Last come the lines
`read <name> <value>` that no statement reads and the lead does.

The folders are given; nothing is read or written anywhere else. With `--session` or `--results`
left out the command writes nothing and ends with status 2. It ends with status 0 where it read
the logs, whatever the verdicts, and with 1 where a log could not be read. Python's standard
library alone.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import re
import sys
from decimal import Decimal
from pathlib import Path

UNIT = "F.6"
STATEMENTS = (1, 2, 3, 4, 5, 9, 11, 12, 13, 14, 15, 16, 18, 19, 21)
NUMBER = re.compile(r"^-?\d+(\.\d+)?$")

#: The legs that the reckoning reads, by the plans' names (section 3 of each); a leg of another
#: name is read for no number. Those of round 5a, then those of round 5b.
LEGS_A = (
    "shader-check",
    "owner-read",
    "far-60k",
    "pinch-60k",
    "most-13k",
    "most-60k",
    "most-wide",
    "owner-far",
    "owner-most",
    "slide-far",
    "slide-read",
    "slide-near",
    "pinch-steps",
    "owner-steady",
    "owner-marks",
    "wake",
)
LEGS_B = (
    "events-60k",
    "family-near",
    "family-far",
    "family-max",
    "pad-far",
    "pad-most",
    "owner-named",
    "owner-named-12",
    "owner-family",
)
LEGS = LEGS_A + LEGS_B
#: Round 5c's legs, among them three of round 5b's names run again; no `seen` line of 5c is read.
LEGS_C = (
    "family-near",
    "family-far",
    "family-max",
    "family-long",
    "named-rings-1",
    "named-rings-2",
    "taps-free",
    "taps-held",
    "taps-kinds",
    "owner-taps",
    "named-taps",
)
LEG_STATS = (
    "median_ms",
    "p95_ms",
    "p99_ms",
    "over_20_share",
    "over_42_frames",
    "longest_ms",
    "frames",
    "plates_min",
    "chars_max",
)
#: The fields of a `frame` line that the reckoning reads; a line without one of them is left out.
FRAME_FIELDS = ("at", "ms", "p", "plates", "chars", "uploads", "sr", "sm", "sq", "mk", "mkd", "mk_on", "mk_mid")
#: Round 5b's fields of a `frame` line, and round 5c's `taps`, each read as 0 where a line has none, so that the lines
#: of the rounds before stay valid.
FRAME_FIELDS_B = ("events", "touches", "sel", "fam", "lag", "taps")
#: The kinds of a `cover` line, each with its `_need` and `_missing`.
COVER_KINDS = ("tiles", "chars", "squares", "stitches")
COVER_FIELDS = tuple(f"{kind}_{side}" for kind in COVER_KINDS for side in ("need", "missing"))
ATLAS_FIELDS = (
    "max_texture",
    "page_side",
    "cell",
    "glyph_px",
    "height",
    "pages",
    "glyphs",
    "bytes",
    "draw_ms",
    "upload_ms",
    "upload_ok",
    "glyph_ok",
    "glyphs_read",
    "mip_ok",
    "mip_diff",
    "ratio",
)
FACE_FIELDS = ("loaded", "stand_in", "missing")
TRIALS = ("r8", "mipmaps", "instanced", "range", "cull")
CONTEXT_FIELDS = ("lost", "restored", "renewed", "renewed_ok", "pixel_ok", "lock_screen", "no_context")
REPLY_FIELDS = ("ms", "bytes", "rust_ms", "tiles", "threads", "same")
SHADER_WHATS = ("corner", "inside", "s20", "s25", "s30", "s40")
SEEN_KINDS = ("flicker", "late")
SLIDE_LEGS = ("slide-far", "slide-read", "slide-near")
#: The answers of statement 12, in the order its parts are listed.
READING_ANSWERS = ("read_px_low", "read_px_high", "char_height", "unmet_ink", "readable", "pale_readable")
#: The rounds a `session` line may name, and the round of a line that names none. `both` is a scripted run of
#: rounds 5a and 5b, as round 5b's code wrote it; `all` a scripted run of the four, as round 5d's code writes it (one
#: made by round 5c's code went through the first three, and has no legs of 5d).
ROUNDS = ("5a", "5b", "5c", "5d", "both", "all", "sleep")
ROUND_UNNAMED = "5a"
#: The rounds of which a session is only ever a scripted run, each with the words its refusal names it by.
SCRIPTED_ROUNDS = {"both": "both rounds", "all": "all four rounds"}
#: The round or rounds each statement draws on, in the order a missing one is named; statement 4
#: draws on the session of `sleep` instead of round 5a's where one is given.
DRAWS_ON = {
    1: ("5a", "5b"),
    2: ("5a", "5b"),
    3: ("5a",),
    4: ("5a",),
    5: ("5a",),
    9: ("5a", "5b"),
    11: ("5a",),
    12: ("5a",),
    13: ("5c",),
    14: ("5b",),
    15: ("5c",),
    16: ("5a",),
    18: ("5c",),
    19: ("5d",),
    21: ("5d",),
}
#: The statements that the power line bars, each with the rounds whose sessions it reads for it.
POWER_BARS = {1: ("5a", "5b"), 2: ("5a", "5b"), 15: ("5c",)}
#: Statement 13: the choices of a leg of named tiles, the share of them right, and the median time.
NAMED_CHOICES = 20
RIGHT_IN_10 = 9
NAMED_MEDIAN_UNDER = 3000
#: Statement 13 of round 5c: its two legs of twenty named tiles each, the ring its rule is of, and the ring of a line
#: that names none (round 5b's lines).
RING_LEGS = ("named-rings-1", "named-rings-2")
RINGS = ("heavy", "thin")
RING_RULED = "heavy"
RING_UNNAMED = "thin"
#: The counts of a ring's words by their characters: one to four, and five or more.
CHARS_APART = 4
#: Statement 14: `family_rest_ms` as round 5b's session began with it (its `kept` line says 180), where the session
#: has no answer. The page starts at 150, file 08 section 4.16's value, from round 5c's code on; statement 14 stays
#: round 5b's, so its starting value stays 5b's here and its result is unchanged.
FAMILY_REST_MS = Decimal(180)
#: Statement 15: the lightings of each of the two legs, the least words and the longest arrival.
LIGHTINGS_A_LEG = 5
WORDS_LEAST = 90
ARRIVE_MOST = 175
#: A frame of an arrival that is lost: its `ms` over this.
LOST_OVER = 20
#: Statement 18: the taps of `taps-held` it reads; a tap's press, beside the rule since round 5d's rewording, comes after
#: its `rx` and at most this many ms after it.
SIX = 6
PRESS_WITHIN = 1500
#: Statement 18's windows of `pad.jsonl`, in ms of the application's clock from a tap's `rx`, each closed at both ends:
#: the window after a tap, and the window before it, of the same length, 700 to 600 ms before.
AFTER = (Decimal(0), Decimal(100))
BEFORE = (Decimal(-700), Decimal(-600))
#: A touch moved in a window where it moved more than this many millimetres of the trackpad.
MOVED_OVER_MM = Decimal("0.25")
#: The kinds of `pad.jsonl` line statement 18 reads by their `tag`, and the leg whose tag it reads.
PAD_KINDS = ("touch", "click", "pressure", "tap")
HELD_LEG = "taps-held"
FREE_LEG = "taps-free"
NO_PAD = "the session of round 5c has no pad.jsonl, or it has no device line"
#: Statement 19, round 5d's: the leg it reads; the taps as kept, which every `taps` line of the leg says; the two sheets
#: of the leg, each the least of its taps made; the kinds of a `pass` line's `why`; and the bound of a passing back to the
#: tile before, in ms of its `touch_at`.
FREE_USE = "free"
TAPS_KEPT = (("form", Decimal(3)), ("gap_ms", Decimal(60)), ("stops", Decimal(0)))
SHEETS_D = ("mid", "full")
KEPT_TAPS_LEAST = 20
PASS_WHYS = ("tapped", "off", "frame", "gap")
BACK_WITHIN = 100
#: Statement 19's answers that its rule reads (a yes to either fails it), and the four it gives where the session holds them.
TAP_ANSWERS = ("tap_late", "tap_too_many")
FREE_ANSWERS = ("tap_late", "tap_too_many", "line_jumped", "click_wrong")
#: The parts of statement 19 that a scripted run, whose `free` is short and whose taps are not made, is not held to: an
#: owner's counts and answers. Its numbers are printed, and no line names those parts.
SCRIPTED_SPARED_19 = ("kept-taps", "kept-fast", "tap_late", "tap_too_many")
#: Statement 21, round 5d's: the three legs of its rule, in the order a lacking one is named, each of twenty choices;
#: the `taps` of a choice made with the taps as kept; the rule in force that a choice's click must name; and the bound of
#: the median time from the tile shown to the press. The count of right choices is reported and held by no rule.
CLICK_LEGS = ("click-mid-1", "click-mid-2", "click-full")
CLICK_CHOICES = 20
CHOICE_TAPS = Decimal(3)
RULE_IN_FORCE = "at_press"
CLICK_MEDIAN_UNDER = 3000
#: The click that picked nothing because two fingers were down: its choice is not timed.
NOT_TIMED = "fingers"
#: Statement 21's candidates, each read from the choice's `click` line with `edge=down` but `at_release`, which is read
#: from its line with `edge=up`, and `slip`, which is reckoned from that line and the leg's `pass` lines (`slip_tile`); and
#: the reasons a click picked nothing.
CANDIDATES = ("at_press", "at_release", "back300", "back150", "back100", "longest", "raw", "slip")
PICKED_NOTHING = ("fingers", "no_record", "no_touch")
#: The candidate `slip`, the rule the owner adopted after the sitting of round 5d: a press forgives a slip where the line
#: came onto its tile less than `SLIP_WITHIN` ms before the press, from a tile it had stood on `SLIP_STOOD` ms or more
#: within that touch; the `pass` line of that change is the one whose `touch_at` differs from the reckoned time by
#: `SLIP_SAME` at most. The kinds of click that are presses, which alone give it a tile.
SLIP_WITHIN = 100
SLIP_STOOD = 100
SLIP_SAME = Decimal("0.005")
PRESS_HOWS = ("press", "unknown")
#: The legs of 5d beside statement 21's rule, the kinds of a tempting target, the two marks, and the kinds of a click.
CLICK_BESIDE = ("click-tempt", "click-12", "click-48")
TEMPT = "click-tempt"
TEMPT_KINDS = ("edge", "touching")
MARKS = "marks"
MARK_KINDS = ("plate", "ring")
MARK_ANSWERS = ("mark_seen", "mark_kept")
CLICK_HOWS = ("press", "tap", "unknown")
#: The parts of statement 21 that a scripted run, whose legs of 5d hold two choices each, is not held to.
SCRIPTED_SPARED_21 = ("choices",)
#: The lines for the lead of round 5c: its answers that no statement reads, and the four settings of the `trackpad`
#: line, each printed as written.
ANSWERS_READ_C = ("felt_free", "rings_confused", "tap_heard")
TRACKPAD_KEYS = ("force_suppressed", "actuate_detents", "actuation_strength", "first_click_threshold")
#: The lines for the lead of round 5d: the lag of each of its legs, the two settings of the `trackpad` line it adds, its
#: answers (each printed as written, where the session holds it), and the two values a click's `rule` may have.
LEGS_D = ("marks", "click-mid-1", "click-mid-2", "click-tempt", "click-full", "click-12", "click-48", "free")
TRACKPAD_KEYS_D = ("clicking", "clicking_bt")
ANSWERS_READ_D = ("mark_seen", "mark_kept", "line_jumped", "click_wrong")
CLICK_RULES = ("at_press", "back300")

#: The frame rule: the median at most 17 ms, at most 5 in 100 frames over 20 ms, and at most 2
#: frames over 42 ms.
MEDIAN_MOST = 17
OVER_20_IN_100 = 5
OVER_42_MOST = 2
#: The frames of the first second, under this `at`, are left out of a leg's numbers.
COUNTED_FROM = 1000
#: The plates of the whole of `full`, which statement 1 asks for in every frame far out.
SHEET_TILES = 60000
REPLIES = 10
REPLY_LONGEST_MOST = 250
ATLAS_SIDE = 4096
ATLAS_GLYPHS_LEAST = 3000
ATLAS_PAGES_MOST = 3
BYTES_PER_PAGE_MOST = 23000000
#: Statement 9's bound on a strength's change between two frames of `pinch-steps`.
CHANGE_MOST = Decimal("0.1")
#: A change between two written values is rounded to this many places before it is compared.
PLACES = Decimal("0.000000001")


def number(text: str) -> Decimal | None:
    """A value of the log as a number, exactly as written, or None where it is no number."""
    return Decimal(text) if NUMBER.match(text) else None


def fields_of(words: list[str]) -> dict[str, str]:
    out = {}
    for word in words:
        name, sign, value = word.partition("=")
        if sign:
            out[name] = value
    return out


def numbers_of(found: dict[str, str], names: tuple[str, ...]) -> dict[str, Decimal] | None:
    """The fields `names` of a line as numbers, or None where one is missing or no number."""
    out = {}
    for name in names:
        value = number(found.get(name, ""))
        if value is None:
            return None
        out[name] = value
    return out


def plain(value: Decimal | float) -> int | float:
    """A number for a result: whole where it is whole, else a float."""
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    return value


def change(a: Decimal, b: Decimal) -> Decimal:
    """The change between two written values, rounded to nine places."""
    return abs(b - a).quantize(PLACES)


def frame_of(found: dict[str, str]) -> dict[str, Decimal] | None:
    """A `frame` line's numbers: 5a's fields, each needed, and 5b's, each 0 where the line has none."""
    frame = numbers_of(found, FRAME_FIELDS)
    if frame is None:
        return None
    for name in FRAME_FIELDS_B:
        value = number(found.get(name, "0"))
        if value is None:
            return None
        frame[name] = value
    return frame


#: The lines of a withdrawn try that stay (harness/F.6/SESSION.md, "What a reader takes"), with every `tap` line whose
#: `leg=` names another leg.
KEPT_OF_A_TRY = ("window", "error", "pad", "answer", "refused", "taps-off")


def last_tries(lines: list[str]) -> list[str]:
    """The lines of a log with each withdrawn try left out: for each `again` line, those from the last `leg` line of the
    leg it names before it up to it, and itself, but for the lines that stay. A scripted run alone writes `again`, so a
    log with no such line, as that of every session by hand, comes out as it went in."""
    out: list[str] = []
    for raw in lines:
        words = raw.split()
        if words[:1] != ["again"]:
            out.append(raw)
            continue
        leg = fields_of(words[1:]).get("leg")
        starts = [j for j, x in enumerate(out) if (w := x.split())[:1] == ["leg"] and fields_of(w[1:]).get("name") == leg]
        if not starts:
            continue
        withdrawn = out[starts[-1] :]
        del out[starts[-1] :]
        for x in withdrawn:
            w = x.split()
            if w[:1] and (w[0] in KEPT_OF_A_TRY or (w[0] == "tap" and fields_of(w[1:]).get("leg") != leg)):
                out.append(x)
    return out


class Leg:
    """A leg: its `leg` line's fields, and every line that belongs to it, from its `leg` line to the
    next `leg` line or `done`, whatever field `leg=` a line carries."""

    def __init__(self, name: str, found: dict[str, str], stage: dict[str, Decimal] | None) -> None:
        self.name = name
        self.read_low = number(found.get("read_low", ""))
        self.height = number(found.get("height", ""))
        self.p_from = number(found.get("p_from", ""))
        #: The last `stage` line before the leg's `leg` line: its `width` and `height`.
        self.stage = stage
        self.frames: list[dict[str, Decimal]] = []
        #: The places in `frames` of the frames spared by a change of sheet (`owner-read` alone).
        self.spared: set[int] = set()
        self.covers: list[dict[str, Decimal]] = []
        self.slids: list[dict[str, Decimal]] = []
        #: Round 5b's lines among the leg's: each kept with its fields as written.
        self.selects: list[dict[str, str]] = []
        self.targets: list[dict[str, str]] = []
        self.choices: list[dict[str, str]] = []
        self.families: list[dict[str, str]] = []
        self.sets: list[dict[str, str]] = []
        #: Round 5c's `tap` lines that stand among the leg's lines, whatever leg their `leg=` names.
        self.taps_among: list[dict[str, str]] = []
        #: Round 5c's `tap` lines of the leg: those whose `leg=` names it, the reply of an ask that came after the leg
        #: ended among them (`Session` gives each to the last leg of the name it carries, else to the leg it stands in).
        self.taps: list[dict[str, str]] = []
        #: Round 5c's `press` lines of the leg, given to it by their `leg=` as its `tap` lines are.
        self.presses: list[dict[str, str]] = []
        #: Round 5c's `pass`, `stop` and `taps` lines among the leg's: each written in the leg, as the page handles a
        #: pen's message, a pinch, a slide or a key.
        self.passes: list[dict[str, str]] = []
        self.stops: list[dict[str, str]] = []
        self.forms: list[dict[str, str]] = []
        #: Round 5d's `show` and `wrong` lines among the leg's (those of `free`).
        self.shows: list[dict[str, str]] = []
        self.wrongs: list[dict[str, str]] = []
        #: Round 5d's `click` lines (each edge) and `lift` lines among the leg's: a choice's click and its lift are looked
        #: for among the lines of the leg it stands in, so that a leg run again is read whole and alone.
        self.clicks: list[dict[str, str]] = []
        self.lifts: list[dict[str, str]] = []
        #: A `pad` line with `on=0`, a number for `at` and a cause other than `page` stands among its lines.
        self.cut = False

    def click(self, n: str | None, edge: str) -> dict[str, str] | None:
        """The leg's first `click` line of that number and edge, or None (and None for a number that is `none`)."""
        if n is None or n == "none":
            return None
        return next((x for x in self.clicks if x.get("n") == n and x.get("edge") == edge), None)

    def lift_after(self, n: str | None) -> dict[str, str] | None:
        """The leg's first `lift` line whose `after_click` is that number, or None (and None for a number that is
        `none`)."""
        if n is None or n == "none":
            return None
        return next((x for x in self.lifts if x.get("after_click") == n), None)

    @property
    def counted(self) -> list[dict[str, Decimal]]:
        """The frames from the leg's first second on: `at` of 1000 and more."""
        return [f for f in self.frames if f["at"] >= COUNTED_FROM]

    @property
    def present(self) -> bool:
        """It has at least one frame counted."""
        return any(f["at"] >= COUNTED_FROM for f in self.frames)


class Session:
    """What a log holds, line by line, as SESSION.md reads it: of a scripted run, the last try of each leg."""

    def __init__(self, text: str, stamp: str = "", folder: Path | None = None) -> None:
        #: The name of the session's folder, the moment it began.
        self.stamp = stamp
        #: The session's folder, where statement 18 reads `pad.jsonl`.
        self.folder = folder
        self.commit: str | None = None
        self.scripted = False
        self.round = ROUND_UNNAMED
        self.power: dict[str, str] | None = None
        self.face_name: str | None = None
        self.face: dict[str, Decimal] | None = None
        self.full_sheet: dict[str, Decimal] | None = None
        self.trials: dict[str, Decimal] = {}
        self.atlas: dict[str, Decimal] | None = None
        self.replies: dict[tuple[str, str], list[dict[str, Decimal]]] = {}
        #: The last `open sheet=day kept=1` line: its numbers and its `how`.
        self.open_day: tuple[dict[str, Decimal], str] | None = None
        #: The `p` of the last `look` line: the sheet shown for the reading part's two questions.
        self.look_p: Decimal | None = None
        self.legs: list[Leg] = []
        self.shaders: dict[str, dict[str, Decimal]] = {}
        self.answers: dict[str, Decimal] = {}
        #: Each answer's value as it is written in the log.
        self.answers_written: dict[str, str] = {}
        #: Each `seen` line of a listed kind: its kind, the leg it names, and the leg it stands among.
        self.seen: list[tuple[str, str, Leg | None]] = []
        #: The `gap_ms` of every `first` line.
        self.first_gaps: list[Decimal] = []
        self.context: dict[str, Decimal] | None = None
        #: Whether the session was the sleep part alone: `alone part=sleep`.
        self.alone = False
        #: Every `tap` line of round 5c, in the order of the file.
        self.taps: list[dict[str, str]] = []
        #: The `tap` lines, and the `pass` and `stop` lines, of the log as written, the lines of a withdrawn try included:
        #: the `seq` run on through a leg run again, so that the asks that no `tap` line answers are counted on these.
        written = [w for w in (x.split() for x in text.splitlines()) if w]
        self.taps_written = [fields_of(w[1:]) for w in written if w[0] == "tap"]
        self.asks_written = [fields_of(w[1:]) for w in written if w[0] in ("pass", "stop")]
        #: The `taps-off` lines: at most one in a session.
        self.taps_off: list[dict[str, str]] = []
        #: Round 5d's `click` lines (each edge) and `lift` lines, wherever they stand, in the order of the file, each kind
        #: alone and the two together with their keyword, the `show` line with `sheet=full` of the leg `free` among the
        #: two in its place (`lifts_parting` reads where free changed the sheet); and its `wrong` lines.
        self.clicks: list[dict[str, str]] = []
        self.lifts: list[dict[str, str]] = []
        self.clicks_and_lifts: list[tuple[str, dict[str, str]]] = []
        self.wrongs: list[dict[str, str]] = []
        #: The `pad` lines with `on=0`, whatever their `at`, counted by their `cause`, in the order each cause first came.
        self.letgo: dict[str, int] = {}
        #: The `trackpad` line's fields, as written: the first, where there are several.
        self.trackpad: dict[str, str] | None = None
        #: The last leg of each name so far, to which a line that names its leg by `leg=` is given.
        last_of: dict[str, Leg] = {}
        leg: Leg | None = None
        #: The last `stage` line so far, which a `leg` line keeps.
        stage: dict[str, Decimal] | None = None
        spare_next = False
        for raw in last_tries(text.splitlines()):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            keyword, _, rest = line.partition(" ")
            found = fields_of(rest.split())
            if keyword == "session":
                if self.commit is None:
                    self.commit = found.get("commit", "")
                    self.scripted = found.get("scripted") == "1"
                    self.round = found.get("round", ROUND_UNNAMED)
            elif keyword == "stage":
                stage = numbers_of(found, ("width", "height")) or stage
            elif keyword == "power":
                self.power = found
            elif keyword == "face":
                face = numbers_of(found, FACE_FIELDS)
                if face is not None and found.get("name"):
                    self.face, self.face_name = face, found["name"]
            elif keyword == "sheet":
                sheet = numbers_of(found, ("tiles", "threads"))
                if found.get("name") == "full" and sheet is not None:
                    self.full_sheet = sheet
            elif keyword == "trial":
                ok = number(found.get("ok", ""))
                if found.get("what") in TRIALS and ok is not None:
                    self.trials[found["what"]] = ok
            elif keyword == "atlas":
                self.atlas = numbers_of(found, ATLAS_FIELDS) or self.atlas
            elif keyword == "reply":
                reply = numbers_of(found, REPLY_FIELDS)
                if found.get("sheet") in ("mid", "full") and found.get("kind") in ("json", "binary") and reply is not None:
                    self.replies.setdefault((found["sheet"], found["kind"]), []).append(reply)
            elif keyword == "open":
                opened = numbers_of(found, ("p", "whole_p", "read_high"))
                how = found.get("how")
                if found.get("sheet") == "day" and found.get("kept") == "1" and opened is not None and how in ("whole", "middle"):
                    self.open_day = (opened, how)
            elif keyword == "look":
                # Its `sheet` is in no rule; a line whose `p` is no number is left out.
                look_p = number(found.get("p", ""))
                if look_p is not None:
                    self.look_p = look_p
            elif keyword == "leg":
                spare_next = False
                if "name" in found:
                    leg = Leg(found["name"], found, stage)
                    self.legs.append(leg)
                    last_of[leg.name] = leg
                else:
                    leg = None
            elif keyword == "done":
                leg = None
                spare_next = False
            elif keyword == "frame":
                frame = frame_of(found)
                if leg is not None and frame is not None:
                    if spare_next:
                        leg.spared.add(len(leg.frames))
                        spare_next = False
                    leg.frames.append(frame)
            elif keyword == "set":
                # The first frame after a change of sheet in the reading part may write to the chip.
                if found.get("name") == "sheet" and leg is not None and leg.name == "owner-read":
                    spare_next = True
                if leg is not None:
                    leg.sets.append(found)
            elif keyword in ("select", "target", "choice", "family"):
                if leg is not None:
                    {"select": leg.selects, "target": leg.targets, "choice": leg.choices, "family": leg.families}[
                        keyword
                    ].append(found)
            elif keyword == "tap":
                # The page writes it when the application's reply comes, which may be after the leg that asked has ended:
                # its `leg=` names the leg that asked, and the line is that leg's wherever it stands.
                self.taps.append(found)
                if leg is not None:
                    leg.taps_among.append(found)
                owner = last_of.get(found.get("leg", ""), leg)
                if owner is not None:
                    owner.taps.append(found)
            elif keyword == "press":
                owner = last_of.get(found.get("leg", ""), leg)
                if owner is not None:
                    owner.presses.append(found)
            elif keyword in ("pass", "stop", "taps"):
                if leg is not None:
                    {"pass": leg.passes, "stop": leg.stops, "taps": leg.forms}[keyword].append(found)
            elif keyword in ("show", "wrong"):
                if keyword == "wrong":
                    self.wrongs.append(found)
                if keyword == "show" and leg is not None and leg.name == "free" and found.get("sheet") == "full":
                    self.clicks_and_lifts.append((keyword, found))
                if leg is not None:
                    {"show": leg.shows, "wrong": leg.wrongs}[keyword].append(found)
            elif keyword in ("click", "lift"):
                (self.clicks if keyword == "click" else self.lifts).append(found)
                self.clicks_and_lifts.append((keyword, found))
                if leg is not None:
                    (leg.clicks if keyword == "click" else leg.lifts).append(found)
            elif keyword == "taps-off":
                self.taps_off.append(found)
            elif keyword == "trackpad":
                if self.trackpad is None:
                    self.trackpad = found
            elif keyword == "pad":
                # Only a let-go with a time in a leg, by anything but the page itself, cuts the leg short.
                at = number(found.get("at", ""))
                if leg is not None and found.get("on") == "0" and at is not None and found.get("cause") != "page":
                    leg.cut = True
                if found.get("on") == "0" and "cause" in found:
                    self.letgo[found["cause"]] = self.letgo.get(found["cause"], 0) + 1
            elif keyword == "first":
                gap = number(found.get("gap_ms", ""))
                if gap is not None:
                    self.first_gaps.append(gap)
            elif keyword == "cover":
                cover = numbers_of(found, COVER_FIELDS)
                if leg is not None and cover is not None:
                    leg.covers.append(cover)
            elif keyword == "slid":
                slid = numbers_of(found, ("diff_max", "ok"))
                if leg is not None and slid is not None:
                    leg.slids.append(slid)
            elif keyword == "shader":
                shader = numbers_of(found, ("diff", "ok"))
                if found.get("what") in SHADER_WHATS and shader is not None:
                    self.shaders[found["what"]] = shader
            elif keyword == "answer":
                value = number(found.get("value", ""))
                if "name" in found and value is not None:
                    self.answers[found["name"]] = value
                    self.answers_written[found["name"]] = found["value"]
            elif keyword == "seen":
                # A line of another kind, or of a leg that is none of the twenty-five, is left out.
                if found.get("what") in SEEN_KINDS and found.get("leg") in LEGS:
                    self.seen.append((found["what"], found["leg"], leg))
            elif keyword == "context":
                self.context = numbers_of(found, CONTEXT_FIELDS) or self.context
            elif keyword == "alone" and found.get("part") == "sleep":
                # Only `part=sleep` has a meaning; with any other value the line is left out.
                self.alone = True

    def leg(self, name: str) -> Leg | None:
        """The leg of that name that is taken: the last that is present and was not cut short."""
        for leg in reversed(self.legs):
            if leg.name == name and leg.present and not leg.cut:
                return leg
        return None

    def any_leg(self, name: str, frames: int = 0) -> Leg | None:
        """The last leg of that name not cut short with at least `frames` frame lines of any `at`."""
        for leg in reversed(self.legs):
            if leg.name == name and not leg.cut and len(leg.frames) >= frames:
                return leg
        return None

    def read(self, name: str) -> Leg | None:
        """The leg of that name whose lines a rule of every frame reads: the one taken, or where none of
        that name is present, the last not cut short, whose frames are all of its first second."""
        return self.leg(name) or self.any_leg(name)

    def dropped(self, leg: Leg | None) -> bool:
        """Whether a leg is as if it were not in the log: cut short, or not the one read of its name."""
        return leg is not None and (leg.cut or self.read(leg.name) is not leg)

    def seen_count(self, kind: str, name: str) -> int:
        """The `seen` lines of that kind that name that leg, but those among the lines of a leg dropped."""
        return sum(1 for what, named, among in self.seen if what == kind and named == name and not self.dropped(among))

    @property
    def on_mains(self) -> bool:
        return self.power is not None and self.power.get("source") == "ac" and self.power.get("low_power") == "0"


# ---------------------------------------------------------------- the numbers


def median(values: list[Decimal]) -> Decimal:
    ordered = sorted(values)
    n = len(ordered)
    middle = n // 2
    return ordered[middle] if n % 2 else (ordered[middle - 1] + ordered[middle]) / 2


def by_rank(ordered: list[Decimal], p: int) -> Decimal:
    """The percentile by rank: the value at place ceiling(p times n over 100), from 1."""
    return ordered[max(1, -(-p * len(ordered) // 100)) - 1]


def leg_numbers(frames: list[dict[str, Decimal]]) -> dict[str, Decimal | int]:
    times = sorted(f["ms"] for f in frames)
    n = len(times)
    return {
        "median_ms": median(times),
        "p95_ms": by_rank(times, 95),
        "p99_ms": by_rank(times, 99),
        "over_20_share": Decimal(sum(1 for t in times if t > 20)) / n,
        "over_42_frames": sum(1 for t in times if t > 42),
        "longest_ms": times[-1],
        "frames": n,
        "plates_min": min(f["plates"] for f in frames),
        "chars_max": max(f["chars"] for f in frames),
    }


def meets_rule(frames: list[dict[str, Decimal]]) -> bool:
    if not frames:
        return False
    times = [f["ms"] for f in frames]
    over_20 = sum(1 for t in times if t > 20)
    over_42 = sum(1 for t in times if t > 42)
    return median(times) <= MEDIAN_MOST and over_20 * 100 <= OVER_20_IN_100 * len(times) and over_42 <= OVER_42_MOST


def named(leg_name: str, stats: dict[str, Decimal | int]) -> dict[str, Decimal | int]:
    base = leg_name.replace("-", "_")
    return {f"{base}_{stat}": stats[stat] for stat in LEG_STATS}


def spoken(name: str) -> str:
    """A name of the log as a sentence has it: each `_` a space."""
    return name.replace("_", " ")


# ---------------------------------------------------------------- the statements


class Reckoning:
    """One statement's numbers, the parts it lacks, and where it has them all, its verdict."""

    def __init__(self, statement: int) -> None:
        self.statement = statement
        self.numbers: dict[str, Decimal | int | float] = {}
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
            r.lack(name, "the leg is not in the session, or has no frame from 1000 ms on, or every run of it was cut short")
            continue
        present[name] = leg
        r.numbers.update(named(name, leg_numbers(leg.counted)))
    return present


def answer_part(session: Session, r: Reckoning, name: str) -> Decimal | None:
    if name not in session.answers:
        r.lack(name, "the owner's answer is not in the session")
        return None
    r.numbers[name] = session.answers[name]
    return session.answers[name]


def cover_missing(legs: list[Leg]) -> int | Decimal:
    """The sum, over every `cover` line of the legs, of its four `_missing` fields."""
    return sum((c[f"{kind}_missing"] for leg in legs for c in leg.covers for kind in COVER_KINDS), Decimal(0))


def power_notes(sessions: tuple[Session, ...], r: Reckoning) -> None:
    """The notes of statements 1 and 2: mains power, and the fallback of the cull where a session that the
    statement draws on took it."""
    r.notes.append("The speed was measured on mains power with Low Power Mode off.")
    if any(session.trials.get("range") == 0 for session in sessions):
        r.notes.append(
            "No run of a batch could be drawn from an offset, so the batches were drawn whole and culled in the"
            " shader, which is not 4.15's means (file 08 section 4.15); the lead tells the owner."
        )


def far_frames(r: Reckoning, leg: Leg | None) -> None:
    """The counted frames of a pinch whose `p` is under the `read_low` of its `leg` line, and their least plates."""
    if leg is None:
        return
    base = leg.name.replace("-", "_")
    far = [f for f in leg.counted if leg.read_low is not None and f["p"] < leg.read_low]
    r.numbers[f"{base}_far_frames"] = len(far)
    r.numbers[f"{base}_far_plates_min"] = min((f["plates"] for f in far), default=0)


def statement_1(a: Session, b: Session) -> Reckoning:
    r = Reckoning(1)
    legs = legs_part(a, r, ("far-60k", "pinch-60k", "owner-far"))
    far_frames(r, legs.get("pinch-60k"))
    stutter = answer_part(a, r, "stutter_far")
    legs.update(legs_part(b, r, ("events-60k", "pad-far")))
    far_frames(r, legs.get("events-60k"))
    stutter_pad = answer_part(b, r, "stutter_pad_far")
    power_notes((a, b), r)
    if not r.missing:
        n = r.numbers
        r.holds = (
            all(meets_rule(legs[name].counted) for name in ("far-60k", "pinch-60k", "owner-far", "events-60k", "pad-far"))
            and n["far_60k_plates_min"] == SHEET_TILES
            and n["pinch_60k_far_frames"] >= 1
            and n["pinch_60k_far_plates_min"] == SHEET_TILES
            and n["events_60k_far_frames"] >= 1
            and n["events_60k_far_plates_min"] == SHEET_TILES
            and stutter == 0
            and stutter_pad == 0
        )
    return r


def wide_note(numbers: dict[str, Decimal | int | float]) -> str:
    """Statement 2's sentence on the counts of `most-wide`, in every case: what the stage itself touches with
    the sheet's middle at its centre is not file 08 section 4.7's count, which is the most over the trial's
    slide, counted with a margin round the stage (statement 10, check (i))."""
    tiles, chars = numbers.get("most_wide_need"), numbers.get("most_wide_chars_need")
    counted = f", {plain(tiles)} tiles and {plain(chars)} characters here," if tiles is not None and chars is not None else ""
    return (
        f"most_wide_need and most_wide_chars_need{counted} are what the stage itself touches with the sheet's middle"
        " at its centre, on the stage of 1,400 by 813 px at 7 px to a unit. File 08 section 4.7's 3,708 tiles and"
        " 7,976 characters are another count: the most over the trial's slide across the sheet, counted with a"
        " margin round the stage, which statement 10 checks on the made-up sheet mid."
    )


def statement_2(a: Session, b: Session) -> Reckoning:
    r = Reckoning(2)
    names = ("most-13k", "most-60k", "most-wide", "owner-most", "pad-most")
    legs = legs_part(a, r, names[:4])
    legs.update(legs_part(b, r, names[4:]))
    for name, leg in legs.items():
        if leg.covers:
            base = name.replace("-", "_")
            r.numbers[f"{base}_tiles_need_max"] = max(c["tiles_need"] for c in leg.covers)
            r.numbers[f"{base}_chars_need_max"] = max(c["chars_need"] for c in leg.covers)
    wide = legs.get("most-wide")
    if wide is not None and wide.covers:
        r.numbers["most_wide_need"] = wide.covers[0]["tiles_need"]
        r.numbers["most_wide_chars_need"] = wide.covers[0]["chars_need"]
    r.numbers["cover_missing"] = cover_missing(list(legs.values()))
    bare = [name for name, leg in legs.items() if not leg.covers]
    if bare:
        r.lack("cover", f"no cover line in the leg {', '.join(bare)}")
    stutter = answer_part(a, r, "stutter_most")
    stutter_pad = answer_part(b, r, "stutter_pad_most")
    # The leg slide-read is given beside, in no rule, and its absence is no part missing.
    slide_read = a.leg("slide-read")
    if slide_read is not None:
        r.numbers.update(named("slide-read", leg_numbers(slide_read.counted)))
    power_notes((a, b), r)
    r.notes.append(wide_note(r.numbers))
    if not r.missing:
        r.holds = (
            all(meets_rule(legs[name].counted) for name in names)
            and r.numbers["cover_missing"] == 0
            and stutter == 0
            and stutter_pad == 0
        )
    return r


def statement_3(session: Session) -> Reckoning:
    r = Reckoning(3)
    face = session.face
    if face is None:
        r.lack("face", "the face line is not in the session")
    else:
        r.numbers["face_loaded"] = face["loaded"]
        r.numbers["face_stand_in"] = face["stand_in"]
        r.numbers["face_missing"] = face["missing"]
    for what in ("r8", "mipmaps"):
        if what in session.trials:
            r.numbers[f"trial_{what}_ok"] = session.trials[what]
    absent = [what for what in ("r8", "mipmaps") if what not in session.trials]
    if absent:
        r.lack("trial", f"the trial line of {' and '.join(absent)} is not in the session")
    atlas = session.atlas
    if atlas is None:
        r.lack("atlas", "the atlas line is not in the session")
    else:
        r.numbers.update(atlas)
        r.numbers["bytes_per_page"] = atlas["bytes"] / atlas["pages"] if atlas["pages"] != 0 else 0
    if session.face_name:
        r.notes.append(f"The atlas was drawn in the face {spoken(session.face_name)}.")
    r.notes.append(
        "Its bytes are worked out from what was uploaded, the format and the sizes given to WebGL, since a page"
        " cannot read the web view's own memory."
    )
    if not r.missing:
        n = r.numbers
        r.holds = (
            n["max_texture"] >= ATLAS_SIDE
            and n["page_side"] == ATLAS_SIDE
            and n["glyphs"] >= ATLAS_GLYPHS_LEAST
            and 1 <= n["pages"] <= ATLAS_PAGES_MOST
            and n["bytes_per_page"] <= BYTES_PER_PAGE_MOST
            and n["upload_ok"] == 1
            and n["glyph_ok"] == 1
            and n["mip_ok"] == 1
            and n["trial_r8_ok"] == 1
            and n["trial_mipmaps_ok"] == 1
            and n["face_loaded"] == 1
            and n["face_stand_in"] == 0
            and n["face_missing"] == 0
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
    sheet_back = answer_part(session, r, "sheet_back")
    # Where no context could be had, the page has nothing to draw a leg with: the statement fails
    # without it, and the leg's three numbers are left out.
    no_context = context is not None and context["no_context"] == 1
    wake = session.leg("wake")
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
            ok = "drew as before" if context["renewed_ok"] == 1 else "did not draw as before"
            r.notes.append(
                f"The context was lost and not restored, so the page made a new one and drew the sheet again from"
                f" what it keeps, which {ok}: the fallback of file 08 section 7."
            )
    if context is not None and context["lost"] == 0:
        r.notes.append(
            "No context was lost in the session, so that the coming back of a lost one rests on the scripted run's"
            " forced loss."
        )
    if session.alone:
        r.notes.append("The machine slept with the squares alone and no atlas held: the sleep part was made alone.")
    if not r.missing:
        r.holds = sheet_back == 1 and context["pixel_ok"] == 1 and context["renewed"] == 0 and context["no_context"] == 0
    return r


def reply_numbers(replies: list[dict[str, Decimal]], prefix: str) -> dict[str, Decimal]:
    return {
        f"{prefix}_median_ms": median([x["ms"] for x in replies]),
        f"{prefix}_longest_ms": max(x["ms"] for x in replies),
        f"{prefix}_bytes": max(x["bytes"] for x in replies),
        f"{prefix}_rust_ms": median([x["rust_ms"] for x in replies]),
    }


def statement_5(session: Session) -> Reckoning:
    r = Reckoning(5)
    sheet = session.full_sheet
    if sheet is None:
        r.lack("sheet", "the sheet line of full is not in the session")
    for kind, prefix in (("json", "reply"), ("binary", "binary")):
        replies = session.replies.get(("full", kind), [])
        if replies:
            r.numbers.update(reply_numbers(replies, prefix))
        if len(replies) < REPLIES:
            r.lack(f"reply-{kind}", f"{len(replies)} reply lines of full of the kind {kind}, not {REPLIES}")
    for kind, prefix in (("json", "mid_reply"), ("binary", "mid_binary")):
        replies = session.replies.get(("mid", kind), [])
        if replies:
            r.numbers.update(reply_numbers(replies, prefix))
    if sheet is not None:
        lines = session.replies.get(("full", "json"), []) + session.replies.get(("full", "binary"), [])
        r.numbers["mismatches"] = sum(
            1 for x in lines if x["tiles"] != sheet["tiles"] or x["threads"] != sheet["threads"] or x["same"] != 1
        )
    r.notes.append("The sheet full is made from the widened pool of characters, and mid and day are not.")
    if not r.missing:
        r.holds = r.numbers["mismatches"] == 0 and r.numbers["reply_longest_ms"] <= REPLY_LONGEST_MOST
    return r


def legs_part_quiet(session: Session, r: Reckoning, names: tuple[str, ...]) -> list[Leg]:
    """The legs that are present, each one missing named as a part; their nine numbers are not given."""
    present = []
    for name in names:
        leg = session.leg(name)
        if leg is None:
            r.lack(name, "the leg is not in the session, or has no frame from 1000 ms on")
        else:
            present.append(leg)
    return present


def upload_frames(session: Session, names: tuple[str, ...]) -> int:
    """Statement 9: the frames of the legs of those names that write to the chip, every frame of each leg read
    counted, but the first frame after a change of sheet in `owner-read` and the frames with `sel=1` or `fam=1`."""
    count = 0
    for name in names:
        leg = session.read(name)
        if leg is None or name == "wake":
            continue
        for k, f in enumerate(leg.frames):
            if f["uploads"] > 0 and k not in leg.spared and f["sel"] != 1 and f["fam"] != 1:
                count += 1
    return count


def statement_9(a: Session, b: Session) -> Reckoning:
    r = Reckoning(9)
    slides = legs_part_quiet(a, r, SLIDE_LEGS)
    changed = 0
    for leg in slides:
        frames = leg.counted
        first = frames[0]
        for f in frames:
            if any(change(first[k], f[k]) != 0 for k in ("sr", "sm", "sq", "mk")) or f["mkd"] != 0:
                changed += 1
    r.numbers["slide_changed_frames"] = changed
    slids = [s for leg in slides for s in leg.slids]
    r.numbers["slid_lines"] = len(slids)
    r.numbers["slid_not_ok"] = sum(1 for s in slids if s["ok"] != 1)
    r.numbers["slid_diff_max"] = max((s["diff_max"] for s in slids), default=0)
    bare = [leg.name for leg in slides if not leg.slids]
    if bare:
        r.lack("slid", f"no slid line in the leg {', '.join(bare)}")
    r.numbers["cover_missing"] = cover_missing(slides)
    # The legs of 5a from the session of 5a and those of 5b from the session of 5b.
    r.numbers["upload_frames"] = upload_frames(a, LEGS_A) + upload_frames(b, LEGS_B)
    pinch = a.any_leg("pinch-steps", frames=2)
    if pinch is None:
        r.lack("pinch-steps", "the leg is not in the session, or has fewer than two frame lines")
    else:
        frames = pinch.frames
        r.numbers["pinch_steps_change_max"] = max(
            change(x[k], y[k]) for x, y in itertools.pairwise(frames) for k in ("sr", "sm", "sq")
        )
        r.numbers["pinch_steps_mkd_max"] = max(f["mkd"] for f in frames)
    steady = answer_part(a, r, "steady")
    for kind in SEEN_KINDS:
        for name in LEGS:
            session = a if name in LEGS_A else b
            r.numbers[f"seen_{kind}_{name.replace('-', '_')}"] = session.seen_count(kind, name)
    if not r.missing:
        n = r.numbers
        r.holds = (
            n["slide_changed_frames"] == 0
            and n["slid_not_ok"] == 0
            and n["cover_missing"] == 0
            and n["upload_frames"] == 0
            and n["pinch_steps_change_max"] <= CHANGE_MOST
            and n["pinch_steps_mkd_max"] <= CHANGE_MOST
            and steady == 1
        )
    return r


def statement_11(session: Session) -> Reckoning:
    r = Reckoning(11)
    leg = session.any_leg("shader-check")
    if leg is None:
        r.lack("shader-check", "the leg line of shader-check is not in the session")
    else:
        r.numbers["uploads_max"] = max((f["uploads"] for f in leg.frames), default=0)
    for what in SHADER_WHATS:
        shader = session.shaders.get(what)
        if shader is not None:
            r.numbers[f"{what}_diff"] = shader["diff"]
            r.numbers[f"{what}_ok"] = shader["ok"]
    absent = [what for what in SHADER_WHATS if what not in session.shaders]
    if absent:
        r.lack("shader", f"no shader line of {', '.join(absent)}")
    r.numbers["shader_ok_count"] = sum(1 for s in session.shaders.values() if s["ok"] == 1)
    if not r.missing:
        r.holds = r.numbers["shader_ok_count"] == len(SHADER_WHATS) and r.numbers["uploads_max"] == 0
    return r


def atlas_height(session: Session) -> str:
    """Statement 12's sentence of the height the atlas was drawn at, as its `atlas` line writes it."""
    tail = "a height set by eye scaled the glyph's quad, where the program will draw its atlas at the height that is set."
    if session.atlas is None:
        return f"The atlas line is not in the session, so the height the atlas was drawn at is not known; {tail}"
    return f"The atlas was drawn at {plain(session.atlas['height'])} units, and {tail}"


def statement_12(session: Session) -> Reckoning:
    r = Reckoning(12)
    for name in READING_ANSWERS:
        answer_part(session, r, name)
    low = session.answers.get("read_px_low")
    if low is not None:
        r.numbers["marks_px_high"] = low
        r.numbers["marks_px_low"] = low * 2 / 3
        r.numbers["p_far"] = low * 2 / 3
    if session.face is None:
        r.lack("face", "the face line is not in the session")
    opened = session.open_day
    if opened is None:
        r.lack("open", "no open line of the sheet day with kept=1 is in the session")
    else:
        values, how = opened
        r.numbers["open_day_p"] = values["p"]
        r.numbers["open_day_whole_p"] = values["whole_p"]
        r.numbers["open_day_read_high"] = values["read_high"]
        r.numbers["open_day_middle"] = 1 if how == "middle" else 0
    # The sheet shown for the two questions: its `p` is held to the answer read_px_high, and adds no number.
    if session.look_p is None:
        r.lack("look", "no look line is in the session")
    if not r.missing:
        values, how = opened
        whole, high = plain(values["whole_p"]), plain(values["read_high"])
        if how == "whole":
            opening = (
                f"At the kept values the first day's sheet opens whole: its whole size, {whole} px to a unit, is at"
                f" least the upper end of read_px, {high}."
            )
        else:
            opening = (
                f"At the kept values the first day's sheet opens on its middle: its whole size, {whole} px to a"
                f" unit, is under the upper end of read_px, {high}."
            )
        r.notes += [
            f"The characters were read in the face {spoken(session.face_name)}.",
            opening,
            (
                f"marks_px and p_far followed read_px: marks_px ends at {plain(low)}, where read_px begins, and"
                " p_far is its lower end."
            ),
            (
                "The lower end of marks_px at two thirds of its upper end is a reading, since file 08 section 4.16"
                " ties only the upper end."
            ),
            atlas_height(session),
        ]
        r.holds = (
            session.answers["readable"] == 1
            and session.answers["pale_readable"] == 1
            and change(session.look_p, session.answers["read_px_high"]) == 0
        )
    return r


def median_or_0(values: list[Decimal]) -> Decimal | int:
    return median(values) if values else 0


def share(count: int, of: int) -> Decimal | int:
    return Decimal(count) / Decimal(of) if of else 0


def numbers_in(lines: list[dict[str, str]], name: str) -> list[Decimal]:
    """The values of a field over the lines where it is a number."""
    return [v for v in (number(line.get(name, "")) for line in lines) if v is not None]


def named_numbers(leg: Leg) -> dict[str, Decimal | int]:
    """Statement 13's eleven numbers of a leg of named tiles, from its `choice` and `target` lines alone."""
    choices = leg.choices
    lifts = [c for c in choices if c.get("how") == "lift"]
    right = sum(1 for c in choices if c.get("right") == "1")
    stats: dict[str, Decimal | int] = {
        "choices": len(choices),
        "right": right,
        "right_share": share(right, len(choices)),
        "lifts": len(lifts),
        "median_ms": median_or_0(numbers_in(lifts, "time_ms")),
        "slid_share": share(sum(1 for c in choices if c.get("slid") == "1"), len(choices)),
        "off_units_median": median_or_0(numbers_in(choices, "off_units")),
        "off_mm_median": median_or_0(numbers_in(choices, "off_mm")),
        "mm_w_median": median_or_0(numbers_in(leg.targets, "mm_w")),
        "mm_h_median": median_or_0(numbers_in(leg.targets, "mm_h")),
        "char_height_pt": leg.height * leg.p_from if leg.height is not None and leg.p_from is not None else 0,
    }
    base = leg.name.replace("-", "_")
    return {f"{base}_{key}": value for key, value in stats.items()}


def ring_of(line: dict[str, str]) -> str:
    """The ring of a `target` or `choice` line: `thin` where it names none, as round 5b's lines do."""
    return line.get("ring", RING_UNNAMED)


def differences(lines: list[dict[str, str]], later: str, earlier: str) -> list[Decimal]:
    """Over the lines where both fields are numbers, the one less the other, on the decimals as written."""
    out = []
    for line in lines:
        a, b = number(line.get(later, "")), number(line.get(earlier, ""))
        if a is not None and b is not None:
            out.append(a - b)
    return out


def ring_numbers(choices: list[dict[str, str]], targets: list[dict[str, str]]) -> dict[str, Decimal | int]:
    """Statement 13's sixteen numbers of a set of named tiles, from its `choice` and `target` lines: the medians of
    time, look and slide over the choices that ended at a lift, those of the distances over every choice, the median
    width of the blocks and the count of the words by their characters over the targets."""
    lifts = [c for c in choices if c.get("how") == "lift"]
    right = sum(1 for c in choices if c.get("right") == "1")
    stats: dict[str, Decimal | int] = {
        "choices": len(choices),
        "right": right,
        "right_share": share(right, len(choices)),
        "lifts": len(lifts),
        "median_ms": median_or_0(numbers_in(lifts, "time_ms")),
        "look_median_ms": median_or_0(differences(lifts, "first_at", "shown_at")),
        "slide_median_ms": median_or_0(differences(lifts, "end_at", "first_at")),
        "slid_share": share(sum(1 for c in choices if c.get("slid") == "1"), len(choices)),
        "off_units_median": median_or_0(numbers_in(choices, "off_units")),
        "off_mm_median": median_or_0(numbers_in(choices, "off_mm")),
        "mm_w_median": median_or_0(numbers_in(targets, "mm_w")),
    }
    chars = numbers_in(targets, "chars")
    for k in range(1, CHARS_APART + 1):
        stats[f"chars_{k}"] = sum(1 for x in chars if x == k)
    stats[f"chars_{CHARS_APART + 1}_or_more"] = sum(1 for x in chars if x > CHARS_APART)
    return stats


def beside_b(b: Session | None, c: Session) -> Session | None:
    """The session of round 5b whose figures stand beside a statement of round 5c: one given apart from the session of
    5c. A scripted run of all three rounds is one session, whose legs of a name shared by 5b and 5c are 5c's, so its
    own 5b figures are not set beside."""
    return b if b is not None and b is not c else None


def b_sentence(b: Session) -> str:
    return f"Round 5b's figures beside it come from {b.stamp} on {b.commit}."


def statement_13(c: Session, b: Session | None) -> Reckoning:
    """Round 5c's: the two legs of named tiles, each taken by its `leg` line alone (the last not cut short), the rule
    held of the heavier ring's twenty choices, the thin ring's figures, `named-taps`' and round 5b's beside it."""
    r = Reckoning(13)
    legs = []
    for name in RING_LEGS:
        leg = c.any_leg(name)
        if leg is None:
            r.lack(name, "the leg is not in the session, or every run of it was cut short")
        else:
            legs.append(leg)
    choices = [x for leg in legs for x in leg.choices]
    targets = [x for leg in legs for x in leg.targets]
    for ring in RINGS:
        mine = ring_numbers([x for x in choices if ring_of(x) == ring], [x for x in targets if ring_of(x) == ring])
        r.numbers.update({f"{ring}_{key}": value for key, value in mine.items()})
    first = c.any_leg(RING_LEGS[0])
    if first is not None:
        r.numbers["char_height_pt"] = first.height * first.p_from if first.height is not None and first.p_from is not None else 0
        if first.stage is not None:
            r.numbers["stage_width"] = first.stage["width"]
            r.numbers["stage_height"] = first.stage["height"]
    short = [f"{leg.name} has {len(leg.choices)}" for leg in legs if len(leg.choices) != NAMED_CHOICES]
    ruled = r.numbers[f"{RING_RULED}_choices"]
    if short or ruled != NAMED_CHOICES:
        told = "; ".join(short) if short else f"the two legs have {ruled} choice lines with ring={RING_RULED}"
        r.lack("choices", f"{told}, not {NAMED_CHOICES}")
    # A tap in a leg of the rings, by a choice made with the taps on or by a `tap` line among its lines or naming it,
    # means its choices were not made as the rule says.
    tapped = [x for x in choices if number(x.get("taps", "0")) != 0]
    among = [x for leg in legs for x in leg.taps_among] + [x for x in c.taps if x.get("leg") in RING_LEGS]
    if tapped or among:
        r.lack("taps", "a choice of a leg of the rings was made with the taps on, or a tap line stands in it or names it")
    # The leg of named tiles with the taps kept is given beside, in no rule, and its absence is no part missing.
    with_taps = c.any_leg("named-taps")
    if with_taps is not None and with_taps.choices:
        mine = ring_numbers(with_taps.choices, with_taps.targets)
        r.numbers.update({f"named_taps_{key}": value for key, value in mine.items()})
    # Round 5b's two legs of named tiles, each worked out as round 5b's statement 13 worked them out.
    b = beside_b(b, c)
    if b is not None:
        for name in ("owner-named", "owner-named-12"):
            leg = b.any_leg(name)
            if leg is not None and leg.choices:
                r.numbers.update(named_numbers(leg))
        r.notes.append(b_sentence(b))
    if not r.missing:
        n = r.numbers
        heavy = f"{RING_RULED}_"
        r.holds = (
            n[heavy + "choices"] == NAMED_CHOICES
            and n[heavy + "right"] * 10 >= RIGHT_IN_10 * n[heavy + "choices"]
            and n[heavy + "median_ms"] < NAMED_MEDIAN_UNDER
        )
    return r


def statement_14(b: Session) -> Reckoning:
    r = Reckoning(14)
    kept = b.answers.get("family_rest_ms")
    r.numbers["rest_kept"] = FAMILY_REST_MS if kept is None else kept
    leg = b.leg("owner-family")
    if leg is None:
        r.lack("owner-family", "the leg is not in the session, or has no frame from 1000 ms on, or every run of it was cut short")
    else:
        fingers = [x for x in leg.selects if x.get("what") == "tile" and x.get("by") in ("down", "move")]
        touches = [x for x in leg.families if x.get("by") == "touch"]
        r.numbers["rest_presses"] = sum(1 for x in leg.sets if x.get("name") == "family_rest_ms")
        r.numbers["select_moves"] = sum(1 for x in leg.selects if x.get("by") == "move")
        r.numbers["finger_selects"] = len(fingers)
        r.numbers["touch_families"] = len(touches)
        r.numbers["touch_share"] = share(len(touches), len(fingers))
        if r.numbers["select_moves"] == 0:
            r.lack("slide", "no select line with by=move in the leg: the finger never slid")
        if not touches:
            r.lack("touch-family", "no family line with by=touch in the leg: no family was lit by the finger")
    late = answer_part(b, r, "rest_not_late")
    slid = answer_part(b, r, "slide_lit_nothing")
    if kept is not None and kept != FAMILY_REST_MS:
        r.notes.append(
            f"The wait kept at the end of the leg was {b.answers_written['family_rest_ms']} ms: file 08 section 4.16's"
            " family_rest_ms is to become the value kept, the fallback that section 7 names."
        )
    if not r.missing:
        r.holds = late == 1 and slid == 1
    return r


def lightings(lines: list[dict[str, str]]) -> list[dict[str, Decimal | None]]:
    """The `family` lines of a leg as numbers: `arrive_ms` None where it is `none`. A line whose `lit_at`,
    `build_ms` or `words` is no number, or whose `arrive_ms` is neither a number nor `none`, is left out."""
    out = []
    for line in lines:
        values = numbers_of(line, ("lit_at", "build_ms", "words"))
        arrive = line.get("arrive_ms", "")
        if values is None or (arrive != "none" and number(arrive) is None):
            continue
        out.append({**values, "arrive_ms": None if arrive == "none" else number(arrive)})
    return out


def in_arrival(f: dict[str, Decimal], light: dict[str, Decimal | None]) -> bool:
    """Whether a frame is of a lighting's arrival: its `at` over `lit_at` and at most `lit_at` plus `arrive_ms`, on the
    decimals as written. A lighting that never arrived has none."""
    if light["arrive_ms"] is None:
        return False
    return f["at"] > light["lit_at"] and (f["at"] - (light["lit_at"] + light["arrive_ms"])).quantize(PLACES) <= 0


def arrival_lost(leg: Leg, light: dict[str, Decimal | None]) -> int:
    """The frames of a lighting's arrival that are lost: every frame of the leg in its arrival with `ms` over 20."""
    return sum(1 for f in leg.frames if in_arrival(f, light) and f["ms"] > LOST_OVER)


def written(value: Decimal) -> str:
    """A number for a sentence as the log writes it, without a needless `.0`."""
    if value == value.to_integral_value():
        return str(int(value))
    return format(value.normalize(), "f")


def long_numbers(r: Reckoning, leg: Leg) -> None:
    """Statement 15's figures of `family-long`, beside the rule: its lightings, its longest arrival, and its frames
    within the arrivals and outside them (the frame in which a lighting was built among those outside), each frame
    counted once, with the count of each kind over 20 ms."""
    lit = lightings(leg.families)
    r.numbers["long_lightings"] = len(lit)
    r.numbers["long_arrive_max_ms"] = max((x["arrive_ms"] for x in lit if x["arrive_ms"] is not None), default=0)
    inside = [f for f in leg.frames if any(in_arrival(f, light) for light in lit)]
    outside = [f for f in leg.frames if not any(in_arrival(f, light) for light in lit)]
    r.numbers["long_frames_in"] = len(inside)
    r.numbers["long_over_20_in"] = sum(1 for f in inside if f["ms"] > LOST_OVER)
    r.numbers["long_frames_out"] = len(outside)
    r.numbers["long_over_20_out"] = sum(1 for f in outside if f["ms"] > LOST_OVER)


def b_lost(r: Reckoning, b: Session) -> None:
    """Round 5b's lost frames within the arrivals of its own `family-near` and `family-far`, beside 5c's rule: their
    count, and a sentence for each (or one that says there were none) in the order of the legs and of the lines."""
    legs = [b.read(name) for name in ("family-near", "family-far")]
    if any(leg is None for leg in legs):
        return
    told = []
    for leg in legs:
        lost = []
        for k, light in enumerate(lightings(leg.families), 1):
            for place, f in enumerate(leg.frames):
                if in_arrival(f, light) and f["ms"] > LOST_OVER:
                    lost.append((place, k, f, light))
        for _, k, f, light in sorted(lost, key=lambda x: (x[0], x[1])):
            told.append(
                f"Round 5b's session {b.stamp} had a frame over 20 ms within an arrival: {leg.name} at {written(f['at'])}"
                f" ms, {written(f['ms'])} ms long, {written(f['at'] - light['lit_at'])} ms into lighting {k}."
            )
    r.numbers["b_lost_frames"] = len(told)
    r.notes += told or [f"Round 5b's session {b.stamp} had no frame over 20 ms within its arrivals."]


#: Statement 15's note, whatever sessions are given: round 5b's run failed, and its result is kept out of git.
ROUND_5B_FAILED = (
    "Round 5b's run of this statement failed on one frame of 34 ms, 84 ms into the second lighting of family-far"
    " (session 2026-12-20T20-52-55Z, commit 7c92f6e); that run's result is not in git."
)


def statement_15(c: Session, b: Session | None) -> Reckoning:
    """Round 5c's, on round 5b's rule. The lightings read every frame of their legs, those of the first second among
    them, so a family leg is taken by `Session.read`: the last that is present and not cut short, or where none of its
    name is present, the last not cut short, whose frames are all of its first second. `family-max`, `family-long` and
    round 5b's own lost frames stand beside the rule."""
    r = Reckoning(15)
    r.notes.append(ROUND_5B_FAILED)
    b = beside_b(b, c)
    legs = []
    for name in ("family-near", "family-far"):
        leg = c.read(name)
        if leg is None:
            r.lack(name, "the leg is not in the session, or every run of it was cut short")
        else:
            legs.append(leg)
    lit = [(leg, light) for leg in legs for light in lightings(leg.families)]
    short = [leg.name for leg in legs if len(lightings(leg.families)) != LIGHTINGS_A_LEG]
    if short:
        r.lack("lightings", f"the leg {', '.join(short)} has not {LIGHTINGS_A_LEG} family lines")
    arrivals = [light["arrive_ms"] for _, light in lit if light["arrive_ms"] is not None]
    r.numbers["lightings"] = len(lit)
    if lit:
        r.numbers["words_min"] = min(light["words"] for _, light in lit)
    r.numbers["arrive_max_ms"] = max(arrivals, default=0)
    if lit:
        r.numbers["build_max_ms"] = max(light["build_ms"] for _, light in lit)
    r.numbers["never_arrived"] = sum(1 for _, light in lit if light["arrive_ms"] is None)
    r.numbers["lost_frames"] = sum(arrival_lost(leg, light) for leg, light in lit)
    # The largest family, the long leg and round 5b's lost frames are given beside, in no rule, and the absence of
    # any of them is no part missing.
    largest = c.read("family-max")
    if largest is not None:
        most = lightings(largest.families)
        r.numbers["max_lightings"] = len(most)
        r.numbers["max_arrive_max_ms"] = max((x["arrive_ms"] for x in most if x["arrive_ms"] is not None), default=0)
        r.numbers["max_build_max_ms"] = max((x["build_ms"] for x in most), default=0)
    long = c.read("family-long")
    if long is not None:
        long_numbers(r, long)
    if b is not None:
        b_lost(r, b)
        r.notes.append(b_sentence(b))
    if not r.missing:
        n = r.numbers
        r.holds = (
            n["lightings"] == 2 * LIGHTINGS_A_LEG
            and n["words_min"] >= WORDS_LEAST
            and n["arrive_max_ms"] <= ARRIVE_MOST
            and n["never_arrived"] == 0
            and n["lost_frames"] == 0
        )
    return r


def statement_16(session: Session) -> Reckoning:
    r = Reckoning(16)
    leg = session.leg("owner-marks")
    if leg is None:
        r.lack("owner-marks", "the leg is not in the session, or has no frame from 1000 ms on")
    else:
        r.numbers["mk_on_max"] = max(f["mk_on"] for f in leg.frames)
        r.numbers["mk_mid_max"] = max(f["mk_mid"] for f in leg.frames)
    marks_clear = answer_part(session, r, "marks_clear")
    r.notes.append("The marks are the designer's stand-in pictures, and not the program's own.")
    if not r.missing:
        r.holds = marks_clear == 1
    return r


def made_taps(leg: Leg | None) -> list[tuple[dict[str, str], Decimal]]:
    """The leg's `tap` lines with `made=1` and a number for `rx`, each with its `rx`, in the order of the file."""
    if leg is None:
        return []
    out = []
    for tap in leg.taps:
        rx = number(tap.get("rx", ""))
        if tap.get("made") == "1" and rx is not None:
            out.append((tap, rx))
    return out


def presses_of(leg: Leg | None) -> list[Decimal]:
    """The `at` of the leg's `press` lines, in the order of the file."""
    return [] if leg is None else numbers_in(leg.presses, "at")


def press_of(rx: Decimal, presses: list[Decimal]) -> int | None:
    """A tap's press: the place of the first `press` line of the leg whose `at` is after the tap's `rx` and at most
    1,500 ms after it, or None."""
    return next((k for k, at in enumerate(presses) if rx < at and at - rx <= PRESS_WITHIN), None)


def matching(taps: list[tuple[dict[str, str], Decimal]], presses: list[Decimal]) -> tuple[list[int | None], int]:
    """Each tap's press, and the count of strays: the presses that are the press of no tap given."""
    pressed = [press_of(rx, presses) for _, rx in taps]
    taken = {k for k in pressed if k is not None}
    return pressed, sum(1 for k in range(len(presses)) if k not in taken)


def dec(value: object) -> Decimal | None:
    """A value of `pad.jsonl` as a number, or None where it is none."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return Decimal(value)
    return value if isinstance(value, Decimal) else None


class Pad:
    """What statement 18 reads of a session's `pad.jsonl`: its one `device` line, for the trackpad's size in
    millimetres, and its `touch`, `click`, `pressure` and `tap` lines whose `tag` is the leg's, by their `t`."""

    def __init__(self, width_mm: Decimal, height_mm: Decimal, lines: list[dict]) -> None:
        self.width_mm = width_mm
        self.height_mm = height_mm
        timed = [(dec(x.get("t")), x) for x in lines]
        timed = sorted(((t, x) for t, x in timed if t is not None), key=lambda e: e[0])
        self.clicks = [t for t, x in timed if x["kind"] == "click"]
        self.pressures = [t for t, x in timed if x["kind"] == "pressure"]
        #: Each touch's lines, by its `stroke`: the time and the place, as fractions of the trackpad.
        self.strokes: dict[object, list[tuple[Decimal, Decimal, Decimal]]] = {}
        for t, x in timed:
            px, py = dec(x.get("x")), dec(x.get("y"))
            if x["kind"] == "touch" and px is not None and py is not None:
                self.strokes.setdefault(x.get("stroke"), []).append((t, px, py))

    @classmethod
    def read(cls, folder: Path | None, tag: str) -> Pad | None:
        """The file of the folder, or None where there is none or it has no `device` line with the trackpad's size."""
        if folder is None:
            return None
        device = None
        lines = []
        try:
            with (folder / "pad.jsonl").open(encoding="utf-8") as file:
                for raw in file:
                    # Only the device line and the lines of the leg are parsed: the file holds every event of the start.
                    if '"device"' not in raw and f'"{tag}"' not in raw:
                        continue
                    try:
                        x = json.loads(raw, parse_float=Decimal)
                    except ValueError:
                        continue
                    if not isinstance(x, dict):
                        continue
                    if x.get("kind") == "device" and device is None:
                        device = x
                    elif x.get("kind") in PAD_KINDS and x.get("tag") == tag:
                        lines.append(x)
        except OSError:
            return None
        if device is None:
            return None
        width, height = dec(device.get("width_mm")), dec(device.get("height_mm"))
        if width is None or height is None:
            return None
        return cls(width, height, lines)

    def movement(self, low: Decimal, high: Decimal) -> Decimal | None:
        """The greatest distance, in millimetres, that a touch moved in the window from `low` to `high`: from its place
        as the window begins (where its last line before the window put it, or, where it has none, its first line
        within the window) to where any of its lines within the window puts it. None where no touch has a line in it."""
        most = None
        for points in self.strokes.values():
            within = [p for p in points if low <= p[0] <= high]
            if not within:
                continue
            before = [p for p in points if p[0] < low]
            _, x0, y0 = before[-1] if before else within[0]
            for _, x, y in within:
                d = (((x - x0) * self.width_mm) ** 2 + ((y - y0) * self.height_mm) ** 2).sqrt()
                most = d if most is None or d > most else most
        return most

    @staticmethod
    def within(times: list[Decimal], windows: list[tuple[Decimal, Decimal]]) -> int:
        """The count of the lines whose time falls in any of the windows, each line counted once."""
        return sum(1 for t in times if any(low <= t <= high for low, high in windows))


#: Statement 18's note, whatever sessions are given and whatever the verdict: round 5c's felt half failed, and the
#: rewording of round 5d (the plan's L3, way (c)) keeps that in the statement's words, here and in the numbers.
FELT_HALF_FAILED = (
    "Round 5c's trial of whether a tap made with the pad held is felt through a finger at rest matched 3 of 6 taps where 5"
    " were asked, and failed (session 2026-12-21T11-58-18Z, commit 10816db); the design does not rest on it."
)


def statement_18(c: Session) -> Reckoning:
    """Round 5c's, as round 5d rewords it: a tap made with the pad held moves no touch it is made under. The leg
    `taps-held` is taken by its `leg` line alone (the last not cut short); its first six taps made with the pad held and
    a touch down from `session.log`, and the windows round each from `pad.jsonl`. The felt half, which failed in 5c, is
    no part of the rule: its presses, strays and the answer `felt_held` stand beside it whatever the verdict."""
    r = Reckoning(18)
    r.notes.append(FELT_HALF_FAILED)
    leg = c.any_leg(HELD_LEG)
    made = made_taps(leg)
    presses = presses_of(leg)
    pressed, strays = matching(made, presses)
    six = [(tap, rx, k) for (tap, rx), k in zip(made, pressed) if tap.get("held") == "1" and (number(tap.get("touches", "")) or 0) >= 1][:SIX]
    if leg is None:
        r.lack(HELD_LEG, "the leg is not in the session, or every run of it was cut short")
    else:
        r.numbers["taps"] = len(six)
        r.numbers["matched"] = sum(1 for _, _, k in six if k is not None)
        r.numbers["strays"] = strays
        if len(six) < SIX:
            r.lack("taps", f"{len(six)} tap lines of the leg made with the pad held and a touch down, not {SIX}")
    # The answer is beside the rule, and no part it needs: 0 where a session by hand has none, as `felt_free` is.
    if "felt_held" in c.answers:
        r.numbers["felt_held"] = c.answers["felt_held"]
    elif not c.scripted:
        r.numbers["felt_held"] = 0
    # The free stretch, beside the rule: its taps made, the presses that match them, and its strays.
    free = c.any_leg(FREE_LEG)
    free_made = made_taps(free)
    free_pressed, free_strays = matching(free_made, presses_of(free))
    r.numbers["free_taps"] = len(free_made)
    r.numbers["free_matched"] = sum(1 for k in free_pressed if k is not None)
    r.numbers["free_strays"] = free_strays
    if "felt_free" in c.answers:
        r.numbers["felt_free"] = c.answers["felt_free"]
    elif not c.scripted:
        r.numbers["felt_free"] = 0
    waits = [presses[k] - rx for _, rx, k in six if k is not None]
    r.numbers["match_median_ms"] = median_or_0(waits)
    r.numbers["match_max_ms"] = max(waits, default=0)
    calls = numbers_in([x for one in (leg, free) if one is not None for x in one.taps], "call_us")
    r.numbers["call_us_max"] = max(calls, default=0)
    pad = Pad.read(c.folder, HELD_LEG)
    if pad is None:
        r.lack("pad.jsonl", NO_PAD)
    else:
        after = [(rx + AFTER[0], rx + AFTER[1]) for _, rx, _ in six]
        before = [(rx + BEFORE[0], rx + BEFORE[1]) for _, rx, _ in six]
        moved_after = [pad.movement(low, high) for low, high in after]
        moved_before = [pad.movement(low, high) for low, high in before]
        r.numbers["clicks_near"] = Pad.within(pad.clicks, after)
        r.numbers["moved_after"] = sum(1 for d in moved_after if d is not None and d > MOVED_OVER_MM)
        r.numbers["moved_before"] = sum(1 for d in moved_before if d is not None and d > MOVED_OVER_MM)
        r.numbers["move_after_max_mm"] = max((d for d in moved_after if d is not None), default=0)
        r.numbers["move_before_max_mm"] = max((d for d in moved_before if d is not None), default=0)
        r.numbers["pressure_after"] = Pad.within(pad.pressures, after)
        r.numbers["pressure_before"] = Pad.within(pad.pressures, before)
    if not r.missing:
        n = r.numbers
        r.holds = n["clicks_near"] == 0 and n["moved_after"] <= n["moved_before"] + 1
    return r


def half_seconds(leg: Leg) -> dict[str, Decimal]:
    """The seconds of each half of `free` with the pad held, from its `show` lines: `mid` from the `at` of the first
    `show` line of `mid` to that of the first of `full`, `full` from there to the `at` of the leg's last `frame` line,
    each 0 where a line it needs is not there."""
    shown = {}
    for line in leg.shows:
        at = number(line.get("at", ""))
        if line.get("sheet") in SHEETS_D and at is not None:
            shown.setdefault(line["sheet"], at)
    mid, full = shown.get("mid"), shown.get("full")
    last = leg.frames[-1]["at"] if leg.frames else None
    return {
        "mid": (full - mid) / 1000 if mid is not None and full is not None else Decimal(0),
        "full": (last - full) / 1000 if full is not None and last is not None else Decimal(0),
    }


def passings_back(passes: list[dict[str, str]]) -> int:
    """The `pass` lines whose `tile` is the `from` of the `pass` line before them in the leg, where that line asked for a
    tap (its `seq` a number) and their `touch_at` is at most 100 ms after its `touch_at`."""
    count = 0
    for before, now in itertools.pairwise(passes):
        then, at = number(before.get("touch_at", "")), number(now.get("touch_at", ""))
        if (
            now.get("tile") == before.get("from")
            and number(before.get("seq", "")) is not None
            and then is not None
            and at is not None
            and 0 <= at - then <= BACK_WITHIN
        ):
            count += 1
    return count


def statement_19(d: Session) -> Reckoning:
    """Round 5d's: the taps as kept (form 3 at 60 ms, no stops) are wanted and come in time, on both sheets of `free`.
    The leg is taken by its `leg` line alone (the last not cut short); a `tap` line is of the sheet of the `pass` line
    that names its `seq`. A call too slow anywhere in the session (a `taps-off why=slow` line), or a yes to `tap_late` or
    `tap_too_many`, fails it first, with or without the leg and the other parts; where the leg is not there, its numbers
    are then `taps_off_slow` and the four answers the session holds. A scripted run is named only for a `free` it lacks
    (`SCRIPTED_SPARED_19`)."""
    r = Reckoning(19)
    leg = d.any_leg(FREE_USE)
    slow = any(x.get("why") == "slow" for x in d.taps_off)
    said_yes = any(d.answers.get(name) == 1 for name in TAP_ANSWERS)
    if leg is None:
        r.lack(FREE_USE, "the leg is not in the session, or every standing of it was cut short")
    else:
        off = [x for x in leg.forms if any(number(x.get(name, "")) != value for name, value in TAPS_KEPT)]
        if off:
            r.lack("taps", "a taps line of the leg says another form, gap_ms or stops than form=3 gap_ms=60 stops=0")
        sheets = {x.get("sheet") for x in leg.passes}
        if not set(SHEETS_D) <= sheets:
            stand = ", ".join(sorted(s for s in sheets if s)) or "no sheet"
            r.lack("sheets", f"the leg's pass lines stand on {stand}, not on both mid and full")
        made = [x for x in leg.taps if x.get("cause") == "tile" and x.get("made") == "1"]
        seconds = half_seconds(leg)
        tapped: dict[str, int] = {}
        gaps: dict[str, int] = {}
        for sheet in SHEETS_D:
            mine = [x for x in leg.passes if x.get("sheet") == sheet]
            seqs = {x.get("seq") for x in mine if number(x.get("seq", "")) is not None}
            tapped[sheet] = sum(1 for x in made if x.get("seq") in seqs)
            r.numbers[f"{sheet}_secs"] = seconds[sheet]
            r.numbers[f"{sheet}_passes"] = len(mine)
            r.numbers[f"{sheet}_taps"] = tapped[sheet]
            for why in PASS_WHYS:
                r.numbers[f"{sheet}_why_{why}"] = sum(1 for x in mine if x.get("why") == why)
            gaps[sheet] = r.numbers[f"{sheet}_why_gap"]
        short = [f"{sheet} has {tapped[sheet]}" for sheet in SHEETS_D if tapped[sheet] < KEPT_TAPS_LEAST]
        if short:
            r.lack("kept-taps", f"{'; '.join(short)} taps made of cause tile, not {KEPT_TAPS_LEAST}")
        slowish = [sheet for sheet in SHEETS_D if gaps[sheet] < 1]
        if slowish:
            r.lack("kept-fast", f"no pass line with why=gap on {' or '.join(slowish)}")
        # Beside the rule: how late the taps came and the calls took, the passings back, the frames over 20 ms with a
        # tap asked for in them and without, and the owner's W.
        late = numbers_in(leg.taps, "late_ms")
        r.numbers["late_median_ms"] = median_or_0(late)
        r.numbers["late_max_ms"] = max(late, default=0)
        r.numbers["call_us_max"] = max(numbers_in(leg.taps, "call_us"), default=0)
        r.numbers["passings_back"] = passings_back(leg.passes)
        with_taps = [f for f in leg.frames if f["taps"] >= 1]
        without = [f for f in leg.frames if f["taps"] < 1]
        r.numbers["over_20_share_taps"] = share(sum(1 for f in with_taps if f["ms"] > LOST_OVER), len(with_taps))
        r.numbers["over_20_share_free"] = share(sum(1 for f in without if f["ms"] > LOST_OVER), len(without))
        r.numbers["wrong_lines"] = len(leg.wrongs)
    r.numbers["taps_off_slow"] = 1 if slow else 0
    for name in FREE_ANSWERS:
        if name in d.answers:
            r.numbers[name] = d.answers[name]
    for name in TAP_ANSWERS:
        if name not in d.answers:
            r.lack(name, "the owner's answer is not in the session")
    if slow or said_yes:
        # A tap came late, too often, or a call was too slow: it fails first, whatever else is lacking.
        r.missing = []
        r.holds = False
    elif leg is None:
        # No result, and with no leg no number of it.
        r.numbers = {}
    elif not r.missing:
        r.holds = all(d.answers[name] == 0 for name in TAP_ANSWERS)
    if d.scripted:
        r.missing = [(part, reason) for part, reason in r.missing if part not in SCRIPTED_SPARED_19]
    return r


def slip_tile(click: dict[str, str], passes: list[dict[str, str]], leg: str) -> str | None:
    """What the candidate `slip` gives for a click, from its `click` line with `edge=down` (empty where there is none) and
    the `pass` lines of its standing of the leg `leg` (harness/F.6/SESSION.md, "The candidate `slip`"). None where it
    gives no tile: no line, a click that is no press, or a line that stands on no tile and gives `at_press` none. Else the
    tile at the press, `X`, unless the line came onto it (`since_ms` before the press, under `SLIP_WITHIN`) by a move from
    a tile it had stood on `SLIP_STOOD` ms or more (`stood` of the `pass` line of that change), which is then the tile."""
    if not click or click.get("how") not in PRESS_HOWS:
        return None
    at_press = click.get("at_press")
    since = number(click.get("since_ms", ""))
    down = number(click.get("down_at", ""))
    if since is None or since >= SLIP_WITHIN or down is None:
        return at_press
    changed = down - since
    found = None
    for x in passes:
        touch_at = number(x.get("touch_at", ""))
        if x.get("leg") == leg and x.get("tile") == at_press and touch_at is not None and abs(touch_at - changed) <= SLIP_SAME:
            found = x
    if found is None or found.get("by") != "move" or found.get("from", "none") == "none":
        return at_press
    stood = number(found.get("stood", ""))
    return at_press if stood is None or stood < SLIP_STOOD else found["from"]


class Chosen:
    """A choice of a leg of round 5d, with what the reckoning reads beside its `choice` line: the `click` lines with
    `edge=down` and `edge=up` whose `n` is its `click_n`, and the `lift` line whose `after_click` is that number, each
    looked for among the lines of the leg the choice stands in (an empty down where its line is not there)."""

    def __init__(self, leg: Leg, line: dict[str, str]) -> None:
        self.leg = leg
        self.line = line
        self.target = line.get("target")
        n = line.get("click_n")
        self.down = leg.click(n, "down") or {}
        self.up = leg.click(n, "up")
        self.lift = leg.lift_after(n)

    @property
    def right(self) -> bool:
        return self.line.get("right") == "1"

    @property
    def why(self) -> str | None:
        return self.down.get("why")

    @property
    def timed(self) -> bool:
        """Not made with two fingers down: a choice whose click picked nothing for another reason is timed."""
        return self.why != NOT_TIMED

    def candidate(self, name: str) -> str | None:
        """What a candidate gives: `at_release` from the up's line (None where the up never came), `slip` from the down's
        line and the leg's `pass` lines, each other from the down's."""
        if name == "at_release":
            return None if self.up is None else self.up.get("at_release")
        if name == "slip":
            return slip_tile(self.down, self.leg.passes, self.leg.name)
        return self.down.get(name)

    def hits(self, tile: str | None) -> bool:
        """Whether a tile is the target: a candidate that gives no tile (`none`) is not right."""
        return tile is not None and tile != "none" and tile == self.target


def chosen_numbers(chosen: list[Chosen]) -> dict[str, Decimal | int]:
    """The choices, those right, those timed, and the median `time_ms` of those timed (0 where there is none)."""
    timed = [x.line for x in chosen if x.timed]
    return {
        "choices": len(chosen),
        "right": sum(1 for x in chosen if x.right),
        "timed": len(timed),
        "median_ms": median_or_0(numbers_in(timed, "time_ms")),
    }


def beside_numbers(chosen: list[Chosen], base: str) -> dict[str, Decimal | int]:
    """The figures of choices beside statement 21's rule: `<base>_choices`, `<base>_right` and `<base>_median_ms`."""
    found = chosen_numbers(chosen)
    return {f"{base}_{key}": found[key] for key in ("choices", "right", "median_ms")}


#: Statement 21's note, first, whatever sessions are given and whatever the verdict: round 5d's half on the count of right
#: choices failed in the owner's sitting, and the statement's rewording keeps that in its words, here and in the numbers.
CLICK_HALF_FAILED = (
    "Round 5d asked as well that at least 57 of the sixty choices pick the named tile, and 54 did: that half failed"
    " (session 2026-12-22T19-36-44Z, commit d4022b4), and the design was changed on it (file 08 section 4.8)."
)


def statement_21(d: Session, c: Session | None) -> Reckoning:
    """Round 5d's: a click made for a named tile comes in under 3 s at the median, right or wrong, at the smallest size at
    which a touch selects a tile. Each of the legs `click-mid-1`, `click-mid-2` and `click-full` is taken by its `leg`
    line alone (the last not cut short); where one is lacking, it is named alone and nothing more is reckoned. The times
    of the sixty choices hold the rule; their right choices, every candidate, the
    lift after each choice read from the `lift` lines, the choices that picked nothing by their `why`, the legs
    `click-tempt`, `click-12`, `click-48` and `marks`, the answers on the marks, the clicks of each kind and, where a
    session of round 5c is given, its heavier ring's choices by lift stand beside it. The rule holds where the median of the timed choices is under
    `CLICK_MEDIAN_UNDER` and at least one is timed; `right` is a number that no rule holds. A scripted run is not held to
    the twenty choices of a leg."""
    r = Reckoning(21)
    r.notes.append(CLICK_HALF_FAILED)
    legs = {}
    for name in CLICK_LEGS:
        leg = d.any_leg(name)
        if leg is None:
            r.lack(name, "the leg is not in the session, or every standing of it was cut short")
            return r
        legs[name] = leg
    by_leg = {name: [Chosen(leg, line) for line in leg.choices] for name, leg in legs.items()}
    chosen = [x for name in CLICK_LEGS for x in by_leg[name]]
    short = [f"{name} has {len(by_leg[name])}" for name in CLICK_LEGS if len(by_leg[name]) != CLICK_CHOICES]
    if short:
        r.lack("choices", f"{'; '.join(short)} choice lines, not {CLICK_CHOICES}")
    if any(number(x.line.get("taps", "")) != CHOICE_TAPS for x in chosen):
        r.lack("taps", "a choice of the three legs has a taps other than 3: it was not made with the taps as kept")
    if any(x.down.get("rule") != RULE_IN_FORCE for x in chosen):
        r.lack("rule", f"the click of a choice of the three legs names a rule other than {RULE_IN_FORCE}, or is not in its leg")
    r.numbers.update(chosen_numbers(chosen))
    for name in CLICK_LEGS:
        base = name.replace("-", "_")
        r.numbers.update({f"{base}_{key}": value for key, value in chosen_numbers(by_leg[name]).items()})
    # Beside the rule: each candidate on the same sixty choices, the clicks of a tap and those with no up.
    for name in CANDIDATES:
        r.numbers[f"cand_{name}"] = sum(1 for x in chosen if x.hits(x.candidate(name)))
    r.numbers["choices_tap"] = sum(1 for x in chosen if x.down.get("how") == "tap")
    r.numbers["choices_no_up"] = sum(1 for x in chosen if x.up is None)
    # The choices on which the take-back from the press would have picked otherwise, and which of the two was right.
    differs = [x for x in chosen if x.line.get("back_differs") == "1"]
    r.numbers["back_differs"] = len(differs)
    r.numbers["back_differs_press_right"] = sum(1 for x in differs if x.hits(x.down.get("at_press")))
    r.numbers["back_differs_back_right"] = sum(1 for x in differs if x.hits(x.down.get("back300")))
    # The lift after each choice, from the `lift` line that names its click, whenever it came.
    lifted = [x for x in chosen if x.lift is not None]
    r.numbers["lifted"] = len(lifted)
    r.numbers["lifted_right"] = sum(1 for x in lifted if x.hits(x.lift.get("left")))
    for why in PICKED_NOTHING:
        r.numbers[f"nothing_{why}"] = sum(1 for x in chosen if x.why == why)
    lines = [x.line for x in chosen]
    r.numbers["look_median_ms"] = median_or_0(differences(lines, "first_at", "shown_at"))
    r.numbers["look_none"] = sum(1 for line in lines if line.get("first_at") == "none")
    r.numbers["press_median_ms"] = median_or_0(numbers_in(lines, "time_ms"))
    # The legs beside it, each where it is there: the tempting leg by its kinds, and the marks by theirs.
    for name in CLICK_BESIDE:
        leg = d.any_leg(name)
        if leg is None:
            continue
        mine = [Chosen(leg, line) for line in leg.choices]
        r.numbers.update(beside_numbers(mine, name.replace("-", "_")))
        if name == TEMPT:
            for kind in TEMPT_KINDS:
                r.numbers.update(beside_numbers([x for x in mine if x.line.get("tempt") == kind], f"tempt_{kind}"))
    marks = d.any_leg(MARKS)
    if marks is not None:
        mine = [Chosen(marks, line) for line in marks.choices]
        for kind in MARK_KINDS:
            r.numbers.update(beside_numbers([x for x in mine if x.line.get("mark") == kind], f"marks_{kind}"))
            values = numbers_in([x for x in marks.targets if x.get("mark") == kind], "value")
            r.numbers[f"marks_{kind}_value_median"] = median_or_0(values)
    for name in MARK_ANSWERS:
        if name in d.answers:
            r.numbers[name] = d.answers[name]
    # What the rule the owner adopted would have picked, on every named choice made by a press, and on `free`'s presses.
    named_legs = [leg for leg in (d.any_leg(name) for name in (MARKS, *CLICK_LEGS, *CLICK_BESIDE)) if leg is not None]
    pressed = [x for leg in named_legs for x in (Chosen(leg, line) for line in leg.choices) if x.down.get("how") in PRESS_HOWS]
    r.numbers["slip_press_choices"] = len(pressed)
    r.numbers["slip_press_right"] = sum(1 for x in pressed if x.hits(x.candidate("slip")))
    free = d.any_leg(FREE_USE)
    if free is not None:
        presses = [x for x in free.clicks if x.get("edge") == "down" and x.get("how") in PRESS_HOWS and x.get("why") == "none"]
        r.numbers["slip_free_changed"] = sum(1 for x in presses if slip_tile(x, free.passes, free.name) != x.get("picked"))
    # Every click down of round 5d's legs, by its kind.
    downs = [x for x in d.clicks if x.get("edge") == "down" and x.get("leg", "none") != "none"]
    for how in CLICK_HOWS:
        r.numbers[f"clicks_{how}"] = sum(1 for x in downs if x.get("how") == how)
    if c is not None:
        by_lift = statement_13(c, None).numbers
        for key in ("choices", "right", "median_ms"):
            r.numbers[f"c_heavy_{key}"] = by_lift[f"{RING_RULED}_{key}"]
        r.notes.append(f"Round 5c's figures beside it come from {c.stamp} on {c.commit}.")
    if d.scripted:
        r.missing = [(part, reason) for part, reason in r.missing if part not in SCRIPTED_SPARED_21]
    if not r.missing:
        n = r.numbers
        # With no choice timed there is no median, and the 0 that stands for it is not one under the bound.
        r.holds = n["timed"] > 0 and n["median_ms"] < CLICK_MEDIAN_UNDER
    return r


# ---------------------------------------------------------------- the command


def shown(value: float) -> str:
    return repr(value) if isinstance(value, float) else str(value)


class Refused(Exception):
    """Sessions that the reckoning does not take together, with the sentence that says why."""


class Given:
    """The sessions given, by round: `a` stands for round 5a, `b` for round 5b, `c` for round 5c, `d` for round 5d,
    `sleep` for the sleep part alone; a scripted run of `all` stands for 5a, 5b, 5c and 5d at once (one made before round
    5d has no legs of 5d, and its statements of 5d lack their legs), and one of `both` for 5a and 5b."""

    def __init__(self, sessions: list[Session]) -> None:
        # A session of round 6, free use after the test was finished, gives no result and fails nothing: each is left out
        # first, with a line that says so, so that nothing below sees it (the plan of round 6, section 3).
        kept: list[Session] = []
        for session in sessions:
            if session.round == "6":
                print(f"left out {session.stamp} (a session of round 6, free use after the test, which gives no result)")
            else:
                kept.append(session)
        sessions = kept
        by_round: dict[str, Session] = {}
        for session in sessions:
            if session.round not in ROUNDS:
                raise Refused(f"the session {session.stamp} names the round {session.round}, which is none of {', '.join(ROUNDS)}")
            if session.round in SCRIPTED_ROUNDS and not session.scripted:
                raise Refused(
                    f"the session {session.stamp} is of {SCRIPTED_ROUNDS[session.round]} and was not scripted: only a"
                    " scripted run is"
                )
            if session.scripted and len(sessions) > 1:
                raise Refused(f"the session {session.stamp} is scripted, and a scripted session is reckoned alone")
            if session.round in by_round:
                raise Refused(
                    f"the sessions {by_round[session.round].stamp} and {session.stamp} are both of round {session.round},"
                    " and the reckoning takes one session of each round"
                )
            by_round[session.round] = session
        every = by_round.get("all")
        whole = every or by_round.get("both")
        self.a = by_round.get("5a") or whole
        self.b = by_round.get("5b") or whole
        self.c = by_round.get("5c") or every
        self.d = by_round.get("5d") or every
        self.sleep = by_round.get("sleep")
        self.scripted = any(session.scripted for session in sessions)
        self.sessions = sessions

    def of(self, round_: str) -> Session | None:
        return {"5a": self.a, "5b": self.b, "5c": self.c, "5d": self.d}[round_]

    def lacking(self, statement: int) -> str | None:
        """The first round the statement draws on that was not given."""
        if statement == 4 and self.sleep is not None:
            return None
        return next((round_ for round_ in DRAWS_ON[statement] if self.of(round_) is None), None)

    def reckon(self, statement: int) -> Reckoning:
        a, b, c, d = self.a, self.b, self.c, self.d
        if statement == 4:
            return statement_4(self.sleep or a)
        return {
            1: lambda: statement_1(a, b),
            2: lambda: statement_2(a, b),
            3: lambda: statement_3(a),
            5: lambda: statement_5(a),
            9: lambda: statement_9(a, b),
            11: lambda: statement_11(a),
            12: lambda: statement_12(a),
            13: lambda: statement_13(c, b),
            14: lambda: statement_14(b),
            15: lambda: statement_15(c, b),
            16: lambda: statement_16(a),
            18: lambda: statement_18(c),
            19: lambda: statement_19(d),
            21: lambda: statement_21(d, c),
        }[statement]()

    def commit(self, statement: int) -> str:
        """The commit of the session of the last round the statement draws on, in the order of `DRAWS_ON` (5a, 5b,
        5c, 5d), but the sleep session's for statement 4 where one is given: 5b's for 1, 2, 9 and 14, 5a's for 3, 5, 11,
        12 and 16, 5c's for 13, 15 and 18, 5d's for 19 and 21."""
        if statement == 4 and self.sleep is not None:
            return self.sleep.commit
        return self.of(DRAWS_ON[statement][-1]).commit

    def two(self, statement: int) -> bool:
        """Whether the statement draws on two sessions: one of round 5a and another of round 5b."""
        return DRAWS_ON[statement] == ("5a", "5b") and self.a is not self.b

    def power(self, statement: int) -> str | None:
        """Where a session by hand that the statement draws on bars it, which: the round named in the reason."""
        for round_ in POWER_BARS.get(statement, ()):
            session = self.of(round_)
            if not session.scripted and not session.on_mains:
                return round_
        return None


def replaced(text: str | None) -> set[int]:
    """The statements named in `--replace`: numbers separated by commas, each with or without leading zeros."""
    if text is None:
        return set()
    named = set()
    for word in text.split(","):
        if not re.fullmatch(r"\d+", word.strip()) or int(word) not in STATEMENTS:
            raise Refused(f"--replace takes the numbers of statements with a result ({', '.join(map(str, STATEMENTS))}), not `{word}`")
        named.add(int(word))
    return named


def result_of(given: Given, r: Reckoning) -> dict:
    numbers = {k: plain(v) for k, v in r.numbers.items()}
    notes = list(r.notes)
    if given.two(r.statement):
        a, b = given.a, given.b
        notes.insert(
            0,
            f"Its parts come from two sessions: round 5a's of {a.stamp} on {a.commit} and round 5b's of {b.stamp} on"
            f" {b.commit}.",
        )
        numbers["sessions"] = 2
    result = {
        "unit": UNIT,
        "statement": r.statement,
        "verdict": "holds" if r.holds else "fails",
        "commit": given.commit(r.statement),
        "numbers": {k: v for k, v in numbers.items() if math.isfinite(v)},
    }
    if notes:
        result["note"] = " ".join(notes)
    return result


def write(path: Path, result: dict, named: bool) -> str:
    """Writes the result where no file is there, or where the statement is named and the file differs; says what it did."""
    name = f"s{result['statement']:03d}"
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if path.exists():
        try:
            same = json.loads(path.read_text(encoding="utf-8")) == json.loads(text)
        except (OSError, ValueError):
            same = False
        if same:
            return f"{name} unchanged {path} ({result['verdict']})"
        if not named:
            return f"{name} kept {path} (it differs from this reckoning; give --replace {name[1:]} to write it)"
    path.write_text(text, encoding="utf-8")
    return f"{name} {result['verdict']} {path}"


def for_the_lead(given: Given) -> list[str]:
    """The lines `read <name> <value>`, which no statement reads and no result holds."""
    lines = []
    asked = [given.b, given.a, given.sleep]
    for name in ("readable_kept", "marks_far_clear"):
        holder = next((s for s in asked if s is not None and name in s.answers_written), None)
        if holder is not None:
            lines.append(f"read {name} {holder.answers_written[name]}")
    gaps = [gap for session in given.sessions for gap in session.first_gaps]
    if gaps:
        lines.append(f"read first_gap_max_ms {shown(plain(max(gaps)))}")
    if given.b is not None:
        for name in LEGS_B:
            leg = given.b.leg(name)
            if leg is not None:
                lines.append(lag_line(leg))
    if given.c is not None:
        lines += for_the_lead_c(given.c, given.b)
    if given.d is not None:
        lines += for_the_lead_d(given.d, given.c)
    return lines


def lag_line(leg: Leg) -> str:
    """The largest `lag` among all the frame lines of a leg, 0 where none has the field."""
    lag = max((f["lag"] for f in leg.frames), default=Decimal(0))
    return f"read lag_max_ms_{leg.name.replace('-', '_')} {shown(plain(lag))}"


def for_the_lead_c(c: Session, b: Session | None) -> list[str]:
    """Round 5c's lines for the lead: the largest lag of each of its legs that is present, taken as its statements take
    it, after round 5b's (where the sessions of 5b and 5c are one, a scripted run of the three rounds, a name already
    printed is not printed again); its answers that no statement reads; the `taps-off` line's cause; the asks that no
    `tap` line answers, counted on the log as written, a lower bound, since the page's own set of asks not answered is
    not logged; the longest call; the stop taps made; the settings of the trackpad; and the length of the first call that
    made a tap, as the lines stand in the log, or `none` where no tap was made."""
    lines = []
    for name in LEGS_C:
        leg = c.read(name)
        if leg is not None and not (c is b and name in LEGS_B):
            lines.append(lag_line(leg))
    for name in ANSWERS_READ_C:
        if name in c.answers_written:
            lines.append(f"read {name} {c.answers_written[name]}")
    lines.append(f"read taps_off {c.taps_off[0].get('why', 'none') if c.taps_off else 'none'}")
    named = numbers_in(c.taps_written + c.asks_written, "seq")
    seqs = [int(v) for v in named if v == v.to_integral_value() and v >= 1]
    answered = {int(v) for v in numbers_in(c.taps_written, "seq") if v == v.to_integral_value()}
    lines.append(f"read taps_unanswered {sum(1 for k in range(1, max(seqs, default=0) + 1) if k not in answered)}")
    lines.append(f"read tap_call_us_max {shown(plain(max(numbers_in(c.taps, 'call_us'), default=Decimal(0))))}")
    lines.append(f"read stops_made {sum(1 for x in c.taps if x.get('cause') == 'stop' and x.get('made') == '1')}")
    if c.trackpad is not None:
        for key in TRACKPAD_KEYS:
            lines.append(f"read trackpad_{key} {c.trackpad.get(key, 'none')}")
    # The first call that made a tap, which never sets the breaker however long it takes (the lead's decision 13).
    first = next((x for x in c.taps if x.get("made") == "1"), None)
    first_us = number(first.get("call_us", "")) if first is not None else None
    lines.append(f"read tap_first_call_us {'none' if first_us is None else shown(plain(first_us))}")
    return lines


def for_the_lead_d(d: Session, c: Session | None) -> list[str]:
    """Round 5d's lines for the lead, after round 5c's: the largest lag of each of its legs that is present; the two
    settings of the trackpad it adds, each where the line has it; its answers, each where the session holds it, as
    given; the W lines; the clicks down of its legs by the rule in force; the lifts that acted; the presses on which the
    take-back would have picked otherwise; the lines of those two kinds on which the camera moved; the lifts that left
    another tile than their click picked; and the let-goes by their cause. Where the session of 5d is not the session of
    5c, its `taps-off` line's cause is printed after 5c's, since `read taps_off` reads every session given."""
    lines = []
    for name in LEGS_D:
        leg = d.read(name)
        if leg is not None:
            lines.append(lag_line(leg))
    if d.trackpad is not None:
        for key in TRACKPAD_KEYS_D:
            if key in d.trackpad:
                lines.append(f"read {key} {d.trackpad[key]}")
    for name in ANSWERS_READ_D:
        if name in d.answers_written:
            lines.append(f"read {name} {d.answers_written[name]}")
    lines.append(f"read wrong_keys {len(d.wrongs)}")
    downs = [x for x in d.clicks if x.get("edge") == "down" and x.get("leg", "none") != "none"]
    for rule in CLICK_RULES:
        lines.append(f"read click_rule_{rule} {sum(1 for x in downs if x.get('rule') == rule)}")
    lifts = [x for x in d.lifts if x.get("leg", "none") != "none"]
    acted = [x for x in lifts if x.get("acted") == "1"]
    lines.append(f"read lift_acted {len(acted)}")
    differs = [x for x in downs if x.get("back300", "none") != "none" and x.get("back300") != x.get("at_press")]
    lines.append(f"read press_back_differs {len(differs)}")
    lines.append(f"read cam_acted {sum(1 for x in acted + differs if x.get('cam') == '1')}")
    lines.append(f"read lift_parts_pick {lifts_parting(d)}")
    for cause, count in d.letgo.items():
        lines.append(f"read letgo_{cause} {count}")
    if d is not c:
        lines.append(f"read taps_off {d.taps_off[0].get('why', 'none') if d.taps_off else 'none'}")
    return lines


def lifts_parting(d: Session) -> int:
    """The `lift` lines of 5d's legs whose `after_click` names a click that picked a tile and whose `left` is another
    tile than it picked. The click is the last `click` line with that `n` and `edge=down` before the lift, as the lines
    stand in the log. A lift of `free` whose `after_click` names a click that stands before the leg's `show` line with
    `sheet=full`, while the lift stands after that line, is left out: the script cleared that click's pick at the change
    of sheet, so that no pick of it was left for the lift to part from (SESSION.md, section 8)."""
    count = 0
    picked: dict[str, str] = {}
    #: The clicks that stand before free's `show` line with `sheet=full`, once that line has come.
    before_change: set[str] = set()
    for keyword, line in d.clicks_and_lifts:
        if keyword == "show":
            before_change = set(picked)
        elif keyword == "click":
            if line.get("edge") == "down":
                picked[line.get("n", "")] = line.get("picked", "none")
        elif line.get("leg", "none") != "none":
            if line.get("leg") == "free" and line.get("after_click", "none") in before_change:
                continue
            tile = picked.get(line.get("after_click", "none"), "none")
            left = line.get("left", "none")
            if tile != "none" and left != "none" and left != tile:
                count += 1
    return count


def main(words: list[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="reckon.py",
        description="The results of statements 1 to 5, 9, 11 to 16, 18, 19 and 21 of unit F.6 from the logs of one session or several.",
    )
    parser.add_argument(
        "--session",
        required=True,
        type=Path,
        action="append",
        help="the folder of a session, which holds session.log (and pad.jsonl, read for statement 18); once for each session, one of each round at most",
    )
    parser.add_argument("--results", required=True, type=Path, help="the folder the results are written into")
    parser.add_argument("--replace", help="the statements whose results are written over a file that differs, as 1,13")
    told = parser.parse_args(words)
    try:
        named = replaced(told.replace)
    except Refused as why:
        print(f"reckon.py: {why}.", file=sys.stderr)
        return 2
    sessions = []
    for folder in told.session:
        try:
            text = (folder / "session.log").read_text(encoding="utf-8")
        except OSError as error:
            print(f"reckon.py: the log could not be read: {error}", file=sys.stderr)
            return 1
        sessions.append(Session(text, Path(os.path.abspath(folder)).name, folder))
    if any(session.commit is None for session in sessions):
        for statement in STATEMENTS:
            print(f"s{statement:03d} no result session (the log has no session line)")
        return 0
    try:
        given = Given(sessions)
    except Refused as why:
        print(f"reckon.py: {why}. Nothing was written.", file=sys.stderr)
        return 2
    if not given.scripted:
        told.results.mkdir(parents=True, exist_ok=True)
    for statement in STATEMENTS:
        name = f"s{statement:03d}"
        lacking = given.lacking(statement)
        if lacking is not None:
            print(f"{name} no result round-{lacking} (no session of round {lacking} was given)")
            continue
        r = given.reckon(statement)
        if given.scripted:
            for key, value in r.numbers.items():
                print(f"{name} {key} {shown(plain(value))}")
            told_parts = []
            for part, reason in r.missing:
                if part not in told_parts:
                    told_parts.append(part)
                    print(f"{name} no result {part} ({reason})")
            continue
        off = given.power(statement)
        if off is not None:
            print(
                f"{name} no result power (the session of round {off} was not on mains power with Low Power Mode off,"
                " or its power line is missing)"
            )
            continue
        if r.missing:
            part, reason = r.missing[0]
            print(f"{name} no result {part} ({reason})")
            continue
        print(write(told.results / f"{name}.json", result_of(given, r), statement in named))
    for line in for_the_lead(given):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
