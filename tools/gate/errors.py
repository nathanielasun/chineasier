"""What the gate says of an error inside itself.

An exception that the gate does not expect, in a check or in a trial, is no failure of
the tree: the gate cannot say whether the tree holds, and gives no verdict. `__main__.py`
then exits with status 2 and prints one line on standard error, which `describe` writes:
what was raised, and where.
"""

from __future__ import annotations

import os
import traceback
from pathlib import Path


def describe(error: BaseException, folder: Path) -> str:
    """One line that names what was raised and where: the innermost place, and where that
    is not one of the gate's own files, those in `folder`, as in a module of Python's own,
    the innermost place among them as well. A path under the folder's repository is given
    from its top."""
    frames = traceback.extract_tb(error.__traceback__)
    gate = os.path.realpath(folder)
    top = os.path.dirname(os.path.dirname(gate))
    own = [frame for frame in frames if os.path.dirname(os.path.realpath(frame.filename)) == gate]

    def place(frame: traceback.FrameSummary) -> str:
        path = os.path.realpath(frame.filename)
        shown = os.path.relpath(path, top) if path.startswith(top + os.sep) else frame.filename
        return f"{shown}, line {frame.lineno}"

    what = " ".join(str(error).split())
    said = f"{type(error).__name__}: {what}" if what else type(error).__name__
    if not frames:
        return said
    where = f"raised at {place(frames[-1])}"
    if own and own[-1] is not frames[-1]:
        where += f", called from {place(own[-1])}"
    return f"{said}, {where}"
