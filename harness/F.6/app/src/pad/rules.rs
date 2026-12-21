//! New in F.6 (the plan of round 5b, sections 5 and 6): the decisions of the guards that stand
//! between a run without the pad and the cursor, apart from the system, so that a guard turned
//! the wrong way shows in a test run under no variable at all.
//!
//! - [`ends_at_cursor`]: whether the one function on the cursor ends the process with 87 before
//!   any call (`cursor.rs`, its first statement).
//! - [`why_refused`]: the first reason, if any, for which `mode::enter` refuses to hold the pad,
//!   in the order the plan gives.
//!
//! Round 5c adds the trackpad's tap (the plan of round 5c, section 5), whose decisions stand here
//! beside the cursor's for the same reason:
//!
//! - [`decide`]: whether a tap the page asks for is made, or only counted and why: in a run
//!   without the pad, once the breaker is set, and within [`FLOOR_MS`] of the last tap made. Only
//!   [`Decision::Make`] may lead to the system's call (`tap.rs`).
//! - [`breaks`]: whether a call that made a tap sets the breaker: not the first call of the start,
//!   however long it takes, and from the second on a call slower than [`BREAKER_US`].
//! - [`ends_at_tap`]: whether the one function that makes a tap ends the process with 87 before
//!   the call (`tap.rs`, its first statement), as [`ends_at_cursor`] is for the cursor.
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
    /// The process holds `Permit::Session`, which `--sitting 5b` and `--sitting 5c` alone grant.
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
        Some("the application was not started with --sitting 5b or 5c")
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

/// No tap is made within this many ms of the last one made: the page's own rule asks for one a
/// frame at most, so it never meets this, and a page gone wrong cannot drive the trackpad faster
/// than 125 taps a second.
pub const FLOOR_MS: f64 = 8.0;

/// A call that takes longer than this, in µs, turns every later tap of the start into a count, so
/// that a call that blocks the main thread cannot go on costing frames; but the first call of the
/// start never does ([`breaks`]).
pub const BREAKER_US: u64 = 50_000;

/// Whether a tap the page asks for is made, and where it is not, why: `"no_pad"`, `"breaker"` or
/// `"rate"`, the words of the `tap` line's `why`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Decision {
    /// The tap is made: the system is called.
    Make,
    /// The tap is counted, written and answered, and the system is not called.
    Count(&'static str),
}

/// Whether a tap asked for is made: `pad` is whether this is a run with the pad, `broken` whether
/// the breaker is set in this start ([`breaks`]), and `since_made_ms` how long ago the last tap
/// was made, where one was. The first case that applies: a run without the pad counts every tap,
/// whatever else holds, so that it reaches no call; then the breaker; then the floor. Only
/// [`Decision::Make`] may lead to the system's call.
#[must_use]
pub fn decide(pad: bool, broken: bool, since_made_ms: Option<f64>) -> Decision {
    if !pad {
        return Decision::Count("no_pad");
    }
    if broken {
        return Decision::Count("breaker");
    }
    if since_made_ms.is_some_and(|ms| ms < FLOOR_MS) {
        return Decision::Count("rate");
    }
    Decision::Make
}

/// Whether a call that made a tap sets the breaker: `call_us` is how long the call took, in µs,
/// and `first` whether it is the first call that makes a tap in this start. The first never sets
/// it, however long it takes: AppKit may make its performer ready in that call, and no agent can
/// measure it, so a slow first call would otherwise end the taps of the owner's sitting at the
/// first probe. From the second call on, one of more than [`BREAKER_US`] sets it, and one of
/// exactly [`BREAKER_US`] does not. Once set, the breaker is never reset within the start.
#[must_use]
pub fn breaks(call_us: u64, first: bool) -> bool {
    !first && call_us > BREAKER_US
}

/// Whether the one function that makes a tap ends the process with 87 before the call: in every
/// run without the pad, which [`decide`] keeps from it, so that a path that comes round `decide`
/// shows itself by the status, as a path to the cursor does ([`ends_at_cursor`]).
#[must_use]
pub fn ends_at_tap(pad: bool) -> bool {
    !pad
}
