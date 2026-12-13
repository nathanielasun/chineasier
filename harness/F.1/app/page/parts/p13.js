// Part 13 (statement 13): a tile of a grid chosen by touch, at full screen, on a stage with the
// trackpad's proportions: at a side of 2.6 mm on the trackpad, at 28 points on the stage, and
// at twice each. The tile under the finger is lit while it is down and chosen on the lift; every
// choice asks for the slide (W6 of the build's fifth round).
'use strict';

F1.register({
  part: 13,
  name: 'A tile of the map',
  minutes: 8,
  async run(h) {
    h.say(`<h1>Part 13: a tile of the map</h1>
      <p>A tile of a grid is marked, and the screen has the trackpad's shape. Thirty times at each of four sizes.</p>
      <p>${h.SLIDE}</p><p>${h.SLIDE_WHY}</p>`);
    await h.proceed('begin');
    await h.setWindow('full');
    await h.invoke('gestures', { on: true });
    await h.setPart(13, 'mm_small');
    // A pass of the hold or of the device's touch leaves out the part; a pass among the
    // choices of one size, the choices left of that size.
    const mm = (await h.holdPad('begin')) === true ? await h.needDevice() : null;
    if (!mm) {
      await h.invoke('gestures', { on: false });
      await h.setWindow('normal');
      return;
    }
    // The stage takes the trackpad's proportions, as large as the room that the text of the
    // choices leaves it (X7 of the build's fifth round).
    const prompt = (tag) => (i) => `<h1>Choose the marked tile (${tag.replace('_', ' ')})</h1><p>${h.SLIDE}</p><p class="count">Choice ${i + 1} of 30. Look at the screen, never at your hand.</p>`;
    await h.padStage(mm, prompt('mm_small')(0));
    const ratio = mm[0] / mm[1];
    const r = h.stage();
    const sizes = [
      ['mm_small', 2.6 / mm[0]], ['px_small', 28 / r.width], ['mm_double', 5.2 / mm[0]], ['px_double', 56 / r.width],
    ];
    for (const [tag, sideX] of sizes) {
      await h.setPart(13, tag);
      const sideY = sideX * ratio;
      const cols = Math.ceil(1 / sideX);
      const rows = Math.ceil(1 / sideY);
      const px = sideX * r.width;
      h.clearMarks();
      const grid = h.mark('marks', 0, 0, r.width, r.height);
      Object.assign(grid.style, {
        backgroundImage: 'linear-gradient(to right, #ece6da 1px, transparent 1px), linear-gradient(to bottom, #ece6da 1px, transparent 1px)',
        backgroundSize: `${px}px ${px}px`,
      });
      const target = h.mark('tile target', 0, 0, px, px);
      const lit = h.mark('tile lit', 0, 0, px, px);
      lit.style.display = 'none';
      const place = (div, name) => {
        if (!name) { div.style.display = 'none'; return; }
        const [c, rr] = name.split(',').map(Number);
        Object.assign(div.style, { display: 'block', left: `${c * px}px`, top: `${rr * px}px` });
      };
      const pick = () => `${2 + Math.floor(Math.random() * Math.max(1, cols - 4))},${2 + Math.floor(Math.random() * Math.max(1, rows - 4))}`;
      await h.choices(30, { tiles: { cols, rows, side_x: sideX, side_y: sideY } }, pick, (t) => place(target, t), (name) => place(lit, name),
        prompt(tag), { tile_side_mm: sideX * mm[0], tile_side_pt: px });
    }
    h.freeStage();
    h.clearMarks();
    await h.setWindow('normal');
  },
});
