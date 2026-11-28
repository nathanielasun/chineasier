# 00 Shared contracts

Names and formats that more than one module depends on. They are defined here and only here.
A module file may narrow a contract (add columns, add an exercise type) but may not rename or
redefine anything below. Changes to this file are listed in the change log at the end.

## 1. Terms

| Term | Meaning |
|---|---|
| Node | One learnable or organising item in the knowledge graph. Has a kind and an ID. |
| Edge | A typed, directed link between two nodes. |
| Skill | One direction of knowing a node, such as hearing it and knowing what it means. |
| Memory state | What the learner model holds for one node and one skill. |
| Attempt | One answer by the user to one exercise. |
| Capture | The raw recording of an attempt: a stroke trace or an audio file. |
| Scorer | Code that turns a capture or response into a score. |
| Confidence | Predicted chance, right now, that the user would get a node and skill right. |
| Frontier | Nodes the user has not learned whose building blocks they already know. |
| Content version | Identifier of one build of the content database and media. |
| Tier | A numbered slice of content. Tier 1 is the first slice built and taught. |
| Ready | A node has everything needed to teach it. Only ready nodes are offered for study (file 01). |
| Building block | A character or part that is in the build only because a syllabus character is built from it. |
| Profile | One learner's complete state, held in one self-contained folder. |
| Calibration | A measurement of one learner's voice range, used to score tone. |

## 2. Nodes

### 2.1 Kinds

| Kind | What it is | Example |
|---|---|---|
| `char` | A written character that stands alone in modern use. Form only: strokes and parts. | `char:好` |
| `comp` | A written part that appears only inside characters. | `comp:氵` |
| `word` | A unit of sound and meaning, written with one or more characters. | `word:你好:ni3hao3` |
| `concept` | A meaning, independent of any word. Carries the pictures. | `concept:c000017` |
| `domain` | A subject area that groups concepts. | `domain:food` |
| `pattern` | A grammar pattern. Reserved; not built in the first version. | `pattern:…` |

Form and sound are deliberately separate. `char:好` is the shape. `word:好:hao3` is the
spoken word "good" that happens to be written with that one shape. This keeps characters with
several readings simple: `char:长` is one shape used by two words, `word:长:chang2` (long)
and `word:长:zhang3` (to grow). The map may draw a character and its one-character word as a
single item; that is a display choice for file 08.

### 2.2 ID grammar

An ID is `kind:key`, UTF-8, normalised to NFC.

| Kind | Key | Notes |
|---|---|---|
| `char` | The character itself (simplified form) | One codepoint. |
| `comp` | The part itself if Unicode encodes it, otherwise a registry code such as `x0042` | Where one shape has a radical-block codepoint and an ordinary one, the ordinary one is used. |
| `word` | `written:reading` | Reading is the dictionary (citation) reading: lowercase pinyin, tone digits 1 to 5 (5 is neutral), `v` for ü, no spaces. |
| `concept` | Registry code such as `c000017` | Opaque. Links to outside identifiers live in the content database. |
| `domain` | Lowercase ASCII slug, dots for nesting | `domain:physics.plasma` |
| `pattern` | Lowercase ASCII slug | Reserved. |

Rules:

- An ID, once published in any content version, is never reused for a different thing and
  never renumbered. A removed node's ID is retired.
- Registry codes (`comp` without a codepoint, every `concept`) are issued by a registry file
  that is kept in git, so rebuilding content on another machine issues the same IDs.
- The reading inside a `word` ID is an internal key. It is never shown to the user before the
  pinyin unit unlocks.
- Tone changes that happen in connected speech are not part of the ID. `word:你好:ni3hao3`
  keeps both third tones in its ID even though the first is spoken as a second tone.

## 3. Edges

Edges point from the whole to the part, from the sign to the meaning, and from the specific
to the general.

| Edge | From → to | Meaning |
|---|---|---|
| `built_from` | `char` → `char` or `comp` | The character contains this part. Ordered. |
| `form_of` | `comp` → `char` | The part is a reduced form of this character (氵 of 水). |
| `variant_of` | `char` → `char` | Traditional or alternate form of a simplified character. |
| `spelled_with` | `word` → `char` | The word is written with this character. Ordered. |
| `means` | `word`, `char` or `comp` → `concept` | The word expresses the concept. From a character or part, it is the meaning that piece hints at inside other characters. |
| `kind_of` | `concept` → `concept` | Dog is a kind of animal. |
| `near` | `concept` ↔ `concept` | Close in meaning. Symmetric, weighted. |
| `in_domain` | `concept` → `domain` | The concept belongs to the subject area. |
| `sub_domain` | `domain` → `domain` | Nesting of subject areas. |

A part that carries a character's sound is a `built_from` edge with its role set to sound,
not a separate edge type. Edge attributes (order, role, weight) are defined in file 01.

**Prerequisites** are not stored. They are `built_from` and `spelled_with` read from whole to
part: a word needs its characters, a character needs its parts. These edges state structure.
How strictly a part must be known before the whole is studied is the learner model's rule
(file 02).

## 4. Skills

Six skills, with these exact names everywhere (database, Rust, TypeScript, Python).

| Skill | Given | The user produces |
|---|---|---|
| `listen` | The sound | The meaning (chooses the picture) |
| `read` | The written form | The meaning |
| `read_aloud` | The written form | The sound (speaks) |
| `speak` | The meaning (a picture) | The sound (speaks) |
| `write` | The meaning or the sound | The written form, by hand |
| `assemble` | The meaning or the sound | The written form, from parts |

Which skills are tracked for which kind of node:

| Kind | Tracked skills |
|---|---|
| `word` | `listen`, `read`, `read_aloud`, `speak`, `write` |
| `char` | `write`; `assemble` when it splits fully into parts; `read` when it carries a hint and has no one-character word |
| `comp` | `write` when it can be written alone; `read` when it carries a hint |
| `concept`, `domain`, `pattern` | None. Their confidence is rolled up from the nodes beneath them. |

The principle: form skills live on the character, meaning and sound skills live on the word.
Two cases follow from it, so that one piece of knowledge is never tracked twice:

- `write` on a word means recalling which characters spell it. The quality of each
  character's strokes is credited to that character's own `write`. For a word of one
  character the two are the same knowledge, so only the character's `write` is tracked.
- `read` on a character or part means seeing it and knowing the meaning it hints at. When
  the character has a one-character word in the build, that is the word's `read`, and the
  character's is not tracked.

File 01 states which of these conditions hold for each node.

## 5. Scores and grades

- A **score** is a number from 0 to 1 produced by a scorer. 1 is a perfect answer. A scorer
  may also return part scores (per character, per stroke, per syllable).
- A **grade** is one of `again`, `hard`, `good`, `easy`. `again` means the user did not know
  it; the other three mean they did, with decreasing effort.
- Scorers produce scores. The lesson engine turns a score, the response time and any hints
  used into a grade (rules in file 07). The learner model consumes grades (file 02).

**Scoring rule.** Every scorer is a pure function of the capture or response, the expected
answer, the scorer's version and, for speech, the learner's calibration in force at the time.
Given the same inputs it returns the same result. Any saved attempt can therefore be scored
again later by a newer scorer.

### 5.1 Handwriting as evidence

A handwritten answer says much more than right or wrong, and the learner model uses all of
it as evidence of confidence. The handwriting scorer's `detail` therefore has a fixed outline
(exact fields in file 03):

- **Per character:** the score, strokes expected and strokes written, the time from prompt
  to first contact, and the total time.
- **Per part:** a score for each part of the character, keyed by the part's path in file 01.
  This is what lets one handwritten character credit or debit each of its parts separately,
  as attempt parts.
- **Per stroke:** which reference stroke it matched, whether its order and direction were
  right, a shape score, and the pause before it.

A long pause before the first stroke, a wrong stroke order, and a weak part are different
kinds of evidence. How each moves confidence, and whether writing a character from memory
also counts toward recognising it, is decided in file 02.

## 6. Attempt record

One row per answer, written once and never changed.

| Field | Type | Meaning |
|---|---|---|
| `attempt_id` | text | Time-sortable unique ID (UUID version 7). |
| `session_id` | text | The study session it belongs to. |
| `started_at` | integer | When the prompt was shown. UTC milliseconds since 1970. |
| `answered_at` | integer | When the answer was complete. |
| `node_id` | text | The node being tested. |
| `skill` | text | One of the six skills. |
| `exercise` | text | Exercise type, from the catalogue in file 07. |
| `prompt` | JSON | Exactly what was shown or played: clips, voices, images, choices offered. |
| `response` | JSON or null | The answer when it is not a capture: option chosen, parts placed. |
| `capture_kind` | text or null | `strokes`, `audio`, or null. |
| `capture_path` | text or null | Path of the capture file, relative to the captures folder. |
| `hints` | integer | Count of helps used: audio replays, outlines shown. |
| `score` | real or null | Null when no scorer could run. |
| `grade` | text or null | Null when unscored. |
| `scorer` | text or null | Name of the scorer. |
| `scorer_version` | text or null | Its version. |
| `detail` | JSON or null | The scorer's full output. |
| `content_version` | text | The content build in use. |
| `calibration_id` | text or null | The voice calibration in force, for spoken attempts. |

No record carries a profile ID. A record belongs to the profile whose folder it sits in
(section 8.1).

Three companion records:

- **Attempt parts.** `attempt_id`, `node_id`, `skill`, `score`. Credit to nodes other than the
  target: each character when a word was handwritten, and each part of a character.
- **Rescores.** `attempt_id`, `scorer`, `scorer_version`, `score`, `detail`, `scored_at`.
  Appended when an old attempt is scored again. The original row stays as it was.
- **Calibrations.** `calibration_id`, `measured_at`, the input device, and the measured voice
  range (fields in file 06). A new row each time the learner recalibrates; never edited.

## 7. Captures

Captures are saved before scoring, unprocessed, and kept whether or not scoring succeeds.

### 7.1 Stroke trace

File `{attempt_id}.strokes.json`:

```json
{
  "format": 1,
  "device": { "kind": "trackpad", "source": "appkit-touch", "width_mm": 120.0, "height_mm": 81.0 },
  "strokes": [
    { "points": [[0.412, 0.233, 0, 0.31], [0.415, 0.241, 8, 0.36]] }
  ]
}
```

- A point is `[x, y, t, force]`.
- `x` and `y` run from 0 to 1 across the pad, origin at the top left, `y` increasing
  downward. The two axes are normalised separately, so the device size is recorded to recover
  true proportions.
- `t` is milliseconds since the first contact of the attempt.
- `force` runs from 0 to 1, or is null if the device does not report it.
- One stroke is one continuous contact. Points are stored at the rate the device delivers
  them, with no smoothing or resampling.

### 7.2 Audio

File `{attempt_id}.flac`: one channel, lossless, at the microphone's own sample rate, with no
noise reduction or automatic gain applied. Scorers resample as they need.

### 7.3 Reference coordinates

Reference strokes in the content database use the same convention as traces: 0 to 1, top-left
origin, `y` down, inside the character's square box. The pipeline converts source data to this
form once (file 01).

## 8. Storage

Development (inside the repo, ignored by git):

```
data/sources/        downloaded datasets, untouched
data/build/          content.db and media/, one content version
```

Installed app (the system's per-app data folder):

```
content/content.db          read-only; replaced whole when content is rebuilt
content/media/              audio clips and images
profiles/{profile_id}/
    profile.json            identity: ID, name, kind, dates, origin
    user.db                 memory states, attempts, calibrations, preferences
    captures/               stroke traces and recordings, in year/month folders
settings.json               this installation: devices, window, last active profile
```

Rules:

- `profiles/` is everything worth backing up. `content/` can be deleted and rebuilt.
- `content.db` records its content version, schema version and the version of each source
  dataset. It is rebuilt, never migrated.
- `user.db` has a schema version and moves forward by migrations. It refers to nodes by ID
  only, never by row number in `content.db`.
- Media files are found through an asset table in `content.db` that maps a node to its files.
  No code builds a file path from a node ID.

### 8.1 Profiles

A profile is one learner's complete state in one folder. Nothing outside the folder belongs to
that learner, and nothing inside it refers to another profile. The schema inside `user.db` is
the same as it would be for a single-user program; only the Rust core knows that more than one
profile can exist.

| Belongs to the profile | Belongs to the installation |
|---|---|
| Attempts and captures | Content database and media |
| Memory states | Microphone and trackpad selection |
| Voice calibrations | Window layout |
| Chosen branches and domains, unlocked units | Which profile was last active |
| Lesson preferences | |

`profile.json` holds `format`, `profile_id`, `name`, `kind`, `created_at`, `archived_at` and
`copied_from`. The `profile_id` is a UUID version 7 and is the folder name; the display name
can change freely.

| Kind | Meaning |
|---|---|
| `learner` | A person's real progress. |
| `guest` | A temporary learner. The folder is removed when the guest session ends. |
| `simulated` | Attempts generated by test tooling to exercise the learner model. No captures. |

Rules:

- Every profile operation acts on a whole folder: create, switch, duplicate (copy under a new
  ID with `copied_from` set), archive (kept but hidden), export to one file, import, delete.
- There is no erase-in-place. Starting over means archiving the profile and creating a new
  one. Delete is a separate action that needs explicit confirmation.
- One profile is active at a time.
- A profile's lasting record is its attempts, captures, calibrations and preferences. Memory
  states are derived from that record and can be rebuilt by replaying it (file 02).
- Profiles are not merged. A duplicate and its original diverge from the moment of copying.
- Profiles are a separation of learning state, not a security boundary. Anyone using the same
  system account can read every profile.

## 9. Process boundaries

| Boundary | Mechanism | Rules |
|---|---|---|
| UI ↔ Rust core | Tauri commands (ask and answer) and events (pushed updates) | Commands are named `module_verb`, events `module:event`. Types are defined once in Rust and generated for the UI. |
| Rust core ↔ speech service | A child process started by the Rust core; one JSON message per line on standard input and output | Audio is passed by file path. Logs go to standard error. The service reports its scorer names and versions on start. |
| Pipeline → app | Files only | The app never runs pipeline code and never writes inside `content/`. |

Ownership:

- The Rust core is the only writer of anything under `profiles/`.
- The Rust core holds exactly one active profile. Every command acts on it; only `profile_*`
  commands list, create or change profiles.
- The UI never opens a database or a media file directly; it asks the Rust core.
- The speech service holds no state between requests beyond loaded models. It knows nothing
  about profiles: the calibration values it needs arrive inside each request.

Errors crossing any boundary have the shape `{ code, message, detail }`, where `code` is a
stable string of the form `module.reason`.

## 10. Versions

| Thing | Form | Bumped when |
|---|---|---|
| Content version | Short hash of the build's inputs | Any change to sources, registries, curation or pipeline. The same inputs give the same version. |
| `content.db` schema | Integer | Any table or column change. |
| `user.db` schema | Integer | Any change; each comes with a migration. |
| Scorer version | `major.minor` | Any change that could alter a score for the same input. |
| Capture format | Integer in the file | Any change to the file layout. |

## 11. Text, time and units

- Text is UTF-8 in NFC. Characters are compared by codepoint.
- Readings stored as data fields use the same notation as IDs but with a space between
  syllables: `ni3 hao3`.
- Times are UTC milliseconds since 1970, stored as integers. Durations are milliseconds.
- Lengths on the device are millimetres. Positions on the pad are 0 to 1.

## 12. The shared example

Every module file traces this example through its own design.

```
char:好 ─built_from→ char:女   (first part)
        ─built_from→ char:子   (second part)
char:你 ─built_from→ comp:亻   (first part)
        ─built_from→ char:尔   (second part, a building block)
comp:亻 ─form_of→ char:人

word:好:hao3      ─spelled_with→ char:好            ─means→ concept (good)
word:你好:ni3hao3 ─spelled_with→ char:你, char:好   ─means→ concept (greeting)

char:女 hints at concept (woman)
char:子 hints at concept (child)
```

女 and 子 get their meaning through a one-character word where the build has one, and
otherwise through a hint on the character itself.

A user hears a clip of 你好 and handwrites both characters. That is one attempt on
`word:你好:ni3hao3` for the skill `write`, with one stroke trace, and two attempt parts: one
crediting `write` on `char:你` and one crediting `write` on `char:好`.

## 13. Change log

- First draft. Compared with the overview, media is now addressed through an asset table
  rather than by folders named after node IDs, because node IDs contain characters that are
  awkward in file names.
- Terms "tier" and "ready" added, defined by file 01 and used by files 02, 07 and 08.
- After the review of file 01: `means` may start from a character; `read` is tracked on a
  character or part only when it carries a hint, and `write` on a part only when it can be
  written alone; prerequisites are stated to be structure, not a teaching order; the content
  version became a hash of the inputs; the shared example no longer assumes one-character
  words for 女 and 子 and now shows 你's parts.
- Handwriting analysis recorded as evidence for confidence (section 5.1), with attempt parts
  extended to the parts of a character.
- Learner profiles added. The single `user/` folder became `profiles/{profile_id}/`, each a
  self-contained copy of the single-user layout (section 8.1). Voice calibration became a
  recorded input to scoring, with `calibration_id` on the attempt record, so that spoken
  attempts stay re-scorable and one person's voice range is never applied to another's.
