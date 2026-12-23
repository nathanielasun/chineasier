"""What the gate says at a terminal while it works.

Where its standard error is a terminal, the gate writes a line there as each part of its
work begins, naming the part, and one more when it ends, with the time it took and its
verdict in words. A whole run takes minutes, and without these lines a person at the
terminal sees nothing until the end and may take the gate for stuck.

Nothing of this goes to standard output, and where standard error is no terminal nothing
of it is written at all. So what a script, an agent or `--json` reads, on either stream,
is byte for byte what it would be without this file.

`keep` writes a file under `FOLDER`, where the gate leaves what it writes for whoever reads a
run: what each runner of a unit's tests printed (`units.py`).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path
from typing import TextIO

# Each line begins as the gate's other lines on standard error do.
PREFIX = "gate: "
# The folder, from the top of the tree, where the gate leaves what it writes for whoever reads
# a run. A file of the folder's own tells git to ignore all of it, that file too, so that a run
# is no change in git's eyes, also in a tree whose `.gitignore` does not name `target/`.
FOLDER = "target/gate"


class Progress:
    """The lines of one run of the gate, written on `stream` where it is a terminal.

    The clock starts when this is made. `begin` says that the command was understood and
    that its work begins: the line of the end is written only after it, so that a command
    that does no work, as `--checks`, or one that is not understood, ends with nothing
    more than it printed before.
    """

    def __init__(self, stream: TextIO | None, clock: Callable[[], float] = time.monotonic) -> None:
        self.stream = stream
        self.clock = clock
        self.started = clock()
        self.on = at_terminal(stream)
        self.begun = False
        self.failures: int | None = None

    def begin(self) -> None:
        """The command was understood, and its work begins."""
        self.begun = True

    def part(self, name: str) -> None:
        """A part of the work begins: a line that names it."""
        self.write(name)

    def found(self, failures: int) -> None:
        """The checks are done, and this many things do not hold."""
        self.failures = failures

    def end(self, status: int) -> None:
        """The gate ends with this status: a line with the time it took and its verdict."""
        if self.begun:
            self.write(verdict(status, self.failures, self.clock() - self.started))

    def write(self, text: str) -> None:
        if self.on and self.stream is not None:
            self.stream.write(PREFIX + text + "\n")
            self.stream.flush()


def keep(root: Path, name: str, text: str) -> None:
    """Writes `text` to the file `name` under `FOLDER` of the tree at `root`, in place of what
    was there, with the file that tells git to ignore the folder."""
    folder = root / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    (folder / ".gitignore").write_text("*\n")
    (folder / name).write_text(text, encoding="utf-8", errors="replace")


def at_terminal(stream: TextIO | None) -> bool:
    """Whether the stream is a terminal. One that is missing or closed is not."""
    if stream is None:
        return False
    try:
        return stream.isatty()
    except (OSError, ValueError):
        return False


def verdict(status: int, failures: int | None, seconds: float) -> str:
    """The last line, without its prefix: the verdict in words, and the time it took."""
    took = duration(seconds)
    if status == 0:
        return f"passed in {took}: everything holds"
    if status == 1:
        if failures is None:
            return f"failed in {took}"
        things = "thing does" if failures == 1 else "things do"
        return f"failed in {took}: {failures} {things} not hold"
    return f"no verdict is given, after {took}, for the reason above"


def duration(seconds: float) -> str:
    """A time in words: in seconds to a tenth under a minute, else in minutes and seconds."""
    tenths = round(seconds, 1)
    if tenths < 60:
        return f"{tenths:.1f} seconds"
    minutes, rest = divmod(round(seconds), 60)
    return f"{minutes} {'minute' if minutes == 1 else 'minutes'} {rest} {'second' if rest == 1 else 'seconds'}"
