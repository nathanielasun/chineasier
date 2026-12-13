// Part 18 (statement 18): the application is killed twice by the signal that cannot be caught,
// once with the ring shown and no touch, once while a stroke is drawn with the reader running.
// The watcher reads the pointer for ten seconds after each kill, and asks its question in the
// terminal at the next start. The page counts down and says what to do before the kill.
//
// A run counts as done from the `planned_kill` event that its kill writes, which the
// application reads at the next start; the page marks no run done itself. A kill that still
// waits for its stroke is disarmed when the run is left (R11 of the build's repair). A pass
// leaves out the run in hand, with no kill (R2); the key P also disarms a waiting kill in the
// application itself.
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
      if ((await h.holdPad('begin')) === true) {
        await h.countdown(5, (left) => `<h1>Do not touch the trackpad</h1><p class="big">The harness is killed in ${left}</p>${after}`, () => !h.mode);
        if (!h.mode) return this.run(h);
        await h.invoke('kill', { tag: 'ring' });
        await h.sleep(h.D.kill_wait_ms);
        return undefined;
      }
      h.clearMarks();
    }
    if (!h.isDone('18/stroke')) {
      for (;;) {
        await h.setPart(18, 'stroke');
        h.say(`<h1>Part 18: the cursor after a kill, second run</h1>
          <p>You draw one long slow stroke; the harness kills itself while your finger is down and moving.</p>${after}`);
        await h.proceed('begin');
        await h.invoke('reader', { on: true });
        if ((await h.holdPad('begin')) === h.PASSED) {
          await h.invoke('reader', { on: false });
          return undefined;
        }
        await h.countdown(3, (left) => `<h1>Get ready to draw a long slow stroke</h1><p class="big">${left}</p>`);
        h.ink.enable(true);
        h.say(`<h1>Now draw a long slow stroke, and keep drawing</h1>${after}`);
        await h.invoke('kill', { tag: 'stroke' });
        const waited = await h.next(() => false, h.D.kill_stroke_ms, 'kill_stroke');
        h.ink.enable(false);
        await h.invoke('kill_disarm', { cause: waited === h.PASSED ? 'passed' : 'no_stroke' });
        await h.invoke('reader', { on: false });
        await h.releasePad();
        if (waited === h.PASSED) return undefined;
        // No stroke made the kill in two minutes: the kill is disarmed and the run begun again.
        h.say('<h1>No stroke arrived</h1><p>The harness was not killed, since no stroke of the pen arrived in two minutes. The run begins again.</p>');
        await h.sleep(h.D.no_stroke_pause_ms);
      }
    }
    return undefined;
  },
});
