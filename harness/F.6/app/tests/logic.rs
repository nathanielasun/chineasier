//! Carried from harness/F.1/app/tests/logic.rs at commit 9517b3a, trimmed to the files that F.6
//! carries (the plan of round 5b, section 5).
//!
//! The logic of the pad, tried with the system's calls replaced. Each module is taken in by its
//! path and the library is not used, so this executable links no call on the cursor: it can be
//! run on the machine the owner works on (`cargo test --locked --offline --test logic`).

#![allow(dead_code)]

#[path = "../src/pad/pen.rs"]
mod pen;

mod the_rule_of_the_pen {
    use super::pen::{Pen, Phase};

    #[test]
    fn the_first_touch_not_resting_is_the_pen_until_it_lifts() {
        let mut pen = Pen::default();
        assert!(!pen.touch(1, Phase::Began, true, false).pen, "a resting touch is no pen");
        assert!(pen.touch(2, Phase::Began, false, false).pen);
        assert!(pen.touch(2, Phase::Moved, false, false).pen);
        let stray = pen.touch(3, Phase::Began, false, false);
        assert!(!stray.pen && stray.stray);
        assert!(pen.touch(3, Phase::Moved, false, false).stray);
        assert!(pen.touch(2, Phase::Ended, false, false).pen);
        assert_eq!(pen.current(), None);
        assert!(pen.touch(3, Phase::Ended, false, false).stray);
        assert!(pen.touch(4, Phase::Began, false, false).pen);
    }

    #[test]
    fn with_gestures_a_second_finger_cancels_the_pen_until_every_finger_lifts() {
        let mut pen = Pen::default();
        pen.touch(1, Phase::Began, false, true);
        let second = pen.touch(2, Phase::Began, false, true);
        assert_eq!(second.cancels, Some(1));
        assert!(!second.stray && !second.pen);
        assert_eq!(pen.current(), None);
        pen.touch(1, Phase::Ended, false, true);
        assert!(!pen.touch(3, Phase::Began, false, true).pen, "held off while a finger is down");
        pen.touch(2, Phase::Ended, false, true);
        pen.touch(3, Phase::Ended, false, true);
        assert_eq!(pen.down(), 0);
        assert!(pen.touch(4, Phase::Began, false, true).pen);
    }

    #[test]
    fn a_resting_second_touch_does_not_cancel_the_pen_even_with_gestures() {
        let mut pen = Pen::default();
        pen.touch(1, Phase::Began, false, true);
        let palm = pen.touch(2, Phase::Began, true, true);
        assert_eq!(palm.cancels, None);
        assert!(palm.stray);
        assert_eq!(pen.current(), Some(1));
    }

    // Round 5b: the two cases of file 03 section 4.1 that the map adds.

    #[test]
    fn with_gestures_a_touch_that_stops_resting_cancels_the_pen_until_every_finger_lifts() {
        let mut pen = Pen::default();
        pen.touch(1, Phase::Began, false, true);
        assert_eq!(pen.touch(2, Phase::Began, true, true).cancels, None);
        assert_eq!(pen.touch(2, Phase::Moved, true, true).cancels, None, "still resting");
        assert_eq!(pen.current(), Some(1));
        let stopped = pen.touch(2, Phase::Moved, false, true);
        assert_eq!(stopped.cancels, Some(1));
        assert!(!stopped.pen);
        assert_eq!(pen.current(), None);
        assert_eq!(pen.touch(2, Phase::Moved, false, true).cancels, None, "once");
        assert!(!pen.touch(1, Phase::Moved, false, true).pen, "the pen's touch is no pen after its cancel");
        pen.touch(1, Phase::Ended, false, true);
        assert!(!pen.touch(3, Phase::Began, false, true).pen, "held off while a finger is down");
        pen.touch(2, Phase::Ended, false, true);
        pen.touch(3, Phase::Ended, false, true);
        assert!(pen.touch(4, Phase::Began, false, true).pen);
    }

    #[test]
    fn without_gestures_a_touch_that_stops_resting_cancels_nothing() {
        let mut pen = Pen::default();
        pen.touch(1, Phase::Began, false, false);
        pen.touch(2, Phase::Began, true, false);
        assert_eq!(pen.touch(2, Phase::Moved, false, false).cancels, None);
        assert_eq!(pen.current(), Some(1));
    }

    #[test]
    fn a_touch_that_never_rested_cancels_nothing_by_moving() {
        let mut pen = Pen::default();
        pen.touch(1, Phase::Began, true, true);
        pen.touch(1, Phase::Ended, true, true);
        pen.touch(2, Phase::Began, false, true);
        assert_eq!(pen.touch(2, Phase::Moved, false, true).cancels, None);
        assert_eq!(pen.current(), Some(2));
    }

    #[test]
    fn the_first_gesture_event_with_a_touch_down_cancels_the_pen_until_every_finger_lifts() {
        let mut pen = Pen::default();
        pen.touch(1, Phase::Began, false, true);
        assert_eq!(pen.gesture(false), Some(1));
        assert_eq!(pen.current(), None);
        assert_eq!(pen.gesture(false), None, "only the first event of the gesture cancels");
        assert!(!pen.touch(2, Phase::Began, false, true).pen, "held off while a finger is down");
        pen.touch(1, Phase::Ended, false, true);
        pen.touch(2, Phase::Ended, false, true);
        assert!(pen.touch(3, Phase::Began, false, true).pen);
    }

    #[test]
    fn a_gesture_event_with_no_pen_down_holds_off_while_a_finger_is_down() {
        let mut pen = Pen::default();
        pen.touch(1, Phase::Began, true, true);
        assert_eq!(pen.gesture(false), None);
        assert!(!pen.touch(2, Phase::Began, false, true).pen);
        pen.touch(1, Phase::Ended, false, true);
        pen.touch(2, Phase::Ended, false, true);
        assert!(pen.touch(3, Phase::Began, false, true).pen);
    }

    #[test]
    fn a_gesture_event_with_no_touch_down_or_of_momentum_changes_nothing() {
        let mut pen = Pen::default();
        assert_eq!(pen.gesture(false), None, "no touch down");
        assert!(pen.touch(1, Phase::Began, false, true).pen, "no hold was left behind");
        assert_eq!(pen.gesture(true), None, "of momentum");
        assert_eq!(pen.current(), Some(1));
        assert!(pen.touch(1, Phase::Moved, false, true).pen);
        pen.touch(1, Phase::Ended, false, true);
        // The coasting after every finger has lifted.
        assert_eq!(pen.gesture(true), None);
        assert_eq!(pen.gesture(false), None);
        assert!(pen.touch(2, Phase::Began, false, true).pen, "the next touch is the pen");
    }
}
