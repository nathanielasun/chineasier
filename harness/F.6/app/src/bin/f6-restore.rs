//! Carried from harness/F.1/app/src/bin/f1-restore.rs at commit 9517b3a, as the plan of round 5b's
//! section 5 has it: `f6-restore`, naming the library `f6_harness`, and a run with the pad, which
//! F.6's `run.rs` calls `Run::Pad`. It works under `F6_CURSOR_TRAP=1`, since its permit covers only
//! the attach and the show, which give the pointer back (`cursor.rs`).
//!
//! `f6-restore`: attaches the cursor to the mouse and the trackpad again, shows it, and ends.
//! A step of the way out that the sheet gives the owner, built beforehand, to run from the
//! terminal when the pointer does not come back. It takes no arguments.

use f6_harness::cursor::{self, Op, Permit};
use f6_harness::run::{self, Run};

fn main() {
    if std::env::args().len() > 1 {
        eprintln!("f6-restore takes no arguments: it attaches and shows the cursor, and ends");
        std::process::exit(2);
    }
    run::set(Run::Pad);
    cursor::grant(Permit::Restore);
    let attach = cursor::cursor(Op::Attach);
    let show = cursor::cursor(Op::Show);
    println!("f6-restore: attach {attach:?}; show {show:?}");
}
