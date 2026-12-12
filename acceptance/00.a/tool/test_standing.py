"""Statements 28 to 35 of unit 00.a: the gate's standing rules."""

from __future__ import annotations

import json
import os
import unittest
from collections.abc import Callable

from scaffold import (
    Copy,
    ROOT,
    environment_without_network,
    gate_module,
    run,
    said,
    write,
)

ALLOWED = frozenset({"MIT", "Apache-2.0", "Apache-2.0 WITH LLVM-exception", "ISC", "BSD-3-Clause"})


def line_text(failure: object) -> str:
    return str(failure)


class Licences(unittest.TestCase):
    def allows(self, expression: str, allowed: frozenset[str] = ALLOWED) -> bool:
        return gate_module("licences").allows(expression, allowed)

    def test_s028_one_licence_is_allowed_when_it_is_on_the_list(self) -> None:
        self.assertTrue(self.allows("MIT"))
        self.assertTrue(self.allows("Apache-2.0"))
        self.assertFalse(self.allows("GPL-3.0-only"))
        self.assertFalse(self.allows("MIT-0"), "a licence is on the list by its whole name")

    def test_s028_with_or_when_one_side_is_allowed(self) -> None:
        self.assertTrue(self.allows("MIT OR GPL-3.0-only"))
        self.assertTrue(self.allows("GPL-3.0-only OR MIT"))
        self.assertTrue(self.allows("MIT OR Apache-2.0"))
        self.assertFalse(self.allows("GPL-3.0-only OR LGPL-2.1-only"))

    def test_s028_with_and_when_both_are_allowed(self) -> None:
        self.assertTrue(self.allows("MIT AND ISC"))
        self.assertFalse(self.allows("MIT AND GPL-3.0-only"))
        self.assertFalse(self.allows("GPL-3.0-only AND MIT"))
        self.assertFalse(self.allows("GPL-3.0-only AND LGPL-2.1-only"))

    def test_s028_a_licence_with_an_exception_only_when_the_list_has_it_whole(self) -> None:
        self.assertTrue(self.allows("Apache-2.0 WITH LLVM-exception"))
        only = frozenset({"Apache-2.0", "MIT"})
        self.assertFalse(self.allows("Apache-2.0 WITH LLVM-exception", only))
        self.assertFalse(self.allows("MIT WITH Classpath-exception-2.0"))
        self.assertFalse(self.allows("ISC WITH LLVM-exception"))
        self.assertTrue(self.allows("GPL-3.0-only OR Apache-2.0 WITH LLVM-exception"))

    def test_s028_brackets_group(self) -> None:
        self.assertTrue(self.allows("(MIT OR GPL-3.0-only) AND ISC"))
        self.assertFalse(self.allows("(GPL-3.0-only OR LGPL-2.1-only) AND MIT"))
        self.assertFalse(self.allows("GPL-3.0-only AND (MIT OR ISC)"))
        self.assertTrue(self.allows("MIT AND (GPL-3.0-only OR ISC)"))
        self.assertTrue(self.allows("(MIT AND ISC) OR GPL-3.0-only"))
        self.assertFalse(self.allows("(MIT OR ISC) AND (GPL-3.0-only OR LGPL-2.1-only)"))
        self.assertTrue(self.allows("((MIT))"))

    def packages(self) -> list:
        module = gate_module("licences")
        return [
            module.Package("cargo", "fine-crate", "1.0.0", "MIT"),
            module.Package("cargo", "badcrate", "2.1.0", "GPL-3.0-only"),
            module.Package("app", "silent", "0.1.0", None),
            module.Package("pipeline", "dual-pkg", "3.0.0", "MIT OR GPL-3.0-only"),
        ]

    def test_s029_a_licence_that_is_not_allowed_fails_and_the_line_says_where_what_and_which(self) -> None:
        failures = gate_module("licences").check_packages(self.packages(), ALLOWED, [])
        self.assertTrue(all(f.check == "licences" for f in failures))
        bad = [line_text(f) for f in failures if "badcrate" in line_text(f)]
        self.assertEqual(1, len(bad), f"{failures}")
        for word in ("cargo", "badcrate", "GPL-3.0-only"):
            self.assertIn(word, bad[0])
        self.assertFalse([f for f in failures if "fine-crate" in line_text(f)])
        self.assertFalse([f for f in failures if "dual-pkg" in line_text(f)])

    def test_s029_a_dependency_that_states_no_licence_fails_too(self) -> None:
        failures = gate_module("licences").check_packages(self.packages(), ALLOWED, [])
        silent = [line_text(f) for f in failures if "silent" in line_text(f)]
        self.assertEqual(1, len(silent), f"{failures}")
        self.assertIn("app", silent[0])
        self.assertEqual(2, len(failures), "exactly the two faulty packages should fail")

    def test_s029_an_exception_that_names_the_package_lets_it_pass(self) -> None:
        module = gate_module("licences")
        excepted = [
            module.Excepted("cargo", "badcrate", "GPL-3.0-only", "a reason that a person read"),
            module.Excepted("app", "silent", "CC-BY-4.0", "data used while building"),
        ]
        self.assertEqual([], module.check_packages(self.packages(), ALLOWED, excepted))

    def test_s029_an_exception_that_no_dependency_needs_fails(self) -> None:
        module = gate_module("licences")
        ghost = module.Excepted("cargo", "ghost", "GPL-3.0-only", "nothing needs it")
        failures = module.check_packages([module.Package("cargo", "fine-crate", "1.0.0", "MIT")], ALLOWED, [ghost])
        self.assertEqual(1, len(failures))
        self.assertEqual("licences", failures[0].check)
        self.assertIn("ghost", line_text(failures[0]))

    def test_s029_an_exception_of_another_place_does_not_let_the_package_pass(self) -> None:
        module = gate_module("licences")
        wrong = module.Excepted("app", "badcrate", "GPL-3.0-only", "wrong place")
        failures = module.check_packages(self.packages(), ALLOWED, [wrong])
        texts = [line_text(f) for f in failures]
        self.assertTrue(any("badcrate" in text and "cargo" in text for text in texts), "badcrate passed")
        self.assertEqual(3, len(failures), "badcrate, silent and the exception that is not needed should fail")

    def test_s030_the_dependencies_are_read_where_they_are_locked_and_installed(self) -> None:
        saved = {key: os.environ.get(key) for key in environment_without_network()}
        os.environ.update(environment_without_network())
        try:
            found = gate_module("licences").packages(ROOT)
        finally:
            for key, value in saved.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value
        places = {package.where for package in found}
        self.assertEqual({"cargo", "app", "pipeline", "speech"}, places)
        names = {(package.where, package.name) for package in found}
        for pair in (("cargo", "tauri"), ("app", "svelte"), ("pipeline", "pytest"), ("speech", "pytest")):
            self.assertIn(pair, names)
        for package in found:
            self.assertTrue(package.name and package.version, package)


class KeptOut(unittest.TestCase):
    def test_s031_a_file_under_data_that_git_tracks_fails_the_gate(self) -> None:
        module = gate_module("kept_out")
        failures = module.check_tracked(["README.md", "data/words.csv", "crates/graph/src/lib.rs", "data/sub/x.bin"])
        self.assertEqual(2, len(failures))
        self.assertTrue(all(f.check == "kept out" for f in failures))
        texts = [line_text(f) for f in failures]
        self.assertTrue(any("data/words.csv" in text for text in texts))
        self.assertTrue(any("data/sub/x.bin" in text for text in texts))
        self.assertEqual([], module.check_tracked(["README.md", "database/x.py", "app/src/data.ts", "metadata/x"]))
        self.assertEqual([], module.check_tracked([]))

    def test_s031_the_check_reads_what_git_tracks(self) -> None:
        module = gate_module("kept_out")
        with Copy() as folder:
            self.assertEqual([], module.check(folder))
            write(folder, "data/words.csv", "a,b\n")
            self.assertEqual([], module.check(folder), "a file that git does not track is not a fault")
            done = run(["git", "add", "-f", "data/words.csv"], cwd=folder)
            self.assertEqual(0, done.returncode, said(done))
            failures = module.check(folder)
            self.assertEqual(1, len(failures), failures)
            self.assertEqual("kept out", failures[0].check)
            self.assertIn("data/words.csv", line_text(failures[0]))


class Network(unittest.TestCase):
    def test_s032_a_policy_that_names_a_host_fails(self) -> None:
        module = gate_module("network")
        for policy in (
            "default-src 'self'; connect-src https://example.com",
            "default-src 'self' cdn.example.org",
            "default-src 'self'; img-src 'self' data: https://images.example.net:8443/x",
            "default-src 'self'; connect-src http://localhost.example.com",
            "default-src 'self'; connect-src http://notlocalhost",
            "default-src 'self'; script-src wss://sub.domain.example.com",
        ):
            with self.subTest(policy=policy):
                failures = module.check_policy("src-tauri/tauri.conf.json", policy)
                self.assertTrue(failures)
                self.assertTrue(all(f.check == "network" for f in failures))
                self.assertTrue(all(f.path == "src-tauri/tauri.conf.json" for f in failures))

    def test_s032_a_policy_with_no_host_but_localhost_passes(self) -> None:
        module = gate_module("network")
        for policy in (
            "default-src 'self'",
            "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'",
            "default-src 'self'; connect-src ipc: http://ipc.localhost http://localhost:1420 ws://localhost:1420",
            "default-src 'self'; connect-src http://asset.localhost",
        ):
            with self.subTest(policy=policy):
                self.assertEqual([], module.check_policy("src-tauri/tauri.conf.json", policy))

    def test_s032_the_check_reads_the_programs_own_policy(self) -> None:
        module = gate_module("network")
        with Copy() as folder:
            path = folder / "src-tauri" / "tauri.conf.json"
            config = json.loads(path.read_text())
            config["app"]["security"]["csp"] = "default-src 'self'; connect-src https://example.com"
            path.write_text(json.dumps(config, indent=2))
            failures = [f for f in module.check(folder) if "tauri.conf.json" in f.path]
            self.assertTrue(failures, "the policy that names a host was not found")
            self.assertTrue(all(f.check == "network" for f in failures))

    def test_s033_a_crate_that_speaks_to_the_network_fails_unless_excepted(self) -> None:
        module = gate_module("network")
        failures = module.check_crates(["serde", "reqwest", "uuid"], {})
        self.assertEqual(1, len(failures))
        self.assertEqual("network", failures[0].check)
        self.assertIn("reqwest", line_text(failures[0]))
        self.assertEqual([], module.check_crates(["serde", "uuid", "anyhow"], {}))
        self.assertEqual([], module.check_crates(["serde", "reqwest"], {"reqwest": "used to fetch nothing at run time"}))

    def test_s033_an_exception_that_no_dependency_needs_fails(self) -> None:
        module = gate_module("network")
        failures = module.check_crates(["serde", "uuid"], {"reqwest": "no longer required"})
        self.assertEqual(1, len(failures))
        self.assertEqual("network", failures[0].check)
        self.assertIn("reqwest", line_text(failures[0]))

    def test_s033_an_exception_without_a_reason_is_none(self) -> None:
        module = gate_module("network")
        self.assertTrue(module.check_crates(["serde", "reqwest"], {"reqwest": ""}))

    NETWORK_IMPORTS = (
        "import requests\n",
        "import httpx\n",
        "import urllib.request\n",
        "from urllib.request import urlopen\n",
        "from urllib import request\n",
        "import http.client\n",
        "from http.client import HTTPSConnection\n",
        "import aiohttp\n",
    )

    def test_s034_a_module_that_imports_a_module_of_the_network_fails(self) -> None:
        module = gate_module("network")
        for line in self.NETWORK_IMPORTS:
            with self.subTest(line=line):
                failures = module.check_python("speech/src/speech/x.py", "import os\n\n" + line + "\nprint(1)\n")
                self.assertTrue(failures)
                self.assertTrue(all(f.check == "network" for f in failures))
                self.assertTrue(all(f.path == "speech/src/speech/x.py" for f in failures))
                self.assertEqual(3, failures[0].line)

    def test_s034_an_import_inside_a_function_counts_and_a_comment_does_not(self) -> None:
        module = gate_module("network")
        self.assertTrue(module.check_python("pipeline/src/pipeline/x.py", "def f():\n    import requests\n"))
        self.assertEqual([], module.check_python("pipeline/src/pipeline/x.py", "# import requests\nx = 'import httpx'\n"))
        self.assertEqual(
            [], module.check_python("pipeline/src/pipeline/x.py", "import json\nimport os\nfrom pathlib import Path\n")
        )

    def test_s034_only_the_listed_file_may_import_the_network(self) -> None:
        module = gate_module("network")
        text = "import urllib.request\n"
        self.assertEqual([], module.check_python("pipeline/src/pipeline/fetch.py", text))
        self.assertTrue(module.check_python("pipeline/src/pipeline/other.py", text))
        self.assertTrue(module.check_python("speech/src/speech/fetch.py", text))
        self.assertTrue(module.check_python("pipeline/src/pipeline/sub/fetch.py", text))

    def test_s034_the_check_reads_both_packages_and_spares_fetch(self) -> None:
        module = gate_module("network")
        with Copy() as folder:
            write(folder, "pipeline/src/pipeline/planted.py", "import requests\n")
            write(folder, "speech/src/speech/planted.py", "import httpx\n")
            write(folder, "pipeline/src/pipeline/fetch.py", "import urllib.request\n")
            paths = {f.path for f in module.check(folder) if f.check == "network"}
            self.assertIn("pipeline/src/pipeline/planted.py", paths)
            self.assertIn("speech/src/speech/planted.py", paths)
            self.assertNotIn("pipeline/src/pipeline/fetch.py", paths)

    def test_s035_the_address_of_a_host_other_than_localhost_fails(self) -> None:
        module = gate_module("network")
        for text in (
            "const url = 'https://example.com/api';\n",
            'let u = "wss://stream.example.org/x";',
            'let u = "http://192.168.1.5:8080/x";',
            'fn main() { let _ = "https://api.github.com/repos"; }\n',
        ):
            with self.subTest(text=text):
                failures = module.check_addresses("app/src/lib/x.ts", text)
                self.assertTrue(failures)
                self.assertTrue(all(f.check == "network" for f in failures))
                self.assertTrue(all(f.path == "app/src/lib/x.ts" for f in failures))

    def test_s035_localhost_and_no_address_pass(self) -> None:
        module = gate_module("network")
        for text in (
            "const dev = 'http://localhost:1420';\n",
            "const ws = 'ws://localhost:1420/socket';\n",
            "export const answer = 42;\n",
            "fn main() { println!(\"no address, only text\"); }\n",
        ):
            with self.subTest(text=text):
                self.assertEqual([], module.check_addresses("src-tauri/src/main.rs", text))

    def test_s035_it_reads_app_src_src_tauri_src_and_crates_and_no_other_place(self) -> None:
        module = gate_module("network")
        address = "pub const URL: &str = \"https://example.com/x\";\n"
        inside = [
            "app/src/lib/planted.ts",
            "src-tauri/src/planted.rs",
            "crates/graph/src/planted.rs",
        ]
        outside = ["app/outside.ts", "docs/planted.md", "pipeline/src/pipeline/planted.py"]
        with Copy() as folder:
            for path in inside + outside:
                write(folder, path, address)
            paths = {f.path for f in module.check(folder) if f.check == "network"}
            for path in inside:
                self.assertIn(path, paths)
            for path in outside:
                self.assertNotIn(path, paths)
