//! Where the harness writes, and the lock of a session.
//!
//! A session's log holds traces of the owner's hand, which never go into git, so a session is
//! written under `data/harness/F.1/` of the tree the harness was built in, which git ignores:
//! a folder for each session.
//!
//! The lock that one session holds while it runs (the brief, "One session at a time") is one
//! for every copy of the repository on this machine, for this user, in a place outside every
//! working copy (R6 of the build's repair): `Library/Caches/f1-harness-lock/session.lock` under
//! the user's home folder, as the system's record of users gives it. So a self-check started
//! from a test's copy of the tree also ends at once while the owner's session runs. (The folder
//! `Library/Caches/f1-harness/` beside it is WebKit's, which names its caches after the process.)

use std::fs::{File, OpenOptions};
use std::io;
use std::os::fd::AsRawFd;
use std::os::unix::ffi::OsStrExt as _;
use std::path::{Path, PathBuf};

/// The status a start ends with, at once, while another session holds the lock.
pub const LOCK_HELD_STATUS: i32 = 75;

/// The commit the harness was built on, and whether the tree had changes under
/// `harness/F.1/` then (`build.rs`).
pub const COMMIT: &str = env!("F1_COMMIT");
pub const DIRTY: bool = matches!(env!("F1_DIRTY").as_bytes(), b"1");

/// The top of the tree the harness was built in.
#[must_use]
pub fn root() -> PathBuf {
    let app = Path::new(env!("CARGO_MANIFEST_DIR"));
    let top = app.join("..").join("..").join("..");
    top.canonicalize().unwrap_or(top)
}

/// A folder under that tree, given by the path the tree was built from, as cargo was given it,
/// rather than with its links resolved: the path whoever built the tree would write. The last
/// line of a session (N10 of round seven) names the session's folder so.
#[must_use]
pub fn as_built(dir: &Path) -> PathBuf {
    let named = Path::new(env!("CARGO_MANIFEST_DIR")).ancestors().nth(3).map(Path::to_path_buf);
    match (named, dir.strip_prefix(root())) {
        (Some(top), Ok(rest)) if top.is_absolute() => top.join(rest),
        _ => dir.to_path_buf(),
    }
}

/// `data/harness/F.1/` of that tree.
#[must_use]
pub fn data() -> PathBuf {
    root().join("data").join("harness").join("F.1")
}

/// A session's folder.
#[must_use]
pub fn session(name: &str) -> PathBuf {
    data().join(name)
}

/// What the `build.json` of a session's folder says of the session's parts, for `start::keep_parts`
/// (X10 of the build's fifth round): `None` where the folder holds no `build.json` that can be read as
/// JSON, which the session's start then writes as it would in a new folder (a session's start reads the
/// file's kind in the same way); `Some(None)` where the file has no `parts`, a whole session's; and
/// `Some(list)` where it has, the list as it was given. A `parts` that is no list of whole numbers is
/// kept as an empty list, which no start gives, so that no start is let in by a list it cannot match.
/// Reads one file and nothing else.
#[must_use]
pub fn held_parts(name: &str) -> Option<Option<Vec<i64>>> {
    use serde_json::Value;
    let text = std::fs::read_to_string(session(name).join("build.json")).ok()?;
    let build: Value = serde_json::from_str(&text).ok()?;
    Some(match build.get("parts") {
        None | Some(Value::Null) => None,
        Some(list) => Some(
            list.as_array()
                .and_then(|list| list.iter().map(Value::as_i64).collect::<Option<Vec<i64>>>())
                .unwrap_or_default(),
        ),
    })
}

/// The home folder of the user the process runs as, from the system's record of users and not
/// from the environment, so that every start by this user finds the same lock; `HOME` only
/// where the record gives none.
fn home() -> io::Result<PathBuf> {
    let mut buffer = vec![0 as libc::c_char; 4096];
    // SAFETY: a passwd of null pointers and zeros, for getpwuid_r to fill.
    let mut entry: libc::passwd = unsafe { std::mem::zeroed() };
    let mut found: *mut libc::passwd = std::ptr::null_mut();
    // SAFETY: every pointer is valid for the call, and the buffer's length is given.
    let status = unsafe {
        libc::getpwuid_r(libc::getuid(), &raw mut entry, buffer.as_mut_ptr(), buffer.len(), &raw mut found)
    };
    if status == 0 && !found.is_null() && !entry.pw_dir.is_null() {
        // SAFETY: getpwuid_r filled `entry`, whose strings lie in `buffer`, alive here.
        let dir = unsafe { std::ffi::CStr::from_ptr(entry.pw_dir) };
        let dir = PathBuf::from(std::ffi::OsStr::from_bytes(dir.to_bytes()));
        if dir.is_absolute() {
            return Ok(dir);
        }
    }
    match std::env::var_os("HOME").map(PathBuf::from) {
        Some(dir) if dir.is_absolute() => Ok(dir),
        _ => Err(io::Error::other("the user's home folder is not known")),
    }
}

/// The folder of the lock: one for every copy of the repository, for this user.
fn lock_folder() -> io::Result<PathBuf> {
    Ok(home()?.join("Library").join("Caches").join("f1-harness-lock"))
}

/// The file whose lock a running session holds.
///
/// # Errors
///
/// Where the user's home folder is not known.
pub fn lock_file() -> io::Result<PathBuf> {
    Ok(lock_folder()?.join("session.lock"))
}

/// The lock's place in words, for a message: its path, or why it is not known.
#[must_use]
pub fn lock_named() -> String {
    match lock_file() {
        Ok(path) => path.display().to_string(),
        Err(error) => format!("not known: {error}"),
    }
}

fn try_lock(file: &File) -> io::Result<bool> {
    // SAFETY: the descriptor is open for the life of `file`.
    let status = unsafe { libc::flock(file.as_raw_fd(), libc::LOCK_EX | libc::LOCK_NB) };
    if status == 0 {
        return Ok(true);
    }
    let error = io::Error::last_os_error();
    if error.raw_os_error() == Some(libc::EWOULDBLOCK) {
        Ok(false)
    } else {
        Err(error)
    }
}

/// Whether a session holds the lock now. Creates nothing: where the file is not there, no
/// session has ever held it for this user. The lock is taken for an instant and let go.
///
/// # Errors
///
/// Where the lock's place is not known, or the file is there and cannot be opened or locked
/// for another reason.
pub fn lock_is_held() -> io::Result<bool> {
    let path = lock_file()?;
    if !path.exists() {
        return Ok(false);
    }
    let file = OpenOptions::new().read(true).open(&path)?;
    let free = try_lock(&file)?;
    // Closing the file lets the lock go.
    drop(file);
    Ok(!free)
}

/// Takes the lock for the life of the returned file, making the folder and the file where
/// they are not there; `None` while another process holds it.
///
/// # Errors
///
/// Where the lock's place is not known, or its folder or file cannot be made or opened.
pub fn take_lock() -> io::Result<Option<File>> {
    std::fs::create_dir_all(lock_folder()?)?;
    let file = OpenOptions::new().read(true).write(true).create(true).truncate(false).open(lock_file()?)?;
    Ok(if try_lock(&file)? { Some(file) } else { None })
}
