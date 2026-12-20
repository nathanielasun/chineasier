// Part 15 (statement 15): ten minutes without leaving write mode, the page asking in turn for a
// choice on the ring, a character written (with the reader running), a key, and a wait of the
// length a spoken answer takes. The pointer is read once a second. The question is asked while
// the pad is still held, in words that say so (W7 of the build's fifth round), and the sight key
// is read throughout.
'use strict';

F1.register({
  part: 15,
  name: 'Ten minutes held',
  minutes: 11,
  async run(h) {
    // Ten minutes, and the longest wait for one prompt, as the table has them.
    const LOOP = h.D.loop_ms;
    const LIMIT = h.D.prompt_limit_ms;
    await h.setPart(15, 'loop');
    h.say(`<h1>Part 15: ten minutes held</h1>
      <p>For ten minutes the page asks, in turn: a place of the ring, a character written, a key, and a short wait. Answer each as it comes.
      Do not press Escape unless you must.</p>`);
    await h.proceed('begin');
    if ((await h.holdPad('begin')) === h.PASSED) return;
    h.sightKey(true);
    await h.invoke('readings', { every: h.D.readings_every_ms, total: 0 });
    await h.put('mark', { name: 'begin' });
    const start = performance.now();
    const places = h.ringPlaces();
    const pick = h.pickOther(h.RING);
    const prompt = async (answered) => h.put('ask', { tag: 'prompt', stroke: -1, answered: answered ? 1 : 0 });
    const timeLeft = () => Math.max(0, Math.ceil((LOOP - (performance.now() - start)) / 60000));
    let step = 0;
    // A pass of any wait ends the ten minutes there, and the `end` mark is written then.
    while (performance.now() - start < LOOP) {
      if (!(await h.padFor('go on'))) break;
      const head = `<p class="count">About ${timeLeft()} minutes left.</p>`;
      const kind = step % 4;
      step += 1;
      if (kind === 0) {
        let boxes = {};
        const target = pick();
        h.say(`<h1>Choose the marked place</h1>${head}`);
        const choice = await h.chooseOnce({ places }, target, (t) => { boxes = h.drawPlaces(places); boxes[t].classList.add('target'); },
          (p) => { for (const [n, b] of Object.entries(boxes)) b.classList.toggle('lit', n === p); }, 'ten_minutes', LIMIT);
        await h.invoke('choose_end');
        h.clearMarks();
        if (choice === h.PASSED) break;
        await prompt(!!choice);
      } else if (kind === 1) {
        await h.invoke('reader', { on: true });
        h.ink.clear();
        h.ink.enable(true);
        h.say(`<h1>Write a character of several strokes, such as 永</h1><p class="count">The page goes on two seconds after your last stroke.</p>${head}`);
        let strokes = 0;
        let last = 0;
        const off = h.listen((m) => { if (m.type === 'touch' && m.pen) { last = performance.now(); if (m.phase === 'up') strokes += 1; } });
        const began = performance.now();
        const pass = h.passable('ten_minutes');
        h.asks('ten_minutes', { write: true });
        while (!pass.passed && performance.now() - began < LIMIT && !(strokes >= 2 && performance.now() - last > h.D.character_done_ms)) await h.sleep(h.D.poll_ms);
        pass.stop();
        off();
        h.ink.enable(false);
        await h.invoke('reader', { on: false });
        if (pass.passed) break;
        await prompt(strokes >= 2);
      } else if (kind === 2) {
        h.say(`<h1>Press the Space bar</h1>${head}`);
        const key = await h.key(['Space'], LIMIT, 'ten_minutes');
        if (key === h.PASSED) break;
        await prompt(!!key);
      } else {
        await h.countdown(5, (left) => `<h1>Wait, as for a spoken answer</h1><p class="big">${left}</p>${head}`);
        await prompt(true);
      }
    }
    await h.put('mark', { name: 'end' });
    await h.invoke('readings_stop');
    await h.answer('s015_seen', h.SEEN_QUESTION);
    await h.releasePad();
    h.sightKey(false);
  },
});
