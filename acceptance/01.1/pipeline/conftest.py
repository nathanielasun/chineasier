"""Every test of `01.1` runs with temporary places standing for those of `places.py`, with
no address but the loopback's within reach, and under a limit of time."""

from __future__ import annotations

import signal
import socket
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from served import LIMIT, Places, Served

from pipeline import places as real_places

_LOOPBACK = ("127.0.0.1", "::1", "localhost")


class TooLong(BaseException):
    """No `except Exception` or `except OSError` of the code under test takes this."""


@pytest.fixture(autouse=True)
def limit() -> Iterator[None]:
    def ring(*_: object) -> None:
        raise TooLong(f"a test took more than {3 * LIMIT} seconds")

    before = signal.signal(signal.SIGALRM, ring)
    signal.setitimer(signal.ITIMER_REAL, 3 * LIMIT)
    yield
    signal.setitimer(signal.ITIMER_REAL, 0)
    signal.signal(signal.SIGALRM, before)


@pytest.fixture(autouse=True)
def reached(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    """Every address this process tries to reach. One beyond this machine is refused."""
    attempts: list[object] = []
    look_up, connect = socket.getaddrinfo, socket.socket.connect

    def guarded_look_up(host: Any, *args: Any, **kwargs: Any) -> Any:
        attempts.append(host)
        if host not in _LOOPBACK:
            raise OSError(f"the tests reach no host but this machine, not {host!r}")
        return look_up(host, *args, **kwargs)

    def guarded_connect(self: socket.socket, address: Any) -> None:
        attempts.append(address)
        if self.family != socket.AF_UNIX and address[0] not in _LOOPBACK:
            raise OSError(f"the tests reach no host but this machine, not {address!r}")
        connect(self, address)

    monkeypatch.setattr(socket, "getaddrinfo", guarded_look_up)
    monkeypatch.setattr(socket.socket, "connect", guarded_connect)
    # No proxy, of the environment or of the system, stands between a test and its server.
    for name in ("http_proxy", "https_proxy", "all_proxy"):
        monkeypatch.delenv(name, raising=False)
        monkeypatch.delenv(name.upper(), raising=False)
    monkeypatch.setenv("no_proxy", "*")
    monkeypatch.setenv("NO_PROXY", "*")
    return attempts


@pytest.fixture
def served() -> Iterator[Served]:
    server = Served()
    try:
        yield server
    finally:
        server.stop()


@pytest.fixture
def places(tmp_path: Path) -> Places:
    return Places(tmp_path / "top")


@pytest.fixture
def stood(places: Places, monkeypatch: pytest.MonkeyPatch) -> Places:
    """The temporary places stand for what `places.py` gives, for the command."""
    for name, path in (
        ("top", places.top),
        ("data", places.data),
        ("sources", places.archive),
        ("models", places.models),
        ("lock_file", places.lock),
    ):
        monkeypatch.setattr(real_places, name, lambda path=path: path)
    return places
