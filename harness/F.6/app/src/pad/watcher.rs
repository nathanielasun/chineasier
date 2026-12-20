//! Carried from harness/F.1/app/src/watcher.rs at commit 9517b3a, changed as the plan of round
//! 5b's section 5 has it: the watcher is `f6-watcher`, `start` starts nothing outside a run with
//! the pad, and the planned kills of F.1's part 18 (`kill_planned`, `disarm`, `stroke_moved`,
//! `kill_now`), the questions asked at the next start (`ask_questions`, `keep_answer`) and the
//! rehearsal's watcher (`--rehearse`) are cut: each F.6 start makes a folder of its own, so no
//! later start could find a question. The threads and the words carry F.6's name.
//!
//! The application's side of the watcher (`src/bin/f6-watcher.rs`).
//!
//! The application starts the watcher with the session, in a session of its own (`setsid`),
//! so that it is no child that dies with the application or with the terminal. It hands the
//! watcher the session's lock as its descriptor 3, so that no second start can begin while the
//! watcher watches after the application is gone. It talks to it on the watcher's standard
//! input, one line at a time:
//!
//!     beat <on|off> <part> <tag>   every half second, from the main thread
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
use std::io::{BufRead as _, BufReader, Write as _};
use std::os::fd::AsRawFd;
use std::os::unix::process::CommandExt as _;
use std::path::Path;
use std::process::{ChildStdin, Command, Stdio};
use std::sync::Mutex;
use std::sync::atomic::Ordering;
use std::time::Duration;

use crate::{fields, log, mode};

static BEAT: Mutex<Option<ChildStdin>> = Mutex::new(None);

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

/// Starts the watcher, and the threads that beat and that listen to it, in a run with the pad
/// alone: elsewhere it starts nothing.
pub fn start(session: &Path, log_path: &Path, lock: &File) {
    if !crate::run::pad() {
        return;
    }
    let program = std::env::current_exe().ok().and_then(|exe| exe.parent().map(|dir| dir.join("f6-watcher")));
    let Some(program) = program.filter(|p| p.exists()) else {
        log::put("event", fields! {"name" => "watcher_missing"});
        eprintln!("f6-harness: f6-watcher was not found beside f6-harness; write mode is refused");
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
            eprintln!("f6-harness: the watcher could not be started ({error}); write mode is refused");
            return;
        }
    };
    log::put("event", fields! {"name" => "watcher_started", "pid" => child.id()});
    if let Ok(mut held) = BEAT.lock() {
        *held = child.stdin.take();
    }
    if let Some(out) = child.stdout.take() {
        let _ = std::thread::Builder::new().name("f6-watcher-out".into()).spawn(move || {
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
    let _ = std::thread::Builder::new().name("f6-beat".into()).spawn(|| {
        loop {
            std::thread::sleep(Duration::from_millis(500));
            mode::on_main(beat_now);
        }
    });
}
