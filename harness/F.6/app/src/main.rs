//! The harness of unit F.6: one window that shows the page under `page/`, with the
//! content security policy of the program's own window.

use std::process::ExitCode;

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("f6-harness: {error}");
            ExitCode::FAILURE
        }
    }
}

/// Opens the window and returns when the application ends.
fn run() -> tauri::Result<()> {
    tauri::Builder::default()
        .setup(|app| {
            tauri::WebviewWindowBuilder::new(
                app,
                "main",
                tauri::WebviewUrl::App("index.html".into()),
            )
            .title("F.6: the map at full size")
            .inner_size(1400.0, 900.0)
            .center()
            .build()?;
            Ok(())
        })
        .run(tauri::generate_context!())
}
