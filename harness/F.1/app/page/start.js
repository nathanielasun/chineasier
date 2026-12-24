// Starts the page: the trial at every start, then the parts in the session's order, each
// taken up where the session was left. A session of chosen parts (`--parts`, W2 of the build's
// fifth round) runs those alone, in the same order, and ends: a part not named is never begun.
'use strict';

const ORDER = [0, 1, 3, 5, 18, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 19];

// The parts this start sits after the trial, in the session's order.
function sitting(h) {
  const chosen = h.info.parts;
  return ORDER.filter((n) => n !== 0 && (!Array.isArray(chosen) || chosen.includes(n)));
}

function list(h, next) {
  const items = sitting(h).map((n) => {
    const part = h.parts.find((p) => p.part === n);
    const name = part ? part.name : `Part ${n} (not in this build)`;
    const cls = h.isDone(n) ? 'done' : (part === next ? 'next' : '');
    return `<div class="${cls}">${h.isDone(n) ? '&#10003; ' : ''}${n}. ${name}${part ? ` (${part.minutes} min)` : ''}</div>`;
  });
  return `<div class="list">${items.join('')}</div>`;
}

window.addEventListener('load', async () => {
  const h = F1;
  try {
    await h.boot();
  } catch (error) {
    h.say(`<p class="warn">The page could not reach the application: ${error}</p>`);
    return;
  }
  if (!h.info.watcher) {
    h.say('<h1>The watcher is not running</h1><p class="warn">Write mode is refused without it. Close this window and start the harness again, as the sheet says.</p>');
  }
  const trial = h.parts.find((p) => p.part === 0);
  // After a trial whose pointer did not come back, no part begins (R7 of the build's repair),
  // nor after a trial that was passed and not made (S3 of the build's second repair).
  if (trial && (await trial.run(h)) === false) return;
  for (;;) {
    const next = sitting(h).map((n) => h.parts.find((p) => p.part === n)).find((p) => p && !h.isDone(p.part));
    if (!next) {
      await h.setPart(0, '');
      const which = Array.isArray(h.info.parts) ? 'Every part of this sitting is done' : 'Every part is done';
      h.say(`<h1>The session is complete</h1><p>${which}. Close the window (<kbd>Command</kbd>-<kbd>Q</kbd>): the terminal's last line is then the session folder's full path. Then do as the sheet says.</p>${list(h, null)}`);
      await h.asks('quit');
      return;
    }
    await h.setPart(0, '');
    h.clearMarks();
    h.ink.clear();
    h.say(`<h1>Next: part ${next.part}, ${next.name}</h1><p>About ${next.minutes} minutes. You can stop after any part: close the window, and the next start goes on from here.</p>${list(h, next)}`);
    await h.proceed(`begin part ${next.part}`);
    // A part begun from its beginning writes the mark `start`, and the reckoning reads the part
    // from its last one; part 18 taken up again after a kill writes none, and is read whole
    // (R5 of the build's repair).
    const resumed = next.part === 18 && (h.isDone('18/ring') || h.isDone('18/stroke'));
    if (!resumed) {
      await h.setPart(next.part, '');
      await h.put('mark', { name: 'start' });
    }
    await next.run(h);
    await h.releasePad();
    await h.invoke('readings_stop');
    await h.invoke('arm', { keys: [] });
    await h.invoke('gestures', { on: false });
    await h.invoke('choose_end');
    await h.invoke('reader', { on: false });
    await h.done(next.part);
    h.markDone(next.part);
  }
});
