//! Carried from harness/F.1/app/tests/logic.rs at commit 9517b3a, trimmed to the files that F.6
//! carries, `switch.rs` and `pen.rs`, with `rules.rs` added (the plan of round 5b, section 5).
//!
//! The logic of the pad, tried with the system's calls replaced. Each module is taken in by its
//! path and the library is not used, so this executable links no call on the cursor: it can be
//! run on the machine the owner works on (`cargo test --locked --offline --test logic`).

#![allow(dead_code)]

#[path = "../src/pad/switch.rs"]
mod switch;

mod the_switch {
    use super::switch::{Switch, System, Turned};

    /// The system replaced: every call is recorded, and a call named in `fail` fails.
    #[derive(Default)]
    struct Fake {
        calls: Vec<String>,
        fail: Vec<&'static str>,
    }

    impl Fake {
        fn call(&mut self, name: &'static str) -> Result<(), String> {
            self.calls.push(name.to_string());
            if self.fail.contains(&name) { Err(format!("{name} failed")) } else { Ok(()) }
        }
        fn count(&self, name: &str) -> usize {
            self.calls.iter().filter(|c| *c == name).count()
        }
    }

    impl System for Fake {
        fn park(&mut self, _x: f64, _y: f64) -> Result<(), String> {
            self.call("park")
        }
        fn detach(&mut self) -> Result<(), String> {
            self.call("detach")
        }
        fn attach(&mut self) -> Result<(), String> {
            self.call("attach")
        }
        fn hide(&mut self) -> Result<(), String> {
            self.call("hide")
        }
        fn show(&mut self) -> Result<(), String> {
            self.call("show")
        }
    }

    #[test]
    fn on_parks_detaches_and_hides_in_that_order_and_off_undoes_them_in_reverse() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        assert_eq!(switch.turn_on(&mut fake, 10.0, 20.0), Turned::On);
        assert!(switch.is_on());
        assert_eq!(fake.calls, ["park", "detach", "hide"]);
        assert_eq!(switch.turn_off(&mut fake), Turned::Off);
        assert!(!switch.is_on());
        assert_eq!(fake.calls, ["park", "detach", "hide", "show", "attach"]);
        assert_eq!(switch.state(), (false, false));
    }

    #[test]
    fn a_second_turn_either_way_calls_nothing() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        assert_eq!(switch.turn_off(&mut fake), Turned::AlreadyOff);
        assert!(fake.calls.is_empty());
        switch.turn_on(&mut fake, 0.0, 0.0);
        assert_eq!(switch.turn_on(&mut fake, 0.0, 0.0), Turned::AlreadyOn);
        assert_eq!(fake.calls.len(), 3);
        // Two ends together, as the loss of focus and the idle minute: the second is a no-op,
        // so the cursor is shown once for its one hide. (Escape is the exception, below.)
        switch.turn_off(&mut fake);
        assert_eq!(switch.turn_off(&mut fake), Turned::AlreadyOff);
        assert_eq!(fake.count("show"), 1);
        assert_eq!(fake.count("attach"), 1);
    }

    #[test]
    fn many_turns_show_exactly_as_often_as_they_hide() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        for round in 0..7 {
            switch.turn_on(&mut fake, f64::from(round), 0.0);
            switch.turn_on(&mut fake, 0.0, 0.0);
            switch.turn_off(&mut fake);
            switch.turn_off(&mut fake);
        }
        assert_eq!(fake.count("hide"), 7);
        assert_eq!(fake.count("show"), 7);
        assert_eq!(fake.count("detach"), fake.count("attach"));
    }

    #[test]
    fn a_failed_park_or_detach_leaves_the_switch_off_with_nothing_to_undo() {
        for step in ["park", "detach"] {
            let (mut switch, mut fake) = (Switch::default(), Fake { fail: vec![step], ..Fake::default() });
            assert!(matches!(switch.turn_on(&mut fake, 0.0, 0.0), Turned::Failed(_)), "{step}");
            assert!(!switch.is_on());
            assert_eq!(switch.state(), (false, false));
            assert_eq!(fake.count("hide"), 0);
            assert_eq!(fake.count("attach"), 0);
            assert_eq!(switch.turn_off(&mut fake), Turned::AlreadyOff);
        }
    }

    #[test]
    fn a_failed_hide_attaches_again_and_never_shows() {
        let (mut switch, mut fake) = (Switch::default(), Fake { fail: vec!["hide"], ..Fake::default() });
        assert!(matches!(switch.turn_on(&mut fake, 0.0, 0.0), Turned::Failed(_)));
        assert!(!switch.is_on());
        assert_eq!(fake.calls, ["park", "detach", "hide", "attach"]);
        assert_eq!(switch.turn_off(&mut fake), Turned::AlreadyOff);
        assert_eq!(fake.count("show"), 0);
    }

    #[test]
    fn an_attach_that_fails_after_a_failed_hide_is_tried_again_at_the_next_turn_off() {
        let (mut switch, mut fake) = (Switch::default(), Fake { fail: vec!["hide", "attach"], ..Fake::default() });
        assert!(matches!(switch.turn_on(&mut fake, 0.0, 0.0), Turned::Failed(_)));
        assert_eq!(switch.state(), (true, false));
        fake.fail.clear();
        assert_eq!(switch.turn_off(&mut fake), Turned::Off);
        assert_eq!(fake.count("attach"), 2);
        assert_eq!(fake.count("show"), 0);
        assert_eq!(switch.state(), (false, false));
    }

    #[test]
    fn a_failed_show_still_attaches_and_the_switch_is_off_after_it() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        switch.turn_on(&mut fake, 0.0, 0.0);
        fake.fail = vec!["show"];
        assert!(matches!(switch.turn_off(&mut fake), Turned::Failed(_)));
        assert!(!switch.is_on());
        assert_eq!(fake.count("attach"), 1);
        assert_eq!(switch.turn_off(&mut fake), Turned::AlreadyOff);
        assert_eq!(fake.count("show"), 1);
    }

    #[test]
    fn escape_with_the_switch_on_shows_once_and_attaches_once() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        switch.turn_on(&mut fake, 0.0, 0.0);
        assert_eq!(switch.escape(&mut fake), Turned::Off);
        assert!(!switch.is_on());
        assert_eq!(fake.calls, ["park", "detach", "hide", "show", "attach"]);
        assert_eq!(switch.state(), (false, false));
    }

    #[test]
    fn escape_attaches_every_time_it_is_pressed_whatever_the_switch_holds() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        assert_eq!(switch.escape(&mut fake), Turned::Attached, "off from the start");
        assert_eq!(fake.calls, ["attach"]);
        switch.turn_on(&mut fake, 0.0, 0.0);
        assert_eq!(switch.escape(&mut fake), Turned::Off);
        assert_eq!(switch.escape(&mut fake), Turned::Attached);
        switch.turn_on(&mut fake, 0.0, 0.0);
        switch.turn_off(&mut fake);
        assert_eq!(switch.escape(&mut fake), Turned::Attached, "after another end");
        assert_eq!(fake.count("attach"), 5);
        assert_eq!(fake.count("show"), 2);
        assert_eq!(fake.count("hide"), 2);
    }

    #[test]
    fn after_a_turn_off_whose_attach_failed_escape_still_attaches() {
        // The reader's case: the turn off counts the switch off though its attach failed, and a
        // second Escape is no longer a call of nothing.
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        switch.turn_on(&mut fake, 0.0, 0.0);
        fake.fail = vec!["attach"];
        assert!(matches!(switch.turn_off(&mut fake), Turned::Failed(_)));
        assert!(!switch.is_on());
        assert_eq!(switch.turn_off(&mut fake), Turned::AlreadyOff);
        assert!(matches!(switch.escape(&mut fake), Turned::Failed(_)), "tried again, and failed again");
        fake.fail.clear();
        assert_eq!(switch.escape(&mut fake), Turned::Attached);
        assert_eq!(fake.count("attach"), 3);
        assert_eq!(fake.count("show"), 1);
    }

    #[test]
    fn after_a_show_that_failed_escape_attaches_and_does_not_show_again() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        switch.turn_on(&mut fake, 0.0, 0.0);
        fake.fail = vec!["show"];
        assert!(matches!(switch.escape(&mut fake), Turned::Failed(_)));
        assert_eq!(fake.count("attach"), 1, "the attach is made though the show failed");
        fake.fail.clear();
        assert_eq!(switch.escape(&mut fake), Turned::Attached);
        assert_eq!(fake.count("show"), 1);
        assert_eq!(fake.count("attach"), 2);
    }

    #[test]
    fn escape_after_a_failed_hide_whose_attach_failed_attaches_and_never_shows() {
        let (mut switch, mut fake) = (Switch::default(), Fake { fail: vec!["hide", "attach"], ..Fake::default() });
        assert!(matches!(switch.turn_on(&mut fake, 0.0, 0.0), Turned::Failed(_)));
        assert_eq!(switch.state(), (true, false));
        assert!(switch.holds_anything());
        fake.fail.clear();
        assert_eq!(switch.escape(&mut fake), Turned::Off);
        assert_eq!(fake.count("show"), 0);
        assert_eq!(switch.state(), (false, false));
        assert!(!switch.holds_anything());
    }

    #[test]
    fn with_escapes_among_the_turns_the_cursor_is_shown_exactly_as_often_as_it_is_hidden() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        for round in 0..7 {
            switch.turn_on(&mut fake, f64::from(round), 0.0);
            if round % 2 == 0 {
                switch.escape(&mut fake);
            } else {
                switch.turn_off(&mut fake);
            }
            switch.escape(&mut fake);
            switch.turn_off(&mut fake);
        }
        assert_eq!(fake.count("hide"), 7);
        assert_eq!(fake.count("show"), 7);
        // Every round attaches twice: its end, and the Escape after it; the last turn off of
        // each round has nothing to undo.
        assert_eq!(fake.count("attach"), 14);
        assert!(!switch.is_on());
    }

    #[test]
    fn parking_again_happens_only_while_on() {
        let (mut switch, mut fake) = (Switch::default(), Fake::default());
        assert_eq!(switch.repark(&mut fake, 1.0, 1.0), None);
        assert!(fake.calls.is_empty());
        switch.turn_on(&mut fake, 0.0, 0.0);
        assert_eq!(switch.repark(&mut fake, 1.0, 1.0), Some(Ok(())));
        assert_eq!(fake.calls, ["park", "detach", "hide", "park"]);
        assert!(switch.is_on());
    }
}

#[path = "../src/pad/rules.rs"]
mod rules;

mod the_guards {
    use super::rules::{Entry, ends_at_cursor, why_refused};

    #[test]
    fn the_cursor_ends_the_process_in_every_run_without_the_pad_and_under_the_trap_but_in_a_rescue() {
        // (trap_set, pad, rescue) -> ends
        let table = [
            ((false, false, false), true),
            ((false, false, true), true),
            ((true, false, false), true),
            ((true, false, true), true),
            ((false, true, false), false),
            ((false, true, true), false),
            ((true, true, false), true),
            ((true, true, true), false),
        ];
        for ((trap_set, pad, rescue), ends) in table {
            assert_eq!(ends_at_cursor(trap_set, pad, rescue), ends, "trap_set={trap_set} pad={pad} rescue={rescue}");
        }
    }

    /// Everything that `enter` asks for, given.
    fn all() -> Entry {
        Entry {
            permit: true,
            way_out_shown: true,
            watcher_ready: true,
            trial_not_back: false,
            asked: true,
            main_thread: true,
            view: true,
            middle: true,
        }
    }

    #[test]
    fn nothing_refuses_where_everything_is_given() {
        assert_eq!(why_refused(&all()), None);
    }

    #[test]
    fn a_t_that_the_page_did_not_ask_for_is_refused() {
        let entry = Entry { asked: false, ..all() };
        assert_eq!(why_refused(&entry), Some("the page did not ask for the pad"));
    }

    #[test]
    fn each_reason_refuses_alone() {
        let cases: [(Entry, &str); 8] = [
            (Entry { permit: false, ..all() }, "the application was not started with --sitting 5b, 5c or 5d"),
            (Entry { way_out_shown: false, ..all() }, "the page has not shown the way out"),
            (Entry { watcher_ready: false, ..all() }, "the watcher is not running"),
            (Entry { trial_not_back: true, ..all() }, "the pointer did not come back after the trial: close the harness"),
            (Entry { asked: false, ..all() }, "the page did not ask for the pad"),
            (Entry { main_thread: false, ..all() }, "not on the main thread"),
            (Entry { view: false, ..all() }, "the native view is not made"),
            (Entry { middle: false, ..all() }, "the middle of the native view is not known"),
        ];
        for (entry, why) in cases {
            assert_eq!(why_refused(&entry), Some(why));
        }
    }

    #[test]
    fn the_first_reason_in_the_order_is_the_one_given() {
        // Each reason in turn, with every later one also refusing: the earlier is given.
        let nothing = Entry::default();
        assert_eq!(why_refused(&nothing), Some("the application was not started with --sitting 5b, 5c or 5d"));
        let order = [
            "the application was not started with --sitting 5b, 5c or 5d",
            "the page has not shown the way out",
            "the watcher is not running",
            "the pointer did not come back after the trial: close the harness",
            "the page did not ask for the pad",
            "not on the main thread",
            "the native view is not made",
            "the middle of the native view is not known",
        ];
        let mut entry = Entry { trial_not_back: true, ..Entry::default() };
        let steps: [fn(&mut Entry); 8] = [
            |e| e.permit = true,
            |e| e.way_out_shown = true,
            |e| e.watcher_ready = true,
            |e| e.trial_not_back = false,
            |e| e.asked = true,
            |e| e.main_thread = true,
            |e| e.view = true,
            |e| e.middle = true,
        ];
        for (k, why) in order.iter().enumerate() {
            assert_eq!(why_refused(&entry), Some(*why), "with the first {k} given");
            steps[k](&mut entry);
        }
        assert_eq!(why_refused(&entry), None);
    }
}

/// The trackpad's tap (the plan of round 5c, section 5): whether a tap asked for is made, whether a
/// call that made one sets the breaker (the lead's decision 13 of round 5c's repair), and the guard
/// of the one function that makes it. `rules.rs` is taken in above, by its path.
mod the_tap {
    use super::rules::{BREAKER_US, Decision, FLOOR_MS, breaks, decide, ends_at_tap};

    #[test]
    fn a_run_without_the_pad_counts_every_tap_and_makes_none_whatever_else_holds() {
        assert_eq!(decide(false, false, None), Decision::Count("no_pad"));
        assert_eq!(decide(false, false, Some(1000.0)), Decision::Count("no_pad"));
        assert_eq!(decide(false, true, None), Decision::Count("no_pad"), "before the breaker");
        assert_eq!(decide(false, false, Some(7.9)), Decision::Count("no_pad"), "before the floor");
    }

    #[test]
    fn after_the_breaker_every_tap_is_counted() {
        assert_eq!(decide(true, true, None), Decision::Count("breaker"));
        assert_eq!(decide(true, true, Some(1000.0)), Decision::Count("breaker"));
        assert_eq!(decide(true, true, Some(7.9)), Decision::Count("breaker"), "before the floor");
    }

    #[test]
    fn a_tap_within_8_ms_of_the_last_made_is_counted_and_one_8_ms_after_is_made() {
        assert_eq!(decide(true, false, Some(7.9)), Decision::Count("rate"));
        assert_eq!(decide(true, false, Some(0.0)), Decision::Count("rate"));
        assert_eq!(decide(true, false, Some(8.0)), Decision::Make);
        assert_eq!(decide(true, false, Some(FLOOR_MS)), Decision::Make);
        assert_eq!(decide(true, false, Some(1000.0)), Decision::Make);
        assert_eq!(decide(true, false, None), Decision::Make, "the first tap of the start");
    }

    #[test]
    fn only_a_run_with_the_pad_and_neither_breaker_nor_floor_is_made() {
        for pad in [false, true] {
            for broken in [false, true] {
                for since in [None, Some(0.0), Some(7.9), Some(8.0), Some(500.0)] {
                    let made = decide(pad, broken, since) == Decision::Make;
                    let wanted = pad && !broken && since.is_none_or(|ms| ms >= 8.0);
                    assert_eq!(made, wanted, "pad={pad} broken={broken} since={since:?}");
                }
            }
        }
    }

    #[test]
    fn the_guard_of_the_one_function_that_makes_a_tap_ends_every_run_without_the_pad() {
        assert!(ends_at_tap(false), "a run without the pad ends with 87 before any call");
        assert!(!ends_at_tap(true), "a run with the pad goes on to the call");
    }

    #[test]
    fn the_breaker_is_a_call_of_more_than_fifty_ms() {
        assert_eq!(BREAKER_US, 50_000);
    }

    #[test]
    fn the_first_call_made_in_a_start_never_sets_the_breaker_however_long_it_takes() {
        assert!(!breaks(200_000, true), "a first call of 200 ms");
        assert!(!breaks(50_001, true), "a first call just over 50 ms");
        assert!(!breaks(u64::MAX, true), "a first call of any length");
        assert!(!breaks(0, true));
    }

    #[test]
    fn a_later_call_of_more_than_fifty_ms_sets_the_breaker_and_one_of_exactly_fifty_does_not() {
        assert!(breaks(50_001, false), "a later call of 50.001 ms");
        assert!(breaks(200_000, false), "a later call of 200 ms");
        assert!(!breaks(50_000, false), "a later call of exactly 50 ms");
        assert!(!breaks(49_999, false));
        assert!(!breaks(0, false));
    }

    #[test]
    fn only_a_later_call_over_the_breakers_bound_sets_it() {
        for first in [false, true] {
            for call_us in [0, 1, 49_999, 50_000, 50_001, 200_000, u64::MAX] {
                let wanted = !first && call_us > BREAKER_US;
                assert_eq!(breaks(call_us, first), wanted, "call_us={call_us} first={first}");
            }
        }
    }
}

/// The kind of a click (the plan of round 5d, section 3): a press where a pressure line came from 0
/// to 50 ms before the down, both included; else a click made of a tap where no touch that does not
/// rest is live; else one whose kind cannot be told. `rules.rs` is taken in above, by its path.
mod the_click {
    use super::rules::{How, PRESSURE_BEFORE_MS, how_of};

    #[test]
    fn a_pressure_line_exactly_50_ms_before_the_down_makes_a_press_and_one_of_50_1_ms_does_not() {
        assert_eq!(PRESSURE_BEFORE_MS, 50.0);
        assert_eq!(how_of(Some(50.0), 0), How::Press);
        assert_eq!(how_of(Some(50.0), 1), How::Press);
        assert_eq!(how_of(Some(50.1), 0), How::Tap, "no touch live");
        assert_eq!(how_of(Some(50.1), 1), How::Unknown, "a touch live");
    }

    #[test]
    fn a_pressure_line_at_the_downs_own_time_or_within_the_bound_makes_a_press_whatever_is_live() {
        // A played press has its pressure line at the same moment as its down.
        for live in [0, 1, 2, 5] {
            assert_eq!(how_of(Some(0.0), live), How::Press, "live={live}");
            assert_eq!(how_of(Some(15.5), live), How::Press, "live={live}");
            assert_eq!(how_of(Some(49.9), live), How::Press, "live={live}");
        }
    }

    #[test]
    fn with_no_pressure_line_in_the_session_a_click_is_a_tap_with_no_touch_live_and_unknown_with_one() {
        assert_eq!(how_of(None, 0), How::Tap);
        assert_eq!(how_of(None, 1), How::Unknown);
        assert_eq!(how_of(None, 2), How::Unknown);
    }

    #[test]
    fn a_pressure_line_too_old_or_timed_after_the_down_splits_tap_from_unknown_by_the_touches_live() {
        for age in [50.1, 51.0, 300.0, 60_000.0, -0.1, -5.0, f64::NAN] {
            assert_eq!(how_of(Some(age), 0), How::Tap, "age={age}");
            assert_eq!(how_of(Some(age), 1), How::Unknown, "age={age}");
            assert_eq!(how_of(Some(age), 3), How::Unknown, "age={age}");
        }
    }

    #[test]
    fn each_kind_has_the_word_of_the_click_line() {
        assert_eq!(How::Press.word(), "press");
        assert_eq!(How::Tap.word(), "tap");
        assert_eq!(How::Unknown.word(), "unknown");
    }
}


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
