// The pure rules of round 6 (the plan of round 6, sections 2.2, 2.7, 2.8 and 4): what the leg gives
// the families, the point that a change of distance keeps, the limit of a slide, the latch of a pinch,
// the dropping of a slide's coasting, and the glide. Round 6's leg alone calls them, behind its
// switch; no other round reads this module. It imports nothing of the window, so that a script can
// try it under node.
//
// Two names are easy to cross. The page's `scene.selected` is the tile the blue line is round, the
// text's tile under the finger; the text's selected tile is `scene.picked`. Here "the line" is the
// one and "the pick" the other. A tile is its `ord`, -1 for none; a time is in ms. A camera is
// `{ cx, cy, p }`: the point of the sheet at the stage's centre, in units, and `p` px to a unit. A
// stage has its `width` and `height` in px.

import { FAMILY_REST_MS } from "./kept.js";

/** `glide_ms`, file 08 section 4.16's value: how long a glide takes, in ms. */
export const GLIDE_MS = 400;
/** The longest pause between two `magnify` messages of one pinch, in ms; a longer one begins a new pinch (2.7). */
export const PINCH_GAP_MS = 300;
/**
 * A pen's `down` that comes this long or less after the latch's last `magnify`, in ms, is the brush of a
 * finger as the pinch lifts and no touch: it drops no latch and ends no glide (2.7; the lead's decision 2).
 */
export const PINCH_BRUSH_MS = 80;
/**
 * A key's glide begins to drop the coasting of an earlier slide where the last `scroll` came this long or
 * less before the key's press, in ms; and the dropping ends at a `scroll` that comes more than this after
 * the one before it (2.8; the lead's decision 3).
 */
export const SLIDE_GAP_MS = 100;
/** The dropping ends at a `scroll` that comes more than this after one of zero deltas, in ms (2.8). */
export const SLIDE_AFTER_END_MS = 30;
/** The ceiling of a stretch of round 6, in s: its only end of its own (section 1). */
export const STRETCH_MAX_S = 300;

const clamp = (p, min, max) => Math.min(max, Math.max(min, p));

// ---------------------------------------------------------------- the point kept (2.7)

/** A tile's middle in units: `(ti + tw / 2, 2 tj + 1)`, from the scene's blocks. */
export function middleOf(scene, tile) {
  return { x: scene.ti[tile] + scene.tw[tile] / 2, y: 2 * scene.tj[tile] + 1 };
}

/**
 * Whether a middle `M` is on the stage at `camera`: within half the stage's width and half its
 * height of the centre, each in units, both bounds inclusive.
 */
export function middleOnStage(M, camera, stage) {
  return Math.abs(M.x - camera.cx) <= stage.width / (2 * camera.p) && Math.abs(M.y - camera.cy) <= stage.height / (2 * camera.p);
}

/**
 * The case of a change of distance, the first that holds: `pick`, a pick whose middle is on the stage,
 * whose middle is kept; `glide`, a pick whose middle is off it, to which the view glides; `line`, no pick
 * and the line on a tile whose middle is on the stage, whose middle is kept; `free`, otherwise, where a
 * pinch keeps the point between the fingers and a key the centre of the stage, with `tile` -1. `camera`
 * is the camera as it stands, not the copy of the frame last drawn.
 */
export function keepCase({ picked, line, scene, camera, stage }) {
  if (picked >= 0) {
    return { kind: middleOnStage(middleOf(scene, picked), camera, stage) ? "pick" : "glide", tile: picked };
  }
  if (line >= 0 && middleOnStage(middleOf(scene, line), camera, stage)) return { kind: "line", tile: line };
  return { kind: "free", tile: -1 };
}

/**
 * The camera after a change of distance to `next`, held from `min` to `max`, that keeps the middle `M`
 * where it stands on the stage: `p' = clamp(next)` and `c' = M + (c - M) p / p'`. A new object; the
 * disc that holds the sheet does not pull it back (it gives way to a kept point).
 */
export function keepAt(camera, M, next, min, max) {
  const p = clamp(next, min, max);
  const k = camera.p / p;
  return { cx: M.x + (camera.cx - M.x) * k, cy: M.y + (camera.cy - M.y) * k, p };
}

/**
 * The centre a slide may give the stage, from the centre `before` to `after` (each `{ cx, cy }`, about
 * the sheet's middle), with `r` the radius of the disc that holds the sheet: where `after` lies outside
 * the disc and further out than `before`, it is pulled along its own direction to the length of the
 * greater of `r` and `before`'s, so that the sheet never jumps back and a slide never takes it further
 * out than it stands. Otherwise `after`. A change of distance in the case `free` is held so too.
 */
export function slideLimit(before, after, r) {
  const out = Math.hypot(after.cx, after.cy);
  const was = Math.hypot(before.cx, before.cy);
  if (out > r && out > was) {
    const length = Math.max(r, was);
    return { cx: (after.cx * length) / out, cy: (after.cy * length) / out };
  }
  return { cx: after.cx, cy: after.cy };
}

// ---------------------------------------------------------------- the latch of a pinch (2.7)

/**
 * The latch of a pinch after one event, on the application's clock. `latch` is null or `{ last, kind,
 * tile }`: the time of its last `magnify`, and the case and tile it holds, which the caller fills from
 * `keepCase` where `fresh`. `event` is `{ kind, at, dx, dy }`, of the kinds `magnify`, `down` (the pen's),
 * `scroll` (one that `dropOf` applies) and `hands` (`setHands`, or a glide that ends in any way but by
 * arriving). Gives `{ latch, fresh, brush }`:
 *
 * - a `magnify` that finds no latch, or one whose last `magnify` is more than `PINCH_GAP_MS` old, sets a
 *   new one (`fresh`, with `kind` null and `tile` -1 until the caller fills them); any other belongs to
 *   the latch in force, whose last `magnify` it becomes;
 * - a `down` `PINCH_BRUSH_MS` or less after the latch's last `magnify` is a brush: the latch stands as it
 *   was; any other `down` drops it;
 * - a `scroll` with a delta that is not zero drops it, one of zero deltas leaves it as it was;
 * - `hands` drops it.
 */
export function latchOf(latch, event) {
  const none = { latch, fresh: false, brush: false };
  if (event.kind === "magnify") {
    if (latch === null || event.at - latch.last > PINCH_GAP_MS) {
      // A fresh latch holds no case until the caller fills it: `kind` null, `tile` -1 (the builder's
      // choice).
      return { latch: { last: event.at, kind: null, tile: -1 }, fresh: true, brush: false };
    }
    return { latch: { ...latch, last: event.at }, fresh: false, brush: false };
  }
  if (event.kind === "down") {
    if (latch !== null && event.at - latch.last <= PINCH_BRUSH_MS) return { latch, fresh: false, brush: true };
    return { latch: null, fresh: false, brush: false };
  }
  if (event.kind === "scroll") return event.dx !== 0 || event.dy !== 0 ? { latch: null, fresh: false, brush: false } : none;
  if (event.kind === "hands") return { latch: null, fresh: false, brush: false };
  return none;
}

// ---------------------------------------------------------------- the coasting of a slide (2.8)

/**
 * The dropping of an earlier slide's coasting after one event, every `at` on the application's clock.
 * `drop` is `{ dropping, last, zero }`: whether `scroll` events are being dropped, the time of the last
 * `scroll` received (null before the first), and whether that `scroll` had both deltas zero. `event` is
 * `{ kind, at, dx, dy }` of the kinds `glide` (a key's glide begins, `at` the key's press), `down` (the
 * pen's) and `scroll`, which is given every one, dropping or not. Gives `{ drop, apply }`, `apply` being
 * whether a `scroll` is to be treated as having come; false for any other event.
 *
 * - A glide begins the dropping where the last `scroll` came `SLIDE_GAP_MS` or less before it.
 * - The dropping ends with the first of: a `down`; a `scroll` more than `SLIDE_GAP_MS` after the `scroll`
 *   before it; a `scroll` more than `SLIDE_AFTER_END_MS` after the `scroll` before it, where that one had
 *   both deltas zero. That `scroll` and those after it are applied. The zero that counts is the one just
 *   before, never an earlier one.
 */
export function dropOf(drop, event) {
  if (event.kind === "glide") {
    // A glide while the dropping runs leaves it running: 2.8 names no glide among its ends (the builder's
    // choice).
    const near = drop.last !== null && event.at - drop.last <= SLIDE_GAP_MS;
    return { drop: { ...drop, dropping: drop.dropping || near }, apply: false };
  }
  if (event.kind === "down") return { drop: { ...drop, dropping: false }, apply: false };
  if (event.kind !== "scroll") return { drop, apply: false };
  let dropping = drop.dropping;
  if (dropping && drop.last !== null) {
    const gap = event.at - drop.last;
    if (gap > SLIDE_GAP_MS || (drop.zero && gap > SLIDE_AFTER_END_MS)) dropping = false;
  }
  return { drop: { dropping, last: event.at, zero: event.dx === 0 && event.dy === 0 }, apply: !dropping };
}

// ---------------------------------------------------------------- the glide (2.8)

/** The offset of `M` from the centre of the stage at `camera`, in px: `(M - c) p`. */
const offsetOf = (M, camera) => ({ x: (M.x - camera.cx) * camera.p, y: (M.y - camera.cy) * camera.p });

/**
 * A glide begun at `at` on the leg's clock, toward the middle `M` of `tile`, from `camera` as it stands:
 * `{ tile, M, t0, o0, p0, p1, place, dist }`, `o0` the offset of `M` from the stage's centre in px. By a
 * key (`by` "key"), the distance goes from `p0` to `p1 = clamp(p × step)` with the place, `dist` true; by
 * a pinch, the place alone moves and the fingers have the distance, `dist` false, `p1` equal to `p0` and
 * read by nothing (`step` is read for a key alone).
 */
export function glideStart({ camera, tile, M, at, by, step, min, max }) {
  const key = by === "key";
  return {
    tile,
    M: { x: M.x, y: M.y },
    t0: at,
    o0: offsetOf(M, camera),
    p0: camera.p,
    p1: key ? clamp(camera.p * step, min, max) : camera.p,
    place: true,
    dist: key,
  };
}

/**
 * The glide after a press of `=` or `-` that is no repeat, while it runs, at `at` with `camera` the view
 * as it stands: a new start from where the view stands (`t0`, `o0` and `p0` taken anew), `dist` true,
 * and `p1` multiplied or divided by the step from the distance the glide was going to where `dist` was
 * true, and from the distance as it stands where it was false (a pinch had the distance).
 */
export function glideKey(glide, { camera, at, step, min, max }) {
  const from = glide.dist ? glide.p1 : camera.p;
  return {
    ...glide,
    t0: at,
    o0: offsetOf(glide.M, camera),
    p0: camera.p,
    p1: clamp(from * step, min, max),
    place: true,
    dist: true,
  };
}

/** The glide once a `magnify` has come while it runs: the fingers have the distance, `dist` false; the place goes on by the clock. */
export function glideMagnify(glide) {
  return { ...glide, dist: false };
}

/**
 * The view a glide gives at `at` on the leg's clock, `p` being the camera's distance as it stands, read
 * where `dist` is false: `s` the smooth step `t² (3 - 2t)` of `t = clamp((at - t0) / GLIDE_MS, 0, 1)`;
 * where `dist`, `p = p0 (p1 / p0)^s`, the distance by equal ratios; `c = M - o0 (1 - s) / p`, so that
 * the middle travels in a straight line on the stage to its centre. Gives `{ camera, arrived }`; at
 * `s = 1` it has arrived, `c = M` and, where `dist`, `p = p1`.
 */
export function glideAt(glide, at, p) {
  const t = clamp((at - glide.t0) / GLIDE_MS, 0, 1);
  if (t >= 1) return { camera: { cx: glide.M.x, cy: glide.M.y, p: glide.dist ? glide.p1 : p }, arrived: true };
  const s = t * t * (3 - 2 * t);
  const now = glide.dist ? glide.p0 * (glide.p1 / glide.p0) ** s : p;
  return {
    camera: { cx: glide.M.x - (glide.o0.x * (1 - s)) / now, cy: glide.M.y - (glide.o0.y * (1 - s)) / now, p: now },
    arrived: false,
  };
}

// ---------------------------------------------------------------- the families (2.2)

/**
 * What the leg gives `Lights.frame` in a frame of round 6 (2.2), at `at` on the leg's clock, from the
 * pick, the line's tile (`line`, `scene.selected`), when and by what the line last came onto it
 * (`lineAt`, `scene.selectedAt`, which a move over paper beside the word sets anew, and `lineBy`),
 * whether a finger is down, the time of the pen's last `down` on the leg's clock or null, and what the
 * leg holds as lit (`shown`, `{ kind: "pick" | "line" | "none", tile }`). Gives `{ tile, since, rest,
 * by, on, leave, next }`: the tile to give as the scene's `selected`, `since`, `rest`, `by` and `on`
 * for `Lights.frame`; `leave`, that the leg is to call `lights.leave` first where `lights.arriving` is
 * set; and `next`, from which `lightsShown` makes the `shown` of the frame after. Resting is a finger
 * down with the line on a tile and `at` at least `family_rest_ms` after the later of `lineAt` and
 * `downAt`. The first rule that holds:
 *
 * 1. a word is picked: its families, at once (`since` now, `rest` 0, `by` "pick", `on`), and `next`
 *    the pick's, built or not;
 * 2. no pick and `shown` a pick's (the pick was let go since the last frame): where the line is on that
 *    tile and resting, nothing leaves and `next` is the line's on it; otherwise `leave`, and `next` none;
 * 3. no pick and `shown` the line's: `next` the same where the line is still on that tile, else none;
 * 4. no pick and nothing shown: `next` none.
 *
 * In 2 to 4 the tile is the line's, `since` the later of `lineAt` and `downAt`, `rest` `family_rest_ms`,
 * `by` `lineBy`, and `on` where a finger is down or `next` is the line's on this tile. A `next` of the
 * kind `none` carries the line's tile.
 */
export function lightsFor({ at, picked, line, lineAt, lineBy, down, downAt, shown }) {
  if (picked >= 0) return { tile: picked, since: at, rest: 0, by: "pick", on: true, leave: false, next: { kind: "pick", tile: picked } };
  const since = downAt === null || downAt === undefined ? lineAt : Math.max(lineAt, downAt);
  const resting = Boolean(down) && line >= 0 && at - since >= FAMILY_REST_MS;
  const none = { kind: "none", tile: line };
  let next = none;
  let leave = false;
  if (shown.kind === "pick") {
    if (line === shown.tile && resting) next = { kind: "line", tile: line };
    else leave = true;
  } else if (shown.kind === "line" && line === shown.tile) {
    next = { kind: "line", tile: line };
  }
  const on = Boolean(down) || (next.kind === "line" && next.tile === line);
  return { tile: line, since, rest: FAMILY_REST_MS, by: lineBy, on, leave, next };
}

/**
 * What the leg holds as lit for the frame after, from `next` of `lightsFor` and what `Lights.frame`
 * returned (`built`, 1 where it lit a family): the line's tile where `next` is none and a family was
 * built, so that a rest's families are the line's; `next` otherwise.
 */
export function lightsShown(next, built) {
  return next.kind === "none" && built === 1 ? { kind: "line", tile: next.tile } : next;
}
