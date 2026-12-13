// Part 18 (statement 18): the application is killed twice by the signal that cannot be caught,
// once with the ring shown and no touch, once while a stroke is drawn with the reader running.
// The watcher reads the pointer for ten seconds after each kill, and asks its question in the
// terminal at the next start. The page counts down and says what to do before the kill.
'use strict';

F1.register({
  part: 18,
  name: 'The cursor after a kill',
  minutes: 4,
  async run(h) {
    const after = `<p>When the window vanishes, <b>move a finger on the trackpad for ten seconds</b> and watch for the pointer.
      Then start the harness again from the terminal, with the same command: it asks you one question there and goes on.</p>`;
    if (!h.isDone('18/ring')) {
      await h.setPart(18, 'ring');
      h.say(`<h1>Part 18: the cursor after a kill, first run</h1>
        <p>The ring is shown and you hold the pad without touching it. After a count of five the harness kills itself.</p>${after}`);
      await h.proceed('begin');
      h.drawPlaces(h.ringPlaces(), Object.fromEntries(h.RING.map((n) => [n, n])));
      await h.holdPad('begin');
      await h.countdown(5, (left) => `<h1>Do not touch the trackpad</h1><p class="big">The harness is killed in ${left}</p>${after}`, () => !h.mode);
      if (!h.mode) return this.run(h);
      await h.done(18, 'ring');
      await h.invoke('kill', { tag: 'ring' });
      await h.sleep(60000);
      return undefined;
    }
    if (!h.isDone('18/stroke')) {
      await h.setPart(18, 'stroke');
      h.say(`<h1>Part 18: the cursor after a kill, second run</h1>
        <p>You draw one long slow stroke; the harness kills itself while your finger is down and moving.</p>${after}`);
      await h.proceed('begin');
      await h.invoke('reader', { on: true });
      await h.holdPad('begin');
      await h.countdown(3, (left) => `<h1>Get ready to draw a long slow stroke</h1><p class="big">${left}</p>`);
      await h.done(18, 'stroke');
      h.ink.enable(true);
      h.say(`<h1>Now draw a long slow stroke, and keep drawing</h1>${after}`);
      await h.invoke('kill', { tag: 'stroke' });
      await h.sleep(120000);
    }
    return undefined;
  },
});
