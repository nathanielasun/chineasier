//! Which touch is the pen, as file 03 section 4.1 picks it: the first touch that begins while
//! no pen is down, and is not resting, until it lifts or is cancelled. Any other touch begun
//! meanwhile is a stray. Where gestures are asked for (the map, and part 14), a second touch
//! that is not resting, begun while the pen is down, ends the pen's touch with `cancel`, is
//! not a stray, and no touch is the pen again until every finger has lifted.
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
            Phase::Moved => Verdict {
                pen: self.pen == Some(id),
                stray: self.strays.contains(&id),
                cancels: None,
            },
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
                if self.down.is_empty() {
                    self.held_off = false;
                }
                verdict
            }
        }
    }
}
