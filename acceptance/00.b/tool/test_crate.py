"""Unit 00.b, the code itself: statement 26 (the crate `contracts`) and statement 28 (the
two copies of `contracts.py`). Both hold of the stubs, which are in place before the unit
has code."""

from __future__ import annotations

import ast
import re
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CRATE = ROOT / "crates" / "contracts"
COPIES = (
    ROOT / "pipeline" / "src" / "pipeline" / "contracts.py",
    ROOT / "speech" / "src" / "speech" / "contracts.py",
)

ALLOWED = {"serde", "specta", "icu_normalizer"}
FOR_TESTS = {"serde_json"}
DEPENDENCY_TABLES = ("dependencies", "build-dependencies")

# What a source file may not do: open a file, read a clock, read the environment, start a
# process, reach the network. The source is read as Rust's tokens, so that a string or a
# comment never hides one; a token that names any of these fails wherever it stands in a path.
FORBIDDEN = {
    "fs", "env", "process", "net", "SystemTime", "Instant", "File", "OpenOptions", "Command",
    "option_env", "include_str", "include_bytes", "include",
}
OFFENDERS = [
    "use std::fs;",
    "std::fs::read(path)",
    "use std::{env, fmt};",
    "let v = std::env::var(\"A\");",
    "let t = SystemTime::now();",
    "let t = std::time::Instant::now();",
    "let f = File::open(p);",
    "std::process::Command::new(\"ls\")",
    "let d = env!(\"CARGO_MANIFEST_DIR\");",
    "let d = option_env!(\"CARGO_MANIFEST_DIR\");",
    "let s = include_str!(\"x.txt\");",
    "let s = include_bytes!(\"x.bin\");",
    "include!(\"x.rs\");",
    "use std::process;",
    "use std::net::TcpStream;",
    "let o = OpenOptions::new();",
    "let process = 1;",
    # A `//` inside a string must not swallow the rest of its line.
    "const A: &str = \"media://localhost/asset/\"; std::fs::read(p);",
    "const A: &str = \"media://localhost/asset/\"; let t = SystemTime::now(); const B: &str = \"media://localhost/capture/\";",
    "use std::{io::{self, Read}, fs};\nfs::read(\"x\");",
    # A literal that holds a quote must not open a string.
    "let q = '\"'; File::open(p);",
    "let q = '\\''; File::open(p);",
    "fn f<'a>(x: &'a str) { std::fs::read(x) }",
    "let s = r#\"a \"quoted\" b\"#; env::var(\"A\");",
    "let s = br##\"a\"#b\"##; env::var(\"A\");",
    "let s = b\"a\"; env::var(\"A\");",
    "/* a */ std::fs::read(p); /* b */",
    "let s = \"a\\\"b\"; std::fs::read(p);",
    # A byte literal with an escape: its closing quote is the one after the escaped character.
    "f(b'\\'','\"'); std::fs::read(p); g(\"x\");",
    "#[rustfmt::skip]\nconst Q: (u8, char) = (b'\\'','\"');\nstd::fs::read(\"x\");\nstd::env::var(\"A\");",
    # A format string that holds `//` and a call after it.
    "format!(\"media://localhost/asset/{}{}\", id, std::env::var(\"HOME\").unwrap())",
]
CLEAN = [
    "use std::fmt;",
    "use std::str::FromStr;",
    "// reads no file, std::fs is not used",
    "/// A doc comment that says std::env and File::open.\nfn f() {}",
    "/* std::env */ let a = 1;",
    "/* a /* std::fs */ still a comment, SystemTime */ let a = 1;",
    "let word = \"std::fs\";",
    "let word = r#\"std::fs \"quoted\" env!(\"A\")\"#;",
    "let word = b\"std::process\";",
    "let q = '\"'; let slash = '/'; let quote = '\\''; let a = 1;",
    "fn f<'a>(x: &'a str) -> &'a str { x }",
    "let environment = 1; let filed = 2; let commanded = 3; let processed = 4; let internet = 5;",
    "pub const MEDIA_ASSET: &str = \"media://localhost/asset/\";\npub const MEDIA_CAPTURE: &str = \"media://localhost/capture/\";\n",
    "let q = (b'\\'', b'\"', b'\\\\', b'\\x41', b'a'); let a = 1;",
    "let a = x != y; let b = include != 1;".replace("include", "included"),
]


def tokens(source: str) -> list[str]:
    """The names in Rust source, with its comments, strings and character literals left out."""
    found: list[str] = []
    i, n = 0, len(source)
    while i < n:
        ch = source[i]
        if source.startswith("//", i):
            end = source.find("\n", i)
            i = n if end < 0 else end
        elif source.startswith("/*", i):
            depth, i = 1, i + 2
            while i < n and depth:
                if source.startswith("/*", i):
                    depth, i = depth + 1, i + 2
                elif source.startswith("*/", i):
                    depth, i = depth - 1, i + 2
                else:
                    i += 1
        elif ch == '"':
            i = after_string(source, i + 1)
        elif ch == "'":
            if i + 1 < n and source[i + 1] == "\\":
                i = source.index("'", i + 3) + 1
            elif i + 2 < n and source[i + 2] == "'":
                i += 3
            else:
                i += 1  # a lifetime: its name follows as an ordinary name
        elif ch.isidentifier():
            j = i + 1
            while j < n and (source[j].isalnum() or source[j] == "_"):
                j += 1
            word = source[i:j]
            if word in ("r", "br", "cr") and j < n and source[j] in '#"':
                k = j
                while k < n and source[k] == "#":
                    k += 1
                if k < n and source[k] == '"':
                    closing = '"' + "#" * (k - j)
                    end = source.find(closing, k + 1)
                    i = n if end < 0 else end + len(closing)
                    continue
            if word in ("b", "c") and j < n and source[j] == '"':
                i = after_string(source, j + 1)
                continue
            if word == "b" and j + 1 < n and source[j] == "'":
                i = source.index("'", j + 3 if source[j + 1] == "\\" else j + 2) + 1
                continue
            found.append(word)
            i = j
        else:
            i += 1
    return found


def after_string(source: str, i: int) -> int:
    while i < len(source):
        if source[i] == "\\":
            i += 2
        elif source[i] == '"':
            return i + 1
        else:
            i += 1
    return i


def offences(source: str) -> list[str]:
    return [word for word in tokens(source) if word in FORBIDDEN]


def required(manifest: dict) -> tuple[set[str], set[str]]:
    """The crates that a manifest requires, and the crates it requires for development alone."""
    names: set[str] = set()
    development = set(manifest.get("dev-dependencies", {}))
    for table in DEPENDENCY_TABLES:
        names |= set(manifest.get(table, {}))
    for target in manifest.get("target", {}).values():
        for table in DEPENDENCY_TABLES:
            names |= set(target.get(table, {}))
        development |= set(target.get("dev-dependencies", {}))
    return names, development


class Crate(unittest.TestCase):
    def test_s026_the_crate_contracts_is_a_member_of_the_workspace(self) -> None:
        top = tomllib.loads((ROOT / "Cargo.toml").read_text(encoding="utf-8"))
        self.assertIn("crates/contracts", top["workspace"]["members"])
        manifest = tomllib.loads((CRATE / "Cargo.toml").read_text(encoding="utf-8"))
        self.assertEqual("contracts", manifest["package"]["name"])
        names, development = required(manifest)
        self.assertEqual(ALLOWED, names)
        self.assertLessEqual(development, FOR_TESTS)
        sources = sorted((CRATE / "src").rglob("*.rs"))
        self.assertIn(CRATE / "src" / "lib.rs", sources)
        for path in sources:
            with self.subTest(file=path.relative_to(ROOT).as_posix()):
                found = offences(path.read_text(encoding="utf-8"))
                self.assertEqual([], found, "opens a file, reads a clock or the environment, starts a process, or names the network")

    def test_s026_the_check_can_tell(self) -> None:
        # The scan above must find each thing that the statement rules out, and none that it allows.
        for snippet in OFFENDERS:
            self.assertNotEqual([], offences(snippet), snippet)
        for snippet in CLEAN:
            self.assertEqual([], offences(snippet), snippet)
        self.assertEqual(["fs"], offences("const A: &str = \"media://localhost/asset/\"; std::fs::read(p);"))
        self.assertEqual(["SystemTime"], offences(OFFENDERS[18]))
        self.assertEqual(({"serde"}, set()), required({"dependencies": {"serde": {}}}))
        self.assertEqual(
            ({"serde", "cc"}, {"serde_json", "tempfile"}),
            required(
                {
                    "dependencies": {"serde": {}},
                    "dev-dependencies": {"serde_json": {}},
                    "target": {"cfg(unix)": {"build-dependencies": {"cc": {}}, "dev-dependencies": {"tempfile": {}}}},
                }
            ),
        )

    def test_s028_the_two_copies_of_contracts_py_are_the_same_byte_for_byte(self) -> None:
        first, second = (path.read_bytes() for path in COPIES)
        self.assertEqual(first, second)
        for path in COPIES:
            with self.subTest(file=path.relative_to(ROOT).as_posix()):
                self.assertEqual([], outside_the_standard_library(path.read_text(encoding="utf-8")))

    def test_s028_the_check_can_tell(self) -> None:
        self.assertEqual([], outside_the_standard_library("import re\nfrom dataclasses import dataclass\nfrom __future__ import annotations\n"))
        self.assertEqual(["pytest"], outside_the_standard_library("import pytest\n"))
        self.assertEqual(["serde.x"], outside_the_standard_library("from serde.x import y\n"))
        self.assertEqual(["."], outside_the_standard_library("from . import other\n"))
        self.assertEqual(["numpy"], outside_the_standard_library("import json, numpy\n"))
        self.assertEqual(["x"], outside_the_standard_library("def f():\n    import x\n"))


def outside_the_standard_library(source: str) -> list[str]:
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found += [a.name for a in node.names if a.name.split(".")[0] not in sys.stdlib_module_names]
        elif isinstance(node, ast.ImportFrom):
            if node.level > 0:
                found.append("." * node.level + (node.module or ""))
            elif (node.module or "").split(".")[0] not in sys.stdlib_module_names:
                found.append(node.module or "")
    return found


class Development(unittest.TestCase):
    def test_s029_rust_and_python_name_the_development_paths_alike(self) -> None:
        source = "\n".join(path.read_text(encoding="utf-8") for path in sorted((CRATE / "src").rglob("*.rs")))
        match = re.search(r"pub\s+mod\s+development\s*\{(.*?)\n\}", source, re.S)
        self.assertIsNotNone(match, "no module `development` in the crate")
        assert match is not None
        rust = re.findall(r'pub\s+const\s+(\w+)\s*:\s*&(?:\'static\s+)?str\s*=\s*"([^"]*)"', match.group(1))
        self.assertEqual(
            ["SOURCES", "WORK", "ORDER_TSV", "TEXTS", "CLIPS", "BUILD", "SPEECH"], [n for n, _ in rust]
        )
        for path in COPIES:
            with self.subTest(file=path.relative_to(ROOT).as_posix()):
                text = path.read_text(encoding="utf-8")
                found = re.findall(r'^(DATA_\w+)\s*(?::\s*\w+)?\s*=\s*"([^"]*)"', text, re.M)
                self.assertEqual([("DATA_" + n, v) for n, v in rust], found)

    def test_s030_both_copies_make_the_same_error(self) -> None:
        import importlib.util
        import json

        made = []
        for i, path in enumerate(COPIES):
            spec = importlib.util.spec_from_file_location(f"copy_{i}", path)
            assert spec is not None and spec.loader is not None
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            self.assertTrue(hasattr(module, "boundary_error"), path.as_posix())
            made.append(json.dumps(module.boundary_error("a.b", "m", {"k": 1})))
        self.assertEqual(made[0], made[1])
        self.assertEqual('{"code": "a.b", "message": "m", "detail": {"k": 1}}', made[0])
