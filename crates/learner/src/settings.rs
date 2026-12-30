//! The settings of file 02 section 4.19 that the code so far needs, with their starting
//! values. Each is written here and nowhere else.

/// `session_gap` (file 02 section 2.1): a break longer than this starts a new session.
/// In milliseconds.
pub(crate) const SESSION_GAP_MS: i64 = 30 * 60 * 1000;
