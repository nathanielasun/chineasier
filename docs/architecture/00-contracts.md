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
| Skill family | Reading, writing or oral: the three groups of skills the map can show separately. |
| Memory | The chance, right now, that the learner would get a node and skill right. Fades with time. |
| Fluency | How fast and cleanly the learner produces a right answer. Fades with disuse and has no finish line. |
| Confidence | Memory and fluency combined into the one value the map shows. |
| Question | One prompt put to the learner. It allows up to three tries. |
| Attempt | One try at one question. |
| Capture | The raw recording of an attempt: a stroke trace or an audio file. |
| Scorer | Code that turns a capture or response into a score. |
| Direct evidence | An answer to a question about the node itself. |
| Indirect evidence | Evidence about a node drawn from an answer about a different node or skill. Weaker, and kept separate. |
| Guess chance | The chance of getting an exercise right without knowing the answer. Declared per exercise type. |
| Session | One sitting. A new one starts after a break, whether or not the program was closed in between (file 02). |
| Met | A node the learner has been taught, or has proved without being taught. A fact about the node, not about any one skill (file 02). |
| Proved | A node and skill whose current run of correct answers could not all be guesses: their combined guess chance is below one percent. A word's spoken skills need one thing more (section 5.4). |
| Known | A node and skill proved by a run of correct answers that reached across two sessions. Earned once and kept. |
| Firm | Proved, and confident right now. What the program consults before building on an item. Fades as memory and fluency fade. |
| Unsettled | A met node with a practised skill that is not firm. A skill that is only waiting for proof is not counted while its memory holds (file 02). |
| Cold check | A question about a node the learner has not been taught, to find out whether they know it already. |
| Loop | A short lesson of about ten minutes: a few related items introduced, and each then asked about several times (file 07). |
| Item | One word or one pattern taught in a loop, together with whatever it brings: the characters, parts and sounds it needs that the learner has not met. A word that can only be heard in a frame may also bring the frame's first syllable (file 05). |
| Shape only | A character or part with no sound and no meaning to prompt it. Introduced inside the character that contains it and never asked on its own. |
| One-off piece | A piece of a character that no other character of the tier shares and that is not a syllabus character itself. Not a node: it comes with its character, costs nothing and is tracked nowhere (file 01). |
| Frontier | The unmet words and patterns closest to what the learner has met: those that would bring the fewest unfamiliar elements (file 02). |
| Phrase | A short piece of Mandarin used as practice material. Not a node; it has no memory of its own. |
| Clip | One reference recording of a sound, a word or a phrase, made or collected ahead of time and checked before use (file 05). |
| Voice | One speaker, human or generated, with a stable ID. Every clip belongs to one voice. |
| Pace (of a clip) | How fast a clip is spoken: `careful`, `natural`, or `single` for a sound said alone and for a frame, which are recorded at one pace. Not the learner's own fluent pace, which is file 02's. |
| Frame (for a neutral tone) | A two-syllable clip that carries a neutral-tone syllable after a syllable in one of the four tones. A neutral-tone syllable is never played alone. Not the fitted frame of a handwritten character, which is file 03's. |
| Content version | Identifier of one build of the content database and media. |
| Tier | A numbered slice of content. Tier 1 is the first slice built and taught. |
| Ready | A node has everything needed to teach it. Only ready nodes are offered by the program (file 01). |
| Building block | A character or part that is in the build only because a syllabus character is built from it. |
| Profile | One learner's complete state, held in one self-contained folder. |
| Calibration | A measurement of the middle of one learner's voice, which fixes the scale their tones are judged on (file 06). |

## 2. Nodes

### 2.1 Kinds

| Kind | What it is | Example |
|---|---|---|
| `char` | A written character that stands alone in modern use. Form only: strokes and parts. | `char:好` |
| `comp` | A written part that appears only inside characters. | `comp:氵` |
| `word` | A unit of sound and meaning, written with one or more characters. | `word:你好:ni3hao3` |
| `sound` | One spoken syllable with its tone. | `sound:hao3` |
| `concept` | A meaning, independent of any word. Carries the pictures. | `concept:c000017` |
| `pattern` | A grammar pattern, such as a question formed with 吗. | `pattern:g0012` |
| `domain` | A subject area that groups concepts. | `domain:food` |

Form and sound are deliberately separate. `char:好` is the shape. `word:好:hao3` is the
spoken word "good" that happens to be written with that one shape. This keeps characters with
several readings simple: `char:长` is one shape used by two words, `word:长:chang2` (long)
and `word:长:zhang3` (to grow). The map may draw a character and its one-character word as a
single item; that is a display choice for file 08.

Phrases are not nodes. A phrase is material that exercises the words and the pattern inside
it; the learner is meant to learn the pattern, not the sentence. Phrases have IDs of the form
`phrase:p000123` so that attempts can name the one that was shown.

A piece of a character that is not a node (file 01's one-off pieces) has no ID of these
kinds. Where a record has to name one, it is written `piece:你:1`: the character, then
the piece's path in it. That is a label inside a record. It is never a node, and nothing
is tracked for it.

### 2.2 ID grammar

An ID is `kind:key`, UTF-8, normalised to NFC.

| Kind | Key | Notes |
|---|---|---|
| `char` | The character itself (simplified form) | One codepoint. |
| `comp` | The part itself if Unicode encodes it, otherwise a registry code such as `x0042` | Where one shape has a radical-block codepoint and an ordinary one, the ordinary one is used. File 01 section 4.3 says how sameness of shape is settled; Unicode's table of equivalents is not taken as it stands. |
| `word` | `written:reading` | Reading is the dictionary (citation) reading: lowercase pinyin, tone digits 1 to 5 (5 is neutral), no spaces. `v` stands for ü only where the dots are written (`nv3`, `lv4`); after `j`, `q`, `x`, `y` the letter is `u`. |
| `sound` | One syllable in the same notation | `sound:nv3`, `sound:de5`. A syllable with the `r` ending is one sound: `sound:nar3`. |
| `concept` | Registry code such as `c000017` | Opaque. Links to outside identifiers live in the content database. |
| `pattern` | Registry code such as `g0012` | Opaque. The syllabus number it came from lives in the content database. |
| `domain` | Lowercase ASCII slug, dots for nesting | `domain:physics.plasma` |

Rules:

- An ID, once published in any content version, is never reused for a different thing and
  never renumbered. A removed node's ID is retired.
- Registry codes are issued by registry files kept in git, so rebuilding content on another
  machine uses the same IDs.
- Readings inside IDs are internal keys. They are never shown unless the learner has turned
  the pinyin tool on, and then only for a word they already know well by ear, or for a
  grammar word once they know a pattern that uses it well by ear (file 04). Until then a
  sound is presented by its audio and pitch shape, never by its spelling.
- Tone changes that happen in connected speech are not part of an ID. `word:你好:ni3hao3`
  keeps both third tones in its ID even though the first is spoken as a second tone.

## 3. Edges

Edges point from the whole to the part, from the sign to the meaning, and from the specific
to the general.

| Edge | From → to | Meaning |
|---|---|---|
| `built_from` | `char` → `char` or `comp` | The character contains this part. Ordered. |
| `form_of` | `comp` → `char` | The part is a reduced form of this character (氵 of 水). Not built for a shape that is the reduced form of two characters, such as 阝: file 01 keeps both as data. |
| `variant_of` | `char` → `char` | Traditional or alternate form of a simplified character. |
| `spelled_with` | `word` → `char` | The word is written with this character. Ordered. |
| `said_with` | `word` → `sound` | The word is said with this syllable, as actually spoken after any tone change. Ordered. |
| `uses` | `pattern` → `word` | The pattern turns on this word. It may be a grammar word (吗, 的, 了) or an ordinary one (是, 想); the edge does not decide which. |
| `means` | `word`, `char` or `comp` → `concept` | The word expresses the concept. From a character or part, it is the meaning that piece hints at inside other characters. |
| `kind_of` | `concept` → `concept` | Dog is a kind of animal. |
| `near` | `concept` ↔ `concept` | Close in meaning. Symmetric, weighted. |
| `in_domain` | `concept` → `domain` | The concept belongs to the subject area. |
| `sub_domain` | `domain` → `domain` | Nesting of subject areas. |

A part that carries a character's sound is a `built_from` edge with its role set to sound,
not a separate edge type. Edge attributes (order, role, weight) are defined in file 01.

**What a node needs.** `built_from`, `spelled_with`, `said_with` and `uses` say that one
node contains another. `form_of` says that a reduced part is understood through its full
character. A node **needs** every node it reaches through these five edges, directly or
through other nodes. Every module that asks what a node needs, or what needs it, uses
exactly this relation, through file 01's `prerequisites` and `dependents`. The edges serve
two purposes:

- **Prerequisites.** A word needs its characters and the sounds it is actually said with, a
  character needs its parts, a reduced part needs its full character, a pattern needs its
  words. These edges state structure. They do not lock anything: the learner may attempt any
  node, and how the relation shapes what the program proposes is the learner model's rule
  (file 02).
- **Indirect evidence.** An answer about a whole says something about its parts, and the
  reverse (section 5.5). Evidence follows the four containment edges only, never `form_of`:
  writing 亻 well says little about writing 人. It is the one walk that does not use the
  needs relation, and it goes through file 01's containment calls instead.

## 4. Skills

Seven skills, with these exact names everywhere (database, Rust, TypeScript, Python). Six
describe knowing Mandarin. The seventh, `spell`, is a tool skill for pinyin.

| Skill | Given | The learner produces |
|---|---|---|
| `listen` | The sound | The meaning, or for a `sound` node, which sound it is |
| `read` | The written form | The meaning |
| `read_aloud` | The written form | The sound (speaks) |
| `speak` | The meaning, or a sound to repeat | The sound (speaks) |
| `write` | The meaning or the sound | The written form, by hand |
| `assemble` | The meaning or the sound | The written form, from parts |
| `spell` | A sound | Its pinyin spelling, typed with its tone |

Which skills are tracked for which kind of node:

| Kind | Tracked skills |
|---|---|
| `word` | `listen`, `read`, `read_aloud`, `speak`, and `write` when it has more than one character. A grammar word: `read_aloud`, and `write` under the same condition. |
| `char` | `write`; `assemble` when it can be built, by the one rule of file 04 section 4.1, whose outcome file 01 stores for each character; `read` when it carries a hint of its own that has a picture, and has no one-character word |
| `comp` | `write` when it can be written alone; `read` when it carries a hint of its own that has a picture. A squeezed form whose full character is in the tier has only that character's hint, and tracks no `read`. |
| `sound` | `listen` (hearing which sound it is), `speak` (producing it), and `spell` once the pinyin tool is on |
| `pattern` | `listen`, `read` (following a phrase that uses it: telling it from its neighbours, by ear and by sight) |
| `concept`, `domain` | None. Their confidence is rolled up from the nodes beneath them. |

The principle: form skills live on the character, meaning and sound skills live on the word.
Two cases follow from it, so that one piece of knowledge is never tracked twice:

- `write` on a word means recalling which characters spell it. The quality of each
  character's strokes is credited to that character's own `write`. For a word of one
  character the two are the same knowledge, so only the character's `write` is tracked.
- `read` on a character or part means seeing it and knowing the meaning it hints at. When
  the character has a one-character word in the build, that is the word's `read`, and the
  character's is not tracked.

**Grammar words.** A grammar word is a particle (吗, 的, 了), or a word a pattern uses for
which no picture will do (file 01). It has no meaning skill of its own. Reading it aloud is
tracked on the word. Writing it follows the rule above: on its character when it has one
character, as nearly all do, and on the word otherwise. What stands in for understanding
it is the `listen` and `read` of the patterns that use it, which show that their phrases
are followed and no more (below). A word is not a grammar word merely because a
pattern names it.

**A prompt must point at one answer.** A question that asks for a character to be written
or built has to identify that character. A picture does so for a word with a meaning. A
sound alone does not when another word the learner has met shares it, and never does for a
grammar word: 的, 得 and 地 sound the same. A grammar word is therefore asked from memory
only inside a phrase: the phrase is given with the word left out, and the rest of it says
which word is meant. A squeezed form whose full character is in the tier shares that
character's meaning, so nothing can prompt it apart, and it is asked only inside a
character.

**Asked on its own.** A skill can be put as a question only when something can prompt it: a
meaning or a sound. A character or part with no one-character word and no hint has neither,
and is **shape only**. It is introduced inside the character that contains it and never asked
on its own. Its `write`, where the table above tracks one, is still followed, from what
the learner does when they write the things that contain it (section 5.5). The same holds
for a squeezed form whose full character is in the tier. Where no question reaches such a node at all, what is known of
it rests on inference alone, and the learner model reports its value with a mark that says
so (file 02).

**What a standing claims** is what its questions could show, and no more. Whatever builds
on a standing may rely on that much only (files 02 and 07).

- A word's `speak` and `read_aloud`: its tones were produced, and the word itself is
  known by ear or by sight. Not that its consonants and vowels were said rightly, which
  nothing judges until the sound scorer of file 06 is proven and switched on.
- A sound's `listen`, for a sound with a tone: its tone is heard. Not that it is told
  from another sound in the same tone.
- A pattern's `listen` and `read`: its phrases are told from their neighbours. Not that
  the construction is understood.

**The tool skill.** `spell` is kept apart from hearing so that a learner with a good ear who
misspells a sound does not have their listening marked down. It is tracked on sounds only,
exists only once the learner has turned the pinyin tool on, belongs to no family, never
appears on the map, and does not count toward what is unsettled (file 04).

**Built answers.** `assemble` is tracked on characters, and a built character is evidence
for `assemble` alone. A word is built as one question for each of its characters.

File 01 states which of these conditions hold for each node.

**Skill families**, used wherever confidence is shown by kind of ability:

| Family | Skills |
|---|---|
| Reading | `read`, `read_aloud` |
| Writing | `write`, `assemble` |
| Oral | `listen`, `speak` |

## 5. Evidence

The program infers what the learner knows from how they interact. It never asks them to rate
themselves.

### 5.1 Scores and correctness

- A **score** is a number from 0 to 1 produced by a scorer. A scorer may also return part
  scores (per character, per part, per stroke, per syllable).
- An attempt is **correct** when its scorer says so. For most exercises that is the score
  reaching the pass mark the exercise type declares (file 07). A scorer may ask for more:
  a handwritten character with a legible grade is still not correct when a stroke was out
  of order (file 03). So `correct` is the scorer's verdict and `score` is its grade of
  quality, and neither is worked out from the other afterwards. "Don't know" is a
  response in its own right and is never correct.

**Scoring rule.** Every scorer is a pure function of the capture or response, the expected
answer, the scorer's version and, for speech, the learner's calibration in force at the time.
Given the same inputs it returns the same result. Any saved attempt can therefore be scored
again later by a newer scorer.

### 5.2 Known and confident

Two different things are measured for every node and skill:

- **Memory**: will the learner get it right. Whether an answer counts as right is decided
  by correctness alone. How much a right answer strengthens memory also depends on how
  hard it was (file 02).
- **Fluency**: how fast and cleanly they get it right. Decided by time, pauses, undone or
  rewritten strokes, changes of mind and repeated tries.

A correct answer contributes evidence to the skill. A quick, clean correct answer also
supports fluency. A correct character that took a minute to write can provide proof
with low fluency. File 02 defines how the measures combine into confidence and when the
skill becomes known.

### 5.3 Questions and tries

A question allows up to three tries. Each try is its own attempt record, sharing a
`question_id`.

- Only the first try supplies evidence for the skill's standing.
- Later tries are immediate relearning. They are recorded and counted as corrections.
- After the third wrong try the answer is shown; for writing, as an outline to trace.
- Every question ends with the right answer shown and heard, whichever try it ended on
  (file 07).
- A cold check allows one try. A second would be a guess at something never taught. It is
  also the one question whose answer may be held back: until the last check of the same
  word has been answered, so that one check does not give away the next, and altogether
  after "don't know", since no wrong idea was formed and the item is still to be taught
  (file 07).

### 5.4 Guess chance: proved, known and firm

Every exercise type declares the chance of getting it right by guessing (file 07).

- A node and skill are **proved** when the product of the guess chances of its correct first
  tries, counted since the last wrong one, falls below 0.01. Answers that could not have
  differed count once: a question asked again with nothing confirmed in between is one
  observation, however often it is answered. A pattern must also have been answered
  through two different phrases (file 02).
- They become **known** when a proving run of correct answers reaches across at least two
  sessions, so that the item has been recalled after a break and not only echoed. Known is
  earned once: a later wrong answer lowers memory and ends the proof without undoing it.
- They are **firm** while proved and confident (file 02). Firm is what the program consults
  before it builds on an item.

No standing counts days. What the program offers next depends on how strongly and how
fluently an item is recalled, so a learner who takes something in at once is not made to
wait. A skill that has been answered right, and not yet often enough to be proved, is
asked again without waiting for its memory to fade (file 02).

Handwriting and building have a guess chance near zero. For speech (section 5.8),
the expected tones can pass even when the learner says a different word. For one accepted
reading the chance is one quarter per judged full tone and one half per judged neutral
syllable. With several readings, file 07 counts the distinct tone sequences projected
onto the judged positions. Recognition exercises earn their standing by repetition on a field of pictures: three
right answers where eight pictures are shown, and more on a smaller field. Matching is not
used as evidence, because its last pair is forced. And because a spoken answer shows the
tones and not the word, a word's `speak` counts as proved only while its `listen` is, and
its `read_aloud` only while its `read` is, for a word that tracks those. A grammar word,
which tracks neither, and a sound, which is repeated and not recalled, are proved by the
guess rule alone (file 02). A single one-in-four answer falls short of proof. The four
full-tone bands give at most one passing tone for a fixed contour (files 05 and 06).

### 5.5 Direct and indirect evidence

Direct evidence is an answer about the node itself. One case extends it: a character
handwritten in full inside a word was produced from memory as itself, so it
counts as a direct answer for that character as well as part of the answer for the word.

Indirect evidence reaches a node from an answer about something else:

- **From a whole to its parts.** Where the scorer reports a score for each part, each part
  moves by its own score, up or down, whether or not the whole passed. Where it does not, a
  correct whole credits its parts, and a wrong whole takes a little back only from parts
  whose standing rests on inference alone.
- **From a part to the wholes that contain it**, when the part was answered wrongly. This
  follows containment, not `form_of`: a failed 人 says nothing about 亻 (section 3).
- **From producing to recognising** the same item: writing to reading, speaking to hearing.
  Never the reverse.
- **By repetition.** A learner who keeps passing an item they were never taught builds up
  credit on what it is built from, until those nodes are marked as probably known.

For these rules a phrase counts as a whole of its words: an answer about following a
phrase says something about the other words in it. Words that are only shown, around a gap
the learner fills, earn nothing.

Indirect evidence is weaker than direct evidence, is stored apart from it, and is overridden
by it. It never enters the direct review history that the memory engine is fitted to. It
follows structure only, and credit through structure is the only way a node comes to be
marked as probably known. Closeness of meaning and position on any list carry no evidence;
they only make an item worth checking sooner. Weights and rules are in file 02.

### 5.6 Passive signals

Every attempt carries the raw signals of the interaction, gathered without asking the
learner anything and without delaying their next action. Analysis happens after the answer
is submitted.

| Signal | Meaning |
|---|---|
| `prompt_ms` | Length of the prompt's first presentation: how long the clip or animation ran. Zero for a still prompt. |
| `first_action_ms` | Time from the start of the prompt to the first stroke, sound, touch or key. For an answer that is chosen or typed, the learner commits only at the lift or at confirming, so file 02 takes thinking time to that moment (file 07). |
| `active_ms` | Time from that first action to the last one: the last lift, the last part placed, the end of speech. For an answer given in several parts, such as a word written one character at a time, the sum of each part's active time. |
| `total_ms` | Time from the start of the prompt to submission. |
| `pauses` | Count and total length of gaps longer than the exercise's pause threshold. |
| `changes` | Changes of mind before submitting: a choice lit by a touch and then withdrawn (file 07). Handwriting and building do not produce it; there a change of mind is an undo. |
| `undos` | Strokes or parts removed. |
| `restarts` | Times the whole answer was cleared and begun again. |
| `replays` | Times the prompt audio or animation was played again. Each replay counts once, whichever recording it played (file 05). |
| `interruptions` | Times the answer was suspended and resumed: the pad lost focus, or a help card was opened. Count and total length. The timing of an interrupted answer is not used. |
| `retakes` | Times a spoken answer was recorded again because the recording could not be judged: too quiet, too noisy, cut off (file 06). A retake uses up no try, and file 02 counts no mark for it. Like an interruption, it sets the answer's timing aside. |
| `device` | What the answer was given with, when it was given by hand: `trackpad`, `mouse`, or `keys` for an answer typed or chosen from the keyboard. Null for a spoken answer. Handwriting and building are slower with a mouse, so file 02 keeps a pace for each of the two; it reads the signal for those skills only. A simulated attempt states it like any other. |

Each exercise type states which signals it produces (file 07).

### 5.7 Handwriting as evidence

A handwritten answer says much more than right or wrong. The handwriting scorer's `detail`
therefore has a fixed outline (exact fields in file 03):

- **Per character:** the score, whether it passed, strokes expected and strokes written, the
  time before its first contact, the time from that contact to its last lift, and how
  long it was looked over before being marked done.
- **Per part:** a score for each part of the character, keyed by the part's path in file 01.
  This is what lets one handwritten character credit or debit each of its parts separately,
  as attempt parts. A one-off piece is scored and shown like any part and makes no
  attempt part: it is no node, and there is nothing to credit.
- **Per stroke:** which reference stroke it matched, whether its order and direction were
  right, whether its length was right, a shape score, and the pause before it.

**The handwriting grade.** The score of a handwritten character says how close it is to an
acceptable read: the shape of its strokes, how they sit together, and how clearly it is the
intended character and not a lookalike. Order, direction and stroke count are judged
apart from the grade, and strictly. The scorer names the kind of each error: order,
direction, count, shape, or misread. Force is never judged; it shapes the ink only.

**Stroke order is part of being right.** A character whose finished shape is correct but
whose strokes were written in the wrong order or direction is not a correct answer. The
scorer reports order errors apart from shape errors, so that the correction can show the
order instead of the shape. Every new character and part is introduced with its stroke
order before a lesson asks for it. A cold check is the one question that asks without
teaching, and a character proved that way has shown its stroke order. File 02 keeps a
record of this for each character and part, because one can be met by reading without
ever having been written. File 03 sets how much tolerance there is; file 07 sets how order
is introduced and corrected.

### 5.8 Speech as evidence

A spoken answer is judged syllable by syllable. The speech scorer's `detail` has a fixed
outline (exact fields in file 06):

- **Per answer:** a verdict, the reasons for it, the clip the answer was compared with, and
  what was measured of the recording itself.
- **Per syllable:** the sound expected, a verdict on its tone, the tone that was heard, the
  kind of fault, a score, and its pitch curve on the learner's own scale. Once the scorer
  of consonants and vowels is in use, the same for those.

**Three verdicts.** A spoken answer is right, wrong, or one the scorer could not tell. It
is wrong only when the scorer is confident. An answer it could not tell is stored with no
score and is evidence of nothing; its recording is kept and may be scored again later. A
syllable that could not be judged gives no attempt part, and an answer the scorer could
not tell gives none at all.

**A recording is not an answer until it can be heard.** One that is too quiet, too noisy
or cut off is recorded again, and uses up no try. If it still cannot be judged, the
attempt is stored unscored. Where the microphone's own gate refused the take, the result
names that gate as its scorer (`speech.gate`, file 06), so that the attempt is not taken
for one still waiting to be scored.

**One bar.** A tone is right when a listener would hear the tone intended, and its height
in the learner's voice is part of that. The bar does not move with the learner's progress.
File 06 sets it, and with it the pass mark of every spoken exercise.

## 6. Attempt record

One row per try, written once and never changed.

| Field | Type | Meaning |
|---|---|---|
| `attempt_id` | text | Time-sortable unique ID (UUID version 7). |
| `question_id` | text | Shared by all tries at one question. |
| `try` | integer | 1, 2 or 3. |
| `session_id` | text | The study session it belongs to. |
| `loop_id` | text or null | The loop it belongs to, if any. |
| `context` | text | `loop`, `review`, `cold`, `diagnosis` (a follow-up, or the question after a mix-up is shown: coaching, recorded as a correction and never evidence, file 02), `free` (the learner opened the item themselves), or `practice` (a guided, traced or repeated step, a guess made before an item is taught, or a speaking step made without the microphone: recorded, never evidence). |
| `started_at` | integer | When the prompt was shown. UTC milliseconds since 1970. |
| `answered_at` | integer | When the answer was submitted. |
| `node_id` | text | The node being tested. For a `practice` step on a whole phrase, which is not a node, that phrase's own pattern (file 07). A phrase may have no pattern (file 01), and is then never practised as a whole. |
| `skill` | text | One of the skills of section 4. |
| `exercise` | text | Exercise type, from the catalogue in file 07. |
| `guess_chance` | real | The exercise's guess chance as presented. For a choice it depends on the number of choices shown, and for a choice of tone on the tones the learner has met (file 07). |
| `prompt` | JSON | What was shown and played, plus the scoring data that file 07 fixes. Includes the target cue picture or field with the right place and the available choice attributions, the phrase and target occurrence when applicable, and clips by asset, start time, voice and pace. For speech it includes the reference and the exact expected utterance, its kind, accepted readings and judged positions (files 06 and 07). |
| `response` | JSON or null | The answer when it is not a capture: option chosen, parts placed, or "don't know". |
| `capture_kind` | text or null | `strokes`, `audio`, or null. |
| `capture_path` | text or null | Path of the capture file, relative to the captures folder. |
| `signals` | JSON | The passive signals of section 5.6. |
| `score` | real or null | Null when no scorer could run, when the speech scorer could not tell (section 5.8), or when the answer was "don't know". |
| `correct` | integer or null | The scorer's verdict, 1 or 0. "Don't know" uses 0. An unscored result uses null. |
| `scorer` | text or null | Name of the scorer. |
| `scorer_version` | text or null | Its version. |
| `detail` | JSON or null | The scorer's full output. |
| `content_version` | text | The content build in use. |
| `calibration_id` | text or null | The voice calibration in force, for spoken attempts. Null for one made before the learner's scale was first set. |

No record carries a profile ID. A record belongs to the profile whose folder it sits in
(section 8.1).

The attempt record holds what happened. What it means for memory, fluency and confidence is
worked out by the learner model and can be worked out again from the same records under
newer rules.

Four companion records:

- **Attempt parts.** `attempt_id`, `ord`, `node_id`, `skill`, `score`, `correct`, `whole`,
  `signals`. What the scorer reported about nodes other than the target: each character when
  a word was handwritten, each part of a character, each syllable of a spoken word. `ord`
  is the part's place in the list the scorer returned, counted from 0, and with
  `attempt_id` it is the row's key. One answer can hold the same node twice, as 妈妈 holds
  妈 and 朋 holds 月, so the node and skill alone would not tell two parts apart. Each
  scorer that returns parts lists them in a fixed order that it states (files 03 and 06;
  file 04's scorers return none): a spoken answer's are in the order of its syllables. File 02 reads two parts that name one node
  and skill as one piece of evidence. `whole`
  is 1 when the learner produced that node in full as part of the answer, which is the case
  for a character handwritten inside a word. Such a part carries its own
  correctness and timing and counts as a direct answer for its node. Every other part has
  `whole` 0 and gives indirect evidence only (section 5.5).
- **Rescores** (`rescore`). `rescore_id`, `attempt_id`, `scorer`, `scorer_version`, `score`,
  `correct`, `detail`, `content_version`, `scored_at`. Appended when an old attempt is
  scored again. The original row stays as it was. `rescore_id` is a unique ID of the same
  kind as an attempt's. `content_version` is the content build the rescore read its
  reference from, which may be newer than the attempt's. An attempt may be rescored any
  number of times, and the newest rescore is the one in force.
- **Rescore parts** (`rescore_part`). `rescore_id`, `ord`, `node_id`, `skill`, `score`,
  `correct`, `whole`, `signals`: the fields of an attempt part, keyed to one rescore
  instead of to the attempt. A rescore carries its own full set of parts, which stand in place of the
  attempt's original parts and of any earlier rescore's. Without them a rescored
  handwritten word would keep its characters' old scores, and a spoken answer scored late
  could never gain its syllables. Without the key, two rescores of one attempt could not
  be told apart.
- **Calibrations.** `calibration_id`, `measured_at`, the input device, the middle of the
  learner's voice and the ends of their pitch scale, and what those rest on (fields in file
  06). A new row each time the scale is set again, and one after each spoken answer until
  it is first set, to carry what has been heard so far; never edited. Once the scale is
  set, a row is also added from time to time that repeats the scale and only carries what
  has been heard since (basis `carried`, file 06).

## 7. Captures

Captures are saved before scoring, unprocessed, and kept whether or not scoring succeeds.
A capture may therefore exist with no attempt beside it: a take that was set aside, a
trace that was abandoned, or an answer lost to a crash before its row was written. That
is expected, and nothing reads such a file but the tools that study raw captures (file
02).

### 7.1 Stroke trace

File `{attempt_id}.strokes.json`:

```json
{
  "format": 1,
  "device": { "kind": "trackpad", "source": "appkit-touch", "width_mm": 132.0, "height_mm": 82.0,
              "force_source": "multitouch-private" },
  "strokes": [
    { "char": 0, "removed_at": null, "points": [[0.412, 0.233, 0, 0.31], [0.415, 0.241, 8, 0.36]] }
  ]
}
```

File 03 defines the remaining fields: the mode, the time from the prompt to the first
contact and the prompt's length, the rest of the device's description, the writing
square, the list of characters, a flag on a stroke that ended without a lift, and the
events between strokes.

- A point is `[x, y, t, force]`.
- A stroke names the character it belongs to, because a word is written one character at a
  time on the same pad.
- `x` and `y` run from 0 to 1 across the pad, origin at the top left, `y` increasing
  downward. The two axes are normalised separately, so the device size is recorded to recover
  true proportions.
- `t` is milliseconds since the first contact of the attempt.
- `force` is null if nothing reports it. Otherwise it is the reading divided by a constant
  the trace records, so ordinary writing runs from 0 to 1 and a harder press may pass 1.
  It is recorded for drawing the ink, which caps it. No scorer reads it.
- One stroke is one continuous contact. Points are stored at the rate the device delivers
  them, with no smoothing or resampling. Force is the one value that is not the device's
  own: it may be matched in from a second reader (file 03).
- Strokes the learner removed stay in the file, marked as removed, so that undone work can
  be analysed.

### 7.2 Audio

File `{attempt_id}.flac`: one channel, lossless, at the microphone's own sample rate, with no
noise reduction or automatic gain applied. Scorers resample as they need.

- The file runs from a short lead before the start of speech to the moment the recording
  closed. The wait before that, while the learner thinks, is not kept; its length is in
  the attempt's signals.
- Its tags carry what the sound cannot: the capture format's number, the input device, the
  microphone mode the system reported, when the microphone opened, why the recording
  closed, and why it could not be judged, if it could not (file 06).
- A take that was set aside is kept beside it, as `{attempt_id}.t1.flac` and so on: one
  that could not be judged and was recorded again, one broken off for a replay, or one
  the learner left unfinished.
- A voice check is kept as `{calibration_id}.flac`.

### 7.3 Reference coordinates

Reference strokes in the content database use the same convention as traces: 0 to 1, top-left
origin, `y` down, inside the character's square box. The pipeline converts source data to this
form once (file 01).

## 8. Storage

Development (inside the repo, ignored by git):

```
data/sources/        downloaded datasets, untouched
data/work/           the pipeline's staging tables, made again by any build (file 01)
data/clips/          reference clips made or collected, kept across builds (file 05)
data/build/          content.db and media/, one content version
data/speech/         the speech service's models and proof (file 06)
```

Installed app (the system's per-app data folder):

```
content/content.db          read-only; replaced whole when content is rebuilt
content/media/              audio clips and images
profiles/{profile_id}/
    profile.json            identity: ID, name, kind, dates, origin
    user.db                 attempts, calibrations, preferences, and the state derived from them
    captures/               stroke traces and recordings, in year/month folders
speech/
    models/                 the speech service's model files and installed.json (file 06)
    proof.json              optional proof of coverage for this model generation
settings.json               this installation: devices, window, last active profile, and
                            the command that starts the speech service
run.lock                    held by the app while it runs, and by either installer while it works
```

Rules:

- In the installed app, `profiles/` is everything worth backing up. `content/` and
  `speech/` can be deleted and made again.
- On the development side, `data/sources/` and `data/clips/` are worth backing up as well:
  several sources have gone offline, and a clip cannot be made again exactly. Only
  `data/build/` can simply be rebuilt.
- `content.db` records its content version, schema version and the version of each source
  dataset. It is rebuilt, never migrated.
- `user.db` has a schema version and moves forward by migrations. It refers to nodes by ID
  only, never by row number in `content.db`.
- Media files are found through an asset table in `content.db` that maps a node, sound or
  phrase to its files. No code builds a file path from an ID.
- **Content is replaced whole, and never under a running program.** `pipeline install`
  writes the new build into `content.new/` beside `content/` and checks it. Then it
  renames `content/` to `content.old/` and `content.new/` to `content/`, and deletes
  `content.old/`. A first install finds no `content/` and makes the second rename alone.
  `run.lock` is held by one of the two at a time: by the app for as long as
  it runs, and by `install` for as long as it works. So `install` refuses while the app
  is running, and the app, started during an install, waits for it and says so. The
  holder writes what it is into the file, so that an app which finds the lock taken can
  tell an install from another copy of itself, to which it hands over and then leaves. The lock
  is of the kind the system drops when its holder ends, so a crash leaves none behind.
  The Rust core takes it before it opens anything, and then finishes or undoes a swap
  that was interrupted: where it finds no `content/` and a
  `content.old/`, it renames that back and deletes `content.new/` (file 01). Where it
  finds neither, nothing was ever installed, and it says that content must be built and
  installed (file 01 section 6). A leftover `content.new/`, beside an untouched
  `content/` or after a first install that was cut short, and a `content.old/` beside a
  new `content/`, are read by nothing and are removed by the next `install`.
- **Speech models and proof are published together.** `speech install` holds the same
  `run.lock` while staging and swapping the model files, manifest and optional proof
  as one directory (file 06 section 2.4). The app repairs an interrupted swap under the
  lock before opening the speech service. Both installers mark themselves as an
  installer to a waiting app. A standalone scorer using the installed directory
  also holds the lock while it reads that generation.

### 8.1 Profiles

A profile is one learner's complete state in one folder. Nothing outside the folder belongs to
that learner, and nothing inside it refers to another profile. The schema inside `user.db` is
the same as it would be for a single-user program; only the Rust core knows that more than one
profile can exist.

| Belongs to the profile | Belongs to the installation |
|---|---|
| Attempts and captures | Content database and media |
| Memory, fluency and confidence | Microphone and trackpad selection |
| Voice calibrations | Window layout |
| Destinations and restarts | Which profile was last active |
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
- There is no erase-in-place. Starting over altogether means archiving the profile and
  creating a new one. Starting over on part of the graph stays inside the profile and
  erases nothing either: file 02 section 4.16 records it as an event, and the earlier
  answers stay in the record. Delete is a separate action that needs explicit
  confirmation.
- One profile is active at a time.
- A profile's lasting record is its sessions and loops, attempts, captures, calibrations,
  and events: the learner's own choices, preference changes included, and the program's
  teaching acts. It is append-only. What has been met, and memory, fluency and confidence,
  are derived from that record and can be rebuilt by replaying it (file 02).
- Profiles are not merged. A duplicate and its original diverge from the moment of copying.
- Profiles are a separation of learning state, not a security boundary. Anyone using the same
  system account can read every profile.

## 9. Process boundaries

| Boundary | Mechanism | Rules |
|---|---|---|
| UI ↔ Rust core | Tauri commands (ask and answer) and events (pushed updates) | Commands are named `module_verb`, events `module:event`. Types are defined once in Rust and generated for the UI. |
| Rust core ↔ speech service | A child process started by the Rust core; one JSON message per line on standard input and output. The pipeline starts the same program, the same way, for its checks of clips (files 05 and 06). | Audio is passed by file path. Logs go to standard error. The service reports its scorer names and versions on start. |
| Media → UI | A URL scheme of the app's own, answered by the Rust core: `media://localhost/asset/{asset_id}`, and `media://localhost/capture/{attempt_id}` for the learner's own recording | The web view asks for media by asset ID, or for a recording by its attempt, and never holds a file path. The answer carries the header that lets a page of another origin fetch it. |
| Pipeline → app | Files only | The app never runs pipeline code and never writes inside `content/`. The one thing it does to that folder is to put it back, at start, after an install that was interrupted (section 8). |

Ownership:

- The Rust core is the only writer of anything under `profiles/`.
- The Rust core holds exactly one active profile. Every command acts on it; only `profile_*`
  commands list, create or change profiles.
- The UI never opens a database or a media file directly; it asks the Rust core.
- The speech service holds no state between requests beyond loaded models. It knows nothing
  about profiles: the calibration values it needs arrive inside each request.
- A reply from the speech service is taken only for the attempt that is waiting for it.
  One that arrives after the run was left is discarded: the answer was stored unscored
  when the run was left, and is scored later (files 06 and 07). So nothing can be written
  into a profile that has since been closed.
- The lesson engine (file 07) runs exercises and records attempts. The learner model (file
  02) interprets them. No other module decides what an answer means.
- The web view holds no state that a lesson depends on. What a loop does next is worked
  out in the Rust core from the record, so the web view can be reloaded under a lesson
  (file 07).

Errors crossing any boundary have the shape `{ code, message, detail }`, where `code` is a
stable string of the form `module.reason`.

## 10. Versions

| Thing | Form | Bumped when |
|---|---|---|
| Content version | Short hash of what was built: every table and every media file | Any change to the built content, including one replaced clip or picture. The hash of the build's inputs is recorded separately (file 01). |
| `content.db` schema | Integer | Any table or column change. |
| `user.db` schema | Integer | Any change; each comes with a migration. |
| Scorer version | `major.minor` | Any change that could alter a score for the same input. |
| Rules version | Integer | Any change to how the learner model interprets attempts, so that replay would give a different state. |
| Capture format | Integer in the file | Any change to the file layout. |

## 11. Text, time and units

- Text is UTF-8 in NFC. Characters are compared by codepoint.
- Readings stored as data fields use the same notation as IDs but with a space between
  syllables: `ni3 hao3`.
- Times are UTC milliseconds since 1970, stored as integers. Durations are milliseconds.
- Lengths on the device are millimetres. Positions on the pad are 0 to 1.

## 12. Interface principles

These bind every screen (files 07 and 08).

- **Immersion over coursework.** Controls are symbols wherever a symbol will do. Once the
  learner knows the Mandarin for a control (好, 再, 不知道), the control may show the
  Mandarin instead. English appears only in settings, where the credits are, in error messages and
  in the glosses of technical terms.
- **No English for everyday vocabulary.** Meaning is carried by pictures, sound and
  structure. Memory aids are pictures and structure only. Where a part carries no real
  meaning the program says so with a "shape only" mark; it does not invent a story. The
  content review tools are not lessons: the picture review names each concept in English
  for the person curating, and shows no Mandarin beside it (file 01).
- **Pinyin stays out of the way.** The program teaches sound by ear and never proposes
  pinyin on its default path. It is a tool the learner turns on when they have a practical
  use for it. Even then a word's spelling appears only once that word has high oral
  confidence, or, for a grammar word, once a pattern that uses it does (file 04). No sound
  is explained through an English one.
- **Nothing gamified.** No timers, streaks, points or numeric grades are shown.
- **Confidence is a colour.** One continuous scale from red to green that also runs from dark
  to light, so it stays readable with red-green colour-vision deficiency. After an answer
  the item's colour visibly moves from where it was to where it is. A four-step adjective
  scale per skill may appear in an item's detail view, never during a lesson. The scale's
  colours appear nowhere else: a wrong answer is not marked in red (file 07).
- **Shown, not told.** A lesson carries no written instruction. Each way of answering is
  shown once by example, and the example can be played again (file 07).
- **The only sounds are Mandarin.** There are no sound effects. Nothing sounds but
  reference clips and the learner's own recording.
- **No pointer in a lesson.** A choice is made by touching the trackpad where the thing
  is, and the keyboard does the rest. A mouse is the fallback.
- **Nothing is mandatory or locked.** The program proposes; the learner chooses. Any item may
  be attempted at any time.
- **Nothing unannounced.** A lesson the program composes never contains a character, word,
  sound or pattern that the learner has not met, except the items it is introducing.

## 13. The shared example

Every module file traces this example through its own design.

```
char:好 ─built_from→ char:女   (first part)
        ─built_from→ char:子   (second part)
char:你 ─built_from→ comp:亻   (first piece, a tracked part)
        its second piece, 尔, is a one-off piece: no node
comp:亻 ─form_of→ char:人

word:好:hao3      ─spelled_with→ char:好           ─said_with→ sound:hao3
                  ─means→ concept (good)
word:你好:ni3hao3 ─spelled_with→ char:你, char:好  ─said_with→ sound:ni2, sound:hao3
                  ─means→ concept (greeting)
word:你:ni3       ─spelled_with→ char:你           ─said_with→ sound:ni3

char:女 hints at concept (woman)
char:子 hints at concept (child)

pattern (question with 吗) ─uses→ word:吗:ma5
phrase 你好吗 exercises that pattern and word:你好:ni3hao3
```

女 and 子 get their meaning through a one-character word where the build has one, and
otherwise through a hint on the character itself.

In 你好 two third tones meet, so the first syllable is spoken with a second tone. The word's
ID keeps the dictionary reading; its `said_with` edge points at the sound actually said.

A learner hears a clip of 你好 and handwrites both characters. That is one question about
`word:你好:ni3hao3` for the skill `write`, with one stroke trace per try. Its attempt parts
are `write` on `char:你` and `char:好`, marked `whole` and so direct answers in their own
right, and `write` on each of their parts that is a node. The right side of 你 is a
one-off piece and gets none.

## 14. Change log

- First draft. Compared with the overview, media is addressed through an asset table rather
  than by folders named after node IDs, because node IDs contain characters that are awkward
  in file names.
- Terms "tier" and "ready" added, defined by file 01.
- After the review of file 01: `means` may start from a character; `read` is tracked on a
  character or part only when it carries a hint, and `write` on a part only when it can be
  written alone; prerequisites are stated to be structure, not a teaching order; the content
  version became a hash of the inputs; the shared example no longer assumes one-character
  words for 女 and 子 and shows 你's parts.
- Handwriting analysis recorded as evidence for confidence, with attempt parts extended to
  the parts of a character.
- Learner profiles added. The single `user/` folder became `profiles/{profile_id}/`. Voice
  calibration became a recorded input to scoring, with `calibration_id` on the attempt.
- After the design rounds for file 02:
  - `sound` nodes and the `said_with` edge added. `pattern` is no longer reserved and gains
    the `uses` edge. Phrases defined as material with IDs, not nodes.
  - Skill families defined. Skills extended to sounds and patterns.
  - Section 5 rewritten as "Evidence": correctness, memory and fluency as separate measures,
    questions with up to three tries, guess chance and the one-percent rule, direct and
    indirect evidence, passive signals.
  - Attempt record: `question_id`, `try`, `loop_id`, `context`, `guess_chance`, `signals` and
    `correct` added; `hints` folded into `signals`; `grade` removed, because grading is now
    the learner model's interpretation and not part of the record.
  - Removed strokes are kept in the stroke trace.
  - Rules version added. Interface principles added as section 12.
- After two outside reviews of files 00 to 02 and a fifth round of questions:
  - "What a node needs" defined as one relation over five edges, `form_of` included, used by
    every walk of the structure.
  - `said_with` points at the sound actually said.
  - The content version is a hash of what was built, not of the inputs.
  - Terms added: session, met, proved, firm, item, shape only. Known no longer counts days:
    it needs a proving run across two sessions and is kept once earned. Unsettled and
    frontier redefined.
  - Grammar words track form on the word and understanding on the pattern. Shape-only
    pieces are never asked on their own.
  - Section 5.5 rewritten: a character produced in full inside a word is direct evidence;
    part scores move parts whether or not the whole passed; a phrase counts as a whole of
    its words; position and closeness of meaning carry no evidence.
  - Stroke order is part of a correct handwritten answer.
  - Signals `prompt_ms` and `active_ms` added. Attempt parts gained `correct`, `whole` and
    `signals`.
  - The lasting record is append-only and includes sessions, loops and events.
  - The picture review may name a concept in English; lessons still never do.
- After file 03: the handwriting grade and the kinds of handwriting error stated; force is
  for ink only; the `interruptions` signal and the `practice` context added; a stroke in a
  trace names its character and when it was removed.
- After file 04: the tool skill `spell` added, on sounds only; a built character is
  evidence for `assemble` alone and a word is built one character per question, so only a
  handwritten character inside a word is a direct answer of its own; one-off pieces defined;
  the rule for showing a spelling restated, with a new interface principle; `v` for ü
  limited to where the dots are written; 尔 in the shared example is a one-off piece.
- After a consistency audit of files 00 to 04: a word tracks `write` only when it has more
  than one character, grammar words included; what makes a grammar word restated, and
  being named by a pattern is not it; the rule that a prompt must point at one answer
  added; rescore parts added; a word's active time is the sum of its characters'; the
  prompt records the word asked for; a syllable with the `r` ending is one sound.
- After the follow-up check on that audit (points C1 to C8) and an independent read of the
  fixes: `rescore_id` added to rescores
  and to rescore parts, so that two rescores of one attempt can be told apart; a grammar
  word is asked from memory through a phrase given with the word left out; a node that no
  question reaches is reported with a mark; credit through a phrase comes only from an
  answer about understanding it; `read` is tracked on a character or part only for a hint
  of its own, so a squeezed form with its full character's hint tracks none; `changes` is
  a replaced selection only; "the only way a node is marked as probably known" now reads
  as credit through structure, which is what file 02 does; a failed part lowers the
  wholes that contain it, and the spread of evidence is named as the one walk that does
  not use the needs relation; a rescore records its content version; "nothing
  unannounced" speaks of what the learner has met, not of what was introduced; a grammar
  word's spelling follows a pattern that uses it; stroke order is introduced before a
  character is asked for, and file 02 keeps the record.
- After file 05: the terms clip, voice, pace and frame added; an attempt's prompt lists
  every clip played, by asset ID and start time; a replay counts once whichever recording
  it played; `data/clips/` added to the storage layout; media reaches the web view on the
  app's own URL scheme, by asset ID. After an independent read of that file: the two new
  terms say what they are not; what is worth backing up on the development side is
  stated; stroke order is introduced before a lesson asks for a character, a cold check
  being the exception.
- After reading TrackWeight for file 03: a point's force may come from a second reader,
  and is stored as the reading over a recorded constant, uncapped.
- After a second independent read, of files 00 to 05 together: the `device` signal added,
  so that file 02's separate pace for each kind of input device can be rebuilt from the
  record alone; the rule on showing readings names the grammar-word case; `single` is the
  pace of a sound said alone and of a frame; an attempt's prompt writes out the voice and
  pace of each clip, since a later build may have replaced the clip.
- After file 06: section 5.8 on speech as evidence, with its three verdicts and its one
  bar; a score is null when the speech scorer could not tell; the `retakes` signal; what a
  recording's file holds, and the names of takes set aside and of voice checks; a
  calibration measures the middle of a voice, not its range; the learner's own recording
  is served on the app's URL scheme. After an independent read of that file: an answer
  the scorer could not tell has no parts; a recording that cannot be heard is no answer;
  the file keeps a lead before speech and not the wait, and its tags say why it closed
  and what was wrong with it; the prompt names the clip a spoken answer is compared with
  when none was played; the `speech/` folder joins the storage layout; the pipeline starts
  the speech service too. After that reader's confirming pass and an outside audit of
  files 05 and 06: media addresses take one form, with assets and recordings under
  `media://localhost/`; the tags of a recording include when the microphone opened; a
  take may be set aside for a replay or because the learner left; `data/speech/` on the
  development side; a retake sets an answer's timing aside; a character or part is read
  through its hint only when the hint has a picture; `practice` covers repeated speech as
  well, and on a whole phrase names its pattern as `node_id`.
- After file 07, and two independent reads of it: a loop is about ten minutes, not about
  eight questions; every question ends with the right answer shown, and a cold check has
  one try and may hold its answer back; a spoken answer's guess chance is one in four for
  a syllable with a tone and one in two for a neutral one, where it had been called near
  zero, and recognition is proved by repeated answers on a field of pictures, with
  matching dropped; "don't know" has `correct` 0 and no score; a session continues when the program is opened again after a short break; a word's
  spoken skills are proved only while its heard ones are; `diagnosis` is named as
  coaching; `first_action_ms` no longer calls the first touch a selection;
  `changes` is a choice lit and withdrawn; `practice` also covers a guess before teaching
  and a speaking step without the microphone; the prompt's fields are fixed by file 07;
  the prompt of a spoken answer holds what it is judged against, whether or not a clip
  was played; the web view holds no state a lesson depends on; three interface principles
  added:
  shown and not told, the only sounds are Mandarin, and no pointer in a lesson.
- After a last independent read of file 07's rework and the second outside check of files
  01 to 07:
  - attempt parts and rescore parts gain `ord`, their place in the scorer's list, because
    one answer can hold the same node twice;
  - a word's spoken skills lean on its heard ones only where it tracks those, so a
    grammar word and a sound are proved by the guess rule alone, as files 02 and 07
    already said;
  - memory is no longer said to be decided by correctness alone: correctness decides
    whether an answer is right, and effort shades how much a right answer strengthens
    memory;
  - a skill answered right and not yet proved is asked again without waiting; a skill
    only waiting for proof is not counted as unsettled;
  - the guess chance of a choice of tone follows the tones the learner has met;
  - a whole phrase practised is stored under the pattern it is practised for;
  - a capture may exist with no attempt beside it;
  - content is installed by a staged swap, never under a running program, and the app
    holds `run.lock`;
  - a late reply from the speech service is discarded;
  - a stroke trace records the time from the prompt to the first contact, and the
    handwriting detail a character's look-over and a stroke's length;
  - the "don't know" control reads 不知道, since 不 alone says "no";
  - `form_of` is not built for a shape that is the reduced form of two characters, and
    sameness of shape between two codepoints is settled by file 01, not by Unicode's
    table alone;
  - a take that the microphone's gate refused names that gate as its scorer; a
    calibration row may only carry what has been heard; no contour is right for two
    tones.
- After independent reads of that round: `run.lock` is held by an install as well as by
  the app, so neither runs under the other; file 04's scorers are said to return no
  parts.
- After a further outside review: what a standing claims is written down, and a
  pattern's skills are no longer called understanding; `correct` is the scorer's verdict
  and `score` its grade; answers that could not have differed are one observation; a
  pattern is proved through two phrases; `assemble` is tracked by the one rule of
  buildability; a choice's prompt names the right one.
- Consolidation, 5 December 2026: four things the module files define are now stated
  here: the `piece:` label of a one-off piece and that it makes no attempt part,
  starting over on part of the graph (file 02), and `data/work/`. "Unlocked units"
  is gone from the list of what a profile holds: nothing is locked.
- Consolidation, 5 December 2026: a first install, which has no `content/` to move
  aside, is covered; the layout no longer says an installer holds `run.lock` only
  "during publication".
