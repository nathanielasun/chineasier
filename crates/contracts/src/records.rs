//! What crosses a boundary: an attempt's signals, an error, and a scorer's version.
//!
//! A record that holds a field beyond those named here is still read, and the field is
//! left aside: file 00's opening lets a module file add to a contract. A record of signals
//! that lacks one of its twelve fields is refused, since section 5.6 gives each as a field.

use std::fmt;
use std::str::FromStr;

use serde::{Deserialize, Deserializer, Serialize};

use crate::ids::IdError;
use crate::names::Device;

/// A count and the total length, in milliseconds, of what was counted (section 5.6).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, specta::Type)]
pub struct CountMs {
    pub count: u32,
    pub ms: u32,
}

/// Reads a field that may be null but must be there. Serde's derive reads a missing
/// `Option` field as null, unless the field is read through a function of its own, as
/// here: a record of signals then has each of its twelve fields when it is read, as when it
/// is written. Specta asks for the type of a field read in this way, and each is given it.
fn present<'de, D: Deserializer<'de>, T: Deserialize<'de>>(
    deserializer: D,
) -> Result<Option<T>, D::Error> {
    Option::deserialize(deserializer)
}

/// The twelve passive signals of an attempt (section 5.6), each a field of its own name.
/// A signal that the answer did not produce is null, and is still a field. Every whole
/// number is 32 bits wide: the bindings cannot carry a wider one as a number, and 2³²
/// milliseconds are forty-nine days, which no answer lasts.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize, specta::Type)]
pub struct Signals {
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub prompt_ms: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub first_action_ms: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub active_ms: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub total_ms: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<CountMs>)]
    pub pauses: Option<CountMs>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub changes: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub undos: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub restarts: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub replays: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<CountMs>)]
    pub interruptions: Option<CountMs>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<u32>)]
    pub retakes: Option<u32>,
    #[serde(deserialize_with = "present")]
    #[specta(type = Option<Device>)]
    pub device: Option<Device>,
}

/// The signals of one part of an attempt: those of a character of a handwritten word
/// (section 6, "Attempt parts"; file 03 section 4.9).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize, specta::Type)]
pub struct PartSignals {
    pub thinking_ms: u32,
    pub working_ms: u32,
}

/// An error that crosses a boundary (section 9): a code of the form `module.reason`, a
/// message, and a detail whose type its module gives, `()` where it has none, which JSON
/// writes as null.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize, specta::Type)]
pub struct BoundaryError<D> {
    pub code: String,
    pub message: String,
    pub detail: D,
}

/// A scorer's version: `major.minor` (section 10). Each number is digits alone, with no
/// zero in front unless it is `0` itself, so that each version has one spelling. Versions
/// are ordered as numbers: `2.13` is later than `2.9`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct ScorerVersion {
    pub major: u32,
    pub minor: u32,
}

/// Reads one number of a version: `0`, or digits that do not begin with `0`.
fn version_number(text: &str) -> Option<u32> {
    let digits = !text.is_empty() && text.bytes().all(|b| b.is_ascii_digit());
    let bare = text == "0" || !text.starts_with('0');
    if digits && bare {
        text.parse().ok()
    } else {
        None
    }
}

impl FromStr for ScorerVersion {
    type Err = IdError;

    fn from_str(text: &str) -> Result<Self, Self::Err> {
        text.split_once('.')
            .and_then(|(major, minor)| {
                Some(ScorerVersion {
                    major: version_number(major)?,
                    minor: version_number(minor)?,
                })
            })
            .ok_or_else(|| IdError::new(text, "a scorer's version"))
    }
}

impl fmt::Display for ScorerVersion {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(formatter, "{}.{}", self.major, self.minor)
    }
}
