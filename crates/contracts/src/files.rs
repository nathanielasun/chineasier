//! The names of files: a capture's, the media addresses, and the installed program's.

/// The file of a stroke trace.
#[must_use]
pub fn strokes_file(_attempt_id: &str) -> String {
    todo!()
}

/// The file of an attempt's recording.
#[must_use]
pub fn audio_file(_attempt_id: &str) -> String {
    todo!()
}

/// The file of a take that was set aside; takes are numbered from 1.
#[must_use]
pub fn take_file(_attempt_id: &str, _take: u32) -> String {
    todo!()
}

/// The file of a voice check.
#[must_use]
pub fn voice_check_file(_calibration_id: &str) -> String {
    todo!()
}

/// The front of an address for a clip or image.
pub const MEDIA_ASSET: &str = "";
/// The front of an address for a learner's own recording.
pub const MEDIA_CAPTURE: &str = "";

/// What the program's own media addresses name.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Media {
    Asset { asset_id: String },
    Capture { attempt_id: String },
    Stretched { asset_id: String, speed: String },
}

impl Media {
    /// The address.
    #[must_use]
    pub fn url(&self) -> String {
        todo!()
    }

    /// Reads an address back into its parts.
    #[must_use]
    pub fn parse(_url: &str) -> Option<Media> {
        todo!()
    }
}

/// The files and folders of the installed program (section 8).
pub mod installed {
    pub const CONTENT: &str = "";
    pub const CONTENT_NEW: &str = "";
    pub const CONTENT_OLD: &str = "";
    pub const CONTENT_DB: &str = "";
    pub const MEDIA: &str = "";
    pub const PROFILES: &str = "";
    pub const PROFILE_JSON: &str = "";
    pub const USER_DB: &str = "";
    pub const CAPTURES: &str = "";
    pub const SPEECH: &str = "";
    pub const MODELS: &str = "";
    pub const INSTALLED_JSON: &str = "";
    pub const PROOF_JSON: &str = "";
    pub const SETTINGS_JSON: &str = "";
    pub const RUN_LOCK: &str = "";
}
