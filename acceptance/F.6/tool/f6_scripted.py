"""What statements 17 and 20 share: the copy of the tree, the build, the pure tests and the one scripted run, each made
once, on first use, and the reading of the harness's source and of the run's log.

Standard library alone. A failure of a step is kept and told to every test that asks for it. Nothing here starts
anything but `f6-harness --scripted --into DIR`, under `F6_CURSOR_TRAP=1` (`f6_support.environment_without_network`
sets it for every run of every test).
"""

from __future__ import annotations

import re
import time
from pathlib import Path

from f6_support import (
    PIXI,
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

    def scripted(self) -> Ran:
        def make() -> Ran:
            exe = self.executables()["f6-harness"]
            into = scratch("f6-seventeen-")
            where = scratch("f6-seventeen-cwd-")
            started = time.monotonic()
            done = run([exe, "--scripted", "--into", str(into)], cwd=where, env=self.env, timeout=SCRIPTED_LIMIT + 2 * MINUTE)
            return Ran(done, into, time.monotonic() - started)

        return self.once("scripted", make)  # type: ignore[return-value]

    def folder(self) -> Path:
        ran = self.scripted()
        lines = [x for x in ran.done.stdout.splitlines() if x.strip()]
        assert lines, "the run printed nothing: " + said(ran.done)
        return Path(lines[-1].strip())

    def log(self) -> list[tuple[str, dict[str, str]]]:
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


Line = tuple[str, dict[str, str]]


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
