//! What this process is: a real one, whose calls on the system are made where its start allows
//! them, or a rehearsal, which calls nothing of the system's (harness/F.1/SESSION.md, last
//! section). It is set once, first thing in `main`, from what the start read in its arguments,
//! and never changed: a second setting ends the process. Every place that would call on the
//! cursor, install a monitor of events, change the power, ask for full screen, take the
//! keyboard, or take a real event of the owner's hand reads it.
//!
//! - `f1-harness --rehearse` is a rehearsal, and so is the watcher it starts, which is given
//!   `--rehearse` in its turn (`watcher.rs`).
//! - Every other start is real: the owner's session and its watcher, the self-check (which makes
//!   no call on the cursor by its own rules, `selfcheck.rs`), and `f1-restore`.
//!
//! A process that never set it, as the test executable that takes in single files, counts as
//! real.

use std::sync::OnceLock;

/// What a process is.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Run {
    /// The system's calls are made where the start allows them.
    Real,
    /// The application plays the session to itself: no call on the cursor, no monitor of
    /// events, no change of power, no full screen, no keyboard taken, no real event taken.
    Rehearsal,
}

static RUN: OnceLock<Run> = OnceLock::new();

/// Sets what this process is. Once, first thing in `main`; a second call ends the process with
/// the status 2 and changes nothing.
pub fn set(run: Run) {
    if RUN.set(run).is_err() {
        eprintln!("f1: what the process is was set twice; it ends here");
        std::process::exit(2);
    }
}

/// Whether this process is a rehearsal.
#[must_use]
pub fn rehearsal() -> bool {
    RUN.get() == Some(&Run::Rehearsal)
}
