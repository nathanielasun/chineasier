//! A profile's `user.db`: its migrations, its opening, its copy by SQLite's backup, and the
//! captures that its attempts name.

use std::collections::BTreeSet;
use std::fs;
use std::path::Path;
use std::time::Duration;

use contracts::BoundaryError;
use rusqlite::backup::Backup;
use rusqlite::{Connection, OpenFlags};
use rusqlite_migration::{M, Migrations};

use crate::error::{Result, database, refuse, storage};

/// The name of the database in a profile's folder (file 00 section 8).
pub(crate) const DATABASE: &str = "user.db";

/// The copy taken before a migration, beside the database until the migration has ended.
const BACKUP: &str = "user.db.backup";

/// The program's own migrations of `user.db`, in order.
#[must_use]
pub fn migrations() -> Vec<M<'static>> {
    vec![
        M::up(include_str!("../migrations/0001-lasting-record.sql")),
        M::up(include_str!("../migrations/0002-rows-never-change.sql")),
    ]
}

/// Opens the `user.db` of one profile's folder, after bringing it forward by `migrations`.
/// The program gives the list of [`migrations`]. A backup copy is taken before a migration,
/// and where one fails it is restored.
///
/// # Errors
///
/// `profile.damaged` where the database is missing or is not one that can be read,
/// `profile.newer` where its schema is newer than the list, `profile.migration` where a
/// migration fails, and `profile.storage` or `profile.database` where the backup cannot be
/// taken or restored.
pub fn open_database(profile_folder: &Path, migrations: Vec<M<'static>>) -> Result<Connection> {
    let (mut connection, version) = open_record(&profile_folder.join(DATABASE))?;
    let latest = i64::try_from(migrations.len()).unwrap_or(i64::MAX);
    if version > latest {
        return Err(refuse(
            "newer",
            "This profile was last used by a newer version of the program.",
        ));
    }
    if version == latest {
        return Ok(connection);
    }

    let backup = profile_folder.join(BACKUP);
    copy_database(&connection, &backup)?;
    if let Err(error) = Migrations::new(migrations).to_latest(&mut connection) {
        restore(&mut connection, &backup)?;
        fs::remove_file(&backup).map_err(|error| storage(&error))?;
        return Err(refuse(
            "migration",
            format!("The profile could not be brought up to date: {error}."),
        ));
    }
    // The migration has ended well, so a copy that cannot be removed is only left over.
    let _ = fs::remove_file(&backup);
    Ok(connection)
}

/// Makes a new `user.db` in a folder, with the program's own migrations applied.
pub(crate) fn create_database(profile_folder: &Path) -> Result<()> {
    let mut connection =
        Connection::open(profile_folder.join(DATABASE)).map_err(|error| database(&error))?;
    Migrations::new(migrations())
        .to_latest(&mut connection)
        .map_err(|error| refuse("migration", format!("No database could be made: {error}.")))
}

/// Opens the database of a profile's record, with its version number. It is refused as
/// damaged, under the one code, where it is missing or cannot be read (file 02 section 6).
pub(crate) fn open_record(path: &Path) -> Result<(Connection, i64)> {
    let connection = open_existing(path)?;
    let version = schema_version(&connection).map_err(|error| damaged(&error))?;
    // Every database that this program makes has had a migration. One with none, as an
    // emptied file has, would be brought forward to an empty record.
    if version < 1 {
        return Err(refuse("damaged", "The profile's database holds no record."));
    }
    Ok((connection, version))
}

/// Opens a database that is there, and makes none where it is missing.
pub(crate) fn open_existing(path: &Path) -> Result<Connection> {
    Connection::open_with_flags(
        path,
        OpenFlags::SQLITE_OPEN_READ_WRITE | OpenFlags::SQLITE_OPEN_NO_MUTEX,
    )
    .map_err(|error| damaged(&error))
}

fn damaged(error: &rusqlite::Error) -> BoundaryError<()> {
    refuse(
        "damaged",
        format!("The profile's database is missing or cannot be read: {error}."),
    )
}

/// The database's own version number, which counts the migrations applied.
pub(crate) fn schema_version(connection: &Connection) -> rusqlite::Result<i64> {
    connection.pragma_query_value(None, "user_version", |row| row.get(0))
}

/// Copies a database into a new file at `to`, with SQLite's backup mechanism.
pub(crate) fn copy_database(source: &Connection, to: &Path) -> Result<()> {
    match fs::remove_file(to) {
        Err(error) if error.kind() != std::io::ErrorKind::NotFound => {
            return Err(storage(&error));
        }
        _ => {}
    }
    let mut copy = Connection::open(to).map_err(|error| database(&error))?;
    run_backup(source, &mut copy)
}

fn restore(connection: &mut Connection, backup: &Path) -> Result<()> {
    let source = open_existing(backup)?;
    run_backup(&source, connection)
}

fn run_backup(from: &Connection, to: &mut Connection) -> Result<()> {
    Backup::new(from, to)
        .and_then(|backup| backup.run_to_completion(256, Duration::from_millis(5), None))
        .map_err(|error| database(&error))
}

/// The captures that the attempts of a database name, each as a path from `captures/`.
pub(crate) fn named_captures(connection: &Connection) -> rusqlite::Result<BTreeSet<String>> {
    let mut statement =
        connection.prepare("SELECT capture_path FROM attempt WHERE capture_path IS NOT NULL")?;
    let paths = statement.query_map([], |row| row.get(0))?;
    paths.collect()
}
