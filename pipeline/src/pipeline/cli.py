"""The command `pipeline`, whose sub-commands the units of the build add one by one."""

from __future__ import annotations

import argparse
import sys

from pipeline import places
from pipeline.fetch import FetchError, fetch
from pipeline.lock import LockError


def parser() -> argparse.ArgumentParser:
    """The command's arguments: the sub-command `fetch`, and `--help`."""
    made = argparse.ArgumentParser(
        prog="pipeline",
        description="Builds the program's content from open datasets, on this machine.",
    )
    commands = made.add_subparsers(dest="command", metavar="COMMAND", title="commands")
    commands.add_parser(
        "fetch",
        help="download what the lock file pins and is not archived, and verify checksums",
        description="Downloads anything in the lock file not yet archived; verifies checksums.",
    )
    return made


def main(arguments: list[str] | None = None) -> int:
    """Runs the command. With no sub-command given it prints its help."""
    made = parser()
    chosen = made.parse_args(arguments)
    if chosen.command is None:
        made.print_help()
    elif chosen.command == "fetch":
        try:
            fetch(places.lock_file(), places.sources(), places.models())
        except (LockError, FetchError) as error:
            print(f"pipeline fetch: {error}", file=sys.stderr)
            return 1
    return 0
