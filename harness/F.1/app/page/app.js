// The frame of the harness's page: the one channel from the application, the keys it sends
// by name, the text and the stage, the ink, and the helpers every part uses. The page draws and
// asks; the application decides, times and logs. The page cannot turn write mode on: only the
// key T does, read by the application itself.
'use strict';

const F1 = (() => {
  const tauri = window.__TAURI__.core;
  const listeners = new Set();
  const h = { info: null, mode: false, part: 0, tag: '', parts: [], device: null };
  // Every wait of the page, in ms, from the one table that the application shares with it
  // (durations.rs), given by `hello`: the owner's times, or a rehearsal's short ones.
  h.D = null;

  const $ = (id) => document.getElementById(id);
  h.$ = $;
  h.invoke = (cmd, args = {}) => tauri.invoke(cmd, args);
  h.sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  // A fault of the page is written to the log as a `diag` line, `page_error`, so that it is
  // seen: nothing else shows it, in the owner's session or in a rehearsal.
  const fault = (what, error) => {
    const text = String((error && (error.stack || error.message)) || error);
    tauri.invoke('put', { kind: 'diag', fields: { name: 'page_error', what, error: text } }).catch(() => {});
  };
  window.addEventListener('error', (event) => fault('error', event.error || event.message));
  window.addEventListener('unhandledrejection', (event) => fault('rejection', event.reason));

  // Messages from the application ------------------------------------------------------
  h.listen = (fn) => { listeners.add(fn); return () => listeners.delete(fn); };
  function dispatch(message) {
    if (message.type === 'mode') showMode(message);
    for (const fn of [...listeners]) {
      try { fn(message); } catch (error) { console.error(error); fault('listener', error); }
    }
  }
  // The key that passes a wait (R2 of the build's repair): P, read by the application by its
  // place on the keyboard like the other keys of the harness, used for nothing else, and sent
  // here as the key `Pass`. Every wait that does not end by itself within seconds may be
  // passed, and shows the key in the foot while it waits. Its use is written as a `note` line
  // that names the wait; what is left of the step in hand (a set of strokes, a run of choices,
  // a place's touches, a run of part 18) is left out, the part goes on, and nothing is made up
  // for what the wait would have given. One press passes the innermost wait alone.
  h.PASSED = Object.freeze({ type: 'passed' });
  const passing = [];
  // The foot says what a pass of the innermost wait costs (U3 of the build's third repair): the
  // verdict of the things checked from the part, but for `proceed`, the wait for Return alone,
  // whose pass goes on as Return does and costs nothing (S1 of the build's second repair).
  function showPass() {
    const top = passing[passing.length - 1];
    $('pass').hidden = !top || top.wait === 'proceed';
    $('pass-free').hidden = !top || top.wait !== 'proceed';
  }
  h.passable = (wait) => {
    const watch = { wait, passed: false };
    watch.promise = new Promise((resolve) => { watch.resolve = resolve; });
    watch.stop = () => {
      const index = passing.indexOf(watch);
      if (index >= 0) passing.splice(index, 1);
      showPass();
    };
    passing.push(watch);
    showPass();
    return watch;
  };
  h.listen((m) => {
    if (m.type !== 'key' || m.name !== 'Pass') return;
    const watch = passing[passing.length - 1];
    if (!watch || watch.passed) return;
    watch.passed = true;
    watch.stop();
    h.put('note', { wait: watch.wait });
    watch.resolve(h.PASSED);
  });

  // In a rehearsal, the page tells the application's player what it waits for that a hand, the
  // keyboard or the system would give: the wait's name, as for the key P, and what the player
  // needs to give it rightly (`detail`). The player plays it into the paths the owner's hand
  // takes. In the owner's session nothing is sent.
  h.asks = (wait, detail = {}) => (h.info && h.info.rehearsal ? h.invoke('asks', { wait, detail }) : Promise.resolve());

  // Resolves with the first message that `test` accepts; with null after `ms` where it is
  // given; and, where `wait` names the wait, with h.PASSED when the owner passes it. A rehearsal's
  // player is told of a named wait, with `detail`, once the page listens.
  h.next = (test, ms, wait, detail) => new Promise((resolve) => {
    let timer = null;
    let over = false;
    const watch = wait ? h.passable(wait) : null;
    const finish = (value) => {
      if (over) return;
      over = true;
      off();
      if (timer) clearTimeout(timer);
      if (watch) watch.stop();
      resolve(value);
    };
    const off = h.listen((m) => { if (test(m)) finish(m); });
    if (watch) watch.promise.then(finish);
    if (ms) timer = setTimeout(() => finish(null), ms);
    if (wait) h.asks(wait, detail);
  });
  // Resolves with the name of the first of `names` pressed; null after `ms`; h.PASSED where
  // `wait` names a wait that the owner passed.
  h.key = (names, ms, wait) => h.next((m) => m.type === 'key' && names.includes(m.name), ms, wait, { keys: names })
    .then((m) => (m === h.PASSED ? m : m && m.name));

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
  // What the page asks, in its words: the heading of the screen, and its large line where it has
  // one. The application keeps it for the line of a sighting (W7 of the build's fifth round).
  let asked = '';
  h.say = (html) => {
    $('text').innerHTML = html;
    const head = $('text').querySelector('h1');
    const big = $('text').querySelector('.big');
    const words = [head, big].filter(Boolean).map((e) => e.textContent.replace(/\s+/g, ' ').trim()).join(': ').slice(0, 200);
    if (words !== asked) {
      asked = words;
      h.invoke('asking', { text: words }).catch(() => {});
    }
  };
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

  // The sight key, V (W7 of the build's fifth round): while the pad is held in parts 6, 15 and
  // 16, the owner presses it whenever the pointer is seen; it costs nothing. The foot names it
  // while a part shows it, and counts what the application noted.
  let sightings = 0;
  h.sightKey = (on) => {
    sightings = 0;
    $('sight').hidden = !on;
    $('sight-count').textContent = '';
  };
  h.listen((m) => {
    if (m.type !== 'sighted') return;
    sightings += 1;
    $('sight-count').textContent = ` Noted: ${sightings}.`;
  });

  // The question of parts 15 and 16, asked while the pad is still held (W7).
  h.SEEN_QUESTION = 'While the pad was held, before this question appeared, did you see the pointer?';

  // An owner's answer, Y for yes and N for no, kept in answers.json as 1 or 0, and a `question`
  // line written when it is asked. Resolves with the value, or with null where the owner passed
  // the question, which then has no answer.
  h.answer = async (name, question) => {
    h.say(`<h1>A question</h1><p class="big">${question}</p>`);
    await h.put('question', { name, text: question });
    h.foot('Press <kbd>Y</kbd> for yes or <kbd>N</kbd> for no.');
    const key = await h.key(['Y', 'N'], 0, `answer:${name}`);
    h.foot('');
    if (key === h.PASSED) return null;
    const value = key === 'Y' ? 1 : 0;
    await h.invoke('answer', { name, value });
    return value;
  };

  // Waits for Return, with the foot saying what it does. A pass goes on as Return does.
  h.proceed = async (what = 'go on') => {
    h.foot(`Press <kbd>Return</kbd> to ${what}.`);
    await h.key(['Return'], 0, 'proceed');
    h.foot('');
  };

  // Asks for the pad to be held, until it is: the owner presses T. Resolves with true once it
  // is held, or with h.PASSED where the owner passed the wait; the step that needed the pad is
  // then left out. The words say to press T once and let go (W4 of the build's fifth round): in
  // the first sitting T was held down through a whole part.
  h.holdPad = async (what = '') => {
    while (!h.mode) {
      h.foot(`${what ? `To ${what}, hold the pad. ` : ''}Press <kbd>T</kbd> once and let go: the pad is then held. The pointer vanishes; <kbd>Escape</kbd> gives it back.`);
      const m = await h.next((x) => (x.type === 'mode' && x.on) || x.type === 'refused', 0, 'hold');
      if (m === h.PASSED) {
        h.foot('');
        return h.PASSED;
      }
      if (m.type === 'refused') {
        h.foot(`<span class="warn">Write mode was refused: ${m.why}</span>`);
        await h.sleep(h.D.refused_pause_ms);
      }
    }
    h.foot('');
    return true;
  };
  // Whether the pad is held for a step: true where it is held already or the owner takes it.
  h.padFor = async (what) => h.mode || (await h.holdPad(what)) === true;
  h.releasePad = async (cause = 'part_done') => { if (h.mode) await h.invoke('leave_write_mode', { cause }); };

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
  h.measureClock = async () => {
    let best = null;
    for (let i = 0; i < 40; i += 1) {
      const before = performance.now();
      const app = await h.invoke('now');
      const after = performance.now();
      const trip = after - before;
      if (!best || trip < best.trip) best = { trip, offset: (before + after) / 2 - app };
    }
    return best;
  };
  // The same, written to the log as a `clock` line (part 8).
  h.clock = async () => {
    const best = await h.measureClock();
    await h.put('clock', { offset_ms: best.offset, round_trip_ms: best.trip });
    return best;
  };

  // A touch asked for: resolves with the stroke that answered it, with -1 when the owner pressed
  // Return because nothing arrived (an `ask` line with the stroke -1), or with h.PASSED where
  // the owner passed the wait, which closes the ask with no line, since no touch was missed.
  h.askTouch = async (tag, wait = 'touch') => {
    await h.invoke('ask_touch', { tag });
    const m = await h.next((x) => (x.type === 'asked' && x.tag === tag) || (x.type === 'key' && x.name === 'Return'), 0, wait, { tag });
    if (m === h.PASSED) {
      await h.invoke('ask_close', { tag, passed: true });
      return h.PASSED;
    }
    if (m.type === 'asked') return m.stroke;
    const closed = await h.invoke('ask_close', { tag, passed: false });
    if (closed) return -1;
    // A touch answered at the same moment: its message is on its way.
    const late = await h.next((x) => x.type === 'asked' && x.tag === tag, h.D.late_touch_ms);
    return late ? late.stroke : -1;
  };

  // Starting -----------------------------------------------------------------------------
  h.boot = async () => {
    const channel = new window.__TAURI__.core.Channel();
    channel.onmessage = dispatch;
    h.info = await h.invoke('hello', { channel });
    h.D = h.info.durations;
    sizeCanvas();
    // The way out is in the header of every screen; the application is told it is shown.
    await h.invoke('way_out_shown');
    return h.info;
  };
  h.isDone = (key) => (h.info.done || []).includes(String(key));
  h.markDone = (key) => { h.info.done = [...(h.info.done || []), String(key)]; };

  // Helpers of the parts -----------------------------------------------------------------

  // Waits for `count` strokes of the pen, each ended by its lift, showing `prompt(i)` before
  // the stroke i (from 0). Where write mode ends meanwhile, asks for the pad again. Resolves
  // with true, or with h.PASSED where the owner passed a wait, which leaves out the strokes
  // that are left.
  h.strokes = async (count, prompt, clearEvery = 5) => {
    ink.enable(true);
    try {
      for (let i = 0; i < count; i += 1) {
        if (i % clearEvery === 0) ink.clear();
        h.say(prompt(i));
        for (;;) {
          if (!(await h.padFor('go on'))) return h.PASSED;
          const m = await h.next((x) => (x.type === 'touch' && x.pen && (x.phase === 'up' || x.phase === 'cancel')) || (x.type === 'mode' && !x.on), 0, 'strokes', { index: i });
          if (m === h.PASSED) return h.PASSED;
          if (m.type === 'touch') break;
        }
      }
      return true;
    } finally {
      ink.enable(false);
    }
  };

  // Counts down `seconds`, showing `text(left)` each second (a step of the table); resolves early
  // if `stop()` is true. `doing` names what the owner does meanwhile, for a rehearsal's player.
  h.countdown = async (seconds, text, stop = () => false, doing = '') => {
    if (doing) h.asks('countdown', { doing, ms: seconds * h.D.countdown_step_ms });
    for (let left = seconds; left > 0; left -= 1) {
      h.say(text(left));
      await h.sleep(h.D.countdown_step_ms);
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

  // The step of a choice by touch, as file 07 section 4.3 has it (W6 of the build's fifth round):
  // every choice of parts 11 to 13 shows it, and each part's first screen says why.
  h.SLIDE = 'Touch the pad and keep the finger down. Slide until the light is on the mark. Then lift.';
  h.SLIDE_WHY = 'The first touch need not be on the mark: the light shows where the finger is, and the place lit when you lift is the one chosen.';

  // A light painted: `light(place)` draws it, and once the frame that shows it has come, the page
  // writes a `light` line with the place and that frame's time on the application's clock, so
  // that a later reader knows a light was on the screen (W6). A line for each change of the
  // place lit; none for the light put out.
  const painted = { place: '', offset: null };
  h.paintLight = (light, place) => {
    light(place);
    if (place === painted.place) return;
    painted.place = place;
    if (!place || painted.offset === null) return;
    requestAnimationFrame((frame) => { h.put('light', { place, frame: frame - painted.offset }); });
  };
  h.lightClock = async () => { if (painted.offset === null) painted.offset = (await h.measureClock()).offset; };

  // One choice by touch: the layout is sent, the target drawn by `draw(target)`, the page
  // reports it shown after the frame that showed it, and the application decides the choice.
  // `light(place)` draws the light. After the lift the place chosen stays lit, beside the mark,
  // until the caller puts it out (W6): no word of right or wrong is shown. Resolves with the
  // choice, with null when write mode ended or after `ms` where it is given, or with h.PASSED
  // where the owner passed the wait.
  //
  // A finger already down when the target is reported, or set down under 300 ms after, makes no
  // choice and gets no light; the application says so (`early`), and the line under the stage
  // says it was too soon while that finger stays down (X6 of the build's fifth round). The
  // listener is there before the report, since the report itself may find a finger down.
  h.chooseOnce = async (layout, target, draw, light, wait = 'choice', ms = 0) => {
    await h.lightClock();
    await h.invoke('choose', { layout, target });
    draw(target);
    painted.place = '';
    await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    let soon = null;
    const offSoon = h.listen((m) => {
      if (m.type === 'early') {
        soon = m.stroke;
        $('soon').classList.add('on');
      } else if (m.type === 'touch' && m.stroke === soon && (m.phase === 'up' || m.phase === 'cancel')) {
        soon = null;
        $('soon').classList.remove('on');
      }
    });
    await h.invoke('shown');
    const off = h.listen((m) => { if (m.type === 'lit') h.paintLight(light, m.place); });
    const m = await h.next((x) => x.type === 'chosen' || (x.type === 'mode' && !x.on), ms, wait, { choose: true });
    off();
    offSoon();
    $('soon').classList.remove('on');
    h.paintLight(light, m && m !== h.PASSED && m.type === 'chosen' ? (m.chosen || '') : '');
    if (m === h.PASSED) return h.PASSED;
    return m && m.type === 'chosen' ? m : null;
  };

  // For a while after a change of the window in part 16, the pointer read at every frame of the
  // page, under the change's tag (W7 of the build's fifth round).
  h.readEachFrame = (tag, ms) => new Promise((resolve) => {
    const began = performance.now();
    const step = () => {
      if (performance.now() - began >= ms) {
        resolve();
        return;
      }
      h.invoke('frame_reading', { tag }).catch(() => {});
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  });

  // The window set to a kind (`least`, `normal`, `full`), and the page given time to settle. A
  // size asked for at full screen is set by the application once the window has left it (W7 of
  // the build's fifth round), and it says when the window is as asked; the page waits for that,
  // for a time of the table at most.
  h.setWindow = async (kind) => {
    const set = h.next((m) => m.type === 'window_set' && m.kind === kind, h.D.settled_wait_ms);
    await h.invoke('set_window', { kind });
    await set;
    await h.sleep(h.D.window_settle_ms);
  };

  // The stage given the trackpad's proportions, as large as the window allows (parts 11 to 13,
  // W6), and given back. The line under the stage that says a touch was too soon has its place
  // kept meanwhile, unseen, so that the stage keeps its size when it shows (X6).
  //
  // The room is measured as the choices will have it, not reckoned from a fixed height of the
  // text (X7 of the build's fifth round: part 11's stage lay over the foot): `html`, the text of
  // the first choice, is said; the foot shows its line of the pass, as it does while a choice
  // waits; and the stage, free, fills what is left, which is read. The stage is then as large as
  // that room at the pad's proportions, and keeps that size through the choices, where their
  // `layout` lines read it.
  h.padStage = async (mm, html = null) => {
    const stage = $('stage');
    $('soon').hidden = false;
    if (html !== null) h.say(html);
    $('pass').hidden = false;
    $('pass-free').hidden = true;
    Object.assign(stage.style, { flex: '', width: '', height: '', alignSelf: '' });
    const room = stage.getBoundingClientRect();
    showPass();
    const ratio = mm[0] / mm[1];
    const width = Math.max(0, Math.min(room.width, room.height * ratio));
    Object.assign(stage.style, { flex: 'none', width: `${width}px`, height: `${width / ratio}px`, alignSelf: 'center' });
    sizeCanvas();
    await h.sleep(h.D.stage_settle_ms);
  };
  h.freeStage = () => {
    $('soon').hidden = true;
    Object.assign($('stage').style, { flex: '', width: '', height: '', alignSelf: '' });
    sizeCanvas();
  };

  // The `layout` line of a block of choices (W6): the numbers the part knows (`fields`) and the
  // stage's size as it is, written when the first target of the block is shown and again
  // whenever the stage's size changes while the block runs.
  const layoutLine = (fields) => {
    const r = h.stage();
    return h.put('layout', { ...fields, stage_width_pt: r.width, stage_height_pt: r.height });
  };

  // A run of choices: `count` of them, with a new target each time from `pick(i)`; re-asks for
  // the pad where write mode ends. Shows `prompt(i)`. A pass leaves out the choices that are
  // left. Where `fields` is given, the block writes its `layout` lines. After each choice the
  // place chosen stays lit for the pause before the next target.
  h.choices = async (count, layout, pick, draw, light, prompt, fields = null) => {
    let right = 0;
    let size = null;
    const watch = fields ? new ResizeObserver(() => {
      const r = h.stage();
      if (size && (r.width !== size[0] || r.height !== size[1])) {
        size = [r.width, r.height];
        layoutLine(fields);
      }
    }) : null;
    try {
      for (let i = 0; i < count;) {
        if (!(await h.padFor('go on'))) break;
        h.say(prompt(i, right));
        const target = pick(i);
        if (fields && !size) {
          const r = h.stage();
          size = [r.width, r.height];
          await layoutLine(fields);
          watch.observe($('stage'));
        }
        const choice = await h.chooseOnce(layout, target, draw, light, 'choices');
        if (choice === h.PASSED) break;
        if (!choice) continue;
        if (choice.chosen === choice.target) right += 1;
        i += 1;
        await h.sleep(h.D.between_choices_ms);
        h.paintLight(light, '');
      }
    } finally {
      if (watch) watch.disconnect();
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
  // The trackpad's size in mm, asking for one touch where no touch has given it yet. Resolves
  // with null where the owner passed the wait.
  h.needDevice = async () => {
    let mm = await h.deviceMm();
    while (!mm) {
      h.say('<h1>Touch the trackpad once</h1><p>So that the harness knows its size.</p>');
      if ((await h.next((m) => m.type === 'touch', 0, 'device')) === h.PASSED) return null;
      mm = await h.deviceMm();
    }
    return mm;
  };

  return h;
})();
