// Part 11 (statement 11): choosing a place of the ring at the least window and at full screen,
// then its rows, six along the top and six along the bottom. The stage has the trackpad's
// proportions, and every choice asks for the slide (W6 of the build's fifth round): touch, see
// the light, slide, lift.
'use strict';

F1.register({
  part: 11,
  name: 'Choosing on the ring',
  minutes: 6,
  async run(h) {
    const look = `<p>${h.SLIDE}</p><p class="count">Look at the screen, never at your hand.</p>`;
    // The window set, the pad held and its size known, and the stage given the pad's proportions
    // in the room that the text of the choices, `prompt(0)`, leaves it (X7 of the build's fifth
    // round); false where a wait of these was passed, which leaves out the block.
    const ready = async (window, prompt) => {
      await h.setWindow(window);
      if ((await h.holdPad('begin')) === h.PASSED) return false;
      const mm = await h.needDevice();
      if (!mm) return false;
      await h.padStage(mm, prompt(0));
      return true;
    };
    const ring = async (tag, window, title) => {
      await h.setPart(11, tag);
      const prompt = (i) => `<h1>${title}: choose the marked place</h1><p class="count">Choice ${i + 1} of 40</p>${look}`;
      // A pass of the hold leaves out this ring; a pass among its choices, the choices left.
      if (!(await ready(window, prompt))) return;
      const places = h.ringPlaces();
      let boxes = {};
      const draw = (target) => { boxes = h.drawPlaces(places); boxes[target].classList.add('target'); };
      const light = (place) => { for (const [name, box] of Object.entries(boxes)) box.classList.toggle('lit', name === place); };
      await h.choices(40, { places }, h.pickOther(h.RING), draw, light, prompt, {});
    };
    h.say(`<h1>Part 11: choosing on the ring</h1>
      <p>A place of the ring is marked on the screen, and the screen has the trackpad's shape: forty times in a small window,
      forty at full screen, then twenty-four on two rows.</p>
      <p>${h.SLIDE}</p><p>${h.SLIDE_WHY}</p>`);
    await h.proceed('begin');
    await ring('ring_min', 'least', 'Small window');
    await ring('ring_full', 'full', 'Full screen');

    await h.setPart(11, 'rows');
    const rowsPrompt = (i) => `<h1>Rows: choose the marked place</h1><p class="count">Choice ${i + 1} of 24</p>${look}`;
    if (await ready('full', rowsPrompt)) {
      const r = h.stage();
      const rowHeight = r.height * 0.25;
      const places = [];
      for (const [row, top] of [['T', 0], ['B', r.height - rowHeight]]) {
        for (let i = 0; i < 6; i += 1) places.push(h.padRect(`${row}${i + 1}`, (i * r.width) / 6, top, r.width / 6, rowHeight));
      }
      let boxes = {};
      const draw = (target) => { boxes = h.drawPlaces(places); boxes[target].classList.add('target'); };
      const light = (place) => { for (const [name, box] of Object.entries(boxes)) box.classList.toggle('lit', name === place); };
      await h.choices(24, { places }, h.pickOther(places.map((p) => p.name)), draw, light, rowsPrompt, { row_height_pt: rowHeight });
    }
    h.freeStage();
    h.clearMarks();
    await h.setWindow('normal');
  },
});
