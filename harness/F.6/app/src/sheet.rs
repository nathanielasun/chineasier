//! The made-up sheet of 60,000 tiles, in the shape of the reply of `map_sheet("meanings")`
//! (file 08 section 3.2): `{ content_version, tiles, regions, spans }`.
//!
//! It is made by a rule with no chance in it, so that every run draws the same sheet: what
//! looks mixed comes from a fixed function of a tile's number (`mix`), never from a source of
//! chance. The lead's choices, from the brief of F.6:
//!
//! - 60,000 tiles, one to a cell, in the 60,000 cells nearest the middle: the 59,981 cells
//!   whose x² + y² is under 19,097, and of the 24 at exactly 19,097 the nineteen of smallest
//!   angle, the angle measured as section 4.3 measures it. The tiles are listed in the order
//!   a real sheet fills: nearest first, then by angle.
//! - Ninety regions, each a wedge of `span_min` (80 ticks), ten under each of nine parents
//!   of the top level. A tile's region is the wedge its cell lies in.
//! - One tile in twenty is a pattern. Of the words, one character for 1 in 10, two for 6 in
//!   10, three for 2 in 10, four for 1 in 10, exactly in each run of ten words. A pattern's
//!   `written` is two words by the same rule.
//! - The characters are the 8,105 from U+4E00 on, every one of them used.

use std::collections::HashSet;
use std::f64::consts::TAU;

use serde::Serialize;

/// The tiles of the sheet: `draw_max` (file 08 section 4.16).
pub const TILE_COUNT: usize = 60_000;
/// x² + y² under this holds 59,981 cells; equal to it, 24 cells.
const DISC: i32 = 19_097;
/// The cells taken at exactly `DISC`, those of smallest angle.
const EDGE_TAKEN: usize = 19;
/// A full turn, in ticks (file 08 section 2.1).
const TICKS: f64 = 7_200.0;
/// The least width of a span, in ticks (file 08 section 4.16).
const SPAN_MIN: u32 = 80;
const PARENTS: usize = 9;
const CHILDREN: usize = 10;
/// The count of the national list of characters in common use.
pub const CHARACTERS: u32 = 8_105;
pub const FIRST_CHARACTER: u32 = 0x4E00;
/// The characters of a word are taken in this stride through the list, which is prime to
/// its length, so that the first 8,105 characters placed are all different.
const STRIDE: u32 = 4_999;
/// The lengths of ten words in a row: one of one character, six of two, two of three, one
/// of four.
const LENGTHS: [usize; 10] = [1, 2, 2, 2, 2, 2, 2, 3, 3, 4];
/// The marks of a region (file 08 section 4.16, `mark_count`).
const MARK_COUNT: usize = 3;

#[derive(Serialize)]
pub struct Sheet {
    pub content_version: String,
    pub tiles: Vec<Tile>,
    pub regions: Vec<Region>,
    pub spans: Vec<Span>,
}

#[derive(Serialize)]
pub struct Tile {
    pub node: String,
    pub kind: Kind,
    pub x: i32,
    pub y: i32,
    pub region: String,
    pub written: Written,
    pub technical: bool,
}

#[derive(Serialize, Clone, Copy, PartialEq, Eq)]
#[serde(rename_all = "lowercase")]
pub enum Kind {
    Word,
    Pattern,
}

/// A word's written form, or for a pattern the written forms of the words it uses.
#[derive(Serialize)]
#[serde(untagged)]
pub enum Written {
    Word(String),
    Pattern(Vec<String>),
}

#[derive(Serialize)]
pub struct Region {
    pub region: String,
    pub parent: Option<String>,
    pub concept: Option<String>,
    pub category: Option<String>,
    pub marks: Vec<Mark>,
    pub x: i32,
    pub y: i32,
}

#[derive(Serialize)]
pub struct Mark {
    pub word: String,
    pub asset: String,
}

#[derive(Serialize)]
pub struct Span {
    pub region: String,
    pub from: u32,
    pub to: u32,
    pub inner: i32,
}

/// The fixed function that stands in for chance: splitmix64's finalizer.
fn mix(value: u64) -> u64 {
    let mut z = value.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    z ^ (z >> 31)
}

/// A cell's angle in ticks, clockwise from straight up, as file 08 section 4.3 has it: the
/// eight directions along the axes and the diagonals exactly, and `atan2(x, -y)` for the
/// rest. The cell 0, 0 has the angle 0.
pub fn angle_ticks(x: i32, y: i32) -> f64 {
    match (x.signum(), y.signum()) {
        (0, 0) | (0, -1) => return 0.0,
        (1, 0) => return 1_800.0,
        (0, 1) => return 3_600.0,
        (-1, 0) => return 5_400.0,
        _ => {}
    }
    if x.abs() == y.abs() {
        return match (x > 0, y > 0) {
            (true, false) => 900.0,
            (true, true) => 2_700.0,
            (false, true) => 4_500.0,
            (false, false) => 6_300.0,
        };
    }
    let ticks = f64::from(x).atan2(-f64::from(y)) / TAU * TICKS;
    if ticks < 0.0 { ticks + TICKS } else { ticks }
}

/// The 60,000 cells, nearest the middle first and then by angle.
fn cells() -> Vec<(i32, i32)> {
    let reach = 139;
    let mut inside = Vec::with_capacity(TILE_COUNT);
    let mut edge = Vec::new();
    for y in -reach..=reach {
        for x in -reach..=reach {
            let distance = x * x + y * y;
            if distance < DISC {
                inside.push((x, y));
            } else if distance == DISC {
                edge.push((x, y));
            }
        }
    }
    edge.sort_by(|a, b| angle_ticks(a.0, a.1).total_cmp(&angle_ticks(b.0, b.1)));
    inside.extend(edge.into_iter().take(EDGE_TAKEN));
    inside.sort_by(|a, b| {
        (a.0 * a.0 + a.1 * a.1)
            .cmp(&(b.0 * b.0 + b.1 * b.1))
            .then(angle_ticks(a.0, a.1).total_cmp(&angle_ticks(b.0, b.1)))
    });
    inside
}

/// The wedge of the lowest level that a cell lies in, from 0 to 89.
pub fn leaf_of(x: i32, y: i32) -> usize {
    let index = (angle_ticks(x, y) / f64::from(SPAN_MIN)).floor();
    // The angle is under 7,200, so the index is under 90; the cast keeps a whole number.
    (index as usize).min(PARENTS * CHILDREN - 1)
}

fn leaf_code(leaf: usize) -> String {
    format!("r{:04}", PARENTS + 1 + leaf)
}

fn parent_code(parent: usize) -> String {
    format!("r{:04}", parent + 1)
}

/// Makes the words, one after another, by the rule of the module's head.
struct Words {
    /// Words made so far, of tiles and of patterns alike.
    count: u64,
    /// Characters placed so far.
    characters: u32,
}

impl Words {
    fn next(&mut self) -> Vec<u32> {
        let block = self.count / 10;
        let place = (self.count % 10) as usize;
        let turn = (mix(block ^ 0x5745_4F52) % 10) as usize;
        let length = LENGTHS[(place + turn) % 10];
        self.count += 1;
        (0..length)
            .map(|_| {
                let character = (self.characters % CHARACTERS) * STRIDE % CHARACTERS;
                self.characters += 1;
                character
            })
            .collect()
    }
}

fn written(characters: &[u32]) -> String {
    characters
        .iter()
        .map(|&c| char::from_u32(FIRST_CHARACTER + c).expect("a character of the block"))
        .collect()
}

/// A made-up reading: two letters and a tone's digit for each character, and another
/// reading where the same written form was given one already, as for 长.
fn reading(characters: &[u32], variant: u32) -> String {
    let mut out = String::with_capacity(characters.len() * 3);
    for &c in characters {
        let n = (c + variant * 2_203) % 3_380;
        out.push(char::from(b'a' + (n / 130) as u8));
        out.push(char::from(b'a' + (n / 5 % 26) as u8));
        out.push(char::from(b'1' + (n % 5) as u8));
    }
    out
}

/// The cell, among `cells`, nearest the mean of them, and the first of several such: where a
/// region's mark stands (file 08 section 4.2).
fn mark_cell(cells: &[(i32, i32)]) -> (i32, i32) {
    let n = cells.len().max(1) as f64;
    let mx = cells.iter().map(|c| f64::from(c.0)).sum::<f64>() / n;
    let my = cells.iter().map(|c| f64::from(c.1)).sum::<f64>() / n;
    let mut best = (0, 0);
    let mut best_distance = f64::INFINITY;
    for &(x, y) in cells {
        let distance = (f64::from(x) - mx).powi(2) + (f64::from(y) - my).powi(2);
        if distance < best_distance {
            best_distance = distance;
            best = (x, y);
        }
    }
    best
}

fn asset_of(seed: u64) -> String {
    format!("{:016x}", mix(seed ^ 0x4153_5345_5400_0000))
}

impl Sheet {
    /// Works the sheet out, the same each time.
    pub fn made_up() -> Self {
        let cells = cells();
        assert_eq!(cells.len(), TILE_COUNT);
        let mut words = Words {
            count: 0,
            characters: 0,
        };
        let mut nodes = HashSet::with_capacity(TILE_COUNT);
        let mut tiles = Vec::with_capacity(TILE_COUNT);
        let mut patterns = 0;
        for (index, &(x, y)) in cells.iter().enumerate() {
            let leaf = leaf_of(x, y);
            let (node, kind, text) = if index % 20 == 19 {
                patterns += 1;
                let first = written(&words.next());
                let second = written(&words.next());
                (
                    format!("pattern:g{patterns:04}"),
                    Kind::Pattern,
                    Written::Pattern(vec![first, second]),
                )
            } else {
                let characters = words.next();
                let form = written(&characters);
                let mut variant = 0;
                let node = loop {
                    let node = format!("word:{form}:{}", reading(&characters, variant));
                    if !nodes.contains(&node) {
                        break node;
                    }
                    variant += 1;
                };
                (node, Kind::Word, Written::Word(form))
            };
            nodes.insert(node.clone());
            tiles.push(Tile {
                node,
                kind,
                x,
                y,
                region: leaf_code(leaf),
                written: text,
                technical: false,
            });
        }

        let mut by_leaf: Vec<Vec<usize>> = vec![Vec::new(); PARENTS * CHILDREN];
        for (index, tile) in tiles.iter().enumerate() {
            by_leaf[leaf_of(tile.x, tile.y)].push(index);
        }
        let region_of = |code: String, parent: Option<String>, number: usize, members: &[usize]| {
            let cells: Vec<(i32, i32)> =
                members.iter().map(|&i| (tiles[i].x, tiles[i].y)).collect();
            let (x, y) = mark_cell(&cells);
            let marks = members
                .iter()
                .filter(|&&i| tiles[i].kind == Kind::Word)
                .take(MARK_COUNT)
                .map(|&i| Mark {
                    word: tiles[i].node.clone(),
                    asset: asset_of(i as u64),
                })
                .collect();
            Region {
                region: code,
                parent,
                concept: Some(format!("concept:c{number:06}")),
                category: None,
                marks,
                x,
                y,
            }
        };
        let mut regions = Vec::with_capacity(PARENTS * (CHILDREN + 1));
        let mut spans = Vec::with_capacity(PARENTS * (CHILDREN + 1));
        for parent in 0..PARENTS {
            let mut members: Vec<usize> = by_leaf[parent * CHILDREN..(parent + 1) * CHILDREN]
                .iter()
                .flatten()
                .copied()
                .collect();
            members.sort_unstable();
            regions.push(region_of(parent_code(parent), None, parent + 1, &members));
            let width = SPAN_MIN * CHILDREN as u32;
            spans.push(Span {
                region: parent_code(parent),
                from: width * parent as u32,
                to: width * (parent as u32 + 1),
                inner: 0,
            });
        }
        for (leaf, members) in by_leaf.iter().enumerate() {
            regions.push(region_of(
                leaf_code(leaf),
                Some(parent_code(leaf / CHILDREN)),
                PARENTS + 1 + leaf,
                members,
            ));
            spans.push(Span {
                region: leaf_code(leaf),
                from: SPAN_MIN * leaf as u32,
                to: SPAN_MIN * (leaf as u32 + 1),
                inner: 0,
            });
        }

        // The build's identifier is twelve hex digits (file 01): here, of FNV-1a over the IDs.
        let mut hash: u64 = 0xCBF2_9CE4_8422_2325;
        for tile in &tiles {
            for byte in tile.node.bytes().chain([0]) {
                hash = (hash ^ u64::from(byte)).wrapping_mul(0x0100_0000_01B3);
            }
        }
        Self {
            content_version: format!("{hash:016x}")[..12].to_owned(),
            tiles,
            regions,
            spans,
        }
    }

    /// The reply as JSON, as Tauri's reply of a command would carry it.
    pub fn to_json(&self) -> String {
        serde_json::to_string(self).expect("the sheet is plain data")
    }

    /// The reply as bytes, the fallback of file 08 section 7: the tiles in columns, their
    /// text in one block, and the regions and spans as JSON. `page/reply.js` reads it into
    /// the same object as the JSON reply. All numbers are little-endian, and each column
    /// starts on a multiple of four bytes.
    ///
    /// ```text
    /// "F6S1", u32 meta bytes, u32 text bytes, u32 tiles (n), u32 references (r)
    /// meta: { content_version, regions, spans } as UTF-8 JSON, padded
    /// text: every node and written form, UTF-8, padded; offsets count UTF-16 units
    /// u32[n] node offset, u32[n] first reference, u32[r] reference offset
    /// u16[n] node length, i16[n] x, i16[n] y, u16[n] region (index into meta.regions)
    /// u16[r] reference length, padded
    /// u8[n] references (1 for a word), u8[n] kind (0 word, 1 pattern), u8[n] technical
    /// ```
    ///
    /// A word's written form is its one reference, which points into its node.
    pub fn to_bytes(&self) -> Vec<u8> {
        #[derive(Serialize)]
        struct Meta<'a> {
            content_version: &'a str,
            regions: &'a [Region],
            spans: &'a [Span],
        }
        let meta = serde_json::to_vec(&Meta {
            content_version: &self.content_version,
            regions: &self.regions,
            spans: &self.spans,
        })
        .expect("plain data");
        let index: std::collections::HashMap<&str, u16> = self
            .regions
            .iter()
            .enumerate()
            .map(|(i, r)| (r.region.as_str(), i as u16))
            .collect();
        let region_index = |code: &str| index[code];
        let n = self.tiles.len();
        let mut text = String::new();
        let mut units: u32 = 0;
        let mut push = |s: &str, text: &mut String| -> (u32, u16) {
            let start = units;
            let length = s.encode_utf16().count();
            text.push_str(s);
            units += length as u32;
            (start, length as u16)
        };
        let mut node_off = Vec::with_capacity(n);
        let mut node_len = Vec::with_capacity(n);
        let mut first_ref = Vec::with_capacity(n);
        let mut ref_count = Vec::with_capacity(n);
        let mut ref_off = Vec::new();
        let mut ref_len = Vec::new();
        for tile in &self.tiles {
            let (offset, length) = push(&tile.node, &mut text);
            node_off.push(offset);
            node_len.push(length);
            first_ref.push(ref_off.len() as u32);
            match &tile.written {
                Written::Word(form) => {
                    // "word:" is five units, and the form follows it.
                    ref_off.push(offset + 5);
                    ref_len.push(form.encode_utf16().count() as u16);
                    ref_count.push(1u8);
                }
                Written::Pattern(forms) => {
                    for form in forms {
                        let (o, l) = push(form, &mut text);
                        ref_off.push(o);
                        ref_len.push(l);
                    }
                    ref_count.push(forms.len() as u8);
                }
            }
        }
        let r = ref_off.len();
        let mut out = Vec::with_capacity(20 + meta.len() + text.len() + n * 19 + r * 6 + 16);
        out.extend_from_slice(b"F6S1");
        for value in [meta.len(), text.len(), n, r] {
            out.extend_from_slice(&(value as u32).to_le_bytes());
        }
        let pad = |out: &mut Vec<u8>| {
            while !out.len().is_multiple_of(4) {
                out.push(0);
            }
        };
        out.extend_from_slice(&meta);
        pad(&mut out);
        out.extend_from_slice(text.as_bytes());
        pad(&mut out);
        for column in [&node_off, &first_ref, &ref_off] {
            for value in column {
                out.extend_from_slice(&value.to_le_bytes());
            }
        }
        for value in &node_len {
            out.extend_from_slice(&value.to_le_bytes());
        }
        for tile in &self.tiles {
            out.extend_from_slice(&(tile.x as i16).to_le_bytes());
        }
        for tile in &self.tiles {
            out.extend_from_slice(&(tile.y as i16).to_le_bytes());
        }
        for tile in &self.tiles {
            out.extend_from_slice(&region_index(&tile.region).to_le_bytes());
        }
        for value in &ref_len {
            out.extend_from_slice(&value.to_le_bytes());
        }
        pad(&mut out);
        out.extend_from_slice(&ref_count);
        out.extend(self.tiles.iter().map(|t| u8::from(t.kind == Kind::Pattern)));
        out.extend(self.tiles.iter().map(|t| u8::from(t.technical)));
        out
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn the_sheet_is_the_one_the_brief_describes() {
        let sheet = Sheet::made_up();
        assert_eq!(sheet.tiles.len(), TILE_COUNT);
        let cells: HashSet<(i32, i32)> = sheet.tiles.iter().map(|t| (t.x, t.y)).collect();
        assert_eq!(cells.len(), TILE_COUNT);
        let edge = sheet
            .tiles
            .iter()
            .filter(|t| t.x * t.x + t.y * t.y == DISC)
            .count();
        assert_eq!(edge, EDGE_TAKEN);
        assert!(sheet.tiles.iter().all(|t| t.x * t.x + t.y * t.y <= DISC));
        let patterns = sheet
            .tiles
            .iter()
            .filter(|t| t.kind == Kind::Pattern)
            .count();
        assert_eq!(patterns, TILE_COUNT / 20);
        let nodes: HashSet<&str> = sheet.tiles.iter().map(|t| t.node.as_str()).collect();
        assert_eq!(nodes.len(), TILE_COUNT);
        let mut used = HashSet::new();
        for tile in &sheet.tiles {
            match &tile.written {
                Written::Word(w) => used.extend(w.chars()),
                Written::Pattern(ws) => ws.iter().for_each(|w| used.extend(w.chars())),
            }
        }
        assert_eq!(used.len(), CHARACTERS as usize);
        assert_eq!(sheet.regions.len(), PARENTS * (CHILDREN + 1));
        assert_eq!(sheet.spans.len(), sheet.regions.len());
    }

    #[test]
    fn the_angles_are_those_of_section_4_3() {
        assert_eq!(angle_ticks(0, -3), 0.0);
        assert_eq!(angle_ticks(2, -2), 900.0);
        assert_eq!(angle_ticks(4, 0), 1_800.0);
        assert_eq!(angle_ticks(-1, 1), 4_500.0);
        assert_eq!(angle_ticks(-5, -5), 6_300.0);
        assert!((angle_ticks(1, -2) - 7_200.0 * (0.5f64.atan() / TAU)).abs() < 1e-9);
        assert!(angle_ticks(-1, -2) > 6_300.0);
    }
}
