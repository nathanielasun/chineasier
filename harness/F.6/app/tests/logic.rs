//! Carried from harness/F.1/app/tests/logic.rs at commit 9517b3a, trimmed to the files that F.6
//! carries (the plan of round 5b, section 5).
//!
//! The logic of the pad, tried with the system's calls replaced. Each module is taken in by its
//! path and the library is not used, so this executable links no call on the cursor: it can be
//! run on the machine the owner works on (`cargo test --locked --offline --test logic`).

#![allow(dead_code)]
