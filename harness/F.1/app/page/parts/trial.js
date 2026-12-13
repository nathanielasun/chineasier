// The trial of five seconds, at every start of the application: parking, detaching, hiding
// and their undoing are seen to work on this machine before a part relies on them, and one
// touch shows where the pad's positions start.
//
// Two questions follow it apart (R7 of the build's repair): whether the pointer vanished, which
// is harmless where it did not, and whether it came back. Where it did not come back, or that
// question is passed, the application refuses write mode for the rest of this start and owes
// the watcher's help after its end, and the page begins no part: it shows the way out,
// beginning with the keys that close the harness. The run resolves with false then.
//
// Where the owner passes the wait for the pad, the trial is not made, and no part begins in
// this start either (S3 of the build's second repair): write mode is refused for the rest of
// it, the page says how to close the harness, and the watcher is owed nothing, since the pad
// was never held. The run resolves with false then as well.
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
      <p>When you press <kbd>T</kbd> once and let go, the pointer jumps to the middle of the window, stops and vanishes.
      After five seconds it comes back by itself.</p>
      <p>While it is gone, touch the trackpad once, near its <b>lower left corner</b>.</p>`);
    // The trial judges no touch that begins within a second of its second screen (W9 of the build's
    // fifth round): at the first start it judged a touch made a quarter of a second after the key,
    // before that screen could be read.
    let first = null;
    let second = null;
    let early = 0;
    const off = h.listen((m) => {
      if (m.type !== 'touch' || m.phase !== 'down' || first) return;
      if (second === null || performance.now() - second < h.D.trial_grace_ms) early += 1;
      else first = m;
    });
    if ((await h.holdPad('start the trial')) === h.PASSED) {
      // A trial that was passed begins no part (S3 of the build's second repair): the two
      // questions would never be asked in this start, so the application refuses write mode for
      // the rest of it, as after a pointer that did not come back, and owes the watcher nothing,
      // since the pad was never held. The pass's `note` line is written as for any pass.
      off();
      await h.invoke('trial_passed');
      h.say(`<h1>The trial was not made: no part begins</h1>
        <p>You passed the trial, so the pad was never held and the pointer was never taken.
        The parts rely on the trial, so none begins in this start, and the harness will not hold the pad before it is closed,
        whatever key you press.</p>
        <p>Close the harness: press <kbd>Command</kbd>-<kbd>Q</kbd>. If the window stays, press <kbd>Command</kbd>-<kbd>Tab</kbd>
        to the terminal that started the harness and press <kbd>Control</kbd>-<kbd>C</kbd> there.
        Then start it again with the same command: the next start begins with the trial again.</p>`);
      return false;
    }
    h.say('<h1>The trial</h1><p class="big">Touch the trackpad once, near its lower left corner.</p>');
    second = performance.now();
    const over = h.next((m) => m.type === 'mode' && !m.on);
    await h.sleep(h.D.trial_grace_ms);
    await h.asks('trial_touch');
    await over;
    off();
    if (first) {
      const corner = first.x < 0.5 && first.y < 0.5;
      await h.put('diag', { name: 'trial_touch', x: first.x, y: first.y, lower_left_is_origin: corner ? 1 : 0, not_judged: early });
      h.say(`<h1>The trial is over</h1><p>Your touch arrived at x ${first.x.toFixed(2)}, y ${first.y.toFixed(2)}.
        ${corner ? 'The pad counts from its lower left corner, as expected.' : '<span class="warn">That touch was not in the lower left quarter of the pad.</span>'}</p>`);
    } else {
      await h.put('diag', { name: 'trial_touch', arrived: 0, not_judged: early });
      h.say('<h1>The trial is over</h1><p class="warn">No touch arrived after the first second of the trial. The parts will show it in their numbers.</p>');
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
