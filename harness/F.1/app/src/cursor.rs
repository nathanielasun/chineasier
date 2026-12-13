//! The one function of this package that calls the system on the cursor: [`cursor`]. Every
//! move, detach, attach, hide, show and reading of the pointer goes through it, in the
//! application, in the watcher and in `f1-restore`, and no other line of the package names
//! those calls.
//!
//! It refuses unless the process was given a permit at its start:
//!
//! - the application, only when it was started with `--hold-the-pointer`, which cannot be
//!   given with `--self-check` (`start.rs`), so a self-check never holds one;
//! - the watcher, for reading the pointer and for giving the cursor back;
//! - `f1-restore`, for giving the cursor back.
//!
//! Before anything else, `F1_CURSOR_TRAP=1` ends the process with the status 87, so that a
//! test can show that a start never reached this function (harness/F.1/SESSION.md). A
//! rehearsal (`run.rs`) ends there too, whether or not the variable is set, in the application
//! and in the watcher alike.

use std::sync::OnceLock;

use objc2_core_foundation::CGPoint;
use objc2_core_graphics::{
    CGAssociateMouseAndMouseCursorPosition, CGDisplayHideCursor, CGDisplayShowCursor, CGError, CGEvent,
    CGEventSource, CGEventSourceStateID, CGMainDisplayID, CGWarpMouseCursorPosition,
};

/// The variable that ends the process at this function, and the status it ends with.
pub const TRAP: &str = "F1_CURSOR_TRAP";
pub const TRAP_STATUS: i32 = 87;

/// Who may call on the cursor, given once at the start of a process.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Permit {
    /// The application, started with `--hold-the-pointer`.
    Session,
    /// The watcher: reads the pointer, attaches and shows.
    Watcher,
    /// `f1-restore`: attaches and shows.
    Restore,
}

/// One call on the cursor.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Op {
    /// Moves the cursor to a point of the global display space, in points from the top left
    /// of the main display, first setting the interval in which local events are suppressed
    /// after a move to zero.
    Park { x: f64, y: f64 },
    /// Detaches the cursor from the mouse and the trackpad.
    Detach,
    /// Attaches it again.
    Attach,
    /// Hides it (counted by the system).
    Hide,
    /// Shows it (counted by the system).
    Show,
    /// Reads where the pointer is, in the same space as `Park`.
    Read,
}

/// What a call gave.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum Answer {
    /// The call was made; the system's error code, 0 for success.
    Done { error: i32 },
    /// Where the pointer is.
    At { x: f64, y: f64 },
}

/// Why a call was not made.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Refusal {
    /// The process holds no permit: a self-check, or a start that was not a session.
    NoPermit,
    /// The permit does not cover this call.
    NotCovered,
    /// The system gave no event to read the pointer from.
    NoReading,
}

static PERMIT: OnceLock<Permit> = OnceLock::new();

/// Gives the process its permit. Called once, by a `main` function, after it has read what
/// the start is; a second call changes nothing.
pub fn grant(permit: Permit) {
    let _ = PERMIT.set(permit);
}

/// The permit the process holds, if any.
#[must_use]
pub fn permit() -> Option<Permit> {
    PERMIT.get().copied()
}

fn covers(permit: Permit, op: &Op) -> bool {
    match permit {
        Permit::Session => true,
        Permit::Watcher => matches!(op, Op::Read | Op::Attach | Op::Show),
        Permit::Restore => matches!(op, Op::Attach | Op::Show),
    }
}

/// The one function that calls the system on the cursor.
///
/// # Errors
///
/// [`Refusal::NoPermit`] or [`Refusal::NotCovered`] where the process may not make the call,
/// and then no call is made; [`Refusal::NoReading`] where the pointer could not be read.
pub fn cursor(op: Op) -> Result<Answer, Refusal> {
    // A rehearsal never reaches this line by design: behind the switch stands the made-up
    // cursor of `rehearsal.rs` (`mode.rs`, `with_system` and `pointer`), and the watcher of a
    // rehearsal reads, attaches and shows nothing (`f1-watcher.rs`). Where a path of a
    // rehearsal does reach it, the process ends here before any call, and its status, 87, shows
    // that path (harness/F.1/SESSION.md, last section).
    let trapped = std::env::var_os(TRAP).is_some_and(|value| value == "1");
    if trapped || crate::run::rehearsal() {
        let why = if crate::run::rehearsal() { "in a rehearsal" } else { "with F1_CURSOR_TRAP=1" };
        eprintln!("f1: the function on the cursor was reached {why} ({op:?}), and the process ends before any call");
        std::process::exit(TRAP_STATUS);
    }
    let Some(permit) = permit() else {
        return Err(Refusal::NoPermit);
    };
    if !covers(permit, &op) {
        return Err(Refusal::NotCovered);
    }
    let done = |error: CGError| Ok(Answer::Done { error: error.0 });
    match op {
        // No rehearsal reaches any arm below: the trap above has ended it.
        Op::Park { x, y } => {
            // The source of the combined session state stands for the local hardware events;
            // zero is the interval asked for (file 03 section 4.1, the second trap). Whether it
            // ends the suppression is one of the things the session's log shows.
            if let Some(source) = CGEventSource::new(CGEventSourceStateID::CombinedSessionState) {
                CGEventSource::set_local_events_suppression_interval(Some(&source), 0.0);
            }
            done(CGWarpMouseCursorPosition(CGPoint { x, y }))
        }
        Op::Detach => done(CGAssociateMouseAndMouseCursorPosition(false)),
        Op::Attach => done(CGAssociateMouseAndMouseCursorPosition(true)),
        // The display passed has no effect (Apple's reference); the main one is given.
        Op::Hide => done(CGDisplayHideCursor(CGMainDisplayID())),
        Op::Show => done(CGDisplayShowCursor(CGMainDisplayID())),
        Op::Read => {
            let event = CGEvent::new(None).ok_or(Refusal::NoReading)?;
            let at = CGEvent::location(Some(&event));
            Ok(Answer::At { x: at.x, y: at.y })
        }
    }
}
