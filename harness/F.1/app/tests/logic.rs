//! The logic of the harness, tried with the system's calls replaced. Each module is taken in
//! by its path and the library is not used, so this executable links no call on the cursor:
//! it can be run on the machine the owner works on (`cargo test --test logic`).

#![allow(dead_code)]

#[path = "../src/start.rs"]
mod start;

mod reading_the_arguments {
    use super::start::{DEFAULT_REHEARSAL, DEFAULT_SESSION, Start, read};

    fn words(line: &str) -> Vec<String> {
        line.split_whitespace().map(str::to_string).collect()
    }

    #[test]
    fn each_flag_alone_is_read_for_what_it_is() {
        assert_eq!(read(&words("--self-check")).start, Start::SelfCheck);
        assert_eq!(
            read(&words("--hold-the-pointer")).start,
            Start::Session { name: DEFAULT_SESSION.to_string(), parts: None }
        );
        assert_eq!(
            read(&words("--hold-the-pointer --session s-2")).start,
            Start::Session { name: "s-2".to_string(), parts: None }
        );
    }

    #[test]
    fn a_rehearsal_is_read_for_what_it_is_and_never_takes_the_owners_name_by_itself() {
        assert_eq!(
            read(&words("--rehearse")).start,
            Start::Rehearsal { name: DEFAULT_REHEARSAL.to_string(), parts: None }
        );
        assert_ne!(DEFAULT_REHEARSAL, DEFAULT_SESSION);
        assert_eq!(
            read(&words("--rehearse --session r-2")).start,
            Start::Rehearsal { name: "r-2".to_string(), parts: None }
        );
        let plan = read(&words("--plan --rehearse"));
        assert!(plan.plan_only);
        assert_eq!(plan.start.word(), "rehearsal");
    }

    #[test]
    fn a_rehearsal_is_refused_with_either_other_flag_in_any_order() {
        for line in [
            "--rehearse --self-check",
            "--self-check --rehearse",
            "--rehearse --hold-the-pointer",
            "--hold-the-pointer --rehearse",
            "--rehearse --self-check --hold-the-pointer",
            "--plan --rehearse --hold-the-pointer",
            "--plan --rehearse --self-check",
            "--rehearse --rehearse",
        ] {
            assert_eq!(read(&words(line)).start.word(), "refused", "{line}");
        }
    }

    #[test]
    fn the_two_flags_together_are_refused_in_either_order() {
        for line in ["--self-check --hold-the-pointer", "--hold-the-pointer --self-check"] {
            assert_eq!(read(&words(line)).start.word(), "refused", "{line}");
        }
    }

    #[test]
    fn plan_counts_only_first_and_reads_the_same_way() {
        for (line, word) in [
            ("--plan --self-check", "self-check"),
            ("--plan --hold-the-pointer", "session"),
            ("--plan --self-check --hold-the-pointer", "refused"),
            ("--plan", "refused"),
        ] {
            let plan = read(&words(line));
            assert!(plan.plan_only, "{line}");
            assert_eq!(plan.start.word(), word, "{line}");
        }
        let late = read(&words("--self-check --plan"));
        assert!(!late.plan_only);
        assert_eq!(late.start.word(), "refused");
    }

    #[test]
    fn parts_are_read_as_given_with_a_session_or_a_rehearsal() {
        assert_eq!(
            read(&words("--hold-the-pointer --session session-2 --parts 3,5,11,12,13,15,16,17")).start,
            Start::Session { name: "session-2".to_string(), parts: Some(vec![3, 5, 11, 12, 13, 15, 16, 17]) }
        );
        assert_eq!(
            read(&words("--parts 5,3,12 --rehearse")).start,
            Start::Rehearsal { name: DEFAULT_REHEARSAL.to_string(), parts: Some(vec![5, 3, 12]) }
        );
        let plan = read(&words("--plan --hold-the-pointer --parts 3,5"));
        assert!(plan.plan_only);
        assert_eq!(plan.start.word(), "session");
        // Part 19, the brush, alone or in a list (N1 of round seven).
        assert_eq!(
            read(&words("--hold-the-pointer --session session-3 --parts 19")).start,
            Start::Session { name: "session-3".to_string(), parts: Some(vec![19]) }
        );
        assert_eq!(read(&words("--plan --rehearse --parts 3,19")).start.word(), "rehearsal");
    }

    #[test]
    fn parts_with_18_or_anything_but_a_list_of_parts_is_refused() {
        for line in [
            "--rehearse --parts 18",
            "--rehearse --parts 3,18",
            "--rehearse --parts 18,3",
            "--hold-the-pointer --parts 5,18,12",
            "--rehearse --parts",
            "--rehearse --parts 3,,5",
            "--rehearse --parts 3,5,",
            "--rehearse --parts 3;5",
            "--rehearse --parts -3",
            "--rehearse --parts 0",
            "--rehearse --parts 2",
            "--rehearse --parts 20",
            "--rehearse --parts 3,3",
            "--rehearse --parts 3 --parts 5",
            "--self-check --parts 3",
            "--plan --rehearse --parts 18",
        ] {
            assert_eq!(read(&words(line)).start.word(), "refused", "{line}");
        }
    }

    #[test]
    fn anything_else_is_refused() {
        for line in [
            "",
            "--hold-the-pointer --hold-the-pointer",
            "--self-check --session s",
            "--hold-the-pointer --session",
            "--hold-the-pointer --session ../elsewhere",
            "--hold-the-pointer --session -x",
            "--hold",
            "self-check",
        ] {
            assert_eq!(read(&words(line)).start.word(), "refused", "{line:?}");
        }
    }

    #[test]
    fn a_session_keeps_the_parts_its_folder_holds_and_a_folder_without_a_build_refuses_nothing() {
        use super::start::keep_parts;
        let kept = |line: &str, held: Option<Option<Vec<i64>>>| keep_parts(read(&words(line)).start, held).word();
        // No build.json: nothing is refused for its parts.
        assert_eq!(kept("--hold-the-pointer --parts 3,5", None), "session");
        assert_eq!(kept("--rehearse", None), "rehearsal");
        // The same list, as given, or a whole session again.
        assert_eq!(kept("--hold-the-pointer --parts 3,5", Some(Some(vec![3, 5]))), "session");
        assert_eq!(kept("--rehearse", Some(None)), "rehearsal");
        // Another list, the same parts in another order, a list where the file has none, none where it has one,
        // and a list the file could not give.
        for (line, held) in [
            ("--hold-the-pointer --parts 3,5,11", Some(Some(vec![3, 5]))),
            ("--rehearse --parts 5,3", Some(Some(vec![3, 5]))),
            ("--rehearse --parts 3,5", Some(None)),
            ("--hold-the-pointer", Some(Some(vec![3, 5]))),
            ("--hold-the-pointer --parts 3,5", Some(Some(vec![]))),
        ] {
            assert_eq!(kept(line, held.clone()), "refused", "{line} with {held:?}");
        }
        // A self-check, or a start already refused, is as it was read.
        assert_eq!(kept("--self-check", Some(Some(vec![3]))), "self-check");
        assert_eq!(kept("--rehearse --parts 18", None), "refused");
    }
}

#[path = "../src/switch.rs"]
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

#[path = "../src/pen.rs"]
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
}

#[path = "../src/places.rs"]
mod places;

mod choosing_by_touch {
    use super::places::{Choosing, Layout, PenEvent, Place};

    fn ring() -> Layout {
        // Three by three; the middle is no place.
        let mut places = Vec::new();
        for (name, col, row) in
            [("NW", 0, 2), ("N", 1, 2), ("NE", 2, 2), ("W", 0, 1), ("E", 2, 1), ("SW", 0, 0), ("S", 1, 0), ("SE", 2, 0)]
        {
            let (x0, y0) = (f64::from(col) / 3.0, f64::from(row) / 3.0);
            places.push(Place { name: name.into(), x0, y0, x1: x0 + 1.0 / 3.0, y1: y0 + 1.0 / 3.0 });
        }
        Layout::Places(places)
    }

    #[test]
    fn a_touch_lit_and_lifted_on_the_target_is_a_right_choice_timed_from_the_report() {
        let mut c = Choosing::new(ring(), "NE".into());
        c.shown(1000.0);
        assert_eq!(c.event(PenEvent::Down { stroke: 1, x: 0.9, y: 0.9, t: 1300.0, rx: 1302.0 }), None);
        assert_eq!(c.lit(), Some("NE"));
        let choice = c.event(PenEvent::Up { stroke: 1, x: 0.9, y: 0.95, t: 1500.0 }).unwrap();
        assert_eq!(choice.chosen, "NE");
        assert!(choice.first_on_target && !choice.slid && !choice.cancelled);
        assert_eq!((choice.t_first_ms, choice.t_lift_ms, choice.crossed), (300.0, 500.0, 0));
    }

    #[test]
    fn a_slide_onto_the_target_is_right_and_counts_what_the_light_crossed() {
        let mut c = Choosing::new(ring(), "NE".into());
        c.shown(0.0);
        c.event(PenEvent::Down { stroke: 1, x: 0.1, y: 0.9, t: 310.0, rx: 310.0 });
        c.event(PenEvent::Move { stroke: 1, x: 0.5, y: 0.9 });
        c.event(PenEvent::Move { stroke: 1, x: 0.9, y: 0.9 });
        let choice = c.event(PenEvent::Up { stroke: 1, x: 0.9, y: 0.95, t: 350.0 }).unwrap();
        assert_eq!(choice.chosen, "NE");
        assert!(!choice.first_on_target && choice.slid);
        assert_eq!(choice.crossed, 2);
        assert_eq!((choice.first_at, choice.lift_at), ((0.1, 0.9), Some((0.9, 0.95))));
    }

    #[test]
    fn a_lift_on_nothing_withdraws_and_a_cancel_chooses_nothing() {
        let mut c = Choosing::new(ring(), "N".into());
        c.shown(0.0);
        c.event(PenEvent::Down { stroke: 1, x: 0.5, y: 0.9, t: 310.0, rx: 310.0 });
        let withdrawn = c.event(PenEvent::Up { stroke: 1, x: 0.5, y: 0.5, t: 320.0 }).unwrap();
        assert_eq!(withdrawn.chosen, "");
        assert!(!withdrawn.cancelled);
        c.shown(1000.0);
        c.event(PenEvent::Down { stroke: 2, x: 0.5, y: 0.9, t: 1310.0, rx: 1310.0 });
        let cancelled = c.event(PenEvent::Cancel { stroke: 2, t: 1320.0 }).unwrap();
        assert_eq!(cancelled.chosen, "");
        assert!(cancelled.cancelled);
        assert_eq!(cancelled.lift_at, None);
    }

    #[test]
    fn a_touch_begun_before_the_report_or_with_nothing_shown_is_no_choice() {
        let mut c = Choosing::new(ring(), "N".into());
        assert_eq!(c.event(PenEvent::Down { stroke: 1, x: 0.5, y: 0.9, t: 0.0, rx: 0.0 }), None);
        c.shown(50.0);
        assert_eq!(c.event(PenEvent::Down { stroke: 2, x: 0.5, y: 0.9, t: 40.0, rx: 40.0 }), None);
        assert_eq!(c.take_early(), Some(2), "a touch begun before the report is an early touch");
        assert_eq!(c.take_early(), None, "and is given once");
        assert_eq!(c.event(PenEvent::Up { stroke: 2, x: 0.5, y: 0.9, t: 60.0 }), None);
        // A touch begun less than 300 ms after the report is early too, and the target stays shown.
        assert_eq!(c.event(PenEvent::Down { stroke: 3, x: 0.5, y: 0.9, t: 349.0, rx: 349.0 }), None);
        assert_eq!(c.take_early(), Some(3));
        assert_eq!(c.event(PenEvent::Up { stroke: 3, x: 0.5, y: 0.9, t: 360.0 }), None);
        assert_eq!(c.shown_at(), Some(50.0));
        // The next touch, 300 ms or more after the report, is a choice.
        c.event(PenEvent::Down { stroke: 4, x: 0.5, y: 0.9, t: 350.0, rx: 350.0 });
        assert_eq!(c.take_early(), None);
        assert!(c.event(PenEvent::Up { stroke: 4, x: 0.5, y: 0.9, t: 380.0 }).is_some());
        // And none until the page reports the next target shown.
        c.event(PenEvent::Down { stroke: 5, x: 0.5, y: 0.9, t: 900.0, rx: 900.0 });
        assert_eq!(c.event(PenEvent::Up { stroke: 5, x: 0.5, y: 0.9, t: 950.0 }), None);
    }

    #[test]
    fn a_finger_already_down_at_the_report_is_an_early_touch_that_lights_nothing_and_chooses_nothing() {
        // X6 of the build's fifth round.
        let mut c = Choosing::new(ring(), "N".into());
        assert_eq!(c.event(PenEvent::Down { stroke: 1, x: 0.5, y: 0.9, t: 0.0, rx: 0.0 }), None);
        c.shown_while(50.0, Some(1));
        assert_eq!(c.take_early(), Some(1), "the finger down at the report is an early touch");
        assert_eq!(c.take_early(), None, "and is given once");
        assert_eq!(c.event(PenEvent::Move { stroke: 1, x: 0.5, y: 0.95 }), None);
        assert_eq!(c.lit(), None, "it gets no light");
        assert_eq!(c.event(PenEvent::Up { stroke: 1, x: 0.5, y: 0.9, t: 600.0 }), None, "and makes no choice");
        // With no finger down at the report there is none, and the next touch in time is a choice.
        let mut c = Choosing::new(ring(), "N".into());
        c.shown_while(0.0, None);
        assert_eq!(c.take_early(), None);
        c.event(PenEvent::Down { stroke: 2, x: 0.5, y: 0.9, t: 400.0, rx: 400.0 });
        assert!(c.event(PenEvent::Up { stroke: 2, x: 0.5, y: 0.9, t: 420.0 }).is_some());
    }

    #[test]
    fn the_lift_of_an_early_touch_leaves_the_touch_held_as_it_is() {
        let mut c = Choosing::new(ring(), "N".into());
        c.shown(0.0);
        c.event(PenEvent::Down { stroke: 1, x: 0.5, y: 0.9, t: 100.0, rx: 100.0 });
        c.event(PenEvent::Down { stroke: 2, x: 0.5, y: 0.9, t: 400.0, rx: 400.0 });
        assert_eq!(c.event(PenEvent::Up { stroke: 1, x: 0.5, y: 0.9, t: 410.0 }), None);
        assert_eq!(c.event(PenEvent::Up { stroke: 2, x: 0.5, y: 0.9, t: 420.0 }).map(|choice| choice.chosen), Some("N".into()));
    }

    #[test]
    fn a_place_reaching_the_edge_holds_it_and_a_centre_is_given_in_pad_units() {
        let ring = ring();
        assert_eq!(ring.at(0.5, 1.0), Some("N".into()));
        assert_eq!(ring.at(1.0, 0.0), Some("SE".into()));
        assert_eq!(ring.at(0.5, 0.5), None);
        assert_eq!(ring.centre("SW"), Some((1.0 / 6.0, 1.0 / 6.0)));
        let tiles = Layout::Tiles { cols: 4, rows: 4, side_x: 0.25, side_y: 0.25 };
        assert_eq!(tiles.at(1.0, 0.0), Some("3,3".into()));
        assert_eq!(tiles.centre("1,0"), Some((0.375, 0.875)));
    }

    #[test]
    fn tiles_are_named_from_the_top_left_and_the_miss_is_measured_in_tiles() {
        let tiles = Layout::Tiles { cols: 10, rows: 5, side_x: 0.1, side_y: 0.2 };
        assert_eq!(tiles.at(0.05, 0.95), Some("0,0".into()));
        assert_eq!(tiles.at(0.95, 0.05), Some("9,4".into()));
        assert_eq!(Layout::tiles_apart("0,0", "3,4"), Some(5.0));
        let mut c = Choosing::new(tiles, "2,1".into());
        c.shown(0.0);
        c.event(PenEvent::Down { stroke: 1, x: 0.05, y: 0.75, t: 301.0, rx: 301.0 });
        let choice = c.event(PenEvent::Up { stroke: 1, x: 0.25, y: 0.75, t: 302.0 }).unwrap();
        assert_eq!(choice.chosen, "2,1");
        assert_eq!(choice.off_tiles, Some(2.0));
        assert!(choice.slid);
    }
}

#[path = "../src/corner.rs"]
mod corner;

/// A rehearsal's window that stands aside (harness/F.1/SESSION.md, "A rehearsal's window stands
/// aside"): the corner rule, the fitted size and `seen`, with unit F.6's cases in this harness's
/// sizes (1,100 by 720, the least window's 960 by 600, and R's 1,000 by 640), and this machine's
/// screen of 1,440 by 900 points.
mod the_window_that_stands_aside {
    use super::corner::{BOUND, CORNER, Rect, corner, fitted, over, part, placed, seen};

    fn rect(left: f64, top: f64, width: f64, height: f64) -> Rect {
        Rect { left, top, width, height }
    }

    /// This machine's one screen: 1,440 by 900 points, its working area the whole of it.
    const MAIN: Rect = Rect { left: 0.0, top: 0.0, width: 1_440.0, height: 900.0 };
    /// The same screen with a Dock of 64 on the left, and with a menu bar of 24 and a Dock of 70 below.
    const DOCK_LEFT: Rect = Rect { left: 64.0, top: 0.0, width: 1_376.0, height: 900.0 };
    const DOCK_BELOW: Rect = Rect { left: 0.0, top: 24.0, width: 1_440.0, height: 806.0 };
    const NORMAL: (f64, f64) = (1_100.0, 720.0);
    const LEAST: (f64, f64) = (960.0, 600.0);
    const R: (f64, f64) = (1_000.0, 640.0);

    #[test]
    fn the_corner_is_24_and_the_bound_26() {
        assert_eq!(CORNER, 24.0);
        assert_eq!(BOUND, 26.0);
    }

    #[test]
    fn the_page_keeps_the_size_it_had_under_a_title_bar_fitted_to_the_working_area() {
        // This machine: a title bar of 32 leaves 868 of the 900, more than 720, so the page keeps
        // 1,100 by 720.
        assert_eq!(fitted(NORMAL, MAIN, (0.0, 32.0)), NORMAL);
        // Unit F.6's window of 1,440 by 900 had 1,440 by 868.
        assert_eq!(fitted((1_440.0, 900.0), MAIN, (0.0, 32.0)), (1_440.0, 868.0));
        // A Dock below still leaves room for 720.
        assert_eq!(fitted(NORMAL, DOCK_BELOW, (0.0, 32.0)), NORMAL);
        // A small working area cuts both sides.
        assert_eq!(fitted(NORMAL, rect(0.0, 25.0, 1_024.0, 743.0), (0.0, 32.0)), (1_024.0, 711.0));
    }

    #[test]
    fn on_this_screen_each_size_puts_its_upper_right_corner_at_the_lower_left_and_a_square_of_24_is_seen() {
        assert_eq!(corner(MAIN, NORMAL), (-1_076.0, 876.0));
        assert_eq!(corner(MAIN, LEAST), (-936.0, 876.0));
        assert_eq!(corner(MAIN, R), (-976.0, 876.0));
        for size in [NORMAL, LEAST, R] {
            let frame = placed(MAIN, size);
            assert_eq!((frame.width, frame.height), size);
            assert_eq!(seen(frame, MAIN, &[]), (24.0, 24.0), "{size:?}");
            assert!(!over(seen(frame, MAIN, &[])));
        }
    }

    #[test]
    fn a_size_set_with_its_left_edge_kept_leaves_nothing_on_the_screen_or_shows_more_than_the_corner() {
        // The least window set as a session sets it, keeping the left edge of the window aside: its
        // right edge is then 116 points off the screen, and the page would have no frames.
        assert_eq!(seen(rect(-1_076.0, 876.0, 960.0, 600.0), MAIN, &[]), (0.0, 0.0));
        // Back to 1,100 from the least window's place: 164 points of its width.
        assert_eq!(seen(rect(-936.0, 876.0, 1_100.0, 720.0), MAIN, &[]), (164.0, 24.0));
        assert!(over(seen(rect(-936.0, 876.0, 1_100.0, 720.0), MAIN, &[])));
    }

    #[test]
    fn a_dock_on_the_left_moves_the_corner_right_and_the_strip_behind_it_is_not_seen() {
        for size in [NORMAL, LEAST, R] {
            let frame = placed(DOCK_LEFT, size);
            assert_eq!((frame.left + frame.width, frame.top), (88.0, 876.0));
            // On the whole screen 88 points of its width lie; on the working area, the corner alone.
            assert_eq!(part(frame, MAIN), (88.0, 24.0));
            assert_eq!(seen(frame, DOCK_LEFT, &[]), (24.0, 24.0));
        }
    }

    #[test]
    fn a_dock_below_puts_the_corner_above_it_and_the_strip_behind_it_is_not_seen() {
        let frame = placed(DOCK_BELOW, NORMAL);
        assert_eq!((frame.left, frame.top), (-1_076.0, 806.0));
        assert_eq!(part(frame, MAIN), (24.0, 94.0));
        assert_eq!(seen(frame, DOCK_BELOW, &[]), (24.0, 24.0));
        for size in [LEAST, R] {
            assert_eq!(seen(placed(DOCK_BELOW, size), DOCK_BELOW, &[]), (24.0, 24.0));
        }
    }

    #[test]
    fn a_part_that_lies_on_the_dock_alone_is_not_seen() {
        let frame = rect(-1_076.0, 830.0, 1_100.0, 720.0);
        assert_eq!(part(frame, MAIN), (24.0, 70.0));
        assert_eq!(seen(frame, DOCK_BELOW, &[]), (0.0, 0.0));
    }

    #[test]
    fn a_screen_to_the_left_or_below_on_which_the_rest_of_the_window_lies_is_over_the_bound() {
        let frame = placed(MAIN, NORMAL);
        let left = rect(-1_920.0, 0.0, 1_920.0, 1_080.0);
        assert_eq!(part(frame, left), (1_076.0, 204.0));
        assert_eq!(seen(frame, MAIN, &[left]), (1_076.0, 204.0));
        assert!(over(seen(frame, MAIN, &[left])));
        let below = rect(0.0, 900.0, 1_440.0, 900.0);
        assert_eq!(seen(frame, MAIN, &[below]), (24.0, 696.0));
        assert!(over(seen(frame, MAIN, &[below])));
    }

    #[test]
    fn a_screen_to_the_right_leaves_the_corner_as_it_is() {
        let frame = placed(MAIN, NORMAL);
        let right = rect(1_440.0, 0.0, 1_920.0, 1_080.0);
        assert_eq!(part(frame, right), (0.0, 0.0));
        assert_eq!(seen(frame, MAIN, &[right]), (24.0, 24.0));
    }

    #[test]
    fn a_frame_brought_back_onto_the_main_screen_is_over_the_bound() {
        assert_eq!(seen(rect(0.0, 0.0, 1_100.0, 720.0), MAIN, &[]), (1_100.0, 720.0));
        assert!(over(seen(rect(0.0, 0.0, 1_100.0, 720.0), MAIN, &[])));
        assert!(over(seen(rect(0.0, 24.0, 1_100.0, 720.0), DOCK_BELOW, &[])));
        // Pulled right, or pushed up, beyond the room for rounding; and within it.
        assert!(over(seen(rect(-1_040.0, 876.0, 1_100.0, 720.0), MAIN, &[])));
        assert!(over(seen(rect(-1_076.0, 850.0, 1_100.0, 720.0), MAIN, &[])));
        assert!(!over(seen(rect(-1_074.0, 874.0, 1_100.0, 720.0), MAIN, &[])));
        assert!(over(seen(rect(-1_073.5, 876.0, 1_100.0, 720.0), MAIN, &[])));
    }

    #[test]
    fn a_thin_strip_over_the_bound_on_one_screen_is_seen_before_a_larger_corner() {
        let frame = placed(MAIN, NORMAL);
        // A screen whose top edge meets the window's bottom 1 point deep, 30 points of it wide.
        let strip = rect(-1_076.0, 1_595.0, 30.0, 500.0);
        assert_eq!(part(frame, strip), (30.0, 1.0));
        assert_eq!(seen(frame, MAIN, &[strip]), (30.0, 1.0));
        assert!(over(seen(frame, MAIN, &[strip])));
    }

    #[test]
    fn a_frame_on_no_screen_sees_nothing() {
        assert_eq!(seen(rect(-2_000.0, 1_000.0, 1_100.0, 720.0), MAIN, &[]), (0.0, 0.0));
        // Level with the screen's corner, touching it at a point alone.
        assert_eq!(seen(rect(-1_100.0, 900.0, 1_100.0, 720.0), MAIN, &[]), (0.0, 0.0));
    }
}
