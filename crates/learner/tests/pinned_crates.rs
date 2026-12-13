//! The crates that file 02 section 5 chose, used as file 02 means to use them. The section
//! leaves the exact names of their functions to be confirmed when the project is
//! scaffolded, and these tests are that confirmation: each fails to build, or fails, if a
//! function the learner model rests on is missing or does not behave as the file says.

use std::time::Duration;

use fsrs::{
    ComputeParametersInput, ComputeParametersVersion, DEFAULT_PARAMETERS, FSRS, FSRSItem,
    FSRSReview, MemoryState, ModelVersion, compute_parameters,
};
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

/// A made-up history of one learner and one family of skills: for each skill, a first try
/// with no time before it, a repeat a quarter of an hour later, and then gaps of whole
/// days, with a wrong answer now and then. Every run of its first two reviews or more is
/// one item to fit on, whose last review is the one predicted.
fn history_of_one_learner(skills: u32) -> Vec<Vec<FSRSItem>> {
    (0..skills)
        .map(|skill| {
            let stretch = 1.0 + 0.1 * f32::from(u8::try_from(skill % 5).unwrap_or(0));
            let mut reviews = vec![FSRSReview {
                rating: 3,
                delta_t: 0.0,
            }];
            for (n, gap) in (0_u32..).zip([0.01_f32, 1.0, 3.0, 7.5, 16.0, 35.0]) {
                let rating = if (skill * 7 + n * 3) % 11 == 0 { 1 } else { 3 };
                reviews.push(FSRSReview {
                    rating,
                    delta_t: gap * stretch,
                });
            }
            (2..=reviews.len())
                .map(|end| FSRSItem {
                    reviews: reviews[..end].to_vec(),
                })
                .collect()
        })
        .collect()
}

#[test]
fn the_memory_engine_fits_its_34_parameters_to_one_learners_history() {
    // File 02 section 4.3: new parameters are fitted on the older four fifths of a
    // family's history, and compared with the current set on the newest fifth. Here the
    // fifth held out is that of the last skills, which is enough to try the calls.
    let skills = history_of_one_learner(50);
    let (older, newest) = skills.split_at(40);
    let train_set: Vec<FSRSItem> = older.iter().flatten().cloned().collect();
    let held_out: Vec<FSRSItem> = newest.iter().flatten().cloned().collect();

    let fitted = compute_parameters(ComputeParametersInput {
        train_set,
        model_version: ComputeParametersVersion::Fsrs7,
        ..ComputeParametersInput::default()
    })
    .expect("the crate's own fitting runs");
    assert_eq!(fitted.len(), 34, "the fitting keeps the 34-parameter form");
    assert!(fitted.iter().all(|parameter| parameter.is_finite()));
    assert_ne!(
        fitted.as_slice(),
        DEFAULT_PARAMETERS.as_slice(),
        "the parameters were fitted, and not the defaults handed back"
    );

    let fitted = FSRS::new(&fitted).expect("the fitted parameters are valid");
    assert_eq!(fitted.version(), ModelVersion::Fsrs7);
    let current = FSRS::new(&DEFAULT_PARAMETERS).expect("the default parameters are valid");
    let new = fitted
        .evaluate(held_out.clone(), |_| true)
        .expect("the fitted set is scored on the newest fifth");
    let old = current
        .evaluate(held_out, |_| true)
        .expect("the current set is scored on the newest fifth");
    assert!(new.log_loss.is_finite() && old.log_loss.is_finite());
}
