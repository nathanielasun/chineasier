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
    h.say('<h1>Part 9: Shift and keys</h1><p>First the machine sounds its alert once, so that we know you can hear it.</p><p>If the keyboard is not your usual one, switch it back before you go on.</p>');
    await h.proceed('hear the alert');
    await h.invoke('alert');
    await h.sleep(h.D.alert_pause_ms);
    await h.answer('s009_trial_alert_heard', 'Did you hear the alert sound just now?');

    // A round under one keyboard. A pass of its first hold leaves out the round; a pass
    // while taps are asked for leaves out the taps that are left, and while keys are asked
    // for, the keys that are left.
    const round = async (layout, title) => {
      await h.setPart(9, layout);
      if ((await h.holdPad(`begin ${title}`)) === h.PASSED) return;
      // Asks for what `test` accepts, as capture `what` pairs it; re-asks for the pad where write
      // mode ends. Resolves with false where the owner passed the wait.
      const asked = async (what, test, wait, detail) => {
        for (;;) {
          const m = await h.next((x) => test(x) || (x.type === 'mode' && !x.on), 0, wait, detail);
          if (m === h.PASSED) return false;
          if (m.type !== 'mode') return true;
          await h.invoke('capture_keys', { what: 'none', layout });
          if (!(await h.padFor('go on'))) return false;
          await h.invoke('capture_keys', { what, layout });
        }
      };
      await h.invoke('capture_keys', { what: 'taps', layout });
      taps: for (const [code, label] of [['ShiftLeft', 'the left Shift'], ['ShiftRight', 'the right Shift']]) {
        for (let done = 0; done < 10; done += 1) {
          h.say(`<h1>${title}: tap ${label}</h1><p class="big">Press and release it: ${10 - done} left</p>`);
          if (!(await asked('taps', (x) => x.type === 'tap' && x.key === code, 'taps', { key: code }))) break taps;
        }
      }
      await h.invoke('capture_keys', { what: 'keys', layout });
      keys: for (const [name, label] of keys) {
        for (let done = 0; done < 5; done += 1) {
          h.say(`<h1>${title}: press ${label}</h1><p class="big">${name}: ${5 - done} left</p>`);
          if (!(await asked('keys', (x) => x.type === 'keyhit', 'keys', { key: name }))) break keys;
        }
      }
      await h.invoke('capture_keys', { what: 'none', layout });
    };

    await round('usual', 'Your usual keyboard');
    await h.releasePad();
    h.say(`<h1>Change the keyboard</h1><p>Switch the keyboard to <b>Dvorak</b> or to <b>French</b> (the input menu at the top right, or
      <kbd>Control</kbd>-<kbd>Space</kbd>). Then press <kbd>1</kbd> if it is Dvorak, <kbd>2</kbd> if it is French.</p>`);
    const which = await h.key(['1', '2'], 0, 'keyboard_second');
    if (which !== h.PASSED) await round(which === '1' ? 'dvorak' : 'french', which === '1' ? 'Dvorak' : 'French');
    await h.releasePad();
    h.say('<h1>Change the keyboard</h1><p>Switch to the <b>pinyin</b> input source. Then press <kbd>Return</kbd>.</p>');
    if ((await h.key(['Return'], 0, 'keyboard_pinyin')) !== h.PASSED) await round('pinyin', 'Pinyin');
    await h.setPart(9, 'escape');
    await h.invoke('capture_keys', { what: 'keys', layout: 'pinyin' });
    h.say('<h1>Last: press <kbd>Escape</kbd></h1><p>It frees the pad.</p>');
    await h.next((m) => m.type === 'keyhit' && m.key === 'Escape', 0, 'escape');
    await h.invoke('capture_keys', { what: 'none', layout: 'pinyin' });
    await h.sleep(h.D.escape_pause_ms);
    await h.answer('s009_alert_sounded', 'After the first alert, did the machine sound its alert at any moment of this part?');
    h.say('<h1>Switch the keyboard back</h1><p>Switch back to your usual keyboard, then press <kbd>Return</kbd>.</p>');
    await h.proceed();
  },
});
