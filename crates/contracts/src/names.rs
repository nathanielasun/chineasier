//! The lists of names: kinds of node, edges, skills, families and the values of an attempt.

use std::fmt;
use std::str::FromStr;

use serde::{Deserialize, Deserializer, Serialize, Serializer};

use crate::ids::IdError;

/// Writes one enum of the interface: its values, `ALL`, `as_str`, `FromStr`, `Display` and
/// serde, each by hand over `todo!()`.
macro_rules! name_list {
    ($(#[$meta:meta])* $name:ident { $($variant:ident),+ }) => {
        $(#[$meta])*
        #[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, specta::Type)]
        pub enum $name {
            $($variant),+
        }

        impl $name {
            /// Every value, in file 00's order.
            pub const ALL: &'static [Self] = &[];

            /// The text of the name.
            #[must_use]
            pub fn as_str(self) -> &'static str {
                todo!()
            }
        }

        impl FromStr for $name {
            type Err = IdError;

            fn from_str(_text: &str) -> Result<Self, Self::Err> {
                todo!()
            }
        }

        impl fmt::Display for $name {
            fn fmt(&self, _formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                todo!()
            }
        }

        impl Serialize for $name {
            fn serialize<S: Serializer>(&self, _serializer: S) -> Result<S::Ok, S::Error> {
                todo!()
            }
        }

        impl<'de> Deserialize<'de> for $name {
            fn deserialize<D: Deserializer<'de>>(_deserializer: D) -> Result<Self, D::Error> {
                todo!()
            }
        }
    };
}

name_list!(
    /// The seven kinds of node (section 2.1).
    NodeKind { Char, Comp, Word, Sound, Concept, Pattern, Domain }
);
name_list!(
    /// The twelve edges (section 3).
    EdgeKind {
        BuiltFrom, FormOf, VariantOf, SpelledWith, SaidWith, Uses, MadeOf, Means, KindOf, Near,
        InDomain, SubDomain
    }
);
name_list!(
    /// The seven skills (section 4).
    Skill { Listen, Read, ReadAloud, Speak, Write, Assemble, Spell }
);
name_list!(
    /// The three families of skills (section 4).
    Family { Reading, Writing, Oral }
);
name_list!(
    /// An attempt's context (section 6).
    Context { Loop, Review, Cold, Diagnosis, Free, Reading, Practice }
);
name_list!(
    /// The kind of a capture (section 6).
    CaptureKind { Strokes, Audio }
);
name_list!(
    /// What an answer was given with (section 5.6).
    Device { Trackpad, Mouse, Keys }
);
name_list!(
    /// The kind of a profile (section 8.1).
    ProfileKind { Learner, Guest, Simulated }
);
name_list!(
    /// The pace of a clip (section 1).
    Pace { Careful, Natural, Single }
);

impl EdgeKind {
    /// The six edges through which a node needs another, in the order of section 3.
    pub const NEEDS: &'static [EdgeKind] = &[];
    /// The three containment edges, which indirect evidence follows.
    pub const CONTAINMENT: &'static [EdgeKind] = &[];

    /// The kinds of node the edge may leave from.
    #[must_use]
    pub fn from_kinds(self) -> &'static [NodeKind] {
        todo!()
    }

    /// The kinds of node the edge may arrive at.
    #[must_use]
    pub fn to_kinds(self) -> &'static [NodeKind] {
        todo!()
    }
}

impl Skill {
    /// The family of the skill, or none for `spell`.
    #[must_use]
    pub fn family(self) -> Option<Family> {
        todo!()
    }
}

impl Family {
    /// The skills of the family, in the order of the table.
    #[must_use]
    pub fn skills(self) -> &'static [Skill] {
        todo!()
    }
}

impl NodeKind {
    /// The most that a kind of node can track.
    #[must_use]
    pub fn skills(self) -> &'static [Skill] {
        todo!()
    }
}

/// How many tries a question allows.
pub const MAX_TRIES: u8 = 0;
