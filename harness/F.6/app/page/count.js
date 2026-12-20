// The counts of the `frame` line's `calls` and `uploads` (harness/F.6/SESSION.md), kept by
// wrapping the methods of WebGL 2's context that draw, and those that write a buffer or a
// texture, on the context's prototype. The page imports this module before anything makes a
// context, so that every context of the page, PixiJS's among them, is counted.
//
// A write whose target is `UNIFORM_BUFFER` is a uniform, and is not counted. The counts are
// running totals: a frame's own is the difference from the frame before, so that a write made
// between two frames is counted in the next.

export const counts = { calls: 0, uploads: 0 };

const DRAWS = ["drawArrays", "drawElements", "drawArraysInstanced", "drawElementsInstanced", "drawRangeElements"];
const WRITES = [
  "bufferData",
  "bufferSubData",
  "texImage2D",
  "texSubImage2D",
  "texImage3D",
  "texSubImage3D",
  "texStorage2D",
  "texStorage3D",
  "copyTexImage2D",
  "copyTexSubImage2D",
  "copyTexSubImage3D",
  "generateMipmap",
  "compressedTexImage2D",
  "compressedTexSubImage2D",
  "compressedTexImage3D",
  "compressedTexSubImage3D",
];
/** WebGL 2's `UNIFORM_BUFFER`. */
const UNIFORM_BUFFER = 0x8a11;

function wrap(proto, name, count) {
  const original = proto[name];
  if (typeof original !== "function" || original.__f6Counted) return;
  const counted = function (...args) {
    count(args);
    return original.apply(this, args);
  };
  counted.__f6Counted = true;
  proto[name] = counted;
}

const proto = window.WebGL2RenderingContext?.prototype;
if (proto) {
  for (const name of DRAWS) wrap(proto, name, () => (counts.calls += 1));
  for (const name of WRITES) {
    const buffer = name.startsWith("buffer");
    wrap(proto, name, (args) => {
      if (buffer && args[0] === UNIFORM_BUFFER) return;
      counts.uploads += 1;
    });
  }
}

/** The totals now, to be taken from a later reading. */
export function reading() {
  return { calls: counts.calls, uploads: counts.uploads };
}
