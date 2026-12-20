//! Carried in part from harness/F.1/app/src/session.rs at commit 9517b3a, as the plan of round
//! 5b's section 5 has it: the pad's commands that the page calls. `hello` is carried as
//! `pad_hello` and `set_part` as `pad_part`, and `now` as F.1's. The rest of F.1's session (its
//! parts, their commands, `build.json`) is cut; F.6's own `main.rs` and `session.rs` make the
//! window and the session's folder.
//!
//! No command here turns write mode on: only the key T does.

use std::sync::OnceLock;

use serde_json::{Value, json};
use tauri::ipc::Channel;

use crate::clock::now_ms;
use crate::{log, stream};

/// What `pad_hello` tells the page of the start: the session's name, and how it was started.
struct Started {
    name: String,
    scripted: bool,
    /// The word given to `--sitting`, where the start was an owner's sitting.
    sitting: Option<&'static str>,
}

static STARTED: OnceLock<Started> = OnceLock::new();

/// Keeps what `pad_hello` says of the start. Once, as the run with a window begins.
pub fn started(name: &str, scripted: bool, sitting: Option<&'static str>) {
    let _ = STARTED.set(Started { name: name.to_string(), scripted, sitting });
}

/// Opens the channel on which the pad's events reach the page (file 03 section 3.1,
/// `pad_stream`), and tells the page what this start is.
#[tauri::command]
pub fn pad_hello(channel: Channel<Value>) -> Value {
    stream::open(channel);
    let started = STARTED.get();
    json!({
        "session": started.map(|s| s.name.clone()),
        "scripted": started.is_some_and(|s| s.scripted),
        "sitting": started.and_then(|s| s.sitting),
    })
}

/// The part of the plan's section 2 in hand, 0 to 6, and the leg's name, which every line of
/// `pad.jsonl` is given where it names none.
#[tauri::command]
pub fn pad_part(part: i64, tag: String) {
    log::set_part(part, &tag);
}

/// The application's clock, on which the channel's events give their `at`.
#[tauri::command]
pub fn now() -> f64 {
    now_ms()
}
