// Part 19 (statement 23, round seven): the brush, drawn as the owner writes. With the pad held, the
// page shows one example character at a time above the stage, and the owner writes it. Each point
// of the pen comes with its two widths from the application (`brush.rs`, through `force.rs`): `g`
// for ends that thin and `g_full` for ends that stay full, each from 0 to 1 of the way from the
// hair, 0.15 mm of the pad, to the weight's greatest width (round eight, R1).
//
// Drawing (N4). The stage has the pad's proportions (`h.padStage`), so a millimetre of the pad is
// the same length across and down. A stroke is drawn as one filled outline through the raw points,
// none moved: the discs of the points' widths and the band tangent to each two that follow one
// another, filled together, so that the stroke is round at both ends and at every join.
//
// A width near nothing (round eight). The hair, 0.15 mm of the pad, is under a pixel on a small
// stage. So no disc or band is drawn narrower than one point of the screen (two pixels on a Retina
// display), where its outline would otherwise fill nothing that can be seen, or a pixel here and
// none there; and every stroke is filled once, as one outline, so that where two pieces meet their
// soft edges are not laid over each other, which darkens each join of a thin stroke into a bead.
// For that, the stroke being written is drawn whole, at each frame that brings it a point, on a
// canvas of its own above the ink, and goes to the ink, drawn whole once more, when it ends. The
// whole writing is drawn again at a key that changes the weight, the ends or the force taken as
// full, and when the stage's canvas is cleared by the window. A stroke of one point that has not
// ended, a landing, is drawn at the hair until the second point comes, which settles the first (it
// takes the second point's force). A stroke that has ended is drawn as its points' widths have
// it: one of a single point at that point's own width, and a tap, whose points carry no force, as a
// disc at the share of no force (round eight's second pass, R10). The time each point is first
// painted is logged as part 8 logs it (`ink` lines and a `clock` line).
//
// The force taken as full (round eight, R2). The application gives each point the force taken as
// full that stands when it comes (120 at the start), and its widths for that value. The key F
// steps it through 120, 200 and 320: the page tells the application, works the widths of the
// writing on the stage out again by its own copy of the rule, from the time, place and force it
// holds of each point, draws the writing again, and logs each point it worked out again.
'use strict';

F1.register({
  part: 19,
  name: 'The brush',
  minutes: 5,
  async run(h) {
    // The eight characters, in the brief's order, and the ninth step's free writing (N5).
    const CHARACTERS = ['十', '三', '小', '口', '日', '永', '好', '我'];
    const STEPS = [...CHARACTERS, ''];
    // The weights, each its greatest width in mm of the pad, the width at g 1 (`WEIGHT_HI_MM`); the
    // width at g 0 is the hair of every weight (`BRUSH_HAIR_MM`), so that a touch with almost no
    // force still leaves a trace (round eight, R1).
    const HAIR_MM = 0.15;
    const WEIGHTS = {
      1: { hi: 2.9, words: 'up to 2.9 mm' },
      2: { hi: 3.8, words: 'up to 3.8 mm' },
      3: { hi: 5.0, words: 'up to 5.0 mm' },
    };
    const ENDS = { thin: 'thinning', full: 'full' };
    // A point that came with no width: only where the reader does not run, so that the
    // application wrote no `brush` line for it. Drawn at the rule's width for no force at rest,
    // `brush_no_force` raised to `BRUSH_GAMMA`.
    const NO_WIDTH = Math.pow(0.6, 0.7);
    // The force taken as full, in the device's number, that the key F steps through, in order
    // (`FORCE_FULLS`); the part starts at 120 (`FORCE_FULL`), so that the first press gives 200
    // (round eight, R2, and its second pass, R11).
    const FULLS = [120, 200, 320];
    const INK = '#1d1d1d';
    const KEYS = ['1', '2', '3', 'E', 'F', 'Space', 'Return'];
    const look = { weight: 2, ends: 'thin', full: 120 };
    // The presses of F in this part's start: the number of the page's redraw, on its lines.
    let presses = 0;

    // The rule of the brush's width, the page's own copy of `brush.rs` (SESSION.md, "The brush's
    // width"), by which the page works the widths out again when the key F changes the force taken
    // as full. For the points of one stroke in order, each { t (ms), x and y (mm of the pad), force
    // (null for none), full }, it gives each point's { g, gf }: `g` for ends that thin and `gf` for
    // ends that stay full. The reckoning holds this copy to the rule by the `brush_redrawn` lines.
    const RULE = { capMs: 50, noForce: 0.6, riseMs: 10, fallMs: 10, fallFullMs: 80, speedMs: 30, fast: 250, gamma: 0.7 };
    const follow = (f, raw, dt, fallMs) => {
      if (raw > f) return f + (1 - Math.exp(-dt / RULE.riseMs)) * (raw - f);
      if (raw < f) return f + (1 - Math.exp(-dt / fallMs)) * (raw - f);
      return f;
    };
    const widthsOf = (points) => {
      // The raw share, over the point's own `full`; a point with no force takes the stroke's last
      // force over its own `full`, or `noForce` where the stroke has had none; the first point
      // takes the second's.
      let last = null;
      const raws = points.map((p) => {
        if (p.force !== null) last = p.force;
        return last === null ? RULE.noForce : Math.min(1, last / p.full);
      });
      if (raws.length >= 2) raws[0] = raws[1];
      let thin = 0;
      let full = 0;
      let speed = 0;
      return points.map((p, i) => {
        if (i === 0) {
          thin = raws[0];
          full = raws[0];
          speed = 0;
        } else {
          const b = points[i - 1];
          const gap = p.t - b.t;
          const dt = Math.min(gap, RULE.capMs);
          thin = follow(thin, raws[i], dt, RULE.fallMs);
          full = follow(full, raws[i], dt, RULE.fallFullMs);
          const v = gap > 0 ? (Math.hypot(p.x - b.x, p.y - b.y) / gap) * 1000 : 0;
          speed += (1 - Math.exp(-dt / RULE.speedMs)) * (v - speed);
        }
        const slow = 1 - 0.4 * Math.min(1, speed / RULE.fast);
        return { g: Math.pow(thin, RULE.gamma) * slow, gf: Math.pow(full, RULE.gamma) * slow };
      });
    };

    const KEYS_HTML = `<kbd>1</kbd>, <kbd>2</kbd> and <kbd>3</kbd> set the weight; <kbd>E</kbd> changes the ends;
      <kbd>F</kbd> steps the force taken as full; <kbd>Space</kbd> clears the stage; <kbd>Return</kbd> goes on.`;

    await h.setPart(19, 'brush');
    h.say(`<h1>Part 19: the brush</h1>
      <p>The ink is drawn as a brush: its width comes from how firmly you press, from a hair at the lightest touch to the
      weight's full width, and fast strokes are a little thinner.
      A character is shown above the stage, eight in turn and then a free page. Write each with your finger, as you would.</p>
      <p>While a character stands, keys change how the same writing is drawn, and the strokes after it:</p>
      <p><kbd>1</kbd> the light weight, up to 2.9 mm on the pad; <kbd>2</kbd> the middle weight, up to 3.8 mm (the start);
      <kbd>3</kbd> the heavy weight, up to 5.0 mm. Whatever the weight, the lightest touch draws a hair.</p>
      <p><kbd>E</kbd> the ends of the strokes: thinning as the finger lifts (the start), or full to the end.</p>
      <p><kbd>F</kbd> steps the force taken as full through 120, 200 and 320: how firmly you press for the weight's full
      width, 120 at the start, for a lighter hand, and 200 and 320 for a firmer one.
      If your ordinary strokes look too thin or too thick, press <kbd>F</kbd>: the foot shows the force taken as full.</p>
      <p><kbd>Space</kbd> clears the stage, to write the character again. <kbd>Return</kbd> goes on to the next.</p>
      <p>Write each character whole. Press <kbd>Return</kbd> while the writing is still on the stage.
      On the free page, write a good deal.</p>
      <p>If no ink comes, lift the whole hand and touch again.</p>`);
    await h.proceed('begin');
    const clock = await h.clock();
    await h.setWindow('normal');
    if ((await h.holdPad('begin')) === h.PASSED) return;
    const mm = await h.needDevice();
    if (!mm) return;

    // The step's text: the same lines at every step, so that the text keeps its height and the
    // stage its size. The character is in the text section, above the stage, never in it.
    const prompt = (index) => {
      const char = STEPS[index];
      const head = char
        ? `<h1>Write the character, then press <kbd>Return</kbd></h1>`
        : '<h1>Write anything you like, then press <kbd>Return</kbd></h1>';
      const count = char ? `Character ${index + 1} of 8.` : 'The last step: a free page. Its writing stays for the questions.';
      return `${head}<p lang="zh-Hans" style="font-size: 60px; line-height: 72px; height: 72px; margin: 0;">${char || '&nbsp;'}</p>
        <p class="count">${count}</p>`;
    };
    const showFoot = () => {
      const w = WEIGHTS[look.weight];
      h.foot(`Weight ${look.weight} (${w.words}), Ends ${ENDS[look.ends]}, Full at ${look.full}. ${KEYS_HTML}`);
    };
    // The foot is shown before the stage is fixed, so that the room is measured with it.
    showFoot();
    await h.padStage(mm, prompt(0));
    const stage = h.$('stage');
    const ink = h.$('ink');
    // The canvas of the strokes being written, above the ink.
    const wet = document.createElement('canvas');
    stage.insertBefore(wet, h.$('marks'));

    // Every stroke on the stage, in order, with its points and both widths of each. A stroke is
    // `ended` once its touch has ended, and `dry` once it is drawn on the ink.
    let strokes = [];
    // The strokes being written, by their number: those not ended.
    const byStroke = new Map();
    // Strokes the owner cleared while the finger was down: the rest of them is not drawn.
    const cleared = new Set();
    // The points that came since the last frame, painted at the next, and the strokes that ended.
    let queue = [];
    const timing = { frames: 0, paint: [], paint_ms_max: 0, redraws: 0, redraw_ms_max: 0, redraw_points_max: 0, no_width: 0 };

    const size = () => {
      const r = h.stage();
      return { w: Math.round(r.width * devicePixelRatio), h: Math.round(r.height * devicePixelRatio) };
    };
    // The part of the canvas of strokes being written that holds ink, in whole pixels, as
    // [left, top, right, bottom], or null for none: each frame clears that part alone.
    let wetBox = null;
    const sizeWet = () => {
      const s = size();
      wet.width = s.w;
      wet.height = s.h;
      wetBox = null;
    };
    sizeWet();
    // The radius in pixels of the canvas of a point of width share `g`, at the weight that stands:
    // half of `width_mm`, the hair plus the rest of the weight's greatest width times `g`, and never
    // under half a point of the screen, so that no piece is narrower than one point.
    const radius = (g) => {
      const w = WEIGHTS[look.weight];
      return Math.max(((HAIR_MM + (w.hi - HAIR_MM) * g) / 2) * (ink.width / mm[0]), devicePixelRatio / 2);
    };
    const share = (p) => (look.ends === 'thin' ? p.g : p.gf);
    const place = (p) => [p.x * ink.width, (1 - p.y) * ink.height];

    // The outline of a point alone, and of a piece between two points: the two discs and the band
    // tangent to both, one closed path that turns the same way as every other, so that the
    // pieces of a stroke, filled together, are one shape.
    const disc = (ctx, p, r = radius(share(p))) => {
      const [x, y] = place(p);
      ctx.moveTo(x + r, y);
      ctx.arc(x, y, r, 0, 2 * Math.PI, false);
    };
    const piece = (ctx, a, b) => {
      const [x0, y0] = place(a);
      const [x1, y1] = place(b);
      const r0 = radius(share(a));
      const r1 = radius(share(b));
      const d = Math.hypot(x1 - x0, y1 - y0);
      if (d <= Math.abs(r0 - r1) + 1e-6) {
        disc(ctx, r0 >= r1 ? a : b);
        return;
      }
      const angle = Math.atan2(y1 - y0, x1 - x0);
      const turn = Math.acos((r0 - r1) / d);
      ctx.moveTo(x0 + r0 * Math.cos(angle + turn), y0 + r0 * Math.sin(angle + turn));
      ctx.arc(x0, y0, r0, angle + turn, angle - turn + 2 * Math.PI, false);
      ctx.arc(x1, y1, r1, angle - turn, angle + turn, false);
      ctx.closePath();
    };
    const fill = (ctx, draw) => {
      ctx.fillStyle = INK;
      ctx.beginPath();
      draw();
      ctx.fill('nonzero');
    };
    // A stroke drawn whole, as one outline filled once: a disc where it has one point. A stroke of
    // one point that has not ended is a landing, which has no force of its own: it is drawn at the
    // hair, whatever its point's width, until its second point comes and settles the first (R10).
    // A stroke of one point that has ended is drawn at its point's own width.
    const drawStroke = (ctx, s) => {
      fill(ctx, () => {
        if (s.points.length === 1) disc(ctx, s.points[0], s.ended ? radius(share(s.points[0])) : radius(0));
        for (let i = 1; i < s.points.length; i += 1) piece(ctx, s.points[i - 1], s.points[i]);
      });
    };
    // The box in whole pixels around a stroke's outline, two pixels wider each way for its soft edge.
    const boxOf = (s, box) => {
      let out = box;
      for (const p of s.points) {
        const [x, y] = place(p);
        const r = radius(share(p)) + 2;
        const b = [Math.floor(x - r), Math.floor(y - r), Math.ceil(x + r), Math.ceil(y + r)];
        out = out ? [Math.min(out[0], b[0]), Math.min(out[1], b[1]), Math.max(out[2], b[2]), Math.max(out[3], b[3])] : b;
      }
      return out;
    };
    // The canvas of the strokes being written drawn again: what it held is cleared, and each stroke
    // being written is drawn there whole.
    const drawWet = () => {
      const ctx = wet.getContext('2d');
      if (wetBox) ctx.clearRect(wetBox[0], wetBox[1], wetBox[2] - wetBox[0], wetBox[3] - wetBox[1]);
      wetBox = null;
      for (const s of byStroke.values()) {
        if (!s.points.length) continue;
        drawStroke(ctx, s);
        wetBox = boxOf(s, wetBox);
      }
    };
    // The whole writing drawn again, at a key or after the canvas was cleared: the strokes that
    // ended on the ink, those being written on their own canvas.
    const redraw = () => {
      const began = performance.now();
      const ctx = ink.getContext('2d');
      ctx.clearRect(0, 0, ink.width, ink.height);
      let points = 0;
      for (const s of strokes) {
        points += s.points.length;
        if (s.ended) {
          if (s.points.length) drawStroke(ctx, s);
          s.dry = true;
        }
      }
      wet.getContext('2d').clearRect(0, 0, wet.width, wet.height);
      wetBox = null;
      drawWet();
      const spent = performance.now() - began;
      timing.redraws += 1;
      if (spent > timing.redraw_ms_max) timing.redraw_ms_max = spent;
      if (points > timing.redraw_points_max) timing.redraw_points_max = points;
    };

    // A stroke's touch ended: at the next frame it leaves the canvas of strokes being written for
    // the ink.
    const end = (s) => {
      s.ended = true;
      byStroke.delete(s.id);
      queue.push({ s, end: true });
    };
    // The points of the pen, as they come; painted at the next frame.
    const offTouch = h.listen((m) => {
      if (m.type !== 'touch' || !m.pen) return;
      const ended = m.phase === 'up' || m.phase === 'cancel';
      if (cleared.has(m.stroke)) {
        if (ended) cleared.delete(m.stroke);
        return;
      }
      let s = byStroke.get(m.stroke);
      if (m.phase === 'cancel') {
        if (s) end(s);
        return;
      }
      if (!s) {
        // The pen is one touch at a time: a stroke still being written here lost its end (its touch
        // was forgotten at an end of write mode), and goes to the ink as it stands.
        for (const open of [...byStroke.values()]) end(open);
        s = { id: m.stroke, points: [], ended: false, dry: false };
        strokes.push(s);
        byStroke.set(m.stroke, s);
      }
      const hasWidth = typeof m.g === 'number' && typeof m.g_full === 'number';
      if (!hasWidth) timing.no_width += 1;
      // Each point keeps its own time and force (-1 for none), from which the key F works its widths
      // out again.
      const force = hasWidth && typeof m.force === 'number' ? m.force : -1;
      s.points.push({ x: m.x, y: m.y, t: m.t, force, g: hasWidth ? m.g : NO_WIDTH, gf: hasWidth ? m.g_full : NO_WIDTH });
      // The second point settles the first's width.
      if (s.points.length === 2 && typeof m.g0 === 'number' && typeof m.g0_full === 'number') {
        s.points[0].g = m.g0;
        s.points[0].gf = m.g0_full;
      }
      queue.push({ s, index: s.points.length - 1, t: m.t, rx: m.rx });
      if (ended) end(s);
    });

    // Each frame paints what came since the last, and records when each point was first painted:
    // the strokes that ended go to the ink, drawn whole, and the strokes being written are drawn
    // whole again on their own canvas, both in the one frame.
    let live = true;
    const paint = (frameTime) => {
      if (!live) return;
      if (queue.length) {
        const began = performance.now();
        const ctx = ink.getContext('2d');
        for (const q of queue) {
          const { s } = q;
          if (!strokes.includes(s)) continue;
          if (q.end) {
            if (!s.dry && s.points.length) drawStroke(ctx, s);
            s.dry = true;
            continue;
          }
          h.ink.frames.push({ stroke: s.id, t: q.t, rx: q.rx, frame: frameTime - clock.offset });
        }
        queue = [];
        drawWet();
        timing.frames += 1;
        const spent = performance.now() - began;
        timing.paint.push(spent);
        // The greatest kept as it goes: spread into one call at the part's end, a long sitting's frames
        // could pass the engine's bound on arguments and throw inside `finally`.
        if (spent > timing.paint_ms_max) timing.paint_ms_max = spent;
      }
      requestAnimationFrame(paint);
    };
    requestAnimationFrame(paint);
    const flusher = setInterval(() => { h.ink.flush(); }, h.D.ink_flush_every_ms);

    // The window's canvas is cleared when the window changes size: the writing is drawn again.
    const again = () => {
      sizeWet();
      redraw();
    };
    window.addEventListener('resize', again);
    const first = h.stage();
    let fixed = [first.width, first.height];
    await h.put('layout', { stage_width_pt: first.width, stage_height_pt: first.height });
    const watch = new ResizeObserver(() => {
      const r = h.stage();
      if (r.width === fixed[0] && r.height === fixed[1]) return;
      fixed = [r.width, r.height];
      h.ink.clear();
      again();
      h.put('layout', { stage_width_pt: r.width, stage_height_pt: r.height });
    });
    watch.observe(stage);

    const clear = () => {
      for (const s of byStroke.values()) cleared.add(s.id);
      byStroke.clear();
      strokes = [];
      queue = [];
      redraw();
    };

    // The key F (round eight, R2): the force taken as full steps to the next of FULLS. The
    // application is told first, so that the points after are given the new value; then every
    // point of every stroke on the stage is worked out again by the page's rule at the new value,
    // and the writing is drawn again. One `brush_redrawn` line is written for each point worked
    // out again, with the widths drawn, so that the reckoning holds the page's rule to the form's.
    const refull = async () => {
      look.full = FULLS[(FULLS.indexOf(look.full) + 1) % FULLS.length];
      presses += 1;
      const redrawNumber = presses;
      const full = look.full;
      await h.invoke('brush_full', { full });
      const lines = [];
      for (const s of strokes) {
        const worked = widthsOf(s.points.map((p) => ({
          t: p.t, x: p.x * mm[0], y: p.y * mm[1], force: p.force === -1 ? null : p.force, full,
        })));
        s.points.forEach((p, i) => {
          p.g = worked[i].g;
          p.gf = worked[i].gf;
          lines.push({ stroke: s.id, t: p.t, x: p.x, y: p.y, force: p.force, g: p.g, g_full: p.gf });
        });
      }
      redraw();
      showFoot();
      if (lines.length) await h.invoke('brush_redrawn', { redraw: redrawNumber, full, points: lines });
    };

    let passed = false;
    try {
      // The application's force taken as full is the part's own from its beginning.
      await h.invoke('brush_full', { full: look.full });
      await h.invoke('reader', { on: true });
      h.ink.clear();
      again();
      for (let index = 0; index < STEPS.length && !passed; index += 1) {
        const step = index + 1;
        let wiped = false;
        h.say(prompt(index));
        showFoot();
        for (;;) {
          if (!h.mode && (await h.holdPad('go on')) === h.PASSED) {
            passed = true;
            break;
          }
          showFoot();
          const detail = {
            step, char: STEPS[index], strokes: strokes.length, weight: look.weight, ends: look.ends, full: look.full, cleared: wiped,
          };
          const m = await h.next((x) => (x.type === 'key' && KEYS.includes(x.name)) || (x.type === 'mode' && !x.on), 0, 'brush', detail);
          if (m === h.PASSED) {
            passed = true;
            break;
          }
          if (m.type === 'mode') continue;
          if (m.name === 'Return') {
            await h.put('brush_kept', {
              step, char: STEPS[index], weight: look.weight, ends: look.ends, full: look.full, strokes: strokes.length,
            });
            // The next step begins on a clear stage; the last step's writing stays for the questions.
            if (step !== STEPS.length) clear();
            break;
          }
          if (m.name === 'Space') {
            clear();
            wiped = true;
            await h.put('brush_clear', {});
            continue;
          }
          if (m.name === 'F') {
            await refull();
          } else {
            // The weight and the ends change no width: the page holds both `g` and `g_full`.
            if (m.name === 'E') look.ends = look.ends === 'thin' ? 'full' : 'thin';
            else look.weight = Number(m.name);
            redraw();
            showFoot();
          }
          await h.put('brush_set', { weight: look.weight, ends: look.ends, full: look.full });
        }
      }
      if (passed) return;
      // The questions, the pad still held, with the free page's writing on the stage.
      h.foot('');
      if (!(await h.padFor('answer'))) return;
      if ((await h.answer('s023_lag', 'Did the ink trail behind your finger?')) === null) return;
      if ((await h.answer('s023_right', 'Is this how the brush should look?')) === null) return;
      await h.answer('s023_seen', 'While the pad was held, before this question appeared, did you see the pointer?');
    } finally {
      live = false;
      offTouch();
      clearInterval(flusher);
      watch.disconnect();
      window.removeEventListener('resize', again);
      const median = (values) => {
        if (!values.length) return 0;
        const sorted = [...values].sort((a, b) => a - b);
        const mid = Math.floor(sorted.length / 2);
        return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
      };
      await h.put('diag', {
        name: 'brush_paint', frames: timing.frames, paint_ms_median: median(timing.paint),
        paint_ms_max: timing.paint_ms_max, redraws: timing.redraws,
        redraw_ms_max: timing.redraw_ms_max, redraw_points_max: timing.redraw_points_max, no_width: timing.no_width,
        // WebKit gives a page no frame while it is not seen (the display off, the screen locked, the window hidden):
        // its points are then drawn at no frame and have no `ink` line.
        visibility: document.visibilityState,
      });
      await h.ink.flush();
      wet.remove();
      h.ink.clear();
      h.foot('');
      h.freeStage();
    }
  },
});
