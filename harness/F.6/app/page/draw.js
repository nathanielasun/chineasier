// The drawing of the sheet, as file 08 sections 4.6, 4.7 and 4.15 have it, with PixiJS 8 on
// its WebGL back end: one scene of textured rectangles under a camera set from code.
//
// - Under `lod_char_px` every tile is drawn, as plain squares: its ground, its outline, and
//   for an unmet tile a dot of Guide a third of the cell wide. They are one batch, made once
//   and never changed: the camera moves the batch and nothing in it.
// - From `lod_char_px` only what is in view is drawn: each tile's ground and outline, its
//   characters where they are large enough, and a pattern's corner marks. That part is
//   made again whenever the cells in view, or the sizes their characters are drawn at,
//   change.
// - The lines between regions of the top level are drawn at every distance.
//
// The marks, the pictures and the routes are not drawn. Positions are in cells, with the
// middle of the sheet at 0, 0; a tile's square spans half a cell each way of its x and y.

// Each line at which something is drawn has a smaller size at which it goes again (P3), so
// that a hand resting on a line does not make it blink. This changes no level of file 08: it
// is how a level is held.
//
// The near level: from `lod_char_px`, and back to plain squares under NEAR_OUT_PX.
export const LOD_CHAR_PX = 28;
const NEAR_OUT_PX = 27;
/** A tile's characters, by their height: from half of `lod_char_px`, and gone under CHARS_OUT_PX. */
const CHARS_IN_PX = 14;
const CHARS_OUT_PX = 13;
/** The squares of single characters: from `lod_chars_px`, and gone under SQUARES_OUT_PX. */
export const LOD_CHARS_PX = 120;
const SQUARES_OUT_PX = 118;
/**
 * Where a glyph passes from the smaller size of the atlas to the larger (P2), by its height on
 * the screen in points; one rule for every glyph, held for each class of tile. The smaller
 * size (14 points) is at its own size at 14, and up to 16.5 it is enlarged at most 1.18 times,
 * which the linear filter leaves near its own look. Above, the larger (56 points) is brought
 * down through its mipmaps: at 16.5 points it is at 0.29 of its size and taken mostly from the
 * level of a quarter, a glyph of the smaller size made from the larger drawing, so the two
 * look alike at the change, and the larger never goes past that level into a coarser one.
 * Each size thus serves the heights nearest its own, and no glyph is enlarged much while a
 * nearer drawing of it is held. A glyph goes back to the smaller size only under
 * SOURCE_DOWN_PX, a tenth and more lower and still above 14, so that at a cell of 28 px a word
 * of two to four characters is drawn from the smaller size at its own size again.
 */
export const SOURCE_UP_PX = 16.5;
const SOURCE_DOWN_PX = 14.5;
/** The outlines, in cells: thin is a pixel at `lod_char_px`, and thick three times that. */
const THIN = 1 / LOD_CHAR_PX;
const THICK = 3 / LOD_CHAR_PX;
const UNMET_INK = 0.35;
/** A character's own state is drawn by the tiles' rule from this number on, past every tile's. */
const CHARACTER_STATES = 1 << 20;

// File 07 section 4.20.
export const PAPER = 0xf3f4f2;
const INK = 0x000000;
const GUIDE = 0xc8cbc7;
/** Ink at a quarter strength, laid on Paper. */
const INK_QUARTER = 0xb6b7b6;
const SCALE = [0x8c2a1e, 0x9e4602, 0xa76604, 0xaf8306, 0xafa22b, 0xa9bf68, 0xa9d99c];

export const STATE = { VALUE: 0, INFERRED: 1, NO_VALUE: 2, UNMET: 3, FRONTIER: 4 };

/** A fixed function of a tile's number that stands in for chance (lowbias32). */
function hash(i) {
  let x = (i + 0x9e3779b9) >>> 0;
  x ^= x >>> 16;
  x = Math.imul(x, 0x7feb352d);
  x ^= x >>> 15;
  x = Math.imul(x, 0x846ca68b);
  x ^= x >>> 16;
  return x >>> 0;
}

/**
 * A tile's state, by the brief's rule: met with a value for 5 in 10, met and inferred for 1,
 * met with no value for 1, unmet for 2, unmet on the frontier for 1; and its value.
 */
export function stateOf(i) {
  const h = hash(i);
  const share = h % 10;
  const state =
    share < 5
      ? STATE.VALUE
      : share === 5
        ? STATE.INFERRED
        : share === 6
          ? STATE.NO_VALUE
          : share < 9
            ? STATE.UNMET
            : STATE.FRONTIER;
  return { state, value: ((h >>> 8) % 1001) / 1000 };
}

function toLinear(c) {
  const v = c / 255;
  return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
}

function toByte(c) {
  const v = c <= 0.0031308 ? 12.92 * c : 1.055 * c ** (1 / 2.4) - 0.055;
  return Math.round(Math.min(1, Math.max(0, v)) * 255);
}

function toOklch(hex) {
  const r = toLinear((hex >> 16) & 255);
  const g = toLinear((hex >> 8) & 255);
  const b = toLinear(hex & 255);
  const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
  const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
  const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
  const L = 0.2104542553 * l + 0.793617785 * m - 0.0040720468 * s;
  const A = 1.9779984951 * l - 2.428592205 * m + 0.4505937099 * s;
  const B = 0.0259040371 * l + 0.7827717662 * m - 0.808675766 * s;
  return [L, Math.hypot(A, B), Math.atan2(B, A)];
}

function fromOklch([L, C, H]) {
  const A = C * Math.cos(H);
  const B = C * Math.sin(H);
  const l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3;
  const m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3;
  const s = (L - 0.0894841775 * A - 1.291485548 * B) ** 3;
  const r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s;
  const g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s;
  const b = -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s;
  return (toByte(r) << 16) | (toByte(g) << 8) | toByte(b);
}

const SCALE_LCH = SCALE.map(toOklch);

/** The scale's colour for a value from 0 to 1: its seven stops, interpolated in OKLCH. */
export function scaleColour(value) {
  const at = Math.min(Math.max(value, 0), 1) * 6;
  const i = Math.min(Math.floor(at), 5);
  const t = at - i;
  const [l0, c0, h0] = SCALE_LCH[i];
  const [l1, c1, h1] = SCALE_LCH[i + 1];
  let dh = h1 - h0;
  if (dh > Math.PI) dh -= 2 * Math.PI;
  if (dh < -Math.PI) dh += 2 * Math.PI;
  return fromOklch([l0 + (l1 - l0) * t, c0 + (c1 - c0) * t, h0 + dh * t]);
}

/** The character's place in the atlas, from 0 to 8,104. */
function charIndices(text) {
  const out = new Uint16Array(text.length);
  for (let k = 0; k < text.length; k++) out[k] = text.charCodeAt(k) - 0x4e00;
  return out;
}

export class Scene {
  /** Makes PixiJS's application on `canvas`, on WebGL 2, and the scene of `sheet`. */
  static async create(PIXI, canvas, sheet, width, height) {
    const app = new PIXI.Application();
    await app.init({
      canvas,
      width,
      height,
      resolution: window.devicePixelRatio,
      autoDensity: true,
      background: PAPER,
      antialias: false,
      preference: "webgl",
      powerPreference: "high-performance",
      autoStart: false,
      sharedTicker: false,
      gcActive: false,
      hello: false,
    });
    return new Scene(PIXI, app, sheet, width, height);
  }

  constructor(PIXI, app, sheet, width, height) {
    this.PIXI = PIXI;
    this.app = app;
    this.renderer = app.renderer;
    this.width = width;
    this.height = height;
    this.atlas = null;
    this.prepare(sheet);
    this.buildFar();
    this.buildNear();
  }

  /** WebGL's version, from the renderer's own context. */
  get webglVersion() {
    return this.renderer.context?.webGLVersion ?? 0;
  }

  get gl() {
    return this.renderer.gl;
  }

  prepare(sheet) {
    const tiles = sheet.tiles;
    const n = tiles.length;
    this.count = n;
    let reach = 0;
    for (const t of tiles) reach = Math.max(reach, Math.abs(t.x), Math.abs(t.y));
    this.reach = reach;
    this.side = 2 * reach + 1;
    this.grid = new Int32Array(this.side * this.side).fill(-1);
    this.tx = new Int16Array(n);
    this.ty = new Int16Array(n);
    this.state = new Uint8Array(n);
    this.ground = new Uint32Array(n);
    this.outline = new Int32Array(n);
    this.inset = new Float32Array(n);
    this.pattern = new Uint8Array(n);
    this.top = new Uint8Array(n);
    this.chars = new Array(n);
    const parentOf = new Map();
    const tops = new Map();
    for (const region of sheet.regions) parentOf.set(region.region, region.parent);
    const topOf = (code) => {
      let at = code;
      while (parentOf.get(at)) at = parentOf.get(at);
      if (!tops.has(at)) tops.set(at, tops.size);
      return tops.get(at);
    };
    for (let i = 0; i < n; i++) {
      const t = tiles[i];
      this.tx[i] = t.x;
      this.ty[i] = t.y;
      this.grid[(t.y + reach) * this.side + (t.x + reach)] = i;
    }
    for (let i = 0; i < n; i++) {
      const t = tiles[i];
      this.top[i] = topOf(t.region);
      const { state, value } = stateOf(i);
      this.state[i] = state;
      switch (state) {
        case STATE.VALUE:
          this.ground[i] = scaleColour(value);
          this.outline[i] = INK_QUARTER;
          this.inset[i] = THIN;
          break;
        case STATE.INFERRED:
          this.ground[i] = PAPER;
          this.outline[i] = scaleColour(value);
          this.inset[i] = THICK;
          break;
        case STATE.NO_VALUE:
          this.ground[i] = PAPER;
          this.outline[i] = GUIDE;
          this.inset[i] = THIN;
          break;
        case STATE.UNMET:
          this.ground[i] = PAPER;
          this.outline[i] = -1;
          break;
        default:
          this.ground[i] = PAPER;
          this.outline[i] = INK;
          this.inset[i] = THIN;
      }
      if (t.kind === "pattern") {
        this.pattern[i] = 1;
        this.chars[i] = t.written.map(charIndices);
      } else {
        this.chars[i] = charIndices(t.written);
      }
    }
    // The classes of tile by the height of their characters as a share of the cell (file 08
    // section 4.6): a word's by the count of characters in its first line, a pattern's by the
    // greater of its lines and its longest word, in its square of four fifths. What depends on
    // that height is held for each class between rebuilds, so that every tile of a class
    // changes at one size and goes back at a smaller one.
    const classes = new Map();
    this.klass = new Uint8Array(n);
    this.factor = [];
    for (let i = 0; i < n; i++) {
      let name;
      let factor;
      if (this.pattern[i]) {
        const words = this.chars[i];
        let longest = 0;
        for (const w of words) longest = Math.max(longest, w.length);
        const m = Math.max(words.length, longest);
        name = `p${m}`;
        factor = m === 0 ? 0 : 0.8 / m;
      } else {
        const count = this.chars[i].length;
        const first = count <= 2 ? count : Math.ceil(count / 2);
        name = `w${first}`;
        factor = first === 0 ? 0 : 1 / first;
      }
      if (!classes.has(name)) {
        classes.set(name, this.factor.length);
        this.factor.push(factor);
      }
      this.klass[i] = classes.get(name);
    }
    /** For each class, 1 where its glyphs are taken from the larger size of the atlas. */
    this.large = new Uint8Array(this.factor.length);
    /** For each class, 1 where its tiles' characters are drawn (from the near level on). */
    this.shown = new Uint8Array(this.factor.length);
    /** Whether the near level is drawn, and whether a word's characters have squares of their own. */
    this.near = false;
    this.split = false;
  }

  /**
   * Holds what is drawn at the cell's side `cell`, each by its pair of sizes: the near level
   * (P3), the squares of single characters (P3), and for each class of tile whether its
   * characters are drawn (P3) and the size of the atlas they are taken from (P2). Called with
   * every frame, so that each follows the cell's sides one after another as a hand gives them.
   */
  hold(cell) {
    if (!this.near && cell >= LOD_CHAR_PX) this.near = true;
    else if (this.near && cell < NEAR_OUT_PX) this.near = false;
    if (!this.split && cell >= LOD_CHARS_PX) this.split = true;
    else if (this.split && cell < SQUARES_OUT_PX) this.split = false;
    for (let k = 0; k < this.factor.length; k++) {
      const h = this.factor[k] * cell;
      if (!this.shown[k] && h >= CHARS_IN_PX) this.shown[k] = 1;
      else if (this.shown[k] && h < CHARS_OUT_PX) this.shown[k] = 0;
      if (!this.large[k] && h > SOURCE_UP_PX) this.large[k] = 1;
      else if (this.large[k] && h < SOURCE_DOWN_PX) this.large[k] = 0;
    }
  }

  tileAt(x, y) {
    const r = this.reach;
    if (x < -r || x > r || y < -r || y > r) return -1;
    return this.grid[(y + r) * this.side + (x + r)];
  }

  /**
   * The cells that the stage shows at least in part with the camera `{ x, y, cell }`, as the
   * least and greatest x and y, held to the sheet's square.
   */
  inView(camera) {
    const halfW = this.width / 2 / camera.cell;
    const halfH = this.height / 2 / camera.cell;
    const r = this.reach;
    return {
      xmin: Math.max(-r, Math.floor(camera.x - halfW - 0.5) + 1),
      xmax: Math.min(r, Math.ceil(camera.x + halfW + 0.5) - 1),
      ymin: Math.max(-r, Math.floor(camera.y - halfH - 0.5) + 1),
      ymax: Math.min(r, Math.ceil(camera.y + halfH + 0.5) - 1),
    };
  }

  /**
   * The tiles of the far batch whose cells lie from `xmin` to `xmax` and from `ymin` to `ymax`,
   * both ends in, from the sums that `buildFar` made as it put the tiles into the batch.
   */
  tilesIn({ xmin, xmax, ymin, ymax }) {
    if (xmin > xmax || ymin > ymax) return 0;
    const r = this.reach;
    const across = this.side + 1;
    const x0 = xmin + r;
    const x1 = xmax + r + 1;
    const y0 = ymin + r;
    const y1 = ymax + r + 1;
    const s = this.sums;
    return s[y1 * across + x1] - s[y0 * across + x1] - s[y1 * across + x0] + s[y0 * across + x0];
  }

  /** A known tile for the square read back after waking: met with a deep colour, near the middle. */
  knownTile() {
    for (let i = 0; i < this.count; i++) {
      const d = this.tx[i] * this.tx[i] + this.ty[i] * this.ty[i];
      if (this.state[i] === STATE.VALUE && d >= 100 && (this.ground[i] >> 16) < 0xa0) {
        return { index: i, x: this.tx[i], y: this.ty[i], colour: this.ground[i] };
      }
    }
    return { index: 0, x: this.tx[0], y: this.ty[0], colour: this.ground[0] };
  }

  /** A met word of one character near the middle, whose glyph fills its cell: for reading back ink. */
  inkTile() {
    for (let i = 0; i < this.count; i++) {
      const d = this.tx[i] * this.tx[i] + this.ty[i] * this.ty[i];
      if (this.state[i] === STATE.VALUE && !this.pattern[i] && this.chars[i].length === 1 && d >= 100) {
        return { index: i, x: this.tx[i], y: this.ty[i] };
      }
    }
    return { index: 0, x: this.tx[0], y: this.ty[0] };
  }

  /** Puts a tile's squares into `out`, by `make(x, y, w, h, colour)`. */
  squares(i, make, withDot) {
    const x0 = this.tx[i] - 0.5;
    const y0 = this.ty[i] - 0.5;
    const outline = this.outline[i];
    let n = 0;
    if (outline >= 0) {
      const inset = this.inset[i];
      make(x0, y0, 1, 1, outline);
      make(x0 + inset, y0 + inset, 1 - 2 * inset, 1 - 2 * inset, this.ground[i]);
      n = 2;
    } else {
      make(x0, y0, 1, 1, this.ground[i]);
      n = 1;
    }
    const unmet = this.state[i] === STATE.UNMET || this.state[i] === STATE.FRONTIER;
    if (withDot && unmet) {
      make(x0 + 1 / 3, y0 + 1 / 3, 1 / 3, 1 / 3, GUIDE);
      n += 1;
    }
    return n;
  }

  /** The line between tile `i` and its neighbour at `dx`, `dy`, where their regions of the top level differ. */
  edge(i, dx, dy, make) {
    const j = this.tileAt(this.tx[i] + dx, this.ty[i] + dy);
    if (j < 0 || this.top[j] === this.top[i]) return 0;
    const x = this.tx[i];
    const y = this.ty[i];
    if (dx !== 0) make(x + dx * 0.5 - THIN / 2, y - 0.5, THIN, 1, GUIDE);
    else make(x - 0.5, y + dy * 0.5 - THIN / 2, 1, THIN, GUIDE);
    return 1;
  }

  buildFar() {
    const { PIXI } = this;
    const white = PIXI.Texture.WHITE;
    const make = (into) => (x, y, w, h, colour) => {
      into.push(new PIXI.Particle({ texture: white, x, y, scaleX: w, scaleY: h, tint: colour }));
    };
    const squares = [];
    const lines = [];
    const square = make(squares);
    const line = make(lines);
    // The cells of the tiles put into the batch, each marked as its squares are put, so that a
    // frame counts the tiles of the batch on the stage and not the cells of the grid.
    const side = this.side;
    const reach = this.reach;
    const put = new Uint8Array(side * side);
    for (let i = 0; i < this.count; i++) {
      const before = squares.length;
      this.squares(i, square, true);
      if (squares.length > before) put[(this.ty[i] + reach) * side + (this.tx[i] + reach)] = 1;
      this.edge(i, 1, 0, line);
      this.edge(i, 0, 1, line);
    }
    // The tiles of the batch in each rectangle of cells, by sums from the upper left corner,
    // so that a frame can say in a few steps how many of them lie on the stage.
    const across = side + 1;
    this.sums = new Int32Array(across * across);
    for (let gy = 0; gy < side; gy++) {
      let row = 0;
      for (let gx = 0; gx < side; gx++) {
        row += put[gy * side + gx];
        this.sums[(gy + 1) * across + gx + 1] = this.sums[gy * across + gx + 1] + row;
      }
    }
    const still = { position: false, vertex: false, rotation: false, uvs: false, color: false };
    this.farSquares = new PIXI.ParticleContainer({ texture: white, dynamicProperties: still, particles: squares });
    this.farLines = new PIXI.ParticleContainer({ texture: white, dynamicProperties: still, particles: lines });
    // A container given its particles at the start sends what does not move only once it is told to.
    this.farSquares.update();
    this.farLines.update();
    this.farRoot = new PIXI.Container();
    this.farRoot.addChild(this.farSquares, this.farLines);
    this.app.stage.addChild(this.farRoot);
    this.farCounts = { rects: squares.length + lines.length, chars: 0, glyphs: 0, tiles: 0 };
  }

  buildNear() {
    const { PIXI } = this;
    this.moving = { position: true, vertex: true, rotation: false, uvs: true, color: true };
    this.nearSquares = new PIXI.ParticleContainer({ texture: PIXI.Texture.WHITE, dynamicProperties: this.moving });
    this.nearRoot = new PIXI.Container();
    this.nearRoot.addChild(this.nearSquares);
    this.nearRoot.visible = false;
    this.app.stage.addChild(this.nearRoot);
    this.glyphLayers = [];
    this.pool = [];
    this.nearKey = null;
    this.nearCounts = { rects: 0, chars: 0, glyphs: 0, tiles: 0 };
    this.glyphsShown = true;
    /** The counts of the near level's makings again in a leg (P10), or null where none is kept. */
    this.rebuilt = null;
  }

  /**
   * P10: starts (`on`) or ends the counts of the near level's makings again for a leg. Each
   * making again counts its glyphs by the size of the atlas they are taken from and by the
   * ratio of their drawn height to their height in the atlas (under 1, from 1 to 1.25, over),
   * and the tiles in view without characters. Ends with the most and the least of each count
   * as the fields of the `rebuilt` line, or null where the near level was not made again.
   */
  countRebuilds(on) {
    if (on) {
      this.rebuilt = { n: 0, max: new Array(7).fill(0), min: new Array(7).fill(0) };
      return null;
    }
    const kept = this.rebuilt;
    this.rebuilt = null;
    if (!kept || kept.n === 0) return null;
    const names = ["small_under", "small_fit", "small_over", "large_under", "large_fit", "large_over", "bare"];
    const fields = {};
    names.forEach((name, k) => {
      fields[`${name}_max`] = kept.max[k];
      fields[`${name}_min`] = kept.min[k];
    });
    return fields;
  }

  /** Adds one making again's counts to those of the leg. */
  tally(bands, bare) {
    const kept = this.rebuilt;
    [...bands, bare].forEach((value, k) => {
      kept.max[k] = kept.n === 0 ? value : Math.max(kept.max[k], value);
      kept.min[k] = kept.n === 0 ? value : Math.min(kept.min[k], value);
    });
    kept.n += 1;
  }

  /** Gives the scene its atlas, with one layer of glyphs for each page of it. */
  setAtlas(atlas) {
    const { PIXI } = this;
    for (const layer of this.glyphLayers) layer.destroy();
    this.atlas = atlas;
    this.glyphLayers = atlas.sources.map((source) => {
      const layer = new PIXI.ParticleContainer({
        texture: new PIXI.Texture({ source }),
        dynamicProperties: this.moving,
      });
      this.nearRoot.addChild(layer);
      return layer;
    });
    this.nearKey = null;
  }

  /** Whether glyphs are drawn: not while the atlas is being drawn again. */
  showGlyphs(shown) {
    this.glyphsShown = shown;
    this.nearKey = null;
  }

  take() {
    if (this.used === this.pool.length) this.pool.push(new this.PIXI.Particle({ texture: this.PIXI.Texture.WHITE }));
    return this.pool[this.used++];
  }

  rebuildNear(camera) {
    const cell = camera.cell;
    const { xmin, xmax, ymin, ymax } = this.inView(camera);
    const key = `${xmin},${xmax},${ymin},${ymax},${this.split ? 1 : 0},${this.shown.join("")},${this.large.join("")}`;
    if (key === this.nearKey) return;
    this.nearKey = key;

    const white = this.PIXI.Texture.WHITE;
    this.used = 0;
    const squares = [];
    const pages = this.glyphLayers.map(() => []);
    const square = (x, y, w, h, colour) => {
      const p = this.take();
      p.texture = white;
      p.x = x;
      p.y = y;
      p.scaleX = w;
      p.scaleY = h;
      p._alpha = 1;
      p.tint = colour;
      squares.push(p);
    };
    const atlas = this.glyphsShown ? this.atlas : null;
    let glyphs = 0;
    // P10, while a leg keeps counts: the glyphs by size of the atlas and by ratio of drawn
    // height to atlas height, small under, fit, over, then large under, fit, over.
    const bands = this.rebuilt ? new Int32Array(6) : null;
    const resolution = this.renderer.resolution;
    const glyph = (c, x, y, h, alpha, big) => {
      const name = big ? "large" : "small";
      const p = this.take();
      p.texture = atlas.textures[name][c];
      p.x = x;
      p.y = y;
      p.scaleX = p.scaleY = h / (big ? atlas.large : atlas.small);
      p._alpha = alpha;
      p.tint = INK;
      pages[atlas.pageOf[name][c]].push(p);
      glyphs += 1;
      if (bands) {
        const ratio = (h * cell * resolution) / (big ? atlas.large : atlas.small);
        bands[(big ? 3 : 0) + (ratio < 1 ? 0 : ratio <= 1.25 ? 1 : 2)] += 1;
      }
    };
    let chars = 0;
    let tiles = 0;
    for (let y = ymin; y <= ymax; y++) {
      for (let x = xmin; x <= xmax; x++) {
        const i = this.tileAt(x, y);
        if (i < 0) continue;
        tiles += 1;
        // A word under its size is drawn as tiles are further out (file 08 section 4.6): its
        // ground and outline, and an unmet one its dot. A pattern's tile shows its marks alone.
        this.squares(i, square, !this.pattern[i] && !this.shown[this.klass[i]]);
        this.edge(i, 1, 0, square);
        this.edge(i, 0, 1, square);
        if (x === xmin) this.edge(i, -1, 0, square);
        if (y === ymin) this.edge(i, 0, -1, square);
        const unmet = this.state[i] === STATE.UNMET || this.state[i] === STATE.FRONTIER;
        const alpha = unmet ? UNMET_INK : 1;
        if (this.pattern[i]) {
          this.corners(i, square, alpha);
          if (atlas && this.patternChars(i, cell, glyph, alpha)) chars += 1;
        } else if (atlas && this.wordChars(i, cell, glyph, alpha, square)) {
          chars += 1;
        }
      }
    }
    this.nearSquares.particleChildren = squares;
    this.nearSquares.update();
    this.glyphLayers.forEach((layer, page) => {
      layer.particleChildren = pages[page];
      layer.update();
    });
    this.nearCounts = { rects: squares.length, chars, glyphs, tiles };
    if (bands) this.tally(bands, tiles - chars);
  }

  /**
   * A word's characters (file 08 section 4.6): one line for one or two, else two lines, the
   * first holding the larger half. From `lod_chars_px` a word of several characters shows
   * each character as a square of its own, in that character's colour (section 4.7): here
   * the colour of its value where the same rule as the tiles' gives it one, and paper where not.
   */
  wordChars(i, cell, glyph, alpha, square) {
    const cs = this.chars[i];
    const n = cs.length;
    const first = n <= 2 ? n : Math.ceil(n / 2);
    const h = this.factor[this.klass[i]];
    const big = this.large[this.klass[i]] === 1;
    if (n === 0 || !this.shown[this.klass[i]]) return false;
    const split = n > 1 && this.split;
    const lines = n <= 2 ? [[0, n]] : [[0, first], [first, n]];
    const top = this.ty[i] - (lines.length * h) / 2;
    lines.forEach(([from, to], row) => {
      const left = this.tx[i] - ((to - from) * h) / 2;
      for (let k = from; k < to; k++) {
        const x = left + (k - from) * h;
        const y = top + row * h;
        // A character whose own state has a value stands on a square in its colour, the whole
        // of its box, and is drawn in full Ink, not in an unmet word's pale ink (P5: file 08 is
        // of two minds here, and this is the lead's recommendation, put to the owner).
        let ink = alpha;
        if (split) {
          const own = stateOf(CHARACTER_STATES + cs[k]);
          if (own.state === STATE.VALUE) {
            square(x, y, h, h, scaleColour(own.value));
            ink = 1;
          }
        }
        glyph(cs[k], x, y, h, ink, big);
      }
    });
    return true;
  }

  /** A pattern's words, a line each, in a square four fifths of the tile's side. */
  patternChars(i, cell, glyph, alpha) {
    const words = this.chars[i];
    const h = this.factor[this.klass[i]];
    const big = this.large[this.klass[i]] === 1;
    if (words.length === 0 || !this.shown[this.klass[i]]) return false;
    const top = this.ty[i] - (words.length * h) / 2;
    words.forEach((w, row) => {
      const left = this.tx[i] - (w.length * h) / 2;
      for (let k = 0; k < w.length; k++) glyph(w[k], left + k * h, top + row * h, h, alpha, big);
    });
    return true;
  }

  /** A pattern's sign: two short lines at the upper left corner and two at the lower right, each a fifth of the side. */
  corners(i, square, alpha) {
    const x0 = this.tx[i] - 0.5;
    const y0 = this.ty[i] - 0.5;
    const ink = alpha < 1 ? 0x9e9f9d : INK;
    square(x0, y0, 0.2, THIN, ink);
    square(x0, y0, THIN, 0.2, ink);
    square(x0 + 0.8, y0 + 1 - THIN, 0.2, THIN, ink);
    square(x0 + 1 - THIN, y0 + 0.8, THIN, 0.2, ink);
  }

  resize(width, height) {
    this.width = width;
    this.height = height;
    this.renderer.resize(width, height);
    this.nearKey = null;
  }

  /**
   * Draws one frame with the camera `{ x, y, cell }` and returns what it drew: the rectangles,
   * the tiles with characters, the characters, and the tiles. Under `lod_char_px` the whole
   * batch is handed over in every frame: the rectangles are the whole batch, and the tiles are
   * those of the batch whose cells lie at least in part on the stage. From it, only the tiles
   * in view are sent, and both count what the near batch was given. The near level, once it
   * has come at `lod_char_px`, is held until the cell is under NEAR_OUT_PX (P3).
   */
  frame(camera) {
    this.hold(camera.cell);
    const near = this.near;
    this.farRoot.visible = !near;
    this.nearRoot.visible = near;
    const root = near ? this.nearRoot : this.farRoot;
    root.scale.set(camera.cell);
    root.position.set(this.width / 2 - camera.x * camera.cell, this.height / 2 - camera.y * camera.cell);
    if (near) this.rebuildNear(camera);
    else this.farCounts.tiles = this.tilesIn(this.inView(camera));
    this.renderer.render(this.app.stage);
    return near ? this.nearCounts : this.farCounts;
  }

  /**
   * The pixels of the frame just drawn in a square of `side` points centred on a point of
   * the stage, as RGBA bytes: call it straight after `frame`, before the page is composed.
   */
  readSquare(x, y, side) {
    const gl = this.gl;
    const resolution = this.renderer.resolution;
    const n = Math.max(1, Math.round(side * resolution));
    const out = new Uint8Array(n * n * 4);
    if (!gl || gl.isContextLost()) return out;
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.readPixels(
      Math.floor(x * resolution - n / 2),
      Math.floor(gl.drawingBufferHeight - y * resolution - n / 2),
      n,
      n,
      gl.RGBA,
      gl.UNSIGNED_BYTE,
      out,
    );
    // PixiJS keeps its own record of what is bound, which the reading has changed.
    this.renderer.resetState();
    return out;
  }

  /** The colour of the frame just drawn at a point of the stage, in points. */
  readPixel(x, y) {
    return this.readSquare(x, y, 1 / this.renderer.resolution).subarray(0, 4);
  }

  /**
   * Draws the frame of `inkTile` at `lod_chars_px` in the middle of the stage and counts
   * its pixels of ink: more than none where the glyphs are drawn.
   */
  inkCount() {
    const tile = this.inkTile();
    this.frame({ x: tile.x, y: tile.y, cell: LOD_CHARS_PX });
    return inkIn(this.readSquare(this.width / 2, this.height / 2, LOD_CHARS_PX * 0.8));
  }

  /**
   * Draws a frame of two known glyphs alone on paper, each from the atlas in use at the size
   * it was drawn at: the last glyph of the smaller size, which the atlas lays out last, in its
   * last row and on its last page, and the first of the larger, which it lays out first. Counts
   * the pixels of ink read back from each: `{ small, large }`, none where the page that holds
   * the glyph came out blank.
   */
  inkCounts() {
    const atlas = this.atlas;
    if (!atlas || !this.gl || this.gl.isContextLost()) return { small: 0, large: 0 };
    const { PIXI } = this;
    const probe = new PIXI.Container();
    const place = (texture, glyph, x) => {
      const sprite = new PIXI.Sprite(texture);
      sprite.anchor.set(0.5);
      sprite.width = glyph / atlas.ratio;
      sprite.height = glyph / atlas.ratio;
      sprite.tint = INK;
      sprite.position.set(x, this.height / 2);
      probe.addChild(sprite);
      return glyph / atlas.ratio;
    };
    const smallAt = this.width / 2 - 120;
    const largeAt = this.width / 2 + 60;
    const smallSide = place(atlas.textures.small[atlas.textures.small.length - 1], atlas.small, smallAt);
    const largeSide = place(atlas.textures.large[0], atlas.large, largeAt);
    this.farRoot.visible = false;
    this.nearRoot.visible = false;
    this.app.stage.addChild(probe);
    this.renderer.render(this.app.stage);
    const small = inkIn(this.readSquare(smallAt, this.height / 2, smallSide));
    const large = inkIn(this.readSquare(largeAt, this.height / 2, largeSide));
    this.app.stage.removeChild(probe);
    probe.destroy({ children: true });
    return { small, large };
  }

  /**
   * P10: a glyph from each quarter of each page of the atlas in use, by height (of the one
   * texture, where one holds it), each drawn alone on paper at its own size and read back, so
   * that a page blank lower down is caught. Returns how many were read, and how many of them
   * had no pixel darker than paper.
   */
  quarters() {
    const atlas = this.atlas;
    if (!atlas || !this.gl || this.gl.isContextLost()) return { read: 0, blank: 0 };
    let read = 0;
    let blank = 0;
    for (let page = 0; page < atlas.pages; page++) {
      const height = atlas.heights[page];
      for (let q = 0; q < 4; q++) {
        const found = atlas.glyphIn(page, (q * height) / 4, ((q + 1) * height) / 4);
        if (!found) continue;
        read += 1;
        if (this.glyphMarks(atlas.textures[found.name][found.index], atlas[found.name]) === 0) blank += 1;
      }
    }
    return { read, blank };
  }

  /** Draws one glyph of `glyph` pixels alone on paper, at its own size, and counts its marks. */
  glyphMarks(texture, glyph) {
    const { PIXI } = this;
    const side = glyph / this.atlas.ratio;
    const sprite = new PIXI.Sprite(texture);
    sprite.anchor.set(0.5);
    sprite.width = side;
    sprite.height = side;
    sprite.tint = INK;
    sprite.position.set(this.width / 2, this.height / 2);
    this.farRoot.visible = false;
    this.nearRoot.visible = false;
    this.app.stage.addChild(sprite);
    this.renderer.render(this.app.stage);
    const marks = marked(this.readSquare(this.width / 2, this.height / 2, side));
    this.app.stage.removeChild(sprite);
    sprite.destroy();
    return marks;
  }

  /**
   * P10: one view at a cell of `lod_char_px`, the sheet's middle at the stage's, drawn twice,
   * the second time moved half a drawn pixel, and the ink over the same known glyphs read
   * back each time from the same squares of the stage, as `inkCounts` reads it. The glyphs are
   * those of the four words of two characters and the two of one nearest the middle that are
   * met with no value, on paper in full Ink: the smaller size of the atlas at its own size, and
   * the larger at half of it. Gives the counts of ink, and the darkness of the same squares
   * summed in pixels of full ink, which the filter's spreading of a stroke leaves nearly as it was.
   */
  twice() {
    const cell = LOD_CHAR_PX;
    const camera = { x: 0, y: 0, cell };
    const shift = 0.5;
    const boxes = this.knownGlyphs(camera, 4, 2);
    this.frame(camera);
    const first = boxes.map((b) => this.readSquare(b.x, b.y, b.side));
    this.frame({ x: shift / (this.renderer.resolution * cell), y: 0, cell });
    const second = boxes.map((b) => this.readSquare(b.x, b.y, b.side));
    return {
      shift,
      first: first.map(inkIn),
      second: second.map(inkIn),
      firstMass: first.map(darkness),
      secondMass: second.map(darkness),
    };
  }

  /**
   * The squares of the stage, in points, that the glyphs of `pairs` words of two characters and
   * `singles` of one take with the camera `camera`: words met with no value, nearest the
   * sheet's middle, in a fixed order.
   */
  knownGlyphs(camera, pairs, singles) {
    const near = [];
    for (let i = 0; i < this.count; i++) {
      const n = this.chars[i].length;
      if (this.pattern[i] || this.state[i] !== STATE.NO_VALUE || (n !== 1 && n !== 2)) continue;
      if (Math.abs(this.tx[i]) <= 8 && Math.abs(this.ty[i]) <= 5) near.push(i);
    }
    const d = (i) => this.tx[i] * this.tx[i] + this.ty[i] * this.ty[i];
    near.sort((a, b) => d(a) - d(b) || this.ty[a] - this.ty[b] || this.tx[a] - this.tx[b]);
    const boxes = [];
    const box = (x, y, h) =>
      boxes.push({
        x: this.width / 2 + (x - camera.x) * camera.cell,
        y: this.height / 2 + (y - camera.y) * camera.cell,
        side: h * camera.cell,
      });
    let twos = 0;
    let ones = 0;
    for (const i of near) {
      if (this.chars[i].length === 2 && twos < pairs) {
        twos += 1;
        box(this.tx[i] - 0.25, this.ty[i], 0.5);
        box(this.tx[i] + 0.25, this.ty[i], 0.5);
      } else if (this.chars[i].length === 1 && ones < singles) {
        ones += 1;
        box(this.tx[i], this.ty[i], 1);
      }
    }
    return boxes;
  }

  destroy() {
    try {
      this.app.destroy({ removeView: false }, { children: true });
    } catch {
      // a scene whose context is gone may not let go cleanly
    }
  }
}

/** The pixels of ink among RGBA bytes: near black, as a glyph is drawn on paper. */
function inkIn(pixels) {
  let ink = 0;
  for (let i = 0; i < pixels.length; i += 4) if (pixels[i] + pixels[i + 1] + pixels[i + 2] < 60) ink += 1;
  return ink;
}

/** Paper's three channels summed (0xf3f4f2). */
const PAPER_SUM = 0xf3 + 0xf4 + 0xf2;

/** The pixels among RGBA bytes that are darker than paper: any mark at all. */
function marked(pixels) {
  let marks = 0;
  for (let i = 0; i < pixels.length; i += 4) if (pixels[i] + pixels[i + 1] + pixels[i + 2] < PAPER_SUM - 30) marks += 1;
  return marks;
}

/** The darkness among RGBA bytes against paper, summed in pixels of full ink. */
function darkness(pixels) {
  let sum = 0;
  for (let i = 0; i < pixels.length; i += 4) sum += Math.max(0, PAPER_SUM - pixels[i] - pixels[i + 1] - pixels[i + 2]);
  return sum / PAPER_SUM;
}

/** Whether a pixel has a colour, within three of each channel. */
export function sameColour(pixel, colour) {
  return (
    Math.abs(pixel[0] - ((colour >> 16) & 255)) <= 3 &&
    Math.abs(pixel[1] - ((colour >> 8) & 255)) <= 3 &&
    Math.abs(pixel[2] - (colour & 255)) <= 3
  );
}
