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
 * The ends of `marks_px` and `p_far` that follow `read_px` (file 08 section 4.16): `marks_px`
 * ends where `read_px` begins, its lower end is two thirds of its upper end, and `p_far` is that
 * lower end. From KEPT, they are 3.5 to 5.25, and 3.5.
 */
export const marksOf = (v) => ({ marksLow: (v.readLow * 2) / 3, marksHigh: v.readLow, pFar: (v.readLow * 2) / 3 });
