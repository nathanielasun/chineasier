//! What the main thread knows while a session runs: the native view, the touches that are
//! down and the stroke each belongs to, the rule of the pen, the choice in hand and the touch
//! asked for. AppKit's events and Tauri's commands both come on the main thread, so the core
//! lives there alone, in a `RefCell` of the thread. No call into AppKit or Tauri that could
//! send an event back is made while it is borrowed: a function that needs one takes what it
//! needs, lets the core go, and then calls.

use std::cell::RefCell;
use std::collections::BTreeSet;

use objc2::msg_send;
use objc2::rc::Retained;
use objc2::runtime::AnyObject;

use crate::pen::Pen;
use crate::places::Choosing;
use crate::view::PadView;

/// A touch asked for by the page, waiting for the touch that answers it.
#[derive(Debug, Clone)]
pub struct Asked {
    pub tag: String,
}

#[derive(Default)]
pub struct Core {
    pub view: Option<Retained<PadView>>,
    /// The live touches of the documented path: AppKit's identity of each, and its stroke.
    pub touches: Vec<(Retained<AnyObject>, u64)>,
    pub next_stroke: u64,
    pub pen: Pen,
    /// Whether gestures are asked for: the map and part 14 (file 03 section 4.1).
    pub gestures: bool,
    /// The strokes that the rule of the pen ended with `cancel`.
    pub cancelled_by_rule: BTreeSet<u64>,
    pub choosing: Option<Choosing>,
    pub asked: Option<Asked>,
    /// The documented device's size in mm, once a touch has said it.
    pub device_mm: Option<(f64, f64)>,
    /// Part 5: touches down that are not the pen, to note the palm's arrival once.
    pub others_down: BTreeSet<u64>,
    /// Whether a touch has arrived since write mode was entered.
    pub touched_since_entry: bool,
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

    /// A new stroke's number. A touch that AppKit did not give, a rehearsal's, has no identity
    /// to keep, and its player keeps its stroke itself.
    pub fn new_stroke(&mut self) -> u64 {
        let stroke = self.next_stroke;
        self.next_stroke += 1;
        stroke
    }
}

thread_local! {
    static CORE: RefCell<Core> = RefCell::new(Core { next_stroke: crate::clock::numbers_base(), ..Core::default() });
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
