//! An open profile's lasting record (file 02 sections 2.1 and 3.2): the attempt record that
//! `learner_record_attempt` takes and what it returns. The attempt record is file 00
//! section 6's, less what the method stamps.

use std::path::Path;

use contracts::{BoundaryError, CaptureKind, Context, PartSignals, Signals, Skill};
use serde::{Deserialize, Serialize};

use crate::error::Result;

/// What the record cannot know by itself.
pub struct About {
    /// The content build in use, stamped on each attempt and on each session.
    pub content_version: String,
    /// The app's version, kept on each session.
    pub app_version: String,
    /// The time now, in UTC milliseconds since 1970 (file 00 section 11).
    pub clock: Box<dyn Fn() -> i64 + Send>,
}

/// One try at one question, as file 00 section 6 has it, without `session_id` and
/// `content_version`, which the method stamps (file 02 section 3.2), and without `seq`.
/// Times are UTC milliseconds since 1970.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Attempt {
    pub attempt_id: String,
    pub question_id: String,
    pub r#try: u32,
    pub loop_id: Option<String>,
    pub context: Context,
    pub started_at: i64,
    pub answered_at: i64,
    pub node_id: String,
    pub skill: Skill,
    pub exercise: String,
    pub guess_chance: f64,
    pub prompt: serde_json::Value,
    pub response: Option<serde_json::Value>,
    pub capture_kind: Option<CaptureKind>,
    /// Relative to the profile's `captures/` folder.
    pub capture_path: Option<String>,
    pub signals: Signals,
    pub score: Option<f64>,
    pub correct: Option<bool>,
    pub scorer: Option<String>,
    pub scorer_version: Option<String>,
    pub detail: Option<serde_json::Value>,
    pub calibration_id: Option<String>,
}

/// A part of an attempt (file 00 section 6, "Attempt parts"), without `attempt_id`: its
/// `ord` is its place in the list that it is given in.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct AttemptPart {
    pub node_id: String,
    pub skill: Skill,
    pub score: Option<f64>,
    pub correct: Option<bool>,
    pub whole: bool,
    pub signals: Option<PartSignals>,
}

/// A follow-up (file 02 section 4.13). The unit that builds follow-ups gives it its fields.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct FollowUp {}

/// What `learner_record_attempt` returns (file 02 section 3.5).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct Recorded {
    pub before: Option<f64>,
    pub after: Option<f64>,
    pub proved: bool,
    pub follow_up: Option<FollowUp>,
}

/// One profile's record, open.
pub struct Learner {}

impl Learner {
    /// Opens the `user.db` of one profile's folder, after migration.
    ///
    /// # Errors
    ///
    /// As [`crate::open_database`].
    pub fn open(profile_folder: &Path, about: About) -> Result<Self> {
        let _ = (profile_folder, about);
        Ok(Self {})
    }

    /// Stores an attempt and its parts, in one transaction, and says how the skill stood.
    ///
    /// # Errors
    ///
    /// `record.duplicate` where the attempt is in the record already,
    /// `record.capture_missing` where its capture is not a file under the profile's
    /// `captures/`, and `record.database` where the database cannot be written.
    pub fn learner_record_attempt(
        &mut self,
        attempt: Attempt,
        parts: Vec<AttemptPart>,
    ) -> Result<Recorded> {
        let _ = (attempt, parts);
        Err(BoundaryError {
            code: "record.unbuilt".to_owned(),
            message: "The record is not built yet.".to_owned(),
            detail: (),
        })
    }
}
