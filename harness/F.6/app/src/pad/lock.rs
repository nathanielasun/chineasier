//! Carried from harness/F.1/app/src/paths.rs at commit 9517b3a, the lock of a session alone, as
//! the plan of round 5b's section 5 has it: the lock is
//! `Library/Caches/f6-harness-lock/session.lock` under the user's home folder; `COMMIT`, `DIRTY`,
//! `root`, `as_built`, `data`, `session`, `held_parts` and `lock_is_held` are cut, since F.6's
//! `session.rs` already does their work its own way.
//!
//! The lock that one session holds while it runs is one for every copy of the repository on this
//! machine, for this user, in a place outside every working copy: `Library/Caches/f6-harness-lock/
//! session.lock` under the user's home folder, as the system's record of users gives it. Every
//! start with a window takes it, first thing, before its session's folder is made, so that a
//! start refused while another session runs leaves no folder behind. (The folder
//! `Library/Caches/f6-harness/` beside it is WebKit's, which names its caches after the process.)

use std::fs::{File, OpenOptions};
use std::io;
use std::os::fd::AsRawFd;
use std::os::unix::ffi::OsStrExt as _;
use std::path::PathBuf;

/// The status a start ends with, at once, while another session holds the lock.
pub const LOCK_HELD_STATUS: i32 = 75;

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
    Ok(home()?.join("Library").join("Caches").join("f6-harness-lock"))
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
