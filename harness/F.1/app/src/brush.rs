//! The brush's width (round seven, N3; harness/F.1/SESSION.md, "The brush's width (N3)"): one pure
//! function over the points of one stroke, which the application calls for each point of the pen
//! in part 19, sends to the page with the touch and writes on the point's `brush` line. The page
//! draws what it is sent, and the reckoning writes the same rule again from the form's words and
//! counts the points where the two differ (`g_mismatch`).
//!
//! Pure: it uses the standard library alone, names nothing of the crate, has no `extern` and no
//! `unsafe`, and calls nothing, so that a test compiles it alone by its path, as `places.rs` is.
//!
//! For the points of one stroke in order, each with its time in ms, its place in mm of the pad and
//! its force or none, the rule is the form's, step by step:
//!
//! 1. `dt` is the time since the point before, counted as `BRUSH_STEP_CAP_MS` at most (the pad
//!    sends nothing while the finger is still, so after a pause the width picks up where it left
//!    off); the first point's is `BRUSH_FIRST_DT_MS`, and nothing is followed there.
//! 2. The raw share is `min(1, force / FORCE_FULL)`; a point with no force takes the last force
//!    the stroke had, and `BRUSH_NO_FORCE` where it has had none. The first point is read before
//!    the finger has settled: once a second point has come, it takes the second's raw share.
//! 3. `F` follows the raw share, `F += (1 - exp(-dt / tau)) (raw - F)`, with `tau` the rise where
//!    the raw share is above `F` and the fall where it is below; the fall is `BRUSH_FALL_MS` for
//!    ends that thin (`g`) and `BRUSH_FALL_FULL_MS` for ends that stay full (`g_full`). At the
//!    first point `F` is the raw share.
//! 4. `v` is the distance from the point before over the uncapped time between them, in mm/s (0
//!    at the first point and where that time is not above 0); `V` follows it with
//!    `BRUSH_SPEED_MS` over the capped `dt`, from 0; `S = min(1, V / BRUSH_FAST)`.
//! 5. `g = (0.4 + 0.6 F) (1 - 0.4 S)`.

/// `brush_step_cap_ms`: the longest time between two points that the rule counts.
pub const BRUSH_STEP_CAP_MS: f64 = 50.0;
/// The time counted for a stroke's first point, where nothing is followed.
pub const BRUSH_FIRST_DT_MS: f64 = 8.0;
/// `force_full`: the force, in the device's number, at which the raw share is whole.
pub const FORCE_FULL: f64 = 85.0;
/// `brush_no_force`: the raw share of a stroke that has had no force. A share, not a force.
pub const BRUSH_NO_FORCE: f64 = 0.6;
/// `brush_rise_ms`: how fast `F` follows a raw share above it.
pub const BRUSH_RISE_MS: f64 = 10.0;
/// `brush_fall_ms` for ends that thin, the owner's decision.
pub const BRUSH_FALL_MS: f64 = 10.0;
/// `brush_fall_ms` for ends that stay full, the other way the part can show.
pub const BRUSH_FALL_FULL_MS: f64 = 80.0;
/// `brush_speed_ms`: how fast `V` follows the speed.
pub const BRUSH_SPEED_MS: f64 = 30.0;
/// `brush_fast`, in mm/s: the speed at which the brush is thinned the most.
pub const BRUSH_FAST: f64 = 250.0;

/// One point of a stroke: its own time in ms, its place in mm of the pad, and its force in the
/// device's number, `None` for none.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Point {
    pub t: f64,
    pub x_mm: f64,
    pub y_mm: f64,
    pub force: Option<f64>,
}

/// The two widths of a point, each from 0 to 1 of a weight's range: `g` for ends that thin and
/// `g_full` for ends that stay full.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Width {
    pub g: f64,
    pub g_full: f64,
}

/// The raw share of a force.
fn share(force: f64) -> f64 {
    (force / FORCE_FULL).min(1.0)
}

/// `F` after one step toward the raw share, rising by `BRUSH_RISE_MS` and falling by `fall_ms`.
fn follow(f: f64, raw: f64, dt: f64, fall_ms: f64) -> f64 {
    let tau = if raw > f {
        BRUSH_RISE_MS
    } else if raw < f {
        fall_ms
    } else {
        return f;
    };
    f + (1.0 - (-dt / tau).exp()) * (raw - f)
}

/// The widths of the points of one stroke, in order: one for each point, none for none.
#[must_use]
pub fn widths(points: &[Point]) -> Vec<Width> {
    // Rule 2: the raw shares, a point with no force taking the last force the stroke had, and the
    // first point the second's once there is one.
    let mut last: Option<f64> = None;
    let mut raws: Vec<f64> = points
        .iter()
        .map(|point| {
            if point.force.is_some() {
                last = point.force;
            }
            last.map_or(BRUSH_NO_FORCE, share)
        })
        .collect();
    if raws.len() >= 2 {
        raws[0] = raws[1];
    }
    let mut out = Vec::with_capacity(points.len());
    let (mut thin, mut full, mut speed) = (0.0, 0.0, 0.0);
    for (index, point) in points.iter().enumerate() {
        let raw = raws[index];
        if index == 0 {
            // Nothing is followed at the first point, whose `dt` is BRUSH_FIRST_DT_MS.
            thin = raw;
            full = raw;
            speed = 0.0;
        } else {
            let before = points[index - 1];
            let gap = point.t - before.t;
            let dt = gap.min(BRUSH_STEP_CAP_MS);
            thin = follow(thin, raw, dt, BRUSH_FALL_MS);
            full = follow(full, raw, dt, BRUSH_FALL_FULL_MS);
            let v = if gap > 0.0 { (point.x_mm - before.x_mm).hypot(point.y_mm - before.y_mm) / gap * 1000.0 } else { 0.0 };
            speed += (1.0 - (-dt / BRUSH_SPEED_MS).exp()) * (v - speed);
        }
        let s = (speed / BRUSH_FAST).min(1.0);
        out.push(Width { g: (0.4 + 0.6 * thin) * (1.0 - 0.4 * s), g_full: (0.4 + 0.6 * full) * (1.0 - 0.4 * s) });
    }
    out
}
