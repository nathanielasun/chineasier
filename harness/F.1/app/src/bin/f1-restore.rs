//! `f1-restore`: attaches the cursor to the mouse and the trackpad again, shows it, and ends.
//! A step of the way out that the sheet gives the owner, built beforehand, to run from the
//! terminal when the pointer does not come back. It takes no arguments.

use harness::cursor::{self, Op, Permit};
use harness::run::{self, Run};

fn main() {
    if std::env::args().len() > 1 {
        eprintln!("f1-restore takes no arguments: it attaches and shows the cursor, and ends");
        std::process::exit(2);
    }
    // Never a rehearsal's: no start of a rehearsal runs it.
    run::set(Run::Real);
    cursor::grant(Permit::Restore);
    let attach = cursor::cursor(Op::Attach);
    let show = cursor::cursor(Op::Show);
    println!("f1-restore: attach {attach:?}; show {show:?}");
}
