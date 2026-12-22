//! A scripted run's window stands aside, so that the run goes on while the owner works at the
//! machine (harness/F.6/SESSION.md, "The window of a scripted run stands aside").
//!
//! WebKit stops a page's frames while the page's window is wholly covered, and every wait of the
//! page waits on a frame, so a scripted run whose window the owner's own windows covered stalled
//! until its clock ended it. Its window therefore keeps the size it had, so that the stage is the
//! same, floats at the floating level on every Space, can take no key, and lies off the screen but
//! for its upper right corner: a square of [`CORNER`] points at the lower left corner of the main
//! screen's working area (the screen less the menu bar and the Dock). WebKit keeps drawing a page
//! while any part of its window can be seen.
//!
//! The part of the window's frame that lies on the working area is `seen`. Where either of its sides
//! is over the corner and [`ROUNDING`], as at the placing or after the system moved or resized the
//! window, the window is hidden at once and the run ends with status 4 (`ASIDE_REFUSED`), rather
//! than cover the owner's work. Nothing here moves the window back, so that it never fights the
//! system.
//!
//! Only a scripted run (`Round::All`) reaches this module: `main.rs` calls [`place`] from the
//! scripted block of `.setup`, [`window_event`] from the window's events where the run is scripted,
//! and [`stay_awake`] before the event loop where the run is scripted. A sitting reaches none of it.
//! Nothing here calls on the pointer, and nothing makes or sends an event of any kind.

use std::sync::Mutex;
use std::sync::atomic::{AtomicBool, Ordering};

use objc2::rc::Retained;
use objc2::runtime::{NSObjectProtocol, ProtocolObject};
use objc2_app_kit::{NSFloatingWindowLevel, NSWindow, NSWindowCollectionBehavior};
use objc2_foundation::{NSActivityOptions, NSProcessInfo, ns_string};
use tauri::{AppHandle, LogicalPosition, Manager as _, WebviewWindow, Window, WindowEvent};

use crate::{ASIDE_REFUSED, Harness, end, say};

/// The side, in points, of the square of the window that lies on the screen: the window's upper
/// right corner, at the lower left corner of the working area.
pub const CORNER: f64 = 24.0;
/// The room, in points, left beyond the corner for AppKit's rounding of a frame to whole pixels:
/// a side of `seen` over `CORNER + ROUNDING` ends the run.
pub const ROUNDING: f64 = 2.0;

/// The window's collection behaviour: it stands on every Space and over full-screen applications,
/// stays where it is in Mission Control, and is left out of the cycle of windows. Each flag comes
/// from another of the header's groups of which at most one may be set, so together they are
/// allowed.
const BEHAVIOUR: NSWindowCollectionBehavior = NSWindowCollectionBehavior::CanJoinAllSpaces
    .union(NSWindowCollectionBehavior::Stationary)
    .union(NSWindowCollectionBehavior::IgnoresCycle)
    .union(NSWindowCollectionBehavior::FullScreenAuxiliary)
    .union(NSWindowCollectionBehavior::CanJoinAllApplications);

/// A rectangle in points, measured from the upper left of the main screen, `top` growing downward.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Rect {
    pub left: f64,
    pub top: f64,
    pub width: f64,
    pub height: f64,
}

/// The upper left of a window's frame of `frame` (its width and height) that puts only its upper
/// right corner, a square of [`CORNER`], on the working area `work`, at the area's lower left corner.
#[must_use]
pub fn corner(work: Rect, frame: (f64, f64)) -> (f64, f64) {
    (
        work.left + CORNER - frame.0,
        work.top + work.height - CORNER,
    )
}

/// The width and height of the part of `frame` that lies on `work`, 0 on a side where they do not
/// meet.
#[must_use]
pub fn seen(frame: Rect, work: Rect) -> (f64, f64) {
    let side = |from: f64, length: f64, area_from: f64, area_length: f64| {
        ((from + length).min(area_from + area_length) - from.max(area_from)).max(0.0)
    };
    (
        side(frame.left, frame.width, work.left, work.width),
        side(frame.top, frame.height, work.top, work.height),
    )
}

/// Whether `seen` shows more of the window than the corner and the room for rounding: the run then
/// refuses to go on.
#[must_use]
pub fn over(seen: (f64, f64)) -> bool {
    seen.0 > CORNER + ROUNDING || seen.1 > CORNER + ROUNDING
}

/// A number as the log writes it (SESSION.md, and `num()` in `page/log.js`): a whole number as it
/// is, any other with at most three decimals and no trailing zero, a minus sign before a negative
/// one, and never `-0`.
#[must_use]
pub fn num(value: f64) -> String {
    if !value.is_finite() {
        return "0".to_owned();
    }
    let text = format!("{value:.3}");
    let text = text.trim_end_matches('0').trim_end_matches('.');
    if text == "-0" {
        "0".to_owned()
    } else {
        text.to_owned()
    }
}

/// The `window` line: `placed` is `aside` or `moved`, `frame` the window's frame as found, `seen`
/// its part on the working area, and `kind` the level, the keyboard and the Spaces as read back from
/// the window (`level=floating focusable=0 spaces=all` where all is as it is set).
#[must_use]
pub fn line(placed: &str, frame: Rect, seen: (f64, f64), kind: &str) -> String {
    format!(
        "window placed={placed} left={} top={} width={} height={} seen_width={} seen_height={} {kind}",
        num(frame.left),
        num(frame.top),
        num(frame.width),
        num(frame.height),
        num(seen.0),
        num(seen.1),
    )
}

/// The last frame a `window` line wrote, once the window is placed; `None` before.
static WRITTEN: Mutex<Option<Rect>> = Mutex::new(None);
/// Set once the run has refused to go on: nothing more is written or done here.
static REFUSED: AtomicBool = AtomicBool::new(false);

/// The window's `NSWindow`, as `pad/commands.rs` takes it. Main thread.
fn ns_window_of(window: &Window) -> tauri::Result<&NSWindow> {
    let pointer = window.ns_window()?;
    // SAFETY: tao gives the NSWindow of the window it made, alive while the window is, and every
    // caller here is on the main thread, in `.setup` or in a window's event.
    Ok(unsafe { &*pointer.cast::<NSWindow>() })
}

/// The main screen's working area, in points: the screen less the menu bar and the Dock, from the
/// upper left of the main screen. The main screen is the one whose upper left the window's position
/// is measured from; where it cannot be had, the screen the window stands on.
fn work_area(window: &Window) -> tauri::Result<Rect> {
    let monitor = match window.primary_monitor()? {
        Some(monitor) => Some(monitor),
        None => window.current_monitor()?,
    };
    let monitor = monitor.ok_or_else(|| {
        tauri::Error::Anyhow(std::io::Error::other("the window stands on no screen").into())
    })?;
    let scale = monitor.scale_factor();
    let area = monitor.work_area();
    Ok(Rect {
        left: f64::from(area.position.x) / scale,
        top: f64::from(area.position.y) / scale,
        width: f64::from(area.size.width) / scale,
        height: f64::from(area.size.height) / scale,
    })
}

/// The window's frame, in points, from the upper left of the main screen.
fn frame_of(window: &Window) -> tauri::Result<Rect> {
    let scale = window.scale_factor()?;
    let position = window.outer_position()?;
    let size = window.outer_size()?;
    Ok(Rect {
        left: f64::from(position.x) / scale,
        top: f64::from(position.y) / scale,
        width: f64::from(size.width) / scale,
        height: f64::from(size.height) / scale,
    })
}

/// The level, the keyboard and the Spaces as read back from the window, for its `window` line.
fn kind_of(window: &Window) -> String {
    let Ok(ns_window) = ns_window_of(window) else {
        return "level=none focusable=none spaces=none".to_owned();
    };
    let level = ns_window.level();
    let level = if level == NSFloatingWindowLevel {
        "floating".to_owned()
    } else {
        level.to_string()
    };
    let focusable = i32::from(ns_window.canBecomeKeyWindow() || ns_window.canBecomeMainWindow());
    let spaces = if ns_window
        .collectionBehavior()
        .contains(NSWindowCollectionBehavior::CanJoinAllSpaces)
    {
        "all"
    } else {
        "current"
    };
    format!("level={level} focusable={focusable} spaces={spaces}")
}

/// Writes `text` into the session's log, and on the terminal.
fn write(app: &AppHandle, text: &str) {
    say(text);
    let Some(harness) = app.try_state::<Harness>() else {
        return;
    };
    let written = match harness.session.lock() {
        Ok(mut session) => session.append(&[text.to_owned()]),
        Err(_) => return,
    };
    if let Err(error) = written {
        say(&format!("the log could not be written: {error}"));
    }
}

/// The run refuses to go on: the window hidden at once, the terminal told, the frame found written
/// in a `window` line with `placed=moved`, and the run ended with `ASIDE_REFUSED`, without `done`.
fn refuse(app: &AppHandle, window: &Window, found: Rect, seen: (f64, f64)) {
    if REFUSED.swap(true, Ordering::SeqCst) {
        return;
    }
    let _ = window.hide();
    say(&format!(
        "the scripted run's window could not be kept aside: it would cover {} by {} points of the screen, so it is hidden and the run ends",
        num(seen.0),
        num(seen.1),
    ));
    write(app, &line("moved", found, seen, &kind_of(window)));
    end(app, ASIDE_REFUSED);
}

/// Places the scripted run's window aside: in `.setup`, on the main thread, once its size is set.
/// The window cannot be resized, stands on every Space, cannot be hidden by "Hide Others" nor moved,
/// stands at the floating level, is put so that only its upper right corner lies on the working
/// area, at the area's lower left, and is ordered in at the front of its level without taking the
/// keyboard and without making the application active. Its frame is then read back: where the
/// system put more of it on the screen than the corner, the run refuses to go on; otherwise the
/// `window` line with `placed=aside` is written, directly after the `power` line.
///
/// # Errors
///
/// Where the window or its screen cannot be read or set.
pub fn place(app: &AppHandle, window: &WebviewWindow) -> tauri::Result<()> {
    // After the size is set, so that the size AppKit gave stays: a drag at the corner can then not
    // lay the stage out again in the middle of a leg.
    window.set_resizable(false)?;
    let plain = window.as_ref().window();
    let ns_window = ns_window_of(&plain)?;
    ns_window.setCollectionBehavior(BEHAVIOUR);
    ns_window.setCanHide(false);
    ns_window.setMovable(false);
    // AppKit's floating level, 3: the builder's `always_on_top` sets tao's own constant, which is
    // the floating level's key in Core Graphics, 5, and not the level.
    ns_window.setLevel(NSFloatingWindowLevel);
    let work = work_area(&plain)?;
    let frame = frame_of(&plain)?;
    let (left, top) = corner(work, (frame.width, frame.height));
    window.set_position(LogicalPosition::new(left, top))?;
    ns_window.orderFrontRegardless();
    let found = frame_of(&plain)?;
    let shown = seen(found, work);
    if over(shown) {
        refuse(app, &plain, found, shown);
        return Ok(());
    }
    if let Ok(mut written) = WRITTEN.lock() {
        *written = Some(found);
    }
    write(app, &line("aside", found, shown, &kind_of(&plain)));
    Ok(())
}

/// A scripted run's window's events: where the system moved or resized the window, or changed its
/// scale, after it was placed, a `window` line with `placed=moved` is written where the frame
/// differs from the last one written, and the run refuses to go on where `seen` is then over the
/// bound. The window is never moved back. Every other event is left.
pub fn window_event(window: &Window, event: &WindowEvent) {
    if !matches!(
        event,
        WindowEvent::Moved(_) | WindowEvent::Resized(_) | WindowEvent::ScaleFactorChanged { .. }
    ) || REFUSED.load(Ordering::SeqCst)
    {
        return;
    }
    let Some(last) = WRITTEN.lock().ok().and_then(|written| *written) else {
        return;
    };
    let (Ok(found), Ok(work)) = (frame_of(window), work_area(window)) else {
        return;
    };
    let shown = seen(found, work);
    let app = window.app_handle();
    if over(shown) {
        refuse(app, window, found, shown);
        return;
    }
    if found != last {
        if let Ok(mut written) = WRITTEN.lock() {
            *written = Some(found);
        }
        write(app, &line("moved", found, shown, &kind_of(window)));
    }
}

/// An activity begun as user-initiated and latency-critical, held for the scripted run's life: App
/// Nap would otherwise slow the timers of an application that is not in front and whose only part on
/// the screen is a still corner. It keeps the machine from idle sleep while the run lasts, and leaves
/// the display to dim and sleep, and the screen to lock, as the owner set them.
#[must_use]
pub fn stay_awake() -> Retained<ProtocolObject<dyn NSObjectProtocol>> {
    NSProcessInfo::processInfo().beginActivityWithOptions_reason(
        NSActivityOptions::UserInitiated | NSActivityOptions::LatencyCritical,
        ns_string!("a scripted run draws its frames while its window stands aside"),
    )
}

#[cfg(test)]
mod tests {
    use super::*;

    fn rect(left: f64, top: f64, width: f64, height: f64) -> Rect {
        Rect {
            left,
            top,
            width,
            height,
        }
    }

    #[test]
    fn the_corner_of_a_window_as_large_as_the_working_area_is_a_square_of_24() {
        let work = rect(0.0, 0.0, 1_440.0, 900.0);
        let (left, top) = corner(work, (1_440.0, 900.0));
        assert_eq!((left, top), (-1_416.0, 876.0));
        let frame = rect(left, top, 1_440.0, 900.0);
        assert_eq!(seen(frame, work), (24.0, 24.0));
        assert!(!over(seen(frame, work)));
    }

    #[test]
    fn a_dock_on_the_left_moves_the_corner_right_by_its_width() {
        let work = rect(64.0, 0.0, 1_376.0, 900.0);
        let (left, top) = corner(work, (1_440.0, 900.0));
        assert_eq!((left, top), (-1_352.0, 876.0));
        assert_eq!(seen(rect(left, top, 1_440.0, 900.0), work), (24.0, 24.0));
    }

    #[test]
    fn a_menu_bar_and_a_dock_below_put_the_corner_just_above_the_dock() {
        // The working area of a screen of 1440 by 900 with a menu bar of 24 and a Dock of 70 below.
        let work = rect(0.0, 24.0, 1_440.0, 806.0);
        let (left, top) = corner(work, (1_440.0, 900.0));
        assert_eq!((left, top), (-1_416.0, 806.0));
        assert_eq!(seen(rect(left, top, 1_440.0, 900.0), work), (24.0, 24.0));
    }

    #[test]
    fn a_frame_put_back_onto_the_screen_is_refused() {
        let work = rect(0.0, 0.0, 1_440.0, 900.0);
        // Wholly on the screen, as a window centred there.
        assert_eq!(seen(rect(0.0, 0.0, 1_440.0, 900.0), work), (1_440.0, 900.0));
        assert!(over(seen(rect(0.0, 0.0, 1_440.0, 900.0), work)));
        // Pulled right by AppKit so that more of the title bar shows.
        assert!(over(seen(rect(-1_380.0, 876.0, 1_440.0, 900.0), work)));
        // Pushed up so that more than the corner's height shows.
        assert!(over(seen(rect(-1_416.0, 850.0, 1_440.0, 900.0), work)));
        // Within the room for rounding, and just past it.
        assert!(!over(seen(rect(-1_414.0, 874.0, 1_440.0, 900.0), work)));
        assert!(over(seen(rect(-1_413.5, 876.0, 1_440.0, 900.0), work)));
    }

    #[test]
    fn a_frame_that_misses_the_working_area_sees_nothing() {
        let work = rect(0.0, 0.0, 1_440.0, 900.0);
        assert_eq!(seen(rect(-2_000.0, 1_000.0, 1_440.0, 900.0), work), (0.0, 0.0));
        assert_eq!(seen(rect(-1_440.0, 900.0, 1_440.0, 900.0), work), (0.0, 0.0));
    }

    #[test]
    fn numbers_are_written_as_the_form_has_them() {
        assert_eq!(num(-1_416.0), "-1416");
        assert_eq!(num(876.0), "876");
        assert_eq!(num(0.5), "0.5");
        assert_eq!(num(1_030.25), "1030.25");
        assert_eq!(num(1.0 / 3.0), "0.333");
        assert_eq!(num(-0.0), "0");
        assert_eq!(num(-0.0001), "0");
        assert_eq!(num(f64::NAN), "0");
    }

    #[test]
    fn the_window_line_is_in_the_form_of_the_example() {
        let work = rect(0.0, 0.0, 1_440.0, 900.0);
        let frame = rect(-1_416.0, 876.0, 1_440.0, 900.0);
        assert_eq!(
            line("aside", frame, seen(frame, work), "level=floating focusable=0 spaces=all"),
            "window placed=aside left=-1416 top=876 width=1440 height=900 seen_width=24 seen_height=24 level=floating focusable=0 spaces=all"
        );
    }

    #[test]
    fn the_behaviour_sets_the_five_flags_and_no_other() {
        assert_eq!(
            BEHAVIOUR.bits(),
            (1 << 0) | (1 << 4) | (1 << 6) | (1 << 8) | (1 << 18)
        );
    }
}
