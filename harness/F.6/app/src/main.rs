//! The harness of unit F.6: one window that draws the made-up sheets of file 08 with the page
//! under `page/`, with the content security policy of the program's own window.
//!
//! ```text
//! f6-harness --sitting 6             the owner's session of round 6: free use of the map, as
//!                                    often as the owner likes, after the test was finished;
//!                                    it measures nothing and gives no result
//! f6-harness --sitting 5d            the owner's session of round 5d
//! f6-harness --sitting 5c            the owner's session of round 5c, as it was sat; kept
//!                                    as a record, and asked of nobody again
//! f6-harness --sitting 5b            the owner's session of round 5b, as it was sat; kept
//!                                    as a record, and asked of nobody again
//! f6-harness --sitting 5a            the owner's session of round 5a, as it was sat; kept
//!                                    as a record, and asked of nobody again
//! f6-harness --sleep                 the owner's session of the sleep part alone
//! f6-harness --scripted [--into DIR] an agent's run, which goes through the parts of rounds
//!                                    5a to 5d: those of round 5a, then those of round 5b,
//!                                    then those of round 5c, then those of round 5d; it gives
//!                                    no result, and its session is written under DIR where
//!                                    given, and otherwise under the repository's
//!                                    data/harness/F.6/; its window stands aside while the
//!                                    owner works: a corner of 24 points at the lower left of
//!                                    the main screen's working area, in front, on every
//!                                    desktop, and the rest off the working area (but for the
//!                                    Dock's band, see `aside.rs`); it never takes the keyboard
//! f6-harness --scripted-6 [--into DIR]
//!                                    an agent's run of round 6's own session, so that its
//!                                    code has run once before the owner's sitting; it gives no
//!                                    result, and its session is written and its window stands
//!                                    aside as `--scripted`'s are
//! f6-harness --sheets-out DIR        writes the three made-up sheets into DIR as day.json,
//!                                    mid.json and full.json, and ends, opening no window
//! ```
//!
//! `F6_HIDE_IN=<leg>:<ms>` in the environment of `--scripted` makes its page act, once, as though
//! it had been hidden for `ms` in the leg named, so that the running again of a hidden leg can be
//! tried (harness/F.6/SESSION.md). Every other start with the word is refused with status 2,
//! `--scripted-6` among them.
//!
//! The plain start, with no word, opens no window: it prints the usage and ends with status
//! 2, so that no start of an owner's session is made by habit or by a slip (the plan of
//! round 5b, section 1). So does `--sitting` with any word but `5a`, `5b`, `5c`, `5d` and
//! `6`, or beside any other word.
//!
//! A session's last line on the standard output, at every end of the window, is the full
//! path of the session's folder and nothing else; but where a scripted run's main thread has not
//! answered its clock, the process ends by itself with status 3 and writes nothing, not even that
//! line (`end_now`).
//!
//! The pad, carried from unit F.1, is the library `f6_harness` (`src/lib.rs`, `src/pad/`). What
//! the process is, a run with the pad (`--sitting 5b`, `--sitting 5c`, `--sitting 5d` or
//! `--sitting 6`) or without it (every other start, `--scripted-6` among them), is set first
//! thing (`pad/run.rs`). Every start with a window takes the session's lock before its folder
//! is made, ending with status 75 where another session holds it, and writes the pad's own log,
//! `pad.jsonl`, beside the session's.

mod aside;
mod panel;
mod place;
mod power;
mod session;
mod sheet;
mod states;
mod words;

use std::collections::HashSet;
use std::ffi::OsStr;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::Mutex;
use std::sync::atomic::{AtomicBool, AtomicI32, AtomicU64, Ordering};
use std::time::{Duration, Instant};

use serde::Serialize;
use tauri::ipc::{InvokeResponseBody, Response};
use tauri::{AppHandle, State, WebviewWindow};

use f6_harness::clock::wall_ms;
use f6_harness::fields;
use f6_harness::lock::{LOCK_HELD_STATUS, lock_named, take_lock};
use panel::Panel;
use power::Power;
use session::Session;
use sheet::{Covered, Made};

/// The usage. Its second line names the owner's start of round 6, the one asked of them now (the
/// builder's choice), and its first keeps the words `--sitting 5d`, which a test reads.
const USAGE: &str = "usage: f6-harness --sitting 6 | --sitting 5d | --sitting 5c | --sitting 5b | --sitting 5a | --sleep | --scripted [--into DIR] | --scripted-6 [--into DIR] | --sheets-out DIR\n\
    f6-harness opens no window without one of these: the owner's session of round 6 is `--sitting 6`";

/// The word of the environment that makes a hidden page in a scripted run.
const HIDE_IN: &str = "F6_HIDE_IN";
/// The longest hidden page it makes, in ms.
const HIDE_MS_MOST: u64 = 5_000;

/// The made hidden page of a scripted run: the leg whose first standing it falls in, and its time in ms.
#[derive(Serialize, Clone, PartialEq, Eq, Debug)]
struct Hide {
    leg: String,
    ms: u64,
}

/// What `F6_HIDE_IN` asks of a start: nothing with no word. With one, only `--scripted` takes it (not
/// `--scripted-6`, whose round is not `Round::All`), and only as `<leg>:<ms>`, `<leg>` of lower-case letters,
/// digits and hyphens and `<ms>` a whole number from 1 to 5000.
fn seam(mode: &Mode, word: Option<&OsStr>) -> Result<Option<Hide>, String> {
    let Some(word) = word else {
        return Ok(None);
    };
    if !matches!(
        mode,
        Mode::Window {
            round: Round::All,
            ..
        }
    ) {
        return Err(format!(
            "f6-harness: {HIDE_IN} is set, and only `--scripted` takes it; nothing is started"
        ));
    }
    let hide = word.to_str().and_then(|text| {
        let (leg, ms) = text.split_once(':')?;
        let leg_named = !leg.is_empty()
            && leg
                .bytes()
                .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-');
        let whole = !ms.is_empty() && ms.bytes().all(|b| b.is_ascii_digit());
        let ms: u64 = ms.parse().ok()?;
        (leg_named && whole && (1..=HIDE_MS_MOST).contains(&ms)).then(|| Hide {
            leg: leg.to_owned(),
            ms,
        })
    });
    hide.map(Some).ok_or_else(|| {
        format!(
            "f6-harness: {HIDE_IN} is to be <leg>:<ms>, the leg of lower-case letters, digits and hyphens and the \
             ms from 1 to {HIDE_MS_MOST}; nothing is started"
        )
    })
}

/// The round a session with a window is of, as its `session` line names it (harness/F.6/SESSION.md).
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum Round {
    /// `--sitting 5a`: round 5a's session, as it was sat.
    A,
    /// `--sitting 5b`: the owner's session of round 5b, as it was sat.
    B,
    /// `--sitting 5c`: the owner's session of round 5c, as it was sat (the plan of round 5c,
    /// section 2).
    C,
    /// `--sitting 5d`: the owner's session of round 5d (the plan of round 5d, section 5).
    D,
    /// `--sitting 6`: the owner's session of round 6, free use with the pad, as often as the owner
    /// likes (the plan of round 6, section 1). Its word is `6`, which it shares with `SixScripted`.
    Six,
    /// `--scripted`: an agent's run, through the parts of round 5a, then those of round 5b, then
    /// those of round 5c (the plan of round 5c, section 1, and its question L8), and those of round
    /// 5d last (the plan of round 5d, section 1).
    All,
    /// `--scripted-6`: an agent's run of round 6's own session, without the pad (the plan of round 6,
    /// section 5). Its word is `6`, as `Six`'s is; the two differ in `scripted` alone.
    SixScripted,
    /// `--sleep`: the owner's session of the sleep part alone.
    Sleep,
}

impl Round {
    /// The word of the `session` line's `round`.
    fn word(self) -> &'static str {
        match self {
            Self::A => "5a",
            Self::B => "5b",
            Self::C => "5c",
            Self::D => "5d",
            Self::Six | Self::SixScripted => "6",
            Self::All => "all",
            Self::Sleep => "sleep",
        }
    }

    /// An agent's run, which gives no result: `--scripted` and `--scripted-6`.
    fn scripted(self) -> bool {
        matches!(self, Self::All | Self::SixScripted)
    }

    /// A run with the pad: the owner's sittings of rounds 5b, 5c, 5d and 6, and no other start (the
    /// plan of round 5c, section 9, step 5, the plan of round 5d, section 9, step 6, and the plan of
    /// round 6, section 3). Every other round's start is a run without the pad, `--scripted-6` among
    /// them.
    fn pad(self) -> bool {
        matches!(self, Self::B | Self::C | Self::D | Self::Six)
    }
}

enum Mode {
    /// A window: a session of `round`; a scripted run's session under `into` where it is given.
    Window {
        round: Round,
        into: Option<PathBuf>,
    },
    SheetsOut(PathBuf),
}

fn mode(words: &[String]) -> Result<Mode, String> {
    let window = |round, into: Option<&String>| {
        Ok(Mode::Window {
            round,
            into: into.map(PathBuf::from),
        })
    };
    match words {
        [flag, word] if flag == "--sitting" && word == "5a" => window(Round::A, None),
        [flag, word] if flag == "--sitting" && word == "5b" => window(Round::B, None),
        [flag, word] if flag == "--sitting" && word == "5c" => window(Round::C, None),
        [flag, word] if flag == "--sitting" && word == "5d" => window(Round::D, None),
        [flag, word] if flag == "--sitting" && word == "6" => window(Round::Six, None),
        [flag] if flag == "--scripted" => window(Round::All, None),
        [a, b, dir] if a == "--scripted" && b == "--into" => window(Round::All, Some(dir)),
        [a, dir, b] if a == "--into" && b == "--scripted" => window(Round::All, Some(dir)),
        // Round 6's scripted pass, alone or followed by its folder (the plan of round 6, section 3).
        [flag] if flag == "--scripted-6" => window(Round::SixScripted, None),
        [a, b, dir] if a == "--scripted-6" && b == "--into" => {
            window(Round::SixScripted, Some(dir))
        }
        [flag] if flag == "--sleep" => window(Round::Sleep, None),
        [flag, dir] if flag == "--sheets-out" => Ok(Mode::SheetsOut(PathBuf::from(dir))),
        // The plain start, `--sitting` with any other word or beside another, and every other
        // set of words: no window.
        _ => Err(USAGE.to_owned()),
    }
}

fn main() -> ExitCode {
    let words: Vec<String> = std::env::args().skip(1).collect();
    // The made hidden page of a scripted run is read with the words: a start that may not take it, or a word
    // of another form, is refused in place of its mode, before anything is done.
    let mut hide = None;
    let mode = mode(&words).and_then(|mode| {
        hide = seam(&mode, std::env::var_os(HIDE_IN).as_deref())?;
        Ok(mode)
    });
    // What the process is, first thing, and once: a run with the pad is the owner's sitting of
    // round 5b, of round 5c or of round 5d, and nothing else (`pad/run.rs`).
    f6_harness::run::set(match &mode {
        Ok(Mode::Window { round, .. }) if round.pad() => f6_harness::run::Run::Pad,
        _ => f6_harness::run::Run::NoPad,
    });
    match mode {
        Ok(Mode::SheetsOut(folder)) => match sheets_out(&folder) {
            Ok(()) => ExitCode::SUCCESS,
            Err(error) => {
                eprintln!("f6-harness: {error}");
                ExitCode::FAILURE
            }
        },
        Ok(Mode::Window { round, into }) => match run(round, into, hide) {
            Ok(0) => ExitCode::SUCCESS,
            Ok(code) => ExitCode::from(u8::try_from(code).unwrap_or(1)),
            Err(error) => {
                eprintln!("f6-harness: {error}");
                ExitCode::FAILURE
            }
        },
        Err(usage) => {
            eprintln!("{usage}");
            ExitCode::from(2)
        }
    }
}

/// The prepared face, copied into the page's folder before the build (harness/F.6/README.md):
/// read at run time from the tree the harness was built in.
fn face_folder() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("page")
        .join("face")
}

/// The three sheets, made at once, each by its own run of the placement.
fn make_sheets(covered: Option<&Covered>) -> Vec<Made> {
    std::thread::scope(|scope| {
        let runs: Vec<_> = sheet::SHEETS
            .iter()
            .map(|&(name, counts)| {
                scope.spawn(move || sheet::make(name, counts, covered.filter(|_| name == "full")))
            })
            .collect();
        runs.into_iter()
            .map(|run| run.join().expect("a sheet was made"))
            .collect()
    })
}

/// `--sheets-out DIR`: the three sheets' files, and nothing else; no window and no session.
fn sheets_out(folder: &Path) -> Result<(), String> {
    let covered = Covered::read(&face_folder());
    std::fs::create_dir_all(folder)
        .map_err(|error| format!("{} could not be made: {error}", folder.display()))?;
    for made in make_sheets(covered.as_ref()) {
        let path = folder.join(format!("{}.json", made.name));
        std::fs::write(&path, made.file(&made.reply_json()))
            .map_err(|error| format!("{} could not be written: {error}", path.display()))?;
        println!("f6-harness: {}", made.line());
    }
    Ok(())
}

/// The window's size, in points, before macOS fits it to the screen: this laptop's screen.
const WINDOW_WIDTH: f64 = 1_440.0;
const WINDOW_HEIGHT: f64 = 900.0;
/// A scripted run ends by the clock after this, and after the time its repeats are allowed besides, whether or not
/// frames came.
const SCRIPTED_LIMIT: Duration = Duration::from_secs(420);
/// The most by which the legs that a scripted run runs again lengthen its limit, so that no run lasts longer than
/// 600 s (harness/F.6/SESSION.md, "The run's clock").
const REPEAT_CAP: Duration = Duration::from_secs(180);
/// The time the repeats of a scripted run are allowed so far, in ms, held to [`REPEAT_CAP`].
static REPEAT_ALLOWED_MS: AtomicU64 = AtomicU64::new(0);
/// The status of a scripted run that the clock ended.
const ENDED_BY_THE_CLOCK: i32 = 3;
/// A scripted run's process ends by itself no later than this after its clock goes off (the thread
/// that ends it is started before the clock says or asks anything), even where the main thread does
/// not answer, and writes nothing as it does so, so that a hung main thread or a blocked standard
/// output cannot leave the window on the screen and the session's lock held. It does nothing once
/// the main thread has begun its own end: where the event loop has returned and the main thread
/// ends the run in the ordinary way, nothing watches that end
/// (harness/F.6/SESSION.md, "What a scripted run must show"). A scripted run holds no pointer, so
/// nothing is left to give back.
const SCRIPTED_GRACE: Duration = Duration::from_secs(5);
/// Taken once, by whichever ends a scripted run's process: the main thread, once its event loop has
/// returned, or the clock's own end, [`SCRIPTED_GRACE`] after the clock went off. The other then
/// leaves the end to it, so that the two never end the process at once.
static PROCESS_ENDED: AtomicBool = AtomicBool::new(false);
/// The status of a scripted run whose window could not be kept aside (`aside.rs`): it ends rather
/// than cover the owner's screen.
const ASIDE_REFUSED: i32 = 4;
/// The stage of file 07 section 4.1: the trackpad's proportions, this laptop's own since the
/// harness of round 5a reads no pad, and the share of the window's width it takes
/// (`stage_width`, file 07 section 4.23).
const PAD_WIDTH_MM: f64 = 127.0;
const PAD_HEIGHT_MM: f64 = 77.0;
const STAGE_WIDTH: f64 = 0.78;
/// The status asked for by `finish` or by the clock. Tauri's event loop on macOS does not
/// hand back the code that a request to exit carried, so the application keeps it here.
static STATUS: AtomicI32 = AtomicI32::new(0);
/// Set once the end is asked for: nothing more is said on the terminal, so that the session's
/// folder, printed when the window has closed, stays the last line.
static ENDING: AtomicBool = AtomicBool::new(false);

/// Ends the application with `code` as its status.
fn end(app: &AppHandle, code: i32) {
    STATUS.store(code, Ordering::SeqCst);
    ENDING.store(true, Ordering::SeqCst);
    app.exit(code);
}

/// Ends a scripted run's process at once with `code`, from the clock's own end, where the main
/// thread has not answered the clock (harness/F.6/SESSION.md, "What a scripted run must show"). It
/// writes nothing, not even the session's folder: a main thread that does not answer may be the one
/// that holds the standard output, or the standard output may be blocked, and a write would then
/// keep the process from ending. No handler of the process's end is run either, so that nothing that
/// such a main thread holds can keep the process from ending. The session's log is written line by
/// line; of the pad's log, a line that its thread has not yet written is lost, as in a process
/// killed outright (`pad/log.rs`).
fn end_now(code: i32) -> ! {
    // SAFETY: `_exit` ends the process at once and returns to nothing; it runs no code of this
    // process, and the session's lock, a lock on an open file, goes with the process.
    unsafe { libc::_exit(code) }
}

/// The allowance of the repeats once `more` ms are added to the `held` ms: their sum, held to [`REPEAT_CAP`].
fn allowed_ms(held: u64, more: u64) -> u64 {
    let cap = u64::try_from(REPEAT_CAP.as_millis()).unwrap_or(u64::MAX);
    held.saturating_add(more).min(cap)
}

/// The time after which the clock ends a scripted run whose repeats are allowed `allowed` ms.
fn scripted_limit(allowed: u64) -> Duration {
    SCRIPTED_LIMIT + Duration::from_millis(allowed)
}

/// Prints a line on the terminal the harness was started from, unless the end is asked for.
fn say(text: &str) {
    if !ENDING.load(Ordering::SeqCst) {
        println!("f6-harness: {text}");
    }
}

/// What the page is told of the bundled face: what `face.txt` and `covered.txt` hold, and how
/// many distinct characters of the three sheets the face lacks.
#[derive(Serialize, Clone)]
struct Face {
    /// The face's name, its count of glyphs and the digest of its file, from `face.txt`; null
    /// where there is no `face.txt`.
    name: Option<String>,
    glyphs: Option<u64>,
    sha256: Option<String>,
    /// The code points from U+3400 to U+9FFF of `covered.txt`, and the distinct characters of
    /// the three sheets that are not among them; each -1 where there is no `covered.txt`.
    covered: i64,
    missing: i64,
    /// The distinct characters of the three sheets, every one the atlas draws.
    characters: Vec<String>,
}

impl Face {
    fn read(sheets: &[Made], covered: Option<&Covered>) -> Self {
        let note = std::fs::read_to_string(face_folder().join("face.txt")).ok();
        let field = |name: &str| {
            note.as_deref().and_then(|text| {
                text.lines()
                    .find_map(|line| line.strip_prefix(name)?.strip_prefix('='))
                    .map(|value| value.trim().to_owned())
            })
        };
        let mut seen = HashSet::new();
        let mut characters = Vec::new();
        for made in sheets {
            for tile in &made.reply.tiles {
                for slot in tile.slots.iter().flatten() {
                    if seen.insert(slot.as_str()) {
                        characters.push(slot.clone());
                    }
                }
            }
        }
        let (count, missing) = match covered {
            Some(covered) => {
                let codes: HashSet<u32> = covered.codes.iter().copied().collect();
                let lacking = characters
                    .iter()
                    .filter(|id| {
                        id.chars()
                            .last()
                            .is_none_or(|c| !codes.contains(&u32::from(c)))
                    })
                    .count();
                (covered.codes.len() as i64, lacking as i64)
            }
            None => (-1, -1),
        };
        Self {
            name: field("name"),
            glyphs: field("glyphs").and_then(|g| g.parse().ok()),
            sha256: field("sha256"),
            covered: count,
            missing,
            characters,
        }
    }
}

/// What the application holds while it runs.
struct Harness {
    /// The round of the session. A scripted run (`Round::All` or `Round::SixScripted`) never sleeps
    /// the machine, never goes to full screen, and its window stands aside (`aside.rs`).
    round: Round,
    /// The three made-up sheets, made before the first asking.
    sheets: Vec<Made>,
    face: Face,
    /// What Rust measured of the last asking for a sheet.
    last_reply: Mutex<ReplyMeasure>,
    /// The session's log.
    session: Mutex<Session>,
    /// What the page is told as it starts, measured when the page first asks.
    plan: Mutex<Option<Plan>>,
    /// The power source and Low Power Mode, read as the harness started.
    power: Power,
    /// The panel's own size in pixels, read as the harness started.
    panel: Panel,
    /// The made hidden page of a scripted run (`F6_HIDE_IN`), or none.
    hide: Option<Hide>,
}

impl Harness {
    fn sheet(&self, name: &str) -> Result<&Made, String> {
        self.sheets
            .iter()
            .find(|made| made.name == name)
            .ok_or_else(|| format!("the harness has the sheets day, mid and full, not `{name}`"))
    }
}

/// What the page is told as it starts.
#[derive(Serialize, Clone)]
struct Plan {
    scripted: bool,
    /// The session is the sleep part alone (`--sleep`).
    sleep: bool,
    /// The round of the session, as its `session` line names it: `5a`, `5b`, `5c`, `5d`, `6`,
    /// `all` or `sleep`. Round 6's sitting and its scripted pass share the word `6`, and `scripted`
    /// tells them apart.
    round: &'static str,
    /// The session's folder, its full path.
    session: String,
    /// The screen's area under its menu bar, what the window's frame adds to its content as
    /// macOS reports them, and the page's own size as the page gave it, in points.
    work_width: f64,
    work_height: f64,
    frame_width: f64,
    frame_height: f64,
    shown_width: f64,
    shown_height: f64,
    /// The stage of file 07 section 4.1: the trackpad's proportions in mm, and the share of
    /// the window's width it takes, from which the page lays the stage out as unit F.1's does.
    pad_width_mm: f64,
    pad_height_mm: f64,
    stage_width: f64,
    /// The power source and Low Power Mode, read as the harness started.
    power: Power,
    /// The panel's own size in pixels, 0 where it could not be read, for the `display` line.
    panel_width: u32,
    panel_height: u32,
    /// The three `sheet` lines, in the order day, mid, full, as Rust made the sheets.
    sheets: Vec<String>,
    /// The bundled face, as `face.txt` and `covered.txt` give it.
    face: Face,
    /// The made hidden page of a scripted run, or null: in every other start it is null.
    hide: Option<Hide>,
}

impl Plan {
    /// Measures the screen the window stands on.
    fn measure(
        window: &WebviewWindow,
        harness: &Harness,
        session: String,
        shown: (f64, f64),
    ) -> tauri::Result<Self> {
        let (work_width, work_height, frame_width, frame_height) = screen(window)?;
        Ok(Self {
            scripted: harness.round.scripted(),
            sleep: harness.round == Round::Sleep,
            round: harness.round.word(),
            session,
            work_width,
            work_height,
            frame_width,
            frame_height,
            shown_width: shown.0,
            shown_height: shown.1,
            pad_width_mm: PAD_WIDTH_MM,
            pad_height_mm: PAD_HEIGHT_MM,
            stage_width: STAGE_WIDTH,
            power: harness.power,
            panel_width: harness.panel.width,
            panel_height: harness.panel.height,
            sheets: harness.sheets.iter().map(Made::line).collect(),
            face: harness.face.clone(),
            hide: harness.hide.clone(),
        })
    }
}

/// The screen's area under its menu bar and what the window's frame adds to its content, in
/// points.
fn screen(window: &WebviewWindow) -> tauri::Result<(f64, f64, f64, f64)> {
    let monitor = match window.current_monitor()? {
        Some(monitor) => Some(monitor),
        None => window.primary_monitor()?,
    };
    let monitor = monitor.ok_or_else(|| {
        tauri::Error::Anyhow(std::io::Error::other("the window stands on no screen").into())
    })?;
    let scale = monitor.scale_factor();
    let work = monitor.work_area().size;
    let outer = window.outer_size()?;
    let inner = window.inner_size()?;
    Ok((
        f64::from(work.width) / scale,
        f64::from(work.height) / scale,
        f64::from(outer.width.saturating_sub(inner.width)) / scale,
        f64::from(outer.height.saturating_sub(inner.height)) / scale,
    ))
}

/// The time in Rust from the command entered to its reply handed to Tauri, in ms, and the
/// reply's size in bytes.
#[derive(Serialize, Clone, Copy, Default)]
struct ReplyMeasure {
    rust_ms: f64,
    bytes: usize,
}

fn poisoned<T>(_: T) -> String {
    "a lock was poisoned".to_owned()
}

/// A made-up sheet's reply, in the shape of file 08 section 3.2's `map_sheet("meanings")`:
/// as JSON (`form` "json"), or as bytes through Tauri's binary reply (`form` "bytes"), which
/// the page reads into the same object. `sheet` is `day`, `mid` or `full`.
#[tauri::command]
async fn map_sheet(
    state: State<'_, Harness>,
    sheet: String,
    form: String,
) -> Result<Response, String> {
    let entered = Instant::now();
    let made = state.sheet(&sheet)?;
    let body = match form.as_str() {
        "json" => InvokeResponseBody::Json(made.reply_json()),
        "bytes" => InvokeResponseBody::Raw(made.to_bytes()),
        _ => return Err(format!("no form `{form}`: `json` or `bytes`")),
    };
    let bytes = match &body {
        InvokeResponseBody::Json(text) => text.len(),
        InvokeResponseBody::Raw(raw) => raw.len(),
    };
    let measure = ReplyMeasure {
        rust_ms: entered.elapsed().as_secs_f64() * 1_000.0,
        bytes,
    };
    *state.last_reply.lock().map_err(poisoned)? = measure;
    Ok(Response::new(body))
}

/// What Rust measured of the last asking for a sheet.
#[tauri::command]
fn reply_measure(state: State<'_, Harness>) -> Result<ReplyMeasure, String> {
    Ok(*state.last_reply.lock().map_err(poisoned)?)
}

/// The states of file 08 section 4.6 for a sheet's tiles and characters, in place of file 02's
/// `learner_confidence_map`; asked once for each sheet, and in no measure.
#[tauri::command]
async fn map_states(state: State<'_, Harness>, sheet: String) -> Result<Response, String> {
    let made = state.sheet(&sheet)?;
    let text = serde_json::to_string(&states::of(made)).map_err(|error| error.to_string())?;
    Ok(Response::new(InvokeResponseBody::Json(text)))
}

/// What the page is told as it starts, from the screen and from the page's own size as the
/// page gives it (`width`, `height`, in points). Measured when the page first asks, since
/// macOS gives a window the size it can show only once the window is on the screen; the
/// measure is written to the log in a line that the form does not list, which the reckoning
/// leaves out.
#[tauri::command]
fn harness_plan(
    window: WebviewWindow,
    state: State<'_, Harness>,
    width: f64,
    height: f64,
) -> Result<Plan, String> {
    let mut kept = state.plan.lock().map_err(poisoned)?;
    if let Some(plan) = kept.as_ref() {
        return Ok(plan.clone());
    }
    let mut session = state.session.lock().map_err(poisoned)?;
    let plan = Plan::measure(
        &window,
        &state,
        session.folder.display().to_string(),
        (width, height),
    )
    .map_err(|error| error.to_string())?;
    let screen = format!(
        "screen work_width={} work_height={} frame_width={} frame_height={} shown_width={} shown_height={}",
        plan.work_width,
        plan.work_height,
        plan.frame_width,
        plan.frame_height,
        plan.shown_width,
        plan.shown_height,
    );
    say(&screen);
    session
        .append(&[screen])
        .map_err(|error| format!("the log could not be written: {error}"))?;
    *kept = Some(plan.clone());
    Ok(plan)
}

/// Appends the lines the page kept to the session's log.
#[tauri::command]
fn log_lines(state: State<'_, Harness>, lines: Vec<String>) -> Result<(), String> {
    state
        .session
        .lock()
        .map_err(poisoned)?
        .append(&lines)
        .map_err(|error| format!("the log could not be written: {error}"))
}

/// Prints a line on the terminal the harness was started from: what the page is doing, for
/// whoever watches a scripted run.
#[tauri::command]
fn note(text: String) {
    say(&text);
}

/// Puts the window to full screen, or back. Refused in a scripted run.
#[tauri::command]
fn set_full(window: WebviewWindow, state: State<'_, Harness>, on: bool) -> Result<(), String> {
    if state.round.scripted() {
        return Err("a scripted run never goes to full screen".to_owned());
    }
    window.set_fullscreen(on).map_err(|error| error.to_string())
}

/// Puts the machine to sleep, by `pmset sleepnow`. Refused in a scripted run: only the key of
/// the owner's session calls it.
#[tauri::command]
async fn sleep_machine(state: State<'_, Harness>) -> Result<(), String> {
    if state.round.scripted() {
        return Err("a scripted run never puts the machine to sleep".to_owned());
    }
    let output = tauri::async_runtime::spawn_blocking(|| {
        std::process::Command::new("/usr/bin/pmset")
            .arg("sleepnow")
            .output()
    })
    .await
    .map_err(|error| error.to_string())?
    .map_err(|error| format!("pmset could not be started: {error}"))?;
    if output.status.success() {
        Ok(())
    } else {
        Err(format!(
            "pmset ended with {}: {}",
            output.status,
            String::from_utf8_lossy(&output.stderr).trim()
        ))
    }
}

/// Lengthens a scripted run's clock by the `ms` that a try of a leg took, which the page is about to run again
/// because it was hidden in it. Refused in every other start, which runs no leg again.
#[tauri::command]
fn allow_repeat(state: State<'_, Harness>, ms: u64) -> Result<(), String> {
    if !state.round.scripted() {
        return Err("only a scripted run runs a leg again".to_owned());
    }
    let _ = REPEAT_ALLOWED_MS.fetch_update(Ordering::SeqCst, Ordering::SeqCst, |held| {
        Some(allowed_ms(held, ms))
    });
    Ok(())
}

/// Ends the application with `code`. The session's folder is printed once the window has
/// closed.
#[tauri::command]
fn finish(app: AppHandle, code: i32) {
    say("the session is done");
    end(&app, code);
}

/// Opens the window and returns the application's status when it ends, having printed the
/// session's folder, its full path, as its last line.
fn run(round: Round, into: Option<PathBuf>, hide: Option<Hide>) -> tauri::Result<i32> {
    let scripted = round.scripted();
    // The session's lock, first, before the session's folder is made, so that a start refused
    // while another session runs leaves no folder behind (`pad/lock.rs`). Held to the end, and
    // handed to the watcher in a run with the pad, which holds it while it watches.
    let lock = match take_lock() {
        Ok(Some(lock)) => lock,
        Ok(None) => {
            eprintln!(
                "f6-harness: another session of the harness is running, from this copy of the repository or another (lock: held ({})); nothing is started",
                lock_named()
            );
            return Ok(LOCK_HELD_STATUS);
        }
        Err(error) => {
            eprintln!(
                "f6-harness: the lock {} could not be taken ({error}); nothing is started",
                lock_named()
            );
            return Ok(LOCK_HELD_STATUS);
        }
    };
    let mut session = Session::start(round.word(), scripted, into.as_deref())?;
    let name = session.name.clone();
    let folder = session.folder.clone();
    println!("f6-harness: the session is {name}");
    // The pad's own log, beside the session's (harness/F.6/SESSION.md, `pad.jsonl`), opened in
    // every start with a window; its first line is this start's.
    f6_harness::log::open(&folder.join("pad.jsonl"))?;
    f6_harness::log::set_part(0, "");
    f6_harness::log::put(
        "diag",
        fields! {
            "name" => "start", "pid" => std::process::id(), "commit" => session::COMMIT,
            "tree_clean" => session::TREE_CLEAN, "round" => round.word(), "scripted" => i32::from(scripted),
            "pad" => i32::from(f6_harness::run::pad()), "wall_ms" => wall_ms(),
        },
    );
    let sitting = match round {
        Round::A => Some("5a"),
        Round::B => Some("5b"),
        Round::C => Some("5c"),
        Round::D => Some("5d"),
        Round::Six => Some("6"),
        // A scripted run is no sitting, `--scripted-6` no more than `--scripted`, so that its page
        // keeps its own key events.
        Round::All | Round::SixScripted | Round::Sleep => None,
    };
    f6_harness::commands::started(&name, scripted, sitting);
    // The pad's half of the start: the permit, granted by `--sitting 5b`, `--sitting 5c`,
    // `--sitting 5d` and `--sitting 6` alone, the attach of an ordinary start, the guard, the
    // watcher and the ticker, each of which makes no call and puts nothing in place outside a run
    // with the pad (`pad/commands.rs`, `start`).
    f6_harness::commands::start(&folder, &lock);
    // Read once, as the harness starts, and written into the `power` line.
    let power = Power::read();
    let line = power.line();
    println!("f6-harness: {line}");
    session.append(&[line])?;
    // Read once, as the harness starts, and written by the page into the `display` line.
    let panel = Panel::read();
    // The trackpad's six settings, round 5c's four and `Clicking` from its two domains (round 5d),
    // read once, before the window opens, and written by the page into the `trackpad` line
    // (`pad/tap.rs`).
    f6_harness::tap::read_settings();
    let covered = Covered::read(&face_folder());
    let sheets = make_sheets(covered.as_ref());
    for made in &sheets {
        say(&made.line());
    }
    let face = Face::read(&sheets, covered.as_ref());
    let harness = Harness {
        round,
        sheets,
        face,
        last_reply: Mutex::new(ReplyMeasure::default()),
        session: Mutex::new(session),
        plan: Mutex::new(None),
        power,
        panel,
        hide,
    };
    // A scripted run has no menu, so that no key of a menu acts on it, and does not make itself the
    // active application as it starts (`aside.rs`). In every other start both are true, their
    // default.
    let builder = tauri::Builder::default().enable_macos_default_menu(!scripted);
    #[cfg(target_os = "macos")]
    let builder = builder.activate_ignoring_other_apps(!scripted);
    #[cfg_attr(not(target_os = "macos"), allow(unused_mut))]
    let mut app = builder
        .manage(harness)
        .invoke_handler(tauri::generate_handler![
            map_sheet,
            map_states,
            reply_measure,
            harness_plan,
            log_lines,
            note,
            set_full,
            sleep_machine,
            finish,
            allow_repeat,
            f6_harness::commands::pad_hello,
            f6_harness::commands::pad_part,
            f6_harness::commands::now,
            f6_harness::commands::way_out_shown,
            f6_harness::commands::pad_ask,
            f6_harness::commands::leave_write_mode,
            f6_harness::commands::trial_not_back,
            f6_harness::commands::pad_tap,
            f6_harness::played::play_touches,
            f6_harness::played::play_events,
            f6_harness::played::play_key,
            f6_harness::played::play_clicks
        ])
        .on_window_event(move |window, event| {
            // A scripted run's window stands aside, and is watched for a move by the system
            // (`aside.rs`).
            if scripted {
                aside::window_event(window, event);
                return;
            }
            // The window's events in a run with the pad alone (the plan of round 5b, section 5).
            if !f6_harness::run::pad() {
                return;
            }
            match event {
                tauri::WindowEvent::Focused(on) => f6_harness::commands::focus(*on),
                tauri::WindowEvent::Moved(_) => f6_harness::mode::repark("moved"),
                tauri::WindowEvent::Resized(_) => f6_harness::mode::repark("resized"),
                tauri::WindowEvent::CloseRequested { .. } => f6_harness::mode::leave("closed", true),
                _ => {}
            }
        })
        .setup(move |app| {
            let window = tauri::WebviewWindowBuilder::new(
                app,
                "main",
                tauri::WebviewUrl::App("index.html".into()),
            )
            .title("F.6: the map at full size");
            // A scripted run's window is built with no title bar and no shadow, with the inner size
            // the page had and already at the corner, and hidden, so that it is placed before it is
            // seen; it neither takes the keyboard nor makes the application active, can never become
            // the key window, and floats, at the level that `aside::place` sets (`aside.rs`). It is
            // built unresizable: tao gives a borderless window an edge that can be dragged unless it
            // is built so, and leaves that edge out of the window's style as it makes the window,
            // with the inner size as asked and no call after. Every other start's window is as it
            // was.
            let window = if scripted {
                let frame = aside::asked((WINDOW_WIDTH, WINDOW_HEIGHT))?;
                window
                    .inner_size(frame.width, frame.height)
                    .position(frame.left, frame.top)
                    .decorations(false)
                    .resizable(false)
                    .shadow(false)
                    .visible(false)
                    .focused(false)
                    .focusable(false)
            } else {
                window.inner_size(WINDOW_WIDTH, WINDOW_HEIGHT).center()
            }
            .build()?;
            // The pad's half of the setup: in every run with a window, the handle by which the
            // played events and the pad's own ends of a hold reach the main thread, where the
            // core lives; and the native view, the key monitor and the observers, each of which
            // puts nothing in place outside a run with the pad (`pad/commands.rs`, `setup`).
            f6_harness::commands::setup(app.handle(), &window)?;
            if scripted {
                // A scripted run's window keeps the inner size the page had, and stands aside: only
                // a corner of it lies on the working area (and, where the Dock is shown, the part in
                // the Dock's band: `aside.rs`), so that WebKit, which stops a page's frames while
                // its window is wholly covered, keeps drawing while the owner works in front of it. It
                // goes to no full screen.
                aside::place(app.handle(), &window)?;
                let handle = app.handle().clone();
                std::thread::spawn(move || {
                    let started = Instant::now();
                    // The allowance of the repeats is read again at each waking: it grows as legs are run again.
                    let limit = loop {
                        let limit = scripted_limit(REPEAT_ALLOWED_MS.load(Ordering::SeqCst));
                        match limit.checked_sub(started.elapsed()) {
                            Some(left) if !left.is_zero() => std::thread::sleep(left),
                            _ => break limit,
                        }
                    };
                    // The clock's own end is set going first, on a thread of its own: the process
                    // ends by itself, with the clock's status and writing nothing, once the main
                    // thread has had `SCRIPTED_GRACE` to answer; where it answered, it ends the
                    // process itself, and the clock's end does nothing. Set going before the clock
                    // says anything, so that a standard output that is blocked, which would hold
                    // the line below, cannot keep the process from ending.
                    std::thread::spawn(|| {
                        std::thread::sleep(SCRIPTED_GRACE);
                        if !PROCESS_ENDED.swap(true, Ordering::SeqCst) {
                            end_now(ENDED_BY_THE_CLOCK);
                        }
                    });
                    say(&format!(
                        "the scripted run ended by the clock after {} s",
                        limit.as_secs()
                    ));
                    end(&handle, ENDED_BY_THE_CLOCK);
                });
            }
            Ok(())
        })
        .build(tauri::generate_context!())?;
    // A scripted run is an accessory: no icon in the Dock and no menu bar of its own. Applied as the
    // application launches, before any window exists.
    #[cfg(target_os = "macos")]
    if scripted {
        app.set_activation_policy(tauri::ActivationPolicy::Accessory);
    }
    // A scripted run holds an activity against App Nap for its life (`aside.rs`).
    let _awake = scripted.then(aside::stay_awake);
    let returned = app.run_return(|_, event| {
        if let tauri::RunEvent::Exit = event {
            // The pad let go, the watcher told that the end is chosen, and every line of the
            // pad's log on the disk, before the folder is printed. Outside a run with the pad the
            // first makes no call and the second has no watcher to tell.
            f6_harness::mode::leave("exit", true);
            f6_harness::log::put("diag", fields! {"name" => "exit"});
            f6_harness::watcher::bye();
            f6_harness::log::flush();
        }
    });
    // A scripted run's clock may already be ending the process, the main thread having answered
    // later than `SCRIPTED_GRACE`: the end is then the clock's, and the main thread waits for it.
    if scripted && PROCESS_ENDED.swap(true, Ordering::SeqCst) {
        loop {
            std::thread::park();
        }
    }
    ENDING.store(true, Ordering::SeqCst);
    // Every line of the pad's log on the disk before the folder is printed.
    f6_harness::log::flush();
    // The last line, at every end of the window: the session's folder, and nothing else.
    println!("{}", folder.display());
    let asked = STATUS.load(Ordering::SeqCst);
    Ok(if asked != 0 { asked } else { returned })
}

#[cfg(test)]
mod tests {
    use super::*;

    fn words(line: &str) -> Vec<String> {
        line.split_whitespace().map(str::to_owned).collect()
    }

    #[test]
    fn a_scripted_run_takes_its_folder_and_nothing_else_does() {
        let into = |line: &str, scripted: Round| match mode(&words(line)) {
            Ok(Mode::Window { round, into }) if round == scripted => into,
            _ => panic!("`{line}` is no scripted run of {scripted:?}"),
        };
        assert_eq!(into("--scripted", Round::All), None);
        assert_eq!(
            into("--scripted --into /x", Round::All),
            Some(PathBuf::from("/x"))
        );
        assert_eq!(
            into("--into /x --scripted", Round::All),
            Some(PathBuf::from("/x"))
        );
        // Round 6's scripted pass, alone or followed by its folder.
        assert_eq!(into("--scripted-6", Round::SixScripted), None);
        assert_eq!(
            into("--scripted-6 --into /x", Round::SixScripted),
            Some(PathBuf::from("/x"))
        );
        for refused in [
            "--into /x",
            "--sleep --into /x",
            "--sheets-out",
            "--sheet /x",
            "--into /x --scripted-6",
            "--scripted-6 --into",
            "--scripted-6 /x",
            "--sitting 6 --into /x",
        ] {
            assert!(mode(&words(refused)).is_err(), "{refused}");
        }
        assert!(matches!(
            mode(&words("--sheets-out /x")),
            Ok(Mode::SheetsOut(folder)) if folder == Path::new("/x")
        ));
    }

    #[test]
    fn each_start_names_its_round_and_the_plain_start_opens_no_window() {
        let round = |line: &str| match mode(&words(line)) {
            Ok(Mode::Window { round, into: None }) => round,
            _ => panic!("`{line}` opens no window of its own"),
        };
        assert_eq!(round("--sitting 5d"), Round::D);
        assert_eq!(round("--sitting 5c"), Round::C);
        assert_eq!(round("--sitting 5b"), Round::B);
        assert_eq!(round("--sitting 5a"), Round::A);
        assert_eq!(round("--sitting 6"), Round::Six);
        assert_eq!(round("--sleep"), Round::Sleep);
        assert_eq!(round("--scripted"), Round::All);
        assert_eq!(round("--scripted-6"), Round::SixScripted);
        assert_eq!(
            ["5a", "5b", "5c", "5d", "6", "all", "6", "sleep"],
            [
                Round::A,
                Round::B,
                Round::C,
                Round::D,
                Round::Six,
                Round::All,
                Round::SixScripted,
                Round::Sleep,
            ]
            .map(Round::word)
        );
        // Only the two scripted runs are scripted: they never sleep the machine nor go to full
        // screen.
        assert!(Round::All.scripted());
        assert!(Round::SixScripted.scripted());
        for owner in [
            Round::A,
            Round::B,
            Round::C,
            Round::D,
            Round::Six,
            Round::Sleep,
        ] {
            assert!(!owner.scripted(), "{owner:?}");
        }
        // The plain start prints the usage, which names the owner's start of round 5d, and that
        // of round 6.
        match mode(&[]) {
            Err(usage) => assert!(
                usage.contains("--sitting 5d") && usage.contains("--sitting 6"),
                "{usage}"
            ),
            Ok(_) => panic!("the plain start opened a window"),
        }
        // `--sitting` with any other word, with none, or beside any other word.
        for refused in [
            "--sitting",
            "--sitting 5e",
            "--sitting 06",
            "--sitting 6a",
            "--sitting six",
            "--sitting 6 5d",
            "--sitting 5d 6",
            "--sitting 6 --scripted-6",
            "--scripted-6 --sitting 6",
            "--sitting 6 --scripted",
            "--sitting 6 --sleep",
            "--sitting 6 --sheets-out /x",
            "--scripted-6 --into /x --sitting 6",
            "--scripted-6 --scripted",
            "--scripted --scripted-6",
            "--scripted-6 --sleep",
            "--scripted 6",
            "--scripted6",
            "6",
            "--sitting 5D",
            "--sitting 5C",
            "--sitting c",
            "--sitting both",
            "--sitting all",
            "--sitting sleep",
            "--sitting 5B",
            "--sitting 5b 5a",
            "--sitting 5c 5b",
            "--sitting 5d 5c",
            "--sitting 5c 5d",
            "--sitting 5d --sitting 5c",
            "--sitting 5c --sitting 5d",
            "--sitting 5d --scripted",
            "--scripted --sitting 5d",
            "--sitting 5d --sleep",
            "--sleep --sitting 5d",
            "--sitting 5d --into /x",
            "--into /x --sitting 5d",
            "--sitting 5d --sheets-out /x",
            "--sheets-out /x --sitting 5d",
            "--scripted --into /x --sitting 5d",
            "--sitting 5b --scripted",
            "--sitting 5c --scripted",
            "--scripted --sitting 5b",
            "--scripted --sitting 5c",
            "--sitting 5a --sleep",
            "--sleep --sitting 5b",
            "--sleep --sitting 5c",
            "--sitting 5b --into /x",
            "--sitting 5c --into /x",
            "--into /x --sitting 5a",
            "--into /x --sitting 5c",
            "--sitting 5b --sheets-out /x",
            "--sitting 5c --sheets-out /x",
            "--sheets-out /x --sitting 5b",
            "--scripted --into /x --sitting 5b",
            "--scripted --into /x --sitting 5c",
            "5d",
            "5c",
            "5b",
            "5a",
        ] {
            assert!(mode(&words(refused)).is_err(), "{refused}");
        }
    }

    #[test]
    fn the_repeats_lengthen_a_scripted_runs_limit_by_their_sum_and_180_s_at_the_most() {
        assert_eq!(allowed_ms(0, 5_000), 5_000);
        assert_eq!(allowed_ms(5_000, 4_100), 9_100);
        assert_eq!(allowed_ms(170_000, 20_000), 180_000);
        assert_eq!(allowed_ms(0, u64::MAX), 180_000);
        assert_eq!(allowed_ms(180_000, u64::MAX), 180_000);
        assert_eq!(scripted_limit(0), Duration::from_secs(420));
        assert_eq!(
            scripted_limit(allowed_ms(0, u64::MAX)),
            Duration::from_secs(600)
        );
    }

    #[test]
    fn the_made_hidden_page_is_a_scripted_runs_alone_and_in_its_one_form() {
        let tried = |line: &str, word: Option<&str>| {
            let mode = mode(&words(line)).unwrap_or_else(|usage| panic!("`{line}`: {usage}"));
            seam(&mode, word.map(OsStr::new))
        };
        // With no word every start is as it was.
        for line in [
            "--sitting 5a",
            "--sitting 5b",
            "--sitting 5c",
            "--sitting 5d",
            "--sitting 6",
            "--sleep",
            "--sheets-out /x",
            "--scripted",
            "--scripted --into /x",
            "--scripted-6",
            "--scripted-6 --into /x",
        ] {
            assert_eq!(tried(line, None), Ok(None), "{line}");
        }
        let hide = |leg: &str, ms| {
            Some(Hide {
                leg: leg.to_owned(),
                ms,
            })
        };
        assert_eq!(
            tried("--scripted", Some("click-mid-2:600")),
            Ok(hide("click-mid-2", 600))
        );
        assert_eq!(
            tried("--scripted --into /x", Some("free:1")),
            Ok(hide("free", 1))
        );
        assert_eq!(
            tried("--into /x --scripted", Some("free:5000")),
            Ok(hide("free", 5000))
        );
        // With the word, a start that is not `--scripted` is refused, a sitting among them, and
        // round 6's scripted pass, whatever its form.
        for line in [
            "--sitting 5a",
            "--sitting 5b",
            "--sitting 5c",
            "--sitting 5d",
            "--sitting 6",
            "--sleep",
            "--sheets-out /x",
            "--scripted-6",
            "--scripted-6 --into /x",
        ] {
            for word in ["click-mid-2:600", "", "nonsense"] {
                let refused = tried(line, Some(word)).expect_err(line);
                assert!(refused.contains(HIDE_IN), "{refused}");
            }
        }
        for word in [
            "",
            "free",
            "free:",
            ":600",
            "free:0",
            "free:5001",
            "free:+600",
            "free:-1",
            "free:6.5",
            "free:600:1",
            "Free:600",
            "fr ee:600",
            "free:600 ",
            "free:99999999999999999999",
        ] {
            assert!(tried("--scripted", Some(word)).is_err(), "`{word}`");
        }
    }

    #[test]
    fn only_the_sittings_of_5b_5c_5d_and_6_are_runs_with_the_pad() {
        assert!(Round::B.pad());
        assert!(Round::C.pad());
        assert!(Round::D.pad());
        assert!(Round::Six.pad());
        for without in [Round::A, Round::All, Round::SixScripted, Round::Sleep] {
            assert!(!without.pad(), "{without:?}");
        }
    }
}
