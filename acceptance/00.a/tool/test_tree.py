"""Statements 1 to 9 of unit 00.a: the tree, the Cargo workspace and the pinned tools."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

from scaffold import (
    ROOT,
    exact,
    features_of,
    git_ls,
    ignored,
    requirements,
    run,
    said,
    toml,
)

CRATES = ("graph", "learner", "lesson", "ink", "trackpad")


class Tree(unittest.TestCase):
    def test_s001_the_folders_of_the_layout_are_there(self) -> None:
        folders = [
            "app",
            "src-tauri",
            *[f"crates/{name}" for name in CRATES],
            "pipeline",
            "speech",
            "harness",
            "tools/gate/results",
        ]
        for folder in folders:
            with self.subTest(folder=folder):
                self.assertTrue(git_ls(f"{folder}/"), f"git tracks no file under {folder}/")

    def test_s002_nothing_under_data_is_seen_by_git(self) -> None:
        for path in ("data/a.txt", "data/sub/deep/b.bin", "data/.hidden", "data/x/y/z/w.json"):
            with self.subTest(path=path):
                self.assertTrue(ignored(path), f"{path} is not ignored")
        self.assertEqual([], git_ls("data"), "git tracks a file under data/")

    def test_s003_what_the_tools_leave_behind_is_ignored(self) -> None:
        paths = [
            "target/debug/x",
            "app/node_modules/made-up-package",
            "app/node_modules/made-up-package/index.js",
            "app/node_modules/.pnpm/made-up@1.0.0/node_modules/made-up/index.js",
            "app/build/index.html",
            "app/.svelte-kit/output/x",
            "pipeline/.venv/bin/python",
            "speech/.venv/bin/python",
            "__pycache__/x.pyc",
            "tools/gate/__pycache__/x.pyc",
            "crates/graph/deep/er/__pycache__/x.pyc",
            "pipeline/src/pipeline/__pycache__/x.pyc",
        ]
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue(ignored(path), f"{path} is not ignored")

    def test_s003_pnpm_keeps_its_own_layout(self) -> None:
        """No setting of `nodeLinker` in `app/`: the default layout refuses an import of a
        package that `app/package.json` does not require."""
        places = [
            ROOT / "app" / "pnpm-workspace.yaml",
            ROOT / "app" / ".npmrc",
            ROOT / "app" / "package.json",
            ROOT / ".npmrc",
        ]
        for place in places:
            if place.is_file():
                self.assertIsNone(
                    re.search(r"node[-_]?linker", place.read_text(), re.I),
                    f"{place.relative_to(ROOT)} sets pnpm's node linker",
                )

    def test_s004_one_cargo_workspace_at_the_top(self) -> None:
        data = toml(ROOT / "Cargo.toml")
        self.assertIn("workspace", data, "the top Cargo.toml has no [workspace]")
        members = data["workspace"].get("members", [])
        wanted = ["src-tauri", *[f"crates/{name}" for name in CRATES]]
        for member in wanted:
            self.assertIn(member, members, f"{member} is not named as a member")
        for member in members:
            self.assertIsNone(re.search(r"[*?\[]", member), f"{member} is a pattern, not a name")
        done = run(["cargo", "metadata", "--no-deps", "--offline", "--format-version", "1"])
        self.assertEqual(0, done.returncode, said(done))
        metadata = json.loads(done.stdout)
        self.assertEqual(str(ROOT.resolve()), str(Path(metadata["workspace_root"]).resolve()))
        for name in CRATES:
            folder = (ROOT / "crates" / name).resolve()
            mine = [
                package
                for package in metadata["packages"]
                if Path(package["manifest_path"]).resolve().parent == folder
            ]
            self.assertEqual(1, len(mine), f"no package in crates/{name}")
            libraries = [
                target
                for target in mine[0]["targets"]
                if any(kind in ("lib", "rlib") for kind in target["kind"])
            ]
            self.assertTrue(libraries, f"crates/{name} is not a library")
            self.assertEqual(name, libraries[0]["name"], f"the library of crates/{name} has another name")

    def test_s005_the_rust_toolchain_is_pinned(self) -> None:
        data = toml(ROOT / "rust-toolchain.toml")["toolchain"]
        self.assertRegex(data["channel"], r"^\d+\.\d+\.\d+$", "the channel is not one version")
        for component in ("rustfmt", "clippy"):
            self.assertIn(component, data.get("components", []))

    def test_s006_the_workspace_builds_with_the_network_unused(self) -> None:
        done = run(["cargo", "build", "--workspace", "--locked", "--offline"])
        self.assertEqual(0, done.returncode, said(done))

    def test_s007_tauri_is_a_release_of_version_2(self) -> None:
        lock = toml(ROOT / "Cargo.lock")
        versions = [package["version"] for package in lock["package"] if package["name"] == "tauri"]
        self.assertEqual(1, len(versions), f"the lock file holds {versions} of tauri")
        self.assertRegex(versions[0], r"^2\.\d+\.\d+$", "tauri is not a plain release of version 2")
        for name in ("tauri", "tauri-build", "tauri-specta", "specta"):
            found = requirements(name)
            self.assertTrue(found, f"{name} is required nowhere")
            written = {spec["version"] for _, spec in found if "version" in spec}
            self.assertTrue(written, f"{name} is given no version")
            for version in written:
                self.assertTrue(exact(version), f"{name} is required as {version!r}, not one exact version")
            self.assertEqual(1, len(written), f"{name} is required at {written}")

    def test_s008_the_packages_of_the_interface_are_required_at_exact_versions(self) -> None:
        package = json.loads((ROOT / "app" / "package.json").read_text())
        held = {**package.get("dependencies", {}), **package.get("devDependencies", {})}
        for name in (
            "svelte",
            "@sveltejs/kit",
            "@sveltejs/adapter-static",
            "vite",
            "@tauri-apps/api",
            "@tauri-apps/cli",
        ):
            self.assertIn(name, held, f"{name} is not required")
            self.assertRegex(held[name], r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+)?$", f"{name}: {held[name]!r} is a range")
        self.assertTrue(held["svelte"].startswith("5."), "svelte is not of version 5")
        self.assertTrue(held["@sveltejs/kit"].startswith("3."), "@sveltejs/kit is not of version 3")
        lock = (ROOT / "app" / "pnpm-lock.yaml").read_text()
        self.assertIsNone(
            re.search(r"(?m)^\s*['\"]?/?react(?:@|['\"]?:)", lock),
            "the lock file names a package called react",
        )

    def test_s009_the_learner_crate_requires_what_file_02_chose(self) -> None:
        learner = "crates/learner/Cargo.toml"
        for name in ("rusqlite", "rusqlite_migration", "uuid", "fsrs"):
            versions = {spec["version"] for _, spec in requirements(name) if "version" in spec}
            self.assertEqual(1, len(versions), f"{name} is required at {versions}")
            self.assertTrue(exact(next(iter(versions))), f"{name} is not at an exact version")
            own = toml(ROOT / learner)
            tables = [own.get(key, {}) for key in ("dependencies", "dev-dependencies")]
            self.assertTrue(any(name in table for table in tables), f"the learner crate does not require {name}")
        self.assertIn("bundled", features_of("rusqlite", "crates/learner/Cargo.toml"))
        self.assertIn("v7", features_of("uuid", "crates/learner/Cargo.toml"))
        self.assertEqual({"=7.0.0"}, {spec["version"] for _, spec in requirements("fsrs") if "version" in spec})
        done = run(["cargo", "test", "--locked", "--offline", "--manifest-path", learner])
        self.assertEqual(0, done.returncode, said(done))
        passed = sum(int(n) for n in re.findall(r"test result: ok\. (\d+) passed", done.stdout))
        self.assertGreaterEqual(passed, 1, "the learner crate has no test that passes")

