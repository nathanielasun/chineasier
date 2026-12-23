//! `f1-harness --rehearse`: the whole session without a hand and without the cursor
//! (harness/F.1/SESSION.md, last section). Everything of a session runs as in the owner's
//! (`session.rs`): the lock, the session's folder and `build.json`, the watcher with its
//! handshake and beat, the window and the page, the trial and every part in the session's
//! order, the switch, the rule of the pen, choosing, the marks, the `done` records, the log.
//!
//! What only a rehearsal has lives here, in one value that [`run`] makes and that nothing else
//! makes: the made-up cursor that stands behind the switch, and the player (`player.rs`, a
//! private module), which plays what the page waits for. [`run`] is reached from `main` alone,
//! for the start that the reader of the arguments read as a rehearsal, after
//! `run::set(Run::Rehearsal)`. Every accessor below gives nothing where that value was never
//! made, so that a start with `--hold-the-pointer` can reach none of it.

use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc::{self, Sender};
use std::sync::{Mutex, MutexGuard, OnceLock};
use std::time::Duration;

use serde_json::Value;

use crate::clock::now_ms;
use crate::switch::System;
use crate::{durations, fields, log, mode, run};

mod player;

/// The status of a rehearsal whose part did not come to its end within its time in the table
/// (SESSION.md, "The statuses"): not 0, and none of the others a start gives (2 refused, 5 the
/// window refused, 75 the lock held, 87 the function on the cursor reached, a signal's for a
/// planned kill).
pub const PART_LATE_STATUS: i32 = 4;

/// The status of a rehearsal whose window could not be kept aside (SESSION.md, "A rehearsal's
/// window stands aside", "A window refused"): it ends rather than cover the screen (`aside.rs`).
pub const WINDOW_REFUSED_STATUS: i32 = 5;

/// How long after one of a rehearsal's three ends has begun the process ends itself, where it has
/// not ended by then (SESSION.md, "An end that cannot hang").
const END_GRACE: Duration = Duration::from_secs(5);

/// Taken by the first of a rehearsal's three ends to begin: its own end with 0, a late part with 4,
/// a refused window with 5 ([`begin_end`]). Another end that comes later leaves the end to it.
static END_BEGUN: AtomicBool = AtomicBool::new(false);

/// The private device that a rehearsal's reader reads in place of the framework's: made up, in
/// the framework's own unknown unit (SESSION.md, `device`). No framework is opened in a
/// rehearsal, so that no contact of the owner's hand on the real trackpad enters it.
pub const PRIVATE_DEVICE: (i32, i32) = (16_000, 10_000);

/// The cursor that stands behind the switch in a rehearsal. It only keeps what the switch asked
/// of it, and a made-up pointer, which a played finger moves while the cursor is attached, as
/// the system's pointer moves under a finger, and which stays where it was parked while the
/// cursor is detached. The pointer's readings of a rehearsal are read from it.
#[derive(Debug, Default)]
pub struct MadeUp {
    /// Where the pointer is, in the points of the screen from its top left, as the function on
    /// the cursor reads it.
    at: (f64, f64),
    detached: bool,
    /// Hides not yet shown again: the system counts them in the same way.
    hidden: i64,
    parks: u64,
    detaches: u64,
    attaches: u64,
    hides: u64,
    shows: u64,
}

impl System for MadeUp {
    fn park(&mut self, x: f64, y: f64) -> Result<(), String> {
        self.at = (x, y);
        self.parks += 1;
        Ok(())
    }
    fn detach(&mut self) -> Result<(), String> {
        self.detached = true;
        self.detaches += 1;
        Ok(())
    }
    fn attach(&mut self) -> Result<(), String> {
        self.detached = false;
        self.attaches += 1;
        Ok(())
    }
    fn hide(&mut self) -> Result<(), String> {
        self.hidden += 1;
        self.hides += 1;
        Ok(())
    }
    fn show(&mut self) -> Result<(), String> {
        self.hidden -= 1;
        self.shows += 1;
        Ok(())
    }
}

impl MadeUp {
    /// A finger moved on the pad by (dx, dy) points of the screen: the pointer follows it
    /// where the cursor is attached.
    pub fn finger(&mut self, dx: f64, dy: f64) {
        if !self.detached {
            self.at = (self.at.0 + dx, self.at.1 + dy);
        }
    }

    /// Where the made-up pointer is.
    #[must_use]
    pub fn at(&self) -> (f64, f64) {
        self.at
    }
}

/// What only a rehearsal has.
struct Rehearsal {
    cursor: Mutex<MadeUp>,
    /// The waits of the page, to the player.
    asks: Sender<player::Ask>,
}

static REHEARSAL: OnceLock<Rehearsal> = OnceLock::new();

fn get() -> Option<&'static Rehearsal> {
    REHEARSAL.get()
}

/// The made-up cursor, in a rehearsal; nothing in any other start.
#[must_use]
pub fn cursor() -> Option<MutexGuard<'static, MadeUp>> {
    get().map(|r| r.cursor.lock().unwrap_or_else(std::sync::PoisonError::into_inner))
}

/// The page waits for what a hand, the keyboard or the system would give: in a rehearsal the
/// player is told, and in any other start nothing is done.
pub fn asked(wait: String, detail: Value) {
    if let Some(rehearsal) = get() {
        let (part, tag) = log::part();
        let _ = rehearsal.asks.send(player::Ask { wait, detail, part, tag });
    }
}

/// In a rehearsal, the player's answers to the watcher's questions that wait for the terminal,
/// each question given as (name, text); nothing in any other start.
#[must_use]
pub fn terminal_answers(questions: &[(String, String)]) -> Option<Vec<(String, i32)>> {
    get().map(|_| player::terminal_answers(questions))
}

/// What the made-up cursor was asked, written at the end of a start that ends by itself: it
/// shows whether every hide was shown again and every detach attached.
pub fn at_exit() {
    if let Some(made_up) = cursor() {
        let line = fields! {
            "name" => "made_up_cursor", "parks" => made_up.parks, "detaches" => made_up.detaches,
            "attaches" => made_up.attaches, "hides" => made_up.hides, "shows" => made_up.shows,
            "hidden_at_end" => made_up.hidden, "detached_at_end" => i32::from(made_up.detached),
        };
        drop(made_up);
        log::put("diag", line);
    }
}

/// Ends the rehearsal where a part has not come to its end within its time in the table: the
/// part is the one the page last set, and the screens between parts count as part 0. The end is
/// a session's own: write mode left, the reader stopped, the watcher told, the log flushed
/// ([`end`]), and it cannot hang ([`begin_end`]).
fn watch_the_parts() {
    let _ = std::thread::Builder::new().name("f1-rehearsal-parts".into()).spawn(|| {
        let mut current = log::part().0;
        let mut since = now_ms();
        loop {
            std::thread::sleep(Duration::from_millis(100));
            let (part, tag) = log::part();
            if part != current {
                current = part;
                since = now_ms();
                continue;
            }
            let Some(limit) = durations::part_limit_ms(part) else {
                continue;
            };
            let spent = now_ms() - since;
            if spent <= limit {
                continue;
            }
            // Begun before this end says or does anything else, so that it cannot hang; where
            // another end has begun already, it is left to that end.
            if !begin_end(PART_LATE_STATUS) {
                return;
            }
            eprintln!(
                "f1-harness: the rehearsal ends: part {part} (at `{tag}`) did not come to its end within {:.0} seconds, its time in the table",
                limit / 1000.0
            );
            log::put("event", fields! {"name" => "rehearsal_part_late", "spent_ms" => spent, "limit_ms" => limit});
            end("rehearsal_part_late", PART_LATE_STATUS);
        }
    });
}

/// Begins one of a rehearsal's three ends (SESSION.md, "An end that cannot hang"): before that end
/// says or does anything else, a thread is started that ends the process with `status`
/// [`END_GRACE`] later, writing nothing and running no handler of the process's end, where the
/// process has not ended by then, so that a main thread that does not answer, or a standard output
/// or error that is blocked, cannot leave the window on the screen and the lock held. True for the
/// first end to begin; false, starting nothing, where another has begun already. Its callers are a
/// rehearsal's alone: the parts' clock here, the player's end (`player.rs`) and the refused window
/// (`aside.rs`); and where the rehearsal's value was never made, it begins nothing.
#[must_use]
pub fn begin_end(status: i32) -> bool {
    if get().is_none() || END_BEGUN.swap(true, Ordering::SeqCst) {
        return false;
    }
    let _ = std::thread::Builder::new().name("f1-rehearsal-end".into()).spawn(move || {
        std::thread::sleep(END_GRACE);
        // SAFETY: `_exit` ends the process at once and returns to nothing; it runs no code of this
        // process. The session's lock, a lock on an open file, goes with the process, and the
        // window with it.
        unsafe { libc::_exit(status) }
    });
    true
}

/// The end of a late part or of a refused window, once it has begun ([`begin_end`]): write mode
/// left with `cause`, the reader switched off, the made-up cursor's line written, the watcher told,
/// the log flushed, and the process ended with `status`. It writes nothing to standard output.
pub fn end(cause: &str, status: i32) -> ! {
    mode::leave(cause, false);
    crate::reader::switch(false);
    at_exit();
    crate::watcher::bye();
    log::flush();
    std::process::exit(status);
}

/// Runs a rehearsal, of every part or of the parts named (`--parts`). Never returns.
pub fn run(name: &str, parts: Option<Vec<i64>>, context: tauri::Context<tauri::Wry>) -> ! {
    if !run::rehearsal() {
        eprintln!("f1-harness: a rehearsal was started in a process that is not one; nothing is started");
        std::process::exit(2);
    }
    let (asks, waits) = mpsc::channel();
    let made = Rehearsal { cursor: Mutex::new(MadeUp::default()), asks };
    if REHEARSAL.set(made).is_err() {
        eprintln!("f1-harness: the rehearsal was made twice; it ends here");
        std::process::exit(2);
    }
    let played = player::Player::new(waits);
    if let Err(error) = std::thread::Builder::new().name("f1-rehearsal-player".into()).spawn(move || played.run()) {
        eprintln!("f1-harness: the rehearsal's player could not be started ({error})");
        std::process::exit(1);
    }
    watch_the_parts();
    crate::session::run(name, parts, context)
}
