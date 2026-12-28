// The harness's page. It leads a session through its parts in order, draws the sheets of file
// 08 as design C2 has them, moves the camera along the legs, and writes the log in the form of
// harness/F.6/SESSION.md. The application says which round the session is of (`plan.round`):
// `5a` (`--sitting 5a`), `5b` (`--sitting 5b`), `5c` (`--sitting 5c`), `5d` (`--sitting 5d`), `all`
// (`--scripted`, the parts of 5a, then those of 5b, then those of 5c, then those of 5d) or `sleep`
// (`--sleep`); or `6`, round 6's free use after the test (`--sitting 6`, and its scripted pass
// `--scripted-6`, which `plan.scripted` tells apart), whose part stands near the end of this file.
//
// Round 5b (the plan of round 5b, section 2) begins with its own start: the start lines, the
// trial, the atlas at the height kept, the `kept` line, one reply each of `mid` and `full`, and
// their scenes drawn once. Its parts follow, from `ROUND_B_PARTS`; every one runs on `KEPT`.
// A scripted run writes the `kept` line once 5a's parts are done, and goes on to the same parts.
//
// Round 5c (the plan of round 5c, section 2) has its parts in one list, `ROUND_C_PARTS`, which a
// scripted run goes through once 5b's parts are done, and the owner's session of 5c (`sessionC`)
// after its introduction: its start, with its `kept` line (a scripted run's second), the way out
// read again and, by hand, the pad's trial; part 1, the families by themselves, with `family-long`;
// part 2, the named tiles with two rings; part 3, whether a tap of the trackpad is felt, with the
// pad free and held, and three kinds of tap; part 4, the taps in use on the map, `owner-taps`; and
// part 5, the named tiles once more with the taps as kept. A part's panel that asks for T holds the
// pad in the owner's session, and the page gives it back after the part's leg; a scripted run passes
// each such panel by T, which holds nothing.
// Round 5d (the plan of round 5d, section 5) has its parts in one list, `ROUND_D_PARTS`, which a
// scripted run goes through once 5c's parts are done, and the owner's session of 5d (`sessionD`)
// after its introduction: its start and the way out read again with, by hand, the pad's trial; part
// 1, two marks of a picked word; part 2, named words picked by a click, in six legs; part 3, the map
// in use, on both sheets; and part 4, its questions. Each leg holds the pad by its own T, and the page
// gives the pad back after it. A click of the trackpad picks a word only in round 5d's legs.
// The rule of a tap is `taps.js`; the page asks the application for each tap (`pad_tap`)
// without waiting, and writes its `tap` line when the reply comes on the channel (`tapped`). A
// scripted run makes no tap: the application counts each, and says so in its reply.
//
// Round 5a's session, part by part (the plan of round five, section 2):
// 0. The start: the start lines, the trial of the scene's means, the face and the atlas, the
//    replies of `mid` and `full`, the scenes of the three sheets built and drawn once, and the
//    leg `shader-check`. Where the `power` line does not say mains power with Low Power Mode
//    off, a screen says so first and waits for Return. Where the bundled face is missing in a
//    session by hand, a plain screen says so and the session ends.
// 1. Reading (`owner-read`): the owner reads the first day's sheet, sets `read_px`, the height
//    of a character and `unmet_ink` by eye, keeps them, and answers two questions, asked on
//    `mid` drawn still at the kept upper end of `read_px`. Every later leg runs on the values
//    kept.
// 2. Speed: five legs that run by themselves, then the owner's `owner-far` and `owner-most`.
// 3. Steadiness: four legs that run by themselves, then the owner's `owner-steady`.
// 4. The marks (`owner-marks`).
// 5. Sleep: the machine put to sleep by the key S, the leg `wake` and the `context` line.
//
// A scripted run (`--scripted`) goes through the same order with no hand: legs of a few
// seconds, the reading part played by presses of its keys, every panel shown for a moment and
// passed by itself, no leg of the owner's, no answer, and in place of the sleep a context lost
// and restored, then lost and made again, by WebGL's own extension. It never goes to full
// screen and never puts the machine to sleep. Its window stands aside while the owner works
// (`aside.rs`): the page drops every key, scroll, pinch and click that the person at the machine
// gives it, counts them for its `stray` line, and writes a `page-hidden` line whenever WebKit
// stops showing it; a leg that this fell in is run again as it ends, at most twice more, and an
// `again` line withdraws the try before (`tried`). `--sleep` makes the sleep part alone.

import { reading } from "./count.js";
import { invoke, line, raw, flush, num } from "./log.js";
import { ask, sameSheet } from "./reply.js";
import { makeApplication, readPixel, channels, strength, clamp, PAPER, BLANK } from "./draw.js";
import { Atlas, HEIGHT as ATLAS_HEIGHT } from "./atlas.js";
import { KEPT, FAMILY_REST_MS, FADE_MS, marksOf, CLICK_RULE, TAKE_BACK, TAPS_D, PRESS_SETTLE_MS } from "./kept.js";
import { drawPictures, pictureSource } from "./marks.js";
import { Scene, P_NEAR, SQUARES_PX, SLID_KINDS, pickRingPx } from "./scene.js";
import { frameUniforms } from "./batch.js";
import { AZURITE, apartBy, nearestMix, insidePlate, inSquares, pickColour, farFromMixes, lightness, nearTo } from "./readings.js";
import { runTrials, aimAt } from "./trial.js";
import { HitTable, Finger, touchSelects, padToSheet, sheetToPad, offBlock, takeBack, pickOf, ruleOf, lineAt, pathBetween, cut3, slipOf, effectOf } from "./select.js";
import { showNamed } from "./named.js";
import {
  chooseTargets,
  onStage,
  apart,
  ringTargets,
  SEED_C,
  MARK_SEED,
  CLICK_SEED,
  apartAt,
  markTargets,
  temptStream,
  temptOrder,
  temptPlace,
  sharingSide,
} from "./choices.js";
import { FamilyIndex } from "./families.js";
import { Taps, PATTERNS, MAIN_UNCHOSEN, probeGaps, kindSchedule } from "./taps.js";
import {
  STRETCH_MAX_S,
  SLIDE_GAP_MS,
  middleOf,
  keepCase,
  keepAt,
  slideLimit,
  latchOf,
  dropOf,
  glideStart,
  glideKey,
  glideMagnify,
  glideAt,
  lightsFor,
  lightsShown,
} from "./six.js";

const PIXI = window.PIXI;

/**
 * Keys in a run with the pad (the plan of round 5b, section 6, "Keys"). There the application's key
 * monitor sees every key-down of the application first and sends every one but T on the pad's
 * channel as a `key` message, and the web view would hear each key twice. This listener, the
 * page's first on `window` and in the capture phase, stops every trusted key-down there once the
 * application has said that its monitor is in place (`pad_hello`), and the page hears each key
 * once, from the channel (`onKeyMessage`). A key held with Command keeps its default, so that the
 * menu's Command-Q still closes the window: unit F.1's page kept it for that reason, since a
 * key-down whose default the page prevents is not handed on to the menu. In every other run
 * nothing is stopped, and a scripted run's keys go through `play` as in round 5a.
 */
const nativeKeys = { on: false };
/**
 * The owner's sittings that are runs with the pad, as `pad_hello` and the `session` line name them: 5b,
 * and from round 5c on 5c, from round 5d on 5d, and from round 6 on 6, which its scripted pass is not.
 */
const SITTINGS_WITH_THE_PAD = ["5b", "5c", "5d", "6"];
window.addEventListener(
  "keydown",
  (event) => {
    if (!nativeKeys.on || !event.isTrusted) return;
    event.stopImmediatePropagation();
    if (!event.metaKey) event.preventDefault();
  },
  true,
);

/**
 * The input of the person at the machine, in a scripted run alone (harness/F.6/SESSION.md, "The window of
 * a scripted run stands aside"): every key, scroll, pinch, click and context menu that the system gives
 * the page is stopped before the page acts on it, and counted for the run's `stray` line, `keys` by its
 * key-downs, `scrolls` by its wheel events, `gestures` by its pinches begun, and `clicks` by its pointer
 * downs and context menus. The script's own keys, which `play` sends as untrusted events, pass. The
 * listeners are put in place by `main` once the plan says that the run is scripted, and in no other run.
 */
const stray = { on: false, keys: 0, scrolls: 0, gestures: 0, clicks: 0 };
const STRAY_EVENTS = {
  keydown: "keys",
  keyup: null,
  keypress: null,
  wheel: "scrolls",
  gesturestart: "gestures",
  gesturechange: null,
  gestureend: null,
  pointerdown: "clicks",
  pointerup: null,
  mousedown: null,
  mouseup: null,
  click: null,
  dblclick: null,
  contextmenu: "clicks",
};
function guardStray() {
  stray.on = true;
  for (const [type, counted] of Object.entries(STRAY_EVENTS)) {
    window.addEventListener(
      type,
      (event) => {
        if (!stray.on || !event.isTrusted) return;
        event.stopImmediatePropagation();
        event.preventDefault();
        if (counted !== null) stray[counted] += 1;
      },
      { capture: true, passive: false },
    );
  }
}

/** The legs' lengths, in seconds. */
const LEG_S = 20;
const SCRIPTED_LEG_S = 3;
const OWNER_S = 30;
const STEADY_S = 60;
/** The reading part's leg ends by the key Return, or after this. */
const READ_S = 600;
/**
 * A Return in the first this many ms of the leg `owner-read` does nothing, so that a Return
 * pressed by habit after the one that began the reading does not end it (decision 6 of the
 * repair of round 5a). The ms are counted from the leg's first frame, as a `frame` line's `at`.
 */
const EARLY_RETURN_MS = 2000;
/** The leg `wake`, of the sleep part. */
const WAKE_S = 10;
/** How long a scripted run shows a panel before it passes it. */
const PANEL_MS = 1500;
/**
 * The presses a scripted run plays in the reading part (the plan's section 9): each of the
 * three values one step up and back, Q twice and R once, then Return; the first after
 * PLAYED_FROM_MS of the leg, then one every PLAYED_EVERY_MS.
 */
const PLAYED = ["]", "[", "'", ";", "0", "9", "q", "q", "r", "Enter"];
const PLAYED_FROM_MS = 1500;
const PLAYED_EVERY_MS = 300;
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
/**
 * The values the owner sets in the reading part (the plan's section 2, part 1): each one's
 * least, greatest and step. The upper end of `read_px` stays a third over its lower end, the
 * shape of 4.16's 6 to 8.
 */
const READ_LOW = { least: 3, most: 16, step: 0.25 };
const HIGH_OVER_LOW = 4 / 3;
const HEIGHT = { least: 0.7, most: 1.1, step: 0.02 };
const UNMET = { least: 0.1, most: 0.9, step: 0.05 };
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
/** How near a pixel read after the sleep must come to the one read before it, in levels. */
const PIXEL_NEAR = 3;
/** How long the page waits after waking for the context to come back before it makes it anew. */
const RESTORE_WAIT_MS = 5000;
/** A pause of the page's clock longer than this, while the sleep part waits, is the sleep. */
const SLEEP_GAP_MS = 3000;
/** The parts of a session, for the panels' titles. */
const PARTS = 5;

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
/**
 * The page's clock while the sleep part waits for the machine to sleep: its last tick (by the
 * wall clock, which runs on while the machine sleeps), the pause, the moment of waking, and
 * whether the page was hidden then.
 */
const watch = { on: false, last: 0, gap: 0, wokeAt: null, hidden: false };

function clearContextSeen() {
  contextSeen.lost = 0;
  contextSeen.restored = 0;
  contextSeen.lostAt = null;
}

/**
 * A tick of the page's clock while the sleep part waits: a pause longer than SLEEP_GAP_MS is
 * the sleep, and the first tick after it is the moment of waking. The loop of the sleep part
 * calls it, and so do the events of the context and of the page's visibility, which may come
 * first after waking.
 */
function tick() {
  if (!watch.on || watch.wokeAt !== null) return;
  const now = Date.now();
  if (now - watch.last > SLEEP_GAP_MS) {
    watch.gap = now - watch.last;
    watch.wokeAt = performance.now();
    watch.hidden = document.hidden;
  } else {
    watch.last = now;
  }
}

document.addEventListener("visibilitychange", tick);

/** The page's clock at the `page-hidden` line of the page hidden now, and null while the page is shown. */
let hiddenAt = null;
/** Whether the page was hidden in the try in hand of a leg, from its `leg` line on; and the last leg that ended. */
let tryHidden = false;
let lastTry = null;
/** Whether the leg that `F6_HIDE_IN` names has begun, which it does once before the made hidden page is spent. */
let seamSeen = false;
/** The leg's time from whose first frame on the made hidden page comes, in ms. */
const HIDE_AT_MS = 500;

/**
 * The page's visibility, in a scripted run alone (harness/F.6/SESSION.md, "The window of a scripted run
 * stands aside"): where the web view stops showing the page, no frame comes until it is shown again, so
 * the page writes a `page-hidden` line at once, with the page's own clock, the leg that runs or `none` and
 * the part that `pad.jsonl`'s lines carry, and tells the terminal; and where the page is shown again after
 * it, a `page-shown` line with the time it was hidden. Either line is sent at once with the lines kept so
 * far, in their order, without waiting for a frame, so that it stands in the log even in a run that then
 * stalls; while the page is hidden no frame is drawn, so the sending costs none. `main` puts it in place
 * once the plan says that the run is scripted, and calls it once there where the page is already hidden.
 */
function pageSeen() {
  const at = performance.now();
  if (document.visibilityState === "hidden") {
    if (hiddenAt !== null) return;
    hiddenAt = at;
    tryHidden = true;
    const leg = running ? running.name : "none";
    line("page-hidden", { at, leg, part: padPart });
    tell(
      `page-hidden at=${num(at)} leg=${leg} part=${padPart}: the page was hidden in ${leg === "none" ? `the part ${part}` : `the leg ${leg}`}, and no frame comes until it is seen again`,
    );
  } else {
    if (hiddenAt === null) return;
    const after = at - hiddenAt;
    hiddenAt = null;
    line("page-shown", { at, after_ms: after });
    tell(`page-shown at=${num(at)} after_ms=${num(after)}: the page is seen again`);
  }
  flush().catch(() => {});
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

/** A panel's title within the session's parts. */
const partTitle = (n, what) => `Part ${n} of ${PARTS}: ${what}`;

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
 * `Enter`, `Escape` and, from round 5c on, `Space` by name.
 */
const SIGNS = { BracketLeft: "[", BracketRight: "]", Semicolon: ";", Quote: "'", Equal: "=", Minus: "-" };
function keyOf(code) {
  if (code === "Enter" || code === "NumpadEnter") return "Enter";
  if (code === "Escape") return "Escape";
  if (code === "Space") return "Space";
  if (/^Key[A-Z]$/.test(code)) return code.slice(3).toLowerCase();
  if (/^Digit\d$/.test(code)) return code.slice(5);
  return SIGNS[code] ?? null;
}
function codeOf(key) {
  if (key === "Enter" || key === "Escape" || key === "Space") return key;
  if (/^[a-z]$/.test(key)) return `Key${key.toUpperCase()}`;
  if (/^\d$/.test(key)) return `Digit${key}`;
  return Object.keys(SIGNS).find((code) => SIGNS[code] === key) ?? key;
}

/** A key pressed by a scripted run: sent to the page's listeners as a key pressed in the window is. */
function play(k) {
  window.dispatchEvent(new KeyboardEvent("keydown", { code: codeOf(k), key: k }));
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
        play(scripted);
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
  const band = element("band");
  band.style.left = `${Math.max(left, 0)}px`;
  band.style.top = `${top + height + 8}px`;
  band.style.maxWidth = `${Math.max(width, 320)}px`;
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

/**
 * The camera of an owner's leg, moved by two fingers on the trackpad. `on`: the web view's own
 * slides and pinches move it, and `=` and `-` (round 5a's legs). `keys`: `=` and `-` alone, in round
 * 5b's legs with the pad, whose slides and pinches come on the pad's channel. `disc`: where not
 * null, the radius in units within which the stage's centre is held of the sheet's middle, in
 * place of the box of round 5a's legs. `six`: while round 6's leg runs, its own state (`stretchSix`),
 * through which the channel's slides and pinches go to round 6's rules (`moveSix`); null at every other time.
 */
const hands = { on: false, keys: false, disc: null, camera: null, min: 0, max: 0, slides: 0, pinches: 0, gesture: null, scene: null, six: null };

/**
 * Gives the owner's hands `scene` with the camera `camera` (kept by reference, so that a sheet
 * left and shown again keeps its place), `p` held between `min` and `max`. With `disc`, the
 * stage's centre is held within the sheet's reach of its middle (decision 5 of round 5b's brief).
 */
function setHands(scene, camera, min, max, disc = false) {
  hands.scene = scene;
  hands.camera = camera;
  hands.min = min;
  hands.max = max;
  hands.disc = disc ? sheetReach(scene) : null;
  hands.gesture = null;
  zoomAt(camera.p);
}

/** Each scene's reach, worked out once. */
const reaches = new Map();

/**
 * The sheet's reach, as the application's `sheet` line gives it: the greatest distance from the
 * sheet's middle of a block's furthest corner, in units, each corner taken with the larger
 * `|x|` of its block and the larger `|y|`.
 */
function sheetReach(scene) {
  if (!reaches.has(scene.name)) {
    let most = 0;
    for (let k = 0; k < scene.count; k++) {
      const x = Math.max(Math.abs(scene.ti[k]), Math.abs(scene.ti[k] + scene.tw[k]));
      const y = Math.max(Math.abs(2 * scene.tj[k]), Math.abs(2 * scene.tj[k] + 2));
      most = Math.max(most, Math.hypot(x, y));
    }
    reaches.set(scene.name, most);
  }
  return reaches.get(scene.name);
}

/** A pinch to `p` about a point of the window (`sx`, `sy`, in px), or about the stage's centre. */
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

/**
 * The stage's centre is kept on the sheet: within the box of the sheet's reach across and down, or
 * where the hands have a disc, within it. Gives true where it moved the centre back onto the disc's
 * edge, which round 5c's `owner-taps` reads for its stop at the edge, and false otherwise.
 */
function holdOnSheet() {
  const s = hands.scene;
  const c = hands.camera;
  if (hands.disc !== null) {
    const d = Math.hypot(c.cx, c.cy);
    if (d > hands.disc) {
      c.cx *= hands.disc / d;
      c.cy *= hands.disc / d;
      return true;
    }
    return false;
  }
  c.cx = Math.min(s.reachX, Math.max(-s.reachX, c.cx));
  c.cy = Math.min(s.reachY, Math.max(-s.reachY, c.cy));
  return false;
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
  if ((!hands.on && !hands.keys) || event.metaKey || event.ctrlKey || event.altKey) return;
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

// ---------------------------------------------------------------- the finger (round 5b)

/**
 * What round 5b's start builds for each of `mid` and `full` once their scenes are made (the plan of
 * round 5b, section 6): `hit`, the table of which tile holds each step. Kept by sheet, apart from
 * the scene, so that a scene made again from what the page keeps needs only its batches again.
 */
const indexes = {};

/** The application's clock, on which the channel's messages give their `at` (file 03 section 4.1). */
const coreNow = () => invoke("now");

/**
 * `family_rest_ms` in force (file 08 section 4.16): 150 ms, which only the owner's `[` and `]` change, in
 * `owner-family`; round 5c's start sets it to 150 again (`beginRoundC`).
 */
let familyRestMs = FAMILY_REST_MS;

/**
 * The leg whose finger's touches the page takes now, or null: `{ scene, select, hook, taps }`, where
 * `taps`, in round 5c's legs with taps, puts each passing through the rule of a tap.
 */
let touchLeg = null;
/** Whether the leg that runs moves its camera, the owner's hands', by the channel's slides and pinches. */
let movesLeg = false;
/**
 * The channel's scroll and magnify messages and the pen's messages applied since the frame before,
 * and the taps the page asked for since then (round 5c).
 */
const applied = { events: 0, touches: 0, taps: 0 };
const finger = new Finger();
/**
 * A scripted run's check outside the legs, which takes the pen's messages or the channel's slides
 * in their place while it waits for them: `{ pen(event) }` or `{ move(event) }`, or null.
 */
let probe = null;
/** The part of the plan of round 5b's section 2 in hand, 0 to 6, which `pad.jsonl` is told with each leg. */
let padPart = 0;

// ---------------------------------------------------------------- the taps (round 5c)

/** The taps in force and the rule of a tap (`taps.js`), whose count of frames each leg's frame raises. */
const taps = new Taps();
/**
 * The taps asked for and not yet answered, by `seq`: what the `tap` line needs that the reply does
 * not give back, which is the leg that asked, the cause, the pattern, the `at` of the message that
 * caused it, and for a probe or a kind its number, kind and run; and what to do with the reply.
 */
const asked = new Map();
/** The `seq` of the last tap asked for, counted from 1 through the session. */
let tapSeq = 0;
/** Whether the `frame` lines count the taps asked for (`taps=`): from round 5c's start on. */
const tapsCounted = { on: false };
/** Why the taps are off for the rest of the session (`slow` or `not_felt`), once a `taps-off` line stands; else null. */
let tapsOffWhy = null;
/** Whether the notice that a call took too long has been shown, which it is once. */
let slowShown = false;
/**
 * The key event's own time on the application's clock of the key being heard, which a `press` line
 * writes, or null: in a run with the pad, the `at` of the key monitor's message (`onKeyMessage`); in a
 * scripted run, the application's clock read as the page plays the press. A `press` line with none
 * writes `at=none`.
 */
let lastKeyAt = null;
/**
 * The stops of `owner-taps`, while it runs, else null: whether the stage's centre stands at the disc's
 * edge since a slide brought it there (`atEdge`), how many of the channel's slides and pinches it has
 * applied (`came`), the count of each kind of stop, and whether a stop asked for a tap (`asked`).
 */
let stopWatch = null;

/**
 * The page's timers of the leg that runs, which ask for the probes and the kinds of part 3: each is
 * kept here and cancelled at the leg's last frame, where the pad is let go during the leg (`onMode`),
 * and in `failed`, so that no tap is asked for under a finger that has the pointer back.
 */
const legTimers = new Set();
function later(ms, work) {
  const id = setTimeout(() => {
    legTimers.delete(id);
    work();
  }, ms);
  legTimers.add(id);
}
function clearTimers() {
  for (const id of legTimers) clearTimeout(id);
  legTimers.clear();
}

/**
 * Asks the application for a tap (`pad_tap`), without waiting: `pattern`, `cause` (`tile`, `stop`,
 * `probe` or `kind`) and `touchAt`, the `at` of the channel's message that caused it, or null; `about`
 * gives a probe's or a kind's `n`, `kind` and `run`, and `onReply`, what its reply is also given to.
 * The ask ends in its catch: a tap lost must not end a sitting, and every promise rejected and not
 * handled ends one (`failed`). The reply comes on the channel (`tapped`). Gives the tap's `seq`.
 */
function askTap(pattern, cause, touchAt, about = {}) {
  tapSeq += 1;
  const seq = tapSeq;
  asked.set(seq, {
    leg: running ? running.name : "none",
    cause,
    pattern,
    touchAt,
    n: about.n ?? "none",
    kind: about.kind ?? "none",
    run: about.run ?? "none",
    onReply: about.onReply ?? null,
  });
  applied.taps += 1;
  invoke("pad_tap", { seq, pattern, cause, touchAt }).catch(() => {});
  return seq;
}

/**
 * The application's reply to a tap asked for (`{ kind: "tapped", seq, made, why, rx, call_us, held,
 * touches }`): its `tap` line, wherever the reply comes, naming the leg that asked.
 */
function onTapped(message) {
  const ask = asked.get(message.seq);
  if (!ask) return;
  asked.delete(message.seq);
  line("tap", {
    seq: message.seq,
    leg: ask.leg,
    cause: ask.cause,
    pattern: ask.pattern,
    n: ask.n,
    kind: ask.kind,
    run: ask.run,
    made: message.made,
    why: message.why,
    rx: message.rx,
    touch_at: ask.touchAt ?? "none",
    late_ms: ask.touchAt === null ? "none" : message.rx - ask.touchAt,
    call_us: message.call_us,
    held: message.held ? 1 : 0,
    touches: message.touches,
  });
  if (ask.onReply) ask.onReply(message);
}

/**
 * The taps turned off for the rest of the session, by `why`, `slow` or `not_felt`: the one `taps-off`
 * line of a session, its `at` the leg's time where a leg runs. A cause that comes once the line stands
 * writes nothing more. Gives whether it wrote the line.
 */
function tapsOff(why, callUs = null) {
  if (tapsOffWhy !== null) return false;
  tapsOffWhy = why;
  taps.off = true;
  line("taps-off", { why, at: running ? sinceLegBegan() : "none", call_us: callUs ?? "none" });
  return true;
}

/**
 * Where taps are off for the session because a call took too long, the panel that says so, once, after
 * the questions of the leg in which it came (the plan of round 5c, section 2).
 */
async function slowNotice(title) {
  if (tapsOffWhy !== "slow" || slowShown) return;
  slowShown = true;
  show(title, "<p>The taps are off for the rest of the session: one took too long. Press <kbd>Return</kbd> to go on.</p>", "low");
  await key(["Enter"], "Enter");
}

/** A tile's node, or `none`. */
const nodeOf = (scene, tile) => (tile >= 0 ? scene.reply.tiles[tile].node : "none");

/**
 * A change of the selection of `scene` from `from` to `tile` by the pen's `down` or `move` in a leg
 * with taps, at the leg's time `at` and the message's own `touchAt`: where it is a passing, the rule's
 * verdict, the tap asked for where the verdict is a pattern, and the `pass` line, which follows the
 * `select` line of the change with no line between.
 */
function passing(scene, from, tile, by, at, touchAt) {
  const v = taps.change(by, tile, touchAt);
  if (v === null) return;
  const seq = v.pattern === null ? "none" : askTap(v.pattern, "tile", touchAt);
  line("pass", {
    seq,
    at,
    touch_at: touchAt,
    leg: running.name,
    sheet: scene.name,
    tile: nodeOf(scene, tile),
    from: nodeOf(scene, from),
    by,
    stood: v.stood ?? "none",
    since_tap: v.sinceTap ?? "none",
    frame: v.frame,
    form: taps.form,
    slow_ms: taps.slowMs,
    gap_ms: taps.gapMs,
    tap: v.tap,
    why: v.why,
    p: running.camera.p,
  });
}

/**
 * A stop of `owner-taps`, `near`, `far` or `edge`, reached by the channel's message of `touchAt`: its
 * verdict, the tap asked for where it taps, and its `stop` line, written whether or not it taps.
 */
function stopAt(kind, touchAt) {
  const v = taps.stop(touchAt);
  const seq = v.tap === "none" ? "none" : askTap(taps.main, "stop", touchAt);
  if (v.tap !== "none") stopWatch.asked = true;
  stopWatch[kind] += 1;
  line("stop", {
    kind,
    seq,
    at: sinceLegBegan(),
    touch_at: touchAt,
    leg: running.name,
    frame: v.frame,
    form: taps.form,
    stops: taps.stops ? 1 : 0,
    tap: v.tap,
    why: v.why,
    p: hands.camera.p,
  });
}

/**
 * Changes the selection of `scene` to `tile` (by `ord`, or -1 for none) where it differs, and
 * writes its `select` line where a leg runs: `by` is the pen's `down`, `move` or `cancel`, or the
 * page's own `script`; `at` is the leg's time, which the page's script gives from its frame.
 * Returns whether the selection changed.
 */
function select(scene, tile, by, at = sinceLegBegan()) {
  if (scene.selected === tile) return false;
  scene.selected = tile;
  scene.selectedAt = at;
  scene.selectedBy = by === "script" ? "script" : "touch";
  if (running) {
    line("select", {
      at,
      leg: running.name,
      what: tile >= 0 ? "tile" : "none",
      tile: tile >= 0 ? scene.reply.tiles[tile].node : "none",
      by,
      p: running.camera ? running.camera.p : 0,
    });
  }
  return true;
}

/**
 * One of the pen's messages, `{ kind, x, y, at }` in file 03's form: `x` and `y` from 0 to 1 from
 * the trackpad's upper left, `at` on the application's clock. Where a leg takes the finger's
 * touches it goes through the finger's rule of the lift over that leg's scene, at the camera of the
 * frame on the stage, and then to the leg's own hook; anywhere else it is left. In a leg with taps
 * (round 5c) each change by a `down` or a `move` goes through the rule of a tap (`passing`) as its
 * `select` line is written, and a `down` times the touch's changes from it. In round 5d's legs the
 * finger keeps paper's line and the touch's record, each sample at the camera of the frame on the
 * stage, and the page does round 5d's part (`penD`) before the leg's hook.
 */
function onPen(event) {
  if (probe && probe.pen) {
    probe.pen(event);
    return;
  }
  const taking = touchLeg;
  if (!taking || !running || !running.camera) return;
  applied.touches += 1;
  const scene = taking.scene;
  const camera = running.camera;
  const hit = indexes[scene.name].hit;
  const under = (x, y) => {
    if (!taking.select || !touchSelects(camera.p, values)) return null;
    const point = padToSheet(x, y, camera, stage);
    return hit.at(point.x, point.y);
  };
  const before = scene.selected;
  const change = (tile, by) => {
    const from = scene.selected;
    const at = sinceLegBegan();
    const changed = select(scene, tile, by, at);
    if (changed && taking.taps && (by === "down" || by === "move")) passing(scene, from, tile, by, at, event.at);
    return changed;
  };
  const held = finger.down;
  finger.take(event, under, () => scene.selected, change, camera);
  if (dLeg) penD(scene, event, held);
  if (taking.taps && event.kind === "down") taps.down(event.at);
  if (taking.hook) taking.hook(event, before);
}

// ---------------------------------------------------------------- the click (round 5d)

/**
 * Round 5d's clicks and lifts (the plan of round 5d, sections 2 and 3): whether the page takes the
 * channel's `click` messages and writes their lines (`on`), which round 5d's start sets, so that every
 * part of 5a to 5c writes exactly what it wrote; the count of clicks and of lifts through the session,
 * which numbers them (`n` and `lifts`); the click down in hand, from its down to its up, or null
 * (`down`: `{ n, downAt, touch, scene, late }`, `touch` the number of the touch in hand at the down or
 * null, and `late` the pen's messages that came after it with an `at` at or before its own); and the
 * last lift of the leg in hand, `{ n, upAt, left }`, or null (`lastLift`), which a tap-to-click picks
 * from. The down in hand is forgotten at every `mode` message with `on=0`, at the start of every leg of
 * 5d, as `free` changes the sheet and at the next down; the last lift at the start of every leg of 5d
 * and as `free` changes the sheet (`clearForSheetD`), so that no up and no tap-to-click reads a tile of
 * a sheet no longer shown.
 */
const clicks = { on: false, n: 0, lifts: 0, down: null, lastLift: null };

/**
 * The mark of the pick in force, `plate` or `ring` (the form of round 5d, `mark`): `ring` until the
 * answer `mark_seen`, and in a scripted run until its key. Only a `mark` line's writer changes it. A
 * `pick` line's `drawn` is reckoned from it.
 */
const pickMark = { which: "ring" };

/**
 * The leg of round 5d that runs, from its first frame to its last, or null (`beginD`): `{ name, entry,
 * shown, onClick, onLift }`. `entry` is the leg's entry among round 5d's parts, which `ruleOf` reads;
 * `shown()`, where given, is the `shown_at` of the target in hand on the application's clock, or null
 * where no target is in hand, or `Infinity` while a target is drawn and its clock not yet known, so that
 * a click then is early; `onClick(down)` and `onLift(lift)`, where given, are the leg's own, called once
 * a click down's lines or a lift's are written, each with its number `n`, its `at` on the leg's clock and
 * what its line holds (`pickOf`'s fields and `early` for a click; `upAt`, `left`, `acted` and
 * `afterClick` for a lift). The leg's scene is `touchLeg.scene`.
 */
let dLeg = null;

/** What the take-back and the picker need of the sheet and the stage, at the camera of the frame on the stage now. */
const geometryOf = (scene) => ({
  pad: { width: plan.pad_width_mm, height: plan.pad_height_mm },
  stage,
  camera: { cx: running.camera.cx, cy: running.camera.cy, p: running.camera.p },
  blockOf: (t) => ({ i: scene.ti[t], j: scene.tj[t], w: scene.tw[t] }),
});

/** A value of a line, or `none` where it is null. */
const orNone = (value) => (value === null || value === undefined ? "none" : value);

/**
 * Round 5d's part of one of the pen's messages in its legs, once the finger has taken it, `held`
 * saying whether a touch was in hand before it. A `move` whose point lies over paper starts the
 * family's rest clock again (the lead's D13), as a change of the line does, so that a finger crossing
 * paper lights nothing and one that rests beside its tile lights the line's families. The `up` of the
 * touch in hand is the lift (`liftD`); an `up` while no touch is in hand, and a `cancel`, write none.
 */
function penD(scene, event, held) {
  if (event.kind === "move" && finger.down) {
    const last = finger.record[finger.record.length - 1];
    if (last !== undefined && last.at === event.at && last.raw < 0) scene.selectedAt = sinceLegBegan();
  } else if (event.kind === "up" && held) {
    liftD(scene, event);
  }
}

/**
 * The lift (the plan of round 5d, section 2, "The line, under the finger", item 6): the take-back at the
 * `up`'s `at`, from the touch's record, the `up`'s own point not read; its `lift` line, every time; and,
 * where it acts, the line moved to the tile it gives, with its `select … by=lift` line directly after,
 * which asks for no tap. The lift is kept as the leg's last, for a tap-to-click.
 */
function liftD(scene, event) {
  clicks.lifts += 1;
  const n = clicks.lifts;
  const at = sinceLegBegan();
  const r = takeBack(finger.record, event.at, TAKE_BACK, geometryOf(scene), scene.selected);
  // Round 6 takes nothing back at a lift (the plan of round 6, section 2.4): it moves no line, and the lift
  // leaves the tile the line stands on, the take-back's `shown`. In every other leg, the take-back's own.
  const { acted, gives } = sixOn(dLeg) ? { acted: false, gives: r.shown } : r;
  line("lift", {
    n,
    leg: running.name,
    at,
    up_at: event.at,
    under: nodeOf(scene, r.shown),
    earlier: nodeOf(scene, r.earlier),
    young: r.young,
    path_mm: r.pathMm,
    depth_mm: orNone(r.depthMm),
    since_ms: orNone(r.sinceMs),
    cam: r.cam,
    acted: acted ? 1 : 0,
    left: nodeOf(scene, gives),
    after_click: orNone(finger.clicked),
    p: running.camera.p,
  });
  if (acted) select(scene, gives, "lift", at);
  clicks.lastLift = { n, upAt: event.at, left: gives };
  if (dLeg.onLift) dLeg.onLift({ n, at, upAt: event.at, left: gives, acted, afterClick: finger.clicked });
}

/**
 * Changes the pick of `scene` to `tile` (by `ord`, -1 for none) and writes its `pick` line: `by` is
 * `click`, with the click's number, or `script`. `drawn` is `none` where nothing is picked and in
 * `marks`, where the pick is not drawn; elsewhere it is the mark in force, whatever the tile's state.
 */
function setPick(scene, tile, by, clickN, at) {
  scene.picked = tile;
  const what = tile >= 0 ? "tile" : "none";
  const plate = tile >= 0 ? scene.plateWords[tile] : "none";
  const drawn = what === "none" || running.name === "marks" ? "none" : pickMark.which;
  line("pick", { at, leg: running.name, what, tile: nodeOf(scene, tile), by, click_n: orNone(clickN), drawn, plate, p: running.camera.p });
}

/** The page's script clears the pick of `scene`, with its `pick … by=script` line, where a tile is picked. */
function clearPick(scene, at = sinceLegBegan()) {
  if (scene.picked >= 0) setPick(scene, -1, "script", null, at);
}

/**
 * The start of a leg of round 5d, in its first frame and before the leg takes any message of the pen
 * (the plan of round 5d, section 2, "The pick", item 11): the down in hand and the last lift forgotten,
 * and the line and the pick cleared where each stands on a tile, each with its `by=script` line, so
 * that every leg begins with both on nothing. `options` are the leg's `roundD`.
 */
function beginD(name, scene, options, at) {
  clicks.down = null;
  clicks.lastLift = null;
  select(scene, -1, "script", at);
  clearPick(scene, at);
  dLeg = { name, entry: options.entry ?? null, shown: options.shown ?? null, onClick: options.onClick ?? null, onLift: options.onLift ?? null };
}

/**
 * In `free`, as the page changes the sheet (the plan of round 5d, section 5, part 3): the line and the
 * pick of the sheet left cleared, each with its `by=script` line where it stood on a tile and no `pass`
 * line; the touch's record emptied, the touch kept in hand (`Finger.restart`); and the down in hand and
 * the last lift forgotten, with no line (harness/F.6/SESSION.md, items 7 and 8 of the pick; the lead's
 * decisions R1 and R2 of round 5d's repair). The sheet the press was made on is gone, so an up that
 * comes after the change writes no line, as an up with no down in hand does, and `pad.jsonl` keeps its
 * line. The caller then shows the other sheet and writes its `show` line.
 */
function clearForSheetD(scene, at = sinceLegBegan()) {
  select(scene, -1, "script", at);
  clearPick(scene, at);
  finger.restart();
  clicks.down = null;
  clicks.lastLift = null;
}

/**
 * The channel's `click` message (the plan of round 5d, section 3), once round 5d's start has turned the
 * clicks on: a down writes its line and may pick; an up writes its line where its down is in hand.
 */
function onClick(message) {
  if (!clicks.on) return;
  if (message.edge === "down") clickDown(message);
  else if (message.edge === "up") clickUp(message);
}

/**
 * A click's down (the plan of round 5d, section 2, "The pick, made by a click"): its `click` line, with
 * every candidate and the rule in force for the leg (`ruleOf`), reckoned by `pickOf` at the message's
 * `at` from the record of the touch in hand; then, where its effect is `select`, `move` or `clear`, the
 * pick changed and its `pick … by=click` line directly after. While no leg of 5d runs it writes
 * `leg=none` and `why=leg`, reckons nothing and changes nothing. It is kept as the down in hand, in
 * place of any other, and as the last click within the touch in hand.
 */
function clickDown(message) {
  clicks.n += 1;
  const n = clicks.n;
  const T = message.at;
  const d = dLeg;
  const scene = d !== null && touchLeg ? touchLeg.scene : null;
  const inHand = scene !== null && finger.down;
  const at = scene !== null ? sinceLegBegan() : "none";
  const shownAt = scene !== null && d.shown ? d.shown() : null;
  const early = shownAt !== null && T - shownAt < hello.durations.early_touch_ms ? 1 : 0;
  const before = scene !== null ? scene.picked : -1;
  // Round 6's leg takes its clicks by its own rules (`clickSix`; the plan of round 6, sections 2.3 to 2.5).
  if (scene !== null && sixOn(d)) {
    clickSix(message, { n, T, d, scene, inHand, at, early, before });
    return;
  }
  const r = pickOf({
    T,
    how: message.how,
    fingers: message.fingers,
    rule: scene !== null ? ruleOf(d.entry, plan.scripted) : CLICK_RULE,
    leg: scene !== null,
    inHand,
    record: finger.record,
    line: scene !== null ? scene.selected : -1,
    before,
    lastLift: clicks.lastLift,
    geometry: scene !== null ? geometryOf(scene) : null,
  });
  const node = (tile) => (scene !== null ? nodeOf(scene, tile) : "none");
  line("click", {
    n,
    leg: scene !== null ? d.name : "none",
    edge: "down",
    at,
    down_at: T,
    how: message.how,
    fingers: message.fingers,
    pressure_ms: typeof message.pressure_ms === "number" ? message.pressure_ms : "none",
    early,
    before: node(before),
    at_press: node(r.atPress),
    raw: node(r.raw),
    earlier: node(r.earlier),
    young: orNone(r.young),
    path_mm: orNone(r.pathMm),
    depth_mm: orNone(r.depthMm),
    since_ms: orNone(r.sinceMs),
    cam: orNone(r.cam),
    rule: r.rule,
    back300: node(r.back300),
    back150: node(r.back150),
    back100: node(r.back100),
    longest: node(r.longest),
    lift_n: orNone(r.liftN),
    picked: node(r.picked),
    effect: r.effect,
    why: r.why,
    p: scene !== null ? running.camera.p : "none",
  });
  clicks.down = { n, downAt: T, touch: inHand ? finger.touch : null, scene, late: 0 };
  if (inHand) finger.clicked = n;
  if (r.effect === "select" || r.effect === "move" || r.effect === "clear") setPick(scene, r.picked, "click", n, at);
  if (scene !== null && d.onClick) d.onClick({ n, at, downAt: T, early, ...r });
}

/**
 * A click's up, where its down is in hand: its `click … edge=up` line, with where the line stood at the
 * release and how far the finger slid since the down, from the record of the touch that was in hand at
 * the down while the finger keeps it (`Finger.keptOf`), and `none` for both where no touch was in hand
 * at the down or its record is no longer kept. An up never picks. An up with no down in hand writes
 * nothing here: `pad.jsonl` keeps its line.
 */
function clickUp(message) {
  const down = clicks.down;
  if (down === null) return;
  clicks.down = null;
  const record = down.touch !== null ? finger.keptOf(down.touch, message.at) : null;
  const pad = { width: plan.pad_width_mm, height: plan.pad_height_mm };
  line("click", {
    n: down.n,
    leg: dLeg !== null ? dLeg.name : "none",
    edge: "up",
    at: dLeg !== null && running ? sinceLegBegan() : "none",
    up_at: message.at,
    at_release: record !== null ? nodeOf(down.scene, lineAt(record, message.at, down.scene.selected)) : "none",
    slid_mm: record !== null ? cut3(pathBetween(record, down.downAt, message.at, pad)) : "none",
    stage_max: message.stage_max,
    late: down.late,
  });
}

/**
 * One of the channel's slides or pinches, `{ kind: "scroll", dx, dy, at }` or `{ kind: "magnify",
 * by, x, y, at }` (file 03 section 3.1). Where the leg that runs moves its camera by them (the
 * played `events-60k`, and the owner's legs with the pad), a `scroll` moves the camera by `-dx / p`
 * and `-dy / p` units, since `dx` and `dy` are how far the system says the content moves, and a
 * `magnify` sets `p` to `p * (1 + by)` about the stage's point `(x * width, y * height)`, both
 * through the owner's hands' `zoomAt` and `holdOnSheet`; in every other leg it is left.
 *
 * In `owner-taps` (round 5c) the fingers' slides and pinches make its stops (the plan of round 5c,
 * section 5, "Stops"): a pinch that brings `p` to the leg's greatest from under it (`near`) or to its
 * least from over it (`far`); and a slide that `holdOnSheet` brings back onto the disc's edge, once
 * for each arrival there (`edge`), the centre leaving the edge at a slide after which it lies more
 * than one unit inside the disc. The keys `=` and `-` make none.
 *
 * In round 6's leg, while its state stands (`hands.six`), both go to round 6's own rules (`moveSix`).
 */
function onMove(event) {
  if (probe && probe.move) {
    probe.move(event);
    return;
  }
  if (hands.six !== null) return moveSix(event);
  if (!movesLeg || !hands.camera) return;
  applied.events += 1;
  const c = hands.camera;
  if (event.kind === "scroll") {
    hands.slides += 1;
    c.cx -= event.dx / c.p;
    c.cy -= event.dy / c.p;
    const back = holdOnSheet();
    if (stopWatch && hands.disc !== null) {
      if (back && !stopWatch.atEdge) {
        stopWatch.atEdge = true;
        stopAt("edge", event.at);
      } else if (!back && Math.hypot(c.cx, c.cy) < hands.disc - 1) {
        stopWatch.atEdge = false;
      }
    }
  } else {
    hands.pinches += 1;
    const p0 = c.p;
    zoomAt(c.p * (1 + event.by), stage.left + event.x * stage.width, stage.top + event.y * stage.height);
    if (stopWatch) {
      if (c.p === hands.max && p0 < hands.max) stopAt("near", event.at);
      else if (c.p === hands.min && p0 > hands.min) stopAt("far", event.at);
    }
  }
  if (stopWatch) stopWatch.came += 1;
}

/**
 * A key from the application's key monitor, `{ code, repeat, shift, meta, control, option, at }`, in
 * a run with the pad: dispatched on `window` as an untrusted key-down of the same code, repeat and
 * modifier keys, as a scripted run's `play` dispatches its keys, so that every listener of the page
 * hears it as it would hear the web view's own and chooses as it does now: the panels and F and G
 * take no repeat, and `=`, `-`, `[` and `]` step at each. Its `at`, the key event's own time on the
 * application's clock (round 5c), is kept as `lastKeyAt` while the key is dispatched, so that part
 * 3's listener writes a `press` line with the moment of the press and not of its arrival; the
 * dispatch is synchronous, and the time is let go after it, so that no later key takes it.
 */
function onKeyMessage(message) {
  if (!nativeKeys.on) return;
  lastKeyAt = typeof message.at === "number" && Number.isFinite(message.at) ? message.at : null;
  window.dispatchEvent(
    new KeyboardEvent("keydown", {
      code: message.code,
      key: keyOf(message.code) ?? "",
      repeat: message.repeat === true,
      shiftKey: message.shift === true,
      metaKey: message.meta === true,
      ctrlKey: message.control === true,
      altKey: message.option === true,
    }),
  );
  lastKeyAt = null;
}

/**
 * The pad as the page knows it from the application's `mode` messages: whether it is held, and
 * whether the hold is the trial; whether the page asks for a hold now (`pad_ask`); what waits for
 * the next hold and the next let-go; the last let-go's message; whether an owner's leg holds the pad
 * now (`leg`, from its hold to its last frame); and the cause that let the pad go meanwhile, which
 * cuts that leg short.
 */
const hold = { on: false, trial: false, asked: false, onHeld: null, onLetGo: null, last: null, leg: false, cut: null };

/**
 * The application says the pad was held or let go (`{ kind: "mode", on, trial, cause }`), or that a
 * hold was refused (with `refused`, which its own `refused` message writes). Each change writes a
 * `pad` line, its `at` the leg's time where a leg runs and `none` otherwise. A let-go with a cause
 * other than the page's own while an owner's leg holds the pad cuts that leg short. A hold that the
 * page did not ask for is let go at once (the plan of round 5b, section 2).
 */
function onMode(message) {
  if (message.refused !== undefined) return;
  const at = running ? sinceLegBegan() : "none";
  if (message.on) {
    hold.on = true;
    hold.trial = message.trial === true;
    line("pad", { on: 1, cause: "key", trial: hold.trial ? 1 : 0, at });
    showHold();
    if (!hold.asked) {
      invoke("leave_write_mode").catch(() => {});
      return;
    }
    hold.asked = false;
    if (hold.onHeld) hold.onHeld("held");
  } else {
    hold.on = false;
    hold.last = message;
    // Round 5d: a let-go may send a click's up elsewhere, so the down in hand is forgotten.
    clicks.down = null;
    line("pad", { on: 0, cause: message.cause ?? "none", trial: message.trial === true ? 1 : 0, at });
    showHold();
    if (hold.leg && message.cause !== "page" && hold.cut === null) {
      hold.cut = message.cause ?? "none";
      // The leg ends at its next frame; no timer of it asks for a tap meanwhile.
      clearTimers();
    }
    if (hold.onLetGo) hold.onLetGo(message);
  }
}

/** Whether the band shows the pad's line: from round 5b's start on. */
const padBand = { on: false };

/**
 * The band's line of the pad, in every part of round 5b (the plan of round 5b, section 2): whether
 * it is held, and while it is, the first three steps of the way out.
 */
function showHold() {
  const band = element("pad");
  if (!padBand.on) {
    band.className = "";
    return;
  }
  band.textContent = hold.on
    ? "The pad is held. Escape gives the pointer back. Or wait 60 seconds without touching. Or press Option-Shift-Command-Escape."
    : "The pad is free: the pointer is yours.";
  band.className = hold.on ? "shown held" : "shown";
}

/** What the application sends on the pad's channel, by its `kind`. */
function onChannel(message) {
  switch (message.kind) {
    case "down":
    case "move":
    case "up":
    case "cancel":
      // Round 5d's `late`: a pen's message that came after the click down in hand, timed at or before it.
      if (clicks.down !== null && message.at <= clicks.down.downAt) clicks.down.late += 1;
      onPen(message);
      break;
    case "click":
      onClick(message);
      break;
    case "scroll":
    case "magnify":
      onMove(message);
      break;
    case "refused":
      onRefused(message);
      break;
    case "mode":
      onMode(message);
      break;
    case "key":
      onKeyMessage(message);
      break;
    case "tapped":
      onTapped(message);
      break;
    case "taps-off":
      // A call took more than 50 ms (the plan of round 5c, section 5): no tap is made after it.
      tapsOff("slow", message.call_us ?? null);
      break;
    default:
      break;
  }
}

/**
 * Opens the pad's channel (file 03 section 3.1, `pad_stream`), in every session with a window,
 * before anything else: the pen's messages and the slides and pinches come on it, the trackpad's
 * in the owner's sitting of 5b and the played ones in a scripted run, and in the owner's sitting the
 * keys of the application's key monitor and the pad's holds and let-goes. The web view's own keys
 * are stopped only where the application says that its monitor is in place.
 */
async function openChannel() {
  const channel = new window.__TAURI__.core.Channel();
  channel.onmessage = onChannel;
  hello = await invoke("pad_hello", { channel });
  nativeKeys.on = SITTINGS_WITH_THE_PAD.includes(hello.sitting) && hello.monitor === true;
}

/** What the application said of this start as the channel opened (`pad_hello`): its durations among it. */
let hello = null;

/** Tells the application the part in hand and the leg's name, which every line of `pad.jsonl` is given. */
function setPadPart(n, tag = "") {
  padPart = n;
  return invoke("pad_part", { part: n, tag });
}

/**
 * Touches that a scripted run plays, as the trackpad's would come: each step `{ at, id, phase, x,
 * y }` at a time of the leg, the touch `id` beginning, moving or ending at (x, y) of the trackpad
 * from its upper left. The steps due by a frame of the leg are sent together, by the first frame
 * at or after their time, to the application (`play_touches`), given from the trackpad's lower left
 * as AppKit gives a touch, so that the application's flip of `y` is walked through; there they go
 * through the application's rule of the pen, and its messages come back on the channel as the
 * trackpad's would. Each batch is sent once the one before has been taken, so none overtakes another.
 *
 * Round 5d's played clicks are steps among them, `{ at, click, pressure }` with `click` the edge,
 * `down` or `up`, and `pressure` whether a down is played with its pressure (`clicks`). The steps due by
 * a frame go in their order, each run of touches by `play_touches` and each run of clicks by
 * `play_clicks`, which plays them into the functions that take the trackpad's real clicks and is
 * refused in a run with the pad; each run of clicks writes its `played what=clicks` line as it is asked.
 *
 * A player notes the touches that it has put down and not lifted and a click it has put down with no up,
 * so that a try of a leg that is run again (`tried`) can lift them first (`close`).
 */
class Player {
  constructor(leg) {
    this.leg = leg;
    this.steps = [];
    this.sent = Promise.resolve();
    this.down = new Map();
    this.clicking = false;
    players.push(this);
  }

  /** Adds a batch of steps, each `at` in ms of the leg, and writes its `played` line. */
  add(steps) {
    this.steps.push(...steps);
    this.steps.sort((a, b) => a.at - b.at);
    line("played", { what: "touches", leg: this.leg, n: steps.length });
  }

  /**
   * Adds played clicks, each `{ at, click, pressure }` at a time of the leg, among the steps: a step of a
   * touch and a click at the same `at` go in the order they were added.
   */
  clicks(steps) {
    this.steps.push(...steps);
    this.steps.sort((a, b) => a.at - b.at);
  }

  /** Sends every step due by the leg's time `at`. */
  frame(at) {
    const due = [];
    while (this.steps.length > 0 && this.steps[0].at <= at) due.push(this.steps.shift());
    let k = 0;
    while (k < due.length) {
      const clicking = due[k].click !== undefined;
      let end = k;
      while (end < due.length && (due[end].click !== undefined) === clicking) end += 1;
      const run = due.slice(k, end);
      k = end;
      if (clicking) {
        this.clicking = run[run.length - 1].click === "down";
        const played = run.map((step) => ({ edge: step.click, pressure: step.pressure === true }));
        line("played", { what: "clicks", leg: this.leg, n: played.length });
        this.sent = this.sent.then(() => invoke("play_clicks", { clicks: played }));
      } else {
        for (const step of run) {
          if (step.phase === "ended" || step.phase === "cancelled") this.down.delete(step.id);
          else this.down.set(step.id, { x: step.x, y: step.y });
        }
        const touches = run.map((step) => ({ id: step.id, phase: step.phase, x: step.x, y: 1 - step.y }));
        this.sent = this.sent.then(() => invoke("play_touches", { touches }));
      }
    }
  }

  /** Lifts what the steps sent have left down, a click before the touches: gives whether anything was. */
  close() {
    const touches = [...this.down].map(([id, at]) => ({ id, phase: "ended", x: at.x, y: 1 - at.y }));
    const clicked = this.clicking;
    this.down.clear();
    this.clicking = false;
    if (clicked) {
      line("played", { what: "clicks", leg: this.leg, n: 1 });
      this.sent = this.sent.then(() => invoke("play_clicks", { clicks: [{ edge: "up", pressure: false }] }));
    }
    if (touches.length > 0) {
      line("played", { what: "touches", leg: this.leg, n: touches.length });
      this.sent = this.sent.then(() => invoke("play_touches", { touches }));
    }
    return clicked || touches.length > 0;
  }
}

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

/**
 * How a sheet opens by 4.7, on the stage and at the values in force: at the whole sheet's size,
 * or at the upper end of `read_px` where that is nearer, with its middle at the stage's centre.
 */
function opening(scene) {
  const whole = wholeP(scene);
  return { p: Math.max(whole, values.readHigh), whole, how: whole >= values.readHigh ? "whole" : "middle" };
}

/** Puts a scene on the stage, alone. */
function activate(scene) {
  for (const other of Object.values(scenes)) {
    if (other !== scene && other.view.parent) app.stage.removeChild(other.view);
  }
  if (!scene.view.parent) app.stage.addChild(scene.view);
}

/** Draws one frame of `scene` at `camera` with the values `v`, outside any leg. */
function drawStill(scene, camera, v = values) {
  activate(scene);
  scene.prepare(camera, v, stage, window.devicePixelRatio);
  app.render();
}

/** The pixels of `w` by `h` device px of the frame just drawn, or a square of `w`, its upper left at (x0, y0). */
function readDevice(x0, y0, w, h = w) {
  const gl = app.renderer.gl;
  const out = new Uint8Array(w * h * 4);
  gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  gl.readPixels(x0, gl.drawingBufferHeight - y0 - h, w, h, gl.RGBA, gl.UNSIGNED_BYTE, out);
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
 *
 * Round 5b's legs give `roundB`: their frame lines gain `events`, `touches`, `sel` and `fam`
 * (harness/F.6/SESSION.md), and the application is told the leg's name for `pad.jsonl`. `touch`,
 * where given (`{ select, hook }`), makes the leg take the finger's touches over its scene; `moves`
 * makes the channel's slides and pinches move the owner's hands' camera, which `path` then gives;
 * `before(k, at, camera)` runs before a frame is drawn, for what the page's script changes in
 * it; `families` makes a selection that rests light its families
 * (file 08 section 4.18), in that frame, before it is drawn; `extra` holds fields that the leg line
 * gains. Each leg of round 5b writes its `first` line at its second frame, and its frame lines
 * gain `lag`, the time from the frame's timestamp to its callback.
 *
 * From round 5c's start on, the frame lines gain `taps`, the taps asked for since the frame before.
 * Each frame's callback raises the rule of a tap's count of frames as it begins, and each leg begins
 * the rule afresh; the leg's timers are cancelled once its last frame has run.
 *
 * Round 5d's legs give `roundD` with `touch` (`{ entry, shown, onClick, onLift }`, as `dLeg` holds
 * them): the finger keeps paper's line and the touch's record, the leg's first frame clears the line
 * and the pick and forgets the click down in hand and the last lift (`beginD`) before `before` runs,
 * and from then until its last frame the leg takes the clicks and writes its lifts.
 */
async function leg(name, scene, { secs, path, pFrom, pTo, v = values, hand = false, slid = null, after = null, about = "", band = null, roundB = false, touch = null, before: ahead = null, families = false, moves = false, extra = {}, roundD = null }) {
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
    ...extra,
  });
  // A `page-hidden` line from here to the leg's last frame counts against this try.
  tryHidden = false;
  await flush();
  tell(`leg ${name}`);
  if (roundB) await setPadPart(padPart, name);
  /** The made hidden page of a scripted run (`F6_HIDE_IN`), in the first standing of the leg it names; else null. */
  let hideFor = plan.hide && plan.hide.leg === name && !seamSeen ? plan.hide.ms : null;
  if (hideFor !== null) seamSeen = true;
  activate(current);
  current.restartMarks();
  const total = secs * 1000;
  const kept = [];
  const reads = slid ? slidReader(current, slid) : null;
  let nextRead = null;
  let shown = null;
  running = { name, start: null, camera: null };
  applied.events = 0;
  applied.touches = 0;
  applied.taps = 0;
  taps.begin();
  if (touch) {
    finger.reset(roundD !== null);
    touchLeg = { scene: current, ...touch };
  }
  movesLeg = moves;
  /** The selection the frame before drew, for the frame's `sel`. */
  let lastSelected = current.selected;
  if (roundB && current.lights) current.lights.reset(current.selected);
  /** The callback's beginning and the script's time in the leg's first frame, for its `first` line. */
  let firstBegan = 0;
  let firstScript = 0;
  /** Writes a `family` line in the form's order, with the leg's name. */
  const family = (f) =>
    line("family", {
      lit_at: f.lit_at,
      arrive_ms: f.arrive_ms,
      build_ms: f.build_ms,
      leg: name,
      tile: f.tile,
      families: f.families,
      words: f.words,
      threads: f.threads,
      bars: f.bars,
      knots: f.knots,
      rest_ms: f.rest_ms,
      p: f.p,
      by: f.by,
      whole: f.whole,
    });
  await new Promise((resolve, reject) => {
    let k = 0;
    let start = null;
    let before = 0;
    let last = reading();
    const step = (now) => {
      try {
        const began = performance.now();
        taps.tick();
        if (start === null) {
          start = now;
          before = now;
          running.start = now;
        }
        const at = now - start;
        // An owner's leg of round 5b ends at once where the pad was let go during it (`hold.cut`).
        const camera = roundB && hand && hold.cut !== null ? null : path(k, at);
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
        if (k === 0 && roundD) beginD(name, touchLeg ? touchLeg.scene : current, roundD, at);
        if (ahead) ahead(k, at, camera);
        const lights = roundB ? current.lights : null;
        // Round 6's leg gives the families what its own rules say (`lightsSix`; the plan of round 6, section 2.2).
        const fam = lights && sixOn(dLeg)
          ? lightsSix(at, lights, current, camera.p, family)
          : lights
          ? lights.frame(at, {
              scene: current,
              since: current.selectedAt ?? 0,
              by: current.selectedBy ?? "script",
              on: families,
              rest: familyRestMs,
              p: camera.p,
              write: family,
            })
          : 0;
        const m = current.prepare(camera, valuesOf(), stage, ratio);
        app.render();
        const counted = reading();
        const scriptMs = performance.now() - began;
        const st = current.strengths;
        const d = current.drawn;
        const sel = current.selected !== lastSelected ? 1 : 0;
        lastSelected = current.selected;
        if (k === 0) {
          firstBegan = began;
          firstScript = scriptMs;
        } else if (k === 1 && roundB) {
          line("first", { leg: name, gap_ms: began - firstBegan, script_ms: firstScript });
        }
        if (k > 0) {
          const lag = Math.round((began - now) * 10) / 10;
          const tapped = tapsCounted.on ? ` taps=${applied.taps}` : "";
          const more = roundB ? ` events=${applied.events} touches=${applied.touches} sel=${sel} fam=${fam} lag=${num(lag)}${tapped}` : "";
          raw(
            `frame at=${num(at)} ms=${num(now - before)} p=${num(camera.p)} cx=${num(camera.cx)} cy=${num(camera.cy)} calls=${counted.calls - last.calls} plates=${d.plates} chars=${d.chars} squares=${d.squares} stitches=${d.stitches} signs=${d.signs} marks=${d.marks} uploads=${counted.uploads - last.uploads} script_ms=${num(scriptMs)} sr=${num(st.sr)} sm=${num(st.sm)} sq=${num(st.sq)} mk=${num(m.mk)} mkd=${num(m.mkd)} mk_on=${m.mkOn} mk_mid=${m.mkMid}${more}`,
          );
        }
        applied.events = 0;
        applied.touches = 0;
        applied.taps = 0;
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
        else if (hideFor !== null && at >= HIDE_AT_MS) {
          const ms = hideFor;
          hideFor = null;
          actHidden(name, ms).then(() => requestAnimationFrame(step), reject);
        } else requestAnimationFrame(step);
      } catch (error) {
        reject(error);
      }
    };
    requestAnimationFrame(step);
  });
  // The leg's last frame has run: none of its timers asks for anything more.
  clearTimers();
  dLeg = null;
  running = null;
  lastTry = { name, hidden: tryHidden };
  touchLeg = null;
  movesLeg = false;
  note("");
  for (const each of kept) line("cover", { at: each.at, p: each.camera.p, ...each.scene.cover(each, stage) });
  await flush();
  if (roundB) await setPadPart(padPart);
}

// ---------------------------------------------------------------- a leg run again

/**
 * A scripted run runs a leg again where the page was hidden in it, since the person at the machine works while
 * the run is made (harness/F.6/SESSION.md, "`again`"): `LEG_TRIES` tries at the most, the last of which
 * stands whether or not it was hidden.
 */
const LEG_TRIES = 3;
/**
 * How long a leg to be run again waits for the replies of its asks for taps, and, where it lifted what it left
 * down, for the channel's messages of that, in ms.
 */
const ANSWERS_WAIT_MS = 5000;
const CLOSED_WAIT_MS = 200;
/** The players made in the try in hand. */
const players = [];

/**
 * One call of a leg: `run` sets up the leg's state, calls `leg` once and writes what follows it. In a scripted
 * run a try whose page was hidden is followed by another (`repeated`); every other run calls `run` once, as it
 * is.
 */
const tried = (run) => (plan.scripted ? repeated(run) : run());

/**
 * The tries of a leg of a scripted run. After one whose page was hidden, what it left down is lifted and its
 * asks answered, what it changed is put back, the run's clock is lengthened by the time it took, an `again`
 * line withdraws it, and `run` is called again.
 */
async function repeated(run) {
  for (let attempt = 1; ; attempt++) {
    const kept = keepForRepeat();
    const began = performance.now();
    lastTry = null;
    players.length = 0;
    const result = await run();
    if (lastTry === null || !lastTry.hidden || attempt === LEG_TRIES) return result;
    await closePlayed();
    await tapsAnswered();
    putBack(kept);
    const ms = Math.ceil(performance.now() - began);
    await invoke("allow_repeat", { ms });
    line("again", { leg: lastTry.name, try: attempt + 1, allow_ms: ms });
    await flush();
    await tell(`the page was hidden in the leg ${lastTry.name}: it is run again, try ${attempt + 1}`);
  }
}

/**
 * What a try of a leg can change and the next is to find as the first did: the values that a played key changes,
 * the draws of named tiles, the rest before a family lights, the taps' form, the mark of the pick, and what
 * each sheet has selected and picked. The numbers that run through the session, the `seq` of the taps and the
 * counts of clicks and lifts, are not among them, and neither is that the taps are off, which a `taps-off` line
 * says for the rest of the session.
 */
function keepForRepeat() {
  return {
    values: { ...values },
    attempts: { ...attempts },
    namedBefore: [...namedBefore],
    namedFull: [...namedFull],
    attemptC,
    attemptD,
    familyRestMs,
    taps: { form: taps.form, slowMs: taps.slowMs, gapMs: taps.gapMs, stops: taps.stops },
    mark: pickMark.which,
    sheets: Object.values(scenes).map((scene) => ({ scene, selected: scene.selected, picked: scene.picked, pickedWith: scene.pickedWith })),
  };
}

/** Puts back what `keepForRepeat` kept, with no line. */
function putBack(kept) {
  Object.assign(values, kept.values);
  for (const name of Object.keys(attempts)) delete attempts[name];
  Object.assign(attempts, kept.attempts);
  for (const [named, was] of [
    [namedBefore, kept.namedBefore],
    [namedFull, kept.namedFull],
  ]) {
    named.clear();
    for (const tile of was) named.add(tile);
  }
  attemptC = kept.attemptC;
  attemptD = kept.attemptD;
  familyRestMs = kept.familyRestMs;
  Object.assign(taps, kept.taps);
  pickMark.which = kept.mark;
  for (const { scene, ...was } of kept.sheets) Object.assign(scene, was);
}

/** Lifts what the try's players left down, and waits for what they sent to be taken. */
async function closePlayed() {
  const lifted = players.map((player) => player.close());
  await Promise.all(players.map((player) => player.sent));
  // The channel's messages of what was lifted may come after the command's reply.
  if (lifted.some(Boolean)) await wait(CLOSED_WAIT_MS);
}

/** Waits for the reply to every tap the try asked for, so that no `tap` line of it comes after its `again` line. */
async function tapsAnswered() {
  const until = performance.now() + ANSWERS_WAIT_MS;
  while (asked.size > 0 && performance.now() < until) await wait(50);
}

/**
 * The made hidden page of a scripted run (`F6_HIDE_IN`; harness/F.6/SESSION.md): in the leg `name` the page
 * acts as though hidden for `ms`, writing `page-hidden` and `page-shown` with `made=1` and asking for no frame
 * meanwhile. It touches nothing of the window or the pointer.
 */
async function actHidden(name, ms) {
  const at = performance.now();
  tryHidden = true;
  line("page-hidden", { at, leg: name, part: padPart, made: 1 });
  tell(`page-hidden at=${num(at)} leg=${name} part=${padPart} made=1: the page acts as though hidden for ${ms} ms`);
  await flush();
  // A timer may run out a moment early: the span is to be `ms` at the least.
  while (performance.now() - at < ms) await wait(Math.max(1, ms - (performance.now() - at)));
  const shown = performance.now();
  line("page-shown", { at: shown, after_ms: shown - at, made: 1 });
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
  await tried(() => slide("slide-far", marksMiddle, drawnAt(marksMiddle)));
  await tried(() => slide("slide-read", readMiddle, drawnAt(readMiddle)));
  await tried(() => slide("slide-near", squaresMiddle, drawnAt(squaresMiddle)));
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

// ---------------------------------------------------------------- the shader, and pixels known

/**
 * The tile of a one-character word of `scene` in a state (`pick` of its state), with no
 * stitch, nearest the sheet's middle, and where `page` is given, whose character's glyph is on
 * it.
 */
function oneCharacterTile(scene, pick, page = null) {
  const stitched = new Set(scene.stitchTiles);
  const tiles = scene.reply.tiles;
  const nodes = states[scene.name].nodes;
  let best = -1;
  let bestD = Infinity;
  for (let k = 0; k < tiles.length; k++) {
    const t = tiles[k];
    if (t.kind !== "word" || t.slots.length !== 1 || stitched.has(k) || !pick(nodes[k])) continue;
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
 * The two tiles that the shader's checks and the sleep's pixels are read on: a one-character
 * word that is met with a value, and one on the frontier whose glyph is on the solid cell's
 * page; -1 where there is none, and the second -1 where there is no atlas.
 */
function checkTiles(scene) {
  const valued = oneCharacterTile(scene, (s) => s.met && s.value !== null && !s.inferred);
  const frontier = atlas ? oneCharacterTile(scene, (s) => !s.met && s.frontier, atlas.solidAt.page) : -1;
  return { valued, frontier };
}

/** The solid cell's place in its page's batch, drawn on the frontier tile in place of its glyph. */
function solidOn(scene, frontier) {
  return scene.charsLaid[atlas.solidAt.page].rank[scene.tileChars[frontier][1]];
}

/**
 * The leg `shader-check` (statement 11): on `mid`, still, at each size of the check, a few
 * frames each, the last of which is read back.
 */
async function shaderCheck() {
  const scene = scenes.mid;
  const ratio = window.devicePixelRatio;
  const tiles = scene.reply.tiles;
  const { valued, frontier } = checkTiles(scene);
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
    const place = solidOn(scene, frontier);
    for (const p of [20, 25, 30, 40]) {
      const sr = strength(20, 40, p);
      const level = Math.round(channels(BLANK)[0] * (1 - sr));
      checks.push({ what: `s${p}`, p, u: [t.i + 1, 2 * t.j + 1], expect: [level, level, level], near: 5, v, solid: place });
    }
  }
  // A line that the form does not list: the tiles the check reads.
  line("shader-tiles", { valued: valued >= 0 ? tiles[valued].node : "none", frontier: frontier >= 0 ? tiles[frontier].node : "none" });
  const group = scene.pageGroups[atlas.solidAt.page];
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

/** The view of the sleep part and of the leg `wake`: `mid` still at its middle, where characters are in full. */
const wakeCamera = () => ({ cx: 0, cy: 0, p: values.readHigh });

/**
 * The pixels of the context's check (statement 4's `pixel_ok`): on `mid`, a pixel inside the
 * plate of a met word at `p_near`, and a pixel of a glyph, the atlas's solid cell drawn through
 * the characters' batch on a frontier word at 40 px to a unit with `read_px` at 20 to 40, as
 * the shader's check draws it. A session of the sleep part alone holds no atlas, and reads the
 * plate's pixel alone. Each is read straight after its frame is drawn; then the view of the
 * sleep part is drawn again. Returns the channels read, or null where there is no context.
 */
function knownPixels() {
  const gl = app && app.renderer ? app.renderer.gl : null;
  if (!gl || gl.isContextLost()) return null;
  const scene = scenes.mid;
  const ratio = window.devicePixelRatio;
  const tiles = scene.reply.tiles;
  const { valued, frontier } = checkTiles(scene);
  const got = [];
  try {
    if (valued >= 0) {
      const t = tiles[valued];
      const aim = aimAt([t.i + 0.45, 2 * t.j + 0.45], P_NEAR, stage, ratio);
      drawStill(scene, { cx: aim.cx, cy: aim.cy, p: P_NEAR });
      got.push(...readPixel(app.renderer, aim.x, aim.y).subarray(0, 3));
    }
    if (frontier >= 0) {
      const t = tiles[frontier];
      const group = scene.pageGroups[atlas.solidAt.page];
      group.uniforms.uSolid = solidOn(scene, frontier);
      const aim = aimAt([t.i + 1, 2 * t.j + 1], 40, stage, ratio);
      drawStill(scene, { cx: aim.cx, cy: aim.cy, p: 40 }, { ...values, readLow: 20, readHigh: 40 });
      got.push(...readPixel(app.renderer, aim.x, aim.y).subarray(0, 3));
      group.uniforms.uSolid = -1;
    }
    drawStill(scene, wakeCamera());
  } catch (error) {
    line("error", { part, text: String(error) });
    return null;
  }
  return got;
}

/** 1 where two reads of the known pixels were both had and agree within PIXEL_NEAR levels. */
function sameKnown(before, after) {
  if (!before || !after || before.length === 0 || before.length !== after.length) return 0;
  return before.every((level, i) => Math.abs(level - after[i]) <= PIXEL_NEAR) ? 1 : 0;
}

// ---------------------------------------------------------------- the start

/**
 * Loads the bundled face from the app's own origin and checks it. Returns the face line's
 * fields and the family to draw with: the bundled face, the system's `PingFang SC` as a
 * stand-in in a scripted run that lacks it, or null in a session by hand that lacks it.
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
    height: ATLAS_HEIGHT,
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

/** The marks' pictures, drawn once and kept, so that a renewed context can send them again. */
function makePictures() {
  pictures = { ...drawPictures(window.devicePixelRatio) };
  pictures.source = pictureSource(PIXI, pictures);
  pictures.cellPx = pictures.cell / window.devicePixelRatio;
}

/**
 * Round 5b's start: each of `sheets` asked for once as JSON, and written into no `reply` line,
 * since statement 5 stays round 5a's.
 */
async function replyOnce(sheets) {
  for (const sheet of sheets) replies[sheet] = (await ask(sheet, "json")).reply;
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

/** A sheet's scene, from the reply and the states kept, with what the page holds now. */
function buildScene(sheet) {
  return new Scene(PIXI, { name: sheet, reply: replies[sheet], states: states[sheet], atlas, pictures, frame, means });
}

/**
 * Builds the scene of each of `sheets`, sends everything to the graphics chip and draws each
 * once: the three sheets, in round 5a and in round 5b alike.
 */
async function makeScenes(sheets = ["day", "mid", "full"]) {
  const ratio = window.devicePixelRatio;
  for (const sheet of sheets) {
    states[sheet] = await invoke("map_states", { sheet });
    const started = performance.now();
    scenes[sheet] = buildScene(sheet);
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
  const watched = canvas;
  watched.addEventListener("webglcontextlost", (event) => {
    if (event.target !== canvas) return;
    tick();
    contextSeen.lost += 1;
    contextSeen.lostAt = performance.now();
    line("context-event", { kind: "lost", part });
  });
  watched.addEventListener("webglcontextrestored", (event) => {
    if (event.target !== canvas) return;
    tick();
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

/**
 * Lets the drawing go and makes it again from what the page keeps, on a new canvas: the
 * fallback of file 08 section 7 where a lost context does not come back. A new application
 * and context; the atlas's pages sent again from the alpha kept of each; the marks' pictures
 * from their kept pixels; and every sheet's scene built again from the reply and the states
 * kept, sent to the graphics chip, and drawn. Returns 1 where a context was had and 0 where
 * none could be.
 */
async function renew() {
  const old = app;
  const fresh = document.createElement("canvas");
  fresh.id = "stage";
  canvas.replaceWith(fresh);
  canvas = fresh;
  for (const scene of Object.values(scenes)) {
    try {
      scene.destroy();
    } catch {
      // its context is gone
    }
  }
  try {
    old.destroy();
  } catch {
    // its context is gone
  }
  app = null;
  try {
    await makeApp();
    const gl = app.renderer.gl;
    if (!gl || gl.isContextLost() || !(gl instanceof WebGL2RenderingContext)) return 0;
    layoutStage(stage.kind);
    if (atlas) atlas.renew(app.renderer);
    pictures.source = pictureSource(PIXI, pictures);
    for (const sheet of Object.keys(scenes)) {
      scenes[sheet] = buildScene(sheet);
      scenes[sheet].prime(app.renderer);
      if (indexes[sheet]) addRoundB(scenes[sheet]);
    }
    // The new context has made none of round 5b's programs yet: each scene with an index is drawn
    // once with them, as 5b's start draws it, so that the first family lit after costs no frame.
    for (const sheet of Object.keys(scenes)) {
      if (indexes[sheet]) warmRoundB(scenes[sheet]);
    }
    drawStill(scenes.mid, wakeCamera());
    return 1;
  } catch (error) {
    line("error", { part, text: String(error) });
    return 0;
  }
}

// ---------------------------------------------------------------- the session's furniture

/** Whether the harness read mains power with Low Power Mode off as it started. */
const onMains = (power) => power.source === "ac" && power.low_power === "0";

/**
 * The screen shown where the `power` line does not say mains power with Low Power Mode off: what
 * was read, how to put it right, and that Return goes on all the same, with what then has no
 * verdict: by default the words of rounds 5a and 5b, which stay as they were; round 5c gives its
 * own, since off mains power its one result with no verdict is the one about a family's frames; and
 * round 5d its own, since off mains power its results keep their verdicts and only the times beside
 * them are taken otherwise (`POWER_D`).
 */
function powerScreen(power, unjudged = "the two results of speed then have no verdict") {
  const said = [];
  if (power.source === "battery") said.push("The laptop is running on its battery.");
  else if (power.source !== "ac") said.push("The harness could not read whether the laptop is on mains power.");
  if (power.low_power === "1") said.push("Low Power Mode is on.");
  else if (power.low_power !== "0") said.push("The harness could not read whether Low Power Mode is on.");
  return `<p class="warn">${said.join(" ")}</p>
    <p>The speed of the map is measured on mains power with Low Power Mode off. Plug in the
    laptop's power adapter, and in System Settings, under Battery, set Low Power Mode to Never.
    Then close the harness with <kbd>Command</kbd> and <kbd>Q</kbd> and start it again: it reads
    both only as it starts.</p>
    <p>Or press <kbd>Return</kbd> to go on all the same. Everything is measured as it is, but
    ${unjudged}.</p>`;
}

/** An answer of the owner's, written only in a session by hand. */
function answer(name, value) {
  if (!plan.scripted) line("answer", { name, value });
}

/**
 * The owner's answer to a question, as 1 for yes and 0 for no. A scripted run, which passes
 * the question by `scripted`, N unless given, writes no answer.
 */
async function question(name, title, text, place = "low", scripted = "n") {
  show(title, `${text}<p>Press <kbd>Y</kbd> for yes or <kbd>N</kbd> for no.</p>`, place);
  const k = await key(["y", "n"], scripted);
  const value = k === "y" ? 1 : 0;
  if (name) {
    answer(name, value);
    await flush();
  }
  return value;
}

/**
 * An owner's leg: the sheet drawn at `start` behind the panel, Return, then the owner's fingers
 * move the camera, `p` kept between `min` and `max`, for `secs`. A scripted run shows the panel
 * and passes it, and makes no leg of the owner's.
 */
async function ownerLeg(name, scene, start, min, max, secs, title, html) {
  drawStill(scene, start);
  show(title, `${html}<p>Press <kbd>Return</kbd> to begin.</p>`, "low");
  await key(["Enter"], "Enter");
  if (plan.scripted) return;
  hands.slides = 0;
  hands.pinches = 0;
  setHands(scene, { ...start }, min, max);
  hands.on = true;
  await leg(name, scene, {
    secs,
    hand: true,
    pFrom: min,
    pTo: max,
    path: () => ({ ...hands.camera }),
    about: "Slide and pinch with two fingers; F for a flicker, G for something late.",
  });
  hands.on = false;
  // A line that the form does not list: how many events the fingers gave.
  line("input", { leg: name, slides: hands.slides, pinches: hands.pinches });
  await flush();
}

// ---------------------------------------------------------------- part 1: reading

/** A value moved by one step up (`by` 1) or down (-1), held to its range, on its steps. */
function stepped(value, range, by) {
  const n = Math.min(Math.round(range.most / range.step), Math.max(Math.round(range.least / range.step), Math.round(value / range.step) + by));
  return Math.round(n * range.step * 1e6) / 1e6;
}

/** The band of the reading part: the three values, the distance and the sheet, with their keys. */
function readingBand(camera, sheet) {
  const where = sheet === "day" ? "the first day's sheet" : "the sheet of 13,000 words";
  return (
    `Characters begin at ${values.readLow.toFixed(2)} and are in full at ${values.readHigh.toFixed(2)} px to a unit ([ and ]). ` +
    `Height ${values.height.toFixed(2)} (; and '). Pale ink ${values.unmet.toFixed(2)} (9 and 0). ` +
    `Now ${camera.p.toFixed(2)} px to a unit, on ${where} (Q). R: to where characters are in full. Return keeps the values.`
  );
}

/**
 * Part 1, reading (the plan's section 2, part 1, and the leg `owner-read`): the first day's
 * sheet opens as 4.7 opens a sheet; the owner reads with two fingers and with `=` and `-`, and
 * sets three values by eye: `[` and `]` the lower end of `read_px`, whose upper end stays a
 * third over it; `;` and `'` the height of a character; `9` and `0` `unmet_ink`. R brings the
 * sheet to the upper end of `read_px`, and Q changes between `day` and `mid`; each sheet opens
 * as 4.7 has it the first time it is shown, and keeps its place after. Every change of a value
 * takes effect in the next frame, since all three are uniforms, and is written as a `set` line.
 * Return keeps the values for the rest of the session, as `answer` lines and two `open` lines,
 * and the two questions are then asked on the view of `look`. A scripted run plays the presses
 * of PLAYED.
 */
async function readingPart() {
  part = "reading";
  const title = partTitle(1, "reading");
  /** Each sheet's camera in this part, from the first time it is shown. */
  const where = {};
  let sheet = "day";
  const open = (name, kept) => {
    const o = opening(scenes[name]);
    line("open", { sheet: name, p: o.p, whole_p: o.whole, how: o.how, read_high: values.readHigh, kept });
    return o;
  };
  const showSheet = (name) => {
    if (!where[name]) where[name] = { cx: 0, cy: 0, p: open(name, 0).p };
    sheet = name;
    setHands(scenes[name], where[name], furthestP(scenes[name]), P_NEAR);
  };
  showSheet("day");
  await flush();
  drawStill(scenes.day, where.day);
  show(
    title,
    `<p>The first day's sheet, in the bundled Chinese face. Read it as you like: slide with two
     fingers, pinch to come nearer or go further, or press <kbd>=</kbd> and <kbd>-</kbd>.</p>
     <p>Set three values by eye, so that the smallest characters can still be read:</p>
     <ul>
       <li><kbd>[</kbd> and <kbd>]</kbd> lower and raise the size at which characters begin to
       show, by a quarter of a px to a unit. They are in full a third above it.</li>
       <li><kbd>;</kbd> and <kbd>'</kbd> make each character smaller and larger.</li>
       <li><kbd>9</kbd> and <kbd>0</kbd> make the characters of unmet words, on the white
       tiles, paler and darker.</li>
       <li><kbd>R</kbd> brings the sheet to the size at which characters are first in full.</li>
       <li><kbd>Q</kbd> changes between the first day's sheet and a sheet of 13,000 words.</li>
     </ul>
     <p>The band beneath the sheet shows the values. The first <kbd>Return</kbd> begins the
     reading. A later <kbd>Return</kbd> keeps the values for the rest of the session, so press
     it when they are as you want them. A <kbd>Return</kbd> in the first two seconds of the
     reading does nothing, so that a press by habit does not end it. You have up to ten
     minutes.</p>
     <p>Press <kbd>Return</kbd> to begin.</p>`,
  );
  await key(["Enter"], "Enter");

  // The leg of the reading, which a scripted run runs again where the page was hidden in it (`tried`): each
  // try after the first starts from the first day's sheet as it was first opened, with no `open` line more.
  let tries = 0;
  const read = async () => {
    tries += 1;
    if (tries > 1) {
      delete where.mid;
      where.day = { cx: 0, cy: 0, p: opening(scenes.day).p };
      sheet = "day";
      setHands(scenes.day, where.day, furthestP(scenes.day), P_NEAR);
    }
    let ended = false;
    const changed = (name, value) => line("set", { name, value, at: sinceLegBegan(), p: hands.camera.p });
    /** A change of `read_px`, which moves `p_far` and so the furthest view. */
    const readTo = (low) => {
      values.readLow = low;
      values.readHigh = low * HIGH_OVER_LOW;
      hands.min = furthestP(hands.scene);
      zoomAt(hands.camera.p);
    };
    const onKey = (event) => {
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      const k = keyOf(event.code);
      const valueKey = ["[", "]", ";", "'", "9", "0"].includes(k);
      if (k === null || (event.repeat && !valueKey)) return;
      if (k === "Enter") {
        event.preventDefault();
        const at = sinceLegBegan();
        if (at < EARLY_RETURN_MS) {
          // A line that the form does not list: a Return that did nothing, too early in the leg.
          line("early", { key: "Enter", leg: "owner-read", at });
        } else {
          ended = true;
        }
      } else if (k === "[" || k === "]") {
        const next = stepped(values.readLow, READ_LOW, k === "]" ? 1 : -1);
        if (next !== values.readLow) {
          readTo(next);
          changed("read_px_low", next);
        }
      } else if (k === ";" || k === "'") {
        const next = stepped(values.height, HEIGHT, k === "'" ? 1 : -1);
        if (next !== values.height) {
          values.height = next;
          changed("char_height", next);
        }
      } else if (k === "9" || k === "0") {
        const next = stepped(values.unmet, UNMET, k === "0" ? 1 : -1);
        if (next !== values.unmet) {
          values.unmet = next;
          changed("unmet_ink", next);
        }
      } else if (k === "q") {
        showSheet(sheet === "day" ? "mid" : "day");
        changed("sheet", sheet);
      } else if (k === "r") {
        zoomAt(values.readHigh);
      }
    };
    window.addEventListener("keydown", onKey);
    hands.slides = 0;
    hands.pinches = 0;
    hands.on = true;
    /**
     * A scripted run's presses, timed from the leg's first frame, the clock by which a Return in
     * the first EARLY_RETURN_MS does nothing, so that the played Return ends the leg.
     */
    const playFrom = (k) => {
      if (!plan.scripted || k !== 0) return;
      PLAYED.forEach((pressed, n) =>
        // `later`, not `setTimeout`, so that no press of a try that is run again fires into the next.
        later(PLAYED_FROM_MS + n * PLAYED_EVERY_MS, () => {
          tell(`the key ${pressed} played in the reading part`);
          play(pressed);
        }),
      );
    };
    // The leg's least `p`, as planned: the furthest view of either sheet at the least `read_px`.
    const least = { readLow: READ_LOW.least };
    const pFrom = Math.min(furthestP(scenes.day, least), furthestP(scenes.mid, least));
    await leg("owner-read", () => scenes[sheet], {
      secs: READ_S,
      hand: true,
      pFrom,
      pTo: P_NEAR,
      path: () => (ended ? null : { ...hands.camera }),
      after: playFrom,
      band: (camera) => readingBand(camera, sheet),
    });
    hands.on = false;
    window.removeEventListener("keydown", onKey);
    // A line that the form does not list: how many events the fingers gave.
    line("input", { leg: "owner-read", slides: hands.slides, pinches: hands.pinches });
  };
  await tried(read);

  answer("read_px_low", values.readLow);
  answer("read_px_high", values.readHigh);
  answer("char_height", values.height);
  answer("unmet_ink", values.unmet);
  open("day", 1);
  open("mid", 1);
  await flush();
  tell(`the values kept: read_px ${num(values.readLow)} to ${num(values.readHigh)}, height ${num(values.height)}, unmet_ink ${num(values.unmet)}`);
  await look();
  await question(
    "readable",
    title,
    "<p>At the size where the range you set draws characters in full, they can be read. Is that so?</p>",
  );
  await question(
    "pale_readable",
    title,
    "<p>At that size, the pale characters of an unmet word are plainly paler than the black ones, and can still be read. Is that so?</p>",
  );
}

/**
 * The view the reading part's two questions are asked on (decision 5 of the repair of round 5a,
 * and the form's `look` line): once the leg `owner-read` has ended and the values are kept, the
 * sheet `mid` on its middle at the kept upper end of `read_px`, with the kept values, drawn in
 * one frame and then left still while the questions stand, their panel low beneath it. It is
 * drawn outside any leg, so nothing of it is counted in `owner-read`, and a scripted run draws
 * it as a session by hand does.
 */
async function look() {
  const scene = scenes.mid;
  const camera = { cx: 0, cy: 0, p: values.readHigh };
  drawStill(scene, camera);
  await painted();
  line("look", { sheet: scene.name, p: camera.p });
  await flush();
  const d = scene.drawn;
  tell(`the look: ${scene.name} on its middle at p ${num(camera.p)}, characters at strength ${num(scene.strengths.sr)}, ${d.chars} characters and ${d.plates} plates drawn`);
}

// ---------------------------------------------------------------- parts 2 to 4

/** Part 2, speed: five legs by themselves, then the owner's two. */
async function speedPart() {
  part = "speed";
  const title = partTitle(2, "speed");
  show(
    title,
    `<p>Nothing to do for about two minutes: the page moves the map by itself. Watch it, and
     press <kbd>F</kbd> or <kbd>G</kbd> as you see something. Then it asks for you twice.</p>
     <p>Press <kbd>Return</kbd> to begin.</p>`,
  );
  await key(["Enter"], "Enter");
  await tried(far60k);
  await tried(pinch60k);
  await tried(() => most("most-13k", scenes.mid));
  await tried(() => most("most-60k", scenes.full));
  await tried(mostWide);
  const full = scenes.full;
  const far = furthestP(full);
  await ownerLeg(
    "owner-far",
    full,
    { cx: 0, cy: 0, p: far },
    far,
    values.readLow,
    OWNER_S,
    title,
    `<p>The largest sheet, of 60,000 words, at its furthest view. For thirty seconds, move about
     it with two fingers: slide to move, and pinch to come nearer, as far as the page lets you,
     and further again.</p>`,
  );
  await question("stutter_far", title, "<p>Did the sheet stutter?</p>");
  const pMost = values.readLow * MOST_OVER_LOW;
  await ownerLeg(
    "owner-most",
    full,
    { cx: 0, cy: 0, p: pMost },
    values.readLow,
    values.readHigh,
    OWNER_S,
    title,
    "<p>The same sheet, at the size that puts the most characters on the screen. For thirty seconds, slide it with two fingers, and pinch a little.</p>",
  );
  await question("stutter_most", title, "<p>Did the sheet stutter?</p>");
}

/** Part 3, steadiness: four legs by themselves, then the owner's `owner-steady`. */
async function steadinessPart() {
  part = "steadiness";
  const title = partTitle(3, "steadiness");
  show(
    title,
    `<p>Nothing to do for about a minute: the page slides the sheet of 13,000 words slowly at
     three sizes, then pinches it from the furthest view to the nearest and back. Watch it, and
     press <kbd>F</kbd> the moment something blinks or flickers, and <kbd>G</kbd> the moment
     something comes late, or appears or goes while the sheet only slides. Then it asks for
     you.</p>
     <p>Press <kbd>Return</kbd> to begin.</p>`,
  );
  await key(["Enter"], "Enter");
  await slides();
  await tried(pinchSteps);
  const mid = scenes.mid;
  const far = furthestP(mid);
  await ownerLeg(
    "owner-steady",
    mid,
    { cx: 0, cy: 0, p: far },
    far,
    P_NEAR,
    STEADY_S,
    title,
    `<p>For sixty seconds, move about the sheet with two fingers: slide it, and pinch from the
     furthest view to the nearest and back, resting at sizes of your choice. Press <kbd>F</kbd>
     the moment something blinks or flickers, and <kbd>G</kbd> the moment something comes late,
     or appears or goes while the sheet only slides.</p>`,
  );
  await question(
    "steady",
    title,
    "<p>Nothing blinked, nothing came late, and nothing came or went while the sheet only slid. Is that so?</p>",
  );
}

/** Part 4, the marks (`owner-marks`): `mid` at its furthest view, with the regions' marks. */
async function marksPart() {
  part = "marks";
  const title = partTitle(4, "the marks");
  const mid = scenes.mid;
  const far = furthestP(mid);
  await ownerLeg(
    "owner-marks",
    mid,
    { cx: 0, cy: 0, p: far },
    far,
    values.readLow,
    OWNER_S,
    title,
    `<p>The sheet of 13,000 words at its furthest view, with the marks of its regions: each a
     picture on a round disc. The pictures are stand-ins, drawn for the design, and not the
     program's own. For thirty seconds, look at them. You may slide, and pinch a little nearer,
     but not as far as the characters.</p>`,
  );
  await question("marks_clear", title, "<p>The marks read as marks, and not as clutter. Is that so?</p>");
}

// ---------------------------------------------------------------- part 5: sleep

/**
 * A scripted run's trials of what the sleep part of the owner's session reaches: a context
 * lost by WebGL's own extension and restored, and one lost and not restored, where the drawing
 * is made again from what the page keeps. Each compares the known pixels after with those
 * before. They write lines that the form does not list (`trial-restore`, `trial-renew`), and
 * no `context` line.
 */
async function contextTrials() {
  part = "context-trial";
  const before = knownPixels();
  await nextFrame();
  clearContextSeen();
  let started = performance.now();
  let lose = app.renderer.gl.getExtension("WEBGL_lose_context");
  if (!lose) {
    line("trial-restore", { lost: 0, restored: 0, pixel_ok: 0, extension: 0 });
    await flush();
    return;
  }
  lose.loseContext();
  const lost = await waitForContext("lost", 3000);
  lose.restoreContext();
  const restored = await waitForContext("restored", 10000);
  await nextFrame();
  const back = restored ? knownPixels() : null;
  line("trial-restore", {
    lost,
    restored,
    pixel_ok: sameKnown(before, back),
    before: (before ?? []).join(","),
    after: (back ?? []).join(","),
    ms: performance.now() - started,
  });
  await flush();

  await nextFrame();
  clearContextSeen();
  started = performance.now();
  lose = app.renderer.gl.getExtension("WEBGL_lose_context");
  lose.loseContext();
  const lostAgain = await waitForContext("lost", 3000);
  const had = await renew();
  await nextFrame();
  const renewed = had ? knownPixels() : null;
  line("trial-renew", {
    lost: lostAgain,
    renewed: had,
    pixel_ok: sameKnown(before, renewed),
    before: (before ?? []).join(","),
    after: (renewed ?? []).join(","),
    ms: performance.now() - started,
  });
  await flush();
  tell("the trials of the context are made");
}

/**
 * Part 5, sleep (statement 4): the key S puts the machine to sleep through `pmset sleepnow`;
 * after waking the page waits for the context to come back, makes it anew where it did not,
 * compares the known pixels with those read before, runs the leg `wake`, asks whether the sheet
 * was there, and writes the `context` line. A scripted run makes the trials of the context in
 * its place, and passes the panel by N, which leaves the sleep out.
 */
async function sleepPart(title) {
  part = "sleep";
  if (plan.scripted) await contextTrials();
  part = "sleep";
  const before = knownPixels();
  show(
    title,
    `<p>The sheet is drawn above this box. Press <kbd>S</kbd> and the harness puts the machine
     to sleep. When the screen has gone dark, wait about ten seconds, then wake the machine with
     a key, and unlock it if it asks. Look at once whether the sheet is there, and wait: the page
     goes on by itself after a few seconds.</p>
     <p>If the machine does not sleep, press <kbd>N</kbd> to leave this part out.</p>`,
    "low",
  );
  const k = await key(["s", "n"], "n");
  if (k === "n") {
    line("sleep", { slept: 0 });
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
  // sleep, seen by this loop or by an event of the context or of the page, whichever comes first.
  watch.on = true;
  watch.last = Date.now();
  watch.gap = 0;
  watch.wokeAt = null;
  watch.hidden = false;
  while (watch.wokeAt === null && !left) {
    await wait(200);
    tick();
  }
  watch.on = false;
  if (watch.wokeAt === null) {
    line("sleep", { slept: 0, refused: refused ? 1 : 0 });
    await flush();
    return;
  }
  // Awake once the page is shown again and the web view gives it a frame: behind a lock screen
  // the page is hidden when it wakes, and no frame comes until it is shown.
  await nextFrame();
  const lockScreen = watch.hidden ? 1 : 0;
  const woke = performance.now();
  show(title, "<p>Welcome back. Nothing to do: wait a few seconds.</p>", "low");
  await wait(RESTORE_WAIT_MS);
  part = "sleep-after";
  const gl = app.renderer.gl;
  const lost = contextSeen.lost > 0 || gl.isContextLost() ? 1 : 0;
  const restored = contextSeen.restored > 0 && !gl.isContextLost() ? 1 : 0;
  let renewed = 0;
  let noContext = 0;
  if (lost && !restored) {
    renewed = 1;
    if (!(await renew())) noContext = 1;
  }
  await nextFrame();
  const after = noContext ? null : knownPixels();
  const pixelOk = sameKnown(before, after);
  line("sleep", {
    slept: 1,
    gap_ms: watch.gap,
    wait_ms: performance.now() - woke,
    refused: refused ? 1 : 0,
    before: (before ?? []).join(","),
    after: (after ?? []).join(","),
  });
  await flush();
  if (!noContext) {
    const camera = wakeCamera();
    await leg("wake", scenes.mid, { secs: WAKE_S, pFrom: camera.p, pTo: camera.p, path: () => ({ ...camera }) });
  }
  const sheetBack = await question(
    "sheet_back",
    title,
    "<p>When the screen came back, was the sheet there, drawn as it was before the sleep?</p>",
  );
  line("context", {
    lost,
    restored,
    renewed,
    renewed_ok: renewed ? (noContext ? 0 : pixelOk) : 1,
    pixel_ok: pixelOk,
    lock_screen: lockScreen,
    no_context: noContext,
  });
  await flush();
  return sheetBack;
}

/**
 * `--sleep`: the sleep part alone, so that a sleep that went wrong does not cost the owner the
 * whole session again. It needs the sheet `mid`, asked for once and written into no `reply`
 * line, and its scene, with the plates, the squares and the marks and no atlas. Its session
 * holds statement 4 alone, with the line `alone part=sleep`.
 */
async function sleepAlone() {
  show(
    "F.6: the sleep part alone",
    `<p>This session measures one part of the map's test alone: whether the sheet is drawn again
     after the machine sleeps. It takes about two minutes.</p>
     <p>Press <kbd>Return</kbd> to begin. The window goes to full screen.</p>`,
  );
  await key(["Enter"], "Enter");
  if (!plan.scripted) {
    await invoke("set_full", { on: true });
    await settle();
  }
  line("alone", { part: "sleep" });
  part = "start";
  show("Starting", "<p>Nothing to do: wait a few seconds.</p>");
  await painted();
  await makeApp();
  layoutStage("file07");
  sheetLines();
  await flush();
  replies.mid = (await ask("mid", "json")).reply;
  states.mid = await invoke("map_states", { sheet: "mid" });
  makePictures();
  // No trial is made here: the means is the one the trial chose on this machine.
  scenes.mid = buildScene("mid");
  scenes.mid.prime(app.renderer);
  drawStill(scenes.mid, wakeCamera());
  await sleepPart("The sleep part alone");
  await done();
}

// ---------------------------------------------------------------- the session

/**
 * The six settings of the trackpad, by the names of the `trackpad` line's fields, in its order: round
 * 5c's four, then `clicking` and `clicking_bt`, whether "Tap to click" is on for the built-in and the
 * Bluetooth trackpad (round 5d; the plan of round 5d, section 3).
 */
const TRACKPAD = ["force_suppressed", "actuate_detents", "actuation_strength", "first_click_threshold", "clicking", "clicking_bt"];

/**
 * The three `sheet` lines, as the application made the sheets, and after them the `trackpad` line
 * (round 5c, with two fields more from round 5d; harness/F.6/SESSION.md): six of the system's settings
 * of the trackpad as the application read them as it started and gave them with `pad_hello`, each a
 * whole number, or `none` where it was absent, could not be read or took too long. Once in every start
 * with a window. No rule reads them, and nothing is changed by them.
 */
function sheetLines() {
  for (const each of plan.sheets) raw(each);
  const read = (hello && hello.trackpad) || {};
  line("trackpad", Object.fromEntries(TRACKPAD.map((name) => [name, Number.isInteger(read[name]) ? read[name] : "none"])));
}

/**
 * The start lines that follow the introduction: the stage, the face, the sheets, the trial of
 * the scene's means, the atlas and the marks' pictures.
 */
async function startParts(face) {
  await makeApp();
  layoutStage("file07");
  line("face", face.fields);
  sheetLines();
  await flush();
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
  makePictures();
}

/**
 * Round 5a's session (`--sitting 5a`), or a scripted run's, in the parts of the plan of round
 * five, section 2; a scripted run then goes on to round 5b's parts, then to round 5c's, and then
 * to round 5d's. A
 * scripted run shows each panel for a moment and passes it through the same function as the key;
 * it makes no leg of the owner's, writes no answer, never goes to full screen and never sleeps, and
 * ends by itself.
 */
async function session(face) {
  const { scripted } = plan;
  if (!onMains(plan.power)) {
    show("Mains power", powerScreen(plan.power));
    await key(["Enter"], "Enter");
  }
  show(
    "F.6: the map at full size",
    `<p>This session measures whether the map of file 08 can be drawn at full size on this
     laptop: the speed of a sheet of 60,000 words, whether anything blinks or comes late while
     the sheet moves, the reading of the bundled Chinese face, the regions' marks, and the
     drawing after the machine sleeps. It takes about twenty minutes, in five parts. Most of it
     needs nothing but waiting; the page says when it needs you.</p>
     <p>Whenever the map moves, by itself or by your fingers, press <kbd>F</kbd> the moment
     something blinks or flickers, and <kbd>G</kbd> the moment something comes late, or appears
     or goes while the sheet only slides. Press them as often as you see it.</p>
     <p>Before you begin: the laptop on mains power with Low Power Mode off, on its own display,
     other applications closed, and nothing of the build running.</p>
     <p>Press <kbd>Return</kbd> to begin. The window goes to full screen.</p>`,
  );
  await key(["Enter"], "Enter");
  if (!scripted) {
    await invoke("set_full", { on: true });
    await settle();
  }
  await startParts(face);
  part = "start";
  show("Starting", "<p>Nothing to do: wait while the page prepares the sheets, about a minute.</p>");
  await painted();
  await askReplies();
  await makeScenes();
  hide();
  part = "shader";
  await tried(shaderCheck);
  await readingPart();
  await speedPart();
  await steadinessPart();
  await marksPart();
  await sleepPart(partTitle(5, "sleep"));
  if (plan.round === "all") {
    beginRoundB();
    await makeIndexes();
    if (!(await roundBParts())) return;
    if (!(await roundCParts())) return;
    if (!(await roundDParts())) return;
  }
  await done();
}

// ---------------------------------------------------------------- round 5b

/**
 * The parts of round 5b after its start, in the order of the plan of round 5b, section 2: each
 * an async function, run in turn in the owner's session of 5b and, after 5a's parts, in a
 * scripted run. A part that gives `false` has ended the session itself (the trial's pointer, or
 * Escape's, did not come back), and no part follows it.
 */
const ROUND_B_PARTS = [looksPart, familiesPart, wayOutPart, movingPart, namedPart, familyPart];

/**
 * Round 5b begins: the `kept` line, once, and every leg from here on runs on `KEPT`, whatever
 * the reading part of 5a set in a scripted run.
 */
function beginRoundB() {
  keptLine();
  Object.assign(values, KEPT);
  padBand.on = true;
  showHold();
}

/** The `kept` line: the values every leg of rounds 5b, 5c and 5d runs on, with `family_rest_ms` and `fade_ms`. */
function keptLine() {
  const { marksLow, marksHigh, pFar } = marksOf(KEPT);
  line("kept", {
    read_low: KEPT.readLow,
    read_high: KEPT.readHigh,
    height: KEPT.height,
    unmet: KEPT.unmet,
    marks_low: marksLow,
    marks_high: marksHigh,
    p_far: pFar,
    family_rest_ms: FAMILY_REST_MS,
    fade_ms: FADE_MS,
  });
}

/** Round 5b's parts, in turn. Gives whether they all came to their end. */
async function roundBParts() {
  await flush();
  for (const each of ROUND_B_PARTS) {
    if ((await each()) === false) return false;
  }
  return true;
}

/**
 * Round 5b's start, once the scenes of `sheets` stand: for each, the table of which tile holds each
 * step (file 08 section 4.15, "Which tile is under a point"), and the scene's lines round a tile.
 */
async function makeIndexes(sheets = ["mid", "full"]) {
  for (const sheet of sheets) {
    const scene = scenes[sheet];
    const hit = new HitTable(scene.ti, scene.tj, scene.tw);
    const family = new FamilyIndex(scene, states[sheet]);
    indexes[sheet] = { hit, family };
    const buffersMs = addRoundB(scene);
    const node = (t) => (t >= 0 ? scene.reply.tiles[t].node : "none");
    line("index", {
      sheet,
      steps: hit.steps,
      hit_ms: hit.ms,
      chars: family.chars,
      family_ms: family.ms,
      capacity: family.capacity,
      buffers_ms: buffersMs,
      near: family.near,
      near_tile: node(family.nearTile),
      max: family.max,
      max_tile: node(family.maxTile),
    });
  }
  for (const sheet of sheets) warmRoundB(scenes[sheet]);
  await flush();
}

/**
 * Draws one frame of `scene` with every program that round 5b adds, before any leg: the families
 * at a strength that shows nothing, threads under and over the plates and bars and knots, and the
 * ring, round 5c's heavier ring and the selection line round tiles off the stage. The graphics chip
 * makes what it needs to draw with a program the first time it draws with it, and a leg's frame
 * should not be that time.
 */
function warmRoundB(scene) {
  const index = indexes[scene.name].family;
  const tile = index.nearTile >= 0 ? index.nearTile : 0;
  const camera = onTile(scene, tile, values.readLow);
  // The tile whose block stands furthest from the camera, which is off the stage at this size.
  let far = 0;
  let most = -1;
  for (let k = 0; k < scene.count; k++) {
    const d = Math.abs(scene.ti[k] - camera.cx) + Math.abs(2 * scene.tj[k] - camera.cy);
    if (d > most) {
      most = d;
      far = k;
    }
  }
  scene.lights.warm(tile);
  scene.selected = far;
  scene.named = far;
  drawStill(scene, camera);
  // The ring is not drawn on the tile selected: a second frame with it on the tile alone, and a
  // third with round 5c's heavier ring in its place.
  scene.selected = -1;
  drawStill(scene, camera);
  scene.namedRing = "heavy";
  drawStill(scene, camera);
  scene.namedRing = "thin";
  scene.lights.reset(-1);
  scene.named = -1;
}

/** The camera with `tile` of `scene` at the stage's centre, at `p`. */
function onTile(scene, tile, p) {
  return { cx: scene.ti[tile] + scene.tw[tile] / 2, cy: 2 * scene.tj[tile] + 1, p };
}

/**
 * What round 5b adds to a scene that has an index: its lines round a tile, and its families'
 * buffers, made at the index's capacity. Returns the time to make the buffers, in ms.
 */
function addRoundB(scene) {
  scene.addMarkers(app.renderer);
  return scene.addFamilies(app.renderer, indexes[scene.name].family, FADE_MS);
}

// ---------------------------------------------------------------- the looks (round 5b, part 0)

/**
 * The two looks that end part 0 (the plan of round 5b, section 2, with the lead's decisions 2 and
 * 4), each drawn still, outside any leg, with its panel low beneath it: `mid` on its middle at 7 px
 * to a unit, the upper end of `read_px`, drawn from the atlas of 0.8, and the answer
 * `readable_kept` (question O5); then the first day's sheet on its middle at `p_far`, 3.5 px to a
 * unit, and the answer `marks_far_clear`. A scripted run draws both and passes their questions.
 */
async function looksPart() {
  part = "looks";
  await setPadPart(0);
  const title = "Two looks before the parts";
  const p = KEPT.readHigh;
  drawStill(scenes.mid, { cx: 0, cy: 0, p });
  await painted();
  line("look", { sheet: "mid", p });
  await flush();
  await question(
    "readable_kept",
    title,
    "<p>The characters are now drawn at the height you kept, and no longer scaled down to it. Can they still be read?</p>",
  );
  const { pFar } = marksOf(KEPT);
  drawStill(scenes.day, { cx: 0, cy: 0, p: pFar });
  await painted();
  line("look", { sheet: "day", p: pFar });
  await flush();
  await question(
    "marks_far_clear",
    title,
    "<p>This is the first day's sheet from as far out as it can be seen. Are the regions' pictures clear, and not crowded together?</p>",
  );
  return true;
}

// ---------------------------------------------------------------- the families (round 5b, part 1)

/** How long a family leg keeps a family in full before it lets the tile go, in ms. */
const KEPT_IN_FULL_MS = 600;
/** How long a family leg then stands with nothing selected, in ms. */
const NONE_SELECTED_MS = 400;
/** The size of `family-near` and of `family-max`'s first cycles: 12 px to a unit. */
const FAMILY_P = 12;

/**
 * A family leg (the plan of round 5b, section 3): `full`, still, with its tile selected by the
 * page's script, held for `family_rest_ms` until its families light, kept 600 ms after they are
 * in full, then nothing selected for 400 ms, and again. `stages` are `{ camera, cycles }`, in turn;
 * the camera changes by a step, in one frame, from one to the next. The selection is made and let
 * go in the frame's script before the frame is drawn, so the rest is timed on the frames' own
 * clock, as a finger's would be.
 */
async function familyLeg(name, tile, stages) {
  const scene = scenes.full;
  const lights = scene.lights;
  let s = 0;
  let cycle = 0;
  /** `select`, `lighting` (until the families are in full), `kept`, or `none`. */
  let phase = "select";
  let since = 0;
  const ahead = (k, at) => {
    if (phase === "select") {
      select(scene, tile, "script", at);
      phase = "lighting";
    } else if (phase === "lighting" && lights.inFull(tile)) {
      phase = "kept";
      since = at;
    } else if (phase === "kept" && at - since >= KEPT_IN_FULL_MS) {
      select(scene, -1, "script", at);
      phase = "none";
      since = at;
    } else if (phase === "none" && at - since >= NONE_SELECTED_MS) {
      cycle += 1;
      if (cycle === stages[s].cycles) {
        s += 1;
        cycle = 0;
      }
      phase = s === stages.length ? "done" : "select";
    }
  };
  // A scripted run reads back, once a leg, the middle of a bar in the first frame that draws the
  // families in full where one is on the stage: it is to be Azurite. A line the form does not list.
  let checked = false;
  const after = (k, at, camera) => {
    if (!plan.scripted || checked || phase !== "kept") return;
    checked = true;
    const bar = lights.barOnStage(stage, camera, 8);
    if (!bar) {
      line("family-check", { leg: name, what: "bar", got: "none" });
      return;
    }
    const got = readPixel(app.renderer, bar.sx, bar.sy);
    const diff = Math.max(...AZURITE.map((c, q) => Math.abs(got[q] - c)));
    line("family-check", { leg: name, what: "bar", p: camera.p, got: Array.from(got.subarray(0, 3)).join(","), diff });
  };
  scene.selected = -1;
  await leg(name, scene, {
    secs: 0,
    pFrom: stages[0].camera.p,
    pTo: stages[stages.length - 1].camera.p,
    roundB: true,
    families: true,
    before: ahead,
    after,
    path: () => (phase === "done" ? null : stages[s].camera),
    band: () => null,
  });
  scene.selected = -1;
}

/** The cycles of `family-long` (the plan of round 5c, section 3): thirty, and three in a scripted run. */
const LONG_CYCLES = 30;
const SCRIPTED_LONG_CYCLES = 3;

/**
 * `family-near`, `family-far` and `family-max` (the plan of round 5b, section 3): the family
 * nearest a hundred words, at 12 px to a unit with its tile at the centre and at the furthest
 * view on the sheet's middle, five cycles each; and the largest family, two cycles at 12 px to a
 * unit with its tile at the centre and then two at the furthest view. A scripted run gives the
 * first two two cycles each and the last one at each size. Round 5c runs them again as they were,
 * and then, where `long`, `family-long` (the plan of round 5c, section 3): the cycle of `family-far`
 * on the same tile, at the furthest view on the sheet's middle, thirty times, and three in a
 * scripted run.
 */
async function familyLegs(long = false) {
  const scene = scenes.full;
  const index = indexes.full.family;
  const far = { cx: 0, cy: 0, p: furthestP(scene) };
  const cycles = plan.scripted ? 2 : 5;
  const maxCycles = plan.scripted ? 1 : 2;
  await tried(() => familyLeg("family-near", index.nearTile, [{ camera: onTile(scene, index.nearTile, FAMILY_P), cycles }]));
  await tried(() => familyLeg("family-far", index.nearTile, [{ camera: far, cycles }]));
  await tried(() =>
    familyLeg("family-max", index.maxTile, [
      { camera: onTile(scene, index.maxTile, FAMILY_P), cycles: maxCycles },
      { camera: far, cycles: maxCycles },
    ]),
  );
  if (!long) return;
  const longCycles = plan.scripted ? SCRIPTED_LONG_CYCLES : LONG_CYCLES;
  await tried(() => familyLeg("family-long", index.nearTile, [{ camera: far, cycles: longCycles }]));
}

// ---------------------------------------------------------------- the events (round 5b, part 1)

/** The channel's events of `events-60k` in a second, scroll and magnify by turns (the plan of round 5b, section 3). */
const EVENTS_PER_S = 120;
/** The slide a scripted run plays to check its sign, in points (the plan of round 5b, section 6). */
const SCROLL_CHECK_PT = 100;

/**
 * The made-up events of `events-60k`, for `play_events`: over `secs`, 120 a second, a slide and a
 * pinch by turns, each at its time in ms from the first. The pinches bring `p` from `from` to `to`,
 * `p_near` unless given, and back as `pinch-60k`'s path does (`p = from * (to / from) ^ there(at /
 * total)`), each `by` the step from the size the pinch before reached, about the stage's middle,
 * which the application gives a pinch with no two touches; the slides move the sheet round a circle
 * a quarter of the stage across, each the step in points of the content from where the slide before
 * left it. A scripted run's `pad-far` and `pad-most` are moved by the same, within their own sizes.
 */
function eventsOf(from, secs, to = P_NEAR) {
  const total = secs * 1000;
  const n = Math.round(secs * EVENTS_PER_S);
  const r = stage.width / 8;
  const pAt = (t) => from * (to / from) ** there(Math.min(t / total, 1));
  const offsetAt = (t) => {
    const a = (2 * Math.PI * t) / total;
    return { x: r * (Math.cos(a) - 1), y: r * Math.sin(a) };
  };
  const events = [];
  let p = from;
  let o = { x: 0, y: 0 };
  for (let i = 0; i < n; i++) {
    const t = ((i + 1) * 1000) / EVENTS_PER_S;
    if (i % 2 === 0) {
      const next = offsetAt(t);
      events.push({ after_ms: t, kind: "scroll", dx: next.x - o.x, dy: next.y - o.y });
      o = next;
    } else {
      const next = pAt(t);
      events.push({ after_ms: t, kind: "magnify", by: next / p - 1 });
      p = next;
    }
  }
  return events;
}

/**
 * `events-60k` (the plan of round 5b, section 3): `full` moved by the channel's events alone, made
 * up by the application (`play_events`) on the main thread and sent on the channel as the
 * trackpad's would be, from the furthest view to `p_near` and back while the sheet slides round a
 * circle. The camera of each frame is what the events made of it. Hands off.
 */
async function events60k() {
  const scene = scenes.full;
  const from = furthestP(scene);
  const secs = legSecs();
  const camera = { cx: 0, cy: 0, p: from };
  setHands(scene, camera, from, P_NEAR);
  const events = eventsOf(from, secs);
  let played = false;
  await leg("events-60k", scene, {
    secs,
    pFrom: from,
    pTo: P_NEAR,
    roundB: true,
    moves: true,
    before: () => {
      if (played) return;
      played = true;
      invoke("play_events", { events }).then((n) => line("played", { what: "events", leg: "events-60k", n }), failed);
    },
    path: () => ({ ...hands.camera }),
  });
}

/**
 * Plays one slide or pinch, `{ kind: "scroll", dx, dy }` or `{ kind: "magnify", by }`, through the
 * application (`play_events`, then `take_scroll` or `take_magnify`), and applies it when it comes back
 * on the channel as `events-60k` applies its own, to the owner's hands' camera. The pen's messages that
 * come meanwhile go to `pen`, where given, and the probe is left with it. Gives 1 where the event came
 * back within two seconds, else 0.
 */
async function playMove(event, pen = null) {
  let came = 0;
  const arrived = new Promise((resolve) => {
    probe = {
      pen,
      move: (message) => {
        probe = { pen, move: null };
        came = 1;
        movesLeg = true;
        onMove(message);
        movesLeg = false;
        resolve();
      },
    };
  });
  const n = await invoke("play_events", { events: [{ after_ms: 0, ...event }] });
  line("played", { what: "events", leg: "none", n });
  await Promise.race([arrived, wait(2000)]);
  probe = pen ? { pen, move: null } : null;
  return came;
}

/**
 * A scripted run's checks of a slide's sign (the plan of round 5b, section 6, "The pad's moves";
 * harness/F.6/SESSION.md, "The lines of a scripted run alone"): one scroll of +100 points across, then
 * one of +100 points down, each played by the application and applied as `events-60k` applies its
 * slides. A slide moves the content with the fingers by what the system says (file 08 section 4.8,
 * file 03 section 3.1), so the first moves the sheet's middle right on the stage and the second moves
 * it down. Each writes its `scroll-check` line, with how far the middle moved, in px.
 */
async function scrollChecks() {
  const scene = scenes.full;
  const camera = { cx: 0, cy: 0, p: FAMILY_P };
  setHands(scene, camera, furthestP(scene), P_NEAR);
  const middleX = () => stage.width / 2 - camera.cx * camera.p;
  const middleY = () => stage.height / 2 - camera.cy * camera.p;
  const left = middleX();
  const across = await playMove({ kind: "scroll", dx: SCROLL_CHECK_PT, dy: 0 });
  const right = middleX() - left;
  line("scroll-check", { dx: SCROLL_CHECK_PT, came: across, moved_px: right, right: right > 0 ? 1 : 0 });
  const top = middleY();
  const downward = await playMove({ kind: "scroll", dx: 0, dy: SCROLL_CHECK_PT });
  const down = middleY() - top;
  line("scroll-check", { dx: 0, dy: SCROLL_CHECK_PT, came: downward, moved_px: down, down: down > 0 ? 1 : 0 });
  await flush();
}

/**
 * The pinch-check's point, as fractions of the stage from its upper left: a quarter of the stage's
 * width and of its height from its middle. Its two fingers lie an eighth of the trackpad's width to
 * either side of it, and its pinch makes `p` half as large again.
 */
const PINCH_CHECK_AT = { x: 0.75, y: 0.75 };
const PINCH_CHECK_SPREAD = 0.125;
const PINCH_CHECK_BY = 0.5;

/**
 * A scripted run's check of a pinch's point (the plan of round 5b, section 6, "The pad's moves", and its
 * risk 10; harness/F.6/SESSION.md, "The lines of a scripted run alone"). Two fingers are played down
 * about a point of the trackpad off its middle, given from its lower left as AppKit gives a touch; one
 * magnify is played through the application, which takes its point midway between them, flipped as a
 * touch's is; and the pinch is applied as `events-60k` applies its own. The point of the sheet that lay
 * under the fingers is to lie under them still. The fingers' pen messages (the first's `down`, the
 * `cancel` that the second brings) are taken here and select nothing. Its `pinch-check` line gives the
 * point, `p` before and after, and how far that point of the sheet moved on the stage, in px.
 */
async function pinchCheck() {
  const scene = scenes.full;
  const camera = { cx: 0, cy: 0, p: FAMILY_P };
  setHands(scene, camera, furthestP(scene), P_NEAR);
  const at = PINCH_CHECK_AT;
  const fingers = (phase) => [
    { id: 1, phase, x: at.x - PINCH_CHECK_SPREAD, y: 1 - at.y },
    { id: 2, phase, x: at.x + PINCH_CHECK_SPREAD, y: 1 - at.y },
  ];
  let bothDown = null;
  const cancelled = new Promise((resolve) => {
    bothDown = resolve;
  });
  const pen = (event) => {
    if (event.kind === "cancel") bothDown();
  };
  probe = { pen, move: null };
  let n = await invoke("play_touches", { touches: fingers("began") });
  line("played", { what: "touches", leg: "none", n });
  // The second finger's `cancel` says that both are down in the application, where the pinch takes its point.
  await Promise.race([cancelled, wait(2000)]);
  const before = { ...camera };
  const under = padToSheet(at.x, at.y, before, stage);
  await playMove({ kind: "magnify", by: PINCH_CHECK_BY }, pen);
  const now = sheetToPad(under.x, under.y, camera, stage);
  const moved = Math.hypot((now.x - at.x) * stage.width, (now.y - at.y) * stage.height);
  n = await invoke("play_touches", { touches: fingers("ended") });
  line("played", { what: "touches", leg: "none", n });
  probe = null;
  line("pinch-check", {
    x: at.x,
    y: at.y,
    p_before: before.p,
    p_after: camera.p,
    moved_px: moved,
    held: moved < 1 && camera.p !== before.p ? 1 : 0,
  });
  await flush();
}

/**
 * Part 1, the families and the events by themselves (the plan of round 5b, section 2), hands
 * off: `events-60k`, then the family legs. The panel's words are the sitting's to settle (step 8),
 * and a scripted run passes it by Return and, before `events-60k`, checks the sign of a slide across
 * and down and the point of a pinch.
 */
async function familiesPart() {
  part = "families";
  await setPadPart(1);
  const title = partTitle(1, "families and events");
  show(
    title,
    `<p>Nothing to do for about a minute. First the page moves the largest sheet by itself. Then
     the sheet stands still and the words of one family light up in blue and go out again, over
     and over: that coming and going is meant. Watch it all, and press <kbd>F</kbd> if something
     flickers, and <kbd>G</kbd> if something comes late, or comes or goes while the sheet only
     slides, other than those blue lines.</p>
     <p>Press <kbd>Return</kbd> to begin.</p>`,
    "low",
  );
  await key(["Enter"], "Enter");
  if (plan.scripted) {
    await scrollChecks();
    await pinchCheck();
  }
  await tried(events60k);
  await familyLegs();
}


// ---------------------------------------------------------------- the way out (round 5b, part 2)

/** The virtual key codes of T and Escape, as AppKit gives them (`keys.rs`). */
const KEY_T = 17;
const KEY_ESCAPE = 53;

/** What waits for the application's next refusal of a hold, or null. */
let refusedWaiter = null;

/** The application refused a hold, with its reason: a `refused` line (harness/F.6/SESSION.md). */
function onRefused(message) {
  line("refused", { why: message.why });
  if (refusedWaiter) refusedWaiter(message);
}

// ---------------------------------------------------------------- the pad held (round 5b)

/** Text from the application, written into a panel as text and never as markup. */
function plain(text) {
  return String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

/** What let the pad go, as the panel that follows says it, from the cause of its `mode` message. */
function causeWords(cause) {
  switch (cause) {
    case "escape":
      return "Escape";
    case "idle":
      return "sixty seconds without a touch or a key";
    case "focus":
      return "the window losing the keyboard";
    case "sleep":
      return "the machine going to sleep";
    case "trial":
      return "the trial's end";
    case "watcher_lost":
      return "the watcher stopping";
    default:
      return `"${plain(cause ?? "nothing said")}"`;
  }
}

/**
 * Waits for one of `keys` (as `keyOf` names them), as `key` does, but may be given up: gives the
 * promise of the key and `cancel`, which takes the listener away. It shows no panel and passes
 * nothing in a scripted run.
 */
function keyWait(keys) {
  let on = null;
  const promise = new Promise((resolve) => {
    on = (event) => {
      if (event.metaKey || event.ctrlKey || event.altKey) return;
      const k = keyOf(event.code);
      if (!keys.includes(k) || event.repeat) return;
      event.preventDefault();
      window.removeEventListener("keydown", on);
      resolve(k);
    };
    window.addEventListener("keydown", on);
  });
  return { promise, cancel: () => window.removeEventListener("keydown", on) };
}

/** The application's next hold, as `onMode` hears it. */
function nextHold() {
  return new Promise((resolve) => {
    hold.onHeld = (value) => {
      hold.onHeld = null;
      resolve(value);
    };
  });
}

/** The pad's let-go: its `mode` message, at once where the pad is not held. */
function letGoHeard() {
  if (!hold.on) return Promise.resolve(hold.last);
  return new Promise((resolve) => {
    hold.onLetGo = (message) => {
      hold.onLetGo = null;
      resolve(message);
    };
  });
}

/**
 * The page lets the pad go where it is held (`leave_write_mode`), and waits, three seconds at most,
 * until the application says so, so that its `pad on=0 cause=page` line stands before what follows.
 */
async function letGo() {
  if (!hold.on) return;
  const gone = letGoHeard();
  await invoke("leave_write_mode");
  await Promise.race([gone, wait(3000)]);
  hold.onLetGo = null;
}

/**
 * A panel that asks for T (the plan of round 5b, section 2, "How the pad is held across the
 * parts"): it shows `html`, which says "Press T", tells the application that the page asks for a
 * hold (`pad_ask`), and waits for the hold. One ask allows one hold, and the ask is withdrawn as the
 * panel is left. A refused T changes the panel to say why, and offers the way on: N to leave the
 * leg out where `leave`, else Return to close the harness. Where `leave` and `offered`, N is offered
 * from the first. Gives `held`, `left` (N) or `close` (Return). A scripted run shows the panel, passes
 * it by T with its `panel` line, asks for nothing and holds nothing, and gives `held`.
 */
async function askHold(title, html, { leave = false, offered = false } = {}) {
  const leaveText = leave && offered ? "<p>Or press <kbd>N</kbd> to leave it out.</p>" : "";
  show(title, `${html}${leaveText}`, "low");
  if (plan.scripted) {
    await wait(PANEL_MS);
    line("panel", { title, key: "T" });
    tell(`the panel "${title}" passed by the key T, which holds nothing in a scripted run`);
    return "held";
  }
  const otherKey = leave ? "n" : "Enter";
  let keyed = null;
  let other = null;
  const otherPressed = new Promise((resolve) => {
    other = resolve;
  });
  const listen = () => {
    if (keyed) return;
    keyed = keyWait([otherKey]);
    keyed.promise.then(other);
  };
  if (leave && offered) listen();
  refusedWaiter = (message) => {
    listen();
    const then = leave
      ? "press <kbd>T</kbd> to try again, or <kbd>N</kbd> to leave it out"
      : "press <kbd>T</kbd> to try again, or <kbd>Return</kbd> to close the harness";
    show(title, `${html}<p class="warn">The pad was not held: ${plain(message.why)}. Tell the lead what this says, and ${then}.</p>`, "low");
  };
  hold.asked = true;
  const held = nextHold();
  await invoke("pad_ask", { on: true });
  const got = await Promise.race([held, otherPressed]);
  refusedWaiter = null;
  if (keyed) keyed.cancel();
  hold.onHeld = null;
  hold.asked = false;
  await invoke("pad_ask", { on: false });
  if (got === "held") return "held";
  return got === "n" ? "left" : "close";
}

/**
 * An owner's leg with the pad held (the plan of round 5b, section 2): the panel that asks for T,
 * then `run`, the leg, once the pad is held, and the pad let go by the page after the leg's last
 * frame. Where the pad was let go by anything else between the hold and the leg's last frame, the
 * leg is cut short (it ends at once, `leg`), and the panel says what let it go: T runs it again from
 * its beginning, whole, or N leaves it out. Gives whether a run of the leg came to its end.
 */
async function padLeg(title, html, run) {
  let cut = null;
  for (;;) {
    const said = cut === null ? "" : `<p class="warn">The pad was let go by ${causeWords(cut)} before the leg ended, so the leg was left.</p>`;
    const got = await askHold(title, `${said}${html}`, { leave: true, offered: cut !== null });
    if (got !== "held") return false;
    hold.cut = null;
    hold.leg = true;
    if (plan.scripted) await tried(run);
    else if (hold.on) await run();
    else hold.cut = (hold.last && hold.last.cause) || "none";
    hold.leg = false;
    cut = hold.cut;
    hold.cut = null;
    await letGo();
    if (cut === null) return true;
  }
}

/** The way out, whole, as the sheet gives it (harness/F.6/README.md, "The way out"). */
const WAY_OUT = `<ol>
  <li>Press <kbd>Escape</kbd>. The harness lets the pad go and gives the pointer back, at every press.</li>
  <li>Wait 60 seconds without touching the trackpad or pressing a key: the harness lets go by itself.</li>
  <li>While the harness's window is in front, press <kbd>Option-Shift-Command-Escape</kbd> and hold it
    for about three seconds: it quits the application in front at once.</li>
  <li>Press <kbd>Command-Tab</kbd> to the terminal that started the harness (the harness lets go when its
    window is no longer in front), and press <kbd>Control-C</kbd> there.</li>
  <li>Press <kbd>Option-Command-Escape</kbd>, which opens the Force Quit window.</li>
  <li>In the terminal, from the top folder of the repository, run
    <code>harness/F.6/app/target/release/f6-restore</code>, which attaches and shows the pointer.</li>
  <li>Press <kbd>Option-Shift-Command-Q</kbd>, which logs you out at once and closes every application.</li>
  <li>Hold the power button until the machine turns off.</li>
</ol>`;

/**
 * Where the owner said that the pointer did not come back (after the trial, or after Escape): the
 * application refuses every later hold in this start and tells the watcher to watch the pointer
 * once the harness ends (`trial_not_back`), no other part begins, and the screen gives the keys that
 * close the harness, as unit F.1's did. Return closes it.
 */
async function notBack(title) {
  await invoke("trial_not_back");
  await flush();
  show(
    title,
    `<p>The harness will not hold the pad again, and no other part begins. Close the harness now:
     press <kbd>Return</kbd>, or <kbd>Command-Q</kbd>.</p>
     <p>If the pointer is still gone, the watcher beside the harness watches it for ten seconds
     once the harness has closed, and gives it back itself if it does not move; it says so in the
     terminal. If the harness does not close, press <kbd>Option-Shift-Command-Escape</kbd> and hold
     it for about three seconds, or press <kbd>Command-Tab</kbd> to the terminal and
     <kbd>Control-C</kbd> there, and go on down the sheet's way out from its fifth step.</p>
     <p>Tell the lead what happened.</p>`,
  );
  await key(["Enter"]);
  await closeHarness();
}

/** Closes the harness before the session's end: out of full screen, and the application finished. */
async function closeHarness() {
  await letGo();
  await flush();
  await invoke("set_full", { on: false }).catch(() => {});
  await invoke("finish", { code: 0 });
}

/**
 * A scripted run's walk through the hold's refusal and Escape (the plan of round 5b, section 6,
 * "The trap"): T and Escape played into the key monitor's own function (`play_key`), under the
 * trap. T is refused, with a `refused` line, since a scripted run holds no permit, and Escape's
 * attach goes to what stands behind the switch in a run without the pad, which calls nothing. A
 * run that reached the cursor would end with 87.
 */
async function playedTAndEscape() {
  const refused = new Promise((resolve) => {
    refusedWaiter = resolve;
  });
  line("played", { what: "key", leg: "none", n: 2 });
  await invoke("play_key", { code: KEY_T });
  await invoke("play_key", { code: KEY_ESCAPE });
  const answer = await Promise.race([refused, wait(2000).then(() => null)]);
  refusedWaiter = null;
  if (!answer) tell("no refusal came after the played T");
  await flush();
}

/**
 * The trial (the plan of round 5b, section 2, carried from unit F.1's): the first hold of the start,
 * which the application ends by itself after five seconds. Once the pad is held the screen asks for
 * one touch near the trackpad's lower left corner; a touch in the first second after that screen is
 * not judged, and the first judged one is written in a `trial-touch` line, which the form does not
 * list. Then two questions apart. Gives whether the pointer came back, or null where a Return on a
 * refused T has closed the harness.
 */
async function trial(title) {
  const got = await askHold(
    title,
    `<p>A trial of five seconds. When you press <kbd>T</kbd> once and let go, the pointer jumps to the
     middle of the window, stops and vanishes. After five seconds it comes back by itself. While it
     is gone, touch the trackpad once, near its lower left corner.</p>`,
  );
  if (got !== "held") {
    await closeHarness();
    return null;
  }
  show(title, "<p>Touch the trackpad once, near its lower left corner. The pointer comes back by itself.</p>");
  const shownAt = await coreNow();
  const grace = hello.durations.trial_grace_ms;
  let touched = null;
  probe = {
    pen: (event) => {
      if (touched === null && event.kind === "down" && event.at - shownAt >= grace) touched = event;
    },
  };
  await letGoHeard();
  probe = null;
  line(
    "trial-touch",
    touched === null ? { touched: 0 } : { touched: 1, x: touched.x, y: touched.y, after_ms: touched.at - shownAt },
  );
  await flush();
  await question("trial_vanished", title, "<p>Did the pointer vanish while the pad was held?</p>", "middle");
  return (await question("trial_back", title, "<p>Did the pointer come back when the trial ended?</p>", "middle")) === 1;
}

/**
 * The second short hold (question O2, which the lead has made a part of the sitting): T, and then
 * Escape, which gives the pointer back at once. A hold let go by anything but Escape is asked for
 * again. Gives whether Escape gave the pointer back; a Return on a refused T closes the harness.
 */
async function escapeHold(title) {
  let said = "";
  for (;;) {
    const got = await askHold(
      title,
      `${said}<p>A second short hold. Press <kbd>T</kbd>, and then press <kbd>Escape</kbd>: the pointer
       comes back at once.</p>`,
    );
    if (got !== "held") {
      await closeHarness();
      return null;
    }
    show(title, "<p>The pad is held. Press <kbd>Escape</kbd>.</p>");
    const gone = await letGoHeard();
    if (gone && gone.cause === "escape") break;
    said = `<p class="warn">The pad was let go by ${causeWords(gone && gone.cause)}, and not by Escape. Once more.</p>`;
  }
  return (await question("escape_back", title, "<p>Did Escape give the pointer back?</p>", "middle")) === 1;
}

/**
 * Part 2, the way out walked through and the trial (the plan of round 5b, section 2): the way out
 * shown whole, after which the page tells the application so (`way_out_shown`), without which no
 * hold is allowed; the trial; and the second short hold ended by Escape. Where the owner says that
 * the pointer did not come back, the part ends the session. A scripted run passes the way out by
 * Return, and on the trial's panel plays T and Escape into the key monitor's function in place of
 * a hold, and asks nothing.
 */
async function wayOutPart() {
  part = "way out";
  await setPadPart(2);
  const title = partTitle(2, "the way out, and a trial");
  show(
    title,
    `<p>Before the pad is held for the first time, here is the way out, as the sheet gives it. While
     the pad is held the pointer is frozen and hidden. If one step does not give it back, take the
     next.</p>
     ${WAY_OUT}
     <p>An external mouse does not help: while the pad is held the pointer is detached from every
     pointing device. The first three steps stand in the band beneath the map whenever the pad is
     held.</p>
     <p>Press <kbd>Return</kbd> when you have read it.</p>`,
  );
  await key(["Enter"], "Enter");
  await invoke("way_out_shown");
  if (plan.scripted) {
    show(title, "<p>A trial of five seconds: a scripted run plays T and Escape, and the pad is not held.</p>", "low");
    await playedTAndEscape();
    line("panel", { title, key: "T" });
    await flush();
    return true;
  }
  const back = await trial(title);
  if (back === null) return false;
  if (!back) {
    await notBack(title);
    return false;
  }
  const escaped = await escapeHold(title);
  if (escaped === null) return false;
  if (!escaped) {
    await notBack(title);
    return false;
  }
  return true;
}

// ---------------------------------------------------------------- moving with the pad (round 5b, part 3)

/**
 * A leg of the owner's two fingers with the pad held, `pad-far` or `pad-most` (the plan of round 5b,
 * sections 2 and 3): `full` from `start`, `p` held between `min` and `max`, the stage's centre within
 * the sheet's reach of its middle (the lead's decision 5), moved for thirty seconds by the channel's
 * slides and pinches and by `=` and `-`; one finger selects nothing, and its messages are counted in
 * the `input` line, which the form does not list, with the slides and the pinches. After the leg the
 * page lets the pad go and asks `asked`. A scripted run moves the sheet for three seconds by played
 * events within the leg's sizes and plays one touch at the stage's centre, which selects nothing.
 */
async function padMoveLeg(name, title, start, min, max, html, asked) {
  const scene = scenes.full;
  drawStill(scene, start);
  let touches = 0;
  const ran = await padLeg(title, html, async () => {
    hands.slides = 0;
    hands.pinches = 0;
    touches = 0;
    setHands(scene, { ...start }, min, max, true);
    hands.keys = true;
    const secs = plan.scripted ? SCRIPTED_LEG_S : OWNER_S;
    const player = plan.scripted ? new Player(name) : null;
    let played = false;
    try {
      await leg(name, scene, {
        secs,
        hand: true,
        pFrom: min,
        pTo: max,
        roundB: true,
        moves: true,
        touch: {
          select: false,
          hook: () => {
            touches += 1;
          },
        },
        before: (k, at) => {
          if (!player) return;
          if (!played) {
            played = true;
            const events = eventsOf(start.p, secs, max);
            invoke("play_events", { events }).then((n) => line("played", { what: "events", leg: name, n }), failed);
            player.add([
              { at: at + 500, id: 1, phase: "began", x: 0.5, y: 0.5 },
              { at: at + 600, id: 1, phase: "ended", x: 0.5, y: 0.5 },
            ]);
          }
          player.frame(at);
        },
        path: () => ({ ...hands.camera }),
        about: "Slide and pinch with two fingers; = and - nearer and further; F for a flicker, G for something late.",
      });
    } finally {
      hands.keys = false;
      hands.disc = null;
    }
  });
  if (!ran) return;
  // A line that the form does not list: what the fingers gave in the run of the leg that ended.
  line("input", { leg: name, slides: hands.slides, pinches: hands.pinches, touches });
  await flush();
  await question(asked, title, "<p>Did the sheet stutter?</p>");
}

/**
 * Part 3, moving with the pad held (the plan of round 5b, section 2): `pad-far` on `full` from its
 * furthest view to the lower end of `read_px`, and `pad-most` from `p_most` within `read_px`, each
 * with its question.
 */
async function movingPart() {
  part = "moving";
  await setPadPart(3);
  const title = partTitle(3, "moving with the pad held");
  const full = scenes.full;
  const far = furthestP(full);
  await padMoveLeg(
    "pad-far",
    title,
    { cx: 0, cy: 0, p: far },
    far,
    KEPT.readLow,
    `<p>The largest sheet, of 60,000 words, at its furthest view. Press <kbd>T</kbd> to hold the pad.
     Then, for thirty seconds, move about the sheet with two fingers: slide to move, and pinch to come
     nearer, as far as the page lets you, and further again. One finger does nothing here.
     <kbd>=</kbd> and <kbd>-</kbd> bring the sheet nearer and further too.</p>`,
    "stutter_pad_far",
  );
  const pMost = KEPT.readLow * MOST_OVER_LOW;
  await padMoveLeg(
    "pad-most",
    title,
    { cx: 0, cy: 0, p: pMost },
    KEPT.readLow,
    KEPT.readHigh,
    `<p>The same sheet, at the size that puts the most characters on the screen. Press <kbd>T</kbd> to
     hold the pad. Then, for thirty seconds, slide the sheet with two fingers, and pinch a little.
     One finger does nothing here.</p>`,
    "stutter_pad_most",
  );
  return true;
}

// ---------------------------------------------------------------- the named tiles (round 5b, part 4)

/** The middle of `read_px`, where a touch begins to select a tile (file 08 section 4.8): 6.125 px to a unit. */
const MIDDLE_OF_READ = (KEPT.readLow + KEPT.readHigh) / 2;
/** The named tiles of a leg: twenty, and four in a scripted run (the plan of round 5b, section 8). */
const TARGETS = 20;
const SCRIPTED_TARGETS = 4;
/** A touch whose `down` comes less than this long after the tile was shown is no choice, in ms. */
const EARLY_MS = 300;
/** After a choice, how long the sheet stands without a ring before the next tile is named, in ms. */
const AFTER_CHOICE_MS = 500;
/** Round 5c's heavier ring is this wide at every size, in px (the plan of round 5c, section 7). */
const HEAVY_RING_PX = 3;
/** A scripted run's outer reading of each ring lies this far beyond the ring's inner edge, in px. */
const RING_OUTER_PX = 2.25;
/** What the band says beneath the named word from an `early-touch` line until the next touch comes down. */
const TOO_SOON = "Too soon to count: lift, and touch again.";

/**
 * Puts the band's words for a touch that came too soon beneath the named word (`on`), or takes them
 * away, which leaves the band as it was. The leg's frames call it after their counted work, as they
 * write the band of every leg. Round 5d's legs give their own words, for a click (`TOO_SOON_D`).
 */
function sayTooSoon(on, text = TOO_SOON) {
  const band = element("note");
  const said = band.querySelector(".soon");
  if (on && !said) {
    const words = document.createElement("span");
    words.className = "soon";
    words.textContent = text;
    band.appendChild(words);
    band.className = "shown";
  } else if (!on && said) {
    said.remove();
    if (!band.firstChild) band.className = "";
  }
}

/** The tiles of `mid` named in this session, so that a leg run again names none of them again. */
const namedBefore = new Set();
/** How many runs of each leg of named tiles have begun: the attempt's number of the next. */
const attempts = {};

/** The tile whose block holds a point of the sheet, found by testing every tile: the check of the table. */
function tileByTest(scene, x, y) {
  for (let k = 0; k < scene.count; k++) {
    const i = scene.ti[k];
    const j2 = 2 * scene.tj[k];
    if (x >= i && x < i + scene.tw[k] && y >= j2 && y < j2 + 2) return k;
  }
  return -1;
}

/**
 * What a scripted run plays for its four named tiles (the plan of round 5b, section 8), as the steps
 * of a `Player` from the moment each tile's clock came: one found by a slide from three blocks away,
 * one whose lift comes half a millimetre of the trackpad outside its block over paper and is right,
 * one with a touch inside 300 ms of the showing and then a right one, and one cancelled by a second
 * touch, which goes back to nothing and is not right. The lift outside goes to the first of the four
 * that has paper half a millimetre beyond one side of its block; where none has, the second target
 * is replaced by the first tile that may be named and has, far enough from the first and the third
 * (on the middle of `mid` the blocks stand close, and four tiles drawn by the rule may have none).
 * Returns `steps(n, at)` for the tile `n` from 1, given at the leg's time `at`, and whether a target
 * with paper beside it was found.
 */
function playedChoices(scene, hit, camera, targets) {
  const half = (0.5 * stage.width) / (plan.pad_width_mm * camera.p);
  const pad = (x, y) => sheetToPad(x, y, camera, stage);
  const block = (t) => ({ i: scene.ti[t], j2: 2 * scene.tj[t], w: scene.tw[t] });
  const centre = (t) => {
    const b = block(t);
    return { x: b.i + b.w / 2, y: b.j2 + 1 };
  };
  const beside = (t) => {
    const b = block(t);
    const sides = [
      [b.i - half, b.j2 + 1],
      [b.i + b.w + half, b.j2 + 1],
      [b.i + b.w / 2, b.j2 - half],
      [b.i + b.w / 2, b.j2 + 2 + half],
    ];
    const found = sides.find(([x, y]) => hit.at(x, y) === -1);
    return found ? { x: found[0], y: found[1] } : null;
  };
  const roles = ["slide", "outside", "early", "cancel"];
  let paper = targets.slice(0, roles.length).findIndex((t) => beside(t) !== null);
  if (paper < 0 && targets.length >= 3) {
    const instead = onStage(scene, stage, camera, namedBefore).find(
      (t) => beside(t) !== null && apart(scene, t, targets[0]) && apart(scene, t, targets[2]),
    );
    if (instead !== undefined) {
      namedBefore.delete(targets[1]);
      namedBefore.add(instead);
      targets[1] = instead;
      paper = 1;
    }
  }
  if (paper >= 0) [roles[1], roles[paper]] = [roles[paper], roles[1]];
  const steps = (n, at) => {
    const t = targets[n - 1];
    const c = centre(t);
    const touch = (after, id, phase, x, y) => ({ at: at + after, id, phase, ...pad(x, y) });
    switch (roles[n - 1]) {
      case "slide":
        return slideSteps(scene, camera, t, at);
      case "outside": {
        const o = beside(t) ?? { x: block(t).i + block(t).w + half, y: c.y };
        return [touch(400, 1, "began", c.x, c.y), touch(500, 1, "ended", o.x, o.y)];
      }
      case "early":
        return [
          touch(100, 1, "began", c.x, c.y),
          touch(160, 1, "ended", c.x, c.y),
          touch(500, 1, "began", c.x, c.y),
          touch(600, 1, "ended", c.x, c.y),
        ];
      default:
        return [
          touch(400, 1, "began", c.x, c.y),
          touch(500, 2, "began", c.x + 1.5, c.y),
          touch(600, 1, "ended", c.x, c.y),
          touch(650, 2, "ended", c.x + 1.5, c.y),
        ];
    }
  };
  return { steps, paper: paper >= 0 };
}

/**
 * The steps of a played touch that finds the tile `t` of `scene` by a slide and lifts on it, from the
 * moment its clock came, the leg's time `at`: down three blocks away from it, on the side of the
 * stage's centre, 400 ms after; ten moves to its centre, one each 30 ms; and the lift there at 760 ms.
 */
function slideSteps(scene, camera, t, at) {
  const touch = (after, id, phase, x, y) => ({ at: at + after, id, phase, ...sheetToPad(x, y, camera, stage) });
  const w = scene.tw[t];
  const c = { x: scene.ti[t] + w / 2, y: 2 * scene.tj[t] + 1 };
  const toward = c.x > camera.cx ? -1 : 1;
  const from = { x: c.x + toward * 3 * w, y: c.y };
  const out = [touch(400, 1, "began", from.x, from.y)];
  for (let s = 1; s <= 10; s++) out.push(touch(400 + 30 * s, 1, "moved", from.x + ((c.x - from.x) * s) / 10, c.y));
  out.push(touch(760, 1, "ended", c.x, c.y));
  return out;
}

/**
 * A leg of named tiles (statement 13; the plan of round 5b, section 6, "The named tile"): `mid`
 * still on its middle at `p`, with its targets named one at a time by `showNamed`. Before each is
 * shown the page clears the selection, so that the thick line of the last choice does not stand
 * beside the new ring. Once the frame that shows it has been presented, the page asks the
 * application's clock, which is the tile's `shown_at`, and writes its `target` line. A touch whose
 * `down` comes before `shown_at` and 300 ms, or a pen already down then, is an early touch, and the
 * tile waits; the next touch is the choice's, which ends at its lift, keeping what was selected
 * just before it, or at a cancel. Then the `choice` line, 500 ms of the sheet without a ring, and
 * the next tile. Families do not light here (the plan's O3). A scripted run plays its touches.
 *
 * A leg of round 5c gives `roundC` (the plan of round 5c, section 7): `draw(scene, camera)`, which
 * gives its targets in the order they are named, each `{ tile, ring }`, and `taps()`, the form of the
 * taps in force, which its `choice` lines write. Each target is shown with its ring, and its `target`
 * and `choice` lines end with `ring` (and the `choice` with `taps`); a scripted run plays a slide to
 * each target and a lift on it, and reads back the four readings of the two rings in place of round
 * 5b's two, and writes no `hit-check` and no `played-outside` line, which are `owner-named`'s.
 * `named-taps` gives `rule`, true where its passings go through the rule of a tap, `start()`, which
 * writes its `taps` line as its first frame begins, and `extra`, the fields its `leg` line gains.
 */
async function namedLeg(name, p, roundC = null) {
  const scene = scenes.mid;
  const hit = indexes.mid.hit;
  const tiles = scene.reply.tiles;
  const camera = { cx: 0, cy: 0, p };
  let targets;
  /** Each target's ring, in round 5c's legs; null in round 5b's, whose lines name none. */
  let rings = null;
  if (roundC) {
    const drawn = roundC.draw(scene, camera);
    targets = drawn.map((x) => x.tile);
    rings = drawn.map((x) => x.ring);
  } else {
    attempts[name] = (attempts[name] ?? 0) + 1;
    targets = chooseTargets(scene, stage, camera, plan.scripted ? SCRIPTED_TARGETS : TARGETS, attempts[name], namedBefore);
  }
  for (const t of targets) namedBefore.add(t);
  const mmAcross = plan.pad_width_mm / stage.width;
  const mmDown = plan.pad_height_mm / stage.height;
  const node = (t) => (t >= 0 ? tiles[t].node : "none");
  const player = plan.scripted ? new Player(name) : null;
  const played = !player
    ? null
    : roundC
      ? { steps: (n, at) => slideSteps(scene, camera, targets[n - 1], at), paper: false }
      : playedChoices(scene, hit, camera, targets);
  const checked = { points: 0, agree: 0 };
  let n = 0;
  /** `next` (the sheet without a ring until `restUntil`), `showing`, `asking` (the clock asked) or `waiting`. */
  let phase = "next";
  let shownFrame = -1;
  let shownAt = null;
  let restUntil = 0;
  let finished = false;
  /** The touch in hand: its `down`, where it was, what the down selected, and how it is judged. */
  let touch = null;
  /**
   * Whether the band is to say that a touch came too soon: from an `early-touch` line until the next
   * touch comes down. `tooSoonShown` is what the band says now; the leg's frames bring it to `tooSoon`.
   */
  let tooSoon = false;
  let tooSoonShown = false;

  const endChoice = () => {
    const target = targets[n - 1];
    const selected = scene.selected;
    const off = offBlock(touch.point.x, touch.point.y, scene.ti[target], scene.tj[target], scene.tw[target]);
    line("choice", {
      n,
      leg: name,
      target: node(target),
      selected: node(selected),
      right: touch.how === "lift" && selected === target ? 1 : 0,
      how: touch.how,
      shown_at: shownAt,
      first_at: touch.downAt,
      end_at: touch.endAt,
      time_ms: touch.endAt - shownAt,
      slid: touch.changes > 0 ? 1 : 0,
      first: node(touch.first),
      off_units: off,
      off_mm: off * p * mmAcross,
      p,
      ...(rings ? { ring: rings[n - 1], taps: roundC.taps() } : {}),
    });
    touch = null;
    showNamed(scene, -1, family);
    phase = "next";
    restUntil = sinceLegBegan() + AFTER_CHOICE_MS;
  };

  /** Judges the touch in hand once the tile's clock is known: an early touch, the choice's, or neither. */
  const judge = () => {
    touch.judged = true;
    if (touch.ended && touch.endAt < shownAt) {
      // Begun and ended before the tile was shown: neither a choice nor down when it was shown.
      touch = null;
    } else if (touch.downAt < shownAt + EARLY_MS) {
      line("early-touch", { n, leg: name, down_at: touch.downAt, shown_at: shownAt, why: touch.downAt < shownAt ? "down" : "soon" });
      tooSoon = true;
      if (touch.ended) touch = null;
    } else {
      touch.choice = true;
      if (touch.ended) endChoice();
    }
  };

  const shown = (asked, at) => {
    if (asked !== n || phase !== "asking") return;
    shownAt = at;
    const t = targets[n - 1];
    const w = scene.tw[t];
    line("target", {
      n,
      leg: name,
      tile: node(t),
      chars: tiles[t].slots.filter((slot) => slot !== null).length,
      w,
      h: 2,
      mm_w: w * p * mmAcross,
      mm_h: 2 * p * mmDown,
      shown_at: shownAt,
      p,
      ...(rings ? { ring: rings[n - 1] } : {}),
    });
    phase = "waiting";
    if (touch && !touch.judged) judge();
    if (player) player.add(played.steps(n, sinceLegBegan()));
  };

  const ahead = (k, at) => {
    if (k === 0 && roundC && roundC.start) roundC.start();
    if (phase === "next" && at >= restUntil) {
      if (n === targets.length) {
        finished = true;
        return;
      }
      n += 1;
      select(scene, -1, "script", at);
      showNamed(scene, targets[n - 1], family, rings ? rings[n - 1] : "thin");
      phase = "showing";
      shownFrame = k;
    } else if (phase === "showing" && k > shownFrame) {
      // This frame's callback comes after the frame that drew the tile was presented.
      phase = "asking";
      const asked = n;
      coreNow().then((t) => shown(asked, t));
    }
    if (player) player.frame(at);
  };

  /**
   * A scripted run reads back, once each, a pixel in the middle of the ring's width on the right
   * side of the first named tile, in the frame that first draws it, and one in the middle of the line
   * round the first tile selected: each is to be Azurite. Lines that the form does not list.
   *
   * In a leg of round 5c it reads, in place of those two, the four readings of the two rings
   * (harness/F.6/SESSION.md, `marker-check`), each in the frame that first draws the first target of
   * its ring, before any selection: on the right side of the tile, the middle of the ring's width
   * (`ring-heavy`, `ring-thin`) and a point 2.25 px beyond its inner edge (`ring-heavy-outer`, in the
   * heavier ring, and `ring-thin-outer`, on paper beyond the thin one).
   */
  const marked = { ring: false, selected: false, thin: false, heavy: false };
  /** Reads the pixel `beyond` px outside a line round `t` whose inner edge is `off` units outside its plate. */
  const readMarker = (what, t, off, beyond) => {
    const x = scene.ti[t] + scene.tw[t] - 0.3 + off;
    const sx = stage.width / 2 + (x - camera.cx) * p + beyond;
    const sy = stage.height / 2 + (2 * scene.tj[t] + 1 - camera.cy) * p;
    const got = readPixel(app.renderer, sx, sy);
    const diff = Math.max(...AZURITE.map((c, q) => Math.abs(got[q] - c)));
    line("marker-check", { what, tile: node(t), got: Array.from(got.subarray(0, 3)).join(","), expect: AZURITE.join(","), diff });
  };
  const after = (k) => {
    if (!plan.scripted) return;
    const first = phase === "showing" && k === shownFrame && scene.selected !== targets[n - 1];
    if (rings) {
      const ring = rings[n - 1];
      if (first && !marked[ring]) {
        marked[ring] = true;
        const width = ring === "heavy" ? HEAVY_RING_PX : clamp(0.045 * p, 1.5, 3);
        readMarker(`ring-${ring}`, targets[n - 1], 0.11, width / 2);
        readMarker(`ring-${ring}-outer`, targets[n - 1], 0.11, RING_OUTER_PX);
      }
      return;
    }
    if (!marked.ring && first) {
      marked.ring = true;
      readMarker("ring", targets[n - 1], 0.11, clamp(0.045 * p, 1.5, 3) / 2);
    }
    if (!marked.selected && scene.selected >= 0) {
      marked.selected = true;
      readMarker("selected", scene.selected, 0.07, clamp(0.11 * p, 3, 6) / 2);
    }
  };

  const hook = (event, before) => {
    if (player && (event.kind === "down" || event.kind === "move")) {
      const point = padToSheet(event.x, event.y, running.camera, stage);
      checked.points += 1;
      if (hit.at(point.x, point.y) === tileByTest(scene, point.x, point.y)) checked.agree += 1;
    }
    if (event.kind === "down") {
      tooSoon = false;
      touch = {
        downAt: event.at,
        point: padToSheet(event.x, event.y, running.camera, stage),
        first: scene.selected,
        changes: 0,
        judged: false,
        choice: false,
        ended: false,
      };
      if (phase === "waiting") judge();
    } else if (event.kind === "move") {
      if (touch && scene.selected !== before) touch.changes += 1;
    } else if (touch) {
      touch.ended = true;
      touch.how = event.kind === "up" ? "lift" : "cancel";
      touch.endAt = event.at;
      if (touch.choice) endChoice();
      else if (touch.judged) touch = null;
    }
  };

  showNamed(scene, -1, family);
  scene.selected = -1;
  await leg(name, scene, {
    secs: 0,
    hand: true,
    pFrom: p,
    pTo: p,
    roundB: true,
    touch: { select: true, hook, taps: Boolean(roundC && roundC.rule) },
    before: ahead,
    after,
    extra: (roundC && roundC.extra) || {},
    path: () => (finished ? null : camera),
    // The band keeps the named word that `showNamed` writes; it gains, and then loses, the words of
    // a touch too soon, after the frame's counted work.
    band: () => {
      if (tooSoon !== tooSoonShown) {
        tooSoonShown = tooSoon;
        sayTooSoon(tooSoon);
      }
      return null;
    },
  });
  showNamed(scene, -1, family);
  if (player && !roundC) {
    // Lines that the form does not list: the table's tile under every played point, against every
    // tile tested, and whether a tile with paper beside it took the lift outside.
    line("hit-check", { leg: name, points: checked.points, agree: checked.agree });
    line("played-outside", { leg: name, paper: played.paper ? 1 : 0 });
    await flush();
  }
}

/**
 * A scripted run's check of the flip of `y` (the plan of round 5b, section 7, step 5): a touch
 * played low on the trackpad, given from its lower left as AppKit gives it, comes back from the
 * application's rule of the pen as a `down` from the upper left, and the tile under it on `mid` at
 * the named tiles' size lies below the stage's centre. Its `flip-check` line, which the form does
 * not list, gives the `y` sent and the `y` that came back, the tile, and whether it lies below.
 */
async function flipCheck() {
  const scene = scenes.mid;
  const hit = indexes.mid.hit;
  const camera = { cx: 0, cy: 0, p: MIDDLE_OF_READ };
  /** How far down the trackpad the touch is, from its upper left. */
  const low = 0.85;
  const under = (x, y) => {
    const point = padToSheet(x, y, camera, stage);
    return hit.at(point.x, point.y);
  };
  // The point low on the trackpad nearest its middle across that has a tile under it.
  let x = 0.5;
  search: for (let k = 0; k <= 40; k++) {
    for (const side of [1, -1]) {
      if (under(0.5 + side * k * 0.01, low) >= 0) {
        x = 0.5 + side * k * 0.01;
        break search;
      }
    }
  }
  const down = new Promise((resolve) => {
    probe = { pen: (event) => event.kind === "down" && resolve(event) };
  });
  const touches = [
    { id: 1, phase: "began", x, y: 1 - low },
    { id: 1, phase: "ended", x, y: 1 - low },
  ];
  const n = await invoke("play_touches", { touches });
  line("played", { what: "touches", leg: "none", n });
  const event = await Promise.race([down, wait(2000).then(() => null)]);
  probe = null;
  const tile = event && touchSelects(camera.p, values) ? under(event.x, event.y) : -1;
  const below = tile >= 0 && 2 * scene.tj[tile] + 1 > camera.cy ? 1 : 0;
  line("flip-check", {
    sent_y: 1 - low,
    got_y: event ? event.y : "none",
    tile: tile >= 0 ? scene.reply.tiles[tile].node : "none",
    below,
  });
  await flush();
}

/** The size of `owner-named-12`, question O1's twenty more: 12 px to a unit. */
const NAMED_LARGER_P = 12;

/**
 * Part 4, the named tiles (the plan of round 5b, section 2): `owner-named` at the middle of
 * `read_px`, an owner's leg with the pad held; a run cut short and run again names twenty new tiles.
 * Then, by question O1, which the lead has made a part of the sitting, `owner-named-12`, twenty more
 * at 12 px to a unit. A scripted run passes the panel by T, checks the flip of a touch before the
 * leg, plays its four, and makes no `owner-named-12`.
 */
async function namedPart() {
  part = "named";
  await setPadPart(4);
  const title = partTitle(4, "the named tiles");
  const count = { 4: "four", 20: "twenty" };
  const words = (n) =>
    `Press <kbd>T</kbd> to hold the pad. A word is named ${count[n] ?? n} times, one after another: its tile gets a
     thin blue ring on the sheet, and the word is written beneath the sheet. Touch the trackpad: the
     tile under your finger gets a thick blue line round it. Slide until the thick line is on the
     ringed tile, where it takes the ring's place, and lift. Two fingers and the keys do not move the
     sheet here, and a second finger on the pad ends that word's try as missed. Keep your finger off
     the trackpad until the ring is there. A finger that is already down when the ring comes, or that
     comes down in its first third of a second, is not counted, and the band beneath the sheet says
     so. If a lift seems to have done nothing, touch again.`;
  drawStill(scenes.mid, { cx: 0, cy: 0, p: MIDDLE_OF_READ });
  let checked = false;
  await padLeg(title, `<p>${words(plan.scripted ? SCRIPTED_TARGETS : TARGETS)}</p>`, async () => {
    if (plan.scripted && !checked) {
      checked = true;
      await flipCheck();
    }
    await namedLeg("owner-named", MIDDLE_OF_READ);
  });
  if (plan.scripted) return true;
  drawStill(scenes.mid, { cx: 0, cy: 0, p: NAMED_LARGER_P });
  await padLeg(
    title,
    `<p>Twenty more, now at a larger size, as before. ${words(TARGETS)}</p>`,
    () => namedLeg("owner-named-12", NAMED_LARGER_P),
  );
  return true;
}


// ---------------------------------------------------------------- families by hand (round 5b, part 5)

/** `owner-family`'s length, and a scripted run's, in s (the plan of round 5b, section 3). */
const FAMILY_S = 90;
const SCRIPTED_FAMILY_S = 5;
/** `family_rest_ms` as `[` and `]` move it in `owner-family`: from 60 to 600 ms in steps of 30. */
const REST = { least: 60, most: 600, step: 30 };
/** Whether `[` and `]` change `family_rest_ms` now: in `owner-family` alone. */
const restKeys = { on: false };

/**
 * The keys of `family_rest_ms` (the plan of round 5b, section 6, "Keys"): `[` makes the rest before a
 * word's families light shorter by 30 ms, and `]` longer, within 60 to 600; each press that changes
 * it writes a `set` line, with the leg's time and `p`, and a press at either end writes none. Its
 * repeats count, as a held key's do in round 5a.
 */
window.addEventListener("keydown", (event) => {
  if (!restKeys.on || event.metaKey || event.ctrlKey || event.altKey) return;
  const k = keyOf(event.code);
  const by = k === "[" ? -1 : k === "]" ? 1 : 0;
  if (by === 0) return;
  const next = Math.min(REST.most, Math.max(REST.least, familyRestMs + by * REST.step));
  if (next === familyRestMs) return;
  familyRestMs = next;
  const camera = running && running.camera ? running.camera : hands.camera;
  line("set", { name: "family_rest_ms", value: next, at: sinceLegBegan(), p: camera ? camera.p : 0 });
});

/**
 * Up to `n` tiles of `scene` that hold a character, in one row, left to right, each block on the
 * stage at `camera` at least two units in from its edge: of the rows nearest the stage's centre, the
 * first that has `n`, taking the `n` nearest its middle, or else the row that has the most.
 */
function rowOfTiles(scene, camera, n) {
  const hw = stage.width / 2 / camera.p - 2;
  const hh = stage.height / 2 / camera.p - 2;
  const tiles = scene.reply.tiles;
  const middle = Math.floor(camera.cy / 2);
  let best = [];
  for (let d = 0; d <= 8; d++) {
    for (const j of d === 0 ? [middle] : [middle + d, middle - d]) {
      if (2 * j < camera.cy - hh || 2 * j + 2 > camera.cy + hh) continue;
      const row = [];
      for (let k = 0; k < scene.count; k++) {
        if (scene.tj[k] !== j) continue;
        if (scene.ti[k] < camera.cx - hw || scene.ti[k] + scene.tw[k] > camera.cx + hw) continue;
        if (!tiles[k].slots.some((slot) => slot !== null)) continue;
        row.push(k);
      }
      row.sort((a, b) => scene.ti[a] - scene.ti[b]);
      if (row.length >= n) {
        const first = Math.floor((row.length - n) / 2);
        return row.slice(first, first + n);
      }
      if (row.length > best.length) best = row;
    }
  }
  return best;
}

/**
 * What a scripted run plays in `owner-family` (the plan of round 5b, section 8), from the leg's
 * frames: a slide across twelve tiles of one row, one tile each 50 ms, which lights nothing; a rest
 * of 500 ms on the last, which lights its families, and a lift; `[` twice (120, then 90 ms, from
 * the rest of 150 that round 5c's code begins at); three tiles rested in turn, each let go 130 ms
 * after its selection came, so that each lights at 90 ms and is left before its families are in
 * full (`whole=0`, `arrive_ms=none`); and `]` twice (120, then 150). The touches go through a
 * `Player` and the application's rule of the pen; the keys through `play`, as a scripted run's keys
 * do. Gives the function the leg calls before each frame.
 */
function familyScript(scene, camera) {
  const row = rowOfTiles(scene, camera, 12);
  const player = new Player("owner-family");
  const touch = (at, phase, t) => ({ at, id: 1, phase, ...sheetToPad(scene.ti[t] + scene.tw[t] / 2, 2 * scene.tj[t] + 1, camera, stage) });
  const three = row.length >= 12 ? [row[1], row[4], row[7]] : [];
  if (row.length < 12) tell(`owner-family: only ${row.length} tiles in one row, and the played slide is left out`);
  let phase = row.length >= 12 ? "wait" : "done";
  let nextAt = 0;
  let rested = 0;
  return (k, at) => {
    switch (phase) {
      case "wait": {
        if (at < 300) break;
        const steps = [touch(at, "began", row[0])];
        for (let s = 1; s < row.length; s++) steps.push(touch(at + 50 * s, "moved", row[s]));
        const last = at + 50 * (row.length - 1);
        steps.push(touch(last + 500, "ended", row[row.length - 1]));
        player.add(steps);
        nextAt = last + 600;
        phase = "shorter";
        break;
      }
      case "shorter":
        if (at < nextAt) break;
        play("[");
        nextAt = at + 100;
        phase = "shortest";
        break;
      case "shortest":
        if (at < nextAt) break;
        play("[");
        nextAt = at + 150;
        phase = "three";
        break;
      case "three":
        if (at < nextAt) break;
        player.add([touch(at, "began", three[0])]);
        rested = 0;
        phase = "resting";
        break;
      case "resting": {
        const t = three[rested];
        if (scene.selected !== t || at - scene.selectedAt < 130) break;
        rested += 1;
        if (rested < three.length) {
          player.add([touch(at, "moved", three[rested])]);
        } else {
          player.add([touch(at, "ended", t)]);
          nextAt = at + 300;
          phase = "longer";
        }
        break;
      }
      case "longer":
        if (at < nextAt) break;
        play("]");
        nextAt = at + 100;
        phase = "longest";
        break;
      case "longest":
        if (at < nextAt) break;
        play("]");
        phase = "done";
        break;
      default:
        break;
    }
    player.frame(at);
  };
}

/**
 * Part 5, families by hand (the plan of round 5b, section 2): `owner-family`, an owner's leg with the
 * pad held, on `mid` opening at 12 px to a unit, moved by two fingers within 6.125 to 48 and held
 * within the sheet's reach of its middle; one finger selects, and a selection that rests lights its
 * families; `[` and `]` change the rest, which the band shows. Its leg line gains `rest_ms`, the
 * rest in force as it begins. After the leg the page lets the pad go, writes the rest kept as the
 * answer `family_rest_ms`, and asks two questions apart, each naming it. A scripted run plays its
 * five seconds (`familyScript`).
 */
async function familyPart() {
  part = "family";
  await setPadPart(5);
  const title = partTitle(5, "families by hand");
  const scene = scenes.mid;
  const start = { cx: 0, cy: 0, p: FAMILY_P };
  drawStill(scene, start);
  const ran = await padLeg(
    title,
    `<p>Press <kbd>T</kbd> to hold the pad. For ninety seconds, use the sheet as you like: touch a word,
     slide across words, rest on one, lift; slide and pinch with two fingers. When a finger rests on
     a word, the words that share its characters light up in blue after a moment. <kbd>[</kbd> and
     <kbd>]</kbd> make that moment shorter and longer; the band shows it.</p>`,
    async () => {
      hands.slides = 0;
      hands.pinches = 0;
      setHands(scene, { ...start }, MIDDLE_OF_READ, P_NEAR, true);
      hands.keys = true;
      restKeys.on = true;
      select(scene, -1, "script", 0);
      const secs = plan.scripted ? SCRIPTED_FAMILY_S : FAMILY_S;
      const script = plan.scripted ? familyScript(scene, start) : null;
      try {
        await leg("owner-family", scene, {
          secs,
          hand: true,
          pFrom: MIDDLE_OF_READ,
          pTo: P_NEAR,
          roundB: true,
          moves: true,
          families: true,
          touch: { select: true, hook: null },
          before: script,
          path: () => ({ ...hands.camera }),
          band: () =>
            `Rest a finger on a word: its families light after ${familyRestMs} ms. [ shorter, ] longer. ` +
            `F for a flicker, G for something late. ${Math.max(Math.ceil(secs - sinceLegBegan() / 1000), 0)} s left.`,
          extra: { rest_ms: familyRestMs },
        });
      } finally {
        hands.keys = false;
        hands.disc = null;
        restKeys.on = false;
      }
    },
  );
  scene.selected = -1;
  scene.lights.reset(-1);
  if (!ran) return true;
  const kept = familyRestMs;
  answer("family_rest_ms", kept);
  await flush();
  await question(
    "rest_not_late",
    title,
    `<p>With the wait at ${kept} ms: when you rested a finger on a word, did its families come without keeping you waiting?</p>`,
  );
  await question(
    "slide_lit_nothing",
    title,
    `<p>With the wait at ${kept} ms: when you slid a finger across words, did no family light?</p>`,
  );
  return true;
}

/**
 * The owner's session of round 5b (`--sitting 5b`): its start, as the plan of round 5b's
 * section 2 has it in part 0, and then its parts. No `reply` line and no `shader-check` leg is
 * written in it.
 */
async function sessionB(face) {
  if (!onMains(plan.power)) {
    show("Mains power", powerScreen(plan.power));
    await key(["Enter"], "Enter");
  }
  show(
    "F.6, round 5b: touch, selection and the families",
    `<p>This session measures the rest of the map's test on this laptop: whether the largest
     sheet still moves at 60 frames a second when the trackpad is held and the sheet is moved
     through the program's own path; whether a named word can be found by the finger at the
     smallest size at which a touch selects a tile; whether the rest before a word's families
     light is right; and whether a family of about a hundred words comes in without a lost
     frame. It takes about fifteen minutes. Much of it needs nothing but waiting; the page says
     when it needs you.</p>
     <p>At times the pointer will be frozen and hidden while the page reads the trackpad. The way
     out is on the sheet, and while the trackpad is held the band beneath the map gives its first
     steps: <kbd>Escape</kbd> gives the pointer back.</p>
     <p>Whenever the map moves, press <kbd>F</kbd> the moment something blinks or flickers, and
     <kbd>G</kbd> the moment something comes late, or appears or goes while the sheet only
     slides.</p>
     <p>Before you begin: the laptop on mains power with Low Power Mode off, on its own display,
     other applications closed, what cannot be lost saved, and the terminal that started the
     harness left open behind its window.</p>
     <p>Press <kbd>Return</kbd> to begin. The window goes to full screen.</p>`,
  );
  await key(["Enter"], "Enter");
  if (!plan.scripted) {
    await invoke("set_full", { on: true });
    await settle();
  }
  await startParts(face);
  part = "start";
  show("Starting", "<p>Nothing to do: wait while the page prepares the sheets, about half a minute.</p>");
  await painted();
  beginRoundB();
  await flush();
  // The first day's sheet as well, for the second look of part 0; it has no index.
  await replyOnce(["day", "mid", "full"]);
  await makeScenes(["day", "mid", "full"]);
  await makeIndexes();
  hide();
  if (!(await roundBParts())) return;
  await done();
}

// ---------------------------------------------------------------- round 5c

/**
 * The owner's session of round 5c (`--sitting 5c`), as the plan of round 5c's section 2 has it and as
 * round 5b's is built: the screen about power where the `power` line does not say mains power with Low
 * Power Mode off, the introduction and full screen, the start lines with the trial of the scene's means
 * and the atlas, and then the parts of round 5c (`roundCParts`): the rest of the start with the way out
 * read again and the pad's trial, and parts 1 to 5, whose panels that ask for T now hold the pad. A part
 * that gives `false` has ended the session itself (the trial's pointer did not come back, or a Return
 * on a refused T closed the harness), and no part follows it. No `reply` line, no `shader-check`, no
 * `look` and no `events-60k` is written in it.
 */
async function sessionC(face) {
  if (!onMains(plan.power)) {
    show("Mains power", powerScreen(plan.power, "the result about a family's frames then has no verdict"));
    await key(["Enter"], "Enter");
  }
  show(
    "Round 5c",
    `<p>This session asks three things: whether you can feel the trackpad tap under your finger while
     the pad is held, and which way of tapping is right when a finger crosses many words quickly;
     whether a thicker ring lets you find a named word sooner at the smallest size; and, once more,
     whether a family of about a hundred words comes in without a lost frame. It takes about
     seventeen minutes.</p>
     <p>At times the pointer will be frozen and hidden. The way out is on the sheet, and the band
     beneath the map shows its first three steps whenever the pad is held.</p>
     <p>Press <kbd>Return</kbd> to go to full screen.</p>`,
  );
  await key(["Enter"], "Enter");
  await invoke("set_full", { on: true });
  await settle();
  await startParts(face);
  part = "start";
  show("Starting", "<p>Nothing to do: wait while the page prepares the sheets, about half a minute.</p>");
  await painted();
  if (!(await roundCParts())) return;
  await done();
}

/**
 * The parts of round 5c, in the order of the plan of round 5c, section 2: one list, which a scripted
 * run goes through once round 5b's parts are done and the owner's session of 5c goes through after
 * its introduction. Each is an async function; a part that gives `false` has ended the session
 * itself, and no part follows it. Part 0 is the start (its start lines) and the way out read again;
 * part 1 the families by themselves, with `family-long`; part 2 the named tiles with two rings; part 3
 * whether a tap is felt; part 4 the taps in use; part 5 the named tiles with the taps as kept.
 */
const ROUND_C_PARTS = [startC, wayOutC, familiesC, ringsC, feltC, inUseC, namedTapsC];

/**
 * Round 5c's parts, in turn, and then the end, whose number `pad.jsonl` is told (0 the start, 1 to 5
 * the parts, 6 the end). Gives whether they all came to their end.
 */
async function roundCParts() {
  await flush();
  for (const each of ROUND_C_PARTS) {
    if ((await each()) === false) return false;
  }
  await setPadPart(6);
  return true;
}

/**
 * Round 5c begins (the plan of round 5c, section 2, part 0): its `kept` line, with `family_rest_ms`
 * of 150, file 08 section 4.16's value; every leg from here on runs on `KEPT` and on that rest,
 * whatever a scripted run's parts of 5b left (its `owner-family` moves the rest, and leaves it at
 * 150); the band shows the pad's line, as in round 5b; and the frame lines count the taps asked for.
 */
function beginRoundC() {
  keptLine();
  Object.assign(values, KEPT);
  familyRestMs = FAMILY_REST_MS;
  padBand.on = true;
  showHold();
  tapsCounted.on = true;
}

/**
 * Part 0, the start lines of round 5c that the page writes once the application's and the page's
 * first ones stand (harness/F.6/SESSION.md, "The order of a session of round 5c"): the `kept` line;
 * then, where the scenes of `mid` and `full` do not stand yet, as in the owner's session of 5c, one
 * JSON reply of each, written as no `reply` line, their scenes built and drawn once, and their two
 * `index` lines. A scripted run has them from its parts of 5b, and writes the `kept` line alone, a
 * second time.
 */
async function startC() {
  part = "start";
  await setPadPart(0);
  beginRoundC();
  await flush();
  if (!indexes.mid || !indexes.full) {
    await replyOnce(["mid", "full"]);
    await makeScenes(["mid", "full"]);
    await makeIndexes();
  }
  return true;
}

/** The title of round 5c's trial of the pad and of its two questions, in part 0. */
const TRIAL_C_TITLE = "A trial of the pad";

/**
 * Part 0, the way out read again and the pad's trial (the plan of round 5c, section 2): the way out
 * shown whole as the sheet gives it, as round 5b's panel shows it, and Return once it has been read,
 * after which the page tells the application so (`way_out_shown`), without which no hold is allowed.
 * Then, in the owner's session, the first hold of the start, a short one: round 5b's trial of five
 * seconds (`trial`), word for word, with its first second not judged and its two questions apart,
 * `trial_vanished` and `trial_back`. An N to the second ends the session as in round 5b (`notBack`):
 * no other part begins, every later hold is refused, the watcher is told to watch the pointer once the
 * harness ends, and the screen gives the keys that close the harness. A Return on a refused T closes
 * the harness. Either gives `false`. A scripted run passes the way out by Return and makes no trial,
 * since a run without the pad holds nothing.
 */
async function wayOutC() {
  part = "way out";
  await setPadPart(0);
  show(
    "The way out",
    `<p>Read it before the pad is held. Here it is, as the sheet gives it. While the pad is held the
     pointer is frozen and hidden. If one step does not give it back, take the next.</p>
     ${WAY_OUT}
     <p>An external mouse does not help: while the pad is held the pointer is detached from every
     pointing device. The first three steps stand in the band beneath the map whenever the pad is
     held.</p>
     <p>Press <kbd>Return</kbd> when you have read it.</p>`,
  );
  await key(["Enter"], "Enter");
  await invoke("way_out_shown");
  if (plan.scripted) return true;
  const back = await trial(TRIAL_C_TITLE);
  if (back === null) return false;
  if (!back) {
    await notBack(TRIAL_C_TITLE);
    return false;
  }
  return true;
}

/**
 * Part 1, the families by themselves (the plan of round 5c, section 2): hands off and the pad free,
 * `family-near`, `family-far` and `family-max` as in round 5b with the rest of 150 ms, and then
 * `family-long`. F and G are not offered: no statement of round 5c reads a `seen` line.
 */
async function familiesC() {
  part = "families";
  await setPadPart(1);
  const title = partTitle(1, "families, by themselves");
  const full = scenes.full;
  drawStill(full, { cx: 0, cy: 0, p: furthestP(full) });
  show(
    title,
    `<p>Nothing to do for about a minute and a half, and the pad stays free. The largest sheet stands
     still, and the words of one family light up in blue and go out again, over and over: that coming
     and going is meant. Watch, or rest.</p>
     <p>Press <kbd>Return</kbd> to begin.</p>`,
    "low",
  );
  await key(["Enter"], "Enter");
  await familyLegs(true);
  return true;
}

/** The named tiles of each leg of round 5c's part 2 in a scripted run (the plan of round 5c, section 9). */
const SCRIPTED_RING_TARGETS = 2;

/**
 * How many draws of named tiles round 5c's legs have made in this session: the attempt's number of
 * the last. It counts on across `named-rings-1`, `named-rings-2` and each run of either again (the
 * plan of round 5c, section 7), so that no two draws share a seed.
 */
let attemptC = 0;

/**
 * The targets of a leg of round 5c's part 2, `named-rings-1` or `named-rings-2`, each with its ring
 * (the plan of round 5c, section 7): twenty chosen as round 5b's are, by round 5c's seed and the
 * attempt's number, none named before in the session, and given their rings and their order by
 * `ringTargets`. A scripted run names two (its section 9): thin and then heavy in `named-rings-1`,
 * heavy and then thin in `named-rings-2`, so that both rings are drawn and read in each; the order of
 * the blocks is the owner's alone.
 */
function drawRings(name, scene, camera) {
  attemptC += 1;
  const count = plan.scripted ? SCRIPTED_RING_TARGETS : TARGETS;
  const chosen = chooseTargets(scene, stage, camera, count, attemptC, namedBefore, SEED_C);
  if (!plan.scripted) return ringTargets(scene, chosen, attemptC, name);
  const turns = name === "named-rings-2" ? ["heavy", "thin"] : ["thin", "heavy"];
  return chosen.map((tile, k) => ({ tile, ring: turns[k % turns.length] }));
}

/**
 * Part 2, the named tiles with two rings (the plan of round 5c, section 2): `mid` still on its middle
 * at the middle of `read_px`, 6.125 px to a unit; `named-rings-1`, an owner's leg with the pad held,
 * twenty tiles each ringed thin or heavy and named in turn, with the trackpad never tapping; then
 * twenty more in `named-rings-2`, a hold of its own; and after it the question `rings_confused`. A leg
 * cut short is run again whole with twenty new tiles, or left out; a `named-rings-2` left out is
 * followed by no question. A scripted run passes each panel by T and names two tiles a leg.
 */
async function ringsC() {
  part = "named";
  await setPadPart(2);
  const title = partTitle(2, "the named tiles");
  const count = plan.scripted ? SCRIPTED_RING_TARGETS : TARGETS;
  const words = { 2: ["two", "Two"], 20: ["twenty", "Twenty"] }[count] ?? [String(count), String(count)];
  const still = () => drawStill(scenes.mid, { cx: 0, cy: 0, p: MIDDLE_OF_READ });
  const ringLeg = (name) => () =>
    namedLeg(name, MIDDLE_OF_READ, { draw: (scene, camera) => drawRings(name, scene, camera), taps: () => 0 });
  still();
  await padLeg(
    title,
    `<p>Press <kbd>T</kbd> to hold the pad. A word is named ${words[0]} times, one after another: its tile
     gets a blue ring, thin for some words and thick for others, and the word is written beneath the
     sheet. Touch the trackpad: the tile under your finger gets a thick blue line round it. Slide until
     your line is on the ringed tile, where it takes the ring's place, and lift. Two fingers and the
     keys do not move the sheet here, and a second finger on the pad ends that word's try as missed.
     Keep your finger off the trackpad until the ring is there. The trackpad does not tap in this
     part.</p>`,
    ringLeg("named-rings-1"),
  );
  still();
  const second = await padLeg(
    title,
    `<p>${words[1]} more, in the same way, with thin and thick rings mixed as before. Press <kbd>T</kbd> to
     hold the pad.</p>`,
    ringLeg("named-rings-2"),
  );
  if (second) {
    await question("rings_confused", title, "<p>Was the thick ring ever hard to tell from the line under your finger?</p>");
  }
  return true;
}

// ---------------------------------------------------------------- round 5c: the taps

/** The size of part 3's stage, `mid` still on its middle: 12 px to a unit. */
const FELT_P = 12;
/** The lengths of `taps-free` and `taps-held` that their `leg` lines give, in s: the longest each can run. */
const TAPS_FREE_S = 24;
const TAPS_HELD_S = 40;
/**
 * The probes of part 3 by hand (the plan of round 5c, section 5, "Probes"): six in `taps-free`; in
 * `taps-held` until six replies say that a tap was made with a touch down, or ten have been asked; the
 * first 2,000 ms after the Return, or in `taps-held` after the leg's first `down`, or 4,000 ms after
 * the leg begins where no `down` has come; and the leg ends 2,000 ms after the last.
 */
const PROBES = 6;
const PROBES_MOST = 10;
const PROBE_FIRST_MS = 2000;
const PROBE_NO_DOWN_MS = 4000;
const PROBE_AFTER_MS = 2000;
/**
 * A scripted run's probes (the plan's section 9): three, 300 ms apart from 300 ms after the leg begins,
 * a Space played 150 ms after each, the played touch lifted at 1,200 ms and the leg's end at 1,300.
 */
const SCRIPTED_PROBES = { first: 300, every: 300, count: 3, space: 150, lift: 1200, end: 1300 };
/** `owner-taps`'s length, and a scripted run's bound, in s; Return ends it from one minute on. */
const OWNER_TAPS_S = 180;
const SCRIPTED_OWNER_TAPS_S = 30;
const FINISH_FROM_MS = 60000;
/** How long the band says that form 2 is left out, after its key, in ms. */
const LEFT_OUT_SHOWN_MS = 2000;
/** Whether the owner chose a kind for one word in part 3 (`main_kind`), which part 4's panel names. */
let kindChosen = false;

/**
 * A question answered by 1, 2 or 3, its text saying so: the answer is written as the number. A
 * scripted run passes it by `scripted` and writes no answer.
 */
async function pick(name, title, text, scripted) {
  show(title, text, "low");
  const k = await key(["1", "2", "3"], scripted);
  const value = Number(k);
  answer(name, value);
  await flush();
  return value;
}

/**
 * `taps-free` or `taps-held` (the plan of round 5c, section 5, "Probes"): `mid` still on its middle at
 * 12 px to a unit, the pen's messages selecting nothing, and the page asking for taps of the main
 * pattern on timers of its own, with gaps drawn by the leg's seed and the attempt's number; a press of
 * Space writes a `press` line, as long as the leg runs. A tap is asked only while the taps are on, and
 * in a sitting's held leg only while the pad is held. A scripted run plays a touch kept still at the
 * stage's middle for the whole leg, three probes 300 ms apart, and a Space 150 ms after each, whose
 * moment is the application's clock read as it is played.
 */
async function probeLeg(name, held) {
  const scene = scenes.mid;
  const camera = { cx: 0, cy: 0, p: FELT_P };
  attempts[name] = (attempts[name] ?? 0) + 1;
  const gap = probeGaps(name, attempts[name]);
  const scripted = plan.scripted;
  const player = scripted ? new Player(name) : null;
  /** The probes of the leg so far, asked or passed over once the taps are off; the replies with a tap made under a touch. */
  let n = 0;
  let made = 0;
  /** The leg's time at which it ends, once known; and whether the probes of `taps-held` have begun. */
  let endAt = null;
  let begun = false;
  const probeTap = () => {
    n += 1;
    if (taps.off || (held && !scripted && !hold.on)) return;
    const reply = (message) => {
      if (message.made === 1 && message.touches >= 1) made += 1;
    };
    askTap(taps.main, "probe", null, { n, onReply: reply });
  };
  /** The probes of `taps-held` by hand, one after another, until enough replies say made or ten are asked. */
  const nextProbe = () => {
    if (endAt !== null) return;
    probeTap();
    const asked = sinceLegBegan();
    later(PROBE_AFTER_MS, () => {
      if (made >= PROBES || n >= PROBES_MOST) endAt = asked + PROBE_AFTER_MS;
    });
    later(gap(), nextProbe);
  };
  const playSpace = () =>
    coreNow().then((t) => {
      lastKeyAt = t;
      play("Space");
    });
  const onSpace = (event) => {
    if (event.metaKey || event.ctrlKey || event.altKey || event.repeat) return;
    if (keyOf(event.code) !== "Space") return;
    event.preventDefault();
    line("press", { at: lastKeyAt ?? "none", leg: name, key: "Space" });
    lastKeyAt = null;
  };
  const begin = (at) => {
    window.addEventListener("keydown", onSpace);
    if (scripted) {
      const s = SCRIPTED_PROBES;
      player.add([
        { at, id: 1, phase: "began", x: 0.5, y: 0.5 },
        { at: at + s.lift, id: 1, phase: "ended", x: 0.5, y: 0.5 },
      ]);
      for (let k = 0; k < s.count; k++) {
        later(s.first + k * s.every, probeTap);
        later(s.first + k * s.every + s.space, playSpace);
      }
      endAt = at + s.end;
    } else if (!held) {
      let t = PROBE_FIRST_MS;
      for (let k = 1; k <= PROBES; k++) {
        later(t, probeTap);
        if (k < PROBES) t += gap();
      }
      endAt = at + t + PROBE_AFTER_MS;
    } else {
      later(PROBE_NO_DOWN_MS, () => {
        if (begun) return;
        begun = true;
        nextProbe();
      });
    }
  };
  const hook = (event) => {
    if (!held || scripted || begun || event.kind !== "down") return;
    begun = true;
    later(PROBE_FIRST_MS, nextProbe);
  };
  try {
    await leg(name, scene, {
      secs: held ? TAPS_HELD_S : TAPS_FREE_S,
      hand: true,
      pFrom: FELT_P,
      pTo: FELT_P,
      roundB: true,
      touch: { select: false, hook },
      before: (k, at) => {
        if (k === 0) begin(at);
        if (player) player.frame(at);
      },
      path: (k, at) => (endAt !== null && at >= endAt ? null : camera),
      band: () => "Keep one finger resting still on the trackpad. Press Space each time you feel a tap.",
    });
  } finally {
    window.removeEventListener("keydown", onSpace);
  }
}

/**
 * `taps-kinds` (the plan of round 5c, section 5, "Kinds"): `mid` still at 12 px to a unit, and the
 * three kinds of tap in turn, each a block of single taps and a quick run, asked on timers of the
 * page; the band names each block as it plays. A tap is asked only while the taps are on and, in a
 * sitting, while the pad is held.
 */
async function kindsLeg() {
  const scene = scenes.mid;
  const camera = { cx: 0, cy: 0, p: FELT_P };
  const schedule = kindSchedule(plan.scripted);
  let endAt = null;
  const kindTap = (t) => {
    if (taps.off || (!plan.scripted && !hold.on)) return;
    askTap(PATTERNS[t.kind - 1], "kind", null, { n: t.n, kind: t.kind, run: t.run });
  };
  const begin = (at) => {
    for (const t of schedule.taps) later(t.at, () => kindTap(t));
    endAt = at + schedule.end;
  };
  const band = () => {
    const at = sinceLegBegan();
    const playing = schedule.taps.filter((t) => t.at <= at).pop();
    return playing ? `Kind ${playing.kind}, ${playing.round === 1 ? "first" : "second"} round.` : "";
  };
  await leg("taps-kinds", scene, {
    secs: 0,
    hand: true,
    pFrom: FELT_P,
    pTo: FELT_P,
    roundB: true,
    touch: { select: false, hook: null },
    before: (k, at) => {
      if (k === 0) begin(at);
    },
    path: (k, at) => (endAt !== null && at >= endAt ? null : camera),
    band,
  });
}

/**
 * Part 3, is a tap felt? (the plan of round 5c, section 2): `mid` still at 12 px to a unit; `taps-free`,
 * begun by Return with the pad free, and `felt_free`; then, where no `taps-off` line stands,
 * `taps-held` with its hold and `felt_held`, whose N turns the taps off (`not_felt`); then, where none
 * stands, `taps-kinds` with its hold, `patterns_differ`, and where Y, `softest` and `main_kind`, which
 * settle the patterns of parts 4 and 5. A leg left out after a cut is followed by none of its
 * questions, and turns nothing off. A scripted run passes the questions by N, Y, Y, 3 and 2.
 */
async function feltC() {
  part = "taps";
  await setPadPart(3);
  const title = partTitle(3, "is a tap felt?");
  const still = () => drawStill(scenes.mid, { cx: 0, cy: 0, p: FELT_P });
  still();
  show(
    title,
    `<p>First with the pointer yours. Rest one finger of one hand on the trackpad, anywhere, and keep it
     there, still, without pressing. Then press <kbd>Return</kbd> with the other hand. For about
     twenty-five seconds the trackpad may tap under your finger, now and then, at uneven times. Each
     time you feel a tap, press <kbd>Space</kbd>. Press nothing when you feel nothing. The pointer may
     move a little under your finger; that does not matter.</p>`,
    "low",
  );
  await key(["Enter"], "Enter");
  await tried(() => probeLeg("taps-free", false));
  await question("felt_free", title, "<p>Did you feel the trackpad tap under your finger?</p>");
  await slowNotice(title);
  if (tapsOffWhy === null) {
    still();
    const ran = await padLeg(
      title,
      `<p>The same with the pad held. Press <kbd>T</kbd> to hold the pad; then rest one finger on the
       trackpad, still, as before. For about twenty-five seconds the trackpad may tap under your finger,
       at uneven times. Each time you feel a tap, press <kbd>Space</kbd> with your other hand. The page
       gives the pad back by itself when the taps are done.</p>`,
      () => probeLeg("taps-held", true),
    );
    if (ran) {
      const felt = await question(
        "felt_held",
        title,
        "<p>Did you feel the trackpad tap under your finger while the pad was held?</p>",
        "low",
        "y",
      );
      if (felt === 0 && tapsOff("not_felt")) {
        show(title, "<p>No tap was felt with the pad held, so the rest of the session has no taps. Press <kbd>Return</kbd> to go on.</p>", "low");
        await key(["Enter"], "Enter");
      }
    }
    await slowNotice(title);
  }
  let softest = null;
  let mainKind = null;
  if (tapsOffWhy === null) {
    still();
    const ran = await padLeg(
      title,
      `<p>Three kinds of tap. Press <kbd>T</kbd> to hold the pad, and rest one finger on the trackpad as
       before. The trackpad plays three kinds of tap in turn, numbered 1, 2 and 3 in the band, and then
       the three again. Each kind is three single taps and then a quick run of taps, such as a finger
       crossing words fast would give. Press nothing: only feel them. About thirty seconds; the page
       gives the pad back by itself.</p>`,
      kindsLeg,
    );
    if (ran) {
      const differ = await question("patterns_differ", title, "<p>Did the three kinds feel different from one another?</p>", "low", "y");
      if (differ === 1) {
        softest = await pick("softest", title, "<p>In the quick runs, which kind felt softest? Press <kbd>1</kbd>, <kbd>2</kbd> or <kbd>3</kbd>.</p>", "3");
        mainKind = await pick(
          "main_kind",
          title,
          "<p>Which kind would you want each time your finger reaches one word? Press <kbd>1</kbd>, <kbd>2</kbd> or <kbd>3</kbd>.</p>",
          "2",
        );
      }
    }
    await slowNotice(title);
  }
  // The patterns of parts 4 and 5 (the plan's section 5, "The rule of a tap").
  kindChosen = mainKind !== null;
  taps.main = mainKind !== null ? PATTERNS[mainKind - 1] : MAIN_UNCHOSEN;
  taps.soft = softest !== null && softest !== mainKind ? PATTERNS[softest - 1] : null;
  return true;
}

/**
 * `n` word tiles of `scene`, each the next in its row after the one before, left to right, every block
 * on the stage at `camera` at least two units in from its edge, whose tile at `place` has a point of
 * paper beside it, half a millimetre of the trackpad beyond its block: of the rows nearest the stage's
 * centre, and of a row's runs the one nearest the stage's centre, the first that has one. The tiles
 * need not abut: on the made-up `full`, at 12 px to a unit on a scripted run's stage, no run of
 * thirteen abutting tiles near the middle has paper beside its tenth, and a played move goes from one
 * tile's centre to the next's, over whatever lies between. Gives the row and the point, or null.
 */
function rowWithPaper(scene, camera, n, place) {
  const hit = indexes[scene.name].hit;
  const half = (0.5 * stage.width) / (plan.pad_width_mm * camera.p);
  const hw = stage.width / 2 / camera.p - 2;
  const hh = stage.height / 2 / camera.p - 2;
  const tiles = scene.reply.tiles;
  const paperBeside = (t) => {
    const i = scene.ti[t];
    const j2 = 2 * scene.tj[t];
    const w = scene.tw[t];
    const points = [];
    for (let f = 1; f < 10; f += 1) points.push([i + (w * f) / 10, j2 - half], [i + (w * f) / 10, j2 + 2 + half]);
    points.push([i - half, j2 + 1], [i + w + half, j2 + 1]);
    points.sort((a, b) => Math.abs(a[0] - (i + w / 2)) - Math.abs(b[0] - (i + w / 2)));
    const found = points.find(([x, y]) => hit.at(x, y) === -1);
    return found ? { x: found[0], y: found[1] } : null;
  };
  const middle = Math.floor(camera.cy / 2);
  for (let d = 0; d <= 16; d++) {
    for (const j of d === 0 ? [middle] : [middle + d, middle - d]) {
      if (2 * j < camera.cy - hh || 2 * j + 2 > camera.cy + hh) continue;
      const row = [];
      for (let k = 0; k < scene.count; k++) {
        if (scene.tj[k] !== j || !tiles[k].slots.some((slot) => slot !== null)) continue;
        if (scene.ti[k] < camera.cx - hw || scene.ti[k] + scene.tw[k] > camera.cx + hw) continue;
        row.push(k);
      }
      row.sort((a, b) => scene.ti[a] - scene.ti[b]);
      const runs = [];
      for (let s = 0; s + n <= row.length; s++) runs.push(row.slice(s, s + n));
      const far = (run) => Math.abs((scene.ti[run[0]] + scene.ti[run[n - 1]] + scene.tw[run[n - 1]]) / 2 - camera.cx);
      runs.sort((a, b) => far(a) - far(b));
      for (const run of runs) {
        const paper = paperBeside(run[place]);
        if (paper) return { row: run, paper };
      }
    }
  }
  return null;
}

/**
 * What a scripted run plays in `owner-taps` (the plan of round 5c, section 9), from the leg's frames:
 * on `full`, a row of thirteen word tiles A0 to A12 nearest the stage's centre and a point of paper
 * beside A9; for the forms 1, 2, 3 and 0 in turn, the keys 2, 3 and 0 played between, one touch, each
 * step played by the first frame at or after its time from the touch's start: down at A0 at 0 ms, a
 * move to A1 at 300 and to A2 at 600, one batch of moves to A3, A4, A5 and A6 at 900 and one to A7 and
 * A8 at 940, to A9 at 1,250, onto the paper at 1,550 and back onto A9 at 1,850, and the lift at 2,150,
 * then 300 ms before the next key. Then, in form 0, a fresh touch down onto A9, a move onto A10 300 ms
 * later, a second touch 300 ms later, which cancels the first, and both lifted 100 ms later. Then the
 * keys 1 and S; a pinch of +300 per cent about the middle, one more at the bound, and one of -95 per
 * cent, each played once the one before came back; slides of 2,000 points to the left, each once the
 * one before came back, until one after the first that the disc held at its edge; the key C; on `mid`
 * a fresh touch, down and two moves onto tiles, and its lift; and the leg's end. `end()` ends the leg.
 * Gives the function the leg calls before each frame.
 */
function ownerTapsScript(full, mid, cameras, end) {
  const player = new Player("owner-taps");
  const found = rowWithPaper(full, cameras.full, 13, 9);
  const other = rowOfTiles(mid, cameras.mid, 3);
  if (found === null || other.length < 3) {
    tell(`owner-taps: no row of thirteen tiles with paper beside the tenth (${found === null}) or of three on mid (${other.length})`);
    return () => end();
  }
  const a = found.row;
  const at = (scene, camera, t, ms, phase, id = 1) => ({
    at: ms,
    id,
    phase,
    ...sheetToPad(scene.ti[t] + scene.tw[t] / 2, 2 * scene.tj[t] + 1, camera, stage),
  });
  const onFull = (t, ms, phase, id = 1) => at(full, cameras.full, t, ms, phase, id);
  const formTouch = (t0) => [
    onFull(a[0], t0, "began"),
    onFull(a[1], t0 + 300, "moved"),
    onFull(a[2], t0 + 600, "moved"),
    ...[3, 4, 5, 6].map((q) => onFull(a[q], t0 + 900, "moved")),
    ...[7, 8].map((q) => onFull(a[q], t0 + 940, "moved")),
    onFull(a[9], t0 + 1250, "moved"),
    { at: t0 + 1550, id: 1, phase: "moved", ...sheetToPad(found.paper.x, found.paper.y, cameras.full, stage) },
    onFull(a[9], t0 + 1850, "moved"),
    onFull(a[9], t0 + 2150, "ended"),
  ];
  /** The played slides and pinches, and how many of them have been sent. */
  let sent = 0;
  const gesture = (event) => {
    sent += 1;
    invoke("play_events", { events: [{ after_ms: 0, ...event }] })
      .then((n) => line("played", { what: "events", leg: "owner-taps", n }))
      .catch(failed);
  };
  const came = () => stopWatch !== null && stopWatch.came >= sent;
  /** Each item is ready at a time after the one before it ran, or once a condition holds. */
  const queue = [];
  let since = 0;
  const after = (ms, run) => queue.push({ ready: (now) => now >= since + ms, run });
  const once = (ready, run) => queue.push({ ready, run });
  after(300, (now) => player.add(formTouch(now)));
  for (const k of ["2", "3", "0"]) {
    after(2450, () => play(k));
    after(100, (now) => player.add(formTouch(now)));
  }
  after(2450, (now) =>
    player.add([
      onFull(a[9], now, "began"),
      onFull(a[10], now + 300, "moved"),
      onFull(a[11], now + 600, "began", 2),
      onFull(a[10], now + 700, "ended"),
      onFull(a[11], now + 700, "ended", 2),
    ]),
  );
  after(1000, () => play("1"));
  after(100, () => play("s"));
  after(100, () => gesture({ kind: "magnify", by: 3 }));
  once(came, () => gesture({ kind: "magnify", by: 3 }));
  once(came, () => gesture({ kind: "magnify", by: -0.95 }));
  // Slides to the left until the disc holds the centre at its edge, and one more there; twenty at most.
  let slides = 0;
  let last = false;
  once(
    () => {
      if (!came()) return false;
      if (last || slides >= 20) return true;
      if (stopWatch.edge > 0) last = true;
      slides += 1;
      gesture({ kind: "scroll", dx: -2000, dy: 0 });
      return false;
    },
    () => {},
  );
  after(100, () => play("c"));
  after(100, (now) =>
    player.add([
      at(mid, cameras.mid, other[0], now, "began"),
      at(mid, cameras.mid, other[1], now + 300, "moved"),
      at(mid, cameras.mid, other[2], now + 600, "moved"),
      at(mid, cameras.mid, other[2], now + 900, "ended"),
    ]),
  );
  after(1200, () => end());
  return (k, now) => {
    while (queue.length > 0 && queue[0].ready(now)) {
      queue.shift().run(now);
      since = now;
    }
    player.frame(now);
  };
}

/**
 * `owner-taps` (the plan of round 5c, sections 2 and 5): an owner's leg with the pad held, on `full`
 * opening on its middle at 6.125 px to a unit (12 in a scripted run), moved by two fingers within
 * 6.125 to 48 and held on the disc of the sheet's reach, `=` and `-` as in `owner-family`; one finger
 * selects, every passing goes through the rule of a tap, and families light after 150 ms. The keys 1,
 * 2, 3 and 0 choose the form (2 refused where it has no soft pattern, which the band says for two
 * seconds), `[` and `]` its value, S the taps at the stops, C the sheet shown, `full` or `mid`, each
 * keeping its camera; Return ends the leg from one minute on, and it ends by itself at three minutes.
 * The forms open at theirs as the leg begins, and its first frame writes its `taps` and `show` lines.
 * Gives whether a stop asked for a tap.
 */
async function ownerTaps() {
  const full = scenes.full;
  const mid = scenes.mid;
  const opening = plan.scripted ? FAMILY_P : MIDDLE_OF_READ;
  const cameras = { full: { cx: 0, cy: 0, p: opening }, mid: { cx: 0, cy: 0, p: opening } };
  let shown = full;
  for (const scene of [full, mid]) {
    scene.selected = -1;
    scene.lights.reset(-1);
  }
  taps.open();
  stopWatch = { atEdge: false, came: 0, near: 0, far: 0, edge: 0, asked: false };
  setHands(full, cameras.full, MIDDLE_OF_READ, P_NEAR, true);
  hands.keys = true;
  let finish = false;
  let leftOutUntil = -Infinity;
  const tapsLine = (by, at) =>
    line("taps", {
      form: taps.form,
      slow_ms: taps.slowMs,
      gap_ms: taps.gapMs,
      stops: taps.stops ? 1 : 0,
      main: taps.main,
      soft: taps.soft ?? "none",
      at,
      by,
    });
  const showLine = (at) => line("show", { sheet: shown.name, at, p: hands.camera.p });
  /** C: the selection of the sheet left cleared by the page's script, and the other sheet shown with its own camera. */
  const change = () => {
    select(shown, -1, "script");
    finger.reset();
    shown = shown === full ? mid : full;
    touchLeg.scene = shown;
    setHands(shown, cameras[shown.name], MIDDLE_OF_READ, P_NEAR, true);
    shown.lights.reset(shown.selected);
    stopWatch.atEdge = false;
    showLine(sinceLegBegan());
  };
  const onKey = (event) => {
    if (event.metaKey || event.ctrlKey || event.altKey) return;
    const k = keyOf(event.code);
    const stepping = k === "[" || k === "]";
    if (event.repeat && !stepping) return;
    const at = sinceLegBegan();
    if (k === "0" || k === "1" || k === "2" || k === "3") {
      if (!taps.allows(Number(k))) leftOutUntil = at + LEFT_OUT_SHOWN_MS;
      else if (taps.setForm(Number(k))) tapsLine("key", at);
    } else if (stepping) {
      if (taps.step(k === "[" ? -1 : 1)) tapsLine("key", at);
    } else if (k === "s") {
      taps.stops = !taps.stops;
      tapsLine("key", at);
    } else if (k === "c") {
      change();
    } else if (k === "Enter") {
      if (at >= FINISH_FROM_MS) finish = true;
    } else {
      return;
    }
    event.preventDefault();
  };
  const formWords = () => {
    if (taps.off || taps.form === 0) return "off";
    if (taps.form === 1) return "1, every word";
    if (taps.form === 2) return `2, slow and fast differ, divide at ${taps.slowMs} ms`;
    return `3, fast thinned, at least ${taps.gapMs} ms apart`;
  };
  const script = plan.scripted
    ? ownerTapsScript(full, mid, cameras, () => {
        finish = true;
      })
    : null;
  const secs = plan.scripted ? SCRIPTED_OWNER_TAPS_S : OWNER_TAPS_S;
  try {
    await leg("owner-taps", () => shown, {
      secs,
      hand: true,
      pFrom: MIDDLE_OF_READ,
      pTo: P_NEAR,
      roundB: true,
      moves: true,
      families: true,
      touch: { select: true, hook: null, taps: true },
      before: (k, at) => {
        if (k === 0) {
          tapsLine("start", 0);
          showLine(0);
          window.addEventListener("keydown", onKey);
        }
        if (script) script(k, at);
      },
      path: () => (finish ? null : { ...hands.camera }),
      band: () =>
        sinceLegBegan() < leftOutUntil
          ? "2 is left out: in part 3, no kind felt softer than the one that taps for one word."
          : `Taps: ${formWords()}. Stops: ${taps.stops ? "on" : "off"}. ${shown === full ? "60,000" : "13,000"} words.`,
      extra: { form: taps.form, slow_ms: taps.slowMs, gap_ms: taps.gapMs, stops: taps.stops ? 1 : 0 },
    });
  } finally {
    window.removeEventListener("keydown", onKey);
    hands.keys = false;
    hands.disc = null;
  }
  const askedAtStop = stopWatch.asked;
  stopWatch = null;
  for (const scene of [full, mid]) {
    scene.selected = -1;
    scene.lights.reset(-1);
  }
  return askedAtStop;
}

/**
 * Part 4's panel (the plan of round 5c, section 2), with the sentence of form 2 replaced where form 2
 * has no soft pattern, and that of form 1 ending at "alike" where no kind was chosen for one word.
 */
function inUseText() {
  const one = kindChosen ? "<kbd>1</kbd>: every word taps alike, with the kind you chose for one word." : "<kbd>1</kbd>: every word taps alike.";
  const two =
    taps.soft !== null
      ? "<kbd>2</kbd>: words reached slowly tap with that kind, and words crossed fast with the kind you found softest."
      : "2 is left out: in part 3, no kind felt softer than the one that taps for one word.";
  return `<p>Press <kbd>T</kbd> to hold the pad. Then use the sheet as you like, one finger to select and two
     to slide and pinch: every word your finger passes onto taps.</p>
     <p>Three ways of giving a fast crossing can be switched at any time. ${one} ${two} <kbd>3</kbd>: words
     crossed fast are thinned to fewer taps. <kbd>[</kbd> and <kbd>]</kbd> make the divide between slow and
     fast (in 2), or the least time between taps (in 3), shorter and longer; the band shows it.</p>
     <p><kbd>S</kbd> turns on a tap when a pinch reaches the nearest or the furthest view, or a slide reaches
     the edge of the sheet, and <kbd>S</kbd> again turns it off; <kbd>=</kbd> and <kbd>-</kbd> never make
     that tap. <kbd>C</kbd> changes between the sheet of 60,000 words and that of 13,000; on either, the
     sheet goes no further out than the size at which a finger still picks out one word, and that is the
     furthest view here. <kbd>=</kbd> and <kbd>-</kbd> bring the sheet nearer and further. <kbd>0</kbd>
     turns every tap off, and <kbd>1</kbd>, <kbd>2</kbd> or <kbd>3</kbd> turns them on again.</p>
     <p>Use what you keep for a while before you finish: what is in force when you finish is what is
     kept. Press <kbd>Return</kbd> to finish, from one minute on; after three minutes the page finishes
     by itself.</p>`;
}

/**
 * Part 4, the taps in use (the plan of round 5c, section 2), where no `taps-off` line stands: `full`
 * on its middle at 6.125 px to a unit behind the panel, `owner-taps` with its hold, and after it the
 * answers `tap_form`, `tap_value` and `stop_taps`, and the questions: where a tap is kept, `tap_late`,
 * `tap_too_many` and `fast_softer`; `tap_heard`; and, where a stop asked for a tap, `keep_stop_taps`.
 * A leg left out after a cut is followed by none of them. A scripted run passes each by N.
 */
async function inUseC() {
  if (tapsOffWhy !== null) return true;
  part = "taps in use";
  await setPadPart(4);
  const title = partTitle(4, "taps in use");
  drawStill(scenes.full, { cx: 0, cy: 0, p: MIDDLE_OF_READ });
  let stopAsked = false;
  const ran = await padLeg(title, inUseText(), async () => {
    stopAsked = await ownerTaps();
  });
  if (ran) {
    answer("tap_form", taps.form);
    answer("tap_value", taps.value());
    answer("stop_taps", taps.stops ? 1 : 0);
    await flush();
    const kept = "<p>With the taps as you left them:";
    if (taps.form !== 0) {
      await question("tap_late", title, `${kept} did a tap ever come late, after the line round the word had already moved on?</p>`);
      await question("tap_too_many", title, `${kept} were there ever too many taps?</p>`);
      await question("fast_softer", title, `${kept} did crossing many words quickly feel softer than reaching one word slowly?</p>`);
    }
    await question("tap_heard", title, "<p>Did you hear the taps, as a sound?</p>");
    if (stopAsked) {
      await question(
        "keep_stop_taps",
        title,
        "<p>Keep a tap when a pinch reaches the nearest or the furthest view, or a slide the edge of the sheet?</p>",
      );
    }
  }
  await slowNotice(title);
  return true;
}

/**
 * The targets of `named-taps` (the plan of round 5c, section 7): twenty chosen as part 2's are, by
 * round 5c's seed and the attempt's number that counts on across its named legs, none named before in
 * the session, every one with the heavier ring; a scripted run names two.
 */
function drawHeavy(scene, camera) {
  attemptC += 1;
  const count = plan.scripted ? SCRIPTED_RING_TARGETS : TARGETS;
  return chooseTargets(scene, stage, camera, count, attemptC, namedBefore, SEED_C).map((tile) => ({ tile, ring: "heavy" }));
}

/**
 * Part 5, the named tiles once more (the plan of round 5c, section 2): `mid` still on its middle at
 * 6.125 px to a unit, `named-taps` with its hold, every ring heavy and the taps as part 4 left them, or
 * none where a `taps-off` line stands or the form kept is 0; its `taps` line, as its first frame
 * begins, gives the form, 0 where no tap is asked.
 */
async function namedTapsC() {
  part = "named taps";
  await setPadPart(5);
  const title = partTitle(5, "the named tiles once more");
  const count = plan.scripted ? SCRIPTED_RING_TARGETS : TARGETS;
  const words = { 2: "Two", 20: "Twenty" }[count] ?? String(count);
  const on = tapsOffWhy === null && taps.form !== 0;
  const form = on ? taps.form : 0;
  const fields = { form, slow_ms: taps.slowMs, gap_ms: taps.gapMs, stops: taps.stops ? 1 : 0 };
  drawStill(scenes.mid, { cx: 0, cy: 0, p: MIDDLE_OF_READ });
  await padLeg(
    title,
    `<p>Press <kbd>T</kbd> to hold the pad. ${words} words, named one after another as in part 2, every ring
     thick, and ${on ? "the trackpad tapping as you left it in part 4" : "the trackpad does not tap"}. Touch,
     slide until your line is on the ringed tile, and lift. Keep your finger off the trackpad until the
     ring is there.</p>`,
    () =>
      namedLeg("named-taps", MIDDLE_OF_READ, {
        draw: drawHeavy,
        taps: () => form,
        rule: on,
        extra: fields,
        start: () => line("taps", { ...fields, main: taps.main, soft: taps.soft ?? "none", at: 0, by: "start" }),
      }),
  );
  await slowNotice(title);
  return true;
}

// ---------------------------------------------------------------- round 5d

/**
 * What round 5d's screen about power says goes on all the same: off mains power, or with Low Power Mode
 * on, no result of round 5d loses its verdict (power bars statements 1, 2 and 15 alone, none of which
 * draws on 5d), but the times of frames and of taps given beside its results are not taken as in the
 * earlier rounds.
 */
const POWER_D =
  "the times of the frames and of the taps given beside this round's results may then differ from the earlier rounds'; the results themselves keep their verdicts";

/**
 * The owner's session of round 5d (`--sitting 5d`), as the plan of round 5d's section 5 has it and as
 * round 5c's is built: the screen about power where the `power` line does not say mains power with Low
 * Power Mode off, the introduction word for word and full screen, the start lines with the trial of the
 * scene's means and the atlas, and then the parts of round 5d (`roundDParts`): the rest of the start with
 * the way out read again and the pad's trial with its two questions, and parts 1 to 4, each leg held by
 * the T its own panel asks for and given back by the page after its last frame, one leg to a hold. A leg
 * cut short is offered again whole by T or left out by N (`padLeg`), and a leg left out is followed by
 * none of its questions. A part that gives `false` has ended the session itself (the trial's pointer did
 * not come back, or a Return on a refused T closed the harness), and no part follows it. No `reply` line,
 * no `shader-check`, no `look` and no `events-60k` is written in it.
 */
async function sessionD(face) {
  if (!onMains(plan.power)) {
    show("Mains power", powerScreen(plan.power, POWER_D));
    await key(["Enter"], "Enter");
  }
  show(
    "Round 5d",
    `<p>This session tries three things on the map: picking a word with a click at the smallest size; two
     ways of marking the word you pick; and how the map feels in use, with a tap each time the blue line
     reaches a new word. One way of marking is the blue plate: the whole tile turns blue, with its
     characters in white. The other is the blue ring, which runs just inside the tile's edge. A press of the
     trackpad picks the word the blue line is on at the moment you press down, even if your finger goes on
     sliding while you hold the press. The blue line now stays on the last word while your finger crosses empty
     space, and lifting your finger usually no longer moves it onto a word you only brushed. It takes about
     twelve minutes.</p>
     <p>At times the pointer will be frozen and hidden. The way out is on the sheet, and the band beneath
     the map shows its first three steps whenever the pad is held.</p>
     <p>Press <kbd>Return</kbd> to go to full screen.</p>`,
  );
  await key(["Enter"], "Enter");
  await invoke("set_full", { on: true });
  await settle();
  await startParts(face);
  part = "start";
  show("Starting", "<p>Nothing to do: wait while the page prepares the sheets, about half a minute.</p>");
  await painted();
  if (!(await roundDParts())) return;
  await done();
}

/**
 * The parts of round 5d (the plan of round 5d, section 5), each an entry that `roundDParts` runs in
 * turn, after round 5c's in a scripted run: `part`, the number of the part that `pad.jsonl` is told (0
 * the start and its trial, 1 to 4 the parts); `run(entry)`, which gives `false` where it has ended the
 * session itself; and, for a leg of targets, its `leg`, its `sheet`, its size `p`, and its count of
 * targets by hand (`count`) and in a scripted run (`scripted`, the plan's section 6). `click-tempt`'s
 * entry carries `scriptedRule: "other"`, which `ruleOf` alone reads: a scripted run plays that leg's
 * clicks under the value of `CLICK_RULE` that the other legs are not played under (section 9), and in
 * the owner's sitting every leg runs on `CLICK_RULE`.
 */
const ROUND_D_PARTS = [
  { part: 0, run: startD },
  { part: 0, run: wayOutC },
  { part: 1, leg: "marks", sheet: "mid", p: MIDDLE_OF_READ, count: 12, scripted: 2, run: marksD },
  { part: 2, leg: "click-mid-1", sheet: "mid", p: MIDDLE_OF_READ, count: 20, scripted: 2, run: clickLegD },
  { part: 2, leg: "click-mid-2", sheet: "mid", p: MIDDLE_OF_READ, count: 20, scripted: 2, run: clickLegD },
  { part: 2, leg: "click-tempt", sheet: "mid", p: MIDDLE_OF_READ, count: 12, scripted: 2, scriptedRule: "other", run: clickLegD },
  { part: 2, leg: "click-full", sheet: "full", p: MIDDLE_OF_READ, count: 20, scripted: 2, run: clickLegD },
  { part: 2, leg: "click-12", sheet: "mid", p: 12, count: 6, scripted: 1, run: clickLegD },
  { part: 2, leg: "click-48", sheet: "mid", p: 48, count: 6, scripted: 1, run: clickLegD },
  { part: 3, leg: "free", run: freeD },
  { part: 4, run: questionsD },
];

/** The four parts of round 5d, as its panels count them. */
const PARTS_D = 4;
const partTitleD = (n, what) => `Part ${n} of ${PARTS_D}: ${what}`;
/** What the band says beneath the named word from an early click until the next click (the lead's D15). */
const TOO_SOON_D = "Too soon to count: click again.";
/** `free`'s halves and length: 75 s a sheet by hand, and 10 s and 5 s in a scripted run (the plan's section 9). */
const FREE_HALF_MS = 75000;
const FREE_S = 150;
const SCRIPTED_FREE_HALF_MS = 10000;
const SCRIPTED_FREE_S = 15;
/** A scripted run's click: its up 110 ms after its down, and the touch's up 35 ms after that (a "slide and click"). */
const PLAYED_CLICK_MS = 110;
const PLAYED_LIFT_AFTER_MS = 35;
/** Where a played path rests by a side: 0.5 mm inside it, in mm of the trackpad (the plan's section 9). */
const BY_SIDE_MM = 0.5;

/**
 * How many draws of targets round 5d's legs have made in this session: the attempt's number of the
 * last. It counts on across 5d's legs, from 1 for `marks`, and each run of a leg again draws anew.
 */
let attemptD = 0;
/** The tiles of `full` named in this session; those of `mid` are `namedBefore`, which rounds 5b and 5c fill too. */
const namedFull = new Set();
const namedOn = (scene) => (scene.name === "mid" ? namedBefore : namedFull);
/** Whether `free` came to its end, without which the four questions of part 4 are not asked. */
let freeRan = false;

/**
 * Round 5d's parts, in turn, and then its end, whose number `pad.jsonl` is told (5). Gives whether they
 * all came to their end.
 */
async function roundDParts() {
  await flush();
  for (const entry of ROUND_D_PARTS) {
    if ((await entry.run(entry)) === false) return false;
  }
  await setPadPart(5);
  return true;
}

/**
 * Round 5d begins (the plan of round 5d, section 5, part 0): every leg from here on runs on `KEPT`,
 * the rest of 150 ms and the taps of `TAPS_D`, the band shows the pad's line, the frame lines count the
 * taps asked for, the page takes the channel's clicks, and the mark of the pick is the ring until
 * `mark_seen`. The `kept` line is written where the round starts its own session; a scripted run has
 * round 5c's, of the same values, and writes none more.
 */
function beginRoundD(ownSession) {
  if (ownSession) keptLine();
  Object.assign(values, KEPT);
  familyRestMs = FAMILY_REST_MS;
  padBand.on = true;
  showHold();
  tapsCounted.on = true;
  clicks.on = true;
  setTapsD();
  pickMark.which = "ring";
  for (const name of ["mid", "full"]) if (scenes[name]) scenes[name].pickedWith = "ring";
}

/** The taps of round 5d, `TAPS_D`, put in force: no key of 5d changes them. */
function setTapsD() {
  taps.form = TAPS_D.form;
  taps.slowMs = TAPS_D.slowMs;
  taps.gapMs = TAPS_D.gapMs;
  taps.stops = TAPS_D.stops;
  taps.main = TAPS_D.main;
  taps.soft = TAPS_D.soft;
}

/** The fields that each `leg` line of round 5d gains: the taps in force. */
const tapsFieldsD = () => ({ form: taps.form, slow_ms: taps.slowMs, gap_ms: taps.gapMs, stops: taps.stops ? 1 : 0 });

/** The `taps … by=start` line that begins every leg of round 5d. */
function tapsLineD() {
  line("taps", { ...tapsFieldsD(), main: taps.main, soft: taps.soft ?? "none", at: 0, by: "start" });
}

/**
 * The mark of the pick changed to `which` (`plate` or `ring`) or written again, with its `mark` line:
 * `by` is `start` (at a leg's start, `at` 0), `answer` (after `mark_seen`, with `at` and `leg` none) or
 * `key` (M in `free`). The scenes draw the pick with it from their next frame, and no `pick` line is
 * written for it.
 */
function setMark(which, by, at = "none", leg = "none") {
  pickMark.which = which;
  for (const name of ["mid", "full"]) if (scenes[name]) scenes[name].pickedWith = which;
  line("mark", { which, by, at, leg });
}

/**
 * Part 0, the start of round 5d: its lines where the round starts its own session (the `kept` line,
 * and one reply of each of `mid` and `full`, their scenes built and drawn once and their two `index`
 * lines), and the two marks drawn once on each sheet, off the stage, so that no frame of a leg is the
 * first to draw with their programs. A scripted run has the scenes from its parts of 5b, and reads the
 * blue plate back here on a tile of each state (`readStates`).
 */
async function startD() {
  part = "start";
  await setPadPart(0);
  const ownSession = !indexes.mid || !indexes.full;
  beginRoundD(ownSession);
  await flush();
  if (ownSession) {
    await replyOnce(["mid", "full"]);
    await makeScenes(["mid", "full"]);
    await makeIndexes();
  }
  for (const name of ["mid", "full"]) warmMarks(scenes[name]);
  if (plan.scripted) {
    readStates(scenes.mid);
    await flush();
  }
  return true;
}

/**
 * Draws `scene` twice outside any leg, with round 5d's two marks on a filled plate far off the stage:
 * the blue plate, which the scene's own programs draw, and then the blue ring, so that the graphics
 * chip has drawn with every program that a mark needs.
 */
function warmMarks(scene) {
  const camera = { cx: 0, cy: 0, p: MIDDLE_OF_READ };
  let far = -1;
  let most = -1;
  for (let k = 0; k < scene.count; k++) {
    if (scene.plateWords[k] !== "filled") continue;
    const d = Math.abs(scene.ti[k]) + Math.abs(2 * scene.tj[k]);
    if (d > most) {
      most = d;
      far = k;
    }
  }
  if (far < 0) return;
  scene.marked = far;
  for (const which of ["plate", "ring"]) {
    scene.markedWith = which;
    drawStill(scene, camera);
  }
  scene.marked = -1;
}

/** The plate of `tile` on the stage at `camera`, in px, as the shaders place it (4.1): 0.3 units inside its block. */
function plateOnStage(scene, tile, camera) {
  const x = (u) => stage.width / 2 + (u - camera.cx) * camera.p;
  const y = (u) => stage.height / 2 + (u - camera.cy) * camera.p;
  const i = scene.ti[tile];
  const j2 = 2 * scene.tj[tile];
  return { left: x(i + 0.3), top: y(j2 + 0.3), right: x(i + scene.tw[tile] - 0.3), bottom: y(j2 + 1.7), radius: 0.2 * camera.p };
}

/** The device px of the frame just drawn that hold `plate`, as `pickColour` takes them. */
function readBox(plate) {
  const ratio = window.devicePixelRatio;
  const x0 = Math.floor(plate.left * ratio);
  const y0 = Math.floor(plate.top * ratio);
  const w = Math.ceil(plate.right * ratio) - x0;
  const h = Math.ceil(plate.bottom * ratio) - y0;
  return { x0, y0, w, h, ratio, data: readDevice(x0, y0, w, h) };
}

/** A colour read back and the colour it is to be, as a `marker-check` line gives them; `none` for what could not be read. */
const colourOf = (colour) => (colour ? colour.join(",") : "none");
const apartOf = (got, expect) => (got && expect ? apartBy(got, expect) : "none");

/** A `marker-check` line of round 5d's two marks, with the fields of a second pixel of the same frame where it has one (`more`). */
function markerCheck(what, node, got, expect, more = {}) {
  line("marker-check", { what, tile: node, got: colourOf(got), expect: colourOf(expect), diff: apartOf(got, expect), ...more });
}

/**
 * The line `what` of the blue plate as a whole: of the pixels 1 px or more inside its rounded edge, the one
 * furthest from every mix of Azurite and Blank, which no colour of the scale, no Ink and no Guide is.
 */
function readRest(what, node, plate, box, more = {}) {
  const got = pickColour(box, insidePlate(plate, 1), farFromMixes);
  markerCheck(what, node, got, got && nearestMix(got), more);
}

/** The fields of a still's second pixel: the one `pick-plate` reads, held to Azurite, or `none` where there is no still. */
const lowFields = (low) => ({ low: colourOf(low), low_expect: colourOf(low && AZURITE), low_diff: apartOf(low, low && AZURITE) });

/**
 * The six readings of the blue plate that a scripted run makes before `marks` (harness/F.6/SESSION.md,
 * `marker-check`): on `scene` at 48 px to a unit, where each character's own square is drawn in full, a
 * still centred on the tile nearest the sheet's middle for each state of a plate, a word with a square of
 * a character's own behind it (which only a word of two characters or more has), and for a pattern. Each
 * still is read twice: the plate as a whole (`readRest`), and the pixel that `pick-plate` reads, at the plate's
 * middle across and 0.15 units above its lower edge, which is to be Azurite, since a Blank plate with Blank
 * characters is a mix at every pixel.
 */
function readStates(scene) {
  const tiles = scene.reply.tiles;
  const states = ["filled", "guide", "unmet", "frontier", "inferred"];
  const wanted = states.map((state) => [state, (k) => scene.plateWords[k] === state && scene.tileSquares[k].length > 0]);
  wanted.push(["pattern", (k) => tiles[k].kind === "pattern"]);
  scene.markedWith = "plate";
  for (const [name, fits] of wanted) {
    const what = `pick-state-${name}`;
    let tile = -1;
    let least = Infinity;
    for (let k = 0; k < scene.count; k++) {
      if (!fits(k)) continue;
      const d = Math.hypot(scene.ti[k] + scene.tw[k] / 2, 2 * scene.tj[k] + 1);
      if (d < least) {
        least = d;
        tile = k;
      }
    }
    if (tile < 0) {
      markerCheck(what, "none", null, null, lowFields(null));
      continue;
    }
    const camera = { cx: scene.ti[tile] + scene.tw[tile] / 2, cy: 2 * scene.tj[tile] + 1, p: P_NEAR };
    scene.marked = tile;
    drawStill(scene, camera);
    const plate = plateOnStage(scene, tile, camera);
    const low = Array.from(readPixel(app.renderer, (plate.left + plate.right) / 2, plate.bottom - 0.15 * camera.p).subarray(0, 3));
    readRest(what, nodeOf(scene, tile), plate, readBox(plate), lowFields(low));
  }
  scene.marked = -1;
}

/** A count and its ordinal as the panels of round 5d write them, in lower case. */
const COUNT_WORDS = { 1: ["one", "first"], 2: ["two", "second"], 6: ["six", "sixth"], 12: ["twelve", "twelfth"], 20: ["twenty", "twentieth"] };
const countWords = (n) => COUNT_WORDS[n] ?? [String(n), `${n}th`];
const capital = (word) => word.charAt(0).toUpperCase() + word.slice(1);
/** The count of targets of a leg's entry in this session. */
const countOf = (entry) => (plan.scripted ? entry.scripted : entry.count);

/** What the two questions of `markAnswer` say of their keys. */
const MARK_KEYS_D =
  "Press <kbd>P</kbd> for the blue plate (the whole tile blue, its characters white), or <kbd>R</kbd> for the blue ring (just inside the tile's edge).";

/**
 * A question answered by P (1, the blue plate) or R (2, the blue ring), its text saying so:
 * `mark_seen` and `mark_kept`. A scripted run passes it by `scripted` and writes no answer.
 */
async function markAnswer(name, title, text, scripted) {
  show(title, text, "low");
  const k = await key(["p", "r"], scripted);
  const value = k === "p" ? 1 : 2;
  answer(name, value);
  await flush();
  return value;
}

/**
 * Part 1, two marks (the plan of round 5d, section 5): `mid` still on its middle at 6.125 px to a unit,
 * `marks` with its hold, and after it, where it was not left out, `mark_seen`, whose mark is the pick's
 * in parts 2 and 3, with its `mark … by=answer` line. A scripted run passes the question by P. Where a
 * call to make a tap took too long in the leg, the panel that says the taps are off comes last, as in
 * round 5c (`slowNotice`); every later part is sat with no tap.
 */
async function marksD(entry) {
  part = "marks";
  await setPadPart(entry.part);
  const title = partTitleD(1, "two marks");
  const [count, nth] = countWords(countOf(entry));
  drawStill(scenes[entry.sheet], { cx: 0, cy: 0, p: entry.p });
  const ran = await padLeg(
    title,
    `<p>Press <kbd>T</kbd> to hold the pad. One word on the sheet is marked, ${count} times, one after another. Some
     words have the blue plate: the whole tile is blue, with its characters in white. Others have the blue ring, which
     runs just inside the tile's edge. Nothing is written beneath the sheet. Touch the trackpad: a thick blue line goes
     round the word under your finger, just outside its tile. Slide until the line is on the marked word, then press the
     trackpad down until it clicks. The click picks the word, and the next one is marked. Your finger may stay on the
     trackpad between words. The trackpad taps each time the line reaches a new word. The page gives the pad back by
     itself after the ${nth}.</p>`,
    () => countedD(entry),
  );
  if (ran) {
    const value = await markAnswer(
      "mark_seen",
      title,
      `<p>Which mark was easier to find? ${MARK_KEYS_D}</p>`,
      "p",
    );
    setMark(value === 1 ? "plate" : "ring", "answer");
    await flush();
  }
  await slowNotice(title);
  return true;
}

/**
 * The panel of each leg of part 2 (the plan of round 5d, section 5), word for word, with its counts:
 * `click-mid-1`'s says what the part asks and names the mark the owner chose; each later one says how
 * many more, and where.
 */
function clickPanel(entry) {
  const [count, nth] = countWords(countOf(entry));
  const many = capital(count);
  switch (entry.leg) {
    case "click-mid-1": {
      const mark =
        pickMark.which === "plate"
          ? "the blue plate, the mark you chose: its whole tile turns blue, with its characters in white"
          : "the blue ring, the mark you chose, just inside its tile's edge";
      return `<p>Press <kbd>T</kbd> to hold the pad. A word is named ${count} times, one after another: its tile gets a thick
       blue ring, and the word is written beneath the sheet. Slide until the blue line is on the ringed tile, and click.
       The first click after a word is named is your answer, so click only when the line is where you want it. Your
       finger may stay on the trackpad between words. The word you pick shows ${mark}. Two
       fingers and the keys do not move the sheet here. The page gives the pad back by itself after the ${nth}.</p>`;
    }
    case "click-full":
      return `<p>${many} more, on the sheet of 60,000 words. Press <kbd>T</kbd> to hold the pad.</p>`;
    case "click-12":
      return `<p>${many} ${countOf(entry) === 1 ? "word" : "words"} with the sheet nearer. Press <kbd>T</kbd> to hold the pad.</p>`;
    case "click-48":
      return `<p>${many} more, with the sheet nearer still. Press <kbd>T</kbd> to hold the pad.</p>`;
    default:
      return `<p>${many} more, in the same way. Press <kbd>T</kbd> to hold the pad.</p>`;
  }
}

/**
 * Part 2, named words picked by a click (the plan of round 5d, section 5), one leg an entry, each with
 * its own panel and hold: the leg's sheet still on its middle at its size behind the panel, and then the
 * leg. The page asks nothing in this part, but says, once, that the taps are off where a call to make
 * one took too long (`slowNotice`).
 */
async function clickLegD(entry) {
  part = "named clicks";
  await setPadPart(entry.part);
  const title = partTitleD(2, "named words, picked by a click");
  drawStill(scenes[entry.sheet], { cx: 0, cy: 0, p: entry.p });
  await padLeg(title, clickPanel(entry), () => countedD(entry));
  await slowNotice(title);
  return true;
}

/**
 * The point of the trackpad `mm` across the side `side` (from `sideWith`) at `camera`: inside the first
 * block where it is negative, beyond its side where it is positive, at the side's middle.
 */
function acrossSide(side, mm, camera) {
  const s = sheetToPad(side.x, side.y, camera, stage);
  return { x: s.x + (side.dx * mm) / plan.pad_width_mm, y: s.y + (side.dy * mm) / plan.pad_height_mm };
}

/**
 * The side that the block of `a` shares with the block of `b`, as seen from `a`: the middle of the
 * shared stretch (`x`, `y`, in units) and the way out of `a` across it (`dx`, `dy`), or null where they
 * share none. Blocks share a side where they meet end to end in one row, or stand in rows next to each
 * other with spans across that overlap.
 */
function sideWith(scene, a, b) {
  const ai = scene.ti[a];
  const aw = scene.tw[a];
  const aj = scene.tj[a];
  const bi = scene.ti[b];
  const bw = scene.tw[b];
  const bj = scene.tj[b];
  if (aj === bj && ai + aw === bi) return { x: ai + aw, y: 2 * aj + 1, dx: 1, dy: 0 };
  if (aj === bj && bi + bw === ai) return { x: ai, y: 2 * aj + 1, dx: -1, dy: 0 };
  const lo = Math.max(ai, bi);
  const hi = Math.min(ai + aw, bi + bw);
  if (lo < hi && bj === aj - 1) return { x: (lo + hi) / 2, y: 2 * aj, dx: 0, dy: -1 };
  if (lo < hi && bj === aj + 1) return { x: (lo + hi) / 2, y: 2 * aj + 2, dx: 0, dy: 1 };
  return null;
}

/**
 * The tile that shares a side with `t`, and the side, preferring one in its own row (a side across
 * which a finger moves along the row), or null where none does.
 */
function neighbourOf(scene, hit, t, not = -1) {
  const found = sharingSide(scene, hit, t)
    .filter((k) => k !== not)
    .map((k) => ({ tile: k, side: sideWith(scene, t, k) }))
    .filter((x) => x.side !== null);
  found.sort((u, v) => Math.abs(u.side.dy) - Math.abs(v.side.dy));
  return found[0] ?? null;
}

/**
 * What a scripted run plays in a counted leg of round 5d (the plan of round 5d, section 9), as the
 * touches and clicks of a `Player`, each target's from the leg's time of its showing. A "slide and
 * click": a touch down three tiles to the left of the target (to its right where the left lies off the
 * stage, and nearer where both do), three moves 100 ms apart to its centre, a rest of 400 ms, a click
 * down with its pressure, its up 110 ms later and the touch's up 35 ms after that; every target but:
 *
 * - `click-mid-1`'s second, where the take-back from the press parts from the rule in force: a touch
 *   resting 400 ms 0.5 mm inside the side the target shares with a neighbour, three moves over 150 ms to
 *   0.05 mm past it, and the click 100 ms later. A second target with no neighbour is replaced, before
 *   the leg, by the first tile that may be named, has one, and stands `apart` from the first.
 * - `click-mid-2`'s first, a slide and click with a second touch put down two tiles away at the 300th ms
 *   of the rest, the click 100 ms after it and both touches lifted 35 ms after its up; and its second, a
 *   touch of 48 ms on the centre 600 ms after the showing, then a click with no pressure 8 ms after the
 *   touch's up, its up 14 ms later: a tap-to-click.
 * - `click-tempt`'s `touching` target: a touch down 0.5 mm inside the side that its `from` shares with
 *   it, a rest of 400 ms, three moves over 200 ms to 0.05 mm inside the target, and the click 50 ms later.
 *
 * Gives `steps(n, at, target)`, which adds them to `player`.
 */
function playedD(name, scene, hit, camera, targets, excluded, distance, player) {
  const pad = (x, y) => sheetToPad(x, y, camera, stage);
  const touch = (at, id, phase, point) => ({ at, id, phase, x: point.x, y: point.y });
  const centre = (t) => ({ x: scene.ti[t] + scene.tw[t] / 2, y: 2 * scene.tj[t] + 1 });
  const clickAt = (at, pressure = true, up = PLAYED_CLICK_MS) => [
    { at, click: "down", pressure },
    { at: at + up, click: "up" },
  ];
  /** Where on the stage a touch may go down, in units either side of the camera's centre. */
  const room = stage.width / 2 / camera.p - 1;
  const slideFrom = (t) => {
    const c = centre(t);
    const reach = 3 * scene.tw[t];
    const left = c.x - camera.cx + room;
    const right = camera.cx + room - c.x;
    if (left >= reach) return { x: c.x - reach, y: c.y };
    if (right >= reach) return { x: c.x + reach, y: c.y };
    return left >= right ? { x: c.x - left, y: c.y } : { x: c.x + right, y: c.y };
  };
  const slide = (t, at, second = false) => {
    const c = centre(t);
    const from = slideFrom(t);
    const touches = [touch(at + 400, 1, "began", pad(from.x, from.y))];
    for (let s = 1; s <= 3; s++) touches.push(touch(at + 400 + 100 * s, 1, "moved", pad(from.x + ((c.x - from.x) * s) / 3, c.y)));
    if (!second) {
      const click = at + 700 + 400;
      touches.push(touch(click + PLAYED_CLICK_MS + PLAYED_LIFT_AFTER_MS, 1, "ended", pad(c.x, c.y)));
      return { touches, clicks: clickAt(click) };
    }
    // A second touch two tiles away at the 300th ms of the rest; the click 100 ms after it.
    const other = { x: c.x + (from.x < c.x ? 2 : -2) * scene.tw[t], y: c.y };
    const click = at + 700 + 300 + 100;
    const up = click + PLAYED_CLICK_MS + PLAYED_LIFT_AFTER_MS;
    touches.push(touch(at + 1000, 2, "began", pad(other.x, other.y)));
    touches.push(touch(up, 1, "ended", pad(c.x, c.y)), touch(up, 2, "ended", pad(other.x, other.y)));
    return { touches, clicks: clickAt(click) };
  };
  /** A touch resting by `side`, moved across it to `depth` mm past it over `moveMs`, and clicked `clickAfter` ms later. */
  const across = (side, at, depth, moveMs, clickAfter) => {
    const touches = [touch(at + 400, 1, "began", acrossSide(side, -BY_SIDE_MM, camera))];
    for (let s = 1; s <= 3; s++) {
      touches.push(touch(at + 800 + (moveMs * s) / 3, 1, "moved", acrossSide(side, -BY_SIDE_MM + ((BY_SIDE_MM + depth) * s) / 3, camera)));
    }
    const click = at + 800 + moveMs + clickAfter;
    touches.push(touch(click + PLAYED_CLICK_MS + PLAYED_LIFT_AFTER_MS, 1, "ended", acrossSide(side, depth, camera)));
    return { touches, clicks: clickAt(click) };
  };
  if (name === "click-mid-1" && targets.length >= 2 && neighbourOf(scene, hit, targets[1].tile) === null) {
    const instead = onStage(scene, stage, camera, excluded).find(
      (t) => neighbourOf(scene, hit, t) !== null && apart(scene, t, targets[0].tile, distance),
    );
    if (instead !== undefined) {
      excluded.delete(targets[1].tile);
      excluded.add(instead);
      targets[1].tile = instead;
    }
  }
  return (n, at, target) => {
    const t = target.tile;
    let path;
    if (name === "click-mid-1" && n === 2 && neighbourOf(scene, hit, t) !== null) {
      path = across(neighbourOf(scene, hit, t).side, at, 0.05, 150, 100);
    } else if (name === "click-mid-2" && n === 1) {
      path = slide(t, at, true);
    } else if (name === "click-mid-2" && n === 2) {
      const c = pad(centre(t).x, centre(t).y);
      path = { touches: [touch(at + 600, 1, "began", c), touch(at + 648, 1, "ended", c)], clicks: clickAt(at + 656, false, 14) };
    } else if (target.tempt === "touching" && sideWith(scene, target.from, t) !== null) {
      // From the line's tile into the target: 0.05 mm inside the target is 0.05 mm past the side.
      path = across(sideWith(scene, target.from, t), at, 0.05, 200, 50);
    } else {
      path = slide(t, at);
    }
    player.add(path.touches);
    player.clicks(path.clicks);
  };
}

/**
 * A counted leg of round 5d (the plan of round 5d, sections 5 and 6): `marks` or one of the six
 * `click-*` legs, its sheet still on its middle at its size, its targets named one at a time, and the
 * first click 300 ms or more after a target was shown (`shown_at`, the application's clock once the
 * frame that draws it was presented) its choice. In `marks` each target carries its own mark, P or R,
 * which the scene draws in place of the pick, and nothing is written in the band; in the others each is
 * ringed heavy and named in the band, and the pick is drawn with the mark in force. An early click picks
 * as any click does, is no choice, and has the band say so until the next click. A choice's target is
 * taken away at once, and 500 ms after its click the pick is cleared by the page's script and the next
 * target shown; its `choice` line is written then, or at the leg's end after the last. The line is not
 * cleared between targets. The targets are drawn with the leg's seed and the attempt's number, none
 * named before on the sheet, each `apart` from the one before at the leg's size (`apartAt`); those of
 * `click-tempt` place by place as each is shown, in an order drawn first (`temptPlace`, `temptOrder`).
 * Each pen message is kept from a target's showing, for the choice's `first_at`, `first`, `slid` and
 * `off`. A scripted run plays its paths (`playedD`) and, in `marks`, reads its two marks back.
 */
async function countedD(entry) {
  const name = entry.leg;
  const scene = scenes[entry.sheet];
  const hit = indexes[entry.sheet].hit;
  const tiles = scene.reply.tiles;
  const p = entry.p;
  const camera = { cx: 0, cy: 0, p };
  const count = countOf(entry);
  const distance = apartAt(p);
  const excluded = namedOn(scene);
  attemptD += 1;
  const attempt = attemptD;
  const marking = name === "marks";
  const tempting = name === "click-tempt";
  /** The targets in the order they are named, each `{ tile, mark, tempt, from }`: `click-tempt`'s as each is shown. */
  const targets = [];
  let kinds = null;
  let stream = null;
  if (marking) {
    const fit = (t) => scene.plateWords[t] === "filled" && scene.values[t] !== null;
    const chosen = chooseTargets(scene, stage, camera, count, attempt, excluded, MARK_SEED, { fit, apart: distance });
    // A scripted run calls no `markTargets`: its first tile takes P and its second R.
    const marked = plan.scripted ? chosen.map((tile, k) => ({ tile, mark: k % 2 === 0 ? "plate" : "ring" })) : markTargets(scene, chosen, attempt, distance);
    for (const x of marked) targets.push({ tile: x.tile, mark: x.mark, tempt: "none", from: -1 });
  } else if (tempting) {
    stream = temptStream(attempt);
    // A scripted run draws no order: its two places are an edge and then a touching one.
    kinds = plan.scripted ? ["edge", "touching"].slice(0, count) : temptOrder(stream, count);
  } else {
    for (const tile of chooseTargets(scene, stage, camera, count, attempt, excluded, CLICK_SEED, { apart: distance })) {
      targets.push({ tile, mark: "none", tempt: "none", from: -1 });
    }
  }
  for (const t of targets) excluded.add(t.tile);
  const total = tempting ? kinds.length : targets.length;
  const player = plan.scripted ? new Player(name) : null;
  const played = player ? playedD(name, scene, hit, camera, targets, excluded, distance, player) : null;
  const mmAcross = plan.pad_width_mm / stage.width;
  const mmDown = plan.pad_height_mm / stage.height;
  const node = (t) => nodeOf(scene, t);
  let n = 0;
  /** `next` (no target in hand, until `restUntil`), `showing`, `asking` (the clock asked) or `waiting`. */
  let phase = "next";
  let shownFrame = -1;
  let shownAt = null;
  let restUntil = 0;
  let finished = false;
  /** The pen's messages since the target in hand was drawn, each `{ at, x, y, line }`; the last point touched before it. */
  let pens = [];
  let lastPoint = null;
  let pointAtShowing = null;
  let lineAtShowing = -1;
  /** The choice made and not yet written: its line's fields to `tempt`, its click's `down_at`, and the first lift after it. */
  let pending = null;
  let tooSoon = false;
  let tooSoonShown = false;

  const writeChoice = () => {
    if (pending === null) return;
    const lift = pending.lift;
    line("choice", {
      ...pending.fields,
      lift_left: lift ? node(lift.left) : "none",
      lift_acted: lift ? (lift.acted ? 1 : 0) : "none",
      lift_ms: lift ? lift.upAt - pending.downAt : "none",
    });
    pending = null;
  };

  const hideTarget = () => {
    if (marking) scene.marked = -1;
    else showNamed(scene, -1, family);
  };

  /** The next target drawn, the pick of the one before cleared first; or the leg's end after the last. */
  const showNext = (k, at) => {
    writeChoice();
    if (n === total) {
      finished = true;
      return;
    }
    clearPick(scene, at);
    if (tempting) {
      const lineTile = scene.selected >= 0 ? scene.selected : clicks.lastLift !== null ? clicks.lastLift.left : -1;
      const before = targets.length > 0 ? targets[targets.length - 1].tile : -1;
      const placed = temptPlace(scene, stage, camera, kinds[n], stream(), { hit, excluded, before, line: lineTile, distance });
      if (placed === null) {
        finished = true;
        return;
      }
      targets.push({ tile: placed.tile, mark: "none", tempt: placed.tempt, from: placed.from });
      excluded.add(placed.tile);
    }
    n += 1;
    const target = targets[n - 1];
    if (marking) {
      scene.marked = target.tile;
      scene.markedWith = target.mark;
    } else {
      showNamed(scene, target.tile, family, "heavy");
    }
    phase = "showing";
    shownFrame = k;
    pens = [];
    pointAtShowing = lastPoint;
    lineAtShowing = scene.selected;
  };

  const shown = (asked, at) => {
    if (asked !== n || phase !== "asking") return;
    shownAt = at;
    const target = targets[n - 1];
    const t = target.tile;
    const w = scene.tw[t];
    line("target", {
      n,
      leg: name,
      tile: node(t),
      chars: tiles[t].slots.filter((slot) => slot !== null).length,
      w,
      h: 2,
      mm_w: w * p * mmAcross,
      mm_h: 2 * p * mmDown,
      shown_at: shownAt,
      p,
      ring: marking ? "none" : "heavy",
      mark: target.mark,
      tempt: target.tempt,
      from: node(target.from),
      plate: scene.plateWords[t],
      value: orNone(scene.values[t]),
    });
    phase = "waiting";
    if (played) played(n, sinceLegBegan(), target);
  };

  const ahead = (k, at) => {
    if (k === 0) {
      tapsLineD();
      if (!marking) setMark(pickMark.which, "start", 0, name);
    }
    if (phase === "next" && at >= restUntil) {
      showNext(k, at);
    } else if (phase === "showing" && k > shownFrame) {
      // This frame's callback comes after the frame that drew the target was presented.
      phase = "asking";
      const asked = n;
      coreNow().then((t) => shown(asked, t));
    }
    if (player) player.frame(at);
  };

  /** The `shown_at` of the target in hand for a click: `Infinity` while its clock is not yet known, so that a click then is early. */
  const shownOf = () => (phase === "waiting" ? shownAt : phase === "showing" || phase === "asking" ? Infinity : null);

  const onClickD = (down) => {
    // No target in hand: the click picks as any does, is no choice, and leaves the band as it was.
    if (phase === "next") return;
    tooSoon = down.early === 1;
    if (tooSoon || phase !== "waiting") return;
    const target = targets[n - 1];
    const t = target.tile;
    const T = down.downAt;
    const within = pens.filter((m) => m.at > shownAt && m.at <= T);
    const before = pens.filter((m) => m.at <= shownAt);
    const first = within.length > 0 ? within[0] : null;
    const lineAtShown = before.length > 0 ? before[before.length - 1].line : lineAtShowing;
    const point = first ?? (before.length > 0 ? before[before.length - 1] : pointAtShowing);
    let off = null;
    if (point !== null) {
      const spot = padToSheet(point.x, point.y, camera, stage);
      off = offBlock(spot.x, spot.y, scene.ti[t], scene.tj[t], scene.tw[t]);
    }
    pending = {
      fields: {
        n,
        leg: name,
        target: node(t),
        selected: node(down.picked),
        right: down.picked === t ? 1 : 0,
        how: "click",
        shown_at: shownAt,
        first_at: first ? first.at : "none",
        end_at: T,
        time_ms: T - shownAt,
        slid: within.some((m) => m.line !== lineAtShown) ? 1 : 0,
        first: first ? node(first.line) : "none",
        off_units: off === null ? "none" : off,
        off_mm: off === null ? "none" : off * p * mmAcross,
        p,
        ring: marking ? "none" : "heavy",
        taps: TAPS_D.form,
        click_n: down.n,
        at_press: node(down.atPress),
        back_differs: down.back300 >= 0 && down.back300 !== down.atPress ? 1 : 0,
        mark: target.mark,
        tempt: target.tempt,
      },
      downAt: T,
      lift: null,
    };
    hideTarget();
    phase = "next";
    restUntil = down.at + AFTER_CHOICE_MS;
  };

  const onLiftD = (lift) => {
    if (pending !== null && pending.lift === null) pending.lift = lift;
  };

  const hook = (event) => {
    if (phase !== "next") pens.push({ at: event.at, x: event.x, y: event.y, line: scene.selected });
    if (event.kind === "down" || event.kind === "move") lastPoint = { x: event.x, y: event.y };
  };

  /**
   * A scripted run reads its two marks back in `marks`, by nine lines (harness/F.6/SESSION.md,
   * `marker-check`), each in the frame that first draws its case. Of P, on the first target, before any
   * touch: a pixel 0.15 units above the plate's lower edge, the lightest pixel where its characters are, and
   * the plate as a whole (`readRest`); and the first of them again once the line is on it. Of R, on the
   * second, before the touch that finds it: a pixel in the middle of the ring's width at the plate's upper
   * edge, and the pixel within the ring nearest to the plate's own colour; and, once the line is on it, the
   * first of them again and the line's own pixel, 0.07 p + 1.5 px above that edge. One line of R before the
   * touch, `pick-ring-width`, holds its width with two pixels of the frame: the one 0.5 px inside its inner
   * edge is to be Azurite, and the one 0.5 px past it is not.
   */
  const read = new Set();
  const once = (what, reading) => {
    if (read.has(what)) return;
    read.add(what);
    reading(what);
  };
  const pixelAt = (x, y) => Array.from(readPixel(app.renderer, x, y).subarray(0, 3));
  // The device pixel that holds a point, which `readPixel` takes only where the point lies in its upper half: at
  // 1 device px inside an edge the difference is a pixel that the ring covers in part.
  const pixelHolding = (x, y) => {
    const ratio = window.devicePixelRatio;
    return Array.from(readDevice(Math.floor(x * ratio), Math.floor(y * ratio), 1).subarray(0, 3));
  };
  const after = (k) => {
    if (!plan.scripted || !marking || n === 0) return;
    const target = targets[n - 1];
    const t = target.tile;
    if (scene.marked !== t) return;
    const on = scene.selected === t;
    const first = phase === "showing" && k === shownFrame && !on;
    if (!first && !on) return;
    const plate = plateOnStage(scene, t, camera);
    const middle = (plate.left + plate.right) / 2;
    const isAzurite = (y) => (what) => markerCheck(what, node(t), pixelAt(middle, y), AZURITE);
    if (target.mark === "plate") {
      const low = plate.bottom - 0.15 * p;
      if (on) once("pick-plate-line", isAzurite(low));
      if (!first) return;
      once("pick-plate", isAzurite(low));
      const box = readBox(plate);
      const y = (plate.top + plate.bottom) / 2;
      const centres = tiles[t].slots.flatMap((slot, s) => (slot === null ? [] : [[plate.left + (0.7 + s) * p, y]]));
      once("pick-plate-char", (what) => markerCheck(what, node(t), pickColour(box, inSquares(centres, 0.8 * p), lightness), channels(BLANK)));
      once("pick-plate-rest", (what) => readRest(what, node(t), plate, box));
    } else {
      const width = pickRingPx(p);
      if (first) {
        once("pick-ring", isAzurite(plate.top + width / 2));
        once("pick-ring-width", (what) => {
          const past = pixelHolding(middle, plate.top + width + 0.5);
          markerCheck(what, node(t), pixelHolding(middle, plate.top + width - 0.5), AZURITE, {
            past: colourOf(past),
            past_diff: apartOf(past, AZURITE),
          });
        });
        const own = channels(scene.plates[t].colour);
        const inside = insidePlate(plate, width + 0.5);
        once("pick-ring-inside", (what) => markerCheck(what, node(t), pickColour(readBox(plate), inside, nearTo(own)), own));
      }
      if (on) {
        once("pick-ring-line", isAzurite(plate.top + width / 2));
        once("pick-line-outer", isAzurite(plate.top - (0.07 * p + 1.5)));
      }
    }
  };

  showNamed(scene, -1, family);
  scene.marked = -1;
  scene.pickShown = !marking;
  try {
    await leg(name, scene, {
      secs: 0,
      hand: true,
      pFrom: p,
      pTo: p,
      roundB: true,
      touch: { select: true, hook, taps: true },
      roundD: { entry, shown: shownOf, onClick: onClickD, onLift: onLiftD },
      before: ahead,
      after,
      extra: tapsFieldsD(),
      path: () => (finished ? null : camera),
      // The band keeps the named word; it gains, and then loses, the words of an early click.
      band: () => {
        if (tooSoon !== tooSoonShown) {
          tooSoonShown = tooSoon;
          sayTooSoon(tooSoon, TOO_SOON_D);
        }
        return null;
      },
    });
  } finally {
    scene.marked = -1;
    scene.pickShown = true;
    showNamed(scene, -1, family);
  }
  // A leg cut short after a choice: its line, which no later showing wrote.
  writeChoice();
  await flush();
}

/**
 * The tiles of `free`'s played path (the plan of round 5d, section 9), on `scene` at `camera`: A and B,
 * word tiles wholly on the stage in one row with paper between them, A's plate filled with a scale value
 * and B's not, the pair nearest the stage's centre; the middle of the paper between them; and N, a tile
 * that shares a side with A, other than B, in A's row where one does, with that side. Null where none is
 * found.
 */
function freeTiles(scene, camera) {
  const hit = indexes[scene.name].hit;
  const words = onStage(scene, stage, camera, new Set());
  const isWord = new Set(words);
  const found = [];
  for (const a of words) {
    if (scene.plateWords[a] !== "filled" || scene.values[a] === null) continue;
    const y = 2 * scene.tj[a] + 1;
    for (const dir of [1, -1]) {
      const edge = dir > 0 ? scene.ti[a] + scene.tw[a] : scene.ti[a];
      let gap = 0;
      while (gap < 6 && hit.at(edge + dir * (gap + 0.5), y) < 0) gap += 1;
      const b = hit.at(edge + dir * (gap + 0.5), y);
      if (gap < 1 || b < 0 || !isWord.has(b) || scene.plateWords[b] === "filled") continue;
      const neighbour = neighbourOf(scene, hit, a, b);
      if (neighbour === null) continue;
      const far = Math.hypot(scene.ti[a] + scene.tw[a] / 2 - camera.cx, y - camera.cy);
      found.push({ a, b, n: neighbour.tile, side: neighbour.side, paper: { x: edge + (dir * gap) / 2, y }, far });
    }
  }
  found.sort((u, v) => u.far - v.far);
  return found[0] ?? null;
}

/**
 * What a scripted run plays in `free` (the plan of round 5d, section 9), each step at its time from the
 * leg's first frame, each point reckoned at the camera of its time: the touches and clicks through a
 * `Player`, and the keys `=`, W and M by `play`, each with its `played` line. The change of sheet at
 * 10 s is the leg's own. Gives the function the leg calls before each frame, or null where the tiles of
 * the path are not found.
 */
function freeScriptD(mid, full, cameras) {
  const found = freeTiles(mid, cameras.mid);
  const row = rowOfTiles(full, cameras.full, 3);
  if (found === null || row.length < 3) {
    tell(`free: no tiles A and B with paper between them on mid (${found === null}), or no row of three on full (${row.length})`);
    return null;
  }
  const player = new Player("free");
  const { a, b, side } = found;
  /** A point of the sheet on the trackpad at the camera of now. */
  const at = (x, y) => sheetToPad(x, y, hands.camera, stage);
  const centre = (scene, t) => at(scene.ti[t] + scene.tw[t] / 2, 2 * scene.tj[t] + 1);
  const touch = (ms, phase, point) => () => player.add([{ at: ms, id: 1, phase, x: point().x, y: point().y }]);
  const click = (ms, edge, pressure = true) => () => player.clicks([{ at: ms, click: edge, pressure }]);
  const press = (k) => () => {
    play(k);
    line("played", { what: "key", leg: "free", n: 1 });
  };
  const onMid = (t) => () => centre(mid, t);
  const paper = () => at(found.paper.x, found.paper.y);
  const bySide = (mm) => () => acrossSide(side, mm, hands.camera);
  /** B to A over 300 ms, in three moves, each point between their centres. */
  const towardA = (s) => () => {
    const from = centre(mid, b);
    const to = centre(mid, a);
    return { x: from.x + ((to.x - from.x) * s) / 3, y: from.y + ((to.y - from.y) * s) / 3 };
  };
  const steps = [
    [500, touch(500, "began", onMid(a))],
    [800, touch(800, "moved", paper)],
    [1100, touch(1100, "moved", onMid(a))],
    [1400, touch(1400, "moved", paper)],
    [1700, touch(1700, "moved", onMid(b))],
    [2100, click(2100, "down")],
    [2210, click(2210, "up")],
    [2500, click(2500, "down")],
    [2600, touch(2600, "moved", towardA(1))],
    [2700, touch(2700, "moved", towardA(2))],
    [2800, touch(2800, "moved", towardA(3))],
    [2900, click(2900, "up")],
    [2950, touch(2950, "ended", onMid(a))],
    [3300, touch(3300, "began", paper)],
    [3700, click(3700, "down")],
    [3810, click(3810, "up")],
    [3900, touch(3900, "ended", paper)],
    // Step 10: by A's side shared with N, across it by 0.05 mm, and lifted: the take-back acts.
    [4200, touch(4200, "began", bySide(-BY_SIDE_MM))],
    [4650, touch(4650, "moved", bySide(-BY_SIDE_MM + 0.55 / 3))],
    [4700, touch(4700, "moved", bySide(-BY_SIDE_MM + (2 * 0.55) / 3))],
    [4750, touch(4750, "moved", bySide(0.05))],
    [4850, touch(4850, "ended", bySide(0.05))],
    // Step 11: the same to a depth of 0.5 mm: it does not act.
    [5200, touch(5200, "began", bySide(-BY_SIDE_MM))],
    [5650, touch(5650, "moved", bySide(-BY_SIDE_MM + 1 / 3))],
    [5700, touch(5700, "moved", bySide(-BY_SIDE_MM + 2 / 3))],
    [5750, touch(5750, "moved", bySide(0.5))],
    [5850, touch(5850, "ended", bySide(0.5))],
    [6200, touch(6200, "began", onMid(a))],
    [6550, press("=")],
    [6700, touch(6700, "ended", onMid(a))],
    [7000, touch(7000, "began", onMid(a))],
    [7500, click(7500, "down")],
    [7610, click(7610, "up")],
    [7700, press("w")],
    [7900, touch(7900, "ended", onMid(a))],
    [8100, press("m")],
    // Step 15: a touch kept down across the change of sheet at 10 s, with three presses: the first, on B,
    // held across the change (its down before it, its up after it and before the next down, so that the
    // up writes no line: the lead's decision R1 of round 5d's repair); the second while the touch has not
    // moved since the change; the third, with no pressure, once it has moved onto `full`.
    [9600, touch(9600, "began", onMid(b))],
    [9800, click(9800, "down")],
    [10100, click(10100, "up")],
    [10150, click(10150, "down")],
    [10260, click(10260, "up")],
    [10300, touch(10300, "moved", () => centre(full, row[0]))],
    [10700, click(10700, "down", false)],
    [10810, click(10810, "up")],
    [10900, touch(10900, "moved", () => centre(full, row[1]))],
    [11100, touch(11100, "moved", () => centre(full, row[2]))],
    [11500, touch(11500, "ended", () => centre(full, row[2]))],
  ];
  let next = 0;
  return (k, now) => {
    while (next < steps.length && steps[next][0] <= now) {
      steps[next][1]();
      next += 1;
    }
    player.frame(now);
  };
}

/**
 * Part 3, the map in use (the plan of round 5d, section 5): `mid` on its middle at 6.125 px to a unit
 * behind the panel, and `free` with its hold. Gives true; `freeRan` says whether the leg came to its end.
 */
async function freeD(entry) {
  part = "free";
  await setPadPart(entry.part);
  drawStill(scenes.mid, { cx: 0, cy: 0, p: MIDDLE_OF_READ });
  freeRan = await padLeg(
    partTitleD(3, "use the map"),
    `<p>Press <kbd>T</kbd> to hold the pad. For two and a half minutes, use the sheet as you like: one finger moves the
     blue line, a click picks a word, and two fingers slide and pinch. The trackpad taps each time the line reaches a
     new word. After a minute and a quarter the page changes by itself from the sheet of 13,000 words to that of
     60,000; if your finger is on the trackpad then, the blue line leaves the word, and comes back on the new sheet as
     your finger moves. Press <kbd>W</kbd> each time a click or a lift lands on a word you did not mean. Press
     <kbd>M</kbd> to change the mark of the picked word between the blue plate, the whole tile blue with its characters
     in white, and the blue ring just inside the tile's edge. <kbd>=</kbd> and <kbd>-</kbd> bring the sheet nearer and
     further. The page gives the pad back by itself at the end.</p>`,
    () => freeLegD(entry),
  );
  return true;
}

/**
 * `free` (the plan of round 5d, sections 5 and 6): an owner's leg with the pad held, of two fixed
 * halves, `mid` and then `full`, each opening on its middle at 6.125 px to a unit with its own camera,
 * moved by two fingers within 6.125 to 48 and held on the disc of the sheet's reach, `=` and `-` as in
 * `owner-taps`; one finger moves the line, a click picks, every passing goes through the rule of the
 * taps of `TAPS_D`, and families light after 150 ms. At the first half's end the page changes the sheet:
 * the line and the pick of `mid` cleared, the touch in hand kept with its record emptied, the down in
 * hand and the last lift forgotten (`clearForSheetD`), and `full` shown, with its `show` line. W writes
 * a `wrong` line naming the last click down or lift of the leg, and M changes the mark of the pick, with
 * its `mark` line; their listener is added as the leg begins and removed as it ends, and takes no repeat
 * and no key held with Command, Control or Option. The band's second line gives the sheet, the mark and
 * the two keys.
 */
async function freeLegD(entry) {
  const mid = scenes.mid;
  const full = scenes.full;
  const cameras = { mid: { cx: 0, cy: 0, p: MIDDLE_OF_READ }, full: { cx: 0, cy: 0, p: MIDDLE_OF_READ } };
  const half = plan.scripted ? SCRIPTED_FREE_HALF_MS : FREE_HALF_MS;
  let shown = mid;
  let changed = false;
  // `full` is not the leg's scene until the change: its line and its pick, which `click-full` left, are put on
  // nothing here, with no line, as `owner-taps` put both sheets' selections, so that the second half opens with
  // neither and its first click picks from nothing.
  full.selected = -1;
  full.picked = -1;
  for (const scene of [mid, full]) scene.lights.reset(-1);
  setHands(mid, cameras.mid, MIDDLE_OF_READ, P_NEAR, true);
  hands.keys = true;
  /** The last click down or lift of the leg, `{ what, n, at }`, which W names; null before either. */
  let last = null;
  const showLine = (at) => line("show", { sheet: shown.name, at, p: hands.camera.p });
  const change = (at) => {
    clearForSheetD(shown, at);
    shown = full;
    touchLeg.scene = full;
    setHands(full, cameras.full, MIDDLE_OF_READ, P_NEAR, true);
    full.lights.reset(full.selected);
    showLine(at);
  };
  const onKey = (event) => {
    if (event.metaKey || event.ctrlKey || event.altKey || event.repeat) return;
    const k = keyOf(event.code);
    if (k !== "w" && k !== "m") return;
    event.preventDefault();
    const at = sinceLegBegan();
    if (k === "w") {
      line("wrong", {
        at,
        leg: "free",
        after: last === null ? "none" : last.what,
        n: last === null ? "none" : last.n,
        ago_ms: last === null ? "none" : at - last.at,
      });
    } else {
      setMark(pickMark.which === "plate" ? "ring" : "plate", "key", at, "free");
    }
  };
  const script = plan.scripted ? freeScriptD(mid, full, cameras) : null;
  try {
    await leg("free", () => shown, {
      secs: plan.scripted ? SCRIPTED_FREE_S : FREE_S,
      hand: true,
      pFrom: MIDDLE_OF_READ,
      pTo: P_NEAR,
      roundB: true,
      moves: true,
      families: true,
      touch: { select: true, hook: null, taps: true },
      roundD: {
        entry,
        shown: null,
        onClick: (down) => {
          last = { what: "click", n: down.n, at: down.at };
        },
        onLift: (lift) => {
          last = { what: "lift", n: lift.n, at: lift.at };
        },
      },
      before: (k, at) => {
        if (k === 0) {
          tapsLineD();
          setMark(pickMark.which, "start", 0, "free");
          showLine(0);
          window.addEventListener("keydown", onKey);
        }
        if (!changed && at >= half) {
          changed = true;
          change(at);
        }
        if (script) script(k, at);
      },
      path: () => ({ ...hands.camera }),
      band: () =>
        `${shown === full ? "60,000" : "13,000"} words. Mark: ${pickMark.which === "plate" ? "blue plate" : "blue ring"}. W: a click or lift that went wrong. M: change the mark.`,
      extra: tapsFieldsD(),
    });
  } finally {
    window.removeEventListener("keydown", onKey);
    hands.keys = false;
    hands.disc = null;
  }
  for (const scene of [mid, full]) scene.lights.reset(-1);
}

/**
 * Part 4, the questions (the plan of round 5d, section 5): where `free` came to its end, `tap_late`,
 * `tap_too_many`, `line_jumped` and `click_wrong`, each by Y or N; then, where a call to make a tap took
 * too long in `free`, the panel that says the taps are off (`slowNotice`), after free's questions as in
 * round 5c; then always `mark_kept`, by P or R. A scripted run passes the first four by N and the last by
 * R.
 */
async function questionsD(entry) {
  part = "questions";
  await setPadPart(entry.part);
  const title = partTitleD(4, "questions");
  if (freeRan) {
    await question("tap_late", title, "<p>Did a tap ever come late, after the blue line had already moved on?</p>");
    await question("tap_too_many", title, "<p>Were there ever too many taps?</p>");
    await question("line_jumped", title, "<p>Did the blue line ever jump, as you lifted your finger or clicked, in a way that seemed wrong?</p>");
    await question("click_wrong", title, "<p>Did a click ever pick a word you did not mean?</p>");
  }
  await slowNotice(title);
  await markAnswer(
    "mark_kept",
    title,
    `<p>Which mark should the map keep for a picked word? ${MARK_KEYS_D}</p>`,
    "r",
  );
  return true;
}

// ---------------------------------------------------------------- round 6

/*
 * Round 6 (the plan of round 6): free use of the map after the test, opened by the owner, to try by hand what
 * file 08 gained from the sitting of round 5d. Nothing is measured and nothing is asked at the end. Its session
 * (`sessionSix`) is the round's panel, the start as round 5d has it, the way out and the trial as round 5d has
 * them (`wayOutC`, whole), the stretches as often as the owner likes (`stretchesSix`), and the end (`done`).
 * `--sitting 6` is the owner's, with the pad; `--scripted-6` is an agent's, without it, which passes every panel
 * by itself and makes two stretches, one on each sheet (the plan's section 5, `scriptedSix`).
 *
 * Every rule of the round is taken in its own leg alone, `six`, whose entry carries the switch (`six: true`,
 * read by `sixOn`). The shared functions read the switch, each at one branch, and with it off do what they did.
 */

/** The entry of round 6's leg, as `dLeg.entry` holds it: it carries the switch (`sixOn`), and no other entry does. */
const SIX_ENTRY = { part: 1, leg: "six", six: true };

/**
 * Whether `d`, the leg of round 5d's kind that runs (`dLeg`, or null), is round 6's leg: the switch that every
 * new behaviour of round 6 is taken behind (the plan of round 6, section 2.1).
 */
function sixOn(d) {
  return d !== null && d.entry !== null && d.entry.six === true;
}

/** The sheets of a stretch of round 6, in the order `S` takes them (2.9), with the words the band names each by. */
const SHEETS_SIX = [
  { name: "mid", words: "13,000" },
  { name: "full", words: "60,000" },
];

/**
 * The length of each stretch of round 6's scripted pass, in s, which is its ceiling (the plan of round 6, section 5,
 * `scriptedSix`): the first, on the sheet of 13,000 words, plays about 20 s and ends by the let-go of its last step;
 * the second, on the sheet of 60,000, plays about 15 s and runs to its ceiling (20.3 s and 14.3 s in the first pass
 * made, on 26 December 2026). Each ceiling stands well after its steps, since a machine in use plays them late.
 */
const SCRIPTED_STRETCH_S = [60, 40];

/**
 * Round 6's session (the plan of round 6, section 1): the round's panel and Return, full screen in the owner's
 * sitting (a scripted run never goes to full screen), the start as round 5d has it (`startParts`, then the sheets
 * `mid` and `full` made ready by `startD`), the way out and the trial whole (`wayOutC`), the stretches
 * (`stretchesSix`), and the end (`done`). Round 6 measures nothing, so no panel asks for mains power, which
 * round 5d's did for its frames (the builder's choice: the plan's section 1 lists no such panel). Where
 * `wayOutC` gives `false` it has ended the session itself, and nothing follows it.
 */
async function sessionSix(face) {
  show(
    "Round 6",
    `<p>This session is free use of the map, after the test. Nothing is measured, and nothing is asked at the end:
     use the map for about as long as you like, in stretches of up to five minutes, and end the session when you
     have seen enough. It lets you try what the text of the map gained from the last sitting: the picked word keeps
     its threads, a light tap picks nothing, a change of distance goes by the picked word and comes to it when it is
     off the stage, and a picked word can be let go.</p>
     <p>At times the pointer will be frozen and hidden. The way out is on the sheet, and the band beneath the map
     shows its first three steps whenever the pad is held.</p>
     <p>Press <kbd>Return</kbd> to go to full screen.</p>`,
  );
  await key(["Enter"], "Enter");
  if (!plan.scripted) {
    await invoke("set_full", { on: true });
    await settle();
  }
  await startParts(face);
  part = "start";
  show("Starting", "<p>Nothing to do: wait while the page prepares the sheets, about half a minute.</p>");
  await painted();
  await startD();
  if (!(await wayOutC())) return;
  await stretchesSix();
  await setPadPart(2);
  await done();
}

/**
 * The stretches of round 6 (the plan of round 6, section 3, "The loop of stretches"), its own loop, since
 * `padLeg` offers N only after a cut and returns after one run. It keeps `padLeg`'s steps exactly, which are what
 * makes a let-go end the leg. For each stretch: the sheet that is next drawn still behind the panel and named in
 * the band; a listener for S alone, which changes the sheet that is next, draws it and names it (2.9), from before
 * the panel until it is left; the panel that asks for T (`askHold`, with N offered from the first), where anything
 * but `held` ends the session; `hold.cut` cleared and `hold.leg` set, the stretch run (in a scripted run as `tried`
 * runs it, and otherwise only where the pad is held, else the cause of its last let-go is the cut), `hold.leg`
 * cleared, the cause read from `hold.cut` and cleared, and the pad let go by the page; then the `stretch` line, with
 * the cause of the let-go that ended it or `ceiling`, and its length in s. A scripted pass makes two stretches,
 * playing S while the second one's panel waits, and ends.
 */
async function stretchesSix() {
  part = "stretches";
  await setPadPart(SIX_ENTRY.part);
  /** The sheet that is next, among `SHEETS_SIX`, which `S` changes on the panel. */
  let next = 0;
  for (let n = 1; ; n++) {
    const drawNext = () => {
      const sheet = SHEETS_SIX[next];
      drawStill(scenes[sheet.name], { cx: 0, cy: 0, p: MIDDLE_OF_READ });
      note(`Next: the sheet of ${sheet.words} words. S changes it.`);
    };
    drawNext();
    // S alone, from before the panel asks for T until it is left, changes the sheet that is next (2.9).
    const onS = (event) => {
      if (event.metaKey || event.ctrlKey || event.altKey || event.repeat) return;
      if (keyOf(event.code) !== "s") return;
      event.preventDefault();
      next = (next + 1) % SHEETS_SIX.length;
      drawNext();
    };
    window.addEventListener("keydown", onS);
    // A scripted pass plays S while the second stretch's panel waits (`askHold` waits PANEL_MS in it), so that the
    // listener has run before the owner's sitting and the second stretch is on the other sheet.
    if (plan.scripted && n === 2) {
      setTimeout(() => {
        line("played", { what: "key", leg: "none", n: 1 });
        play("s");
      }, PANEL_MS / 2);
    }
    let got;
    try {
      got = await askHold(
        "Use the map",
        `<p>Press <kbd>T</kbd> to hold the pad and use the sheet named in the band beneath the map, for as long as you
       like. Before that, <kbd>S</kbd> changes the sheet, between the sheets of 13,000 words and of 60,000. Leaving
       the stretch out with <kbd>N</kbd> ends the session.</p>
       <p>One finger moves the blue line, and the trackpad taps as the line comes onto a word. A press of the
       trackpad picks the word the line is round, and the picked word turns into a blue plate. A light tap picks
       nothing: it only moves the line. If your finger slips onto the next word just as you press, the press picks
       the word it came from. Press <kbd>W</kbd> each time a press picks a word you did not mean.</p>
       <p>The threads of the picked word stay lit wherever your finger goes. With no word picked, threads come to a
       word only when your finger rests on it; they stay when you lift, and go when the blue line leaves the
       word.</p>
       <p>Two fingers slide and pinch, and <kbd>=</kbd> and <kbd>-</kbd> bring the sheet nearer and further. The
       sheet grows and shrinks about the picked word, and where the picked word is off the stage it comes to it.
       With no word picked, it goes by the word the blue line is round, where that word is on the stage.</p>
       <p><kbd>X</kbd> lets the picked word go. It stands in for Escape in this trial only: in the program Escape
       lets a selection go, but here Escape gives the pointer back and ends the stretch. A press also lets the
       picked word go, but only where the touch began on paper and has reached no word. Paper is a place with no
       tile, not the line between two plates, and close in there is often none: <kbd>-</kbd>, or a slide to the
       sheet's edge, finds some.</p>
       <p>A stretch is best ended with <kbd>Escape</kbd>, since its lines are written as it ends. It also ends after
       sixty seconds without a touch or a key, and after five minutes at the most; then this panel comes back.</p>`,
        { leave: true, offered: true },
      );
    } finally {
      window.removeEventListener("keydown", onS);
    }
    if (got !== "held") break;
    const sheet = SHEETS_SIX[next];
    /** The stretch's length in s, from its leg's first frame to its last; 0 where it never ran. */
    let secs = 0;
    hold.cut = null;
    hold.leg = true;
    const run = async () => {
      // A try run again after one whose page was hidden (`repeated`) must not find the first try's cause.
      hold.cut = null;
      secs = await stretchSix(n, sheet);
    };
    if (plan.scripted) await tried(run);
    else if (hold.on) await run();
    else hold.cut = (hold.last && hold.last.cause) || "none";
    hold.leg = false;
    const cut = hold.cut;
    hold.cut = null;
    await letGo();
    line("stretch", { n, sheet: sheet.name, ended: cut ?? "ceiling", secs });
    await flush();
    if (plan.scripted && n === 2) break;
  }
  note("");
}

/**
 * One stretch of round 6, its `n`th, on the sheet `sheet` (the plan of round 6, sections 2 and 3): the leg `six`,
 * a sibling of `free` with the pad held, opening with nothing picked, the line on no tile, nothing lit, and the
 * sheet's middle at the stage's centre at 6.125 px to a unit; moved by two fingers within 6.125 to 48 px to a unit
 * on the disc of the sheet's reach; its entry carries the switch. It has no change of sheet, so `clearForSheetD`
 * is not called (2.9), and no key `M`. W writes a `wrong` line naming the last click down or lift, as in `free`;
 * the leg's key listener is added at its first frame and removed as it ends, and does nothing once the leg's last
 * frame has run. The leg's own state, `hands.six`, is made as it begins and is null again as it ends. It ends at
 * its ceiling, `STRETCH_MAX_S` (in a scripted pass the length the scripted pass gives), or at once where the pad
 * is let go. Gives its length in s, from its first frame to its last.
 */
async function stretchSix(n, sheet) {
  const scene = scenes[sheet.name];
  const camera = { cx: 0, cy: 0, p: MIDDLE_OF_READ };
  scene.lights.reset(-1);
  setHands(scene, camera, MIDDLE_OF_READ, P_NEAR, true);
  // The leg's state at its start (the lead's decision 5 of the plan's section 4).
  hands.six = {
    latch: null,
    glide: null,
    drop: { dropping: false, last: null, zero: false },
    shown: { kind: "none", tile: -1 },
    downAt: null,
    letGo: null,
  };
  /** The time of the leg's last frame drawn, in ms of the leg. */
  let lastAt = 0;
  /** The last click down or lift of the leg, `{ what, n, at }`, which W names; null before either. */
  let last = null;
  const onKey = (event) => {
    // After the leg's last frame its lines are written while this listener stands: it then reads nothing.
    if (!running || !movesLeg) return;
    if (event.metaKey || event.ctrlKey || event.altKey) return;
    const k = keyOf(event.code);
    // `=` and `-` are heard here, `hands.keys` being false, and a repeat steps as a press does (2.7).
    if (k === "=" || k === "-") {
      event.preventDefault();
      keySix(k === "=" ? ZOOM_STEP : 1 / ZOOM_STEP, event.repeat === true);
      return;
    }
    if (event.repeat) return;
    if (k === "w") {
      event.preventDefault();
      const at = sinceLegBegan();
      line("wrong", {
        at,
        leg: "six",
        after: last === null ? "none" : last.what,
        n: last === null ? "none" : last.n,
        ago_ms: last === null ? "none" : at - last.at,
      });
    } else if (k === "x") {
      event.preventDefault();
      letGoSix(sinceLegBegan());
    }
  };
  const script = plan.scripted ? scriptedSix(n, scene, camera) : null;
  try {
    await leg("six", scene, {
      secs: script !== null ? script.secs : STRETCH_MAX_S,
      hand: true,
      pFrom: MIDDLE_OF_READ,
      pTo: P_NEAR,
      roundB: true,
      moves: true,
      families: true,
      touch: { select: true, hook: penSix, taps: true },
      roundD: {
        entry: SIX_ENTRY,
        shown: null,
        onClick: (down) => {
          last = { what: "click", n: down.n, at: down.at };
        },
        onLift: (lift) => {
          last = { what: "lift", n: lift.n, at: lift.at };
        },
      },
      before: (k, at) => {
        if (k === 0) {
          tapsLineD();
          // The mark of the pick is the plate, every stretch, with no key M to change it (2.6): round 5d's start
          // put the ring in force (`beginRoundD`).
          setMark("plate", "start", 0, "six");
          line("show", { sheet: scene.name, at: 0, p: hands.camera.p });
          window.addEventListener("keydown", onKey);
        }
        if (script !== null) script.step(k, at);
      },
      path: (k, at) => {
        lastAt = at;
        glideFrameSix(at);
        return { ...hands.camera };
      },
      band: () => `${sheet.words} words. X lets the picked word go. W: a press that picked a word you did not mean. = and -: nearer and further.`,
      extra: tapsFieldsD(),
    });
  } finally {
    window.removeEventListener("keydown", onKey);
    // A glide still running ends with the leg, where it stands (2.8).
    glideEndSix("leg", lastAt);
    hands.six = null;
    hands.disc = null;
  }
  scene.lights.reset(-1);
  return lastAt / 1000;
}

/**
 * The pen's messages in round 6's leg, its `hook`, which `onPen` calls once the finger and round 5d's part have
 * taken each: a `down` notes its time on the leg's clock (`hands.six.downAt`), from which a finger's rest is
 * counted for the families (2.2); drops the latch of a pinch, ends the dropping of a slide's coasting, and ends a
 * glide where it stands, unless it is the brush of a finger as a pinch lifts, which drops no latch and ends no
 * glide (2.7, 2.8).
 */
function penSix(event) {
  const six = hands.six;
  if (six === null || event.kind !== "down") return;
  six.downAt = sinceLegBegan();
  const l = latchOf(six.latch, { kind: "down", at: event.at, dx: 0, dy: 0 });
  six.latch = l.latch;
  dropSix({ kind: "down", at: event.at, dx: 0, dy: 0 });
  if (!l.brush) glideEndSix("touch", six.downAt);
}

/**
 * The dropping of an earlier slide's coasting (the plan of round 6, section 2.8), after one event as `dropOf` takes
 * it, on the application's clock: a key's glide begun, the pen's `down`, or a `scroll`, every one. Writes the `drop`
 * line as the dropping begins (`why=glide`) and as it ends (`why=down`, or for a `scroll` `gap` where it came more
 * than `SLIDE_GAP_MS` after the one before and `end` where it came after one of zero deltas). Gives whether a
 * `scroll` is to be treated as having come.
 */
function dropSix(event) {
  const six = hands.six;
  const was = six.drop;
  const { drop, apply } = dropOf(was, event);
  six.drop = drop;
  if (!was.dropping && drop.dropping) {
    line("drop", { at: sinceLegBegan(), on: 1, why: "glide" });
  } else if (was.dropping && !drop.dropping) {
    const why = event.kind === "down" ? "down" : event.at - was.last > SLIDE_GAP_MS ? "gap" : "end";
    line("drop", { at: sinceLegBegan(), on: 0, why });
  }
  return apply;
}

/**
 * A `glide` line (the plan of round 6, section 2.10), at the start of the glide in hand or at a new start of it, by
 * a key or a pinch, at the leg's time `at`: its word and middle, the distance it goes from and, where it has one,
 * to (`none` where the fingers have the distance), and the offset of the middle from the stage's centre in px.
 */
function glideLineSix(by, at) {
  const g = hands.six.glide;
  line("glide", { at, by, tile: nodeOf(hands.scene, g.tile), mx: g.M.x, my: g.M.y, p_from: g.p0, p_to: g.dist ? g.p1 : "none", off_x: g.o0.x, off_y: g.o0.y });
}

/**
 * The glide in hand ends, where it stands, for `why` (`arrived`, `touch`, `slide`, `pick` or `leg`), with its
 * `glide-end` line at the leg's time `at` and the camera as it stands. A glide that ends in any way but by
 * arriving drops the latch, so that the rest of a pinch asks its case afresh (2.7). With no glide, nothing.
 */
function glideEndSix(why, at) {
  const six = hands.six;
  const g = six.glide;
  if (g === null) return;
  six.glide = null;
  const c = hands.camera;
  line("glide-end", { at, tile: nodeOf(hands.scene, g.tile), why, p: c.p, cx: c.cx, cy: c.cy });
  if (why !== "arrived") six.latch = latchOf(six.latch, { kind: "hands", at: null, dx: 0, dy: 0 }).latch;
}

/**
 * The glide's part of a frame of round 6's leg (the plan of round 6, section 2.8), from the leg's `path` at its
 * time `at`, before the frame copies the camera, so that a movement shows in the frame it is made for: the camera
 * where `glideAt` puts it, the word's middle travelling in a straight line on the stage to its centre; and the
 * glide's end where it has arrived, or where its word is no longer the pick.
 */
function glideFrameSix(at) {
  const g = hands.six.glide;
  if (g === null) return;
  if (hands.scene.picked !== g.tile) {
    glideEndSix("pick", at);
    return;
  }
  const v = glideAt(g, at, hands.camera.p);
  Object.assign(hands.camera, v.camera);
  if (v.arrived) glideEndSix("arrived", at);
}

/**
 * A `keep` line (the plan of round 6, section 2.10): a change of distance by a key or a pinch (`by`) at the leg's
 * time `at`, its case and tile as `keepCase` gave them, the kept middle in units or `none`, and `p` as it stood
 * when the case was asked.
 */
function keepLineSix(by, kase, at, p) {
  const scene = hands.scene;
  const M = kase.tile >= 0 ? middleOf(scene, kase.tile) : null;
  line("keep", { at, by, case: kase.kind, tile: nodeOf(scene, kase.tile), mx: M === null ? "none" : M.x, my: M === null ? "none" : M.y, p });
}

/**
 * The keys `=` and `-` in round 6's leg (the plan of round 6, sections 2.7 and 2.8), `step` the factor of the distance
 * (`zoom_step` or its inverse) and `repeat` whether the press is a repeat. A press while a glide runs belongs to
 * that glide (`glideKey`), whatever the case would now be, and gives it a new start; a repeat neither starts a glide
 * nor gives one a new start (2.8). Otherwise the case is asked, at each press or repeat, of the camera as it stands
 * (`keepCase`): a pick off the stage, a glide to it begun by a press (`glideStart`), and nothing for a repeat; a
 * middle to keep (a pick's on the stage, or with no pick the line's), one step about it and no easing (`keepAt`),
 * which the disc does not pull back; none, one step about the stage's centre, which a slide's limit never moves. A
 * step that changes nothing, at a limit, writes no line; any other, and each glide begun, writes its `keep` line,
 * and a glide its `glide` line at each start. A key's glide begins the dropping of a slide's coasting, reckoned from
 * the press on the application's clock (`lastKeyAt`, which is then let go).
 */
function keySix(step, repeat) {
  const six = hands.six;
  const c = hands.camera;
  const scene = hands.scene;
  const at = sinceLegBegan();
  const keyAt = lastKeyAt;
  lastKeyAt = null;
  // A press with no time of its own begins no dropping (the builder's choice: every key of a run with the pad has
  // one, and a scripted pass gives its own as round 5c gives Space's).
  const dropFrom = () => {
    if (keyAt !== null) dropSix({ kind: "glide", at: keyAt, dx: 0, dy: 0 });
  };
  if (six.glide !== null) {
    if (repeat) return;
    six.glide = glideKey(six.glide, { camera: c, at, step, min: hands.min, max: hands.max });
    glideLineSix("key", at);
    dropFrom();
    return;
  }
  const kase = keepCase({ picked: scene.picked, line: scene.selected, scene, camera: c, stage });
  const p = c.p;
  if (kase.kind === "glide") {
    if (repeat) return;
    six.glide = glideStart({ camera: c, tile: kase.tile, M: middleOf(scene, kase.tile), at, by: "key", step, min: hands.min, max: hands.max });
    keepLineSix("key", kase, at, p);
    glideLineSix("key", at);
    dropFrom();
    return;
  }
  const next = clamp(p * step, hands.min, hands.max);
  if (next === p) return;
  if (kase.kind === "free") c.p = next;
  else Object.assign(c, keepAt(c, middleOf(scene, kase.tile), next, hands.min, hands.max));
  keepLineSix("key", kase, at, p);
}

/**
 * The channel's slides and pinches in round 6's leg (the plan of round 6, sections 2.7 and 2.8), from `onMove`'s
 * one line on `hands.six`: nothing once the leg's last frame has run (`running` null or `movesLeg` false), nor before
 * its first frame, before which its line and pick are not yet cleared.
 *
 * A `scroll` is asked of the dropping of a coasting first (`dropSix`), every one, and one that it drops is as if it
 * had not come. One that is applied, with a delta, drops the latch; then, while a glide whose distance a key has
 * runs, it does nothing; while a pinch's glide runs, one with a delta ends that glide's place where it stands and
 * slides the sheet; otherwise it slides the sheet. A slide is held by the limit of a slide (`slideLimit`), which
 * never jumps the sheet back and never takes it further past the disc than it stands.
 *
 * A `magnify` belongs to the latch in force, or sets one (`latchOf`, on the application's clock), whose case is asked
 * then, of the camera as it stands (`keepCase`), with its `keep` line, and held for the pinch. While a glide runs it
 * belongs to that glide, whose distance it takes from a key (`glideMagnify`), and changes `p` alone. A latch whose
 * case is the glide begins a pinch's glide (`glideStart`) and changes `p` alone, the place moving by the clock. With
 * a middle to keep, `p` changes about it (`keepAt`), as it does about the word a pinch's glide came to once it has
 * arrived; with none, about the point between the fingers, as before, under the limit of a slide. Neither calls
 * `zoomAt` or `holdOnSheet`.
 */
function moveSix(event) {
  const six = hands.six;
  if (!running || !movesLeg || running.camera === null || !hands.camera) return;
  const c = hands.camera;
  const scene = hands.scene;
  const at = sinceLegBegan();
  if (event.kind === "scroll") {
    if (!dropSix({ kind: "scroll", at: event.at, dx: event.dx, dy: event.dy })) return;
    applied.events += 1;
    hands.slides += 1;
    six.latch = latchOf(six.latch, { kind: "scroll", at: event.at, dx: event.dx, dy: event.dy }).latch;
    const g = six.glide;
    if (g !== null && g.dist) return;
    if (g !== null && (event.dx !== 0 || event.dy !== 0)) glideEndSix("slide", at);
    const to = slideLimit(c, { cx: c.cx - event.dx / c.p, cy: c.cy - event.dy / c.p }, hands.disc);
    c.cx = to.cx;
    c.cy = to.cy;
    return;
  }
  applied.events += 1;
  hands.pinches += 1;
  const p = c.p;
  const l = latchOf(six.latch, { kind: "magnify", at: event.at, dx: 0, dy: 0 });
  if (l.fresh) {
    const kase = keepCase({ picked: scene.picked, line: scene.selected, scene, camera: c, stage });
    six.latch = { ...l.latch, kind: kase.kind, tile: kase.tile };
    keepLineSix("pinch", kase, at, p);
  } else {
    six.latch = l.latch;
  }
  const latch = six.latch;
  const next = clamp(p * (1 + event.by), hands.min, hands.max);
  if (six.glide !== null) {
    if (six.glide.dist) six.glide = glideMagnify(six.glide);
    c.p = next;
    return;
  }
  if (l.fresh && latch.kind === "glide") {
    six.glide = glideStart({ camera: c, tile: latch.tile, M: middleOf(scene, latch.tile), at, by: "pinch", step: 1, min: hands.min, max: hands.max });
    glideLineSix("pinch", at);
    c.p = next;
    return;
  }
  if (latch.kind === "free") {
    // The point of the sheet under the fingers stays under them, as `zoomAt` keeps it, under the slide's limit.
    const x = (event.x - 0.5) * stage.width;
    const y = (event.y - 0.5) * stage.height;
    const to = slideLimit(c, { cx: c.cx + x / p - x / next, cy: c.cy + y / p - y / next }, hands.disc);
    c.cx = to.cx;
    c.cy = to.cy;
    c.p = next;
  } else {
    Object.assign(c, keepAt(c, middleOf(scene, latch.tile), next, hands.min, hands.max));
  }
}

/**
 * The families' part of a frame of round 6's leg (the plan of round 6, section 2.2), from `leg`'s one branch on
 * the switch, at the leg's time `at` on `scene` at the frame's `p`: what `lightsFor` says to give `Lights.frame`,
 * from the pick, the line, whether a finger is down, the time of the pen's last `down`, and what the leg holds as
 * lit (`hands.six.shown`); the families that were lit made to leave first where it says so (a pick let go with no
 * finger resting on it), since `Lights` sees no change where the line stays on that word; and what the leg holds
 * as lit for the frame after (`lightsShown`). With a word picked its families light at once and stay, and no other
 * word lights; with none, families come only to a finger that rests on the line's word. Gives what `Lights.frame`
 * gave: 1 where this frame built a family.
 */
function lightsSix(at, lights, scene, p, write) {
  const six = hands.six;
  const r = lightsFor({
    at,
    picked: scene.picked,
    line: scene.selected,
    lineAt: scene.selectedAt ?? 0,
    lineBy: scene.selectedBy ?? "script",
    down: finger.down,
    downAt: six.downAt,
    shown: six.shown,
  });
  if (r.leave && lights.arriving) lights.leave(at, write);
  const built = lights.frame(at, { scene: { selected: r.tile }, since: r.since, by: r.by, on: r.on, rest: r.rest, p, write });
  if (six.letGo !== null) {
    // The pick let go since the frame before: `kept` where a finger resting on its word keeps its threads
    // (`lightsFor`'s rule 2), `left` where they leave, decided here so that the line and the stage agree (2.10).
    const kept = six.shown.kind === "pick" && r.next.kind === "line";
    line("let-go", { at: six.letGo.at, tile: nodeOf(scene, six.letGo.tile), by: six.letGo.by, lights: kept ? "kept" : "left" });
    six.letGo = null;
  }
  six.shown = lightsShown(r.next, built);
  return built;
}

/**
 * A click's down in round 6's leg (the plan of round 6, sections 2.3 to 2.5), from `clickDown`'s one branch on the
 * switch, which has counted it (`n`) and found the touch in hand, the leg's time, `early` and the pick before. The
 * rule is round 5d's (`pickOf`, with `at_press` in force), with two changes. A light tap picks nothing
 * (`tapPicks` false: `why=tap`), while `unknown` stays a press. And a press forgives a slip (`slipOf`, over the
 * record of the touch in hand at the click's `at`, with `PRESS_SETTLE_MS`): where the press itself picks, with a
 * touch in hand, and the line came onto its tile less than 100 ms before from a tile it had stood on 100 ms or
 * more in that touch, the pick is that earlier tile, its effect worked out again from the pick before. The `click`
 * line is round 5d's, with what `at_press` reckoned, and gains `slip_from` and `slip_onto` (`none` where there is
 * no slip); on a slip its `rule` is `slip` and its `picked` and `effect` the slip's. Where the line is still on the
 * tile slipped onto, it goes back to the earlier tile by a direct `select … by=press`, which asks for no tap, and
 * the take-back is written into the touch's record, which then holds the tile slipped onto (`Finger.tookBack`, on
 * the application's clock); where a later point has put the line on a third tile, it stays there. A pick let go by
 * a press with the line on no tile is noted for the `let-go` line of the next frame (`lightsSix`), and a glide whose
 * word is no longer the pick ends where it stands.
 */
function clickSix(message, { n, T, d, scene, inHand, at, early, before }) {
  const reckoned = pickOf({
    T,
    how: message.how,
    fingers: message.fingers,
    rule: ruleOf(d.entry, plan.scripted),
    leg: true,
    inHand,
    record: finger.record,
    line: scene.selected,
    before,
    lastLift: clicks.lastLift,
    geometry: geometryOf(scene),
    tapPicks: false,
  });
  // A slip only where `pickOf` gave `why=none` for a press with a touch in hand: two fingers, a tap and a press
  // with no record make none.
  const slip = reckoned.why === "none" && inHand ? slipOf(finger.record, T, PRESS_SETTLE_MS) : null;
  const r = slip === null ? reckoned : { ...reckoned, rule: "slip", picked: slip.from, effect: effectOf("none", before, slip.from) };
  const node = (tile) => nodeOf(scene, tile);
  line("click", {
    n,
    leg: d.name,
    edge: "down",
    at,
    down_at: T,
    how: message.how,
    fingers: message.fingers,
    pressure_ms: typeof message.pressure_ms === "number" ? message.pressure_ms : "none",
    early,
    before: node(before),
    at_press: node(r.atPress),
    raw: node(r.raw),
    earlier: node(r.earlier),
    young: orNone(r.young),
    path_mm: orNone(r.pathMm),
    depth_mm: orNone(r.depthMm),
    since_ms: orNone(r.sinceMs),
    cam: orNone(r.cam),
    rule: r.rule,
    back300: node(r.back300),
    back150: node(r.back150),
    back100: node(r.back100),
    longest: node(r.longest),
    lift_n: orNone(r.liftN),
    picked: node(r.picked),
    effect: r.effect,
    why: r.why,
    slip_from: slip === null ? "none" : node(slip.from),
    slip_onto: slip === null ? "none" : node(slip.onto),
    p: running.camera.p,
  });
  clicks.down = { n, downAt: T, touch: inHand ? finger.touch : null, scene, late: 0 };
  if (inHand) finger.clicked = n;
  if (r.effect === "select" || r.effect === "move" || r.effect === "clear") setPick(scene, r.picked, "click", n, at);
  if (slip !== null && scene.selected === slip.onto) {
    select(scene, slip.from, "press", at);
    finger.tookBack(slip.from, slip.onto, T);
  }
  if (r.effect === "clear") hands.six.letGo = { by: "click", tile: before, at };
  // A glide ends where it stands once its word is no longer the pick (2.8).
  const glide = hands.six.glide;
  if (glide !== null && scene.picked !== glide.tile) glideEndSix("pick", at);
  if (d.onClick) d.onClick({ n, at, downAt: T, early, ...r });
}

/**
 * The key X in round 6's leg (the owner's answer to Q188, for this trial only; the plan of round 6, section 2.5),
 * at the leg's time `at`: where a word is picked, the pick let go with its one `pick what=none by=key` line, noted
 * for the `let-go` line of the next frame (`lightsSix`), and a glide to it ended where it stands (2.8); where none
 * is, nothing.
 */
function letGoSix(at) {
  const scene = hands.scene;
  if (scene.picked < 0) return;
  const tile = scene.picked;
  setPick(scene, -1, "key", null, at);
  hands.six.letGo = { by: "key", tile, at };
  glideEndSix("pick", at);
}

/**
 * Round 6's scripted pass (the plan of round 6, section 5), which `--scripted-6` plays so that every new branch of
 * the round runs once and leaves its line. Given the stretch's number `n` (1 or 2), its scene, and its camera (the
 * owner's hands', which the leg moves and keeps by reference), it gives `{ secs, step }`: `secs`, the stretch's
 * ceiling (`SCRIPTED_STRETCH_S`), and `step(k, at)`, which the leg calls before each of its frames `k` at its time
 * `at`, once the first frame's own work is done.
 *
 * The play is one script, begun at the first frame, which waits on the leg's frames and on its timers (`later`,
 * cancelled as the leg ends), and plays as a hand does: touches and clicks through a `Player`, slides and pinches
 * through `play_events`, which reach `onMove` as a hand's do, keys by `play` after `coreNow` (2.8, "The key's
 * time"), a repeat as a key event it makes with `repeat: true`, the late click of step 5 as a message handed to
 * `onClick`, and the let-go of step 18 as one handed to `onMode`, which touches no pointer. Each step begins with a
 * `script-step` line (harness/F.6/SESSION.md), which names it, its tiles and the application's time, for the script
 * in the thread folder that reads the log; a step's later moments that the reading needs have `script-step` lines of
 * their own, with `part`.
 *
 * The first stretch, on the opening view of the sheet of 13,000 words, plays steps 1, 2, 5b, 3, 4, 5a, 5, 17, 15,
 * 14 and 16, and then 18, which ends it. The second, on the sheet of 60,000, picks the word nearest the middle and
 * plays 6, 7, 8, 9, 10, 10a, 11, 12 and 13 about it and then about two others, and runs to its ceiling. Every touch
 * is lifted before a step that wants none, since the pen takes no touch until every finger has lifted. A wait that
 * a rule bounds from above is as short as the play allows ("The windows" of section 5), and one bounded from below
 * is generous. Its state is all its own, since a try run again calls it anew; once its leg has ended it plays
 * nothing more.
 */
function scriptedSix(n, scene, camera) {
  /** How long the script waits after the leg's first frame before its first step, in ms. */
  const SETTLE_MS = 500;
  /** How far past the stage's right edge a slide takes a picked word's middle, in px (steps 8 to 12). */
  const OFF_PX = 150;
  /** The gap between two played slides or pinches in a run of them, in ms: a frame of the trackpad's. */
  const EVENT_MS = 17;
  /** The point of the trackpad where a finger brushes it as a pinch lifts (steps 7 and 10) and touches in step 11. */
  const BRUSH = { x: 0.5, y: 0.85 };
  /** The two fingers held down for a pinch of step 16, away from the stage's middle, and their middle (0.35, 0.45). */
  const HELD = [
    { x: 0.3, y: 0.4 },
    { x: 0.4, y: 0.5 },
  ];
  const player = new Player("six");
  const hit = indexes[scene.name].hit;
  /** The leg's own state once the script has begun, by which it knows that its leg still runs. */
  let six = null;
  const gone = new Error("the leg has ended");
  const check = () => {
    if (six === null || hands.six !== six || running === null) throw gone;
  };
  /** The frames' waiters, each `{ test, resolve, end }`: resolved with true at the first frame where `test` holds, or with false at `end`. */
  const waiters = [];
  const until = (test, ms = 2000) => new Promise((resolve) => waiters.push({ test, resolve, end: sinceLegBegan() + ms }));
  const pause = (ms) => new Promise((resolve) => later(ms, resolve));

  const mid = (t) => middleOf(scene, t);
  const node = (t) => nodeOf(scene, t);
  /** The point of the trackpad over the sheet's point (x, y), at the camera as it stands. */
  const padAt = (x, y) => sheetToPad(x, y, hands.camera, stage);
  /** The point of the trackpad over a tile's middle, `dx` units to its right. */
  const onTile = (t, dx = 0) => padAt(mid(t).x + dx, mid(t).y);
  /** Where a tile's middle stands on the stage, in px from its centre. */
  const fromCentre = (t) => ({ x: (mid(t).x - hands.camera.cx) * hands.camera.p, y: (mid(t).y - hands.camera.cy) * hands.camera.p });
  const shownAt = (t) => Math.abs(fromCentre(t).x) <= stage.width / 2 && Math.abs(fromCentre(t).y) <= stage.height / 2;
  /** The word tiles wholly on the stage, at least two units in, nearest the stage's centre first, but those in `not`. */
  const nearest = (not = new Set()) =>
    onStage(scene, stage, hands.camera, not)
      .map((t) => ({ t, d: Math.hypot(fromCentre(t).x, fromCentre(t).y) }))
      .sort((u, v) => u.d - v.d)
      .map((u) => u.t);

  const touch = (id, phase, point) => {
    check();
    player.add([{ at: 0, id, phase, x: point.x, y: point.y }]);
    player.frame(Infinity);
  };
  const click = (edge, pressure = false) => {
    check();
    player.clicks([{ at: 0, click: edge, pressure }]);
    player.frame(Infinity);
  };
  const events = (list) => {
    check();
    line("played", { what: "events", leg: "six", n: list.length });
    invoke("play_events", { events: list }).catch((error) => tell(`six: the played events were refused: ${error}`));
  };
  /** `count` slides that move the sheet by (dx, dy) px in all, `EVENT_MS` apart from `from`. */
  const scrolls = (dx, dy, count, from = 0) => Array.from({ length: count }, (_, i) => ({ after_ms: from + EVENT_MS * i, kind: "scroll", dx: dx / count, dy: dy / count }));
  /** `count` pinch events of `by` each, `EVENT_MS` apart from `from`. */
  const magnifies = (by, count, from = 0) => Array.from({ length: count }, (_, i) => ({ after_ms: from + EVENT_MS * i, kind: "magnify", by }));
  /** The keys in the order they were asked for, each after the one before. */
  let keys = Promise.resolve();
  /**
   * Plays the key `k`, a repeat where asked, with the application's time read as it is played (`lastKeyAt`), as
   * round 5c plays Space and as `onKeyMessage` gives a real key's; gives that time.
   */
  const press = (k, repeat = false) => {
    check();
    const done = keys.then(coreNow).then((t) => {
      check();
      line("played", { what: "key", leg: "six", n: 1 });
      lastKeyAt = t;
      window.dispatchEvent(new KeyboardEvent("keydown", { code: codeOf(k), key: k, repeat }));
      lastKeyAt = null;
      return t;
    });
    keys = done.catch(() => {});
    return done;
  };
  /** The `script-step` line of the step `id`, or of a later moment of it with `part` among `fields`. */
  const mark = async (id, fields = {}) => {
    check();
    const t = await coreNow();
    check();
    line("script-step", { id, stretch: n, at: sinceLegBegan(), t, ...fields });
  };

  /** A word picked as a hand picks it: a touch on its middle, a press 200 ms later, and the lift. */
  const pickBy = async (t) => {
    touch(1, "began", onTile(t));
    await pause(200);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(100);
    touch(1, "ended", onTile(t));
    await pause(300);
  };
  /** A slide that takes the middle of `t` `OFF_PX` past the stage's right edge, waited for. */
  const slideOff = async (t) => {
    events(scrolls(stage.width / 2 + OFF_PX - fromCentre(t).x, 0, 8));
    await pause(8 * EVENT_MS + 50);
  };
  /**
   * A pinch of `count` events of `by` with no touch down, ended as a real one ends (steps 7 and 10): once its
   * events have come, a finger brushes the trackpad, and once the pen's `down` has come, the pinch's last event,
   * which the application sends after the pen's `cancel`; then the finger lifts.
   */
  const pinchBrushed = async (by, count) => {
    const before = hands.pinches;
    events(magnifies(by, count));
    await until(() => hands.pinches >= before + count, 1000);
    const downAt = hands.six.downAt;
    touch(1, "began", BRUSH);
    await until(() => hands.six.downAt !== downAt, 500);
    events(magnifies(by, 1));
    await until(() => hands.pinches >= before + count + 1, 500);
    await pause(30);
    touch(1, "ended", BRUSH);
  };
  /**
   * A pinch of `count` events of `by` with two touches held down away from the stage's middle (step 16), so that
   * the application reckons it between them: the second touch cancels the first, which puts the line back where it
   * was, and the pinch comes once the cancel has.
   */
  const pinchHeld = async (by, count) => {
    touch(1, "began", HELD[0]);
    await pause(100);
    touch(2, "began", HELD[1]);
    await pause(150);
    await until(() => !finger.down, 500);
    const before = hands.pinches;
    events(magnifies(by, count));
    await until(() => hands.pinches >= before + count, 1000);
    await pause(100);
    touch(1, "ended", HELD[0]);
    touch(2, "ended", HELD[1]);
    await pause(400);
  };
  /** A point of paper near the stage's centre, with paper on either side of it in its row, or null. */
  const paperNear = () => {
    const c = hands.camera;
    const hw = stage.width / 2 / c.p - 3;
    const hh = stage.height / 2 / c.p - 3;
    let best = null;
    for (let j = Math.ceil((c.cy - hh) / 2); 2 * j + 2 <= c.cy + hh; j++) {
      for (let i = Math.ceil(c.cx - hw); i + 1 <= c.cx + hw; i++) {
        const x = i + 0.5;
        const y = 2 * j + 1;
        if (hit.at(x - 1, y) >= 0 || hit.at(x, y) >= 0 || hit.at(x + 1, y) >= 0) continue;
        const d = Math.hypot(x - c.cx, y - c.cy);
        if (best === null || d < best.d) best = { x, y, d };
      }
    }
    return best;
  };
  /** The direction from the sheet's middle of its furthest corner, as the sheet's reach is reckoned (`sheetReach`). */
  const furthest = () => {
    let best = { x: 1, y: 0, d: 0 };
    for (let k = 0; k < scene.count; k++) {
      const i = scene.ti[k];
      const j = 2 * scene.tj[k];
      const x = Math.abs(i) > Math.abs(i + scene.tw[k]) ? i : i + scene.tw[k];
      const y = Math.abs(j) > Math.abs(j + 2) ? j : j + 2;
      const d = Math.hypot(x, y);
      if (d > best.d) best = { x, y, d };
    }
    return { x: best.x / best.d, y: best.y / best.d };
  };

  /** The first stretch: steps 1 to 5b and 14 to 18, on the opening view, whose tiles are found at its start. */
  async function first() {
    await pause(SETTLE_MS);
    const found = freeTiles(scene, hands.camera);
    const words = found === null ? [] : nearest(new Set([found.a, found.b, found.n]));
    if (words.length < 18) {
      await mark("tiles", { found: 0 });
      return;
    }
    const [A, B2, C2, D2, E, F, B4, C4, D4, B5, C5, D5, B5a, C5a, D5a, G, H, J] = words;

    // 1. A press on A 60 ms after the line came onto it, within the 150 ms in which no rest lights A: the pick's
    // families light, `by=pick`. The touch stays down for step 2, and A's family arrives 150 ms after the press.
    await mark("1", { a: node(A) });
    touch(1, "began", onTile(A));
    await pause(60);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(400);

    // 2. The same touch over three other words, resting at least 300 ms on the second: nothing more lights. The wait
    // is 350 ms, since the rest is reckoned between the two moves' stamps, and a move onto C stamped late shortens it.
    await mark("2", { b: node(B2), c: node(C2), d: node(D2) });
    touch(1, "moved", onTile(B2));
    await pause(200);
    touch(1, "moved", onTile(C2));
    await pause(350);
    touch(1, "moved", onTile(D2));
    await pause(200);
    touch(1, "ended", onTile(D2));
    await pause(300);

    // 5b. A lift that round 5d's take-back would have acted on, as `freeScriptD`'s step 10: a touch 0.5 mm inside
    // the side that the free path's A shares with N, across it to 0.05 mm past, and lifted.
    await mark("5b", { a: node(found.a), n: node(found.n) });
    const bySide = (mm) => acrossSide(found.side, mm, hands.camera);
    touch(1, "began", bySide(-BY_SIDE_MM));
    await pause(450);
    touch(1, "moved", bySide(-BY_SIDE_MM + 0.55 / 3));
    await pause(50);
    touch(1, "moved", bySide(-BY_SIDE_MM + (2 * 0.55) / 3));
    await pause(50);
    touch(1, "moved", bySide(0.05));
    await pause(100);
    touch(1, "ended", bySide(0.05));
    await pause(300);

    // 3. A tap of 40 ms on E and its click 20 ms after the lift, with no pressure and no touch live (`how=tap`);
    // then a click with no pressure while a touch rests on F (`how=unknown`), which picks.
    await mark("3", { e: node(E), f: node(F) });
    touch(1, "began", onTile(E));
    await pause(40);
    touch(1, "ended", onTile(E));
    await pause(20);
    click("down");
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(300);
    touch(1, "began", onTile(F));
    await pause(300);
    click("down");
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(100);
    touch(1, "ended", onTile(F));
    await pause(300);

    // 4. A slip: 500 ms on B, onto C, a press 50 ms later; a move inside C; a second press of the same touch; a
    // move onto D.
    await mark("4", { b: node(B4), c: node(C4), d: node(D4) });
    touch(1, "began", onTile(B4));
    await pause(500);
    touch(1, "moved", onTile(C4));
    await pause(50);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(150);
    touch(1, "moved", onTile(C4, 0.2));
    await pause(150);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(150);
    touch(1, "moved", onTile(D4));
    await pause(200);
    touch(1, "ended", onTile(D4));
    await pause(300);

    // 5a. A slip onto the word picked: C picked, the line away to D, 150 ms on B, onto C, a press 50 ms later.
    await mark("5a", { b: node(B5a), c: node(C5a), d: node(D5a) });
    touch(1, "began", onTile(C5a));
    await pause(300);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(150);
    touch(1, "moved", onTile(D5a));
    await pause(300);
    touch(1, "moved", onTile(B5a));
    await pause(150);
    touch(1, "moved", onTile(C5a));
    await pause(50);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(100);
    touch(1, "ended", onTile(C5a));
    await pause(300);

    // 5. A slip whose click comes late: 500 ms on B, onto C, 150 ms later onto D; once the line is on D, a made
    // click's down whose `at` is 50 ms after the record's sample of the change onto C, and its up.
    await mark("5", { b: node(B5), c: node(C5), d: node(D5) });
    touch(1, "began", onTile(B5));
    await pause(500);
    touch(1, "moved", onTile(C5));
    await pause(150);
    touch(1, "moved", onTile(D5));
    await until(() => scene.selected === D5, 1000);
    check();
    const onto = finger.record.filter((s) => s.changed && s.line === C5).pop();
    if (onto !== undefined) {
      const madeAt = onto.at + 50;
      await mark("5", { part: "made", made_at: madeAt });
      onClick({ kind: "click", edge: "down", how: "press", fingers: 1, at: madeAt });
      await pause(PLAYED_CLICK_MS);
      const upAt = await coreNow();
      check();
      onClick({ kind: "click", edge: "up", at: upAt, stage_max: 1 });
    }
    await pause(100);
    touch(1, "ended", onTile(D5));
    await pause(300);

    // 17. A press by a touch that began on the free path's paper, with a word picked: the pick let go.
    await mark("17", {});
    const paper = padAt(found.paper.x, found.paper.y);
    touch(1, "began", paper);
    await pause(300);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(100);
    touch(1, "ended", paper);
    await pause(300);

    // 15. A touch of 80 ms on G with nothing picked: nothing lights, in the second after either.
    await mark("15", { g: node(G) });
    touch(1, "began", onTile(G));
    await pause(80);
    touch(1, "ended", onTile(G));
    await pause(1200);

    // 14. H picked after a rest of 300 ms, the lift, X with no finger down, and a finger on H once the second
    // after has passed; then J picked as H was, and X while the finger rests on it, before its lift. The finger's
    // rest on H is 300 ms, where the plan has 200: a rule that asks for 150 ms at least is waited for generously.
    await mark("14", { part: "h", h: node(H), j: node(J) });
    touch(1, "began", onTile(H));
    await pause(300);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(100);
    touch(1, "ended", onTile(H));
    await pause(300);
    await mark("14", { part: "x-left" });
    await press("x");
    await pause(1200);
    await mark("14", { part: "finger" });
    touch(1, "began", onTile(H));
    await pause(300);
    touch(1, "ended", onTile(H));
    await pause(600);
    await mark("14", { part: "j" });
    touch(1, "began", onTile(J));
    await pause(300);
    click("down", true);
    await pause(PLAYED_CLICK_MS);
    click("up");
    await pause(150);
    await mark("14", { part: "x-kept" });
    await press("x");
    await pause(200);
    await mark("14", { part: "lift" });
    touch(1, "ended", onTile(J));
    await pause(600);

    // 16. Nothing picked and the line on J: the view brought nearer, then `-` and a pinch that keep J; the line put
    // on paper, then `-` and a pinch that keep the centre and the point under the fingers; and a pinch further out
    // begun with the line's word W 20 px past the stage's left edge, which comes onto the stage during it.
    await mark("16", { part: "near", j: node(J) });
    await press("=");
    await pause(300);
    await press("=");
    await pause(300);
    await mark("16", { part: "key-line" });
    await press("-");
    await pause(300);
    await mark("16", { part: "pinch-line" });
    await pinchHeld(0.04, 6);
    const clear = paperNear();
    await mark("16", { part: "key-free", found: clear === null ? 0 : 1 });
    if (clear !== null) {
      touch(1, "began", padAt(clear.x, clear.y));
      await pause(100);
      touch(1, "ended", padAt(clear.x, clear.y));
      await pause(300);
      await press("-");
      await pause(300);
    }
    await mark("16", { part: "pinch-free" });
    await pinchHeld(0.04, 6);
    const W = onStage(scene, stage, hands.camera, new Set())
      .filter((t) => Math.abs(fromCentre(t).y) <= stage.height / 5)
      .sort((u, v) => fromCentre(u).x - fromCentre(v).x)[0];
    await mark("16", W === undefined ? { part: "pinch-on", w: "none" } : { part: "pinch-on", w: node(W), wx: mid(W).x, wy: mid(W).y });
    if (W !== undefined) {
      touch(1, "began", onTile(W));
      await pause(80);
      touch(1, "ended", onTile(W));
      await pause(300);
      const slid = hands.slides;
      events(scrolls(-(stage.width / 2 + 20) - fromCentre(W).x, 0, 1));
      await until(() => hands.slides > slid, 1000);
      await pause(400);
      await pinchHeld(-0.02, 10);
    }

    // 18. The let-go: the application's message as Escape gives it, handed to the page.
    await mark("18", {});
    onMode({ kind: "mode", on: false, cause: "escape" });
  }

  /** The second stretch: steps 6 to 13, about the word P nearest the middle, then Q and W, found as they come. */
  async function second() {
    await pause(SETTLE_MS);
    const [P] = nearest();
    if (P === undefined) {
      await mark("tiles", { found: 0 });
      return;
    }
    await mark("pick", { p: node(P) });
    await pickBy(P);

    // 6. `=` with the pick on the stage.
    await mark("6", { p: node(P) });
    await press("=");
    await pause(300);

    // 7. A pinch with the pick on the stage, ended as a real one ends.
    await mark("7", { p: node(P) });
    await pinchBrushed(0.03, 8);
    await pause(400);

    // 8. The pick slid off the stage, then `=` three times 100 ms apart, a repeat between the second and the
    // third; once the glide has arrived, a repeat of `-`.
    await mark("8", { p: node(P) });
    await slideOff(P);
    await pause(400);
    await mark("8", { part: "keys" });
    const steps = [press("=")];
    await pause(100);
    steps.push(press("="));
    await pause(50);
    steps.push(press("=", true));
    await pause(50);
    steps.push(press("="));
    await Promise.all(steps);
    await until(() => hands.six.glide === null, 1500);
    await pause(300);
    await mark("8", { part: "repeat" });
    await press("-", true);
    await pause(300);

    // 9. The coasting: a slide that takes the pick off the stage and ends with a `scroll` of both deltas zero, its
    // coasting from 17 ms later, 47 events 17 ms apart, the last of both deltas zero; `=` 30 ms after the coasting's
    // sixth, so that about forty come after it; and 150 ms after the last, one `scroll` with a delta.
    await mark("9", { p: node(P) });
    const coasting = [...scrolls(stage.width / 2 + OFF_PX - fromCentre(P).x, 0, 8), { after_ms: 8 * EVENT_MS, kind: "scroll", dx: 0, dy: 0 }];
    const coastFrom = 9 * EVENT_MS;
    for (let i = 0; i < 47; i++) {
      coasting.push({ after_ms: coastFrom + EVENT_MS * i, kind: "scroll", dx: i === 46 ? 0 : Math.round(1200 * (1 - i / 46)) / 100, dy: 0 });
    }
    const coastEnd = coastFrom + EVENT_MS * 46;
    coasting.push({ after_ms: coastEnd + 150, kind: "scroll", dx: -60, dy: 0 });
    events(coasting);
    await pause(coastFrom + EVENT_MS * 5 + 30);
    const keyAt9 = await press("=");
    await mark("9", { part: "key", key_at: keyAt9 });
    await pause(coastEnd + 150 - (coastFrom + EVENT_MS * 5 + 30) + 400);

    // 10. A pinch with the pick off the stage, its brushing finger lifted before 400 ms are over.
    await mark("10", { p: node(P) });
    await slideOff(P);
    await pause(300);
    await pinchBrushed(-0.03, 6);
    await until(() => hands.six.glide === null, 1500);
    await pause(300);

    // 10a. A pinch's glide ended by a slide 100 ms into it; then one ended by X, the pinch going on after it.
    await mark("10a", { part: "slide", p: node(P) });
    await slideOff(P);
    await pause(300);
    events([...magnifies(-0.02, 5), { after_ms: 100, kind: "scroll", dx: -40, dy: 0 }]);
    await pause(700);
    await mark("10a", { part: "pick" });
    if (shownAt(P)) await slideOff(P);
    await pause(400);
    events(magnifies(-0.01, 18));
    await pause(100);
    await press("x");
    await pause(18 * EVENT_MS - 100 + 400);

    // 11. Q picked and slid off the stage; a key's glide to it ended by a touch 30 ms after the key; then a repeat
    // of `=` with Q still off the stage.
    const [Q] = nearest(new Set([P]));
    if (Q === undefined) {
      await mark("11", { found: 0 });
      return;
    }
    await mark("11", { q: node(Q) });
    await pickBy(Q);
    await slideOff(Q);
    await pause(400);
    const keyAt11 = await press("=");
    await pause(30);
    touch(1, "began", BRUSH);
    await mark("11", { part: "key", key_at: keyAt11 });
    await pause(100);
    touch(1, "ended", BRUSH);
    await pause(300);
    await mark("11", { part: "repeat" });
    await press("=", true);
    await pause(300);

    // 12. A pinch's glide to Q, during which `=` is pressed, 150 ms into it and after its last event.
    await mark("12", { q: node(Q) });
    if (shownAt(Q)) {
      await slideOff(Q);
      await pause(400);
    }
    events(magnifies(0.02, 6));
    await pause(150);
    const keyAt12 = await press("=");
    await mark("12", { part: "key", key_at: keyAt12 });
    await until(() => hands.six.glide === null, 1500);
    await pause(300);

    // 13. The centre slid to the disc's edge toward the sheet's furthest corner; W, the word on the stage furthest
    // inward of it, picked; `-` twice, which take the centre outside the disc; and a slide along its edge.
    await mark("13", { reach: hands.disc });
    const u = furthest();
    const c = hands.camera;
    events(scrolls((c.cx - 1.2 * hands.disc * u.x) * c.p, (c.cy - 1.2 * hands.disc * u.y) * c.p, 20));
    await pause(20 * EVENT_MS + 300);
    const inward = (t) => mid(t).x * u.x + mid(t).y * u.y;
    const W = nearest().sort((a, b) => inward(a) - inward(b))[0];
    await mark("13", { part: "pick", w: W === undefined ? "none" : node(W) });
    if (W !== undefined) {
      await pickBy(W);
      await mark("13", { part: "out" });
      await press("-");
      await pause(300);
      await press("-");
      await pause(300);
      await mark("13", { part: "along" });
      const out = hands.camera;
      const far = Math.hypot(out.cx, out.cy);
      events(scrolls((out.cy / far) * out.p * 10, (-out.cx / far) * out.p * 10, 10));
      await pause(10 * EVENT_MS + 300);
    }
    await mark("end", {});
  }

  return {
    secs: SCRIPTED_STRETCH_S[n - 1],
    step(k, at) {
      if (k === 0) {
        six = hands.six;
        (n === 1 ? first : second)().catch((error) => {
          if (error === gone) return;
          line("script-step", { id: "error", stretch: n, at: sinceLegBegan(), why: error && error.message ? error.message : String(error) });
          tell(`six: the scripted pass stopped: ${error}`);
        });
      }
      const due = waiters.splice(0, waiters.length);
      for (const w of due) {
        const held = w.test();
        if (held || at >= w.end) w.resolve(held);
        else waiters.push(w);
      }
    },
  };
}

/**
 * The last panel: where the log is, in text that can be copied, and that the lead works out
 * the results: the owner makes no folder and runs no reckoning. The `done` line is written once
 * the panel is passed, so that it is the log's last line.
 */
async function done() {
  part = "done";
  await letGo();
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
  // A scripted run's count of the person's input that reached the page, just before `done`.
  if (plan.scripted) line("stray", { keys: stray.keys, scrolls: stray.scrolls, gestures: stray.gestures, clicks: stray.clicks });
  line("done");
  await flush();
  if (!plan.scripted) await invoke("set_full", { on: false }).catch(() => {});
  await invoke("finish", { code: 0 });
}

let failing = false;

/** A command whose failure, or the channel's to the application, is let pass: it never throws. */
async function quietly(command, args) {
  try {
    await invoke(command, args);
  } catch {
    // Nothing more can be done from a page that is failing.
  }
}

async function failed(error) {
  if (failing) return;
  failing = true;
  // No timer of a leg asks for a tap once the page is failing.
  clearTimers();
  // The pad first: the page's ask is withdrawn, so that a T pressed over the panel below holds
  // nothing (and a hold reported after it is let go at once, by `onMode`), and a hold is given back,
  // before anything else is said.
  hold.asked = false;
  await quietly("pad_ask", { on: false });
  if (hold.on) await quietly("leave_write_mode");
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
 * What the window says where, in the owner's sitting of 5b, 5c, 5d or 6, the application's key monitor is
 * not in place (`pad_hello`): T, which only the monitor reads, would reach nothing, and no panel would
 * say why.
 */
const NO_MONITOR =
  "The keys' monitor could not be put in place, so the key T can hold nothing and the session cannot go on. " +
  "The pointer was never held. Command-Q closes the window. Tell the lead what this says.";

async function main() {
  await openChannel();
  plan = await invoke("harness_plan", { width: window.innerWidth, height: window.innerHeight });
  // A scripted run's window stands aside while the owner works (`aside.rs`): the page stops and counts the
  // person's input, and says when it is hidden. Nothing of it in any other run.
  if (plan.scripted) {
    guardStray();
    document.addEventListener("visibilitychange", pageSeen);
    if (document.visibilityState === "hidden") pageSeen();
  }
  await startLines();
  // The owner's sittings of 5b, 5c, 5d and 6 alone, before any panel asks for anything: never a scripted
  // run or 5a.
  if (SITTINGS_WITH_THE_PAD.includes(plan.round) && !plan.scripted && hello.monitor !== true) {
    await failed(NO_MONITOR);
    return;
  }
  if (!PIXI || !PIXI.Application) {
    throw new Error("PixiJS is not on the page: run the sheet's set-up command, then build again");
  }
  if (plan.sleep) {
    await sleepAlone();
    return;
  }
  const face = await loadFace();
  if (face.family === null) {
    // A session by hand without the bundled face: statements 3 and 12 are about that face, so
    // the harness does not fall back to the system's, and the session ends here.
    line("face", face.fields);
    await flush();
    show("The bundled face is missing", "<p>The bundled face is missing. Tell the lead.</p><p>Press <kbd>Return</kbd> to close the harness.</p>");
    await key(["Enter"]);
    await invoke("finish", { code: 1 });
    return;
  }
  if (plan.round === "5b") await sessionB(face);
  else if (plan.round === "5c") await sessionC(face);
  else if (plan.round === "5d") await sessionD(face);
  else if (plan.round === "6") await sessionSix(face);
  else await session(face);
}

main().catch(failed);
