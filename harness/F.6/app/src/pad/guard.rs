//! Carried from harness/F.1/app/src/guard.rs at commit 9517b3a, changed as the plan of round 5b's
//! section 5 has it: `install` puts nothing in place outside a run with the pad. Its thread and its
//! words carry F.6's name where F.1's carried F.1's.
//!
//! The ends of write mode that the application does not choose: a panic, and a signal that
//! can be caught. Each gives the cursor back first (`mode::restore_now`), then logs, then lets
//! the process end. The signal that cannot be caught is the watcher's to answer.

use std::sync::atomic::{AtomicI32, Ordering};

use crate::{fields, log, mode};

static SIGNAL_PIPE: AtomicI32 = AtomicI32::new(-1);

extern "C" fn on_signal(signal: libc::c_int) {
    let byte = signal as u8;
    let fd = SIGNAL_PIPE.load(Ordering::SeqCst);
    if fd >= 0 {
        // SAFETY: write(2) is safe to call in a signal handler; the byte lives on the stack.
        unsafe {
            libc::write(fd, (&raw const byte).cast(), 1);
        }
    }
}

fn ended(cause: &str, was_on: bool) {
    if was_on {
        log::put("event", fields! {"name" => "write_mode_ended", "asked" => 0, "cause" => cause});
    }
}

/// Puts the hook of panics and the handlers of signals in place. Once, at a session's start, and
/// in a run with the pad alone: elsewhere it puts nothing in place.
pub fn install() {
    if !crate::run::pad() {
        return;
    }
    let default = std::panic::take_hook();
    std::panic::set_hook(Box::new(move |info| {
        let was_on = mode::ON.load(Ordering::SeqCst);
        mode::restore_now();
        ended("panic", was_on);
        log::put("event", fields! {"name" => "panic", "message" => info.to_string()});
        crate::watcher::beat_now();
        log::flush();
        default(info);
    }));

    let mut fds = [0; 2];
    // SAFETY: `fds` has room for the two descriptors.
    if unsafe { libc::pipe(fds.as_mut_ptr()) } != 0 {
        eprintln!("f6-harness: no pipe for signals; a signal will end the process without giving the cursor back first");
        return;
    }
    SIGNAL_PIPE.store(fds[1], Ordering::SeqCst);
    let read_end = fds[0];
    let handler = on_signal as extern "C" fn(libc::c_int);
    // SAFETY: the handler only writes one byte to a pipe; SIGPIPE is ignored so that a write to
    // a watcher that has gone gives an error and does not end the process.
    unsafe {
        for signal in [libc::SIGINT, libc::SIGTERM, libc::SIGHUP, libc::SIGQUIT] {
            libc::signal(signal, handler as libc::sighandler_t);
        }
        libc::signal(libc::SIGPIPE, libc::SIG_IGN);
    }
    let _ = std::thread::Builder::new().name("f6-signals".into()).spawn(move || {
        let mut byte = 0u8;
        loop {
            // SAFETY: one byte is read into `byte`.
            let read = unsafe { libc::read(read_end, (&raw mut byte).cast(), 1) };
            if read == 1 {
                break;
            }
            if read == 0 {
                return;
            }
        }
        let was_on = mode::ON.load(Ordering::SeqCst);
        mode::restore_now();
        ended("signal", was_on);
        log::put("event", fields! {"name" => "signal", "signal" => i32::from(byte)});
        crate::watcher::bye();
        log::flush();
        std::process::exit(128 + i32::from(byte));
    });
}
