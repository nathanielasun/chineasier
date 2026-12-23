// How a named tile is shown (statement 13; the plan of round 5b, section 6, "The named tile"). The
// owner's answer to Q115 chose it: the tile is ringed in Azurite as a route's tile is ringed (file 08
// section 4.15 item 11, with section 4.6's ring when rounds 5b and 5c were built), and its word is
// written in the band beneath the stage, in the bundled face. This is the one place of that choice:
// where the owner's answer changes, this function is the code that changes, with one sentence of the
// sheet. Round 5c (the plan of round 5c, section 7) tries a heavier ring beside it: each named tile
// is given its ring, `thin` (section 4.6's when rounds 5b and 5c were built) or `heavy`, which the
// scene draws (`namedRing`).

/**
 * Shows `tile` (by `ord`) of `scene` as the named tile, with the ring `ring` (`thin`, round 5b's and
 * section 4.6's when rounds 5b and 5c were built, unless given, or `heavy`), or shows none where it
 * is -1. The ring is drawn from uniforms by the scene's next frame, and not where the tile is also
 * selected, since the thicker line round a selected tile stands in its place; the word is written in
 * the band in the face `face`, and nothing else is.
 */
export function showNamed(scene, tile, face, ring = "thin") {
  scene.named = tile;
  scene.namedRing = ring;
  const band = document.getElementById("note");
  band.textContent = "";
  if (tile < 0) {
    band.className = "";
    return;
  }
  const word = document.createElement("span");
  word.className = "named";
  word.style.fontFamily = `"${face}"`;
  const written = scene.reply.tiles[tile].written;
  word.textContent = Array.isArray(written) ? written.join(" ") : written;
  band.appendChild(word);
  band.className = "shown";
}
