// The trial of five seconds, at every start of the application: parking, detaching, hiding
// and their undoing are seen to work on this machine before a part relies on them, and one
// touch shows where the pad's positions start.
'use strict';

F1.register({
  part: 0,
  key: 'trial',
  name: 'The trial of five seconds',
  minutes: 1,
  every_start: true,
  async run(h) {
    await h.setPart(0, 'trial');
    await h.put('mark', { name: 'start' });
    h.clearMarks();
    h.say(`<h1>The trial</h1>
      <p>When you press <kbd>T</kbd>, the pointer jumps to the middle of the window, stops and vanishes.
      After five seconds it comes back by itself.</p>
      <p>While it is gone, touch the trackpad once, near its <b>lower left corner</b>.</p>`);
    let first = null;
    const off = h.listen((m) => { if (m.type === 'touch' && m.phase === 'down' && !first) first = m; });
    if ((await h.holdPad('start the trial')) === h.PASSED) {
      // The first entry of this start is the trial all the same, wherever it comes.
      off();
      h.say(`<h1>The trial was passed</h1>
        <p>The first time you press <kbd>T</kbd> in a part, the pad is held for five seconds only, as in the trial, and the pointer
        comes back by itself. If it does not, take the way out at the top of the screen.</p>`);
      await h.proceed('go on');
      return;
    }
    h.say('<h1>The trial</h1><p class="big">Touch the trackpad once, near its lower left corner.</p>');
    await h.next((m) => m.type === 'mode' && !m.on);
    off();
    if (first) {
      const corner = first.x < 0.5 && first.y < 0.5;
      await h.put('diag', { name: 'trial_touch', x: first.x, y: first.y, lower_left_is_origin: corner ? 1 : 0 });
      h.say(`<h1>The trial is over</h1><p>Your touch arrived at x ${first.x.toFixed(2)}, y ${first.y.toFixed(2)}.
        ${corner ? 'The pad counts from its lower left corner, as expected.' : '<span class="warn">The pad does not count from its lower left corner: tell whoever reads the results.</span>'}</p>`);
    } else {
      await h.put('diag', { name: 'trial_touch', arrived: 0 });
      h.say('<h1>The trial is over</h1><p class="warn">No touch arrived while the pad was held. The parts will show it in their numbers.</p>');
    }
    await h.sleep(2500);
    await h.answer('trial_pointer_ok', 'Did the pointer vanish while the pad was held, and come back after it?');
  },
});
