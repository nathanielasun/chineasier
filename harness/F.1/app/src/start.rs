//! What a start of `f1-harness` is, read from its arguments alone. A real start and a start
//! with `--plan` before the flags are read by this one function, so that what `--plan` prints
//! is what the same flags would do (harness/F.1/SESSION.md, last section).
//!
//! This file makes no call of any kind: it is pure, and `tests/logic.rs` takes it in by path.

/// The session's folder under `data/harness/F.1/` when `--session` is not given.
pub const DEFAULT_SESSION: &str = "session-1";
/// A rehearsal's folder under `data/harness/F.1/` when `--session` is not given: never the
/// owner's (harness/F.1/SESSION.md, last section).
pub const DEFAULT_REHEARSAL: &str = "rehearsal-1";
/// The parts of a session, by number, that `--parts` may name: every part but the trial (0),
/// which every start makes, and part 18, whose kills belong to a whole session (W2 of the
/// build's fifth round).
pub const PARTS: [i64; 15] = [1, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17];

/// What a start is.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Start {
    /// `--self-check`: the window without the keyboard, the native view, the private
    /// framework's devices, a report, and an end within seconds. No call on the cursor.
    SelfCheck,
    /// `--hold-the-pointer`: the owner's session, in the named folder; with `--parts`, those
    /// parts alone, as given.
    Session { name: String, parts: Option<Vec<i64>> },
    /// `--rehearse`: the whole session played by the application to itself, without a hand and
    /// without the cursor, in the named folder; with `--parts`, those parts alone, as given.
    Rehearsal { name: String, parts: Option<Vec<i64>> },
    /// Anything else, with the reason. Nothing is started.
    Refused { reason: String },
}

impl Start {
    /// The one word that `--plan` prints.
    #[must_use]
    pub fn word(&self) -> &'static str {
        match self {
            Start::SelfCheck => "self-check",
            Start::Session { .. } => "session",
            Start::Rehearsal { .. } => "rehearsal",
            Start::Refused { .. } => "refused",
        }
    }
}

/// A start read from the arguments: what it is, and whether `--plan` asked only for its word.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Plan {
    pub start: Start,
    pub plan_only: bool,
}

/// Reads the arguments that follow the executable's name. `--plan` counts only as the first
/// of them. `--hold-the-pointer` and `--self-check` together are refused, and `--rehearse` with
/// either of them, as is a start with none of the three, a flag that is not known, a flag given
/// twice, `--session` without a session, and `--parts` without a list of parts that may be sat
/// on their own (part 18 among them), or with `--self-check`.
#[must_use]
pub fn read(arguments: &[String]) -> Plan {
    let (plan_only, rest) = match arguments.first().map(String::as_str) {
        Some("--plan") => (true, &arguments[1..]),
        _ => (false, arguments),
    };
    Plan {
        start: read_flags(rest),
        plan_only,
    }
}

fn read_flags(flags: &[String]) -> Start {
    let refused = |reason: &str| Start::Refused {
        reason: reason.to_string(),
    };
    let mut self_check = false;
    let mut hold = false;
    let mut rehearse = false;
    let mut session: Option<String> = None;
    let mut parts: Option<Vec<i64>> = None;
    let mut words = flags.iter();
    while let Some(flag) = words.next() {
        match flag.as_str() {
            "--self-check" if !self_check => self_check = true,
            "--hold-the-pointer" if !hold => hold = true,
            "--rehearse" if !rehearse => rehearse = true,
            "--session" if session.is_none() => match words.next() {
                Some(name) if valid_name(name) => session = Some(name.clone()),
                _ => {
                    return refused(
                        "`--session` takes a name of letters, digits, `-` and `_`, such as session-2",
                    );
                }
            },
            "--parts" if parts.is_none() => match words.next().map(|list| read_parts(list)) {
                Some(Ok(list)) => parts = Some(list),
                Some(Err(reason)) => return refused(&reason),
                None => return refused("`--parts` takes the numbers of parts, separated by commas, such as 3,5,11"),
            },
            "--self-check" | "--hold-the-pointer" | "--rehearse" | "--session" | "--parts" => {
                return refused(&format!("`{flag}` is given twice"));
            }
            "--plan" => return refused("`--plan` stands first or not at all"),
            other => return refused(&format!("`{other}` is not a flag of f1-harness")),
        }
    }
    match (self_check, hold, rehearse) {
        (true, true, _) => refused("`--self-check` and `--hold-the-pointer` are refused together"),
        (true, false, true) => refused("`--rehearse` and `--self-check` are refused together"),
        (false, true, true) => refused("`--rehearse` and `--hold-the-pointer` are refused together"),
        (true, false, false) if session.is_some() => refused("`--self-check` takes no session"),
        (true, false, false) if parts.is_some() => refused("`--self-check` takes no parts"),
        (true, false, false) => Start::SelfCheck,
        (false, true, false) => Start::Session {
            name: session.unwrap_or_else(|| DEFAULT_SESSION.to_string()),
            parts,
        },
        (false, false, true) => Start::Rehearsal {
            name: session.unwrap_or_else(|| DEFAULT_REHEARSAL.to_string()),
            parts,
        },
        (false, false, false) => refused("give `--self-check`, or `--hold-the-pointer` as the sheet says, or `--rehearse`"),
    }
}

/// The list of `--parts`: whole numbers separated by commas and nothing else, each a part that
/// may be sat on its own, none twice, kept in the order given. Part 18 is refused: its kills
/// belong to a whole session (W2 of the build's fifth round).
fn read_parts(list: &str) -> Result<Vec<i64>, String> {
    let mut parts = Vec::new();
    for word in list.split(',') {
        if word.is_empty() || !word.bytes().all(|b| b.is_ascii_digit()) {
            return Err(format!("`--parts` takes whole numbers separated by commas, and `{list}` is not such a list"));
        }
        let part: i64 = word.parse().map_err(|_| format!("`{word}` in `--parts` is not a part"))?;
        if part == 18 {
            return Err("`--parts` refuses part 18: its kills belong to a whole session".to_string());
        }
        if !PARTS.contains(&part) {
            return Err(format!("`--parts` names {part}, which is no part that can be sat on its own"));
        }
        if parts.contains(&part) {
            return Err(format!("`--parts` names part {part} twice"));
        }
        parts.push(part);
    }
    Ok(parts)
}

/// A session's name is a folder's name under `data/harness/F.1/`, and never a path.
fn valid_name(name: &str) -> bool {
    !name.is_empty()
        && name.len() <= 64
        && !name.starts_with('-')
        && name.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-' || b == b'_')
}
