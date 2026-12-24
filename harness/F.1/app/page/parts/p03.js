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
    // Whether the pen is on the pad, by its touches; none after an entry or an end of write mode,
    // where the application forgets every touch (W10 of the build's fifth round).
    let penDown = false;
    const off = h.listen((m) => {
      if (m.type === 'touch' && m.pen) penDown = m.phase === 'down' || m.phase === 'move';
      else if (m.type === 'mode') penDown = false;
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
    // At the tenth release the finger is still on the pad: the part waits for the pen's lift, or
    // for a moment of the table, whichever comes first, before it ends and the pad is given back,
    // so that the tenth stroke's last samples and its lift are inside write mode (Y4 of the fifth
    // round's last pass). The pen's state is read and the wait set up in one turn of the page, so
    // no lift falls between them. The wait has no name, so P passes nothing here; an end of write
    // mode ends it, and the part ends as before. A pass or an end of write mode before the tenth
    // release is not this path.
    if (clicks >= 10 && penDown) {
      await h.next((x) => (x.type === 'touch' && x.pen && (x.phase === 'up' || x.phase === 'cancel')) || (x.type === 'mode' && !x.on), h.D.click_lift_ms);
    }
    off();
  },
});
