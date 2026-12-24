//! Carried in part from harness/F.1/app/src/session.rs at commit 9517b3a, as the plan of round
//! 5b's section 5 has it: the pad's commands that the page calls. `hello` is carried as
//! `pad_hello` and `set_part` as `pad_part`; `way_out_shown`, `trial_not_back` and `now` as F.1's;
//! `leave_write_mode` with the cause `page`. `pad_ask` is new (the plan's section 6, "The
//! cursor"). The rest of F.1's session (its parts, their commands, `build.json`) is cut; F.6's own
//! `main.rs` and `session.rs` make the window and the session's folder.
//!
//! Carried as well: `focus`, `will_sleep`, `did_wake`, `observe_sleep` and `observe_window`, each
//! observer putting nothing in place outside a run with the pad; `left_full_screen`, which is the
//! web view's focus and its `diag` line alone, since F.1's `set_window` and `PENDING_SIZE` are cut;
//! `APP` and `window()`, with F.6's window, `"main"`; and the pad's halves of F.1's `setup`
//! ([`setup`]) and `run` ([`start`]). The messages are keyed by `kind` where F.1's were keyed by
//! `type`, and the one that named a window's kind by `kind` names it by `window`. Cut with the
//! rehearsal: its made-up full screen, its keyboard not given and its activation policy.
//! `pad_hello` says as well whether the key monitor is in place (`monitor`), so that the page
//! stops the web view's own keys only where the monitor gives them; and, from round 5c on, the
//! settings of the trackpad that `tap.rs` read as the application started (`trackpad`), which the
//! page writes into the `trackpad` line: four in round 5c, and from round 5d on six, with
//! `clicking` and `clicking_bt`, whether "Tap to click" is on for each trackpad (the plan of round
//! 5d, section 3). `pad_tap` is new in round 5c (the plan of round 5c,
//! section 5): the page asks for a tap, which `tap.rs` makes or counts on the main thread.
//!
//! No command here turns write mode on: only the key T does.

use std::fs::File;
use std::path::Path;
use std::ptr::NonNull;
use std::sync::OnceLock;
use std::sync::atomic::{AtomicBool, Ordering};

use objc2::rc::Retained;
use objc2::runtime::{NSObjectProtocol, ProtocolObject};
use objc2_app_kit::{NSWindow, NSWorkspace};
use objc2_foundation::{MainThreadMarker, NSNotification, NSNotificationCenter};
use serde_json::{Value, json};
use tauri::Manager as _;
use tauri::ipc::Channel;

use crate::clock::{now_ms, wall_ms};
use crate::cursor::{self, Permit};
use crate::{core, fields, keys, log, mode, stream, tap, view};

/// The label of F.6's one window.
const WINDOW: &str = "main";

static APP: OnceLock<tauri::AppHandle> = OnceLock::new();
/// Whether the key monitor is in place: in a run with the pad alone (`keys::install`).
static MONITOR: AtomicBool = AtomicBool::new(false);

fn window() -> Option<tauri::WebviewWindow> {
    APP.get().and_then(|app| app.get_webview_window(WINDOW))
}

/// What `pad_hello` tells the page of the start: the session's name, and how it was started.
struct Started {
    name: String,
    scripted: bool,
    /// The word given to `--sitting`, where the start was an owner's sitting.
    sitting: Option<&'static str>,
}

static STARTED: OnceLock<Started> = OnceLock::new();

/// Keeps what `pad_hello` says of the start. Once, as the run with a window begins.
pub fn started(name: &str, scripted: bool, sitting: Option<&'static str>) {
    let _ = STARTED.set(Started { name: name.to_string(), scripted, sitting });
}

/// Opens the channel on which the pad's events reach the page (file 03 section 3.1,
/// `pad_stream`), and tells the page what this start is, whether the watcher runs, whether the key
/// monitor is in place, the durations it waits by, and the trackpad's settings as read at the start.
#[tauri::command]
pub fn pad_hello(channel: Channel<Value>) -> Value {
    stream::open(channel);
    let started = STARTED.get();
    json!({
        "session": started.map(|s| s.name.clone()),
        "scripted": started.is_some_and(|s| s.scripted),
        "sitting": started.and_then(|s| s.sitting),
        "watcher": mode::WATCHER_OK.load(Ordering::SeqCst),
        "monitor": MONITOR.load(Ordering::SeqCst),
        "durations": crate::durations::now(),
        "trackpad": crate::tap::settings(),
    })
}

/// The page has shown the way out, without which no hold is allowed.
#[tauri::command]
pub fn way_out_shown() {
    mode::WAY_OUT_SHOWN.store(true, Ordering::SeqCst);
}

/// The page asks for a hold, from a panel that says "Press T" (`on`), or withdraws its ask as it
/// leaves that panel. One ask allows one hold.
#[tauri::command]
pub fn pad_ask(on: bool) {
    mode::ask(on);
}

/// The page lets the pad go: after an owner's leg, or at once where a hold it did not ask for is
/// reported.
#[tauri::command]
pub fn leave_write_mode() {
    mode::leave("page", true);
}

/// The owner said that the trial's pointer did not come back: no later hold in this start.
#[tauri::command]
pub fn trial_not_back() {
    mode::trial_not_back();
}

/// The part of the plan's section 2 in hand, 0 to 6, and the leg's name, which every line of
/// `pad.jsonl` is given where it names none.
#[tauri::command]
pub fn pad_part(part: i64, tag: String) {
    log::set_part(part, &tag);
}

/// The application's clock, on which the channel's events give their `at`.
#[tauri::command]
pub fn now() -> f64 {
    now_ms()
}

/// The page asks for a tap (the plan of round 5c, section 5): `seq`, its number in the session;
/// `pattern`, `generic`, `alignment` or `levelChange`; `cause`, what asked; and `touch_at`, the
/// `at` of the channel's message that caused it, where one did. The command does nothing itself
/// but name the work and hand it to the main thread, where `tap::ask` decides, makes or counts,
/// and answers on the channel. A pattern of no other name asks for nothing, and no answer comes.
#[tauri::command]
pub fn pad_tap(seq: u64, pattern: String, cause: String, touch_at: Option<f64>) {
    let Some(pattern) = tap::Pattern::named(&pattern) else {
        return;
    };
    mode::on_main(move || tap::ask(seq, pattern, &cause, touch_at));
}

// ---------------------------------------------------------------------------------------

/// What follows every exit of the window from full screen, once the window library has done its
/// own (W7 of F.1's fifth round): the web view is given the keyboard again. tao's exit
/// (`restore_state_from_fullscreen`, through `set_style_mask`) makes its own view the first
/// responder, a view that wry's web view had replaced, so that F.1's page heard no key after any
/// exit. The call is wry's `focus`, through Tauri's `Webview::set_focus`: `makeFirstResponder`
/// with the web view. Main thread.
fn left_full_screen() {
    let Some(window) = window() else {
        return;
    };
    let webview: &tauri::Webview = window.as_ref();
    let given = webview.set_focus();
    let responder = core::view().map_or_else(|| "none".to_string(), |pad| view::first_responder(&pad));
    log::put(
        "diag",
        fields! {"name" => "keyboard_given", "ok" => i32::from(given.is_ok()), "first_responder" => responder},
    );
}

/// What the session does when the machine is about to sleep: write mode ends first. The line has
/// the wall clock, which goes on in sleep where `rx` stops (W8 of F.1's fifth round).
pub fn will_sleep() {
    mode::leave("sleep", false);
    log::put("event", fields! {"name" => "will_sleep", "wall_ms" => wall_ms()});
    log::flush();
}

/// What the session does when the machine has woken, with the wall clock (W8).
pub fn did_wake() {
    log::put("event", fields! {"name" => "did_wake", "wall_ms" => wall_ms()});
    stream::send(json!({"kind": "woke"}));
}

/// What the session does when its window gains or loses the focus (the keyboard): a line, whether
/// or not the pad is held (W7 of F.1's fifth round), and losing it ends write mode.
pub fn focus(on: bool) {
    log::put("event", fields! {"name" => "window_key", "on" => i32::from(on)});
    if !on {
        mode::leave("focus", false);
    }
    stream::send(json!({"kind": "focus", "on": on}));
}

type Observers = Vec<Retained<ProtocolObject<dyn NSObjectProtocol>>>;

/// The system's notices of the machine about to sleep and of its waking, in a run with the pad
/// alone: elsewhere it puts nothing in place and gives none.
fn observe_sleep() -> Observers {
    if !crate::run::pad() {
        return Vec::new();
    }
    let centre = NSWorkspace::sharedWorkspace().notificationCenter();
    let will = block2::RcBlock::new(|_: NonNull<NSNotification>| will_sleep());
    let woke = block2::RcBlock::new(|_: NonNull<NSNotification>| did_wake());
    // SAFETY: the names are AppKit's own notification names; the blocks take the notification
    // and return nothing, as the method asks. The observers are kept for the process's life.
    unsafe {
        vec![
            centre.addObserverForName_object_queue_usingBlock(
                Some(objc2_app_kit::NSWorkspaceWillSleepNotification),
                None,
                None,
                &will,
            ),
            centre.addObserverForName_object_queue_usingBlock(
                Some(objc2_app_kit::NSWorkspaceDidWakeNotification),
                None,
                None,
                &woke,
            ),
        ]
    }
}

/// The system's notices of the window entering and leaving full screen, and of the application
/// coming in front and going behind, in a run with the pad alone: each writes a line whether or
/// not the pad is held (W7 of F.1's fifth round), and an exit is followed by `left_full_screen`.
/// That is done after the notice has gone to every observer, tao's delegate among them, by a turn
/// of the event loop: a task sent from another thread runs only once the event in hand is over.
/// Elsewhere it puts nothing in place and gives none.
fn observe_window(window: &NSWindow) -> Observers {
    if !crate::run::pad() {
        return Vec::new();
    }
    let centre = NSNotificationCenter::defaultCenter();
    let entered = block2::RcBlock::new(|_: NonNull<NSNotification>| {
        log::put("event", fields! {"name" => "window_full_screen", "on" => 1});
        stream::send(json!({"kind": "window_set", "window": "full"}));
    });
    let left = block2::RcBlock::new(|_: NonNull<NSNotification>| {
        log::put("event", fields! {"name" => "window_full_screen", "on" => 0});
        std::thread::spawn(|| mode::on_main(left_full_screen));
    });
    let active = block2::RcBlock::new(|_: NonNull<NSNotification>| {
        log::put("event", fields! {"name" => "app_active", "on" => 1});
    });
    let behind = block2::RcBlock::new(|_: NonNull<NSNotification>| {
        log::put("event", fields! {"name" => "app_active", "on" => 0});
    });
    let object: &objc2::runtime::AnyObject = window;
    // SAFETY: the names are AppKit's own notification names, the object the window they are
    // posted for; the blocks take the notification and return nothing, as the method asks. The
    // observers are kept for the process's life.
    unsafe {
        vec![
            centre.addObserverForName_object_queue_usingBlock(
                Some(objc2_app_kit::NSWindowDidEnterFullScreenNotification),
                Some(object),
                None,
                &entered,
            ),
            centre.addObserverForName_object_queue_usingBlock(
                Some(objc2_app_kit::NSWindowDidExitFullScreenNotification),
                Some(object),
                None,
                &left,
            ),
            centre.addObserverForName_object_queue_usingBlock(
                Some(objc2_app_kit::NSApplicationDidBecomeActiveNotification),
                None,
                None,
                &active,
            ),
            centre.addObserverForName_object_queue_usingBlock(
                Some(objc2_app_kit::NSApplicationDidResignActiveNotification),
                None,
                None,
                &behind,
            ),
        ]
    }
}

/// The pad's half of the window's setup, in every run with a window, once the window is made: the
/// handle by which other threads ask the main thread to act, in every run; then the native view,
/// the key monitor and the observers, each of which puts nothing in place outside a run with the
/// pad, and the line of each saying what it did. Main thread.
///
/// # Errors
///
/// Where it is not on the main thread, or the window gives no `NSWindow`.
pub fn setup(app: &tauri::AppHandle, window: &tauri::WebviewWindow) -> Result<(), String> {
    let _ = APP.set(app.clone());
    mode::set_app(app.clone());
    let mtm = MainThreadMarker::new().ok_or("setup is not on the main thread")?;
    let pointer = window.ns_window().map_err(|error| error.to_string())?;
    // SAFETY: tao gives the NSWindow of the window it made, alive while the window is.
    let ns_window: &NSWindow = unsafe { &*pointer.cast::<NSWindow>() };
    match view::install(ns_window, mtm) {
        Ok(pad) => {
            let described = view::describe(&pad);
            core::with(|core| core.view = Some(pad));
            log::put("diag", fields! {"name" => "native_view", "lines" => described});
        }
        Err(why) => {
            log::put("diag", fields! {"name" => "native_view", "made" => 0, "why" => why});
        }
    }
    let monitor = keys::install();
    MONITOR.store(monitor.is_some(), Ordering::SeqCst);
    log::put("diag", fields! {"name" => "key_monitor", "installed" => i32::from(monitor.is_some())});
    let mut observers = observe_sleep();
    observers.extend(observe_window(ns_window));
    log::put("diag", fields! {"name" => "observers", "count" => observers.len()});
    // Kept for the life of the process.
    std::mem::forget(monitor);
    std::mem::forget(observers);
    Ok(())
}

/// The pad's half of a start, in every run with a window, once `pad.jsonl` is open with its first
/// line: the session's permit, granted by `--sitting 5b`, `--sitting 5c` and `--sitting 5d` alone;
/// the attach of an ordinary start; the guard; the watcher, handed the session's `lock`; and the
/// ticker. Each but the permit makes no call and puts nothing in place outside a run with the pad,
/// and the permit is granted only in one. The start's line is on the disk before the watcher is
/// started, since the watcher appends its own lines straight to the file and would otherwise race
/// the log's thread to it.
pub fn start(session: &Path, lock: &File) {
    if crate::run::pad() {
        cursor::grant(Permit::Session);
    }
    log::flush();
    let attached = mode::attach_at_start();
    log::put("event", fields! {"name" => "attached_at_start", "result" => attached});
    crate::guard::install();
    crate::watcher::start(session, &session.join("pad.jsonl"), lock);
    mode::start_ticker();
}
