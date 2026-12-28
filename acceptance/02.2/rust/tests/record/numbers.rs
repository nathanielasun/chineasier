//! Statement 3: one counter `seq` over every lasting table, with no gaps or repeats. The
//! `session` rows take its numbers, so the tests of when a session starts stand here.

use acceptance_02_2::{GAP, MINUTE, Rig, T0, attempt, part, traced, two_parts, value};
use learner::Recorded;
use rusqlite::types::Value;

/// The attempt's `session_id`.
fn session_of(rig: &Rig, attempt_id: &str) -> Value {
    value(
        &rig.database(),
        "attempt",
        "session_id",
        "attempt_id",
        attempt_id,
    )
}

/// Records an attempt at `at` and returns the session that it was stamped with.
fn session_at(rig: &mut Rig, at: i64) -> Value {
    let attempt = attempt(at);
    rig.record(&attempt, &[]);
    session_of(rig, &attempt.attempt_id)
}

fn sessions(rig: &Rig) -> usize {
    rig.tables()["session"].len()
}

#[test]
fn s003_every_row_takes_the_next_number() {
    let mut rig = Rig::new();
    let mut highest = 0;
    let times = [0, MINUTE, 2 * GAP, 2 * GAP + MINUTE, 5 * GAP];
    for (at, offset) in times.into_iter().enumerate() {
        if at == 3 {
            rig.open("content-2", "app-1");
        }
        let parts = if at % 2 == 0 { two_parts() } else { Vec::new() };
        let before = rig.count();
        let returned = rig.record(&attempt(T0 + offset), &parts);
        // No attempt is interpreted by this unit.
        assert_eq!(
            returned,
            Recorded {
                before: None,
                after: None,
                proved: false,
                follow_up: None,
            }
        );
        let now = rig.assert_numbers_whole();
        assert_eq!(rig.count(), usize::try_from(now).expect("small"));
        assert!(rig.count() > before, "rows are added");
        assert!(now > highest);
        highest = now;
    }
    let tables = rig.tables();
    assert_eq!(tables["attempt"].len(), 5);
    assert_eq!(tables["attempt_part"].len(), 6);
    assert_eq!(tables["session"].len(), 4);
}

#[test]
fn s003_the_count_goes_on_from_the_highest_number_in_any_table() {
    let mut rig = Rig::new();
    rig.record(&attempt(T0), &two_parts());
    for table in [
        "loop",
        "rescore",
        "rescore_part",
        "calibration",
        "event",
        "params",
    ] {
        rig.add_row(table, T0);
        let highest = rig.assert_numbers_whole();
        rig.record(&attempt(T0 + highest), &[part("char:好")]);
        assert_eq!(
            rig.assert_numbers_whole(),
            highest + 2,
            "after a row of {table}"
        );
    }
}

#[test]
fn s003_two_open_records_of_one_profile_share_the_count() {
    let mut rig = Rig::new();
    let mut other = rig.another("content-1", "app-1");
    for step in 0..3 {
        rig.record(&attempt(T0 + step * MINUTE), &two_parts());
        let next = attempt(T0 + step * MINUTE + 1000);
        rig.set_clock(next.answered_at);
        other
            .learner_record_attempt(next, two_parts())
            .expect("the attempt is recorded");
        let _ = rig.assert_numbers_whole();
    }
    assert_eq!(rig.tables()["attempt"].len(), 6);
}

#[test]
fn s003_a_write_that_is_refused_takes_no_number() {
    let mut rig = Rig::new();
    let first = attempt(T0);
    rig.record(&first, &two_parts());
    let highest = rig.assert_numbers_whole();

    assert_eq!(rig.refused(&first, &two_parts()), "record.duplicate");
    let missing = traced(T0 + 3 * GAP, "2026/12/none.strokes.json");
    assert_eq!(
        rig.refused(&missing, &two_parts()),
        "record.capture_missing"
    );

    rig.record(&attempt(T0 + 1000), &[]);
    assert_eq!(rig.assert_numbers_whole(), highest + 1);
}

#[test]
fn s003_a_part_that_cannot_be_written_takes_the_whole_attempt_with_it() {
    let mut rig = Rig::new();
    rig.record(&attempt(T0), &[]);
    let before = rig.tables();
    let highest = rig.assert_numbers_whole();

    // The database fails on the second part, after the rows before it.
    rig.database()
        .execute_batch(
            "CREATE TRIGGER fail_one_part BEFORE INSERT ON attempt_part
             WHEN NEW.node_id = 'char:好'
             BEGIN SELECT RAISE(ABORT, 'the test fails this write'); END",
        )
        .expect("the failure is set up");
    let lost = attempt(T0 + 3 * GAP);
    assert_eq!(rig.refused(&lost, &two_parts()), "record.database");
    assert_eq!(rig.tables(), before);

    rig.record(&lost, &[part("char:你")]);
    // A session, the attempt and its one part.
    assert_eq!(rig.assert_numbers_whole(), highest + 3);
}

#[test]
fn s003_a_database_that_cannot_be_written_refuses_the_answer_and_keeps_its_capture() {
    let mut rig = Rig::new();
    rig.record(&attempt(T0), &[]);
    let before = rig.tables();
    rig.close();

    let database = rig.folder.join("user.db");
    Rig::set_mode(&database, 0o444);
    rig.open("content-1", "app-1");
    let capture = rig.put_capture("2026/12/kept.strokes.json");
    let refused = traced(T0 + MINUTE, "2026/12/kept.strokes.json");
    assert_eq!(rig.refused(&refused, &two_parts()), "record.database");
    assert!(capture.is_file(), "the capture is left where it is");
    rig.close();

    Rig::set_mode(&database, 0o644);
    assert_eq!(rig.tables(), before);
    rig.open("content-1", "app-1");
    rig.record(&refused, &two_parts());
    let _ = rig.assert_numbers_whole();
}

#[test]
fn s003_the_first_row_of_a_profile_starts_a_session() {
    let mut rig = Rig::new();
    let first = attempt(T0);
    rig.record(&first, &[]);
    assert_eq!(sessions(&rig), 1);
    let connection = rig.database();
    let Value::Text(id) = session_of(&rig, &first.attempt_id) else {
        panic!("a session's ID is text");
    };
    let of = |column| value(&connection, "session", column, "session_id", &id);
    assert_eq!(of("started_at"), Value::Integer(T0));
    assert_eq!(of("content_version"), Value::Text("content-1".to_owned()));
    assert_eq!(of("app_version"), Value::Text("app-1".to_owned()));
    let of_attempt = value(
        &connection,
        "attempt",
        "content_version",
        "attempt_id",
        &first.attempt_id,
    );
    assert_eq!(of_attempt, Value::Text("content-1".to_owned()));
}

#[test]
fn s003_a_session_lasts_while_no_break_is_longer_than_the_gap() {
    let mut rig = Rig::new();
    let first = session_at(&mut rig, T0);
    // Twenty minutes apart, and in all longer than the gap.
    assert_eq!(session_at(&mut rig, T0 + 20 * MINUTE), first);
    assert_eq!(session_at(&mut rig, T0 + 40 * MINUTE), first);
    // A break of the gap exactly is not longer than it.
    assert_eq!(session_at(&mut rig, T0 + 40 * MINUTE + GAP), first);
    assert_eq!(sessions(&rig), 1);

    let later = T0 + 40 * MINUTE + 2 * GAP + 1;
    let second = session_at(&mut rig, later);
    assert_ne!(second, first);
    assert_eq!(sessions(&rig), 2);
    assert_eq!(session_at(&mut rig, later + MINUTE), second);
    let Value::Text(id) = second else {
        panic!("a session's ID is text");
    };
    assert_eq!(
        value(&rig.database(), "session", "started_at", "session_id", &id),
        Value::Integer(later)
    );
    let _ = rig.assert_numbers_whole();
}

#[test]
fn s003_a_profile_closed_and_opened_inside_the_gap_goes_on_in_its_session() {
    let mut rig = Rig::new();
    let first = session_at(&mut rig, T0);
    rig.open("content-1", "app-1");
    assert_eq!(session_at(&mut rig, T0 + 10 * MINUTE), first);
    assert_eq!(sessions(&rig), 1);

    rig.open("content-1", "app-1");
    assert_ne!(session_at(&mut rig, T0 + 10 * MINUTE + GAP + 1), first);
    assert_eq!(sessions(&rig), 2);
}

#[test]
fn s003_other_content_or_another_app_starts_a_session() {
    let mut rig = Rig::new();
    let first = session_at(&mut rig, T0);
    rig.open("content-2", "app-1");
    let second = session_at(&mut rig, T0 + MINUTE);
    assert_ne!(second, first);
    rig.open("content-2", "app-2");
    let third = session_at(&mut rig, T0 + 2 * MINUTE);
    assert_ne!(third, second);
    assert_eq!(session_at(&mut rig, T0 + 3 * MINUTE), third);
    assert_eq!(sessions(&rig), 3);
    let _ = rig.assert_numbers_whole();
}

#[test]
fn s003_a_row_the_program_writes_by_itself_keeps_no_session_going() {
    let mut rig = Rig::new();
    let first = session_at(&mut rig, T0);
    // A loop closed late and a rescore, in the middle of a long break.
    rig.add_row("event", T0 + 25 * MINUTE);
    rig.add_row("rescore", T0 + 25 * MINUTE);
    assert_ne!(session_at(&mut rig, T0 + 50 * MINUTE), first);
    assert_eq!(sessions(&rig), 2);
    let _ = rig.assert_numbers_whole();
}

/// Records an attempt that names a capture on disk, which the database is to refuse, and
/// holds the refusal's message to hold no path of it: the message may be shown to the
/// learner, and the web view never holds a file path (file 00 section 9).
fn refusal_holds_no_capture_path(rig: &mut Rig, at: i64) {
    let path = "2026/12/answer 好.strokes.json";
    let capture = rig.put_capture(path);
    let error = rig
        .try_record(&traced(at, path), &two_parts())
        .expect_err("the database refuses the write");
    assert_eq!(error.code, "record.database");
    assert!(
        !error.message.contains(path),
        "the message holds the capture's path {path:?}: {:?}",
        error.message
    );
    assert!(capture.is_file(), "the capture is left where it is");
}

#[test]
fn s003_a_refused_write_keeps_the_capture_and_holds_no_path_in_its_message() {
    let mut rig = Rig::new();
    rig.database()
        .execute_batch(
            "CREATE TRIGGER fail_one_part BEFORE INSERT ON attempt_part
             WHEN NEW.node_id = 'char:好'
             BEGIN SELECT RAISE(ABORT, 'the test fails this write'); END",
        )
        .expect("the failure is set up");
    refusal_holds_no_capture_path(&mut rig, T0);
}

#[test]
fn s003_a_database_held_by_another_writer_is_refused_with_no_path_in_its_message() {
    let mut rig = Rig::new();
    let other = rig.database();
    other
        .execute_batch("BEGIN EXCLUSIVE")
        .expect("another writer holds the database");
    refusal_holds_no_capture_path(&mut rig, T0);
    other.execute_batch("ROLLBACK").expect("it lets go");
}

/// A learner's row written 25 minutes after an attempt keeps the session going for an
/// attempt 25 minutes after it, which is 50 minutes after the first one.
fn keeps_the_session_going(row: impl FnOnce(&Rig, i64)) {
    let mut rig = Rig::new();
    let first = session_at(&mut rig, T0);
    row(&rig, T0 + 25 * MINUTE);
    assert_eq!(session_at(&mut rig, T0 + 50 * MINUTE), first);
    assert_eq!(sessions(&rig), 1);
    let _ = rig.assert_numbers_whole();
}

#[test]
fn s003_a_loop_that_the_learner_began_keeps_a_session_going() {
    keeps_the_session_going(|rig, at| rig.add_row("loop", at));
}

#[test]
fn s003_an_event_of_the_learners_own_keeps_a_session_going() {
    keeps_the_session_going(|rig, at| rig.add_event("looked", at));
}
