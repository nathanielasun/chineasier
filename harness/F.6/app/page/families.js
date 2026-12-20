// A selected word's families (file 08 section 4.18; the plan of round 5b, section 6, "The families").
//
// The index, built once when a sheet's scene is made: for each character the tiles written with it,
// each with the first slot that holds it (a character twice in a word is taken at its first slot),
// and the threads that are of it, a thread's character being the one in slot `slot_a` of its tile
// `a`. With it the lines of every thread are worked out once: its two ends, from the centre of one
// slot to the centre of the other, its strength (0.9 where both its words are met, 0.5 otherwise),
// and its two knots, where it leaves each of its two plates. It also works out the capacity of the
// families' buffers, the most lines that any one tile's families together need, so that a lighting
// writes into a buffer and never makes one.
//
// The lighting: a selection that is a tile and has not changed for `family_rest_ms`, as the frame's
// own time finds it, lights the family of each of its characters. In that frame the lines are
// written into the arriving buffer and sent to the graphics chip, once; the families' strength in a
// frame is `min(1, (frame time - lit_at) / fade_ms)`. When the selection changes, the families that
// showed go out over `fade_ms` from the strength they had. At most one selection's families arrive
// and one's leave: where a selection's begin to leave while an earlier one's still leave, the
// earlier are cut at once (the plan's L6(b)). Every change of strength is a uniform, so only the
// frame of a lighting writes to the chip.

/** The plate stands 0.3 units inside its block, with corners of radius 0.2 units (file 08 section 4.1). */
const INSET = 0.3;
const CORNER = 0.2;
/** A bar is 0.6 units long and 0.58 units below the centre of its slot (4.18). */
const BAR_HALF = 0.3;
const BAR_BELOW = 0.58;
/** The strength at which 5b's start draws the families once, which shows nothing on 8 bits a channel. */
const WARM = 1e-6;
/** Each line is two texels of four floats: (ax, ay, bx, by) and (share, kind, 0, 0). */
export const LINE_FLOATS = 8;
const THREAD = 0;
const BAR = 1;
const KNOT = 2;

/** A number to three places, as the log's `num` writes it, so that `lit_at` is a frame's `at` as written. */
const three = (x) => Number(x.toFixed(3));

/**
 * Where a line from (px, py), inside a plate, toward (qx, qy) leaves that plate: the plate's
 * rectangle from x0 to x1 across and y0 to y1 down, and the circle of its corner where the crossing
 * falls within 0.2 units of one.
 */
function leaves(px, py, qx, qy, x0, x1, y0, y1) {
  const dx = qx - px;
  const dy = qy - py;
  const tx = dx > 0 ? (x1 - px) / dx : dx < 0 ? (x0 - px) / dx : Infinity;
  const ty = dy > 0 ? (y1 - py) / dy : dy < 0 ? (y0 - py) / dy : Infinity;
  let t = Math.min(tx, ty);
  const ex = px + t * dx;
  const ey = py + t * dy;
  const cx = ex < x0 + CORNER ? x0 + CORNER : ex > x1 - CORNER ? x1 - CORNER : null;
  const cy = ey < y0 + CORNER ? y0 + CORNER : ey > y1 - CORNER ? y1 - CORNER : null;
  if (cx !== null && cy !== null) {
    // The larger root of |P + t d - C|² = r², where the line leaves the corner's circle.
    const fx = px - cx;
    const fy = py - cy;
    const a = dx * dx + dy * dy;
    const b = 2 * (fx * dx + fy * dy);
    const c = fx * fx + fy * fy - CORNER * CORNER;
    const disc = b * b - 4 * a * c;
    if (disc >= 0 && a > 0) t = (-b + Math.sqrt(disc)) / (2 * a);
  }
  return [px + t * dx, py + t * dy];
}

/** The index of one sheet's families, from its scene's blocks, its reply and its states. */
export class FamilyIndex {
  constructor(scene, states) {
    const started = performance.now();
    const tiles = scene.reply.tiles;
    const n = tiles.length;
    const ord = new Map(tiles.map((t, k) => [t.node, k]));
    // Each tile's characters, each at its first slot, as numbers of characters.
    const charOf = new Map();
    const tileStart = new Int32Array(n + 1);
    const tileChar = [];
    const tileSlot = [];
    for (let k = 0; k < n; k++) {
      tileStart[k] = tileChar.length;
      tiles[k].slots.forEach((id, s) => {
        if (id === null) return;
        if (!charOf.has(id)) charOf.set(id, charOf.size);
        const c = charOf.get(id);
        for (let e = tileStart[k]; e < tileChar.length; e++) if (tileChar[e] === c) return;
        tileChar.push(c);
        tileSlot.push(s);
      });
    }
    tileStart[n] = tileChar.length;
    const chars = charOf.size;
    // The families: each character's tiles, in the order of `ord`, with the slot of each.
    const famStart = new Int32Array(chars + 1);
    for (const c of tileChar) famStart[c + 1] += 1;
    for (let c = 0; c < chars; c++) famStart[c + 1] += famStart[c];
    const famTile = new Int32Array(tileChar.length);
    const famSlot = new Int32Array(tileChar.length);
    {
      const next = famStart.slice(0, chars);
      for (let k = 0; k < n; k++) {
        for (let e = tileStart[k]; e < tileStart[k + 1]; e++) {
          const at = next[tileChar[e]]++;
          famTile[at] = k;
          famSlot[at] = tileSlot[e];
        }
      }
    }
    // The threads: their character, their ends and knots, and each character's threads.
    const threads = scene.reply.threads;
    const m = threads.length;
    const thChar = new Int32Array(m);
    const thA = new Int32Array(m);
    const thB = new Int32Array(m);
    const ends = new Float32Array(m * 4);
    const knots = new Float32Array(m * 4);
    const share = new Float32Array(m);
    const thStart = new Int32Array(chars + 1);
    /** For each entry of a tile's characters, the threads of that character that end at the tile. */
    const degree = new Int32Array(tileChar.length);
    const entry = (k, c) => {
      for (let e = tileStart[k]; e < tileStart[k + 1]; e++) if (tileChar[e] === c) return e;
      return -1;
    };
    for (let q = 0; q < m; q++) {
      const th = threads[q];
      const a = ord.get(th.a);
      const b = ord.get(th.b);
      const c = charOf.get(tiles[a].slots[th.slot_a]);
      thChar[q] = c;
      thA[q] = a;
      thB[q] = b;
      thStart[c + 1] += 1;
      const ax = scene.ti[a] + 1 + th.slot_a;
      const ay = 2 * scene.tj[a] + 1;
      const bx = scene.ti[b] + 1 + th.slot_b;
      const by = 2 * scene.tj[b] + 1;
      ends.set([ax, ay, bx, by], q * 4);
      share[q] = states.nodes[a].met && states.nodes[b].met ? 0.9 : 0.5;
      const plate = (k) => [scene.ti[k] + INSET, scene.ti[k] + scene.tw[k] - INSET, 2 * scene.tj[k] + INSET, 2 * scene.tj[k] + 2 - INSET];
      const [ka0, ka1] = leaves(ax, ay, bx, by, ...plate(a));
      const [kb0, kb1] = leaves(bx, by, ax, ay, ...plate(b));
      knots.set([ka0, ka1, kb0, kb1], q * 4);
      const ea = entry(a, c);
      const eb = entry(b, c);
      if (ea >= 0) degree[ea] += 1;
      if (eb >= 0) degree[eb] += 1;
    }
    for (let c = 0; c < chars; c++) thStart[c + 1] += thStart[c];
    const thOf = new Int32Array(m);
    {
      const next = thStart.slice(0, chars);
      for (let q = 0; q < m; q++) thOf[next[thChar[q]]++] = q;
    }
    this.ti = scene.ti;
    this.tj = scene.tj;
    this.tiles = tiles;
    Object.assign(this, { n, chars, tileStart, tileChar, tileSlot, famStart, famTile, famSlot, thStart, thOf, thA, thB, ends, knots, share });
    this.stamp = new Int32Array(n);
    this.stamped = 0;
    // The capacity: the most lines that any one tile's families need together, each family's
    // threads, a bar in every other tile of it, and a knot at each end of a thread that is not on
    // the selected tile's plate.
    let capacity = 0;
    for (let k = 0; k < n; k++) {
      let lines = 0;
      for (let e = tileStart[k]; e < tileStart[k + 1]; e++) {
        const c = tileChar[e];
        const th = thStart[c + 1] - thStart[c];
        lines += th + (famStart[c + 1] - famStart[c] - 1) + 2 * th - degree[e];
      }
      capacity = Math.max(capacity, lines);
    }
    this.capacity = Math.max(1, capacity);
    // The family nearest a hundred words (of two as near, the smaller; of two of one size, the
    // first character in the reply's order), and the largest, each with the tile the legs select:
    // of the family's tiles, the one whose families together hold the fewest words, the first in
    // the reply's order where two hold as few.
    let near = -1;
    let max = -1;
    for (let c = 0; c < chars; c++) {
      const size = famStart[c + 1] - famStart[c];
      const nearSize = near < 0 ? Infinity : famStart[near + 1] - famStart[near];
      if (near < 0 || Math.abs(size - 100) < Math.abs(nearSize - 100) || (Math.abs(size - 100) === Math.abs(nearSize - 100) && size < nearSize)) near = c;
      if (max < 0 || size > famStart[max + 1] - famStart[max]) max = c;
    }
    const fewest = (c) => {
      let best = -1;
      let bestWords = Infinity;
      for (let f = famStart[c]; f < famStart[c + 1]; f++) {
        const words = this.words(famTile[f]);
        if (words < bestWords) {
          bestWords = words;
          best = famTile[f];
        }
      }
      return best;
    };
    this.near = near < 0 ? 0 : famStart[near + 1] - famStart[near];
    this.nearTile = near < 0 ? -1 : fewest(near);
    this.max = max < 0 ? 0 : famStart[max + 1] - famStart[max];
    this.maxTile = max < 0 ? -1 : fewest(max);
    this.ms = performance.now() - started;
  }

  /** The count of distinct tiles in the families of `tile`'s characters together, `tile` among them. */
  words(tile) {
    this.stamped += 1;
    const mark = this.stamped;
    let count = 0;
    for (let e = this.tileStart[tile]; e < this.tileStart[tile + 1]; e++) {
      const c = this.tileChar[e];
      for (let f = this.famStart[c]; f < this.famStart[c + 1]; f++) {
        const k = this.famTile[f];
        if (this.stamp[k] !== mark) {
          this.stamp[k] = mark;
          count += 1;
        }
      }
    }
    return count;
  }

  /**
   * Writes the lines of `tile`'s families into `out`, eight floats a line: every thread of each
   * family, then a bar under the shared character in every other tile of it, then a knot at each
   * end of a thread that is not on `tile`'s plate. Returns the counts.
   */
  lines(tile, out) {
    const { tileStart, tileChar, famStart, famTile, famSlot, thStart, thOf, thA, thB, ends, knots, share } = this;
    const { ti, tj } = this;
    let at = 0;
    const put = (ax, ay, bx, by, s, kind) => {
      out[at] = ax;
      out[at + 1] = ay;
      out[at + 2] = bx;
      out[at + 3] = by;
      out[at + 4] = s;
      out[at + 5] = kind;
      out[at + 6] = 0;
      out[at + 7] = 0;
      at += LINE_FLOATS;
    };
    let threads = 0;
    let bars = 0;
    let knotCount = 0;
    const first = tileStart[tile];
    const last = tileStart[tile + 1];
    for (let e = first; e < last; e++) {
      const c = tileChar[e];
      for (let h = thStart[c]; h < thStart[c + 1]; h++) {
        const q = thOf[h];
        put(ends[q * 4], ends[q * 4 + 1], ends[q * 4 + 2], ends[q * 4 + 3], share[q], THREAD);
        threads += 1;
      }
    }
    for (let e = first; e < last; e++) {
      const c = tileChar[e];
      for (let f = famStart[c]; f < famStart[c + 1]; f++) {
        const k = famTile[f];
        if (k === tile) continue;
        const x = ti[k] + 1 + famSlot[f];
        const y = 2 * tj[k] + 1 + BAR_BELOW;
        put(x - BAR_HALF, y, x + BAR_HALF, y, 1, BAR);
        bars += 1;
      }
    }
    for (let e = first; e < last; e++) {
      const c = tileChar[e];
      for (let h = thStart[c]; h < thStart[c + 1]; h++) {
        const q = thOf[h];
        if (thA[q] !== tile) {
          put(knots[q * 4], knots[q * 4 + 1], knots[q * 4], knots[q * 4 + 1], 1, KNOT);
          knotCount += 1;
        }
        if (thB[q] !== tile) {
          put(knots[q * 4 + 2], knots[q * 4 + 3], knots[q * 4 + 2], knots[q * 4 + 3], 1, KNOT);
          knotCount += 1;
        }
      }
    }
    return { families: last - first, words: this.words(tile), threads, bars, knots: knotCount };
  }
}

/**
 * The families of one scene as they are lit and go out: two buffers of lines (`sets`, each
 * `{ batch, group }` from `Scene.addFamilies`), which take turns as the arriving and the leaving.
 */
export class Lights {
  /**
   * `index` is the sheet's `FamilyIndex`, `sets` the scene's two buffers, `fadeMs` the fade, and
   * `whole` whether the scene draws every batch whole, where a run from an offset cannot be drawn.
   */
  constructor(index, sets, fadeMs, whole) {
    this.index = index;
    this.fadeMs = fadeMs;
    this.whole = whole;
    this.sets = sets.map((s) => ({ ...s, threads: 0, bars: 0, knots: 0, strength: 0 }));
    this.reset(-1);
  }

  /** Lets every family go at once, writing nothing, with `selected` the selection now. */
  reset(selected) {
    for (const s of this.sets) s.strength = 0;
    this.arriving = null;
    this.leaving = null;
    this.watched = selected;
    this.warming = false;
  }

  /**
   * Writes `tile`'s lines into both buffers and has the next frames draw both at a strength that
   * shows nothing, until `reset`. The graphics chip makes what it needs to draw with a program the
   * first time it draws with it, which on this machine took a frame of 67 ms where a family was first
   * drawn in a leg; 5b's start draws one frame so, before any leg, and writes nothing to the log.
   */
  warm(tile) {
    for (const s of this.sets) {
      const counts = this.index.lines(tile, s.batch.store);
      s.batch.send(counts.threads + counts.bars + counts.knots);
      s.threads = counts.threads;
      s.bars = counts.bars;
      s.knots = counts.knots;
      s.strength = WARM;
    }
    this.warming = true;
  }

  /**
   * The families' part of a frame at the leg's time `at`, before it is drawn. `scene` is the scene
   * drawn, whose selection was last changed at the leg's time `since` by `by` (`touch` or
   * `script`); `on` is whether families light in this leg; `rest` the `family_rest_ms` in force and
   * `p` the frame's; `write(fields)` writes a `family` line. Returns 1 where this frame built a
   * family's lines and wrote them to the graphics chip, else 0.
   */
  frame(at, { scene, since, by, on, rest, p, write }) {
    let built = 0;
    const selected = scene.selected;
    if (selected !== this.watched) {
      if (this.arriving) this.leave(at, write);
      this.watched = selected;
    }
    if (on && selected >= 0 && !this.arriving && at - since >= rest) {
      this.light(selected, at, { by, rest, p });
      built = 1;
    }
    for (const s of this.sets) s.strength = 0;
    const l = this.leaving;
    if (l) {
      const s = l.from * (1 - (at - l.leftAt) / this.fadeMs);
      if (s > 0) l.set.strength = s;
      else this.leaving = null;
    }
    const a = this.arriving;
    if (a) {
      a.set.strength = Math.min(1, (at - a.litAt) / this.fadeMs);
      if (a.set.strength >= 1 && !a.arrived) {
        a.arrived = true;
        write({ lit_at: a.litAt, arrive_ms: three(three(at) - a.litAt), ...a.line, whole: 1 });
      }
    }
    return built;
  }

  /** Lights `tile`'s families: their lines written into the buffer that is not leaving, and sent. */
  light(tile, at, { by, rest, p }) {
    const set = this.sets.find((s) => !this.leaving || s !== this.leaving.set);
    const started = performance.now();
    const counts = this.index.lines(tile, set.batch.store);
    set.batch.send(counts.threads + counts.bars + counts.knots);
    const buildMs = performance.now() - started;
    set.threads = counts.threads;
    set.bars = counts.bars;
    set.knots = counts.knots;
    this.arriving = {
      set,
      tile,
      litAt: three(at),
      arrived: false,
      line: {
        build_ms: buildMs,
        tile: this.index.tiles[tile].node,
        families: counts.families,
        words: counts.words,
        threads: counts.threads,
        bars: counts.bars,
        knots: counts.knots,
        rest_ms: rest,
        p,
        by,
      },
    };
  }

  /**
   * The selection changed: the families arriving begin to leave from the strength they have now,
   * and where another's were still leaving, those are cut at once. A lighting that never arrived in
   * full writes its line now, with `arrive_ms=none`.
   */
  leave(at, write) {
    const a = this.arriving;
    if (this.leaving) {
      this.leaving.set.strength = 0;
      this.leaving = null;
    }
    if (!a.arrived) write({ lit_at: a.litAt, arrive_ms: "none", ...a.line, whole: 0 });
    const from = Math.min(1, Math.max(0, (at - a.litAt) / this.fadeMs));
    this.leaving = from > 0 ? { set: a.set, from, leftAt: at } : null;
    this.arriving = null;
  }

  /** Whether `tile`'s families are lit and have arrived in full. */
  inFull(tile) {
    return this.arriving !== null && this.arriving.tile === tile && this.arriving.arrived;
  }

  /**
   * The middle of the first bar of the families arriving whose middle lies on `stage` at `camera`,
   * at least `margin` px in from its edge, in px of the stage; or null. For a scripted run's check.
   */
  barOnStage(stage, camera, margin) {
    const a = this.arriving;
    if (!a) return null;
    const store = a.set.batch.store;
    for (let k = a.set.threads; k < a.set.threads + a.set.bars; k++) {
      const x = (store[k * LINE_FLOATS] + store[k * LINE_FLOATS + 2]) / 2;
      const y = store[k * LINE_FLOATS + 1];
      const sx = stage.width / 2 + (x - camera.cx) * camera.p;
      const sy = stage.height / 2 + (y - camera.cy) * camera.p;
      if (sx >= margin && sx <= stage.width - margin && sy >= margin && sy <= stage.height - margin) return { sx, sy };
    }
    return null;
  }

  /** The sets drawn now, the leaving first. */
  drawn() {
    if (this.warming) return this.sets;
    const out = [];
    if (this.leaving && this.leaving.set.strength > 0) out.push(this.leaving.set);
    if (this.arriving && this.arriving.set.strength > 0) out.push(this.arriving.set);
    return out;
  }

  /**
   * Draws one kind or two of a set's lines, from `first` for `count`, at the set's strength, with
   * `over` 1 where they are drawn over the plates. Where the scene draws whole, the set's every line
   * is drawn and the shader keeps the kinds from `lo` to `hi`.
   */
  drawKinds(renderer, s, first, count, lo, hi, over) {
    if (count <= 0) return;
    const u = s.group.uniforms.uFam;
    u[0] = s.strength;
    u[1] = over;
    u[2] = lo;
    u[3] = hi;
    s.batch.draw(renderer, this.whole ? [0, s.threads + s.bars + s.knots] : [first, count]);
  }

  /**
   * Draws the families' threads, the leaving and then the arriving (4.15 item 4), or with `over`
   * once more over the plates, at the strength by which the characters are absent (item 7).
   */
  drawThreads(renderer, over) {
    for (const s of this.drawn()) this.drawKinds(renderer, s, 0, s.threads, THREAD, THREAD, over ? 1 : 0);
  }

  /** Draws the families' bars, then their knots (4.15 item 10), at their strength at every size. */
  drawBarsAndKnots(renderer) {
    for (const s of this.drawn()) this.drawKinds(renderer, s, s.threads, s.bars + s.knots, BAR, KNOT, 0);
  }
}
