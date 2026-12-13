//! `f1-harness --rehearse`: the whole session without a hand and without the cursor
//! (harness/F.1/SESSION.md, last section). Everything of a session runs as in the owner's
//! (`session.rs`): the lock, the session's folder and `build.json`, the watcher with its
//! handshake and beat, the window and the page, the trial and every part in the session's
//! order, the switch, the rule of the pen, choosing, the marks, the `done` records, the log.
//!
//! This module is reached from `main` only, for the start that the reader of the arguments
//! read as a rehearsal, after `run::set(Run::Rehearsal)`.

use crate::run;

/// The private device that a rehearsal's reader reads in place of the framework's: made up, in
/// the framework's own unknown unit (SESSION.md, `device`). No framework is opened in a
/// rehearsal, so that no contact of the owner's hand on the real trackpad enters it.
pub const PRIVATE_DEVICE: (i32, i32) = (16_000, 10_000);

/// Runs a rehearsal. Never returns.
pub fn run(name: &str, context: tauri::Context<tauri::Wry>) -> ! {
    if !run::rehearsal() {
        eprintln!("f1-harness: a rehearsal was started in a process that is not one; nothing is started");
        std::process::exit(2);
    }
    crate::session::run(name, context)
}
