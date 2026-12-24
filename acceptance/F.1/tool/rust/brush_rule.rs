//! Tests of the brush's width rule (`harness/F.1/app/src/brush.rs`), taken in by its path as `places_rim.rs` takes in
//! `places.rs`, and compiled and run by `test_brush.py` with `rustc --test` alone: brush.rs is pure (std only, no
//! `crate::`), so this executable links no call on the cursor and nothing of AppKit.
//!
//! The rule is the one of `harness/F.1/SESSION.md`, "The brush's width (N3)" as round eight (R1 to R5) changed it, word for word:
//! the share from force is `F` raised to 0.7, `g = F^0.7 x (1 - 0.4 S)`, the force taken as full is a field of each point
//! (120, 200 the start, or 320), and a width is `0.15 + (hi - 0.15) x g`. Every number below is worked out by hand there and
//! written here as a literal, to nine places; the test allows 1e-8. Round eight changed every literal of the round seven
//! file (the rule changed), and added the table of the form's R5.

#![allow(dead_code)]

#[path = "../../../../harness/F.1/app/src/brush.rs"]
mod brush;

use brush::{Point, Width, width_mm, widths};

/// A point whose force is taken as full at `full`.
fn p(t: f64, x_mm: f64, y_mm: f64, force: Option<f64>, full: f64) -> Point {
    Point { t, x_mm, y_mm, force, full }
}

fn close(got: &[Width], want: &[(f64, f64)]) {
    assert_eq!(got.len(), want.len(), "one width for each point: {got:?}");
    for (i, (w, (g, g_full))) in got.iter().zip(want).enumerate() {
        assert!((w.g - g).abs() < 1e-8, "g at point {i}: got {} want {g}", w.g);
        assert!((w.g_full - g_full).abs() < 1e-8, "g_full at point {i}: got {} want {g_full}", w.g_full);
    }
}

/// The stroke of the form's worked table, every point at `full` 200: a rise, a fall at the lift, a pause of 100 ms (over the
/// 50 ms cap), two points with no force, a force of 170 under a `full` of 200, and a fast piece (375 mm/s) in both axes.
fn worked() -> Vec<Point> {
    vec![
        p(0.0, 10.0, 20.0, Some(8.5), 200.0),
        p(10.0, 10.5, 20.0, Some(51.0), 200.0),
        p(20.0, 11.5, 20.0, Some(85.0), 200.0),
        p(30.0, 12.5, 20.0, Some(170.0), 200.0),
        p(40.0, 14.75, 23.0, None, 200.0),
        p(50.0, 17.0, 26.0, Some(25.5), 200.0),
        p(150.0, 18.0, 26.0, Some(17.0), 200.0),
        p(160.0, 18.5, 26.0, None, 200.0),
        p(170.0, 19.0, 26.0, Some(8.5), 200.0),
    ]
}

const WORKED: [(f64, f64); 9] = [(0.384218371, 0.384218371), (0.375505261, 0.375505261), (0.461177983, 0.461177983), (0.688376864, 0.688376864), (0.645861306, 0.645861306), (0.329502860, 0.519355363), (0.166977580, 0.501213025), (0.165184802, 0.467432344), (0.126188583, 0.432434321)];

/// The same stroke with the force taken as full changed from 200 to 120 at point 5 (the owner pressed F between two
/// points): from there each point's raw share is its force, or the last force, over 120.
const MIXED: [(f64, f64); 9] = [(0.384218371, 0.384218371), (0.375505261, 0.375505261), (0.461177983, 0.461177983), (0.688376864, 0.688376864), (0.645861306, 0.645861306), (0.362395664, 0.524481285), (0.237258088, 0.527520280), (0.235639516, 0.496943296), (0.180204648, 0.462229828)];

/// The form's R5 table: one stroke of six points 10 ms apart, every point at one force and one `full`, still (the second
/// column of widths) or moving 2.5 mm in each 10 ms (250 mm/s): the `g` of its last point, which for a steady force is
/// `min(1, force / full)^0.7` at rest and that times `1 - 0.4 (1 - e^(-5/3))` at the fast pace (V has had five steps of
/// 10 ms toward 250 mm/s). `g_full` is equal to `g` here (nothing falls).
/// (full, force, g at rest, g at 250 mm/s)
const TABLE: [(f64, f64, f64, f64); 15] = [
    (120.0, 0.0, 0.000000000, 0.000000000),
    (120.0, 20.0, 0.285294977, 0.192731090),
    (120.0, 60.0, 0.615572207, 0.415849953),
    (120.0, 200.0, 1.000000000, 0.675550241),
    (120.0, 400.0, 1.000000000, 0.675550241),
    (200.0, 0.0, 0.000000000, 0.000000000),
    (200.0, 20.0, 0.199526231, 0.134789994),
    (200.0, 60.0, 0.430511620, 0.290832229),
    (200.0, 200.0, 1.000000000, 0.675550241),
    (200.0, 400.0, 1.000000000, 0.675550241),
    (320.0, 0.0, 0.000000000, 0.000000000),
    (320.0, 20.0, 0.143587294, 0.097000431),
    (320.0, 60.0, 0.309813894, 0.209294851),
    (320.0, 200.0, 0.719641189, 0.486153778),
    (320.0, 400.0, 1.000000000, 0.675550241),
];

/// The widths in mm of the same last points, for the weights 1, 2, 3 (greatest widths 2.9, 3.8, 5.0), at rest then at 250 mm/s:
/// `0.15 + (hi - 0.15) x g`.
const WIDTHS: [(f64, f64, [f64; 3], [f64; 3]); 15] = [
    (120.0, 0.0, [0.150000000, 0.150000000, 0.150000000], [0.150000000, 0.150000000, 0.150000000]),
    (120.0, 20.0, [0.934561186, 1.191326664, 1.533680636], [0.680010498, 0.853468479, 1.084745788]),
    (120.0, 60.0, [1.842823568, 2.396838554, 3.135525202], [1.293587370, 1.667852327, 2.166872270]),
    (120.0, 200.0, [2.900000000, 3.800000000, 5.000000000], [2.007763163, 2.615758380, 3.426418670]),
    (120.0, 400.0, [2.900000000, 3.800000000, 5.000000000], [2.007763163, 2.615758380, 3.426418670]),
    (200.0, 0.0, [0.150000000, 0.150000000, 0.150000000], [0.150000000, 0.150000000, 0.150000000]),
    (200.0, 20.0, [0.698697137, 0.878270745, 1.117702223], [0.520672483, 0.641983477, 0.803731470]),
    (200.0, 60.0, [1.333906956, 1.721367414, 2.237981358], [0.949788629, 1.211537635, 1.560536310]),
    (200.0, 200.0, [2.900000000, 3.800000000, 5.000000000], [2.007763163, 2.615758380, 3.426418670]),
    (200.0, 400.0, [2.900000000, 3.800000000, 5.000000000], [2.007763163, 2.615758380, 3.426418670]),
    (320.0, 0.0, [0.150000000, 0.150000000, 0.150000000], [0.150000000, 0.150000000, 0.150000000]),
    (320.0, 20.0, [0.544865060, 0.674093624, 0.846398378], [0.416751186, 0.504051574, 0.620452092]),
    (320.0, 60.0, [1.001988209, 1.280820713, 1.652597386], [0.725560840, 0.913926206, 1.165080027]),
    (320.0, 200.0, [2.129013268, 2.776690338, 3.640259764], [1.486922891, 1.924461291, 2.507845825]),
    (320.0, 400.0, [2.900000000, 3.800000000, 5.000000000], [2.007763163, 2.615758380, 3.426418670]),
];

fn steady(force: f64, full: f64, step_mm: f64) -> Vec<Point> {
    (0..6).map(|i| p(10.0 * i as f64, 5.0 + step_mm * i as f64, 5.0, Some(force), full)).collect()
}

#[test]
fn the_constants_are_the_briefs() {
    // Wrong reading caught: a value of the brief written otherwise (the first sitting's 977 for `force_full`, 85 kept from
    // round seven, 300 for `brush_fast`, the thin ends' 10 ms given to both ways, a gamma of 0.5 or 1, a hair of 0.1 or 0.2).
    assert_eq!(brush::BRUSH_STEP_CAP_MS, 50.0);
    assert_eq!(brush::BRUSH_FIRST_DT_MS, 8.0);
    assert_eq!(brush::FORCE_FULL, 120.0); // R11: the part starts at 120 (the owner's ordinary force was 111 at the median); 200 was round eight's first build
    assert_eq!(brush::FORCE_FULLS, [120.0, 200.0, 320.0]);
    assert_eq!(brush::BRUSH_NO_FORCE, 0.6);
    assert_eq!(brush::BRUSH_RISE_MS, 10.0);
    assert_eq!(brush::BRUSH_FALL_MS, 10.0);
    assert_eq!(brush::BRUSH_FALL_FULL_MS, 80.0);
    assert_eq!(brush::BRUSH_SPEED_MS, 30.0);
    assert_eq!(brush::BRUSH_FAST, 250.0);
    assert_eq!(brush::BRUSH_GAMMA, 0.7);
    assert_eq!(brush::BRUSH_HAIR_MM, 0.15);
    assert_eq!(brush::WEIGHT_HI_MM, [2.9, 3.8, 5.0]);
}

#[test]
fn the_worked_stroke_gives_g_and_g_full_at_every_point() {
    // The form's table, point for point. Wrong readings caught, each at the points it spoils: the first point left at its
    // own share (point 0 and every F after it); a point with no force read as 0.6 and not as the last force (point 4); a
    // force above `force_full` not cut at 1; the pause not cut at 50 ms (point 6); the speed taken over the capped time
    // (point 6); the distance taken in one axis (points 4 and 5); the fall at 80 ms in `g` or at 10 ms in `g_full`; the
    // old floor `0.4 + 0.6 F` in place of the power (every point); `F` raised to another power, or `g` raised whole.
    close(&widths(&worked()), &WORKED);
}

#[test]
fn the_force_taken_as_full_belongs_to_each_point_and_a_point_with_no_force_uses_its_own() {
    // The form's second worked stroke: the same points, `full` 200 for points 0 to 4 and 120 for points 5 to 8. Points 0 to 4
    // are the worked stroke's; from point 5 the raw shares are 25.5/120, 17/120, the last force 17 over 120 at the point
    // with none (point 7), and 8.5/120. Wrong reading caught: one `full` for the whole stroke (the first point's, the last
    // point's, or the greatest), or a point with no force taking the last raw SHARE (17/200) and not the last force over its
    // own `full`.
    let mut points = worked();
    for point in &mut points[5..] {
        point.full = 120.0;
    }
    close(&widths(&points), &MIXED);
}

#[test]
fn an_empty_stroke_has_no_widths() {
    assert!(widths(&[]).is_empty());
}

#[test]
fn a_stroke_of_one_point_has_its_own_share_to_the_power_and_no_speed() {
    // Wrong reading caught: the first point read as 0.6 whatever its force, the share not cut at 1, no power (0.5 would give
    // 0.5 and not 0.615572207), the old floor (0.4 + 0.6 x 0.5 = 0.7), or a force of 0 given a width above nothing.
    // 100 of 200 is half; 20 a tenth; 400 is two, cut at 1; 0 is nothing (g 0: the width is the hair); none is 0.6.
    for (force, full, want) in [
        (Some(100.0), 200.0, 0.615572207),
        (Some(20.0), 200.0, 0.199526231),
        (Some(400.0), 200.0, 1.0),
        (Some(0.0), 200.0, 0.0),
        (None, 200.0, 0.699368190),
        (Some(60.0), 120.0, 0.615572207),
        (Some(60.0), 320.0, 0.309813894),
    ] {
        close(&widths(&[p(0.0, 5.0, 5.0, force, full)]), &[(want, want)]);
    }
}

#[test]
fn the_first_point_takes_the_share_of_the_second_when_it_arrives() {
    // Wrong reading caught: the first point left at its own share. Force 20 then 200 (a tenth, then whole): the first point is
    // read as 1.0 (g 1.0); the second is full too, and 1 mm in 10 ms is 100 mm/s: V = (1 - e^(-1/3)) x 100 = 28.35,
    // S = V / 250, g = 1 - 0.4 S = 0.954645010.
    close(&widths(&[p(0.0, 0.0, 0.0, Some(20.0), 200.0), p(10.0, 1.0, 0.0, Some(200.0), 200.0)]), &[(1.000000000, 1.000000000), (0.954645010, 0.954645010)]);
    // No force at the first point and 40 (0.2) at the second: the first is read as 0.2 and not as 0.6, so 0.2^0.7 for both.
    close(&widths(&[p(0.0, 0.0, 0.0, None, 200.0), p(10.0, 0.0, 0.0, Some(40.0), 200.0)]), &[(0.324131319, 0.324131319), (0.324131319, 0.324131319)]);
}

#[test]
fn from_the_second_point_on_a_stroke_so_far_gives_the_widths_of_the_whole_stroke() {
    // The page draws as the points come: the widths of the points so far are those of the points to come, from the second
    // point on, and the first point's own share holds until the second arrives (the prefix of one: 0.0425^0.7 = 0.109615571).
    // Wrong reading caught: a look ahead beyond the first point.
    let all = widths(&worked());
    for count in 2..=worked().len() {
        let prefix = widths(&worked()[..count]);
        for i in 0..count {
            assert!((prefix[i].g - all[i].g).abs() < 1e-12, "g at {i} of the first {count}");
            assert!((prefix[i].g_full - all[i].g_full).abs() < 1e-12, "g_full at {i} of the first {count}");
        }
    }
    close(&widths(&worked()[..1]), &[(0.109615571, 0.109615571)]);
}

#[test]
fn a_pause_over_the_cap_counts_as_the_cap_for_the_width_and_the_filters() {
    // Three points still in place (no speed), force 200, 200, then 40 after 40, 50, 60 and 1000 ms. The fall of the third
    // is followed over the gap cut at 50 ms: 50, 60 and 1000 give one answer, 40 another. Wrong reading caught: the gap
    // not cut (a fall of 1000 ms would be complete: F 0.2), or cut at another figure.
    let still = |gap: f64| {
        widths(&[p(0.0, 0.0, 0.0, Some(200.0), 200.0), p(10.0, 0.0, 0.0, Some(200.0), 200.0), p(10.0 + gap, 0.0, 0.0, Some(40.0), 200.0)])
    };
    close(&still(40.0), &[(1.000000000, 1.000000000), (1.000000000, 1.000000000), (0.340576895, 0.767508211)]);
    close(&still(50.0), &[(1.000000000, 1.000000000), (1.000000000, 1.000000000), (0.330222025, 0.722225764)]);
    close(&still(60.0), &[(1.000000000, 1.000000000), (1.000000000, 1.000000000), (0.330222025, 0.722225764)]);
    close(&still(1000.0), &[(1.000000000, 1.000000000), (1.000000000, 1.000000000), (0.330222025, 0.722225764)]);
}

#[test]
fn the_speed_over_a_pause_is_the_distance_over_the_whole_time() {
    // The third point is 1000 ms after the second, 5 mm away: 5 mm/s over the uncapped time (a speed of 100 mm/s over the
    // capped 50 ms would be far larger). V follows it over the capped 50 ms: (1 - e^(-5/3)) x 5 = 4.0556 mm/s. Wrong reading
    // caught: the speed over the capped time.
    let got = widths(&[p(0.0, 0.0, 0.0, Some(200.0), 200.0), p(10.0, 0.0, 0.0, Some(200.0), 200.0), p(1010.0, 5.0, 0.0, Some(40.0), 200.0)]);
    close(&got, &[(1.000000000, 1.000000000), (1.000000000, 1.000000000), (0.328079215, 0.717539244)]);
}

#[test]
fn no_force_at_all_is_a_share_of_point_six_to_the_power() {
    // Three points with no force, still: F stays 0.6, S 0, g = 0.6^0.7 = 0.699368190. Moving 1 mm in 10 ms each (100 mm/s):
    // only the speed term works. Wrong reading caught: 0.6 taken as a force (a share of 0.003), as a share of 0 or 1, or the
    // old floor (0.76).
    close(
        &widths(&[p(0.0, 0.0, 0.0, None, 200.0), p(10.0, 0.0, 0.0, None, 200.0), p(20.0, 0.0, 0.0, None, 200.0)]),
        &[(0.699368190, 0.699368190), (0.699368190, 0.699368190), (0.699368190, 0.699368190)],
    );
    close(
        &widths(&[p(0.0, 0.0, 0.0, None, 200.0), p(10.0, 1.0, 0.0, None, 200.0), p(20.0, 2.0, 0.0, None, 200.0)]),
        &[(0.699368190, 0.699368190), (0.667648353, 0.667648353), (0.644920096, 0.644920096)],
    );
}

#[test]
fn a_point_with_no_force_takes_the_last_force_the_stroke_had() {
    // 100 (half of 200), then two points with none, moving: the share stays 0.5. After 40 (0.2), 40 and two with none and
    // then 200: the two with none are at 0.2, then the rise at 10 ms: 0.2 + (1 - e^-1) x 0.8 = 0.705697, ^0.7 = 0.783488.
    // Wrong reading caught: the share of 0.6 for every point that lacks a force.
    close(
        &widths(&[p(0.0, 0.0, 0.0, Some(100.0), 200.0), p(10.0, 1.0, 0.0, None, 200.0), p(20.0, 2.0, 0.0, None, 200.0)]),
        &[(0.615572207, 0.615572207), (0.587652935, 0.587652935), (0.567647903, 0.567647903)],
    );
    close(
        &widths(&[
            p(0.0, 0.0, 0.0, Some(40.0), 200.0),
            p(10.0, 0.0, 0.0, Some(40.0), 200.0),
            p(20.0, 0.0, 0.0, None, 200.0),
            p(30.0, 0.0, 0.0, None, 200.0),
            p(40.0, 0.0, 0.0, Some(200.0), 200.0),
        ]),
        &[(0.324131319, 0.324131319), (0.324131319, 0.324131319), (0.324131319, 0.324131319), (0.324131319, 0.324131319), (0.783488365, 0.783488365)],
    );
}

#[test]
fn a_force_above_the_force_taken_as_full_is_a_full_share_and_no_more() {
    // 200, 400 and 800 are all a share of 1.0 at a `full` of 200: the widths of three strokes that differ in force alone are
    // equal, and a stroke that falls from 800 falls from 1.0. Wrong reading caught: the share not cut at 1.
    let at = |f: f64| {
        widths(&[p(0.0, 0.0, 0.0, Some(f), 200.0), p(10.0, 1.0, 0.0, Some(f), 200.0), p(20.0, 2.0, 0.0, Some(f), 200.0)])
    };
    let want = [(1.000000000, 1.000000000), (0.954645010, 0.954645010), (0.922146739, 0.922146739)];
    close(&at(200.0), &want);
    close(&at(400.0), &want);
    close(&at(800.0), &want);
    close(
        &widths(&[p(0.0, 0.0, 0.0, Some(800.0), 200.0), p(10.0, 0.0, 0.0, Some(800.0), 200.0), p(20.0, 0.0, 0.0, Some(40.0), 200.0), p(30.0, 0.0, 0.0, Some(40.0), 200.0)]),
        &[(1.000000000, 1.000000000), (1.000000000, 1.000000000), (0.610654571, 0.933230463), (0.438783345, 0.872559178)],
    );
}

#[test]
fn the_two_ways_differ_only_after_a_fall() {
    // A stroke that only rises: g equals g_full at every point (the rise is 10 ms in both). A stroke that falls: equal
    // up to the point before the fall, and g_full above g from the fall on (the fall is 10 ms in g, 80 ms in g_full), here
    // 0.6107 against 0.9332 at the fall. Wrong reading caught: one fall time for both, or the rise given the fall's.
    let rising = widths(&[
        p(0.0, 0.0, 0.0, Some(40.0), 200.0),
        p(10.0, 0.0, 0.0, Some(80.0), 200.0),
        p(20.0, 0.0, 0.0, Some(120.0), 200.0),
        p(30.0, 0.0, 0.0, Some(200.0), 200.0),
    ]);
    close(&rising, &[(0.526552882, 0.526552882), (0.526552882, 0.526552882), (0.638168026, 0.638168026), (0.874591962, 0.874591962)]);
    let falling = widths(&[
        p(0.0, 0.0, 0.0, Some(200.0), 200.0),
        p(10.0, 0.0, 0.0, Some(200.0), 200.0),
        p(20.0, 0.0, 0.0, Some(40.0), 200.0),
        p(30.0, 0.0, 0.0, Some(40.0), 200.0),
        p(40.0, 0.0, 0.0, Some(200.0), 200.0),
    ]);
    close(&falling, &[(1.000000000, 1.000000000), (1.000000000, 1.000000000), (0.610654571, 0.933230463), (0.438783345, 0.872559178), (0.814186688, 0.953972168)]);
    for w in &falling[..2] {
        assert_eq!(w.g, w.g_full);
    }
    for w in &falling[2..] {
        assert!(w.g_full > w.g);
    }
}

#[test]
fn a_touch_with_no_force_at_all_is_nothing_and_a_touch_of_a_tenth_already_shows() {
    // R1: the width follows force from nearly nothing. Force 0 at every point gives g exactly 0 (a width of the hair alone,
    // 0.15 mm, in every weight); force 20 of 200 gives 0.1^0.7 = 0.1995, not 0.1 and not the old floor 0.46: so a tenth of
    // the force is already a fifth of the way up. Wrong reading caught: a floor under g (0.4 of the range, as round seven had
    // it), or no power.
    close(&widths(&[p(0.0, 0.0, 0.0, Some(0.0), 200.0), p(10.0, 0.0, 0.0, Some(0.0), 200.0), p(20.0, 0.0, 0.0, Some(0.0), 200.0)]), &[(0.000000000, 0.000000000), (0.000000000, 0.000000000), (0.000000000, 0.000000000)]);
    close(&widths(&[p(0.0, 0.0, 0.0, Some(0.0), 200.0), p(10.0, 0.0, 0.0, Some(20.0), 200.0), p(20.0, 0.0, 0.0, Some(200.0), 200.0)]), &[(0.199526231, 0.199526231), (0.199526231, 0.199526231), (0.754669332, 0.754669332)]);
    for hi in brush::WEIGHT_HI_MM {
        assert!((width_mm(hi, 0.0) - 0.15).abs() < 1e-12, "a g of 0 is the hair at weight {hi}");
        assert!((width_mm(hi, 1.0) - hi).abs() < 1e-12, "a g of 1 is the weight's greatest width {hi}");
    }
}

#[test]
fn the_form_s_table_of_forces_at_rest_and_at_250_mm_s_for_each_full() {
    // R5: force 0, 20, 60, 200 and 400, at rest and at 250 mm/s, for each of the three values taken as full (15 rows). The
    // moving stroke is steady (2.5 mm in each 10 ms), so that the speed term at its sixth point is 1 - 0.4 x 0.811124 =
    // 0.675550, whatever the force. Wrong readings caught: a power other than 0.7, a speed term of the old size, a `full`
    // of 85 or one value for all, the share not cut at 1 (400 over 120 and 200).
    for (full, force, rest, fast) in TABLE {
        let at_rest = widths(&steady(force, full, 0.0));
        let moving = widths(&steady(force, full, 2.5));
        for (i, w) in at_rest.iter().enumerate() {
            assert!((w.g - rest).abs() < 1e-8 && (w.g_full - rest).abs() < 1e-8, "full {full} force {force} at rest, point {i}: {w:?} want {rest}");
        }
        let last = moving[5];
        assert!((last.g - fast).abs() < 1e-8 && (last.g_full - fast).abs() < 1e-8, "full {full} force {force} at 250 mm/s: {last:?} want {fast}");
    }
}

#[test]
fn a_width_in_mm_is_the_hair_plus_the_rest_of_the_weight_times_g_for_each_weight_and_full() {
    // R1 and R5: `0.15 + (hi - 0.15) x g` for each weight's greatest width, on every row of the table above; a weight is its
    // greatest width alone (no `lo`). Wrong reading caught: the old `lo + (hi - lo) x g` (1.1 for weight 2), a hair other
    // than 0.15, a width that is not between the hair and the weight.
    for ((full, force, rest, fast), (wfull, wforce, rest_w, fast_w)) in TABLE.iter().zip(WIDTHS.iter()) {
        assert_eq!((full, force), (wfull, wforce));
        for (k, hi) in brush::WEIGHT_HI_MM.iter().enumerate() {
            assert!((width_mm(*hi, *rest) - rest_w[k]).abs() < 1e-8, "full {full} force {force} weight {} at rest", k + 1);
            assert!((width_mm(*hi, *fast) - fast_w[k]).abs() < 1e-8, "full {full} force {force} weight {} at 250 mm/s", k + 1);
        }
    }
}
