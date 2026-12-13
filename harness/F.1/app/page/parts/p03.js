// Part 3 (statement 3): ten clicks of the pad, to see the pad's pressure with a click.
'use strict';

F1.register({
  part: 3,
  name: 'Ten clicks',
  minutes: 1,
  async run(h) {
    await h.setPart(3, 'click');
    h.say('<h1>Part 3: ten clicks</h1><p>Press the trackpad down until it clicks, and let go. Ten times, one finger.</p>');
    await h.proceed('begin');
    await h.holdPad('begin');
    let clicks = 0;
    const off = h.listen((m) => { if (m.type === 'click') clicks += 1; });
    while (clicks < 10) {
      h.say(`<h1>Click the trackpad</h1><p class="big">${10 - clicks} left</p>
        <p class="count">If the clicks are not counted, click ten times anyway and press Return.</p>`);
      const m = await h.next((x) => x.type === 'click' || (x.type === 'key' && x.name === 'Return') || (x.type === 'mode' && !x.on));
      if (m.type === 'key') break;
      if (m.type === 'mode') await h.holdPad('go on');
    }
    off();
  },
});
