//! The harness of unit F.6: one window that draws a made-up sheet of 60,000 tiles with the
//! page under `page/`, with the content security policy of the program's own window.
//!
//! ```text
//! f6-harness              the owner's session
//! f6-harness --scripted   an agent's short run, which gives no result
//! f6-harness --sheet FILE writes the made-up sheet's reply to FILE as JSON and ends,
//!                         opening no window
//! ```

mod sheet;

use std::path::PathBuf;
use std::process::ExitCode;
use std::sync::Mutex;
use std::time::Instant;

use serde::Serialize;
use tauri::State;
use tauri::ipc::{InvokeResponseBody, Response};

use sheet::Sheet;

const USAGE: &str = "usage: f6-harness [--scripted | --sheet FILE]";

enum Mode {
    Window { scripted: bool },
    Sheet(PathBuf),
}

fn mode(words: &[String]) -> Result<Mode, String> {
    match words {
        [] => Ok(Mode::Window { scripted: false }),
        [flag] if flag == "--scripted" => Ok(Mode::Window { scripted: true }),
        [flag, path] if flag == "--sheet" => Ok(Mode::Sheet(PathBuf::from(path))),
        _ => Err(USAGE.to_owned()),
    }
}

fn main() -> ExitCode {
    let words: Vec<String> = std::env::args().skip(1).collect();
    match mode(&words) {
        Ok(Mode::Sheet(path)) => match std::fs::write(&path, Sheet::made_up().to_json()) {
            Ok(()) => ExitCode::SUCCESS,
            Err(error) => {
                eprintln!(
                    "f6-harness: the sheet could not be written to {}: {error}",
                    path.display()
                );
                ExitCode::FAILURE
            }
        },
        Ok(Mode::Window { scripted }) => match run(scripted) {
            Ok(()) => ExitCode::SUCCESS,
            Err(error) => {
                eprintln!("f6-harness: {error}");
                ExitCode::FAILURE
            }
        },
        Err(usage) => {
            eprintln!("{usage}");
            ExitCode::from(2)
        }
    }
}

/// What the application holds while it runs.
struct Harness {
    /// Started with `--scripted`: it never sleeps the machine and never goes to full screen.
    scripted: bool,
    /// The made-up sheet, worked out once before the first asking.
    sheet: Sheet,
    /// What Rust measured of the last asking for the sheet.
    last_reply: Mutex<ReplyMeasure>,
}

/// The time in Rust from the command entered to its reply handed to Tauri, in ms, and the
/// reply's size in bytes.
#[derive(Serialize, Clone, Copy, Default)]
struct ReplyMeasure {
    rust_ms: f64,
    bytes: usize,
}

/// The sheet's reply, in the shape of file 08 section 3.2's `map_sheet("meanings")`: as JSON
/// (`form` "json"), or as bytes through Tauri's binary reply (`form` "bytes"), which the page
/// reads into the same object.
#[tauri::command]
async fn map_sheet(
    state: State<'_, Harness>,
    sheet: String,
    form: String,
) -> Result<Response, String> {
    if sheet != "meanings" {
        return Err(format!(
            "the harness has the sheet `meanings` alone, not `{sheet}`"
        ));
    }
    let entered = Instant::now();
    let body = match form.as_str() {
        "json" => InvokeResponseBody::Json(state.sheet.to_json()),
        "bytes" => InvokeResponseBody::Raw(state.sheet.to_bytes()),
        _ => return Err(format!("no form `{form}`: `json` or `bytes`")),
    };
    let bytes = match &body {
        InvokeResponseBody::Json(text) => text.len(),
        InvokeResponseBody::Raw(raw) => raw.len(),
    };
    let measure = ReplyMeasure {
        rust_ms: entered.elapsed().as_secs_f64() * 1_000.0,
        bytes,
    };
    *state.last_reply.lock().map_err(|_| "a lock was poisoned")? = measure;
    Ok(Response::new(body))
}

/// What Rust measured of the last asking for the sheet.
#[tauri::command]
fn reply_measure(state: State<'_, Harness>) -> Result<ReplyMeasure, String> {
    Ok(*state.last_reply.lock().map_err(|_| "a lock was poisoned")?)
}

/// Opens the window and returns when the application ends.
fn run(scripted: bool) -> tauri::Result<()> {
    let harness = Harness {
        scripted,
        sheet: Sheet::made_up(),
        last_reply: Mutex::new(ReplyMeasure::default()),
    };
    tauri::Builder::default()
        .manage(harness)
        .invoke_handler(tauri::generate_handler![map_sheet, reply_measure])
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
