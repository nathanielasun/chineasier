// The trial of five seconds, at every start of the application: parking, detaching, hiding
// and their undoing are seen to work on this machine before a part relies on them, and one
// touch shows where the pad's positions start.
//
// Two questions follow it apart (R7 of the build's repair): whether the pointer vanished, which
// is harmless where it did not, and whether it came back. Where it did not come back, or that
// question is passed, the application refuses write mode for the rest of this start and owes
// the watcher's help after its end, and the page begins no part: it shows the way out,
// beginning with the keys that close the harness. The run resolves with false then.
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
      return true;
    }
    h.say('<h1>The trial</h1><p class="big">Touch the trackpad once, near its lower left corner.</p>');
    const over = h.next((m) => m.type === 'mode' && !m.on);
    await h.asks('trial_touch');
    await over;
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
    await h.sleep(h.D.trial_after_ms);
    await h.answer('trial_pointer_vanished', 'Did the pointer vanish while the pad was held?');
    const back = await h.answer('trial_pointer_came_back', 'Did the pointer come back when the trial ended?');
    if (back === 1) return true;
    await h.invoke('trial_not_back');
    h.foot('');
    h.say(`<h1>The pointer did not come back: no part begins</h1>
      <p>Close the harness. Take the first of these steps that works:</p>
      <ol>
        <li>Press <kbd>Command</kbd>-<kbd>Q</kbd>.</li>
        <li>Press <kbd>Option</kbd>-<kbd>Shift</kbd>-<kbd>Command</kbd>-<kbd>Escape</kbd> while this window is in front:
          Apple gives it as quitting the application in front at once. Some pages say to hold it for about three seconds.</li>
        <li>Press <kbd>Command</kbd>-<kbd>Tab</kbd> to the terminal that started the harness, and press <kbd>Control</kbd>-<kbd>C</kbd> there.</li>
      </ol>
      <p>Once the harness has closed, the watcher says in that terminal that it watches the pointer for ten seconds: move a finger
      on the trackpad. If the pointer does not move, the watcher attaches and shows it itself. If the pointer is still missing after
      that, go on with the sheet's way out, from the Force Quit window.</p>`);
    return false;
  },
});
