"""Statement 2: a second `fetch` with the network off succeeds."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import pytest
from served import (
    LIMIT,
    MODEL,
    REPOSITORY,
    SOURCES,
    Answer,
    Places,
    Served,
    content_of,
    digest,
    entry,
    kept_path,
    lines_naming,
    serve_all,
)

from pipeline import places as real_places
from pipeline.cli import main
from pipeline.fetch import FetchError, fetch

IDS = [*(i for i, *_ in SOURCES), MODEL[0]]
PATHS = [f"/{file}" for _, _, file, _ in (*SOURCES, MODEL)]


def run(places: Places) -> None:
    fetch(places.lock, places.archive, places.models)


def test_s002_the_first_fetch_keeps_each_file_byte_for_byte(
    served: Served, places: Places
) -> None:
    serve_all(served, places)
    run(places)
    for ident in IDS:
        assert kept_path(places, ident).read_bytes() == content_of(ident), ident
    # Each asked for once, sources and then models, and nothing else left in the places.
    assert served.requests == PATHS
    assert sorted(places.files()) == sorted(
        str(kept_path(places, ident).relative_to(places.top)) for ident in IDS
    )
    # Nothing of the project or of this machine is told to a server.
    told = "".join(served.headers).lower()
    for word in ("chineasier", "mandarin", "pipeline", str(Path.home()).lower()):
        assert word not in told, told


def test_s002_the_second_fetch_succeeds_with_the_server_stopped(
    served: Served,
    places: Places,
    reached: list[object],
    capsys: pytest.CaptureFixture[str],
) -> None:
    serve_all(served, places)
    run(places)
    first = capsys.readouterr().out
    before = places.files()
    seen = len(served.requests)
    served.stop()
    reached.clear()

    run(places)

    assert reached == [], "something was asked of the network"
    assert len(served.requests) == seen == len(IDS)
    assert places.files() == before
    second = capsys.readouterr().out
    for ident in IDS:
        # One line for each entry, which says whether it was downloaded or there already.
        assert len(lines_naming(first, ident)) == 1, first
        assert len(lines_naming(second, ident)) == 1, second
        assert lines_naming(first, ident) != lines_naming(second, ident)


def test_s002_only_what_is_not_kept_is_asked_for(
    served: Served, places: Places
) -> None:
    serve_all(served, places)
    run(places)
    kept_path(places, "bravo-src").unlink()
    served.requests.clear()
    run(places)
    assert served.requests == ["/bravo.bin"]
    assert kept_path(places, "bravo-src").read_bytes() == content_of("bravo-src")


@pytest.mark.parametrize("network", ["off", "on"])
@pytest.mark.parametrize("ident", ["bravo-src", "delta-model"])
def test_s002_a_changed_file_stops_the_second_fetch_and_is_left_as_it_was(
    served: Served, places: Places, ident: str, network: str
) -> None:
    serve_all(served, places)
    run(places)
    changed = content_of(ident)[:-1] + b"?"
    kept_path(places, ident).write_bytes(changed)
    before = places.files()
    if network == "off":
        served.stop()
    served.requests.clear()
    with pytest.raises(FetchError) as raised:
        run(places)
    message = str(raised.value)
    assert ident in message
    assert digest(content_of(ident)) in message, "the checksum expected"
    assert digest(changed) in message, "the checksum found"
    assert served.requests == []
    assert places.files() == before


@pytest.mark.parametrize("ident", ["bravo-src", "delta-model"])
def test_s002_a_removed_file_stops_the_second_fetch_which_cannot_download_it(
    served: Served, places: Places, ident: str
) -> None:
    serve_all(served, places)
    run(places)
    kept_path(places, ident).unlink()
    before = places.files()
    served.stop()
    with pytest.raises(FetchError) as raised:
        run(places)
    assert ident in str(raised.value)
    assert not kept_path(places, ident).exists()
    assert before.items() <= places.files().items(), "a kept file was changed"


@pytest.mark.parametrize(
    "left", ["{}.part", "{}.partial", "{}.tmp", "{}.download", ".{}", ".{}.part"]
)
@pytest.mark.parametrize("whole", [True, False])
def test_s002_a_file_left_under_another_name_is_not_taken_for_the_download(
    served: Served, places: Places, left: str, whole: bool
) -> None:
    serve_all(served, places)
    place = kept_path(places, "alpha-src")
    place.parent.mkdir(parents=True)
    content = content_of("alpha-src")
    (place.parent / left.format(place.name)).write_bytes(
        content if whole else content[:7]
    )
    served.stop()
    with pytest.raises(FetchError) as raised:
        run(places)
    assert "alpha-src" in str(raised.value)
    assert not place.exists()


CUT_SHORT = """
import sys
from pathlib import Path
from pipeline.fetch import fetch
fetch(*map(Path, sys.argv[1:4]))
"""


def test_s002_what_a_run_cut_short_left_is_not_taken_for_the_download(
    served: Served, places: Places
) -> None:
    content = bytes(range(256)) * 4096
    served.answers["/a"] = Answer(content, cut_at=len(content) // 2, stall=True)
    places.write([entry("alpha-src", served.url("/a"), "a.bin", content)])
    place = places.kept("alpha-src", "a.bin")

    # A run of its own, killed in the middle of the download.
    running = subprocess.Popen(
        [sys.executable, "-c", CUT_SHORT, places.lock, places.archive, places.models],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    try:
        deadline = time.monotonic() + LIMIT
        while not served.stalled.wait(0.02):
            assert running.poll() is None, running.communicate(timeout=LIMIT)[
                1
            ].decode()
            assert time.monotonic() < deadline, "the download was not asked for"
        # Give it a moment to write what has come, if it writes as the bytes arrive.
        deadline = time.monotonic() + 1.0
        while time.monotonic() < deadline and not any(places.files().values()):
            time.sleep(0.02)
        assert running.poll() is None, "the run ended before the download did"
        assert not place.exists(), "a part of a download stands under the file's name"
    finally:
        running.kill()
        running.communicate(timeout=LIMIT)
    assert not place.exists()

    served.answers["/a"] = Answer(b"no", status=404)
    with pytest.raises(FetchError):
        run(places)
    assert not place.exists()

    served.answers["/a"] = Answer(content)
    run(places)
    assert place.read_bytes() == content


# --- The command and its places -------------------------------------------------------------


def test_s002_the_command_runs_on_the_places_and_succeeds_twice(
    served: Served,
    stood: Places,
    reached: list[object],
    capsys: pytest.CaptureFixture[str],
) -> None:
    serve_all(served, stood)
    assert main(["fetch"]) == 0
    for ident in IDS:
        assert kept_path(stood, ident).read_bytes() == content_of(ident), ident
    capsys.readouterr()
    served.stop()
    reached.clear()
    assert main(["fetch"]) == 0
    assert reached == []
    output = capsys.readouterr().out
    assert all(len(lines_naming(output, ident)) == 1 for ident in IDS), output

    # It takes no argument and no option.
    for more in (["alpha-src"], ["--force"]):
        with pytest.raises(SystemExit) as ended:
            main(["fetch", *more])
        assert ended.value.code != 0


@pytest.mark.parametrize("fault", ["changed", "removed"])
def test_s002_the_command_ends_with_status_1_and_the_reason_on_standard_error(
    served: Served, stood: Places, capsys: pytest.CaptureFixture[str], fault: str
) -> None:
    serve_all(served, stood)
    assert main(["fetch"]) == 0
    served.stop()
    if fault == "changed":
        kept_path(stood, "charlie-src").write_bytes(b"changed")
    else:
        kept_path(stood, "charlie-src").unlink()
    capsys.readouterr()
    assert main(["fetch"]) == 1
    assert "charlie-src" in capsys.readouterr().err


def test_s002_the_places_are_those_of_the_repository_wherever_a_command_is_run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Only the names of the paths are asked for. Nothing of `data/` is read.
    monkeypatch.chdir(tmp_path)
    assert real_places.top().resolve() == REPOSITORY
    assert real_places.data() == real_places.top() / "data"
    assert real_places.sources() == real_places.data() / "sources"
    assert real_places.models() == real_places.data() / "speech" / "models"
    assert (
        real_places.lock_file() == real_places.top() / "pipeline" / "sources.lock.toml"
    )
