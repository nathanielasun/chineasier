//! The Tauri shell of the program: one window, which shows the static site that `app/`
//! builds, and the commands of the Rust core. The types of the commands and events are
//! defined once in Rust and generated for the interface (`docs/architecture/00-contracts.md`
//! section 9), by the binary `bindings`.

use std::path::{Path, PathBuf};

/// The commands and events that the interface can call and hear, collected once for Tauri
/// and for the generated types. No unit has added a command yet.
#[must_use]
pub fn interface() -> tauri_specta::Builder<tauri::Wry> {
    tauri_specta::Builder::<tauri::Wry>::new().commands(tauri_specta::collect_commands![])
}

/// Where the generated types are kept: `app/src/lib/bindings.ts`.
#[must_use]
pub fn bindings_path() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../app/src/lib/bindings.ts")
}

/// Writes the TypeScript types of the interface to `path`, as the Rust code defines them.
///
/// # Errors
///
/// When the types cannot be rendered or the file cannot be written.
pub fn export_bindings(path: &Path) -> Result<(), specta_typescript::Error> {
    interface().export(specta_typescript::Typescript::default(), path)
}

/// Opens the program's window, and returns when the program ends.
///
/// # Errors
///
/// When Tauri cannot start the program.
pub fn run() -> tauri::Result<()> {
    let interface = interface();
    tauri::Builder::default()
        .invoke_handler(interface.invoke_handler())
        .run(tauri::generate_context!())
}
