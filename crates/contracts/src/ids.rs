//! IDs and readings: the grammar of section 2.2 and the text of section 11.
//!
//! The code checks form, and form alone. It says whether a text has the shape of an ID, not
//! whether a node of that ID exists: `char:a` and `sound:zzz1` are read, and the content
//! database says that neither is taught. Text that is not in NFC is refused and never
//! normalised on the way in, since an ID that was silently changed would be a second
//! spelling of the same thing.

use std::fmt;
use std::str::FromStr;

use icu_normalizer::ComposingNormalizerBorrowed;

use crate::names::NodeKind;

/// Why a text was refused: it is not the ID, the reading or the name it was read as.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct IdError {
    text: String,
    what: &'static str,
}

impl IdError {
    pub(crate) fn new(text: &str, what: &'static str) -> Self {
        Self {
            text: text.to_owned(),
            what,
        }
    }
}

impl fmt::Display for IdError {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(formatter, "{:?} is not {}", self.text, self.what)
    }
}

impl std::error::Error for IdError {}

/// Whether the text is in NFC (section 11), by the normaliser's compiled data, which is
/// built into the program and read from no file.
///
/// Each reader of IDs checks by its own tables of Unicode, which may be of different
/// versions: the crate by this data, the pipeline and the speech service each by its
/// Python's `unicodedata`. They differ only on text that holds a character the older tables
/// lack, such as a combining mark assigned since, which no text of the program holds; the
/// pipeline makes every ID, so its verdict is the one content is held to.
#[must_use]
pub fn is_nfc(text: &str) -> bool {
    ComposingNormalizerBorrowed::new_nfc().is_normalized(text)
}

/// Whether the text could stand in an ID: in NFC, and holding no space and no control
/// character, which are the codepoints of Unicode's categories Zs, Zl, Zp and Cc (section
/// 2.2). Rust's white space is Zs, Zl, Zp and six codepoints of Cc, so with Cc it is all four.
fn is_plain(text: &str) -> bool {
    is_nfc(text) && !text.chars().any(|c| c.is_whitespace() || c.is_control())
}

/// Whether the text is one codepoint.
fn is_one_codepoint(text: &str) -> bool {
    let mut chars = text.chars();
    chars.next().is_some() && chars.next().is_none()
}

/// Whether the text is one digit or more, each from `0` to `9`.
fn is_digits(text: &str) -> bool {
    !text.is_empty() && text.bytes().all(|b| b.is_ascii_digit())
}

/// Whether the text is a registry code: its kind's letter and a fixed count of digits
/// (section 2.2).
fn is_code(text: &str, letter: u8, digits: usize) -> bool {
    text.len() == digits + 1 && text.as_bytes()[0] == letter && is_digits(&text[1..])
}

/// Whether the text is a domain's slug: one part or several joined by single full stops,
/// each of lowercase ASCII letters and digits, and beginning with a letter (section 2.2).
fn is_slug(text: &str) -> bool {
    text.split('.').all(|part| {
        part.as_bytes().first().is_some_and(u8::is_ascii_lowercase)
            && part
                .bytes()
                .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit())
    })
}

/// One syllable: lowercase letters and then one tone digit from 1 to 5. `v` stands for ü
/// and is written only straight after `n` or `l` (section 2.2). The syllable is not looked
/// up in any inventory: whether it is one of Mandarin's is file 01's table of sounds.
#[derive(Debug, Clone, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct Syllable {
    text: String,
}

impl Syllable {
    /// The syllable's text, such as `hao3`.
    #[must_use]
    pub fn as_str(&self) -> &str {
        &self.text
    }

    /// The tone, 1 to 5, where 5 is neutral.
    #[must_use]
    pub fn tone(&self) -> u8 {
        self.text.as_bytes()[self.text.len() - 1] - b'0'
    }
}

/// The syllables of a reading in the notation of an ID, with nothing between them, or
/// nothing if the text is not one.
fn syllables_of(text: &str) -> Option<Vec<Syllable>> {
    let bytes = text.as_bytes();
    let mut found = Vec::new();
    let mut at = 0;
    while at < bytes.len() || found.is_empty() {
        let start = at;
        while at < bytes.len() && bytes[at].is_ascii_lowercase() {
            let follows_n_or_l = at > start && matches!(bytes[at - 1], b'n' | b'l');
            if bytes[at] == b'v' && !follows_n_or_l {
                return None;
            }
            at += 1;
        }
        if at == start || !bytes.get(at).is_some_and(|b| (b'1'..=b'5').contains(b)) {
            return None;
        }
        at += 1;
        found.push(Syllable {
            text: text[start..at].to_owned(),
        });
    }
    Some(found)
}

/// A reading: one syllable or more. As an ID writes it the syllables stand together
/// (`ni3hao3`), and as data they have one space between them (`ni3 hao3`, section 11).
#[derive(Debug, Clone, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct Reading {
    syllables: Vec<Syllable>,
}

impl Reading {
    /// Reads the notation of data, with exactly one space between two syllables and none
    /// at either end.
    ///
    /// # Errors
    ///
    /// When the text is not a reading in that notation.
    pub fn from_spaced(text: &str) -> Result<Reading, IdError> {
        let refused = || IdError::new(text, "a reading as data, its syllables spaced");
        let mut syllables = Vec::new();
        for word in text.split(' ') {
            match syllables_of(word) {
                Some(mut one) if one.len() == 1 => syllables.append(&mut one),
                _ => return Err(refused()),
            }
        }
        Ok(Reading { syllables })
    }

    /// The syllables, in order.
    #[must_use]
    pub fn syllables(&self) -> &[Syllable] {
        &self.syllables
    }

    /// The reading as data, with a space between syllables.
    #[must_use]
    pub fn spaced(&self) -> String {
        let texts: Vec<&str> = self.syllables.iter().map(Syllable::as_str).collect();
        texts.join(" ")
    }
}

impl FromStr for Reading {
    type Err = IdError;

    /// Reads the notation of an ID, with nothing between the syllables.
    fn from_str(text: &str) -> Result<Self, Self::Err> {
        syllables_of(text)
            .map(|syllables| Reading { syllables })
            .ok_or_else(|| IdError::new(text, "a reading as an ID writes it"))
    }
}

impl fmt::Display for Reading {
    /// The notation of an ID.
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        self.syllables
            .iter()
            .try_for_each(|syllable| formatter.write_str(syllable.as_str()))
    }
}

/// The ID of a node: its kind, a colon and its key (section 2.2).
#[derive(Debug, Clone, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct NodeId {
    text: String,
    kind: NodeKind,
    /// Where the key begins, after the first colon.
    key: usize,
    /// For a word, where its reading begins, after the last colon.
    reading: Option<usize>,
}

impl NodeId {
    /// Makes an ID from a kind and a key. A word's key is its written form, a colon and its
    /// reading.
    ///
    /// # Errors
    ///
    /// When the parts make a malformed ID, as the reader would refuse it.
    pub fn new(kind: NodeKind, key: &str) -> Result<NodeId, IdError> {
        format!("{kind}:{key}").parse()
    }

    /// Makes a word's ID from its written form and its reading.
    ///
    /// # Errors
    ///
    /// When the parts make a malformed ID: the written form is empty, holds a colon, a
    /// space or a control character, or is not in NFC.
    pub fn word(written: &str, reading: &Reading) -> Result<NodeId, IdError> {
        Self::new(NodeKind::Word, &format!("{written}:{reading}"))
    }

    /// The kind.
    #[must_use]
    pub fn kind(&self) -> NodeKind {
        self.kind
    }

    /// The key, which is everything after the first colon.
    #[must_use]
    pub fn key(&self) -> &str {
        &self.text[self.key..]
    }

    /// The ID's text.
    #[must_use]
    pub fn as_str(&self) -> &str {
        &self.text
    }

    /// A word's written form, and nothing for a node of another kind.
    #[must_use]
    pub fn written(&self) -> Option<&str> {
        self.reading.map(|at| &self.text[self.key..at - 1])
    }

    /// A word's reading, and nothing for a node of another kind.
    #[must_use]
    pub fn reading(&self) -> Option<Reading> {
        self.reading.and_then(|at| self.text[at..].parse().ok())
    }
}

impl FromStr for NodeId {
    type Err = IdError;

    fn from_str(text: &str) -> Result<Self, Self::Err> {
        let refused = || IdError::new(text, "a node's ID");
        let (kind, key) = text.split_once(':').ok_or_else(refused)?;
        let kind: NodeKind = kind.parse().map_err(|_| refused())?;
        if !is_plain(text) {
            return Err(refused());
        }
        let mut reading = None;
        let well_formed = match kind {
            NodeKind::Char => is_one_codepoint(key),
            NodeKind::Comp => is_one_codepoint(key) || is_code(key, b'x', 4),
            NodeKind::Word => key.rsplit_once(':').is_some_and(|(written, spoken)| {
                reading = Some(text.len() - spoken.len());
                !written.is_empty() && !written.contains(':') && syllables_of(spoken).is_some()
            }),
            NodeKind::Sound => syllables_of(key).is_some_and(|found| found.len() == 1),
            NodeKind::Concept => is_code(key, b'c', 6),
            NodeKind::Pattern => is_code(key, b'g', 4),
            NodeKind::Domain => is_slug(key),
        };
        if !well_formed {
            return Err(refused());
        }
        Ok(NodeId {
            text: text.to_owned(),
            kind,
            key: text.len() - key.len(),
            reading,
        })
    }
}

impl fmt::Display for NodeId {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(&self.text)
    }
}

/// Reads `{kind}:{code}` where the code is a registry code of a kind that names no node.
fn code_after<'a>(
    text: &'a str,
    kind: &str,
    letter: u8,
    what: &'static str,
) -> Result<&'a str, IdError> {
    text.strip_prefix(kind)
        .and_then(|rest| rest.strip_prefix(':'))
        .filter(|code| is_code(code, letter, 6))
        .ok_or_else(|| IdError::new(text, what))
}

/// The ID of a phrase, which is no node: `phrase:` and `p` with six digits (section 2.1).
#[derive(Debug, Clone, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct PhraseId {
    text: String,
}

impl PhraseId {
    /// The whole text of the ID, `phrase:p000123`.
    #[must_use]
    pub fn as_str(&self) -> &str {
        &self.text
    }

    /// The code alone, `p000123`, without its kind and colon.
    #[must_use]
    pub fn code(&self) -> &str {
        &self.text["phrase:".len()..]
    }
}

impl FromStr for PhraseId {
    type Err = IdError;

    fn from_str(text: &str) -> Result<Self, Self::Err> {
        code_after(text, "phrase", b'p', "a phrase's ID")?;
        Ok(PhraseId {
            text: text.to_owned(),
        })
    }
}

impl fmt::Display for PhraseId {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(&self.text)
    }
}

/// The ID of a passage, which is no node: `passage:` and `t` with six digits (section 2.1).
#[derive(Debug, Clone, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct PassageId {
    text: String,
}

impl PassageId {
    /// The whole text of the ID, `passage:t000123`.
    #[must_use]
    pub fn as_str(&self) -> &str {
        &self.text
    }

    /// The code alone, `t000123`, without its kind and colon.
    #[must_use]
    pub fn code(&self) -> &str {
        &self.text["passage:".len()..]
    }
}

impl FromStr for PassageId {
    type Err = IdError;

    fn from_str(text: &str) -> Result<Self, Self::Err> {
        code_after(text, "passage", b't', "a passage's ID")?;
        Ok(PassageId {
            text: text.to_owned(),
        })
    }
}

impl fmt::Display for PassageId {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(&self.text)
    }
}

/// The label of a piece of a character that is no node (section 2.1): `piece:`, the
/// character as a `char` key writes it, a colon, and the piece's path in the character,
/// one number or more joined by single full stops (file 01 section 2.4: `0`, `1`, `1.0`).
#[derive(Debug, Clone, PartialEq, Eq, Hash, PartialOrd, Ord)]
pub struct Piece {
    text: String,
    character: char,
}

impl Piece {
    /// The character the piece is in.
    #[must_use]
    pub fn character(&self) -> char {
        self.character
    }

    /// The piece's path in the character.
    #[must_use]
    pub fn path(&self) -> &str {
        &self.text["piece:".len() + self.character.len_utf8() + 1..]
    }
}

impl FromStr for Piece {
    type Err = IdError;

    fn from_str(text: &str) -> Result<Self, Self::Err> {
        let refused = || IdError::new(text, "a piece's label");
        let rest = text.strip_prefix("piece:").ok_or_else(refused)?;
        let mut chars = rest.chars();
        let character = chars.next().ok_or_else(refused)?;
        let path = chars.as_str().strip_prefix(':').ok_or_else(refused)?;
        if !is_plain(text) || !path.split('.').all(is_digits) {
            return Err(refused());
        }
        Ok(Piece {
            text: text.to_owned(),
            character,
        })
    }
}

impl fmt::Display for Piece {
    fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(&self.text)
    }
}
