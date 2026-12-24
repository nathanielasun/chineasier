// Asking for a sheet (statement 5): the reply of `map_sheet(sheet)` as JSON, or as bytes through
// Tauri's binary reply, read here into the same object, the shape of file 08 section 3.2. The
// time is from the asking to the reply held as an object by the page.

import { invoke } from "./log.js";

/**
 * Asks once for `sheet` (`day`, `mid` or `full`) in `form` (`json` or `bytes`). Returns the
 * reply, the time in ms, the reply's size in bytes, and the time Rust took from the command
 * entered to the reply handed to Tauri.
 */
export async function ask(sheet, form) {
  const asked = performance.now();
  const answer = await invoke("map_sheet", { sheet, form });
  const reply = form === "json" ? answer : decode(answer);
  const ms = performance.now() - asked;
  const measure = await invoke("reply_measure");
  const bytes = form === "json" ? measure.bytes : answer.byteLength;
  return { reply, ms, bytes, rustMs: measure.rust_ms };
}

/**
 * Reads the bytes of `Made::to_bytes` (src/sheet.rs) into `{ content_version, tiles, regions,
 * spans, lanes, threads }`, each tile and thread as the JSON form has it.
 */
export function decode(buffer) {
  if (!(buffer instanceof ArrayBuffer)) buffer = new Uint8Array(buffer).buffer;
  const view = new DataView(buffer);
  const magic = String.fromCharCode(...new Uint8Array(buffer, 0, 4));
  if (magic !== "F6S2") throw new Error(`the reply as bytes begins with ${magic}`);
  const [metaBytes, textBytes, n, s, r, t] = [4, 8, 12, 16, 20, 24].map((at) => view.getUint32(at, true));
  const utf8 = new TextDecoder();
  const four = (at) => (at + 3) & ~3;
  let at = 28;
  const meta = JSON.parse(utf8.decode(new Uint8Array(buffer, at, metaBytes)));
  at = four(at + metaBytes);
  const text = utf8.decode(new Uint8Array(buffer, at, textBytes));
  at = four(at + textBytes);
  const u32 = (count) => {
    const column = new Uint32Array(buffer, at, count);
    at += 4 * count;
    return column;
  };
  const nodeOff = u32(n);
  const firstSlot = u32(n);
  const firstRef = u32(n);
  const slotCode = u32(s);
  const refOff = u32(r);
  const threadA = u32(t);
  const threadB = u32(t);
  const u16 = (count, Kind = Uint16Array) => {
    const column = new Kind(buffer, at, count);
    at += 2 * count;
    return column;
  };
  const nodeLen = u16(n);
  const refLen = u16(r);
  const region = u16(n);
  const is = u16(n, Int16Array);
  const js = u16(n, Int16Array);
  at = four(at);
  const u8 = (count) => {
    const column = new Uint8Array(buffer, at, count);
    at += count;
    return column;
  };
  const ws = u8(n);
  const slotCount = u8(n);
  const refCount = u8(n);
  const kind = u8(n);
  const technical = u8(n);
  const slotA = u8(t);
  const slotB = u8(t);
  const stitch = u8(t);
  const codes = meta.regions.map((each) => each.region);
  const tiles = new Array(n);
  for (let k = 0; k < n; k++) {
    const first = firstRef[k];
    let written;
    if (kind[k] === 0) {
      written = text.substr(refOff[first], refLen[first]);
    } else {
      written = new Array(refCount[k]);
      for (let q = 0; q < refCount[k]; q++) written[q] = text.substr(refOff[first + q], refLen[first + q]);
    }
    const slots = new Array(slotCount[k]);
    for (let q = 0; q < slotCount[k]; q++) {
      const code = slotCode[firstSlot[k] + q];
      slots[q] = code === 0 ? null : `char:${String.fromCodePoint(code)}`;
    }
    tiles[k] = {
      node: text.substr(nodeOff[k], nodeLen[k]),
      kind: kind[k] === 0 ? "word" : "pattern",
      ord: k,
      i: is[k],
      j: js[k],
      w: ws[k],
      region: codes[region[k]],
      written,
      slots,
      technical: technical[k] === 1,
    };
  }
  const threads = new Array(t);
  for (let q = 0; q < t; q++) {
    threads[q] = {
      a: tiles[threadA[q]].node,
      b: tiles[threadB[q]].node,
      slot_a: slotA[q],
      slot_b: slotB[q],
      stitch: stitch[q] === 1,
    };
  }
  return {
    content_version: meta.content_version,
    tiles,
    regions: meta.regions,
    spans: meta.spans,
    lanes: meta.lanes,
    threads,
  };
}

/**
 * Whether two replies hold the same sheet: each tile's `node`, `kind`, `ord`, `i`, `j`, `w`,
 * `region` and `slots`, and the regions, spans, lanes and threads. 1 or 0.
 */
export function sameSheet(a, b) {
  if (!a || !b || a.content_version !== b.content_version) return 0;
  if (a.tiles.length !== b.tiles.length || a.threads.length !== b.threads.length) return 0;
  for (let k = 0; k < a.tiles.length; k++) {
    const s = a.tiles[k];
    const t = b.tiles[k];
    if (
      s.node !== t.node ||
      s.kind !== t.kind ||
      s.ord !== t.ord ||
      s.i !== t.i ||
      s.j !== t.j ||
      s.w !== t.w ||
      s.region !== t.region ||
      s.slots.length !== t.slots.length ||
      s.slots.some((slot, q) => slot !== t.slots[q])
    ) {
      return 0;
    }
  }
  for (let q = 0; q < a.threads.length; q++) {
    const s = a.threads[q];
    const t = b.threads[q];
    if (s.a !== t.a || s.b !== t.b || s.slot_a !== t.slot_a || s.slot_b !== t.slot_b || s.stitch !== t.stitch) return 0;
  }
  const same = (x, y) => JSON.stringify(x) === JSON.stringify(y);
  return same(a.regions, b.regions) && same(a.spans, b.spans) && same(a.lanes, b.lanes) ? 1 : 0;
}
