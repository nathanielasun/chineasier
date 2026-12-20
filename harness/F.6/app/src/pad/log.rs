//! Carried from harness/F.1/app/src/log.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it: the file it writes is `pad.jsonl` in the session's folder, which F.6's
//! `Session` makes, opened in every start with a window, and its thread and its words carry
//! F.6's name where F.1's carried F.1's.
//!
//! The pad's log of a session, `pad.jsonl` in its folder: one JSON object on each line, in the
//! form of harness/F.6/SESSION.md. Every line has `kind`, `t` and `rx`, and every line but `device`
//! a `part`; [`put`] fills `rx` with the application's clock, `t` with `rx` where no path gave
//! a time of its own, and `part` and `tag` with the part in hand where they are not given.
//!
//! Lines are handed to a thread that appends each with one write to a file opened for
//! appending, so that the watcher, another process, can append to the same file, and so that
//! a process killed outright loses at most what it had not handed over.

use std::fs::{File, OpenOptions};
use std::io::{self, Write as _};
use std::path::Path;
use std::sync::mpsc::{self, Sender};
use std::sync::{Mutex, OnceLock};

use serde_json::{Map, Value};

use crate::clock::now_ms;

enum Message {
    Line(String),
    Flush(Sender<()>),
}

static WRITER: OnceLock<Mutex<Sender<Message>>> = OnceLock::new();
static PART: Mutex<(i64, String)> = Mutex::new((0, String::new()));

/// Opens the log of a session for appending and starts the thread that writes it.
///
/// # Errors
///
/// Where the file cannot be opened.
pub fn open(path: &Path) -> io::Result<()> {
    let mut file = OpenOptions::new().create(true).append(true).open(path)?;
    let (sender, receiver) = mpsc::channel::<Message>();
    std::thread::Builder::new().name("f6-log".into()).spawn(move || {
        for message in receiver {
            match message {
                Message::Line(line) => {
                    if let Err(error) = file.write_all(line.as_bytes()) {
                        eprintln!("f6: a line of the log could not be written: {error}");
                    }
                }
                Message::Flush(done) => {
                    let _ = file.sync_data();
                    let _ = done.send(());
                }
            }
        }
    })?;
    let _ = WRITER.set(Mutex::new(sender));
    Ok(())
}

/// Appends one line to a file opened for appending, at once, from any process: the watcher's
/// way of writing, which has no thread of its own for it.
///
/// # Errors
///
/// Where the file cannot be opened or written.
pub fn append_now(path: &Path, line: &Value) -> io::Result<()> {
    let mut file: File = OpenOptions::new().create(true).append(true).open(path)?;
    let mut text = line.to_string();
    text.push('\n');
    file.write_all(text.as_bytes())
}

/// The part in hand and its tag, which lines are given where they name none.
pub fn set_part(part: i64, tag: &str) {
    if let Ok(mut held) = PART.lock() {
        *held = (part, tag.to_string());
    }
}

/// The part in hand and its tag.
#[must_use]
pub fn part() -> (i64, String) {
    PART.lock().map(|held| held.clone()).unwrap_or((0, String::new()))
}

/// A line of `kind` with `fields`, completed as the module's head says, and handed to the
/// writer. Returns the line as it was written.
pub fn put(kind: &str, fields: Map<String, Value>) -> Value {
    let mut line = Map::new();
    line.insert("kind".into(), Value::from(kind));
    let rx = fields.get("rx").and_then(Value::as_f64).unwrap_or_else(now_ms);
    let t = fields.get("t").and_then(Value::as_f64).unwrap_or(rx);
    line.insert("t".into(), Value::from(t));
    line.insert("rx".into(), Value::from(rx));
    if kind != "device" {
        let (part, tag) = part();
        if !fields.contains_key("part") {
            line.insert("part".into(), Value::from(part));
        }
        if !fields.contains_key("tag") && !tag.is_empty() {
            line.insert("tag".into(), Value::from(tag));
        }
    }
    for (name, value) in fields {
        if name != "t" && name != "rx" && name != "kind" {
            line.insert(name, value);
        }
    }
    let line = Value::Object(line);
    send(&line);
    line
}

fn send(line: &Value) {
    let mut text = line.to_string();
    text.push('\n');
    if let Some(writer) = WRITER.get()
        && let Ok(writer) = writer.lock()
    {
        let _ = writer.send(Message::Line(text));
    }
}

/// Waits until every line handed over so far is written and on the disk, for at most a
/// second: before the application ends itself.
pub fn flush() {
    let (done, wait) = mpsc::channel();
    if let Some(writer) = WRITER.get()
        && let Ok(writer) = writer.lock()
        && writer.send(Message::Flush(done)).is_ok()
    {
        let _ = wait.recv_timeout(std::time::Duration::from_secs(1));
    }
}

/// Builds the fields of a line: `fields!{"name" => value, ...}`.
#[macro_export]
macro_rules! fields {
    ($($name:expr => $value:expr),* $(,)?) => {{
        #[allow(unused_mut)]
        let mut map = serde_json::Map::new();
        $(map.insert(String::from($name), serde_json::json!($value));)*
        map
    }};
}
