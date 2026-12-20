//! Carried from harness/F.1/app/src/mode.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it. F.1's made-up cursor of a rehearsal is cut: behind the switch stand the
//! system's calls only in a run with the pad, and elsewhere `NoCalls`, which calls nothing
//! (`with_system`); `attach_at_start` and `pointer` make no call outside a run with the pad. A
//! hold is allowed once for each ask of the page (`ASKED`, set by `pad_ask` and cleared when the
//! switch turns on), and `enter` takes its refusal from `rules::why_refused`. The ticker starts
//! only in a run with the pad. The trial passed (`trial_passed`) is cut, and so is the pen's place
//! for the private reader (`capture::PEN_AT`); the live touches' points are forgotten with them.
//! The messages are `{kind: "mode", …}`.
//!
//! Write mode, the pad held: the guarded switch of `switch.rs` with the system's calls made
//! through the one function on the cursor, and every way in and out of it.
//!
//! In: the key `T` alone (`keys.rs`), and only when the process holds the session's permit,
//! the page has shown the way out, the watcher is running, the trial's pointer came back, and
//! the page has asked for the pad since the last hold. The first entry of each start of the
//! application is a trial of five seconds that ends by itself. Its length, and the wait for
//! nothing, are the table's (`durations.rs`). Where the owner says that the trial's pointer did
//! not come back, no entry is made for the rest of that start ([`trial_not_back`]).
//!
//! Out: Escape, read natively; 60 seconds with no touch and no key; the loss of focus; the
//! machine going to sleep; a panic or a signal that can be caught (`guard.rs`); the watcher
//! lost; the end of the trial; the page's let-go. Each end is logged as a `write_mode_ended`
//! event with its `cause`, and `asked` 1 only for the ends the owner or the page asked for.
//! Escape also makes the attach when write mode is off already ([`escape`]).
//!
//! Behind the switch stands the one function on the cursor in a run with the pad, and `NoCalls`
//! in every other, chosen in one place ([`with_system`]); the pointer is read from the same
//! ([`pointer`]).

use std::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use std::sync::{Mutex, MutexGuard, OnceLock};
use std::time::Duration;

use objc2_foundation::MainThreadMarker;
use serde_json::{Value, json};

use crate::clock::now_ms;
use crate::cursor::{self, Answer, Op, Permit};
use crate::rules::{self, Entry};
use crate::switch::{Switch, System, Turned};
use crate::{core, fields, log, stream, view};

/// Whether the switch is on, mirrored from it for the threads that only look.
pub static ON: AtomicBool = AtomicBool::new(false);
/// Mirrors of what the switch has done to the cursor, for a restore that cannot take the
/// switch's lock (a panic while it was held).
static DETACHED: AtomicBool = AtomicBool::new(false);
static HIDDEN: AtomicBool = AtomicBool::new(false);
/// Set by the page once it shows the way out.
pub static WAY_OUT_SHOWN: AtomicBool = AtomicBool::new(false);
/// Set while the watcher is running and hears the beat.
pub static WATCHER_OK: AtomicBool = AtomicBool::new(false);
/// Set while the page asks for a hold (`pad_ask`), from a panel that says "Press T"; cleared when
/// it leaves that panel, and when the switch turns on, so that one ask allows one hold.
static ASKED: AtomicBool = AtomicBool::new(false);
/// True until the first entry of this start has ended: that entry is the trial.
static TRIAL_PENDING: AtomicBool = AtomicBool::new(true);
/// Set once the owner has said that the trial's pointer did not come back.
static NOT_BACK: AtomicBool = AtomicBool::new(false);
static TRIAL_RUNNING: AtomicBool = AtomicBool::new(false);
static TRIAL_ENDS: AtomicU64 = AtomicU64::new(0);
static LAST_ACTIVITY: AtomicU64 = AtomicU64::new(0);

static SWITCH: Mutex<Switch> = Mutex::new(Switch::const_default());
static APP: OnceLock<tauri::AppHandle> = OnceLock::new();

/// The system's calls of the switch, each one call of the one function on the cursor. A run
/// without the pad never reaches them: `with_system` gives the switch `NoCalls` in their place,
/// and the function on the cursor would end such a run before any call besides.
struct Calls;

/// What stands behind the switch in a run without the pad: no call of any kind, and each
/// answered with the error "no pad in this run", so that Escape, which always attaches, calls
/// nothing in a scripted run.
struct NoCalls;

/// The answer of each of `NoCalls`'s calls.
const NO_PAD: &str = "no pad in this run";

/// One call of the one function on the cursor, and its `cursor` line, written here, by the code
/// that makes the call: the call's name, `ok` or the words of the refusal, and for a park its
/// point. Any thread: the log takes lines from any.
fn call(op: Op) -> Result<(), String> {
    let result = match cursor::cursor(op) {
        Ok(Answer::Done { error: 0 } | Answer::At { .. }) => Ok(()),
        Ok(Answer::Done { error }) => Err(format!("the system gave the error {error}")),
        Err(refusal) => Err(format!("refused: {refusal:?}")),
    };
    cursor_line(op, &result);
    result
}

/// The `cursor` line of a call made (F.1's SESSION.md, `cursor`).
fn cursor_line(op: Op, result: &Result<(), String>) {
    let name = match op {
        Op::Park { .. } => "park",
        Op::Detach => "detach",
        Op::Attach => "attach",
        Op::Hide => "hide",
        Op::Show => "show",
        Op::Read => "read",
    };
    let mut line = fields! {"call" => name, "result" => result.as_ref().map_or_else(Clone::clone, |()| "ok".to_string())};
    if let Op::Park { x, y } = op {
        line.insert("x".into(), Value::from(x));
        line.insert("y".into(), Value::from(y));
    }
    log::put("cursor", line);
}

impl System for Calls {
    fn park(&mut self, x: f64, y: f64) -> Result<(), String> {
        call(Op::Park { x, y })
    }
    fn detach(&mut self) -> Result<(), String> {
        call(Op::Detach)
    }
    fn attach(&mut self) -> Result<(), String> {
        call(Op::Attach)
    }
    fn hide(&mut self) -> Result<(), String> {
        call(Op::Hide)
    }
    fn show(&mut self) -> Result<(), String> {
        call(Op::Show)
    }
}

impl System for NoCalls {
    fn park(&mut self, _x: f64, _y: f64) -> Result<(), String> {
        Err(NO_PAD.to_string())
    }
    fn detach(&mut self) -> Result<(), String> {
        Err(NO_PAD.to_string())
    }
    fn attach(&mut self) -> Result<(), String> {
        Err(NO_PAD.to_string())
    }
    fn hide(&mut self) -> Result<(), String> {
        Err(NO_PAD.to_string())
    }
    fn show(&mut self) -> Result<(), String> {
        Err(NO_PAD.to_string())
    }
}

/// Runs `work` with what stands behind the switch: the system's calls in a run with the pad, and
/// `NoCalls` in every other (`run.rs`), so that `enter`, `escape`, `leave`, `repark` and
/// `restore_now` call nothing there.
fn with_system<R>(work: impl FnOnce(&mut dyn System) -> R) -> R {
    if crate::run::pad() { work(&mut Calls) } else { work(&mut NoCalls) }
}

/// The attach of an ordinary start, which does nothing where the cursor was never detached,
/// made through the same seam as the switch's calls; gives the words of its result for the log.
/// The call made writes its `cursor` line here. A run without the pad makes no call.
#[must_use]
pub fn attach_at_start() -> String {
    if !crate::run::pad() {
        return "not made: no pad".to_string();
    }
    let answer = cursor::cursor(Op::Attach);
    let result = match &answer {
        Ok(Answer::Done { error: 0 } | Answer::At { .. }) => Ok(()),
        Ok(Answer::Done { error }) => Err(format!("the system gave the error {error}")),
        Err(refusal) => Err(format!("refused: {refusal:?}")),
    };
    cursor_line(Op::Attach, &result);
    format!("{answer:?}")
}

fn store_f64(cell: &AtomicU64, value: f64) {
    cell.store(value.to_bits(), Ordering::SeqCst);
}

fn load_f64(cell: &AtomicU64) -> f64 {
    f64::from_bits(cell.load(Ordering::SeqCst))
}

fn lock() -> MutexGuard<'static, Switch> {
    SWITCH.lock().unwrap_or_else(std::sync::PoisonError::into_inner)
}

fn mirror(switch: &Switch) {
    let (detached, hidden) = switch.state();
    DETACHED.store(detached, Ordering::SeqCst);
    HIDDEN.store(hidden, Ordering::SeqCst);
    ON.store(switch.is_on(), Ordering::SeqCst);
}

/// Keeps the handle by which other threads ask the main thread to act.
pub fn set_app(app: tauri::AppHandle) {
    let _ = APP.set(app);
}

/// Runs `work` on the main thread; where there is no application, here.
pub fn on_main(work: impl FnOnce() + Send + 'static) {
    match APP.get() {
        Some(app) => {
            let _ = app.run_on_main_thread(work);
        }
        None => work(),
    }
}

/// A touch or a key: write mode's wait for nothing starts again.
pub fn touched() {
    store_f64(&LAST_ACTIVITY, now_ms());
}

/// The page asks for a hold, from a panel that says "Press T", or withdraws its ask as it leaves
/// that panel (`pad_ask`).
pub fn ask(on: bool) {
    ASKED.store(on, Ordering::SeqCst);
}

/// Where the pointer is, in points, if the process may read it. A run without the pad makes no
/// call, and answers `None`.
#[must_use]
pub fn pointer() -> Option<(f64, f64)> {
    if !crate::run::pad() {
        return None;
    }
    match cursor::cursor(Op::Read) {
        Ok(Answer::At { x, y }) => Some((x, y)),
        _ => None,
    }
}

/// Empties the table of live touches, and the rule of the pen with it, at every entry into
/// write mode and every end of it: a touch whose end AppKit never sent (three of a four-finger
/// swipe in F.1's first sitting) was held as the pen for 208 seconds, through two ends of write
/// mode. A touch still down is then a new stroke, which is not the pen, at its next event. The
/// core lives on the main thread: from another thread the work is sent there. Writes a `diag`
/// line `touches_forgotten` each time, with the count 0 where the table held nothing.
fn forget_touches(why: &'static str) {
    on_main(move || {
        let forgotten = core::with(|core| {
            let live = core.touches.len().max(core.pen.down());
            core.touches.clear();
            core.live.clear();
            core.pen = crate::pen::Pen::default();
            live
        });
        log::put("diag", fields! {"name" => "touches_forgotten", "count" => forgotten, "at" => why});
    });
}

/// Turns write mode on. Main thread.
///
/// # Errors
///
/// Why it was refused or failed, which the page shows.
pub fn enter() -> Result<(), String> {
    if ON.load(Ordering::SeqCst) {
        return Ok(());
    }
    let refuse = |why: &str| {
        log::put("event", fields! {"name" => "write_mode_refused", "why" => why});
        stream::send(json!({"kind": "mode", "on": false, "refused": why}));
        Err(why.to_string())
    };
    let mtm = MainThreadMarker::new();
    let pad = core::view();
    let centre = match (mtm, &pad) {
        (Some(mtm), Some(pad)) => view::centre(pad, mtm),
        _ => None,
    };
    let entry = Entry {
        permit: cursor::permit() == Some(Permit::Session),
        way_out_shown: WAY_OUT_SHOWN.load(Ordering::SeqCst),
        watcher_ready: WATCHER_OK.load(Ordering::SeqCst),
        trial_not_back: NOT_BACK.load(Ordering::SeqCst),
        asked: ASKED.load(Ordering::SeqCst),
        main_thread: mtm.is_some(),
        view: pad.is_some(),
        middle: centre.is_some(),
    };
    if let Some(why) = rules::why_refused(&entry) {
        return refuse(why);
    }
    let (Some(pad), Some((cx, cy))) = (pad, centre) else {
        return refuse("the native view is not made");
    };
    let before = pointer();
    let trial = TRIAL_PENDING.load(Ordering::SeqCst);
    let turned = {
        let mut switch = lock();
        let turned = with_system(|system| switch.turn_on(system, cx, cy));
        mirror(&switch);
        turned
    };
    match turned {
        Turned::On => {
            // One ask allows one hold.
            ASKED.store(false, Ordering::SeqCst);
            view::HIT.store(true, Ordering::SeqCst);
            forget_touches("entry");
            core::with(|core| core.touched_since_entry = false);
            touched();
            if trial {
                TRIAL_RUNNING.store(true, Ordering::SeqCst);
                store_f64(&TRIAL_ENDS, now_ms() + crate::durations::now().trial_ms);
            }
            let after = pointer();
            let mut line = fields! {
                "name" => "write_mode_began", "trial" => i32::from(trial), "cx" => cx, "cy" => cy,
                "first_responder" => view::first_responder(&pad),
            };
            if let Some((x, y)) = before {
                line.insert("before_x".into(), Value::from(x));
                line.insert("before_y".into(), Value::from(y));
            }
            if let Some((x, y)) = after {
                line.insert("after_x".into(), Value::from(x));
                line.insert("after_y".into(), Value::from(y));
            }
            log::put("event", line);
            stream::send(json!({"kind": "mode", "on": true, "trial": trial}));
            crate::watcher::beat_now();
            Ok(())
        }
        Turned::AlreadyOn => Ok(()),
        Turned::Failed(failures) => {
            log::put("event", fields! {"name" => "write_mode_failed", "failures" => failures.clone()});
            stream::send(json!({"kind": "mode", "on": false, "refused": failures.join("; ")}));
            Err(failures.join("; "))
        }
        Turned::Off | Turned::AlreadyOff | Turned::Attached => Err("the switch did not turn on".to_string()),
    }
}

/// The owner said that the trial's pointer did not come back: write mode is refused for the rest
/// of this start of the application, and the watcher is told to watch the pointer once the
/// application ends, as it does after any end with the switch on.
pub fn trial_not_back() {
    NOT_BACK.store(true, Ordering::SeqCst);
    log::put("event", fields! {"name" => "trial_not_back"});
    crate::watcher::owed();
}

/// Turns write mode off, the switch before anything else. Any thread; a no-op when it is off.
pub fn leave(cause: &str, asked: bool) {
    let turned = {
        let mut switch = lock();
        let turned = with_system(|system| switch.turn_off(system));
        mirror(&switch);
        turned
    };
    view::HIT.store(false, Ordering::SeqCst);
    if turned == Turned::AlreadyOff {
        return;
    }
    ended(cause, asked, &turned);
}

/// Escape: the switch before anything else, and the attach made whatever the switch holds
/// (`switch.rs`). Where write mode was on, or a failed turn had left something to undo, this is
/// the end of write mode by Escape, logged as any end is; where there was nothing, the attach
/// alone is logged, as `escape_attached`. In a run without the pad the attach is `NoCalls`'s,
/// which calls nothing and fails. Main thread.
pub fn escape() {
    let (held, turned) = {
        let mut switch = lock();
        let held = switch.holds_anything();
        let turned = with_system(|system| switch.escape(system));
        mirror(&switch);
        (held, turned)
    };
    view::HIT.store(false, Ordering::SeqCst);
    if held {
        ended("escape", true, &turned);
        return;
    }
    let mut line = fields! {"name" => "escape_attached", "worked" => i32::from(turned == Turned::Attached)};
    if let Turned::Failed(failures) = &turned {
        line.insert("failures".into(), json!(failures));
    }
    log::put("event", line);
}

/// What follows an end of write mode that turned the switch: the trial's clock, the line of
/// the log, the page and the watcher told.
fn ended(cause: &str, asked: bool, turned: &Turned) {
    let trial = TRIAL_RUNNING.swap(false, Ordering::SeqCst);
    if trial {
        TRIAL_PENDING.store(false, Ordering::SeqCst);
    }
    let mut line = fields! {"name" => "write_mode_ended", "asked" => i32::from(asked), "cause" => cause, "trial" => i32::from(trial)};
    if let Turned::Failed(failures) = turned {
        line.insert("failures".into(), json!(failures));
    }
    log::put("event", line);
    forget_touches("end");
    stream::send(json!({"kind": "mode", "on": false, "cause": cause, "asked": asked, "trial": trial}));
    crate::watcher::beat_now();
}

/// While write mode is on, parks the cursor again at the middle of the view: after the window
/// moved or changed its size (file 03 section 4.1). Main thread.
pub fn repark(why: &str) {
    if !ON.load(Ordering::SeqCst) {
        return;
    }
    let (Some(mtm), Some(pad)) = (MainThreadMarker::new(), core::view()) else {
        return;
    };
    let Some((cx, cy)) = view::centre(&pad, mtm) else {
        return;
    };
    let result = {
        let mut switch = lock();
        with_system(|system| switch.repark(system, cx, cy))
    };
    let mut line = fields! {"name" => "reparked", "why" => why, "cx" => cx, "cy" => cy};
    if let Some(Err(error)) = result {
        line.insert("error".into(), Value::from(error));
    }
    log::put("event", line);
}

/// For a panic or a signal: gives the cursor back at once, through the switch where its lock
/// can be had, and otherwise by the mirrors of what it did. Any thread. Every way through goes
/// by `with_system`, so that a run without the pad calls nothing.
pub fn restore_now() {
    view::HIT.store(false, Ordering::SeqCst);
    match SWITCH.try_lock() {
        Ok(mut switch) => {
            let _ = with_system(|system| switch.turn_off(system));
            mirror(&switch);
        }
        Err(std::sync::TryLockError::Poisoned(poisoned)) => {
            let mut switch = poisoned.into_inner();
            let _ = with_system(|system| switch.turn_off(system));
            mirror(&switch);
        }
        Err(std::sync::TryLockError::WouldBlock) => {
            if HIDDEN.swap(false, Ordering::SeqCst) {
                let _ = with_system(|system| system.show());
            }
            if DETACHED.swap(false, Ordering::SeqCst) {
                let _ = with_system(|system| system.attach());
            }
            ON.store(false, Ordering::SeqCst);
        }
    }
}

/// Watches the clocks of write mode: the end of the trial and the wait for nothing. Only in a
/// run with the pad: elsewhere it starts nothing.
pub fn start_ticker() {
    if !crate::run::pad() {
        return;
    }
    let _ = std::thread::Builder::new().name("f6-ticker".into()).spawn(|| {
        loop {
            std::thread::sleep(Duration::from_millis(200));
            if !ON.load(Ordering::SeqCst) {
                continue;
            }
            let now = now_ms();
            if TRIAL_RUNNING.load(Ordering::SeqCst) && now >= load_f64(&TRIAL_ENDS) {
                on_main(|| leave("trial", true));
            } else if now - load_f64(&LAST_ACTIVITY) > crate::durations::now().idle_ms {
                on_main(|| leave("idle", false));
            }
        }
    });
}
