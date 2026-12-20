// The trial of the scene's means (the plan of round five, section 8, step 1), run first at every
// start: a page of the atlas in one channel with its mipmaps, one instanced batch of 60,000
// rounded plates with a shader of our own, a run of instances drawn from an offset by the two
// means of the plan's section 5, and the whole batch culled in the shader. It writes the five
// `trial` lines of harness/F.6/SESSION.md, and returns the means that the scene is to use.

import { Batch, frameUniforms, intoSquares, runsIn } from "./batch.js";
import { PLATE_VERTEX, BOX_FRAGMENT } from "./shaders.js";
import { PAPER, scaleColour, channelDiff, readPixel } from "./draw.js";
import { atlasSizes, drawPage, pageSource, compareLevels } from "./atlas.js";
import { line } from "./log.js";

/** The lattice of made-up plates: columns and rows of blocks three steps wide. */
const COLUMNS = 300;
const ROWS = 200;
const W = 3;
/** The frames over which each means is timed. */
const FRAMES = 120;
/** The size of the trial's nearer camera, the starting `p_most`, and of its reads of a run. */
const P_NEAR_TRIAL = 6.06;
const P_READ = 15;
/** How near a read must come to the colour it expects. */
const NEAR = 3;

const nextFrame = () => new Promise((resolve) => requestAnimationFrame(resolve));

/** The median of a list of numbers. */
export function median(values) {
  if (values.length === 0) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = sorted.length >> 1;
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

/** A number from a whole number, the same on every run: 0 to 1. */
function hash(k) {
  let h = Math.imul(k ^ 0x9e3779b9, 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

/** The made-up plates, as the plates batch takes them, in the order of their squares. */
function lattice() {
  const count = COLUMNS * ROWS;
  const xs = new Float32Array(count);
  const ys = new Float32Array(count);
  const raw = new Float32Array(count * 4);
  for (let r = 0, k = 0; r < ROWS; r++) {
    for (let c = 0; c < COLUMNS; c++, k++) {
      const i = (c - COLUMNS / 2) * W;
      const j = r - ROWS / 2;
      xs[k] = i + W / 2;
      ys[k] = 2 * j + 1;
      raw.set([i, j, W * 4, scaleColour(hash(k))], k * 4);
    }
  }
  const squares = intoSquares(xs, ys, count);
  const data = new Float32Array(count * 4);
  const centres = new Float32Array(count * 2);
  for (let s = 0; s < count; s++) {
    const k = squares.order[s];
    data.set(raw.subarray(k * 4, k * 4 + 4), s * 4);
    centres[s * 2] = xs[k];
    centres[s * 2 + 1] = ys[k];
  }
  return { count, data, centres, squares };
}

/**
 * The camera that puts the point `u` of the sheet (in units) at the centre of the device pixel
 * nearest the stage's centre, at `p`: `{ cx, cy, p, x, y }`, with `x` and `y` that pixel's
 * centre on the stage, in px.
 */
export function aimAt(u, p, stage, ratio) {
  const x = (Math.floor((stage.width * ratio) / 2) + 0.5) / ratio;
  const y = (Math.floor((stage.height * ratio) / 2) + 0.5) / ratio;
  return { cx: u[0] - (x - stage.width / 2) / p, cy: u[1] - (y - stage.height / 2) / p, p, x, y };
}

/** Where a point of the sheet stands on the stage, in px, for a camera. */
export function onStage(u, camera, stage) {
  return [stage.width / 2 + (u[0] - camera.cx) * camera.p, stage.height / 2 + (u[1] - camera.cy) * camera.p];
}

/**
 * Runs the five trials on the application `app`, whose stage is `stage` (`width` and `height`
 * in px), with glyphs from `characters` in the face `family`. Returns `{ means, ok }`: the
 * means of a run that worked first (`texture` or `attrib`), or `cull` where neither did; and
 * whether `r8`, `mipmaps` and `instanced` all held.
 */
export async function runTrials(PIXI, app, stage, characters, family) {
  const renderer = app.renderer;
  const gl = renderer.gl;
  const ratio = renderer.resolution;
  const frame = frameUniforms(PIXI);
  frame.uniforms.uStage[0] = stage.width;
  frame.uniforms.uStage[1] = stage.height;
  frame.uniforms.uRatio = ratio;
  const clear = () => {
    while (gl.getError() !== gl.NO_ERROR) {
      // what came before is not the trial's
    }
  };

  // r8 and mipmaps: one page of the atlas, drawn from the session's face.
  const sizes = atlasSizes(ratio, gl.getParameter(gl.MAX_TEXTURE_SIZE));
  const cells = [];
  for (let k = 0; k < Math.min(sizes.perPage, characters.length); k++) {
    const id = characters[k];
    cells.push({ cell: k, glyph: String.fromCodePoint(id.codePointAt(id.length - 1)) });
  }
  const { alpha } = drawPage(cells, sizes, family);
  clear();
  const page = pageSource(PIXI, alpha, sizes.pageSide, "trial-page");
  let r8 = 0;
  let mipmaps = 0;
  try {
    renderer.texture.bind(page, 0);
    r8 = gl.getError() === gl.NO_ERROR ? 1 : 0;
    renderer.resetState();
    // The four glyphs nearest the corners of the page's quarters.
    const half = sizes.pageSide / 2;
    const per = sizes.perRow;
    const quarter = (qx, qy) => {
      const c = Math.ceil((qx * half) / sizes.cell);
      const r = Math.ceil((qy * half) / sizes.cell);
      return r * per + c;
    };
    let exact = 0;
    let mean = 0;
    let read = 0;
    for (const k of [quarter(0, 0), quarter(1, 0), quarter(0, 1), quarter(1, 1)]) {
      if (k >= cells.length) continue;
      const x = (k % per) * sizes.cell;
      const y = Math.floor(k / per) * sizes.cell;
      const result = compareLevels(renderer, page, alpha, sizes.pageSide, x, y, sizes.cell, sizes.cell);
      exact = Math.max(exact, result.exact);
      mean = Math.max(mean, result.mean1, result.mean2);
      read += 1;
    }
    mipmaps = r8 === 1 && read > 0 && mean <= 4 ? 1 : 0;
    // A line that the form does not list: what the reads of the trial's page gave.
    line("trial-page", { glyphs: cells.length, read, exact_max: exact, mip_diff: mean });
  } catch (error) {
    line("error", { part: "trial", text: String(error) });
  }
  page.destroy();
  line("trial", { what: "r8", ok: r8, how: "none", ms: 0, frames: 0 });
  line("trial", { what: "mipmaps", ok: mipmaps, how: "none", ms: 0, frames: 0 });

  // The plates, and the container whose render function makes the trial's draws.
  const plates = lattice();
  let draw = () => {};
  const blend = PIXI.State.for2d();
  const holder = new PIXI.RenderContainer({
    render: (r) => {
      r.state.set(blend);
      draw(r);
    },
  });
  app.stage.addChild(holder);
  const makeBatch = (means) =>
    new Batch(PIXI, {
      name: `trial-${means}`,
      means,
      texels: 1,
      data: plates.data,
      count: plates.count,
      vertex: PLATE_VERTEX,
      fragment: BOX_FRAGMENT,
      frame,
    });
  const setCamera = (camera) => {
    frame.uniforms.uCentre[0] = camera.cx;
    frame.uniforms.uCentre[1] = camera.cy;
    frame.uniforms.uP = camera.p;
  };
  const centre = (s) => [plates.centres[s * 2], plates.centres[s * 2 + 1]];
  const colourOf = (s) => plates.data[s * 4 + 3];
  /** Draws one frame now and reads the pixels asked for, before the page is composed. */
  const drawAndRead = (points) => {
    clear();
    app.render();
    const error = gl.getError();
    const pixels = points.map(([x, y]) => Array.from(readPixel(renderer, x, y)));
    return { error, pixels };
  };
  /** Times FRAMES frames, the camera sliding slowly; returns the median of their times. */
  const timed = async (camera) => {
    const times = [];
    let before = null;
    for (let k = 0; k <= FRAMES; k++) {
      const now = await nextFrame();
      if (before !== null) times.push(now - before);
      before = now;
      setCamera({ ...camera, cx: camera.cx + k * 0.05 });
      app.render();
    }
    return median(times);
  };

  // The far camera, where the whole lattice is on the stage, and the nearer one.
  const pWhole = Math.min(stage.width / 2 / ((COLUMNS / 2) * W + 1), stage.height / 2 / (ROWS + 1));
  const near = { cx: 0, cy: 0, p: P_NEAR_TRIAL };
  const stageBox = (camera, reach) => {
    const hw = stage.width / 2 / camera.p + reach;
    const hh = stage.height / 2 / camera.p + reach;
    return [camera.cx - hw, camera.cx + hw, camera.cy - hh, camera.cy + hh];
  };

  // instanced: the whole batch, with its attributes set once, as PixiJS sets them.
  let instanced = 0;
  let instancedMs = 0;
  const middle = plates.squares.order.indexOf((ROWS / 2) * COLUMNS + COLUMNS / 2);
  const whole = makeBatch("attrib");
  try {
    const aim = aimAt(centre(middle), pWhole, stage, ratio);
    setCamera(aim);
    draw = (r) => whole.drawWhole(r);
    const got = drawAndRead([[aim.x, aim.y]]);
    instanced = got.error === gl.NO_ERROR && channelDiff(got.pixels[0], colourOf(middle)) <= NEAR ? 1 : 0;
    instancedMs = await timed({ cx: 0, cy: 0, p: pWhole });
  } catch (error) {
    line("error", { part: "trial", text: String(error) });
  }
  line("trial", { what: "instanced", ok: instanced, how: "none", ms: instancedMs, frames: FRAMES });

  // range: one instance drawn from an offset, and its two neighbours in the batch's order not
  // drawn; tried by each means in the plan's order.
  let how = "none";
  let rangeMs = 0;
  let chosen = null;
  for (const means of ["texture", "attrib"]) {
    const batch = means === "attrib" ? whole : makeBatch(means);
    let ok = 0;
    try {
      // The plate after the middle one in the batch's order, which shares its square with
      // the plates before and after it.
      const k = middle + 1;
      const aim = aimAt(centre(k), P_READ, stage, ratio);
      setCamera(aim);
      draw = (r) => batch.draw(r, [k, 1]);
      const points = [[aim.x, aim.y], onStage(centre(k - 1), aim, stage), onStage(centre(k + 1), aim, stage)];
      const got = drawAndRead(points);
      ok =
        got.error === gl.NO_ERROR &&
        channelDiff(got.pixels[0], colourOf(k)) <= NEAR &&
        channelDiff(got.pixels[1], PAPER) <= NEAR &&
        channelDiff(got.pixels[2], PAPER) <= NEAR
          ? 1
          : 0;
      // A line that the form does not list: what each means drew.
      line("trial-range", { means, ok, error: got.error, got: got.pixels.map((p) => p.slice(0, 3).join(",")).join(";") });
    } catch (error) {
      line("error", { part: "trial", text: String(error) });
    }
    if (ok) {
      how = means;
      chosen = batch;
      const runs = [];
      draw = (r) => {
        const [x0, x1, y0, y1] = stageBox(
          { cx: frame.uniforms.uCentre[0], cy: frame.uniforms.uCentre[1], p: frame.uniforms.uP },
          W / 2 + 1,
        );
        batch.draw(r, runsIn(plates.squares, x0, x1, y0, y1, runs));
      };
      rangeMs = await timed(near);
      break;
    }
    if (batch !== whole) batch.destroy();
  }
  line("trial", { what: "range", ok: how === "none" ? 0 : 1, how, ms: rangeMs, frames: how === "none" ? 0 : FRAMES });

  // cull: the whole batch at the nearer camera, the shader putting what lies off the stage
  // outside the clip space.
  let cullMs = 0;
  let cull = 0;
  const culled = chosen ?? whole;
  try {
    const aim = aimAt(centre(middle), P_NEAR_TRIAL, stage, ratio);
    setCamera(aim);
    draw = (r) => culled.drawWhole(r);
    const got = drawAndRead([[aim.x, aim.y]]);
    cull = got.error === gl.NO_ERROR && channelDiff(got.pixels[0], colourOf(middle)) <= NEAR ? 1 : 0;
    cullMs = await timed(near);
  } catch (error) {
    line("error", { part: "trial", text: String(error) });
  }
  line("trial", { what: "cull", ok: cull, how: "none", ms: cullMs, frames: FRAMES });

  app.stage.removeChild(holder);
  holder.destroy();
  if (chosen && chosen !== whole) chosen.destroy();
  whole.destroy();
  renderer.resetState();
  return { means: how === "none" ? "cull" : how, ok: r8 === 1 && mipmaps === 1 && instanced === 1 };
}
