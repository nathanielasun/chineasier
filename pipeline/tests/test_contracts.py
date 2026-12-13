"""The package's own tests of `contracts.py`: cases beside the acceptance tests of unit 00.b,
which the builder thought of and those tests do not hold. The speech service holds the same
tests of its own copy."""

import dataclasses
import json
import unicodedata

import pytest

from pipeline import contracts as c


def refused(call: object, *args: str) -> bool:
    assert callable(call)
    try:
        call(*args)
    except c.IdError:
        return True
    return False


def test_the_lists_agree_with_one_another() -> None:
    assert list(c.SKILLS_OF_KIND) == list(c.NODE_KINDS)
    for kind, skills in c.SKILLS_OF_KIND.items():
        assert list(skills) == [s for s in c.SKILLS if s in skills], kind
    in_families = [s for skills in c.FAMILIES.values() for s in skills]
    assert len(in_families) == len(set(in_families))
    assert [s for s in c.SKILLS if s not in in_families] == ["spell"]
    assert c.CONTAINMENT == c.NEEDS[:3]
    assert set(c.NEEDS) <= set(c.EDGES)
    for edge, (starts, ends) in c.EDGES.items():
        assert starts and ends and set(starts + ends) <= set(c.NODE_KINDS), edge


def test_form_alone_is_checked() -> None:
    radical = chr(0x2F00)  # a Kangxi radical, which NFC leaves as it is
    for text in [
        "char:a",
        "char::",
        f"char:{radical}",
        "comp:x",
        "word:a:ni3",
        "sound:zzz1",
    ]:
        assert str(c.parse_id(text)) == text
    assert c.parse_id("char::").key == ":"


def test_a_space_or_a_control_character_is_one_of_four_categories() -> None:
    # Every codepoint of Zs, Zl, Zp and Cc, as a character, among them the four that
    # `str.isspace` counts beyond Unicode's white space (U+001C to U+001F).
    every = [chr(code) for code in range(0x3001)]
    chosen = [
        ch for ch in every if unicodedata.category(ch) in ("Zs", "Zl", "Zp", "Cc")
    ]
    named = [0x1C, 0x1D, 0x1E, 0x1F, 0x85, 0x3000, 0x2028]
    assert {chr(code) for code in named} <= set(chosen)
    for ch in chosen:
        assert refused(c.parse_id, f"char:{ch}"), hex(ord(ch))
        assert refused(c.parse_piece, f"piece:{ch}:1"), hex(ord(ch))
    for ch in [
        chr(code) for code in (0x200B, 0xFEFF, 0x180E)
    ]:  # Cf, which shows little
        assert str(c.parse_id(f"char:{ch}")) == f"char:{ch}"


def test_no_id_holds_a_lone_surrogate() -> None:
    # Two surrogates side by side are still two codepoints of Cs in Python's text, and no
    # UTF-8. They are made with `chr`, since the Pythons here join a pair of escapes written
    # in one literal; `json.loads` joins an escaped pair into the one codepoint it stands for.
    pair = chr(0xD83D) + chr(0xDE00)
    assert len(pair) == 2
    for text in [
        f"word:{pair}:ni3",
        "word:好\udfff:hao3",
        "comp:\udbff",
        json.loads('"char:\\ud800"'),
    ]:
        assert refused(c.parse_id, text), ascii(text)
    assert refused(c.make_id, "word", f"{pair}:ni3")
    assert refused(c.parse_piece, f"piece:{pair}:1")
    assert str(c.parse_id(json.loads('"char:\\ud83d\\ude00"'))) == "char:\U0001f600"


def test_a_kind_is_one_of_the_seven() -> None:
    # The kind is checked before it is put in front of the key, so that a colon in it
    # cannot move the split: `word:你` and `ni3` would read as a word.
    assert refused(c.make_id, "word:你", "ni3")
    for kind in ["phrase", "passage", "piece", "Word", ""]:
        assert refused(c.make_id, kind, "x")
    assert c.make_id("word", "你:ni3") == c.word_id("你", "ni3")


def test_a_reading_goes_both_ways() -> None:
    for spaced in ["ni3", "nv3 er5", "zhong1 hua2 ren2 min2"]:
        assert c.spaced(c.unspaced(spaced)) == spaced
    for tone in "12345":
        assert c.parse_reading(f"ma{tone}") == (f"ma{tone}",)
    for text in ["", "ma", "ma0", "ma33", "lvv4", "v"]:
        assert refused(c.parse_reading, text), text
        assert refused(c.unspaced, text), text


def test_a_piece_names_its_character_as_a_char_does() -> None:
    assert c.parse_piece("piece:\U00020000:0.12.3") == ("\U00020000", "0.12.3")
    others = [
        " ",
        chr(0xF900),
        chr(0x3000),
    ]  # a space, a text not in NFC, a full-width space
    for text in [*(f"piece:{ch}:1" for ch in others), "piece:你::1", "piece::1"]:
        assert refused(c.parse_piece, text), repr(text)


def test_a_scorers_numbers_are_32_bits_wide() -> None:
    assert c.parse_scorer_version("4294967295.4294967295") == (2**32 - 1, 2**32 - 1)
    # A number too long for `int()` is refused as any malformed version is.
    for text in ["4294967296.0", "0.4294967296", "1" * 5000 + ".0"]:
        assert refused(c.parse_scorer_version, text), text[:20]


def test_each_development_path_is_one_name_under_data() -> None:
    paths = [
        c.DATA_SOURCES,
        c.DATA_WORK,
        c.DATA_ORDER_TSV,
        c.DATA_TEXTS,
        c.DATA_CLIPS,
        c.DATA_BUILD,
        c.DATA_SPEECH,
    ]
    names: set[str] = set()
    for path in paths:
        top, slash, name = path.partition("/")
        assert (top, slash) == ("data", "/"), path
        assert name != "" and "/" not in name and "\\" not in name, path
        names.add(name)
    assert len(names) == len(paths)


def test_an_error_is_what_the_crate_writes() -> None:
    # What the crate's `serde_json::to_string` writes of a `BoundaryError<()>`.
    written = '{"code":"speech.busy","message":"try later","detail":null}'
    assert json.loads(written) == c.boundary_error("speech.busy", "try later")
    detail = [1, {"k": "v"}]
    made = c.boundary_error(message="m", detail=detail, code="a.b")
    assert list(made) == ["code", "message", "detail"]
    assert made["detail"] is detail
    assert json.loads(json.dumps(made)) == made
    for code, message in [(True, "m"), ("a.b", ["m"]), ("a.b", {"m": 1})]:
        with pytest.raises(TypeError):
            c.boundary_error(code, message)  # type: ignore[arg-type]


def test_an_id_and_its_error_are_what_the_interface_gives() -> None:
    node = c.parse_id("word:你好:ni3hao3")
    with pytest.raises(dataclasses.FrozenInstanceError):
        node.kind = "char"  # type: ignore[misc]
    assert issubclass(c.IdError, ValueError)
    assert c.is_nfc(chr(0xE9)) and not c.is_nfc("e" + chr(0x301))
