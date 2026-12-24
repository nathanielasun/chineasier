//! `f1-harness --self-check`: what can be shown on this machine without anyone's hand and
//! without the cursor. It makes the window, hidden and without taking the keyboard, and the
//! native view in it; lists the devices that the private framework reports, with their sizes,
//! and whether each function that the binding declares is found; hands a mouse-down and a
//! mouse-up, made in memory and never posted, to the function that reads a click; writes all of
//! it to standard output; and ends by itself within a few seconds, with status 0.
//!
//! It makes no call on the cursor: the process is given no permit (`cursor.rs`), so the one
//! function on the cursor would refuse, and nothing here calls it. It puts no handler of a key
//! in place and registers no command, so nothing in the page can reach the application. It
//! registers no callback with the private framework and starts no device.

use std::io::Write as _;
use std::time::Duration;

use tauri::{WebviewUrl, WebviewWindowBuilder};

use crate::paths;

/// The longest a self-check may take before it ends itself with this status.
const DEADLINE: Duration = Duration::from_secs(20);
const DEADLINE_STATUS: i32 = 3;

/// Makes the native view in the hidden window and says what it is. The view is not hit
/// outside write mode, and the self-check has no write mode.
fn native_view(window: &tauri::WebviewWindow) -> Vec<String> {
    let Some(mtm) = objc2_foundation::MainThreadMarker::new() else {
        return vec!["native view: not made (not on the main thread)".to_string()];
    };
    let pointer = match window.ns_window() {
        Ok(pointer) => pointer,
        Err(error) => return vec![format!("native view: not made (no NSWindow: {error})")],
    };
    // SAFETY: tao gives the NSWindow of the window it made, alive while the window is.
    let ns_window: &objc2_app_kit::NSWindow = unsafe { &*pointer.cast() };
    match crate::view::install(ns_window, mtm) {
        Ok(view) => crate::view::describe(&view),
        Err(error) => vec![format!("native view: not made ({error})")],
    }
}

/// A mouse-down and a mouse-up made in memory by AppKit's own constructor, each handed straight
/// to the function that a session's clicks go through (W1 of the build's fifth round). Neither is
/// posted or sent anywhere: the events exist only as the arguments of that call. The function's
/// line of the log goes nowhere, since the self-check opens no log, and its message to the page
/// neither, since no page has opened the channel.
fn click_line() -> String {
    use objc2_app_kit::{NSEvent, NSEventModifierFlags, NSEventType};
    let made = |kind: NSEventType, pressure: f32| {
        NSEvent::mouseEventWithType_location_modifierFlags_timestamp_windowNumber_context_eventNumber_clickCount_pressure(
            kind,
            objc2_foundation::NSPoint::new(0.0, 0.0),
            NSEventModifierFlags::empty(),
            0.0,
            0,
            None,
            0,
            1,
            pressure,
        )
    };
    match (made(NSEventType::LeftMouseDown, 1.0), made(NSEventType::LeftMouseUp, 0.0)) {
        (Some(down), Some(up)) => {
            let down_stage = crate::capture::click(&down, "down");
            let up_stage = crate::capture::click(&up, "up");
            format!("click: down stage {down_stage}, up stage {up_stage}")
        }
        _ => "click: AppKit made no mouse event".to_string(),
    }
}

/// Runs the self-check. Never returns.
pub fn run(context: tauri::Context<tauri::Wry>) -> ! {
    match paths::lock_is_held() {
        Ok(false) => {}
        Ok(true) => {
            println!("lock: held ({})", paths::lock_named());
            println!("f1-harness self-check: a session of the harness is running, and nothing else is started while it does");
            std::process::exit(paths::LOCK_HELD_STATUS);
        }
        Err(error) => {
            println!("lock: unreadable ({})", paths::lock_named());
            println!("f1-harness self-check: the lock could not be read ({error}), so nothing is started");
            std::process::exit(paths::LOCK_HELD_STATUS);
        }
    }

    std::thread::spawn(|| {
        std::thread::sleep(DEADLINE);
        eprintln!("f1-harness self-check: not done within {} seconds; ending", DEADLINE.as_secs());
        std::process::exit(DEADLINE_STATUS);
    });

    let built = tauri::Builder::default()
        // Not to take the keyboard from whatever the owner is using: the application is not
        // activated at its launch, has no icon in the Dock, and its window is hidden.
        .activate_ignoring_other_apps(false)
        .setup(|app| {
            app.set_activation_policy(tauri::ActivationPolicy::Accessory);
            let mut report = vec![
                "f1-harness self-check".to_string(),
                format!("built on {}{}", paths::COMMIT, if paths::DIRTY { ", with changes under harness/F.1/" } else { "" }),
                format!("lock: free ({})", paths::lock_named()),
            ];
            match WebviewWindowBuilder::new(app, "selfcheck", WebviewUrl::App("selfcheck.html".into()))
                .title("f1-harness self-check")
                .inner_size(480.0, 300.0)
                .visible(false)
                .focused(false)
                .focusable(false)
                .build()
            {
                Ok(window) => {
                    report.push("window: made, hidden and not focused".to_string());
                    report.extend(native_view(&window));
                }
                Err(error) => report.push(format!("window: not made ({error})")),
            }
            report.extend(crate::reader::report());
            report.push(click_line());
            report.push("cursor: no call was made".to_string());
            report.push("self-check: done".to_string());
            let mut out = std::io::stdout().lock();
            for line in &report {
                let _ = writeln!(out, "{line}");
            }
            let _ = out.flush();
            let handle = app.handle().clone();
            std::thread::spawn(move || {
                std::thread::sleep(Duration::from_millis(300));
                handle.exit(0);
            });
            Ok(())
        })
        .build(context);
    match built {
        Ok(app) => {
            app.run(|_, _| {});
            std::process::exit(0);
        }
        Err(error) => {
            println!("f1-harness self-check: the application could not be built ({error})");
            std::process::exit(0);
        }
    }
}
