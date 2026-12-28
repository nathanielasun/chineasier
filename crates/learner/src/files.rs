//! The files of a profile's folder: its `profile.json` and its captures.

use std::fs;
use std::io;
use std::path::{Path, PathBuf};

use serde::Serialize;

use crate::Profile;
use crate::database::{DATABASE, named_captures, open_record};
use crate::error::{Result, database, refuse, storage};

/// The name of a profile's identity file (file 00 section 8.1).
pub(crate) const IDENTITY: &str = "profile.json";

/// The folder of a profile's captures.
pub(crate) const CAPTURES: &str = "captures";

/// The number of the form of `profile.json` that this program writes and reads.
pub(crate) const IDENTITY_FORMAT: u32 = 1;

/// The field of a returned profile that `profile.json` does not hold (file 02 section 3.1).
const DAMAGED: &str = "damaged";

/// Reads the `profile.json` of a folder: nothing where it is missing, cannot be read, or is
/// not in the form that this program reads.
pub(crate) fn read_identity(folder: &Path) -> Option<Profile> {
    parse_identity(&fs::read(folder.join(IDENTITY)).ok()?)
}

/// Reads the bytes of a `profile.json`.
pub(crate) fn parse_identity(bytes: &[u8]) -> Option<Profile> {
    let mut fields: serde_json::Value = serde_json::from_slice(bytes).ok()?;
    fields.as_object_mut()?.insert(DAMAGED.into(), false.into());
    serde_json::from_value::<Profile>(fields)
        .ok()
        .filter(|profile| profile.format == IDENTITY_FORMAT)
}

/// Writes `profile.json` whole: into a file beside it, which then takes its name.
pub(crate) fn write_identity(folder: &Path, profile: &Profile) -> Result<()> {
    let mut fields = serde_json::to_value(profile).map_err(|error| storage(&error.into()))?;
    if let Some(fields) = fields.as_object_mut() {
        fields.remove(DAMAGED);
    }
    let bytes = serde_json::to_vec_pretty(&fields).map_err(|error| storage(&error.into()))?;
    let beside = folder.join("profile.json.new");
    fs::write(&beside, bytes)
        .and_then(|()| fs::rename(&beside, folder.join(IDENTITY)))
        .map_err(|error| storage(&error))
}

/// The captures of a profile's folder, each as its path from `captures/` with `/` between
/// folders, sorted. A profile with no `captures/` folder has none.
pub(crate) fn captures(profile_folder: &Path) -> Result<Vec<String>> {
    let mut found = Vec::new();
    let mut waiting = vec![String::new()];
    let top = profile_folder.join(CAPTURES);
    while let Some(prefix) = waiting.pop() {
        let entries = match fs::read_dir(top.join(&prefix)) {
            Ok(entries) => entries,
            Err(error) if prefix.is_empty() && error.kind() == io::ErrorKind::NotFound => break,
            Err(error) => return Err(storage(&error)),
        };
        for entry in entries {
            let entry = entry.map_err(|error| storage(&error))?;
            let name = entry.file_name().into_string().map_err(|name| {
                refuse(
                    "capture_name",
                    format!("A capture's name is not text: {}.", name.display()),
                )
            })?;
            let path = format!("{prefix}{name}");
            let kind = entry.file_type().map_err(|error| storage(&error))?;
            if kind.is_dir() {
                waiting.push(format!("{path}/"));
            } else if kind.is_file() {
                found.push(path);
            }
        }
    }
    found.sort();
    Ok(found)
}

/// Where the capture of a path from `captures/` lies in a profile's folder.
pub(crate) fn capture_file(profile_folder: &Path, path: &str) -> PathBuf {
    profile_folder.join(CAPTURES).join(path)
}

/// Holds that every capture which an attempt names is among those found. Every attempt row
/// of a duplicate or an export has its capture (file 02 section 8, step 1).
pub(crate) fn every_named_capture<'a>(
    named: impl IntoIterator<Item = &'a String>,
    found: &[String],
) -> Result<()> {
    for path in named {
        if found.binary_search(path).is_err() {
            return Err(refuse(
                "capture_missing",
                format!("The capture of an attempt is missing: {path}."),
            ));
        }
    }
    Ok(())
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
/// `profile.damaged` where the folder has no database that can be read, `profile.database`
/// where its attempts cannot be read, and `profile.storage` where its captures cannot.
pub fn count_captures(profile_folder: &Path) -> Result<CaptureCount> {
    let (connection, _) = open_record(&profile_folder.join(DATABASE))?;
    let named = named_captures(&connection).map_err(|error| database(&error))?;
    let mut count = CaptureCount {
        captures: 0,
        bytes: 0,
    };
    for path in captures(profile_folder)? {
        if !named.contains(&path) {
            let metadata = fs::metadata(capture_file(profile_folder, &path))
                .map_err(|error| storage(&error))?;
            count.captures += 1;
            count.bytes += metadata.len();
        }
    }
    Ok(count)
}
