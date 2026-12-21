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
// every stretch of the leg the same mix of rings. The module reads no window: a script can try it.

/** The seed of the targets, which with the attempt's number gives the same targets on every run. */
const SEED = 20261220;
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
/** How far in from the stage's edge a target's block lies, and how far a target is from the one before, in units. */
const IN_FROM_EDGE = 2;
const APART = 15;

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

/** Whether two tiles' blocks stand at least fifteen units apart, centre to centre. */
export function apart(scene, a, b) {
  const centre = (k) => [scene.ti[k] + scene.tw[k] / 2, 2 * scene.tj[k] + 1];
  const [ax, ay] = centre(a);
  const [bx, by] = centre(b);
  return Math.hypot(ax - bx, ay - by) >= APART;
}

/**
 * `count` targets of `scene` (tiles by `ord`) for the stage `stage` (`width` and `height` in px)
 * seen at `camera` (`cx`, `cy`, `p`), in the order they are named, for attempt `attempt`, none of
 * them in `excluded`. The count of each length of word among them is that length's share of the
 * candidates times `count`, its fractions given by the largest remainders, so that the mix of
 * lengths is the sheet's own. `seed` is round 5b's unless given: round 5c's legs give `SEED_C`.
 */
export function chooseTargets(scene, stage, camera, count, attempt, excluded, seed = SEED) {
  const next = generator(seed + attempt);
  const byLength = new Map();
  for (const k of onStage(scene, stage, camera, excluded)) {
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
    const k = list.find((t) => !taken.has(t) && (before === null || apart(scene, t, before))) ?? list.find((t) => !taken.has(t));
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
