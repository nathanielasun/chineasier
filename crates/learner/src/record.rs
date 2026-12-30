//! An open profile's lasting record (file 02 sections 2.1 and 3.2): the attempt record that
//! `learner_record_attempt` takes and what it returns. The attempt record is file 00
//! section 6's, less what the method stamps.

use std::fs;
use std::io::{self, Write};
use std::path::{Path, PathBuf};

use contracts::{BoundaryError, CaptureKind, Context, PartSignals, Signals, Skill};
use rusqlite::Connection;
use serde::{Deserialize, Serialize};

use crate::error::{Result, record_database, refuse_record};
use crate::files::capture_file;
use crate::{lasting, migrations, open_database};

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
pub struct Learner {
    folder: PathBuf,
    connection: Connection,
    about: About,
}

impl Learner {
    /// Opens the `user.db` of one profile's folder, after migration.
    ///
    /// # Errors
    ///
    /// As [`crate::open_database`].
    pub fn open(profile_folder: &Path, about: About) -> Result<Self> {
        Ok(Self {
            folder: profile_folder.to_path_buf(),
            connection: open_database(profile_folder, migrations())?,
            about,
        })
    }

    /// Stores an attempt and its parts, in one transaction, and says how the skill stood.
    /// No attempt is interpreted yet, so it says nothing: `before`, `after` and
    /// `follow_up` are null and `proved` is false.
    ///
    /// # Errors
    ///
    /// `record.duplicate` where the attempt is in the record already,
    /// `record.capture_path` where its `capture_path` is not a plain path from `captures/`,
    /// `record.capture_missing` where no file is there, and `record.database` where the
    /// database cannot be written. Nothing is written where it is refused, and a capture
    /// that is on disk is left where it is. A `record.database` refusal of an attempt that
    /// names a capture is written on standard error with the capture's path.
    pub fn learner_record_attempt(
        &mut self,
        attempt: Attempt,
        parts: Vec<AttemptPart>,
    ) -> Result<Recorded> {
        let written = lasting::write(&mut self.connection, &self.about, |lasting| {
            if is_recorded(lasting.connection(), &attempt.attempt_id)
                .map_err(|error| record_database(&error))?
            {
                return Err(refuse_record(
                    "duplicate",
                    "This answer is in the record already.",
                ));
            }
            if let Some(path) = &attempt.capture_path {
                hold_capture(&self.folder, path)?;
            }
            insert_attempt(lasting, &attempt, &self.about.content_version)
                .and_then(|()| insert_parts(lasting, &attempt.attempt_id, &parts))
                .map_err(|error| record_database(&error))
        });
        // Around the whole write, so that a refusal at its start or at its commit is
        // logged as one inside it is.
        written.inspect_err(|error| log_kept_capture(error, attempt.capture_path.as_deref()))?;
        Ok(Recorded {
            before: None,
            after: None,
            proved: false,
            follow_up: None,
        })
    }
}

/// A capture already written is kept and logged where the database cannot be written
/// (file 02 section 6). The core's log is one line on standard error: the refusal's message
/// and the capture's path. The path is not put in the message, which may be shown to the
/// learner, and the web view never holds a file path (file 00 section 9).
fn log_kept_capture(error: &BoundaryError<()>, capture_path: Option<&str>) {
    let Some(path) = capture_path.filter(|_| error.code == "record.database") else {
        return;
    };
    // One line, whatever the texts hold. A log that cannot be written fails nothing.
    let line =
        format!("{} The capture it names is {path}.", error.message).replace(['\n', '\r'], " ");
    let _ = writeln!(io::stderr(), "{line}");
}

/// Holds that the capture which an attempt names is a file under the profile's `captures/`
/// (file 02 section 4.17, "Captures come first"). The path is written with `/` between
/// names, none of them empty, `.` or `..`, so it is neither absolute nor climbs out, and it
/// is spelled as the list of a profile's captures spells it.
fn hold_capture(profile_folder: &Path, path: &str) -> Result<()> {
    if path.split('/').any(|name| matches!(name, "" | "." | "..")) {
        return Err(refuse_record(
            "capture_path",
            "The capture of this answer is not named by a path from the captures folder.",
        ));
    }
    if !fs::symlink_metadata(capture_file(profile_folder, path)).is_ok_and(|found| found.is_file())
    {
        return Err(refuse_record(
            "capture_missing",
            "The capture of this answer is not on disk, so nothing was recorded.",
        ));
    }
    Ok(())
}

fn is_recorded(connection: &Connection, attempt_id: &str) -> rusqlite::Result<bool> {
    connection.query_row(
        "SELECT EXISTS (SELECT 1 FROM attempt WHERE attempt_id = ?1)",
        [attempt_id],
        |row| row.get(0),
    )
}

/// The text that a column of JSON holds.
fn json(value: &impl Serialize) -> rusqlite::Result<String> {
    serde_json::to_string(value)
        .map_err(|error| rusqlite::Error::ToSqlConversionFailure(Box::new(error)))
}

/// The text of a JSON column that may be absent, which is SQL's null and not JSON's.
fn optional_json(value: Option<&impl Serialize>) -> rusqlite::Result<Option<String>> {
    value.map(json).transpose()
}

fn insert_attempt(
    lasting: &mut lasting::Lasting<'_>,
    attempt: &Attempt,
    content_version: &str,
) -> rusqlite::Result<()> {
    lasting.insert(
        "attempt",
        &[
            ("attempt_id", &attempt.attempt_id),
            ("question_id", &attempt.question_id),
            ("try", &attempt.r#try),
            ("loop_id", &attempt.loop_id),
            ("context", &attempt.context.as_str()),
            ("started_at", &attempt.started_at),
            ("answered_at", &attempt.answered_at),
            ("node_id", &attempt.node_id),
            ("skill", &attempt.skill.as_str()),
            ("exercise", &attempt.exercise),
            ("guess_chance", &attempt.guess_chance),
            ("prompt", &json(&attempt.prompt)?),
            ("response", &optional_json(attempt.response.as_ref())?),
            (
                "capture_kind",
                &attempt.capture_kind.map(CaptureKind::as_str),
            ),
            ("capture_path", &attempt.capture_path),
            ("signals", &json(&attempt.signals)?),
            ("score", &attempt.score),
            ("correct", &attempt.correct),
            ("scorer", &attempt.scorer),
            ("scorer_version", &attempt.scorer_version),
            ("detail", &optional_json(attempt.detail.as_ref())?),
            ("content_version", &content_version),
            ("calibration_id", &attempt.calibration_id),
        ],
    )
}

/// Writes the parts of an attempt, each with its place in the list as its `ord`.
fn insert_parts(
    lasting: &mut lasting::Lasting<'_>,
    attempt_id: &str,
    parts: &[AttemptPart],
) -> rusqlite::Result<()> {
    for (ord, part) in (0_i64..).zip(parts) {
        lasting.insert(
            "attempt_part",
            &[
                ("attempt_id", &attempt_id),
                ("ord", &ord),
                ("node_id", &part.node_id),
                ("skill", &part.skill.as_str()),
                ("score", &part.score),
                ("correct", &part.correct),
                ("whole", &part.whole),
                ("signals", &optional_json(part.signals.as_ref())?),
            ],
        )?;
    }
    Ok(())
}
