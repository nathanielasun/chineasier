//! The refusals of the profile store. Each is a `BoundaryError` whose code is `profile.`
//! and a reason, one for each cause (file 00 section 9).

use std::io;

use contracts::BoundaryError;

/// What a function of the store returns.
pub(crate) type Result<T> = std::result::Result<T, BoundaryError<()>>;

/// A refusal with the code `profile.{reason}`.
pub(crate) fn refuse(reason: &str, message: impl Into<String>) -> BoundaryError<()> {
    BoundaryError {
        code: format!("profile.{reason}"),
        message: message.into(),
        detail: (),
    }
}

/// A failure to read or write a file of the profiles, as when the disk is full.
pub(crate) fn storage(error: &io::Error) -> BoundaryError<()> {
    refuse(
        "storage",
        format!("A file of the profiles could not be read or written: {error}."),
    )
}

/// A failure of a profile's database.
pub(crate) fn database(error: &rusqlite::Error) -> BoundaryError<()> {
    refuse(
        "database",
        format!("The profile's database failed: {error}."),
    )
}
