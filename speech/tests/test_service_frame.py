"""The package's own tests of the service's frame: cases beside the acceptance tests of
unit 06.11a, which the builder thought of and those tests do not hold."""

import json
import subprocess
import sys
from typing import Any

# The service with operations that misbehave.
SCRIPT = """\
import os, sys
from speech import service

def prints(request):
    print("printed by Python")
    os.write(1, b"written to the descriptor\\n")
    return {}

service.OPERATIONS["prints"] = prints
service.OPERATIONS["no_json"] = lambda request: {"score": float("nan")}
service.OPERATIONS["no_type"] = lambda request: {"value": object()}
sys.exit(service.main(["speech"]))
"""


def served(*lines: bytes) -> tuple[list[Any], str]:
    """The answers to the lines, after the first line, and what was logged."""
    done = subprocess.run(
        [sys.executable, "-c", SCRIPT],
        input=b"".join(line + b"\n" for line in lines),
        capture_output=True,
        timeout=30,
        check=True,
    )
    first, *answers = [json.loads(line) for line in done.stdout.splitlines()]
    assert first["ready"] is True
    return answers, done.stderr.decode()


def request(op: str) -> bytes:
    return json.dumps({"id": op, "op": op}).encode()


def test_what_an_operation_prints_is_logged_and_is_no_message() -> None:
    answers, logged = served(request("prints"))
    assert answers == [{"id": "prints", "ok": True}]
    assert "printed by Python" in logged
    assert "written to the descriptor" in logged


def test_an_answer_that_json_cannot_hold_is_the_operations_failure() -> None:
    answers, _ = served(request("no_json"), request("no_type"), request("ping"))
    assert [a["ok"] for a in answers] == [False, False, True]
    assert [a["error"]["code"] for a in answers[:2]] == ["speech.internal"] * 2


def test_a_line_that_cannot_be_decoded_is_no_request() -> None:
    not_utf8 = b'{"id": "\xff", "op": "ping"}'
    too_deep = b"[" * 100_000
    answers, _ = served(not_utf8, too_deep, request("ping"))
    assert [a["id"] for a in answers] == [None, None, "ping"]
    assert [a["error"]["code"] for a in answers[:2]] == ["speech.bad_request"] * 2
