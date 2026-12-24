# 06 Pronunciation scoring

Shared names come from [00-contracts.md](00-contracts.md). What is to be said, and how it is
said after tone changes, comes from [01-knowledge-graph.md](01-knowledge-graph.md). The clip
a learner imitates, its pitch curve and the tone bands come from
[05-reference-audio.md](05-reference-audio.md). What an answer means for memory is decided in
[02-learner-model.md](02-learner-model.md). This file defines how the learner's voice is
recorded, how a spoken answer is judged, and what comes back to be shown.

Decisions taken for this module:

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

A syllable that was not asked for (3.2) is not judged. Its entry has `asked` false and
its own `span`, `voiced_ms`, `tone`, `curve` and `sound`, as an asked syllable's entry
has them, and null in every other field: the `unsure` of 4.4 and 4.5 is a verdict, and
only an asked syllable has one. An asked syllable beside one that was not found is
`unsure` whether or not that one was asked for (4.4).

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
- **A phrase is the subject of a spoken question in one case only**, the sentence read
  aloud that follows this list. Anywhere else it is spoken either as practice, recorded
  under its pattern and never interpreted, or to ask about one word inside it. Then the
  question's node is that word, only that word's syllables are asked for, and the parts
  are those syllables' sounds, which is the case file 02 already has a rule for.

**A sentence read aloud** in a reading (file 09 section 4.20) asks for several words at
once. Its `expected` has the kind `sentence` and lists those words in `words` (3.2). Each
word is judged by the rule of 4.8, taken over its own syllables. The answer's verdict,
score and correctness are those of the first word, which is the attempt's node. Its parts
are the syllables' as above for the words that came out `right` or `wrong`, leaving out
the syllables of any word that could not be told, and after them one for each other word
that came out `right` or `wrong`, in the order of `words`: `node_id` is the word, `skill`
is `read_aloud`, with that word's score and correctness, and `whole` 1. Where the first
word cannot be told, the answer is a can't-tell answer like any other and has no parts.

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

`installed.json` is `{ "format": 1, "files": { … } }`: under each model file's path,
relative to `speech/models/`, the SHA-256 of its bytes in hexadecimal.

`proof.json`:

| Field | Shape | Meaning |
|---|---|---|
| `format` | 1 | |
| `scorer_version`, `params_version` | text and integer | What the proof ran under. |
| `models` | as `installed.json`'s `files` | The hash of each model file it loaded. |
| `clips_hash`, `holdout_hash` | text | The clips and the hold-out it ran on (4.13). |
| `holdout_uses` | integer | How many proofs have been run on this hold-out. |
| `proofs` | `{ isolated, connected }` | For each tone proof, `{ cases, left_out, native_right, swapped_right, by_tone, passed }`: the recordings tested and left out, the two shares of 4.13, the same two shares for each tone, and whether the limits were met. |
| `clips` | `{ native_right, swapped_right, passed }` | The same two shares on the build's own clips. |
| `sounds` | null, or `{ close_sounds_hash, win, passed, pairs }` | The sound scorer's test (4.9). `pairs` lists the pairs that passed, each as the two openings or the two rests it sets apart, as `phonology.toml` writes them: `["b", "p"]`. |

A proof's identity, which `speech_status` returns, is the SHA-256 of the file's bytes.

On the development side the folder is `data/speech/`, and the pipeline points the service
at it. The installed app holds its own copy beside `content/`. Like `content/`, it can be
deleted and made again.

**Installing speech.** `speech install` copies from the development side's `data/speech/`.
It takes the installed app's `run.lock`, the same lock `pipeline install` uses (file 00
section 8), and holds it until it has finished.

1. It prepares a sibling `speech.new/` with the model files, `installed.json`, which is a
   manifest computed from the bytes it copied, and the proof where a matching one was
   supplied.
2. It checks the model hashes against the source lock, and the proof's model hashes
   against the staged files. A proof that does not match stops the install before
   anything is published.
3. It flushes the staged files and their directory. With the lock still held it renames
   the previous `speech/` to `speech.old/` and the staged directory to `speech/`, makes
   that durable, and removes the old directory. A first install has no `speech/` and
   makes the second rename alone.

- **After an interruption.** If `speech/` exists it is the published directory, and a
  `speech.new/` or `speech.old/` beside it is read by nothing and is removed by the next
  `speech install`, as file 00 section 8 has it for content. If only `speech.old/` and a
  staging directory are left, the previous directory is put back. A first install cut
  short before publication leaves speech unavailable.
- **An install without a proof** brings the models only. Nothing spoken is assessed until
  a proof is installed.
- **Content and speech are installed separately, in either order.** A proof names the
  clips it was made on (4.13), so a proof installed ahead of its content, or left behind
  by newer content, does not hold until the two match. That is found when the app
  starts, not at install.
- Readers use the published directory under the same lock. Before enabling assessment,
  the core verifies the installed model bytes against `installed.json` and the proof. If
  a file is missing or differs, the core reports unavailable assessment.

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

**Shapes.** A field that does not apply is null.

- `voice_begin` returns `{ device, sample_rate }`.
- `prompt_at` is a time on the core's clock, in milliseconds. `voice_end` and
  `voice_give_up` return `{ path, signals, usable, reason }`. `path` is the recording's,
  as the attempt's `capture_path` has it, and null where nothing was said. `signals`
  holds the signals of 4.2 under their names. `usable` says whether the take can be
  judged, and `reason` is one of the reasons for `unusable` (2.3) where it cannot. After
  "don't know" both are null.
- `voice_check_begin()` starts the service as `speech_prepare` does (3.2), since settings
  can be opened before any lesson, and fails as `voice_begin` does. `voice_check_end()`
  returns the new calibration row (2.2). Where the check wrote none (4.6), it fails with
  `voice.unusable`, with the reason in `detail` (2.3), or with
  `voice.service_unavailable`.
- `voice_retake`, `voice_hold`, `voice_abort`, `voice_resume` and `voice_check_begin`
  return nothing.
- `voice_feedback` returns `{ verdict, reasons, syllables }`, each syllable as
  `{ asked, verdict, tone, heard_tone, faults, curve, model_curve, bridged, model_bridged
  }`. `asked` is as in 2.3, and a syllable not asked, such as a frame's carrier, has a
  null `verdict`, `heard_tone` and `faults`, so that file 07 boxes only those asked.
  The two curves are lists of `curve_points` values, and the two `bridged` lists say,
  point for point, whether the value was carried across a stretch with no pitch (4.5).
- `voice_play` returns `{ url, gain_db }`.

**Live events on the channel.** Each is `{ kind, … }`: `level`, ten times a second, with
`level` from 0 to 1; `speech_started` and `speech_ended`, with `at`, a time on the
core's clock; `stopped`, with `reason` (`quiet`, `key`, `max_length`, `idle`, `focus`,
`error`); and `paused`, when speaking is paused for the session.

### 3.2 Scoring commands

| Command | Does |
|---|---|
| `speech_prepare()` | Starts the speech service if it is not running. The lesson engine calls it when it prepares a loop or a review batch that may ask for speech. It does nothing while the service is marked down for the session (4.11). |
| `speech_can_score(expected)` | The core's test of whether this utterance could be scored now. Returns which of the two tone proofs it needs, `isolated` or `connected` (4.13), and whether that proof holds, or the reason scoring is unavailable. An idle service that can be prepared passes. A service that is down for the session does not. Nor does a missing microphone, or one the learner has refused permission for. Permission not yet asked for passes: the first `voice_begin` asks (4.1). The test changes no state. |
| `speech_score(attempt_id, capture_path, expected, calibration)` | Returns the scorer's result for a saved recording. A take refused by the capture gate is settled by the core as `speech.gate`. Before dispatch it applies the same test as `speech_can_score`, the microphone apart: a saved recording needs none. An answer whose proof does not hold is refused as `speech.unproven`, with the proof's name. If the service is unavailable, use the service failure path (4.11). The request ID ties the reply to its pending attempt. |
| `speech_status()` | Service state and scorer versions, the installed proof identity, the count and pass status of each of the two tone proofs, and readiness of the optional sound scorer. |
| `speech_calibration()` | The calibration in force, or that the scale is still provisional. |
| `speech_rest()` | The lesson engine calls it when a run ends, by its last step or by leaving. If anything has been heard since the last calibration row, the pool is written out as a `carried` row (4.6), so that a short sitting leaves behind what it heard. |
| `speech_set_sounds(on)` | Turns the judging of consonants and vowels on or off, by setting `speech.sounds`. Refuses `on` while the sound scorer is not ready. |

**`expected`** says what was to be said:

| Field | Shape | Meaning |
|---|---|---|
| `node`, `skill` | a node ID and a skill | The attempt's. |
| `kind` | `isolated`, `word`, `frame`, `phrase_word` or `sentence` | The kind of utterance. |
| `syllables` | list of text, as `ni2` | The syllables of the utterance as said, in order. |
| `sounds` | list of sound IDs | The sound node of each syllable, null where none is built. |
| `alts` | list of lists of syllables | The other accepted sayings. |
| `asked` | list of integers | The syllables asked for, by their place in `syllables`, counted from 0. |
| `words` | list of `{ word, from, to }`, or absent | For a `sentence` only: the words asked, in the order of their items in the phrase. `word` is the word's node ID, and `from` and `to` are the places in `syllables` of its first and last syllable. `asked` then holds every syllable of every one of them. |
| `reference` | `{ asset, voice, pace }` | The clip the answer is compared with, as the prompt's `reference` has it (file 07 section 2.1). |
| `phrase` | phrase ID, or null | For `phrase_word` and `sentence`, the phrase that owns the reference clip. |
| `carrier` | sound ID, or null | For a frame, the carrier's sound. |

- The syllables asked for are never named by a word or a sound: a word that stands twice
  in a phrase is then asked for at one place. The lesson engine takes the syllable range
  of the item at the target `ord` from file 01's `phrase(id)`, starting at `syllable_start`.
- The lesson engine builds `expected` from file 01's `sounds` and `phrase` and from the
  attempt's prompt, and saves it there.
- The syllables are a spelling. They pass from the Rust core to the service and never to
  the web view.

What the commands return:

- `speech_can_score` returns `{ proof, ok, reason }`: `proof` is `isolated` or
  `connected`, and `reason` is null where `ok` is true. Otherwise it is `unproven`,
  `off`, `paused`, `down`, `no_microphone`, `permission_denied`, or `unavailable` where
  the installed files do not verify (2.4).
- `speech_score` returns `{ score, correct, detail, parts }` (2.3). `capture_path` is as
  the attempt has it, relative to the captures folder, and `calibration` is the ID of the
  calibration row to score on, or null while none is in force (2.2).
- `speech_status` returns `{ state, scorers, proof, proofs, holdout_uses, sounds_ready,
  memory_mb }`. `state` is `idle`, `starting`, `ready` or `down`. `scorers` lists
  `{ name, version }`. `proof` is the installed proof's identity, or null. `proofs` is
  as in `proof.json`, with `holds` added to each: whether it holds for what is
  installed.
- `speech_calibration` returns the calibration row in force, or null while the scale is
  still provisional (2.2).

The core turns `expected` into a message for the service (3.3) and adds to the reply what
the service cannot know: the node IDs, the calibration's ID, and the reference's asset ID
and content version.

Inside the `speech/` package the same work is four pure functions: `track(audio, range)`,
`align(audio, reference)`, `judge(curve, tone, place, scale, params)` and `choose(audio,
span, candidates, tool)`. None reads a clock or a setting other than what is passed in.
`place` is `final` for a syllable said alone or last, `before_pause` for one followed by
at least `quiet_ms` of quiet and then another syllable, and `before` for one followed by
another syllable with a shorter gap. `before_pause` uses the final band. For a third tone
there it also accepts the band for `before`, as file 05 section 4.5 allows. The distinct
value lets `judge` grant this allowance without granting it to the last syllable.
Rescoring an old attempt is a call with newer parameters.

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
  "sounds": false, "near_misses": {}, "params_version": 3 }
```

The reply below shows the verdict fields. A full `score` reply also carries the whole-answer
and per-syllable measurements in section 2.3, apart from the fields added by the core.

```json
{ "id": "r41", "ok": true, "scorer": "speech.say", "scorer_version": "0.3",
  "verdict": "wrong", "score": 0.15,
  "syllables": [ { "tone": 2, "verdict": "wrong", "score": 0.15,
                   "faults": ["not_rising", "too_low"] },
                 { "tone": 3, "verdict": "right", "score": 0.75, "faults": [] } ],
  "ms": 140 }
```

- The first line the service writes is `{ "ready": true, "scorers": […], "memory_mb": … }`,
  with each scorer as `{ name, version }`, as file 00 asks, and the memory it holds.
- Operations: `score`; `voice_check`; `ping`, which `speech_status` uses; and two for the
  pipeline, `clip_tone` and `clip_choose` (4.11). Every request has `id` and `op`, and
  every reply repeats `id` and has `ok`.
  - `ping` takes nothing more, and returns `memory_mb`.
  - `voice_check` takes `audio`, and returns what the recording gives of a calibration
    row (2.2): `middle_hz`, `low_hz`, `high_hz`, `voiced_ms` and `hist`.
  - `clip_tone` takes `audio`, `syllables`, `spans` and the voice's `scale`, and returns
    `verdict` and `syllables`, as file 05 keeps them in a clip's `tone_check`.
  - `clip_choose` takes `audio`, `span`, `candidates`, a list of syllables, and `tool`.
    It returns `choice`, the candidate's place in the list or null, and `margin`, which
    is null unless the tool is `direct`.
- A request the service cannot answer gets a reply with `ok` false and `error`, in the
  shape file 00 section 9 gives an error, and the service goes on to the next line. It
  has three codes of its own. `speech.bad_request` is for a line that is not a JSON
  object with a text `id` and a text `op`: the reply's `id` is the request's where it
  can be read, and null otherwise. `speech.unknown_op` is for an operation the service
  does not have, with its name as `detail.op`. `speech.internal` is for an operation
  that raised an error or tried to end the process, with the error's words as the
  message.
- `alts` is a list of sayings, each a list of syllables. `spans` holds one
  `[start, end]` for each syllable, in milliseconds from the start of the clip.
- `attempt` names the attempt the recording belongs to, and the reply repeats `id`. The
  core writes a result only for an attempt that is still waiting for one (4.11).
- `asked` names zero-based positions in the utterance. The reply has one syllable entry
  per utterance position, in order, with `asked` true at the requested positions. The
  core resolves each entry's sound from the saying identified by `saying`, using the
  saved `sounds` entry where the syllable agrees with the primary reading and looking
  up the alternate syllable's sound ID where it differs. Section 2.3 determines which
  entries produce attempt parts. Their `ord` counts only the parts actually emitted.
- `scale` is null while the calibration is provisional. The service then builds the scale
  from the recording itself (4.6).
- `near_misses` is an object with one key for each distinct asked syllable of `syllables`
  and `alts`, written as it is there. Under it stands the list of near-misses that may be
  judged against that syllable (4.9), each as `{ syllable, part }`. `part` says where the
  near-miss differs: `opening` or `rest`, as the `kind` of the close sound has it, and
  `both` for the kind `place`. The core builds each list from file 01's `close_sounds`,
  keeping the built sounds of the same tone whose two openings or two rests are among the
  `pairs` of `proof.json` (2.4), so the service needs neither `content.db` nor
  `phonology.toml`. It is empty while `sounds` is false.
- `ms` is the time the request took. It is not part of the detail.
- A failed request is answered with `ok` false and `error`, which is `{ code, message,
  detail }` as file 00 has it.

### 3.4 What this module calls

- The `graph` crate (file 01): `clips_hash`, `content_version`, `sounds`, `phrase`,
  `close_sounds`, `assets`, `voices`, `frames`, `node`.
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
    level before it lets go, so two of its three parts are alike, even where only its end
    was caught: one that holds for 56 ms and falls away over the next 44 is a third of a
    decibel quieter in its second part than in its first. A voice that starts over a dying
    sound makes it louder. Neither fades all the way. A test on halves alone does not
    separate them: that same late-caught syllable is 4 dB quieter in its second half. One
    limit remains. A syllable of which less than a third was still being held when the
    microphone opened falls all the way through what was caught, and is dropped as a tail.
    Nearly all of it was said before the microphone could hear, and the question waits for
    it to be said again. It counts as speech from the opening on. The recording runs to
    its usual end, in case they are still speaking, and the take is `cut_off`. Without
    this the microphone would sit open on a learner who had already answered, their voice
    having been taken for the room.
  - **Length alone cannot tell the two apart.** A brisk syllable lasts 80 to 190 ms,
    which is under `tail_max_ms`, and the scorer takes speech as short as
    `vad_min_speech_ms`. Judged by length only, such an answer, begun as the clip ended,
    would be dropped as if it were the clip, and the microphone would wait on a learner
    who had already spoken. As it is, the answer is found `cut_off` and asked again at
    once, with the reason shown.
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
| `pauses` | Quiet stretches inside the speech of `quiet_ms` or more. Count and total length. |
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
  was rebuilt, another clip of the same owner that says the same syllables stands in. For
  a frame that is one on the same carrier, and for `phrase_word` or `sentence` one of the
  same `phrase`, each of which `expected` names. Among those, it is one of the same voice
  and pace where the build has it, otherwise one of the same pace, otherwise the first.
  The lost clip's voice and pace are read from the attempt's prompt, which writes them
  beside `reference` for this (file 07): the clip itself can no longer be asked. The
  result says so. `reference` names the clip that was used, and `reference_substituted` is
  true. The boundaries, and with them the verdict, may differ from what the first clip
  would have given, which is why the result is marked. File 02's tool `learner rescore`
  reports how many of its rescores were made this way.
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
  Where the two differ by more than `tracker_agree`, that instant is thrown out, and it is
  no part of the stretch that is judged (4.7). A syllable left with less than `voiced_min`
  of its voiced length is `unsure`, with the reason `trackers`. One with less than
  `voiced_min_ms` in all is `unsure`, with the reason `too_short`.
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
  first after a quiet stretch of `quiet_ms` or more has no tone before it to pull its
  start. It is judged from `judge_from_first`, which starts at nothing: its whole voiced
  stretch. A fourth tone said briskly has its peak at its very start. Take one that
  stands at 4.2 as it begins, at 2.4 a quarter of the way through, and then at 2.0, 1.9
  and 1.8. Judged from 0.3 of the way, its highest value is under 2.4, so it has no peak
  of 3.5 and no fall of 2.0, and fails as the fourth tone it is. Judged whole, its peak
  is 4.2 and its fall 2.4.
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
  - A pool of ten third tones, one first and one second writes no `running` row. Its
    median would lie among the third tones, two semitones or more under the middle of the
    voice. One syllable is about 330 ms of voiced speech, so the first tone and the second
    each need a second syllable. With those, each of the three tones weighs a third, and
    the median falls among the second tones.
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
  otherwise leave nothing behind. Were the pool to go back, at every start, to what it
  was when the scale was last set, a voice that drifted a little in each session would
  never be followed: no one session moves the middle by `calib_shift`, and each start
  would throw away what the last had heard.
- **A change of microphone starts the pool again.** When a recording is made through a
  device other than the `device` of the row in force, the pool is emptied. That row
  stays in force meanwhile: the pitch of a voice does not depend on what records it.
  When the new pool is full enough for a first row, a `running` row is written from it,
  whatever the size of the shift. So a device that the trackers read differently is
  found out in a dozen syllables, and not only after the old speech has faded. If the
  app closes before that, the pool goes on from its last `carried` row and the ordinary
  test of `calib_shift` applies.
- **The voice check** in settings records `voice_check_ms` of the learner talking, in any
  language, and writes a `voice_check` row when the service has measured it. That row is
  in force from then on. Its speech has no tones to sort it by, so it stays in its row and
  the pool starts empty. Later answers fill the pool, and their middle takes over only
  when the pool is full enough for a first row and that middle lies `calib_shift` or more
  from the check's. It is never required. A check whose recording is `unusable` (2.3), or
  which the service does not answer (4.11), writes no row and keeps no recording, and the
  row in force and the pool stay as they were.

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
| Fourth | Its highest point comes in the first half, and from there to its end it falls by at least 2.0, or by at least 1.0 where its place is `before` (3.2). | One of the two is missed by `doubt_margin` or more. Where the stretch ends in creak, a fall that is too small does not count for this: the end is not known, and the syllable is `unsure`. | `unsure`, with the reason `doubt` |

- The second tone's third condition stands in for the two on height that it has lost.
  Without it a full third tone, which dips and then rises, has a second tone's shape.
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
is held to what the clips are held to. That section gives the reason for each condition
that keeps one tone from passing as another. Two consequences matter here. A third tone
and a fourth exclude each other: one may not be high early, and the other must be. And
**no curve passes as two tones**, because every edge belongs to one band (2 below). Three
curves that sit on an edge show it:

| The curve, as its judged stretch | The edge it sits on | How it is judged |
|---|---|---|
| 3.0, 3.5, 4.0 | Its range and its rise are both exactly 1.0, a first tone's limit and a second's | `right` as a second. Asked as a first it is `unsure`: the range is at the edge and not under it. |
| 4.2, 3.7, 3.2, before another syllable | Its range and its fall are both exactly 1.0, a first tone's limit and a fourth's | `right` as a fourth. Asked as a first, `unsure`. |
| 4.7, 4.6, 2.2, 2.3, 3.4, before another syllable | It rises 1.2 from its lowest point and ends at 3.4, as a second does, and it peaks early and falls, as a fourth does | `right` as a fourth, with a margin of 0.3. Asked as a second it ends 1.3 below its highest point: a margin of −0.3, which is `unsure`. |

Six things about a learner are not in file 05's table.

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
  is missed. So no rule is needed for a curve that fits another tone a little better
  than the one expected. This matters beyond the verdict: file 07 declares a spoken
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
high: level, falling a little, or dipping. Before another syllable, with a pause between
the two or with none, it passes as the low tone file 05 calls for, or as a fuller dip,
which is how a careful speaker may say it. A rise at the end is neither needed nor a
fault.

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
- For a sentence read aloud, the table and the score are taken word by word (2.3).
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
- They include pairs of consonants that never stand before the same rest of syllable,
  which are the commonest errors of all. Raters heard beginners' `zh` as `j` 37 percent
  of the time, `ch` as `q` 35, and `sh` as `x` 22. File 01's lists carry these three
  pairs, compared across a table of matching rests in `phonology.toml`: `zha` against
  `jia`, `zhu` against `ju`. The vowel pair `u` and `ü`, as in `lu` and `lü`, is among
  the endings.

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
- **While assessment is unavailable**, what the lesson does is file 07's to say (its
  section 4.15). This file's part is that a recording already submitted is kept and
  stored unscored.
- **Every request to score names its attempt.** A `score` request carries the attempt's
  ID, and the core writes a result only for an attempt that is still waiting for one. The
  wait ends at `score_timeout_ms`. It also ends when the lesson engine leaves the run: it
  then stores the answer unscored at once (file 07). A reply that comes after the wait has
  ended is discarded. So a late reply can never be written onto an attempt already stored,
  or into the profile that was opened next.
- **Catching up.** When the service is up, the core reads `learner_unscored` and checks
  each attempt's saved `expected` with the current proof. Score eligible answers on the
  calibration they name and append results with `learner_record_rescore`. Skip an answer
  whose proof does not hold, and go on through the later ones. Recheck skipped answers
  when proof coverage changes or the profile opens. Backfill uses saved audio and needs no
  microphone. Practice steps, a "don't know", an answer a scorer saw and could not tell,
  and a take the core's gate refused are not among them: nothing is scored twice this way.
  Catching up works on the profile that is open, and stops when that profile is closed.
  What it had asked and not yet been answered is forgotten, the replies are discarded, and
  those attempts are still unscored the next time.
- **Ending.** The core closes the service's input, waits `shutdown_ms`, then stops it. The
  service also ends itself when its input closes or its parent is gone, because `uv run`
  stands between the two processes and a force-quit of the app would otherwise leave
  Python running.

**The pipeline starts the same program.** File 05's checks need this package's trackers
and bands, and the package cannot share the pipeline's Python version. So `clips check`
starts the service too, pointed at `data/speech/`, and asks it for `clip_tone` (the pitch
check of file 05 section 4.5 on one clip, on that voice's own scale) and `clip_choose`
(the forced choice, by the tool named in `forced_choice_by`). A clip and a learner are
then judged by one piece of code.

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
  - The parameters are told by `params_version`. It covers the values a verdict depends
    on: the thresholds of 4.15 for the trackers, the judged stretch, the scale, the bands
    and the neutral tone, and the values shared with file 05. Settings that only time
    the microphone, the service or the drawing are outside it, so changing one of those
    does not void a proof.
  - The model hashes must match the verified bytes in the published directory (2.4).
  - For the sound scorer the lists of close sounds must be the same as well. They come
    from `phonology.toml` by way of the content, so the core takes a hash of what
    `close_sounds` returns for every built sound, as `speech prove` did. A pair that is
    new since the proof is in no list of pairs that passed, and is never judged.
  - A proof that no longer holds is ignored, and its scorer counts as unproven.
- **Two proofs, by what is said.** A single syllable said alone needs the proof
  `isolated`. Every other spoken answer needs the proof `connected`: a word of several
  syllables, a frame, a word read inside a phrase, a sentence read aloud. All of these
  take a step that a lone syllable does not: the learner's syllables are first found by
  lining the recording up with a clip (4.4), and only then judged. The number of syllables
  in the utterance decides, not the number judged, so a frame of which one syllable is
  asked for needs `connected`. Where the accepted sayings of an answer differ in length,
  the longest decides. The same rule is applied to a saved attempt, from its saved
  `expected`.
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
- **The test is made on each question.** `speech_can_score` refuses a question whose proof
  does not hold, and file 07 asks before it presents one. `speech_score` and catching up
  apply the same test before dispatch, the microphone apart. A proof whose installed
  inputs do not match counts as no proof.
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
| `quiet_ms` | 300 ms | 4.2 | Own guess |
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

- **The scale.** Over their first loops the learner's spoken answers add to the pool, each
  syllable under the tone it was meant to have. What they repeat as practice in an
  introduction does not. The first loop is all third tones, so no row that sets the scale
  can be written in it: each spoken answer adds a `provisional` row, which only carries
  the pool. Later loops bring a second tone and a first. Once the pool holds four seconds
  of voiced speech from twelve syllables, with two syllables or more in each of three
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
  above the room: enough to be found, and not enough to be judged. The take is `noisy`, is
  set aside as `…t1.flac`, and the question is recorded again. No try is used, and
  `retakes` is 1.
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
| Two pitch trackers that must agree, picked in hands-on test 2, on the reference clips, from SwiftF0, pYIN and DIO. Praat, through `parselmouth`, is kept as a referee in the pipeline, in an environment of its own, and is no part of the `speech/` package. | One tracker's octave errors would pass as tones. Nothing under the GPL sits in the program itself, which keeps the option of sharing it. | Research pass: one benchmark, by SwiftF0's own author, ranks it first and `librosa`'s pYIN last, at 180 and 10 times real time. `parselmouth` wraps a Praat from before the method its manual now recommends. | As in file 05: a third tracker as tie-break |
| Syllables found by lining the recording up with the reference clip | It needs no acoustic model and no Mandarin speaker, and the clip's spans are already known | A long-established method. Not tried here on a learner against a generated voice. | Lining up by the sound scorer's model. Until then, single syllables only: a frame is lined up too. |
| The tool for the forced choice picked by test from those of 4.9 | None is known to work on single syllables | Research pass, as given in 4.9 | For a clip, file 05's `none`. For a learner, the sound scorer stays off. |
| The service started with Rust's own process API, one JSON message per line | File 00's boundary. `uv run` stands between parent and child, so the service must be able to end itself. | Research pass: uv's documentation; Python holds back piped output unless told not to | Tauri's shell plugin, which stops its children when the app exits |
| For the port: ONNX models run from Rust | One tracker and the voice-activity model are ONNX files | Research pass: the ONNX runtime's Rust binding is still a release candidate; the speech toolkit's crate is at 2.0.3 | Stay on the Python service |

## 6. Failure cases

| Case | What happens |
|---|---|
| No microphone, or permission refused | `voice_begin` fails with the reason. The lesson goes on without speech, as with `speech.use` off, and the learner is told what to allow. From then on `speech_can_score` refuses with the same reason, so no spoken question is presented (3.2). |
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
| A voice check cannot be measured: its recording is unusable, or the service does not answer | No row is written, and the scale and the pool stay as they were (4.6). Settings goes on showing whether the scale is set (file 07 section 4.21). |
| The learner changes microphone | The pool starts again for the new device. The row in force stays until the new pool is full enough to replace it (4.6). |
| The learner's first answers are nearly all third tones | No `running` row is written until three tones each hold `calib_tone_min_ms`, and the middle is then taken with the tones weighed alike. Until then the scale is provisional. |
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
| A clip's tail is quieter by `tail_step_db` in each third than in the one before, in the learner's room, and a syllable is not, even one caught only as it ends | Hands-on test 3: the tails of clips played through the built-in speakers, and single syllables begun before, just before and just after the microphone opens | Move `tail_step_db`; or open the microphone only once the room is quiet |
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
| The room is quiet `open_guard_ms` after a clip ends, so that the clip's tail is not taken for speech | Hands-on test 3: the room recorded after clips | A longer guard; or headphones |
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
   high. Lined up with a different word it is `unsure` with the reason `alignment`. A
   careful clip with a pause of 300 ms, lined up with the same phrase said without one,
   still lines up. A recording of three syllables from which the middle one was cut does
   not: that syllable and the two beside it are `unsure`, as `alignment`. A recording said
   at half the clip's speed throughout still lines up, since the two are brought to one
   length first. In 你好吗 with only 吗 asked for, `ma` is measured against `hǎo`. In 妈妈的,
   `de` is measured against the first `mā`, and at 0.64 of its length is `right`. A file
   that opens in the middle of a word is `unusable`, as `cut_off`, and one that holds a
   slammed door and no speech is `unusable`, as `silent`, though the core let both
   through; each is asked again. With no reference clip an answer of two syllables is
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
   - After a restart the pool is the newest row's `hist`, or empty where the newest row is
     a voice check. A run that ends with one spoken answer heard since the last row writes
     a `carried` row. No `provisional` row is written once a row is in force. From then
     on, `calib_carry_ms` of voiced speech adds a `carried` row with the same middle and
     ends, and after a restart the pool is what that row holds. A voice that sits a little
     higher in each session, by less than `calib_shift` each time, is followed once the
     pooled middle has moved by `calib_shift`, although the app was restarted between the
     sessions.
   - After a voice check that check's row is in force and the pool is empty. Answers
     whose pooled middle lies under `calib_shift` from the check's write no row. Run the
     check from settings with the service idle, then with silent audio and with the
     service down. Only the successful check changes the calibration and clears the pool.
   - An answer recorded through another device empties the pool and leaves the row in
     force. Twelve syllables later, in three tones, a `running` row names the new device.
   - Values are counted in semitones: on a scale from 93 Hz to 185 Hz, 131 Hz is 2.5.
     With the scale provisional, the recording's own median is 2.5.
8. **Tones**, on synthetic contours on a known scale.
   - Each of the four tones in its textbook shape is `right`, and is never `right` when
     asked as one of the others.
   - A low level tone is right for a third tone, at the end and before another syllable.
     So is a low one that creaks. So is a full dip before another syllable.
   - Before a pause of `quiet_ms` with more of the answer to come, a third tone is judged
     as it is before another syllable, and a fourth tone as it is at the end: a fall of
     1.5 from the top is `right` as a fourth tone before another syllable, and
     `not_falling` before such a pause.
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
     its length is `right` as a first tone and not as a fourth. Five tracked instants,
     three of them at or below 2.0, with five more thrown out, have a low share of 0.6.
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
   - In 你好吗 with `asked` equal to `[2]`, the reply has three syllable entries. Only
     吗 contributes to the verdict. On a judged answer with its sound built, that sound
     supplies the sole attempt part at `ord` 0.
   - In a phrase that holds a word twice, asking for its second place judges those
     syllables and no others.
10. **Repeatable.** The same recording, expected answer, scale and versions give
    byte-identical detail. The time taken is beside the detail, not in it. Scoring an old
    recording under a new version appends a rescore and changes nothing else. An attempt
    scored again after its reference clip has gone from the content, a `phrase_word` or a
    `sentence` included, is lined up with another clip of the same owner, and its result
    has `reference_substituted` set.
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
      a first install. After successful publication the verified bytes,
      `installed.json` and the proof match. Changing one installed file while leaving
      `installed.json` unchanged fails validation. An app and either installer cannot hold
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

What this file handed to files 00, 01, 02, 05 and 07 is stated in those files, and is
not repeated here. What it hands to hands-on tests 2 and 3 is in section 7, assumption by
assumption, and in the README's list of feasibility tests.
