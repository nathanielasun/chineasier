// The targets of the legs of named tiles, `owner-named` and `owner-named-12` (statement 13; the plan
// of round 5b, section 6, "The targets"). They are chosen when the leg begins, by a fixed seed and
// the number of the attempt (1 for the first; a leg cut short and run again is the next), among the
// word tiles of the sheet whose block lies wholly on the stage at least two units in from its edge:
// each at least fifteen units from the one before, none named in an earlier attempt, and in the mix
// of lengths that those tiles have, so that the blocks' sizes are the sheet's own.
//
// Round 5c's named legs (the plan of round 5c, section 7) choose theirs in the same way by a seed of
// their own, and `ringTargets` gives each of the twenty of `named-rings-1` and `named-rings-2` its
// ring, thin or heavy, and their order, so that the two rings have the same mix of word lengths and
// every stretch of the leg the same mix of rings.
//
// Round 5d's legs (the plan of round 5d, section 6) choose theirs by `chooseTargets` too, with a
// filter of their own (`fit`) and the distance from the target before taken at their size (`apartAt`);
// `markTargets` gives each target of `marks` its mark and their order, as `ringTargets` gives rings;
// and the tempting leg, `click-tempt`, draws its order (`temptOrder`) and each place as its target is
// shown (`temptPlace`), from one stream of numbers. The module reads no window: a script can try it.

/** The seed of the targets, which with the attempt's number gives the same targets on every run. */
const SEED = 20261220;
/**
 * Round 5d's seeds (the plan of round 5d, section 6), each with the attempt's number, which counts on
 * across 5d's legs from 1 for `marks`: `marks`'s tiles; their marks and order; `click-tempt`'s order and
 * places; and the tiles of the other named legs. They stand 1,000 apart, and 1,000 or more from 5b's and
 * 5c's, so that no seed and attempt of one use meets those of another.
 */
export const MARK_SEED = 20262000;
export const MARK_ORDER_SEED = 20263000;
export const TEMPT_SEED = 20264000;
export const CLICK_SEED = 20265000;
/**
 * Round 5c's seed of the targets of its named legs, whose attempt's number counts on across them
 * (the plan of round 5c, section 7), so that a tile named in round 5b's sitting is unlikely to come
 * again.
 */
export const SEED_C = 20261221;
/** The seed of the order of the rings, which with the attempt's number gives the same order on every run. */
const RING_SEED = 20261222;
/** The six orders of two thin rings (`T`) and two heavy (`H`) in a block of four places. */
const ORDERS = ["TTHH", "THTH", "THHT", "HTTH", "HTHT", "HHTT"];
/** Round 5d's: the six orders of two lighter plates (`P`) and two light blue rings (`R`), and of two `edge` places (`E`) and two `touching` (`T`). */
const MARK_ORDERS = ["PPRR", "PRPR", "PRRP", "RPPR", "RPRP", "RRPP"];
const TEMPT_ORDERS = ["EETT", "ETET", "ETTE", "TEET", "TETE", "TTEE"];
/** How far in from the stage's edge a target's block lies, and how far a target is from the one before, in units. */
const IN_FROM_EDGE = 2;
const APART = 15;
/** The size at which a target stands `APART` from the one before, in px to a unit: the middle of `read_px`. */
const APART_AT_P = 6.125;

/**
 * How far a target stands from the target before it at `p` px to a unit, in units (round 5d): 15 at
 * 6.125, and at another size 15 × 6.125 / p, so that the finger crosses the same distance on the
 * trackpad: 7.66 at 12 and 1.91 at 48.
 */
export const apartAt = (p) => (APART * APART_AT_P) / p;

/**
 * A small generator of numbers from 0 to 1, the same for one seed on every run (mulberry32). Round
 * 5c's probes of part 3 draw their gaps from it too (`taps.js`).
 */
export function generator(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Puts `list` in an order of the generator's, in place, and returns it. */
function shuffle(list, next) {
  for (let k = list.length - 1; k > 0; k--) {
    const m = Math.floor(next() * (k + 1));
    [list[k], list[m]] = [list[m], list[k]];
  }
  return list;
}

/**
 * The tiles that may be named on `scene` seen at `camera` on `stage`: its word tiles, by `ord`,
 * whose block lies wholly on the stage at least two units in from its edge, but those in `excluded`.
 */
export function onStage(scene, stage, camera, excluded) {
  const tiles = scene.reply.tiles;
  const hw = stage.width / 2 / camera.p - IN_FROM_EDGE;
  const hh = stage.height / 2 / camera.p - IN_FROM_EDGE;
  const out = [];
  for (let k = 0; k < tiles.length; k++) {
    if (tiles[k].kind !== "word" || excluded.has(k)) continue;
    const i = scene.ti[k];
    const y = 2 * scene.tj[k];
    if (i < camera.cx - hw || i + scene.tw[k] > camera.cx + hw || y < camera.cy - hh || y + 2 > camera.cy + hh) continue;
    out.push(k);
  }
  return out;
}

/**
 * Whether two tiles' blocks stand at least `distance` units apart, centre to centre: fifteen unless
 * given, and round 5d's `apartAt` at its legs' size.
 */
export function apart(scene, a, b, distance = APART) {
  const centre = (k) => [scene.ti[k] + scene.tw[k] / 2, 2 * scene.tj[k] + 1];
  const [ax, ay] = centre(a);
  const [bx, by] = centre(b);
  return Math.hypot(ax - bx, ay - by) >= distance;
}

/**
 * `count` targets of `scene` (tiles by `ord`) for the stage `stage` (`width` and `height` in px)
 * seen at `camera` (`cx`, `cy`, `p`), in the order they are named, for attempt `attempt`, none of
 * them in `excluded`. The count of each length of word among them is that length's share of the
 * candidates times `count`, its fractions given by the largest remainders, so that the mix of
 * lengths is the sheet's own. `seed` is round 5b's unless given: round 5c's legs give `SEED_C`.
 *
 * Round 5d's legs give two more (the plan of round 5d, section 6): `fit(tile)`, a filter of the
 * candidates (`marks` takes plates filled with a scale value alone), and `apart`, the distance a target
 * stands from the one before, in units (`apartAt`). Where fewer tiles fit than `count`, it gives those
 * there are.
 */
export function chooseTargets(scene, stage, camera, count, attempt, excluded, seed = SEED, { fit = null, apart: distance = APART } = {}) {
  const next = generator(seed + attempt);
  const byLength = new Map();
  for (const k of onStage(scene, stage, camera, excluded)) {
    if (fit !== null && !fit(k)) continue;
    const length = scene.tw[k] - 1;
    if (!byLength.has(length)) byLength.set(length, []);
    byLength.get(length).push(k);
  }
  const total = [...byLength.values()].reduce((sum, list) => sum + list.length, 0);
  if (total === 0) return [];
  // The count of each length: its share of `count`, rounded down, and the rest to the largest
  // remainders (of two equal, the shorter length first).
  const lengths = [...byLength.keys()].sort((a, b) => a - b);
  const quota = new Map(lengths.map((length) => [length, Math.floor((count * byLength.get(length).length) / total)]));
  const given = [...quota.values()].reduce((sum, n) => sum + n, 0);
  const remainders = lengths
    .map((length) => ({ length, rest: (count * byLength.get(length).length) / total - quota.get(length) }))
    .sort((a, b) => b.rest - a.rest || a.length - b.length);
  for (let k = 0; k < count - given && k < remainders.length; k++) quota.set(remainders[k].length, quota.get(remainders[k].length) + 1);
  const order = shuffle(
    lengths.flatMap((length) => Array.from({ length: quota.get(length) }, () => length)),
    next,
  );
  for (const list of byLength.values()) shuffle(list, next);
  const chosen = [];
  const taken = new Set();
  for (const length of order) {
    const list = byLength.get(length);
    const before = chosen.length > 0 ? chosen[chosen.length - 1] : null;
    // The first of that length, in the generator's order, far enough from the one before; where
    // none is, the first of that length not yet taken.
    const k = list.find((t) => !taken.has(t) && (before === null || apart(scene, t, before, distance))) ?? list.find((t) => !taken.has(t));
    if (k === undefined) continue;
    taken.add(k);
    chosen.push(k);
  }
  return chosen;
}

/**
 * The rings of a leg of round 5c's part 2, `named-rings-1` or `named-rings-2` (`leg`), and the order
 * its targets are named in (the plan of round 5c, section 7), from `chosen`, the targets that
 * `chooseTargets` gave for attempt `attempt`, with a generator of its own, the seed 20261222 and the
 * attempt's number. Three steps:
 *
 * 1. The targets are taken as a set: by the length of their word, each length's tiles by `ord`.
 * 2. Each length is split between the rings: its tiles, put in the generator's order, give the first
 *    half to the thin ring and the second half to the heavy, and where its count is odd its last tile
 *    is left over. The tiles left over, from the shortest length to the longest, go to the heavy ring,
 *    the thin, the heavy and so on in `named-rings-1`, and to the thin, the heavy and so on in
 *    `named-rings-2`. Twenty is even, so the tiles left over are even in number: each ring has ten,
 *    and every length is given to the two rings alike or one apart.
 * 3. The places fall in blocks of four, and each block takes one of the six orders of two thin and
 *    two heavy by `floor(6 * next())`. Each place then takes, of its ring's tiles not yet named, in the
 *    order `chooseTargets` gave them, the first that stands fifteen units from the target before it,
 *    or where none does, the first not yet named. No stretch of the leg holds more than two of one
 *    ring in a row but across the join of two blocks.
 *
 * Returns the targets in the order they are named, each `{ tile, ring }`, `ring` being `thin` or
 * `heavy`. Where `chosen` is not twenty, as it is not where the stage holds too few tiles, the places
 * still follow the blocks, and a ring whose tiles are all named gives its place to the other.
 */
export function ringTargets(scene, chosen, attempt, leg) {
  const next = generator(RING_SEED + attempt);
  // 1. The set, by length, each length's tiles by `ord`.
  const byLength = new Map();
  for (const k of [...chosen].sort((a, b) => a - b)) {
    const length = scene.tw[k] - 1;
    if (!byLength.has(length)) byLength.set(length, []);
    byLength.get(length).push(k);
  }
  // 2. Each length split between the rings, and the tiles left over given by turns.
  const ringOf = new Map();
  const over = [];
  for (const length of [...byLength.keys()].sort((a, b) => a - b)) {
    const list = shuffle(byLength.get(length), next);
    const half = Math.floor(list.length / 2);
    list.forEach((k, i) => {
      if (i < half) ringOf.set(k, "thin");
      else if (i < 2 * half) ringOf.set(k, "heavy");
      else over.push(k);
    });
  }
  const turns = leg === "named-rings-2" ? ["thin", "heavy"] : ["heavy", "thin"];
  over.forEach((k, i) => ringOf.set(k, turns[i % 2]));
  // 3. The order: blocks of four places, each of one of the six orders, filled from each ring's tiles
  // in the order `chooseTargets` gave them.
  const pools = {
    thin: chosen.filter((k) => ringOf.get(k) === "thin"),
    heavy: chosen.filter((k) => ringOf.get(k) === "heavy"),
  };
  const places = [];
  while (places.length < chosen.length) {
    for (const letter of ORDERS[Math.floor(6 * next())]) places.push(letter === "T" ? "thin" : "heavy");
  }
  const named = new Set();
  const out = [];
  for (const wanted of places.slice(0, chosen.length)) {
    const other = wanted === "thin" ? "heavy" : "thin";
    const ring = pools[wanted].some((k) => !named.has(k)) ? wanted : other;
    const before = out.length > 0 ? out[out.length - 1].tile : null;
    const free = pools[ring].filter((k) => !named.has(k));
    const tile = free.find((k) => before === null || apart(scene, k, before)) ?? free[0];
    named.add(tile);
    out.push({ tile, ring });
  }
  return out;
}

/** The other of round 5d's two marks. */
const otherMark = (mark) => (mark === "plate" ? "ring" : "plate");

/**
 * The marks of the leg `marks` of round 5d, and the order its targets are named in (the plan of round
 * 5d, section 6), from `chosen`, the targets that `chooseTargets` gave for attempt `attempt` (plates
 * filled with a scale value), with a generator of its own, `MARK_ORDER_SEED` and the attempt's number.
 * It is `ringTargets` with its two labels the lighter plate (`plate`, P) and the light blue ring
 * (`ring`, R), its first and third steps as they are, and its second changed:
 *
 * 1. The targets are taken as a set: by the length of their word, each length's tiles by `ord`.
 * 2. Within each length, the tiles are put in order of value (`scene.values`; by `ord` where two are
 *    equal) and taken two by two. For each pair, the generator's next number gives the first tile to P
 *    where it is under 0.5 and to R otherwise, and the other tile to the other mark. A tile left over,
 *    where a length's count is odd, goes by turns, from the shortest length, to P, R and so on. So of
 *    twelve each mark has six, every length is given to the two alike or one apart, and the values of
 *    the two marks' targets differ only within pairs of neighbours.
 * 3. The places fall in blocks of four, and each block takes one of the six orders of two P and two R
 *    by `floor(6 × next())`. Each place then takes, of its mark's tiles not yet named, in the order
 *    `chooseTargets` gave them, the first that stands `distance` units from the target before it, or
 *    where none does, the first not yet named; a mark whose tiles are all named gives its place to the
 *    other.
 *
 * Returns the targets in the order they are named, each `{ tile, mark }`.
 */
export function markTargets(scene, chosen, attempt, distance = APART) {
  const next = generator(MARK_ORDER_SEED + attempt);
  // 1. The set, by length, each length's tiles by `ord`.
  const byLength = new Map();
  for (const k of [...chosen].sort((a, b) => a - b)) {
    const length = scene.tw[k] - 1;
    if (!byLength.has(length)) byLength.set(length, []);
    byLength.get(length).push(k);
  }
  // 2. Each length in order of value, two by two, and the tiles left over given by turns.
  const value = (k) => scene.values[k] ?? 0;
  const markOf = new Map();
  const over = [];
  for (const length of [...byLength.keys()].sort((a, b) => a - b)) {
    const list = byLength.get(length).sort((a, b) => value(a) - value(b) || a - b);
    for (let i = 0; i + 1 < list.length; i += 2) {
      const first = next() < 0.5 ? "plate" : "ring";
      markOf.set(list[i], first);
      markOf.set(list[i + 1], otherMark(first));
    }
    if (list.length % 2 === 1) over.push(list[list.length - 1]);
  }
  over.forEach((k, i) => markOf.set(k, i % 2 === 0 ? "plate" : "ring"));
  // 3. The order: blocks of four places, each of one of the six orders, filled from each mark's tiles in
  // the order `chooseTargets` gave them.
  const pools = {
    plate: chosen.filter((k) => markOf.get(k) === "plate"),
    ring: chosen.filter((k) => markOf.get(k) === "ring"),
  };
  const places = [];
  while (places.length < chosen.length) {
    for (const letter of MARK_ORDERS[Math.floor(6 * next())]) places.push(letter === "P" ? "plate" : "ring");
  }
  const named = new Set();
  const out = [];
  for (const wanted of places.slice(0, chosen.length)) {
    const mark = pools[wanted].some((k) => !named.has(k)) ? wanted : otherMark(wanted);
    const before = out.length > 0 ? out[out.length - 1].tile : null;
    const free = pools[mark].filter((k) => !named.has(k));
    const tile = free.find((k) => before === null || apart(scene, k, before, distance)) ?? free[0];
    named.add(tile);
    out.push({ tile, mark });
  }
  return out;
}

/** The stream of numbers of `click-tempt` for attempt `attempt`: one stream for its order and every place. */
export const temptStream = (attempt) => generator(TEMPT_SEED + attempt);

/**
 * The order of the kinds of `click-tempt`'s places (the plan of round 5d, section 6), drawn first from
 * its stream `next`: blocks of four, each one of the six orders of two `edge` and two `touching`, by
 * `floor(6 × next())`, as many as `count` needs. Gives the kinds of the `count` places in order.
 */
export function temptOrder(next, count) {
  const kinds = [];
  while (kinds.length < count) {
    for (const letter of TEMPT_ORDERS[Math.floor(6 * next())]) kinds.push(letter === "E" ? "edge" : "touching");
  }
  return kinds.slice(0, count);
}

/**
 * Whether a tile has paper beside it (round 5d's `edge` places): whether at least one of the four points
 * 0.5 units outside the middle of a side of its block lies in no block, by the sheet's `hit` table.
 */
export function paperBeside(scene, hit, t) {
  const i = scene.ti[t];
  const y = 2 * scene.tj[t];
  const w = scene.tw[t];
  const points = [
    [i + w / 2, y - 0.5],
    [i + w / 2, y + 2.5],
    [i - 0.5, y + 1],
    [i + w + 0.5, y + 1],
  ];
  return points.some(([x, at]) => hit.at(x, at) < 0);
}

/**
 * The tiles whose block shares a stretch of side with the block of `t`, by `ord`: those in its row that
 * meet it end to end, and those in the rows next to it whose spans across overlap its own, found by the
 * sheet's `hit` table one step beyond each side.
 */
export function sharingSide(scene, hit, t) {
  const i = scene.ti[t];
  const y = 2 * scene.tj[t];
  const w = scene.tw[t];
  const found = new Set();
  const add = (k) => {
    if (k >= 0 && k !== t) found.add(k);
  };
  add(hit.at(i - 0.5, y + 1));
  add(hit.at(i + w + 0.5, y + 1));
  for (let s = 0; s < w; s++) {
    add(hit.at(i + s + 0.5, y - 1));
    add(hit.at(i + s + 0.5, y + 3));
  }
  return [...found].sort((a, b) => a - b);
}

/**
 * One place of `click-tempt` (the plan of round 5d, section 6), drawn as its target is shown with `u`,
 * the stream's one number for it, which the place uses whichever case it falls to; `kind` is the order's,
 * `edge` or `touching`. Its candidates are the word tiles wholly on the stage at `camera` that are not in
 * `excluded` (`onStage`), each list in the order of `ord`, and the place takes the one at `floor(n × u)`:
 *
 * - `edge`: those with paper beside them (`paperBeside`, by `hit`), of those that stand `distance` units
 *   from `before`, the target before it (-1 for none), and where none stands so far, of all of them;
 *   where there is none at all, the place becomes `touching`.
 * - `touching`: those whose block shares a stretch of side with that of `line`, the line's tile, which
 *   the caller gives as `scene.selected`, or where there is none the tile left by the leg's last lift, or
 *   -1; `apart` does not apply. Where there is no line's tile, or no such tile, the place becomes `edge`.
 * - Where a place has become the other kind and finds no tile there either, it takes one of all the
 *   candidates, and its `tempt` is `none`.
 *
 * Gives `{ tile, tempt, from }`, `from` being the line's tile for a `touching` place and -1 otherwise, or
 * null where the stage holds no candidate at all.
 */
export function temptPlace(scene, stage, camera, kind, u, { hit, excluded, before = -1, line = -1, distance = APART }) {
  const words = onStage(scene, stage, camera, excluded);
  const at = (list) => list[Math.floor(list.length * u)];
  const edge = () => {
    const beside = words.filter((t) => paperBeside(scene, hit, t));
    if (beside.length === 0) return null;
    const far = before >= 0 ? beside.filter((t) => apart(scene, t, before, distance)) : beside;
    return { tile: at(far.length > 0 ? far : beside), tempt: "edge", from: -1 };
  };
  const touching = () => {
    if (line < 0) return null;
    const near = new Set(sharingSide(scene, hit, line));
    const list = words.filter((t) => near.has(t));
    if (list.length === 0) return null;
    return { tile: at(list), tempt: "touching", from: line };
  };
  const found = kind === "edge" ? (edge() ?? touching()) : (touching() ?? edge());
  if (found !== null) return found;
  return words.length > 0 ? { tile: at(words), tempt: "none", from: -1 } : null;
}
