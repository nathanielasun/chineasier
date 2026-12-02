# 04 Character input: building from parts, then pinyin

Shared names come from [00-contracts.md](00-contracts.md). Which characters split, and into
what, is decided in [01-knowledge-graph.md](01-knowledge-graph.md). What an answer means is
decided in [02-learner-model.md](02-learner-model.md). The trackpad is read as
[03-writing-pad.md](03-writing-pad.md) describes. This file defines the two ways of entering
a character without handwriting it: building it from its parts, and, much later and only as
a tool, typing its pinyin.

Decisions taken for this module, after two research passes and two rounds of questions:

| Topic | Decision |
|---|---|
| What building is for | A lighter kind of production than handwriting: which pieces make a character and where they go. It counts toward the `assemble` skill only, never toward handwriting or reading. |
| Choosing | With the trackpad, as on the writing pad: touch, the tile under the finger lights up, slide to adjust, lift to choose. No cursor. A mouse click is the fallback. |
| Order | The arrangement first, then the slots in the order they are written. One level at a time: a part that is itself a character is placed whole. |
| Arrangements | The same diagrams every time, in the same places. A nested character is done in two steps. |
| Palette | Eight tiles: the right pieces and wrong ones chosen to test real confusions. Every tile is a piece already met. |
| Squeezed forms | The slot takes the form written there. 水 where 氵 belongs is wrong, recorded as "right part, wrong form", with its own correction. |
| One-off pieces | A piece that appears in only one tier-1 character is not tracked and costs nothing. It comes with its character and serves as a tile for it. |
| What pinyin is for | A tool: finding a word, answering exactly which sound was heard, and later typing phrases. Typing never counts toward handwriting or building. |
| When pinyin appears | Not until it is needed in practice. The program does not propose it on the default path. Once the learner turns it on, a word's spelling is shown only after that word has high oral confidence, or, for a grammar word, after a pattern that uses it does. |
| Tones | Given by shape, not by digit: Tab cycles the pitch shapes. Tone digits are not typed anywhere. |
| The candidate bar | Behaves like a real input method, so the habit transfers: letters, Space for the highlighted candidate, number keys by position. |
| How spelling is taught | By ear, through words the learner already knows well. Misleading spellings are taught as contrasts between Mandarin sounds. Sounds are not explained through English. To be revisited if this misleads. |

## 1. Purpose and boundaries

**Owns**

- The building exercise: the arrangement chooser, the slots, the palette and how its tiles
  are chosen, selection with the trackpad, and the scorer for a built character.
- The rule for when a word's spelling may be shown.
- What the spelling lessons contain and in what order, including the list of spellings that
  mislead.
- The `spell` skill's exercise and its scorer.
- The candidate bar, and how keys are read in a typing context.

**Leaves to others**

- Which characters split, their pieces, slots and reference strokes (file 01).
- What an answer means for memory and confidence, and the mix-up record (file 02).
- Reading the trackpad and controlling the cursor (file 03).
- When a building or spelling question is asked, and how every screen looks (file 07).
- Search and destinations on the map, which use the candidate bar (file 08).

## 2. Data it owns

### 2.1 A built answer

A built character is not a capture. It is the attempt's `response`:

```json
{
  "arrangement": "⿰",
  "slots": [ { "path": "0", "piece": "comp:亻" }, { "path": "1", "piece": "piece:你:1" } ],
  "steps": [ { "t": 1840, "kind": "arrange", "value": "⿰" },
             { "t": 3120, "kind": "place", "slot": "0", "piece": "comp:亻" },
             { "t": 4410, "kind": "place", "slot": "1", "piece": "piece:你:1" } ],
  "palette": [ "comp:亻", "piece:你:1", "char:人", "char:也", "comp:彳", "char:小", "char:门", "char:女" ],
  "arrangements_shown": 10
}
```

| Field | Meaning |
|---|---|
| `arrangement` | The arrangement as finally chosen, written as a structure with slot paths when it is nested. |
| `slots` | What was placed in each slot at the end. |
| `steps` | Every choice and removal in order, with its time since the first touch. This is where undone pieces and restarts are counted from. |
| `palette` | The eight tiles offered, in the order shown: the order of the ring's places in file 07, clockwise from the top left. |
| `arrangements_shown` | How many arrangement diagrams were on offer, for the guess chance. |

A one-off piece has no node. It is named `piece:` followed by its character and its path, as
file 01 defines.

Whether the tiles were chosen with the trackpad or the mouse is not in the response. It is
the attempt's `device` signal (file 00 section 5.6), which file 02 reads to keep a pace
for each.

### 2.2 The result of scoring a built answer

The scorer is `build.parts`. Its `detail`:

| Field | Meaning |
|---|---|
| `arrangement_ok` | Whether the arrangement, nesting included, was right. |
| Per slot | The piece expected, the piece given, and a verdict: `right`, `wrong_part`, `wrong_form`, or `swapped`. |
| `errors` | The kinds present: `arrangement`, `part`, `form`, `swap`. |

### 2.3 Spelling

Readings are already in the content (file 01). This module adds no table of its own.

- The list of misleading spellings (section 4.10) lives in `pipeline/phonology.toml`.
- That a word's spelling has been shown is an event in the learner's record (file 02).
- A typed spelling answer is the attempt's `response`: the letters, the tone chosen, and the
  keys pressed with their times.

### 2.4 Settings

Named values in one table (section 4.14). Whether the pinyin tool is on is the
preference `pinyin.use`, `off` by default, kept through file 02's preference commands.

## 3. Interfaces

### 3.1 Building

| Command | Does |
|---|---|
| `build_begin(question_id, char)` | Chooses the palette and returns it: eight tiles with the strokes to draw each. Returns the arrangement diagrams in their fixed places. Does not return the answer. |
| `build_score(response, char)` | Score, correctness and detail for a built answer. A pure function. |
| `build_reveal(char)` | The character's true arrangement, slots and pieces, for showing after an answer and for introducing a character. |

Touches come through file 03's capture layer, which file 07 holds for the whole of a
lesson with `pad_enter` and `pad_leave`, on the channel of `pad_stream`. The layer is the
same as for writing; only what the interface does with a touch differs. The core reads
each touch itself, as file 03 delivers it, and keeps the answer's `steps` (file 07 section
4.3). Building has no keyboard fallback: without the trackpad it is done with the mouse.

### 3.2 Spelling

| Command | Does |
|---|---|
| `spell_allowed(word)` | Whether the word's spelling may be shown now (section 4.9). |
| `spell_show(word)` | The word's pinyin with tone marks, syllable by syllable. Refuses when not allowed. Records that it was shown. |
| `spell_score(response, sound)` | Score, correctness and detail for a typed syllable. A pure function. |
| `spell_candidates(letters, tones)` | The words that match what has been typed, for the candidate bar. Only words whose spelling has been shown. |
| `spell_next(n)` | The next words whose spelling is ready to be shown, in teaching order (section 4.10). |
| `spell_askable()` | The sounds that now meet the three conditions of 4.11 and have never been asked. A spelling lesson of file 07 asks each of them once. |

### 3.3 What this module calls

- The `graph` crate (file 01): `node`, `tiers`, `tier_nodes`, `full_form`,
  `squeezed_forms`, `parts`, `pieces`, `slots`, `strokes`, `lookalikes`, `hint`,
  `sounds`, `close_sounds`, `pinyin`, and `meanings` and `dependents`, for whether a word
  is a grammar word and which patterns use it (4.9).
- The learner model (file 02): `learner_confusables`, `learner_confidence`,
  `learner_mark_spelled`, `learner_preference_get`.

## 4. Internal design

### 4.1 Which characters can be built

A character can be built when every stroke belongs to one of its pieces and it has at least
two of them (file 01). Measured on tier 1: 268 of 372 characters.

It is not built when:

- it is one shape, or its pieces cross each other (子, 中, 水);
- one of its pieces is a single stroke (天, 太, 日). These are few strokes and are better
  written;
- some strokes belong to no piece.

A character is *asked* as a building question only when every one of its pieces has been
met. A tracked part is met as file 02 defines. A one-off piece is met once its character has
been taught, or proved by handwriting, which is something `learner_confidence` reports
(file 02): it says how a node was met. A character the learner has only read does not
qualify, since reading it shows nothing about its pieces. So such a character, when it has
a one-off piece, is never checked cold by building; it is checked by handwriting.

### 4.2 Choosing the arrangement

The chooser shows one diagram for each way two or three pieces can sit together, always in
the same place:

| | | | | | |
|---|---|---|---|---|---|
| ⿰ side by side | ⿱ stacked | ⿲ three side by side | ⿳ three stacked | ⿴ enclosed | ⿵ open below |
| ⿶ open above | ⿷ open right | ⿸ wrapped from upper left | ⿹ wrapped from upper right | ⿺ wrapped from lower left | |

- A diagram the built content never uses is left blank. Tier 1 uses ten of the eleven.
- The set does not change with the question, so it gives nothing away, and the hand learns
  where each diagram is.
- The diagrams stand in two rows of six, along the top and the bottom edge of file 07's
  stage, which has the trackpad's proportions. The picture that prompts the answer stands
  between the rows.

**Nested characters.** Seventeen tier-1 characters have a slot that is itself divided, as 得
is one piece beside two stacked. The learner chooses the outer arrangement, and at the slot
that is divided presses the divide key, `D` or `K`, which brings the chooser back for that
slot alone.

**Equivalent arrangements.** A stack inside a stack is the same as one taller stack, and
likewise side by side. Arrangements are compared after flattening, so either way of
describing a three-stack is right.

### 4.3 Slots and their order

- Once an arrangement is chosen the pad shows its slots as plain outlines, in generic
  proportions. The character's true proportions are shown only after the answer, so the
  outline does not hint at which pieces fit.
- Slots are filled in the order they are written: the slot whose first stroke comes earliest
  is first. The learner does not pick a slot; the next empty one takes the next tile. This
  teaches the order along the way.
- A part that is itself a character is placed whole. 想 is 相 over 心. 相 as 木 beside 目 is
  a different question.

### 4.4 The palette

Eight tiles, set on the ring of file 07's stage: the four corners and the four edges of
the trackpad, with the character taking shape at the centre. Each tile is drawn from
strokes: a tracked part from its own reference strokes, a one-off piece from the strokes
it has inside its character.

The right pieces go in first. The remaining tiles are wrong ones, taken in this order of
preference until there are eight:

1. Pieces the learner has mixed up with a right piece before (file 02's mix-up record).
2. Lookalikes of a right piece (file 01).
3. The other form of a right piece: the full character where a squeezed form belongs, or
   the reverse.
4. Pieces from characters that share the target's sound hint or meaning hint, so that an
   answer reached by association is tested.
5. Other pieces of similar size.

Rules:

- Every tile is a character, part or one-off piece the learner has met. An unfamiliar shape
  never appears.
- Tiles are placed in an order that does not depend on which are right. The order is fixed
  by the question's ID, which all of its tries share, so a second try sees the same
  palette.
- A tile stays on the palette after it is used and can be used again. 朋 is 月 twice, and
  several tier-1 characters repeat a piece in this way.
- A wrong tile that would make a different real character is allowed and is among the best
  to include. 女 beside 也 makes 她 where 他 was asked; choosing it is a real mistake about
  which character this is.

### 4.5 Choosing with the trackpad

The trackpad is read exactly as for handwriting (file 03): the cursor is parked, frozen and
hidden, and positions are absolute. The stage on screen has the trackpad's proportions, so
a spot on the trackpad is the same spot on the stage.

1. Touch anywhere. The tile under the finger lights up.
2. Slide. The light follows the finger.
3. Lift. The lit tile is chosen.

Nothing is committed without being seen first. A second finger is ignored, as on the pad.

Keys, matching the pad's wherever the action is the same:

| Action | Left side | Right side |
|---|---|---|
| Done | Left Shift, tapped alone | Right Shift, tapped alone |
| Remove the last thing done: a piece placed, or a slot's division | `Z` | Delete |
| Clear and start again from the arrangement | Shift + `Z` | Shift + Delete |
| Divide the current slot | `D` | `K` |
| "Don't know" | `Q` | `/` |
| Show or hide the key card | `` ` `` | `` ` `` |
| Leave | Escape | Escape |

Space plays the prompt's clip again, as everywhere in a lesson (file 07). Dividing a slot
was first given to Space and moved to `D` and `K` when file 07 set out the keys as a
whole.

A filled character is not submitted until the learner marks it done. They may look at it
and change a piece first.

**A word** is built as one question for each of its characters, in order. The word stays
in view at the centre of the ring, under the picture: characters already built in black,
the one being built as its slots, and the rest as empty boxes (file 07).

**With a mouse.** Clicking a diagram or a tile chooses it. Everything else is the same.

### 4.6 Scoring a built character

`build_score` compares the response with the character's true arrangement and pieces.

- **Decisions.** The arrangement, nesting included, is one decision. Each slot is one.
- **Score** is the share of decisions that were right.
- **Correct** means every decision was right.

| Error | Meaning |
|---|---|
| `arrangement` | The wrong arrangement, or a slot divided that should not be, or the reverse. |
| `part` | A slot holds a piece that does not belong in the character. |
| `form` | A slot holds the right part in the wrong form: 水 for 氵. |
| `swap` | The right pieces, in each other's slots. |

When the arrangement is wrong the slots cannot be compared one for one. The pieces are then
compared as a set, so the result still says which pieces the learner knew.

**Guess chance.** With ten arrangements on offer and eight tiles, each usable more than
once, a two-piece character can be guessed once in 640 tries. The chance is declared on each attempt from what was actually
shown. One correct build therefore proves the item under file 00 section 5.4.

**Signals.**

| Signal | For a built answer |
|---|---|
| `first_action_ms` | From the start of the prompt to the first touch. |
| `active_ms` | From the first touch to the last choice. |
| `changes` | Does not apply. Slots fill in order and a piece can only be taken back with the remove key, so a change of mind shows as an undone piece. |
| `undos` | Pieces removed with the remove key. |
| `restarts` | Uses of clear after at least one choice. |
| `pauses` | Gaps longer than `pause_ms` between choices. |
| `interruptions` | As for the pad. |
| `device` | `trackpad` or `mouse`, as the tiles were chosen. |

The unit of work is one slot.

### 4.7 What a built answer is evidence of

- A built character is a direct answer for that character's `assemble` skill, and for
  nothing else. It does not touch `write`, and it gives no credit toward reading.
- It gives no indirect credit to the pieces. Recognising a piece on a tile is not a skill
  the program tracks.
- A specific wrong tile is recorded as a mix-up between the piece given and the piece
  expected, which feeds later palettes. No mix-up is recorded when either of the two is a
  one-off piece: a one-off piece has no node, no state is kept for one, and the mix-up
  record never names one. The answer itself still names the tile that was placed.

The one controlled study of this kind of exercise found that it improved knowledge of
components straight away, did not improve recognition of meaning, and tested neither
retention nor handwriting. That is why building stands alone as evidence here.

**After a wrong answer** the pad shows the true character coming together in its real
proportions, and marks what differed:

| Error | Shown |
|---|---|
| `arrangement` | The chosen diagram beside the right one. |
| `part` | The piece given beside the piece expected. |
| `form` | The full character narrowing into its squeezed form. |
| `swap` | The two pieces changing places. |

### 4.8 Squeezed forms

Some parts change shape with position: 氵 is 水 at the left of a character, 亻 is 人.

- The slot takes the form as written there. The tile for the squeezed form is drawn from its
  own strokes.
- When both forms have been met, the other form is a preferred wrong tile (4.4, rule 3).
- Choosing the full character where the squeezed form belongs, or the reverse, is the
  `form` error. It is wrong, and it is a milder mistake than a `part` error: the learner
  knew what the piece is. The two are kept apart in the result, in the correction and in
  the mix-up record.
- File 01 links a squeezed form to its full character only when that character is in tier
  1. Where it is not (辶, 纟, 艹), the squeezed form stands on its own, with its own meaning
  hint, and has no other form to confuse it with.

### 4.9 Pinyin: what it is for, and when a spelling may be shown

The program teaches sound by ear. Pinyin is kept out of the way until the learner has a
practical use for it.

**The tool is off to begin with.** The default path never proposes it. It sits among the
program's tools, and the program mentions it once, at the moment the learner first opens
something that typing would help with: search, or a field of technical vocabulary (file 09).
Turning it on is the learner's act.

**A spelling follows the ear, word by word.** With the tool on, a word's spelling may be
shown when the word has high oral confidence. This module's test for that is its own, and
is not the oral value the map shows:

- the word's `listen` is firm, with confidence of at least `spell_floor`; and
- its `speak`, if the learner has ever practised it, is firm at the same level.

A learner who does not use the microphone is judged on listening alone. The map's oral
value counts an unpractised skill as zero (file 02), which is right for a picture of what
has been practised and would be wrong here: it would keep spelling from such a learner for
ever.

A grammar word has no listening or speaking skill of its own. Its ear is judged through
the patterns that use it, where its understanding is tracked (file 00 section 4):

- the `listen` of a pattern that uses it is firm, with confidence of at least
  `spell_floor`; and
- its own `read_aloud`, if the learner has ever practised it, is firm at the same level.

So a learner without the microphone reaches a grammar word's spelling too.

- A word below the floor has no spelling anywhere in the program: not in a lesson, not in
  its detail view, not in the candidate bar.
- Once a spelling has been shown it stays available, even if the word later fades. What has
  been seen cannot be unseen, and the record says when it was shown.

**What typing is and is not.** Choosing a word from a candidate list shows that the learner
recognises it. It does not show they can produce it. Typing a word is therefore never
evidence for `write` or `assemble`, and gives no credit to reading.

### 4.10 How spelling is taught

**Through words already known by ear.** A spelling lesson takes a word that has just become
eligible, plays it, and lets its spelling appear syllable by syllable under the pitch shape
the learner already knows. The marks of the first, second and fourth tones are those
shapes drawn small. The third tone's mark shows the full dip and rise, which its pitch
shape draws only faintly now that a low tone is enough (files 06 and 07), and the neutral
tone has a shape and no mark. Each mark is shown beside its shape.

**A few new things at a time.** The things to learn are spellings as pinyin writes them:
the letters a syllable begins with, `y` and `w` included; the letters of its rest, so `iu`
and not the fuller form file 01 keeps for comparing sounds; and the tone marks. Everything
in this module works from the written syllable. File 01's normalised fields are never
shown, never typed and never used to decide what has been learned. A syllable with the `r`
ending is one written syllable, `nǎr`, which is how file 01's `pinyin` gives it; the `r`
is one more spelling to learn. `spell_next` orders
eligible words so that each brings as few new spellings as possible, a word with exactly one
new spelling first, and no session introduces more than `spell_new_max`.

**No fixed syllabus.** Courses for children introduce the letters in a set order. Here the
order follows the learner: a spelling arrives when a word that uses it has become eligible.

**Misleading spellings, as contrasts by ear.** Research on English-speaking learners shows
that pinyin's letters pull pronunciation toward English values and that learners drop the
vowels the spelling drops. These cases get a contrast each: two or three Mandarin sounds the
learner already tells apart by ear, heard and then spelled, so that the letters are attached
to a difference they can already hear.

| Trap | What misleads | Contrast, by ear |
|---|---|---|
| `q`, `x`, `j` | Letters with other values elsewhere | `qi` with `chi`; `xi` with `shi`; `ji` with `zhi` |
| `c`, `z`, `zh` | The same | `ci` with `zi`; `zi` with `zhi` |
| `b d g` against `p t k` | The pair differs by a puff of air, not by voice | `ba` with `pa`; `da` with `ta`; `ge` with `ke` |
| `iu`, `ui`, `un` | Each hides a vowel | `liu` with `you`; `gui` with `wei`; `lun` with `wen` |
| `u` after `j`, `q`, `x`, `y` | It is the ü of `nü`, written without its dots | `ju` with `zhu`; `lü` with `lu` |
| The three vowels written `i` | `ni`, `zi` and `zhi` end differently | `xi` with `si` with `shi` |
| `e` and `o` | Each stands for several vowels | `ge` with `gen` with `gei`; `bo` with `duo` |
| `ian`, `üan` | The `a` is not the `a` of `an` | `tian` with `tan` |
| `y` and `w` | They stand in for `i`, `u`, `ü` when there is no opening consonant | `yan` with `tian`; `wen` with `lun` |

A contrast is run only between sounds the learner is firm on by ear and whose spellings have
both been shown.

**No English.** A sound is never described through an English sound, not even to say what it
is not. The contrasts are between Mandarin sounds. If learners turn out to misread the
letters all the same, the plan is to be changed; an explicit comparison with English is the
alternative held in reserve.

**The written tone is the dictionary's.** 你好 is said with a second tone and a third, and
written with two third tones. The first time a word like that is spelled, a short lesson
shows the tones as said beside the tones as written, on that word and a few others. The
rule is shown by those examples and is not stated: file 07 writes no instruction. Typing uses the written tone throughout.

### 4.11 The `spell` skill

Whether a learner can spell a sound is not the same as whether they can hear it. A learner
with a good ear who misspells should not have their listening marked down. So spelling is
its own skill, `spell`, defined in file 00: given a sound, its spelling, typed with its
tone. It is a tool skill. It is tracked on sounds only, exists only once the pinyin tool is
on, belongs to no family, does not appear in the map's views, and does not count as
unsettled.

**The exercise.** A syllable is played, said alone. The learner types its letters and gives
its tone by cycling the pitch shapes, then confirms. A neutral-tone syllable is never said
alone: it is played in a frame, after a carrier syllable the learner has met (file 05),
and the learner spells the second syllable and leaves it with no mark, which is how the
neutral tone is written. Such a sound is not asked while no carrier of its frames is met
(file 02). A sound is
asked only when it meets all three of these:

- the learner is firm on it by ear;
- it appears, exactly as written, in a word whose spelling has been shown;
- its spellings have all been shown.

The second condition matters for tone changes. 你好 is said with `ní` and written `nǐ`.
Unless some spelled word is actually written with `ní`, the learner is never asked to spell
it.

**Scoring** (`spell.syllable`). The typed letters must be exactly the syllable as pinyin
writes it, and the tone must match. `liou` for `liu` is wrong, and so is `jv` for `ju`. `ü`
may be typed as `v` only where pinyin writes the dots, in `nü` and `lü`. A syllable with
the `r` ending is typed as it is written, `nar`. Typing `naer` is a habit of the candidate
bar (4.12) and is wrong here, where the question is how the syllable is written. The result says
whether the beginning, the rest or the tone was wrong, and, when what was typed is itself
a real syllable, records a mix-up between the two sounds, which is how a trap from 4.10
comes back as a contrast. One answer records none: a toned sound left with no mark, where
the tone may only have been forgotten (4.12). Its result names no other sound. A typed
answer's `device` signal is `keys`.

Guessing a syllable and its tone by chance is close to impossible, so one right answer
proves the item.

Other spelling steps, such as seeing a spelling and choosing the clip that matches, are
practice and are not interpreted.

### 4.12 The candidate bar

The bar follows mainstream pinyin input methods, so that what the hand learns here works
elsewhere.

| Key | Does |
|---|---|
| Letters | Add to what has been typed. `v` is ü in `nü` and `lü`; after `j`, `q`, `x`, `y` it is typed `u`, as it is written. |
| `'` | Marks a syllable boundary where two readings are possible (`xi'an`). |
| Space | Takes the highlighted candidate. |
| `1` to `9` | Take a candidate by its position. |
| Arrow keys | Move the highlight. `[` and `]` turn the page. |
| Tab | Cycles the tone of the current syllable through the pitch shapes, narrowing the candidates. The cycle has five places: no mark, where it starts, and the four shapes. Shift with Tab goes back. Option with Tab goes forward exactly as Tab does, which is the key macOS uses for this. |
| Delete | Removes the last letter. |
| Escape | Clears what has been typed. With nothing typed it pauses, as everywhere in a lesson (file 07). |

- No mark means different things in the two places it can be typed. In the bar it leaves
  the tone open: words in every tone are offered, those said in the neutral tone among
  them. In the `spell` exercise it is an answer: the neutral tone, which pinyin writes
  with no mark.
- So a tone is optional in the bar, and every `spell` answer carries one of the five. An
  answer left with no mark to a sound that has a tone is wrong on its tone. It records
  no mix-up, since the tone may only have been forgotten.
- Tone digits are never typed. On real input methods the number keys choose a candidate, so
  a habit of typing `ni3` would pick the third candidate there.
- Candidates are the words whose spelling has been shown and whose written pinyin begins
  with what has been typed, syllable by syllable. Commonest first. A word the learner has
  not been shown the spelling of does not appear.
- A syllable with the `r` ending matches in two ways: as it is written (`nar` for 哪儿),
  and with the `r` typed out as a syllable of its own (`naer`). Input methods take the
  second, since 儿 on its own is typed `er`, and many take the first as well. The bar
  takes both.
- First-letter abbreviations are not supported.

### 4.13 Keys in a typing context

- **Letters are letters.** In a typing context `Z` and `Q` type themselves. Removing is
  Delete, "don't know" is `/`, and the key card is still `` ` ``. Confirming a typed
  syllable is Return or Space, as in an input method; Shift is not "done" here. Since
  Space confirms, "hear it again" is `;` here, and marking a clip as seeming wrong is
  `\`, since `F` and `J` are letters (file 07).
- **The system's own input method must stay out.** If the learner's active input source is
  itself a Chinese or Japanese input method, it would normally intercept the keys. WebKit's
  source shows it does not when the focused element is not editable. The typing field is
  therefore a focusable element that is not a text field, and draws what has been typed
  itself. Read in source; not run.
- **Which key was pressed.** In a typing context every key is read as the character it
  produces, "don't know" included: it is whichever key types `/` on the learner's layout.
  Reading it by position would make the letter `z` give up the question on a Dvorak
  keyboard. Only on the writing pad and the palette, where no letters are typed, are the
  action keys read by position.
- **When an input method takes the keys anyway.** Some input methods mark key presses as
  theirs even on an element that is not editable. The typing field then does not guess
  letters from key positions. It stops, and a notice asks the learner to switch to a Latin
  input source.
- **Handled keys are consumed**, so that the web view neither moves focus on Tab nor sounds
  the system's alert for an unused key.

### 4.14 Settings and starting values

| Setting | Start | Used in |
|---|---|---|
| Palette size | 8 | 4.4 |
| `pause_ms` | 1000 ms, as on the pad | 4.6 |
| `spell_floor` | 0.85 | 4.9 |
| `spell_new_max` | 3 | 4.10 |

### 4.15 The shared example

- **好 is introduced.** Among the steps the lesson engine may use is watching it built:
  `build_reveal` gives side by side, 女 then 子.
- **好 is asked.** The picture for "good" appears. `build_begin` returns eight tiles: 女 and
  子; then 了, which the learner once took for 子; and five more chosen by the rules of 4.4.
  The pad has been held since the loop began (file 07). The learner touches the top-left
  of the trackpad, sees the side-by-side diagram light, and lifts. Two slot outlines
  appear at the centre, with the tiles round them. They touch, slide to 女, lift; touch,
  slide to 子, lift; tap Shift.
- **Scored.** Three decisions, all right. One correct build proves `char:好`, `assemble`.
  Nothing changes for `write`.
- **Had they chosen 了.** The second slot is `wrong_part`. The score is two thirds, the
  answer is wrong, and a mix-up between 了 and 子 is recorded again. The pad shows 好 coming
  together and sets 了 beside 子.
- **你.** Its second piece, 尔, appears in no other tier-1 character. It is a one-off piece:
  it came with 你 when 你 was taught, it is the tile `piece:你:1` when 你 is built, and it is
  tracked nowhere. If 人 is on the palette and chosen for the first slot, that is the `form`
  error, and the pad shows 人 narrowing into 亻.
- **你好 as a word** is two building questions, 你 and then 好.
- **Pinyin.** Months in, the learner opens search and turns the tool on. 你好 has oral
  confidence of 0.9, so its spelling may be shown: `nǐ hǎo`, under the two pitch shapes.
  Because it is said with a second tone first, the short lesson on written tones runs. 吗,
  met last week, has no spelling anywhere yet: the pattern that uses it is not yet firm by
  ear.
- **Spelling a sound.** A clip of `hǎo` said alone plays. The learner types `h`, `a`, `o`,
  presses Tab three times to reach the dipping shape, and confirms. `sound:hao3`, `spell`
  is proved. Their `listen` for it is untouched either way.
- **Finding a word.** In search they type `nih`. The bar shows 你好, and Space takes it.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| The pad's capture layer for choosing tiles | One way of reading the trackpad for the whole program; no cursor | File 03; Apple's own trackpad handwriting picks candidates by position | Mouse clicks |
| Slots and pieces from file 01's data, not from a second decomposition source | One source of structure for handwriting, building and the map | Research pass measured it on tier 1 | None needed |
| No pinyin library | Candidates come from a few thousand stored readings by prefix; turning a tone number into a mark is a small function | Research pass | `pinyin-tone2` (MIT) for conversion |
| No list of valid syllables from outside | The syllables that exist are those of the built words; the research found no single open list | Research pass | A table from the dictionary's readings |
| A typing field that is not a text field | Keeps the system's input method from intercepting keys | Research pass: WebKit source. Not run. | Read keys in the native layer, as the pad could |

## 6. Failure cases

| Case | What happens |
|---|---|
| A character's pieces are not all met | It is not asked by building. Handwriting is used. |
| Fewer than eight met pieces exist to fill a palette | The palette is smaller, the guess chance is declared from its real size, and the item may need a second right answer to be proved. |
| Two characters have the same pieces in the same arrangement | Cannot reach a lesson: file 01's build stops on it until a curation line settles which description is wrong, as for 我 and 找. Two characters that differ in one piece, such as 他 and 她, are told apart by the prompt's meaning. |
| The trackpad cannot be read | Tiles are chosen with the mouse. |
| The learner lifts on the wrong tile | They remove it with the remove key. It counts as an undone piece. |
| The pinyin tool is off | No spelling appears anywhere, and search works by browsing. |
| A word's oral confidence falls after its spelling was shown | The spelling stays available. |
| The system's input method intercepts keys after all | The typing field stops and a notice asks the learner to switch to a Latin input source. It does not guess letters from key positions. |
| A typed syllable is not a real syllable | It is wrong, the result says which part did not match, and no mix-up is recorded. |
| A learner still reads the letters with English values | The mix-up record shows it as repeated confusions on the trap sounds. The teaching plan in 4.10 is then revisited. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| Touch, slide and lift on the ring is quick and accurate with an unseen finger | Hands-on test 1, extended to the ring of file 07's stage | Larger tiles, or keys for tiles |
| Building helps the learner later, beyond the building skill itself | Compare recall of characters practised with and without building, on real use | Use it for introduction only |
| Generic slot outlines do not confuse | Real use | Show true proportions from the start |
| Wrong tiles drawn from mix-ups and lookalikes are harder than random ones without being unfair | Error rates by kind of wrong tile | Rebalance the order of preference |
| One-off pieces, untracked, do not leave gaps in what the learner can write | Handwriting part scores on characters with a one-off piece | Track the common ones |
| An oral confidence of 0.85 is the right moment for a word's spelling | The learner's own sense of readiness; pronunciation scores before and after | Move the floor |
| Spelling learned through known words, in no fixed order, covers the letters without leaving holes | Which spellings remain unmet after the first hundred words | Add words chosen to fill them |
| Contrasts between Mandarin sounds are enough to stop English letter habits | Mix-ups on the trap sounds | Compare with English explicitly, as held in reserve |
| A focused element that is not editable receives plain key events under any input source | Scaffold, with a Chinese input source active | Read keys natively |
| Consuming handled keys prevents the system alert sound | Scaffold | Read keys natively |

## 8. Build steps and acceptance checks

`build_reveal` is built at step 3 of the overview's build order, ahead of the rest of
this module, because file 07 uses it when it introduces a character. It only reads file
01's data.

1. **Arrangements.** The chooser shows the same diagrams in the same places for every
   question. An arrangement unused by the content is blank. A three-stack described either
   way scores as right.
2. **Palette.** Every tile is a met piece. The right pieces are always present. A palette
   for 好 after a recorded mix-up of 了 for 子 contains 了. The same question ID gives the
   same palette and order on every try. Where both forms of a part are met, the other form
   appears. The answer's `palette` lists the tiles in the order of the ring's places,
   clockwise from the top left.
3. **Choosing.** A touch lights a tile, sliding moves the light, lifting chooses. A second
   finger chooses nothing. The cursor is hidden throughout and returns on Escape. A
   character built by touch carries the `device` signal `trackpad`, one built by clicking
   `mouse`, and a typed spelling `keys`.
4. **Slots.** They fill in writing order. A nested character is completed by dividing a
   slot, with `D` or `K`, and the remove key takes that division back. A built character
   is not submitted until marked done.
5. **Scoring.** The right answer scores 1. A wrong piece, a wrong form, swapped pieces and a
   wrong arrangement each give their own error. 水 for 氵 is `form`, not `part`. With a
   wrong arrangement the pieces are still compared.
6. **Evidence.** A correct build changes `assemble` for the character and nothing else. A
   two-character word produces two attempts. A specific wrong tile adds a mix-up, unless
   either piece is a one-off piece.
7. **One-off pieces.** 你 is built with 亻 and its one-off piece. That piece has no node, no
   state and no cost. A character with a one-off piece is not offered for building before
   it has been taught or proved by handwriting. One the learner has only read is not
   offered.
8. **Spelling gate.** With the tool off, no command returns a spelling. With it on,
   `spell_show` refuses a word under the floor and serves one above it. A word once shown
   stays available after its confidence falls. A grammar word is served to a learner who
   has never used the microphone, once a pattern that uses it is firm by ear.
9. **Spelling lessons.** `spell_next` never brings more than `spell_new_max` new spellings.
   A contrast runs only between sounds firm by ear and already spelled. The lesson on
   written tones runs the first time a word with a tone change is spelled.
10. **The `spell` skill.** A misspelled syllable lowers `spell` for that sound and leaves
    `listen` unchanged. A wrong answer that is itself a real syllable records a mix-up.
    `spell` never appears in a family view or in the count of unsettled nodes. `ma` left
    with no mark is right for the neutral sound of 吗, heard in a frame, and wrong for
    `sound:ma1`, where it records no mix-up. The neutral sound is not asked while no
    carrier of its frames is met.
11. **Candidate bar.** `nih` offers 你好 once its spelling has been shown and not before.
    Space takes the highlighted candidate; `2` takes the second. Tab narrows by tone, and
    with no mark words in every tone are offered. A digit is never read as a tone. `nar`
    and `naer` both offer 哪儿. In the `spell` exercise `nar` with the third tone is right
    for `sound:nar3`, and `naer` is wrong.
12. **Keys.** With a Chinese input source active, either the letters arrive as typed or the
    field stops with its notice. It never guesses letters from key positions. On a
    Dvorak layout the key that types `/` gives "don't know" and the letter `z` types
    itself. Tab does not move focus. No alert sounds. In a typing context `;` plays the
    clip again, `\` opens the marking card, and Escape clears what was typed and pauses
    only when nothing is typed. `spell_askable` returns a sound once it meets the three
    conditions of 4.11, and no longer once it has been asked.

## 9. Carried forward

- **File 01**, revision 7: tracked parts against one-off pieces; the `piece` table and the
  slots of each character; squeezed forms linked only to tier-1 characters; lookalikes among
  parts; the corrections the measurement turned up; the list of misleading spellings in
  `phonology.toml`; the `pinyin` call.
- **File 02**, revision 4: a one-off piece costs nothing; a built word is one question per
  character; the `spell` skill kept out of families and of the unsettled count; the event
  that a spelling was shown; follow-ups for building errors.
- **File 03**: the key card moves to the `` ` `` key, because Tab is the tone key when
  typing.
- **File 07**, now written, settles: when building is used in an introduction and as a
  question; the prompt that tells apart two characters with the same sound, which is the
  picture; how a spelling lesson, a contrast and the written-tone lesson look; and the
  look of the palette, the diagrams and the candidate bar. It puts the palette on the
  ring of its stage, the diagrams in two rows with the prompt between them, and the word
  being built at the centre, and it moves dividing a slot from Space to `D` and `K`. A
  spelling lesson is a run of its own, offered from the opening screen while the tool is
  on.
- **File 08**: search and destinations through the candidate bar; where the pinyin tool is
  turned on.
- **File 09**: whether a technical field proposes the pinyin tool, and how English lookup
  sits beside it.

## 10. Change log

- First draft, after two research passes and two rounds of questions.
- After a consistency audit of files 00 to 04:
  - The palette is fixed by the question's ID, which tries share; the attempt's ID differs
    for each try. Tiles can be reused, for characters that repeat a piece, and the guess
    chance is recomputed. `changes` does not apply to building. No mix-up is recorded for a
    one-off piece.
  - The test for showing a spelling is stated as this module's own: listening firm, and
    speaking too if it is practised. It no longer cites a family value that works
    differently.
  - Spelling works from the written syllable only. A sound that exists only through a tone
    change is not asked. Illegal spellings are wrong.
  - In a typing context every key is read by the character it produces. Option with Tab
    goes forward. When an input method takes the keys, the field stops instead of guessing.
  - Two characters with identical pieces cannot reach a lesson; the build stops first.
- After the follow-up check on that audit (points C1, C7 and C8) and an independent read of
  the fixes:
  - Acceptance check 2 names the question ID, and check 12 allows the field to stop with
    its notice. `steps` no longer claims to record changes of mind, which do not apply.
  - A syllable with the `r` ending is one written syllable. The candidate bar takes `nar`
    and `naer` for 哪儿; the `spell` exercise takes the written form only.
  - `tiers` added to the graph calls.
  - A grammar word's spelling follows the `listen` of a pattern that uses it. As written
    before it followed reading aloud alone, which a learner without the microphone never
    practises.
  - "No record mentions a one-off piece" was too strong: a built answer names the tile
    placed. What holds is that no state and no mix-up is kept for one.
  - A one-off piece counts as met when its character was taught or proved by handwriting,
    not when it was only read. `dependents` added to the graph calls, for the patterns
    that use a grammar word.
- After file 05: a neutral-tone sound is spelled from a frame, since it is never played
  alone. The tone cycle has a fifth place, no mark, for the neutral tone.
- After a second independent read, of files 00 to 05 together:
  - No mark leaves the tone open in the bar and is the neutral tone in the `spell`
    exercise. As first written the two could not be told apart. A toned sound left
    unmarked is wrong on its tone and records no mix-up.
  - A neutral-tone sound is not asked while no carrier of its frames is met. The `spell`
    and bar checks cover the fifth place.
  - `meanings` added to the graph calls, for telling a grammar word.
  - The device a character was built with is the attempt's `device` signal. It is listed
    among the signals and checked; a typed spelling carries `keys`.
- After file 07:
  - The palette's eight tiles stand on the ring of file 07's stage, round the character
    as it takes shape, where they had been two rows of four. The arrangement diagrams
    keep their two rows of six, now along the top and bottom edges with the prompt
    between them.
  - Dividing a slot is `D` or `K`. Space is "hear it again" everywhere in a lesson, and
    `;` where Space confirms what was typed.
  - The word being built stands at the centre of the ring, not above the pad.
  - The worked example no longer has the learner tap Shift to begin: in a lesson the pad
    is already held.
  - After two independent reads of file 07's first draft: the remove key also takes back
    a slot's division; the palette's order is the ring's; Escape clears what was typed
    and pauses only when nothing is; the preference `pinyin.use` is named; the lesson on
    written tones states no rule; the tone marks are no longer said to be the pitch
    shapes drawn small, which the third tone's is not.
  - After a confirming read of file 07: `spell_askable`, since file 07 asks the sounds
    that newly qualify and no command named them; the core reads a build's touches
    itself, where this file still had the web view sending them; building has no digit
    keys.
