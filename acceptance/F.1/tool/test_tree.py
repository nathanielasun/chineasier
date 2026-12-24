"""Statement 21: the harness keeps no trace of a hand in git.

Passes on empty code: an empty folder holds no log either. The conditions about the harness's
own `.gitignore` and the build apply once there is an application to build.

One static rule of the tree stands here too: the page's folder holds nothing but what a page loads, since every file of that
folder goes into the application's executable (`f1-harness`), which a session by hand, the self-check and a rehearsal all run,
and every script there into the header served with every page (SESSION.md, "A rehearsal's window stands aside"). Only the two
pages in `PAGES` are exempt, each by its path from the folder: every other file there, an HTML file included, must be named by
a `src` or an `href` of one of the two.
"""

from __future__ import annotations

import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

from f1 import COMMIT, HARNESS, ROOT, git

SOURCE = {".rs", ".toml", ".json", ".html", ".js", ".css", ".py", ".plist", ".conf", ".yml", ".yaml", ".svg", ".ts"}
LOG_NAMES = re.compile(r"(?:^|/)(?:log|answers|build)\.json$|\.(?:jsonl|ndjson|log|csv)$")
ADDRESS = re.compile(r"\b(?:https?|wss?|ftp)://|\b\d{1,3}(?:\.\d{1,3}){3}\b")
MAX = 2_000_000
PAGES = ("index.html", "selfcheck.html")  # the pages the harness serves, in the page's folder


def tracked() -> list[str]:
    return git("ls-files", "--", "harness/F.1")


def present() -> list[str]:
    """Tracked, and not tracked yet but not ignored."""
    return sorted(set(tracked()) | set(git("ls-files", "--others", "--exclude-standard", "--", "harness/F.1")))


def readable(path: str) -> str | None:
    file = ROOT / path
    if not file.is_file() or file.stat().st_size > MAX:
        return None
    try:
        return file.read_text()
    except UnicodeDecodeError:
        return None


class Named(HTMLParser):
    """Collects what a page's tags name by `src` or `href`. A tag inside a comment is no tag, so it names nothing."""

    def __init__(self) -> None:
        super().__init__()
        self.paths: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.paths.update(value.removeprefix("./") for key, value in attrs if key in ("src", "href") and value)


class Traces(unittest.TestCase):
    def test_s021_nothing_tracked_is_a_sessions_log(self) -> None:
        for path in tracked():
            self.assertIsNone(LOG_NAMES.search(path), f"{path} is a session's log by its name")
            parts = Path(path).parts
            self.assertNotIn("data", parts[2:], f"{path} is under a folder of session data")
            if path.endswith(".md") or path.endswith("Cargo.lock"):
                continue
            text = readable(path)
            if text is None:
                continue
            for number, line in enumerate(text.splitlines(), 1):
                line = line.strip()
                if not (line.startswith("{") and line.endswith("}")):
                    continue
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if isinstance(row, dict) and {"kind", "t", "rx"} <= set(row):
                    self.fail(f"{path}:{number} is a line of a session's log")

    def test_s021_nothing_tracked_is_a_result_made_by_a_test(self) -> None:
        for path in tracked():
            if path.endswith(".md"):
                continue
            text = readable(path)
            if text is not None:
                self.assertNotIn(COMMIT, text, f"{path} holds the made-up commit of the reckoning's tests")

    def test_s021_the_sessions_folder_of_data_is_ignored(self) -> None:
        done = git("check-ignore", "data/harness/F.1/session-1/log.jsonl")
        self.assertTrue(done, "git does not ignore a session's log under data/harness/F.1/")

    def test_s021_the_harness_has_a_gitignore_of_its_own_for_what_a_build_leaves(self) -> None:
        if not (HARNESS / "app" / "Cargo.toml").is_file():
            return  # nothing to build yet
        ignore = HARNESS / ".gitignore"
        self.assertTrue(ignore.is_file(), "harness/F.1/.gitignore is missing")
        lines = [line.strip() for line in ignore.read_text().splitlines() if not line.startswith("#")]
        self.assertTrue(any("target" in line for line in lines), "its .gitignore does not name Cargo's target folder")
        self.assertTrue(git("check-ignore", "harness/F.1/app/target/debug/probe"), "a build's output is not ignored")

    def test_s021_sources_page_and_configuration_hold_no_address_of_a_host(self) -> None:
        for path in present():
            name = Path(path).name
            if name == "Cargo.lock" or Path(path).suffix not in SOURCE:
                continue
            text = readable(path)
            if text is None:
                continue
            for number, line in enumerate(text.splitlines(), 1):
                found = ADDRESS.search(line)
                self.assertIsNone(found, f"{path}:{number} holds an address of a host: {found and found.group(0)}")

    def test_s021_the_pages_folder_holds_nothing_but_what_a_page_loads(self) -> None:
        folder = HARNESS / "app" / "page"
        if not folder.is_dir():
            return  # no page yet
        named = Named()
        for page in PAGES:
            if (folder / page).is_file():
                named.feed((folder / page).read_text())
                named.close()
                named.reset()
        files = sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())
        unloaded = [path for path in files if path not in PAGES and path not in named.paths]
        self.assertEqual(
            unloaded, [],
            f"no `src` or `href` of {' or '.join(PAGES)} names these files of harness/F.1/app/page/: {', '.join(unloaded)}. "
            "Only those two pages need no such name; every other file, an HTML file included, does. "
            "Every file of that folder goes into the application's executable (`f1-harness`), which a session by hand, the "
            "self-check and a rehearsal all run, and every script there into the header served with every page, so that a "
            "file of a rehearsal's alone there reaches a session by hand and the self-check.",
        )


if __name__ == "__main__":
    unittest.main()
