"""Unit 00.b, the Python side: statements 1 to 8, 10 to 19, 21 and 25, put to `contracts.py`.

The tables of file 00 are read from the document by `tool/doctables.py`, and the cases of
statement 19 from `tool/cases.json`. Nothing of either is copied here, but for the cases
that statement 19 requires the table to hold, which `NAMED` lists.
"""

from __future__ import annotations

import json
import re
import string
import sys
from collections.abc import Callable
from functools import lru_cache
from pathlib import Path
from typing import Any

TOOL = Path(__file__).resolve().parents[1] / "tool"
sys.path.insert(0, str(TOOL))

import doctables  # noqa: E402
from pipeline import contracts as c  # noqa: E402


@lru_cache(maxsize=1)
def doc() -> dict[str, Any]:
    return doctables.read()


@lru_cache(maxsize=1)
def cases() -> list[dict[str, Any]]:
    return json.loads((TOOL / "cases.json").read_text(encoding="utf-8"))


def read(case: dict[str, Any]) -> dict[str, Any]:
    """What the reader of the case's kind gives for its text, or IdError."""
    reader, text = case["reader"], case["text"]
    if reader == "id":
        node = c.parse_id(text)
        return {
            "kind": node.kind,
            "key": node.key,
            "written": node.written,
            "reading": node.reading,
            "text": str(node),
        }
    if reader == "phrase":
        return {"code": c.parse_phrase_id(text)}
    if reader == "passage":
        return {"code": c.parse_passage_id(text)}
    if reader == "piece":
        character, path = c.parse_piece(text)
        return {"character": character, "path": path}
    if reader == "version":
        major, minor = c.parse_scorer_version(text)
        return {"major": major, "minor": minor}
    if reader == "spaced":
        unspaced = c.unspaced(text)
        return {
            "syllables": list(c.parse_reading(unspaced)),
            "unspaced": unspaced,
            "again": c.spaced(unspaced),
        }
    if reader == "reading":
        return {"syllables": list(c.parse_reading(text)), "spaced": c.spaced(text)}
    raise AssertionError(f"no reader of the kind {reader!r}")


def expected(case: dict[str, Any]) -> dict[str, Any]:
    reader = case["reader"]
    if reader == "id":
        return {k: case[k] for k in ("kind", "key", "written", "reading")} | {"text": case["text"]}
    if reader in ("phrase", "passage"):
        return {"code": case["text"].split(":", 1)[1]}
    if reader == "piece":
        return {"character": case["character"], "path": case["path"]}
    if reader == "version":
        return {"major": case["major"], "minor": case["minor"]}
    if reader == "spaced":
        return {
            "syllables": case["syllables"],
            "unspaced": case["unspaced"],
            "again": case["text"],
        }
    if reader == "reading":
        return {"syllables": case["syllables"], "spaced": case["spaced"]}
    return {}


def faults(chosen: list[dict[str, Any]]) -> list[str]:
    """Each case that is not given its verdict and its parts, one by one."""
    found: list[str] = []
    for case in chosen:
        try:
            got = read(case)
        except c.IdError:
            if case["ok"]:
                found.append(f"refused {case['text']!r}, which is well formed")
            continue
        if not case["ok"]:
            found.append(f"read {case['text']!r}, which is malformed, as {got}")
        elif got != expected(case):
            found.append(f"read {case['text']!r} as {got}, not {expected(case)}")
    return found


def of(statement: int, *readers: str) -> list[dict[str, Any]]:
    return [x for x in cases() if x["stmt"] == statement and (not readers or x["reader"] in readers)]


def ids_beside(statement: int) -> list[dict[str, Any]]:
    """The cases of a statement, with the well-formed IDs of statement 10 beside them."""
    return of(10, "id") + of(statement, "id")


def refuses(call: Callable[[], object]) -> bool:
    try:
        call()
    except c.IdError:
        return True
    return False


# --- Names -------------------------------------------------------------------------------


def test_s001_the_kinds_of_node_are_the_seven_of_section_2_1() -> None:
    assert c.NODE_KINDS == tuple(doc()["node_kinds"])
    assert len(c.NODE_KINDS) == 7


def test_s002_the_edges_are_the_twelve_of_section_3() -> None:
    edges = doc()["edges"]
    assert len(edges) == 12
    assert list(c.EDGES) == [e["edge"] for e in edges]
    for e in edges:
        assert c.EDGES[e["edge"]] == (tuple(e["from"]), tuple(e["to"])), e["edge"]
    assert c.EDGES["near"] == (("concept",), ("concept",))
    assert c.EDGES["means"] == (("word", "char", "comp"), ("concept",))


def test_s003_a_node_needs_what_it_reaches_through_six_edges() -> None:
    assert c.NEEDS == tuple(doc()["needs"])
    assert c.NEEDS == ("built_from", "spelled_with", "said_with", "uses", "made_of", "form_of")
    assert c.CONTAINMENT == tuple(doc()["containment"])
    assert c.CONTAINMENT == ("built_from", "spelled_with", "said_with")


def test_s004_the_skills_are_the_seven_of_section_4() -> None:
    assert c.SKILLS == tuple(doc()["skills"])
    assert len(c.SKILLS) == 7


def test_s005_the_three_families_are_reading_writing_and_oral() -> None:
    families = doc()["families"]
    assert [f["family"] for f in families] == ["reading", "writing", "oral"]
    assert list(c.FAMILIES) == ["reading", "writing", "oral"]
    for f in families:
        assert c.FAMILIES[f["family"]] == tuple(f["skills"]), f["family"]
    assert all("spell" not in skills for skills in c.FAMILIES.values())


def test_s006_the_most_that_a_kind_of_node_can_track() -> None:
    listed = doc()["skills_of_kind"]
    assert list(c.SKILLS_OF_KIND) == list(c.NODE_KINDS) == [e["kind"] for e in listed]
    for e in listed:
        assert c.SKILLS_OF_KIND[e["kind"]] == tuple(e["skills"]), e["kind"]
    assert c.SKILLS_OF_KIND["word"] == ("listen", "read", "read_aloud", "speak", "write")
    assert c.SKILLS_OF_KIND["char"] == ("read", "write", "assemble")
    assert c.SKILLS_OF_KIND["comp"] == ("read", "write")
    assert c.SKILLS_OF_KIND["sound"] == ("listen", "speak", "spell")
    assert c.SKILLS_OF_KIND["pattern"] == ("listen", "read")
    assert c.SKILLS_OF_KIND["concept"] == ()
    assert c.SKILLS_OF_KIND["domain"] == ()


def test_s007_an_attempts_context_is_one_of_seven() -> None:
    assert c.CONTEXTS == ("loop", "review", "cold", "diagnosis", "free", "reading", "practice")
    assert c.CAPTURE_KINDS == ("strokes", "audio")
    assert c.DEVICES == ("trackpad", "mouse", "keys")
    assert c.PROFILE_KINDS == ("learner", "guest", "simulated")
    assert c.PACES == ("careful", "natural", "single")


def test_s008_a_question_allows_three_tries() -> None:
    assert c.MAX_TRIES == 3
    assert type(c.MAX_TRIES) is int


# --- IDs ---------------------------------------------------------------------------------


def test_s010_a_well_formed_id_of_each_kind_is_read() -> None:
    named = [
        "char:好", "comp:氵", "comp:x0042", "word:你好:ni3hao3", "sound:hao3", "sound:nv3",
        "sound:de5", "sound:nar3", "concept:c000017", "pattern:g0012", "domain:food",
        "domain:physics.plasma", "word:长:zhang3",
    ]  # fmt: skip
    for text in named:
        node = c.parse_id(text)
        assert str(node) == text
        assert node.kind == text.split(":", 1)[0]
        assert node.key == text.split(":", 1)[1]
    assert c.parse_id("word:你好:ni3hao3").written == "你好"
    assert c.parse_id("word:你好:ni3hao3").reading == "ni3hao3"
    assert c.parse_id("char:好").written is None
    assert c.parse_id("char:好").reading is None
    assert c.parse_id("sound:hao3").written is None
    assert faults(of(10, "id")) == []


def test_s011_a_malformed_id_is_refused() -> None:
    assert faults(ids_beside(11)) == []
    lone = [
        "char:\ud800", "char:\udfff", "comp:\ud800", "comp:\udfff",
        "word:\ud83d:ni3", "piece:\udc00:1",
    ]  # fmt: skip
    for text in lone:
        for parse in (c.parse_id, c.parse_piece) if text.startswith("piece:") else (c.parse_id,):
            try:
                parse(text)
            except c.IdError:
                pass
            else:
                raise AssertionError(f"{text!r} is read by {parse.__name__}")
    for call in (
        lambda: c.parse_piece("piece:\udc00:1"),
        lambda: c.make_id("char", "\ud800"),
        lambda: c.make_id("comp", "\udfff"),
        lambda: c.word_id("\udc80", "ni3"),
        lambda: c.word_id("\ud83d", "ni3"),
    ):
        try:
            call()
        except c.IdError:
            pass
        else:
            raise AssertionError("a lone surrogate was made into an ID")


def test_s012_text_that_is_not_in_nfc_is_no_id() -> None:
    assert faults(ids_beside(12)) == []
    assert str(c.parse_id("char:\u8c48")) == "char:\u8c48"
    for text, answer in [
        ("好", True), ("", True), ("ni3", True), ("\u00e9", True), ("\u8c48", True), ("\u2f00", True),
        ("\uf900", False), ("e\u0301", False), ("\U0002f800", False), ("a\uf900b", False),
    ]:  # fmt: skip
        assert c.is_nfc(text) is answer, repr(text)


def test_s013_a_words_id_is_its_written_form_a_colon_and_its_reading() -> None:
    assert faults(ids_beside(13)) == []
    for text, written, reading in [
        ("word:你好:ni3hao3", "你好", "ni3hao3"),
        ("word:长:zhang3", "长", "zhang3"),
        ("word:你:ni3", "你", "ni3"),
    ]:
        node = c.parse_id(text)
        assert (node.kind, node.written, node.reading) == ("word", written, reading)
        assert node.key == f"{written}:{reading}"


def test_s014_a_reading_is_one_or_more_syllables_each_of_letters_and_a_tone() -> None:
    assert faults(ids_beside(14)) == []
    for case in of(14, "id"):
        reading = case["text"].rsplit(":", 1)[1]
        if case["ok"]:
            assert c.parse_reading(reading) == tuple(
                s for s in re.findall(r"[a-z]+[1-5]", reading)
            ), reading
        else:
            assert refuses(lambda r=reading: c.parse_reading(r)), reading  # type: ignore[misc]
    assert c.parse_reading("nv3") == ("nv3",)
    assert c.parse_reading("lv4") == ("lv4",)
    assert c.parse_reading("de5") == ("de5",)
    assert c.parse_reading("nar3") == ("nar3",)
    for letter in string.ascii_lowercase:
        syllable = f"{letter}v3"
        if letter in "nl":
            assert c.parse_reading(syllable) == (syllable,), syllable
            assert str(c.parse_id(f"sound:{syllable}")) == f"sound:{syllable}"
        else:
            assert refuses(lambda s=syllable: c.parse_reading(s)), syllable  # type: ignore[misc]
            assert refuses(lambda s=syllable: c.parse_id(f"sound:{s}")), syllable  # type: ignore[misc]
            assert refuses(lambda s=syllable: c.parse_id(f"word:你好:ni3{s}")), syllable  # type: ignore[misc]


def test_s015_a_reading_goes_between_its_two_notations() -> None:
    assert faults(of(15)) == []
    assert c.spaced("ni3hao3") == "ni3 hao3"
    assert c.unspaced("ni3 hao3") == "ni3hao3"
    assert c.spaced("ni3") == "ni3"
    assert c.unspaced("ni3") == "ni3"
    assert c.parse_reading("ni3hao3") == ("ni3", "hao3")
    for text in ["ni3  hao3", " ni3", "ni3 ", "n i3", "ni3hao3"]:
        assert refuses(lambda t=text: c.unspaced(t)), text  # type: ignore[misc]
    assert refuses(lambda: c.spaced("ni3 hao3"))
    assert refuses(lambda: c.spaced("ni3hao"))


def test_s016_a_sounds_id_is_one_syllable() -> None:
    assert str(c.parse_id("sound:nar3")) == "sound:nar3"
    assert c.parse_id("sound:nar3").key == "nar3"
    assert refuses(lambda: c.parse_id("sound:ni3hao3"))
    assert refuses(lambda: c.make_id("sound", "ni3hao3"))
    assert faults(of(10, "id") + of(16, "id")) == []


def test_s017_a_phrase_a_passage_and_a_piece_are_named_and_are_no_nodes() -> None:
    assert faults(of(10, "id") + of(17)) == []
    assert c.parse_piece("piece:你:1") == ("你", "1")
    assert c.parse_piece("piece:你:1.0") == ("你", "1.0")
    for text in ["phrase:p000123", "passage:t000123", "piece:你:1", "piece:你:1.0"]:
        assert refuses(lambda t=text: c.parse_id(t)), text  # type: ignore[misc]
    assert c.parse_phrase_id("phrase:p000123") == "p000123"
    assert c.parse_passage_id("passage:t000123") == "t000123"
    assert refuses(lambda: c.parse_phrase_id("passage:t000123"))
    assert refuses(lambda: c.parse_passage_id("phrase:p000123"))
    assert refuses(lambda: c.parse_piece("phrase:p000123"))
    assert refuses(lambda: c.make_id("phrase", "p000123"))


def test_s018_an_id_is_made_from_its_parts() -> None:
    for kind, key in [
        ("char", "好"), ("comp", "氵"), ("comp", "x0042"), ("sound", "hao3"), ("concept", "c000017"),
        ("pattern", "g0012"), ("domain", "physics.plasma"), ("word", "你好:ni3hao3"),
    ]:  # fmt: skip
        made = c.make_id(kind, key)
        assert made == c.parse_id(f"{kind}:{key}")
        assert (made.kind, made.key) == (kind, key)
        assert str(made) == f"{kind}:{key}"
        assert c.parse_id(str(made)) == made
    word = c.word_id("你好", "ni3hao3")
    assert word == c.parse_id("word:你好:ni3hao3")
    assert (word.kind, word.key, word.written, word.reading) == ("word", "你好:ni3hao3", "你好", "ni3hao3")
    assert str(word) == "word:你好:ni3hao3"
    assert str(c.word_id("长", "zhang3")) == "word:长:zhang3"
    for kind, key in [
        ("char", "好好"), ("char", ""), ("char", "好\n"), ("char", "\uf900"), ("comp", "x42"),
        ("concept", "c17"), ("concept", "c000017\n"), ("pattern", "g12"), ("domain", "Food"),
        ("domain", "a..b"), ("domain", "caf\u00e9"), ("sound", "ni3hao3"), ("sound", "ni"),
        ("word", "你好"), ("word", "你好:"), ("word", ":ni3"), ("phrase", "p000123"),
        ("Char", "好"), ("", "好"), ("char:", "好"),
    ]:  # fmt: skip
        assert refuses(lambda k=kind, v=key: c.make_id(k, v)), (kind, key)  # type: ignore[misc]
    for written, reading in [
        ("你:好", "ni3"), ("", "ni3"), ("你好", ""), ("你好", "ni3 hao3"), ("你好", "ni3hao"),
        ("你好", "Ni3hao3"), ("你 好", "ni3"), ("你\t好", "ni3"), ("\uf900", "qi3"),
    ]:  # fmt: skip
        assert refuses(lambda w=written, r=reading: c.word_id(w, r)), (written, reading)  # type: ignore[misc]


# Every case that statements 10 to 17 and 21 name: (reader, text, well formed).
NAMED: list[tuple[str, str, bool]] = [
    ("id", "char:好", True), ("id", "comp:氵", True), ("id", "comp:x0042", True),
    ("id", "word:你好:ni3hao3", True), ("id", "sound:hao3", True), ("id", "sound:nv3", True),
    ("id", "sound:de5", True), ("id", "sound:nar3", True), ("id", "concept:c000017", True),
    ("id", "pattern:g0012", True), ("id", "domain:food", True), ("id", "domain:physics.plasma", True),
    ("id", "word:长:zhang3", True),
    ("id", "phrase:p000123", False), ("id", "Char:好", False), ("id", ":好", False),
    ("id", "char:", False), ("id", "comp:x42", False), ("id", "comp:x00420", False),
    ("id", "comp:氵氵", False), ("id", "concept:c17", False), ("id", "concept:c0000017", False),
    ("id", "concept:x000017", False), ("id", "concept:c00001\uff17", False),
    ("id", "domain:a..b", False), ("id", "domain:.a", False), ("id", "domain:a.", False),
    ("id", "domain:Food", False), ("id", "domain:1a", False), ("id", "domain:a-b", False),
    ("id", "domain:a_b", False), ("id", "domain:caf\u00e9", False),
    ("id", "word:你 好:ni3hao3", False), ("id", "char:\t", False), ("id", "char:\n", False),
    ("id", "char:\u00a0", False), ("id", "char:\u3000", False),
    ("id", "char:\uf900", False), ("id", "word:\uf900:qi3", False),
    ("id", "comp: ", False), ("id", "comp:\t", False), ("id", "comp:\u3000", False),
    ("id", "comp:\uf900", False),
    ("id", "word:你好", False), ("id", "word::ni3", False), ("id", "word:你好:", False),
    ("id", "word:你:好:ni3", False),
    ("id", "sound:3", False), ("id", "sound:ni", False), ("id", "sound:ni0", False),
    ("id", "sound:ni6", False), ("id", "sound:Ni3", False), ("id", "sound:n\u00fc3", False),
    ("id", "sound:ni\uff13", False), ("id", "sound:xv1", False), ("id", "sound:v3", False),
    ("id", "sound:nvv3", False), ("id", "sound:ni3 hao3", False),
    ("id", "sound:ni3hao3", False),
    ("phrase", "phrase:p000123", True), ("passage", "passage:t000123", True),
    ("piece", "piece:你:1", True), ("piece", "piece:你:1.0", True),
    ("id", "piece:你:1", False), ("id", "piece:你:1.0", False), ("id", "passage:t000123", False),
    ("phrase", "phrase:p123", False), ("phrase", "phrase:t000123", False),
    ("passage", "passage:p000123", False), ("piece", "piece:你", False),
    ("piece", "piece:你好:1", False), ("piece", "piece:你:1..2", False),
    ("piece", "piece:你:.1", False), ("piece", "piece:你:a", False),
    ("spaced", "ni3 hao3", True), ("spaced", "ni3  hao3", False), ("spaced", " ni3", False),
    ("spaced", "ni3 ", False), ("spaced", "n i3", False), ("spaced", "ni3hao3", False),
    ("reading", "ni3hao3", True),
    ("version", "1.0", True), ("version", "0.3", True), ("version", "2.13", True),
    ("version", "1", False), ("version", "1.0.0", False), ("version", "1.x", False),
    ("version", ".5", False), ("version", "1.", False), ("version", "+1.0", False),
    ("version", "01.0", False), ("version", "1.00", False), ("version", "1_0.0", False),
    ("version", " 1.0", False), ("version", "1.\uff10", False),
]  # fmt: skip


def test_s019_rust_and_python_agree_on_every_case() -> None:
    held = {(x["reader"], x["text"]): x["ok"] for x in cases()}
    missing = [n for n in NAMED if held.get((n[0], n[1])) is not n[2]]
    assert missing == [], f"the table lacks or misjudges {missing}"
    assert len(held) == len(cases()), "the table holds one case twice"
    assert faults(cases()) == []


# --- Versions and files ------------------------------------------------------------------


def test_s021_a_scorers_version_is_a_major_and_a_minor_number() -> None:
    assert faults(of(21)) == []
    assert c.parse_scorer_version("1.0") == (1, 0)
    assert c.parse_scorer_version("0.3") == (0, 3)
    assert c.parse_scorer_version("2.13") == (2, 13)
    assert c.parse_scorer_version("2.13") > c.parse_scorer_version("2.9")
    assert c.parse_scorer_version("10.0") > c.parse_scorer_version("9.99")
    assert c.parse_scorer_version("1.10") > c.parse_scorer_version("1.9")


def test_s025_the_files_of_the_installed_program_are_named_as_section_8_names_them() -> None:
    names = {
        "CONTENT": "content", "CONTENT_NEW": "content.new", "CONTENT_OLD": "content.old",
        "CONTENT_DB": "content.db", "MEDIA": "media", "PROFILES": "profiles",
        "PROFILE_JSON": "profile.json", "USER_DB": "user.db", "CAPTURES": "captures",
        "SPEECH": "speech", "MODELS": "models", "INSTALLED_JSON": "installed.json",
        "PROOF_JSON": "proof.json", "SETTINGS_JSON": "settings.json", "RUN_LOCK": "run.lock",
    }  # fmt: skip
    for constant, text in names.items():
        assert getattr(c, constant) == text, constant


DEVELOPMENT = {
    "DATA_SOURCES": "data/sources", "DATA_WORK": "data/work", "DATA_ORDER_TSV": "data/order.tsv",
    "DATA_TEXTS": "data/texts", "DATA_CLIPS": "data/clips", "DATA_BUILD": "data/build",
    "DATA_SPEECH": "data/speech",
}  # fmt: skip


def test_s029_the_development_paths_of_section_8_are_named_once() -> None:
    for constant, text in DEVELOPMENT.items():
        assert getattr(c, constant) == text, constant
    assert list(DEVELOPMENT) == [n for n in vars(c) if n.startswith("DATA_")]


def test_s030_an_error_that_crosses_a_boundary_is_made_the_same_way_in_python() -> None:
    made = getattr(c, "boundary_error")("speech.busy", "try later")
    assert list(made) == ["code", "message", "detail"]
    assert made == {"code": "speech.busy", "message": "try later", "detail": None}
    assert json.dumps(made) == '{"code": "speech.busy", "message": "try later", "detail": null}'
    detail = {"holder": "install", "since_ms": 12}
    full = getattr(c, "boundary_error")("lock.taken", "waiting", detail)
    assert list(full) == ["code", "message", "detail"]
    assert full["detail"] == detail
    assert getattr(c, "boundary_error")("a.b", "m", detail=0)["detail"] == 0
    for bad in [(None, "m"), ("a.b", None), (1, "m"), ("a.b", 2), (b"a.b", "m"), ("a.b", b"m")]:
        try:
            getattr(c, "boundary_error")(*bad)
        except TypeError:
            continue
        raise AssertionError(f"{bad!r} is made")
    # the form of the code is not checked
    assert getattr(c, "boundary_error")("nodot", "")["code"] == "nodot"
