//! The acceptance tests of unit `02.1`, one or more for each statement of
//! `acceptance/02.1/statements.md`, named by its number.

use std::fs;
use std::os::unix::fs::PermissionsExt;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{SystemTime, UNIX_EPOCH};

use acceptance_02_1::*;
use contracts::ProfileKind;
use rusqlite::types::Value;
use rusqlite_migration::M;
use uuid::{Uuid, Version};

fn now_ms() -> i64 {
    let since = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .expect("the clock is past 1970");
    i64::try_from(since.as_millis()).expect("a time fits")
}

/// Exports a profile to a file of the test's folder and returns the file's path.
fn export(
    scratch: &Scratch,
    profiles: &mut learner::Profiles,
    dialog: &Dialog,
    id: &str,
    include_unreferenced: bool,
) -> PathBuf {
    let file = scratch.file(&format!("export-{}", Uuid::now_v7()));
    dialog.export_at(Some(file.clone()));
    assert!(
        profiles
            .profile_export(id, include_unreferenced)
            .expect("the profile is exported"),
        "true once the archive is complete"
    );
    assert!(file.is_file(), "the file is written where the learner said");
    file
}

fn import(profiles: &mut learner::Profiles, dialog: &Dialog, file: &Path) -> learner::Profile {
    dialog.import_from_file(Some(file.to_path_buf()));
    profiles
        .profile_import()
        .expect("the file is taken")
        .expect("a file was chosen")
}

#[test]
fn s001_a_profile_is_created_with_its_folder_and_record() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let mut profiles = start(&data, &Dialog::default());
    let before = now_ms();
    let made = profiles
        .profile_create("Ada")
        .expect("a profile is created");
    let after = now_ms();

    assert_eq!(made.name, "Ada");
    assert_eq!(made.kind, ProfileKind::Learner);
    assert_eq!(made.archived_at, None);
    assert_eq!(made.copied_from, None);
    assert!((before..=after).contains(&made.created_at));
    let id = Uuid::parse_str(&made.profile_id).expect("the ID is a UUID");
    assert_eq!(id.get_version(), Some(Version::SortRand), "of version 7");

    let folder = folder_of(&data, &made.profile_id);
    let json: serde_json::Value = serde_json::from_slice(
        &fs::read(folder.join("profile.json")).expect("profile.json is there"),
    )
    .expect("profile.json is JSON");
    assert_eq!(json["profile_id"], made.profile_id.as_str());
    assert_eq!(json["name"], "Ada");
    assert_eq!(json["kind"], "learner");
    assert_eq!(json["created_at"], made.created_at);
    for field in ["format", "archived_at", "copied_from"] {
        assert!(json.get(field).is_some(), "profile.json holds {field}");
    }
    assert!(listed(&profiles).contains(&made.profile_id));

    profiles
        .profile_open(&made.profile_id)
        .expect("the profile is opened");
    let record = record(&folder);
    assert!(record.values().all(Vec::is_empty), "a new record is empty");
}

#[test]
fn s001_the_first_run_makes_one_learner_profile() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let first = {
        let profiles = start(&data, &Dialog::default());
        let list = profiles.profile_list().expect("the profiles are listed");
        assert_eq!(list.len(), 1);
        assert_eq!(list[0].kind, ProfileKind::Learner);
        list[0].profile_id.clone()
    };
    let profiles = start(&data, &Dialog::default());
    assert_eq!(listed(&profiles), vec![first], "a second start makes none");
}

#[test]
fn s001_a_duplicate_has_the_record_under_a_new_id() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let mut profiles = start(&data, &Dialog::default());
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    let rows = record(&folder);

    let copy = profiles
        .profile_duplicate(&original.profile_id)
        .expect("the profile is duplicated");
    assert_ne!(copy.profile_id, original.profile_id);
    assert_eq!(
        copy.copied_from.as_deref(),
        Some(original.profile_id.as_str())
    );
    let list = listed(&profiles);
    assert!(list.contains(&original.profile_id) && list.contains(&copy.profile_id));
    assert_eq!(record(&folder_of(&data, &copy.profile_id)), rows);
    assert_eq!(record(&folder), rows, "the original is as it was");
}

#[test]
fn s001_an_export_is_imported_again_beside_its_original() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    let rows = record(&folder);

    let file = export(&scratch, &mut profiles, &dialog, &original.profile_id, true);
    let copy = import(&mut profiles, &dialog, &file);
    assert_ne!(copy.profile_id, original.profile_id, "its ID is present");
    assert_eq!(
        copy.copied_from.as_deref(),
        Some(original.profile_id.as_str())
    );
    assert_eq!(copy.name, "Ada");
    assert_eq!(record(&folder_of(&data, &copy.profile_id)), rows);
    assert!(listed(&profiles).contains(&copy.profile_id));
}

#[test]
fn s001_an_import_into_another_data_folder_keeps_its_id() {
    let scratch = Scratch::new();
    let (data, other) = (scratch.data("data"), scratch.data("other"));
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    let rows = record(&folder);
    let file = export(&scratch, &mut profiles, &dialog, &original.profile_id, true);

    let mut elsewhere = start(&other, &dialog);
    let taken = import(&mut elsewhere, &dialog, &file);
    assert_eq!(taken.profile_id, original.profile_id);
    assert_eq!(taken.copied_from, None);
    assert_eq!(taken.created_at, original.created_at);
    assert_eq!(record(&folder_of(&other, &taken.profile_id)), rows);
}

#[test]
fn s001_a_dialog_with_no_choice_changes_nothing() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let entries = entries_of_profiles(&data);

    dialog.export_at(None);
    assert!(
        !profiles
            .profile_export(&original.profile_id, true)
            .expect("no choice is no error")
    );
    dialog.import_from_file(None);
    assert_eq!(
        profiles.profile_import().expect("no choice is no error"),
        None
    );
    assert_eq!(entries_of_profiles(&data), entries);
}

/// Runs `learner replay` on one profile's folder. The tool and its argument are unit
/// `02.3`'s; this test takes the form that `learner captures` has.
fn replay(folder: &Path) {
    let top = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..");
    let status = Command::new(env!("CARGO"))
        .args(["run", "--quiet", "--offline", "--locked"])
        .args(["--package", "learner", "--bin", "learner", "--", "replay"])
        .arg(folder)
        .current_dir(top)
        .status()
        .expect("cargo runs");
    assert!(status.success(), "learner replay ends well");
}

/// The derived tables of a profile, each with its rows in an order of their own values.
fn derived(folder: &Path) -> Vec<(&'static str, Vec<String>)> {
    let connection = database(folder);
    DERIVED
        .iter()
        .map(|&table| {
            let mut statement = connection
                .prepare(&format!("SELECT * FROM \"{table}\""))
                .unwrap_or_else(|error| panic!("the derived table {table}: {error}"));
            let width = statement.column_count();
            let mut found: Vec<String> = statement
                .query_map([], |row| {
                    let values: Result<Vec<Value>, _> = (0..width).map(|at| row.get(at)).collect();
                    Ok(format!("{:?}", values?))
                })
                .expect("the rows")
                .map(|row| row.expect("a row"))
                .collect();
            found.sort();
            (table, found)
        })
        .collect()
}

/// Waits for unit `02.3`, which builds replay.
#[test]
fn s002_an_exported_and_imported_profile_replays_to_the_same_state() {
    let scratch = Scratch::new();
    let (data, other) = (scratch.data("data"), scratch.data("other"));
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    let file = export(&scratch, &mut profiles, &dialog, &original.profile_id, true);
    let mut elsewhere = start(&other, &dialog);
    let taken = import(&mut elsewhere, &dialog, &file);
    close(profiles);
    close(elsewhere);
    let taken = folder_of(&other, &taken.profile_id);

    replay(&folder);
    replay(&taken);
    let state = derived(&folder);
    assert!(
        state.iter().any(|(_, rows)| !rows.is_empty()),
        "replay of three attempts leaves a state"
    );
    assert_eq!(derived(&taken), state);
}

#[test]
fn s003_every_attempt_row_of_a_duplicate_has_its_capture() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let mut profiles = start(&data, &Dialog::default());
    let original = new_profile(&mut profiles, "Ada");
    let seeded = seed(&folder_of(&data, &original.profile_id));

    let copy = profiles
        .profile_duplicate(&original.profile_id)
        .expect("the profile is duplicated");
    let folder = folder_of(&data, &copy.profile_id);
    assert_eq!(captures_of_rows(&folder), 2);
    for (path, bytes) in &seeded.named {
        assert_eq!(
            &fs::read(folder.join("captures").join(path)).expect("read"),
            bytes
        );
    }
}

#[test]
fn s003_every_attempt_row_of_an_export_has_its_capture() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let seeded = seed(&folder_of(&data, &original.profile_id));

    for (include_unreferenced, name) in [(true, "with"), (false, "without")] {
        let file = export(
            &scratch,
            &mut profiles,
            &dialog,
            &original.profile_id,
            include_unreferenced,
        );
        let other = scratch.data(name);
        let mut elsewhere = start(&other, &dialog);
        let taken = import(&mut elsewhere, &dialog, &file);
        let folder = folder_of(&other, &taken.profile_id);
        assert_eq!(captures_of_rows(&folder), 2);
        for (path, bytes) in &seeded.named {
            assert_eq!(
                &fs::read(folder.join("captures").join(path)).expect("read"),
                bytes
            );
        }
    }
}

/// A profile with its captures, one of them named by no attempt under a long name, its
/// export, and the store that made them. The export has been imported once, so that what a
/// test changes in it is the only cause of a refusal.
struct Exported {
    scratch: Scratch,
    data: PathBuf,
    dialog: Dialog,
    profiles: learner::Profiles,
    seeded: Seeded,
    stray: String,
    bytes: Vec<u8>,
}

impl Exported {
    fn new() -> Self {
        let scratch = Scratch::new();
        let data = scratch.data("data");
        let dialog = Dialog::default();
        let mut profiles = start(&data, &dialog);
        let original = new_profile(&mut profiles, "Ada");
        let folder = folder_of(&data, &original.profile_id);
        let seeded = seed(&folder);
        let stray = format!("2026/12/stray-{}", "z".repeat(180));
        put_capture(&folder, &stray, b"a take that was set aside");
        let file = export(&scratch, &mut profiles, &dialog, &original.profile_id, true);
        import(&mut profiles, &dialog, &file);
        let bytes = fs::read(&file).expect("the export is read");
        Self {
            scratch,
            data,
            dialog,
            profiles,
            seeded,
            stray,
            bytes,
        }
    }

    /// Imports the changed file, holds that it is refused and that nothing is unpacked, and
    /// returns the code.
    fn refused(&mut self, changed: &[u8]) -> String {
        let file = self.scratch.file("changed");
        fs::write(&file, changed).expect("the changed file is written");
        let entries = entries_of_profiles(&self.data);
        let list = listed(&self.profiles);
        self.dialog.import_from_file(Some(file));
        let code = refusal(self.profiles.profile_import());
        assert_eq!(
            entries_of_profiles(&self.data),
            entries,
            "nothing is unpacked"
        );
        assert_eq!(listed(&self.profiles), list);
        assert!(
            !files_under(&self.scratch.root)
                .keys()
                .any(|name| name.contains("escaped")),
            "nothing is written by the name that left the folder"
        );
        code
    }

    /// The export with the name of the capture that no attempt names changed to one of the
    /// same length, which `name` makes from the old one's length.
    fn renamed_stray(&self, name: impl Fn(&str, usize) -> String) -> Vec<u8> {
        let places = places_outside_database(&self.bytes, self.stray.as_bytes());
        assert!(!places.is_empty(), "the export holds the capture's name");
        let mut changed = self.bytes.clone();
        for at in places {
            let front: &[u8] = b"captures/";
            let start = if changed[..at].ends_with(front) {
                at - front.len()
            } else {
                at
            };
            let end = at + self.stray.len();
            let old = String::from_utf8(changed[start..end].to_vec()).expect("a name is text");
            let new = name(&old, old.len());
            assert_eq!(new.len(), old.len());
            changed[start..end].copy_from_slice(new.as_bytes());
        }
        changed
    }

    fn climbing(&self) -> Vec<u8> {
        self.renamed_stray(|old, length| {
            let front = if old.starts_with("captures/") {
                "captures/../../../../escaped-"
            } else {
                "../../../../escaped-"
            };
            format!("{front}{}", "e".repeat(length - front.len()))
        })
    }

    fn absolute(&self) -> Vec<u8> {
        let front = format!("{}/escaped-", self.scratch.root.display());
        self.renamed_stray(|_, length| {
            assert!(front.len() < length, "the name is long enough");
            format!("{front}{}", "e".repeat(length - front.len()))
        })
    }

    fn newer(&self) -> Vec<u8> {
        let mut changed = self.bytes.clone();
        make_database_newer(&mut changed);
        changed
    }

    /// The export with the name of one attempt's capture changed, so that the file holds no
    /// capture for that attempt, and the same bytes under a name that no attempt has.
    fn lacking(&self) -> Vec<u8> {
        let (path, _) = &self.seeded.named[0];
        let name = path.rsplit('/').next().expect("a file's name");
        assert!(name.starts_with(&self.seeded.attempts[0]));
        let places = places_outside_database(&self.bytes, name.as_bytes());
        assert!(!places.is_empty(), "the export holds the capture's name");
        let mut changed = self.bytes.clone();
        for at in places {
            changed[at] = b'f';
        }
        changed
    }
}

#[test]
fn s004_a_name_that_climbs_out_of_the_folder_is_refused() {
    let mut exported = Exported::new();
    let changed = exported.climbing();
    exported.refused(&changed);
}

#[test]
fn s004_an_absolute_name_is_refused() {
    let mut exported = Exported::new();
    let changed = exported.absolute();
    exported.refused(&changed);
}

#[test]
fn s004_a_database_newer_than_the_program_is_refused() {
    let mut exported = Exported::new();
    let changed = exported.newer();
    exported.refused(&changed);
}

#[test]
fn s004_a_path_outside_and_a_newer_database_have_their_own_codes() {
    let mut exported = Exported::new();
    let climbing = exported.climbing();
    let newer = exported.newer();
    assert_ne!(exported.refused(&climbing), exported.refused(&newer));
}

#[test]
fn s005_a_file_that_lacks_the_capture_of_an_attempt_is_refused() {
    let mut exported = Exported::new();
    let changed = exported.lacking();
    let code = exported.refused(&changed);
    let climbing = exported.climbing();
    let newer = exported.newer();
    assert_ne!(code, exported.refused(&climbing));
    assert_ne!(code, exported.refused(&newer));
}

#[test]
fn s006_an_attempt_with_no_capture_and_a_capture_with_no_attempt_are_taken() {
    let scratch = Scratch::new();
    let (data, other) = (scratch.data("data"), scratch.data("other"));
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    put_capture(
        &folder,
        "2026/12/set-aside.flac",
        b"a take that was set aside",
    );
    let rows = record(&folder);
    let file = export(&scratch, &mut profiles, &dialog, &original.profile_id, true);

    let mut elsewhere = start(&other, &dialog);
    let taken = import(&mut elsewhere, &dialog, &file);
    let taken = folder_of(&other, &taken.profile_id);
    assert_eq!(record(&taken), rows, "the attempt with no capture is there");
    assert_eq!(
        fs::read(taken.join("captures/2026/12/set-aside.flac")).expect("it is in the file"),
        b"a take that was set aside"
    );
}

#[test]
fn s007_an_export_with_a_voice_check_and_no_unnamed_captures_is_taken() {
    let scratch = Scratch::new();
    let (data, other) = (scratch.data("data"), scratch.data("other"));
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    let seeded = seed(&folder);
    let (_, voice_check) = seed_voice_check(&folder);
    put_capture(
        &folder,
        "2026/12/set-aside.flac",
        b"a take that was set aside",
    );
    let rows = record(&folder);
    let file = export(
        &scratch,
        &mut profiles,
        &dialog,
        &original.profile_id,
        false,
    );

    let mut elsewhere = start(&other, &dialog);
    let taken = import(&mut elsewhere, &dialog, &file);
    let taken = folder_of(&other, &taken.profile_id);
    assert_eq!(record(&taken), rows, "the calibration row is there");
    let captures = files_under(&taken.join("captures"));
    let mut wanted: Vec<&str> = seeded.named.iter().map(|(path, _)| path.as_str()).collect();
    wanted.sort_unstable();
    assert_eq!(
        captures.keys().map(String::as_str).collect::<Vec<_>>(),
        wanted,
        "neither the voice check nor the take is in the file"
    );
    assert!(
        folder.join("captures").join(voice_check).is_file(),
        "the original keeps it"
    );
}

#[test]
fn s008_a_capture_with_no_row_is_left_where_it_is() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    let stray = folder.join("captures/2026/12/no-row.strokes.json");
    put_capture(
        &folder,
        "2026/12/no-row.strokes.json",
        b"not a trace at all",
    );
    let rows = record(&folder);
    close(profiles);

    // Start and open read nothing of it: it cannot be read while they run.
    fs::set_permissions(&stray, fs::Permissions::from_mode(0o000)).expect("set");
    let mut profiles = start(&data, &dialog);
    profiles
        .profile_open(&original.profile_id)
        .expect("the profile opens");
    fs::set_permissions(&stray, fs::Permissions::from_mode(0o644)).expect("set");

    profiles
        .profile_duplicate(&original.profile_id)
        .expect("the profile is duplicated");
    let file = export(
        &scratch,
        &mut profiles,
        &dialog,
        &original.profile_id,
        false,
    );
    import(&mut profiles, &dialog, &file);
    assert_eq!(
        fs::read(&stray).expect("it is where it was"),
        b"not a trace at all"
    );
    assert_eq!(record(&folder), rows, "no row is made of it");
}

#[test]
fn s008_the_count_of_captures_is_of_those_that_no_attempt_names() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let mut profiles = start(&data, &Dialog::default());
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    put_capture(&folder, "2026/12/set-aside.flac", &[1; 10]);
    put_capture(&folder, "2027/01/abandoned.strokes.json", &[2; 5]);
    seed_voice_check(&folder);
    close(profiles);

    let counted = learner::count_captures(&folder).expect("the captures are counted");
    assert_eq!(
        counted.captures, 3,
        "the voice check is named by no attempt"
    );
    assert_eq!(counted.bytes, 10 + 5 + "the voice check".len() as u64);
}

#[test]
fn s009_a_guest_folder_left_behind_is_removed_at_start() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let kept = new_profile(&mut profiles, "Ada");
    let guest = profiles.profile_guest_start().expect("a guest starts");
    assert_eq!(guest.kind, ProfileKind::Guest);
    let folder = folder_of(&data, &guest.profile_id);
    assert!(folder.is_dir(), "the guest has a folder");
    close(profiles);

    let profiles = start(&data, &dialog);
    assert!(!folder.exists(), "the folder is removed");
    let list = listed(&profiles);
    assert!(!list.contains(&guest.profile_id));
    assert!(list.contains(&kept.profile_id), "a learner's profile stays");
}

#[test]
fn s010_a_folder_left_with_the_database_alone_is_no_profile_and_goes() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    let list = listed(&profiles);
    close(profiles);

    // What a duplicate that was stopped leaves: the database, under the new ID's name.
    let left = data
        .join("profiles")
        .join(format!("{}.partial", Uuid::now_v7()));
    fs::create_dir(&left).expect("the unfinished folder");
    fs::copy(folder.join("user.db"), left.join("user.db")).expect("its database");

    let profiles = start(&data, &dialog);
    assert!(!left.exists(), "its folder is gone after the next start");
    assert_eq!(listed(&profiles), list);
    assert!(folder.is_dir());
}

#[test]
fn s010_a_duplicate_that_stops_at_a_capture_leaves_no_profile() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let dialog = Dialog::default();
    let mut profiles = start(&data, &dialog);
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    let seeded = seed(&folder);
    let list = listed(&profiles);
    let entries = entries_of_profiles(&data);
    let capture = folder.join("captures").join(&seeded.named[0].0);
    fs::set_permissions(&capture, fs::Permissions::from_mode(0o000)).expect("set");

    refusal(profiles.profile_duplicate(&original.profile_id));
    assert_eq!(listed(&profiles), list);
    fs::set_permissions(&capture, fs::Permissions::from_mode(0o644)).expect("set");
    close(profiles);
    let profiles = start(&data, &dialog);
    assert_eq!(listed(&profiles), list);
    assert_eq!(entries_of_profiles(&data), entries, "no folder is left");
}

/// The version number of a profile's database and the statements that made its tables.
fn schema(folder: &Path) -> (i64, Vec<String>) {
    let connection = database(folder);
    let version = connection
        .pragma_query_value(None, "user_version", |row| row.get(0))
        .expect("the version");
    let mut statement = connection
        .prepare("SELECT sql FROM sqlite_master WHERE sql IS NOT NULL ORDER BY name")
        .expect("the schema");
    let tables = statement
        .query_map([], |row| row.get(0))
        .expect("the tables")
        .map(|table| table.expect("a table"))
        .collect();
    (version, tables)
}

#[test]
fn s011_a_failed_migration_leaves_the_original_intact() {
    let scratch = Scratch::new();
    let data = scratch.data("data");
    let mut profiles = start(&data, &Dialog::default());
    let original = new_profile(&mut profiles, "Ada");
    let folder = folder_of(&data, &original.profile_id);
    seed(&folder);
    close(profiles);
    let (rows, before) = (record(&folder), schema(&folder));
    assert_eq!(
        before.0,
        i64::try_from(learner::migrations().len()).expect("a count"),
        "a new profile has the crate's own list applied"
    );
    assert!(before.0 >= 1, "there is a first migration");

    let mut list = learner::migrations();
    list.push(M::up(
        "CREATE TABLE added (x INTEGER); DELETE FROM attempt;",
    ));
    list.push(M::up("this statement is no SQL"));
    let opened = learner::open_database(&folder, list);
    refusal(opened);

    assert_eq!(schema(&folder), before);
    assert_eq!(record(&folder), rows);
    learner::open_database(&folder, learner::migrations())
        .expect("the original opens with the program's own list");
}
