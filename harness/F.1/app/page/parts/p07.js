// Part 7 (statement 7): twenty short strokes ending in a hook, with the reader running.
'use strict';

F1.register({
  part: 7,
  name: 'Twenty hooks',
  minutes: 2,
  async run(h) {
    await h.setPart(7, 'hook');
    h.say(`<h1>Part 7: twenty hooks</h1>
      <p>Draw a short stroke down that ends in a small, sharp hook to the left, as at the foot of the character 丁, and lift.</p>`);
    await h.proceed('begin');
    await h.invoke('reader', { on: true });
    if ((await h.holdPad('begin')) === h.PASSED) {
      await h.invoke('reader', { on: false });
      return;
    }
    await h.strokes(20, (i) => `<h1>A short stroke ending in a small hook</h1><p class="count">Hook ${i + 1} of 20</p>`);
    await h.invoke('reader', { on: false });
  },
});
