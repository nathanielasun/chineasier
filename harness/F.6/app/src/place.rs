//! The placement of a made-up vocabulary on the meanings sheet, by file 08 sections 4.3 (the
//! first placement) and 4.4 (each later build), with the settings of its section 4.16.
//!
//! Every value that decides a place is a whole number: a step's centre and a block's are in
//! quarter units, a distance is a distance number (sixteen times the square of a distance in
//! units), and no angle is compared as a fraction but a step's against a span's whole ticks.
//! A span's shares are exact fractions until its boundaries are rounded down (4.3, step 5).
//!
//! What the made-up vocabulary cannot give, it stands in for: a word's `path` is its place in
//! file 01's tree, and an anchor is made up from it (`anchor_of`), so that the order of anchors,
//! which decides the order of sibling regions where no region has a vector (4.3) and the order
//! in which candidates take their slices (4.4), is the order in which the designer's mock-up
//! took its groups.
//!
//! Each build is placed as a run of `layout place` would place it, from what the earlier builds
//! left: the rows, the regions with their spans, and the lanes. Nothing else is kept from one
//! build to the next.

use std::cmp::Ordering;
use std::collections::HashMap;
use std::f64::consts::PI;

use crate::words::{GRAMMAR, Item, REST, Vocabulary};

/// Ticks to a full turn (file 08 section 2.1).
pub const TURN: u32 = 7_200;
/// File 08 section 4.16.
pub const REGION_MIN: usize = 8;
pub const SPAN_MIN: u32 = 80;
pub const TOP_SPAN_MIN: u32 = 300;
pub const LANE: f64 = 1.4;
pub const LANE_ROOM: f64 = 3.4;
pub const SLICE_RAISE: u64 = 4;
/// A corner this near a lane's edge is on the edge, and not inside the lane (4.3).
const LANE_EDGE: f64 = 1e-9;
/// A word for which no block is found within this many units of the middle is left unplaced
/// (4.3).
const GIVE_UP: f64 = 1_048_576.0;

/// What a region stands for, in the order of anchors of file 08 section 2.1: the concept codes,
/// then the grammar region, then the categories, then `rest`, each compared as text.
#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Anchor {
    Concept(String),
    Grammar,
    Category(String),
    Rest,
}

/// The names that the mock gives the groups under a region of the top level, and under them,
/// in the order of their text. A made-up concept code numbers a group by its place here, so
/// that the codes, compared as text, keep the mock's order of groups.
fn group_names() -> (Vec<String>, Vec<String>) {
    let mut second: Vec<String> = (1..10).map(|s| format!("s{s}")).collect();
    second.extend((2..=10).map(|b| format!("b{b}a")));
    second.sort();
    let mut third: Vec<String> = (2..=10).map(|b| format!("b{b}n")).collect();
    third.sort();
    (second, third)
}

/// The made-up anchor of the ancestor that `path` names. The grammar region's groups are pattern
/// categories, named by the mock's names; every other group stands for a concept, whose code
/// gives the region of the top level, the group under it and the group under that, each by its
/// place in `group_names`.
pub fn anchor_of(path: &[String]) -> Anchor {
    let top: usize = path[0]
        .parse()
        .expect("a region of the top level by its index");
    match (top, path.len()) {
        (GRAMMAR, 1) => Anchor::Grammar,
        (REST, 1) => Anchor::Rest,
        (GRAMMAR, _) => Anchor::Category(path[1..].join("/")),
        _ => {
            let (second, third) = group_names();
            let rank = |names: &[String], at: usize| {
                path.get(at).map_or(0, |name| {
                    1 + names
                        .iter()
                        .position(|n| n == name)
                        .expect("a group the mock names")
                })
            };
            Anchor::Concept(format!(
                "concept:c{:02}{:02}{:02}",
                top + 1,
                rank(&second, 1),
                rank(&third, 2)
            ))
        }
    }
}

pub struct Region {
    /// The ancestor it stands for, as the mock's path names it.
    pub path: Vec<String>,
    pub anchor: Anchor,
    pub parent: Option<usize>,
    pub top: usize,
    pub from: u32,
    pub to: u32,
    pub inner: i64,
    pub kids: Vec<usize>,
    /// Where its free arc begins: the end of its last sub-region, or its `from` (4.4).
    pub free: u32,
    /// The build that made it, 1 for the first placement.
    pub build: u32,
    /// Its code, `r` and four digits.
    pub code: u32,
}

/// A lane of file 08 section 4.3: the angle of its boundary, the distance number at which it
/// begins, and the sine and cosine of its angle rounded to twelve places.
pub struct Lane {
    pub tick: u32,
    pub begins: i64,
    sine: f64,
    cosine: f64,
}

/// A placed tile: a row of `layout.tsv`.
#[derive(Clone, Copy)]
pub struct Row {
    /// The word or pattern, by its place in the vocabulary.
    pub item: usize,
    pub i: i32,
    pub j: i32,
    pub w: i32,
    pub region: usize,
    pub build: u32,
}

/// The order in which a build's words and patterns are placed (4.3, "The order of placing").
#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Order {
    /// The text's: the grammar region's patterns by `syllabus_number`, each followed by the
    /// grammar words that stand with it, then its grammar words that no pattern uses, by ID;
    /// then every other word, the commonest first, then by ID.
    Text,
    /// The mock's: the grammar region's words and patterns in the order of its lists, then every
    /// other word, the commonest first, then in the order made. It is the order that made the
    /// trial's sheets; the harness places by the text's, and keeps this one for the test that
    /// shows the port gives the trial's first day.
    #[cfg_attr(not(test), allow(dead_code))]
    Mock,
}

/// The cells of the sheet that rows hold: by step, the row that holds it.
struct Held {
    x0: i32,
    y0: i32,
    width: i32,
    height: i32,
    cells: Vec<u32>,
}

const FREE: u32 = u32::MAX;

impl Held {
    fn new() -> Self {
        Self {
            x0: -64,
            y0: -64,
            width: 128,
            height: 128,
            cells: vec![FREE; 128 * 128],
        }
    }

    fn get(&self, x: i32, y: i32) -> u32 {
        let (dx, dy) = (x - self.x0, y - self.y0);
        if dx < 0 || dy < 0 || dx >= self.width || dy >= self.height {
            return FREE;
        }
        self.cells[(dy * self.width + dx) as usize]
    }

    fn set(&mut self, x: i32, y: i32, row: u32) {
        while x < self.x0 || y < self.y0 || x >= self.x0 + self.width || y >= self.y0 + self.height
        {
            self.grow();
        }
        let at = ((y - self.y0) * self.width + (x - self.x0)) as usize;
        self.cells[at] = row;
    }

    /// Doubles the area held, about the middle.
    fn grow(&mut self) {
        let (width, height) = (self.width * 2, self.height * 2);
        let (x0, y0) = (self.x0 - self.width / 2, self.y0 - self.height / 2);
        let mut cells = vec![FREE; (width * height) as usize];
        for y in 0..self.height {
            for x in 0..self.width {
                let value = self.cells[(y * self.width + x) as usize];
                let (nx, ny) = (x + self.x0 - x0, y + self.y0 - y0);
                cells[(ny * width + nx) as usize] = value;
            }
        }
        *self = Self {
            x0,
            y0,
            width,
            height,
            cells,
        };
    }
}

/// The angle of a centre given in quarter units, in ticks clockwise from straight up
/// (4.3): the eight directions along the axes and the diagonals exactly, and `atan2(SX, −SY)`
/// turned into ticks for the rest.
pub fn ticks(sx: i64, sy: i64) -> f64 {
    if sx == 0 {
        return if sy <= 0 { 0.0 } else { 3_600.0 };
    }
    if sy == 0 {
        return if sx > 0 { 1_800.0 } else { 5_400.0 };
    }
    if sx == -sy {
        return if sx > 0 { 900.0 } else { 4_500.0 };
    }
    if sx == sy {
        return if sx > 0 { 2_700.0 } else { 6_300.0 };
    }
    let a = (sx as f64).atan2(-(sy as f64)) / (2.0 * PI) * f64::from(TURN);
    if a < 0.0 { a + f64::from(TURN) } else { a }
}

/// A step's centre in quarter units, and its distance number (4.3).
fn step_centre(i: i32, j: i32) -> (i64, i64, i64) {
    let (sx, sy) = (4 * i64::from(i) + 2, 8 * i64::from(j) + 4);
    (sx, sy, sx * sx + sy * sy)
}

/// A block's place in 4.3's order: its distance number `D`, its quarter of the turn, and the
/// third number of that quarter, compared one after another.
pub fn block_key(i: i32, j: i32, w: i32) -> (i64, u8, i64) {
    let (cx, cy) = (4 * i64::from(i) + 2 * i64::from(w), 8 * i64::from(j) + 4);
    let (quarter, within) = if cx >= 0 && cy < 0 {
        (0, cx)
    } else if cx > 0 && cy >= 0 {
        (1, cy)
    } else if cx <= 0 && cy > 0 {
        (2, -cx)
    } else {
        (3, -cy)
    };
    (cx * cx + cy * cy, quarter, within)
}

impl Lane {
    fn new(tick: u32, begins: i64) -> Self {
        let angle = f64::from(tick) / f64::from(TURN) * 2.0 * PI;
        let twelve = |v: f64| (v * 1e12).round() / 1e12;
        Self {
            tick,
            begins,
            sine: twelve(angle.sin()),
            cosine: twelve(angle.cos()),
        }
    }

    /// Whether a block lies in the lane, as 4.3 words the test.
    pub fn holds(&self, i: i32, j: i32, w: i32) -> bool {
        let (cx, cy) = (4 * i64::from(i) + 2 * i64::from(w), 8 * i64::from(j) + 4);
        if cx * cx + cy * cy < self.begins {
            return false;
        }
        if cx as f64 * self.sine - cy as f64 * self.cosine <= 0.0 {
            return false;
        }
        let (x0, x1) = (f64::from(i), f64::from(i + w));
        let (y0, y1) = (f64::from(2 * j), f64::from(2 * j + 2));
        let values = [
            x0 * self.cosine + y0 * self.sine,
            x1 * self.cosine + y0 * self.sine,
            x0 * self.cosine + y1 * self.sine,
            x1 * self.cosine + y1 * self.sine,
        ];
        let least = values.iter().copied().fold(f64::INFINITY, f64::min);
        let most = values.iter().copied().fold(f64::NEG_INFINITY, f64::max);
        least < -LANE_EDGE && most > -LANE + LANE_EDGE
    }
}

/// The distance number at which a lane begins, `n` the width in ticks of the narrower of the
/// two wedges it parts (4.3): the least whole number not under `16 × (lane_room × 7,200 /
/// (2π × n))²`.
pub fn lane_begins(narrower: u32) -> i64 {
    let reach = LANE_ROOM * f64::from(TURN) / (2.0 * PI * f64::from(narrower));
    (16.0 * reach.powi(2)).ceil() as i64
}

/// The blocks of one width that a region may give its own words, nearest the middle first,
/// found a ring at a time as they are used up.
struct List {
    blocks: Vec<(i32, i32)>,
    at: usize,
    /// How far out the rings found so far reach, in units.
    reach: f64,
}

/// A part of a span to be divided (4.3, "A span is divided in five steps"): a candidate, with
/// its count of words and patterns.
struct Part {
    path: Vec<String>,
    weight: u64,
}

/// A span divided in the five steps of 4.3. `parts` are the candidates in their order; the own
/// wedge comes after them, with `own` for its weight. Returns the parts kept and the boundary
/// after each, rounded down from exact fractions.
fn divide(
    from: u32,
    to: u32,
    mut parts: Vec<Part>,
    mut own: u64,
    least: u64,
    least_own: u64,
) -> (Vec<Part>, Vec<u32>) {
    let width = u64::from(to - from);
    // Step 2: the candidate of the least weight, and of two such the later, is dropped until
    // the parts fit; its words are the parent's own.
    while !parts.is_empty() && parts.len() as u64 * least + least_own > width {
        let mut drop = 0;
        for n in 1..parts.len() {
            if parts[n].weight <= parts[drop].weight {
                drop = n;
            }
        }
        own += parts.remove(drop).weight;
    }
    // A span narrower than its own wedge's least width keeps every word as its own: there is
    // nothing to divide.
    if parts.is_empty() {
        return (parts, Vec::new());
    }
    // Step 4: the shares, as exact fractions. A part given its least width is fixed; the others
    // share what is left in proportion to their weights, `left × weight / sum`.
    let weights: Vec<u64> = parts.iter().map(|p| p.weight).chain([own]).collect();
    let leasts: Vec<u64> = parts.iter().map(|_| least).chain([least_own]).collect();
    let mut fixed = vec![false; weights.len()];
    let total: u64 = weights.iter().sum();
    let mut left = width;
    let mut sum = total;
    if total == 0 {
        fixed.iter_mut().for_each(|f| *f = true);
    } else {
        loop {
            let mut worst: Option<usize> = None;
            for n in 0..weights.len() {
                if fixed[n] {
                    continue;
                }
                let under = if sum == 0 {
                    leasts[n] > 0
                } else {
                    u128::from(left) * u128::from(weights[n])
                        < u128::from(leasts[n]) * u128::from(sum)
                };
                if under && worst.is_none_or(|w| weights[n] <= weights[w]) {
                    worst = Some(n);
                }
            }
            let Some(n) = worst else { break };
            fixed[n] = true;
            left -= leasts[n];
            sum -= weights[n];
        }
    }
    // Step 5: each boundary is `from` and the shares up to it, rounded down; the last is `to`.
    let mut bounds = Vec::with_capacity(parts.len());
    let (mut fixed_sum, mut weight_sum) = (0u64, 0u64);
    for n in 0..parts.len() {
        if fixed[n] {
            fixed_sum += leasts[n];
        } else {
            weight_sum += weights[n];
        }
        let shared = if sum == 0 {
            0
        } else {
            (u128::from(left) * u128::from(weight_sum) / u128::from(sum)) as u64
        };
        bounds.push(from + (fixed_sum + shared) as u32);
    }
    (parts, bounds)
}

pub struct Placement<'a> {
    items: &'a [Item],
    pub ids: &'a [String],
    pub order: Order,
    pub regions: Vec<Region>,
    pub tops: Vec<usize>,
    pub lanes: Vec<Lane>,
    pub rows: Vec<Row>,
    /// The words for which no block was found.
    pub unplaced: Vec<usize>,
    by_name: HashMap<String, usize>,
    held: Held,
    next_code: u32,
}

impl<'a> Placement<'a> {
    /// Places every build of the vocabulary, one run after another.
    pub fn run(vocabulary: &'a Vocabulary, ids: &'a [String], order: Order) -> Self {
        let mut placement = Self {
            items: &vocabulary.items,
            ids,
            order,
            regions: Vec::new(),
            tops: Vec::new(),
            lanes: Vec::new(),
            rows: Vec::new(),
            unplaced: Vec::new(),
            by_name: HashMap::new(),
            held: Held::new(),
            next_code: 1,
        };
        let last = vocabulary
            .items
            .iter()
            .map(|item| item.build)
            .max()
            .unwrap_or(1);
        for build in 1..=last {
            placement.build(build);
        }
        placement
    }

    /// The deepest region that exists above a word.
    fn region_above(&self, path: &[String]) -> Option<usize> {
        (1..=path.len())
            .rev()
            .find_map(|n| self.by_name.get(&path[..n].join("/")).copied())
    }

    fn make_region(
        &mut self,
        path: Vec<String>,
        parent: Option<usize>,
        span: (u32, u32, i64),
        build: u32,
    ) -> usize {
        let (from, to, inner) = span;
        let id = self.regions.len();
        let name = path.join("/");
        let top: usize = path[0]
            .parse()
            .expect("a region of the top level by its index");
        self.regions.push(Region {
            anchor: anchor_of(&path),
            path,
            parent,
            top,
            from,
            to,
            inner,
            kids: Vec::new(),
            free: from,
            build,
            code: 0,
        });
        self.by_name.insert(name, id);
        if let Some(parent) = parent {
            self.regions[parent].kids.push(id);
            self.regions[parent].free = to;
        }
        id
    }

    /// The candidates directly under `prefix` among `fresh`: the groups with at least
    /// `region_min` of its words and patterns under them, in the order of their anchors.
    fn candidates_under(&self, fresh: &[usize], prefix: &[String]) -> Vec<Part> {
        let mut counts: Vec<(Vec<String>, u64)> = Vec::new();
        for &n in fresh {
            let path = &self.items[n].path;
            if path.len() > prefix.len() && path[..prefix.len()] == *prefix {
                let child = path[..=prefix.len()].to_vec();
                match counts.iter_mut().find(|(p, _)| *p == child) {
                    Some((_, count)) => *count += 1,
                    None => counts.push((child, 1)),
                }
            }
        }
        let mut parts: Vec<Part> = counts
            .into_iter()
            .filter(|(_, count)| *count >= REGION_MIN as u64)
            .map(|(path, weight)| Part { path, weight })
            .collect();
        parts.sort_by_key(|p| anchor_of(&p.path));
        parts
    }

    fn under(&self, fresh: &[usize], prefix: &[String]) -> u64 {
        fresh
            .iter()
            .filter(|&&n| {
                let path = &self.items[n].path;
                path.len() >= prefix.len() && path[..prefix.len()] == *prefix
            })
            .count() as u64
    }

    /// A region's span divided among the candidates under it, and theirs in turn, each with
    /// `inner`.
    fn split(&mut self, region: usize, fresh: &[usize], inner: i64, build: u32) {
        let prefix = self.regions[region].path.clone();
        let parts = self.candidates_under(fresh, &prefix);
        if parts.is_empty() {
            return;
        }
        let all = self.under(fresh, &prefix);
        let own = all - parts.iter().map(|p| p.weight).sum::<u64>();
        let (from, to) = (self.regions[region].from, self.regions[region].to);
        let (kept, bounds) = divide(
            from,
            to,
            parts,
            own,
            u64::from(SPAN_MIN),
            2 * u64::from(SPAN_MIN),
        );
        let mut start = from;
        for (part, end) in kept.into_iter().zip(bounds) {
            let kid = self.make_region(part.path, Some(region), (start, end, inner), build);
            start = end;
            self.split(kid, fresh, inner, build);
        }
    }

    /// The slice's `inner` (4.4, step 3): its host's, or one more than the greatest distance
    /// number of a step that a row of the host's own holds and whose centre lies within the
    /// slice's angles, where that is greater.
    fn inner_of(&self, from: u32, to: u32, host: usize) -> i64 {
        let mut inner = self.regions[host].inner;
        for row in self.rows.iter().filter(|row| row.region == host) {
            for s in 0..row.w {
                let (sx, sy, d) = step_centre(row.i + s, row.j);
                let a = ticks(sx, sy);
                if a >= f64::from(from) && a < f64::from(to) {
                    inner = inner.max(d + 1);
                }
            }
        }
        inner
    }

    fn build(&mut self, build: u32) {
        let fresh: Vec<usize> = (0..self.items.len())
            .filter(|&n| self.items[n].build == build)
            .collect();
        if build == 1 {
            self.first(&fresh);
        } else {
            self.later(&fresh, build);
        }
        // The regions made get their codes, the next unused, in the order of anchors (2.1).
        let mut made: Vec<usize> = (0..self.regions.len())
            .filter(|&r| self.regions[r].build == build)
            .collect();
        made.sort_by(|&a, &b| self.regions[a].anchor.cmp(&self.regions[b].anchor));
        for r in made {
            self.regions[r].code = self.next_code;
            self.next_code += 1;
        }
        let order = self.order_of(&fresh);
        let mut lists: HashMap<(usize, i32), List> = HashMap::new();
        for n in order {
            let region = self
                .region_above(&self.items[n].path)
                .expect("every word has a region of the top level above it");
            self.place(n, region, build, &mut lists);
        }
    }

    /// The first placement (4.3): the full turn among the regions of the top level, the lanes,
    /// and each region's span among the candidates under it, from the top down.
    fn first(&mut self, fresh: &[usize]) {
        let tops = crate::words::LISTS.len();
        let count = |t: usize| self.under(fresh, &[t.to_string()]);
        // Every region of the top level of the made-up first day has words enough to be one.
        let parts: Vec<Part> = (0..tops)
            .filter(|&t| t != REST)
            .map(|t| {
                assert!(
                    count(t) >= REGION_MIN as u64,
                    "a list of the first day is too short"
                );
                Part {
                    path: vec![t.to_string()],
                    weight: count(t),
                }
            })
            .collect();
        let (kept, bounds) = divide(
            0,
            TURN,
            parts,
            count(REST),
            u64::from(TOP_SPAN_MIN),
            2 * u64::from(TOP_SPAN_MIN),
        );
        assert_eq!(
            kept.len(),
            tops - 1,
            "no region of the top level is dropped"
        );
        let mut start = 0;
        for (part, end) in kept.into_iter().zip(bounds) {
            let region = self.make_region(part.path, None, (start, end, 0), 1);
            self.tops.push(region);
            start = end;
        }
        let rest = self.make_region(vec![REST.to_string()], None, (start, TURN, 0), 1);
        self.tops.push(rest);
        // A lane along each boundary of the top level, the one at 0 ticks included, on the side
        // of the region before it.
        for n in 0..self.tops.len() {
            let here = &self.regions[self.tops[n]];
            let before = &self.regions[self.tops[(n + self.tops.len() - 1) % self.tops.len()]];
            let narrower = (here.to - here.from).min(before.to - before.from);
            self.lanes.push(Lane::new(here.from, lane_begins(narrower)));
        }
        for t in self.tops.clone() {
            self.split(t, fresh, 0, 1);
        }
    }

    /// A later build (4.4): each candidate with none above it takes a slice of its host's free
    /// arc, in the order of anchors.
    fn later(&mut self, fresh: &[usize], build: u32) {
        let mut asking: Vec<(usize, Part)> = Vec::new();
        for &n in fresh {
            let path = &self.items[n].path;
            let host = self
                .region_above(path)
                .expect("every word has a region of the top level above it");
            let depth = self.regions[host].path.len();
            if path.len() > depth {
                let prefix = path[..=depth].to_vec();
                match asking.iter_mut().find(|(_, p)| p.path == prefix) {
                    Some((_, part)) => part.weight += 1,
                    None => asking.push((
                        host,
                        Part {
                            path: prefix,
                            weight: 1,
                        },
                    )),
                }
            }
        }
        asking.retain(|(_, part)| part.weight >= REGION_MIN as u64);
        asking.sort_by_key(|(_, part)| anchor_of(&part.path));
        // A host's own words: those it has rows for, and the new ones that found it and stand
        // under no candidate.
        let mut own: HashMap<usize, u64> = HashMap::new();
        for (host, _) in &asking {
            if own.contains_key(host) {
                continue;
            }
            let rows = self.rows.iter().filter(|row| row.region == *host).count() as u64;
            let found = fresh
                .iter()
                .filter(|&&n| self.region_above(&self.items[n].path) == Some(*host))
                .count() as u64;
            let under: u64 = asking
                .iter()
                .filter(|(h, _)| h == host)
                .map(|(_, p)| p.weight)
                .sum();
            own.insert(*host, rows + found - under);
        }
        for (host, part) in asking {
            let mine = own[&host];
            let free = u64::from(self.regions[host].to - self.regions[host].free);
            let span_min = u64::from(SPAN_MIN);
            if free < 2 * span_min {
                own.insert(host, mine + part.weight);
                continue;
            }
            let mut width = free * part.weight / (part.weight + mine);
            if 2 * width > free {
                width = free / 2;
            }
            if width < span_min {
                if free * part.weight * SLICE_RAISE >= span_min * (part.weight + mine) {
                    width = span_min;
                } else {
                    own.insert(host, mine + part.weight);
                    continue;
                }
            }
            let from = self.regions[host].free;
            let to = from + width as u32;
            let inner = self.inner_of(from, to, host);
            let kid = self.make_region(part.path, Some(host), (from, to, inner), build);
            self.split(kid, fresh, inner, build);
        }
    }

    /// The order of placing of a build's words and patterns (4.3, "The order of placing").
    fn order_of(&self, fresh: &[usize]) -> Vec<usize> {
        let items = self.items;
        // The made-up patterns' `syllabus_number` is their order in the lists; a grammar word
        // stands with the pattern of the smallest number that uses it (4.2).
        let mut syllabus: HashMap<usize, u64> = HashMap::new();
        let mut stands_with: HashMap<&str, u64> = HashMap::new();
        for (n, item) in items.iter().enumerate().filter(|(_, item)| item.pattern) {
            let number = syllabus.len() as u64 + 1;
            syllabus.insert(n, number);
            for word in &item.used {
                stands_with.entry(word.as_str()).or_insert(number);
            }
        }
        let grammar = |n: usize| items[n].top == GRAMMAR;
        let mut order = fresh.to_vec();
        order.sort_by(|&a, &b| {
            let first = grammar(b).cmp(&grammar(a));
            if first != Ordering::Equal {
                return first;
            }
            let commonest = items[b].zipf.total_cmp(&items[a].zipf);
            match (self.order, grammar(a)) {
                (Order::Mock, true) => a.cmp(&b),
                (Order::Mock, false) => commonest.then(a.cmp(&b)),
                (Order::Text, true) => {
                    let key = |n: usize| match syllabus.get(&n) {
                        Some(&number) => (number, 0),
                        None => (
                            stands_with
                                .get(items[n].text.as_str())
                                .copied()
                                .unwrap_or(u64::MAX),
                            1,
                        ),
                    };
                    key(a)
                        .cmp(&key(b))
                        .then_with(|| self.ids[a].cmp(&self.ids[b]))
                }
                (Order::Text, false) => commonest.then_with(|| self.ids[a].cmp(&self.ids[b])),
            }
        });
        order
    }

    /// Gives a word or pattern the free block of its region that is nearest the middle (4.3).
    fn place(
        &mut self,
        n: usize,
        region: usize,
        build: u32,
        lists: &mut HashMap<(usize, i32), List>,
    ) {
        let w = self.items[n].slots.len() as i32 + 1;
        let list = lists.entry((region, w)).or_insert(List {
            blocks: Vec::new(),
            at: 0,
            reach: 0.0,
        });
        loop {
            while list.at < list.blocks.len() {
                let (i, j) = list.blocks[list.at];
                list.at += 1;
                if (0..w).all(|s| self.held.get(i + s, j) == FREE) {
                    let row = self.rows.len() as u32;
                    for s in 0..w {
                        self.held.set(i + s, j, row);
                    }
                    self.rows.push(Row {
                        item: n,
                        i,
                        j,
                        w,
                        region,
                        build,
                    });
                    return;
                }
            }
            if list.reach > GIVE_UP {
                self.unplaced.push(n);
                return;
            }
            extend(&self.regions, &self.lanes, region, w, list);
        }
    }

    /// Whether a step is the region's own: in its span, and in no sub-region's (4.3).
    pub fn owns(regions: &[Region], region: usize, i: i32, j: i32) -> bool {
        let (sx, sy, d) = step_centre(i, j);
        let a = ticks(sx, sy);
        let holds = |r: &Region| a >= f64::from(r.from) && a < f64::from(r.to) && d >= r.inner;
        let r = &regions[region];
        holds(r) && !r.kids.iter().any(|&k| holds(&regions[k]))
    }
}

/// Finds the next ring of a list's blocks: every block of width `w` whose distance number lies
/// in the ring, that has a step of the region's own, and that lies in no lane, in 4.3's order.
/// A block's steps lie within `(w − 1) / 2` units of its centre, so a ring's own steps are
/// sought in the box round the region's span between distances widened by that much and more.
fn extend(regions: &[Region], lanes: &[Lane], region: usize, w: i32, list: &mut List) {
    let r = &regions[region];
    let (r0, r1) = (list.reach, (list.reach + 12.0).max(list.reach * 1.25));
    let (d0, d1) = (16.0 * r0 * r0, 16.0 * r1 * r1);
    let half = f64::from(w) / 2.0 + 1.0;
    let (ra, rb) = ((r0 - half).max(0.0), r1 + half);
    let mut angles = vec![r.from, r.to];
    angles.extend((0..TURN).step_by(1_800).filter(|&a| a > r.from && a < r.to));
    let (mut bx0, mut bx1, mut by0, mut by1) = (
        f64::INFINITY,
        f64::NEG_INFINITY,
        f64::INFINITY,
        f64::NEG_INFINITY,
    );
    for &a in &angles {
        let angle = f64::from(a) / f64::from(TURN) * 2.0 * PI;
        for radius in [ra, rb] {
            let (x, y) = (radius * angle.sin(), -radius * angle.cos());
            bx0 = bx0.min(x);
            bx1 = bx1.max(x);
            by0 = by0.min(y);
            by1 = by1.max(y);
        }
    }
    // A step's centre is at `i + 0.5` across and `2j + 1` down.
    let (i0, i1) = (
        (bx0 - 0.5).floor() as i32 - 1,
        (bx1 - 0.5).ceil() as i32 + 1,
    );
    let (j0, j1) = (
        ((by0 - 1.0) / 2.0).floor() as i32 - 1,
        ((by1 - 1.0) / 2.0).ceil() as i32 + 1,
    );
    let mut found: Vec<(i32, i32)> = Vec::new();
    for j in j0..=j1 {
        let mut next = i32::MIN;
        for step in i0..=i1 {
            if !Placement::owns(regions, region, step, j) {
                continue;
            }
            for i in (step - w + 1).max(next)..=step {
                let key = block_key(i, j, w);
                let d = key.0 as f64;
                if d >= d0 && d < d1 && !lanes.iter().any(|lane| lane.holds(i, j, w)) {
                    found.push((i, j));
                }
            }
            next = step + 1;
        }
    }
    found.sort_by_key(|&(i, j)| block_key(i, j, w));
    list.blocks.extend(found);
    list.reach = r1;
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_span_is_divided_with_exact_shares() {
        let part = |weight| Part {
            path: Vec::new(),
            weight,
        };
        // 7,200 among weights 1, 1 and 1 (the own wedge): 2,400 each.
        let (kept, bounds) = divide(0, 7_200, vec![part(1), part(1)], 1, 300, 600);
        assert_eq!(kept.len(), 2);
        assert_eq!(bounds, vec![2_400, 4_800]);
        // A part under its least width is given it exactly, and the others share the rest.
        let (_, bounds) = divide(0, 1_000, vec![part(1), part(99)], 0, 80, 160);
        assert_eq!(bounds, vec![80, 840]);
        // The lightest candidate, and of two the later, is dropped where they do not fit.
        let (kept, _) = divide(0, 300, vec![part(5), part(3), part(3)], 0, 80, 160);
        assert_eq!(kept.iter().map(|p| p.weight).collect::<Vec<_>>(), vec![5]);
        // A span narrower than the own wedge's least width is not divided.
        let (kept, bounds) = divide(0, 120, vec![part(5), part(3)], 2, 80, 160);
        assert!(kept.is_empty() && bounds.is_empty());
    }

    #[test]
    fn the_angles_are_those_of_section_4_3() {
        assert_eq!(ticks(0, -4), 0.0);
        assert_eq!(ticks(4, -4), 900.0);
        assert_eq!(ticks(4, 0), 1_800.0);
        assert_eq!(ticks(-4, 4), 4_500.0);
        assert!(ticks(-2, -4) > 6_300.0);
    }

    #[test]
    fn a_lane_of_top_span_min_begins_13_units_out() {
        // 4.3: for a wedge of `top_span_min` that is 13 units from the middle.
        let units = (lane_begins(TOP_SPAN_MIN) as f64 / 16.0).sqrt();
        assert!((units - 13.0).abs() < 0.05, "{units}");
    }
}
