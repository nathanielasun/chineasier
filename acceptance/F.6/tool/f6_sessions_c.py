"""Made-up sessions of round 5c, and of all three rounds, in the form of `harness/F.6/SESSION.md`.

Standard library alone. A session of 5c is a dict of parts, as `f6_sessions.good()` and `f6_sessions_b.good_b()` are,
so that a test may take a part away, put another in its place or change one line. A part named `PAD` is no part of
`session.log`: it is the session's `pad.jsonl`, a list of objects, which statement 18 reads. Every number that a test
expects of these sessions is worked out by hand and written where it is used; the comments here say how they came about.
"""

from __future__ import annotations

from f6_sessions import ATLAS, COMMIT, FACE, POWER, fields, fmt, frame, good, leg_line
from f6_sessions_b import (
    ATLAS_B,
    INDEX,
    KEPT,
    PAD_OFF,
    PAD_ON,
    family_leg,
    far_lights,
    held,
    leg_b,
    max_lights,
    near_lights,
)
from f6_sessions_b import scripted as scripted_both

COMMIT_C = "c0ffee01c0ffee01c0ffee01c0ffee01c0ffee01"
STAMP_C = "2026-12-22T10-30-00Z"
STAMP_ALL = "2026-12-22T11-00-00Z-scripted"
PAD = "pad.jsonl"  # the key of a session's `pad.jsonl` among its parts
KEPT_LINE_C = (
    "kept read_low=5.25 read_high=7 height=0.8 unmet=0.3 marks_low=3.5 marks_high=5.25 p_far=3.5 "
    "family_rest_ms=150 fade_ms=150"
)
TRACKPAD = "trackpad force_suppressed=0 actuate_detents=1 actuation_strength=none first_click_threshold=0"
TRIAL_PAD = [
    "pad on=1 cause=key trial=1 at=none",
    "pad on=0 cause=trial trial=1 at=none",
    "answer name=trial_vanished value=1",
    "answer name=trial_back value=1",
]


# ---------------------------------------------------------------------------------------
# The families' legs: 5b's, on the rest of 150, and the long one
# ---------------------------------------------------------------------------------------


def family_c(name: str, lights: list, p: object, over: dict | None = None, by: str = "script") -> list[str]:
    """`family_leg` of 5b with the rest of 150 ms that round 5c's `family` lines say."""
    lines = family_leg(name, lights, p=p, over=over, by=by)
    return [x.replace(" rest_ms=180 ", " rest_ms=150 ") if x.startswith("family ") else x for x in lines]


# Thirty lightings of the family nearest a hundred words, each 1,300 ms after the one before: the seventh
# (k = 6) arrives in 170 ms in ten frames of 17, the others in 160 ms in ten frames of 16. So each lighting has
# ten arrival frames (300 within arrivals) and one frame in which it was built (30 outside), arrive_max 170.
# `LONG_OVER` adds a frame of 21 ms inside the fourth arrival (lit_at 4,080; the frame at 4,112 is its second)
# and a frame of 25 ms outside every arrival (4,880): one lost frame within, one outside; the frames outside are
# the 30 built frames and the 25 ms one, 31.
LONG_LIT = [180 + 1300 * k for k in range(30)]
LONG_OVER = {4112: 21, 4880: 25}


def long_lights() -> list:
    return [(at, 170 if k == 6 else 160, 17 if k == 6 else 16, 100, 2.5) for k, at in enumerate(LONG_LIT)]


def long_leg(over: dict | None = None) -> list[str]:
    return family_c("family-long", long_lights(), p=0.697, over=LONG_OVER if over is None else over)


# ---------------------------------------------------------------------------------------
# The named tiles of 5c: two rings
# ---------------------------------------------------------------------------------------

MM_W = {1: 1.44, 2: 2.15, 3: 2.87}


def ring_rows(leg: int = 1, **changes: object) -> list[dict[str, object]]:
    """Twenty choices of one of the two ring legs (`leg` 1 or 2), as the good session has them. The odd n are the
    heavy ring's and the even n the thin ring's. Every choice ends at a lift. Heavy: chars 2 where n % 4 is 1 and 1
    where it is 3 (ten of each over the two legs); thin: chars 2 where n % 4 is 2 and 3 where it is 0. The wrong
    choices: the heavy n=7 of the first leg, the thin n=4 of the first leg and n=6 of the second (heavy right 19 of
    20, thin 18 of 20). time_ms is 1,000 + 100 n in the first leg and 1,050 + 100 n in the second; the look
    (first_at - shown_at) is 400 + 10 n for a heavy tile and 600 + 10 n for a thin one; the heavy ones slid (a share
    of 1) and the thin ones did not (0); off_units is n and off_mm 0.7 n. A keyword is a field, a number or a list
    of twenty."""
    rows = []
    for n in range(1, 21):
        heavy = n % 2 == 1
        chars = (2 if n % 4 == 1 else 1) if heavy else (2 if n % 4 == 2 else 3)
        wrong = (leg == 1 and n in (7, 4)) or (leg == 2 and n == 6)
        rows.append(
            dict(
                ring="heavy" if heavy else "thin",
                chars=chars,
                w=chars + 1,
                mm_w=MM_W[chars],
                mm_h=1.44,
                how="lift",
                right=0 if wrong else 1,
                time_ms=1000 + 50 * (leg - 1) + 100 * n,
                look=(400 if heavy else 600) + 10 * n,
                slid=1 if heavy else 0,
                off_units=n,
                off_mm=round(0.7 * n, 1),
            )
        )
    for key, value in changes.items():
        for index, row in enumerate(rows):
            row[key] = value[index] if isinstance(value, list) else value
    return rows


def named_c(name: str, rows: list[dict[str, object]], *, taps: object = 0, p: object = 6.125, early: int = 1) -> list[str]:
    """A named leg of round 5c: the lines `f6_sessions_b.named_leg` writes, with each target's `ring` and each choice's
    `ring` and `taps`, and the look of each choice (`first_at` is `shown_at` plus `look`, `end_at` is `shown_at` plus
    `time_ms`). A `how=cancel` row selects nothing."""
    out = leg_b(name, [16] * 40, sheet="mid", hand=1, secs=0, p_from=p, p_to=p, p=p, plates=13000)
    if name == "named-taps":
        out.append(f"taps form={taps} slow_ms=100 gap_ms=60 stops=0 main=alignment soft=levelChange at=0 by=start")
    base = {"named-rings-1": 800000, "named-rings-2": 1600000, "named-taps": 2400000}[name]
    for n, row in enumerate(rows, 1):
        shown = base + 10000 * n
        target = f"w{base // 100000}{n:04d}"
        out.append(
            f"target n={n} leg={name} tile={target} chars={row['chars']} w={row['w']} h=2 mm_w={fmt(row['mm_w'])} "
            f"mm_h={fmt(row['mm_h'])} shown_at={shown}.0 p={fmt(p)} ring={row['ring']}"
        )
        if n <= early:
            out.append(f"early-touch n={n} leg={name} down_at={shown + 150}.0 shown_at={shown}.0 why=soon")
        cancel = row["how"] == "cancel"
        selected = "none" if cancel else (target if row["right"] else f"w9{n:04d}")
        out.append(
            f"choice n={n} leg={name} target={target} selected={selected} right={row['right']} how={row['how']} "
            f"shown_at={shown}.0 first_at={shown + int(row['look'])}.0 end_at={shown + int(float(row['time_ms']))}.0 "
            f"time_ms={fmt(row['time_ms'])} slid={row['slid']} first=w0{n:04d} off_units={fmt(row['off_units'])} "
            f"off_mm={fmt(row['off_mm'])} p={fmt(p)} ring={row['ring']} taps={row.get('taps', taps)}"
        )
    return out


def taps_named_rows() -> list[dict[str, object]]:
    """The twenty heavy choices of `named-taps`: chars 1, 1.44 mm wide, time_ms 1,000 + 50 n (median over twenty
    (1,500 + 1,550) / 2 = 1,525), a look of 300, so a slide of time_ms - 300 (median 1,225), the first ten not
    slid and the last ten slid (0.5), off_units n (10.5), off_mm 0.5 n (5.25), every one right but the twentieth."""
    rows = []
    for n in range(1, 21):
        rows.append(
            dict(ring="heavy", chars=1, w=2, mm_w=1.44, mm_h=1.44, how="lift", right=0 if n == 20 else 1,
                 time_ms=1000 + 50 * n, look=300, slid=0 if n <= 10 else 1, off_units=n, off_mm=round(0.5 * n, 1), taps=1)
        )  # fmt: skip
    return rows


# ---------------------------------------------------------------------------------------
# Part 3: the probes of the free stretch and the held one, with the trackpad's own log
# ---------------------------------------------------------------------------------------

FREE_BASE = 7_000_000.0
HELD_BASE = 9_000_000.0
# The six taps of the held stretch, 3,000 ms apart from 3,000 ms after the base: (offset, made, held, touches, call_us).
HELD_TAPS = [(3000 * k, 1, 1, 1, 87) for k in range(1, 7)]
# Their presses: 400, 600, 800, 1,000 and 1,200 ms after the first five (matched), none after the sixth, and one that
# comes 1,400 ms after the second tap's press, at 8,200, between the second tap's 1,500 ms (ended at 7,500) and the
# third tap (9,000): the one stray.
HELD_PRESSES = [3400, 6600, 8200, 9800, 13000, 16200]
FREE_TAPS = [(o, 1, 0, 0, 412 if k == 0 else 90) for k, o in enumerate((2000, 4500, 7000, 9500, 12000, 14500))]
# Four of them are pressed after (400 ms each), and a second press 1,000 ms after the fourth's first, within its
# 1,500 ms, is the stray: free_taps 6, matched 4, strays 1.
FREE_PRESSES = [2400, 4900, 7400, 9900, 10500]


def probe_leg(name: str, base: float, taps: list[tuple], presses: list[int], *, seq0: int = 1, secs: int) -> list[str]:
    """A probe leg's lines, in the order of their times: its `leg` line and frames, each `tap` line (written at its
    `rx`) and each `press` line (at its `at`). A tap is `(offset, made, held, touches, call_us)`, a press an offset."""
    out = leg_b(name, [16] * 10, sheet="mid", hand=1, secs=secs, p_from=12, p_to=12, p=12)
    events: list[tuple[float, str]] = []
    for k, (off, made, is_held, touches, call_us) in enumerate(taps):
        rx = base + off
        events.append(
            (
                rx,
                f"tap seq={seq0 + k} leg={name} cause=probe pattern=alignment n={k + 1} kind=none run=none made={made} "
                f"why={'made' if made else 'no_pad'} rx={rx} touch_at=none late_ms=none call_us={call_us} held={is_held} "
                f"touches={touches}",
            )
        )
    for off in presses:
        events.append((base + off, f"press at={base + off} leg={name} key=Space"))
    out += [line for _, line in sorted(events, key=lambda e: e[0])]
    return out


def held_pad(
    after: tuple[int, ...] = (2, 4),
    before: tuple[int, ...] = (5,),
    clicks: tuple[float, ...] = (3500,),
    pressure_after: tuple[int, ...] = (1, 3),
    pressure_before: tuple[int, ...] = (6,),
    taps: list[tuple] | None = None,
    quiet_begins: tuple[int, ...] = (),
) -> list[dict]:
    """`pad.jsonl` as the held stretch leaves it, on a trackpad of 160 by 100 mm (the `device` line, which has no
    `part` and no `tag`, stands first). The finger that rests (stroke 7) is down at (0.5, 0.5) from 500 ms and moves
    only at the windows named: `after` are the numbers of the taps (1 to 6) in whose window after (100 ms from its
    `rx`) it moves 0.4 mm, by a line 50 ms after the tap, along x (0.0025 of 160 mm, to the right and to the left in
    turn) and `before` those in whose window before (from 700 to 600 ms before the tap) it moves 0.4 mm, by a line 650
    ms before the tap, along y (0.004 of 100 mm). Each line is one move from the line before it. `clicks` are offsets
    of `click` lines, `pressure_after` and `pressure_before` the taps by whose windows a `pressure` line stands (20 ms
    after the tap, and 650 ms before it). `quiet_begins` are taps in whose window after a second finger (stroke 9)
    begins at (0.3, 0.3) 20 ms after the tap and moves 0.1 mm (x by 0.000625) 60 ms after it."""
    taps = HELD_TAPS if taps is None else taps
    rx = {k: HELD_BASE + off for k, (off, *_rest) in enumerate(taps, 1)}
    tag = {"part": 3, "tag": "taps-held"}
    out: list[dict] = [
        {"kind": "device", "t": HELD_BASE - 1000, "rx": HELD_BASE - 1000, "path": "documented", "width_mm": 160.0,
         "height_mm": 100.0, "width_pt": 453.6, "height_pt": 283.5},
    ]  # fmt: skip
    moves: list[tuple[float, str, int]] = []
    for k in after:
        moves.append((rx[k] + 50, "x", k))
    for k in before:
        moves.append((rx[k] - 650, "y", k))
    moves.sort()
    x, y, sign = 0.5, 0.5, 1
    lines: list[tuple[float, dict]] = [
        (HELD_BASE + 500, {"kind": "touch", "phase": "began", "stroke": 7, "x": x, "y": y, "resting": 1, "fingers": 1, "pen": 0, **tag})
    ]  # fmt: skip
    for at, axis, _ in moves:
        if axis == "x":
            x += sign * 0.0025
            sign = -sign
        else:
            y += 0.004
        lines.append((at, {"kind": "touch", "phase": "moved", "stroke": 7, "x": round(x, 6), "y": round(y, 6), "resting": 1, "fingers": 1, "pen": 0, **tag}))  # fmt: skip
    for k in quiet_begins:
        lines.append((rx[k] + 20, {"kind": "touch", "phase": "began", "stroke": 9, "x": 0.3, "y": 0.3, "resting": 0, "fingers": 2, "pen": 0, **tag}))  # fmt: skip
        lines.append((rx[k] + 60, {"kind": "touch", "phase": "moved", "stroke": 9, "x": 0.300625, "y": 0.3, "resting": 0, "fingers": 2, "pen": 0, **tag}))  # fmt: skip
    for off in clicks:
        lines.append((HELD_BASE + off, {"kind": "click", "edge": "down", "stroke": 7, "stage": 1, **tag}))
    for k in pressure_after:
        lines.append((rx[k] + 20, {"kind": "pressure", "stroke": 7, "value": 0.4, "stage": 1, **tag}))
    for k in pressure_before:
        lines.append((rx[k] - 650, {"kind": "pressure", "stroke": 7, "value": 0.4, "stage": 1, **tag}))
    for k, (off, made, is_held, touches, call_us) in enumerate(taps, 1):
        lines.append((rx[k], {"kind": "tap", "seq": k, "pattern": "alignment", "cause": "probe", "touch_at": None,
                              "made": made, "why": "made" if made else "no_pad", "call_us": call_us, "held": is_held,
                              "touches": touches, **tag}))  # fmt: skip
    for at, line in sorted(lines, key=lambda e: e[0]):
        out.append({**{"kind": line["kind"], "t": at, "rx": at}, **{k: v for k, v in line.items() if k != "kind"}})
    return out


# ---------------------------------------------------------------------------------------
# Part 4: the leg `owner-taps`
# ---------------------------------------------------------------------------------------

OWNER_BASE = 50_000_000.0  # the application's clock at the leg's first frame


def num(value: object) -> str:
    return "none" if value is None else fmt(value)


def pass_line(seq: object, at: float, leg: str, sheet: str, tile: str, frm: str, by: str, stood: object, since: object,
              frame_no: int, form: int, slow_ms: int, gap_ms: int, tap: str, why: str, p: object = 6.125) -> str:  # fmt: skip
    return (
        f"pass seq={seq} at={fmt(at)} touch_at={OWNER_BASE + at} leg={leg} sheet={sheet} tile={tile} from={frm} by={by} "
        f"stood={num(stood)} since_tap={num(since)} frame={frame_no} form={form} slow_ms={slow_ms} gap_ms={gap_ms} "
        f"tap={tap} why={why} p={fmt(p)}"
    )


def owner_taps_lines(seq0: int = 15) -> list[str]:
    """`owner-taps` as the good session has it, in page time. The leg opens in form 1 and has three `taps` lines of
    form changes and one of the key S:

    - form 1 from 0 to 8,000 ms: three passings on `full` at 2,000 (a `down`), 2,300 and 2,600 (stood 300), each
      tapped (the first three seq, from `seq0`);
    - form 3 from 8,000 to 16,000 ms (gap 60): four passings, at 9,000 (a `down`, tapped, since_tap 6,400), 9,020
      (stood 20, since_tap 20: `gap`), 9,500 (stood 480, since_tap 500: tapped) and 9,530 (stood 30, since_tap 30: `gap`);
      two taps made;
    - form 2 from 16,000 ms, slow_ms 100, and from 16,500 the stops on (the key S): twenty-five passings, fifteen on
      `full` at 17,000 + 1,400 i (i from 0 to 14, but the eleventh, i = 10, 80 ms after the tenth, a move back to the
      tile the tenth came from: a passing back) and ten on `mid` after the `show` line at 40,000, at 41,000 + 1,400 j; i = 0, i = 12
      and j = 0 are `down`s (stood none); i = 5 stood 30 and i = 10 stood 80 (both `soft`), all the others stood 300
      (`main`). Three stops between them, `near` at 25,000, `far` at 26,000 and `edge` at 27,000, each tapped.

    Frame numbers are unique over the leg's asks. A tap line follows each ask, `made=1`, late 3.0 ms for a tile and 4.0
    for a stop but one tile tap of 9.5, `call_us` 87 but one of 412. A hundred frames at 600 ms from 600 to 60,000: the
    frames from the tenth to the twenty-ninth (twenty) have `taps=1`, of which the twelfth and the twentieth are of 21
    ms, and the fiftieth, with none, is of 25 ms. The answers: `tap_form` 2, `tap_value` 100, `stop_taps` 1, `tap_late`
    0, `tap_too_many` 0, `fast_softer` 1, `tap_heard` 0 and `keep_stop_taps` 1."""
    out = [leg_line("owner-taps", sheet="full", hand=1, secs=180, p_from=6.125, p_to=48, **KEPT) + " form=1 slow_ms=100 gap_ms=60 stops=0"]
    over = {12: 21, 20: 21, 50: 25}
    for i in range(1, 101):
        out.append(frame(600 * i, over.get(i, 16), p=6.125, taps=1 if 10 <= i <= 29 else 0))
    out.append("show sheet=full at=0 p=6.125")
    out.append("taps form=1 slow_ms=100 gap_ms=60 stops=0 main=alignment soft=levelChange at=0 by=start")
    asks: list[dict] = []
    fresh = 51000  # the next tile no pass has named
    named: dict[str, int] = {}

    def ask(at: float, sheet: str, form: int, by: str, stood: object, tap: str, why: str, tile_id: int | None = None, key: str = "") -> None:
        nonlocal fresh
        if tile_id is None:
            fresh += 1
            tile_id = fresh
        named[key or str(len(asks))] = tile_id
        asks.append(dict(at=at, kind="pass", sheet=sheet, form=form, by=by, stood=stood, tap=tap, why=why, tile=tile_id))

    for at, by, stood in ((2000, "down", None), (2300, "move", 300), (2600, "move", 300)):
        ask(at, "full", 1, by, stood, "main", "tapped")
    asks.append(dict(at=8000, kind="taps", form=3, slow=100, stops=0))
    ask(9000, "full", 3, "down", None, "main", "tapped")
    ask(9020, "full", 3, "move", 20, "none", "gap")
    ask(9500, "full", 3, "move", 480, "main", "tapped")
    ask(9530, "full", 3, "move", 30, "none", "gap")
    asks.append(dict(at=16000, kind="taps", form=2, slow=100, stops=0))
    asks.append(dict(at=16500, kind="taps", form=2, slow=100, stops=1))
    for i in range(15):
        at = 17000 + 1400 * i
        by, stood, tap = ("down", None, "main") if i in (0, 12) else ("move", 300, "main")
        if i == 5:
            stood, tap = 30, "soft"
        if i == 10:
            at, stood, tap = 17000 + 1400 * 9 + 80, 80, "soft"
        ask(at, "full", 2, by, stood, tap, "tapped", tile_id=named["full8"] if i == 10 else None, key=f"full{i}")
    asks.append(dict(at=25000, kind="stop", stop="near"))
    asks.append(dict(at=26000, kind="stop", stop="far"))
    asks.append(dict(at=27000, kind="stop", stop="edge"))
    asks.append(dict(at=40000, kind="show"))
    for j in range(10):
        ask(41000 + 1400 * j, "mid", 2, "down" if j == 0 else "move", None if j == 0 else 300, "main", "tapped")
    asks.sort(key=lambda a: a["at"])
    seq, frame_no, last_ask, previous_tile = seq0 - 1, 100, None, "none"
    late_tile = 20  # the twentieth tile tap, by order, is the one of 9.5 ms
    tile_taps = 0
    for a in asks:
        if a["kind"] == "taps":
            out.append(
                f"taps form={a['form']} slow_ms={a['slow']} gap_ms=60 stops={a['stops']} main=alignment soft=levelChange "
                f"at={a['at']} by=key"
            )
            continue
        if a["kind"] == "show":
            out.append("show sheet=mid at=40000 p=6.125")
            previous_tile = "none"
            continue
        touch_at = OWNER_BASE + a["at"]
        frame_no += 10
        if a["kind"] == "stop":
            seq += 1
            out.append(
                f"stop kind={a['stop']} seq={seq} at={a['at']} touch_at={touch_at} leg=owner-taps frame={frame_no} form=2 "
                f"stops=1 tap=main why=tapped p=6.125"
            )
            out.append(
                f"tap seq={seq} leg=owner-taps cause=stop pattern=alignment n=none kind=none run=none made=1 why=made "
                f"rx={touch_at + 4.0} touch_at={touch_at} late_ms=4 call_us=87 held=1 touches=1"
            )
            last_ask = touch_at
            continue
        asked = a["tap"] != "none"
        since = None if last_ask is None else touch_at - last_ask
        pseq = "none"
        if asked:
            seq += 1
            pseq = seq
            last_ask = touch_at
        slow = 100
        out.append(
            pass_line(pseq, a["at"], "owner-taps", a["sheet"], f"w{a['tile']}", previous_tile, a["by"], a["stood"], since,
                      frame_no, a["form"], slow, 60, a["tap"], a["why"])  # fmt: skip
        )
        previous_tile = f"w{a['tile']}"
        if asked:
            tile_taps += 1
            late = 9.5 if tile_taps == late_tile else 3.0
            call = 412 if tile_taps == 14 else 87
            pattern = "levelChange" if a["tap"] == "soft" else "alignment"
            out.append(
                f"tap seq={seq} leg=owner-taps cause=tile pattern={pattern} n=none kind=none run=none made=1 why=made "
                f"rx={touch_at + late} touch_at={touch_at} late_ms={fmt(late)} call_us={call} held=1 touches=1"
            )
    out += [
        "answer name=tap_form value=2",
        "answer name=tap_value value=100",
        "answer name=stop_taps value=1",
        "answer name=tap_late value=0",
        "answer name=tap_too_many value=0",
        "answer name=fast_softer value=1",
        "answer name=tap_heard value=0",
        "answer name=keep_stop_taps value=1",
    ]
    return out


# ---------------------------------------------------------------------------------------
# The session of 5c
# ---------------------------------------------------------------------------------------


def good_c() -> dict[str, list[str]]:
    """A session by hand of round 5c in which statements 13, 15, 18 and 19 all hold. It has a `pad.jsonl` (the part
    named `PAD`)."""
    parts: dict[str, list[str]] = {}
    parts["head"] = [
        f"session commit={COMMIT_C} scripted=0 round=5c",
        "build tree_clean=1",
        POWER,
        "display screen_width=1440 screen_height=900 ratio=2 panel_width=2560 panel_height=1600",
        "precision mediump_range=15 mediump_bits=10 highp_range=127 highp_bits=23",
        "stage kind=file07 width=1083.6 height=657 ratio=2 window_width=1440 window_height=900 whole=1",
        "# a note",
        "play what=nothing",
    ]
    parts["face"] = [fields("face", FACE)]
    parts["sheets"] = good()["sheets"]
    parts["trackpad"] = [TRACKPAD]
    parts["trial"] = good()["trial"]
    parts["atlas"] = [fields("atlas", ATLAS_B)]
    parts["kept"] = [KEPT_LINE_C]
    parts["index"] = list(INDEX)
    parts["trial-pad"] = list(TRIAL_PAD)
    parts["family-near"] = family_c("family-near", near_lights(), p=12)
    parts["family-far"] = family_c("family-far", far_lights(), p=0.697)
    parts["family-max"] = family_c("family-max", max_lights(), p=12)
    parts["family-long"] = long_leg()
    parts["named-rings-1"] = held(named_c("named-rings-1", ring_rows(1)))
    parts["named-rings-2"] = held(named_c("named-rings-2", ring_rows(2)))
    parts["rings-confused"] = ["answer name=rings_confused value=0"]
    parts["taps-free"] = probe_leg("taps-free", FREE_BASE, FREE_TAPS, FREE_PRESSES, seq0=1, secs=24)
    parts["felt-free"] = ["answer name=felt_free value=1"]
    parts["taps-held"] = held(probe_leg("taps-held", HELD_BASE, HELD_TAPS, HELD_PRESSES, seq0=7, secs=40))
    parts["felt-held"] = ["answer name=felt_held value=1"]
    parts["taps-kinds"] = held(
        leg_b("taps-kinds", [16] * 10, sheet="mid", hand=1, secs=0, p_from=12, p_to=12, p=12)
        + [
            "tap seq=13 leg=taps-kinds cause=kind pattern=generic n=1 kind=1 run=0 made=1 why=made rx=9500000.0 touch_at=none late_ms=none call_us=87 held=1 touches=1",
            "tap seq=14 leg=taps-kinds cause=kind pattern=levelChange n=2 kind=3 run=1 made=1 why=made rx=9502000.0 touch_at=none late_ms=none call_us=87 held=1 touches=1",
        ]
    )
    parts["kinds-answers"] = ["answer name=patterns_differ value=1", "answer name=softest value=3", "answer name=main_kind value=2"]
    parts["owner-taps"] = held(owner_taps_lines())
    parts["named-taps"] = held(named_c("named-taps", taps_named_rows(), taps=1))
    parts["done"] = ["done"]
    parts[PAD] = held_pad()  # type: ignore[assignment]
    return parts


def session_c(**changes: object) -> dict[str, list[str]]:
    """The good session of round 5c with parts changed: a keyword is a part's name with each hyphen written as an
    underscore; a list replaces the part, `None` takes it away. `pad_jsonl` is the part of `pad.jsonl`."""
    parts = good_c()
    for key, lines in changes.items():
        name = PAD if key == "pad_jsonl" else key.replace("_", "-")
        if lines is None:
            del parts[name]
        else:
            assert name in parts, name
            parts[name] = lines  # type: ignore[assignment]
    return parts


# ---------------------------------------------------------------------------------------
# A scripted run of all three rounds
# ---------------------------------------------------------------------------------------


def scripted_c_parts() -> dict[str, list[str]]:
    """The 5c lines of a scripted run, in their short forms (the plan's section 9): two lightings in each family leg and
    three in the long one, two named tiles in each of the three named legs, three probe taps with a played touch (so
    that `touches` is 1) and a press 150 ms after each, a round of the kinds, and a short `owner-taps`. Every `tap` line
    says `made=0 why=no_pad`.

    The short `owner-taps` has form 1 from the start with two passings on `full` (a `down` and a move of stood 40),
    form 3 from 3,000 ms with one more, then the stops `near`, `far` and `edge` and a `show` of `mid` with one
    passing; the leg's last frame is at 9,000 ms (`form_1_secs` 3, `form_3_secs` 6, forms 0 and 2 none)."""
    parts: dict[str, list[str]] = {}
    parts["kept-c"] = [KEPT_LINE_C]
    parts["trackpad"] = [TRACKPAD]
    parts["panels-c"] = ["panel title=Round_5c key=Enter"]
    parts["family-near-c"] = family_c("family-near", near_lights()[:2], p=12)
    parts["family-far-c"] = family_c("family-far", far_lights()[:2], p=0.697)
    parts["family-max-c"] = family_c("family-max", [max_lights()[0], max_lights()[2]], p=12)
    parts["family-long-c"] = family_c("family-long", long_lights()[:3], p=0.697, over={})
    heavy, thin = ring_rows(1)[0], ring_rows(1)[1]
    parts["named-rings-1"] = named_c("named-rings-1", [thin, heavy])  # the first thin, the second heavy
    parts["named-rings-2"] = named_c("named-rings-2", [heavy, thin])  # and the reverse
    parts["taps-free"] = probe_leg("taps-free", FREE_BASE, [(300 * k, 0, 0, 1, 0) for k in range(1, 4)], [300 * k + 150 for k in range(1, 4)], secs=24)
    parts["taps-held"] = probe_leg("taps-held", HELD_BASE, [(300 * k, 0, 0, 1, 0) for k in range(1, 4)], [300 * k + 150 for k in range(1, 4)], seq0=4, secs=40)
    parts["taps-kinds"] = leg_b("taps-kinds", [16] * 4, sheet="mid", hand=1, secs=0, p_from=12, p_to=12, p=12) + [
        f"tap seq={7 + k} leg=taps-kinds cause=kind pattern={pattern} n={k + 1} kind={k + 1} run={k % 2} made=0 why=no_pad rx={9500000 + 100 * k}.0 touch_at=none late_ms=none call_us=0 held=0 touches=0"
        for k, pattern in enumerate(("generic", "alignment", "levelChange"))
    ]
    leg = [leg_line("owner-taps", sheet="full", hand=1, secs=180, p_from=6.125, p_to=48, **KEPT) + " form=1 slow_ms=100 gap_ms=60 stops=0"]
    leg += [frame(1000 * i, 16, p=12, taps=0) for i in range(1, 10)]
    leg += ["show sheet=full at=0 p=12", "taps form=1 slow_ms=100 gap_ms=60 stops=0 main=alignment soft=levelChange at=0 by=start"]
    leg += [
        pass_line(10, 500, "owner-taps", "full", "w60001", "none", "down", None, None, 5, 1, 100, 60, "main", "tapped", 12),
        f"tap seq=10 leg=owner-taps cause=tile pattern=alignment n=none kind=none run=none made=0 why=no_pad rx={OWNER_BASE + 503} touch_at={OWNER_BASE + 500} late_ms=3 call_us=0 held=0 touches=1",
        pass_line(11, 800, "owner-taps", "full", "w60002", "w60001", "move", 40, 300, 9, 1, 100, 60, "main", "tapped", 12),
        f"tap seq=11 leg=owner-taps cause=tile pattern=alignment n=none kind=none run=none made=0 why=no_pad rx={OWNER_BASE + 803} touch_at={OWNER_BASE + 800} late_ms=3 call_us=0 held=0 touches=1",
        "taps form=3 slow_ms=100 gap_ms=60 stops=0 main=alignment soft=levelChange at=3000 by=key",
        pass_line(12, 3500, "owner-taps", "full", "w60003", "w60002", "move", 3000, 2700, 15, 3, 100, 60, "main", "tapped", 12),
        f"tap seq=12 leg=owner-taps cause=tile pattern=alignment n=none kind=none run=none made=0 why=no_pad rx={OWNER_BASE + 3505} touch_at={OWNER_BASE + 3500} late_ms=5 call_us=0 held=0 touches=1",
    ]
    for k, (kind, at) in enumerate((("near", 4000), ("far", 5000), ("edge", 6000))):
        leg += [
            f"stop kind={kind} seq={13 + k} at={at} touch_at={OWNER_BASE + at} leg=owner-taps frame={20 + k} form=3 stops=1 tap=main why=tapped p=12",
            f"tap seq={13 + k} leg=owner-taps cause=stop pattern=alignment n=none kind=none run=none made=0 why=no_pad rx={OWNER_BASE + at + 4} touch_at={OWNER_BASE + at} late_ms=4 call_us=0 held=0 touches=0",
        ]
    leg += [
        "show sheet=mid at=7000 p=6.125",
        pass_line(16, 8000, "owner-taps", "mid", "w70001", "none", "down", None, 4500, 30, 3, 100, 60, "main", "tapped", 6.125),
        f"tap seq=16 leg=owner-taps cause=tile pattern=alignment n=none kind=none run=none made=0 why=no_pad rx={OWNER_BASE + 8003} touch_at={OWNER_BASE + 8000} late_ms=3 call_us=0 held=0 touches=1",
    ]
    leg += [frame(9000, 16, p=6.125, taps=0)]
    parts["owner-taps"] = leg
    parts["named-taps"] = named_c("named-taps", [{**taps_named_rows()[0]}, {**taps_named_rows()[1]}], taps=1)
    return parts


def scripted_all() -> dict[str, list[str]]:
    """A scripted run of all three rounds: `f6_sessions_b.scripted` (5a's lines, 5b's from the `kept` line on) with the
    session line saying `round=all`, then 5c's short lines, then `done`. Every `tap` line says `made=0 why=no_pad`; the
    `trackpad` line stands among the start lines, after the `sheet` lines."""
    parts = scripted_both()
    parts["head"][0] = f"session commit={COMMIT} scripted=1 round=all"
    done = parts.pop("done")
    c = scripted_c_parts()
    parts["trackpad"] = c.pop("trackpad")
    parts.update(c)
    parts["done"] = done
    return parts
