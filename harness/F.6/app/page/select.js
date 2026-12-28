// Which tile is under a point, and the finger's selection (file 08 sections 4.8 and 4.15; the plan
// of round 5b, section 6, "The hit test" and "The rule of the lift").
//
// The table: a point of the sheet (x, y), in units, lies in the step (floor(x), floor(y / 2)),
// since a step is one unit across and two down (4.1); a tile of block i, j, w holds the steps i to
// i + w - 1 of row j. The table, built once when a sheet's scene is made, holds for each step of
// the sheet's reach the tile that holds it, or -1 for paper.
//
// The finger: on `down` the selection is what is under the point, and what was selected when the
// touch began is kept; on `move` the selection follows the point; on `up` nothing changes, and the
// lift's own point is not read; on `cancel` the selection goes back to what it was when the touch
// began. A touch selects a tile only where `p` is at least the middle of `read_px`, which is where
// the characters' strength is half (4.7's smooth step is symmetric); the comparison is of `p`, so
// that no rounding of a strength decides at the edge. Further out a touch selects nothing in 5b:
// the selection of a region, the other branch of 4.8, is left out (the plan's L6(a)).
//
// Round 5d (the plan of round 5d, section 2) has two states. The line, under the finger, is the
// selection above; in round 5d's legs alone (`Finger.reset(true)`) paper keeps it on the last tile
// within a touch, the finger keeps a record of every sample of the touch in hand with its camera,
// and the page settles the line at the lift by the take-back (`takeBack`). The pick is made by a
// click, at its down (`pickOf`), by the rule in force (`ruleOf`, with `CLICK_RULE` of `kept.js`),
// and every candidate rule is reckoned beside it on the same record. Every leg of 5a to 5c keeps the
// finger as it was built. Round 6 (the plan of round 6, sections 2.3 and 2.4) adds a tap that picks
// nothing (`pickOf`'s `tapPicks`), a press that forgives a slip (`slipOf`) and the hold after its
// take-back (`Finger.tookBack`), each taken only where round 6's leg asks for it. The module reads no
// window: a script can try it.

import { CLICK_RULE, TAKE_BACK } from "./kept.js";

/** The table of which tile holds each step of a sheet, built from a scene's blocks. */
export class HitTable {
  /** `ti`, `tj` and `tw` are the blocks of the sheet's tiles, by `ord`. */
  constructor(ti, tj, tw) {
    const started = performance.now();
    const n = ti.length;
    let i0 = 0;
    let i1 = 0;
    let j0 = 0;
    let j1 = 0;
    for (let k = 0; k < n; k++) {
      i0 = Math.min(i0, ti[k]);
      i1 = Math.max(i1, ti[k] + tw[k]);
      j0 = Math.min(j0, tj[k]);
      j1 = Math.max(j1, tj[k] + 1);
    }
    this.i0 = i0;
    this.j0 = j0;
    this.cols = i1 - i0;
    this.rows = j1 - j0;
    this.table = new Int32Array(this.cols * this.rows).fill(-1);
    for (let k = 0; k < n; k++) {
      const at = (tj[k] - j0) * this.cols + (ti[k] - i0);
      for (let s = 0; s < tw[k]; s++) this.table[at + s] = k;
    }
    /** The count of steps in the table, and the time it took to build, in ms. */
    this.steps = this.table.length;
    this.ms = performance.now() - started;
  }

  /** The tile whose block holds the point (x, y) of the sheet, in units, or -1 over paper. */
  at(x, y) {
    const col = Math.floor(x) - this.i0;
    const row = Math.floor(y / 2) - this.j0;
    if (col < 0 || row < 0 || col >= this.cols || row >= this.rows) return -1;
    return this.table[row * this.cols + col];
  }
}

/** Whether a touch selects a tile at `p`, with `read_px` from `v.readLow` to `v.readHigh`. */
export const touchSelects = (p, v) => p >= (v.readLow + v.readHigh) / 2;

/**
 * A point of the trackpad, (x, y) from 0 to 1 from its upper left as file 03 sends it, as a point
 * of the sheet in units: the stage has the trackpad's proportions (file 07 section 4.1), so the
 * point is (x × width, y × height) on the stage, and the camera puts the stage's centre at
 * (cx, cy) with `p` px to a unit.
 */
export function padToSheet(x, y, camera, stage) {
  return {
    x: camera.cx + (x * stage.width - stage.width / 2) / camera.p,
    y: camera.cy + (y * stage.height - stage.height / 2) / camera.p,
  };
}

/** The point of the trackpad, from 0 to 1 from its upper left, that stands over a point of the sheet. */
export function sheetToPad(x, y, camera, stage) {
  return {
    x: (stage.width / 2 + (x - camera.cx) * camera.p) / stage.width,
    y: (stage.height / 2 + (y - camera.cy) * camera.p) / stage.height,
  };
}

/** The distance from a point of the sheet to the nearest point of a tile's block, in units: 0 inside it. */
export function offBlock(x, y, i, j, w) {
  const dx = Math.max(i - x, 0, x - (i + w));
  const dy = Math.max(2 * j - y, 0, y - (2 * j + 2));
  return Math.hypot(dx, dy);
}

/**
 * How long the record of a touch is kept after the touch ends, in ms (round 5d): so that a click's up
 * that comes after its touch has lifted still finds in it where the line stood at the release and how
 * far the finger slid.
 */
export const KEPT_AFTER_MS = 300;

/**
 * The finger's rule of the lift, over one scene's selection. `select(tile, by)` changes the
 * selection where `tile` differs from it, and is the page's; this keeps, for the touch in hand,
 * what was selected when it began.
 *
 * In round 5d's legs (`reset(true)`; the plan of round 5d, section 2, "The line, under the finger")
 * two things differ. A `move` over paper leaves the line where it is, so that within a touch paper
 * keeps the last tile, at any distance; a `down` over paper still puts the line on nothing. And the
 * finger keeps the touch's record, every `down` and `move` it takes from the touch's `down` to its
 * `up` or `cancel`, each sample with its `at` on the application's clock, its point on the trackpad
 * (`x` and `y` from 0 to 1 from its upper left), the camera of the frame on the stage when it was
 * taken, the tile under its point at that camera or -1 for paper (`raw`), the line's tile after it
 * (`line`), and whether it changed the line (`changed`). Nothing of the touch is dropped while it is
 * down. The record is kept for `KEPT_AFTER_MS` after the touch ends (`keptOf`), and emptied when a
 * new touch begins, at the start of every leg (`reset`), and as `free` changes the sheet
 * (`restart`). The lift's take-back is the page's, from this record (`takeBack`). Every leg of 5a to
 * 5c resets it without, and takes the touches exactly as before, keeping no record.
 *
 * Round 6 (the plan of round 6, section 2.4) adds the hold of a slip. Where a press forgave a slip
 * (`slipOf`) and the page took the line back, `tookBack` writes the take-back into the record and holds
 * the tile slipped onto (`hold`): while it is held, a `move` on it moves no line, a `move` over paper
 * keeps the hold, and a `move` on any other tile ends it and is taken as any move is (file 08 section
 * 4.8, "A slip as the pad goes down"). The hold is null wherever round 6 has not set it, and every
 * `down`, `up`, `cancel`, `reset` and `restart` sets it to null, so that a finger on which `tookBack` is
 * never called takes every message as before.
 */
export class Finger {
  constructor() {
    /** How many touches the finger has taken since the page began, which names each touch (`touch`). */
    this.touches = 0;
    this.reset();
  }

  /**
   * Takes one of the pen's messages, `{ kind, x, y, at }`, with `under(x, y)` the tile under a point
   * of the trackpad (-1 over paper, or null where a touch selects nothing at this `p`), `now` the
   * selection, and `select(tile, by)` to change it, which gives whether it changed; `camera`, the
   * camera of the frame on the stage, is kept with each sample in round 5d's legs. Returns nothing.
   */
  take(event, under, now, select, camera = null) {
    if (event.kind === "down") {
      this.down = true;
      this.began = now();
      this.touches += 1;
      this.touch = this.touches;
      this.record = [];
      this.endedAt = null;
      this.clicked = null;
      this.hold = null;
      const tile = under(event.x, event.y);
      const changed = tile !== null && select(tile, "down") === true;
      this.note(event, tile, now(), changed, camera);
    } else if (event.kind === "move") {
      if (!this.down) return;
      const tile = under(event.x, event.y);
      // Round 6, after a slip's take-back: the held tile moves no line, paper keeps the hold, and any
      // other tile ends it. With no hold, as built. A point at which a touch selects nothing (null)
      // keeps the hold and moves no line, as ever (the builder's choice: round 6 never comes so far
      // out).
      if (this.hold !== null && tile !== null && tile >= 0) {
        if (tile === this.hold) {
          this.note(event, tile, now(), false, camera);
          return;
        }
        this.hold = null;
      }
      // In round 5d's legs paper keeps the line: a move over paper changes nothing.
      const changed = tile !== null && !(this.paper && tile < 0) && select(tile, "move") === true;
      this.note(event, tile, now(), changed, camera);
    } else if (event.kind === "up") {
      // What was selected just before the lift stays selected; the lift's own point is not read.
      if (this.down) this.endedAt = event.at;
      this.down = false;
      this.hold = null;
    } else if (event.kind === "cancel") {
      if (this.down) {
        select(this.began, "cancel");
        this.endedAt = event.at;
      }
      this.down = false;
      this.hold = null;
    }
  }

  /**
   * Round 6, after a press forgave a slip from `from` onto `onto` at `T` (`slipOf`) and the page put the
   * line back on `from`: appends the take-back to the record, one sample with the line on `from`,
   * `changed` and `back` true, the point, camera and `raw` of the record's last sample, and its `at` the
   * later of `T` and that sample's (both on the application's clock, so that the record stays in order
   * of time); and holds `onto` (`hold`). What later reads the record, a second press of the touch or the
   * `at_release` of the click's up, then finds the line that is shown. On an empty record it does nothing.
   */
  tookBack(from, onto, T) {
    const last = this.record[this.record.length - 1];
    if (last === undefined) return;
    this.record.push({
      at: Math.max(T, last.at),
      x: last.x,
      y: last.y,
      camera: last.camera ? { cx: last.camera.cx, cy: last.camera.cy, p: last.camera.p } : null,
      raw: last.raw,
      line: from,
      changed: true,
      back: true,
    });
    this.hold = onto;
  }

  /** Keeps one sample of the touch in hand, in round 5d's legs alone. */
  note(event, tile, line, changed, camera) {
    if (!this.paper) return;
    this.record.push({
      at: event.at,
      x: event.x,
      y: event.y,
      camera: camera ? { cx: camera.cx, cy: camera.cy, p: camera.p } : null,
      raw: tile ?? -1,
      line,
      changed,
    });
  }

  /**
   * The record of the touch named `touch`, where it is still kept at the moment `at`: while that touch
   * is down, and for `KEPT_AFTER_MS` after it ended; null where another touch has begun since, or where
   * it is no longer kept.
   */
  keptOf(touch, at) {
    if (touch === null || touch !== this.touch) return null;
    if (this.down || (this.endedAt !== null && at - this.endedAt <= KEPT_AFTER_MS)) return this.record;
    return null;
  }

  /**
   * In `free`, as the page changes the sheet (round 5d): the record is emptied and the touch kept in
   * hand. The page's script has just cleared the line, so what was selected when the touch began is
   * the new sheet's nothing, to which a cancel goes back.
   */
  restart() {
    this.record = [];
    this.began = -1;
    this.hold = null;
  }

  /**
   * Forgets the touch in hand, as at the start of a leg: in round 5d's legs with `paper`, which keeps
   * the line over paper and keeps the record; in every other leg without, as built.
   */
  reset(paper = false) {
    this.down = false;
    this.began = -1;
    this.paper = paper;
    /** The touch in hand or the last one, by its number, or null; when it ended, on the application's clock, or null while down. */
    this.touch = null;
    this.endedAt = null;
    this.record = [];
    /** The number of the last click whose down came within the touch, or null (a `lift` line's `after_click`). */
    this.clicked = null;
    /** Round 6: the tile a slip's take-back holds, on which a `move` moves no line, or null (`tookBack`). */
    this.hold = null;
  }
}

// ---------------------------------------------------------------- round 5d: the take-back and the pick

/** How far back a tap-to-click looks for the lift whose tile it picks, in ms (the plan of round 5d, section 2, item 7). */
export const TAP_LIFT_MS = 300;
/** How far back the candidate `longest` looks, in ms: twice the take-back's W, as round 5c's replay of the lifts looked. */
export const LONGEST_MS = 600;
/** The W of each candidate take-back reckoned back from a press, in ms; each with `TAKE_BACK`'s X and E. */
export const CANDIDATE_W = Object.freeze({ back300: 300, back150: 150, back100: 100 });
/** The two values of the rule in force, by the names of the `click` line's fields. */
export const CLICK_RULES = Object.freeze(["at_press", "back300"]);

/**
 * A distance in mm cut to three decimals (the form of round 5d, "Distances"): the greatest number of
 * three decimals that is not above it, so 0.19996 is 0.199. The take-back compares the measures so cut,
 * and the line writes them. A millionth of a thousandth is added before the cut, so that a measure
 * that is a whole number of thousandths, worked out with the error of floating point just below it
 * (0.2 as 0.19999999999999998), is not cut a thousandth lower.
 */
export function cut3(mm) {
  return Math.floor(mm * 1000 + 1e-6) / 1000;
}

/** The index of the last sample of `record` whose `at` is at or before `at`, or -1 where every sample is later. */
function lastAtOrBefore(record, at) {
  for (let k = record.length - 1; k >= 0; k--) if (record[k].at <= at) return k;
  return -1;
}

/** The straight distance between two samples, in mm of the trackpad: across by `pad.width`, down by `pad.height`. */
function mmBetween(a, b, pad) {
  return Math.hypot((a.x - b.x) * pad.width, (a.y - b.y) * pad.height);
}

/**
 * The distance in mm of the trackpad from a sample's point to the nearest point of a block, the block
 * `{ i, j, w }` (from i to i + w across and from 2j to 2j + 2 down, in units) taken onto the trackpad
 * as `sheetToPad` takes it, with the sample's own camera; 0 inside it. The mapping is the same along
 * each axis alone, so the nearest point is the sample's point held within the block on each axis.
 */
function offMm(sample, block, pad, stage) {
  const lo = sheetToPad(block.i, 2 * block.j, sample.camera, stage);
  const hi = sheetToPad(block.i + block.w, 2 * block.j + 2, sample.camera, stage);
  const dx = Math.max(lo.x - sample.x, 0, sample.x - hi.x);
  const dy = Math.max(lo.y - sample.y, 0, sample.y - hi.y);
  return Math.hypot(dx * pad.width, dy * pad.height);
}

/** Whether two cameras are the same: the same centre and the same `p`. Where either is unknown, nothing says they differ. */
function sameCamera(a, b) {
  if (!a || !b) return true;
  return a.cx === b.cx && a.cy === b.cy && a.p === b.p;
}

/**
 * The take-back (the plan of round 5d, section 2, "The take-back, exactly"), given a touch's `record`
 * and a moment `T` on the application's clock: `rule` is `{ w, x, e }` (W in ms, X and E in mm);
 * `geometry` is `{ pad, stage, camera, blockOf }`, the trackpad's size in mm (`width`, `height`), the
 * stage's in px, the camera of the frame on the stage at `T`, and `blockOf(tile)`, a tile's block
 * `{ i, j, w }`; `line` is the line's tile now, which an empty record gives. Tiles are by `ord`, -1 for
 * none. Gives:
 *
 * - `shown`, the line's tile after the last sample at or before `T` (the first sample standing for `T`
 *   where `T` comes before it), and `raw`, the tile under that sample's point, paper not kept;
 * - `earlier`, the line's tile after the window's first sample, which is the last sample at or before
 *   `T − W`, or the touch's first sample where it has none so early (`young` 1);
 * - `pathMm`, the sum of the straight distances between the successive samples of the window, up to the
 *   last at or before `T`, and `depthMm`, the greatest distance over the same samples from a sample's
 *   point to the nearest point of `earlier`'s block, each at its own camera, or null where `earlier` is
 *   none; each cut to three decimals (`cut3`);
 * - `sinceMs`, `T` less the `at` of the last sample at or before `T` at which the line changed, or null
 *   where none did;
 * - `cam`, 1 where the camera at `T` is not that of the window's first sample;
 * - `acted`, true where `earlier` is a tile other than `shown`, `pathMm` is under X and `depthMm` under
 *   E; and `gives`, `earlier` where it acted and `shown` otherwise.
 *
 * Where the record holds no sample, which happens only after `restart` and before the finger has
 * moved, it gives the line's tile and does not act: `young` 1, `pathMm` 0, `cam` 0, and none for
 * `raw`, `earlier`, `depthMm` and `sinceMs`.
 */
export function takeBack(record, T, rule, geometry, line = -1) {
  if (record.length === 0) {
    return { shown: line, raw: -1, earlier: -1, young: 1, pathMm: 0, depthMm: null, sinceMs: null, cam: 0, acted: false, gives: line };
  }
  const last = Math.max(lastAtOrBefore(record, T), 0);
  const from = lastAtOrBefore(record, T - rule.w);
  const young = from < 0 ? 1 : 0;
  const first = Math.min(Math.max(from, 0), last);
  const shown = record[last].line;
  const earlier = record[first].line;
  let path = 0;
  for (let k = first + 1; k <= last; k++) path += mmBetween(record[k - 1], record[k], geometry.pad);
  let depth = null;
  if (earlier >= 0) {
    const block = geometry.blockOf(earlier);
    depth = 0;
    for (let k = first; k <= last; k++) depth = Math.max(depth, offMm(record[k], block, geometry.pad, geometry.stage));
  }
  let sinceMs = null;
  for (let k = last; k >= 0; k--) {
    if (record[k].changed) {
      sinceMs = T - record[k].at;
      break;
    }
  }
  const pathMm = cut3(path);
  const depthMm = depth === null ? null : cut3(depth);
  const cam = sameCamera(geometry.camera, record[first].camera) ? 0 : 1;
  const acted = earlier >= 0 && earlier !== shown && pathMm < rule.x && depthMm < rule.e;
  return { shown, raw: record[last].raw, earlier, young, pathMm, depthMm, sinceMs, cam, acted, gives: acted ? earlier : shown };
}

/**
 * The candidate `longest`: the tile the line stood on longest in the `span` ms before `T`, within the
 * touch, as round 5c's replay of the lifts reckoned it. Each sample's line holds from its `at` to the
 * next sample's, the last to `T`; the time before the window's first sample counts for the line after
 * the last sample at or before `T − span`, and none before the touch's first sample. Nothing counts as
 * no tile; where two tiles stood alike, the one met first. -1 where no tile stood.
 */
export function longest(record, T, span = LONGEST_MS) {
  if (record.length === 0) return -1;
  const end = Math.max(T, record[0].at);
  const t0 = end - span;
  const i0 = Math.max(lastAtOrBefore(record, t0), 0);
  const time = new Map();
  let cur = record[i0].line;
  let from = Math.max(t0, record[0].at);
  for (let k = i0 + 1; k < record.length && record[k].at <= end; k++) {
    time.set(cur, (time.get(cur) ?? 0) + record[k].at - from);
    cur = record[k].line;
    from = record[k].at;
  }
  time.set(cur, (time.get(cur) ?? 0) + end - from);
  let best = -1;
  let most = -Infinity;
  for (const [tile, ms] of time) {
    if (tile >= 0 && ms > most) {
      best = tile;
      most = ms;
    }
  }
  return best;
}

/**
 * The line's tile after the last sample of `record` at or before `at`, the first sample standing for
 * `at` where `at` comes before it, and `line` where the record is empty: a click's `at_release`.
 */
export function lineAt(record, at, line = -1) {
  if (record.length === 0) return line;
  return record[Math.max(lastAtOrBefore(record, at), 0)].line;
}

/**
 * The slip of a press (round 6; file 08 section 4.8, "A slip as the pad goes down"; the plan of round 6,
 * section 2.4), over the record of the touch in hand at the press's `T`, with `settleMs` the
 * `press_settle_ms` in force (`PRESS_SETTLE_MS` of `kept.js`): `{ from, onto }` where the line came onto
 * the tile `onto` less than `settleMs` before `T`, from the tile `from` on which it had stood in that
 * touch for `settleMs` or more; else null. With `i` the last sample at or before `T` and `c` the last
 * sample at or before `i` that changed the line: null where there is no `i` or no `c`, where `c` is the
 * touch's first sample (a slip never crosses a touch's `down`), or where `c` is a take-back's sample
 * (`back`), which is no point of a touch. `onto` is `c`'s line and `from` the line of the sample before
 * it, and both must be tiles and differ. The stand on `from` runs from `b`, the last sample before `c`
 * that changed the line (a take-back's among them), or the touch's first sample where none did, to `c`.
 */
export function slipOf(record, T, settleMs) {
  const i = lastAtOrBefore(record, T);
  let c = i;
  while (c >= 0 && !record[c].changed) c -= 1;
  if (c <= 0 || record[c].back === true) return null;
  const onto = record[c].line;
  const from = record[c - 1].line;
  if (onto < 0 || from < 0 || onto === from) return null;
  if (!(T - record[c].at < settleMs)) return null;
  let b = c - 1;
  while (b > 0 && !record[b].changed) b -= 1;
  if (!(record[c].at - record[b].at >= settleMs)) return null;
  return { from, onto };
}

/**
 * The path of a touch between two moments, in mm of the trackpad, uncut: the sum of the straight
 * distances between successive samples from the last at or before `from` (the touch's first where it
 * has none so early) to the last at or before `to`; 0 for an empty record. A click's `slid_mm`, from its
 * down to its up.
 */
export function pathBetween(record, from, to, pad) {
  if (record.length === 0) return 0;
  const last = Math.max(lastAtOrBefore(record, to), 0);
  const first = Math.min(Math.max(lastAtOrBefore(record, from), 0), last);
  let path = 0;
  for (let k = first + 1; k <= last; k++) path += mmBetween(record[k - 1], record[k], pad);
  return path;
}

/**
 * The rule in force for a click in a leg (the plan of round 5d, section 2, "One kept value names the
 * rule"): `rule`, `CLICK_RULE` unless given, in every case but one; the other value only where
 * `scripted` is true and the leg's `entry` (its entry among round 5d's parts) carries `scriptedRule:
 * "other"`, which a scripted run's `click-tempt` alone does. This is the one reader of `scriptedRule`:
 * no key, panel or leg changes the rule, so in the owner's sitting every leg runs on `CLICK_RULE`.
 */
export function ruleOf(entry, scripted, rule = CLICK_RULE) {
  if (scripted === true && entry !== null && entry !== undefined && entry.scriptedRule === "other") {
    return rule === "at_press" ? "back300" : "at_press";
  }
  return rule;
}

/**
 * A click's effect (the plan of round 5d, section 2, "The pick", item 2): `none` wherever `why` is not
 * `none`; otherwise, from the tile picked before (`before`) and the tile the click picks (`picked`), by
 * `ord` with -1 for none: `select` where nothing was picked and a tile is; `move` where another tile is;
 * `keep` where the same tile is, so that a click does not toggle; `clear` where none is and a tile was;
 * else `none`.
 */
export function effectOf(why, before, picked) {
  if (why !== "none") return "none";
  if (picked >= 0) return before < 0 ? "select" : picked === before ? "keep" : "move";
  return before >= 0 ? "clear" : "none";
}

/**
 * What a click's down picks, and every field of its `click` line from `at_press` to `why` (the plan of
 * round 5d, section 2, "The pick, made by a click", and the form's `click` line). Given:
 *
 * - `T`, the click message's `at`; `how` (`press`, `tap` or `unknown`) and `fingers`, the message's;
 * - `rule`, the rule in force for the leg (`ruleOf`); `leg`, whether a leg of round 5d runs;
 * - `inHand`, whether the page holds a touch in hand, and `record`, its record;
 * - `line`, the line's tile at `T`, and `before`, the tile picked before;
 * - `lastLift`, the last `lift` of the leg as `{ n, upAt, left }`, or null;
 * - `geometry`, as `takeBack` takes it, and `takeBackRule`, `TAKE_BACK` unless given;
 * - `tapPicks`, whether a tap-to-click picks, true unless given; round 6 alone gives false (the plan of
 *   round 6, section 2.3).
 *
 * Gives `{ rule, atPress, raw, earlier, young, pathMm, depthMm, sinceMs, cam, back300, back150, back100,
 * longest, liftN, picked, effect, why }`, tiles by `ord` with -1 for none and numbers null for none.
 *
 * - With no leg of 5d, nothing is reckoned: `why` is `leg`.
 * - With `tapPicks` false, a tap-to-click reckons nothing and picks nothing, whatever the count of
 *   fingers: `why` is `tap` and every other field is as it starts (file 08 section 4.8, "A light tap
 *   only moves the line"). A press is as below, `unknown` among them.
 * - A tap-to-click reckons nothing from a record: it picks the `left` of the last lift where that lift's
 *   `upAt` is no more than `TAP_LIFT_MS` before `T`, whatever the rule (`liftN`).
 * - A press (`press`, or `unknown`, which is taken as one) with no touch in hand gives the line's tile
 *   as `atPress` and nothing more; with a touch in hand, `atPress` and every measure are the take-back's
 *   at `T` with W of 300 ms, and the three candidates the take-back's with W of 300, 150 and 100 ms.
 * - `why` is the first that holds: `fingers` with two or more fingers down; `no_record` for a press with
 *   no touch in hand or an empty record; `no_touch` for a tap-to-click with no lift so lately; `none`.
 * - `picked` is none wherever `why` is not `none`; else the lift's `left` for a tap-to-click, and for a
 *   press the tile its `rule` names: `atPress` under `at_press`, `back300` under `back300`.
 */
export function pickOf({ T, how, fingers, rule, leg, inHand, record, line, before, lastLift, geometry, takeBackRule = TAKE_BACK, tapPicks = true }) {
  const out = {
    rule,
    atPress: -1,
    raw: -1,
    earlier: -1,
    young: null,
    pathMm: null,
    depthMm: null,
    sinceMs: null,
    cam: null,
    back300: -1,
    back150: -1,
    back100: -1,
    longest: -1,
    liftN: null,
    picked: -1,
    effect: "none",
    why: "leg",
  };
  if (!leg) return out;
  const press = how !== "tap";
  if (!press && !tapPicks) {
    out.why = "tap";
    out.effect = effectOf(out.why, before, out.picked);
    return out;
  }
  let near = null;
  if (!press) {
    near = lastLift !== null && lastLift !== undefined && T - lastLift.upAt <= TAP_LIFT_MS ? lastLift : null;
    out.liftN = near === null ? null : near.n;
  } else if (!inHand) {
    out.atPress = line;
  } else {
    const at300 = takeBack(record, T, { ...takeBackRule, w: CANDIDATE_W.back300 }, geometry, line);
    out.atPress = at300.shown;
    out.raw = at300.raw;
    out.earlier = at300.earlier;
    out.young = at300.young;
    out.pathMm = at300.pathMm;
    out.depthMm = at300.depthMm;
    out.sinceMs = at300.sinceMs;
    out.cam = at300.cam;
    out.back300 = at300.gives;
    out.back150 = takeBack(record, T, { ...takeBackRule, w: CANDIDATE_W.back150 }, geometry, line).gives;
    out.back100 = takeBack(record, T, { ...takeBackRule, w: CANDIDATE_W.back100 }, geometry, line).gives;
    out.longest = longest(record, T);
  }
  if (fingers >= 2) out.why = "fingers";
  else if (press && (!inHand || record.length === 0)) out.why = "no_record";
  else if (!press && near === null) out.why = "no_touch";
  else out.why = "none";
  if (out.why === "none") out.picked = press ? (rule === "back300" ? out.back300 : out.atPress) : near.left;
  out.effect = effectOf(out.why, before, out.picked);
  return out;
}
