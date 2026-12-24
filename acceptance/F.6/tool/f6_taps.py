"""The readings that statement 20's test makes of a scripted run's log: the rule of a tap worked out from a line's own fields
and the played path held to what it makes of them (SESSION.md, "What statement 20 holds the taps of a scripted run to").

Standard library alone. Each function takes the lines of a log, as `(kind, fields)` pairs in the order they stand in, and
returns the problems it found, as sentences: an empty list says the claim holds. They are pure, so that a check can be tried on a log
made up by hand without a run (`test_s020_taps.py` holds a log of that kind for the checks' own test).
"""

from __future__ import annotations

import re

Line = tuple[str, dict[str, str]]
PASS_OR_STOP = ("pass", "stop")


def number(text: str | None) -> float | None:
    """A field that is a number, and `None` where it is `none` or not there."""
    if text is None or text == "none":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def passings(leg: list[Line]) -> list[dict[str, str]]:
    return [f for k, f in leg if k == "pass"]


def asks(leg: list[Line]) -> list[dict[str, str]]:
    """The `pass` and `stop` lines of the leg, in order."""
    return [f for k, f in leg if k in PASS_OR_STOP]


def verdict(f: dict[str, str], earlier: list[dict[str, str]]) -> tuple[str, str]:
    """The rule's verdict for a `pass` line, from its own fields and the earlier `pass` and `stop` lines of the leg: the first
    case that applies. A tap is asked for in an earlier line where its `why` is `tapped`."""
    form = int(f["form"])
    if form == 0:
        return "none", "off"
    since = number(f.get("since_tap"))
    if form == 3 and since is not None and since < float(f["gap_ms"]):
        return "none", "gap"
    if any(e.get("why") == "tapped" and e.get("frame") == f["frame"] for e in earlier):
        return "none", "frame"
    stood = number(f.get("stood"))
    if form == 2 and stood is not None and stood < float(f["slow_ms"]):
        return "soft", "tapped"
    return "main", "tapped"


def rule_problems(leg: list[Line]) -> list[str]:
    out: list[str] = []
    seen: list[dict[str, str]] = []
    for kind, f in leg:
        if kind != "pass":
            if kind == "stop":
                seen.append(f)
            continue
        tap, why = verdict(f, seen)
        if (f.get("tap"), f.get("why")) != (tap, why):
            out.append(f"pass at {f.get('at')} (form {f.get('form')}, stood {f.get('stood')}, since_tap {f.get('since_tap')}, frame {f.get('frame')}): the rule gives {tap}/{why}, the line says {f.get('tap')}/{f.get('why')}")
        if (number(f.get("seq")) is not None) != (why == "tapped"):
            out.append(f"pass at {f.get('at')}: `seq` is {f.get('seq')} where `why` is {why}")
        seen.append(f)
    return out


def groups(leg: list[Line]) -> list[list[dict[str, str]]]:
    """The `pass` lines of the leg by touch: a group begins at a `pass` line `by=down` and runs to the next."""
    found: list[list[dict[str, str]]] = []
    for f in passings(leg):
        if f.get("by") == "down" or not found:
            found.append([])
        found[-1].append(f)
    return found


def path_problems(leg: list[Line]) -> list[str]:
    """The fields are what the played path makes them: the passings by a `down` stand `stood=none`; in each of the four touches
    of the forms 1, 2, 3 and 0 (11 passings, 12 in form 0 with the move onto A10) the passings to A1, A2 and A3 and the move back
    from paper onto A9 have `stood` within 50 ms of 300, those of A4, A5, A6 and A8 under 10; `since_tap` is `none` until the
    leg's first tap and then the `touch_at` of the line less that of the last `pass` or `stop` line before it with a number for `seq`."""
    out: list[str] = []
    for f in passings(leg):
        if f.get("by") == "down" and f.get("stood") != "none":
            out.append(f"pass at {f.get('at')} by a down has stood={f.get('stood')}")
    touches = groups(leg)
    if len(touches) < 5:
        return out + [f"{len(touches)} touches of passings, at least five wanted (four forms and the sheet `mid`)"]
    for index, (form, size) in enumerate(((1, 11), (2, 11), (3, 11), (0, 12))):
        group = touches[index]
        if len(group) != size or {int(f["form"]) for f in group} != {form}:
            out.append(f"touch {index + 1}: {len(group)} passings in forms {sorted({f['form'] for f in group})}, wanted {size} in form {form}")
            continue
        for place in (1, 2, 3, 10):
            stood = number(group[place].get("stood"))
            if stood is None or abs(stood - 300) > 50:
                out.append(f"touch {index + 1}, passing {place} (A{place if place < 10 else '9 again'}): stood {group[place].get('stood')}, within 50 ms of 300 wanted")
        for place in (4, 5, 6, 8):
            stood = number(group[place].get("stood"))
            if stood is None or stood >= 10:
                out.append(f"touch {index + 1}, passing {place}: stood {group[place].get('stood')}, under 10 wanted")
    last_tap: float | None = None
    for kind, f in leg:
        if kind not in PASS_OR_STOP:
            continue
        touch_at = number(f.get("touch_at"))
        if kind == "pass":
            since = number(f.get("since_tap"))
            if last_tap is None:
                if f.get("since_tap") != "none":
                    out.append(f"pass at {f.get('at')}: since_tap {f.get('since_tap')} before the leg's first tap")
            elif since is None or touch_at is None or abs(since - (touch_at - last_tap)) > 0.05:
                out.append(f"pass at {f.get('at')}: since_tap {f.get('since_tap')}, the last tap was {None if touch_at is None else touch_at - last_tap} before")
        if number(f.get("seq")) is not None and touch_at is not None:
            last_tap = touch_at
    return out


def frame_problems(leg: list[Line]) -> list[str]:
    """No two lines with a number for `seq` share a frame; forms 1, 2 and 3 each show the case that is theirs."""
    out: list[str] = []
    frames: dict[str, int] = {}
    for f in asks(leg):
        if number(f.get("seq")) is not None:
            frames[f["frame"]] = frames.get(f["frame"], 0) + 1
    out += [f"frame {frame} holds {n} taps" for frame, n in frames.items() if n > 1]
    ps = passings(leg)
    if not [f for f in ps if f["form"] == "1" and f["why"] == "frame"]:
        out.append("form 1 has no passing with why=frame")
    if not [f for f in ps if f["form"] == "2" and f["tap"] == "soft"]:
        out.append("form 2 has no passing with tap=soft")
    if not [f for f in ps if f["form"] == "3" and f["why"] == "gap"]:
        out.append("form 3 has no passing with why=gap")
    return out


def select_problems(leg: list[Line]) -> list[str]:
    """Each `pass` stands directly after a `select` of `by` down or move, `what=tile` and the same `tile`; each such `select` is
    followed so; no other `select` is, and no `pass` has `tile` equal to `from`. The cancel, the page's clearing and the move
    onto paper write none, and the move back from paper writes one (with `from=none`): the lines are read, not counted."""
    out: list[str] = []
    for i, (kind, f) in enumerate(leg):
        before = leg[i - 1] if i else None
        after = leg[i + 1] if i + 1 < len(leg) else None
        if kind == "pass":
            if before is None or before[0] != "select" or before[1].get("by") not in ("down", "move") or before[1].get("what") != "tile" or before[1].get("tile") != f.get("tile"):
                out.append(f"pass at {f.get('at')} (tile {f.get('tile')}) does not stand directly after its `select`")
            if f.get("tile") == f.get("from"):
                out.append(f"pass at {f.get('at')}: tile {f.get('tile')} is its own from")
        if kind == "select":
            tile_change = f.get("by") in ("down", "move") and f.get("what") == "tile"
            followed = after is not None and after[0] == "pass" and after[1].get("tile") == f.get("tile")
            if tile_change and not followed:
                out.append(f"select at {f.get('at')} (tile {f.get('tile')}) by {f.get('by')} is not followed by its `pass`")
            if not tile_change and followed:
                out.append(f"select at {f.get('at')} by={f.get('by')} what={f.get('what')} is followed by a `pass`")
    return out


def stop_problems(leg: list[Line]) -> list[str]:
    stops = [f for k, f in leg if k == "stop"]
    out = []
    for kind in ("near", "far", "edge"):
        of_kind = [f for f in stops if f.get("kind") == kind]
        if len(of_kind) != 1:
            out.append(f"{len(of_kind)} `stop` lines of kind {kind}, exactly one wanted")
        for f in of_kind:
            if (f.get("tap"), f.get("why")) != ("main", "tapped") or number(f.get("seq")) is None:
                out.append(f"stop {kind} says tap={f.get('tap')} why={f.get('why')} seq={f.get('seq')}")
    return out + [f"a `stop` of kind {f.get('kind')}" for f in stops if f.get("kind") not in ("near", "far", "edge")]


def tap_problems(log: list[Line], leg: list[Line], written: list[Line] | None = None) -> list[str]:
    """Every `seq` a `pass` or `stop` names has its `tap` line, of the `cause` that is its own and of the `pattern` that is the
    `main` of the last `taps` line before the naming line (`soft` of it where the verdict is `soft`); the `seq` of the `tap`
    lines of the whole log run from 1 with none missing, counted on the log as `written` where that is given (the withdrawn tries
    of a leg counted in), `log` and `leg` being last tries. Besides: every `tap` line of the leg's own name with `cause` tile or stop
    is named by a `pass` or `stop` line of the leg (an ask outside a passing or a stop is a fault), and every `taps` line of the
    leg has the patterns that a scripted run fixes: `main` alignment and `soft` levelChange, which differ."""
    out: list[str] = []
    taps = {f["seq"]: f for k, f in log if k == "tap"}
    named = {f["seq"] for kind, f in leg if kind in PASS_OR_STOP and number(f.get("seq")) is not None}
    names = {f.get("leg") for kind, f in leg if kind in PASS_OR_STOP}
    for k, f in log:
        if k == "tap" and f.get("leg") in names and f.get("cause") in ("tile", "stop") and f.get("seq") not in named:
            out.append(f"tap {f.get('seq')} of the leg {f.get('leg')} with cause {f.get('cause')} is named by no `pass` or `stop` line")
    for kind, f in leg:
        if kind == "taps" and (f.get("main"), f.get("soft")) != ("alignment", "levelChange"):
            out.append(f"a `taps` line has main={f.get('main')} soft={f.get('soft')}, a scripted run's are alignment and levelChange")
    seqs = sorted(int(f["seq"]) for k, f in (log if written is None else written) if k == "tap")
    if seqs != list(range(1, len(seqs) + 1)):
        out.append(f"the `seq` of the tap lines are {seqs[:5]}... and are not 1 to {len(seqs)}")
    current: dict[str, str] | None = None
    for kind, f in leg:
        if kind == "taps":
            current = f
        elif kind in PASS_OR_STOP and number(f.get("seq")) is not None:
            tap = taps.get(f["seq"])
            if tap is None:
                out.append(f"{kind} seq {f['seq']} has no `tap` line")
                continue
            if tap.get("cause") != ("tile" if kind == "pass" else "stop"):
                out.append(f"tap {f['seq']} has cause {tap.get('cause')} for a {kind}")
            if current is None:
                out.append(f"{kind} seq {f['seq']} stands before any `taps` line")
                continue
            wanted = current.get("soft") if f.get("tap") == "soft" else current.get("main")
            if tap.get("pattern") != wanted:
                out.append(f"tap {f['seq']} has pattern {tap.get('pattern')}, wanted {wanted}")
    return out


def never_made(log: list[Line], pad: list[dict[str, object]]) -> list[str]:
    out = []
    for k, f in log:
        if k == "tap" and (f.get("made"), f.get("why")) != ("0", "no_pad"):
            out.append(f"log tap {f.get('seq')}: made={f.get('made')} why={f.get('why')}")
    for x in pad:
        if x.get("kind") == "tap" and (x.get("made"), x.get("why")) != (0, "no_pad"):
            out.append(f"pad.jsonl tap {x.get('seq')}: made={x.get('made')} why={x.get('why')}")
    return out


# `breaks(call_us, first)`: the pure function of `rules.rs` that says whether a call of that many microseconds sets the breaker
# (SESSION.md, "What statement 20 holds the taps of a scripted run to"). A call of it is read by its text: a whole number of
# microseconds (`_` and a `u64` suffix allowed) and the word `true` or `false`.
BREAKS_CALL = re.compile(r"(?<![A-Za-z0-9_])breaks\(\s*([0-9][0-9_]*)(?:u64)?\s*,\s*(true|false)\s*\)")
BREAKER_US = 50_000


def breaks_tried(text: str) -> list[str]:
    """What `tests/logic.rs` (comments left out) lacks of the cases of `breaks`: a call of `breaks(` at all, a first call of
    more than 50,000 microseconds (the second argument `true`), which does not break, a later call of more than 50,000
    (`false`), which does, and a later call of exactly 50,000 (`false`), which does not, so that a comparison that is `>=` and
    not `>` is seen. An empty list says the cases are there."""
    calls = [(int(n.replace("_", "")), first == "true") for n, first in BREAKS_CALL.findall(text)]
    out = []
    if "breaks(" not in text:
        return ["tests/logic.rs does not try `breaks(`"]
    if not any(us > BREAKER_US and first for us, first in calls):
        out.append("tests/logic.rs does not try a first call of more than 50,000 microseconds (`breaks(<number>, true)`)")
    if not any(us > BREAKER_US and not first for us, first in calls):
        out.append("tests/logic.rs does not try a later call of more than 50,000 microseconds (`breaks(<number>, false)`)")
    if not any(us == BREAKER_US and not first for us, first in calls):
        out.append("tests/logic.rs does not try a later call of exactly 50,000 microseconds (`breaks(50_000, false)`)")
    return out
