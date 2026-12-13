//! `f1-watcher`: stands by through a session, started by `f1-harness` and never by hand.
//!
//!     f1-watcher --session <folder> --log <log.jsonl> --app <pid>
//!
//! It listens to the application's beat on its standard input (`watcher.rs` of the library
//! says the lines). When the application's process ends while the switch was on, planned or
//! not, or its beat stops for five seconds while the switch is on, in which case the watcher
//! kills it, the watcher reads the pointer for ten seconds. If the pointer has not moved, it
//! attaches and shows the cursor itself, reads for ten seconds more, and logs whether that
//! worked: the watchdog of file 03 section 7, tried. It appends what it saw to the session's
//! log on the application's clock, leaves a question for the next start to ask in the
//! terminal, and ends. It holds the session's lock, as its descriptor 3, until it ends.
//!
//! The watcher may read the pointer, attach and show; it may not park, detach or hide.
//!
//! It acts first and says afterwards: the kill and the attach and show are made before any
//! word is written to the terminal, and a word that cannot be written is let go, so that a
//! terminal that is gone never ends the watcher at the moment it is needed (R14 of the build's
//! repair).

use std::io::Write as _;
use std::os::fd::AsRawFd as _;
use std::path::{Path, PathBuf};

use harness::clock::now_ms;
use harness::cursor::{self, Answer, Op, Permit};
use harness::log::append_now;
use serde_json::{Value, json};

const BEAT_LOST_MS: f64 = 5_000.0;
const READ_MS: f64 = 10_000.0;
const READ_EVERY_MS: u64 = 250;
const MOVED_PT: f64 = 1.0;

struct Watch {
    log: PathBuf,
    app: i32,
    on: bool,
    part: i64,
    tag: String,
    planned: Option<String>,
    last_beat: f64,
}

/// Writes a line to the terminal, where there is one; a line that cannot be written is let go.
fn say(text: &str) {
    let _ = writeln!(std::io::stderr(), "f1-watcher: {text}");
}

fn line(log: &Path, kind: &str, part: i64, tag: &str, mut fields: serde_json::Map<String, Value>) {
    let rx = now_ms();
    fields.insert("kind".into(), json!(kind));
    fields.insert("t".into(), json!(rx));
    fields.insert("rx".into(), json!(rx));
    fields.insert("part".into(), json!(part));
    if !tag.is_empty() {
        fields.insert("tag".into(), json!(tag));
    }
    if let Err(error) = append_now(log, &Value::Object(fields)) {
        say(&format!("a line could not be written to the log ({error})"));
    }
}

fn map(value: Value) -> serde_json::Map<String, Value> {
    match value {
        Value::Object(map) => map,
        _ => serde_json::Map::new(),
    }
}

fn pointer() -> Option<(f64, f64)> {
    match cursor::cursor(Op::Read) {
        Ok(Answer::At { x, y }) => Some((x, y)),
        _ => None,
    }
}

/// Reads the pointer for ten seconds; gives the readings, each with its rx.
fn read_for_ten_seconds() -> Vec<(f64, f64, f64)> {
    let start = now_ms();
    let mut readings = Vec::new();
    while now_ms() - start < READ_MS {
        if let Some((x, y)) = pointer() {
            readings.push((now_ms(), x, y));
        }
        std::thread::sleep(std::time::Duration::from_millis(READ_EVERY_MS));
    }
    readings
}

fn moved(readings: &[(f64, f64, f64)]) -> f64 {
    let Some(&(_, x0, y0)) = readings.first() else {
        return 0.0;
    };
    readings.iter().map(|&(_, x, y)| ((x - x0).powi(2) + (y - y0).powi(2)).sqrt()).fold(0.0, f64::max)
}

fn count_unplanned(log: &Path) -> usize {
    std::fs::read_to_string(log)
        .map(|text| {
            text.lines()
                .filter_map(|l| serde_json::from_str::<Value>(l).ok())
                .filter(|l| l.get("kind").and_then(Value::as_str) == Some("event"))
                .filter(|l| l.get("name").and_then(Value::as_str) == Some("crash_unplanned"))
                .count()
        })
        .unwrap_or(0)
}

/// What the watcher does once the application's process has ended with the switch on.
fn watch(state: &Watch) {
    let run = match &state.planned {
        Some(tag) => tag.clone(),
        None => format!("unplanned{}", count_unplanned(&state.log) + 1),
    };
    let log = &state.log;
    if state.planned.is_none() {
        line(log, "event", 18, &run, map(json!({"name": "crash_unplanned", "from_part": state.part, "from_tag": state.tag})));
    }
    say(&format!("the harness ended while it held the pointer ({run}). Move a finger on the trackpad now: the pointer is watched for ten seconds."));
    let first = read_for_ten_seconds();
    for &(rx, x, y) in &first {
        let mut fields = map(json!({"x": x, "y": y}));
        fields.insert("t".into(), json!(rx));
        fields.insert("rx".into(), json!(rx));
        line_at(log, "pointer", 18, &run, fields);
    }
    let first_moved = moved(&first);
    if first_moved > MOVED_PT {
        say(&format!("the pointer moved ({first_moved:.0} points), with no help."));
    } else {
        // The attach and the show first, and the words after them.
        let help_rx = now_ms();
        let attach = cursor::cursor(Op::Attach);
        let show = cursor::cursor(Op::Show);
        say("the pointer did not move: the watcher has attached and shown the cursor itself, and watches ten seconds more.");
        let second = read_for_ten_seconds();
        let second_moved = moved(&second);
        let worked = second_moved > MOVED_PT;
        let mut event = map(json!({
            "name": "watcher_helped", "worked": i32::from(worked),
            "attach": format!("{attach:?}"), "show": format!("{show:?}"),
        }));
        event.insert("t".into(), json!(help_rx));
        event.insert("rx".into(), json!(help_rx));
        line_at(log, "event", 18, &run, event);
        for &(rx, x, y) in &second {
            let mut fields = map(json!({"x": x, "y": y}));
            fields.insert("t".into(), json!(rx));
            fields.insert("rx".into(), json!(rx));
            line_at(log, "pointer", 18, &run, fields);
        }
        say(if worked { "after its help the pointer moved." } else { "even after its help the pointer did not move. Use f1-restore, or the next step of the sheet's way out." });
    }
    line(
        log,
        "question",
        18,
        &run,
        map(json!({
            "name": format!("s018_{run}_seen_moving"),
            "text": format!("Part 18, the {run} run: after the harness was killed, could you see the pointer, and did it move under your finger?"),
        })),
    );
    say("start the harness again (the same command): it asks you one question in this terminal, then goes on.");
}

/// A line whose times are given in `fields`.
fn line_at(log: &Path, kind: &str, part: i64, tag: &str, mut fields: serde_json::Map<String, Value>) {
    fields.insert("kind".into(), json!(kind));
    fields.insert("part".into(), json!(part));
    if !tag.is_empty() {
        fields.insert("tag".into(), json!(tag));
    }
    if let Err(error) = append_now(log, &Value::Object(fields)) {
        say(&format!("a line could not be written to the log ({error})"));
    }
}

fn take_line(buffer: &mut Vec<u8>) -> Option<String> {
    let end = buffer.iter().position(|&b| b == b'\n')?;
    let line: Vec<u8> = buffer.drain(..=end).collect();
    Some(String::from_utf8_lossy(&line).trim().to_string())
}

fn main() {
    let arguments: Vec<String> = std::env::args().skip(1).collect();
    let value = |flag: &str| arguments.iter().position(|a| a == flag).and_then(|i| arguments.get(i + 1)).cloned();
    let (Some(_session), Some(log), Some(app)) = (value("--session"), value("--log"), value("--app")) else {
        eprintln!("f1-watcher is started by f1-harness, and not by hand");
        std::process::exit(2);
    };
    let Ok(app) = app.parse::<i32>() else {
        eprintln!("f1-watcher: --app takes a process number");
        std::process::exit(2);
    };
    cursor::grant(Permit::Watcher);
    // SAFETY: the watcher does not end on the terminal's hang-up or interrupt; SIGPIPE is
    // ignored so that a closed output gives an error.
    unsafe {
        libc::signal(libc::SIGHUP, libc::SIG_IGN);
        libc::signal(libc::SIGINT, libc::SIG_IGN);
        libc::signal(libc::SIGPIPE, libc::SIG_IGN);
    }
    let mut state = Watch { log: PathBuf::from(log), app, on: false, part: 0, tag: String::new(), planned: None, last_beat: now_ms() };
    line(&state.log, "note", 0, "", map(json!({"name": "watcher_listening", "pid": std::process::id(), "app": app})));
    // An output that cannot be written leaves the application without its `ready`, and write
    // mode is refused; the watcher goes on listening all the same.
    {
        let mut out = std::io::stdout().lock();
        let _ = writeln!(out, "ready");
        let _ = out.flush();
    }

    let stdin = std::io::stdin();
    let fd = stdin.as_raw_fd();
    let mut buffer = Vec::new();
    let mut chunk = [0u8; 512];
    let mut killed = false;
    loop {
        let mut poll = libc::pollfd { fd, events: libc::POLLIN, revents: 0 };
        // SAFETY: one valid pollfd.
        let ready = unsafe { libc::poll(&raw mut poll, 1, 250) };
        if ready > 0 {
            // SAFETY: reads into `chunk`, unbuffered, so that poll sees every byte not yet read.
            let read = unsafe { libc::read(fd, chunk.as_mut_ptr().cast(), chunk.len()) };
            if read <= 0 {
                break;
            }
            buffer.extend_from_slice(&chunk[..read as usize]);
            while let Some(text) = take_line(&mut buffer) {
                let words: Vec<&str> = text.split_whitespace().collect();
                match words.as_slice() {
                    ["beat", on, part, tag] => {
                        state.on = *on == "on";
                        state.part = part.parse().unwrap_or(state.part);
                        state.tag = if *tag == "-" { String::new() } else { (*tag).to_string() };
                        state.last_beat = now_ms();
                    }
                    ["kill", tag] => state.planned = Some((*tag).to_string()),
                    ["bye"] => {
                        state.on = false;
                        state.planned = None;
                    }
                    _ => {}
                }
            }
        }
        if !killed && state.on && now_ms() - state.last_beat > BEAT_LOST_MS {
            // The kill first; the line of the log and the words after it.
            // SAFETY: the application's process, which the watcher was started by.
            unsafe {
                libc::kill(state.app, libc::SIGKILL);
            }
            killed = true;
            line(&state.log, "event", state.part, &state.tag, map(json!({"name": "watcher_killed_the_application", "why": "no beat for five seconds in write mode"})));
            say("the harness stopped beating in write mode; the watcher has killed it.");
        }
    }
    if state.on || state.planned.is_some() {
        watch(&state);
    }
}
