"""Unit 00.b, `bindings.ts`: statements 1 to 8 (its constants), 20, 22, 24 and 27, tried on
the file's text. The tables of file 00 are read from the document by `doctables.py`."""

from __future__ import annotations

import os
import subprocess
import unittest

import bindings_ts as ts
import doctables

CONTEXTS = ["loop", "review", "cold", "diagnosis", "free", "reading", "practice"]
CAPTURE_KINDS = ["strokes", "audio"]
DEVICES = ["trackpad", "mouse", "keys"]
PROFILE_KINDS = ["learner", "guest", "simulated"]
PACES = ["careful", "natural", "single"]

NUMBER = "number"
OR_NULL = "|null"


def doc() -> dict:
    return doctables.read()


SAMPLE = """\
/**
 * A skill; one of seven, say: it's one, or "two".
 */
export type Skill =
/**
 * Hear it, then read; or not, */
"listen" | // after a name; and, a comma
"read" | /* block; with, both */ "read_aloud";

/** A count of events; and their time, in ms. */
export type CountMs = {
/** The count; of, things. */
count: number; // after it, a ; and a ,
ms: number, /* b; c, */ other: string | null };

export const maxTries = 3 as const; // note; here, too
/* a block before */ export const mediaAsset = "media://localhost/asset/" as const;
export const names = [
// first, then; second
"a", "b"] as const;
"""


def the_reader_can_tell(test: unittest.TestCase) -> None:
    """The reader of `bindings.ts` is tried on text that carries comments, as specta writes them."""
    test.assertEqual(["listen", "read", "read_aloud"], ts.union("Skill", SAMPLE))
    test.assertEqual({"count": "number", "ms": "number", "other": "string|null"}, ts.fields("CountMs", SAMPLE))
    test.assertEqual(3, ts.constant("maxTries", SAMPLE))
    test.assertEqual("media://localhost/asset/", ts.constant("mediaAsset", SAMPLE))
    test.assertEqual(["a", "b"], ts.constant("names", SAMPLE))
    # A name that is not there is a failure, and so is a union of anything but names.
    with test.assertRaises(AssertionError):
        ts.union("Missing", SAMPLE)
    with test.assertRaises(AssertionError):
        ts.union("CountMs", SAMPLE)


class Constants(unittest.TestCase):
    def test_s001_the_kinds_of_node_are_the_seven_of_section_2_1(self) -> None:
        self.assertEqual(doc()["node_kinds"], ts.constant("nodeKinds"))

    def test_s002_the_edges_are_the_twelve_of_section_3(self) -> None:
        edges = ts.constant("edges")
        self.assertEqual(
            [{"edge": e["edge"], "from": e["from"], "to": e["to"]} for e in doc()["edges"]],
            edges,
        )
        self.assertEqual(12, len(edges))
        for edge in edges:
            self.assertEqual({"edge", "from", "to"}, set(edge))

    def test_s003_a_node_needs_what_it_reaches_through_six_edges(self) -> None:
        self.assertEqual(doc()["needs"], ts.constant("needs"))
        self.assertEqual(
            ["built_from", "spelled_with", "said_with", "uses", "made_of", "form_of"],
            ts.constant("needs"),
        )
        self.assertEqual(doc()["containment"], ts.constant("containment"))
        self.assertEqual(["built_from", "spelled_with", "said_with"], ts.constant("containment"))

    def test_s004_the_skills_are_the_seven_of_section_4(self) -> None:
        self.assertEqual(doc()["skills"], ts.constant("skills"))

    def test_s005_the_three_families_are_reading_writing_and_oral(self) -> None:
        families = ts.constant("families")
        self.assertEqual(
            [{"family": f["family"], "skills": f["skills"]} for f in doc()["families"]],
            families,
        )
        self.assertEqual(["reading", "writing", "oral"], [f["family"] for f in families])
        for family in families:
            self.assertNotIn("spell", family["skills"])

    def test_s006_the_most_that_a_kind_of_node_can_track(self) -> None:
        listed = ts.constant("skillsOfKind")
        self.assertEqual(
            [{"kind": e["kind"], "skills": e["skills"]} for e in doc()["skills_of_kind"]],
            listed,
        )
        self.assertEqual(doc()["node_kinds"], [e["kind"] for e in listed])
        by_kind = {e["kind"]: e["skills"] for e in listed}
        self.assertEqual(["listen", "read", "read_aloud", "speak", "write"], by_kind["word"])
        self.assertEqual([], by_kind["concept"])
        self.assertEqual([], by_kind["domain"])

    def test_s007_an_attempts_context_is_one_of_seven(self) -> None:
        self.assertEqual(CONTEXTS, ts.constant("contexts"))
        self.assertEqual(CAPTURE_KINDS, ts.constant("captureKinds"))
        self.assertEqual(DEVICES, ts.constant("devices"))
        self.assertEqual(PROFILE_KINDS, ts.constant("profileKinds"))
        self.assertEqual(PACES, ts.constant("paces"))

    def test_s008_a_question_allows_three_tries(self) -> None:
        value = ts.constant("maxTries")
        self.assertEqual(3, value)
        self.assertIs(int, type(value))


class Types(unittest.TestCase):
    def test_s020_the_signals_of_an_attempt_are_the_twelve_of_section_5_6(self) -> None:
        names = doc()["signals"]
        self.assertEqual(12, len(names))
        signals = ts.fields("Signals")
        self.assertEqual(sorted(names), sorted(signals))
        for name in names:
            kind = signals[name]
            self.assertTrue(kind.endswith(OR_NULL), f"{name} may be null: {kind}")
            if name in ("pauses", "interruptions"):
                self.assertIn(kind, (f"CountMs{OR_NULL}", f"{{count:number;ms:number}}{OR_NULL}"), name)
            elif name == "device":
                self.assertIn(kind, (f"Device{OR_NULL}",), name)
            else:
                self.assertEqual(f"{NUMBER}{OR_NULL}", kind, name)
        self.assertEqual({"count": NUMBER, "ms": NUMBER}, ts.fields("CountMs"))
        self.assertEqual({"thinking_ms": NUMBER, "working_ms": NUMBER}, ts.fields("PartSignals"))

    def test_s022_an_error_that_crosses_a_boundary_has_a_code_a_message_and_a_detail(self) -> None:
        error = ts.fields("BoundaryError")
        self.assertEqual(["code", "detail", "message"], sorted(error))
        self.assertEqual("string", error["code"])
        self.assertEqual("string", error["message"])
        self.assertNotEqual("", error["detail"])

    def test_s024_media_is_asked_for_by_an_address_of_the_programs_own(self) -> None:
        self.assertEqual("media://localhost/asset/", ts.constant("mediaAsset"))
        self.assertEqual("media://localhost/capture/", ts.constant("mediaCapture"))

    def test_s027_bindings_ts_carries_the_names(self) -> None:
        the_reader_can_tell(self)  # the reader below is tried on comments before it is trusted with the file
        d = doc()
        unions = {
            "NodeKind": d["node_kinds"],
            "EdgeKind": [e["edge"] for e in d["edges"]],
            "Skill": d["skills"],
            "Family": [f["family"] for f in d["families"]],
            "Context": CONTEXTS,
            "CaptureKind": CAPTURE_KINDS,
            "Device": DEVICES,
            "ProfileKind": PROFILE_KINDS,
            "Pace": PACES,
        }
        for name, expected in unions.items():
            with self.subTest(type=name):
                found = ts.union(name)
                self.assertEqual(len(found), len(set(found)), f"{name} names one value twice")
                self.assertEqual(sorted(expected), sorted(found), name)
        lists = ["nodeKinds", "skills", "contexts", "captureKinds", "devices", "profileKinds", "paces", "needs", "containment"]
        for name in lists:
            with self.subTest(constant=name):
                value = ts.constant(name)
                self.assertIsInstance(value, list)
                self.assertTrue(value and all(isinstance(item, str) for item in value), name)
        for edge in ts.constant("edges"):
            self.assertEqual({"edge", "from", "to"}, set(edge))
            self.assertIsInstance(edge["from"], list)
            self.assertIsInstance(edge["to"], list)
        for family in ts.constant("families"):
            self.assertEqual({"family", "skills"}, set(family))
        for entry in ts.constant("skillsOfKind"):
            self.assertEqual({"kind", "skills"}, set(entry))
        self.assertEqual(3, ts.constant("maxTries"))
        # The generated file is what the Rust code generates.
        done = subprocess.run(
            ["cargo", "run", "--locked", "--offline", "--package", "chineasier", "--bin", "bindings", "--", "--check"],
            cwd=ts.ROOT,
            env=dict(os.environ) | {"CARGO_NET_OFFLINE": "true", "CARGO_TERM_COLOR": "never"},
            capture_output=True,
            text=True,
            timeout=30 * 60,
            check=False,
        )
        self.assertEqual(0, done.returncode, f"bindings --check:\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}")

