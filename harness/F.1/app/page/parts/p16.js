// Part 16 (statement 16): the window moved, resized, and sent to full screen and back by keys
// of the harness while the pad is held; the owner touches after each change, and the parked
// pointer is read against the middle of the native view, and at every frame for a while after
// the change. After each change's touches, and before the next change, the page asks whether the
// pointer was seen, while the pad is still held (W7 of the build's fifth round); the sight key
// is read throughout.
'use strict';

F1.register({
  part: 16,
  name: 'The window moved by keys',
  minutes: 3,
  async run(h) {
    const changes = [
      ['M', 'move', 'Press M: the window moves'],
      ['R', 'resize', 'Press R: the window changes its size'],
      ['F', 'full_in', 'Press F: the window goes to full screen'],
      ['F', 'full_out', 'Press F again: the window leaves full screen'],
    ];
    await h.setPart(16, 'move');
    h.say(`<h1>Part 16: the window moved by keys</h1>
      <p>With the pad held, keys of the harness move the window, change its size, and send it to full screen and back.
      After each change, touch the trackpad three times, and the page asks whether you saw the pointer. Watch whether it flashes.</p>`);
    await h.proceed('begin');
    await h.setWindow('normal');
    await h.invoke('arm', { keys: ['M', 'R', 'F'] });
    h.sightKey(true);
    // A pass of a hold or of a change leaves out the changes that are left, since each change
    // starts where the last one left the window; a pass among the touches of a change, the
    // touches left of it.
    for (const [key, kind, label] of changes) {
      if (!(await h.padFor(kind === 'move' ? 'begin' : 'go on'))) break;
      h.say(`<h1>${label}</h1>`);
      if ((await h.next((m) => m.type === 'window' && m.kind === kind, 0, `window_${kind}`, { key })) === h.PASSED) break;
      const frames = h.readEachFrame(kind, h.D.frame_readings_ms);
      h.say('<h1>Wait a moment</h1>');
      await h.next((m) => m.type === 'settled' && m.kind === kind, h.D.settled_wait_ms);
      await frames;
      await h.setPart(16, kind);
      for (let i = 0; i < 3; i += 1) {
        h.say(`<h1>Touch the trackpad</h1><p class="big">${3 - i} left</p><p class="count">If a touch is not counted, press Return.</p>`);
        if ((await h.askTouch(kind)) === h.PASSED) break;
        await h.sleep(h.D.between_touches_ms);
      }
      await h.answer(`s016_flash_${kind}`, h.SEEN_QUESTION);
    }
    await h.invoke('arm', { keys: [] });
    await h.releasePad();
    h.sightKey(false);
    await h.setWindow('normal');
  },
});
