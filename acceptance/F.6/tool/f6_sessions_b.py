"""Made-up sessions of round 5b, and of both rounds, in the form of `harness/F.6/SESSION.md`.

Standard library alone. A session of 5b is a dict of parts, as `f6_sessions.good()` is, so that a test may
take a part away, put another in its place or change one line. Every number that a test expects of these
sessions is worked out by hand and written where it is used; the comments here say how they came about.
"""

from __future__ import annotations

from f6_sessions import (
    ATLAS,
    COMMIT,
    FACE,
    POWER,
    cover,
    fields,
    fmt,
    frame,
    good,
    leg,
    leg_line,
)

COMMIT_B = "fedcba9876543210fedcba9876543210fedcba98"
STAMP_A = "2026-12-20T13-35-25Z"
STAMP_B = "2026-12-21T09-12-40Z"
STAMP_SLEEP = "2026-12-21T11-00-00Z"
STAMP_BOTH = "2026-12-21T10-00-00Z-scripted"

KEPT = dict(read_low=5.25, read_high=7, height=0.8, unmet=0.3)
ATLAS_B = {**ATLAS, "cell": 92, "glyph_px": 76.8, "height": 0.8}
KEPT_LINE = "kept read_low=5.25 read_high=7 height=0.8 unmet=0.3 marks_low=3.5 marks_high=5.25 p_far=3.5 family_rest_ms=180 fade_ms=150"
INDEX = [
    "index sheet=mid steps=110200 hit_ms=5.1 chars=822 family_ms=20.2 capacity=402 buffers_ms=0.6 near=101 near_tile=w00417 max=412 max_tile=w00031",
    "index sheet=full steps=530450 hit_ms=21.4 chars=4500 family_ms=96.2 capacity=1406 buffers_ms=1.8 near=100 near_tile=w04711 max=437 max_tile=w00012",
]
PAD_ON = "pad on=1 cause=key trial=0 at=none"
PAD_OFF = "pad on=0 cause=page trial=0 at=none"


def leg_b(name: str, times: list[object], **changes: object) -> list[str]:
    """`f6_sessions.leg` with 5b's constants in the `leg` line."""
    return leg(name, times, **{**KEPT, **changes})


def held(lines: list[str]) -> list[str]:
    """An owner's leg as the page writes it: the hold before its `leg` line and the let-go after its last frame."""
    return [PAD_ON, *lines, PAD_OFF]


# ---------------------------------------------------------------------------------------
# The families' legs: frames from the first second on, with the lightings' arrivals in them
# ---------------------------------------------------------------------------------------


def family_leg(
    name: str,
    lights: list[tuple[object, object, object, int, object]],
    p: object = 12,
    over: dict[object, object] | None = None,
    sheet: str = "full",
    by: str = "script",
) -> list[str]:
    """A family leg. Each light is `(lit_at, arrive_ms or None, step, words, build_ms)`: a frame at `lit_at`
    with `fam=1` and 2 uploads, then a frame each `step` ms up to `lit_at + arrive_ms` (up to 160 ms where
    the families never arrive), each of `ms` equal to the step, as a frame with no frame lost. `over` sets
    the `ms` of the frame at a given `at` (and makes it where there is none). Every frame of the leg is
    written, those of the first second included, and the `family` lines follow the frames."""
    frames: dict[float, tuple[object, dict[str, object]]] = {}
    for lit_at, arrive, step, _, _ in lights:
        frames[float(lit_at)] = (step, dict(fam=1, uploads=2))
        steps = round((160 if arrive is None else float(arrive)) / float(step))
        for k in range(1, steps + 1):
            frames[round(float(lit_at) + float(step) * k, 3)] = (step, {})
    for at, ms in (over or {}).items():
        frames[float(at)] = (ms, frames.get(float(at), (0, {}))[1])
    out = [leg_line(name, sheet=sheet, hand=0, p_from=p, p_to=p, secs=7, **KEPT)]
    far = float(p) < 5.25
    for at in sorted(frames):
        ms, extra = frames[at]
        out.append(frame(fmt(at), ms, p=p, plates=60000 if far else 20000, **extra))
    for lit_at, arrive, _, words, build in lights:
        out.append(
            "family "
            + " ".join(
                f"{k}={fmt(v)}"
                for k, v in dict(
                    lit_at=lit_at,
                    arrive_ms="none" if arrive is None else arrive,
                    build_ms=build,
                    leg=name,
                    tile="w04711",
                    families=1,
                    words=words,
                    threads=words - 1,
                    bars=words - 1,
                    knots=181,
                    rest_ms=180,
                    p=p,
                    by=by,
                    whole=0 if arrive is None else 1,
                ).items()
            )
        )
    return out


# Five lightings a leg, a cycle of 1,150 ms. The near leg arrives in 160 ms in ten frames of 16 (words 100),
# the far leg in 165 ms in eleven frames of 15 (words 100): words_min 100, arrive_max 165, build_max 3.3.
LIT_AT = (180, 1330, 2480, 3630, 4780)
NEAR_BUILDS = (2.4, 2.1, 2.6, 2.2, 2.3)
FAR_BUILDS = (3.1, 2.9, 3.0, 2.8, 3.3)


def near_lights(**changes: object) -> list[tuple[object, object, object, int, object]]:
    return [(at, 160, 16, 100, b) for at, b in zip(LIT_AT, NEAR_BUILDS)]


def far_lights() -> list[tuple[object, object, object, int, object]]:
    return [(at, 165, 15, 100, b) for at, b in zip(LIT_AT, FAR_BUILDS)]


def max_lights() -> list[tuple[object, object, object, int, object]]:
    """Two lightings at 12 px (170 ms, build 8.5) and two at the furthest view (172 ms, build 9.5), 437 words."""
    return [(180, 170, 17, 437, 8.5), (1330, 170, 17, 437, 8.4), (2480, 172, 43, 437, 9.5), (3630, 172, 43, 437, 9.1)]


# ---------------------------------------------------------------------------------------
# The named tiles
# ---------------------------------------------------------------------------------------


def named_rows(**changes: object) -> list[dict[str, object]]:
    """Twenty choices as the good session has them: every one ends at a lift, the seventh selects another tile
    (right 19 of 20), time_ms is 1,000 + 100 n (median over twenty: (2,000 + 2,100) / 2 = 2,050), the even
    ones slid (a share of 0.5), off_units is n (median (10 + 11) / 2 = 10.5), off_mm is 0.7 n (median
    (7 + 7.7) / 2 = 7.35), and the blocks are 1.44 mm wide for an odd n and 2.15 for an even one, all
    1.44 mm high (the median of the widths is (1.44 + 2.15) / 2 = 1.795). A keyword is a field, a number or a
    list of twenty."""
    rows = []
    for n in range(1, 21):
        rows.append(
            dict(
                chars=1 if n % 2 else 2,
                w=2 if n % 2 else 3,
                mm_w=1.44 if n % 2 else 2.15,
                mm_h=1.44,
                how="lift",
                right=0 if n == 7 else 1,
                time_ms=1000 + 100 * n,
                slid=0 if n % 2 else 1,
                off_units=n,
                off_mm=round(0.7 * n, 1),
            )
        )
    for key, value in changes.items():
        for index, row in enumerate(rows):
            row[key] = value[index] if isinstance(value, list) else value
    return rows


def named_leg(name: str = "owner-named", p: object = 6.125, rows: list[dict[str, object]] | None = None, early: int = 2) -> list[str]:
    rows = named_rows() if rows is None else rows
    out = leg_b(name, [16] * 40, sheet="mid", hand=1, secs=0, p_from=p, p_to=p, p=p, plates=13000)
    for n, row in enumerate(rows, 1):
        shown = 800000 + 10000 * n
        target = f"w{n:05d}"
        out.append(
            f"target n={n} leg={name} tile={target} chars={row['chars']} w={row['w']} h=2 mm_w={row['mm_w']} "
            f"mm_h={row['mm_h']} shown_at={shown}.2 p={fmt(p)}"
        )
        if n <= early:
            out.append(f"early-touch n={n} leg={name} down_at={shown + 150}.0 shown_at={shown}.2 why=soon")
        cancel = row["how"] == "cancel"
        selected = "none" if cancel else (target if row["right"] else f"w9{n:04d}")
        out.append(
            f"choice n={n} leg={name} target={target} selected={selected} right={row['right']} how={row['how']} "
            f"shown_at={shown}.2 first_at={shown + 500}.7 end_at={shown + int(float(row['time_ms']))}.2 "
            f"time_ms={fmt(row['time_ms'])} slid={row['slid']} first=w0{n:04d} off_units={fmt(row['off_units'])} "
            f"off_mm={fmt(row['off_mm'])} p={fmt(p)}"
        )
    return out


# The twelve-px leg: twenty right lifts of 1,500 ms, none slid, 5 units and 3.5 mm off, 2.8 mm wide.
def named_12_rows() -> list[dict[str, object]]:
    return named_rows(chars=1, w=2, mm_w=2.8, mm_h=2.87, right=1, time_ms=1500, slid=0, off_units=5, off_mm=3.5)


# ---------------------------------------------------------------------------------------
# The owner's hand with the families
# ---------------------------------------------------------------------------------------


def select_line(at: object, what: str, by: str, tile: str | None = None, leg: str = "owner-family") -> str:
    return f"select at={fmt(at)} leg={leg} what={what} tile={tile or ('none' if what == 'none' else 'w01188')} by={by} p=12"


def family_hand_line(lit_at: object, by: str, arrive: object = 160, leg: str = "owner-family") -> str:
    done = "none" if arrive is None else fmt(arrive)
    return (
        f"family lit_at={fmt(lit_at)} arrive_ms={done} build_ms=1.2 leg={leg} tile=w01188 families=1 words=60 "
        f"threads=59 bars=59 knots=100 rest_ms=180 p=12 by={by} whole={0 if arrive is None else 1}"
    )


def set_line(value: object, at: object) -> str:
    return f"set name=family_rest_ms value={fmt(value)} at={fmt(at)} p=12"


# What the good leg holds: of the select lines, two `down` on a tile and three `move` on a tile (five selections
# of a tile by a finger), one `move` over paper (four lines made by a `move`), one `cancel` and one by the script;
# of the family lines two by touch and one by the script (touch share 2 / 5 = 0.4); two `set` lines (210, 180).
def hand_selects() -> list[str]:
    return [
        select_line(3000, "tile", "down", "w01"),
        select_line(3200, "tile", "move", "w02"),
        select_line(3400, "none", "move"),
        select_line(3600, "tile", "move", "w03"),
        select_line(4000, "tile", "down", "w04"),
        select_line(4100, "tile", "move", "w05"),
        select_line(4300, "tile", "cancel", "w04"),
        select_line(4400, "none", "script"),
    ]


def hand_families() -> list[str]:
    return [family_hand_line(3780, "touch"), family_hand_line(4280, "touch", None), family_hand_line(5000, "script")]


def hand_sets() -> list[str]:
    return [set_line(210, 31250.4), set_line(180, 32000)]


def hand_leg(
    selects: list[str] | None = None,
    families: list[str] | None = None,
    sets: list[str] | None = None,
    rest_ms: object = 180,
) -> list[str]:
    out = leg_b("owner-family", [16] * 30, sheet="mid", hand=1, secs=90, p_from=6.125, p_to=48, rest_ms=rest_ms, p=12)
    out += hand_selects() if selects is None else selects
    out += hand_families() if families is None else families
    out += hand_sets() if sets is None else sets
    return out


# ---------------------------------------------------------------------------------------
# The session of 5b
# ---------------------------------------------------------------------------------------


def good_b() -> dict[str, list[str]]:
    """A session by hand of round 5b in which statements 1, 2, 9, 13, 14 and 15 would all hold, given a 5a
    session beside it."""
    parts: dict[str, list[str]] = {}
    parts["head"] = [
        f"session commit={COMMIT_B} scripted=0 round=5b",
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
    parts["trial"] = good()["trial"]
    parts["atlas"] = [fields("atlas", ATLAS_B)]
    parts["kept"] = [KEPT_LINE]
    parts["index"] = list(INDEX)
    parts["look"] = ["look sheet=mid p=7", "answer name=readable_kept value=1", "look sheet=day p=3.5", "answer name=marks_far_clear value=1"]
    parts["events-60k"] = (
        leg_b(
            "events-60k",
            [16] * 90 + [18] * 10,
            sheet="full",
            p_from=0.697,
            p_to=48,
            secs=20,
            p=[0.697] * 50 + [12] * 50,
            plates=[60000] * 50 + [8000] * 50,
            events=2,
        )
        + ["first leg=events-60k gap_ms=17.2 script_ms=3.4", "played what=events leg=events-60k n=2400"]
    )
    parts["family-near"] = family_leg("family-near", near_lights(), p=12)
    parts["family-far"] = family_leg("family-far", far_lights(), p=0.697)
    parts["family-max"] = family_leg("family-max", max_lights(), p=12)
    parts["trial-pad"] = [
        "pad on=1 cause=key trial=1 at=none",
        "pad on=0 cause=trial trial=1 at=none",
        "answer name=trial_vanished value=1",
        "answer name=trial_back value=1",
    ]
    parts["pad-far"] = held(
        leg_b("pad-far", [16] * 45 + [19] * 5, sheet="full", hand=1, secs=30, p_from=0.697, p_to=5.25, plates=60000, events=3)
    )
    parts["stutter-pad-far"] = ["answer name=stutter_pad_far value=0"]
    parts["pad-most"] = held(
        leg_b("pad-most", [16] * 28 + [17, 17], sheet="full", hand=1, secs=30, p_from=5.25, p_to=7, plates=60000, chars=[8300] * 30)
        + [cover("1500.2", 4100, 9100)]
    )
    parts["stutter-pad-most"] = ["answer name=stutter_pad_most value=0"]
    parts["owner-named"] = held(named_leg())
    parts["owner-family"] = held(hand_leg())
    parts["answers-family"] = [
        "answer name=family_rest_ms value=180",
        "answer name=rest_not_late value=1",
        "answer name=slide_lit_nothing value=1",
    ]
    parts["done"] = ["done"]
    return parts




def good_b_12() -> dict[str, list[str]]:
    """`good_b` with the leg `owner-named-12` run, as the sitting of 5b ran it with the owner's yes to its question:
    twenty right lifts at p=12, placed after `owner-named` and before `owner-family`."""
    parts = good_b()
    out: dict[str, list[str]] = {}
    for key, value in parts.items():
        if key == "owner-family":
            out["owner-named-12"] = held(named_leg("owner-named-12", p=12, rows=named_12_rows()))
        out[key] = value
    return out

def scripted_b(parts: dict[str, list[str]] | None = None) -> dict[str, list[str]]:
    """The 5b lines as a scripted run writes them, from `kept` on: the short legs, four named tiles, two
    lightings in each family leg and one at each size in `family-max`, no hold, no answer, a `refused` line
    for the T that was played, and `panel` lines."""
    parts = dict(parts if parts is not None else good_b())
    out: dict[str, list[str]] = {}
    for name in ("kept", "index"):
        out[name] = parts[name]
    out["look"] = ["look sheet=mid p=7", "look sheet=day p=3.5"]
    out["events-60k"] = parts["events-60k"]
    out["family-near"] = family_leg("family-near", near_lights()[:2], p=12)
    out["family-far"] = family_leg("family-far", far_lights()[:2], p=0.697)
    out["family-max"] = family_leg("family-max", [max_lights()[0], max_lights()[2]], p=12)
    out["refused"] = ["played what=key leg=none n=2", "refused why=the_application_was_not_started_with_--sitting_5b"]
    out["pad-far"] = leg_b("pad-far", [16] * 45 + [19] * 5, sheet="full", hand=1, secs=30, p_from=0.697, p_to=5.25, plates=60000, events=3)
    out["pad-most"] = parts["pad-most"][1:-1]
    out["owner-named"] = named_leg(rows=named_rows()[:4])
    out["owner-family"] = hand_leg()
    out["panels"] = ["panel title=Families_and_events key=Enter"]
    return out


def scripted(parts_a: dict[str, list[str]] | None = None, parts_b: dict[str, list[str]] | None = None) -> dict[str, list[str]]:
    """A scripted run of both rounds: 5a's lines as `f6_sessions.scripted` has them, with the session line saying
    `round=both`, then 5b's from the `kept` line on, then `done`."""
    from f6_sessions import scripted as scripted_a

    parts = scripted_a(parts_a)
    parts["head"][0] = f"session commit={COMMIT} scripted=1 round=both"
    done = parts.pop("done")
    parts.update(scripted_b(parts_b))
    parts["done"] = done
    return parts
