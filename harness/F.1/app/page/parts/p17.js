// Part 17 (statement 17): with the pad held, a key of the harness puts the machine to sleep;
// the owner waits until the screen has been dark for a full minute, pressing nothing, then wakes
// it, moves a finger for ten seconds while the pointer is read, and takes the pad again. In the
// first sitting the page asked for the machine to be woken at once, and it was, two seconds
// after the screen went dark and before the machine had slept (W8 of the build's fifth round).
'use strict';

F1.register({
  part: 17,
  name: 'After sleep',
  minutes: 3,
  async run(h) {
    await h.setPart(17, 'sleep');
    h.say(`<h1>Part 17: after sleep</h1>
      <p>With the pad held, the key <kbd>S</kbd> puts the machine to sleep and the screen goes dark. <b>Wait until the screen has been dark
      for a full minute</b>, and press nothing and touch nothing before: a key or a touch wakes the machine before it has slept.
      Then wake it as you usually do, log in if it asks, and come back to this window. Then you move a finger on the trackpad for ten
      seconds, and take the pad again.</p>`);
    await h.proceed('begin');
    await h.invoke('arm', { keys: ['S'] });
    // Everything after the sleep is read as after a sleep: a pass of the hold, of the sleep or
    // of the waking leaves out the rest of the part, so that nothing is read as after a sleep
    // that did not come.
    if ((await h.holdPad('begin')) === h.PASSED) return;
    h.say(`<h1>Press <kbd>S</kbd> once and let go: the machine goes to sleep</h1>
      <p class="big">Then wait until the screen has been dark for a full minute.</p>
      <p>Press nothing and touch nothing before the minute is over. Then wake the machine and come back to this window.</p>`);
    if ((await h.next((m) => m.type === 'sleep_asked', 0, 'sleep', { key: 'S' })) === h.PASSED) return;
    await h.invoke('arm', { keys: [] });
    if ((await h.next((m) => m.type === 'woke', 0, 'wake')) === h.PASSED) return;
    h.say(`<h1>Welcome back</h1><p>Press <kbd>Return</kbd>, then move a finger on the trackpad for ten seconds and watch the pointer.</p>`);
    await h.proceed();
    await h.setPart(17, 'wake');
    await h.invoke('readings', { every: h.D.wake_readings_every_ms, total: h.D.wake_readings_ms });
    await h.countdown(10, (left) => `<h1>Move a finger on the trackpad, and watch the pointer</h1><p class="big">${left}</p>`, undefined, 'move_finger');
    await h.answer('s017_seen_moving', 'Could you see the pointer, and did it move under your finger?');
    await h.setPart(17, 'retaken');
    if ((await h.holdPad('go on')) === h.PASSED) return;
    for (let i = 0; i < 3; i += 1) {
      h.say(`<h1>Touch the trackpad</h1><p class="big">${3 - i} left</p><p class="count">If a touch is not counted, press Return.</p>`);
      if ((await h.askTouch('retaken')) === h.PASSED) break;
      await h.sleep(h.D.between_touches_ms);
    }
  },
});
