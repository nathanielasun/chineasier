"""Statements 10 to 16 of unit 00.a: the program, its window and its interface."""

from __future__ import annotations

import json
import os
import pwd
import re
import signal
import subprocess
import tempfile
import time
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from scaffold import ROOT, build_site, run, said, toml

CONFIG = ROOT / "src-tauri" / "tauri.conf.json"
VITE = ROOT / "app" / "vite.config.ts"
FRAME = ROOT / "app" / "src" / "app.html"
BINDINGS = ROOT / "app" / "src" / "lib" / "bindings.ts"
CHECK = ["cargo", "run", "--locked", "--offline", "--package", "chineasier", "--bin", "bindings", "--", "--check"]


def config() -> dict:
    return json.loads(CONFIG.read_text())


class BodyText(HTMLParser):
    """The text of a page's body that a reader could see: not scripts, not styles."""

    def __init__(self) -> None:
        super().__init__()
        self.in_body = False
        self.hidden = 0
        self.text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "body":
            self.in_body = True
        if tag in ("script", "style", "template"):
            self.hidden += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style", "template"):
            self.hidden -= 1
        if tag == "body":
            self.in_body = False

    def handle_data(self, data: str) -> None:
        if self.in_body and not self.hidden:
            self.text.append(data)


def frame_text(html: str) -> str:
    """What a reader could read in the body of the frame, with SvelteKit's places taken out."""
    page = BodyText()
    page.feed(re.sub(r"%sveltekit\.[a-z.]+%", "", html))
    return "".join(page.text).strip()


def files_of(folder: Path) -> dict[str, tuple[int, int]] | None:
    """The size and time of change of a folder and of all in it, or None where there is no folder."""
    if not folder.exists():
        return None
    found = {}
    for path in (folder, *folder.rglob("*")):
        seen = path.lstat()
        found[str(path.relative_to(folder))] = (seen.st_size, seen.st_mtime_ns)
    return found


def hosts_of(policy: str | dict) -> list[str]:
    """The host of every source of a policy that has one. A scheme alone has none."""
    if isinstance(policy, dict):
        policy = "; ".join(
            f"{name} {value if isinstance(value, str) else ' '.join(value)}" for name, value in policy.items()
        )
    hosts: list[str] = []
    for directive in policy.split(";"):
        words = directive.split()
        for source in words[1:]:
            if source.startswith("'") or re.fullmatch(r"[a-z][a-z0-9+.-]*:", source):
                continue  # a keyword, a hash, or a scheme
            text = source if "://" in source else "//" + source
            hosts.append((urlsplit(text).hostname or source).lower())
    return hosts


class Program(unittest.TestCase):
    def test_s010_the_program_is_named_chineasier(self) -> None:
        data = config()
        self.assertEqual("chineasier", data["productName"])
        self.assertEqual("org.chineasier.desktop", data["identifier"])
        windows = data["app"]["windows"]
        self.assertEqual(1, len(windows), "the program has not exactly one window")
        self.assertEqual("chineasier", windows[0]["title"])
        self.assertEqual("chineasier", toml(ROOT / "src-tauri" / "Cargo.toml")["package"]["name"])

    def test_s011_the_window_shows_the_static_site_that_app_builds(self) -> None:
        dist = config()["build"]["frontendDist"]
        self.assertEqual((ROOT / "app" / "build").resolve(), (ROOT / "src-tauri" / dist).resolve())
        self.assertFalse(
            (ROOT / "app" / "svelte.config.js").exists(), "SvelteKit 3 has no svelte.config.js: its options are in vite.config.ts"
        )
        vite = VITE.read_text()
        self.assertIn("@sveltejs/adapter-static", vite)
        self.assertNotIn("adapter-auto", vite)
        self.assertRegex(vite, r"adapter\s*:\s*adapter\s*\(", "the plugin is not given the adapter")
        self.assertRegex(vite, r"fallback\s*:\s*[\"']index\.html[\"']", "the adapter has no fallback of index.html")
        layouts = [ROOT / "app" / "src" / "routes" / name for name in ("+layout.ts", "+layout.js")]
        found = [path.read_text() for path in layouts if path.is_file()]
        self.assertTrue(
            any(re.search(r"export\s+const\s+ssr\s*=\s*false\b", text) for text in found),
            "no root layout switches rendering on a server off",
        )
        done = build_site()
        self.assertEqual(0, done.returncode, said(done))
        self.assertTrue((ROOT / "app" / "build" / "index.html").is_file())

    def test_s012_the_frame_of_the_page_carries_no_text(self) -> None:
        html = FRAME.read_text()
        # The helper itself must see a word that is put into the body.
        self.assertEqual("word", frame_text(html.replace("<body>", "<body>word")))
        self.assertEqual("word", frame_text(html.replace("<div>", "<div>word")))
        self.assertEqual("", frame_text(html), "the body of the frame holds text")

    def test_s013_a_content_security_policy_is_set(self) -> None:
        policy = config()["app"]["security"].get("csp")
        self.assertTrue(policy, "no content security policy is set")
        if isinstance(policy, dict):
            self.assertIn("default-src", policy)
        else:
            self.assertIn("default-src", [d.split()[0] for d in policy.split(";") if d.split()])
        self.assertEqual([], hosts_of(policy), "the policy has a source that is a host")

    def test_s014_svelte_is_compiled_in_runes_mode_and_typescript_is_strict(self) -> None:
        self.assertFalse((ROOT / "app" / "svelte.config.js").exists(), "SvelteKit 3 has no svelte.config.js")
        self.assertRegex(VITE.read_text(), r"runes\s*:\s*true", "runes mode is not switched on in vite.config.ts")
        typescript = (ROOT / "app" / "tsconfig.json").read_text()
        self.assertRegex(typescript, r'"strict"\s*:\s*true', "TypeScript is not in strict mode")

    def test_s015_the_types_of_the_interface_are_generated_from_rust(self) -> None:
        before = BINDINGS.read_bytes()
        done = run(CHECK)
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual(before, BINDINGS.read_bytes(), "--check wrote the file")
        with tempfile.TemporaryDirectory() as scratch:
            other = Path(scratch) / "bindings.ts"
            other.write_bytes(before + b"\n// a difference\n")
            done = run([*CHECK, str(other)])
            self.assertEqual(1, done.returncode, said(done))
            self.assertEqual(before + b"\n// a difference\n", other.read_bytes(), "--check changed the file")
            same = Path(scratch) / "same.ts"
            same.write_bytes(before)
            done = run([*CHECK, str(same)])
            self.assertEqual(0, done.returncode, said(done))
            self.assertEqual(before, same.read_bytes(), "--check changed the file")
        self.assertEqual(before, BINDINGS.read_bytes())

    def test_s016_the_built_program_once_started_is_still_running_after_five_seconds(self) -> None:
        build = run(
            ["cargo", "build", "--locked", "--offline", "--package", "chineasier", "--bin", "chineasier", "--message-format=json"]
        )
        self.assertEqual(0, build.returncode, said(build))
        executable = None
        for line in build.stdout.splitlines():
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            if message.get("reason") == "compiler-artifact" and message.get("target", {}).get("name") == "chineasier":
                executable = message.get("executable") or executable
        self.assertTrue(executable, "cargo built no executable called chineasier")
        # The program's start makes its profile store in the folder for the application,
        # which is found from HOME. No test may write in the folder of whoever runs it, so
        # the program is given a home of its own. The system's own frameworks, which write
        # the web view's data and caches, do not read HOME: CFFIXED_USER_HOME is theirs.
        store = Path("Library") / "Application Support" / config()["identifier"]
        real = Path(pwd.getpwuid(os.getuid()).pw_dir) / store
        before = files_of(real)
        with tempfile.TemporaryDirectory() as home:
            process = subprocess.Popen(
                [executable],
                cwd=ROOT,
                env={**os.environ, "HOME": home, "CFFIXED_USER_HOME": home},
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                time.sleep(5)
                self.assertIsNone(process.poll(), f"the program ended within five seconds, with {process.returncode}")
                process.send_signal(signal.SIGTERM)
                try:
                    process.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    self.fail("the program did not end when it was told to")
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait()
            self.assertEqual(before, files_of(real), f"the program wrote in {real}")
            profiles = Path(home) / store / "profiles"
            self.assertTrue(
                profiles.is_dir() and any(profiles.iterdir()),
                "the program made no profile store under the home that the test gave it",
            )
