//! The crates that file 02 section 5 chose, used as file 02 means to use them. The section
//! leaves the exact names of their functions to be confirmed when the project is
//! scaffolded, and these tests are that confirmation: each fails to build, or fails, if a
//! function the learner model rests on is missing or does not behave as the file says.

use std::time::Duration;

use fsrs::{DEFAULT_PARAMETERS, FSRS, MemoryState, ModelVersion};
use rusqlite::Connection;
use rusqlite::backup::Backup;
use rusqlite_migration::{M, Migrations, SchemaVersion};
use uuid::{Uuid, Version};

/// Two migrations of a small schema: the database's own version number counts them.
fn migrations() -> Migrations<'static> {
    Migrations::new(vec![
        M::up("CREATE TABLE attempt (attempt_id TEXT PRIMARY KEY, node TEXT NOT NULL);"),
        M::up("ALTER TABLE attempt ADD COLUMN answered_at INTEGER;"),
    ])
}

fn user_version(connection: &Connection) -> i64 {
    connection
        .pragma_query_value(None, "user_version", |row| row.get(0))
        .expect("the database's own version number can be read")
}

fn migrated() -> Connection {
    let mut connection = Connection::open_in_memory().expect("a database opens in memory");
    migrations()
        .to_latest(&mut connection)
        .expect("the migrations apply");
    connection
}

#[test]
fn a_database_opens_in_memory() {
    let connection = Connection::open_in_memory().expect("a database opens in memory");
    let answer: i64 = connection
        .query_row("SELECT 6 * 7", [], |row| row.get(0))
        .expect("the bundled SQLite answers");
    assert_eq!(answer, 42);
}

#[test]
fn migrations_are_keyed_on_the_databases_own_version_number() {
    migrations().validate().expect("the migrations are valid");
    let mut connection = Connection::open_in_memory().expect("a database opens in memory");
    assert_eq!(user_version(&connection), 0);
    assert_eq!(
        migrations().current_version(&connection).ok(),
        Some(SchemaVersion::NoneSet)
    );

    migrations()
        .to_latest(&mut connection)
        .expect("the migrations apply");
    assert_eq!(user_version(&connection), 2);
    assert_eq!(
        migrations()
            .current_version(&connection)
            .map(|version| usize::from(&version))
            .ok(),
        Some(2)
    );

    // Applied again, they change nothing.
    migrations()
        .to_latest(&mut connection)
        .expect("the migrations apply again");
    assert_eq!(user_version(&connection), 2);
}

#[test]
fn a_copy_is_made_by_the_backup_mechanism() {
    let source = migrated();
    let id = Uuid::now_v7().to_string();
    source
        .execute(
            "INSERT INTO attempt (attempt_id, node, answered_at) VALUES (?1, 'w.ni3hao3', 1)",
            [&id],
        )
        .expect("a row is written");

    let mut copy = Connection::open_in_memory().expect("a second database opens in memory");
    Backup::new(&source, &mut copy)
        .expect("a backup starts")
        .run_to_completion(16, Duration::ZERO, None)
        .expect("the backup finishes");

    assert_eq!(user_version(&copy), 2, "the copy keeps the version number");
    let node: String = copy
        .query_row(
            "SELECT node FROM attempt WHERE attempt_id = ?1",
            [&id],
            |row| row.get(0),
        )
        .expect("the copy holds the row");
    assert_eq!(node, "w.ni3hao3");
}

#[test]
fn an_id_is_a_uuid_of_version_7_sorted_by_time() {
    let first = Uuid::now_v7();
    std::thread::sleep(Duration::from_millis(2));
    let second = Uuid::now_v7();
    assert_eq!(first.get_version(), Some(Version::SortRand));
    assert_eq!(first.get_version_num(), 7);
    assert!(first < second, "a later ID sorts after an earlier one");
}

#[test]
fn the_memory_engine_gives_the_state_after_a_review_with_a_fraction_of_a_day() {
    assert_eq!(DEFAULT_PARAMETERS.len(), 34);
    let engine = FSRS::new(&DEFAULT_PARAMETERS).expect("the default parameters are valid");
    assert_eq!(engine.version(), ModelVersion::Fsrs7);

    // A first review, with no state before it.
    let first = engine
        .next_states_with_elapsed_days(None, 0.9, 0.0)
        .expect("a first review has a next state");
    let state: MemoryState = first.good.memory;
    assert!(state.stability > 0.0);
    assert!((1.0..=10.0).contains(&state.difficulty));

    // A second review, a quarter of a day and then three quarters of a day later.
    let quarter = engine
        .next_states_with_elapsed_days(Some(state), 0.9, 0.25)
        .expect("a review after a quarter of a day has a next state");
    let three_quarters = engine
        .next_states_with_elapsed_days(Some(state), 0.9, 0.75)
        .expect("a review after three quarters of a day has a next state");
    assert!(quarter.good.memory.stability > 0.0);
    assert!(quarter.good.interval > 0.0);
    assert_ne!(
        quarter.good.memory, three_quarters.good.memory,
        "the 34-parameter form keeps fractions of a day"
    );
    // Its state has three values, and file 02 section 4.3 stores all three.
    assert!(quarter.good.memory.stability_fast > 0.0);

    // Memory now: the recall probability of a state, a fraction of a day after its review.
    let soon = engine.current_retrievability(state, 0.25);
    let later = engine.current_retrievability(state, 0.75);
    assert!(
        0.0 < later && later < soon && soon <= 1.0,
        "recall fades: {soon} then {later}"
    );
}
