//! The developer tool `learner` (file 02 section 3.4). `learner captures FOLDER`, where
//! `FOLDER` is one profile's folder, prints one line of JSON, `{"captures": N, "bytes": M}`:
//! how many captures no attempt names, and how many bytes they take.

use std::ffi::OsString;
use std::path::Path;
use std::process::ExitCode;

const USAGE: &str = "usage: learner captures FOLDER";

fn main() -> ExitCode {
    let arguments: Vec<OsString> = std::env::args_os().skip(1).collect();
    match arguments.as_slice() {
        [command, folder] if command.to_str() == Some("captures") => captures(Path::new(folder)),
        _ => {
            eprintln!("{USAGE}");
            ExitCode::FAILURE
        }
    }
}

fn captures(folder: &Path) -> ExitCode {
    let line = learner::count_captures(folder).and_then(|count| {
        serde_json::to_string(&count).map_err(|error| contracts::BoundaryError {
            code: "profile.storage".to_owned(),
            message: error.to_string(),
            detail: (),
        })
    });
    match line {
        Ok(line) => {
            println!("{line}");
            ExitCode::SUCCESS
        }
        Err(error) => {
            eprintln!("learner: {}", error.message);
            ExitCode::FAILURE
        }
    }
}
