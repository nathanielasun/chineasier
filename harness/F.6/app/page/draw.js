// What every part of the drawing shares: the colours of file 07 section 4.20 and file 08
// section 4.6, the scale of confidence in OKLCH, the strengths of file 08 section 4.7, the
// PixiJS application on WebGL 2, and the reading back of pixels.

// File 07 section 4.20, and Blank of file 08 section 4.6.
export const PAPER = 0xf3f4f2;
export const INK = 0x000000;
export const GUIDE = 0xc8cbc7;
export const BLANK = 0xffffff;
const SCALE = [0x8c2a1e, 0x9e4602, 0xa76604, 0xaf8306, 0xafa22b, 0xa9bf68, 0xa9d99c];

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

/** A colour's three channels, from 0 to 255. */
export const channels = (colour) => [(colour >> 16) & 255, (colour >> 8) & 255, colour & 255];

/**
 * A strength of file 08 section 4.7: 0 at `from`, 1 at `to`, and between them the smooth step
 * t²(3 − 2t), which is GLSL's `smoothstep`. A range that falls is given with `from` over `to`.
 */
export function strength(from, to, value) {
  const t = Math.min(Math.max((value - from) / (to - from), 0), 1);
  return t * t * (3 - 2 * t);
}

/** `clamp(v, a, b)` of file 08 section 4.6. */
export const clamp = (v, a, b) => Math.min(Math.max(v, a), b);

/**
 * Makes PixiJS's application on `canvas`, on WebGL 2, at the stage's size in px: no
 * antialiasing of its own, since the shaders smooth their edges over one device px; drawn
 * only when the page asks; and no collection of unused buffers and textures, which would send
 * them again in a later frame.
 */
export async function makeApplication(PIXI, canvas, width, height) {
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
  return app;
}

/**
 * The pixels of the frame just drawn in a square of `side` px centred on a point of the
 * stage, in px, as RGBA bytes, rows from the bottom: call it straight after the frame is
 * drawn, before the page is composed.
 */
export function readSquare(renderer, x, y, side) {
  const gl = renderer.gl;
  const resolution = renderer.resolution;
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
  renderer.resetState();
  return out;
}

/** The colour of the frame just drawn at a point of the stage, in px. */
export function readPixel(renderer, x, y) {
  return readSquare(renderer, x, y, 1 / renderer.resolution).subarray(0, 4);
}

/** The largest difference of one channel between a pixel and a colour. */
export function channelDiff(pixel, colour) {
  const [r, g, b] = channels(colour);
  return Math.max(Math.abs(pixel[0] - r), Math.abs(pixel[1] - g), Math.abs(pixel[2] - b));
}

/** Whether a pixel has a colour, within three of each channel. */
export function sameColour(pixel, colour) {
  return channelDiff(pixel, colour) <= 3;
}
