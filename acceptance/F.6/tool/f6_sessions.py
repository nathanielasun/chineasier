"""Made-up sessions of the harness F.6 in the form of `harness/F.6/SESSION.md`.

Standard library alone. A session is a dict of parts, each a list of lines, in the order of the file,
so that a test may take a part away, put another in its place or change one field of one line. Every
number that a test expects of a made-up session is worked out by hand and written where it is used.
"""

from __future__ import annotations

COMMIT = "0123456789abcdef0123456789abcdef01234567"
DIGEST = "0123456789abcdef" * 4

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

# Round 5b's legs (the plan's section 3), which the `seen` counts of statement 9 take too.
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

FRAME = dict(
    p=7,
    cx=0,
    cy=0,
    calls=14,
    plates=5000,
    chars=0,
    squares=0,
    stitches=0,
    signs=0,
    marks=0,
    uploads=0,
    script_ms=1.9,
    sr=0.5,
    sm=0,
    sq=0,
    mk=0,
    mkd=0,
    mk_on=0,
    mk_mid=0,
)

COVER = ("tiles", "chars", "squares", "stitches")


def fmt(value: object) -> str:
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def pick(value: object, index: int) -> object:
    return value[index] if isinstance(value, list) else value


def fields(keyword: str, values: dict[str, object]) -> str:
    return keyword + " " + " ".join(f"{key}={fmt(value)}" for key, value in values.items())


def leg_line(name: str, **changes: object) -> str:
    values = dict(sheet="mid", hand=0, read_low=6, read_high=8, height=0.92, unmet=0.5, p_from=7, p_to=7, secs=20)
    values.update(changes)
    return fields(f"leg name={name}", values)


def frame(at: object, ms: object, **changes: object) -> str:
    return fields(f"frame at={fmt(at)} ms={fmt(ms)}", {**FRAME, **changes})


def cover(at: object, tiles: int, chars: int, gone: dict[str, int] | None = None) -> str:
    """A `cover` line: the needs of tiles and characters, and what a frame left out, by kind."""
    values: dict[str, object] = {"at": at, "p": 7}
    for kind in COVER:
        need = {"tiles": tiles, "chars": chars}.get(kind, 0)
        values[f"{kind}_need"] = need
        values[f"{kind}_missing"] = (gone or {}).get(kind, 0)
    return fields("cover", values)


def leg(name: str, times: list[object], *, warm: dict[str, object] | None = None, **changes: object) -> list[str]:
    """A leg's lines: its `leg` line, four frames of the first second, each of a time and a count
    that would spoil a number if they were counted, then one frame for each time, from `at=1000`.
    A keyword of `leg_line` (`sheet`, `hand`, `read_low` and the rest) makes the `leg` line; every
    other keyword is a field of the frames, a number or a list with one number for each counted frame."""
    head = {k: changes.pop(k) for k in list(changes) if k in ("sheet", "hand", "read_low", "read_high", "height", "unmet", "p_from", "p_to", "secs", "rest_ms")}
    out = [leg_line(name, **head)]
    first = {k: pick(v, 0) for k, v in changes.items()}
    junk = dict(plates=1, chars=99999)
    junk.update(warm or {})
    for at in (0, 300, 600, 999):
        out.append(frame(at, 300, **{**first, **junk}))
    for index, ms in enumerate(times):
        out.append(frame(fmt(1000 + 17 * index), ms, **{k: pick(v, index) for k, v in changes.items()}))
    return out


def replies(sheet: str, kind: str, ms: list[object], size: list[int], rust: list[object], tiles: int, threads: int, same: int = 1) -> list[str]:
    return [
        f"reply sheet={sheet} kind={kind} ms={fmt(a)} bytes={b} rust_ms={fmt(c)} tiles={tiles} threads={threads} same={same}"
        for a, b, c in zip(ms, size, rust)
    ]


ATLAS = dict(
    max_texture=16384,
    page_side=4096,
    cell=100,
    glyph_px=88.32,
    height=0.92,
    pages=3,
    glyphs=4501,
    bytes=67108863,
    draw_ms=2310,
    upload_ms=95,
    upload_ok=1,
    glyph_ok=1,
    glyphs_read=12,
    mip_ok=1,
    mip_diff=1.3,
    ratio=2,
)
FACE = dict(
    name="AR_PL_UKai_CN",
    file="ukai-cn.ttf",
    bytes=17153864,
    sha256=DIGEST,
    glyphs=21436,
    covered=20531,
    missing=0,
    loaded=1,
    stand_in=0,
)
CONTEXT = dict(lost=1, restored=1, renewed=0, renewed_ok=1, pixel_ok=1, lock_screen=0, no_context=0)
POWER = "power source=ac low_power=0 low_power_by=foundation"

SHADER = [
    ("corner", 48, "243,244,242", "243,244,242", 0),
    ("inside", 48, "0,95,170", "1,96,171", 1),
    ("s20", 20, "255,255,255", "255,255,255", 0),
    ("s25", 25, "215,215,215", "214,214,214", 1),
    ("s30", 30, "128,128,128", "126,126,126", 2),
    ("s40", 40, "0,0,0", "3,3,3", 3),
]

# Round 5a's pinch of `pinch-steps`: the strengths and their changes, worked out by hand.
# sr: .00 .03 .09 .15 .15 .20 .20 .20 : changes .03 .06 .06 0 .05 0 0, the largest .06.
# sm: .50 .50 .44 .44 .40 .40 .40 .40 : changes 0 .06 0 .04 0 0 0, the largest .06.
# sq: 0 0 0 0 0 .02 .05 .05 : changes 0 0 0 0 .02 .03 0, the largest .03.
# mkd: 0 .02 .055 .01 .0 .03 .0 .0, the largest .055.
PINCH_SR = [0.0, 0.03, 0.09, 0.15, 0.15, 0.2, 0.2, 0.2]
PINCH_SM = [0.5, 0.5, 0.44, 0.44, 0.4, 0.4, 0.4, 0.4]
PINCH_SQ = [0.0, 0.0, 0.0, 0.0, 0.0, 0.02, 0.05, 0.05]
PINCH_MKD = [0.0, 0.02, 0.055, 0.01, 0.0, 0.03, 0.0, 0.0]


def slide(
    name: str,
    sr: object,
    sm: object,
    sq: object,
    mk: object,
    diff: list[int],
    bad: int | None = None,
    gone: dict[str, int] | None = None,
    **more: object,
) -> list[str]:
    """A slide leg of 100 frames, five `slid` lines for each level of `diff` (the one numbered `bad`
    with ok=0), and two `cover` lines (the first with `gone` missing)."""
    out = leg(name, [16] * 100, sr=sr, sm=sm, sq=sq, mk=mk, **{"plates": 5000, **more})
    count = 0
    for index, level in enumerate(diff):
        for what in ("glyph", "square", "stitch", "plate", "mark"):
            ok = 0 if count == bad else 1
            out.append(f"slid at={fmt(1016.7 + 1000 * index)} what={what} moved=120 diff_max={level} ok={ok}")
            count += 1
    out.append(cover("1000.2", 4912, 10571, gone))
    out.append(cover("2000.2", 4912, 10571))
    return out


def good() -> dict[str, list[str]]:
    """A session by hand in which statements 1 to 5, 9, 11, 12 and 16 all hold. Parts are named
    so that a test may take one away or put another in its place."""
    parts: dict[str, list[str]] = {}
    parts["head"] = [
        f"session commit={COMMIT} scripted=0",
        "build tree_clean=1",
        POWER,
        "display screen_width=1440 screen_height=900 ratio=2 panel_width=2560 panel_height=1600",
        "precision mediump_range=15 mediump_bits=10 highp_range=127 highp_bits=23",
        "stage kind=file07 width=1083.6 height=657 ratio=2 window_width=1440 window_height=900 whole=1",
        # Lines that are left out: a blank one, a note, a keyword the form does not list, and a field of a kind it does not list.
        "",
        "# a note",
        "renderer name=Apple_GPU",
        "input kind=wheel at=1",
    ]
    parts["face"] = [fields("face", FACE)]
    parts["sheets"] = [
        "sheet name=day tiles=667 chars=1500 distinct=600 squares=1400 threads=900 stitches=40 marks=9 regions=14 lanes=6 reach=40.5 pool=822 family_max=60 family_near=60 faults=0 make_ms=20 version=aaaaaaaaaaaa",
        "sheet name=mid tiles=13000 chars=29089 distinct=822 squares=28237 threads=28134 stitches=376 marks=47 regions=50 lanes=16 reach=213.9 pool=822 family_max=412 family_near=101 faults=0 make_ms=640 version=3f9a0c1e7b22",
        "sheet name=full tiles=60000 chars=130000 distinct=4400 squares=125000 threads=128702 stitches=900 marks=47 regions=90 lanes=16 reach=525 pool=4500 family_max=900 family_near=101 faults=0 make_ms=4000 version=bbbbbbbbbbbb",
    ]
    parts["trial"] = [
        "trial what=r8 ok=1 how=none ms=0 frames=0",
        "trial what=mipmaps ok=1 how=none ms=0 frames=0",
        "trial what=instanced ok=1 how=none ms=12.1 frames=120",
        "trial what=range ok=1 how=texture ms=16.7 frames=120",
        "trial what=cull ok=1 how=none ms=15.2 frames=120",
    ]
    parts["atlas"] = [fields("atlas", ATLAS)]
    parts["full-json"] = replies("full", "json", [30, 10, 20, 50, 40, 60, 90, 70, 80, 200], [16834410] * 9 + [16834411], [4, 9, 2, 7, 5, 3, 8, 6, 1, 100], 60000, 128702)
    parts["full-binary"] = replies("full", "binary", [3, 1, 2, 5, 4, 9, 7, 8, 6, 40], [9000000] * 9 + [9000500], [1] * 9 + [3], 60000, 128702)
    parts["mid-json"] = replies("mid", "json", [3, 1, 2, 5, 4, 9, 7, 8, 6, 10], [2000000] * 9 + [2000004], [2, 1, 2, 1, 2, 1, 2, 1, 2, 1], 13000, 28134)
    parts["mid-binary"] = replies("mid", "binary", [1] * 10, [800000] * 10, [0.5] * 10, 13000, 28134)
    parts["open"] = [
        "open sheet=day p=8 whole_p=6.84 how=whole read_high=8 kept=0",
        "open sheet=day p=7.67 whole_p=6.84 how=middle read_high=7.67 kept=1",
        "open sheet=mid p=7.67 whole_p=2.1 how=middle read_high=7.67 kept=1",
    ]
    parts["shader-check"] = [leg_line("shader-check", sheet="mid", secs=0, p_from=20, p_to=48)] + [
        frame(fmt(1000 + 17 * i), 16) for i in range(3)
    ]
    parts["shader"] = [
        f"shader what={what} p={fmt(p)} expect={expect} got={got} diff={diff} ok=1" for what, p, expect, got, diff in SHADER
    ]
    parts["owner-read"] = [leg_line("owner-read", sheet="day", hand=1, secs=600, p_from=3, p_to=48)] + [
        frame(1000, 16, uploads=0),
        "set name=read_px_low value=5.75 at=1100.5 p=7.6",
        frame(1017, 16, uploads=0),
        "set name=sheet value=mid at=1500 p=7.6",
        # The first frame after a change of sheet writes to the chip, and is no fault.
        frame(1034, 40, uploads=3),
        frame(1051, 16, uploads=0),
    ]
    # Written when Return ends owner-read and the values are kept, before the first question; p is read_px_high.
    parts["look"] = ["look sheet=mid p=7.67"]
    parts["answers-read"] = [
        "answer name=read_px_low value=5.75",
        "answer name=read_px_high value=7.67",
        "answer name=char_height value=0.88",
        "answer name=unmet_ink value=0.4",
        "answer name=readable value=1",
        "answer name=pale_readable value=1",
    ]
    parts["far-60k"] = leg("far-60k", [16] * 100, sheet="full", read_low=5.75, read_high=7.67, p_from=4, p_to=4, plates=60000)
    parts["pinch-60k"] = leg(
        "pinch-60k",
        [16] * 90 + [18] * 10,
        sheet="full",
        read_low=5.75,
        read_high=7.67,
        p_from=4,
        p_to=48,
        p=[3] * 50 + [12] * 50,
        plates=[60000] * 50 + [8000] * 50,
    )
    parts["owner-far"] = leg("owner-far", [16] * 45 + [19] * 5, sheet="full", hand=1, secs=30, read_low=5.75, read_high=7.67, plates=60000)
    parts["stutter-far"] = ["answer name=stutter_far value=0"]
    parts["most-13k"] = (
        leg("most-13k", [16] * 100, sheet="mid", plates=13000, chars=[8000] * 98 + [9000, 9100])
        + [cover("500.1", 4912, 10571), cover("1500.2", 5000, 11000), cover("2500.3", 4800, 10000)]
    )
    parts["most-60k"] = (
        leg("most-60k", [16] * 100, sheet="full", plates=60000, chars=[8100] * 100)
        + [cover("500.1", 4900, 10500), cover("1500.2", 5100, 11200)]
    )
    parts["most-wide"] = (
        leg("most-wide", [16] * 100, sheet="mid", plates=13000, chars=[7900] * 100)
        + [cover("500.1", 3700, 7900), cover("1500.2", 3800, 8100), cover("2500.3", 3750, 8000)]
    )
    parts["owner-most"] = (
        leg("owner-most", [16] * 28 + [17, 17], sheet="full", hand=1, secs=30, plates=60000, chars=[8200] * 30)
        + [cover("1500.2", 4000, 9000)]
    )
    parts["stutter-most"] = ["answer name=stutter_most value=0"]
    parts["slide-far"] = slide("slide-far", 0, 0.5, 0, 1.25, [1, 2])
    parts["slide-read"] = slide("slide-read", 0.5, 0, 0, 0, [2, 3])
    parts["slide-near"] = slide("slide-near", 1, 0, 0.5, 0, [1, 1])
    parts["pinch-steps"] = leg(
        "pinch-steps", [16] * 8, secs=0, p=[7, 8, 9, 10, 11, 12, 13, 14], sr=PINCH_SR, sm=PINCH_SM, sq=PINCH_SQ, mkd=PINCH_MKD
    )
    parts["owner-steady"] = leg("owner-steady", [16] * 20, hand=1, secs=60)
    parts["seen"] = [
        "seen what=late leg=owner-steady at=31207.5 p=33.1 cx=-40.25 cy=17",
        "seen what=late leg=owner-steady at=32000 p=33.1 cx=-40.25 cy=17",
        "seen what=flicker leg=owner-steady at=33000 p=33.1 cx=-40.25 cy=17",
        "seen what=flicker leg=pinch-steps at=500 p=9 cx=0 cy=0",
        "seen what=blink leg=owner-steady at=1 p=1 cx=0 cy=0",
        "seen what=late leg=no-such-leg at=1 p=1 cx=0 cy=0",
    ]
    parts["steady"] = ["answer name=steady value=1"]
    parts["owner-marks"] = leg(
        "owner-marks",
        [16] * 30,
        hand=1,
        secs=30,
        warm=dict(mk_on=5, mk_mid=2),
        mk_on=[10] * 20 + [31] + [12] * 9,
        mk_mid=[3] * 10 + [9] + [4] * 19,
    )
    parts["marks-clear"] = ["answer name=marks_clear value=1"]
    parts["context"] = [fields("context", CONTEXT)]
    parts["wake"] = leg("wake", [16] * 95 + [25] * 5, secs=10)
    parts["sheet-back"] = ["answer name=sheet_back value=1"]
    parts["done"] = ["done"]
    return parts


def scripted(parts: dict[str, list[str]] | None = None) -> dict[str, list[str]]:
    """The session as a scripted run writes it: no owner's leg, no answer, no sleep, and the
    first line says so."""
    parts = dict(parts if parts is not None else good())
    parts["head"] = [f"session commit={COMMIT} scripted=1", *parts["head"][1:]]
    for name in (
        "answers-read",
        "stutter-far",
        "stutter-most",
        "steady",
        "marks-clear",
        "sheet-back",
        "owner-far",
        "owner-most",
        "owner-steady",
        "owner-marks",
        "context",
        "wake",
        "seen",
    ):
        parts.pop(name, None)
    parts["head"].append("panel title=Speed:_the_largest_sheet key=Enter")
    return parts


def text(parts: dict[str, list[str]]) -> str:
    return "\n".join(line for lines in parts.values() for line in lines) + "\n"
