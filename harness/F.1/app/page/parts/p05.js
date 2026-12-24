// Part 5 (statement 5): blocks of ten strokes with the palm resting and lifted, in turn; then
// a slow stroke while the palm is set down and lifted five times. The reader runs. The palm is
// the heel of the hand on the pad's own surface, set down after the finger has begun to draw
// (W5 of the build's fifth round): in the first sitting the palm came down first and was taken
// for the pen, and in a block it never touched the sensor. The application counts the palm's
// arrivals in the slow stroke from the private path.
'use strict';

F1.register({
  part: 5,
  name: 'A resting palm',
  minutes: 5,
  async run(h) {
    const palmDown = `<p>For each stroke: put the finger down first and start to draw. Then rest the heel of your hand on the
      trackpad's own surface, on its lower part, and keep it there while the finger draws. Lift both after the stroke.</p>`;
    const blocks = [
      ['down1', 'with the heel of your hand resting on the trackpad', palmDown],
      ['up1', 'with your hand off the trackpad', '<p>Only the finger touches the trackpad.</p>'],
      ['down2', 'with the heel of your hand resting on the trackpad', palmDown],
      ['up2', 'with your hand off the trackpad', '<p>Only the finger touches the trackpad.</p>'],
    ];
    await h.setPart(5, 'down1');
    h.say(`<h1>Part 5: a resting palm</h1>
      <p>Four blocks of ten strokes, as you would write: the heel of your hand resting on the pad, off, resting, off.
      Where it rests, the finger goes down first and starts to draw; then the heel of the hand rests on the trackpad's own
      surface, on its lower part, and stays there while the finger draws.</p>
      <p>Then one slow stroke: the finger keeps drawing while you set the heel of your hand down on the trackpad's surface and lift it,
      five times.</p>`);
    await h.proceed('begin');
    await h.invoke('reader', { on: true });
    // A pass of the first hold leaves out the part; a pass within a block, the rest of it.
    if ((await h.holdPad('begin')) === h.PASSED) {
      await h.invoke('reader', { on: false });
      return;
    }
    for (const [tag, how, steps] of blocks) {
      await h.setPart(5, tag);
      await h.strokes(10, (i) => `<h1>Write ${how}</h1>${steps}<p class="count">Stroke ${i + 1} of 10 (${tag})</p>`);
    }
    await h.setPart(5, 'slow');
    let palms = 0;
    const off = h.listen((m) => { if (m.type === 'palm') palms += 1; });
    h.ink.enable(true);
    // Where the last block's hold was passed, the pad is asked for again first.
    while (palms < 5 && (await h.padFor('begin the slow stroke'))) {
      h.say(`<h1>Draw slowly across the pad, and keep drawing</h1>
        <p>While the finger draws, set the heel of your hand down on the trackpad's surface, on its lower part, and lift it again.</p>
        <p>The count rises only while the finger is moving. Cross the pad in about three to four seconds, and begin a new stroke when you reach the edge.</p>
        <p class="big">Set it down and lift it: ${5 - palms} more</p>
        <p class="count">${palms} of 5 counted.</p>`);
      const m = await h.next((x) => x.type === 'palm' || (x.type === 'mode' && !x.on), 0, 'palms', { left: 5 - palms });
      if (m === h.PASSED) break;
      if (m.type === 'mode' && !(await h.padFor('go on'))) break;
    }
    // At the fifth count the stroke is read on a moment before the reader stops and the pad is
    // given back (X3 of the build's fifth round): the reckoning reads the finger in the 100 ms
    // after each arrival, and the fifth had nothing after it. A pass or an end of write mode is
    // not this path, and stops the reader at once, as before.
    if (palms >= 5) {
      h.say(`<h1>Draw slowly across the pad, and keep drawing</h1>
        <p class="count">5 of 5 counted.</p>`);
      await h.sleep(h.D.slow_after_ms);
    }
    off();
    h.ink.enable(false);
    await h.invoke('reader', { on: false });
  },
});
