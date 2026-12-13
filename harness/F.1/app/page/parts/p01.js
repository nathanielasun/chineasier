// Part 1 (statements 1 to 4, and 7): thirty strokes at each of three forces, slow and fast
// mixed, with the reader of the private framework running.
'use strict';

F1.register({
  part: 1,
  name: 'Strokes at three forces',
  minutes: 8,
  async run(h) {
    const sets = [
      ['light', 'lightly, as a brush that barely touches'],
      ['normal', 'as you would write'],
      ['firm', 'firmly, pressing down'],
    ];
    await h.setPart(1, 'light');
    h.say(`<h1>Part 1: strokes at three forces</h1>
      <p>You will draw ninety strokes on the trackpad: thirty light, thirty as you write, thirty firm.
      Each asks for a slow or a fast stroke. Lift the finger after each one. Do not click.</p>`);
    await h.proceed('begin');
    await h.invoke('reader', { on: true });
    // A pass of the first hold leaves out the part; a pass within a set, the rest of that set.
    if ((await h.holdPad('begin')) === h.PASSED) {
      await h.invoke('reader', { on: false });
      return;
    }
    for (const [tag, how] of sets) {
      await h.setPart(1, tag);
      await h.strokes(30, (i) => `<h1>Draw ${how}</h1>
        <p class="big">${i % 2 === 0 ? 'A slow stroke' : 'A fast stroke'}</p>
        <p class="count">Stroke ${i + 1} of 30 (${tag})</p>`);
    }
    await h.invoke('reader', { on: false });
  },
});
