//! The learner model and its scheduler, which `docs/architecture/02-learner-model.md`
//! specifies.
//!
//! So far it holds the profile store (step 1 of section 8): the profiles under one data
//! folder ([`Profiles`]), a profile's `user.db` with its migrations ([`open_database`]), and
//! the count of the captures that no attempt names ([`count_captures`]); and the lasting
//! record (step 2), which an open profile's [`Learner`] writes and which the database holds
//! against change.

use std::path::PathBuf;

use contracts::ProfileKind;
use serde::{Deserialize, Serialize};

mod archive;
mod database;
mod error;
mod files;
mod lasting;
mod record;
mod settings;
mod store;

pub use database::{migrations, open_database};
pub use files::{CaptureCount, count_captures};
pub use record::{About, Attempt, AttemptPart, FollowUp, Learner, Recorded};
pub use store::Profiles;

/// A profile as the profile commands return it (file 02 section 3.1): the fields of
/// `profile.json` (file 00 section 8.1), and `damaged`, which the file does not hold.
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
    /// Whether the profile's `user.db` is missing or unreadable (file 02 section 3.1).
    pub damaged: bool,
}

/// The file dialog, which the core opens itself (file 02 section 3.1), so that the web view
/// holds no path of an archive. Each method gives nothing where the learner chose no file.
pub trait Chooser: Send {
    /// Asks where an export is to be written.
    fn export_to(&self) -> Option<PathBuf>;
    /// Asks which file is to be imported.
    fn import_from(&self) -> Option<PathBuf>;
}
