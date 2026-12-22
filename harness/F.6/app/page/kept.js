// The values that the owner kept in round 5a's sitting (session 2026-12-20T13-35-25Z), which
// file 08 section 4.16 now holds: the one home of the four numbers that every part of round 5b
// runs on (the plan of round 5b, section 1). The atlas is drawn at their height in every start.
// The reading part of round 5a keeps its own starting values, 4.16's of before (6 to 8, 0.92,
// 0.5), and scales its characters from this atlas where it is run again.

/** `read_px` from 5.25 to 7 px to a unit, a character 0.8 units high, and `unmet_ink` 0.3. */
export const KEPT = Object.freeze({ readLow: 5.25, readHigh: 7, height: 0.8, unmet: 0.3 });

/**
 * `family_rest_ms`, file 08 section 4.16's value, in ms: 150, the value the owner kept in round 5b's
 * sitting, in every round of every start from round 5c's code on (the plan of round 5c, section 1).
 * Round 5b's sitting began at 180, its value then; `reckon.py` keeps that number for statement 14.
 */
export const FAMILY_REST_MS = 150;

/** `fade_ms`, file 07's, in ms. */
export const FADE_MS = 150;

/**
 * The rule in force for a click (the plan of round 5d, section 2, "The rule in force for a click, and
 * why", and the lead's decision D1): the tile a press picks. `at_press` is the tile the blue line stands
 * on at the press; `back300` is the take-back reckoned back from the press (`TAKE_BACK`, with its own
 * W). This is the one place the rule is chosen: the owner's word, or the sitting's figures, change it
 * here and nowhere else. Every click's line names the rule it was taken under (`rule`), and the picker
 * takes it from `ruleOf` (`select.js`) alone, which gives the other value only to a scripted run's
 * leg whose entry asks for it.
 */
export const CLICK_RULE = "at_press";

/**
 * The take-back (the owner's answer Q125; the plan of round 5d, section 2, "The take-back, exactly"),
 * in force at a lift in round 5d's legs, and reckoned back from every press with a touch in hand for
 * the candidates of its line: `w`, how far back it looks, in ms; `x`, the path under which the finger
 * travelled in that time, and `e`, the depth under which it stayed outside the earlier tile's block,
 * both in millimetres of the trackpad. Starting values, from the replay of round 5c's sitting.
 */
export const TAKE_BACK = Object.freeze({ w: 300, x: 1.5, e: 0.2 });

/**
 * The lighter plate, the mark P of round 5d (the plan of round 5d, section 4): the share of the way to
 * Blank by which the fill of a plate filled with a scale value is veiled, `c + 0.35 × (255 − c)` in each
 * sRGB channel, rounded. A trial value, not the owner's "slight": the least veil that moves the lightest
 * plate of the scale, the value 1, by the scale's smallest step.
 */
export const PICK_VEIL = 0.35;

/**
 * Azurite light, `#8EACD4`: Azurite and Blank half and half, in sRGB. The colour of the mark R of round
 * 5d, the light blue ring just inside the plate's edge (the plan of round 5d, section 4).
 */
export const AZURITE_LIGHT = 0x8eacd4;

/**
 * The taps of every leg of round 5d (the owner's answer Q127; the plan of round 5d, sections 1 and 6):
 * form 3, a fast crossing thinned to a tap each `gap_ms` at most, for every word; `slow_ms` and `soft`,
 * which form 3 never uses, written so that every `taps` line says what 5c's lines said of them; and no
 * tap at the stops. No key of 5d changes them.
 */
export const TAPS_D = Object.freeze({ form: 3, gapMs: 60, slowMs: 100, stops: false, main: "alignment", soft: "levelChange" });

/**
 * The ends of `marks_px` and `p_far` that follow `read_px` (file 08 section 4.16): `marks_px`
 * ends where `read_px` begins, its lower end is two thirds of its upper end, and `p_far` is that
 * lower end. From KEPT, they are 3.5 to 5.25, and 3.5.
 */
export const marksOf = (v) => ({ marksLow: (v.readLow * 2) / 3, marksHigh: v.readLow, pFar: (v.readLow * 2) / 3 });
