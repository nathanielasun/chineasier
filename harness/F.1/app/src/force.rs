//! A force for each point of the pen in part 19, the brush (round seven, N2), and the brush's two
//! widths for it (`brush.rs`, N3).
//!
//! The reader of the private framework already takes one contact of each scan for the pen: the
//! one nearest the documented pen, which its `contact` line marks with `role` `pen`
//! (`reader.rs`). Each scan leaves that contact here, with the time the scan was received
//! ([`scan`]); the documented path, on the main thread, reads it once at each touch of the pen
//! ([`point`]), at the moment the touch is sent to the page. The two threads meet only in
//! [`LATEST`], a lock held for a copy and never across a call of the system: the reader replaces
//! the value, the touch copies it.
//!
//! While part 19 has the reader running, every touch message of the pen (`down`, `move`, `up`) is
//! a point: it is given the pressure of that contact when the scan was received no more than
//! `FORCE_AGE_MS` before the touch and the contact lies within `FORCE_DIST_MM` of it, and no force
//! otherwise. A scan that comes late leaves the contact of the scan before, which is then older,
//! and once it is older than `FORCE_AGE_MS` the point has no force, and the rule of the width
//! carries the stroke's last force on (`brush.rs`, rule 2). Nothing waits for a scan.
//!
//! Each point has a line `brush` in the log, with the touch's `t` and `rx`; the line of a stroke's
//! first point is written once the second point has come (or at the stroke's end where none does),
//! with the widths the whole stroke gives it, since the first point takes the second's share. The
//! touch message gains `force`, `g` and `g_full`, and at a stroke's second point `g0` and `g0_full`,
//! the first point's widths as they now stand, so that the page draws the first point again.
//!
//! Each point is given the force taken as full that stands when it comes (round eight, R2), which
//! the page sets with the key F ([`set_full`]), and its `brush` line carries it as `full`.
//! Main thread, but for [`scan`] and [`forget`].

use std::sync::Mutex;

use serde_json::{Map, Value};

use crate::brush::{self, Point};
use crate::fields;
use crate::log;
use crate::pen::Phase;

/// The part that draws the brush.
pub const PART: i64 = 19;
/// A point has a force only from a scan received no more than this long before the touch (N2).
pub const FORCE_AGE_MS: f64 = 30.0;
/// and from a contact that lies within this distance of the touch, in mm (N2).
pub const FORCE_DIST_MM: f64 = 5.0;

/// A scan's pen contact as (x, y, pressure): x and y from 0 to 1 from the lower left, as the
/// `contact` line has them, and the pressure the float at byte 52.
pub type Contact = (f64, f64, f64);

/// The private path's latest scan: when it was received, on the application's clock, and its
/// pen's contact, if it had one.
static LATEST: Mutex<Option<(f64, Option<Contact>)>> = Mutex::new(None);

/// The pen's stroke in hand in part 19: its number, its points so far, and the line of its first
/// point while that waits for the second.
struct Stroke {
    id: u64,
    points: Vec<Point>,
    first: Option<Map<String, Value>>,
}

static STROKE: Mutex<Option<Stroke>> = Mutex::new(None);

/// The force taken as full that stands (round eight, R2): `brush::FORCE_FULL` until the page says
/// otherwise, at the part's beginning and at each press of the key F. Each point is given the value
/// that stands when it comes.
static FULL: Mutex<f64> = Mutex::new(brush::FORCE_FULL);

/// The page set the force taken as full: the points that come after are given it. A value that is
/// no number above 0 is not taken. Main thread.
pub fn set_full(full: f64) {
    if full.is_finite()
        && full > 0.0
        && let Ok(mut held) = FULL.lock()
    {
        *held = full;
    }
}

/// The reader received a scan at `rx`, and took `pen` for the pen's contact, or none. The
/// reader's thread.
pub fn scan(rx: f64, pen: Option<Contact>) {
    if let Ok(mut latest) = LATEST.lock() {
        *latest = Some((rx, pen));
    }
}

/// The reader started or stopped: no scan of before is in reach of a touch after.
pub fn forget() {
    if let Ok(mut latest) = LATEST.lock() {
        *latest = None;
    }
}

/// Whether a touch of the pen is a point of the brush now: in part 19, while the reader runs.
#[must_use]
pub fn drawing() -> bool {
    log::part().0 == PART && crate::reader::running()
}

/// The pen's stroke `stroke` ended without a point of its own (a `cancel`): its first point's
/// line, if it still waits, is written with the widths of the points it has.
pub fn end(stroke: u64) {
    let held = STROKE.lock().ok().and_then(|mut held| held.take_if(|s| s.id == stroke));
    if let Some(line) = held.and_then(first_line) {
        log::put("brush", line);
    }
}

/// The line of a stroke's first point that still waits for the second, with the widths of the
/// points the stroke has: those of its first point alone.
fn first_line(stroke: Stroke) -> Option<Map<String, Value>> {
    let mut line = stroke.first?;
    if let Some(width) = brush::widths(&stroke.points).first() {
        line.insert("g".into(), Value::from(width.g));
        line.insert("g_full".into(), Value::from(width.g_full));
    }
    Some(line)
}

/// One touch of the pen in part 19 (`down`, `move` or `up`), at the moment it is sent to the page:
/// its force from the reader's latest scan, its `brush` line, and the fields that the touch message
/// gains. `device_mm` is the documented device's size. Main thread.
#[must_use]
pub fn point(stroke: u64, phase: Phase, t: f64, rx: f64, (x, y): (f64, f64), device_mm: (f64, f64)) -> Map<String, Value> {
    let latest = LATEST.lock().ok().and_then(|latest| *latest);
    // The age and distance of the pen's contact of the latest scan; -1 for both where the latest
    // scan had none, or there is none.
    let (force, age_ms, dist_mm) = match latest {
        Some((scan_rx, Some((cx, cy, pressure)))) => {
            let age = rx - scan_rx;
            let dist = ((cx - x) * device_mm.0).hypot((cy - y) * device_mm.1);
            let force = (age <= FORCE_AGE_MS && dist <= FORCE_DIST_MM).then_some(pressure);
            (force, age, dist)
        }
        _ => (None, -1.0, -1.0),
    };
    let full = FULL.lock().map_or(brush::FORCE_FULL, |held| *held);
    let here = Point { t, x_mm: x * device_mm.0, y_mm: y * device_mm.1, force, full };
    let mut lines = Vec::new();
    let mut held = STROKE.lock().unwrap_or_else(std::sync::PoisonError::into_inner);
    // A stroke not ended (its touch forgotten at an end of write mode) gives way to the next, and
    // a touch whose stroke began before part 19 begins one here.
    if (held.as_ref().is_some_and(|s| s.id != stroke) || phase == Phase::Began)
        && let Some(line) = held.take().and_then(first_line)
    {
        lines.push(line);
    }
    let current = held.get_or_insert_with(|| Stroke { id: stroke, points: Vec::new(), first: None });
    current.points.push(here);
    let widths = brush::widths(&current.points);
    let index = current.points.len() - 1;
    let width = widths[index];
    let mut line = fields! {
        "t" => t, "rx" => rx, "stroke" => stroke, "x" => x, "y" => y,
        "force" => force.unwrap_or(-1.0), "age_ms" => age_ms, "dist_mm" => dist_mm, "full" => full,
    };
    let mut message = fields! {"force" => force.unwrap_or(-1.0), "g" => width.g, "g_full" => width.g_full};
    if index == 0 && phase != Phase::Ended {
        current.first = Some(line);
    } else {
        if index == 1
            && let Some(mut first) = current.first.take()
        {
            first.insert("g".into(), Value::from(widths[0].g));
            first.insert("g_full".into(), Value::from(widths[0].g_full));
            lines.push(first);
            message.insert("g0".into(), Value::from(widths[0].g));
            message.insert("g0_full".into(), Value::from(widths[0].g_full));
        }
        line.insert("g".into(), Value::from(width.g));
        line.insert("g_full".into(), Value::from(width.g_full));
        lines.push(line);
    }
    if phase == Phase::Ended {
        *held = None;
    }
    drop(held);
    for line in lines {
        log::put("brush", line);
    }
    message
}
