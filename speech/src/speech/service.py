"""The speech service: its first line, its loop of requests and its end.

`docs/architecture/06-pronunciation-scoring.md` sections 3.3 and 4.11, and
`docs/architecture/00-contracts.md` section 9. The signatures are unit 06.11a's interface.
"""

from __future__ import annotations

import atexit
import contextlib
import json
import os
import resource
import select
import sys
import threading
import time
import traceback
from collections.abc import Callable

from speech.contracts import boundary_error

# The scorers the package has, each name with its version, `major.minor` (file 00 section
# 10). The unit that builds a scorer adds it here, and the first line lists what is here.
SCORERS: dict[str, str] = {}

# The setting `shutdown_ms` (file 06 section 4.15). No setting reaches the service but in a
# request (section 4.11), and it needs this one before any request has come.
SHUTDOWN_MS = 1000


def ping(request: dict[str, object]) -> dict[str, object]:
    """The fields that the answer to a `ping` adds to `id` and `ok` (section 3.3)."""
    return {"memory_mb": _memory_mb()}


# The operations the service has, each by its name in a request. A later unit adds its own
# here and nowhere else: the gate's check of the seams reads this table.
OPERATIONS: dict[str, Callable[[dict[str, object]], dict[str, object]]] = {"ping": ping}


def main(arguments: list[str] | None = None) -> int:
    """Runs the service on the folder that `arguments` names, and returns its exit status.

    With no `arguments`, those of the process are taken.
    """
    _open_closed_streams()
    parent = os.getppid()
    messages = _take_standard_output()
    standard_error = _take_log()
    if arguments is None:
        arguments = sys.argv[1:]
    # The folder is for the units that load a model from it. Nothing here reads it.
    if len(arguments) != 1:
        print("usage: python -m speech DIR", file=sys.stderr)
        return 2
    threading.Thread(
        target=_end_with_parent, args=(parent, standard_error), daemon=True
    ).start()
    scorers = [{"name": name, "version": version} for name, version in SCORERS.items()]
    try:
        _send(messages, {"ready": True, "scorers": scorers, "memory_mb": _memory_mb()})
        # A reader of its own: `exit`, which a library may call, closes `sys.stdin`.
        with open(0, "rb", closefd=False) as requests:
            for line in requests:
                _write(messages, _answer(line))
    except BrokenPipeError:
        pass  # Nobody reads the answers any more, so there is nothing left to do.
    return 0


def _end_with_parent(parent: int, standard_error: int) -> None:
    """Ends the process once the one that started it is gone (section 4.11).

    Its input may stay open then, since `uv run` stands between the core and Python. An
    orphan is handed to process 1, so a parent of 1 means it was gone before the first
    look. The look comes five times in each `shutdown_ms`, and the end is immediate,
    since the thread that reads the input cannot be woken and nobody is left to answer.
    It is said first on standard error itself, past the log's pipe, which the end would
    not let empty. The line is written only where there is room for it at once, so that a
    reader that has stopped reading does not keep the service from ending.
    """
    while parent != 1 and os.getppid() == parent:
        time.sleep(SHUTDOWN_MS / 5 / 1000)
    with contextlib.suppress(OSError, ValueError):
        if select.select([], [standard_error], [], 0)[1]:
            line = b"speech: the process that started the service is gone, so it ends\n"
            os.write(standard_error, line)
    os._exit(0)


def _memory_mb() -> float:
    """The greatest resident memory the process has reached, in megabytes of 2**20 bytes.

    macOS gives the figure in bytes, and the standard library has no current one there.
    """
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20


def _open_closed_streams() -> None:
    """Opens on `/dev/null` whichever of descriptors 0, 1 and 2 the service was given
    closed, so that nothing it opens later lands on one of those numbers, where it would
    be taken for that stream: the messages' descriptor for standard error, say.
    """
    for stream in (0, 1, 2):
        try:
            os.fstat(stream)
        except OSError:
            # The lowest free number is taken, which is this one.
            os.set_inheritable(os.open(os.devnull, os.O_RDWR), True)


def _take_standard_output() -> int:
    """Keeps standard output for messages alone (file 00 section 9).

    Returns a new descriptor for it, and turns the old one to standard error, so that what
    an operation or a library of one prints, from Python or from native code, is logged.
    It stays so until the process ends.
    """
    messages = os.dup(1)
    os.dup2(2, 1)
    sys.stdout = sys.stderr
    return messages


def _take_log() -> int:
    """Puts a pipe of the service's own between what writes the log and standard error.

    Whoever reads standard error may go away at any time, and a write would then fail: in
    the service's code, in an operation's, or in native code of a library, which no handler
    of Python's sees. So descriptors 1 and 2 lead to a pipe that a thread of the service
    reads, and a write to them does not fail, nor raise `SIGPIPE`. The thread copies what
    it reads to standard error, and drops what cannot be written there.

    The thread needs Python's lock, so native code that holds the lock while it writes more
    than the pipe holds would wait for good. And what is still in the pipe when the process
    is killed or crashes is lost.

    Returns a descriptor for standard error itself.
    """
    standard_error = os.dup(2)
    reading, writing = os.pipe()
    os.dup2(writing, 1)
    os.dup2(writing, 2)
    os.close(writing)
    copier = threading.Thread(
        target=_copy_log, args=(reading, standard_error), daemon=True
    )
    copier.start()
    atexit.register(_end_log, copier)
    return standard_error


def _copy_log(reading: int, standard_error: int) -> None:
    while chunk := os.read(reading, 65536):
        with contextlib.suppress(OSError):
            _write(standard_error, chunk)


def _end_log(copier: threading.Thread) -> None:
    """Lets the copying finish as the process ends, so that the log is whole.

    It waits a fifth of `shutdown_ms` at the most: a reader of standard error that has
    stopped reading does not keep the service from ending.
    """
    with contextlib.suppress(OSError):
        sys.stderr.flush()
    # With the pipe's writing ends closed, the copier reaches its end.
    nowhere = os.open(os.devnull, os.O_WRONLY)
    os.dup2(nowhere, 1)
    os.dup2(nowhere, 2)
    os.close(nowhere)
    copier.join(SHUTDOWN_MS / 5 / 1000)


def _encode(message: dict[str, object]) -> bytes:
    """A message as one line. A number that JSON cannot hold, such as NaN, is refused."""
    return json.dumps(message, allow_nan=False).encode("ascii") + b"\n"


def _write(descriptor: int, line: bytes) -> None:
    """Writes the whole line at once, past any buffer."""
    rest = memoryview(line)
    while rest:
        rest = rest[os.write(descriptor, rest) :]


def _send(descriptor: int, message: dict[str, object]) -> None:
    _write(descriptor, _encode(message))


def _refusal(request_id: str | None, code: str, message: str, detail: object) -> bytes:
    """The answer to a request that failed (section 3.3)."""
    error = boundary_error(code, message, detail)
    return _encode({"id": request_id, "ok": False, "error": error})


def _answer(line: bytes) -> bytes:
    """The line that answers one line of input."""
    try:
        request = json.loads(line.decode("utf-8"))
    except ValueError, RecursionError:
        request = None
    if not isinstance(request, dict):
        request = {}
    request_id, op = request.get("id"), request.get("op")
    if not isinstance(request_id, str):
        request_id = None
    if request_id is None or not isinstance(op, str):
        words = "the line is not a JSON object with a text `id` and a text `op`"
        return _refusal(request_id, "speech.bad_request", words, None)
    operation = OPERATIONS.get(op)
    if operation is None:
        words = f"the service has no operation {op!r}"
        return _refusal(request_id, "speech.unknown_op", words, {"op": op})
    # An answer that cannot be written as JSON is the operation's failure too. The service
    # holds nothing between requests that a failure could have spoiled, so it goes on.
    try:
        return _encode({"id": request_id, "ok": True, **operation(request)})
    except (Exception, SystemExit) as error:  # noqa: BLE001, a library may `exit`
        traceback.print_exc()
        return _refusal(request_id, "speech.internal", str(error), None)
