//! Tests of the harness's choosing by touch (`harness/F.1/app/src/places.rs`), taken in by its path as
//! `tests/logic.rs` takes it, and compiled and run by `test_places.py` with `rustc --test` alone: places.rs is
//! pure, so this executable links no call on the cursor and nothing of AppKit.
//!
//! W6 of the brief's last section: a place that reaches the pad's edge holds the edge (the pad reports a touch on the
//! top rim at y exactly 1.0), and a touch that begins less than 300 ms after a target is shown is no choice.

#![allow(dead_code)]

#[path = "../../../../harness/F.1/app/src/places.rs"]
mod places;

use places::{Choosing, Layout, PenEvent, Place};

fn place(name: &str, x0: f64, y0: f64, x1: f64, y1: f64) -> Place {
    Place { name: name.to_string(), x0, y0, x1, y1 }
}

fn halves() -> Layout {
    Layout::Places(vec![place("left", 0.0, 0.0, 0.5, 1.0), place("right", 0.5, 0.0, 1.0, 1.0)])
}

#[test]
fn a_place_that_reaches_the_pads_edge_holds_the_edge() {
    // Wrong reading caught: `x < x1` and `y < y1` for a place whose far side is the pad's edge (1.0), so that a touch
    // on the rim is on no place.
    let layout = halves();
    assert_eq!(layout.at(1.0, 0.5), Some("right".to_string()), "the right rim");
    assert_eq!(layout.at(0.75, 1.0), Some("right".to_string()), "the top rim");
    assert_eq!(layout.at(1.0, 1.0), Some("right".to_string()), "the top right corner");
    assert_eq!(layout.at(0.25, 1.0), Some("left".to_string()), "the top rim, on the left");
    assert_eq!(layout.at(0.0, 1.0), Some("left".to_string()), "the top left corner");
    assert_eq!(layout.at(1.0, 0.0), Some("right".to_string()), "the bottom right corner");
    assert_eq!(layout.at(0.0, 0.0), Some("left".to_string()), "the bottom left corner");
}

#[test]
fn a_ring_place_on_the_top_row_holds_the_top_rim() {
    // The shape of file 07's ring on the pad: a place of the top row spans the pad's top.
    let layout = Layout::Places(vec![place("N", 1.0 / 3.0, 2.0 / 3.0, 2.0 / 3.0, 1.0), place("NE", 2.0 / 3.0, 2.0 / 3.0, 1.0, 1.0)]);
    assert_eq!(layout.at(0.5, 1.0), Some("N".to_string()));
    assert_eq!(layout.at(1.0, 1.0), Some("NE".to_string()));
    assert_eq!(layout.at(1.0, 0.9), Some("NE".to_string()));
}

#[test]
fn an_edge_shared_by_two_places_belongs_to_one_of_them_only() {
    // Passes now: the edge between two places is held by the one that begins there, and nothing else is held twice.
    let layout = halves();
    assert_eq!(layout.at(0.5, 0.5), Some("right".to_string()));
    assert_eq!(layout.at(0.4999999, 0.5), Some("left".to_string()));
}

#[test]
fn a_place_that_does_not_reach_the_edge_does_not_hold_its_far_side() {
    // Passes now: only a place that reaches the pad's edge holds the edge. This one ends inside the pad.
    let layout = Layout::Places(vec![place("inner", 0.2, 0.2, 0.4, 0.4)]);
    assert_eq!(layout.at(0.2, 0.2), Some("inner".to_string()));
    assert_eq!(layout.at(0.4, 0.3), None);
    assert_eq!(layout.at(0.3, 0.4), None);
    assert_eq!(layout.at(1.0, 1.0), None);
}

#[test]
fn tiles_that_cover_the_pad_exactly_hold_its_edge() {
    // The same sentence for the tiles of part 13: four columns of 0.25 and four rows, named `c,r` from the top left.
    // A touch at x = 1.0 is in the last column, and at y = 0.0 in the last row.
    let layout = Layout::Tiles { cols: 4, rows: 4, side_x: 0.25, side_y: 0.25 };
    assert_eq!(layout.at(1.0, 0.5), Some("3,2".to_string()), "the right rim");
    assert_eq!(layout.at(0.5, 0.0), Some("2,3".to_string()), "the bottom rim");
    assert_eq!(layout.at(1.0, 0.0), Some("3,3".to_string()), "the bottom right corner");
    assert_eq!(layout.at(1.0, 1.0), Some("3,0".to_string()), "the top right corner");
    assert_eq!(layout.at(0.0, 1.0), Some("0,0".to_string()), "the top left corner");
}

fn whole_pad() -> Choosing {
    Choosing::new(Layout::Places(vec![place("N", 0.0, 0.0, 1.0, 1.0)]), "N".to_string())
}

fn down(stroke: u64, at: f64) -> PenEvent {
    PenEvent::Down { stroke, x: 0.5, y: 0.5, t: at, rx: at }
}

fn up(stroke: u64, at: f64) -> PenEvent {
    PenEvent::Up { stroke, x: 0.5, y: 0.5, t: at }
}

#[test]
fn a_touch_that_begins_under_300_ms_after_the_target_is_shown_is_no_choice() {
    // A second tap at the step before (four in the first sitting). The touch chooses nothing, and the page goes on
    // waiting for the target: it is still shown.
    let mut choosing = whole_pad();
    choosing.shown(1000.0);
    assert!(choosing.event(down(1, 1299.0)).is_none());
    assert!(choosing.event(up(1, 1350.0)).is_none(), "the lift of an early touch makes no choice");
    assert_eq!(choosing.shown_at(), Some(1000.0), "the page goes on waiting for the target");
}

#[test]
fn after_an_early_touch_the_next_touch_still_chooses_and_300_ms_exactly_is_not_early() {
    let mut choosing = whole_pad();
    choosing.shown(1000.0);
    assert!(choosing.event(down(1, 1100.0)).is_none());
    assert!(choosing.event(up(1, 1150.0)).is_none());
    assert!(choosing.event(down(2, 1300.0)).is_none());
    let choice = choosing.event(up(2, 1400.0)).expect("a touch that begins 300 ms after the target was shown chooses");
    assert_eq!(choice.chosen, "N");
    assert_eq!(choice.t_lift_ms, 400.0);
    assert_eq!(choice.t_first_ms, 300.0);
}
