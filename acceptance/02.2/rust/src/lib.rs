//! What the tests of `tests/` share: a profile's folder of their own, a clock they set, an
//! attempt to record, and what the lasting tables hold.

use std::collections::BTreeMap;
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::sync::Arc;
use std::sync::atomic::{AtomicI64, Ordering};

use contracts::{BoundaryError, CaptureKind, Context, Signals, Skill};
use learner::{About, Attempt, AttemptPart, Chooser, Learner, Profiles, Recorded, migrations};
use rusqlite::types::Value;
use rusqlite::{Connection, params_from_iter};
use rusqlite_migration::Migrations;
use uuid::Uuid;

/// The lasting tables of file 02 section 2.1.
pub const LASTING: [&str; 9] = [
    "session",
    "loop",
    "attempt",
    "attempt_part",
    "rescore",
    "rescore_part",
    "calibration",
    "event",
    "params",
];

/// A time of the clock, in UTC milliseconds.
pub const T0: i64 = 1_798_000_000_000;

pub const MINUTE: i64 = 60_000;

/// `session_gap` of file 02 section 4.19.
pub const GAP: i64 = 30 * MINUTE;

/// A dialog that the learner leaves with no choice.
struct NoChoice;

impl Chooser for NoChoice {
    fn export_to(&self) -> Option<PathBuf> {
        None
    }

    fn import_from(&self) -> Option<PathBuf> {
        None
    }
}

/// A profile's folder of one test's own, under the system's temporary folder, removed
/// when it goes, with the record that is open on it and the clock that the test sets.
pub struct Rig {
    root: PathBuf,
    pub folder: PathBuf,
    clock: Arc<AtomicI64>,
    learner: Option<Learner>,
}

impl Rig {
    /// A profile as the first run makes it, not yet open.
    #[must_use]
    pub fn closed() -> Self {
        let root = std::env::temp_dir().join(format!("acceptance-02-2-{}", Uuid::now_v7()));
        let data = root.join("data");
        fs::create_dir_all(&data).expect("the data folder is made");
        let profiles = Profiles::new(&data, Box::new(NoChoice)).expect("the store starts");
        let id = profiles.profile_list().expect("the profiles")[0]
            .profile_id
            .clone();
        drop(profiles);
        Self {
            folder: data.join("profiles").join(id),
            root,
            clock: Arc::new(AtomicI64::new(T0)),
            learner: None,
        }
    }

    /// A profile as the first run makes it, open under `content-1` and `app-1`.
    #[must_use]
    pub fn new() -> Self {
        let mut rig = Self::closed();
        rig.open("content-1", "app-1");
        rig
    }

    /// A profile whose database was made by the first migration alone, as one that the
    /// unit before this one made. It is not yet open.
    #[must_use]
    pub fn made_before() -> Self {
        let root = std::env::temp_dir().join(format!("acceptance-02-2-{}", Uuid::now_v7()));
        let folder = root.join("data/profiles/old");
        fs::create_dir_all(folder.join("captures")).expect("the profile's folder is made");
        let mut connection = Connection::open(folder.join("user.db")).expect("user.db is made");
        let first = vec![migrations().remove(0)];
        Migrations::new(first)
            .to_latest(&mut connection)
            .expect("the first migration is applied");
        Self {
            root,
            folder,
            clock: Arc::new(AtomicI64::new(T0)),
            learner: None,
        }
    }

    /// Closes the record, if it is open, and opens it again.
    pub fn open(&mut self, content_version: &str, app_version: &str) {
        self.close();
        self.learner = Some(self.another(content_version, app_version));
    }

    /// A further record open on the same profile, with the same clock.
    #[must_use]
    pub fn another(&self, content_version: &str, app_version: &str) -> Learner {
        let clock = Arc::clone(&self.clock);
        let about = About {
            content_version: content_version.to_owned(),
            app_version: app_version.to_owned(),
            clock: Box::new(move || clock.load(Ordering::SeqCst)),
        };
        Learner::open(&self.folder, about).expect("the profile's record opens")
    }

    pub fn close(&mut self) {
        self.learner = None;
    }

    pub fn set_clock(&self, now: i64) {
        self.clock.store(now, Ordering::SeqCst);
    }

    /// Records an attempt, with the clock at the time it was answered.
    pub fn try_record(
        &mut self,
        attempt: &Attempt,
        parts: &[AttemptPart],
    ) -> Result<Recorded, BoundaryError<()>> {
        self.set_clock(attempt.answered_at);
        self.learner
            .as_mut()
            .expect("the record is open")
            .learner_record_attempt(attempt.clone(), parts.to_vec())
    }

    /// Records an attempt that is to be taken.
    pub fn record(&mut self, attempt: &Attempt, parts: &[AttemptPart]) -> Recorded {
        self.try_record(attempt, parts)
            .unwrap_or_else(|error| panic!("the attempt is recorded: {error:?}"))
    }

    /// The code of the refusal of an attempt that is to be refused.
    pub fn refused(&mut self, attempt: &Attempt, parts: &[AttemptPart]) -> String {
        match self.try_record(attempt, parts) {
            Ok(_) => panic!("the attempt {} is refused", attempt.attempt_id),
            Err(error) => error.code,
        }
    }

    /// A connection to the profile's `user.db`, as any code could be given one.
    #[must_use]
    pub fn database(&self) -> Connection {
        Connection::open(self.folder.join("user.db")).expect("user.db opens")
    }

    /// Writes a capture at `relative`, a path from the profile's `captures/` folder.
    pub fn put_capture(&self, relative: &str) -> PathBuf {
        let path = self.folder.join("captures").join(relative);
        fs::create_dir_all(path.parent().expect("a folder")).expect("the month's folder");
        fs::write(&path, b"a capture").expect("a capture is written");
        path
    }

    /// Every lasting table with its rows, each as its columns' names and values, in the
    /// order of `seq`.
    #[must_use]
    pub fn tables(&self) -> BTreeMap<&'static str, Vec<String>> {
        let connection = self.database();
        LASTING
            .iter()
            .map(|&table| (table, rows(&connection, table)))
            .collect()
    }

    /// How many rows the lasting tables hold together.
    #[must_use]
    pub fn count(&self) -> usize {
        self.tables().values().map(Vec::len).sum()
    }

    /// The numbers `seq` of every row of every lasting table, sorted.
    #[must_use]
    pub fn numbers(&self) -> Vec<i64> {
        let connection = self.database();
        let mut all = Vec::new();
        for table in LASTING {
            let mut statement = connection
                .prepare(&format!("SELECT seq FROM \"{table}\""))
                .expect("seq is read");
            let found = statement
                .query_map([], |row| row.get::<_, i64>(0))
                .expect("the numbers");
            all.extend(found.map(|number| number.expect("a number")));
        }
        all.sort_unstable();
        all
    }

    /// The numbers of the whole record are 1, 2 and so on, with none left out and none
    /// twice. Returns the highest.
    #[must_use]
    pub fn assert_numbers_whole(&self) -> i64 {
        let numbers = self.numbers();
        let highest = i64::try_from(numbers.len()).expect("small");
        assert_eq!(numbers, (1..=highest).collect::<Vec<_>>(), "seq");
        highest
    }

    /// Puts one row into a table, on a connection of its own, with the next number. It
    /// stands for a row that a later unit writes.
    pub fn add_row(&self, table: &str, at: i64) {
        let id = Uuid::now_v7().to_string();
        let text = |value: &str| Value::Text(value.to_owned());
        let integer = Value::Integer;
        let mut given: Vec<(&str, Value)> = match table {
            "loop" => vec![
                ("loop_id", text(&id)),
                ("session_id", text("s")),
                ("kind", text("block")),
                ("started_at", integer(at)),
                ("asked_by", text("learner")),
                ("loop", text("{}")),
            ],
            "rescore" => vec![
                ("rescore_id", text(&id)),
                ("attempt_id", text("a")),
                ("scorer", text("scorer")),
                ("scorer_version", text("1.0")),
                ("content_version", text("content-1")),
                ("scored_at", integer(at)),
            ],
            "rescore_part" => vec![
                ("rescore_id", text(&id)),
                ("ord", integer(0)),
                ("node_id", text("char:好")),
                ("skill", text("write")),
                ("whole", integer(0)),
            ],
            "calibration" => vec![
                ("calibration_id", text(&id)),
                ("measured_at", integer(at)),
                ("device", text("microphone")),
                ("basis", text("check")),
                ("scale_below", Value::Real(1.0)),
                ("scale_above", Value::Real(1.0)),
                ("voiced_ms", integer(1)),
                ("syllables", integer(1)),
                ("hist", text("[]")),
                ("params_version", text("1")),
            ],
            "event" => vec![
                ("event_id", text(&id)),
                ("at", integer(at)),
                ("kind", text("loop_ended")),
            ],
            "params" => vec![
                ("params_id", text(&id)),
                ("family", text("oral")),
                ("engine", text("fsrs")),
                ("values", text("[]")),
                ("fitted_at", integer(at)),
                ("basis", integer(1)),
            ],
            other => panic!("no row is made for {other}"),
        };
        let next = self.numbers().last().copied().unwrap_or(0) + 1;
        given.push(("seq", integer(next)));
        let names: Vec<String> = given.iter().map(|(n, _)| format!("\"{n}\"")).collect();
        let places: Vec<String> = (1..=given.len()).map(|at| format!("?{at}")).collect();
        self.database()
            .execute(
                &format!(
                    "INSERT INTO \"{table}\" ({}) VALUES ({})",
                    names.join(", "),
                    places.join(", ")
                ),
                params_from_iter(given.iter().map(|(_, value)| value)),
            )
            .unwrap_or_else(|error| panic!("a row is put into {table}: {error}"));
    }

    /// Puts an event of the kind `kind` into the record at `at`, on a connection of its own,
    /// with the next number.
    pub fn add_event(&self, kind: &str, at: i64) {
        let next = self.numbers().last().copied().unwrap_or(0) + 1;
        self.database()
            .execute(
                "INSERT INTO event (event_id, at, kind, seq) VALUES (?1, ?2, ?3, ?4)",
                rusqlite::params![Uuid::now_v7().to_string(), at, kind, next],
            )
            .expect("an event is put into the record");
    }

    /// Takes from a file or folder every permission but `mode`.
    pub fn set_mode(path: &Path, mode: u32) {
        fs::set_permissions(path, fs::Permissions::from_mode(mode)).expect("the mode is set");
    }
}

impl Default for Rig {
    fn default() -> Self {
        Self::new()
    }
}

impl Drop for Rig {
    fn drop(&mut self) {
        self.learner = None;
        make_writable(&self.root);
        let _ = fs::remove_dir_all(&self.root);
    }
}

/// Gives every file and folder under `folder` back its permissions, so it can be removed.
fn make_writable(folder: &Path) {
    let _ = fs::set_permissions(folder, fs::Permissions::from_mode(0o755));
    for entry in fs::read_dir(folder).into_iter().flatten().flatten() {
        let path = entry.path();
        if path.is_dir() {
            make_writable(&path);
        } else {
            let _ = fs::set_permissions(&path, fs::Permissions::from_mode(0o644));
        }
    }
}

/// The rows of one table, each as its columns' names and values, in the order of `seq`.
#[must_use]
pub fn rows(connection: &Connection, table: &str) -> Vec<String> {
    let mut statement = connection
        .prepare(&format!("SELECT * FROM \"{table}\" ORDER BY seq"))
        .unwrap_or_else(|error| panic!("the table {table} is read: {error}"));
    let names: Vec<String> = statement.column_names().map(str::to_owned).collect();
    let mut found = statement.query([]).expect("the rows are asked for");
    let mut all = Vec::new();
    while let Some(row) = found.next().expect("a row is read") {
        let fields: Vec<String> = names
            .iter()
            .enumerate()
            .map(|(at, name)| {
                let value: Value = row.get(at).expect("a value is read");
                format!("{name}={value:?}")
            })
            .collect();
        all.push(fields.join(";"));
    }
    all
}

/// One value of one row: the column `column` of the row of `table` where `key` is `value`.
#[must_use]
pub fn value(connection: &Connection, table: &str, column: &str, key: &str, value: &str) -> Value {
    connection
        .query_row(
            &format!("SELECT \"{column}\" FROM \"{table}\" WHERE \"{key}\" = ?1"),
            [value],
            |row| row.get(0),
        )
        .unwrap_or_else(|error| panic!("{table}.{column} of {value}: {error}"))
}

/// A first try in review, answered at `at`, with no capture.
#[must_use]
pub fn attempt(at: i64) -> Attempt {
    Attempt {
        attempt_id: Uuid::now_v7().to_string(),
        question_id: Uuid::now_v7().to_string(),
        r#try: 1,
        loop_id: None,
        context: Context::Review,
        started_at: at - 1000,
        answered_at: at,
        node_id: "word:你好:ni3hao3".to_owned(),
        skill: Skill::Write,
        exercise: "exercise".to_owned(),
        guess_chance: 0.25,
        prompt: serde_json::json!({ "shown": "好" }),
        response: None,
        capture_kind: None,
        capture_path: None,
        signals: Signals {
            prompt_ms: Some(0),
            first_action_ms: Some(300),
            active_ms: Some(500),
            total_ms: Some(1000),
            pauses: None,
            changes: None,
            undos: None,
            restarts: None,
            replays: None,
            interruptions: None,
            retakes: None,
            device: None,
        },
        score: Some(0.5),
        correct: Some(true),
        scorer: Some("scorer".to_owned()),
        scorer_version: Some("1.0".to_owned()),
        detail: None,
        calibration_id: None,
    }
}

/// An attempt whose capture is a stroke trace at `relative`.
#[must_use]
pub fn traced(at: i64, relative: &str) -> Attempt {
    Attempt {
        capture_kind: Some(CaptureKind::Strokes),
        capture_path: Some(relative.to_owned()),
        ..attempt(at)
    }
}

/// A part of an attempt, for the node `node_id`.
#[must_use]
pub fn part(node_id: &str) -> AttemptPart {
    AttemptPart {
        node_id: node_id.to_owned(),
        skill: Skill::Write,
        score: Some(0.75),
        correct: Some(true),
        whole: true,
        signals: None,
    }
}

/// The two parts of a handwritten 你好.
#[must_use]
pub fn two_parts() -> Vec<AttemptPart> {
    vec![part("char:你"), part("char:好")]
}
