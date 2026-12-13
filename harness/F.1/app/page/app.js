// The frame of the harness's page: the one channel from the application, the keys it sends
// by name, the text and the stage, the ink, and the helpers every part uses. The page draws and
// asks; the application decides, times and logs. The page cannot turn write mode on: only the
// key T does, read by the application itself.
'use strict';

const F1 = (() => {
  const tauri = window.__TAURI__.core;
  const listeners = new Set();
  const h = { info: null, mode: false, part: 0, tag: '', parts: [], device: null };

  const $ = (id) => document.getElementById(id);
  h.$ = $;
  h.invoke = (cmd, args = {}) => tauri.invoke(cmd, args);
  h.sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  // Messages from the application ------------------------------------------------------
  h.listen = (fn) => { listeners.add(fn); return () => listeners.delete(fn); };
  function dispatch(message) {
    if (message.type === 'mode') showMode(message);
    for (const fn of [...listeners]) {
      try { fn(message); } catch (error) { console.error(error); }
    }
  }
  // Resolves with the first message that `test` accepts, or null after `ms` where given.
  h.next = (test, ms) => new Promise((resolve) => {
    let timer = null;
    const off = h.listen((m) => { if (test(m)) { off(); if (timer) clearTimeout(timer); resolve(m); } });
    if (ms) timer = setTimeout(() => { off(); resolve(null); }, ms);
  });
  // Resolves with the name of the first of `names` pressed, or null after `ms`.
  h.key = (names, ms) => h.next((m) => m.type === 'key' && names.includes(m.name), ms).then((m) => m && m.name);

  // Every key the page hears goes to the application, which pairs it with the key it read
  // itself (part 9); every default action is stopped, as the program will, except with
  // Command held, so that the menu's Command-Q still closes the window.
  for (const kind of ['keydown', 'keyup']) {
    window.addEventListener(kind, (event) => {
      if (!event.metaKey) event.preventDefault();
      if (event.repeat) return;
      h.invoke('heard', { code: event.code || '', down: kind === 'keydown', t: event.timeStamp });
    }, true);
  }

  // Text, foot and mode -------------------------------------------------------------------
  h.say = (html) => { $('text').innerHTML = html; };
  h.foot = (html) => { $('foot').innerHTML = html; };
  function showMode(message) {
    h.mode = !!message.on;
    const mode = $('mode');
    mode.textContent = h.mode ? (message.trial ? 'pad held: trial' : 'pad held') : 'pad free';
    mode.className = 'mode ' + (h.mode ? 'on' : 'off');
  }

  // Parts and the log ---------------------------------------------------------------------
  h.setPart = (part, tag = '') => { h.part = part; h.tag = tag; return h.invoke('set_part', { part, tag }); };
  h.setTag = (tag) => h.setPart(h.part, tag);
  h.put = (kind, fields = {}) => h.invoke('put', { kind, fields });
  // A part finished. A run of part 18 is done by its kill alone, which the application reads.
  h.done = (part) => h.put('done', { part });
  h.register = (part) => { h.parts.push(part); };

  // An owner's answer, Y for yes and N for no, kept in answers.json as 1 or 0.
  h.answer = async (name, question) => {
    h.say(`<h1>A question</h1><p class="big">${question}</p>`);
    h.foot('Press <kbd>Y</kbd> for yes or <kbd>N</kbd> for no.');
    const key = await h.key(['Y', 'N']);
    const value = key === 'Y' ? 1 : 0;
    await h.invoke('answer', { name, value });
    return value;
  };

  // Waits for Return, with the foot saying what it does.
  h.proceed = async (what = 'go on') => {
    h.foot(`Press <kbd>Return</kbd> to ${what}.`);
    await h.key(['Return']);
    h.foot('');
  };

  // Asks for the pad to be held, until it is: the owner presses T.
  h.holdPad = async (what = '') => {
    while (!h.mode) {
      h.foot(`Press <kbd>T</kbd> to hold the pad${what ? ' and ' + what : ''}. The pointer vanishes; <kbd>Escape</kbd> gives it back.`);
      const m = await h.next((x) => (x.type === 'mode' && x.on) || x.type === 'refused');
      if (m.type === 'refused') {
        h.foot(`<span class="warn">Write mode was refused: ${m.why}</span>`);
        await h.sleep(2500);
      }
    }
    h.foot('');
  };
  h.releasePad = async () => { if (h.mode) await h.invoke('leave_write_mode', { cause: 'part_done' }); };

  // The stage: positions on the pad, 0 to 1 from its lower left, are the same spots on it --
  h.stage = () => $('stage').getBoundingClientRect();
  h.toStage = (x, y) => { const r = h.stage(); return [x * r.width, (1 - y) * r.height]; };
  // A rectangle of the stage, in pixels from its top left, as a place on the pad.
  h.padRect = (name, left, top, width, height) => {
    const r = h.stage();
    return { name, x0: left / r.width, x1: (left + width) / r.width, y0: 1 - (top + height) / r.height, y1: 1 - top / r.height };
  };
  h.clearMarks = () => { $('marks').innerHTML = ''; };
  h.mark = (cls, left, top, width, height, label = '') => {
    const div = document.createElement('div');
    div.className = cls;
    Object.assign(div.style, { left: `${left}px`, top: `${top}px`, width: `${width}px`, height: `${height}px` });
    div.textContent = label;
    $('marks').appendChild(div);
    return div;
  };

  // Ink: the pen's strokes drawn as they come, through the channel, on a canvas ------------
  const ink = { on: false, last: new Map(), queue: [], frames: [], record: false, offset: 0 };
  h.ink = ink;
  function sizeCanvas() {
    const canvas = $('ink');
    const r = h.stage();
    canvas.width = Math.round(r.width * devicePixelRatio);
    canvas.height = Math.round(r.height * devicePixelRatio);
  }
  window.addEventListener('resize', sizeCanvas);
  ink.clear = () => { sizeCanvas(); ink.last.clear(); };
  ink.enable = (on) => { ink.on = on; if (!on) ink.last.clear(); };
  function drawFrame(frameTime) {
    if (ink.queue.length) {
      const canvas = $('ink');
      const ctx = canvas.getContext('2d');
      ctx.lineWidth = 3 * devicePixelRatio;
      ctx.lineCap = 'round';
      ctx.strokeStyle = '#1d1d1d';
      for (const p of ink.queue) {
        const [x, y] = h.toStage(p.x, p.y).map((v) => v * devicePixelRatio);
        const prev = ink.last.get(p.stroke);
        ctx.beginPath();
        if (prev) ctx.moveTo(prev[0], prev[1]); else ctx.moveTo(x, y);
        ctx.lineTo(x, y);
        ctx.stroke();
        ink.last.set(p.stroke, [x, y]);
        if (p.phase === 'up' || p.phase === 'cancel') ink.last.delete(p.stroke);
        if (ink.record) ink.frames.push({ stroke: p.stroke, t: p.t, rx: p.rx, frame: frameTime - ink.offset });
      }
      ink.queue = [];
    }
    requestAnimationFrame(drawFrame);
  }
  requestAnimationFrame(drawFrame);
  h.listen((m) => { if (m.type === 'touch' && m.pen && ink.on) ink.queue.push(m); });
  // Sends the frames recorded so far to the application, which logs them as `ink` lines.
  ink.flush = async () => {
    if (!ink.frames.length) return;
    const points = ink.frames;
    ink.frames = [];
    await h.invoke('ink', { points });
  };

  // The page's clock brought to the application's, by the shortest of many round trips -----
  h.clock = async () => {
    let best = null;
    for (let i = 0; i < 40; i += 1) {
      const before = performance.now();
      const app = await h.invoke('now');
      const after = performance.now();
      const trip = after - before;
      if (!best || trip < best.trip) best = { trip, offset: (before + after) / 2 - app };
    }
    await h.put('clock', { offset_ms: best.offset, round_trip_ms: best.trip });
    return best;
  };

  // A touch asked for: resolves with the stroke that answered it, or -1 when the owner pressed
  // Return because nothing arrived.
  h.askTouch = async (tag) => {
    await h.invoke('ask_touch', { tag });
    const m = await h.next((x) => (x.type === 'asked' && x.tag === tag) || (x.type === 'key' && x.name === 'Return'));
    if (m.type === 'asked') return m.stroke;
    const closed = await h.invoke('ask_close', { tag });
    if (closed) return -1;
    // A touch answered at the same moment: its message is on its way.
    const late = await h.next((x) => x.type === 'asked' && x.tag === tag, 1000);
    return late ? late.stroke : -1;
  };

  // Starting -----------------------------------------------------------------------------
  h.boot = async () => {
    const channel = new window.__TAURI__.core.Channel();
    channel.onmessage = dispatch;
    h.info = await h.invoke('hello', { channel });
    sizeCanvas();
    // The way out is in the header of every screen; the application is told it is shown.
    await h.invoke('way_out_shown');
    return h.info;
  };
  h.isDone = (key) => (h.info.done || []).includes(String(key));
  h.markDone = (key) => { h.info.done = [...(h.info.done || []), String(key)]; };

  // Helpers of the parts -----------------------------------------------------------------

  // Waits for `count` strokes of the pen, each ended by its lift, showing `prompt(i)` before
  // the stroke i (from 0). Where write mode ends meanwhile, asks for the pad again.
  h.strokes = async (count, prompt, clearEvery = 5) => {
    ink.enable(true);
    for (let i = 0; i < count; i += 1) {
      if (i % clearEvery === 0) ink.clear();
      h.say(prompt(i));
      for (;;) {
        if (!h.mode) await h.holdPad('go on');
        const m = await h.next((x) => (x.type === 'touch' && x.pen && (x.phase === 'up' || x.phase === 'cancel')) || (x.type === 'mode' && !x.on));
        if (m.type === 'touch') break;
      }
    }
    ink.enable(false);
  };

  // Counts down `seconds`, showing `text(left)` each second; resolves early if `stop()` is true.
  h.countdown = async (seconds, text, stop = () => false) => {
    for (let left = seconds; left > 0; left -= 1) {
      h.say(text(left));
      await h.sleep(1000);
      if (stop()) return;
    }
  };

  // The ring of file 07: the four corners and the four edges of the pad, as the outer cells of
  // a grid of three by three; the middle chooses nothing.
  h.RING = ['NW', 'N', 'NE', 'W', 'E', 'SW', 'S', 'SE'];
  h.ringPlaces = () => {
    const cells = { NW: [0, 0], N: [1, 0], NE: [2, 0], W: [0, 1], E: [2, 1], SW: [0, 2], S: [1, 2], SE: [2, 2] };
    return h.RING.map((name) => {
      const [c, r] = cells[name];
      return { name, x0: c / 3, x1: (c + 1) / 3, y0: 1 - (r + 1) / 3, y1: 1 - r / 3 };
    });
  };

  // Draws places given on the pad as boxes on the stage; gives a map from name to element.
  h.drawPlaces = (places, labels = {}) => {
    h.clearMarks();
    const r = h.stage();
    const boxes = {};
    for (const p of places) {
      boxes[p.name] = h.mark('place', p.x0 * r.width, (1 - p.y1) * r.height, (p.x1 - p.x0) * r.width, (p.y1 - p.y0) * r.height, labels[p.name] || '');
    }
    return boxes;
  };

  // One choice by touch: the layout is sent, the target drawn by `draw(target)`, the page
  // reports it shown after the frame that showed it, and the application decides the choice.
  // `light(place)` draws the light. Resolves with the choice, or null when write mode ended.
  h.chooseOnce = async (layout, target, draw, light) => {
    await h.invoke('choose', { layout, target });
    draw(target);
    await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    await h.invoke('shown');
    const off = h.listen((m) => { if (m.type === 'lit') light(m.place); });
    const m = await h.next((x) => x.type === 'chosen' || (x.type === 'mode' && !x.on));
    off();
    light('');
    return m.type === 'chosen' ? m : null;
  };

  // A run of choices: `count` of them, with a new target each time from `pick(i)`; re-asks for
  // the pad where write mode ends. Shows `prompt(i)`.
  h.choices = async (count, layout, pick, draw, light, prompt) => {
    let right = 0;
    for (let i = 0; i < count;) {
      if (!h.mode) await h.holdPad('go on');
      h.say(prompt(i, right));
      const target = pick(i);
      const choice = await h.chooseOnce(layout, target, draw, light);
      if (!choice) continue;
      if (choice.chosen === choice.target) right += 1;
      i += 1;
      await h.sleep(250);
    }
    await h.invoke('choose_end');
    return right;
  };

  h.pickOther = (names) => {
    let last = null;
    return () => {
      let next;
      do { next = names[Math.floor(Math.random() * names.length)]; } while (names.length > 1 && next === last);
      last = next;
      return next;
    };
  };

  h.deviceMm = async () => h.invoke('device');
  // The trackpad's size in mm, asking for one touch where no touch has given it yet.
  h.needDevice = async () => {
    let mm = await h.deviceMm();
    while (!mm) {
      h.say('<h1>Touch the trackpad once</h1><p>So that the harness knows its size.</p>');
      await h.next((m) => m.type === 'touch');
      mm = await h.deviceMm();
    }
    return mm;
  };

  return h;
})();
