//! The brush's width (round seven, N3, as round eight's R1 to R5 changed it; harness/F.1/SESSION.md,
//! "The brush's width"): one pure function over the points of one stroke, which the application
//! calls for each point of the pen in part 19, sends to the page with the touch and writes on the
//! point's `brush` line. The page draws what it is sent, works the widths out again by the same
//! rule when the key F changes the force taken as full, and the reckoning writes the same rule
//! again from the form's words and counts the points where the logged widths differ from it
//! (`g_mismatch`).
//!
//! Pure: it uses the standard library alone, names nothing of the crate, has no `extern` and no
//! `unsafe`, and calls nothing, so that a test compiles it alone by its path, as `places.rs` is.
//!
//! For the points of one stroke in order, each with its time in ms, its place in mm of the pad,
//! its force or none, and the force taken as full when it came, the rule is the form's, step by
//! step:
//!
//! 1. `dt` is the time since the point before, counted as `BRUSH_STEP_CAP_MS` at most (the pad
//!    sends nothing while the finger is still, so after a pause the width picks up where it left
//!    off); the first point's is `BRUSH_FIRST_DT_MS`, and nothing is followed there.
//! 2. The raw share is `min(1, force / full)` with the point's own `full`; a point with no force
//!    takes the last force the stroke had, over its own `full`, and `BRUSH_NO_FORCE` where the
//!    stroke has had none. The first point is read before the finger has settled: once a second
//!    point has come, it takes the second's raw share.
//! 3. `F` follows the raw share, `F += (1 - exp(-dt / tau)) (raw - F)`, with `tau` the rise where
//!    the raw share is above `F` and the fall where it is below; the fall is `BRUSH_FALL_MS` for
//!    ends that thin (`g`) and `BRUSH_FALL_FULL_MS` for ends that stay full (`g_full`). At the
//!    first point `F` is the raw share.
//! 4. `v` is the distance from the point before over the uncapped time between them, in mm/s (0
//!    at the first point and where that time is not above 0); `V` follows it with
//!    `BRUSH_SPEED_MS` over the capped `dt`, from 0; `S = min(1, V / BRUSH_FAST)`.
//! 5. `g = F^BRUSH_GAMMA (1 - 0.4 S)`: no floor, so a touch with no force is a `g` of 0.
//! 6. The width in mm of the pad is [`width_mm`]: `BRUSH_HAIR_MM + (hi - BRUSH_HAIR_MM) g` for a
//!    weight's greatest width `hi`, so that a `g` of 0 is a hair and a `g` of 1 is `hi`.

/// `brush_step_cap_ms`: the longest time between two points that the rule counts.
pub const BRUSH_STEP_CAP_MS: f64 = 50.0;
/// The time counted for a stroke's first point, where nothing is followed.
pub const BRUSH_FIRST_DT_MS: f64 = 8.0;
/// `force_full` as part 19 starts: the force, in the device's number, at which the raw share is
/// whole. The key F steps it through `FORCE_FULLS`, from here to 200 at its first press (round
/// eight's second pass, R11: the owner's ordinary force with the brush was 111 at the median).
pub const FORCE_FULL: f64 = 120.0;
/// The three values of the force taken as full, in the order of the key F (round eight, R2).
pub const FORCE_FULLS: [f64; 3] = [120.0, 200.0, 320.0];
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
/// The power that the followed force share is raised to, so that light pressure already shows.
pub const BRUSH_GAMMA: f64 = 0.7;
/// The width in mm of the pad of a touch with no force, in every weight: a hair.
pub const BRUSH_HAIR_MM: f64 = 0.15;
/// The greatest width in mm of the pad of the weights 1, 2 and 3 (the keys 1, 2, 3; 2 is the start).
pub const WEIGHT_HI_MM: [f64; 3] = [2.9, 3.8, 5.0];

/// One point of a stroke: its own time in ms, its place in mm of the pad, its force in the
/// device's number, `None` for none, and the force taken as full when it came.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Point {
    pub t: f64,
    pub x_mm: f64,
    pub y_mm: f64,
    pub force: Option<f64>,
    pub full: f64,
}

/// The two widths of a point, each from 0 to 1 of the way from the hair to a weight's greatest
/// width: `g` for ends that thin and `g_full` for ends that stay full.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Width {
    pub g: f64,
    pub g_full: f64,
}

/// The raw share of a force over the force taken as full.
fn share(force: f64, full: f64) -> f64 {
    (force / full).min(1.0)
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
    // Rule 2: the raw shares, a point with no force taking the last force the stroke had over its
    // own `full`, and the first point the second's once there is one.
    let mut last: Option<f64> = None;
    let mut raws: Vec<f64> = points
        .iter()
        .map(|point| {
            if point.force.is_some() {
                last = point.force;
            }
            last.map_or(BRUSH_NO_FORCE, |force| share(force, point.full))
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
        let slow = 1.0 - 0.4 * (speed / BRUSH_FAST).min(1.0);
        out.push(Width { g: thin.powf(BRUSH_GAMMA) * slow, g_full: full.powf(BRUSH_GAMMA) * slow });
    }
    out
}

/// A width in mm of the pad: `BRUSH_HAIR_MM + (hi_mm - BRUSH_HAIR_MM) g`, for a weight whose
/// greatest width is `hi_mm` and a `g` or `g_full` of [`widths`].
#[must_use]
pub fn width_mm(hi_mm: f64, g: f64) -> f64 {
    BRUSH_HAIR_MM + (hi_mm - BRUSH_HAIR_MM) * g
}
