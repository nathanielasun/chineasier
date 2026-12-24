// New in round 5c (the plan of round 5c, section 5): the rule of a tap, which says when the page asks
// the trackpad to tap as a finger passes from tile to tile (`pass`), and as a pinch or a slide reaches
// a stop of `owner-taps` (`stop`); and the times at which part 3 asks for its taps (`probe`, `kind`).
// It knows nothing of the drawing, the channel or the log: the page gives it each change of the
// selection and each stop with the `at` of the channel's message that made it, and it gives back the
// verdict and what the `pass` and `stop` lines write; the page asks for the tap (`pad_tap`) where the
// verdict is a pattern. The module reads no window: a script can try it.

import { generator } from "./choices.js";

/** AppKit's three patterns, by the names the page and the log give them; the owner sees them as kinds 1, 2 and 3. */
export const PATTERNS = ["generic", "alignment", "levelChange"];
/**
 * The pattern of the taps where the owner chose no kind for one word: the one AppKit describes for an
 * object dragged into alignment, which a tile coming under the finger is the nearest to.
 */
export const MAIN_UNCHOSEN = "alignment";
/** `slow_ms`, the divide of form 2, and `gap_ms`, the least time between taps of form 3: in ms. */
export const SLOW = { least: 30, most: 300, step: 10, opening: 100 };
export const GAP = { least: 30, most: 300, step: 10, opening: 60 };

/** The taps in force and the rule's state for the leg in hand (the plan of round 5c, section 5). */
export class Taps {
  constructor() {
    /** The form, 0 to 3: no tap, every tile alike, slow and fast differ, fast thinned. */
    this.form = 1;
    this.slowMs = SLOW.opening;
    this.gapMs = GAP.opening;
    /** Whether a stop taps. */
    this.stops = false;
    /** The patterns of the forms: `main` for one word, `soft` for a fast crossing in form 2, or null. */
    this.main = MAIN_UNCHOSEN;
    this.soft = null;
    /** True once the taps are off for the rest of the session (a `taps-off` line). */
    this.off = false;
    /** The page's count of frames, raised by one as each animation frame's callback of a leg begins. */
    this.frame = 0;
    /** The `frame` at which the leg last asked for a tap, -1 before its first. */
    this.tapFrame = -1;
    /** The `at` of the message that caused the leg's last tap, null before its first. */
    this.tapAt = null;
    /** The `at` of the touch's last change of the selection, or of its `down`; null before the leg's first `down`. */
    this.changedAt = null;
  }

  /** The form, its two values and the stops at their openings, as `owner-taps` begins. The patterns and `off` stay. */
  open() {
    this.form = 1;
    this.slowMs = SLOW.opening;
    this.gapMs = GAP.opening;
    this.stops = false;
  }

  /** A leg begins: it has asked for no tap yet, and no finger of it is down. */
  begin() {
    this.tapFrame = -1;
    this.tapAt = null;
    this.changedAt = null;
  }

  /** A frame's callback begins. */
  tick() {
    this.frame += 1;
  }

  /** Whether the form `form` can be chosen: form 2 needs a soft pattern, without which it would tap as form 1 does. */
  allows(form) {
    return form !== 2 || this.soft !== null;
  }

  /** Chooses the form `form` where it can be chosen; gives whether anything changed. */
  setForm(form) {
    if (!this.allows(form) || form === this.form) return false;
    this.form = form;
    return true;
  }

  /**
   * `[` (`by` -1) or `]` (1): the value of the form in force, `slow_ms` in form 2 or `gap_ms` in form 3,
   * one step shorter or longer within its range. Gives whether it changed; in forms 0 and 1 nothing does.
   */
  step(by) {
    const range = this.form === 2 ? SLOW : this.form === 3 ? GAP : null;
    if (range === null) return false;
    const name = this.form === 2 ? "slowMs" : "gapMs";
    const next = Math.min(range.most, Math.max(range.least, this[name] + by * range.step));
    if (next === this[name]) return false;
    this[name] = next;
    return true;
  }

  /** The answer `tap_value`: `slow_ms` in form 2, `gap_ms` in form 3, and 0 otherwise. */
  value() {
    return this.form === 2 ? this.slowMs : this.form === 3 ? this.gapMs : 0;
  }

  /** Marks a tap asked for in this frame by the message of `at`. */
  asked(at) {
    this.tapFrame = this.frame;
    this.tapAt = at;
  }

  /**
   * A change of the selection by the pen's `down` or `move` (the rule's steps 2 to 5): `tile` is the
   * tile now selected, -1 for paper, and `at` the pen's message's own time. A change to paper is no
   * passing and gives null. Otherwise gives the passing: `stood` (null for a `down`), `sinceTap`, the
   * `frame`, the verdict `tap` (`main`, `soft` or `none`) and `why` (`tapped`, `off`, `gap` or
   * `frame`), and `pattern`, the pattern to ask for where `tap` is not `none`. A verdict that taps marks
   * the tap asked for.
   */
  change(by, tile, at) {
    if (tile < 0) {
      this.changedAt = at;
      return null;
    }
    const stood = by === "down" || this.changedAt === null ? null : at - this.changedAt;
    const sinceTap = this.tapAt === null ? null : at - this.tapAt;
    this.changedAt = at;
    let tap = "none";
    let why;
    if (this.off || this.form === 0) why = "off";
    else if (this.form === 3 && sinceTap !== null && sinceTap < this.gapMs) why = "gap";
    else if (this.tapFrame === this.frame) why = "frame";
    else {
      tap = this.form === 2 && stood !== null && stood < this.slowMs ? "soft" : "main";
      why = "tapped";
      this.asked(at);
    }
    const pattern = tap === "soft" ? this.soft : tap === "main" ? this.main : null;
    return { stood, sinceTap, frame: this.frame, tap, why, pattern };
  }

  /** A `down` (the rule's step 7), once its change, if any, has been taken: the touch's changes are timed from it. */
  down(at) {
    this.changedAt = at;
  }

  /**
   * A stop of `owner-taps` reached by the message of `at`: its verdict `tap` (`main` or `none`) and
   * `why` (`tapped`, `off`, `stops_off` or `frame`), and the `frame`. A verdict that taps marks the tap
   * asked for.
   */
  stop(at) {
    let why;
    if (this.off || this.form === 0) why = "off";
    else if (!this.stops) why = "stops_off";
    else if (this.tapFrame === this.frame) why = "frame";
    else {
      why = "tapped";
      this.asked(at);
    }
    return { frame: this.frame, tap: why === "tapped" ? "main" : "none", why };
  }
}

/** The seeds of the gaps between the probes of part 3, to which the attempt's number is added. */
export const PROBE_SEEDS = { "taps-free": 20261224, "taps-held": 20261225 };

/**
 * The gaps between the probes of a leg of part 3, from its seed and the attempt's number: each from
 * 2,000 to 4,000 ms in steps of 10 (`2000 + 10 × floor(201 × next())`), one each call of the function
 * given back.
 */
export function probeGaps(name, attempt) {
  const next = generator(PROBE_SEEDS[name] + attempt);
  return () => 2000 + 10 * Math.floor(201 * next());
}

/**
 * The taps of `taps-kinds` (the plan of round 5c, section 5, "Kinds"), in the order they are asked,
 * each `{ at, n, kind, run, block, round }`, `at` in ms from the leg's start, and the leg's end. Two
 * seconds after the hold, six blocks, kinds 1, 2 and 3 and then the three again, each three single
 * taps at 0, 800 and 1,600 ms of the block and a quick run of twelve, 25 ms apart, from 2,600 ms; the
 * next block 4,200 ms after. A scripted run plays one round of three blocks, each one single tap and a
 * run of three (the plan's section 9), at a quicker pace.
 */
export function kindSchedule(scripted) {
  const shape = scripted
    ? { first: 300, block: 600, singles: [0], runFrom: 200, runs: 3, blocks: 3 }
    : { first: 2000, block: 4200, singles: [0, 800, 1600], runFrom: 2600, runs: 12, blocks: 6 };
  const taps = [];
  for (let b = 0; b < shape.blocks; b++) {
    const start = shape.first + b * shape.block;
    const kind = (b % 3) + 1;
    const round = b < 3 ? 1 : 2;
    for (const s of shape.singles) taps.push({ at: start + s, kind, run: 0, block: b, round });
    for (let i = 0; i < shape.runs; i++) taps.push({ at: start + shape.runFrom + 25 * i, kind, run: 1, block: b, round });
  }
  taps.forEach((tap, k) => {
    tap.n = k + 1;
  });
  return { taps, end: shape.first + shape.blocks * shape.block, starts: (b) => shape.first + b * shape.block };
}
