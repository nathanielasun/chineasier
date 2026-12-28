//! The profile commands of the Rust core (`docs/architecture/02-learner-model.md` section
//! 3.1), one function for each under the command's own name. Their bodies are empty.
//! `collect_commands!` reads a command from what `#[tauri::command]` makes, and specta
//! of this release has no attribute of its own for one.

use std::sync::Mutex;

use contracts::BoundaryError;
use learner::{Profile, Profiles};
use tauri::State;

#[tauri::command]
pub fn profile_list(
    _profiles: State<'_, Mutex<Profiles>>,
) -> Result<Vec<Profile>, BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_create(
    _profiles: State<'_, Mutex<Profiles>>,
    _name: String,
) -> Result<Profile, BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_rename(
    _profiles: State<'_, Mutex<Profiles>>,
    _id: String,
    _name: String,
) -> Result<Profile, BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_open(
    _profiles: State<'_, Mutex<Profiles>>,
    _id: String,
) -> Result<Profile, BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_duplicate(
    _profiles: State<'_, Mutex<Profiles>>,
    _id: String,
) -> Result<Profile, BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_import(
    _profiles: State<'_, Mutex<Profiles>>,
) -> Result<Option<Profile>, BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_export(
    _profiles: State<'_, Mutex<Profiles>>,
    _id: String,
    _include_unreferenced: bool,
) -> Result<bool, BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_archive(
    _profiles: State<'_, Mutex<Profiles>>,
    _id: String,
) -> Result<(), BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_delete(
    _profiles: State<'_, Mutex<Profiles>>,
    _id: String,
) -> Result<(), BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_guest_start(
    _profiles: State<'_, Mutex<Profiles>>,
) -> Result<Profile, BoundaryError<()>> {
    unbuilt()
}

#[tauri::command]
pub fn profile_guest_end(_profiles: State<'_, Mutex<Profiles>>) -> Result<(), BoundaryError<()>> {
    unbuilt()
}

/// What an empty body returns.
fn unbuilt<T>() -> Result<T, BoundaryError<()>> {
    Err(BoundaryError {
        code: "profile.unbuilt".to_owned(),
        message: "The profile commands are not built yet.".to_owned(),
        detail: (),
    })
}
