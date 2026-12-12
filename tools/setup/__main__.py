"""Installs the dependencies of every language from the lock files.

Run from anywhere in the tree as `python3 tools/setup`. It installs:

- the Rust toolchain that `rust-toolchain.toml` pins, where it is not installed yet, and
  the crates that `Cargo.lock` names (`cargo fetch --locked`);
- the packages of the interface that `app/pnpm-lock.yaml` names
  (`pnpm install --frozen-lockfile`);
- the environment of each Python package, `pipeline/` and `speech/`, as its `uv.lock`
  has it (`uv sync --locked`), with the version of Python that the package requires.

`--offline` takes everything from the tools' caches and uses no network, and fails where
something is missing from them: it is for a tree whose dependencies have been fetched
once, such as a second working copy.

`app/package.json` pins a release of pnpm in `packageManager`: the one that
`app/pnpm-lock.yaml` was made with. With the network, pnpm fetches that release for itself
and runs it. Offline it cannot, and the pnpm on the path runs instead. Any release of the
pinned major version is accepted then, since the lock file is what fixes the packages and
`--frozen-lockfile` refuses to change it; a pnpm of another major version is refused, and
both versions are named. A package manager may upgrade pnpm on its own, and the set-up
must not stop each time it does.

It never writes a lock file. Each tool is told to refuse a lock file that would have to
change, and the lock files are compared before and after all the same: a change fails.

It exits with status 0 when everything is installed, 1 when something could not be, and
2 when the command was not understood. It uses Python's standard library alone, and needs
`cargo`, `pnpm` and `uv` on the path; `cargo` comes with `rustup`.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCKS = ("Cargo.lock", "app/pnpm-lock.yaml", "pipeline/uv.lock", "speech/uv.lock")
PYTHON_PACKAGES = ("pipeline", "speech")


@dataclass(frozen=True)
class Step:
    """One command, run in a folder of the tree ("" is the top)."""

    words: tuple[str, ...]
    folder: str

    def __str__(self) -> str:
        shown = shlex.join(self.words)
        return f"cd {self.folder} && {shown}" if self.folder else shown


def steps(offline: bool) -> list[Step]:
    """The commands that install everything, in the order they are run."""
    away = ("--offline",) if offline else ()
    found = [
        Step(("cargo", "fetch", "--locked", *away), ""),
        Step(("pnpm", "install", "--frozen-lockfile", *away), "app"),
    ]
    found += [Step(("uv", "sync", "--locked", *away), package) for package in PYTHON_PACKAGES]
    return found


def environment(offline: bool) -> dict[str, str]:
    """The tools' environment. Offline, it says so to each tool once more, and stops rustup
    and pnpm from fetching a version of themselves and uv from fetching a Python. The
    gate's tools are run with the same (`tools/gate/toolchain.py`, `offline_environment`)."""
    given = dict(os.environ)
    given.pop("VIRTUAL_ENV", None)
    if offline:
        given.update(
            {
                "CARGO_NET_OFFLINE": "true",
                "RUSTUP_AUTO_INSTALL": "0",
                "UV_OFFLINE": "1",
                "UV_PYTHON_DOWNLOADS": "never",
                "npm_config_offline": "true",
                "npm_config_manage_package_manager_versions": "false",
            }
        )
    return given


def digests() -> dict[str, str | None]:
    found: dict[str, str | None] = {}
    for name in LOCKS:
        path = ROOT / name
        found[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    return found


def say(text: str) -> None:
    print(f"setup: {text}", flush=True)


def fail(text: str) -> int:
    print(f"setup: {text}", file=sys.stderr, flush=True)
    return 1


def quiet(words: list[str], given: dict[str, str]) -> subprocess.CompletedProcess[str] | None:
    try:
        return subprocess.run(words, cwd=ROOT, env=given, capture_output=True, text=True, check=False)
    except OSError:
        return None


def pinned_pnpm() -> str | None:
    """The release of pnpm that `app/package.json` pins in `packageManager`."""
    try:
        manifest = json.loads((ROOT / "app" / "package.json").read_text())
    except (OSError, json.JSONDecodeError):
        return None
    named = manifest.get("packageManager") if isinstance(manifest, dict) else None
    if not isinstance(named, str) or not named.startswith("pnpm@"):
        return None
    return named[len("pnpm@") :].split("+", 1)[0]


def major(version: str) -> str:
    """The major version of a release such as `12.26.0`: what comes before the first dot."""
    return version.split(".", 1)[0]


def offline_pnpm(pinned: str, given: dict[str, str]) -> int:
    """Offline, the pnpm on the path is held to the major version that is pinned, since it
    cannot fetch the pinned release; another release of that major version will do."""
    done = quiet(["pnpm", "--version"], given)
    installed = done.stdout.strip() if done is not None and done.returncode == 0 else ""
    if not installed:
        return fail(
            f"app/package.json pins pnpm {pinned}, and `pnpm --version` did not say which release is installed; "
            "--offline cannot fetch the pinned release"
        )
    if major(installed) != major(pinned):
        return fail(
            f"app/package.json pins pnpm {pinned} and pnpm {installed} is installed, of another major version; "
            f"--offline cannot fetch the pinned release: install a release of pnpm {major(pinned)}"
        )
    if installed != pinned:
        say(f"app/package.json pins pnpm {pinned}, and pnpm {installed} of the same major version is used offline")
    return 0


def toolchain(offline: bool, given: dict[str, str]) -> int:
    """The Rust toolchain that `rust-toolchain.toml` pins, installed if it is missing."""
    probe = dict(given, RUSTUP_AUTO_INSTALL="0")
    done = quiet(["cargo", "--version"], probe)
    if done is not None and done.returncode == 0:
        return 0
    if offline:
        return fail("the Rust toolchain that rust-toolchain.toml pins is not installed, and --offline fetches nothing")
    if shutil.which("rustup") is None:
        return fail("the Rust toolchain that rust-toolchain.toml pins is not installed, and rustup is not on the path")
    step = Step(("rustup", "toolchain", "install"), "")
    say(str(step))
    if subprocess.run(step.words, cwd=ROOT, env=given, check=False).returncode != 0:
        return fail(f"`{step}` failed: the Rust toolchain could not be installed")
    return 0


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python3 tools/setup",
        description="Installs the dependencies of every language from the lock files.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="take everything from the tools' caches, use no network, and fail if something is missing",
    )
    options = parser.parse_args(arguments)
    given = environment(options.offline)

    missing = [tool for tool in ("cargo", "pnpm", "uv") if shutil.which(tool) is None]
    if missing:
        named = ", ".join(f"`{tool}`" for tool in missing)
        return fail(f"{named} must be on the path: install rustup, pnpm and uv, and run this again")

    pinned = pinned_pnpm()
    if options.offline and pinned is not None and offline_pnpm(pinned, given) != 0:
        return 1

    before = digests()
    if toolchain(options.offline, given) != 0:
        return 1
    for step in steps(options.offline):
        say(str(step))
        done_step = subprocess.run(step.words, cwd=ROOT / step.folder, env=given, check=False)
        if done_step.returncode != 0:
            changed = [name for name, digest in digests().items() if digest != before[name]]
            if changed:
                return fail(f"`{step}` failed, and changed {', '.join(changed)}, which setup never does")
            hint = " The caches lack something: run it once without --offline." if options.offline else ""
            return fail(f"`{step}` failed with status {done_step.returncode}.{hint}")
    changed = [name for name, digest in digests().items() if digest != before[name]]
    if changed:
        return fail(f"{', '.join(changed)} changed, which setup never does: the lock files and the manifests differ")
    say("everything is installed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
