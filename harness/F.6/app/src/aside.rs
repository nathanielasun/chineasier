//! A scripted run's window stands aside, so that the run goes on while the owner works at the
//! machine (harness/F.6/SESSION.md, "The window of a scripted run stands aside").
//!
//! WebKit stops a page's frames while the page's window is wholly covered, and every wait of the
//! page waits on a frame, so a scripted run whose window the owner's own windows covered stalled
//! until its clock ended it. Its window therefore keeps the inner size the page had, so that the
//! stage is the same, floats at the floating level on every Space, can take no key, and lies off
//! the working area but for its upper right corner: a square of [`CORNER`] points at the lower left
//! corner of the main screen's working area (the screen less the menu bar and the Dock). Where the
//! Dock is shown at the bottom or the left, the part of the window in the Dock's band is also on
//! the screen, 24 points one way and as long as the Dock is thick the other. WebKit keeps drawing
//! a page while any part of its window can be seen.
//!
//! The window has no title bar, since AppKit brings a titled window back onto the screen when it
//! is ordered in (the first trial read its frame back at the screen's upper left) and leaves a
//! borderless one where it is put. Its frame is then its inner area, and the corner on the screen
//! is the page's own upper right corner. `main.rs` builds it hidden, already at the corner,
//! unresizable (a borderless window of tao keeps an edge that can be dragged unless it is built
//! so), with the size [`asked`] gives: the inner size the page had in the titled window, which
//! AppKit fitted to the working area.
//!
//! The part of the window that is seen is `seen` ([`seen`], as SESSION.md defines it in that one
//! place): on the main screen, the part of the window's frame that lies on its working area; on any
//! other attached screen, the part that lies on that screen's whole frame; the largest of these,
//! read from AppKit's own frames, in points. So with the Dock shown at the bottom or the left, the
//! strip of the window in the Dock's band (24 points one way, as long as the Dock is thick the
//! other) is not counted, and the bound does not bound it; it shows where the Dock's own tile does
//! not cover it. A frame brought back onto the main screen is still caught, the working area being
//! nearly all of it. A frame that came to lie in the Dock's band alone would have a `seen` of 0 by
//! 0 and would not be refused. It is reckoned when the window is placed, again when the
//! window's frame changes, and again when the screens change. Where either of its sides is over the
//! corner and [`ROUNDING`] in `seen`, as at the placing or after the system moved or resized the
//! window or a screen was joined, removed or moved, the window is hidden at once and the run ends
//! with status 4 (`ASIDE_REFUSED`), rather than cover the owner's work. Nothing here moves the window
//! back, so that it never fights the system.
//!
//! A placing is tried unseen: the window is made transparent (AppKit's `alphaValue` 0) before it is
//! first ordered in, and opaque only once its frame, read back, has a `seen` of no more than the
//! corner and [`ROUNDING`]. A window refused at its placing is hidden while it is still transparent, so that it
//! is never seen.
//!
//! Only a scripted run (`Round::All`) reaches this module: `main.rs` calls [`place`] from the
//! scripted block of `.setup`, [`window_event`] from the window's events where the run is scripted,
//! and [`stay_awake`] before the event loop where the run is scripted; [`place`] alone watches the
//! screens. A sitting reaches none of it. Nothing here calls on the pointer, and nothing makes or
//! sends an event of any kind.

use std::ptr::NonNull;
use std::sync::Mutex;
use std::sync::atomic::{AtomicBool, Ordering};

use objc2::rc::Retained;
use objc2::runtime::{NSObjectProtocol, ProtocolObject};
use objc2_app_kit::{
    NSApplicationDidChangeScreenParametersNotification, NSFloatingWindowLevel, NSScreen, NSWindow,
    NSWindowCollectionBehavior, NSWindowStyleMask,
};
use objc2_foundation::{
    MainThreadMarker, NSActivityOptions, NSNotification, NSNotificationCenter, NSPoint,
    NSProcessInfo, NSRect, NSSize, ns_string,
};
use tauri::{AppHandle, Manager as _, WebviewWindow, Window, WindowEvent};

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

/// The style of the titled window that the page had before, tao's for a window with decorations:
/// what such a frame adds to its content is what the page gave to the title bar.
const TITLED: NSWindowStyleMask = NSWindowStyleMask::Titled
    .union(NSWindowStyleMask::Closable)
    .union(NSWindowStyleMask::Miniaturizable)
    .union(NSWindowStyleMask::Resizable);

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

/// The inner size the page had in a titled window whose content was asked to be `wanted`, where a
/// titled frame adds `adds` (its width and height) to its content and AppKit fitted that frame to
/// the working area `work`: the content less what the frame would make too large for the area.
#[must_use]
pub fn inner(wanted: (f64, f64), work: Rect, adds: (f64, f64)) -> (f64, f64) {
    (
        wanted.0.min(work.width - adds.0),
        wanted.1.min(work.height - adds.1),
    )
}

/// The width and height of the part of `frame` that lies on `area`, 0 by 0 where they do not meet:
/// a frame that lies beside a screen, level with it, has no part on it, however far the two run
/// side by side.
#[must_use]
pub fn part(frame: Rect, area: Rect) -> (f64, f64) {
    let side = |from: f64, length: f64, area_from: f64, area_length: f64| {
        ((from + length).min(area_from + area_length) - from.max(area_from)).max(0.0)
    };
    let width = side(frame.left, frame.width, area.left, area.width);
    let height = side(frame.top, frame.height, area.top, area.height);
    if width > 0.0 && height > 0.0 {
        (width, height)
    } else {
        (0.0, 0.0)
    }
}

/// Whether a part of the window shows more of it than the corner and the room for rounding: the
/// run then refuses to go on.
#[must_use]
pub fn over(seen: (f64, f64)) -> bool {
    seen.0 > CORNER + ROUNDING || seen.1 > CORNER + ROUNDING
}

/// `seen` (SESSION.md, "The window of a scripted run stands aside", which defines it there alone):
/// the part of `frame` that lies on the main screen's working area `work` (the screen less the menu
/// bar and the Dock), and the part that lies on the whole frame of each of `others`, every other
/// attached screen; the largest of these by its area, 0 by 0 where it lies on none. A part that is
/// [`over`] the bound is taken before any that is not, so that `seen` is over the bound exactly
/// where the window shows more than the corner on the working area or on another screen, even where that part is a thin strip
/// smaller than the corner.
#[must_use]
pub fn seen(frame: Rect, work: Rect, others: &[Rect]) -> (f64, f64) {
    std::iter::once(work)
        .chain(others.iter().copied())
        .map(|area| part(frame, area))
        .fold((0.0, 0.0), |kept, found| {
            let rank = |p: (f64, f64)| (over(p), p.0 * p.1);
            let (kept_over, kept_area) = rank(kept);
            let (found_over, found_area) = rank(found);
            if (found_over, found_area) > (kept_over, kept_area) {
                found
            } else {
                kept
            }
        })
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
/// the part of it that is seen, as SESSION.md's "The window of a scripted run stands aside"
/// defines it, and `kind` the level, the keyboard, the Spaces and the title bar as read back from
/// the window (`level=floating focusable=0 spaces=all titled=0` where all is as it is set).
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

/// The attached screens as AppKit gives them, in points, measured from the upper left of the main
/// screen (the first of AppKit's screens, the one with the menu bar, whose lower left is AppKit's
/// origin and whose upper left is where the window's position is measured from).
struct Screens {
    /// The main screen itself.
    main: Retained<NSScreen>,
    /// The main screen's height: AppKit measures upward from its lower left.
    main_height: f64,
    /// The main screen's working area: the screen less the menu bar and the Dock. `seen` is
    /// reckoned against it on the main screen.
    work: Rect,
    /// The whole frame of every other attached screen, against which `seen` is reckoned on each.
    others: Vec<Rect>,
}

impl Screens {
    /// Reads the screens. Main thread.
    fn read(mtm: MainThreadMarker) -> tauri::Result<Self> {
        let screens = NSScreen::screens(mtm);
        let main = screens.firstObject().ok_or_else(|| {
            tauri::Error::Anyhow(std::io::Error::other("no screen is attached").into())
        })?;
        let main_height = main.frame().size.height;
        Ok(Self {
            work: top_left(main.visibleFrame(), main_height),
            others: screens
                .iter()
                .skip(1)
                .map(|screen| top_left(screen.frame(), main_height))
                .collect(),
            main,
            main_height,
        })
    }

    /// `seen` of `frame` on these screens ([`seen`]).
    fn seen(&self, frame: Rect) -> (f64, f64) {
        seen(frame, self.work, &self.others)
    }
}

/// A rectangle of AppKit's, whose origin is its lower left measured upward from the main screen's
/// lower left, as a [`Rect`] measured from the main screen's upper left.
fn top_left(rect: NSRect, main_height: f64) -> Rect {
    Rect {
        left: rect.origin.x,
        top: main_height - (rect.origin.y + rect.size.height),
        width: rect.size.width,
        height: rect.size.height,
    }
}

/// A [`Rect`] as AppKit's rectangle: the inverse of [`top_left`].
fn appkit(rect: Rect, main_height: f64) -> NSRect {
    NSRect::new(
        NSPoint::new(rect.left, main_height - (rect.top + rect.height)),
        NSSize::new(rect.width, rect.height),
    )
}

/// A frame as the terminal is told it: `left=<pt> top=<pt> width=<pt> height=<pt>`.
fn told(rect: Rect) -> String {
    format!(
        "left={} top={} width={} height={}",
        num(rect.left),
        num(rect.top),
        num(rect.width),
        num(rect.height)
    )
}

/// The frame a scripted run's window is built with, from the upper left of the main screen: the
/// inner size the page had in the titled window, whose content was asked to be `wanted` and whose
/// frame AppKit fitted to the main screen's working area (1440 by 868 on this laptop, whose working
/// area is 1440 by 900 and whose title bar takes 32), and the place that puts only the window's
/// upper right corner on the screen. With no title bar the frame is the inner area. Main thread, in
/// `.setup`, before the window is built.
///
/// # Errors
///
/// Where it is not on the main thread or no screen is attached.
pub fn asked(wanted: (f64, f64)) -> tauri::Result<Rect> {
    let mtm = main_thread()?;
    let screens = Screens::read(mtm)?;
    let content = NSRect::new(NSPoint::new(0.0, 0.0), NSSize::new(wanted.0, wanted.1));
    let titled = NSWindow::frameRectForContentRect_styleMask(content, TITLED, mtm);
    let adds = (
        titled.size.width - content.size.width,
        titled.size.height - content.size.height,
    );
    let (width, height) = inner(wanted, screens.work, adds);
    let (left, top) = corner(screens.work, (width, height));
    let frame = Rect {
        left,
        top,
        width,
        height,
    };
    say(&format!(
        "the scripted run's window is built with no title bar, hidden, at {}: the working area is {}, and a title bar would take {} by {}",
        told(frame),
        told(screens.work),
        num(adds.0),
        num(adds.1),
    ));
    Ok(frame)
}

/// The window's frame as AppKit holds it, in points, from the upper left of the main screen.
fn frame_of(ns_window: &NSWindow, main_height: f64) -> Rect {
    top_left(ns_window.frame(), main_height)
}

/// The main thread's marker, or an error where the caller is not on the main thread.
fn main_thread() -> tauri::Result<MainThreadMarker> {
    MainThreadMarker::new().ok_or_else(|| {
        tauri::Error::Anyhow(
            std::io::Error::other("the window is placed from the main thread alone").into(),
        )
    })
}

/// The level, the keyboard, the Spaces and the title bar as read back from the window itself, for
/// its `window` line (SESSION.md): `level` is `floating` where the window's level is AppKit's
/// floating level, or else the level's number; `focusable` is 1 where the window can become the key
/// window and 0 where it cannot; `spaces` is `all` where the window stands on every Space and
/// `current` where it does not; `titled` is 1 where the window has a title bar and 0 where it has
/// none; and each is `none` where the window could not be read.
fn kind_of(window: &Window) -> String {
    let Ok(ns_window) = ns_window_of(window) else {
        return "level=none focusable=none spaces=none titled=none".to_owned();
    };
    let level = ns_window.level();
    let level = if level == NSFloatingWindowLevel {
        "floating".to_owned()
    } else {
        level.to_string()
    };
    let focusable = i32::from(ns_window.canBecomeKeyWindow());
    let spaces = if ns_window
        .collectionBehavior()
        .contains(NSWindowCollectionBehavior::CanJoinAllSpaces)
    {
        "all"
    } else {
        "current"
    };
    let titled = i32::from(ns_window.styleMask().contains(NSWindowStyleMask::Titled));
    format!("level={level} focusable={focusable} spaces={spaces} titled={titled}")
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

/// The run refuses to go on: the window made transparent (where it is not already) and hidden at
/// once, the terminal told, the frame found written in a `window` line with `placed=moved`, and the
/// run ended with `ASIDE_REFUSED`, without `done`. Main thread.
fn refuse(app: &AppHandle, window: &Window, found: Rect, seen: (f64, f64)) {
    if REFUSED.swap(true, Ordering::SeqCst) {
        return;
    }
    match ns_window_of(window) {
        Ok(ns_window) => {
            ns_window.setAlphaValue(0.0);
            ns_window.orderOut(None);
        }
        Err(_) => {
            let _ = window.hide();
        }
    }
    say(&format!(
        "the scripted run's window could not be kept aside: it would cover {} by {} points of the screen, so it is hidden and the run ends",
        num(seen.0),
        num(seen.1),
    ));
    write(app, &line("moved", found, seen, &kind_of(window)));
    end(app, ASIDE_REFUSED);
}

/// Places the scripted run's window aside: in `.setup`, on the main thread, once it is built hidden
/// with no title bar, at the corner and with the page's size ([`asked`]). The placing is tried
/// unseen: the window is made transparent first, before it is first ordered in. It then stands on
/// every Space, cannot be hidden by "Hide Others" nor moved, stands at the floating level, is put
/// (again, where it is not there) so that only its upper right corner lies on the working area, at
/// the area's lower left, and is ordered in at the front of its level, still transparent, without
/// taking the keyboard and without making the application active. Before it is ordered in, AppKit is
/// asked what it would do with that frame on the main screen (`constrainFrameRect:toScreen:`), and
/// its answer is told on the terminal, as a diagnosis and not as the decision. The decision is the
/// frame read back once the window is ordered in: where `seen` is more than the corner
/// and the room for rounding, the run refuses to go on and the window is hidden while it is still transparent,
/// so that a refused window is never seen; otherwise, and only then, the window is made opaque and
/// the `window` line with `placed=aside` is written, directly after the `power` line.
///
/// # Errors
///
/// Where the window or the screens cannot be read; the window is then still transparent.
pub fn place(app: &AppHandle, window: &WebviewWindow) -> tauri::Result<()> {
    let plain = window.as_ref().window();
    let ns_window = ns_window_of(&plain)?;
    // Transparent before anything else. The window was built hidden, so that nothing has ordered it
    // in yet; where something had, it was seen opaque before its frame was read back, against the
    // order the run is held to, and the run refuses to go on.
    let ordered_in_before = ns_window.isVisible();
    ns_window.setAlphaValue(0.0);
    if ordered_in_before {
        let screens = Screens::read(main_thread()?)?;
        let found = frame_of(ns_window, screens.main_height);
        say("the scripted run's window was ordered in before it was made transparent");
        refuse(app, &plain, found, screens.seen(found));
        return Ok(());
    }
    ns_window.setCollectionBehavior(BEHAVIOUR);
    ns_window.setCanHide(false);
    ns_window.setMovable(false);
    // AppKit's floating level, 3, set by AppKit's own setter alone: the builder's `always_on_top`
    // would set tao's own constant, which is the floating level's key in Core Graphics, 5, and not
    // the level, so the window is built without it.
    ns_window.setLevel(NSFloatingWindowLevel);
    let mtm = main_thread()?;
    let screens = Screens::read(mtm)?;
    let built = frame_of(ns_window, screens.main_height);
    let (left, top) = corner(screens.work, (built.width, built.height));
    let wanted = Rect {
        left,
        top,
        width: built.width,
        height: built.height,
    };
    // The window is moved before it is ordered in, where it was not built at the corner: the placing
    // that AppKit keeps for a borderless window (the first of decision 12's placings, which held).
    if built != wanted {
        ns_window.setFrameTopLeftPoint(NSPoint::new(left, screens.main_height - top));
    }
    let before = frame_of(ns_window, screens.main_height);
    let would = top_left(
        ns_window
            .constrainFrameRect_toScreen(appkit(wanted, screens.main_height), Some(&screens.main)),
        screens.main_height,
    );
    say(&format!(
        "the scripted run's window: asked {}; built {}; before it is ordered in {}; AppKit's constrainFrameRect:toScreen: would give {} (a diagnosis, not the decision)",
        told(wanted),
        told(built),
        told(before),
        told(would),
    ));
    ns_window.orderFrontRegardless();
    let screens = Screens::read(mtm)?;
    let found = frame_of(ns_window, screens.main_height);
    let shown = screens.seen(found);
    say(&format!(
        "the scripted run's window: read back {} once ordered in, of which {} by {} on a screen",
        told(found),
        num(shown.0),
        num(shown.1),
    ));
    if over(shown) {
        // Hidden while it is still transparent.
        refuse(app, &plain, found, shown);
        return Ok(());
    }
    if let Ok(mut written) = WRITTEN.lock() {
        *written = Some(found);
    }
    // The one place where the window is made opaque: its frame, read back, has a `seen` of no more than the
    // corner and the room for rounding.
    ns_window.setAlphaValue(1.0);
    write(app, &line("aside", found, shown, &kind_of(&plain)));
    watch_screens(&plain);
    Ok(())
}

/// A scripted run's window's events: where the system moved or resized the window, or changed its
/// scale, after it was placed, the window is looked at again ([`look_again`]). Every other event is
/// left.
pub fn window_event(window: &Window, event: &WindowEvent) {
    if matches!(
        event,
        WindowEvent::Moved(_) | WindowEvent::Resized(_) | WindowEvent::ScaleFactorChanged { .. }
    ) {
        look_again(window);
    }
}

/// Once the window is placed, and until the run refuses to go on: its frame and the screens are
/// read again, a `window` line with `placed=moved` is written where the frame differs from the last
/// one written, and the run refuses to go on where `seen` is then over the bound. The
/// window is never moved back. Main thread; elsewhere it does nothing.
fn look_again(window: &Window) {
    if REFUSED.load(Ordering::SeqCst) {
        return;
    }
    let Some(last) = WRITTEN.lock().ok().and_then(|written| *written) else {
        return;
    };
    let (Ok(mtm), Ok(ns_window)) = (main_thread(), ns_window_of(window)) else {
        return;
    };
    let Ok(screens) = Screens::read(mtm) else {
        return;
    };
    let found = frame_of(ns_window, screens.main_height);
    let shown = screens.seen(found);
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

/// Looks at the window again whenever the screens change (one joined, removed or moved, or the
/// main screen's working area changed), as AppKit tells the application: a screen joined beside the
/// main one may lie where the rest of the window lies. The observer is kept for the process's life.
/// Main thread, once the window is placed.
fn watch_screens(window: &Window) {
    let window = window.clone();
    let changed = block2::RcBlock::new(move |_: NonNull<NSNotification>| look_again(&window));
    // SAFETY: the name is AppKit's own notification name, posted for the application with no
    // object; the block takes the notification and returns nothing, as the method asks, and holds
    // only a handle to the window, which may be sent between threads. `look_again` does nothing off
    // the main thread.
    let observer = unsafe {
        NSNotificationCenter::defaultCenter().addObserverForName_object_queue_usingBlock(
            Some(NSApplicationDidChangeScreenParametersNotification),
            None,
            None,
            &changed,
        )
    };
    std::mem::forget(observer);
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

    /// This laptop's one screen: 1440 by 900 points, its working area the whole of it.
    const MAIN: Rect = Rect {
        left: 0.0,
        top: 0.0,
        width: 1_440.0,
        height: 900.0,
    };

    #[test]
    fn the_page_keeps_the_size_it_had_under_a_title_bar_fitted_to_the_working_area() {
        // This laptop: a working area of 1440 by 900 and a title bar of 32, so that the page of a
        // window asked for 1440 by 900 had 1440 by 868 (the `screen` line of every run before).
        assert_eq!(inner((1_440.0, 900.0), MAIN, (0.0, 32.0)), (1_440.0, 868.0));
        // A working area larger than the window asked for leaves the window as asked.
        assert_eq!(
            inner(
                (1_440.0, 900.0),
                rect(0.0, 25.0, 1_728.0, 1_092.0),
                (0.0, 32.0)
            ),
            (1_440.0, 900.0)
        );
        // A Dock below takes its height from the page as AppKit's fitting did.
        assert_eq!(
            inner(
                (1_440.0, 900.0),
                rect(0.0, 24.0, 1_440.0, 806.0),
                (0.0, 32.0)
            ),
            (1_440.0, 774.0)
        );
    }

    #[test]
    fn on_one_screen_with_no_dock_the_corner_of_the_window_is_a_square_of_24() {
        let (left, top) = corner(MAIN, (1_440.0, 868.0));
        assert_eq!((left, top), (-1_416.0, 876.0));
        let frame = rect(left, top, 1_440.0, 868.0);
        assert_eq!(seen(frame, MAIN, &[]), (24.0, 24.0));
        assert!(!over(seen(frame, MAIN, &[])));
    }

    #[test]
    fn a_dock_on_the_left_moves_the_corner_right_and_the_strip_behind_it_is_not_seen() {
        let work = rect(64.0, 0.0, 1_376.0, 900.0);
        let (left, top) = corner(work, (1_440.0, 868.0));
        assert_eq!((left, top), (-1_352.0, 876.0));
        let frame = rect(left, top, 1_440.0, 868.0);
        // Beside the working area the window lies behind the Dock too, so that on the whole screen
        // 88 points of its width lie; on the main screen `seen` is reckoned against the working
        // area, on which the corner alone lies.
        assert_eq!(part(frame, MAIN), (88.0, 24.0));
        assert_eq!(seen(frame, work, &[]), (24.0, 24.0));
        assert!(!over(seen(frame, work, &[])));
    }

    #[test]
    fn a_dock_below_puts_the_corner_above_it_and_the_strip_behind_it_is_not_seen() {
        // The working area of a screen of 1440 by 900 with a menu bar of 24 and a Dock of 70 below.
        let work = rect(0.0, 24.0, 1_440.0, 806.0);
        let (left, top) = corner(work, (1_440.0, 868.0));
        assert_eq!((left, top), (-1_416.0, 806.0));
        let frame = rect(left, top, 1_440.0, 868.0);
        // Below the working area the window's 24 points of width lie behind the Dock too, so that on
        // the whole screen 94 points of its height lie; on the working area, the corner alone.
        assert_eq!(part(frame, MAIN), (24.0, 94.0));
        assert_eq!(seen(frame, work, &[]), (24.0, 24.0));
        assert!(!over(seen(frame, work, &[])));
    }

    #[test]
    fn a_part_that_lies_on_the_dock_alone_is_not_seen() {
        // A Dock of 70 below: a frame whose corner lies on the Dock, under the working area.
        let work = rect(0.0, 24.0, 1_440.0, 806.0);
        let frame = rect(-1_416.0, 830.0, 1_440.0, 868.0);
        assert_eq!(part(frame, MAIN), (24.0, 70.0));
        assert_eq!(seen(frame, work, &[]), (0.0, 0.0));
    }

    #[test]
    fn a_screen_to_the_left_on_which_the_rest_of_the_window_lies_is_refused() {
        let frame = rect(-1_416.0, 876.0, 1_440.0, 868.0);
        let left = rect(-1_920.0, 0.0, 1_920.0, 1_080.0);
        // On the main screen's working area the corner alone; on the whole frame of the screen to
        // the left, all of the window's width that lies off the main screen, from its top to the
        // screen's bottom.
        assert_eq!(part(frame, MAIN), (24.0, 24.0));
        assert_eq!(part(frame, left), (1_416.0, 204.0));
        assert_eq!(seen(frame, MAIN, &[left]), (1_416.0, 204.0));
        assert!(over(seen(frame, MAIN, &[left])));
    }

    #[test]
    fn a_screen_below_on_which_the_rest_of_the_window_lies_is_refused() {
        let frame = rect(-1_416.0, 876.0, 1_440.0, 868.0);
        let below = rect(0.0, 900.0, 1_440.0, 900.0);
        assert_eq!(part(frame, below), (24.0, 844.0));
        assert_eq!(seen(frame, MAIN, &[below]), (24.0, 844.0));
        assert!(over(seen(frame, MAIN, &[below])));
    }

    #[test]
    fn a_screen_to_the_right_leaves_the_corner_as_it_is() {
        let frame = rect(-1_416.0, 876.0, 1_440.0, 868.0);
        let right = rect(1_440.0, 0.0, 1_920.0, 1_080.0);
        // Level with the window's top but beside it: no part of the window lies on it.
        assert_eq!(part(frame, right), (0.0, 0.0));
        assert_eq!(seen(frame, MAIN, &[right]), (24.0, 24.0));
        assert!(!over(seen(frame, MAIN, &[right])));
    }

    #[test]
    fn a_frame_brought_back_onto_the_main_screen_is_refused() {
        // Wholly on the screen, as the system put the titled window of the first trial.
        assert_eq!(
            seen(rect(0.0, 0.0, 1_440.0, 868.0), MAIN, &[]),
            (1_440.0, 868.0)
        );
        assert!(over(seen(rect(0.0, 0.0, 1_440.0, 868.0), MAIN, &[])));
        // Brought back with the Dock shown, below or on the left: the working area is nearly all of
        // the screen, so it is caught all the same.
        let below = rect(0.0, 24.0, 1_440.0, 806.0);
        assert_eq!(
            seen(rect(0.0, 24.0, 1_440.0, 868.0), below, &[]),
            (1_440.0, 806.0)
        );
        assert!(over(seen(rect(0.0, 24.0, 1_440.0, 868.0), below, &[])));
        let beside = rect(64.0, 0.0, 1_376.0, 900.0);
        assert_eq!(
            seen(rect(0.0, 0.0, 1_440.0, 868.0), beside, &[]),
            (1_376.0, 868.0)
        );
        assert!(over(seen(rect(0.0, 0.0, 1_440.0, 868.0), beside, &[])));
        // Pulled right so that more of its width shows.
        assert!(over(seen(rect(-1_380.0, 876.0, 1_440.0, 868.0), MAIN, &[])));
        // Pushed up so that more than the corner's height shows.
        assert!(over(seen(rect(-1_416.0, 850.0, 1_440.0, 868.0), MAIN, &[])));
        // Within the room for rounding, and just past it.
        assert!(!over(seen(
            rect(-1_414.0, 874.0, 1_440.0, 868.0),
            MAIN,
            &[]
        )));
        assert!(over(seen(rect(-1_413.5, 876.0, 1_440.0, 868.0), MAIN, &[])));
    }

    #[test]
    fn a_thin_strip_over_the_bound_on_one_screen_is_seen_before_a_larger_corner() {
        let frame = rect(-1_416.0, 876.0, 1_440.0, 868.0);
        // A screen whose top edge meets the window's bottom 1 point deep, 30 points of it wide.
        let strip = rect(-1_416.0, 1_743.0, 30.0, 500.0);
        assert_eq!(part(frame, strip), (30.0, 1.0));
        assert_eq!(seen(frame, MAIN, &[strip]), (30.0, 1.0));
        assert!(over(seen(frame, MAIN, &[strip])));
    }

    #[test]
    fn a_frame_on_no_screen_sees_nothing() {
        assert_eq!(
            seen(rect(-2_000.0, 1_000.0, 1_440.0, 868.0), MAIN, &[]),
            (0.0, 0.0)
        );
        assert_eq!(
            seen(rect(-1_440.0, 900.0, 1_440.0, 868.0), MAIN, &[]),
            (0.0, 0.0)
        );
        let left = rect(-1_920.0, 0.0, 1_920.0, 1_080.0);
        assert_eq!(
            seen(rect(-4_000.0, 0.0, 1_440.0, 868.0), MAIN, &[left]),
            (0.0, 0.0)
        );
    }

    #[test]
    fn a_rectangle_of_appkit_is_measured_from_the_main_screen_s_upper_left() {
        // The window of the example: its lower left 1744 points below the main screen's top.
        let appkit = NSRect::new(
            objc2_foundation::NSPoint::new(-1_416.0, -844.0),
            objc2_foundation::NSSize::new(1_440.0, 868.0),
        );
        assert_eq!(
            top_left(appkit, 900.0),
            rect(-1_416.0, 876.0, 1_440.0, 868.0)
        );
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
        // SESSION.md's example: a frame of 1440 by 868, which with no title bar is the page's.
        let frame = rect(-1_416.0, 876.0, 1_440.0, 868.0);
        assert_eq!(
            line(
                "aside",
                frame,
                seen(frame, MAIN, &[]),
                "level=floating focusable=0 spaces=all titled=0"
            ),
            "window placed=aside left=-1416 top=876 width=1440 height=868 seen_width=24 seen_height=24 level=floating focusable=0 spaces=all titled=0"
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
