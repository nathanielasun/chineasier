//! The crate's own tests: cases beside the acceptance tests of unit 00.b, which the builder
//! thought of and those tests do not hold.

use std::collections::BTreeSet;
use std::str::FromStr;

use contracts::{
    BoundaryError, CountMs, Device, EdgeKind, Family, IdError, Media, NodeId, NodeKind,
    PartSignals, PassageId, PhraseId, Piece, Reading, ScorerVersion, Signals, Skill, development,
    take_file,
};
use serde_json::{Value, json};

// --- The lists ----------------------------------------------------------------------------

fn texts<T: Copy>(values: &[T], as_str: fn(T) -> &'static str) -> Vec<&'static str> {
    values.iter().map(|&value| as_str(value)).collect()
}

#[test]
fn each_list_names_each_value_once() {
    for names in [
        texts(NodeKind::ALL, NodeKind::as_str),
        texts(EdgeKind::ALL, EdgeKind::as_str),
        texts(Skill::ALL, Skill::as_str),
        texts(Family::ALL, Family::as_str),
    ] {
        let unique: BTreeSet<&str> = names.iter().copied().collect();
        assert_eq!(unique.len(), names.len(), "{names:?}");
    }
}

#[test]
fn the_lists_agree_with_one_another() {
    // Containment is the first three of what a node needs.
    assert_eq!(&EdgeKind::NEEDS[..3], EdgeKind::CONTAINMENT);
    for edge in EdgeKind::ALL {
        assert!(
            !edge.from_kinds().is_empty() && !edge.to_kinds().is_empty(),
            "{edge}"
        );
    }
    // A skill is in one family at most, and `spell` in none.
    let mut seen = BTreeSet::new();
    for family in Family::ALL {
        for skill in family.skills() {
            assert!(seen.insert(*skill), "{skill} is in two families");
        }
    }
    let unfamilied: Vec<Skill> = Skill::ALL
        .iter()
        .copied()
        .filter(|s| s.family().is_none())
        .collect();
    assert_eq!(unfamilied, vec![Skill::Spell]);
    // What a kind tracks is in the order of the skills, and every skill is tracked somewhere.
    let mut tracked = BTreeSet::new();
    for kind in NodeKind::ALL {
        let order: Vec<usize> = kind
            .skills()
            .iter()
            .map(|skill| Skill::ALL.iter().position(|s| s == skill).unwrap())
            .collect();
        assert!(order.windows(2).all(|pair| pair[0] < pair[1]), "{kind}");
        tracked.extend(kind.skills().iter().copied());
    }
    assert_eq!(tracked.len(), Skill::ALL.len());
}

#[test]
fn a_name_is_read_from_its_text_and_from_nothing_else() {
    // Serde's derive would also read a unit variant written as a map of one key.
    for json in [
        r#"{"char":null}"#,
        r#"["char"]"#,
        "true",
        "null",
        "0",
        r#""""#,
        r#""char ""#,
    ] {
        assert!(serde_json::from_str::<NodeKind>(json).is_err(), "{json}");
    }
    assert_eq!(
        serde_json::from_str::<NodeKind>(r#""char""#).unwrap(),
        NodeKind::Char
    );
    let refused = Skill::from_str("Listen").unwrap_err();
    assert_eq!(refused.to_string(), r#""Listen" is not a skill"#);
}

// --- IDs ----------------------------------------------------------------------------------

fn read(text: &str) -> NodeId {
    text.parse()
        .unwrap_or_else(|error: IdError| panic!("{error}"))
}

#[test]
fn form_alone_is_checked() {
    // A character is any one codepoint that is not a space or a control character: no
    // script is asked for, and a colon is a character like any other.
    for text in [
        "char:a",
        "char::",
        "char:\u{2f00}",
        "comp:x",
        "comp:a",
        "word:a:ni3",
        "sound:zzz1",
    ] {
        assert_eq!(read(text).as_str(), text);
    }
    assert_eq!(read("char::").key(), ":");
    assert_eq!(read("domain:a1.b").key(), "a1.b");
}

#[test]
fn a_space_or_a_control_character_is_one_of_four_categories() {
    // Zs, Zl, Zp and Cc: every codepoint of them, as a character.
    let spaces = [
        0x20, 0xa0, 0x1680, 0x2000, 0x2001, 0x2002, 0x2003, 0x2004, 0x2005, 0x2006, 0x2007, 0x2008,
        0x2009, 0x200a, 0x202f, 0x205f, 0x3000, 0x2028, 0x2029,
    ];
    let controls = (0x00..=0x1f).chain(0x7f..=0x9f);
    for code in spaces.into_iter().chain(controls) {
        let c = char::from_u32(code).unwrap();
        assert!(
            format!("char:{c}").parse::<NodeId>().is_err(),
            "U+{code:04X}"
        );
        assert!(
            format!("piece:{c}:1").parse::<Piece>().is_err(),
            "U+{code:04X}"
        );
    }
    // A format character is none of them, however little it shows.
    for code in [0x200b, 0xfeff, 0x180e] {
        let c = char::from_u32(code).unwrap();
        assert!(
            format!("char:{c}").parse::<NodeId>().is_ok(),
            "U+{code:04X}"
        );
    }
}

#[test]
fn an_id_made_from_its_parts_is_the_id_read() {
    let made = NodeId::new(NodeKind::Word, "女儿:nv3er5").unwrap();
    let again = read("word:女儿:nv3er5");
    assert_eq!(made, again);
    assert_eq!(made.cmp(&again), std::cmp::Ordering::Equal);
    let reading = made.reading().unwrap();
    assert_eq!(reading.spaced(), "nv3 er5");
    assert_eq!(NodeId::word("女儿", &reading).unwrap(), made);
    for text in [
        "char:好",
        "comp:x0042",
        "concept:c000017",
        "pattern:g0012",
        "domain:food",
        "sound:hao3",
    ] {
        assert_eq!(read(text).written(), None, "{text}");
        assert!(read(text).reading().is_none(), "{text}");
    }
    assert!(NodeId::word("你", &"ni3".parse().unwrap()).is_ok());
    assert!(
        NodeId::word("你\u{301}", &"ni3".parse().unwrap()).is_ok(),
        "a combining mark after 你 is in NFC"
    );
    assert!(
        NodeId::word("e\u{301}", &"ni3".parse().unwrap()).is_err(),
        "é decomposed is not in NFC"
    );
}

#[test]
fn every_tone_is_read() {
    for tone in 1..=5u8 {
        let reading: Reading = format!("ma{tone}").parse().unwrap();
        assert_eq!(reading.syllables()[0].tone(), tone);
    }
    let long: Reading = "zhong1hua2ren2min2gong4he2guo2".parse().unwrap();
    assert_eq!(long.syllables().len(), 7);
    assert_eq!(Reading::from_spaced(&long.spaced()).unwrap(), long);
    for refused in ["ma", "ma0", "ma6", "ma33", "3ma", "lvv4", "nv", "v"] {
        assert!(refused.parse::<Reading>().is_err(), "{refused}");
    }
}

#[test]
fn a_piece_names_its_character_as_a_char_does() {
    let piece: Piece = "piece:\u{20000}:0.12.3".parse().unwrap();
    assert_eq!((piece.character(), piece.path()), ('\u{20000}', "0.12.3"));
    assert_eq!(piece.to_string(), "piece:\u{20000}:0.12.3");
    for refused in [
        "piece: :1",
        "piece:\u{f900}:1",
        "piece:\u{3000}:1",
        "piece:你:1.",
        "piece:你::1",
    ] {
        assert!(refused.parse::<Piece>().is_err(), "{refused:?}");
    }
}

#[test]
fn a_phrase_and_a_passage_are_written_back() {
    let phrase: PhraseId = "phrase:p000000".parse().unwrap();
    assert_eq!(
        (phrase.to_string(), phrase.code()),
        ("phrase:p000000".to_string(), "p000000")
    );
    let passage: PassageId = "passage:t999999".parse().unwrap();
    assert_eq!(
        (passage.to_string(), passage.code()),
        ("passage:t999999".to_string(), "t999999")
    );
}

// --- What crosses a boundary ---------------------------------------------------------------

fn record() -> Value {
    json!({
        "prompt_ms": 0, "first_action_ms": 1, "active_ms": null, "total_ms": 3,
        "pauses": {"count": 1, "ms": 2}, "changes": null, "undos": 0, "restarts": 0,
        "replays": 0, "interruptions": null, "retakes": 0, "device": "mouse",
    })
}

#[test]
fn a_record_of_signals_has_each_of_its_fields_and_leaves_a_field_more_aside() {
    let read: Signals = serde_json::from_value(record()).unwrap();
    assert_eq!(read.device, Some(Device::Mouse));
    assert_eq!(serde_json::to_value(&read).unwrap(), record());
    for field in record().as_object().unwrap().keys() {
        let mut lacking = record();
        lacking.as_object_mut().unwrap().remove(field);
        assert!(
            serde_json::from_value::<Signals>(lacking).is_err(),
            "without {field}"
        );
    }
    // A field more is left aside whatever it holds, even a value that no signal could
    // hold under a name that differs from a signal's by its case, and is not written back.
    let mut more = record();
    more["pressure"] = json!({"mean": [1, 2]});
    more["Device"] = json!("pen");
    let read_more: Signals = serde_json::from_value(more).unwrap();
    assert_eq!(read_more, read);
    assert_eq!(serde_json::to_value(&read_more).unwrap(), record());
    assert!(serde_json::from_value::<CountMs>(json!({"count": 1})).is_err());
    assert_eq!(
        serde_json::from_value::<CountMs>(json!({"count": 1, "ms": 2, "extra": 0})).unwrap(),
        CountMs { count: 1, ms: 2 }
    );
    assert!(serde_json::from_value::<PartSignals>(json!({"thinking_ms": 1})).is_err());
    assert_eq!(
        serde_json::from_value::<PartSignals>(json!({"thinking_ms": 1, "working_ms": 2, "x": 3}))
            .unwrap(),
        PartSignals {
            thinking_ms: 1,
            working_ms: 2
        }
    );
}

#[test]
fn a_whole_number_of_a_signal_is_32_bits_wide() {
    let mut largest = record();
    largest["total_ms"] = json!(u32::MAX);
    assert!(serde_json::from_value::<Signals>(largest).is_ok());
    let mut wider = record();
    wider["total_ms"] = json!(u64::from(u32::MAX) + 1);
    assert!(serde_json::from_value::<Signals>(wider).is_err());
}

#[test]
fn an_error_holds_its_three_fields_and_leaves_a_field_more_aside() {
    let more = json!({"code": "a.b", "message": "m", "detail": null, "extra": {"x": 1}});
    let read: BoundaryError<()> = serde_json::from_value(more).unwrap();
    assert_eq!(
        read,
        BoundaryError {
            code: "a.b".into(),
            message: "m".into(),
            detail: ()
        }
    );
    assert_eq!(
        serde_json::to_value(&read).unwrap(),
        json!({"code": "a.b", "message": "m", "detail": null})
    );
}

#[test]
fn a_scorers_numbers_are_32_bits_wide() {
    assert_eq!(
        "4294967295.4294967295".parse::<ScorerVersion>().unwrap(),
        ScorerVersion {
            major: u32::MAX,
            minor: u32::MAX
        }
    );
    for refused in ["4294967296.0", "0.4294967296", "99999999999.0"] {
        assert!(refused.parse::<ScorerVersion>().is_err(), "{refused}");
    }
    let mut versions: Vec<ScorerVersion> = ["1.0", "0.10", "0.9", "0.0"]
        .iter()
        .map(|t| t.parse().unwrap())
        .collect();
    versions.sort();
    let written: Vec<String> = versions.iter().map(ToString::to_string).collect();
    assert_eq!(written, ["0.0", "0.9", "0.10", "1.0"]);
}

#[test]
fn a_media_address_is_read_back() {
    let stretched = Media::parse("media://localhost/stretched/ab.cd/0.75").unwrap();
    assert_eq!(
        stretched,
        Media::Stretched {
            asset_id: "ab.cd".into(),
            speed: "0.75".into()
        }
    );
    assert_eq!(Media::parse("media://localhost/capture/x/"), None);
    assert_eq!(Media::parse("media://LOCALHOST/asset/x"), None);
    assert_eq!(take_file("a", 10), "a.t10.flac");
}

#[test]
fn each_development_path_is_one_name_under_data() {
    let paths = [
        development::SOURCES,
        development::WORK,
        development::ORDER_TSV,
        development::TEXTS,
        development::CLIPS,
        development::BUILD,
        development::SPEECH,
    ];
    let names: BTreeSet<&str> = paths
        .iter()
        .map(|path| {
            let (top, name) = path.split_once('/').unwrap();
            assert_eq!(top, "data", "{path}");
            assert!(!name.is_empty() && !name.contains(['/', '\\']), "{path}");
            name
        })
        .collect();
    assert_eq!(names.len(), paths.len());
}
