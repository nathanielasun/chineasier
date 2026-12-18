"""Made-up sessions of part 19 (the brush), in the form of harness/F.1/SESSION.md, "A line of the log" and the section of
statement 23. Standard library only, and nothing here starts the application.

Every stroke is one of two made-up shapes, whose `g` and `g_full` at each point are the literals of the form's worked table
(not computed here): `WORKED`, the form's nine points, and `PLAIN`, eleven points at a steady 1 mm in 10 ms (100 mm/s) at
force 85, whose `g` falls from 1.0 as the speed term builds and is worked from the same rule (`g = 1 - 0.4 V / 250`,
`V = 100 (1 - e^(-n/3))`). A stroke of `STILL` points never moves, so no point of it is a moving point. The `rx` of every
line is its `t` plus 2, 3 or 4 ms in turn, so that a reckoning that took the time between receipts for the time between the
touches' own times would give other widths.
"""

from __future__ import annotations

from f1 import Log

PART = 19
LAG = {"s023_lag": 0, "s023_right": 1, "s023_seen": 0}

# (t ms, x mm, y mm, force or -1, g, g_full)
WORKED = [
    (0, 10.0, 20.0, 8.5, 0.760000000, 0.760000000),
    (10, 10.5, 20.0, 51.0, 0.742765104, 0.742765104),
    (20, 11.5, 20.0, 85.0, 0.855543902, 0.855543902),
    (30, 12.5, 20.0, 170.0, 0.880930138, 0.880930138),
    (40, 14.75, 23.0, -1, 0.756641535, 0.756641535),
    (50, 17.0, 26.0, 25.5, 0.483409209, 0.622444020),
    (150, 18.0, 26.0, 17.0, 0.481371631, 0.687660611),
    (160, 18.5, 26.0, -1, 0.480073103, 0.662615496),
    (170, 19.0, 26.0, 8.5, 0.444475842, 0.634160022),
]
PLAIN_G = [
    1.000000000, 0.954645010, 0.922146739, 0.898860711, 0.882175542, 0.870220096,
    0.861653645, 0.855515515, 0.851117352, 0.847965931, 0.845707839,
]
PLAIN = [(10 * i, 10.0 + i, 30.0, 85.0, g, g) for i, g in enumerate(PLAIN_G)]
# Six points that stay where they are, with no force: the raw share is 0.6, S is 0, g is 0.4 + 0.36.
STILL = [(10 * i, 40.0, 40.0, -1, 0.76, 0.76) for i in range(6)]


def point(spec: tuple, i: int, rx0: float, force: float | None = None, g: float | None = None, g_full: float | None = None) -> dict:
    t, x, y, f, a, b = spec
    return {
        "t": rx0 + t, "rx": rx0 + t + 2 + i % 3, "x": x / 128, "y": y / 64, "force": f if force is None else force,
        "g": a if g is None else g, "g_full": b if g_full is None else g_full,
    }


def add_stroke(
    log: Log, rx0: float, spec: list[tuple], force: dict[int, float] | None = None, g: dict[int, float] | None = None,
    g_full: dict[int, float] | None = None, age_ms: float = 4, dist_mm: float = 0.4,
) -> int:
    """One stroke's `brush` lines at `rx0`; `force`, `g` and `g_full` change the logged value at the points they name."""
    sid = log.new_stroke()
    for i, row in enumerate(spec):
        p = point(row, i, rx0, (force or {}).get(i), (g or {}).get(i), (g_full or {}).get(i))
        log.put(
            "brush", p["rx"], p["t"], part=PART, stroke=sid, x=p["x"], y=p["y"], force=p["force"],
            age_ms=age_ms if p["force"] != -1 else -1, dist_mm=dist_mm if p["force"] != -1 else -1, g=p["g"], g_full=p["g_full"],
        )
    return sid


def kept(log: Log, rx: float, per_step: list[int], weights: list[int] | None = None, ends: list[str] | None = None) -> None:
    """A `brush_kept` line for each step: the strokes on the stage at the Return (9 steps: 8 characters and the free one)."""
    chars = list("十三小口日永好我") + [""]
    for step, strokes in enumerate(per_step, 1):
        log.put(
            "brush_kept", rx + step, part=PART, step=step, char=chars[step - 1],
            weight=(weights or [2] * 9)[step - 1], ends=(ends or ["thin"] * 9)[step - 1], strokes=strokes,
        )


def ink(log: Log, latencies: list[float], rx0: float = 90000, own_ahead: float = 0, step: float = 20) -> None:
    """One `ink` line for each latency: `frame` is the line's `rx` plus the latency; `t` is `rx` plus `own_ahead`."""
    for k, latency in enumerate(latencies):
        rx = rx0 + step * k
        log.put("ink", rx, rx + own_ahead, part=PART, stroke=1, frame=rx + latency)


def session(
    plain: int = 26, worked: int = 4, extra: list[tuple[list[tuple], dict]] | None = None,
    per_step: list[int] | None = None, weights: list[int] | None = None, ends: list[str] | None = None,
    latencies: list[float] | None = None, no_force: dict[int, int] | None = None,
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
    kept(log, rx0 + 1000, steps, weights, ends)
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
