// The scene of one sheet (file 08 section 4.15): every batch's instances, built once from the
// reply of `map_sheet` and the states of `map_states`, sorted into squares of 16 units, and the
// frame, which sets the uniforms, finds the runs of squares that the stage touches and draws
// them, the marks' strengths worked out in script. Nothing is built again while the sheet is
// drawn: a slide changes the camera alone, and a pinch the camera and `p`.

import { Batch, intoSquares, runsIn } from "./batch.js";
import * as S from "./shaders.js";
import { GUIDE, BLANK, scaleColour, strength, channels, clamp } from "./draw.js";
import { marksOf, ownStrengths } from "./marks.js";
import { Lights, LINE_FLOATS } from "./families.js";
import { PICK_VEIL, AZURITE_LIGHT } from "./kept.js";

/** File 08 section 4.16's values that the owner does not set. */
export const P_NEAR = 48;
export const SQUARES_PX = [28, 40];
const WHITE_BELOW = 1 / 3;
/** A margin round the stage, in px, for what is drawn in px beyond a block's edge. */
const MARGIN_PX = 4;
/** The kinds of the `slid` reads, and of the things they are centred on. */
export const SLID_KINDS = ["glyph", "square", "stitch", "plate", "mark"];

/** The ink codes of the shaders: Ink, Blank, and Ink at `unmet_ink`. */
const INK_CODE = 0;
const BLANK_CODE = 1;
const UNMET_CODE = 2;

/**
 * A plate's look for a state of 4.6: `{ kind, colour, ink }`, with kind 0 for a filled plate,
 * 1 for a Blank one with a band of the colour, and 2 for a Blank one with an edge of Ink.
 */
function plateOf(state) {
  if (state.met && state.value !== null && !state.inferred) {
    return { kind: 0, colour: scaleColour(state.value), ink: state.value < WHITE_BELOW ? BLANK_CODE : INK_CODE };
  }
  if (state.met && state.inferred) return { kind: 1, colour: scaleColour(state.value ?? 0), ink: INK_CODE };
  if (state.met) return { kind: 0, colour: GUIDE, ink: INK_CODE };
  if (state.frontier) return { kind: 2, colour: 0, ink: INK_CODE };
  return { kind: 0, colour: BLANK, ink: UNMET_CODE };
}

/**
 * The word for a plate's state of 4.6, as a `target` line and a `pick` line write it (round 5d): by the
 * same tests, in the same order, as `plateOf`.
 */
export function plateWord(state) {
  if (state.met && state.value !== null && !state.inferred) return "filled";
  if (state.met && state.inferred) return "inferred";
  if (state.met) return "guide";
  if (state.frontier) return "frontier";
  return "unmet";
}

/**
 * A colour veiled toward Blank by `by`, as the lighter plate is drawn (the plan of round 5d, section 4):
 * each sRGB channel c becomes `c + by × (255 − c)`, rounded to a whole of 255.
 */
export function veiled(colour, by = PICK_VEIL) {
  const [r, g, b] = channels(colour).map((c) => Math.round(c + by * (255 - c)));
  return (r << 16) | (g << 8) | b;
}

/** Azurite, `#1E5AA8`, and Azurite light, `#8EACD4`, as the marker shader's `uInk` takes them. */
const INK_AZURITE = [30 / 255, 90 / 255, 168 / 255];
const INK_AZURITE_LIGHT = channels(AZURITE_LIGHT).map((c) => c / 255);

/** A character's own square for its state, or null where it has none (an unmet character). */
function squareOf(state) {
  if (!state || !state.met) return null;
  return plateOf(state);
}

/**
 * Lays out one batch's instances square by square: `points` the point of each that decides
 * its square (x, y in units), `raw` its texels, `reach` the most that what makes it needed
 * stands from its point, in units, across and down. Returns the batch's data, its squares, and
 * `rank`, each instance's place in the batch by its place in `raw`.
 */
function laidOut(points, raw, texels, count) {
  const xs = new Float32Array(count);
  const ys = new Float32Array(count);
  for (let k = 0; k < count; k++) {
    xs[k] = points[k * 2];
    ys[k] = points[k * 2 + 1];
  }
  const squares = intoSquares(xs, ys, count);
  const size = texels * 4;
  const data = new Float32Array(count * size);
  const rank = new Uint32Array(count);
  for (let s = 0; s < count; s++) {
    const k = squares.order[s];
    data.set(raw.subarray(k * size, k * size + size), s * size);
    rank[k] = s;
  }
  return { data, squares, rank, xs, ys };
}

/** Whether the place `at` of a batch was among the runs drawn, a flat list of first and count. */
function included(runs, at) {
  let lo = 0;
  let hi = runs.length / 2 - 1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    const first = runs[mid * 2];
    if (at < first) hi = mid - 1;
    else if (at >= first + runs[mid * 2 + 1]) lo = mid + 1;
    else return true;
  }
  return false;
}

export class Scene {
  /**
   * `reply` is the sheet as `map_sheet` gives it as JSON, `states` what `map_states` gives,
   * `atlas` the atlas of characters, `pictures` the marks' texture (`{ source, perRow, cell,
   * side, cellPx }`), `frame` the uniforms every batch reads, and `means` the means of a run
   * that the trial found (`texture`, `attrib`, or `cull` where every batch is drawn whole).
   */
  constructor(PIXI, { name, reply, states, atlas, pictures, frame, means }) {
    this.PIXI = PIXI;
    this.name = name;
    this.reply = reply;
    this.frame = frame;
    this.whole = means === "cull";
    const batchMeans = means === "texture" ? "texture" : "attrib";
    this.batchMeans = batchMeans;
    /**
     * Round 5b's: the selected tile and the named tile, by `ord`, or -1 (one item is selected at a
     * time on each sheet, file 08 section 4.8), and the batches that round 5b adds to the scene
     * (`addMarkers`), which a scene of round 5a never makes.
     */
    this.selected = -1;
    this.named = -1;
    /**
     * Round 5d's pick, by `ord`, or -1: the tile a click picked, which only a click and the page's
     * script change (`main.js`, `setPick`).
     */
    this.picked = -1;
    /**
     * Round 5d's two marks (the plan of round 5d, section 4), each `plate` (P, the lighter plate) or
     * `ring` (R, the light blue ring just inside the plate's edge), which the page sets: `marked`, by
     * `ord` or -1, the target of the leg `marks`, drawn with `markedWith`, its own mark; and the pick,
     * drawn with `pickedWith`, the mark in force, where `pickShown`, which is false in `marks`, whose
     * pick is not drawn. P is drawn only on a plate filled with a scale value; on any other plate R
     * stands in its place. The marked target is drawn in place of the pick where both are set.
     */
    this.marked = -1;
    this.markedWith = "ring";
    this.pickedWith = "ring";
    this.pickShown = true;
    /** The named tile's ring, `thin` (section 4.6's) or `heavy` (round 5c's), which `showNamed` sets. */
    this.namedRing = "thin";
    this.added = [];
    this.ring = null;
    this.ringHeavy = null;
    this.selLine = null;
    /**
     * Round 5d's marks as drawn (`addMarkers`): `pickRing`, R, one more line of the marker shader, and
     * `pickPlate`, P, a batch of one plate drawn with the plates' shaders, whose one instance is written
     * where its tile or colour changes (`aimPick`); and what the frame draws of them, `pickDrawn`, `plate`,
     * `ring` or `none`, on `pickTile`.
     */
    this.pickRing = null;
    this.pickPlate = null;
    this.pickPlateHolds = { tile: -1, colour: -1 };
    this.pickDrawn = "none";
    this.pickTile = -1;
    /** Round 5b's families as they light and go out (`addFamilies`), or null. */
    this.lights = null;
    const tiles = reply.tiles;
    const n = tiles.length;
    this.count = n;
    const ord = new Map(tiles.map((t, k) => [t.node, k]));
    const charState = new Map();
    for (let k = n; k < states.nodes.length; k++) charState.set(states.nodes[k].node, states.nodes[k]);

    // The tiles' blocks, and the reach of the sheet: the largest |x| and |y| of a block's edge.
    this.ti = new Int32Array(n);
    this.tj = new Int32Array(n);
    this.tw = new Int32Array(n);
    let reachX = 0;
    let reachY = 0;
    const plates = new Array(n);
    /** Each tile's plate state as a word (`plateWord`), by `ord`, for round 5d's `pick` lines. */
    this.plateWords = new Array(n);
    /**
     * Each tile's scale value, by `ord`, where its plate shows one (filled with it, or an inferred
     * plate's band of its colour), else null: round 5d's `target` lines, and the order of value in
     * which `markTargets` pairs the targets of `marks`.
     */
    this.values = new Array(n);
    for (let k = 0; k < n; k++) {
      const t = tiles[k];
      this.ti[k] = t.i;
      this.tj[k] = t.j;
      this.tw[k] = t.w;
      reachX = Math.max(reachX, Math.abs(t.i), Math.abs(t.i + t.w));
      reachY = Math.max(reachY, Math.abs(2 * t.j), Math.abs(2 * t.j + 2));
      plates[k] = plateOf(states.nodes[k]);
      this.plateWords[k] = plateWord(states.nodes[k]);
      const shows = this.plateWords[k] === "filled" || this.plateWords[k] === "inferred";
      const value = states.nodes[k].value;
      this.values[k] = shows && value !== null && value !== undefined ? value : null;
    }
    this.reachX = reachX;
    this.reachY = reachY;
    this.plates = plates;

    // Plates: one texel each, (i, j, w × 4 + kind, colour), sorted by the block's centre.
    {
      const points = new Float32Array(n * 2);
      const raw = new Float32Array(n * 4);
      for (let k = 0; k < n; k++) {
        const t = tiles[k];
        points[k * 2] = t.i + t.w / 2;
        points[k * 2 + 1] = 2 * t.j + 1;
        raw.set([t.i, t.j, t.w * 4 + plates[k].kind, plates[k].colour], k * 4);
      }
      this.platesLaid = laidOut(points, raw, 1, n);
    }
    // The most a block's edge stands from its centre, across and down.
    let maxW = 0;
    for (let k = 0; k < n; k++) maxW = Math.max(maxW, tiles[k].w);
    this.maxW = maxW;

    // Characters, own squares and signs, from the slots.
    const pages = atlas ? atlas.pages : 0;
    const charPoints = Array.from({ length: pages }, () => []);
    const charRaw = Array.from({ length: pages }, () => []);
    const charReach = Array.from({ length: pages }, () => [0, 0]);
    /** For each tile, its characters as page and place before the sort, and its squares. */
    this.tileChars = new Array(n);
    this.tileSquares = new Array(n);
    const squarePoints = [];
    const squareRaw = [];
    const squareReach = [0, 0];
    const signPoints = [];
    const signRaw = [];
    this.glyphPoints = [];
    for (let k = 0; k < n; k++) {
      const t = tiles[k];
      const plate = plates[k];
      const word = t.kind === "word";
      const many = word && t.slots.length >= 2;
      const chars = [];
      const squares = [];
      t.slots.forEach((id, s) => {
        const x = t.i + 1 + s;
        const y = 2 * t.j + 1;
        // What stands farthest from the slot's centre of what makes it needed: its block.
        const rx = Math.max(x - t.i, t.i + t.w - x);
        if (id === null) {
          signPoints.push(x, y);
          signRaw.push(x, y, 2, plate.ink);
          return;
        }
        const own = many ? squareOf(charState.get(id)) : null;
        if (own) {
          squares.push(squarePoints.length / 2);
          squarePoints.push(x, y);
          squareRaw.push(x, y, own.colour, own.kind);
          squareReach[0] = Math.max(squareReach[0], rx);
          squareReach[1] = 1;
        }
        const at = atlas ? atlas.where(id) : null;
        if (at) {
          const inks = plate.ink + 4 * (own ? own.ink : plate.ink);
          chars.push(at.page, charPoints[at.page].length / 2);
          charPoints[at.page].push(x, y);
          charRaw[at.page].push(x, y, at.cell, inks);
          charReach[at.page][0] = Math.max(charReach[at.page][0], rx);
          charReach[at.page][1] = 1;
          this.glyphPoints.push(x, y);
        }
      });
      if (!word) {
        signPoints.push(t.i + 0.43, 2 * t.j + 0.43);
        signRaw.push(t.i + 0.43, 2 * t.j + 0.43, 0, plate.ink);
        signPoints.push(t.i + t.w - 0.43, 2 * t.j + 1.57);
        signRaw.push(t.i + t.w - 0.43, 2 * t.j + 1.57, 1, plate.ink);
      }
      this.tileChars[k] = chars;
      this.tileSquares[k] = squares;
    }

    // Stitches: two texels each, the two slots' centres and the share of Ink.
    const stitchPoints = [];
    const stitchRaw = [];
    const stitchTiles = [];
    const stitchReach = [0, 0];
    for (const th of reply.threads) {
      if (!th.stitch) continue;
      const a = ord.get(th.a);
      const b = ord.get(th.b);
      const ta = tiles[a];
      const tb = tiles[b];
      const ax = ta.i + 1 + th.slot_a;
      const ay = 2 * ta.j + 1;
      const bx = tb.i + 1 + th.slot_b;
      const by = 2 * tb.j + 1;
      const mx = (ax + bx) / 2;
      const my = (ay + by) / 2;
      const share = states.nodes[a].met && states.nodes[b].met ? 0.6 : 0.3;
      stitchPoints.push(mx, my);
      stitchRaw.push(ax, ay, bx, by, share, 0, 0, 0);
      stitchTiles.push(a, b);
      for (const t of [ta, tb]) {
        stitchReach[0] = Math.max(stitchReach[0], Math.abs(t.i - mx), Math.abs(t.i + t.w - mx));
        stitchReach[1] = Math.max(stitchReach[1], Math.abs(2 * t.j - my), Math.abs(2 * t.j + 2 - my));
      }
    }
    this.stitchTiles = stitchTiles;

    const laid = (points, raw, texels) =>
      laidOut(Float32Array.from(points), Float32Array.from(raw), texels, points.length / 2);
    this.charsLaid = charPoints.map((points, page) => laid(points, charRaw[page], 1));
    this.squaresLaid = laid(squarePoints, squareRaw, 1);
    this.signsLaid = laid(signPoints, signRaw, 1);
    this.stitchesLaid = laid(stitchPoints, stitchRaw, 2);

    // Every batch's reach, across and down, in units.
    this.reach = {
      plates: [maxW / 2, 1],
      chars: charReach,
      squares: squareReach,
      signs: [maxW, 2],
      stitches: stitchReach,
    };

    // The marks.
    this.marks = marksOf(reply);
    this.own = new Float32Array(this.marks.length);
    this.drawnMarks = new Float32Array(S.MARKS_MAX);
    this.lastMarks = new Float32Array(S.MARKS_MAX);
    this.marksStarted = false;
    if (this.marks.length > S.MARKS_MAX) throw new Error(`${this.marks.length} marks, more than ${S.MARKS_MAX}`);

    // The batches.
    const batch = (name, texels, laidOut, vertex, fragment, resources = {}) =>
      new Batch(PIXI, {
        name: `${this.name}-${name}`,
        means: batchMeans,
        texels,
        data: laidOut.data,
        count: laidOut.squares.order.length,
        vertex,
        fragment,
        frame,
        resources,
      });
    this.dot = new Batch(PIXI, {
      name: `${name}-dot`,
      means: batchMeans,
      texels: 1,
      data: new Float32Array(4),
      count: 1,
      vertex: S.DOT_VERTEX,
      fragment: S.DOT_FRAGMENT,
      frame,
    });
    this.platesBatch = batch("plates", 1, this.platesLaid, S.PLATE_VERTEX, S.BOX_FRAGMENT);
    this.stitchesBatch = batch("stitches", 2, this.stitchesLaid, S.STITCH_VERTEX, S.STITCH_FRAGMENT);
    this.squaresBatch = batch("squares", 1, this.squaresLaid, S.SQUARE_VERTEX, S.BOX_FRAGMENT);
    this.signsBatch = batch("signs", 1, this.signsLaid, S.SIGN_VERTEX, S.SIGN_FRAGMENT);
    this.pageGroups = [];
    this.charsBatches = this.charsLaid.map((laidOut, page) => {
      const group = new PIXI.UniformGroup({
        uAtlas: {
          value: new Float32Array([atlas.sizes.perRow, atlas.sizes.cell, atlas.sizes.pageSide, atlas.solidAt.cell]),
          type: "vec4<f32>",
        },
        uCellUnits: { value: atlas.sizes.cell / atlas.sizes.glyphPx, type: "f32" },
        uSolid: { value: -1, type: "i32" },
      });
      this.pageGroups.push(group);
      return batch(`chars-${page}`, 1, laidOut, S.CHAR_VERTEX, S.CHAR_FRAGMENT, { page: group, uPage: atlas.sources[page] });
    });
    const markRaw = new Float32Array(Math.max(1, this.marks.length) * 4);
    this.marks.forEach((m, k) => markRaw.set([m.x, m.y, m.cell, k], k * 4));
    this.marksGroup = new PIXI.UniformGroup({
      uMarks: { value: this.drawnMarks, type: "f32", size: S.MARKS_MAX },
      uPictures: {
        value: new Float32Array([pictures.perRow, pictures.cell, pictures.side, pictures.cellPx]),
        type: "vec4<f32>",
      },
    });
    this.marksBatch = new Batch(PIXI, {
      name: `${name}-marks`,
      means: batchMeans,
      texels: 1,
      data: markRaw,
      count: this.marks.length,
      vertex: S.MARK_VERTEX,
      fragment: S.MARK_FRAGMENT,
      frame,
      resources: { marksGroup: this.marksGroup, uPictureTexture: pictures.source },
    });

    // What a frame draws, and what it drew.
    this.runs = {
      plates: [],
      chars: this.charsLaid.map(() => []),
      squares: [],
      signs: [],
      stitches: [],
    };
    this.drawn = { plates: 0, chars: 0, squares: 0, stitches: 0, signs: 0, marks: 0 };
    this.strengths = { sr: 0, sm: 0, sq: 0 };
    const blend = PIXI.State.for2d();
    this.view = new PIXI.Container();
    this.view.addChild(
      new PIXI.RenderContainer({
        render: (renderer) => {
          renderer.state.set(blend);
          this.drawAll(renderer);
        },
      }),
    );
  }

  /** Every batch of the scene. */
  get batches() {
    return [this.dot, this.stitchesBatch, this.platesBatch, this.squaresBatch, ...this.charsBatches, this.signsBatch, this.marksBatch, ...this.added];
  }

  /**
   * Round 5b's lines round a tile, each one instance drawn from uniforms, so that a change of the
   * selection or of the named tile writes no buffer (the plan of round 5b, section 6): the ring of
   * the named tile, as a route's tile is ringed (4.15 item 11), and the line round the selected
   * tile (item 12), with file 08 section 4.6's distances and widths. Made once, as round 5b's
   * start builds the scene's index, and sent to the graphics chip with the scene's other batches.
   * Round 5c adds the heavier ring (the plan of round 5c, section 7): its inner edge 0.11 units
   * outside the plate, where the ring of 4.6 stands, and 3 px wide at every size.
   *
   * Round 5d adds its two marks (the plan of round 5d, section 4), each one draw: R, the light blue ring,
   * one more line of the same shaders in Azurite light, its `uLine` set each frame by `aimPickRing`; and
   * P, the lighter plate, a batch of one plate drawn with the plates' own shaders, whose one instance is
   * the picked plate with its fill veiled (`aimPick`). Each line's colour is its own `uInk`: Azurite for
   * the three lines of rounds 5b and 5c.
   */
  addMarkers(renderer) {
    const marker = (name, line, ink = INK_AZURITE) => {
      const group = new this.PIXI.UniformGroup({
        uBox: { value: new Float32Array(4), type: "vec4<f32>" },
        uLine: { value: new Float32Array(line), type: "vec4<f32>" },
        uInk: { value: new Float32Array(ink), type: "vec3<f32>" },
      });
      const batch = new Batch(this.PIXI, {
        name: `${this.name}-${name}`,
        means: this.batchMeans,
        texels: 1,
        data: new Float32Array(4),
        count: 1,
        vertex: S.MARKER_VERTEX,
        fragment: S.MARKER_FRAGMENT,
        frame: this.frame,
        resources: { marker: group },
      });
      this.added.push(batch);
      batch.prime(renderer);
      return { group, batch };
    };
    this.ring = marker("ring", [0.11, 0.045, 1.5, 3]);
    this.ringHeavy = marker("ring-heavy", [0.11, 0, 3, 3]);
    this.selLine = marker("selected", [0.07, 0.11, 3, 6]);
    this.pickRing = marker("pick-ring", [0, 0, 2, 2], INK_AZURITE_LIGHT);
    this.pickPlate = new Batch(this.PIXI, {
      name: `${this.name}-pick-plate`,
      means: this.batchMeans,
      texels: 1,
      data: new Float32Array(4),
      count: 1,
      vertex: S.PLATE_VERTEX,
      fragment: S.BOX_FRAGMENT,
      frame: this.frame,
    });
    this.added.push(this.pickPlate);
    this.pickPlate.prime(renderer);
    renderer.resetState();
  }

  /**
   * Round 5b's families (file 08 section 4.18): two buffers of `index.capacity` lines each, which
   * take turns as the families arriving and those leaving, made once at that size and sent to the
   * graphics chip, so that a lighting writes into one and makes nothing. Returns the time taken, in
   * ms, for the `index` line's `buffers_ms`.
   */
  addFamilies(renderer, index, fadeMs) {
    const started = performance.now();
    const sets = [0, 1].map((k) => {
      const group = new this.PIXI.UniformGroup({ uFam: { value: new Float32Array(4), type: "vec4<f32>" } });
      const batch = new Batch(this.PIXI, {
        name: `${this.name}-family-${k}`,
        means: this.batchMeans,
        texels: 2,
        data: new Float32Array(index.capacity * LINE_FLOATS),
        count: index.capacity,
        vertex: S.FAMILY_VERTEX,
        fragment: S.FAMILY_FRAGMENT,
        frame: this.frame,
        resources: { family: group },
      });
      this.added.push(batch);
      batch.prime(renderer);
      return { batch, group };
    });
    renderer.resetState();
    this.lights = new Lights(index, sets, fadeMs, this.whole);
    return performance.now() - started;
  }

  /** Sets a line round a tile to `tile`'s block, or to nothing where it is -1. */
  aimMarker(marker, tile) {
    const box = marker.group.uniforms.uBox;
    if (tile < 0) {
      box[3] = 0;
      return;
    }
    box[0] = this.ti[tile];
    box[1] = this.tj[tile];
    box[2] = this.tw[tile];
    box[3] = 1;
  }

  /**
   * Round 5d's R on `tile`, or on nothing where it is -1, at the frame's `p` (the plan of round 5d,
   * section 4): its block, and its `uLine`, `[−(e + w)/p, 0, w, w]`. w, the ring's width, is
   * `clamp(0.16 p, 2, 4.5)` px; e, the plate's own edge, is `clamp(0.16 p, 1.5, 4.5)` on an inferred
   * plate (kind 1), `clamp(0.08 p, 1, 2)` on the frontier (kind 2), and 0 on any other, so that the
   * inferred band and the frontier's edge of Ink stay whole outside the ring.
   */
  aimPickRing(tile) {
    this.aimMarker(this.pickRing, tile);
    if (tile < 0) return;
    const p = this.frame.uniforms.uP;
    const w = clamp(0.16 * p, 2, 4.5);
    const kind = this.plates[tile].kind;
    const e = kind === 1 ? clamp(0.16 * p, 1.5, 4.5) : kind === 2 ? clamp(0.08 * p, 1, 2) : 0;
    const line = this.pickRing.group.uniforms.uLine;
    line[0] = -(e + w) / p;
    line[1] = 0;
    line[2] = w;
    line[3] = w;
  }

  /**
   * What the frame draws of round 5d's marks, set as it is prepared, once `p` is (the plan of round 5d,
   * section 4): the marked target with its own mark where there is one, else the pick with the mark in
   * force where the pick is shown, else nothing; P only on a plate filled with a scale value, and R in
   * its place on any other. P's one instance, the plate with its fill veiled (`veiled`), is written to
   * the graphics chip only where its tile or its colour changes.
   */
  aimPick() {
    if (!this.pickRing) return;
    let tile = -1;
    let which = "none";
    if (this.marked >= 0) {
      tile = this.marked;
      which = this.markedWith;
    } else if (this.pickShown && this.picked >= 0) {
      tile = this.picked;
      which = this.pickedWith;
    }
    if (which === "plate" && this.plateWords[tile] !== "filled") which = "ring";
    this.pickTile = tile;
    this.pickDrawn = tile >= 0 ? which : "none";
    this.aimPickRing(this.pickDrawn === "ring" ? tile : -1);
    if (this.pickDrawn !== "plate") return;
    const colour = veiled(this.plates[tile].colour);
    const holds = this.pickPlateHolds;
    if (holds.tile !== tile || holds.colour !== colour) {
      this.pickPlate.store.set([this.ti[tile], this.tj[tile], this.tw[tile] * 4 + this.plates[tile].kind, colour]);
      this.pickPlate.send(1);
      holds.tile = tile;
      holds.colour = colour;
    }
  }

  /** Sends every batch's buffers and textures to the graphics chip. */
  prime(renderer) {
    for (const b of this.batches) b.prime(renderer);
    renderer.resetState();
  }

  /** The draws of a frame, in the order of 4.15. Called within PixiJS's frame. */
  drawAll(renderer) {
    const d = this.drawn;
    const { sr, sm, sq } = this.strengths;
    const runs = this.runs;
    d.plates = d.chars = d.squares = d.stitches = d.signs = d.marks = 0;
    const lights = this.lights;
    this.dot.drawWhole(renderer);
    if (sr > 0) d.stitches = this.stitchesBatch.draw(renderer, runs.stitches);
    // 4, the families' threads, those leaving and then those arriving.
    if (lights) lights.drawThreads(renderer, false);
    d.plates = this.platesBatch.draw(renderer, runs.plates);
    // Round 5d's mark, P or R (`aimPick`), straight after the plates and before all that is drawn on
    // them, so that it hides nothing.
    if (this.pickDrawn === "plate") this.pickPlate.drawWhole(renderer);
    else if (this.pickDrawn === "ring") this.pickRing.batch.drawWhole(renderer);
    // 7, where the characters are not in full, the threads once more over the plates, at the
    // strength by which the characters are absent, which the shader gives from `p`.
    if (lights && sr < 1) lights.drawThreads(renderer, true);
    if (sq > 0) d.squares = this.squaresBatch.draw(renderer, runs.squares);
    if (sr > 0) {
      for (let page = 0; page < this.charsBatches.length; page++) {
        d.chars += this.charsBatches[page].draw(renderer, runs.chars[page]);
      }
      d.signs = this.signsBatch.draw(renderer, runs.signs);
    }
    // 10, the families' bars, then their knots, at every size.
    if (lights) lights.drawBarsAndKnots(renderer);
    if (this.ring) {
      // 11, the named tile's ring, thin or heavy as it was named with, which is not drawn where the
      // tile is also selected, since the thicker line stands in its place (4.6); then 12, the line
      // round the selected tile.
      const named = this.named !== this.selected ? this.named : -1;
      const heavy = this.namedRing === "heavy";
      this.aimMarker(this.ring, heavy ? -1 : named);
      this.aimMarker(this.ringHeavy, heavy ? named : -1);
      this.aimMarker(this.selLine, this.selected);
      if (this.ring.group.uniforms.uBox[3] > 0) this.ring.batch.drawWhole(renderer);
      if (this.ringHeavy.group.uniforms.uBox[3] > 0) this.ringHeavy.batch.drawWhole(renderer);
      if (this.selected >= 0) this.selLine.batch.drawWhole(renderer);
    }
    if (sm > 0 && this.marks.length > 0) d.marks = this.marksBatch.drawWhole(renderer);
  }

  /**
   * The runs of one batch for the stage in units (`box`), widened by its reach and the margin:
   * every instance where the scene draws whole.
   */
  runsFor(laid, reach, box, margin, out) {
    const count = laid.squares.order.length;
    if (this.whole) {
      out.length = 0;
      if (count > 0) out.push(0, count);
      return out;
    }
    return runsIn(laid.squares, box[0] - reach[0] - margin, box[1] + reach[0] + margin, box[2] - reach[1] - margin, box[3] + reach[1] + margin, out);
  }

  /**
   * Sets a frame's uniforms and runs for `camera` (`cx`, `cy`, `p`) and `values` (`readLow`,
   * `readHigh`, `height`, `unmet`) on `stage` (`width`, `height` in px), and works out the
   * marks' strengths. The frame is drawn by the next render of the application.
   */
  prepare(camera, values, stage, ratio) {
    const f = this.frame.uniforms;
    const p = camera.p;
    f.uCentre[0] = camera.cx;
    f.uCentre[1] = camera.cy;
    f.uP = p;
    f.uStage[0] = stage.width;
    f.uStage[1] = stage.height;
    f.uRatio = ratio;
    f.uRead[0] = values.readLow;
    f.uRead[1] = values.readHigh;
    f.uSquares[0] = SQUARES_PX[0];
    f.uSquares[1] = SQUARES_PX[1];
    f.uHeight = values.height;
    f.uUnmet = values.unmet;
    const marksLow = (values.readLow * 2) / 3;
    const st = this.strengths;
    st.sr = strength(values.readLow, values.readHigh, p);
    st.sm = 1 - strength(marksLow, values.readLow, p);
    st.sq = strength(SQUARES_PX[0], SQUARES_PX[1], p);
    const hw = stage.width / 2 / p;
    const hh = stage.height / 2 / p;
    const box = [camera.cx - hw, camera.cx + hw, camera.cy - hh, camera.cy + hh];
    const margin = MARGIN_PX / p;
    const runs = this.runs;
    if (p < values.readLow) {
      runs.plates.length = 0;
      runs.plates.push(0, this.count);
    } else {
      this.runsFor(this.platesLaid, this.reach.plates, box, margin, runs.plates);
    }
    if (st.sr > 0) {
      this.runsFor(this.stitchesLaid, this.reach.stitches, box, margin, runs.stitches);
      this.runsFor(this.signsLaid, this.reach.signs, box, margin, runs.signs);
      for (let page = 0; page < this.charsLaid.length; page++) {
        this.runsFor(this.charsLaid[page], this.reach.chars[page], box, margin, runs.chars[page]);
      }
    } else {
      runs.stitches.length = 0;
      runs.signs.length = 0;
      for (const r of runs.chars) r.length = 0;
    }
    if (st.sq > 0) this.runsFor(this.squaresLaid, this.reach.squares, box, margin, runs.squares);
    else runs.squares.length = 0;
    this.aimPick();

    // The marks: each one's own strength by 4.7's three steps, times the strength of all.
    ownStrengths(this.marks, p, this.own);
    const drawn = this.drawnMarks;
    this.lastMarks.set(drawn);
    let mk = 0;
    let mkd = 0;
    let on = 0;
    let mid = 0;
    for (let k = 0; k < this.marks.length; k++) {
      const m = this.marks[k];
      drawn[k] = st.sm * this.own[k];
      mk += drawn[k];
      if (this.marksStarted) mkd = Math.max(mkd, Math.abs(drawn[k] - this.lastMarks[k]));
      if (drawn[k] > 0) {
        const sx = stage.width / 2 + (m.x - camera.cx) * p;
        const sy = stage.height / 2 + (m.y - camera.cy) * p;
        if (sx + m.radius >= 0 && sx - m.radius <= stage.width && sy + m.radius >= 0 && sy - m.radius <= stage.height) {
          on += 1;
          if (this.own[k] > 0.1 && this.own[k] < 0.9) mid += 1;
        }
      }
    }
    this.marksStarted = true;
    return { mk, mkd, mkOn: on, mkMid: mid };
  }

  /** A new leg: the next frame's `mkd` is from that frame alone. */
  restartMarks() {
    this.marksStarted = false;
  }

  /** A copy of the runs that the frame just drawn used, for its `cover` line. */
  keepRuns() {
    const r = this.runs;
    return {
      plates: r.plates.slice(),
      chars: r.chars.map((c) => c.slice()),
      squares: r.squares.slice(),
      stitches: r.stitches.slice(),
    };
  }

  /**
   * A `cover` line's counts for a frame kept: the tiles whose block touches the stage, tested
   * one by one, and of those the characters, own squares and stitches the frame needed, with
   * those its draws did not include.
   */
  cover(kept, stage) {
    const { camera, runs, sr, sq } = kept;
    const p = camera.p;
    const x0 = camera.cx - stage.width / 2 / p;
    const x1 = camera.cx + stage.width / 2 / p;
    const y0 = camera.cy - stage.height / 2 / p;
    const y1 = camera.cy + stage.height / 2 / p;
    const out = {
      tiles_need: 0,
      tiles_missing: 0,
      chars_need: 0,
      chars_missing: 0,
      squares_need: 0,
      squares_missing: 0,
      stitches_need: 0,
      stitches_missing: 0,
    };
    const need = new Uint8Array(this.count);
    for (let k = 0; k < this.count; k++) {
      const i = this.ti[k];
      const j2 = 2 * this.tj[k];
      if (i + this.tw[k] <= x0 || i >= x1 || j2 + 2 <= y0 || j2 >= y1) continue;
      need[k] = 1;
      out.tiles_need += 1;
      if (!included(runs.plates, this.platesLaid.rank[k])) out.tiles_missing += 1;
      if (sr > 0) {
        const chars = this.tileChars[k];
        for (let c = 0; c < chars.length; c += 2) {
          out.chars_need += 1;
          if (!included(runs.chars[chars[c]], this.charsLaid[chars[c]].rank[chars[c + 1]])) out.chars_missing += 1;
        }
      }
      if (sq > 0) {
        for (const s of this.tileSquares[k]) {
          out.squares_need += 1;
          if (!included(runs.squares, this.squaresLaid.rank[s])) out.squares_missing += 1;
        }
      }
    }
    if (sr > 0) {
      for (let s = 0; s < this.stitchTiles.length / 2; s++) {
        if (!need[this.stitchTiles[s * 2]] && !need[this.stitchTiles[s * 2 + 1]]) continue;
        out.stitches_need += 1;
        if (!included(runs.stitches, this.stitchesLaid.rank[s])) out.stitches_missing += 1;
      }
    }
    return out;
  }

  /**
   * The points on which the `slid` reads of a kind may be centred, in units: a glyph's slot
   * centre, a point inside an own square near its upper left corner, a stitch's middle, a
   * point inside a plate near its upper left corner, and a mark's centre.
   */
  slidPoints(kind) {
    if (kind === "glyph") return this.glyphPoints;
    if (kind === "square") return Array.from(this.squaresLaid.xs, (x, k) => [x - 0.3, this.squaresLaid.ys[k] - 0.3]).flat();
    if (kind === "stitch") return Array.from(this.stitchesLaid.xs, (x, k) => [x, this.stitchesLaid.ys[k]]).flat();
    if (kind === "plate") return Array.from(this.ti, (i, k) => [i + 0.4, 2 * this.tj[k] + 0.4]).flat();
    return this.marks.flatMap((m) => [m.x, m.y]);
  }

  destroy() {
    for (const b of this.batches) b.destroy();
    this.view.destroy({ children: true });
  }
}
