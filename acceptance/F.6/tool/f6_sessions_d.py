"""Made-up sessions of round 5d, and of all four rounds, in the form of `harness/F.6/SESSION.md`.

Standard library alone. A session of 5d is a dict of parts, as `f6_sessions_c.good_c()` is, so that a test may take a part
away, put another in its place or change one line. Every number that a test expects of these sessions is worked out by hand
and written where it is used; the comments here say how they came about.

**The good session's sixty choices** (`click-mid-1`, `click-mid-2` and `click-full`, twenty each) are clean ones but for the
rows of `SPECIAL`, each of which deviates in one way, so that every candidate of statement 21 gets a count of its own:

- a clean choice picks its target `T` by a press, with every candidate `T`, its up at `T`, and a lift after it that leaves `T`;
- `X` is a neighbour of the target and `Q` another tile; a candidate that is `none` gives no tile.

A row may also carry `passes`, the `pass` lines that stand before its click (each a dict of `ago`, the ms before the press's
down that its `touch_at` lies; `tile`, `frm`, `by`, `stood` as the line has them, the tiles as `T`, `X`, `Q` or None; `off`,
added to the `touch_at`; and `leg`, another leg's name where the line is that leg's), and `before_click`, whole lines that
stand there too. The candidate `slip` of statement 21 is read from them; a row with none leaves it the tile at the press.

The wrong candidates besides the three rows that have none (`mid-2` 3, 5 and 9, which are not clean on purpose): the tile at the
press 1 (`mid-1` 7), the release 2 (that one and `full` 4, whose click had no up), `back300` 3 (`mid-1` 9 and 12, `full` 2),
`back150` 4 (`mid-1` 7, `mid-2` 14 and 17, `full` 8), `back100` 5 (`mid-1` 7, 3 and 5, `mid-2` 14, `full` 6), `longest` 6
(`mid-1` 7, `mid-2` 2 and 7, `full` 6, 13 and 16) and the raw tile 7 (`mid-1` 7, 2 and 15, `mid-2` 11 and 19, `full` 17 and 19).
With the three that have none, the counts right of the sixty are 56, 55, 54, 53, 52, 51 and 50 in that order.
"""

from __future__ import annotations

from f6_sessions import ATLAS, COMMIT, FACE, POWER, fields, fmt, frame, good, leg_line
from f6_sessions_b import ATLAS_B, INDEX, PAD_OFF, PAD_ON, KEPT, leg_b
from f6_sessions_c import KEPT_LINE_C, OWNER_BASE, TRACKPAD, TRIAL_PAD, num, pass_line, scripted_all

COMMIT_D = "d5d5d5d5d5d5d5d5d5d5d5d5d5d5d5d5d5d5d5d5"
STAMP_D = "2026-12-22T14-00-00Z"
STAMP_ALL_D = "2026-12-22T15-00-00Z-scripted"
TRACKPAD_D = TRACKPAD + " clicking=1 clicking_bt=none"
TAPS_D = "taps form=3 slow_ms=100 gap_ms=60 stops=0 main=alignment soft=levelChange at=0 by=start"
KEPT_FORM = "form=3 slow_ms=100 gap_ms=60 stops=0"

# The digit of a leg in the names of its tiles, and the base of its clock (the application's, in ms).
LEG_CODE = {"marks": 1, "click-mid-1": 2, "click-mid-2": 3, "click-tempt": 4, "click-full": 5, "click-12": 6, "click-48": 7, "free": 8}
LEG_BASE = {name: 100_000_000.0 + 1_000_000.0 * code for name, code in LEG_CODE.items()}
LEG_P = {"click-12": 12, "click-48": 48}
LEG_SHEET = {"click-full": "full"}
LEG_TIME = {"click-mid-1": 1000, "click-mid-2": 1100, "click-full": 1200, "marks": 1500, "click-tempt": 1800, "click-12": 2000, "click-48": 2200}

# The deviations of the good session's choices, each as (leg, n): fields that replace the clean row's. `none` is written
# as None; X and Q are tiles that are not the target.
SPECIAL: dict[tuple[str, int], dict[str, object]] = {
    ("click-mid-1", 2): dict(raw="Q"),
    ("click-mid-1", 3): dict(back100="Q"),
    ("click-mid-1", 5): dict(back100="Q"),
    # at_press X (wrong), the take-back from the press T: the lift after it acts and leaves T 150 ms later.
    ("click-mid-1", 7): dict(
        at_press="X", at_release="X", back300="T", back150="X", back100="X", longest="X", raw="X", picked="X", back_differs=1,
        lift=dict(left="T", acted=1, delay=150),
    ),
    ("click-mid-1", 9): dict(back300="Q", back_differs=1),
    ("click-mid-1", 12): dict(back300="Q", back_differs=1),
    ("click-mid-1", 15): dict(raw=None),
    # the lift comes 2 s after the click, so the `choice` line (written 500 ms after it) holds no lift.
    ("click-mid-1", 18): dict(lift=dict(left="X", acted=0, delay=2000)),
    ("click-mid-2", 2): dict(longest="Q"),
    # two fingers down: nothing is picked, the touch in hand is gone, there is no lift.
    ("click-mid-2", 3): dict(
        fingers=2, why="fingers", at_press=None, raw=None, earlier=None, young=None, path_mm=None, depth_mm=None, since_ms=None,
        cam=None, back300=None, back150=None, back100=None, longest=None, picked=None, effect="none", at_release=None, slid_mm=None,
        lift=None,
    ),
    # a tap-to-click: the lift before it, no pressure line, nothing reckoned.
    ("click-mid-2", 5): dict(
        how="tap", pressure_ms=None, at_press=None, raw=None, earlier=None, young=None, path_mm=None, depth_mm=None, since_ms=None,
        cam=None, back300=None, back150=None, back100=None, longest=None, at_release=None, slid_mm=None, lift=None, tap_lift=True,
    ),
    ("click-mid-2", 7): dict(longest="Q"),
    # a press with no touch in hand (the finger was put down before the hold).
    ("click-mid-2", 9): dict(
        why="no_record", at_press=None, raw=None, earlier=None, young=None, path_mm=None, depth_mm=None, since_ms=None, cam=None,
        back300=None, back150=None, back100=None, longest=None, picked=None, effect="none", at_release=None, slid_mm=None, lift=None,
    ),
    ("click-mid-2", 11): dict(raw="Q"),
    ("click-mid-2", 14): dict(back150="Q", back100="Q"),
    ("click-mid-2", 17): dict(back150="Q"),
    ("click-mid-2", 19): dict(raw=None),
    ("click-full", 2): dict(back300="Q", back_differs=1, cam=1),
    ("click-full", 4): dict(up=False),
    ("click-full", 6): dict(back100="Q", longest="Q"),
    ("click-full", 8): dict(back150="Q"),
    # the touch clicks again at the next choice: its one lift names that click.
    ("click-full", 10): dict(lift=None),
    ("click-full", 13): dict(longest="Q"),
    ("click-full", 16): dict(longest="Q"),
    ("click-full", 17): dict(raw="Q"),
    ("click-full", 19): dict(raw="Q"),
}
# The choices whose `first_at` is `none`: the finger rested still from before the showing.
NO_FIRST = {("click-mid-1", 1), ("click-full", 1), ("click-full", 20)}


class Ledger:
    """The numbers of the session that run through its legs: clicks and lifts count from 1 in the whole session."""

    def __init__(self) -> None:
        self.click = 0
        self.lift = 0


def tile(code: str | None, leg: str, n: int) -> str:
    """`T`, `X` and `Q` as the node of the leg's n-th tile of that kind; None is `none`."""
    if code is None:
        return "none"
    prefix = {"T": "w", "X": "x", "Q": "q"}[code]
    return f"{prefix}{LEG_CODE[leg]}{n:04d}"


def default_row(
    leg: str, n: int, mark: str = "none", tempt: str = "none", value: object = "none", special: bool = True
) -> dict[str, object]:
    row: dict[str, object] = dict(
        how="press", fingers=1, pressure_ms=15.5, why="none", up=True, tap_lift=False, early=0,
        at_press="T", raw="T", earlier="T", young=0, path_mm=0, depth_mm=0, since_ms=500.0, cam=0, back300="T", back150="T",
        back100="T", longest="T", at_release="T", slid_mm=0, picked="T", effect="select", back_differs=0,
        lift=dict(left="T", acted=0, delay=105), time_ms=LEG_TIME[leg] + 50 * n, mark=mark, tempt=tempt, value=value,
        right=None,
    )  # fmt: skip
    if special:  # a scripted run's choices are its played paths' (SESSION.md), and take none of the good session's deviations
        row.update(SPECIAL.get((leg, n), {}))
    return row


def code_of(row: dict[str, object], key: str, leg: str, n: int) -> str:
    return tile(row[key], leg, n)  # type: ignore[arg-type]


class LegWriter:
    """The lines of one leg of 5d: `leg`, frames, `taps`, and for each choice its `target`, `click` down and up, `pick`, `lift` and
    `choice` lines, in the order the page writes them (the `choice` line 500 ms after the click, so after its lift where the lift
    came within that time)."""

    def __init__(self, ledger: Ledger) -> None:
        self.ledger = ledger

    def leg(self, name: str, count: int, rows: list[dict[str, object]], *, secs: int = 0) -> list[str]:
        sheet = LEG_SHEET.get(name, "mid")
        p = LEG_P.get(name, 6.125)
        out = leg_b(name, [16] * 40, sheet=sheet, hand=1, secs=secs, p_from=p, p_to=p, p=p, plates=13000)
        out[0] += f" {KEPT_FORM}"
        out.append(TAPS_D)
        if name != "marks":
            out.append(f"mark which=plate by=start at=0 leg={name}")
        base = LEG_BASE[name]
        for n, row in enumerate(rows, 1):
            out += self.choice(name, n, row, base + 10_000 * n, p)
        return out

    def choice(self, name: str, n: int, row: dict[str, object], shown: float, p: object) -> list[str]:
        led = self.ledger
        code = LEG_CODE[name]
        target = tile("T", name, n)
        out = [
            f"target n={n} leg={name} tile={target} chars=2 w=3 h=2 mm_w=2.154 mm_h=1.437 shown_at={shown} p={fmt(p)} "
            f"ring={'none' if name == 'marks' else 'heavy'} mark={row['mark']} tempt={row['tempt']} "
            f"from={tile('X', name, n) if row['tempt'] == 'touching' else 'none'} plate=filled value={row['value']}"
        ]
        down_at = shown + float(row["time_ms"])  # type: ignore[arg-type]
        at = float(row["time_ms"]) + 8000  # type: ignore[arg-type]
        lift_n = "none"
        if row["tap_lift"]:
            led.lift += 1
            lift_n = str(led.lift)
            out.append(
                f"lift n={led.lift} leg={name} at={fmt(at - 40)} up_at={down_at - 8} under={target} earlier={target} young=1 path_mm=0 "
                f"depth_mm=none since_ms=none cam=0 acted=0 left={target} after_click=none p={fmt(p)}"
            )
        out += row.get("before_click", [])  # type: ignore[operator]
        for seq, p_line in enumerate(row.get("passes", []), 1):  # type: ignore[arg-type]
            touch_at = round(down_at - p_line["ago"] + p_line.get("off", 0), 3)
            out.append(
                f"pass seq=none at={fmt(round(at - p_line['ago'], 3))} touch_at={fmt(touch_at)} leg={p_line.get('leg') or name} sheet=mid "
                f"tile={tile(p_line['tile'], name, n)} from={tile(p_line['frm'], name, n)} by={p_line.get('by', 'move')} "
                f"stood={num(p_line['stood'])} since_tap=none frame={1000 * n + seq} form=3 slow_ms=100 gap_ms=60 tap=none why=gap p={fmt(p)}"
            )
        led.click += 1
        k = led.click
        picked = tile(row["picked"], name, n) if row["why"] == "none" else "none"  # type: ignore[arg-type]
        if row["how"] == "tap":
            picked = target
        before = "none"
        effect = row["effect"]
        out.append(
            f"click n={k} leg={name} edge=down at={fmt(at)} down_at={down_at} how={row['how']} fingers={row['fingers']} "
            f"pressure_ms={'none' if row['pressure_ms'] is None else fmt(row['pressure_ms'])} early={row['early']} before={before} "
            f"at_press={code_of(row, 'at_press', name, n)} raw={code_of(row, 'raw', name, n)} earlier={code_of(row, 'earlier', name, n)} "
            f"young={'none' if row['young'] is None else row['young']} path_mm={'none' if row['path_mm'] is None else fmt(row['path_mm'])} "
            f"depth_mm={'none' if row['depth_mm'] is None else fmt(row['depth_mm'])} since_ms={'none' if row['since_ms'] is None else fmt(row['since_ms'])} "
            f"cam={'none' if row['cam'] is None else row['cam']} rule=at_press back300={code_of(row, 'back300', name, n)} "
            f"back150={code_of(row, 'back150', name, n)} back100={code_of(row, 'back100', name, n)} longest={code_of(row, 'longest', name, n)} "
            f"lift_n={lift_n} picked={picked} effect={effect} why={row['why']} p={fmt(p)}"
        )
        if effect in ("select", "move", "clear"):
            out.append(
                f"pick at={fmt(at)} leg={name} what=tile tile={picked} by=click click_n={k} drawn={'none' if name == 'marks' else 'plate'} plate=filled p={fmt(p)}"
            )
        if row["up"]:
            release = "none" if row["at_release"] is None else tile(row["at_release"], name, n)  # type: ignore[arg-type]
            slid = "none" if row["slid_mm"] is None else fmt(row["slid_mm"])
            out.append(
                f"click n={k} leg={name} edge=up at={fmt(at + 110)} up_at={down_at + 110} at_release={release} slid_mm={slid} stage_max=1 late=0"
            )
        lift = row["lift"]
        lift_fields = "lift_left=none lift_acted=none lift_ms=none"
        if lift is not None:
            led.lift += 1
            left = tile(lift["left"], name, n)  # type: ignore[index]
            delay = lift["delay"]  # type: ignore[index]
            acted_lift = lift["acted"] == 1  # type: ignore[index]
            under = tile("X", name, n) if (acted_lift or left == tile("X", name, n)) else tile("T", name, n)
            earlier = tile("T", name, n) if acted_lift else under
            out.append(
                f"lift n={led.lift} leg={name} at={fmt(at + 110 + 35 + (delay - 105))} up_at={down_at + delay} under={under} earlier={earlier} "
                f"young=0 path_mm=0.2 depth_mm=0.01 since_ms=none cam=0 acted={lift['acted']} left={left} after_click={k} p={fmt(p)}"  # type: ignore[index]
            )
            if lift["acted"]:  # type: ignore[index]
                out.append(f"select at={fmt(at + 150)} leg={name} what=tile tile={left} by=lift p={fmt(p)}")
            if delay <= 500:  # type: ignore[operator]
                lift_fields = f"lift_left={left} lift_acted={lift['acted']} lift_ms={fmt(float(delay))}"  # type: ignore[index]
        first_at = "none" if (name, n) in NO_FIRST else f"{shown + 400 + 10 * n}"
        first = "none" if first_at == "none" else f"w0{n:04d}"
        selected = picked if row["why"] == "none" else "none"
        right = 1 if selected == target else 0
        out.append(
            f"choice n={n} leg={name} target={target} selected={selected} right={right} how=click shown_at={shown} first_at={first_at} "
            f"end_at={down_at} time_ms={fmt(row['time_ms'])} slid=1 first={first} off_units={fmt(float(n))} off_mm={fmt(round(0.7 * n, 1))} "
            f"p={fmt(p)} ring={'none' if name == 'marks' else 'heavy'} taps=3 click_n={k} at_press={code_of(row, 'at_press', name, n)} "
            f"back_differs={row['back_differs']} mark={row['mark']} tempt={row['tempt']} {lift_fields}"
        )
        return out


def clean_rows(leg: str, count: int) -> list[dict[str, object]]:
    return [default_row(leg, n) for n in range(1, count + 1)]


# ---------------------------------------------------------------------------------------
# The legs beside the three of the rule
# ---------------------------------------------------------------------------------------


def marks_rows() -> list[dict[str, object]]:
    """Twelve: the odd n are `plate` (values 0.5 + 0.02 n), the even `ring`; every choice right but the fourth; time_ms 1,500 + 100 n."""
    rows = []
    for n in range(1, 13):
        row = default_row("marks", n, mark="plate" if n % 2 else "ring", value=fmt(round(0.5 + 0.02 * n, 2)))
        row["time_ms"] = 1500 + 100 * n
        if n == 4:
            row.update(at_press="X", picked="X", back300="X", back_differs=0)
        rows.append(row)
    return rows


def tempt_rows() -> list[dict[str, object]]:
    """Twelve: the odd n `edge`, the even `touching`; time_ms 1,800 + 50 n; the `touching` n=4 and n=8 are wrong."""
    rows = []
    for n in range(1, 13):
        row = default_row("click-tempt", n, tempt="edge" if n % 2 else "touching")
        if n in (4, 8):
            row.update(at_press="X", picked="X", back300="T", back_differs=1)
        rows.append(row)
    return rows


def small_rows(leg: str, wrong: int) -> list[dict[str, object]]:
    """Six, time_ms 2,000 + 100 n in `click-12` and 2,200 + 100 n in `click-48`; the `wrong`-th is wrong."""
    rows = []
    for n in range(1, 7):
        row = default_row(leg, n)
        row["time_ms"] = LEG_TIME[leg] + 100 * n
        if n == wrong:
            row.update(at_press="X", picked="X")
        rows.append(row)
    return rows


# ---------------------------------------------------------------------------------------
# `free`
# ---------------------------------------------------------------------------------------

FREE_LEG = "free"


def free_leg(ledger: Ledger, *, scripted: bool = False) -> list[str]:
    """The leg `free` as the good session has it, in page time, on the clock of `OWNER_BASE`. Form 3 at 60 ms throughout. The
    halves are 75 s each, so that the `show` line of `full` is at 75,000 and the last frame at 150,000.

    - `mid`: twenty-five tapped passings at 2,000 + 1,000 i (i from 0 to 24: i=0 a `down`, the others `move`s of `stood` 300), and
      three `why=gap` passings: at 6,030 (stood 30, to a new tile), at 11,040 (stood 40, back to the tile the pass at 11,000 came
      from: a passing back) and at 16,050 (stood 50, to a new tile). So `mid_passes` 28, `mid_taps` 25, `mid_why_tapped` 25,
      `mid_why_gap` 3. A `since_tap` is the passing's `touch_at` less that of the last passing that asked for a tap.
    - `full`, after the `show` line at 75,000: twenty-four tapped passings at 76,000 + 1,000 i (i=0 a `down`), two `why=gap`
      (at 79,030, to a new tile, and at 84,040, back to the tile of the pass at 84,000) and one made-up `why=frame` at 91,070 with
      no tap. So `full_passes` 27, `full_taps` 24, `full_why_tapped` 24, `full_why_gap` 2, `full_why_frame` 1; `passings_back` 2.
    - Every tap line is made, held, with `late_ms` 3.0 but the twentieth of 9.5 and the fortieth of 4.0, and `call_us` 87 but
      the fourteenth of 412. `late_median_ms` 3, `late_max_ms` 9.5, `call_us_max` 412.
    - A hundred frames at 1,500 i ms (from 1,500 to 150,000), 16 ms but the twelfth and twentieth (21 ms, `taps=1`) and the
      fiftieth (25 ms, `taps=0`); `taps=1` on the tenth to the twenty-ninth. So `over_20_share_taps` is 2/20, 0.1, and
      `over_20_share_free` 1/80, 0.0125.
    - Two `wrong` lines, three `click` lines (two presses and one `unknown`), three lifts (two acted, one of them with `cam=1`).

    A scripted leg (`scripted`) has halves of 10 s and 5 s: three passings on `mid` and two on `full`, every tap `made=0 why=no_pad`,
    two press clicks and one lift.
    """
    secs = 15 if scripted else 150
    out = [leg_line("free", sheet="mid", hand=1, secs=secs, p_from=6.125, p_to=48, **KEPT) + f" {KEPT_FORM}"]
    over = {12: 21, 20: 21, 50: 25}
    count = 10 if scripted else 100
    step = 1500 if not scripted else 1500
    for i in range(1, count + 1):
        out.append(frame(step * i, 16 if scripted else over.get(i, 16), p=6.125, taps=1 if (10 <= i <= 29 and not scripted) else 0))
    out.append("show sheet=mid at=0 p=6.125")
    out.append(TAPS_D)
    out.append("mark which=plate by=start at=0 leg=free")
    state = dict(seq=0, tapped=0, last=None, frame_no=100)
    lines: list[str] = []

    def passing(at: float, sheet: str, tile_id: str, frm: str, by: str, stood: object, tap: str, why: str, since: object = "auto") -> None:
        touch_at = OWNER_BASE + at
        asked = tap != "none"
        if since == "auto":
            since = None if state["last"] is None else touch_at - state["last"]
        state["frame_no"] += 10
        pseq = "none"
        if asked:
            state["seq"] += 1
            pseq = str(state["seq"])
        lines.append(pass_line(pseq, at, FREE_LEG, sheet, tile_id, frm, by, stood, since, state["frame_no"], 3, 100, 60, tap, why))
        if asked:
            state["last"] = touch_at
            state["tapped"] += 1
            k = state["tapped"]
            late = 9.5 if k == 20 else 4.0 if k == 40 else 3.0
            call = 412 if k == 14 else 87
            made = 0 if scripted else 1
            lines.append(
                f"tap seq={pseq} leg=free cause=tile pattern=alignment n=none kind=none run=none made={made} "
                f"why={'made' if made else 'no_pad'} rx={touch_at + late} touch_at={touch_at} late_ms={fmt(late)} call_us={0 if scripted else call} "
                f"held={made} touches=1"
            )

    if scripted:
        previous = "none"
        for k, at in enumerate((500, 1100, 1700)):
            t_id = f"w{70000 + k}"
            passing(at, "mid", t_id, previous, "down" if k == 0 else "move", None if k == 0 else 600, "main", "tapped")
            previous = t_id
        out += lines
        lines.clear()
        out.append("show sheet=full at=10000.0 p=6.125")
        previous = "none"
        for k, at in enumerate((10500, 11100)):
            t_id = f"w{60000 + k}"
            passing(at, "full", t_id, previous, "down" if k == 0 else "move", None if k == 0 else 600, "main", "tapped")
            previous = t_id
        out += lines
        lines.clear()
    else:
        ids: list[str] = []
        previous = "none"
        for i in range(25):
            at = 2000 + 1000 * i
            t_id = f"w{70000 + i}"
            passing(at, "mid", t_id, previous, "down" if i == 0 else "move", None if i == 0 else 300, "main", "tapped")
            previous = t_id
            ids.append(t_id)
            if i == 4:
                passing(at + 30, "mid", "w70100", previous, "move", 30, "none", "gap")
                previous = "w70100"
            if i == 9:
                passing(at + 40, "mid", ids[8], previous, "move", 40, "none", "gap")
                previous = ids[8]
            if i == 14:
                passing(at + 50, "mid", "w70101", previous, "move", 50, "none", "gap")
                previous = "w70101"
        out += lines
        lines.clear()
        out.append("show sheet=full at=75000.0 p=6.125")
        previous = "none"
        ids = []
        for i in range(24):
            at = 76000 + 1000 * i
            t_id = f"w{60000 + i}"
            passing(at, "full", t_id, previous, "down" if i == 0 else "move", None if i == 0 else 300, "main", "tapped")
            previous = t_id
            ids.append(t_id)
            if i == 3:
                passing(at + 30, "full", "w60100", previous, "move", 30, "none", "gap")
                previous = "w60100"
            if i == 8:
                passing(at + 40, "full", ids[7], previous, "move", 40, "none", "gap")
                previous = ids[7]
            if i == 15:
                passing(at + 70, "full", "w60101", previous, "move", 70, "none", "frame")
                previous = "w60101"
        out += lines
        out += [
            "wrong at=101200.0 leg=free after=lift n=48 ago_ms=820.5",
            "wrong at=140200.0 leg=free after=click n=90 ago_ms=1100.0",
        ]
    # The clicks: two presses, and in the long leg one with no pressure while a touch is down.
    for k, how in enumerate(("press", "press") if scripted else ("press", "press", "unknown")):
        ledger.click += 1
        down_at = LEG_BASE["free"] + 20_000 * (k + 1)
        t_id = f"w{70000 + k}"
        out.append(
            f"click n={ledger.click} leg=free edge=down at={fmt(2000 * (k + 1))} down_at={down_at} how={how} fingers=1 "
            f"pressure_ms={'none' if how == 'unknown' else '15.5'} early=0 before=none at_press={t_id} raw={t_id} earlier={t_id} young=0 path_mm=0 "
            f"depth_mm=0 since_ms=500 cam=0 rule=at_press back300={t_id} back150={t_id} back100={t_id} longest={t_id} lift_n=none "
            f"picked={t_id} effect=select why=none p=6.125"
        )
        out.append(f"pick at={fmt(2000 * (k + 1))} leg=free what=tile tile={t_id} by=click click_n={ledger.click} drawn=plate plate=filled p=6.125")
        out.append(f"click n={ledger.click} leg=free edge=up at={fmt(2000 * (k + 1) + 110)} up_at={down_at + 110} at_release={t_id} slid_mm=0 stage_max=1 late=0")
    # The lifts: one that acted, and in the long leg one acted with the camera moved and one that did not act.
    for k, (acted, cam) in enumerate(((1, 0),) if scripted else ((1, 0), (1, 1), (0, 0))):
        ledger.lift += 1
        out.append(
            f"lift n={ledger.lift} leg=free at={fmt(50000 + 10000 * k)} up_at={LEG_BASE['free'] + 50000 + 10000 * k} under=w70020 earlier=w70019 "
            f"young=0 path_mm=0.4 depth_mm=0.1 since_ms=90 cam={cam} acted={acted} left={'w70019' if acted else 'w70020'} after_click=none p=6.125"
        )
        if acted:
            out.append(f"select at={fmt(50000 + 10000 * k)} leg=free what=tile tile=w70019 by=lift p=6.125")
    return out


def held(lines: list[str]) -> list[str]:
    return [PAD_ON, *lines, PAD_OFF]


# ---------------------------------------------------------------------------------------
# The session of 5d
# ---------------------------------------------------------------------------------------


def good_d() -> dict[str, list[str]]:
    """A session by hand of round 5d in which statements 19 and 21 both hold: 57 of the sixty choices right, a median of the
    timed ones under 3,000 ms, form 3 at 60 ms on both sheets of `free` with twenty-five and twenty-four taps and a passing with
    `why=gap` on each, and the four answers no but `line_jumped`, which is yes (it is read for the lead and decides nothing)."""
    ledger = Ledger()
    writer = LegWriter(ledger)
    parts: dict[str, list[str]] = {}
    parts["head"] = [
        f"session commit={COMMIT_D} scripted=0 round=5d",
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
    parts["trackpad"] = [TRACKPAD_D]
    parts["trial"] = good()["trial"]
    parts["atlas"] = [fields("atlas", ATLAS_B)]
    parts["kept"] = [KEPT_LINE_C]
    parts["index"] = list(INDEX)
    parts["trial-pad"] = list(TRIAL_PAD)
    parts["marks"] = held(writer.leg("marks", 12, marks_rows()))
    parts["mark-seen"] = ["answer name=mark_seen value=1", "mark which=plate by=answer at=none leg=none"]
    parts["click-mid-1"] = held(writer.leg("click-mid-1", 20, clean_rows("click-mid-1", 20)))
    parts["click-mid-2"] = held(writer.leg("click-mid-2", 20, clean_rows("click-mid-2", 20)))
    parts["click-tempt"] = held(writer.leg("click-tempt", 12, tempt_rows()))
    parts["click-full"] = held(writer.leg("click-full", 20, clean_rows("click-full", 20)))
    parts["click-12"] = held(writer.leg("click-12", 6, small_rows("click-12", 5)))
    parts["click-48"] = held(writer.leg("click-48", 6, small_rows("click-48", 0)))
    parts["free"] = held(free_leg(ledger))
    parts["questions"] = [
        "answer name=tap_late value=0",
        "answer name=tap_too_many value=0",
        "answer name=line_jumped value=1",
        "answer name=click_wrong value=0",
        "answer name=mark_kept value=2",
    ]
    parts["done"] = ["done"]
    return parts


def session_d(**changes: object) -> dict[str, list[str]]:
    """The good session of round 5d with parts changed: a keyword is a part's name with each hyphen written as an underscore; a
    list replaces the part, `None` takes it away."""
    parts = good_d()
    for key, lines in changes.items():
        name = key.replace("_", "-")
        if lines is None:
            del parts[name]
        else:
            assert name in parts, name
            parts[name] = lines  # type: ignore[assignment]
    return parts


# ---------------------------------------------------------------------------------------
# The good session with a leg or two written again
# ---------------------------------------------------------------------------------------


def with_changes(
    changes: dict[str, dict[int, dict[str, object]]] | None = None,
    counts: dict[str, int] | None = None,
    **parts_over: list[str] | None,
) -> dict[str, list[str]]:
    """The good session of 5d with the choices of some legs changed. `changes` maps a leg's name to the changes of its choices
    (n -> fields of `default_row`, applied over the `SPECIAL` row); `counts` gives a leg another count of choices than twenty
    (rows beyond the good session's twenty are clean). The whole session is written again so that the clicks and lifts count on
    from 1 through it. A keyword of `parts_over` replaces or (None) takes away a part, as `session_d` does."""
    changes = changes or {}
    counts = counts or {}
    ledger = Ledger()
    writer = LegWriter(ledger)
    parts = good_d()

    def rows_of(leg: str, count: int, base) -> list[dict[str, object]]:  # noqa: ANN001
        rows = base
        out = []
        for n, row in enumerate(rows, 1):
            row = dict(row)
            row.update(changes.get(leg, {}).get(n, {}))
            out.append(row)
        return out

    spec = {
        "marks": (12, marks_rows()),
        "click-mid-1": (20, clean_rows("click-mid-1", 20)),
        "click-mid-2": (20, clean_rows("click-mid-2", 20)),
        "click-tempt": (12, tempt_rows()),
        "click-full": (20, clean_rows("click-full", 20)),
        "click-12": (6, small_rows("click-12", 5)),
        "click-48": (6, small_rows("click-48", 0)),
    }
    for leg, (count, base) in spec.items():
        wanted = counts.get(leg, count)
        if wanted > len(base):
            base = base + [default_row(leg, n) for n in range(len(base) + 1, wanted + 1)]
        base = base[:wanted]
        parts[leg] = held(writer.leg(leg, wanted, rows_of(leg, wanted, base)))
    parts["free"] = held(free_leg(ledger))
    for key, lines in parts_over.items():
        name = key.replace("_", "-")
        if lines is None:
            parts.pop(name, None)
        else:
            parts[name] = lines
    return parts


# ---------------------------------------------------------------------------------------
# A scripted run of all four rounds
# ---------------------------------------------------------------------------------------


def scripted_d_parts() -> dict[str, list[str]]:
    """The 5d lines of a scripted run, in their short forms (the plan's section 9): two choices in `marks` (P then R), in
    each of `click-mid-1`, `click-mid-2`, `click-tempt` and `click-full`, one in `click-12` and `click-48`, and a short `free` of
    halves of 10 s and 5 s. `click-tempt` is played under the other rule: its two `click` lines say `rule=back300`. Times of the
    choices: `click-mid-1` 1,000 and 1,100, `click-mid-2` 1,200 (the choice made with two fingers down) and 1,300 (the tap-to-click),
    `click-full` 1,400 and 1,500, as `SCRIPTED_TIMES` give them."""
    ledger = Ledger()
    writer = LegWriter(ledger)

    def rows(leg: str, times: list[float], specials: dict[int, dict[str, object]] | None = None, **kw: object) -> list[dict[str, object]]:
        out = []
        for n, ms in enumerate(times, 1):
            row = default_row(leg, n, special=False, **kw)  # type: ignore[arg-type]
            row["time_ms"] = ms
            row.update((specials or {}).get(n, {}))
            out.append(row)
        return out

    none_all = dict(at_press=None, raw=None, earlier=None, young=None, path_mm=None, depth_mm=None, since_ms=None, cam=None, back300=None,
                    back150=None, back100=None, longest=None, at_release=None, slid_mm=None, lift=None)
    parts: dict[str, list[str]] = {}
    parts["trackpad"] = [TRACKPAD_D]
    parts["kept-d"] = [KEPT_LINE_C]
    parts["panels-d"] = ["panel title=Round_5d key=Enter"]
    parts["marks-d"] = writer.leg("marks", 2, rows("marks", [1500, 1600], {1: dict(mark="plate", value="0.5"), 2: dict(mark="ring", value="0.6")}))
    parts["click-mid-1-d"] = writer.leg(
        "click-mid-1", 2,
        rows("click-mid-1", [1000, 1100], {2: dict(at_press="X", picked="X", back300="T", back_differs=1, at_release="X", lift=dict(left="T", acted=1, delay=150))}),
    )  # fmt: skip
    parts["click-mid-2-d"] = writer.leg(
        "click-mid-2", 2,
        rows("click-mid-2", [1200, 1300], {1: dict(fingers=2, why="fingers", picked=None, effect="none", **none_all), 2: dict(how="tap", pressure_ms=None, tap_lift=True, **{**none_all})}),
    )  # fmt: skip
    parts["click-tempt-d"] = writer.leg("click-tempt", 2, rows("click-tempt", [1800, 1900], {1: dict(), 2: dict(at_press="T", back300="X", back_differs=1, picked="X")}))
    for key in ("click-tempt-d",):
        parts[key] = [x.replace("rule=at_press", "rule=back300") if x.startswith("click n=") else x for x in parts[key]]
    parts["click-full-d"] = writer.leg("click-full", 2, rows("click-full", [1400, 1500]))
    parts["click-12-d"] = writer.leg("click-12", 1, rows("click-12", [2100]))
    parts["click-48-d"] = writer.leg("click-48", 1, rows("click-48", [2300]))
    parts["free-d"] = free_leg(ledger, scripted=True)
    return parts


def scripted_all_d() -> dict[str, list[str]]:
    """A scripted run of all four rounds: the three rounds of `f6_sessions_c.scripted_all` with the `trackpad` line of 5d and the
    short legs of 5d after 5c's, then `done`."""
    parts = scripted_all()
    done = parts.pop("done")
    d = scripted_d_parts()
    parts["trackpad"] = d.pop("trackpad")
    parts.update(d)
    parts["done"] = done
    return parts
