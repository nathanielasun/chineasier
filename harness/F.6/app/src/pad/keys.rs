//! Carried from harness/F.1/app/src/keys.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it. `install` puts no monitor in place outside a run with the pad, and the
//! monitor's mask keeps key-down alone. `code_of` gains 76, the Enter of the numeric keypad and of
//! Fn-Return. `handle` reads Control, Option and Command besides Shift, and `take_key_down` takes
//! them (`Mods`), as `played::play_key` gives them. Every key but T is passed on to the page, its
//! repeats as well, with its modifier keys, and the page's listeners choose, as they do of the web
//! view's keys. From round 5c on (the plan of round 5c, section 5, "Keys") the `key` message gives
//! `at` besides, the key event's own time on the application's clock (the `t` of its `nativekey`
//! line), which the page writes as a `press` line's `at`. Cut: the keys of F.1's page by name
//! (`page_key`) and of its brush (`brush_key`), the armed keys and the machine's (`armable`,
//! `arm`, `session::armed_key`), the sight key `V`, the pass key `P` and its disarm of a kill,
//! and part 9's pairing of keys and taps (`Part9`, `capture`, `heard`, `take_shift`, `flush`).
//!
//! The keyboard, read natively: one monitor of the application's own key events, in place in a
//! run with the pad only. It sees every key before the web view does and passes every one on but
//! T, so that the page hears what it would hear without it.
//!
//! - Escape turns write mode off before anything else is done, and attaches the cursor at every
//!   press (`mode::escape`); it is then passed on, for the page's own band.
//! - `T` turns it on (`mode::enter`), and is not passed on; a repeat of T does nothing.

use std::ptr::NonNull;

use block2::RcBlock;
use objc2::rc::Retained;
use objc2::runtime::AnyObject;
use objc2_app_kit::{NSEvent, NSEventMask, NSEventType};
use serde::Deserialize;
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
        61 => "AltRight", 62 => "ControlRight", 76 => "NumpadEnter", 117 => "Delete",
        123 => "ArrowLeft", 124 => "ArrowRight", 125 => "ArrowDown", 126 => "ArrowUp",
        _ => "Unidentified",
    }
}

const ESCAPE: u16 = 53;
const KEY_T: u16 = 17;

/// The modifier keys held with a key: Shift, Control, Option and Command, bits 17 to 20 of
/// AppKit's `modifierFlags`.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq, Deserialize)]
pub struct Mods {
    #[serde(default)]
    pub shift: bool,
    #[serde(default)]
    pub control: bool,
    #[serde(default)]
    pub option: bool,
    #[serde(default)]
    pub command: bool,
}

impl Mods {
    /// The four keys, from AppKit's `modifierFlags`.
    #[must_use]
    pub fn of_flags(flags: usize) -> Self {
        Mods {
            shift: flags & (1 << 17) != 0,
            control: flags & (1 << 18) != 0,
            option: flags & (1 << 19) != 0,
            command: flags & (1 << 20) != 0,
        }
    }
}

/// What the monitor does with one event: it takes a key-down apart and gives it to
/// [`take_key_down`]. Main thread.
fn handle(event: &NSEvent) {
    if event.r#type() != NSEventType::KeyDown {
        return;
    }
    let rx = now_ms();
    let mods = Mods::of_flags(event.modifierFlags().0);
    take_key_down(event.keyCode(), event.isARepeat(), mods, event.timestamp() * 1000.0, rx);
}

/// What the monitor does with a key going down, once the event is taken apart: its virtual
/// code, whether it repeats, the modifier keys held, its time (`t`, the event's own, on the
/// application's clock) and when it was received. Every key but T goes to the page as a `key`
/// message with its time as `at`. Main thread.
pub fn take_key_down(key_code: u16, repeat: bool, mods: Mods, t: f64, rx: f64) {
    // Escape turns the switch off before anything else is done, and attaches the cursor every
    // time it is pressed, whatever the switch holds (`mode::escape`).
    if key_code == ESCAPE {
        mode::escape();
    }
    mode::touched();
    // The window's first responder when the key came: the web view, where the page hears keys,
    // or another, which gives the page none.
    let responder = crate::core::view().map_or_else(|| "none".to_string(), |pad| crate::view::first_responder(&pad));
    log::put(
        "nativekey",
        fields! {
            "t" => t, "rx" => rx, "code" => code_of(key_code), "repeat" => i32::from(repeat),
            "shift" => i32::from(mods.shift), "control" => i32::from(mods.control),
            "option" => i32::from(mods.option), "command" => i32::from(mods.command),
            "first_responder" => responder,
        },
    );
    if key_code == KEY_T {
        if !repeat && let Err(why) = mode::enter() {
            stream::send(json!({"kind": "refused", "why": why}));
        }
        return;
    }
    stream::send(json!({
        "kind": "key", "code": code_of(key_code), "repeat": repeat,
        "shift": mods.shift, "meta": mods.command, "control": mods.control, "option": mods.option,
        "at": t,
    }));
}

/// Puts the monitor in place for the life of the process, in a run with the pad alone: elsewhere
/// it puts nothing in place and gives none. Main thread.
#[must_use]
pub fn install() -> Option<Retained<AnyObject>> {
    if !crate::run::pad() {
        return None;
    }
    let block = RcBlock::new(|event: NonNull<NSEvent>| -> *mut NSEvent {
        // SAFETY: AppKit passes a valid event for the duration of the call.
        let reference = unsafe { event.as_ref() };
        handle(reference);
        event.as_ptr()
    });
    let mask = NSEventMask::KeyDown;
    // SAFETY: the block has the signature AppKit asks for and returns the event it was given.
    unsafe { NSEvent::addLocalMonitorForEventsMatchingMask_handler(mask, &block) }
}
