//! The three made-up sheets of the meanings sheet, `day`, `mid` and `full`, each in the shape
//! of the reply of `map_sheet` (file 08 section 3.2): `{ content_version, tiles, regions, spans,
//! lanes, threads }`.
//!
//! Each is made in Rust when the harness starts, by a rule with no chance in it, so that every
//! run makes the same sheet: its vocabulary (`words.rs`), placed by file 08 sections 4.3 and 4.4
//! (`place.rs`), with the threads of section 4.18 and each marked region's mark on the tile that
//! section 4.2 names. `day` is the first day, 667 tiles; `mid` is grown to 13,000 tiles, the
//! trial's sheet; `full` to 60,000, `draw_max`, with its pool widened from its build to 20,000
//! on (the plan of round five, section 6).
//!
//! `--sheets-out DIR` writes each as `DIR/<name>.json` (`Made::file`), whose `reply` is exactly
//! what `map_sheet` returns as JSON for it, and the tests of statement 10 read those files.

use std::collections::{BTreeMap, HashMap, HashSet};
use std::time::Instant;

use serde::Serialize;

use crate::place::{
    LANE, LANE_ROOM, Order, Placement, REGION_MIN, Region, SLICE_RAISE, SPAN_MIN, TOP_SPAN_MIN,
    TURN,
};
use crate::words::{self, GAP, Item, PATTERN_MAX, REST, SEED, Vocabulary};

/// File 08 section 4.16.
pub const STITCH_MAX: i64 = 5;
pub const MARK_COUNT: usize = 3;

/// The three sheets, by name, with the tiles after each of their builds (the first day's count
/// is the vocabulary's own).
pub const SHEETS: [(&str, &[usize]); 3] = [
    ("day", &[0]),
    ("mid", &[0, 1_400, 2_800, 5_600, 9_000, 13_000]),
    (
        "full",
        &[
            0, 1_400, 2_800, 5_600, 9_000, 13_000, 20_000, 30_000, 45_000, 60_000,
        ],
    ),
];

/// The face's `covered.txt` as `face.py` wrote it, and its digest as `face.txt` gives it.
pub struct Covered {
    pub codes: Vec<u32>,
    pub sha256: String,
}

impl Covered {
    /// Reads `covered.txt` and `face.txt` from the folder of the prepared face, where both are.
    pub fn read(folder: &std::path::Path) -> Option<Self> {
        let codes = std::fs::read_to_string(folder.join("covered.txt")).ok()?;
        let note = std::fs::read_to_string(folder.join("face.txt")).ok()?;
        let codes = codes
            .lines()
            .filter_map(|line| u32::from_str_radix(line.trim().strip_prefix("U+")?, 16).ok())
            .collect();
        let sha256 = note
            .lines()
            .find_map(|line| line.strip_prefix("covered_sha256="))?
            .trim()
            .to_owned();
        Some(Self { codes, sha256 })
    }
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
pub struct Tile {
    pub node: String,
    pub kind: Kind,
    pub ord: u32,
    pub i: i32,
    pub j: i32,
    pub w: i32,
    pub region: String,
    pub written: Written,
    /// The ID of the character that stands in each slot, or null for a gap.
    pub slots: Vec<Option<String>>,
    pub technical: bool,
}

#[derive(Serialize, Clone)]
pub struct Mark {
    pub word: String,
    pub asset: String,
}

#[derive(Serialize)]
pub struct RegionRow {
    pub region: String,
    pub parent: Option<String>,
    pub concept: Option<String>,
    pub category: Option<String>,
    pub marks: Vec<Mark>,
    /// The centre of the tile on which the mark stands, in units; null where it has no mark.
    pub x: Option<f64>,
    pub y: Option<f64>,
}

#[derive(Serialize)]
pub struct Span {
    pub region: String,
    pub from: u32,
    pub to: u32,
    pub inner: i64,
}

#[derive(Serialize)]
pub struct LaneRow {
    pub tick: u32,
    pub begins: i64,
}

#[derive(Serialize)]
pub struct Thread {
    pub a: String,
    pub b: String,
    pub slot_a: u32,
    pub slot_b: u32,
    pub stitch: bool,
}

/// The reply of `map_sheet` for one sheet, in the shape of file 08 section 3.2.
#[derive(Serialize)]
pub struct Reply {
    pub content_version: String,
    pub tiles: Vec<Tile>,
    pub regions: Vec<RegionRow>,
    pub spans: Vec<Span>,
    pub lanes: Vec<LaneRow>,
    pub threads: Vec<Thread>,
}

/// The values of file 08 section 4.16 that the placement used, and how the words were made.
#[derive(Serialize)]
pub struct Settings {
    pub region_min: usize,
    pub span_min: u32,
    pub top_span_min: u32,
    pub lane: f64,
    pub slice_raise: u64,
    pub pattern_max: usize,
    pub stitch_max: i64,
    pub lane_room: f64,
    pub mark_count: usize,
    pub seed: u32,
    pub builds: Vec<usize>,
    pub pool: usize,
    pub widened_from: Option<u32>,
    pub covered_sha256: Option<String>,
}

/// The counts of the `sheet` line of a session (harness/F.6/SESSION.md), by its names.
#[derive(Serialize, Clone)]
pub struct Counts {
    pub tiles: usize,
    pub chars: usize,
    pub distinct: usize,
    pub squares: usize,
    pub threads: usize,
    pub stitches: usize,
    pub marks: usize,
    pub regions: usize,
    pub lanes: usize,
    /// The greatest distance from the middle to a corner of a block, in units, to a tenth.
    pub reach: f64,
    pub pool: usize,
    pub family_max: usize,
    pub family_near: usize,
}

/// The harness's own counts of faults, each 0 for a sheet placed without fault.
#[derive(Serialize, Clone)]
pub struct Checks {
    /// Tiles that share a step with a tile placed before them.
    pub overlaps: usize,
    /// Tiles with no step that is their region's own, by the spans of their build.
    pub no_own_step: usize,
    /// Tiles that lie in a lane, by 4.3's test.
    pub in_lane: usize,
    /// Spans out of their order: a sub-region that does not begin where the last ended, is
    /// narrower than `span_min` or nearer than its parent's `inner`; a free arc that is not
    /// where the sub-regions end; or a top level that does not cover the turn.
    pub span_faults: usize,
    /// Words for which no block was found.
    pub unplaced: usize,
}

impl Checks {
    pub fn sum(&self) -> usize {
        self.overlaps + self.no_own_step + self.in_lane + self.span_faults + self.unplaced
    }
}

/// One made-up sheet, with what `--sheets-out` writes beside its reply.
pub struct Made {
    pub name: &'static str,
    pub reply: Reply,
    pub settings: Settings,
    pub tile_build: Vec<u32>,
    pub region_build: BTreeMap<String, u32>,
    pub counts: Counts,
    pub checks: Checks,
    /// The time Rust took to make it, from the words to the counts, in ms.
    pub make_ms: f64,
}

/// A made-up reading of a character: an initial, a final and a tone's digit, as file 00's IDs
/// write a syllable. What it says does not matter; the written forms are all different, so the
/// IDs are too.
fn reading(c: char) -> String {
    const INITIALS: [&str; 21] = [
        "b", "p", "m", "f", "d", "t", "n", "l", "g", "k", "h", "j", "q", "x", "zh", "ch", "sh",
        "r", "z", "c", "s",
    ];
    const FINALS: [&str; 16] = [
        "a", "o", "e", "ai", "ei", "ao", "ou", "an", "en", "ang", "eng", "ong", "i", "u", "ian",
        "ing",
    ];
    let n = u32::from(c);
    let mixed = n.wrapping_mul(2_654_435_761) >> 7;
    format!(
        "{}{}{}",
        INITIALS[(mixed % 21) as usize],
        FINALS[(mixed / 21 % 16) as usize],
        mixed / 336 % 5 + 1
    )
}

/// The IDs of a vocabulary's items, of file 00's forms: `word:` with the written form and its
/// reading, and `pattern:g` with a number of four digits, in the order of the lists.
pub fn ids(items: &[Item]) -> Vec<String> {
    let mut patterns = 0;
    items
        .iter()
        .map(|item| {
            if item.pattern {
                patterns += 1;
                format!("pattern:g{patterns:04}")
            } else {
                let reading: String = item.text.chars().map(reading).collect();
                format!("word:{}:{reading}", item.text)
            }
        })
        .collect()
}

fn code(number: u32) -> String {
    format!("r{number:04}")
}

/// A thread as found: `(a, b, slot_a, slot_b, squared length)`, `a` the later tile by `ord`.
type Found = (usize, usize, u32, u32, i64);

/// The threads of file 08 section 4.18, over the rows in the order of `ord`: for each character
/// a tile is written with, taken at its first slot, a thread to the nearest tile before it
/// written with the same character, nearest between the centres of the two slots, and of two
/// equally near the one with the smaller `ord`. Returns them, and the families' sizes.
fn threads(rows: &[(i32, i32, &[char])]) -> (Vec<Found>, Vec<usize>) {
    let mut families: HashMap<char, Vec<(usize, u32)>> = HashMap::new();
    let mut out = Vec::new();
    for (t, &(i, j, slots)) in rows.iter().enumerate() {
        let mut firsts: Vec<(char, u32)> = Vec::new();
        for (s, &c) in slots.iter().enumerate() {
            if c != GAP && !firsts.iter().any(|&(f, _)| f == c) {
                firsts.push((c, s as u32));
            }
        }
        for &(c, s) in &firsts {
            let family = families.entry(c).or_default();
            let mut best: Option<(i64, usize, u32)> = None;
            for &(o, so) in family.iter() {
                let (oi, oj, _) = rows[o];
                let dx = i64::from(i + s as i32) - i64::from(oi + so as i32);
                let dy = 2 * i64::from(j - oj);
                let d = dx * dx + dy * dy;
                if best.is_none_or(|(b, _, _)| d < b) {
                    best = Some((d, o, so));
                }
            }
            if let Some((d, o, so)) = best {
                out.push((t, o, s, so, d));
            }
            family.push((t, s));
        }
    }
    let sizes = families.values().map(Vec::len).collect();
    (out, sizes)
}

/// Makes one sheet: its vocabulary to the counts given, placed build by build, with its
/// threads, marks, counts and checks.
pub fn make(name: &'static str, counts: &[usize], covered: Option<&Covered>) -> Made {
    make_in(name, counts, covered, Order::Text)
}

fn make_in(name: &'static str, counts: &[usize], covered: Option<&Covered>, order: Order) -> Made {
    let started = Instant::now();
    let vocabulary = words::make(counts, covered.map(|c| c.codes.as_slice()));
    let ids = ids(&vocabulary.items);
    let placement = Placement::run(&vocabulary, &ids, order);
    let mut made = assemble(name, &vocabulary, &ids, &placement, covered);
    made.make_ms = started.elapsed().as_secs_f64() * 1_000.0;
    made
}

fn assemble(
    name: &'static str,
    vocabulary: &Vocabulary,
    ids: &[String],
    placement: &Placement<'_>,
    covered: Option<&Covered>,
) -> Made {
    let items = &vocabulary.items;
    let regions = &placement.regions;
    let rows = &placement.rows;

    // The tiles, in the order of `ord`.
    let tiles: Vec<Tile> = rows
        .iter()
        .enumerate()
        .map(|(ord, row)| {
            let item = &items[row.item];
            Tile {
                node: ids[row.item].clone(),
                kind: if item.pattern {
                    Kind::Pattern
                } else {
                    Kind::Word
                },
                ord: ord as u32,
                i: row.i,
                j: row.j,
                w: row.w,
                region: code(regions[row.region].code),
                written: if item.pattern {
                    Written::Pattern(item.used.clone())
                } else {
                    Written::Word(item.text.clone())
                },
                slots: item
                    .slots
                    .iter()
                    .map(|&c| (c != GAP).then(|| format!("char:{c}")))
                    .collect(),
                technical: false,
            }
        })
        .collect();

    // The threads of 4.18.
    let shapes: Vec<(i32, i32, &[char])> = rows
        .iter()
        .map(|row| (row.i, row.j, items[row.item].slots.as_slice()))
        .collect();
    let (found, families) = threads(&shapes);
    let threads: Vec<Thread> = found
        .iter()
        .map(|&(a, b, slot_a, slot_b, d)| Thread {
            a: ids[rows[a].item].clone(),
            b: ids[rows[b].item].clone(),
            slot_a,
            slot_b,
            stitch: d <= STITCH_MAX,
        })
        .collect();

    // The regions, by code, each with its mark (4.2).
    let mut by_code: Vec<usize> = (0..regions.len()).collect();
    by_code.sort_by_key(|&r| regions[r].code);
    let mut members: Vec<Vec<usize>> = vec![Vec::new(); regions.len()];
    for (t, row) in rows.iter().enumerate() {
        let mut at = Some(row.region);
        while let Some(r) = at {
            members[r].push(t);
            at = regions[r].parent;
        }
    }
    let region_rows: Vec<RegionRow> = by_code
        .iter()
        .map(|&r| region_row(regions, r, &members[r], rows, items, ids))
        .collect();
    let spans: Vec<Span> = by_code
        .iter()
        .map(|&r| Span {
            region: code(regions[r].code),
            from: regions[r].from,
            to: regions[r].to,
            inner: regions[r].inner,
        })
        .collect();
    let lanes: Vec<LaneRow> = placement
        .lanes
        .iter()
        .map(|lane| LaneRow {
            tick: lane.tick,
            begins: lane.begins,
        })
        .collect();

    // The build's identifier is twelve hex digits (file 01): here, of FNV-1a over the tiles'
    // IDs and places, so that each sheet has its own.
    let mut hash: u64 = 0xCBF2_9CE4_8422_2325;
    for tile in &tiles {
        let place = format!("{}:{}:{}:{}", tile.node, tile.i, tile.j, tile.w);
        for byte in place.bytes().chain([0]) {
            hash = (hash ^ u64::from(byte)).wrapping_mul(0x0100_0000_01B3);
        }
    }
    let reply = Reply {
        content_version: format!("{hash:016x}")[..12].to_owned(),
        tiles,
        regions: region_rows,
        spans,
        lanes,
        threads,
    };

    let counts = counts_of(&reply, &families, vocabulary.pool);
    let checks = checks_of(placement);
    let widened = vocabulary.widened_from.is_some();
    Made {
        name,
        settings: Settings {
            region_min: REGION_MIN,
            span_min: SPAN_MIN,
            top_span_min: TOP_SPAN_MIN,
            lane: LANE,
            slice_raise: SLICE_RAISE,
            pattern_max: PATTERN_MAX,
            stitch_max: STITCH_MAX,
            lane_room: LANE_ROOM,
            mark_count: MARK_COUNT,
            seed: SEED,
            builds: vocabulary.builds.clone(),
            pool: vocabulary.pool,
            widened_from: vocabulary.widened_from,
            covered_sha256: covered.filter(|_| widened).map(|c| c.sha256.clone()),
        },
        tile_build: rows.iter().map(|row| row.build).collect(),
        region_build: regions.iter().map(|r| (code(r.code), r.build)).collect(),
        reply,
        counts,
        checks,
        make_ms: 0.0,
    }
}

/// A region's row: its parent, what it stands for, and its mark, which is the picture of its
/// commonest built word, sub-regions' included, by `zipf` and then by ID, standing on the
/// centre of its built tile nearest the mean of its built tiles' centres, and of several such
/// the first in the order of 4.3 (4.2). The harness has no pictures: a mark's asset is the
/// designer's stand-in picture of its region of the top level, and the regions under `rest`,
/// whose stand-in is none, have no mark. The grammar region's stand-in is the pattern sign.
fn region_row(
    regions: &[Region],
    r: usize,
    members: &[usize],
    rows: &[crate::place::Row],
    items: &[Item],
    ids: &[String],
) -> RegionRow {
    let region = &regions[r];
    let (concept, category) = match &region.anchor {
        crate::place::Anchor::Concept(code) => (Some(code.clone()), None),
        crate::place::Anchor::Category(value) => (None, Some(value.clone())),
        _ => (None, None),
    };
    let commonest = members
        .iter()
        .map(|&t| rows[t].item)
        .filter(|&n| !items[n].pattern)
        .min_by(|&a, &b| {
            items[b]
                .zipf
                .total_cmp(&items[a].zipf)
                .then_with(|| ids[a].cmp(&ids[b]))
        });
    let mut row = RegionRow {
        region: code(region.code),
        parent: region.parent.map(|p| code(regions[p].code)),
        concept,
        category,
        marks: Vec::new(),
        x: None,
        y: None,
    };
    let Some(word) = commonest else { return row };
    if region.top == REST {
        return row;
    }
    // Centres in half units, so that each is a whole number, and the mean times the count.
    let n = members.len() as i128;
    let centre = |t: usize| {
        let row = &rows[t];
        (i128::from(2 * row.i + row.w), i128::from(4 * row.j + 2))
    };
    let (sx, sy) = members.iter().fold((0, 0), |(x, y), &t| {
        let (cx, cy) = centre(t);
        (x + cx, y + cy)
    });
    let mut best: Option<(i128, usize)> = None;
    for &t in members {
        let (cx, cy) = centre(t);
        let d = (n * cx - sx).pow(2) + (n * cy - sy).pow(2);
        if best.is_none_or(|(b, _)| d < b) {
            best = Some((d, t));
        }
    }
    let (_, t) = best.expect("a region with a word has a tile");
    let (cx, cy) = centre(t);
    row.marks.push(Mark {
        word: ids[word].clone(),
        asset: format!("stand-in:{}", region.top),
    });
    row.x = Some(cx as f64 / 2.0);
    row.y = Some(cy as f64 / 2.0);
    row
}

fn counts_of(reply: &Reply, families: &[usize], pool: usize) -> Counts {
    let filled = |tile: &Tile| tile.slots.iter().filter(|s| s.is_some()).count();
    let distinct: HashSet<&str> = reply
        .tiles
        .iter()
        .flat_map(|tile| tile.slots.iter().flatten().map(String::as_str))
        .collect();
    let reach = reply
        .tiles
        .iter()
        .map(|tile| {
            let x = f64::from(tile.i.abs().max((tile.i + tile.w).abs()));
            let y = f64::from((2 * tile.j).abs().max((2 * tile.j + 2).abs()));
            x.hypot(y)
        })
        .fold(0.0, f64::max);
    let family_near = families
        .iter()
        .copied()
        .min_by_key(|&size| (size.abs_diff(100), size))
        .unwrap_or(0);
    Counts {
        tiles: reply.tiles.len(),
        chars: reply.tiles.iter().map(filled).sum(),
        distinct: distinct.len(),
        squares: reply
            .tiles
            .iter()
            .filter(|tile| tile.kind == Kind::Word && tile.slots.len() >= 2)
            .map(filled)
            .sum(),
        threads: reply.threads.len(),
        stitches: reply.threads.iter().filter(|t| t.stitch).count(),
        marks: reply.regions.iter().filter(|r| !r.marks.is_empty()).count(),
        regions: reply.regions.len(),
        lanes: reply.lanes.len(),
        reach: (reach * 10.0).round() / 10.0,
        pool,
        family_max: families.iter().copied().max().unwrap_or(0),
        family_near,
    }
}

/// The harness's own counts of faults, worked out again from the rows, the regions and the
/// lanes as they stand once every build is placed.
fn checks_of(placement: &Placement<'_>) -> Checks {
    let regions = &placement.regions;
    let mut held: HashSet<(i32, i32)> = HashSet::new();
    let mut checks = Checks {
        overlaps: 0,
        no_own_step: 0,
        in_lane: 0,
        span_faults: 0,
        unplaced: placement.unplaced.len(),
    };
    for row in &placement.rows {
        let mut shared = false;
        for s in 0..row.w {
            shared |= !held.insert((row.i + s, row.j));
        }
        checks.overlaps += usize::from(shared);
        let own = regions[row.region].build <= row.build
            && (0..row.w).any(|s| owns_at(regions, row.region, row.i + s, row.j, row.build));
        checks.no_own_step += usize::from(!own);
        checks.in_lane += usize::from(
            placement
                .lanes
                .iter()
                .any(|lane| lane.holds(row.i, row.j, row.w)),
        );
    }
    for region in regions {
        let mut at = region.from;
        for &k in &region.kids {
            let kid = &regions[k];
            if kid.from != at
                || kid.to <= kid.from
                || kid.inner < region.inner
                || kid.to - kid.from < SPAN_MIN
            {
                checks.span_faults += 1;
            }
            at = kid.to;
        }
        if at != region.free || region.free > region.to {
            checks.span_faults += 1;
        }
    }
    let mut at = 0;
    for &t in &placement.tops {
        if regions[t].from != at {
            checks.span_faults += 1;
        }
        at = regions[t].to;
    }
    if at != TURN {
        checks.span_faults += 1;
    }
    checks
}

/// Whether a step is the region's own among the regions of `build` and before.
fn owns_at(regions: &[Region], region: usize, i: i32, j: i32, build: u32) -> bool {
    let (sx, sy) = (4 * i64::from(i) + 2, 8 * i64::from(j) + 4);
    let (d, a) = (sx * sx + sy * sy, crate::place::ticks(sx, sy));
    let holds = |r: &Region| a >= f64::from(r.from) && a < f64::from(r.to) && d >= r.inner;
    let r = &regions[region];
    holds(r)
        && !r
            .kids
            .iter()
            .any(|&k| regions[k].build <= build && holds(&regions[k]))
}

impl Made {
    /// The reply as JSON, as `map_sheet` returns it.
    pub fn reply_json(&self) -> String {
        serde_json::to_string(&self.reply).expect("the sheet is plain data")
    }

    /// The reply as bytes, the fallback of file 08 section 7: the tiles and the threads in
    /// columns, their text in one block, and the regions, spans and lanes as JSON.
    /// `page/reply.js` reads it into the same object as the JSON reply. Every number is
    /// little-endian, and each group of columns starts on a multiple of four bytes.
    ///
    /// ```text
    /// "F6S2", then u32 each: meta bytes, text bytes, tiles (n), slots (s), written forms (r),
    ///   threads (t)
    /// meta: { content_version, regions, spans, lanes } as UTF-8 JSON, padded
    /// text: every node and every written form of a pattern, UTF-8, padded; an offset or a
    ///   length counts UTF-16 units of the text as decoded
    /// u32[n] node offset, u32[n] first slot, u32[n] first written form,
    /// u32[s] the code point of the character in the slot, 0 for a gap,
    /// u32[r] written form's offset, u32[t] thread's a, u32[t] thread's b (each a tile's ord)
    /// u16[n] node length, u16[r] written form's length, u16[n] region (index into
    ///   meta.regions), i16[n] i, i16[n] j, padded
    /// u8[n] w, u8[n] slots, u8[n] written forms, u8[n] kind (0 word, 1 pattern),
    ///   u8[n] technical, u8[t] slot_a, u8[t] slot_b, u8[t] stitch (0 or 1)
    /// ```
    ///
    /// A slot's ID is `char:` and its character. A word's written form is its one written form,
    /// which points into its node, after `word:`.
    pub fn to_bytes(&self) -> Vec<u8> {
        #[derive(Serialize)]
        struct Meta<'a> {
            content_version: &'a str,
            regions: &'a [RegionRow],
            spans: &'a [Span],
            lanes: &'a [LaneRow],
        }
        let reply = &self.reply;
        let meta = serde_json::to_vec(&Meta {
            content_version: &reply.content_version,
            regions: &reply.regions,
            spans: &reply.spans,
            lanes: &reply.lanes,
        })
        .expect("plain data");
        let region_index: HashMap<&str, u16> = reply
            .regions
            .iter()
            .enumerate()
            .map(|(i, r)| (r.region.as_str(), i as u16))
            .collect();
        let ord_of: HashMap<&str, u32> = reply
            .tiles
            .iter()
            .map(|tile| (tile.node.as_str(), tile.ord))
            .collect();
        let n = reply.tiles.len();
        let mut text = String::new();
        let mut units: u32 = 0;
        let mut push = |s: &str, text: &mut String| -> (u32, u16) {
            let start = units;
            let length = s.encode_utf16().count();
            text.push_str(s);
            units += length as u32;
            (start, length as u16)
        };
        let (mut node_off, mut node_len) = (Vec::with_capacity(n), Vec::with_capacity(n));
        let (mut first_slot, mut first_ref) = (Vec::with_capacity(n), Vec::with_capacity(n));
        let (mut slot_code, mut ref_off, mut ref_len) = (Vec::new(), Vec::new(), Vec::new());
        let (mut slot_count, mut ref_count) = (Vec::with_capacity(n), Vec::with_capacity(n));
        for tile in &reply.tiles {
            let (offset, length) = push(&tile.node, &mut text);
            node_off.push(offset);
            node_len.push(length);
            first_slot.push(slot_code.len() as u32);
            slot_count.push(tile.slots.len() as u8);
            for slot in &tile.slots {
                slot_code.push(
                    slot.as_deref()
                        .and_then(|id| id.chars().last())
                        .map_or(0, u32::from),
                );
            }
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
        let threads = &reply.threads;
        let t = threads.len();
        let mut out = Vec::with_capacity(28 + meta.len() + text.len() + n * 24 + t * 11);
        out.extend_from_slice(b"F6S2");
        for value in [meta.len(), text.len(), n, slot_code.len(), ref_off.len(), t] {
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
        let a: Vec<u32> = threads.iter().map(|th| ord_of[th.a.as_str()]).collect();
        let b: Vec<u32> = threads.iter().map(|th| ord_of[th.b.as_str()]).collect();
        for column in [
            &node_off,
            &first_slot,
            &first_ref,
            &slot_code,
            &ref_off,
            &a,
            &b,
        ] {
            for value in column {
                out.extend_from_slice(&value.to_le_bytes());
            }
        }
        for column in [&node_len, &ref_len] {
            for value in column {
                out.extend_from_slice(&value.to_le_bytes());
            }
        }
        for tile in &reply.tiles {
            out.extend_from_slice(&region_index[tile.region.as_str()].to_le_bytes());
        }
        for tile in &reply.tiles {
            out.extend_from_slice(&(tile.i as i16).to_le_bytes());
        }
        for tile in &reply.tiles {
            out.extend_from_slice(&(tile.j as i16).to_le_bytes());
        }
        pad(&mut out);
        out.extend(reply.tiles.iter().map(|tile| tile.w as u8));
        out.extend_from_slice(&slot_count);
        out.extend_from_slice(&ref_count);
        out.extend(
            reply
                .tiles
                .iter()
                .map(|tile| u8::from(tile.kind == Kind::Pattern)),
        );
        out.extend(reply.tiles.iter().map(|tile| u8::from(tile.technical)));
        out.extend(threads.iter().map(|th| th.slot_a as u8));
        out.extend(threads.iter().map(|th| th.slot_b as u8));
        out.extend(threads.iter().map(|th| u8::from(th.stitch)));
        out
    }

    /// The file that `--sheets-out` writes: `{ sheet, settings, reply, made, counts, checks }`.
    pub fn file(&self, reply_json: &str) -> String {
        #[derive(Serialize)]
        struct Built<'a> {
            tile_build: &'a [u32],
            region_build: &'a BTreeMap<String, u32>,
        }
        format!(
            "{{\"sheet\":{},\"settings\":{},\"reply\":{reply_json},\"made\":{},\"counts\":{},\"checks\":{}}}",
            json(&self.name),
            json(&self.settings),
            json(&Built {
                tile_build: &self.tile_build,
                region_build: &self.region_build,
            }),
            json(&self.counts),
            json(&self.checks),
        )
    }

    /// The `sheet` line of a session (harness/F.6/SESSION.md).
    pub fn line(&self) -> String {
        let c = &self.counts;
        format!(
            "sheet name={} tiles={} chars={} distinct={} squares={} threads={} stitches={} marks={} regions={} lanes={} reach={} pool={} family_max={} family_near={} faults={} make_ms={:.1} version={}",
            self.name,
            c.tiles,
            c.chars,
            c.distinct,
            c.squares,
            c.threads,
            c.stitches,
            c.marks,
            c.regions,
            c.lanes,
            c.reach,
            c.pool,
            c.family_max,
            c.family_near,
            self.checks.sum(),
            self.make_ms,
            self.reply.content_version
        )
    }
}

fn json<T: Serialize>(value: &T) -> String {
    serde_json::to_string(value).expect("plain data")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_thread_joins_the_nearest_earlier_tile_and_a_stitch_is_short() {
        // Three tiles of 好: one at the middle, one two rows down, one beside the first.
        let hao = ['好'];
        let rows: Vec<(i32, i32, &[char])> = vec![(0, 0, &hao), (0, 2, &hao), (2, 0, &hao)];
        let (found, sizes) = threads(&rows);
        assert_eq!(found, vec![(1, 0, 0, 0, 16), (2, 0, 0, 0, 4)]);
        assert_eq!(sizes, vec![3]);
    }

    /// In the mock's order of placing the port gives the trial's first day exactly, as the
    /// designer measured it: so the vocabulary, the division, the lanes, the search for a free
    /// block, the threads and the marks are the mock's.
    #[test]
    fn in_the_mocks_order_the_first_day_is_the_trials() {
        let made = make_in("day", &[0], None, Order::Mock);
        let c = &made.counts;
        assert_eq!(
            (c.tiles, c.regions, c.threads, c.stitches, c.marks, c.reach),
            (667, 29, 507, 41, 28, 48.8)
        );
        assert_eq!(made.checks.sum(), 0);
    }

    /// In the text's order the first day keeps its tiles, regions, threads and marks, and its
    /// placement has no fault.
    #[test]
    fn in_the_texts_order_the_first_day_has_no_fault() {
        let made = make("day", &[0], None);
        let c = &made.counts;
        assert_eq!((c.tiles, c.regions, c.threads, c.marks), (667, 29, 507, 28));
        assert_eq!(made.checks.sum(), 0);
        assert!(
            made.reply
                .tiles
                .iter()
                .enumerate()
                .all(|(n, t)| t.ord as usize == n)
        );
    }
}
