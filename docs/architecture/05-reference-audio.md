# 05 Reference audio

Shared names come from [00-contracts.md](00-contracts.md). How each word and phrase is
actually said is worked out in [01-knowledge-graph.md](01-knowledge-graph.md), and what the
learner knows by ear comes from [02-learner-model.md](02-learner-model.md). This file
defines where every reference clip comes from, how it is checked before a learner hears it,
and which clip is played when.

Every clip is made or collected ahead of time by the pipeline. Nothing is synthesised
during a lesson.

Decisions taken for this module, over two rounds of questions and three research passes:

| Topic | Decision |
|---|---|
| Sources | A human recording where an openly licensed one passes the checks. Generated voices for full coverage. A non-commercial licence is acceptable and is recorded on every clip. |
| Who decides a clip is right | Two automatic checks decide whether it says the right thing: pitch, syllable by syllable, and recognition. Both must pass, with one exception for short clips where no tool can check their consonants and vowels (4.6). The learner judges only whether it is clean, which asks for no Mandarin. A clip that fails waits, and a Mandarin speaker can overrule either way. |
| A Mandarin speaker | Never required. Nothing in this module waits for one. A speaker who is at hand raises coverage, by passing clips the checks refused, and settles the open points of section 7. |
| Hearing clips before use | The learner hears every clip once before it is used, the introducing voices first: about an hour for tier 1, in as many sittings as they like. |
| Sounds that cannot be said alone | A neutral-tone syllable is never played alone. Its reference is a set of two-syllable frames, one after each of the four tones. |
| Who introduces | One open human recording introduces single sounds. One generated voice introduces words and phrases. Other voices join an item once the learner is firm on it by ear. |
| Choosing the generated voice | In the hands-on test, by the share of clips that pass both checks, with open licences preferred. Shortlist: Piper and Kokoro to introduce. VoxCPM can only be an extra voice, because it cannot slow itself. |
| Two paces | Each word and phrase is recorded at a careful pace and a natural one. Careful is the voice itself speaking slower, about 0.8 of natural, with a short pause between word groups in a phrase. It is not a stretched recording. A sound said alone, and a frame, are recorded at one pace. |
| What decides the pace | The item's standing by ear, as it is now: careful until the learner is firm on it by listening, natural while they are, careful again if it fades. |
| Controls | No control in a lesson sets the pace. One setting chooses between following progress, always careful and always natural. |
| Replays | The replay key repeats the same clip as often as wanted, and every replay made while answering is recorded. On the second replay of a natural clip in one question, the careful recording plays instead: the one case where a key leads to a slower clip, and the program's step, not a pace control. It is a setting, on by default. |
| Voices in settings | A voice that covers nearly all of the course built so far can be chosen as the introducing voice. A second setting says how other voices join: as the learner gets stronger, only where the introducing voice has no clip, or from the start. |

## 1. Purpose and boundaries

**Owns**

- The list of voices, human and generated, with their licences.
- Collecting human recordings and generating clips. The text given to a generator is always
  pinyin as said, never characters.
- The two automatic checks, the automatic screens for damage, and the learner's review of
  cleanliness.
- The clip store, which outlives any one build so that a rebuild reuses what was made.
- The `clips` step of the build: the `voice` table, the `asset` rows of role `clip`, and
  their files in media.
- The stored format and loudness.
- In the app: choosing which clip to play, playing it with known timing, replays, and the
  audio settings.

**Leaves to others**

- How a word or phrase is said after tone changes. File 01 computes `spoken_reading`, and
  this file only reads it.
- What a missing clip blocks. File 01 owns readiness; this file states which clips count.
- What the learner is firm on (file 02).
- Scoring the learner's own voice (file 06). The pitch trackers and the tone bands are
  shared: they live in the `speech/` package, and file 06 reads the pitch curve stored
  with each clip.
- When a clip is played in a lesson, what the replay key looks like, and the settings and
  credits screens (file 07).

## 2. Data it owns

### 2.1 Voices

`pipeline/voices.toml`, kept in git. One entry per voice.

| Field | Meaning |
|---|---|
| `id` | A short stable name, such as `syl-a` or `piper-chaowen`. It appears in `asset.voice` and in attempt prompts, and is never reused for another voice. |
| `name` | What the settings and the credits call the voice. Interface text. |
| `kind` | `human` or `generated`. |
| `source` | For a human voice: the collection it comes from, a source in file 01's lock file, and the speaker within it. |
| `engine`, `model`, `version` | For a generated voice: what makes it. The model's weights are a source in the lock file too. |
| `licence`, `attribution` | Copied onto every clip of the voice. |
| `supplies` | Which kinds of clip: `sound`, `frame`, `word`, `phrase`. |
| `paces` | Which paces it can produce: `single`, `careful`, `natural`. |
| `introduces` | `sound`, `word` (meaning words and phrases), or nothing. One voice is the default for each. |
| `status` | `trial` (being evaluated, never built into content), `active`, or `retired` (no more clips are made for it and a build leaves its clips out; they stay in the store). |

The voices the design starts from. The generated ones are fixed by hands-on test 2 (4.9).

| Voice | Kind | Supplies | Licence | Role |
|---|---|---|---|---|
| The `audio-cmn` syllable recordings, one speaker of them if there are several | Human | Sounds said alone | CC BY-SA | Introduces sounds |
| The generated voice that wins the test | Generated | Words and phrases at both paces; frames; any sound the human set cannot supply (4.1) | The model's own | Introduces words and phrases |
| Other generated voices that pass | Generated | Words and phrases at both paces | The model's own | Extra |
| The Shtooka word collections | Human | Words, at the pace they were recorded | CC BY-SA 3.0 US; CC BY 2.0 FR | Extra |

### 2.2 The clip store

`data/clips/`, beside `data/sources/` and `data/build/`. It is not in git, because it runs
to several hundred megabytes. It is kept across builds, because a generated clip cannot be
made again exactly.

```
data/clips/
  raw/ab/abcdef….wav       as generated, or as cut from the source, untouched
  store/ab/abcdef….flac    processed: one channel, trimmed, levelled
  index.sqlite             one row per clip
  voices/{voice}.json      fixed once per voice, from its first full batch: pitch range, median pitch and gain
```

One row of the index:

| Field | Meaning |
|---|---|
| `clip_id` | The first 16 hex digits of the SHA-256 of: the owner's ID in UTF-8, one zero byte, the role `clip` in UTF-8, one zero byte, and then the bytes of the processed file. This is file 01's rule for an `asset_id` (its section 2.4), and it is the `asset_id` the clip gets in a build. The owner is part of it because two owners can have the very same recording: a voice that always renders the same syllables the same way gives 他 and 她 identical files, and gives the phrase 你好。 the file of the word 你好. Each needs its own row and its own decision. |
| `owner_id` | The word, sound or phrase it voices. |
| `said` | The syllables it was made to say, in the notation of file 00: the owner's `spoken_reading`. For a frame, the carrier and then the neutral syllable. |
| `voice`, `pace` | The pace is `single`, `careful` or `natural`. |
| `frame` | For a frame, the sound ID of its carrier. Otherwise null. |
| `pauses` | For a careful phrase, where its pauses were placed (4.4). |
| `made` | Engine, model, version, settings and seed; or, for a human recording, the source's own reference for the file. |
| `raw_sha256`, `sha256`, `duration_ms`, `sample_rate` | The two hashes are of the raw file and of the processed file alone. They name the files in `raw/` and `store/`. |
| `spans` | Start and end of each syllable in milliseconds, counted on the processed file, and where they came from: the engine, an aligner, or the whole clip. |
| `pitch` | For each syllable, its pitch curve on the voice's own five-level scale (4.5). |
| `tone_check`, `heard_check` | Each a verdict (`pass`, `fail` or `unsure`), the checker's version, and its detail per syllable. `heard_check` may also be `not_run`, for a short clip when no tool can make the forced choice (4.6). |
| `screen` | What the automatic screens found (4.7). |
| `state` | `made`, `checked`, `approved`, `rejected` or `superseded`. Worked out from the checks, the screens and `clips.tsv` (4.7), never set by hand. `superseded` is an approved clip that a newer approved clip with the same key has replaced. |

**The key of a clip** is its owner, what it says, its voice, its pace and its frame. A build
uses the newest approved clip for each key, from active voices only. If a word's `spoken_reading` changes, its old
clips no longer match any key, and new ones are needed.

**One file may serve several rows, and no two rows share an ID.**

- Rows that hold the very same recording for different owners share one file in `store/`.
  A build copies it into media once for each row, under that row's ID.
- The same recording made again for the same key is the same row, and is stored once.
- The same recording offered under another key of the same owner is refused, and
  `clips report` lists it. That is what a careful clip identical to its natural one would
  be: the engine did not slow down.

**The store is an input to the build.** A hash enters the inputs hash that file 01
records. It is taken over the approved clips only: their keys, the hashes of their files,
and the fields a build copies, which are everything a scorer reads of a clip: what it
says, its syllable spans, its pace and its voice's range. A span corrected on a clip
whose sound did not change therefore changes the hash, and with it file 01's
`clips_hash` and the standing of file 06's proof. So the same approved set gives the same content version,
and checking a clip again changes the hash only if it changes what is approved. The store
belongs in the same backup as the source archive.

### 2.3 Decisions about clips

`pipeline/curation/clips.tsv`, kept in git. Columns: `clip_id`, `decision`, `basis`,
`verified_by`.

| `decision` | Made by | Meaning |
|---|---|---|
| `clean` | The learner | Heard through on the review page and not rejected. |
| `not_clean` | The learner | Rejected as damaged: a click, a cut-off start, a hum under the voice, a warbling patch (4.7). |
| `pass` | A Mandarin speaker | It is right, although a check failed or could not decide. |
| `wrong` | A Mandarin speaker | It is wrong, although both checks passed. |

- A clip carries at most one decision from the learner and one from a Mandarin speaker. A
  later decision from the same side replaces the earlier one, which is how a rejection is
  taken back.
- For the learner's decisions, `basis` says where the decision was taken: `review`,
  `second hearing` (4.7), or `flag` for a clip sent back from a lesson. `verified_by` is
  empty, as file 01 lays down for the learner's own judgements: the decision is the row.
- For a speaker's decision, `verified_by` is their name, which a clip they passed carries
  as `approved_by`, and `basis` is their note, if they leave one.

A decision names a clip by its ID, which is made from its owner and its file. So 他 and 她
are decided apart, even where one file serves both. If the store is lost, the decisions
cannot be applied to clips made again, which is one more reason to back the store up.

### 2.4 What a build contains

**`voice`**, a table this file adds to `content.db`: `voice_id`, `kind`, `name` (interface
text), `licence`, `attribution`, `supplies`, `paces`, `introduces`, `pitch_low`,
`pitch_mid` and `pitch_high` (the voice's own range and its median, which file 06 needs
to draw its curves and to test its scorer), and
`coverage`: for each tier, the share of ready words and phrases with an approved clip at
each pace.

**`asset` rows of role `clip`**, in file 01's table. `owner_id` is a word, a sound or a
phrase. `voice`, `duration_ms`, `licence` and `attribution` are filled, the file is FLAC,
and `detail` holds:

| Field | Meaning |
|---|---|
| `pace` | `single`, `careful` or `natural`. |
| `frame` | For a frame, the sound ID of its carrier. |
| `said` | The syllables, as in the store. |
| `spans`, `pitch` | As in the store. File 06 draws the learner's curve over `pitch`. |
| `approved_by` | `checks`; `tone_only`, for a short clip approved without a recognition check (4.6); or the name of the Mandarin speaker whose decision passed it. |

`rank` orders one owner's clips with its introducing voice first and, within a voice, the
careful or single clip before the natural one. Nothing in this file chooses by rank; it is
filled because file 01 defines rank 0 as the first choice.

### 2.5 In the learner's profile

Four preferences, read and changed through file 02's preference commands:

| Key | Values |
|---|---|
| `audio.pace` | `follow` (the default), `careful`, `natural` |
| `audio.replay_slows` | on (the default) or off |
| `audio.variety` | `by_strength` (the default), `one`, `all` |
| `audio.intro_voice` | `default`, or the ID of a voice that qualifies (4.10) |

An attempt's `prompt` (file 00 section 6) lists every clip played for the question, in
order, each by its asset ID, its voice and its pace, with the time it started. The voice
and the pace are written out, not left to be looked up: a later build may have replaced
the clip or dropped its voice, and the record must still show exactly what was heard.

The output device is a setting of the installation, in `settings.json`.

## 3. Interfaces

### 3.1 Pipeline commands

Run with `uv run pipeline <command>`, like file 01's.

| Command | Does |
|---|---|
| `clips plan` | Lists every clip the current content needs, by key, and where each stands: approved, waiting on a check, waiting for review, or missing. |
| `clips ingest VOICE` | Cuts a human collection, already fetched under the lock file, into clips, and matches each to its owner by the reading the collection labels it with. |
| `clips make VOICE` | Generates a voice's missing clips by running its engine (4.3). |
| `clips check` | Runs both checks and the screens on every clip not yet checked by the current checker versions. The pitch check and the forced choice are asked of file 06's speech service, which it starts, as `clip_tone` and `clip_choose`. |
| `review clips` | The learner's page (4.7). Plays a voice's opening examples, then its clips that are held to be right, one after another. Saves `clean` or `not_clean`. Flagged clips, and rejected clips of a group that stands out, are played again first. |
| `review clips --speaker` | For a Mandarin speaker. Shows the clips approved on tone alone, the clips where a check failed or could not decide, and clips flagged in lessons, each with what it should say and what each check found. Saves `pass` or `wrong`. |
| `clips trial VOICE` | Runs a voice marked `trial` over the whole list for the tier, checks it, and reports its pass rates. Adds nothing to a build (4.9). |
| `clips report` | Coverage per voice and pace; pass rates per check, per tone and per kind of clip; how often each check passes a recording given a wrong reading (4.5, 4.6); measured syllables per second at each pace; how far each voice's range reaches above and below its median, which file 06 sets the learner's scale by; the learner's rejections by voice and by group (4.7); the clips approved on tone alone (4.6); the number of held-out recordings for each tone, and the length of each neutral syllable against the full one before it in the recorded words (4.5); recordings refused because another key of the same owner holds the same bytes (2.2); what still waits and why. |

The `clips` hook that file 01's `build` runs writes a `voice` row for each active voice
and the `asset` rows for its approved clips, and copies their files into media. It makes nothing and checks
nothing: a build never waits on a speech model.

### 3.2 Engine adapters

Each engine sits in its own environment, with its own Python version, behind one small
program. The pipeline starts it as a child process and exchanges one JSON message per
line, as file 00 section 9 lays down for the speech service.

```json
{ "id": "k17", "syllables": ["ni2", "hao3"], "pauses": [], "voice": "chaowen",
  "rate": 0.8, "seed": 3, "out": "/…/k17.wav" }
```

```json
{ "id": "k17", "ok": true, "sample_rate": 22050, "engine_version": "1.8.0",
  "spans": [[40, 310], [310, 720]] }
```

`spans` is null when the engine does not report where its syllables fall.

### 3.3 Commands in the app

| Command | Does |
|---|---|
| `audio_prompt(question_id, owner, purpose)` | Chooses what a question plays (4.10). `purpose` is `ask`, or `cold` for a check of something not yet taught. Returns one clip, or for a neutral-tone sound, and for a one-syllable word said with one, its usable frames in order, each with its asset ID, a URL, its duration, voice and pace. A question plays one of those frames, which file 07 picks by the question's ID. It is asked at the start of each try. The same question, with the same replays behind it, always gets the same answer. |
| `audio_replay(question_id)` | What the next replay of that question plays: the same clip, or the careful one of the same voice (4.10). For a question whose prompt was frames it returns them again, and the lesson engine plays again whichever of them it played. Counts the replay. |
| `audio_model(context_id, owner, other_than?)` | A clip for a moment that is not a question: an introduction, a correction, something to repeat after, a sound tile. Chosen by the same rules, and returned in the same form as `audio_prompt` returns: one clip, or the usable frames of a neutral-tone sound. Of several frames the lesson engine plays all in turn in the `sound` step of an introduction, and one anywhere else (file 07). `other_than` names a clip the answer must differ from, where the owner has another approved one: file 07 uses it so that a sound tile is not the very recording the question played, and is told when there was no other. `context_id` stands in for a question's ID: a stable ID that the lesson engine gives the moment (file 07). |
| `audio_voices()` | The voices that may be chosen in settings, each with its coverage. |
| `audio_credits()` | The licence and attribution of every voice in the build. |

The web view plays what it is given. It hands the times a clip started and ended to the
lesson engine, which writes them into the attempt's prompt and signals (file 07). It never
chooses a clip and never sees a file path. The URL is on a scheme of the app's own,
`media://localhost/asset/{asset_id}`, which the Rust core answers by reading the file
(file 00 section 9). Its answer carries the header that lets the page fetch it into Web
Audio, since the scheme is a different origin from the page's.

The syllables a clip says are a spelling. They stay in the Rust core and are never sent to
the web view, under the rule of file 01 section 3.3. A clip's pitch curve carries no
spelling and may be sent.

### 3.4 What this module calls

- The `graph` crate (file 01): `assets`, `voices`, `frames`, `node`, `sounds`, `phrase`,
  `tiers`, `tier_nodes`; and `meanings` and `dependents`, which say whether a word is a
  grammar word and which patterns use it (4.10).
- The learner model (file 02): `learner_confidence`, for whether `listen` is firm, and
  `learner_preference_get`.
- In the pipeline: file 01's staging data, for each word's and phrase's `spoken_reading`
  and the words of each phrase; and `phonology.toml`, for the sounds easily taken for one
  another.
- In the pipeline: the speech service of file 06, started as a child process, for
  `clip_tone` and `clip_choose`.

## 4. Internal design

### 4.1 Which clips exist

| Owner | Clips | Pace |
|---|---|---|
| A sound said alone | One for each voice that supplies sounds | `single` |
| A neutral-tone sound | Its frames (4.2), in the generated introducing voice | `single` |
| A word | Two for each generated voice that has both paces, and one for a generated voice that has only the natural pace. One for each human collection that has the word. | `careful` and `natural`; a human collection, `natural` only |
| A phrase | The same, from generated voices only | `careful` and `natural` |
| A one-syllable word said in the neutral tone, such as 的 or 吗 | None of its own. It is voiced through its sound's frames. | |

Frames are made in the introducing voice alone, and need no second voice. They serve
playback, listening questions and practice. Whether a learner's repeat of a frame is
scored follows file 06's rule for every spoken answer of more than one syllable (its
section 4.13): it is scored once the build holds enough utterances recorded in two
voices, and those utterances may all be words.

- **A sound said alone is in its dictionary shape.** A third tone said alone is said in
  full: low, and as a rule with its dip and rise.
  Inside a word it is cut short, and that form is heard in the word's own clips.
- **A sound that exists only through a tone change** still has a clip said alone.
  `sound:ni2`, which 你 takes in 你好, is simply `ní`.
- **A sound with the `r` ending** is one syllable and has one clip.
- **A sound the human set cannot supply** gets a clip said alone from the generated
  introducing voice. That covers a sound the set has no recording of, and one whose
  recording failed a check or was rejected.
- **A contrast partner is a phrase like any other.** File 01 makes one by leaving a
  pattern's word out, as 你好。 is made from 你好吗？ (its section 4.9). It has no pattern,
  and it needs its clips at both paces, the careful one before it is ready.

`clips plan` gives the real counts once tier 1 is built. As an order of size: a few hundred
sounds, 498 words, about 330 phrases and the contrast partners made from them, which is
about 2,000 clips for the two introducing voices together.

### 4.2 Frames for the neutral tone

A syllable in the neutral tone has no pitch of its own. It takes its pitch from the tone
before it, and it is short. Said alone it is not a sound of Mandarin, and no collection
records it that way. So its reference is never one clip.

- **A frame** is a two-syllable clip: a carrier syllable, then the neutral syllable.
- **Each neutral-tone sound has four frames planned**, one with a carrier in each of the
  four tones. It may end with fewer: a frame that no rendering gets through the checks is
  missing, and one approved frame is enough for the sound to be ready.
- **The carriers are fixed for the tier.** For each tone it is the commonest one-syllable
  built word said with that tone whose own sound has an approved clip, so that a carrier
  is always something that can be taught. Words whose own tone shifts with what follows
  (一, 不) are left out, and so are neutral ones. `clips plan` works the four out and
  reports them.
- **A frame is used only when its carrier is a sound the learner has met.** Among those,
  an introduction plays several in turn, so the learner hears the same syllable sit high
  after one tone and low after another. A question, of any kind, plays one of them, and
  so does any other step (file 07 section 4.14).
- **A one-syllable word said in the neutral tone borrows its sound's frames.** There is no
  way to say 吗 on its own either. If the learner has met none of the four carriers when
  such a word is taught, the first frame is used and its carrier's sound is brought with
  the word, at the cost of one sound (file 02).
- **A longer word with a neutral syllable**, such as 妈妈, has clips of its own like any
  word. Its neutral syllable is first heard there, in its place, and that is how the sound
  is introduced. No carrier is brought for it. The sound's frames come into use later, for
  questions about the sound itself, once a carrier is met.

### 4.3 Making a clip

**The text is pinyin as said.** A generator is given the syllables of `spoken_reading`,
with their tones, and never the characters. Two things follow.

- A character with several readings cannot be read the wrong way. This was the main trap
  the first plan named.
- Tone changes are dictated, not left to the model. 你好 is asked for as `ni2 hao3`.

An engine that can only be given characters is not used.

**Pace is the engine's own.** `natural` is the engine at its normal rate. `careful` is the
same engine asked to speak at `careful_rate` of that, through its own control of duration.
A finished recording is never stretched. Two studies found no gain from audio slowed by
machine, and in one of them speech that was produced slowly for learners did help. A
small study of Mandarin also found that a longer syllable is more often heard as a third
tone.

**Several tries.** Where the engine has a seed or a noise setting, up to `make_tries`
renderings are made for a key, and the first that passes the checks that apply to it
(4.6) is kept. A key with
none waits, and `clips report` lists it.

**Human collections** are cut by `clips ingest`. Each file is matched to an owner by what
the collection labels it with: the written form and the dictionary reading, which must
equal the owner's. What it ought to sound like is then the owner's `spoken_reading`, and
the checks hold it to that like any clip: a speaker saying 你好 says it with the tone
change. Recordings are kept at the pace they were made and counted as `natural`. A sound
from the syllable set is `single`.

### 4.4 The careful pace of a phrase

A careful phrase is slower, and it may have short pauses between groups of words. Research
on learners found pauses between word groups helped more consistently than slowing alone.
In Mandarin a pause is not free to go anywhere, so the places are chosen by rule.

A pause may be placed at a boundary between two words of the phrase only when all of these
hold:

1. The word after it does not begin with a neutral-tone syllable. Particles and suffixes
   lean on what comes before and are never cut off from it.
2. No tone change crosses it: the syllable before the boundary is said with its
   dictionary tone.
3. At least two syllables stand on each side.

- A phrase of fewer than `pause_min_syllables` gets no pause. 你好吗 is only slower.
- At most `careful_pauses_max` pauses are placed. Where more boundaries qualify, those
  that divide the phrase most evenly are taken, the earlier one breaking a tie.
- A pause lasts `careful_pause_ms`.
- A third tone before a pause may dip fully or stay low. The pitch check accepts either
  there.

The adapter is asked for a pause with the engine's own pause mark. Where an engine has
none, the groups are rendered one by one and joined with silence.

### 4.5 Check one: pitch, syllable by syllable

This check asks whether each syllable was said with the tone it should have.

**Measuring.**

- **Two trackers.** Pitch is tracked twice, by two unrelated methods. Where they disagree
  by more than `tracker_agree`, that instant is thrown out, and it is no part of the
  stretch that is judged: every measure below, a share included, is taken over the
  instants that were tracked or marked as creak. A syllable left with less than
  `voiced_min` of its voiced length is `unsure`: it cannot be measured, so it cannot pass.
- **The voice's own scale.** Pitch is put on a scale from 0 to 5 that runs from the bottom
  to the top of that voice's range: the 5th and 95th percentiles of its pitch over its
  first full batch of clips, held-out recordings apart (below). The range is then fixed,
  like the voice's gain (4.8), so that
  curves already stored do not shift when clips are added. A low voice and a high one are
  judged alike. The scale counts in semitones, not in hertz, so its half-way point is the
  note half-way between its ends.
- **Where the syllables are.** From the engine's own spans. Where an engine gives none,
  and for a human recording of several syllables, from an aligner. For a single syllable,
  the whole voiced stretch. Spans are counted on the processed file: an engine's spans
  are shifted by whatever trimming took off the front (4.8).
- **The later part counts.** A tone is judged from `judge_from` of the way through its
  voiced stretch. The start is still moving away from the tone before it.
- **Unless nothing came before.** A syllable said alone, the first of a clip, or the first
  after a pause has no tone before it to move away from. It is judged from
  `judge_from_first`, which starts at nothing: the whole voiced stretch. A fourth tone
  said briskly has its peak at its very start, and a cut made for a neighbour that is not
  there took the peak away.
- **Creak has no pitch value.** Where voicing breaks into a low rattle, file 06's test
  marks the stretch as creak (its section 4.5). Creak counts as time at or below 2.0, and
  every other measure is taken over the rest of the stretch. Where the judged stretch
  ends in creak after its tracked part has already fallen by 1.0 or more from its
  highest point, its end is taken as the lower of its last tracked value and 2.0, and
  the fall is measured to that: the voice went on down (file 06 section 4.7). A stretch
  that had not fallen keeps its last tracked value as its end.

**Judging.** Starting bands, on the 0 to 5 scale:

| Tone as said | Passes when |
|---|---|
| First | The middle value is at least 3.5, the range is under 1.0, and creak takes up less than `t3_low_share` of the judged stretch. |
| Second | It rises by at least 1.0 from its lowest point to its end, ends at 3.0 or above, ends less than 1.0 below its highest point, and spends less than `t3_low_share` of the judged stretch at or below 2.0. |
| Third, said alone, at the end of a clip, or before a pause | Its lowest point is at most 1.5, or voicing breaks in the low middle, as a creaky third tone does; it stays at or below 2.0 for at least `t3_low_share` of the judged stretch; and it is not above 3.0 anywhere in the first half of that stretch. A rise at the end is neither needed nor a fault. Before a pause inside a careful phrase it may instead pass as the row below. |
| Third, before another syllable | Its middle value is at most 2.0, and it does not rise above 3.0. A fuller dip that passes the row above passes too. |
| Fourth | Its peak is at least 3.5 and comes in the first half of the judged stretch, and from that peak to its end it falls by at least 2.0, or by at least 1.0 when another syllable follows. |
| Neutral | Not judged on pitch, which is recorded. Judged on its length, as file 06 judges a learner's: it passes when it is no longer than `neutral_len_right` of the nearest syllable before it that has a tone of its own. In a frame that is the carrier. In 妈妈的 the last syllable is measured against the first, not against the short one between. |

- The table is shared with file 06, which holds a learner to the same bands. Five
  conditions were added there, so that one tone does not pass as another (file 06 section
  4.7):
  - where a second tone ends, and that it does not stay low;
  - how long a third tone stays low. This and the one before are opposites: a full third
    tone dips and then rises as far as a second does, and without them it passed as
    either;
  - that a third tone said alone or at the end is not above 3.0 in the first half of the
    judged stretch;
  - that a third tone before another syllable does not rise above 3.0 anywhere, unless
    it is a fuller dip that passes the row above;
  - where a fourth tone peaks. With the two before it, this keeps a fourth tone, which
    falls from the top into the bottom and stays there, from passing as a third.
- **No contour passes as two tones.** A second outside check found three that did. Each
  sat on an edge that two bands shared, or in a gap that neither closed. Four things were
  changed, here and in file 06:
  - a first tone's range must be under 1.0, where it had been at most 1.0. A rise or a
    fall of exactly 1.0 is a second tone or a fourth, and is no longer a first as well;
  - a second tone must end less than 1.0 below its highest point, and a fourth tone's
    fall is measured from its peak to its end. One number now divides the two;
  - creak counts as low time, and a first tone may not be mostly creak. Otherwise a
    creaky third tone of which only the last rise can be tracked passed as a first;
  - **an edge belongs to one band.** A condition worded "at least" or "at most" is met at
    its edge. One worded "under" or "less than" is not. So a syllable that spends exactly
    `t3_low_share` of its stretch at or below 2.0 is a third tone and not a second. A
    share is counted in whole frames, so such an edge is met exactly, and often.
- **Every pair of tones is kept apart by one measure.** That is how the table can be
  checked, and it must stay so when the bands are refitted:

  | Pair | What keeps them apart |
  |---|---|
  | First and second | A first tone's range is under 1.0. A second rises by at least 1.0, which is at least that much range. |
  | First and fourth | The same: a fourth falls by at least 1.0. |
  | First and third | With a middle value of 3.5 or more and a range under 1.0, no part of a first tone is at or below 2.0, and it is not mostly creak. A third tone said alone is at or below 2.0, or in creak, for at least `t3_low_share` of the stretch. Before another syllable its middle value is at most 2.0. |
  | Second and third | The share of the stretch at or below 2.0: under `t3_low_share` for a second, at least that for a third. A middle value of 2.0 or less puts half the stretch there. |
  | Second and fourth | From its highest point to its end, a second tone falls by less than 1.0 and a fourth by at least 1.0. |
  | Third and fourth | A third is not above 3.0 in the first half of the stretch. A fourth peaks there, at 3.5 or more. |

- **The three contours**, each given as its judged stretch on the scale:
  - 3.0, 3.5, 4.0 has a range of exactly 1.0. It is a second tone, and not a first.
  - 4.2, 3.7, 3.2, before another syllable, is a fourth tone and not a first, for the
    same reason.
  - 4.7, 4.6, 2.2, 2.3, 3.4, before another syllable, ends 1.3 below its highest point.
    It is a fourth tone, and not a second.
- "Middle value" is the median over the judged stretch. "The first half" runs up to the
  middle of the stretch and includes it. Where the highest value is reached more than
  once, its place is the first.
- The tones expected are those of `said`: the tones as said, after tone changes.
- A clip passes when every judged syllable passes. It fails when any fails. It is `unsure`
  when any could not be measured.
- The detail kept for each syllable names the row it was judged by and, for a third tone,
  whether voicing broke.

**The bands are fitted before they are trusted.** The human recordings carry their tones
as labels, so the check can be measured from both sides, with no Mandarin speaker.

- **A right reading should pass.** Each recorded syllable is checked as the tone it is
  labelled with, and each recorded word of two or more syllables as its tones as said.
- **A wrong reading should fail.** Each recorded syllable is also checked as each of the
  other three tones, and each recorded word with one of its tones changed to another.
- The bands are set to pass the first and refuse the second. Both shares are reported,
  the second for each pair of tones. Bands fitted only to pass what is right could be
  made as wide as wished.
- **Part of the recordings is kept out of the fitting.** A labelled human recording whose
  raw file's hash begins with one of the digits `holdout_digits` is never used to set a
  band, a width or any other threshold. Those recordings are the hold-out on which file
  06 proves its scorer (its section 4.13), and it takes every one of them, whatever this
  check makes of it. The rule asks for no judgement, and a recording stays on the side
  it began on. A held-out recording can still become a clip, like any other, but it is
  left out when its voice's range is taken, so that it does not reach the width of the
  scale through that range. Nothing is tuned on the hold-out: every test whose failure
  would move a setting runs on the other recordings, the fitting side (file 06 section
  7), and file 06's proof counts how often the hold-out has been used.
- **Two fits rest on particular recordings.** `judge_from_first` is fitted on the
  syllables recorded alone, which are all of its kind. `neutral_len_right` is set from
  the recorded words that end in a neutral syllable: the length of that syllable against
  the full one before it is reported for each.

Pitch alone is a weaker judge inside running speech than on single syllables, which is why
this check never stands alone.

### 4.6 Check two: recognition

This check asks whether the consonants and vowels are right. It takes one of two forms, by
the length of the clip.

- **Open recognition**, for a clip of two or more syllables lasting at least
  `heard_min_ms`. A speech recogniser transcribes it. The transcript is turned into pinyin
  without tones and compared with the syllables of `said`, also without tones: tone is the
  first check's work, and recognisers are poor judges of it. If they differ, a second
  recogniser of a different design is asked. The clip passes when either hears exactly the
  expected syllables.
- **A forced choice**, for a shorter clip or a single syllable, which is too short for
  open recognition to be relied on. It is made syllable by syllable, on the spans of 4.5,
  between the syllable expected and each sound one step away from it: the same syllable
  with an easily confused consonant or ending, from the lists in `phonology.toml`, or in
  another tone. Here tone does take part, as a second look beside the first check. The
  clip passes when, for every syllable, the expected one wins. Where the tool gives a
  score for each candidate, it must win by `heard_margin`.
- A clip the recogniser could not process is `unsure`.
- **The choice is made by file 06's `choose`**, which the pipeline reaches through the
  speech service as `clip_choose`. Which tool does the work inside it is one setting,
  `forced_choice_by`, tried in this order in the scaffold. The first that works is kept:
  the one for which the recorded syllables' own labels win at least `forced_choice_min` of
  the time.
  1. `spotter`: the keyword spotter, given every candidate as a keyword. It reports
     which one fired, and no score.
  2. `aligner`: a forced aligner, given the candidates as alternative pronunciations of
     one word. The one it chose is read off the sounds it aligned. It gives no score
     either.
  3. `direct`: a model run directly and scored for each candidate, which gives a margin
     (file 06 section 4.9 names the two models that could serve).
  4. `none`.
- **With `none`, nothing waits for a Mandarin speaker.** A short clip then has no
  recognition check: its `heard_check` is `not_run`. It passes on the pitch check and the
  screens alone, as long as its consonants and vowels can be trusted from where it came
  from:
  - a human recording was labelled by a person;
  - a generated voice was handed its sounds one by one, and open recognition passes at
    least `tone_only_min` of that voice's longer clips, which shows it says what it is
    handed. A voice that falls short gets no short clip approved this way.

  Such a clip is approved as `tone_only`. It is counted apart in the report and comes
  first on the speaker's page, should a Mandarin speaker ever be at hand. A longer clip
  still needs both checks.
- **How often it is fooled is measured too**, on the human recordings, which a person
  labelled. Each recorded word is checked against its own reading, and against that
  reading with one syllable swapped for a sound easily taken for it. The share of wrong
  readings that pass is reported. Each recorded syllable is put to the forced choice, and
  the share whose own label wins is reported.

### 4.7 Cleanliness, approval, and the two review pages

**Screens.** Before anyone listens, every clip is screened for damage a machine can see:
clipping, a start or end cut off inside the sound, silence where speech should be, a
length per syllable outside `length_low` to `length_high` times the usual for its voice
and pace, a level more than `level_outlier` from its voice's, and a peak that would pass
`peak_ceiling` at its voice's fixed gain (4.8). A screen can reject a clip. It can never
approve one.

**The learner's page.** `review clips` plays every clip that passed the screens and is
held to be right: both checks passed, a Mandarin speaker marked it `pass`, or it passed
on tone alone under 4.6. It takes one
voice at a time, in shuffled order within the voice.

**A sitting has a fixed order**: clips the learner flagged in a lesson; then the rejected
clips of any group that stands out, as described below; then, for a voice not yet begun,
its opening examples; then that voice's clips.

- **It asks for no Mandarin.** Whether a clip says the right thing is settled before the
  clip reaches this page, and the learner is not asked. They judge one thing: whether the
  recording is damaged.
- **Damage is something added to the voice or missing from it.** A click or a pop. A hum
  or a hiss under the voice. A start or an end cut off. A stutter, or a sound said twice.
  A stretch where a generated voice warbles or rings.
- **The measure is the voice, not the language.** After a few dozen clips the learner
  knows how a voice sounds, and a fault stands out against it. A sound that is only
  strange, and keeps coming back, is Mandarin.
- **Nothing on the screen says what a clip is.** While clips play it shows a counter and
  the keys: no characters, no pinyin, no meaning. Showing a meaning would pair Mandarin
  with English, which the program never does. Showing characters would teach nothing and
  could spoil a later cold check.
- **Three keys.** Clips play one after another. One key rejects the clip just heard, one
  plays it again, and one takes back the last decision. A clip heard through and not
  rejected is `clean`.
- **In doubt, hear it again. Still in doubt, reject.** Another rendering costs nothing.
  If the doubt was the language, the next rendering will have it too. When that one is
  rejected as well, the check on the learner's own ear, below, plays the two together.
- **The introducing voices come first.** For tier 1 that is about an hour of listening,
  taken in as many sittings as the learner likes. Extra voices can wait.

**Opening examples.** Four ordinary sounds of Mandarin are easily taken for faults by
someone new to it. Before the first clip of a voice the page plays up to `examples_each`
clips of each, picked from that voice's own clips, and says in one line of English that
these are ordinary sounds of the language and not damage. It does not name them. Hearing
an example decides nothing about the clip, and a voice with no clip of a kind plays none.

| What a new ear hears | What it is | Examples are picked from |
|---|---|---|
| A rattle or a break in the voice at the bottom of a syllable | How a third tone is often said | Third tones in which the pitch check found a break in voicing |
| A syllable that is mostly a buzz or a hiss | `zi`, `ci`, `si`, `zhi`, `chi`, `shi` and `ri` | Clips of one syllable that say one of these |
| A syllable that drops sharply and stops | A fourth tone | Clips of one syllable in the fourth tone |
| A last syllable that is light and very short | A neutral tone | Frames, and two-syllable words that end in a neutral syllable |

**A check on the learner's own ear.** A fault belongs to one clip. When rejections gather
on one sound, the likelier cause is the sound itself. `clips report` counts the learner's
rejections, across all voices, in three kinds of group:

- Clips that say the same thing: the same owner and the same syllables, in any voice and
  any rendering. Two rejections make this group stand out. It is what happens when a
  rejected clip is made again and the new one is rejected too.
- Clips that contain a given syllable, whatever its tone.
- Clips whose last syllable has a given tone, the neutral one included.

A group of the last two kinds stands out when it holds at least `reject_min` rejections
and its share of rejected clips is at least `reject_ratio` times the learner's share over
all the clips they have heard.

At the next sitting the page plays each such group's rejected clips again in a run, at
their place in the order above, and takes a fresh decision on each. Heard together, what they share
is the voice or the language, and a fault is what differs. Nothing is reversed
automatically. A decision taken there has `second hearing` as its basis and is not counted
towards a group again.

**The speaker's page.** `review clips --speaker` is for a Mandarin speaker. It shows what
the learner's page hides: the characters, the pinyin as said, and what each check
measured. It lists clips approved on tone alone first, then clips where a check failed or
could not decide, and clips the learner flagged in a lesson (file 02), which `flags`
sends here.

**Approval.** A clip is `approved` when the screens pass, the learner found it `clean`,
and one of three things holds: both checks passed; a Mandarin speaker marked it `pass`;
or it is a short clip that passed on tone alone under 4.6. A clip marked `wrong` or
`not_clean` is `rejected`. Only approved clips reach a build. The order does
not matter: a speaker's `pass` puts a clip on the learner's page, and the learner's
`clean` then approves it.

**What counts for readiness** (file 01 section 4.7): an owner has the clip it needs when
it has an approved clip, of an active voice, that an introduction can use.

| Owner | Needs |
|---|---|
| A sound | One approved `single` clip. For a neutral-tone sound, one approved frame. |
| A word or phrase | One approved `careful` clip. |
| A one-syllable word said in the neutral tone | Nothing of its own. It waits on its sound, as every word does. |

A missing natural clip is not a gap. What plays in its place follows the order of 4.10,
and the report lists it.

### 4.8 Processing and loudness

- **One stored form.** Each raw clip is decoded, mixed to one channel, trimmed to
  `lead_ms` of silence before the sound and `tail_ms` after, levelled, and written as FLAC
  at the sample rate it was made at. The raw file is kept, so this can be done again.
  Spans an engine gave for the raw file are moved by what was trimmed from its front, so
  that every span stored is a place in the processed file.
- **One gain for each voice.** All of a voice's clips are measured together, as if they
  were one recording, and a single gain brings the voice to `loudness_target`. Within a
  voice, a quiet word stays quieter than a loud one. Between voices, levels match.
- **No clip may exceed `peak_ceiling`.** If one would, the voice's gain is lowered for
  all.
- **The gain is fixed once.** It is set from the voice's first full batch and stored in
  `voices/{voice}.json`. Clips added later use the same gain. Recomputing it would change
  every file of the voice, and with them the content version. A later clip too loud for
  that gain is refused by the screens, and another rendering is tried.

### 4.9 Choosing the generated voice

Hands-on test 2 runs each candidate as a `trial` voice over everything tier 1 needs, at
both paces, and compares them in this order.

1. **It takes pinyin as said.** Otherwise it is out.
2. **It controls its own speaking rate.** Without that it has no careful pace and can only
   be an extra voice at the natural pace. VoxCPM 2 is in this position: it has no rate
   setting, only a written instruction whose effect is not measured.
3. **Pass rate.** The share of keys for which some rendering passes the checks that apply
   to it within `make_tries`. It is reported apart for single syllables, frames, short words and
   phrases, and for each tone, because no engine publishes how it does on short
   utterances and that is where they are weakest. A clip of several syllables cannot pass
   without its spans, so an engine that reports none depends on the aligner for every
   word and phrase, and that counts against it here.
4. **Licence.** At an equal pass rate an open licence is preferred to a non-commercial
   one. A voice whose licence is unknown is not used.
5. **Speed on this machine.** A voice that takes a night for the tier is acceptable. One
   that takes a week is not.
6. **The learner's ear.** Among voices within `voice_tie` of the best pass rate, the
   learner chooses the one they would rather hear every day, from a sample of each on the
   review page.

A trial adds nothing to a build. Its clips stay in the store, and those of the chosen
voice become its first batch.

### 4.10 Which clip is played

The Rust core chooses. The choice is a fixed function of the question's ID, of the
learner's state when the question began, and of the replays already made in that
question. The last two are held in the core's memory under the question's ID for as long
as the run lasts. This module reads no attempts. A question cut short by a restart comes
back under a new ID with nothing behind it (file 07), so nothing has to be rebuilt.

**Pace.**

| Owner | Careful | Natural |
|---|---|---|
| A word | Until `listen` on the word is firm | While it is firm |
| A grammar word that has clips of its own, such as 不 | Until `listen` is firm on a pattern that uses it. It has no `listen` of its own. | While one is |
| A phrase | Until `listen` is firm on its pattern, if it has one, and on each of its words | When all are. A grammar word inside it is judged through the pattern. |
| A sound or a frame | One pace only | |

- A check of something not yet taught uses the careful clip. The check asks whether the
  learner knows the word, not whether they can catch it at speed.
- **`audio.pace` set to `careful` or `natural` comes before both.** It overrides the table
  and the rule for a check alike. Every word and phrase then plays at that pace: at its
  introduction, in a check of something not yet taught, and in every question. A learner
  who has asked for natural speech gets it from the first hearing. Sounds and frames have
  one pace and are not touched. Replays still follow `audio.replay_slows`, which is a
  setting of its own.
- So the order is: the setting, where it is not `follow`; then the rule for a check; then
  the table, by which anything not yet firm, and so anything being introduced, is
  careful.
- **When the wanted clip is missing**, pace is kept before voice. The order tried is: the
  chosen voice at the wanted pace; another voice at the wanted pace, the default
  introducing voice first; the chosen voice at the other pace; any approved clip.
- **This makes a staircase, and it is meant to.** A word answered well at the careful pace
  becomes firm and moves to natural. A wrong answer there ends its proof (file 02), so it
  is no longer firm and comes back at the careful pace. Nothing else is recorded
  differently: pace does not change what an answer is evidence of.

**Voice.**

- **The introducing voice** for words and phrases is the one named by
  `audio.intro_voice`, or the default. For a sound it is the human syllable voice. Where
  it has no clip for an owner, the order above applies.
- **`by_strength`** (the default): the introducing voice until the learner is firm on the
  item by ear. After that, one of the voices that has a clip of it at the pace being
  played, the introducing voice among them, picked by the question's ID. For a sound that
  means any voice with a clip of it.
- **`one`**: the introducing voice, whenever it has a clip at the pace being played.
  Another voice is heard only through the order above, when it has none.
- **`all`**: any voice with a clip at the pace being played, from the first hearing.

A voice **qualifies** to be chosen as the introducing voice when it is generated, has both
paces, and has an approved careful clip for at least `intro_coverage` of the ready words
and phrases of every tier in the build. The build works this out and stores it in the
`voice` table, so it does not depend on the learner. `audio_voices` lists the voices that
qualify. With only one, the settings show no choice.

By the default rule other voices join an item only once it is firm, and a firm item is
played at the natural pace. So the human word collections, which have one pace, never
need a careful version.

**Replays.**

- A replay plays the same clip in the same voice, as often as the learner asks.
- A replay asked for while the learner is answering aloud closes the microphone first
  (file 06 section 4.2). The built-in speakers would otherwise be recorded and scored as
  the learner.
- With `audio.replay_slows` on: when a clip that began at the natural pace is replayed a
  second time in one question, that hearing and any after it use the careful clip of the
  same voice. A patient speaker asked twice slows down. A voice with no careful clip
  repeats its natural one.
- Each replay adds one to the `replays` signal of file 00 section 5.6, whichever clip
  played, and the prompt lists it. A replay is a mark against fluency in file 02 either
  way.
- The count that brings the careful clip runs over the whole question, across its tries.
  The core keeps it in memory under the question's ID, with what the question first
  played, for as long as the run lasts. It is not read back from the record: this module
  reads no attempts, and a question cut short by a restart is asked afresh under a new
  ID (file 07), with no replays behind it.
  Once the learner has needed it slower, a second or third try starts from the careful
  clip: `audio_prompt`, asked again at the start of the try, returns it. The `replays`
  signal itself belongs to one try, as file 00 defines it.

### 4.11 Playing with known timing

Thinking time is measured from the end of the prompt (file 02 section 4.6), so the moment
a clip ends has to be known, not guessed.

- Clips are fetched and decoded ahead of the step that plays them. Nothing is decoded
  when a question appears. File 07 does it step by step: each step names what the next two
  turns may need, and a step that could not be named ahead, such as a follow-up, is shown
  only once its own clips are ready. Where a natural clip is to play, the careful clip of the same voice is
  fetched with it, since a replay may call for it.
- A clip is scheduled to start at a stated time on the audio clock. Its end is that start
  plus its length. The audio clock is tied to the wall clock through the output's own
  timestamp and its reported latency.
- The web view reports the start and the end. `prompt_ms` is the clip's length.
- The start it reports has to lie within `timing_tolerance` of the true start. The scaffold
  measures this by recording the output.
- If the audio output is suspended, as a web view's is before the first key press, it is
  resumed on that key and the clip plays then.

### 4.12 Settings and starting values

Every value is a starting point. The checks' thresholds are fitted in hands-on test 2.

| Setting | Start | Used in | Where it comes from |
|---|---|---|---|
| `careful_rate` | 0.8 | 4.3 | One study found 0.84 helped and 0.5 did not; one learning tool uses 0.8 |
| `make_tries` | 3 | 4.3 | Own guess |
| `pause_min_syllables`, `careful_pauses_max`, `careful_pause_ms` | 5, 2, 300 ms | 4.4 | Own guess. Studies used 450 ms to 3 s, between longer stretches than these phrases |
| `tracker_agree`, `voiced_min`, `judge_from` | 1 semitone, 0.5, 0.3 | 4.5 | Own guess; the research pass says to judge the later part |
| `judge_from_first` | 0: the whole voiced stretch | 4.5 | Own guess: nothing comes before the syllable, so nothing pulls its start. Fitted on the syllables recorded alone, and raised if their first frames prove unsteady. |
| Tone bands, `t3_low_share` | As in 4.5; 0.4 | 4.5 | Research pass; to be fitted on the labelled human recordings, from both sides, with every pair of tones still kept apart by one measure |
| `neutral_len_right` | 0.85 | 4.5 | File 06's settings table is the one in force for this value. Shown here for reading. Set from the recorded words that end in a neutral syllable. |
| `holdout_digits` | 0 to 4: about three recordings in ten | 4.5 | Own guess: enough to prove a scorer on, without starving the fit |
| `heard_min_ms`, `heard_margin` | 700 ms, to be set | 4.6 | Recognisers are unreliable under about 0.7 s. The margin applies only where the tool gives scores. |
| `level_outlier` | 3 dB | 4.7 | Research pass |
| `length_low`, `length_high` | 0.5, 2.0 | 4.7 | Own guess |
| `forced_choice_by` | `spotter` | 4.6 | Set in the scaffold to the first of the four that works |
| `forced_choice_min`, `tone_only_min` | 0.9, 0.98 | 4.6 | Own guess |
| `examples_each` | 3 | 4.7 | Own guess |
| `reject_min`, `reject_ratio` | 4 rejections, 3 times | 4.7 | Own guess |
| `lead_ms`, `tail_ms` | 60 ms, 120 ms | 4.8 | Own guess |
| `loudness_target`, `peak_ceiling`, `level_tolerance` | −18 LUFS, −1 dBTP, 0.5 dB | 4.8, 8 | Research pass; the last is an own guess |
| `voice_tie` | 2 points of pass rate | 4.9 | Own guess |
| `intro_coverage` | 0.95 | 4.10 | Agreed in the second round of questions |
| `timing_tolerance` | 20 ms | 4.11 | Own guess |

### 4.13 The shared example

- **Planned.** `clips plan` lists, among others: `sound:hao3`, `sound:ni3` and
  `sound:ni2` said alone; `word:好:hao3` and `word:你好:ni3hao3` at two paces; the phrase
  你好吗 at two paces; and frames for `sound:ma5`.
- **Sounds.** The human syllable set has `hǎo`, `nǐ` and `ní`. Each is one clip, `single`.
  `hǎo` said alone dips fully, and passes the band for a third tone said alone.
- **你好 is asked for as `ni2 hao3`.** The engine never sees 你好. The careful clip is the
  same request at 0.8 of the rate.
- **Checked.** The first syllable rises, as a second tone should. The second is a third
  tone at the end of the clip, and dips. The careful clip is long enough for open
  recognition, which hears `ni hao`. The natural one is shorter than `heard_min_ms`, so
  each of its syllables is put to the forced choice, and each wins. Both checks pass, for
  both paces.
- **Reviewed.** The learner hears both clips on the review page, among hundreds of others
  and with nothing on the screen to say what they are, and rejects neither. They are
  approved.
- **Built.** Two `asset` rows for the word, in the introducing voice. The word no longer
  has a `clip` gap.
- **First hearing.** The learner is not firm on 你好, so the careful clip plays, in the
  introducing voice.
- **Later.** `listen` on 你好 is firm. The natural clip plays. If a Shtooka speaker
  recorded 你好 and that clip passed, it now takes its turn with the introducing voice.
- **A replay.** The learner misses a natural clip and presses replay: the same clip. They
  press it again: the careful clip, in the same voice. The attempt records two replays.
- **你好吗.** Asked for as `ni2 hao3 ma5`. It has three syllables, and 吗 leans on 好, so
  the careful clip has no pause. It is only slower. Its `ma` is checked for length
  against `hǎo`, the nearest syllable before it with a tone of its own.
- **你好。** is the contrast partner file 01 makes from 你好吗？. It is a phrase with no
  pattern, asked for as `ni2 hao3`, which is what the word 你好 was asked for. From a
  voice that renders the same syllables the same way the two files are the same bytes.
  They are two rows with two IDs, since the owner is part of an ID, each decided on its
  own, over one file in the store.
- **吗.** `sound:ma5` has four frames. Suppose the carriers are 他, 来, 我 and 是. Each
  frame passed its check with `ma` no longer than 0.85 of its carrier. When 吗
  is taught the learner has met 我 and 是, so they hear `wǒ ma` and `shì ma`: the same
  syllable, lower after one and higher after the other. A later question about the
  sound plays one of the two. 吗 the word has no clip of its own.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| Generated voices from engines that take pinyin and control their own rate: Piper and Kokoro first | Readings and tone changes are dictated; the careful pace is native | Research pass: Piper 1.8 accepts phoneme IDs and has a length scale; Kokoro's v1.1 Mandarin model accepts tokens and applies a speed inside the model. Neither publishes tone accuracy. | Any other engine that meets rules 1 and 2 of 4.9 |
| VoxCPM 2 as a possible extra voice only | It takes pinyin for a whole utterance, and has no rate setting | Research pass: read in its source | Leave it out |
| One isolated environment for each engine, run as a child process | Their Python versions conflict: Kokoro needs a version below 3.13, and the ONNX runtime had no 3.15 build | Research pass | A container for an engine that will not install |
| A human syllable collection for single sounds | Real speech where it is easiest to find and matters most | Research pass: 1,707 syllable recordings under CC BY-SA, in a public mirror. How many speakers it holds is to be confirmed at fetch. | The generated voice's own syllable clips |
| Shtooka word collections as extra voices | Open human recordings of the syllabus's own words | Research pass: collections of about 8,600 and 1,000 words. Their original hosts are offline; an archive and a mirror remain. | Generated extras only |
| Two pitch trackers that must agree, picked in the hands-on test from SwiftF0, pYIN and DIO. Praat's method, through `parselmouth`, is kept in the pipeline as a referee, in an environment of its own like each engine's. | One tracker's octave errors would pass as tones | Research pass for file 06: the one benchmark found, by SwiftF0's author, ranks it first and `librosa`'s pYIN last, so pYIN is no longer assumed. `parselmouth` is GPL v3 and wraps an older Praat. Nothing here is distributed, so the licence binds nothing today; it is recorded, as every licence is, and file 06 keeps it out of the app. | A third tracker as tie-break |
| Recognition by toneless pinyin, with two recognisers and a keyword spotter for short clips | Recognisers are unreliable on tones and on very short clips | Research pass: Paraformer and SenseVoice models, and a keyword spotter that takes toned pinyin, all run through one ONNX toolkit, which carries its own runtime and so installs beside the pipeline's Python. Research pass for file 06: used through that toolkit the spotter reports only which keyword fired, and the toolkit's aligner takes alternative pronunciations and lets the sound choose among them, also with no score. | The aligner makes the forced choice, then a model scored directly. With neither, short clips pass on tone and the screens alone (4.6). |
| A forced aligner for clips of several syllables whose boundaries are not given: human recordings, and the clips of an engine that reports no spans | The pitch check judges syllable by syllable | Research pass: Montreal Forced Aligner with its Mandarin model; installs through conda. An outside audit reports that Kokoro's Mandarin model, in its ONNX form, takes its own phonetic tokens and not pinyin, needs the export whose speed input takes fractions, and returns no spans. Not verified here. | Line the clip up with another voice's clip of the same item whose spans are known, by file 06's `align`. With neither, an engine that reports no spans supplies single syllables only, and human recordings of several syllables stay out. |
| FLAC, one channel | Lossless, small, decoded everywhere. Opus was set aside: decoding problems in the web view and no decoder in the Rust audio stack. | Research pass | WAV |
| Loudness measured per voice with a standard loudness meter | One gain per voice keeps the levels within a voice natural | Research pass | Per-clip peak levelling |
| Playback through Web Audio in the web view | Sample-accurate scheduling and a known end time | Research pass. Timing in a Tauri web view is not yet measured. | Native playback from Rust through `cpal` |
| Media served to the web view on the app's own URL scheme, by asset ID | The web view never holds a file path, as file 00 requires | Tauri documents custom URL schemes answered from Rust. Not run. | Hand the bytes of the file to the web view through a command |
| The shared pitch tracker and tone bands live in the `speech/` package, which the pipeline reaches by starting its service | Files 05 and 06 must judge a tone the same way, and that package needs an older Python than the pipeline's | Design choice; file 06 section 4.11 | None needed |

Not used: the system's built-in Mandarin voice. It cannot be given a reading, only
characters, which rule 1 of 4.9 excludes. Not relied on: the
Tone Perfect collection, which is released on request and states no licence. If the learner
obtains it, its six speakers become further voices for sounds.

## 6. Failure cases

| Case | What happens |
|---|---|
| The speech service will not start in the pipeline | `clips check` stops and names it. No clip is checked, so none is approved. A build is unaffected: it reads the store. |
| An engine's environment is missing or will not start | `clips make` stops for that voice and names it. Other voices are unaffected. A build is unaffected: it reads the store. |
| No rendering of a key passes within `make_tries` | The key waits and is listed. If it is the only clip an owner could be introduced with, the owner keeps its `clip` gap. |
| The two trackers disagree through most of a syllable | The clip is `unsure`. It does not pass. |
| The two checks disagree | The clip does not pass. It goes to the speaker's page with both findings. |
| A neutral syllable in a clip is longer than `neutral_len_right` of the full syllable before it | The clip fails the pitch check, as a learner who copied it would be marked down (4.5). Another rendering is tried. A frame that never passes is missing, and one approved frame is enough for its sound. |
| Two owners have the very same recording | Two rows with two IDs, each decided on its own, over one file in the store (2.2). |
| A careful clip comes out as the same bytes as its natural one | It is refused: the engine did not slow down (2.2). `clips report` lists it, and the voice has no careful clip for that key. |
| A recording falls in the hold-out | It is never used to fit a band or a threshold (4.5). It is checked, reviewed and built like any other. |
| No tool can make the forced choice | `forced_choice_by` is `none`. Short clips pass on the pitch check and the screens, are approved as `tone_only` and are counted apart (4.6). Nothing waits for a Mandarin speaker. |
| A generated voice's longer clips pass open recognition less often than `tone_only_min` | None of its short clips is approved on tone alone. Another voice supplies them, or their owners keep the `clip` gap. |
| A human recording's label matches no owner's written form and dictionary reading | It is not used. Listed in the report. |
| The human syllable set lacks a sound, or its recording of one fails a check or is rejected | The generated introducing voice supplies it, and the report says so. |
| The learner rejects a clip as not clean | It is rejected. `clips make` tries another rendering. A later decision on the same clip takes the rejection back. |
| The learner's rejections gather on one thing said, one syllable or one tone | The report lists the group, and the next sitting plays its rejected clips again, before any new clip, for a fresh decision (4.7). Nothing is reversed automatically. |
| The learner rejects every rendering of the only clip an owner could be introduced with | The owner keeps its `clip` gap, and the report names the learner's rejections as the cause. |
| The learner flags a clip in a lesson | Its mark gets a line in `curation/flags.tsv` (file 01), under the mark's own `event_id`, and the clip is found there by its clip ID, which the store keeps across builds. It returns to both review pages, and stays approved and in use until someone decides. That decision sets the line to `resolved`. No line is removed, so the same mark read again adds nothing. |
| A clip's file is missing when the app starts | File 01's run-time check gives its owner a gap for that run if it was the only clip an introduction could use. |
| The chosen introducing voice has no clip for an item | The default voice's clip plays. |
| A one-syllable neutral-tone word is taught and no carrier of its sound's frames is met | The first frame plays and its carrier is brought with the word, charged as one sound (4.2). |
| A question about a neutral-tone sound would come up and no carrier is met | It is not asked yet: file 02 asks about such a sound only once a carrier of one of its frames is met. The sound is still heard inside the longer word that brought it. |
| The clip store is lost | Human clips can be cut again from the archive. Generated clips must be made, checked and reviewed again, and the content version changes. |
| The audio output is unavailable | The question is not shown. An exercise that needs sound waits, and the learner is told. |
| A clip fails to decode | The owner's next clip is tried. The failure is logged with the asset ID. |
| A replay is asked for after the answer was submitted | It plays the clip that try last played. It is not counted, either in the attempt's signals, which close when it is submitted, or towards the count that brings the careful clip. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| A generated voice says single syllables, frames and short words with the right tones often enough | Hands-on test 2: pass rates by kind of clip and by tone | More tries; another engine; more of the load on human recordings |
| A generated frame sounds like a real two-syllable utterance | The length and pitch of its neutral syllable against its carrier, set beside the same measures in recorded words that end in a neutral syllable. The length is now also a check each frame must pass (4.5). A Mandarin speaker hears a sample, if one is at hand. | Use real two-syllable words of the tier as frames |
| The pitch bands tell the tones apart on single syllables | Fit on the labelled human syllables from both sides (4.5): the share that passes as labelled, and the share that passes as another tone | Refit; add a second measure such as slope |
| The pitch check is still useful inside phrases | On recorded words of two or more syllables: the share that passes as said, and the share that passes with one tone changed (4.5). Agreement with a Mandarin speaker on a sample of phrases, if one is at hand. | In phrases, treat it as a flag for review and not a gate |
| The recognisers hear correct short clips correctly | Pass rate on the human word recordings, which are known to be right | Lean on the forced choice; lower `heard_min_ms` |
| A keyword spotter can run a forced choice between close sounds | Scaffold: the share of recorded syllables whose own label wins | The aligner makes the choice, then a model scored directly, then nothing does (4.6) |
| The aligner chooses between a syllable and its near-misses when they are given as alternative pronunciations | The scaffold, on the recorded syllables. Its documentation says it does, with no score for the choice. | A model scored directly; then nothing does |
| A generator handed its sounds one by one gets the consonants and vowels of a short clip right as often as those of a long one | Its pass rate at open recognition on its longer clips; beside it, where some tool can make the forced choice, its pass rate on short ones. A Mandarin speaker samples the `tone_only` clips, if one is at hand. | That voice supplies no short clips. Another voice does, or their owners keep the `clip` gap. |
| Two recognisers passing a wrong clip is rare | The share of recorded words that pass against a reading with one syllable swapped (4.6). A Mandarin speaker samples approved clips, if one is at hand. | Require both to agree |
| The aligner installs and runs on this machine | Scaffold | Spans by lining up with a clip whose spans are known; failing that, clips with no spans of their own stay out |
| Each engine can be driven from pinyin syllables without its own reading of text, slows by the fraction `careful_rate` asks for, and says where its syllables fall | Scaffold, per engine: the adapter's mapping from syllables to the engine's tokens; the measured syllables per second at a rate of 0.8 against 1.0; and whether spans come back. For Kokoro's Mandarin model in its ONNX form all three are in doubt (section 5), so it is the first to be tried. | The aligner supplies the spans; an engine that cannot be given sounds directly is out by rule 1 of 4.9; one that cannot slow by a fraction has no careful pace and can only be an extra voice, by rule 2 |
| A first or lone syllable can be judged from its very start | Fit `judge_from_first` on the syllables recorded alone (4.5): the share of labelled fourth tones that pass, beside the share of first tones that fail on their range | Raise it, a little at a time |
| A neutral syllable in a good recording is no longer than `neutral_len_right` of the full syllable before it | That ratio in the recorded words that end in a neutral syllable (4.5), and in the frames that pass | Move `neutral_len_right`, for clips and for the learner alike (file 06) |
| The hold-out is large enough to prove a scorer on, tone by tone | The number of held-out recordings for each tone, in the report | Widen `holdout_digits` before any band is fitted. Afterwards it cannot be moved without fitting again. |
| The generated voice says single syllables well enough for every sound to have a second recording | Hands-on test 2: its pass rate on sounds said alone | A sound with a tone keeps one recording, and file 07's `sound_pick` stays practice for it |
| A rule-placed pause sounds natural | A Mandarin speaker hears a sample of careful phrases. No test without one is known, so until then this stays open. | No pauses, slower only; or pauses marked by hand |
| A pace of 0.8 is slow enough to help and not so slow as to distort | Measured syllables per second; the learner's first-try results by pace | Change `careful_rate`; it is one setting |
| Moving between paces by firmness does not leave the learner dependent on the careful pace | Share of items that reach natural and stay there | A third, middle pace; or natural after a fixed number of good answers |
| The human syllable set covers nearly all tier-1 sounds | `clips plan` | The generated voice fills the rest |
| An hour of clip review is tolerable | The learner's own experience of the first batch | Review a sample of each voice and trust the screens for the rest |
| A learner who knows no Mandarin can tell a damaged recording from a sound that is only new to them | The share of their rejections that fall in a group that stands out, and the share a second hearing takes back (4.7) | More opening examples. Failing that, rejections in a group that stands out are not applied, and its clips rest on the screens. |
| Web Audio in the web view starts a clip within `timing_tolerance` of the time asked | Record the output and compare, in the scaffold | Native playback |
| The audio output can be resumed without a click | Scaffold | Ask for one key press when the app opens |
| The app's own URL scheme can serve a whole audio file to the web view for decoding, with the header a fetch from the page's origin needs | Scaffold | Hand the bytes to the web view through a command |
| The collections' licences are as the mirrors state | Read each at fetch | Drop the collection; licences are recorded per clip |

## 8. Build steps and acceptance checks

1. **Voices and store.** A voice entry with an unknown licence is refused. A clip put in
   the store twice is stored once. The same file made for 他 and for 她 gives two rows
   with two IDs and one stored file, and a decision on one row leaves the other alone. A
   clip's ID is the `asset_id` file 01 would make for the same owner, role and file. A
   careful clip whose bytes are those of its natural clip is refused. The store's hash
   changes when the set of approved clips changes, and not otherwise: checking a clip
   again with the same result leaves it alone.
2. **Human syllables.** `clips ingest` yields one clip for each syllable of the set that
   is a built sound, tied to its `sound` node by its reading. Files whose label matches no
   built sound are listed, not used.
3. **Engine adapters.** For `ni2 hao3` each adapter returns a file and, where the engine
   gives them, two spans. A request that names characters is refused. An engine that
   fails to start does not stop another voice. Asked for a rate of 0.8, an adapter
   returns a clip with measurably fewer syllables a second than at 1.0; an engine for
   which it does not has no careful pace.
4. **Pitch check.**
   - The labelled human syllables pass at the reported rate, and that rate is in the
     report for each tone.
   - Each labelled syllable is also checked as each of the other three tones, and each
     recorded word with one tone changed. The share that wrongly passes is in the report
     for each pair of tones.
   - A first-tone clip given as a fourth tone fails. A clip of silence is `unsure`.
   - A third tone at the end of a clip passes when it does not begin above 3.0, goes low
     and stays low, with or without a rise after. One that only touches the bottom fails. Before another
     syllable it passes when low, or as a fuller dip. Before a pause inside a careful
     phrase it passes on either form.
   - A second tone that ends under 3.0 fails. So does a fourth tone whose peak comes in its
     second half.
   - A fall from 3.6 to 0.8 that stays at the bottom passes as a fourth tone and fails as
     a third, at the end of a clip and before another syllable alike.
   - A full third tone, dipping to 1.1 and rising to 3.6, passes as a third tone and
     fails as a second.
   - A value half-way between a voice's two ends, counted in semitones, is 2.5.
   - No contour passes as two tones. Taken as judged stretches on the scale: 3.0, 3.5,
     4.0 passes as a second tone and fails as a first. Before another syllable, 4.2,
     3.7, 3.2 passes as a fourth and fails as a first, and 4.7, 4.6, 2.2, 2.3, 3.4
     passes as a fourth and fails as a second.
   - A syllable that spends exactly `t3_low_share` of its judged stretch at or below 2.0
     fails as a second tone. A first tone with a range of exactly 1.0 fails.
   - A stretch that is half creak and then level at 3.6 fails as a first tone.
   - A fourth tone said alone that stands at 4.2 at its start and at 2.4 a quarter of
     the way through, and ends at 1.8, passes: it is judged from `judge_from_first`, with
     its peak at 4.2 and a fall of 2.4. A syllable that follows another in the same clip,
     with no pause between, is judged from `judge_from`.
   - Five tracked instants, three of them at or below 2.0, with five more thrown out,
     have a low share of 0.6. A fourth tone that falls from 4.4 to 2.9 and then creaks to
     its end passes: its end is taken as 2.0. A level 4.0 that ends in creak for a fifth
     of its length passes as a first tone and fails as a fourth. A held-out recording used as a clip does
     not move its voice's range.
   - A neutral syllable never fails on pitch. A frame whose neutral syllable is as long
     as its carrier fails, and one at 0.6 of it passes. In a clip of 妈妈的 the last
     syllable is measured against the first.
   - The report gives the number of held-out recordings for each tone, and no band or
     threshold was fitted on one of them.
   - The same clip checked twice gives the same result.
5. **Recognition check.** A clip of 你好 passes. The same clip checked against `ni2 lao3`
   fails. A single syllable, and a two-syllable clip shorter than `heard_min_ms`, are put
   to the forced choice, syllable by syllable, and not to open recognition. The report
   gives the share of recorded words that pass against a reading with one syllable
   swapped, and the share of recorded syllables whose own label wins the forced choice.
   `forced_choice_by` is set to the first tool for which the recorded syllables' own
   labels win at least `forced_choice_min` of the time. Set to `none`, a short clip has
   a `heard_check` of `not_run`; if it passes the pitch check and the screens it is
   approved as `tone_only` once heard through, and a longer clip still needs both checks. A generated voice whose longer clips pass open recognition less often
   than `tone_only_min` has no clip approved that way.
6. **Screens and processing.** A clipped file and one with its start cut off are rejected.
   Processing the same raw file twice gives the same bytes. After levelling, no clip
   exceeds the ceiling, and each voice measures within `level_tolerance` of the target
   unless the ceiling lowered its gain, which the report then states. A clip added after
   its voice's gain was fixed, and too loud for that gain, is rejected. A clip whose raw
   file opens with 200 ms of silence has every stored span 140 ms earlier than its engine
   gave it, `lead_ms` being 60.
7. **Review pages.**
   - While clips play, the learner's page shows nothing that says what a clip is: no
     character, no pinyin and no meaning. A clip heard through is `clean`; one rejected
     is `not_clean`.
   - Before the first clip of a voice the page plays the opening examples. Playing one
     saves no decision.
   - The last decision can be taken back. A later decision on a clip replaces the
     learner's earlier one. Each decision's `basis` says where it was taken: `review`,
     `second hearing` or `flag`.
   - With two renderings of one clip rejected, the next sitting plays both again before
     any new clip. With five of the eight clips that contain one syllable rejected, and
     one other rejection in two hundred clips, it does the same for those five. A decision
     taken at a second hearing does not count towards a group again.
   - The speaker's page shows what each check found, and lists `tone_only` clips first.
     No clip is approved without a `clean` decision. A clip that failed a check and was marked `pass` by a speaker
     appears on the learner's page, and is approved once heard through, with the
     speaker's name as `approved_by`.
8. **Frames.** Every neutral-tone sound has up to four frames with the tier's four
   carriers. No neutral syllable has a clip said alone. 吗 and 的 are ready with no clip of
   their own, once their sounds are. `audio_prompt` and `audio_model` return every usable
   frame of a neutral-tone sound: those whose carrier the learner has met, and the first
   frame where a one-syllable neutral word brings its carrier with it (4.2).
9. **The build hook.**
   - Only approved clips have `asset` rows, and none belongs to a voice marked `trial` or
     `retired`. Every row has a voice, a pace, spans, a licence and an attribution. Every voice with a clip in the build has a `voice` row with its range
     and its coverage.
   - No command sends the syllables of a clip to the web view.
   - A word with a careful clip has no `clip` gap, and one with only a natural clip has
     one.
   - Two builds from the same store give the same content version. Approving one more
     clip changes it.
   - The hook runs with no speech model installed.
10. **Careful phrases.** No pause stands before a neutral syllable, across a tone change,
    or with fewer than two syllables on either side of it. 你好吗 has none. The measured
    rate of careful clips is reported beside that of natural ones.
11. **Picking.**
    - A word not firm by ear plays careful in the introducing voice. Firm, it plays
      natural, and under `by_strength` another voice may take the turn.
    - A phrase plays natural only when its pattern and all its words are firm by ear. 不,
      a grammar word with clips of its own, plays natural once a pattern that uses it is
      firm by ear.
    - With the introducing voice lacking a careful clip that another voice has, the other
      voice's careful clip plays, not the introducing voice's natural one.
    - `audio.pace` overrides both ways, and everywhere: set to `natural`, a word plays
      natural at its introduction and in a cold check; set to `careful`, a firm word
      plays careful. Under `one`, no other voice plays while the
      introducing voice has a clip at the pace being played.
    - The same question ID gives the same clip on its first try, and on a later try
      unless its replays have already brought the careful one. With `audio.pace` at
      `follow`, a cold check plays careful.
    - A contrast partner such as 你好。, which has no pattern, plays careful until
      `listen` is firm on each of its words.
    - A voice with 94 percent coverage is not offered as an introducing voice.
12. **Replays.** The first replay is the same clip. The second, of a natural clip, is the
    careful clip in the same voice, and with `audio.replay_slows` off it is the same clip
    again. Each adds one to `replays`. The prompt lists three plays. The count is held in
    memory and read from no attempt: after the app is closed in the middle of a question,
    the question returns under a new ID with no replays behind it.
13. **Timing.** A clip's reported end is within `timing_tolerance` of its measured end.
    With the output suspended, the clip starts on the first key press.
14. **Choosing the voice.** `clips trial` reports a pass rate for each candidate, by kind
    of clip and by tone, and adds nothing to a build.

## 9. Carried forward

- **File 00**: the terms clip, voice, pace and frame; `data/clips/` in the storage layout;
  the prompt lists each clip played; media reaches the web view on the app's own URL
  scheme.
- **File 01**: the `voice` table and the clip fields of `asset.detail`; the `voices` and
  `frames` calls; which clips count for a `clip` gap; the new sources and the models used
  only for checking; `clips.tsv`. A clip's ID is made by file 01's rule for an asset ID,
  which takes in the owner. A contrast partner is a phrase and has clips. A flagged clip
  is found in `flags.tsv` by its clip ID, on a line that is resolved and never removed.
- **File 02**: a one-syllable neutral-tone word may bring the carrier of its frame. A
  question about a neutral-tone sound waits until a carrier of one of its frames is met.
- **File 04**: a neutral-tone sound is spelled from a frame.
- **File 06**: the pitch tracker and tone bands are shared, and are revised there on the
  learner's own voice. It reads each clip's spans and pitch curve, and each voice's range.
  The reference for a spoken answer is the clip the learner has just heard, at its pace.
  This file's forced choice is its `choose` (4.6).
  Repeating a neutral-tone sound means repeating a frame.
  No contour passes as two tones, in either file, and an edge belongs to one band. A
  syllable with nothing before it is judged from `judge_from_first`. A neutral syllable
  in a clip is held to file 06's `neutral_len_right`, against the nearest full syllable
  before it. The hold-out of 4.5 is what file 06 proves its scorer on.
- **File 07**, now written, settles: when a clip plays; the replay key, which is Space;
  that nothing on the screen shows the pace or that it changed; that an introduction
  plays the usable frames in turn and every other step plays one, with the carrier drawn
  in grey; the settings for pace, replays and
  voices; the credits screen; the control that flags a clip; and a stable ID for each
  moment outside a question at which a clip plays, made of what the moment belongs to (a
  loop and an item's place in it, a question, or a word in a spelling lesson) and the
  moment's name. In `picture_say` and `see_say` nothing is played, so no replay is
  offered there until the answer is in.
  - **One thing comes back from file 07.** A sound said alone has one recording here, so
    its `sound_pick` cannot yet be evidence for a sound with a tone: the tile that holds
    the answer would be the prompt's own recording. A second recording of each sound, by
    the generated voice, would change that. Hands-on test 2 is to show whether that voice
    says single syllables well enough (section 7). Until it does, 4.1 stands as it is.
  - What a question has played, and how often it was replayed, is held in memory while
    the run lasts. File 07 asks a question cut short by a restart afresh, under a new ID.
- **Hands-on test 2** now decides the generated voice by the rules of 4.9, fits the tone
  bands on the labelled recordings from both sides, and measures how often each check
  passes a wrong reading. It also picks the pair of trackers, and gives file 06 the width
  of the learner's scale. It keeps the hold-out out of every fit, fits `judge_from_first`
  on the syllables recorded alone, sets `neutral_len_right` from the recorded words that
  end in a neutral syllable, and shows whether the generated voice can give each sound a
  second recording. Playback timing is measured in the scaffold.
- **Tone Perfect** is released on request to its authors. A request would have to come
  from the learner. Nothing here depends on it.

## 10. Change log

- First draft, after three research passes and two rounds of questions.
- Corrected after an independent read of the draft:
  - A clip a Mandarin speaker passes now reaches the learner's page. As first written it
    could never be approved, because that page played only clips that had passed both
    checks.
  - The recognition check is toneless in its open form and takes tone into account in its
    forced choice, which is made syllable by syllable and also covers short clips of two
    syllables.
  - A human recording is matched to its owner by the dictionary reading its collection
    gives, then held to the reading as said. Matching on the reading as said would have
    missed every word with a tone change.
  - What plays when a clip is missing is stated, pace before voice. A grammar word with
    clips of its own, and a phrase with no pattern, have a pace rule.
  - A neutral-tone sound brought by a longer word is first heard in that word. A carrier
    is brought only with a one-syllable neutral word, and carriers are chosen among sounds
    that have a clip.
  - The store's hash covers approved clips only. A voice's pitch range is fixed with its
    gain. Coverage is counted over every tier in the build.
  - Two more settings are named. The system voice is set aside for one reason only. The
    fallback for serving media no longer hands the web view a file path.
- After the learner asked how much Mandarin the clip review needs:
  - It needs none, and the page now says what it does ask. Damage is something added to a
    voice or missing from it, judged against that voice's other clips. The first wording
    listed a buzz as damage, which several ordinary syllables are.
  - Each voice opens with examples of four ordinary sounds that a new ear takes for
    faults. A decision can be taken back. Where rejections gather on one thing said, one
    syllable or one tone, those clips are heard again together.
  - Both checks are measured on the human recordings from both sides, with the right
    reading and with a wrong one, so their reliability does not wait for a Mandarin
    speaker. Tone bands fitted only to pass what is right could have been made as wide as
    wished.
  - A sound whose human recording fails a check or is rejected is supplied by the
    generated voice, as a sound the set lacks already was.
- After a second independent read, of files 00 to 05 together:
  - The failure table still matched human recordings by the reading as said. It now
    matches by written form and dictionary reading, as 4.3 does.
  - A missing natural clip follows the order of 4.10, which tries another voice at the
    natural pace before the careful clip.
  - A later try of a question may start from the careful clip, so the clip chosen depends
    on the replays already made, and `audio_prompt` is asked at each try. The careful
    clip is fetched with the natural one.
  - `one` keeps the introducing voice while it has a clip at the pace being played. A
    sitting of the review page has one stated order. Playback timing is measured in the
    scaffold only.
  - A voice has a name. `retired` is defined. A speaker's decision carries their name. A
    clip too loud for its voice's fixed gain is refused. `meanings` and `dependents` are
    added to the graph calls.
  - An attempt's prompt writes out the voice and pace of each clip beside its asset ID.
    Two passages had said so and two had said they follow from the asset, which fails
    once a later build replaces the clip or retires its voice.
  - A build takes clips from active voices only, and readiness counts those alone. A
    replay made after an answer is submitted plays and counts towards nothing. The
    decision on voice variety no longer says "never".
  - A question about a neutral-tone sound waits for a met carrier, and that rule is
    carried to file 02.
- After the learner's answers to the last two questions of the round:
  - Every clip is heard once before it is used, as drafted.
  - Nothing waits for a Mandarin speaker. The forced choice on short clips has an order
    of tools to try. If none works, a short clip passes on the pitch check and the
    screens alone, is approved as `tone_only` and is counted apart, as long as its source
    can be trusted for its consonants and vowels: a person's label, or a generated voice
    whose longer clips pass open recognition. This is the one exception to both checks
    having to pass.
- After file 06 and its research:
  - Three additions to the tone bands, so that one tone does not pass as another: where a
    second tone ends and turns, how long a third stays low, and where a fourth peaks. The
    table is now shared with file 06.
  - The trackers are picked by test. The one benchmark found ranks pYIN last, so it is no
    longer assumed.
  - The forced choice is reworded. Used through its toolkit, the keyword spotter names a
    winner and gives no score, and so does the aligner. The margin applies only where a
    tool gives scores.
  - Each voice's median pitch is kept beside its range, and the report gives how far the
    range reaches each side of it. The pipeline reaches the shared tracking code through
    the speech service, which runs on an older Python.
- After an independent read of file 06 against this one:
  - The forced choice is file 06's `choose`, and `forced_choice_by` names the tool inside
    it: the spotter, the aligner, a model scored directly, or none. The third was called
    file 06's scorer, which made `choose` both the whole and one of its parts.
  - The acceptance check for the third tone follows the bands: low and staying low
    passes, with or without a rise. It had still required a dip. Checks added for the
    other two additions.
  - `clips check` and the list of what this module calls name the speech service, and
    its failure to start has a row.
- After that reader's confirming pass and an outside audit
  ([05-06-consistency-check.md](archived-checks/05-06-consistency-check.md)):
  - A full third tone passed the band for a second tone, because both rise at the end.
    A second tone may now not stay low and a third must. A third tone before another
    syllable may not start high, so a steep fourth does not pass as one.
  - The scale is stated to count in semitones, and "middle value" to be the median.
  - Spans are counted on the processed file. Trimming the front had left an engine's
    spans late by whatever was trimmed.
  - An engine that reports no spans needs the aligner for every word and phrase. The
    aligner's row and its fallback said only human recordings did.
  - A replay during a spoken answer closes the microphone first.
  - `audio_prompt` returns frames for a one-syllable word in the neutral tone, as 4.2
    already said it borrows them. Each voice's median reaches the build. Media addresses
    take one form, and the answer carries the header a fetch needs.
  - A clip flagged in a lesson is queued in `flags.tsv` (file 01) and stays approved
    until someone decides.
- After the audit's follow-up points (its section 3.2): a third tone said alone or at the
  end may not be above 3.0 in its first half. Without that, a fourth tone, which reaches
  the bottom and stays there, passed as a third, and through the allowance for a fuller
  dip it passed before another syllable too. The summary of the added conditions uses the
  table's own wording, and the acceptance check for a third tone at the end of a clip no
  longer passes one that begins high.
- After file 07, and two independent reads of it: section 9 records what that file
  settled for this one. `audio_model` returns frames for a neutral-tone sound, as
  `audio_prompt` does, since an introduction plays them. Clips are fetched ahead step by
  step, not only when a loop starts, since a review batch and a follow-up are not known
  then. Where a spoken question plays no clip, the clip its answer is compared with is
  the one `audio_model` would play to correct it, as file 06 lays down.
- After the outside check of files 01 to 07, so far as it bears on the lesson engine:
  `audio_model` can be asked for a clip other than a named one. That check's other points
  on this file are not yet taken up.
- After a confirming read of file 07: `audio_replay` says what it returns for frames; the
  note on fetching ahead and on the ID of a moment match file 07.
- After the second outside check of files 01 to 07, and a last read of file 07's rework:
  - **No contour passes as two tones.** The check found three that did: 3.0, 3.5, 4.0 as
    a first tone and a second; 4.2, 3.7, 3.2, before another syllable, as a first and a
    fourth; and 4.7, 4.6, 2.2, 2.3, 3.4 as a second and a fourth. A first tone's range is
    now under 1.0, a second tone ends less than 1.0 below its highest point, a fourth
    tone's fall is measured from its peak to its end, and an edge belongs to one band.
    Going through every pair turned up one more, a creaky third tone that passed as a
    first, and creak now counts as low time. 4.5 lists what keeps each pair apart.
  - **A syllable with nothing before it is judged from its start**, by
    `judge_from_first`. The cut made for the pull of the tone before took the peak off a
    brisk fourth tone said alone.
  - **A neutral syllable in a clip is judged on its length**, by file 06's limit and
    against the nearest full syllable before it. A clip could pass whose neutral syllable
    was longer than a learner copying it would be allowed.
  - **A hold-out.** Part of the labelled recordings is kept out of every fit, so that
    file 06 can prove its scorer on recordings the bands were not fitted to and the pitch
    check did not sift.
  - **A clip's ID takes in its owner**, by file 01's rule, so that one recording can
    serve two owners as two rows. A careful clip identical to its natural one is refused.
  - **`audio.pace` comes before the rule for a cold check**, and holds at an introduction
    too. The text had left that open.
  - **Replay counts are held in memory.** The text said they could be rebuilt from the
    record, which this module does not read.
  - Frames play in turn in an introduction only, and one plays anywhere else. Section 9
    records what file 07 handed back about `sound_pick`. Tier 1 has 498 words. A contrast
    partner is a phrase and has clips. A flag's line in `flags.tsv` is resolved, not
    removed. Whether an engine slows by a fraction is a scaffold check.
- After an independent read of that round: an instant the trackers threw out is no part
  of any share; a stretch that ends in creak after it has already fallen ends at 2.0
  or lower; a held-out recording
  is kept out of its voice's range, and nothing is tuned on the hold-out; all frames
  play in turn only in the `sound` step of an introduction.
- After a further outside review: the store's hash is said to cover a clip's spans and
  the other fields a scorer reads, so that a correction to them unsettles the proof.
- Consolidation, 5 December 2026: a frame needs no second voice to be scored. File 06
  now has one proof for every spoken answer of more than one syllable (its 4.13).
