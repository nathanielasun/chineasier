// Part 11 (statement 11): choosing a place of the ring at the least window and at full screen,
// then its rows, six along the top and six along the bottom.
'use strict';

F1.register({
  part: 11,
  name: 'Choosing on the ring',
  minutes: 6,
  async run(h) {
    const look = '<p class="count">Look at the screen, never at your hand. Touch, slide if you need to, and lift on the place.</p>';
    const ring = async (tag, window, title) => {
      await h.setPart(11, tag);
      await h.invoke('set_window', { kind: window });
      await h.sleep(h.D.window_settle_ms);
      const places = h.ringPlaces();
      let boxes = {};
      const draw = (target) => { boxes = h.drawPlaces(places); boxes[target].classList.add('target'); };
      const light = (place) => { for (const [name, box] of Object.entries(boxes)) box.classList.toggle('lit', name === place); };
      // A pass of the hold leaves out this ring; a pass among its choices, the choices left.
      if ((await h.holdPad('begin')) === h.PASSED) return;
      await h.choices(40, { places }, h.pickOther(h.RING), draw, light, (i) => `<h1>${title}: choose the marked place</h1><p class="count">Choice ${i + 1} of 40</p>${look}`);
    };
    h.say(`<h1>Part 11: choosing on the ring</h1>
      <p>A place of the ring is marked on the screen. Touch the same place of the trackpad and lift: forty times in a small window,
      forty at full screen, then twenty-four on two rows.</p>`);
    await h.proceed('begin');
    await ring('ring_min', 'least', 'Small window');
    await ring('ring_full', 'full', 'Full screen');

    await h.setPart(11, 'rows');
    const r = h.stage();
    const rowHeight = r.height * 0.25;
    const places = [];
    for (const [row, top] of [['T', 0], ['B', r.height - rowHeight]]) {
      for (let i = 0; i < 6; i += 1) places.push(h.padRect(`${row}${i + 1}`, (i * r.width) / 6, top, r.width / 6, rowHeight));
    }
    await h.put('layout', { row_height_pt: rowHeight, stage_width_pt: r.width, stage_height_pt: r.height });
    let boxes = {};
    const draw = (target) => { boxes = h.drawPlaces(places); boxes[target].classList.add('target'); };
    const light = (place) => { for (const [name, box] of Object.entries(boxes)) box.classList.toggle('lit', name === place); };
    if ((await h.holdPad('begin')) === true) await h.choices(24, { places }, h.pickOther(places.map((p) => p.name)), draw, light, (i) => `<h1>Rows: choose the marked place</h1><p class="count">Choice ${i + 1} of 24</p>${look}`);
    await h.invoke('set_window', { kind: 'normal' });
  },
});
