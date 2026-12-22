"""The command `pipeline`, whose sub-commands the units of the build add one by one."""

from __future__ import annotations

import argparse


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
    return 0
