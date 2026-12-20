//! New in F.6 (the plan of round 5b, sections 5 and 6): the decisions of the guards that stand
//! between a run without the pad and the cursor, apart from the system, so that a guard turned
//! the wrong way shows in a test run under no variable at all.
//!
//! - [`ends_at_cursor`]: whether the one function on the cursor ends the process with 87 before
//!   any call (`cursor.rs`, its first statement).
//! - [`why_refused`]: the first reason, if any, for which `mode::enter` refuses to hold the pad,
//!   in the order the plan gives.
//!
//! Pure; `tests/logic.rs` takes it in by path.

/// Whether the one function on the cursor ends the process before any call: in every run without
/// the pad, whatever the variable, and where the run was never set (`pad` false then); and where
/// `F6_CURSOR_TRAP=1` (`trap_set`), but not in `f6-watcher` and `f6-restore` (`rescue`), whose
/// permits cover only what gives the pointer back, and which must work in a terminal where the
/// variable was left set.
#[must_use]
pub fn ends_at_cursor(trap_set: bool, pad: bool, rescue: bool) -> bool {
    !pad || (trap_set && !rescue)
}

/// What `mode::enter` knows when the key T asks it to hold the pad.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub struct Entry {
    /// The process holds `Permit::Session`, which `--sitting 5b` alone grants.
    pub permit: bool,
    /// The page has shown the way out (`way_out_shown`).
    pub way_out_shown: bool,
    /// The watcher answered "ready" and hears the beat.
    pub watcher_ready: bool,
    /// The owner has said that the trial's pointer did not come back.
    pub trial_not_back: bool,
    /// The page has asked for a hold (`pad_ask`) since the last one.
    pub asked: bool,
    /// The call came on the main thread.
    pub main_thread: bool,
    /// The native view is made.
    pub view: bool,
    /// The middle of the native view is known.
    pub middle: bool,
}

/// The first reason for which the pad is not held, in this order: the permit, the way out shown,
/// the watcher ready, the trial's pointer back, the page's ask, the main thread, the view and its
/// middle. `None` where nothing refuses.
#[must_use]
pub fn why_refused(entry: &Entry) -> Option<&'static str> {
    if !entry.permit {
        Some("the application was not started with --sitting 5b")
    } else if !entry.way_out_shown {
        Some("the page has not shown the way out")
    } else if !entry.watcher_ready {
        Some("the watcher is not running")
    } else if entry.trial_not_back {
        Some("the pointer did not come back after the trial: close the harness")
    } else if !entry.asked {
        Some("the page did not ask for the pad")
    } else if !entry.main_thread {
        Some("not on the main thread")
    } else if !entry.view {
        Some("the native view is not made")
    } else if !entry.middle {
        Some("the middle of the native view is not known")
    } else {
        None
    }
}
