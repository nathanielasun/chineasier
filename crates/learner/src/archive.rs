//! The one file that an export is (file 02 section 4.17), a container of the program's own.
//!
//! Its layout, in order:
//!
//! 1. A first line that names the format and its number: `chineasier-profile 1` and a line
//!    feed.
//! 2. Each file, as the length of its name (4 bytes, the highest first), the name (UTF-8,
//!    relative to the profile's folder, with `/` between folders), the length of its
//!    content (8 bytes, the highest first) and the content as it is. The database stands
//!    first, then the captures, then `profile.json`.
//! 3. A name length of 0, which ends the file. Nothing follows it.
//!
//! The end mark tells a file that was cut short from a whole one. There is no checksum.

use std::collections::BTreeSet;
use std::fs::File;
use std::io::{self, BufRead, BufReader, Read, Seek, SeekFrom, Write};
use std::path::Path;

use contracts::BoundaryError;

use crate::database::DATABASE;
use crate::error::{Result, refuse, storage};
use crate::files::{CAPTURES, IDENTITY};

const FORMAT: &str = "chineasier-profile ";
const NUMBER: &str = "1";
/// A name is a path inside one profile's folder, and none is nearly as long as this.
const LONGEST_NAME: u32 = 4096;

/// Where one file lies in a container.
pub(crate) struct Entry {
    pub name: String,
    pub start: u64,
    pub length: u64,
}

/// Writes a container into `out`, which is empty, from files given by their names.
pub(crate) fn write<'a>(
    out: &mut impl Write,
    files: impl IntoIterator<Item = (String, &'a Path)>,
) -> Result<()> {
    put(out, format!("{FORMAT}{NUMBER}\n").as_bytes())?;
    for (name, path) in files {
        let file = File::open(path).map_err(|error| storage(&error))?;
        let length = file.metadata().map_err(|error| storage(&error))?.len();
        let name_length = u32::try_from(name.len())
            .ok()
            .filter(|&length| length <= LONGEST_NAME)
            .ok_or_else(|| refuse("capture_name", format!("A name is too long: {name}.")))?;
        put(out, &name_length.to_be_bytes())?;
        put(out, name.as_bytes())?;
        put(out, &length.to_be_bytes())?;
        let copied = io::copy(&mut file.take(length), out).map_err(|error| storage(&error))?;
        if copied != length {
            return Err(refuse(
                "storage",
                format!("A file changed while it was read: {name}."),
            ));
        }
    }
    put(out, &0_u32.to_be_bytes())
}

fn put(out: &mut impl Write, bytes: &[u8]) -> Result<()> {
    out.write_all(bytes).map_err(|error| storage(&error))
}

/// Reads the list of a container's files, and holds it to the form above: the format and
/// its number, every name inside the profile's folder and within the layout of file 00
/// section 8, no name twice, and a whole file.
pub(crate) fn read_index(file: &mut File) -> Result<Vec<Entry>> {
    let size = file.metadata().map_err(|error| unreadable(&error))?.len();
    file.seek(SeekFrom::Start(0))
        .map_err(|error| unreadable(&error))?;
    let mut reader = BufReader::new(file);

    let mut first = Vec::new();
    (&mut reader)
        .take(64)
        .read_until(b'\n', &mut first)
        .map_err(|error| unreadable(&error))?;
    let number = first
        .strip_prefix(FORMAT.as_bytes())
        .ok_or_else(|| refuse("import_not_export", "This file is no export of a profile."))?;
    if number.strip_suffix(b"\n") != Some(NUMBER.as_bytes()) {
        return Err(refuse(
            "import_format",
            "This export has a format that this version of the program does not read.",
        ));
    }

    let mut entries = Vec::new();
    let mut names = BTreeSet::new();
    let mut at = first.len() as u64;
    loop {
        let name_length = u32::from_be_bytes(take(&mut reader)?);
        at += 4;
        if name_length == 0 {
            break;
        }
        if name_length > LONGEST_NAME {
            return Err(broken());
        }
        let mut name = vec![0; name_length as usize];
        reader.read_exact(&mut name).map_err(|_| broken())?;
        let name = String::from_utf8(name).map_err(|_| broken())?;
        check_name(&name)?;
        if !names.insert(name.clone()) {
            return Err(refuse(
                "import_name_twice",
                format!("The file holds one name twice: {name}."),
            ));
        }
        let length = u64::from_be_bytes(take(&mut reader)?);
        at += u64::from(name_length) + 8;
        if length > size.saturating_sub(at) {
            return Err(broken());
        }
        entries.push(Entry {
            name,
            start: at,
            length,
        });
        at += length;
        let step = i64::try_from(length).map_err(|_| broken())?;
        reader
            .seek_relative(step)
            .map_err(|error| unreadable(&error))?;
    }
    if at != size {
        return Err(broken());
    }
    Ok(entries)
}

/// Holds a name to be relative, to stay inside the folder, and to be one that the layout of
/// a profile's folder has.
fn check_name(name: &str) -> Result<()> {
    let outside = name.contains('\0')
        || name
            .split('/')
            .any(|part| part.is_empty() || part == "." || part == "..");
    if outside {
        return Err(refuse(
            "import_path",
            format!("The file names a path outside the profile's folder: {name}."),
        ));
    }
    let in_captures = name
        .strip_prefix(CAPTURES)
        .is_some_and(|rest| rest.starts_with('/'));
    if name == DATABASE || name == IDENTITY || in_captures {
        return Ok(());
    }
    Err(refuse(
        "import_layout",
        format!("The file holds something that no profile has: {name}."),
    ))
}

fn take<const N: usize>(reader: &mut impl Read) -> Result<[u8; N]> {
    let mut bytes = [0; N];
    reader.read_exact(&mut bytes).map_err(|_| broken())?;
    Ok(bytes)
}

/// Writes one file of a container to a new file at `to`, with the folders above it. A file
/// that is there already is not written over.
pub(crate) fn extract(file: &mut File, entry: &Entry, to: &Path) -> Result<()> {
    if let Some(folder) = to.parent() {
        std::fs::create_dir_all(folder).map_err(|error| storage(&error))?;
    }
    let mut out = File::create_new(to).map_err(|error| storage(&error))?;
    file.seek(SeekFrom::Start(entry.start))
        .map_err(|error| unreadable(&error))?;
    let copied = io::copy(&mut file.take(entry.length), &mut out).map_err(|e| storage(&e))?;
    if copied != entry.length {
        return Err(broken());
    }
    Ok(())
}

fn broken() -> BoundaryError<()> {
    refuse("import_broken", "The file is cut short or damaged.")
}

pub(crate) fn unreadable(error: &io::Error) -> BoundaryError<()> {
    refuse("import_read", format!("The file cannot be read: {error}."))
}
