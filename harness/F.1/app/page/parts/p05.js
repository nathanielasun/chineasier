// Part 5 (statement 5): blocks of ten strokes with the palm resting and lifted, in turn; then
// a slow stroke while the palm is set down and lifted five times. The reader runs.
'use strict';

F1.register({
  part: 5,
  name: 'A resting palm',
  minutes: 5,
  async run(h) {
    const blocks = [
      ['down1', 'with your palm resting on the trackpad'],
      ['up1', 'with your palm off the trackpad'],
      ['down2', 'with your palm resting on the trackpad'],
      ['up2', 'with your palm off the trackpad'],
    ];
    await h.setPart(5, 'down1');
    h.say(`<h1>Part 5: a resting palm</h1>
      <p>Four blocks of ten strokes, as you would write: palm resting on the pad, palm off, resting, off.
      Then one slow stroke while you set your palm down and lift it five times.</p>`);
    await h.proceed('begin');
    await h.invoke('reader', { on: true });
    // A pass of the first hold leaves out the part; a pass within a block, the rest of it.
    if ((await h.holdPad('begin')) === h.PASSED) {
      await h.invoke('reader', { on: false });
      return;
    }
    for (const [tag, how] of blocks) {
      await h.setPart(5, tag);
      await h.strokes(10, (i) => `<h1>Write ${how}</h1><p class="count">Stroke ${i + 1} of 10 (${tag})</p>`);
    }
    await h.setPart(5, 'slow');
    let palms = 0;
    const off = h.listen((m) => { if (m.type === 'palm') palms += 1; });
    h.ink.enable(true);
    // Where the last block's hold was passed, the pad is asked for again first.
    while (palms < 5 && (await h.padFor('begin the slow stroke'))) {
      h.say(`<h1>Draw slowly across the pad, and keep drawing</h1>
        <p class="big">Set your palm down and lift it: ${5 - palms} more</p>
        <p class="count">Press P when you have done it five times, if it is not counted.</p>`);
      const m = await h.next((x) => x.type === 'palm' || (x.type === 'mode' && !x.on), 0, 'palms', { left: 5 - palms });
      if (m === h.PASSED) break;
      if (m.type === 'mode' && !(await h.padFor('go on'))) break;
    }
    off();
    h.ink.enable(false);
    await h.invoke('reader', { on: false });
  },
});
