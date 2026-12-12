"""Statements 17 to 20 of unit 00.a: the two Python packages and the setting up."""

from __future__ import annotations

import hashlib
import re
import sys
import unittest

from scaffold import ROOT, only_python, run, said, toml

LOCKS = ("Cargo.lock", "app/pnpm-lock.yaml", "pipeline/uv.lock", "speech/uv.lock")


def names_in(requirements: list[str]) -> set[str]:
    found = set()
    for requirement in requirements:
        match = re.match(r"[A-Za-z0-9][A-Za-z0-9._-]*", requirement)
        if match:
            found.add(match.group(0).lower().replace("_", "-"))
    return found


class Packages(unittest.TestCase):
    def test_s017_pipeline_is_a_uv_project_on_3_15_and_speech_one_on_3_14(self) -> None:
        for folder, other, minor in (("pipeline", "speech", 15), ("speech", "pipeline", 14)):
            with self.subTest(folder=folder):
                project = toml(ROOT / folder / "pyproject.toml")
                specifier = project["project"]["requires-python"]
                self.assertTrue(only_python(specifier, minor), f"{folder} requires {specifier!r}, not 3.{minor} alone")
                lock = toml(ROOT / folder / "uv.lock")
                self.assertTrue(only_python(lock["requires-python"], minor), "its lock file says another version")
                packages = {package["name"] for package in lock["package"]}
                self.assertNotIn(other, packages, f"the lock file of {folder} names {other}")
                groups = [item for group in project.get("dependency-groups", {}).values() for item in group if isinstance(item, str)]
                self.assertNotIn(other, names_in(project["project"].get("dependencies", []) + groups))
                uv = project.get("tool", {}).get("uv", {})
                self.assertNotIn("workspace", uv, f"{folder} is the root of a uv workspace")
                self.assertNotIn(other, uv.get("sources", {}))
        top = ROOT / "pyproject.toml"
        if top.is_file():
            self.assertNotIn("workspace", toml(top).get("tool", {}).get("uv", {}), "a uv workspace joins the packages")
        self.assertFalse((ROOT / "uv.lock").exists(), "a lock file stands above the two projects")

    def test_s018_the_pipeline_command_runs(self) -> None:
        done = run(["uv", "run", "--offline", "--no-sync", "pipeline", "--help"], cwd=ROOT / "pipeline")
        self.assertEqual(0, done.returncode, said(done))
        self.assertIn("usage", done.stdout.lower())

    def test_s019_the_speech_package_imports(self) -> None:
        done = run(["uv", "run", "--offline", "--no-sync", "--project", "speech", "python", "-u", "-c", "import speech"])
        self.assertEqual(0, done.returncode, said(done))

    def test_s020_setup_offline_succeeds_and_leaves_every_lock_file_as_it_was(self) -> None:
        def digest() -> dict[str, str]:
            return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in LOCKS}

        before = digest()
        done = run([sys.executable, "tools/setup", "--offline"])
        self.assertEqual(0, done.returncode, said(done))
        self.assertEqual(before, digest(), "a lock file was changed")
