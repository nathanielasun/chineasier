//! The harness of feasibility test 1, the trackpad: everything of the three executables but
//! their `main` functions. The brief of unit F.1 says what it measures, and
//! `harness/F.1/SESSION.md` how a session is written down. The program depends on none of it.

pub mod aside;
pub mod brush;
pub mod capture;
pub mod clock;
pub mod core;
pub mod corner;
pub mod cursor;
pub mod durations;
pub mod force;
pub mod guard;
pub mod keys;
pub mod log;
pub mod mode;
pub mod paths;
pub mod pen;
pub mod places;
pub mod reader;
pub mod rehearsal;
pub mod run;
pub mod selfcheck;
pub mod session;
pub mod start;
pub mod stream;
pub mod switch;
pub mod view;
pub mod watcher;
