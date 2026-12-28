//! What no statement of step 1 tries of file 02 section 4.17: renaming, archiving, deleting,
//! a guest's end, and which profile is open after the open one is gone. A profile is known
//! to be open here by what its deletion brings about.

use std::fs;
use std::path::PathBuf;

use contracts::ProfileKind;
use learner::{Chooser, Profiles};
use uuid::Uuid;

/// A dialog that is never answered, so that none of the system's is opened.
struct NoDialog;

impl Chooser for NoDialog {
    fn export_to(&self) -> Option<PathBuf> {
        None
    }

    fn import_from(&self) -> Option<PathBuf> {
        None
    }
}

struct Folder(PathBuf);

impl Folder {
    fn new() -> Self {
        Self(std::env::temp_dir().join(format!("learner-lifecycle-{}", Uuid::now_v7())))
    }

    fn start(&self) -> Profiles {
        Profiles::new(&self.0, Box::new(NoDialog)).expect("the store starts")
    }

    fn entries(&self) -> usize {
        fs::read_dir(self.0.join("profiles"))
            .expect("profiles/")
            .count()
    }
}

impl Drop for Folder {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.0);
    }
}

fn ids(profiles: &Profiles) -> Vec<String> {
    let list = profiles.profile_list().expect("listed");
    list.into_iter().map(|profile| profile.profile_id).collect()
}

#[test]
fn a_new_name_is_kept_in_nfc() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let id = ids(&profiles).remove(0);
    let renamed = profiles.profile_rename(&id, "Ade\u{301}").expect("renamed");
    assert_eq!(renamed.name, "Ad\u{e9}");
    assert_eq!(folder.start().profile_list().expect("listed")[0], renamed);
}

#[test]
fn an_id_that_is_no_id_reaches_no_folder() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let id = ids(&profiles).remove(0);
    // A profile.json where `..` leads from `profiles/`, for a store that would follow it.
    let identity = folder.0.join("profiles").join(id).join("profile.json");
    let outside = folder.0.join("profile.json");
    fs::copy(identity, &outside).expect("copied");
    let before = fs::read(&outside).expect("read");
    for id in ["..", "../..", "", "no-such", &Uuid::now_v7().to_string()] {
        let refusal = profiles.profile_rename(id, "Ada").expect_err("refused");
        assert_eq!(refusal.code, "profile.unknown", "{id}");
    }
    assert_eq!(fs::read(&outside).expect("read"), before);
}

#[test]
fn an_archived_profile_is_hidden_and_kept() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let first = ids(&profiles).remove(0);
    let other = profiles.profile_create("Ada").expect("made").profile_id;
    profiles.profile_archive(&other).expect("archived");
    assert_eq!(ids(&profiles), [first]);
    assert!(folder.0.join("profiles").join(other).is_dir());
}

#[test]
fn archiving_the_only_profile_while_it_is_open_makes_a_new_one() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let first = ids(&profiles).remove(0);
    profiles.profile_open(&first).expect("opened");
    profiles.profile_archive(&first).expect("archived");
    let next = ids(&profiles);
    assert_eq!(next.len(), 1);
    assert_ne!(next[0], first);
}

#[test]
fn after_the_open_one_is_deleted_the_one_used_before_it_is_open() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let first = ids(&profiles).remove(0);
    let used = profiles.profile_create("used").expect("made").profile_id;
    let last = profiles.profile_create("last").expect("made").profile_id;
    for id in [&first, &used, &last] {
        profiles.profile_open(id).expect("opened");
    }
    profiles.profile_delete(&last).expect("deleted");

    // `used` should be open now. Without its database it cannot be opened again, so were
    // `first` the open one, deleting it would have to make a new profile.
    let record = folder.0.join("profiles").join(&used).join("user.db");
    fs::remove_file(record).expect("removed");
    profiles.profile_delete(&first).expect("deleted");
    assert_eq!(ids(&profiles), std::slice::from_ref(&used), "none was made");

    // And it was open, not merely left: deleting it makes a new one.
    profiles.profile_delete(&used).expect("deleted");
    let next = ids(&profiles);
    assert_eq!(next.len(), 1);
    assert_ne!(next[0], used);
    assert_eq!(folder.entries(), 1);
}

#[test]
fn a_guest_is_removed_when_its_session_ends() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let first = ids(&profiles).remove(0);
    profiles.profile_open(&first).expect("opened");
    assert_eq!(
        profiles.profile_guest_end().expect_err("none").code,
        "profile.no_guest"
    );
    let guest = profiles.profile_guest_start().expect("a guest");
    assert_eq!(guest.kind, ProfileKind::Guest);
    assert_eq!(
        profiles.profile_guest_start().expect_err("one").code,
        "profile.guest_under_way"
    );
    profiles.profile_guest_end().expect("ended");
    assert_eq!(ids(&profiles), [first]);
    assert_eq!(folder.entries(), 1);
}

#[test]
fn a_profile_without_its_database_is_not_opened_and_gets_no_new_one() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let id = ids(&profiles).remove(0);
    let database = folder.0.join("profiles").join(&id).join("user.db");
    fs::remove_file(&database).expect("removed");
    let refusal = profiles.profile_open(&id).expect_err("refused");
    assert_eq!(refusal.code, "profile.damaged");
    assert!(!database.exists());
    assert_eq!(ids(&profiles), [id]);
}

#[test]
fn a_profile_whose_database_was_emptied_is_not_given_an_empty_record() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let id = ids(&profiles).remove(0);
    let database = folder.0.join("profiles").join(&id).join("user.db");
    fs::write(&database, []).expect("emptied");
    let refusal = profiles.profile_open(&id).expect_err("refused");
    assert_eq!(refusal.code, "profile.damaged");
    assert_eq!(fs::metadata(&database).expect("there").len(), 0);
}

#[test]
fn profile_json_does_not_hold_damaged_and_a_returned_profile_does() {
    let folder = Folder::new();
    let mut profiles = folder.start();
    let id = ids(&profiles).remove(0);
    let file = folder.0.join("profiles").join(&id);
    let held = || {
        let bytes = fs::read(file.join("profile.json")).expect("read");
        let fields: serde_json::Value = serde_json::from_slice(&bytes).expect("JSON");
        fields.get("damaged").is_some()
    };
    assert!(!held(), "as it is made");

    fs::remove_file(file.join("user.db")).expect("removed");
    let renamed = profiles.profile_rename(&id, "Ada").expect("renamed");
    assert!(renamed.damaged);
    assert_eq!(
        serde_json::to_value(&renamed).expect("JSON")["damaged"],
        true
    );
    assert!(!held(), "as it is written again");
    assert_eq!(folder.start().profile_list().expect("listed"), [renamed]);
}
