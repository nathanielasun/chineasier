// The regions' marks (file 08 sections 4.2, 4.7 and 4.15): the designer's stand-in pictures,
// drawn once to a texture on their discs of Paper, and each mark's strength worked out in
// script for every frame by the three steps of 4.7, over every mark of the sheet.
//
// The harness has no pictures of its own: a mark's asset is `stand-in:<n>`, the place of its
// picture in the list below, which is the designer's mock-up's `PICTURES` (the plan of round
// five, section 5). Each is a line drawing on a box of 24, stroked in Ink 1.5 wide with round
// ends, as the mock-up strokes it: at 1.25 times for a region of the top level, which makes it
// 30 px across on a disc with a radius of 23 px, and at 0.9 times for a sub-region, about 22 px
// across on a disc of 16 px (4.7).

import { strength } from "./draw.js";

const PICTURES = [
  "M8 8A4 4 0 1 0 16 8A4 4 0 1 0 8 8M4 21C4 15 20 15 20 21",
  "M5 4H19A2 2 0 0 1 21 6V14A2 2 0 0 1 19 16H13L8 21V16H5A2 2 0 0 1 3 14V6A2 2 0 0 1 5 4",
  "M4 12H20M14 6L20 12L14 18",
  "M12 3L14 10L21 12L14 14L12 21L10 14L3 12L10 10Z",
  "M12 6C9 4 5 4 3 5V19C5 18 9 18 12 20C15 18 19 18 21 19V5C19 4 15 4 12 6ZM12 6V20",
  "M6 5V19M11 5V19M16 5V19M3 16L19 8",
  "M3 12A9 9 0 1 0 21 12A9 9 0 1 0 3 12M12 7V12L16 14",
  "M3 12L12 4L21 12M6 10V20H18V10",
  "M4 8L12 4L20 8V17L12 21L4 17ZM4 8L12 12L20 8M12 12V21",
  "M3 12H21C21 17 17 20 12 20C7 20 3 17 3 12ZM9 8C8 6 10 5 9 3M14 8C13 6 15 5 14 3",
  "M7.5 12A4.5 4.5 0 1 0 16.5 12A4.5 4.5 0 1 0 7.5 12M12 2V5M12 19V22M2 12H5M19 12H22M5 5L7 7M17 17L19 19M19 5L17 7M7 17L5 19",
  "M5 10V5H10M19 14V19H14",
];

/** A mark's disc and its picture's scale, for a region of the top level and for a sub-region. */
const TOP = { radius: 23, scale: 1.25 };
const SUB = { radius: 16, scale: 0.9 };
/** The ranges of file 08 section 4.16 that the marks read. */
export const SUBMARK_PX = [96, 144];
export const MARK_COVER = [0.6, 0.9];

/**
 * The pictures on their discs, two cells for each (the top level's, then a sub-region's), in
 * premultiplied RGBA, with the cell's side in device px. Cell `2n` holds picture `n` at the top
 * level's size and `2n + 1` at a sub-region's.
 */
export function drawPictures(ratio) {
  const cell = Math.ceil((2 * TOP.radius + 4) * ratio);
  const count = PICTURES.length * 2;
  const perRow = Math.ceil(Math.sqrt(count));
  let side = 1;
  while (side < perRow * cell) side *= 2;
  const canvas = document.createElement("canvas");
  canvas.width = side;
  canvas.height = side;
  const context = canvas.getContext("2d", { willReadFrequently: true });
  PICTURES.forEach((d, n) => {
    const path = new Path2D(d);
    for (const [k, size] of [
      [2 * n, TOP],
      [2 * n + 1, SUB],
    ]) {
      const cx = (k % perRow) * cell + cell / 2;
      const cy = Math.floor(k / perRow) * cell + cell / 2;
      context.setTransform(1, 0, 0, 1, 0, 0);
      context.fillStyle = "#f3f4f2";
      context.beginPath();
      context.arc(cx, cy, size.radius * ratio, 0, 2 * Math.PI);
      context.fill();
      const s = size.scale * ratio;
      context.setTransform(s, 0, 0, s, cx - 12 * s, cy - 12 * s);
      context.strokeStyle = "#000000";
      context.lineWidth = 1.5;
      context.lineCap = "round";
      context.lineJoin = "round";
      context.stroke(path);
    }
  });
  const image = context.getImageData(0, 0, side, side).data;
  const rgba = new Uint8Array(image.length);
  for (let i = 0; i < image.length; i += 4) {
    const a = image[i + 3];
    rgba[i] = Math.round((image[i] * a) / 255);
    rgba[i + 1] = Math.round((image[i + 1] * a) / 255);
    rgba[i + 2] = Math.round((image[i + 2] * a) / 255);
    rgba[i + 3] = a;
  }
  canvas.width = 0;
  canvas.height = 0;
  return { rgba, side, cell, perRow };
}

/** The texture of the pictures, as PixiJS takes it. */
export function pictureSource(PIXI, pictures) {
  return new PIXI.BufferImageSource({
    resource: pictures.rgba,
    width: pictures.side,
    height: pictures.side,
    format: "rgba8unorm",
    alphaMode: "no-premultiply-alpha",
    scaleMode: "linear",
    autoGenerateMipmaps: false,
    label: "pictures",
  });
}

/**
 * The marks of a sheet, in the order of the regions' codes: each region that has a mark, with
 * its place, its disc, the shorter side of the box round the blocks of its tiles (its
 * sub-regions' included), and the marks of its sub-regions.
 */
export function marksOf(reply) {
  const regions = reply.regions;
  const index = new Map(regions.map((r, k) => [r.region, k]));
  // The box round each region's blocks, its sub-regions' included.
  const box = regions.map(() => ({ x0: Infinity, x1: -Infinity, y0: Infinity, y1: -Infinity }));
  for (const tile of reply.tiles) {
    for (let k = index.get(tile.region); k !== undefined; ) {
      const b = box[k];
      b.x0 = Math.min(b.x0, tile.i);
      b.x1 = Math.max(b.x1, tile.i + tile.w);
      b.y0 = Math.min(b.y0, 2 * tile.j);
      b.y1 = Math.max(b.y1, 2 * tile.j + 2);
      const parent = regions[k].parent;
      k = parent === null ? undefined : index.get(parent);
    }
  }
  const order = regions
    .map((r, k) => ({ r, k }))
    .filter(({ r }) => r.marks.length > 0 && r.x !== null && r.y !== null)
    .sort((a, b) => (a.r.region < b.r.region ? -1 : a.r.region > b.r.region ? 1 : 0));
  const markOf = new Map(order.map(({ r }, m) => [r.region, m]));
  return order.map(({ r, k }) => {
    const top = r.parent === null;
    const picture = Number(String(r.marks[0].asset).split(":")[1]);
    const b = box[k];
    return {
      region: r.region,
      x: r.x,
      y: r.y,
      top,
      radius: top ? TOP.radius : SUB.radius,
      cell: 2 * picture + (top ? 0 : 1),
      side: Math.min(b.x1 - b.x0, b.y1 - b.y0),
      children: regions.filter((c) => c.parent === r.region && markOf.has(c.region)).map((c) => markOf.get(c.region)),
    };
  });
}

/**
 * Each mark's own strength at `p`, by 4.7's three steps, into `own`: a region of the top level
 * begins at 1 and a sub-region at its strength by `submark_px`; each sub-region's mark takes
 * its share away; and each earlier mark, as far as it is there, covers it by `mark_cover`.
 */
export function ownStrengths(marks, p, own) {
  const sub = (m) => strength(SUBMARK_PX[0], SUBMARK_PX[1], m.side * p);
  for (let a = 0; a < marks.length; a++) {
    const m = marks[a];
    let s = m.top ? 1 : sub(m);
    for (const c of m.children) s *= 1 - sub(marks[c]);
    for (let b = 0; b < a; b++) {
      const e = marks[b];
      const apart = (Math.hypot(m.x - e.x, m.y - e.y) * p) / (m.radius + e.radius);
      s *= 1 - own[b] * (1 - strength(MARK_COVER[0], MARK_COVER[1], apart));
    }
    own[a] = s;
  }
  return own;
}
