//! Carried from harness/F.1/app/src/core.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it: the choice in hand (`places::Choosing`), the touch asked for (`Asked`) and
//! the strokes cancelled by the rule are cut, since file 08 section 4.8 gives the map's
//! selection to the web view; each live touch keeps its last position and whether it rests, for
//! the point of a pinch; and gestures are asked for from the start, since the map asks for them
//! and F.6 has no lesson. Round 5d (the plan of round 5d, section 3) adds the time of the last
//! pressure line and the greatest stage since the last click's down, which `capture.rs` sets and
//! reads for the kind of a click and for its up.
//!
//! What the main thread knows while a session runs: the native view, the touches that are
//! down and the stroke each belongs to, and the rule of the pen. AppKit's events and Tauri's
//! commands both come on the main thread, so the core lives there alone, in a `RefCell` of the
//! thread. No call into AppKit or Tauri that could send an event back is made while it is
//! borrowed: a function that needs one takes what it needs, lets the core go, and then calls.

use std::cell::RefCell;
use std::collections::BTreeMap;

use objc2::msg_send;
use objc2::rc::Retained;
use objc2::runtime::AnyObject;

use crate::pen::Pen;
use crate::view::PadView;

/// Where a live touch was last, 0 to 1 from the pad's lower left as AppKit gives it, and whether
/// it rested there.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Live {
    pub x: f64,
    pub y: f64,
    pub resting: bool,
}

#[derive(Default)]
pub struct Core {
    pub view: Option<Retained<PadView>>,
    /// The live touches of the documented path: AppKit's identity of each, and its stroke.
    pub touches: Vec<(Retained<AnyObject>, u64)>,
    /// Every live touch by its stroke, the documented path's and the played ones alike.
    pub live: BTreeMap<u64, Live>,
    pub next_stroke: u64,
    pub pen: Pen,
    /// Whether gestures are asked for (file 03 section 4.1): always, for the map.
    pub gestures: bool,
    /// The documented device's size in mm, once a touch has said it.
    pub device_mm: Option<(f64, f64)>,
    /// Whether a touch has arrived since write mode was entered.
    pub touched_since_entry: bool,
    /// The `t` of the last pressure line of the session, on the application's clock, or none before
    /// the first (round 5d): `capture::take_pressure` sets it, and a click's down reads its age.
    pub last_pressure_t: Option<f64>,
    /// The greatest stage among the pressure lines since the last click's down, or none where none
    /// has come since it (round 5d): a down empties it, `capture::take_pressure` raises it, and an
    /// up reads it, as 1 where it is none.
    pub stage_max: Option<isize>,
}

impl Core {
    /// The stroke of the live touch whose identity AppKit gives, a new one where the identity
    /// is not among the live touches.
    pub fn stroke_of(&mut self, identity: &Retained<AnyObject>) -> u64 {
        let found = self.touches.iter().position(|(known, _)| {
            // SAFETY: `isEqual:` takes any object and gives a BOOL.
            unsafe { msg_send![&**known, isEqual: &**identity] }
        });
        match found {
            Some(index) => self.touches[index].1,
            None => {
                let stroke = self.new_stroke();
                self.touches.push((identity.clone(), stroke));
                stroke
            }
        }
    }

    /// A new stroke's number. A touch that AppKit did not give, a played one, has no identity
    /// to keep, and its player keeps its stroke itself.
    pub fn new_stroke(&mut self) -> u64 {
        let stroke = self.next_stroke;
        self.next_stroke += 1;
        stroke
    }

    /// The point midway between the two live touches that do not rest, where there are two.
    #[must_use]
    pub fn between_two(&self) -> Option<(f64, f64)> {
        let mut moving = self.live.values().filter(|touch| !touch.resting);
        match (moving.next(), moving.next(), moving.next()) {
            (Some(a), Some(b), None) => Some(((a.x + b.x) / 2.0, (a.y + b.y) / 2.0)),
            _ => None,
        }
    }
}

thread_local! {
    static CORE: RefCell<Core> =
        RefCell::new(Core { next_stroke: crate::clock::numbers_base(), gestures: true, ..Core::default() });
}

/// Runs `work` with the core borrowed. Never nest it.
pub fn with<T>(work: impl FnOnce(&mut Core) -> T) -> T {
    CORE.with(|core| work(&mut core.borrow_mut()))
}

/// The native view, if it is made.
#[must_use]
pub fn view() -> Option<Retained<PadView>> {
    with(|core| core.view.clone())
}
