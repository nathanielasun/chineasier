"""Made-up sessions of part 19 (the brush), in the form of harness/F.1/SESSION.md, "A line of the log" and the section of
statement 23. Standard library only, and nothing here starts the application.

Round eight (R1 to R6) changed the rule and so every `g` below, and gave each `brush` line a `full`: the force taken as full that
stood at its point (200 where nothing is said: a made-up value, not the start of the part, which is 120 since round eight's second pass). Every stroke is one of made-up shapes, whose `g` and `g_full` at each point are the
literals of the form's worked table (not computed here): `WORKED`, the form's nine points at `full` 200, `MIXED`, the same points
with `full` 200 at points 0 to 4 and 120 at points 5 to 8 (the form's second worked stroke), and `PLAIN`, eleven points at a steady
1 mm in 10 ms (100 mm/s) at force 85 (a raw share of 0.425), whose `g` is `0.425^0.7 x (1 - 0.4 S)` with `V = 100 (1 - e^(-n/3))`
(the first point has no speed: 0.425^0.7 = 0.549379249). A stroke of `STILL` points never moves, so no point of it is a moving
point. The `rx` of every line is its `t` plus 2, 3 or 4 ms in turn, so that a reckoning that took the time between receipts for the
time between the touches' own times would give other widths.
"""

from __future__ import annotations

from f1 import Log

PART = 19
LAG = {"s023_lag": 0, "s023_right": 1, "s023_seen": 0}
FULL = 200  # the force taken as full where a made-up stroke is given none. It is one of the three values of the key and is NOT the part's start (120, R11): the made-up strokes' widths are the form's worked ones at 200

# (t ms, x mm, y mm, force or -1, g, g_full), each at `full` 200
WORKED = [
    (0, 10.0, 20.0, 8.5, 0.384218371, 0.384218371),
    (10, 10.5, 20.0, 51.0, 0.375505261, 0.375505261),
    (20, 11.5, 20.0, 85.0, 0.461177983, 0.461177983),
    (30, 12.5, 20.0, 170.0, 0.688376864, 0.688376864),
    (40, 14.75, 23.0, -1, 0.645861306, 0.645861306),
    (50, 17.0, 26.0, 25.5, 0.329502860, 0.519355363),
    (150, 18.0, 26.0, 17.0, 0.166977580, 0.501213025),
    (160, 18.5, 26.0, -1, 0.165184802, 0.467432344),
    (170, 19.0, 26.0, 8.5, 0.126188583, 0.432434321),
]
# The same points with `full` 200 at points 0 to 4 and 120 at points 5 to 8: only the widths from point 5 on differ.
MIXED = WORKED[:5] + [
    (50, 17.0, 26.0, 25.5, 0.362395664, 0.524481285),
    (150, 18.0, 26.0, 17.0, 0.237258088, 0.527520280),
    (160, 18.5, 26.0, -1, 0.235639516, 0.496943296),
    (170, 19.0, 26.0, 8.5, 0.180204648, 0.462229828),
]
MIXED_FULL = {i: 120 for i in range(5, 9)}  # the `full` of the points of MIXED that are not 200
# The same nine points all at `full` 120, and all at 320.
WORKED_120 = [
    (t, x, y, f, a, b) for (t, x, y, f, _, _), (a, b) in zip(WORKED, [
        (0.549379249, 0.549379249), (0.536920703, 0.536920703), (0.659420873, 0.659420873), (0.815509895, 0.815509895),
        (0.736834220, 0.736834220), (0.397529231, 0.595851500), (0.237723595, 0.589029454), (0.235811073, 0.552605081),
        (0.180275383, 0.512873406),
    ])
]
WORKED_320 = [
    (t, x, y, f, a, b) for (t, x, y, f, _, _), (a, b) in zip(WORKED, [
        (0.276499365, 0.276499365), (0.270229052, 0.270229052), (0.331882672, 0.331882672), (0.495384345, 0.495384345),
        (0.464788398, 0.464788398), (0.237123830, 0.373749511), (0.120163944, 0.360693537), (0.118873787, 0.336383568),
        (0.090810502, 0.311197549),
    ])
]
# The same nine points all at `full` 150 (a value the key F never gives: the reckoning takes any `full` above 0 as it stands).
WORKED_150 = [
    (t, x, y, f, a, b) for (t, x, y, f, _, _), (a, b) in zip(WORKED, [
        (0.469932241, 0.469932241), (0.459275355, 0.459275355), (0.564060491, 0.564060491), (0.785574362, 0.785574362),
        (0.727899797, 0.727899797), (0.378366214, 0.586400835), (0.203875328, 0.570440479), (0.201905146, 0.533057403),
        (0.154285862, 0.493680178),
    ])
]
# The form's table of R5: (full, force, g at every point at rest, g at each of the six points moving 2.5 mm in each 10 ms, 250 mm/s). `g_full` is equal to `g`
# in every one (nothing falls).
TABLE_R5 = [
    (120, 0, 0.000000000, [0.000000000, 0.000000000, 0.000000000, 0.000000000, 0.000000000, 0.000000000]),
    (120, 20, 0.285294977, [0.285294977, 0.252946099, 0.229767116, 0.213158649, 0.201258162, 0.192731090]),
    (120, 60, 0.615572207, [0.615572207, 0.545774028, 0.495761448, 0.459925868, 0.434248553, 0.415849953]),
    (120, 200, 1.000000000, [1.000000000, 0.886612524, 0.805366848, 0.747151776, 0.705438855, 0.675550241]),
    (120, 400, 1.000000000, [1.000000000, 0.886612524, 0.805366848, 0.747151776, 0.705438855, 0.675550241]),
    (200, 0, 0.000000000, [0.000000000, 0.000000000, 0.000000000, 0.000000000, 0.000000000, 0.000000000]),
    (200, 20, 0.199526231, [0.199526231, 0.176902456, 0.160691812, 0.149076378, 0.140753556, 0.134789994]),
    (200, 60, 0.430511620, [0.430511620, 0.381696994, 0.346719786, 0.321657522, 0.303699625, 0.290832229]),
    (200, 200, 1.000000000, [1.000000000, 0.886612524, 0.805366848, 0.747151776, 0.705438855, 0.675550241]),
    (200, 400, 1.000000000, [1.000000000, 0.886612524, 0.805366848, 0.747151776, 0.705438855, 0.675550241]),
    (320, 0, 0.000000000, [0.000000000, 0.000000000, 0.000000000, 0.000000000, 0.000000000, 0.000000000]),
    (320, 20, 0.143587294, [0.143587294, 0.127306294, 0.115640447, 0.107281502, 0.101292057, 0.097000431]),
    (320, 60, 0.309813894, [0.309813894, 0.274684879, 0.249513839, 0.231478001, 0.218554759, 0.209294851]),
    (320, 200, 0.719641189, [0.719641189, 0.638042891, 0.579575155, 0.537681192, 0.507662856, 0.486153778]),
    (320, 400, 1.000000000, [1.000000000, 0.886612524, 0.805366848, 0.747151776, 0.705438855, 0.675550241]),
]


def table_strokes() -> list[tuple[list[tuple], dict]]:
    """The 30 strokes of the form's R5 table as `extra` strokes of `session`: for each row one of six points at rest (the form's `g`) and one moving
    2.5 mm along the width in each 10 ms, each logged at its row's `full` and force."""
    out: list[tuple[list[tuple], dict]] = []
    for full, force, rest, fast in TABLE_R5:
        out.append(([(10 * i, 40.0, 40.0, float(force), rest, rest) for i in range(6)], {"full": full}))
        out.append(([(10 * i, 40.0 + 2.5 * i, 40.0, float(force), fast[i], fast[i]) for i in range(6)], {"full": full}))
    return out


PLAIN_G = [
    0.549379249, 0.524462158, 0.506608283, 0.493815422, 0.484648936, 0.478080863,
    0.473374632, 0.470002471, 0.467586211, 0.465854886, 0.464614337,
]
PLAIN = [(10 * i, 10.0 + i, 30.0, 85.0, g, g) for i, g in enumerate(PLAIN_G)]
# Six points that stay where they are, with no force: the raw share is 0.6, S is 0, g is 0.6^0.7.
STILL = [(10 * i, 40.0, 40.0, -1, 0.699368190, 0.699368190) for i in range(6)]
# The widths at weight 2 with thinning ends, `0.15 + (3.8 - 0.15) x g`, of the middle point of the shapes: WORKED's index 4 and PLAIN's index 5.
WORKED_MIDDLE_MM = 0.15 + 3.65 * 0.645861306
PLAIN_MIDDLE_MM = 0.15 + 3.65 * 0.478080863


def point(spec: tuple, i: int, rx0: float, force: float | None = None, g: float | None = None, g_full: float | None = None) -> dict:
    t, x, y, f, a, b = spec
    return {
        "t": rx0 + t, "rx": rx0 + t + 2 + i % 3, "x": x / 128, "y": y / 64, "force": f if force is None else force,
        "g": a if g is None else g, "g_full": b if g_full is None else g_full,
    }


def redrawn(
    log: Log, rx0: float, spec: list[tuple], stroke: int, redraw: int, full: float, g: dict[int, float] | None = None,
    g_full: dict[int, float] | None = None, gone: dict[int, str] | None = None,
) -> None:
    """The page's `brush_redrawn` lines for one stroke at one press of F: one line for each point of `spec`, whose last two
    numbers are the widths at `full` (the caller gives the spec that is right for that `full`). `g` and `g_full` change a
    logged width at the points they name, `gone` takes a field out of the point's line."""
    for i, row in enumerate(spec):
        p = point(row, i, rx0, None, (g or {}).get(i), (g_full or {}).get(i))
        fields = {
            "part": PART, "redraw": redraw, "stroke": stroke, "x": p["x"], "y": p["y"], "force": p["force"], "full": full,
            "g": p["g"], "g_full": p["g_full"],
        }
        if i in (gone or {}):
            del fields[gone[i]]
        log.put("brush_redrawn", p["rx"] + 5000 * redraw, p["t"], **fields)


def add_stroke(
    log: Log, rx0: float, spec: list[tuple], force: dict[int, float] | None = None, g: dict[int, float] | None = None,
    g_full: dict[int, float] | None = None, age_ms: float = 4, dist_mm: float = 0.4, full: float = FULL,
    fulls: dict[int, float] | None = None, gone: dict[int, str] | None = None,
) -> int:
    """One stroke's `brush` lines at `rx0`, each with the `full` of the stroke (200 where none is given) or, at the points that
    `fulls` names, that one; `force`, `g` and `g_full` change the logged value at the points they name, and `gone` takes a
    field out of the line of the point it names (`full`, `g`, `g_full`)."""
    sid = log.new_stroke()
    for i, row in enumerate(spec):
        p = point(row, i, rx0, (force or {}).get(i), (g or {}).get(i), (g_full or {}).get(i))
        fields = {
            "part": PART, "stroke": sid, "x": p["x"], "y": p["y"], "force": p["force"], "full": (fulls or {}).get(i, full),
            "age_ms": age_ms if p["force"] != -1 else -1, "dist_mm": dist_mm if p["force"] != -1 else -1, "g": p["g"], "g_full": p["g_full"],
        }
        if i in (gone or {}):
            del fields[gone[i]]
        log.put("brush", p["rx"], p["t"], **fields)
    return sid


def kept(
    log: Log, rx: float, per_step: list[int], weights: list[int] | None = None, ends: list[str] | None = None,
    fulls: list[int] | None = None,
) -> None:
    """A `brush_kept` line for each step: the strokes on the stage at the Return (9 steps: 8 characters and the free one)."""
    chars = list("十三小口日永好我") + [""]
    for step, strokes in enumerate(per_step, 1):
        log.put(
            "brush_kept", rx + step, part=PART, step=step, char=chars[step - 1],
            weight=(weights or [2] * 9)[step - 1], ends=(ends or ["thin"] * 9)[step - 1], full=(fulls or [FULL] * 9)[step - 1],
            strokes=strokes,
        )


def ink(log: Log, latencies: list[float], rx0: float = 90000, own_ahead: float = 0, step: float = 20) -> None:
    """One `ink` line for each latency: `frame` is the line's `rx` plus the latency; `t` is `rx` plus `own_ahead`."""
    for k, latency in enumerate(latencies):
        rx = rx0 + step * k
        log.put("ink", rx, rx + own_ahead, part=PART, stroke=1, frame=rx + latency)


def session(
    plain: int = 26, worked: int = 4, extra: list[tuple[list[tuple], dict]] | None = None,
    per_step: list[int] | None = None, weights: list[int] | None = None, ends: list[str] | None = None,
    latencies: list[float] | None = None, no_force: dict[int, int] | None = None, fulls: list[int] | None = None,
) -> Log:
    """A finished part 19 of `plain` plain strokes and `worked` worked strokes (30 in all by default) kept over nine
    steps, one `ink` line for each `brush` line (N12; 322 by default) with a latency of 10 ms, a `clock` line and a `layout` line. `no_force` gives, for a plain
    stroke by its number from 0, the number of its last points whose logged `force` is -1 (their `g` is unchanged: a point
    with no force takes the last force, which is 85 here). `extra` are more strokes, as (spec, keyword arguments of
    `add_stroke`)."""
    log = Log().devices()
    log.start(PART, 9000)
    log.put("layout", 9100, part=PART, stage_width_pt=900.0, stage_height_pt=541.0)
    log.put("clock", 9200, part=PART, offset_ms=12.5, round_trip_ms=3.0)
    rx0 = 20000.0
    total = 0
    for k in range(plain):
        cut = (no_force or {}).get(k, 0)
        force = {i: -1 for i in range(len(PLAIN) - cut, len(PLAIN))} if cut else None
        add_stroke(log, rx0, PLAIN, force=force)
        rx0 += 300
        total += 1
    for _ in range(worked):
        add_stroke(log, rx0, WORKED)
        rx0 += 300
        total += 1
    for spec, keywords in extra or []:
        add_stroke(log, rx0, spec, **keywords)
        rx0 += 300
    steps = per_step if per_step is not None else even(total)
    kept(log, rx0 + 1000, steps, weights, ends, fulls)
    ink(log, latencies if latencies is not None else [10.0] * brush_lines(log))
    return log


def brush_lines(log: Log) -> int:
    """The `brush` lines of part 19 that the log holds so far."""
    return sum(1 for row in log.rows if row["kind"] == "brush" and row.get("part") == PART)


def paint_all(log: Log, latency: float = 10.0) -> Log:
    """Replace the log's `ink` lines of part 19 by one line for each `brush` line, as a page that painted every point gives
    (N12: a session whose `ink` lines are under nine tenths of its `brush` lines is `none`)."""
    log.rows = [r for r in log.rows if not (r["kind"] == "ink" and r.get("part") == PART)]
    ink(log, [latency] * brush_lines(log))
    return log


def even(total: int) -> list[int]:
    """`total` strokes over nine steps, as evenly as they go, the earlier steps the fuller."""
    base, more = divmod(total, 9)
    return [base + (1 if step < more else 0) for step in range(9)]
