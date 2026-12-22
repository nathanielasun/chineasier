"""What the tests of `01.1` serve, write and look at: a server on the loopback address, lock
files that name it, and temporary places. Nothing here reaches beyond this machine."""

from __future__ import annotations

import hashlib
import json
import socketserver
import threading
from collections.abc import Sequence
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[3]
LIMIT = 20.0  # seconds: no wait of these tests is longer


@dataclass
class Answer:
    """What the server answers for one path."""

    body: bytes
    status: int = 200
    # Send only this many bytes of the body, though the header gives its whole length.
    cut_at: int | None = None
    # After the bytes up to `cut_at`, hold the connection open until the server stops.
    stall: bool = False


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    block_on_close = False

    def server_bind(self) -> None:
        # `HTTPServer.server_bind` looks the host's name up, which the tests have no use of.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = "127.0.0.1", self.server_address[1]


class Served:
    """A server on 127.0.0.1 that records every request it is sent."""

    def __init__(self) -> None:
        self.answers: dict[str, Answer] = {}
        self.requests: list[str] = []
        self.headers: list[str] = []
        self.stalled = threading.Event()
        self._release = threading.Event()
        served = self

        class Handler(BaseHTTPRequestHandler):
            timeout = LIMIT

            def do_GET(self) -> None:
                served.requests.append(self.path)
                served.headers.append(str(self.headers))
                answer = served.answers.get(self.path, Answer(b"not here", status=404))
                self.send_response(answer.status)
                self.send_header("Content-Length", str(len(answer.body)))
                self.end_headers()
                self.wfile.write(answer.body[: answer.cut_at])
                self.wfile.flush()
                if answer.stall:
                    served.stalled.set()
                    served._release.wait(LIMIT)

            def log_message(self, format: str, *args: object) -> None:
                pass

        self._server = _Server(("127.0.0.1", 0), Handler)
        self.port = self._server.server_address[1]
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            kwargs={"poll_interval": 0.02},
            daemon=True,
        )
        self._thread.start()
        self._stopped = False

    def url(self, path: str) -> str:
        return f"http://127.0.0.1:{self.port}{path}"

    def stop(self) -> None:
        """The network off: any request to the server's address now fails."""
        if self._stopped:
            return
        self._stopped = True
        self._release.set()
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(LIMIT)


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def entry(
    ident: str,
    url: str,
    file: str,
    content: bytes,
    version: str = "1.0",
    new: bool = False,
) -> dict[str, object]:
    """The fields of one table of a lock file, pinned to `content` unless it is new."""
    fields: dict[str, object] = {
        "id": ident,
        "name": f"A small file, {ident}",
        "version": version,
        "url": url,
        "file": file,
        "sha256": digest(content),
        "licence": "MIT",
        "retrieved_on": "2026-01-02",
    }
    if new:
        del fields["sha256"], fields["retrieved_on"]
    return fields


def lock_text(
    sources: Sequence[dict[str, object]], models: Sequence[dict[str, object]] = ()
) -> str:
    """The models stand first in the text, so that the order "sources and then models" is
    not the order of the file's lines."""
    lines: list[str] = []
    for kind, tables in (("model", models), ("source", sources)):
        for table in tables:
            lines.append(f"[[{kind}]]")
            # A text, a number and a list are written in TOML as they are in JSON.
            lines += [f"{name} = {json.dumps(value)}" for name, value in table.items()]
            lines.append("")
    return "\n".join(lines)


@dataclass
class Places:
    """Temporary places in the shape of the repository's."""

    top: Path

    @property
    def data(self) -> Path:
        return self.top / "data"

    @property
    def archive(self) -> Path:
        return self.data / "sources"

    @property
    def models(self) -> Path:
        return self.data / "speech" / "models"

    @property
    def lock(self) -> Path:
        return self.top / "pipeline" / "sources.lock.toml"

    def write(
        self,
        sources: Sequence[dict[str, object]],
        models: Sequence[dict[str, object]] = (),
    ) -> None:
        self.lock.parent.mkdir(parents=True, exist_ok=True)
        self.lock.write_text(lock_text(sources, models), encoding="utf-8")

    def kept(self, ident: str, file: str, version: str = "1.0") -> Path:
        return self.archive / ident / version / file

    def files(self) -> dict[str, bytes]:
        """Every file under `data/`, so that two looks can be held to each other."""
        return {
            str(path.relative_to(self.top)): path.read_bytes()
            for path in sorted(self.data.rglob("*"))
            if path.is_file()
        }


# Three small sources and one model, each with its path on the server and its bytes.
SOURCES = (
    ("alpha-src", "1.0", "alpha.txt", "一丁七\n".encode() * 40),
    ("bravo-src", "2026-01-02", "bravo.bin", bytes(range(256)) * 700),
    (
        "charlie-src",
        "v3_1",
        "charlie.tar.gz",
        b"\x1f\x8b\x08\x00not unpacked\r\n\x00" * 9,
    ),
)
MODEL = ("delta-model", "9495fd3", "delta.onnx", bytes(reversed(range(256))) * 500)


def serve_all(served: Served, places: Places) -> None:
    """Serves the three sources and the model, and writes a lock that pins them."""
    for _, _, file, content in (*SOURCES, MODEL):
        served.answers[f"/{file}"] = Answer(content)
    places.write(
        [entry(i, served.url(f"/{f}"), f, c, version=v) for i, v, f, c in SOURCES],
        [entry(i, served.url(f"/{f}"), f, c, version=v) for i, v, f, c in (MODEL,)],
    )


def kept_path(places: Places, ident: str) -> Path:
    if ident == MODEL[0]:
        return places.models / MODEL[2]
    return next(places.kept(i, f, v) for i, v, f, _ in SOURCES if i == ident)


def content_of(ident: str) -> bytes:
    return next(c for i, _, _, c in (*SOURCES, MODEL) if i == ident)


def lines_naming(output: str, ident: str) -> list[str]:
    return [line for line in output.splitlines() if ident in line]
