//! The program: one window, which shows the static site that `app/` builds.

use std::process::ExitCode;

fn main() -> ExitCode {
    match chineasier::run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("chineasier: the program could not start: {error}");
            ExitCode::FAILURE
        }
    }
}
