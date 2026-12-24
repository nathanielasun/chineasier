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
| What the map is of | Meanings. One sheet lays the words out by meaning. A character has no place of its own: it shows in each word written with it. A character's parts are on no sheet, and show in one item's detail view. Sounds have a sheet of their own, and so have the fields (file 09). |
| One-character words | A character and its one-character word are one tile. |
| What a tile is | A plate as long as its word, with paper between it and its neighbours. Its characters stand in one line, and every character on the sheet is of one size, whatever the length of its word. Every plate has one height, so how common a word is shows in one way alone: by how near the middle it stands. Every word that has a tile (4.1) has it from the first day. |
| What a tile shows | A met word's plate takes its confidence colour. An unmet word is a white plate with pale characters. A word the program would teach next is a white plate with black characters and a thin black edge. A sound's cell is drawn as a plate is, with its pitch shape where a plate has its characters (4.5). |
| Threads | A thread joins two words written with a same character. At rest only the short ones between neighbours show, faintly. A selected word lights the whole family of each of its characters, which is every word written with that character, in the program's blue, and keeps it lit. With no word selected, the word under a resting finger does. |
| Pictures | One picture marks a region from far out, and the region's card shows three. A picture appears on a card beside a tile. A region has no name. A field keeps its English name (file 09). |
| Distance | Whatever comes or goes with distance fades across a range of sizes, and nothing changes while the sheet only slides. A pinch or a key that changes the distance keeps a selected tile whose middle is on the stage where it stands, and brings one whose middle is off it to the centre. With none selected, and the middle of the tile under the finger on the stage, it keeps that tile where it stands. A sheet opens on words that can be read: whole where it is small enough for that, and otherwise on its middle. It can be seen from further out than holds it whole, so that the regions' pictures, which 4.7 keeps off the stage where words show, with one exception, can always be reached. The sounds sheet opens on the top-left corner of its table (4.5). |
| Looking | Resting on an unmet tile shows its picture, and opening it shows everything. Either is a look. A look is recorded, and a word that was looked at is never used to find the learner's edge. |
| The hand | No pointer, as in a lesson. One finger moves a blue line from tile to tile, and a press of the trackpad selects the tile the line is round. Two fingers slide and pinch the sheet. A setting gives the map an ordinary pointer. It applies to the map alone. |
| The knock | Each time the tile under the finger changes to another tile, the trackpad knocks once, felt and heard. A fast crossing of many tiles is thinned to fewer knocks. A setting turns it off. Nothing but the map knocks. |
| Trying | "Go on" on a selected item asks one question on it and comes back to the map. |
| Steering | A destination, set on any item or region with one key. Its route is ringed and numbered in the program's blue. There is no other way to steer from the map. |
| One item | Its picture, its characters with their parts, its sound on a key, the met words that use it, and a mark of four segments for ear, eye, hand and voice. No words. |
| Starting over | From one item's detail view only, on a held key. The same view takes it back until the item is next answered. |
| Where a word stands | In a wedge for its kind of meaning, the commonest words nearest the middle of the sheet and rarer ones further out. A place, once given, is never changed. This one is the author's choice, made to meet the rule that nothing moves (4.3). |

## 1. Purpose and boundaries

The map is a tool for seeing what one knows and for choosing where to go. It is one key
away from the opening screen and is never the first thing shown (file 07).

This module owns:

- The place of every word, pattern and sound on its sheet, and the rule by which a later
  build adds places without changing one.
- What is drawn at each distance, how confidence, the frontier and a destination are
  shown, and what counts as a look.
- The threads between words that are written with a same character.
- The hand and the keys on the map, with and without a pointer.
- One item's detail view, and what may be started from it: an attempt, a destination,
  starting over.
- Search on the map.

It does not own:

- Any value it draws. Confidence, the frontier, routes and what starting over undoes are
  file 02's.
- The question asked when an item is tried, and everything about asking it (file 07).
- The colours, faces, motion and the night theme (file 07 section 4.20).
- The candidate bar and when a spelling may be shown (file 04).
- The fields sheet: which words stand on it, its regions and their English names, and how
  a term is found by its English (file 09 section 4.9).

## 2. Data it owns

### 2.1 The placement registries

Four files, kept in git beside file 01's registries. `layout place` (3.1) adds rows to
them, and `build` only reads them. Every value in them is a whole number or a code.

| File | Columns | Holds |
|---|---|---|
| `registry/regions.tsv` | `region`, `parent`, `anchor` | One row for each region (4.2). `region` is a code, `r` and four digits. `parent` is a region's code, or empty for a region of the top level. `anchor` says what the region stands for: a concept code, `category:` and a value of file 01's `pattern.category`, `grammar` for the region that holds the categories, or `rest`. The fields sheet has four registries of its own (file 09 section 2.5). |
| `registry/spans.tsv` | `region`, `from`, `to`, `inner` | One row for each region: which steps are its (4.3). `from` and `to` are angles in ticks, 7,200 to a full turn, counted clockwise from straight up, with `from` less than `to`. `inner` is a distance number (4.3): sixteen times the square of a distance from the middle, in the units of 4.1. |
| `registry/lanes.tsv` | `tick`, `begins` | One row for each lane of the meanings sheet (4.3). `tick` is the angle of the boundary it runs along, and `begins` the distance number at which it begins. |
| `registry/layout.tsv` | `node`, `ord`, `i`, `j`, `w`, `region` | The block of each word and pattern on the meanings sheet (4.1). `ord` is the tile's number in the order of placing over the whole sheet (4.3): 0 for the first, and counted on from build to build. `i` is the step the block begins at, `j` its row, and `w` its width in steps. `region` is the region the word was placed in. |

- **A row is never deleted and never changed** once a build made from the registries has
  been installed for use. Until then the four files may be emptied and placed afresh,
  which is how the settings of placement are tuned (section 7).
- A word that leaves the build keeps its row, and its block is not given to another.
- A region whose anchor names a concept that a later build no longer has keeps its rows
  and its tiles. It is then a region with no concept (2.2).
- **The order of anchors** is: the concept codes, then `grammar`, then the categories,
  then `rest`. Codes are compared with codes, and categories with categories, as text by
  code point. Sections 4.3 and 4.4 mean this order where they choose between regions by
  anchor.
- A run of `layout place` gives codes once it has settled which regions it makes: the next
  unused codes, in the order of anchors. A candidate that was dropped uses up no code.

### 2.2 Tables in `content.db`

The `layout` hook of file 01's `build` writes them (3.1).

| Table | Columns | Holds |
|---|---|---|
| `layout` | `node_id`, `sheet`, `ord`, `i`, `j`, `w`, `region`, `slots` | `sheet` is `meanings`, `sounds` or `fields`, and a word may have a row on `meanings` and another on `fields`. For a built word or pattern, its row of `registry/layout.tsv`, and for a word of a field its row of file 09's registry. `slots` is null for a word, whose slots hold the characters of its written form in order. For a pattern it is a JSON list of what its slots hold (4.6): a character's ID, or null for a gap. For a sound, `i` is its column and `j` its row on the sounds sheet (4.5), counted from 0 at the top left, and `ord`, `w`, `region` and `slots` are null. |
| `region` | `region_id`, `sheet`, `parent`, `concept`, `category`, `domain`, `marks`, `x`, `y` | A region with at least one built word or pattern, sub-regions' included. `sheet` is `meanings` or `fields`. `domain` is the field's node for a region of the fields sheet (file 09), and null for any other. `concept` is the node its anchor names, or null where the anchor names none or the build no longer has it. `category` is the pattern category, or null. `marks` is a JSON list of up to `mark_count` word IDs, whose pictures mark the region (4.2). `x` and `y` are the centre, in units, of the tile on which the mark stands. |
| `region_span` | `region_id`, `from`, `to`, `inner` | The rows of `registry/spans.tsv` for those regions. |
| `lane` | `sheet`, `tick`, `begins` | The rows of `registry/lanes.tsv`, and for the fields sheet those of file 09's registry. |
| `thread` | `sheet`, `a`, `b`, `slot_a`, `slot_b`, `stitch` | One row for each thread both of whose tiles are built (4.18). `a` is the node of the tile placed later and `b` that of the earlier one. `slot_a` and `slot_b` are the slots, counted from 0, that hold the shared character on each. `stitch` is 1 for a stitch and 0 for any other thread. |

### 2.3 In the learner's profile

The map keeps nothing of its own in `user.db`. What is done on it reaches the profile
through file 02:

- a `looked` event for each look (4.9), through `learner_mark_looked`;
- a destination set or cleared (4.12), an item started over or a restart taken back
  (4.13), and a picture or strokes marked as seeming wrong (4.10), each through file 02's
  own command, which records the event;
- the preference `map.pointer`, `off` (the default) or `on` (4.8);
- the preference `map.knock`, `on` (the default) or `off` (4.8).

An item tried from the map is a run of file 07's, which records its attempt (4.11). The
map also sets file 04's preference `pinyin.mentioned` (4.14). Where the sheet was left,
how far in, which view was showing, what was selected and the tile the line was left on
are held in memory while the program runs, and are not kept after it.

### 2.4 Settings

Section 4.16 lists them with their starting values. Those of the pipeline are in
`config.toml` (file 01), and the others are constants of the interface.

## 3. Interfaces

### 3.1 Pipeline

| Command | Does |
|---|---|
| `layout place` | Gives a block to every built word and pattern that has none, and a region with its span to every candidate of 4.2 that 4.3 or 4.4 finds room for. It is run after `registry sync` and before `build`. It runs the stages of `build` as far as `curate` (file 01 section 4.1) and reads what they leave: the built words and patterns, each word's first meaning, which words are grammar words, the kept ancestors with their `kind_of` links, the `near` links, the concept vectors of file 01 section 4.5, and the word vector of each word that has no meaning yet. It reads `config.toml` for its settings. It adds rows to the four registries and changes none. Run a second time, it adds nothing. It places the fields sheet in the same run, into that sheet's own registries (file 09 section 4.9). It prints a report: each region with its count of words and how far from the middle its first word stands, how far the sheet reaches, each candidate it dropped and why, the words placed by their own vectors with the region each took, the words that went to `rest`, each word of seven characters or more, each pattern whose tile can no longer show its first word (4.6), any word for which no block was found (4.3), and, of the fields sheet, each field that found no wedge of the reserve and each sub-field that found no span in its parent's free arc, each with its words (file 09 section 4.9). |
| The `layout` hook | Runs inside `build`. Copies the registry rows of built nodes into `layout`, `region` and `region_span`, and every lane into `lane`, those of the fields sheet included, works out each pattern's `slots` (4.6), each region's `marks` and the tile on which its mark stands, and the threads (4.18), and writes the sounds' rows from the two lists in `config.toml` (4.5). It places nothing. Where a built word or pattern has no row on a sheet it belongs to (4.1), or a built sound's opening consonant or rest of syllable is in neither list, `build` stops and names it, as it does for a missing code. |

### 3.2 Map commands (UI to Rust)

They live in the app's command layer and call the `graph` and `learner` crates. The map
has no crate of its own: it works nothing out that needs testing without a window.

| Command | Does |
|---|---|
| `map_enter(rect)` | Opens the map over the stage's rectangle. Unless the pointer is in use (4.8), it takes the trackpad with file 03's `pad_enter(rect, true)`. |
| `map_leave()` | Gives the trackpad back with `pad_leave`. |
| `map_sheet(sheet)` | Everything about a sheet that the content fixes: its tiles, regions, lanes and threads, or its sound cells. The web view asks once for each sheet and content version. |
| `map_item(node)` | One item for its card and its detail view: what it is made of, how the learner stands on it, and what may be shown of it now (4.10). |
| `map_looked(node)` | Reports a look (4.9). Calls `learner_mark_looked` with a list of that one node. |
| `map_spelled()` | The sounds whose spelling may be written on the sounds sheet now (4.5). |
| `map_try(node, view, rect)` | Tries the item (4.11): gives the trackpad back, chooses the skill, and calls file 07's `lesson_start` with `{ node, skill }` and `rect`. Where nothing starts, it takes the trackpad again as `map_enter` does. |
| `graph_get_neighbourhood(node)` | File 01's command, whose shape this file fixes. The web view does not call it: `map_item` does. |

The web view also calls these commands of other files directly: `learner_confidence_map`,
`learner_propose`, `learner_frontier`, `learner_destinations`, `learner_set_destination`,
`learner_clear_destination`, `learner_route`, `learner_restart`, `learner_cancel_restart`,
`learner_flag`, `learner_preference_get` and `learner_preference_set` (file 02);
`spell_candidates` (file 04); `field_find` (file 09); `pad_stream`, `pad_knock` and
`ink_reference` (file 03); `graph_get_strokes` and `graph_get_assets` (file 01), for a
character or part drawn from its strokes and for a picture; and, to come back from an
attempt, the lesson commands of file 07.

**Shapes.** A field that does not apply is null, and a list with nothing in it is empty.
`map_leave` and `map_looked` return nothing.

- `rect` is as file 03's `pad_enter` takes it. `map_enter` returns `{ pointer, device }`.
  `device` is what `pad_enter` returned, or null where it was not called. `pointer` is
  true where the map works with the cursor: `map.pointer` is on, or `pad_enter` answered
  with the kind `mouse`, which means no trackpad can be read. In that second case
  `map_enter` gives the pad back at once.
- `sheet` is `meanings`, `sounds` or `fields`. For `fields`, file 09 section 3.3 has what
  is returned. For `meanings`, `map_sheet` returns `{ content_version, tiles, regions,
  spans, lanes, threads }`.
  - A tile is `{ node, kind, ord, i, j, w, region, written, slots, technical }`. `kind` is
    `word` or `pattern`. `ord`, `i`, `j` and `w` are as `layout` has them. `written` is a
    word's `written`, or for a pattern the list of the written forms of the words it uses
    (4.6). `slots` is what the tile draws: a list with one entry for each slot, in order,
    which is the ID of the character that stands there, or null for a gap. `technical` is
    the word's, and false for a pattern.
  - A region is `{ region, parent, concept, category, marks, x, y }`, as the table has
    it, with each mark as `{ word, asset }`: the word and the asset ID of the picture of
    its first meaning.
  - A span is `{ region, from, to, inner }`.
  - A lane is `{ tick, begins }`.
  - A thread is `{ a, b, slot_a, slot_b, stitch }`, as the table has it, with `stitch`
    true or false.
- For `sounds` it returns `{ content_version, cells, columns, rows }`. A cell is
  `{ node, x, y, tone }`, with `x` the column and `y` the row, which `layout` holds as `i`
  and `j`, and `tone` from 1 to 5 as file 01's `sound.tone` has it. `columns` and `rows`
  are how many of each the sheet has.
- `map_item` returns `{ item, confidence, char, sound, spelling, term }`.
  - `item` is what `graph_get_neighbourhood` returns, with `statement` set to null until
    every word the pattern uses is met.
  - `confidence` is what `learner_confidence` returns for the node. `char` is the same
    for the character of a one-character word, whose tile stands for both nodes (4.1),
    and null for every other node.
  - `sound` is `{ clip, frames }`, as file 05's `audio_model` returns them with the node
    as `owner` and, as `context_id`, `map:` followed by the node's ID. It is null for a
    node that is not said, and where nothing can be played. Of several frames the map
    plays the first, as file 05 lays down for any place but an introduction.
  - `spelling` is a list of written syllables. It is null unless the pinyin tool is on
    and the spelling has been shown. For a word that is `confidence.spelled`, and the
    list is what file 04's `spell_show` returns, called with the `availability` that
    file 07 builds (file 04 section 3.2). For a sound it is that `map_spelled` lists it,
    and the list is the one syllable given there. The map never shows a spelling for the
    first time, so it records no `spelled` event.
  - `term` is what file 09's `term` returns for a technical term, with `lines` cut down to
    the describing sentences that may be shown (file 09 section 4.5) and with `unmarked`
    left out: the map draws no ring of choices, and its card shows `english`. It is null
    for every other node.
- `map_spelled` returns a list of `{ sound, syllable }`. With the pinyin tool off it is
  empty. With it on, a sound is listed when a word that file 02's `learner_spelled` lists
  is written with it, which is file 04's second condition for spelling a sound (its
  section 4.11). At each place in such a word, the sound it is written with is the sound
  said there, or, where a tone change applies, the sound of the dictionary syllable that
  file 01's `sounds` gives for that place, if the build has that sound. `syllable` is that
  syllable of the word's `pinyin`. With 你好 the only word spelled, `sound:hao3` is listed
  with `hǎo` and `sound:ni3` with `nǐ`. `sound:ni2` is not listed: it is said there and
  never written.
- `graph_get_neighbourhood` returns eleven fields: `node`, `kind`, `tier` and `ready`
  as file 01's `node` gives them, and `written`, `english`, `concepts`, `chars`,
  `sounds`, `used_in` and `statement`.
  - `written` is a word's or a character's own text.
  - `english` is a technical term's shown English (file 09 section 4.5), and null for
    every other node.
  - `concepts` is a word's meanings in sense order, each `{ concept, asset }` with the
    asset ID of its first approved picture, or null. For a character or part it holds
    the one concept that file 01's `hint` returns.
  - `chars` is the characters of a word in order, or the one character itself, each
    `{ char, arrangement, slots }` as file 01's `slots` returns them: the places of the
    character's parts, and not the slots of a tile (4.1).
  - `sounds` is a word's sound IDs as said, in order.
  - `used_in` is a list of word IDs. For a word: the other words written with one of its
    characters. For a character or part: the words written with it or with a character
    that contains it. For a sound: the words said with it. For a pattern: the words it
    uses, in the order of 4.6.
  - `statement` is a pattern's `form`.
- `view`, of `map_try`, is `reading`, `writing`, `oral` or `combined`. `map_try` returns
  what `lesson_start` returns: `{ step }`, or `{ offer, reason }` where nothing was
  started (file 07 section 3.1).

### 3.3 What this module calls

- The `graph` crate (file 01): `content_version`, `node`, `spelling`, `words_using`,
  `wholes`, `slots`, `sounds`, `words_said_with`, `pinyin`, `meanings`, `hint`, `assets`,
  and `prerequisites`, among which the words are the words a pattern uses. Two calls are
  added to the crate for this module: `layout(sheet)`, the rows of `layout` and `thread`
  for one sheet, and `regions()`, the rows of `region`, `region_span` and `lane`. For the
  fields sheet and a term's card it also calls file 09's `fields` and `term`. What is
  typed on the fields sheet the web view sends to file 09's own command, `field_find` (its
  section 3.3).
- File 02, besides the commands the web view calls: `learner_confidence`,
  `learner_mark_looked` and `learner_spelled`.
- File 03: `pad_enter`, `pad_leave`, `pad_knock`, and the events of `pad_stream`.
- File 04: `spell_show`.
- File 05: `audio_model`.
- File 07: `lesson_start`.

### 3.4 Order of work for one visit

```
M on the opening screen
   map_enter → map_sheet (once) → learner_confidence_map, learner_propose,
                                  learner_frontier, learner_destinations, learner_route
   a rest on a tile     → map_item → the card → map_looked, for an unmet item
   "show more"          → map_item → learner_confidence_map, for what the sheet
                          does not hold → the detail view
   "go on" on an item   → map_try → file 07's run → { offer, ended } → map_enter
                          → the same five calls again → the tile's colour moves
M, or Escape with nothing open and nothing selected (4.8)
   map_leave → the opening screen
```

`learner_confidence_map` is asked once when a sheet opens, and again when the view
changes or the learner is back from an attempt: for the tiles' nodes and the sounds, and
for every character that a slot of the sheet holds. So each character's own colour (4.6)
is in hand before the sheet comes near enough to show it, and nothing is asked for while
the sheet slides or is pinched (4.15).

The detail view (4.10) draws nodes that the sheet does not hold: the parts of the item's
characters, which are on no sheet, and any word of `used_in` that has no tile on the sheet
that is open. When "show more" opens it, `learner_confidence_map` is asked for those
nodes, once `map_item` has named them, and the detail view is laid when the reply has
come. Where the view of 4.6 is changed while it is open, they are asked for again with the
sheet's own.

## 4. Internal design

### 4.1 The sheets

- **The meanings sheet** holds one tile for each built word and each pattern, with two
  kinds of word left out (file 09): a word that only a field brings, whose `origin` is
  `field`, stands on the fields sheet alone, and a name stands on no sheet. Where a word
  stands says what kind of thing it means and how common it is (4.2, 4.3).
- **The sounds sheet** holds one cell for each built sound, in a table (4.5).
- **The fields sheet** holds one tile for each built word of a field's own list, technical
  or not. It is drawn and worked as the meanings sheet is, and file 09 section 4.9 says
  what differs. A build with no field has no such sheet.

Tab changes sheet, in that order.

**A tile is a plate on a lattice.** The meanings sheet and the fields sheet are measured
in units. One **unit** is the distance from the centre of one character on a tile to the
centre of the next.

- **The lattice.** The sheet is ruled into **steps**, each one unit wide and two units
  tall. The middle of the sheet is the point 0, 0, with `x` growing to the right and `y`
  downward, and it is a corner of four steps. Step `i` of row `j` reaches from `i` to `i +
  1` units across and from `2j` to `2j + 2` units down.
- **Slots.** A tile shows its text in **slots**, side by side in one line. A word's tile
  has one slot for each character of its written form. A pattern's tile has the slots that
  4.6 gives it. File 01 has slots of another kind, the places of a character's parts
  inside it, which its call `slots` returns. This file means those in two places alone, an
  item's `chars` (3.2) and the detail view (4.10), and names file 01 there.
- **The block.** A tile of `n` slots takes a **block**: `n + 1` steps side by side in one
  row. Its row in the registry (2.1) holds the step its block begins at as `i`, the row as
  `j`, and the block's width in steps as `w`, which is `n + 1`. No two blocks share a
  step. A point of the sheet belongs to the tile whose block holds it, so the whole block
  answers to the hand, and not the plate alone.
- **The plate.** A tile is drawn as a **plate**: a rectangle that stands 0.3 units inside
  its block on every side, which makes it `n + 0.4` units wide and 1.4 units tall, with
  corners of radius 0.2 units. So 0.6 units of paper lie between two plates in a row, and
  as much between two rows. That strip of paper is a **gutter**. It is the air that lets
  each word be read as one thing, and it is where the threads show (4.18).
- **The middle** of the sheet is shown by a small dot of Guide, at every distance (4.15).
  No plate can stand on that point, which lies in the gutter between the two rows that
  meet there. It is the point round which the commonest words of every kind stand (4.3).
- **Characters.** Slot `s`, counted from 0, has its centre `i + 1 + s` units across and at
  the middle of the block's height. A character is 0.8 units high. So every character on
  the sheet has one size, whatever the length of its word: a longer word has a longer
  plate, and nothing on it is smaller.
- **One height.** Every plate has the height given here. How common a word is shows in one
  way alone, by how near the middle it stands (4.3).
- **A long word** is shown whole, on a block as long as it needs, and `layout place`
  reports each word of seven characters or more (3.1).

**A character has no tile.** It shows in each word written with it, and from near enough
it shows there in its own colour, which is one colour everywhere (4.6). Words written with
a same character are joined by threads (4.18). A character that no built word is written
with is on no sheet until a later build brings such a word.

**A part is on no sheet.** The parts of a character show in one item's detail view (4.10),
and nowhere else.

**A character and its one-character word are one tile.** 好 the word and 好 the character
would be the same drawing twice. The tile is the word's. File 02 already gives such a word
the writing value of its character, so the one tile has a value in every view. Where a
character has two one-character words, as 长 has, each has its tile and both show the
character's writing.

### 4.2 Regions

A region is a set of words whose meanings are of one kind. Regions come from file 01's
hierarchy of meanings and are nested, as that is.

- **The tree.** Each concept, a kept ancestor included, is hung under one kept ancestor
  (file 01 section 4.5). Where its `kind_of` links name several, it takes the one with the
  fewest built concepts beneath it along those links, and then the smaller ID. A kept
  ancestor with none above it stands at the top level, so the tree may have several tops.
  A word goes where its first meaning goes.
- **An ancestor is a candidate** for a region in the run of `layout place` in which at
  least `region_min` words that have no place yet stand under it. On the first run that is
  every ancestor with that many words. On a later run it counts the new words alone, since
  the old ones are not moved (4.4). A candidate becomes a region unless there is no room
  for it (4.3, 4.4).
- **A word's region** is the deepest region above its first meaning, or the one that the
  search described below finds for it. A region's **own** words are those of its words
  that are in none of its sub-regions, which is all of them where it has none.
- **Grammar has a region of its own** at the top level, whatever its size. Its sub-regions
  are the pattern categories, each a candidate by the same count, of its patterns and
  grammar words together. A grammar word (file 01) has no picture and no kind, so it
  stands in the category of the pattern with the smallest `syllabus_number` that uses it.
  A grammar word that no pattern uses, and a pattern with no category, are the grammar
  region's own. Where 4.3 and 4.4 speak of a region's words, the patterns of the grammar
  region and of its categories are counted among them.
- **`rest`** is a region of the top level that is always there. It holds every other word
  for which no region is found. Such a word has no region above it, because it has no
  meaning yet (file 01's `concept` gap), or its meaning has no kept ancestor, or no
  ancestor above it became a region, and the search of the next rule finds it none.
- **Before such a word goes to `rest`, a region is sought through the concepts closest to
  it.** For a word with a meaning these are its first meaning's `near` links, the greatest
  weight first and then the smaller ID. A word with no meaning yet has no such links, so
  its own word vector stands in for them. Of the concepts of origin `meaning` whose vector
  has a cosine of at least `near_floor` with the word's, the `near_k` closest are tried,
  the closest first and then the smaller ID. The vectors, and those two settings, are file
  01's (its section 4.5). The word takes the deepest region above the first of those
  concepts that has one in the tree, and is `rest`'s own where none has. A word with no
  meaning and no vector is `rest`'s own as well. This is done once the run's regions are
  settled (4.3, 4.4), so it changes no count that decides a region or the width of a span.
- **A word placed before its meaning is settled keeps its place** when a later build
  settles it, as every tile does. File 01 will not teach a word on less than two sources
  that agree, but where a word stands asks less than that: its vector says well enough
  what kind of word it is. The report of `layout place` lists the words placed this way,
  so that they can be read over before a build is installed for use.
- **Marks.** A region is marked by pictures: those of its `mark_count` commonest built
  words that have one, sub-regions' included, by `word.zipf` and then by ID. It has no
  name, since the hierarchy's labels are English. `build` chooses the marks afresh each
  time, so a mark may change as a region fills. On the sheet a region's mark is the first
  of them alone (4.7): three pictures side by side would cover a dozen words at the
  distances where marks show. All of them are on the region's card (4.8). The mark stands
  on the centre of a tile: the region's built tile whose centre is nearest the mean of its
  built tiles' centres, and of several such the first in the order of 4.3. So a mark may
  also move as a region fills, though no tile does. The grammar region and its categories
  have no mark but the pattern sign (4.6).

### 4.3 Where a word stands

**The rule that shapes everything: a place, once given, is never changed.** A learner
finds a word again by where it was. So the layout has to leave room for a vocabulary
twenty times the first one without knowing where it will grow. Room set aside in advance
would be wrong almost everywhere, and would leave the first sheet nearly empty. The sheet
therefore grows outward, where there is always room.

**The measures.** All are whole numbers worked out from a row's `i`, `j` and `w` (4.1).
They are counted in quarter units, in which the centre of every step, and of a block of
any width, is a whole number.

- **A step's centre.** Step `s` of a block, counted from 0 up to and not including `w`,
  has its centre at `SX = 4(i + s) + 2` and `SY = 8j + 4`.
- **A block's centre** is at `CX = 4i + 2w` and `CY = 8j + 4`.
- **Distance** from the middle is compared as a **distance number**: `SX² + SY²` for a
  step, and `D = CX² + CY²` for a block. It is sixteen times the square of the distance in
  units.
- **The angle** of a step is that of its centre, clockwise from straight up, in ticks from
  0 up to and not including 7,200: `atan2(SX, −SY)`, turned into ticks. The eight
  directions along the axes and the diagonals are taken as exact multiples of 900. No
  other centre can lie exactly on a whole tick, so ordinary double-precision arithmetic
  decides the rest.

**A region is a wedge.** It owns a span of angles round the middle of the sheet, and a
sub-region owns part of its parent's span.

- A step lies in a span when its angle is at least `from` and less than `to`, and its
  distance number is at least `inner`.
- Spans that hold the same step are those of a region and of regions inside it. The
  innermost has the step.
- The steps of a region's span that no sub-region has are its own.
- **A region may give a block to one of its own words** when at least one of the block's
  steps is the region's own, and the block lies in no lane (below). One step is enough,
  and not every step, because a block several steps long would otherwise never fit the tip
  of a wedge. So a plate may reach over the boundary of its region, by less than its own
  length.

**A word takes the free block of its region that is nearest the middle.** A block is free
when no row of `layout.tsv` holds any of its steps. Of the free blocks of the word's width
that its region may give, the word takes the first in this order:

1. the one with the least `D`;
2. of several, the one in the earliest quarter of the turn, which is quarter 0 where `CX`
   is at least 0 and `CY` is under 0, quarter 1 where `CX` is over 0 and `CY` at least 0,
   quarter 2 where `CX` is at most 0 and `CY` over 0, and quarter 3 otherwise;
3. of several in one quarter, the one with the least `CX` in quarter 0, the least `CY` in
   quarter 1, the least `−CX` in quarter 2 and the least `−CY` in quarter 3.

- This is the order of the least distance and then of the smallest angle, decided without
  working an angle out. Two centres can lie at one distance on angles that
  double-precision arithmetic would not order alike in every language the rule is written
  in, and three whole numbers cannot differ.
- The three numbers are compared one after another and never packed into one. So the order
  sets the sheet no largest size short of 16 million units from the middle, where a
  distance number stops being exact in double-precision arithmetic.
- The blocks are searched a ring at a time, further out as each is used up, with no
  largest distance assumed. A word for which no block is found within 2^20 units of the
  middle is left unplaced, and the report of `layout place` names it. None is expected.

**The order of placing** is one order over the whole sheet in each run. It has to be,
since a block may reach over a boundary, and which of two neighbouring regions places
first then decides whose word has it.

- The patterns and grammar words of the grammar region and its categories come first.
  Their order is not by commonness. Patterns are placed in the order of their
  `syllabus_number`, each followed by the grammar words that stand with it, and a grammar
  word that no pattern uses comes last. Grammar words that come together are placed in the
  order of their IDs.
- Every other word follows, commonest first, by file 01's `word.zipf`, a word without one
  last, and then by ID.
- The number a tile gets in this order is its `ord`. A later run counts on from the
  greatest `ord` in `layout.tsv`.
- So the angle says what kind of thing a word means, and the distance says how common it
  is. What the learner knows starts near the middle and spreads outward, and what comes
  next lies at its edge.

**The first placement** works in this order.

1. The candidates of 4.2 are found.
2. The full turn, from 0 to 7,200, is divided among the grammar region, `rest` and the
   candidates of the top level, and then each region's span among the candidates under it,
   from the top down. Each division is done by the five steps below, and a candidate for
   which there is no room is dropped there.
3. The lanes of the top level are made (below).
4. The regions that remain get their codes (2.1).
5. The words left with no region go by the concepts closest to them, or to `rest` (4.2).
6. Every word and pattern is placed, by the rule above.

**A span is divided in five steps.**

1. **The parts.** They are the candidates directly under the region, and a wedge for the
   region's own words. A part's weight is its count of words and patterns: for a
   candidate, all that stand under it. The own wedge is kept even where the region has no
   own word, because later words and later regions of that kind will need it (4.4). At the
   top level the grammar region is a part as a candidate is, with its patterns and grammar
   words for its weight. The own wedge there is the span of `rest`, and its words are
   those that neither a candidate nor the grammar region stands above. A region with no
   candidate under it is not divided: its whole span is for its own words. The full turn
   is divided even where the top level has no candidate, between the grammar region and
   `rest`.
2. **The least width.** At the top level every part gets at least `top_span_min`, and
   `rest`, which is the own wedge there, twice that: a narrower wedge does not read as a
   region of its own, and could not bear a lane. Below the top level every part but the
   own wedge gets at least `span_min`, and the own wedge twice that. Where the span is too
   narrow for all of them, the candidate of the least weight, and of two such the later by
   anchor, is dropped: it is no region, nor is any candidate under it, and its words are
   the parent's own, which adds them to the weight of the own wedge. The grammar region is
   never the one dropped. This is repeated until the parts fit or no candidate is left.
3. **The order.** The sub-regions are put in the order given below, and the own wedge is
   last.
4. **The shares.** Each part's share is the span's width times its weight over the sum of
   the weights. While some part's share is under its least width, one such part is given
   its least width exactly: the one with the smallest weight, and of two such the later in
   the order. The others then share what is left in the same proportion. Where no part has
   any weight, each is given its least width, and step 5 leaves the remainder to the last.
5. **Whole ticks.** The boundary after each part is `from` plus the sum of the shares up
   to it, rounded down. The last boundary is `to`. Shares are kept as exact fractions
   until this step.

Every span of the first placement has `inner` 0.

**Lanes keep the regions of the top level apart.** A **lane** is a strip of paper, `lane`
wide, in which no block may lie. It runs outward along a boundary between two regions of
the top level, on the side of the region that comes before the boundary, and every such
boundary has one, the boundary at 0 ticks included. A lane keeps neighbouring kinds of
meaning visibly apart where the sheet is dense, with no line drawn, and it is where the
long threads run (4.18). A sub-region has no lane.

- **Where a lane begins.** Near the middle the wedges are too thin to lose a strip. A lane
  begins where the narrower of the two wedges it parts is `lane_room` wide: at the
  distance number `L`, which is the least whole number not under `16 × (lane_room × 7,200
  / (2π × n))²`, where `n` is the width of that wedge in ticks. For a wedge of
  `top_span_min` that is 13 units from the middle.
- **The heart.** Nearer the middle than the lanes begin, the wedges touch, and the
  commonest words of every kind stand round the middle with only the gutters between them.
- **The registry.** Each lane is a row of `registry/lanes.tsv` (2.1): the angle of its
  boundary in ticks, and `L`. The row is written when the lane is made and never changed.
- **Whether a block lies in a lane** is decided in double-precision arithmetic, and is
  written the same way in every language. Take the sine and the cosine of the lane's
  angle, each rounded to twelve decimal places. A block lies in the lane when three things
  hold. Its `D` is at least `L`. Its centre is ahead of the start of the boundary: `CX ×
  sine − CY × cosine` is over 0. And its corners reach into the strip: of the four numbers
  `x × cosine + y × sine`, one for each corner of the block with `x` and `y` in units, the
  least is under `−1e-9` and the greatest is over `−lane + 1e-9`.
- **No lane is made across standing tiles.** On the meanings sheet every lane is made at
  the first placement, once the top level is divided: a region that a later build adds at
  the top is a sub-region of `rest` (4.4), and has none. On the fields sheet the lanes of
  later fields are made at the first placement too (file 09 section 4.9). Should a lane
  ever have to be made after tiles stand, it begins at `L`, or at one more than the
  greatest `D` of a standing block that meets its strip where that is greater, and that
  number is what the registry holds.

**The order round the circle** puts like beside like. A region's vector is the mean of the
vectors of the built concepts under its anchor, made unit length. It has none where no
concept under it has a vector, or the mean has no length.

- Among sibling regions of meaning that have a vector, the one with the most words comes
  first, and of two such the earlier by anchor. Then, each time, comes the one closest to
  the last one placed, by cosine, the earlier by anchor breaking a tie. Siblings without a
  vector follow, in the order of their anchors.
- At the top level the grammar region comes after the regions of meaning, and `rest` is
  last, as an own wedge is.
- The categories are in the order of the smallest `syllabus_number` among their patterns.

**What this costs.**

- Near the middle a narrow wedge may hold no step at all: a wedge of fifteen degrees, the
  narrowest of the top level, first holds a block about four units out, and a sub-region
  may be far narrower than that. So the very commonest words of a small region stand a
  little way from the middle, and such a region is a thin line of tiles there, with its
  neighbours in meaning along it and not round it.
- A boundary between two regions is soft by less than one block, since a block needs only
  one step in its region.
- A region with sub-regions keeps a wedge that may stay empty for a long time.
- Inside a region the order is by commonness alone: two words of very close meaning share
  a region, and need not be side by side.
- Room for new regions is angle, which does not grow. The full turn holds twenty-four
  wedges of the top level's least width, and a region whose free arc (4.4) has fallen
  under twice `span_min` takes no more. A group that comes too late for a region of its
  own stays among its host's own words, and the report of `layout place` names it. `rest`,
  where every kind of meaning that the first build lacked must find its room, may start
  with as little as twice `top_span_min`.
- A word placed by its vector (4.2) may prove, once its meaning is settled, to stand with
  the wrong kind.
- A region's reach follows its share of the words, and nothing limits it. A trial
  placement of made-up words, spread among the regions as the first day's are, reached 214
  units from the middle at 13,000 words and 525 at 60,000. With nine tenths of all later
  words sent to one region it reached 1,677 units at 60,000 and 1,962 at 80,000: the
  placement held, and that region was one very long petal.

### 4.4 A later build

`layout place` runs again and adds only what is missing. Every run starts from the
registries alone, which are the rows, the regions with their spans and the lanes, and
keeps nothing that an earlier run worked out. So a run begun from the registries as they
stood before any build gives that build's rows again. It works in this order.

1. **Each new word finds the deepest region that exists above it**, by the tree as the new
   build has it. A new pattern finds its category, or the grammar region where the
   category is no region, and a new grammar word goes with its pattern as in 4.2. A word
   with no region above it is held at the top for now.
2. **Candidates are found** among the new words and patterns that found one such region,
   or the top. An ancestor that lies below that region in the tree, or for the top any
   ancestor, is a candidate where at least `region_min` of them stand under it, and so is
   a category that is no region yet, by the rule of 4.2 applied to them alone. A candidate
   may have candidates under it.
3. **Each candidate with none above it asks for a slice of its host**, the region its
   words found. For one at the top the host is `rest`: on the sheet the new region lies
   inside `rest`, and it is recorded as a sub-region of it.
   - The slice comes from the host's **free arc**: the angles of its span that no
     sub-region's span covers. For a region with no sub-region this is its whole span.
     Sub-regions lie first in a span and a slice is taken from the start of the free arc,
     so the free arc is always one arc, which ends where the span ends.
   - Candidates are taken in the order of their anchors (2.1), and each takes its slice
     from the start of the free arc as it then stands.
   - Where the free arc is narrower than twice `span_min`, the candidate is dropped, as in
     4.3. Its words are the host's own, and count as such for the slices that follow.
   - The slice's width is the free arc's width times the candidate's count, over that
     count and the count of the host's own words together, rounded down to a whole tick.
     Where that is over half the free arc it is that half, rounded down.
   - A slice narrower than `span_min` is widened to `span_min` only where that is at most
     `slice_raise` times its share. In whole numbers: where the free arc's width, times
     the candidate's count, times `slice_raise`, is at least `span_min` times the two
     counts together. Otherwise the candidate is dropped, as in 4.3: its words are the
     host's own, and count as such for the slices that follow. A small group that comes
     late would otherwise take many times the room its words need, at the cost of a host
     whose own words go on arriving.
   - The candidate's count is of the new words and patterns under it. The host's own words
     are those it has rows for, and the new ones that found it in step 1 and stand under
     no candidate. For `rest`, the words held at the top count as its own here, though
     step 5 may send some of them elsewhere.
   - The slice's `inner` is the host's `inner`, or one more than the greatest distance
     number of a step that a row of one of the host's own words holds and whose centre
     lies within the slice's angles, where that is greater. So every step the host's own
     words stand on stays the host's. Only the host's own rows count: a neighbour's block
     that reaches over a boundary (4.3) does not push the new region outward. Nothing can
     overlap for that, since a block must be free to be given.
   - A candidate with candidates under it divides its slice among them by the five steps
     of 4.3, all with the slice's `inner`.
4. **The regions made get their codes** (2.1).
5. **A word still held at the top** goes by the concepts closest to it, or to `rest`, as
   in 4.2.
6. **Every new word and pattern is placed** by the rule of 4.3. A new word of a region
   that already has tiles lands at its outer edge, or in a block left free further in.

**Nothing is ever moved to make room.** A region that grows faster than its neighbours
reaches further out than they do, and the sheet's outline stops being round. The words of
an ancestor that was too small to be a region stay where they were when it becomes one
later: the new region holds its new words only.

### 4.5 The sounds sheet

A table: one row for each opening consonant, with a row for none, and one column for each
rest of syllable. The order of both is fixed by two lists in `config.toml`,
`layout.sound_rows` and `layout.sound_columns`, which hold the values of file 01's
`sound.initial`, the empty value first, and of `sound.final`. Consonants are listed by
where in the mouth they are made, and the rests by their main vowel. It is the order of
the usual table of Mandarin syllables, so the sheet is laid out as a printed one is.
Printed tables do not all put the columns in one order, and which of their orders the
list takes is on the README's list for the build.

- **A place in the table is divided in five.** The four tones fill its quarters, in the
  order first, second, fourth and third clockwise from the top left, and the neutral
  tone is a smaller square laid over the point where they meet. A built sound has its
  cell in its fifth, and the rest is paper.
- **A sound's cell is drawn as 4.6's table draws a plate**, for the sound's state in
  `oral`. Its pitch shape (file 07 section 4.15) stands where a plate has its characters,
  in the ink that the table gives them. So a cell and a tile are read alike:
  - An unmet sound's cell is Blank, on the Paper of the sheet, and its shape is Ink at
    `unmet_ink`.
  - Where the value rests on inference alone, the cell is Blank with the table's band in
    the scale's colour, and its shape is in Ink.
  - A met sound's cell is the scale's colour for its value, with no outline, and its
    shape is in Ink, or in Blank where the value is under `white_below`.
  - The table's other two states do not arise on this sheet: its one view has a value for
    every met sound, and the frontier holds words and patterns alone.
  - A cell on a shown route, and the one under the finger, have round them the lines that
    4.6 draws round a plate. A selected cell is drawn as 4.6 draws a selected tile: where
    4.6 has the blue plate, which is a plate of Azurite, the cell is Azurite, and its
    pitch shape and its spelling are in Blank, each at the strength that its own range
    gives it (below).
  - What 4.6 gives in units and in `p`, a cell takes with its side for the height of a
    plate, which is 1.4 units: for a cell, `p` is its side on the screen, in px, over 1.4.
- **A small cell is plain.** The pitch shape comes in across `lod_char_px`, which is a
  range of two sizes of a quarter on the screen (4.16): it has no strength at the lower
  end and its full strength at the upper, with the smooth step of 4.7 between. A cell
  smaller than the lower end is a plain square, in its colour or in Blank with its band.
  An unmet one is then a white square and nothing more, and the white squares show how
  far the table reaches, as the white plates do on the other sheets (4.7). Nothing on this
  sheet appears at one size, for the reason 4.7 gives.
- **The sheet has one view.** A sound has an oral value and no other, so the sheet is
  read, tried and started over in `oral`, whatever view another sheet was left in, and the
  view keys do nothing here.
- **The cell under a point** is that of the quarter which holds the point, as a tile is
  that of the block which holds it (4.1): the paper round a cell inside its quarter counts
  as the cell. The neutral tone's cell is asked first, where the place has one, and it is
  under every point of its square and of its rim (the table below). A point in a quarter
  with no built sound, and on no neutral tone's cell, is on paper.
- **A cell is under the finger at every distance**, and a rest plays its sound at every
  distance. A press selects it, as a press selects a tile (4.8). The rule of 4.8 that a
  point of a touch finds a tile only where its characters can be read does not hold here:
  the sheet has no regions further out, and a sound is heard whether or not its shape can
  be seen.
- **A rest on a cell plays the sound**, after `look_ms`, met or not. For an unmet sound
  that is a look (4.9).
- **A row or a column has no heading.** The sheet is read by ear.
- **A spelling** is written under a cell's pitch shape, in the Latin face, for each
  sound that `map_spelled` lists. It comes in across `lod_chars_px`, as the pitch shape
  does across its own range.
- **Distance on this sheet** is the size of a quarter on the screen, in px. The furthest
  view is the greatest size at which the whole table is on the stage with one quarter to
  spare on each side, as 4.7 keeps one unit, and the nearest has one quarter fill the
  stage's square.
- **The sheet opens on the top-left corner of the table**, the first time it is shown
  after the program starts, as 4.7 has the other sheets open on their middle. The table's
  corner stands on the top-left corner of the stage: of the whole stage, and not of its
  square, which would leave bare paper to the left of the table on a stage wider than it
  is high. So the first row runs along the stage's upper edge and the first column down
  its left one. A quarter is at the upper end of `lod_char_px`, the least size at which
  the pitch shapes are in full. Where the furthest view is that size or nearer, the sheet
  opens in it, whole.
- Sliding, pinching, "show more", "go on" and the destination key work as on the meanings
  sheet, and so do the line under the finger and selecting by a press, from every distance
  as said above. So do the keys for nearer and further, on the size of a quarter where
  4.8 has `p`. Search does not. A change of distance goes by a cell as 4.7 has it go by a
  tile, by the middle of the cell.

**The measures of a cell** are shares of the side of a quarter, so they follow the
distance, and the three in px are the least a width may be. They are the design's own
and are not settings (4.16): they are those of the drawing on which the owner chose the
look of this sheet.

| What | Its measure, in quarters |
|---|---|
| A tone's cell | A square of 0.8 on a side. It stands 0.16 in from the two sides of its quarter that are edges of the place, and 0.04 from the two that face the other quarters, so that the four cells of a place are read as one group. |
| A cell's corners | A radius of 0.12 of the cell's own side |
| The neutral tone's cell | A square of 0.42 on a side, with its centre on the point where the four quarters meet. It lies over the corners of the four cells, and a rim of Paper is kept clear round it, 0.05 wide and never under 1.5 px, with its corners rounded about the same centres as the cell's. The rim, the cell and what stands on the cell are drawn after the four cells of the place and what stands on them, and so cover whatever of a band or a pitch shape lies beneath them. In this alone the sheet leaves the order of 4.15, which draws every plate before any band or character. |
| The neutral tone's pitch shape | A dot 0.176 across, with its centre 0.021 above the centre of its cell |
| The box of every other pitch shape (file 07 section 4.15) | 0.54 on a side, centred across its cell, with its centre 0.04 above the cell's, which leaves room beneath it for a spelling. What is drawn in the box is file 07's shape, the one drawing that a lesson has too, and where its lines run is on the README's list for the build. |
| The line of a pitch shape | 0.055 wide and never under 1.25 px, with round ends |
| The third tone's dotted rise | Round dots as wide as the line, with their centres about two of its widths apart, at half the strength of the rest of the shape |
| A spelling | Set at a size of 0.115 and centred across its cell, with its baseline 0.048 above the cell's lower edge. The neutral tone's is set at 0.075, beneath its dot, with its baseline 0.03 above its cell's lower edge. |
| A spelling's ink | That of its cell's pitch shape, so an unmet sound's spelling is at `unmet_ink` |
| The line round the neutral tone's cell, under the finger | Never under 2 px wide, where 4.6 has 3 px for a plate |

### 4.6 What a tile shows

The faces are file 07's, and so are the colours, with one more. The map adds **Blank**,
which is white, `#FFFFFF`, for its plates: on a sheet of Paper a white plate stands out as
a thing of its own, where a plate of Paper could only be an outline. File 07's table of
colours lists it (its section 4.20), and the night theme that file 07 leaves for later
will give it its counterpart there, as it will every colour of the map.

Widths are in px, which in this file are CSS px wherever a size on the screen is given.
The atlas alone is measured in the screen's own pixels, which 4.15 calls device px. `p` is
the count of px that one unit takes on the screen at the distance the sheet is seen from
(4.7). `clamp(v, a, b)` is `v`, raised to `a` where it is under `a` and lowered to `b`
where it is over `b`: a width given so follows the distance and is never too thin to see
nor too thick to bear.

| State | Plate | Characters | Edge, drawn inside the plate |
|---|---|---|---|
| Met, with a value in the view | The scale's colour for that value | Ink, or Blank where the value is under `white_below`, which is the dark end of the scale | None |
| Met, and the value rests on inference alone (`inferred`) | Blank | Ink | A band in the scale's colour for the value, `clamp(0.16 p, 1.5, 4.5)` px wide |
| Met, and the view has no value for it | Guide | Ink | None |
| Unmet | Blank | Ink at `unmet_ink` of full strength | None |
| Unmet, and on the frontier | Blank | Ink | Ink, `clamp(0.08 p, 1, 2)` px wide |

Two more lines are drawn outside the plate, so that neither hides what is on it. Only the
disc of a route's number, which comes with the first, laps over a corner of the plate:

| Line | Drawn |
|---|---|
| On a route that is shown (4.12) | A ring of Azurite 0.11 units outside the plate, 3 px wide at every size, and the tile's number on the route in a disc of Azurite whose centre is the plate's upper right corner. The disc has a radius of `clamp(0.3 p, 7.5, 14)` px, and the number is in Blank, in the Latin face. |
| Under the finger (4.8) | A line of Azurite `clamp(0.11 p, 3, 6)` px wide, whose inner edge is 0.07 units outside the plate. Where the tile is on a shown route too, its ring is not drawn, since the line, at least as wide as the ring and nearer the plate, stands in its place, and its number stays. |

**A selected tile is the blue plate** (4.8). Its whole plate is Azurite, whatever its
state. Its characters are in Blank, and so are a pattern's corner marks and the dots of
its gap, at a strength of `min(1, 2 × s)`, where `s` is the strength of the characters by
`read_px` (4.7). So they are in full from the middle of that range, which is the furthest
distance at which a tile comes under the finger (4.8), and in full whether the word is met
or not. The edge or the band inside its plate, and the squares behind its characters, are
not drawn while it is the blue plate. A selected tile that is also under the finger has
the line round the blue plate. On a shown route a selected tile keeps its number and its
ring, round the blue plate. Under the finger the line stands in the ring's place, as the
table has it. The ring round an unmet character inside a word whose tile is the blue
plate (4.12) is drawn in Blank. One selected tile is not the blue plate: the tile that
was just tried, from the return to the learner's next touch or key (4.11). The owner
chose the blue plate in hands-on test 6, twice, over a ring of Azurite inside the plate's
edge.

- **Each state is told from every other at a glance**, and not by a thin outline alone. A
  tile with a value is the only plate in a colour of the scale, and a met tile with no
  value the only grey one. An inferred tile is white with a broad band of colour, and a
  tile on the frontier white with a thin black edge. An unmet tile and one on the frontier
  differ twice over: pale characters and no edge, against black characters and an edge. On
  a new profile the frontier is the only black on the sheet. A selected tile is the one
  exception, for as long as it is the blue plate: the plate covers its state, so it shows
  neither its value nor that it is on the frontier, and nothing else on the sheet shows
  them for it.
- **Filled means answered, hollow means inferred.** A plate filled with a colour of the
  scale holds a value that the learner's own answers gave. A white plate with a band of
  that colour holds one that rests on inference alone.
- **A plate with a value has no outline.** File 07 gives every confidence square a thin
  outline, because the light end of the scale is close to Paper. A plate needs none: it is
  told from its neighbours by being coloured where they are white.
- **The view has no value** for a node that tracks no skill of that kind: a pattern in the
  writing view, for one.
- **A tile's characters** are set in the Chinese face, since thousands are on screen, in
  one line and one to a slot (4.1). They are drawn from the distance at which they can be
  read (4.7), and further out a tile is its plate alone.
- **A pattern's tile** shows words that the pattern uses, and gaps, between two corner
  marks. A **gap** takes one slot and stands for what the pattern leaves open. It is the
  gap that keeps a pattern's two words from being read as one.
  - **The order of the words** is by the place in the pattern's `form` where each one's
    written form first appears, counted in characters. Of two at one place the longer
    comes first, and then the one with the smaller ID. A word whose written form does not
    appear there comes last, and of several such the one with the smaller ID first.
  - **The slots** are those of the first of these cases that the pattern meets, and a word
    is never cut:
    1. It uses no word: one gap.
    2. It uses two words or more, and the first two with a gap between them fit in
       `pattern_max` slots: the first word, a gap, the second word.
    3. It uses two words or more that do not fit so, or one word after which its `form`
       goes on: the first word, then a gap.
    4. It uses one word, and its `form` has text before the word and none after it: a gap,
       then the word.
    5. It uses one word in any other case, as where the word is the whole of its `form`:
       the word alone.
  - **The width is fixed when the tile is placed.** `layout place` works the slots out and
    gives the tile a block of one step more, and that `w` is never changed. Where a later
    build changes the words a pattern uses, the tile shows the first of these that fits in
    `w − 1` slots: the first two words with a gap between them, the first word and a gap,
    the first word, or one gap. The report of `layout place` names a tile that can no
    longer show its first word.
  - **The corner marks** are the sign of a pattern: two short lines that meet at a right
    angle by the plate's upper left corner, and two by its lower right. Each pair meets
    0.13 units inside the corner of the plate, and each line is 0.3 units long and
    `clamp(0.05 p, 1, 2)` px wide, with square ends and a mitred join, in the ink of the
    tile's characters.
  - **A gap is drawn** as three dots on the centre line of its slot, 0.26 units apart,
    each with a radius of `clamp(0.045 p, 0.75, 2.5)` px, in the ink of the tile's
    characters. The marks and the dots are drawn as lines and points, and are not
    characters of the face.
- **Each character's own colour** shows from near enough (4.7), on a word of two
  characters or more. Behind each character stands a square of its own, 0.96 units on a
  side with corners of radius 0.14 units, drawn as the table draws a plate for the state
  of that character's node in the view: in the scale's colour where it has a value, in
  Guide where it is met and the view has no value for it, in Blank with a band of the
  scale's colour where its value is inferred. An unmet character has no square. A
  character on its own square is in the ink the table gives that state, and as the squares
  come in its ink moves from the plate's to the square's. So a word half known shows which
  half, and a character has one colour in every word it is written in. Where it has one
  one-character word, that is the colour of that word's tile (4.1), since file 02 gives
  the two the same values (its section 4.8). A one-character word needs no square, since
  its plate says the same, and a pattern's tile has none.
- **An unmet word is pale and never grey text to be read.** File 07's rule that text is
  not set in Guide stands: `unmet_ink` is Ink made lighter, and such a tile is a place
  on a map before it is a word. Where it could be taught next it is a word to read, and
  its characters are black.
- **A word that is not ready** (file 01) is drawn as its state has it, which is nearly
  always unmet. Its card shows file 07's later mark, and it cannot be tried or made a
  destination.
- **The frontier** is what `learner_frontier` returns for `frontier_cost`: the words the
  program would teach next. Where no loop is on offer, no tile is on the frontier.
- **After an attempt** the plate's colour moves from the colour it had to the colour it
  has, as file 00 section 12 requires. With reduced motion it changes at once. The tile
  comes back selected. So that the blue plate does not hide the move, it is drawn then
  as 4.11 says.

**The view** decides which value colours a tile: `reading`, `writing`, `oral` or
`combined`, which are the views of `learner_confidence_map`. The band beneath the stage
shows the eye, the hand, the ear, and the three together, with the one in use in Ink and
the others in Guide. The map opens in `combined`.

### 4.7 Distance

How far the sheet is seen from is one number: `p`, the count of px that one unit takes on
the screen (4.6). Nearer is a greater `p`. This section is of the meanings sheet and the
fields sheet. The sounds sheet has its own measure of distance, with two ranges, a
furthest and a nearest view and an opening of its own (4.5).

**Everything that changes with distance is a fade, worked out from `p` alone.**

- **Nothing appears or goes at one size.** A thing that did would blink whenever the sheet
  came to rest at that size. A sheet of an earlier design, drawn at full size, did so.
- **Each thing that comes or goes has a range of sizes**, which is a setting of two
  numbers (4.16). Its **strength** is 0 at one end of the range and 1 at the other, and
  between them it is the smooth step `t²(3 − 2t)`, where `t` runs from 0 to 1 across the
  range. A thing is drawn at its strength: at 0 it is not there, at 1 it is there in
  full, and between them it shows through to what lies beneath it.
- **No strength depends on where the sheet stands.** So while the sheet only slides,
  nothing appears and nothing goes. On that earlier sheet, characters came and went at the
  edges of the stage as the sheet slid, because what was in view was worked out again as
  it moved (4.15).
- **No strength depends on the clock**, but for the arrival of a family (4.18) and the
  move of a colour after an attempt (4.6). The fade of a cut (4.12) is of the whole stage,
  and is no strength of a thing on the sheet. In a glide (below) the clock moves `p`, and
  every strength still follows from `p` in the frame that draws it.

| What | Its strength | Across the range | Measured on |
|---|---|---|---|
| The regions' marks (4.2) | Falls from 1 to 0 | `marks_px` | `p` |
| Characters, corner marks, the dots of a gap (4.6), and stitches (4.18) | Rises from 0 to 1 | `read_px` | `p` |
| The numbers of a route (4.6) | Rises from 0 to 1 | `numbers_px` | `p` |
| Each character's own colour (4.6) | Rises from 0 to 1 | `squares_px` | `p` |
| A sub-region's mark, as it takes over from its parent's | Rises from 0 to 1 | `submark_px` | The shorter side of the box round the blocks of the sub-region's built tiles, its own sub-regions' included, in units, times `p` |
| The room between two marks, by which the later gives way to the earlier | Rises from 0 to 1 | `mark_cover` | The distance between the two marks on the screen, over the sum of the radii of their discs |

- **Marks and words are never on the stage together.** `marks_px` ends where `read_px`
  begins, so the last mark is gone at the size at which the first character begins to
  show. A picture laid over faint words makes both hard to read. Whatever the two ranges
  become, the upper end of `marks_px` is never over the lower end of `read_px`. There is
  one exception: the mark of the region under the finger, and that of a selected region,
  stay to show which region each is, and go only as the characters come (4.8).
- **Further out than `read_px`, a tile is its plate alone**, in the colour and with the
  edge of its state, or in Azurite where it is the blue plate (4.6). The white plates of
  the unmet words show how far the sheet reaches, and the lanes show where one kind of
  meaning ends and the next begins (4.3). No line is drawn between regions. At the
  furthest view of a sheet of 13,000 tiles a plate is under 3 px tall, and a tile on the
  frontier, or one whose value is inferred, can hardly be told there from an unmet one.
  They are told apart from nearer.
- **`read_px` was set by eye, in the face the sheet is drawn in.** In hands-on test 6 the
  owner read the sheet in the bundled Chinese face of file 07, on a screen of two device
  px to one CSS px, and set the range, and `unmet_ink` and the height of a character with
  it (section 7). At the upper end of the range a character is 5.6 px high, and the owner
  could read it there, the pale characters of unmet words included.
- **A region's mark** is one picture, the first of the region's marks (4.2), on a disc of
  Paper. A region of the top level has a picture about 30 px across on a disc with a
  radius of 23 px, and a sub-region one about 22 px across on a disc of 16 px. A mark has
  that size on the screen at every distance, and stands on the centre of the tile that 4.2
  names.
- **A mark's strength** is the strength of all marks, by `marks_px`, times its own. Its
  own is worked out for one mark after another, in the order of the regions' codes:
  1. A region of the top level begins at 1, and a sub-region at its strength by
     `submark_px`.
  2. For each of its sub-regions that has a mark, that is multiplied by one less the
     sub-region's strength by `submark_px`. So a region's mark goes as its sub-regions'
     marks come.
  3. For each mark before it in the order, it is then multiplied by one less the product
     of two numbers: that earlier mark's own strength, as these steps left it, and one
     less the two marks' strength by `mark_cover`. So where two discs would lie on each
     other the later gives way, as far as the earlier is there to be covered.
- **A mark gives way by a fade and never by a jump**, as everything does. Every mark of
  the sheet is counted in step 3, on the stage or off it, so that sliding the sheet
  changes no mark. On a trial sheet of 13,000 tiles with 47 marks, the most that any
  mark's strength changed for one per cent of a pinch was 0.055 of full strength.
- **The whole sheet's size** is the greatest `p` at which, with the middle of the sheet at
  the centre of the stage, every block is on the stage with one unit to spare on each
  side.
- **The furthest view** is the whole sheet's size, or `p_far` where that is further out.
  So a small sheet can be seen from further out than holds it whole. The regions' marks
  are in full only from the lower end of `marks_px`, and the rule of marks and words
  above, with its one exception, has them gone before the first character shows. So on a
  sheet that is read whole they could not otherwise be reached. Seen from `p_far`, the
  first day's sheet is about a quarter of the width of a stage of 1,400 by 813 px.
- **The nearest view** is `p_near`, at which a character is 38.4 px high. There is nothing
  more to show beyond it.
- **A sheet opens with its middle at the centre of the stage**, the first time it is shown
  after the program starts (2.3). It opens at the whole sheet's size, or at the upper end
  of `read_px`, which is the least size at which characters are in full, where that is
  nearer. So a sheet small enough to be read whole opens whole. A larger one opens on its
  middle, where the commonest words stand, at the smallest size at which they read.
  Either way the first sight is of words that can be read, and never of a blank sheet. A
  trial sheet of the first day's size, 667 tiles, opened whole at 8.65 px to a unit on a
  stage of 1,400 by 813 px. That stage, on which this section's trials were run, is not
  one that file 07 lays out, since its proportions, 1.72 to 1, are not the trackpad's
  1.65 to 1. In a window of 1,440 by 900 px, the size of this machine's screen, file 07
  lays out a stage of 1,083.5 by 656.5 px. On that stage the made-up sheet of the first
  day's size in hands-on test 6 had a whole size of 6.984 px to a unit, a hair further out
  than the upper end of `read_px`, so it opened at 7. All of it was still on the stage. By
  its whole size the sheet reaches 46 units above or below its middle, and at 7 px to a
  unit the stage reaches 46.9, so nine tenths of a unit were to spare there, where the
  whole size keeps one unit.
- **How much is on the stage.** Further out than `read_px`, every plate: all of them, and
  on a sheet with more tiles than `draw_max`, the `draw_max` nearest the middle. With
  characters, a trial sheet of 13,000 tiles was slid across a stage of 1,400 by 813 px,
  and the most counted on it at once was 3,708 tiles with 7,976 characters at 7 px to a
  unit, where characters are in full, 2,860 tiles with 6,156 characters at 8 px, and
  544 tiles at 20 px. The trial counted a tile from a little before its block reached the
  stage, at a margin of `1 + 16/p` units round it, so each figure is somewhat over what
  the stage itself touches. With the sheet's middle at the centre of the stage, the same
  count gave fewer: 3,598 tiles at 7 px. Those were the sizes the trial tried. The most
  characters are on the stage at the size where they begin, the lower end of `read_px`.
  Just nearer than that, at 5.303 px to a unit on the stage of 1,083.5 by 656.5 px, the
  most that touched the stage in a run of hands-on test 6 played by script was 3,625
  tiles with their 7,736 characters, on a made-up sheet of 60,000 tiles. Under the
  owner's two fingers, which slid that sheet from the same size and pinched a little, as
  many as 3,962 tiles touched the stage, and as many as 8,140 characters. Section 4.15
  holds the renderer to both loads, every plate further out and every tile the stage
  touches nearer, and to no figure of a trial.
- **Pinching and the keys** change the distance. The distance has no fixed stops: `p` may
  be any number from the furthest view to the nearest. A pinch changes it as the fingers
  move, and a key by one step for each press (4.8). A change of distance by either keeps
  one point of the sheet where it stands on the stage, or in the second case keeps none:
  - **With a tile selected whose middle is on the stage**, that middle, wherever the
    fingers are.
  - **With a tile selected whose middle is off the stage**, no point is kept. The view
    moves so that the tile's middle comes to the centre of the stage while the distance
    changes, by the glide below.
  - **With nothing selected, and the line on a tile whose middle is on the stage**, that
    middle. The tile may be one that the last touch left the line on. For a pinch it is
    the tile the line was round before the pinch's first finger came down, since the
    second finger puts the line back there (4.8).
  - **Otherwise**, the point between the fingers for a pinch, and the centre of the stage
    for a key. That is so with nothing selected and the line on no tile, or on a tile
    whose middle is off the stage: no glide goes to a tile that is only under the finger.
- **Which of the four holds** is settled at the first event of a pinch, and holds until
  the pinch ends, and for a key at its press, but for a press during a glide, which
  belongs to that glide (below). What is asked is where the tile's middle is, and not its
  whole block, so that a tile kept in place does not leave its case as it grows past the
  edge of the stage. A region counts as a tile here, selected or under the finger, by the
  middle of its mark, for as long as the mark shows, and one whose mark has gone counts
  as none. A slide with two fingers stays free, and changes no selection. That a change
  of distance goes by the selected tile, and with none selected by the tile under the
  finger, is the owner's decision: a sheet that grew about another point took the tile
  away from the eye.
- **The glide** is the one movement of the view that the clock drives. It brings a
  selected tile whose middle is off the stage to the centre while the distance changes.
  - **By a key**, the distance and the place move together over `glide_ms`, by the smooth
    step above. A press of nearer or further during a glide multiplies or divides the
    distance that the glide is going to, and not the distance on the stage, so that three
    presses are three steps. The glide then runs for `glide_ms` from where the view
    stands, and it still ends with the tile's middle at the centre.
  - **By a pinch**, the distance follows the fingers as it always does, and the place
    moves to the centre over `glide_ms` from the pinch's first event. It finishes though
    the fingers lift sooner.
  - A touch, or a slide with two fingers, during a glide ends the movement of the place
    where it stands.
  - At the nearest view or the furthest the place still moves, though the distance
    cannot.
  - With reduced motion the view is put there in one step.

### 4.8 The hand and the keys

**Without a pointer**, which is how the map opens. The sheet is drawn on the stage of file
07 section 4.1, and the trackpad is the stage, as in a lesson. A tile has two states here,
and it can be in both at once or in neither. The tile **under the finger** is the one that
the line of Azurite of 4.6 is round, and a touch puts the line there. The **selected**
tile is the one that a press chose, or that an arrow key, search or the return from an
attempt did (below), and 4.6 says how it is drawn. A **press** is the trackpad pushed
down to its click with the finger on it.

1. Touch anywhere. The line is round the tile under the finger.
2. Slide. The line follows the finger.
3. Rest for `look_ms` on one tile. Its card appears beside it (4.9).
4. Press. The tile under the finger is selected, and what was selected before no longer
   is. A slip as the pad goes down is the one exception (below).
5. Lift. The line stays where it was, and a card stays if it had appeared. A lift selects
   nothing. Its own position is not read, as in a lesson (file 07 section 4.3).

- **Two fingers slide the sheet, and a pinch brings it nearer or further.** File 03's
  capture layer passes both on as `scroll` and `magnify` events (its section 4.1), since
  the map asked for them in `pad_enter`. A second finger ends the first finger's touch
  with `cancel`. The line then goes back to where it was when that touch began, and a
  card the touch brought is closed, so a slide or a pinch moves no line. A selection that
  a press made during that touch stays.
- **The web view works out which tile is under a touch**, from the points on the pad's
  channel and from where the sheet stands. Nothing chosen on the map is evidence, so the
  core need not decide it, as it must in a lesson.
- **A point of a touch moves the line, and a lift or a movement of the view does not.**
  The `down` of a touch and each of its `move` events put the line round the tile under
  that point, with one exception, which follows a slip (below). Over the paper between
  tiles the line stays on the tile it was last on in that touch. A touch that begins on
  paper has no tile under it until it reaches one, and until then the line is on no tile:
  it has left the tile that an earlier touch left it on. That is the owner's decision: a
  touch on paper clears the sheet of the card and the families that a rest brought, with
  no key. A lift leaves the line where it was. So does a movement of the view under a
  finger that stays still, by a key or by the glide of 4.7: the tile and its line move
  together, and the finger's next point puts the line under the finger. Each sheet keeps
  its own line. Two things take the line back to a tile it was round before: a second
  finger (above), and a slip as the pad goes down (below). One thing puts it on a tile
  with no touch at all: the return from an attempt, which leaves the line on the tile
  that was tried (4.11).
- **Of what the hand does, only a press selects.** Apart from the hand, an arrow key moves
  the selection (below), search selects the tile it finds (4.14), and the item that was
  tried is selected on the return from an attempt. File 03's layer reports a press with a
  `press` event (its section 4.1), which the map asked for in `pad_enter` with the two
  gestures. A press selects the tile that the line is round at the press's `at`, which is
  the moment the pad went down, with the one exception of a slip (below). The event can
  reach the web view after points that are later than its `at`, and those do not count.
  The tile stays selected as the finger goes on, slides or lifts. A press on another tile
  moves the selection there, and a press on the selected tile leaves it selected. A touch
  with no press selects nothing, however short it is. A light tap only moves the line, as
  any touch does, whatever the system's "Tap to click" is set to: a tap would select
  where the finger lands, and a tile is found by the slide and not by where the finger
  lands (section 7). That is the owner's decision.
- **A slip as the pad goes down.** Pushing the pad down to its click can roll the finger
  onto the next tile in the last tenth of a second. So a press looks back, within its own
  touch. Where the line came onto its tile less than `press_settle_ms` before the press,
  from a tile on which it had stood in that touch for `press_settle_ms` or more, the
  press selects the tile the line came from, and the line goes back to that tile. The
  line then stays there until the finger comes onto a tile other than the one it was
  taken back from, or the touch ends. The times compared are the press's `at` and the
  `at` of the points that moved the line. The look back never crosses the beginning of a
  touch: a press just after a finger lands acts where the finger landed, as any press
  does. A rest is counted on the tile the line is on, as always. That a press looks back
  is the owner's decision. `press_settle_ms` is a value to start from, fitted to one
  sitting (section 7).
- **What is no press.** While two fingers are down the first finger's touch has ended, so
  a press made then selects nothing. Pressing harder once the pad has clicked does
  nothing more.
- **A press with the line on no tile lets the selection go**, at once, and nothing is
  then selected. That is a press by a touch that began on paper and has reached no tile.
  Escape lets it go too, once nothing is open (below). No lift, no slide and no second
  finger lets a selection go.
- **One item is selected at a time on each sheet.** Changing the view leaves the
  selection alone, and each sheet keeps its own. Back from an attempt, the item that
  was tried is selected, with no card, and section 4.11 says how it is drawn until the
  next touch or key.
- **A rest is of a finger that is down.** A rest of `look_ms` on one tile brings that
  tile's card, whether or not a tile is selected, and a rest of `family_rest_ms` lights
  its families where no tile is selected (4.18). The clock of a rest starts at the `down`
  of a touch, and starts again each time the line changes tile and at each movement of
  the finger over paper. So a finger that crosses paper brings no card and lights no
  family, and one that goes from a tile onto the paper beside it and stops there rests
  on that tile. A lift ends a rest: nothing that had not appeared by then appears
  afterwards.
- **A card that a rest brought closes** when the line leaves its tile, by Escape (below),
  or when a second finger ends the touch that brought it. Paper that the finger slides
  onto keeps the line, and so keeps the card, and a touch that begins on paper takes the
  line off its tile, and so closes the card. A press neither brings such a card nor
  closes one, and a lift leaves one that had appeared. The card that comes for the later
  mark alone has its own rule (4.9).
- **A point of a touch finds a tile only where its characters are at half their strength
  or more** (4.7), which with the values of 4.16 is from 6.125 px to a unit. The tile is
  the one whose block holds the point (4.1).
- **Further out** no word can be read, and a point of a touch finds a region in a tile's
  place: the smallest whose span holds the point and whose mark is at half its own
  strength or more (4.7), or failing one the region of the top level there, where it has
  a mark. A press selects that region, in place of a selected tile, and the keys then act
  on it. A point with no such region counts as paper, and paper, the rest that brings a
  card, the slip at a press and letting go are for a region as they are for a tile.
- **A region under the finger** is shown by its mark, with a ring of Azurite round it,
  3 px wide and 1.5 px outside the disc. **A selected region** is shown by its mark on a
  disc of Azurite, where every other mark has a disc of Paper (4.7). Both are drawn over
  every other mark, and the one under the finger over the selected one, at the strength
  by which characters are absent, which is one less theirs: each stays while the other
  marks go, and goes as the characters come.
- **A region's card** shows its marks, which are the pictures of up to `mark_count` of its
  words (4.2), a line inked along the share of its tiles that are met, and a square in the
  colour of the average value, in the view, of those that are. Both are worked out as file
  02's roll-ups are (its section 4.8), over the region's tiles, sub-regions' included, so
  that the card speaks of what is in front of the learner. A region with nothing met has
  an empty line and an empty square, and one whose met tiles have no value in the view has
  an empty square.
- **A selected tile lights its families**, at once and for as long as it is selected
  (4.18). With no tile selected, the rest that lights a tile's families (above) is
  shorter than the card's, so the threads are seen first.
- **Where the pad lets go by itself**, with a `released` event for any reason but
  `leave` (file 03), the cursor is back, and the map goes on with the pointer. The next
  key press or click on the sheet takes the pad again with `map_enter`. Such a click
  takes the pad and does nothing more: it selects nothing.
- **Where the first touch comes from a trackpad of another shape**, the map lays its
  stage out again, as file 07 does.

**The knock.** While a finger is on the map and the pointer is not in use, the trackpad
gives a **knock** each time the tile under the finger changes to another tile: each time a
point of a touch brings the line onto a tile that it was not round just before. That is so
as a touch begins on a tile other than the one the line was left on, and as it slides from
one tile onto another, straight across or by way of paper. A touch that begins on the tile
the line is already round gives none, and neither does a finger that comes back from paper
onto the tile it left in the same touch, since the line never left that tile. Whether a
tile is selected makes no difference. A knock is one short beat of the trackpad, which
the finger feels and the ear can hear. File 03's layer makes it when the web view asks
with `pad_knock` (its section 4.1). It lets a sliding finger feel each word it comes
onto. Nothing rests on a knock felt by a finger at rest: in hands-on test 6, with the pad
held and a finger resting still, the owner marked as felt 3 knocks of 6, where the test
asked for 5.

- **One kind of knock for every tile**, on every sheet, a cell of the sounds sheet
  counting as a tile. Whether a region under the finger further out, or a small tile of
  the detail view (4.10), gives one is on the README's list for the build.
- **At most one in `knock_gap_ms`.** A change of tile that comes less than `knock_gap_ms`
  after the last change that gave a knock gives none, and none is given for it later.
  Both are timed by the `at` of the point that made them, the touch's own time (file 03
  section 3.1). So a slow slide knocks at every tile, and a fast crossing of many tiles
  knocks no more than once in `knock_gap_ms`. The owner tried the knock so in use, and
  kept it (section 7).
- **Nothing else knocks.** Not the finger's passing onto paper, where the line stays on
  its tile. Not a press. Not a stop of the view: the nearest view, the furthest, or the
  edge past which the sheet slides no further. Not a change that no point of a touch
  makes: the line going back at a press, or when a second finger ends the first finger's
  touch, a selection that a key or search moves, the return from an attempt, which puts
  the line on the item that was tried, or the view moving under a finger that stays
  still.
- **It is on unless the learner turns it off**, by the preference `map.knock` (2.3),
  which is among the map's settings (file 07 section 4.21).
- **It is the map's alone**, by the owner's decision: nothing else in the program asks
  for a knock (file 03 section 4.1).
- **Where file 03's layer has switched the knock off** because the system was slow to
  make one (its section 4.1), the map asks for none until the program is next started
  (section 6).

**With a pointer.** Where `map_enter` returns `pointer` true, the cursor shows, and it
stands for the finger. The line is round the tile under the cursor, and on no tile where
the cursor is over paper. A rest of the cursor on a tile brings its card. A click selects
the tile under the cursor, at once and with no look back, and a click on paper lets the
selection go. That holds of the click that the system makes of a tap as well, since the
cursor does not move when a finger lands: the pointer is the one place where a tap
selects. Two fingers or the wheel slide the sheet, and a pinch or Command with the wheel
changes the distance. Command with the wheel counts as a pinch for the point that a
change of distance keeps, with the cursor standing for the point between the fingers
(4.7). Every key is the same.

**Keys**, read by position as file 07's are, one for each hand where the action is
common:

| Action | Left side | Right side |
|---|---|---|
| "Go on": try the selected item (4.11) | Left Shift, tapped alone | Right Shift, tapped alone; Return |
| Hear the selected item | Space | Space |
| Show more: open or close the detail view (4.10) | `W` | `.` |
| Make it a destination, or drop it (4.12) | `D` | `K` |
| Mark as seeming wrong, in the detail view | `F` | `J` |
| Start over, held, in the detail view (4.13) | Shift + `Z` | Shift + Delete |
| Search (4.14) | `S` | `L` |
| The view: reading, writing, oral, combined | `1` to `4` | `1` to `4` |
| The next sheet | Tab | Tab |
| Nearer, further | `=`, `-` | `=`, `-` |
| Move the selection; with none, slide the sheet | Arrow keys | Arrow keys |
| The key card | `` ` `` | `` ` `` |
| Close what is open; with nothing open, let the selection go; with nothing selected, leave the map (below) | Escape | Escape |
| Leave the map | `M` | `M` |

- **The keys that act on an item act on the selected one**: "go on", "hear", "show more"
  and the destination key. With nothing selected they do nothing, as a key with nothing to
  act on does in a lesson (file 07 section 4.2), though a tile is under the finger and its
  card is open.
- **An arrow key** moves the selection to the nearest tile that lies within 45 degrees
  of its direction. A selection moved by a key brings no card: "show more" opens the
  item. With nothing selected an arrow key slides the sheet, though a tile is under the
  finger. The arrow keys are also how a tile of a thin sub-region near the middle is
  reached without a fine finger: a press on a neighbour, and then the arrows.
- **Nearer and further** multiply and divide `p` by `zoom_step` at each press, and never
  past the furthest view or the nearest. Section 4.7 says which point of the sheet they
  keep in place.
- **A key that moves the camera does it by a step**, but for the glide named below: the
  frame after the press draws the sheet at its new distance or in its new place. Nothing
  is eased between the old view and the new: of the movements of the sheet, file 07 lets
  only that glide go by itself (its section 4.20). A step has no fade either: it shows
  the same part of the sheet, larger, smaller or moved along, so the eye keeps its place.
  A cut, which shows another part of the sheet, has one (4.12). This holds of an arrow
  key that slides the sheet, and of nearer and further with one exception: with a tile
  selected whose middle is off the stage, they bring it to the centre by the glide of
  4.7.
- **Escape** closes one thing at a time, the topmost first: the key card, the candidate
  bar or the card that mentions the pinyin tool, the detail view, which first goes back
  one item (4.10), and a card on the sheet. Closing a card changes no selection. With
  nothing open and something selected on the sheet that is shown, Escape lets that
  selection go, and nothing is then selected there: a tile, a region or a sound's cell
  alike, with the pointer as without. With nothing open and nothing selected, it leaves
  the map. `M` leaves the map at once, whatever is open or selected. That Escape lets a
  selection go before it leaves the map is the owner's decision.
- **"Hear"** plays `sound` of `map_item`. For an unmet word or pattern it works only in
  the detail view, so that a card gives away the meaning alone. A sound's cell under the
  finger plays on a rest (4.5), and "hear" plays the selected cell.
- **While the candidate bar is open** the keys are file 04's (its section 4.12): letters
  are letters, and none of the keys above is read. Escape with nothing typed closes the
  bar.
- **The keys that act are shown as symbols** in the band beneath the stage, as in a
  lesson. The map adds seven line drawings to file 07's set, in the same hand: a ring, for
  a destination; a lens, for search; an arrow turned back on itself, for starting over;
  two sheets, one behind the other, for the next sheet; a plus and a minus, for nearer and
  further; the eye, the hand and the ear side by side, for the combined view; and a key
  with a tone mark over it, for the pinyin tool.

### 4.9 The card and the look

**The card** is a small piece of paper beside a tile, laid over the sheet. A rest brings
the card of the tile under the finger, and section 4.8 says when that card comes and when
it closes. The later mark that answers a key which could not act (4.11, 4.12) is shown on
the card of the selected item. Where that item has no card open, a card comes for the mark
alone. That is so where the item was selected with no rest, by a press, a key, search or
the return from an attempt, and where it is not the one under the finger. The card stands
beside the selected tile or region, or at the nearest edge of the stage where that is off
the stage. It has no picture and no English on it, so it is no look. Escape closes it, and
so does a change of the selection. The line's leaving the tile does not, as it would a
card that a rest brought. That is the owner's decision.

| The item | Its card shows |
|---|---|
| A word with a picture | The picture of its first meaning |
| A grammar word, or a word that is not ready | File 07's later mark |
| A technical term | Its English, its short form and its describing sentences (file 09 section 4.6). It has no picture. |
| A pattern | The corner marks round its words, larger |
| A sound | Its pitch shape, larger. The sound plays. |

**A look** is the moment an unmet item's meaning or sound was given away: its card
appeared with a picture or English on it, its sound played, or its detail view opened. On
the fields sheet a term taken from the search by its English is looked at too, and file 09
section 4.9 says which term that is where several are shown by one English. The web view
reports it with `map_looked` at that moment. File 02 records a `looked` event, and from
then on takes no answer on that node as a sign of what the learner knew before (its
section 4.11).

- **A quick press and "go on" is not a look.** The card has not appeared, nothing was
  given away, and the item is tried cold.
- **Pale characters on the sheet are not a look.** They say nothing of what a word means
  or how it is said.
- **A region's mark is not a look.** Its picture stands beside no word.
- **A lit family is not a look.** Its threads say which words are written with a same
  character, which their characters already show.
- **The look is of the node whose card or view it was.** For a one-character word that
  is the word.
- A look teaches nothing in the model's eyes. The word is still unmet, and a loop still
  teaches it in full when its turn comes.

### 4.10 One item's detail view

"Show more" lays the view over the stage, as file 07's cards are laid: plain paper, and
the sheet beneath in Guide. "Show more" again, or Escape, closes it. For an unmet item
opening it is a look.

| Part | Holds |
|---|---|
| The left wing | The picture of the first meaning. A touch on it, or the left and right arrow keys, steps through the other meanings' pictures. A technical term has no picture, and its English stands there (file 09). |
| The square | A word: its characters, drawn from their strokes. A character: itself, with its parts beneath it, laid out as file 01's `slots` places them, each a square in its own colour. A pattern: its words between the corner marks, and under them its statement in the Chinese face, once every word it uses is met. A sound: its pitch shape. |
| The right wing | The met words of `used_in`, as small tiles in their colours, commonest first, as many as fit. |
| The band | The four marks, and the keys that act. |

- **A character's parts show here and nowhere else** (4.1). Each part's square is drawn as
  4.6 draws a plate for the state of the part's node in the view. A part that no question
  can reach is only ever hollow: white, with a band of its colour. A part that tracks no
  skill at all has no value, and its square is in Guide (file 02 section 4.8). A one-off
  piece is drawn in Ink on paper, since it is tracked nowhere.
- **The four marks** are the ear, the eye, the hand and the microphone, each over four
  segments in Ink. Here the ear stands for `listen` and the eye for `read`, the two that
  need no voice. The hand stands for `write` and `assemble`, and the microphone for
  `speak` and `read_aloud`. In the band of the sheet, and on file 07's closing screen,
  the ear and the eye stand for their whole skill families (file 00 section 4), which are
  not the families of 4.18.
  - The segments filled are one to four for the `step` that `learner_confidence` gives:
    `new`, `shaky`, `steady`, `fluent`. A skill with no step, one not yet practised or
    known by inference alone, fills none.
  - Where a mark stands for two skills it shows the lower.
  - A mark none of whose skills the node tracks is left out. So is a spoken skill that
    file 02 leaves out of a node's values while the microphone is off (its section 4.8).
  - For a one-character word the skills are those of `confidence` and of `char`
    together, so its hand mark is its character's.
- **No word is written in this view** but Mandarin, and a technical term's English.
- **A spelling** is written under the characters, in the Latin face, where `map_item`
  returns one. Outside a spelling lesson a spelling is seen here and under a cell of the
  sounds sheet (4.5), and nowhere else.
- **A character, a part or a small tile in the view** is chosen as a choice in a lesson
  is (file 07 section 4.3): touch, slide, lift. Lifting on one opens that item in the
  view's place, and no press is needed, as none is in a lesson. That is the owner's
  decision for now. Escape goes back one item, and then to the sheet. While the view is
  open, the item it shows stands for the selected one: the keys that act on an item (4.8)
  act on it, though no press selected it, and what is selected on the sheet does not
  change.
- **"Mark as seeming wrong"** works as in a lesson (file 07 section 4.18), on the picture
  or the strokes shown, through `learner_flag`.
- **A route** to an unmet item is shown along the bottom of the square: the unmet nodes
  of `learner_route`, in order, as small pale tiles. The last is the item itself, or,
  for a character, a part or a sound, the word the route goes through (file 02 section
  4.14). Where `learner_route` returns no route, the later mark stands there instead. A
  part on a route is seen here alone, since no sheet shows it.

### 4.11 Trying an item

"Go on" on a selected word, pattern, character, part or sound calls `map_try`.

- **The skill.** `map_try` takes, among the node's skills of the view's kind (file 00
  section 4), the one with the lowest confidence, an unpractised skill counting as lowest
  and the order of the table in file 00 section 4 breaking a tie. In `combined`, and where
  the node has no skill of the view's kind, it chooses among all the node's skills.
  `spell` is never chosen: it is not on the map (file 00). Where `lesson_start` cannot
  start the skill chosen, `map_try` goes on to the next, and returns the last reason where
  none starts.
- **A one-character word's skills** are, for this choice, its own and its character's
  writing skills together, as in the detail view (4.10). The word tracks no writing skill
  of its own (file 00 section 4), and a question of that kind is asked of the character.
- **The run** is file 07's (its section 4.13): one question, three tries on a node that
  has been taught and one on a node that has not, with the context `free`.
- **Coming back.** The run's last report is `{ offer, ended }`. The web view calls
  `map_enter` again and reads the values, the frontier and the routes afresh. The item
  that was tried is selected, and no card is open. Its families are lit from the return
  (4.18). Where no pointer is in use, the line is on its tile, as though a finger had
  left it there. Its plate is not yet the blue plate of 4.6: it is drawn in its own
  colours, and its colour moves from the one it had to the one it has, so that the move
  is seen. At the learner's next touch, the first finger of a pinch included, or at the
  next key, the wait ends, and the tile, where it is still selected, is the blue plate,
  as any selected tile is. What stands for that touch where the pointer is in use is on
  the README's list for the build. With reduced motion the colour changes at once, and
  the plate still waits for that touch or key. Indirect evidence may have changed other
  tiles, which change at once. A run that is left with Escape comes back the same way
  (file 07). That the tile waits so before it turns blue is the owner's decision.
- **After a wrong answer on an unmet item** the map shows the route to it, from
  `learner_route`, drawn as a destination's is until the selection changes. Nothing is
  set by this. The destination key sets it.
- **Where nothing was started**, whatever the reason, the item's card shows the later
  mark: this cannot be asked now.

### 4.12 Destinations and routes

The destination key on a selected item calls `learner_set_destination`, and on an item
that is one already, `learner_clear_destination`. Several may be active (file 02 section
4.14).

- **What the map offers as one.** A word or a pattern that is ready, and any character,
  part or sound. A region whose `concept` is not null, through that concept: the route is
  to the concept's words (file 02 section 4.14), wherever on the sheet they stand. A
  region of the fields sheet, through its `domain`: the route is the field's (file 09
  section 4.7). Not the grammar region, a category or `rest`, which are no nodes. Not a
  met item, nor a region, with nothing unmet on its route.
- **Where there is no way to it yet**, `learner_set_destination` returns no route and sets
  no destination (file 02 section 4.14), and the card shows the later mark.
- **The route** is ringed in Azurite: each word and pattern on it, numbered in the
  route's own order, with the ring and the number that 4.6 gives. A sound on it is ringed
  on the sounds sheet.
- **A character on the route** that is unmet, and is not the character of a one-character
  word that has a tile (4.1), is ringed inside each word of the route that is written with
  it, from the distance at which each character's own colour shows (4.7) and at that
  strength. The ring stands where the character's square would: it is 0.88 units on a side
  with corners of radius 0.1 units, and `clamp(0.03 p, 1.5, 2.5)` px wide. A part on the
  route is on no sheet, and is seen in the detail view (4.10).
- **Setting a destination** from the detail view closes the view and shows the sheet at
  the distance that holds the whole route. This is a cut with a fade over `fade_ms`, and
  not a glide: the glide of 4.7 goes with a change of distance that the learner is
  making, and a jump to another part of the sheet does not.
- **Several destinations** each keep their rings. Numbers are shown for one route at a
  time: that of the selected item, where it is a destination or was just tried.

### 4.13 Starting over

In an item's detail view, the start-over key held for `restart_hold_ms` starts the item
over in the view's kind of skill, or in every skill it tracks in `combined`. It calls
`learner_restart` with the node and the skills of that kind that the node tracks, and does
nothing where the node tracks none. A one-character word's tile stands for two nodes: the
writing view names its character, the reading and oral views its word, and `combined`
both.

- **What the learner sees.** While the key is held, the item's square moves from its
  colour toward the one it will have, and goes back if the key is let go early. File 02
  section 4.16 says what that is. An item started over in every skill it tracks is unmet,
  and pale. One kind can be all it tracks, as writing is for a character. An item with a
  skill left is still met, and its value in that view is zero, the lowest colour of the
  scale.
- **What is not undone** shows in the same view, because nothing else changes: the other
  marks keep their segments, and the item's parts and the words that use it keep their
  colours.
- **Taking it back.** `learner_confidence` lists the `restarts` the map may still take
  back (file 02 section 4.16). Where one of them names a skill of the view's kind, the
  same key, held, calls `learner_cancel_restart` with the newest such one, and the
  colour returns. Where none does, the key starts the item over.
- **One item at a time.** A region cannot be started over, and nothing on the sheet
  starts anything over. A whole new start is a new profile (file 02).

### 4.14 Search and the pinyin tool

Search finds a tile on the meanings sheet by typing. It uses file 04's candidate bar,
drawn along the bottom edge of the stage (file 07 section 4.13).

- **With the pinyin tool on**, the search key opens the bar. The candidates are those of
  `spell_candidates`, the words whose spelling the learner has been shown, that have a
  tile on the meanings sheet. A word that only a field brings has none (4.1), so it is
  left out even once its spelling has been shown. Taking one closes the bar, shows the
  sheet with that tile at the centre and its characters readable, and selects it.
  Readable is the upper end of `read_px`, where characters are in full (4.7): a sheet seen
  from nearer than that stays at its distance. The sheet is shown there by a cut with a
  fade, as a route's view is, and for the same reason (4.12).
- **With the tool off**, a word is found by browsing. The first time the search key is
  pressed, a card shows the tool's symbol and the "go on" key. "Go on" turns the tool
  on, and Escape leaves it off. Either way file 04's preference `pinyin.mentioned` is
  set and the card never comes again: afterwards the key does nothing while the tool is
  off. This is the one mention of the tool that file 04 section 4.9 allows. The card is
  not shown where that preference is already set.
- **A destination is not set by typing.** Search selects a tile, and the destination key
  then works on it as on any other.
- An unmet word cannot be found by typing, since its spelling has not been shown. It is
  found through the marks of its region. A technical term is found by its English, on the
  fields sheet (file 09 section 4.9).

### 4.15 Drawing

The sheet is drawn by one scene, under a camera that the map sets itself from the touches
and events it receives. What is said here of batches is of the meanings sheet and the
fields sheet. The sounds sheet is small, and the same scene draws it.

**What moves the sheet rebuilds nothing.**

- **What stands on a sheet is built once**, when the sheet opens, from what `map_sheet`
  returned. Nothing is made again while the sheet slides or is pinched: a list of what is
  in view that is worked out anew as the sheet moves is what lets characters come and go
  at the edges of the stage (4.7).
- **A slide** changes where the camera stands, and nothing else.
- **A pinch** changes the camera and `p`. Every strength of 4.7, and every width given in
  px, follows from `p` in the frame that draws it. It is worked out by the batch's shader,
  the small program that the graphics chip runs for each thing of a batch, and not tile by
  tile in script. The marks are the exception: each mark's strength depends on the marks
  before it, so the script works them out and gives each mark one number.
- **Only two things change a strength by the clock and not by `p`**: a family arriving or
  leaving (4.18), and a colour moving after an attempt (4.6), each for `fade_ms`. The
  fade of a cut runs on the clock too and changes no strength: in it one view of the
  whole stage gives way to another over `fade_ms` (4.7). A route set from the detail view
  is shown by a cut (4.12), and so is a tile taken from the search (4.14). A key that
  moves the camera does it by a step, which is one frame and has no fade (4.8), with one
  exception: where the middle of the selected tile is off the stage, nearer and further
  start the glide of 4.7. That glide, which brings such a tile to the centre of the stage
  as the distance changes, over `glide_ms`, is the one thing that moves the camera by the
  clock, whether a key or a pinch began it. Each of the two views of a cut, the frame of
  a step and each frame of a glide has the strengths that its own `p` gives, as any other
  frame has: where the clock moves `p` in a glide, the strengths follow `p`.

**The batches.** A batch is many things of one kind that the scene draws in one call.

| Batch | Holds | Changes when |
|---|---|---|
| Plates | A rounded rectangle for each tile: its place, its size, its colour, and the colour and width of its edge. The shader rounds the corners, from the size. | A view change, an answer, a change of the selection or a tried tile's turning blue (4.11) rewrites colours, and moves nothing |
| Characters | A glyph for each slot that holds a character: its place, its glyph in the atlas, and two inks, the one it has on its plate and the one it has on its own square, so that the move from one to the other (4.6) rebuilds nothing | As the plates do |
| Characters' own squares | A small rounded rectangle for each character of a word of two characters or more | As the plates do |
| Stitches | A line for each stitch | Its two words come to be both met, or cease to be so, which rewrites its strength (4.18) and moves nothing |
| Pattern signs | The corner marks and the dots of a gap, as lines and points with widths in px. They are not glyphs. | As the plates do |
| What follows the finger, the selection and the route | A family's threads, bars and knots, the rings and numbers of a route, the line round the tile under the finger, and the regions' marks. They are few. | The tile under the finger, the selection or the route changes |

A trial sheet of 13,000 tiles held 13,000 plates, 29,089 characters, at most 28,237
characters' own squares, 28,134 threads of which 376 were stitches, and 47 marks. The
number of stitches turns on the order of placing among the grammar words and among words
of one `zipf`. The trial placed both in the order it had made them, and the same words in
the order of section 4.3 gave 440 stitches, with the plates, the characters, the
characters' own squares, the threads and the marks the same.

- **Glyphs** come from one atlas that the web view draws once, from the bundled Chinese
  face, at the size a character has in the nearest view: `p_near` times a character's
  height in units, times the count of device px that the screen has to one CSS px. On a
  screen of two that is 76.8 device px.
- **The atlas has one channel**, which holds how much of each pixel a stroke covers. The
  ink is applied as a glyph is drawn, so one glyph serves every ink.
- **The atlas has mipmaps**: copies of each page at half the size, a quarter, and so on
  down, from which the scene draws a glyph that is shown smaller than it was drawn. A
  character is on the screen at every size from the lower end of `read_px` to `p_near`,
  and a glyph drawn far under its atlas size without them breaks up and flickers as the
  sheet moves. The earlier sheet of 4.7 showed it.
- **Its size.** With about 90 device px each way for a glyph, a page of 4,096 by 4,096
  device px holds about 2,000 characters, so the 3,000 to 4,500 characters of a full
  vocabulary take two or three pages. A page with its mipmaps is about 22 MB in one
  channel, against about 89 MB in four. These are worked out and not measured (section 7).
- **Pictures** are few: the marks and one card. The marks' pictures are drawn to textures
  when the sheet opens, so that none comes late when the sheet is first pinched out (4.7),
  and a card's picture when the card is first shown.
- **Which tiles are drawn.** The tiles are sorted once into squares of 16 units on a side,
  and a frame looks only at the squares that the stage touches. What is held to is that
  every tile whose block touches the stage is drawn, and not that only those are: a tile
  drawn just off the stage costs nothing, and one left out at its edge is the fault.
  Further out than `read_px` every plate is drawn, up to `draw_max` (4.7).
- **Which tile is under a point** is a division, which gives the step the point lies in,
  and then a look in a table, built once from the rows, of which tile holds each step.

**The order of drawing**, from the bottom up:

1. The sheet, in Paper.
2. The dot of Guide at the middle of the sheet (4.1), with a radius of 0.16 units, or of
   1.5 px where that is more.
3. The stitches.
4. The threads of the families: those that are leaving, then those that are arriving.
5. The plates.
6. The edges inside the plates: the frontier's, and the band of an inferred value.
7. Where the characters are not in full, the families' threads once more, over the
   plates, at the strength by which the characters are absent (4.18).
8. Each character's own square.
9. The characters, the dots of a gap and the corner marks.
10. A family's bars, then its knots.
11. The rings of a route, and the rings of its characters (4.12).
12. The line round the tile under the finger.
13. The numbers of a route.
14. The regions' marks, then the mark of a selected region, and last that of the region
    under the finger.

On the sounds sheet the neutral tone's cell is drawn out of this order, after the four
cells of its place (4.5). A card and the detail view are laid over the sheet.

### 4.16 Settings and starting values

| Setting | Start | Used in | Basis |
|---|---|---|---|
| `region_min` | 8 words | 4.2 | Own guess: a region smaller than this is a line of tiles too short to mark |
| `span_min` | 80 ticks, which is 4 degrees | 4.3, 4.4 | Own guess: about as wide as the block of a two-character word at the edge of the first day's sheet. It is the least width below the top level. |
| `top_span_min` | 300 ticks, which is 15 degrees | 4.3, and file 09 section 4.9 | Design: the narrowest wedge that reads as a region of its own, and wide enough to bear a lane from 13 units out |
| `lane` | 1.4 units | 4.3 | Design: the height of a plate, so that a lane reads as a row left out |
| `slice_raise` | 4 | 4.4 | Counted on a trial placement of 13,000 made-up words: the sheet reached 213.9 units from the middle with 50 regions, against 245.6 units with 60 regions where a narrow slice was always widened, and 191.7 units with 29 regions where it never was. To be tuned on real later words (section 7). |
| `pattern_max` | 7 slots | 4.6 | Design: two words of three characters and a gap |
| `stitch_max` | 5 square units | 4.18 | Design: it joins neighbours in one row, in rows next to each other, and one step aslant |
| `lane_room` | 3.4 units | 4.3 | Design: a wedge narrower than about two words and a lane cannot lose a strip |
| `mark_count` | 3 | 4.2, 4.8 | Design. The first is the mark on the sheet, and all three are on the region's card. |
| `layout.sound_rows`, `layout.sound_columns` | The order of the usual table of syllables, with its columns in the printed order that the build settles on | 4.5 | Design |
| `read_px` | 5.25 to 7 px to a unit | 4.7 | Set by the owner, by eye, in hands-on test 6, in the bundled face on a screen of two device px to one CSS px (section 7). The owner set the lower end, and the upper end is a third over it. |
| `marks_px` | 3.5 to 5.25 px to a unit | 4.7 | Design: it ends where `read_px` begins, which is how 4.7 keeps marks and words apart, with the one exception it names. Its lower end is set at two thirds of its upper end, and no rule holds it there. |
| `numbers_px` | 4.375 to 7 px to a unit | 4.7 | The owner's decision: a route's numbers are in full where its words are in full, at the upper end of `read_px`, and begin to come a little before the words do. No hands-on test has shown a route yet. |
| `squares_px` | 28 to 40 px to a unit | 4.7 | Design: a square 27 px across is the least that reads as a colour behind a character |
| `submark_px` | 96 to 144 px | 4.7 | Design: a sub-region's mark begins to come where its tiles take 96 px of the screen, three times the width of its disc |
| `mark_cover` | 0.6 to 0.9 | 4.7 | Worked out on the furthest view of a trial sheet of the first day's size, which was at 4 px to a unit, where a range of 1.0 to 1.4 hid most of the marks |
| `p_far` | 3.5 px to a unit | 4.7 | Design: the lower end of `marks_px`, where the marks are in full |
| `p_near` | 48 px to a unit | 4.7 | Design: a character is then 38.4 px high, and nothing more is shown beyond |
| `look_ms` | 600 ms | 4.5, 4.8 | Own guess. File 07's `tile_dwell_ms` is the like value for a sound tile |
| `unmet_ink` | 0.3 | 4.5, 4.6 | Set by the owner, by eye, in hands-on test 6, in the bundled face on a screen of two device px to one CSS px (section 7): plainly paler than Ink, and still a shape on a white plate at the smallest size at which characters are drawn, as a pitch shape is on the white cell of an unmet sound. |
| `white_below` | 1/3 | 4.5, 4.6 | Design: the two darkest stops of the scale, on which Ink is hard to read |
| `family_rest_ms` | 150 ms | 4.8, 4.18 | Set by the owner in hands-on test 6, with a finger on a sheet of 13,000 tiles (section 7). |
| `knock_gap_ms` | 60 ms | 4.8 | The owner's choice, after a sitting of hands-on test 6 tried three ways of giving a fast crossing: a knock at every tile, a softer pattern for tiles crossed fast, and this. The system's call has no strength, and its patterns felt alike (file 03 section 4.1). A later sitting of that test tried the value in use, and the owner kept it (section 7). |
| `press_settle_ms` | 100 ms | 4.8 | A value to start from. It was fitted to the presses of the last sitting of hands-on test 6, where every value from 80 to 150 ms gave the same counts, and it has not been tried by hand (section 7). |
| `frontier_cost` | The allowances in force, summed over the three kinds, as `learner_propose` returns them with the loop on offer (file 02 section 4.9) | 4.6 | What the next loop could teach |
| `lod_char_px` | 28 to 37 px | 4.5 | Own guess: a pitch shape in a quarter under 28 px is no longer a shape. The upper end is a third over the lower, as that of `read_px` is. |
| `lod_chars_px` | 120 to 160 px | 4.5 | Design, with its upper end a third over the lower as well |
| `draw_max` | 60,000 plates | 4.7, 4.15 | The size the sheet is designed for, with room |
| `zoom_step` | 1.5 times for each press | 4.8 | Design |
| `glide_ms` | 400 ms | 4.7 | A value to start from: the length of file 07's `shift_ms`. No sitting has tried a glide (section 7). |
| `restart_hold_ms` | 1,000 ms | 4.13 | Long enough not to happen by a slip |

The first ten are the pipeline's, in `config.toml`, and the others are the interface's.
`fade_ms` is file 07's. The measures of what is drawn, which 4.1, 4.5 to 4.8, 4.12, 4.15
and 4.18 give in units, in quarters of the sounds sheet and in px, are the design's own
and are not settings. Two of them the owner set all the same, in hands-on test 6 (section
7). One is the height of a character, 0.8 units, set by eye with `read_px` and
`unmet_ink`, in the bundled face. Where it is changed, no other measure follows it: the
lattice, the plate, the lane and the squares behind the characters stay as they are. The
other is the width of a route's ring, 3 px at every size (4.6).

### 4.17 The shared example

- **Placing.** `layout place` runs on tier 1. The concept of 好, "good", hangs under a
  kept ancestor that holds eleven words, so it has a region, `r0031`, inside the region
  of qualities. 好 is the commonest word of `r0031` and takes its free block nearest the
  middle: the two steps that begin at step 2 of row -3. Its row holds `i` 2, `j` -3 and
  `w` 2, and its one character has its centre 3 units to the right of the middle and 5
  above it. 你好 means a greeting, and stands in a region of things said, on the three
  steps that begin at step -5 of row 0. Both rows go into `registry/layout.tsv`.
- **A later build** adds tier 2. Three new words fall in `r0031` and take the next free
  blocks outward. 好 is still at step 2 of row -3.
- **A thread.** 好 was placed before 你好, and no tile written with 好 that was placed
  before 你好 stands nearer to it. So the hook writes a thread from slot 1 of 你好 to slot
  0 of 好. The two slots are far more than a stitch apart, so nothing of the thread shows
  at rest.
- **The first day.** The sheet opens with its middle at the centre of the stage: about 650
  white plates in wedges round the middle, with paper between them and lanes between the
  kinds of meaning. Every word is in pale characters, but for the words the first loop
  could teach, which are black inside a thin black edge. A few faint stitches join
  neighbours that share a character. Nothing is coloured. Pinched out to the furthest
  view, the words give way to one picture for each region.
- **A look.** The learner rests a finger on 你好. After 600 ms its card shows two people
  greeting, and `map_looked` records a `looked` event for `word:你好:ni3hao3`. When the
  reading search next reaches 你好 on its ladder, it checks the next word along instead.
- **After a loop** that taught 你好 and 好, both plates take their colours. When the
  learner rests on 好, with nothing selected, its family lights in blue after 150 ms: a
  thread runs beneath the plates to 你好 and on to every other word written with 好, with
  a bar under the 好 in each. Nearer in, from 28 px to a unit, 你 and 好 in 你好 each come
  to stand on a square of their own colour, and the square behind 好 is the colour of the
  tile 好.
- **The parts.** The learner presses the trackpad on 好, which selects it: its plate turns
  blue, and its family stays lit wherever the finger goes. "Show more" then opens its
  view, where 女 and 子 stand beneath it. In the view of 你, 亻 stands beside the one-off
  piece. 亻 is never asked on its own, so its square is hollow, and the piece is in Ink on
  paper. None of them is on the sheet.
- **Trying.** In the writing view, with 好 selected, the learner presses Return. `map_try`
  takes `write` on `char:好`, file 07 asks for 好 by hand, and the answer is wrong. Back on
  the map 好 is still selected, with its family lit and the line round it. Its plate is in
  its own colour for the moment, and that colour moves toward red. At the learner's next
  touch the plate is blue again.
- **A destination.** The learner pinches out, finds the picture of a computer among the
  marks, goes nearer, presses the trackpad on 电脑 and then presses `D`. Its plate is ringed
  and numbered. Nearer in, from 28 px to a unit, 电 and 脑 are each ringed inside it, since
  neither has been met and neither has a tile of its own here.

### 4.18 Threads

A **thread** joins two tiles that are written with a same character. A character has no
place of its own on the sheet (4.1), and the threads are how the sheet shows that words
are built of shared characters.

- **Which tiles a thread joins.** For each character a tile is written with, the tile is
  joined to the nearest tile before it in the order of placing, by `ord` (4.3), that is
  written with the same character. Nearest is measured between the centres of the two
  slots that hold the character. A character that stands twice in one word is taken at its
  first slot, and of two tiles equally near, the one with the smaller `ord` is taken. A
  pattern's tile is written with the characters that its slots show, and a gap makes no
  thread.
- **A family** is every tile written with one character. Its threads form a tree: each
  tile of the family but the first placed has exactly one thread for that character, to
  its nearest earlier relative. So a family of eighty words is seventy-nine threads, each
  to a relative as near as could be had, and not eighty lines from one point.
- **A later build adds threads between words and changes none.** A word's thread depends
  only on rows that were there before its tile, and the characters of a word never change.
  A pattern is the one exception. Its tile is written with what its slots show, which a
  later build may change (4.6), and a pattern that has left the build shows nothing. For
  each character that such a tile showed or now shows, that build may change the threads
  of the tile and of the tiles placed after it.
- **Where they are worked out.** By the `layout` hook (3.1), for each sheet apart, over
  the rows of its registry in the order of `ord`. A word's characters are those of its
  written form, which its ID holds (file 00). A row whose node the build no longer holds
  keeps its place in the order, so that the tree does not change when a word leaves. A
  pattern that has left the build shows nothing, and makes no thread. The hook writes to
  `thread` (2.2) the threads both of whose tiles are built, and only those are drawn.
- **A stitch** is a thread whose length, squared, is at most `stitch_max`: it joins
  neighbours in one row, in rows next to each other, or one step aslant. Stitches are the
  threads that show at rest.
- **At rest** each stitch is drawn in Ink, under the plates, from the centre of one slot
  to the centre of the other, so that only its part in the gutter shows. It is `clamp(0.09
  p, 1, 2.5)` px wide with square ends, at 0.6 of full strength where both its words are
  met and at 0.3 otherwise, times the strength of the characters at that distance (4.7):
  stitches come in with the words. They are few, about one word in sixteen on a trial
  sheet of the first day's size, and are an accent on the sheet and not a web over it.
- **One tile's families are lit at a time**: the family of each of its characters. Which
  tile that is turns on whether a tile is selected (4.8).
  - **With a tile selected**, they are that tile's. They come in as it is selected, over
    `fade_ms`, however it was selected: by a press, by an arrow key, by search or on the
    return from an attempt. They stay wherever the finger goes, and whether or not the
    tile is on the stage, so that the words it is joined to can be followed across the
    sheet. The tile under the finger lights nothing of its own meanwhile. They go out
    when the selection moves or is let go.
  - **With no tile selected**, they are those of the tile under the finger, once a finger
    has rested on it for `family_rest_ms` (4.8). They go out as the line leaves that tile,
    and they stay after a lift, as the line does.
  - A selected tile that has no family lights nothing, and no other tile lights anything
    while it is selected. A region has no family, and while one is selected the families
    are lit as with nothing selected.
  - That a selected tile keeps its families is the owner's decision: families that changed
    under the finger while another tile stood selected misled (section 7).
- **What is drawn.** Three things, all in Azurite:
  - every thread of the family, `clamp(0.1 p, 1.5, 2.5)` px wide with round ends, at 0.9
    of full strength where both its words are met and at 0.5 otherwise, under the plates,
    so that a thread runs in the gutters and the lanes and never over a word;
  - a **bar** under the shared character in every other tile of the family, 0.6 units long
    and 0.58 units below the centre of the slot, `clamp(0.07 p, 1.5, 3)` px wide with
    round ends;
  - a **knot** where a thread meets a plate other than that of the tile whose families
    are lit: a dot with a radius of `clamp(0.09 p, 1.75, 3)` px, on the edge of the plate
    at the point where the thread leaves it.
- **The rest is there so that a finger sliding across the sheet lights nothing.** A
  selection needs none, since a press is no slide. Families that go out do so over
  `fade_ms`, and at most one tile's families are arriving and one's leaving. With reduced
  motion they appear and go at once, after the rest where there is one.
- **Far out**, where the characters are not in full (4.7), a family's threads are drawn
  once more over the plates, at the strength by which the characters are absent, so that
  they are not lost among thousands of plates. They cover no word, since the characters
  are drawn over them (4.15).
- **A family is drawn whole**, whatever its size. No count cuts it short.
- **Only a shared character makes a thread.** A shared sound makes none. A route has its
  rings and numbers (4.12), and no line.

## 5. Technology choices

| Choice | Why | Evidence checked | Fallback |
|---|---|---|---|
| PixiJS 8, on its WebGL back end, drawing batches of rounded rectangles, glyphs and thin lines | The sheet is plates on a lattice, with a few thin lines beneath them. A scene of a few batches under a camera set from code is what it needs. | Version 8.23 of November 2026; MIT, from the repository's licence file. Its makers' benchmark moves 100,000 sprites. No figure for the web view of an app was found, and whether its batches take a shader of our own and a texture with mipmaps was not checked (section 7). | Canvas 2D with the same atlas, drawing only the tiles whose blocks touch the stage. It is the surest in a web view and loses smoothness far out. |
| Not Sigma.js, which the first plan named | It draws dots joined by lines, and lays labels over them. Plates as long as their words, their states and the regions would all be custom work on top, and its lines run over what they join, where a thread runs beneath. | Version 4 of November 2026, whose own site calls it a beta | |
| WebGL 2 and not WebGPU | Whether an app's web view has WebGPU switched on is stated nowhere | Safari 15's release notes for WebGL 2; Safari 26's for WebGPU, which do not speak of a web view | |
| One glyph atlas of one channel, with mipmaps, drawn with Canvas 2D from the bundled face | No tool in the build, and the face is used as it is. One atlas at the largest size serves every smaller one through its mipmaps, where an atlas for each size would step between them (4.15). | A signed-distance atlas was considered: its tools say nothing of Chinese, and fine brush strokes blur in it. That the web view makes mipmaps for a texture of one channel was not checked (section 7). | An atlas of four channels; text drawn straight to the canvas, in the Canvas 2D fallback |
| The layout written by our own rule, in plain Python | The rule is a sort and a search for the nearest free block. No library places points and promises never to move them. | UMAP's and t-SNE's ways of adding points were read: both fit new points to a stored embedding, and UMAP is reported to push them to the edge of a cluster | Rectangles set aside for each region with room to spare, which leaves the first sheet sparse |
| Region vectors from file 01's word vectors, with NumPy alone | A mean and a cosine | NumPy is already file 01's | |
| Scrolling and pinching taken from the system's own events | They carry the system's speed and the learner's own scrolling direction | AppKit sends both to the view under the cursor, and hands-on test 1 found that it still does with the cursor frozen (file 03 section 7) | File 03's layer works both out from the touches it sees (its section 7). Not needed |
| No map crate | Nothing here is a pure function worth testing without a window, except the pipeline's placement, which is Python | Design choice | A `map` module in the `lesson` crate |

A web view inside an app draws at no more than 60 frames a second on macOS. The request
to lift that is open in WebKit's tracker, and no setting does it. On the battery in Low
Power Mode it draws thirty (file 07 section 4.22).

## 6. Failure cases

| What happens | What the learner sees |
|---|---|
| The build has no `layout` rows, as in a build made before this module | The map key does nothing. |
| A profile holds a node the content no longer has | It is on no sheet (file 01 section 6). Its history is kept. |
| The trackpad cannot be read | The map opens with the pointer, and file 03's message says the mouse is in use. |
| The pad lets go by itself: the window loses focus, or the machine sleeps | The cursor is back and the map works with it. The next key or click takes the pad again (4.8). |
| The system is slow to make a knock, and file 03's layer switches the knock off (its section 4.1) | The trackpad knocks no more until the program is next started. Nothing is said. |
| WebGL cannot be started, or its context is lost and does not come back | The sheet is drawn with the fallback of section 5. Nothing is said. |
| A picture is missing for a mark or a card | The mark is left out. The card shows the later mark. |
| Nothing can be played for an item that was tried | The card shows the later mark (4.11), and the learner is still on the map. |
| A run started from the map is left with Escape | The learner is back on the map. Nothing was recorded but what file 07 records. |
| The content changes while the map is open | The open program holds `run.lock`, so `install` refuses (file 01 section 3.1). |
| A region has no picture for any of its words | It has no mark, and is found only from nearer in. |
| The window is at its smallest | The stage is smaller and everything else is the same: distance is in px to a unit. A smaller stage holds less of the sheet, so a sheet that opens whole on a large stage may open on its middle here (4.7). |
| A later build changes the words a pattern uses, and its tile is too short for the first of them | The tile shows what fits in its width: at the least, its corner marks round one gap (4.6). The report of `layout place` names it. |

## 7. Untested assumptions

| Assumption | Test | If it fails |
|---|---|---|
| The web view of the app draws 60,000 plates, and about 3,700 tiles with their 8,000 characters and the stitches beneath them, at a steady 60 frames a second while the sheet is slid and pinched | Hands-on test 6 found it so on this machine, on made-up sheets placed by 4.3 and drawn as 4.15 has it, with frame times logged. It was sat on mains power with Low Power Mode off, since the page of hands-on test 1 drew thirty frames a second on the battery in that mode (file 07 section 4.22). Far out and through a pinch to the nearest view, on the sheet of 60,000 tiles, none of 6,904 frames took longer than 18 ms, with 17 ms at the median, in runs played by script and under the owner's two fingers, with the pointer free and with the pad held. In the played runs every frame further out than `read_px` drew all 60,000 plates. At the size that puts the most characters on the stage, on sheets of 13,000 and of 60,000 tiles, no tile, character, square or stitch that the stage touched went undrawn, and of 6,903 frames one took longer than 20 ms: 75 ms, in a played run on a stage of 1,400 by 813 px. The others took 19 ms at the most. The owner saw no stutter, far out or there | The Canvas 2D fallback; then fewer tiles with characters, by raising `read_px` |
| Nothing blinks and nothing comes late: while the sheet slides no character appears or goes, and while it is pinched everything fades | Hands-on test 6 found it so, by the owner's eye, with the strengths logged as section 8 has them and pixels read back. While the sheet slid, at three distances, no frame changed a strength, and 171 readings of the pixels of a glyph, a square, a stitch, a plate or a mark, each made after the thing had moved, found it drawn as before. No frame wrote anything to the graphics chip, but where the sheet shown was changed, the selection changed or a family's lines were built. Through a pinch taken in steps, no strength changed by more than 0.053 of full strength from one frame to the next, where section 8 allows a tenth. The owner watched the sheet slide and pinch, and saw nothing blink and nothing come late | Find what is still made again as the sheet moves, or what still begins at one size (4.7, 4.15) |
| Characters of the bundled face can be read at the upper end of `read_px`, and pale ones at `unmet_ink`, on a screen of two device px to one CSS px | Hands-on test 6 found it so. The owner read the sheet in the bundled face, on such a screen, and set `read_px`, the height of a character and `unmet_ink` by eye, to the values of 4.16. At those values the owner read the characters of a sheet of 13,000 tiles at 7 px to a unit, where a character is 5.6 px high, and the pale ones at `unmet_ink` | Not needed: the values the owner set are those of 4.16 |
| The scene's batches take a shader of our own, which rounds a plate's corners and works a strength out from `p` | Hands-on test 6 found it so, in the app's own web view. Six pixels were read back: one just inside a plate's rounded corner, which was Paper, one further in, which was the plate's colour, and a glyph at four distances across its range, which had the strength that 4.7 gives for each. All six were right, and no frame wrote anything to the graphics chip to draw them | The strengths and widths worked out in script, for the tiles on the stage alone, and a plate drawn from a picture of a rounded rectangle, one for each length of word |
| WebGL 2 in the app's web view behaves as in Safari: its largest texture holds a page of the atlas, it makes mipmaps for a texture of one channel, and a lost context comes back after sleep. The atlas takes the pages and the memory that 4.15 works out. | Hands-on test 6 found the first two so, and logged the pages made and the memory they take. The web view's largest texture is 16,384 px on a side, where a page is 4,096. It made the mipmaps of a texture of one channel, and what was read back from them was right. The atlas of 4,501 glyphs took three pages, each of 22.4 MB with its mipmaps, a figure worked out from what was given to the graphics chip, since a page cannot read the web view's own memory. Its glyphs were drawn at 88.32 device px, for a character 0.92 units high, where the height the owner then set gives 76.8 (4.15), so the program's atlas takes no more. After the machine had slept the sheet was there when the screen came back, and its pixels were right. No context was lost in that sleep, so that a lost one comes back rests on a loss forced in a run played by script | Smaller pages; an atlas of four channels; redraw from scratch on return |
| Scroll and magnify events still arrive while the cursor is frozen and hidden | Hands-on test 1 found it so, with the figures in file 03 section 7 | File 03's layer works them out from the touches (its section 7). Not needed |
| A tile can be found by the finger and selected by a press, at the smallest size at which a tile comes under the finger (4.8) | Not yet found so. Hands-on test 1 found that a tile is found by touch and slide, and not by where the finger lands: with tiles 2.6, 3.3, 5.2 and 6.6 mm wide on the pad, 29, 28, 29 and 30 choices of 30, each made at the lift, were right, in 1.4 to 1.8 s at the median. The finger first landed 14 to 27 mm from the tile at the median, and every choice was made by sliding. Tiles drawn with their characters were not tried there. Hands-on test 6 tried them, on made-up sheets standing still at 6.125 px to a unit, with a ring round each named tile. Chosen at the lift, 20 named tiles of 20 were right (the row below). Choosing by a press was tried in the test's last sitting, and fell short. Of sixty choices, 58 were made by a press, and 54 of those selected the named tile, where nineteen in twenty were asked. The other two were made by a light tap, which that sitting allowed, and neither selected the named tile. Over the sixty, right or wrong, the time from the tile shown to the choice was 2.3 s at the median. Over the whole sitting 83 of 88 choices by a press were right, and 2 of 8 by a light tap. In every miss the line had been on the named tile just before. The owner then changed the rule: a light tap selects nothing, and a press forgives a slip (4.8). Replayed on the same presses, the slip's rule gives 57 right of the 58, and 86 of the 88. Neither change has been tried by hand. The check made by hand in section 8, step 4, settles it on the sheet as built | Raise `read_px` |
| A route's ring, 3 px wide at every size (4.6), is seen at once at the smallest size at which a tile comes under the finger | Hands-on test 6 found it so, and the owner chose the width there. On a made-up sheet of 13,000 tiles standing still at 6.125 px to a unit, twenty tiles named one at a time and ringed so, whose blocks were 2.2 mm wide on the trackpad at the median, were each found by the finger, in 2.2 s at the median from the tile shown to the lift. Twenty ringed with a ring that grows with `p`, `clamp(0.045 p, 1.5, 3)` px wide and so 1.5 px there, were found 19 times, in 2.7 s. The owner found the thinner ring harder to see. No other size was tried, and no route: the rings stood on named tiles | Not needed: the width is the owner's choice |
| A rest of `family_rest_ms` is right for a family: a finger sliding across the sheet lights nothing, and one that rests is not kept waiting | Hands-on test 6 found it so at 150 ms. With the pad held and a finger on a sheet of 13,000 tiles, the owner tried rests from 60 to 330 ms over ninety seconds and kept 150 ms, the value of 4.16. At 60 ms families lit under a finger that was still sliding. In the test's last sitting, where a selected tile kept no families of its own, a tile stood selected for 133 s of free use, and for 44 s of them the selected tile was wholly off the stage. Of the 115 families that lit meanwhile, 108 were another tile's, and the owner found that misleading (4.18). The owner's use of the first build tries the value again | Change `family_rest_ms` |
| A knock at each change of the tile under the finger, at most one in `knock_gap_ms` (4.8), is wanted and comes in time: none comes late or too often | Hands-on test 6 found it so, at 60 ms. With the pad held, the owner used the made-up sheets of 13,000 and of 60,000 tiles for 75 s each, from the middle of `read_px` to `p_near`, crossing tiles slowly and fast. The tile under the finger changed 676 times. 438 of the changes gave a knock, and 238 came less than `knock_gap_ms` after a change that had given one and gave none: 200 and 91 on the first sheet, 238 and 147 on the second. A knock was asked for 13 ms after its touch's own time at the median and 23 ms at the most, and no call took longer than 71 microseconds, where `knock_slow_ms` allows 50 ms (file 03 section 4.1). The owner answered that no knock came late and that there were not too many | Not needed: the owner kept the knock and the value. Where the system is too slow to give a knock, the map has none, as with `map.knock` off |
| A press that comes less than `press_settle_ms` after the line slipped from a tile it had stood on was meant for that tile (4.8) | Worked out on the presses of the last sitting of hands-on test 6, on made-up sheets of 13,000 and of 60,000 tiles, most of them at 6.125 px to a unit, and not tried by hand. Of 88 presses made for a named tile, 83 selected it as the test was sat, where a press acted on the tile the line was round. In three of the five that did not, the line had slipped onto a touching tile 2 to 69 ms before the press, under a finger that had not lifted and had rested 467 to 549 ms on the named tile. With the look back the same presses give 86 right of 88. The other two came 67 and 117 ms after the finger had landed elsewhere, and the look back does not mend them, since it never crosses the beginning of a touch. No right press for a named tile came sooner than 371 ms after the line last changed, and in the free use of that sitting none came sooner than 134 ms. In that free use the look back changes no selection, and every value from 80 to 150 ms gives the same counts throughout. The owner's use of the first build tries it | Change `press_settle_ms`; or take the look back out, so that a press acts on the tile the line is round |
| A glide of `glide_ms`, which brings a selected tile whose middle is off the stage to the centre while the distance changes (4.7), reads as one movement, and is not waited for | The owner's use of the first build. The owner asked for the movement after the last sitting of hands-on test 6, and no sitting has tried it | Change `glide_ms` |
| A family of a hundred words arrives within `fade_ms` with no frame lost | Hands-on test 6 found it so, at the sitting before its last, on a made-up family of that size on the sheet of 60,000 tiles. The family was lit ten times, five at 12 px to a unit and five at the furthest view. Its lines were built in 1 ms at the most, it was drawn in full 167 ms at the most after the rest that lit it had ended, which is `fade_ms` and one frame, and no frame of an arrival took longer than 20 ms. Thirty more lightings at the furthest view gave the same 167 ms, and the largest family of the sheet arrived in 166 ms. At the sitting before that one, one frame of 34 ms fell within an arrival | Build each family's lines when the sheet opens, and not when it is lit |
| A reply holding every tile and every thread of a large sheet, as JSON, reaches the web view without a visible wait | Hands-on test 6 found it so. The reply for the made-up sheet of 60,000 tiles, 23.2 MB of JSON, took 136 ms at the median of ten calls and 156 ms at the most, from the asking to the reply held by the page, and that for the sheet of 13,000 tiles, 5.0 MB, took 53 ms at the median. The same 60,000 tiles sent as bytes were 5.2 MB and took 65 ms | Send it in parts, or as bytes, through the binary reply Tauri offers |
| Marks that half give way to a neighbour do not read as clutter at the furthest view of a large sheet | The owner's judgement in hands-on test 6 found it so, on a made-up sheet of 13,000 tiles seen from its furthest view. At most 22 marks touched the stage in any frame, and at most 10 of them stood between a tenth and nine tenths of their own strength. The marks were stand-in pictures, and not the program's own | A narrower `mark_cover`, so that a mark is there or not |
| Wedges read as regions, and lanes as the edges of the kinds of meaning: a learner can say where a kind of meaning lives | The owner's judgement of tier 1's sheet, before any build is installed for use | Wider `span_min` or `top_span_min`, a larger `region_min`, a wider `lane`, or the fallback layout of section 5, each by placing afresh (2.1) |
| The commonest words of a narrow sub-region, which stand a little way out from the middle (4.3), are still found | The report of `layout place` on tier 1, which gives how far from the middle each region's first word stands | A wider `span_min`, by placing afresh (2.1) |
| `region_min` and the tree give tier 1 regions of useful size, and few words go to `rest` | The report of `layout place` | Tune `region_min`; add to `curation/hierarchy_stop.tsv` |
| A word's vector alone says what kind of word it is, for the words whose meaning is not settled | Read those words and the regions they took, in the report of `layout place` on tier 1, before any build is installed for use | A stricter floor of their own for these words, or send them to `rest` |
| `slice_raise` suits real later words as it suited made-up ones, and so do the sizes of families and the count of stitches, which were counted on a made-up vocabulary of 822 characters | The report of `layout place` on tier 2, read before a build made from it is installed for use: the regions made, the candidates dropped, and how far the sheet reaches | Tune `slice_raise`, and place tier 2 again from the registries as they stood before it |
| `layout place` gives the same rows on every run from the same inputs | Run twice into empty registries and compare | Find the unordered step; nothing else in it is random |
| A look of 600 ms is long enough to mean the picture was seen, and short enough not to be waited for | The owner's use of the first build | Change `look_ms` |

**Hands-on test 6 was of this sheet, at full size and by hand.** It was run in the app's
own web view, on made-up sheets placed by 4.3 and drawn as 4.6, 4.7, 4.15 and 4.18 have
them, in the bundled Chinese face, and the owner worked it with two fingers and with one.
It has been sat, and it showed the five things it had to show, which the rows above name:
speed, at 60,000 plates and at the size that puts the most characters on the stage;
steadiness, with nothing that blinks, comes late or goes while the sheet only slides;
reading, by which the owner set `read_px`, the height of a character and `unmet_ink` on
the bundled face; a named tile found by the finger, with a route's ring round it, and
chosen at the lift; and the rest of `family_rest_ms` before the family of a tile under a
resting finger lights. During the test the owner asked that a tile be selected by a press
and not at the lift. That was tried in the test's last sitting and fell short, as the row
on choosing a tile says, and in that sitting the owner chose how a selected tile looks
(4.6). The owner has closed the test's sittings. No sitting tried what the owner decided
after the last of them, so the build of the sheet has still to try it. That a press alone
selects, and looks back after a slip, is tried on the sheet as built by the check made by
hand in section 8, step 4. The selected tile that keeps its families, the point that a
change of distance keeps, the glide and Escape's letting a selection go are held by the
other checks of that step, and the wait of a tile that was just tried before it turns
blue by a check of step 7. How they serve is for the owner's use of the first build. No
sitting tried the selecting of a region either, and the look of a selected region (4.8)
is untried.

**The trial** that this file quotes figures from, as those of a trial sheet or a trial
placement, is one thing: made-up vocabularies, from the 667 words of a first day to
80,000, placed by the rules of 4.3, save that grammar words, and words of one `zipf`,
stood in the order the trial had made them (4.15). Its sheets of 667 and of 13,000 tiles
were drawn for the eye while the design was made, and not by the program's scene. Its
counts are of the placement, and hold however a sheet is drawn. Its sizes and times do
not, and hands-on test 6 measured them again.

## 8. Build steps and acceptance checks

The map is step 5 of the overview's build order. Its placement is built with step 1,
because `build` stops without it, and so is the hook of step 2 below, which is what stops
`build` and what copies the placement into the tables of `content.db`.

1. **Placement** (with step 1 of the build order).
   - `layout place` on tier 1 gives every built word and pattern one row. No two blocks
     share a step, every block has at least one step that is its region's own by the rule
     of 4.3, and no block lies in a lane. Whether one does is asked twice: by the test of
     4.3, and by a second test written with angles and distances.
   - A word's block is one step wider than its count of characters. A made-up word of
     seven characters is placed whole, and the report lists it. A made-up pattern that
     uses two words of three characters gets a block of eight steps, and one whose first
     two words and a gap do not fit in `pattern_max` slots gets a block for its first word
     and a gap.
   - The spans of the top level cover the full turn with no gap and no overlap, and so do
     a region's sub-regions and its free arc within its span. No span of the top level is
     narrower than `top_span_min`, none below it is narrower than `span_min`, and none has
     an `inner` less than its parent's. `rest` and the grammar region have rows. Every
     boundary between two regions of the top level has a row in `lanes.tsv`, with the
     `begins` that 4.3 works out.
   - After a first run, a search written apart from the placement finds, for every tile,
     no block of its width that its region could give, earlier in the order of 4.3 than
     its own, that was free when the tile was placed. Outside the grammar region, no word
     is nearer the middle than a commoner word of its region and of its length, except at
     equal distance.
   - In a category, the patterns stand in the order of their `syllabus_number`, each with
     its grammar words after it, and `ord` counts them in that order.
   - A made-up word with no kept ancestor and one `near` link takes the region of that
     concept, and one with neither goes to `rest`. A made-up word with no meaning takes
     the deepest region above the closest concept to its vector that has one, and the
     report lists it. One with no vector, or with no concept at `near_floor`, goes to
     `rest`. Given a meaning of another kind in a later run, the word keeps its row.
   - With `span_min` made so wide that a region's candidates do not fit, the one of the
     least weight is dropped and its words are the parent's own, the report names it, and
     the codes in `regions.tsv` have no gap. The grammar region is still there.
   - Run again, it adds no row. Run into empty registries twice, it writes the same files.
   - With twenty made-up words added under regions that exist, every earlier row is
     unchanged, each new word has an `ord` greater than every earlier one, and the search
     written apart finds no earlier free block for any of them.
   - A run begun from the registries as they stood before a later build writes that
     build's rows, regions and spans again. Begun from them with one lane's row taken out,
     it does not, which shows that the comparison can fail.
   - With `region_min` made-up words under one new ancestor, in a region whose free arc is
     at least four times `span_min` and where the group's share of that arc, times
     `slice_raise`, is at least `span_min`, a new region appears with one new span that
     holds no step on which a word of its host's own stands, and no earlier span row has
     changed. A second such group under the same region gets a slice that does not overlap
     the first. With the same done under no region at all, the new region is a sub-region
     of `rest`, and no lane is added.
   - Where the group's share, times `slice_raise`, is under `span_min`, no region is made,
     the report says so, and its words stand among the host's own.
   - A new region made inside one that a later build made has an `inner` no less than its
     host's.
   - Where the free arc is under twice `span_min`, no region is made and the report says
     so.
   - A made-up pattern whose words a later run changes keeps its `w`, and the report names
     it where its first word no longer fits.
   - Made-up words to 60,000, added in several later runs, are placed with nothing amiss:
     no two blocks share a step, no earlier row has changed, no block is without a step of
     its region or lies in a lane, and no word is left without a block. That holds with
     the later words spread among the regions as the first are, and with nine tenths of
     them sent to one region.
   - `build` stops and names a built word that has no row on a sheet it belongs to.
2. **The hook** (with step 1 of the build order).
   - `layout` has one row for each built word, pattern and sound on each sheet it belongs
     to (4.1), and none for a name. A pattern's `slots` are those of the first case of 4.6
     that it meets: one gap for a pattern that uses no word, and for one that uses two
     short words the characters of the first, a null, and the characters of the second.
   - Every `region` row has between one and `mark_count` marks, or none where no word of
     it has a picture. No mark names a word without an approved picture. Its `x` and `y`
     are the centre of one of the region's built tiles. `lane` holds every row of the
     lanes' registries.
   - `thread` has, for each built tile and each character its slots hold, one row that
     joins it to an earlier built tile with that character, unless the tile is the first
     placed of that character's family or the nearest earlier one is not built. The slots
     named hold that character. No earlier tile with the character is nearer than the one
     joined, by the measure of 4.18. `stitch` is 1 exactly where the thread's length,
     squared, is at most `stitch_max`. A gap has no thread. After a later build that
     takes no word or pattern away and changes no pattern's words, every thread row of the
     earlier one is unchanged. After one that changes a made-up pattern's words, every
     row that changed joins two tiles by a character that the pattern's tile showed or
     now shows.
   - `build` stops for a sound whose opening consonant is not in `layout.sound_rows`, or
     whose rest of syllable is not in `layout.sound_columns`.
3. **The sheet, drawn** (step 5). It is built on the values that hands-on test 6 set
   (section 7). With the pointer on:
   - On a new profile every plate is white and nothing has a colour of the scale. The
     characters of the frontier's tiles are in Ink at full strength, inside a thin edge of
     Ink, and every other tile's are at `unmet_ink`.
   - After a recorded loop is replayed, each met tile's plate is the scale's colour for
     the value `learner_confidence_map` returns, in each of the four views. On a value
     under `white_below` its characters are white.
   - A tile whose value is `inferred` is a white plate with a band of the scale's colour.
     A tile with no value in the view is a plate of Guide: a pattern in the writing view
     is.
   - A selected tile, other than one just tried that still waits (4.11), is the blue
     plate: a plate of Azurite with its characters in Blank, in full from the middle of
     `read_px`, whatever its state and whether it is met or not. One that is inferred, or
     on the frontier, shows no band and no edge while it is the blue plate, and a word of
     two characters shows no square behind a character. Its own colours are back when the
     selection moves or is let go. One on a shown route keeps its number and its ring,
     and has the line in the ring's place while it is under the finger (4.6).
   - Every character on the sheet has one height. A word of four characters has a plate
     4.4 units long, and its characters are as high as a one-character word's.
   - A pattern that uses two short words shows them in one line with the three dots of a
     gap between them, inside its two corner marks.
   - Each strength is what 4.7 gives for the `p` of the frame: nothing below the lower
     end of its range, full above the upper end, and a half at the middle, but for the
     characters, corner marks and dots of a tile that is the blue plate, which are in
     full at the middle of `read_px` (4.6). In no frame is a region's mark on the stage
     with a character, but for the mark of a region that is under the finger or selected:
     its strength and the characters' make 1 together in every frame (4.8).
   - With the sheet slid across the stage at one distance, no strength changes from frame
     to frame, and every tile whose block touches the stage is drawn in every frame.
   - Over a pinch from the furthest view to the nearest in steps of one per cent, no
     strength changes by more than a tenth of full strength in one step. On the trial
     sheet of 13,000 tiles the most was 0.055 (4.7).
   - A sheet whose whole size is nearer than the upper end of `read_px` opens whole, and a
     larger one opens on its middle at that end. The furthest view of a small sheet is
     `p_far`, and of a large one its whole size.
   - A region's mark is one picture on its disc. A sub-region's comes, and its parent's
     goes, across `submark_px`. Of two marks whose discs would lie on each other, the
     later by code is the fainter.
   - No part is drawn on the sheet, at any distance.
   - A stitch shows only in the gutter between its two plates. Its strength is that of the
     characters, times 0.6 where both its words are met and 0.3 otherwise.
   - With no tile selected, a rest of `family_rest_ms` on a tile lights the family of each
     of its characters: every thread of it beneath the plates, a bar under the shared
     character in each other tile, and a knot where a thread meets another plate. A rest
     that ends sooner lights none. The families go out as the line leaves the tile. With
     reduced motion a family comes and goes at once, after the same rest.
   - A tile lights its families as it is selected, with no rest, however it is selected
     (4.18): here, by a click. They stay while a rest is made on other tiles, none of
     which lights anything, and they stay when the sheet is slid so far that the selected
     tile is off the stage. They go out when the selection moves or is let go. A selected
     tile with no family lights nothing, and neither does any other tile then. With a
     region selected, families are lit as with nothing selected.
   - With the word 好 and its character both met, from `squares_px` the square behind 好 in
     你好 has the colour of the tile 好 in every view.
   - The sounds sheet has no heading. With the pinyin tool off no cell shows a spelling.
     With it on, a cell shows one only where a word whose spelling has been shown is
     written with that sound: with 你好 shown, `sound:hao3` and `sound:ni3` have one and
     `sound:ni2` has none.
   - On the sounds sheet a cell is drawn as a plate is. On a new profile every cell is
     white, with its pitch shape at `unmet_ink`. After a recorded loop is replayed, a met
     sound's cell is the scale's colour for its value, with no outline, and its shape is
     white on a value under `white_below`. A cell whose value is `inferred` is white with
     a band of the scale's colour. A cell smaller than the lower end of `lod_char_px` is
     its square alone, and an unmet one has nothing on it. A neutral tone's cell and its
     rim of Paper hide the band and the pitch shapes of the four cells of its place
     wherever those lie beneath them (4.5).
   - The sounds sheet opens with the corner of its table, where its first row and first
     column begin, on the top-left corner of the stage, which is not that of the stage's
     square, and with a quarter at the upper end of `lod_char_px`. A made-up table small
     enough for its furthest view to be that size or nearer opens whole (4.5).
4. **The hand.** With the pad taken:
   - A touch puts the line round the tile under it, a slide moves the line, and a lift
     leaves it where it was: none of them selects (4.8). Over paper the line stays on the
     tile it was last on, and a touch that begins on paper has the line on no tile until
     it reaches one. With no tile selected, the families that a rest lit stay when the
     finger lifts (4.18).
   - A `press` selects the tile that the line was round at the press's `at`, though the
     event is delivered after later points that moved the line. A press on another tile
     moves the selection, and a press on the selected tile leaves it selected. A touch
     that lifts with no `press`, however short, selects nothing, and neither does a press
     made with two fingers down. A tile that a press selects, or an arrow key, lights its
     families at once, with no rest (4.18). While it is selected, a finger that slides
     onto other tiles and rests on them lights nothing of theirs, and the selected tile's
     families stay lit, as they do when two fingers slide the sheet so far that the tile
     is off the stage.
   - Where the line came onto a tile 50 ms before a press, from a tile on which it had
     stood for 500 ms in the same touch, the press selects the tile it came from, the line
     is round that tile again, and no knock is asked for. The line stays there while the
     finger moves on inside the tile it slipped onto, and moves when the finger comes
     onto a third tile. Where the line came onto its tile `press_settle_ms` or more before
     the press, or from a tile on which it had stood for less than `press_settle_ms`, or
     by the `down` of the touch, the press selects the tile the line is round. With the
     pointer a click selects the tile under the cursor, however lately the cursor came
     onto it.
   - Sixty tiles are named one at a time on the sheet as built, at the middle of
     `read_px`, which is the smallest size at which a tile comes under the finger. A
     tile is named as hands-on test 6 named one, by a ring round it and by its word in
     the band beneath the stage. The ring is the one that 4.6 gives a tile on a route,
     with no number, since the tile is on no route. The owner finds each by a slide and
     selects it by a press. The choice of a tile is the first press that comes 300 ms or
     more after it is named, as that test counted it, since a press that comes sooner was
     not made for that tile. At least fifty-seven of the sixty choices select the named
     tile, and the median time from the naming of a tile to its choice, right or wrong,
     is under 3 s. The check is made by hand: it tries what hands-on test 6 left untried
     of a press (section 7).
   - A press by a touch that began on paper and has reached no tile leaves nothing
     selected. A press by a touch that went from a tile onto paper selects that tile,
     which the line is still round. A lift, a slide and a second finger let no selection
     go. With the pointer, a click on paper leaves nothing selected.
   - A touch at the middle of `read_px` or nearer finds a tile, by the block that holds
     the point. Further out it finds a region, whose mark is then ringed, and a press
     selects that region, whose mark then stands on a disc of Azurite.
   - On the sounds sheet a touch in a quarter puts the line round that quarter's cell, on
     the cell or on the paper beside it, and a press there selects the cell. A touch on a
     neutral tone's cell or on its rim finds that cell, and one that begins in a quarter
     with no built sound, off such a cell, finds nothing. In the furthest view as in the
     nearest, a touch finds a cell, a rest of `look_ms` plays its sound and a press
     selects it (4.5). A cell so selected is Azurite, with its pitch shape and its
     spelling in Blank, and "hear" plays its sound.
   - A second finger puts the line back where it was when the touch began, closes a card
     that the touch brought, and leaves a selection that a press made during the touch.
     Two fingers slide the sheet, and with nothing selected and the line on no tile a
     pinch changes the distance about the point between them.
   - A touch whose last point lies inside a tile leaves the line round that tile, though
     its `up` carries a position half a millimetre outside it, inside the next tile: the
     lift's own position is not read.
   - A second finger that begins as resting, and stops resting while the first is down,
     puts the line back as any second finger does.
   - With `map.pointer` on, `map_enter` does not call `pad_enter`, and the cursor shows.
     Turning it on changes nothing in a lesson.
   - A slide along a row of tiles, with the changes of tile 100 ms apart, asks for one
     knock at each change, on the meanings sheet and on the sounds sheet. With the
     changes 20 ms apart it asks for one at the first change and then one at each change
     that comes `knock_gap_ms` or more after the last that knocked, and none for the
     changes between, by the `at` of the points. A touch that begins on a tile other than
     the one the line is round asks for a knock, and one that begins on the tile the line
     is round asks for none, whether or not that tile is selected. A finger that slides
     across paper onto another tile asks for one, and one that comes back from paper onto
     the tile it left in the same touch asks for none. A finger that passes onto paper, a
     press, a slide or a pinch that brings the view to a stop, a second finger, an arrow
     key, search and the return from an attempt ask for none. With `map.knock` off, and
     with the pointer, nothing asks for a knock. No step of a lesson asks for one.
   - After a `released` event with the reason `focus`, the map works with the pointer,
     and the next key press takes the pad again. So does the next click on the sheet,
     which selects nothing.
   - On the meanings sheet, where the furthest view and the nearest leave room for it, a
     press of nearer multiplies `p` by `zoom_step` and a press of further divides it, and
     no press takes `p` past either. With nothing selected, a press of an arrow key slides
     the sheet, though a tile is under the finger. With nothing selected, or with the
     middle of the selected tile on the stage, the frame after any of these presses draws
     the sheet at its new distance or in its new place, no frame draws it between the
     two, and nothing fades (4.8).
   - With nothing selected and the line on no tile, a press of nearer or further keeps
     the centre of the stage in place. With nothing selected and the line on a tile whose
     middle is on the stage, a press of nearer or further keeps that middle in place,
     though the finger has lifted, and so does a pinch, which goes by the tile the line
     was round before its first finger came down. Where that tile's middle is off the
     stage, a press keeps the centre of the stage in place and a pinch the point between
     the fingers, and nothing glides. With a tile selected whose middle is on the stage,
     a press of nearer or further keeps that middle in place, whatever tile is under the
     finger, and so does a pinch, wherever the fingers are and though the tile's block
     comes to reach past the edge of the stage during it. A slide with two fingers
     changes no selection (4.7).
   - With a tile selected whose middle is off the stage, a press of nearer brings that
     middle to the centre of the stage and `p` to its new value together, over
     `glide_ms`, by the smooth step, with frames between. Three presses, each made during
     the glide of the one before, end at `p` times `zoom_step` three times over, with the
     tile's middle at the centre. A pinch moves the place to the centre over `glide_ms`
     from its first event, while `p` follows the fingers, and the place arrives though
     the fingers lift sooner. A touch during a glide stops the place where it stands. At
     the nearest view a press of nearer moves the place and leaves `p`. With reduced
     motion the view is there in the frame after the press. Search and a destination set
     from the detail view are cuts, and no glide follows them (4.12, 4.14).
   - On the sounds sheet a selected cell is kept in place, or brought to the centre, as a
     tile is, and with none selected the cell under the finger is kept in place where its
     middle is on the stage. On the meanings sheet, further out than a touch finds a
     tile, a region counts by the middle of its mark, selected or under the finger, and
     one whose mark has gone counts as none.
   - With nothing selected, "go on", "hear", "show more" and the destination key do
     nothing, though a tile is under the finger and its card is open.
   - Escape closes the topmost of the key card, the bar, the detail view and a card,
     one at a time, and closing a card leaves the selection as it was. With none of them
     open and a tile selected, Escape leaves nothing selected, the tile's families go
     out, and the map stays open. So it is with a region or a sound's cell selected, and
     with the pointer. With none open and nothing selected, Escape leaves the map. `M`
     leaves the map with a card open and a tile selected.
5. **The look.**
   - A rest of `look_ms` on an unmet word shows its card and appends one `looked` event
     at that moment, with a tile selected or with none. A second rest appends none.
   - A finger that takes longer than `look_ms` to cross the paper between two tiles
     brings no card, and one that goes from a tile onto the paper and stops there brings
     that tile's card `look_ms` after it last moved. A finger that lifts before `look_ms`
     brings none afterwards. A card that a rest brought stays through a press and through
     a lift, and closes when the line leaves its tile.
   - A press and "go on", made before the finger has rested for `look_ms`, appends none,
     and the attempt that follows is read as a cold check.
   - A rest on a met word appends none. A rest on a region, whose card shows its marks,
     appends none, and so does a family that lights.
   - After a look at a ladder word, a correct `free` answer on it does not move the edge
     (file 02).
6. **The detail view.**
   - It shows no Latin letter for an everyday word while the pinyin tool is off.
   - With the tool on, a word whose `spelled` is true shows its spelling, and one whose
     `spelled` is false shows none.
   - A pattern's statement is absent while one of its words is unmet.
   - The four marks follow `learner_confidence`: a skill with no step fills no segment,
     and a mark for two skills shows the lower. The hand mark of the tile 好 follows the
     skills of `char:好`.
   - "Show more" closes the view. A touch on the picture of a word with two meanings
     shows the second.
   - The view of 好 shows 女 and 子 beneath it, laid out as file 01's `slots` places them,
     each a square in its own colour. In the view of 你, once it is met, the square of 亻,
     which is never asked on its own, is hollow.
   - With 好 selected and its view open, a touch that lifts on 女 shows 女 in the view's
     place, with no press. "Go on" then calls `map_try` for 女, and not for 好. Where 女 is
     unmet, the destination key pressed in place of "go on" calls
     `learner_set_destination` for 女, and not for 好. Where the view is closed with
     neither key pressed, 好 is still the selected tile.
7. **Trying.**
   - In the writing view "go on" on 好 starts a `write` question on `char:好`. In
     `combined` it starts the skill of lowest confidence, and never `spell`. In the
     writing view on a pattern it chooses among the pattern's skills.
   - After the run the tile that was tried is selected, no card is open and its families
     are lit, and where no pointer is in use the line is round it. Its plate is not
     Azurite: its colour is the new value, and with motion on it is seen to move. With
     reduced motion it changes at once. At the next touch, at the first finger of a pinch
     or at the next key, the wait ends: the plate, where the tile is still selected, is
     Azurite with its characters in Blank, and not before, with motion on or reduced.
     Where that key is Escape with nothing open, or an arrow key that moves the
     selection, the tile is no longer selected and keeps its own colours. A run left with
     Escape comes back to the map in the same way.
   - On a node that is not ready the card shows the later mark, no run starts, and the
     map still holds the pad. Where the tile was selected by a press with no rest, a card
     comes with the mark alone, and no look is recorded. It stays as the line leaves the
     tile, and closes at Escape or when the selection changes (4.9).
8. **Destinations.** Setting one rings the tiles of its route and numbers them in the
   order `learner_set_destination` returned. Dropping it removes the rings. A tile's ring
   is 3 px wide, with its inner edge 0.11 units outside the plate, at the furthest view,
   at the middle of `read_px` and at the nearest. A tile of the route that is selected
   keeps its number and its ring, and one that is under the finger keeps its number and
   has the line and no ring. From `squares_px`, an unmet character of the route that has
   no tile of its own is ringed inside its word, in Blank where that word's tile is the
   blue plate. A region's key sets its concept. On a character that no ready word needs,
   or on a term that is held back, the key leaves no destination set and no event in the
   record, and the card shows the later mark. A sound on a route is ringed on the sounds
   sheet.
9. **Starting over.** A hold shorter than `restart_hold_ms` records nothing. A full hold
   in the writing view on 好 records one `restart` naming `char:好` and its writing
   skills. The tile then has the lowest colour of the scale in the writing view, which
   its plate shows once the tile is no longer selected, and keeps its others. The same
   key then records a `restart_cancelled`. After a written answer on 好, the key starts
   over again and cannot take the first back. In the reading view, where that restart
   names no skill, the key starts over and takes nothing back.
10. **Search.** With the tool off, the first press shows the card once and never again,
    and not at all where `pinyin.mentioned` is already set. With the tool on, typing `nih`
    offers 你好 once its spelling has been shown, and Space puts its tile at the centre,
    selected. With motion on, the sheet is shown there by a cut with a fade over `fade_ms`
    (4.14). A word that only a field brings is not offered, though its spelling has been
    shown. While the bar is open, `D` types a letter and sets no destination.
11. **Size.** What hands-on test 6 showed of its made-up sheets holds of the sheet as
    built, on 60,000 made-up tiles and, as that test was sat, on mains power with Low
    Power Mode off (section 7): the frame times while it is slid and pinched, and that
    nothing blinks, comes late, or goes while the sheet only slides.

## 9. Carried forward

What this file asked of files 00 to 07 is stated in those files. What it handed to file 09
is settled there.
