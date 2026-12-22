"""Unit 06.11a: the speech service, started as a child process and spoken to over its pipes.

`shutdown_ms`, `start_timeout_ms` and `service_mem_max` are read from the table of file 06
section 4.15, and no copy of them is held here. `start_timeout_ms` serves only as the limit
of each wait, so that a service that never answers fails a test and does not hang the gate.

Every process a test starts leads a process group of its own. The group holds whatever that
process started, `uv run`'s Python among them, so that "the service has ended" can be asked
of the group, and so that a test ends all it started whatever its outcome.
"""

from __future__ import annotations

import contextlib
import json
import os
import queue
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from speech import contracts

ROOT = Path(__file__).resolve().parents[3]
PROJECT = ROOT / "speech"
DOCUMENT = ROOT / "docs" / "architecture" / "06-pronunciation-scoring.md"


# --- The settings, from the table of section 4.15 --------------------------------------------


def setting(name: str) -> str:
    """The starting value of a setting, as the table writes it. A row may name several
    settings, and then gives their values in the same order."""
    text = DOCUMENT.read_text(encoding="utf-8")
    table = text.split("### 4.15 ", 1)[1].split("\n### ", 1)[0]
    for line in table.split("\n"):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        names = re.findall(r"`(\w+)`", cells[0])
        if name in names:
            return cells[1].split(", ")[names.index(name)]
    raise AssertionError(f"section 4.15 has no setting {name}")


def seconds(name: str) -> float:
    found = re.fullmatch(r"([\d,]+) ms", setting(name))
    assert found, f"{name} is not a time in milliseconds"
    return int(found.group(1).replace(",", "")) / 1000


def memory_limit_mb() -> int:
    """`service_mem_max` in megabytes. Where the text leaves open whether a gigabyte is
    1,000 or 1,024 of them, the smaller is taken."""
    found = re.fullmatch(r"(\d+) GB", setting("service_mem_max"))
    assert found, "service_mem_max is not a size in GB"
    return int(found.group(1)) * 1000


SHUTDOWN = seconds("shutdown_ms")
LIMIT = seconds("start_timeout_ms")


# --- A child process and its pipes -----------------------------------------------------------


def environment() -> dict[str, str]:
    """This test's environment, without what would make Python unbuffered or name another
    environment than the project's: a service that does not write each message whole and at
    once must fail here (the brief's point 2)."""
    found = dict(os.environ)
    found.pop("PYTHONUNBUFFERED", None)
    found.pop("VIRTUAL_ENV", None)
    return found


def offline() -> dict[str, str]:
    """An environment in which no network can be reached, as far as variables can say so.

    As `tools/gate/toolchain.py` does for a tool, uv is told to use no network and to fetch
    no Python. Every proxy is also set to a port where nothing listens. This proves that the
    default command needs nothing fetched: uv reaches no index, and a client that honours a
    proxy reaches nothing. It does not prove that no program could open a socket of its own,
    which variables cannot stop; that the service's code imports no module of the network is
    the gate's check `network`.
    """
    found = environment()
    found.pop("NO_PROXY", None)
    found.pop("no_proxy", None)
    nowhere = "http://127.0.0.1:9"
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        found[name] = found[name.lower()] = nowhere
    found["UV_OFFLINE"] = "1"
    found["UV_PYTHON_DOWNLOADS"] = "never"
    return found


class Child:
    """A process that leads its own group, with its standard streams on pipes of ours.

    With `deaf`, the pipe of its standard error has no reader: its reading end is closed
    before the process starts, so that whatever it writes there fails.
    """

    def __init__(
        self, words: list[str], cwd: Path, env: dict[str, str], deaf: bool = False
    ) -> None:
        errors = subprocess.PIPE
        if deaf:
            reading, errors = os.pipe()
            os.close(reading)
        try:
            self.process = subprocess.Popen(
                words,
                cwd=cwd,
                env=env,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=errors,
                start_new_session=True,
            )
        finally:
            if deaf:
                os.close(errors)
        self.lines: queue.Queue[bytes | None] = queue.Queue()
        self.logged: list[bytes] = []
        self.readers = [threading.Thread(target=self._read_output, daemon=True)]
        if not deaf:
            self.readers.append(threading.Thread(target=self._read_errors, daemon=True))
        for reader in self.readers:
            reader.start()

    def _read_output(self) -> None:
        assert self.process.stdout is not None
        for line in iter(self.process.stdout.readline, b""):
            self.lines.put(line)
        self.lines.put(None)

    def _read_errors(self) -> None:
        assert self.process.stderr is not None
        for line in iter(self.process.stderr.readline, b""):
            self.logged.append(line)

    def errors(self) -> str:
        return b"".join(self.logged).decode(errors="replace")

    def line(self, limit: float = LIMIT) -> bytes | None:
        """The next line of standard output, or None where it has closed."""
        try:
            return self.lines.get(timeout=limit)
        except queue.Empty:
            pytest.fail(f"no line within {limit} s; standard error:\n{self.errors()}")

    def message(self) -> dict[str, Any]:
        """The next line, which is one JSON object on a line of its own."""
        line = self.line()
        if line is None:
            for reader in self.readers[1:]:
                reader.join(SHUTDOWN)
            pytest.fail(f"standard output closed; standard error:\n{self.errors()}")
        assert line.endswith(b"\n"), line
        found = json.loads(line.decode("utf-8"))
        assert isinstance(found, dict), line
        return found

    def send(self, *lines: str) -> None:
        """Writes the lines in one write."""
        assert self.process.stdin is not None
        self.process.stdin.write("".join(line + "\n" for line in lines).encode("utf-8"))
        self.process.stdin.flush()

    def ask(self, id: str, op: str) -> dict[str, Any]:
        self.send(json.dumps({"id": id, "op": op}))
        return self.message()

    def close_input(self) -> None:
        assert self.process.stdin is not None
        self.process.stdin.close()

    def gone(self, deadline: float) -> bool:
        """Whether nothing is left of the process's group by the deadline."""
        while True:
            self.process.poll()  # Reaps the process itself once it has ended.
            try:
                os.killpg(self.process.pid, 0)
            except ProcessLookupError:
                return True
            except PermissionError:
                pass  # Ended and not yet reaped.
            if time.monotonic() > deadline:
                return False
            time.sleep(0.01)

    def end(self) -> None:
        with contextlib.suppress(ProcessLookupError, PermissionError):
            os.killpg(self.process.pid, signal.SIGKILL)
        self.process.wait(LIMIT)
        for reader in self.readers:
            reader.join(LIMIT)
        for pipe in (self.process.stdin, self.process.stdout, self.process.stderr):
            if pipe is None:
                continue  # Standard error that nobody reads.
            with contextlib.suppress(OSError):
                pipe.close()


Start = Callable[..., Child]


@pytest.fixture
def start() -> Iterator[Start]:
    """Starts a child that is ended when the test is."""
    started: list[Child] = []

    def one(
        words: list[str],
        cwd: Path,
        env: dict[str, str] | None = None,
        deaf: bool = False,
    ) -> Child:
        child = Child(words, cwd, environment() if env is None else env, deaf)
        started.append(child)
        return child

    yield one
    for child in started:
        child.end()


def direct(folder: Path) -> list[str]:
    """`python -m speech DIR`, with no `-u`."""
    return [sys.executable, "-m", "speech", str(folder)]


def default_command(folder: Path) -> list[str]:
    """The default command of section 4.11 (the brief's point 2)."""
    uv = shutil.which("uv")
    assert uv is not None, "uv is not on the path"
    words = [uv, "run", "--no-sync", "--offline", "--project", str(PROJECT)]
    return [*words, "python", "-u", "-m", "speech", str(folder)]


HOW = {"direct": direct, "default command": default_command}


def a_number(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def check_fields(answer: dict[str, Any], fields: set[str]) -> None:
    """The answer has these fields and no other, save `ms`, the time the request took
    (section 3.3), which a later unit adds: where it is there it is not negative."""
    assert set(answer) - {"ms"} == fields, answer
    if "ms" in answer:
        assert a_number(answer["ms"]) and answer["ms"] >= 0, answer


def check_pong(answer: dict[str, Any], id: str) -> None:
    check_fields(answer, {"id", "ok", "memory_mb"})
    assert answer["id"] == id
    assert answer["ok"] is True
    assert a_number(answer["memory_mb"]), answer
    assert 0 < answer["memory_mb"] < memory_limit_mb(), answer


def check_refused(answer: dict[str, Any], id: str | None, code: str) -> dict[str, Any]:
    """An answer that says a request failed. Returns its `error`."""
    check_fields(answer, {"id", "ok", "error"})
    assert answer["id"] == id
    assert answer["ok"] is False
    error = answer["error"]
    assert set(error) == {"code", "message", "detail"}, answer
    assert error["code"] == code, answer
    assert isinstance(error["message"], str), answer
    return error


def check_end(child: Child) -> None:
    """Closes the input and finds that the service wrote nothing more and ended well."""
    child.close_input()
    assert child.line() is None, "a line that answers no request"
    assert child.process.wait(LIMIT) == 0, child.errors()


# --- 1. The first line -----------------------------------------------------------------------


def test_s001_the_first_line_says_ready_with_scorers_and_memory(
    start: Start, tmp_path: Path
) -> None:
    # The folder is not there: this unit reads nothing from it.
    service = start(direct(tmp_path / "speech"), tmp_path)
    first = service.message()
    assert set(first) == {"ready", "scorers", "memory_mb"}, first
    assert first["ready"] is True
    assert isinstance(first["scorers"], list), first
    for scorer in first["scorers"]:
        assert set(scorer) == {"name", "version"}, first
        assert isinstance(scorer["name"], str) and scorer["name"], first
        contracts.parse_scorer_version(scorer["version"])
    assert a_number(first["memory_mb"]), first
    assert 0 < first["memory_mb"] < memory_limit_mb(), first
    # With no request there is no further line.
    check_end(service)


@pytest.mark.parametrize(
    "folders", [[], ["one", "two"]], ids=["no folder", "two folders"]
)
def test_s001_started_wrongly_it_writes_no_line_and_ends_with_status_2(
    start: Start, tmp_path: Path, folders: list[str]
) -> None:
    service = start([sys.executable, "-m", "speech", *folders], tmp_path)
    service.close_input()
    assert service.line() is None, "a line on standard output"
    assert service.process.wait(LIMIT) == 2, service.errors()
    service.readers[1].join(LIMIT)
    assert service.errors().strip(), "how it is used is not written to standard error"


def with_more(start: Start, tmp_path: Path, script: str, deaf: bool = False) -> Child:
    """The service started by a program of the test's, which puts something into one of
    its tables and then calls `main`. Its first line is not read yet."""
    words = [sys.executable, "-c", script, str(tmp_path / "speech")]
    return start(words, tmp_path, deaf=deaf)


# No scorer is built yet, so the table is given one from outside.
WITH_A_SCORER = """\
import sys
from speech import service

service.SCORERS["speech.say"] = "0.3"
sys.exit(service.main([sys.argv[1]]))
"""


def test_s001_the_first_line_lists_each_scorer_of_the_table_with_its_version(
    start: Start, tmp_path: Path
) -> None:
    service = with_more(start, tmp_path, WITH_A_SCORER)
    first = service.message()
    assert set(first) == {"ready", "scorers", "memory_mb"}, first
    assert first["scorers"] == [{"name": "speech.say", "version": "0.3"}], first
    check_end(service)


# The service with two more operations, which print: one as Python code does, and one
# straight to descriptor 1, as native code of a library does.
PRINTING = r"""
import os, sys
from speech import service

def says(*args, **kwargs):
    print("said with print")
    return {}

def writes(*args, **kwargs):
    os.write(1, b"written to descriptor 1\n")
    return {}

service.OPERATIONS["says"] = says
service.OPERATIONS["writes"] = writes
sys.exit(service.main([sys.argv[1]]))
"""


def check_done(answer: dict[str, Any], id: str) -> None:
    """The answer to a request that succeeded and adds nothing to `id` and `ok`."""
    check_fields(answer, {"id", "ok"})
    assert answer["id"] == id
    assert answer["ok"] is True, answer


def test_s001_what_an_operation_prints_is_on_standard_error_and_not_among_messages(
    start: Start, tmp_path: Path
) -> None:
    service = with_more(start, tmp_path, PRINTING)
    assert service.message().get("ready") is True
    # `message` holds each line of standard output to one JSON object.
    check_done(service.ask("r1", "says"), "r1")
    check_done(service.ask("r2", "writes"), "r2")
    check_pong(service.ask("r3", "ping"), "r3")
    check_end(service)  # No line stands after the answers either.
    for reader in service.readers:
        reader.join(LIMIT)
    assert "said with print" in service.errors(), service.errors()
    assert "written to descriptor 1" in service.errors(), service.errors()


# The core acts on a service that dies (section 4.11), and what the service wrote last is
# what says why (file 00 section 9: logs go to standard error). Each of these operations
# writes one line and ends the process at once, so that nothing of the service runs after.
DYING = r"""
import os, signal, sys
from speech import service

def aborts(*args, **kwargs):
    os.write(2, b"the last words\n")
    os.abort()

def is_killed(*args, **kwargs):
    print("the last words", file=sys.stderr, flush=True)
    os.kill(os.getpid(), signal.SIGKILL)

def exits(*args, **kwargs):
    os.write(2, b"the last words\n")
    os._exit(3)

service.OPERATIONS["aborts"] = aborts
service.OPERATIONS["is_killed"] = is_killed
service.OPERATIONS["exits"] = exits
sys.exit(service.main([sys.argv[1]]))
"""

DEATHS = {"aborts": -signal.SIGABRT, "is_killed": -signal.SIGKILL, "exits": 3}


@pytest.mark.parametrize("op", DEATHS)
def test_s001_the_last_words_of_a_service_that_dies_are_on_standard_error(
    start: Start, tmp_path: Path, op: str
) -> None:
    service = with_more(start, tmp_path, DYING)
    assert service.message().get("ready") is True
    service.send(json.dumps({"id": "r1", "op": op}))
    assert service.line() is None, "a line from a service that died at its request"
    assert service.process.wait(LIMIT) == DEATHS[op], service.errors()
    # To the end of the pipe.
    reader = service.readers[1]
    reader.join(LIMIT)
    assert not reader.is_alive(), "standard error has not closed"
    assert "the last words\n" in service.errors(), service.errors()


# Closes its standard error and becomes the service, with one more operation, which writes
# to descriptor 2. `Popen` cannot itself start a process with a descriptor closed.
WITHOUT_STANDARD_ERROR = r"""
import os, sys
os.close(2)
os.execv(sys.executable, [sys.executable, "-c", sys.argv[1], sys.argv[2]])
"""

WRITES_TO_2 = r"""
import os, sys
from speech import service

def writes(*args, **kwargs):
    os.write(2, b"written to descriptor 2\n")
    return {}

service.OPERATIONS["writes"] = writes
sys.exit(service.main([sys.argv[1]]))
"""


# What goes wrong without a standard error may turn on which thread comes first, so the
# service is started several times.
def test_s001_started_with_standard_error_closed_its_output_is_still_messages(
    start: Start, tmp_path: Path
) -> None:
    words = [sys.executable, "-c", WITHOUT_STANDARD_ERROR, WRITES_TO_2]
    for _ in range(10):
        service = start([*words, str(tmp_path / "speech")], tmp_path)
        first = service.message()
        assert set(first) == {"ready", "scorers", "memory_mb"}, first
        assert first["ready"] is True
        # The write may fail, as there is nowhere for it to go, or succeed. The request is
        # answered either way.
        answer = service.ask("r1", "writes")
        assert answer.get("id") == "r1" and isinstance(answer.get("ok"), bool), answer
        check_pong(service.ask("r2", "ping"), "r2")
        check_end(service)  # No line stands after the answers either.


# --- 2. The default command, with the network off --------------------------------------------


def test_s002_the_default_command_starts_the_service_with_the_network_off(
    start: Start, tmp_path: Path
) -> None:
    assert not tmp_path.is_relative_to(PROJECT)
    service = start(default_command(tmp_path / "speech"), tmp_path, offline())
    assert service.message().get("ready") is True
    check_pong(service.ask("r1", "ping"), "r1")
    check_end(service)


# --- 3. Its end ------------------------------------------------------------------------------


@pytest.mark.parametrize("how", HOW)
def test_s003_with_its_input_closed_it_ends_with_status_0_in_time(
    start: Start, tmp_path: Path, how: str
) -> None:
    service = start(HOW[how](tmp_path / "speech"), tmp_path)
    assert service.message().get("ready") is True
    check_pong(service.ask("r1", "ping"), "r1")
    closed = time.monotonic()
    service.close_input()
    try:
        status = service.process.wait(SHUTDOWN)
    except subprocess.TimeoutExpired:
        pytest.fail(f"still running {SHUTDOWN} s after its input closed")
    assert status == 0, service.errors()
    assert service.gone(closed + SHUTDOWN), "something of the service is still running"


# Starts the service as its child, on the pipes it was given itself, and waits to be killed.
PARENT = """\
import subprocess, sys, time
subprocess.Popen([sys.executable, "-m", "speech", sys.argv[1]])
time.sleep(3600)
"""


def parent_of_python(folder: Path) -> list[str]:
    return [sys.executable, "-c", PARENT, str(folder)]


# What is killed is the process that started the service's Python: a program of the test's,
# or `uv run`, which stands between the core and Python (section 4.11).
@pytest.mark.parametrize(
    "words", [parent_of_python, default_command], ids=["direct", "default command"]
)
def test_s003_with_its_parent_killed_and_its_input_open_it_ends_in_time(
    start: Start, tmp_path: Path, words: Callable[[Path], list[str]]
) -> None:
    parent = start(words(tmp_path / "speech"), tmp_path)
    assert parent.message().get("ready") is True
    # While its parent lives and its input is open it stays: it has had time to look for its
    # parent several times, and it still answers.
    time.sleep(SHUTDOWN)
    check_pong(parent.ask("r1", "ping"), "r1")

    killed = time.monotonic()
    parent.process.kill()  # The parent alone; its input stays open in this test.
    parent.process.wait(LIMIT)
    assert parent.gone(killed + SHUTDOWN), (
        f"still running {SHUTDOWN} s after its parent ended"
    )
    assert parent.line(SHUTDOWN) is None, "it wrote a line that answers no request"


# --- 4. Its requests and what it holds --------------------------------------------------------


def serving(start: Start, tmp_path: Path) -> Child:
    """A service started directly, its first line read."""
    child = start(direct(tmp_path / "speech"), tmp_path)
    assert child.message().get("ready") is True
    return child


def test_s004_ping_is_answered_with_its_id_and_the_memory(
    start: Start, tmp_path: Path
) -> None:
    service = serving(start, tmp_path)
    check_pong(service.ask("r41", "ping"), "r41")
    check_end(service)


def test_s004_the_memory_is_what_the_process_holds(
    start: Start, tmp_path: Path
) -> None:
    service = start(direct(tmp_path / "speech"), tmp_path)
    first = service.message()
    answer = service.ask("r1", "ping")
    held = subprocess.run(
        ["ps", "-o", "rss=", "-p", str(service.process.pid)],
        capture_output=True,
        text=True,
        check=True,
        timeout=LIMIT,
    )
    now_mb = int(held.stdout) / 1024
    # The greatest it has reached is no less than what it holds now, with some room for
    # the two ways of counting.
    assert answer["memory_mb"] >= 0.9 * now_mb, (answer, now_mb)
    # Nor is it far more: a figure that is not the process's own, or one in another unit,
    # is refused. The service does next to nothing before this, so its greatest is near
    # what it holds.
    for message in (first, answer):
        assert message["memory_mb"] <= 2 * now_mb + 5, (message, now_mb)


def test_s004_several_requests_are_answered_in_their_order(
    start: Start, tmp_path: Path
) -> None:
    service = serving(start, tmp_path)
    ids = ["r3", "r1", "r2", "r1", "a longer id, with spaces"]
    service.send(*(json.dumps({"id": id, "op": "ping"}) for id in ids))
    for id in ids:
        check_pong(service.message(), id)
    check_end(service)


@pytest.mark.parametrize("op", ["no_such_operation", "Ping", "__class__"])
def test_s004_an_unknown_operation_is_refused_and_the_service_goes_on(
    start: Start, tmp_path: Path, op: str
) -> None:
    service = serving(start, tmp_path)
    error = check_refused(service.ask("r7", op), "r7", "speech.unknown_op")
    assert error["detail"] == {"op": op}
    check_pong(service.ask("r8", "ping"), "r8")
    check_end(service)


# Each line that is no request, with the `id` that its answer carries.
BAD_LINES: dict[str, tuple[str, str | None]] = {
    "not JSON": ("ping", None),
    "half an object": ('{"id": "r1", "op": "ping"', None),
    "an array": ('["r1", "ping"]', None),
    "a text": ('"ping"', None),
    "a number": ("41", None),
    "null": ("null", None),
    "no id": ('{"op": "ping"}', None),
    "an id that is no text": ('{"id": 41, "op": "ping"}', None),
    "no op": ('{"id": "r1"}', "r1"),
    "an op that is no text": ('{"id": "r1", "op": ["ping"]}', "r1"),
    "an empty line": ("", None),
}


@pytest.mark.parametrize("case", BAD_LINES)
def test_s004_a_line_that_is_no_request_is_refused_and_the_service_goes_on(
    start: Start, tmp_path: Path, case: str
) -> None:
    service = serving(start, tmp_path)
    line, id = BAD_LINES[case]
    service.send(line)
    error = check_refused(service.message(), id, "speech.bad_request")
    assert error["detail"] is None
    check_pong(service.ask("after", "ping"), "after")
    check_end(service)


# The service with one more operation, which raises: the service has none of its own that
# can be made to from outside.
RAISING = """\
import sys
from speech import service

def raises(*args, **kwargs):
    raise RuntimeError("the words of the failure")

service.OPERATIONS["raises"] = raises
sys.exit(service.main([sys.argv[1]]))
"""


def test_s004_an_operation_that_raises_is_refused_and_the_service_goes_on(
    start: Start, tmp_path: Path
) -> None:
    child = start([sys.executable, "-c", RAISING, str(tmp_path / "speech")], tmp_path)
    assert child.message().get("ready") is True
    error = check_refused(child.ask("r9", "raises"), "r9", "speech.internal")
    assert error["message"] == "the words of the failure"
    check_pong(child.ask("r10", "ping"), "r10")
    check_end(child)


def test_s004_requests_followed_at_once_by_the_end_of_input_are_all_answered(
    start: Start, tmp_path: Path
) -> None:
    service = start(direct(tmp_path / "speech"), tmp_path)
    # Nothing is read before the input is closed, not even the first line.
    ids = [f"r{number}" for number in range(50)]
    service.send(*(json.dumps({"id": id, "op": "ping"}) for id in ids))
    service.close_input()
    assert service.message().get("ready") is True
    for id in ids:
        check_pong(service.message(), id)
    assert service.line() is None, "a line that answers no request"
    assert service.process.wait(LIMIT) == 0, service.errors()


# The answers do not depend on the log (statement 4, the brief's point 7): these start the
# service with nobody reading its standard error.


def test_s004_with_nobody_reading_its_log_an_operation_that_raises_is_refused(
    start: Start, tmp_path: Path
) -> None:
    child = with_more(start, tmp_path, RAISING, deaf=True)
    assert child.message().get("ready") is True
    check_refused(child.ask("r9", "raises"), "r9", "speech.internal")
    check_pong(child.ask("r10", "ping"), "r10")
    check_end(child)


@pytest.mark.parametrize("op", ["says", "writes"], ids=["print", "descriptor 1"])
def test_s004_with_nobody_reading_its_log_an_operation_that_prints_is_answered(
    start: Start, tmp_path: Path, op: str
) -> None:
    child = with_more(start, tmp_path, PRINTING, deaf=True)
    assert child.message().get("ready") is True
    check_done(child.ask("r1", op), "r1")
    check_pong(child.ask("r2", "ping"), "r2")
    check_end(child)
