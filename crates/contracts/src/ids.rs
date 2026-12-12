//! IDs, readings and the text checks of section 2.2 and section 11.

use std::fmt;
use std::str::FromStr;

use crate::names::NodeKind;

/// Why a text is no ID.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct IdError;

impl fmt::Display for IdError {
    fn fmt(&self, _formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        todo!()
    }
}

impl std::error::Error for IdError {}

/// Whether the text is in NFC.
#[must_use]
pub fn is_nfc(_text: &str) -> bool {
    todo!()
}

/// One syllable: lowercase letters and a tone digit.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct Syllable;

impl Syllable {
    /// The syllable's text.
    #[must_use]
    pub fn as_str(&self) -> &str {
        todo!()
    }

    /// The tone, 1 to 5.
    #[must_use]
    pub fn tone(&self) -> u8 {
        todo!()
    }
}

/// A reading: one syllable or more.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct Reading;

impl Reading {
    /// Reads the notation of data, with one space between syllables.
    ///
    /// # Errors
    ///
    /// When the text is not a reading in that notation.
    pub fn from_spaced(_text: &str) -> Result<Reading, IdError> {
        todo!()
    }

    /// The syllables, in order.
    #[must_use]
    pub fn syllables(&self) -> &[Syllable] {
        todo!()
    }

    /// The reading as data, with a space between syllables.
    #[must_use]
    pub fn spaced(&self) -> String {
        todo!()
    }
}

impl FromStr for Reading {
    type Err = IdError;

    fn from_str(_text: &str) -> Result<Self, Self::Err> {
        todo!()
    }
}

impl fmt::Display for Reading {
    fn fmt(&self, _formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        todo!()
    }
}

/// The ID of a node.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct NodeId;

impl NodeId {
    /// Makes an ID from a kind and a key.
    ///
    /// # Errors
    ///
    /// When the parts make a malformed ID.
    pub fn new(_kind: NodeKind, _key: &str) -> Result<NodeId, IdError> {
        todo!()
    }

    /// Makes a word's ID from its written form and its reading.
    ///
    /// # Errors
    ///
    /// When the parts make a malformed ID.
    pub fn word(_written: &str, _reading: &Reading) -> Result<NodeId, IdError> {
        todo!()
    }

    /// The kind.
    #[must_use]
    pub fn kind(&self) -> NodeKind {
        todo!()
    }

    /// The key, which is everything after the first colon.
    #[must_use]
    pub fn key(&self) -> &str {
        todo!()
    }

    /// The ID's text.
    #[must_use]
    pub fn as_str(&self) -> &str {
        todo!()
    }

    /// A word's written form.
    #[must_use]
    pub fn written(&self) -> Option<&str> {
        todo!()
    }

    /// A word's reading.
    #[must_use]
    pub fn reading(&self) -> Option<Reading> {
        todo!()
    }
}

impl FromStr for NodeId {
    type Err = IdError;

    fn from_str(_text: &str) -> Result<Self, Self::Err> {
        todo!()
    }
}

impl fmt::Display for NodeId {
    fn fmt(&self, _formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        todo!()
    }
}

/// The ID of a phrase, which is no node.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct PhraseId;

impl PhraseId {
    /// The whole text of the ID.
    #[must_use]
    pub fn as_str(&self) -> &str {
        todo!()
    }

    /// The code alone, without its kind and colon.
    #[must_use]
    pub fn code(&self) -> &str {
        todo!()
    }
}

impl FromStr for PhraseId {
    type Err = IdError;

    fn from_str(_text: &str) -> Result<Self, Self::Err> {
        todo!()
    }
}

/// The ID of a passage, which is no node.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct PassageId;

impl PassageId {
    /// The whole text of the ID.
    #[must_use]
    pub fn as_str(&self) -> &str {
        todo!()
    }

    /// The code alone, without its kind and colon.
    #[must_use]
    pub fn code(&self) -> &str {
        todo!()
    }
}

impl FromStr for PassageId {
    type Err = IdError;

    fn from_str(_text: &str) -> Result<Self, Self::Err> {
        todo!()
    }
}

/// The label of a piece of a character, which is no node.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct Piece;

impl Piece {
    /// The character the piece is in.
    #[must_use]
    pub fn character(&self) -> char {
        todo!()
    }

    /// The piece's path in the character.
    #[must_use]
    pub fn path(&self) -> &str {
        todo!()
    }
}

impl FromStr for Piece {
    type Err = IdError;

    fn from_str(_text: &str) -> Result<Self, Self::Err> {
        todo!()
    }
}
