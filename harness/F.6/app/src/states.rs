//! The states of file 08 section 4.6 for a made-up sheet, which `map_states` returns in place
//! of file 02's `learner_confidence_map`: one entry for each tile's node and for each character
//! that a slot of the sheet holds, in the shape of that command's entries, `{ node, met, value,
//! inferred }`, with `frontier` beside it, since the harness has no `learner_frontier`.
//!
//! They are made up from a hash, with no chance in them: a tile's from its `ord`, with the share
//! of met tiles falling as `ord` grows, as a learner's would; a character's from the character.
//! Every state of 4.6 is on every sheet: met with a value, met and inferred, met with no value,
//! unmet, and unmet on the frontier. They decide only what is drawn, and no statement reads
//! them (the plan of round five, section 6).

use std::collections::BTreeSet;

use serde::Serialize;

use crate::sheet::Made;

#[derive(Serialize)]
pub struct State {
    pub node: String,
    pub met: bool,
    /// From 0 to 1; null for an unmet node and for a met one that the view has no value for.
    pub value: Option<f64>,
    pub inferred: bool,
    pub frontier: bool,
}

#[derive(Serialize)]
pub struct States {
    pub content_version: String,
    pub view: &'static str,
    pub nodes: Vec<State>,
}

/// The fixed function that stands in for chance: splitmix64's finalizer.
fn mix(value: u64) -> u64 {
    let mut z = value.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

fn share(h: u64) -> f64 {
    (h % 1_000_000) as f64 / 1_000_000.0
}

/// A met node's state: one in twenty inferred, one in twenty with no value, and the rest with
/// a value that leans lower the further out the node is (`lean`, from 0 to 1).
fn met(node: String, h: u64, lean: f64) -> State {
    let kind = (h >> 24) % 20;
    let spread = ((h >> 40) % 1_000) as f64 / 1_000.0 - 0.5;
    let value = (0.95 - 0.6 * lean + 0.6 * spread).clamp(0.0, 1.0);
    State {
        node,
        met: true,
        value: (kind != 1).then_some(value),
        inferred: kind == 0,
        frontier: false,
    }
}

fn unmet(node: String, frontier: bool) -> State {
    State {
        node,
        met: false,
        value: None,
        inferred: false,
        frontier,
    }
}

/// The states of every tile of the sheet, by `ord`, then of every character its slots hold, in
/// the order of their IDs.
pub fn of(sheet: &Made) -> States {
    let mut nodes = Vec::with_capacity(sheet.reply.tiles.len() + 5_000);
    let mut characters: BTreeSet<&str> = BTreeSet::new();
    for tile in &sheet.reply.tiles {
        let ord = f64::from(tile.ord);
        let h = mix(u64::from(tile.ord) ^ 0x5354_4154_4553);
        let met_share = 0.03 + 0.85 * (-ord / 4_000.0).exp();
        nodes.push(if share(h) < met_share {
            met(tile.node.clone(), h, (ord / 13_000.0).min(1.0))
        } else {
            unmet(tile.node.clone(), (h >> 32).is_multiple_of(25))
        });
        characters.extend(tile.slots.iter().flatten().map(String::as_str));
    }
    for character in characters {
        let code = character.chars().last().map_or(0, u32::from);
        let h = mix(u64::from(code) ^ 0x4348_4152);
        nodes.push(if share(h) < 0.6 {
            met(character.to_owned(), h, share(h >> 8))
        } else {
            unmet(character.to_owned(), false)
        });
    }
    States {
        content_version: sheet.reply.content_version.clone(),
        view: "combined",
        nodes,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Every state of 4.6 is on the first day's sheet, among its tiles and among its
    /// characters, and each node has one entry.
    #[test]
    fn every_state_is_on_the_first_day() {
        let made = crate::sheet::make("day", &[0], None);
        let states = of(&made);
        let tiles = made.reply.tiles.len();
        let (words, characters) = states.nodes.split_at(tiles);
        for part in [words, characters] {
            assert!(
                part.iter()
                    .any(|s| s.met && s.value.is_some() && !s.inferred)
            );
            assert!(part.iter().any(|s| s.met && s.inferred));
            assert!(part.iter().any(|s| s.met && s.value.is_none()));
            assert!(part.iter().any(|s| !s.met && !s.frontier));
        }
        assert!(words.iter().any(|s| !s.met && s.frontier));
        assert!(characters.iter().all(|s| s.node.starts_with("char:")));
        assert_eq!(characters.len(), made.counts.distinct);
    }
}
