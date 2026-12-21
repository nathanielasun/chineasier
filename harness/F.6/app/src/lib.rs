//! The pad of the harness of unit F.6, carried from the harness of unit F.1 at commit `9517b3a`
//! (the plan of round 5b, section 5): everything of the executables but their `main`
//! functions and F.6's own files. Each file of `src/pad/` is declared here, at the library's
//! root, by its path, as F.1's `lib.rs` declares its modules at its root, so that every
//! `crate::clock`, `crate::mode` and the like in a carried file means what it meant in F.1, and
//! no line of them is rewritten. The program depends on none of it.

#[path = "pad/capture.rs"]
pub mod capture;
#[path = "pad/clock.rs"]
pub mod clock;
#[path = "pad/commands.rs"]
pub mod commands;
#[path = "pad/core.rs"]
pub mod core;
#[path = "pad/cursor.rs"]
pub mod cursor;
#[path = "pad/durations.rs"]
pub mod durations;
#[path = "pad/guard.rs"]
pub mod guard;
#[path = "pad/keys.rs"]
pub mod keys;
#[path = "pad/lock.rs"]
pub mod lock;
#[path = "pad/log.rs"]
pub mod log;
#[path = "pad/mode.rs"]
pub mod mode;
#[path = "pad/pen.rs"]
pub mod pen;
#[path = "pad/played.rs"]
pub mod played;
#[path = "pad/rules.rs"]
pub mod rules;
#[path = "pad/run.rs"]
pub mod run;
#[path = "pad/stream.rs"]
pub mod stream;
#[path = "pad/switch.rs"]
pub mod switch;
// New in round 5c, and not carried from F.1: the trackpad's tap (the plan of round 5c, section 5).
#[path = "pad/tap.rs"]
pub mod tap;
#[path = "pad/view.rs"]
pub mod view;
#[path = "pad/watcher.rs"]
pub mod watcher;
