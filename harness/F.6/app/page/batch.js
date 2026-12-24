// The batches of file 08 section 4.15, with PixiJS 8.23 on WebGL 2 (the plan of round five,
// section 5). A batch is an instanced geometry of one quad, drawn with a shader of our own
// (GLSL ES 3.00), many things of one kind in one call. A batch is drawn inside a PixiJS
// `RenderContainer`, whose render function makes the draws itself within PixiJS's frame.
//
// What the installed PixiJS does, read in its own source:
// - `GlGeometrySystem.initGeometryVao` makes one vertex array for a geometry and a program, and
//   sets each attribute's offset once, in `activateVao`; an attribute with `instance: true`
//   gets `vertexAttribDivisor(location, 1)`. `GlGeometrySystem.draw(topology, size, start,
//   instanceCount)` takes `start` as the first vertex, not the first instance, and draws with
//   `drawArraysInstanced` unless `instanceCount` is 1. So a batch cannot draw a run of
//   instances from an offset through PixiJS's own draw.
// - `GlShaderSystem.bind` syncs each resource of a shader: a `UniformGroup` through
//   `gl.uniform*`, a `TextureSource` bound to the next unit, by the sampler of the same name.
// - `GlProgram`'s preprocessing puts `precision lowp sampler2D` before a shader that declares
//   no precision of its own for `sampler2D`, so every shader here declares it `highp`.
// - `GlBufferSystem` and `GlTextureSystem` send a buffer or a texture when it is first bound,
//   and again only when it changes. `gcActive: false` keeps PixiJS from letting them go.
//
// Two means draw a run of instances from an offset (the plan's section 5), and the trial of
// step 1 tries them in this order:
// - `texture`: the instances are read in the vertex shader from a texture of four floats a
//   texel, at `gl_InstanceID` plus a uniform that holds the run's first instance, with the
//   run's length as the count of instances; one vertex array serves every run.
// - `attrib`: the instances are attributes with a divisor of 1, and each draw sets their
//   offsets with `vertexAttribPointer` to the run's first instance.
// Where neither works, each batch is drawn whole (`cull`), and its vertex shader puts an
// instance that lies off the stage outside clip space; every shader here does that in any
// case.

/** The width of an instance texture, in texels: a power of two, `1 << DATA_SHIFT`. */
const DATA_SHIFT = 12;
const DATA_WIDTH = 1 << DATA_SHIFT;
/** A quad's four corners, as a strip. */
const QUAD = new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]);
/** The side of a square into which the instances are sorted, in units (file 08 section 4.15). */
export const SQUARE = 16;

/**
 * The uniforms every batch reads, set once a frame: the camera, the stage, the values of file 08
 * sections 4.7 and 4.16 from which every strength and width is worked out, and round 5d's `uPicked`, the
 * block on which the blue plate is drawn: (i, j, w, 1), or all zero where none is. The scenes of every
 * sheet read this one group, so each scene sets `uPicked` anew as it prepares a frame (`Scene.aimPick`).
 */
export function frameUniforms(PIXI) {
  return new PIXI.UniformGroup({
    uCentre: { value: new Float32Array(2), type: "vec2<f32>" },
    uP: { value: 1, type: "f32" },
    uStage: { value: new Float32Array([1, 1]), type: "vec2<f32>" },
    uRatio: { value: 2, type: "f32" },
    uRead: { value: new Float32Array([6, 8]), type: "vec2<f32>" },
    uSquares: { value: new Float32Array([28, 40]), type: "vec2<f32>" },
    uHeight: { value: 0.92, type: "f32" },
    uUnmet: { value: 0.5, type: "f32" },
    uPicked: { value: new Float32Array(4), type: "vec4<f32>" },
  });
}

/**
 * GLSL every vertex shader shares: the camera's mapping, the strengths and inks, and what the blue plate
 * of round 5d changes of them inside the picked block (harness/F.6/SESSION.md, "The two marks").
 */
const VERTEX_COMMON = `
uniform vec2 uCentre;
uniform float uP;
uniform vec2 uStage;
uniform float uRatio;
uniform vec2 uRead;
uniform vec2 uSquares;
uniform float uHeight;
uniform float uUnmet;
uniform vec4 uPicked;
in vec2 aCorner;
// A point of the sheet, in units, on the stage, in px from its upper left corner.
vec2 toStage(vec2 u) { return uStage * 0.5 + (u - uCentre) * uP; }
vec4 toClip(vec2 s) { return vec4(s.x / uStage.x * 2.0 - 1.0, 1.0 - s.y / uStage.y * 2.0, 0.0, 1.0); }
// Where a quad that lies off the stage is put: one point outside clip space.
const vec4 OUTSIDE = vec4(2.0, 2.0, 2.0, 1.0);
bool offStage(vec2 lo, vec2 hi) { return hi.x < 0.0 || hi.y < 0.0 || lo.x > uStage.x || lo.y > uStage.y; }
// A colour written as one float, 0xRRGGBB.
vec3 rgb(float c) {
  float r = floor(c / 65536.0);
  float g = floor((c - r * 65536.0) / 256.0);
  return vec3(r, g, c - r * 65536.0 - g * 256.0) / 255.0;
}
// An ink by its code: 0 Ink, 1 Blank, 2 Ink at unmet_ink; as colour and alpha, not multiplied.
vec4 ink(int code) {
  if (code == 1) return vec4(1.0, 1.0, 1.0, 1.0);
  if (code == 2) return vec4(0.0, 0.0, 0.0, uUnmet);
  return vec4(0.0, 0.0, 0.0, 1.0);
}
// The strengths of file 08 section 4.7, from p: characters, their corner marks and gap dots, and
// stitches by read_px; each character's own square by squares_px.
float readStrength() { return smoothstep(uRead.x, uRead.y, uP); }
float squaresStrength() { return smoothstep(uSquares.x, uSquares.y, uP); }
// Whether a point of the sheet, in units, lies inside the block that the blue plate is drawn on.
bool inPicked(vec2 u) {
  return uPicked.w > 0.5 && u.x > uPicked.x && u.x < uPicked.x + uPicked.z
      && u.y > 2.0 * uPicked.y && u.y < 2.0 * uPicked.y + 2.0;
}
// An ink on the plate at the point u, at the strength by read_px, sr. On the blue plate it is Blank
// whatever the ink, in full from the middle of read_px up, the smallest size of round 5d's legs, where sr
// is one half.
vec4 inked(vec4 k, vec2 u, float sr) {
  return inPicked(u) ? vec4(1.0, 1.0, 1.0, min(1.0, 2.0 * sr)) : vec4(k.rgb, k.a * sr);
}
`;

/** The head of every fragment shader. */
export const FRAGMENT_HEAD = `#version 300 es
precision highp float;
precision highp int;
precision highp sampler2D;
uniform float uRatio;
out vec4 finalColor;
`;

/**
 * The vertex shader's head for one means: where `I0`, `I1` … come from, and `instance`, the
 * instance's place in the whole batch, which is `gl_InstanceID` plus the run's first in both.
 */
function vertexHead(means, texels) {
  const names = Array.from({ length: texels }, (_, t) => `I${t}`);
  const lines = ["#version 300 es", "precision highp float;", "precision highp int;", "precision highp sampler2D;"];
  lines.push("uniform int uFirst;");
  if (means === "attrib") {
    for (const name of names) lines.push(`in vec4 a${name};`);
  } else {
    lines.push("uniform highp sampler2D uData;");
  }
  lines.push(VERTEX_COMMON);
  lines.push(`vec4 ${names.join(", ")};`);
  lines.push("int item;");
  lines.push("void fetch() {");
  lines.push("  item = gl_InstanceID + uFirst;");
  if (means === "attrib") {
    for (const name of names) lines.push(`  ${name} = a${name};`);
  } else {
    lines.push(`  int k = item * ${texels};`);
    names.forEach((name, t) => {
      lines.push(`  ${name} = texelFetch(uData, ivec2((k + ${t}) & ${DATA_WIDTH - 1}, (k + ${t}) >> ${DATA_SHIFT}), 0);`);
    });
  }
  lines.push("}");
  return lines.join("\n");
}

/**
 * One batch: `count` instances of `texels` vec4 each, in `data` (in the order the batch draws
 * them), drawn with the vertex shader's `main` of `vertex` and the fragment shader `fragment`.
 * `resources` are the shader's other uniforms and textures, by name.
 */
export class Batch {
  constructor(PIXI, { name, means, texels, data, count, vertex, fragment, frame, resources = {} }) {
    this.PIXI = PIXI;
    this.name = name;
    this.means = means;
    this.texels = texels;
    this.count = count;
    this.data = data;
    this.own = new PIXI.UniformGroup({ uFirst: { value: 0, type: "i32" } });
    const attributes = { aCorner: { buffer: QUAD, format: "float32x2", stride: 8, offset: 0 } };
    const all = { frame, own: this.own, ...resources };
    if (means === "attrib") {
      // At least one instance's worth, so that an empty batch still has a buffer to point at.
      const instances = data.length > 0 ? data : new Float32Array(texels * 4);
      this.instances = new PIXI.Buffer({ data: instances, usage: PIXI.BufferUsage.VERTEX | PIXI.BufferUsage.COPY_DST });
      for (let t = 0; t < texels; t++) {
        attributes[`aI${t}`] = { buffer: this.instances, format: "float32x4", stride: texels * 16, offset: t * 16, instance: true };
      }
    } else {
      const rows = Math.max(1, Math.ceil((count * texels) / DATA_WIDTH));
      const padded = new Float32Array(rows * DATA_WIDTH * 4);
      padded.set(data.subarray(0, Math.min(data.length, padded.length)));
      this.source = new PIXI.BufferImageSource({
        resource: padded,
        width: DATA_WIDTH,
        height: rows,
        format: "rgba32float",
        alphaMode: "no-premultiply-alpha",
        scaleMode: "nearest",
        autoGenerateMipmaps: false,
        label: `${name}-instances`,
      });
      all.uData = this.source;
    }
    this.geometry = new PIXI.Geometry({ attributes, topology: "triangle-strip" });
    this.shader = new PIXI.Shader({
      glProgram: PIXI.GlProgram.from({ name: `f6-${name}-${means}`, vertex: `${vertexHead(means, texels)}\n${vertex}`, fragment }),
      resources: all,
    });
  }

  /**
   * Draws `runs`, pairs of a first instance and a count, in a flat list, and returns how many
   * instances the draws included. Called inside a render function, within PixiJS's frame.
   */
  draw(renderer, runs) {
    if (runs.length === 0) return 0;
    renderer.shader.bind(this.shader);
    renderer.geometry.bind(this.geometry, this.shader.glProgram);
    const gl = renderer.gl;
    let drawn = 0;
    for (let r = 0; r < runs.length; r += 2) {
      const first = runs[r];
      const count = runs[r + 1];
      if (count <= 0) continue;
      this.own.uniforms.uFirst = first;
      renderer.shader.updateUniformGroup(this.own);
      if (this.means === "attrib") {
        renderer.buffer.bind(this.instances);
        const stride = this.texels * 16;
        const attributes = this.shader.glProgram._attributeData;
        for (let t = 0; t < this.texels; t++) {
          const at = attributes[`aI${t}`];
          if (at) gl.vertexAttribPointer(at.location, 4, gl.FLOAT, false, stride, (first * this.texels + t) * 16);
        }
      }
      renderer.geometry.draw("triangle-strip", 4, 0, count);
      drawn += count;
    }
    return drawn;
  }

  /** Draws the whole batch. */
  drawWhole(renderer) {
    return this.draw(renderer, [0, this.count]);
  }

  /**
   * The floats from which the instances are read, for a batch whose instances change after it is
   * made (round 5b's families): instance `k` is the `texels × 4` floats from `k × texels × 4`.
   */
  get store() {
    return this.means === "attrib" ? this.instances.data : this.source.resource;
  }

  /**
   * Sends the first `count` instances of `store` to the graphics chip at once, and nothing more of
   * it: `bufferSubData` of that many bytes, or `texSubImage2D` of that many texels. The batch must
   * have been primed, so that the buffer or the texture is already on the chip.
   */
  send(count) {
    if (count <= 0) return;
    if (this.means === "attrib") this.instances.update(count * this.texels * 16);
    else this.source.update(0, count * this.texels);
  }

  /** Sends the batch's buffers and textures to the graphics chip, as its first draw would. */
  prime(renderer) {
    renderer.shader.bind(this.shader);
    renderer.geometry.bind(this.geometry, this.shader.glProgram);
  }

  destroy() {
    this.geometry.destroy(true);
    this.shader.destroy();
    this.source?.destroy();
  }
}

/**
 * Sorts `count` instances into squares of SQUARE units by a point of each (`xs`, `ys`, in
 * units), square by square, a row of squares after another, so that a square's instances are
 * one run and a row of squares is one run. Returns the order (the instances' places before the
 * sort, in the order after it) and the squares' bounds, with `start[s]` the first instance of
 * square `s` and `start[s + 1]` the end of it.
 */
export function intoSquares(xs, ys, count) {
  let col0 = Infinity;
  let col1 = -Infinity;
  let row0 = Infinity;
  let row1 = -Infinity;
  const col = new Int32Array(count);
  const row = new Int32Array(count);
  for (let k = 0; k < count; k++) {
    col[k] = Math.floor(xs[k] / SQUARE);
    row[k] = Math.floor(ys[k] / SQUARE);
    col0 = Math.min(col0, col[k]);
    col1 = Math.max(col1, col[k]);
    row0 = Math.min(row0, row[k]);
    row1 = Math.max(row1, row[k]);
  }
  if (count === 0) {
    col0 = col1 = row0 = row1 = 0;
  }
  const cols = col1 - col0 + 1;
  const rows = row1 - row0 + 1;
  const start = new Uint32Array(cols * rows + 1);
  const square = new Int32Array(count);
  for (let k = 0; k < count; k++) {
    square[k] = (row[k] - row0) * cols + (col[k] - col0);
    start[square[k] + 1] += 1;
  }
  for (let s = 0; s < cols * rows; s++) start[s + 1] += start[s];
  const next = start.slice(0, cols * rows);
  const order = new Uint32Array(count);
  // In the order given within a square, so that the sort is the same on every run.
  for (let k = 0; k < count; k++) order[next[square[k]]++] = k;
  return { order, start, col0, row0, cols, rows };
}

/**
 * The runs of a sorted batch that a box of the sheet touches (`x0` to `x1` and `y0` to `y1`, in
 * units, widened already by the batch's reach): for each row of squares, the run from the first
 * square the box touches to the last. Returns a flat list of first and count.
 */
export function runsIn(squares, x0, x1, y0, y1, out = []) {
  out.length = 0;
  const { start, col0, row0, cols, rows } = squares;
  const c0 = Math.max(0, Math.floor(x0 / SQUARE) - col0);
  const c1 = Math.min(cols - 1, Math.floor(x1 / SQUARE) - col0);
  const r0 = Math.max(0, Math.floor(y0 / SQUARE) - row0);
  const r1 = Math.min(rows - 1, Math.floor(y1 / SQUARE) - row0);
  if (c0 > c1 || r0 > r1) return out;
  for (let r = r0; r <= r1; r++) {
    const first = start[r * cols + c0];
    const end = start[r * cols + c1 + 1];
    if (end > first) out.push(first, end - first);
  }
  return out;
}
