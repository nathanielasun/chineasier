//! The shared names of `docs/architecture/00-contracts.md`, written once in Rust. This is
//! the interface of unit `00.b` with empty bodies: every function is `todo!()`, every list
//! empty, every number 0 and every text empty, until the unit's builder fills them in.

mod files;
mod ids;
mod names;
mod records;

pub use files::{
    MEDIA_ASSET, MEDIA_CAPTURE, Media, audio_file, installed, strokes_file, take_file,
    voice_check_file,
};
pub use ids::{IdError, NodeId, PassageId, PhraseId, Piece, Reading, Syllable, is_nfc};
pub use names::{
    CaptureKind, Context, Device, EdgeKind, Family, MAX_TRIES, NodeKind, Pace, ProfileKind, Skill,
};
pub use records::{BoundaryError, CountMs, PartSignals, ScorerVersion, Signals};
