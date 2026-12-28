//! The profile store (file 02 sections 3.1 and 4.17): the folders under `profiles/`, the
//! one that is open, and the profile commands.
//!
//! A folder under `profiles/` is a profile when its name is an ID. A copy or an import is
//! made in a folder that ends `.partial` and takes its ID as its name when it is whole, and
//! a folder that is being deleted is renamed the same way first. Work that must not lie in
//! `profiles/`, a database that is checked before an import and the copy that an export is
//! read from, lies in `staging.partial` of the data folder. The start removes all of these.

use std::collections::BTreeSet;
use std::fs::{self, File};
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

use contracts::{BoundaryError, ProfileKind};
use icu_normalizer::ComposingNormalizerBorrowed;
use rusqlite::Connection;
use uuid::Uuid;

use crate::database::{
    DATABASE, copy_database, create_database, migrations, named_captures, open_database,
    open_existing, open_record, schema_version,
};
use crate::error::{Result, database, refuse, storage};
use crate::files::{
    CAPTURES, IDENTITY, IDENTITY_FORMAT, capture_file, captures, every_named_capture,
    parse_identity, read_identity, write_identity,
};
use crate::{Chooser, Profile, archive};

/// The end of the name of a folder that is no profile yet, or no longer one.
const PARTIAL: &str = ".partial";
/// The folder of the data folder in which an import is checked and an export is made.
const STAGING: &str = "staging.partial";

/// The profile store: the profiles under one data folder, which holds `profiles/` (file 00
/// section 8), and which of them is open.
pub struct Profiles {
    data: PathBuf,
    chooser: Box<dyn Chooser>,
    open: Option<Open>,
    /// The profiles that were open before the one open now, the latest last.
    used: Vec<String>,
    /// The guest whose session is under way.
    guest: Option<String>,
}

struct Open {
    id: String,
    /// Held for as long as the profile is open, and closed by dropping it.
    _database: Connection,
}

impl Profiles {
    /// The start: removes what a crash left behind, and where it finds no visible profile
    /// makes one `learner` profile as at the first run. No profile is open after it.
    ///
    /// # Errors
    ///
    /// `profile.storage` where the folders cannot be read or made, or a guest's folder
    /// cannot be renamed, and
    /// `profile.database` or `profile.migration` where the first profile cannot be made.
    pub fn new(data_folder: &Path, chooser: Box<dyn Chooser>) -> Result<Self> {
        let store = Self {
            data: data_folder.to_path_buf(),
            chooser,
            open: None,
            used: Vec::new(),
            guest: None,
        };
        fs::create_dir_all(store.profiles_folder()).map_err(|error| storage(&error))?;
        // What cannot be removed stays in no list and is tried again at the next start: a
        // start that failed for it would leave a program that does not start.
        let _ = remove_folder(&store.data.join(STAGING));
        for entry in fs::read_dir(store.profiles_folder()).map_err(|error| storage(&error))? {
            let entry = entry.map_err(|error| storage(&error))?;
            if entry.file_name().to_string_lossy().ends_with(PARTIAL) && entry.path().is_dir() {
                let _ = remove_folder(&entry.path());
            }
        }
        for profile in store.all()? {
            if profile.kind == ProfileKind::Guest {
                let removed = store.remove_profile(&profile.profile_id);
                // A guest whose folder could not even be renamed would still be listed.
                if store.folder(&profile.profile_id).exists() {
                    removed?;
                }
            }
        }
        if store.profile_list()?.is_empty() {
            store.create("", ProfileKind::Learner)?;
        }
        Ok(store)
    }

    /// The visible profiles, the oldest first.
    ///
    /// # Errors
    ///
    /// `profile.storage` where `profiles/` cannot be read.
    pub fn profile_list(&self) -> Result<Vec<Profile>> {
        let mut profiles = self.all()?;
        profiles.retain(|profile| profile.archived_at.is_none());
        profiles.sort_by(|a, b| (a.created_at, &a.profile_id).cmp(&(b.created_at, &b.profile_id)));
        Ok(profiles)
    }

    /// Creates a learner profile.
    ///
    /// # Errors
    ///
    /// `profile.storage`, `profile.database` or `profile.migration` where it cannot be made.
    pub fn profile_create(&mut self, name: &str) -> Result<Profile> {
        self.create(name, ProfileKind::Learner)
    }

    /// Renames a profile.
    ///
    /// # Errors
    ///
    /// `profile.unknown` where there is no such profile, and `profile.storage`.
    pub fn profile_rename(&mut self, id: &str, name: &str) -> Result<Profile> {
        let mut profile = self.find(id)?;
        profile.name = composed(name);
        write_identity(&self.folder(id), &profile)?;
        Ok(profile)
    }

    /// Opens a profile, after migration. The one that was open is closed first, and is
    /// opened again where the other cannot be.
    ///
    /// # Errors
    ///
    /// `profile.unknown` where there is no such profile, `profile.archived` where it is
    /// hidden, and the refusals of [`open_database`].
    pub fn profile_open(&mut self, id: &str) -> Result<Profile> {
        let profile = self.find(id)?;
        if profile.archived_at.is_some() {
            return Err(refuse("archived", "This profile is archived."));
        }
        let previous = self.open.take().map(|open| open.id);
        match open_database(&self.folder(id), migrations()) {
            Ok(connection) => {
                self.used.retain(|used| used != id);
                if let Some(previous) = previous.filter(|previous| previous != id) {
                    self.used.retain(|used| *used != previous);
                    self.used.push(previous);
                }
                self.open = Some(Open {
                    id: id.to_owned(),
                    _database: connection,
                });
                Ok(profile)
            }
            Err(refusal) => {
                // The refusal of the profile that was asked for is the one to tell.
                self.open = previous.and_then(|id| {
                    let database = open_database(&self.folder(&id), migrations()).ok()?;
                    Some(Open {
                        id,
                        _database: database,
                    })
                });
                Err(refusal)
            }
        }
    }

    /// Copies a profile under a new ID: the database first, then the captures.
    ///
    /// # Errors
    ///
    /// `profile.unknown`, `profile.damaged`, `profile.capture_missing` where an attempt of
    /// the profile has lost its capture, `profile.storage` and `profile.database`.
    pub fn profile_duplicate(&mut self, id: &str) -> Result<Profile> {
        let mut copy = self.find(id)?;
        let source = self.folder(id);
        copy.copied_from = Some(copy.profile_id);
        copy.profile_id = new_id();
        self.make(&copy, |partial| {
            let (original, _) = open_record(&source.join(DATABASE))?;
            copy_database(&original, &partial.join(DATABASE))?;
            let found = captures(&source)?;
            fs::create_dir(partial.join(CAPTURES)).map_err(|error| storage(&error))?;
            for path in &found {
                let to = capture_file(partial, path);
                if let Some(folder) = to.parent() {
                    fs::create_dir_all(folder).map_err(|error| storage(&error))?;
                }
                fs::copy(capture_file(&source, path), to).map_err(|error| storage(&error))?;
            }
            let copied = open_existing(&partial.join(DATABASE))?;
            let named = named_captures(&copied).map_err(|error| database(&error))?;
            every_named_capture(&named, &found)
        })?;
        Ok(copy)
    }

    /// Imports the file that the learner chooses, or gives nothing where none is chosen.
    ///
    /// # Errors
    ///
    /// One code for each check of file 02 section 4.17 that the file fails:
    /// `profile.import_read`, `import_not_export`, `import_format`, `import_broken`,
    /// `import_path`, `import_layout`, `import_name_twice`, `import_no_profile`,
    /// `import_no_database`, `import_database`, `import_newer` and
    /// `import_capture_missing`. Nothing is unpacked then. `profile.storage`,
    /// `profile.database` and `profile.migration` where the unpacking fails.
    pub fn profile_import(&mut self) -> Result<Option<Profile>> {
        let Some(path) = self.chooser.import_from() else {
            return Ok(None);
        };
        let mut file = File::open(path).map_err(|error| archive::unreadable(&error))?;
        let entries = archive::read_index(&mut file)?;

        let identity = entries
            .iter()
            .find(|entry| entry.name == IDENTITY)
            .filter(|entry| entry.length <= 1 << 20)
            .ok_or_else(no_identity)?;
        let database_entry = entries
            .iter()
            .find(|entry| entry.name == DATABASE)
            .ok_or_else(|| refuse("import_no_database", "The file holds no database."))?;

        let (mut profile, named) = self.staged(|staging| {
            let identity_file = staging.join(IDENTITY);
            archive::extract(&mut file, identity, &identity_file)?;
            let bytes = fs::read(identity_file).map_err(|error| storage(&error))?;
            let profile = parse_identity(&bytes)
                .filter(|profile| is_id(&profile.profile_id))
                .ok_or_else(no_identity)?;
            let database_file = staging.join(DATABASE);
            archive::extract(&mut file, database_entry, &database_file)?;
            Ok((profile, check_database(&database_file)?))
        })?;
        let held: BTreeSet<&str> = entries.iter().map(|entry| entry.name.as_str()).collect();
        for capture in &named {
            if !held.contains(format!("{CAPTURES}/{capture}").as_str()) {
                return Err(refuse(
                    "import_capture_missing",
                    format!("The file lacks the capture of an attempt: {capture}."),
                ));
            }
        }

        let taken = fs::symlink_metadata(self.folder(&profile.profile_id)).is_ok();
        if taken {
            profile.copied_from = Some(profile.profile_id);
            profile.profile_id = new_id();
        }
        self.make(&profile, |partial| {
            fs::create_dir(partial.join(CAPTURES)).map_err(|error| storage(&error))?;
            for entry in entries.iter().filter(|entry| entry.name != IDENTITY) {
                // `read_index` has held every name to stay inside the folder.
                archive::extract(&mut file, entry, &partial.join(&entry.name))?;
            }
            open_database(partial, migrations()).map(drop)
        })?;
        Ok(Some(profile))
    }

    /// Exports a profile to the place that the learner chooses: false where none is chosen.
    ///
    /// # Errors
    ///
    /// `profile.unknown`, `profile.damaged`, `profile.capture_missing` where an attempt of
    /// the profile has lost its capture, `profile.storage` and `profile.database`.
    pub fn profile_export(&mut self, id: &str, include_unreferenced: bool) -> Result<bool> {
        self.find(id)?;
        let Some(destination) = self.chooser.export_to() else {
            return Ok(false);
        };
        let source = self.folder(id);
        self.staged(|staging| {
            let copy = staging.join(DATABASE);
            copy_database(&open_record(&source.join(DATABASE))?.0, &copy)?;
            let named = named_captures(&open_existing(&copy)?).map_err(|e| database(&e))?;
            let found = captures(&source)?;
            every_named_capture(&named, &found)?;

            let mut files = vec![(DATABASE.to_owned(), copy)];
            files.extend(
                found
                    .iter()
                    .filter(|path| include_unreferenced || named.contains(*path))
                    .map(|path| (format!("{CAPTURES}/{path}"), capture_file(&source, path))),
            );
            files.push((IDENTITY.to_owned(), source.join(IDENTITY)));
            write_export(&destination, &files)
        })?;
        Ok(true)
    }

    /// Hides a profile. Where it was open, another is opened.
    ///
    /// # Errors
    ///
    /// `profile.unknown`, `profile.storage`, and where the open profile is archived and no
    /// other can be opened or made, the refusal of that.
    pub fn profile_archive(&mut self, id: &str) -> Result<()> {
        let mut profile = self.find(id)?;
        if profile.archived_at.is_none() {
            profile.archived_at = Some(now_ms());
            write_identity(&self.folder(id), &profile)?;
        }
        self.leave(id)
    }

    /// Removes a profile's folder. Where it was open, another is opened.
    ///
    /// # Errors
    ///
    /// `profile.unknown`, `profile.storage`, and where the open profile is deleted and no
    /// other can be opened or made, the refusal of that.
    pub fn profile_delete(&mut self, id: &str) -> Result<()> {
        self.find(id)?;
        let removed = self.remove_profile(id);
        if self.folder(id).exists() {
            return removed;
        }
        if self.guest.as_deref() == Some(id) {
            self.guest = None;
        }
        self.leave(id)?;
        removed
    }

    /// Creates a guest profile, opens it and returns it.
    ///
    /// # Errors
    ///
    /// `profile.guest_under_way` where there is a guest already, and the refusals of
    /// [`Self::profile_create`] and [`Self::profile_open`].
    pub fn profile_guest_start(&mut self) -> Result<Profile> {
        if self.guest.is_some() {
            return Err(refuse("guest_under_way", "A guest is here already."));
        }
        let guest = self.create("", ProfileKind::Guest)?;
        if let Err(refusal) = self.profile_open(&guest.profile_id) {
            self.remove_profile(&guest.profile_id)?;
            return Err(refusal);
        }
        self.guest = Some(guest.profile_id.clone());
        Ok(guest)
    }

    /// Closes the guest profile and removes it.
    ///
    /// # Errors
    ///
    /// `profile.no_guest` where there is no guest, and the refusals of
    /// [`Self::profile_delete`].
    pub fn profile_guest_end(&mut self) -> Result<()> {
        let Some(id) = self.guest.clone() else {
            return Err(refuse("no_guest", "There is no guest to end."));
        };
        self.profile_delete(&id)
    }

    fn profiles_folder(&self) -> PathBuf {
        self.data.join("profiles")
    }

    fn folder(&self, id: &str) -> PathBuf {
        self.profiles_folder().join(id)
    }

    /// The profile of an ID. The ID comes from outside, so it is held to the form of one
    /// before it is made part of a path.
    fn find(&self, id: &str) -> Result<Profile> {
        is_id(id)
            .then(|| read_identity(&self.folder(id)))
            .flatten()
            .map(|mut profile| {
                id.clone_into(&mut profile.profile_id);
                profile.damaged = open_record(&self.folder(id).join(DATABASE)).is_err();
                profile
            })
            .ok_or_else(|| refuse("unknown", "There is no such profile."))
    }

    /// Every profile, the hidden ones among them.
    fn all(&self) -> Result<Vec<Profile>> {
        let mut profiles = Vec::new();
        for entry in fs::read_dir(self.profiles_folder()).map_err(|error| storage(&error))? {
            let entry = entry.map_err(|error| storage(&error))?;
            if let Ok(name) = entry.file_name().into_string()
                && let Ok(profile) = self.find(&name)
            {
                profiles.push(profile);
            }
        }
        Ok(profiles)
    }

    /// Makes a new profile with an empty record.
    fn create(&self, name: &str, kind: ProfileKind) -> Result<Profile> {
        let profile = Profile {
            format: IDENTITY_FORMAT,
            profile_id: new_id(),
            name: composed(name),
            kind,
            created_at: now_ms(),
            archived_at: None,
            copied_from: None,
            damaged: false,
        };
        self.make(&profile, |partial| {
            create_database(partial)?;
            fs::create_dir(partial.join(CAPTURES)).map_err(|error| storage(&error))
        })?;
        Ok(profile)
    }

    /// Makes the folder of a profile, which `fill` puts the database and the captures into.
    /// It takes the profile's ID as its name only when it is whole, and where anything
    /// fails it is removed.
    fn make(&self, profile: &Profile, fill: impl FnOnce(&Path) -> Result<()>) -> Result<()> {
        let folder = self.folder(&profile.profile_id);
        let partial = self.folder(&format!("{}{PARTIAL}", profile.profile_id));
        fs::create_dir(&partial).map_err(|error| storage(&error))?;
        let made = fill(&partial)
            .and_then(|()| write_identity(&partial, profile))
            .and_then(|()| fs::rename(&partial, folder).map_err(|error| storage(&error)));
        if made.is_err() {
            // The first failure is the one to tell, and the start removes what stays.
            let _ = fs::remove_dir_all(&partial);
        }
        made
    }

    /// Does some work in the staging folder, which is empty before it and gone after it.
    fn staged<T>(&self, work: impl FnOnce(&Path) -> Result<T>) -> Result<T> {
        let staging = self.data.join(STAGING);
        remove_folder(&staging)?;
        fs::create_dir(&staging).map_err(|error| storage(&error))?;
        let done = work(&staging);
        // What cannot be removed now is removed before it is next used, or at the start.
        let _ = fs::remove_dir_all(&staging);
        done
    }

    /// Removes a profile's folder, which is first renamed, so that one half removed is no
    /// profile.
    fn remove_profile(&self, id: &str) -> Result<()> {
        let partial = self.folder(&format!("{id}{PARTIAL}"));
        fs::rename(self.folder(id), &partial).map_err(|error| storage(&error))?;
        remove_folder(&partial)
    }

    /// After a profile is archived or deleted: forgets it, and where it was the open one,
    /// opens the profile used last before it, or a new one made as at the first run.
    fn leave(&mut self, id: &str) -> Result<()> {
        self.used.retain(|used| used != id);
        if self.open.as_ref().is_none_or(|open| open.id != id) {
            return Ok(());
        }
        self.open = None;

        // Those used in this run, the latest first. Then the others, the one whose record
        // was written last first.
        let mut others: Vec<(SystemTime, String)> = self
            .all()?
            .into_iter()
            .map(|profile| {
                let written = fs::metadata(self.folder(&profile.profile_id).join(DATABASE))
                    .and_then(|metadata| metadata.modified())
                    .unwrap_or(UNIX_EPOCH);
                (written, profile.profile_id)
            })
            .collect();
        others.sort_by(|a, b| b.cmp(a));
        let candidates: Vec<String> = self
            .used
            .iter()
            .rev()
            .cloned()
            .chain(others.into_iter().map(|(_, id)| id))
            .collect();
        for candidate in candidates {
            let may_open = self.find(&candidate).is_ok_and(|profile| {
                profile.kind == ProfileKind::Learner && profile.archived_at.is_none()
            });
            if may_open && candidate != id && self.profile_open(&candidate).is_ok() {
                return Ok(());
            }
        }
        let first = self.create("", ProfileKind::Learner)?;
        self.profile_open(&first.profile_id).map(drop)
    }
}

/// Whether a text is an ID as this program writes one, which is also a folder's name.
fn is_id(text: &str) -> bool {
    Uuid::parse_str(text).is_ok_and(|id| id.to_string() == text)
}

fn new_id() -> String {
    Uuid::now_v7().to_string()
}

/// A name in NFC (file 00 section 11).
fn composed(name: &str) -> String {
    ComposingNormalizerBorrowed::new_nfc()
        .normalize(name)
        .into_owned()
}

/// UTC milliseconds since 1970. A clock set before then reads as 0.
fn now_ms() -> i64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .ok()
        .and_then(|since| i64::try_from(since.as_millis()).ok())
        .unwrap_or(0)
}

/// Removes a folder with all in it, where it is there.
fn remove_folder(folder: &Path) -> Result<()> {
    match fs::remove_dir_all(folder) {
        Err(error) if error.kind() != io::ErrorKind::NotFound => Err(storage(&error)),
        _ => Ok(()),
    }
}

fn no_identity() -> BoundaryError<()> {
    refuse(
        "import_no_profile",
        "The file holds no profile.json that this version of the program reads.",
    )
}

/// The checks of an import that need its database, made on a copy of it outside
/// `profiles/`. Gives the captures that its attempts name.
fn check_database(path: &Path) -> Result<BTreeSet<String>> {
    let not_read = || refuse("import_database", "The file's database does not open.");
    let connection = open_existing(path).map_err(|_| not_read())?;
    let version = schema_version(&connection).map_err(|_| not_read())?;
    if usize::try_from(version).map_or(true, |version| version > migrations().len()) {
        return Err(refuse(
            "import_newer",
            "The file was made by a newer version of the program.",
        ));
    }
    let sound: String = connection
        .query_row("PRAGMA quick_check(1)", [], |row| row.get(0))
        .map_err(|_| not_read())?;
    if version == 0 || sound != "ok" {
        return Err(not_read());
    }
    named_captures(&connection).map_err(|_| not_read())
}

/// Writes an export beside its place, and gives it the name only when it is whole.
fn write_export(destination: &Path, files: &[(String, PathBuf)]) -> Result<()> {
    let beside = destination.with_file_name(format!(".{}{PARTIAL}", new_id()));
    let written = (|| {
        let mut out = io::BufWriter::new(File::create_new(&beside).map_err(|e| storage(&e))?);
        archive::write(
            &mut out,
            files
                .iter()
                .map(|(name, path)| (name.clone(), path.as_path())),
        )?;
        out.flush().map_err(|error| storage(&error))?;
        out.get_ref().sync_all().map_err(|error| storage(&error))?;
        fs::rename(&beside, destination).map_err(|error| storage(&error))
    })();
    if written.is_err() {
        // The first failure is the one to tell.
        let _ = fs::remove_file(&beside);
    }
    written
}
