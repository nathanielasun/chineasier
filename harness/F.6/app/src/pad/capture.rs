//! Carried from harness/F.1/app/src/capture.rs at commit 9517b3a, changed as the plan of round
//! 5b's section 5 has it. `take_touch` takes the view as an `Option`, since a played touch has
//! none, and sends the pen's events in file 03's form (section 3.1), `y` flipped to run from the
//! upper left and `at` the touch's own time, while its `touch` line keeps AppKit's `y`. The pen's
//! `cancel`, which the rule sends, carries the pen's own last point. `take_scroll` and
//! `take_magnify` first call the rule's `gesture` and send the `cancel` it gives; they send the
//! slide's `dx` and `dy` and the pinch's `by` and point, and their lines gain `precise`, and the
//! point sent and `mid`. A pressure writes its line and sends nothing. Cut: the
//! choice in hand and everything it used (`places`, `asked`, `too_soon`, `chosen`, the `lit`
//! message), the pen's place for the private reader (`PEN_AT`, `DEVICE_MM`, `PEN_DOWN_RX`), the
//! brush's points (`force`), and the kill of F.1's part 18 (`watcher::stroke_moved`).
//!
//! The documented path (file 03 section 4.1): every touch, pressure, scroll, pinch and click
//! that AppKit gives the native view, logged in `pad.jsonl` in the form of F.1's SESSION.md and
//! sent to the page. The rule of the pen (`pen.rs`) says which touch is the pen. The scripted
//! run's touches, slides and pinches are played into the same functions (`played.rs`).
//!
//! Round 5d (the plan of round 5d, section 3): a click's `click` line gains the kind of its down
//! (`how`, by `rules::how_of`), the live touches that do not rest (`fingers`) and the age of the
//! last pressure line (`pressure_ms`), and its up the greatest stage since the down (`stage_max`);
//! `take_click` sends one `click` message on the pad's channel, the core let go first, so that the
//! page can pick a word at the down. A pressure line keeps its time and stage in the core for them.
//! The scripted run's clicks and their pressure are played into `take_click` and `take_pressure`
//! (`played.rs`), which take the real ones. A Look Up asked of the pad's view writes its
//! `quicklook` line here and goes nowhere ([`quicklook`]). Nothing here makes an event, posts one
//! to the system, or calls on the cursor.

use objc2_app_kit::{NSEvent, NSEventPhase, NSTouchPhase, NSView};
use serde_json::{Value, json};

use crate::clock::now_ms;
use crate::core::{self, Live};
use crate::fields;
use crate::log;
use crate::mode;
use crate::pen::Phase;
use crate::rules;
use crate::stream;
use crate::view::PadView;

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
        take_touch(Some(view), &touch);
    }
}

/// The message of one of the pen's events, in file 03's form: `x` and `y` from 0 to 1 from the
/// pad's upper left, so `y` is one less AppKit's, which runs from the lower left; no force, since
/// the documented path has none; `at` the event's own time on the application's clock.
fn pen_message(kind: &str, x: f64, y: f64, t: f64) -> Value {
    json!({"kind": kind, "x": x, "y": 1.0 - y, "force": null, "at": t})
}

/// The pen's touch ended by the rule of the pen, at the event of time `t`: its `touch` line with
/// `cancel`, and its `cancel` to the page, at the pen's own last point.
fn cancel_pen(t: f64, rx: f64, pen: u64, (x, y): (f64, f64), fingers: usize) {
    log::put(
        "touch",
        fields! {
            "t" => t, "rx" => rx, "phase" => "cancel", "stroke" => pen,
            "x" => x, "y" => y, "resting" => 0, "fingers" => fingers,
            "by" => "rule_of_the_pen",
        },
    );
    stream::send(pen_message("cancel", x, y, t));
}

/// Where the pen whose touch the rule ends was last, from AppKit's lower left; where the core no
/// longer knows it, the point given.
fn last_point(core: &core::Core, pen: u64, otherwise: (f64, f64)) -> (f64, f64) {
    core.live.get(&pen).map_or(otherwise, |live| (live.x, live.y))
}

/// What the documented path does with one touch once it is taken apart: the rule of the pen,
/// the lines of the log and the page told. Main thread. `view` is the native view the touch came
/// to, and none for a played touch.
pub fn take_touch(view: Option<&NSView>, touch: &Touch) {
    let Touch { t, rx, phase, stroke, resting, .. } = *touch;
    let (width_pt, height_pt) = touch.device_pt;
    let at = objc2_foundation::NSPoint::new(touch.x, touch.y);

    let mut device = None;
    let mut first = false;
    let (verdict, fingers, cancelled) = core::with(|core| {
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
        let cancelled = verdict.cancels.map(|pen| (pen, last_point(core, pen, (at.x, at.y))));
        if matches!(phase, Phase::Ended | Phase::Cancelled) {
            core.touches.retain(|(_, known)| *known != stroke);
            core.live.remove(&stroke);
        } else {
            core.live.insert(stroke, Live { x: at.x, y: at.y, resting });
        }
        if !core.touched_since_entry {
            core.touched_since_entry = true;
            first = true;
        }
        (verdict, fingers, cancelled)
    });

    mode::touched();
    // The lines that this touch occasions before its own carry its times, so that the log
    // stays in the order of rx (SESSION.md, "The session folder").
    if let Some((width_mm, height_mm)) = device {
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
                "first_responder" => view.map_or_else(|| "none".to_string(), crate::view::first_responder),
                "event_time_ms" => t,
                "rx_minus_t_ms" => rx - t,
            },
        );
    }
    if let Some((pen, point)) = cancelled {
        cancel_pen(t, rx, pen, point, fingers);
    }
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
    // Strays and resting touches write their line and send nothing: the page hears the pen alone.
    if verdict.pen {
        stream::send(pen_message(phase_name(phase), at.x, at.y, t));
    }
}

/// The pad's pressure, which comes on events of its own.
pub fn pressure(event: &NSEvent) {
    let rx = now_ms();
    let t = event.timestamp() * 1000.0;
    take_pressure(t, rx, event.pressure(), event.stage());
}

/// What the documented path does with a pressure event once it is taken apart: its line, and
/// nothing sent. Main thread. Round 5d keeps its `t` in the core as the last pressure line's, and
/// raises the greatest stage since the last click's down, for [`take_click`].
pub fn take_pressure(t: f64, rx: f64, value: f32, stage: isize) {
    let stroke = core::with(|core| {
        core.last_pressure_t = Some(t);
        core.stage_max = Some(core.stage_max.map_or(stage, |most| most.max(stage)));
        core.pen.current()
    })
    .map_or(-1, |s| s as i64);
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
        precise: event.hasPreciseScrollingDeltas(),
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
    /// Whether AppKit says its deltas are points, as a trackpad gives them, and not lines, as a
    /// wheel gives them.
    pub precise: bool,
    /// The words of the log for the event's phase and its momentum's ([`phase_word`]).
    pub phase: &'static str,
    pub momentum: &'static str,
}

/// The first `scroll` or `magnify` of a gesture ends the pen's touch, where gestures are asked
/// for (file 03 section 4.1): the rule's `gesture`, and the `cancel` it gives. Gives how many
/// touches are down. Main thread.
fn gesture(t: f64, rx: f64, in_momentum: bool) -> usize {
    let (down, cancelled) = core::with(|core| {
        let cancels = if core.gestures { core.pen.gesture(in_momentum) } else { None };
        let down = core.pen.down();
        (down, cancels.map(|pen| (pen, last_point(core, pen, (0.5, 0.5)))))
    });
    if let Some((pen, point)) = cancelled {
        cancel_pen(t, rx, pen, point, down);
    }
    down
}

/// What the documented path does with a slide's event once it is taken apart: the rule's end of
/// the pen, its line, and the page told how far the system says the content moves. Main thread.
pub fn take_scroll(scroll: &Scroll) {
    let down = gesture(scroll.t, scroll.rx, scroll.in_momentum);
    let after_lift = down == 0 || scroll.in_momentum;
    mode::touched();
    log::put(
        "scroll",
        fields! {
            "t" => scroll.t, "rx" => scroll.rx, "after_lift" => i32::from(after_lift),
            "dx" => scroll.dx, "dy" => scroll.dy,
            "phase" => scroll.phase, "momentum" => scroll.momentum,
            "fingers" => down,
            "precise" => i32::from(scroll.precise),
        },
    );
    stream::send(json!({"kind": "scroll", "dx": scroll.dx, "dy": scroll.dy, "at": scroll.t}));
}

/// A pinch.
pub fn magnify(event: &NSEvent) {
    let rx = now_ms();
    let t = event.timestamp() * 1000.0;
    take_magnify(t, rx, event.magnification(), phase_word(event.phase()));
}

/// What the documented path does with a pinch's event once it is taken apart: the rule's end of
/// the pen, its line, and the page told the event's own change of size and the point midway
/// between the two touches that do not rest, flipped as a touch's point is; where there are not
/// two, the pad's middle, and `mid=0` in the line. Main thread.
pub fn take_magnify(t: f64, rx: f64, magnification: f64, phase: &str) {
    gesture(t, rx, false);
    let between = core::with(|core| core.between_two());
    let (x, y) = between.map_or((0.5, 0.5), |(x, y)| (x, 1.0 - y));
    mode::touched();
    log::put(
        "magnify",
        fields! {
            "t" => t, "rx" => rx, "magnification" => magnification, "phase" => phase,
            "x" => x, "y" => y, "mid" => i32::from(between.is_some()),
        },
    );
    stream::send(json!({"kind": "magnify", "by": magnification, "x": x, "y": y, "at": t}));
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

/// What the documented path does with a click's edge once it is taken apart: its line, and one
/// `click` message on the pad's channel, in the order the events came (the plan of round 5d,
/// section 3). Main thread. `edge` is `down` or `up`.
///
/// A down empties the greatest stage since the last down, and gives the kind of the click
/// (`rules::how_of`), from the age of the last pressure line and the count of live touches that do
/// not rest, played ones among them; its line and its message carry `how`, `fingers` and
/// `pressure_ms` (null where no pressure line has come in the session). An up carries `stage_max`,
/// the greatest stage among the pressure lines since the down, or 1 where none has come. What it
/// needs of the core is read first and the core let go before the line and the message. A click is
/// activity for the idle clock as a touch is (`mode::touched`), and nothing more: it holds nothing,
/// lets nothing go, and calls nothing on the cursor.
pub fn take_click(t: f64, rx: f64, edge: &str, stage: isize) {
    let down = edge == "down";
    let (stroke, fingers, pressure_ms, stage_max) = core::with(|core| {
        if down {
            core.stage_max = None;
        }
        let fingers = core.live.values().filter(|touch| !touch.resting).count();
        let pressure_ms = core.last_pressure_t.map(|last| t - last);
        (core.pen.current(), fingers, pressure_ms, core.stage_max.unwrap_or(1))
    });
    let stroke = stroke.map_or(-1, |s| s as i64);
    mode::touched();
    if down {
        let how = rules::how_of(pressure_ms, fingers).word();
        log::put(
            "click",
            fields! {
                "t" => t, "rx" => rx, "edge" => edge, "stroke" => stroke, "stage" => stage,
                "how" => how, "fingers" => fingers, "pressure_ms" => pressure_ms,
            },
        );
        stream::send(json!({
            "kind": "click", "edge": "down", "at": t, "rx": rx,
            "how": how, "fingers": fingers, "pressure_ms": pressure_ms,
        }));
    } else {
        log::put(
            "click",
            fields! {
                "t" => t, "rx" => rx, "edge" => edge, "stroke" => stroke, "stage" => stage,
                "stage_max" => stage_max,
            },
        );
        stream::send(json!({"kind": "click", "edge": "up", "at": t, "rx": rx, "stage_max": stage_max}));
    }
}

/// Look Up asked of the pad's view (`quickLookWithEvent:`, the plan of round 5d, section 3, and its
/// choice L14), which the view passes nowhere: its `quicklook` line in `pad.jsonl`, and nothing sent.
/// No rule reads the line; it shows that the system asked. It is no activity for the idle clock, and
/// it holds nothing and lets nothing go. Main thread.
pub fn quicklook(event: &NSEvent) {
    let rx = now_ms();
    let t = event.timestamp() * 1000.0;
    let stroke = core::with(|core| core.pen.current()).map_or(-1, |s| s as i64);
    log::put("quicklook", fields! {"t" => t, "rx" => rx, "stroke" => stroke});
}
