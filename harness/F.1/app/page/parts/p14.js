// Part 14 (statement 14): slides of two fingers and pinches, with gestures asked for, while the
// cursor is frozen.
'use strict';

F1.register({
  part: 14,
  name: 'Slides and pinches',
  minutes: 2,
  async run(h) {
    await h.setPart(14, 'slide1');
    h.say(`<h1>Part 14: slides and pinches</h1>
      <p>Five slides with two fingers, up or down, and five pinches, opening or closing two fingers. Lift the fingers after each.</p>`);
    await h.proceed('begin');
    await h.invoke('gestures', { on: true });
    if ((await h.holdPad('begin')) === h.PASSED) {
      await h.invoke('gestures', { on: false });
      return;
    }
    // A pass leaves out what is left of the slides, or of the pinches.
    for (const [kind, label] of [['slide', 'Slide two fingers up or down across the trackpad, then lift them'], ['pinch', 'Pinch: open or close two fingers on the trackpad, then lift them']]) {
      for (let i = 1; i <= 5; i += 1) {
        const tag = `${kind}${i}`;
        await h.setPart(14, tag);
        if (!(await h.padFor('go on'))) break;
        h.say(`<h1>${label}</h1><p class="big">${kind} ${i} of 5</p><p class="count">Press Return if nothing seems to happen.</p>`);
        if ((await h.askTouch(tag)) === h.PASSED) break;
        // The gesture is over 1.5 s after its last event (the table's).
        let last = performance.now();
        const off = h.listen((m) => { if (['touch', 'scroll', 'magnify'].includes(m.type)) last = performance.now(); });
        while (performance.now() - last < h.D.gesture_over_ms) await h.sleep(h.D.poll_ms);
        off();
      }
    }
    await h.invoke('gestures', { on: false });
  },
});
