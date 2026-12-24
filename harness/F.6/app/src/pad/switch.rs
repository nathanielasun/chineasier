//! Carried whole from harness/F.1/app/src/switch.rs at commit 9517b3a (the plan of round 5b, section 5).
//!
//! The guarded switch of write mode: on or off, and nothing between (file 03 section 4.1, the
//! third trap). Turning it on parks the cursor at the centre of the native view, detaches it
//! and hides it; turning it off undoes the three in reverse. Hiding is counted by the system,
//! so the switch never hides twice and never shows what it did not hide: Escape and the loss
//! of focus can arrive together, and the second is then a no-op.
//!
//! Escape is the one exception to the no-op: it makes the attach every time it is pressed,
//! whatever the switch holds, since attaching is not counted by the system and an attach that
//! failed once may work the next time (R15 of the build's repair). The show is still made once
//! for each hide.
//!
//! The system's calls are behind [`System`], so that the logic is tried with them replaced.
//! This file makes no call of any kind; `tests/logic.rs` takes it in by path.

/// The calls the switch makes. In the application each is one call of the one function on
/// the cursor; in the tests each is recorded.
pub trait System {
    /// Moves the cursor to `(x, y)`, in points from the top left of the main display, with
    /// the suppression of local events after the move set to zero.
    fn park(&mut self, x: f64, y: f64) -> Result<(), String>;
    fn detach(&mut self) -> Result<(), String>;
    fn attach(&mut self) -> Result<(), String>;
    fn hide(&mut self) -> Result<(), String>;
    fn show(&mut self) -> Result<(), String>;
}

/// What a turn of the switch did.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Turned {
    /// It was off and is on: parked, detached and hidden.
    On,
    /// It was on already, and nothing was called.
    AlreadyOn,
    /// It was on and is off: shown and attached.
    Off,
    /// It was off already, and nothing was called.
    AlreadyOff,
    /// Escape, with the switch off already: the attach alone was made, and it worked.
    Attached,
    /// A call failed. Turning on, what had been done is undone and the switch stays off;
    /// turning off, the switch is off and the failures are listed.
    Failed(Vec<String>),
}

/// The switch. `on` is true only when all three steps were made.
#[derive(Debug, Default, Clone, PartialEq, Eq)]
pub struct Switch {
    on: bool,
    detached: bool,
    hidden: bool,
}

impl Switch {
    /// Off, with nothing done: the same as `Switch::default()`, for a `static`.
    #[must_use]
    pub const fn const_default() -> Self {
        Switch { on: false, detached: false, hidden: false }
    }

    #[must_use]
    pub fn is_on(&self) -> bool {
        self.on
    }

    /// Whether the cursor is detached and hidden by this switch now: (detached, hidden).
    #[must_use]
    pub fn state(&self) -> (bool, bool) {
        (self.detached, self.hidden)
    }

    /// Parks, detaches and hides, in that order. On a failure the steps made are undone in
    /// reverse and the switch stays off.
    pub fn turn_on(&mut self, system: &mut dyn System, x: f64, y: f64) -> Turned {
        if self.on {
            return Turned::AlreadyOn;
        }
        if let Err(error) = system.park(x, y) {
            return Turned::Failed(vec![format!("park: {error}")]);
        }
        if let Err(error) = system.detach() {
            return Turned::Failed(vec![format!("detach: {error}")]);
        }
        self.detached = true;
        if let Err(error) = system.hide() {
            let mut failures = vec![format!("hide: {error}")];
            match system.attach() {
                Ok(()) => self.detached = false,
                Err(error) => failures.push(format!("attach after a failed hide: {error}")),
            }
            return Turned::Failed(failures);
        }
        self.hidden = true;
        self.on = true;
        Turned::On
    }

    /// Shows and attaches, the reverse of turning on. The switch is off afterwards whatever
    /// the calls gave: a show is never made twice for one hide.
    pub fn turn_off(&mut self, system: &mut dyn System) -> Turned {
        if !self.on && !self.detached && !self.hidden {
            return Turned::AlreadyOff;
        }
        let mut failures = Vec::new();
        if self.hidden {
            if let Err(error) = system.show() {
                failures.push(format!("show: {error}"));
            }
            self.hidden = false;
        }
        if self.detached {
            if let Err(error) = system.attach() {
                failures.push(format!("attach: {error}"));
            }
            self.detached = false;
        }
        self.on = false;
        if failures.is_empty() { Turned::Off } else { Turned::Failed(failures) }
    }

    /// Whether the switch has anything to undo: on, or a detach or a hide of its own left
    /// over from a turn that failed.
    #[must_use]
    pub fn holds_anything(&self) -> bool {
        self.on || self.detached || self.hidden
    }

    /// Escape: shows what this switch hid, once, and attaches whatever the switch holds. With
    /// something to undo it gives what [`Switch::turn_off`] gives (`Off`, or `Failed`); with
    /// nothing, `Attached`, or `Failed` when that attach failed. The switch is off afterwards.
    pub fn escape(&mut self, system: &mut dyn System) -> Turned {
        let held = self.holds_anything();
        let mut failures = Vec::new();
        if self.hidden {
            if let Err(error) = system.show() {
                failures.push(format!("show: {error}"));
            }
            self.hidden = false;
        }
        if let Err(error) = system.attach() {
            failures.push(format!("attach: {error}"));
        }
        self.detached = false;
        self.on = false;
        match (failures.is_empty(), held) {
            (false, _) => Turned::Failed(failures),
            (true, true) => Turned::Off,
            (true, false) => Turned::Attached,
        }
    }

    /// While the switch is on, moves the cursor again to `(x, y)`: the first of the three
    /// steps done again, not the switch turned off and on (file 03 section 4.1, "When the
    /// window moves"). `None` while it is off, and nothing is called.
    pub fn repark(&mut self, system: &mut dyn System, x: f64, y: f64) -> Option<Result<(), String>> {
        self.on.then(|| system.park(x, y))
    }
}
