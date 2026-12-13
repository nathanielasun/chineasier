//! Choosing by touch, decided from the pen's touches as file 07 section 4.3 has the core decide
//! it: touch, and the place under the finger lights; slide, and the light follows; lift, and
//! the lit place is chosen. A lift on nothing chooses nothing and is a choice withdrawn; a
//! cancelled touch chooses nothing; a touch begun before the page reported the target shown
//! chooses nothing and is no choice at all. Times run from that report to the touch's own
//! times (statements 11 to 13 of the brief).
//!
//! Positions are on the pad, from 0 to 1 from its lower left corner, as AppKit gives them: a
//! spot on the trackpad is the same spot on the stage. Pure; `tests/logic.rs` takes it in.

/// A named place: a rectangle on the pad.
#[derive(Debug, Clone, PartialEq)]
pub struct Place {
    pub name: String,
    pub x0: f64,
    pub y0: f64,
    pub x1: f64,
    pub y1: f64,
}

/// How the stage is laid out for a choice.
#[derive(Debug, Clone, PartialEq)]
pub enum Layout {
    /// Places that may not cover the whole pad: the ring, its rows, a paragraph's words.
    Places(Vec<Place>),
    /// Square tiles over the whole pad, `cols` across and `rows` down, named `c,r` from the
    /// top left; the last column and row may be cut by the pad's edge.
    Tiles { cols: u32, rows: u32, side_x: f64, side_y: f64 },
}

impl Layout {
    /// The place under a point of the pad, if any.
    #[must_use]
    pub fn at(&self, x: f64, y: f64) -> Option<String> {
        match self {
            Layout::Places(places) => places
                .iter()
                .find(|p| x >= p.x0 && x < p.x1 && y >= p.y0 && y < p.y1)
                .map(|p| p.name.clone()),
            Layout::Tiles { cols, rows, .. } => self
                .cell(x, y)
                .filter(|(c, r)| c < cols && r < rows)
                .map(|(c, r)| format!("{c},{r}")),
        }
    }

    fn cell(&self, x: f64, y: f64) -> Option<(u32, u32)> {
        let Layout::Tiles { side_x, side_y, .. } = self else {
            return None;
        };
        if !(0.0..=1.0).contains(&x) || !(0.0..=1.0).contains(&y) || *side_x <= 0.0 || *side_y <= 0.0 {
            return None;
        }
        let c = (x / side_x).floor() as u32;
        let r = ((1.0 - y) / side_y).floor() as u32;
        Some((c, r))
    }

    /// The distance in tiles between two tiles named `c,r`.
    #[must_use]
    pub fn tiles_apart(a: &str, b: &str) -> Option<f64> {
        let parse = |name: &str| -> Option<(f64, f64)> {
            let (c, r) = name.split_once(',')?;
            Some((c.parse().ok()?, r.parse().ok()?))
        };
        let (a, b) = (parse(a)?, parse(b)?);
        Some(((a.0 - b.0).powi(2) + (a.1 - b.1).powi(2)).sqrt())
    }
}

/// One event of the pen, with its own time and the moment the application had it, both in ms
/// on the application's clock.
#[derive(Debug, Clone, Copy, PartialEq)]
pub enum PenEvent {
    Down { stroke: u64, x: f64, y: f64, t: f64, rx: f64 },
    Move { stroke: u64, x: f64, y: f64 },
    Up { stroke: u64, x: f64, y: f64, t: f64 },
    Cancel { stroke: u64, t: f64 },
}

/// A choice made, as its `choice` line has it.
#[derive(Debug, Clone, PartialEq)]
pub struct Choice {
    pub target: String,
    /// Empty for a choice withdrawn or cancelled.
    pub chosen: String,
    pub first_on_target: bool,
    pub t_first_ms: f64,
    pub t_lift_ms: f64,
    /// How often the light moved to another place, or off every place, before the lift.
    pub crossed: u32,
    /// Whether the finger slid from one place to another before the lift.
    pub slid: bool,
    /// For tiles: the distance in tiles from where the finger landed to the target.
    pub off_tiles: Option<f64>,
    pub cancelled: bool,
}

#[derive(Debug, Clone)]
struct Held {
    stroke: u64,
    first: Option<String>,
    lit: Option<String>,
    t_down: f64,
    crossed: u32,
    slid: bool,
}

/// The choice in hand: its layout, its target, and when the page reported it shown.
#[derive(Debug, Clone)]
pub struct Choosing {
    pub layout: Layout,
    pub target: String,
    shown: Option<f64>,
    held: Option<Held>,
}

impl Choosing {
    #[must_use]
    pub fn new(layout: Layout, target: String) -> Self {
        Choosing { layout, target, shown: None, held: None }
    }

    /// The page reports the target shown, at `rx` on the application's clock.
    pub fn shown(&mut self, rx: f64) {
        self.shown = Some(rx);
        self.held = None;
    }

    /// When the page reported the target shown, while no choice has ended it.
    #[must_use]
    pub fn shown_at(&self) -> Option<f64> {
        self.shown
    }

    /// The place lit now, for drawing.
    #[must_use]
    pub fn lit(&self) -> Option<&str> {
        self.held.as_ref().and_then(|held| held.lit.as_deref())
    }

    /// Takes one event of the pen; gives the choice when the touch ends it. After a choice the
    /// page shows the next target and reports it again.
    pub fn event(&mut self, event: PenEvent) -> Option<Choice> {
        let shown = self.shown?;
        match event {
            PenEvent::Down { stroke, x, y, t, rx } => {
                if rx < shown {
                    return None;
                }
                let first = self.layout.at(x, y);
                self.held = Some(Held { stroke, lit: first.clone(), first, t_down: t, crossed: 0, slid: false });
                None
            }
            PenEvent::Move { stroke, x, y } => {
                let at = self.layout.at(x, y);
                if let Some(held) = self.held.as_mut().filter(|held| held.stroke == stroke)
                    && at != held.lit
                {
                    held.crossed += 1;
                    if at.is_some() && held.lit.is_some() {
                        held.slid = true;
                    }
                    held.lit = at;
                }
                None
            }
            PenEvent::Up { stroke, x, y, t } => {
                let held = self.held.take().filter(|held| held.stroke == stroke)?;
                let mut held = held;
                let at = self.layout.at(x, y);
                if at != held.lit {
                    held.crossed += 1;
                    if at.is_some() && held.lit.is_some() {
                        held.slid = true;
                    }
                    held.lit = at;
                }
                self.shown = None;
                Some(self.choice(&held, held.lit.clone().unwrap_or_default(), t, shown, false))
            }
            PenEvent::Cancel { stroke, t } => {
                let held = self.held.take().filter(|held| held.stroke == stroke)?;
                self.shown = None;
                Some(self.choice(&held, String::new(), t, shown, true))
            }
        }
    }

    fn choice(&self, held: &Held, chosen: String, t: f64, shown: f64, cancelled: bool) -> Choice {
        let off_tiles = match (&self.layout, &held.first) {
            (Layout::Tiles { .. }, Some(first)) => Layout::tiles_apart(first, &self.target),
            _ => None,
        };
        Choice {
            target: self.target.clone(),
            chosen,
            first_on_target: held.first.as_deref() == Some(self.target.as_str()),
            t_first_ms: held.t_down - shown,
            t_lift_ms: t - shown,
            crossed: held.crossed,
            slid: held.slid,
            off_tiles,
            cancelled,
        }
    }
}
