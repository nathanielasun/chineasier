"""Checks of a made-up sheet against file 08 sections 4.3, 4.4, 4.2 and 4.18 (statement 10).

Written from the text of file 08 and the plan's words alone: nothing here reads the harness's code or
the designer's mock-up. A check is a function of one sheet (the object that `--sheets-out` writes,
`SESSION.md` gives its shape) and returns a list of faults, empty where the sheet has none.

Units. The text counts in quarter units for the whole numbers of 4.3: a step's centre is
`SX = 4(i + s) + 2`, `SY = 8j + 4`, a block's `CX = 4i + 2w`, `CY = 8j + 4`, and `D = CX^2 + CY^2`.
A tile's block reaches from `i` to `i + w` units across and from `2j` to `2j + 2` units down.
"""

from __future__ import annotations

import bisect
import itertools
import math
import random
from collections import Counter, defaultdict

TURN = 7200
INF = 1 << 60
SAMPLE_SEED = 20261219
SAMPLE = 1000
LIMIT = 8  # faults reported for one check


# ---------------------------------------------------------------------------------------
# Geometry in the text's own terms
# ---------------------------------------------------------------------------------------


def steps(tile: dict) -> list[tuple[int, int]]:
    return [(tile["i"] + s, tile["j"]) for s in range(tile["w"])]


def block_d(i: int, j: int, w: int) -> int:
    cx, cy = 4 * i + 2 * w, 8 * j + 4
    return cx * cx + cy * cy


def block_key(i: int, j: int, w: int) -> tuple[int, int, int]:
    """4.3's order of blocks: least `D`, then the earliest quarter of the turn, then the third number."""
    cx, cy = 4 * i + 2 * w, 8 * j + 4
    if cx >= 0 and cy < 0:
        quarter, third = 0, cx
    elif cx > 0 and cy >= 0:
        quarter, third = 1, cy
    elif cx <= 0 and cy > 0:
        quarter, third = 2, -cx
    else:
        quarter, third = 3, -cy
    return (cx * cx + cy * cy, quarter, third)


def step_ticks(i: int, j: int) -> float:
    """The angle of step (i, j) in ticks from straight up, clockwise: `atan2(SX, -SY)`; the eight
    directions are exact multiples of 900. (No step centre lies on one, since `SX` is 2 more than a
    multiple of 4 and `SY` is 4 more than a multiple of 8; the exact cases are kept to be safe.)"""
    sx, sy = 4 * i + 2, 8 * j + 4
    if sx == 0:
        return 0.0 if sy < 0 else 3600.0
    if sy == 0:
        return 1800.0 if sx > 0 else 5400.0
    if abs(sx) == abs(sy):
        return {(1, -1): 900.0, (1, 1): 2700.0, (-1, 1): 4500.0, (-1, -1): 6300.0}[(1 if sx > 0 else -1, 1 if sy > 0 else -1)]
    angle = math.atan2(sx, -sy) / (2 * math.pi) * TURN
    return angle + TURN if angle < 0 else angle


def step_d(i: int, j: int) -> int:
    sx, sy = 4 * i + 2, 8 * j + 4
    return sx * sx + sy * sy


def corners(tile: dict) -> list[tuple[int, int]]:
    i, j, w = tile["i"], tile["j"], tile["w"]
    return [(x, y) for x in (i, i + w) for y in (2 * j, 2 * j + 2)]


def lane_in_rounded(tile: dict, tick: int, begins: int, lane: float) -> bool:
    """4.3's test, as the text words it: sine and cosine rounded to twelve places."""
    angle = tick / TURN * 2 * math.pi
    sine, cosine = round(math.sin(angle), 12), round(math.cos(angle), 12)
    i, j, w = tile["i"], tile["j"], tile["w"]
    cx, cy = 4 * i + 2 * w, 8 * j + 4
    if block_d(i, j, w) < begins:
        return False
    if not cx * sine - cy * cosine > 0:
        return False
    values = [x * cosine + y * sine for x, y in corners(tile)]
    return min(values) < -1e-9 and max(values) > -lane + 1e-9


def lane_in_polar(tile: dict, tick: int, begins: int, lane: float) -> bool:
    """The same question asked with angles and distances: a point at distance `r` and angle `a`
    (clockwise from straight up) lies `r sin(a - boundary)` across the boundary's line and
    `r cos(a - boundary)` along it."""
    boundary = tick / TURN * 2 * math.pi
    i, j, w = tile["i"], tile["j"], tile["w"]
    if block_d(i, j, w) < begins:
        return False

    def polar(x: float, y: float) -> tuple[float, float]:
        return math.hypot(x, y), math.atan2(x, -y)

    r, a = polar(i + w / 2, 2 * j + 1)
    if not r * math.cos(a - boundary) > 0:
        return False
    across = [rr * math.sin(aa - boundary) for rr, aa in (polar(x, y) for x, y in corners(tile))]
    return min(across) < -1e-9 and max(across) > -lane + 1e-9


# ---------------------------------------------------------------------------------------
# A sheet's parts
# ---------------------------------------------------------------------------------------


class Sheet:
    def __init__(self, data: dict) -> None:
        self.data = data
        self.name = data["sheet"]
        self.settings = data["settings"]
        reply = data["reply"]
        self.tiles: list[dict] = reply["tiles"]
        self.regions: dict[str, dict] = {r["region"]: r for r in reply["regions"]}
        self.spans: dict[str, dict] = {s["region"]: s for s in reply["spans"]}
        self.lanes: list[dict] = reply["lanes"]
        self.threads: list[dict] = reply["threads"]
        self.tile_build: list[int] = data["made"]["tile_build"]
        self.region_build: dict[str, int] = data["made"]["region_build"]
        self.counts = data["counts"]
        self.checks = data["checks"]
        self._depth: dict[str, int] = {}
        self._active: dict[int, list[str]] = {}
        self._angles: dict[tuple[int, int], float] = {}
        self._below: dict[tuple[str, int], list[str]] = {}

    def depth(self, region: str) -> int:
        if region not in self._depth:
            parent = self.regions[region]["parent"]
            self._depth[region] = 0 if not parent else 1 + self.depth(parent)
        return self._depth[region]

    def active(self, build: int) -> list[str]:
        """The regions whose build is at most `build`, the deepest first."""
        if build not in self._active:
            names = [r for r in self.regions if self.region_build[r] <= build]
            self._active[build] = sorted(names, key=lambda r: -self.depth(r))
        return self._active[build]

    def ticks(self, i: int, j: int) -> float:
        key = (i, j)
        if key not in self._angles:
            self._angles[key] = step_ticks(i, j)
        return self._angles[key]

    def holds(self, region: str, i: int, j: int) -> bool:
        """4.3: a step lies in a span when its angle is at least `from` and under `to`, and its distance number is at least `inner`."""
        span = self.spans[region]
        if not (span["from"] <= self.ticks(i, j) < span["to"]):
            return False
        return step_d(i, j) >= span["inner"]

    def owner(self, i: int, j: int, build: int) -> str | None:
        """The innermost span that holds the step, among the regions of the given build or before."""
        for region in self.active(build):
            if self.holds(region, i, j):
                return region
        return None

    def below(self, region: str, build: int) -> list[str]:
        """The regions under `region` (its sub-regions and theirs) whose build is at most `build`."""
        key = (region, build)
        if key not in self._below:
            found = []
            for other in self.active(build):
                at = self.regions[other]["parent"]
                while at:
                    if at == region:
                        found.append(other)
                        break
                    at = self.regions[at]["parent"]
            self._below[key] = found
        return self._below[key]

    def owns(self, region: str, i: int, j: int, build: int) -> bool:
        """Whether the step is the region's own: in its span, and in no sub-region's span."""
        if not self.holds(region, i, j):
            return False
        return not any(self.holds(sub, i, j) for sub in self.below(region, build))


def facts(sheet: Sheet, message: str, found: list[str]) -> None:
    if len(found) < LIMIT:
        found.append(f"{sheet.name}: {message}")


# ---------------------------------------------------------------------------------------
# (a) to (e)
# ---------------------------------------------------------------------------------------


def check_a(sheet: Sheet) -> list[str]:
    """(a) `ord` runs from 0 with no gap, and every tile's `w` is its count of slots and one more.
    The harness's own counts of faults are 0 as well."""
    found: list[str] = []
    ords = [t["ord"] for t in sheet.tiles]
    if ords != list(range(len(ords))):
        facts(sheet, "ord does not run from 0 with no gap, in order", found)
    for t in sheet.tiles:
        if t["w"] != len(t["slots"]) + 1:
            facts(sheet, f"tile {t['ord']} has w {t['w']} for {len(t['slots'])} slots", found)
    if sum(sheet.checks.values()) != 0:
        facts(sheet, f"the harness's own counts of faults are not 0: {sheet.checks}", found)
    if len(sheet.tile_build) != len(sheet.tiles):
        facts(sheet, "made.tile_build has not one entry for each tile", found)
    return found


def check_b(sheet: Sheet) -> list[str]:
    """(b) No two blocks share a step."""
    found: list[str] = []
    taken: dict[tuple[int, int], int] = {}
    for t in sheet.tiles:
        for step in steps(t):
            if step in taken:
                facts(sheet, f"tiles {taken[step]} and {t['ord']} share step {step}", found)
            taken[step] = t["ord"]
    return found


def check_c(sheet: Sheet) -> list[str]:
    """(c) Every block has a step that is its region's own by 4.3's rule of spans and `inner`, with the
    spans of the regions whose build is at most the tile's."""
    found: list[str] = []
    for t in sheet.tiles:
        build = sheet.tile_build[t["ord"]]
        region = t["region"]
        if region not in sheet.regions:
            facts(sheet, f"tile {t['ord']} names the region {region}, which is not one", found)
            continue
        if sheet.region_build[region] > build:
            facts(sheet, f"tile {t['ord']} of build {build} is in {region}, made in build {sheet.region_build[region]}", found)
            continue
        if not any(sheet.owner(i, j, build) == region for i, j in steps(t)):
            facts(sheet, f"tile {t['ord']} has no step that is {region}'s own", found)
    return found


LANE_ROOM = 3.4  # 4.16's `lane_room`, in units: held here, so that a sheet's own `settings` is not the measure


def lane_begins(narrower: int) -> int:
    """4.3: the least whole number not under `16 x (lane_room x 7200 / (2 pi n))^2`, `n` the narrower wedge."""
    return math.ceil(16 * (LANE_ROOM * TURN / (2 * math.pi * narrower)) ** 2)


def check_lanes(sheet: Sheet) -> list[str]:
    """4.3: every boundary between two regions of the top level has exactly one lane, the boundary at 0
    ticks included, with `tick` its angle (the `from` of the region that comes after it, so that the lane lies
    on the side of the region before it) and `begins` as `lane_begins` gives, `n` the narrower of the two
    wedges. No lane stands where there is no such boundary. The first build's top level is taken in turn,
    the last wrapping round to tick 0."""
    found: list[str] = []
    top = sorted(
        (sheet.spans[r] for r in sheet.regions if sheet.region_build[r] == 1 and not sheet.regions[r]["parent"]),
        key=lambda s: s["from"],
    )
    wanted: Counter = Counter()
    for k, before in enumerate(top):
        after = top[(k + 1) % len(top)]
        narrower = min(before["to"] - before["from"], after["to"] - after["from"])
        wanted[(after["from"], lane_begins(narrower))] += 1
    have = Counter((row["tick"], row["begins"]) for row in sheet.lanes)
    for lane, count in (wanted - have).items():
        facts(sheet, f"4.3 gives a lane at tick {lane[0]} beginning at {lane[1]} (x{count}) that the file lacks", found)
    for lane, count in (have - wanted).items():
        facts(sheet, f"the file has a lane at tick {lane[0]} beginning at {lane[1]} (x{count}) that 4.3 does not give", found)
    return found


def check_d(sheet: Sheet) -> list[str]:
    """(d) Each boundary of the top level has its lane, as 4.3 has it (`check_lanes`), and no block lies in a
    lane, asked twice: by 4.3's test with sine and cosine rounded to twelve places, and by a second test
    written with angles and distances."""
    found: list[str] = check_lanes(sheet)
    lane = sheet.settings["lane"]
    for t in sheet.tiles:
        for row in sheet.lanes:
            for ask, test in (("rounded", lane_in_rounded), ("polar", lane_in_polar)):
                if test(t, row["tick"], row["begins"], lane):
                    facts(sheet, f"tile {t['ord']} lies in the lane at {row['tick']} ({ask} test)", found)
    return found


def check_e(sheet: Sheet) -> list[str]:
    """(e) The spans of the first build cover the full turn with no gap and no overlap; each region's
    sub-regions and own wedge cover its span; none is narrower than `top_span_min` or `span_min`, nor
    an own wedge narrower than twice that; every later slice lies within its host's span, begins where the
    host's free arc does (the children of a host are contiguous from its `from`), and has the `inner` that
    4.4 gives it."""
    found: list[str] = []
    top_min, min_ = sheet.settings["top_span_min"], sheet.settings["span_min"]
    regions, spans, build = sheet.regions, sheet.spans, sheet.region_build
    if set(spans) != set(regions) or set(build) != set(regions):
        facts(sheet, "the regions, their spans and their builds are not the same set", found)
        return found
    first = [r for r in regions if build[r] == 1]
    top = sorted((spans[r] for r in first if not regions[r]["parent"]), key=lambda s: s["from"])
    position = 0
    for s in top:
        if s["from"] != position:
            facts(sheet, f"the top level has a gap or an overlap at tick {position}: {s['region']} begins at {s['from']}", found)
        position = s["to"]
        if s["to"] - s["from"] < top_min:
            facts(sheet, f"{s['region']} is narrower than top_span_min", found)
        if s["inner"] != 0:
            facts(sheet, f"{s['region']} of the first build has inner {s['inner']}", found)
    if position != TURN:
        facts(sheet, f"the first build's top level ends at tick {position}, not {TURN}", found)
    if top and top[-1]["to"] - top[-1]["from"] < 2 * top_min:
        facts(sheet, "rest, the own wedge of the top level, is narrower than twice top_span_min", found)
    for r in first:
        subs = sorted((spans[c] for c in first if regions[c]["parent"] == r), key=lambda s: s["from"])
        if not subs:
            continue
        position = spans[r]["from"]
        for s in subs:
            if s["from"] != position:
                facts(sheet, f"inside {r}: a gap or an overlap at tick {position}", found)
            position = s["to"]
            if s["to"] - s["from"] < min_:
                facts(sheet, f"{s['region']} is narrower than span_min", found)
            if s["inner"] != 0:
                facts(sheet, f"{s['region']} of the first build has inner {s['inner']}", found)
        own = spans[r]["to"] - position
        if own < 2 * min_:
            facts(sheet, f"the own wedge of {r} is {own} ticks, under twice span_min", found)
        if position > spans[r]["to"]:
            facts(sheet, f"the sub-regions of {r} reach past its span", found)
    for r in regions:
        if build[r] <= 1:
            continue
        host = regions[r]["parent"]
        s = spans[r]
        if not host:
            facts(sheet, f"{r} of a later build has no host", found)
            continue
        h = spans[host]
        if not (h["from"] <= s["from"] and s["to"] <= h["to"]):
            facts(sheet, f"the slice {r} lies outside its host's span", found)
        if s["inner"] < h["inner"]:
            facts(sheet, f"the slice {r} has an inner under its host's", found)
        if s["to"] - s["from"] < min_:
            facts(sheet, f"the slice {r} is narrower than span_min", found)
        if build[host] == build[r]:
            # a candidate with candidates under it divides its slice, "all with the slice's inner" (4.4)
            if s["inner"] != h["inner"]:
                facts(sheet, f"{r}, divided from the slice {host}, has inner {s['inner']}, not the slice's {h['inner']}", found)
            continue
        # 4.4 step 3: a slice's `inner` is its host's, or one more than the greatest distance number of a step
        # that a row of one of the host's own earlier tiles holds and whose centre lies within the slice's angles.
        reach = [
            step_d(i, j)
            for t in sheet.tiles
            if t["region"] == host and sheet.tile_build[t["ord"]] < build[r]
            for i, j in steps(t)
            if s["from"] <= sheet.ticks(i, j) < s["to"]
        ]
        wanted_inner = max(h["inner"], 1 + max(reach)) if reach else h["inner"]
        if s["inner"] != wanted_inner:
            facts(sheet, f"the slice {r} has inner {s['inner']}, and 4.4 gives {wanted_inner}", found)
    # 4.4: sub-regions lie first in a span and a slice is taken from the start of the free arc, so the children
    # of a region, of the first build and later, are contiguous from the region's `from`.
    children: dict[str, list[dict]] = defaultdict(list)
    for r in regions:
        if regions[r]["parent"]:
            children[regions[r]["parent"]].append(spans[r])
    for host, group in children.items():
        if host not in spans:
            continue
        position = spans[host]["from"]
        for s in sorted(group, key=lambda s: (s["from"], s["to"])):
            if s["from"] != position:
                facts(sheet, f"under {host}: {s['region']} begins at {s['from']}, not at the start of the free arc, {position}", found)
            position = max(position, s["to"])
    by_parent: dict[str | None, list[dict]] = defaultdict(list)
    for r in regions:
        by_parent[regions[r]["parent"] or None].append(spans[r])
    for parent, group in by_parent.items():
        group.sort(key=lambda s: (s["from"], s["to"]))
        for before, after in zip(group, group[1:]):
            if after["from"] < before["to"]:
                facts(sheet, f"under {parent}: {before['region']} and {after['region']} overlap", found)
    return found


# ---------------------------------------------------------------------------------------
# (f) The nearest free block
# ---------------------------------------------------------------------------------------


def sample_of(count: int, whole: bool) -> list[int]:
    if whole or count <= SAMPLE:
        return list(range(count))
    return sorted(random.Random(SAMPLE_SEED).sample(range(count), SAMPLE))


def check_f(sheet: Sheet, ords: list[int]) -> list[str]:
    """(f) For each tile of `ords`, a search written apart finds no block of the tile's width that its
    region could give (4.3: at least one step of the block is the region's own, and the block lies in
    no lane), earlier in 4.3's order than its own, that no tile of smaller `ord` held."""
    found: list[str] = []
    occupant: dict[tuple[int, int], int] = {}
    reach4 = 0.0
    widest = 0
    for t in sheet.tiles:
        widest = max(widest, t["w"])
        for step in steps(t):
            occupant[step] = t["ord"]
        reach4 = max(reach4, max(math.hypot(4 * x, 4 * y) for x, y in corners(t)))
    limit = int(reach4 + 2 * widest + 8)
    universe = []
    for j in range(-limit // 8 - 1, limit // 8 + 2):
        for i in range(-limit // 4 - 1, limit // 4 + 2):
            d = step_d(i, j)
            if d <= limit * limit:
                universe.append((d, i, j))
    universe.sort()
    u_d = [u[0] for u in universe]
    u_step = [(u[1], u[2]) for u in universe]
    u_ord = [occupant.get(step, INF) for step in u_step]
    lane = sheet.settings["lane"]
    for k in ords:
        t = sheet.tiles[k]
        w, region, build = t["w"], t["region"], sheet.tile_build[k]
        own = block_key(t["i"], t["j"], w)
        bound = (math.isqrt(own[0]) + 2 * w + 4) ** 2
        n = bisect.bisect_right(u_d, bound)
        holes = [s for s, o in zip(itertools.islice(u_step, n), itertools.islice(u_ord, n)) if o >= k]
        seen: set[tuple[int, int]] = set()
        for i0, j0 in holes:
            if not sheet.owns(region, i0, j0, build):
                continue
            for i in range(i0 - w + 1, i0 + 1):
                if (i, j0) in seen:
                    continue
                seen.add((i, j0))
                key = block_key(i, j0, w)
                if key >= own:
                    continue
                if not all(occupant.get((i + s, j0), INF) >= k for s in range(w)):
                    continue
                block = {"i": i, "j": j0, "w": w}
                if any(lane_in_polar(block, row["tick"], row["begins"], lane) for row in sheet.lanes):
                    continue
                facts(sheet, f"tile {k} of {region} stands at ({t['i']},{t['j']}), and block ({i},{j0}) of width {w} was free, nearer, and the region's", found)
    return found


# ---------------------------------------------------------------------------------------
# (g) Threads
# ---------------------------------------------------------------------------------------


def expected_threads(sheet: Sheet, wanted: set[int] | None = None) -> list[tuple]:
    """4.18: for each character a tile is written with, taken at its first slot, a thread to the
    nearest tile before it in `ord` written with the same character, nearest between the centres of the
    two slots that hold it (the earlier tile's first slot of it too), of two equally near the smaller
    `ord`. A gap makes none. A stitch is a thread whose squared length is at most `stitch_max`.
    Returns (a, b, slot_a, slot_b, stitch) for the tiles in `wanted`, or for all."""
    stitch_max = sheet.settings["stitch_max"]
    family: dict[str, list[tuple[int, str, int, int, int]]] = defaultdict(list)
    out: list[tuple] = []
    for t in sheet.tiles:
        firsts: dict[str, int] = {}
        for s, c in enumerate(t["slots"]):
            if c is not None and c not in firsts:
                firsts[c] = s
        for c, s in firsts.items():
            if wanted is None or t["ord"] in wanted:
                best = None
                for o, node, i, j, sb in family[c]:
                    dx = (t["i"] + s) - (i + sb)
                    dy = 2 * (t["j"] - j)
                    d2 = dx * dx + dy * dy
                    if best is None or d2 < best[0] or (d2 == best[0] and o < best[1]):
                        best = (d2, o, node, sb)
                if best is not None:
                    out.append((t["node"], best[2], s, best[3], best[0] <= stitch_max))
        for c, s in firsts.items():
            family[c].append((t["ord"], t["node"], t["i"], t["j"], s))
    return out


def check_g(sheet: Sheet, ords: list[int] | None) -> list[str]:
    """(g) The threads worked out again by 4.18 are the file's, with `stitch` true exactly where the
    squared length between the slots' centres is at most `stitch_max`. On the tiles of `ords` only,
    or on the whole sheet where `ords` is None."""
    found: list[str] = []
    wanted = None if ords is None else set(ords)
    nodes = None if wanted is None else {sheet.tiles[k]["node"] for k in wanted}
    mine = Counter(expected_threads(sheet, wanted))
    theirs = Counter(
        (th["a"], th["b"], th["slot_a"], th["slot_b"], th["stitch"])
        for th in sheet.threads
        if nodes is None or th["a"] in nodes
    )
    for thread, count in (mine - theirs).items():
        facts(sheet, f"a thread of 4.18 that the file lacks: {thread} x{count}", found)
    for thread, count in (theirs - mine).items():
        facts(sheet, f"a thread in the file that 4.18 does not give: {thread} x{count}", found)
    return found


# ---------------------------------------------------------------------------------------
# (i) The trial's counts
# ---------------------------------------------------------------------------------------


def near(value: float, wanted: float, share: float) -> bool:
    return abs(value - wanted) <= wanted * share


def tally(sheet: Sheet) -> dict[str, float]:
    chars = sum(1 for t in sheet.tiles for c in t["slots"] if c is not None)
    squares = sum(
        1 for t in sheet.tiles if t["kind"] == "word" and len(t["slots"]) >= 2 for c in t["slots"] if c is not None
    )
    reach = max(math.hypot(x, y) for t in sheet.tiles for x, y in corners(t))
    return dict(
        tiles=len(sheet.tiles),
        chars=chars,
        squares=squares,
        threads=len(sheet.threads),
        stitches=sum(1 for th in sheet.threads if th["stitch"]),
        marks=sum(1 for r in sheet.regions.values() if r["marks"]),
        regions=len(sheet.regions),
        reach=reach,
    )


def stage_count(
    sheet: Sheet, p: float, width: float = 1400, height: float = 813, cx: float = 0.0, cy: float = 0.0
) -> tuple[int, int]:
    """Tiles (and their characters) whose block touches the stage, the middle of the stage standing on the sheet
    at (`cx`, `cy`) units, the stage widened on every side by 1 unit and 16 px, that is by `1 + 16 / p` units,
    and the touch by strict inequalities."""
    wide = 1 + 16 / p
    hx, hy = width / 2 / p + wide, height / 2 / p + wide
    tiles = chars = 0
    for t in sheet.tiles:
        if t["i"] < cx + hx and t["i"] + t["w"] > cx - hx and 2 * t["j"] < cy + hy and 2 * t["j"] + 2 > cy - hy:
            tiles += 1
            chars += sum(1 for c in t["slots"] if c is not None)
    return tiles, chars


SLIDE_POSITIONS = 240


def slide_middles(reach: float) -> list[tuple[float, float]]:
    """The trial's slide (file 08 section 4.7, and the plan's words): for n from 0 to 239 and t = n / 239, the middle
    of the stage stands on the sheet at x = (2t - 1) x reach x 0.8 and y = sin(9t) x reach x 0.3 units, the sine of
    9t radians."""
    out = []
    for n in range(SLIDE_POSITIONS):
        t = n / (SLIDE_POSITIONS - 1)
        out.append(((2 * t - 1) * reach * 0.8, math.sin(9 * t) * reach * 0.3))
    return out


def slide_most(sheet: Sheet, p: float, reach: float, width: float = 1400, height: float = 813) -> tuple[int, int]:
    """The most tiles and the most characters, each taken over the 240 positions of the slide, with the margin."""
    wide = 1 + 16 / p
    hx, hy = width / 2 / p + wide, height / 2 / p + wide
    rows = [
        (t["i"], t["i"] + t["w"], 2 * t["j"], 2 * t["j"] + 2, sum(1 for c in t["slots"] if c is not None))
        for t in sheet.tiles
    ]
    most_tiles = most_chars = 0
    for cx, cy in slide_middles(reach):
        tiles = chars = 0
        for x0, x1, y0, y1, c in rows:
            if x0 < cx + hx and x1 > cx - hx and y0 < cy + hy and y1 > cy - hy:
                tiles += 1
                chars += c
        most_tiles, most_chars = max(most_tiles, tiles), max(most_chars, chars)
    return most_tiles, most_chars


def whole_size(sheet: Sheet, width: float = 1400, height: float = 813) -> float:
    """The greatest `p` at which every block is on the stage with one unit to spare on each side."""
    x = max(max(abs(t["i"]), abs(t["i"] + t["w"])) for t in sheet.tiles)
    y = max(max(abs(2 * t["j"]), abs(2 * t["j"] + 2)) for t in sheet.tiles)
    return min(width / 2 / (x + 1), height / 2 / (y + 1))


SETTINGS_4_16 = {
    "region_min": 8, "span_min": 80, "top_span_min": 300, "lane": 1.4, "slice_raise": 4, "pattern_max": 7,
    "stitch_max": 5, "lane_room": 3.4, "mark_count": 3,
}  # fmt: skip


def check_settings(sheet: Sheet) -> list[str]:
    """(i, first) The values of 4.16 that the placement used, as `settings` says, are 4.16's own; a mismatch
    shows once, here, and the other checks go on reading `settings`."""
    found: list[str] = []
    for name, wanted in SETTINGS_4_16.items():
        if name not in sheet.settings:
            facts(sheet, f"settings has no {name}", found)
        elif sheet.settings[name] != wanted:
            facts(sheet, f"settings.{name} is {sheet.settings[name]}, and 4.16 has {wanted}", found)
    return found


def check_i(sheet: Sheet) -> list[str]:
    """(i) The settings are 4.16's; the trial's counts, within the margins the plan gives; and the file's own
    `counts` are what the reply holds."""
    found: list[str] = check_settings(sheet)
    mine = tally(sheet)
    for name, value in sheet.counts.items():
        if name in mine and abs(mine[name] - value) > (0.06 if name == "reach" else 0):
            facts(sheet, f"counts.{name} is {value}, and the reply holds {mine[name]}", found)
    if sheet.name == "day":
        if mine["tiles"] != 667:
            facts(sheet, f"day has {mine['tiles']} tiles, not 667", found)
        size = whole_size(sheet)
        if abs(size - 8.65) > 0.05:
            facts(sheet, f"day's whole size on 1,400 by 813 px is {size:.3f}, not 8.65 within 0.05", found)
    if sheet.name == "mid":
        for name, wanted, share in (
            ("tiles", 13000, 0),
            ("chars", 29089, 0.01),
            ("squares", 28237, 0.01),
            ("threads", 28134, 0.01),
            ("reach", 213.9, 0.01),
        ):  # the stitches are held by (g) alone: the trial's 376 belong to the trial's order of placing
            if not near(mine[name], wanted, share):
                facts(sheet, f"mid has {name} {mine[name]}, the trial {wanted} within {share:.0%}", found)
        for name, wanted in (("marks", 47), ("regions", 50)):
            if abs(mine[name] - wanted) > 2:
                facts(sheet, f"mid has {name} {mine[name]}, the trial {wanted} within 2", found)
        for p, want_tiles, want_chars in ((7, 3708, 7976), (8, 2860, 6156), (20, 544, None)):
            tiles, chars = slide_most(sheet, p, sheet.counts["reach"])
            if not near(tiles, want_tiles, 0.02):
                facts(sheet, f"at {p} px mid shows at most {tiles} tiles over the slide, the trial {want_tiles} within 2%", found)
            if want_chars is not None and not near(chars, want_chars, 0.02):
                facts(sheet, f"at {p} px mid shows at most {chars} characters over the slide, the trial {want_chars} within 2%", found)
        if sheet.settings["builds"] != [667, 1400, 2800, 5600, 9000, 13000]:
            facts(sheet, f"mid's builds are {sheet.settings['builds']}", found)
    if sheet.name == "full":
        if mine["tiles"] != 60000:
            facts(sheet, f"full has {mine['tiles']} tiles, not 60000", found)
        widened = sheet.settings.get("widened_from") is not None or sheet.settings["pool"] > 822
        share = 0.05 if widened else 0.02
        if not near(mine["reach"], 525, share):
            facts(sheet, f"full reaches {mine['reach']:.1f} units, not 525 within {share:.0%}", found)
        distinct = len({c for t in sheet.tiles for c in t["slots"] if c is not None})
        if distinct < 0.99 * sheet.settings["pool"]:
            facts(sheet, f"full holds {distinct} distinct characters of a pool of {sheet.settings['pool']}", found)
        if sheet.settings["builds"] != [667, 1400, 2800, 5600, 9000, 13000, 20000, 30000, 45000, 60000]:
            facts(sheet, f"full's builds are {sheet.settings['builds']}", found)
    if sheet.settings["seed"] != 20261218:
        facts(sheet, f"the seed is {sheet.settings['seed']}", found)
    return found


# ---------------------------------------------------------------------------------------
# (j) and (k)
# ---------------------------------------------------------------------------------------


def check_j(full: Sheet, mid: Sheet) -> list[str]:
    """(j) The rows of `full` with `ord` under 13,000, and its regions and spans of builds 1 to 6, are `mid`'s."""
    found: list[str] = []
    n = len(mid.tiles)
    if full.tiles[:n] != mid.tiles:
        for a, b in zip(full.tiles[:n], mid.tiles):
            if a != b:
                facts(full, f"row {a['ord']} of full is not mid's: {a} against {b}", found)
                break
    if full.tile_build[:n] != mid.tile_build:
        facts(full, "the builds of the first 13,000 tiles are not mid's", found)
    early = {r for r, b in full.region_build.items() if b <= 6}
    if early != set(mid.regions):
        facts(full, f"the regions of builds 1 to 6 are not mid's: {sorted(early ^ set(mid.regions))[:5]}", found)
    for r in early & set(mid.regions):
        keys = ("region", "parent", "concept", "category")
        if any(full.regions[r][k] != mid.regions[r][k] for k in keys):
            facts(full, f"region {r} is not mid's", found)
        if full.spans[r] != mid.spans[r]:
            facts(full, f"the span of {r} is not mid's", found)
        if full.region_build[r] != mid.region_build[r]:
            facts(full, f"the build of {r} is not mid's", found)
    return found


def check_k(sheet: Sheet) -> list[str]:
    """(k) Each region with a mark has its `x` and `y` at the centre of its built tile nearest the mean of
    its built tiles' centres, sub-regions' included, and of several such the first in 4.3's order (`ord`)."""
    found: list[str] = []
    under: dict[str, list[dict]] = defaultdict(list)
    for t in sheet.tiles:
        at = t["region"]
        while at:
            under[at].append(t)
            at = sheet.regions[at]["parent"]
    for name, region in sheet.regions.items():
        if len(region["marks"]) > 1:
            facts(sheet, f"{name} holds {len(region['marks'])} marks, and the sheet shows one", found)
        if not region["marks"]:
            continue
        mine = under.get(name, [])
        if not mine:
            facts(sheet, f"{name} has a mark and no tile", found)
            continue
        n = len(mine)
        sx = sum(2 * t["i"] + t["w"] for t in mine)  # doubled units, so that every centre is a whole number
        sy = sum(4 * t["j"] + 2 for t in mine)
        best = min((n * (2 * t["i"] + t["w"]) - sx) ** 2 + (n * (4 * t["j"] + 2) - sy) ** 2 for t in mine)
        nearest = [
            t
            for t in mine
            if (n * (2 * t["i"] + t["w"]) - sx) ** 2 + (n * (4 * t["j"] + 2) - sy) ** 2 == best
        ]
        centres = {((2 * t["i"] + t["w"]) / 2, (4 * t["j"] + 2) / 2) for t in nearest}
        if (region["x"], region["y"]) not in centres:
            facts(sheet, f"the mark of {name} is at ({region['x']},{region['y']}), not at the centre of its nearest tile {sorted(centres)[:3]}", found)
    return found
