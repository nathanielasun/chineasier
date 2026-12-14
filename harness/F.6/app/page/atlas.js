// The atlas of characters (file 08 section 4.15): drawn once by Canvas 2D from a Chinese
// face, at two sizes, one for a cell near `lod_char_px` and one four times larger.
//
// The lead's reading from round four (the brief of F.6, P1): a glyph of the smaller size is
// 14 points high, the height of the character that most words have in a cell of 28 px, and
// one of the larger 56, each times the screen's pixel ratio, with two pixels between glyphs.
// The atlas has mipmaps, so that a glyph drawn smaller than the size it is taken from is
// brought down through them and not by the linear filter alone. The first build's reading,
// 28 and 112 points, is worked out beside it as "the other reading", and decides nothing.
// Glyphs are laid out in rows, the larger first and the smaller after them, filling each
// texture from the top.

export const COUNT = 8105;
export const FIRST = 0x4e00;
export const GAP = 2;
export const SMALL_PT = 14;
export const LARGE_PT = 56;
export const SMALL_ALT_PT = 28;
export const LARGE_ALT_PT = 112;
/**
 * The font's size as a share of a glyph's box, the same at both sizes so that a character
 * does not change its size where it passes from one to the other. The ink of the face's 8,105
 * characters reaches 0.486 of the font's size from the box's middle (PingFang SC, measured
 * through CoreText by a reader of round four), so at this share it stays within 0.413 of the
 * box from the middle: clear of a tile's thin outline at a box half a cell wide, which takes
 * the outer 1/14 of such a box (0.429 from the middle), and at least 2 px clear of the gap
 * between glyphs.
 */
export const FONT_SHARE = 0.85;
/** The side of a page of the drawing's atlas at most: WebKit makes no canvas of more pixels than its square. */
const PAGE_MAX = 16384;

/** The faces tried, in order: Chinese faces that macOS has. */
const FACES = ["PingFang SC", "Hiragino Sans GB", "Heiti SC", "STHeiti", "Songti SC", "Hiragino Sans"];

/**
 * The first face of `FACES` that the system has. A face that is there draws a mixed line
 * alike whatever comes after it in the list; one that is not falls through to the generic
 * face, and a serif and a monospace face differ in the Latin letters.
 */
export function chooseFace() {
  const context = document.createElement("canvas").getContext("2d");
  const sample = "中国人的 mmmmmmmmmmlli 一二三";
  const width = (font) => {
    context.font = font;
    return context.measureText(sample).width;
  };
  for (const face of FACES) {
    if (width(`40px "${face}", serif`) === width(`40px "${face}", monospace`)) return face;
  }
  return "sans-serif";
}

/**
 * The bytes of a square RGBA texture of `side` pixels with its whole chain of mipmaps, as
 * WebGL 2 makes it: each level half the side of the one above, rounded down, to one pixel.
 */
export function chainBytes(side) {
  let bytes = 0;
  for (let s = side; s >= 1; s = s === 1 ? 0 : Math.max(1, Math.floor(s / 2))) bytes += s * s * 4;
  return bytes;
}

/** The side of a square that holds `COUNT` glyphs of `glyph` pixels in rows. */
export function squareSide(glyph) {
  const perRow = Math.ceil(Math.sqrt(COUNT));
  return perRow * (glyph + GAP);
}

/**
 * Lays out every glyph of both sizes in textures of `side` pixels a side: the larger in rows
 * first, then the smaller. Returns the textures' heights and, for each size, where each
 * glyph stands as `[texture, x, y]`.
 */
export function layout(side, small, large) {
  const heights = [0];
  let texture = 0;
  let y = 0;
  const place = (glyph) => {
    const step = glyph + GAP;
    const perRow = Math.floor(side / step);
    const at = new Int32Array(COUNT * 3);
    if (perRow < 1) return null;
    for (let i = 0; i < COUNT; i += perRow) {
      if (y + step > side) {
        texture += 1;
        heights.push(0);
        y = 0;
      }
      for (let k = 0; k < perRow && i + k < COUNT; k++) {
        at[(i + k) * 3] = texture;
        at[(i + k) * 3 + 1] = k * step;
        at[(i + k) * 3 + 2] = y;
      }
      y += step;
      heights[texture] = y;
    }
    return at;
  };
  const largeAt = place(large);
  const smallAt = place(small);
  if (!largeAt || !smallAt) return null;
  return { side, heights, large: largeAt, small: smallAt };
}

/** The least side of one square texture that holds both sizes as `layout` lays them out. */
export function bothSide(small, large) {
  const fits = (side) => {
    const laid = layout(side, small, large);
    return laid !== null && laid.heights.length === 1;
  };
  let low = Math.floor(Math.sqrt(COUNT * ((small + GAP) ** 2 + (large + GAP) ** 2)));
  let high = 2 * low + large;
  while (!fits(high)) high *= 2;
  while (low < high) {
    const middle = Math.floor((low + high) / 2);
    if (fits(middle)) high = middle;
    else low = middle + 1;
  }
  return low;
}

/** Draws the glyphs of `texture` from `laid` into a 2D context, white on nothing. */
function drawGlyphs(context, laid, texture, small, large, face) {
  context.fillStyle = "#ffffff";
  context.textAlign = "center";
  context.textBaseline = "middle";
  for (const [glyph, at] of [
    [large, laid.large],
    [small, laid.small],
  ]) {
    // Not rounded: the share is the same at both sizes.
    context.font = `${glyph * FONT_SHARE}px "${face}"`;
    for (let i = 0; i < COUNT; i++) {
      if (at[i * 3] !== texture) continue;
      context.fillText(String.fromCharCode(FIRST + i), at[i * 3 + 1] + glyph / 2, at[i * 3 + 2] + glyph / 2);
    }
  }
}

/** A canvas of `width` by `height` with a 2D context that holds pixels, or null. */
function makeCanvas(width, height) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  let context = null;
  try {
    context = canvas.getContext("2d");
  } catch {
    context = null;
  }
  if (!context) return { canvas, context: null };
  try {
    context.fillStyle = "#ffffff";
    context.fillRect(width - 1, height - 1, 1, 1);
    const corner = context.getImageData(width - 1, height - 1, 1, 1).data;
    context.clearRect(width - 1, height - 1, 1, 1);
    if (corner[3] !== 255) return { canvas, context: null };
  } catch {
    return { canvas, context: null };
  }
  return { canvas, context };
}

function release(canvas) {
  canvas.width = 0;
  canvas.height = 0;
}

/**
 * Draws a glyph of the texture through WebGL 2 into a small canvas and reads it back.
 * Returns 1 where some pixel of it is not blank.
 */
function readGlyph(gl, size, rect, side) {
  const vertex = `#version 300 es
in vec2 corner;
uniform vec4 rect;
out vec2 uv;
void main() {
  uv = mix(rect.xy, rect.zw, vec2(corner.x, 1.0 - corner.y));
  gl_Position = vec4(corner * 2.0 - 1.0, 0.0, 1.0);
}`;
  const fragment = `#version 300 es
precision highp float;
in vec2 uv;
uniform sampler2D atlas;
out vec4 colour;
void main() { colour = texture(atlas, uv); }`;
  const shader = (type, source) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, source);
    gl.compileShader(s);
    return s;
  };
  const program = gl.createProgram();
  gl.attachShader(program, shader(gl.VERTEX_SHADER, vertex));
  gl.attachShader(program, shader(gl.FRAGMENT_SHADER, fragment));
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return 0;
  gl.useProgram(program);
  const buffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
  const corner = gl.getAttribLocation(program, "corner");
  gl.enableVertexAttribArray(corner);
  gl.vertexAttribPointer(corner, 2, gl.FLOAT, false, 0, 0);
  gl.uniform4f(
    gl.getUniformLocation(program, "rect"),
    rect[0] / side,
    rect[1] / side,
    (rect[0] + size) / side,
    (rect[1] + size) / side,
  );
  gl.uniform1i(gl.getUniformLocation(program, "atlas"), 0);
  gl.viewport(0, 0, size, size);
  gl.clearColor(0, 0, 0, 0);
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  const pixels = new Uint8Array(size * size * 4);
  gl.readPixels(0, 0, size, size, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
  for (let i = 3; i < pixels.length; i += 4) if (pixels[i] !== 0) return 1;
  return 0;
}

/**
 * Statement 3: the atlas of both sizes drawn once into one canvas, put into one WebGL 2
 * texture with its mipmaps, and a glyph of its last row drawn and read back. Returns the
 * numbers of the `atlas` line, and the canvas where one texture held the atlas, so that the
 * drawing may use it as it stands, with the time its drawing took in `drawMs`, and the bytes
 * of the texture without its mipmaps in `baseBytes` (`texture_bytes` counts the whole chain,
 * since the atlas as drawn has it).
 *
 * `draw_ms` is left for the caller: it is the time of the atlas that the drawing uses, drawn
 * and sent to the GPU (harness/F.6/SESSION.md), which is this drawing and its sending by
 * `Atlas` where one texture holds the atlas, and the pages of `Atlas` alone where it does not.
 */
export function measure(maxTexture, ratio, face) {
  const small = Math.round(SMALL_PT * ratio);
  const large = Math.round(LARGE_PT * ratio);
  const smallAlt = Math.round(SMALL_ALT_PT * ratio);
  const largeAlt = Math.round(LARGE_ALT_PT * ratio);
  const side = bothSide(small, large);
  const numbers = {
    max_texture: maxTexture,
    side_small: squareSide(small),
    side_large: squareSide(large),
    side_both: side,
    side_small_alt: squareSide(smallAlt),
    side_large_alt: squareSide(largeAlt),
    side_both_alt: bothSide(smallAlt, largeAlt),
    canvas_made: 0,
    upload_error: 1,
    texture_bytes: chainBytes(side),
    glyph_ok: 0,
    pages: 1,
    draw_ms: 0,
    ratio,
  };
  const laid = layout(side, small, large);
  const started = performance.now();
  const { canvas, context } = makeCanvas(side, side);
  if (context) {
    numbers.canvas_made = 1;
    drawGlyphs(context, laid, 0, small, large, face);
    // A 2D canvas may put off its drawing until it is read: one pixel read makes it draw now.
    context.getImageData(0, 0, 1, 1);
  }
  const drawMs = performance.now() - started;

  const target = document.createElement("canvas");
  target.width = small;
  target.height = small;
  const gl = target.getContext("webgl2", { alpha: true, premultipliedAlpha: false, antialias: false });
  if (gl) {
    const texture = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    while (gl.getError() !== gl.NO_ERROR) {
      // what came before is not the upload's
    }
    try {
      if (numbers.canvas_made === 1) {
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, canvas);
      } else {
        // No canvas holds the atlas, so nothing of it can be sent: the texture alone is asked
        // for, at the atlas's side and with no pixels, to see whether WebGL would hold it.
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, side, side, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      }
      // The atlas as drawn has mipmaps: they are made here too, so that a texture that holds
      // the atlas and not its chain is caught as an error of the upload.
      gl.generateMipmap(gl.TEXTURE_2D);
      numbers.upload_error = gl.getError() === gl.NO_ERROR ? 0 : 1;
    } catch {
      numbers.upload_error = 1;
    }
    if (numbers.upload_error === 0 && numbers.canvas_made === 1) {
      // The last glyph laid out is the last of the smaller size, in the last row.
      const last = COUNT - 1;
      numbers.glyph_ok = readGlyph(gl, small, [laid.small[last * 3 + 1], laid.small[last * 3 + 2]], side);
    }
    gl.deleteTexture(texture);
    gl.getExtension("WEBGL_lose_context")?.loseContext();
  }
  release(target);
  const holds =
    numbers.canvas_made === 1 && numbers.upload_error === 0 && numbers.glyph_ok === 1 && side <= maxTexture;
  const baseBytes = side * side * 4;
  if (!holds) {
    const paged = layout(maxTexture, small, large);
    numbers.pages = paged ? paged.heights.length : 0;
    release(canvas);
    return { numbers, held: null, drawMs, baseBytes };
  }
  return { numbers, held: { canvas, laid, small, large }, drawMs, baseBytes };
}

/**
 * The atlas the drawing uses: the one texture where it held the atlas, and otherwise pages,
 * textures of the largest size that both sizes need, the fallback the text names. Each page
 * is drawn, handed to PixiJS and sent to the GPU, and then its canvas is let go, so that the
 * pixels are not held twice. `rebuild` draws them again, after a lost context.
 */
export class Atlas {
  constructor(PIXI, renderer, face, ratio, maxTexture, held) {
    this.PIXI = PIXI;
    this.renderer = renderer;
    this.face = face;
    this.small = Math.round(SMALL_PT * ratio);
    this.large = Math.round(LARGE_PT * ratio);
    this.ratio = ratio;
    this.laid = held ? held.laid : layout(Math.min(maxTexture, PAGE_MAX), this.small, this.large);
    // Each page keeps the size it was first made at, so that a page drawn again after a lost
    // context matches the frames of its glyphs.
    this.heights = this.laid.heights.map((height, page) => (page === 0 && held ? this.laid.side : height));
    this.sources = [];
    this.textures = { small: new Array(COUNT), large: new Array(COUNT) };
    this.pageOf = { small: new Uint8Array(COUNT), large: new Uint8Array(COUNT) };
    this.build(held ? held.canvas : null);
  }

  get pages() {
    return this.sources.length;
  }

  /**
   * Draws the pages that are not `given` and sends every page to the GPU with its mipmaps.
   * `drawMs` is the time from the start to the end of the upload and of the making of the
   * mipmaps, which `finish` waits for.
   */
  build(given) {
    const { PIXI, laid } = this;
    const started = performance.now();
    for (let page = 0; page < laid.heights.length; page++) {
      let canvas = page === 0 ? given : null;
      if (!canvas) {
        const made = makeCanvas(laid.side, this.heights[page]);
        if (!made.context) throw new Error(`no canvas could be made for page ${page} of the atlas`);
        drawGlyphs(made.context, laid, page, this.small, this.large, this.face);
        canvas = made.canvas;
      }
      let source = this.sources[page];
      if (!source) {
        // Mipmaps, as PixiJS 8.23.0 asks for them: with `autoGenerateMipmaps` the WebGL renderer
        // gives a source of WebGL 2 its whole chain of levels and makes them with
        // `generateMipmap` on every upload (GlTextureSystem), and with `mipmapFilter` linear as
        // well as `scaleMode` it sets the minifying filter to LINEAR_MIPMAP_LINEAR
        // (applyStyleParams): a glyph drawn smaller than its size is taken from the two levels
        // nearest its size, each filtered.
        source = new PIXI.CanvasSource({
          resource: canvas,
          scaleMode: "linear",
          mipmapFilter: "linear",
          autoGenerateMipmaps: true,
        });
        this.sources.push(source);
      } else {
        source.resource = canvas;
        source.update();
      }
      this.renderer.texture.initSource(source);
      release(canvas);
    }
    this.renderer.gl?.finish();
    this.drawMs = performance.now() - started;
    for (const [name, glyph, at] of [
      ["small", this.small, laid.small],
      ["large", this.large, laid.large],
    ]) {
      for (let i = 0; i < COUNT; i++) {
        const page = at[i * 3];
        this.pageOf[name][i] = page;
        if (!this.textures[name][i]) {
          this.textures[name][i] = new PIXI.Texture({
            source: this.sources[page],
            frame: new PIXI.Rectangle(at[i * 3 + 1], at[i * 3 + 2], glyph, glyph),
          });
        }
      }
    }
  }

  /**
   * The glyph whose cell begins nearest `top`, from `top` and before `bottom`, on `page`, as
   * `{ name, index }` (`name` the size, "small" or "large"), or null where none does: for
   * reading back a glyph from each quarter of a page (P10).
   */
  glyphIn(page, top, bottom) {
    let best = null;
    for (const name of ["large", "small"]) {
      const at = this.laid[name];
      for (let i = 0; i < COUNT; i++) {
        const y = at[i * 3 + 2];
        if (at[i * 3] === page && y >= top && y < bottom && (best === null || y < best.y)) best = { name, index: i, y };
      }
    }
    return best;
  }

  /** Draws every page again into fresh canvases and sends them to the GPU. */
  rebuild() {
    this.build(null);
  }

  /** Lets go of the textures and their pages. */
  destroy() {
    for (const name of ["small", "large"]) for (const texture of this.textures[name]) texture?.destroy(false);
    for (const source of this.sources) source.destroy();
    this.sources = [];
  }
}
