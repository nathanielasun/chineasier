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
    if ((await h.holdPad('begin')) === h.PASSED) return;
    // A click is counted at its release, the mouse-up after a mouse-down, so that the part ends
    // at the tenth release and the tenth stroke is whole and inside write mode (X4 of the build's
    // fifth round); it ended at the tenth mouse-down, with the finger still pressing.
    let clicks = 0;
    let pressed = false;
    const off = h.listen((m) => {
      if (m.type !== 'click') return;
      if (m.edge === 'down') pressed = true;
      else if (m.edge === 'up' && pressed) {
        pressed = false;
        clicks += 1;
      }
    });
    const released = (x) => x.type === 'click' && x.edge === 'up';
    while (clicks < 10) {
      // The count is shown as each click comes (W3 of the build's fifth round): the screen no
      // longer sends the owner to P, which costs the part its verdict.
      h.say(`<h1>Click the trackpad</h1><p class="big">${10 - clicks} left</p>
        <p class="count">${clicks} of 10 clicks counted.</p>`);
      const m = await h.next((x) => released(x) || (x.type === 'mode' && !x.on), 0, 'clicks');
      if (m === h.PASSED) break;
      if (m.type === 'mode' && !(await h.padFor('go on'))) break;
    }
    off();
  },
});
