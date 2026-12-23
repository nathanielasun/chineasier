// The page's own part of a rehearsal (harness/F.1/SESSION.md, "A rehearsal's window stands aside":
// "The page says when it is not seen" and "The page stops the input of the person at the machine").
// No page loads this file: the application takes it into its code (`aside.rs`, `PAGE`) and gives it
// to the web view of a rehearsal alone (`session.rs`, `setup`), as a script that runs as the page
// starts, after the application's own scripts and before any script of the page. It lies here,
// beside the player, and not in the page's folder (`app/page/`), since the build takes every file of
// that folder into the application's executable (`f1-harness`), which a session by hand, the
// self-check and a rehearsal all run, and names every script there in the header served with every
// page. A session by hand has none of it, and nor has the self-check.
//
// Every line it writes goes to the application at once, through the command `put` that the page's
// other lines take, as a `diag` line, waiting for no frame and no timer, so that it stands in the
// log even in a rehearsal that then stalls.
'use strict';

(() => {
  const send = (fields) => {
    try {
      const core = window.__TAURI__ && window.__TAURI__.core;
      const invoke = core ? core.invoke : window.__TAURI_INTERNALS__ && window.__TAURI_INTERNALS__.invoke;
      if (invoke) Promise.resolve(invoke('put', { kind: 'diag', fields })).catch(() => {});
    } catch (error) {
      // Nothing more can be said: the line is lost, and the page goes on.
    }
  };

  // The page says when it is not seen: a `page_hidden` line when its visibility state becomes
  // `hidden`, a `page_shown` line when it is visible again after that, and once, as it starts, a
  // `page_hidden` line where it is hidden already. `page_t` is the page's clock in ms.
  let hiddenAt = null;
  const look = (atStart) => {
    const pageT = performance.now();
    if (document.visibilityState === 'hidden') {
      if (hiddenAt !== null) return;
      hiddenAt = pageT;
      send({ name: 'page_hidden', page_t: pageT, at_start: atStart ? 1 : 0 });
    } else if (hiddenAt !== null) {
      send({ name: 'page_shown', page_t: pageT, after_ms: pageT - hiddenAt });
      hiddenAt = null;
    }
  };
  document.addEventListener('visibilitychange', () => look(false));
  if (document.visibilityState === 'hidden') look(true);

  // The page stops the input of the person at the machine: every event of these types that the
  // system gives the page from a person (`isTrusted`) is stopped at the window, in the capture
  // phase, before any listener of the page hears it, and its default action is prevented. An event
  // that the page makes itself passes. The rehearsal's own keys and touches enter below the page,
  // in the application, and are no such events. For the first event of each input in each part of
  // the start, one `stray` line: the part is the one the page last set (`F1.part`), 0 before.
  const INPUTS = {
    key: ['keydown', 'keyup', 'keypress'],
    wheel: ['wheel'],
    gesture: ['gesturestart', 'gesturechange', 'gestureend'],
    pointer: ['pointerdown', 'pointerup', 'pointermove', 'pointercancel', 'pointerover', 'pointerout', 'pointerenter', 'pointerleave'],
    mouse: ['mousedown', 'mouseup', 'mousemove', 'mouseover', 'mouseout', 'mouseenter', 'mouseleave'],
    click: ['click', 'dblclick', 'auxclick'],
    contextmenu: ['contextmenu'],
  };
  const partNow = () => {
    try {
      // `F1` is the page's own (`app.js`), defined once its first script has run.
      return typeof F1 === 'undefined' ? 0 : F1.part || 0;
    } catch (error) {
      return 0;
    }
  };
  let part = null;
  let written = new Set();
  const stopper = (input) => (event) => {
    if (!event.isTrusted) return;
    event.stopImmediatePropagation();
    event.preventDefault();
    const now = partNow();
    if (now !== part) {
      part = now;
      written = new Set();
    }
    if (written.has(input)) return;
    written.add(input);
    send({ name: 'stray', input, event_type: event.type });
  };
  for (const [input, types] of Object.entries(INPUTS)) {
    const stop = stopper(input);
    for (const type of types) window.addEventListener(type, stop, { capture: true, passive: false });
  }
})();
