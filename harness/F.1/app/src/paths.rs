//! Where the harness writes, and the lock of a session.
//!
//! A session's log holds traces of the owner's hand, which never go into git, so everything
//! is written under `data/harness/F.1/` of the tree the harness was built in, which git
//! ignores: a folder for each session, and beside them the lock that one session holds while
//! it runs (the brief, "One session at a time").

use std::fs::{File, OpenOptions};
use std::io;
use std::os::fd::AsRawFd;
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

/// The file whose lock a running session holds.
#[must_use]
pub fn lock_file() -> PathBuf {
    data().join("session.lock")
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
/// session has ever held it in this tree. The lock is taken for an instant and let go.
///
/// # Errors
///
/// Where the file is there and cannot be opened or locked for another reason.
pub fn lock_is_held() -> io::Result<bool> {
    let path = lock_file();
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
/// Where the folder or the file cannot be made or opened.
pub fn take_lock() -> io::Result<Option<File>> {
    std::fs::create_dir_all(data())?;
    let file = OpenOptions::new().read(true).write(true).create(true).truncate(false).open(lock_file())?;
    Ok(if try_lock(&file)? { Some(file) } else { None })
}
