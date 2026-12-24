//! Reads `tauri.conf.json` as every Tauri application's build does, and gives the
//! application the commit it is built on, which it writes into the first line of each
//! session's log (harness/F.6/SESSION.md).

use std::path::{Path, PathBuf};
use std::process::Command;

/// What stands for the commit where git cannot say: forty zeros, which no repository knows.
const NO_COMMIT: &str = "0000000000000000000000000000000000000000";

fn main() {
    tauri_build::build();

    let here = PathBuf::from(std::env::var_os("CARGO_MANIFEST_DIR").expect("cargo sets it"));
    let commit = git(&here, &["rev-parse", "--verify", "HEAD"])
        .filter(|text| text.len() == 40 && text.bytes().all(|b| b.is_ascii_hexdigit()))
        .unwrap_or_else(|| NO_COMMIT.to_owned());
    // Whether the tree held a change that is not committed when it was built, apart from the
    // files that git ignores. A session of such a build stands for no commit.
    let clean = match git(
        &here,
        &["status", "--porcelain", "--untracked-files=normal"],
    ) {
        Some(text) if text.is_empty() => "1",
        _ => "0",
    };
    println!("cargo:rustc-env=F6_COMMIT={commit}");
    println!("cargo:rustc-env=F6_TREE_CLEAN={clean}");

    // The page is embedded when the crate is compiled, and so is the bundle of PixiJS that
    // the set-up command copies into it: a change there builds the crate again. A change to
    // the harness's own files is asked about again too, for the mark of a clean tree.
    for path in ["page", "src", "build.rs", "Cargo.toml", "tauri.conf.json"] {
        println!("cargo:rerun-if-changed={path}");
    }
    // The prepared face, which git ignores and which the sheet's set-up copies in before the
    // build, is embedded with the page. It is named where it is, since cargo builds again each
    // time for a path that does not exist; where it is not, the page's folder above sees it
    // come.
    if here.join("page").join("face").is_dir() {
        println!("cargo:rerun-if-changed=page/face");
    }
    // The commit changes with HEAD, with the branch it names, and with a commit or a stage.
    for name in ["HEAD", "index", "packed-refs"] {
        rerun_on_git_path(&here, name);
    }
    if let Some(branch) = git(&here, &["symbolic-ref", "-q", "HEAD"]) {
        rerun_on_git_path(&here, &branch);
    }
}

/// Runs git in `folder`, with git's variables of place taken away so that it acts on the
/// repository that holds the folder, and returns what it printed, trimmed.
fn git(folder: &Path, words: &[&str]) -> Option<String> {
    let mut command = Command::new("git");
    command.args(words).current_dir(folder);
    for key in [
        "GIT_DIR",
        "GIT_WORK_TREE",
        "GIT_INDEX_FILE",
        "GIT_OBJECT_DIRECTORY",
        "GIT_COMMON_DIR",
    ] {
        command.env_remove(key);
    }
    let done = command.output().ok()?;
    if !done.status.success() {
        return None;
    }
    Some(String::from_utf8_lossy(&done.stdout).trim().to_owned())
}

fn rerun_on_git_path(folder: &Path, name: &str) {
    if let Some(path) = git(folder, &["rev-parse", "--git-path", name]) {
        let path = folder.join(path);
        if path.exists() {
            println!("cargo:rerun-if-changed={}", path.display());
        }
    }
}
