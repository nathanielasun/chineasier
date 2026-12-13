//! The application's side of the watcher. Not built yet: no watcher is started, so write mode
//! is refused.

use std::fs::File;
use std::path::Path;

/// Asks in the terminal the questions that the watcher left after a kill. Not built yet.
pub fn ask_questions(_session: &Path, _log: &Path) {}

/// Starts the watcher. Not built yet: write mode stays refused.
pub fn start(_session: &Path, _log: &Path, _lock: &File) {}

/// Sends a beat at once, after the switch turned.
pub fn beat_now() {}

/// Tells the watcher that the application ends on purpose, with the switch off.
pub fn bye() {}

/// A planned kill of part 18. Not built yet.
pub fn kill_planned(_tag: &str) {}
