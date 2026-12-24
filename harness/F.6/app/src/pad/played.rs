//! New in F.6 (the plan of round 5b, sections 5 and 6): what a scripted run makes up, played into
//! the documented path's own functions on the main thread, so that the page hears it through the
//! channel as it would hear the trackpad.
//!
//! - `play_touches`: touches, given from the pad's lower left as AppKit gives them, into
//!   `capture::take_touch` and so through the rule of the pen. Refused in a run with the pad, so
//!   that nothing played can come into the owner's session.
//! - `play_events`: slides and pinches, each at its own time after the call, into
//!   `capture::take_scroll` and `capture::take_magnify`. Allowed in every run, since the owner's
//!   `events-60k` uses it; it touches neither the cursor nor the switch.
//! - `play_key`: a key into the key monitor's own function, `keys::take_key_down`, so that a
//!   scripted run walks the refusal of a hold and Escape's attach through `NoCalls` under the
//!   trap. Refused in a run with the pad, as `play_touches` is.
//! - `play_clicks` (round 5d, the plan of round 5d, section 3): clicks of the trackpad into the
//!   documented path's own `capture::take_click`, each down that has its pressure after a pressure
//!   line into `capture::take_pressure` at the same moment, as a real press has its pressure before
//!   its down. Its first statement refuses a run with the pad, so that no played click can come into
//!   the owner's session. It reaches those two functions and nothing else: no event is made, none is
//!   posted to the system, and nothing is handed to a view.
//!
//! A played event's `t` and `rx` are both the moment it was played, on the application's clock.

use std::cell::RefCell;
use std::collections::BTreeMap;
use std::time::{Duration, Instant};

use serde::Deserialize;

use crate::capture::{self, Scroll, Touch};
use crate::clock::now_ms;
use crate::keys::{self, Mods};
use crate::pen::Phase;
use crate::{core, mode};

/// The trackpad the played touches are given on, in mm: this laptop's, as the stage's
/// proportions take it (`main.rs`), and in the points that AppKit gives a touch's device size in.
const PAD_MM: (f64, f64) = (127.0, 77.0);
const POINTS_PER_MM: f64 = 72.0 / 25.4;
const PAD_PT: (f64, f64) = (PAD_MM.0 * POINTS_PER_MM, PAD_MM.1 * POINTS_PER_MM);

/// One played touch: `id` names its finger for the length of its touch, `phase` is `began`,
/// `moved`, `ended` or `cancelled`, and `x` and `y` are 0 to 1 from the pad's lower left.
#[derive(Debug, Clone, Deserialize)]
pub struct PlayedTouch {
    pub id: u64,
    pub phase: String,
    pub x: f64,
    pub y: f64,
    #[serde(default)]
    pub resting: bool,
}

/// One played slide or pinch: `kind` is `scroll`, with `dx` and `dy` in points, or `magnify`,
/// with `by`; `after_ms` is when it is played, counted from the call.
#[derive(Debug, Clone, Deserialize)]
pub struct PlayedEvent {
    pub after_ms: f64,
    pub kind: String,
    #[serde(default)]
    pub dx: f64,
    #[serde(default)]
    pub dy: f64,
    #[serde(default)]
    pub by: f64,
}

/// One played click of the trackpad (round 5d): `edge` is `down` or `up`, and a down with
/// `pressure` is played after a pressure line of value 0 and stage 1 at the same moment, so that it
/// is a press (`rules::how_of`). A down without it is a click whose kind cannot be told where a
/// played touch is live, and one made of a tap where none is. `pressure` on an up plays nothing.
#[derive(Debug, Clone, Deserialize)]
pub struct PlayedClick {
    pub edge: String,
    #[serde(default)]
    pub pressure: bool,
}

thread_local! {
    /// The stroke of each played finger that is down, by its `id`. Main thread.
    static FINGERS: RefCell<BTreeMap<u64, u64>> = const { RefCell::new(BTreeMap::new()) };
}

fn phase_of(word: &str) -> Result<Phase, String> {
    match word {
        "began" => Ok(Phase::Began),
        "moved" => Ok(Phase::Moved),
        "ended" => Ok(Phase::Ended),
        "cancelled" => Ok(Phase::Cancelled),
        _ => Err(format!("no phase `{word}`: began, moved, ended or cancelled")),
    }
}

/// One played touch into the documented path. Main thread.
fn play_touch(played: &PlayedTouch, phase: Phase) {
    let stroke = FINGERS.with(|fingers| {
        let mut fingers = fingers.borrow_mut();
        match phase {
            Phase::Began => {
                let stroke = core::with(core::Core::new_stroke);
                fingers.insert(played.id, stroke);
                Some(stroke)
            }
            Phase::Moved => fingers.get(&played.id).copied(),
            Phase::Ended | Phase::Cancelled => fingers.remove(&played.id),
        }
    });
    // A finger that was never put down is no touch.
    let Some(stroke) = stroke else {
        return;
    };
    let now = now_ms();
    let touch = Touch { t: now, rx: now, phase, stroke, x: played.x, y: played.y, resting: played.resting, device_pt: PAD_PT };
    capture::take_touch(None, &touch);
}

/// Plays `touches`, in their order, on the main thread. Gives how many there were.
///
/// # Errors
///
/// In a run with the pad, where nothing is played; and where a touch's phase is no phase.
#[tauri::command]
pub fn play_touches(touches: Vec<PlayedTouch>) -> Result<usize, String> {
    if crate::run::pad() {
        return Err("no touch is played in a run with the pad".to_string());
    }
    let phases = touches.iter().map(|touch| phase_of(&touch.phase)).collect::<Result<Vec<_>, _>>()?;
    let count = touches.len();
    mode::on_main(move || {
        for (touch, phase) in touches.iter().zip(phases) {
            play_touch(touch, phase);
        }
    });
    Ok(count)
}

/// One played slide or pinch into the documented path. Main thread.
fn play_event(event: &PlayedEvent) {
    let now = now_ms();
    match event.kind.as_str() {
        "scroll" => capture::take_scroll(&Scroll {
            t: now,
            rx: now,
            in_momentum: false,
            dx: event.dx,
            dy: event.dy,
            precise: true,
            phase: "changed",
            momentum: "none",
        }),
        _ => capture::take_magnify(now, now, event.by, "changed"),
    }
}

/// Plays `events`, each `after_ms` after the call, on the main thread, from a thread of its own
/// that waits for each. Gives how many there are.
///
/// # Errors
///
/// Where an event's kind is neither `scroll` nor `magnify`.
#[tauri::command]
pub fn play_events(events: Vec<PlayedEvent>) -> Result<usize, String> {
    if let Some(event) = events.iter().find(|event| event.kind != "scroll" && event.kind != "magnify") {
        return Err(format!("no event `{}`: scroll or magnify", event.kind));
    }
    let count = events.len();
    let begun = Instant::now();
    std::thread::Builder::new()
        .name("f6-played".into())
        .spawn(move || {
            for event in events {
                let due = begun + Duration::from_secs_f64(event.after_ms.max(0.0) / 1000.0);
                if let Some(wait) = due.checked_duration_since(Instant::now()) {
                    std::thread::sleep(wait);
                }
                mode::on_main(move || play_event(&event));
            }
        })
        .map_err(|error| format!("the played events could not be started: {error}"))?;
    Ok(count)
}

/// Plays `clicks`, in their order, on the main thread, each at the moment it is played: a down that
/// has its pressure into `capture::take_pressure` and then `capture::take_click`, at one moment, and
/// every other edge into `capture::take_click` alone, with the stage the edge gives (1 for a down, 0
/// for an up, as `capture::click` gives a real one). Gives how many there were.
///
/// # Errors
///
/// In a run with the pad, where nothing is played, which is the first thing it reads; and where an
/// edge is neither `down` nor `up`, where nothing is played either.
#[tauri::command]
pub fn play_clicks(clicks: Vec<PlayedClick>) -> Result<usize, String> {
    if crate::run::pad() {
        return Err("no click is played in a run with the pad".to_string());
    }
    if let Some(click) = clicks.iter().find(|click| click.edge != "down" && click.edge != "up") {
        return Err(format!("no edge `{}`: down or up", click.edge));
    }
    let count = clicks.len();
    mode::on_main(move || {
        for click in &clicks {
            play_click(click);
        }
    });
    Ok(count)
}

/// One played click into the documented path, its pressure first where it has it. Main thread.
fn play_click(click: &PlayedClick) {
    let now = now_ms();
    let down = click.edge == "down";
    if down && click.pressure {
        capture::take_pressure(now, now, 0.0, 1);
    }
    capture::take_click(now, now, &click.edge, isize::from(down));
}

/// Plays one key, by its virtual key code (17 for T, 53 for Escape), with the modifier keys
/// `mods`, none where not given, into the key monitor's own function on the main thread, as a
/// key pressed with the pad's monitor in place would come. It is no repeat.
///
/// # Errors
///
/// In a run with the pad, where nothing is played.
#[tauri::command]
pub fn play_key(code: u16, mods: Option<Mods>) -> Result<(), String> {
    if crate::run::pad() {
        return Err("no key is played in a run with the pad".to_string());
    }
    let mods = mods.unwrap_or_default();
    mode::on_main(move || {
        let now = now_ms();
        keys::take_key_down(code, false, mods, now, now);
    });
    Ok(())
}
