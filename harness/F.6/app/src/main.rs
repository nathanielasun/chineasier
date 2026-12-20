//! The harness of unit F.6: one window that draws the made-up sheets of file 08 with the page
//! under `page/`, with the content security policy of the program's own window.
//!
//! ```text
//! f6-harness                         the owner's session
//! f6-harness --sleep                 the owner's session of the sleep part alone
//! f6-harness --scripted [--into DIR] an agent's run, which gives no result; its session is
//!                                    written under DIR where given, and otherwise under the
//!                                    repository's data/harness/F.6/
//! f6-harness --sheets-out DIR        writes the three made-up sheets into DIR as day.json,
//!                                    mid.json and full.json, and ends, opening no window
//! ```
//!
//! A session's last line on the standard output, at every end of the window, is the full
//! path of the session's folder and nothing else.

mod panel;
mod place;
mod power;
mod session;
mod sheet;
mod states;
mod words;

use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::Mutex;
use std::sync::atomic::{AtomicBool, AtomicI32, Ordering};
use std::time::{Duration, Instant};

use serde::Serialize;
use tauri::ipc::{InvokeResponseBody, Response};
use tauri::{AppHandle, LogicalSize, State, WebviewWindow};

use panel::Panel;
use power::Power;
use session::Session;
use sheet::{Covered, Made};

const USAGE: &str = "usage: f6-harness [--scripted [--into DIR] | --sleep | --sheets-out DIR]";

enum Mode {
    /// A window: an agent's scripted run, or the owner's session, of the sleep part alone
    /// where `sleep`; a scripted run's session under `into` where it is given.
    Window {
        scripted: bool,
        sleep: bool,
        into: Option<PathBuf>,
    },
    SheetsOut(PathBuf),
}

fn mode(words: &[String]) -> Result<Mode, String> {
    let window = |scripted, sleep, into: Option<&String>| {
        Ok(Mode::Window {
            scripted,
            sleep,
            into: into.map(PathBuf::from),
        })
    };
    match words {
        [] => window(false, false, None),
        [flag] if flag == "--scripted" => window(true, false, None),
        [a, b, dir] if a == "--scripted" && b == "--into" => window(true, false, Some(dir)),
        [a, dir, b] if a == "--into" && b == "--scripted" => window(true, false, Some(dir)),
        [flag] if flag == "--sleep" => window(false, true, None),
        [flag, dir] if flag == "--sheets-out" => Ok(Mode::SheetsOut(PathBuf::from(dir))),
        _ => Err(USAGE.to_owned()),
    }
}

fn main() -> ExitCode {
    let words: Vec<String> = std::env::args().skip(1).collect();
    match mode(&words) {
        Ok(Mode::SheetsOut(folder)) => match sheets_out(&folder) {
            Ok(()) => ExitCode::SUCCESS,
            Err(error) => {
                eprintln!("f6-harness: {error}");
                ExitCode::FAILURE
            }
        },
        Ok(Mode::Window {
            scripted,
            sleep,
            into,
        }) => match run(scripted, sleep, into) {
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

/// The drawing area that the verdicts rest on, in points.
const AREA_WIDTH: f64 = 1_400.0;
const AREA_HEIGHT: f64 = 900.0;
/// A scripted run ends by the clock after this, whether or not frames came.
const SCRIPTED_LIMIT: Duration = Duration::from_secs(420);
/// The status of a scripted run that the clock ended.
const ENDED_BY_THE_CLOCK: i32 = 3;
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

/// Prints a line on the terminal the harness was started from, unless the end is asked for.
fn say(text: &str) {
    if !ENDING.load(Ordering::SeqCst) {
        println!("f6-harness: {text}");
    }
}

/// What the application holds while it runs.
struct Harness {
    /// Started with `--scripted`: it never sleeps the machine and never goes to full screen.
    scripted: bool,
    /// Started with `--sleep`: the session is the sleep part alone.
    sleep: bool,
    /// The three made-up sheets, made before the first asking.
    sheets: Vec<Made>,
    /// What Rust measured of the last asking for a sheet.
    last_reply: Mutex<ReplyMeasure>,
    /// The session's log.
    session: Mutex<Session>,
    /// Where the legs are shown, measured when the page first asks.
    plan: Mutex<Option<Plan>>,
    /// The power source and Low Power Mode, read as the harness started.
    power: Power,
    /// The panel's own size in pixels, read as the harness started.
    panel: Panel,
}

impl Harness {
    fn sheet(&self, name: &str) -> Result<&Made, String> {
        self.sheets
            .iter()
            .find(|made| made.name == name)
            .ok_or_else(|| format!("the harness has the sheets day, mid and full, not `{name}`"))
    }
}

/// What the page is told as it starts: where the session is and where the legs are shown.
#[derive(Serialize, Clone)]
struct Plan {
    scripted: bool,
    /// The session is the sleep part alone (`--sleep`).
    sleep: bool,
    /// The session's folder, its full path.
    session: String,
    /// Where the legs of the rule are shown: `window`, where the screen shows the window's
    /// 1,400 by 900 points under its menu bar, and otherwise `full`, at full screen.
    screen: &'static str,
    /// Whether the legs are made again at full screen, outside the rule: where the screen
    /// shows both, and never in a scripted run.
    again: bool,
    /// The screen's area under its menu bar, what the window's frame adds to its content as
    /// macOS reports them, and the drawing area that the page was given, in points.
    work_width: f64,
    work_height: f64,
    frame_width: f64,
    frame_height: f64,
    shown_width: f64,
    shown_height: f64,
    /// Whether the screen shows the window's drawing area whole: where it does not, the
    /// owner's session draws its legs at full screen.
    fits: bool,
    /// The power source and Low Power Mode, read as the harness started, which the
    /// introduction names where either is not as the sheet asks.
    power: Power,
    /// The panel's own size in pixels, read as the harness started, 0 where it could not be:
    /// the page writes it into the `display` line beside the screen's points and pixel ratio.
    panel_width: u32,
    panel_height: u32,
}

impl Plan {
    /// Measures the screen the window stands on. The window asks for a drawing area of 1,400
    /// by 900 points, and macOS makes it smaller where the screen cannot show it whole; the
    /// page's own size, `shown`, says what it was given, since the window's content as Tauri
    /// reports it on macOS takes in the title bar.
    fn measure(
        window: &WebviewWindow,
        scripted: bool,
        sleep: bool,
        session: String,
        shown: (f64, f64),
        power: Power,
        panel: Panel,
    ) -> tauri::Result<Self> {
        let monitor = match window.current_monitor()? {
            Some(monitor) => Some(monitor),
            None => window.primary_monitor()?,
        };
        let monitor = monitor.ok_or_else(|| {
            tauri::Error::Anyhow(std::io::Error::other("the window stands on no screen").into())
        })?;
        let scale = monitor.scale_factor();
        let work = monitor.work_area().size;
        let work_width = f64::from(work.width) / scale;
        let work_height = f64::from(work.height) / scale;
        let outer = window.outer_size()?;
        let inner = window.inner_size()?;
        let frame_width = f64::from(outer.width.saturating_sub(inner.width)) / scale;
        let frame_height = f64::from(outer.height.saturating_sub(inner.height)) / scale;
        let (shown_width, shown_height) = shown;
        let fits = work_width >= AREA_WIDTH + frame_width
            && work_height >= AREA_HEIGHT + frame_height
            && shown_width >= AREA_WIDTH
            && shown_height >= AREA_HEIGHT;
        let (screen, again) = match (scripted, fits) {
            (true, _) => ("window", false),
            (false, true) => ("window", true),
            (false, false) => ("full", false),
        };
        Ok(Self {
            scripted,
            sleep,
            session,
            screen,
            again,
            work_width,
            work_height,
            frame_width,
            frame_height,
            shown_width,
            shown_height,
            fits,
            power,
            panel_width: panel.width,
            panel_height: panel.height,
        })
    }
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

/// Where the session is and where the legs are shown, from the screen and from the page's
/// drawing area as the page gives it (`width`, `height`, in points). Measured when the page
/// first asks, since macOS gives a window the size it can show only once the window is on
/// the screen; the measure is written to the log in a line that the form does not list,
/// which the reckoning leaves out.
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
        state.scripted,
        state.sleep,
        session.folder.display().to_string(),
        (width, height),
        state.power,
        state.panel,
    )
    .map_err(|error| error.to_string())?;
    let screen = format!(
        "screen work_width={} work_height={} frame_width={} frame_height={} shown_width={} shown_height={} fits={} legs={} again={}",
        plan.work_width,
        plan.work_height,
        plan.frame_width,
        plan.frame_height,
        plan.shown_width,
        plan.shown_height,
        u8::from(plan.fits),
        plan.screen,
        u8::from(plan.again)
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
    if state.scripted {
        return Err("a scripted run never goes to full screen".to_owned());
    }
    window.set_fullscreen(on).map_err(|error| error.to_string())
}

/// Puts the machine to sleep, by `pmset sleepnow`. Refused in a scripted run: only the key of
/// the owner's session calls it.
#[tauri::command]
async fn sleep_machine(state: State<'_, Harness>) -> Result<(), String> {
    if state.scripted {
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

/// Ends the application with `code`. The session's folder is printed once the window has
/// closed.
#[tauri::command]
fn finish(app: AppHandle, code: i32) {
    say("the session is done");
    end(&app, code);
}

/// Opens the window and returns the application's status when it ends, having printed the
/// session's folder, its full path, as its last line.
fn run(scripted: bool, sleep: bool, into: Option<PathBuf>) -> tauri::Result<i32> {
    let mut session = Session::start(scripted, into.as_deref())?;
    let name = session.name.clone();
    let folder = session.folder.clone();
    println!("f6-harness: the session is {name}");
    // Read once, as the harness starts, and written into a line that the form does not list.
    let power = Power::read();
    let line = power.line();
    println!("f6-harness: {line}");
    session.append(&[line])?;
    // Read once, as the harness starts, and written by the page into the `display` line.
    let panel = Panel::read();
    let covered = Covered::read(&face_folder());
    let sheets = make_sheets(covered.as_ref());
    for made in &sheets {
        say(&made.line());
    }
    let harness = Harness {
        scripted,
        sleep,
        sheets,
        last_reply: Mutex::new(ReplyMeasure::default()),
        session: Mutex::new(session),
        plan: Mutex::new(None),
        power,
        panel,
    };
    let app = tauri::Builder::default()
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
            finish
        ])
        .setup(move |app| {
            let window = tauri::WebviewWindowBuilder::new(
                app,
                "main",
                tauri::WebviewUrl::App("index.html".into()),
            )
            .title("F.6: the map at full size")
            .inner_size(AREA_WIDTH, AREA_HEIGHT)
            .center()
            .build()?;
            if scripted {
                // A scripted run's window is kept inside the screen's area under the menu bar.
                let first = Plan::measure(
                    &window,
                    scripted,
                    sleep,
                    String::new(),
                    (AREA_WIDTH, AREA_HEIGHT),
                    power,
                    panel,
                )?;
                window.set_size(LogicalSize::new(
                    AREA_WIDTH.min(first.work_width - first.frame_width),
                    AREA_HEIGHT.min(first.work_height - first.frame_height),
                ))?;
                window.center()?;
            }
            if scripted {
                let handle = app.handle().clone();
                std::thread::spawn(move || {
                    std::thread::sleep(SCRIPTED_LIMIT);
                    say(&format!(
                        "the scripted run ended by the clock after {} s",
                        SCRIPTED_LIMIT.as_secs()
                    ));
                    end(&handle, ENDED_BY_THE_CLOCK);
                });
            }
            Ok(())
        })
        .build(tauri::generate_context!())?;
    let returned = app.run_return(|_, _| {});
    ENDING.store(true, Ordering::SeqCst);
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
        let into = |line: &str| match mode(&words(line)) {
            Ok(Mode::Window {
                scripted: true,
                sleep: false,
                into,
            }) => into,
            _ => panic!("`{line}` is no scripted run"),
        };
        assert_eq!(into("--scripted"), None);
        assert_eq!(into("--scripted --into /x"), Some(PathBuf::from("/x")));
        assert_eq!(into("--into /x --scripted"), Some(PathBuf::from("/x")));
        for refused in [
            "--into /x",
            "--sleep --into /x",
            "--sheets-out",
            "--sheet /x",
        ] {
            assert!(mode(&words(refused)).is_err(), "{refused}");
        }
        assert!(matches!(
            mode(&words("--sheets-out /x")),
            Ok(Mode::SheetsOut(folder)) if folder == Path::new("/x")
        ));
    }
}
