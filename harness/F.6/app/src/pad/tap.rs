//! New in round 5c (the plan of round 5c, section 5), and not carried from unit F.1: the
//! trackpad's tap. The page decides when a tap is due and asks through `pad_tap`
//! (`commands.rs`), which hands the work to the main thread; this file is the application's side
//! of it.
//!
//! - [`ask`]: one tap asked for, on the main thread. What it needs of the core (the count of live
//!   touches) is read first and the core let go; then `rules::decide` says whether the tap is made
//!   or only counted, before anything else is done. Either way the tap's line is written to
//!   `pad.jsonl` and the page is answered on the channel (`tapped`), so that the page writes its
//!   `tap` line as in a sitting.
//! - `actuate`: the one call to AppKit's haptic feedback, private to this file, reached from `ask`
//!   alone and only where `decide` gave `Make`, which needs a run with the pad. In every other run a
//!   tap asked for is counted, written and answered, and AppKit is not called. Its first statement
//!   is its guard, `rules::ends_at_tap`, which ends the process with 87 before any call in a run
//!   without the pad, so that a path that ever came round `decide` would show itself by the status.
//!   No other file names AppKit's haptic types.
//! - Two guards of a run with the pad, which `decide` reads: no tap is made within
//!   `rules::FLOOR_MS` of the last one made (`rate`), and once the breaker is set every later tap
//!   of the start is counted (`breaker`) and the page is told, once, on the channel (`taps-off`,
//!   `why` `slow`), so that a call that blocks the main thread cannot go on costing frames.
//!   `rules::breaks` says whether a call sets it: from the second call made in the start on, one
//!   that took longer than `rules::BREAKER_US`; the first call never does, however long it takes,
//!   since AppKit may make its performer ready in it. Its `call_us` is written like any other.
//! - The reading of six of the system's settings of the trackpad, which the page writes into the
//!   `trackpad` line (harness/F.6/SESSION.md, "Round 5c's lines" and "Round 5d's lines"), so that
//!   where no tap is felt the lead can see at once whether the system's own switch was off, and
//!   whether "Tap to click" was on. Each is read by running `/usr/bin/defaults read <domain> <key>`
//!   once, as the application starts and before its window opens, with a limit of two seconds each;
//!   the six are read side by side, so that the start waits two seconds at most. Four are round 5c's,
//!   in the built-in trackpad's domain, `com.apple.AppleMultitouchTrackpad`; round 5d (the plan of
//!   round 5d, section 3) adds `Clicking` from that domain (`clicking`) and from the Bluetooth
//!   trackpad's, `com.apple.driver.AppleBluetoothMultitouch.trackpad` (`clicking_bt`). The values are
//!   kept for the life of the process, and `pad_hello` gives them to the page as `trackpad`. Reading
//!   the user's own settings calls nothing on the network, holds nothing of the project, writes no
//!   setting, and touches neither the pointer nor the trackpad. Which of the first four keys, if any,
//!   governs a program's tap is not known (the plan of round 5c's question L11); no rule reads the
//!   line, and nothing is changed by the values.
//!
//! Of `mode`, this file reads whether the pad is held (`mode::ON`) and nothing else: it neither
//! holds nor lets go the pad, and a tap is not activity for the idle clock (`mode::touched` is not
//! called), so that a tap never keeps the pad held by itself.

use std::io::Read as _;
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Mutex, OnceLock, PoisonError};
use std::time::{Duration, Instant};

use objc2_app_kit::{
    NSHapticFeedbackManager, NSHapticFeedbackPattern, NSHapticFeedbackPerformanceTime, NSHapticFeedbackPerformer as _,
};
use serde_json::{Map, Value, json};

use crate::clock::now_ms;
use crate::rules::{self, Decision};
use crate::{fields, log, stream};

/// A pattern of the tap, by the names the page and the log give AppKit's three: `generic`,
/// `alignment` and `levelChange`, which the owner sees as kinds 1, 2 and 3.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Pattern {
    Generic,
    Alignment,
    LevelChange,
}

impl Pattern {
    /// The pattern of a name the page gives, and none for any other word.
    #[must_use]
    pub fn named(word: &str) -> Option<Self> {
        match word {
            "generic" => Some(Self::Generic),
            "alignment" => Some(Self::Alignment),
            "levelChange" => Some(Self::LevelChange),
            _ => None,
        }
    }

    /// The pattern's name, as the log writes it.
    #[must_use]
    pub fn word(self) -> &'static str {
        match self {
            Self::Generic => "generic",
            Self::Alignment => "alignment",
            Self::LevelChange => "levelChange",
        }
    }

    /// AppKit's pattern of the same name (0, 1 and 2).
    fn appkit(self) -> NSHapticFeedbackPattern {
        match self {
            Self::Generic => NSHapticFeedbackPattern::Generic,
            Self::Alignment => NSHapticFeedbackPattern::Alignment,
            Self::LevelChange => NSHapticFeedbackPattern::LevelChange,
        }
    }
}

/// Whether the breaker is set in this start (`rules::breaks`), after which every tap is counted
/// (`breaker`). Never reset within the start.
static BROKEN: AtomicBool = AtomicBool::new(false);
/// The application's clock, read just before the call, of the last tap made in this start.
static LAST_MADE: Mutex<Option<f64>> = Mutex::new(None);

/// How long before `rx` the last tap of this start was made, or none before the first.
fn since_last_made(rx: f64) -> Option<f64> {
    LAST_MADE.lock().unwrap_or_else(PoisonError::into_inner).map(|at| rx - at)
}

/// Keeps `rx` as the moment of the last tap made.
fn note_made(rx: f64) {
    *LAST_MADE.lock().unwrap_or_else(PoisonError::into_inner) = Some(rx);
}

/// One tap asked for by the page, as `pad_tap` hands it over: `seq`, its number in the session;
/// `pattern`; `cause`, the page's word for what asked (`tile`, `stop`, `probe` or `kind`); and
/// `touch_at`, the `at` of the channel's message that caused it, where one did. Main thread.
///
/// Its decision is the first thing worked out after what it reads: the live touches, read from the
/// core, which is let go before anything else, whether the pad is held, and the application's clock.
/// It writes the tap's line to `pad.jsonl` and sends `tapped` to the page.
pub fn ask(seq: u64, pattern: Pattern, cause: &str, touch_at: Option<f64>) {
    // Every live touch the application knows, resting ones among them; the core is let go here.
    let touches = crate::core::with(|core| core.live.len());
    let held = crate::mode::ON.load(Ordering::SeqCst);
    let rx = now_ms();
    let since_made_ms = since_last_made(rx);
    let decision = rules::decide(crate::run::pad(), BROKEN.load(Ordering::SeqCst), since_made_ms);
    let (made, why, call_us): (i32, &str, u64) = match decision {
        Decision::Make => {
            // Whether this is the first call that makes a tap in this start: no tap was made before it, as
            // `since_made_ms`, read before this call is noted, says. The first never sets the breaker
            // (`rules::breaks`).
            let first = since_made_ms.is_none();
            let call_us = actuate(pattern);
            note_made(rx);
            if rules::breaks(call_us, first) {
                // Only `Make` reaches here, and none comes once the breaker is set: the page is told once.
                BROKEN.store(true, Ordering::SeqCst);
                stream::send(json!({ "kind": "taps-off", "why": "slow", "call_us": call_us }));
            }
            (1, "made", call_us)
        }
        Decision::Count(why) => (0, why, 0),
    };
    log::put(
        "tap",
        fields! {
            "t" => rx, "rx" => rx, "seq" => seq, "pattern" => pattern.word(), "cause" => cause,
            "touch_at" => touch_at, "made" => made, "why" => why, "call_us" => call_us,
            "held" => i32::from(held), "touches" => touches,
        },
    );
    stream::send(json!({
        "kind": "tapped", "seq": seq, "made": made, "why": why, "rx": rx,
        "call_us": call_us, "held": held, "touches": touches,
    }));
}

/// The one call to AppKit's haptic feedback: the default performer, asked for at each call, makes
/// `pattern` now, without waiting for the screen's next drawing. Main thread. Reached only from
/// `ask`, after `rules::decide` gave `Make`. Its first statement is the guard, as the first statement
/// of the one function on the cursor is the trap: in a run without the pad it ends the process with
/// 87 before any call. Gives how long the call took, in whole microseconds.
fn actuate(pattern: Pattern) -> u64 {
    if rules::ends_at_tap(crate::run::pad()) {
        eprintln!(
            "f6: the function that makes a tap was reached in a run without the pad, and the process ends before any call"
        );
        std::process::exit(87);
    }
    let performer = NSHapticFeedbackManager::defaultPerformer();
    let started = Instant::now();
    performer.performFeedbackPattern_performanceTime(pattern.appkit(), NSHapticFeedbackPerformanceTime::Now);
    u64::try_from(started.elapsed().as_micros()).unwrap_or(u64::MAX)
}

/// The domain of the built-in trackpad's settings.
const TRACKPAD: &str = "com.apple.AppleMultitouchTrackpad";
/// The domain of the Bluetooth trackpad's settings, which holds its own `Clicking` (round 5d).
const BLUETOOTH: &str = "com.apple.driver.AppleBluetoothMultitouch.trackpad";
/// How many settings are read.
const COUNT: usize = 6;
/// The six settings, each by the name of its field in the `trackpad` line, its domain and its key in
/// the domain, in the line's order: round 5c's four, then `Clicking` (tap to click) from each domain.
const SETTINGS: [(&str, &str, &str); COUNT] = [
    ("force_suppressed", TRACKPAD, "ForceSuppressed"),
    ("actuate_detents", TRACKPAD, "ActuateDetents"),
    ("actuation_strength", TRACKPAD, "ActuationStrength"),
    ("first_click_threshold", TRACKPAD, "FirstClickThreshold"),
    ("clicking", TRACKPAD, "Clicking"),
    ("clicking_bt", BLUETOOTH, "Clicking"),
];
/// A read that takes longer than this gives no value.
const READ_LIMIT: Duration = Duration::from_secs(2);
/// How often a read in hand is looked at while it runs.
const LOOK_EVERY: Duration = Duration::from_millis(10);

/// The six values, in the order of `SETTINGS`: each the whole number `defaults` printed, or
/// `None` where the key is absent, the read failed or took too long, or what it printed is no
/// whole number.
static READ: OnceLock<[Option<i64>; COUNT]> = OnceLock::new();

/// Reads the six settings, once, as the application starts and before its window opens. A second
/// call reads nothing.
pub fn read_settings() {
    let _ = READ.get_or_init(read_all);
}

/// The six settings as `pad_hello` gives them to the page: an object of the `trackpad` line's
/// fields, each a whole number or null. Where they were never read, every one is null.
#[must_use]
pub fn settings() -> Value {
    let read = READ.get().copied().unwrap_or([None; COUNT]);
    let mut out = Map::new();
    for ((field, _, _), value) in SETTINGS.iter().zip(read) {
        out.insert((*field).to_string(), value.map_or(Value::Null, Value::from));
    }
    Value::Object(out)
}

/// The six reads, side by side.
fn read_all() -> [Option<i64>; COUNT] {
    std::thread::scope(|scope| {
        SETTINGS
            .map(|(_, domain, key)| scope.spawn(move || read_one(domain, key)))
            .map(|run| run.join().ok().flatten())
    })
}

/// One read: `defaults read domain key`, ended where it runs past the limit. It reads, and never
/// writes.
fn read_one(domain: &str, key: &str) -> Option<i64> {
    let mut child = Command::new("/usr/bin/defaults")
        .args(["read", domain, key])
        .stdin(Stdio::null())
        .stdout(Stdio::piped())
        .stderr(Stdio::null())
        .spawn()
        .ok()?;
    let started = Instant::now();
    let status = loop {
        match child.try_wait() {
            Ok(Some(status)) => break status,
            Ok(None) if started.elapsed() < READ_LIMIT => std::thread::sleep(LOOK_EVERY),
            _ => {
                // Too long, or the child could not be looked at: it is ended, and gives nothing.
                let _ = child.kill();
                let _ = child.wait();
                return None;
            }
        }
    };
    if !status.success() {
        return None;
    }
    let mut printed = String::new();
    child.stdout.take()?.read_to_string(&mut printed).ok()?;
    printed.trim().parse::<i64>().ok()
}
