//! The shared names of `docs/architecture/00-contracts.md`, written once in Rust: the kinds
//! of node, the grammar of an ID, the edges, the skills, the values an attempt record may
//! carry, and the forms of the names that cross a boundary.
//!
//! The crate checks form, and form alone, and reads no file and no clock. The interface is
//! given these names by the bindings (`src-tauri`), and the pipeline and the speech
//! service each carry a copy of `contracts.py`, whose model this crate is. Once unit `00.b`
//! is joined only the lead changes this code: a builder that finds a name missing or wrong
//! returns the question.

mod files;
mod ids;
mod names;
mod records;

pub use files::{
    MEDIA_ASSET, MEDIA_CAPTURE, Media, audio_file, development, installed, strokes_file, take_file,
    voice_check_file,
};
pub use ids::{IdError, NodeId, PassageId, PhraseId, Piece, Reading, Syllable, is_nfc};
pub use names::{
    CaptureKind, Context, Device, EdgeKind, Family, MAX_TRIES, NodeKind, Pace, ProfileKind, Skill,
};
pub use records::{BoundaryError, CountMs, PartSignals, ScorerVersion, Signals};
