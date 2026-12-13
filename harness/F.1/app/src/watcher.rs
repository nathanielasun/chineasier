//! The application's side of the watcher (`src/bin/f1-watcher.rs`).
//!
//! The application starts the watcher with the session, in a session of its own (`setsid`),
//! so that it is no child that dies with the application or with the terminal. It hands the
//! watcher the session's lock as its descriptor 3, so that no second start can begin while the
//! watcher watches after the application is gone. It talks to it on the watcher's standard
//! input, one line at a time:
//!
//!     beat <on|off> <part> <tag>   every half second, from the main thread
//!     kill <tag>                   just before a planned kill of part 18
//!     owed                         the trial's pointer did not come back: the watcher
//!                                  watches after the application ends, whatever its end
//!     bye                          before an end chosen with the switch off; it does not
//!                                  undo `owed`
//!
//! The watcher writes `ready` on its standard output once it listens. Write mode is refused
//! until it has, and from the moment the beat cannot be written or the watcher's output ends.
//!
//! The beat comes from the main thread, so that a main thread that hangs stops it.

use std::fs::File;
use std::io::{BufRead as _, BufReader, IsTerminal as _, Write as _};
use std::os::fd::AsRawFd;
use std::os::unix::process::CommandExt as _;
use std::path::Path;
use std::process::{ChildStdin, Command, Stdio};
use std::sync::Mutex;
use std::sync::atomic::Ordering;
use std::time::Duration;

use serde_json::{Map, Value, json};

use crate::{fields, log, mode};

static BEAT: Mutex<Option<ChildStdin>> = Mutex::new(None);
/// A planned kill waiting for its moment: the tag of the run.
static PENDING_KILL: Mutex<Option<String>> = Mutex::new(None);

fn send(line: &str) -> bool {
    let Ok(mut held) = BEAT.lock() else {
        return false;
    };
    let Some(pipe) = held.as_mut() else {
        return false;
    };
    let ok = pipe.write_all(line.as_bytes()).and_then(|()| pipe.flush()).is_ok();
    if !ok {
        *held = None;
    }
    ok
}

fn lost(why: &str) {
    if mode::WATCHER_OK.swap(false, Ordering::SeqCst) {
        log::put("event", fields! {"name" => "watcher_lost", "why" => why});
        if mode::ON.load(Ordering::SeqCst) {
            mode::on_main(|| mode::leave("watcher_lost", false));
        }
    }
}

/// Sends a beat now. Main thread, or any thread right after the switch turned.
pub fn beat_now() {
    let (part, tag) = log::part();
    let on = if mode::ON.load(Ordering::SeqCst) { "on" } else { "off" };
    let tag = if tag.is_empty() { "-".to_string() } else { tag.replace(char::is_whitespace, "_") };
    if !send(&format!("beat {on} {part} {tag}\n")) {
        lost("the beat could not be written");
    }
}

/// Tells the watcher the application ends on purpose.
pub fn bye() {
    send("bye\n");
}

/// Tells the watcher that its help is owed after the application ends, whatever the end: the
/// trial's pointer did not come back (R7 of the build's repair).
pub fn owed() {
    if !send("owed\n") {
        lost("the watcher could not be told that its help is owed");
    }
}

/// A planned kill of part 18: the ring run at once; the stroke run at the next move of the pen
/// while the reader runs (`stroke_moved`). A run counts as done from the `planned_kill` event
/// that the kill writes (`session.rs`, `parts_done`), never before it.
pub fn kill_planned(tag: &str) {
    if tag == "stroke" {
        if let Ok(mut pending) = PENDING_KILL.lock() {
            *pending = Some(tag.to_string());
        }
        log::put("event", fields! {"name" => "kill_armed", "tag" => tag});
    } else {
        kill_now(tag);
    }
}

/// Disarms a kill that still waits for its stroke: when part 18 ends, when the page leaves the
/// run, and when the owner passes the wait (R11 of the build's repair). A kill left armed would
/// end the application at the first stroke of a later part, with the pad held.
pub fn disarm(cause: &str) {
    let pending = PENDING_KILL.lock().ok().and_then(|mut pending| pending.take());
    if let Some(tag) = pending {
        log::put("event", fields! {"name" => "kill_disarmed", "tag" => tag, "cause" => cause});
    }
}

/// Called at each move of the pen, with the time since it went down: makes a kill that waits
/// for a stroke, once the stroke has gone on for 300 ms.
pub fn stroke_moved(since_down_ms: f64) {
    if since_down_ms < 300.0 {
        return;
    }
    let pending = PENDING_KILL.lock().ok().and_then(|mut pending| pending.take());
    if let Some(tag) = pending {
        kill_now(&tag);
    }
}

fn kill_now(tag: &str) {
    log::put(
        "event",
        fields! {
            "name" => "planned_kill", "tag" => tag,
            "switch_on" => i32::from(mode::ON.load(Ordering::SeqCst)),
            "reader_running" => i32::from(crate::reader::running()),
        },
    );
    send(&format!("kill {tag}\n"));
    log::flush();
    // SAFETY: the process sends itself the signal that cannot be caught, as part 18 asks.
    unsafe {
        libc::kill(libc::getpid(), libc::SIGKILL);
    }
}

/// Starts the watcher, and the threads that beat and that listen to it.
pub fn start(session: &Path, log_path: &Path, lock: &File) {
    let program = std::env::current_exe().ok().and_then(|exe| exe.parent().map(|dir| dir.join("f1-watcher")));
    let Some(program) = program.filter(|p| p.exists()) else {
        log::put("event", fields! {"name" => "watcher_missing"});
        eprintln!("f1-harness: f1-watcher was not found beside f1-harness; write mode is refused");
        return;
    };
    let lock_fd = lock.as_raw_fd();
    let mut command = Command::new(&program);
    command
        .arg("--session")
        .arg(session)
        .arg("--log")
        .arg(log_path)
        .arg("--app")
        .arg(std::process::id().to_string());
    // A rehearsal's watcher is a rehearsal too (`run.rs`): it calls nothing on the cursor.
    if crate::run::rehearsal() {
        command.arg("--rehearse");
    }
    command
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::inherit());
    // SAFETY: between fork and exec only async-signal-safe calls are made: setsid, dup2, fcntl.
    unsafe {
        command.pre_exec(move || {
            libc::setsid();
            if lock_fd == 3 {
                libc::fcntl(3, libc::F_SETFD, 0);
            } else if libc::dup2(lock_fd, 3) < 0 {
                return Err(std::io::Error::last_os_error());
            }
            Ok(())
        });
    }
    let mut child = match command.spawn() {
        Ok(child) => child,
        Err(error) => {
            log::put("event", fields! {"name" => "watcher_missing", "error" => error.to_string()});
            eprintln!("f1-harness: the watcher could not be started ({error}); write mode is refused");
            return;
        }
    };
    log::put("event", fields! {"name" => "watcher_started", "pid" => child.id()});
    if let Ok(mut held) = BEAT.lock() {
        *held = child.stdin.take();
    }
    if let Some(out) = child.stdout.take() {
        let _ = std::thread::Builder::new().name("f1-watcher-out".into()).spawn(move || {
            for line in BufReader::new(out).lines() {
                match line {
                    Ok(line) if line.trim() == "ready" => {
                        mode::WATCHER_OK.store(true, Ordering::SeqCst);
                        log::put("event", fields! {"name" => "watcher_ready"});
                    }
                    Ok(_) => {}
                    Err(_) => break,
                }
            }
            lost("the watcher's output ended");
        });
    }
    // The child is not waited for: it outlives the application by design.
    std::mem::forget(child);
    let _ = std::thread::Builder::new().name("f1-beat".into()).spawn(|| {
        loop {
            std::thread::sleep(Duration::from_millis(500));
            mode::on_main(beat_now);
        }
    });
}

/// The questions the watcher left in the log after a kill, asked in the terminal at the next
/// start, before the window, and kept in `answers.json`.
pub fn ask_questions(session: &Path, log_path: &Path) {
    let Ok(text) = std::fs::read_to_string(log_path) else {
        return;
    };
    let answers_path = session.join("answers.json");
    let mut answers: Map<String, Value> = std::fs::read_to_string(&answers_path)
        .ok()
        .and_then(|text| serde_json::from_str(&text).ok())
        .unwrap_or_default();
    let questions: Vec<(String, String)> = text
        .lines()
        .filter_map(|line| serde_json::from_str::<Value>(line).ok())
        .filter(|line| line.get("kind").and_then(Value::as_str) == Some("question"))
        .filter_map(|line| Some((line.get("name")?.as_str()?.to_string(), line.get("text")?.as_str()?.to_string())))
        .filter(|(name, _)| !answers.contains_key(name))
        .collect();
    if questions.is_empty() {
        return;
    }
    // A rehearsal's player answers in place of the owner (`rehearsal.rs`).
    if let Some(given) = crate::rehearsal::terminal_answers(&questions) {
        for (name, value) in given {
            keep_answer(&answers_path, &mut answers, &name, value);
        }
        return;
    }
    if !std::io::stdin().is_terminal() {
        eprintln!("f1-harness: {} question(s) of the watcher wait for a terminal, and stay unanswered", questions.len());
        return;
    }
    let stdin = std::io::stdin();
    for (name, question) in questions {
        let value = loop {
            eprint!("\n{question}\nType y for yes or n for no, then Return: ");
            let mut line = String::new();
            if stdin.lock().read_line(&mut line).unwrap_or(0) == 0 {
                return;
            }
            match line.trim().to_ascii_lowercase().as_str() {
                "y" | "yes" => break 1,
                "n" | "no" => break 0,
                _ => {}
            }
        };
        keep_answer(&answers_path, &mut answers, &name, value);
    }
}

/// Keeps one answer to a question of the watcher in answers.json, with the others, and says so
/// in the terminal.
fn keep_answer(answers_path: &Path, answers: &mut Map<String, Value>, name: &str, value: i32) {
    answers.insert(name.to_string(), json!(value));
    if let Ok(text) = serde_json::to_string_pretty(&Value::Object(answers.clone())) {
        let _ = std::fs::write(answers_path, text + "\n");
    }
    eprintln!("Kept as {name} = {value}.");
}
