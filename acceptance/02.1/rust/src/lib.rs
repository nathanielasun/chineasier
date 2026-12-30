//! What the tests of `tests/` share: a folder of their own, a dialog that answers as a test
//! says, rows and captures put into a profile, and what a profile's folder holds.

use std::collections::BTreeMap;
use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex};

use learner::{Chooser, Profile, Profiles};
use rusqlite::types::Value;
use rusqlite::{Connection, params_from_iter};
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

/// The derived tables of file 02 section 2.2.
pub const DERIVED: [&str; 12] = [
    "exposure",
    "state",
    "fluency",
    "indirect",
    "mixup",
    "baseline",
    "allowance",
    "edge",
    "prior",
    "eligible",
    "preference",
    "replay",
];

/// A folder of one test's own under the system's temporary folder, removed when it goes.
/// The data folder lies some folders down in it, so that a path which climbs out of a
/// profile still lands inside the test's folder.
pub struct Scratch {
    pub root: PathBuf,
}

impl Scratch {
    pub fn new() -> Self {
        let root = std::env::temp_dir().join(format!("acceptance-02-1-{}", Uuid::now_v7()));
        fs::create_dir_all(&root).expect("the test's folder is made");
        Self { root }
    }

    /// A data folder of the test, by a short name.
    pub fn data(&self, name: &str) -> PathBuf {
        let data = self.root.join("a/b/c").join(name);
        fs::create_dir_all(&data).expect("a data folder is made");
        data
    }

    /// The place of one file of the test, outside every data folder.
    pub fn file(&self, name: &str) -> PathBuf {
        self.root.join(name)
    }
}

impl Default for Scratch {
    fn default() -> Self {
        Self::new()
    }
}

impl Drop for Scratch {
    fn drop(&mut self) {
        make_readable(&self.root);
        let _ = fs::remove_dir_all(&self.root);
    }
}

/// Gives every file under `folder` back its permission to be read and removed.
fn make_readable(folder: &Path) {
    for entry in fs::read_dir(folder).into_iter().flatten().flatten() {
        let path = entry.path();
        if path.is_dir() {
            make_readable(&path);
        } else {
            let _ = fs::set_permissions(&path, fs::Permissions::from_mode(0o644));
        }
    }
}

/// The file dialog as a test answers it. Its clones share their answers.
#[derive(Clone, Default)]
pub struct Dialog {
    answers: Arc<Mutex<(Option<PathBuf>, Option<PathBuf>)>>,
}

impl Dialog {
    pub fn export_at(&self, path: Option<PathBuf>) {
        self.answers.lock().expect("the answers").0 = path;
    }

    pub fn import_from_file(&self, path: Option<PathBuf>) {
        self.answers.lock().expect("the answers").1 = path;
    }
}

impl Chooser for Dialog {
    fn export_to(&self) -> Option<PathBuf> {
        self.answers.lock().expect("the answers").0.clone()
    }

    fn import_from(&self) -> Option<PathBuf> {
        self.answers.lock().expect("the answers").1.clone()
    }
}

/// The start of the store on a data folder.
pub fn start(data: &Path, dialog: &Dialog) -> Profiles {
    Profiles::new(data, Box::new(dialog.clone())).expect("the profile store starts")
}

/// Ends the store, as the program does when it ends.
pub fn close(_profiles: Profiles) {}

/// A new learner profile, opened, so that its database is there.
pub fn new_profile(profiles: &mut Profiles, name: &str) -> Profile {
    let made = profiles.profile_create(name).expect("a profile is created");
    profiles
        .profile_open(&made.profile_id)
        .expect("the new profile is opened")
}

/// The folder of a profile under a data folder (file 00 section 8).
pub fn folder_of(data: &Path, id: &str) -> PathBuf {
    data.join("profiles").join(id)
}

/// The names of what is in `profiles/`, sorted.
pub fn entries_of_profiles(data: &Path) -> Vec<String> {
    let mut names: Vec<String> = fs::read_dir(data.join("profiles"))
        .expect("profiles/ is there")
        .map(|entry| {
            entry
                .expect("an entry")
                .file_name()
                .to_string_lossy()
                .into_owned()
        })
        .collect();
    names.sort();
    names
}

/// The IDs of the visible profiles, sorted.
pub fn listed(profiles: &Profiles) -> Vec<String> {
    let mut ids: Vec<String> = profiles
        .profile_list()
        .expect("the profiles are listed")
        .into_iter()
        .map(|profile| profile.profile_id)
        .collect();
    ids.sort();
    ids
}

/// Every file under a folder, by its path from the folder, with its bytes.
pub fn files_under(folder: &Path) -> BTreeMap<String, Vec<u8>> {
    fn walk(top: &Path, folder: &Path, found: &mut BTreeMap<String, Vec<u8>>) {
        for entry in fs::read_dir(folder).into_iter().flatten() {
            let path = entry.expect("an entry").path();
            if path.is_dir() {
                walk(top, &path, found);
            } else {
                let name = path.strip_prefix(top).expect("under the top");
                found.insert(
                    name.to_string_lossy().into_owned(),
                    fs::read(&path).expect("a file is read"),
                );
            }
        }
    }
    let mut found = BTreeMap::new();
    walk(folder, folder, &mut found);
    found
}

/// A connection to a profile's `user.db`.
pub fn database(folder: &Path) -> Connection {
    Connection::open(folder.join("user.db")).expect("user.db opens")
}

/// The rows of one table, each as its columns' names and values, in the order of `seq`.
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

/// Every lasting table of a profile's record with its rows.
pub fn record(folder: &Path) -> BTreeMap<&'static str, Vec<String>> {
    let connection = database(folder);
    LASTING
        .iter()
        .map(|&table| (table, rows(&connection, table)))
        .collect()
}

/// The next number of the one counter `seq`.
fn next_seq(connection: &Connection) -> i64 {
    LASTING
        .iter()
        .map(|table| {
            connection
                .query_row(
                    &format!("SELECT COALESCE(MAX(seq), 0) FROM \"{table}\""),
                    [],
                    |row| row.get::<_, i64>(0),
                )
                .unwrap_or_else(|error| panic!("{table} has a column seq: {error}"))
        })
        .max()
        .unwrap_or(0)
        + 1
}

/// Puts one row into a table, with the values given by column name and `seq`. A further
/// column that may not be empty and has no value of its own is filled with a plain one.
pub fn insert(connection: &Connection, table: &str, given: &[(&str, Value)]) {
    let mut values: Vec<(String, Value)> = given
        .iter()
        .map(|(name, value)| ((*name).to_owned(), value.clone()))
        .collect();
    values.push(("seq".to_owned(), Value::Integer(next_seq(connection))));
    let mut statement = connection
        .prepare(&format!("PRAGMA table_info(\"{table}\")"))
        .expect("the table's columns are read");
    let columns: Vec<(String, String, bool, bool)> = statement
        .query_map([], |row| {
            Ok((
                row.get(1)?,
                row.get(2)?,
                row.get::<_, bool>(3)?,
                row.get::<_, Option<String>>(4)?.is_some(),
            ))
        })
        .expect("the columns")
        .map(|column| column.expect("a column"))
        .collect();
    for (name, kind, required, has_default) in columns {
        if required && !has_default && !values.iter().any(|(given, _)| *given == name) {
            let kind = kind.to_ascii_uppercase();
            let plain = if kind.contains("INT") || kind.contains("REAL") {
                Value::Integer(1)
            } else {
                Value::Text("1".to_owned())
            };
            values.push((name, plain));
        }
    }
    let names: Vec<String> = values
        .iter()
        .map(|(name, _)| format!("\"{name}\""))
        .collect();
    let places: Vec<String> = (1..=values.len()).map(|at| format!("?{at}")).collect();
    connection
        .execute(
            &format!(
                "INSERT INTO \"{table}\" ({}) VALUES ({})",
                names.join(", "),
                places.join(", ")
            ),
            params_from_iter(values.iter().map(|(_, value)| value)),
        )
        .unwrap_or_else(|error| panic!("a row is put into {table}: {error}"));
}

pub fn text(value: &str) -> Value {
    Value::Text(value.to_owned())
}

/// Writes a capture at `relative`, a path from the profile's `captures/` folder.
pub fn put_capture(folder: &Path, relative: &str, bytes: &[u8]) {
    let path = folder.join("captures").join(relative);
    fs::create_dir_all(path.parent().expect("a folder")).expect("the month's folder");
    fs::write(path, bytes).expect("a capture is written");
}

/// What [`seed`] put into a profile.
pub struct Seeded {
    pub session_id: String,
    /// The attempts, in the order they were put: with a stroke trace, with a recording, and
    /// a choice, which has no capture.
    pub attempts: [String; 3],
    /// The captures that an attempt names, as paths from `captures/`, with their bytes.
    pub named: Vec<(String, Vec<u8>)>,
}

/// Puts a session and three attempts into a profile, with the captures that two of them
/// name. The columns are those of file 02 section 2.1 and file 00 section 6.
pub fn seed(folder: &Path) -> Seeded {
    let connection = database(folder);
    let session_id = Uuid::now_v7().to_string();
    insert(
        &connection,
        "session",
        &[
            ("session_id", text(&session_id)),
            ("started_at", Value::Integer(1_798_000_000_000)),
            ("content_version", text("content-1")),
            ("app_version", text("0.1.0")),
        ],
    );
    let ids: [String; 3] = std::array::from_fn(|_| Uuid::now_v7().to_string());
    let strokes = format!("2026/12/{}", contracts::strokes_file(&ids[0]));
    let audio = format!("2026/12/{}", contracts::audio_file(&ids[1]));
    let captures = [
        (Some((strokes, "strokes")), "write"),
        (Some((audio, "audio")), "speak"),
        (None, "read"),
    ];
    let mut named = Vec::new();
    for (at, (id, (capture, skill))) in ids.iter().zip(captures).enumerate() {
        let (path, kind) = match &capture {
            Some((path, kind)) => (text(path), text(kind)),
            None => (Value::Null, Value::Null),
        };
        if let Some((path, _)) = &capture {
            let bytes = format!("capture of attempt {id}").into_bytes();
            put_capture(folder, path, &bytes);
            named.push((path.clone(), bytes));
        }
        let asked = 1_798_000_001_000 + i64::try_from(at).expect("small") * 1000;
        insert(
            &connection,
            "attempt",
            &[
                ("attempt_id", text(id)),
                ("question_id", text(&Uuid::now_v7().to_string())),
                ("try", Value::Integer(1)),
                ("session_id", text(&session_id)),
                ("loop_id", Value::Null),
                ("context", text("review")),
                ("started_at", Value::Integer(asked)),
                ("answered_at", Value::Integer(asked + 500)),
                ("node_id", text("char:好")),
                ("skill", text(skill)),
                ("exercise", text("exercise")),
                ("guess_chance", Value::Real(0.0)),
                ("prompt", text("{}")),
                ("response", Value::Null),
                ("capture_kind", kind),
                ("capture_path", path),
                ("signals", text("{}")),
                ("score", Value::Real(1.0)),
                ("correct", Value::Integer(1)),
                ("scorer", text("scorer")),
                ("scorer_version", text("1.0")),
                ("detail", Value::Null),
                ("content_version", text("content-1")),
                ("calibration_id", Value::Null),
            ],
        );
    }
    Seeded {
        session_id,
        attempts: ids,
        named,
    }
}

/// Puts a voice check into a profile: its calibration row, and its recording, which the row
/// names and no attempt does. Returns the recording's path from `captures/`.
pub fn seed_voice_check(folder: &Path) -> (String, String) {
    let connection = database(folder);
    let id = Uuid::now_v7().to_string();
    insert(
        &connection,
        "calibration",
        &[
            ("calibration_id", text(&id)),
            ("measured_at", Value::Integer(1_798_000_010_000)),
        ],
    );
    let path = format!("2026/12/{}", contracts::voice_check_file(&id));
    put_capture(folder, &path, b"the voice check");
    (id, path)
}

/// Holds that every attempt of a profile with a capture path has that file, and returns how
/// many such attempts there are.
pub fn captures_of_rows(folder: &Path) -> usize {
    let connection = database(folder);
    let mut statement = connection
        .prepare("SELECT capture_path FROM attempt WHERE capture_path IS NOT NULL")
        .expect("the attempts are read");
    let paths: Vec<String> = statement
        .query_map([], |row| row.get(0))
        .expect("the paths")
        .map(|path| path.expect("a path"))
        .collect();
    for path in &paths {
        assert!(
            folder.join("captures").join(path).is_file(),
            "the attempt whose capture is {path} has its file"
        );
    }
    paths.len()
}

/// The code of a refusal, which begins `profile.`.
pub fn refusal<T: std::fmt::Debug>(result: Result<T, contracts::BoundaryError<()>>) -> String {
    let error = result.expect_err("it is refused");
    assert!(
        error.code.starts_with("profile.") && error.code.len() > "profile.".len(),
        "the code is `profile.` and a reason: {}",
        error.code
    );
    error.code
}

/// Where a database lies in an exported file: it begins at SQLite's own first bytes, and its
/// length is its page size times its count of pages, both in its header.
fn database_span(archive: &[u8]) -> std::ops::Range<usize> {
    let magic = b"SQLite format 3\0";
    let start = archive
        .windows(magic.len())
        .position(|window| window == magic)
        .expect("the export holds the database's own bytes");
    let page = u16::from_be_bytes([archive[start + 16], archive[start + 17]]);
    let page = if page == 1 { 65_536 } else { usize::from(page) };
    let pages: [u8; 4] = archive[start + 28..start + 32]
        .try_into()
        .expect("four bytes");
    start..start + page * u32::from_be_bytes(pages) as usize
}

/// The places in the file, outside the database, where `wanted` stands.
pub fn places_outside_database(archive: &[u8], wanted: &[u8]) -> Vec<usize> {
    let database = database_span(archive);
    (0..=archive.len().saturating_sub(wanted.len()))
        .filter(|&at| !database.contains(&at) && archive[at..].starts_with(wanted))
        .collect()
}

/// Sets the schema version of the database inside an exported file, which SQLite keeps at
/// byte 60 of the database's header.
pub fn make_database_newer(archive: &mut [u8]) {
    let at = database_span(archive).start + 60;
    archive[at..at + 4].copy_from_slice(&1_000_000_u32.to_be_bytes());
}
