//! The lists of names: kinds of node, edges, skills, families and the values of an attempt.
//!
//! Each list is written once, in the macro call that declares its enum: every value with
//! the one text that names it. The order of the call is file 00's, and `ALL`, `as_str`,
//! `FromStr`, `Display`, serde and the bindings' union are all made from it.

use std::fmt;
use std::marker::PhantomData;
use std::str::FromStr;

use serde::Serialize;
use serde::de::{self, Deserializer, Visitor};

use crate::ids::IdError;

/// Declares one enum of names. Each value is given with its text, which serde writes
/// (`rename`), the bindings show (specta reads serde's `rename`), and `as_str` gives. JSON
/// is read through `FromStr`, so that a name is read from its text and from nothing else.
macro_rules! name_list {
    (
        $(#[$meta:meta])*
        $name:ident, $what:literal {
            $($(#[$variant_meta:meta])* $variant:ident = $text:tt),+ $(,)?
        }
    ) => {
        $(#[$meta])*
        #[derive(
            Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord, Serialize, specta::Type,
        )]
        pub enum $name {
            $($(#[$variant_meta])* #[serde(rename = $text)] $variant),+
        }

        impl<'de> serde::Deserialize<'de> for $name {
            fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
                deserializer.deserialize_str(NameVisitor::<Self>(PhantomData, $what))
            }
        }

        impl $name {
            /// Every value, in file 00's order.
            pub const ALL: &'static [Self] = &[$(Self::$variant),+];

            /// The text of the name: the one spelling it has in JSON, in the databases and
            /// in the bindings.
            #[must_use]
            pub const fn as_str(self) -> &'static str {
                match self {
                    $(Self::$variant => $text),+
                }
            }
        }

        impl FromStr for $name {
            type Err = IdError;

            /// Reads the text of a name, exactly as `as_str` writes it.
            fn from_str(text: &str) -> Result<Self, Self::Err> {
                Self::ALL
                    .iter()
                    .copied()
                    .find(|value| value.as_str() == text)
                    .ok_or_else(|| IdError::new(text, $what))
            }
        }

        impl fmt::Display for $name {
            fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str(self.as_str())
            }
        }
    };
}

/// Reads a name from a text alone, through its `FromStr`.
struct NameVisitor<T>(PhantomData<T>, &'static str);

impl<T: FromStr<Err = IdError>> Visitor<'_> for NameVisitor<T> {
    type Value = T;

    fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str(self.1)
    }

    fn visit_str<E: de::Error>(self, text: &str) -> Result<T, E> {
        text.parse().map_err(E::custom)
    }
}

name_list!(
    /// The seven kinds of node (section 2.1).
    NodeKind, "a kind of node" {
        Char = "char",
        Comp = "comp",
        Word = "word",
        Sound = "sound",
        Concept = "concept",
        Pattern = "pattern",
        Domain = "domain",
    }
);

name_list!(
    /// The twelve edges (section 3).
    EdgeKind, "an edge" {
        BuiltFrom = "built_from",
        FormOf = "form_of",
        VariantOf = "variant_of",
        SpelledWith = "spelled_with",
        SaidWith = "said_with",
        Uses = "uses",
        MadeOf = "made_of",
        Means = "means",
        KindOf = "kind_of",
        /// Runs both ways (section 3); file 01 says how it is stored.
        Near = "near",
        InDomain = "in_domain",
        SubDomain = "sub_domain",
    }
);

name_list!(
    /// The seven skills (section 4).
    Skill, "a skill" {
        Listen = "listen",
        Read = "read",
        ReadAloud = "read_aloud",
        Speak = "speak",
        Write = "write",
        Assemble = "assemble",
        /// The tool skill for pinyin, which belongs to no family.
        Spell = "spell",
    }
);

name_list!(
    /// The three families of skills (section 4), in lowercase as files 02 and 08 write them.
    Family, "a family of skills" {
        Reading = "reading",
        Writing = "writing",
        Oral = "oral",
    }
);

name_list!(
    /// An attempt's context (section 6).
    Context, "an attempt's context" {
        Loop = "loop",
        Review = "review",
        Cold = "cold",
        Diagnosis = "diagnosis",
        Free = "free",
        Reading = "reading",
        Practice = "practice",
    }
);

name_list!(
    /// The kind of a capture (section 6).
    CaptureKind, "a kind of capture" {
        Strokes = "strokes",
        Audio = "audio",
    }
);

name_list!(
    /// What an answer given by hand was given with (section 5.6).
    Device, "a device" {
        Trackpad = "trackpad",
        Mouse = "mouse",
        Keys = "keys",
    }
);

name_list!(
    /// The kind of a profile (section 8.1).
    ProfileKind, "a kind of profile" {
        Learner = "learner",
        Guest = "guest",
        Simulated = "simulated",
    }
);

name_list!(
    /// The pace of a clip (section 1).
    Pace, "the pace of a clip" {
        Careful = "careful",
        Natural = "natural",
        Single = "single",
    }
);

impl EdgeKind {
    /// The six edges through which a node needs another, in the order of section 3's
    /// paragraph "What a node needs": the five of containment and then `form_of`.
    pub const NEEDS: &'static [EdgeKind] = &[
        Self::BuiltFrom,
        Self::SpelledWith,
        Self::SaidWith,
        Self::Uses,
        Self::MadeOf,
        Self::FormOf,
    ];

    /// The three containment edges, which indirect evidence follows (section 3).
    pub const CONTAINMENT: &'static [EdgeKind] =
        &[Self::BuiltFrom, Self::SpelledWith, Self::SaidWith];

    /// The kinds of node the edge may leave from and those it may arrive at, as the second
    /// column of section 3's table writes them.
    const fn ends(self) -> (&'static [NodeKind], &'static [NodeKind]) {
        use NodeKind::{Char, Comp, Concept, Domain, Pattern, Sound, Word};
        match self {
            Self::BuiltFrom => (&[Char], &[Char, Comp]),
            Self::FormOf => (&[Comp], &[Char]),
            Self::VariantOf => (&[Char], &[Char]),
            Self::SpelledWith => (&[Word], &[Char]),
            Self::SaidWith => (&[Word], &[Sound]),
            Self::Uses => (&[Pattern], &[Word]),
            Self::MadeOf => (&[Word], &[Word]),
            Self::Means => (&[Word, Char, Comp], &[Concept]),
            Self::KindOf | Self::Near => (&[Concept], &[Concept]),
            Self::InDomain => (&[Concept], &[Domain]),
            Self::SubDomain => (&[Domain], &[Domain]),
        }
    }

    /// The kinds of node the edge may leave from.
    #[must_use]
    pub const fn from_kinds(self) -> &'static [NodeKind] {
        self.ends().0
    }

    /// The kinds of node the edge may arrive at.
    #[must_use]
    pub const fn to_kinds(self) -> &'static [NodeKind] {
        self.ends().1
    }
}

impl Skill {
    /// The family of the skill, or none for `spell`.
    #[must_use]
    pub fn family(self) -> Option<Family> {
        Family::ALL
            .iter()
            .copied()
            .find(|family| family.skills().contains(&self))
    }
}

impl Family {
    /// The skills of the family, in the order of section 4's table of families.
    #[must_use]
    pub const fn skills(self) -> &'static [Skill] {
        match self {
            Self::Reading => &[Skill::Read, Skill::ReadAloud],
            Self::Writing => &[Skill::Write, Skill::Assemble],
            Self::Oral => &[Skill::Listen, Skill::Speak],
        }
    }
}

impl NodeKind {
    /// The most that a kind of node can track: the skills that its row of section 4's
    /// second table names, whatever the conditions, in the order of `Skill::ALL`. Which of
    /// them a given node tracks turns on its data (file 01).
    #[must_use]
    pub const fn skills(self) -> &'static [Skill] {
        use Skill::{Assemble, Listen, Read, ReadAloud, Speak, Spell, Write};
        match self {
            Self::Word => &[Listen, Read, ReadAloud, Speak, Write],
            Self::Char => &[Read, Write, Assemble],
            Self::Comp => &[Read, Write],
            Self::Sound => &[Listen, Speak, Spell],
            Self::Pattern => &[Listen, Read],
            Self::Concept | Self::Domain => &[],
        }
    }
}

/// How many tries a question allows (section 5.3).
pub const MAX_TRIES: u8 = 3;
