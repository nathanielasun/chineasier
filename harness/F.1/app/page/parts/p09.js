// Part 9 (statement 9): taps of Shift and keys, with the pad held, under three keyboards; the
// application pairs each key it reads with what the page hears. The system's alert is tried
// first, so that a silent machine is not taken for no alert.
'use strict';

F1.register({
  part: 9,
  name: 'Shift and keys',
  minutes: 7,
  async run(h) {
    const keys = [
      ['Z', 'the Z key'], ['Delete', 'Delete'], ['Shift Z', 'Shift and Z together'], ['Shift Delete', 'Shift and Delete together'],
      ['Q', 'the Q key'], ['/', 'the / key'], ['`', 'the ` key, left of 1 (or of Z)'],
    ];
    await h.setPart(9, 'trial');
    h.say('<h1>Part 9: Shift and keys</h1><p>First the machine sounds its alert once, so that we know you can hear it.</p>');
    await h.proceed('hear the alert');
    await h.invoke('alert');
    await h.sleep(800);
    await h.answer('s009_trial_alert_heard', 'Did you hear the alert sound just now?');

    const round = async (layout, title) => {
      await h.setPart(9, layout);
      await h.holdPad(`begin ${title}`);
      for (const [code, label] of [['ShiftLeft', 'the left Shift'], ['ShiftRight', 'the right Shift']]) {
        await h.invoke('capture_keys', { what: 'taps', layout });
        for (let done = 0; done < 10;) {
          h.say(`<h1>${title}: tap ${label}</h1><p class="big">Press and release it: ${10 - done} left</p>`);
          const m = await h.next((x) => (x.type === 'tap' && x.key === code) || (x.type === 'mode' && !x.on));
          if (m.type === 'mode') { await h.invoke('capture_keys', { what: 'none', layout }); await h.holdPad('go on'); await h.invoke('capture_keys', { what: 'taps', layout }); } else done += 1;
        }
      }
      await h.invoke('capture_keys', { what: 'keys', layout });
      for (const [name, label] of keys) {
        for (let done = 0; done < 5;) {
          h.say(`<h1>${title}: press ${label}</h1><p class="big">${name}: ${5 - done} left</p>`);
          const m = await h.next((x) => x.type === 'keyhit' || (x.type === 'mode' && !x.on));
          if (m.type === 'mode') { await h.invoke('capture_keys', { what: 'none', layout }); await h.holdPad('go on'); await h.invoke('capture_keys', { what: 'keys', layout }); } else done += 1;
        }
      }
      await h.invoke('capture_keys', { what: 'none', layout });
    };

    await round('usual', 'Your usual keyboard');
    await h.releasePad();
    h.say(`<h1>Change the keyboard</h1><p>Switch the keyboard to <b>Dvorak</b> or to <b>French</b> (the input menu at the top right, or
      <kbd>Control</kbd>-<kbd>Space</kbd>). Then press <kbd>1</kbd> if it is Dvorak, <kbd>2</kbd> if it is French.</p>`);
    const which = await h.key(['1', '2']);
    await round(which === '1' ? 'dvorak' : 'french', which === '1' ? 'Dvorak' : 'French');
    await h.releasePad();
    h.say('<h1>Change the keyboard</h1><p>Switch to the <b>pinyin</b> input source. Then press <kbd>Return</kbd>.</p>');
    await h.key(['Return']);
    await round('pinyin', 'Pinyin');
    await h.setPart(9, 'escape');
    await h.invoke('capture_keys', { what: 'keys', layout: 'pinyin' });
    h.say('<h1>Last: press <kbd>Escape</kbd></h1><p>It frees the pad.</p>');
    await h.next((m) => m.type === 'keyhit' && m.key === 'Escape');
    await h.invoke('capture_keys', { what: 'none', layout: 'pinyin' });
    await h.sleep(500);
    await h.answer('s009_alert_sounded', 'After the first alert, did the machine sound its alert at any moment of this part?');
    h.say('<h1>Switch the keyboard back</h1><p>Switch back to your usual keyboard, then press <kbd>Return</kbd>.</p>');
    await h.key(['Return']);
  },
});
