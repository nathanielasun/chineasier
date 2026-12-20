"""Statement 8 of unit F.6: the harness keeps no log, no installed package and no face in git.

Passes on empty code: a folder that holds only the form of a session (`SESSION.md`) holds none of
them. A tracked file whose name ends in `.log` or `.jsonl` is a log (the pad's own log, `pad.jsonl`,
holds the owner's touches, and traces of a hand stay out of git). Where the harness has an application,
it is held to the rest of the statement: nothing of
`node_modules`, `target` or `gen`; neither copy of PixiJS in `page/`; nothing under `page/face/`;
no file whose name ends in `.ttf`, `.ttc` or `.otf`; and no address of a host in its sources.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import tomllib
import unittest
from pathlib import Path

from f6_support import ROOT, run, said

SOURCE_SUFFIXES = {".rs", ".html", ".js", ".mjs", ".cjs", ".css", ".py", ".ts"}
NAMESPACES = (
    "http://www.w3.org/2000/svg",
    "http://www.w3.org/1999/xlink",
    "http://www.w3.org/1999/xhtml",
    "http://www.w3.org/1998/Math/MathML",
    "http://www.w3.org/XML/1998/namespace",
    "http://www.w3.org/2000/xmlns/",
)
ADDRESS = re.compile(r"\b(?:https?|wss?|ftps?)://([^\s/'\"`)<>\\]*)[^\s'\"`)<>\\]*", re.IGNORECASE)
LINK = re.compile(r"\]\(")
RESULT = re.compile(r"^s0(?:0[1-9]|1[0-7])\.json$")
FONT = (".ttf", ".ttc", ".otf")
PIXI = ("pixi.js", "pixi-unsafe-eval.js")
MADE_UP = "0123456789abcdef0123456789abcdef01234567"  # the commit of the tests of statement 6


def local(host: str) -> bool:
    host = host.split("@")[-1].split(":")[0].casefold().rstrip(".")
    return host == "localhost" or host.endswith(".localhost")


def listed(root: Path) -> tuple[list[str], list[str]]:
    """What git tracks under harness/F.6/, and what it would add (not ignored)."""
    words = ["git", "ls-files", "-z", "--", "harness/F.6"]
    tracked = run(words, cwd=root)
    added = run([*words[:3], "--others", "--exclude-standard", *words[3:]], cwd=root)
    assert tracked.returncode == 0 and added.returncode == 0, said(tracked) + said(added)
    return (
        [p for p in tracked.stdout.split("\0") if p],
        [p for p in added.stdout.split("\0") if p],
    )


def faults(root: Path) -> list[str]:
    """What is wrong under harness/F.6/ of `root`, as lines."""
    found: list[str] = []
    tracked, added = listed(root)
    for path in tracked:
        parts = Path(path).parts
        name = parts[-1]
        if {"node_modules", ".pnpm", "target", "gen", "data"} & set(parts):
            found.append(f"tracked, and left by an install or a build: {path}")
        if name == "session.log" or name.lower().endswith((".log", ".jsonl")) or "sessions" in parts:
            found.append(f"tracked, and a session's log: {path}")
        if name.lower().endswith(FONT):
            found.append(f"tracked, and a face: {path}")
        if parts[2:3] == ("app",) and parts[3:5] == ("page", "face"):
            found.append(f"tracked, and under page/face/, where the prepared face is copied: {path}")
        if parts[2:3] == ("app",) and parts[3:4] == ("page",) and name in PIXI:
            found.append(f"tracked, and a copy of PixiJS in page/: {path}")
        if len(parts) != 3 and RESULT.match(name):
            found.append(f"tracked, and a result that is not directly in harness/F.6/: {path}")
        if len(parts) == 3 and RESULT.match(name):
            try:
                result = json.loads((root / path).read_text())
                commit = str(result.get("commit", ""))
                good = (
                    result.get("unit") == "F.6"
                    and result.get("verdict") in ("holds", "fails")
                    and re.fullmatch(r"[0-9a-f]{40}", commit)
                    and isinstance(result.get("numbers"), dict)
                )
            except (ValueError, OSError, AttributeError):
                good = False
            if not good:
                found.append(f"tracked, and no result in the form of a result: {path}")
            else:
                known = run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], cwd=root).returncode == 0
                if commit == MADE_UP or not known:
                    found.append(f"tracked, and a result of a made-up session or of a commit unknown here: {path}")
    everything = sorted(set(tracked) | set(added))
    has_app = any(Path(p).parts[2:3] == ("app",) for p in everything)
    if has_app:
        ignores = [p for p in everything if Path(p).name == ".gitignore"]
        if not ignores:
            found.append("the harness has no .gitignore of its own")
        folders = []
        for path in everything:
            if Path(path).name == "Cargo.toml" and Path(path).parts[2:3] == ("app",):
                data = tomllib.loads((root / path).read_text())
                if "package" in data and "workspace" in data:
                    folders.append(Path(path).parent.as_posix())
        if len(folders) != 1:
            found.append(f"no one Cargo package with a workspace of its own under harness/F.6/app/: {folders}")
        samples = ["harness/F.6/app/node_modules/pixi.js/x", "harness/F.6/app/page/face/ukai-cn.ttf"]
        for folder in folders[:1]:
            samples += [f"{folder}/target/debug/x", f"{folder}/gen/schemas/x"]
        for sample in samples:
            done = run(["git", "check-ignore", "-v", "--no-index", "--", sample], cwd=root)
            source = done.stdout.split(":")[0] if done.returncode == 0 else ""
            if not source.startswith("harness/F.6/"):
                found.append(f"the harness's own .gitignore does not name what is left at {sample}")
    for path in everything:
        parts = Path(path).parts
        name = parts[-1]
        in_app = parts[2:3] == ("app",)
        read = (
            (len(parts) == 3 and Path(name).suffix == ".py")  # reckon.py, face.py and any other beside them
            or (in_app and Path(name).suffix in SOURCE_SUFFIXES)
            or (in_app and name == "tauri.conf.json")
            or (in_app and "capabilities" in parts and name.endswith(".json"))
            or (name == "README.md" and len(parts) == 3)
        )
        if not read or name in ("package.json", "Cargo.lock", "pnpm-lock.yaml"):
            continue
        text = (root / path).read_text(errors="replace")
        for match in ADDRESS.finditer(text):
            address = match.group(0)
            if not local(match.group(1)) and not any(address.startswith(n) for n in NAMESPACES):
                found.append(f"{path} holds the address {address}")
        if name == "README.md" and LINK.search(text):
            found.append(f"{path}, the sheet for the owner, carries a link")
    return found


class Nothing(unittest.TestCase):
    def test_s008_the_harness_keeps_no_log_and_no_installed_package_in_git(self) -> None:
        self.assertEqual([], faults(ROOT))

    def test_s008_the_check_sees_what_it_is_made_to_see(self) -> None:
        """The check above is tried on a small repository that holds each fault, and on one that holds none."""
        holder = Path(tempfile.mkdtemp(prefix="f6-kept-"))
        self.addCleanup(shutil.rmtree, holder, True)
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
        root = holder / "repo"
        root.mkdir()
        run(["git", "init", "-q"], cwd=root)

        def write(relative: str, text: str) -> None:
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)

        write("harness/F.6/SESSION.md", "the form, with https://example.org/ in it\n")
        write("harness/F.6/reckon.py", "print('ok')\n")
        write("harness/F.6/app/.gitignore", "node_modules/\ntarget/\ngen/\n/page/face/\n")
        write("harness/F.6/app/Cargo.toml", '[package]\nname = "x"\n[workspace]\n')
        write("harness/F.6/app/package.json", '{"homepage": "https://example.org/"}\n')
        write("harness/F.6/app/page/index.html", '<svg xmlns="http://www.w3.org/2000/svg"></svg>\n')
        write("harness/F.6/app/src-tauri/src/main.rs", "// http://localhost:1420/\nfn main() {}\n")
        self.assertEqual([], faults(root))
        run(["git", "add", "-A"], cwd=root)
        done = run([*git, "commit", "-q", "-m", "x"], cwd=root)
        self.assertEqual(0, done.returncode, said(done))
        head = run(["git", "rev-parse", "HEAD"], cwd=root).stdout.strip()

        def result(commit: str) -> str:
            return json.dumps({"unit": "F.6", "statement": 1, "verdict": "holds", "commit": commit, "numbers": {}})

        write("harness/F.6/s001.json", result(head))
        run(["git", "add", "-A"], cwd=root)
        self.assertEqual([], faults(root), "a result of a commit that the repository knows is no fault")
        run(["git", "rm", "-rfq", "--cached", "harness/F.6/s001.json"], cwd=root)
        (root / "harness/F.6/s001.json").unlink()
        for relative, text, word in [
            ("harness/F.6/s001.json", result(MADE_UP), "made-up"),
            ("harness/F.6/s001.json", result("f" * 40), "unknown"),
            ("harness/F.6/results/s002.json", result(head), "not directly"),
            ("harness/F.6/app/node_modules/pixi.js/index.js", "x\n", "install"),
            ("harness/F.6/app/src-tauri/target/debug/a.rs", "x\n", "install"),
            ("harness/F.6/app/gen/schemas/desktop-schema.json", "{}\n", "install"),
            ("harness/F.6/sessions/one/session.log", "leg\n", "log"),
            ("harness/F.6/pad.jsonl", '{"kind":"touch","x":0.5}\n', "log"),
            ("harness/F.6/app/page/trace.JSONL", '{"kind":"touch"}\n', "log"),
            ("harness/F.6/sessions/two/pad.jsonl", '{"kind":"scroll"}\n', "log"),
            ("harness/F.6/app/page/pixi.js", "x\n", "PixiJS"),
            ("harness/F.6/app/page/pixi-unsafe-eval.js", "x\n", "PixiJS"),
            ("harness/F.6/app/page/face/covered.txt", "x\n", "page/face"),
            ("harness/F.6/app/page/face/ukai-cn.ttf", "x\n", "face"),
            ("harness/F.6/app/src/ukai.ttc", "x\n", "face"),
            ("harness/F.6/app/page/other.OTF", "x\n", "face"),
            ("harness/F.6/face.py", "URL = 'https://example.org/ukai.ttc'\n", "address"),
            ("harness/F.6/app/page/main.js", "fetch('https://example.org/data')\n", "address"),
            ("harness/F.6/README.md", "[the page](harness/F.6/app)\n", "link"),
        ]:
            with self.subTest(fault=relative):
                write(relative, text)
                run(["git", "add", "-f", "-A"], cwd=root)
                self.assertTrue([f for f in faults(root) if word in f or relative in f], faults(root))
                run(["git", "rm", "-rfq", "--cached", relative], cwd=root)
                (root / relative).unlink()
        # A harness whose own .gitignore does not name what a build leaves is a fault.
        write("harness/F.6/app/.gitignore", "node_modules/\n")
        run(["git", "add", "-A"], cwd=root)
        self.assertTrue([f for f in faults(root) if "does not name" in f], faults(root))
        # ... and one that names all but the face is a fault, since `git add -A` would take the 17 MB face.
        write("harness/F.6/app/.gitignore", "node_modules/\ntarget/\ngen/\n")
        run(["git", "add", "-A"], cwd=root)
        self.assertTrue([f for f in faults(root) if "does not name" in f and "page/face" in f], faults(root))
        self.assertFalse([f for f in faults(root) if "does not name" in f and "page/face" not in f], faults(root))


if __name__ == "__main__":
    unittest.main()
