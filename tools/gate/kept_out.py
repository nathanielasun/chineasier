"""The gate's check of what is kept out of git. Check name: `kept out`.

File 00 section 8 keeps the data of the program and of its pipeline under `data/`, and
file 01 sections 2.1 and 2.2 say why none of it is in the repository: several sources
carry licences that do not fit the repository's, and the pipeline builds again from them
on this machine. `.gitignore` keeps git from seeing the folder, and this check fails if a
file under it is tracked all the same, as one added with `git add --force` would be.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import toolchain
from documents import Failure

CHECK = "kept out"
# The folders that git must not track.
KEPT_OUT = ("data",)


def check_tracked(paths: list[str]) -> list[Failure]:
    """A failure for each tracked path under a folder kept out of git."""
    return [
        Failure(
            CHECK,
            path,
            0,
            f"git tracks a file under `{folder}/`, which is kept out of git "
            "(docs/architecture/00-contracts.md section 8)",
        )
        for path in paths
        for folder in KEPT_OUT
        if path == folder or path.startswith(f"{folder}/")
    ]


def check(root: Path) -> list[Failure]:
    try:
        words = ["git", "ls-files", "-z"]
        done = subprocess.run(words, cwd=root, env=toolchain.git_environment(), capture_output=True, check=False)
    except FileNotFoundError:
        return [Failure(CHECK, ".gitignore", 0, "`git` is not installed, and what it tracks could not be read")]
    if done.returncode != 0:
        return [Failure(CHECK, ".gitignore", 0, "what git tracks could not be read")]
    return check_tracked([path for path in done.stdout.decode(errors="replace").split("\0") if path])
