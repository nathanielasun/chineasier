//! Carried from harness/F.1/app/src/run.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it: `Run::{Real, Rehearsal}` becomes `Run::{Pad, NoPad}`, with `pad()` in place
//! of `rehearsal()`, and a process that never set it counts as without the pad.
//!
//! What this process is: a run with the pad, whose calls on the system are made where its start
//! allows them, or a run without the pad, which calls nothing of the system's. It is set once,
//! first thing in `main`, from what the start read in its arguments, and never changed: a second
//! setting ends the process.
//!
//! - `f6-harness --sitting 5b`, `f6-harness --sitting 5c` and `f6-harness --sitting 5d` are runs
//!   with the pad, and so are `f6-watcher` and `f6-restore`.
//! - Every other start is without it: `--sitting 5a`, `--scripted`, `--sleep` and
//!   `--sheets-out`.
//!
//! A process that never set it, as a test executable, counts as without the pad, so that it can
//! reach no call.
//!
//! Every call on the cursor, and every installer of the native layer, and why a run without the
//! pad cannot reach it (the plan of round 5b, section 6, "The trap and the runs without the pad").
//! Three guards stand between such a run and the cursor, so that each would stop it alone:
//!
//! - The one function on the cursor (`cursor.rs`) ends every run without the pad with 87 before
//!   any call, whatever `F6_CURSOR_TRAP` says, and every other process but `f6-watcher` and
//!   `f6-restore` where the variable is `1` (`rules::ends_at_cursor`). With it go the event it
//!   makes to read the pointer and the suppression interval it sets when it parks. Its callers:
//!   - the switch's five calls (`mode.rs`, `Calls`), for turning on and off, Escape, parking
//!     again and the restore of a panic or a signal: `with_system` gives the switch `NoCalls` in
//!     their place outside a run with the pad, which calls nothing and answers each call with
//!     the error "no pad in this run";
//!   - `mode::pointer`, which `enter` calls: it answers `None` without a call outside a run with
//!     the pad;
//!   - the attach of an ordinary start (`mode::attach_at_start`): outside a run with the pad it
//!     makes no call and says "not made: no pad";
//!   - the watcher's reading, attach and show (`f6-watcher`), and `f6-restore`: each sets itself
//!     a run with the pad, and no run without the pad starts either.
//! - The native layer is not installed outside a run with the pad: each installer refuses by its
//!   own first line, so that a call wired by mistake into such a run installs nothing. They are
//!   `view::install` (the native view, so that no touch, slide or pinch of the owner's hand comes
//!   in), `keys::install` (the key monitor), `observe_sleep` and `observe_window` (the observers),
//!   `guard::install` (the restore on a signal or a panic), `watcher::start` and
//!   `mode::start_ticker`. Should AppKit deliver an event to a view all the same, the view takes
//!   none (`view.rs`, `native`).
//! - `mode::enter`, the one way the pad is held, refuses first on the permit, which `--sitting 5b`,
//!   `--sitting 5c` and `--sitting 5d` alone grant.
//! - Tauri's own calls on the cursor (`set_cursor_grab`, `set_cursor_visible`,
//!   `set_cursor_position`, `set_cursor_icon`, `set_ignore_cursor_events`) are never made, as in
//!   F.1, and no event is posted to the system.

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
