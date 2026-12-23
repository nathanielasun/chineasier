//! The player of a rehearsal: an owner who does each part rightly, made up. The page tells it
//! what it waits for (the command `asks`, which only a rehearsal's page sends), and the player
//! gives it through the functions that the native paths call once they have taken an event
//! apart: touches (`capture::take_touch`), pressure, slides, pinches and clicks, the scans of the
//! private path as 96-byte records in the form the reader reads (`reader::take_scan`), keys and
//! Shift (`keys::take_key_down`, `keys::take_shift`, and `keys::heard` for what the page would
//! hear), the notices of focus, sleep and waking (`session::focus`, `will_sleep`, `did_wake`),
//! the answers to the terminal's questions, and the moves of a finger that carry the made-up
//! pointer where the cursor is attached.
//!
//! The private module of `rehearsal.rs`: it is made in `rehearsal::run` alone, and nothing else
//! can name it.
//!
//! A touch reaches the view, as AppKit's would, only where it begins while the view is hit, in
//! write mode; a touch that began there is followed to its end even where write mode ends
//! meanwhile. Every played event takes its time from the application's clock as it is played,
//! two milliseconds before it is received.

use std::sync::mpsc::{self, Receiver};
use std::time::Duration;

use serde_json::Value;

use crate::capture::{self, Scroll, Touch};
use crate::clock::now_ms;
use crate::pen::Phase;
use crate::places::Layout;
use crate::{core, fields, keys, log, mode, reader, session, view};

/// The made-up trackpad, in mm, and in the points that AppKit gives a touch's device size in.
const PAD_MM: (f64, f64) = (160.0, 100.0);
const POINTS_PER_MM: f64 = 72.0 / 25.4;
const PAD_PT: (f64, f64) = (PAD_MM.0 * POINTS_PER_MM, PAD_MM.1 * POINTS_PER_MM);
/// How often a moving finger is sampled, as the trackpad does at about 120 per second.
const SAMPLE_MS: u64 = 8;
/// How long before it is received an event is taken to have happened.
const EVENT_AGE_MS: f64 = 2.0;
/// Points of the screen the pointer moves for a point of the pad.
const TRACKING: f64 = 1.5;

/// The strokes the player writes at each step of part 19: the eight characters' own counts
/// (十 2, 三 3, 小 3, 口 3, 日 4, 永 5, 好 6, 我 7), and thirty on the free page.
const BRUSH_STROKES: [u32; 9] = [2, 3, 3, 3, 4, 5, 6, 7, 30];

/// Virtual key codes of the keys the player presses.
const KEY_RETURN: u16 = 36;
const KEY_T: u16 = 17;
const KEY_ESCAPE: u16 = 53;
const SHIFT_LEFT: u16 = 56;
const SHIFT_RIGHT: u16 = 60;

/// One wait of the page that a hand, the keyboard or the system would answer.
#[derive(Debug, Clone)]
pub struct Ask {
    pub wait: String,
    pub detail: Value,
    pub part: i64,
    pub tag: String,
}

/// The answer the player gives to a question, as an owner for whom each part went rightly:
/// yes where the statement holds on yes, no where it holds on no.
#[must_use]
pub fn answer(name: &str) -> Option<i32> {
    match name {
        "trial_pointer_vanished"
        | "trial_pointer_came_back"
        | "trial_pointer_seen_moving"
        | "s009_trial_alert_heard"
        | "s017_seen_moving"
        | "s023_right" => Some(1),
        "s006_seen" | "s008_lag" | "s009_alert_sounded" | "s015_seen" | "s023_lag" | "s023_seen" => Some(0),
        _ if name.starts_with("s016_flash_") => Some(0),
        _ if name.starts_with("s018_") && name.ends_with("_seen_moving") => Some(1),
        _ => None,
    }
}

/// A finger on the made-up pad.
#[derive(Debug, Clone)]
struct Finger {
    /// The private path's identifier of the contact.
    id: i32,
    x: f64,
    y: f64,
    resting: bool,
    /// The force the private path reads, at byte 52 of the record.
    pressure: f32,
    /// The stroke of the documented path, where the touch reached the view.
    stroke: Option<u64>,
}

pub struct Player {
    asks: Receiver<Ask>,
    seed: u64,
    frame: i32,
    next_id: i32,
    fingers: Vec<Finger>,
    /// The strokes written in part 19 so far, which choose each one's greatest force in turn.
    brush_strokes: usize,
}

/// Runs `work` on the main thread, as AppKit's events and Tauri's commands run, and waits for it.
fn on_main<R: Send + 'static>(work: impl FnOnce() -> R + Send + 'static) -> Option<R> {
    let (sender, receiver) = mpsc::sync_channel(1);
    mode::on_main(move || {
        let _ = sender.send(work());
    });
    receiver.recv_timeout(Duration::from_secs(10)).ok()
}

fn pause(ms: u64) {
    std::thread::sleep(Duration::from_millis(ms));
}

fn times() -> (f64, f64) {
    let rx = now_ms();
    (rx - EVENT_AGE_MS, rx)
}

/// The virtual key code of a key the page waits for, by the name the page gives it.
fn page_key(name: &str) -> Option<u16> {
    Some(match name {
        "Return" => KEY_RETURN,
        "Space" => 49,
        "Y" => 16,
        "N" => 45,
        "1" => 18,
        "2" => 19,
        "3" => 20,
        "E" => 14,
        "F" => 3,
        _ => return None,
    })
}

impl Player {
    pub fn new(asks: Receiver<Ask>) -> Self {
        Player { asks, seed: 0x2545_f491_4f6c_dd1d, frame: 1, next_id: 1, fingers: Vec::new(), brush_strokes: 0 }
    }

    /// Plays each wait the page names, in turn, for the life of the process.
    pub fn run(mut self) {
        while let Ok(ask) = self.asks.recv() {
            log::put("diag", fields! {"name" => "played", "wait" => ask.wait.clone(), "detail" => ask.detail.clone()});
            self.play(&ask);
        }
    }

    /// A number from 0 to 1, the same each rehearsal.
    fn random(&mut self) -> f64 {
        self.seed ^= self.seed << 13;
        self.seed ^= self.seed >> 7;
        self.seed ^= self.seed << 17;
        (self.seed >> 11) as f64 / (1u64 << 53) as f64
    }

    fn play(&mut self, ask: &Ask) {
        let wait = ask.wait.as_str();
        let detail = &ask.detail;
        let text = |name: &str| detail.get(name).and_then(Value::as_str).unwrap_or("").to_string();
        if let Some(keys) = detail.get("keys").and_then(Value::as_array) {
            self.key_of(wait, keys);
            return;
        }
        match wait {
            "hold" => self.press(KEY_T, false),
            "trial_touch" => self.tap(0.15, 0.15),
            "touch" | "device" => self.touch_asked(ask.part, &text("tag")),
            "strokes" => {
                let index = detail.get("index").and_then(Value::as_u64).unwrap_or(0);
                self.stroke_asked(ask.part, &ask.tag, index);
            }
            "choice" | "choices" => self.choose(),
            "clicks" => self.click(),
            "palms" => self.palm(detail.get("left").and_then(Value::as_i64).unwrap_or(1)),
            "focus_away" => self.focus_away(),
            "focus_back" => {
                on_main(|| session::focus(true));
            }
            "taps" => self.shift_tap(if text("key") == "ShiftRight" { SHIFT_RIGHT } else { SHIFT_LEFT }),
            "keys" => self.part9_key(&text("key")),
            "escape" => self.press(KEY_ESCAPE, false),
            "ten_minutes" if detail.get("choose").is_some() => self.choose(),
            "ten_minutes" if detail.get("write").is_some() => self.character(),
            w if w.starts_with("window_") => self.armed(&text("key")),
            "sleep" => {
                self.armed("S");
                on_main(session::will_sleep);
            }
            "wake" => {
                on_main(session::did_wake);
            }
            "countdown" => {
                let ms = detail.get("ms").and_then(Value::as_f64).unwrap_or(0.0);
                self.meanwhile(&text("doing"), ms);
            }
            "kill_stroke" => self.kill_stroke(),
            "brush" => self.brush(detail),
            "quit" => {
                // The rehearsal's own end, with 0, cannot hang (SESSION.md, "An end that cannot
                // hang"): begun before the application is asked to end. Where another end has
                // begun already, it is left to that end.
                if super::begin_end(0) {
                    on_main(session::close);
                }
            }
            other => {
                eprintln!("f1-harness: the rehearsal's player has nothing to play for the wait `{other}`");
                log::put("diag", fields! {"name" => "not_played", "wait" => other});
            }
        }
    }

    // Keys -------------------------------------------------------------------------------

    /// A wait for one of the page's keys: an answer by the table, else the first key named.
    fn key_of(&mut self, wait: &str, keys: &[Value]) {
        let names: Vec<&str> = keys.iter().filter_map(Value::as_str).collect();
        let name = match wait.strip_prefix("answer:") {
            Some(question) => match answer(question) {
                Some(1) => "Y",
                Some(_) => "N",
                None => {
                    eprintln!("f1-harness: the rehearsal's player has no answer to `{question}`, and answers no");
                    "N"
                }
            },
            None => names.first().copied().unwrap_or("Return"),
        };
        if let Some(code) = page_key(name) {
            self.press(code, false);
        }
    }

    /// Shift going down or up: what the monitor reads, and what the page hears.
    fn shift(&mut self, code: u16, down: bool) {
        on_main(move || {
            let (t, rx) = times();
            keys::take_shift(code, down, t, rx);
        });
        keys::heard(keys::code_of(code), down, now_ms());
    }

    /// A key pressed, with Shift held where `shift`: what the monitor reads, and what the page
    /// hears of it going down and up.
    fn press(&mut self, code: u16, shift: bool) {
        if shift {
            self.shift(SHIFT_LEFT, true);
        }
        on_main(move || {
            let (t, rx) = times();
            keys::take_key_down(code, false, shift, t, rx);
        });
        keys::heard(keys::code_of(code), true, now_ms());
        pause(15);
        keys::heard(keys::code_of(code), false, now_ms());
        if shift {
            self.shift(SHIFT_LEFT, false);
        }
    }

    fn shift_tap(&mut self, code: u16) {
        self.shift(code, true);
        pause(40);
        self.shift(code, false);
    }

    /// A key of part 9 by the name the page shows. The keyboard's layout is never changed by a
    /// rehearsal, so the same places are pressed under each layout's name.
    fn part9_key(&mut self, name: &str) {
        let (code, shift) = match name {
            "Z" => (6, false),
            "Delete" => (51, false),
            "Shift Z" => (6, true),
            "Shift Delete" => (51, true),
            "Q" => (12, false),
            "/" => (44, false),
            "`" => (50, false),
            _ => (6, false),
        };
        self.press(code, shift);
    }

    /// A key a part has armed: M, R, F or S.
    fn armed(&mut self, name: &str) {
        let code = match name {
            "M" => 46,
            "R" => 15,
            "F" => 3,
            "S" => 1,
            _ => return,
        };
        self.press(code, false);
    }

    // Fingers ----------------------------------------------------------------------------

    /// One scan of the private path with every finger down, in the reader's record of 96 bytes,
    /// while the reader runs.
    fn scan(&mut self) {
        if !reader::running() {
            return;
        }
        let at_s = (now_ms() - EVENT_AGE_MS) / 1000.0;
        let frame = self.frame;
        self.frame += 1;
        let mut bytes = Vec::with_capacity(self.fingers.len() * reader::RECORD);
        for finger in &self.fingers {
            let mut record = [0u8; reader::RECORD];
            record[0..4].copy_from_slice(&frame.to_le_bytes());
            record[8..16].copy_from_slice(&at_s.to_le_bytes());
            record[16..20].copy_from_slice(&finger.id.to_le_bytes());
            // The state of a contact touching the pad.
            record[20..24].copy_from_slice(&4i32.to_le_bytes());
            record[32..36].copy_from_slice(&(finger.x as f32).to_le_bytes());
            record[36..40].copy_from_slice(&(finger.y as f32).to_le_bytes());
            record[48..52].copy_from_slice(&(0.4 + finger.pressure * 0.5).to_le_bytes());
            record[52..56].copy_from_slice(&finger.pressure.to_le_bytes());
            bytes.extend_from_slice(&record);
        }
        let given = i32::try_from(self.fingers.len()).unwrap_or(0);
        reader::take_scan(given, false, &bytes, at_s, frame, now_ms());
    }

    /// The documented path's event of one finger.
    fn touch(&mut self, index: usize, phase: Phase) {
        let finger = self.fingers[index].clone();
        let stroke = on_main(move || {
            let stroke = match (phase, finger.stroke) {
                (Phase::Began, _) if view::HIT.load(std::sync::atomic::Ordering::SeqCst) => {
                    Some(core::with(core::Core::new_stroke))
                }
                (Phase::Began, _) | (_, None) => None,
                (_, Some(stroke)) => Some(stroke),
            };
            if let (Some(stroke), Some(pad)) = (stroke, core::view()) {
                let (t, rx) = times();
                let touch = Touch { t, rx, phase, stroke, x: finger.x, y: finger.y, resting: finger.resting, device_pt: PAD_PT };
                capture::take_touch(&pad, &touch);
            }
            stroke
        })
        .flatten();
        if let Some(finger) = self.fingers.get_mut(index) {
            finger.stroke = stroke;
        }
    }

    fn down(&mut self, x: f64, y: f64, resting: bool, pressure: f32) -> i32 {
        let id = self.next_id;
        self.next_id = if self.next_id >= 60 { 1 } else { self.next_id + 1 };
        self.fingers.push(Finger { id, x, y, resting, pressure, stroke: None });
        self.scan();
        self.touch(self.fingers.len() - 1, Phase::Began);
        id
    }

    fn move_to(&mut self, id: i32, x: f64, y: f64, pressure: f32) {
        let Some(index) = self.fingers.iter().position(|f| f.id == id) else {
            return;
        };
        let (dx, dy) = (x - self.fingers[index].x, y - self.fingers[index].y);
        let finger = &mut self.fingers[index];
        finger.x = x.clamp(0.0, 1.0);
        finger.y = y.clamp(0.0, 1.0);
        finger.pressure = pressure;
        // One finger alone carries the pointer, where the cursor is attached.
        if self.fingers.len() == 1
            && let Some(mut made_up) = super::cursor()
        {
            made_up.finger(dx * PAD_PT.0 * TRACKING, -dy * PAD_PT.1 * TRACKING);
        }
        self.scan();
        self.touch(index, Phase::Moved);
    }

    fn up(&mut self, id: i32) {
        let Some(index) = self.fingers.iter().position(|f| f.id == id) else {
            return;
        };
        self.touch(index, Phase::Ended);
        self.fingers.remove(index);
        self.scan();
    }

    /// A finger drawn from one point to another in `samples` steps of SAMPLE_MS, with the
    /// force wavering a little about `pressure`, and lifted where `lift`.
    fn draw(&mut self, from: (f64, f64), to: (f64, f64), samples: u32, pressure: f32, lift: bool) -> i32 {
        let id = self.down(from.0, from.1, false, pressure * 0.8);
        self.carry(id, from, to, samples, pressure);
        if lift {
            self.up(id);
        }
        id
    }

    /// Carries the finger `id` from one point to another in `samples` steps.
    fn carry(&mut self, id: i32, from: (f64, f64), to: (f64, f64), samples: u32, pressure: f32) {
        for step in 1..=samples {
            pause(SAMPLE_MS);
            let k = f64::from(step) / f64::from(samples);
            let waver = 1.0 + 0.04 * (f64::from(step) * 0.9).sin();
            let force = (f64::from(pressure) * waver) as f32;
            self.move_to(id, from.0 + (to.0 - from.0) * k, from.1 + (to.1 - from.1) * k, force);
        }
    }

    fn tap(&mut self, x: f64, y: f64) {
        let id = self.down(x, y, false, 0.25);
        self.carry(id, (x, y), (x + 0.004, y + 0.003), 2, 0.25);
        self.up(id);
    }

    /// A stroke somewhere on the pad: slow ones longer in time, fast ones longer in space.
    fn stroke(&mut self, slow: bool, pressure: f32) {
        let from = (0.15 + 0.4 * self.random(), 0.2 + 0.5 * self.random());
        let angle = self.random() * std::f64::consts::TAU;
        let length = if slow { 0.25 } else { 0.35 };
        let to = ((from.0 + length * angle.cos()).clamp(0.05, 0.95), (from.1 + length * angle.sin()).clamp(0.05, 0.95));
        self.draw(from, to, if slow { 24 } else { 8 }, pressure, true);
    }

    fn stroke_asked(&mut self, part: i64, tag: &str, index: u64) {
        match (part, tag) {
            (1, "light") => self.stroke(index.is_multiple_of(2), 0.12),
            (1, "firm") => self.stroke(index.is_multiple_of(2), 0.75),
            (1, _) => self.stroke(index.is_multiple_of(2), 0.32),
            (5, "down1" | "down2") => self.stroke_with_palm(index.is_multiple_of(2)),
            (7, _) => self.hook(),
            _ => self.stroke(true, 0.32),
        }
    }

    /// A stroke of part 5's blocks with the palm down, as the page asks for it (W5 of the build's
    /// fifth round): the finger goes down and starts to draw, the heel of the hand then rests on
    /// the pad's lower part while the finger draws on, and both lift after.
    fn stroke_with_palm(&mut self, slow: bool) {
        let from = (0.15 + 0.4 * self.random(), 0.35 + 0.4 * self.random());
        let angle = self.random() * std::f64::consts::TAU;
        let length = if slow { 0.25 } else { 0.35 };
        let to = ((from.0 + length * angle.cos()).clamp(0.05, 0.7), (from.1 + length * angle.sin()).clamp(0.3, 0.95));
        let samples: u32 = if slow { 24 } else { 8 };
        let before = 2;
        let k = f64::from(before) / f64::from(samples);
        let at = (from.0 + (to.0 - from.0) * k, from.1 + (to.1 - from.1) * k);
        let id = self.down(from.0, from.1, false, 0.32 * 0.8);
        self.carry(id, from, at, before, 0.32);
        let palm = self.down(0.85, 0.1, true, 0.55);
        self.carry(id, at, to, samples - before, 0.32);
        self.up(palm);
        self.up(id);
    }

    /// A short stroke down that ends in a small, sharp hook to the left.
    fn hook(&mut self) {
        let x = 0.3 + 0.4 * self.random();
        let id = self.down(x, 0.7, false, 0.25);
        self.carry(id, (x, 0.7), (x, 0.45), 12, 0.32);
        self.carry(id, (x, 0.45), (x - 0.05, 0.47), 4, 0.36);
        self.up(id);
    }

    /// A character of three short strokes.
    fn character(&mut self) {
        for (from, to) in [((0.35, 0.65), (0.65, 0.65)), ((0.5, 0.75), (0.5, 0.3)), ((0.35, 0.45), (0.65, 0.4))] {
            self.draw(from, to, 10, 0.32, true);
            pause(20);
        }
    }

    /// A click: a finger set down, pressed until the pad clicks, and let go.
    fn click(&mut self) {
        let (x, y) = (0.45 + 0.1 * self.random(), 0.4 + 0.1 * self.random());
        let id = self.down(x, y, false, 0.4);
        for (value, stage) in [(0.3f32, 0isize), (0.7, 0), (1.0, 1)] {
            pause(SAMPLE_MS);
            on_main(move || {
                let (t, rx) = times();
                capture::take_pressure(t, rx, value, stage);
            });
        }
        on_main(|| {
            let (t, rx) = times();
            capture::take_click(t, rx, "down", 1);
        });
        self.carry(id, (x, y), (x + 0.002, y), 3, 0.9);
        on_main(|| {
            let (t, rx) = times();
            capture::take_pressure(t, rx, 0.2, 0);
            capture::take_click(t, rx, "up", 0);
        });
        self.up(id);
    }

    /// Part 5's slow stroke: drawn on while the palm is set down and lifted; the stroke lifts
    /// after the last palm. The finger draws on for longer than the application waits between two
    /// palms' arrivals before the palm comes down, so that each arrival is counted (`reader.rs`),
    /// and at a speed in time and not by the step, so that it has travelled more than the 4 mm in
    /// 200 ms that an arrival asks of it (X2 of the build's fifth round, and Y1 of its last pass)
    /// however slowly the steps come. After the last palm it draws on for longer than the 100 ms
    /// after an arrival that the reckoning reads, as the page reads on after the fifth count (X3),
    /// so that the log shows it.
    fn palm(&mut self, left: i64) {
        /// How fast the finger draws before a palm, in widths of the pad a second: 32 mm/s on the
        /// made-up pad, 6.4 mm in 200 ms, so that a step that comes late at the window's edge still
        /// leaves it over the bar of 4 mm. Five palms take it from 0.2 of the pad's width to about 0.8.
        const DRAW_PER_S: f64 = 0.2;
        let pen = match self.fingers.iter().find(|f| !f.resting) {
            Some(f) => f.id,
            None => self.draw((0.15, 0.5), (0.2, 0.52), 6, 0.32, false),
        };
        let mut at = self.fingers.iter().find(|f| f.id == pen).map_or((0.2, 0.5), |f| (f.x, f.y));
        let began = now_ms();
        let mut last = began;
        while now_ms() - began < 340.0 {
            pause(SAMPLE_MS);
            let now = now_ms();
            let next = ((at.0 + DRAW_PER_S * (now - last) / 1000.0).min(0.9), at.1);
            last = now;
            self.move_to(pen, next.0, next.1, 0.32);
            at = next;
        }
        let palm = self.down(0.85, 0.12, true, 0.55);
        let next = ((at.0 + 0.03).min(0.9), at.1);
        self.carry(pen, at, next, 6, 0.32);
        self.up(palm);
        let on = ((next.0 + 0.02).min(0.95), next.1);
        self.carry(pen, next, on, 4, 0.32);
        if left <= 1 {
            self.carry(pen, on, ((on.0 + 0.02).min(0.95), on.1), 20, 0.32);
            self.up(pen);
        }
    }

    /// A touch asked for: where part 10 says, a slide or a pinch of part 14, else a tap.
    fn touch_asked(&mut self, part: i64, tag: &str) {
        match part {
            10 => {
                let (place, kind) = tag.split_once('/').unwrap_or((tag, "rim"));
                let (rim, inward) = (0.015, if kind == "inward" { 0.1 } else { 0.0 });
                let (x, y) = match place {
                    "NW" => (rim + inward, 1.0 - rim - inward * 1.6),
                    "N" => (0.5, 1.0 - rim - inward * 1.6),
                    "NE" => (1.0 - rim - inward, 1.0 - rim - inward * 1.6),
                    "E" => (1.0 - rim - inward, 0.5),
                    "SE" => (1.0 - rim - inward, rim + inward * 1.6),
                    "S" => (0.5, rim + inward * 1.6),
                    "SW" => (rim + inward, rim + inward * 1.6),
                    _ => (rim + inward, 0.5),
                };
                let jitter = 0.01 * (self.random() - 0.5);
                self.tap(x + jitter, y - jitter);
            }
            14 if tag.starts_with("slide") => self.slide(),
            14 => self.pinch(),
            _ => {
                let (x, y) = (0.4 + 0.2 * self.random(), 0.4 + 0.2 * self.random());
                self.tap(x, y);
            }
        }
    }

    /// Two fingers slid up the pad together, with the slide's events and its momentum after.
    fn slide(&mut self) {
        let a = self.down(0.42, 0.3, false, 0.3);
        let b = self.down(0.58, 0.3, false, 0.3);
        for step in 1..=8 {
            pause(SAMPLE_MS);
            let y = 0.3 + 0.04 * f64::from(step);
            self.move_to(a, 0.42, y, 0.3);
            self.move_to(b, 0.58, y, 0.3);
            let phase = if step == 1 { "began" } else { "changed" };
            on_main(move || {
                let (t, rx) = times();
                capture::take_scroll(&Scroll { t, rx, in_momentum: false, dx: 0.0, dy: 6.0, phase, momentum: "none" });
            });
        }
        on_main(|| {
            let (t, rx) = times();
            capture::take_scroll(&Scroll { t, rx, in_momentum: false, dx: 0.0, dy: 0.0, phase: "ended", momentum: "none" });
        });
        self.up(a);
        self.up(b);
        for (momentum, dy) in [("began", 4.0), ("changed", 2.0), ("ended", 0.0)] {
            pause(SAMPLE_MS);
            on_main(move || {
                let (t, rx) = times();
                capture::take_scroll(&Scroll { t, rx, in_momentum: true, dx: 0.0, dy, phase: "none", momentum });
            });
        }
    }

    /// Two fingers opened apart, with the pinch's events.
    fn pinch(&mut self) {
        let a = self.down(0.45, 0.45, false, 0.3);
        let b = self.down(0.55, 0.55, false, 0.3);
        for step in 1..=8 {
            pause(SAMPLE_MS);
            let d = 0.02 * f64::from(step);
            self.move_to(a, 0.45 - d, 0.45 - d, 0.3);
            self.move_to(b, 0.55 + d, 0.55 + d, 0.3);
            let phase = if step == 1 { "began" } else { "changed" };
            on_main(move || {
                let (t, rx) = times();
                capture::take_magnify(t, rx, 0.03, phase);
            });
        }
        on_main(|| {
            let (t, rx) = times();
            capture::take_magnify(t, rx, 0.0, "ended");
        });
        self.up(a);
        self.up(b);
    }

    /// The choice in hand: a touch set down a little off the target, slid onto its middle, and
    /// lifted there; set down once the target has been shown for longer than a touch that is
    /// early (W6 of the build's fifth round), as an owner who looks first.
    fn choose(&mut self) {
        let target = on_main(|| {
            core::with(|core| core.choosing.as_ref().map(|c| (c.layout.clone(), c.target.clone(), c.shown_at())))
        })
        .flatten();
        let Some((layout, target, shown)) = target else {
            log::put("diag", fields! {"name" => "not_played", "wait" => "choice", "why" => "no choice in hand"});
            return;
        };
        let place = match &layout {
            Layout::Places(places) => {
                places.iter().find(|p| p.name == target).map(|p| ((p.x0 + p.x1) / 2.0, (p.y0 + p.y1) / 2.0, p.x1 - p.x0, p.y1 - p.y0))
            }
            Layout::Tiles { side_x, side_y, .. } => target.split_once(',').and_then(|(c, r)| {
                let (c, r) = (c.parse::<f64>().ok()?, r.parse::<f64>().ok()?);
                Some(((c + 0.5) * side_x, 1.0 - (r + 0.5) * side_y, *side_x, *side_y))
            }),
        };
        let Some((x, y, width, height)) = place else {
            log::put("diag", fields! {"name" => "not_played", "wait" => "choice", "why" => "the target is not in the layout"});
            return;
        };
        if let Some(shown) = shown {
            let wait = shown + crate::durations::now().early_touch_ms + 10.0 - now_ms();
            if wait > 0.0 {
                pause(wait.ceil() as u64);
            }
        }
        let from = (x + 0.3 * width, y - 0.3 * height);
        self.draw(from, (x, y), 4, 0.3, true);
    }

    /// Part 6: the window loses the focus to another application, and a finger moves the
    /// pointer there.
    fn focus_away(&mut self) {
        on_main(|| session::focus(false));
        self.pointer_moves(400.0);
    }

    /// A finger moving on the pad for `ms` where no touch reaches the view: the pointer follows
    /// where the cursor is attached.
    fn pointer_moves(&mut self, ms: f64) {
        let began = now_ms();
        let mut step = 0.0f64;
        while now_ms() - began < ms {
            step += 1.0;
            if let Some(mut made_up) = super::cursor() {
                made_up.finger(4.0 * (step * 0.3).cos(), 3.0 * (step * 0.3).sin());
            }
            pause(20);
        }
    }

    /// What the owner does while the page counts down.
    fn meanwhile(&mut self, doing: &str, ms: f64) {
        let began = now_ms();
        match doing {
            "draw" | "write" => {
                let mut slow = true;
                // A stroke is begun only where it ends within the count.
                while now_ms() - began + 250.0 < ms {
                    self.stroke(slow, 0.32);
                    slow = !slow;
                    pause(10);
                }
            }
            "move_finger" => self.pointer_moves(ms - 50.0),
            _ => {}
        }
    }

    /// A step of part 19 (N7 of round seven): the step's strokes written where the stage is empty,
    /// then one key, so that each kind is pressed once in the part: Space at the first step (its
    /// strokes are then written again), E at the third, the weight 1 at the ninth, which holds
    /// thirty strokes so that the whole writing is drawn again at a key with thirty strokes on the
    /// stage; Return otherwise. The page asks again after every key, with what then stands.
    ///
    /// Round eight (R8): F at the fourth, sixth and eighth steps, with the step's strokes on the
    /// stage, so that the force taken as full goes from the part's start, 120 (its second pass,
    /// R11), to 200, 320 and back to 120, each value is kept at a Return (steps 1 to 3 at 120, 4
    /// and 5 at 200, 6 and 7 at 320, 8 and 9 at 120), the strokes are written at each of the
    /// three, and the page's redraw is logged three times.
    fn brush(&mut self, detail: &Value) {
        let step = detail.get("step").and_then(Value::as_u64).unwrap_or(1);
        let on_stage = detail.get("strokes").and_then(Value::as_u64).unwrap_or(0);
        let weight = detail.get("weight").and_then(Value::as_i64).unwrap_or(2);
        let ends = detail.get("ends").and_then(Value::as_str).unwrap_or("thin");
        let full = detail.get("full").and_then(Value::as_i64).unwrap_or(120);
        let cleared = detail.get("cleared").and_then(Value::as_bool).unwrap_or(false);
        if on_stage == 0 {
            let index = usize::try_from(step.saturating_sub(1)).unwrap_or(0);
            for _ in 0..BRUSH_STROKES.get(index).copied().unwrap_or(3) {
                self.brush_stroke();
                pause(20);
            }
        }
        let key = match step {
            1 if !cleared => "Space",
            3 if ends == "thin" => "E",
            4 if full == 120 => "F",
            6 if full == 200 => "F",
            8 if full == 320 => "F",
            9 if weight == 2 => "1",
            _ => "Return",
        };
        if let Some(code) = page_key(key) {
            self.press(code, false);
        }
    }

    /// One stroke of a character, short and somewhere in the middle of the pad, its force in the
    /// device's own numbers rising from the touch, holding, and falling toward the lift, as a
    /// written stroke's does. Round eight (R8): the force falls to 2 at the last sample, so that the
    /// hair is drawn, and the greatest force of the strokes goes 150, 280 and 420 in turn, so that
    /// the weight's full width is drawn at every force taken as full.
    ///
    /// Round eight's second pass (R12): in one stroke in three, those of the least peak, whose
    /// force is the lowest as the hold begins, the force is held at 2 over the last three samples,
    /// so that the followed share comes down to the hair (a `g` under 0.05) and three `brush`
    /// lines or more in a row carry a force of 2.
    fn brush_stroke(&mut self) {
        const PEAKS: [f64; 3] = [150.0, 280.0, 420.0];
        const HELD_SAMPLES: u32 = 3;
        let held = self.brush_strokes.is_multiple_of(PEAKS.len());
        let peak = PEAKS[self.brush_strokes % PEAKS.len()];
        self.brush_strokes += 1;
        let from = (0.3 + 0.4 * self.random(), 0.3 + 0.4 * self.random());
        let angle = self.random() * std::f64::consts::TAU;
        let length = 0.06 + 0.1 * self.random();
        let to = ((from.0 + length * angle.cos()).clamp(0.1, 0.9), (from.1 + length * angle.sin()).clamp(0.1, 0.9));
        let samples: u32 = 14;
        let id = self.down(from.0, from.1, false, 20.0);
        for step in 1..=samples {
            pause(SAMPLE_MS);
            let k = f64::from(step) / f64::from(samples);
            let force = if held && step > samples - HELD_SAMPLES {
                2.0
            } else {
                (peak * (std::f64::consts::PI * k.powf(0.7)).sin()).max(2.0)
            };
            self.move_to(id, from.0 + (to.0 - from.0) * k, from.1 + (to.1 - from.1) * k, force as f32);
        }
        self.up(id);
    }

    /// Part 18's stroke run: one long slow stroke, which the kill ends.
    fn kill_stroke(&mut self) {
        let id = self.down(0.1, 0.5, false, 0.3);
        for step in 1..=300 {
            pause(10);
            let x = 0.1 + 0.0025 * f64::from(step);
            self.move_to(id, x, 0.5 + 0.05 * (f64::from(step) * 0.05).sin(), 0.32);
        }
        self.up(id);
    }
}

/// The answers to the watcher's questions that wait for the terminal, given by the player in
/// place of the owner's y or n.
#[must_use]
pub fn terminal_answers(questions: &[(String, String)]) -> Vec<(String, i32)> {
    questions
        .iter()
        .map(|(name, _)| {
            let value = answer(name).unwrap_or_else(|| {
                eprintln!("f1-harness: the rehearsal's player has no answer to `{name}`, and answers no");
                0
            });
            (name.clone(), value)
        })
        .collect()
}
