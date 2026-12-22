// What a scripted run makes of the pixels it reads back of round 5d's two marks (harness/F.6/SESSION.md,
// "Round 5d's lines", `marker-check`): which pixels of a plate a reading is of, and which of them it
// names. The page draws and reads the frame (`main.js`), and nothing here draws or reads a pixel, so that
// the choosing can be tried without a window. A colour here is a list of its three channels, 0 to 255.

import { BLANK, channels } from "./draw.js";

/** Azurite of file 07 section 4.20, `#1E5AA8`, as its three channels. */
export const AZURITE = [30, 90, 168];

/** The greatest difference of one channel between two colours. */
export const apartBy = (a, b) => Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2]));

/** The mixes of Azurite and Blank, `A + a × (B − A)`, `a` in steps of 1/255, each as a pixel would hold it. */
const MIXES = Array.from({ length: 256 }, (_, k) => AZURITE.map((c, q) => Math.round(c + (k / 255) * (channels(BLANK)[q] - c))));

/** The mix of Azurite and Blank whose greatest difference of a channel from `colour` is least. */
export function nearestMix(colour) {
  let best = MIXES[0];
  for (const mix of MIXES) if (apartBy(mix, colour) < apartBy(best, colour)) best = mix;
  return best;
}

/**
 * Whether a point, in px of the stage, lies `by` px or more inside the rounded edge of `plate` (`left`,
 * `top`, `right`, `bottom` and `radius`, in px): by the same distance as the shaders' `roundBox`.
 */
export function insidePlate(plate, by) {
  const halfW = (plate.right - plate.left) / 2;
  const halfH = (plate.bottom - plate.top) / 2;
  return (x, y) => {
    const qx = Math.abs(x - plate.left - halfW) - halfW + plate.radius;
    const qy = Math.abs(y - plate.top - halfH) - halfH + plate.radius;
    const d = Math.hypot(Math.max(qx, 0), Math.max(qy, 0)) + Math.min(Math.max(qx, qy), 0) - plate.radius;
    return d <= -by;
  };
}

/** Whether a point lies in one of the squares of side `side` about `centres`, each `[x, y]`, all in px. */
export const inSquares = (centres, side) => (x, y) =>
  centres.some(([cx, cy]) => Math.abs(x - cx) <= side / 2 && Math.abs(y - cy) <= side / 2);

/**
 * The colour, among the pixels of `box` whose middle `keeps` keeps, for which `score` is greatest, or null
 * where it keeps none. `box` is a part of the frame read back: `x0` and `y0`, its upper left corner, and
 * `w` and `h`, in device px; `ratio`, the device px to a px; and `data`, its RGBA bytes, rows from the
 * bottom, as WebGL gives them. Each colour is scored once.
 */
export function pickColour(box, keeps, score) {
  const seen = new Set();
  let best = null;
  let most = -Infinity;
  for (let row = 0; row < box.h; row++) {
    const y = (box.y0 + row + 0.5) / box.ratio;
    for (let col = 0; col < box.w; col++) {
      if (!keeps((box.x0 + col + 0.5) / box.ratio, y)) continue;
      const at = ((box.h - 1 - row) * box.w + col) * 4;
      const colour = [box.data[at], box.data[at + 1], box.data[at + 2]];
      const code = colour[0] * 65536 + colour[1] * 256 + colour[2];
      if (seen.has(code)) continue;
      seen.add(code);
      const value = score(colour);
      if (value > most) {
        most = value;
        best = colour;
      }
    }
  }
  return best;
}

/** The score of the pixel furthest from every mix of Azurite and Blank. */
export const farFromMixes = (colour) => apartBy(colour, nearestMix(colour));
/** The score of the lightest pixel: its least channel. */
export const lightness = (colour) => Math.min(...colour);
/** The score of the pixel nearest to `wanted`. */
export const nearTo = (wanted) => (colour) => -apartBy(colour, wanted);
