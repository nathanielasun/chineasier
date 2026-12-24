"""The gate's check of what is kept out of git. Check name: `kept out`.

File 00 section 8 keeps the data of the program and of its pipeline under `data/`, and
file 01 sections 2.1 and 2.2 say why none of it is in the repository: several sources
carry licences that do not fit the repository's, and the pipeline builds again from them
on this machine. `.gitignore` keeps git from seeing the folder, and this check fails if a
file under it is tracked all the same, as one added with `git add --force` would be.

The same holds for every file that a rule of the repository's `.gitignore` files names,
the one at the top or one in a folder, wherever it lies: a log, an installed package or a
built output that git is told to ignore and tracks all the same fails by its path, as
`git ls-files -ci --exclude-per-directory=.gitignore` lists it. A rule of the clone's
`.git/info/exclude`, or of an ignore file that the user's git configuration names, is no
rule of the repository and is not read, so that the verdict is the same in every clone. A
rule is read without regard to the case of the letters a to z, whatever the clone's
`core.ignorecase` says: git is given `core.ignorecase=true` for that one call. A file under
`data/` fails once, by the line above.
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


def check_ignored(paths: list[str], failed: set[str]) -> list[Failure]:
    """A failure for each tracked path of `paths`, those that a rule of a `.gitignore` names,
    that has none already among `failed`."""
    message = (
        "git tracks this file, and a rule of the repository's `.gitignore` files tells git to ignore it, "
        "as a file added with `git add --force` "
        "would be: what git ignores, such as a log, an installed package or a built output, is kept out of git, "
        "and `git -c core.ignorecase=true check-ignore -v --no-index` names the rule"
    )
    return [Failure(CHECK, path, 0, message) for path in paths if path not in failed]


def check(root: Path) -> list[Failure]:
    found: list[list[str]] = []
    named = ["git", "-c", "core.ignorecase=true", "ls-files", "-z", "-ci", "--exclude-per-directory=.gitignore"]
    for words in (["git", "ls-files", "-z"], named):
        try:
            done = subprocess.run(words, cwd=root, env=toolchain.git_environment(), capture_output=True, check=False)
        except FileNotFoundError:
            return [Failure(CHECK, ".gitignore", 0, "`git` is not installed, and what it tracks could not be read")]
        if done.returncode != 0:
            return [Failure(CHECK, ".gitignore", 0, "what git tracks could not be read")]
        found.append([path for path in done.stdout.decode(errors="replace").split("\0") if path])
    tracked = check_tracked(found[0])
    return tracked + check_ignored(found[1], {failure.path for failure in tracked})
