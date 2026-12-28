//! The line that the core's log gets where a capture is kept (file 02 section 6). It is
//! written to the process's standard error itself, which the test harness does not
//! capture, so this test points file descriptor 2 at a file for the length of a call. The
//! descriptor belongs to the whole process: this is a test program of its own, with this
//! one test, so that nothing else writes to it meanwhile. It runs before the program of
//! the other tests, by its name.

use std::fs::{self, File};
use std::os::fd::AsRawFd;
use std::path::Path;

use acceptance_02_2::{Rig, T0, traced, two_parts};

/// Standard error pointed at a file, and put back when this is dropped.
struct Redirected {
    saved: libc::c_int,
}

impl Redirected {
    fn to(file: &Path) -> Self {
        let file = File::create(file).expect("a file for standard error");
        // SAFETY: descriptor 2 is open in a test program, and `file` is open here. The
        // copies that these calls make are closed below, when this is dropped.
        let saved = unsafe { libc::dup(libc::STDERR_FILENO) };
        assert!(saved >= 0, "standard error is kept aside");
        // SAFETY: as above.
        let pointed = unsafe { libc::dup2(file.as_raw_fd(), libc::STDERR_FILENO) };
        assert!(pointed >= 0, "standard error is pointed at the file");
        Self { saved }
    }
}

impl Drop for Redirected {
    fn drop(&mut self) {
        // SAFETY: `saved` is the copy of the first standard error that `to` made, and is
        // closed once, here.
        unsafe {
            libc::dup2(self.saved, libc::STDERR_FILENO);
            libc::close(self.saved);
        }
    }
}

/// Records an attempt that names a capture, which the database is to refuse, and holds
/// standard error to have got one line that names the capture.
fn logs_one_line(rig: &mut Rig) {
    let path = "2026/12/answer 好.strokes.json";
    let _ = rig.put_capture(path);
    let log = rig.folder.join("stderr.txt");
    let refused = {
        let _redirected = Redirected::to(&log);
        rig.try_record(&traced(T0, path), &two_parts())
    };
    assert_eq!(
        refused.expect_err("the database refuses the write").code,
        "record.database"
    );
    let written = fs::read_to_string(&log).expect("what standard error got");
    assert!(written.ends_with('\n'), "a whole line: {written:?}");
    assert_eq!(written.lines().count(), 1, "one line: {written:?}");
    assert!(written.contains(path), "the capture is named: {written:?}");
}

#[test]
fn s003_the_capture_that_is_kept_is_named_in_one_line_on_standard_error() {
    // The write fails part of the way.
    let mut rig = Rig::new();
    rig.database()
        .execute_batch(
            "CREATE TRIGGER fail_one_part BEFORE INSERT ON attempt_part
             WHEN NEW.node_id = 'char:好'
             BEGIN SELECT RAISE(ABORT, 'the test fails this write'); END",
        )
        .expect("the failure is set up");
    logs_one_line(&mut rig);

    // The write cannot begin.
    let mut rig = Rig::new();
    let other = rig.database();
    other
        .execute_batch("BEGIN EXCLUSIVE")
        .expect("another writer holds the database");
    logs_one_line(&mut rig);
    other.execute_batch("ROLLBACK").expect("it lets go");
}
