//! The one way in for a row of a lasting table (file 02 section 2.1): the number `seq`
//! that the row takes and the session that it falls in, both worked out in the transaction
//! that writes it.
//!
//! A row is a learner's row or one that the program writes by itself. The caller says which
//! it writes, and the last learner row already in the record is found from the tables: the
//! attempts, the loops, and the events of every kind but the program's own.

use rusqlite::{Connection, OptionalExtension, TransactionBehavior, params};
use uuid::Uuid;

use crate::About;
use crate::error::{Result, record_database};
use crate::settings::SESSION_GAP_MS;

/// The transaction that lasting rows are being written in.
pub(crate) struct Lasting<'transaction> {
    /// Where the rows are written. It is in a transaction.
    pub(crate) connection: &'transaction Connection,
    /// The session that the rows fall in, for a learner's row. A row that the program
    /// writes by itself has none.
    pub(crate) session_id: Option<String>,
    /// The highest number in the record, counting those taken in this transaction.
    highest: i64,
}

impl Lasting<'_> {
    /// Takes the next number, for one row.
    pub(crate) fn seq(&mut self) -> i64 {
        self.highest += 1;
        self.highest
    }
}

/// Writes lasting rows in one transaction: all that `rows` writes is in the record, with
/// its numbers, or none of it is and no number is used. Where the rows are a learner's and
/// they start a session, the session's row is written first, in the same transaction.
///
/// # Errors
///
/// What `rows` refuses, and `record.database` where the database cannot be written.
pub(crate) fn write<T>(
    connection: &mut Connection,
    about: &About,
    learner_row: bool,
    rows: impl FnOnce(&mut Lasting<'_>) -> Result<T>,
) -> Result<T> {
    // Immediate, so that no other writer can take a number between reading the highest and
    // writing the row.
    let transaction = connection
        .transaction_with_behavior(TransactionBehavior::Immediate)
        .map_err(|error| record_database(&error))?;
    let mut lasting = Lasting {
        connection: &transaction,
        session_id: None,
        highest: highest_seq(&transaction).map_err(|error| record_database(&error))?,
    };
    if learner_row {
        lasting.session_id =
            Some(session(&mut lasting, about).map_err(|error| record_database(&error))?);
    }
    let written = rows(&mut lasting)?;
    transaction
        .commit()
        .map_err(|error| record_database(&error))?;
    Ok(written)
}

/// The highest number `seq` of the record, which is 0 for an empty one.
fn highest_seq(connection: &Connection) -> rusqlite::Result<i64> {
    connection.query_row(
        "SELECT COALESCE(MAX(seq), 0) FROM (
             SELECT MAX(seq) AS seq FROM session
             UNION ALL SELECT MAX(seq) FROM loop
             UNION ALL SELECT MAX(seq) FROM attempt
             UNION ALL SELECT MAX(seq) FROM attempt_part
             UNION ALL SELECT MAX(seq) FROM rescore
             UNION ALL SELECT MAX(seq) FROM rescore_part
             UNION ALL SELECT MAX(seq) FROM calibration
             UNION ALL SELECT MAX(seq) FROM event
             UNION ALL SELECT MAX(seq) FROM params
         )",
        [],
        |row| row.get(0),
    )
}

/// The time that the last learner row of the record carries. A `loop_ended` and a
/// `params_adopted` are events that the program writes by itself.
fn last_learner_row(connection: &Connection) -> rusqlite::Result<Option<i64>> {
    connection
        .query_row(
            "SELECT at FROM (
                 SELECT * FROM (
                     SELECT answered_at AS at, seq FROM attempt ORDER BY seq DESC LIMIT 1
                 )
                 UNION ALL SELECT * FROM (
                     SELECT started_at, seq FROM loop ORDER BY seq DESC LIMIT 1
                 )
                 UNION ALL SELECT * FROM (
                     SELECT at, seq FROM event
                     WHERE kind NOT IN ('loop_ended', 'params_adopted')
                     ORDER BY seq DESC LIMIT 1
                 )
             ) ORDER BY seq DESC LIMIT 1",
            [],
            |row| row.get(0),
        )
        .optional()
}

/// The session that a learner's row written now falls in. It is the latest one, unless
/// there is none, the content or the app's version has changed since it started, or the
/// break since the last learner row is longer than the gap. A new session's row is written
/// here. A clock that has gone backwards makes the break less than nothing, which is no
/// longer than the gap.
fn session(lasting: &mut Lasting<'_>, about: &About) -> rusqlite::Result<String> {
    let now = (about.clock)();
    let latest = lasting
        .connection
        .query_row(
            "SELECT session_id, content_version, app_version FROM session
             ORDER BY seq DESC LIMIT 1",
            [],
            |row| {
                Ok((
                    row.get::<_, String>(0)?,
                    row.get::<_, String>(1)?,
                    row.get::<_, String>(2)?,
                ))
            },
        )
        .optional()?;
    if let Some((session_id, content_version, app_version)) = latest
        && content_version == about.content_version
        && app_version == about.app_version
        && last_learner_row(lasting.connection)?
            .is_none_or(|at| now.saturating_sub(at) <= SESSION_GAP_MS)
    {
        return Ok(session_id);
    }
    let session_id = Uuid::now_v7().to_string();
    let seq = lasting.seq();
    lasting.connection.execute(
        "INSERT INTO session (session_id, started_at, content_version, app_version, seq)
         VALUES (?1, ?2, ?3, ?4, ?5)",
        params![
            session_id,
            now,
            about.content_version,
            about.app_version,
            seq
        ],
    )?;
    Ok(session_id)
}

#[cfg(test)]
mod tests {
    use std::sync::Arc;
    use std::sync::atomic::{AtomicI64, Ordering};

    use rusqlite_migration::Migrations;

    use super::*;

    struct Record {
        connection: Connection,
        about: About,
        clock: Arc<AtomicI64>,
    }

    fn record() -> Record {
        let mut connection = Connection::open_in_memory().expect("a database");
        Migrations::new(crate::migrations())
            .to_latest(&mut connection)
            .expect("the migrations apply");
        let clock = Arc::new(AtomicI64::new(0));
        let read = Arc::clone(&clock);
        Record {
            connection,
            about: About {
                content_version: "content".to_owned(),
                app_version: "app".to_owned(),
                clock: Box::new(move || read.load(Ordering::SeqCst)),
            },
            clock,
        }
    }

    impl Record {
        /// Writes an event of one kind at a time, and returns its number and session.
        fn event(&mut self, at: i64, kind: &str, learner_row: bool) -> (i64, Option<String>) {
            self.clock.store(at, Ordering::SeqCst);
            write(&mut self.connection, &self.about, learner_row, |lasting| {
                let seq = lasting.seq();
                lasting
                    .connection
                    .execute(
                        "INSERT INTO event (event_id, at, kind, seq) VALUES (?1, ?2, ?3, ?4)",
                        params![Uuid::now_v7().to_string(), at, kind, seq],
                    )
                    .map_err(|error| record_database(&error))?;
                Ok((seq, lasting.session_id.clone()))
            })
            .expect("the event is written")
        }
    }

    #[test]
    fn a_row_of_the_programs_own_takes_a_number_and_starts_no_session() {
        let mut record = record();
        assert_eq!(record.event(0, "params_adopted", false), (1, None));
        // The learner's first row is the first to start a session.
        let (seq, session) = record.event(1, "looked", true);
        assert_eq!(seq, 3);
        assert!(session.is_some());
    }

    #[test]
    fn only_a_learners_event_keeps_a_session_going() {
        let mut record = record();
        let (_, first) = record.event(0, "looked", true);
        let (_, going_on) = record.event(SESSION_GAP_MS, "flagged", true);
        assert_eq!(going_on, first);
        let _ = record.event(SESSION_GAP_MS + 2, "loop_ended", false);
        let _ = record.event(SESSION_GAP_MS + 3, "params_adopted", false);
        let (_, later) = record.event(2 * SESSION_GAP_MS + 1, "looked", true);
        assert_ne!(later, first);
    }

    #[test]
    fn a_write_that_inserts_nothing_leaves_no_session_and_no_gap() {
        let mut record = record();
        write(&mut record.connection, &record.about, true, |lasting| {
            // A number is asked for, and no row is inserted.
            let _ = lasting.seq();
            Ok(())
        })
        .expect("nothing is refused");
        let rows: i64 = record
            .connection
            .query_row("SELECT COUNT(*) FROM session", [], |row| row.get(0))
            .expect("the sessions are counted");
        assert_eq!(rows, 0, "a session with no row of the learner's");
        // The session and then the row.
        assert_eq!(record.event(1, "looked", true).0, 2);
    }

    #[test]
    fn a_clock_gone_backwards_starts_no_session() {
        let mut record = record();
        let (_, first) = record.event(10 * SESSION_GAP_MS, "looked", true);
        let (_, after) = record.event(0, "looked", true);
        assert_eq!(after, first);
    }
}
