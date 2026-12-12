//! What crosses a boundary: an attempt's signals, an error, and a scorer's version.

use std::fmt;
use std::str::FromStr;

use serde::{Deserialize, Deserializer, Serialize, Serializer};

use crate::ids::IdError;
use crate::names::Device;

/// A count and the total length of what was counted (section 5.6).
#[derive(Debug, Clone, Copy, PartialEq, Eq, specta::Type)]
pub struct CountMs {
    pub count: u32,
    pub ms: u32,
}

impl Serialize for CountMs {
    fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
        todo!()
    }
}

impl<'de> Deserialize<'de> for CountMs {
    fn deserialize<D: Deserializer<'de>>(_deserializer: D) -> Result<Self, D::Error> {
        todo!()
    }
}

/// The twelve passive signals of an attempt (section 5.6).
#[derive(Debug, Clone, PartialEq, Eq, specta::Type)]
pub struct Signals {
    pub prompt_ms: Option<u32>,
    pub first_action_ms: Option<u32>,
    pub active_ms: Option<u32>,
    pub total_ms: Option<u32>,
    pub pauses: Option<CountMs>,
    pub changes: Option<u32>,
    pub undos: Option<u32>,
    pub restarts: Option<u32>,
    pub replays: Option<u32>,
    pub interruptions: Option<CountMs>,
    pub retakes: Option<u32>,
    pub device: Option<Device>,
}

impl Serialize for Signals {
    fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
        todo!()
    }
}

impl<'de> Deserialize<'de> for Signals {
    fn deserialize<D: Deserializer<'de>>(_deserializer: D) -> Result<Self, D::Error> {
        todo!()
    }
}

/// The signals of one part of a handwritten word (section 6).
#[derive(Debug, Clone, Copy, PartialEq, Eq, specta::Type)]
pub struct PartSignals {
    pub thinking_ms: u32,
    pub working_ms: u32,
}

impl Serialize for PartSignals {
    fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
        todo!()
    }
}

impl<'de> Deserialize<'de> for PartSignals {
    fn deserialize<D: Deserializer<'de>>(_deserializer: D) -> Result<Self, D::Error> {
        todo!()
    }
}

/// An error that crosses a boundary (section 9): a code, a message and a detail.
#[derive(Debug, Clone, PartialEq, Eq, specta::Type)]
pub struct BoundaryError<D> {
    pub code: String,
    pub message: String,
    pub detail: D,
}

impl<D> Serialize for BoundaryError<D> {
    fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
        todo!()
    }
}

impl<'de, D> Deserialize<'de> for BoundaryError<D> {
    fn deserialize<De: Deserializer<'de>>(_deserializer: De) -> Result<Self, De::Error> {
        todo!()
    }
}

/// A scorer's version: `major.minor` (section 10).
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct ScorerVersion {
    pub major: u32,
    pub minor: u32,
}

impl FromStr for ScorerVersion {
    type Err = IdError;

    fn from_str(_text: &str) -> Result<Self, Self::Err> {
        todo!()
    }
}

impl fmt::Display for ScorerVersion {
    fn fmt(&self, _formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        todo!()
    }
}
