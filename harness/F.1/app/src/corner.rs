//! The reckoning of a rehearsal's window that stands aside, in the words of harness/F.1/SESSION.md,
//! "A rehearsal's window stands aside": the corner, the bound, the corner rule, the fitted size, the
//! part of a frame that lies on an area, and `seen`. It makes no call on the system: `aside.rs`
//! reads AppKit's frames and gives them here, and `tests/logic.rs` takes this file in by its path.
//!
//! Every rectangle is in points, measured from the upper left of the main screen (the one with the
//! menu bar), `top` growing downward, as the form gives the frame's place.

/// The side, in points, of the square of the window that lies on the working area: the window's
/// upper right corner, at the working area's lower left corner.
pub const CORNER: f64 = 24.0;

/// The room, in points, left beyond the corner for the rounding of a frame to whole pixels.
pub const ROUNDING: f64 = 2.0;

/// The bound: a `seen` whose width or height is over it is over the bound, and the window is
/// refused.
pub const BOUND: f64 = CORNER + ROUNDING;

/// A rectangle in points, from the upper left of the main screen, `top` growing downward.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Rect {
    pub left: f64,
    pub top: f64,
    pub width: f64,
    pub height: f64,
}

/// The corner rule: the upper left of a window of `size` (its width and height) that puts only its
/// upper right corner, a square of [`CORNER`], on the working area `work`, at the area's lower left
/// corner. `left = work.left + 24 - w` and `top = work.top + work.height - 24`.
#[must_use]
pub fn corner(work: Rect, size: (f64, f64)) -> (f64, f64) {
    (work.left + CORNER - size.0, work.top + work.height - CORNER)
}

/// The frame of a window of `size` placed by the corner rule on the working area `work`.
#[must_use]
pub fn placed(work: Rect, size: (f64, f64)) -> Rect {
    let (left, top) = corner(work, size);
    Rect { left, top, width: size.0, height: size.1 }
}

/// The fitted size: the inner size the page had in a titled window whose content was asked to be
/// `wanted`, where a titled frame adds `adds` (its width and height) to its content and AppKit fitted
/// that frame to the working area `work`. Its width is the lesser of the wanted width and the area's
/// width less the added width, and its height likewise.
#[must_use]
pub fn fitted(wanted: (f64, f64), work: Rect, adds: (f64, f64)) -> (f64, f64) {
    (wanted.0.min(work.width - adds.0), wanted.1.min(work.height - adds.1))
}

/// The width and height of the part of `frame` that lies on `area`, 0 by 0 where they do not meet:
/// a frame that lies beside an area, level with it, has no part on it, however far the two run side
/// by side.
#[must_use]
pub fn part(frame: Rect, area: Rect) -> (f64, f64) {
    let side = |from: f64, length: f64, area_from: f64, area_length: f64| {
        ((from + length).min(area_from + area_length) - from.max(area_from)).max(0.0)
    };
    let width = side(frame.left, frame.width, area.left, area.width);
    let height = side(frame.top, frame.height, area.top, area.height);
    if width > 0.0 && height > 0.0 { (width, height) } else { (0.0, 0.0) }
}

/// Whether a `seen` is over the bound: its width or its height is over [`BOUND`].
#[must_use]
pub fn over(seen: (f64, f64)) -> bool {
    seen.0 > BOUND || seen.1 > BOUND
}

/// `seen`, as the form defines it in its one place: on the main screen, the part of `frame` that
/// lies on that screen's working area `work`; on each other attached screen, the part that lies on
/// that screen's whole frame (`others`); the largest of these parts by its area, a part that is over
/// the bound being taken before any that is not; 0 by 0 where the frame lies on none. So `seen` is
/// over the bound exactly where some part is, even a thin strip smaller than the corner.
#[must_use]
pub fn seen(frame: Rect, work: Rect, others: &[Rect]) -> (f64, f64) {
    std::iter::once(work).chain(others.iter().copied()).map(|area| part(frame, area)).fold((0.0, 0.0), |kept, found| {
        let rank = |p: (f64, f64)| (over(p), p.0 * p.1);
        if rank(found) > rank(kept) { found } else { kept }
    })
}
