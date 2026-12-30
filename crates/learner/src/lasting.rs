//! The one way in for a row of a lasting table (file 02 section 2.1): the number `seq`
//! that the row takes and the session that it falls in, both given by the insert itself, in
//! the transaction that writes it.
//!
//! Which rows are the learner's, and so start a session or keep one going, is said once, in
//! [`LEARNER_ROWS`]. An insert judges its own row by it, and the last learner row of the
//! record is found by it.

use rusqlite::{
    Connection, OptionalExtension, ToSql, Transaction, TransactionBehavior, ffi, params_from_iter,
};
use uuid::Uuid;

use crate::About;
use crate::error::{Result, record_database};
use crate::settings::SESSION_GAP_MS;

/// The learner rows of one table.
struct LearnerRows {
    table: &'static str,
    /// The column that holds the time of a row.
    time: &'static str,
    /// Which rows of the table are the learner's, as SQL over their columns. It reads no
    /// column but `kind`.
    condition: &'static str,
    /// Whether a row names its session, in `session_id`.
    names_session: bool,
}

/// Which rows are the learner's (file 02 section 2.1, "A learner row"): the rows of these
/// tables that meet the condition, and no others. A `loop_ended` and a `params_adopted` are
/// events that the program writes by itself.
const LEARNER_ROWS: [LearnerRows; 3] = [
    LearnerRows {
        table: "attempt",
        time: "answered_at",
        condition: "TRUE",
        names_session: true,
    },
    LearnerRows {
        table: "loop",
        time: "started_at",
        condition: "TRUE",
        names_session: true,
    },
    LearnerRows {
        table: "event",
        time: "at",
        condition: "kind NOT IN ('loop_ended', 'params_adopted')",
        names_session: false,
    },
];

/// The transaction that lasting rows are being written in.
pub(crate) struct Lasting<'write> {
    transaction: Transaction<'write>,
    about: &'write About,
    /// The session of the learner's rows of this write, from the first of them on.
    session_id: Option<String>,
    /// The highest number in the record, counting those of the rows inserted here.
    highest: i64,
}

impl Lasting<'_> {
    /// For reading what the record holds. A row is put in by [`Lasting::insert`] alone.
    pub(crate) fn connection(&self) -> &Connection {
        &self.transaction
    }

    /// Puts one row into a lasting table. `columns` are the row's own: its number `seq`,
    /// and for an attempt or a loop its `session_id`, are added here. Where the row is the
    /// first learner row of a session, the session's row goes in with it. A row that is not
    /// inserted takes no number and starts no session. Nothing is inserted once the write's
    /// transaction has ended, and no caller names a `seq` or a `session_id` of its own.
    pub(crate) fn insert(
        &mut self,
        table: &'static str,
        columns: &[(&'static str, &dyn ToSql)],
    ) -> rusqlite::Result<()> {
        self.still_inside()?;
        // SQLite takes the first of two columns of one name, whatever its case, and says
        // nothing, so a caller's own would win over the one added here.
        if let Some((name, _)) = columns.iter().find(|(name, _)| {
            name.eq_ignore_ascii_case("seq") || name.eq_ignore_ascii_case("session_id")
        }) {
            return Err(rusqlite::Error::InvalidColumnName((*name).to_owned()));
        }
        let learners = self.learner_rows(table, columns)?;
        let mut highest = self.highest;
        let row = self.transaction.savepoint()?;
        let mut session_id = self.session_id.clone();
        if learners.is_some() && session_id.is_none() {
            session_id = Some(session(&row, self.about, &mut highest)?);
        }
        highest += 1;
        let mut all = columns.to_vec();
        all.push(("seq", &highest));
        if learners.is_some_and(|learners| learners.names_session) {
            all.push(("session_id", &session_id));
        }
        insert_row(&row, table, &all)?;
        row.commit()?;
        self.highest = highest;
        self.session_id = session_id;
        Ok(())
    }

    /// Refuses where the write's transaction has ended: SQLite rolls the whole of it back
    /// after some errors, and what were written then would be kept by itself.
    fn still_inside(&self) -> rusqlite::Result<()> {
        if self.transaction.is_autocommit() {
            return Err(rusqlite::Error::SqliteFailure(
                ffi::Error::new(ffi::SQLITE_ABORT),
                Some("the write's transaction has ended".to_owned()),
            ));
        }
        Ok(())
    }

    /// The entry of [`LEARNER_ROWS`] that a row is the learner's by, or nothing where it is
    /// not a learner's row.
    fn learner_rows(
        &self,
        table: &'static str,
        columns: &[(&'static str, &dyn ToSql)],
    ) -> rusqlite::Result<Option<&'static LearnerRows>> {
        let Some(learners) = LEARNER_ROWS.iter().find(|rows| rows.table == table) else {
            return Ok(None);
        };
        let kind = columns.iter().find(|(name, _)| *name == "kind");
        let meets: bool = self.transaction.query_row(
            &format!("SELECT {} FROM (SELECT ?1 AS kind)", learners.condition),
            [kind.map(|(_, value)| *value)],
            |row| row.get(0),
        )?;
        Ok(meets.then_some(learners))
    }
}

/// Writes lasting rows in one transaction: all that `rows` inserts is in the record, with
/// its numbers, or none of it is and no number is used. Where `rows` inserts nothing,
/// nothing is written.
///
/// # Errors
///
/// What `rows` refuses, and `record.database` where the database cannot be written.
pub(crate) fn write<T>(
    connection: &mut Connection,
    about: &About,
    rows: impl FnOnce(&mut Lasting<'_>) -> Result<T>,
) -> Result<T> {
    // Immediate, so that no other writer can take a number between reading the highest and
    // writing the row.
    let transaction = connection
        .transaction_with_behavior(TransactionBehavior::Immediate)
        .map_err(|error| record_database(&error))?;
    let highest = highest_seq(&transaction).map_err(|error| record_database(&error))?;
    let mut lasting = Lasting {
        transaction,
        about,
        session_id: None,
        highest,
    };
    let written = rows(&mut lasting)?;
    // A write that SQLite has ended is not committed, even where `rows` went on.
    lasting
        .still_inside()
        .map_err(|error| record_database(&error))?;
    lasting
        .transaction
        .commit()
        .map_err(|error| record_database(&error))?;
    Ok(written)
}

fn insert_row(
    connection: &Connection,
    table: &'static str,
    columns: &[(&'static str, &dyn ToSql)],
) -> rusqlite::Result<()> {
    let names: Vec<String> = columns
        .iter()
        .map(|(name, _)| format!("\"{name}\""))
        .collect();
    let places = vec!["?"; columns.len()];
    connection.execute(
        &format!(
            "INSERT INTO \"{table}\" ({}) VALUES ({})",
            names.join(", "),
            places.join(", ")
        ),
        params_from_iter(columns.iter().map(|(_, value)| value)),
    )?;
    Ok(())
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

/// The time that the last learner row of the record carries.
fn last_learner_row(connection: &Connection) -> rusqlite::Result<Option<i64>> {
    let latest_of_each = LEARNER_ROWS.map(|rows| {
        let LearnerRows {
            table,
            time,
            condition,
            ..
        } = rows;
        format!(
            "SELECT * FROM (
                 SELECT \"{time}\" AS at, seq FROM \"{table}\"
                 WHERE {condition} ORDER BY seq DESC LIMIT 1
             )"
        )
    });
    connection
        .query_row(
            &format!(
                "SELECT at FROM ({}) ORDER BY seq DESC LIMIT 1",
                latest_of_each.join(" UNION ALL ")
            ),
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
fn session(connection: &Connection, about: &About, highest: &mut i64) -> rusqlite::Result<String> {
    let now = (about.clock)();
    let latest = connection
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
        && last_learner_row(connection)?.is_none_or(|at| now.saturating_sub(at) <= SESSION_GAP_MS)
    {
        return Ok(session_id);
    }
    let session_id = Uuid::now_v7().to_string();
    *highest += 1;
    insert_row(
        connection,
        "session",
        &[
            ("session_id", &session_id),
            ("started_at", &now),
            ("content_version", &about.content_version),
            ("app_version", &about.app_version),
            ("seq", &*highest),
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
        fn event(&mut self, at: i64, kind: &str) -> (i64, Option<String>) {
            self.clock.store(at, Ordering::SeqCst);
            write(&mut self.connection, &self.about, |lasting| {
                let id = Uuid::now_v7().to_string();
                lasting
                    .insert("event", &[("event_id", &id), ("at", &at), ("kind", &kind)])
                    .map_err(|error| record_database(&error))?;
                Ok((lasting.highest, lasting.session_id.clone()))
            })
            .expect("the event is written")
        }

        fn count(&self, table: &str) -> i64 {
            self.connection
                .query_row(&format!("SELECT COUNT(*) FROM {table}"), [], |row| {
                    row.get(0)
                })
                .expect("the rows are counted")
        }
    }

    #[test]
    fn a_row_of_the_programs_own_takes_a_number_and_starts_no_session() {
        let mut record = record();
        assert_eq!(record.event(0, "params_adopted"), (1, None));
        // The learner's first row is the first to start a session.
        let (seq, session) = record.event(1, "looked");
        assert_eq!(seq, 3);
        assert!(session.is_some());
    }

    #[test]
    fn only_a_learners_event_keeps_a_session_going() {
        let mut record = record();
        let (_, first) = record.event(0, "looked");
        let (_, going_on) = record.event(SESSION_GAP_MS, "flagged");
        assert_eq!(going_on, first);
        let _ = record.event(SESSION_GAP_MS + 2, "loop_ended");
        let _ = record.event(SESSION_GAP_MS + 3, "params_adopted");
        let (_, later) = record.event(2 * SESSION_GAP_MS + 1, "looked");
        assert_ne!(later, first);
    }

    #[test]
    fn a_write_that_inserts_nothing_leaves_no_session_and_no_gap() {
        let mut record = record();
        write(&mut record.connection, &record.about, |_| Ok(())).expect("nothing is refused");
        assert_eq!(
            record.count("session"),
            0,
            "a session with no row of the learner's"
        );
        // The session and then the row.
        assert_eq!(record.event(1, "looked").0, 2);
    }

    #[test]
    fn a_row_that_is_not_inserted_leaves_no_session_and_no_gap() {
        let mut record = record();
        write(&mut record.connection, &record.about, |lasting| {
            // The row has no time, so the database refuses it, and the caller goes on.
            let refused = lasting.insert("event", &[("event_id", &"one"), ("kind", &"looked")]);
            assert!(refused.is_err());
            Ok(())
        })
        .expect("the write ends");
        assert_eq!(record.count("session"), 0);
        assert_eq!(record.event(1, "looked").0, 2);
    }

    #[test]
    fn the_learners_rows_of_one_write_share_a_session() {
        let mut record = record();
        write(&mut record.connection, &record.about, |lasting| {
            for id in ["one", "two"] {
                lasting
                    .insert(
                        "event",
                        &[("event_id", &id), ("at", &0), ("kind", &"looked")],
                    )
                    .map_err(|error| record_database(&error))?;
            }
            Ok(())
        })
        .expect("the events are written");
        assert_eq!(record.count("session"), 1);
        assert_eq!(record.count("event"), 2);
    }

    #[test]
    fn an_insert_after_the_transaction_has_ended_writes_nothing() {
        let mut record = record();
        let mut refused = false;
        let written = write(&mut record.connection, &record.about, |lasting| {
            // As SQLite does by itself after some errors, a full disk among them.
            lasting
                .connection()
                .execute_batch("ROLLBACK")
                .expect("the transaction ends");
            refused = lasting
                .insert(
                    "event",
                    &[("event_id", &"one"), ("at", &0), ("kind", &"looked")],
                )
                .is_err();
            Ok(())
        });
        assert_eq!(
            record.count("event"),
            0,
            "a row written outside the transaction"
        );
        assert_eq!(record.count("session"), 0);
        assert!(refused, "the insert is refused");
        assert_eq!(written.expect_err("the write").code, "record.database");
    }

    #[test]
    fn a_caller_cannot_name_a_rows_number_or_session() {
        let mut record = record();
        let mut refused = Vec::new();
        write(&mut record.connection, &record.about, |lasting| {
            let event = lasting.insert(
                "event",
                &[
                    ("event_id", &"one"),
                    ("at", &0),
                    ("kind", &"looked"),
                    ("SEQ", &99),
                ],
            );
            let row = lasting.insert(
                "loop",
                &[
                    ("loop_id", &"two"),
                    ("kind", &"block"),
                    ("started_at", &0),
                    ("asked_by", &"learner"),
                    ("loop", &"{}"),
                    ("session_id", &"mine"),
                ],
            );
            refused = vec![event.is_err(), row.is_err()];
            Ok(())
        })
        .expect("the write ends");
        assert_eq!(refused, [true, true]);
        assert_eq!(record.count("event") + record.count("loop"), 0);
        assert_eq!(record.count("session"), 0);
    }

    #[test]
    fn a_clock_gone_backwards_starts_no_session() {
        let mut record = record();
        let (_, first) = record.event(10 * SESSION_GAP_MS, "looked");
        let (_, after) = record.event(0, "looked");
        assert_eq!(after, first);
    }
}
