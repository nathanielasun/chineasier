"""Statement 1: every source has a checksum."""

from __future__ import annotations

import datetime
import re
import tomllib
from pathlib import Path

import pytest
from served import (
    MODEL,
    REPOSITORY,
    SOURCES,
    Answer,
    Places,
    Served,
    digest,
    entry,
    kept_path,
    lines_naming,
    lock_text,
    serve_all,
)

from pipeline import lock
from pipeline.cli import main
from pipeline.fetch import FetchError, fetch

FIELDS = {"id", "name", "version", "url", "file", "sha256", "licence", "retrieved_on"}
PINNED_SOURCES = [
    "mmah-dict",
    "mmah-graphics",
    "animcjk",
    "unihan",
    "ucd",
    "cedict",
    "hsk",
    "wordfreq",
    "subtlex",
    "chise",
    "cnchar",
    "dong-chinese",
]
PINNED_MODELS = ["swift-f0"]
ADDRESS = "https://example.invalid/a.txt"


def good(ident: str = "alpha-src", **changes: object) -> dict[str, object]:
    return {**entry(ident, ADDRESS, f"{ident}.txt", b"a"), **changes}


def read(tmp_path: Path, sources: list, models: list | None = None) -> lock.Lock:
    path = tmp_path / "sources.lock.toml"
    path.write_text(lock_text(sources, models or []), encoding="utf-8")
    return lock.read(path)


def test_s001_the_repositorys_lock_pins_every_source_with_all_eight_fields() -> None:
    path = REPOSITORY / "pipeline" / "sources.lock.toml"
    read_by_the_reader = lock.read(path)
    written = tomllib.loads(path.read_text(encoding="utf-8"))
    assert set(written) == {"source", "model"}
    for kind, wanted in (("source", PINNED_SOURCES), ("model", PINNED_MODELS)):
        ids = [table["id"] for table in written[kind]]
        assert set(wanted) <= set(ids), f"the lock lacks {set(wanted) - set(ids)}"
        assert len(ids) == len(set(ids))
    assert not {t["id"] for t in written["source"]} & {
        t["id"] for t in written["model"]
    }
    files = [table["file"] for table in written["model"]]
    assert len(files) == len(set(files))
    for table in written["source"] + written["model"]:
        ident = table["id"]
        assert set(table) == FIELDS, ident
        assert all(isinstance(value, str) and value for value in table.values()), ident
        assert re.fullmatch(r"[A-Za-z0-9._-]+", table["version"]), ident
        assert table["version"] not in (".", ".."), ident
        assert table["url"].startswith("https://"), ident
        assert "/" not in table["file"] and table["file"] not in (".", ".."), ident
        assert re.fullmatch(r"[0-9a-f]{64}", table["sha256"]), ident
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", table["retrieved_on"]), ident
        datetime.date.fromisoformat(table["retrieved_on"])
    assert [e.id for e in read_by_the_reader.sources] == [
        t["id"] for t in written["source"]
    ]
    assert [e.id for e in read_by_the_reader.models] == [
        t["id"] for t in written["model"]
    ]


def test_s001_the_reader_gives_the_entries_as_written_and_in_order(
    tmp_path: Path,
) -> None:
    first, second = good("zulu-src"), good("alpha-src", url="http://127.0.0.1:1/a")
    model = good("delta-model", url="http://localhost:1/m")
    new = entry("echo-src", "http://[::1]:1/e", "e.txt", b"e", new=True)
    made = read(tmp_path, [first, second, new], [model])
    assert made.sources == (
        lock.Entry(**first),
        lock.Entry(**second),
        lock.Entry(**new, sha256=None, retrieved_on=None),
    )
    assert made.models == (lock.Entry(**model),)


def test_s001_two_sources_may_keep_files_of_one_name(tmp_path: Path) -> None:
    made = read(
        tmp_path, [good("alpha-src", file="a.txt"), good("bravo-src", file="a.txt")]
    )
    assert [e.file for e in made.sources] == ["a.txt", "a.txt"]


def refused(
    tmp_path: Path, field: str, sources: list, models: list | None, names: str
) -> None:
    with pytest.raises(lock.LockError) as raised:
        read(tmp_path, sources, models)
    message = str(raised.value)
    assert names in message, message
    assert re.search(rf"\b{field}\b", message, re.IGNORECASE), message


@pytest.mark.parametrize("field", sorted(FIELDS - {"id"}))
@pytest.mark.parametrize("kind", ["source", "model"])
def test_s001_a_missing_field_is_refused(tmp_path: Path, kind: str, field: str) -> None:
    # Without `sha256` or without `retrieved_on` alone: the two may only be missing together.
    table = good("echo-bad")
    del table[field]
    sources, models = [good(), table], []
    if kind == "model":
        sources, models = [good()], [table]
    refused(tmp_path, field, sources, models, "echo-bad")


def test_s001_an_entry_with_no_id_is_refused(tmp_path: Path) -> None:
    table = good()
    del table["id"]
    with pytest.raises(lock.LockError) as raised:
        read(tmp_path, [table])
    assert re.search(r"\bid\b", str(raised.value), re.IGNORECASE)


@pytest.mark.parametrize("field", sorted(FIELDS))
def test_s001_a_field_that_is_not_a_text_is_refused(tmp_path: Path, field: str) -> None:
    names = "7" if field == "id" else "echo-bad"
    refused(tmp_path, field, [good("echo-bad", **{field: 7})], None, names)


def test_s001_a_field_the_table_does_not_have_is_refused(tmp_path: Path) -> None:
    refused(tmp_path, "sha1", [good("echo-bad", sha1="0")], None, "echo-bad")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        *[
            ("url", u)
            for u in (
                "http://example.invalid/a",
                "ftp://127.0.0.1/a",
                "file:///etc/hosts",
                "example.invalid/a",
                "http://127.0.0.1.example.invalid/a",
                "http://localhost@example.invalid/a",
            )
        ],
        *[("sha256", s) for s in ("A" * 64, "a" * 63, "a" * 65, "g" * 64, "")],
        *[
            ("retrieved_on", d)
            for d in ("2026/01/02", "02-01-2026", "20260102", "2026-1-2", "today", "")
        ],
    ],
)
def test_s001_a_field_of_another_form_is_refused(
    tmp_path: Path, field: str, value: str
) -> None:
    refused(tmp_path, field, [good("echo-bad", **{field: value})], None, "echo-bad")


@pytest.mark.parametrize("where", ["sources", "models", "one in each"])
def test_s001_an_id_twice_is_refused(tmp_path: Path, where: str) -> None:
    one, other = good("echo-bad", file="a.txt"), good("echo-bad", file="b.txt")
    sources, models = {
        "sources": ([one, other], []),
        "models": ([], [one, other]),
        "one in each": ([one], [other]),
    }[where]
    refused(tmp_path, "id", sources, models, "echo-bad")


def test_s001_a_models_file_name_twice_is_refused(tmp_path: Path) -> None:
    with pytest.raises(lock.LockError) as raised:
        read(
            tmp_path,
            [],
            [good("alpha-model", file="m.onnx"), good("echo-bad", file="m.onnx")],
        )
    message = str(raised.value)
    assert re.search(r"\bfile\b", message), message
    assert "echo-bad" in message or "alpha-model" in message, message


@pytest.mark.parametrize(
    ("field", "change"),
    [("version", ".."), ("url", "ftp://127.0.0.1/a"), ("extra", "x")],
)
def test_s001_a_faulty_lock_stops_fetch_before_anything_is_downloaded(
    served: Served, places: Places, field: str, change: str
) -> None:
    serve_all(served, places)
    text = places.lock.read_text(encoding="utf-8")
    bad = entry("echo-bad", served.url("/alpha.txt"), "e.txt", b"e")
    bad[field] = change
    places.lock.write_text(text + "\n" + lock_text([bad]), encoding="utf-8")
    with pytest.raises(lock.LockError) as raised:
        fetch(places.lock, places.archive, places.models)
    assert "echo-bad" in str(raised.value)
    assert served.requests == []
    assert places.files() == {}


# The forms that are no plain name, for each of the three fields that name a folder or a file.
NOT_PLAIN = [
    "",
    ".",
    "..",
    ".hidden",
    "../../escaped",
    "/escaped",
    "a/b",
    "b/",
    "a\\b",
    "1 2",
    "1+2",
    "a\nb",
    "a\0b",
]


@pytest.mark.parametrize("value", NOT_PLAIN)
@pytest.mark.parametrize("field", ["id", "version", "file"])
def test_s001_a_name_that_is_not_plain_is_refused(
    tmp_path: Path, field: str, value: str
) -> None:
    # An entry whose ID is at fault has no good ID to be named by, so only the field is held.
    names = "" if field == "id" else "echo-bad"
    refused(tmp_path, field, [good("echo-bad", **{field: value})], None, names)


@pytest.mark.parametrize("field", ["name", "licence"])
def test_s001_an_empty_name_or_licence_is_refused(tmp_path: Path, field: str) -> None:
    refused(tmp_path, field, [good("echo-bad", **{field: ""})], None, "echo-bad")


@pytest.mark.parametrize("kind", ["sources", "models"])
def test_s001_two_ids_that_differ_by_capitals_alone_are_one_id_twice(
    tmp_path: Path, kind: str
) -> None:
    tables = [good("echo-bad", file="a.txt"), good("Echo-Bad", file="b.txt")]
    with pytest.raises(lock.LockError) as raised:
        read(tmp_path, *((tables, []) if kind == "sources" else ([], tables)))
    message = str(raised.value)
    assert "echo-bad" in message.lower(), message
    assert re.search(r"\bid\b", message, re.IGNORECASE), message


def test_s001_two_models_file_names_that_differ_by_capitals_alone_are_one(
    tmp_path: Path,
) -> None:
    models = [good("alpha-model", file="m.onnx"), good("echo-bad", file="M.onnx")]
    with pytest.raises(lock.LockError) as raised:
        read(tmp_path, [], models)
    message = str(raised.value)
    assert re.search(r"\bfile\b", message, re.IGNORECASE), message
    assert "echo-bad" in message or "alpha-model" in message, message


def everything(folder: Path) -> dict[str, bytes | None]:
    """Every file and folder under `folder`, so that a write anywhere in it is seen."""
    return {str(p): p.read_bytes() if p.is_file() else None for p in folder.rglob("*")}


@pytest.mark.parametrize("value", ["../../escaped", "an absolute path", ""])
@pytest.mark.parametrize(
    ("kind", "field"),
    [("source", "id"), ("source", "version"), ("source", "file"), ("model", "file")],
)
def test_s001_a_name_that_would_leave_its_folder_stops_fetch_before_any_write(
    served: Served, places: Places, tmp_path: Path, kind: str, field: str, value: str
) -> None:
    serve_all(served, places)
    bad = entry("echo-bad", served.url("/alpha.txt"), "e.txt", SOURCES[0][3])
    # The absolute path lies in the test's own folder, so that a write there is seen.
    bad[field] = str(tmp_path / "escaped") if value == "an absolute path" else value
    text = places.lock.read_text(encoding="utf-8")
    added = lock_text([bad]) if kind == "source" else lock_text([], [bad])
    places.lock.write_text(text + "\n" + added, encoding="utf-8")
    before = everything(tmp_path)
    with pytest.raises(lock.LockError):
        fetch(places.lock, places.archive, places.models)
    assert served.requests == []
    assert everything(tmp_path) == before


# --- A new entry ----------------------------------------------------------------------------


def two_lines(
    output: str, ident: str, others: list[str], content: bytes, days: set
) -> None:
    """The two lines of a new entry stand in the output, under the entry's ID."""
    lines = [line.strip() for line in output.splitlines()]
    checksum = f'sha256 = "{digest(content)}"'
    assert checksum in lines, output
    at = lines.index(checksum)
    dated = [f'retrieved_on = "{day}"' for day in days]
    assert set(dated) & set(lines[at - 1 : at + 2]), output
    named = [i for line in lines[:at] for i in (ident, *others) if i in line]
    assert named and named[-1] == ident, output


def test_s001_new_entries_are_downloaded_reported_and_succeed_once_written_in(
    served: Served, stood: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    contents = {
        "alpha-src": b"alpha\n" * 5,
        "bravo-src": b"bravo\n" * 6,
        "charlie-src": b"c\n",
    }
    for ident, content in contents.items():
        served.answers[f"/{ident}"] = Answer(content)
    new = ["alpha-src", "bravo-src"]
    tables = [
        entry(i, served.url(f"/{i}"), f"{i}.txt", c, new=i in new)
        for i, c in contents.items()
    ]
    stood.write(tables)

    days = {datetime.date.today().isoformat()}
    status = main(["fetch"])
    days.add(datetime.date.today().isoformat())
    printed = capsys.readouterr()

    assert status == 1
    for ident, content in contents.items():
        assert stood.kept(ident, f"{ident}.txt").read_bytes() == content
    for ident in new:
        others = [i for i in contents if i != ident]
        two_lines(printed.out, ident, others, contents[ident], days)
        assert ident in printed.err, printed.err
    assert f'sha256 = "{digest(contents["charlie-src"])}"' not in printed.out

    # What a person does: the two lines, as printed, written into each new entry.
    lines = [line.strip() for line in printed.out.splitlines()]
    for table in tables[:2]:
        content = contents[str(table["id"])]
        assert f'sha256 = "{digest(content)}"' in lines
        table["sha256"] = digest(content)
        table["retrieved_on"] = next(
            d for d in days if f'retrieved_on = "{d}"' in lines
        )
    stood.write(tables)
    served.stop()
    assert main(["fetch"]) == 0


def test_s001_the_size_of_a_new_entrys_download_is_said_under_its_id(
    served: Served, places: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    contents = {"alpha-src": b"a" * 12347, "bravo-src": b"b" * 135091}
    tables = []
    for ident, content in contents.items():
        served.answers[f"/{ident}"] = Answer(content)
        url = served.url(f"/{ident}")
        tables.append(entry(ident, url, f"{ident}.txt", content, new=True))
    places.write(tables)
    with pytest.raises(FetchError):
        fetch(places.lock, places.archive, places.models)
    output = capsys.readouterr().out
    # Digits set in groups, as 12,347 or 12_347, are the same digits.
    lines = [re.sub(r"(?<=\d)[,_](?=\d)", "", line) for line in output.splitlines()]
    for ident, content in contents.items():
        said = [
            n for n, line in enumerate(lines) if re.search(rf"\b{len(content)}\b", line)
        ]
        assert said, output
        named = [i for line in lines[: said[0] + 1] for i in contents if i in line]
        assert named and named[-1] == ident, output


def test_s001_the_function_raises_for_an_entry_not_pinned_yet(
    served: Served, places: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    served.answers["/a"] = Answer(b"alpha\n")
    places.write([entry("alpha-src", served.url("/a"), "a.txt", b"alpha\n", new=True)])
    with pytest.raises(FetchError) as raised:
        fetch(places.lock, places.archive, places.models)
    assert "alpha-src" in str(raised.value)
    checksum = digest(b"alpha\n")
    assert f'sha256 = "{checksum}"' in capsys.readouterr().out


def test_s001_a_new_model_entry_is_reported_too(
    served: Served, places: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    served.answers["/m"] = Answer(b"weights")
    places.write(
        [], [entry("delta-model", served.url("/m"), "m.onnx", b"weights", new=True)]
    )
    with pytest.raises(FetchError) as raised:
        fetch(places.lock, places.archive, places.models)
    assert "delta-model" in str(raised.value)
    assert (places.models / "m.onnx").read_bytes() == b"weights"
    assert f'sha256 = "{digest(b"weights")}"' in capsys.readouterr().out


def test_s001_a_new_entry_whose_file_is_there_is_reported_without_a_request(
    served: Served, places: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    places.write([entry("alpha-src", served.url("/a"), "a.txt", b"kept", new=True)])
    kept = places.kept("alpha-src", "a.txt")
    kept.parent.mkdir(parents=True)
    kept.write_bytes(b"kept")
    with pytest.raises(FetchError):
        fetch(places.lock, places.archive, places.models)
    assert served.requests == []
    assert kept.read_bytes() == b"kept"
    assert f'sha256 = "{digest(b"kept")}"' in capsys.readouterr().out


def test_s001_a_download_cut_short_is_not_kept_or_reported_for_a_new_entry(
    served: Served, places: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    content = b"0123456789" * 1000
    served.answers["/a"] = Answer(content, cut_at=4000)
    places.write([entry("alpha-src", served.url("/a"), "a.txt", content, new=True)])
    with pytest.raises(FetchError) as raised:
        fetch(places.lock, places.archive, places.models)
    assert "alpha-src" in str(raised.value)
    assert not places.kept("alpha-src", "a.txt").exists()
    assert "sha256 =" not in capsys.readouterr().out


# --- A download that is not what is pinned --------------------------------------------------


@pytest.mark.parametrize("ident", ["bravo-src", "delta-model"])
def test_s001_a_download_of_another_checksum_stops_fetch_and_is_not_kept(
    served: Served, places: Places, ident: str
) -> None:
    serve_all(served, places)
    order = [*(i for i, *_ in SOURCES), MODEL[0]]
    _, _, file, content = next(s for s in (*SOURCES, MODEL) if s[0] == ident)
    other = content[:-1] + b"?"
    served.answers[f"/{file}"] = Answer(other)
    with pytest.raises(FetchError) as raised:
        fetch(places.lock, places.archive, places.models)
    message = str(raised.value)
    assert ident in message
    assert digest(content) in message, "the checksum expected"
    assert digest(other) in message, "the checksum found"
    assert not kept_path(places, ident).exists()
    # It stops there: what came before is kept, and nothing after is asked for.
    at = order.index(ident)
    files = [f for _, _, f, _ in (*SOURCES, MODEL)]
    assert served.requests == [f"/{f}" for f in files[: at + 1]]
    assert all(kept_path(places, i).is_file() for i in order[:at])
    assert not any(kept_path(places, i).exists() for i in order[at:])


@pytest.mark.parametrize(
    "answer", [Answer(b"no", status=404), Answer(b"x" * 9000, cut_at=10)]
)
def test_s001_a_download_that_fails_stops_fetch_and_is_not_kept(
    served: Served, places: Places, answer: Answer
) -> None:
    serve_all(served, places)
    served.answers["/bravo.bin"] = answer
    with pytest.raises(FetchError) as raised:
        fetch(places.lock, places.archive, places.models)
    assert "bravo-src" in str(raised.value)
    assert not kept_path(places, "bravo-src").exists()
    assert served.requests == ["/alpha.txt", "/bravo.bin"]


def test_s001_a_redirect_to_an_address_the_lock_could_not_name_is_not_followed(
    served: Served, places: Places, reached: list[object]
) -> None:
    served.answers["/a"] = Answer(
        b"", status=302, location="http://elsewhere.invalid/a"
    )
    places.write([entry("alpha-src", served.url("/a"), "a.txt", b"a")])
    with pytest.raises(FetchError) as raised:
        fetch(places.lock, places.archive, places.models)
    assert "alpha-src" in str(raised.value)
    assert served.requests == ["/a"]
    assert reached and not any("invalid" in str(address) for address in reached), (
        reached
    )
    assert not places.kept("alpha-src", "a.txt").parent.exists() or not list(
        places.kept("alpha-src", "a.txt").parent.iterdir()
    )


def test_s001_the_command_ends_with_status_1_and_names_the_source(
    served: Served, stood: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    serve_all(served, stood)
    served.answers["/bravo.bin"] = Answer(b"something else")
    assert main(["fetch"]) == 1
    printed = capsys.readouterr()
    assert "bravo-src" in printed.err
    assert digest(b"something else") in printed.err
    assert not kept_path(stood, "bravo-src").exists()
    assert lines_naming(printed.out, "alpha-src")


def test_s001_the_command_ends_with_status_1_for_a_faulty_lock(
    stood: Places, capsys: pytest.CaptureFixture[str]
) -> None:
    stood.write([good("echo-bad", version="..")])
    assert main(["fetch"]) == 1
    error = capsys.readouterr().err
    assert "echo-bad" in error and re.search(r"\bversion\b", error), error
