"""Where the pipeline's files are: the one home of the paths its commands read and write.

The top folder is found from this package's own place on disk, so that no path turns on the
folder a command is run from. A caller reads a path as `places.sources()`, through the
module and when the command runs, so that a test can stand another in its place. A later
unit takes its paths from here.
"""

from __future__ import annotations

from pathlib import Path


def top() -> Path:
    """The top folder of the repository."""
    return Path(__file__).resolve().parents[3]


def data() -> Path:
    """`data/`, in the top folder."""
    return top() / "data"


def sources() -> Path:
    """The archive of the sources, `data/sources/`."""
    return data() / "sources"


def models() -> Path:
    """The folder of the speech models' files, `data/speech/models/`."""
    return data() / "speech" / "models"


def lock_file() -> Path:
    """The lock file, `pipeline/sources.lock.toml`."""
    return top() / "pipeline" / "sources.lock.toml"
