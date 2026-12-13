// Part 8 (statement 8): ink drawn through the channel to the canvas, each point's frame time
// recorded and brought to the application's clock by the shortest of many round trips.
'use strict';

F1.register({
  part: 8,
  name: 'Ink that keeps up',
  minutes: 1,
  async run(h) {
    await h.setPart(8, 'ink');
    h.say(`<h1>Part 8: ink that keeps up</h1>
      <p>Write freely for thirty seconds, fast and slow, and watch whether the ink keeps up with your finger.</p>`);
    await h.proceed('begin');
    const clock = await h.clock();
    h.ink.offset = clock.offset;
    if ((await h.holdPad('begin')) === h.PASSED) return;
    h.ink.clear();
    h.ink.record = true;
    h.ink.enable(true);
    const flusher = setInterval(() => { h.ink.flush(); }, h.D.ink_flush_every_ms);
    await h.countdown(30, (left) => `<h1>Write freely, and watch the ink</h1><p class="big">${left} seconds</p>`, undefined, 'write');
    clearInterval(flusher);
    h.ink.enable(false);
    h.ink.record = false;
    await h.ink.flush();
    await h.releasePad();
    await h.answer('s008_lag', 'Did the ink lag behind your finger?');
  },
});
