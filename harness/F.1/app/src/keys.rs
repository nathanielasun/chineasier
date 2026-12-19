//! The keyboard, read natively: one monitor of the application's own key events, in place for
//! a session only (never in a self-check). It sees every key before the web view does and
//! passes every one on, so that the page hears what it would hear without it.
//!
//! - Escape turns write mode off before anything else is done (the brief: "Escape always
//!   leaves write mode, and is read natively"), and attaches the cursor at every press.
//! - `T` turns it on, and no part uses `T` for anything else.
//! - `P` passes the wait on the screen (R2 of the build's repair), and no part uses `P` for
//!   anything else: it is sent to the page as the key `Pass`, and a kill of part 18 that still
//!   waits for its stroke is disarmed here at once, before the page hears of it.
//! - The keys that work the page are sent to it by name, read by their place on the keyboard,
//!   so that a part that changes the keyboard's layout does not change them.
//! - The keys that move the window and put the machine to sleep act only while a part has
//!   armed them.
//! - `V`, the sight key (W7 of the build's fifth round): while the pad is held in parts 6, 15
//!   and 16, it writes an `event` `pointer_sighted` with what the page was asking, and costs
//!   nothing. No part uses `V` for anything else.
//! - In part 9, each key and each tap of Shift is paired with what the page reports hearing
//!   (`heard`), and logged as a `keyhit` or a `tap` line.
//! - `E` and `F`, in part 19 alone (N5 of round seven, R2 of round eight): sent to the page by
//!   name, as the keys that work it are, to change the brush's ends and to step the force taken
//!   as full. In every other part each is what it was: `F` one of the keys a part may arm.

use std::ptr::NonNull;
use std::sync::Mutex;

use block2::RcBlock;
use objc2::rc::Retained;
use objc2::runtime::AnyObject;
use objc2_app_kit::{NSEvent, NSEventMask, NSEventType};
use serde_json::json;

use crate::clock::now_ms;
use crate::{fields, log, mode, stream};

/// The physical code that a web page gives for a key, by the macOS virtual key code: the
/// names of the UI Events KeyboardEvent code values.
#[must_use]
pub fn code_of(key_code: u16) -> &'static str {
    match key_code {
        0 => "KeyA", 1 => "KeyS", 2 => "KeyD", 3 => "KeyF", 4 => "KeyH", 5 => "KeyG", 6 => "KeyZ",
        7 => "KeyX", 8 => "KeyC", 9 => "KeyV", 10 => "IntlBackslash", 11 => "KeyB", 12 => "KeyQ",
        13 => "KeyW", 14 => "KeyE", 15 => "KeyR", 16 => "KeyY", 17 => "KeyT", 18 => "Digit1",
        19 => "Digit2", 20 => "Digit3", 21 => "Digit4", 22 => "Digit6", 23 => "Digit5",
        24 => "Equal", 25 => "Digit9", 26 => "Digit7", 27 => "Minus", 28 => "Digit8",
        29 => "Digit0", 30 => "BracketRight", 31 => "KeyO", 32 => "KeyU", 33 => "BracketLeft",
        34 => "KeyI", 35 => "KeyP", 36 => "Enter", 37 => "KeyL", 38 => "KeyJ", 39 => "Quote",
        40 => "KeyK", 41 => "Semicolon", 42 => "Backslash", 43 => "Comma", 44 => "Slash",
        45 => "KeyN", 46 => "KeyM", 47 => "Period", 48 => "Tab", 49 => "Space", 50 => "Backquote",
        51 => "Backspace", 53 => "Escape", 54 => "MetaRight", 55 => "MetaLeft", 56 => "ShiftLeft",
        57 => "CapsLock", 58 => "AltLeft", 59 => "ControlLeft", 60 => "ShiftRight",
        61 => "AltRight", 62 => "ControlRight", 117 => "Delete", 123 => "ArrowLeft",
        124 => "ArrowRight", 125 => "ArrowDown", 126 => "ArrowUp",
        _ => "Unidentified",
    }
}

const ESCAPE: u16 = 53;
const KEY_T: u16 = 17;
const KEY_P: u16 = 35;
const KEY_V: u16 = 9;
const KEY_E: u16 = 14;
const KEY_F: u16 = 3;
/// The parts in which the sight key is read while the pad is held.
const SIGHT_PARTS: [i64; 3] = [6, 15, 16];

/// The keys that work the page, by virtual key code, and the names the page is given.
fn page_key(key_code: u16) -> Option<&'static str> {
    Some(match key_code {
        36 | 76 => "Return",
        49 => "Space",
        16 => "Y",
        45 => "N",
        18 => "1",
        19 => "2",
        20 => "3",
        KEY_P => "Pass",
        _ => return None,
    })
}

/// The keys of part 19 that change the brush's ends (`E`) and step the force taken as full (`F`),
/// given to the page by name in that part alone, so that no other part's keys change (N5 and N9 of
/// round seven, R2 and R9 of round eight).
fn brush_key(key_code: u16) -> Option<&'static str> {
    if log::part().0 != crate::force::PART {
        return None;
    }
    match key_code {
        KEY_E => Some("E"),
        KEY_F => Some("F"),
        _ => None,
    }
}

/// The keys a part may arm, by virtual key code.
fn armable(key_code: u16) -> Option<&'static str> {
    Some(match key_code {
        46 => "M",
        15 => "R",
        3 => "F",
        1 => "S",
        _ => return None,
    })
}

#[derive(Debug, Clone)]
struct Pending {
    key: String,
    shift: bool,
    rx: f64,
    /// For a tap: when Shift went down and up, on the application's clock, and the event times.
    tap: Option<(f64, f64)>,
}

#[derive(Debug, Clone)]
struct Heard {
    code: String,
    down: bool,
    rx: f64,
    t: f64,
    used: bool,
}

#[derive(Default)]
struct Part9 {
    /// Taps of Shift are paired while `taps`, other keys while `keys`.
    taps: bool,
    keys: bool,
    layout: String,
    pending: Vec<Pending>,
    heard: Vec<Heard>,
    /// Shift keys down, with the event time and rx at which each went down.
    shift_down: Vec<(String, f64, f64)>,
}

static PART9: Mutex<Option<Part9>> = Mutex::new(None);
static ARMED: Mutex<Vec<String>> = Mutex::new(Vec::new());
/// What the page is asking now, in its words, for a sighting's line.
static ASKING: Mutex<String> = Mutex::new(String::new());

/// The page says what it is asking now (`asking`, a command of the page).
pub fn set_asking(text: &str) {
    if let Ok(mut asking) = ASKING.lock() {
        *asking = text.to_string();
    }
}

/// The sight key: while the pad is held in parts 6, 15 and 16, the owner says that the pointer
/// was seen. A line with what the page was asking, and the page told; it changes nothing else.
fn sighted() {
    let (part, _) = log::part();
    if !SIGHT_PARTS.contains(&part) || !mode::ON.load(std::sync::atomic::Ordering::SeqCst) {
        return;
    }
    let asking = ASKING.lock().map(|asking| asking.clone()).unwrap_or_default();
    log::put("event", fields! {"name" => "pointer_sighted", "asking" => asking});
    stream::send(json!({"type": "sighted"}));
}

fn is_modifier(code: &str) -> bool {
    ["Shift", "Control", "Alt", "Meta", "CapsLock", "Fn"].iter().any(|m| code.starts_with(m))
}

fn part9<T>(work: impl FnOnce(&mut Part9) -> T) -> T {
    let mut held = PART9.lock().unwrap_or_else(std::sync::PoisonError::into_inner);
    work(held.get_or_insert_with(Part9::default))
}

/// The page asks for the taps of Shift (`taps`) or the other keys (`keys`) of part 9 to be
/// paired and logged, under a layout's name; anything else stops both.
pub fn capture(what: &str, layout: &str) {
    part9(|p| {
        p.taps = what == "taps";
        p.keys = what == "keys";
        p.layout = layout.to_string();
        p.shift_down.clear();
    });
}

/// A part arms the keys that act on the window and the machine; an empty list disarms them.
pub fn arm(keys: &[String]) {
    if let Ok(mut armed) = ARMED.lock() {
        *armed = keys.to_vec();
    }
}

/// What the page heard: a key's physical code going down or up, at the page's own time.
pub fn heard(code: &str, down: bool, t: f64) {
    let rx = now_ms();
    log::put("pagekey", fields! {"code" => code, "down" => i32::from(down), "page_t" => t});
    part9(|p| {
        p.heard.retain(|h| rx - h.rx < 5_000.0);
        p.heard.push(Heard { code: code.to_string(), down, rx, t, used: false });
    });
}

/// Logs each key and tap whose wait for the page is over. Called often, from any thread.
pub fn flush() {
    let now = now_ms();
    let (hits, layout) = part9(|p| {
        let mut done = Vec::new();
        let mut index = 0;
        while index < p.pending.len() {
            let pending = &p.pending[index];
            // How long a key waits for the page to report it before it is logged as unheard.
            let end = pending.tap.map_or(pending.rx, |(_, up)| up) + crate::durations::now().pair_ms;
            if now < end {
                index += 1;
                continue;
            }
            let pending = p.pending.remove(index);
            let start = pending.tap.map_or(pending.rx, |(down, _)| down) - 100.0;
            let fits = |h: &Heard| !h.used && h.down && h.rx >= start && h.rx <= end;
            // A tap is paired with its own key alone. A key is paired with the same code first,
            // and else with the first key the page heard that is no modifier, so that a code
            // reported wrongly is found and a Shift held with the key is not taken for it.
            let found_down = if pending.tap.is_some() {
                p.heard.iter().position(|h| fits(h) && h.code == pending.key)
            } else {
                p.heard
                    .iter()
                    .position(|h| fits(h) && h.code == pending.key)
                    .or_else(|| p.heard.iter().position(|h| fits(h) && !is_modifier(&h.code)))
            };
            let mut code = String::new();
            let mut page_held = None;
            if let Some(i) = found_down {
                p.heard[i].used = true;
                code = p.heard[i].code.clone();
                let (down_t, down_rx) = (p.heard[i].t, p.heard[i].rx);
                if pending.tap.is_some()
                    && let Some(j) = p.heard.iter().position(|h| !h.used && !h.down && h.code == code && h.rx >= down_rx && h.rx <= end)
                {
                    p.heard[j].used = true;
                    page_held = Some(p.heard[j].t - down_t);
                }
            }
            done.push((pending, code, page_held));
        }
        (done, p.layout.clone())
    });
    for (pending, code, page_held) in hits {
        if let Some((down_rx, up_rx)) = pending.tap {
            let reported = page_held.is_some();
            log::put(
                "tap",
                fields! {
                    "key" => pending.key.clone(), "layout" => layout.clone(), "reported" => i32::from(reported),
                    "held_ms" => page_held.unwrap_or(up_rx - down_rx), "native_held_ms" => up_rx - down_rx,
                },
            );
            stream::send(json!({"type": "tap", "key": pending.key, "reported": reported}));
        } else {
            log::put(
                "keyhit",
                fields! {"key" => pending.key.clone(), "layout" => layout.clone(), "code" => code.clone(), "shift" => i32::from(pending.shift)},
            );
            stream::send(json!({"type": "keyhit", "key": pending.key, "code": code}));
        }
    }
}

/// What the monitor does with one event: it takes the event apart and gives it to
/// [`take_shift`] or [`take_key_down`]. Main thread.
fn handle(event: &NSEvent) {
    let kind = event.r#type();
    let rx = now_ms();
    if kind == NSEventType::FlagsChanged {
        let key_code = event.keyCode();
        if key_code == 56 || key_code == 60 {
            // The device-dependent bits of the flags: 0x2 for the left Shift, 0x4 for the right.
            let bit = if key_code == 56 { 0x2 } else { 0x4 };
            let down = event.modifierFlags().0 & bit != 0;
            take_shift(key_code, down, event.timestamp() * 1000.0, rx);
        }
        return;
    }
    if kind != NSEventType::KeyDown {
        return;
    }
    let shift = event.modifierFlags().0 & (1 << 17) != 0;
    take_key_down(event.keyCode(), event.isARepeat(), shift, event.timestamp() * 1000.0, rx);
}

/// What the monitor does with a Shift key going down or up (56 the left, 60 the right), once
/// the event is taken apart. Main thread.
pub fn take_shift(key_code: u16, down: bool, t: f64, rx: f64) {
    mode::touched();
    let key = code_of(key_code).to_string();
    part9(|p| {
        if !p.taps {
            return;
        }
        if down {
            p.shift_down.retain(|(k, _, _)| *k != key);
            p.shift_down.push((key, t, rx));
        } else if let Some(i) = p.shift_down.iter().position(|(k, _, _)| *k == key) {
            let (key, _, down_rx) = p.shift_down.remove(i);
            p.pending.push(Pending { key, shift: true, rx: down_rx, tap: Some((down_rx, rx)) });
        }
    });
}

/// What the monitor does with a key going down, once the event is taken apart: its virtual
/// code, whether it repeats, whether Shift is held, its time and when it was received. Main
/// thread.
pub fn take_key_down(key_code: u16, repeat: bool, shift: bool, t: f64, rx: f64) {
    // Escape turns the switch off before anything else is done, and attaches the cursor every
    // time it is pressed, whatever the switch holds (`mode::escape`).
    if key_code == ESCAPE {
        mode::escape();
    }
    mode::touched();
    // The window's first responder when the key came (W7 of the build's fifth round): the web
    // view, where the page hears keys, or another, which gives the page none.
    let responder = crate::core::view().map_or_else(|| "none".to_string(), |pad| crate::view::first_responder(&pad));
    log::put(
        "nativekey",
        fields! {"t" => t, "code" => code_of(key_code), "repeat" => i32::from(repeat), "shift" => i32::from(shift), "first_responder" => responder},
    );
    if repeat {
        return;
    }
    let navigation = page_key(key_code).or_else(|| brush_key(key_code));
    part9(|p| {
        if p.keys && key_code != KEY_T && navigation.is_none() && key_code != 56 && key_code != 60 {
            p.pending.push(Pending { key: code_of(key_code).to_string(), shift, rx, tap: None });
        }
    });
    if key_code == ESCAPE {
        stream::send(json!({"type": "key", "name": "Escape"}));
        return;
    }
    if key_code == KEY_T {
        if let Err(why) = mode::enter() {
            stream::send(json!({"type": "refused", "why": why}));
        }
        return;
    }
    if key_code == KEY_V {
        sighted();
        return;
    }
    if let Some(name) = armable(key_code) {
        let armed = ARMED.lock().map(|armed| armed.iter().any(|k| k == name)).unwrap_or(false);
        if armed {
            crate::session::armed_key(name);
            return;
        }
    }
    if key_code == KEY_P {
        crate::watcher::disarm("passed");
    }
    if let Some(name) = navigation {
        stream::send(json!({"type": "key", "name": name, "shift": shift}));
    }
}

/// Puts the monitor in place for the life of the process. Main thread.
#[must_use]
pub fn install() -> Option<Retained<AnyObject>> {
    let block = RcBlock::new(|event: NonNull<NSEvent>| -> *mut NSEvent {
        // SAFETY: AppKit passes a valid event for the duration of the call.
        let reference = unsafe { event.as_ref() };
        handle(reference);
        event.as_ptr()
    });
    let mask = NSEventMask::KeyDown | NSEventMask::KeyUp | NSEventMask::FlagsChanged;
    // SAFETY: the block has the signature AppKit asks for and returns the event it was given.
    unsafe { NSEvent::addLocalMonitorForEventsMatchingMask_handler(mask, &block) }
}
