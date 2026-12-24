"""A very small sheet placed by brute force, to try the checks of `f6_sheet.py` on a sheet that is right
and on sheets that are each wrong in one way.

The placer here is written apart from the checks: it asks every block of a window, one by one, and
holds its own slow reading of a step's owner. It follows file 08 section 4.3 for the first build.
"""

from __future__ import annotations

import copy
import math

from f6_sheet import TURN, block_key, lane_in_polar

SETTINGS = {
    "region_min": 8, "span_min": 80, "top_span_min": 300, "lane": 1.4, "slice_raise": 4, "pattern_max": 7,
    "stitch_max": 5, "lane_room": 3.4, "mark_count": 3, "seed": 20261218, "builds": [30], "pool": 8,
    "widened_from": None, "covered_sha256": None,
}  # fmt: skip

# Three regions of the top level, the first with a sub-region at its start; each span from..to in ticks.
SPANS = [
    ("r1", None, 0, 2400),
    ("r1a", "r1", 0, 500),
    ("r2", None, 2400, 4400),
    ("rest", None, 4400, 7200),
]  # the wedges are 2400, 2000 and 2800 wide, so that a lane's `begins` is told by the narrower of two
CHARS = ["char:a", "char:b", "char:c", "char:d", "char:e", "char:f", "char:g", "char:h"]
REGION_OF_WORD = ["r1a", "r1", "r2", "rest", "r1a", "r2", "rest", "r1"]


def lane_begins(width: int) -> int:
    value = 16 * (3.4 * TURN / (2 * math.pi * width)) ** 2
    return math.ceil(value)


def lanes() -> list[dict]:
    """One lane at each boundary of the top level, on the side of the region before it: at the `from` of the
    region after it, the last boundary being tick 0. `n` is the narrower of the two wedges."""
    top = [(a, b) for _, parent, a, b in SPANS if not parent]
    rows = []
    for k, (a, b) in enumerate(top):
        c, d = top[(k + 1) % len(top)]
        rows.append({"tick": c, "begins": lane_begins(min(b - a, d - c))})
    return rows


def slow_owner(i: int, j: int, spans: dict[str, tuple]) -> str | None:
    """The innermost span that holds the step, found by taking each span in turn and keeping the deepest."""
    sx, sy = 4 * i + 2, 8 * j + 4
    angle = math.degrees(math.atan2(sx, -sy)) % 360 / 360 * TURN
    best, depth = None, -1
    for name, (parent, start, end) in spans.items():
        if start <= angle < end:
            d, at = 0, parent
            while at:
                d += 1
                at = spans[at][0]
            if d > depth:
                best, depth = name, d
    return best


def widths_for(index: int) -> list[str | None]:
    pool = CHARS
    if index % 9 == 4:  # a pattern: two characters round a gap
        return [pool[index % 8], None, pool[(index + 3) % 8]]
    n = 1 + index % 3
    return [pool[(index * 3 + k) % 8] for k in range(n)]


def place(skip: int | None = None) -> dict:
    """Places 30 tiles one after another by the rule of 4.3, and returns the sheet as `--sheets-out`
    writes it. For `skip`, that tile takes the second block of its order (a fault, for the checks to find)."""
    spans = {name: (parent, a, b) for name, parent, a, b in SPANS}
    lane_rows = lanes()
    taken: set[tuple[int, int]] = set()
    tiles = []
    for index in range(30):
        region = REGION_OF_WORD[index % len(REGION_OF_WORD)]
        slots = widths_for(index)
        w = len(slots) + 1
        candidates = []
        for j in range(-14, 14):
            for i in range(-30, 30):
                block = [(i + s, j) for s in range(w)]
                if any(step in taken for step in block):
                    continue
                if not any(slow_owner(*step, spans) == region for step in block):
                    continue
                probe = {"i": i, "j": j, "w": w}
                if any(lane_in_polar(probe, row["tick"], row["begins"], 1.4) for row in lane_rows):
                    continue
                candidates.append((block_key(i, j, w), i, j))
        candidates.sort()
        _, i, j = candidates[1 if skip == index else 0]
        taken.update((i + s, j) for s in range(w))
        kind = "pattern" if None in slots else "word"
        tiles.append({
            "node": f"{kind}:t{index}", "kind": kind, "ord": index, "i": i, "j": j, "w": w, "region": region,
            "written": [], "slots": slots, "technical": False,
        })  # fmt: skip
    # Threads by 4.18, in the plainest loops: the nearest earlier tile written with each character.
    threads = []
    for t in tiles:
        done = set()
        for s, c in enumerate(t["slots"]):
            if c is None or c in done:
                continue
            done.add(c)
            best = None
            for u in tiles[: t["ord"]]:
                if c in u["slots"]:
                    sb = u["slots"].index(c)
                    dx = (t["i"] + 1 + s) - (u["i"] + 1 + sb)
                    dy = (2 * t["j"] + 1) - (2 * u["j"] + 1)
                    d2 = dx * dx + dy * dy
                    if best is None or d2 < best[0] or (d2 == best[0] and u["ord"] < best[1]["ord"]):
                        best = (d2, u, sb)
            if best:
                threads.append({"a": t["node"], "b": best[1]["node"], "slot_a": s, "slot_b": best[2], "stitch": best[0] <= 5})
    regions = []
    for name, parent, _, _ in SPANS:
        mine = [t for t in tiles if t["region"] == name or (name == "r1" and t["region"] == "r1a")]
        mx = sum(t["i"] + t["w"] / 2 for t in mine) / len(mine)
        my = sum(2 * t["j"] + 1 for t in mine) / len(mine)
        pick = min(mine, key=lambda t: ((t["i"] + t["w"] / 2 - mx) ** 2 + (2 * t["j"] + 1 - my) ** 2, t["ord"]))
        regions.append({
            "region": name, "parent": parent, "concept": f"concept:{name}", "category": None,
            "marks": [{"word": "word:x", "asset": "stand-in:0"}],
            "x": pick["i"] + pick["w"] / 2, "y": 2 * pick["j"] + 1,
        })  # fmt: skip
    return {
        "sheet": "tiny",
        "settings": dict(SETTINGS),
        "reply": {
            "content_version": "000000000000",
            "tiles": tiles,
            "regions": regions,
            "spans": [{"region": n, "from": a, "to": b, "inner": 0} for n, _, a, b in SPANS],
            "lanes": lane_rows,
            "threads": threads,
        },
        "made": {"tile_build": [1] * 30, "region_build": {n: 1 for n, *_ in SPANS}},
        "counts": {}, "checks": {"overlaps": 0, "no_own_step": 0, "in_lane": 0, "span_faults": 0, "unplaced": 0},
    }  # fmt: skip


def with_slice() -> dict:
    """The sheet of `place()` with a later build's slice taken from the start of `r2`'s free arc (`r2` has no
    sub-region), and a region divided from that slice. The slice's `inner` is worked out here in plain loops, by
    4.4: one more than the greatest distance number of a step that a tile of `r2` of the first build holds and
    whose centre lies within the slice's angles. Its width is the least from 300 ticks on that takes in such a step."""
    sheet = place()
    host = next(s for s in sheet["reply"]["spans"] if s["region"] == "r2")
    own = [t for t in sheet["reply"]["tiles"] if t["region"] == "r2"]

    def reach(start: int, end: int) -> list[int]:
        found = []
        for t in own:
            for k in range(t["w"]):
                sx, sy = 4 * (t["i"] + k) + 2, 8 * t["j"] + 4
                angle = math.degrees(math.atan2(sx, -sy)) % 360 / 360 * TURN
                if start <= angle < end:
                    found.append(sx * sx + sy * sy)
        return found

    width = 300
    while not reach(host["from"], host["from"] + width):
        width += 100
        assert host["from"] + width < host["to"] - 160, "no step of r2 lies near the start of its span"
    start, end = host["from"], host["from"] + width
    inner = 1 + max(reach(start, end))
    sheet["reply"]["regions"] += [
        {"region": "r2n", "parent": "r2", "concept": "concept:r2n", "category": None, "marks": [], "x": 0, "y": 0},
        {"region": "r2n1", "parent": "r2n", "concept": "concept:r2n1", "category": None, "marks": [], "x": 0, "y": 0},
    ]  # fmt: skip
    sheet["reply"]["spans"] += [
        {"region": "r2n", "from": start, "to": end, "inner": inner},
        {"region": "r2n1", "from": start, "to": start + 100, "inner": inner},
    ]  # fmt: skip
    sheet["made"]["region_build"].update({"r2n": 2, "r2n1": 2})
    return sheet


def mutants() -> dict[str, tuple[str, dict]]:
    """Sheets each wrong in one way, with the letter of the check that has to find it."""
    out: dict[str, tuple[str, dict]] = {}

    def make(name: str, letter: str, change, base: dict | None = None) -> None:
        sheet = copy.deepcopy(base if base is not None else place())
        change(sheet)
        out[name] = (letter, sheet)

    def tile(sheet: dict, k: int) -> dict:
        return sheet["reply"]["tiles"][k]

    make("a tile of the wrong width", "a", lambda s: tile(s, 3).update(w=tile(s, 3)["w"] + 1))
    make("a gap in ord", "a", lambda s: tile(s, 5).update(ord=99))
    make("the harness's own count of faults", "a", lambda s: s["checks"].update(overlaps=1))
    make("two tiles on one step", "b", lambda s: tile(s, 9).update(i=tile(s, 2)["i"], j=tile(s, 2)["j"]))
    make("a tile in another region", "c", lambda s: tile(s, 6).update(region="r2" if tile(s, 6)["region"] != "r2" else "r1"))
    make("a gap in the spans", "e", lambda s: s["reply"]["spans"][2].update(to=s["reply"]["spans"][2]["to"] - 1))
    make("a top span that is narrow", "e", lambda s: [s["reply"]["spans"][0].update(to=250), s["reply"]["spans"][2].update(**{"from": 250})] and None)
    make("a sub-region over its parent's span", "e", lambda s: s["reply"]["spans"][1].update(to=2500))
    make("a thread that is not there", "g", lambda s: s["reply"]["threads"].pop(4))
    make("a stitch that is not one", "g", lambda s: s["reply"]["threads"][2].update(stitch=not s["reply"]["threads"][2]["stitch"]))
    make("a thread to the wrong slot", "g", lambda s: s["reply"]["threads"][0].update(slot_a=1 - s["reply"]["threads"][0]["slot_a"]))
    make("a mark off its tile", "k", lambda s: s["reply"]["regions"][2].update(x=s["reply"]["regions"][2]["x"] + 1))
    def into_a_lane(sheet: dict) -> None:
        # Moves tile 0 to a free block that lies in a lane (by the polar test): a fault for (d), and for others.
        taken = {(x, tl["j"]) for tl in sheet["reply"]["tiles"][1:] for x in range(tl["i"], tl["i"] + tl["w"])}
        w = tile(sheet, 0)["w"]
        for j in range(-14, 14):
            for i in range(-30, 30):
                probe = {"i": i, "j": j, "w": w}
                if any((i + s, j) in taken for s in range(w)):
                    continue
                if any(lane_in_polar(probe, r["tick"], r["begins"], 1.4) for r in sheet["reply"]["lanes"]):
                    tile(sheet, 0).update(i=i, j=j)
                    return
        raise AssertionError("no free block in a lane in the window")

    make("a tile in a lane", "d", into_a_lane)
    for key, other in (
        ("region_min", 9), ("span_min", 60), ("top_span_min", 250), ("lane", 1.5), ("slice_raise", 3), ("pattern_max", 6),
        ("stitch_max", 6), ("lane_room", 3.0), ("mark_count", 2),
    ):  # fmt: skip
        make(f"a settings.{key} that is not 4.16's", "i", lambda s, key=key, other=other: s["settings"].update({key: other}))
    make("a settings with no stitch_max", "i", lambda s: s["settings"].pop("stitch_max"))
    slice_sheet = with_slice()

    def span(sheet: dict, name: str) -> dict:
        return next(s for s in sheet["reply"]["spans"] if s["region"] == name)

    make("a slice whose inner is its host's, so that it takes steps the host's words stand on", "e", lambda s: span(s, "r2n").update(inner=0), slice_sheet)
    make("a slice whose inner is one too high", "e", lambda s: span(s, "r2n").update(inner=span(s, "r2n")["inner"] + 1), slice_sheet)
    make("a slice put further on in the free arc than its start", "e", lambda s: span(s, "r2n").update(**{"from": span(s, "r2n")["from"] + 100}), slice_sheet)
    make("a region divided from a slice with another inner", "e", lambda s: span(s, "r2n1").update(inner=span(s, "r2n1")["inner"] + 1), slice_sheet)
    lane_rows = place()["reply"]["lanes"]
    make("the lane at tick 0 left out", "L", lambda s: s["reply"]["lanes"].pop(next(k for k, r in enumerate(lane_rows) if r["tick"] == 0)))
    make("a lane left out", "L", lambda s: s["reply"]["lanes"].pop(0))
    make("a lane that begins one further in", "L", lambda s: s["reply"]["lanes"][0].update(begins=s["reply"]["lanes"][0]["begins"] - 1))
    make("a lane that begins by the wider wedge", "L", lambda s: s["reply"]["lanes"][1].update(begins=lane_begins(2800)))
    make("a lane that begins by the wrong wedge's width", "L", lambda s: s["reply"]["lanes"][0].update(begins=lane_begins(2400)))
    make("a lane on the other side of its boundary", "L", lambda s: s["reply"]["lanes"][0].update(tick=0 if s["reply"]["lanes"][0]["tick"] else 2400))
    make("a lane where there is no boundary", "L", lambda s: s["reply"]["lanes"].append({"tick": 1200, "begins": lane_begins(2400)}))
    make("a lane made twice", "L", lambda s: s["reply"]["lanes"].append(dict(s["reply"]["lanes"][0])))
    make("a nearer free block left empty", "f", lambda s: None, place(skip=12))
    return out
