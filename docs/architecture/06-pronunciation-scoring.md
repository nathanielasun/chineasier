# 06 Pronunciation scoring

Shared names come from [00-contracts.md](00-contracts.md). What is to be said, and how it is
said after tone changes, comes from [01-knowledge-graph.md](01-knowledge-graph.md). The clip
a learner imitates, its pitch curve and the tone bands come from
[05-reference-audio.md](05-reference-audio.md). What an answer means for memory is decided in
[02-learner-model.md](02-learner-model.md). This file defines how the learner's voice is
recorded, how a spoken answer is judged, and what comes back to be shown.

Decisions taken for this module, over two rounds of questions and three research passes:

| Topic | Decision |
|---|---|
| Three verdicts | A spoken answer is right, wrong, or can't tell. It is wrong only when the scorer is confident. A can't-tell answer is kept and counts as no evidence either way. A recording too quiet or too noisy to judge is asked again. None of this may cost speed: all three come from one scoring pass. |
| The learner's pitch scale | No set-up step. The program learns the middle of the learner's voice from their first spoken answers, and takes the width of the scale from the native reference voices. Until the middle is known it says can't tell more often. A voice check in settings sets it at once. Accepted for now, to be looked at again after the hands-on test on the learner's own voice. |
| One fixed bar | A tone is right when a listener would hear the tone intended. The bar does not rise with progress or drop with difficulty. How close the learner is to the model is shown apart, and never changes right or wrong. |
| Height counts | A first tone has to sit high in the learner's voice and a fourth has to start high. Shape alone is not enough. |
| Third tone | Low is enough: level, falling a little or dipping, creaky or not. The rise at the end is never required. |
| Consonants and vowels | Not judged, and nothing said about them, until their scorer has passed its tests on recordings whose content is known and the learner switches it on. Until then a spoken answer is judged on tone alone. |
| Hearing your own voice | On request only. One key plays the learner's recording and then the model. It is pointed out after a wrong or can't-tell answer and never plays by itself. |
| What corrects | The model's sound is the main correction: hear it again, try again. The learner's pitch curve over the model's appears after a wrong answer, and on request after a right one. Where the voice has no pitch the curve is bridged, so a gap does not read as a fault. |
| A Mandarin speaker | Never required, as in file 05. Every test of a scorer here runs without one. |

## 1. Purpose and boundaries

**Owns**

- Reading the microphone, and the recording kept for every spoken answer.
- Deciding when a recording begins and ends, and whether it can be judged at all.
- The learner's pitch scale: how it is found, stored and replaced.
- The scorer `speech.say`: a verdict for each syllable's tone, and later for its consonant
  and vowel.
- The speech service: the Python process that scores, its messages and its life cycle.
- What a result carries for feedback: the curves, the tone that was heard, the kind of fault.
- The tests that show a scorer can be trusted, with no Mandarin speaker.
- The forced choice between a syllable and its near-misses that file 05 asks for on clips
  too short to recognise.
- The path by which scoring moves into Rust.

**Leaves to others**

- What is to be said, and its tone changes (file 01). This file only reads `spoken_reading`
  and `spoken_alt`.
- The reference clips, their curves and each voice's range (file 05). The tone bands are
  one table, kept in file 05 section 4.5 and shared; what this module changed in it is
  listed in 4.7.
- What an answer means for memory, fluency and mix-ups (file 02).
- When a spoken exercise is asked, what the learner sees and which keys they press (file
  07). This file says what is returned to be drawn, not how it is drawn.

## 2. Data it owns

### 2.1 The recording

One file for each spoken answer, in the form file 00 section 7.2 lays down: FLAC, one
channel, lossless, at the microphone's own sample rate, with nothing done to the sound.

- Samples are written as 24-bit integers.
- The file holds everything from the moment the microphone opened to the moment it closed.
  Nothing is trimmed. Where the speech starts and ends is worked out by the scorer and can
  be worked out again.
- Its tags record what cannot be recovered from the sound: `CAPTURE_FORMAT` (1), `DEVICE`
  (the input device's name), `MIC_MODE` (the microphone mode the system reported, or
  `unknown`), and `OPENED_AT`.

| File | Holds |
|---|---|
| `{attempt_id}.flac` | The recording an attempt was scored on. |
| `{attempt_id}.t1.flac`, `.t2.flac` | Takes set aside because they could not be judged (4.3). Kept, like every recording. |
| `{calibration_id}.flac` | A voice check (4.6). |

All three sit in the profile's `captures/` folder.

### 2.2 The learner's pitch scale

Rows of the `calibration` table that file 00 section 6 names. A row is written once and
never edited.

| Field | Meaning |
|---|---|
| `calibration_id`, `measured_at` | |
| `device` | The input device in use when it was made. |
| `basis` | `provisional` (not enough speech yet), `running` (learned from spoken answers) or `voice_check` (from the check in settings). |
| `middle_hz` | The middle of the learner's voice: the median pitch of their voiced speech. Null while provisional. |
| `low_hz`, `high_hz` | The ends of the scale: the middle less `scale_below` semitones, and plus `scale_above`. Null while provisional. |
| `scale_below`, `scale_above` | The widths in force when the row was made. |
| `voiced_ms`, `syllables` | How much speech the row rests on. |
| `hist` | The pooled pitch histogram it was worked out from, in half-semitone steps (4.6). |
| `params_version` | |

**The calibration in force** is the newest row whose basis is not `provisional`. An attempt
records its ID. While none exists, an attempt's `calibration_id` is null and the scorer is
told the scale is provisional.

### 2.3 The scorer's result

The scorer is `speech.say`. Its output fills the attempt's `score`, `correct` and `detail`,
and one attempt part for each judged syllable of a word or phrase.

| Verdict | `score` | `correct` |
|---|---|---|
| `right` | The lowest score among the syllables asked for. At least 0.5. | 1 |
| `wrong` | The same. Below 0.5. | 0 |
| `unsure` (can't tell), `unusable` | Null | Null |

The pass mark of every spoken exercise is 0.5. It is fixed here, because the bar is one
bar. File 07 declares it and may not move it.

`detail`, to the outline in file 00 section 5.8:

| Level | Fields |
|---|---|
| Whole answer | `scorer`, `scorer_version`, `params_version`, the `content_version` of the reference, `calibration_id`, `verdict`, `reasons`, `reference` (the asset ID of the clip the answer was lined up with and is drawn against), `saying` (which accepted saying fitted best: 0 for `spoken_reading`, then the entries of `spoken_alt`), `speech` (its start and end in the file), `level_db`, `noise_db`, `clipped`, `voiced_ms`, `pitch_hist`, `align_cost`, and `ms`, the time scoring took. |
| Per syllable | `sound` (the node expected), `asked`, `span`, `voiced_ms`, `tone` (the tone expected, 1 to 5), `verdict`, `reasons`, `heard_tone`, `heard` (the sound node of the same syllable in the tone heard, where one is built), `score`, `margin`, `faults`, `features` (4.7), and `curve`: `curve_points` values on the learner's scale, null where the voice had no pitch. |
| Per syllable, with the sound scorer on | `sound_verdict`, `sound_heard` (the near-miss that was said), `sound_part` (`opening` or `rest`), `sound_margin`. Absent while it is off. |

Faults, named so that the correction can show the right thing:

| Fault | Meaning |
|---|---|
| `too_low`, `too_high` | Height: the tone sat or started lower, or higher, than it must. |
| `not_level` | A first tone that moved. |
| `not_rising`, `rises_late` | A second tone that stayed flat or fell; or one that dipped first, as a third does. |
| `not_low` | A third tone that never reached the bottom of the voice. |
| `not_falling` | A fourth tone that did not fall far enough. |
| `too_long` | A neutral syllable given the length of a full one. |

Reasons for `unsure`: `provisional`, `trackers`, `too_short`, `alignment`, `doubt`. Reasons
for `unusable`: `silent`, `too_quiet`, `clipped`, `noisy`, `cut_off`, `interrupted`.

**Attempt parts.** For a word or phrase, one for each asked syllable whose verdict is
`right` or `wrong`: `node_id` is the sound, `skill` is `speak`, with the syllable's score
and correctness and `whole` 0. A syllable that could not be judged gives no part. A
question about a sound itself has no parts.

### 2.4 In the learner's profile

Two preferences, read and changed through file 02's preference commands:

| Key | Values |
|---|---|
| `speech.use` | `on` (the default) or `off`. Off, the microphone is never opened. |
| `speech.sounds` | `off` (the default) or `on`. It can be set to `on` only once the sound scorer has passed its tests (4.9). |

The input device is a setting of the installation, in `settings.json`, as file 00 lays
down. So is the command that starts the speech service.

### 2.5 Settings

Every threshold is a named value in one table (4.15), versioned as `params_version`. A
result records the version it used.

## 3. Interfaces

### 3.1 Voice commands (UI to Rust)

The Rust core holds the microphone. The web view never touches it, and receives only a
level for drawing.

| Command | Does |
|---|---|
| `voice_begin(attempt_id, reference)` | Opens the microphone for an attempt and starts recording. `reference` is the asset ID of the clip being imitated, which sets the longest the recording may run. Returns the device's name and sample rate. Fails with `no_microphone`, `permission_denied`, `busy` or `off`. |
| `voice_stream(channel)` | Opens the channel on which live events arrive (below). |
| `voice_end()` | Stops the recording if it is still running, writes the file, and returns its path, the attempt's signals, and whether the take can be judged, with the reason if not. |
| `voice_retake()` | Sets the last take aside under its own name and opens the microphone again for the same attempt. |
| `voice_give_up()` | Records "don't know". Writes the file if anything was said. |
| `voice_abort()` | Stops and deletes the unfinished take. For leaving an exercise: no attempt follows. |
| `voice_check_begin()` / `voice_check_end()` | Records a voice check and returns the new calibration (4.6). |
| `voice_feedback(attempt_id)` | What file 07 draws for an answer (4.12). |
| `voice_play(attempt_id)` | The learner's own recording for playback: a URL on the app's scheme, and the gain that brings it to the loudness of the clips (4.12). |

Live events on the channel: `level`, ten times a second; `speech_started`; `speech_ended`;
`stopped` with a reason (`key`, `quiet`, `max_length`, `no_speech`, `focus`, `error`);
`paused`, when speaking is paused for the session (4.3).

### 3.2 Scoring commands

| Command | Returns |
|---|---|
| `speech_score(capture_path, expected, calibration)` | Score, correctness, detail and attempt parts for a saved recording; neither score nor correctness when the verdict is `unsure` or `unusable`. |
| `speech_status()` | Whether the service is up, its scorers and their versions, and whether the sound scorer is installed and has passed its tests. |
| `speech_calibration()` | The calibration in force, or that the scale is still provisional. |

`expected` names the node asked about; the syllables as said, each with its sound node;
the other accepted sayings; which syllables are asked for; and the reference clip. The
lesson engine builds it from file 01's `sounds` and `phrase` and from the attempt's prompt.
The syllables are a spelling. They pass from the Rust core to the service and never to the
web view.

Inside the `speech/` package the same work is four pure functions: `track(audio, range)`,
`align(audio, reference)`, `judge(curve, tone, place, scale, params)` and
`choose(audio, span, candidates)`. None reads a clock, a file or a setting other than what
is passed in. Rescoring an old attempt is a call with newer parameters.

### 3.3 Messages to the speech service

One JSON message per line each way, as file 00 section 9 lays down. Audio is passed by file
path.

```json
{ "id": "r41", "op": "score", "audio": "/…/captures/2026/11/0193a7….flac",
  "expected": { "syllables": ["ni2", "hao3"], "alts": [], "asked": [0, 1] },
  "reference": { "audio": "/…/media/3f9c….flac", "spans": [[40, 310], [310, 720]] },
  "scale": { "low_hz": 92.6, "high_hz": 185.3 },
  "sounds": false, "params_version": 3 }
```

```json
{ "id": "r41", "ok": true, "scorer": "speech.say", "scorer_version": "0.3",
  "verdict": "wrong", "score": 0.15, "syllables": [ { "tone": 2, "verdict": "wrong" } ],
  "ms": 140 }
```

- The first line the service writes is `{ "ready": true, … }` with its scorer names and
  versions and `sound_ready`.
- Operations: `score`, `voice_check`, `ping`, `shutdown`, and two for the pipeline,
  `clip_tone` and `clip_choose` (4.11).
- `scale` is null while the calibration is provisional.
- An error has the shape `{ code, message, detail }` of file 00.

### 3.4 What this module calls

- The `graph` crate (file 01): `sounds`, `phrase`, `close_sounds`, `assets`, `voices`,
  `frames`, `node`.
- The learner model (file 02): `learner_preference_get`; `learner_calibration` and
  `learner_record_calibration`, which read and append calibration rows; and
  `learner_record_rescore`, for an attempt stored unscored and scored when the service
  returns.
- Nothing in file 05 is called. The clip an answer is compared with is the one named in the
  attempt's prompt.

The lesson engine carries a result from `speech_score` to `learner_record_attempt`.

### 3.5 Order of work for one answer

```
prompt clip ends → voice_begin → speech → (quiet, key or limit) → voice_end
   → recording on disk → [voice_retake while it cannot be judged]
   → speech_score → learner_record_attempt → voice_feedback
```

The recording is on disk before anything is scored or stored, as file 02 requires.

## 4. Internal design

### 4.1 Reading the microphone

- **In the Rust core, not in the web view.** The core opens the input through the plain
  hardware audio unit. Apple's voice processing, which carries echo cancellation, automatic
  gain and the microphone modes, attaches only to its own voice unit, which is never
  opened. So the sound is as the microphone delivered it. A web view records through the
  voice unit unless echo cancellation is switched off, and has open defects even then.
- **Which device.** The one named in `settings.json`, and the built-in microphone by
  default: not whatever the system has as its current input. A Bluetooth headset drops to
  a low-quality mode while its microphone is open, so one is used only if the learner
  chose it.
- **Evidence.** The microphone mode the system reports is written into the recording's
  tags, so that a strange recording can later be told from a strange voice.
- **Samples** arrive at the device's own rate and are held in memory. A spoken answer is a
  few seconds long, so the file is encoded once, when the recording stops. A device with
  more than one channel is recorded from its first.
- **Permission.** macOS asks once. The usage text sits in the app's `Info.plist`; without
  it the system ends the app. Refused, `voice_begin` fails with `permission_denied`, the
  lesson goes on without speech, and the learner is told where to allow it.

### 4.2 When the microphone opens and closes

- **It opens when the prompt has finished.** The lesson engine calls `voice_begin` at the
  end of the clip, which file 05 section 4.11 makes known. The learner need not wait for
  anything: recording has begun before they speak, so the start of a word is never cut.
- **The room's quiet** is the lowest level seen over any 100 ms so far. No silent stretch
  is asked for.
- **Speech has started** when the level stays `speech_rise_db` above that for
  `speech_min_ms`.
- **It closes** on the first of these:
  - quiet for `end_silence_ms` after speech;
  - the done key, which ends it at once;
  - the longest it may run: `max_length_factor` times the length of the reference clip,
    plus `max_extra_ms`;
  - nothing said within `no_speech_ms`.
- This rule is deliberately crude. It only decides when to stop, runs in the core, and
  works with the speech service down. The scorer finds the exact bounds afterwards (4.4).

**Signals** of file 00 section 5.6, for a spoken answer:

| Signal | Definition for speech |
|---|---|
| `first_action_ms` | From the start of the prompt to the start of speech. |
| `active_ms` | From the start of speech to its end. Recorded, and not held against the learner: speaking slowly is not a fault (file 02). |
| `pauses` | Quiet stretches inside the speech longer than `pause_ms`. Count and total length. |
| `interruptions` | Times the recording was broken off because the window lost focus. Count and total length. |
| `retakes` | Times the answer was recorded again because a take could not be judged (4.3). |
| `device` | Null. |

`changes`, `undos` and `restarts` do not apply. `replays` and `prompt_ms` come from the
lesson engine.

### 4.3 Whether a recording can be judged

The core answers this the moment a recording stops, from measures that need no model.

| Reason | Test |
|---|---|
| `silent` | No speech was found. |
| `too_quiet` | The speech's level is under `min_level_db`. |
| `clipped` | Runs of `clip_run` or more samples at full scale. |
| `noisy` | The speech stands less than `min_snr_db` above the room's quiet. |
| `cut_off` | Speech was already under way when the microphone opened, or still under way when the recording reached its limit. |
| `interrupted` | The window lost focus, or the device went away, during the recording. |

- **A take that cannot be judged is asked again at once**, with a mark that says why.
  It uses up no try. The file is kept under its own name and `retakes` goes up by one.
- **After `retake_max` retakes** the attempt is stored as it is: unscored, with the verdict
  `unusable`. The lesson moves on.
- **After `unusable_run` such attempts in a row** speaking is paused for the session. The
  core sends `paused`, spoken questions stop being asked, and the learner is shown why and
  can switch them back on. A noisy room should cost a minute, not a lesson.

### 4.4 Finding the syllables

**The bounds of the speech** are found by a small voice-activity model run on a copy of the
recording at 16 kHz, widened by `vad_pad_ms` at each end so that a soft start such as `s` or
`h` is not lost. Its usual settings throw out any speech shorter than a quarter of a
second, which a single syllable can be, so the minimum is set to `vad_min_speech_ms`.

**The syllables** are found in one of two ways.

- **One syllable**: the voiced stretch inside the bounds.
- **Several**: the recording is lined up with the clip the learner imitated. Both say the
  same syllables, and the clip's own syllable spans are stored with it (file 05). The two
  are compared frame by frame on the shape of their spectra, the best path between them is
  found, and the clip's boundaries are carried across it onto the recording.
  - This needs no acoustic model, and no judgement of what was said.
  - The average cost along the path is `align_cost`. Above `align_cost_max` the two do not
    match: the learner said something else, or too little of it. Every syllable is then
    `unsure`, with the reason `alignment`. The tone scorer cannot say a different word was
    said, only that it cannot find this one.
- **The reference clip** is the one the learner has just heard. Where the question played
  none, as when a word is read aloud from its characters, it is the clip `audio_model`
  would play to correct it. The lesson engine names it in `expected`.
- **A frame.** Both syllables are found. Only the neutral one is asked for, and the carrier
  serves as its measure (4.7).

### 4.5 The pitch curve

- **Two trackers that must agree**, as for the clips in file 05, and for the same reason:
  one tracker's octave errors would pass as tones. Pitch is tracked every `frame_ms`.
  Where the two differ by more than `tracker_agree`, that instant is thrown out. A
  syllable left with less than `voiced_min` of its voiced length, or with less than
  `voiced_min_ms` in all, is `unsure`, with the reason `trackers` or `too_short`.
- **Where to look.** Once the middle of the voice is known, the trackers search from
  `search_below` semitones under it to `search_above` over it. Before that they search the
  whole range of human voices, which is where octave errors are likeliest.
- **Creak.** A third tone often breaks into a low rattle, and so does the bottom of any
  low stretch. Where voicing breaks, or one tracker reads half the other, while the sound
  goes on at strength, that stretch is marked as creak. It is evidence of a low pitch, not
  a gap.
- **The later part counts.** A tone is judged from `judge_from` of the way through its
  voiced stretch, as in file 05. The research puts numbers on why: the tone before pulls
  the start of a syllable by as much as 35 Hz, and its end by 4 to 7.
- **For drawing**, the curve is smoothed lightly and carried across each stretch with no
  pitch. Those stretches are flagged, so that file 07 can draw them differently. For
  judging, nothing is filled in.

### 4.6 The learner's scale

Tones are judged on the same 0 to 5 scale as the clips. For a reference voice the scale
runs between the 5th and 95th percentile of that voice's own pitch. For a learner that
cannot be done: a beginner's commonest fault is height, a voice kept flat in the middle,
and a scale stretched over whatever range they produce would call it correct.

- **Only the middle is the learner's.** It is the median pitch of their voiced speech,
  which one study found settles after about ten seconds of talk.
- **The width is the natives'.** `scale_below` and `scale_above` say how far a reference
  voice's 5th and 95th percentiles lie under and over its own median, in semitones,
  averaged over the reference voices. The learner's scale runs that far each side of their
  middle. A value may fall outside 0 to 5, and is judged as it is.
- **No set-up step.** Every recording that can be judged adds its pitch histogram to a
  pool, whatever its verdict. When the pool holds `calib_min_voiced_ms` of voiced speech
  from at least `calib_min_syllables` syllables in `calib_min_tones` different expected
  tones, its median becomes the middle and a `running` row is written. The spread of tones
  is asked for because one tone alone sits high or low and would put the middle in the
  wrong place.
- **It keeps adjusting, slowly.** Older speech fades from the pool with a half-life of
  `calib_window_ms` of voiced speech. A new row is written when the middle has moved by
  `calib_shift` or more. A cold, or a voice that settles as the learner relaxes, is
  followed within a session or two.
- **Across sessions** the pool is carried by the newest row's `hist`. While still short of
  speech, a `provisional` row is written at the end of a session for that purpose alone.
- **The voice check** in settings records about ten seconds of the learner talking, in any
  language, and writes a `voice_check` row at once. It is never required.

**While the scale is provisional** height cannot be judged, so only shape is.

- A second or a fourth tone can be right on its shape alone.
- A first tone and a plain low third tone are both level, and only height separates them.
  They come out `unsure`, with the reason `provisional`, unless the shape is plainly
  another tone's, which is `wrong`, or a third tone creaks or dips, which is `right`.

This is where the first dozen or so syllables of a new learner fall.

### 4.7 Judging a tone

**The bands** are the table of file 05 section 4.5, shared by both files, so that a learner
is held to what the clips are held to. This module made three changes to it, each to keep
one tone from passing as another:

- a second tone must end at 3.0 or above, with its lowest point in the first half of the
  judged stretch;
- a third tone must stay at or below 2.0 for at least `t3_low_share` of the judged stretch;
- a fourth tone's peak must come in the first half.

Five things about a learner are not in that table.

**1. The measures.** For each syllable, over the judged stretch: its values at the start and
the end, its lowest and highest, its mean, where the lowest and the highest fall, and
whether it creaked. These are the `features` of the result.

**2. The margin.** Each condition of a band is met or missed by some distance on the scale.
A condition on a share or a place is put on the same footing by multiplying it by five.
A tone's margin is the smallest margin among its conditions: positive inside the band, zero
at its edge, negative outside.

**3. The verdict.** All four tones are measured, and `heard_tone` is the one that fits best.

| Verdict | When |
|---|---|
| `right` | The margin of the tone expected is zero or more, and that tone either fits best or comes within `near_best` of the one that does. |
| `wrong` | The margin of the tone expected is `-doubt_margin` or less. |
| `unsure`, with the reason `doubt` | Anything between. |

- The doubt lies on one side only. An answer just over the bar is right, and one just
  under it is can't tell. That is the lean the first decision asks for.
- `heard_tone` is given only when some tone's margin is zero or more. A flat voice in the
  middle of the scale is no tone at all: it is wrong for a first tone, as `too_low`, and
  nothing is named as heard.
- `heard` names a sound node only where the same syllable in the tone heard is a built
  sound. File 02 records a mix-up from it.

**4. The third tone.** At the end of an answer it passes when it is low, however it gets
there. Before another syllable it passes as the low tone file 05 calls for, or as a fuller
dip, which is how a careful speaker may say it. A rise at the end is neither needed nor a
fault.

**5. The neutral tone** is not put to a band. Its pitch depends on the tone before it, and
what marks it is that it is short and light. It is judged on its length against the
syllable before it: `right` at `neutral_len_right` or less, `wrong`, as `too_long`, at
`neutral_len_wrong` or more, and `unsure` between. One study found a neutral syllable
about 61 percent as long as a full one.

**Other sayings.** An answer is judged against `spoken_reading` and against each entry of
`spoken_alt`, and the saying that fits best stands. Nothing else is accepted in place of a
tone change. Two third tones said as two low tones are wrong, as they would be to a
listener.

**The score** of a syllable is 0.5 plus its margin divided by twice `margin_full`, kept
within 0 and 1: 0.5 at the edge of the band, 1 when it is `margin_full` inside. A neutral
syllable's score runs from 1 at half the length of the syllable before, through 0.5 at
`neutral_len_right`, to 0 at `neutral_len_wrong`.

### 4.8 The verdict on an answer

Only the syllables asked for count.

| Syllables | Answer |
|---|---|
| All `right` | `right` |
| Any `wrong` | `wrong`, whatever the others are |
| None `wrong`, at least one `unsure` | `unsure` |

- The answer's score is the lowest among its judged syllables, so a word is as good as its
  weakest syllable.
- A can't-tell answer is stored with no score. File 02 treats it as it treats any attempt
  no scorer could judge: no grade, no fluency, nothing learned. Its recording is kept, and
  a better scorer may judge it later through a rescore.
- A can't-tell answer shows the model again and moves on. It does not ask the learner to
  repeat: only a recording that could not be judged at all does (4.3).

### 4.9 Consonants and vowels

Judging these is the harder problem, and the research is plain about it. The best
published scorers of this kind, trained on native speech, wrongly reject about a quarter
of learners' correct sounds while still letting through one wrong sound in ten. No open
set of English-speaking learners with their errors marked exists to tune one against. And
in one study of 305 beginners, 32 percent of tones were wrong against 5 percent of
consonants and vowels. So tone is judged first, and this scorer waits.

**Off until proven.** While `speech.sounds` is `off` the scorer is not run, the result
carries no field about consonants or vowels, and nothing is shown or said about them.

**The method**, when it runs: for each syllable, the sound expected is scored against its
near-misses over that syllable's span, and the best is taken.

- The near-misses are file 01's `close_sounds`, with the tone held the same: the same
  syllable with an easily confused opening consonant or ending.
- File 01 had left one comparison to this file: pairs of consonants that never stand
  before the same rest of syllable. They are the commonest errors of all. Raters heard
  beginners' `zh` as `j` 37 percent of the time, `ch` as `q` 35, and `sh` as `x` 22. File
  01's lists now carry these three pairs, compared across a table of matching rests in
  `phonology.toml`: `zha` against `jia`, `zhu` against `ju`. The vowel pair `u` and `ü`,
  as in `lu` and `lü`, has joined the endings. So `close_sounds` returns them all.
- A sound is `wrong` only when a near-miss beats it by `sound_sure_margin` or more.
  Otherwise nothing is said, which is the same lean as for tones.

**Which model** is settled by test, not here. The candidates the research found:

| Candidate | What it gives | Known limits |
|---|---|---|
| A small keyword-spotting model, 12 MB, whose units are opening consonants and toned rests of syllable, scored directly for each candidate | A score for each candidate, so a margin | Used through its toolkit it reports only which keyword fired. Scoring candidates needs its three model files run directly. It cannot tell the vowels of `zi`, `zhi` and `ji` apart. |
| A forced aligner in the same toolkit, given the candidates as alternative pronunciations | Which candidate the sound fits best | No score, so no margin. The chosen one is read off the sounds it aligned. |
| A phone recogniser over phonetic symbols, 64 million weights, with each candidate sequence scored against its output | A score for each candidate | Its authors say its output drifts toward dictionary forms on learner speech. How it treats tone is unknown. |

**Proven** means, on recordings whose content is known, the human syllables and words of
file 05:

- each recording's own label beats its near-misses in at least `sound_win_min` of cases;
- for each pair of sounds, the same holds in at least `sound_pair_min` of cases. **A pair
  that fails is never judged**, even with the scorer on. So it can come into use for
  `b` against `p` while staying silent on `n` against `ng`.

A scorer that meets this sets `sound_ready`. The learner then decides: the test report is
theirs to read, and `speech.sounds` is theirs to switch. One study is worth knowing when
they do: feedback that was right two times in three taught as well as feedback that was
always right, and feedback right one time in three taught worse.

**The same method serves file 05.** A clip too short to recognise is put to a forced
choice between the syllable it should say and its near-misses (file 05 section 4.6). That
choice is `choose`, on whichever of the three candidates passes file 05's own test.

### 4.10 Speed

The three verdicts come from one pass: the same curve, the same margins. Saying can't tell
costs nothing extra.

| Step | Target |
|---|---|
| The quiet that ends a recording | `end_silence_ms`, or none when the done key is pressed |
| Writing the file | Under 20 ms |
| Scoring a recording of one second, with the models loaded | Under 300 ms |
| From the end of speech to the verdict | Within `feedback_ms` |

- Past `busy_after_ms` the lesson shows that it is working.
- Past `score_timeout_ms` the answer is stored unscored and the lesson moves on. It is
  scored when the service next answers (4.11).
- Every result carries the time it took, and the service logs it, so a slow machine or a
  slow model shows in the record.

One benchmark puts the fastest trackers at more than a hundred times real time on one
processor core of another make. Nothing has been timed on this machine.

### 4.11 The speech service

- **What it is.** One Python process from the `speech/` package, on Python 3.14. It loads
  its models once and then answers one request at a time.
- **Started by the Rust core**, with its own process API, by the command in
  `settings.json`. By default that is `uv run`, without syncing and offline, on the
  package's own project, with Python's output unbuffered.
- **Started early.** When a loop or a review batch that may ask for speech is prepared,
  not at the first spoken answer. With `speech.use` off it is never started.
- **Ready** when its first line arrives, with the scorer names and versions that file 00
  asks for. No line within `start_timeout_ms` counts as a failed start.
- **It holds nothing between requests.** The scale it needs arrives in each request.
- **Failure.** On a crash or a timeout the core starts it again once and sends the request
  again. A second failure marks the service down for the session.
- **While it is down**, a spoken answer is still recorded and stored, unscored. The lesson
  plays the model and moves on. When the service next comes up, the core scores what was
  stored and appends each result with `learner_record_rescore`.
- **Ending.** The core closes the service's input, waits `shutdown_ms`, then stops it. The
  service also ends itself when its input closes or its parent is gone, because `uv run`
  stands between the two processes and a force-quit of the app would otherwise leave
  Python running.

**The pipeline uses the same program.** File 05's checks need this package's trackers and
bands, and the package cannot share the pipeline's Python version. So `clips check` starts
the service too, and asks it for `clip_tone` (the pitch check of file 05 section 4.5 on one
clip, on that voice's own scale) and `clip_choose` (the forced choice). A clip and a
learner are then judged by one piece of code.

### 4.12 What comes back to be shown

`voice_feedback` gives file 07, for each syllable:

- its verdict, the tone expected and the tone heard, as numbers that the interface turns
  into pitch shapes;
- its faults;
- the learner's curve and the model's, each on its own speaker's scale, over the same
  number of points, with the bridged stretches flagged;
- for a can't-tell or unusable answer, the reason.

It carries no spelling. A sound is named only by its node.

**The model's sound comes first.** After a wrong answer the lesson plays the clip again and
the learner tries again. The curve is the picture of what differed, and file 07 shows it
after a wrong answer, and after a right one only when asked.

**Hearing yourself.** `voice_play` serves the learner's recording on the app's own scheme,
as `media://capture/{attempt_id}`, cut to the bounds of the speech, with the gain that
brings it to the loudness the clips are set to. File 07 plays it and then the model, on
one key.

### 4.13 Proving a scorer without a Mandarin speaker

Nobody at hand can say whether the learner's tone was right. So the scorer is tested where
the answer is known.

| Test | What is known | What must hold |
|---|---|---|
| The reference clips, scored as if each were a learner's answer, with the scale built from that voice's own middle | Each clip says what it should: file 05 checked it | At least `tone_native_right` come out `right`. No more than `unsure_max` come out `unsure`. |
| The same clips, each syllable asked as each of the other tones | The answer is wrong | No more than `tone_swapped_right_max` come out `right`. |
| The learner's own voice, saying a syllable high and level, rising, low, and falling, on purpose | The pitch gesture they meant | Each is read as the gesture it was. This tests the microphone, the trackers and the scale on the voice that will use them. It does not test fine judgement. |
| The learner's first spoken answers | Nothing about right or wrong | Once the scale is set, no more than `unsure_max` come out `unsure`. More than that and the scorer is impeding the lessons: its gates are loosened or the recording is fixed. |
| Open recordings of learners with experts' marks, where they can be had | Whether teachers heard each tone as right | No more than `false_wrong_max` of the tones the teachers passed come out `wrong`. |

The last test is the only one that touches a learner's real errors. Two collections were
found: one of French-speaking learners with each tone marked by three teachers, whose
download was not located, and one of four learners under an open licence that asks for a
free account. Neither is of English speakers. Getting either would be the learner's own
request. Nothing waits on them.

### 4.14 The path to Rust

Scoring stays in Python while it is still changing. It moves when it has stopped.

- **Tone first.** One candidate tracker is an ONNX model and runs from Rust as it stands.
  A second tracker exists as a Rust crate. Lining up two recordings and applying the bands
  are a few hundred lines with no dependency.
- **The test of a port** is the record. Every stored recording, scored by the Rust scorer,
  must give the verdict the Python scorer gave. A port that differs is a new scorer
  version, and old attempts keep the results they have.
- **Sounds later, if at all.** The toolkit's Rust crate exposes the keyword spotter and the
  aligner. Scoring candidates directly needs the ONNX runtime's Rust binding, which has
  not yet reached a stable release.
- The service's messages stay the same either way, so nothing else changes when the scorer
  behind them does.

### 4.15 Settings and starting values

Every value is a starting point. The bands and widths are fitted in hands-on tests 2 and 3.

| Setting | Start | Used in | Where it comes from |
|---|---|---|---|
| `speech_rise_db`, `speech_min_ms` | 9 dB, 40 ms | 4.2 | Own guess |
| `end_silence_ms` | 500 ms | 4.2 | Own guess. It is a delay every answer pays, set against cutting off a slow speaker. |
| `max_length_factor`, `max_extra_ms`, `no_speech_ms` | 3, 2,000 ms, 4,000 ms | 4.2 | Own guess |
| `pause_ms` | 400 ms | 4.2 | Own guess |
| `min_level_db`, `min_snr_db`, `clip_run` | −45 dB below full scale, 12 dB, 3 samples | 4.3 | A sound editor flags runs of three; the others are own guesses |
| `retake_max`, `unusable_run` | 2, 3 | 4.3 | Own guess |
| `vad_min_speech_ms`, `vad_pad_ms` | 80 ms, 60 ms | 4.4 | The model's defaults are 250 ms and 30 ms, set for running speech |
| `align_cost_max` | To be set on the reference clips | 4.4 | |
| `frame_ms` | 10 ms | 4.5 | Usual |
| `tracker_agree`, `voiced_min`, `judge_from` | 1 semitone, 0.5, 0.3 | 4.5 | Shared with file 05 |
| `voiced_min_ms` | 60 ms | 4.5 | Own guess |
| `search_below`, `search_above` | 12, 14 semitones | 4.5 | Own guess |
| `scale_below`, `scale_above` | 6, 6 semitones | 4.6 | Own guess, an octave in all. Fitted on the reference voices. |
| `calib_min_voiced_ms`, `calib_min_syllables`, `calib_min_tones` | 4,000 ms, 12, 3 | 4.6 | One study: the median settles after about 10 s of read speech, of which about half is voiced |
| `calib_window_ms`, `calib_shift` | 60,000 ms, 1 semitone | 4.6 | Own guess |
| Tone bands, `t3_low_share` | File 05 section 4.5; 0.4 | 4.7 | Fitted on the labelled recordings from both sides |
| `doubt_margin`, `near_best`, `margin_full` | 0.5, 0.25, 1.0 | 4.7 | Own guess, on the 0 to 5 scale |
| `neutral_len_right`, `neutral_len_wrong` | 0.85, 1.1 | 4.7 | Own guess around the one measured ratio |
| `sound_win_min`, `sound_pair_min`, `sound_sure_margin` | 0.97, 0.9, to be set | 4.9 | Own guess |
| `feedback_ms`, `busy_after_ms`, `score_timeout_ms` | 1,000 ms, 1,000 ms, 3,000 ms | 4.10 | Within one second a person's flow of thought is kept |
| `start_timeout_ms`, `shutdown_ms` | 10,000 ms, 1,000 ms | 4.11 | Own guess |
| `curve_points` | 20 | 4.12 | Own guess |
| `tone_native_right`, `tone_swapped_right_max`, `false_wrong_max`, `unsure_max` | 0.95, 0.05, 0.05, 0.2 | 4.13 | Own guess |

### 4.16 The shared example

- **The scale.** Over their first lesson the learner repeats sounds after the recorded
  voice. After twelve syllables in three tones the pool holds four seconds of voiced
  speech, with its median at 131 Hz. A `running` row is written: the scale runs from 93 Hz
  to 185 Hz, six semitones each side. Before that, their second and fourth tones were
  judged on shape, and their first tones came back can't tell.
- **好, said alone.** The learner hears `hǎo`, which dips and rises, and says it low and
  falling, with a rattle at the bottom and no rise. Its lowest point is at 1.0 and it
  stays under 2.0 for most of the judged stretch. It is right. The rise was never
  required.
- **你好.** The careful clip was asked for as `ni2 hao3`, and the scorer expects exactly
  that. The recording is lined up with the clip, which gives two spans.
  - The first syllable should rise. The learner said it level, in the middle of their
    voice: it rises 0.3 where 1.0 is needed. Its margin is −0.7, which is past the doubt,
    so it is `wrong`, with the fault `not_rising` and a score of 0.15. No tone fits it, so
    nothing is named as heard.
  - The second syllable is low and stays low. It is `right`, with a score of 0.75.
  - The answer is `wrong`, with a score of 0.15. Its parts are `speak` on `sound:ni2`,
    wrong, and on `sound:hao3`, right.
  - The clip plays again. The curve shows the first syllable flat under the model's rise.
    On the second try it rises 1.4 and passes. Only the first try is evidence (file 02).
- **A noisy moment.** A door slams during a take. It is `noisy`, is set aside as
  `…t1.flac`, and the question is recorded again. No try is used, and `retakes` is 1.
- **吗.** The learner repeats the frame `shì ma`. Only `ma` is asked for. It is 0.6 of the
  length of `shì`, so it is right. Its pitch is not judged.
- **The `h` of 好** was said as an English one. Nothing is said about it: the sound scorer
  is off.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| Recording in the Rust core with `cpal`, on the plain hardware unit | The sound must be untouched, and Apple's processing attaches only to its voice unit | Research pass: read in the library's source at version 0.18, and in WebKit's, which opens the voice unit whenever echo cancellation is on. Apple's own talk says microphone modes need the voice unit; that dates from 2021. | The web view, with echo cancellation off, through an audio worklet |
| FLAC written once, at the end, by a pure-Rust encoder (`flac-codec`) | Lossless, and an answer is a few seconds long | Research pass: its writer finalises the stream's header. The other pure-Rust encoder describes itself as early-stage. That its writer takes tags is not yet checked. | libFLAC through its bindings |
| A plain level rule in the core to end a recording; a small voice-activity model (Silero) in the service for the exact bounds | Stopping must be instant and must work with the service down | Research pass: the model is MIT, 2 MB, an ONNX file, at version 6.3. No test of it on single syllables or soft starts was found. Its own Python package needs a large framework, so the model file is loaded directly. | Bounds from level alone |
| Python 3.14 for the `speech/` package | The ONNX runtime, which it needs, has no build for 3.15 on this machine | Research pass: the package index, read 30 November 2026 | Python 3.13 |
| Two pitch trackers that must agree, picked in the hands-on tests from SwiftF0, pYIN and DIO. Praat, through `parselmouth`, is kept as a referee in the pipeline, in an environment of its own, and is no part of the `speech/` package. | One tracker's octave errors would pass as tones. Nothing under the GPL sits in the program itself, which keeps the option of sharing it. | Research pass: one benchmark, by SwiftF0's own author, ranks it first and `librosa`'s pYIN last, at 180 and 10 times real time. `parselmouth` wraps a Praat from before the method its manual now recommends. | One tracker, with a check of its own for octave jumps |
| Syllables found by lining the recording up with the clip that was imitated | It needs no acoustic model and no Mandarin speaker, and the clip's spans are already known | A long-established method. Not tried here on a learner against a generated voice. | Lining up by the sound scorer's model. Until then, single syllables and frames only. |
| The sound scorer's model chosen by test from the three candidates of 4.9 | None is known to work on single syllables | Research pass, as given in 4.9 | It stays off |
| The service started with Rust's own process API, one JSON message per line | File 00's boundary. `uv run` stands between parent and child, so the service must be able to end itself. | Research pass: uv's documentation; Python holds back piped output unless told not to | Tauri's shell plugin, which stops its children when the app exits |
| For the port: ONNX models run from Rust | One tracker and the voice-activity model are ONNX files | Research pass: the ONNX runtime's Rust binding is still a release candidate; the speech toolkit's crate is at 2.0.3 | Stay on the Python service |

## 6. Failure cases

| Case | What happens |
|---|---|
| No microphone, or permission refused | `voice_begin` fails with the reason. The lesson goes on without speech, as with `speech.use` off, and the learner is told what to allow. |
| The device goes away during a recording | The take is `interrupted` and asked again. |
| The window loses focus during a recording | The same, and it counts as an interruption. |
| Nothing is said | The recording ends as `no_speech`. The take is `silent` and is asked again. |
| A take is too quiet, clipped, noisy or cut off | It is set aside and asked again, with the reason shown. No try is used. |
| The same question cannot be recorded after `retake_max` retakes | The attempt is stored unscored and the lesson moves on. |
| `unusable_run` attempts in a row cannot be judged | Speaking is paused for the session and the learner is told why. |
| The learner says a different word, or half of it | The recording does not line up with the clip. The answer is `unsure`. Nothing is marked wrong. |
| The two trackers disagree through most of a syllable | That syllable is `unsure`. |
| The scale is still provisional | Shape is judged and height is not. First tones and plain low third tones are `unsure`. |
| An answer lands just under the bar | `unsure`. The model plays again and the lesson moves on. |
| The learner has a cold, or changes microphone | The middle follows within a session or two. The voice check sets it at once. |
| The service does not start, or fails twice | It is down for the session. Spoken answers are recorded, stored unscored, and scored when it returns. |
| Scoring takes longer than `score_timeout_ms` | The same, for that answer. |
| The app is force-quit | The service sees its input close and ends itself. |
| A clip named as the reference is gone from the content | The owner's next clip is used and the result names it. With none, a word of several syllables is `unsure`. |
| The sound scorer is on and a pair failed its test | That pair is never judged. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| The built-in microphone, read this way, gives sound clean enough to track pitch at speaking distance | Hands-on test 3: recordings at the learner's usual seat, and their noise and level | A headset; or stricter gates and more retakes |
| The sound really is unprocessed | Record a known signal through a loopback input; compare with the system's microphone mode changed | Record through a device that bypasses the built-in array |
| A level rule ends a recording at the right moment | The share of takes cut off or run to their limit | The done key only; or the voice-activity model run in the core |
| The voice-activity model finds one syllable and keeps a soft start | Its bounds against bounds marked by eye on the reference syllables | Bounds from level alone, padded more |
| Lining up with the clip finds a learner's syllables | The reference clips of one voice lined up with another voice's, where both spans are known | Line up by the sound scorer's model; until then, single syllables and frames only |
| The middle of a voice can be learned from a dozen syllables of a beginner's Mandarin | The middle from the learner's first answers against the one from a voice check | A short voice check is asked for once, before the first spoken exercise |
| The natives' width suits a learner's voice | The share of the learner's deliberate high and low gestures that fall outside 0 to 5 | Fit the width per learner from the voice check |
| The bands tell the tones apart in a learner's voice as they do in the clips | The tests of 4.13 | Refit; add a measure such as slope; widen the doubt |
| A one-sided doubt keeps false corrections rare without passing too much | False `wrong` on experts' marks where they can be had; otherwise the swapped clips | Doubt on both sides of the bar |
| Can't tell stays under `unsure_max` | Counted on the learner's first answers | Loosen the gates; fix the recording |
| Judging a neutral syllable on length alone is enough | The recorded words that end in one, and the same words with the last syllable asked as a full tone | Add its pitch against the tone before it |
| Two trackers agree often enough on a soft, breathy or creaky voice | The share of each syllable kept, by tone, on the learner's recordings | Another pair; or one tracker with an octave check |
| Scoring fits in `feedback_ms` on this machine | Timed in hands-on test 3 | A faster pair of trackers; score while the quiet runs out |
| One of the three candidates can tell near-misses apart on a single syllable | 4.9's test on the human syllables | The sound scorer stays off, and file 05's short clips pass on tone alone |
| A scorer proven on native recordings does not reject a learner's correct sounds too often | Experts' marks where they can be had | It stays off; or shows only what it is surest of |
| The encoder writes the tags this file names | Scaffold | A small text file beside the recording |
| The service ends when the app is force-quit | Scaffold | The core records its process ID and clears it at the next start |

## 8. Build steps and acceptance checks

1. **Microphone.** A recording is FLAC, one channel, 24-bit, at the device's rate, with
   its four tags. A known signal fed through a loopback input is stored sample for sample.
   With permission refused, `voice_begin` fails with `permission_denied` and the lesson
   goes on.
2. **Opening and closing.** A recording ends within `end_silence_ms` and 100 ms of the end
   of speech. The done key ends it at once. With nothing said it ends as `no_speech`. A
   word begun the instant the microphone opens is not cut.
3. **Takes.** A silent take, a clipped one, and one under loud noise each come back as not
   judgeable, with the right reason. Each is kept as `…t1.flac`, `retakes` is 1, and no
   try is used. After `retake_max` the attempt is stored unscored. After `unusable_run`
   such attempts the core sends `paused`.
4. **Syllables.** A two-syllable clip lined up with another voice's clip of the same word
   gives that clip's spans to within 30 ms. Lined up with a different word it is `unsure`
   with the reason `alignment`. Only `ma` is judged in `shì ma`.
5. **Pitch.** On a synthetic glide both trackers stay within half a semitone of the truth.
   Where one is made to jump an octave, those frames are dropped. A stretch of synthetic
   creak is marked, not dropped.
6. **The scale.**
   - Twelve syllables in three tones, four seconds voiced, give a `running` row. Eleven do
     not, and the scorer is told the scale is provisional.
   - A learner who says everything on one pitch gets that pitch as their middle, and their
     first tone is `wrong`, as `too_low`. The scale has not stretched to fit them.
   - The middle moving by a semitone writes a new row. No row is ever changed. A voice
     check writes a `voice_check` row and its recording.
   - A `provisional` row carries the pool from one session to the next.
7. **Tones**, on synthetic contours on a known scale.
   - Each of the four tones in its textbook shape is `right`, and `wrong` when asked as
     each of the others.
   - A low level tone is right for a third tone, at the end and before another syllable.
     So is a low one that creaks. So is a full dip before another syllable.
   - A level tone in the middle of the scale, asked as a first tone, is `wrong`, as
     `too_low`, with no tone heard.
   - A rise of 0.8 asked as a second tone is `unsure`; a rise of 0.4 is `wrong`.
   - With the scale provisional, a level tone asked as a first is `unsure`, and a clear
     rise asked as a second is `right`.
   - A neutral syllable 0.6 as long as the one before is `right`; one 1.2 as long is
     `wrong`, as `too_long`.
8. **Answers.** One wrong syllable makes the answer `wrong` with the lowest score. One
   unsure syllable among right ones makes it `unsure`, with no score and no part for that
   syllable. A wrong tone that is itself a built sound names it in `heard`.
9. **Repeatable.** The same recording, expected answer, scale and versions give
   byte-identical detail. Scoring an old recording under a new version appends a rescore
   and changes nothing else.
10. **The service.** Its first line lists its scorers and versions. Killed during a
    request, it is started again and the answer is scored. Killed twice, the answer is
    stored unscored, and a rescore appears when the service returns. With its input
    closed it is gone within `shutdown_ms`. It is not started while `speech.use` is off.
11. **Speed.** With the models loaded, a one-second recording is scored in under 300 ms on
    this machine, and every result carries its time. A scorer that could not tell took no
    longer than one that could.
12. **What is shown.** `voice_feedback` sends no spelling. Each curve has `curve_points`
    values and flags its bridged stretches. `voice_play` returns the speech alone, at a
    gain that brings it within 2 dB of the clips.
13. **Proving the tone scorer.** The report gives, for the reference clips scored as
    answers, the share right, wrong and unsure by tone, and the same with each syllable
    asked as another tone. It states whether the limits of 4.13 are met.
14. **The sound scorer.** While it is off no result has a field about consonants or
    vowels. `speech.sounds` cannot be set to `on` while `sound_ready` is false. With it
    on, a pair that failed its test produces no verdict.
15. **For the pipeline.** `clip_tone` on a clip gives the verdict file 05's pitch check
    records for it. `clip_choose` names one of the candidates it was given, or none.

## 9. Carried forward

- **File 00**: a short section on speech as evidence, beside the one on handwriting; a
  score is null when the scorer could not tell; the `retakes` signal; the names of takes
  set aside and of voice checks; the tags of a recording; the fields of a calibration;
  the learner's own recording served as `media://capture/{attempt_id}`.
- **File 01**: the lists of close sounds gain the three pairs made in different places of
  the mouth and the vowel pair `u` and `ü`.
- **File 02**: `learner_calibration` and `learner_record_calibration`; a can't-tell answer
  is unscored; the preferences `speech.use` and `speech.sounds`.
- **File 05**: three additions to the tone bands; the trackers are picked by test and the
  GPL one stays out of the app; a clip's forced choice is this file's `choose`, and two of
  its three candidates name a winner without a score; each voice's median is kept beside
  its range; the pipeline reaches the shared code through the speech service.
- **File 07**: the mark that the microphone is open, drawn from `level`; the done and
  "don't know" keys for speech, which should be the pad's; how a retake, a can't-tell
  answer and a paused session are shown, with no words where a symbol will do; the curve
  and its bridged stretches; the key that plays the learner and then the model; the voice
  check screen; how a third tone's shape is drawn, now that low is enough; the fixed pass
  mark of 0.5 for every spoken exercise.
- **Hands-on test 2** also picks the pair of trackers, on the reference clips, and fits
  `scale_below` and `scale_above`.
- **Hands-on test 3** is the learner's own voice: the microphone at their seat, the four
  deliberate gestures, the timing on this machine, and the share of can't tell.
- **Learner recordings with experts' marks** would have to be asked for by the learner.
  Nothing depends on them.

## 10. Change log

- First draft, after three research passes and two rounds of questions.
