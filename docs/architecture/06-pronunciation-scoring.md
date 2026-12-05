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
| Third tone | Low is enough: level, falling a little or dipping, creaky or not, so long as it does not begin high. The rise at the end is never required. |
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
- The tests that show a scorer can be trusted, with no Mandarin speaker, and the record of
  their outcome.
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
- The file runs from `lead_keep_ms` before the start of speech, or from the end of an
  ignored opening tail (4.2) if that is later, to the moment the recording closed. The
  wait before that is not kept: it is the learner thinking, and its length is in the
  attempt's signals. Where the speech itself starts and ends is worked out by the scorer
  and can be worked out again.
- Its tags record what cannot be recovered from the sound:

| Tag | Holds |
|---|---|
| `CAPTURE_FORMAT` | 1 |
| `DEVICE` | The input device's name. |
| `MIC_MODE` | The microphone mode the system reported, or `unknown`. |
| `OPENED_AT` | When the microphone opened. |
| `ENDED` | Why the recording closed: `quiet`, `key`, `max_length`, `focus`, `error`, `gave_up`, `held` or `left`. |
| `FAULT` | Why the take cannot be judged (4.3), or nothing. |

| File | Holds |
|---|---|
| `{attempt_id}.flac` | The recording an attempt was scored on. |
| `{attempt_id}.t1.flac`, `.t2.flac` and so on | Takes set aside: ones that could not be judged (4.3), one broken off for a replay (4.2), and one the learner walked away from. Kept, like every recording. |
| `{calibration_id}.flac` | A voice check (4.6). |

All three sit in the profile's `captures/` folder.

### 2.2 The learner's pitch scale

Rows of the `calibration` table that file 00 section 6 names. A row is written once and
never edited.

| Field | Meaning |
|---|---|
| `calibration_id`, `measured_at` | |
| `device` | The input device in use when it was made. |
| `basis` | `provisional` (not enough speech yet), `running` (learned from spoken answers), `voice_check` (from the check in settings) or `carried` (the scale of the row before it, repeated, with the pool as it now stands). |
| `middle_hz` | The middle of the learner's voice: the median pitch of their voiced speech. Null while provisional. |
| `low_hz`, `high_hz` | The ends of the scale: the middle less `scale_below` semitones, and plus `scale_above`. Null while provisional. |
| `scale_below`, `scale_above` | The widths in force when the row was made. |
| `voiced_ms`, `syllables` | How much speech the row rests on. |
| `hist` | The pool it was worked out from, in half-semitone steps: one pitch histogram for each of the four tones (4.6). In a `voice_check` row, the one histogram of the check, whose speech has no tones to sort it by. |
| `params_version` | |

**The calibration in force** is the newest row whose basis is not `provisional`. An attempt
records its ID. While none exists, an attempt's `calibration_id` is null and the scorer is
told the scale is provisional. A `provisional` row sets nothing: it only carries what has
been heard so far from one run of the app to the next. None is written once a row is in
force. From then on a `carried` row does that work. It is in force like any other row
that is not provisional, and since it repeats the middle and the ends of the row before
it, it changes nothing a tone is judged by.

### 2.3 The scorer's result

The scorer is `speech.say`. Its output fills the attempt's `score`, `correct` and `detail`,
and the attempt's parts.

| Verdict | `score` | `correct` |
|---|---|---|
| `right` | The lowest score among the asked syllables that were judged. At least 0.5. | 1 |
| `wrong` | The same. Below 0.5. | 0 |
| `unsure` (can't tell) | Null | Null |
| `unusable` | Null | Null |

- The first three are the verdicts on an answer. `unusable` is a finding about the
  recording: no answer could be heard in it (4.3).
- The pass mark of every spoken exercise is 0.5. It is fixed here, because the bar is one
  bar. File 07 declares it and may not move it.
- **A take the core's own gate refused** (4.3), kept as the attempt's recording after the
  last retake, is answered by the core without the service. Its result names the scorer
  `speech.gate`, version `1.0`, with the verdict `unusable`, the reason from the file's
  `FAULT` tag, and what the gate measured: the level, the noise and whether it clipped.
  It has no score and no parts. So such an attempt is settled even while the service is
  down or no proof holds, and does not look like one still waiting for a scorer: file
  02's `learner_unscored` returns only attempts on which no scorer is named.

`detail`, to the outline in file 00 section 5.8:

| Level | Fields |
|---|---|
| Whole answer | `scorer`, `scorer_version`, `params_version`, `verdict`, `reasons`, `saying` (which accepted saying fitted best: 0 for `spoken_reading`, then the entries of `spoken_alt`), `speech` (its start and end in the file), `level_db`, `noise_db`, `clipped`, `voiced_ms`, `pitch_hist` (one histogram for each expected tone among its syllables, 4.6), `align_cost`. Added by the Rust core, which alone knows them: `calibration_id`, `reference` (the asset ID of the clip the answer was lined up with and is drawn against), the `content_version` of that clip, and `reference_substituted`: true when that clip is not the one the attempt's prompt names, because the content no longer holds it (4.4). |
| Per syllable | `asked`, `span`, `voiced_ms`, `tone` (the tone expected, 1 to 5), `verdict`, `reasons`, `heard_tone`, `score`, `margin`, `faults`, `features` (4.7), and `curve`: `curve_points` values on the learner's scale, null where the voice had no pitch. Added by the core: `sound`, the node expected, and `heard`, the node of the same syllable in the tone heard. Either is null where no such sound is built. |
| Per syllable, with the sound scorer on | `sound_verdict`, `sound_heard` (the near-miss that was said), `sound_part` (`opening`, `rest` or `both`), `sound_margin` (4.9). Absent while it is off. |

The time scoring took is not part of `detail`. It comes back beside it and goes to the log
(4.10), so that the same inputs always give the same detail.

Faults, named so that the correction can show the right thing. Each comes from one missed
condition of the band for the tone expected (4.7):

| Fault | Meaning |
|---|---|
| `too_low` | Height: the tone sat, ended or started lower than it must. |
| `not_level` | A first tone that moved. |
| `not_rising` | A second tone that stayed flat or fell. |
| `rises_late` | A second tone that dipped first, as a third does. |
| `not_low` | A third tone that was not low: it never reached the bottom of the voice, did not stay there, or began high. |
| `not_falling` | A fourth tone that did not fall far enough, or rose first. |
| `too_long` | A neutral syllable given the length of a full one. |

Reasons for `unsure`: `provisional`, `trackers`, `too_short`, `alignment`, `no_reference`,
`doubt`. Reasons for `unusable`: `silent`, `too_quiet`, `clipped`, `noisy`, `cut_off`,
`interrupted`.

**Attempt parts.** Only an answer that is `right` or `wrong` has them: one for each asked
syllable that was judged and whose sound is a built node. `node_id` is the sound, `skill`
is `speak`, with the syllable's score and correctness and `whole` 0. They are listed in
the order of the syllables in the utterance, and that is the order their `ord` counts
them in (file 00 section 6). Two parts may then name the same sound, where one syllable
is said twice among those asked for. They stay two rows, told apart by `ord`, and file 02
takes them as one piece of evidence.

- A can't-tell answer has no parts at all, even for its syllables that were plainly right.
  It is evidence of nothing.
- A syllable with no node gives none. A tone that changes only where two words of a
  phrase meet has no sound node (file 01).
- A question about a sound itself has no parts.
- **A phrase is never the subject of a spoken question.** It is spoken either as practice,
  recorded under its pattern and never interpreted, or to ask about one word inside it.
  Then the question's node is that word, only that word's syllables are asked for, and the
  parts are those syllables' sounds, which is the case file 02 already has a rule for.

### 2.4 In the learner's profile, and in the installation

Two preferences, read through file 02's preference commands:

| Key | Values |
|---|---|
| `speech.use` | `on` (the default) or `off`. Off, the microphone is never opened. |
| `speech.sounds` | `off` (the default) or `on`. It is changed only through `speech_set_sounds`, which refuses `on` until the sound scorer has passed its tests (4.9). |

In the installation's `settings.json`: `microphone`, the input device, and
`speech_command`, the command that starts the speech service.

A folder `speech/`, which the service is pointed at when it starts:

| Path | Holds |
|---|---|
| `speech/models/` | The pinned model files from file 01's source lock, with `installed.json` listing the hashes of the files in this installation. |
| `speech/proof.json` | The optional proof of this installation's scoring capabilities (4.13), written on the development side by `speech prove` and read by the Rust core. |

On the development side the folder is `data/speech/`, and the pipeline points the service
at it. The installed app holds its own copy beside `content/`. Like `content/`, it can be
deleted and made again.

**Installing speech.** `speech install` takes the installed app's `run.lock`, the same
lock used by `pipeline install` (file 00 section 8). It prepares a sibling `speech.new/`
with the model files, a manifest computed from their actual bytes, and a proof if a
matching one was supplied. Validate the model hashes against the source lock and the
proof's model hashes against the staged files. A models-only install is usable for the
pipeline and has no learner assessment proof. A supplied proof with mismatched model
hashes fails installation before publication.

Flush the staged files and their directory before publication. With the lock still
held, rename the previous `speech/` to `speech.old/`, rename the staged directory to
`speech/`, and make the publication durable before removing the old directory. The app and the next
installer recover the previous complete directory if an interrupted swap left only
`speech.old/` and a staging directory. If `speech/` exists it is the published
directory. A first install interrupted before publication leaves speech unavailable.
Readers use the published directory under the same lock. Before enabling assessment,
the core verifies the installed model bytes against the manifest and the proof. If a
file is missing or differs, the core reports unavailable assessment.

### 2.5 Settings

Every threshold is a named value in one table (4.15), versioned as `params_version`. A
result records the version it used. The same number covers the values this module shares
with file 05 and reads from its table: the tone bands, `t3_low_share`, `tracker_agree`,
`voiced_min`, `judge_from`, `judge_from_first` and `holdout_digits`. One value goes the
other way: file 05 holds a clip's neutral syllable to this file's `neutral_len_right`. A
change to any of them is a new version.

## 3. Interfaces

### 3.1 Voice commands (UI to Rust)

The Rust core holds the microphone. The web view never touches it, and receives only a
level for drawing.

| Command | Does |
|---|---|
| `voice_begin(attempt_id, reference)` | Opens the microphone for an attempt and starts listening. `reference` is the asset ID of the clip the answer will be compared with. Its length sets the longest the answer may run, and its number of syllables sets how long a quiet ends it. Returns the device's name and sample rate. Fails with `voice.no_microphone`, `voice.permission_denied`, `voice.busy` (a recording is already open), `voice.off` (`speech.use` is off) or `voice.paused` (speaking is paused for the session). |
| `voice_stream(channel)` | Opens the channel on which live events arrive (below). |
| `voice_end(prompt_at)` | Stops the recording if it is still running, writes the file, and returns its path, the attempt's signals, and whether the take can be judged, with the reason if not. `prompt_at` is what the microphone cannot see for itself: when the prompt reached the screen, on the core's clock, as the lesson engine has it from the web view's report (file 07). `first_action_ms` is counted from it. |
| `voice_retake()` | Sets the last take aside under its own name and opens the microphone again for the same attempt. |
| `voice_give_up(prompt_at)` | Records "don't know" as the answer. Writes the file if anything was said, and returns its path and the signals, counted from `prompt_at` in the same way. Nothing is scored. |
| `voice_hold()` | Closes the microphone because the program is about to play something, as on a replay (4.2). If anything had been said, the take is set aside; otherwise nothing is kept. `voice_begin` opens it again. |
| `voice_abort()` | For leaving an exercise. Stops; if anything was said, the take is set aside like any other. No attempt follows. |
| `voice_resume()` | Lifts the pause on speaking for this session (4.3). |
| `voice_check_begin()` / `voice_check_end()` | Records a voice check and returns the new calibration (4.6). |
| `voice_feedback(attempt_id)` | What file 07 draws for an answer (4.12). |
| `voice_play(attempt_id)` | The learner's own recording for playback: a URL on the app's scheme, and the gain that brings it to the loudness of the clip it is heard beside (4.12). |

Live events on the channel: `level`, ten times a second; `speech_started`; `speech_ended`;
`stopped` with a reason (`quiet`, `key`, `max_length`, `idle`, `focus`, `error`); `paused`,
when speaking is paused for the session.

### 3.2 Scoring commands

| Command | Does |
|---|---|
| `speech_prepare()` | Starts the speech service if it is not running. The lesson engine calls it when it prepares a loop or a review batch that may ask for speech. It does nothing while the service is marked down for the session (4.11). |
| `speech_can_score(expected)` | The core's test of whether this utterance could be scored now. Returns which of the two tone proofs it needs, `isolated` or `connected` (4.13), and whether that proof holds, or the reason scoring is unavailable. An idle service that can be prepared passes. A service that is down for the session does not. The test changes no state. |
| `speech_score(attempt_id, capture_path, expected, calibration)` | Returns the scorer's result for a saved recording. A take refused by the capture gate is settled by the core as `speech.gate`. Before dispatch it applies the same test as `speech_can_score`. An answer whose proof does not hold is refused as `speech.unproven`, with the proof's name. If the service is unavailable, use the service failure path (4.11). The request ID ties the reply to its pending attempt. |
| `speech_status()` | Service state and scorer versions, the installed proof identity, the count and pass status of each of the two tone proofs, and readiness of the optional sound scorer. |
| `speech_calibration()` | The calibration in force, or that the scale is still provisional. |
| `speech_rest()` | The lesson engine calls it when a run ends, by its last step or by leaving. If anything has been heard since the last calibration row, the pool is written out as a `carried` row (4.6), so that a short sitting leaves behind what it heard. |
| `speech_set_sounds(on)` | Turns the judging of consonants and vowels on or off, by setting `speech.sounds`. Refuses `on` while the sound scorer is not ready. |

`expected` names the node and skill, the configured utterance kind (`isolated`, `word`,
`frame` or `phrase_word`), the syllables and their sound nodes where built, the other
accepted sayings, the asked syllable positions, and the reference asset with voice
and pace. For a frame it also identifies the carrier. The syllables asked
for are named by their place in
the utterance, counted from 0, and never by a word or a sound: a word that stands twice
in a phrase is then asked for at one place, and the lesson engine says which. The lesson
engine builds it from file 01's `sounds`
and `phrase` and from the attempt's prompt. The syllables are a spelling. They pass from
the Rust core to the service and never to the web view.

The core turns `expected` into a message for the service (3.3) and adds to the reply what
the service cannot know: the node IDs, the calibration's ID, and the reference's asset ID
and content version.

Inside the `speech/` package the same work is four pure functions: `track(audio, range)`,
`align(audio, reference)`, `judge(curve, tone, place, scale, params)` and
`choose(audio, span, candidates, tool)`. None reads a clock or a setting other than what
is passed in. Rescoring an old attempt is a call with newer parameters.

`speech install` publishes the checked model directory and its optional matching proof
(2.4). `speech prove` runs the tests of 4.13 and 4.9 and writes `proof.json`.

### 3.3 Messages to the speech service

One JSON message per line each way, as file 00 section 9 lays down. Audio is passed by file
path.

```json
{ "id": "r41", "op": "score", "attempt": "{attempt_id}",
  "audio": "/…/captures/2026/11/{attempt_id}.flac",
  "syllables": ["ni2", "hao3"], "alts": [], "asked": [0, 1],
  "reference": { "audio": "/…/media/3f9c….flac", "spans": [[40, 310], [310, 720]] },
  "scale": { "low_hz": 92.6, "high_hz": 185.3 },
  "sounds": false, "pairs": [], "params_version": 3 }
```

```json
{ "id": "r41", "ok": true, "scorer": "speech.say", "scorer_version": "0.3",
  "verdict": "wrong", "score": 0.15,
  "syllables": [ { "tone": 2, "verdict": "wrong", "score": 0.15,
                   "faults": ["not_rising", "too_low"] },
                 { "tone": 3, "verdict": "right", "score": 0.75, "faults": [] } ],
  "ms": 140 }
```

- The first line the service writes is `{ "ready": true, … }` with its scorer names and
  versions, as file 00 asks, and the memory it holds.
- Operations: `score`; `voice_check`; `ping`, which `speech_status` uses; and two for the
  pipeline, `clip_tone` and `clip_choose` (4.11).
- `attempt` names the attempt the recording belongs to, and the reply repeats `id`. The
  core writes a result only for an attempt that is still waiting for one (4.11).
- `asked` names syllables by their place in `syllables`, counted from 0. The syllables of
  the reply are in the same order, and so are the attempt's parts.
- `scale` is null while the calibration is provisional. The service then builds the scale
  from the recording itself (4.6).
- `pairs` lists the pairs of sounds that may be judged (4.9). The core takes them from
  `proof.json`; the service reads no proof. It is empty while `sounds` is false.
- `ms` is the time the request took. It is not part of the detail.
- An error has the shape `{ code, message, detail }` of file 00.

### 3.4 What this module calls

- The `graph` crate (file 01): `clips_hash`, `sounds`, `phrase`, `close_sounds`, `assets`, `voices`,
  `frames`, `node`.
- The learner model (file 02):
  - `learner_preference_get` and `learner_preference_set`;
  - `learner_calibration` and `learner_record_calibration`, which read and append
    calibration rows. With an ID, `learner_calibration` returns that row, which is how an
    old attempt is scored on the scale it was made under;
  - `learner_attempt`, for the stored attempt that `voice_feedback` and `voice_play` work
    from;
  - `learner_unscored` and `learner_record_rescore`, for submitted spoken answers
    left unscored and later eligible for backfill under the current proof.
- Nothing in file 05 is called. The clip an answer is compared with is named in the
  attempt's prompt: as a clip that was played, or, where the question played none, as the
  prompt's `reference` (file 00 section 6).

The lesson engine carries a result from `speech_score` to `learner_record_attempt`.

### 3.5 Order of work for one answer

```
speech_prepare … prompt clip ends → voice_begin → speech → (quiet, key or limit) → voice_end
   → recording on disk → [voice_retake if the core finds it cannot be judged]
   → speech_score → [voice_retake if the scorer finds it unusable]
   → learner_record_attempt → voice_feedback
```

The recording is on disk before anything is scored or stored, as file 02 requires.

## 4. Internal design

### 4.1 Reading the microphone

- **In the Rust core, not in the web view.** The core opens the input through the plain
  hardware audio unit. Apple's voice processing, which carries echo cancellation, automatic
  gain and the microphone modes, attaches only to its own voice unit, which is never
  opened. So the sound is as the microphone delivered it. A web view records through the
  voice unit unless echo cancellation is switched off, and has open defects even then.
- **Which device.** The one named as `microphone` in `settings.json`, and the built-in
  microphone by default: not whatever the system has as its current input. A Bluetooth
  headset drops to a low-quality mode while its microphone is open, so one is used only if
  the learner chose it.
- **Evidence.** The microphone mode the system reports is written into the recording's
  tags, so that a strange recording can later be told from a strange voice.
- **Samples** arrive at the device's own rate and are held in memory. A spoken answer is a
  few seconds long, so the file is encoded once, when the recording stops. A device with
  more than one channel is recorded from its first.
- **Permission.** macOS asks once. The usage text sits in the app's `Info.plist`; without
  it the system ends the app. Refused, `voice_begin` fails with `voice.permission_denied`,
  the lesson goes on without speech, and the learner is told where to allow it.

### 4.2 When the microphone opens and closes

- **It opens when the prompt has finished.** The lesson engine calls `voice_begin` at the
  end of the clip, which file 05 section 4.11 makes known, and the core starts listening
  `open_guard_ms` later, to let most of the clip's own tail die away in the room.
  Listening has begun before the learner speaks, so the start of a word is not cut unless
  they begin before the clip has ended.
- **Nothing the program plays may reach an open microphone.** The built-in speakers sit
  beside the built-in microphone, and a clip heard through it would be scored as the
  learner, and scored well. So a replay closes the microphone first: the lesson engine
  calls `voice_hold`, plays the clip, and calls `voice_begin` again when it has ended,
  with the clip just played as the reference. A take broken off this way is not judged.
- **It waits.** There is no limit on thinking. While nothing is said, only the last
  `lead_keep_ms` of sound is held, so waiting costs nothing. A learner recalling a word
  from a picture may take as long as they need.
- **The room's quiet** is the lowest level seen over any `quiet_window_ms` since the
  microphone opened. It is learned afresh at each opening, so a room that has grown
  louder is heard as it now is. No silent stretch is asked for.
- **Speech has started** when the level stays `speech_rise_db` above that for
  `speech_min_ms`. From then on everything is kept, with the lead before it.
- **Sound at the opening.** If something is already sounding when the microphone opens,
  the first level heard is not the room's quiet, and nothing can seem to rise above it.
  The core finds that out when the sound stops: the level falls by `speech_rise_db` or
  more, and the room's quiet is seen for the first time. What it does then depends on how
  long the sound had lasted.
  - **Up to `tail_max_ms`, and fading all the way**: it was the end of the clip dying
    away, or a knock. A dying sound fades from its first instant: cut into three equal
    parts, each part is at least `tail_step_db` quieter than the part before it. It is
    ignored and dropped from the lead buffer, so the scorer never sees it. Listening goes
    on, with the quiet now known.
  - **Longer, or not fading all the way**: it was the learner. They began before the
    microphone opened, or began over the last of the clip. A spoken syllable holds its
    level before it lets go, so two of its three parts are alike, even where only its
    end was caught: one that holds for 56 ms and falls away over the next 44 is a third
    of a decibel quieter in its second part than in its first. A voice that starts over
    a dying sound makes it louder. Neither fades all the way. A test on halves alone
    did not separate them: that same late-caught syllable is 4 dB quieter in its second
    half. One limit remains. A syllable of which less than a third was still being held
    when the microphone opened falls all the way through what was caught, and is dropped
    as a tail. Nearly all of it was said before the microphone could hear, and the
    question waits for it to be said again. It counts as speech from the opening on. The recording runs to its usual end,
    in case they are still speaking, and the take is `cut_off`. Without this the
    microphone would sit open on a learner who had already answered, their voice having
    been taken for the room.
  - **Length alone could not tell the two apart.** A brisk syllable lasts 80 to 190 ms,
    which is under `tail_max_ms`, and the scorer takes speech as short as
    `vad_min_speech_ms`. Judged by length only, such an answer, begun as the clip ended,
    was dropped as if it were the clip, and the microphone waited on a learner who had
    already spoken. Now it is found `cut_off` and asked again at once, with the reason
    shown.
  - **A sound that never stops** is the room, and its level is the room's quiet. A kettle
    boiling when the microphone opens is not taken for a voice, and speech has to rise
    above it to be heard at all.
- **It closes** on the first of these:
  - quiet for `end_silence_ms` after speech, or `end_silence_long_ms` when the answer has
    more than two syllables, so that a pause inside a phrase does not end it;
  - the done key, which ends it at once;
  - the longest an answer may run, counted from the start of speech: `max_length_factor`
    times the length of the reference clip, plus `max_extra_ms`.
- **Left idle.** After `idle_close_ms` with nothing said the microphone closes, so that it
  is not left open on an empty room. The event is `stopped` with `idle`. Nothing is kept,
  nothing is counted, and the question waits: `voice_begin` opens it again.
- The rule that finds speech here is deliberately crude. It only decides when to stop,
  runs in the core, and works with the speech service down. The scorer finds the exact
  bounds afterwards (4.4).

**Signals** of file 00 section 5.6, for a spoken answer:

| Signal | Definition for speech |
|---|---|
| `first_action_ms` | From the start of the prompt to the start of speech in the first take in which speech was found, whether or not that take could be judged. That is when the learner began to answer. Where speech was already under way as the microphone opened, to that opening. The microphone does not see the prompt, so the lesson engine gives the prompt's time to `voice_end` (3.1). |
| `active_ms` | From the start of speech to its end, in the take that was kept. Recorded, and not held against the learner: speaking slowly is not a fault (file 02). |
| `pauses` | Quiet stretches inside the speech of `pause_ms` or more. Count and total length. |
| `interruptions` | Times the recording was broken off because the window lost focus or the device went away. Count and total length. |
| `retakes` | Times the answer was recorded again because a take could not be judged (4.3). It says nothing about what the learner knows: file 02 counts no mark for it. It also sets the answer's timing aside, as an interruption does, since the first take was a rehearsal for the second. |
| `device` | Null. |

`changes`, `undos` and `restarts` do not apply. `replays` and `prompt_ms` come from the
lesson engine.

### 4.3 Whether a recording can be judged

The core answers this the moment a recording stops, from measures that need no model, and
writes its finding into the file's `FAULT` tag.

| Reason | Test |
|---|---|
| `silent` | The recording was ended and no speech was found in it, in a room that is not loud. |
| `too_quiet` | The speech's level is under `min_level_db`. |
| `clipped` | Runs of `clip_run` or more samples at full scale. |
| `noisy` | The speech stands less than `min_snr_db` above the room's quiet. Or no speech was found and the room's quiet is louder than `room_max_db`: in such a room a voice cannot be told from the room, as when the done key is pressed over sound that has never yet stopped. |
| `cut_off` | Speech was already under way when the microphone opened (4.2), or still under way when the answer reached its longest. |
| `interrupted` | The window lost focus, or the device went away, during the recording. |

- **A take that cannot be judged is asked again at once**, with a mark that says why.
  It uses up no try. The file is kept under its own name and `retakes` goes up by one.
- **The scorer has the last word.** The core's tests are crude, and the scorer looks again
  with a model (4.4). A take the core let through and the scorer finds `unusable` is
  treated the same way: set aside and asked again.
- **After `retake_max` retakes** the attempt is stored with the last take as its
  recording, and its result is `unusable`: no score and no parts. Where the fault was the
  core's own finding, the core writes that result itself, as `speech.gate`, from the
  file's `FAULT` tag, and the service is not asked (2.3). The attempt is then settled
  even while the service is down. Where the fault was the scorer's finding, the scorer's
  result stands. The lesson moves on.
- **After `unusable_run` such attempts in a row** speaking is paused for the session. The
  core sends `paused` and `voice_begin` fails with `voice.paused`. The learner is shown
  why, and `voice_resume` switches it back on. A noisy room should cost a minute, not a
  lesson.
- **"Don't know"** is `voice_give_up`. It is an answer in its own right, never correct, as
  file 00 lays down, and it is never scored, then or later. If the learner had begun to
  speak, that sound is kept as the attempt's recording, with `ENDED` set to `gave_up`.
- **Leaving** an exercise half-way is `voice_abort`. A take in which something was said is
  set aside under its own name, with `ENDED` set to `left`, as the pad keeps an unfinished
  trace. No attempt is recorded.

### 4.4 Finding the syllables

**The bounds of the speech** are found by a small voice-activity model run on a copy of the
recording at 16 kHz, widened by `vad_pad_ms` at each end so that a soft start such as `s` or
`h` is not lost. Its usual settings throw out any speech shorter than a quarter of a
second, which a single syllable can be, so the minimum is set to `vad_min_speech_ms`.

Before widening, those bounds also catch what the core's level rule missed. Speech that
runs from the first instant of the file, with no quiet before it, began before the
microphone was ready: the take is `unusable`, as `cut_off`. A file in which the model
finds no speech at all, only a door or a cough, is `unusable`, as `silent`.

**The syllables** are found in one of two ways.

- **One syllable**: the voiced stretch inside the bounds.
- **Several**: the recording is lined up with the reference clip. Both say the same
  syllables, and the clip's own syllable spans are stored with it (file 05). The two are
  compared frame by frame on the shape of their spectra, the best path between them is
  found, and the clip's boundaries are carried across it onto the recording. The cost
  of setting one frame against another is one less the cosine of the angle between
  their spectra: 0 for the same shape, 1 for unrelated ones.
  - This needs no acoustic model, and no judgement of what was said.
  - Silence is left out. A careful clip pauses between its word groups, and a learner may
    not pause there, or may pause elsewhere. Stretches with no speech in either recording
    are dropped before the two are compared and cost nothing.
  - Each recording's spectra are taken about their own average before the two are
    compared. A low voice and a high one are then set side by side on what changes from
    sound to sound, and not on what differs between two speakers.
  - **The path is bounded.** The two are first brought to one length, speech against
    speech. Along the path neither may then run more than `warp_max` times as fast as the
    other. Without the bound, a syllable the learner left out was squeezed into a few
    frames, and the syllables beside it took its sound.
  - The average cost along the path is `align_cost`. Above `align_cost_max` the two do not
    match: the learner said something else, or too little of it. Every syllable is then
    `unsure`, with the reason `alignment`. The tone scorer cannot say a different word was
    said, only that it cannot find this one.
  - **Each syllable is checked by itself as well.** A good average can hide one syllable
    that was never said. So the cost is also averaged over each syllable's own stretch of
    the path. A syllable is not found when that cost is above `align_cost_max`, or when
    its stretch holds less voiced sound than `span_voiced_min` of what the clip's
    syllable holds, the two being at one length. It is `unsure`, with the reason
    `alignment`. So is the syllable on either side of it, whose boundary it shares. The
    rest of the answer is judged, with one exception: a neutral syllable whose measure
    (below) is one of those syllables is `unsure` too, since its length would be set
    against a span that cannot be trusted.
- **The reference clip** is the one the learner has just heard. Where the question played
  none, as when a word is read aloud from its characters, it is the clip `audio_model`
  would play to correct it. The lesson engine names it in `expected` and writes it into
  the attempt's prompt as its `reference`, so that an attempt scored later is lined up
  with the same clip.
- **When that clip is gone**, as it may be for an attempt scored again after the content
  was rebuilt, another clip of the same owner that says the same syllables stands in.
  For a frame that is one on the same carrier, which `expected` names. Among those, it
  is one of the same voice and pace where the build has it, otherwise one of the same
  pace, otherwise the first. The lost clip's voice and pace are read from the attempt's
  prompt, which writes them beside `reference` for this (file 07): the clip itself can
  no longer be asked.
  The result says so. `reference` names the clip that was used, and
  `reference_substituted` is true. The boundaries, and with them the verdict, may differ
  from what the first clip would have given, which is why the result is marked. File
  02's tool `learner rescore` reports how many of its rescores were made this way.
- **With no reference**, because the clip has gone from the content and the owner has no
  other, an answer of several syllables is `unsure`, with the reason `no_reference`. A
  single syllable needs none.
- **A frame.** Both syllables are found. Only the neutral one is asked for, and the carrier
  serves as its measure (4.7).
- **A word inside a phrase.** Every syllable is found, and only the word's own are asked
  for, each by its place in the utterance (3.2).
- **What a neutral syllable is measured against** is the nearest syllable before it that
  has a tone of its own: the carrier of a frame, or the last full syllable before it in a
  word or a phrase, as `ma` is measured against `hǎo` in 你好吗. One neutral syllable is
  no measure for another, since it is already short. In 妈妈的, with `mā` at 220 ms, `ma`
  at 130 and `de` at 140, `de` is 0.64 of `mā` and right. Measured against the `ma`
  before it, it came to 1.08 and could not be told. In 漂亮吗, with `piào` at 260 ms,
  `liang` at 150 and a final `ma` drawn out to 170, `ma` is 0.65 of `piào`. Against
  `liang` it came to 1.13, and was marked wrong for being as short as it should be.
- **A one-syllable word in the neutral tone**, such as 吗, cannot be read aloud by itself:
  said alone it is not a sound of Mandarin. It is read aloud only inside a ready phrase.
  A carrier written before it would often not be Mandarin at all: a frame is a thing to
  hear, not a thing to read. Until a phrase exists the word is only repeated by ear in a
  frame, as practice (file 02).

### 4.5 The pitch curve

- **Two trackers that must agree**, as for the clips in file 05, and for the same reason:
  one tracker's octave errors would pass as tones. Pitch is tracked every `frame_ms`.
  Where the two differ by more than `tracker_agree`, that instant is thrown out, and it
  is no part of the stretch that is judged (4.7). A syllable left with less than
  `voiced_min` of its voiced length is `unsure`, with the reason `trackers`. One with less than `voiced_min_ms` in all is `unsure`, with the
  reason `too_short`.
- **Where to look.** Once the middle of the voice is known, the trackers search from
  `search_below` semitones under it to `search_above` over it. Before that they search the
  whole range of human voices, which is where octave errors are likeliest.
- **Creak.** A third tone often breaks into a low rattle, and so does the bottom of any
  low stretch. Where, for `creak_min_ms` or more, voicing breaks, or one tracker reads
  `creak_ratio` of the other or less, while the sound stays within `creak_level_db` of the
  syllable's loudest, that stretch is marked as creak. It is evidence of a low pitch, not
  a gap. It has no pitch value of its own: it counts as time at or below 2.0, and every
  other measure is taken over the rest of the stretch (4.7).
- **The later part counts.** A tone is judged from `judge_from` of the way through its
  voiced stretch, as in file 05. The research puts numbers on why: the tone before pulls
  the start of a syllable by as much as 35 Hz, and its end by 4 to 7.
- **Unless nothing came before.** A syllable said alone, the first of an answer, or the
  first after a quiet stretch of `pause_ms` or more has no tone before it to pull its
  start. It is judged from `judge_from_first`, which starts at nothing: its whole voiced
  stretch. A fourth tone said briskly has its peak at its very start. Take one that
  stands at 4.2 as it begins, at 2.4 a quarter of the way through, and then at 2.0, 1.9
  and 1.8. Judged from 0.3 of the way its highest value was under 2.4, so it had no peak
  of 3.5 and no fall of 2.0, and failed as the fourth tone it was. Judged whole, its
  peak is 4.2 and its fall 2.4.
- **For drawing**, the curve is smoothed lightly and carried across each stretch with no
  pitch. Those stretches are flagged, so that file 07 can draw them differently. For
  judging, nothing is filled in.

### 4.6 The learner's scale

Tones are judged on the same 0 to 5 scale as the clips. For a reference voice the scale
runs between the 5th and 95th percentile of that voice's own pitch. For a learner that
cannot be done: a beginner's commonest fault is height, a voice kept flat in the middle,
and a scale stretched over whatever range they produce would call it correct.

- **The scale counts in semitones**, not in hertz, here and for the clips. Half-way between
  its ends is 2.5: on a scale from 93 Hz to 185 Hz that is 131 Hz, where counting in hertz
  would have put it at 139.
- **Only the middle is the learner's.** It is the median pitch of their voiced speech,
  which one study found settles after about ten seconds of talk.
- **The width is the natives'.** `scale_below` and `scale_above` say how far a reference
  voice's 5th and 95th percentiles lie under and over its own median, in semitones,
  averaged over the reference voices. The learner's scale runs that far each side of their
  middle. A value may fall outside 0 to 5, and is judged as it is.
- **No set-up step.** Every spoken answer that reaches the scorer, and whose syllables it
  could find, adds its pitch to a pool, whatever its verdict. The pool keeps one
  histogram for each of the four tones, filled by the tone each syllable was expected to
  have. A neutral syllable adds nothing, since its pitch is borrowed from the tone
  before it. The carrier of a frame adds to its own tone.
- **A practice recording adds nothing.** It is kept and never scored (file 07), so it
  never reaches the scorer. The pool fills from questions.
- **The middle is taken with the tones in balance.** Each tone's histogram is brought to
  the same weight, the four are added, and the median of the sum is the middle. A tone
  that holds less than `calib_tone_min_ms` of voiced speech is left out. Pooled as they
  came, a learner's first answers could set the middle far too low. The first loop of
  file 02's example, 女 and 好, is all third tones, many of the commonest early words are
  third tones too, and a third tone sits at the bottom of the voice.
- **The first row.** A `running` row is written when the pool holds `calib_min_voiced_ms`
  of voiced speech from at least `calib_min_syllables` syllables, and at least
  `calib_min_tones` tones each hold `calib_tone_min_ms` of it.
  - Ten third tones, one first and one second were enough for the rule this replaces.
    Their median lies among the third tones, two semitones or more under the middle of
    the voice.
  - Under this rule that pool writes no row. One syllable is about 330 ms of voiced
    speech, so the first tone and the second each need a second syllable. With those,
    each of the three tones weighs a third, and the median falls among the second tones.
  - With three tones the middle may still sit a semitone or so from where four would put
    it. It moves there once the fourth has been heard, if that shifts it by `calib_shift`
    or more, by the rule for adjusting, below.
- **Until then**, and only while no row is in force, a `provisional` row is appended after
  each spoken answer, so that the pool survives the app closing. It sets nothing.
- **It keeps adjusting, slowly.** Older speech fades from every histogram alike, with a
  half-life of `calib_window_ms` of voiced speech. A new `running` row is written when
  the middle has moved by `calib_shift` or more from the one in force. A cold, or a voice
  that settles as the learner relaxes, is followed within a session or two. When the app
  starts, the pool is the `hist` of the newest row, unless that row is a `voice_check`:
  a check's speech has no tones to sort it by, so the pool then starts empty, as it did
  when the check was made.
- **The pool is carried from one run to the next.** Once a row is in force, a `carried`
  row is appended whenever the pool has taken in `calib_carry_ms` of voiced speech since
  the last row of any kind, and also when a run ends with anything heard since that row
  (`speech_rest`). It repeats the scale in force and holds the pool. A sitting of one
  loop holds a handful of spoken answers, far less than `calib_carry_ms`, and would
  otherwise leave nothing behind. Before this rule the pool went back, at every start,
  to what it was when the scale was last set. A
  voice that drifted a little in each session was then never followed: no one session
  moved the middle by `calib_shift`, and each start threw away what the last had heard.
- **A change of microphone starts the pool again.** When a recording is made through a
  device other than the `device` of the row in force, the pool is emptied. That row
  stays in force meanwhile: the pitch of a voice does not depend on what records it.
  When the new pool is full enough for a first row, a `running` row is written from it,
  whatever the size of the shift. So a device that the trackers read differently is
  found out in a dozen syllables, and not only after the old speech has faded. If the
  app closes before that, the pool goes on from its last `carried` row and the ordinary
  test of `calib_shift` applies.
- **The voice check** in settings records `voice_check_ms` of the learner talking, in any
  language, and writes a `voice_check` row at once. That row is in force from then on.
  Its speech has no tones to sort it by, so it stays in its row and the pool starts
  empty. Later answers fill the pool, and their middle takes over only when the pool is
  full enough for a first row and that middle lies `calib_shift` or more from the
  check's. It is never required.

**While the scale is provisional** it still has a width, which comes from the settings, and
a middle, which is taken from the recording itself: the recording's own median sits at
2.5. That middle is for drawing the curve and for nothing else. Rises, falls and ranges
are differences, and are measured as always. Height is not known, so no condition on
height is applied: not a first tone's middle value, not where a second tone ends, not a
fourth tone's peak, not the lines at 2.0 and 3.0. Putting those lines on a scale centred
on one recording misjudged it: a fourth tone said alone has its own median low in its
fall, and its peak then seemed too low, or too high, by wherever that median fell.

What is left of each band is its shape, and each tone is judged on that alone:

| Tone expected | `right` | `wrong` | Otherwise |
|---|---|---|---|
| First | Never. A level tone may be a first or a plain low third, and only height tells them apart. | Its range is 1.0 plus `doubt_margin` or more. | `unsure`, with the reason `provisional` |
| Second | It rises by at least 1.0 from its lowest point to its end, ends less than 1.0 below its highest point, falls by less than 1.0 from its start to its lowest point, and is in creak for less than `t3_low_share` of the stretch. | One of the four is missed by `doubt_margin` or more. | `unsure`, with the reason `doubt` |
| Third | Its tracked part does not have the fourth tone's shape for its place, and it either creaks for `t3_low_share` of the stretch or more, or dips: it falls by at least 1.0 from its start to its lowest point and rises by at least 1.0 from there to its end. | Never. Without height, a low dip cannot be told from a rise in the middle of the voice, nor a low fall from a high one. | `unsure`, with the reason `provisional` |
| Fourth | Its highest point comes in the first half, and from there to its end it falls by at least 2.0, or by at least 1.0 when another syllable follows. | One of the two is missed by `doubt_margin` or more. Where the stretch ends in creak, a fall that is too small does not count for this: the end is not known, and the syllable is `unsure`. | `unsure`, with the reason `doubt` |

- The second tone's third condition stands in for the two on height that it has lost.
  Without it a full third tone, which dips and then rises, had a second tone's shape.
- **A third tone is never `wrong` here.** Height is what tells a low dip from a rise in
  the middle of the voice, and a low fall from a high one, and height is not known.
  Three curves, each a third tone on a set scale, show why nothing less will do. Asked
  as a third tone before the scale is set, each is `unsure`.
  - 2.4, 1.9, 1.5, 1.8, 2.6 falls 0.9 and rises 1.1. By shape it is a second tone, by a
    tenth.
  - 1.9, 1.5, 1.4, 2.0, 3.0 falls 0.5 and rises 1.6. By shape it is plainly a second
    tone. On a set scale it is low for four fifths of its length, and no second.
  - 2.9, 1.9, 0.9 and then creak falls 2.0 before the creak. By shape it is a fourth
    tone. On a set scale its peak, at 2.9, is too low for one.
- **A stretch in creak for `t3_low_share` of its length or more is no second tone.**
  Creak is the bottom of a voice, and a second tone does not live there. So a creaky
  third tone of which only the last rise could be tracked is `right`, as the shared
  example needs, and asked as a second it is not.
- **A stretch that ends in creak has no known end.** The voice went on down into the
  rattle, and without a scale nothing says how far. A fall is measured over the tracked
  part alone. Where that is too little for a fourth tone, a syllable asked as a fourth
  is `unsure`, and not `wrong`. Take 4.4, 3.6, 2.9 and then creak to the end, said
  alone. Its tracked part falls 1.5: asked as a fourth it is `unsure`. On a set scale
  it is `right` (4.7). By its shape the same curve is also what a third tone looks
  like, falling a little and then creaking, and asked as a third it is `right`. That
  is a leniency of the first dozen syllables. It ends when the scale is set, which
  shows that the curve began high.
- **No curve is `right` for two tones here either.** A second tone ends less than 1.0
  below its highest point and a fourth at least 1.0 below it. A third tone that is
  `right` has neither of those shapes. A first tone is never `right`.
- A syllable judged this way has a margin as in 4.7, taken over the conditions that were
  applied.
- The faults keep their names: `not_level` for a first tone, `not_rising` for a second
  that does not rise or ends below its highest point, `rises_late` for a second that
  dips first, and `not_falling` for a fourth. A third tone is never `wrong` here, so
  `not_low` is not found, and `too_low` is a fault of height and cannot be found
  either.
- **The brisk fourth tone of 4.5**, said alone before any scale is set: its highest point
  is its start, and it falls 2.4 from there to its end. It is `right`. Where its own
  median falls does not come into it.

This is where the first dozen or so syllables of a new learner fall.

### 4.7 Judging a tone

**The bands** are the table of file 05 section 4.5, shared by both files, so that a learner
is held to what the clips are held to. This module made five changes to it, each to keep
one tone from passing as another:

- a second tone must end at 3.0 or above, and must spend less than `t3_low_share` of the
  judged stretch at or below 2.0;
- a third tone said alone or at the end must stay at or below 2.0 for at least
  `t3_low_share` of the judged stretch. The two conditions exclude each other, so a full
  third tone, which dips and then rises as far as a second tone does, is not taken for
  one;
- a third tone said alone or at the end must not be above 3.0 in the first half of the
  judged stretch. A fourth tone falls from the top into the bottom and stays there, which
  met every other condition of a third; its rise, where it has one, comes in the second
  half and is untouched;
- a third tone before another syllable must not rise above 3.0 anywhere, for the same
  reason, unless it is a fuller dip that passes as a third tone said alone;
- a fourth tone's peak must come in the first half.

With the last three of these, a third tone and a fourth exclude each other: one may not be
high early, and the other must be.

**No curve passes as two tones.** A second outside check found three that still did. Each
sat on an edge that two bands shared, or in a gap that neither closed. Four more changes
were made to the table, and file 05 section 4.5 now lists, for every pair of tones, the
one measure that keeps them apart:

- a first tone's range must be under 1.0, where it had been at most 1.0. A rise or a fall
  of exactly 1.0 is a second tone or a fourth, and no longer a first as well;
- a second tone must end less than 1.0 below its highest point, and a fourth tone's fall
  is measured from its peak to its end, so one number divides the two;
- creak counts as time at or below 2.0, and a first tone may not be in creak for
  `t3_low_share` of the judged stretch or more. Going through every pair turned this one
  up: a creaky third tone of which only the last rise could be tracked passed as a first;
- an edge belongs to one band (2 below).

| The curve, as its judged stretch | Before | Now |
|---|---|---|
| 3.0, 3.5, 4.0 | `right` as a first tone and as a second: its range and its rise are both exactly 1.0 | `right` as a second. Asked as a first it is `unsure`: the range is at the edge and not under it. |
| 4.2, 3.7, 3.2, before another syllable | `right` as a first and as a fourth | `right` as a fourth. Asked as a first, `unsure`. |
| 4.7, 4.6, 2.2, 2.3, 3.4, before another syllable | `right` as a second, since it rises 1.2 from its lowest point and ends at 3.4, and as a fourth, since it peaks early and falls | `right` as a fourth, with a margin of 0.3. Asked as a second it ends 1.3 below its highest point: a margin of −0.3, which is `unsure`. |

Six things about a learner are not in that table.

**1. The measures.** For each syllable, over the judged stretch: its values at the start
and the end; its lowest and highest; its middle value, which is the median; the share of
the stretch spent at or below 2.0; where the lowest and the highest fall; its highest
within the first half; how far it ends below its highest point; and whether it creaked,
and for what share of the stretch. These are the `features` of the result.

- A stretch marked as creak has no pitch value. It counts as time at or below 2.0, and
  every other measure is taken over the rest of the stretch.
- **Where the judged stretch ends in creak after its tracked part has already fallen**,
  by 1.0 or more from its highest point, its end is not its last tracked value: the
  voice went on down. On a set scale the end is then taken as the lower of that value
  and 2.0, and the fall is measured to it. So 4.4, 3.6, 2.9 and then creak, said alone,
  ends at 2.0 and falls 2.4: a fourth tone. Measured to 2.9 it fell 1.5, and was marked
  wrong for falling too little. The condition matters. A level 4.0 that ends in a moment
  of creak has not fallen: it keeps its end at 4.0 and stays a first tone, and no
  fourth. And a rise that ends in creak is not turned into a fall.
- **An instant the trackers threw out is no part of the stretch.** Every measure, a share
  included, is taken over the instants that were tracked or marked as creak. Counted in,
  thrown-out instants thin a share out. Three low instants of five tracked are a share
  of 0.6, a third tone's. Set against ten, with five thrown out, they were 0.3, and the
  same curve passed as a second tone as well.
- The first half of the stretch runs up to its middle and includes it. Where the highest
  value is reached more than once, its place is the first.
- A fall is measured from the highest point to the end.

**2. The margin.** Each condition of a band is met or missed by some distance on the scale.

- A condition on a share or a place is put on the same footing by multiplying it by five.
- A yes-or-no condition, such as creak, counts as met by `margin_full` or missed by it.
- A tone's margin is the smallest margin among its conditions: positive inside the band,
  zero at its edge, negative outside. Where a band offers a choice, as a third tone may be
  low or may creak, the better of the two counts.
- **An edge belongs to one band.** A condition worded "at least" or "at most" is met at
  its edge. One worded "under" or "less than" is not: at the edge its margin is zero and
  it is missed. File 05 words the table that way, and this rule is how the two files
  agree at an edge. An edge is not a rare place. A share is counted in whole frames:
  four frames in ten at or below 2.0 is a share of exactly `t3_low_share`, which is a
  third tone's and not a second's.

**3. The verdict.** All four tones are measured.

| Verdict | When |
|---|---|
| `right` | Every condition of the tone expected is met. Its margin is then zero or more. |
| `wrong` | The margin of the tone expected is `-doubt_margin` or less. |
| `unsure`, with the reason `doubt` | Anything between: a margin under zero and over `-doubt_margin`, or a condition missed at its very edge. |

- The doubt lies on one side only. An answer just over the bar is right, and one just
  under it is can't tell. That is the lean the first decision asks for.
- **No curve is `right` for two tones.** The bands keep every pair apart (file 05 section
  4.5), so when every condition of one tone is met, some condition of each of the others
  is missed. An earlier rule let the tone expected pass when another fitted a little
  better, within a setting called `near_best`. With the bands apart it had nothing left
  to decide, and it is gone. This matters beyond the verdict: file 07 declares a spoken
  syllable at one chance in four, which holds only if a curve can pass as one tone.
- `heard_tone` is the tone expected when the verdict is `right`. Otherwise it is the tone
  whose conditions are all met, where there is one, and there is never more than one. A
  flat voice in the middle of the scale is no tone at all: it is wrong for a first tone,
  as `too_low`, and nothing is named as heard.
- `heard` names a sound node only where the same syllable in the tone heard is a built
  sound. File 02 records a mix-up from it.

**4. The faults** are the missed conditions of the tone expected, one each:

| Tone | Condition missed | Fault |
|---|---|---|
| First | Its middle value is under 3.5 | `too_low` |
| | Its range is 1.0 or more | `not_level` |
| | It is in creak for `t3_low_share` of the stretch or more | `too_low` |
| Second | It rises less than 1.0 | `not_rising` |
| | It ends 1.0 or more below its highest point | `not_rising` |
| | It ends under 3.0 | `too_low` |
| | It stays at or below 2.0 for `t3_low_share` of the stretch or more | `rises_late` |
| Third | It never reaches 1.5 and does not creak; or it does not stay low; or it is above 3.0 in the first half; or, before another syllable, its middle value is over 2.0 or it rises above 3.0 anywhere | `not_low` |
| Fourth | Its peak is under 3.5 | `too_low` |
| | From its peak to its end it falls too little, or its peak comes in the second half | `not_falling` |
| Neutral | It is as long as the full syllable it is measured against | `too_long` |

**5. The third tone.** At the end of an answer it passes when it is low and did not begin
high: level, falling a little, or dipping. Before another syllable it passes as the low
tone file 05 calls for, or as a fuller dip, which is how a careful speaker may say it. A
rise at the end is neither needed nor a fault.

**6. The neutral tone** is not put to a band. Its pitch depends on the tone before it, and
what marks it is that it is short and light. It is judged on its length against the
nearest syllable before it that has a tone of its own (4.4): `right` at
`neutral_len_right` or less; `wrong`, as `too_long`, at `neutral_len_wrong` or more; and
`unsure` between, with the reason `doubt`. One study found a neutral syllable about 61
percent as long as a full one, which is why the measure has to be a full one: against
another neutral syllable a good one comes out near 1.0. Where no syllable with a tone
comes before it in the recording, it is `unsure`. File 05 holds its clips to the same
`neutral_len_right`, so that no model is longer than a learner copying it may be.

**Other sayings.** An answer is judged against `spoken_reading` and against each entry of
`spoken_alt`, and the saying that fits best stands. Nothing else is accepted in place of a
tone change. Two third tones said as two low tones are wrong, as they would be to a
listener.

**The score** of a syllable is 0.5 plus its margin divided by twice `margin_full`, kept
within 0 and 1: 0.5 at the edge of the band, 1 when it is `margin_full` inside. A neutral
syllable's score runs from 1 at `neutral_len_full` of the length of the syllable it is
measured against, through 0.5 at `neutral_len_right`, to 0 at `neutral_len_wrong`.

### 4.8 The verdict on an answer

Only the syllables asked for count.

| Syllables | Answer |
|---|---|
| All `right` | `right` |
| Any `wrong` | `wrong`, whatever the others are |
| None `wrong`, at least one `unsure` | `unsure` |

- The answer's score is the lowest among its asked syllables that were judged, so a word
  is as good as its weakest syllable.
- A can't-tell answer is stored with no score and no parts. File 02 treats it as it treats
  any attempt no scorer could judge: no grade, no fluency, nothing learned. Its recording
  is kept, and a better scorer may judge it later through a rescore.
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

**The forced choice.** `choose` takes a stretch of sound and a list of candidate syllables
and says which one the sound is. It returns the winner, or none, and a margin where its
tool gives scores. Four tools can do the work:

| Tool | What it gives | Known limits |
|---|---|---|
| `spotter`: a keyword spotter, used through its toolkit, with every candidate as a keyword | The one that fired. No score. | Its maintainers say short sound is harder for it. Its units cannot tell the vowels of `zi`, `zhi` and `ji` apart. |
| `aligner`: a forced aligner in the same toolkit, given the candidates as alternative pronunciations | The one the sound fits best, read off the sounds it aligned. No score. | Its model's own description says it cannot judge how good a pronunciation is. |
| `direct`: the spotter's 12 MB model, or a phone recogniser of 64 million weights, run directly and scored for each candidate | A score for each, so a margin | It needs code of its own. The recogniser's authors say its output drifts toward dictionary forms on learner speech. |
| `none` | Nothing | |

- **For a clip** any of the first three will do. File 05 section 4.6 tries them in that
  order and keeps the first that passes its test, in `forced_choice_by`.
- **For a learner** only `direct` will do. A learner's sound is called wrong by a margin,
  and a tool without scores has none to give.

**The method for a learner**, when it runs: for each asked syllable, the sound expected is
put to `choose` against its near-misses over that syllable's span.

- The near-misses are file 01's `close_sounds`, with the tone held the same: the same
  syllable with an easily confused opening consonant or ending.
- File 01 had left one comparison to this file: pairs of consonants that never stand
  before the same rest of syllable. They are the commonest errors of all. Raters heard
  beginners' `zh` as `j` 37 percent of the time, `ch` as `q` 35, and `sh` as `x` 22. File
  01's lists now carry these three pairs, compared across a table of matching rests in
  `phonology.toml`: `zha` against `jia`, `zhu` against `ju`. The vowel pair `u` and `ü`,
  as in `lu` and `lü`, has joined the endings. So `close_sounds` returns them all.

| `sound_verdict` | When |
|---|---|
| `right` | The sound expected wins. |
| `wrong` | A near-miss beats it by `sound_sure_margin` or more, on a pair that passed its test. |
| `unsure` | Anything else. Nothing is shown or said. |

- A syllable whose sound is `wrong` is wrong, whatever its tone, and scores 0. Otherwise
  its tone decides, as before.
- `sound_heard` names the near-miss, which is always a built sound, and file 02 records
  the mix-up. `sound_part` says where it differs from the sound expected: in its opening
  consonant, in its rest, or in both, as `jia` differs from `zha`.

**Proven** means, on recordings whose content is known, the human syllables and words of
file 05:

- each recording's own label beats its near-misses in at least `sound_win_min` of cases;
- for each pair of sounds, the same holds in at least `sound_pair_min` of cases. **A pair
  that fails is never judged**, even with the scorer on. So it can come into use for
  `b` against `p` while staying silent on `n` against `ng`.

`speech prove` runs this test and writes the outcome to `proof.json`, with the pairs that
passed (4.13). A scorer that meets it is ready. The learner then decides: the report is
theirs to read, and `speech_set_sounds` is theirs to call. One study is worth knowing when
they do: feedback that was right two times in three taught as well as feedback that was
always right, and feedback right one time in three taught worse.

**Memory.** The trackers and the voice-activity model are a few megabytes of weights. The
tools above run from 12 MB to a few hundred. None comes near what 16 GB allows, but no
figure for what any of them holds in memory on this machine was found. So the cost is set
as a limit and then measured: the service may hold no more than `service_mem_max`. It
reports what it holds, `speech_status` returns it, and a tool that takes it past the limit
is not chosen.

### 4.10 Speed

The three verdicts come from one pass: the same curve, the same margins. Saying can't tell
costs nothing extra.

| Step | Target |
|---|---|
| The quiet that ends a recording | `end_silence_ms`, or `end_silence_long_ms` for more than two syllables. None when the done key is pressed. |
| Writing the file | Under 20 ms |
| Scoring a recording of one second, with the models loaded | Under 300 ms |
| From the end of speech to the verdict, for one or two syllables | Within `feedback_ms` |

- A longer answer waits out the longer quiet first, and so takes a little over a second.
- Past `busy_after_ms` the lesson shows that it is working.
- **An answer never waits longer than `score_timeout_ms`.** If no reply has come by then,
  for whatever reason, it is stored unscored and the lesson moves on. It is scored when
  the service next answers (4.11).
- Every reply carries the time it took, and the core logs it, so a slow machine or a slow
  model shows up.

One benchmark puts the fastest trackers at more than a hundred times real time on one
processor core of another make. Nothing has been timed on this machine.

### 4.11 The speech service

- **What it is.** One Python process from the `speech/` package, on Python 3.14. It is
  told where its `speech/` folder is, loads its models from there once, and then answers
  one request at a time. It reads no proof: the core does, since only the core knows which
  content is installed.
- **Started by the Rust core**, with its own process API, by `speech_command` in
  `settings.json`. By default that is `uv run`, without syncing and offline, on the
  package's own project, with Python's output unbuffered.
- **What that default assumes.** For now the program runs on the machine it is developed
  on, and nothing is bundled with the app. The default command needs three things to be
  there already: `uv` itself; the repository's `speech/` project, at the path the command
  names, which the app writes into `settings.json` the first time it is run from a
  checkout; and that project's environment, made once beforehand with the network on, by
  `uv sync`. After that nothing is fetched: the command runs offline and syncs nothing,
  so a lesson never waits on a download. A runtime packed inside the app, with its own
  interpreter and the package's libraries, is later work. It is needed only if the
  program is ever to run on a machine that has no checkout of the repository. The
  command is a setting so that it can change then without the core changing.
- **Started early**, by `speech_prepare`, when a loop or a review batch that may ask for
  speech is prepared, and not at the first spoken answer. With `speech.use` off it is
  never started.
- **Ready** when its first line arrives. No line within `start_timeout_ms` counts as a
  failed start.
- **It holds nothing between requests.** The scale it needs arrives in each request.
- **Failure.** When the process dies, or a request passes `score_timeout_ms`, the answer
  in hand is stored unscored (4.10). Behind the lesson, the core stops what is left of the
  process and starts it again. A second failure in one session marks the service down
  until the next, and `speech_prepare` leaves it down.
- **While assessment is unavailable**, the lesson engine uses a practice substitute in
  a loop and omits the question from review. If assessment becomes unavailable after an
  answer is in hand, preserve the submitted recording as unscored. The lesson plays
  the model and moves on.
- **Every request to score names its attempt.** A `score` request carries the attempt's
  ID, and
  the core writes a result only for an attempt that is still waiting for one. The wait
  ends at `score_timeout_ms`. It also ends when the lesson engine leaves the run: it
  then stores the answer unscored at once (file 07). A reply that comes after the wait
  has ended is discarded. So a late reply can never be written onto an attempt already
  stored, or into the profile that was opened next.
- **Catching up.** When the service is up, the core reads `learner_unscored` and
  checks each attempt's saved `expected` with the current proof. Score eligible
  answers on the calibration they name and append results with
  `learner_record_rescore`. Skip an answer whose proof does not hold, and go on through the
  later ones. Recheck skipped answers when proof coverage changes or the profile
  opens. Backfill uses saved audio and needs no microphone.
  Practice steps, a "don't know", an answer a scorer saw and could not tell, and a take
  the core's gate refused are not among them: nothing is scored twice this way.
  Catching up works on the profile that is open, and stops when that profile is closed.
  What it had asked and not yet been answered is forgotten, the replies are discarded,
  and those attempts are still unscored the next time.
- **Ending.** The core closes the service's input, waits `shutdown_ms`, then stops it. The
  service also ends itself when its input closes or its parent is gone, because `uv run`
  stands between the two processes and a force-quit of the app would otherwise leave
  Python running.

**The pipeline starts the same program.** File 05's checks need this package's trackers and
bands, and the package cannot share the pipeline's Python version. So `clips check` starts
the service too, pointed at `data/speech/`, and asks it for `clip_tone` (the pitch check of file 05 section 4.5 on one
clip, on that voice's own scale) and `clip_choose` (the forced choice, by the tool named
in `forced_choice_by`). A clip and a learner are then judged by one piece of code.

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
as `media://localhost/capture/{attempt_id}`, cut to the bounds of the speech. With it comes the gain
that brings the recording to the loudness of the reference clip, measured from the two
files, so that the learner and the model are heard at one level. File 07 plays it and then
the model, on one key, and points the key out after a wrong or can't-tell answer.

### 4.13 Proving a scorer without a Mandarin speaker

Nobody at hand can say whether the learner's tone was right. So the scorer is tested where
the answer is known.

- `speech prove` runs the first four tests below, and the test of 4.9. The first two run
  on the hold-out: the labelled human recordings that file 05 keeps out of every fit (its
  section 4.5), read from the clip store, every one of them, whatever the pitch check
  made of it. The next two run on the clips of a content build. Each voice's middle
  comes from the store or from the `voice` table. It prints a report and writes
  `proof.json`: the scorer and parameter versions it ran under, the hash of each model
  file it loaded, the hash of the clips and of the hold-out it ran on, each result,
  whether the limits were met, and, for the sound scorer, the pairs of sounds that passed
  and a hash of the lists of close sounds they were drawn from.
- **Why a hold-out.** The clips in a build are there because they passed file 05's pitch
  check, which uses these same bands. Scoring them again says little about the bands: the
  hard cases were sifted out before the test began. The hold-out was never used to fit a
  band and was never sifted. What each recording says is known from its source's own
  label, so no Mandarin speaker is needed.
- The Rust core reads the proof. It holds for as long as the scorer, the parameters, the
  model files and the clips are the ones it was made with.
  - The clips are told by `clips_hash`, the build's own hash of the clips it contains
    and of what a scorer reads of each: what it says, its spans, its pace and its
    voice's range. File 01 writes it into the content and returns it from the graph. A
    span corrected on a clip whose sound did not change moves it. It is not the content
    version: a new picture or a corrected stroke changes that version and says
    nothing about speech.
  - The parameters are told by `params_version`, which covers every threshold of 4.15 and
    the values shared with file 05.
  - The model hashes must match the verified bytes in the published directory (2.4).
  - For the sound scorer the lists of close sounds must be the same as well. They come
    from `phonology.toml` by way of the content, so the core takes a hash of what
    `close_sounds` returns for every built sound, as `speech prove` did. A pair that is
    new since the proof is in no list of pairs that passed, and is never judged.
  - A proof that no longer holds is ignored, and its scorer counts as unproven.
- **Two proofs, by what is said.** A single syllable said alone needs the proof
  `isolated`. Every other spoken answer needs the proof `connected`: a word of several
  syllables, a frame, a word read inside a phrase. All of these take a step that a lone
  syllable does not: the learner's syllables are first found by lining the recording up
  with a clip (4.4), and only then judged. The number of syllables in the utterance
  decides, not the number judged, so a frame of which one syllable is asked for needs
  `connected`. Where the accepted sayings of an answer differ in length, the longest
  decides. The same rule is applied to a saved attempt, from its saved `expected`.
- **What each is measured on.** `isolated` uses the single syllables of the unfiltered
  hold-out, by the first two tests of the table below. `connected` uses pairs, by the
  same two tests: one utterance of several syllables recorded by two different voices,
  with the spans of both known. One recording stands as the clip, and is a clip of the
  build. The other stands as the learner: a held-out recording where the hold-out has
  the utterance, and otherwise another voice's clip. Words, frames and phrases count
  toward one total, and none needs a share of its own. A recording of several syllables
  with no partner is reported as left out. Each proof needs at least `proof_min_cases`
  tested recordings and must meet `tone_native_right` and `tone_swapped_right_max`. A
  recording counts once toward the floor, however many wrong tones it is asked as.
  `speech prove` runs the pair test with the others. `proof.json` and `speech_status`
  give the counts, what was left out and both shares for each proof.
- **What `connected` adds.** The bands are tested by `isolated`, on recordings that were
  never sifted. Most pairs are clips that passed file 05's check by those same bands,
  and say little more about them. What the pairs test is the step `isolated` cannot:
  that a learner's syllables are found in a recording of several, and judged on a scale
  built for another voice.
- **A build may have no `connected` proof.** A pair needs a second voice for the same
  utterance. File 05 promises one generated voice for words and phrases, with human
  collections and further generated voices where they are to be had (its section 4.1),
  and makes frames in the introducing voice alone. So the pairs are mostly words, and a
  first build may hold too few. Until `connected` holds, no spoken answer of several
  syllables is scored: in a loop file 07 puts a practice step in its place, and review
  leaves the question out (its section 4.15). Single syllables said alone do not depend
  on it, and are scored whenever `isolated` holds. Once `connected` holds it covers
  frames too, and a frame needs no second voice of its own: its neutral syllable is
  judged by length as a word's is, and words that end in a neutral syllable are
  expected among the pairs (section 7).
- **The test is made on each question.** `speech_can_score` refuses a question whose
  proof does not hold, and file 07 asks before it presents one. `speech_score` and
  catching up apply the same test before dispatch. A proof whose installed inputs do
  not match counts as no proof.
- **A proof is made again** after any build that changes a clip, and after any change to
  the scorer, its parameters or its model files. `speech install` puts the new one in
  place.
- **The hold-out is spent a little each time it is used.** A proof that fails and is
  followed by a refit has steered that refit, so the next proof is no longer a test on
  recordings the fit never saw. `proof.json` therefore counts the proofs that have been
  run on this hold-out, as `holdout_uses`, and `speech_status` reports the count.
  Nothing is tuned on the hold-out directly: every test of section 7 whose failure would
  move a setting runs on the other labelled recordings, the fitting side.
- `speech prove --recordings` runs the fifth and seventh tests: it scores a folder of
  recordings against the answers stated for them, the learner's own gestures or an open
  collection, and reports the same shares.
- The sixth test is counted from the learner's record by file 02's tool `learner speech`.

| Test | What is known | What must hold |
|---|---|---|
| The hold-out, each recording scored as if it were a learner's answer, with the scale built from its speaker's own middle | The tone each was recorded to say, from its source's label | At least `tone_native_right` come out `right`. |
| The hold-out again, each syllable asked as each of the other tones | The answer is wrong | No more than `tone_swapped_right_max` come out `right`. |
| The build's reference clips, scored the same way | Each passed file 05's checks, by these same bands. So this is no test of the bands. It shows that a scale built from a middle and the natives' width reads the voices the learner will copy. | At least `tone_native_right` come out `right`. |
| The same clips, each syllable asked as each of the other tones | The answer is wrong | No more than `tone_swapped_right_max` come out `right`. |
| The learner's own voice, saying a syllable high and level, rising, low, and falling, on purpose | The pitch gesture they meant | Each is read as the gesture it was. This tests the microphone, the trackers and the scale on the voice that will use them. It does not test fine judgement. |
| The learner's first spoken answers | Nothing about right or wrong | Once the scale is set, no more than `unsure_max` come out `unsure`. More than that and the scorer is impeding the lessons: its gates are loosened or the recording is fixed. The share with a retake is reported beside it. |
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

Every value is a starting point. The widths of the scale are fitted in hands-on test 2,
with the bands. Hands-on test 3 then tries them on the learner's own voice.

| Setting | Start | Used in | Where it comes from |
|---|---|---|---|
| `open_guard_ms` | 80 ms | 4.2 | Own guess |
| `lead_keep_ms` | 1,000 ms | 2.1, 4.2 | Own guess |
| `quiet_window_ms` | 100 ms | 4.2 | Own guess |
| `speech_rise_db`, `speech_min_ms` | 9 dB, 40 ms | 4.2 | Own guess |
| `tail_max_ms` | 200 ms | 4.2 | Own guess: longer than a small room rings after a clip. A brisk syllable can be shorter, which is why length is not the only test. |
| `tail_step_db` | 2 dB | 4.2 | Own guess. A sound that dies away steadily by 9 dB, which is what it takes to be seen to stop, is 3 dB quieter in each third than in the third before. A syllable holds its level before it lets go, so two of its thirds are alike. |
| `room_max_db` | −40 dB below full scale | 4.3 | Own guess |
| `end_silence_ms`, `end_silence_long_ms` | 500 ms, 800 ms | 4.2, 4.10 | Own guess. It is a delay every answer pays, set against cutting off a slow speaker. The longer one must exceed the pauses of a careful phrase, which are 300 ms. |
| `max_length_factor`, `max_extra_ms` | 3, 2,000 ms | 4.2 | Own guess |
| `idle_close_ms` | 120,000 ms | 4.2 | Own guess |
| `pause_ms` | 300 ms | 4.2 | Own guess |
| `min_level_db`, `min_snr_db`, `clip_run` | −45 dB below full scale, 12 dB, 3 samples | 4.3 | A sound editor flags runs of three; the others are own guesses |
| `retake_max`, `unusable_run` | 2, 3 | 4.3 | Own guess |
| `vad_min_speech_ms`, `vad_pad_ms` | 80 ms, 60 ms | 4.4 | The model's defaults are 250 ms and 30 ms, set for running speech |
| `align_cost_max` | 0.6 | 4.4 | Own guess, on a cost that is 0 for the same spectral shape and 1 for unrelated ones. To be set in hands-on test 2 as the cost that 95 in 100 of the reference clips stay under when one voice is lined up with another's clip of the same word |
| `warp_max` | 2 | 4.4 | Usual for this method: neither recording may run more than twice as fast as the other, once both are at one length |
| `span_voiced_min` | 0.5 | 4.4 | Own guess |
| `frame_ms` | 10 ms | 4.5 | Usual |
| `tracker_agree`, `voiced_min`, `judge_from`, `judge_from_first` | 1 semitone, 0.5, 0.3, 0 | 4.5 | File 05's settings table is the one in force for these four. Shown here for reading. |
| `voiced_min_ms` | 60 ms | 4.5 | Own guess |
| `creak_min_ms`, `creak_ratio`, `creak_level_db` | 30 ms, 0.6, 12 dB | 4.5 | Own guess. One study flags a halving where the pitch late in a syllable is under 0.6 of the pitch early in it. |
| `search_below`, `search_above` | 12, 14 semitones | 4.5 | Own guess |
| `scale_below`, `scale_above` | 6, 6 semitones | 4.6 | Own guess, an octave in all. Fitted on the reference voices. |
| `calib_min_voiced_ms`, `calib_min_syllables`, `calib_min_tones` | 4,000 ms, 12, 3 | 4.6 | One study: the median settles after about 10 s of read speech, not all of which is voiced |
| `calib_tone_min_ms` | 600 ms | 4.6 | Own guess: about two syllables, so that one odd syllable does not stand for a tone |
| `calib_window_ms`, `calib_shift` | 60,000 ms, 1 semitone | 4.6 | Own guess |
| `calib_carry_ms` | 10,000 ms | 4.6 | Own guess: about thirty syllables. That much, at most, is lost when the app is lost in the middle of a run. A run that ends writes what it heard whatever the amount. |
| The shapes judged while the scale is provisional | As in 4.6, with the bands' own steps of 1.0 and 2.0 | 4.6 | Own guess. They stand for a learner's first dozen or so syllables. |
| `voice_check_ms` | 10,000 ms | 4.6 | The same study |
| Tone bands, `t3_low_share` | File 05 section 4.5; 0.4 | 4.7 | File 05's table is the one in force. Fitted on the labelled recordings from both sides. |
| `doubt_margin`, `margin_full` | 0.5, 1.0 | 4.7 | Own guess, on the 0 to 5 scale |
| `neutral_len_full`, `neutral_len_right`, `neutral_len_wrong` | 0.5, 0.85, 1.1 | 4.7 | Own guess around the one measured ratio. File 05 holds its clips to the second, and sets it from the recorded words that end in a neutral syllable. |
| `sound_win_min`, `sound_pair_min`, `sound_sure_margin` | 0.97, 0.9, to be set | 4.9 | Own guess |
| `service_mem_max` | 1 GB | 4.9 | Own guess: far under what the machine has, and several times the largest candidate's weights |
| `feedback_ms`, `busy_after_ms`, `score_timeout_ms` | 1,000 ms, 1,000 ms, 3,000 ms | 4.10 | Within one second a person's flow of thought is kept |
| `start_timeout_ms`, `shutdown_ms` | 10,000 ms, 1,000 ms | 4.11 | Own guess |
| `curve_points` | 20 | 4.12 | Own guess |
| `tone_native_right`, `tone_swapped_right_max`, `false_wrong_max`, `unsure_max` | 0.95, 0.05, 0.05, 0.2 | 4.13 | Own guess |
| `proof_min_cases` | 50 for each of the two proofs | 4.13 | Own guess: under that, a share says little |
| `holdout_digits` | File 05 section 4.5; 0 to 4 | 4.13 | File 05's table is the one in force. About three labelled recordings in ten. |

### 4.16 The shared example

- **The scale.** Over their first loops the learner's spoken answers add to the pool,
  each syllable under the tone it was meant to have. What they repeat as practice in an
  introduction does not. The first loop is all third tones, so no row can be written in
  it. Later loops bring a second tone and a first. Once the pool holds four seconds of
  voiced speech from twelve syllables, with two syllables or more in each of three
  tones, the three are weighed alike and their median is 131 Hz. A `running` row is
  written: the scale runs from 93 Hz to 185 Hz, six semitones each side. Before that,
  their second and fourth tones were judged on shape, and their first tones came back
  can't tell.
- **好, said alone.** The learner hears `hǎo`, which dips and rises, and says it low and
  falling, with a rattle at the bottom and no rise. Its lowest point is at 1.0 and it
  stays under 2.0 for most of the judged stretch. It is right. The rise was never
  required.
- **你好.** The careful clip was asked for as `ni2 hao3`, and the scorer expects exactly
  that. The recording is lined up with the clip, which gives two spans.
  - The first syllable should rise. The learner said it level, in the middle of their
    voice: it rises 0.3 where 1.0 is needed, and ends at 2.8 where 3.0 is. Its margin is
    the worse of the two, −0.7, which is past the doubt, so it is `wrong`, with the faults
    `not_rising` and `too_low` and a score of 0.15. No tone fits it, so nothing is named
    as heard.
  - The second syllable is low and stays low. It is `right`, with a score of 0.75.
  - The answer is `wrong`, with a score of 0.15. Its parts are `speak` on `sound:ni2`,
    wrong, and on `sound:hao3`, right.
  - The clip plays again. The curve shows the first syllable flat under the model's rise.
    On the second try it rises 1.4 and passes. Only the first try is evidence (file 02).
- **A noisy moment.** A kettle is boiling during a take, and the speech stands only 10 dB
  above the room: enough to be found, and not enough to be judged. The take is `noisy`, is set aside as `…t1.flac`, and the question is
  recorded again. No try is used, and `retakes` is 1.
- **吗.** The learner repeats the frame `shì ma`. Only `ma` is asked for. It is 0.6 of the
  length of `shì`, so it is right. Its pitch is not judged. A frame is two syllables, so
  this is judged only in a build whose `connected` proof holds (4.13). In any other the
  same repeat is practice.
- **The `h` of 好** was said as an English one. Nothing is said about it: the sound scorer
  is off.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| Recording in the Rust core with `cpal`, on the plain hardware unit | The sound must be untouched, and Apple's processing attaches only to its voice unit | Research pass: read in the library's source at version 0.18, and in WebKit's, which opens the voice unit whenever echo cancellation is on. Apple's own talk says microphone modes need the voice unit; that dates from 2021. | The web view, with echo cancellation off, through an audio worklet |
| FLAC written once, at the end, by a pure-Rust encoder (`flac-codec`) | Lossless, and an answer is a few seconds long | Research pass: its writer finalises the stream's header. The other pure-Rust encoder describes itself as early-stage. That its writer takes tags is not yet checked. | libFLAC through its bindings |
| A plain level rule in the core to end a recording; a small voice-activity model (Silero) in the service for the exact bounds | Stopping must be instant and must work with the service down | Research pass: the model is MIT, 2 MB, an ONNX file, at version 6.3. No test of it on single syllables or soft starts was found. Its own Python package needs a large framework, so the model file is loaded directly. | Bounds from level alone |
| Python 3.14 for the `speech/` package | The ONNX runtime, which it needs, has no build for 3.15 on this machine | Research pass: the package index, read 30 November 2026 | Python 3.13 |
| Two pitch trackers that must agree, picked in hands-on test 2 from SwiftF0, pYIN and DIO. Praat, through `parselmouth`, is kept as a referee in the pipeline, in an environment of its own, and is no part of the `speech/` package. | One tracker's octave errors would pass as tones. Nothing under the GPL sits in the program itself, which keeps the option of sharing it. | Research pass: one benchmark, by SwiftF0's own author, ranks it first and `librosa`'s pYIN last, at 180 and 10 times real time. `parselmouth` wraps a Praat from before the method its manual now recommends. | As in file 05: a third tracker as tie-break |
| Syllables found by lining the recording up with the reference clip | It needs no acoustic model and no Mandarin speaker, and the clip's spans are already known | A long-established method. Not tried here on a learner against a generated voice. | Lining up by the sound scorer's model. Until then, single syllables only: a frame is lined up too. |
| The tool for the forced choice picked by test from those of 4.9 | None is known to work on single syllables | Research pass, as given in 4.9 | For a clip, file 05's `none`. For a learner, the sound scorer stays off. |
| The service started with Rust's own process API, one JSON message per line | File 00's boundary. `uv run` stands between parent and child, so the service must be able to end itself. | Research pass: uv's documentation; Python holds back piped output unless told not to | Tauri's shell plugin, which stops its children when the app exits |
| For the port: ONNX models run from Rust | One tracker and the voice-activity model are ONNX files | Research pass: the ONNX runtime's Rust binding is still a release candidate; the speech toolkit's crate is at 2.0.3 | Stay on the Python service |

## 6. Failure cases

| Case | What happens |
|---|---|
| No microphone, or permission refused | `voice_begin` fails with the reason. The lesson goes on without speech, as with `speech.use` off, and the learner is told what to allow. |
| The device goes away during a recording | The take is `interrupted` and asked again. It counts as an interruption. |
| The window loses focus during a recording | The same. |
| The learner asks for a replay while the microphone is open | The microphone closes first. Nothing of the clip is recorded, and it opens again when the clip has ended. |
| Nothing is said for `idle_close_ms` | The microphone closes. Nothing is kept or counted, and the question waits to be opened again. |
| The done key is pressed with nothing said | The take is `silent` and is asked again. |
| A take is too quiet, clipped, noisy or cut off | It is set aside and asked again, with the reason shown. No try is used. |
| The learner starts speaking before the microphone opens | The take is `cut_off` and asked again. This is seen when their voice first stops. |
| The learner says one brisk syllable just as the clip ends, before the microphone opens or over the last of the clip | It is shorter than `tail_max_ms`, but it does not fade as a dying clip does, so it is not dropped as one. The take is `cut_off` and asked again at once, with the reason shown. |
| The room is loud when the microphone opens, and stays so | Its level is taken as the room's quiet. Speech must rise above it to be found, and is `noisy` unless it stands well clear. With nothing found, the take is `noisy`, not `silent`. |
| A noise begins while the microphone waits, and does not stop | It is taken for speech, and the take runs to its longest and is `cut_off`. At the next opening it is the room's quiet. |
| The same question cannot be recorded after `retake_max` retakes | The attempt is stored with the verdict `unusable`, unscored, and the lesson moves on. Where the fault was the core's own finding, the core writes the result itself, as `speech.gate`, so the attempt is settled even with the service down and is not taken for one still waiting for a scorer. |
| `unusable_run` attempts in a row cannot be judged | Speaking is paused for the session and the learner is told why. `voice_resume` lifts it. |
| The recording cannot be written | No attempt is stored, as file 02 requires. The learner is told and spoken exercises pause. |
| The learner says a different word, or half of it | The recording does not line up with the clip. The answer is `unsure`. Nothing is marked wrong. |
| The learner leaves one syllable out | The path may not squeeze the clip's syllable into a few frames. That syllable is not found, and it and the syllables beside it are `unsure`, as `alignment`. The rest is judged, except a neutral syllable measured against one of those. |
| The learner says one syllable twice | The clip has no place for the second saying. Where the stretch it is forced onto costs more than `align_cost_max`, that syllable is not found, as above. Where it does not, the syllables are judged on spans that may be off by one saying. Section 7 has the test. |
| A neutral syllable follows another neutral syllable, as in 妈妈的 | It is measured against the nearest syllable before it that has a tone of its own. |
| The two trackers disagree through most of a syllable | That syllable is `unsure`. |
| The scale is still provisional | Shape is judged and height is not. First tones and plain low third tones are `unsure`, and no third tone is `wrong`. |
| An answer lands just under the bar | `unsure`. The model plays again and the lesson moves on. |
| The learner has a cold | The middle follows within a session or two. The pool is carried from one run to the next, so a slow drift adds up. The voice check sets it at once. |
| The learner changes microphone | The pool starts again for the new device. The row in force stays until the new pool is full enough to replace it (4.6). |
| The learner's first answers are nearly all third tones | No row is written until three tones each hold `calib_tone_min_ms`, and the middle is then taken with the tones weighed alike. Until then the scale is provisional. |
| The app closes with speech in the pool that no row holds | A run that ended wrote its pool out (`speech_rest`). What is lost is what the run in hand had heard since its last row, and never more than `calib_carry_ms` of voiced speech. |
| No reply within `score_timeout_ms`, or the service dies | The answer is stored unscored and the lesson moves on. The service is started again behind the lesson, and the answer is scored when it is up. |
| The service does not start, or fails twice in a session | It is down until the next session. No scored spoken question is put while it is: a loop uses the practice substitute and review leaves the question out (4.11). An answer already in hand is stored unscored. |
| `uv` is not installed, or the `speech/` project's environment was never made | The service does not start, and the row above applies. `speech_status` says it does not answer. Nothing is fetched to mend it: the environment is made once, by hand, with the network on (4.11). |
| A run is left, or the profile is closed, while an answer is being scored | The lesson engine stores the answer unscored at once (file 07). The reply, when it comes, is discarded. The answer is scored later by catching up, in the profile whose folder holds its recording. |
| The app closes, or is lost, after a recording was written and before its attempt was stored | The file stays in `captures/` with no attempt beside it, like a take set aside. Nothing reads it, and the question is asked afresh (file 07). |
| The app is force-quit | The service sees its input close and ends itself. |
| The clip named as the reference is gone from the content | Another clip of the same owner stands in, of the same voice and pace where there is one (4.4). The result names it and sets `reference_substituted`. With none, an answer of several syllables is `unsure`, as `no_reference`. |
| The proof was made under another scorer or parameter version, with other model files, or on other clips | It is ignored, and `speech_status` says so. The answers it covered are not put as scored questions: a loop uses the practice substitute and review leaves them out (4.13). Answers stored unscored earlier are scored once a proof holds. The sound scorer is not ready, and `speech.sounds` reads as off. |
| A proof holds and says the tone scorer missed a limit | The same, for the answers that proof covers. They are not judged until the bands are fitted again, on the fitting side, and a new proof meets the limits. That proof counts one more use of the hold-out. |
| The lists of close sounds have changed since the proof | The sound scorer is not ready until it is proved again. The tone scorer's proof is untouched. |
| The sound scorer is on and a pair failed its test | That pair is never judged. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| The built-in microphone, read this way, gives sound clean enough to track pitch at speaking distance | Hands-on test 3: recordings at the learner's usual seat, and their noise and level | A headset; or stricter gates and more retakes |
| The sound really is unprocessed | Record a known signal through a loopback input; compare with the system's microphone mode changed | Record through a device that bypasses the built-in array |
| A level rule ends a recording at the right moment | The share of takes cut off or run to their longest | The done key only; or the voice-activity model run in the core |
| Sound at the opening is sorted rightly: the clip dying away, a learner who began early, and a steady noise | Scaffold: words begun early, short knocks, a fan left running | A longer guard after the clip; or the voice-activity model run in the core |
| A clip's tail is quieter by `tail_step_db` in each third than in the one before, in the learner's room, and a syllable is not, even one caught only as it ends | Scaffold: the tails of clips played through the built-in speakers, and single syllables begun before, just before and just after the microphone opens | Move `tail_step_db`; or open the microphone only once the room is quiet |
| The voice-activity model finds one syllable and keeps a soft start | Its bounds against bounds marked by eye on the reference syllables | Bounds from level alone, padded more |
| Lining up with the clip finds a learner's syllables, also between a low voice and a high one, and where two syllables join with no consonant between them, as in 可以 | The reference clips of one voice lined up with another voice's, where both spans are known: how far each boundary lands from the known one, by pair of voices and by kind of join | Line up by the sound scorer's model; until then, single syllables only. For joins alone: leave the last part of a syllable that runs into the next out of its judged stretch. |
| A first build holds at least `proof_min_cases` utterances of several syllables recorded in two voices | The count of pairs in the report of `speech prove` | Spoken answers of several syllables stay practice until a second voice is built for words (file 05 section 4.1) |
| Words that end in a neutral syllable are among the pairs, so that the length judgement a frame relies on is exercised | The report's count of neutral syllables tested among the pairs | A `connected` proof that tested none does not admit a frame |
| A bound of `warp_max` on the path, and a check of each syllable's own stretch, catch a syllable left out without refusing a slow or uneven learner | The fitting side's recorded words with one syllable cut out of the recording, and the same words slowed unevenly. Not the hold-out's: a test that moves a setting may not use it. | Move `warp_max` and `span_voiced_min`; or line up by the sound scorer's model |
| A syllable said twice is caught by the cost of its own stretch | The fitting side's recorded words with one syllable doubled by splicing: the share in which a syllable comes out not found | Count the voiced stretches of the recording against the syllables asked for, and say `unsure` for the whole answer where they differ |
| The middle of a voice can be learned from a dozen syllables of a beginner's Mandarin, with the tones weighed alike | The middle from the learner's first answers against the one from a voice check. On the fitting side's recordings: the middle from three tones weighed alike against the middle from all of that speaker's recordings. | Ask for all four tones before the first row; or a short voice check is asked for once, before the first spoken exercise |
| On shape alone a rise, a fall and a dip are told apart well enough for the syllables said before the scale is set | The fitting side's recordings, judged as if the scale were provisional: the share `right` as labelled, the share `right` as another tone, and the share of third tones that come out `unsure` | Say `unsure` for everything but a clear fall and a clear rise until the scale is set |
| The natives' width suits a learner's voice | The share of the learner's deliberate high and low gestures that fall outside 0 to 5 | Fit the width per learner from the voice check |
| The bands tell the tones apart in a learner's voice as they do in the clips | The tests of 4.13 | Refit; add a measure such as slope; widen the doubt |
| A one-sided doubt keeps false corrections rare without passing too much | False `wrong` on experts' marks where they can be had; otherwise the swapped clips | Doubt on both sides of the bar |
| Can't tell stays under `unsure_max` | Counted on the learner's first answers | Loosen the gates; fix the recording |
| Judging a neutral syllable on length alone is enough, measured against the nearest full syllable before it | The recorded words that end in one, and the same words with the last syllable asked as a full tone. The build's phrases in which one neutral syllable follows another, such as 妈妈的, scored as answers. | Add its pitch against the tone before it; widen the limits for a neutral syllable that ends a phrase, which is drawn out |
| The hold-out's labels are right often enough for `tone_native_right` to be reached on recordings nobody sifted | `speech prove`: the share of held-out recordings that come out `right` as labelled, by source and by tone | Fit the bands again, on the fitting side only. The refit has been steered by the hold-out, and the next proof counts that (`holdout_uses`, 4.13). If one source's labels are the cause, prove on the others and say so in the proof. |
| The default command starts the service with the network off | Scaffold: `uv run`, offline and without syncing, on a project whose environment was made beforehand | Name the environment's own interpreter in `speech_command` |
| Two trackers agree often enough on a soft, breathy or creaky voice | The share of each syllable kept, by tone, on the learner's recordings | Another pair; or a third tracker as tie-break |
| The room is quiet `open_guard_ms` after a clip ends, so that the clip's tail is not taken for speech | Record the room after clips, in the scaffold | A longer guard; or headphones |
| Scoring fits in `feedback_ms` on this machine | Timed in hands-on test 3 | A faster pair of trackers; score while the quiet runs out |
| One of the tools can tell near-misses apart on a single syllable | 4.9's test on the human syllables | The sound scorer stays off, and file 05's short clips pass on tone alone |
| A scorer proven on native recordings does not reject a learner's correct sounds too often | Experts' marks where they can be had | It stays off; or shows only what it is surest of |
| The encoder writes the tags this file names | Scaffold | A small text file beside the recording |
| The service ends when the app is force-quit | Scaffold | The core records its process ID and clears it at the next start |

## 8. Build steps and acceptance checks

File 05's checks run on part of this module: the pitch trackers, the tone bands, the forced
choice, and the service as far as starting, answering and ending (steps 6, 8 and 16 below,
and that much of step 11). Those are built first, with the pipeline, at step 1 of the
overview's build order. The rest follow at its step 6.

1. **Microphone.** A recording is FLAC, one channel, 24-bit, at the device's rate, with
   the six tags of 2.1. A known signal fed through a loopback input is stored sample for
   sample. The device opened is the one named in `settings.json`, whatever the system's
   current input is. With permission refused, `voice_begin` fails with
   `voice.permission_denied` and the lesson goes on.
2. **Opening and closing.**
   - An answer of one or two syllables ends within `end_silence_ms` and 100 ms of the end
     of speech. One of three or more with a pause of 600 ms in it is not ended by that
     pause.
   - The done key ends a recording at once.
   - A word begun before the microphone opens is found `cut_off` once the learner has
     stopped. The microphone is not left waiting on someone who has already answered.
   - The tail of a clip, still dying away 150 ms after the microphone opens, is not taken
     for speech, is dropped from the lead buffer so that an answer spoken 500 ms later
     reaches the scorer without it, and sets no take aside.
   - A syllable of 150 ms begun 20 ms after the microphone opens, over a clip's tail, is
     not dropped with the tail: the sound grows louder and does not fade, so the take is
     `cut_off` and is asked again at once. So is a syllable that began before the
     opening, holds its level for 120 ms after it and stops. So is one caught only as
     it ends, which holds for 56 ms and falls away over 44: its first two thirds are
     alike. A clip's tail that falls 9 dB steadily is dropped.
   - A steady noise that is there when the microphone opens is taken for the room. A word
     said 10 dB over it is `noisy`. With nothing said and the done key pressed, the take
     is `noisy` in a room louder than `room_max_db` and `silent` in a quieter one.
   - A replay asked for while the microphone is open closes it. Nothing of the clip is in
     any recording, and the microphone opens again, `open_guard_ms` after the clip ends,
     with that clip as the reference.
   - A learner who thinks for twenty seconds and then speaks is recorded whole, and the
     file begins `lead_keep_ms` before their first sound.
   - An answer still going at its longest is closed and found `cut_off`.
   - After `idle_close_ms` of nothing the microphone closes with `idle`. No file is kept
     and `retakes` does not move.
3. **Takes.**
   - A take ended with nothing said, a clipped one, a faint one, one under steady noise
     and one broken off by a lost focus come back as `silent`, `clipped`, `too_quiet`,
     `noisy` and `interrupted`, each with that reason in its `FAULT` tag.
   - Each is kept as `…t1.flac`, `retakes` is 1, and no try is used.
   - After `retake_max` the attempt is stored with the verdict `unusable`, no score and no
     parts. With the service stopped, a take the core found too quiet is stored the same
     way, with `speech.gate` named as its scorer, and `learner_unscored` does not return
     it.
   - After `unusable_run` such attempts the core sends `paused` and `voice_begin` fails
     with `voice.paused`, until `voice_resume`.
   - `voice_give_up` stores a "don't know" that is never scored, with `ENDED` set to
     `gave_up` on any sound it kept. `voice_abort` after two words keeps the take, with
     `ENDED` set to `left`, and records no attempt.
4. **Signals.** `first_action_ms` is taken from the first take in which speech was found,
   even when that take was set aside, and is counted from the prompt's time as
   `voice_end` was given it. `active_ms` is the speech of the take that was
   kept. A quiet stretch of 400 ms inside a phrase is one pause. A lost focus adds one to
   `interruptions`. `device` is null. An answer with a retake gives file 02 no fluency
   observation.
5. **Syllables.** A two-syllable clip lined up with another voice's clip of the same word
   gives that clip's spans to within 30 ms, also where one voice is low and the other
   high. Lined up with a different word it is `unsure`
   with the reason `alignment`. A careful clip with a pause of 300 ms, lined up with the
   same phrase said without one, still lines up. A recording of three syllables from
   which the middle one was cut does not: that syllable and the two beside it are
   `unsure`, as `alignment`. A recording said at half the clip's speed throughout still
   lines up, since the two are brought to one length first. In 你好吗 with only 吗 asked for, `ma` is
   measured against `hǎo`. In 妈妈的, `de` is measured against the first `mā`, and at
   0.64 of its length is `right`. A file that opens in the middle of a word is `unusable`, as
   `cut_off`, and one that holds a slammed door and no speech is `unusable`, as `silent`,
   though the core let both through; each is asked again. With no reference clip an answer of two syllables is
   `unsure` with `no_reference`, and a single syllable is still judged. Only `ma` is
   judged in `shì ma`.
6. **Pitch.** On a synthetic glide both trackers stay within half a semitone of the truth.
   Where one is made to jump an octave, those frames are dropped. A stretch of synthetic
   creak is marked, not dropped.
7. **The scale.**
   - Twelve syllables, four seconds voiced, with `calib_tone_min_ms` or more in each of
     three tones, give a `running` row. Eleven do not: each leaves a `provisional` row,
     and the scorer is told the scale is provisional. Nor do ten third tones with one
     first and one second, however long they run.
   - Thirty third tones, two first and two second give the same middle as two of each:
     the tones are weighed alike.
   - A practice recording adds nothing to the pool. Nor does a neutral syllable, nor an
     answer whose syllables could not be found.
   - A learner who says everything on one pitch gets that pitch as their middle, and their
     first tone is `wrong`, as `too_low`. The scale has not stretched to fit them.
   - The middle moving by a semitone writes a new row. Speech older than
     `calib_window_ms` of voiced speech counts half. No row is ever changed. A voice
     check writes a `voice_check` row and its recording.
   - After a restart the pool is the newest row's `hist`, or empty where the newest row
     is a voice check. A run that ends with one spoken answer heard since the last row
     writes a `carried` row. No `provisional` row is written
     once a row is in force. From then on, `calib_carry_ms` of voiced speech adds a
     `carried` row with the same middle and ends, and after a restart the pool is what
     that row holds. A voice that sits a little higher in each session, by less than
     `calib_shift` each time, is followed once the pooled middle has moved by
     `calib_shift`, although the app was restarted between the sessions.
   - After a voice check that check's row is in force and the pool is empty. Answers
     whose pooled middle lies under `calib_shift` from the check's write no row.
   - An answer recorded through another device empties the pool and leaves the row in
     force. Twelve syllables later, in three tones, a `running` row names the new device.
   - Values are counted in semitones: on a scale from 93 Hz to 185 Hz, 131 Hz is 2.5.
     With the scale provisional, the recording's own median is 2.5.
8. **Tones**, on synthetic contours on a known scale.
   - Each of the four tones in its textbook shape is `right`, and is never `right` when
     asked as one of the others.
   - A low level tone is right for a third tone, at the end and before another syllable.
     So is a low one that creaks. So is a full dip before another syllable.
   - A level tone in the middle of the scale, asked as a first tone, is `wrong`, as
     `too_low`, with no tone heard.
   - A rise of 0.8 asked as a second tone is `unsure`; a rise of 0.4 is `wrong`, as
     `not_rising`. A full rise that ends at 2.5 is `too_low`.
   - A full third tone, which dips to 1.1 and rises to 3.6, is `right` as a third tone and
     is never `right` when asked as a second: its fault there is `rises_late`.
   - A first tone that drifts by 1.5 is `not_level`. A fall of 0.8 from the top, asked as
     a fourth tone at the end, is `not_falling`, and so is a fall whose peak comes in the
     second half.
   - A third tone that touches 1.5 and leaves at once is `not_low`.
   - A fall from 3.6 to 0.8 that stays at the bottom is `right` as a fourth tone and is
     never `right` when asked as a third, at the end or before another syllable. It
     reaches the bottom and stays there, and is refused for being high in its first half.
   - No curve is `right` for two tones. Taken as judged stretches: 3.0, 3.5, 4.0 is
     `right` as a second tone and `unsure` as a first. Before another syllable, 4.2, 3.7,
     3.2 is `right` as a fourth and `unsure` as a first, and 4.7, 4.6, 2.2, 2.3, 3.4 is
     `right` as a fourth, with a margin of 0.3, and `unsure` as a second, with a margin
     of −0.3.
   - A syllable that spends exactly `t3_low_share` of its judged stretch at or below 2.0
     is `right` as a third tone, where its other conditions hold, and `unsure` as a
     second. So the two files agree at that edge: file 05 fails such a clip as a second
     tone.
   - A stretch that is half creak and then level at 3.6 is not `right` as a first tone:
     its fault is `too_low`.
   - A fourth tone said alone that stands at 4.2 at its start, at 2.4 a quarter of the
     way through and at 1.8 at its end is `right`: it is judged from `judge_from_first`.
     A syllable that follows another, with no pause between, is judged from `judge_from`.
   - With the scale provisional, a level tone asked as a first is `unsure`, and a clear
     rise asked as a second is `right`. That same fourth tone, said alone, is `right`,
     wherever the recording's own median falls. A third tone that creaks is `right`, and
     a plain low level one is `unsure`. A dip asked as a second tone is not `right`. No
     curve is `right` for two tones.
   - With the scale provisional, no third tone is `wrong`: 2.4, 1.9, 1.5, 1.8, 2.6 asked
     as a third tone is `unsure`, and so are 1.9, 1.5, 1.4, 2.0, 3.0 and 2.9, 1.9, 0.9
     then creak. A third tone that creaks for half its length and of which
     only a last rise was tracked is `right`, and asked as a second it is not. 4.4, 3.6,
     2.9 and then creak, asked as a fourth, is `unsure`.
   - On a set scale, 4.4, 3.6, 2.9 and then creak to the end, said alone, is `right` as a
     fourth tone: its end is taken as 2.0. A level 4.0 that ends in creak for a fifth of
     its length is `right` as a first tone and not as a fourth. Five tracked instants, three of them at or
     below 2.0, with five more thrown out, have a low share of 0.6.
   - In 妈妈的 with the first syllable not found, the last is `unsure`, as `alignment`.
   - A proof made on a build, and then a build that corrects one clip's spans and changes
     no sound: the proof no longer holds.
   - A neutral syllable 0.6 as long as the full syllable it is measured against is
     `right`; one 1.0 as long is `unsure`; one 1.2 as long is `wrong`, as `too_long`.
9. **Answers.**
   - One wrong syllable makes the answer `wrong` with the lowest score, and each judged
     syllable gives a part.
   - One unsure syllable among right ones makes the answer `unsure`, with no score and no
     parts at all.
   - A wrong tone that is itself a built sound names it in `heard`.
   - An answer that fits an entry of `spoken_alt` better than `spoken_reading` is judged
     by that entry, and `saying` names it. A syllable with no sound node gives no part.
   - Parts come in the order of their syllables. Where one syllable is said twice among
     those asked for, there are two parts with one node and two values of `ord`.
   - In a phrase that holds a word twice, asking for its second place judges those
     syllables and no others.
10. **Repeatable.** The same recording, expected answer, scale and versions give
    byte-identical detail. The time taken is beside the detail, not in it. Scoring an old
    recording under a new version appends a rescore and changes nothing else. An attempt
    scored again after its reference clip has gone from the content is lined up with
    another clip of the same owner, and its result has `reference_substituted` set.
11. **The service.**
    - `speech_prepare` starts it, and its first line lists its scorers and versions. It
      is not started while `speech.use` is off. A service that writes no line within
      `start_timeout_ms` is a failed start.
    - Killed during a request, the answer is stored unscored within `score_timeout_ms`,
      the service is started again behind the lesson, and a rescore for that answer
      appears.
    - Killed twice in one session, it stays down, and `speech_prepare` does not start it.
      Answers are stored unscored and are scored at the next session, through
      `learner_unscored`, each on the calibration its attempt names. A `practice` step, a
      "don't know" with a recording, and an answer the scorer could not tell are not
      scored again.
    - A reply that arrives after its answer was stored unscored, because the run was left
      or the time ran out, writes nothing. Catching up scores only the open profile's
      attempts, and a reply that arrives after the profile was closed writes nothing.
    - With the network off, and the project's environment made beforehand, the default
      command starts the service.
    - With its input closed it is gone within `shutdown_ms`.
    - `speech_status` says whether it answers and what it holds in memory, which is under
      `service_mem_max`. `speech_calibration` returns the row in force, or that the scale
      is provisional.
12. **Speed.** With the models loaded, a one-second recording is scored in under 300 ms on
    this machine, and a one-word answer is judged within `feedback_ms` of the end of
    speech. Every reply carries its time. A scorer that could not tell took no longer than
    one that could.
13. **What is shown.** `voice_feedback` sends no spelling. Each curve has `curve_points`
    values and flags its bridged stretches. `voice_play` returns the speech alone, at a
    gain that brings it within 2 dB of the reference clip.
14. **Proving and installing the tone scorer.**
    - The report gives, for each of the two proofs and by tone, the recordings tested,
      those left out, and the shares that came out right, wrong and unsure, with the
      wrong-tone controls. Held-out recordings are included without sifting by file
      05's pitch check. Several wrong-tone controls from one recording count once
      toward `proof_min_cases`.
    - With a valid `isolated` proof and a `connected` proof of fewer than
      `proof_min_cases` pairs, `speech_can_score` admits a single syllable said alone
      and refuses a word of two syllables, a frame and a word inside a phrase.
      `speech_score` refuses the same three as `speech.unproven`. Catching up skips an
      old frame answer and scores a later single syllable. With a `connected` proof made
      of word pairs alone, the frame is admitted and its saved capture is scored. With
      `connected` holding and `isolated` not, the word is admitted and the single
      syllable refused.
    - A picture-only build preserves coverage. Correcting spans without changing the
      FLAC invalidates it. A change to the lists of close sounds invalidates the
      optional sound proof while leaving the tone proof valid.
    - Interrupt `speech install` during model copy and between the two renames.
      The app starts with a complete old generation, or with speech unavailable on
      a first install. After successful publication the verified bytes, manifest
      and proof match. Changing one installed file while leaving the manifest
      unchanged fails validation. An app and either installer cannot hold
      `run.lock` at the same time.
    - `speech prove --recordings` reports rates for supplied recordings with
      stated answers.
15. **The sound scorer.** While it is off no result has a field about consonants or
    vowels. `speech_set_sounds` refuses `on` while the proof does not say it is ready.
    With it on, a pair that failed its test produces no verdict, a sound beaten by less
    than `sound_sure_margin` is `unsure`, and a wrong sound makes its syllable wrong with
    a score of 0. `zha` heard as `jia` has `sound_part` `both`.
16. **For the pipeline.** `clip_tone` on a clip gives the verdict file 05's pitch check
    records for it. `clip_choose` names one of the candidates it was given, or none, with
    a margin when its tool is `direct`.

## 9. Carried forward

- **File 00**: a section on speech as evidence, beside the one on handwriting; a score is
  null when the scorer could not tell; the `retakes` signal; what a recording's file
  holds, its tags, and the names of takes set aside and of voice checks; the fields of a
  calibration; the prompt names the clip a spoken answer is compared with even when none
  was played; media addresses take one form, with the learner's own recording at
  `media://localhost/capture/{attempt_id}`; the `speech/` folder, on the development side
  and in the installation; the pipeline starts the speech service too. Attempt parts
  carry `ord`, and a spoken answer's parts come in the order of its syllables. A
  calibration row may be one that only repeats the scale and carries the pool.
- **File 01**: the lists of close sounds gain the three pairs made in different places of
  the mouth and the vowel pair `u` and `ü`. The speech service's models are sources in the
  lock file.
- **File 02**: `learner_calibration`, which also returns a row by its ID, and
  `learner_record_calibration`; `learner_attempt` and `learner_unscored`; the tool
  `learner speech`; a can't-tell answer is unscored and has no parts, and a cold check
  answered that way settles nothing; a retake is no mark and sets the timing aside; the
  preferences `speech.use` and `speech.sounds`; a phrase is never the subject of a spoken
  question; a one-syllable word in the neutral tone is read aloud only inside a phrase.
  An attempt the core's gate settled names `speech.gate` as its scorer, so it is not
  among the unscored. `learner rescore` counts the rescores whose result has
  `reference_substituted` set. An attempt may have two parts for one sound.
- **File 05**: five additions to the tone bands; the scale counts in semitones; the
  trackers are picked by test and the GPL one stays out of the app; a clip's forced
  choice is this file's `choose`, by one of three tools, two of which name a winner
  without a score; each voice's median is kept beside its range and reaches the build;
  the pipeline reaches the shared code through the speech service; a replay during a
  spoken answer closes the microphone first. Four more changes to the bands, after which
  no contour passes as two tones and an edge belongs to one band; a syllable with nothing
  before it is judged from `judge_from_first`; a clip's neutral syllable is held to
  `neutral_len_right`, against the nearest full syllable before it; part of the labelled
  recordings is held out of every fit, for the proof of 4.13.
- **File 07**, now written, settles each of these. It also declares what this file's
  first decision implies for evidence: a spoken answer is judged on tone alone, so its
  guess chance is one in four for each syllable asked for, and one in two for a neutral
  one. And it plays the model once after a right answer, so that the learner can check
  by ear the word that the scorer did not.
  - what the lesson engine does for a spoken answer: calls `speech_prepare` when it
    prepares a loop, opens the microphone when the prompt ends, closes it with
    `voice_hold` before a replay, builds `expected`, and writes the reference clip into
    the prompt;
  - how a frame is shown, so that the carrier is not taken for part of the word: 的 is one
    syllable, and the learner hears two;
  - a one-syllable word in the neutral tone is read aloud only inside a phrase, and is
    otherwise repeated by ear in a frame;
  - the mark that the microphone is open, drawn from `level`, and the mark that scoring is
    taking long;
  - the done and "don't know" keys for speech, which should be the pad's;
  - how a retake, a can't-tell answer and a paused session are shown, with no words where
    a symbol will do;
  - the curve and its bridged stretches; the key that plays the learner and then the
    model, and pointing it out after a wrong or can't-tell answer;
  - the settings for `speech.use`, `speech.sounds` and the microphone, and the voice check
    screen;
  - how a third tone's shape is drawn, now that low is enough;
  - the fixed pass mark of 0.5 for every spoken exercise.
- **File 07**, after the second outside check, has these to carry:
  - an answer still being scored when a run is left is stored unscored, and the late
    reply is discarded here;
  - check proof for the prepared utterance before presenting a scored question.
    `speech_score` checks again before dispatch. A submitted answer affected by a
    capability loss stays unscored;
  - a practice recording is never sent to be scored, and does not feed the scale;
  - `speech_score` takes the attempt's ID, and `voice_end` and `voice_give_up` take the
    time the prompt reached the screen;
  - where a word stands twice in a phrase, the lesson engine names the place asked for;
  - a brisk syllable said as the clip ends comes back `cut_off` and is asked again.
- **The overview's build order**: the parts of this module that judge clips are built at
  its step 1.
- **Hands-on test 2** also picks the pair of trackers, on the reference clips, and fits
  `scale_below` and `scale_above`. It keeps the hold-out out of every fit. `speech prove`
  itself runs later, at the overview's step 6, when the rest of the scorer exists:
  until a proof holds, no spoken answer is judged.
- **Hands-on test 3** is the learner's own voice: the microphone at their seat, the four
  deliberate gestures, the timing on this machine, and the share of can't tell. It also
  records how a clip's tail fades in their room, and sets the middle from their answers,
  with the tones weighed alike, beside the one from a voice check.
- **Learner recordings with experts' marks** would have to be asked for by the learner.
  Nothing depends on them.

## 10. Change log

- First draft, after three research passes and two rounds of questions.
- Corrected after an independent read of the draft against the other files:
  - The forced choice is one function with a named tool, the same list in this file and
    in file 05. A learner's sound needs a tool that gives scores.
  - The time scoring took is no longer in the detail, which has to come out the same each
    time.
  - A can't-tell answer has no parts. As first written its right syllables still gave
    evidence.
  - A take's fault and the reason it ended are written into the file, so that `unusable`
    can be read back from the recording alone.
  - There is no limit on thinking before speech. The limit on length runs from the start
    of speech, a phrase gets a longer quiet, and a microphone left idle closes without
    counting anything.
  - An answer never waits past its timeout. The service is restarted behind the lesson.
  - Each fault is tied to the condition that gives it, and one that nothing produced is
    gone. The measures match what the bands test.
  - What a wrong sound does to a syllable is stated. The proof of a scorer has a tool
    that writes it, a file that holds it, and a command that guards the switch.
  - Commands added for preparing the service, lifting a pause, and reading stored
    attempts. The reference clip is written into the prompt. Memory is addressed. The
    parts that judge clips are built with the pipeline.
- Corrected again after that reader's confirming pass and an outside audit
  ([05-06-consistency-check.md](archived-checks/05-06-consistency-check.md)):
  - **A replay closes the microphone.** As written, a clip replayed through the speakers
    while the microphone was open would have been recorded and scored as the learner.
    The microphone also waits a moment after any clip.
  - **A full third tone no longer passes as a second.** A second tone may not stay low,
    and a third must: the two conditions exclude each other. A third tone before another
    syllable may not start high, so a fourth does not pass as one.
  - The scale counts in semitones. A provisional scale has a width and a middle of its
    own, so shape can be measured before the learner's middle is known.
  - A phrase is never the subject of a spoken question. A neutral syllable is measured
    against whatever syllable comes before it. A one-syllable word in the neutral tone is
    not read aloud alone.
  - Lining up leaves silence out, so a learner who does not pause where a careful clip
    does still lines up.
  - Catching up scores only spoken answers no scorer has seen, never a "don't know", each
    on the calibration its attempt names. The core, not the service, reads the proof.
  - A pause has its own error code. A voice check takes over the pool. The creak test's
    thresholds are named. Memory has a limit. The models have a tool that installs them
    and a folder on the development side. Media addresses take one form.
- After the audit's follow-up points (its section 3.2):
  - **A learner who starts before the microphone opens is no longer left waiting.** Their
    voice was taken for the room's quiet, so nothing ever seemed to start, and the
    microphone stayed open on someone who had already answered. Sound that is there when
    the microphone opens is now sorted when it stops: a moment of it is the clip dying
    away, more is the learner, and sound that never stops is the room. A first attempt at
    this carried the room's quiet over from the last opening, which took a kettle, or the
    clip's own tail, for a voice. An ignored opening tail is dropped from the lead buffer,
    and the scorer checks the unwidened bounds from its model, so a clip's tail is not
    later taken for a cut-off word; a take the model finds cut off or empty is asked again
    like any other.
  - **A fourth tone no longer passes as a third.** A third tone said alone may not be high
    in its first half. The exception for a fuller dip had let a steep fall through.
  - A proof is tied to the clips it was made on, not to the whole content version, so a
    new picture does not undo it. The hash that says which clips those are is in the
    content, where the installed app can read it, and covers the clips a build contains,
    so retiring a voice does undo it.
  - A one-syllable word in the neutral tone is read aloud only inside a phrase. Written
    after a carrier it would often not be Mandarin.
  - Spoken `practice` on a whole phrase is recorded under its pattern, and `practice`
    recordings are left out when catching up unscored answers.
- After file 07: section 9 records what that file settled for this one, and the guess
  chance it declares for a spoken answer. Nothing else here changes.
- After the second outside check of files 01 to 07, and a last read of file 07's rework:
  - **No curve is `right` for two tones.** The check found three that were: 3.0, 3.5,
    4.0 as a first tone and a second; 4.2, 3.7, 3.2, before another syllable, as a first
    and a fourth; and 4.7, 4.6, 2.2, 2.3, 3.4 as a second and a fourth. A first tone's
    range is now under 1.0, a second tone ends less than 1.0 below its highest point, a
    fourth tone's fall is measured from its peak to its end, and creak counts as low
    time. File 05 lists what keeps each pair apart. `near_best`, which let the tone
    expected pass when another fitted a little better, had nothing left to decide and
    is gone.
  - **An edge belongs to one band.** A verdict of `right` now needs every condition met,
    and a condition worded "under" or "less than" is missed at its edge. A syllable low
    for exactly `t3_low_share` of its stretch had been `right` as a second tone here
    while file 05 failed it.
  - **A syllable with nothing before it is judged from its start**, by
    `judge_from_first`. A brisk fourth tone said alone had lost its peak to a cut made
    for a neighbour that was not there.
  - **A provisional scale judges shape, and the shapes are stated.** No condition on
    height is applied to a scale centred on one recording.
  - **A neutral syllable is measured against the nearest full syllable before it**, not
    against another neutral one, and file 05 holds its clips to the same limit.
  - **Lining up is bounded**, by a limit on how far the path may stretch and a check of
    each syllable's own stretch, and the two voices are compared about their own
    averages.
  - **The scale.** The middle is taken with the tones weighed alike, so a run of third
    tones does not pull it down. The pool is carried between runs by `carried` rows, and
    starts again on a change of microphone. A practice recording does not feed it.
  - **A brisk syllable said as the clip ends is no longer dropped as the clip's tail.**
    A tail fades. Anything else is the learner.
  - **The proof rests on a hold-out**: labelled human recordings kept out of every fit
    and not sifted by the pitch check. It also names the model files, and for the sound
    scorer the lists of close sounds. While none holds, nothing spoken is judged.
  - **In flight.** A request names its attempt, and a reply nobody is waiting for is
    discarded. Catching up stops when a profile closes.
  - A take the core's gate refused is settled by the core, as `speech.gate`. A rescore
    against a clip that stands in for a lost one says so, in `reference_substituted`.
    Parts come in syllable order, and the syllables asked for are named by place.
    `voice_end` is given the prompt's time. What the default command assumes is said: a
    checkout, `uv`, and an environment made beforehand.
- After an independent read of that round:
  - **On a provisional scale a third tone is never `wrong`.** A correct low dip had a
    second tone's shape, and a correct low fall a fourth's, and each was marked wrong.
    Without height they cannot be told apart, so they are `unsure`. A stretch in creak
    for `t3_low_share` or more is no second tone.
  - **A stretch that ends in creak after it has already fallen** ends at 2.0 or lower on
    a set scale, so a fourth tone that falls into creak is no longer marked wrong for
    falling too little. On a provisional scale such a fourth is `unsure`. A confirming
    read caught the first wording, which applied to any stretch ending in creak and let
    a level tone pass as a first and as a fourth.
  - **Instants the trackers threw out are no part of a share.** Counted in, they let one
    curve pass as a second tone and as a third.
  - **The hold-out is kept out of every setting.** The tests that move `warp_max`, the
    middle and the provisional shapes run on the fitting side, and a proof counts how
    often the hold-out has been used.
  - **A tail fades all the way**, third by third. The test on halves dropped a syllable
    that was caught only as it ended.
  - A neutral syllable whose measure was not found is `unsure`. A check's row leaves
    the pool empty after a restart. A run that ends writes its pool out, through
    `speech_rest`. A stand-in for a lost clip says the same syllables, and the lost
    clip's voice and pace come from the prompt. The proof says what a recording of
    several syllables is lined up with. `align_cost_max` has a starting value, and the
    cost it limits a scale. `speech prove` runs at the overview's step 6, not in
    hands-on test 2.
- After a further outside review: a proof covers each kind of answer only where it holds
  `proof_min_cases` cases of that kind; `clips_hash` takes in a clip's spans and the
  other fields the scorer reads; models are installed before the proof; and the lesson
  engine puts no spoken question while the tone scorer has no proof.
- Consolidation, decided by the owner on 5 December 2026: the five kinds of proof
  become two. `isolated` covers a single syllable said alone and `connected` covers every
  other spoken answer, measured on any utterances recorded in two voices. A frame needs
  no second voice of its own. Rows of section 6 that still had unproven or down speech
  "recorded and stored unscored" now agree with 4.11 and 4.13: such a question is not
  put as a scored one.
