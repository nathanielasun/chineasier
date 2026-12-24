//! The documented path (file 03 section 4.1): every touch, pressure, scroll, pinch and click
//! that AppKit gives the native view, logged in the form of harness/F.1/SESSION.md and sent
//! to the page. The rule of the pen (`pen.rs`) says which touch is the pen; the choice in
//! hand (`places.rs`) is decided here from the pen's touches.

use std::sync::Mutex;

use objc2_app_kit::{NSEvent, NSEventPhase, NSTouchPhase, NSView};
use serde_json::{Value, json};

use crate::clock::now_ms;
use crate::core;
use crate::fields;
use crate::log;
use crate::mode;
use crate::pen::Phase;
use crate::places::{Choice, PenEvent};
use crate::stream;
use crate::view::PadView;

/// The pen's last position on the documented path, for the private reader to tell which of
/// its contacts is the pen: (x, y, down).
pub static PEN_AT: Mutex<(f64, f64, bool)> = Mutex::new((0.0, 0.0, false));
/// The documented device's size in mm, once a touch has said it, for the private reader, which
/// runs on a thread of its own and measures a palm's arrival in mm (X2 of the build's fifth round).
pub static DEVICE_MM: Mutex<Option<(f64, f64)>> = Mutex::new(None);
/// When the pen's touch went down, on the application's clock.
static PEN_DOWN_RX: Mutex<f64> = Mutex::new(0.0);

const POINTS_PER_MM: f64 = 72.0 / 25.4;

fn phase_name(phase: Phase) -> &'static str {
    match phase {
        Phase::Began => "down",
        Phase::Moved => "move",
        Phase::Ended => "up",
        Phase::Cancelled => "cancel",
    }
}

fn appkit_phase(phase: Phase) -> NSTouchPhase {
    match phase {
        Phase::Began => NSTouchPhase::Began,
        Phase::Moved => NSTouchPhase::Moved,
        Phase::Ended => NSTouchPhase::Ended,
        Phase::Cancelled => NSTouchPhase::Cancelled,
    }
}

/// One touch of an event, taken apart: what the documented path reads off it, as plain values.
#[derive(Debug, Clone, Copy)]
pub struct Touch {
    /// The event's time, and when the application received it, on the application's clock.
    pub t: f64,
    pub rx: f64,
    pub phase: Phase,
    /// The stroke the touch belongs to (`Core::stroke_of`).
    pub stroke: u64,
    /// Where it is on the pad, 0 to 1 from the lower left.
    pub x: f64,
    pub y: f64,
    pub resting: bool,
    /// The device's size in points, as the touch gives it.
    pub device_pt: (f64, f64),
}

/// One of the four messages of touches that the view receives: each touch is taken apart and
/// given to [`take_touch`].
pub fn touches(view: &PadView, event: &NSEvent, phase: Phase) {
    let rx = now_ms();
    let t = event.timestamp() * 1000.0;
    let view: &NSView = view;
    let set = event.touchesMatchingPhase_inView(appkit_phase(phase), Some(view));
    for touch in set.to_vec() {
        let identity = touch.identity();
        let at = touch.normalizedPosition();
        let size = touch.deviceSize();
        let stroke = core::with(|core| core.stroke_of(&identity));
        let touch = Touch { t, rx, phase, stroke, x: at.x, y: at.y, resting: touch.isResting(), device_pt: (size.width, size.height) };
        take_touch(view, &touch);
    }
}

/// What the documented path does with one touch once it is taken apart: the rule of the pen,
/// the choice in hand, the touch asked for, the lines of the log, the page told, and part 18's
/// kill. Main thread. (The palm of part 5 is counted from the private path, `reader.rs`.)
pub fn take_touch(view: &NSView, touch: &Touch) {
    let Touch { t, rx, phase, stroke, resting, .. } = *touch;
    let (width_pt, height_pt) = touch.device_pt;
    {
        let at = objc2_foundation::NSPoint::new(touch.x, touch.y);

        let mut device = None;
        let mut first = false;
        let (verdict, fingers, cancels, choices, asked_answer, early, device_mm) = core::with(|core| {
            if core.device_mm.is_none() {
                let mm = (width_pt / POINTS_PER_MM, height_pt / POINTS_PER_MM);
                core.device_mm = Some(mm);
                device = Some(mm);
            }
            let gestures = core.gestures;
            let before = core.pen.down();
            let verdict = core.pen.touch(stroke, phase, resting, gestures);
            let fingers = match phase {
                Phase::Began | Phase::Moved => core.pen.down(),
                Phase::Ended | Phase::Cancelled => before,
            };
            if matches!(phase, Phase::Ended | Phase::Cancelled) {
                core.touches.retain(|(_, known)| *known != stroke);
            }
            if !core.touched_since_entry {
                core.touched_since_entry = true;
                first = true;
            }
            let mut choices = Vec::new();
            let mut cancels = None;
            let mut early = None;
            if let Some(pen) = verdict.cancels {
                core.cancelled_by_rule.insert(pen);
                cancels = Some(pen);
                if let Some(choosing) = core.choosing.as_mut() {
                    let (shown, centre) = (choosing.shown_at(), choosing.layout.centre(&choosing.target));
                    choices.extend(choosing.event(PenEvent::Cancel { stroke: pen, t }).map(|c| (c, shown, centre)));
                }
            }
            if verdict.pen
                && let Some(choosing) = core.choosing.as_mut()
            {
                let (shown, centre) = (choosing.shown_at(), choosing.layout.centre(&choosing.target));
                let pen_event = match phase {
                    Phase::Began => PenEvent::Down { stroke, x: at.x, y: at.y, t, rx },
                    Phase::Moved => PenEvent::Move { stroke, x: at.x, y: at.y },
                    Phase::Ended => PenEvent::Up { stroke, x: at.x, y: at.y, t },
                    Phase::Cancelled => PenEvent::Cancel { stroke, t },
                };
                choices.extend(choosing.event(pen_event).map(|c| (c, shown, centre)));
                early = choosing.take_early();
            }
            let asked_answer = if phase == Phase::Began { core.asked.take() } else { None };
            (verdict, fingers, cancels, choices, asked_answer, early, core.device_mm)
        });

        mode::touched();
        // The lines that this touch occasions before its own carry its times, so that the log
        // stays in the order of rx (SESSION.md, "The session folder").
        if let Some((width_mm, height_mm)) = device {
            if let Ok(mut known) = DEVICE_MM.lock() {
                *known = Some((width_mm, height_mm));
            }
            log::put(
                "device",
                fields! {
                    "t" => t, "rx" => rx,
                    "path" => "documented",
                    "width_mm" => width_mm,
                    "height_mm" => height_mm,
                    "width_pt" => width_pt,
                    "height_pt" => height_pt,
                },
            );
        }
        if first {
            log::put(
                "diag",
                fields! {
                    "t" => t, "rx" => rx,
                    "name" => "first_touch_of_entry",
                    "first_responder" => crate::view::first_responder(view),
                    "event_time_ms" => t,
                    "rx_minus_t_ms" => rx - t,
                },
            );
        }
        if let Some(pen) = cancels {
            log::put(
                "touch",
                fields! {
                    "t" => t, "rx" => rx, "phase" => "cancel", "stroke" => pen,
                    "x" => at.x, "y" => at.y, "resting" => 0, "fingers" => fingers,
                    "by" => "rule_of_the_pen",
                },
            );
            stream::send(json!({"type": "touch", "phase": "cancel", "stroke": pen, "pen": true, "x": at.x, "y": at.y, "t": t, "rx": rx}));
            crate::force::end(pen);
        }
        if verdict.pen {
            if let Ok(mut pen_at) = PEN_AT.lock() {
                *pen_at = (at.x, at.y, matches!(phase, Phase::Began | Phase::Moved));
            }
        }
        let since_pen_down = match PEN_DOWN_RX.lock() {
            Ok(mut down) if verdict.pen => {
                if phase == Phase::Began {
                    *down = rx;
                }
                (phase == Phase::Moved).then(|| rx - *down)
            }
            _ => None,
        };
        let mut line = fields! {
            "t" => t, "rx" => rx, "phase" => phase_name(phase), "stroke" => stroke,
            "x" => at.x, "y" => at.y, "resting" => i32::from(resting), "fingers" => fingers,
            "pen" => i32::from(verdict.pen),
        };
        // A stray is noted once, on the line where its touch began, so that the lines with
        // `stray` count the touches noted as stray (statement 5).
        if verdict.stray && phase == Phase::Began {
            line.insert("stray".into(), Value::from(1));
        }
        log::put("touch", line);
        let mut message = json!({
            "type": "touch", "phase": phase_name(phase), "stroke": stroke, "pen": verdict.pen,
            "stray": verdict.stray, "resting": resting, "x": at.x, "y": at.y, "t": t, "rx": rx,
        });
        // Part 19, the brush (N2 of round seven): while the reader runs, each touch of the pen is a
        // point, given its force from the reader's latest scan and its `brush` line, and its message
        // gains the force and the brush's widths. No other part's message or line changes.
        if verdict.pen {
            if phase == Phase::Cancelled {
                crate::force::end(stroke);
            } else if crate::force::drawing()
                && let Some(mm) = device_mm
                && let Some(fields) = message.as_object_mut()
            {
                fields.extend(crate::force::point(stroke, phase, t, rx, (at.x, at.y), mm));
            }
        }
        stream::send(message);
        if let Some(asked) = asked_answer {
            log::put("ask", fields! {"tag" => asked.tag.clone(), "stroke" => stroke});
            stream::send(json!({"type": "asked", "tag": asked.tag, "stroke": stroke, "resting": resting}));
        }
        // A touch begun under 300 ms after the target was shown is no choice; the page goes on
        // waiting for the target (W6 of the build's fifth round).
        if let Some(early) = early {
            too_soon(t, rx, early);
        }
        for (choice, shown, centre) in choices {
            chosen(&choice, shown, rx, centre, device_mm);
        }
        let lit = core::with(|core| core.choosing.as_ref().map(|c| c.lit().unwrap_or("").to_string()));
        if let Some(lit) = lit {
            stream::send(json!({"type": "lit", "place": lit}));
        }
        // Part 18's stroke run: the kill waits for a stroke under way, after its line is logged.
        if let Some(since) = since_pen_down {
            crate::watcher::stroke_moved(since);
        }
    }
}

/// A touch too soon to be a choice, of either kind: a finger already down when the target was
/// reported, or one set down under 300 ms after (`places.rs`). Writes `early_touch`, and tells the
/// page, which shows under the stage, while that finger stays down, that it was too soon (X6 of
/// the build's fifth round). Main thread.
pub fn too_soon(t: f64, rx: f64, stroke: u64) {
    log::put("event", fields! {"t" => t, "rx" => rx, "name" => "early_touch", "stroke" => stroke});
    stream::send(json!({"type": "early", "stroke": stroke}));
}

/// Logs a choice made and tells the page. Where the device's size is known, the line has the
/// target's centre and the points of the first touch and the lift in mm on the pad from its lower
/// left (W6 of the build's fifth round); a cancelled choice has no lift.
fn chosen(choice: &Choice, shown: Option<f64>, rx: f64, centre: Option<(f64, f64)>, device_mm: Option<(f64, f64)>) {
    let mut line = fields! {
        "target" => choice.target.clone(),
        "chosen" => choice.chosen.clone(),
        "first_on_target" => i32::from(choice.first_on_target),
        "t_first_ms" => choice.t_first_ms,
        "t_lift_ms" => choice.t_lift_ms,
        "crossed" => choice.crossed,
        "slid" => i32::from(choice.slid),
        "cancelled" => i32::from(choice.cancelled),
    };
    if let Some(off) = choice.off_tiles {
        line.insert("off_tiles".into(), Value::from(off));
    }
    if let Some(shown) = shown {
        // The same time on the application's clock alone, in case the event times prove to
        // run on another base.
        line.insert("lift_rx_minus_shown_ms".into(), Value::from(rx - shown));
    }
    if let Some((width_mm, height_mm)) = device_mm {
        let points = [("target", centre), ("first", Some(choice.first_at)), ("lift", choice.lift_at)];
        for (name, at) in points {
            if let Some((x, y)) = at {
                line.insert(format!("{name}_x_mm"), Value::from(x * width_mm));
                line.insert(format!("{name}_y_mm"), Value::from(y * height_mm));
            }
        }
    }
    log::put("choice", line);
    stream::send(json!({"type": "chosen", "target": choice.target, "chosen": choice.chosen, "cancelled": choice.cancelled}));
}

/// The pad's pressure, which comes on events of its own.
pub fn pressure(event: &NSEvent) {
    let rx = now_ms();
    let t = event.timestamp() * 1000.0;
    take_pressure(t, rx, event.pressure(), event.stage());
}

/// What the documented path does with a pressure event once it is taken apart. Main thread.
pub fn take_pressure(t: f64, rx: f64, value: f32, stage: isize) {
    let stroke = core::with(|core| core.pen.current()).map_or(-1, |s| s as i64);
    mode::touched();
    log::put("pressure", fields! {"t" => t, "rx" => rx, "stroke" => stroke, "value" => value, "stage" => stage});
}

/// The word of the log for an event's phase.
#[must_use]
pub fn phase_word(phase: NSEventPhase) -> &'static str {
    if phase.contains(NSEventPhase::Began) {
        "began"
    } else if phase.contains(NSEventPhase::Changed) {
        "changed"
    } else if phase.contains(NSEventPhase::Ended) {
        "ended"
    } else if phase.contains(NSEventPhase::Cancelled) {
        "cancelled"
    } else if phase.contains(NSEventPhase::Stationary) {
        "stationary"
    } else if phase.contains(NSEventPhase::MayBegin) {
        "may_begin"
    } else {
        "none"
    }
}

/// A slide of two fingers.
pub fn scroll(event: &NSEvent) {
    let rx = now_ms();
    let t = event.timestamp() * 1000.0;
    let momentum = event.momentumPhase();
    take_scroll(&Scroll {
        t,
        rx,
        in_momentum: momentum != NSEventPhase::None,
        dx: event.scrollingDeltaX(),
        dy: event.scrollingDeltaY(),
        phase: phase_word(event.phase()),
        momentum: phase_word(momentum),
    });
}

/// A slide's event taken apart.
#[derive(Debug, Clone, Copy)]
pub struct Scroll {
    pub t: f64,
    pub rx: f64,
    /// Whether the event is of the slide's momentum, after the fingers lifted.
    pub in_momentum: bool,
    pub dx: f64,
    pub dy: f64,
    /// The words of the log for the event's phase and its momentum's ([`phase_word`]).
    pub phase: &'static str,
    pub momentum: &'static str,
}

/// What the documented path does with a slide's event once it is taken apart. Main thread.
pub fn take_scroll(scroll: &Scroll) {
    let down = core::with(|core| core.pen.down());
    let after_lift = down == 0 || scroll.in_momentum;
    mode::touched();
    log::put(
        "scroll",
        fields! {
            "t" => scroll.t, "rx" => scroll.rx, "after_lift" => i32::from(after_lift),
            "dx" => scroll.dx, "dy" => scroll.dy,
            "phase" => scroll.phase, "momentum" => scroll.momentum,
            "fingers" => down,
        },
    );
    stream::send(json!({"type": "scroll"}));
}

/// A pinch.
pub fn magnify(event: &NSEvent) {
    let rx = now_ms();
    let t = event.timestamp() * 1000.0;
    take_magnify(t, rx, event.magnification(), phase_word(event.phase()));
}

/// What the documented path does with a pinch's event once it is taken apart. Main thread.
pub fn take_magnify(t: f64, rx: f64, magnification: f64, phase: &str) {
    mode::touched();
    log::put("magnify", fields! {"t" => t, "rx" => rx, "magnification" => magnification, "phase" => phase});
    stream::send(json!({"type": "magnify"}));
}

/// A click of the pad on the view, which only reaches it in write mode. Gives the stage it
/// logged.
///
/// A mouse event's `stage` is never read: AppKit's header gives it as valid for pressure
/// events alone, and AppKit raises on a mouse-down or a mouse-up that is asked for it (W1 of the
/// build's fifth round). The same header says that a pressure gesture reaches stage 1 with the
/// mouse-down and goes back to 0 with the mouse-up, so the edge gives the stage.
pub fn click(event: &NSEvent, edge: &str) -> isize {
    let rx = now_ms();
    let t = event.timestamp() * 1000.0;
    let stage = isize::from(edge == "down");
    take_click(t, rx, edge, stage);
    stage
}

/// What the documented path does with a click's edge once it is taken apart. Main thread. The
/// page is told of both edges, each with its own: part 3 counts a click at its release (X4 of
/// the build's fifth round).
pub fn take_click(t: f64, rx: f64, edge: &str, stage: isize) {
    let stroke = core::with(|core| core.pen.current()).map_or(-1, |s| s as i64);
    mode::touched();
    log::put("click", fields! {"t" => t, "rx" => rx, "edge" => edge, "stroke" => stroke, "stage" => stage});
    stream::send(json!({"type": "click", "edge": edge}));
}
