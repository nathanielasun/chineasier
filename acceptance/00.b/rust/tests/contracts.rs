//! Unit 00.b, the Rust side: statements 1 to 25 put to the crate `contracts`.
//!
//! The tables of file 00 are read from the document by `tool/doctables.py`, run as a
//! script, and the cases of statement 19 from `tool/cases.json`. No table is copied here.

use std::collections::BTreeSet;
use std::fmt::{Debug, Display};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::str::FromStr;

use contracts::installed;
use contracts::{
    BoundaryError, CaptureKind, Context, CountMs, Device, EdgeKind, Family, MAX_TRIES,
    MEDIA_ASSET, MEDIA_CAPTURE, Media, NodeId, NodeKind, Pace, PartSignals, PassageId, PhraseId,
    Piece, ProfileKind, Reading, ScorerVersion, Signals, Skill, audio_file, is_nfc, strokes_file,
    take_file, voice_check_file,
};
use serde::de::DeserializeOwned;
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

// --- What the tests read ---------------------------------------------------------------

fn tool(file: &str) -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../tool").join(file)
}

/// The tables of file 00, as `doctables.py` reads them.
fn doc() -> Value {
    let done = Command::new("python3")
        .arg(tool("doctables.py"))
        .output()
        .expect("python3 runs");
    assert!(done.status.success(), "doctables.py failed: {}", String::from_utf8_lossy(&done.stderr));
    serde_json::from_slice(&done.stdout).expect("doctables.py prints JSON")
}

fn cases() -> Vec<Value> {
    let text = std::fs::read_to_string(tool("cases.json")).expect("cases.json is there");
    serde_json::from_str(&text).expect("cases.json is JSON")
}

fn of(statement: u64, readers: &[&str]) -> Vec<Value> {
    cases()
        .into_iter()
        .filter(|case| case["stmt"] == statement)
        .filter(|case| readers.is_empty() || readers.contains(&case["reader"].as_str().unwrap()))
        .collect()
}

fn names(value: &Value) -> Vec<String> {
    value
        .as_array()
        .expect("a list")
        .iter()
        .map(|name| name.as_str().expect("a name").to_string())
        .collect()
}

fn strings(list: &[&str]) -> Vec<String> {
    list.iter().map(|name| (*name).to_string()).collect()
}

// --- The nine lists, put to one set of checks ------------------------------------------

trait Name: Copy + Debug + PartialEq + FromStr + Display + Serialize + DeserializeOwned + 'static {
    fn all() -> &'static [Self];
    fn text(self) -> String;
}

macro_rules! names {
    ($($kind:ty),+) => {$(
        impl Name for $kind {
            fn all() -> &'static [Self] {
                <$kind>::ALL
            }
            fn text(self) -> String {
                self.as_str().to_string()
            }
        }
    )+};
}
names!(NodeKind, EdgeKind, Skill, Family, Context, CaptureKind, Device, ProfileKind, Pace);

fn listed<T: Name>() -> Vec<String> {
    T::all().iter().map(|value| value.text()).collect()
}

const CONTEXTS: [&str; 7] = ["loop", "review", "cold", "diagnosis", "free", "reading", "practice"];
const CAPTURE_KINDS: [&str; 2] = ["strokes", "audio"];
const DEVICES: [&str; 3] = ["trackpad", "mouse", "keys"];
const PROFILE_KINDS: [&str; 3] = ["learner", "guest", "simulated"];
const PACES: [&str; 3] = ["careful", "natural", "single"];

fn skills_named(skills: &[Skill]) -> Vec<String> {
    skills.iter().map(|skill| skill.as_str().to_string()).collect()
}

fn kinds_named(kinds: &[NodeKind]) -> Vec<String> {
    kinds.iter().map(|kind| kind.as_str().to_string()).collect()
}

// --- Names ------------------------------------------------------------------------------

#[test]
fn s001_the_kinds_of_node_are_the_seven_of_section_2_1() {
    let expected = names(&doc()["node_kinds"]);
    assert_eq!(expected.len(), 7);
    assert_eq!(listed::<NodeKind>(), expected);
}

#[test]
fn s002_the_edges_are_the_twelve_of_section_3() {
    let doc = doc();
    let edges = doc["edges"].as_array().unwrap();
    assert_eq!(edges.len(), 12);
    let expected: Vec<String> = edges.iter().map(|e| e["edge"].as_str().unwrap().to_string()).collect();
    assert_eq!(listed::<EdgeKind>(), expected);
    assert_eq!(EdgeKind::ALL.len(), edges.len());
    for (kind, edge) in EdgeKind::ALL.iter().zip(edges) {
        assert_eq!(kinds_named(kind.from_kinds()), names(&edge["from"]), "from of {kind}");
        assert_eq!(kinds_named(kind.to_kinds()), names(&edge["to"]), "to of {kind}");
    }
    assert_eq!(kinds_named(EdgeKind::Near.from_kinds()), strings(&["concept"]));
    assert_eq!(kinds_named(EdgeKind::Near.to_kinds()), strings(&["concept"]));
    assert_eq!(kinds_named(EdgeKind::Means.from_kinds()), strings(&["word", "char", "comp"]));
    assert_eq!(kinds_named(EdgeKind::BuiltFrom.to_kinds()), strings(&["char", "comp"]));
}

#[test]
fn s003_a_node_needs_what_it_reaches_through_six_edges() {
    let doc = doc();
    let needs: Vec<String> = EdgeKind::NEEDS.iter().map(|e| e.as_str().to_string()).collect();
    let containment: Vec<String> = EdgeKind::CONTAINMENT.iter().map(|e| e.as_str().to_string()).collect();
    assert_eq!(needs, names(&doc["needs"]));
    assert_eq!(needs, strings(&["built_from", "spelled_with", "said_with", "uses", "made_of", "form_of"]));
    assert_eq!(containment, names(&doc["containment"]));
    assert_eq!(containment, strings(&["built_from", "spelled_with", "said_with"]));
}

#[test]
fn s004_the_skills_are_the_seven_of_section_4() {
    let expected = names(&doc()["skills"]);
    assert_eq!(expected.len(), 7);
    assert_eq!(listed::<Skill>(), expected);
}

#[test]
fn s005_the_three_families_are_reading_writing_and_oral() {
    let doc = doc();
    let families = doc["families"].as_array().unwrap();
    let expected: Vec<String> = families.iter().map(|f| f["family"].as_str().unwrap().to_string()).collect();
    assert_eq!(expected, strings(&["reading", "writing", "oral"]));
    assert_eq!(listed::<Family>(), expected);
    for (family, row) in Family::ALL.iter().zip(families) {
        assert_eq!(skills_named(family.skills()), names(&row["skills"]), "skills of {family}");
        for skill in family.skills() {
            assert_eq!(skill.family(), Some(*family), "family of {skill}");
        }
    }
    assert_eq!(Skill::Spell.family(), None);
    let in_a_family: BTreeSet<String> = families.iter().flat_map(|f| names(&f["skills"])).collect();
    for skill in Skill::ALL {
        if !in_a_family.contains(skill.as_str()) {
            assert_eq!(skill.family(), None, "{skill} belongs to no family");
            assert_eq!(*skill, Skill::Spell);
        }
    }
}

#[test]
fn s006_the_most_that_a_kind_of_node_can_track() {
    let doc = doc();
    let rows = doc["skills_of_kind"].as_array().unwrap();
    assert_eq!(rows.len(), 7);
    for (kind, row) in NodeKind::ALL.iter().zip(rows) {
        assert_eq!(kind.as_str(), row["kind"].as_str().unwrap());
        assert_eq!(skills_named(kind.skills()), names(&row["skills"]), "skills of {kind}");
    }
    assert_eq!(skills_named(NodeKind::Word.skills()), strings(&["listen", "read", "read_aloud", "speak", "write"]));
    assert_eq!(skills_named(NodeKind::Char.skills()), strings(&["read", "write", "assemble"]));
    assert_eq!(skills_named(NodeKind::Comp.skills()), strings(&["read", "write"]));
    assert_eq!(skills_named(NodeKind::Sound.skills()), strings(&["listen", "speak", "spell"]));
    assert_eq!(skills_named(NodeKind::Pattern.skills()), strings(&["listen", "read"]));
    assert!(NodeKind::Concept.skills().is_empty());
    assert!(NodeKind::Domain.skills().is_empty());
}

#[test]
fn s007_an_attempts_context_is_one_of_seven() {
    assert_eq!(listed::<Context>(), strings(&CONTEXTS));
    assert_eq!(listed::<CaptureKind>(), strings(&CAPTURE_KINDS));
    assert_eq!(listed::<Device>(), strings(&DEVICES));
    assert_eq!(listed::<ProfileKind>(), strings(&PROFILE_KINDS));
    assert_eq!(listed::<Pace>(), strings(&PACES));
}

#[test]
fn s008_a_question_allows_three_tries() {
    assert_eq!(MAX_TRIES, 3);
}

// --- One spelling ----------------------------------------------------------------------

fn capitalised(name: &str) -> String {
    let mut letters = name.chars();
    let first = letters.next().unwrap().to_uppercase().to_string();
    first + letters.as_str()
}

fn camel(name: &str) -> String {
    name.split('_').map(capitalised).collect()
}

fn one_spelling<T: Name>(expected: &[String], all_names: &BTreeSet<String>) {
    assert_eq!(listed::<T>(), expected, "the list");
    for name in expected {
        let value: T = name.parse().unwrap_or_else(|_| panic!("{name} is refused"));
        assert_eq!(value.text(), *name);
        assert_eq!(value.to_string(), *name, "Display");
        assert_eq!(serde_json::to_string(&value).unwrap(), format!("\"{name}\""), "JSON");
        let back: T = serde_json::from_str(&format!("\"{name}\"")).unwrap_or_else(|_| panic!("{name} is refused as JSON"));
        assert_eq!(back, value);
        assert!(T::all().contains(&value));
    }
    let mut refused: Vec<String> = vec![
        String::new(), " ".into(), "Listen".into(), "unknown".into(), "null".into(), "0".into(),
    ];
    for name in expected {
        refused.push(capitalised(name));
        refused.push(camel(name));
        refused.push(name.to_uppercase());
        refused.push(format!("{name} "));
        refused.push(format!(" {name}"));
        refused.push(format!("{name}\n"));
        refused.push(format!("{name}s"));
        refused.push(name[..name.len() - 1].to_string());
    }
    for other in all_names {
        if !expected.contains(other) {
            refused.push(other.clone());
        }
    }
    for text in refused {
        if expected.contains(&text) {
            continue;
        }
        assert!(text.parse::<T>().is_err(), "{text:?} is read as a name");
        let json = serde_json::to_string(&text).unwrap();
        assert!(serde_json::from_str::<T>(&json).is_err(), "{text:?} is read as a name in JSON");
    }
    assert!(serde_json::from_str::<T>("null").is_err());
    assert!(serde_json::from_str::<T>("0").is_err());
}

#[test]
fn s009_every_name_has_one_spelling_in_rust() {
    let doc = doc();
    let lists: Vec<Vec<String>> = vec![
        names(&doc["node_kinds"]),
        doc["edges"].as_array().unwrap().iter().map(|e| e["edge"].as_str().unwrap().to_string()).collect(),
        names(&doc["skills"]),
        doc["families"].as_array().unwrap().iter().map(|f| f["family"].as_str().unwrap().to_string()).collect(),
        strings(&CONTEXTS),
        strings(&CAPTURE_KINDS),
        strings(&DEVICES),
        strings(&PROFILE_KINDS),
        strings(&PACES),
    ];
    let everything: BTreeSet<String> = lists.iter().flatten().cloned().collect();
    one_spelling::<NodeKind>(&lists[0], &everything);
    one_spelling::<EdgeKind>(&lists[1], &everything);
    one_spelling::<Skill>(&lists[2], &everything);
    one_spelling::<Family>(&lists[3], &everything);
    one_spelling::<Context>(&lists[4], &everything);
    one_spelling::<CaptureKind>(&lists[5], &everything);
    one_spelling::<Device>(&lists[6], &everything);
    one_spelling::<ProfileKind>(&lists[7], &everything);
    one_spelling::<Pace>(&lists[8], &everything);
}

// --- IDs -------------------------------------------------------------------------------

fn syllables(reading: &Reading) -> Vec<String> {
    reading.syllables().iter().map(|s| s.as_str().to_string()).collect()
}

/// What the reader of the case's kind gives for its text, or None where it refuses.
fn read(case: &Value) -> Option<Value> {
    let text = case["text"].as_str().unwrap();
    match case["reader"].as_str().unwrap() {
        "id" => text.parse::<NodeId>().ok().map(|node| {
            json!({
                "kind": node.kind().as_str(),
                "key": node.key(),
                "written": node.written(),
                "reading": node.reading().map(|r| r.to_string()),
                "text": node.to_string(),
                "as_str": node.as_str(),
            })
        }),
        "phrase" => text.parse::<PhraseId>().ok().map(|id| {
            assert_eq!(id.as_str(), text, "the whole text");
            json!({"code": id.code()})
        }),
        "passage" => text.parse::<PassageId>().ok().map(|id| {
            assert_eq!(id.as_str(), text, "the whole text");
            json!({"code": id.code()})
        }),
        "piece" => text
            .parse::<Piece>()
            .ok()
            .map(|piece| json!({"character": piece.character().to_string(), "path": piece.path()})),
        "version" => text.parse::<ScorerVersion>().ok().map(|v| json!({"major": v.major, "minor": v.minor})),
        "spaced" => Reading::from_spaced(text).ok().map(|reading| {
            json!({"syllables": syllables(&reading), "unspaced": reading.to_string(), "again": reading.spaced()})
        }),
        "reading" => text
            .parse::<Reading>()
            .ok()
            .map(|reading| json!({"syllables": syllables(&reading), "spaced": reading.spaced()})),
        other => panic!("no reader of the kind {other}"),
    }
}

fn expected(case: &Value) -> Value {
    match case["reader"].as_str().unwrap() {
        "id" => json!({
            "kind": case["kind"], "key": case["key"], "written": case["written"],
            "reading": case["reading"], "text": case["text"], "as_str": case["text"],
        }),
        "phrase" | "passage" => json!({"code": case["text"].as_str().unwrap().split_once(':').unwrap().1}),
        "piece" => json!({"character": case["character"], "path": case["path"]}),
        "version" => json!({"major": case["major"], "minor": case["minor"]}),
        "spaced" => json!({"syllables": case["syllables"], "unspaced": case["unspaced"], "again": case["text"]}),
        "reading" => json!({"syllables": case["syllables"], "spaced": case["spaced"]}),
        _ => json!({}),
    }
}

/// Each case that is not given its verdict and its parts, one by one.
fn faults(chosen: &[Value]) -> Vec<String> {
    let mut found = Vec::new();
    for case in chosen {
        let text = case["text"].as_str().unwrap();
        match (read(case), case["ok"].as_bool().unwrap()) {
            (None, true) => found.push(format!("refused {text:?}, which is well formed")),
            (Some(got), false) => found.push(format!("read {text:?}, which is malformed, as {got}")),
            (Some(got), true) if got != expected(case) => {
                found.push(format!("read {text:?} as {got}, not {}", expected(case)));
            }
            _ => {}
        }
    }
    found
}

fn ids_beside(statement: u64) -> Vec<Value> {
    let mut chosen = of(10, &["id"]);
    chosen.extend(of(statement, &["id"]));
    chosen
}

fn node(text: &str) -> NodeId {
    text.parse().unwrap_or_else(|error| panic!("{text:?} is refused: {error}"))
}

#[test]
fn s010_a_well_formed_id_of_each_kind_is_read() {
    let named = [
        "char:好", "comp:氵", "comp:x0042", "word:你好:ni3hao3", "sound:hao3", "sound:nv3",
        "sound:de5", "sound:nar3", "concept:c000017", "pattern:g0012", "domain:food",
        "domain:physics.plasma", "word:长:zhang3",
    ];
    for text in named {
        let id = node(text);
        let (kind, key) = text.split_once(':').unwrap();
        assert_eq!(id.kind().as_str(), kind, "{text}");
        assert_eq!(id.key(), key, "{text}");
        assert_eq!(id.to_string(), text);
        assert_eq!(id.as_str(), text);
    }
    let word = node("word:你好:ni3hao3");
    assert_eq!(word.written(), Some("你好"));
    assert_eq!(word.reading().map(|r| r.to_string()), Some("ni3hao3".to_string()));
    assert_eq!(node("char:好").written(), None);
    assert!(node("char:好").reading().is_none());
    assert!(node("sound:hao3").written().is_none());
    assert_eq!(faults(&of(10, &["id"])), Vec::<String>::new());
}

#[test]
fn s011_a_malformed_id_is_refused() {
    assert_eq!(faults(&ids_beside(11)), Vec::<String>::new());
}

#[test]
fn s012_text_that_is_not_in_nfc_is_no_id() {
    assert_eq!(faults(&ids_beside(12)), Vec::<String>::new());
    assert_eq!(node("char:\u{8c48}").to_string(), "char:\u{8c48}");
    for (text, answer) in [
        ("好", true), ("", true), ("ni3", true), ("\u{e9}", true), ("\u{8c48}", true), ("\u{2f00}", true),
        ("\u{f900}", false), ("e\u{301}", false), ("\u{2f800}", false), ("a\u{f900}b", false),
    ] {
        assert_eq!(is_nfc(text), answer, "{text:?}");
    }
}

#[test]
fn s013_a_words_id_is_its_written_form_a_colon_and_its_reading() {
    assert_eq!(faults(&ids_beside(13)), Vec::<String>::new());
    for (text, written, reading) in [
        ("word:你好:ni3hao3", "你好", "ni3hao3"),
        ("word:长:zhang3", "长", "zhang3"),
        ("word:你:ni3", "你", "ni3"),
    ] {
        let id = node(text);
        assert_eq!(id.kind(), NodeKind::Word);
        assert_eq!(id.written(), Some(written));
        assert_eq!(id.reading().map(|r| r.to_string()), Some(reading.to_string()));
        assert_eq!(id.key(), format!("{written}:{reading}"));
    }
}

#[test]
fn s014_a_reading_is_one_or_more_syllables_each_of_letters_and_a_tone() {
    assert_eq!(faults(&ids_beside(14)), Vec::<String>::new());
    for case in of(14, &["id"]) {
        let text = case["text"].as_str().unwrap();
        let reading = text.rsplit_once(':').unwrap().1;
        match (reading.parse::<Reading>(), case["ok"].as_bool().unwrap()) {
            (Ok(parsed), true) => assert_eq!(parsed.to_string(), reading),
            (Err(_), false) => {}
            (Ok(_), false) => panic!("the reading {reading:?} is accepted"),
            (Err(_), true) => panic!("the reading {reading:?} is refused"),
        }
    }
    let reading: Reading = "ni3hao3".parse().unwrap();
    assert_eq!(syllables(&reading), strings(&["ni3", "hao3"]));
    let tones: Vec<u8> = reading.syllables().iter().map(|s| s.tone()).collect();
    assert_eq!(tones, vec![3, 3]);
    let one: Reading = "de5".parse().unwrap();
    assert_eq!(one.syllables()[0].tone(), 5);
    let long: Reading = "zhuang1".parse().unwrap();
    assert_eq!(long.syllables()[0].as_str(), "zhuang1");
    assert_eq!(long.syllables()[0].tone(), 1);
    for ok in ["nv3", "lv4", "nar3", "nve4"] {
        assert!(ok.parse::<Reading>().is_ok(), "{ok}");
    }
    for letter in 'a'..='z' {
        let syllable = format!("{letter}v3");
        if letter == 'n' || letter == 'l' {
            assert!(syllable.parse::<Reading>().is_ok(), "{syllable}");
            assert!(format!("sound:{syllable}").parse::<NodeId>().is_ok(), "{syllable}");
        } else {
            assert!(syllable.parse::<Reading>().is_err(), "{syllable} is a reading");
            assert!(format!("sound:{syllable}").parse::<NodeId>().is_err(), "sound:{syllable} is read");
            assert!(format!("word:你好:ni3{syllable}").parse::<NodeId>().is_err(), "{syllable} in a word");
        }
    }
}

#[test]
fn s015_a_reading_goes_between_its_two_notations() {
    assert_eq!(faults(&of(15, &[])), Vec::<String>::new());
    let id: Reading = "ni3hao3".parse().unwrap();
    assert_eq!(id.spaced(), "ni3 hao3");
    assert_eq!(id.to_string(), "ni3hao3");
    let data = Reading::from_spaced("ni3 hao3").unwrap();
    assert_eq!(data, id);
    assert_eq!(data.to_string(), "ni3hao3");
    assert_eq!(syllables(&data), strings(&["ni3", "hao3"]));
    assert_eq!(Reading::from_spaced("ni3").unwrap().spaced(), "ni3");
    for text in ["ni3  hao3", " ni3", "ni3 ", "n i3", "ni3hao3"] {
        assert!(Reading::from_spaced(text).is_err(), "{text:?} is read as data");
    }
    assert!("ni3 hao3".parse::<Reading>().is_err());
}

#[test]
fn s016_a_sounds_id_is_one_syllable() {
    let id = node("sound:nar3");
    assert_eq!(id.kind(), NodeKind::Sound);
    assert_eq!(id.key(), "nar3");
    assert!("sound:ni3hao3".parse::<NodeId>().is_err());
    assert!(NodeId::new(NodeKind::Sound, "ni3hao3").is_err());
    assert_eq!(faults(&[of(10, &["id"]), of(16, &["id"])].concat()), Vec::<String>::new());
}

#[test]
fn s017_a_phrase_a_passage_and_a_piece_are_named_and_are_no_nodes() {
    assert_eq!(faults(&[of(10, &["id"]), of(17, &[])].concat()), Vec::<String>::new());
    let piece: Piece = "piece:你:1".parse().unwrap();
    assert_eq!((piece.character(), piece.path()), ('你', "1"));
    let piece: Piece = "piece:你:1.0".parse().unwrap();
    assert_eq!((piece.character(), piece.path()), ('你', "1.0"));
    for text in ["phrase:p000123", "passage:t000123", "piece:你:1", "piece:你:1.0"] {
        assert!(text.parse::<NodeId>().is_err(), "{text} is read as a node");
    }
    let phrase: PhraseId = "phrase:p000123".parse().unwrap();
    assert_eq!((phrase.as_str(), phrase.code()), ("phrase:p000123", "p000123"));
    let passage: PassageId = "passage:t000123".parse().unwrap();
    assert_eq!((passage.as_str(), passage.code()), ("passage:t000123", "t000123"));
    assert!("passage:t000123".parse::<PhraseId>().is_err());
    assert!("phrase:p000123".parse::<PassageId>().is_err());
    assert!("phrase:p000123".parse::<Piece>().is_err());
}

#[test]
fn s018_an_id_is_made_from_its_parts() {
    for (kind, key) in [
        (NodeKind::Char, "好"), (NodeKind::Comp, "氵"), (NodeKind::Comp, "x0042"),
        (NodeKind::Sound, "hao3"), (NodeKind::Concept, "c000017"), (NodeKind::Pattern, "g0012"),
        (NodeKind::Domain, "physics.plasma"), (NodeKind::Word, "你好:ni3hao3"),
    ] {
        let made = NodeId::new(kind, key).unwrap_or_else(|e| panic!("{kind}:{key} is refused: {e}"));
        assert_eq!(made, node(&format!("{kind}:{key}")));
        assert_eq!((made.kind(), made.key()), (kind, key));
        assert_eq!(made.to_string(), format!("{kind}:{key}"));
        assert_eq!(node(&made.to_string()), made);
    }
    let reading: Reading = "ni3hao3".parse().unwrap();
    let word = NodeId::word("你好", &reading).unwrap();
    assert_eq!(word, node("word:你好:ni3hao3"));
    assert_eq!(word.to_string(), "word:你好:ni3hao3");
    assert_eq!(word.written(), Some("你好"));
    assert_eq!(word.reading().map(|r| r.to_string()), Some("ni3hao3".to_string()));
    let zhang: Reading = "zhang3".parse().unwrap();
    assert_eq!(NodeId::word("长", &zhang).unwrap().to_string(), "word:长:zhang3");
    for (kind, key) in [
        (NodeKind::Char, "好好"), (NodeKind::Char, ""), (NodeKind::Char, "好\n"), (NodeKind::Char, "\u{f900}"),
        (NodeKind::Comp, "x42"), (NodeKind::Concept, "c17"), (NodeKind::Concept, "c000017\n"),
        (NodeKind::Pattern, "g12"), (NodeKind::Domain, "Food"), (NodeKind::Domain, "a..b"),
        (NodeKind::Domain, "caf\u{e9}"), (NodeKind::Sound, "ni3hao3"), (NodeKind::Sound, "ni"),
        (NodeKind::Word, "你好"), (NodeKind::Word, "你好:"), (NodeKind::Word, ":ni3"),
    ] {
        assert!(NodeId::new(kind, key).is_err(), "{kind}:{key:?} is made");
    }
    for written in ["你:好", "", "你 好", "你\t好", "\u{f900}", "你\u{3000}好", "你\n"] {
        assert!(NodeId::word(written, &reading).is_err(), "the word {written:?} is made");
    }
}

#[test]
fn s019_rust_and_python_agree_on_every_case() {
    // The table of cases is the one the Python copies are put to; each case is given the
    // verdict and the parts that the table holds, so that the three agree.
    let all = cases();
    let unique: BTreeSet<(String, String)> = all
        .iter()
        .map(|c| (c["reader"].as_str().unwrap().to_string(), c["text"].as_str().unwrap().to_string()))
        .collect();
    assert_eq!(unique.len(), all.len(), "the table holds one case twice");
    assert_eq!(faults(&all), Vec::<String>::new());
}

// --- What crosses a boundary ------------------------------------------------------------

fn signals() -> Signals {
    Signals {
        prompt_ms: Some(0),
        first_action_ms: Some(1200),
        active_ms: None,
        total_ms: Some(5000),
        pauses: Some(CountMs { count: 2, ms: 900 }),
        changes: Some(1),
        undos: None,
        restarts: Some(0),
        replays: Some(3),
        interruptions: None,
        retakes: Some(1),
        device: Some(Device::Trackpad),
    }
}

fn empty_signals() -> Signals {
    Signals {
        prompt_ms: None,
        first_action_ms: None,
        active_ms: None,
        total_ms: None,
        pauses: None,
        changes: None,
        undos: None,
        restarts: None,
        replays: None,
        interruptions: None,
        retakes: None,
        device: None,
    }
}

#[test]
fn s020_the_signals_of_an_attempt_are_the_twelve_of_section_5_6() {
    let table = names(&doc()["signals"]);
    assert_eq!(table.len(), 12);
    let mut sorted = table.clone();
    sorted.sort();
    for held in [signals(), empty_signals()] {
        let value = serde_json::to_value(&held).unwrap();
        let object = value.as_object().expect("an object");
        let keys: Vec<String> = object.keys().cloned().collect();
        let mut keys_sorted = keys.clone();
        keys_sorted.sort();
        assert_eq!(keys_sorted, sorted, "the fields");
        let text = serde_json::to_string(&held).unwrap();
        assert_eq!(serde_json::from_str::<Signals>(&text).unwrap(), held, "read back");
        assert_eq!(serde_json::from_value::<Signals>(value.clone()).unwrap(), held);
    }
    let value = serde_json::to_value(signals()).unwrap();
    assert_eq!(value["prompt_ms"], json!(0));
    assert_eq!(value["first_action_ms"], json!(1200));
    assert_eq!(value["active_ms"], Value::Null);
    assert_eq!(value["pauses"], json!({"count": 2, "ms": 900}));
    assert_eq!(value["interruptions"], Value::Null);
    assert_eq!(value["device"], json!("trackpad"));
    let none = serde_json::to_value(empty_signals()).unwrap();
    for name in &table {
        assert_eq!(none[name], Value::Null, "{name}");
    }
    let both = Signals { interruptions: Some(CountMs { count: 1, ms: 40 }), device: Some(Device::Keys), ..signals() };
    let value = serde_json::to_value(&both).unwrap();
    assert_eq!(value["interruptions"], json!({"count": 1, "ms": 40}));
    assert_eq!(value["device"], json!("keys"));
    assert_eq!(serde_json::from_value::<Signals>(value).unwrap(), both);

    // A record that holds a field more is read, and the field is left aside.
    let plain = serde_json::to_value(signals()).unwrap();
    let mut more = plain.clone();
    more["extra"] = json!(1);
    assert_eq!(serde_json::from_value::<Signals>(more).unwrap(), signals(), "a field more");
    let mut more = plain.clone();
    more["pauses"]["extra"] = json!("x");
    assert_eq!(serde_json::from_value::<Signals>(more).unwrap(), signals(), "a field more in pauses");
    let both = Signals { interruptions: Some(CountMs { count: 1, ms: 40 }), ..signals() };
    let mut more = serde_json::to_value(&both).unwrap();
    more["interruptions"]["extra"] = json!(true);
    assert_eq!(serde_json::from_value::<Signals>(more).unwrap(), both, "a field more in interruptions");
    let count: CountMs = serde_json::from_value(json!({"count": 1, "ms": 2, "extra": 3})).unwrap();
    assert_eq!(count, CountMs { count: 1, ms: 2 });
    let part: PartSignals = serde_json::from_value(json!({"thinking_ms": 1, "working_ms": 2, "extra": 3})).unwrap();
    assert_eq!(part, PartSignals { thinking_ms: 1, working_ms: 2 });
    // A record lacking one of the twelve is refused.
    for name in &table {
        let mut lacking = plain.clone();
        lacking.as_object_mut().unwrap().remove(name);
        assert!(serde_json::from_value::<Signals>(lacking).is_err(), "lacking {name}");
    }

    // A record that is not whole numbers, or whose device is none of the three, is refused.
    let numbers = ["prompt_ms", "first_action_ms", "active_ms", "total_ms", "changes", "undos", "restarts", "replays", "retakes"];
    for field in numbers {
        for bad in [json!(1.5), json!(-1), json!("5")] {
            let mut value = serde_json::to_value(signals()).unwrap();
            value[field] = bad.clone();
            assert!(serde_json::from_value::<Signals>(value).is_err(), "{field} = {bad}");
        }
        let mut value = serde_json::to_value(signals()).unwrap();
        value[field] = json!(7);
        let read: Signals = serde_json::from_value(value).expect("a whole number is read");
        let again = serde_json::to_value(&read).unwrap();
        assert_eq!(again[field], json!(7), "{field}");
    }
    for field in ["pauses", "interruptions"] {
        for part in ["count", "ms"] {
            for bad in [json!(1.5), json!(-1)] {
                let mut value = serde_json::to_value(signals()).unwrap();
                value[field] = json!({"count": 1, "ms": 2});
                value[field][part] = bad.clone();
                assert!(serde_json::from_value::<Signals>(value).is_err(), "{field}.{part} = {bad}");
            }
        }
    }
    for bad in ["pen", "Trackpad", "", "TRACKPAD", "touch"] {
        let mut value = serde_json::to_value(signals()).unwrap();
        value["device"] = json!(bad);
        assert!(serde_json::from_value::<Signals>(value).is_err(), "device {bad:?}");
    }
    for ok in DEVICES {
        let mut value = serde_json::to_value(signals()).unwrap();
        value["device"] = json!(ok);
        assert!(serde_json::from_value::<Signals>(value).is_ok(), "device {ok}");
    }

    // The signals of a part.
    let part = PartSignals { thinking_ms: 410, working_ms: 2300 };
    let value = serde_json::to_value(part).unwrap();
    assert_eq!(value, json!({"thinking_ms": 410, "working_ms": 2300}));
    assert_eq!(serde_json::from_value::<PartSignals>(value).unwrap(), part);
    for field in ["thinking_ms", "working_ms"] {
        for bad in [json!(1.5), json!(-1)] {
            let mut value = json!({"thinking_ms": 1, "working_ms": 2});
            value[field] = bad.clone();
            assert!(serde_json::from_value::<PartSignals>(value).is_err(), "{field} = {bad}");
        }
    }
}

#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
struct Busy {
    holder: String,
    since_ms: u32,
}

#[test]
fn s022_an_error_that_crosses_a_boundary_has_a_code_a_message_and_a_detail() {
    let bare = BoundaryError::<Option<u32>> { code: "speech.busy".into(), message: "try later".into(), detail: None };
    let value = serde_json::to_value(&bare).unwrap();
    assert_eq!(value, json!({"code": "speech.busy", "message": "try later", "detail": null}));
    assert_eq!(value.as_object().unwrap().len(), 3);
    assert_eq!(serde_json::from_value::<BoundaryError<Option<u32>>>(value).unwrap(), bare);

    let unit = BoundaryError::<()> { code: "profile.missing".into(), message: "none".into(), detail: () };
    let value = serde_json::to_value(&unit).unwrap();
    assert_eq!(value, json!({"code": "profile.missing", "message": "none", "detail": null}));
    assert_eq!(serde_json::from_value::<BoundaryError<()>>(value).unwrap(), unit);

    let more: BoundaryError<Option<u32>> =
        serde_json::from_value(json!({"code": "a.b", "message": "m", "detail": null, "extra": 1})).unwrap();
    assert_eq!(more, BoundaryError { code: "a.b".into(), message: "m".into(), detail: None });

    let busy = Busy { holder: "install".into(), since_ms: 12 };
    let full = BoundaryError { code: "lock.taken".into(), message: "waiting".into(), detail: busy.clone() };
    let text = serde_json::to_string(&full).unwrap();
    let value: Value = serde_json::from_str(&text).unwrap();
    assert_eq!(value["detail"], json!({"holder": "install", "since_ms": 12}));
    let mut keys: Vec<&String> = value.as_object().unwrap().keys().collect();
    keys.sort();
    assert_eq!(keys, ["code", "detail", "message"]);
    let back: BoundaryError<Busy> = serde_json::from_str(&text).unwrap();
    assert_eq!(back, full);
    assert_eq!(back.detail, busy);
}

// --- Versions and files ------------------------------------------------------------------

#[test]
fn s021_a_scorers_version_is_a_major_and_a_minor_number() {
    assert_eq!(faults(&of(21, &[])), Vec::<String>::new());
    let read = |text: &str| -> ScorerVersion { text.parse().unwrap_or_else(|_| panic!("{text} is refused")) };
    assert_eq!((read("1.0").major, read("1.0").minor), (1, 0));
    assert_eq!((read("0.3").major, read("0.3").minor), (0, 3));
    assert_eq!((read("2.13").major, read("2.13").minor), (2, 13));
    assert!(read("2.13") > read("2.9"));
    assert!(read("10.0") > read("9.99"));
    assert!(read("1.10") > read("1.9"));
    assert!(read("0.3") < read("1.0"));
    assert_eq!(read("2.13"), read("2.13"));
    for text in ["1.0", "0.3", "2.13", "2.9", "0.0", "10.200"] {
        assert_eq!(read(text).to_string(), text, "written back");
    }
}

#[test]
fn s023_a_captures_file_is_named_from_its_attempt() {
    for id in ["a1", "0192f3a4-7c1e-7b52-9d3a-5e8f1a2b3c4d"] {
        assert_eq!(strokes_file(id), format!("{id}.strokes.json"));
        assert_eq!(audio_file(id), format!("{id}.flac"));
        assert_eq!(take_file(id, 1), format!("{id}.t1.flac"));
        assert_eq!(take_file(id, 2), format!("{id}.t2.flac"));
        assert_eq!(voice_check_file(id), format!("{id}.flac"));
    }
    assert_eq!(take_file("x", 3), "x.t3.flac");
}

#[test]
fn s024_media_is_asked_for_by_an_address_of_the_programs_own() {
    assert_eq!(MEDIA_ASSET, "media://localhost/asset/");
    assert_eq!(MEDIA_CAPTURE, "media://localhost/capture/");
    for id in ["a-1", "0192f3a4-7c1e-7b52-9d3a-5e8f1a2b3c4d"] {
        let asset = Media::Asset { asset_id: id.into() };
        assert_eq!(asset.url(), format!("media://localhost/asset/{id}"));
        assert_eq!(Media::parse(&asset.url()), Some(asset));
        let capture = Media::Capture { attempt_id: id.into() };
        assert_eq!(capture.url(), format!("media://localhost/capture/{id}"));
        assert_eq!(Media::parse(&capture.url()), Some(capture));
        for speed in ["0.75", "1.25", "0.5"] {
            let stretched = Media::Stretched { asset_id: id.into(), speed: speed.into() };
            assert_eq!(stretched.url(), format!("media://localhost/stretched/{id}/{speed}"));
            assert_eq!(Media::parse(&stretched.url()), Some(stretched));
        }
    }
    assert_eq!(
        Media::parse(&format!("{MEDIA_ASSET}x7")),
        Some(Media::Asset { asset_id: "x7".into() })
    );
    assert_eq!(
        Media::parse(&format!("{MEDIA_CAPTURE}x7")),
        Some(Media::Capture { attempt_id: "x7".into() })
    );
    for url in [
        "media://example/asset/a", "media://localhost.evil/asset/a", "http://localhost/asset/a",
        "https://localhost/asset/a", "file://localhost/asset/a", "media:/localhost/asset/a",
        "media://localhost/other/a", "media://localhost/file/a", "media://localhost/Asset/a",
        "media://localhost/asset/", "media://localhost/capture/", "media://localhost/stretched/",
        "media://localhost/stretched/a", "media://localhost/stretched/a/", "media://localhost/stretched//0.75",
        "media://localhost/asset/a/b", "media://localhost/capture/a/b", "media://localhost/stretched/a/0.75/x",
        "media://localhost//a", "media://localhost/asset", "media://localhost/", "media://localhost", "",
        "asset/a", "/asset/a",
    ] {
        assert_eq!(Media::parse(url), None, "{url:?} is read");
    }
}

#[test]
fn s025_the_files_of_the_installed_program_are_named_as_section_8_names_them() {
    let held = [
        (installed::CONTENT, "content"), (installed::CONTENT_NEW, "content.new"),
        (installed::CONTENT_OLD, "content.old"), (installed::CONTENT_DB, "content.db"),
        (installed::MEDIA, "media"), (installed::PROFILES, "profiles"),
        (installed::PROFILE_JSON, "profile.json"), (installed::USER_DB, "user.db"),
        (installed::CAPTURES, "captures"), (installed::SPEECH, "speech"),
        (installed::MODELS, "models"), (installed::INSTALLED_JSON, "installed.json"),
        (installed::PROOF_JSON, "proof.json"), (installed::SETTINGS_JSON, "settings.json"),
        (installed::RUN_LOCK, "run.lock"),
    ];
    for (constant, text) in held {
        assert_eq!(constant, text);
    }
}

#[test]
fn s029_the_development_paths_of_section_8_are_named_once() {
    use contracts::development;
    let held = [
        (development::SOURCES, "data/sources"), (development::WORK, "data/work"),
        (development::ORDER_TSV, "data/order.tsv"), (development::TEXTS, "data/texts"),
        (development::CLIPS, "data/clips"), (development::BUILD, "data/build"),
        (development::SPEECH, "data/speech"),
    ];
    for (constant, text) in held {
        assert_eq!(constant, text);
        assert!(!constant.starts_with('/') && !constant.ends_with('/') && !constant.contains('\\'));
    }
}

#[test]
fn s030_an_error_written_by_python_is_read_as_a_boundary_error() {
    // The text is what `json.dumps(boundary_error(...))` writes: three keys, in order.
    let with_none = r#"{"code": "speech.busy", "message": "try later", "detail": null}"#;
    let read: BoundaryError<Option<u32>> = serde_json::from_str(with_none).unwrap();
    assert_eq!(read, BoundaryError { code: "speech.busy".into(), message: "try later".into(), detail: None });
    let with_detail = r#"{"code": "lock.taken", "message": "waiting", "detail": {"holder": "install", "since_ms": 12}}"#;
    let read: BoundaryError<Busy> = serde_json::from_str(with_detail).unwrap();
    assert_eq!(read.detail, Busy { holder: "install".into(), since_ms: 12 });
    // And what the crate writes has the same three keys, in the same order.
    let text = serde_json::to_string(&read).unwrap();
    assert!(text.find("\"code\"").unwrap() < text.find("\"message\"").unwrap());
    assert!(text.find("\"message\"").unwrap() < text.find("\"detail\"").unwrap());
}

