"""Statement 2: a second `fetch` with the network off succeeds."""

from __future__ import annotations

import os
import subprocess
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
    command_line,
    content_of,
    digest,
    entry,
    kept_path,
    lines_naming,
    serve_all,
    start,
    wait_for_the_stall,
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
    assert sorted(places.entry_files()) == sorted(
        str(kept_path(places, ident).relative_to(places.top)) for ident in IDS
    )
    # Beside them, at most the file that a run holds its lock on.
    assert len(places.files()) <= len(IDS) + 1, sorted(places.files())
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
    before = places.entry_files()
    seen = len(served.requests)
    served.stop()
    reached.clear()

    run(places)

    assert reached == [], "something was asked of the network"
    assert len(served.requests) == seen == len(IDS)
    assert places.entry_files() == before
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
    before = places.entry_files()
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
    assert places.entry_files() == before


@pytest.mark.parametrize("ident", ["bravo-src", "delta-model"])
def test_s002_a_removed_file_stops_the_second_fetch_which_cannot_download_it(
    served: Served, places: Places, ident: str
) -> None:
    serve_all(served, places)
    run(places)
    kept_path(places, ident).unlink()
    before = places.entry_files()
    served.stop()
    with pytest.raises(FetchError) as raised:
        run(places)
    assert ident in str(raised.value)
    assert not kept_path(places, ident).exists()
    assert before.items() <= places.entry_files().items(), "a kept file was changed"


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


def one_large_file(served: Served, places: Places) -> tuple[bytes, Path]:
    """A lock of one source of a megabyte, whose first answer stops halfway and waits."""
    content = bytes(range(256)) * 4096
    served.answers["/a"] = Answer(content, cut_at=len(content) // 2, stall=True)
    places.write([entry("alpha-src", served.url("/a"), "a.bin", content)])
    return content, places.kept("alpha-src", "a.bin")


def kill_in_the_middle(served: Served, places: Places, place: Path) -> None:
    """A run of its own, killed with `SIGKILL` in the middle of the download."""
    running = start(places)
    try:
        wait_for_the_stall(served, places, running)
        assert not place.exists(), "a part of a download stands under the file's name"
    finally:
        running.kill()
        running.communicate(timeout=LIMIT)
    assert not place.exists()


def test_s002_what_a_run_cut_short_left_is_not_taken_for_the_download(
    served: Served, places: Places
) -> None:
    content, place = one_large_file(served, places)
    kill_in_the_middle(served, places, place)

    served.answers["/a"] = Answer(b"no", status=404)
    with pytest.raises(FetchError):
        run(places)
    assert not place.exists()

    served.answers["/a"] = Answer(content)
    run(places)
    assert place.read_bytes() == content
    assert list(place.parent.iterdir()) == [place]


# --- One run at a time ----------------------------------------------------------------------


def test_s002_a_second_fetch_while_one_is_at_work_stops_at_once(
    served: Served, places: Places
) -> None:
    content, place = one_large_file(served, places)
    first = start(places)
    try:
        wait_for_the_stall(served, places, first)
        # From here the server answers whole, so that a run which is not refused ends.
        served.answers["/a"] = Answer(content)
        before = places.entry_files()

        second = subprocess.run(
            command_line(places), check=False, capture_output=True, timeout=LIMIT / 2
        )
        assert second.returncode == 1, (second.returncode, second.stdout, second.stderr)
        assert b"fetch" in second.stderr
        with pytest.raises(FetchError, match="fetch"):
            run(places)

        assert served.requests == ["/a"], "a refused run asked for something"
        assert places.entry_files() == before, "a refused run changed something"
        assert not place.exists()
        assert first.poll() is None, "the first run ended while it was held"

        served.release()
        error = first.communicate(timeout=LIMIT)[1]
        assert first.returncode == 0, error.decode()
    finally:
        if first.poll() is None:
            first.kill()
            first.communicate(timeout=LIMIT)
    assert place.read_bytes() == content


def test_s002_a_run_that_was_killed_does_not_hold_up_the_next(
    served: Served, places: Places
) -> None:
    content, place = one_large_file(served, places)
    kill_in_the_middle(served, places, place)
    served.answers["/a"] = Answer(content)
    run(places)
    assert place.read_bytes() == content


def test_s002_a_run_that_failed_does_not_hold_up_the_next(
    served: Served, places: Places
) -> None:
    serve_all(served, places)
    served.answers["/bravo.bin"] = Answer(b"no", status=404)
    # The error is kept, and with it whatever its traceback still holds.
    with pytest.raises(FetchError) as raised:
        run(places)
    served.answers["/bravo.bin"] = Answer(content_of("bravo-src"))
    run(places)
    assert raised.value is not None
    assert kept_path(places, "bravo-src").read_bytes() == content_of("bravo-src")


# --- What is beside a kept file -------------------------------------------------------------

# The one thing `fetch` removes: the temporary name it makes for the entry it is at, which a
# run that was killed can leave. The name is read from the builder's `fetch.py` at the proof
# phase. It is the builder's and not the text's: change it here if the code's name changes.
BUILDERS = ".{}.part"


def left_by_a_dead_run(
    served: Served, stood: Places, reached: list[object], ident: str, made: str
) -> None:
    serve_all(served, stood)
    assert main(["fetch"]) == 0
    place = kept_path(stood, ident)
    beside = place.parent / BUILDERS.format(place.name)
    if made == "a second name":
        # A run killed after the file got its name and before the other name was removed.
        os.link(place, beside)
    else:
        beside.write_bytes(content_of(ident)[:7])
    served.stop()
    reached.clear()
    assert main(["fetch"]) == 0
    assert reached == []
    assert not os.path.lexists(beside)
    assert place.read_bytes() == content_of(ident)


@pytest.mark.parametrize("made", ["a second name", "a part"])
def test_s002_what_is_left_beside_a_kept_source_is_put_aside(
    served: Served, stood: Places, reached: list[object], made: str
) -> None:
    left_by_a_dead_run(served, stood, reached, "alpha-src", made)


@pytest.mark.parametrize("made", ["a second name", "a part"])
def test_s002_what_is_left_beside_a_kept_model_is_put_aside(
    served: Served, stood: Places, reached: list[object], made: str
) -> None:
    left_by_a_dead_run(served, stood, reached, MODEL[0], made)


def put(folder: Path, files: dict[str, bytes]) -> None:
    for name, content in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)


def held(folder: Path, names: dict[str, bytes]) -> dict[str, bytes | None]:
    """What `folder` now holds under each of the names: its bytes, or None if it is gone."""
    return {
        n: (folder / n).read_bytes() if (folder / n).is_file() else None for n in names
    }


# A person's note, a folder of theirs, and a file under an earlier name of the download.
NOT_FETCHS = {
    "notes.txt": b"read the licence again\n",
    "unpacked/inner.txt": b"one line\n",
    "alpha-old.txt": b"an earlier download\n",
}


@pytest.mark.parametrize("kept", ["there", "missing"])
def test_s002_what_is_not_fetchs_stays_beside_a_kept_source(
    served: Served, stood: Places, kept: str
) -> None:
    serve_all(served, stood)
    assert main(["fetch"]) == 0
    place = kept_path(stood, "alpha-src")
    put(place.parent, NOT_FETCHS)
    if kept == "missing":
        place.unlink()
    assert main(["fetch"]) == 0
    assert held(place.parent, NOT_FETCHS) == NOT_FETCHS
    assert place.read_bytes() == content_of("alpha-src")


@pytest.mark.parametrize("kept", ["there", "missing"])
def test_s002_what_is_not_fetchs_stays_in_the_models_folder(
    served: Served, stood: Places, kept: str
) -> None:
    others = {
        "installed.json": b"{}\n",
        "another.onnx": b"another model\n",
        "unpacked/inner.txt": b"one line\n",
        ".another.onnx.part": b"the temporary name of no entry of this lock\n",
    }
    serve_all(served, stood)
    assert main(["fetch"]) == 0
    place = kept_path(stood, MODEL[0])
    put(place.parent, others)
    if kept == "missing":
        place.unlink()
    assert main(["fetch"]) == 0
    assert held(place.parent, others) == others
    assert place.read_bytes() == content_of(MODEL[0])


def test_s002_a_file_under_the_name_the_lock_had_before_is_not_removed(
    served: Served, stood: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    serve_all(served, stood)
    assert main(["fetch"]) == 0
    old = kept_path(stood, "alpha-src")
    # The entry's `file` and address are corrected, its version is not, and the new address
    # answers 404: the file under the old name is the only copy there is.
    renamed = stood.lock.read_text(encoding="utf-8").replace(
        "alpha.txt", "alpha-new.txt"
    )
    stood.lock.write_text(renamed, encoding="utf-8")
    capsys.readouterr()
    assert main(["fetch"]) == 1
    assert "alpha-src" in capsys.readouterr().err
    assert old.is_file() and old.read_bytes() == content_of("alpha-src")


@pytest.mark.parametrize("kept", ["there", "missing"])
@pytest.mark.parametrize("link", ["the version folder", "the id folder"])
def test_s002_nothing_is_removed_from_a_folder_that_a_link_leads_to(
    served: Served, stood: Places, tmp_path: Path, link: str, kept: str
) -> None:
    serve_all(served, stood)
    place = kept_path(stood, "alpha-src")
    elsewhere = tmp_path / "elsewhere"
    others = {"notes.txt": b"a note\n", "unpacked/inner.txt": b"one line\n"}
    if link == "the version folder":
        linked, holds = place.parent, elsewhere
    else:
        linked, holds = place.parent.parent, elsewhere / place.parent.name
        # Beside the version folder too.
        others_beside = {"another-version/a.txt": b"an earlier version\n"}
        put(elsewhere, others_beside)
    put(holds, others)
    linked.parent.mkdir(parents=True, exist_ok=True)
    linked.symlink_to(elsewhere, target_is_directory=True)
    if kept == "there":
        place.write_bytes(content_of("alpha-src"))
    before = {str(p): p.read_bytes() for p in elsewhere.rglob("*") if p.is_file()}
    assert main(["fetch"]) == 0
    after = {str(p): p.read_bytes() for p in elsewhere.rglob("*") if p.is_file()}
    assert before.items() <= after.items(), "a file of the folder elsewhere is gone"
    assert place.read_bytes() == content_of("alpha-src")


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
