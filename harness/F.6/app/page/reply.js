// Asking for the sheet (statement 5): the reply of `map_sheet("meanings")` as JSON, or as
// bytes through Tauri's binary reply, read here into the same object. The time is from the
// asking to the reply held as an object by the page.

import { invoke } from "./log.js";

/**
 * Asks once. Returns the sheet, the time in ms, the reply's size in bytes, and the time
 * Rust took from the command entered to the reply handed to Tauri.
 */
export async function ask(form) {
  const asked = performance.now();
  const reply = await invoke("map_sheet", { sheet: "meanings", form });
  const sheet = form === "json" ? reply : decode(reply);
  const ms = performance.now() - asked;
  const measure = await invoke("reply_measure");
  const bytes = form === "json" ? measure.bytes : reply.byteLength;
  return { sheet, ms, bytes, rustMs: measure.rust_ms };
}

/** Reads the bytes of `Sheet::to_bytes` (src/sheet.rs) into `{ content_version, tiles, regions, spans }`. */
export function decode(buffer) {
  const view = new DataView(buffer);
  const magic = String.fromCharCode(...new Uint8Array(buffer, 0, 4));
  if (magic !== "F6S1") throw new Error(`the reply as bytes begins with ${magic}`);
  const metaBytes = view.getUint32(4, true);
  const textBytes = view.getUint32(8, true);
  const n = view.getUint32(12, true);
  const r = view.getUint32(16, true);
  const utf8 = new TextDecoder();
  const four = (at) => (at + 3) & ~3;
  let at = 20;
  const meta = JSON.parse(utf8.decode(new Uint8Array(buffer, at, metaBytes)));
  at = four(at + metaBytes);
  const text = utf8.decode(new Uint8Array(buffer, at, textBytes));
  at = four(at + textBytes);
  const nodeOff = new Uint32Array(buffer, at, n);
  at += 4 * n;
  const firstRef = new Uint32Array(buffer, at, n);
  at += 4 * n;
  const refOff = new Uint32Array(buffer, at, r);
  at += 4 * r;
  const nodeLen = new Uint16Array(buffer, at, n);
  at += 2 * n;
  const xs = new Int16Array(buffer, at, n);
  at += 2 * n;
  const ys = new Int16Array(buffer, at, n);
  at += 2 * n;
  const region = new Uint16Array(buffer, at, n);
  at += 2 * n;
  const refLen = new Uint16Array(buffer, at, r);
  at = four(at + 2 * r);
  const refCount = new Uint8Array(buffer, at, n);
  at += n;
  const kind = new Uint8Array(buffer, at, n);
  at += n;
  const technical = new Uint8Array(buffer, at, n);
  const codes = meta.regions.map((each) => each.region);
  const tiles = new Array(n);
  for (let i = 0; i < n; i++) {
    const first = firstRef[i];
    let written;
    if (kind[i] === 0) {
      written = text.substr(refOff[first], refLen[first]);
    } else {
      written = new Array(refCount[i]);
      for (let k = 0; k < refCount[i]; k++) {
        written[k] = text.substr(refOff[first + k], refLen[first + k]);
      }
    }
    tiles[i] = {
      node: text.substr(nodeOff[i], nodeLen[i]),
      kind: kind[i] === 0 ? "word" : "pattern",
      x: xs[i],
      y: ys[i],
      region: codes[region[i]],
      written,
      technical: technical[i] === 1,
    };
  }
  return { content_version: meta.content_version, tiles, regions: meta.regions, spans: meta.spans };
}
