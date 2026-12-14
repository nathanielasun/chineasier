//! The harness of unit F.6: one window that draws a made-up sheet of 60,000 tiles with the
//! page under `page/`, with the content security policy of the program's own window.
//!
//! ```text
//! f6-harness              the owner's session
//! f6-harness --scripted   an agent's short run, which gives no result
//! f6-harness --sheet FILE writes the made-up sheet's reply to FILE as JSON and ends,
//!                         opening no window
//! ```

mod panel;
mod power;
mod session;
mod sheet;

use std::path::PathBuf;
use std::process::ExitCode;
use std::sync::Mutex;
use std::sync::atomic::{AtomicI32, Ordering};
use std::time::{Duration, Instant};

use serde::Serialize;
use tauri::ipc::{InvokeResponseBody, Response};
use tauri::{AppHandle, LogicalSize, State, WebviewWindow};

use panel::Panel;
use power::Power;
use session::Session;
use sheet::Sheet;

const USAGE: &str = "usage: f6-harness [--scripted | --sheet FILE]";

enum Mode {
    Window { scripted: bool },
    Sheet(PathBuf),
}

fn mode(words: &[String]) -> Result<Mode, String> {
    match words {
        [] => Ok(Mode::Window { scripted: false }),
        [flag] if flag == "--scripted" => Ok(Mode::Window { scripted: true }),
        [flag, path] if flag == "--sheet" => Ok(Mode::Sheet(PathBuf::from(path))),
        _ => Err(USAGE.to_owned()),
    }
}

fn main() -> ExitCode {
    let words: Vec<String> = std::env::args().skip(1).collect();
    match mode(&words) {
        Ok(Mode::Sheet(path)) => match std::fs::write(&path, Sheet::made_up().to_json()) {
            Ok(()) => ExitCode::SUCCESS,
            Err(error) => {
                eprintln!(
                    "f6-harness: the sheet could not be written to {}: {error}",
                    path.display()
                );
                ExitCode::FAILURE
            }
        },
        Ok(Mode::Window { scripted }) => match run(scripted) {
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

/// The drawing area that the verdicts rest on, in points.
const AREA_WIDTH: f64 = 1_400.0;
const AREA_HEIGHT: f64 = 900.0;
/// A scripted run ends by the clock after this, whether or not frames came.
const SCRIPTED_LIMIT: Duration = Duration::from_secs(240);
/// The status of a scripted run that the clock ended.
const ENDED_BY_THE_CLOCK: i32 = 3;
/// The status asked for by `finish` or by the clock. Tauri's event loop on macOS does not
/// hand back the code that a request to exit carried, so the application keeps it here.
static STATUS: AtomicI32 = AtomicI32::new(0);

/// Ends the application with `code` as its status.
fn end(app: &AppHandle, code: i32) {
    STATUS.store(code, Ordering::SeqCst);
    app.exit(code);
}

/// What the application holds while it runs.
struct Harness {
    /// Started with `--scripted`: it never sleeps the machine and never goes to full screen.
    scripted: bool,
    /// The made-up sheet, worked out once before the first asking.
    sheet: Sheet,
    /// What Rust measured of the last asking for the sheet.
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

/// What the page is told as it starts: where the session is and where the legs are shown.
#[derive(Serialize, Clone)]
struct Plan {
    scripted: bool,
    /// The session's folder, from the top of the repository.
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

/// The sheet's reply, in the shape of file 08 section 3.2's `map_sheet("meanings")`: as JSON
/// (`form` "json"), or as bytes through Tauri's binary reply (`form` "bytes"), which the page
/// reads into the same object.
#[tauri::command]
async fn map_sheet(
    state: State<'_, Harness>,
    sheet: String,
    form: String,
) -> Result<Response, String> {
    if sheet != "meanings" {
        return Err(format!(
            "the harness has the sheet `meanings` alone, not `{sheet}`"
        ));
    }
    let entered = Instant::now();
    let body = match form.as_str() {
        "json" => InvokeResponseBody::Json(state.sheet.to_json()),
        "bytes" => InvokeResponseBody::Raw(state.sheet.to_bytes()),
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

/// What Rust measured of the last asking for the sheet.
#[tauri::command]
fn reply_measure(state: State<'_, Harness>) -> Result<ReplyMeasure, String> {
    Ok(*state.last_reply.lock().map_err(poisoned)?)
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
        session.name.clone(),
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
    println!("f6-harness: {screen}");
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
    println!("f6-harness: {text}");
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

/// Ends the application with `code`, saying where the session is.
#[tauri::command]
fn finish(app: AppHandle, state: State<'_, Harness>, code: i32) -> Result<(), String> {
    let name = state.session.lock().map_err(poisoned)?.name.clone();
    println!("f6-harness: the session is in {name}");
    end(&app, code);
    Ok(())
}

/// Opens the window and returns the application's status when it ends.
fn run(scripted: bool) -> tauri::Result<i32> {
    let mut session = Session::start(scripted)?;
    let name = session.name.clone();
    println!("f6-harness: the session is {name}");
    // Read once, as the harness starts, and written into a line that the form does not list.
    let power = Power::read();
    let line = power.line();
    println!("f6-harness: {line}");
    session.append(&[line])?;
    // Read once, as the harness starts, and written by the page into the `display` line.
    let panel = Panel::read();
    let harness = Harness {
        scripted,
        sheet: Sheet::made_up(),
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
                    println!(
                        "f6-harness: the scripted run ended by the clock after {} s",
                        SCRIPTED_LIMIT.as_secs()
                    );
                    end(&handle, ENDED_BY_THE_CLOCK);
                });
            }
            Ok(())
        })
        .build(tauri::generate_context!())?;
    let returned = app.run_return(|_, _| {});
    let asked = STATUS.load(Ordering::SeqCst);
    Ok(if asked != 0 { asked } else { returned })
}
