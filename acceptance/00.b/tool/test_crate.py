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
DEPENDENCY_TABLES = ("dependencies", "dev-dependencies", "build-dependencies")

# What a source file may not do: open a file, read a clock, read the environment, start a
# process. Each pattern is tried on the code, with its comments and its strings blanked.
FORBIDDEN = [
    r"\bstd\s*::\s*(?:fs|env|process)\b",
    r"\buse\s+std\s*::\s*\{[^}]*\b(?:fs|env|process)\b[^}]*\}",
    r"\bSystemTime\b",
    r"\bInstant\b",
    r"\bUNIX_EPOCH\b",
    r"\bFile\s*::",
    r"\bOpenOptions\b",
    r"\bCommand\s*::",
    r"\bread_to_string\b",
    r"\bread_dir\b",
    r"\b(?:option_)?env!\s*\(",
    r"\binclude_(?:str|bytes)!\s*\(",
]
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
    "let s = include_str!(\"x.txt\");",
    "use std::process;",
]
CLEAN = [
    "use std::fmt;",
    "use std::str::FromStr;",
    "// reads no file, std::fs is not used",
    "/* std::env */ let a = 1;",
    "let word = \"std::fs\";",
    "let environment = 1; let filed = 2; let commanded = 3;",
]


def blanked(source: str) -> str:
    source = re.sub(r"/\*.*?\*/", " ", source, flags=re.S)
    source = re.sub(r"//[^\n]*", " ", source)
    return re.sub(r'"(?:[^"\\]|\\.)*"', '""', source)


def offences(source: str) -> list[str]:
    code = blanked(source)
    return [pattern for pattern in FORBIDDEN if re.search(pattern, code)]


def required(manifest: dict) -> set[str]:
    names: set[str] = set()
    for table in DEPENDENCY_TABLES:
        names |= set(manifest.get(table, {}))
    for target in manifest.get("target", {}).values():
        for table in DEPENDENCY_TABLES:
            names |= set(target.get(table, {}))
    return names


class Crate(unittest.TestCase):
    def test_s026_the_crate_contracts_is_a_member_of_the_workspace(self) -> None:
        top = tomllib.loads((ROOT / "Cargo.toml").read_text(encoding="utf-8"))
        self.assertIn("crates/contracts", top["workspace"]["members"])
        manifest = tomllib.loads((CRATE / "Cargo.toml").read_text(encoding="utf-8"))
        self.assertEqual("contracts", manifest["package"]["name"])
        self.assertEqual(ALLOWED, required(manifest))
        sources = sorted(path for path in CRATE.rglob("*.rs") if "target" not in path.relative_to(CRATE).parts)
        self.assertIn(CRATE / "src" / "lib.rs", sources)
        for path in sources:
            with self.subTest(file=path.relative_to(ROOT).as_posix()):
                found = offences(path.read_text(encoding="utf-8"))
                self.assertEqual([], found, "opens a file, reads a clock or the environment, or starts a process")

    def test_s026_the_check_can_tell(self) -> None:
        # The scan above must find each thing that the statement rules out, and none that it allows.
        for snippet in OFFENDERS:
            self.assertNotEqual([], offences(snippet), snippet)
        for snippet in CLEAN:
            self.assertEqual([], offences(snippet), snippet)
        self.assertEqual({"serde"}, required({"dependencies": {"serde": {}}}))
        self.assertEqual(
            {"serde", "serde_json", "cc"},
            required(
                {
                    "dependencies": {"serde": {}},
                    "dev-dependencies": {"serde_json": {}},
                    "target": {"cfg(unix)": {"build-dependencies": {"cc": {}}}},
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
