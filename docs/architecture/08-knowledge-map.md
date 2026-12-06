# 08 Knowledge map: the sheet, its layout and what it shows

Shared names come from [00-contracts.md](00-contracts.md). The words, their meanings and
their parts are those of [01-knowledge-graph.md](01-knowledge-graph.md). Every colour on
the map is a value that [02-learner-model.md](02-learner-model.md) supplies. The trackpad
is read as [03-writing-pad.md](03-writing-pad.md) describes, and the colours, faces,
symbols and keys are those of [07-lesson-engine.md](07-lesson-engine.md). This file
defines the map: where each word stands and why it never moves, what is drawn at each
distance, how the hand works it, and what can be started from it.

Decisions taken for this module:

| Topic | Decision |
|---|---|
| What the map is of | Meanings. One sheet lays the words out by meaning. Characters and parts have no place of their own: they appear inside each word that uses them. Sounds have a sheet of their own. |
| One-character words | A character and its one-character word are one tile. |
| What a tile shows | Its characters, always. A met word stands on its confidence colour. An unmet word is pale, on paper. Every word of the build is on the sheet from the first day. |
| Pictures | They mark regions from far out and appear on a card beside a tile. A region has no name. A technical field keeps its English name (file 09). |
| Looking | Resting on an unmet tile shows its picture, and opening it shows everything. Either is a look. A look is recorded, and a word that was looked at is never used to find the learner's edge. |
| The hand | No pointer, as in a lesson: one finger chooses, two fingers slide and pinch the sheet. A setting gives the map an ordinary pointer. It applies to the map alone. |
| Trying | "Go on" on a selected item asks one question on it and comes back to the map. |
| Steering | A destination, set on any item or region with one key. Its route is ringed and numbered in the program's blue. There is no other way to steer from the map. |
| One item | Its picture, its characters with their parts, its sound on a key, the met words that use it, and a mark of four segments for ear, eye, hand and voice. No words. |
| Starting over | From one item's detail view only, on a held key. The same view takes it back until the item is next answered. |
| Where a word stands | In a wedge for its kind of meaning, the commonest words at the middle of the sheet and rarer ones further out. A place, once given, is never changed. This one is the author's choice, made to meet the rule that nothing moves (4.3). |

## 1. Purpose and boundaries

The map is a tool for seeing what one knows and for choosing where to go. It is one key
away from the opening screen and is never the first thing shown (file 07).

This module owns:

- The place of every word, pattern and sound on its sheet, and the rule by which a later
  build adds places without changing one.
- What is drawn at each distance, how confidence, the frontier and a destination are
  shown, and what counts as a look.
- The hand and the keys on the map, with and without a pointer.
- One item's detail view, and what may be started from it: an attempt, a destination,
  starting over.
- Search on the map.

It does not own:

- Any value it draws. Confidence, the frontier, roll-ups, routes and what starting over
  undoes are file 02's.
- The question asked when an item is tried, and everything about asking it (file 07).
- The colours, faces, symbols, motion and the night theme (file 07 section 4.20).
- The candidate bar and when a spelling may be shown (file 04).
- The regions and English names of technical fields (file 09).

## 2. Data it owns

### 2.1 The placement registries

Three files, kept in git beside file 01's registries and under the same rule: a row is
never deleted and never changed. `layout place` (3.1) adds rows, and `build` only reads
them.

| File | Columns | Holds |
|---|---|---|
| `registry/regions.tsv` | `region`, `parent`, `anchor` | One row for each region. `region` is a code, `r` and four digits. `parent` is a region's code, or empty for a region of the top level. `anchor` says what the region stands for: a concept code, `category:` and a value of file 01's `pattern.category`, `grammar` for the region that holds the categories, or `rest`. |
| `registry/spans.tsv` | `region`, `from`, `to`, `inner` | Which cells are a region's (4.3). `from` and `to` are angles in ticks, 7,200 to a full turn, counted clockwise from straight up. `inner` is a distance from the middle, in cells. |
| `registry/layout.tsv` | `node`, `x`, `y`, `region` | The cell of each word and pattern on the meanings sheet. `x` and `y` are whole numbers, with the middle of the sheet at 0, 0, `x` growing to the right and `y` downward. |

A word that leaves the build keeps its row, and its cell is not given to another.

### 2.2 Tables in `content.db`

The `layout` hook of file 01's `build` writes them (3.1).

| Table | Columns | Holds |
|---|---|---|
| `layout` | `node_id`, `x`, `y`, `region` | For a built word or pattern, its row of `registry/layout.tsv`. For a sound, its column and row on the sounds sheet (4.5), with `region` null. |
| `region` | `region_id`, `parent`, `concept`, `category`, `marks`, `x`, `y` | A region with at least one built word. `concept` is the node its anchor names, or null. `category` is the pattern category, or null. `marks` is a list of up to `mark_count` word IDs, whose pictures mark the region (4.2). `x` and `y` are where the mark stands: the mean of the region's built cells. |
| `region_span` | `region_id`, `from`, `to`, `inner` | The rows of `registry/spans.tsv` for those regions. |

### 2.3 In the learner's profile

The map keeps nothing of its own in `user.db`. Three things reach the profile through
file 02:

- a `looked` event for each look (4.9), through `learner_mark_looked`;
- the preference `map.pointer`, `off` (the default) or `on` (4.8);
- the preference `map.tool_mentioned`, `off` until the pinyin tool has been mentioned on
  the map and `on` from then (4.14).

Where the sheet was left, how far in, and which view was showing are held in memory while
the program runs, and are not kept after it.

### 2.4 Settings

Section 4.16 lists them with their starting values. Those of the pipeline are in
`config.toml` (file 01), and the others are constants of the interface.

## 3. Interfaces

### 3.1 Pipeline

| Command | Does |
|---|---|
| `layout place` | Gives a cell to every built word and pattern that has none, and a region and a span to every group that needs one (4.2 to 4.4). It is run after `registry sync` and before `build`. It runs the stages of `build` as far as `curate` (file 01 section 4.1) and reads what they leave: the built words and patterns, each word's first meaning, which words are grammar words, the kept ancestors with their `kind_of` links, and the concept vectors of file 01 section 4.5. It adds rows to the three registries and changes none. Run a second time, it adds nothing. |
| The `layout` hook | Runs inside `build`. Copies the registry rows of built nodes into `layout`, `region` and `region_span`, works out each region's `marks` and mark position, and writes the sounds' rows (4.5). It places nothing. Where a built word or pattern has no row, `build` stops and names it, as it does for a missing code. |

### 3.2 Map commands (UI to Rust)

They live in the app's command layer and call the `graph` and `learner` crates. The map
has no crate of its own: it works nothing out that needs testing without a window.

| Command | Does |
|---|---|
| `map_enter(rect)` | Opens the map over the stage's rectangle. Unless the pointer is in use (4.8), it takes the trackpad with file 03's `pad_enter(rect, true)`. |
| `map_leave()` | Gives the trackpad back with `pad_leave`. |
| `map_sheet(sheet)` | Everything about a sheet that the content fixes: its tiles and regions, or its sound cells. The web view asks once for each sheet and content version. |
| `map_item(node)` | One item for its card and its detail view: what it is made of, how the learner stands on it, and what may be shown of it now (4.10). |
| `map_looked(node)` | Reports a look (4.9). Calls `learner_mark_looked` with that node. |
| `map_spelled()` | The sounds whose spelling may be written on the sounds sheet now (4.5). |
| `map_try(node, view, rect)` | Tries the item (4.11): gives the trackpad back, chooses the skill, and calls file 07's `lesson_start` with `{ node, skill }` and `rect`. |
| `graph_get_neighbourhood(node)` | File 01's command, whose shape this file fixes. `map_item` is its only caller. |

The web view also calls these commands of other files directly: `learner_confidence_map`,
`learner_propose`, `learner_frontier`, `learner_rollup`, `learner_destinations`,
`learner_set_destination`, `learner_clear_destination`, `learner_route`,
`learner_restart`, `learner_cancel_restart`, `learner_preference_get` and
`learner_preference_set` (file 02); `spell_candidates` (file 04); `pad_stream` and
`ink_reference` (file 03); `graph_get_strokes` (file 01), for a part drawn from its
strokes; and, to come back from an attempt, the lesson commands of file 07.

**Shapes.** A field that does not apply is null, and a list with nothing in it is empty.

- `rect` is as file 03's `pad_enter` takes it. `map_enter` returns `{ pointer, device }`:
  `pointer` is true where the cursor is in use, and `device` is what `pad_enter`
  returned, or null.
- `sheet` is `meanings` or `sounds`. For `meanings`, `map_sheet` returns
  `{ content_version, tiles, regions, spans }`.
  - A tile is `{ node, kind, x, y, region, written, technical }`. `kind` is `word` or
    `pattern`. `written` is the text the tile draws: a word's `written`, or for a pattern
    the written forms of the words it uses, in order, as a list.
  - A region is `{ region, parent, concept, category, marks, x, y }`, as the table has
    it, with each mark as `{ word, asset }`: the word and the asset ID of the picture of
    its first meaning.
  - A span is `{ region, from, to, inner }`.
- For `sounds` it returns `{ content_version, cells, rows, columns }`. A cell is
  `{ node, x, y, tone }`. `rows` and `columns` are the values of file 01's
  `sound.initial` and `sound.final` in the order of the sheet (4.5). They cross as keys,
  as a node's ID does (file 01 section 3.3), and are drawn only as 4.5 allows.
- `map_spelled` returns a list of sound IDs: with the pinyin tool on, the sounds of every
  word that file 02's `learner_spelled` lists. With the tool off the list is empty.
- `map_item` returns `{ item, confidence, char, sound, spelling }`.
  - `item` is what `graph_get_neighbourhood` returns, with `statement` set to null until
    every word the pattern uses is met.
  - `confidence` is what `learner_confidence` returns for the node. `char` is the same
    for the character of a one-character word, whose tile stands for both nodes (4.1),
    and null for every other node.
  - `sound` is `{ clip, frames }`, as file 05's `audio_model` returns them for the
    context `map:` followed by the node's ID. It is null for a node that is not said, and
    where nothing can be played.
  - `spelling` is a list of written syllables. It is null unless the pinyin tool is on
    and the spelling has been shown. For a word that is `confidence.spelled`, and the
    list is what file 04's `spell_show` returns, called with the `availability` that
    file 07 builds (file 04 section 3.2). For a sound it is that `map_spelled` lists it,
    and the list is its one syllable, from file 01's `pinyin` of a word said with it.
    The map never shows a spelling for the first time, so it records no `spelled` event.
- `graph_get_neighbourhood` returns eleven fields: `node`, `kind`, `tier` and `ready`
  as file 01's `node` gives them, and `written`, `english`, `concepts`, `chars`,
  `sounds`, `used_in` and `statement`.
  - `written` is a word's or a character's own text.
  - `english` is a word's `gloss_en` where the word is `technical`, and null for every
    other node.
  - `concepts` is a word's meanings in sense order, each `{ concept, asset }` with the
    asset ID of its first approved picture, or null. For a character or part it holds
    the one concept that file 01's `hint` returns.
  - `chars` is the characters of a word in order, or the one character itself, each
    `{ char, arrangement, slots }` as file 01's `slots` returns them.
  - `sounds` is a word's sound IDs as said, in order.
  - `used_in` is a list of word IDs. For a word: the other words written with one of its
    characters. For a character or part: the words written with it or with a character
    that contains it. For a sound: the words said with it. For a pattern: the words it
    uses.
  - `statement` is a pattern's `form`.
- `view`, of `map_try`, is `reading`, `writing`, `oral` or `combined`. `map_try` returns
  what `lesson_start` returns: `{ step }`, or `{ offer, reason }` where nothing was
  started (file 07 section 3.1).

### 3.3 What this module calls

- The `graph` crate (file 01): `node`, `tier_nodes`, `spelling`, `words_using`, `wholes`,
  `slots`, `sounds`, `words_said_with`, `pinyin`, `meanings`, `hint`, `assets`, and
  `prerequisites`, from which the words a pattern uses are read.
- File 02, besides the commands the web view calls: `learner_confidence`,
  `learner_mark_looked` and `learner_spelled`.
- File 04: `spell_show`.
- File 03: `pad_enter`, `pad_leave`, and the events of `pad_stream`.
- File 05: `audio_model`.
- File 07: `lesson_start`.

### 3.4 Order of work for one visit

```
M on the opening screen
   map_enter → map_sheet (once) → learner_confidence_map, learner_frontier,
                                  learner_destinations
   a rest on a tile     → map_item → the card → map_looked, for an unmet item
   "go on" on an item   → map_try → file 07's run → { offer, ended } → map_enter
                          → learner_confidence_map → the tile's colour moves
M or Escape
   map_leave → the opening screen
```

## 4. Internal design

### 4.1 Two sheets

- **The meanings sheet** holds one tile for each built word and each pattern. It is a grid
  of square cells, and a tile fills one cell. Where a word stands says what kind of thing
  it means and how common it is (4.2, 4.3).
- **The sounds sheet** holds one cell for each built sound, in a table (4.5).

Tab changes sheet. A character or part has no tile. It is drawn inside each word written
with it, once the sheet is close enough (4.7), in one colour everywhere. A character
that no built word is written with is on neither sheet until a later build brings such a
word.

**A character and its one-character word are one tile.** 好 the word and 好 the character
would be the same drawing twice. The tile is the word's. File 02 already gives such a word
the writing value of its character, so the one tile has a value in every view.

### 4.2 Regions

A region is a set of words whose meanings are of one kind. Regions come from file 01's
hierarchy of meanings and are nested, as that is.

- **The tree.** Each built concept is hung under one kept ancestor (file 01 section 4.5).
  Where it has several, on different lines of descent, it takes the one with the fewest
  built concepts beneath it, and then the smaller ID. A word goes where its first meaning
  goes.
- **A region has at least `region_min` words.** An ancestor with fewer is no region, and
  its words belong to the region above it as that region's own. The top of the tree is no
  region either: its children are the regions of the top level.
- **Grammar has a region of its own.** Its children are the pattern categories. A grammar
  word (file 01) has no picture and no kind, so it stands in the category of the first
  pattern that uses it. Within a category the patterns are placed in the order of the
  syllabus, each followed by the grammar words that stand with it, and not by commonness
  (4.3).
- **`rest`** is a region of the top level for a word with no region above it: its meaning
  has no kept ancestor, or none that holds `region_min` words. Such a word first goes to
  the region that holds most of the words its meaning is `near` to, and to `rest` only
  where it is near to none.
- **Marks.** A region is marked by pictures: those of its `mark_count` commonest built
  words that have one, sub-regions included. It has no name, since the hierarchy's labels
  are English. `build` chooses the marks afresh each time, so a mark may change as a
  region fills. The grammar region and its categories have no mark but the pattern sign
  (4.6).

### 4.3 Where a word stands

**The rule that shapes everything: a place, once given, is never changed.** A learner
finds a word again by where it was. So the layout has to leave room for a vocabulary
twenty times the first one without knowing where it will grow. Room set aside in advance
would be wrong almost everywhere, and would leave the first sheet nearly empty. The sheet
therefore grows outward, where there is always room.

- **A region is a wedge.** It owns a span of angles round the middle of the sheet, and a
  sub-region owns part of its parent's span. A cell belongs to a span when the angle of
  its centre lies from `from` up to, and not including, `to`, and its distance from the
  middle is at least `inner`. Spans that hold the same cell are those of a region and of
  regions inside it, and the innermost has the cell. What is left of a region's span is
  for its own words. The cell at the middle counts as lying straight up.
- **A word takes the free cell of its region that is nearest the middle.** Words are
  placed commonest first, by file 01's `word.zipf`, a word without one last, and then by
  ID. Between cells at one distance, the one nearer the middle angle of the span is taken,
  then the smaller `x`, then the smaller `y`. Distance is measured between centres.
- So the angle says what kind of thing a word means, and the distance says how common
  it is. The commonest words of every kind meet at the middle. What the learner knows
  starts there and spreads outward, and what comes next lies at its edge.

**The first placement.** The full turn is shared among the regions of the top level, and
each region's span among its sub-regions and its own words, in proportion to the number of
words each holds. No span is narrower than `span_min`, the others giving up the difference
in proportion. Every span of the first placement has `inner` 0.

**The order round the circle** puts like beside like. A region's vector is the mean of
its concepts' vectors, made unit length. Among siblings, the one with the most words
comes first, and then, each time, the one closest to the last one placed, by cosine, the
smaller code breaking a tie. A region's own words take the end of its span.

**What this costs.** Near the middle a narrow wedge is a cell or two wide, so a small
region is a thin line of tiles there, and its neighbours in meaning lie along it rather
than round it. Inside a region the order is by commonness alone: two words of very close
meaning share a region, and need not be side by side.

### 4.4 A later build

`layout place` runs again and adds only what is missing.

- **A new word of a region that exists** takes the free cell of that region nearest the
  middle, by the rule of 4.3. It lands at the region's outer edge, or in a cell left
  free further in.
- **A new region** is made when at least `region_min` of the new words share a kept
  ancestor that is no region yet. It takes the first part of the span of its parent's own
  words, from the first distance at which that span holds no tile: a new row with that
  `inner`. For a new region of the top level, that span is the one of `rest`. The share is
  the new region's count of words against the count of the parent's own words placed in
  the same run. The old row stays, so every cell nearer the middle belongs to whom it did.
- **Nothing is ever moved to make room.** A region that grows faster than its
  neighbours reaches further out than they do, and the sheet's outline stops being
  round.

### 4.5 The sounds sheet

A table: one row for each opening consonant, with a row for none, and one column for each
rest of syllable. The order of both is fixed in `pipeline/layout/sounds.toml`: consonants
by where in the mouth they are made, and the rests by their main vowel. It is the order
of the usual table of Mandarin syllables, so the sheet matches any printed one.

- A place in the table is divided in five: the four tones at its corners, in the order
  first, second, fourth and third clockwise from the top left, and the neutral tone at
  its centre. A built sound fills its fifth, and the rest is paper.
- A sound's cell shows its pitch shape (file 07 section 4.15) on its oral colour, or pale
  where the sound is unmet. Resting on a cell plays the sound, after `look_ms`, and that
  is a look at an unmet sound (4.9).
- A row or a column has no heading. With the pinyin tool on, a heading is written above
  each column and beside each row that holds a sound `map_spelled` lists: the row's or
  the column's letters, as pinyin writes them.

### 4.6 What a tile shows

The colours and faces are file 07's. The map adds no colour, so the night theme that
file 07 leaves for later (its section 4.20) will be the map's as well.

| State | Ground | Characters | Outline |
|---|---|---|---|
| Met, with a value in the view | The scale's colour for that value | Ink | Ink at a quarter strength, as every confidence square has |
| Met, and the value rests on inference alone (`inferred`) | Paper | Ink | The scale's colour, three times as thick |
| Met, and the view has no value for it | Paper | Ink | Guide |
| Unmet | Paper | Ink at `unmet_ink` of full strength | None |
| Unmet, and on the frontier | Paper | Ink at `unmet_ink` | Ink, thin |
| On the route to a destination | As above | As above | A ring of Azurite, with its number |
| Under the finger, or selected | As above | As above | Azurite |

- **Filled means answered, hollow means inferred.** A part that no question can reach is
  only ever hollow (file 02 section 4.8).
- **A tile's characters** are set in the Chinese face, since thousands are on screen. A
  word of two to four characters is drawn in one line across the tile, and a longer one
  in two.
- **A pattern's tile** shows the words the pattern uses between two corner marks. The
  corner marks are the sign of a pattern.
- **An unmet word is pale and never grey text to be read.** File 07's rule that text is
  not set in Guide stands: `unmet_ink` is Ink made lighter, and such a tile is a place
  on a map before it is a word.
- **A word that is not ready** (file 01) is drawn as any unmet word. Its card shows
  file 07's later mark, and it cannot be tried or made a destination.
- **The frontier** is what `learner_frontier` returns for `frontier_cost`: the words the
  program would teach next. Where no loop is on offer, nothing is outlined.
- **After an attempt** the tile's ground moves from the colour it had to the colour it
  has, as file 00 section 12 requires. With reduced motion it changes at once.

**The view** decides which value colours a tile: `reading`, `writing`, `oral` or
`combined`, which are the views of `learner_confidence_map`. The band beneath the stage
shows the eye, the hand, the ear, and the three together, with the one in use in Ink and
the others in Guide. The map opens in `combined`.

### 4.7 Distance

What is drawn depends on how large a cell is on the screen.

| A cell's side | What is drawn |
|---|---|
| Under `lod_char_px` | Each tile as a plain square in its ground and outline. The marks of the regions. A thin line of Guide along the cell edges between two regions of the top level. |
| From `lod_char_px` | Each tile's characters. Marks are no longer drawn. |
| From `lod_chars_px` | A word of several characters shows each character as a square of its own, in that character's colour. |
| From `lod_parts_px` | Each character shows its parts beneath it, each a square in its own colour, laid out as the character's slots are (file 01's `slots`). A one-off piece is drawn in Ink on paper, since it is tracked nowhere. |

- **A region's mark** is drawn where the region is at least `mark_px` across. A region's
  mark gives way to its sub-regions' once they are that large.
- **The furthest view** holds the whole sheet, and the nearest has one cell fill the
  stage's square.
- **How much is on screen.** Plain squares: all of them, up to `draw_max`. Tiles with
  characters: at most the stage's area divided by a cell of `lod_char_px`, about 6,000 on
  a large window. Section 4.15 holds the renderer to both.
- **Pinching and the keys** change the distance continuously, about the point between
  the fingers or the centre of the stage.

### 4.8 The hand and the keys

**Without a pointer**, which is how the map opens. The sheet is drawn on the stage of
file 07 section 4.1, and the trackpad is the stage, as in a lesson.

1. Touch anywhere. The tile under the finger is outlined in Azurite.
2. Slide. The outline follows.
3. Rest for `look_ms`. The tile's card appears beside it (4.9).
4. Lift. The tile stays selected, with its card. A lift on paper selects nothing.

- **Two fingers slide the sheet, and a pinch brings it nearer or further.** A second
  finger ends the first finger's touch, so nothing is selected by a slide or a pinch.
  File 03's capture layer passes both on as `scroll` and `magnify` events (its section
  3.1), since the map asked for them in `pad_enter`.
- **The web view works out which tile is under a touch**, from the points on the pad's
  channel and from where the sheet stands. Nothing chosen on the map is evidence, so the
  core need not decide it, as it must in a lesson.
- **Further out than `lod_char_px`** a touch selects the region under it, the smallest
  whose mark is drawn. Its card shows its marks, a line inked along the share of its words
  that are met, and a square in the colour of their average confidence in the view. Both
  are from `learner_rollup`, for the region's concept or category. A region with nothing
  met has an empty line and an empty square. The grammar region and `rest` are no target
  of a roll-up, and their cards show their marks alone.

**With a pointer.** Where `map.pointer` is on, or no trackpad can be read, `map_enter`
does not take the pad. The cursor shows. The tile under it is outlined, a rest on a tile
brings its card, a click selects, two fingers or the wheel slide the sheet, and a pinch or
Command with the wheel changes the distance. Every key is the same.

**Keys**, read by position as file 07's are, one for each hand where the action is
common:

| Action | Left side | Right side |
|---|---|---|
| "Go on": try the selected item (4.11) | A tap of Shift | Return |
| Hear the selected item | Space | Space |
| Show more: open or close the detail view (4.10) | `W` | `.` |
| Make it a destination, or drop it (4.12) | `D` | `K` |
| Mark as seeming wrong, in the detail view | `F` | `J` |
| Start over, held, in the detail view (4.13) | Shift + `Z` | Shift + Delete |
| Search (4.14) | `S` | `L` |
| The view: reading, writing, oral, combined | `1` to `4` | `1` to `4` |
| The other sheet | Tab | Tab |
| Nearer, further | `=`, `-` | `=`, `-` |
| Move the selection to the next tile; with none, slide the sheet | Arrow keys | Arrow keys |
| The key card | `` ` `` | `` ` `` |
| Close a card or a view. With none open, leave the map. | Escape | Escape, `M` |

"Hear" plays `sound` of `map_item` for a met item, and for an unmet one only in its
detail view. The keys that act are shown as symbols in the band beneath the stage, as in
a lesson.

### 4.9 The card and the look

**The card** is a small piece of paper beside a tile, laid over the sheet.

| The item | Its card shows |
|---|---|
| A word with a picture | The picture of its first meaning |
| A grammar word, or a word that is not ready | File 07's later mark |
| A technical term | Its picture where it has one, and its English (file 09) |
| A pattern | The corner marks round its words, larger |
| A sound | Its pitch shape, larger. The sound plays. |

**A look** is the moment an unmet item's meaning or sound was given away: its card showed
a picture or English, its sound played, or its detail view opened. The web view reports it
with `map_looked` once that has lasted `look_ms`. File 02 records a `looked` event, and
from then on takes no answer on that node as a sign of what the learner knew before (its
section 4.11).

- **A quick touch and "go on" is not a look.** The card has not appeared, nothing was
  given away, and the item is tried cold.
- **Pale characters on the sheet are not a look.** They say nothing of what a word means
  or how it is said.
- A look teaches nothing in the model's eyes. The word is still unmet, and a loop still
  teaches it in full when its turn comes.

### 4.10 One item's detail view

"Show more" lays the view over the stage, as file 07's cards are laid: plain paper, and
the sheet beneath in Guide. For an unmet item this is a look.

| Part | Holds |
|---|---|
| The left wing | The picture of the first meaning. "Show more" again steps through the other meanings' pictures. For a technical term, its English beneath (file 09). |
| The square | A word: its characters, drawn from their strokes. A character: itself, with its parts beneath it in their slots, each a square in its own colour. A pattern: its words between the corner marks, and under them its statement in the Chinese face, once every word it uses is met. A sound: its pitch shape. |
| The right wing | The met words of `used_in`, as small tiles in their colours, commonest first, as many as fit. |
| The band | The four marks, and the keys that act. |

- **The four marks** are the ear, the eye, the hand and the microphone, each over four
  segments in Ink. The ear stands for `listen`, the eye for `read`, the hand for `write`
  and `assemble`, the microphone for `speak` and `read_aloud`. The segments filled are one
  to four for the `step` that `learner_confidence` gives: `new`, `shaky`, `steady`,
  `fluent`. Where a mark stands for two skills it shows the lower. A skill not yet
  practised fills none, and a mark none of whose skills the node tracks is left out. A
  spoken skill that file 02 leaves out of a node's values while the microphone is off (its
  section 4.8) is left out here as well. For a one-character word the skills are those of
  `confidence` and of `char` together, so its hand mark is its character's.
- **No word is written in this view** but Mandarin, and a technical term's English.
- **A spelling** is written under the characters, in the Latin face, where `map_item`
  returns one. Outside a spelling lesson a spelling is seen here and in the headings of
  the sounds sheet (4.5), and nowhere else.
- **A touch on a character, a part or a small tile** in the view opens that item in its
  place. Escape goes back one item, and then to the sheet.
- **"Mark as seeming wrong"** works as in a lesson (file 07 section 4.18), on the picture
  or the strokes shown.
- **A route** to an unmet item is shown along the bottom of the square: the unmet nodes
  of `learner_route`, in order, as small pale tiles, the last being the item itself.
  Where there is no route yet, the later mark stands there instead.

### 4.11 Trying an item

"Go on" on a selected word, pattern, character, part or sound calls `map_try`.

- **The skill.** Of the skills the view covers (file 00 section 4), and of all the node's
  skills in `combined`, `map_try` takes the one with the lowest confidence, an unpractised
  skill counting as lowest and file 00's order of skills breaking a tie. Where
  `lesson_start` cannot start that one, it goes on to the next, and returns the last
  reason where none starts. A one-character word tracks no writing skill of its own (file
  00 section 4): its writing skills are its character's, and a question of that kind is
  asked of the character.
- **The run** is file 07's (its section 4.13): one question, three tries on a node that
  has been taught and one on a node that has not, with the context `free`.
- **Coming back.** The run's last report is `{ offer, ended }`. The web view calls
  `map_enter` again, reads the values afresh for the whole sheet, and moves the colour of
  the tile it tried. Indirect evidence may have changed others, which change at once.
- **After a wrong answer on an unmet item** the map shows the route to it, from
  `learner_route`, drawn as a destination's is until the selection changes. Nothing is
  set by this. The destination key sets it.
- **Where nothing was started**, the card shows the later mark for `not_ready` and
  `no_host`, and the mark of no sound or of the microphone, as file 07 draws them, for
  `unplayable`.

### 4.12 Destinations and routes

The destination key on a selected item calls `learner_set_destination`, and on an item
that is one already, `learner_clear_destination`. Several may be active (file 02 section
4.14).

- **What can be one.** Any word, pattern, character, part or sound. A region whose
  anchor is a concept, through that concept. Not the grammar region, a category or
  `rest`, which are no nodes. Not a met item with nothing unmet on its route.
- **The route** is ringed in Azurite: each word and pattern on it, numbered in the order
  it will be taught. A character, part or sound on the route has no tile, and is ringed
  inside its word once the sheet is near enough.
- **Setting a destination** from the detail view closes the view and shows the sheet at
  the distance that holds the whole route. This is a cut with a fade over `fade_ms`, since
  nothing slides across the stage (file 07 section 4.20).
- **Several destinations** each keep their rings. Numbers are shown for the selected one
  only.

### 4.13 Starting over

In an item's detail view, the start-over key held for `restart_hold_ms` starts the item
over in the view's kind of skill, or in every skill in `combined`. It calls
`learner_restart` with the node and the skills of that kind that the node tracks. A
one-character word's tile stands for two nodes: the writing view names its character, the
reading and oral views its word, and `combined` both.

- **What the learner sees.** While the key is held, the item's square drains from its
  colour toward paper, and comes back if the key is let go early. Afterwards the item
  stands as file 02 section 4.16 leaves it: unmet where every skill was started over, and
  otherwise met, with no value in the views that were.
- **What is not undone** shows in the same view, because nothing else changes: the other
  marks keep their segments, and the item's parts and the words that use it keep their
  colours.
- **Taking it back.** `learner_confidence` lists the `restarts` that can still be taken
  back: those naming the node that no answer on the node has followed (file 02 section
  4.16). Where one of them names a skill of the view's kind, the same key, held, calls
  `learner_cancel_restart` with the newest such one, and the colour returns. Where none
  does, the key starts the item over.
- **One item at a time.** A region cannot be started over, and nothing on the sheet
  starts anything over. A whole new start is a new profile (file 02).

### 4.14 Search and the pinyin tool

Search finds a tile by typing. It uses file 04's candidate bar, drawn along the bottom
edge of the stage (file 07 section 4.13), with the keys of file 04 section 4.12.

- **With the pinyin tool on**, the search key opens the bar. The candidates are
  `spell_candidates`: the words whose spelling the learner has been shown. Taking one
  closes the bar, shows the sheet with that tile at the centre and its characters
  readable, and selects it.
- **With the tool off**, a word is found by browsing. The first time the search key is
  pressed, a card shows the tool's symbol and the "go on" key. "Go on" turns the tool
  on, and Escape leaves it off. Either way `map.tool_mentioned` is set and the card
  never comes again: afterwards the key does nothing while the tool is off. This is the
  one mention of the tool that file 04 section 4.9 allows, and the one place besides
  settings where it is offered.
- **A destination is not set by typing.** Search selects a tile, and the destination key
  then works on it as on any other.
- An unmet word cannot be found by typing, since its spelling has not been shown. It is
  found through the marks of its region. A technical term is found by its English, as
  file 09 lays down.

### 4.15 Drawing

The sheet is drawn by one scene: squares, glyphs and pictures as textured rectangles,
under a camera that the map sets itself from the touches and events it receives.

- **Squares** are one batch of coloured rectangles. A view change or an answer rewrites
  colours and moves nothing.
- **Glyphs** come from an atlas that the web view draws once, from the bundled Chinese
  face, at two sizes: one for a cell near `lod_char_px` and one four times larger. Past
  `lod_chars_px` the few characters on screen are drawn from their strokes, as file 07
  draws a studied character.
- **Pictures** are few: the marks in view and one card. Each is drawn to a texture when
  first needed.
- **Which cell is under a point** is a division, since the tiles stand on a grid. No
  index is needed.
- **Only what is in view is drawn** past `lod_char_px`. Further out everything is, as
  plain squares.

### 4.16 Settings and starting values

| Setting | Start | Used in | Basis |
|---|---|---|---|
| `region_min` | 8 words | 4.2 | Own guess: a region smaller than this is a line of tiles too short to mark |
| `span_min` | 80 ticks, which is 4 degrees | 4.3 | Own guess: two cells wide at the edge of the first sheet |
| `mark_count` | 3 | 4.2 | Design |
| `mark_px` | 96 px | 4.7 | Design: three pictures of 32 px |
| `look_ms` | 600 ms | 4.8, 4.9 | Own guess. File 07's `tile_dwell_ms` is the like value for a sound tile |
| `unmet_ink` | 0.35 | 4.6 | Design: plainly paler than Ink, and still a shape |
| `frontier_cost` | The allowances in force, summed over the three kinds, as `learner_propose` returns them with the loop on offer (file 02 section 4.9) | 4.6 | What the next loop could teach |
| `lod_char_px` | 14 px | 4.7 | The smallest size at which the face is still a character |
| `lod_chars_px` | 120 px | 4.7 | Design |
| `lod_parts_px` | 320 px | 4.7 | Design |
| `draw_max` | 60,000 squares | 4.7 | The size the sheet is designed for, with room |
| `zoom_step` | 1.5 times for each press | 4.8 | Design |
| `restart_hold_ms` | 1,000 ms | 4.13 | Long enough not to happen by a slip |

`fade_ms` is file 07's.

### 4.17 The shared example

- **Placing.** `layout place` runs on tier 1. The concept of 好, "good", hangs under a
  kept ancestor that holds eleven words, so it has a region, `r0031`, inside the region
  of qualities. 好 is the commonest word of `r0031` and takes its cell nearest the
  middle, at 2, -3. 你好 means a greeting, and stands in a region of things said, at
  -4, 1. Both rows go into `registry/layout.tsv`.
- **A later build** adds tier 2. Three new words fall in `r0031` and take the next free
  cells outward. 好 is still at 2, -3.
- **The first day.** The sheet shows about five hundred pale tiles in a rough disc. From
  far out, three pictures mark each region. Nothing is coloured.
- **A look.** The learner rests a finger on 你好. After 600 ms its card shows two people
  greeting. `map_looked` records a `looked` event for `word:你好:ni3hao3`. When the
  reading search next reaches 你好 on its ladder, it checks the next word along instead.
- **After a loop** that taught 你好 and 好, both tiles stand on colour. Nearer in, 你好
  divides into 你 and 好, each in its own colour, and the 好 inside it is the colour of
  the tile 好. Nearer still, 好 shows 女 and 子 beneath it. 子 has been written only
  inside 好, so its square is hollow.
- **Trying.** In the writing view the learner selects 好 and presses Return. `map_try`
  takes `write`, file 07 asks for 好 by hand, and the answer is wrong. Back on the map
  the tile's colour moves toward red.
- **A destination.** The learner finds the picture of a computer among the marks, goes
  nearer, rests on 电脑 and presses `D`. Its tile is ringed. Nearer in, 电 and 脑 are ringed
  inside it, since neither has been met.

## 5. Technology choices

| Choice | Why | Evidence checked | Fallback |
|---|---|---|---|
| PixiJS 8, on its WebGL back end, drawing textured rectangles | The sheet is tiles on a grid, with no lines between them. A scene of sprites under a camera set from code is what it needs. | Version 8.23 of November 2026; MIT, from the repository's licence file. Its makers' benchmark moves 100,000 sprites. No figure for the web view of an app was found. | Canvas 2D with the same atlas, drawing only the cells in view. It is the surest in a web view and loses smoothness far out. |
| Not Sigma.js, which the overview named | It draws dots joined by lines, and lays labels over them. Tiles, nested squares and regions would all be custom work on top. | Version 4 of November 2026, whose own site calls it a beta | |
| WebGL 2 and not WebGPU | Whether an app's web view has WebGPU switched on is stated nowhere | Safari 15's release notes for WebGL 2; Safari 26's for WebGPU, which do not speak of a web view | |
| A glyph atlas drawn with Canvas 2D from the bundled face | No tool in the build, and the face is used as it is | A signed-distance atlas was considered: its tools say nothing of Chinese, and fine brush strokes blur in it | Text drawn straight to the canvas, in the fallback |
| The layout written by our own rule, in plain Python | The rule is a sort and a search for the nearest free cell. No library places points and promises never to move them. | UMAP's and t-SNE's ways of adding points were read: both fit new points to a stored embedding, and UMAP is reported to push them to the edge of a cluster | Rectangles set aside for each region with room to spare, which leaves the first sheet sparse |
| Region vectors from file 01's word vectors, with NumPy alone | A mean and a cosine | NumPy is already file 01's | |
| Scrolling and pinching taken from the system's own events | They carry the system's speed and the learner's own scrolling direction | AppKit sends both to the view under the cursor; whether it still does with the cursor frozen is not documented | Work both out from the touches the capture layer already sees |
| No map crate | Nothing here is a pure function worth testing without a window, except the pipeline's placement, which is Python | Design choice | A `map` module in the `lesson` crate |

A web view inside an app draws at no more than 60 frames a second on macOS. The request
to lift that is open in WebKit's tracker, and no setting does it.

## 6. Failure cases

| What happens | What the learner sees |
|---|---|
| The build has no `layout` rows, as in a build made before this module | The map key does nothing. |
| A profile holds a node the content no longer has | It is on neither sheet (file 01 section 6). Its history is kept. |
| The trackpad cannot be read | The map opens with the pointer, and file 03's message says the mouse is in use. |
| WebGL cannot be started, or its context is lost and does not come back | The sheet is drawn with the fallback of section 5. Nothing is said. |
| A picture is missing for a mark or a card | The mark is left out. The card shows the later mark. |
| Nothing can be played for an item that was tried | The card shows why (4.11), and the learner is still on the map. |
| A run started from the map is left with Escape | The learner is back on the map. Nothing was recorded but what file 07 records. |
| The content changes while the map is open | It cannot: an install waits for the program to end (file 01). |
| A region has no picture for any of its words | It has no mark, and is found only from nearer in. |
| The window is at its smallest | The stage is smaller and everything else is the same: distance is in pixels of a cell. |

## 7. Untested assumptions

| Assumption | Test | If it fails |
|---|---|---|
| The web view of the app draws 60,000 squares, and 6,000 tiles with their characters, at a steady 60 frames a second while the sheet is slid and pinched | Hands-on test 6: a made-up sheet of that size on this machine, with frame times logged | The Canvas 2D fallback; then fewer tiles with characters, by raising `lod_char_px` |
| WebGL 2 in the app's web view behaves as in Safari: its largest texture holds the atlas, and a lost context comes back after sleep | Hands-on test 6 | A smaller atlas in several pages; redraw from scratch on return |
| Scroll and magnify events still arrive while the cursor is frozen and hidden | Hands-on test 1 | Work them out from the raw touches |
| A tile can be chosen by where the finger lands, at the smallest size at which characters are drawn | Hands-on test 1: time to select a named tile, and the share of slides needed | Raise `lod_char_px`; or select on lift only after a rest |
| A reply holding every tile of a large sheet, as JSON, reaches the web view without a visible wait | Hands-on test 6, with 50,000 tiles | Send it in parts, or as bytes, through the binary reply Tauri offers |
| Wedges read as regions: a learner can say where a kind of meaning lives | The owner's judgement of tier 1's sheet | Wider `span_min`, a larger `region_min`, or the fallback layout of section 5 |
| `region_min` and the tree give tier 1 regions of useful size | The report of `layout place`: the count of regions and their sizes | Tune `region_min`; add to `curation/hierarchy_stop.tsv` |
| `layout place` gives the same rows on every run from the same inputs | Run twice into empty registries and compare | Find the unordered step; nothing else in it is random |
| A look of 600 ms is long enough to mean the picture was seen, and short enough not to be waited for | The owner's use of the first build | Change `look_ms` |

## 8. Build steps and acceptance checks

The map is step 5 of the overview's build order. Its placement is built with step 1,
because `build` stops without it.

1. **Placement** (with step 1 of the build order).
   - `layout place` on tier 1 gives every built word and pattern one row, no two in one
     cell, and each in a cell of its own region's span.
   - Within a region, no word is nearer the middle than a commoner one, except at equal
     distance.
   - Run again, it adds no row. Run into empty registries twice, it writes the same
     files.
   - With twenty made-up words added to the staging data, every earlier row is unchanged
     and the new rows lie in cells that were free.
   - With `region_min` made-up words under one new ancestor, a new region appears with one
     new span that holds no tile placed before, and no earlier span row has changed.
   - `build` stops and names a built word that has no row.
2. **The hook.** `layout` has one row for each built word, pattern and sound. Every
   `region` row has between one and `mark_count` marks, or none where no word of it has a
   picture. No mark names a word without an approved picture.
3. **The sheet, drawn** (step 5). With the pointer on:
   - On a new profile every tile is pale, the frontier's tiles are outlined, and nothing
     has a colour of the scale.
   - After a recorded loop is replayed, each met tile's ground is the scale's colour for
     the value `learner_confidence_map` returns, in each of the four views.
   - A node whose value is `inferred` is hollow. A node with no value in the view stands
     on paper with a Guide outline.
   - At each of the four distances of 4.7 the sheet shows what the table says, and a
     region's mark gives way to its sub-regions'.
   - 好 inside 你好 has the colour of the tile 好 in every view.
   - The sounds sheet has no heading while the pinyin tool is off. With it on, a row or a
     column has one only where it holds a sound of a word whose spelling has been shown.
4. **The hand.** With the pad taken:
   - A touch outlines the tile under it, a slide moves the outline, and a lift selects.
   - A second finger selects nothing. Two fingers slide the sheet and a pinch changes the
     distance about the point between them.
   - A `cancel` from file 03 selects nothing.
   - With `map.pointer` on, `map_enter` does not call `pad_enter`, and the cursor shows.
     Turning it on changes nothing in a lesson.
5. **The look.**
   - A rest of `look_ms` on an unmet word shows its card and appends one `looked` event. A
     second rest appends none.
   - A touch and "go on" within `look_ms` appends none, and the attempt that follows is
     read as a cold check.
   - A rest on a met word appends none.
   - After a look at a ladder word, a correct `free` answer on it does not move the edge
     (file 02).
6. **The detail view.**
   - It shows no Latin letter for an everyday word while the pinyin tool is off.
   - With the tool on, a word whose `spelled` is true shows its spelling, and one whose
     `spelled` is false shows none.
   - A pattern's statement is absent while one of its words is unmet.
   - The four marks follow `learner_confidence`: an unpractised skill fills no segment,
     and a mark for two skills shows the lower. The hand mark of the tile 好 follows the
     skills of `char:好`.
7. **Trying.**
   - In the writing view "go on" on 好 starts a `write` question. In `combined` it starts
     the skill of lowest confidence.
   - After the run the tile's colour is the new value, and with motion on it is seen to
     move.
   - On a node that is not ready the card shows the later mark and no run starts.
8. **Destinations.** Setting one rings and numbers the tiles of its route in the order
   `learner_set_destination` returned. Dropping it removes the rings. A region's key sets
   its concept.
9. **Starting over.** A hold shorter than `restart_hold_ms` records nothing. A full hold
   in the writing view on 好 records one `restart` naming `char:好` and its writing skills,
   and the tile has no value in the writing view and keeps its others. The same key then
   records a `restart_cancelled`. After a written answer on 好, the key starts over again
   and cannot take the first back. In the reading view, where that restart names no skill,
   the key starts over and takes nothing back.
10. **Search.** With the tool off, the first press shows the card once and never again.
    With it on, typing `nih` offers 你好 once its spelling has been shown, and Space
    puts its tile at the centre, selected.
11. **Size.** Hands-on test 6 passes on a sheet of 50,000 made-up words.

## 9. Carried forward

What this file asked of files 00 to 07 is stated in those files. What it hands to file 09
is in the README's list "File 09 must settle", in the entries that begin "From file 08".
