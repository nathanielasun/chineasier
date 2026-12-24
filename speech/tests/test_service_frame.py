"""The package's own tests of the service's frame: cases beside the acceptance tests of
unit 06.11a, which the builder thought of and those tests do not hold."""

import json
import os
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any

import pytest

# The service with operations that misbehave.
SCRIPT = """\
import atexit, ctypes, errno, os, sys, time
from speech import service

def prints(request):
    print("printed by Python")
    os.write(1, b"written to the descriptor\\n")
    return {}

def native(request):
    # As native code of a library writes: past Python, which sees no failure of it.
    written = ctypes.CDLL(None, use_errno=True).write(2, b"native\\n", 7)
    return {"written": written}

def held(request):
    # As native code that holds Python's lock while it writes, more than a pipe holds.
    written = ctypes.PyDLL(None).write(2, b"z" * 300_000, 300_000)
    return {"written": written}

def in_flight(request):
    # Waits for the test to close the reader of standard error, during the request.
    print("waiting", flush=True)
    while not os.path.exists(sys.argv[1]):
        time.sleep(0.01)
    print("dropped")
    libc = ctypes.CDLL(None, use_errno=True)
    if (libc.write(2, b"native\\n", 7), ctypes.get_errno()) != (-1, errno.EPIPE):
        raise RuntimeError("native code did not get an error")
    os.write(2, b"straight to the descriptor\\n")
    return {}

def at_exit(request):
    def last():
        print("printed at exit", end="")
        os.write(2, b"written at exit\\n")
    atexit.register(last)
    return {}

def much(request):
    os.write(1, b"x" * 1_000_000 + b"the end of much\\n")
    print("y" * 1_000_000 + "the end of print")
    return {}

def raises(request):
    raise RuntimeError("raised")

service.OPERATIONS["held"] = held
service.OPERATIONS["in_flight"] = in_flight
service.OPERATIONS["at_exit"] = at_exit
service.OPERATIONS["prints"] = prints
service.OPERATIONS["native"] = native
service.OPERATIONS["much"] = much
service.OPERATIONS["raises"] = raises
service.OPERATIONS["sys_exit"] = lambda request: sys.exit("left")
service.OPERATIONS["exit"] = lambda request: exit(3)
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


@pytest.mark.parametrize("during", [False, True], ids=["between", "during"])
def test_the_reader_of_the_log_may_go_away_in_the_middle_of_a_run(
    tmp_path: Path, during: bool
) -> None:
    closed = tmp_path / "closed"
    with subprocess.Popen(
        [sys.executable, "-c", SCRIPT, str(closed)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as service:
        assert service.stdin and service.stdout and service.stderr
        watchdog = threading.Timer(30, service.kill)
        watchdog.start()
        try:

            def send(op: str) -> None:
                assert service.stdin
                service.stdin.write(request(op) + b"\n")
                service.stdin.flush()

            def answer() -> Any:
                assert service.stdout
                return json.loads(service.stdout.readline())

            def ask(op: str) -> Any:
                send(op)
                return answer()

            assert answer()["ready"] is True
            assert ask("prints")["ok"] is True
            assert service.stderr.readline() == b"printed by Python\n"
            assert service.stderr.readline() == b"written to the descriptor\n"
            if during:
                send("in_flight")
                assert service.stderr.readline() == b"waiting\n"
                service.stderr.close()
                closed.touch()
                # The request in flight may be refused, and it alone.
                refused = answer()["error"]
                assert refused["code"] == "speech.internal"
                assert "Broken pipe" in refused["message"]
            else:
                service.stderr.close()
            for op in ["prints", "much", "native", "held", "ping", "at_exit"]:
                assert ask(op)["ok"] is True, op
            assert ask("raises")["error"]["code"] == "speech.internal"
            service.stdin.close()
            assert service.stdout.read() == b""
            assert service.wait() == 0
        finally:
            watchdog.cancel()


def test_native_code_that_holds_the_lock_may_write_much_to_the_log() -> None:
    answers, logged = served(request("held"), request("ping"))
    assert answers[0] == {"id": "held", "ok": True, "written": 300_000}
    assert answers[1]["ok"] is True
    assert "z" * 300_000 in logged


def test_the_log_takes_what_is_written_up_to_the_very_end() -> None:
    _, logged = served(request("much"), request("at_exit"))
    assert "the end of much" in logged
    assert "the end of print" in logged
    assert logged.endswith("printed at exitwritten at exit\n")


@pytest.mark.parametrize("to", ["a file", "/dev/null"])
def test_standard_error_may_be_what_has_no_reader(tmp_path: Path, to: str) -> None:
    log = tmp_path / "log" if to == "a file" else Path(to)
    with log.open("wb") as standard_error:
        done = subprocess.run(
            [sys.executable, "-c", SCRIPT],
            input=(request("prints") + b"\n") * 2,
            stdout=subprocess.PIPE,
            stderr=standard_error,
            timeout=30,
            check=True,
        )
    answers = [json.loads(line) for line in done.stdout.splitlines()[1:]]
    assert [a["ok"] for a in answers] == [True, True]
    if to == "a file":
        assert log.read_bytes().count(b"written to the descriptor\n") == 2


def test_started_wrongly_with_nobody_reading_its_log_it_ends_with_status_2() -> None:
    reading, writing = os.pipe()
    os.close(reading)
    try:
        done = subprocess.run(
            [sys.executable, "-m", "speech"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=writing,
            timeout=30,
            check=False,
        )
    finally:
        os.close(writing)
    assert (done.returncode, done.stdout) == (2, b"")


def test_an_operation_that_exits_is_the_operations_failure() -> None:
    # `exit` also closes `sys.stdin`, and the requests are still read after it.
    answers, _ = served(request("sys_exit"), request("exit"), request("ping"))
    assert [a["ok"] for a in answers] == [False, False, True]
    errors = [(a["error"]["code"], a["error"]["message"]) for a in answers[:2]]
    assert errors == [("speech.internal", "left"), ("speech.internal", "3")]


# Starts the service on the pipes it was given itself, and waits to be killed.
PARENT = """\
import subprocess, sys, time
subprocess.Popen([sys.executable, "-m", "speech", "speech"])
time.sleep(3600)
"""


def test_it_says_on_its_log_that_it_ends_because_its_parent_is_gone() -> None:
    with subprocess.Popen(
        [sys.executable, "-c", PARENT],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ) as parent:
        assert parent.stdout and parent.stderr
        # A service that stays is ended by the end of its input.
        watchdog = threading.Timer(30, parent.kill)
        watchdog.start()
        try:
            assert json.loads(parent.stdout.readline())["ready"] is True
            parent.kill()
            # The end of the stream is the end of the service, which holds it last.
            logged = parent.stderr.read().decode()
        finally:
            watchdog.cancel()
    assert logged == (
        "speech: the process that started the service is gone, so it ends\n"
    )
