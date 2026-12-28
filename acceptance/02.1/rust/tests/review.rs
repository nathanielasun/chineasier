//! The proofs of the review of unit `02.1`: each is a test of a finding, named by the number
//! of the statement of `acceptance/02.1/statements.md` that it bears on most closely.

use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::PathBuf;

use acceptance_02_1::*;
use contracts::ProfileKind;
use rusqlite::Connection;
use rusqlite_migration::{M, Migrations};
use uuid::Uuid;

/// A sound profile and two damaged ones: one whose `user.db` has been removed, and one
/// whose `user.db` holds bytes that are no database. The sound one is the one open.
struct Damaged {
    scratch: Scratch,
    dialog: Dialog,
    profiles: learner::Profiles,
    missing: String,
    garbage: String,
    sound: String,
}

impl Damaged {
    fn new() -> Self {
        let scratch = Scratch::new();
        let data = scratch.data("data");
        let dialog = Dialog::default();
        let mut profiles = start(&data, &dialog);
        let missing = new_profile(&mut profiles, "Missing").profile_id;
        let garbage = new_profile(&mut profiles, "Garbage").profile_id;
        let sound = new_profile(&mut profiles, "Sound").profile_id;
        fs::remove_file(folder_of(&data, &missing).join("user.db")).expect("it is removed");
        fs::write(
            folder_of(&data, &garbage).join("user.db"),
            b"these bytes are no database. ".repeat(200),
        )
        .expect("it is written over");
        Self {
            scratch,
            dialog,
            profiles,
            missing,
            garbage,
            sound,
        }
    }
}

/// File 02 section 6: "The profile is listed as damaged". Section 3.1: `damaged` is true
/// where the profile's `user.db` is missing or unreadable.
#[test]
fn s001_a_damaged_profile_is_listed_as_damaged() {
    let damaged = Damaged::new();
    let list = damaged
        .profiles
        .profile_list()
        .expect("the profiles are listed");
    let flag = |id: &str| {
        list.iter()
            .find(|profile| profile.profile_id == id)
            .expect("the profile is in the list")
            .damaged
    };
    assert_eq!(
        (
            flag(&damaged.missing),
            flag(&damaged.garbage),
            flag(&damaged.sound)
        ),
        (true, true, false),
        "damaged: a missing user.db, one that is no database, a sound one"
    );
}

/// File 02 section 6: a damaged profile "is not opened". Each refusal has one cause, so
/// one code.
#[test]
fn s001_a_damaged_profile_is_refused_under_one_code() {
    let mut damaged = Damaged::new();
    let file: PathBuf = damaged.scratch.file("export");
    damaged.dialog.export_at(Some(file.clone()));
    let mut codes = Vec::new();
    for id in [damaged.missing.clone(), damaged.garbage.clone()] {
        let profiles = &mut damaged.profiles;
        codes.push(("open", refusal(profiles.profile_open(&id))));
        codes.push(("duplicate", refusal(profiles.profile_duplicate(&id))));
        codes.push(("export", refusal(profiles.profile_export(&id, true))));
    }
    assert!(!file.exists(), "no export is written");
    let first = codes[0].1.clone();
    assert!(
        codes.iter().all(|(_, code)| *code == first),
        "for a missing user.db and then for one that is no database: {codes:?}"
    );
}

/// File 02 section 2: "`user.db` has two kinds of table", and section 2.1: the lasting
/// record holds "nothing that is edited in place". The first migration alone is taken, so
/// that a later migration may add the derived tables.
#[test]
fn s001_the_first_migration_makes_the_lasting_tables_and_no_other() {
    let first: Vec<M<'static>> = learner::migrations().into_iter().take(1).collect();
    assert_eq!(first.len(), 1, "there is a first migration");
    let mut connection = Connection::open_in_memory().expect("a database in memory");
    Migrations::new(first)
        .to_latest(&mut connection)
        .expect("the first migration is applied");
    let mut statement = connection
        .prepare(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite\\_%' \
             ESCAPE '\\' ORDER BY name",
        )
        .expect("the schema");
    let tables: Vec<String> = statement
        .query_map([], |row| row.get(0))
        .expect("the tables")
        .map(|table| table.expect("a table"))
        .collect();
    let mut lasting = LASTING.to_vec();
    lasting.sort_unstable();
    assert_eq!(tables, lasting);
}

/// README, "Settled during the build": "An archived profile is not opened: `profile_open`
/// refuses it".
#[test]
fn s001_an_archived_profile_is_not_opened() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let mut profiles = start(&data, &Dialog::default());
    let first = listed(&profiles).remove(0);
    let open = new_profile(&mut profiles, "Ada").profile_id;
    let archived = profiles
        .profile_create("Ben")
        .expect("a profile is created")
        .profile_id;
    profiles.profile_archive(&archived).expect("it is archived");
    profiles.profile_archive(&first).expect("it is archived");

    let unknown = refusal(profiles.profile_open(&Uuid::now_v7().to_string()));
    let refused = refusal(profiles.profile_open(&archived));
    assert_ne!(refused, unknown, "the profile is there, and is hidden");

    // The one open before is still open: it is the only visible profile, and archiving the
    // open one, with no other to open, makes a new one.
    profiles
        .profile_archive(&open)
        .expect("the open profile is archived");
    let list = listed(&profiles);
    assert_eq!(list.len(), 1, "a new profile was made and opened: {list:?}");
    assert!(![first, open, archived].contains(&list[0]));
}

/// README, "Settled during the build": "a start that finds no visible profile makes one as
/// at the first run". File 02 section 4.17, "First run".
#[test]
fn s001_a_start_with_archived_profiles_only_makes_one() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let mut archived = listed(&profiles);
    archived.push(
        profiles
            .profile_create("Ada")
            .expect("a profile is created")
            .profile_id,
    );
    for id in &archived {
        profiles.profile_archive(id).expect("it is archived");
    }
    close(profiles);

    let profiles = start(&data, &dialog);
    let list = profiles.profile_list().expect("the profiles are listed");
    assert_eq!(list.len(), 1, "one profile is made: {list:?}");
    assert_eq!(list[0].kind, ProfileKind::Learner);
    assert_eq!(list[0].name, "");
    assert_eq!(list[0].archived_at, None);
    assert!(!archived.contains(&list[0].profile_id), "it is a new one");
}

/// A folder without the permission to write, which gets it back when this is dropped, so
/// that the test's folder can be removed, also after a failed assertion.
struct Locked(PathBuf);

impl Locked {
    fn new(folder: PathBuf) -> Self {
        fs::set_permissions(&folder, fs::Permissions::from_mode(0o500)).expect("set");
        Self(folder)
    }
}

impl Drop for Locked {
    fn drop(&mut self) {
        let _ = fs::set_permissions(&self.0, fs::Permissions::from_mode(0o700));
    }
}

/// File 02 section 4.17: an unfinished folder "is removed at the next start", and "only a
/// folder named by an ID is listed or opened". A leftover that cannot be removed does not
/// stop the start.
#[test]
fn s010_a_leftover_that_cannot_be_removed_does_not_stop_the_start() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let profiles = start(&data, &dialog);
    let list = listed(&profiles);
    close(profiles);

    let inner = data
        .join("profiles")
        .join(format!("{}.partial", Uuid::now_v7()))
        .join("inner");
    fs::create_dir_all(&inner).expect("the unfinished folder");
    fs::write(inner.join("file"), b"left over").expect("a file in it");
    // Declared after `scratch`, so dropped before it.
    let _locked = Locked::new(inner.clone());

    let started = learner::Profiles::new(&data, Box::new(dialog.clone()));
    let profiles = match started {
        Ok(profiles) => profiles,
        Err(refusal) => panic!("the start succeeds: {} {}", refusal.code, refusal.message),
    };
    assert!(inner.join("file").is_file(), "it could not be removed");
    assert_eq!(listed(&profiles), list, "the leftover is in no list");
}

/// A list whose added step ends the migration's transaction by itself and drops the table
/// of the attempts, before a step that fails. A table is dropped, and no row removed, since
/// no guard on the rows of the record refuses that.
fn breaking_migrations() -> Vec<M<'static>> {
    let mut list = learner::migrations();
    list.push(M::up("COMMIT; DROP TABLE attempt;"));
    list.push(M::up("this statement is no SQL"));
    list
}

/// File 02 section 4.17: "Migrations run, after a backup copy is taken". Section 6: "The
/// pre-migration backup is restored".
#[test]
fn s011_a_failed_migration_that_changed_the_record_is_restored_from_the_backup() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let mut profiles = start(&data, &Dialog::default());
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    close(profiles);
    let rows = record(&folder);
    let version = |connection: &Connection| -> i64 {
        connection
            .pragma_query_value(None, "user_version", |row| row.get(0))
            .expect("the version")
    };
    let before = version(&database(&folder));

    // The list does change a database that has no backup to come back from.
    let trial = scratch.file("trial.db");
    fs::copy(folder.join("user.db"), &trial).expect("a copy of the database");
    let mut unguarded = Connection::open(&trial).expect("the copy opens");
    Migrations::new(breaking_migrations())
        .to_latest(&mut unguarded)
        .expect_err("the last step fails");
    let left: i64 = unguarded
        .query_row(
            "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = 'attempt'",
            [],
            |row| row.get(0),
        )
        .expect("the tables are counted");
    assert_eq!(left, 0, "the drop outlasts the failed migration");

    refusal(learner::open_database(&folder, breaking_migrations()));
    assert_eq!(record(&folder), rows, "the record is as it was");
    assert_eq!(version(&database(&folder)), before);
    learner::open_database(&folder, learner::migrations())
        .expect("the original opens with the program's own list");
}
