// The harness's page. It leads a session through its parts in order, draws the sheets of file
// 08 as design C2 has them, moves the camera along the legs, and writes the log in the form of
// harness/F.6/SESSION.md (round 5a).
//
// The start (the plan of round five, section 2, part 0): the start lines, the trial of the
// scene's means, the face and the atlas, the replies of `mid` and `full`, the scenes of the
// three sheets built and drawn once, and the leg `shader-check`. Then the legs that run by
// themselves: speed (`far-60k`, `pinch-60k`, `most-13k`, `most-60k`, `most-wide`) and
// steadiness (`slide-far`, `slide-read`, `slide-near`, `pinch-steps`). A scripted run
// (`--scripted`) makes them with legs of a few seconds, passes each panel by itself, writes no
// answer, and ends by itself. It never goes to full screen and never puts the machine to sleep.

import { reading } from "./count.js";
import { invoke, line, raw, flush, num } from "./log.js";
import { ask, sameSheet } from "./reply.js";
import { makeApplication, readPixel, channelDiff, channels, strength, PAPER, BLANK } from "./draw.js";
import { Atlas } from "./atlas.js";
import { drawPictures, pictureSource } from "./marks.js";
import { Scene, P_NEAR, SQUARES_PX, SLID_KINDS } from "./scene.js";
import { frameUniforms } from "./batch.js";
import { runTrials, aimAt } from "./trial.js";

const PIXI = window.PIXI;

/** The legs' lengths, in seconds. */
const LEG_S = 20;
const SCRIPTED_LEG_S = 3;
const OWNER_S = 30;
/** The leg `wake`, of the sleep part. */
const WAKE_S = 10;
/** How long a scripted run shows a panel before it passes it. */
const PANEL_MS = 1500;
const REPLIES = 10;
/**
 * The room that unit F.1's page leaves above and beneath its stage, in points: 900 less the
 * 657 points F.1 measured its stage's height at on this laptop's screen at full screen. The
 * stage here is as large as file 07 section 4.1 allows in what is left of the window's height,
 * so that it takes F.1's size on the same screen.
 */
const ROOM_OUTSIDE = 243;
/** The stage's distance from the window's top, in points. */
const STAGE_TOP = 12;
/** The stage of the counts of file 08 section 4.7, on which `most-wide` is drawn, in px. */
const COUNTS_STAGE = { width: 1400, height: 813 };
/** File 08 section 4.16's starting values, which the reading part of round 5a may change. */
const STARTING = { readLow: 6, readHigh: 8, height: 0.92, unmet: 0.5 };
/** `zoom_step`, and `p_most` over the lower end of `read_px` (the plan's section 3). */
const ZOOM_STEP = 1.5;
const MOST_OVER_LOW = 1.01;
/** A frame of a leg kept for its `cover` line, one in this many. */
const COVER_EVERY = 30;
/** The `slid` reads: the first at or after this time in a leg, then one in this many frames. */
const SLID_FROM_MS = 1000;
const SLID_EVERY = 60;
/** The side of a `slid` read, and its bound, in device px and levels. */
const SLID_SIDE = 8;
const SLID_NEAR = 3;
/** The frames of each read of `shader-check`; the last of them is read. */
const SHADER_FRAMES = 3;

const element = (id) => document.getElementById(id);
let canvas = element("stage");
let plan = null;
let app = null;
let part = "start";
/** The stage in force: `{ kind, width, height, left, top }`, in px. */
const stage = { kind: "file07", width: 0, height: 0, left: 0, top: 0 };
/** The values in force: the ends of `read_px`, the height of a character and `unmet_ink`. */
const values = { ...STARTING };
/** The face the atlas is drawn in. */
let family = "";
let means = "texture";
let atlas = null;
let pictures = null;
let frame = null;
/** The scenes of the three sheets, and the replies and states they were built from. */
const scenes = {};
const replies = {};
const states = {};
/**
 * The events of the context since `contextSeen` was last cleared: how many losses and
 * restorations, and the moment of the last loss.
 */
const contextSeen = { lost: 0, restored: 0, lostAt: null };

function clearContextSeen() {
  contextSeen.lost = 0;
  contextSeen.restored = 0;
  contextSeen.lostAt = null;
}

// ---------------------------------------------------------------- the page's furniture

function tell(text) {
  return invoke("note", { text }).catch(() => {});
}

/**
 * Shows the panel with `title` and `html`: in the middle of the window, or `low` on it so that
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

/** The band beneath the stage: what the page says while a leg runs. */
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
 * A key as the page names it, from its place on the keyboard (`KeyboardEvent.code`): a letter
 * or a digit in lower case, the sign on the key for `[`, `]`, `;`, `'`, `=` and `-`, and
 * `Enter` and `Escape` by name.
 */
const SIGNS = { BracketLeft: "[", BracketRight: "]", Semicolon: ";", Quote: "'", Equal: "=", Minus: "-" };
function keyOf(code) {
  if (code === "Enter" || code === "NumpadEnter") return "Enter";
  if (code === "Escape") return "Escape";
  if (/^Key[A-Z]$/.test(code)) return code.slice(3).toLowerCase();
  if (/^Digit\d$/.test(code)) return code.slice(5);
  return SIGNS[code] ?? null;
}
function codeOf(key) {
  if (key === "Enter" || key === "Escape") return key;
  if (/^[a-z]$/.test(key)) return `Key${key.toUpperCase()}`;
  if (/^\d$/.test(key)) return `Digit${key}`;
  return Object.keys(SIGNS).find((code) => SIGNS[code] === key) ?? key;
}

/**
 * Waits for one of `keys` (as `keyOf` names them) and returns it. A scripted run shows the
 * panel for PANEL_MS and then passes it by `scripted`, a key sent to this same listener as a
 * key pressed in the window is, and says so on the terminal and in a `panel` line. A panel
 * given no such key is never shown in a scripted run.
 */
function key(keys, scripted = null) {
  return new Promise((resolve) => {
    const on = (event) => {
      // A key held with Command, Control or Option, as Command-C to copy, answers no panel.
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      const k = keyOf(event.code);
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
        window.dispatchEvent(new KeyboardEvent("keydown", { code: codeOf(scripted), key: scripted }));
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
  if (app) layoutStage(stage.kind);
}

window.addEventListener("resize", () => {
  if (app) layoutStage(stage.kind);
});

// ---------------------------------------------------------------- the stage

/**
 * Lays the stage out in the window and writes its `stage` line where it changed. `file07`:
 * the stage of file 07 section 4.1, at the trackpad's proportions, `stage_width` of the
 * window's width or as much as its height allows, centred, with the band beneath it.
 * `counts`: the stage of 1,400 by 813 px of file 08 section 4.7. The stage is a whole number of
 * device px on each side, and stands on a whole device px.
 */
function layoutStage(kind) {
  const ratio = window.devicePixelRatio;
  const W = window.innerWidth;
  const H = window.innerHeight;
  let width;
  let height;
  if (kind === "counts") {
    ({ width, height } = COUNTS_STAGE);
  } else {
    const proportion = plan.pad_width_mm / plan.pad_height_mm;
    width = Math.min(plan.stage_width * W, Math.max(0, H - ROOM_OUTSIDE) * proportion);
    width = Math.floor(width * ratio) / ratio;
    height = Math.floor((width / proportion) * ratio) / ratio;
  }
  const left = Math.round(((W - width) / 2) * ratio) / ratio;
  const top = kind === "counts" ? 0 : STAGE_TOP;
  const changed =
    stage.kind !== kind || stage.width !== width || stage.height !== height || stage.left !== left || stage.top !== top;
  Object.assign(stage, { kind, width, height, left, top });
  canvas.style.left = `${left}px`;
  canvas.style.top = `${top}px`;
  app.renderer.resize(width, height);
  const band = element("note");
  band.style.left = `${Math.max(left, 0)}px`;
  band.style.top = `${top + height + 8}px`;
  band.style.maxWidth = `${Math.max(width, 320) - 22}px`;
  if (changed) {
    line("stage", {
      kind,
      width,
      height,
      ratio,
      window_width: W,
      window_height: H,
      whole: left >= 0 && top + height <= H && width <= W ? 1 : 0,
    });
  }
}

// ---------------------------------------------------------------- the owner's hands

/** The camera of an owner's leg, moved by two fingers on the trackpad. */
const hands = { on: false, camera: null, min: 0, max: 0, slides: 0, pinches: 0, gesture: null, scene: null };

/** A pinch to `p` about a point of the window (`sx`, `sy`, in px). */
function zoomAt(p, sx, sy) {
  const c = hands.camera;
  const next = Math.min(hands.max, Math.max(hands.min, p));
  const px = Number.isFinite(sx) ? sx - stage.left - stage.width / 2 : 0;
  const py = Number.isFinite(sy) ? sy - stage.top - stage.height / 2 : 0;
  // The point of the sheet under the fingers stays under them.
  c.cx += px / c.p - px / next;
  c.cy += py / c.p - py / next;
  c.p = next;
  holdOnSheet();
}

/** The stage's centre is kept on the sheet. */
function holdOnSheet() {
  const s = hands.scene;
  const c = hands.camera;
  c.cx = Math.min(s.reachX, Math.max(-s.reachX, c.cx));
  c.cy = Math.min(s.reachY, Math.max(-s.reachY, c.cy));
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
      zoomAt(hands.camera.p * Math.exp(-event.deltaY * 0.01), event.clientX, event.clientY);
    } else {
      hands.slides += 1;
      hands.camera.cx += event.deltaX / hands.camera.p;
      hands.camera.cy += event.deltaY / hands.camera.p;
      holdOnSheet();
    }
  },
  { passive: false },
);
window.addEventListener("gesturestart", (event) => {
  event.preventDefault();
  if (hands.on) hands.gesture = { p: hands.camera.p };
});
window.addEventListener("gesturechange", (event) => {
  event.preventDefault();
  if (!hands.on || !hands.gesture) return;
  hands.pinches += 1;
  zoomAt(hands.gesture.p * event.scale, event.clientX, event.clientY);
});
window.addEventListener("gestureend", (event) => {
  event.preventDefault();
  hands.gesture = null;
});
// The keys `=` and `-` bring the sheet nearer and further by `zoom_step` (file 08 section 4.8).
window.addEventListener("keydown", (event) => {
  if (!hands.on || event.metaKey || event.ctrlKey || event.altKey) return;
  const k = keyOf(event.code);
  if (k === "=") zoomAt(hands.camera.p * ZOOM_STEP);
  else if (k === "-") zoomAt(hands.camera.p / ZOOM_STEP);
});

// ---------------------------------------------------------------- the owner's eye

/**
 * The leg that runs, for the owner's eye and the reading part's `set` lines: its name, the
 * moment of its first frame (as the web view's frames give it) and the camera of its last
 * frame. Null where none runs.
 */
let running = null;

/** The time since the first frame of the leg that runs, as a `frame` line's `at` counts it. */
const sinceLegBegan = () => (running && running.start !== null ? performance.now() - running.start : 0);

/**
 * The owner's eye: while a leg runs, the key F writes a `seen` line of the kind flicker and the
 * key G one of the kind late, with the leg, the moment, `p` and the point at the stage's
 * centre, one line a press. A listener of its own, outside the leg's frames: it only keeps the
 * line, which is sent with the leg's lines after the leg, so a press costs a frame nothing.
 */
window.addEventListener("keydown", (event) => {
  if (!running || running.camera === null) return;
  if (event.metaKey || event.ctrlKey || event.altKey || event.repeat) return;
  const k = keyOf(event.code);
  const what = k === "f" ? "flicker" : k === "g" ? "late" : null;
  if (!what) return;
  const c = running.camera;
  line("seen", { what, leg: running.name, at: sinceLegBegan(), p: c.p, cx: c.cx, cy: c.cy });
});

// ---------------------------------------------------------------- the legs

/** From 0 to 1 and back to 0 over the leg, smoothly. */
const there = (u) => (1 - Math.cos(2 * Math.PI * u)) / 2;

/** The whole sheet's size of file 08 section 4.7, on the stage in force. */
function wholeP(scene) {
  return Math.min(stage.width / 2 / (scene.reachX + 1), stage.height / 2 / (scene.reachY + 1));
}

/** The furthest view of 4.7: the whole sheet's size, or `p_far` where that is further out. */
function furthestP(scene, v = values) {
  const pFar = (v.readLow * 2) / 3;
  return Math.min(wholeP(scene), pFar);
}

/** Puts a scene on the stage, alone. */
function activate(scene) {
  for (const other of Object.values(scenes)) {
    if (other !== scene && other.view.parent) app.stage.removeChild(other.view);
  }
  if (!scene.view.parent) app.stage.addChild(scene.view);
}

/** The pixels of a square of `n` device px of the frame just drawn, its upper left at (x0, y0). */
function readDevice(x0, y0, n) {
  const gl = app.renderer.gl;
  const out = new Uint8Array(n * n * 4);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.readPixels(x0, gl.drawingBufferHeight - y0 - n, n, n, gl.RGBA, gl.UNSIGNED_BYTE, out);
  app.renderer.resetState();
  return out;
}

/**
 * The `slid` reads of a slide leg (the form's `slid` line): squares of SLID_SIDE device px,
 * one centred on a thing of each kind near the stage's centre that the leg draws, read again
 * SLID_EVERY frames later where the slide has moved it, and compared.
 */
function slidReader(scene, kinds) {
  const ratio = window.devicePixelRatio;
  const points = Object.fromEntries(kinds.map((kind) => [kind, scene.slidPoints(kind)]));
  const kept = new Map();
  const half = SLID_SIDE / 2;
  /** Whether a square at (x0, y0) stays on the stage for the frames until the next read. */
  const stays = (x0, y0) => {
    const W = Math.round(stage.width * ratio);
    const H = Math.round(stage.height * ratio);
    const across = 2 * SLID_EVERY + 2;
    const down = SLID_EVERY + 2;
    return x0 - across >= 0 && x0 + SLID_SIDE + across <= W && y0 - down >= 0 && y0 + SLID_SIDE + down <= H;
  };
  /**
   * The thing of a kind nearest the stage's centre whose square stays on the stage; of the
   * marks, only one drawn, with a strength over 0.
   */
  const pick = (kind, camera) => {
    const list = points[kind];
    let best = null;
    let bestD = Infinity;
    for (let k = 0; k < list.length; k += 2) {
      if (kind === "mark" && !(scene.drawnMarks[k / 2] > 0)) continue;
      const sx = (stage.width / 2 + (list[k] - camera.cx) * camera.p) * ratio;
      const sy = (stage.height / 2 + (list[k + 1] - camera.cy) * camera.p) * ratio;
      const x0 = Math.round(sx) - half;
      const y0 = Math.round(sy) - half;
      const d = (sx - (stage.width * ratio) / 2) ** 2 + (sy - (stage.height * ratio) / 2) ** 2;
      if (d < bestD && stays(x0, y0)) {
        bestD = d;
        best = { x0, y0 };
      }
    }
    return best;
  };
  return (at, camera) => {
    for (const kind of kinds) {
      const before = kept.get(kind);
      if (before) {
        // How far the slide has moved the sheet since the read before, in device px: a whole
        // number, since each frame moves it by one.
        const dx = Math.round((before.cx - camera.cx) * camera.p * ratio);
        const dy = Math.round((before.cy - camera.cy) * camera.p * ratio);
        const x0 = before.x0 + dx;
        const y0 = before.y0 + dy;
        const now = readDevice(x0, y0, SLID_SIDE);
        let most = 0;
        for (let i = 0; i < now.length; i++) most = Math.max(most, Math.abs(now[i] - before.pixels[i]));
        line("slid", { at, what: kind, moved: Math.abs(dx), diff_max: most, ok: most <= SLID_NEAR ? 1 : 0 });
        if (stays(x0, y0)) {
          kept.set(kind, { x0, y0, cx: camera.cx, cy: camera.cy, pixels: now });
          continue;
        }
      }
      // A square about to leave the stage is replaced by another, whose first read writes no line.
      const chosen = pick(kind, camera);
      if (chosen) {
        kept.set(kind, { ...chosen, cx: camera.cx, cy: camera.cy, pixels: readDevice(chosen.x0, chosen.y0, SLID_SIDE) });
      } else {
        kept.delete(kind);
      }
    }
  };
}

/**
 * Runs one leg: its `leg` line, then a `frame` line for each frame the web view gives after
 * the first, the camera set by `path(k, at)` for the frame `k` at `at` ms since the leg's first
 * frame, until `path` gives null or `secs` have passed; every 30th frame kept for a `cover`
 * line, and the `slid` reads of a slide leg. `scene` is the scene drawn, or a function that
 * gives it for each frame, as in the reading part, where the key Q changes the sheet.
 * `after(k, at, camera)` runs after a frame is drawn, for a leg's own reads. `v` holds the
 * values in force, or is a function that gives them for each frame, as in `shader-check`.
 * `band(camera)`, where given, is the band's text for each frame; otherwise the band counts the
 * seconds left. The lines are sent after the leg.
 */
async function leg(name, scene, { secs, path, pFrom, pTo, v = values, hand = false, slid = null, after = null, about = "", band = null }) {
  hide();
  const ratio = window.devicePixelRatio;
  const valuesOf = typeof v === "function" ? v : () => v;
  const sceneOf = typeof scene === "function" ? scene : () => scene;
  const first = valuesOf();
  let current = sceneOf();
  line("leg", {
    name,
    sheet: current.name,
    hand: hand ? 1 : 0,
    read_low: first.readLow,
    read_high: first.readHigh,
    height: first.height,
    unmet: first.unmet,
    p_from: pFrom,
    p_to: pTo,
    secs,
  });
  await flush();
  tell(`leg ${name}`);
  activate(current);
  current.restartMarks();
  const total = secs * 1000;
  const kept = [];
  const reads = slid ? slidReader(current, slid) : null;
  let nextRead = null;
  let shown = null;
  running = { name, start: null, camera: null };
  await new Promise((resolve, reject) => {
    let k = 0;
    let start = null;
    let before = 0;
    let last = reading();
    const step = (now) => {
      try {
        const began = performance.now();
        if (start === null) {
          start = now;
          before = now;
          running.start = now;
        }
        const at = now - start;
        const camera = path(k, at);
        if (camera === null) {
          resolve();
          return;
        }
        const chosen = sceneOf();
        if (chosen !== current) {
          current = chosen;
          activate(current);
          current.restartMarks();
        }
        running.camera = camera;
        const m = current.prepare(camera, valuesOf(), stage, ratio);
        app.render();
        const counted = reading();
        const scriptMs = performance.now() - began;
        const st = current.strengths;
        const d = current.drawn;
        if (k > 0) {
          raw(
            `frame at=${num(at)} ms=${num(now - before)} p=${num(camera.p)} cx=${num(camera.cx)} cy=${num(camera.cy)} calls=${counted.calls - last.calls} plates=${d.plates} chars=${d.chars} squares=${d.squares} stitches=${d.stitches} signs=${d.signs} marks=${d.marks} uploads=${counted.uploads - last.uploads} script_ms=${num(scriptMs)} sr=${num(st.sr)} sm=${num(st.sm)} sq=${num(st.sq)} mk=${num(m.mk)} mkd=${num(m.mkd)} mk_on=${m.mkOn} mk_mid=${m.mkMid}`,
          );
        }
        if (k % COVER_EVERY === 0) {
          kept.push({ scene: current, at, camera: { ...camera }, runs: current.keepRuns(), sr: st.sr, sq: st.sq });
        }
        if (reads) {
          if (nextRead === null && at >= SLID_FROM_MS) nextRead = k;
          if (k === nextRead) {
            reads(at, camera);
            nextRead = k + SLID_EVERY;
          }
        }
        if (after) after(k, at, camera);
        last = reading();
        before = now;
        const text = band
          ? band(camera)
          : secs > 0
            ? `${about || "Nothing to do: the page moves the map."} ${name}, ${Math.max(Math.ceil((total - at) / 1000), 0)} s left.`
            : null;
        if (text !== null && text !== shown) {
          shown = text;
          note(text);
        }
        k += 1;
        if (secs > 0 && at >= total) resolve();
        else requestAnimationFrame(step);
      } catch (error) {
        reject(error);
      }
    };
    requestAnimationFrame(step);
  });
  running = null;
  note("");
  for (const each of kept) line("cover", { at: each.at, p: each.camera.p, ...each.scene.cover(each, stage) });
  await flush();
}

/** The legs' length, by the session. */
const legSecs = () => (plan.scripted ? SCRIPTED_LEG_S : LEG_S);

/** `far-60k`: `full` at its furthest view, slid round a circle a quarter of the stage across. */
async function far60k() {
  const scene = scenes.full;
  const p = furthestP(scene);
  const secs = legSecs();
  const r = stage.width / 8 / p;
  await leg("far-60k", scene, {
    secs,
    pFrom: p,
    pTo: p,
    path: (k, at) => {
      const a = (2 * Math.PI * at) / (secs * 1000);
      return { cx: r * Math.cos(a), cy: r * Math.sin(a), p };
    },
  });
}

/** `pinch-60k`: `full` from its furthest view to `p_near` and back, about the middle. */
async function pinch60k() {
  const scene = scenes.full;
  const from = furthestP(scene);
  const secs = legSecs();
  await leg("pinch-60k", scene, {
    secs,
    pFrom: from,
    pTo: P_NEAR,
    path: (k, at) => ({ cx: 0, cy: 0, p: from * (P_NEAR / from) ** there(Math.min(at / (secs * 1000), 1)) }),
  });
}

/** `most-13k` and `most-60k`: at `p_most`, slid across the middle and back. */
async function most(name, scene) {
  const p = values.readLow * MOST_OVER_LOW;
  const secs = legSecs();
  const a = stage.width / 4 / p;
  await leg(name, scene, {
    secs,
    pFrom: p,
    pTo: p,
    path: (k, at) => ({ cx: a * Math.sin((2 * Math.PI * at) / (secs * 1000)), cy: 0, p }),
  });
}

/**
 * `most-wide`: `mid` on the stage of 1,400 by 813 px, with `read_px` at 4.16's starting 6 to 8,
 * at 7 px to a unit, still at the middle for its first second, then round a circle a tenth of
 * the stage across that begins at the middle.
 */
async function mostWide() {
  layoutStage("counts");
  await flush();
  const scene = scenes.mid;
  const p = 7;
  const secs = legSecs();
  const r = stage.width / 20 / p;
  const v = { ...values, readLow: STARTING.readLow, readHigh: STARTING.readHigh };
  await leg("most-wide", scene, {
    secs,
    pFrom: p,
    pTo: p,
    v,
    path: (k, at) => {
      if (at < 1000) return { cx: 0, cy: 0, p };
      const a = (2 * Math.PI * (at - 1000)) / Math.max(1, secs * 1000 - 1000);
      return { cx: r - r * Math.cos(a), cy: r * Math.sin(a), p };
    },
  });
  layoutStage("file07");
  await flush();
}

/**
 * A slide leg on `mid` at `p`: the sheet slid 2 device px across and 1 down in every frame,
 * begun half its path before the sheet's middle so that the middle passes the stage's centre
 * midway, and turned back where the sheet's edge would reach the stage's centre.
 */
async function slide(name, p, kinds) {
  const scene = scenes.mid;
  const secs = legSecs();
  const ratio = window.devicePixelRatio;
  const dx = 2 / (ratio * p);
  const dy = 1 / (ratio * p);
  const frames = secs * 60;
  const at0 = { x: -(frames / 2) * dx, y: -(frames / 2) * dy };
  let sx = 1;
  let sy = 1;
  let nx = 0;
  let ny = 0;
  await leg(name, scene, {
    secs,
    pFrom: p,
    pTo: p,
    slid: kinds,
    path: (k) => {
      if (k > 0) {
        if (Math.abs(at0.x + (nx + sx) * dx) > scene.reachX) sx = -sx;
        if (Math.abs(at0.y + (ny + sy) * dy) > scene.reachY) sy = -sy;
        nx += sx;
        ny += sy;
      }
      return { cx: at0.x + nx * dx, cy: at0.y + ny * dy, p };
    },
  });
}

/** The three slide legs, each at a size at which something is half in. */
async function slides() {
  const marksMiddle = ((values.readLow * 2) / 3 + values.readLow) / 2;
  const readMiddle = (values.readLow + values.readHigh) / 2;
  const squaresMiddle = (SQUARES_PX[0] + SQUARES_PX[1]) / 2;
  // The kinds read are those the leg draws: a thing of a kind with no strength is not drawn.
  const drawnAt = (p) =>
    SLID_KINDS.filter((kind) => {
      const sr = strength(values.readLow, values.readHigh, p);
      const sm = 1 - strength((values.readLow * 2) / 3, values.readLow, p);
      const sq = strength(SQUARES_PX[0], SQUARES_PX[1], p);
      return kind === "plate" || (kind === "mark" ? sm > 0 : kind === "square" ? sq > 0 : sr > 0);
    });
  await slide("slide-far", marksMiddle, drawnAt(marksMiddle));
  await slide("slide-read", readMiddle, drawnAt(readMiddle));
  await slide("slide-near", squaresMiddle, drawnAt(squaresMiddle));
}

/** `pinch-steps`: `mid` from its furthest view to `p_near` and back, `p` times or over 1.01 a frame. */
async function pinchSteps() {
  const scene = scenes.mid;
  const from = furthestP(scene);
  let p = from;
  let up = true;
  await leg("pinch-steps", scene, {
    secs: 0,
    pFrom: from,
    pTo: P_NEAR,
    path: (k) => {
      if (k > 0) {
        if (up) {
          p = Math.min(P_NEAR, p * 1.01);
          if (p >= P_NEAR) up = false;
        } else {
          if (p <= from) return null;
          p = Math.max(from, p / 1.01);
        }
      }
      return { cx: 0, cy: 0, p };
    },
  });
}

// ---------------------------------------------------------------- the shader

/**
 * The tile of a one-character word of `mid` in a state (`pick` of its state), with no stitch,
 * nearest the sheet's middle, and where `page` is given, whose character's glyph is on it.
 */
function oneCharacterTile(scene, pick, page = null) {
  const stitched = new Set(scene.stitchTiles);
  const tiles = scene.reply.tiles;
  let best = -1;
  let bestD = Infinity;
  for (let k = 0; k < tiles.length; k++) {
    const t = tiles[k];
    if (t.kind !== "word" || t.slots.length !== 1 || stitched.has(k) || !pick(states.mid.nodes[k])) continue;
    if (page !== null && (scene.tileChars[k].length === 0 || scene.tileChars[k][0] !== page)) continue;
    const d = (t.i + 1) ** 2 + (2 * t.j + 1) ** 2;
    if (d < bestD && d > 9) {
      bestD = d;
      best = k;
    }
  }
  return best;
}

/**
 * The leg `shader-check` (statement 11): on `mid`, still, at each size of the check, a few
 * frames each, the last of which is read back.
 */
async function shaderCheck() {
  const scene = scenes.mid;
  const ratio = window.devicePixelRatio;
  const tiles = scene.reply.tiles;
  const valued = oneCharacterTile(scene, (s) => s.met && s.value !== null && !s.inferred);
  const solid = atlas.solidAt;
  const frontier = oneCharacterTile(scene, (s) => !s.met && s.frontier, solid.page);
  const checks = [];
  if (valued >= 0) {
    const t = tiles[valued];
    const colour = channels(scene.plates[valued].colour);
    checks.push({ what: "corner", p: P_NEAR, u: [t.i + 0.33, 2 * t.j + 0.33], expect: channels(PAPER), near: 3, v: values });
    checks.push({ what: "inside", p: P_NEAR, u: [t.i + 0.45, 2 * t.j + 0.45], expect: colour, near: 3, v: values });
  }
  if (frontier >= 0) {
    const t = tiles[frontier];
    const v = { ...values, readLow: 20, readHigh: 40 };
    const place = scene.charsLaid[solid.page].rank[scene.tileChars[frontier][1]];
    for (const p of [20, 25, 30, 40]) {
      const sr = strength(20, 40, p);
      const level = Math.round(channels(BLANK)[0] * (1 - sr));
      checks.push({ what: `s${p}`, p, u: [t.i + 1, 2 * t.j + 1], expect: [level, level, level], near: 5, v, solid: place });
    }
  }
  // A line that the form does not list: the tiles the check reads.
  line("shader-tiles", { valued: valued >= 0 ? tiles[valued].node : "none", frontier: frontier >= 0 ? tiles[frontier].node : "none" });
  const group = scene.pageGroups[solid.page];
  let current = null;
  await leg("shader-check", scene, {
    secs: 0,
    pFrom: 20,
    pTo: P_NEAR,
    // The values of each check are its own: `read_px` at 20 to 40 for the solid cell's.
    v: () => (current ? current.v : values),
    path: (k) => {
      const index = Math.floor(k / SHADER_FRAMES);
      if (index >= checks.length) return null;
      current = checks[index];
      group.uniforms.uSolid = current.solid ?? -1;
      const aim = aimAt(current.u, current.p, stage, ratio);
      return { cx: aim.cx, cy: aim.cy, p: current.p };
    },
    after: (k) => {
      if (k % SHADER_FRAMES !== SHADER_FRAMES - 1) return;
      const aim = aimAt(current.u, current.p, stage, ratio);
      const got = readPixel(app.renderer, aim.x, aim.y);
      const diff = Math.max(...[0, 1, 2].map((c) => Math.abs(got[c] - current.expect[c])));
      line("shader", {
        what: current.what,
        p: current.p,
        expect: current.expect.join(","),
        got: Array.from(got.subarray(0, 3)).join(","),
        diff,
        ok: diff <= current.near ? 1 : 0,
      });
    },
  });
  group.uniforms.uSolid = -1;
}

// ---------------------------------------------------------------- the start

/**
 * Loads the bundled face from the app's own origin and checks it. Returns the face line's
 * fields and the family to draw with.
 */
async function loadFace() {
  const name = plan.face.name ?? "none";
  const fields = {
    name,
    file: "none",
    bytes: 0,
    sha256: plan.face.sha256 ?? "none",
    glyphs: plan.face.glyphs ?? 0,
    covered: plan.face.covered,
    missing: plan.face.missing,
    loaded: 0,
    stand_in: 0,
  };
  let loaded = false;
  try {
    const response = await fetch("face/ukai-cn.ttf");
    if (response.ok && plan.face.name) {
      const bytes = await response.arrayBuffer();
      fields.file = "ukai-cn.ttf";
      fields.bytes = bytes.byteLength;
      const face = new FontFace(plan.face.name, bytes);
      await face.load();
      document.fonts.add(face);
      loaded = document.fonts.check(`48px "${plan.face.name}"`, "永");
    }
  } catch (error) {
    line("error", { part: "face", text: String(error) });
  }
  if (loaded) {
    fields.loaded = 1;
    return { fields, family: plan.face.name };
  }
  if (plan.scripted) {
    fields.name = "PingFang SC";
    fields.stand_in = 1;
    return { fields, family: "PingFang SC" };
  }
  return { fields, family: null };
}

/** Statement 3: the atlas of every character of the three sheets. */
async function makeAtlas() {
  const gl = app.renderer.gl;
  const ratio = window.devicePixelRatio;
  const maxTexture = gl.getParameter(gl.MAX_TEXTURE_SIZE);
  await painted();
  atlas = new Atlas(PIXI, app.renderer, plan.face.characters, family, ratio, maxTexture);
  const upload = atlas.upload();
  const read = atlas.check();
  line("atlas", {
    max_texture: maxTexture,
    page_side: atlas.sizes.pageSide,
    cell: atlas.sizes.cell,
    glyph_px: atlas.sizes.glyphPx,
    height: 0.92,
    pages: atlas.pages,
    glyphs: atlas.count,
    bytes: atlas.bytes,
    draw_ms: atlas.drawMs,
    upload_ms: upload.ms,
    upload_ok: upload.ok,
    glyph_ok: read.read > 0 && read.exactMost <= 1 ? 1 : 0,
    glyphs_read: read.read,
    mip_ok: read.read > 0 && read.mipDiff <= 4 ? 1 : 0,
    mip_diff: read.mipDiff,
    ratio,
  });
  await flush();
}

/** Statement 5: each of `mid` and `full` asked for ten times as JSON and ten times as bytes. */
async function askReplies() {
  for (const sheet of ["mid", "full"]) {
    let first = null;
    for (const form of ["json", "bytes"]) {
      for (let k = 0; k < REPLIES; k++) {
        const got = await ask(sheet, form);
        if (first === null) first = got.reply;
        line("reply", {
          sheet,
          kind: form === "json" ? "json" : "binary",
          ms: got.ms,
          bytes: got.bytes,
          rust_ms: got.rustMs,
          tiles: got.reply.tiles.length,
          threads: got.reply.threads.length,
          same: sameSheet(first, got.reply),
        });
        await wait(plan.scripted ? 50 : 300);
      }
    }
    replies[sheet] = first;
    await flush();
  }
  replies.day = (await ask("day", "json")).reply;
}

/** Builds the scene of every sheet, sends everything to the graphics chip and draws each once. */
async function makeScenes() {
  const ratio = window.devicePixelRatio;
  for (const sheet of ["day", "mid", "full"]) {
    states[sheet] = await invoke("map_states", { sheet });
    const started = performance.now();
    scenes[sheet] = new Scene(PIXI, { name: sheet, reply: replies[sheet], states: states[sheet], atlas, pictures, frame, means });
    const built = performance.now() - started;
    scenes[sheet].prime(app.renderer);
    activate(scenes[sheet]);
    const scene = scenes[sheet];
    scene.prepare({ cx: 0, cy: 0, p: values.readHigh }, values, stage, ratio);
    app.render();
    scene.prepare({ cx: 0, cy: 0, p: furthestP(scene) }, values, stage, ratio);
    app.render();
    // A line that the form does not list: the scene as built.
    line("scene", {
      sheet,
      tiles: scene.count,
      chars: scene.charsLaid.reduce((sum, c) => sum + c.squares.order.length, 0),
      squares: scene.squaresLaid.squares.order.length,
      stitches: scene.stitchesLaid.squares.order.length,
      signs: scene.signsLaid.squares.order.length,
      marks: scene.marks.length,
      whole_p: wholeP(scene),
      build_ms: built,
      means,
    });
    await flush();
    await nextFrame();
  }
}

/** Makes the application on the page's canvas, and listens to the events of its context. */
async function makeApp() {
  app = await makeApplication(PIXI, canvas, 320, 200);
  frame = frameUniforms(PIXI);
  canvas.addEventListener("webglcontextlost", (event) => {
    if (event.target !== canvas) return;
    contextSeen.lost += 1;
    contextSeen.lostAt = performance.now();
    line("context-event", { kind: "lost", part });
  });
  canvas.addEventListener("webglcontextrestored", (event) => {
    if (event.target !== canvas) return;
    contextSeen.restored += 1;
    line("context-event", { kind: "restored", part });
  });
  const gl = app.renderer.gl;
  // A line that the form does not list: the renderer the drawing had.
  line("renderer", {
    webgl: gl instanceof WebGL2RenderingContext ? 2 : 1,
    max_texture: gl.getParameter(gl.MAX_TEXTURE_SIZE),
  });
}

/** Waits for an event of the context (`lost` or `restored`), for at most `ms`: 1 where it came. */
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

/**
 * An owner's leg: the camera starts at `start` and the owner's fingers move it, `p` kept
 * between `min` and `max`, for `secs`. A scripted run makes none.
 */
async function ownerLeg(name, scene, start, min, max, secs, title, html) {
  show(title, `${html}<p>Press <kbd>Return</kbd> to begin.</p>`);
  await key(["Enter"]);
  hands.camera = { ...start };
  hands.min = min;
  hands.max = max;
  hands.slides = 0;
  hands.pinches = 0;
  hands.gesture = null;
  hands.scene = scene;
  hands.on = true;
  await leg(name, scene, { secs, hand: true, pFrom: min, pTo: max, path: () => ({ ...hands.camera }), about: "Slide and pinch with two fingers." });
  hands.on = false;
  // A line that the form does not list: how many events the fingers gave.
  line("input", { leg: name, slides: hands.slides, pinches: hands.pinches });
  await flush();
}

/**
 * A session, the owner's or a scripted run's. A scripted run makes every part that needs no
 * person, in legs of a few seconds; it shows each panel that a key passes for a moment and
 * passes it through the same function as the key; it makes no leg of the owner's, writes no
 * answer, and ends by itself. Its plan is the window's, so it never goes to full screen.
 */
async function session() {
  const { scripted } = plan;
  show(
    "F.6: the map at full size",
    `<p>This session measures whether the map of file 08 can be drawn at full size on this
     machine. Most of it needs nothing but waiting; the page says when it needs you.</p>
     <p>Before you begin: the laptop on mains power with Low Power Mode off, on its own
     display, other applications closed, and nothing of the build running.</p>
     ${powerNote(plan.power)}
     <p>Press <kbd>Return</kbd> to begin.</p>`,
  );
  await key(["Enter"], "Enter");
  if (!scripted) {
    await invoke("set_full", { on: true });
    await settle();
  }

  part = "start";
  show("Starting", "<p>Nothing to do: wait while the page prepares the sheets, about a minute.</p>");
  await painted();
  await askReplies();
  await makeScenes();
  hide();
  part = "shader";
  await shaderCheck();

  part = "speed";
  show("Speed", "<p>Nothing to do for about two minutes: the page moves the map by itself.</p>");
  await key(["Enter"], "Enter");
  await far60k();
  await pinch60k();
  await most("most-13k", scenes.mid);
  await most("most-60k", scenes.full);
  await mostWide();
  if (!scripted) {
    const full = scenes.full;
    const far = furthestP(full);
    await ownerLeg(
      "owner-far",
      full,
      { cx: 0, cy: 0, p: far },
      far,
      values.readLow,
      OWNER_S,
      "Speed: the largest sheet far out",
      "<p>For thirty seconds, move about the sheet with two fingers: slide to move, and pinch to come nearer or go further.</p>",
    );
    await question("stutter_far", "Speed: the largest sheet far out", "<p>Did the sheet stutter?</p>");
    const pMost = values.readLow * MOST_OVER_LOW;
    await ownerLeg(
      "owner-most",
      full,
      { cx: 0, cy: 0, p: pMost },
      values.readLow,
      values.readHigh,
      OWNER_S,
      "Speed: the most characters",
      "<p>For thirty seconds, slide the sheet with two fingers, and pinch a little.</p>",
    );
    await question("stutter_most", "Speed: the most characters", "<p>Did the sheet stutter?</p>");
  }

  part = "steadiness";
  show("Steadiness", "<p>Nothing to do for about a minute: the page moves the map by itself.</p>");
  await key(["Enter"], "Enter");
  await slides();
  await pinchSteps();

  await done();
}

/**
 * The last panel: where the log is, in text that can be copied, and that the lead works out
 * the results: the owner makes no folder and runs no reckoning.
 */
async function done() {
  part = "done";
  line("done");
  await flush();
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
  const text = error && error.stack ? `${error} ${error.stack.split("\n")[1] ?? ""}` : String(error);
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
 * Written once at the start of every session: the screen in points beside the pixel ratio and
 * the panel's own size in pixels, which the application read as it started (0 where it could
 * not), and the shader's precision.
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

/**
 * The start lines that follow: the stage, the face, the sheets, the trial of the scene's means
 * and the atlas. Returns false where the session cannot go on: the bundled face is missing in
 * a session by hand.
 */
async function startParts() {
  await makeApp();
  layoutStage("file07");
  const face = await loadFace();
  line("face", face.fields);
  for (const each of plan.sheets) raw(each);
  await flush();
  if (face.family === null) {
    show("The bundled face is missing", "<p>The bundled face is missing. Tell the lead.</p>");
    return false;
  }
  family = face.family;
  part = "trial";
  show("Starting", "<p>Nothing to do: the page tries its means of drawing, for about ten seconds.</p>", "low");
  await painted();
  const tried = await runTrials(PIXI, app, stage, plan.face.characters, family);
  means = tried.means;
  await flush();
  part = "atlas";
  show("Starting", "<p>Nothing to do: the page draws the characters, for up to a minute.</p>", "low");
  await makeAtlas();
  pictures = { ...drawPictures(window.devicePixelRatio) };
  pictures.source = pictureSource(PIXI, pictures);
  pictures.cellPx = pictures.cell / window.devicePixelRatio;
  return true;
}

async function main() {
  plan = await invoke("harness_plan", { width: window.innerWidth, height: window.innerHeight });
  await startLines();
  if (!PIXI || !PIXI.Application) {
    throw new Error("PixiJS is not on the page: run the sheet's set-up command, then build again");
  }
  if (!(await startParts())) {
    await key(["Enter"]);
    await invoke("finish", { code: 1 });
    return;
  }
  await session();
}

main().catch(failed);
