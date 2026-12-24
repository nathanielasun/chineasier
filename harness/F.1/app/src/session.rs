//! `f1-harness --hold-the-pointer`: the owner's session. It takes the lock, writes the build
//! into the session's folder, opens the log, attaches the cursor as an ordinary start of the
//! program does, starts the watcher, and shows the window with the native view above the page.
//! The page leads the owner through the parts and asks the application, through the commands
//! below, for what only it can do; write mode itself is turned on by the key `T` alone.
//!
//! A rehearsal (`rehearsal.rs`) runs this same session, and each place where a session would
//! call on the system reads what the process is (`run.rs`) and says, beside its guard, what a
//! rehearsal does there instead.

use std::io::Write as _;
use std::path::{Path, PathBuf};
use std::sync::{Mutex, OnceLock};
use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::time::Duration;

use objc2::rc::Retained;
use objc2_app_kit::{NSWindow, NSWorkspace};
use objc2_foundation::MainThreadMarker;
use serde::Deserialize;
use serde_json::{Map, Value, json};
use tauri::ipc::Channel;
use tauri::{LogicalPosition, LogicalSize, Manager as _, RunEvent, WebviewUrl, WebviewWindowBuilder, WindowEvent};

use crate::clock::{now_ms, wall_ms};
use crate::cursor::{self, Permit};
use crate::places::{Choosing, Layout, Place};
use crate::{aside, core, fields, keys, log, mode, paths, run, stream, view};

const WINDOW: &str = "f1";
/// The window's size at the start, and the least window of file 07 (`window_min`).
const NORMAL: (f64, f64) = (1100.0, 720.0);
const LEAST: (f64, f64) = (960.0, 600.0);

static SESSION: OnceLock<PathBuf> = OnceLock::new();
/// The parts given by `--parts`, as given; none in a whole session (W2 of the build's fifth round).
static PARTS: OnceLock<Option<Vec<i64>>> = OnceLock::new();
static APP: OnceLock<tauri::AppHandle> = OnceLock::new();
static READINGS: AtomicU64 = AtomicU64::new(0);
/// In a rehearsal, whether the window would be at full screen: the screen itself never changes.
static REHEARSED_FULL: AtomicBool = AtomicBool::new(false);
/// The size, and its kind's name, that `set_window` asked for while the window was at full screen:
/// it is set once the window has left full screen (W7 of the build's fifth round).
static PENDING_SIZE: Mutex<Option<((f64, f64), String)>> = Mutex::new(None);

fn session_dir() -> PathBuf {
    SESSION.get().cloned().unwrap_or_else(|| paths::session(paths_default()))
}

fn paths_default() -> &'static str {
    crate::start::DEFAULT_SESSION
}

fn window() -> Option<tauri::WebviewWindow> {
    APP.get().and_then(|app| app.get_webview_window(WINDOW))
}

/// The size a rehearsal sets for a kind of window: `normal` is the fitted size of its window that
/// stands aside (`aside.rs`; SESSION.md, "The fitted size"), and `least` the size asked.
fn rehearsal_size(kind: &str, size: (f64, f64)) -> (f64, f64) {
    if kind == "normal" { aside::fitted().unwrap_or(NORMAL) } else { size }
}

/// Sends the window to full screen or back. A rehearsal asks for no full screen (`run.rs`): the
/// page's request and the key `F` change a made-up state alone, so that part 16 goes in and out
/// as the owner's does, and nothing changes on the screen; it writes the line that the system's
/// notice writes in a session, and what follows an exit follows at once.
fn full_screen(window: &tauri::WebviewWindow, on: bool) -> tauri::Result<()> {
    if run::rehearsal() {
        if REHEARSED_FULL.swap(on, Ordering::SeqCst) != on {
            log::put("event", fields! {"name" => "window_full_screen", "on" => i32::from(on), "played" => 1});
            if on {
                stream::send(json!({"type": "window_set", "kind": "full"}));
            } else {
                left_full_screen();
            }
        }
        return Ok(());
    }
    window.set_fullscreen(on)
}

/// What follows every exit of the window from full screen, once the window library has done its
/// own (W7 of the build's fifth round). The size that `set_window` asked for meanwhile is set
/// now: set while the exit ran, it was undone when the system put back the frame from before the
/// entry, and parts 12 to 15 of the first sitting ran in the least window. And the web view is
/// given the keyboard again: tao's exit (`restore_state_from_fullscreen`, through
/// `set_style_mask`) makes its own view the first responder, a view that wry's web view had
/// replaced, so that the page heard no key after any exit. The call is wry's `focus`, through
/// Tauri's `Webview::set_focus`: `makeFirstResponder` with the web view. A rehearsal takes no
/// keyboard (`run.rs`) and writes that it did not. Main thread.
fn left_full_screen() {
    let Some(window) = window() else {
        return;
    };
    let pending = PENDING_SIZE.lock().ok().and_then(|mut pending| pending.take());
    if let Some(((width, height), kind)) = pending {
        // A rehearsal's window stands aside: the size is set with the place that keeps the corner,
        // in one change of the frame, and `normal` is the fitted size (`aside.rs`). A window that
        // cannot be kept aside is refused there, and the rehearsal ends.
        let result = if run::rehearsal() {
            aside::set_size(&window, rehearsal_size(&kind, (width, height)));
            Ok(())
        } else {
            window.set_size(LogicalSize::new(width, height))
        };
        log::put("diag", fields! {"name" => "window_size_set", "window" => kind.clone(), "after" => "full_screen_left", "ok" => i32::from(result.is_ok())});
        stream::send(json!({"type": "window_set", "kind": kind}));
    }
    if run::rehearsal() {
        log::put("diag", fields! {"name" => "keyboard_not_given", "why" => "a rehearsal"});
        return;
    }
    let webview: &tauri::Webview = window.as_ref();
    let given = webview.set_focus();
    let responder = core::view().map_or_else(|| "none".to_string(), |pad| view::first_responder(&pad));
    log::put(
        "diag",
        fields! {"name" => "keyboard_given", "ok" => i32::from(given.is_ok()), "first_responder" => responder},
    );
}

/// Whether the window is at full screen; in a rehearsal, whether it would be.
fn is_full(window: &tauri::WebviewWindow) -> bool {
    if run::rehearsal() {
        return REHEARSED_FULL.load(Ordering::SeqCst);
    }
    window.is_fullscreen().unwrap_or(false)
}

/// The parts, and the runs of a part, that a former start of this session finished: `"18"` for
/// a part, from its `done` line; `"18/ring"` for a run of part 18, from the `planned_kill`
/// event that its kill wrote, so that a run counts as done only once its kill was made (R11 of
/// the build's repair).
fn parts_done(log_path: &Path) -> Vec<String> {
    let Ok(text) = std::fs::read_to_string(log_path) else {
        return Vec::new();
    };
    let kind = |line: &Value, name: &str| line.get("kind").and_then(Value::as_str) == Some(name);
    let mut done: Vec<String> = text
        .lines()
        .filter_map(|line| serde_json::from_str::<Value>(line).ok())
        .filter_map(|line| {
            let part = line.get("part").and_then(Value::as_i64)?;
            if kind(&line, "done") {
                // A run is never done by a line of the page's.
                return line.get("run").is_none().then(|| part.to_string());
            }
            let killed = kind(&line, "event") && line.get("name").and_then(Value::as_str) == Some("planned_kill");
            let run = line.get("tag").and_then(Value::as_str)?;
            (killed && part == 18).then(|| format!("{part}/{run}"))
        })
        .collect();
    done.sort_unstable();
    done.dedup();
    done
}

// ---------------------------------------------------------------------------------------
// The commands the page may call. None of them turns write mode on.

#[tauri::command]
fn hello(channel: Channel<Value>) -> Value {
    stream::open(channel);
    let dir = session_dir();
    json!({
        "session": dir.file_name().map(|n| n.to_string_lossy().into_owned()),
        "commit": paths::COMMIT,
        "dirty": paths::DIRTY,
        "done": parts_done(&dir.join("log.jsonl")),
        "watcher": mode::WATCHER_OK.load(Ordering::SeqCst),
        "device_mm": core::with(|core| core.device_mm),
        "trial_ms": crate::durations::now().trial_ms,
        "idle_ms": crate::durations::now().idle_ms,
        // Every wait of the page is the table's (`durations.rs`).
        "durations": crate::durations::now(),
        "rehearsal": run::rehearsal(),
        // The parts this start sits, after the trial: the page runs these alone, in the session's
        // order, and ends; null in a whole session.
        "parts": PARTS.get().cloned().flatten(),
    })
}

#[tauri::command]
fn way_out_shown() {
    mode::WAY_OUT_SHOWN.store(true, Ordering::SeqCst);
}

#[tauri::command]
fn leave_write_mode(cause: String) {
    mode::leave(&cause, true);
}

#[tauri::command]
fn set_part(part: i64, tag: String) {
    // A kill of part 18 that still waits is disarmed as soon as the page is in another part.
    if part != 18 {
        crate::watcher::disarm("part_ended");
    }
    log::set_part(part, &tag);
}

#[tauri::command]
fn put(kind: String, fields: Map<String, Value>) -> Result<(), String> {
    // `light` (W6) and `question` (W7) of the build's fifth round: what the page painted and asked;
    // `brush_set`, `brush_clear` and `brush_kept` of round seven (N5): the owner's keys in part 19.
    const FROM_PAGE: [&str; 12] = [
        "layout", "mark", "ask", "clock", "diag", "done", "note", "light", "question", "brush_set", "brush_clear", "brush_kept",
    ];
    if !FROM_PAGE.contains(&kind.as_str()) {
        return Err(format!("the page may not write a line of the kind {kind}"));
    }
    log::put(&kind, fields);
    Ok(())
}

#[tauri::command]
fn answer(name: String, value: i64) -> Result<(), String> {
    let path = session_dir().join("answers.json");
    let mut answers: Map<String, Value> = std::fs::read_to_string(&path)
        .ok()
        .and_then(|text| serde_json::from_str(&text).ok())
        .unwrap_or_default();
    answers.insert(name.clone(), Value::from(value));
    let text = serde_json::to_string_pretty(&Value::Object(answers)).map_err(|e| e.to_string())?;
    std::fs::write(&path, text + "\n").map_err(|e| e.to_string())?;
    log::put("diag", fields! {"name" => "answer", "answer" => name, "value" => value});
    Ok(())
}

#[tauri::command]
fn now() -> f64 {
    now_ms()
}

#[tauri::command]
fn gestures(on: bool) {
    core::with(|core| core.gestures = on);
}

#[tauri::command]
fn ask_touch(tag: String) {
    core::with(|core| core.asked = Some(core::Asked { tag }));
}

/// Closes a touch asked for that no touch answered; false where one already had. The ask is
/// logged with the stroke -1 where the owner pressed Return because nothing arrived, and not
/// at all where the owner passed the wait (`passed`), since no touch was missed then.
#[tauri::command]
fn ask_close(tag: String, passed: bool) -> bool {
    let open = core::with(|core| core.asked.take_if(|asked| asked.tag == tag));
    if open.is_some() && !passed {
        log::put("ask", fields! {"tag" => tag, "stroke" => -1});
    }
    open.is_some()
}

#[derive(Deserialize)]
struct PlaceIn {
    name: String,
    x0: f64,
    y0: f64,
    x1: f64,
    y1: f64,
}

#[derive(Deserialize)]
struct TilesIn {
    cols: u32,
    rows: u32,
    side_x: f64,
    side_y: f64,
}

#[derive(Deserialize)]
struct LayoutIn {
    places: Option<Vec<PlaceIn>>,
    tiles: Option<TilesIn>,
}

#[tauri::command]
fn choose(layout: LayoutIn, target: String) -> Result<(), String> {
    let layout = match (layout.places, layout.tiles) {
        (Some(places), None) => Layout::Places(
            places.into_iter().map(|p| Place { name: p.name, x0: p.x0, y0: p.y0, x1: p.x1, y1: p.y1 }).collect(),
        ),
        (None, Some(t)) => Layout::Tiles { cols: t.cols, rows: t.rows, side_x: t.side_x, side_y: t.side_y },
        _ => return Err("a layout has places or tiles, not both".into()),
    };
    let early_ms = crate::durations::now().early_touch_ms;
    core::with(|core| core.choosing = Some(Choosing::new(layout, target).with_early_ms(early_ms)));
    Ok(())
}

#[tauri::command]
fn shown() {
    let rx = now_ms();
    let early = core::with(|core| {
        let pen = core.pen.current();
        core.choosing.as_mut().and_then(|choosing| {
            choosing.shown_while(rx, pen);
            choosing.take_early()
        })
    });
    // A finger already down at the report is too soon (X6 of the build's fifth round).
    if let Some(stroke) = early {
        crate::capture::too_soon(rx, rx, stroke);
    }
}

#[tauri::command]
fn choose_end() {
    core::with(|core| core.choosing = None);
}

#[derive(Deserialize)]
struct InkIn {
    stroke: u64,
    t: f64,
    rx: f64,
    frame: f64,
}

#[tauri::command]
fn ink(points: Vec<InkIn>) {
    for point in points {
        log::put("ink", fields! {"t" => point.t, "rx" => point.rx, "frame" => point.frame, "stroke" => point.stroke});
    }
}

/// Part 19 (round eight, R2): the force taken as full that the page set, at the part's beginning
/// and at each press of the key F. The points that come after are given it (`force.rs`).
#[tauri::command]
fn brush_full(full: f64) {
    crate::force::set_full(full);
}

/// Part 19 (round eight, R2): the page's redraw at a press of the key F, one `brush_redrawn` line
/// for each point it worked out again, with the press's number `redraw` and the new `full`. Each
/// point carries its own `t` and what the page drew (`stroke`, `x`, `y`, `force`, `g`, `g_full`);
/// the line's `rx` is when it is received here. A field the page did not give is left out of the
/// line, so that the reckoning counts it as it counts any missing width.
#[tauri::command]
fn brush_redrawn(redraw: u64, full: f64, points: Vec<Map<String, Value>>) {
    for point in points {
        let mut line = fields! {"redraw" => redraw, "full" => full};
        for name in ["t", "stroke", "x", "y", "force", "g", "g_full"] {
            if let Some(value) = point.get(name) {
                line.insert(name.to_string(), value.clone());
            }
        }
        log::put("brush_redrawn", line);
    }
}

#[tauri::command]
fn capture_keys(what: String, layout: String) {
    keys::capture(&what, &layout);
}

/// The documented device's size in mm, once a touch has said it.
#[tauri::command]
fn device() -> Option<(f64, f64)> {
    core::with(|core| core.device_mm)
}

#[tauri::command]
fn heard(code: String, down: bool, t: f64) {
    keys::heard(&code, down, t);
}

#[tauri::command]
fn arm(keys: Vec<String>) {
    keys::arm(&keys);
}

#[tauri::command]
fn readings(every: u64, total: u64) {
    let generation = READINGS.fetch_add(1, Ordering::SeqCst) + 1;
    let _ = std::thread::Builder::new().name("f1-readings".into()).spawn(move || {
        let start = now_ms();
        while READINGS.load(Ordering::SeqCst) == generation {
            if let Some((x, y)) = mode::pointer() {
                log::put("pointer", fields! {"x" => x, "y" => y, "held" => i32::from(mode::ON.load(Ordering::SeqCst))});
            }
            if total > 0 && now_ms() - start >= total as f64 {
                break;
            }
            std::thread::sleep(Duration::from_millis(every.max(50)));
        }
    });
}

#[tauri::command]
fn readings_stop() {
    READINGS.fetch_add(1, Ordering::SeqCst);
}

#[tauri::command]
fn alert() {
    // A rehearsal sounds nothing on the machine the owner works on; the line says so.
    if run::rehearsal() {
        log::put("diag", fields! {"name" => "alert_not_sounded", "why" => "a rehearsal"});
        return;
    }
    objc2_app_kit::NSBeep();
    log::put("diag", fields! {"name" => "alert_sounded_by_the_page"});
}

/// The window set to a kind: `least` and `normal` a size, `full` full screen. Where the window is
/// at full screen, a size is asked to leave it and is set once it has (`left_full_screen`, W7 of
/// the build's fifth round). The page is sent `window_set` when the window is as asked.
#[tauri::command]
fn set_window(kind: String) -> Result<(), String> {
    let window = window().ok_or("no window")?;
    let size = match kind.as_str() {
        "least" => Some(LEAST),
        "normal" => Some(NORMAL),
        "full" => None,
        _ => return Err(format!("no window of the kind {kind}")),
    };
    log::put("diag", fields! {"name" => "window", "window" => kind.clone()});
    let result = match size {
        // Entered: the system's notice tells the page, or at once where it is at full screen already.
        None if is_full(&window) => {
            stream::send(json!({"type": "window_set", "kind": kind}));
            Ok(())
        }
        None => full_screen(&window, true),
        Some(size) if is_full(&window) => {
            if let Ok(mut pending) = PENDING_SIZE.lock() {
                *pending = Some((size, kind.clone()));
            }
            full_screen(&window, false)
        }
        // A rehearsal's window stands aside: the size is set with the place that keeps the corner,
        // in one change of the frame, and `normal` is the fitted size (`aside.rs`). A window that
        // cannot be kept aside is refused there, and the rehearsal ends.
        Some(size) if run::rehearsal() => {
            aside::set_size(&window, rehearsal_size(&kind, size));
            stream::send(json!({"type": "window_set", "kind": kind}));
            Ok(())
        }
        Some(size) => window.set_size(LogicalSize::new(size.0, size.1)).map(|()| {
            stream::send(json!({"type": "window_set", "kind": kind}));
        }),
    };
    result.map_err(|e| e.to_string())
}

/// What the page is asking now, in its words, for the line of a sighting (W7 of the build's fifth
/// round; `keys.rs`).
#[tauri::command]
fn asking(text: String) {
    keys::set_asking(&text);
}

/// One reading of the pointer at a frame of the page, for two seconds after each change of part
/// 16 (W7 of the build's fifth round): with the middle of the native view and `per_frame` 1, under
/// the change's tag.
#[tauri::command]
fn frame_reading(tag: String) {
    mode::on_main(move || {
        let centre = MainThreadMarker::new().zip(core::view()).and_then(|(mtm, pad)| view::centre(&pad, mtm));
        let (Some((cx, cy)), Some((x, y))) = (centre, mode::pointer()) else {
            return;
        };
        log::put(
            "pointer",
            fields! {
                "tag" => tag, "x" => x, "y" => y, "cx" => cx, "cy" => cy,
                "held" => i32::from(mode::ON.load(Ordering::SeqCst)), "per_frame" => 1,
            },
        );
    });
}

#[tauri::command]
fn reader(on: bool) {
    crate::reader::switch(on);
}

#[tauri::command]
fn kill(tag: String) {
    crate::watcher::kill_planned(&tag);
}

/// The page waits for what a hand, the keyboard or the system would give. A rehearsal's player is
/// told (`rehearsal.rs`); in any other start nothing is done, and the owner's page sends none.
#[tauri::command]
fn asks(wait: String, detail: Value) {
    crate::rehearsal::asked(wait, detail);
}

/// What Command-Q does: the application ends through its own end (`RunEvent::Exit` in `run`).
pub fn close() {
    if let Some(app) = APP.get() {
        app.exit(0);
    }
}

/// The owner answered that the trial's pointer did not come back.
#[tauri::command]
fn trial_not_back() {
    mode::trial_not_back();
}

/// The owner passed the trial's wait for the pad: the trial was not made.
#[tauri::command]
fn trial_passed() {
    mode::trial_passed();
}

/// The page leaves a run of part 18 whose kill still waits.
#[tauri::command]
fn kill_disarm(cause: String) {
    crate::watcher::disarm(&cause);
}

// ---------------------------------------------------------------------------------------
// The keys that act on the window and the machine, while a part has armed them.

fn reading_at_centre(tag: String) {
    std::thread::spawn(move || {
        std::thread::sleep(Duration::from_secs_f64(crate::durations::now().settle_ms / 1000.0));
        mode::on_main(move || {
            let centre = MainThreadMarker::new().zip(core::view()).and_then(|(mtm, pad)| view::centre(&pad, mtm));
            let (Some((cx, cy)), Some((x, y))) = (centre, mode::pointer()) else {
                return;
            };
            log::put(
                "pointer",
                fields! {"tag" => tag.clone(), "x" => x, "y" => y, "cx" => cx, "cy" => cy, "held" => i32::from(mode::ON.load(Ordering::SeqCst))},
            );
            stream::send(json!({"type": "settled", "kind": tag}));
        });
    });
}

/// One armed key: `M` moves the window, `R` changes its size, `F` sends it to full screen and
/// back, `S` puts the machine to sleep. In a rehearsal, M and R are [`rehearsal_key`]'s. Main
/// thread.
pub fn armed_key(name: &str) {
    let Some(window) = window() else {
        return;
    };
    let (part, _) = log::part();
    // A rehearsal's window stands aside (`aside.rs`): its move is played, and its size is set with
    // the place that keeps the corner ([`rehearsal_key`]). F and S are the same in both.
    if run::rehearsal() && matches!(name, "M" | "R") {
        rehearsal_key(&window, part, name);
        return;
    }
    let kind = match name {
        "M" => {
            let scale = window.scale_factor().unwrap_or(1.0);
            let at = window.outer_position().map(|p| p.to_logical::<f64>(scale)).unwrap_or(LogicalPosition::new(100.0, 100.0));
            let step = if (at.x as i64 / 10) % 2 == 0 { 130.0 } else { -130.0 };
            let _ = window.set_position(LogicalPosition::new(at.x + step, at.y + step * 0.6));
            "move"
        }
        "R" => {
            let scale = window.scale_factor().unwrap_or(1.0);
            let size = window.inner_size().map(|s| s.to_logical::<f64>(scale)).unwrap_or(LogicalSize::new(NORMAL.0, NORMAL.1));
            let next = if size.width > 1050.0 { (1000.0, 640.0) } else { NORMAL };
            let _ = window.set_size(LogicalSize::new(next.0, next.1));
            "resize"
        }
        "F" => {
            let full = is_full(&window);
            let _ = full_screen(&window, !full);
            if full { "full_out" } else { "full_in" }
        }
        "S" => {
            log::put("event", fields! {"name" => "sleep_asked"});
            log::flush();
            // A rehearsal changes no power (`run.rs`), but that its activity holds off the
            // machine's idle sleep (`aside::stay_awake`): `pmset` is not run, and the notices of
            // sleep and waking that the machine would give are played (`rehearsal.rs`).
            if run::rehearsal() {
                log::put("diag", fields! {"name" => "pmset_not_run", "why" => "a rehearsal"});
            } else {
                let started = std::process::Command::new("/usr/bin/pmset").arg("sleepnow").spawn();
                if let Err(error) = started {
                    log::put("event", fields! {"name" => "sleep_failed", "error" => error.to_string()});
                }
            }
            stream::send(json!({"type": "sleep_asked"}));
            return;
        }
        _ => return,
    };
    log::set_part(part, kind);
    log::put("event", fields! {"name" => "window_changed", "change" => kind});
    stream::send(json!({"type": "window", "kind": kind}));
    reading_at_centre(kind.to_string());
}

/// The keys M and R in a rehearsal, whose window stands aside (SESSION.md, "The harness's own
/// changes of the window keep the corner"). Main thread.
///
/// - **M is played.** No window is moved, and no `window_aside` line is written: the tag is set to
///   `move`, the `window_changed` line is written with `played` 1, and then what the window's
///   `Moved` notice calls is called (`mode::repark`), so that the pointer is parked again, with its
///   `reparked` line, where the pad is held, after that line and under that tag.
/// - **R** sets 1,000 by 640 where the inner width is over 1,050, and the fitted size otherwise: the
///   tag is set to `resize` and the `window_changed` line written first, and then the size is set
///   with the place that keeps the corner (`aside::set_size`), so that the `reparked` lines of the
///   change, which the window's notices call, stand after that line, under that tag.
///
/// Then, as for every armed key, the message `window`, the settling and the `pointer` line.
fn rehearsal_key(window: &tauri::WebviewWindow, part: i64, name: &str) {
    let kind = if name == "M" { "move" } else { "resize" };
    if name == "M" {
        log::set_part(part, kind);
        log::put("event", fields! {"name" => "window_changed", "change" => kind, "played" => 1});
        mode::repark("moved");
    } else {
        let fitted = aside::fitted().unwrap_or(NORMAL);
        let scale = window.scale_factor().unwrap_or(1.0);
        let size = window.inner_size().map(|s| s.to_logical::<f64>(scale)).unwrap_or(LogicalSize::new(fitted.0, fitted.1));
        let next = if size.width > 1050.0 { (1000.0, 640.0) } else { fitted };
        log::set_part(part, kind);
        log::put("event", fields! {"name" => "window_changed", "change" => kind});
        aside::set_size(window, next);
    }
    stream::send(json!({"type": "window", "kind": kind}));
    reading_at_centre(kind.to_string());
}

// ---------------------------------------------------------------------------------------

/// What the session does when the machine is about to sleep: write mode ends first. The line has
/// the wall clock, which goes on in sleep where `rx` stops (W8 of the build's fifth round).
pub fn will_sleep() {
    mode::leave("sleep", false);
    log::put("event", fields! {"name" => "will_sleep", "wall_ms" => wall_ms()});
    log::flush();
}

/// What the session does when the machine has woken, with the wall clock (W8).
pub fn did_wake() {
    log::put("event", fields! {"name" => "did_wake", "wall_ms" => wall_ms()});
    stream::send(json!({"type": "woke"}));
}

/// What the session does when its window gains or loses the focus (the keyboard): a line, whether
/// or not the pad is held (W7 of the build's fifth round), and losing it ends write mode.
pub fn focus(on: bool) {
    log::put("event", fields! {"name" => "window_key", "on" => i32::from(on)});
    if !on {
        mode::leave("focus", false);
    }
    stream::send(json!({"type": "focus", "on": on}));
}

fn observe_sleep() -> Vec<Retained<objc2::runtime::ProtocolObject<dyn objc2::runtime::NSObjectProtocol>>> {
    let centre = NSWorkspace::sharedWorkspace().notificationCenter();
    let will = block2::RcBlock::new(|_: std::ptr::NonNull<objc2_foundation::NSNotification>| will_sleep());
    let woke = block2::RcBlock::new(|_: std::ptr::NonNull<objc2_foundation::NSNotification>| did_wake());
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
/// coming in front and going behind: each writes a line whether or not the pad is held (W7 of the
/// build's fifth round), and an exit is followed by `left_full_screen`. That is done after the
/// notice has gone to every observer, tao's delegate among them, by a turn of the event loop: a
/// task sent from another thread runs only once the event in hand is over. Not in a rehearsal,
/// whose window never changes on the screen and whose application is never in front.
fn observe_window(window: &NSWindow) -> Vec<Retained<objc2::runtime::ProtocolObject<dyn objc2::runtime::NSObjectProtocol>>> {
    use std::ptr::NonNull;

    use objc2_foundation::{NSNotification, NSNotificationCenter};
    let centre = NSNotificationCenter::defaultCenter();
    let entered = block2::RcBlock::new(|_: NonNull<NSNotification>| {
        log::put("event", fields! {"name" => "window_full_screen", "on" => 1});
        stream::send(json!({"type": "window_set", "kind": "full"}));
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

fn setup(app: &mut tauri::App) -> Result<(), Box<dyn std::error::Error>> {
    let _ = APP.set(app.handle().clone());
    mode::set_app(app.handle().clone());
    let rehearsal = run::rehearsal();
    // A rehearsal's application is never the active one, as in the self-check: an accessory, with
    // no icon in the Dock, and not activated at its launch (both in `run` below, before the launch:
    // set here, after it, the policy left the application a moment of the ordinary one, with its
    // icon in the Dock, at each start).
    let builder = WebviewWindowBuilder::new(app, WINDOW, WebviewUrl::App("index.html".into())).title("f1-harness");
    // A rehearsal's window stands aside (`aside.rs`; SESSION.md, "A rehearsal's window stands
    // aside"): built with the fitted size at the place of the corner rule, with no title bar,
    // unresizable, with no shadow, hidden, not focused and not focusable, so that it never takes the
    // keyboard, and never centred; and the page's own part of a rehearsal runs before the page's
    // scripts. It is placed at the end of the setup. Where the screens cannot be read, it is refused
    // before it is made, and the rehearsal ends. A session's window is as it was.
    let builder = if rehearsal {
        let Some(frame) = aside::asked(NORMAL) else {
            return Ok(());
        };
        builder
            .inner_size(frame.width, frame.height)
            .position(frame.left, frame.top)
            .decorations(false)
            .resizable(false)
            .shadow(false)
            .visible(false)
            .focused(false)
            .focusable(false)
            .initialization_script(aside::PAGE)
    } else {
        builder.inner_size(NORMAL.0, NORMAL.1).min_inner_size(LEAST.0, LEAST.1).center()
    };
    let window = builder.build()?;
    let mtm = MainThreadMarker::new().ok_or("setup is not on the main thread")?;
    let pointer = window.ns_window()?;
    // SAFETY: tao gives the NSWindow of the window it made, alive while the window is.
    let ns_window: &NSWindow = unsafe { &*pointer.cast::<NSWindow>() };
    let pad = view::install(ns_window, mtm)?;
    let described = view::describe(&pad);
    core::with(|core| core.view = Some(pad));
    log::put("diag", fields! {"name" => "native_view", "lines" => described});
    // No native key monitor is installed in a rehearsal (`run.rs`): no key of the owner's is
    // read, and the player plays its keys into the function the monitor calls (`keys.rs`).
    let monitor = if rehearsal { None } else { keys::install() };
    log::put(
        "diag",
        fields! {"name" => "key_monitor", "installed" => i32::from(monitor.is_some()), "rehearsal" => i32::from(rehearsal)},
    );
    // Nor is the system's sleep observed: a rehearsal's notices of sleep and waking are played.
    // Nor the window's full screen and the application's coming in front (`observe_window`).
    let mut observers = if rehearsal { Vec::new() } else { observe_sleep() };
    if !rehearsal {
        observers.extend(observe_window(ns_window));
    }
    // Kept for the life of the process.
    std::mem::forget(monitor);
    std::mem::forget(observers);
    // A rehearsal's window is placed aside last (`aside::place`): made transparent, ordered in
    // without being made key, and shown only where its frame, read back, shows no more than the
    // corner. It must be ordered in: WebKit slows the timers and frames of a page whose window is
    // not shown, and a rehearsal tried with the window hidden overran part 6. A window that floats
    // with its corner on the screen is never wholly covered, which a titled window at the centre
    // was whenever the owner worked in front of it.
    if rehearsal {
        aside::place(&window);
    }
    Ok(())
}

/// Runs a session, of every part or of the parts named (`--parts`). Never returns.
pub fn run(name: &str, parts: Option<Vec<i64>>, context: tauri::Context<tauri::Wry>) -> ! {
    let rehearsal = run::rehearsal();
    // A rehearsal holds no permit: its switch stands before a made-up cursor, and the function
    // on the cursor ends a rehearsal before any call whatever the permit (`cursor.rs`).
    if !rehearsal {
        cursor::grant(Permit::Session);
    }
    let lock = match paths::take_lock() {
        Ok(Some(lock)) => lock,
        Ok(None) => {
            eprintln!(
                "f1-harness: another session of the harness is running, from this copy of the repository or another (lock: held ({})); nothing is started",
                paths::lock_named()
            );
            std::process::exit(paths::LOCK_HELD_STATUS);
        }
        Err(error) => {
            eprintln!("f1-harness: the lock {} could not be taken ({error}); nothing is started", paths::lock_named());
            std::process::exit(paths::LOCK_HELD_STATUS);
        }
    };
    let dir = paths::session(name);
    if let Err(error) = std::fs::create_dir_all(&dir) {
        eprintln!("f1-harness: the session's folder {} could not be made ({error})", dir.display());
        std::process::exit(1);
    }
    let _ = SESSION.set(dir.clone());
    // A folder holds one kind of session: a rehearsal is never started in the owner's folder, nor
    // the owner's session in a rehearsal's, so that no made-up line joins a real session and
    // `build.json` never turns one kind into the other.
    let held_kind = std::fs::read_to_string(dir.join("build.json"))
        .ok()
        .and_then(|text| serde_json::from_str::<Value>(&text).ok())
        .map(|build| build.get("rehearsal").and_then(Value::as_bool) == Some(true));
    if let Some(held_rehearsal) = held_kind
        && held_rehearsal != rehearsal
    {
        eprintln!(
            "f1-harness: refused: the folder {} holds {}; give another name with --session",
            dir.display(),
            if held_rehearsal { "a rehearsal" } else { "the owner's session" }
        );
        std::process::exit(2);
    }
    let mut build = json!({"commit": paths::COMMIT, "dirty": paths::DIRTY});
    if rehearsal {
        build["rehearsal"] = Value::from(true);
    }
    // A session of chosen parts names them, as given; a whole session lacks the field.
    if let Some(parts) = &parts {
        build["parts"] = json!(parts);
    }
    let _ = PARTS.set(parts);
    if let Err(error) = std::fs::write(dir.join("build.json"), format!("{build}\n")) {
        eprintln!("f1-harness: build.json could not be written ({error})");
        std::process::exit(1);
    }
    let log_path = dir.join("log.jsonl");
    crate::watcher::ask_questions(&dir, &log_path);
    if let Err(error) = log::open(&log_path) {
        eprintln!("f1-harness: the log {} could not be opened ({error})", log_path.display());
        std::process::exit(1);
    }
    log::set_part(0, "");
    // The first line of this start (SESSION.md, "The starts"): the reckoning begins a start at
    // it. It is the first line handed to the log's thread, and it is on the disk before the
    // watcher is started below, since the watcher appends its own lines straight to the file
    // and would otherwise race the log's thread to it.
    log::put(
        "diag",
        fields! {
            "name" => "start", "pid" => std::process::id(), "commit" => paths::COMMIT, "dirty" => paths::DIRTY,
            "rehearsal" => i32::from(rehearsal), "wall_ms" => wall_ms(),
        },
    );
    log::flush();
    // An ordinary start attaches the cursor, which does nothing where it was never detached,
    // and does not show it (the brief, "At an ordinary start").
    let attached = mode::attach_at_start();
    log::put("event", fields! {"name" => "attached_at_start", "result" => attached});
    crate::guard::install();
    crate::watcher::start(&dir, &log_path, &lock);
    // The lock is held until the process ends; the watcher holds it too while it watches.
    std::mem::forget(lock);
    mode::start_ticker();
    let _ = std::thread::Builder::new().name("f1-keys".into()).spawn(|| {
        loop {
            std::thread::sleep(Duration::from_secs_f64(crate::durations::now().pair_every_ms / 1000.0));
            keys::flush();
        }
    });

    let builder = tauri::Builder::default();
    // A rehearsal's application has no menu, not even the default one, so that where a click on
    // its window's corner makes it the active application, Command-Q and its like have nothing to
    // act on (SESSION.md, "A rehearsal's window stands aside"). A session keeps the default.
    let builder = if rehearsal { builder.enable_macos_default_menu(false) } else { builder };
    let built = builder
        .activate_ignoring_other_apps(!rehearsal)
        .invoke_handler(tauri::generate_handler![
            hello, way_out_shown, leave_write_mode, set_part, put, answer, now, gestures, ask_touch,
            ask_close, choose, shown, choose_end, ink, capture_keys, heard, arm, readings,
            readings_stop, alert, set_window, reader, kill, kill_disarm, trial_not_back, trial_passed, device,
            asks, asking, frame_reading, brush_full, brush_redrawn
        ])
        .on_window_event(|window, event| {
            match event {
                // A rehearsal's window never takes the keyboard and so never gains or loses focus
                // by the system's doing; should a notice come all the same, it is not taken, since
                // a rehearsal's notices of focus are played (`rehearsal.rs`).
                WindowEvent::Focused(_) if run::rehearsal() => {
                    log::put("diag", fields! {"name" => "native_focus_not_taken", "why" => "a rehearsal"});
                }
                WindowEvent::Focused(on) => focus(*on),
                WindowEvent::Moved(_) => mode::repark("moved"),
                WindowEvent::Resized(_) => mode::repark("resized"),
                WindowEvent::CloseRequested { .. } => mode::leave("closed", true),
                _ => {}
            }
            // A rehearsal's window that stands aside is looked at besides, after a move, a change
            // of size or of scale, in case something else than the harness made it (`aside.rs`).
            if run::rehearsal() {
                aside::window_event(window, event);
            }
        })
        .setup(setup)
        .build(context);
    match built {
        Ok(mut app) => {
            // A rehearsal's application is an accessory from its launch: no icon in the Dock at
            // any moment (tao applies the policy as the application finishes launching, and the
            // ordinary one where none was set before). And it holds an activity of the process for
            // its length, so that the system does not slow an application that is not in front
            // (`aside::stay_awake`); kept until the process ends, since `run` does not return.
            let _awake = if rehearsal {
                app.set_activation_policy(tauri::ActivationPolicy::Accessory);
                Some(aside::stay_awake())
            } else {
                None
            };
            app.run(|_, event| {
                if let RunEvent::Exit = event {
                    mode::leave("exit", true);
                    crate::reader::switch(false);
                    crate::rehearsal::at_exit();
                    log::put("diag", fields! {"name" => "exit"});
                    crate::watcher::bye();
                    log::flush();
                    // The last line of standard output: the session folder's full path, alone (N10 of
                    // round seven), so that whoever started the harness can copy the folder out.
                    let mut out = std::io::stdout().lock();
                    let _ = writeln!(out, "{}", paths::as_built(&session_dir()).display());
                    let _ = out.flush();
                }
            });
        }
        Err(error) => {
            eprintln!("f1-harness: the application could not be built ({error})");
            crate::watcher::bye();
            std::process::exit(1);
        }
    }
    std::process::exit(0);
}
