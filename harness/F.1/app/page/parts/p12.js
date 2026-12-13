// Part 12 (statement 12): one word chosen by touch in a made-up paragraph of 150 characters,
// in words of one and two characters, above a foot left empty for a line and a row of four
// places, at the least window and at full screen. What the characters say does not matter. The
// stage has the trackpad's proportions, and every choice asks for the slide (W6 of the build's
// fifth round).
'use strict';

F1.register({
  part: 12,
  name: 'A word in a paragraph',
  minutes: 5,
  async run(h) {
    const pool = '人大小山水火木日月天地上下中田口目耳手心生白年明时我你他们好学说话看书写字花草云雨风石马牛羊鸟鱼家门开关走来去回出入多少长高';
    const FACES = ['Kaiti SC', 'STKaiti', 'Songti SC', 'PingFang SC', 'Hiragino Sans GB'];
    // A face the system has: its text measures unlike the generic fallback's. Ideographs take a
    // full em in every face, so that they alone measure the same in all; the sample has Latin
    // letters too, which a Chinese face draws in widths of its own.
    const face = (() => {
      const ctx = document.createElement('canvas').getContext('2d');
      const sample = '永和九年岁在癸丑 Handwriting 0123';
      for (const name of FACES) {
        for (const fallback of ['monospace', 'serif']) {
          ctx.font = `40px ${fallback}`;
          const plain = ctx.measureText(sample).width;
          ctx.font = `40px "${name}", ${fallback}`;
          if (Math.abs(ctx.measureText(sample).width - plain) > 0.5) return name;
        }
      }
      return '';
    })();
    // The words, fixed for the session: 150 characters in words of one or two.
    let seed = 7;
    const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
    const words = [];
    for (let n = 0; n < 150;) {
      const len = n === 149 ? 1 : (random() < 0.5 ? 1 : 2);
      let w = '';
      for (let k = 0; k < len; k += 1) w += pool[Math.floor(random() * pool.length)];
      words.push(w);
      n += len;
    }
    const lay = async (tag) => {
      h.clearMarks();
      const r = h.stage();
      // The same share of the stage at both sizes: the eye sees a different size, the finger
      // the same word on the trackpad.
      const size = Math.sqrt((0.62 * r.height * 0.94 * r.width) / (150 * 1.6 * 1.15));
      const para = document.createElement('div');
      para.className = 'para';
      Object.assign(para.style, { fontFamily: `"${face}", serif`, fontSize: `${size}px` });
      const spans = words.map((w, i) => { const s = document.createElement('span'); s.textContent = w; s.dataset.i = i; para.appendChild(s); return s; });
      h.$('marks').appendChild(para);
      const footTop = r.height * 0.8;
      const foot = ['F1', 'F2', 'F3', 'F4'].map((name, i) => {
        h.mark('place', (i * r.width) / 4, footTop, r.width / 4, r.height - footTop, '');
        return h.padRect(name, (i * r.width) / 4, footTop, r.width / 4, r.height - footTop);
      });
      const places = spans.map((s, i) => {
        const b = s.getBoundingClientRect();
        return h.padRect(`w${i}`, b.left - r.left, b.top - r.top, b.width, b.height);
      });
      const mm = await h.deviceMm();
      const widths = places.map((p) => (p.x1 - p.x0) * (mm ? mm[0] : 0));
      const charHeight = spans[0].getBoundingClientRect().height;
      // The block's `layout` lines are written by the run of choices, with the stage's size.
      const fields = { char_height_pt: size, span_height_pt: charHeight, word_width_mm: widths.reduce((a, b) => a + b, 0) / widths.length, face: face || 'none found' };
      return { spans, places: places.concat(foot), fields };
    };
    const at = async (tag, window, title) => {
      await h.setPart(12, tag);
      await h.setWindow(window);
      // A pass of the hold or of the device's touch leaves out this size.
      if ((await h.holdPad('begin')) === h.PASSED) return;
      const mm = await h.needDevice();
      if (!mm) return;
      const prompt = (i) => `<h1>${title}: choose the marked word</h1><p>${h.SLIDE}</p><p class="count">Choice ${i + 1} of 30. Look at the screen, never at your hand.</p>`;
      // The stage in the room that the text of the choices leaves it (X7 of the build's fifth round).
      await h.padStage(mm, prompt(0));
      const { spans, places, fields } = await lay(tag);
      const draw = (target) => { for (const s of spans) s.classList.toggle('target', `w${s.dataset.i}` === target); };
      const light = (place) => { for (const s of spans) s.classList.toggle('lit', `w${s.dataset.i}` === place); };
      const names = spans.map((s) => `w${s.dataset.i}`);
      await h.choices(30, { places }, h.pickOther(names), draw, light, prompt, fields);
    };
    h.say(`<h1>Part 12: a word in a paragraph</h1>
      <p>A word of a paragraph is marked, and the screen has the trackpad's shape: thirty times in a small window,
      thirty at full screen.${face ? '' : ' <span class="warn">No Chinese face was found; the system’s fallback is used.</span>'}</p>
      <p>${h.SLIDE}</p><p>${h.SLIDE_WHY}</p>`);
    await h.proceed('begin');
    await at('min', 'least', 'Small window');
    await at('full', 'full', 'Full screen');
    h.freeStage();
    h.clearMarks();
    await h.setWindow('normal');
  },
});
