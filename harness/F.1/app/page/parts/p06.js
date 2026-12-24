// Part 6 (statement 6): touches before and after a switch to another application and back by
// keyboard; the pointer read once a second throughout.
'use strict';

F1.register({
  part: 6,
  name: 'Touches with the pointer frozen',
  minutes: 3,
  async run(h) {
    await h.setPart(6, 'before');
    h.say(`<h1>Part 6: touches with the pointer frozen</h1>
      <p>Draw anything for thirty seconds. Then switch to another application with <kbd>Command</kbd>-<kbd>Tab</kbd>,
      move the pointer there with your finger for a few seconds, and come back with <kbd>Command</kbd>-<kbd>Tab</kbd>.
      Then draw for thirty seconds more.</p>`);
    await h.proceed('begin');
    // A pass of the first hold leaves out the part. The readings begin once the pad is held, so
    // that the readings with the pad free begin at the parked middle and not where the pointer
    // lay before T (R4 of the build's repair).
    if ((await h.holdPad('begin')) === h.PASSED) return;
    h.sightKey(true);
    await h.invoke('readings', { every: h.D.readings_every_ms, total: 0 });
    h.ink.enable(true);
    await h.countdown(30, (left) => `<h1>Draw anything</h1><p class="big">${left} seconds</p>`, undefined, 'draw');
    h.ink.enable(false);
    h.say(`<h1>Now press <kbd>Command</kbd>-<kbd>Tab</kbd> to another application</h1>
      <p>Move the pointer there with your finger for a few seconds, then come back here with <kbd>Command</kbd>-<kbd>Tab</kbd>.</p>`);
    const away = await h.next((m) => m.type === 'focus' && !m.on, 0, 'focus_away');
    if (away !== h.PASSED) await h.next((m) => m.type === 'focus' && m.on, 0, 'focus_back');
    await h.setPart(6, 'after');
    if ((await h.holdPad('draw again')) === true) {
      h.ink.enable(true);
      await h.countdown(30, (left) => `<h1>Draw anything</h1><p class="big">${left} seconds</p>`, undefined, 'draw');
      h.ink.enable(false);
    }
    await h.invoke('readings_stop');
    await h.releasePad();
    h.sightKey(false);
    await h.answer('s006_seen', 'Did you see the pointer at any moment while the pad was held?');
  },
});
