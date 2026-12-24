"""The readings that statement 22's test makes of a scripted run's log: the blue line, the take-back and the pick worked out from a
line's own fields (SESSION.md, "What statements 17 and 22 hold the scripted run of round 5d to").

Standard library alone. Each function takes lines of a log as `(kind, fields)` pairs in the order they stand in and returns the problems it
found, as sentences: an empty list says the claim holds. They are pure, so that each is tried on a log made up by hand
(`test_s022_blue_line.py` holds such a log for the checks' own tests). A rule's value (`at_press` or `back300`) is read from each
line's own `rule`: no claim holds the value in force.
"""

from __future__ import annotations

from f6_taps import number

Line = tuple[str, dict[str, str]]

LEGS_D = ("marks", "click-mid-1", "click-mid-2", "click-tempt", "click-full", "click-12", "click-48", "free")
NOTHING_PICKED = ("fingers", "no_record", "no_touch", "leg")
RULES = ("at_press", "back300")

AZURITE = (30, 90, 168)
BLANK = (255, 255, 255)
INK = (0, 0, 0)
# Each reading of the two marks (SESSION.md, "Round 5d's lines", `marker-check`): what its `expect` is to be (a colour, `mix` for
# a mix of Azurite and Blank, `own` for the plate's own colour) and the greatest `diff` that is right.
PICK_STATES = tuple(f"pick-state-{s}" for s in ("filled", "guide", "unmet", "frontier", "inferred", "pattern"))
MARK_READINGS: dict[str, tuple[tuple[int, int, int] | str, int]] = {
    "pick-plate": (AZURITE, 0),
    "pick-plate-line": (AZURITE, 0),
    "pick-plate-char": (BLANK, 124),
    "pick-plate-rest": ("mix", 2),
    "pick-ring": (AZURITE, 0),
    "pick-ring-width": (AZURITE, 0),  # and `past`, just beyond the ring's inner edge, is `PAST_LEAST` or more from Azurite
    "pick-ring-line": (AZURITE, 0),
    "pick-ring-inside": ("own", 2),
    "pick-line-outer": (AZURITE, 0),
    **{name: ("mix", 2) for name in PICK_STATES},
}
PAST_LEAST = 40
PICK_IN_MARKS = tuple(n for n in MARK_READINGS if n not in PICK_STATES)


def d_lines(log: list[Line]) -> list[Line]:
    """The lines of round 5d's legs, each leg from its `leg` line to the line before the next `leg` line, in the log's order (the
    panels between them stand in the lines of the leg before). Lines before the first of them are not."""
    out: list[Line] = []
    inside = False
    for kind, fields in log:
        if kind == "leg":
            inside = fields.get("name") in LEGS_D
        if inside:
            out.append((kind, fields))
    return out


def take_back(under: str, earlier: str, path_mm: str, depth_mm: str) -> tuple[bool, str]:
    """Whether the take-back acts, and the tile it leaves the line on: it acts where `earlier` is a tile other than `under`, the
    path is under 1.5 mm and the depth is a number under 0.2 mm."""
    path, depth = number(path_mm), number(depth_mm)
    acts = earlier != "none" and earlier != under and path is not None and path < 1.5 and depth is not None and depth < 0.2
    return acts, (earlier if acts else under)


def lift_problems(lines: list[Line]) -> list[str]:
    out = []
    for kind, f in lines:
        if kind != "lift":
            continue
        acts, left = take_back(f["under"], f["earlier"], f["path_mm"], f["depth_mm"])
        if f.get("acted") != ("1" if acts else "0"):
            out.append(f"lift n={f.get('n')}: acted={f.get('acted')}, the take-back says {int(acts)} from its own fields")
        if f.get("left") != left:
            out.append(f"lift n={f.get('n')}: left={f.get('left')}, the take-back leaves {left}")
    return out


def lift_select_problems(lines: list[Line]) -> list[str]:
    """A `select` line with `by=lift` whose `tile` is the `left` of the lift before it stands directly after each `lift` line with
    `acted=1`, and after no other line."""
    out = []
    for i, (kind, f) in enumerate(lines):
        before = lines[i - 1] if i else None
        if kind == "select" and f.get("by") == "lift":
            if before is None or before[0] != "lift" or before[1].get("acted") != "1" or before[1].get("left") != f.get("tile") or f.get("what") != "tile":
                out.append(f"select by=lift at {f.get('at')} does not stand directly after the acted lift naming its tile")
        if kind == "lift" and f.get("acted") == "1":
            after = lines[i + 1] if i + 1 < len(lines) else None
            if after is None or after[0] != "select" or after[1].get("by") != "lift" or after[1].get("tile") != f.get("left"):
                out.append(f"lift n={f.get('n')} acted=1 has no `select` by=lift of its `left` directly after it")
    return out


def downs(lines: list[Line]) -> list[dict[str, str]]:
    return [f for k, f in lines if k == "click" and f.get("edge") == "down"]


def click_rule_problems(lines: list[Line]) -> list[str]:
    return [f"click n={f.get('n')}: rule={f.get('rule')}" for f in downs(lines) if f.get("rule") not in RULES]


def back300_problems(lines: list[Line]) -> list[str]:
    out = []
    for f in downs(lines):
        if number(f.get("path_mm")) is None:
            if f.get("back300") != "none":
                out.append(f"click n={f.get('n')}: path_mm none but back300={f.get('back300')}")
            continue
        _, left = take_back(f["at_press"], f["earlier"], f["path_mm"], f["depth_mm"])
        if f.get("back300") != left:
            out.append(f"click n={f.get('n')}: back300={f.get('back300')}, the take-back from its own fields gives {left}")
    return out


def picked_problems(lines: list[Line]) -> list[str]:
    out = []
    lifts = {f["n"]: f for k, f in lines if k == "lift"}
    for f in downs(lines):
        name = f.get("n")
        if f.get("why") in NOTHING_PICKED:
            want = "none"
        elif f.get("how") == "tap":
            lift = lifts.get(f.get("lift_n", "none"))
            down_at, up_at = number(f.get("down_at")), number(lift.get("up_at")) if lift else None
            want = lift["left"] if lift and down_at is not None and up_at is not None and down_at - up_at <= 300 else "none"
        else:
            want = f.get(f.get("rule", ""), "?")
        if f.get("picked") != want:
            out.append(f"click n={name} how={f.get('how')} rule={f.get('rule')} why={f.get('why')}: picked={f.get('picked')}, wanted {want}")
    return out


def effect_problems(lines: list[Line]) -> list[str]:
    out = []
    for f in downs(lines):
        picked, before = f.get("picked", "none"), f.get("before", "none")
        if f.get("why") != "none":
            want = "none"
        elif picked != "none" and before == "none":
            want = "select"
        elif picked != "none" and picked != before:
            want = "move"
        elif picked != "none":
            want = "keep"
        elif before != "none":
            want = "clear"
        else:
            want = "none"
        if f.get("effect") != want:
            out.append(f"click n={f.get('n')}: effect={f.get('effect')}, wanted {want}")
    return out


def pick_problems(lines: list[Line]) -> list[str]:
    """A `pick` line with `by=click`, whose `tile` is the click's `picked` and whose `click_n` is the click's `n`, stands directly
    after each `click` line with `edge=down` whose effect is `select`, `move` or `clear`, and after no other `click` line."""
    out = []
    for i, (kind, f) in enumerate(lines):
        after = lines[i + 1] if i + 1 < len(lines) else None
        if kind == "click" and f.get("edge") == "down":
            wants = f.get("effect") in ("select", "move", "clear")
            has = after is not None and after[0] == "pick" and after[1].get("by") == "click"
            if wants != has:
                out.append(f"click n={f.get('n')} effect={f.get('effect')}: pick directly after it is {has}")
            if wants and has:
                p = after[1]
                want_tile = "none" if f.get("effect") == "clear" else f.get("picked")
                if p.get("click_n") != f.get("n") or p.get("tile") != want_tile:
                    out.append(f"click n={f.get('n')}: its pick names click_n={p.get('click_n')} tile={p.get('tile')}, wanted {f.get('n')} {want_tile}")
                if (p.get("what") == "none") != (p.get("tile") == "none"):
                    out.append(f"click n={f.get('n')}: its pick's what={p.get('what')} does not agree with its tile={p.get('tile')}")
        if kind == "pick" and f.get("by") == "click":
            before = lines[i - 1] if i else None
            if before is None or before[0] != "click" or before[1].get("edge") != "down":
                out.append(f"pick at {f.get('at')} by=click does not stand directly after a click down")
    return out


def drawn_problems(lines: list[Line], log: list[Line]) -> list[str]:
    """Each `pick` line's `drawn`: `none` where its `what` is `none` and in `marks`, else the `which` of the last `mark` line before it
    (in the whole log), whatever its own `plate` says. Before any `mark` line the mark is `ring`."""
    out = []
    last_mark = "ring"
    seen = {id(f) for _, f in lines}
    for kind, f in log:
        if kind == "mark":
            last_mark = f.get("which", last_mark)
        if kind != "pick" or id(f) not in seen:
            continue
        want = "none" if (f.get("what") == "none" or f.get("leg") == "marks") else last_mark
        if f.get("drawn") != want:
            out.append(f"pick at {f.get('at')} leg={f.get('leg')}: drawn={f.get('drawn')}, wanted {want}")
    return out


def channels_of(text: str | None) -> tuple[int, int, int] | None:
    """`r,g,b` as three numbers from 0 to 255, or nothing where it is not that."""
    parts = (text or "").split(",")
    if len(parts) != 3 or not all(p.isdigit() and int(p) <= 255 for p in parts):
        return None
    return (int(parts[0]), int(parts[1]), int(parts[2]))


def apart(a: tuple[int, int, int], b: tuple[int, int, int]) -> int:
    """The greatest difference of a channel between two colours."""
    return max(abs(x - y) for x, y in zip(a, b))


def from_mix(colour: tuple[int, int, int]) -> float:
    """How far a colour is from the nearest mix of Azurite and Blank, `a` in steps of 1/255, by the greatest channel difference."""
    return min(max(abs(x + k / 255 * (y - x) - c) for x, y, c in zip(AZURITE, BLANK, colour)) for k in range(256))


def reading_problems(found: list[dict[str, str]], names: tuple[str, ...]) -> list[str]:
    """The `marker-check` lines of the two marks: exactly one line of each name in `names` and none of another; `got` and `expect`
    colours; `diff` the greatest channel difference of the two, worked out here, and within the name's bound; and `expect` held to
    what it is to be (`MARK_READINGS`), so that the page cannot pass by naming the colour it finds. A character on the blue plate
    is read nearer Blank than Ink as well. A line of a still (`PICK_STATES`) is held besides to its `low` pixel being Azurite, and
    `pick-ring-width` to its `past` pixel not being."""
    out = []
    got_names = sorted(f.get("what", "?") for f in found)
    if got_names != sorted(names):
        out.append(f"the readings are {got_names}, wanted one each of {sorted(names)}")
    for f in found:
        what = f.get("what", "?")
        if what not in MARK_READINGS:
            continue
        wanted, bound = MARK_READINGS[what]
        got, expect = channels_of(f.get("got")), channels_of(f.get("expect"))
        if got is None or expect is None:
            out.append(f"{what}: got={f.get('got')} expect={f.get('expect')}, no reading was made")
            continue
        diff = apart(got, expect)
        if f.get("diff") != str(diff):
            out.append(f"{what}: diff={f.get('diff')}, but got and expect differ by {diff}")
        if diff > bound:
            out.append(f"{what}: got={f.get('got')} is {diff} from expect={f.get('expect')}, over {bound}")
        if isinstance(wanted, tuple) and expect != wanted:
            out.append(f"{what}: expect={f.get('expect')}, wanted {','.join(map(str, wanted))}")
        if wanted == "mix" and from_mix(expect) > 1:
            out.append(f"{what}: expect={f.get('expect')} is no mix of Azurite and Blank")
        if wanted == "own" and apart(expect, AZURITE) < 100:
            out.append(f"{what}: expect={f.get('expect')} is within 100 of Azurite, so it is not the plate's own colour")
        if what == "pick-plate-char" and apart(got, BLANK) >= apart(got, INK):
            out.append(f"{what}: got={f.get('got')} is not nearer Blank than Ink")
        if what in PICK_STATES:
            out += low_problems(what, f)
        if what == "pick-ring-width":
            out += past_problems(what, f)
    return out


def low_problems(what: str, f: dict[str, str]) -> list[str]:
    """A still's second pixel, the one `pick-plate` reads: `low_expect` Azurite, `low_diff` that of `low` from it, and 0."""
    low, expect = channels_of(f.get("low")), channels_of(f.get("low_expect"))
    if low is None or expect != AZURITE:
        return [f"{what}: low={f.get('low')} low_expect={f.get('low_expect')}, a reading of Azurite is wanted"]
    diff = apart(low, expect)
    out = [f"{what}: low_diff={f.get('low_diff')}, but low and low_expect differ by {diff}"] if f.get("low_diff") != str(diff) else []
    return out + ([f"{what}: low={f.get('low')} is not Azurite: the plate is not filled with it"] if diff else [])


def past_problems(what: str, f: dict[str, str]) -> list[str]:
    """The pixel just beyond the ring's inner edge: `past_diff` that of `past` from Azurite, and `PAST_LEAST` or more."""
    past = channels_of(f.get("past"))
    if past is None:
        return [f"{what}: past={f.get('past')}, no reading was made"]
    diff = apart(past, AZURITE)
    out = [f"{what}: past_diff={f.get('past_diff')}, but past differs from Azurite by {diff}"] if f.get("past_diff") != str(diff) else []
    return out + ([f"{what}: past={f.get('past')} is {diff} from Azurite, under {PAST_LEAST}: the ring is wider than it is to be"] if diff < PAST_LEAST else [])


def choice_problems(lines: list[Line]) -> list[str]:
    out = []
    by_n = {(f.get("leg"), f.get("n")): f for f in downs(lines)}
    for k, f in lines:
        if k != "choice":
            continue
        click = by_n.get((f.get("leg"), f.get("click_n")))
        if f.get("how") != "click":
            out.append(f"choice n={f.get('n')} leg={f.get('leg')}: how={f.get('how')}")
        if click is None:
            out.append(f"choice n={f.get('n')} leg={f.get('leg')}: names no click down (click_n={f.get('click_n')})")
            continue
        if f.get("selected") != click.get("picked"):
            out.append(f"choice n={f.get('n')} leg={f.get('leg')}: selected={f.get('selected')}, its click picked {click.get('picked')}")
        right = "1" if f.get("selected") == f.get("target") else "0"
        if f.get("right") != right:
            out.append(f"choice n={f.get('n')} leg={f.get('leg')}: right={f.get('right')}, wanted {right}")
    return out
