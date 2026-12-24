// The atlas of characters (file 08 section 4.15): one channel, which holds how much of each
// pixel a stroke covers, drawn once by Canvas 2D from the bundled face at the size a character
// has in the nearest view, and sent as textures of `r8unorm` with mipmaps that the web view
// makes. Every character of the three sheets has a glyph, and one cell more is filled whole,
// for statement 11.
//
// As PixiJS 8.23 makes such a texture (read in its source): a `BufferImageSource` of format
// `r8unorm` is sent by `glUploadBufferImageResource` as `texImage2D(TEXTURE_2D, 0, R8, w, h, 0,
// RED, UNSIGNED_BYTE, data)`; with `autoGenerateMipmaps` `GlTextureSystem` gives it the whole
// chain of levels and calls `generateMipmap` after the upload, and with `scaleMode` linear the
// minifying filter is `LINEAR_MIPMAP_LINEAR` (`applyStyleParams`).

import { KEPT } from "./kept.js";

/** p_near (file 08 section 4.16). */
export const P_NEAR = 48;
/**
 * The height of a character that the atlas is drawn at, in units: the height kept (file 08
 * section 4.1), in every start. A glyph is `P_NEAR` times it times the screen's ratio, 76.8
 * device px on a screen of ratio 2.
 */
export const HEIGHT = KEPT.height;
/** The side of a page in device px, where the largest texture allows it. */
export const PAGE_SIDE = 4096;
/** The side of a glyph's cell in device px at most, so that 4,501 glyphs take three pages. */
const CELL_MAX = 105;
/**
 * A cell's side over the glyph's size: 105 device px round a glyph of 88.32, the share of round
 * 5a's atlas, so that a glyph of 76.8 has a cell of 92.
 */
const CELL_SHARE = 105 / 88.32;

/** A canvas of `width` by `height` with a 2D context that holds pixels, or null. */
export function makeCanvas(width, height) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  let context = null;
  try {
    context = canvas.getContext("2d", { willReadFrequently: true });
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

export function release(canvas) {
  canvas.width = 0;
  canvas.height = 0;
}

/**
 * The bytes of a square texture of one channel of `side` pixels with its whole chain of
 * mipmaps, as WebGL 2 makes it: each level half the side of the one above, rounded down, to
 * one pixel.
 */
export function chainBytes(side) {
  let bytes = 0;
  for (let s = side; s >= 1; s = s === 1 ? 0 : Math.max(1, Math.floor(s / 2))) bytes += s * s;
  return bytes;
}

/** The sizes of the atlas on a screen of `ratio` and a largest texture of `maxTexture`. */
export function atlasSizes(ratio, maxTexture) {
  const glyphPx = P_NEAR * HEIGHT * ratio;
  const pageSide = Math.min(PAGE_SIDE, maxTexture);
  const cell = Math.min(CELL_MAX, Math.ceil(glyphPx * CELL_SHARE));
  const perRow = Math.floor(pageSide / cell);
  return { glyphPx, pageSide, cell, perRow, perPage: perRow * perRow };
}

/**
 * Draws a page of `sizes.pageSide` with Canvas 2D, white on nothing: each of `cells`, a list of
 * `{ cell, glyph }`, where `glyph` is a character drawn in the face `family`, centred in its
 * cell, or null for the solid cell, filled whole. Returns the canvas's alpha, one byte a pixel,
 * and the time of the drawing.
 */
export function drawPage(cells, sizes, family) {
  const { pageSide, cell, perRow, glyphPx } = sizes;
  const made = makeCanvas(pageSide, pageSide);
  if (!made.context) throw new Error("no canvas of a page of the atlas could be made");
  const started = performance.now();
  const context = made.context;
  made.canvas.lang = "zh-Hans";
  context.fillStyle = "#ffffff";
  context.textAlign = "center";
  context.textBaseline = "middle";
  context.font = `${glyphPx}px "${family}"`;
  for (const { cell: at, glyph } of cells) {
    const x = (at % perRow) * cell;
    const y = Math.floor(at / perRow) * cell;
    if (glyph === null) {
      context.fillRect(x, y, cell, cell);
    } else {
      context.fillText(glyph, x + cell / 2, y + cell / 2);
    }
  }
  const image = context.getImageData(0, 0, pageSide, pageSide).data;
  const alpha = new Uint8Array(pageSide * pageSide);
  for (let i = 0, j = 3; i < alpha.length; i++, j += 4) alpha[i] = image[j];
  const drawMs = performance.now() - started;
  release(made.canvas);
  return { alpha, drawMs };
}

/** A page's texture: one channel, with mipmaps made by the web view, filtered between levels. */
export function pageSource(PIXI, alpha, side, label) {
  return new PIXI.BufferImageSource({
    resource: alpha,
    width: side,
    height: side,
    format: "r8unorm",
    alphaMode: "no-premultiply-alpha",
    scaleMode: "linear",
    mipmapFilter: "linear",
    autoGenerateMipmaps: true,
    label,
  });
}

/**
 * Draws a rectangle of a texture's level `level` (in texels of that level) through a small
 * program of WebGL 2, as `vec4(textureLod(atlas, uv, level).r)`, into a framebuffer of its own,
 * and reads it back. Returns the red channel, one byte a texel, rows from the top of the
 * texture's data. The texture is a PixiJS source, sent if it was not yet.
 */
export function readLevel(renderer, source, level, x, y, width, height) {
  const gl = renderer.gl;
  renderer.texture.bind(source, 0);
  const texture = renderer.texture.getGlSource(source).texture;
  const side = source.pixelWidth >> level;
  const sideY = source.pixelHeight >> level;
  const vertex = `#version 300 es
in vec2 corner;
uniform vec4 rect;
out vec2 uv;
void main() {
  uv = mix(rect.xy, rect.zw, corner);
  gl_Position = vec4(corner * 2.0 - 1.0, 0.0, 1.0);
}`;
  const fragment = `#version 300 es
precision highp float;
precision highp sampler2D;
in vec2 uv;
uniform sampler2D atlas;
uniform float level;
out vec4 colour;
void main() { colour = vec4(textureLod(atlas, uv, level).r); }`;
  const shader = (type, text) => {
    const s = gl.createShader(type);
    gl.shaderSource(s, text);
    gl.compileShader(s);
    return s;
  };
  const program = gl.createProgram();
  const vs = shader(gl.VERTEX_SHADER, vertex);
  const fs = shader(gl.FRAGMENT_SHADER, fragment);
  gl.attachShader(program, vs);
  gl.attachShader(program, fs);
  gl.linkProgram(program);
  const out = new Uint8Array(width * height);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    renderer.resetState();
    return null;
  }
  const target = gl.createTexture();
  gl.activeTexture(gl.TEXTURE1);
  gl.bindTexture(gl.TEXTURE_2D, target);
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, width, height, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
  const framebuffer = gl.createFramebuffer();
  gl.bindFramebuffer(gl.FRAMEBUFFER, framebuffer);
  gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, target, 0);
  gl.useProgram(program);
  gl.bindVertexArray(null);
  const buffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW);
  const corner = gl.getAttribLocation(program, "corner");
  gl.enableVertexAttribArray(corner);
  gl.vertexAttribPointer(corner, 2, gl.FLOAT, false, 0, 0);
  // Each pixel of the framebuffer samples the centre of one texel of the level.
  gl.uniform4f(gl.getUniformLocation(program, "rect"), x / side, y / sideY, (x + width) / side, (y + height) / sideY);
  gl.uniform1f(gl.getUniformLocation(program, "level"), level);
  gl.activeTexture(gl.TEXTURE0);
  gl.bindTexture(gl.TEXTURE_2D, texture);
  gl.uniform1i(gl.getUniformLocation(program, "atlas"), 0);
  gl.disable(gl.BLEND);
  gl.disable(gl.SCISSOR_TEST);
  gl.viewport(0, 0, width, height);
  gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  const pixels = new Uint8Array(width * height * 4);
  gl.readPixels(0, 0, width, height, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
  for (let i = 0; i < out.length; i++) out[i] = pixels[i * 4];
  gl.disableVertexAttribArray(corner);
  gl.deleteBuffer(buffer);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.deleteFramebuffer(framebuffer);
  gl.deleteTexture(target);
  gl.deleteProgram(program);
  gl.deleteShader(vs);
  gl.deleteShader(fs);
  // PixiJS keeps its own record of what is bound, which the reading has changed.
  renderer.resetState();
  return out;
}

/**
 * The largest difference between a rectangle of level 0 read back and the canvas's alpha, and
 * the mean differences of the same rectangle's levels 1 and 2 from the means of the alpha over
 * squares of 2 and 4: `{ exact, mean1, mean2 }`. The rectangle is in device px of level 0.
 */
export function compareLevels(renderer, source, alpha, side, x, y, width, height) {
  const result = { exact: 255, mean1: 255, mean2: 255 };
  const zero = readLevel(renderer, source, 0, x, y, width, height);
  if (zero) {
    let most = 0;
    for (let r = 0; r < height; r++) {
      for (let c = 0; c < width; c++) {
        most = Math.max(most, Math.abs(zero[r * width + c] - alpha[(y + r) * side + x + c]));
      }
    }
    result.exact = most;
  }
  for (const level of [1, 2]) {
    const n = 1 << level;
    const lx = Math.floor(x / n);
    const ly = Math.floor(y / n);
    const lw = Math.max(1, Math.floor((x + width) / n) - lx);
    const lh = Math.max(1, Math.floor((y + height) / n) - ly);
    const read = readLevel(renderer, source, level, lx, ly, lw, lh);
    if (!read) continue;
    let sum = 0;
    for (let r = 0; r < lh; r++) {
      for (let c = 0; c < lw; c++) {
        let mean = 0;
        for (let dy = 0; dy < n; dy++) {
          const row = ((ly + r) * n + dy) * side + (lx + c) * n;
          for (let dx = 0; dx < n; dx++) mean += alpha[row + dx];
        }
        sum += Math.abs(read[r * lw + c] - mean / (n * n));
      }
    }
    result[`mean${level}`] = sum / (lw * lh);
  }
  return result;
}

/**
 * The atlas the drawing uses: every character of the three sheets (`characters`, each an ID
 * `char:X`, in that order), and the solid cell. The solid cell stands in the first page's upper
 * left corner, and the three cells beside it and below it are left empty, so that no mipmap
 * level mixes its full coverage into a glyph's cell; the glyphs fill the other cells in order.
 * Each page is drawn, kept as its alpha so that a lost context can send it again, and given to
 * PixiJS, which sends it with its mipmaps when it is first bound; `upload` binds every page at
 * once and waits for the graphics chip.
 */
export class Atlas {
  constructor(PIXI, renderer, characters, family, ratio, maxTexture) {
    this.PIXI = PIXI;
    this.renderer = renderer;
    this.family = family;
    this.ratio = ratio;
    this.sizes = atlasSizes(ratio, maxTexture);
    const { perRow, perPage } = this.sizes;
    const empty = new Set([1, perRow, perRow + 1]);
    // Where each glyph stands, in order: the solid cell first, then each character.
    this.at = [];
    for (let k = 0; this.at.length < characters.length + 1; k++) {
      if (!empty.has(k)) this.at.push({ page: Math.floor(k / perPage), cell: k % perPage });
    }
    this.solidAt = this.at[0];
    this.cellOf = new Map();
    characters.forEach((id, k) => this.cellOf.set(id, k + 1));
    /** The glyphs drawn, the solid cell included. */
    this.count = characters.length + 1;
    this.pages = this.at[this.at.length - 1].page + 1;
    const cells = Array.from({ length: this.pages }, () => []);
    this.at.forEach(({ page, cell }, k) => {
      const id = k === 0 ? null : characters[k - 1];
      cells[page].push({ cell, glyph: id === null ? null : String.fromCodePoint(id.codePointAt(id.length - 1)) });
    });
    this.cells = cells;
    this.alpha = [];
    this.sources = [];
    const started = performance.now();
    for (let page = 0; page < this.pages; page++) this.alpha.push(drawPage(cells[page], this.sizes, family).alpha);
    this.drawMs = performance.now() - started;
    this.makeSources();
  }

  makeSources() {
    this.sources = this.alpha.map((alpha, page) => pageSource(this.PIXI, alpha, this.sizes.pageSide, `atlas-${page}`));
  }

  /** Where a character's glyph stands: `{ page, cell }`, or null where it has none. */
  where(id) {
    const k = this.cellOf.get(id);
    return k === undefined ? null : this.at[k];
  }

  /**
   * Sends every page with its mipmaps, and waits for the graphics chip. Returns the time and
   * whether WebGL's `getError` gave none after each page.
   */
  upload() {
    const gl = this.renderer.gl;
    while (gl.getError() !== gl.NO_ERROR) {
      // what came before is not the upload's
    }
    const started = performance.now();
    let ok = 1;
    for (const source of this.sources) {
      this.renderer.texture.bind(source, 0);
      if (gl.getError() !== gl.NO_ERROR) ok = 0;
    }
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));
    this.renderer.resetState();
    return { ms: performance.now() - started, ok };
  }

  /** The bytes sent for every page with its mipmaps, from the format and the sizes. */
  get bytes() {
    return this.pages * chainBytes(this.sizes.pageSide);
  }

  /**
   * The glyphs read back: one from each quarter of each page, the first glyph whose cell lies
   * wholly in it. Returns `{ read, exactMost, mipDiff }`.
   */
  check() {
    const { pageSide, cell, perRow } = this.sizes;
    const half = pageSide / 2;
    let read = 0;
    let exactMost = 0;
    let mipDiff = 0;
    for (let page = 0; page < this.pages; page++) {
      for (const [qx, qy] of [
        [0, 0],
        [1, 0],
        [0, 1],
        [1, 1],
      ]) {
        let found = -1;
        for (const { cell: k, glyph } of this.cells[page]) {
          if (glyph === null) continue;
          const x = (k % perRow) * cell;
          const y = Math.floor(k / perRow) * cell;
          if (x >= qx * half && x + cell <= (qx + 1) * half && y >= qy * half && y + cell <= (qy + 1) * half) {
            found = k;
            break;
          }
        }
        if (found < 0) continue;
        const x = (found % perRow) * cell;
        const y = Math.floor(found / perRow) * cell;
        const result = compareLevels(this.renderer, this.sources[page], this.alpha[page], pageSide, x, y, cell, cell);
        read += 1;
        exactMost = Math.max(exactMost, result.exact);
        mipDiff = Math.max(mipDiff, result.mean1, result.mean2);
      }
    }
    return { read, exactMost, mipDiff };
  }

  /** Makes the sources again from the kept pages, for a renewed context. */
  renew(renderer) {
    this.renderer = renderer;
    this.makeSources();
  }

  destroy() {
    for (const source of this.sources) source.destroy();
    this.sources = [];
  }
}
