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
