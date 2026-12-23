# `06.6` Pitch

1. **On a synthetic glide both trackers stay within half a semitone of the truth**: each
   tracker of the pair that `load` makes from the repository's models folder, called by
   itself on a voice-like tone that glides up and one that glides down within the range it
   is given, reads within half a semitone of the pitch the tone has at each frame, the
   frames at the very edges of the sound apart. `track` on the same sound gives tracked
   frames whose values are within half a semitone too, at one frame every `frame_ms`, and
   the same curve when it is called a second time. Without a pair, and before any `load`,
   `track` raises.
   - test
2. **Where one is made to jump an octave, those frames are dropped**: with two trackers of
   the test's own, a jump that lasts less than `creak_min_ms`, or that falls where the
   sound is more than `creak_level_db` under its loudest, is dropped, the frames on either
   side keep their values, and `readings` holds what each read. A difference of exactly
   `tracker_agree` is agreement, and a little more is not.
   - test
3. **A stretch of synthetic creak is marked, not dropped**: a stretch of `creak_min_ms` or
   more, loud enough by `creak_level_db`, in which the voicing breaks after tracked voice
   or one tracker reads `creak_ratio` of the other or less, is marked as creak. A shorter
   one is not, nor is a quiet gap, nor a loud stretch without a reading before any tracked
   voice. `mark_creak` marks a part by that part's own loudest and leaves the frames
   outside it as they were.
   - test
