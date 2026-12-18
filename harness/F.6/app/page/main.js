// The harness's page. It leads a session through its parts in order, draws the sheet, moves
// the camera along the legs, and writes the log in the form of harness/F.6/SESSION.md.
//
// The owner's session: the sheet asked for (statement 5); the whole sheet as squares, with
// the owner's half minute and question (statement 1); the atlas (statement 3); the tiles
// with their characters, with the owner's half minute and question (statement 2); the legs
// again at full screen, where the screen shows the window as well; the steady part, the sheet
// held still and drifting with two questions after each step (statement 9); and the sleep
// (statement 4).
//
// A scripted run (`--scripted`) makes the parts that need no person, with legs of a few
// seconds, shows each panel of the owner's session that a key passes for a moment and passes
// it as that key would, writes no answer, tries the page's ways back from a lost context, and
// ends by itself. It never goes to full screen and never puts the machine to sleep.

import { invoke, line, raw, flush, num } from "./log.js";
import { ask } from "./reply.js";
import { Scene, LOD_CHAR_PX, LOD_CHARS_PX, SOURCE_UP_PX, sameColour } from "./draw.js";
import { chooseFace, measure, Atlas } from "./atlas.js";

const PIXI = window.PIXI;

// PixiJS makes the code that fills a ParticleContainer's buffers from text, which the content
// security policy refuses. Its `unsafe-eval` package puts code written out in its place, but
// the browser bundle of that package in release 8.23.0 carries a copy of its own of the class
// ParticleBuffer, and puts the code into that copy rather than into PixiJS's. The page puts
// the package's own code into PixiJS's class.
if (PIXI?.ParticleBuffer && PIXI.generateParticleUpdatePolyfill) {
  Object.assign(PIXI.ParticleBuffer.prototype, { generateParticleUpdate: PIXI.generateParticleUpdatePolyfill });
}

/** The legs' lengths, in seconds. */
const LEG_S = 20;
const OWNER_S = 30;
const WAKE_S = 10;
const SCRIPTED_LEG_S = 3;
/** How long a scripted run shows a panel of the owner's session before it passes it. */
const PANEL_MS = 1500;
const REPLIES = 10;
/** How long the page waits after waking for the web view to restore a lost context. */
const RESTORE_WAIT_MS = 5000;
/** A pause of the page's clock longer than this, after the key, is the machine's sleep. */
const SLEEP_GAP_MS = 3000;
/** The cell at the turn of `pinch-far`: just under `lod_char_px`. */
const UNDER_LOD = 27.5;
/** The view of the read back: the known tile in the middle, its cell this side. */
const KNOWN_CELL = 20;
/** The view's middle stays this near the sheet's in `full-28`, in cells. */
const FULL_28_REACH = 110;
/**
 * The cell's sides between which the owner's half minute among the characters is held: from
 * `lod_char_px` to past `lod_chars_px`, so that the level at 120 px is passed and not rested on.
 */
const OWNER_NEAR_MIN_PX = 28;
const OWNER_NEAR_MAX_PX = 160;
/** The steady part (P9): how long a step holds or drifts, in seconds, and in a scripted run. */
const STEADY_S = 5;
const SCRIPTED_STEADY_S = 1;
/** The glide from a smaller cell that reaches a step, in ms, and in a scripted run. */
const GLIDE_MS = 1500;
const SCRIPTED_GLIDE_MS = 300;
/** A glide starts at this share of the step's cell, under every size at which a thing goes again. */
const GLIDE_FROM = 0.8;
/** A drift moves the sheet this far a frame, in drawn pixels. */
const DRIFT_PX = 0.25;

const element = (id) => document.getElementById(id);
let canvas = element("stage");
let plan = null;
let scene = null;
let atlas = null;
let face = "";
let sheet = null;
let maxTexture = 0;
/**
 * The events of the context since `contextSeen` was last cleared: how many losses and
 * restorations, the moment of the last loss, and the frame drawn at once on the restoration.
 */
const contextSeen = { lost: 0, restored: 0, lostAt: null, frame: null };
/** The atlas drawn again after a restored context, to be waited for before glyphs are read. */
let atlasBack = Promise.resolve();
/**
 * The page's clock while the sleep part waits for the machine to sleep: its last tick (by the
 * wall clock, which runs on while the machine sleeps), the pause, and the moment of waking.
 */
const watch = { on: false, last: 0, gap: 0, wokeAt: null };
let part = "start";

function clearContextSeen() {
  contextSeen.lost = 0;
  contextSeen.restored = 0;
  contextSeen.lostAt = null;
  contextSeen.frame = null;
}

/**
 * A tick of the page's clock while the sleep part waits: a pause longer than SLEEP_GAP_MS is
 * the sleep, and the first tick after it is the moment of waking. The loop of the sleep part
 * calls it, and so do the events of the context, which may come first after waking.
 */
function tick() {
  if (!watch.on || watch.wokeAt !== null) return;
  const now = Date.now();
  if (now - watch.last > SLEEP_GAP_MS) {
    watch.gap = now - watch.last;
    watch.wokeAt = performance.now();
  } else {
    watch.last = now;
  }
}

// ---------------------------------------------------------------- the page's furniture

function tell(text) {
  return invoke("note", { text }).catch(() => {});
}

/**
 * Shows the panel with `title` and `html`: in the middle of the stage, or `low` on it so that
 * the sheet stays in view. A panel whose text is to be copied is `selectable`.
 */
function show(title, html, place = "middle", selectable = false) {
  element("title").textContent = title;
  element("text").innerHTML = html;
  element("panel").className = ["shown", place === "low" ? "low" : "", selectable ? "selectable" : ""].join(" ").trim();
}

function hide() {
  element("panel").className = "";
}

function note(text) {
  const n = element("note");
  n.textContent = text;
  n.className = text ? "shown" : "";
}

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
const nextFrame = () => new Promise((resolve) => requestAnimationFrame(resolve));
/** Waits until what the page shows now has been painted, before work that holds the page. */
const painted = async () => {
  await nextFrame();
  await wait(30);
};

/**
 * Waits for one of `keys` (lower case letters, or names such as "Enter") and returns it. A
 * scripted run shows the panel for PANEL_MS and then passes it by `scripted`, a key sent to
 * this same listener as a key pressed in the window is, and says so on the terminal and in a
 * line that the form does not list. A panel given no such key is never shown in a scripted run.
 */
function key(keys, scripted = null) {
  return new Promise((resolve) => {
    const on = (event) => {
      // A key held with Command, Control or Option, as Command-C to copy, answers no panel.
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      const k = event.key.length === 1 ? event.key.toLowerCase() : event.key;
      if (!keys.includes(k) || event.repeat) return;
      event.preventDefault();
      window.removeEventListener("keydown", on);
      resolve(k);
    };
    window.addEventListener("keydown", on);
    if (plan && plan.scripted && scripted !== null) {
      const title = element("title").textContent;
      setTimeout(() => {
        line("panel", { title, key: scripted });
        tell(`the panel "${title}" passed by the key ${scripted}`);
        window.dispatchEvent(new KeyboardEvent("keydown", { key: scripted }));
      }, PANEL_MS);
    }
  });
}

/**
 * After a change to or from full screen: waits for the window's size to change, for at most
 * 3 s, and then until it has stood still for 0.7 s.
 */
async function settle() {
  const size = () => `${window.innerWidth}x${window.innerHeight}`;
  const before = size();
  for (let i = 0; i < 30 && size() === before; i++) await wait(100);
  let last = size();
  let still = 0;
  for (let i = 0; i < 80 && still < 7; i++) {
    await wait(100);
    const now = size();
    still = now === last ? still + 1 : 0;
    last = now;
  }
  if (scene) scene.resize(window.innerWidth, window.innerHeight);
}

window.addEventListener("resize", () => {
  if (scene) scene.resize(window.innerWidth, window.innerHeight);
});

// ---------------------------------------------------------------- the owner's hands

/** The camera of the owner's half minute, moved by two fingers on the trackpad. */
const hands = { on: false, camera: null, min: 0, max: 0, slides: 0, pinches: 0, gesture: null };

function zoomAt(cell, sx, sy) {
  const c = hands.camera;
  const next = Math.min(hands.max, Math.max(hands.min, cell));
  const px = Number.isFinite(sx) ? sx - window.innerWidth / 2 : 0;
  const py = Number.isFinite(sy) ? sy - window.innerHeight / 2 : 0;
  // The point of the sheet under the fingers stays under them.
  c.x += px / c.cell - px / next;
  c.y += py / c.cell - py / next;
  c.cell = next;
  holdOnSheet();
}

function holdOnSheet() {
  const reach = scene.reach;
  const c = hands.camera;
  c.x = Math.min(reach, Math.max(-reach, c.x));
  c.y = Math.min(reach, Math.max(-reach, c.y));
}

window.addEventListener(
  "wheel",
  (event) => {
    event.preventDefault();
    if (!hands.on) return;
    if (event.ctrlKey) {
      // A pinch, as WebKit gives it to a page that does not take its gesture events.
      if (hands.gesture) return;
      hands.pinches += 1;
      zoomAt(hands.camera.cell * Math.exp(-event.deltaY * 0.01), event.clientX, event.clientY);
    } else {
      hands.slides += 1;
      hands.camera.x += event.deltaX / hands.camera.cell;
      hands.camera.y += event.deltaY / hands.camera.cell;
      holdOnSheet();
    }
  },
  { passive: false },
);
window.addEventListener("gesturestart", (event) => {
  event.preventDefault();
  if (hands.on) hands.gesture = { cell: hands.camera.cell };
});
window.addEventListener("gesturechange", (event) => {
  event.preventDefault();
  if (!hands.on || !hands.gesture) return;
  hands.pinches += 1;
  zoomAt(hands.gesture.cell * event.scale, event.clientX, event.clientY);
});
window.addEventListener("gestureend", (event) => {
  event.preventDefault();
  hands.gesture = null;
});

// ---------------------------------------------------------------- the owner's eye

/**
 * The leg or half minute that runs, for the owner's eye (P8): its name, the moment its first
 * frame came and the camera of its last frame. Null where none runs.
 */
let running = null;

/**
 * The owner's eye (P8): while a leg or a half minute runs, the key F writes a `seen` line of
 * the kind flicker and the key G one of the kind gone, with the leg, the moment, the cell's
 * side and the middle of the view, one line a press. A listener of its own, outside the
 * leg's frames: it only keeps the line, which is sent with the leg's lines after the leg, so
 * a press costs a frame nothing. A key pressed where no leg runs writes none.
 */
window.addEventListener("keydown", (event) => {
  if (!running || running.camera === null) return;
  if (event.metaKey || event.ctrlKey || event.altKey || event.repeat) return;
  const k = event.key.toLowerCase();
  const kind = k === "f" ? { what: "flicker" } : k === "g" ? { what: "gone" } : null;
  if (!kind) return;
  const c = running.camera;
  line("seen", { ...kind, leg: running.name, at: performance.now() - running.start, cell: c.cell, x: c.x, y: c.y });
});

// ---------------------------------------------------------------- the legs

/** The cell at which the whole sheet is in view. */
const fitCell = () => Math.min(window.innerWidth, window.innerHeight) / (scene.side + 13);
/** From 0 to 1 and back to 0 over the leg, smoothly. */
const there = (u) => (1 - Math.cos(2 * Math.PI * u)) / 2;

/** `far`: the whole sheet in view, slid from side to side twice. */
function farPath(u) {
  const cell = fitCell();
  const room = Math.max((window.innerWidth / cell - scene.side) / 2, scene.side / 8);
  return { x: room * Math.sin(4 * Math.PI * u), y: 0, cell };
}

/** A pinch from the cell `from()` to `to()` and back, about the sheet's middle. */
function pinchPath(from, to) {
  return (u) => {
    const a = from();
    const b = to();
    return { x: 0, y: 0, cell: a * (b / a) ** there(u) };
  };
}

/** `full-28`: the cell held at 28 px, the view's middle going round within 110 cells of the sheet's. */
function full28Path(u) {
  const r = FULL_28_REACH * Math.abs(Math.sin(2 * Math.PI * u));
  const angle = 2 * Math.PI * u;
  return { x: r * Math.sin(angle), y: -r * Math.cos(angle), cell: LOD_CHAR_PX };
}

/**
 * Runs one leg: its `leg` line, then a frame line for each frame the web view gives, the
 * camera set by `path` from the share of the leg gone. The lines are sent after the leg.
 */
async function leg(name, seconds, path, { screen, again = false, owner = false, about = "" }) {
  const width = window.innerWidth;
  const height = window.innerHeight;
  if (scene.width !== width || scene.height !== height) scene.resize(width, height);
  hide();
  const ratio = window.devicePixelRatio;
  line("leg", { name, screen, again: again ? 1 : 0, width, height, ratio });
  tell(`leg ${name} ${seconds} s`);
  const total = seconds * 1000;
  const what = owner ? "Slide and pinch with two fingers" : "Nothing to do: the page moves the map";
  const keys = "Press F the moment something flickers or changes its look, G the moment characters are gone.";
  let shown = -1;
  running = { name, start: null, camera: null };
  scene.countRebuilds(true);
  await new Promise((resolve) => {
    let start = null;
    let before = 0;
    const step = (now) => {
      if (start === null) {
        start = now;
        before = now;
        running.start = now;
      }
      const at = now - start;
      const camera = path(Math.min(at / total, 1));
      running.camera = camera;
      const drawn = scene.frame(camera);
      if (at > 0) {
        raw(
          `frame at=${num(at)} ms=${num(now - before)} cell=${num(camera.cell)} rects=${drawn.rects} chars=${drawn.chars} glyphs=${drawn.glyphs} tiles=${drawn.tiles}`,
        );
      }
      before = now;
      const left = Math.ceil((total - at) / 1000);
      if (left !== shown) {
        shown = left;
        note(`${what}. ${about ? `${about} ` : ""}${name}, ${Math.max(left, 0)} s left. ${keys}`);
      }
      if (at >= total) resolve();
      else requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
  running = null;
  // P10: where the near level was made again in the leg, the most and the least of its counts.
  const rebuilt = scene.countRebuilds(false);
  if (rebuilt) line("rebuilt", { leg: name, again: again ? 1 : 0, ...rebuilt });
  note("");
  await flush();
}

/** The owner's half minute: the camera starts at `start` and the owner's fingers move it, its cell kept between `min` and `max`. */
async function ownerLeg(name, start, min, max, screen) {
  show(
    name === "owner-far" ? "Your half minute: the whole sheet" : "Your half minute: the characters",
    `<p>For thirty seconds, move about the sheet with two fingers on the trackpad: slide to move,
     and pinch to come nearer or go further. ${
       name === "owner-far"
         ? "The tiles stay plain squares however near you come."
         : "A word's tile shows its characters all through this half minute. A pattern's tile, the one with corner marks, shows the marks alone until its characters are 14 px high, which is at a cell of 35, 52.5 or 70 px by the length of its longest word."
     } Watch whether the drawing stutters.</p>
     <p>While you move, press <kbd>F</kbd> the moment something flickers or changes its look,
     and <kbd>G</kbd> the moment characters are gone: each press marks the moment and the
     distance in the log.</p>
     <p>Press <kbd>Return</kbd> to begin.</p>`,
  );
  await key(["Enter"]);
  hands.camera = { ...start };
  hands.min = min;
  hands.max = max;
  hands.slides = 0;
  hands.pinches = 0;
  hands.gesture = null;
  hands.on = true;
  await leg(name, OWNER_S, () => ({ ...hands.camera }), { screen, owner: true });
  hands.on = false;
  // A line that the form does not list: how many events the fingers gave.
  line("input", { leg: name, slides: hands.slides, pinches: hands.pinches });
  await flush();
}

/**
 * The owner's answer to a question, as 1 for yes and 0 for no. This is the one place that
 * writes an `answer` line, and a scripted run, which passes the question by N, writes none.
 */
async function question(name, title, text, place = "middle") {
  show(title, `${text}<p>Press <kbd>Y</kbd> for yes or <kbd>N</kbd> for no.</p>`, place);
  const k = await key(["y", "n"], "n");
  const value = k === "y" ? 1 : 0;
  if (name && !plan.scripted) {
    line("answer", { name, value });
    await flush();
  }
  return value;
}

// ---------------------------------------------------------------- the parts

/** Statement 5: the sheet asked for ten times as JSON and ten times as bytes. */
async function replies() {
  let first = null;
  for (const form of ["json", "bytes"]) {
    for (let k = 0; k < REPLIES; k++) {
      const got = await ask(form);
      line("reply", { kind: form === "json" ? "json" : "binary", ms: got.ms, bytes: got.bytes, rust_ms: got.rustMs });
      if (form === "json") {
        sheet = got.sheet;
      } else if (first === null) {
        first = got.sheet;
      }
      await wait(plan.scripted ? 50 : 300);
    }
  }
  // A line that the form does not list: whether the bytes read into the same sheet.
  line("reply-check", { same: sameSheet(sheet, first), tiles: sheet.tiles.length });
  await flush();
}

function sameSheet(a, b) {
  if (!a || !b || a.content_version !== b.content_version || a.tiles.length !== b.tiles.length) return 0;
  for (let i = 0; i < a.tiles.length; i++) {
    const s = a.tiles[i];
    const t = b.tiles[i];
    if (
      s.node !== t.node ||
      s.kind !== t.kind ||
      s.x !== t.x ||
      s.y !== t.y ||
      s.region !== t.region ||
      s.technical !== t.technical ||
      JSON.stringify(s.written) !== JSON.stringify(t.written)
    ) {
      return 0;
    }
  }
  return JSON.stringify(a.regions) === JSON.stringify(b.regions) && JSON.stringify(a.spans) === JSON.stringify(b.spans)
    ? 1
    : 0;
}

/** Makes the scene on the page's canvas, and listens to the events of its context. */
async function makeScene() {
  scene = await Scene.create(PIXI, canvas, sheet, window.innerWidth, window.innerHeight);
  maxTexture = scene.gl.getParameter(scene.gl.MAX_TEXTURE_SIZE);
  // A line that the form does not list: the renderer the drawing had.
  line("renderer", {
    webgl: scene.webglVersion,
    max_texture: maxTexture,
    far_rects: scene.farCounts.rects,
    tiles: scene.count,
  });
  canvas.addEventListener("webglcontextlost", (event) => {
    if (event.target !== canvas) return;
    tick();
    contextSeen.lost += 1;
    contextSeen.lostAt = performance.now();
    line("context-event", { kind: "lost", part });
  });
  canvas.addEventListener("webglcontextrestored", (event) => {
    if (event.target !== canvas) return;
    tick();
    contextSeen.restored += 1;
    line("context-event", { kind: "restored", part });
    // As the program's map would, the view is drawn again at once, before the atlas is: the
    // known frame needs the squares alone, which PixiJS sends again from what it keeps. A line
    // that the form does not list says how long after waking (or after the loss) it came, and
    // whether its square read back at once has its colour.
    const drawnAt = performance.now();
    const pixelOk = knownSquare();
    contextSeen.frame = { at: drawnAt, pixelOk };
    line("restored-frame", {
      part,
      since_wake: watch.wokeAt === null ? -1 : drawnAt - watch.wokeAt,
      since_lost: contextSeen.lostAt === null ? -1 : drawnAt - contextSeen.lostAt,
      pixel_ok: pixelOk,
    });
    // The atlas's pages were let go once sent, so they are drawn again, once the frame above
    // has been shown, since drawing them holds the page for seconds.
    atlasBack = (async () => {
      await painted();
      try {
        if (atlas) atlas.rebuild();
        scene.nearKey = null;
      } catch (error) {
        line("error", { part, text: String(error) });
      }
    })();
  });
  await flush();
}

/** Statement 3, and the atlas the drawing uses. */
async function atlasPart() {
  face = chooseFace();
  raw(`face ${face}`);
  const ratio = window.devicePixelRatio;
  await painted();
  const { numbers, held, drawMs, baseBytes } = measure(maxTexture, ratio, face);
  tell(`atlas side_both=${numbers.side_both} max_texture=${maxTexture} canvas_made=${numbers.canvas_made} glyph_ok=${numbers.glyph_ok}`);
  // A line that the form does not list: what has been measured, written and sent with the
  // waiting lines, the `face` line among them, before the atlas that the drawing uses is drawn.
  // A page that cannot be made, or a web view that ends while a page is drawn, then leaves the
  // sizes in the log. `draw_ms` is not known yet, and is left out; `canvas_ms` is the time
  // taken by the one canvas of the atlas's whole side, and `texture_bytes_base` the bytes of
  // the one texture without its mipmaps, which `texture_bytes` counts.
  const measured = { ...numbers, canvas_ms: drawMs, texture_bytes_base: baseBytes };
  delete measured.draw_ms;
  line("atlas-measured", measured);
  await flush();
  atlas = new Atlas(PIXI, scene.renderer, face, ratio, maxTexture, held);
  scene.setAtlas(atlas);
  // The atlas that the drawing uses, drawn and sent to the GPU: the one canvas and its sending
  // where one texture held the atlas, and otherwise every page of it.
  numbers.draw_ms = (held ? drawMs : 0) + atlas.drawMs;
  line("atlas", numbers);
  // A line that the form does not list: the atlas the drawing uses.
  line("atlas-drawn", {
    pages: atlas.pages,
    side: atlas.laid.side,
    small: atlas.small,
    large: atlas.large,
    ms: atlas.drawMs,
    ink_tile: scene.inkCount(),
  });
  // The ink of a known glyph of each size, from the atlas in use: a page that came out blank
  // gives none.
  const ink = scene.inkCounts();
  line("ink", { small: ink.small, large: ink.large });
  // P10, outside every leg: a glyph from each quarter of each page of the atlas read back, and
  // one view at 28 px drawn twice, the second moved half a drawn pixel. A line that the form
  // does not list gives the darkness of the same squares besides their counts of ink.
  const quarters = scene.quarters();
  line("quarters", { read: quarters.read, blank: quarters.blank });
  const twice = scene.twice();
  line("twice", {
    glyphs: twice.first.length,
    first: twice.first.join(","),
    second: twice.second.join(","),
    shift: twice.shift,
  });
  line("twice-darkness", { first: twice.firstMass.map(num).join(","), second: twice.secondMass.map(num).join(",") });
  await flush();
}

const statementOne = [
  ["far", farPath],
  ["pinch-far", pinchPath(fitCell, () => UNDER_LOD)],
];
/**
 * What the note says during `full-28` (P7): its path moves the sheet more than half a cell a
 * frame, which is the dearest case that statement 2 measures, so another character stands
 * under every point in every frame, and the owner is told what to watch it for.
 */
const FULL_28_ABOUT =
  "The sheet sweeps by fast at 28 px: the characters cannot be read in this part, which is watched for stutter alone.";
const statementTwo = [
  ["full-28", full28Path, FULL_28_ABOUT],
  ["pinch-near", pinchPath(() => LOD_CHAR_PX, () => LOD_CHARS_PX)],
  ["pinch-through", pinchPath(fitCell, () => LOD_CHARS_PX)],
];

/**
 * The eighteen steps of the steady part (statement 9), in the order of harness/F.6/SESSION.md:
 * a hold just under and just over each size at which something is drawn or changes (the
 * pairs of P3 and the change of source of P2), then four drifts.
 */
function steadySteps() {
  const sizes = [
    ["near", LOD_CHAR_PX],
    // The cells at which a pattern's characters are 14 px high, by its longest word of 1 or
    // 2, 3 and 4 characters: 14 over 0.4, over 0.8 / 3 and over 0.2 of the cell.
    ["chars-2", 35],
    ["chars-3", 52.5],
    ["chars-4", 70],
    ["squares", LOD_CHARS_PX],
    // A one-character word is a cell high, and a word of two to four half a cell.
    ["source-1", SOURCE_UP_PX],
    ["source-2", 2 * SOURCE_UP_PX],
  ];
  const steps = [];
  for (const [name, size] of sizes) {
    steps.push({ name: `${name}-under`, kind: "hold", cell: size - 0.1 });
    steps.push({ name: `${name}-over`, kind: "hold", cell: size + 0.1 });
  }
  for (const cell of [28, 32, 40, 60]) steps.push({ name: `drift-${cell}`, kind: "drift", cell });
  return steps;
}

/**
 * One step of the steady part: a glide from a smaller cell to the step's, the sheet's middle at
 * the stage's, then `seconds` held still or drifting DRIFT_PX a frame along x. Its frames are
 * written into no line: they are counted in no frame rule and in no number of a leg.
 */
function steadyStep(s, seconds, glideMs, label) {
  const width = window.innerWidth;
  const height = window.innerHeight;
  if (scene.width !== width || scene.height !== height) scene.resize(width, height);
  const ratio = window.devicePixelRatio;
  const from = GLIDE_FROM * s.cell;
  const camera = { x: 0, y: 0, cell: from };
  const what = s.kind === "hold" ? `held still at a cell of ${num(s.cell)} px` : `drifting slowly at a cell of ${s.cell} px`;
  const total = glideMs + seconds * 1000;
  let shown = -1;
  return new Promise((resolve) => {
    let start = null;
    const step = (now) => {
      if (start === null) start = now;
      const t = now - start;
      if (t < glideMs) {
        camera.cell = from * (s.cell / from) ** (t / glideMs);
      } else {
        if (camera.cell === s.cell && s.kind === "drift") camera.x += DRIFT_PX / (ratio * s.cell);
        camera.cell = s.cell;
      }
      scene.frame(camera);
      const left = Math.ceil((total - t) / 1000);
      if (left !== shown) {
        shown = left;
        note(`Watch the characters. ${label}: ${t < glideMs ? "coming to the size" : what}, ${Math.max(left, 0)} s left.`);
      }
      if (t >= total) resolve();
      else requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });
}

/**
 * The steady part (statement 9, P9): after every leg and half minute of statements 1 and 2, and
 * before the sleep part. Each step writes its `step` line at its start, and after it the page
 * asks two questions, each answered Y or N. A scripted run makes the steps short and passes
 * each question by N, which writes no answer.
 */
async function steadyPart(title) {
  part = "steady";
  const steps = steadySteps();
  const seconds = plan.scripted ? SCRIPTED_STEADY_S : STEADY_S;
  const glideMs = plan.scripted ? SCRIPTED_GLIDE_MS : GLIDE_MS;
  show(
    title,
    `<p>Nothing to do but watch, for about four minutes. The page holds the sheet still, five
     seconds at a time, just under and just over each size at which something on the map comes
     or changes, and then lets it drift slowly at four sizes: ${steps.length} steps in all. At a
     few of them the map shows plain squares.</p>
     <p>After each step it asks two questions, answered with <kbd>Y</kbd> for yes or
     <kbd>N</kbd> for no: whether the characters flickered or changed their look, and whether
     any tile's character was missing. Answer for what you saw in that step.</p>
     <p>Press <kbd>Return</kbd> to begin.</p>`,
  );
  await key(["Enter"], "Enter");
  for (const [k, s] of steps.entries()) {
    hide();
    const label = `Step ${k + 1} of ${steps.length}`;
    line("step", { name: s.name, kind: s.kind, cell: s.cell, drift: s.kind === "drift" ? DRIFT_PX : 0, secs: seconds });
    await steadyStep(s, seconds, glideMs, label);
    note("");
    // A step under the near level (near-under, and source-1 where SOURCE_UP_PX is under
    // `lod_char_px`) shows the plain squares, which have no characters by design: the panel
    // says so, read from the drawing, so that the squares are not taken for missing characters.
    const squares = scene.near ? "" : " At this size the map was drawn as plain squares, which have no characters.";
    const about = `<p>${label}, ${s.kind === "hold" ? `held still at a cell of ${num(s.cell)} px` : `drifting at a cell of ${s.cell} px`}.${squares}</p>`;
    await question(`steady-${s.name}-flicker`, title, `${about}<p>Did the characters flicker or change their look?</p>`, "low");
    await question(`steady-${s.name}-missing`, title, `${about}<p>Was any tile's character missing?</p>`, "low");
    await flush();
  }
}

/**
 * Lets the drawing go and makes it again from nothing, on a new canvas: the fallback of
 * file 08 section 7 where a lost context does not come back. Returns 1 where a context was
 * had and 0 where none could be.
 */
async function renew() {
  const old = scene;
  const oldAtlas = atlas;
  const fresh = document.createElement("canvas");
  fresh.id = "stage";
  canvas.replaceWith(fresh);
  canvas = fresh;
  try {
    oldAtlas?.destroy();
  } catch {
    // its context is gone
  }
  old.destroy();
  scene = null;
  atlas = null;
  try {
    await makeScene();
    if (!scene.gl || scene.gl.isContextLost() || scene.webglVersion !== 2) return 0;
    // The atlas is made again only where the drawing had one: the sleep part alone has none,
    // and no face to draw one with.
    if (oldAtlas) {
      atlas = new Atlas(PIXI, scene.renderer, face, window.devicePixelRatio, maxTexture, null);
      scene.setAtlas(atlas);
    }
    return 1;
  } catch (error) {
    line("error", { part, text: String(error) });
    return 0;
  }
}

/** Draws the known tile in the middle and reads its square back: 1 where it has its colour. */
function knownSquare() {
  if (!scene || !scene.gl || scene.gl.isContextLost()) return 0;
  const known = scene.knownTile();
  scene.frame({ x: known.x, y: known.y, cell: KNOWN_CELL });
  return sameColour(scene.readPixel(scene.width / 2, scene.height / 2), known.colour) ? 1 : 0;
}

/** The ink of the known glyphs, as fields of a line that the form does not list. */
function inkFields() {
  const ink = scene.inkCounts();
  return { ink_small: ink.small, ink_large: ink.large };
}

function waitForContext(kind, ms) {
  return new Promise((resolve) => {
    const started = performance.now();
    const look = () => {
      if (contextSeen[kind] > 0) resolve(1);
      else if (performance.now() - started > ms) resolve(0);
      else setTimeout(look, 20);
    };
    look();
  });
}

/**
 * A scripted run's trials of what the sleep part of the owner's session reaches: a context
 * lost by WebGL's own extension and restored, and one lost and not restored, where the
 * drawing is made again. They write lines that the form does not list, and no `context` line.
 */
async function trials() {
  part = "trial";
  await nextFrame();
  clearContextSeen();
  let started = performance.now();
  let lose = scene.gl.getExtension("WEBGL_lose_context");
  lose.loseContext();
  const lost = await waitForContext("lost", 3000);
  const asked = performance.now();
  lose.restoreContext();
  const restored = await waitForContext("restored", 10000);
  // The known square as the handler of the restoration read it back, before any other frame.
  const first = contextSeen.frame;
  await atlasBack;
  await nextFrame();
  line("trial-restore", {
    lost,
    restored,
    first_pixel_ok: first ? first.pixelOk : 0,
    first_ms: first ? first.at - asked : -1,
    pixel_ok: knownSquare(),
    ...inkFields(),
    ms: performance.now() - started,
  });
  await flush();

  await nextFrame();
  clearContextSeen();
  started = performance.now();
  lose = scene.gl.getExtension("WEBGL_lose_context");
  lose.loseContext();
  const lostAgain = await waitForContext("lost", 3000);
  const had = await renew();
  await nextFrame();
  line("trial-renew", {
    lost: lostAgain,
    renewed_ok: had ? knownSquare() : 0,
    ...(had ? inkFields() : { ink_small: 0, ink_large: 0 }),
    ms: performance.now() - started,
  });
  await flush();
  tell("the trials of the context are made");
}

/** Statement 4: the machine put to sleep by the owner's key, and the drawing after waking. */
async function sleepPart(title, screen) {
  part = "sleep";
  const known = scene.knownTile();
  scene.frame({ x: known.x, y: known.y, cell: KNOWN_CELL });
  const before = knownSquare();
  show(
    title,
    `<p>The sheet is drawn behind this box. Press <kbd>S</kbd> and the harness puts the machine
     to sleep. When the screen has gone dark, wait about ten seconds, then wake the machine with
     a key, and unlock it if it asks. Then look at once whether the sheet is there, and wait:
     the page goes on by itself after a few seconds.</p>
     <p>If the machine does not sleep, press <kbd>N</kbd> to leave this part out.</p>`,
    "low",
  );
  // A scripted run passes this panel by N, which leaves the part out: it never asks the
  // machine to sleep.
  const k = await key(["s", "n"], "n");
  if (k === "n") {
    line("sleep", { slept: 0, before_ok: before });
    await flush();
    return;
  }
  clearContextSeen();
  await flush();
  let refused = "";
  const leave = "<p>If the machine does not go to sleep, press <kbd>N</kbd> to leave this part out.</p>";
  show(title, `<p>Going to sleep.</p>${leave}`, "low");
  invoke("sleep_machine").catch((error) => {
    refused = String(error);
    show(
      title,
      `<p>The harness could not put the machine to sleep (${refused}). Put it to sleep yourself
       from the Apple menu, wait about ten seconds, and wake it.</p>${leave}`,
      "low",
    );
  });
  let left = false;
  key(["n"]).then(() => {
    left = true;
  });
  // The page's clock stops while the machine sleeps: a pause longer than SLEEP_GAP_MS is the
  // sleep, seen by this loop or by an event of the context, whichever comes first.
  watch.on = true;
  watch.last = Date.now();
  watch.gap = 0;
  watch.wokeAt = null;
  while (watch.wokeAt === null && !left) {
    await wait(200);
    tick();
  }
  watch.on = false;
  const gap = watch.gap;
  if (watch.wokeAt === null) {
    line("sleep", { slept: 0, before_ok: before, refused: refused ? 1 : 0 });
    await flush();
    return;
  }
  // Awake once the page is shown again and the web view gives it a frame.
  await nextFrame();
  const woke = performance.now();
  show(title, "<p>Welcome back. Nothing to do: wait a few seconds.</p>", "low");
  await wait(RESTORE_WAIT_MS);
  await atlasBack;
  part = "sleep-after";
  const lost = contextSeen.lost > 0 || (scene.gl ? scene.gl.isContextLost() : true) ? 1 : 0;
  const restored = contextSeen.restored > 0 && !scene.gl.isContextLost() ? 1 : 0;
  let renewed = 0;
  let renewedOk = 0;
  let noContext = 0;
  if (lost && !restored) {
    renewed = 1;
    const had = await renew();
    if (!had) noContext = 1;
    await nextFrame();
    renewedOk = had ? knownSquare() : 0;
  }
  await nextFrame();
  const pixelOk = noContext ? 0 : knownSquare();
  line("sleep", {
    slept: 1,
    gap_ms: gap,
    before_ok: before,
    wait_ms: performance.now() - woke,
    refused: refused ? 1 : 0,
    ...(noContext ? { ink_small: 0, ink_large: 0 } : inkFields()),
  });
  await flush();
  if (!noContext) await leg("wake", WAKE_S, farPath, { screen });
  const sheetBack = await question(
    "sheet-back",
    title,
    "<p>When the screen came back, was the sheet there, drawn as it was before the sleep?</p>",
  );
  const lockScreen = await question(
    null,
    title,
    "<p>Did the lock screen come between, asking for your password or your finger before the harness showed again?</p>",
  );
  line("context", {
    lost,
    restored,
    renewed,
    renewed_ok: renewedOk,
    pixel_ok: pixelOk,
    lock_screen: lockScreen,
    no_context: noContext,
  });
  await flush();
  return sheetBack;
}

// ---------------------------------------------------------------- the session

/**
 * What the introduction says of the power source and Low Power Mode, as the harness read
 * them at its start (src/power.rs): nothing where both are as the sheet asks.
 */
function powerNote(power) {
  const said = [];
  if (power.source === "battery") {
    said.push("The laptop is running on its battery. Plug in its power adapter.");
  } else if (power.source !== "ac") {
    said.push("The harness could not read whether the laptop is on mains power. Check that its power adapter is plugged in.");
  }
  if (power.low_power === "1") {
    said.push("Low Power Mode is on. Turn it off in System Settings, under Battery, by setting Low Power Mode to Never.");
  } else if (power.low_power !== "0") {
    said.push("The harness could not read whether Low Power Mode is on. Check in System Settings, under Battery, that Low Power Mode is set to Never.");
  }
  if (said.length === 0) return "";
  return `<p class="warn">${said.join(" ")} Then close the harness with <kbd>Command</kbd> and
    <kbd>Q</kbd> and start it again. You may also go on as it is: the log keeps what the harness
    read, beside the results.</p>`;
}

/**
 * A session, the owner's or a scripted run's. A scripted run makes every part that needs no
 * person, in legs of a few seconds; it shows each panel of the owner's session that a key
 * passes (the introduction, the two questions, the first panel of the sleep part and the
 * last) for a moment and passes it through the same function as the key, the sleep part by
 * its N; it makes no half minute, writes no answer, tries the page's ways back from a lost
 * context, and ends by itself. Its plan is the window's, so it never goes to full screen.
 */
async function session() {
  const { scripted, screen } = plan;
  const legS = scripted ? SCRIPTED_LEG_S : LEG_S;
  const before = scripted ? 300 : 3000;
  const parts = plan.again ? 7 : 6;
  const title = (n, what) => `Part ${n} of ${parts}: ${what}`;
  if (plan.sleep) {
    // `--sleep` (P11): the sleep part alone, as the key S below gives it, from one command.
    show(
      "F.6: the sleep part alone",
      `<p>This session measures one part of the map's test alone: whether the drawing comes back
       after the machine sleeps. It takes about two minutes.</p>
       ${powerNote(plan.power)}
       <p>Press <kbd>Return</kbd> to begin.</p>`,
    );
    await key(["Enter"], "Enter");
    if (screen === "full") {
      await invoke("set_full", { on: true });
      await settle();
    }
    await sleepAlone();
    return;
  }
  show(
    "F.6: the map at full size",
    `<p>This session measures whether the map of file 08 can be drawn at full size on this
     machine: 60,000 tiles as squares, about 1,600 with their characters, the atlas of
     characters in one texture, whether the characters hold steady while the sheet moves, the
     drawing after the machine sleeps, and the reply that holds every tile. It takes about
     ${plan.again ? "sixteen" : "fourteen"} minutes, in ${parts} parts.
     Most of it needs nothing but waiting; the page says when it needs you.</p>
     <p>Before you begin: the laptop on mains power with Low Power Mode off, on its own
     display, other applications closed, and nothing of the build running.</p>
     ${powerNote(plan.power)}
     ${
       screen === "full"
         ? "<p>The screen cannot show the drawing area of 1,400 by 900 points under its menu bar, so the window goes to full screen for the whole session.</p>"
         : "<p>The legs are drawn in this window, and then made again at full screen.</p>"
     }
     <p>Press <kbd>Return</kbd> to begin.</p>
     <p>Only where the sleep part of an earlier session went wrong: press <kbd>S</kbd> instead,
     to go straight to the sleep part. It takes about two minutes and measures that part alone.</p>`,
  );
  const begin = await key(["Enter", "s"], "Enter");
  if (screen === "full") {
    await invoke("set_full", { on: true });
    await settle();
  }
  if (begin === "s") {
    await sleepAlone();
    return;
  }

  part = "replies";
  tell("asking for the sheet");
  show(title(1, "the sheet asked for"), "<p>Nothing to do: wait about ten seconds.</p>");
  await painted();
  await replies();
  await makeScene();

  part = "statement-1";
  show(
    title(2, "the whole sheet as squares"),
    "<p>Nothing to do for forty seconds: the page moves the map by itself. Then it asks for you.</p>",
  );
  await wait(before);
  for (const [name, path] of statementOne) await leg(name, legS, path, { screen });
  if (!scripted) {
    await ownerLeg("owner-far", { x: 0, y: 0, cell: fitCell() }, fitCell() / 2, LOD_CHAR_PX - 0.1, screen);
  }
  await question(
    "stutter-far",
    title(2, "the whole sheet as squares"),
    "<p>Did the drawing stutter at any time in this part, while the page moved the map or while you did?</p>",
  );

  part = "atlas";
  tell("drawing the atlas");
  show(title(3, "the atlas of characters"), "<p>Nothing to do: wait while the characters are drawn, up to a minute.</p>");
  await atlasPart();

  part = "statement-2";
  show(
    title(4, "the tiles with their characters"),
    "<p>Nothing to do for a minute: the page moves the map by itself. Then it asks for you.</p>",
  );
  await wait(before);
  for (const [name, path, about] of statementTwo) await leg(name, legS, path, { screen, about });
  if (!scripted) {
    await ownerLeg("owner-near", { x: 0, y: 0, cell: 40 }, OWNER_NEAR_MIN_PX, OWNER_NEAR_MAX_PX, screen);
  }
  await question(
    "stutter-near",
    title(4, "the tiles with their characters"),
    "<p>Did the drawing stutter at any time in this part, while the page moved the map or while you did?</p>",
  );

  let n = 5;
  if (plan.again) {
    part = "again";
    show(
      title(n, "the same at full screen"),
      "<p>Nothing to do for about two minutes: the window goes to full screen and the page moves the map again.</p>",
    );
    await wait(2000);
    await invoke("set_full", { on: true });
    await settle();
    for (const [name, path, about] of [...statementOne, ...statementTwo]) {
      await leg(name, LEG_S, path, { screen: "full", again: true, about });
    }
    await invoke("set_full", { on: false });
    await settle();
    n += 1;
  }

  await steadyPart(title(n, "characters held still and drifting"));
  n += 1;

  if (scripted) await trials();
  await sleepPart(title(n, "sleep"), screen);
  await done();
}

/**
 * The sleep part alone, from the introduction's key S, so that a sleep that went wrong does
 * not cost the owner the whole session again. It needs only the sheet, asked for once and
 * written into no `reply` line, and the scene, with no atlas. Its session holds statement 4
 * alone; the reckoning is run on each session for the statements it holds.
 */
async function sleepAlone() {
  const title = (n, what) => `Part ${n} of 2: ${what}`;
  // The form lists this line, and the reckoning adds a sentence to the note of statement 4:
  // this session is the sleep part alone.
  line("alone", { part: "sleep" });
  part = "replies";
  tell("asking for the sheet once, for the sleep part alone");
  show(title(1, "the sheet asked for"), "<p>Nothing to do: wait a few seconds.</p>");
  await painted();
  sheet = (await ask("json")).sheet;
  await makeScene();
  await sleepPart(title(2, "sleep"), plan.screen);
  await done();
}

/**
 * The last panel: where the log is, in text that can be copied, and that the lead works out
 * the results (P11): the owner makes no folder and runs no reckoning.
 */
async function done() {
  part = "done";
  show(
    "The session is done",
    `<p>Thank you. The session's log is in this folder:</p>
     <p><code>${plan.session}</code></p>
     <p>Make no folder and run no reckoning: tell the lead that the session is done, and the
     lead works out the results. The terminal that started the harness shows the same folder as
     its last line once the harness has closed, and the text of this box can be selected and
     copied with <kbd>Command</kbd> and <kbd>C</kbd>.</p>
     <p>Press <kbd>Return</kbd> to close the harness.</p>`,
    "middle",
    true,
  );
  await key(["Enter"], "Enter");
  await flush();
  if (!plan.scripted) await invoke("set_full", { on: false }).catch(() => {});
  await invoke("finish", { code: 0 });
}

let failing = false;

async function failed(error) {
  if (failing) return;
  failing = true;
  const text = error && error.stack ? `${error}` : String(error);
  line("error", { part, text });
  await flush().catch(() => {});
  await tell(`error in ${part}: ${text}`);
  if (plan && plan.scripted) {
    await invoke("finish", { code: 1 });
  } else {
    show("Something went wrong", `<p>${text}</p><p>Close the window; the log keeps what was measured.</p>`);
  }
}

window.addEventListener("error", (event) => failed(event.error ?? event.message));
window.addEventListener("unhandledrejection", (event) => failed(event.reason));

/**
 * The precision that the web view gives a fragment shader's `mediump` and `highp` floats, from
 * a small context of its own, which is let go at once.
 */
function shaderPrecision() {
  const probe = document.createElement("canvas");
  probe.width = 1;
  probe.height = 1;
  const gl = probe.getContext("webgl2");
  if (!gl) return { mediump_range: 0, mediump_bits: 0, highp_range: 0, highp_bits: 0 };
  const medium = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.MEDIUM_FLOAT);
  const high = gl.getShaderPrecisionFormat(gl.FRAGMENT_SHADER, gl.HIGH_FLOAT);
  gl.getExtension("WEBGL_lose_context")?.loseContext();
  return {
    mediump_range: medium.rangeMax,
    mediump_bits: medium.precision,
    highp_range: high.rangeMax,
    highp_bits: high.precision,
  };
}

/**
 * P10, written once at the start of every session: the screen in points beside the pixel
 * ratio and the panel's own size in pixels, which the application read as it started (0 where
 * it could not), and the shader's precision.
 */
async function startLines() {
  line("display", {
    screen_width: window.screen.width,
    screen_height: window.screen.height,
    ratio: window.devicePixelRatio,
    panel_width: plan.panel_width,
    panel_height: plan.panel_height,
  });
  line("precision", shaderPrecision());
  await flush();
}

async function main() {
  plan = await invoke("harness_plan", { width: window.innerWidth, height: window.innerHeight });
  await startLines();
  if (!PIXI || !PIXI.Application) {
    throw new Error("PixiJS is not on the page: run the sheet's set-up command, then build again");
  }
  await session();
}

main().catch(failed);
