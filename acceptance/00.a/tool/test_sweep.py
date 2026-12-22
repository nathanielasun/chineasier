"""Statements 36 to 47 of unit 00.a: what the stage's sweep found in the gate, the set-up tool
and the scaffold."""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scaffold import (
    ROOT,
    Copy,
    build_site,
    environment_without_network,
    gate_failures,
    gate_module,
    gate_patched,
    git_ls,
    read_json,
    reset,
    run,
    said,
    set_up_copy,
    toml,
    without_git_place,
    without_any_tests,
    without_own_tests,
    write,
)

LOCKS = ("Cargo.lock", "app/pnpm-lock.yaml", "pipeline/uv.lock", "speech/uv.lock")
IDENTITY = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]


def executable(folder: Path, name: str, text: str) -> Path:
    path = folder / name
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return path


def commit_all(folder: Path, message: str) -> str:
    run(["git", "add", "-A"], cwd=folder)
    done = run(["git", *IDENTITY, "commit", "-q", "--allow-empty", "-m", message], cwd=folder)
    assert done.returncode == 0, said(done)
    return run(["git", "rev-parse", "HEAD"], cwd=folder).stdout.strip()


# ---------------------------------------------------------------------------------------
# 36 and 37: what the gate makes of what a runner printed
# ---------------------------------------------------------------------------------------


class Runners(unittest.TestCase):
    """The gate's `units.run_tests` is given stand-ins for `cargo`, `uv` and `pnpm` that print
    what the real ones would and leave the status that is wanted."""

    def outcome(self, runner: str, tool: str, script: str) -> tuple[dict[str, bool], str | None]:
        shims = Path(tempfile.mkdtemp(prefix="shims-"))
        self.addCleanup(shutil.rmtree, shims, True)
        executable(shims, tool, f"#!{sys.executable}\n" + script)
        where = Path(tempfile.mkdtemp(prefix="tree-"))
        self.addCleanup(shutil.rmtree, where, True)
        with mock.patch.dict(os.environ, {"PATH": f"{shims}{os.pathsep}{os.environ['PATH']}"}):
            return gate_module("units").run_tests(where, "F.9", runner, [])

    def cargo(self, lines: list[str], status: int) -> tuple[dict[str, bool], str | None]:
        body = "import sys\n" + "".join(f"print({line!r})\n" for line in lines) + f"sys.exit({status})\n"
        return self.outcome("rust", "cargo", body)

    def pytest(self, status: int) -> tuple[dict[str, bool], str | None]:
        body = (
            "import sys\n"
            "path = next(a for a in sys.argv if a.startswith('--junitxml=')).split('=', 1)[1]\n"
            "open(path, 'w').write('<testsuites><testsuite><testcase name=\"test_s001_a\"/></testsuite></testsuites>')\n"
            f"sys.exit({status})\n"
        )
        return self.outcome("pipeline", "uv", body)

    def vitest(self, status: int) -> tuple[dict[str, bool], str | None]:
        body = (
            "import sys\n"
            "path = next(a for a in sys.argv if a.startswith('--outputFile=')).split('=', 1)[1]\n"
            "open(path, 'w').write('{\"testResults\": [{\"assertionResults\": [{\"title\": \"s001 a\", \"status\": \"passed\"}]}]}')\n"
            f"sys.exit({status})\n"
        )
        return self.outcome("web", "pnpm", body)

    def test_s036_a_test_that_should_panic_and_does_is_read_as_passed(self) -> None:
        found, error = self.cargo(
            ["running 2 tests", "test s001_plain ... ok", "test s002_panics - should panic ... ok"], 0
        )
        self.assertIsNone(error)
        self.assertEqual({"s001_plain": True, "s002_panics": True}, found)

    def test_s036_a_should_panic_test_with_a_path_is_read_by_its_last_name(self) -> None:
        found, _ = self.cargo(["test checks::s002_panics - should panic ... ok"], 0)
        self.assertEqual({"s002_panics": True}, found)

    def test_s036_a_should_panic_test_that_does_not_panic_is_read_as_failed(self) -> None:
        found, _ = self.cargo(["test s002_panics - should panic ... FAILED"], 101)
        self.assertEqual(False, found.get("s002_panics"))

    def test_s037_cargo_failing_after_every_named_test_passed_is_an_error_naming_folder_and_status(self) -> None:
        found, error = self.cargo(["test s001_plain ... ok", "test result: FAILED. 1 passed; 0 failed"], 101)
        self.assertEqual({"s001_plain": True}, found)
        self.assertIsNotNone(error, "cargo's failing status was dropped")
        assert error is not None
        self.assertIn("rust", error)
        self.assertIn("101", error)

    def test_s037_cargo_with_a_failing_test_of_another_name_is_an_error_too(self) -> None:
        _, error = self.cargo(["test s001_plain ... ok", "test not_in_the_source ... FAILED"], 101)
        self.assertIsNotNone(error)

    def test_s037_cargo_that_passes_with_status_zero_is_no_error(self) -> None:
        self.assertIsNone(self.cargo(["test s001_plain ... ok"], 0)[1])

    def test_s037_pytest_failing_though_its_report_holds_only_passes_is_an_error(self) -> None:
        found, error = self.pytest(7)
        self.assertEqual({"test_s001_a": True}, found)
        self.assertIsNotNone(error, "pytest's failing status was dropped")
        assert error is not None
        self.assertIn("pipeline", error)
        self.assertIn("7", error)

    def test_s037_pytest_that_passes_is_no_error(self) -> None:
        self.assertEqual(({"test_s001_a": True}, None), self.pytest(0))

    def test_s037_vitest_failing_though_its_report_holds_only_passes_is_an_error(self) -> None:
        found, error = self.vitest(9)
        self.assertEqual({"s001 a": True}, found)
        self.assertIsNotNone(error, "vitest's failing status was dropped")
        assert error is not None
        self.assertIn("web", error)
        self.assertIn("9", error)

    def test_s037_vitest_that_passes_is_no_error(self) -> None:
        self.assertEqual(({"s001 a": True}, None), self.vitest(0))


# ---------------------------------------------------------------------------------------
# 38: an error inside the gate is no verdict
# ---------------------------------------------------------------------------------------


class ErrorsInTheGate(unittest.TestCase):
    def raised_in(self, patches: str, *arguments: str) -> subprocess.CompletedProcess[str]:
        return gate_patched(ROOT, list(arguments), patches=patches, real_selftest=False)

    def assert_no_verdict(self, done: subprocess.CompletedProcess[str], file: str, message: str) -> None:
        self.assertEqual(2, done.returncode, said(done))
        self.assertEqual("", done.stdout.strip(), "the gate printed a verdict on standard output")
        self.assertNotIn("Traceback", done.stderr)
        lines = [line for line in done.stderr.splitlines() if line.strip()]
        self.assertEqual(1, len(lines), f"not one line: {done.stderr!r}")
        self.assertIn(message, lines[0], "the line does not say what was raised")
        self.assertIn(file, lines[0], "the line does not say where it was raised")

    def test_s038_an_exception_in_a_check_ends_with_status_2_and_one_line(self) -> None:
        patches = "kept_out.check = raiser(GATE_DIR + '/kept_out.py', 'zzboom in a check')\n"
        self.assert_no_verdict(self.raised_in(patches), "kept_out.py", "zzboom in a check")

    def test_s038_the_same_with_json(self) -> None:
        patches = "kept_out.check = raiser(GATE_DIR + '/kept_out.py', 'zzboom in a check')\n"
        self.assert_no_verdict(self.raised_in(patches, "--json"), "kept_out.py", "zzboom in a check")

    def test_s038_an_exception_in_the_self_test_ends_the_same_way(self) -> None:
        patches = "selftest.run = raiser(GATE_DIR + '/selftest.py', 'zzboom in a trial')\n"
        self.assert_no_verdict(self.raised_in(patches), "selftest.py", "zzboom in a trial")
        self.assert_no_verdict(self.raised_in(patches, "--json"), "selftest.py", "zzboom in a trial")

    def test_s038_a_python_older_than_the_gate_needs_gets_status_2_and_the_version_needed(self) -> None:
        old = "/usr/bin/python3"
        self.assertTrue(Path(old).is_file(), "this test needs an older Python at /usr/bin/python3")
        found = run([old, "-c", "import sys; print(sys.version_info[0], sys.version_info[1])"]).stdout.split()
        self.assertLess(int(found[1]), 11, "the Python at /usr/bin/python3 is not older than the gate needs")
        done = run([old, "tools/gate"])
        self.assertEqual(2, done.returncode, said(done))
        self.assertEqual("", done.stdout.strip())
        self.assertNotIn("Traceback", done.stderr)
        lines = [line for line in done.stderr.splitlines() if line.strip()]
        self.assertEqual(1, len(lines), f"not one line: {done.stderr!r}")
        named = [v for v in re.findall(r"3\.\d+", lines[0]) if v != f"3.{found[1]}"]
        self.assertTrue(named, f"the line names no version needed: {lines[0]!r}")

    def _config(self, config: dict) -> list:
        folder = Path(tempfile.mkdtemp(prefix="network-tree-"))
        self.addCleanup(shutil.rmtree, folder, True)
        run(["git", "init", "-q"], cwd=folder)
        write(folder, "src-tauri/tauri.conf.json", json.dumps(config, indent=2))
        run(["git", "add", "-A"], cwd=folder)
        return [f for f in gate_module("network").check(folder) if f.path == "src-tauri/tauri.conf.json"]

    def test_s038_a_configuration_of_an_unexpected_shape_fails_the_check_network(self) -> None:
        shapes = {
            "app null": {"app": None},
            "security null": {"app": {"security": None}},
            "csp a table of null": {"app": {"security": {"csp": {"default-src": None}}}},
        }
        for name, config in shapes.items():
            with self.subTest(shape=name):
                failures = self._config(config)
                self.assertTrue(failures, "a policy that restricts nothing passed")
                self.assertTrue(all(f.check == "network" for f in failures))


# ---------------------------------------------------------------------------------------
# 39: git's variables of place
# ---------------------------------------------------------------------------------------


class GitVariables(unittest.TestCase):
    def repository(self, name: str) -> Path:
        folder = Path(tempfile.mkdtemp(prefix=name))
        self.addCleanup(shutil.rmtree, folder, True)
        run(["git", "init", "-q"], cwd=folder)
        write(folder, "data/kept.csv", "a,b\n")
        commit_all(folder, "the only commit")
        return folder

    def test_s039_the_units_own_git_commands_are_given_no_variable_of_place(self) -> None:
        mine = self.repository("mine-")
        other = self.repository("other-")
        write(other, "other-only.txt", "x")
        run(["git", "add", "-A"], cwd=other)
        staged = run(["git", "diff", "--cached", "--name-only"], cwd=other).stdout
        places = {
            "GIT_DIR": str(other / ".git"),
            "GIT_WORK_TREE": str(other),
            "GIT_INDEX_FILE": str(other / ".git" / "index"),
        }
        with mock.patch.dict(os.environ, places):
            from_os = run(["git", "rev-parse", "--show-toplevel"], cwd=mine).stdout.strip()
            from_env = run(["git", "rev-parse", "--show-toplevel"], cwd=mine, env=dict(os.environ, **places)).stdout.strip()
        self.assertEqual(os.path.realpath(mine), os.path.realpath(from_os), "git acted on the other repository")
        self.assertEqual(os.path.realpath(mine), os.path.realpath(from_env), "a given environment kept git's variables")
        self.assertEqual(staged, run(["git", "diff", "--cached", "--name-only"], cwd=other).stdout)

    def test_s039_the_gate_run_on_a_copy_leaves_a_second_repository_as_it_was(self) -> None:
        other = self.repository("second-")
        before = (
            run(["git", "rev-list", "--count", "HEAD"], cwd=other).stdout,
            run(["git", "log", "--format=%H"], cwd=other).stdout,
        )
        places = {
            "GIT_DIR": str(other / ".git"),
            "GIT_WORK_TREE": str(other),
            "GIT_INDEX_FILE": str(other / ".git" / "index"),
        }
        with Copy() as folder:
            without_any_tests(folder)
            plain = gate_patched(folder, ["--json"], env=without_git_place(), real_selftest=True)
            self.assertIn(plain.returncode, (0, 1), said(plain))
            hooked = gate_patched(folder, ["--json"], env=dict(os.environ, **places), real_selftest=True)
        after = (
            run(["git", "rev-list", "--count", "HEAD"], cwd=other).stdout,
            run(["git", "log", "--format=%H"], cwd=other).stdout,
        )
        self.assertEqual(before, after, "a commit was written to the second repository")
        self.assertEqual("", run(["git", "diff", "--cached", "--name-only"], cwd=other).stdout, "a file was staged there")
        self.assertEqual("", run(["git", "status", "--porcelain"], cwd=other).stdout, "the second repository changed")
        self.assertEqual((plain.returncode, plain.stdout), (hooked.returncode, hooked.stdout), "the variables changed the gate's result")


# ---------------------------------------------------------------------------------------
# 40: a file that no tool reads
# ---------------------------------------------------------------------------------------


class UnreadFiles(unittest.TestCase):
    STRAY = {
        "pipeline/extra/typed.py": "VALUE: int = 1\n",
        "speech/stray.py": "VALUE: int = 1\n",
        "pipeline/src/pipeline/test_inside.py": "def test_inside() -> None:\n    assert True\n",
        "app/extra/typed.ts": "export const value: number = 1;\n",
        "app/extra/never.test.ts": 'import { expect, test } from "vitest";\n\ntest("never", () => {\n  expect(1).toBe(1);\n});\n',
        "app/direct.test.ts": 'import { expect, test } from "vitest";\n\ntest("direct", () => {\n  expect(1).toBe(1);\n});\n',
    }
    UNTRACKED = {"pipeline/loose/typed.py": "VALUE: int = 1\n", "app/loose/typed.ts": "export const value: number = 1;\n"}
    FINE = ("app/vite.config.ts", "pipeline/src/pipeline/__init__.py", "app/src/lib/bindings.ts")

    def test_s040_a_tracked_file_that_no_tool_reads_fails_by_name_and_an_untracked_one_does_not(self) -> None:
        folder = set_up_copy()
        reset(folder)
        without_any_tests(folder)
        try:
            for relative, text in self.STRAY.items():
                write(folder, relative, text)
            run(["git", "add", "-A"], cwd=folder)
            for relative, text in self.UNTRACKED.items():
                write(folder, relative, text)
            status, failures = gate_failures(folder)
            self.assertEqual(1, status)
            for relative in self.UNTRACKED:
                self.assertFalse(
                    [f for f in failures if f["path"] == relative or relative in f["message"]],
                    f"a file that git does not track fails: {relative}",
                )
            for relative in self.STRAY:
                self.assertTrue(
                    [f for f in failures if f["path"] == relative or relative in f["message"]],
                    f"no failure names {relative}: {failures}",
                )
            for relative in self.FINE:
                if relative in git_ls(relative, cwd=folder):
                    self.assertFalse(
                        [f for f in failures if f["path"] == relative],
                        f"{relative} is read by a tool, and fails",
                    )
        finally:
            reset(folder)

    def test_s040_a_test_file_under_tests_that_pytest_does_not_collect_fails_by_name(self) -> None:
        # pytest does not enter a folder named `build` (its default `norecursedirs`).
        relative = "pipeline/tests/build/test_never.py"
        folder = set_up_copy()
        reset(folder)
        without_any_tests(folder)
        try:
            write(folder, relative, "def test_never() -> None:\n    raise AssertionError()\n")
            run(["git", "add", "-A"], cwd=folder)
            status, failures = gate_failures(folder)
            self.assertEqual(1, status)
            self.assertTrue(
                [f for f in failures if f["path"] == relative or relative in f["message"]],
                f"no failure names {relative}: {failures}",
            )
        finally:
            reset(folder)

    def test_s040_exclude_in_the_mypy_settings_of_either_package_fails_by_name(self) -> None:
        for package in ("pipeline", "speech"):
            with self.subTest(package=package):
                folder = set_up_copy()
                reset(folder)
                without_any_tests(folder)
                try:
                    config = folder / package / "pyproject.toml"
                    text = config.read_text()
                    self.assertIn("[tool.mypy]\n", text)
                    config.write_text(text.replace("[tool.mypy]\n", '[tool.mypy]\nexclude = ["hidden"]\n', 1))
                    write(folder, f"{package}/src/{package}/hidden.py", 'VALUE: int = "x"\n')
                    run(["git", "add", "-A"], cwd=folder)
                    status, failures = gate_failures(folder)
                    self.assertEqual(1, status)
                    name = f"{package}/pyproject.toml"
                    self.assertTrue(
                        [f for f in failures if f["path"] == name or (name in f["message"] and "exclude" in f["message"])],
                        f"no failure names {name} and exclude: {failures}",
                    )
                finally:
                    reset(folder)


# ---------------------------------------------------------------------------------------
# 46: the settings of the Python tools have one home in each package
# ---------------------------------------------------------------------------------------


class OneHomeForSettings(unittest.TestCase):
    """The rule is on a file's name alone, so each test makes a small repository and calls the
    gate's own `check_settings` on it, with no tool run."""

    NAMES = (
        "mypy.ini",
        ".mypy.ini",
        "setup.cfg",
        "tox.ini",
        "pytest.ini",
        ".pytest.ini",
        "pytest.toml",
        ".pytest.toml",
        "ruff.toml",
        ".ruff.toml",
    )

    def repository(self, files: dict[str, str], untracked: tuple[str, ...] = (), ignore: str = "") -> Path:
        folder = Path(tempfile.mkdtemp(prefix="settings-tree-"))
        self.addCleanup(shutil.rmtree, folder, True)
        run(["git", "init", "-q"], cwd=folder)
        if ignore:
            write(folder, ".gitignore", ignore)
        for relative, text in files.items():
            write(folder, relative, text)
        tracked = [r for r in files if r not in untracked]
        run(["git", "add", "-f", "--", *(tracked + ([".gitignore"] if ignore else []))], cwd=folder)
        return folder

    def named(self, folder: Path) -> list:
        return gate_module("toolchain").check_settings(folder)

    def assert_named(self, files: dict[str, str], untracked: tuple[str, ...] = ()) -> None:
        folder = self.repository(files, untracked)
        failures = self.named(folder)
        for relative in files:
            self.assertTrue(
                [f for f in failures if f.path == relative],
                f"no failure names {relative}: {failures}",
            )

    def test_s046_a_mypy_ini_beside_the_settings_fails_by_its_name(self) -> None:
        self.assert_named({"pipeline/mypy.ini": "[mypy]\nfiles = src\n"})

    def test_s046_a_setup_cfg_in_the_speech_package_fails_by_its_name(self) -> None:
        self.assert_named({"speech/setup.cfg": "[mypy]\nfiles = src\n"})

    def test_s046_a_ruff_toml_in_a_sub_folder_fails_by_its_name(self) -> None:
        self.assert_named({"pipeline/tests/ruff.toml": "line-length = 200\n"})

    def test_s046_a_pytest_toml_at_the_top_of_the_repository_fails_by_its_name(self) -> None:
        self.assert_named({"pytest.toml": ""})

    def test_s046_a_second_pyproject_toml_fails_by_its_name(self) -> None:
        self.assert_named({"tools/pyproject.toml": "[tool.ruff]\nline-length = 200\n"})

    def test_s046_each_name_of_the_list_fails_by_its_name(self) -> None:
        for name in self.NAMES:
            with self.subTest(name=name):
                self.assert_named({f"pipeline/{name}": ""})

    def test_s046_each_name_of_the_list_fails_by_its_name_in_the_other_package_and_at_the_top(self) -> None:
        for name in self.NAMES:
            for place in ("speech", "."):
                with self.subTest(name=name, place=place):
                    self.assert_named({name if place == "." else f"{place}/{name}": ""})

    def test_s046_a_file_that_git_does_not_track_yet_and_would_fails_by_its_name(self) -> None:
        self.assert_named({"speech/.ruff.toml": "line-length = 200\n"}, untracked=("speech/.ruff.toml",))

    def test_s046_an_ignored_file_does_not_count(self) -> None:
        folder = self.repository(
            {"pipeline/ruff.toml": "line-length = 200\n", "pipeline/.venv/tox.ini": ""},
            untracked=("pipeline/ruff.toml", "pipeline/.venv/tox.ini"),
            ignore="pipeline/ruff.toml\n.venv/\n",
        )
        self.assertEqual([], self.named(folder))

    def test_s046_the_two_packages_own_pyproject_toml_are_not_named(self) -> None:
        folder = self.repository(
            {
                "pipeline/pyproject.toml": "[tool.mypy]\nfiles = ['src']\n",
                "speech/pyproject.toml": "[tool.mypy]\nfiles = ['src']\n",
                "pipeline/src/pipeline/__init__.py": "",
            }
        )
        self.assertEqual([], self.named(folder))

    def test_s046_the_gate_makes_this_check_itself(self) -> None:
        # The lightest way that fails if the call is taken out of `toolchain.check`: the runs of
        # the tools and the check of unread files are replaced, and `check_settings` is a marker.
        toolchain = gate_module("toolchain")
        with (
            mock.patch.object(toolchain, "check_one", return_value=[]),
            mock.patch.object(toolchain, "check_unread", return_value=[]),
            mock.patch.object(toolchain, "check_settings", return_value=["marker"]) as called,
        ):
            found = toolchain.check(ROOT)
        called.assert_called()
        self.assertIn("marker", found)


# ---------------------------------------------------------------------------------------
# 41: a source that is not UTF-8
# ---------------------------------------------------------------------------------------


class NotUtf8(unittest.TestCase):
    FILES = (
        "app/src/routes/odd.ts",
        "src-tauri/src/odd.rs",
        "crates/odd/src/lib.rs",
        "src-tauri/capabilities/odd.json",
        "pipeline/src/pipeline/odd.py",
        "speech/src/speech/odd.py",
    )

    def tree(self, files: dict[str, bytes]) -> Path:
        folder = Path(tempfile.mkdtemp(prefix="network-tree-"))
        self.addCleanup(shutil.rmtree, folder, True)
        run(["git", "init", "-q"], cwd=folder)
        for relative, data in files.items():
            path = folder / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        run(["git", "add", "-A"], cwd=folder)
        return folder

    def test_s041_a_source_that_is_not_utf8_fails_by_name_under_the_check_network(self) -> None:
        for relative in self.FILES:
            with self.subTest(file=relative):
                folder = self.tree({relative: b"// a stray byte: \xff\xfe\n"})
                failures = [f for f in gate_module("network").check(folder) if f.path == relative]
                self.assertTrue(failures, f"{relative} passed")
                self.assertTrue(all(f.check == "network" for f in failures))

    def test_s041_the_configuration_that_is_not_utf8_fails_by_name(self) -> None:
        relative = "src-tauri/tauri.conf.json"
        folder = self.tree({relative: b'{"app": {"security": {"csp": "default-src \'self\'"}}}\n\xff'})
        failures = [f for f in gate_module("network").check(folder) if f.path == relative]
        self.assertTrue(failures, "the configuration passed")
        self.assertTrue(all(f.check == "network" for f in failures))

    def test_s041_one_stray_byte_does_not_hide_an_address_in_the_file(self) -> None:
        relative = "app/src/routes/hosted.ts"
        folder = self.tree({relative: b'const u = "https://example.com/x"; // \xff\n'})
        self.assertTrue([f for f in gate_module("network").check(folder) if f.path == relative])

    def test_s041_a_source_in_utf8_with_non_ascii_text_passes(self) -> None:
        relative = "app/src/routes/words.ts"
        folder = self.tree({relative: 'export const word = "你好";\n'.encode()})
        self.assertEqual([], [f for f in gate_module("network").check(folder) if f.path == relative])

    MEDIA = (
        ".png .jpg .jpeg .webp .avif .gif .ico .woff .woff2 .ttf .otf .flac .wav .mp3 .ogg .opus"
    ).split()
    NOT_TEXT = b"\x89PNG\r\n\x1a\n\xff\xfe\x00"

    def test_s041_a_picture_a_font_or_a_sound_by_its_name_is_not_read(self) -> None:
        for extension in self.MEDIA + [e.upper() for e in self.MEDIA]:
            with self.subTest(extension=extension):
                relative = f"app/src/lib/assets/picture{extension}"
                folder = self.tree({relative: self.NOT_TEXT})
                failures = [f for f in gate_module("network").check(folder) if f.path == relative]
                self.assertEqual([], failures)

    def test_s041_the_same_bytes_in_a_ts_file_fail_by_name_and_this_holds_already(self) -> None:
        relative = "app/src/lib/assets/picture.ts"
        folder = self.tree({relative: self.NOT_TEXT})
        self.assertTrue([f for f in gate_module("network").check(folder) if f.path == relative])

    def test_s041_the_same_bytes_in_an_svg_fail_by_name(self) -> None:
        for relative in ("app/src/lib/assets/picture.svg", "app/src/lib/assets/picture.SVG"):
            with self.subTest(file=relative):
                folder = self.tree({relative: self.NOT_TEXT})
                failures = [f for f in gate_module("network").check(folder) if f.path == relative]
                self.assertTrue(failures, f"{relative} passed")
                self.assertTrue(all(f.check == "network" for f in failures))


# ---------------------------------------------------------------------------------------
# 42: a result that was made on another tree
# ---------------------------------------------------------------------------------------


class ResultsOfOtherTrees(unittest.TestCase):
    TITLE = "The sweep's trial"
    LIST = "# `F.9` The sweep's trial\n\n1. **A slow thing** holds.\n   - test, slow\n"
    TEST = "import unittest\n\n\nclass T(unittest.TestCase):\n    def test_s001_slow(self) -> None:\n        pass\n"

    def repository(self) -> tuple[Path, str]:
        folder = Path(tempfile.mkdtemp(prefix="results-"))
        self.addCleanup(shutil.rmtree, folder, True)
        run(["git", "init", "-q"], cwd=folder)
        write(folder, "acceptance/F.9/statements.md", self.LIST)
        write(folder, "acceptance/F.9/tool/test_one.py", self.TEST)
        write(folder, "other.txt", "one\n")
        return folder, commit_all(folder, "the unit and its tests")

    def result(self, folder: Path, commit: str) -> None:
        text = json.dumps({"unit": "F.9", "statement": 1, "verdict": "holds", "commit": commit, "numbers": {}})
        write(folder, "tools/gate/results/F.9/s001.json", text + "\n")

    def report(self, folder: Path, commit: str):
        return gate_module("units").check_units(folder, {"F.9": self.TITLE}, {"F.9": None}, {"F.9": commit})

    def mine(self, lines: list) -> list:
        return [line for line in lines if "F.9" in str(line)]

    def test_s042_a_result_made_on_the_tree_that_stands_holds(self) -> None:
        folder, commit = self.repository()
        self.result(folder, commit)
        report = self.report(folder, commit)
        self.assertEqual([], self.mine(report.failures))
        self.assertEqual([], self.mine(report.owed))

    def test_s042_a_result_committed_after_the_tests_still_holds(self) -> None:
        folder, commit = self.repository()
        self.result(folder, commit)
        commit_all(folder, "the results, last")
        report = self.report(folder, commit)
        self.assertEqual([], self.mine(report.failures))
        self.assertEqual([], self.mine(report.owed))

    def test_s042_a_result_whose_commit_differs_from_the_tree_outside_the_results_is_owed(self) -> None:
        folder, commit = self.repository()
        self.result(folder, commit)
        write(folder, "other.txt", "two\n")
        commit_all(folder, "a later change")
        report = self.report(folder, commit)
        self.assertEqual([], self.mine(report.failures), "an owed test fails nothing")
        owed = self.mine(report.owed)
        self.assertEqual(1, len(owed), f"{report.owed}")
        self.assertEqual("owed", owed[0].check)

    def test_s042_a_change_not_yet_committed_makes_the_result_owed_too(self) -> None:
        folder, commit = self.repository()
        self.result(folder, commit)
        write(folder, "other.txt", "changed, not committed\n")
        report = self.report(folder, commit)
        self.assertEqual([], self.mine(report.failures))
        self.assertEqual(1, len(self.mine(report.owed)), f"{report.owed}")

    def test_s042_a_result_that_names_a_commit_the_repository_does_not_know_is_owed(self) -> None:
        folder, commit = self.repository()
        self.result(folder, "1234567890abcdef1234567890abcdef12345678")
        report = self.report(folder, commit)
        self.assertEqual([], self.mine(report.failures))
        self.assertEqual(1, len(self.mine(report.owed)), f"{report.owed}")

    def _copy_ready(self, folder: Path) -> None:
        without_any_tests(folder)
        commit_all(folder, "the copy without this unit's tests")

    def _marker_patch(self, marker: Path) -> str:
        return (
            "def _ran(root):\n"
            f"    open({str(marker)!r}, 'w').write('ran')\n"
            "    return []\n"
            "toolchain.check = _ran\n"
        )

    def test_s042_slow_gives_no_verdict_and_runs_nothing_when_the_tree_has_an_uncommitted_change(self) -> None:
        with Copy() as folder:
            self._copy_ready(folder)
            write(folder, "README.md", (folder / "README.md").read_text() + "\nchanged, not committed\n")
            marker = folder.parent / "ran"
            done = gate_patched(folder, ["--slow"], patches=self._marker_patch(marker))
            self.assertEqual(2, done.returncode, said(done))
            self.assertEqual("", done.stdout.strip())
            self.assertTrue(done.stderr.strip(), "no reason on standard error")
            self.assertFalse(marker.exists(), "the slow part ran something")

    def test_s042_slow_goes_on_when_only_the_results_changed(self) -> None:
        with Copy() as folder:
            self._copy_ready(folder)
            write(folder, "tools/gate/results/00.a/s016.json", (folder / "tools/gate/results/00.a/s016.json").read_text() + "\n")
            marker = folder.parent / "ran"
            done = gate_patched(folder, ["--slow"], patches=self._marker_patch(marker))
            self.assertIn(done.returncode, (0, 1), said(done))
            self.assertTrue(marker.exists(), "nothing was run")


# ---------------------------------------------------------------------------------------
# 43: what the outline asks of the gate and is not built
# ---------------------------------------------------------------------------------------


class OwedByTheGate(unittest.TestCase):
    """Every check that section 6 of the outline names is built, so none is owed. The two that
    were owed, the seams and the English boundary, are each given a fault to find, so that a
    gate that only stopped calling them owed does not pass."""

    def lines(self, folder: Path, *arguments: str) -> tuple[int, list[dict]]:
        done = gate_patched(folder, ["--json", *arguments])
        self.assertIn(done.returncode, (0, 1), said(done))
        return done.returncode, json.loads(done.stdout)

    def test_s043_owed_prints_no_line_for_a_check_of_section_6(self) -> None:
        with Copy() as folder:
            without_any_tests(folder)
            _, lines = self.lines(folder, "--owed")
            owed = [line["message"].lower() for line in lines if line["check"] == "owed"]
            for word in ("section 6", "seam", "english", "everyday"):
                self.assertEqual([], [t for t in owed if word in t], f"a line of the check owed speaks of {word!r}")

    def test_s043_the_check_of_the_seams_runs_and_finds_a_command_that_is_missing(self) -> None:
        # `06.11a` builds the speech service's operation `ping`. The service's table is written
        # into the copy, so that the test holds whether or not that unit has been built.
        service = "speech/src/speech/service.py"
        with Copy() as folder:
            without_any_tests(folder)

            def about(table: str) -> tuple[int, list[dict]]:
                write(folder, service, f"OPERATIONS: dict[str, object] = {table}\n")
                run(["git", "add", "--", service], cwd=folder)
                status, lines = self.lines(folder, "--tests", "06.11a=HEAD")
                return status, [
                    line for line in lines if line["check"] == "seams" and "`06.11a` builds `ping`" in line["message"]
                ]

            _, there = about('{"ping": len}')
            self.assertEqual([], there, "the command is in the code, and the check says it is not")
            status, missing = about("{}")
            self.assertEqual(1, status)
            self.assertEqual(1, len(missing), f"no line of the check seams for the missing command: {missing}")

    def test_s043_the_check_of_the_english_boundary_runs_and_finds_a_column_named_under_app_src(self) -> None:
        relative = "app/src/lib/odd.ts"
        with Copy() as folder:
            without_any_tests(folder)
            _, clean = self.lines(folder)
            self.assertEqual([], [line for line in clean if line["check"] == "english"])
            write(folder, relative, "export const gloss_en = 1;\n")
            run(["git", "add", "--", relative], cwd=folder)
            status, lines = self.lines(folder)
            self.assertEqual(1, status)
            found = [(line["path"], line["line"]) for line in lines if line["check"] == "english"]
            self.assertEqual([(relative, 1)], found)

    def test_s043_without_owed_no_line_of_the_check_owed_is_printed(self) -> None:
        with Copy() as folder:
            without_any_tests(folder)
            _, lines = self.lines(folder)
            self.assertEqual([], [line for line in lines if line["check"] == "owed"])

    def test_s043_the_gates_readme_has_both_checks_and_calls_neither_owed(self) -> None:
        text = " ".join((ROOT / "tools" / "gate" / "README.md").read_text().split())
        for name in ("`seams`", "`english`"):
            self.assertIn(name, text, f"tools/gate/README.md names no check {name}")
        sentences = re.split(r"(?<=[.!?])\s", text)
        called_owed = [s for s in sentences if "owed" in s and re.search(r"seam|english|everyday", s, re.I)]
        self.assertEqual([], called_owed, "tools/gate/README.md still says that a check which is built is owed")


# ---------------------------------------------------------------------------------------
# 44: the build backend as a range
# ---------------------------------------------------------------------------------------


class BuildBackend(unittest.TestCase):
    def test_s044_each_package_requires_uv_build_as_a_range_within_one_minor_series(self) -> None:
        for package in ("pipeline", "speech"):
            with self.subTest(package=package):
                required = toml(ROOT / package / "pyproject.toml")["build-system"]["requires"]
                backend = [r.replace(" ", "") for r in required if r.replace(" ", "").startswith("uv_build")]
                self.assertEqual(["uv_build>=0.11.29,<0.12"], backend)

    def test_s044_the_lock_files_do_not_hold_the_backend(self) -> None:
        for package in ("pipeline", "speech"):
            self.assertNotIn("uv-build", (ROOT / package / "uv.lock").read_text())

    def setup_with(self, reported: str) -> tuple[subprocess.CompletedProcess[str], list[str], dict[str, str], dict[str, str]]:
        real = {name: shutil.which(name) for name in ("uv", "pnpm", "cargo")}
        for name, path in real.items():
            self.assertIsNotNone(path, f"{name} is not on the path")
        folder = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, folder, True)
        log = folder / "calls.log"
        shown = run(["uv", "--version"]).stdout.strip()
        printed = re.sub(r"\d+\.\d+\.\d+", reported, shown, count=1)
        executable(
            folder,
            "uv",
            f'#!/bin/sh\nif [ "$1" = "--version" ]; then echo "{printed}"; exit 0; fi\n'
            f'echo "uv $@" >> "{log}"\nexec "{real["uv"]}" "$@"\n',
        )
        for name in ("pnpm", "cargo"):
            executable(
                folder,
                name,
                f'#!/bin/sh\nif [ "$1" = "--version" ] || [ "$1" = "-V" ]; then exec "{real[name]}" "$@"; fi\n'
                f'echo "{name} $@" >> "{log}"\nexec "{real[name]}" "$@"\n',
            )
        env = dict(os.environ)
        env["PATH"] = f"{folder}{os.pathsep}{env.get('PATH', '')}"

        def digest() -> dict[str, str]:
            return {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in LOCKS}

        before = digest()
        done = run([sys.executable, "tools/setup", "--offline"], env=env)
        calls = log.read_text().splitlines() if log.exists() else []
        return done, calls, before, digest()

    def test_s044_a_uv_of_another_minor_series_above_is_refused_before_anything_runs(self) -> None:
        done, calls, before, after = self.setup_with("0.12.0")
        self.assertNotEqual(0, done.returncode, said(done))
        text = done.stdout + done.stderr
        self.assertIn("0.12.0", text, "the refusal does not name the installed uv")
        self.assertIn("0.11", text, "the refusal does not name the range")
        self.assertEqual([], calls, "something was run before the refusal")
        self.assertEqual(before, after)

    def test_s044_a_uv_below_the_range_is_refused_too(self) -> None:
        done, calls, _, _ = self.setup_with("0.11.28")
        self.assertNotEqual(0, done.returncode, said(done))
        text = done.stdout + done.stderr
        self.assertIn("0.11.28", text)
        self.assertIn("0.11.29", text, "the refusal does not name the range")
        self.assertEqual([], calls, "something was run before the refusal")

    def test_s044_another_release_inside_the_range_goes_on_and_leaves_every_lock_as_it_was(self) -> None:
        done, calls, before, after = self.setup_with("0.11.99")
        self.assertEqual(0, done.returncode, said(done))
        self.assertTrue(calls, "nothing was run")
        self.assertEqual(before, after, "a lock file was changed")


# ---------------------------------------------------------------------------------------
# 45: #lib
# ---------------------------------------------------------------------------------------


class LibImports(unittest.TestCase):
    IMPORT = re.compile(r"""from\s+["']#lib/bindings\.ts["']""")

    def interface_tests(self) -> list[str]:
        found = []
        for name in git_ls("app/src"):
            if name.endswith(".test.ts") and self.IMPORT.search((ROOT / name).read_text()):
                found.append(name)
        return found

    def test_s045_the_package_declares_the_import_and_nothing_else_in_imports(self) -> None:
        self.assertEqual({"#lib/*": "./src/lib/*"}, read_json(ROOT / "app" / "package.json").get("imports"))

    def test_s045_a_test_of_the_interface_under_app_src_imports_a_constant_from_the_bindings(self) -> None:
        self.assertTrue((ROOT / "app" / "src" / "lib" / "bindings.ts").is_file())
        self.assertTrue(self.interface_tests(), "no *.test.ts under app/src/ imports from #lib/bindings.ts")

    def test_s045_that_test_passes_under_vitest(self) -> None:
        tests = self.interface_tests()
        self.assertTrue(tests, "no test imports from #lib/bindings.ts")
        env = environment_without_network()
        env["npm_config_manage_package_manager_versions"] = "false"
        done = run(["pnpm", "--dir", "app", "exec", "vitest", "run", *[t.removeprefix("app/") for t in tests]], env=env)
        self.assertEqual(0, done.returncode, said(done))

    def test_s045_svelte_check_passes_with_it(self) -> None:
        self.assertTrue(self.interface_tests(), "no test imports from #lib/bindings.ts")
        env = environment_without_network()
        env["npm_config_manage_package_manager_versions"] = "false"
        done = run(["pnpm", "--dir", "app", "run", "check"], env=env)
        self.assertEqual(0, done.returncode, said(done))

    def test_s045_the_site_builds_with_it(self) -> None:
        self.assertTrue(self.interface_tests(), "no test imports from #lib/bindings.ts")
        done = build_site()
        self.assertEqual(0, done.returncode, said(done))

    def test_s045_the_top_readme_says_how_a_page_imports_from_the_folder(self) -> None:
        text = " ".join((ROOT / "README.md").read_text().split())
        sentences = re.split(r"(?<=[.!?])\s", text)
        self.assertTrue([s for s in sentences if "#lib/" in s and "app/src/lib" in s], "no sentence of README.md names #lib/ and the folder")


# ---------------------------------------------------------------------------------------
# 47: at a terminal the gate says what it is doing
# ---------------------------------------------------------------------------------------


class SaysWhatItDoes(unittest.TestCase):
    PARTS = (
        ("its own trials", r"trial|self-test|self test"),
        ("the documents", r"document"),
        ("the tools of each language", r"tools?\b"),
        ("the licences", r"licen[cs]e"),
        ("what is kept out of git", r"kept[ -]out"),
        ("the network", r"network"),
    )

    # The unit's folders of tests are found and named, but the command that runs a folder of them
    # is made a command that does nothing, so that no test of `00.b` (which builds Rust) is run.
    NO_TESTS_RUN = "units.command = lambda *arguments: [sys.executable, '-c', 'pass']\n"
    _runs: tuple[subprocess.CompletedProcess[str], subprocess.CompletedProcess[str]] | None = None

    def runs(self) -> tuple[subprocess.CompletedProcess[str], subprocess.CompletedProcess[str]]:
        # One pair of runs serves the three tests. The tests of unit 00.a itself are left out of
        # the copy, those of `00.b` stay, so that a unit is there to be named. The trials are
        # patched out as in the patched gate's other uses: the part is announced all the same.
        if SaysWhatItDoes._runs is None:
            with Copy() as folder:
                without_own_tests(folder)
                environment = without_git_place()
                at_terminal = gate_patched(folder, [], env=environment, patches=self.NO_TESTS_RUN, terminal=True)
                piped = gate_patched(folder, [], env=environment, patches=self.NO_TESTS_RUN)
            SaysWhatItDoes._runs = (at_terminal, piped)
        return SaysWhatItDoes._runs

    def test_s047_at_a_terminal_it_names_each_part_of_its_work_and_each_unit(self) -> None:
        at_terminal, _ = self.runs()
        self.assertIn(at_terminal.returncode, (0, 1), said(at_terminal))
        lines = [line for line in at_terminal.stderr.splitlines() if line.strip()]
        text = "\n".join(lines).lower()
        for part, pattern in self.PARTS:
            self.assertRegex(text, pattern, f"standard error names no part: {part}\n{at_terminal.stderr}")
        self.assertIn("00.b", at_terminal.stderr, "standard error names no unit")

    def test_s047_at_a_terminal_it_ends_with_the_time_it_took_and_its_verdict_in_words(self) -> None:
        at_terminal, _ = self.runs()
        lines = [line for line in at_terminal.stderr.splitlines() if line.strip()]
        self.assertTrue(lines, "nothing was written to the terminal")
        last = lines[-1].lower()
        self.assertRegex(last, r"\d", f"the last line holds no time: {last!r}")
        self.assertRegex(last, r"second|minute|\d\s*s\b|\d\s*m\b|\d:\d\d", f"the last line holds no unit of time: {last!r}")
        words = r"pass|hold" if at_terminal.returncode == 0 else r"fail"
        self.assertRegex(last, words, f"the last line gives no verdict in words: {last!r}")

    def test_s047_without_a_terminal_standard_error_is_empty_and_standard_output_is_the_same(self) -> None:
        at_terminal, piped = self.runs()
        self.assertIn(piped.returncode, (0, 1), said(piped))
        self.assertEqual("", piped.stderr, "the gate wrote to a standard error that is no terminal")
        self.assertNotEqual("", at_terminal.stderr, "nothing was written to the terminal")
        self.assertEqual(piped.returncode, at_terminal.returncode)
        self.assertEqual(piped.stdout, at_terminal.stdout, "standard output differs with a terminal")
        self.assertNotIn("\x1b", at_terminal.stdout)


if __name__ == "__main__":
    unittest.main()
