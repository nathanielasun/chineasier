//! The developer tool `learner` (file 02 section 3.4). `learner captures FOLDER`, where
//! `FOLDER` is one profile's folder, is to print one line of JSON,
//! `{"captures": N, "bytes": M}`. Nothing is built yet.

use std::process::ExitCode;

fn main() -> ExitCode {
    match std::env::args().nth(1).as_deref() {
        Some("captures") => ExitCode::FAILURE,
        _ => ExitCode::FAILURE,
    }
}
