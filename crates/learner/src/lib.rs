//! The learner model and its scheduler, which `docs/architecture/02-learner-model.md`
//! specifies.
//!
//! This is the interface of the profile store (step 1 of section 8), with empty bodies.

use std::path::{Path, PathBuf};

use contracts::{BoundaryError, ProfileKind};
use rusqlite::Connection;
use rusqlite_migration::M;
use serde::{Deserialize, Serialize};

/// A profile as `profile.json` holds it (file 00 section 8.1) and as the profile commands
/// return it (file 02 section 3.1).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize, specta::Type)]
pub struct Profile {
    pub format: u32,
    pub profile_id: String,
    /// The display name, as text. The profile of the first run has none.
    pub name: String,
    pub kind: ProfileKind,
    /// UTC milliseconds since 1970. The bindings cannot carry a whole number of 64 bits,
    /// and a time of today is far inside what a number of the page holds exactly, so the
    /// type given here is only one that the bindings write as `number`.
    #[specta(type = u32)]
    pub created_at: i64,
    #[specta(type = Option<u32>)]
    pub archived_at: Option<i64>,
    pub copied_from: Option<String>,
}

/// The file dialog, which the core opens itself (file 02 section 3.1), so that the web view
/// holds no path of an archive. Each method gives nothing where the learner chose no file.
pub trait Chooser: Send {
    /// Asks where an export is to be written.
    fn export_to(&self) -> Option<PathBuf>;
    /// Asks which file is to be imported.
    fn import_from(&self) -> Option<PathBuf>;
}

/// The captures of one profile that no attempt names (file 02 section 4.17), as
/// `learner captures` reports them.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
pub struct CaptureCount {
    pub captures: u64,
    pub bytes: u64,
}

/// Counts the captures of one profile's folder that no attempt names, and their bytes.
///
/// # Errors
///
/// Not built yet.
pub fn count_captures(_profile_folder: &Path) -> Result<CaptureCount, BoundaryError<()>> {
    unbuilt()
}

/// The program's own migrations of `user.db`, in order. None is written yet.
#[must_use]
pub fn migrations() -> Vec<M<'static>> {
    Vec::new()
}

/// Opens the `user.db` of one profile's folder, after bringing it forward by `migrations`.
/// The program gives the list of [`migrations`]. A backup copy is taken before a migration,
/// and where one fails it is restored.
///
/// # Errors
///
/// Not built yet.
pub fn open_database(
    _profile_folder: &Path,
    _migrations: Vec<M<'static>>,
) -> Result<Connection, BoundaryError<()>> {
    unbuilt()
}

/// The profile store: the profiles under one data folder, which holds `profiles/` (file 00
/// section 8), and which of them is open.
pub struct Profiles;

impl Profiles {
    /// The start: removes what a crash left behind, and on a folder with no profile makes
    /// the one `learner` profile of the first run.
    ///
    /// # Errors
    ///
    /// Not built yet: the empty store does nothing.
    pub fn new(_data_folder: &Path, _chooser: Box<dyn Chooser>) -> Result<Self, BoundaryError<()>> {
        Ok(Self)
    }

    /// The visible profiles.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_list(&self) -> Result<Vec<Profile>, BoundaryError<()>> {
        unbuilt()
    }

    /// Creates a learner profile.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_create(&mut self, _name: &str) -> Result<Profile, BoundaryError<()>> {
        unbuilt()
    }

    /// Renames a profile.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_rename(&mut self, _id: &str, _name: &str) -> Result<Profile, BoundaryError<()>> {
        unbuilt()
    }

    /// Opens a profile, after migration.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_open(&mut self, _id: &str) -> Result<Profile, BoundaryError<()>> {
        unbuilt()
    }

    /// Copies a profile under a new ID.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_duplicate(&mut self, _id: &str) -> Result<Profile, BoundaryError<()>> {
        unbuilt()
    }

    /// Imports the file that the learner chooses, or gives nothing where none is chosen.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_import(&mut self) -> Result<Option<Profile>, BoundaryError<()>> {
        unbuilt()
    }

    /// Exports a profile to the place that the learner chooses: false where none is chosen.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_export(
        &mut self,
        _id: &str,
        _include_unreferenced: bool,
    ) -> Result<bool, BoundaryError<()>> {
        unbuilt()
    }

    /// Hides a profile.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_archive(&mut self, _id: &str) -> Result<(), BoundaryError<()>> {
        unbuilt()
    }

    /// Removes a profile's folder.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_delete(&mut self, _id: &str) -> Result<(), BoundaryError<()>> {
        unbuilt()
    }

    /// Creates a guest profile and returns it.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_guest_start(&mut self) -> Result<Profile, BoundaryError<()>> {
        unbuilt()
    }

    /// Closes the guest profile and removes it.
    ///
    /// # Errors
    ///
    /// Not built yet.
    pub fn profile_guest_end(&mut self) -> Result<(), BoundaryError<()>> {
        unbuilt()
    }
}

/// What an empty body returns.
fn unbuilt<T>() -> Result<T, BoundaryError<()>> {
    Err(BoundaryError {
        code: "profile.unbuilt".to_owned(),
        message: "The profile store is not built yet.".to_owned(),
        detail: (),
    })
}
