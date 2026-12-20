//! Carried from harness/F.1/app/src/run.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it: `Run::{Real, Rehearsal}` becomes `Run::{Pad, NoPad}`, with `pad()` in place
//! of `rehearsal()`, and a process that never set it counts as without the pad.
//!
//! What this process is: a run with the pad, whose calls on the system are made where its start
//! allows them, or a run without the pad, which calls nothing of the system's. It is set once,
//! first thing in `main`, from what the start read in its arguments, and never changed: a second
//! setting ends the process.
//!
//! - `f6-harness --sitting 5b` is a run with the pad, and so are `f6-watcher` and `f6-restore`.
//! - Every other start is without it: `--sitting 5a`, `--scripted`, `--sleep` and
//!   `--sheets-out`.
//!
//! A process that never set it, as a test executable, counts as without the pad, so that it can
//! reach no call.

use std::sync::OnceLock;

/// What a process is.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Run {
    /// The pad may be held: the system's calls are made where the start allows them.
    Pad,
    /// No pad: no call on the cursor, no monitor of events, no native view, no observer, no
    /// watcher, no guard and no ticker.
    NoPad,
}

static RUN: OnceLock<Run> = OnceLock::new();

/// Sets what this process is. Once, first thing in `main`; a second call ends the process with
/// the status 2 and changes nothing.
pub fn set(run: Run) {
    if RUN.set(run).is_err() {
        eprintln!("f6: what the process is was set twice; it ends here");
        std::process::exit(2);
    }
}

/// Whether this process is a run with the pad. A process that never set it is not.
#[must_use]
pub fn pad() -> bool {
    RUN.get() == Some(&Run::Pad)
}
