//! The names of files: a capture's (section 7), the media addresses (section 9), and the
//! installed program's and development's (section 8).

/// The file of an attempt's stroke trace (section 7.1).
#[must_use]
pub fn strokes_file(attempt_id: &str) -> String {
    format!("{attempt_id}.strokes.json")
}

/// The file of an attempt's recording (section 7.2).
#[must_use]
pub fn audio_file(attempt_id: &str) -> String {
    format!("{attempt_id}.flac")
}

/// The file of a take that was set aside, kept beside the attempt's recording; takes are
/// numbered from 1 (section 7.2).
#[must_use]
pub fn take_file(attempt_id: &str, take: u32) -> String {
    format!("{attempt_id}.t{take}.flac")
}

/// The file of a voice check (section 7.2).
#[must_use]
pub fn voice_check_file(calibration_id: &str) -> String {
    format!("{calibration_id}.flac")
}

/// The front of an address for a clip or an image, before its asset's ID.
pub const MEDIA_ASSET: &str = "media://localhost/asset/";
/// The front of an address for a learner's own recording, before its attempt's ID.
pub const MEDIA_CAPTURE: &str = "media://localhost/capture/";
/// The front of an address for a clip at another speed, before its asset's ID and speed.
const MEDIA_STRETCHED: &str = "media://localhost/stretched/";

/// What the program's own media addresses name (section 9).
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Media {
    /// A clip or an image, by its asset's ID.
    Asset { asset_id: String },
    /// A learner's own recording, by its attempt's ID.
    Capture { attempt_id: String },
    /// A clip at another speed, by its asset's ID and the speed (file 05).
    Stretched { asset_id: String, speed: String },
}

/// One part of an address's path: not empty, and holding no `/`.
fn part(text: &str) -> Option<String> {
    (!text.is_empty() && !text.contains('/')).then(|| text.to_owned())
}

impl Media {
    /// The address.
    #[must_use]
    pub fn url(&self) -> String {
        match self {
            Self::Asset { asset_id } => format!("{MEDIA_ASSET}{asset_id}"),
            Self::Capture { attempt_id } => format!("{MEDIA_CAPTURE}{attempt_id}"),
            Self::Stretched { asset_id, speed } => format!("{MEDIA_STRETCHED}{asset_id}/{speed}"),
        }
    }

    /// Reads an address back into its parts. Nothing is read from an address of another
    /// scheme or host, of a first part that is none of the three, with an empty part, or
    /// with a part too many.
    #[must_use]
    pub fn parse(url: &str) -> Option<Media> {
        if let Some(rest) = url.strip_prefix(MEDIA_ASSET) {
            return Some(Self::Asset {
                asset_id: part(rest)?,
            });
        }
        if let Some(rest) = url.strip_prefix(MEDIA_CAPTURE) {
            return Some(Self::Capture {
                attempt_id: part(rest)?,
            });
        }
        let (asset_id, speed) = url.strip_prefix(MEDIA_STRETCHED)?.split_once('/')?;
        Some(Self::Stretched {
            asset_id: part(asset_id)?,
            speed: part(speed)?,
        })
    }
}

/// The files and folders of the installed program, in the system's per-app data folder
/// (section 8). Each is one name; a path is made by joining them.
pub mod installed {
    /// The folder of the content in use.
    pub const CONTENT: &str = "content";
    /// The folder a new build of the content is written into before it is swapped in.
    pub const CONTENT_NEW: &str = "content.new";
    /// The folder the content in use is renamed to while a new build is swapped in.
    pub const CONTENT_OLD: &str = "content.old";
    /// The content database, in the content's folder.
    pub const CONTENT_DB: &str = "content.db";
    /// The folder of audio clips and images, in the content's folder.
    pub const MEDIA: &str = "media";
    /// The folder of the profiles, one folder for each.
    pub const PROFILES: &str = "profiles";
    /// A profile's identity, in its folder.
    pub const PROFILE_JSON: &str = "profile.json";
    /// A profile's lasting record, in its folder.
    pub const USER_DB: &str = "user.db";
    /// A profile's stroke traces and recordings, in its folder.
    pub const CAPTURES: &str = "captures";
    /// The folder of the speech service's models and proof.
    pub const SPEECH: &str = "speech";
    /// The speech service's model files, in the speech folder.
    pub const MODELS: &str = "models";
    /// What the speech installer installed, in the models' folder.
    pub const INSTALLED_JSON: &str = "installed.json";
    /// The optional proof of coverage for this model generation, in the speech folder.
    pub const PROOF_JSON: &str = "proof.json";
    /// The settings of this installation.
    pub const SETTINGS_JSON: &str = "settings.json";
    /// The lock held by the app while it runs, and by either installer while it works.
    pub const RUN_LOCK: &str = "run.lock";
}

/// The files and folders of development, inside the repository and kept out of git
/// (section 8), in that section's order. Each is a path relative to the top of the tree,
/// with `/` between its parts and none at its end.
pub mod development {
    /// The downloaded datasets, untouched.
    pub const SOURCES: &str = "data/sources";
    /// The pipeline's staging tables, made again by any build (file 01).
    pub const WORK: &str = "data/work";
    /// The usual order of teaching, written by `learner order` (files 02 and 09).
    pub const ORDER_TSV: &str = "data/order.tsv";
    /// The bank's briefs, sheets, proving draws and word pairs (file 09).
    pub const TEXTS: &str = "data/texts";
    /// The reference clips made or collected, kept across builds (file 05).
    pub const CLIPS: &str = "data/clips";
    /// One content version: its `content.db` and its `media/`.
    pub const BUILD: &str = "data/build";
    /// The speech service's models and proof (file 06).
    pub const SPEECH: &str = "data/speech";
}
