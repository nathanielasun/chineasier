"""What statements 17 and 20 share: the copy of the tree, the build, the pure tests, the binary's own unit tests and
the one scripted run, each made once, on first use, and the reading of the harness's source and of the run's log.

Standard library alone. A failure of a step is kept and told to every test that asks for it. Of the harness's
executables nothing here starts anything but `f6-harness --scripted --into DIR`. Every command runs under
`F6_CURSOR_TRAP=1` (`f6_support.environment_without_network` sets it for every run of every test).
"""

from __future__ import annotations

import re
import time
from pathlib import Path

from f6_support import (
    HIDE_IN,
    PIXI,
    REPEAT_CAP,
    SCRIPTED_LIMIT,
    MINUTE,
    Ran,
    app_manifest,
    build_all,
    copy_pixi,
    environment_without_network,
    make_copy,
    run,
    said,
    scratch,
)

COMMENTS = re.compile(r"/\*.*?\*/|//[^\n]*", re.S)
TEXT_SUFFIXES = {".rs", ".js", ".mjs", ".cjs", ".css", ".html"}
# The seam of the scripted run of statement 17: the page acts as though hidden for so long in the first try of the leg.
SEAM_LEG, SEAM_MS = "click-mid-2", 600
# The lines of a withdrawn try that every reader keeps (SESSION.md, "What a reader takes"), and the `tap` lines of other legs.
KEPT_OF_A_TRY = ("window", "error", "pad", "answer", "refused", "taps-off")

Line = tuple[str, dict[str, str]]


def word(name: str) -> re.Pattern[str]:
    return re.compile(r"(?<![A-Za-z0-9_])" + re.escape(name) + r"(?![A-Za-z0-9_])")


def sources(tree: Path) -> dict[str, str]:
    """The harness's source, `src/` (its binaries and `src/pad/` among it) and `page/` but for PixiJS's two files and
    the face, as text with its comments left out, by path under the app's folder."""
    app = tree / "harness" / "F.6" / "app"
    found: dict[str, str] = {}
    for top in (app / "src", app / "page"):
        for path in sorted(top.rglob("*")):
            relative = path.relative_to(app)
            if not path.is_file() or path.suffix not in TEXT_SUFFIXES or "face" in relative.parts or path.name in PIXI:
                continue
            found[relative.as_posix()] = COMMENTS.sub("", path.read_text(errors="replace"))
    return found


class Seventeen:
    """The copy, the build, the pure tests and the scripted run of this statement, each made once, on first use. A failure
    is kept and told to every test that asks."""

    def __init__(self) -> None:
        self.env = environment_without_network()
        self._made: dict[str, object] = {}
        self._failed: dict[str, str] = {}

    def once(self, key: str, make):  # noqa: ANN001, ANN201
        if key in self._failed:
            raise AssertionError(self._failed[key])
        if key not in self._made:
            try:
                self._made[key] = make()
            except Exception as error:  # noqa: BLE001 - kept to be told
                self._failed[key] = f"{type(error).__name__}: {error}" if not isinstance(error, AssertionError) else str(error)
                raise AssertionError(self._failed[key]) from error
        return self._made[key]

    def tree(self) -> Path:
        def make() -> Path:
            tree = make_copy()
            copy_pixi(tree)  # fails, with the sentence that names the commands, where PixiJS is not installed
            return tree

        return self.once("tree", make)  # type: ignore[return-value]

    def executables(self) -> dict[str, str]:
        return self.once("built", lambda: build_all(self.tree(), self.env, pixi=False))  # type: ignore[return-value]

    def logic(self):  # noqa: ANN201
        def make():  # noqa: ANN202
            self.executables()
            manifest = app_manifest(self.tree())
            return run(
                ["cargo", "test", "--locked", "--offline", "--test", "logic", "--manifest-path", str(manifest)],
                cwd=self.tree(),
                env=self.env,
                timeout=45 * MINUTE,
            )

        return self.once("logic", make)

    def binary_tests(self):  # noqa: ANN201
        """The unit tests of the binary `f6-harness` (`src/main.rs` and the modules it declares), which `--test logic`
        does not compile."""

        def make():  # noqa: ANN202
            self.executables()
            manifest = app_manifest(self.tree())
            return run(
                ["cargo", "test", "--locked", "--offline", "--bin", "f6-harness", "--manifest-path", str(manifest)],
                cwd=self.tree(),
                env=self.env,
                timeout=45 * MINUTE,
            )

        return self.once("binary_tests", make)

    def scripted(self) -> Ran:
        def make() -> Ran:
            exe = self.executables()["f6-harness"]
            into = scratch("f6-seventeen-")
            where = scratch("f6-seventeen-cwd-")
            started = time.monotonic()
            env = {**self.env, HIDE_IN: f"{SEAM_LEG}:{SEAM_MS}"}
            done = run([exe, "--scripted", "--into", str(into)], cwd=where, env=env, timeout=SCRIPTED_LIMIT + REPEAT_CAP + 2 * MINUTE)
            return Ran(done, into, time.monotonic() - started)

        return self.once("scripted", make)  # type: ignore[return-value]

    def folder(self) -> Path:
        ran = self.scripted()
        lines = [x for x in ran.done.stdout.splitlines() if x.strip()]
        assert lines, "the run printed nothing: " + said(ran.done)
        return Path(lines[-1].strip())

    def log(self) -> list[Line]:
        """The log as every reader of a leg takes it: the last try of each leg (`last_tries`)."""
        return last_tries(self.raw_log())

    def raw_log(self) -> list[Line]:
        """The log as written, withdrawn tries and `again` lines among its lines."""
        text = (self.folder() / "session.log").read_text()
        out = []
        for line in text.splitlines():
            words = line.split()
            if words and not line.startswith("#"):
                out.append((words[0], dict(w.split("=", 1) for w in words[1:] if "=" in w)))
        return out


_seventeen: Seventeen | None = None


def seventeen() -> Seventeen:
    global _seventeen
    if _seventeen is None:
        _seventeen = Seventeen()
    return _seventeen


def last_tries(lines: list[Line]) -> list[Line]:
    """The lines with each withdrawn try left out: for each `again` line, those from the last `leg` line of its leg before it up
    to it, and itself, but for the lines that are kept (`KEPT_OF_A_TRY`, and every `tap` line of another leg). A log with no
    `again` line comes out as it went in. This is the tests' own reading, and none of the reckoning's."""
    out = list(lines)
    i = 0
    while i < len(out):
        kind, fields = out[i]
        if kind != "again":
            i += 1
            continue
        leg = fields.get("leg")
        starts = [j for j in range(i) if out[j][0] == "leg" and out[j][1].get("name") == leg]
        assert starts, f"an `again` line names the leg {leg}, which has no `leg` line before it"
        kept = [x for x in out[starts[-1] : i] if x[0] in KEPT_OF_A_TRY or (x[0] == "tap" and x[1].get("leg") != leg)]
        out[starts[-1] : i + 1] = kept
        i = starts[-1] + len(kept)
    return out


def allowed_seconds(raw: list[Line]) -> float:
    """The seconds by which the log's `again` lines lengthen the run's limit."""
    return min(sum(float(f["allow_ms"]) for k, f in raw if k == "again") / 1000, REPEAT_CAP)


def hidden_problems(raw: list[Line]) -> list[str]:
    """A `page-hidden` line that names a leg and stands in that leg's last try: the leg, and whose doing it was."""
    out = []
    for kind, f in last_tries(raw):
        if kind != "page-hidden" or f.get("leg") == "none":
            continue
        where = f"in the last try of the leg {f.get('leg')} at {f.get('at')} ms of the page's clock (part {f.get('part')})"
        if f.get("made") == "1":
            out.append(f"the hidden page that {HIDE_IN} made stands {where}: the harness did not run the leg again, and is at fault")
        else:
            out.append(
                f"the page was hidden {where}: its frames paused and the timings of the run are not sound. The run is to be made "
                "again; this does not say that the harness is at fault"
            )
    return out


def system_repeats(raw: list[Line]) -> list[Line]:
    """The `again` lines whose try held no made span: the legs that the system hid."""
    out: list[Line] = []
    made = False
    for kind, f in raw:
        if kind == "leg":
            made = False
        elif kind == "page-hidden" and f.get("made") == "1":
            made = True
        elif kind == "again" and not made:
            out.append((kind, f))
    return out


def seam_problems(raw: list[Line]) -> list[str]:
    """What the log as written lacks of the seam of statement 17's run: one made `page-hidden` and one made `page-shown` in the
    first try of `SEAM_LEG` and no other line made, a span of `SEAM_MS` or more, the first `again` line of the leg after them
    saying `try=2`, and a last try that names the tiles of the first in the same order."""
    tries = legs_of(raw).get(SEAM_LEG, [])
    if not tries:
        return [f"the log has no leg {SEAM_LEG}"]
    out = []
    made = {kind: [f for k, f in raw if k == kind and f.get("made") == "1"] for kind in ("page-hidden", "page-shown")}
    for kind, found in made.items():
        here = [f for k, f in tries[0] if k == kind and f.get("made") == "1"]
        if len(found) != 1 or len(here) != 1:
            out.append(f"{len(found)} `{kind}` lines with made=1, {len(here)} of them in the first try of {SEAM_LEG}: one is wanted, there")
    if out:
        return out
    hidden, shown = made["page-hidden"][0], made["page-shown"][0]
    if hidden.get("leg") != SEAM_LEG:
        out.append(f"the made `page-hidden` line names the leg {hidden.get('leg')}")
    if float(shown.get("after_ms", "0")) < SEAM_MS:
        out.append(f"the made span was {shown.get('after_ms')} ms, under {SEAM_MS}")
    at = next(i for i, (k, f) in enumerate(raw) if f is shown)
    agains = [(i, f) for i, (k, f) in enumerate(raw) if k == "again" and f.get("leg") == SEAM_LEG]
    if not agains or agains[0][0] < at or agains[0][1].get("try") != "2":
        out.append(f"the first `again leg={SEAM_LEG}` line is to stand after the made span and say try=2: {[f for _, f in agains]}")
    first, last = ([f.get("tile") for k, f in t if k == "target"] for t in (tries[0], tries[-1]))
    if len(tries) < 2 or not first or first != last:
        out.append(f"{len(tries)} tries of {SEAM_LEG}: the last names the tiles {last}, the first {first}")
    return out


def legs_of(log: list[Line]) -> dict[str, list[list[Line]]]:
    """The lines of each leg, from its `leg` line to the next, in the order the legs stand in: a leg that stands twice in a
    scripted run of all three rounds (the four family legs, of 5b and then of 5c) has two lists, 5b's first."""
    legs: dict[str, list[list[Line]]] = {}
    current: list[Line] | None = None
    for kind, fields in log:
        if kind == "leg":
            current = []
            legs.setdefault(fields["name"], []).append(current)
        elif current is not None:
            current.append((kind, fields))
    return legs


def pad_lines(folder: Path) -> list[dict[str, object]]:
    """The lines of the run's `pad.jsonl`."""
    import json

    return [json.loads(x) for x in (folder / "pad.jsonl").read_text().splitlines() if x.strip()]
