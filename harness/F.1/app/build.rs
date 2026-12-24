//! Reads `tauri.conf.json`, as every Tauri program's build does, and gives the executables
//! the commit the harness is built on and whether the tree has changes under `harness/F.1/`.
//! The application writes both into a session as it starts (`build.json`), and the
//! reckoning says so in every result's note when there were changes.
//!
//! Git is read, never written. Where it cannot be read, the commit is forty zeros and the tree
//! is taken to have changes, so that no result claims a clean tree it cannot show.

use std::path::{Path, PathBuf};
use std::process::Command;

fn main() {
    let manifest = PathBuf::from(std::env::var("CARGO_MANIFEST_DIR").expect("cargo sets CARGO_MANIFEST_DIR"));
    let harness = manifest.parent().expect("app/ lies in harness/F.1/").to_path_buf();

    let commit = git(&manifest, &["rev-parse", "HEAD"])
        .map(|out| out.trim().to_string())
        .filter(|out| out.len() == 40 && out.bytes().all(|b| b.is_ascii_hexdigit()))
        .unwrap_or_else(|| "0".repeat(40));
    // Run in `harness/F.1/`, so that `.` is the whole harness, the page and `reckon.py` among it.
    let dirty = git(&harness, &["status", "--porcelain", "--untracked-files=all", "--", "."])
        .is_none_or(|out| !out.trim().is_empty());
    println!("cargo:rustc-env=F1_COMMIT={commit}");
    println!("cargo:rustc-env=F1_DIRTY={}", if dirty { "1" } else { "0" });

    // Built again when the commit moves, when the index changes, or when any file of the
    // harness changes: the page's files are embedded by `generate_context!`, which is only
    // read again when the crate is compiled again.
    for place in ["--git-dir", "--git-common-dir"] {
        if let Some(dir) = git(&manifest, &["rev-parse", "--path-format=absolute", place]) {
            let dir = PathBuf::from(dir.trim());
            for name in ["HEAD", "index", "packed-refs", "refs/heads"] {
                let path = dir.join(name);
                if path.exists() {
                    println!("cargo:rerun-if-changed={}", path.display());
                }
            }
        }
    }
    watch(&harness);

    tauri_build::build();
}

/// What a git command prints in `folder`, or nothing where it cannot be run or fails.
fn git(folder: &Path, words: &[&str]) -> Option<String> {
    let done = Command::new("git")
        .args(words)
        .current_dir(folder)
        .env_remove("GIT_DIR")
        .env_remove("GIT_INDEX_FILE")
        .env_remove("GIT_WORK_TREE")
        .output()
        .ok()?;
    done.status.success().then(|| String::from_utf8_lossy(&done.stdout).into_owned())
}

/// Names every file of the harness to cargo, leaving out what a build leaves.
fn watch(folder: &Path) {
    let Ok(entries) = std::fs::read_dir(folder) else {
        return;
    };
    for entry in entries.flatten() {
        let path = entry.path();
        let name = entry.file_name();
        let name = name.to_string_lossy();
        if matches!(name.as_ref(), "target" | "gen" | "__pycache__" | ".DS_Store") {
            continue;
        }
        if path.is_dir() {
            watch(&path);
        } else {
            println!("cargo:rerun-if-changed={}", path.display());
        }
    }
}
