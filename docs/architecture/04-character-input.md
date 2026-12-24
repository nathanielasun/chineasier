# 04 Character input: building from parts, then pinyin

Shared names come from [00-contracts.md](00-contracts.md). Which characters split, and into
what, is decided in [01-knowledge-graph.md](01-knowledge-graph.md). What an answer means is
decided in [02-learner-model.md](02-learner-model.md). The trackpad is read as
[03-writing-pad.md](03-writing-pad.md) describes. This file defines the two ways of entering
a character without handwriting it: building it from its parts, and, much later and only as
a tool, typing its pinyin.

Decisions taken for this module:

| Topic | Decision |
|---|---|
| What building is for | A lighter kind of production than handwriting: which pieces make a character and where they go. It counts toward the `assemble` skill only, never toward handwriting or reading. |
| Choosing | With the trackpad, as on the writing pad: touch, the tile under the finger lights up, slide to adjust, lift to choose. No cursor. A mouse click is the fallback. |
| Order | The arrangement first, then the slots in the order they are written. One level at a time: a part that is itself a character is placed whole. |
| Arrangements | The same diagrams every time, in the same places. A nested character is done in two steps. |
| Palette | Up to eight tiles: the right pieces and wrong ones chosen to test real confusions. Every tile is a piece already met. |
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
- Search on the map, which uses the candidate bar (file 08 section 4.14), and the finding
  of a technical term by its English, which uses it too (file 09 section 4.9).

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
| `arrangement` | The arrangement as finally chosen: the diagram alone where no slot was divided, and otherwise in the form of file 01's `slots`, as `⿰[0]⿱[1.0][1.1]` for one piece beside two stacked. |
| `slots` | What was placed in each slot at the end, by the slot's path in that form. No slot is empty: an answer is not taken with one unfilled (4.5). |
| `steps` | Every choice and removal in order, each with `t`, its time since the first touch, and its `kind`. `arrange` has `value`, the diagram chosen, and `slot`, the path of the slot it divides, left out for the outer arrangement. `place` has `slot` and `piece`. `remove` takes back the last thing done, and `clear` everything. This is where undone pieces and restarts are counted from. |
| `palette` | The tiles offered, up to eight, in the order shown around file 07's ring, clockwise from the top left. |
| `arrangements_shown` | How many arrangement diagrams were on offer, for the guess chance. |
| `touches` | Every touch of the answer in order, as file 07 section 2.1 defines the field for a chosen answer, a touch the system cancelled included. Left out of the example above. |

A one-off piece has no node. It is named `piece:` followed by its character and its path, as
file 01 defines.

Whether the tiles were chosen with the trackpad or the mouse is not in the response. It is
the attempt's `device` signal (file 00 section 5.6), which file 02 reads to keep a pace
for each.

### 2.2 The result of scoring a built answer

The scorer is `build.parts`. Its `detail`:

| Field | Meaning |
|---|---|
| `arrangement_ok` | Whether the arrangement, nesting included, was right, after flattening (4.2). |
| `slots`, where the arrangement was right | One `{ path, expected, given, verdict }` for each slot: the piece expected, the piece given, and `right`, `wrong_part`, `wrong_form` or `swapped`. |
| `pieces`, where the arrangement was wrong | Slots cannot then be compared one for one (4.6). Each entry is `{ piece, status }`. Each piece the character has is listed as `given` or `missing`, as many times as the character has it. Each piece given beyond those is listed as `extra`, or as `wrong_form` where it is the other form of a piece still missing. |
| `errors` | The kinds present: `arrangement`, `part`, `form`, `swap`. |
| `mixups` | The pairs to record as mix-ups, each as `{ expected, given }` (4.7). File 02 records these and no others. |

`build.parts` returns no attempt parts. A built character is evidence for that character
alone (4.7), so no part is listed and file 00's `ord` never arises. The same holds for
`spell.syllable`, whose answer is about one sound.

### 2.3 Spelling

Readings are already in the content (file 01). This module adds no table of its own.

- The list of misleading spellings (section 4.10) lives in `pipeline/phonology.toml`.
- That a word's spelling has been shown is an event in the learner's record (file 02).
- A typed spelling answer is the attempt's `response`, `{ letters, tone, keys }`:
  `letters` as they stood at confirming; `tone` from 1 to 4, or 0 for no mark; and
  `keys`, every key pressed, in order, as `{ t, key }`, with `t` in milliseconds from the
  start of the prompt and `key` the character typed or the key's name.
- The scorer is `spell.syllable`. Its `detail` is `{ wrong, typed }`: `wrong` lists which
  of `beginning`, `rest` and `tone` did not match, and `typed` is the sound that was
  typed where it is a real one whose mix-up is to be recorded, and otherwise null (4.11).

### 2.4 Settings

Named values in one table (section 4.14). Whether the pinyin tool is on is the
preference `pinyin.use`, `off` by default, kept through file 02's preference commands.
The preference `pinyin.mentioned`, `off` by default, is set to `on` by whichever screen
makes the one mention of the tool (4.9), so that it is made once.

## 3. Interfaces

### 3.1 Building

| Command | Does |
|---|---|
| `build_begin(question_id, char)` | For a character ID, chooses the palette and returns `{ tiles, diagrams, guess_chance }`. `tiles` are the tiles actually offered, up to eight, in the ring's order, each `{ piece, strokes }`, with the strokes to draw it as file 03's `ink_reference` gives a character's. `diagrams` are the twelve places of the two rows, the top row first and each from the left, each a diagram or null for a blank place; the twelfth is always blank. `guess_chance` is the figure to declare (4.6). Does not return the answer. **Called once for a question**, when it is first shown. Every try of the question uses what that one call returned, which the lesson engine keeps with the step in hand (file 07). |
| `build_score(response, char)` | `{ score, correct, detail }` for a built answer (2.2). A pure function. |
| `build_reveal(char)` | The character's true arrangement, slots and pieces, for showing after an answer and for introducing a character: `{ arrangement, slots }`, with each slot as `{ path, piece, box, strokes }`. `path`, `piece` and `box` are as file 01's `slots` call gives them, and `strokes` are the piece's own inside the character: the rows of file 01's `strokes(char)` whose `part_path` is the slot's `path` or lies beneath it. Null for a character that cannot be built (4.1). |

Touches come through file 03's capture layer, which file 07 holds for the whole of a
lesson with `pad_enter` and `pad_leave`. The layer is the same as for writing; only what
is done with a touch differs. The core reads each touch itself, as file 03 delivers it
inside the core, and keeps the answer's `steps` (file 07 section 4.3). The web view sees
the same touches on `pad_stream`, and uses them only to light the tile under the finger.
Building has no keyboard fallback: without the trackpad it is done with the mouse.

### 3.2 Spelling

| Command | Does |
|---|---|
| `spell_allowed(word, availability)` | Whether the word's spelling may be shown now (section 4.9): true or false. |
| `spell_show(word, availability)` | The permitted word's pinyin with tone marks: a list of its written syllables in order, as text. Null where the spelling may not be shown. Preparing this text changes no exposure. |
| `spell_score(response, sound)` | `{ score, correct, detail }` for a typed syllable (2.3). The score is the share of beginning, rest and tone that matched, and the answer is correct when all three did. A pure function. |
| `spell_candidates(letters, tones)` | The IDs of the words that match what has been typed, commonest first, for the candidate bar. Only words whose spelling has been shown. `letters` is the text typed, with any `'`. `tones` has one entry for each syllable typed so far: 1 to 4, or null where the tone is left open (4.12). |
| `spell_next(n, availability)` | The IDs of up to `n` words, in the order to show them: words whose spelling is eligible and not yet shown, and whose prompt can be presented. Together they bring at most `spell_new_max` new spellings, or it is the one word of the fallback (4.10). |
| `spell_askable(availability)` | The IDs of the sounds whose first `spell` question meets 4.11 and has playable audio. A neutral-tone sound needs a playable frame with a met carrier. |

`availability` is three tests that the Rust caller passes in, each answering yes or no
for an ID: whether a word's presentation can be played, whether a sound's question can be
played, and whether a word's spoken skill can be assessed now (4.9). File 07 answers them
with its ordinary prompt checks, including the utterance's proof, the device and the
service, and leaving out queue priority and the spacing since the last trial. The
spelling module uses the answers without calling the lesson engine.

### 3.3 What this module calls

- The `graph` crate (file 01): `node`, `tiers`, `tier_nodes`, `full_form`,
  `squeezed_forms`, `parts`, `pieces`, `slots`, `strokes`, `lookalikes`, `hint`, `sounds`,
  `close_sounds`, `pinyin`, `frames`, for the carriers a neutral-tone sound's listening
  question needs (4.11), and `meanings` and `dependents`, for whether a word is a grammar
  word and which patterns use it (4.9). The search of the fields sheet is file 09's
  `field_find` (its section 3.3).
- The learner model (file 02): `learner_confusables`, `learner_confidence`,
  `learner_preference_get`, and `learner_spelled` for the words whose spelling has been
  shown. File 07 records that a spelling was shown, after it is drawn.

## 4. Internal design

### 4.1 Which characters can be built

A character can be built when every stroke belongs to one of its pieces and it has at least
two of them (file 01). Measured on tier 1: 268 of 372 characters. File 01 works the whole
of this section's rule out once for each character, the exclusions below included, and
stores the outcome as `char.buildable`. That one flag decides whether `assemble` is
tracked for the character (file 00) and whether a building question may be asked of it.
No other test is made anywhere, so a character can never have the skill and no
question, or the reverse.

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
describing a three-stack is right. A three-stack can therefore be given in three ways:
with its own diagram, or with the two-stack diagram and either of its slots divided in
two again. The guess chance counts all three (4.6).

### 4.3 Slots and their order

- Once an arrangement is chosen the pad shows its slots as plain outlines, in generic
  proportions, which the web view holds for each diagram. The character's true proportions
  are shown only after the answer, so the outline does not hint at which pieces fit.
- Slots are filled in the order they are written. The learner does not pick a slot; the
  next empty one takes the next tile. This teaches the order along the way.
- A part that is itself a character is placed whole. 想 is 相 over 心. 相 as 木 beside 目 is
  a different question.

**Which slot is next** is settled level by level: for the outer diagram, and again for
each slot that is divided. A slot that has been divided is always finished before the
next one begins.

- **Where the diagram chosen at a level is the one the character has there**, the order
  is read from the character: the slot whose first stroke comes earliest is first.
- **Where it is not**, the slots on the pad are not slots of the character, and no
  stroke says which of them comes first. Each diagram then has a fixed order, the one
  in which such an arrangement is usually written.

| Diagram | Fixed order |
|---|---|
| ⿰, ⿲ | Left to right |
| ⿱, ⿳ | Top to bottom |
| ⿴, ⿵, ⿷, ⿸, ⿹ | The outside, then the inside |
| ⿶, ⿺ | The inside, then the outside |

**The order must not give the arrangement away.** For most characters the two rules give
the same order, so where the first tile lands says nothing about whether the diagram was
right. A few characters are written against their diagram's usual order. 这 and 起 are
both wrapped from the lower left; the wrapping piece of 这 is written last, as the table
has it, and that of 起 is written first. When 起 is asked and the learner chooses that
diagram, the first tile lands outside, where it would not for a wrong guess of the same
diagram. A learner who sees that knows the arrangement is right. So for such a
character the arrangement counts for nothing in the declared guess chance (4.6). Check 4
lists these characters, by diagram.

### 4.4 The palette

Up to eight tiles, set on the ring of file 07's stage: the four corners and the four edges
of the trackpad, with the character taking shape at the centre. Each tile is drawn from
strokes: a tracked part from its own reference strokes, a one-off piece from the strokes
it has inside its character.

The right pieces go in first. The remaining tiles are wrong ones, taken in this order of
preference until there are eight or no met piece is left (section 6):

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
- **The palette is chosen once**, when the question is first shown, and every try sees
  it: the same tiles in the same places. A wrong tile at the first try is recorded as a
  mix-up at once (4.7), and the first of the preferences above draws on that record. A
  palette chosen afresh for the second try could therefore differ from the one the
  learner had just answered on. So `build_begin` is called once for a question, and what
  it returned serves every try (3.1).
- Tiles are placed in an order that does not depend on which are right. It is a shuffle
  seeded by the question's ID, which all the tries share and no other question has.
- **No two tiles on a palette look alike.** Tiles are compared by glyph: a tracked part's
  own, and for a one-off piece the `glyph` file 01 keeps for it. File 01 stores that glyph
  after its part-ID rule, so the two can be compared as they stand. A candidate whose
  glyph is already on the palette is passed over and the next is taken. Under file 01's
  rules a one-off piece cannot share a glyph with a tracked part, since a piece that two
  characters share is tracked. The rule is here so that a slip in the data can never set
  two identical tiles, one right and one wrong, in front of the learner. `build_score`
  compares pieces by the same glyph, so a tile is never wrong for looking exactly like the
  piece expected.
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
A touch that the system cancels, which file 03 delivers as `cancel` and not as a lift,
chooses no tile and no diagram, as file 07 lays down for every choice. The lit tile is
the one under the touch's last sample before the lift: the lift's own position is not
read (file 07 section 4.3).

Keys, matching the pad's wherever the action is the same:

| Action | Left side | Right side |
|---|---|---|
| Done | Left Shift, tapped alone | Right Shift, tapped alone |
| Remove the last thing done: a piece placed, or a slot's division | `Z` | Delete |
| Clear and start again from the arrangement | Shift + `Z` | Shift + Delete |
| Divide the current slot | `D` | `K` |
| "Don't know" | `Q` | `/` |
| Show or hide the key card | `` ` `` | `` ` `` |
| Pause, and pressed again, leave (file 07 section 4.2) | Escape | Escape |

Space plays the prompt's clip again, as everywhere in a lesson (file 07), which is why
dividing a slot is on `D` and `K`.

A filled character is not submitted until the learner marks it done. They may look at it
and change a piece first. "Done" with a slot still empty is ignored, as it is on the pad
with nothing written.

**A word** is built as one question for each of its characters, in order. The word stays
in view at the centre of the ring, under the picture: characters already built in black,
the one being built as its slots, and the rest as empty boxes (file 07).

**With a mouse.** Clicking a diagram or a tile chooses it. Everything else is the same.

### 4.6 Scoring a built character

`build_score` compares the response with the character's true arrangement and pieces.

- **Decisions.** The arrangement, nesting included, is one decision. Each slot is one.
- **Score** is the share of decisions that were right. It is always out of the
  character's own decisions, one for the arrangement and one for each of its slots,
  however many slots the diagram that was chosen had.
- **Correct** means every decision was right.

| Error | Meaning |
|---|---|
| `arrangement` | The wrong arrangement, or a slot divided that should not be, or the reverse. |
| `part` | A slot holds a piece that does not belong in that slot, and the two are not swapped: one the character does not have, or one it has in another slot, as 女 and 女 for 好, or 子 and 了. |
| `form` | A slot holds the right part in the wrong form: 水 for 氵. |
| `swap` | Two right pieces, each in the other's slot. |

When the arrangement is wrong the slots cannot be compared one for one. The pieces are then
compared as a multiset, each piece counting as many times as the character has it, so the
result still says which pieces the learner knew.

- 朋 is 月 twice. One 月 given under a wrong arrangement leaves one 月 `missing`. Compared
  as a plain set, the single 月 would have passed for both.
- A piece given beyond what the character has is `extra`, or `wrong_form` where it is
  the other form of a piece still missing.
- The arrangement decision is wrong. Of the slot decisions, as many count as right as
  there are pieces `given`. 朋 built as 月 over 月 scores two of three. 好 built as 女 over
  了 scores one of three.
- Pieces are compared by glyph, as the palette's tiles are (4.4).

**Guess chance.** A guess has to get the arrangement right, and then every slot.

- **The slots.** Each takes one of the tiles shown, and a tile can be used again. So the
  chance is one over the number of tiles, for each slot.
- **The arrangement.** One over the number of diagrams shown, taken once for each way
  the character's arrangement can be given (4.2): once for most characters, three times
  for a three-stack or three in a row. A way that takes two choices is counted as if it
  took one, and the second choice of a nested arrangement is not counted at all. Both
  overstate the chance of a guess, which is the safe side. The figure is never taken
  above 1.
- **A character written against its diagram's order** shows, by where the first tile
  lands, that the arrangement was right (4.3). For it the arrangement counts for
  nothing, and the chance is the slots' alone.

| Character | Ten diagrams, eight tiles |
|---|---|
| Two pieces | 1 in 640 |
| A three-stack | 3 in 5,120 |
| Two pieces, written against its diagram's order | 1 in 64 |

`build_begin` works the chance out from what it is about to show and returns it, and the
lesson engine declares it on each attempt. One correct build then proves the item under
file 00 section 5.4 whenever that chance is below one in a hundred. For example, with ten
diagrams and four tiles, two ordinary slots give one in 160. If the filling order gives
away the arrangement, the same tiles give one in 16. Each later correct first try uses
the chance of its own palette.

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
  expected, which feeds later palettes. The scorer names the pairs, as `mixups` in its
  detail, and file 02 records those and no others:
  - a slot judged `wrong_part` or `wrong_form` gives the pair of that slot;
  - a `swapped` slot gives none. Both pieces belong, and what was wrong is where they
    went;
  - under a wrong arrangement there are no slots to pair by. A pair is named only where
    exactly one piece is `missing` and exactly one other piece was given in its place,
    so that there is no doubt which was taken for which.
- No mix-up is recorded when either of the two is a one-off piece: a one-off piece has
  no node, no state is kept for one, and the mix-up record never names one. The answer
  itself still names the tile that was placed.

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
  knew what the piece is. The two are kept apart in the result and in the correction.
- The mix-up record has no mark for the kind and needs none. File 02 keeps a pair of
  nodes and a skill. A pair that file 01 joins by `form_of` is a mix-up of form, and any
  other pair is a mix-up of pieces, so the pair itself says which it was.
- File 01 links a squeezed form to its full character only when that character is in tier
  1. Where it is not (辶, 纟, 艹), the squeezed form stands on its own, with its own meaning
  hint, and has no other form to confuse it with.

### 4.9 Pinyin: what it is for, and when a spelling may be shown

The program teaches sound by ear. Pinyin is kept out of the way until the learner has a
practical use for it.

**The tool is off to begin with.** The default path never proposes it. It sits among the
program's tools, and the program mentions it once, at the moment the learner first opens
something that typing would help with: the search of the map's meanings sheet (file 08
section 4.14). A field of technical vocabulary does not call for the tool, since a term is
found by its English (file 09 section 4.9). Turning it on is the learner's act.

**A spelling follows the ear, word by word.** With the tool on, a word's spelling may be
shown when the word has high oral confidence. This module's test for that is its own, and
is not the oral value the map shows:

- the word's `listen` is firm, with confidence of at least `spell_floor`; and
- while the learner can be assessed on this word's `picture_say` and has practised
  `speak`, that skill has confidence of at least `spell_floor`.

**Why speaking need only be confident.** A spoken skill is slow to prove. A spoken answer
shows its tones and not its word, so a word of one syllable needs four right answers, and
file 02 counts its `speak` as proved only while its `listen` is (file 07). Had the second
condition asked for `speak` to be firm, a learner who had said a word once would wait for
three more spoken answers that a learner who never speaks is not asked for. The proof
that matters is already in the first condition. What the second adds is that the
learner's own saying of the word has not been found wanting, and confidence says that.

**With assessment unavailable**, use listening alone. Turning speech off, losing access
to the microphone, a service pause or missing proof for this utterance all suspend the
spoken confidence floor. It applies again to as-yet-unseen spellings when assessment
returns. A listening-qualified word remains subject to the rule that its spelling
lesson has a playable presentation.

The map's oral value works differently. With the microphone in use it counts an
unpractised skill as zero (file 02), which is right for a picture of what has been
practised and would be wrong here: it would hold a spelling back for a skill nobody had
asked about.

A grammar word has no listening or speaking skill of its own. Its ear is judged through
the patterns that use it, where what stands in for its understanding is tracked (file 00
section 4):

- the `listen` of a pattern that uses it is firm, with confidence of at least
  `spell_floor`; and
- while a `see_say` exercise through a playable phrase can assess the grammar word
  and the learner has practised its `read_aloud`, that skill has confidence of at least
  `spell_floor` (file 07).

So a learner without the microphone reaches a grammar word's spelling too.

- A word below the floor has no spelling anywhere in the program: not in a lesson, not in
  its detail view, not in the candidate bar.
- Once a spelling has been acknowledged as displayed it stays available with the tool
  on, even if the word later fades. File 07 records that acknowledgement idempotently.

**What typing is and is not.** Choosing a word from a candidate list shows that the learner
recognises it. It does not show they can produce it. Typing a word is therefore never
evidence for `write` or `assemble`, and gives no credit to reading.

### 4.10 How spelling is taught

**Through words already known by ear.** A spelling lesson takes a word that has just become
eligible, plays it, and lets its spelling appear syllable by syllable under the pitch shape
the learner already knows. The marks of the first, second and fourth tones are those
shapes drawn small. The third tone's mark shows the full dip and rise, which its pitch
shape draws only faintly, since a low tone is enough (files 06 and 07), and the neutral
tone has a shape and no mark. Each mark is shown beside its shape.

**A few new things at a time.** The things to learn are spellings as pinyin writes them:
the letters a syllable begins with, `y` and `w` included; the letters of its rest, so `iu`
and not the fuller form file 01 keeps for comparing sounds; and the tone marks. Everything
in this module works from the written syllable. File 01's normalised fields are never
shown, never typed and never used to decide what has been learned. A syllable with the `r`
ending is one written syllable, `nǎr`, which is how file 01's `pinyin` gives it; the `r`
is one more spelling to learn. A spelling is new until a word that has it has been shown,
which file 02's `spelled` events say: nothing else is recorded. `spell_next` orders
eligible words so that each brings as few new spellings as possible, a word with exactly
one new spelling first, and no spelling lesson introduces more than `spell_new_max`.

**One word always comes.** A first word cannot always keep under that limit. A syllable
brings its opening letters, its rest and its tone mark, so 好 alone is three new
spellings and 你好 is five. Held strictly, the limit would let a learner whose eligible
words each bring more than three, as most words of two different syllables do, never
see a spelling at all. So where every eligible word
would bring more than `spell_new_max`, `spell_next` returns the one that brings fewest,
alone, and that lesson shows it and nothing else. File 02 has the same rule for a loop:
one the learner asks for is granted while any candidate can be taught.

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
rule is shown by those examples and is not stated: file 07 writes no instruction. Typing
uses the written tone throughout.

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
neutral tone is written. First-time questions need playable audio and, for a neutral
sound, a met carrier with a playable frame. They also need all three learning conditions:

- the learner is firm on it by ear, where a question can reach that skill (below);
- it appears, exactly as written, in a word whose spelling has been shown;
- its spellings have all been shown.

**What the first condition claims, and where it is waived.** For a sound with a tone,
firm by ear says that its tone is heard, and no more: that is all the questions that
reach it can show (file 07 section 4.4). The learner's ear for its consonants and vowels
rests on the second condition. A word's spelling is shown only once the word itself is
firm by ear, and it was asked among the words that sound close to it. Where no question
can reach a sound's `listen` at all, the first condition is waived and the word's
standing carries it. That is a neutral-tone sound for which the build holds fewer than
two frames (file 01's `frames`): its listening question needs two carriers. Without the
waiver such a sound could never be spelled, whatever the learner studied.

The second condition matters for tone changes. 你好 is said with `ní` and written `nǐ`. Its
spelling therefore counts for the sound `nǐ` and not for `ní`: unless some spelled word is
actually written with `ní`, the learner is never asked to spell it.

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
- **On the map's fields sheet the bar lists technical terms by their English** (file 09
  section 4.9). What is typed there is English, and no spelling is involved. A space is
  part of the text, so Return takes the highlighted candidate where Space does elsewhere.
  Tab and `'` do nothing. The bar works there whether the tool is on or off.
- A syllable with the `r` ending matches in two ways: as it is written (`nar` for 哪儿),
  and with the `r` typed out as a syllable of its own (`naer`). Input methods take the
  second, since 儿 on its own is typed `er`, and many take the first as well. The bar
  takes both.
- First-letter abbreviations are not supported.

### 4.13 Keys in a typing context

- **Letters are letters.** A typing context is any step or bar in which the learner types
  letters: a spelling, and the candidate bar. There `Z` and `Q` type themselves. Removing
  is Delete, "don't know" is `/`, and the key card is still `` ` ``. Confirming a typed
  syllable is Return or Space, as in an input method; Shift is not "done" here. Since
  Space confirms, "hear it again" is `;` here, and marking a clip as seeming wrong is `\`,
  since `F` and `J` are letters (file 07).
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
| `pause_ms` | File 03's value | 4.6 |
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
  together and sets 了 beside 子. The second try shows the palette of the first, tile for
  tile: it was chosen once, before that mix-up was recorded.
- **你.** Its second piece, 尔, appears in no other tier-1 character. It is a one-off piece:
  it came with 你 when 你 was taught, it is the tile `piece:你:1` when 你 is built, and it is
  tracked nowhere. If 人 is on the palette and chosen for the first slot, that is the `form`
  error, and the pad shows 人 narrowing into 亻.
- **你好 as a word** is two building questions, 你 and then 好.
- **Pinyin.** Months in, the learner opens search and turns the tool on. 你好 has oral
  confidence of 0.9, so its spelling may be shown: `nǐ hǎo`, under the two pitch shapes.
  If no eligible word brings fewer new spellings than its five, it comes alone, though
  five is over `spell_new_max`. Because it is said with a second tone first, the short
  lesson on written tones runs. 吗, met last week, has no spelling anywhere yet: the
  pattern that uses it is not yet firm by ear.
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
| Fewer than eight met pieces exist to fill a palette | The palette is smaller, the guess chance is declared from its real size, and the item may need more than one right answer to be proved (4.6). |
| A character is written against its diagram's usual order | Where the first tile lands shows that the arrangement was right. The arrangement is left out of the declared guess chance, and a two-piece character of this kind is not proved by one right build (4.6). |
| The learner chooses a wrong arrangement | Its slots fill in the diagram's fixed order (4.3). The answer is wrong, and the pieces are compared as a multiset, so the result still says which pieces were known. |
| Two tiles would look the same | The second is passed over when the palette is chosen (4.4). |
| A wrong tile at the first try changes the mix-up record | The palette does not change: it was chosen once, when the question was first shown. |
| Every eligible word would bring more new spellings than `spell_new_max` | `spell_next` returns the one that brings fewest, alone. |
| The microphone is switched off after a word has been spoken | Speaking takes no part in the test for a spelling while it is off (4.9). |
| Two characters have the same pieces in the same arrangement | Cannot reach a lesson: file 01's build stops on it until a curation line settles which description is wrong, as for 我 and 找. Two characters that differ in one piece, such as 他 and 她, are told apart by the prompt's meaning. |
| The trackpad cannot be read | Tiles are chosen with the mouse. |
| The learner lifts on the wrong tile | They remove it with the remove key. It counts as an undone piece. |
| The pinyin tool is off | No pinyin is shown. Words on the meanings sheet are found by browsing. The fields sheet has its own English search (file 09 section 4.9). |
| A word's oral confidence falls after its spelling was shown | The spelling stays available. |
| The system's input method intercepts keys after all | The typing field stops and a notice asks the learner to switch to a Latin input source. It does not guess letters from key positions. |
| A typed syllable is not a real syllable | It is wrong, the result says which part did not match, and no mix-up is recorded. |
| A learner still reads the letters with English values | The mix-up record shows it as repeated confusions on the trap sounds. The teaching plan in 4.10 is then revisited. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| Touch, slide and lift on the ring is quick and accurate with an unseen finger | Hands-on test 1 found it so for marked places on the ring of file 07's stage: 39 and 40 choices of 40 were right, in 0.83 to 0.87 s at the median (file 07 section 7). Tiles drawn with their pieces were not tried | Larger tiles, or keys for tiles |
| Building helps the learner later, beyond the building skill itself | Compare recall of characters practised with and without building, on real use | Use it for introduction only |
| Generic slot outlines do not confuse | Real use | Show true proportions from the start |
| Wrong tiles drawn from mix-ups and lookalikes are harder than random ones without being unfair | Error rates by kind of wrong tile | Rebalance the order of preference |
| Each diagram's fixed order is the order most of the build's characters of that arrangement are written in, so that few are written against it | Check 4's list, counted by diagram | Turn a diagram's order round where the exceptions outnumber the rule |
| A learner does not use where the first tile lands to test an arrangement | The share of builds, on characters written against their diagram's order, that are cleared after one tile | Nothing more is needed: the declared guess chance already assumes they do |
| One-off pieces, untracked, do not leave gaps in what the learner can write | Handwriting part scores on characters with a one-off piece | Track the common ones |
| An oral confidence of 0.85 is the right moment for a word's spelling | The learner's own sense of readiness; pronunciation scores before and after | Move the floor |
| A spoken skill that is confident and not yet proved is settled enough for the word's spelling to be shown | Spoken scores on a word before and after its spelling is shown, for words whose `speak` was not proved at the time | Ask for `speak` to be proved after all, and accept that a learner who speaks waits longer |
| Spelling learned through known words, in no fixed order, covers the letters without leaving holes | Which spellings remain unmet after the first hundred words | Add words chosen to fill them |
| Contrasts between Mandarin sounds are enough to stop English letter habits | Mix-ups on the trap sounds | Compare with English explicitly, as held in reserve |
| A focused element that is not editable receives plain key events under any input source | Scaffold, with a Chinese input source active | Read keys natively |
| Consuming handled keys prevents the system alert sound | Scaffold | Read keys natively |

## 8. Build steps and acceptance checks

`build_reveal` is built at step 3 of the overview's build order, ahead of the rest of
this module, because file 07 uses it when it introduces a character. It only reads file
01's data.

1. **Arrangements.** The chooser shows the same diagrams in the same places for every
   question. An arrangement unused by the content is blank. A three-stack given in any of
   its three ways scores as right.
2. **Palette.** Every tile is a met piece. The right pieces are always present. A palette
   for 好 after a recorded mix-up of 了 for 子 contains 了. Where both forms of a part are
   met, the other form appears. The answer's `palette` lists the tiles in the order of the
   ring's places, clockwise from the top left.
   - 好 built on the right diagram as 女 and 女 has a `part` error in its second slot
     and scores two of three.
   - `build_begin` is called once for a question. After a wrong tile at the first try has
     added a mix-up, the second try shows the same tiles in the same places, and its
     `palette` equals the first try's.
   - No palette holds two tiles with one glyph. In a test build where a one-off piece is
     given the glyph of a tracked part, that piece is not offered beside the part.
3. **Choosing.** A touch lights a tile, sliding moves the light, lifting chooses. A second
   finger chooses nothing. The cursor is hidden throughout and returns on Escape. A
   character built by touch carries the `device` signal `trackpad`, one built by clicking
   `mouse`, and a typed spelling `keys`.
4. **Slots.** With the character's own arrangement they fill in writing order. A nested
   character is completed by dividing a slot, with `D` or `K`, and the remove key takes
   that division back. A built character is not submitted until marked done.
   - With any other arrangement they fill in that diagram's fixed order: for ⿺ chosen
     where 好 was asked, the inside first.
   - The built characters that are written against their diagram's fixed order are
     listed, by diagram. For 起, if it is among them, the declared chance leaves the
     arrangement out.
5. **Scoring.** The right answer scores 1. A wrong piece, a wrong form, swapped pieces and a
   wrong arrangement each give their own error. 水 for 氵 is `form`, not `part`.
   - With a wrong arrangement the pieces are compared as a multiset. 朋 built as 月 over
     月 has both pieces `given` and scores two of three. Built with one 月 and one other
     piece, it has one 月 `missing`.
   - With ten diagrams and eight tiles, `build_begin` returns a guess chance of 1 in 640
     for a two-piece character, 3 in 5,120 for a three-stack, and 1 in 64 for a
     two-piece character written against its diagram's order. File 02 reports the last
     as proved after two right builds and not after one.
6. **Evidence.** A correct build changes `assemble` for the character and nothing else. A
   two-character word produces two attempts. A built answer has no attempt parts. A
   specific wrong tile adds a mix-up, unless either piece is a one-off piece. A swap
   adds none. Under a wrong arrangement one is added only where exactly one piece is
   missing and one other was given in its place. The mix-ups file 02 records from a
   build are exactly the scorer's `mixups`.
7. **One-off pieces.** 你 is built with 亻 and its one-off piece. That piece has no node, no
   state and no cost. A character with a one-off piece is not offered for building before
   it has been taught or proved by handwriting. One the learner has only read is not
   offered.
8. **Spelling gate.** With the tool off, no command returns a spelling. With it on,
   `spell_show` refuses a word under the floor and serves one above it. A word once shown
   stays available after its confidence falls. A grammar word is served to a learner who
   has never used the microphone, once a pattern that uses it is firm by ear.
   - A word whose `listen` is firm and whose `speak` has been answered once, with
     confidence over the floor and no proof yet, is served.
   - A word whose `speak` stands under the floor is served on listening alone
     while the microphone, the scorer or its utterance coverage is unavailable.
     Test unavailable coverage with `speech.use` on. Restoring assessment brings
     back the floor for unseen words and keeps acknowledged spellings available.
9. **Spelling lessons.** `spell_next` never brings more than `spell_new_max` new
   spellings, with one exception: where no eligible word fits under that, it returns the
   one word that brings fewest, alone, so 你好 can be a first spelling. A contrast runs only
   between sounds firm by ear and already spelled. The lesson on written tones runs the
   first time a word with a tone change is spelled.
10. **The `spell` skill.** A misspelled syllable lowers `spell` for that sound and leaves
    `listen` unchanged. A wrong answer that is itself a real syllable records a mix-up.
    `spell` never appears in a family view or in the count of unsettled nodes. `ma` left
    with no mark is right for the neutral sound of 吗, heard in a frame, and wrong for
    `sound:ma1`, where it records no mix-up. The neutral sound is not asked while no
    carrier of its frames is met.
    - A neutral sound with only one approved frame qualifies for `spell_askable`
      once the other learning conditions hold and that frame is playable with its
      carrier met. With the carrier unmet or audio unavailable, the list omits it.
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

What this file handed to files 01, 02, 03 and 07 is stated in those files, and is not
repeated here. What it handed to files 08 and 09 is settled in those two.
