//! Writes the TypeScript types of the interface, which are generated from the Rust code.
//!
//!     cargo run --package chineasier --bin bindings                  writes app/src/lib/bindings.ts
//!     cargo run --package chineasier --bin bindings -- FILE          writes FILE instead
//!     cargo run --package chineasier --bin bindings -- --check       compares, and writes nothing
//!     cargo run --package chineasier --bin bindings -- --check FILE  compares FILE
//!
//! With `--check` it exits with status 0 when the file holds exactly what is generated, and
//! with status 1 when it differs or is missing. Status 2 means that nothing could be said:
//! the arguments were not understood, or a file could not be written or read.

use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::time::{SystemTime, UNIX_EPOCH};
use std::{env, fs};

const USAGE: &str = "usage: bindings [--check] [FILE]";

fn main() -> ExitCode {
    let mut check = false;
    let mut file: Option<PathBuf> = None;
    for argument in env::args_os().skip(1) {
        if argument == "--check" && !check {
            check = true;
        } else if file.is_none() && !argument.to_string_lossy().starts_with('-') {
            file = Some(PathBuf::from(argument));
        } else {
            eprintln!(
                "bindings: {} was not understood\n{USAGE}",
                argument.to_string_lossy()
            );
            return ExitCode::from(2);
        }
    }
    let file = file.unwrap_or_else(chineasier::bindings_path);
    if check { compare(&file) } else { write(&file) }
}

fn write(file: &Path) -> ExitCode {
    match chineasier::export_bindings(file) {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("bindings: {} could not be written: {error}", file.display());
            ExitCode::from(2)
        }
    }
}

fn compare(file: &Path) -> ExitCode {
    let stamp = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |time| time.as_nanos());
    let scratch = env::temp_dir().join(format!("bindings-{}-{stamp}", std::process::id()));
    let fresh = scratch.join("bindings.ts");
    let generated = fs::create_dir_all(&scratch)
        .map_err(|error| error.to_string())
        .and_then(|()| chineasier::export_bindings(&fresh).map_err(|error| error.to_string()))
        .and_then(|()| fs::read(&fresh).map_err(|error| error.to_string()));
    // The scratch folder is ours alone, and nothing is lost if it cannot be removed.
    let _ = fs::remove_dir_all(&scratch);
    let generated = match generated {
        Ok(bytes) => bytes,
        Err(error) => {
            eprintln!("bindings: the types could not be generated: {error}");
            return ExitCode::from(2);
        }
    };
    match fs::read(file) {
        Ok(held) if held == generated => ExitCode::SUCCESS,
        Ok(_) => {
            eprintln!(
                "bindings: {} differs from what the Rust code generates; \
                 `cargo run --package chineasier --bin bindings` writes it again",
                file.display()
            );
            ExitCode::FAILURE
        }
        Err(error) if error.kind() == std::io::ErrorKind::NotFound => {
            eprintln!(
                "bindings: {} is missing; `cargo run --package chineasier --bin bindings` writes it",
                file.display()
            );
            ExitCode::FAILURE
        }
        Err(error) => {
            eprintln!("bindings: {} could not be read: {error}", file.display());
            ExitCode::from(2)
        }
    }
}
