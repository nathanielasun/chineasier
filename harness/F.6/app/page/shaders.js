// The shaders of the scene's batches (file 08 section 4.15), each a vertex shader's `main` and
// a fragment shader, with what each instance holds. Positions are in units of the sheet (4.1),
// widths in px (4.6), and every edge is smoothed over one device px. Every colour leaves the
// fragment shader multiplied by its alpha, as PixiJS's normal blending takes it.

import { FRAGMENT_HEAD } from "./batch.js";

/** Azurite of file 07 section 4.20, `#1E5AA8`, the program's hand, as GLSL's colour. */
const AZURITE = "vec3(30.0, 90.0, 168.0) / 255.0";

/** A rounded box's signed distance, in px: negative inside. */
const ROUND_BOX = `
float roundBox(vec2 p, vec2 half_, float r) {
  vec2 q = abs(p) - half_ + r;
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}`;

/**
 * Plates (4.1, 4.6), and the edges inside them. One texel an instance:
 * (i, j, w × 4 + kind, colour), where the block begins at step i of row j and is w steps wide,
 * the colour is 0xRRGGBB, and kind is 0 for a plate filled with the colour, 1 for a Blank plate
 * with a band of the colour `clamp(0.16 p, 1.5, 4.5)` px wide (a value inferred), and 2 for a
 * Blank plate with an edge of Ink `clamp(0.08 p, 1, 2)` px wide (the frontier). The plate stands
 * 0.3 units inside its block, with corners of radius 0.2 units. The plate of the block `uPicked`, round
 * 5d's blue plate, is filled with Azurite whatever its kind, with no band and no edge.
 */
export const PLATE_VERTEX = `
out vec2 vLocal;
flat out vec2 vHalf;
flat out float vRadius;
flat out vec3 vFill;
flat out vec4 vEdge;
flat out float vAlpha;
void main() {
  fetch();
  float w = floor(I0.z / 4.0);
  float kind = I0.z - w * 4.0;
  vec2 lo = vec2(I0.x + 0.3, 2.0 * I0.y + 0.3);
  vec2 hi = vec2(I0.x + w - 0.3, 2.0 * I0.y + 1.7);
  vec2 a = toStage(lo);
  vec2 b = toStage(hi);
  float room = 1.0 / uRatio;
  if (offStage(a - room, b + room)) { gl_Position = OUTSIDE; return; }
  vec2 s = mix(a - room, b + room, aCorner);
  gl_Position = toClip(s);
  vLocal = s - (a + b) * 0.5;
  vHalf = (b - a) * 0.5;
  vRadius = 0.2 * uP;
  vec3 colour = rgb(I0.w);
  vAlpha = 1.0;
  if (kind < 0.5) {
    vFill = colour;
    vEdge = vec4(0.0);
  } else if (kind < 1.5) {
    vFill = vec3(1.0);
    vEdge = vec4(colour, clamp(0.16 * uP, 1.5, 4.5));
  } else {
    vFill = vec3(1.0);
    vEdge = vec4(0.0, 0.0, 0.0, clamp(0.08 * uP, 1.0, 2.0));
  }
  if (uPicked.w > 0.5 && I0.xy == uPicked.xy) {
    vFill = ${AZURITE};
    vEdge = vec4(0.0);
  }
}`;

/**
 * A rounded box with an edge drawn inside it: the plates, and each character's own square.
 */
export const BOX_FRAGMENT = `${FRAGMENT_HEAD}
in vec2 vLocal;
flat in vec2 vHalf;
flat in float vRadius;
flat in vec3 vFill;
flat in vec4 vEdge;
flat in float vAlpha;
${ROUND_BOX}
void main() {
  float d = roundBox(vLocal, vHalf, vRadius);
  float cover = clamp(0.5 - d * uRatio, 0.0, 1.0) * vAlpha;
  if (cover <= 0.0) discard;
  float band = vEdge.w > 0.0 ? clamp(0.5 + (d + vEdge.w) * uRatio, 0.0, 1.0) : 0.0;
  finalColor = vec4(mix(vFill, vEdge.rgb, band) * cover, cover);
}`;

/**
 * Each character's own square (4.6), behind a character of a word of two characters or more
 * whose own node is met. One texel an instance: (x, y, colour, kind), the slot's centre in
 * units, and kind 0 for a square filled with the colour, 1 for a Blank square with a band of the
 * colour (a value inferred). The square is 0.96 units on a side, with corners of radius 0.14
 * units, at the strength by `squares_px`. None is drawn on the blue plate.
 */
export const SQUARE_VERTEX = `
out vec2 vLocal;
flat out vec2 vHalf;
flat out float vRadius;
flat out vec3 vFill;
flat out vec4 vEdge;
flat out float vAlpha;
void main() {
  fetch();
  vAlpha = squaresStrength();
  vec2 c = toStage(I0.xy);
  float half_ = 0.48 * uP;
  float room = 1.0 / uRatio;
  vec2 a = c - half_ - room;
  vec2 b = c + half_ + room;
  if (vAlpha <= 0.0 || offStage(a, b) || inPicked(I0.xy)) { gl_Position = OUTSIDE; return; }
  vec2 s = mix(a, b, aCorner);
  gl_Position = toClip(s);
  vLocal = s - c;
  vHalf = vec2(half_);
  vRadius = 0.14 * uP;
  vec3 colour = rgb(I0.z);
  if (I0.w < 0.5) {
    vFill = colour;
    vEdge = vec4(0.0);
  } else {
    vFill = vec3(1.0);
    vEdge = vec4(colour, clamp(0.16 * uP, 1.5, 4.5));
  }
}`;

/**
 * The characters (4.6, 4.15), one batch for each page of the atlas. One texel an instance:
 * (x, y, cell, inks), the slot's centre in units, the glyph's cell on the page, and its two
 * inks as the code of the ink on its plate and four times the code of the ink on its own
 * square (0 Ink, 1 Blank, 2 Ink at `unmet_ink`). The ink moves from the one to the other as
 * the squares come, and the glyph is drawn at the strength by `read_px`; on the blue plate it is
 * Blank whatever its inks, by `inked`. The quad is the
 * glyph's cell, scaled with the height of a character; the one instance `uSolid` is drawn with
 * the atlas's solid cell instead (statement 11), and none where it is -1.
 * `uAtlas` is (cells to a row, the cell's side in texels, the page's side in texels, the solid
 * cell's index on the page), and `uCellUnits` the cell's side over the glyph's size, so that
 * the cell is `uCellUnits` times the character's height on the screen.
 */
export const CHAR_VERTEX = `
uniform vec4 uAtlas;
uniform float uCellUnits;
uniform int uSolid;
out vec2 vUv;
flat out vec4 vInk;
void main() {
  fetch();
  float sr = readStrength();
  vec2 c = toStage(I0.xy);
  float half_ = 0.5 * uCellUnits * uHeight * uP;
  vec2 a = c - half_;
  vec2 b = c + half_;
  if (sr <= 0.0 || offStage(a, b)) { gl_Position = OUTSIDE; return; }
  gl_Position = toClip(mix(a, b, aCorner));
  float cell = item == uSolid ? uAtlas.w : I0.z;
  float row = floor(cell / uAtlas.x);
  float col = cell - row * uAtlas.x;
  vUv = (vec2(col, row) + aCorner) * uAtlas.y / uAtlas.z;
  int codes = int(I0.w + 0.5);
  vec4 k = mix(ink(codes & 3), ink(codes >> 2), squaresStrength());
  vInk = inked(k, I0.xy, sr);
}`;

export const CHAR_FRAGMENT = `${FRAGMENT_HEAD}
uniform highp sampler2D uPage;
in vec2 vUv;
flat in vec4 vInk;
void main() {
  float a = texture(uPage, vUv).r * vInk.a;
  if (a <= 0.0) discard;
  finalColor = vec4(vInk.rgb * a, a);
}`;

/**
 * Stitches (4.18): a line of Ink from the centre of one slot to the centre of the other,
 * `clamp(0.09 p, 1, 2.5)` px wide with square ends, under the plates, at 0.6 of full strength
 * where both its words are met and 0.3 otherwise, times the strength by `read_px`. Two texels
 * an instance: (ax, ay, bx, by), the two slots' centres in units, and (share, 0, 0, 0).
 */
export const STITCH_VERTEX = `
out vec2 vLocal;
flat out vec2 vHalf;
flat out float vAlpha;
void main() {
  fetch();
  vAlpha = I1.x * readStrength();
  vec2 a = toStage(I0.xy);
  vec2 b = toStage(I0.zw);
  float half_ = 0.5 * clamp(0.09 * uP, 1.0, 2.5);
  float room = 1.0 / uRatio;
  vec2 d = b - a;
  float len = length(d);
  vec2 u = len > 0.0 ? d / len : vec2(1.0, 0.0);
  vec2 n = vec2(-u.y, u.x);
  float out_ = half_ + room;
  if (vAlpha <= 0.0 || offStage(min(a, b) - out_, max(a, b) + out_)) { gl_Position = OUTSIDE; return; }
  float t = mix(-out_, len + out_, aCorner.x);
  float s = mix(-out_, out_, aCorner.y);
  gl_Position = toClip(a + u * t + n * s);
  vLocal = vec2(t - 0.5 * len, s);
  vHalf = vec2(0.5 * len + half_, half_);
}`;

export const STITCH_FRAGMENT = `${FRAGMENT_HEAD}
in vec2 vLocal;
flat in vec2 vHalf;
flat in float vAlpha;
void main() {
  vec2 q = abs(vLocal) - vHalf;
  float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
  float a = clamp(0.5 - d * uRatio, 0.0, 1.0) * vAlpha;
  if (a <= 0.0) discard;
  finalColor = vec4(0.0, 0.0, 0.0, a);
}`;

/**
 * A pattern's signs (4.6): its two corner marks and the three dots of each gap, in the ink of
 * its characters, at the strength by `read_px`, and in Blank on the blue plate as they are (`inked`).
 * One texel an instance: (x, y, kind, ink), with
 * kind 0 for the mark by the plate's upper left corner, (x, y) the point where its two lines
 * meet, 0.13 units inside the plate's corner; 1 for the mark by its lower right corner; and 2
 * for a gap, (x, y) its slot's centre. A mark's lines are 0.3 units long and `clamp(0.05 p, 1,
 * 2)` px wide, with square ends and a mitred join; a gap's dots are 0.26 units apart, each with
 * a radius of `clamp(0.045 p, 0.75, 2.5)` px.
 */
export const SIGN_VERTEX = `
out vec2 vLocal;
flat out float vKind;
flat out vec3 vSize;
flat out vec4 vInk;
void main() {
  fetch();
  float sr = readStrength();
  vec2 c = toStage(I0.xy);
  float room = 1.0 / uRatio;
  vKind = I0.z;
  vec2 lo;
  vec2 hi;
  if (I0.z < 1.5) {
    float half_ = 0.5 * clamp(0.05 * uP, 1.0, 2.0);
    float len = 0.3 * uP;
    vSize = vec3(half_, len, 0.0);
    // In the mark's own frame, both lines go toward +x and +y from where they meet.
    lo = vec2(-half_ - room);
    hi = vec2(len + half_ + room);
  } else {
    float radius = clamp(0.045 * uP, 0.75, 2.5);
    float apart = 0.26 * uP;
    vSize = vec3(radius, apart, 0.0);
    lo = vec2(-apart - radius - room, -radius - room);
    hi = vec2(apart + radius + room, radius + room);
  }
  float turn = I0.z > 0.5 && I0.z < 1.5 ? -1.0 : 1.0;
  vec2 a = c + min(lo * turn, hi * turn);
  vec2 b = c + max(lo * turn, hi * turn);
  if (sr <= 0.0 || offStage(a, b)) { gl_Position = OUTSIDE; return; }
  vLocal = mix(lo, hi, aCorner);
  gl_Position = toClip(c + vLocal * turn);
  vInk = inked(ink(int(I0.w + 0.5)), I0.xy, sr);
}`;

export const SIGN_FRAGMENT = `${FRAGMENT_HEAD}
in vec2 vLocal;
flat in float vKind;
flat in vec3 vSize;
flat in vec4 vInk;
float box(vec2 p, vec2 lo, vec2 hi) {
  vec2 c = (lo + hi) * 0.5;
  vec2 q = abs(p - c) - (hi - lo) * 0.5;
  return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
}
void main() {
  float d;
  if (vKind < 1.5) {
    float h = vSize.x;
    float len = vSize.y;
    d = min(box(vLocal, vec2(-h), vec2(len + h, h)), box(vLocal, vec2(-h), vec2(h, len + h)));
  } else {
    float r = vSize.x;
    float apart = vSize.y;
    d = min(min(length(vLocal - vec2(-apart, 0.0)), length(vLocal)), length(vLocal - vec2(apart, 0.0))) - r;
  }
  float a = clamp(0.5 - d * uRatio, 0.0, 1.0) * vInk.a;
  if (a <= 0.0) discard;
  finalColor = vec4(vInk.rgb * a, a);
}`;

/**
 * The middle of the sheet (4.1, 4.15 item 2): a dot of Guide with a radius of 0.16 units, or of
 * 1.5 px where that is more. One instance, of one texel, which it does not read.
 */
export const DOT_VERTEX = `
out vec2 vLocal;
flat out float vRadius;
void main() {
  fetch();
  vec2 c = toStage(vec2(0.0));
  vRadius = max(0.16 * uP, 1.5);
  float out_ = vRadius + 1.0 / uRatio;
  vLocal = mix(vec2(-out_), vec2(out_), aCorner);
  gl_Position = toClip(c + vLocal);
}`;

export const DOT_FRAGMENT = `${FRAGMENT_HEAD}
in vec2 vLocal;
flat in float vRadius;
void main() {
  float a = clamp(0.5 - (length(vLocal) - vRadius) * uRatio, 0.0, 1.0);
  if (a <= 0.0) discard;
  finalColor = vec4(vec3(0xC8, 0xCB, 0xC7) / 255.0 * a, a);
}`;

/**
 * A line round one tile's plate, drawn from uniforms alone, so that moving it writes no buffer
 * (round 5b): the line round the selected tile (4.15 item 12), whose inner edge is 0.07 units
 * outside the plate and which is `clamp(0.11 p, 3, 6)` px wide, and the ring of a route's tile (item
 * 11), which the named tile is shown by, 0.11 units outside the plate and `clamp(0.045 p, 1.5, 3)` px
 * wide (file 08 section 4.6); and round 5c's heavier ring, at the same distance and 3 px wide at every
 * size (`clamp(0 p, 3, 3)`). `uBox` is the tile's block (i, j, w) and 1 where the line is drawn; `uLine`
 * the distance of the line's inner edge outside the plate, in units, and the width's `clamp(k p, least,
 * most)` as (k, least, most). The plate stands 0.3 units inside its block with corners of radius 0.2
 * units, and the line follows it at its distance, so that its corners are rounded by that much more.
 * The one instance reads no data of its own.
 *
 * Round 5d's light blue ring, the mark R (the plan of round 5d, section 4), is drawn by the same
 * shaders inside the plate: its `uLine` is `[−(e + w)/p, 0, w, w]` (`Scene.aimPickRing`), so that the
 * line lies from e + w to e px within the plate's edge, and the quad, which reaches `off + width +
 * 1/uRatio` outside the plate, reaches 1/uRatio where e is 0 and covers the ring wherever e is more.
 * `uInk` is the line's colour: Azurite for the three lines of rounds 5b and 5c, Azurite light for R.
 */
export const MARKER_VERTEX = `
uniform vec4 uBox;
uniform vec4 uLine;
out vec2 vLocal;
flat out vec2 vHalf;
flat out float vRadius;
flat out vec2 vBand;
void main() {
  fetch();
  float width = clamp(uLine.y * uP, uLine.z, uLine.w);
  float off = uLine.x * uP;
  vec2 lo = toStage(vec2(uBox.x + 0.3, 2.0 * uBox.y + 0.3));
  vec2 hi = toStage(vec2(uBox.x + uBox.z - 0.3, 2.0 * uBox.y + 1.7));
  float out_ = off + width + 1.0 / uRatio;
  if (uBox.w < 0.5 || offStage(lo - out_, hi + out_)) { gl_Position = OUTSIDE; return; }
  vec2 s = mix(lo - out_, hi + out_, aCorner);
  gl_Position = toClip(s);
  vLocal = s - (lo + hi) * 0.5;
  vHalf = (hi - lo) * 0.5;
  vRadius = 0.2 * uP;
  vBand = vec2(off, width);
}`;

export const MARKER_FRAGMENT = `${FRAGMENT_HEAD}
uniform vec3 uInk;
in vec2 vLocal;
flat in vec2 vHalf;
flat in float vRadius;
flat in vec2 vBand;
${ROUND_BOX}
void main() {
  // The distance from the plate's edge, in px, outside it; the line lies from vBand.x to vBand.x
  // plus its width.
  float d = roundBox(vLocal, vHalf, vRadius);
  float ring = abs(d - vBand.x - 0.5 * vBand.y) - 0.5 * vBand.y;
  float a = clamp(0.5 - ring * uRatio, 0.0, 1.0);
  if (a <= 0.0) discard;
  finalColor = vec4(uInk * a, a);
}`;

/**
 * A selected word's families (4.18), all in Azurite: its threads, its bars and its knots, in one
 * batch of lines with round ends, built when the selection has rested and written to the graphics
 * chip once. Two texels an instance: (ax, ay, bx, by), the line's two ends in units, and
 * (share, kind, 0, 0). Kind 0 is a thread, from the centre of one slot to the centre of the other,
 * `clamp(0.1 p, 1.5, 2.5)` px wide, at `share` of full strength (0.9 where both its words are met,
 * 0.5 otherwise); kind 1 a bar under a shared character, `clamp(0.07 p, 1.5, 3)` px wide; kind 2 a
 * knot, a dot of radius `clamp(0.09 p, 1.75, 3)` px at one point. `uFam` is the families' strength,
 * which the fade gives each frame; then 1 where the lines are drawn over the plates (4.15 item 7),
 * where they are drawn at the strength by which the characters are absent as well, one less theirs;
 * then the lowest and the highest kind that the draw is of, so that a scene drawn whole (where a
 * run from an offset cannot be drawn) still draws threads, bars and knots each in its place.
 */
export const FAMILY_VERTEX = `
uniform vec4 uFam;
out vec2 vLocal;
flat out vec2 vHalf;
flat out float vAlpha;
void main() {
  fetch();
  float kind = I1.y;
  float half_ = kind < 0.5 ? 0.5 * clamp(0.1 * uP, 1.5, 2.5) : kind < 1.5 ? 0.5 * clamp(0.07 * uP, 1.5, 3.0) : clamp(0.09 * uP, 1.75, 3.0);
  vAlpha = kind < uFam.z - 0.5 || kind > uFam.w + 0.5 ? 0.0 : I1.x * uFam.x * (uFam.y > 0.5 ? 1.0 - readStrength() : 1.0);
  vec2 a = toStage(I0.xy);
  vec2 b = toStage(I0.zw);
  float out_ = half_ + 1.0 / uRatio;
  if (vAlpha <= 0.0 || offStage(min(a, b) - out_, max(a, b) + out_)) { gl_Position = OUTSIDE; return; }
  vec2 d = b - a;
  float len = length(d);
  vec2 u = len > 0.0 ? d / len : vec2(1.0, 0.0);
  vec2 n = vec2(-u.y, u.x);
  float t = mix(-out_, len + out_, aCorner.x);
  float s = mix(-out_, out_, aCorner.y);
  gl_Position = toClip(a + u * t + n * s);
  vLocal = vec2(t - 0.5 * len, s);
  vHalf = vec2(0.5 * len, half_);
}`;

export const FAMILY_FRAGMENT = `${FRAGMENT_HEAD}
in vec2 vLocal;
flat in vec2 vHalf;
flat in float vAlpha;
void main() {
  // A line with round ends: the distance from the segment, less the half width.
  float d = length(vec2(max(abs(vLocal.x) - vHalf.x, 0.0), vLocal.y)) - vHalf.y;
  float a = clamp(0.5 - d * uRatio, 0.0, 1.0) * vAlpha;
  if (a <= 0.0) discard;
  finalColor = vec4(${AZURITE} * a, a);
}`;

/** The most marks a sheet may have: the size of the array of their strengths. */
export const MARKS_MAX = 64;

/**
 * The regions' marks (4.7, 4.15 item 14): a picture on a disc of Paper, of one size on the
 * screen at every distance, drawn whole from the texture of pictures, at its strength as drawn,
 * which the script works out (`uMarks`). One texel an instance: (x, y, cell, mark), the centre
 * of the mark's tile in units, the cell of its picture and disc, and its place in `uMarks`.
 * `uPictures` is (cells to a row, the cell's side in texels, the texture's side in texels, the
 * cell's side in px).
 */
export const MARK_VERTEX = `
uniform float uMarks[${MARKS_MAX}];
uniform vec4 uPictures;
out vec2 vUv;
flat out float vAlpha;
void main() {
  fetch();
  vAlpha = uMarks[int(I0.w + 0.5)];
  vec2 c = toStage(I0.xy);
  float half_ = 0.5 * uPictures.w;
  vec2 a = c - half_;
  vec2 b = c + half_;
  if (vAlpha <= 0.0 || offStage(a, b)) { gl_Position = OUTSIDE; return; }
  gl_Position = toClip(mix(a, b, aCorner));
  float row = floor(I0.z / uPictures.x);
  float col = I0.z - row * uPictures.x;
  vUv = (vec2(col, row) + aCorner) * uPictures.y / uPictures.z;
}`;

export const MARK_FRAGMENT = `${FRAGMENT_HEAD}
uniform highp sampler2D uPictureTexture;
in vec2 vUv;
flat in float vAlpha;
void main() {
  vec4 c = texture(uPictureTexture, vUv) * vAlpha;
  if (c.a <= 0.0) discard;
  finalColor = c;
}`;
