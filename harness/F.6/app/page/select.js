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
 * The finger's rule of the lift, over one scene's selection. `select(tile, by)` changes the
 * selection where `tile` differs from it, and is the page's; this keeps, for the touch in hand,
 * what was selected when it began.
 */
export class Finger {
  constructor() {
    /** Whether a touch is down, and what was selected when it began. */
    this.down = false;
    this.began = -1;
  }

  /**
   * Takes one of the pen's messages, `{ kind, x, y }`, with `under(x, y)` the tile under a point
   * of the trackpad (-1 over paper, or null where a touch selects nothing at this `p`), `now` the
   * selection, and `select(tile, by)` to change it. Returns nothing.
   */
  take(event, under, now, select) {
    if (event.kind === "down") {
      this.down = true;
      this.began = now();
      const tile = under(event.x, event.y);
      if (tile !== null) select(tile, "down");
    } else if (event.kind === "move") {
      if (!this.down) return;
      const tile = under(event.x, event.y);
      if (tile !== null) select(tile, "move");
    } else if (event.kind === "up") {
      // What was selected just before the lift stays selected; the lift's own point is not read.
      this.down = false;
    } else if (event.kind === "cancel") {
      if (this.down) select(this.began, "cancel");
      this.down = false;
    }
  }

  /** Forgets the touch in hand, as at the start of a leg. */
  reset() {
    this.down = false;
    this.began = -1;
  }
}
