//! The profile commands of the Rust core (`docs/architecture/02-learner-model.md` section
//! 3.1), one function for each under the command's own name, the system's file dialog that
//! export and import open, and the start of the profile store.
//!
//! `collect_commands!` reads a command from what `#[tauri::command]` makes, and specta
//! of this release has no attribute of its own for one.
//!
//! Each command is `async`, which in Tauri means that it runs off the main thread. The
//! window then stays live while a profile is copied, and the dialog can be run on the main
//! thread while the command waits for its answer. For that reason no code on the main
//! thread may wait for the store.

use std::path::PathBuf;
use std::sync::{Mutex, MutexGuard, PoisonError, mpsc};

use contracts::BoundaryError;
use learner::{Chooser, Profile, Profiles};
use objc2::MainThreadMarker;
use objc2_app_kit::{NSModalResponseOK, NSOpenPanel, NSSavePanel};
use tauri::{AppHandle, Manager, State};

/// Starts the profile store on the per-app data folder: the state that the commands take.
///
/// # Errors
///
/// When the system names no data folder, or the store cannot start on it.
pub(crate) fn start(app: &AppHandle) -> tauri::Result<Mutex<Profiles>> {
    let data = app.path().app_data_dir()?;
    let dialog = SystemDialog { app: app.clone() };
    Profiles::new(&data, Box::new(dialog))
        .map(Mutex::new)
        .map_err(|refusal| std::io::Error::other(refusal.message).into())
}

/// The system's save and open panels.
struct SystemDialog {
    app: AppHandle,
}

impl SystemDialog {
    /// Runs a panel on the main thread and waits for what the learner chose. A panel that
    /// cannot be shown counts as one where nothing was chosen.
    fn ask(&self, panel: fn(MainThreadMarker) -> Option<PathBuf>) -> Option<PathBuf> {
        if let Some(main) = MainThreadMarker::new() {
            return panel(main);
        }
        let (sender, answer) = mpsc::channel();
        self.app
            .run_on_main_thread(move || {
                // The receiver waits until this has been sent.
                let _ = sender.send(MainThreadMarker::new().and_then(panel));
            })
            .ok()?;
        answer.recv().ok().flatten()
    }
}

impl Chooser for SystemDialog {
    fn export_to(&self) -> Option<PathBuf> {
        self.ask(|main| chosen(&NSSavePanel::savePanel(main)))
    }

    fn import_from(&self) -> Option<PathBuf> {
        self.ask(|main| {
            let panel = NSOpenPanel::openPanel(main);
            panel.setCanChooseFiles(true);
            panel.setCanChooseDirectories(false);
            panel.setAllowsMultipleSelection(false);
            chosen(&panel)
        })
    }
}

/// Shows a panel until the learner closes it, and gives the path where they accepted one.
fn chosen(panel: &NSSavePanel) -> Option<PathBuf> {
    if panel.runModal() != NSModalResponseOK {
        return None;
    }
    let path = panel.URL()?.path()?;
    Some(PathBuf::from(path.to_string()))
}

/// The store, for one command at a time.
fn held(profiles: &Mutex<Profiles>) -> MutexGuard<'_, Profiles> {
    profiles.lock().unwrap_or_else(PoisonError::into_inner)
}

#[tauri::command(async)]
pub fn profile_list(
    profiles: State<'_, Mutex<Profiles>>,
) -> Result<Vec<Profile>, BoundaryError<()>> {
    held(&profiles).profile_list()
}

#[tauri::command(async)]
pub fn profile_create(
    profiles: State<'_, Mutex<Profiles>>,
    name: String,
) -> Result<Profile, BoundaryError<()>> {
    held(&profiles).profile_create(&name)
}

#[tauri::command(async)]
pub fn profile_rename(
    profiles: State<'_, Mutex<Profiles>>,
    id: String,
    name: String,
) -> Result<Profile, BoundaryError<()>> {
    held(&profiles).profile_rename(&id, &name)
}

#[tauri::command(async)]
pub fn profile_open(
    profiles: State<'_, Mutex<Profiles>>,
    id: String,
) -> Result<Profile, BoundaryError<()>> {
    held(&profiles).profile_open(&id)
}

#[tauri::command(async)]
pub fn profile_duplicate(
    profiles: State<'_, Mutex<Profiles>>,
    id: String,
) -> Result<Profile, BoundaryError<()>> {
    held(&profiles).profile_duplicate(&id)
}

#[tauri::command(async)]
pub fn profile_import(
    profiles: State<'_, Mutex<Profiles>>,
) -> Result<Option<Profile>, BoundaryError<()>> {
    held(&profiles).profile_import()
}

#[tauri::command(async)]
pub fn profile_export(
    profiles: State<'_, Mutex<Profiles>>,
    id: String,
    include_unreferenced: bool,
) -> Result<bool, BoundaryError<()>> {
    held(&profiles).profile_export(&id, include_unreferenced)
}

#[tauri::command(async)]
pub fn profile_archive(
    profiles: State<'_, Mutex<Profiles>>,
    id: String,
) -> Result<(), BoundaryError<()>> {
    held(&profiles).profile_archive(&id)
}

#[tauri::command(async)]
pub fn profile_delete(
    profiles: State<'_, Mutex<Profiles>>,
    id: String,
) -> Result<(), BoundaryError<()>> {
    held(&profiles).profile_delete(&id)
}

#[tauri::command(async)]
pub fn profile_guest_start(
    profiles: State<'_, Mutex<Profiles>>,
) -> Result<Profile, BoundaryError<()>> {
    held(&profiles).profile_guest_start()
}

#[tauri::command(async)]
pub fn profile_guest_end(profiles: State<'_, Mutex<Profiles>>) -> Result<(), BoundaryError<()>> {
    held(&profiles).profile_guest_end()
}
