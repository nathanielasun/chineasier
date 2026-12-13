//! `f1-harness`, the application of the harness of feasibility test 1.
//!
//!     f1-harness --self-check                       what can be checked without a hand
//!     f1-harness --hold-the-pointer [--session NAME] [--parts 3,5,...]   the owner's session
//!     f1-harness --rehearse [--session NAME] [--parts 3,5,...]   the session played without a hand
//!     f1-harness --plan <flags>                     prints what that start would be, and ends
//!
//! `--parts` sits the parts named alone, after the trial, in the session's order (W2 of the
//! build's fifth round); part 18 is refused there.
//!
//! `--plan` reads the flags through the same function as a real start and prints one word,
//! `self-check`, `session`, `rehearsal` or `refused`, making no window, no lock, no watcher and
//! no call.

use harness::run::{self, Run};
use harness::start::{self, Start};

/// The status of a start that is refused.
const REFUSED_STATUS: i32 = 2;

fn main() {
    let arguments: Vec<String> = std::env::args().skip(1).collect();
    let plan = start::read(&arguments);
    if plan.plan_only {
        println!("{}", plan.start.word());
        std::process::exit(if matches!(plan.start, Start::Refused { .. }) { REFUSED_STATUS } else { 0 });
    }
    if let Start::Refused { reason } = &plan.start {
        eprintln!("f1-harness: refused: {reason}");
        std::process::exit(REFUSED_STATUS);
    }
    // What the process is, set once before anything else and never changed (`run.rs`): every
    // guarded place reads it.
    run::set(if matches!(plan.start, Start::Rehearsal { .. }) { Run::Rehearsal } else { Run::Real });
    let context = tauri::generate_context!();
    match plan.start {
        Start::SelfCheck => harness::selfcheck::run(context),
        Start::Session { name, parts } => harness::session::run(&name, parts, context),
        Start::Rehearsal { name, parts } => harness::rehearsal::run(&name, parts, context),
        Start::Refused { .. } => std::process::exit(REFUSED_STATUS),
    }
}
