// Part 10 (statement 10): ten touches at each of the eight places of the ring, against the
// rim of the pad, found by feel; then five a finger's width inward.
'use strict';

F1.register({
  part: 10,
  name: 'Corners and edges',
  minutes: 6,
  async run(h) {
    const where = {
      NW: 'the top left corner', N: 'the middle of the top edge', NE: 'the top right corner', E: 'the middle of the right edge',
      SE: 'the bottom right corner', S: 'the middle of the bottom edge', SW: 'the bottom left corner', W: 'the middle of the left edge',
    };
    await h.setPart(10, 'NW/rim');
    h.say(`<h1>Part 10: corners and edges</h1>
      <p>At each corner and edge of the trackpad: ten touches against its rim, found by feel without looking at your hand,
      then five a finger's width inward. Touch and lift each time.</p>`);
    await h.proceed('begin');
    if ((await h.holdPad('begin')) === h.PASSED) return;
    // A pass leaves out what is left of the touches of one place and one kind.
    for (const place of ['NW', 'N', 'NE', 'E', 'SE', 'S', 'SW', 'W']) {
      for (const [kind, count, how] of [['rim', 10, 'against the rim'], ['inward', 5, "a finger's width inward"]]) {
        const tag = `${place}/${kind}`;
        await h.setPart(10, tag);
        for (let i = 0; i < count; i += 1) {
          if (!(await h.padFor('go on'))) break;
          h.say(`<h1>Touch ${where[place]} of the trackpad, ${how}</h1><p class="big">${count - i} left</p>
            <p class="count">Do not look at your hand. If a touch is not counted, press Return and touch again.</p>`);
          if ((await h.askTouch(tag)) === h.PASSED) break;
          await h.sleep(h.D.between_touches_ms);
        }
      }
    }
  },
});
