//! A session's folder and its log, in the form of harness/F.6/SESSION.md.
//!
//! A session is a folder under `data/harness/F.6/` at the top of the repository, which git
//! ignores, or for a scripted run started with `--into DIR` under `DIR`, so that a test writes
//! nothing under `data/`. It is named by the moment it began in UTC, with `-scripted` after it
//! for an agent's run, and holds one file, `session.log`. The application writes into its first
//! line the commit it was built on, whether the run is scripted and the round it is of, as it
//! starts, and appends what the page sends.

use std::fs::{File, OpenOptions};
use std::io::{self, Write};
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

/// The commit the application was built on, from `build.rs`.
pub const COMMIT: &str = env!("F6_COMMIT");
/// Whether the tree held no change that was not committed when it was built.
pub const TREE_CLEAN: &str = env!("F6_TREE_CLEAN");

/// The top of the repository, from where this package stands in it.
pub fn repository() -> PathBuf {
    let here = Path::new(env!("CARGO_MANIFEST_DIR"));
    let top = here.join("../../..");
    top.canonicalize().unwrap_or(top)
}

pub struct Session {
    /// The session's folder, from the top of the repository, or its full path where it is under
    /// a folder given with `--into`.
    pub name: String,
    /// The session's folder, its full path, which the harness prints as its last line.
    pub folder: PathBuf,
    file: File,
}

impl Session {
    /// Makes the session's folder, under `into` where it is given, and writes the first line of
    /// its log: the session's `round` is `5a`, `5b`, `5c`, `5d`, `all` (a scripted run's alone)
    /// or `sleep`.
    pub fn start(round: &str, scripted: bool, into: Option<&Path>) -> io::Result<Self> {
        let parent = match into {
            Some(folder) => std::path::absolute(folder)?,
            None => repository().join("data").join("harness").join("F.6"),
        };
        std::fs::create_dir_all(&parent)?;
        let stamp = utc_stamp(SystemTime::now());
        let mut name = if scripted {
            format!("{stamp}-scripted")
        } else {
            stamp.clone()
        };
        let mut again = 1;
        while parent.join(&name).exists() {
            again += 1;
            name = format!("{stamp}-{again}{}", if scripted { "-scripted" } else { "" });
        }
        let folder = parent.join(&name);
        std::fs::create_dir(&folder)?;
        let mut file = OpenOptions::new()
            .create_new(true)
            .append(true)
            .open(folder.join("session.log"))?;
        writeln!(file, "{}", first_line(round, scripted))?;
        // A line of a keyword that the form does not list, which the reckoning leaves out:
        // whether the build's tree was clean, for whoever reads the log.
        writeln!(file, "build tree_clean={TREE_CLEAN}")?;
        file.flush()?;
        Ok(Self {
            name: match into {
                Some(_) => folder.display().to_string(),
                None => format!("data/harness/F.6/{name}"),
            },
            folder,
            file,
        })
    }

    /// Appends lines that the page sends. A line holds no line break.
    pub fn append(&mut self, lines: &[String]) -> io::Result<()> {
        let mut text = String::new();
        for line in lines {
            text.push_str(&line.replace(['\n', '\r'], " "));
            text.push('\n');
        }
        self.file.write_all(text.as_bytes())?;
        self.file.flush()
    }
}

/// The first line of a session's log (harness/F.6/SESSION.md): `session commit=<commit>
/// scripted=<0|1> round=<round>`.
fn first_line(round: &str, scripted: bool) -> String {
    format!(
        "session commit={COMMIT} scripted={} round={round}",
        u8::from(scripted)
    )
}

/// The moment as `2026-12-13T09-41-07Z`: UTC, with no colon, so that it can name a folder.
fn utc_stamp(now: SystemTime) -> String {
    let seconds = now.duration_since(UNIX_EPOCH).map_or(0, |d| d.as_secs());
    let days = i64::try_from(seconds / 86_400).unwrap_or(0);
    let rest = seconds % 86_400;
    // Days to a civil date, by Howard Hinnant's algorithm.
    let z = days + 719_468;
    let era = z.div_euclid(146_097);
    let doe = z.rem_euclid(146_097);
    let yoe = (doe - doe / 1_460 + doe / 36_524 - doe / 146_096) / 365;
    let doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    let mp = (5 * doy + 2) / 153;
    let day = doy - (153 * mp + 2) / 5 + 1;
    let month = if mp < 10 { mp + 3 } else { mp - 9 };
    let year = yoe + era * 400 + i64::from(month <= 2);
    format!(
        "{year:04}-{month:02}-{day:02}T{:02}-{:02}-{:02}Z",
        rest / 3_600,
        rest / 60 % 60,
        rest % 60
    )
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;

    #[test]
    fn the_stamp_is_the_utc_date_and_time() {
        let moment = UNIX_EPOCH + Duration::from_secs(1_797_160_867);
        assert_eq!(utc_stamp(moment), "2026-12-13T11-21-07Z");
        assert_eq!(utc_stamp(UNIX_EPOCH), "1970-01-01T00-00-00Z");
    }

    #[test]
    fn the_first_line_names_the_round() {
        assert_eq!(
            first_line("all", true),
            format!("session commit={COMMIT} scripted=1 round=all")
        );
        assert_eq!(
            first_line("5b", false),
            format!("session commit={COMMIT} scripted=0 round=5b")
        );
    }
}
