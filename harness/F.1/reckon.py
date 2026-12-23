#!/usr/bin/env python3
"""The reckoning of feasibility test 1, the trackpad.

    python3 harness/F.1/reckon.py <session folder> <results folder>

It reads a session written by the harness's application (`build.json`, `log.jsonl`,
`answers.json`), works out the numbers of each of the statements 1 to 18 and 23 of unit F.1,
applies each statement's rule, and writes one result file `sNNN.json` for each statement whose
parts are in the session, each finished with no wait passed, in the form of `acceptance/README.md`. `harness/F.1/SESSION.md` is the
interface it reads: it says every name used here, and every rule but the rules by which
statements 1, 2, 6 and 7 hold, which the functions `s001`, `s002`, `s006` and `s007` state, with
the functions that they call. The comments below point at the form rather than repeat it.

It prints one line for each statement, `sNNN holds`, `sNNN fails` or `sNNN none: <why>`, and
ends with status 0 whenever the session was read, 2 when it could not be read (and then writes
nothing). It writes nothing but the results folder, and nothing at all for a rehearsal, a
session whose `build.json` says the application played it to itself. Before it writes, it removes
from the results folder the files `s001.json` to `s018.json` and `s023.json` of an earlier run, and
nothing else.
Python's standard library alone.
"""

from __future__ import annotations

import bisect
import json
import math
import struct
import sys
from collections import OrderedDict
from pathlib import Path

UNIT = "F.1"
MOVING_MM_S = 20.0  # a sample moves above this speed
STILL_PT = 1.0  # a pointer has not moved within this many points
FORCE_STALE_MS = 25.0
FORCE_MATCH_MAX_MM = 8.0
SHIFT_TAP_MAX_MS = 800.0
SETS = ("light", "normal", "firm")
PLACES = ("NW", "N", "NE", "E", "SE", "S", "SW", "W")
STAT1 = (
    "moving_share_pressed", "median_light", "median_normal", "median_firm", "firm_light_ratio",
    "firm_above_p80_share", "roughness_light", "roughness_normal", "roughness_firm", "spread_light",
    "spread_normal", "spread_firm", "rank_corr_light", "rank_corr_normal", "rank_corr_firm",
    "median_slow_light", "median_slow_normal", "median_slow_firm", "median_fast_light",
    "median_fast_normal", "median_fast_firm", "raw_min", "raw_max",
)
DIRTY_NOTE = "The session was made on a tree with changes under harness/F.1/, so its results stand for no commit."
# Kinds of line that are in no number and make no part present: the scans of the raw-only
# reader, the waits that the owner passed, and the ends of parts. The last two are read for one
# thing alone: whether a part that a statement reads was finished with no wait passed.
UNREAD = ("rawscan", "note", "done")
# The wait that carries on as Return does: its pass changes nothing.
PROCEED = "proceed"
# The states of a private contact that touch the pad (R2 of the build's fifth round): 3 makes touch,
# 4 touching, 5 breaks touch. The others are the pad's near-sensing, hovering included.
TOUCHING = (3, 4, 5)


class Unreadable(Exception):
    """The session folder or its log could not be read."""


class Missing(Exception):
    """A statement's part or answer is not in the session: no result is written."""


# --------------------------------------------------------------------------------------------
# Figures (SESSION.md, "Conventions of the reckoning").


def percentile(values: list[float], p: float) -> float:
    """Linear interpolation at (n - 1) * p / 100 of the sorted values; 0 of nothing."""
    if not values:
        return 0.0
    ordered = sorted(values)
    position = (len(ordered) - 1) * p / 100.0
    low = math.floor(position)
    high = math.ceil(position)
    if low == high:
        return float(ordered[low])
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def median(values: list[float]) -> float:
    return percentile(values, 50)


def share(count: int, total: int) -> float:
    return count / total if total else 0.0


def ratio(top: float, bottom: float) -> float:
    return top / bottom if bottom else 0.0


def ranks(values: list[float]) -> list[float]:
    """Ranks from 1, tied values taking the mean of their ranks."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        mean_rank = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            out[order[k]] = mean_rank
        i = j + 1
    return out


def spearman(xs: list[float], ys: list[float]) -> float:
    """Spearman's rank correlation; 0 where either has no variation."""
    if len(xs) < 2 or len(set(xs)) < 2 or len(set(ys)) < 2:
        return 0.0
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = sum((a - mx) ** 2 for a in rx)
    vy = sum((b - my) ** 2 for b in ry)
    return cov / math.sqrt(vx * vy) if vx and vy else 0.0


def distance(a: tuple[float, float], b: tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def moved_from_first(points: list[tuple[float, float]]) -> float:
    """The greatest distance of a reading from the first of its group; 0 of nothing."""
    if not points:
        return 0.0
    return max(distance(p, points[0]) for p in points)


def num(value: object, default: float = 0.0) -> float:
    try:
        out = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


# --------------------------------------------------------------------------------------------
# The session.


class Session:
    def __init__(self, folder: Path) -> None:
        if not folder.is_dir():
            raise Unreadable(f"{folder} is not a folder")
        try:
            text = (folder / "log.jsonl").read_text()
        except OSError as error:
            raise Unreadable(f"the log could not be read: {error}") from error
        # Every line of the log, in the order in which it was written: a path's fastest delivery
        # is taken over these, and nothing is reckoned from a line's place among them.
        self.every: list[dict] = []
        for number, raw in enumerate(text.splitlines(), 1):
            if not raw.strip():
                continue
            try:
                line = json.loads(raw)
            except json.JSONDecodeError as error:
                raise Unreadable(f"line {number} of the log is not JSON: {error}") from error
            if isinstance(line, dict):
                self.every.append(line)
        # The log is read in the order of the starts and, within a start, of `rx` (SESSION.md, "The
        # session folder"; U2 of the build's third repair). `rx` is the machine's uptime, which
        # begins again when the machine is restarted, so it orders the lines of one start and no
        # two starts; one start at a time writes the file, so the starts stand in the file in
        # their order. A start begins at its first line, a `diag` named `start`, and the lines
        # before any first line are one start. Within a start the order is that of `rx` and not of
        # the file (S2 of the build's second repair): the page's `ink` lines come in batches,
        # after lines of a later `rx`. Lines of one `rx` keep the file's order, since the sort is
        # stable. Each line is kept with the number of its start.
        starts: list[list[dict]] = [[]]
        for line in self.every:
            if line.get("kind") == "diag" and line.get("name") == "start":
                starts.append([])
            starts[-1].append(line)
        ordered: list[tuple[int, dict]] = [
            (number, line)
            for number, lines in enumerate(starts)
            for line in sorted(lines, key=lambda line: num(line.get("rx")))
        ]
        # The start of each line, by its place among the first lines: a hold that no end follows is open to the end
        # of its start (Z3, `questions_while_held`).
        self.start_of: dict[int, int] = {id(line): number for number, line in ordered}
        # The lines that are read (SESSION.md, "Conventions of the reckoning"): of every part but
        # 18, only those from its last `start` mark on in that order, so that a part done again
        # from its beginning is reckoned from its last beginning: the lines of the mark's start
        # whose `rx` is not before the mark's, and every line of the part in a later start. Part
        # 18 is read whole: its runs are taken up again where they stood.
        last_start: dict[int, tuple[int, float]] = {}
        for number, line in ordered:
            part = line.get("part")
            if line.get("kind") == "mark" and line.get("name") == "start" and isinstance(part, int) and part != 18:
                last_start[part] = (number, num(line.get("rx")))  # in the reckoning's order: the last
        read = [
            line for number, line in ordered
            if not (
                isinstance(line.get("part"), int)
                and (number, num(line.get("rx"))) < last_start.get(line["part"], (-1, -math.inf))
            )
        ]
        # Write mode (R1 of the build's fifth round; SESSION.md, "Write mode"): a `contact` line is read
        # only if it was received between a `write_mode_began` and the next `write_mode_ended`, or the end
        # of its start where none follows. The windows are found over every line in the reckoning's order,
        # whatever part the events carry and whether or not their part is read from a later `start` mark;
        # a start begins with the pad not held, so a start killed in write mode leaves nothing open in the
        # next. The page starts the reader before the pad is held, so a touch made in between is on the
        # private path alone.
        in_write_mode: set[int] = set()
        held = False
        current = None
        for number, line in ordered:
            if number != current:
                current, held = number, False
            if line.get("kind") == "event" and line.get("name") == "write_mode_began":
                held = True
            elif line.get("kind") == "event" and line.get("name") == "write_mode_ended":
                held = False
            elif line.get("kind") == "contact" and held:
                in_write_mode.add(id(line))
        # Of the lines read, no `rawscan`, `note` or `done` line is in a number or makes a part present,
        # and no `contact` line received outside write mode. Of the contact lines in write mode, only the
        # touching ones (R2; SESSION.md, "Touching samples"): the others make no scan and no part present.
        # A private stroke is a run of touching samples of one `stroke` that no line of that `stroke`
        # which is not touching interrupts, in the reckoning's order: `run_of` gives each touching
        # contact its run, which is the stroke that every figure takes it to be in.
        self.lines: list[dict] = []
        self.run_of: dict[int, tuple[object, int]] = {}
        runs: dict[object, int] = {}
        broken: set[object] = set()
        for line in read:
            kind = line.get("kind")
            if kind in UNREAD:
                continue
            if kind == "contact":
                if id(line) not in in_write_mode:
                    continue
                stroke = line.get("stroke")
                if not touching(line):
                    broken.add(stroke)
                    continue
                if stroke not in runs or stroke in broken:
                    runs[stroke] = runs.get(stroke, -1) + 1
                    broken.discard(stroke)
                self.run_of[id(line)] = (stroke, runs[stroke])
            self.lines.append(line)
        # A statement is given only over a part that was finished, with no wait passed (S1 of the
        # build's second repair): the parts with a `done` line among the lines read, and for each
        # part the waits passed by the `note` lines read, in the reckoning's order, `proceed` left
        # out.
        self.finished: set[int] = set()
        self.passed: dict[int, list[str]] = {}
        for line in read:
            part = line.get("part")
            if not isinstance(part, int):
                continue
            if line.get("kind") == "done":
                self.finished.add(part)
            elif line.get("kind") == "note" and line.get("wait") != PROCEED:
                self.passed.setdefault(part, []).append(str(line.get("wait", "")))
        try:
            build = json.loads((folder / "build.json").read_text())
        except (OSError, json.JSONDecodeError) as error:
            raise Unreadable(f"build.json could not be read: {error}") from error
        self.commit = str(build.get("commit", ""))
        self.dirty = bool(build.get("dirty", False))
        # A session the application played to itself: its lines are printed, and no file is
        # written (SESSION.md, "A rehearsal gives no result").
        self.rehearsal = build.get("rehearsal") is True
        try:
            answers = json.loads((folder / "answers.json").read_text())
        except (OSError, json.JSONDecodeError):
            answers = {}
        self.answers = answers if isinstance(answers, dict) else {}
        # A part is in the session by a line that is read and is not a mark (nor a raw scan, a
        # note or a `done` line, which `self.lines` leaves out).
        self.parts = {
            line.get("part") for line in self.lines
            if isinstance(line.get("part"), int) and line.get("kind") != "mark"
        }
        width = height = 0.0
        for line in self.lines:
            if line.get("kind") == "device" and line.get("path") == "documented":
                width, height = num(line.get("width_mm")), num(line.get("height_mm"))
        self.width_mm, self.height_mm = width, height

    # Lines --------------------------------------------------------------------------------

    def of(self, kind: str, part: int | None = None, tag: str | None = None) -> list[dict]:
        return [
            line for line in self.lines
            if line.get("kind") == kind
            and (part is None or line.get("part") == part)
            and (tag is None or line.get("tag") == tag)
        ]

    def need_part(self, *parts: int, forgive: dict[int, tuple[str, ...]] | None = None) -> None:
        """Every part named is in the session; then each, in the order named, which is the
        statement's own, was finished with no wait passed. Both come before the numbers. `forgive`
        names, for a part, waits whose pass costs the statement nothing."""
        for part in parts:
            if part not in self.parts:
                raise Missing(f"no part {part} in the session")
        for part in parts:
            self.need_finished(part, (forgive or {}).get(part, ()))

    def need_finished(self, part: int, forgive: tuple[str, ...] = ()) -> None:
        """A part that is read was finished (a `done` line among its lines read) and had no wait
        passed (no `note` but `proceed` among them, nor one of `forgive`); else the statement gives
        no verdict. Where both fail, the part was not finished, and the line says that alone."""
        if part not in self.finished:
            raise Missing(f"part {part} was not finished")
        waits = [w for w in dict.fromkeys(self.passed.get(part, [])) if w not in forgive]  # each once, in order
        if waits:
            raise Missing(f"part {part} had {'a wait' if len(waits) == 1 else 'waits'} passed: {', '.join(waits)}")

    def answer(self, name: str) -> float:
        if name not in self.answers:
            raise Missing(f"no answer {name}")
        return num(self.answers[name])

    def mm(self, line: dict) -> tuple[float, float]:
        return (num(line.get("x")) * self.width_mm, num(line.get("y")) * self.height_mm)

    def events(self, name: str, part: int | None = None) -> list[dict]:
        return [line for line in self.of("event", part) if line.get("name") == name]

    def stroke_of(self, line: dict) -> object:
        """A sample's stroke: for a contact, its run of touching samples (R2); else its `stroke`."""
        return self.run_of.get(id(line), line.get("stroke"))


def touching(line: dict) -> bool:
    """A contact in a touching state; one with no `state`, made before the fifth round, when its
    pressure is above 0 (R2)."""
    state = line.get("state")
    if state is None:
        return num(line.get("pressure")) > 0
    return num(state, -1) in TOUCHING


class Sample:
    """A sample of either path, with its speed and whether it moves."""

    __slots__ = ("line", "at", "t", "rx", "speed", "moves")

    def __init__(self, line: dict, at: tuple[float, float]) -> None:
        self.line = line
        self.at = at
        self.t = num(line.get("t"))
        self.rx = num(line.get("rx"))
        self.speed: float | None = None
        self.moves = False


def strokes(session: Session, lines: list[dict]) -> "OrderedDict[object, list[Sample]]":
    """The lines grouped by their stroke, in the reckoning's order, each sample with its speed."""
    grouped: OrderedDict[object, list[Sample]] = OrderedDict()
    for line in lines:
        grouped.setdefault(session.stroke_of(line), []).append(Sample(line, session.mm(line)))
    for samples in grouped.values():
        for before, sample in zip(samples, samples[1:]):
            gap = sample.t - before.t
            if gap > 0:
                sample.speed = distance(sample.at, before.at) / gap * 1000.0
                sample.moves = sample.speed > MOVING_MM_S
    return grouped


def neighbour_pairs(samples: list[Sample]) -> list[tuple[Sample, Sample]]:
    """Two samples one straight after the other in the stroke that both move."""
    return [(a, b) for a, b in zip(samples, samples[1:]) if a.moves and b.moves]


def length_mm(samples: list[Sample]) -> float:
    return sum(distance(a.at, b.at) for a, b in zip(samples, samples[1:]))


def extent_mm(samples: list[Sample]) -> float:
    """The diagonal of the smallest box, with sides along the pad's axes, that holds the samples'
    positions, in mm: how far a stroke went, whatever its path (Y3; SESSION.md, statement 5)."""
    if not samples:
        return 0.0
    xs = [x.at[0] for x in samples]
    ys = [x.at[1] for x in samples]
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys))


# --------------------------------------------------------------------------------------------
# Statement 1's figures, for any reading of a sample's pressure.


def float_at(raw: object, offset: int) -> float | None:
    if not isinstance(raw, str):
        return None
    try:
        record = bytes.fromhex(raw)
    except ValueError:
        return None
    if len(record) < offset + 4:
        return None
    value = struct.unpack_from("<f", record, offset)[0]
    return value if math.isfinite(value) else None


def stat1(sets: dict[str, "OrderedDict[object, list[Sample]]"], value) -> dict[str, float]:
    """The figures of statement 1 over three sets of strokes, `value(sample)` being the pressure."""
    out: dict[str, float] = {}
    moving_all: list[float] = []
    stroke_medians: dict[str, list[float]] = {}
    for name in SETS:
        moving = [(s, value(s)) for samples in sets[name].values() for s in samples if s.moves]
        pressures = [p for _, p in moving]
        moving_all.extend(pressures)
        out[f"median_{name}"] = median(pressures)
        roughness, spread, medians = [], [], []
        for samples in sets[name].values():
            mine = [value(s) for s in samples if s.moves]
            if not mine:
                continue
            own = median(mine)
            medians.append(own)
            changes = [abs(value(b) - value(a)) for a, b in neighbour_pairs(samples)]
            roughness.append(ratio(median(changes), own))
            spread.append(ratio(median([abs(p - own) for p in mine]), own))
        stroke_medians[name] = medians
        out[f"roughness_{name}"] = median(roughness)
        out[f"spread_{name}"] = median(spread)
        out[f"rank_corr_{name}"] = spearman([s.speed or 0.0 for s, _ in moving], pressures)
        by_speed = sorted(moving, key=lambda pair: pair[0].speed or 0.0)
        half = len(by_speed) // 2
        out[f"median_slow_{name}"] = median([p for _, p in by_speed[:half]])
        out[f"median_fast_{name}"] = median([p for _, p in by_speed[len(by_speed) - half:]] if half else [])
    out["moving_share_pressed"] = share(sum(1 for p in moving_all if p > 0), len(moving_all))
    out["firm_light_ratio"] = ratio(out["median_firm"], out["median_light"])
    cut = percentile(stroke_medians["light"], 80)
    firm = stroke_medians["firm"]
    out["firm_above_p80_share"] = share(sum(1 for m in firm if m > cut), len(firm))
    every = [value(s) for name in SETS for samples in sets[name].values() for s in samples]
    out["raw_min"] = min(every) if every else 0.0
    out["raw_max"] = max(every) if every else 0.0
    return out


def stat1_holds(figures: dict[str, float], prefix: str = "") -> bool:
    get = lambda name: figures[prefix + name]  # noqa: E731
    return (
        get("moving_share_pressed") >= 0.95
        and get("median_firm") >= 2 * get("median_light")
        and get("firm_above_p80_share") >= 0.8
        and all(get(f"roughness_{name}") <= 0.15 for name in SETS)
    )


def ordered_stat1(figures: dict[str, float], prefix: str = "") -> dict[str, float]:
    return {prefix + name: figures[name] for name in STAT1}


# --------------------------------------------------------------------------------------------
# The statements. Each gives (verdict, numbers, notes) or raises Missing.


def sightings_of(s: Session, part: int) -> tuple[float, list[str]]:
    """The owner's sightings of the pointer in a part, by the sight key, which costs nothing (W7 of the
    build's fifth round): their count, and a sentence for each, in the reckoning's order, of what the
    page was asking."""
    events = s.events("pointer_sighted", part)
    return float(len(events)), [
        f"The pointer was sighted while the page was asking: {e.get('asking', '')}." for e in events
    ]


def questions_while_held(s: Session, part: int) -> float:
    """The `question` lines of a part that stand between a `write_mode_began` and the next `write_mode_ended` of the part,
    in the order of the reckoning, a hold that no end of the part follows being open to the end of its start (Z3 of round
    six). The question and not its answer, so that an answer which the idle end overtakes still counts its question."""
    count = 0
    held = False
    current = None
    for line in s.lines:
        if line.get("part") != part:
            continue
        start = s.start_of.get(id(line))
        if start != current:
            current, held = start, False
        if line.get("kind") == "event" and line.get("name") == "write_mode_began":
            held = True
        elif line.get("kind") == "event" and line.get("name") == "write_mode_ended":
            held = False
        elif line.get("kind") == "question" and held:
            count += 1
    return float(count)


def device_note(s: Session) -> str:
    """How the reader of the private framework chose its device, from its `device` line: by
    surface, and not by the match with the documented path's size that file 03 has (R13 of the
    build's repair). Both paths' `device` lines are in the log for that match to be judged."""
    private = [line for line in s.of("device") if line.get("path") == "private"]
    if not private or not isinstance(private[-1].get("chosen_by"), str):
        return "No device line of the private path says how its device was chosen."
    return (
        f"The private path read {private[-1]['chosen_by']}, as the harness chooses it, and not the device "
        "whose size matches the documented path's, as file 03 has it; the log keeps both paths' device lines."
    )


def s001(s: Session):
    s.need_part(1)
    contacts = {name: strokes(s, s.of("contact", 1, name)) for name in SETS}
    touches = s.of("touch", 1)
    numbers: dict[str, float] = {}
    pressure = lambda sample: num(sample.line.get("pressure"))  # noqa: E731

    def at48(sample: Sample) -> float:
        found = float_at(sample.line.get("raw"), 48)
        return found if found is not None else num(sample.line.get("f48"))

    main = stat1(contacts, pressure)
    numbers.update(ordered_stat1(main))
    numbers.update(ordered_stat1(stat1(contacts, at48), "b48_"))
    for offset in range(0, 96, 4):
        if offset in (48, 52):
            continue
        reader = lambda sample, o=offset: float_at(sample.line.get("raw"), o) or 0.0  # noqa: E731
        medians = []
        for name in SETS:
            medians.append(median([reader(x) for samples in contacts[name].values() for x in samples if x.moves]))
        if len(set(medians)) > 1:
            numbers.update(ordered_stat1(stat1(contacts, reader), f"b{offset:02d}_"))
    notes = [device_note(s)]
    ended = s.events("reader_ended", 1)
    if ended:
        causes = sorted({str(e.get("cause", "")) for e in ended})
        notes.append(
            "The reader of the private framework switched itself off in part 1 (cause: "
            + ", ".join(causes)
            + "): this is the text's fallback, ink from speed alone."
        )
    has_contact = any(contacts[name] for name in SETS)
    if touches and not has_contact:
        notes.append("The documented path gave touches and the private path no contact.")
        return "fails", numbers, notes
    notes.append("The unprefixed figures read the float at byte 52, b48_ the float at byte 48, and bNN_ every other float of the record that varies with the three forces.")
    return ("holds" if stat1_holds(numbers) else "fails"), numbers, notes


def s002(s: Session):
    s.need_part(1)
    contacts = {name: strokes(s, s.of("contact", 1, name)) for name in SETS}
    numbers = {}
    for name in SETS:
        numbers[f"force_full_{name}"] = percentile(
            [num(x.line.get("pressure")) for samples in contacts[name].values() for x in samples if x.moves], 90
        )
    # The pressure of writing with no force asked for, over every touching private sample of part 15,
    # moving or not, where part 15 is in the session (R6 of the build's fifth round).
    if 15 in s.parts:
        writing = [num(c.get("pressure")) for c in s.of("contact", 15)]
        for p in (50, 90, 95, 99):
            numbers[f"writing_p{p}"] = percentile(writing, p)
    # The private pressure at each rise of the documented path's stage to 1 and to 2 (R6): at the
    # scan of part 1 whose rx is nearest the rise's own time `t`, the earlier where two are as near (X9:
    # the pressure line's `rx` comes late, and its `t` matches the reader's receipt to a third of a ms).
    scans: OrderedDict[object, list[dict]] = OrderedDict()
    for c in s.of("contact", 1):
        scans.setdefault(c.get("scan"), []).append(c)
    scan_list = sorted(
        ((max(num(c.get("rx")) for c in members), max(num(c.get("pressure")) for c in members)) for members in scans.values()),
        key=lambda pair: pair[0],
    )
    scan_times = [at for at, _ in scan_list]

    def nearest_scan(at: float) -> float:
        """The greatest pressure of the scan whose rx is nearest `at`, the earlier of two as near."""
        i = bisect.bisect_left(scan_times, at)
        near = [j for j in (i - 1, i) if 0 <= j < len(scan_list)]
        return min((scan_list[j] for j in near), key=lambda pair: (abs(pair[0] - at), pair[0]))[1]

    rises: dict[int, list[float]] = {1: [], 2: []}
    last_stage: dict[object, float] = {}
    for line in s.of("pressure", 1):
        # A line of stroke -1 is for no touch: no rise, and no predecessor of any line (X9).
        if no_touch(line):
            continue
        stage = num(line.get("stage"))
        before = last_stage.get(line.get("stroke"))
        for level in (1, 2):
            if stage >= level and (before is None or before < level) and scan_list:
                rises[level].append(nearest_scan(num(line.get("t"))))
        last_stage[line.get("stroke")] = stage
    numbers["stage1_at_median"] = median(rises[1])
    numbers["stage2_at_median"] = median(rises[2])
    first, numbers1, _ = s001(s)
    holds = first == "holds" and numbers["force_full_firm"] > 0
    return ("holds" if holds else "fails"), numbers, [
        f"The value offered for force_full is force_full_firm, {numbers['force_full_firm']:g}.",
        f"Statement 1 {first}.",
    ]


def no_touch(line: dict) -> bool:
    """A `pressure` line said for no touch: its `stroke` is -1 (R3 of the build's fifth round)."""
    return num(line.get("stroke"), -1) == -1


def s003(s: Session):
    # A pass of the wait `clicks` costs nothing where part 3 holds ten strokes that each clicked
    # (R3; SESSION.md, statement 3): the clicks this statement reads are all there, and only the
    # page's count of them failed (W1).
    clicked_in_3 = {p.get("stroke") for p in s.of("pressure", 3) if num(p.get("stage")) >= 1 and not no_touch(p)}
    forgiven = ("clicks",) if len(clicked_in_3) >= 10 else ()
    s.need_part(1, 3, forgive={3: forgiven})
    presses = s.of("pressure", 1)
    # A line of no touch never makes -1 a stroke with a click (R3).
    clicked = {p.get("stroke") for p in presses if num(p.get("stage")) >= 1 and not no_touch(p)}
    below = [p for p in presses if num(p.get("stage")) < 1 and p.get("stroke") not in clicked]
    by_stroke: dict[object, list[dict]] = {}
    for p in below:
        by_stroke.setdefault(p.get("stroke"), []).append(p)

    def pressed_value(sample: Sample, events: dict[object, list[dict]]) -> float | None:
        """The value of the newest pressure event of the sample's touch, if fresh; else None."""
        newest = None
        for event in events.get(sample.line.get("stroke"), []):
            if num(event.get("rx")) <= sample.rx:
                if newest is None or num(event.get("rx")) >= num(newest.get("rx")):
                    newest = event
        if newest is None or sample.rx - num(newest.get("rx")) > FORCE_STALE_MS:
            return None
        return num(newest.get("value"))

    numbers: dict[str, float] = {}
    sets = {}
    any_pressed = False
    # What each share is over, in the note's words (R3).
    over: list[str] = []
    for name in SETS:
        grouped = strokes(s, s.of("touch", 1, name))
        kept = OrderedDict((k, v) for k, v in grouped.items() if k not in clicked)
        sets[name] = kept
        moving = [x for samples in kept.values() for x in samples if x.moves]
        hits = 0
        for x in moving:
            value = pressed_value(x, by_stroke)
            if value is not None and value > 0:
                hits += 1
        any_pressed = any_pressed or hits > 0
        numbers[f"pressed_share_{name}"] = share(hits, len(moving))
        if moving:
            moved = sum(1 for samples in kept.values() if any(x.moves for x in samples))
            over.append(f"pressed_share_{name} is over {len(moving)} moving samples in {moved} strokes.")
        else:
            over.append(f"pressed_share_{name} is over no moving sample, so it says nothing.")
    numbers["pressure_events_no_click"] = float(len(below))
    # Outside the rule (X8, Z4 of round six): every pressure line of parts 1 and 3 below a click, strokes
    # with a click and lines of stroke -1 included, and those of them that carry a value; and the strokes of
    # part 3 that clicked. The share over a click's two samples is no longer given: it turned on whether the
    # release's line came before the touch's `up`.
    stage0 = [p for p in presses + s.of("pressure", 3) if num(p.get("stage")) == 0]
    numbers["stage0_events"] = float(len(stage0))
    numbers["stage0_events_with_value"] = float(sum(1 for p in stage0 if num(p.get("value")) > 0))
    numbers["click_strokes"] = float(len(clicked_in_3))
    holds = all(numbers[f"pressed_share_{name}"] < 0.01 for name in SETS)
    notes = list(over)
    if "clicks" in s.passed.get(3, []) and forgiven:
        notes.append(
            f"Statement 3 gives a verdict though the wait clicks was passed in part 3: part 3 holds {len(clicked_in_3)} "
            "strokes that each have a pressure line of stage 1 or more, so the clicks it reads are all there and only "
            "the page's count of them failed."
        )
    if any_pressed:
        documented = stat1(sets, lambda x: max(pressed_value(x, by_stroke) or 0.0, 0.0) if (pressed_value(x, by_stroke) or 0) > 0 else 0.0)
        numbers.update(ordered_stat1(documented, "doc_"))
        meets = stat1_holds(numbers, "doc_")
        numbers["doc_meets_rule"] = 1.0 if meets else 0.0
        if not holds:
            notes.append(
                "The documented path gave a pressure below a click; its value "
                + ("meets" if meets else "does not meet")
                + " statement 1's own rule, so the text's \"use it\" "
                + ("follows." if meets else "does not follow.")
            )
    return ("holds" if holds else "fails"), numbers, notes


def s004(s: Session):
    s.need_part(1)
    points = s.of("touch", 1)
    contacts = s.of("contact", 1)
    scans: OrderedDict[object, list[dict]] = OrderedDict()
    for c in contacts:
        scans.setdefault(c.get("scan"), []).append(c)
    scan_list = [(max(num(c.get("rx")) for c in members), members) for members in scans.values()]
    scan_list.sort(key=lambda pair: pair[0])
    found = 0
    distances, ages, clocks, receipts = [], [], [], []
    found_by_stroke: dict[object, dict[object, int]] = {}
    for point in points:
        rx = num(point.get("rx"))
        newest = None
        for scan_rx, members in scan_list:
            if scan_rx <= rx:
                newest = (scan_rx, members)
            else:
                break
        if newest is None:
            continue
        scan_rx, members = newest
        at = s.mm(point)
        nearest = min(members, key=lambda c: distance(at, s.mm(c)))
        gap = distance(at, s.mm(nearest))
        age = rx - scan_rx
        distances.append(gap)
        ages.append(age)
        clocks.append(num(point.get("t")) - num(nearest.get("t")))
        if gap <= FORCE_MATCH_MAX_MM and age <= FORCE_STALE_MS:
            found += 1
            # On the application's clock: the point's time less the receipt of the contact it found (R4).
            receipts.append(num(point.get("t")) - num(nearest.get("rx")))
            counts = found_by_stroke.setdefault(point.get("stroke"), {})
            counts[s.stroke_of(nearest)] = counts.get(s.stroke_of(nearest), 0) + 1
    documented = strokes(s, points)
    private = strokes(s, contacts)
    pairs = {}
    for stroke, counts in found_by_stroke.items():
        pairs[stroke] = max(counts.items(), key=lambda kv: kv[1])[0]
    paired_private = set(pairs.values())
    shares = [ratio(length_mm(documented[d]), length_mm(private[p])) for d, p in pairs.items() if d in documented and p in private]
    numbers = {
        "matched_share": share(found, len(points)),
        "distance_median_mm": median(distances),
        "distance_p95_mm": percentile(distances, 95),
        "scan_age_median_ms": median(ages),
        "clock_diff_median_ms": median(clocks),
        "points_documented": float(len(points)),
        "strokes_documented": float(len(documented)),
        "points_private": float(len(contacts)),
        "strokes_private": float(len(private)),
        "strokes_only_documented": float(sum(1 for d in documented if d not in found_by_stroke)),
        "strokes_only_private": float(sum(1 for p in private if p not in paired_private)),
        "cancels_one_finger": float(sum(1 for p in points if p.get("phase") == "cancel" and num(p.get("fingers")) == 1)),
        "length_share_median": median(shares),
        "receipt_diff_median_ms": median(receipts),
    }
    holds = numbers["matched_share"] >= 0.95 and numbers["strokes_only_private"] == 0
    return ("holds" if holds else "fails"), numbers, [
        "The distance, the age and the clock difference are over every documented point that has a newest scan, whatever its distance and age.",
        "clock_diff_median_ms is the middle of a ramp, not a constant: the two paths' own clocks drift apart (the private one "
        "counts 8 ms a scan while 8.18 pass). receipt_diff_median_ms is the difference on the time of receipt, over the "
        "points that found a contact: the point's t less the rx of the contact it found.",
    ]


BLOCKS5 = ("down1", "up1", "down2", "up2")


def newest_contact(scan_list: list[tuple[float, list[dict]]], line: dict, s: Session) -> dict | None:
    """The contact a documented line finds, as statement 4 finds it: the nearest contact of the newest
    scan not after the line's `rx`, within 8 mm and 25 ms; None where there is none."""
    rx = num(line.get("rx"))
    i = bisect.bisect_right([at for at, _ in scan_list], rx)
    if i == 0:
        return None
    scan_rx, members = scan_list[i - 1]
    at = s.mm(line)
    nearest = min(members, key=lambda c: distance(at, s.mm(c)))
    if distance(at, s.mm(nearest)) <= FORCE_MATCH_MAX_MM and rx - scan_rx <= FORCE_STALE_MS:
        return nearest
    return None


def arriving_contact(scan_list: list[tuple[float, list[dict]]], contacts: list[dict], event: dict) -> dict | None:
    """The contact that came into touch at a `palm_arrives` event (X2; SESSION.md, statement 5): of the event's
    `stroke` where it has one, the contact line of that stroke nearest the event's `rx`; else, in the scan whose
    `rx` is nearest the event's (the earlier of two as near), the contact of the event's `arriving` identifier.
    None where there is none."""
    at = num(event.get("rx"))
    nearest = lambda lines: min(lines, key=lambda c: (abs(num(c.get("rx")) - at), num(c.get("rx")))) if lines else None  # noqa: E731
    if event.get("stroke") is not None:
        return nearest([c for c in contacts if c.get("stroke") == event.get("stroke")])
    if not scan_list:
        return None
    _, members = min(scan_list, key=lambda pair: (abs(pair[0] - at), pair[0]))
    return next((c for c in members if c.get("identifier") == event.get("arriving")), None)


def s005(s: Session):
    # A pass of the wait `palms` costs this statement nothing (Y2; SESSION.md, statement 5): its rule
    # reads the palm-down blocks alone, and the slow stroke's numbers stand beside it. Any other wait of
    # part 5 costs the verdict as before.
    s.need_part(5, forgive={5: ("palms",)})
    # The finger and the palm are told apart by where their strokes go, and `role` is not read (W5 and R7
    # of the build's fifth round; SESSION.md, statement 5). In each scan of a block with two touching
    # contacts or more, the contact whose private stroke has the greater extent over the block is the
    # finger, the earlier-begun of two as great; a stroke that is a palm in any scan is a palm. The extent,
    # and not the path, since a resting heel's jitter makes a long path over a small extent (Y3).
    contacts = s.of("contact", 5)
    palms: set[object] = set()
    for tag in (*BLOCKS5, "slow"):
        block = [c for c in contacts if c.get("tag") == tag]
        grouped = strokes(s, block)
        extent = {key: extent_mm(samples) for key, samples in grouped.items()}
        began = {key: samples[0].rx for key, samples in grouped.items()}
        by_scan: OrderedDict[object, list[dict]] = OrderedDict()
        for c in block:
            by_scan.setdefault(c.get("scan"), []).append(c)
        for members in by_scan.values():
            keys = list(dict.fromkeys(s.stroke_of(c) for c in members))
            if len(keys) < 2:
                continue
            finger = min(keys, key=lambda key: (-extent[key], began[key]))
            palms.update(key for key in keys if key != finger)
    palm_scans = {c.get("scan") for c in contacts if s.stroke_of(c) in palms}
    finger = [c for c in contacts if s.stroke_of(c) not in palms]
    pressure = lambda sample: num(sample.line.get("pressure"))  # noqa: E731
    medians = {}
    moving_of: dict[str, list[float]] = {}
    shares: dict[str, float] = {}
    # The rule compares inside the palm-down blocks, one manner of hand against itself (Z1 of round six; SESSION.md,
    # statement 5). A finger stroke of `down1` or `down2` is palm-first where a palm touches in the scan of its first
    # touching sample: its samples are in no number of the rule and are counted beside it. Of the other finger strokes,
    # the moving samples in a scan where a palm touches are palm-down, the other moving samples palm-free.
    first_samples: list[float] = []
    down_of: dict[str, list[float]] = {"down1": [], "down2": []}
    free_of: dict[str, list[float]] = {"down1": [], "down2": []}
    down_strokes = 0
    for tag in BLOCKS5:
        grouped = strokes(s, [c for c in finger if c.get("tag") == tag])
        moving = [x for samples in grouped.values() for x in samples if x.moves]
        moving_of[tag] = [pressure(x) for x in moving]
        medians[tag] = median(moving_of[tag])
        shares[tag] = share(sum(1 for x in moving if x.line.get("scan") in palm_scans), len(moving))
        if tag not in down_of:
            continue
        for samples in grouped.values():
            mine = [x for x in samples if x.moves]
            if samples[0].line.get("scan") in palm_scans:
                first_samples.extend(pressure(x) for x in mine)
                continue
            down = [pressure(x) for x in mine if x.line.get("scan") in palm_scans]
            down_of[tag].extend(down)
            free_of[tag].extend(pressure(x) for x in mine if x.line.get("scan") not in palm_scans)
            down_strokes += 1 if down else 0
    palm_down = down_of["down1"] + down_of["down2"]
    # A part in which too few samples had a palm set down beside a drawing finger tries nothing of the statement.
    if len(palm_down) < 100 or down_strokes < 3:
        raise Missing("part 5 had no palm set down beside a drawing finger")
    median_palm_down = median(palm_down)
    median_palm_free = median(free_of["down1"] + free_of["down2"])
    median_free1, median_free2 = median(free_of["down1"]), median(free_of["down2"])
    change_share = ratio(abs(median_palm_down - median_palm_free), median_palm_free)
    change_signed = ratio(median_palm_down - median_palm_free, median_palm_free)
    free_block_share = ratio(abs(median_free1 - median_free2), median_palm_free)
    # The palm's own pressure, which says how heavy a palm was tried: its touching samples of any speed in the two blocks.
    palm_pressure = [num(c.get("pressure")) for c in contacts if c.get("tag") in down_of and s.stroke_of(c) in palms]
    median_down = median(moving_of["down1"] + moving_of["down2"])
    median_up = median(moving_of["up1"] + moving_of["up2"])
    block_down = abs(medians["down1"] - medians["down2"])
    block_up = abs(medians["up1"] - medians["up2"])
    kind_diff = abs(median_down - median_up)
    kind_share = ratio(kind_diff, median_up)
    block_share = ratio(max(block_down, block_up), median_up)
    scans: OrderedDict[object, list[dict]] = OrderedDict()
    for c in contacts:
        scans.setdefault(c.get("scan"), []).append(c)
    scan_list = sorted(((max(num(c.get("rx")) for c in members), members) for members in scans.values()), key=lambda pair: pair[0])
    # The palm's arrivals while the finger draws (X2 of the build's fifth round): the event's arriving
    # contact is of a palm stroke, and a finger stroke of the slow block has a touching sample in the 100 ms
    # before it. The finger's own landing beside a resting heel is no arrival, even after an earlier finger
    # stroke. An arrival with fewer than three finger samples in the 100 ms from it was cut short (the reading
    # stopped, or the finger lifted): it is counted, and left out of the two medians.
    slow = [c for c in finger if c.get("tag") == "slow"]
    arrivals = 0
    cut_short = 0
    changes = []
    # The finger's pressure while the heel is down, against the mean of the 300 ms before its arrival and the 300 ms
    # after its last touching sample (Z1): an arrival with fewer than 10 finger samples on either side is left out.
    heel_changes = []
    for arrival in s.events("palm_arrives", 5):
        at = num(arrival.get("rx"))
        arriving = arriving_contact(scan_list, contacts, arrival)
        if arriving is None or s.stroke_of(arriving) not in palms:
            continue
        if not any(at - 100 <= num(c.get("rx")) < at for c in slow):
            continue
        arrivals += 1
        before = [num(c.get("pressure")) for c in slow if at - 100 <= num(c.get("rx")) < at]
        after = [num(c.get("pressure")) for c in slow if at <= num(c.get("rx")) < at + 100]
        if len(after) < 3:
            cut_short += 1
            continue
        changes.append(ratio(median(after) - median(before), median(before)))
        last = max(num(c.get("rx")) for c in contacts if s.stroke_of(c) == s.stroke_of(arriving))
        down = [num(c.get("pressure")) for c in slow if at <= num(c.get("rx")) <= last]
        ahead = [num(c.get("pressure")) for c in slow if at - 300 <= num(c.get("rx")) < at]
        behind = [num(c.get("pressure")) for c in slow if last < num(c.get("rx")) <= last + 300]
        if len(ahead) < 10 or len(behind) < 10:
            continue
        mean = (median(ahead) + median(behind)) / 2.0
        heel_changes.append(ratio(median(down) - mean, mean))
    # A palm that came down first and was taken for the pen: a documented touch of the pen whose found
    # contact is of a palm stroke.
    touches = s.of("touch", 5)
    palm_first = 0
    for t in touches:
        if t.get("phase") == "down" and num(t.get("pen")) == 1:
            found = newest_contact(scan_list, t, s)
            if found is not None and s.stroke_of(found) in palms:
                palm_first += 1
    numbers = {
        "median_palm_down": median_palm_down,
        "median_palm_free": median_palm_free,
        "median_palm_free_down1": median_free1,
        "median_palm_free_down2": median_free2,
        "palm_down_samples": float(len(palm_down)),
        "palm_down_strokes": float(down_strokes),
        "palm_change_share": change_share,
        "palm_change_signed": change_signed,
        "free_block_diff_share": free_block_share,
        "palm_first_samples": float(len(first_samples)),
        "median_palm_first": median(first_samples),
        "palm_pressure_median": median(palm_pressure),
        "heel_down_change_median": median(heel_changes),
        # The numbers of the rule of round five, in no check (Z1).
        "median_down": median_down,
        "median_up": median_up,
        "median_down1": medians["down1"],
        "median_up1": medians["up1"],
        "median_down2": medians["down2"],
        "median_up2": medians["up2"],
        "block_diff_down": block_down,
        "block_diff_up": block_up,
        "kind_diff": kind_diff,
        "kind_diff_share": kind_share,
        "block_diff_share": block_share,
        "arrival_change_median": median([abs(c) for c in changes]),
        "arrival_change_signed_median": median(changes),
        "resting_arrived": float(sum(1 for t in touches if t.get("phase") == "down" and num(t.get("resting")) == 1)),
        "stray_noted": float(sum(1 for t in touches if num(t.get("stray")) == 1)),
        "palm_touching_share_down1": shares["down1"],
        "palm_touching_share_down2": shares["down2"],
        "palm_first_as_pen": float(palm_first),
        "palm_arrivals_while_drawing": float(arrivals),
        "palm_arrivals_cut_short": float(cut_short),
    }
    holds = change_share < 0.15 or change_share <= free_block_share
    notes = [
        f"The verdict is over {len(palm_down)} palm-down samples in {down_strokes} strokes.",
        f"{len(first_samples)} moving samples were palm-first.",
        "palm_pressure_median says how heavy a palm was tried.",
        "The finger and the palm are told apart by where their strokes go: in each scan with two touching contacts, the "
        "one whose stroke has the greater extent over the block (the diagonal of the box around its touching samples, in "
        "mm) is the finger. The numbers are the finger's.",
        "An arrival is counted where its arriving contact is of a palm stroke and the finger touched in the 100 ms "
        "before it; one with fewer than three finger samples in the 100 ms from it is in palm_arrivals_cut_short "
        "and in neither median of the change.",
    ]
    if "palms" in s.passed.get(5, []):
        # The application's own count: every `palm_arrives` line of part 5 that is read (Y2).
        written = len(s.events("palm_arrives", 5))
        notes.append(
            f"Statement 5 gives a verdict though the wait palms was passed in part 5 with {written} arrivals counted: "
            "its rule reads the two palm-down blocks alone, and the slow stroke's numbers stand beside it."
        )
    return ("holds" if holds else "fails"), numbers, notes


def s006(s: Session):
    s.need_part(6)
    seen = s.answer("s006_seen")
    numbers: dict[str, float] = {}
    for tag in ("before", "after"):
        lines = s.of("touch", 6, tag)
        for phase, word in (("down", "began"), ("move", "moved"), ("up", "ended"), ("cancel", "cancelled")):
            numbers[f"{word}_{tag}"] = float(sum(1 for t in lines if t.get("phase") == phase))
    every = s.of("touch", 6)
    in_range = sum(1 for t in every if 0 <= num(t.get("x"), -1) <= 1 and 0 <= num(t.get("y"), -1) <= 1)
    numbers["position_share_in_range"] = share(in_range, len(every))
    numbers["device_width_mm"] = s.width_mm
    numbers["device_height_mm"] = s.height_mm
    pointers = s.of("pointer", 6)
    held = [(num(p.get("x")), num(p.get("y"))) for p in pointers if "held" in p and num(p.get("held")) == 1]
    free = [(num(p.get("x")), num(p.get("y"))) for p in pointers if "held" in p and num(p.get("held")) == 0]
    numbers["pointer_moved_held"] = moved_from_first(held)
    numbers["pointer_moved_free"] = moved_from_first(free)
    numbers["seen_pointer"] = seen
    numbers["sightings"], sighted = sightings_of(s, 6)
    holds = (
        numbers["began_before"] > 0
        and numbers["began_after"] > 0
        and numbers["position_share_in_range"] == 1
        and numbers["pointer_moved_held"] <= STILL_PT
        and numbers["pointer_moved_free"] > STILL_PT
        and seen == 0
    )
    return ("holds" if holds else "fails"), numbers, sighted


def s007(s: Session):
    s.need_part(7)
    if 1 in s.parts:
        s.need_finished(1)  # part 1 is read as well where the session has it, after part 7
    numbers: dict[str, float] = {}
    for path, kind in (("documented", "touch"), ("private", "contact")):
        lines = [line for line in s.lines if line.get("kind") == kind and line.get("part") in (1, 7)]
        intervals = []
        for samples in strokes(s, lines).values():
            # The private path's `t` is a nominal count (8 ms a scan while 8.18 pass), so its interval is
            # taken on `rx` (R5); the pairs, and every speed, stay those that `t` gives.
            if path == "private":
                intervals.extend(b.rx - a.rx for a, b in neighbour_pairs(samples))
            else:
                intervals.extend(b.t - a.t for a, b in neighbour_pairs(samples))
        middle = median(intervals)
        numbers[f"interval_median_ms_{path}"] = middle
        numbers[f"rate_hz_{path}"] = ratio(1000.0, middle)
        numbers[f"interval_p95_ms_{path}"] = percentile(intervals, 95)
        counts, speeds = [], []
        for samples in strokes(s, s.of(kind, 7, "hook")).values():
            back = 0.0
            last: list[Sample] = [samples[-1]]
            for a, b in zip(reversed(samples[:-1]), reversed(samples)):
                back += distance(a.at, b.at)
                if back > 4.0:
                    break
                last.append(a)
            counts.append(len(last))
            mine = [x.speed for x in last if x.speed is not None]
            if mine:
                speeds.append(median(mine))
        numbers[f"hook_points_median_{path}"] = median(counts)
        numbers[f"hook_speed_median_{path}"] = median(speeds)
    holds = (
        numbers["interval_median_ms_documented"] <= 17
        and numbers["interval_p95_ms_documented"] <= 2 * numbers["interval_median_ms_documented"]
        and numbers["hook_points_median_documented"] >= 3
    )
    return ("holds" if holds else "fails"), numbers, []


def s008(s: Session):
    s.need_part(8)
    lag = s.answer("s008_lag")
    # Over every line of the path in the whole session, whether it is read or not.
    documented = [line for line in s.every if line.get("kind") in ("touch", "pressure", "ink")]
    offset = min((num(line.get("rx")) - num(line.get("t")) for line in documented), default=0.0)
    inks = s.of("ink", 8)
    own = [num(i.get("frame")) - (num(i.get("t")) + offset) for i in inks]
    rust = [num(i.get("frame")) - num(i.get("rx")) for i in inks]
    numbers = {
        "latency_own_median_ms": median(own),
        "latency_own_p95_ms": percentile(own, 95),
        "latency_rust_median_ms": median(rust),
        "latency_rust_p95_ms": percentile(rust, 95),
        "lag_seen": lag,
    }
    clocks = s.of("clock", 8) or s.of("clock")
    if clocks:
        clock = clocks[-1]
        page = (
            f"The page's clock was brought to the application's by the offset {num(clock.get('offset_ms')):g} ms, "
            f"found by a round trip of {num(clock.get('round_trip_ms')):g} ms."
        )
    else:
        page = "No clock line was found, so the page's offset and its round trip are not known."
    notes = [
        f"The documented path's clock was brought to the application's by its fastest delivery (the least rx minus t, {offset:g} ms), taken to have taken no time.",
        page,
        "The figure ends at the page's frame and leaves out the screen.",
    ]
    return ("holds" if lag == 0 else "fails"), numbers, notes


def s009(s: Session):
    s.need_part(9)
    trial = s.answer("s009_trial_alert_heard")
    sounded = s.answer("s009_alert_sounded")
    taps = s.of("tap", 9)
    held = [num(t.get("held_ms")) for t in taps]
    hits = s.of("keyhit", 9)
    keys = [k for k in hits if k.get("key") != "Escape"]
    numbers: dict[str, float] = {
        "taps_asked": float(len(taps)),
        "taps_reported": float(sum(1 for t in taps if num(t.get("reported")) == 1)),
        "tap_held_median_ms": median(held),
        "tap_held_max_ms": max(held) if held else 0.0,
        "shift_tap_max_ms": SHIFT_TAP_MAX_MS,
        "keys_pressed": float(len(keys)),
        "keys_same_code": float(sum(1 for k in keys if k.get("code") == k.get("key"))),
    }
    for layout in sorted({str(k.get("layout")) for k in keys if k.get("layout") is not None}):
        mine = [k for k in keys if str(k.get("layout")) == layout]
        numbers[f"keys_pressed_{layout}"] = float(len(mine))
        numbers[f"keys_same_code_{layout}"] = float(sum(1 for k in mine if k.get("code") == k.get("key")))
    ended = any(e.get("cause") == "escape" for e in s.events("write_mode_ended", 9))
    heard = any(k.get("key") == "Escape" and k.get("code") == "Escape" for k in hits)
    numbers["escape_reported"] = 1.0 if ended and heard else 0.0
    numbers["trial_alert_heard"] = trial
    numbers["alert_sounded"] = sounded
    holds = (
        numbers["taps_reported"] == numbers["taps_asked"]
        and numbers["keys_same_code"] == numbers["keys_pressed"]
        and numbers["escape_reported"] == 1
        and trial == 1
        and sounded == 0
    )
    return ("holds" if holds else "fails"), numbers, []


def s010(s: Session):
    s.need_part(10)
    touches = s.of("touch", 10)
    by_stroke: dict[object, list[dict]] = {}
    for t in touches:
        by_stroke.setdefault(t.get("stroke"), []).append(t)
    numbers: dict[str, float] = {}
    total_bad = 0
    worst = 0
    for place in PLACES:
        not_resting = missing = changed = bad = 0
        edges = []
        for ask in s.of("ask", 10, f"{place}/rim"):
            stroke = ask.get("stroke")
            lines = by_stroke.get(stroke, []) if num(stroke, -1) != -1 else []
            down = next((t for t in lines if t.get("phase") == "down"), None)
            if down is None:
                missing += 1
                bad += 1
                continue
            if num(down.get("resting")) == 0:
                not_resting += 1
                x, y = num(down.get("x")), num(down.get("y"))
                edges.append(min(x * s.width_mm, (1 - x) * s.width_mm, y * s.height_mm, (1 - y) * s.height_mm))
            else:
                bad += 1
                after = lines[lines.index(down) + 1:]
                if any(num(t.get("resting"), 1) == 0 for t in after):
                    changed += 1
        inward = 0
        for ask in s.of("ask", 10, f"{place}/inward"):
            lines = by_stroke.get(ask.get("stroke"), []) if num(ask.get("stroke"), -1) != -1 else []
            down = next((t for t in lines if t.get("phase") == "down"), None)
            if down is not None and num(down.get("resting")) == 0:
                inward += 1
        numbers[f"{place}_rim_not_resting"] = float(not_resting)
        numbers[f"{place}_rim_missing"] = float(missing)
        numbers[f"{place}_rim_changed"] = float(changed)
        numbers[f"{place}_edge_min_mm"] = min(edges) if edges else -1.0
        numbers[f"{place}_inward_not_resting"] = float(inward)
        total_bad += bad
        worst = max(worst, bad)
    numbers["rim_bad_total"] = float(total_bad)
    holds = total_bad <= 2 and worst <= 1
    return ("holds" if holds else "fails"), numbers, []


def choice_figures(choices: list[dict], prefix: str) -> dict[str, float]:
    made = [c for c in choices if c.get("chosen", "") != ""]
    return {
        f"{prefix}_choices": float(len(choices)),
        f"{prefix}_right": float(sum(1 for c in choices if c.get("chosen", "") != "" and c.get("chosen") == c.get("target"))),
        f"{prefix}_first_on_target_share": share(sum(1 for c in choices if num(c.get("first_on_target")) == 1), len(choices)),
        "_made_first": [num(c.get("t_first_ms")) for c in made],  # type: ignore[dict-item]
        "_made_lift": [num(c.get("t_lift_ms")) for c in made],  # type: ignore[dict-item]
        "_made": made,  # type: ignore[dict-item]
    }


POSITIONS = ("target_x_mm", "target_y_mm", "first_x_mm", "first_y_mm", "lift_x_mm", "lift_y_mm")


def slide_figures(s: Session, part: int, tag: str, choices: list[dict]) -> dict[str, float]:
    """The five numbers of the slide for one tag of parts 11 to 13 (W6 of the build's fifth round;
    SESSION.md), none of them in a rule: the share that slid over all the choices; over the choices made,
    the time the finger was down, and the distances in mm on the pad from the target's centre to the
    first touch and to the lift; and the touches begun too early to be a choice. The two distances are
    given only where a made choice has the positions (X8): a median of nothing would read as a perfect
    landing, so a session made before the positions were written has neither name."""
    made = [c for c in choices if c.get("chosen", "") != ""]
    placed = [c for c in made if all(name in c for name in POSITIONS)]
    target = lambda c: (num(c.get("target_x_mm")), num(c.get("target_y_mm")))  # noqa: E731
    figures = {
        f"{tag}_slid_share": share(sum(1 for c in choices if num(c.get("slid")) == 1), len(choices)),
        f"{tag}_held_median_ms": median([num(c.get("t_lift_ms")) - num(c.get("t_first_ms")) for c in made]),
    }
    if placed:
        figures[f"{tag}_landing_error_median_mm"] = median(
            [distance((num(c.get("first_x_mm")), num(c.get("first_y_mm"))), target(c)) for c in placed]
        )
        figures[f"{tag}_lift_error_median_mm"] = median(
            [distance((num(c.get("lift_x_mm")), num(c.get("lift_y_mm"))), target(c)) for c in placed]
        )
    figures[f"{tag}_early_touches"] = float(sum(1 for e in s.events("early_touch", part) if e.get("tag") == tag))
    return figures


def layout_value(s: Session, part: int, name: str, tag: str | None = None) -> float:
    found = [line for line in s.of("layout", part, tag) if name in line]
    if not found and tag is not None:
        found = [line for line in s.of("layout", part) if name in line]
    return num(found[-1].get(name)) if found else 0.0


def s011(s: Session):
    s.need_part(11)
    numbers: dict[str, float] = {}
    holds = True
    for tag in ("ring_min", "ring_full", "rows"):
        figures = choice_figures(s.of("choice", 11, tag), tag)
        numbers[f"{tag}_choices"] = figures[f"{tag}_choices"]
        numbers[f"{tag}_right"] = figures[f"{tag}_right"]
        numbers[f"{tag}_withdrawn"] = float(len(s.of("choice", 11, tag)) - len(figures["_made"]))
        numbers[f"{tag}_first_on_target_share"] = figures[f"{tag}_first_on_target_share"]
        numbers[f"{tag}_first_touch_median_ms"] = median(figures["_made_first"])
        numbers[f"{tag}_lift_median_ms"] = median(figures["_made_lift"])
        numbers[f"{tag}_lift_p90_ms"] = percentile(figures["_made_lift"], 90)
        numbers.update(slide_figures(s, 11, tag, s.of("choice", 11, tag)))
        holds = holds and share(int(numbers[f"{tag}_right"]), int(numbers[f"{tag}_choices"])) >= 0.95
        holds = holds and numbers[f"{tag}_lift_median_ms"] < 1500
    numbers["rows_place_height_pt"] = layout_value(s, 11, "row_height_pt", "rows")
    return ("holds" if holds else "fails"), numbers, []


def s012(s: Session):
    s.need_part(12)
    numbers: dict[str, float] = {}
    holds = True
    for tag in ("min", "full"):
        choices = s.of("choice", 12, tag)
        figures = choice_figures(choices, tag)
        numbers[f"{tag}_choices"] = figures[f"{tag}_choices"]
        numbers[f"{tag}_right"] = figures[f"{tag}_right"]
        numbers[f"{tag}_first_on_target_share"] = figures[f"{tag}_first_on_target_share"]
        numbers[f"{tag}_words_crossed_median"] = median([num(c.get("crossed")) for c in figures["_made"]])
        numbers[f"{tag}_time_median_ms"] = median(figures["_made_lift"])
        numbers[f"{tag}_time_p90_ms"] = percentile(figures["_made_lift"], 90)
        numbers[f"{tag}_char_height_pt"] = layout_value(s, 12, "char_height_pt", tag)
        # A word's width for each size, in place of the one of the form before (W6).
        numbers[f"{tag}_word_width_mm"] = layout_value(s, 12, "word_width_mm", tag)
        numbers.update(slide_figures(s, 12, tag, choices))
        holds = holds and share(int(numbers[f"{tag}_right"]), int(numbers[f"{tag}_choices"])) >= 0.9
        holds = holds and numbers[f"{tag}_time_median_ms"] < 3000
    faces = [str(line.get("face")) for line in s.of("layout", 12) if "face" in line]
    notes = [f"The paragraph was set in the face {faces[-1]}, as the page named it." if faces else "No face was named by the page."]
    return ("holds" if holds else "fails"), numbers, notes


def s013(s: Session):
    s.need_part(13)
    numbers: dict[str, float] = {}
    holds = True
    for tag in ("mm_small", "px_small", "mm_double", "px_double"):
        choices = s.of("choice", 13, tag)
        figures = choice_figures(choices, tag)
        numbers[f"{tag}_choices"] = figures[f"{tag}_choices"]
        numbers[f"{tag}_right"] = figures[f"{tag}_right"]
        numbers[f"{tag}_slid_share"] = share(sum(1 for c in choices if num(c.get("slid")) == 1), len(choices))
        numbers[f"{tag}_off_tiles_median"] = median([num(c.get("off_tiles")) for c in choices if "off_tiles" in c])
        numbers[f"{tag}_time_median_ms"] = median(figures["_made_lift"])
        numbers[f"{tag}_tile_side_mm"] = layout_value(s, 13, "tile_side_mm", tag)
        numbers[f"{tag}_stage_width_pt"] = layout_value(s, 13, "stage_width_pt", tag)
        numbers[f"{tag}_stage_height_pt"] = layout_value(s, 13, "stage_height_pt", tag)
        numbers.update(slide_figures(s, 13, tag, choices))
        if tag in ("mm_small", "px_small"):
            holds = holds and share(int(numbers[f"{tag}_right"]), int(numbers[f"{tag}_choices"])) >= 0.9
            holds = holds and numbers[f"{tag}_time_median_ms"] < 3000
    return ("holds" if holds else "fails"), numbers, []


def s014(s: Session):
    s.need_part(14)
    numbers: dict[str, float] = {}
    holds = True
    asked = [a.get("tag") for a in s.of("ask", 14)]
    for kind, counted in (("slide", "scroll"), ("pinch", "magnify")):
        for n in range(1, 100):
            tag = f"{kind}{n}"
            if tag not in asked:
                continue
            count = len(s.of(counted, 14, tag))
            numbers[f"{tag}_{counted}"] = float(count)
            holds = holds and count > 0
    numbers["scroll_after_lift"] = float(sum(1 for x in s.of("scroll", 14) if num(x.get("after_lift")) == 1))
    numbers["second_finger_cancels"] = float(sum(1 for t in s.of("touch", 14) if t.get("phase") == "cancel"))
    return ("holds" if holds else "fails"), numbers, []


def s015(s: Session):
    s.need_part(15)
    seen = s.answer("s015_seen")
    marks = s.of("mark", 15)
    begin = next((num(m.get("rx")) for m in marks if m.get("name") == "begin"), None)
    end = next((num(m.get("rx")) for m in reversed(marks) if m.get("name") == "end"), None)
    held_minutes = (end - begin) / 60000.0 if begin is not None and end is not None else 0.0
    pointers = [(num(p.get("x")), num(p.get("y"))) for p in s.of("pointer", 15)]
    minutes = set()
    if begin is not None:
        for t in s.of("touch", 15):
            rx = num(t.get("rx"))
            if rx >= begin and (end is None or rx <= end):
                minutes.add(int((rx - begin) // 60000))
    prompts = s.of("ask", 15, "prompt")
    # The ends not asked for, before the last `end` mark in the order of the reckoning, and after it (X5):
    # the page asks its question after the mark with the pad still held, and the idle minute, a guard that
    # stays, may end write mode while it waits. That end is no fault of the ten minutes and is outside the
    # rule. Where the part has no `end` mark, every end is before it.
    lines15 = [line for line in s.lines if line.get("part") == 15]
    end_at = max(
        (i for i, line in enumerate(lines15) if line.get("kind") == "mark" and line.get("name") == "end"), default=None
    )
    unasked_at = [
        (i, line) for i, line in enumerate(lines15)
        if line.get("kind") == "event" and line.get("name") == "write_mode_ended" and num(line.get("asked"), 1) == 0
    ]
    unasked = [line for i, line in unasked_at if end_at is None or i < end_at]
    after_end = [line for i, line in unasked_at if end_at is not None and i > end_at]
    numbers = {
        "minutes_held": held_minutes,
        "pointer_moved_max": moved_from_first(pointers),
        "minutes_with_touch": float(len(minutes)),
        "prompts_asked": float(len(prompts)),
        "prompts_answered": float(sum(1 for p in prompts if num(p.get("answered")) == 1)),
        "unasked_ends": float(len(unasked)),
        "ends_after_end_mark": float(len(after_end)),
        "pointer_seen": seen,
    }
    numbers["sightings"], sighted = sightings_of(s, 15)
    # Outside the rule (Z3): the readings of the hold's ten minutes, and the questions asked while the pad was held.
    numbers["pointer_readings"] = float(
        sum(1 for p in s.of("pointer", 15) if begin <= num(p.get("rx")) <= end) if begin is not None and end is not None else 0
    )
    numbers["questions_while_held"] = questions_while_held(s, 15)
    holds = (
        held_minutes >= 10
        and numbers["pointer_moved_max"] <= STILL_PT
        and not unasked
        and all(m in minutes for m in range(10))
        and seen == 0
    )
    notes = [f"Write mode ended without being asked, cause {e.get('cause')}." for e in unasked]
    notes += [
        f"After the end mark, while the question waited, write mode ended without being asked, cause {e.get('cause')}; "
        "this is outside the rule."
        for e in after_end
    ]
    return ("holds" if holds else "fails"), numbers, notes + sighted


KINDS16 = ("move", "resize", "full_in", "full_out")
KEY_HEARD_MS = 300.0  # a page's press of the same code within this long after the native key hears it


def s016(s: Session):
    s.need_part(16)
    # Four answers, one after each change, asked while the pad was still held (W7 of the build's fifth
    # round); the answer of the form before, `s016_flash`, is not read.
    flashes = {kind: s.answer(f"s016_flash_{kind}") for kind in KINDS16}
    numbers: dict[str, float] = {}
    holds = True
    for kind in KINDS16:
        asks = s.of("ask", 16, kind)
        readings = [p for p in s.of("pointer", 16, kind) if "cx" in p and "cy" in p]
        if not asks and not readings:
            continue
        # An arrival is an ask given a touch's number; a touch that answers no ask is apart.
        arrived = sum(1 for a in asks if num(a.get("stroke"), -1) != -1)
        asked_strokes = {a.get("stroke") for a in asks}
        unasked = sum(
            1 for t in s.of("touch", 16, kind) if t.get("phase") == "down" and t.get("stroke") not in asked_strokes
        )
        middle = lambda p: distance((num(p.get("x")), num(p.get("y"))), (num(p.get("cx")), num(p.get("cy"))))  # noqa: E731
        # The readings at the page's frames are outside the rule: between a change and the move that parks
        # the pointer again, it stands where it was parked before, hidden and detached.
        parked = [p for p in readings if num(p.get("per_frame")) != 1]
        frames = [p for p in readings if num(p.get("per_frame")) == 1]
        # From the change of the window to the first move that parked the pointer again, by the application's own
        # events (Z3 of round six; it was counted from the first reading at a frame, and so was 0 by construction).
        changed = next((e for e in s.events("window_changed", 16) if e.get("tag") == kind and e.get("change") == kind), None)
        reparked = next((e for e in s.events("reparked", 16) if e.get("tag") == kind), None)
        numbers[f"{kind}_asked"] = float(len(asks))
        numbers[f"{kind}_arrived"] = float(arrived)
        numbers[f"{kind}_unasked_touches"] = float(unasked)
        numbers[f"{kind}_parked_distance_pt"] = max((middle(p) for p in parked), default=0.0)
        numbers[f"{kind}_frame_distance_max_pt"] = max((middle(p) for p in frames), default=0.0)
        numbers[f"{kind}_frame_readings"] = float(len(frames))
        numbers[f"{kind}_frame_gap_max_ms"] = max(
            (num(b.get("rx")) - num(a.get("rx")) for a, b in zip(frames, frames[1:])), default=0.0
        )
        numbers[f"{kind}_reparked_ms"] = (
            num(reparked.get("rx")) - num(changed.get("rx")) if changed is not None and reparked is not None else -1.0
        )
        holds = holds and arrived >= len(asks) and arrived >= 1 and numbers[f"{kind}_parked_distance_pt"] <= STILL_PT
    unasked_ends = [e for e in s.events("write_mode_ended", 16) if num(e.get("asked"), 1) == 0]
    numbers["unasked_ends"] = float(len(unasked_ends))
    for kind in KINDS16:
        numbers[f"flash_{kind}"] = flashes[kind]
    numbers["pointer_flashed"] = 1.0 if any(value == 1 for value in flashes.values()) else 0.0
    numbers["sightings"], sighted = sightings_of(s, 16)
    unheard, after = keys_unheard_after_full_out(s)
    numbers["keys_unheard_after_full_out"] = float(unheard)
    numbers["keys_after_full_out"] = float(after)
    numbers["questions_while_held"] = questions_while_held(s, 16)
    holds = holds and numbers["pointer_flashed"] == 0
    notes = [f"Write mode ended without being asked, cause {e.get('cause')}." for e in unasked_ends]
    return ("holds" if holds else "fails"), numbers, notes + sighted


def keys_unheard_after_full_out(s: Session) -> tuple[int, int]:
    """The native key-downs of part 16 after the first exit from full screen that no press of the same
    code on the page follows within 300 ms (W7): the keys the web view did not hear; and the key-downs
    that count is over, heard or not (Z3 of round six)."""
    exits = [e for e in s.events("window_changed", 16) if e.get("change") == "full_out"]
    if not exits:
        return 0, 0
    out = num(exits[0].get("rx"))
    heard = [k for k in s.of("pagekey", 16) if num(k.get("down")) == 1]
    unheard = 0
    after = 0
    for key in s.of("nativekey", 16):
        rx = num(key.get("rx"))
        if num(key.get("repeat")) != 0 or rx <= out:
            continue
        after += 1
        if not any(k.get("code") == key.get("code") and rx <= num(k.get("rx")) <= rx + KEY_HEARD_MS for k in heard):
            unheard += 1
    return unheard, after


def s017(s: Session):
    s.need_part(17)
    # The time asleep by the clock that stops (Z2 of round six): from the last `will_sleep` of the part to
    # the first `did_wake` after it, the wall time between the two notices less what `rx`, which stands still
    # in sleep, ran between them. The wall time alone is how long the screen was dark: one pair of notices
    # can span several sleeps with dark wakes between.
    lines17 = [line for line in s.lines if line.get("part") == 17]
    sleeps = [i for i, line in enumerate(lines17) if line.get("kind") == "event" and line.get("name") == "will_sleep"]
    wake = None
    if sleeps:
        wake = next(
            (line for line in lines17[sleeps[-1] + 1:] if line.get("kind") == "event" and line.get("name") == "did_wake"),
            None,
        )
    if wake is None or "wall_ms" not in lines17[sleeps[-1]] or "wall_ms" not in wake:
        raise Missing("part 17 has no measure of the sleep")
    sleep = lines17[sleeps[-1]]
    between_s = (num(wake.get("wall_ms")) - num(sleep.get("wall_ms"))) / 1000.0
    asleep_s = between_s - (num(wake.get("rx")) - num(sleep.get("rx"))) / 1000.0
    seen = s.answer("s017_seen_moving")
    ended = any(e.get("cause") == "sleep" for e in s.events("write_mode_ended", 17))
    readings = [(num(p.get("x")), num(p.get("y"))) for p in s.of("pointer", 17, "wake")]
    arrived = bool(s.of("touch", 17, "retaken"))
    numbers = {
        "ended_at_sleep": 1.0 if ended else 0.0,
        "pointer_moved_after_wake": moved_from_first(readings),
        "seen_moving": seen,
        "touches_arrived": 1.0 if arrived else 0.0,
        "between_notices_s": between_s,
        "asleep_s": asleep_s,
    }
    holds = ended and numbers["pointer_moved_after_wake"] > STILL_PT and seen == 1 and arrived and asleep_s >= 1
    return ("holds" if holds else "fails"), numbers, ["Not tried: one unbroken sleep of a minute, standby, a closed lid."]


def s018(s: Session):
    s.need_part(18)
    lines18 = [line for line in s.lines if line.get("part") == 18]
    tags = {line.get("tag") for line in lines18}
    for planned in ("ring", "stroke"):
        if planned not in tags:
            raise Missing(f"no {planned} run of part 18 in the session")
    unplanned_events = s.events("crash_unplanned")
    unplanned = []
    for event in unplanned_events:
        tag = event.get("tag")
        if isinstance(tag, str) and tag not in unplanned:
            unplanned.append(tag)
    for tag in sorted(t for t in tags if isinstance(t, str) and t.startswith("unplanned")):
        if tag not in unplanned:
            unplanned.append(tag)
    numbers: dict[str, float] = {}
    holds = True
    for run in ["ring", "stroke", *unplanned]:
        answer_name = f"s018_{run}_seen_moving"
        planned = run in ("ring", "stroke")
        if planned:
            seen = s.answer(answer_name)
        readings = [p for p in s.of("pointer", 18, run)]
        helped = [e for e in s.events("watcher_helped", 18) if e.get("tag") == run]
        cut = num(helped[0].get("rx")) if helped else math.inf
        first = [(num(p.get("x")), num(p.get("y"))) for p in readings if num(p.get("rx")) < cut]
        second = [(num(p.get("x")), num(p.get("y"))) for p in readings if num(p.get("rx")) > cut]
        numbers[f"{run}_pointer_moved"] = moved_from_first(first)
        numbers[f"{run}_pointer_moved_after_help"] = moved_from_first(second)
        numbers[f"{run}_watcher_helped"] = 1.0 if helped else 0.0
        numbers[f"{run}_watcher_worked"] = 1.0 if helped and num(helped[0].get("worked")) == 1 else 0.0
        if planned:
            numbers[f"{run}_seen_moving"] = seen
            holds = holds and numbers[f"{run}_pointer_moved"] > STILL_PT and not helped and seen == 1
        elif answer_name in s.answers:
            numbers[f"{run}_seen_moving"] = num(s.answers[answer_name])
    numbers["unplanned_samples"] = float(len(unplanned_events))
    return ("holds" if holds else "fails"), numbers, []


# --------------------------------------------------------------------------------------------
# Statement 23, the brush (round seven; SESSION.md, the section of statement 23 and "The brush's width (N3, as round
# eight's R1 to R5 changed it)").

# The rule of the brush's width, written again from the form's words: the reckoning does not import the application's code.
BRUSH_STEP_CAP_MS = 50.0  # brush_step_cap_ms
BRUSH_FIRST_DT_MS = 8.0  # the first point's dt, which has no effect
FORCE_FULL = 120.0  # force_full as the part starts (R11); a point whose line has no `full` above 0 is reckoned at it
FORCE_FULLS = (120.0, 200.0, 320.0)  # the values the key F steps the force taken as full through (R2)
BRUSH_NO_FORCE = 0.6  # brush_no_force, a share and not a force
BRUSH_RISE_MS = 10.0  # brush_rise_ms
BRUSH_FALL_MS = 10.0  # brush_fall_ms, ends that thin
BRUSH_FALL_FULL_MS = 80.0  # brush_fall_ms, ends that stay full
BRUSH_SPEED_MS = 30.0  # brush_speed_ms
BRUSH_FAST = 250.0  # brush_fast, mm/s
BRUSH_GAMMA = 0.7  # the power the followed force share is raised to (round eight, R1)
BRUSH_HAIR_MM = 0.15  # the width of a touch with no force, in every weight
WEIGHT_2_HI_MM = 3.8  # the greatest width of weight 2, the start, which the width numbers are given at
FORCE_AT_FULL = 85.0  # force_at_full_share's bar: force_full of the first three sittings, kept so that sittings compare
G_WITHIN = 0.001  # a logged width within this of the rule's is no mismatch
INK_BAR_MS = 50.0  # `ink_bar_ms`, which statement 8's section gives ("The bar beside statement 8")
FORCE_SHARE_LEAST = 0.95
KEPT_STROKES_LEAST = 20  # N13: the eight characters hold 33 strokes as printed
BRUSH_PART = 19


def brush_follow(f: float, raw: float, dt: float, fall_ms: float) -> float:
    """Rule 3: `F` one step toward the raw share, at the rise above it and at `fall_ms` below; equal, unchanged."""
    if raw > f:
        tau = BRUSH_RISE_MS
    elif raw < f:
        tau = fall_ms
    else:
        return f
    return f + (1.0 - math.exp(-dt / tau)) * (raw - f)


def brush_widths(points: list[tuple[float, float, float, float | None, float]]) -> list[tuple[float, float]]:
    """The rule of the brush's width over the points of one stroke in order, each (t in ms, x and y in mm, force or None,
    the force taken as full at that point): (g, g_full) of each point."""
    # Rule 2: the raw share, over the point's own `full`; a point with no force takes the last force the stroke had, over its
    # own `full`, or 0.6 where the stroke has had none; the first point takes the second's once there is one.
    raws: list[float] = []
    last: float | None = None
    for _, _, _, force, full_at in points:
        if force is not None:
            last = force
        raws.append(BRUSH_NO_FORCE if last is None else min(1.0, last / full_at))
    if len(raws) >= 2:
        raws[0] = raws[1]
    out: list[tuple[float, float]] = []
    thin = full = speed = 0.0
    for index, (t, x, y, _, _) in enumerate(points):
        raw = raws[index]
        if index == 0:
            # Nothing is followed at the first point (rule 1: its dt, BRUSH_FIRST_DT_MS, has no effect).
            thin = full = raw
            speed = 0.0
        else:
            before_t, before_x, before_y, _, _ = points[index - 1]
            gap = t - before_t
            dt = min(gap, BRUSH_STEP_CAP_MS)  # rule 1
            thin = brush_follow(thin, raw, dt, BRUSH_FALL_MS)  # rule 3, side by side
            full = brush_follow(full, raw, dt, BRUSH_FALL_FULL_MS)
            v = math.hypot(x - before_x, y - before_y) / gap * 1000.0 if gap > 0 else 0.0  # rule 4, uncapped time
            speed += (1.0 - math.exp(-dt / BRUSH_SPEED_MS)) * (v - speed)  # over the capped dt
        slow = 1.0 - 0.4 * min(1.0, speed / BRUSH_FAST)
        out.append((thin**BRUSH_GAMMA * slow, full**BRUSH_GAMMA * slow))  # rule 5: no floor, a share of 0 is a g of 0
    return out


def brush_mismatches(groups: list[list[Sample]]) -> int:
    """`g_mismatch` over groups of samples, each the points of one stroke in the order of the reckoning: the points whose
    logged `g` or `g_full` is missing, no number, or off the rule's by more than 0.001, or whose `full` is missing, no
    number or not above 0 (reckoned at FORCE_FULL, 120, the part's start), each counted once."""
    mismatch = 0
    for samples in groups:
        fulls = [logged_full(x.line) for x in samples]
        rule = brush_widths([
            (x.t, x.at[0], x.at[1], logged_force(x.line), FORCE_FULL if full_at is None else full_at)
            for x, full_at in zip(samples, fulls)
        ])
        for sample, full_at, (g, g_full) in zip(samples, fulls, rule):
            logged = (logged_width(sample.line, "g"), logged_width(sample.line, "g_full"))
            if (
                full_at is None or logged[0] is None or logged[1] is None
                or abs(logged[0] - g) > G_WITHIN or abs(logged[1] - g_full) > G_WITHIN
            ):
                mismatch += 1
    return mismatch


def logged_force(line: dict) -> float | None:
    """A `brush` line's force: None for the log's -1."""
    force = num(line.get("force"), -1.0)
    return None if force == -1 else force


def logged_full(line: dict) -> float | None:
    """A line's `full`, the force taken as full at its point, where it is a number above 0; None where it is missing, no
    number, or not above 0."""
    value = line.get("full")
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        return None
    return float(value)


def logged_width(line: dict, name: str) -> float | None:
    """A `brush` line's `g` or `g_full` where it is a number; None where it is missing or no number."""
    value = line.get(name)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return None
    return float(value)


def s023(s: Session):
    s.need_part(BRUSH_PART)
    lag = s.answer("s023_lag")
    right = s.answer("s023_right")
    seen = s.answer("s023_seen")
    kept = s.of("brush_kept", BRUSH_PART)
    strokes_kept = sum(num(line.get("strokes")) for line in kept)
    if strokes_kept < KEPT_STROKES_LEAST:
        raise Missing(f"part {BRUSH_PART} kept fewer than {KEPT_STROKES_LEAST} pen strokes")
    brush = s.of("brush", BRUSH_PART)
    inks = s.of("ink", BRUSH_PART)
    # N12: a part that painted under nine tenths of the points it drew gives no verdict (in whole numbers, so that nine
    # tenths exactly is enough; a part with no `brush` line is not `none` for this).
    if 10 * len(inks) < 9 * len(brush):
        raise Missing(f"part {BRUSH_PART} painted fewer points than it drew")
    grouped = strokes(s, brush)
    # The page's redraw at each press of F (R2): its `brush_redrawn` lines, grouped by (`redraw`, `stroke`) so that each
    # press is a fresh reckoning of every stroke on the stage. They are no point of the part and are in no other number.
    redrawn = s.of("brush_redrawn", BRUSH_PART)
    redraws: OrderedDict[object, list[Sample]] = OrderedDict()
    for line in redrawn:
        redraws.setdefault((line.get("redraw"), line.get("stroke")), []).append(Sample(line, s.mm(line)))
    # The rule written again over the points of each group, in the order of the reckoning, from the logged t, x and y in
    # mm, force and full (`brush_mismatches`): the application's `brush` lines and the page's `brush_redrawn` lines.
    mismatch = brush_mismatches([*grouped.values(), *redraws.values()])
    moving = [x for samples in grouped.values() for x in samples if x.moves]
    forces = [f for f in (logged_force(x.line) for x in moving) if f is not None]
    force_share = share(len(forces), len(moving))
    rust = [num(i.get("frame")) - num(i.get("rx")) for i in inks]
    # N12: the frames that stand before their point's receipt, as a wrong clock offset would give (equal is not before).
    before_receipt = sum(1 for i in inks if num(i.get("frame")) < num(i.get("rx")))
    frames = sorted({num(i.get("frame")) for i in inks})
    gaps = [b - a for a, b in zip(frames, frames[1:])]
    # The middle width at weight 2 with thinning ends (round eight, R1: the hair and the weight's greatest width).
    widths = [
        BRUSH_HAIR_MM + (WEIGHT_2_HI_MM - BRUSH_HAIR_MM) * num(samples[len(samples) // 2].line.get("g"))
        for samples in grouped.values() if len(samples) >= 3
    ]
    clicked = {
        line.get("stroke") for line in s.of("pressure", BRUSH_PART)
        if num(line.get("stage")) >= 1 and line.get("stroke") != -1
    }
    per_scan: dict[object, int] = {}
    for line in s.of("contact", BRUSH_PART):
        per_scan[line.get("scan")] = per_scan.get(line.get("scan"), 0) + 1
    weights = {w: sum(1 for line in kept if num(line.get("weight")) == w) for w in (1, 2, 3)}
    ends = {e: sum(1 for line in kept if line.get("ends") == e) for e in ("thin", "full")}
    # R6: the steps that ended on each force taken as full; a line with another `full`, or none, is in none of the three.
    fulls = {f: sum(1 for line in kept if logged_full(line) == f) for f in FORCE_FULLS}
    ages = [num(line.get("age_ms")) for line in brush if num(line.get("age_ms"), -1.0) != -1]
    dists = [num(line.get("dist_mm")) for line in brush if num(line.get("dist_mm"), -1.0) != -1]
    numbers = {
        "force_share": force_share,
        "ink_median_ms": median(rust),
        "ink_p95_ms": percentile(rust, 95),
        "lag_seen": lag,
        "g_mismatch": float(mismatch),
        "strokes_kept": strokes_kept,
        "characters_kept": float(sum(1 for line in kept if num(line.get("strokes")) >= 1)),
        "brush_points": float(len(brush)),
        "brush_strokes": float(len({line.get("stroke") for line in brush})),
        "kept_weight_1": float(weights[1]),
        "kept_weight_2": float(weights[2]),
        "kept_weight_3": float(weights[3]),
        "kept_ends_thin": float(ends["thin"]),
        "kept_ends_full": float(ends["full"]),
        "kept_full_120": float(fulls[120.0]),
        "kept_full_200": float(fulls[200.0]),
        "kept_full_320": float(fulls[320.0]),
        "redrawn_points": float(len(redrawn)),
        "right": right,
        "seen": seen,
        "force_median": median(forces),
        "force_p90": percentile(forces, 90),
        "force_p95": percentile(forces, 95),
        "force_max": max(forces, default=0.0),
        "force_at_full_share": share(sum(1 for f in forces if f >= FORCE_AT_FULL), len(forces)),
        "click_strokes": float(len(clicked)),
        "age_ms_median": median(ages),
        "dist_mm_median": median(dists),
        "width_median_mm": median(widths),
        "width_p05_mm": percentile(widths, 5),
        "width_p95_mm": percentile(widths, 95),
        "frame_ms_median": median(gaps),
        "second_contact_scans": float(sum(1 for count in per_scan.values() if count >= 2)),
        "ink_points": float(len(inks)),
        "ink_before_receipt": float(before_receipt),
    }
    holds = (
        force_share >= FORCE_SHARE_LEAST and numbers["ink_p95_ms"] <= INK_BAR_MS and lag == 0 and mismatch == 0
        and 100 * before_receipt <= len(inks)  # N12: not more than one in a hundred before its receipt
    )
    notes = []
    if kept:
        weight = max((1, 2, 3), key=lambda w: (weights[w], -w))
        end = "full" if ends["full"] > ends["thin"] else "thin"
        notes.append(f"The weight kept most often was {weight} and the ends kept most often were {end}.")
    if any(fulls.values()):
        full_most = max(FORCE_FULLS, key=lambda f: (fulls[f], -f))  # the least on a tie
        notes.append(f"The force taken as full kept most often was {full_most:g}.")
    return ("holds" if holds else "fails"), numbers, notes


# Each statement with its number: 1 to 18, then 23 (statements 19 to 22 are about the reckoning and the harness).
STATEMENTS = [
    (1, s001), (2, s002), (3, s003), (4, s004), (5, s005), (6, s006), (7, s007), (8, s008), (9, s009), (10, s010),
    (11, s011), (12, s012), (13, s013), (14, s014), (15, s015), (16, s016), (17, s017), (18, s018), (23, s023),
]


def clean(numbers: dict) -> dict[str, float]:
    """Flat numbers alone: names that start with '_' are working values and are left out."""
    out = {}
    for name, value in numbers.items():
        if name.startswith("_"):
            continue
        value = float(value)
        out[name] = value if math.isfinite(value) else 0.0
    return out


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: reckon.py <session folder> <results folder>", file=sys.stderr)
        return 2
    folder, results = Path(argv[1]), Path(argv[2])
    try:
        session = Session(folder)
    except Unreadable as error:
        print(f"reckon.py: {error}", file=sys.stderr)
        return 2
    if not session.rehearsal:
        results.mkdir(parents=True, exist_ok=True)
        # The results folder holds one run (Z5 of round six, N1 of round seven): a statement that gives `none` leaves no
        # file of an earlier run. The files of the statements reckoned, 1 to 18 and 23, alone are removed, and nothing else.
        for number, _ in STATEMENTS:
            stale = results / f"s{number:03d}.json"
            if stale.is_file() or stale.is_symlink():
                stale.unlink()
    for number, statement in STATEMENTS:
        try:
            verdict, numbers, notes = statement(session)
        except Missing as why:
            print(f"s{number:03d} none: {why}")
            continue
        notes = list(notes)
        if session.dirty:
            notes.append(DIRTY_NOTE)
        result = {
            "unit": UNIT,
            "statement": number,
            "verdict": verdict,
            "commit": session.commit,
            "numbers": clean(numbers),
            "note": " ".join(notes),
        }
        if not session.rehearsal:
            (results / f"s{number:03d}.json").write_text(json.dumps(result, indent=2) + "\n")
        print(f"s{number:03d} {verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
