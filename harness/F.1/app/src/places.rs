//! Choosing by touch, decided from the pen's touches as file 07 section 4.3 has the core decide
//! it: touch, and the place under the finger lights; slide, and the light follows; lift, and
//! the lit place is chosen. A lift on nothing chooses nothing and is a choice withdrawn; a
//! cancelled touch chooses nothing; a touch begun before the page reported the target shown, or
//! less than `EARLY_MS` after, chooses nothing and is no choice at all: it is an early touch, a
//! second tap at the step before (W6 of the build's fifth round), and the target stays shown.
//! Times run from that report to the touch's own times (statements 11 to 13 of the brief).
//!
//! Positions are on the pad, from 0 to 1 from its lower left corner, as AppKit gives them: a
//! spot on the trackpad is the same spot on the stage. A place that reaches the pad's edge holds
//! the edge, since the pad reports a touch on its rim at 0 or 1 (W6). Pure; `tests/logic.rs`
//! takes it in.

/// A touch that begins less than this long after the target was shown is no choice (W6). A
/// rehearsal, whose player needs no pause, gives a shorter one (`with_early_ms`).
pub const EARLY_MS: f64 = 300.0;
/// How near a side of a place must be to the pad's edge to be taken as reaching it: the page
/// gives places as fractions of its stage, which may fall a rounding short of 0 or 1.
const EDGE: f64 = 1e-9;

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

/// Whether `v` lies in the span from `low` to `high` of one axis of the pad: from `low` and up
/// to `high` but not at it, except that a side that reaches the pad's edge holds the edge.
fn within(v: f64, low: f64, high: f64) -> bool {
    let from = v >= low || (low <= EDGE && v >= 0.0);
    let to = v < high || (high >= 1.0 - EDGE && v <= 1.0);
    from && to
}

impl Layout {
    /// The place under a point of the pad, if any.
    #[must_use]
    pub fn at(&self, x: f64, y: f64) -> Option<String> {
        match self {
            Layout::Places(places) => places
                .iter()
                .find(|p| within(x, p.x0, p.x1) && within(y, p.y0, p.y1))
                .map(|p| p.name.clone()),
            Layout::Tiles { cols, rows, .. } => self.cell(x, y).and_then(|(c, r)| {
                // Where the grid ends on the pad's right edge or its bottom edge, the last column or
                // row holds that edge.
                let c = if c == *cols && *cols > 0 && x >= 1.0 - EDGE { c - 1 } else { c };
                let r = if r == *rows && *rows > 0 && y <= EDGE { r - 1 } else { r };
                (c < *cols && r < *rows).then(|| format!("{c},{r}"))
            }),
        }
    }

    /// The centre of the place named, on the pad; for a tile, the centre of the whole tile.
    #[must_use]
    pub fn centre(&self, name: &str) -> Option<(f64, f64)> {
        match self {
            Layout::Places(places) => {
                places.iter().find(|p| p.name == name).map(|p| ((p.x0 + p.x1) / 2.0, (p.y0 + p.y1) / 2.0))
            }
            Layout::Tiles { side_x, side_y, .. } => {
                let (c, r) = name.split_once(',')?;
                let (c, r) = (c.parse::<f64>().ok()?, r.parse::<f64>().ok()?);
                Some(((c + 0.5) * side_x, 1.0 - (r + 0.5) * side_y))
            }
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
    /// Where the touch began and where it lifted, on the pad (W6); a cancelled touch has no lift.
    pub first_at: (f64, f64),
    pub lift_at: Option<(f64, f64)>,
}

#[derive(Debug, Clone)]
struct Held {
    stroke: u64,
    first_at: (f64, f64),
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
    /// The early touch that the last event began, until it is taken (`take_early`).
    early: Option<u64>,
    early_ms: f64,
}

impl Choosing {
    #[must_use]
    pub fn new(layout: Layout, target: String) -> Self {
        Choosing { layout, target, shown: None, held: None, early: None, early_ms: EARLY_MS }
    }

    /// The same, with a touch early under `ms` in place of `EARLY_MS`.
    #[must_use]
    pub fn with_early_ms(mut self, ms: f64) -> Self {
        self.early_ms = ms;
        self
    }

    /// The page reports the target shown, at `rx` on the application's clock.
    pub fn shown(&mut self, rx: f64) {
        self.shown = Some(rx);
        self.held = None;
    }

    /// The same, where `pen` is the pen's touch if one is down at the report. A finger already
    /// down when the target is reported is too soon, as one set down under `early_ms` after it (X6
    /// of the build's fifth round): it makes no choice and gets no light, since its touch began
    /// before the report and none is held, and it is taken as an early touch (`take_early`).
    pub fn shown_while(&mut self, rx: f64, pen: Option<u64>) {
        self.shown(rx);
        self.early = pen;
    }

    /// The stroke of a touch that began too early to be a choice, once, after the event that
    /// began it; the application writes an `early_touch` event for it.
    pub fn take_early(&mut self) -> Option<u64> {
        self.early.take()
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
                if rx - shown < self.early_ms {
                    self.early = Some(stroke);
                    return None;
                }
                let first = self.layout.at(x, y);
                self.held = Some(Held { stroke, first_at: (x, y), lit: first.clone(), first, t_down: t, crossed: 0, slid: false });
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
                // The lift of a touch that is not the one held, an early touch's, leaves the held
                // one as it is.
                if self.held.as_ref().is_none_or(|held| held.stroke != stroke) {
                    return None;
                }
                let mut held = self.held.take()?;
                let at = self.layout.at(x, y);
                if at != held.lit {
                    held.crossed += 1;
                    if at.is_some() && held.lit.is_some() {
                        held.slid = true;
                    }
                    held.lit = at;
                }
                self.shown = None;
                Some(self.choice(&held, held.lit.clone().unwrap_or_default(), t, shown, Some((x, y))))
            }
            PenEvent::Cancel { stroke, t } => {
                if self.held.as_ref().is_none_or(|held| held.stroke != stroke) {
                    return None;
                }
                let held = self.held.take()?;
                self.shown = None;
                Some(self.choice(&held, String::new(), t, shown, None))
            }
        }
    }

    /// The choice that a lift at `lift_at` ends, or a cancel where there is no lift.
    fn choice(&self, held: &Held, chosen: String, t: f64, shown: f64, lift_at: Option<(f64, f64)>) -> Choice {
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
            cancelled: lift_at.is_none(),
            first_at: held.first_at,
            lift_at,
        }
    }
}
