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
//!
//! Every call on the cursor, on events and on power that the first read of the build found
//! (its `sound` lines), and why a rehearsal cannot reach it; each guard says it again:
//!
//! - The one function on the cursor (`cursor.rs`) ends a rehearsal with 87 before any call,
//!   and with it the event it makes to read the pointer and the suppression interval it sets
//!   when it parks. Its callers:
//!   - the switch's five calls (`mode.rs`, `Calls`): `with_system` puts the made-up cursor of
//!     `rehearsal.rs` in their place, for turning on and off, Escape, parking again and the
//!     restore of a panic or a signal;
//!   - `mode::pointer`, which the readings of `session.rs` and the reading at the view's middle
//!     call: it reads the made-up pointer;
//!   - the attach of an ordinary start (`mode::attach_at_start`): the made-up cursor's;
//!   - the watcher's reading, attach and show (`f1-watcher.rs`): a rehearsal's watcher reads
//!     nothing and writes that it would have attached and shown;
//!   - `f1-restore`, which no rehearsal starts, and which sets itself real.
//! - tao and wry call the cursor only through `set_cursor_grab`, `set_cursor_visible` and
//!   `set_cursor_position`, which the harness never calls.
//! - Events: the local key monitor (`keys.rs`) is not installed in a rehearsal, nor the
//!   observers of sleep and waking; the native view is never hit and takes no real event
//!   (`view.rs`); the private framework is never opened (`reader.rs`).
//! - Power: `pmset` is not run (`session::armed_key`). A rehearsal alone begins an activity of
//!   the process (`aside::stay_awake`, in `session::run`): it holds off the machine's idle sleep
//!   for the rehearsal's length, and keeps the display neither awake nor unlocked.
//! - Besides: no full screen is asked for, the application is an accessory not activated at its
//!   launch, with no menu, and its window is never focused or key and stands aside, with only its
//!   corner on the screen (`session.rs`, `setup` and `run`; `aside.rs`); the alert is not sounded.
//!   Nothing of the window that stands aside calls on the pointer or makes an event.

use std::sync::OnceLock;

/// What a process is.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Run {
    /// The system's calls are made where the start allows them.
    Real,
    /// The application plays the session to itself: no call on the cursor, no monitor of
    /// events, no change of power (but that its activity holds off the machine's idle sleep,
    /// `aside::stay_awake`), no full screen, no keyboard taken, no real event taken.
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
