//! Statements 4 and 5: an attempt's capture is on disk before its row is, and where it
//! could not be written there is no row.

use std::fs;

use acceptance_02_2::{GAP, MINUTE, Rig, T0, attempt, part, traced, two_parts, value};
use contracts::{CaptureKind, PartSignals, Signals};
use rusqlite::types::Value;

fn text(value: &str) -> Value {
    Value::Text(value.to_owned())
}

#[test]
fn s004_an_attempt_whose_capture_is_not_on_disk_is_refused() {
    let mut rig = Rig::new();
    for (kind, file) in [
        (CaptureKind::Strokes, "2026/12/a.strokes.json"),
        (CaptureKind::Audio, "2026/12/b.flac"),
    ] {
        let mut made = traced(T0, file);
        made.capture_kind = Some(kind);
        let before = rig.tables();
        assert_eq!(rig.refused(&made, &two_parts()), "record.capture_missing");
        assert_eq!(rig.tables(), before);

        rig.put_capture(file);
        rig.record(&made, &two_parts());
        let stored = value(
            &rig.database(),
            "attempt",
            "capture_path",
            "attempt_id",
            &made.attempt_id,
        );
        assert_eq!(stored, text(file));
    }
    let _ = rig.assert_numbers_whole();
}

#[test]
fn s004_the_row_and_its_parts_hold_what_was_given() {
    let mut rig = Rig::new();
    rig.put_capture("2026/12/a.strokes.json");
    let mut made = traced(T0, "2026/12/a.strokes.json");
    made.loop_id = Some("the-loop".to_owned());
    made.signals.pauses = Some(contracts::CountMs { count: 2, ms: 700 });
    made.detail = Some(serde_json::json!({ "strokes": [1, 2] }));
    made.correct = Some(false);
    made.calibration_id = Some("the-calibration".to_owned());
    let mut first = part("char:你");
    first.signals = Some(PartSignals {
        thinking_ms: 10,
        working_ms: 20,
    });
    let mut second = part("char:好");
    second.score = None;
    second.correct = None;
    second.whole = false;
    rig.record(&made, &[first.clone(), second]);

    let connection = rig.database();
    let of = |column| {
        value(
            &connection,
            "attempt",
            column,
            "attempt_id",
            &made.attempt_id,
        )
    };
    assert_eq!(of("question_id"), text(&made.question_id));
    assert_eq!(of("try"), Value::Integer(1));
    assert_eq!(of("loop_id"), text("the-loop"));
    assert_eq!(of("context"), text("review"));
    assert_eq!(of("started_at"), Value::Integer(T0 - 1000));
    assert_eq!(of("answered_at"), Value::Integer(T0));
    assert_eq!(of("node_id"), text("word:你好:ni3hao3"));
    assert_eq!(of("skill"), text("write"));
    assert_eq!(of("exercise"), text("exercise"));
    assert_eq!(of("guess_chance"), Value::Real(0.25));
    assert_eq!(of("response"), Value::Null);
    assert_eq!(of("capture_kind"), text("strokes"));
    assert_eq!(of("score"), Value::Real(0.5));
    assert_eq!(of("correct"), Value::Integer(0));
    assert_eq!(of("scorer"), text("scorer"));
    assert_eq!(of("scorer_version"), text("1.0"));
    assert_eq!(of("content_version"), text("content-1"));
    assert_eq!(of("calibration_id"), text("the-calibration"));
    let json = |stored: Value| -> serde_json::Value {
        let Value::Text(stored) = stored else {
            panic!("JSON is kept as text: {stored:?}");
        };
        serde_json::from_str(&stored).expect("the column holds JSON")
    };
    assert_eq!(json(of("prompt")), made.prompt);
    assert_eq!(Some(json(of("detail"))), made.detail);
    let signals: Signals = serde_json::from_value(json(of("signals"))).expect("the signals");
    assert_eq!(signals, made.signals);

    let mut statement = connection
        .prepare(
            "SELECT ord, node_id, skill, score, correct, whole, signals FROM attempt_part
             WHERE attempt_id = ?1 ORDER BY ord",
        )
        .expect("the parts are read");
    let parts: Vec<[Value; 7]> = statement
        .query_map([&made.attempt_id], |row| {
            Ok([
                row.get(0)?,
                row.get(1)?,
                row.get(2)?,
                row.get(3)?,
                row.get(4)?,
                row.get(5)?,
                row.get(6)?,
            ])
        })
        .expect("the parts")
        .map(|row| row.expect("a part"))
        .collect();
    assert_eq!(parts.len(), 2);
    assert_eq!(
        parts[0][..6],
        [
            Value::Integer(0),
            text("char:你"),
            text("write"),
            Value::Real(0.75),
            Value::Integer(1),
            Value::Integer(1),
        ]
    );
    let held: PartSignals = serde_json::from_value(json(parts[0][6].clone())).expect("signals");
    assert_eq!(Some(held), first.signals);
    assert_eq!(
        parts[1],
        [
            Value::Integer(1),
            text("char:好"),
            text("write"),
            Value::Null,
            Value::Null,
            Value::Integer(0),
            Value::Null,
        ]
    );
}

#[test]
fn s004_a_response_is_kept_and_an_answer_with_no_capture_needs_none() {
    let mut rig = Rig::new();
    let mut choice = attempt(T0);
    choice.response = Some(serde_json::json!({ "chosen": 3 }));
    rig.record(&choice, &[]);
    let connection = rig.database();
    let of = |column| {
        value(
            &connection,
            "attempt",
            column,
            "attempt_id",
            &choice.attempt_id,
        )
    };
    let Value::Text(response) = of("response") else {
        panic!("the response is kept as text");
    };
    assert_eq!(
        serde_json::from_str::<serde_json::Value>(&response).ok(),
        choice.response
    );
    assert_eq!(of("capture_path"), Value::Null);
    assert_eq!(of("capture_kind"), Value::Null);
}

#[test]
fn s004_a_path_that_names_no_file_under_captures_is_refused() {
    let mut rig = Rig::new();
    let inside = rig.put_capture("2026/12/a.strokes.json");
    // A file of the profile that is outside `captures/`.
    fs::write(rig.folder.join("beside.strokes.json"), b"not a capture").expect("a file");
    let absolute = inside.to_str().expect("the path is text").to_owned();
    let refused = [
        absolute,
        "../beside.strokes.json".to_owned(),
        "2026/../../beside.strokes.json".to_owned(),
        "../user.db".to_owned(),
        "beside.strokes.json".to_owned(),
        "2026/12".to_owned(),
        String::new(),
    ];
    for path in refused {
        let before = rig.tables();
        let code = rig.refused(&traced(T0, &path), &two_parts());
        assert!(code.starts_with("record."), "{path:?}: {code}");
        assert_ne!(code, "record.duplicate", "{path:?}");
        assert_ne!(code, "record.database", "{path:?}");
        assert_eq!(rig.tables(), before, "{path:?}");
    }
    // The capture under its own path is taken.
    rig.record(&traced(T0, "2026/12/a.strokes.json"), &[]);
}

#[test]
fn s005_a_capture_that_could_not_be_written_leaves_no_row() {
    let mut rig = Rig::new();
    rig.record(&attempt(T0), &[]);
    let before = rig.tables();

    let captures = rig.folder.join("captures");
    Rig::set_mode(&captures, 0o555);
    assert!(
        fs::write(captures.join("lost.strokes.json"), b"a capture").is_err(),
        "the capture cannot be written"
    );
    // The answer that comes after it, and would have started a session.
    let lost = traced(T0 + 3 * GAP, "lost.strokes.json");
    assert_eq!(rig.refused(&lost, &two_parts()), "record.capture_missing");
    assert_eq!(rig.tables(), before);

    // An answer that needs no capture is still taken.
    rig.record(&attempt(T0 + MINUTE), &[]);
    let _ = rig.assert_numbers_whole();
}

#[test]
fn s005_where_captures_is_no_folder_no_row_appears() {
    let mut rig = Rig::new();
    let captures = rig.folder.join("captures");
    fs::remove_dir(&captures).expect("the empty folder is removed");
    fs::write(&captures, b"in the way").expect("a file takes its place");
    assert!(
        fs::write(captures.join("lost.flac"), b"a capture").is_err(),
        "the capture cannot be written"
    );
    let mut lost = traced(T0, "lost.flac");
    lost.capture_kind = Some(CaptureKind::Audio);
    let before = rig.tables();
    assert_eq!(rig.refused(&lost, &two_parts()), "record.capture_missing");
    assert_eq!(rig.tables(), before);
    assert_eq!(rig.count(), 0);
}
