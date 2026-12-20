// The targets of the legs of named tiles, `owner-named` and `owner-named-12` (statement 13; the plan
// of round 5b, section 6, "The targets"). They are chosen when the leg begins, by a fixed seed and
// the number of the attempt (1 for the first; a leg cut short and run again is the next), among the
// word tiles of the sheet whose block lies wholly on the stage at least two units in from its edge:
// each at least fifteen units from the one before, none named in an earlier attempt, and in the mix
// of lengths that those tiles have, so that the blocks' sizes are the sheet's own.

/** The seed of the targets, which with the attempt's number gives the same targets on every run. */
const SEED = 20261220;
/** How far in from the stage's edge a target's block lies, and how far a target is from the one before, in units. */
const IN_FROM_EDGE = 2;
const APART = 15;

/** A small generator of numbers from 0 to 1, the same for one seed on every run (mulberry32). */
function generator(seed) {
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
 * lengths is the sheet's own.
 */
export function chooseTargets(scene, stage, camera, count, attempt, excluded) {
  const next = generator(SEED + attempt);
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
