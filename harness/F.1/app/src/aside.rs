//! A rehearsal's window stands aside, so that a rehearsal goes on while the owner works at the
//! machine (harness/F.1/SESSION.md, "A rehearsal's window stands aside", and "The lines of a
//! rehearsal's window and page"). The model is unit F.6's scripted window (`aside.rs` of that
//! harness); what F.1 adds is that a rehearsal changes its own window's size, and keeps the corner
//! as it does.
//!
//! WebKit gives a page no frames while its window is wholly covered or wholly off the screens, and
//! every wait of the page waits on a frame. So a rehearsal's window floats at AppKit's floating
//! level on every Space, can take no key, has no title bar (AppKit brings a titled window back onto
//! the screen as it is ordered in, and leaves a borderless one where it is put), and lies off the
//! main screen's working area but for its upper right corner: the corner, a square of 24 points at
//! the working area's lower left corner. With the Dock shown at the bottom or the left, a strip of
//! the window also lies in the Dock's band, which `seen` does not count. The pure reckoning (the
//! corner rule, the fitted size, `seen` and the bound) is `corner.rs`.
//!
//! - [`asked`] reads the screens before the window is built, and gives the frame it is built with:
//!   the fitted size, at the place of the corner rule (`session.rs`, `setup`, builds it hidden).
//! - [`place`] places it, once in each start, in the form's eight steps: tried unseen, made opaque
//!   only once its frame, read back, shows no more than the corner.
//! - [`set_size`] sets a size and the place that keeps the corner in one change of the frame, and
//!   reads it back.
//! - [`window_event`] and the screens' notice look at the window again after a change that the
//!   harness did not make, and never move it back.
//! - [`stay_awake`] holds an activity of the process against the slowing of an application that is
//!   not in front.
//!
//! A window that shows more than the corner is refused: made transparent and hidden at once, and
//! the rehearsal ends with status 5 (`rehearsal::WINDOW_REFUSED_STATUS`), as a late part ends.
//!
//! Only a rehearsal reaches this module: every caller stands behind `run::rehearsal()`, in
//! `session.rs`, and the page's script [`PAGE`] is given to a rehearsal's web view alone. Nothing
//! here calls on the pointer, and nothing makes or sends an event of any kind. Every call on AppKit
//! is made on the main thread; where a caller is not on it, the window is refused or the look does
//! nothing, as the form says.

use std::ptr::NonNull;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Mutex, OnceLock};

use objc2::rc::Retained;
use objc2::runtime::{NSObjectProtocol, ProtocolObject};
use objc2_app_kit::{
    NSApplicationDidChangeScreenParametersNotification, NSFloatingWindowLevel, NSScreen, NSWindow,
    NSWindowCollectionBehavior, NSWindowStyleMask,
};
use objc2_foundation::{
    MainThreadMarker, NSActivityOptions, NSNotification, NSNotificationCenter, NSPoint, NSProcessInfo, NSRect, NSSize,
    ns_string,
};
use serde_json::{Map, Value};
use tauri::{WebviewWindow, Window, WindowEvent};

use crate::corner::{self, Rect};
use crate::{fields, log, rehearsal};

/// The page's own part of a rehearsal (SESSION.md, "The page says when it is not seen" and "The page
/// stops the input of the person at the machine"): given to a rehearsal's web view alone, as a
/// script that runs before any script of the page (`session.rs`, `setup`). Its file lies beside the
/// player, `src/rehearsal/rehearsal.js`, and not in the page's folder: the build takes every file of
/// that folder into the application's executable (`f1-harness`), which a session by hand, the
/// self-check and a rehearsal all run, and names every script there in the header served with every
/// page, so that a session by hand and the self-check would carry it.
pub const PAGE: &str = include_str!("rehearsal/rehearsal.js");

/// The collection behaviour: on every Space, stationary, out of the cycle of windows, over
/// full-screen applications. Each flag comes from another of the header's groups, of which at most
/// one may be set, so together they are allowed.
const BEHAVIOUR: NSWindowCollectionBehavior = NSWindowCollectionBehavior::CanJoinAllSpaces
    .union(NSWindowCollectionBehavior::Stationary)
    .union(NSWindowCollectionBehavior::IgnoresCycle)
    .union(NSWindowCollectionBehavior::FullScreenAuxiliary)
    .union(NSWindowCollectionBehavior::CanJoinAllApplications);

/// The style of the titled window that the page had before: a titled, closable, miniaturizable and
/// resizable window. What such a frame adds to its content is what the fitted size takes off.
const TITLED: NSWindowStyleMask = NSWindowStyleMask::Titled
    .union(NSWindowStyleMask::Closable)
    .union(NSWindowStyleMask::Miniaturizable)
    .union(NSWindowStyleMask::Resizable);

/// The fitted size of this start, read once before the window is built.
static FITTED: OnceLock<(f64, f64)> = OnceLock::new();
/// The frame of the last `window_aside` line, once the placing's line is written; none before.
static WRITTEN: Mutex<Option<Rect>> = Mutex::new(None);
/// Set once the window is refused: it is refused at most once, and a look does nothing after.
static REFUSED: AtomicBool = AtomicBool::new(false);
/// Set while the harness changes the window's frame itself ([`set_size`]): a look made meanwhile,
/// where AppKit tells of the change within the call that makes it, does nothing, so that the
/// harness's own change never gives a `moved` line. Where the notice comes after the call, the look
/// finds the frame that the `kept` line wrote, and writes nothing either.
static CHANGING: AtomicBool = AtomicBool::new(false);

/// The fitted size of this start, once [`asked`] has read it.
#[must_use]
pub fn fitted() -> Option<(f64, f64)> {
    FITTED.get().copied()
}

/// The window's `NSWindow`. Main thread, where the caller holds the marker.
fn ns_window_of(window: &Window, _: MainThreadMarker) -> Option<&NSWindow> {
    let pointer = window.ns_window().ok()?;
    if pointer.is_null() {
        return None;
    }
    // SAFETY: tao gives the NSWindow of the window it made, alive while the window is; the caller
    // is on the main thread, as the marker shows.
    Some(unsafe { &*pointer.cast::<NSWindow>() })
}

/// The attached screens as AppKit gives them, in points from the main screen's upper left.
struct Screens {
    /// The main screen's height: AppKit measures upward from its lower left.
    main_height: f64,
    /// The main screen's working area: the screen less the menu bar and the Dock.
    work: Rect,
    /// The whole frame of every other attached screen.
    others: Vec<Rect>,
}

impl Screens {
    /// Reads the screens; none where no screen is attached. The first of AppKit's screens is the
    /// main one, the one with the menu bar.
    fn read(mtm: MainThreadMarker) -> Option<Self> {
        let screens = NSScreen::screens(mtm);
        let main = screens.firstObject()?;
        let main_height = main.frame().size.height;
        Some(Self {
            main_height,
            work: top_left(main.visibleFrame(), main_height),
            others: screens.iter().skip(1).map(|screen| top_left(screen.frame(), main_height)).collect(),
        })
    }

    /// `seen` of `frame` on these screens.
    fn seen(&self, frame: Rect) -> (f64, f64) {
        corner::seen(frame, self.work, &self.others)
    }
}

/// A rectangle of AppKit's, whose origin is its lower left measured upward from the main screen's
/// lower left, as a [`Rect`] from the main screen's upper left.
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

/// The frame a rehearsal's window is built with: the fitted size (the inner size the page had in the
/// titled window, `wanted` cut to the main screen's working area less what a titled frame adds), at
/// the place of the corner rule. With no title bar the frame is the inner area. Read once in a start,
/// in `setup`, before the window is built. Where it is not on the main thread or no screen can be
/// read, the window is refused before it is made, and none is given.
#[must_use]
pub fn asked(wanted: (f64, f64)) -> Option<Rect> {
    let read = MainThreadMarker::new().and_then(|mtm| Screens::read(mtm).map(|screens| (mtm, screens)));
    let Some((mtm, screens)) = read else {
        refuse(None, None, None, "the screens could not be read before the window was built");
        return None;
    };
    let content = NSRect::new(NSPoint::new(0.0, 0.0), NSSize::new(wanted.0, wanted.1));
    let titled = NSWindow::frameRectForContentRect_styleMask(content, TITLED, mtm);
    let adds = (titled.size.width - content.size.width, titled.size.height - content.size.height);
    let size = corner::fitted(wanted, screens.work, adds);
    let _ = FITTED.set(size);
    Some(corner::placed(screens.work, size))
}

/// The level, the keyboard, the Spaces and the title bar, as read back from the window itself for
/// its `window_aside` line (SESSION.md): `level` `"floating"` where the level is AppKit's floating
/// level and else its number, `focusable` 1 where the window can become the key window and 0 where
/// it cannot, `spaces` `all` where it stands on every Space and `current` where it does not, and
/// `titled` 1 where it has a title bar and 0 where it has none; each null where the window could not
/// be read.
fn kind_of(ns_window: Option<&NSWindow>) -> Map<String, Value> {
    let Some(ns_window) = ns_window else {
        return fields! {"level" => Value::Null, "focusable" => Value::Null, "spaces" => Value::Null, "titled" => Value::Null};
    };
    let level = ns_window.level();
    let level = if level == NSFloatingWindowLevel { Value::from("floating") } else { Value::from(level) };
    let spaces = if ns_window.collectionBehavior().contains(NSWindowCollectionBehavior::CanJoinAllSpaces) {
        "all"
    } else {
        "current"
    };
    fields! {
        "level" => level,
        "focusable" => i32::from(ns_window.canBecomeKeyWindow()),
        "spaces" => spaces,
        "titled" => i32::from(ns_window.styleMask().contains(NSWindowStyleMask::Titled)),
    }
}

/// Writes a `window_aside` line: `placed`, the frame found and `seen` (null where they could not be
/// read), and what [`kind_of`] read back.
fn write(placed: &str, found: Option<Rect>, shown: Option<(f64, f64)>, kind: Map<String, Value>) {
    let number = |value: Option<f64>| value.map_or(Value::Null, Value::from);
    let mut line = fields! {
        "name" => "window_aside", "placed" => placed,
        "left" => number(found.map(|f| f.left)), "top" => number(found.map(|f| f.top)),
        "width" => number(found.map(|f| f.width)), "height" => number(found.map(|f| f.height)),
        "seen_width" => number(shown.map(|s| s.0)), "seen_height" => number(shown.map(|s| s.1)),
    };
    line.extend(kind);
    log::put("diag", line);
}

/// A frame as a sentence names it.
fn told(rect: Option<Rect>) -> String {
    rect.map_or_else(
        || "a frame that could not be read".to_owned(),
        |r| format!("left {} top {} width {} height {}", r.left, r.top, r.width, r.height),
    )
}

/// The window is refused (SESSION.md, "A window refused"), at most once: the end of the rehearsal
/// is begun first, which starts the thread that ends the process five seconds later where it has
/// not ended by then (`rehearsal::begin_end`); the window is made transparent and hidden at once;
/// one sentence goes to standard error; the `window_aside` line with `placed` `refused` is written,
/// with the frame `found` and its `seen`; and the rehearsal ends with status 5, as a late part ends.
/// Where another of the rehearsal's ends has begun already, the window is hidden and the line written
/// all the same, and that end is left to finish: this returns. Main thread, where it can hide the
/// window by AppKit; elsewhere it asks the window to hide.
fn refuse(window: Option<&Window>, found: Option<Rect>, shown: Option<(f64, f64)>, why: &str) {
    if REFUSED.swap(true, Ordering::SeqCst) {
        return;
    }
    let ending = rehearsal::begin_end(rehearsal::WINDOW_REFUSED_STATUS);
    let ns_window = MainThreadMarker::new().zip(window).and_then(|(mtm, window)| ns_window_of(window, mtm));
    match (ns_window, window) {
        (Some(ns_window), _) => {
            ns_window.setAlphaValue(0.0);
            ns_window.orderOut(None);
        }
        (None, Some(window)) => {
            let _ = window.hide();
        }
        (None, None) => {}
    }
    if ending {
        let shown_words = shown.map_or_else(|| "a part that could not be read".to_owned(), |s| format!("{} by {} points", s.0, s.1));
        eprintln!(
            "f1-harness: the rehearsal ends: its window could not be kept aside ({why}; found at {}, {} of it on a screen), so it is hidden",
            told(found),
            shown_words,
        );
    }
    write("refused", found, shown, kind_of(ns_window));
    if ending {
        rehearsal::end("window_refused", rehearsal::WINDOW_REFUSED_STATUS);
    }
}

/// Places a rehearsal's window aside, once in each start, in `setup`, on the main thread, once it is
/// built hidden, with no title bar, at the place of the corner rule and with the fitted size
/// ([`asked`]). The form's eight steps, in its order: made transparent before it is first ordered in
/// (refused where something had ordered it in already); the collection behaviour; not hidden with its
/// application and not movable by a person; AppKit's floating level by AppKit's own setter; moved to
/// the place of the corner rule only where its built frame is not already there; ordered in without
/// being made key; its frame read back and `seen` reckoned, refused while it is still transparent
/// where `seen` is over the bound, and otherwise, and only here, made opaque; the `window_aside` line
/// with `placed` `aside` written, and the screens watched from then on. Where the window or the
/// screens cannot be read, the window is refused.
pub fn place(window: &WebviewWindow) {
    let plain = window.as_ref().window();
    let Some(mtm) = MainThreadMarker::new() else {
        refuse(Some(&plain), None, None, "the window was placed off the main thread");
        return;
    };
    let Some(ns_window) = ns_window_of(&plain, mtm) else {
        refuse(Some(&plain), None, None, "the window could not be read at its placing");
        return;
    };
    // 1. Transparent before anything else. It was built hidden, so nothing should have ordered it
    // in; where something had, it was seen opaque before its frame was read back, and it is refused.
    let ordered_in_before = ns_window.isVisible();
    ns_window.setAlphaValue(0.0);
    if ordered_in_before {
        let screens = Screens::read(mtm);
        let found = screens.as_ref().map(|s| top_left(ns_window.frame(), s.main_height));
        let shown = screens.as_ref().zip(found).map(|(s, f)| s.seen(f));
        refuse(Some(&plain), found, shown, "the window had been ordered in before it was made transparent");
        return;
    }
    // 2 to 4.
    ns_window.setCollectionBehavior(BEHAVIOUR);
    ns_window.setCanHide(false);
    ns_window.setMovable(false);
    // AppKit's floating level, 3, by AppKit's own setter: the builder's `always_on_top` would give
    // tao's own constant, another level.
    ns_window.setLevel(NSFloatingWindowLevel);
    // 5. Moved only where it was not built at the place of the corner rule.
    let Some(screens) = Screens::read(mtm) else {
        refuse(Some(&plain), None, None, "the screens could not be read at the placing");
        return;
    };
    let built = top_left(ns_window.frame(), screens.main_height);
    let wanted = corner::placed(screens.work, (built.width, built.height));
    if built != wanted {
        ns_window.setFrameTopLeftPoint(NSPoint::new(wanted.left, screens.main_height - wanted.top));
    }
    // 6. Ordered in at the front of its level, still transparent, without being made key and
    // without making the application active.
    ns_window.orderFrontRegardless();
    // 7. Read back: the decision.
    let Some(screens) = Screens::read(mtm) else {
        refuse(Some(&plain), None, None, "the screens could not be read once the window was ordered in");
        return;
    };
    let found = top_left(ns_window.frame(), screens.main_height);
    let shown = screens.seen(found);
    if corner::over(shown) {
        // Hidden while it is still transparent.
        refuse(Some(&plain), Some(found), Some(shown), "more than the corner was on a screen once it was ordered in");
        return;
    }
    // The one place where the window is made opaque.
    ns_window.setAlphaValue(1.0);
    // 8.
    if let Ok(mut written) = WRITTEN.lock() {
        *written = Some(found);
    }
    write("aside", Some(found), Some(shown), kind_of(Some(ns_window)));
    watch_screens(&plain);
}

/// Sets the window to `size` together with the place that the corner rule gives it on the working
/// area as it stands, in one change of the frame (`setFrame:display:`, the frame of a window with no
/// title bar being its content), so that at no moment between is more of it on the working area than
/// the corner, or nothing of it. The page gets the new size as it would from any change. The frame
/// is then read back and `seen` reckoned: over the bound, the window is refused; otherwise a
/// `window_aside` line with `placed` `kept` is written, whether or not the size differs from the one
/// before. Where the screens cannot be read before the change, or the window or the screens after
/// it, the window is refused. Main thread (a command of the page, or a key the player pressed there).
pub fn set_size(window: &WebviewWindow, size: (f64, f64)) {
    if REFUSED.load(Ordering::SeqCst) {
        return;
    }
    let plain = window.as_ref().window();
    let Some(mtm) = MainThreadMarker::new() else {
        refuse(Some(&plain), None, None, "a size was asked off the main thread");
        return;
    };
    let (Some(screens), Some(ns_window)) = (Screens::read(mtm), ns_window_of(&plain, mtm)) else {
        refuse(Some(&plain), None, None, "the screens or the window could not be read before a change of size");
        return;
    };
    let frame = corner::placed(screens.work, size);
    CHANGING.store(true, Ordering::SeqCst);
    ns_window.setFrame_display(appkit(frame, screens.main_height), true);
    CHANGING.store(false, Ordering::SeqCst);
    let (Some(screens), Some(ns_window)) = (Screens::read(mtm), ns_window_of(&plain, mtm)) else {
        refuse(Some(&plain), None, None, "the screens or the window could not be read after a change of size");
        return;
    };
    let found = top_left(ns_window.frame(), screens.main_height);
    let shown = screens.seen(found);
    if corner::over(shown) {
        refuse(Some(&plain), Some(found), Some(shown), "more than the corner was on a screen after a change of size");
        return;
    }
    if let Ok(mut written) = WRITTEN.lock() {
        *written = Some(found);
    }
    write("kept", Some(found), Some(shown), kind_of(Some(ns_window)));
}

/// A rehearsal's window's events, after what they call in any start (`session.rs`): where the
/// window reports that it was moved or resized or that its scale changed, it is looked at
/// ([`look`]). Every other event is left.
pub fn window_event(window: &Window, event: &WindowEvent) {
    if matches!(event, WindowEvent::Moved(_) | WindowEvent::Resized(_) | WindowEvent::ScaleFactorChanged { .. }) {
        look(window);
    }
}

/// The look (SESSION.md, "The looks"): the window's frame and the screens are read again and `seen`
/// reckoned; over the bound, the window is refused; otherwise, where the frame differs from the frame
/// of the last `window_aside` line, a line with `placed` `moved` is written, and else nothing. The
/// window is never moved back. Before the placing's line, after a refusal, while the harness changes
/// the frame itself, off the main thread, and where the window or the screens cannot be read, it does
/// nothing.
fn look(window: &Window) {
    if REFUSED.load(Ordering::SeqCst) || CHANGING.load(Ordering::SeqCst) {
        return;
    }
    let Some(last) = WRITTEN.lock().ok().and_then(|written| *written) else {
        return;
    };
    let Some(mtm) = MainThreadMarker::new() else {
        return;
    };
    let (Some(screens), Some(ns_window)) = (Screens::read(mtm), ns_window_of(window, mtm)) else {
        return;
    };
    let found = top_left(ns_window.frame(), screens.main_height);
    let shown = screens.seen(found);
    if corner::over(shown) {
        refuse(Some(window), Some(found), Some(shown), "something else than the harness moved or resized the window, or the screens changed");
        return;
    }
    if found != last {
        if let Ok(mut written) = WRITTEN.lock() {
            *written = Some(found);
        }
        write("moved", Some(found), Some(shown), kind_of(Some(ns_window)));
    }
}

/// Looks at the window again whenever AppKit tells the application that the screens changed (one
/// joined, removed or moved, or the main screen's working area changed): a screen joined beside the
/// main one may lie where the rest of the window lies. The observer is kept for the process's life.
/// Main thread, once the window is placed.
fn watch_screens(window: &Window) {
    let window = window.clone();
    let changed = block2::RcBlock::new(move |_: NonNull<NSNotification>| look(&window));
    // SAFETY: the name is AppKit's own notification's, posted for the application with no object;
    // the block takes the notification and returns nothing, as the method asks, and holds only a
    // handle to the window. `look` does nothing off the main thread.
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

/// An activity of the process, user-initiated and latency-critical, held for the rehearsal's length
/// by whoever keeps what this gives: the system would otherwise slow the timers of an application
/// that is not in front and whose only part on the screen is a still corner. It keeps the machine
/// from idle sleep while it is held, and leaves the display to dim and sleep, and the screen to lock,
/// as the owner set them.
#[must_use]
pub fn stay_awake() -> Retained<ProtocolObject<dyn NSObjectProtocol>> {
    NSProcessInfo::processInfo().beginActivityWithOptions_reason(
        NSActivityOptions::UserInitiated | NSActivityOptions::LatencyCritical,
        ns_string!("a rehearsal draws its frames while its window stands aside"),
    )
}
