//! The harness of feasibility test 1, the trackpad: everything of the three executables but
//! their `main` functions. The brief of unit F.1 says what it measures, and
//! `harness/F.1/SESSION.md` how a session is written down. The program depends on none of it.

pub mod clock;
pub mod cursor;
pub mod paths;
pub mod selfcheck;
pub mod start;
