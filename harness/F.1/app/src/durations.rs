//! The one table of the durations that a session waits, which the application, the watcher and
//! the page share: the page is given it by the command `hello`, and reads every wait of its own
//! from it. The owner's column is what each wait has always been. A rehearsal's column shortens
//! the waits that are long for the owner (the idle minute, part 15's ten minutes, the watcher's
//! readings of ten seconds) and the pauses that a person needs and a player does not, so that a
//! whole rehearsal, kills and restarts included, takes under four minutes (harness/F.1/SESSION.md,
//! last section). A rule that rests on a long time then fails by its numbers, which is expected:
//! the reckoning does not know of this table.
//!
//! A rehearsal's column alone has a time for each part: a part that does not come to its end
//! within it ends the rehearsal with a status of its own (`rehearsal.rs`).

use serde::Serialize;

/// Every duration in milliseconds.
#[derive(Debug, Clone, Copy, Serialize)]
pub struct Durations {
    // The application's.
    /// The trial of the first entry into write mode, which ends by itself.
    pub trial_ms: f64,
    /// The trial judges no touch that begins within this long of its second screen (W9 of the
    /// build's fifth round): a touch made before that screen could be read.
    pub trial_grace_ms: f64,
    /// Write mode ends after this long with no touch and no key.
    pub idle_ms: f64,
    /// How long a key of part 9 waits for the page's report of it before it is logged.
    pub pair_ms: f64,
    /// How often the keys of part 9 that have waited long enough are logged.
    pub pair_every_ms: f64,
    /// After a change of the window, the wait before the pointer is read at the view's middle.
    pub settle_ms: f64,
    /// A touch that begins less than this long after a target is shown is no choice (W6 of the
    /// build's fifth round; `places.rs`). A rehearsal's player needs no pause, and its hundreds of
    /// choices would otherwise each wait the owner's 300 ms.
    pub early_touch_ms: f64,
    // The watcher's.
    /// Each of the watcher's two readings of the pointer after the application has ended.
    pub watch_ms: f64,
    /// How often the watcher reads the pointer meanwhile.
    pub watch_every_ms: f64,
    // The page's.
    /// One step of a countdown, which the page shows as a second.
    pub countdown_step_ms: f64,
    /// The pause after write mode was refused, before the pad is asked for again.
    pub refused_pause_ms: f64,
    /// The pause after the trial, before its questions.
    pub trial_after_ms: f64,
    /// The pause between two choices by touch.
    pub between_choices_ms: f64,
    /// The pause between two touches asked for.
    pub between_touches_ms: f64,
    /// How long a touch that answered an ask at the same moment as Return is waited for.
    pub late_touch_ms: f64,
    /// The pause after the window changed its size, before a part lays out its stage.
    pub window_settle_ms: f64,
    /// The pause after part 13 gave the stage the trackpad's proportions.
    pub stage_settle_ms: f64,
    /// A gesture of part 14 is over this long after its last event.
    pub gesture_over_ms: f64,
    /// How long part 5's slow stroke is read after its fifth palm was counted, before the reader
    /// stops and the pad is given back (X3 of the build's fifth round): the reckoning reads the
    /// finger's samples in the 100 ms after each arrival. The same in both columns, since it is a
    /// read and no pause for a person.
    pub slow_after_ms: f64,
    /// The longest part 3 waits, after its tenth release, for the pen's lift before the part ends
    /// and the pad is given back (Y4 of the fifth round's last pass): a finger is still on the pad
    /// at a click's release. The same in both columns, since it is a read and no pause for a person.
    pub click_lift_ms: f64,
    /// The pause after the alert of part 9, before its question.
    pub alert_pause_ms: f64,
    /// The pause after Escape in part 9, before its question.
    pub escape_pause_ms: f64,
    /// The longest part 16 waits for the reading at the view's middle after a change, and the
    /// page for the window to be as it asked.
    pub settled_wait_ms: f64,
    /// How long the pointer is read at every frame after a change of part 16 (W7 of the build's
    /// fifth round).
    pub frame_readings_ms: f64,
    /// How often the pointer is read in parts 6 and 15.
    pub readings_every_ms: f64,
    /// How often, and how long, the pointer is read after waking in part 17.
    pub wake_readings_every_ms: f64,
    pub wake_readings_ms: f64,
    /// Part 15's ten minutes held.
    pub loop_ms: f64,
    /// The longest part 15 waits for one prompt.
    pub prompt_limit_ms: f64,
    /// Part 15 goes on this long after the last stroke of a character.
    pub character_done_ms: f64,
    /// How often the page looks again at a wait it polls.
    pub poll_ms: f64,
    /// How often part 8 sends the ink's frames to the application.
    pub ink_flush_every_ms: f64,
    /// How long part 18's ring run waits for its kill, and its stroke run for a stroke.
    pub kill_wait_ms: f64,
    pub kill_stroke_ms: f64,
    /// The pause after part 18's stroke run found no stroke, before the run begins again.
    pub no_stroke_pause_ms: f64,
    // The rehearsal's alone.
    /// The longest each part may take, as (part, ms); part 0 is the trial and the screens
    /// between parts. Empty for the owner, whose parts take what they take.
    pub part_limits_ms: &'static [(i64, f64)],
}

/// What each wait has always been, for the owner's session.
pub const OWNER: Durations = Durations {
    trial_ms: 5_000.0,
    trial_grace_ms: 1_000.0,
    idle_ms: 60_000.0,
    pair_ms: 400.0,
    pair_every_ms: 100.0,
    settle_ms: 1_500.0,
    early_touch_ms: crate::places::EARLY_MS,
    watch_ms: 10_000.0,
    watch_every_ms: 250.0,
    countdown_step_ms: 1_000.0,
    refused_pause_ms: 2_500.0,
    trial_after_ms: 2_500.0,
    between_choices_ms: 250.0,
    between_touches_ms: 300.0,
    late_touch_ms: 1_000.0,
    window_settle_ms: 1_500.0,
    stage_settle_ms: 300.0,
    gesture_over_ms: 1_500.0,
    slow_after_ms: 500.0,
    click_lift_ms: 500.0,
    alert_pause_ms: 800.0,
    escape_pause_ms: 500.0,
    settled_wait_ms: 4_000.0,
    frame_readings_ms: 2_000.0,
    readings_every_ms: 1_000.0,
    wake_readings_every_ms: 250.0,
    wake_readings_ms: 10_000.0,
    loop_ms: 600_000.0,
    prompt_limit_ms: 45_000.0,
    character_done_ms: 2_000.0,
    poll_ms: 100.0,
    ink_flush_every_ms: 1_000.0,
    kill_wait_ms: 60_000.0,
    kill_stroke_ms: 120_000.0,
    no_stroke_pause_ms: 3_000.0,
    part_limits_ms: &[],
};

/// A rehearsal's: short. The watcher's readings are nought, since a rehearsal's watcher has no
/// pointer to read, and it must have let go of the lock before the next start takes it.
pub const REHEARSAL: Durations = Durations {
    trial_ms: 400.0,
    trial_grace_ms: 100.0,
    idle_ms: 4_000.0,
    pair_ms: 60.0,
    pair_every_ms: 20.0,
    settle_ms: 100.0,
    early_touch_ms: 40.0,
    watch_ms: 0.0,
    watch_every_ms: 10.0,
    countdown_step_ms: 60.0,
    refused_pause_ms: 200.0,
    trial_after_ms: 100.0,
    between_choices_ms: 15.0,
    between_touches_ms: 15.0,
    late_touch_ms: 200.0,
    window_settle_ms: 60.0,
    stage_settle_ms: 30.0,
    gesture_over_ms: 120.0,
    slow_after_ms: 500.0,
    click_lift_ms: 500.0,
    alert_pause_ms: 50.0,
    escape_pause_ms: 50.0,
    settled_wait_ms: 1_500.0,
    frame_readings_ms: 300.0,
    readings_every_ms: 100.0,
    wake_readings_every_ms: 50.0,
    wake_readings_ms: 600.0,
    loop_ms: 15_000.0,
    prompt_limit_ms: 4_000.0,
    character_done_ms: 150.0,
    poll_ms: 20.0,
    ink_flush_every_ms: 200.0,
    kill_wait_ms: 3_000.0,
    kill_stroke_ms: 5_000.0,
    no_stroke_pause_ms: 100.0,
    part_limits_ms: &[
        (0, 30_000.0),
        (1, 60_000.0),
        (3, 20_000.0),
        (5, 40_000.0),
        (6, 30_000.0),
        (7, 30_000.0),
        (8, 30_000.0),
        (9, 60_000.0),
        (10, 40_000.0),
        (11, 45_000.0),
        (12, 30_000.0),
        (13, 45_000.0),
        (14, 30_000.0),
        (15, 40_000.0),
        (16, 30_000.0),
        (17, 30_000.0),
        (18, 30_000.0),
        (19, 45_000.0),
    ],
};

/// The column this process waits by: a rehearsal's or the owner's (`run.rs`).
#[must_use]
pub fn now() -> &'static Durations {
    if crate::run::rehearsal() { &REHEARSAL } else { &OWNER }
}

/// The longest part `part` may take in a rehearsal, if the table gives it one.
#[must_use]
pub fn part_limit_ms(part: i64) -> Option<f64> {
    now().part_limits_ms.iter().find(|(p, _)| *p == part).map(|(_, ms)| *ms)
}
