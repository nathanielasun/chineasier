//! Tests of the brush's width rule (`harness/F.1/app/src/brush.rs`), taken in by its path as `places_rim.rs` takes in
//! `places.rs`, and compiled and run by `test_brush.py` with `rustc --test` alone: brush.rs is pure (std only, no
//! `crate::`), so this executable links no call on the cursor and nothing of AppKit.
//!
//! The rule is the one of `harness/F.1/SESSION.md`, "The brush's width (N3)", word for word. Every number below is worked
//! out by hand there and written here as a literal, to nine places; the test allows 1e-8.

#![allow(dead_code)]

#[path = "../../../../harness/F.1/app/src/brush.rs"]
mod brush;

use brush::{Point, Width, widths};

fn p(t: f64, x_mm: f64, y_mm: f64, force: Option<f64>) -> Point {
    Point { t, x_mm, y_mm, force }
}

fn close(got: &[Width], want: &[(f64, f64)]) {
    assert_eq!(got.len(), want.len(), "one width for each point: {got:?}");
    for (i, (w, (g, g_full))) in got.iter().zip(want).enumerate() {
        assert!((w.g - g).abs() < 1e-8, "g at point {i}: got {} want {g}", w.g);
        assert!((w.g_full - g_full).abs() < 1e-8, "g_full at point {i}: got {} want {g_full}", w.g_full);
    }
}

/// The stroke of the form's worked table: a rise, a fall at the lift, a pause of 100 ms (over the 50 ms cap), two points
/// with no force, a force above `force_full`, and a fast piece (375 mm/s) that moves in both axes.
fn worked() -> Vec<Point> {
    vec![
        p(0.0, 10.0, 20.0, Some(8.5)),
        p(10.0, 10.5, 20.0, Some(51.0)),
        p(20.0, 11.5, 20.0, Some(85.0)),
        p(30.0, 12.5, 20.0, Some(170.0)),
        p(40.0, 14.75, 23.0, None),
        p(50.0, 17.0, 26.0, Some(25.5)),
        p(150.0, 18.0, 26.0, Some(17.0)),
        p(160.0, 18.5, 26.0, None),
        p(170.0, 19.0, 26.0, Some(8.5)),
    ]
}

const WORKED: [(f64, f64); 9] = [
    (0.760000000, 0.760000000),
    (0.742765104, 0.742765104),
    (0.855543902, 0.855543902),
    (0.880930138, 0.880930138),
    (0.756641535, 0.756641535),
    (0.483409209, 0.622444020),
    (0.481371631, 0.687660611),
    (0.480073103, 0.662615496),
    (0.444475842, 0.634160022),
];

#[test]
fn the_constants_are_the_briefs() {
    // Wrong reading caught: a value of the brief written otherwise (the first sitting's 977 for `force_full`, 300 for
    // `brush_fast`, the thin ends' 10 ms given to both ways).
    assert_eq!(brush::BRUSH_STEP_CAP_MS, 50.0);
    assert_eq!(brush::BRUSH_FIRST_DT_MS, 8.0);
    assert_eq!(brush::FORCE_FULL, 85.0);
    assert_eq!(brush::BRUSH_NO_FORCE, 0.6);
    assert_eq!(brush::BRUSH_RISE_MS, 10.0);
    assert_eq!(brush::BRUSH_FALL_MS, 10.0);
    assert_eq!(brush::BRUSH_FALL_FULL_MS, 80.0);
    assert_eq!(brush::BRUSH_SPEED_MS, 30.0);
    assert_eq!(brush::BRUSH_FAST, 250.0);
}

#[test]
fn the_worked_stroke_gives_g_and_g_full_at_every_point() {
    // The form's table, point for point. Wrong readings caught, each at the points it spoils: the first point left at its
    // own share (0.1: point 0 and every F after it); a point with no force read as 0.6 and not as the last force (point
    // 4); a force above `force_full` not cut at 1 (points 3 and 4); the pause not cut at 50 ms (point 6); the speed taken
    // over the capped time (point 6: 20 mm/s and not 10); the distance taken in one axis (points 4 and 5); the fall at
    // 80 ms in `g` or at 10 ms in `g_full`.
    close(&widths(&worked()), &WORKED);
}

#[test]
fn an_empty_stroke_has_no_widths() {
    assert!(widths(&[]).is_empty());
}

#[test]
fn a_stroke_of_one_point_has_its_own_share_and_no_speed() {
    // Wrong reading caught: the first point read as 0.6 whatever its force, or its force over `force_full` not cut.
    // 42.5 is half of 85: 0.4 + 0.6 x 0.5 = 0.7. 8.5 is a tenth: 0.46. 170 is two: cut to 1.0. No force: 0.4 + 0.36.
    close(&widths(&[p(0.0, 5.0, 5.0, Some(42.5))]), &[(0.7, 0.7)]);
    close(&widths(&[p(0.0, 5.0, 5.0, Some(8.5))]), &[(0.46, 0.46)]);
    close(&widths(&[p(0.0, 5.0, 5.0, Some(170.0))]), &[(1.0, 1.0)]);
    close(&widths(&[p(0.0, 5.0, 5.0, None)]), &[(0.76, 0.76)]);
}

#[test]
fn the_first_point_takes_the_share_of_the_second_when_it_arrives() {
    // Wrong reading caught: the first point left at its own share. Force 8.5 then 85: the first point is read as 1.0
    // (g 1.0); the second is full too, and 1 mm in 10 ms is 100 mm/s: V = (1 - e^(-1/3)) x 100 = 28.35, S = V / 250,
    // g = 1 - 0.4 S = 0.954645010.
    close(&widths(&[p(0.0, 0.0, 0.0, Some(8.5)), p(10.0, 1.0, 0.0, Some(85.0))]), &[(1.0, 1.0), (0.954645010, 0.954645010)]);
    // No force at the first point and 17 (0.2) at the second: the first is read as 0.2 and not as 0.6.
    close(&widths(&[p(0.0, 0.0, 0.0, None), p(10.0, 0.0, 0.0, Some(17.0))]), &[(0.52, 0.52), (0.52, 0.52)]);
}

#[test]
fn from_the_second_point_on_a_stroke_so_far_gives_the_widths_of_the_whole_stroke() {
    // The page draws as the points come: the widths of the points so far are those of the points to come, from the second
    // point on, and the first point's own share holds until the second arrives (the prefix of one: 0.46, then 0.76).
    // Wrong reading caught: a look ahead beyond the first point.
    let all = widths(&worked());
    for count in 2..=worked().len() {
        let prefix = widths(&worked()[..count]);
        for i in 0..count {
            assert!((prefix[i].g - all[i].g).abs() < 1e-12, "g at {i} of the first {count}");
            assert!((prefix[i].g_full - all[i].g_full).abs() < 1e-12, "g_full at {i} of the first {count}");
        }
    }
    close(&widths(&worked()[..1]), &[(0.46, 0.46)]);
}

#[test]
fn a_pause_over_the_cap_counts_as_the_cap_for_the_width_and_the_filters() {
    // Three points still in place (no speed), force 85, 85, then 17 after 40, 50, 60 and 1000 ms. The fall of the third
    // is followed over the gap cut at 50 ms: 50, 60 and 1000 give one answer, 40 another. Wrong reading caught: the gap
    // not cut (a fall of 1000 ms would be complete: g 0.52 and g_full 0.5200...), or cut at another figure.
    let still = |gap: f64| widths(&[p(0.0, 0.0, 0.0, Some(85.0)), p(10.0, 0.0, 0.0, Some(85.0)), p(10.0 + gap, 0.0, 0.0, Some(17.0))]);
    close(&still(40.0), &[(1.0, 1.0), (1.0, 1.0), (0.528791507, 0.811134717)]);
    close(&still(50.0), &[(1.0, 1.0), (1.0, 1.0), (0.523234215, 0.776925486)]);
    close(&still(60.0), &[(1.0, 1.0), (1.0, 1.0), (0.523234215, 0.776925486)]);
    close(&still(1000.0), &[(1.0, 1.0), (1.0, 1.0), (0.523234215, 0.776925486)]);
}

#[test]
fn the_speed_over_a_pause_is_the_distance_over_the_whole_time() {
    // The second point is 1000 ms after the first, 5 mm away: 5 mm/s over the uncapped time (a speed of 100 mm/s over the
    // capped 50 ms would be far larger). V follows it over the capped 50 ms: (1 - e^(-5/3)) x 5 = 4.0556 mm/s. Force 85,
    // 85, then 17 at 5 mm and 1000 ms after the second: the figures of this stroke at its third point. Wrong reading
    // caught: the speed over the capped time.
    let got = widths(&[p(0.0, 0.0, 0.0, Some(85.0)), p(10.0, 0.0, 0.0, Some(85.0)), p(1010.0, 5.0, 0.0, Some(17.0))]);
    close(&got, &[(1.0, 1.0), (1.0, 1.0), (0.519838950, 0.771884020)]);
}

#[test]
fn no_force_at_all_is_a_share_of_point_six() {
    // Three points with no force, still: F stays 0.6, S 0, g = 0.4 + 0.36 = 0.76. Moving 1 mm in 10 ms each (100 mm/s):
    // only the speed term works. Wrong reading caught: 0.6 taken as a force (a share of 0.007) or as a share of 0 or 1.
    close(
        &widths(&[p(0.0, 0.0, 0.0, None), p(10.0, 0.0, 0.0, None), p(20.0, 0.0, 0.0, None)]),
        &[(0.76, 0.76), (0.76, 0.76), (0.76, 0.76)],
    );
    close(
        &widths(&[p(0.0, 0.0, 0.0, None), p(10.0, 1.0, 0.0, None), p(20.0, 2.0, 0.0, None)]),
        &[(0.76, 0.76), (0.725530207, 0.725530207), (0.700831522, 0.700831522)],
    );
}

#[test]
fn a_point_with_no_force_takes_the_last_force_the_stroke_had() {
    // 42.5, then two points with none: the share stays 0.5, g 0.7 (still) and with the speed term (moving). After a stroke
    // that had 17 (0.2) and two with none and then 85: the two with none are at 0.2 (g 0.52), then the rise at 10 ms:
    // 0.2 + (1 - e^-1) x 0.8 = 0.7057, g = 0.4 + 0.6 x 0.7057 = 0.823417868. Wrong reading caught: the share of 0.6 for
    // every point that lacks a force.
    close(
        &widths(&[p(0.0, 0.0, 0.0, Some(42.5)), p(10.0, 1.0, 0.0, None), p(20.0, 2.0, 0.0, None)]),
        &[(0.7, 0.7), (0.668251507, 0.668251507), (0.645502717, 0.645502717)],
    );
    close(
        &widths(&[
            p(0.0, 0.0, 0.0, Some(17.0)),
            p(10.0, 0.0, 0.0, Some(17.0)),
            p(20.0, 0.0, 0.0, None),
            p(30.0, 0.0, 0.0, None),
            p(40.0, 0.0, 0.0, Some(85.0)),
        ]),
        &[(0.52, 0.52), (0.52, 0.52), (0.52, 0.52), (0.52, 0.52), (0.823417868, 0.823417868)],
    );
}

#[test]
fn a_force_above_force_full_is_a_full_share_and_no_more() {
    // 85, 170 and 340 are all a share of 1.0: the widths of three strokes that differ in force alone are equal, and a
    // stroke that falls from 170 falls from 1.0. Wrong reading caught: the share not cut at 1.
    let at = |f: f64| {
        widths(&[p(0.0, 0.0, 0.0, Some(f)), p(10.0, 1.0, 0.0, Some(f)), p(20.0, 2.0, 0.0, Some(f))])
    };
    let want = [(1.0, 1.0), (0.954645010, 0.954645010), (0.922146739, 0.922146739)];
    close(&at(85.0), &want);
    close(&at(170.0), &want);
    close(&at(340.0), &want);
    close(
        &widths(&[p(0.0, 0.0, 0.0, Some(340.0)), p(10.0, 0.0, 0.0, Some(340.0)), p(20.0, 0.0, 0.0, Some(17.0)), p(30.0, 0.0, 0.0, Some(17.0))]),
        &[(1.0, 1.0), (1.0, 1.0), (0.696582132, 0.943598513), (0.584960936, 0.893824376)],
    );
}

#[test]
fn the_two_ways_differ_only_after_a_fall() {
    // A stroke that only rises: g equals g_full at every point (the rise is 10 ms in both). A stroke that falls: equal
    // up to the point before the fall, and g_full above g from the fall on (the fall is 10 ms in g, 80 ms in g_full), here
    // 0.6966 against 0.9436 at the fall. Wrong reading caught: one fall time for both, or the rise given the fall's.
    let rising = widths(&[
        p(0.0, 0.0, 0.0, Some(17.0)),
        p(10.0, 0.0, 0.0, Some(34.0)),
        p(20.0, 0.0, 0.0, Some(51.0)),
        p(30.0, 0.0, 0.0, Some(85.0)),
    ]);
    close(&rising, &[(0.64, 0.64), (0.64, 0.64), (0.715854467, 0.715854467), (0.895468700, 0.895468700)]);
    let falling = widths(&[
        p(0.0, 0.0, 0.0, Some(85.0)),
        p(10.0, 0.0, 0.0, Some(85.0)),
        p(20.0, 0.0, 0.0, Some(17.0)),
        p(30.0, 0.0, 0.0, Some(17.0)),
        p(40.0, 0.0, 0.0, Some(85.0)),
    ]);
    close(
        &falling,
        &[(1.0, 1.0), (1.0, 1.0), (0.696582132, 0.943598513), (0.584960936, 0.893824376), (0.847315661, 0.960940171)],
    );
    for w in &falling[..2] {
        assert_eq!(w.g, w.g_full);
    }
    for w in &falling[2..] {
        assert!(w.g_full > w.g);
    }
}
