//! Carried whole from harness/F.1/app/src/clock.rs at commit 9517b3a (the plan of round 5b, section 5).
//!
//! The application's one monotonic clock, in milliseconds: the system's uptime, which every
//! process of a boot shares, so that a second start of the application and the watcher write
//! `rx` on the same clock (harness/F.1/SESSION.md, "A line of the log"). It stops while the
//! machine sleeps, as AppKit's event times do, so that a path's offset from it stays the same
//! across a sleep.

/// Now, in milliseconds since the machine started, leaving out the time it slept.
#[must_use]
pub fn now_ms() -> f64 {
    let mut time = libc::timespec { tv_sec: 0, tv_nsec: 0 };
    // SAFETY: `time` is a valid timespec for the call to fill.
    let status = unsafe { libc::clock_gettime(libc::CLOCK_UPTIME_RAW, &raw mut time) };
    if status != 0 {
        return 0.0;
    }
    time.tv_sec as f64 * 1000.0 + time.tv_nsec as f64 / 1_000_000.0
}

/// The wall clock, in milliseconds since the epoch: it goes on while the machine sleeps, where
/// `now_ms` stops, so that two of its readings tell how long a sleep lasted (W8 of the build's
/// fifth round). Written beside `rx` on the first line of each start and on the notices of sleep
/// and waking; nothing is ordered by it.
#[must_use]
pub fn wall_ms() -> f64 {
    std::time::SystemTime::now()
        .duration_since(std::time::UNIX_EPOCH)
        .map_or(0.0, |since| since.as_secs_f64() * 1000.0)
}

/// The first number of strokes and scans for this start of the process: ten for each
/// millisecond since the machine started, so that no other start of the application, before
/// or after it in the same session, gives the same numbers.
#[must_use]
pub fn numbers_base() -> u64 {
    static BASE: std::sync::OnceLock<u64> = std::sync::OnceLock::new();
    *BASE.get_or_init(|| (now_ms() as u64).saturating_mul(10).max(1))
}
