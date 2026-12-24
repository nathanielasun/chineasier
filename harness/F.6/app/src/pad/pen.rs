//! Carried from harness/F.1/app/src/pen.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it: the two cases of file 03 section 4.1 that the map needs and F.1 did not,
//! the touch that stops resting (in `touch`) and the first scroll or magnify of a gesture
//! (`gesture`), and the set of resting touches that the first of them reads.
//!
//! Which touch is the pen, as file 03 section 4.1 picks it: the first touch that begins while
//! no pen is down, and is not resting, until it lifts or is cancelled. Any other touch begun
//! meanwhile is a stray. Where gestures are asked for (the map, and part 14), a second touch
//! that is not resting, begun while the pen is down, ends the pen's touch with `cancel`, is
//! not a stray, and no touch is the pen again until every finger has lifted. Two more cases end
//! the pen's touch so, with gestures alone: a touch that began resting and stops resting while
//! the pen is down, and the first `scroll` or `magnify` event of a gesture, whichever comes
//! first (file 03 section 4.1, "Two fingers, for the map").
//!
//! Pure; `tests/logic.rs` takes it in by path.

use std::collections::BTreeSet;

/// The phase of a touch as AppKit gives it.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Phase {
    Began,
    Moved,
    Ended,
    Cancelled,
}

/// What the rule says of one event of one touch.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Default)]
pub struct Verdict {
    /// The touch is the pen.
    pub pen: bool,
    /// The touch began while the pen was down and is noted as a stray.
    pub stray: bool,
    /// The pen's touch that this touch's beginning ends with `cancel` (gestures only).
    pub cancels: Option<u64>,
}

/// The state of the rule across touches.
#[derive(Debug, Default, Clone)]
pub struct Pen {
    pen: Option<u64>,
    /// After a second finger ended the pen, until every finger has lifted.
    held_off: bool,
    down: BTreeSet<u64>,
    strays: BTreeSet<u64>,
    /// The touches down that began resting and have not yet stopped resting.
    resting: BTreeSet<u64>,
}

impl Pen {
    /// The pen's touch, if one is down.
    #[must_use]
    pub fn current(&self) -> Option<u64> {
        self.pen
    }

    /// How many touches are down.
    #[must_use]
    pub fn down(&self) -> usize {
        self.down.len()
    }

    /// Takes one event of the touch `id` and says what it is.
    pub fn touch(&mut self, id: u64, phase: Phase, resting: bool, gestures: bool) -> Verdict {
        match phase {
            Phase::Began => {
                self.down.insert(id);
                if resting {
                    self.resting.insert(id);
                }
                match self.pen {
                    None if !self.held_off && !resting => {
                        self.pen = Some(id);
                        Verdict { pen: true, ..Verdict::default() }
                    }
                    None => Verdict::default(),
                    Some(pen) if gestures && !resting => {
                        self.pen = None;
                        self.held_off = true;
                        Verdict { cancels: Some(pen), ..Verdict::default() }
                    }
                    Some(_) => {
                        self.strays.insert(id);
                        Verdict { stray: true, ..Verdict::default() }
                    }
                }
            }
            Phase::Moved => {
                // A touch that began resting and stops resting while the pen is down ends the
                // pen's touch, as a second finger does, and holds every touch off until all have
                // lifted. It was noted as a stray where it began, and stays one.
                let stopped = !resting && self.resting.remove(&id);
                let cancels = match self.pen {
                    Some(pen) if stopped && gestures && pen != id => {
                        self.pen = None;
                        self.held_off = true;
                        Some(pen)
                    }
                    _ => None,
                };
                Verdict { pen: self.pen == Some(id), stray: self.strays.contains(&id), cancels }
            }
            Phase::Ended | Phase::Cancelled => {
                let verdict = Verdict {
                    pen: self.pen == Some(id),
                    stray: self.strays.remove(&id),
                    cancels: None,
                };
                if verdict.pen {
                    self.pen = None;
                }
                self.down.remove(&id);
                self.resting.remove(&id);
                if self.down.is_empty() {
                    self.held_off = false;
                }
                verdict
            }
        }
    }

    /// The first `scroll` or `magnify` event of a gesture, where gestures are asked for: ends the
    /// pen's touch, whose stroke it gives for its `cancel`, and holds every touch off until all
    /// have lifted. Where no touch is down, or the event is of momentum, it changes nothing: the
    /// coasting of a slide goes on after every finger has lifted, and a hold set then, with no
    /// touch left to lift and clear it, would make the next touch no pen.
    pub fn gesture(&mut self, in_momentum: bool) -> Option<u64> {
        if self.down.is_empty() || in_momentum {
            return None;
        }
        self.held_off = true;
        self.pen.take()
    }
}
