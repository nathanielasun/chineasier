//! Carried from harness/F.1/app/src/durations.rs at commit 9517b3a, stubbed as the plan of round
//! 5b's section 5 has it: one set of values, the owner's, and no rehearsal's; `places::EARLY_MS`
//! and `run::rehearsal` cut with the rehearsal's column.
//!
//! The one table of the durations that a session of the pad waits, which the application, the
//! watcher and the page share: the page is given it by the command `pad_hello`.

use serde::Serialize;

/// Every duration in milliseconds.
#[derive(Debug, Clone, Copy, Serialize)]
pub struct Durations {
    // The application's.
    /// The trial of the first hold of the pad, which ends by itself.
    pub trial_ms: f64,
    /// The trial judges no touch that begins within this long of its second screen: a touch
    /// made before that screen could be read.
    pub trial_grace_ms: f64,
    /// The pad is let go after this long with no touch and no key.
    pub idle_ms: f64,
    /// A touch that begins less than this long after a target is shown is no choice.
    pub early_touch_ms: f64,
    // The watcher's.
    /// Each of the watcher's two readings of the pointer after the application has ended.
    pub watch_ms: f64,
    /// How often the watcher reads the pointer meanwhile.
    pub watch_every_ms: f64,
}

/// What each wait is.
pub const OWNER: Durations = Durations {
    trial_ms: 5_000.0,
    trial_grace_ms: 1_000.0,
    idle_ms: 60_000.0,
    early_touch_ms: 300.0,
    watch_ms: 10_000.0,
    watch_every_ms: 250.0,
};

/// The durations this process waits by: the one set.
#[must_use]
pub fn now() -> &'static Durations {
    &OWNER
}
