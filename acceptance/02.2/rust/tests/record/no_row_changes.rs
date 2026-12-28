//! Statements 1 and 2: no lasting row is updated or deleted, and an attempt is written
//! once.

use acceptance_02_2::{GAP, LASTING, MINUTE, Rig, T0, attempt, part, rows, traced, two_parts};
use rusqlite::Connection;

/// The key that names a row of each lasting table, apart from `seq`.
const KEYS: [(&str, &str); 9] = [
    ("session", "session_id"),
    ("loop", "loop_id"),
    ("attempt", "attempt_id"),
    ("attempt_part", "attempt_id"),
    ("rescore", "rescore_id"),
    ("rescore_part", "rescore_id"),
    ("calibration", "calibration_id"),
    ("event", "event_id"),
    ("params", "params_id"),
];

/// A record with a row in every lasting table: the sessions, attempts and parts written by
/// the program, and the other rows as later units will write them.
fn full() -> Rig {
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
    }
    for (table, rows) in rig.tables() {
        assert!(!rows.is_empty(), "{table} has a row");
    }
    rig
}

fn refuses(connection: &Connection, statement: &str) {
    assert!(
        connection.execute_batch(statement).is_err(),
        "the database takes: {statement}"
    );
}

fn refuses_update_and_delete(connection: &Connection, table: &str) {
    let before = rows(connection, table);
    let key = KEYS
        .iter()
        .find(|(name, _)| *name == table)
        .expect("a table")
        .1;
    refuses(
        connection,
        &format!("UPDATE \"{table}\" SET seq = seq + 1000"),
    );
    refuses(
        connection,
        &format!("UPDATE \"{table}\" SET \"{key}\" = 'other'"),
    );
    refuses(connection, &format!("UPDATE \"{table}\" SET seq = seq"));
    refuses(connection, &format!("DELETE FROM \"{table}\""));
    refuses(
        connection,
        &format!("DELETE FROM \"{table}\" WHERE seq = (SELECT MIN(seq) FROM \"{table}\")"),
    );
    assert_eq!(rows(connection, table), before, "{table}");
}

#[test]
fn s001_no_row_of_any_lasting_table_can_be_updated_or_deleted() {
    let rig = full();
    let connection = rig.database();
    for table in LASTING {
        refuses_update_and_delete(&connection, table);
    }
}

#[test]
fn s001_no_row_can_be_replaced_by_an_insert() {
    let rig = full();
    let connection = rig.database();
    let before = rig.tables();
    for (table, key) in KEYS {
        // The same key, so that the row that is there would be deleted to make room.
        refuses(
            &connection,
            &format!("INSERT OR REPLACE INTO \"{table}\" SELECT * FROM \"{table}\" LIMIT 1"),
        );
        // The same number under another key.
        connection
            .execute_batch(&format!(
                "DROP TABLE IF EXISTS temp.copy;
                 CREATE TEMP TABLE copy AS SELECT * FROM \"{table}\" LIMIT 1;
                 UPDATE temp.copy SET \"{key}\" = 'other';"
            ))
            .expect("a copy of one row");
        refuses(
            &connection,
            &format!("INSERT OR REPLACE INTO \"{table}\" SELECT * FROM temp.copy"),
        );
    }
    assert_eq!(rig.tables(), before);
}

#[test]
fn s001_a_record_made_before_this_unit_is_held_too() {
    let mut rig = Rig::made_before();
    for table in [
        "loop",
        "rescore",
        "rescore_part",
        "calibration",
        "event",
        "params",
    ] {
        rig.add_row(table, T0);
    }
    rig.open("content-1", "app-1");
    rig.close();
    let connection = rig.database();
    for table in [
        "loop",
        "rescore",
        "rescore_part",
        "calibration",
        "event",
        "params",
    ] {
        refuses_update_and_delete(&connection, table);
    }
}

#[test]
fn s001_later_writes_leave_the_earlier_rows_as_they_were() {
    let mut rig = Rig::new();
    let mut seen = Vec::new();
    rig.record(&attempt(T0), &two_parts());
    seen.push(rig.tables());
    // In the same session.
    rig.record(&attempt(T0 + 10 * MINUTE), &[]);
    seen.push(rig.tables());
    // After a long break, which starts another.
    rig.record(&attempt(T0 + 10 * MINUTE + 2 * GAP), &[part("char:好")]);
    seen.push(rig.tables());
    // Opened again under other content.
    rig.open("content-2", "app-1");
    rig.record(&attempt(T0 + 11 * MINUTE + 2 * GAP), &[]);
    let last = rig.tables();
    for earlier in seen {
        for (table, held) in earlier {
            assert!(last[table].starts_with(&held), "{table}: {held:?}");
        }
    }
}

#[test]
fn s002_a_second_write_of_an_attempt_is_rejected() {
    let mut rig = Rig::new();
    let first = attempt(T0);
    rig.record(&first, &two_parts());
    let before = rig.tables();
    assert_eq!(rig.refused(&first, &two_parts()), "record.duplicate");
    assert_eq!(rig.tables(), before);

    // A second try at the same question is another attempt, and is taken.
    let mut second = attempt(T0 + 1000);
    second.question_id = first.question_id.clone();
    second.r#try = 2;
    rig.record(&second, &two_parts());
}

#[test]
fn s002_a_write_under_the_same_id_with_other_content_is_rejected() {
    let mut rig = Rig::new();
    let first = attempt(T0);
    rig.record(&first, &[part("char:你")]);
    let before = rig.tables();

    let mut other = attempt(T0 + 1000);
    other.attempt_id = first.attempt_id.clone();
    other.score = Some(1.0);
    assert_eq!(rig.refused(&other, &two_parts()), "record.duplicate");
    assert_eq!(rig.refused(&other, &[]), "record.duplicate");
    assert_eq!(rig.tables(), before);
}

#[test]
fn s002_a_rejected_second_write_starts_no_session() {
    let mut rig = Rig::new();
    let first = traced(T0, "2026/12/a.strokes.json");
    rig.put_capture("2026/12/a.strokes.json");
    rig.record(&first, &[]);
    let before = rig.tables();

    rig.open("content-2", "app-2");
    let mut again = first.clone();
    again.answered_at = T0 + 3 * GAP;
    assert_eq!(rig.refused(&again, &[]), "record.duplicate");
    assert_eq!(rig.tables(), before);
}

/// The columns of a table, each quoted, apart from `rowid`.
fn columns(connection: &Connection, table: &str) -> String {
    let statement = connection
        .prepare(&format!("SELECT * FROM \"{table}\""))
        .expect("the table is read");
    let names: Vec<String> = statement
        .column_names()
        .map(|name| format!("\"{name}\""))
        .collect();
    names.join(", ")
}

/// Makes `temp.copy` hold one row of a table, changed by `change`.
fn copy_of_a_row(connection: &Connection, table: &str, change: &str) {
    connection
        .execute_batch(&format!(
            "DROP TABLE IF EXISTS temp.copy;
             CREATE TEMP TABLE copy AS SELECT * FROM \"{table}\" LIMIT 1;
             UPDATE temp.copy SET {change};"
        ))
        .expect("a copy of one row");
}

#[test]
fn s001_no_row_can_be_replaced_by_one_with_its_key_and_another_number() {
    let rig = full();
    let connection = rig.database();
    let before = rig.tables();
    for (table, _) in KEYS {
        copy_of_a_row(&connection, table, "seq = seq + 1000");
        refuses(
            &connection,
            &format!("INSERT OR REPLACE INTO \"{table}\" SELECT * FROM temp.copy"),
        );
        assert_eq!(rig.tables(), before, "{table}");
    }
}

#[test]
fn s001_no_row_can_be_replaced_by_one_with_its_rowid_alone() {
    let rig = full();
    let connection = rig.database();
    let before = rig.tables();
    for (table, key) in KEYS {
        copy_of_a_row(
            &connection,
            table,
            &format!("\"{key}\" = 'other', seq = seq + 1000"),
        );
        let columns = columns(&connection, table);
        refuses(
            &connection,
            &format!(
                "INSERT OR REPLACE INTO \"{table}\" (rowid, {columns})
                 SELECT (SELECT rowid FROM \"{table}\" LIMIT 1), {columns} FROM temp.copy"
            ),
        );
        assert_eq!(rig.tables(), before, "{table}");
    }
}
