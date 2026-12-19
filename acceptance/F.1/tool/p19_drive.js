'use strict';
// Drives the page's part 19 (harness/F.1/app/page/parts/p19.js) against a made-up page and prints what it did as JSON.
// Used by test_page_landing.py. Nothing is started but this one process, which reads one file and touches nothing else:
// the "page" is a handful of fakes that record. The canvases keep each call of `arc`, `clearRect` and `fill`; `h` is the
// harness object of the page with the few methods that part 19 calls, and `h.next` waits until the driver gives it a key.
//
// usage: node p19_drive.js <path of p19.js>
const fs = require('fs');
const vm = require('vm');

const source = fs.readFileSync(process.argv[2], 'utf8');

function canvas(width, height) {
  const ops = [];
  const ctx = {
    ops,
    fillStyle: '',
    beginPath() { ops.push(['beginPath']); },
    moveTo() {},
    arc(x, y, r) { ops.push(['arc', x, y, r]); },
    closePath() {},
    fill() { ops.push(['fill']); },
    clearRect() { ops.push(['clearRect']); },
  };
  return { width, height, ops, getContext: () => ctx, remove() {} };
}

const settle = async () => { for (let i = 0; i < 30; i += 1) await new Promise((r) => setImmediate(r)); };

// A page with a stage of `inkW` pixels across (half as high), at `dpr` pixels to the point, and the pad 128 by 64 mm.
async function page(dpr, inkW) {
  let registered = null;
  const raf = [];
  const ink = canvas(inkW, inkW / 2);
  const wets = [];
  const foots = [];
  const puts = [];
  const invokes = [];
  const waiting = [];
  let listener = null;
  const PASSED = Symbol('passed');
  const h = {
    PASSED,
    mode: false,
    D: { ink_flush_every_ms: 1000 },
    ink: { frames: [], flush: async () => {}, clear() {} },
    setPart: async () => {},
    say() {},
    proceed: async () => {},
    clock: async () => ({ offset: 0 }),
    setWindow: async () => {},
    holdPad: async () => true,
    needDevice: async () => [128, 64],
    foot(text) { foots.push(String(text)); },
    padStage: async () => {},
    $(id) {
      if (id === 'ink') return ink;
      if (id === 'stage') return { insertBefore() {} };
      return {};
    },
    stage: () => ({ width: inkW / dpr, height: inkW / 2 / dpr }),
    listen(fn) { listener = fn; return () => { listener = null; }; },
    next: () => new Promise((resolve) => { waiting.push(resolve); }),
    put: async (kind, fields) => { puts.push({ kind, ...fields }); },
    invoke: async (name, args) => { invokes.push({ name, ...args }); },
    answer: async () => 0,
    padFor: async () => true,
    freeStage() {},
  };
  const sandbox = {
    F1: { register(part) { registered = part; } },
    document: {
      visibilityState: 'visible',
      createElement() { const c = canvas(0, 0); wets.push(c); return c; },
    },
    devicePixelRatio: dpr,
    performance: { now: () => Date.now() },
    requestAnimationFrame(cb) { raf.push(cb); return raf.length; },
    setInterval: () => 1,
    clearInterval() {},
    window: { addEventListener() {}, removeEventListener() {} },
    ResizeObserver: class { observe() {} disconnect() {} },
    console,
  };
  vm.runInNewContext(source, sandbox, { filename: 'p19.js' });
  const done = registered.run(h);
  for (let i = 0; i < 20 && waiting.length === 0; i += 1) await settle();
  const wet = wets[0];
  const radii = (c, from) => c.ops.slice(from).filter((o) => o[0] === 'arc').map((o) => o[3]);
  return {
    ink, wet, foots, puts, invokes,
    touch(m) { listener({ type: 'touch', pen: true, ...m }); },
    // A frame: the radii of the arcs drawn on the canvas of strokes being written and on the ink during it.
    async frame(time) {
      const w = wet.ops.length;
      const k = ink.ops.length;
      const cbs = raf.splice(0);
      cbs.forEach((cb) => cb(time));
      await settle();
      return { wet: radii(wet, w), ink: radii(ink, k) };
    },
    async key(name) { waiting.shift()({ type: 'key', name }); await settle(); },
    async finish() { waiting.shift()(PASSED); await done; },
  };
}

const NO_FORCE = Math.pow(0.6, 0.7);
const down = { phase: 'down', stroke: 1, x: 0.5, y: 0.5, t: 100, rx: 105, force: -1, g: NO_FORCE, g_full: NO_FORCE };

async function main() {
  const out = {};

  // A stroke of one point that has not ended, at a large stage, the point's `g` being that of no force.
  let p = await page(1, 1280);
  p.touch(down);
  out.landing = await p.frame(1000);
  await p.finish();

  // The same where the point came with a force (and so a width of its own).
  p = await page(1, 1280);
  p.touch({ ...down, force: 150, g: 0.9, g_full: 0.9 });
  out.landing_with_force = await p.frame(1000);
  await p.finish();

  // Then the second point comes: the first is settled at the second's share, both drawn as the rule has them.
  p = await page(1, 1280);
  p.touch(down);
  await p.frame(1000);
  p.touch({ phase: 'move', stroke: 1, x: 0.51, y: 0.5, t: 110, rx: 115, force: 80, g: 0.8, g_full: 0.8, g0: 0.8, g0_full: 0.8 });
  out.second_point = await p.frame(1016);
  await p.finish();

  // A tap: a landing and a lift in one place, neither with a force. At the lift the stroke goes to the ink.
  p = await page(1, 1280);
  p.touch(down);
  out.tap_landing = await p.frame(1000);
  p.touch({ ...down, phase: 'up', t: 140, rx: 145, g0: NO_FORCE, g0_full: NO_FORCE });
  out.tap_lift = await p.frame(1016);
  await p.finish();

  // A stroke of one point that ends (its touch is cancelled): a disc at the share of no force, on the ink.
  p = await page(1, 1280);
  p.touch(down);
  await p.frame(1000);
  p.touch({ phase: 'cancel', stroke: 1 });
  out.cancelled = await p.frame(1016);
  await p.finish();

  // A small stage at two pixels to the point: the hair is under a pixel, so it is drawn at the one point of the screen.
  p = await page(2, 320);
  p.touch(down);
  out.landing_small_stage = await p.frame(1000);
  await p.finish();

  // The key F from the start: what the application is told, what the foot shows, what `brush_set` says.
  p = await page(1, 1280);
  const fulls = [];
  const seen = () => {
    const foot = p.foots[p.foots.length - 1] || '';
    const found = /Full at (\d+)/.exec(foot);
    const sets = p.puts.filter((x) => x.kind === 'brush_set');
    return { foot: found ? Number(found[1]) : null, set: sets.length ? sets[sets.length - 1].full : null };
  };
  fulls.push(seen());
  for (let i = 0; i < 4; i += 1) {
    await p.key('F');
    fulls.push(seen());
  }
  out.f_presses = fulls;
  out.brush_full_calls = p.invokes.filter((x) => x.name === 'brush_full').map((x) => x.full);
  await p.finish();

  process.stdout.write(JSON.stringify(out));
}

main().then(() => process.exit(0), (error) => { process.stderr.write(String(error && error.stack || error)); process.exit(1); });
