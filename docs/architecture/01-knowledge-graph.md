# 01 Knowledge graph and content pipeline

Shared names (node kinds, IDs, edges, skills, storage) come from
[00-contracts.md](00-contracts.md). This file defines what is built from which dataset, how it
is stored, and how the rest of the program reads it.

Decisions taken for this module:

| Topic | Decision |
|---|---|
| Intended use | Personal, with options kept open: every picture and every data row records its source and licence so a source can be removed later. |
| First slice | The current HSK syllabus levels 1 and 2 (500 rows of the word list, which make 498 words, since two pairs of rows share a written form and a reading; 372 characters once the word list and the character list are combined) plus the parts that at least two of those characters share. Called tier 1. |
| Picture gaps | Emoji-style drawings, photos and locally generated images may all fill gaps. Every picture is reviewed before use. |
| Writing as evidence | Stroke and writing analysis feeds confidence, so reference strokes carry what part-level and stroke-level analysis needs. |
| Who curates | The curator is also the learner. They judge what needs no Mandarin: whether a picture clearly shows its concept, with the concept named in English, and whether a clip is clean. Meanings, formations, hints and phrases come from authoritative sources with automatic cross-checks, or wait for a Mandarin speaker. English appears in review only, never in a lesson. |
| Sounds | Each spoken syllable with its tone is a node, linked from the words said with it. |
| Patterns and phrases | Grammar patterns are nodes. Phrases are practice material taken first from the syllabus's own examples. |

## 1. Purpose and boundaries

**Owns**

- Downloading the source datasets once and archiving them with checksums.
- The Python pipeline that turns sources and hand decisions into one content build.
- The schema of `content.db` and the layout of `content/media/`.
- The registries that hold stable IDs, and the curation files that hold hand decisions.
- Sound nodes, grammar pattern nodes, and the phrases that exercise them.
- How each word and phrase is actually said once tone changes are applied.
- The automatic resolvers for meanings, formations and phrases, and the review tools.
- The Rust `graph` crate: the only code in the app that reads `content.db`.

**Leaves to others**

- Which voices and clips exist (file 05). This module provides the asset table they go into.
- Map positions (file 08). This module provides the table and the build hook.
- Technical vocabulary sources (file 09). They add nodes through the same schema.
- Teaching order, scheduling, confidence, and how strictly a building block must be known
  before the character that contains it (files 02 and 07). This module states structure; it
  does not set a curriculum.
- Scoring of handwriting (file 03). This module supplies the reference strokes it scores
  against.
- How patterns, phrases and contrasts are presented (file 07). This module builds them.

## 2. Data it owns

### 2.1 Sources

| ID | Source | Contributes | Licence of the data |
|---|---|---|---|
| `mmah-dict` | Make Me a Hanzi `dictionary.txt` | Structure descriptions, stroke-to-part mapping, first guess at formation | LGPL v3 or later |
| `mmah-graphics` | Make Me a Hanzi `graphics.txt` | Stroke outlines and centre lines | Arphic Public License |
| `animcjk` | animCJK `graphicsZhHans.txt` | Check of stroke order and centre lines; replacement strokes where the first source is wrong | Arphic Public License for the graphics; LGPL for the rest |
| `unihan` | Unihan 18.0 | Character readings, radicals, stroke-count check, traditional forms | Unicode License V3 |
| `ucd` | Unicode Character Database | Its table of equivalents for radical-block codepoints, taken only where the shapes agree (section 4.3) | Unicode License V3 |
| `cedict` | CC-CEDICT | Words, word readings, internal English gloss | CC BY-SA 4.0 |
| `hsk` | 2025 syllabus lists, read from the `ofou/hsk` mirror | Tier membership, syllabus levels, grammar points and their example phrases | None stated for the official lists. The mirror's MIT line covers its packaging only. |
| `tatoeba` | Tatoeba Mandarin sentences | Further phrases, after the first build | CC BY 2.0 FR |
| `wordfreq` | `wordfreq` 3.1.1 data | Word frequency | CC BY-SA 4.0 |
| `subtlex` | SUBTLEX-CH | Character frequency rank | No formal licence; free for research |
| `cow` | Chinese Open Wordnet 1.1 | Concepts and the kind-of hierarchy | WordNet-style permissive |
| `cili` | CILI mapping files | Bridge between WordNet 3.0 and 3.1 identifiers | To confirm at fetch |
| `fasttext` | fastText `cc.zh.300.vec` | Closeness of meaning | CC BY-SA 3.0 |
| `arasaac` | ARASAAC pictograms | Pictures, first choice | CC BY-NC-SA 4.0 |
| `openmoji`, `noto-emoji` | OpenMoji 17, Noto Emoji | Pictures, emoji-style | CC BY-SA 4.0; Apache 2.0 |
| `cldr` | Unicode CLDR Chinese annotations | Finding emoji by Chinese keyword (no rows of its own) | Unicode License V3 |
| `wikidata`, `commons` | Wikidata, Wikimedia Commons | Identifiers and photo links; photos | CC0; per file |
| `commons-acc` | Wikimedia Commons, its collection of ancient Chinese characters | Drawings of the earlier forms of picture characters: oracle-bone, bronze and seal (section 4.6) | Declared public domain by the collection's own template. The site the drawings were made from reserves its rights, so this is confirmed at fetch. |
| `generated` | Local image model | Pictures made on this machine | Own work; model, prompt and seed recorded |
| `audio-cmn` | The `audio-cmn` collection of recorded syllables | Clips of single sounds (file 05) | CC BY-SA |
| `shtooka` | Shtooka Mandarin word collections | Clips of words in further voices (file 05) | CC BY-SA 3.0 US; CC BY 2.0 FR |
| `voice-models` | Weights of the speech models chosen in file 05 | Generated clips | Each model's own; recorded per voice |
| `curated` | Hand decisions in this repo | Corrections and choices | See 2.3 |

Used only to cross-check, contributing no rows: CHISE IDS (structure, GPL v2 or later), and
the cnchar stroke-order dictionary (stroke count, basic stroke type and number of turns;
MIT, but its provenance is undocumented, which is why it only checks). The speech
recognisers and the aligner that check clips (file 05), and the models the speech service
loads to judge clips and the learner's voice (file 06), are of this kind too: their models
are pinned in the lock file, with licences confirmed at fetch, and nothing of theirs is
built into content.

Not used: Make Me a Hanzi's own readings (some are toneless), Wikidata's Chinese labels as
vocabulary, Jun Da's character list, cjk-decomp, ConceptNet, OpenHowNet.

`pipeline/sources.lock.toml`, kept in git, pins each source: address, version or date,
checksum, licence, and date retrieved. Downloads land in `data/sources/{id}/{version}/` and
are never fetched again unless the lock changes. Several sources degraded or went offline
during research, so the archive is the working copy.

### 2.2 Licence handling

The sources carry terms that cannot be merged under one licence. The build is for use on this
machine. It records enough to cut a different build later, and it never claims more than a
person has checked.

- Every table row that comes from a source carries its `source_id`.
- Every picture carries source, source reference, licence and attribution text.
- `meta.licences` lists every source that contributed rows, with its licence and row count.
- `meta.redistributable` is 1 only when `pipeline/licences.toml` records a person's review
  approving exactly the set of sources in the build. That file starts empty, so the flag
  starts at 0 and stays there until a review is done. Nothing in the app offers to export
  `content.db`.
- `build --exclude-source ID` (repeatable) builds without a source and reports what loses
  readiness. Excluding a source that others depend on, such as the stroke data, stops the
  build with an explanation.

### 2.3 Registries and curation files (kept in git)

Tab-separated text, one decision per line, so changes read clearly in a diff. The pipeline
reads these files and `build` never writes them: where it needs a code that no registry
holds, it stops and names what lacks one. The table says who adds a row to each registry.

| File | Columns | Holds |
|---|---|---|
| `registry/concepts.tsv` | `code`, `anchor`, `label_en`, `status`, `replaced_by` | Concept codes. Rows are never deleted or renumbered. A mistaken code is set to `retired`, optionally naming its replacement. A retired code has no node in any later build. A replacement that is named goes into the build's `replaced` table (2.4), which is the only trace of a retired code that reaches the app. Rows are added as section 4.5 says. |
| `registry/components.tsv` | `code`, `description`, `status` | Codes for parts Unicode does not encode. Same rules. A row is added by hand, together with the line of `curation/components.tsv` that forces the part in and names it by this code. |
| `registry/patterns.tsv` | `code`, `syllabus_number`, `status` | Codes for grammar patterns. Same rules. `registry sync` adds a row for each grammar point of the syllabus that has none, matched by `syllabus_number`. |
| `registry/phrases.tsv` | `code`, `source`, `text`, `status` | Codes for phrases. Same rules. `resolve phrases` adds a row for each phrase it accepts, matched by `source` and `text`. |
| `curation/words.tsv` | `written`, `reading`, `gloss_en`, `bound`, `origin`, `basis` | Words the dictionary lacks, and building-block words deliberately added. |
| `curation/readings.tsv` | `written`, `reading`, `basis` | Which dictionary reading a syllabus word uses when matching fails. |
| `curation/tone_changes.tsv` | `item`, `spoken_reading`, `basis`, `verified_by` | Words and phrases whose spoken tones the rules of section 4.8 get wrong. A Mandarin speaker's corrections. |
| `curation/components.tsv` | `piece`, `action`, `split`, `form_of`, `writable`, `basis` | Parts forced in or out, characters forced whole or split (a forced split names its parts and the strokes of each), the character a part is a reduced form of, or both characters where one shape is the reduced form of two, as 阝 is. |
| `curation/part_ids.tsv` | `codepoint`, `decision`, `same_as`, `basis`, `verified_by` | What a radical-block codepoint in the stroke source's descriptions is: `same`, naming the ordinary codepoint that has the same shape and so gives the node its ID, or `own`, for a shape no ordinary codepoint has (section 4.3). |
| `curation/hints.tsv` | `piece`, `host`, `path`, `concept`, `basis`, `verified_by` | The concept a character or part hints at inside other characters (section 4.5). With `host` and `path` empty, the piece's own hint. With them filled, the hint it carries in that one character at that position, where that differs (section 4.3); `concept` may then be `none`. |
| `curation/strokes.tsv` | `char`, `decision`, `order`, `basis`, `verified_by` | Which source's strokes a character uses (`mmah`, `animcjk`) or a corrected order given by hand (section 4.3). |
| `curation/formation.tsv` | `char`, `formation`, `roles`, `basis`, `verified_by` | Verified formation type and the role of each part. |
| `curation/senses.tsv` | `word`, `concept`, `rank`, `basis`, `verified_by` | Which concepts each word means, in order. |
| `curation/phrases.tsv` | `phrase`, `decision`, `picks`, `basis`, `verified_by` | Phrases accepted or rejected, and why. `picks` is empty unless the phrase holds a written form that two built words share: then it gives, for each such place, the word that stands there (section 4.9). |
| `curation/pictures.tsv` | `concept`, `decision`, `source`, `source_ref`, `rank` | `approve`; `reject`; `unpicturable`, allowed only for a concept every one of whose words a pattern uses (section 4.6); or `refer` for a concept English cannot name well enough to judge. Source columns are empty for the last two. |
| `curation/origins.tsv` | `char`, `script`, `decision`, `source_ref` | Which earlier forms of a picture character are used: `approve` or `reject` for each drawing, by the learner (section 4.6). |
| `curation/flags.tsv` | `event_id`, `kind` (`picture`, `clip`, `origin_form` or `strokes`), `node`, `asset`, `source`, `source_ref`, `flagged_at`, `state` (`open` or `resolved`) | Pictures, clips, earlier forms and stroke data a learner marked in a lesson as seeming wrong. Written by `flags`: one line for each mark, under the mark's own `event_id` (file 02), with what the mark says it was made on. The open lines are the queue of things to be looked at again. A line is never removed: when a decision on its item is saved after it, its state becomes `resolved`. A mark whose `event_id` is already in the file is never added again, so a flag that was dealt with does not come back when the same marks are read in a second time (section 4.6). A flag changes nothing by itself: the item stays approved and in use. |
| `curation/clips.tsv` | `clip_id`, `decision`, `basis`, `verified_by` | The learner's verdict on whether a clip is clean, and a Mandarin speaker's on whether it is right. Defined in file 05. |
| `voices.toml` | | The voices, human and generated, with their sources and licences. Defined in file 05. |
| `curation/hierarchy_stop.tsv` | `anchor` | Over-general ancestors to leave out of the hierarchy. |
| `curation/generated/` | image files plus `index.tsv` (`file`, `model`, `model_version`, `prompt`, `seed`, `settings`) | Generated images, kept because they cannot be fetched again. |
| `config.toml` | | Named parameters, such as `near_k`, `near_floor`, `lookalike_max` and `sound_hint_min`, and the two launch minimums of section 4.1. |
| `phonology.toml` | | How a syllable is split, and which opening consonants and endings are easily confused (section 4.8). |

All paths are under `pipeline/`. Rows transcribed from a share-alike source go in
`curation/sharealike/` with its own licence note, so the MIT-licensed part of the repo stays
clean.

**Who decides what.** The person curating is the person learning. They cannot yet judge
Mandarin. English is their own language, so review may use it: seeing the English name of a
concept while approving its picture is review work, not learning. The picture page shows no
Mandarin, so it never pairs a Mandarin word with an English one. English still never appears
in a lesson.

| Decision | Made by | `verified_by` |
|---|---|---|
| Does this picture clearly show this concept, named in English? Is this clip clean? Does this earlier form look like a drawing of the thing in the picture? | The learner | Not recorded; the decision is the row |
| The same, for a concept English cannot name well enough to judge by | A Mandarin speaker, after the learner marks it `refer` | Their name |
| What does this word mean? What formed this character? What does this part hint at? Is this phrase sound? | A resolver, accepting only where independent sources agree (sections 4.3, 4.5, 4.9) | `auto` |
| The same, where sources do not agree | A Mandarin speaker, on a separate review page | Their name |
| Which of two stroke orders is right? | A resolver where the sources agree. Otherwise anyone, by comparing the two with the official stroke-order table: it is a matter of matching pictures, not of knowing Mandarin. | `auto`, or their name |
| Is this radical-block symbol the same shape as that ordinary character? (section 4.3) | Nobody, where the stroke data gives both the same strokes. Otherwise anyone, by comparing the two drawings: that too is a matter of matching pictures. | Their name |
| Anything unresolved | Nobody. The item has a gap and is not taught. | |

A local language model may flag an automatically accepted row as suspect, which sends it
back to unresolved. It never accepts a row and never writes content.

### 2.4 `content.db` schema

Schema version 1. Types are SQLite types. Tables marked † also have a `source_id` column.

**`meta`**: `key`, `value`. Keys: `content_version`, `schema_version`, `pipeline_version`,
`licences`, `redistributable`, `clips_hash` (section 4.1). No timestamps: the time of a build goes in
`data/build/build.json`, beside the database, so the database depends only on its inputs.

**`source`**: `source_id`, `name`, `version`, `licence`, `url`, `retrieved_on`, `sha256`.
All copied from the lock file.

**`node`**: one row for every node of every kind.

| Column | Type | Meaning |
|---|---|---|
| `node_id` | text, key | ID as defined in file 00. |
| `kind` | text | `char`, `comp`, `word`, `sound`, `concept`, `pattern`, `domain`. |
| `tier` | integer | 1 for the first slice. |
| `origin` | text | Why the node is in the build (below). |
| `ready` | integer or null | 1 when the node can be taught (section 4.7). Null where readiness does not apply. |

| `origin` | Applies to | Meaning |
|---|---|---|
| `syllabus` | word, char, pattern, sound | On the syllabus lists for this tier, or a sound of a word that is. |
| `block` | char, comp, word | A building block: present because at least two syllabus characters are built from it, or added on purpose through `components.tsv` or `words.tsv`. |
| `meaning` | concept | A built word means it. |
| `hint` | concept | Only a part hints at it. |
| `hierarchy` | concept | An ancestor kept to give the concepts structure. Never taught, no picture. |

Where a node qualifies in two ways, the earlier row in this table wins.

**`char`** †

| Column | Type | Source and rule |
|---|---|---|
| `node_id` | text, key | |
| `strokes` | integer | Number of strokes in the stroke source, because that is what handwriting is scored against. A different Unihan count is reported, not treated as an error. |
| `radical` | text | Unihan `kRSUnicode`, first value. |
| `ids` | text or null | Structure description from the stroke source, such as `⿰女子`. |
| `layout` | text or null | Outermost arrangement of `ids`. Null when the character is not split. |
| `slots` | text or null | The arrangement with a slot for each tracked part or one-off piece, paths in place of pieces (section 4.3). Null when the character is not split. |
| `formation` | text | `picture`, `combined_meaning`, `meaning_sound`, `other`, `unknown`. First guess from the stroke source; final value from `formation.tsv`. |
| `formation_checked` | integer | 1 when `formation.tsv` has a row for it. |
| `fully_parted` | integer | 1 when every stroke belongs to a part (section 4.3). |
| `buildable` | integer | 1 when the character can be built from its pieces, by the one rule of file 04 section 4.1: every stroke belongs to a piece, there are at least two pieces, none is a single stroke, and none cross. A forced split in `components.tsv` can make a character fully parted and still leave it not buildable. Files 00, 02, 04 and 07 read this flag and apply no test of their own. |
| `reading` | text | Unihan `kMandarin`, first value, in the notation of file 00. Data only; sound skills live on words. |
| `readings` | JSON | `kMandarin` values, then any further `kHanyuPinyin` values in the order given. |
| `traditional` | JSON | Unihan traditional forms. Data only (section 4.3). |
| `hsk_read`, `hsk_write` | integer or null | Syllabus level at which recognition and handwriting are required. |
| `freq_rank` | integer or null | Rank in SUBTLEX-CH's character list. |

**`comp`** †: `node_id`, `strokes`, `exemplar` (the character its strokes were cut from),
`writable` (1 when its strokes stand cleanly on their own), `full_form` (JSON: the
character it is a squeezed form of, as data, when no `form_of` edge exists. That is so when
the character is not in the tier, and when the shape stands for two characters, as 阝 does:
then both are listed, and neither gets an edge, section 4.3).

**`piece`** †: one-off pieces. `char_id`, `path`, `glyph` (the symbol the stroke source
names, after the part-ID rule of section 4.3 has been applied to it, so that one shape
has one glyph and it can be compared with a tracked part's as it stands), `strokes` (how
many). A one-off piece is not a node. Its ID, where one is needed, is
`piece:` followed by its character and its path, as in `piece:你:1`. Its strokes are the
rows of `stroke` under its character with that `part_path`.

**`stroke`** †: reference strokes for characters and parts. This is the reference for all
handwriting analysis.

| Column | Type | Meaning |
|---|---|---|
| `node_id`, `idx` | text, integer; key | Owner and position in stroke order, from 0. |
| `outline` | text | SVG path of the stroke's shape, in 0 to 1 coordinates. |
| `median` | JSON | Centre line as `[[x, y], …]`, listed in the direction the stroke is written. |
| `length` | real | Length of the centre line, in box widths. |
| `kind` | text | Basic stroke type: horizontal, vertical, left-falling, right-falling, dot, rising, or a named turning stroke. Computed from the centre line (section 4.3). |
| `turns` | integer | Number of turns in the stroke. Lets the handwriting scorer tell a hooked stroke from a plain one. |
| `part_path` | text or null | The piece the stroke belongs to: the path of one of the owner's tracked parts or one-off pieces. Null for a loose stroke. |

**`word`** †

| Column | Type | Meaning |
|---|---|---|
| `node_id` | text, key | |
| `written` | text | Simplified form. |
| `reading` | text | Dictionary reading with spaces: `ni3 hao3`. For a word with the `r` ending the dictionary lists the `r` apart, `na3 r5`, and this field keeps it so (section 4.8). |
| `spoken_reading` | text | Reading as actually said, after tone changes and with any `r` ending joined to its syllable (section 4.8). Equal to `reading` when neither applies. |
| `spoken_alt` | JSON | Other correct sayings, where a run of third tones can be grouped more than one way. Usually empty. |
| `bound` | integer | 1 if not normally said on its own. 0 for every syllabus word, since the syllabus lists it as a word; for a word added through `words.tsv`, that line's `bound` value. |
| `hsk_level` | integer or null | |
| `zipf` | real or null | Frequency on the Zipf scale, from `wordfreq`. |
| `gloss_en` | text | Internal English gloss. |
| `technical` | integer | 1 for technical terms, the only words whose English may be shown. |

**`concept`** †: `node_id`, `ili` (interlingual index ID, or null for a local concept),
`wn30`, `wn31` (WordNet identifiers; the second matches pictures), `wikidata`, `pos`,
`label_en` (internal), `picturable` (`yes`, `no`, `unset`).

**`domain`**: `node_id`, `name` (interface text, shown to the user). Extended by file 09.

**`sound`**: `node_id`, `initial`, `final`, `tone`. The opening consonant (or none), the
rest of the syllable, and the tone from 1 to 5.

**`pattern`** †: `node_id`, `syllabus_number`, `hsk_level`, `category`, `title`, `form`. The
last three are the syllabus's own Mandarin headings and statement of the pattern.

**`phrase`** †: practice material, not nodes.

| Column | Type | Meaning |
|---|---|---|
| `phrase_id` | text, key | `phrase:` plus a registry code. |
| `text` | text | The phrase, simplified, with the closing punctuation its source prints. File 07 shows it. `phrase_item` lists the words only. |
| `reading`, `spoken_reading`, `spoken_alt` | text, text, JSON | As for words. |
| `pattern_id` | text or null | The pattern it was written to show. Null for a phrase written to show none: a contrast partner made by leaving a word out (section 4.9), or a later top-up sentence. |
| `hsk_level` | integer or null | |
| `source_ref` | text | The source's own identifier for it. |
| `licence`, `attribution` | text | |
| `ready` | integer | 1 exactly when the phrase has no row in `gap` (section 4.7). |

**`phrase_item`**: `phrase_id`, `ord`, `node_id`, `is_pattern_word`. The ordered
word occurrences, with the pattern's words marked.

- `ord` counts from 0. A word that stands twice in a phrase is two items, and an
  occurrence is named by its `ord`.
- `node_id` is the word as built, reading included. Where two built words share a written
  form, the item says which of them stands there (section 4.9).
- `is_pattern_word` marks every item whose word the phrase's pattern uses. To ask
  about a specified word, select by that word ID first. If it occurs several times,
  choose its lowest `ord`, including in a review phrase of a different pattern. Where
  the phrase lacks the word there is no target for it in that phrase (file 07).

**`contrast`**: `phrase_a`, `phrase_b`, `node_id`, `ord`. Two phrases that differ only by the
named word, for teaching a grammar word by contrast. `phrase_a` has the word, as its item
`ord`, and `phrase_b` is the same phrase without it.

**`lookalike`**: `a`, `b`, `basis` (`parts` or `strokes`), `score`. Pairs of characters or
parts easily taken for one another (section 4.3). Computed, never curated. A pair is stored
once, with the smaller ID in `a`.

**`edge`** †

| Column | Type | Meaning |
|---|---|---|
| `kind` | text | Edge name from file 00. |
| `from_id`, `to_id` | text | Node IDs. Both must exist in `node`. |
| `ord` | integer or null | Part order for `built_from`, position for `spelled_with` and for `said_with`, sense rank for `means`. All count from 0, so a word's first meaning is its `means` link with the role `sense` and `ord` 0. |
| `path` | text or null | `built_from` only. Position in the structure tree: `0`, `1`, `1.0`. |
| `role` | text or null | `built_from`: `meaning`, `sound`, `picture`, `shape`, `unknown`. `means`: `sense` or `hint`. |
| `hint` | text or null | `built_from` only. Null in the usual case: the piece's general hint applies, the one `hint` returns. A concept ID where the piece hints at something else in this character (月 as flesh in 脑). `none` where it hints at nothing here (section 4.3). |
| `sound_match` | text or null | For a `sound` part: `exact`, `syllable`, `rhyme`, `initial`, `none` (section 4.3). |
| `cited_as` | text or null | `said_with` only. The dictionary syllable, where a tone change makes the sound actually said differ from it. |
| `weight` | real or null | `near` only: closeness from 0 to 1. |
| `checked` | integer | 1 when verified by a person. |

Indexed on (`from_id`, `kind`) and (`to_id`, `kind`). A `near` pair is stored once, with the
smaller ID in `from_id`.

**`asset`** †: approved media only.

| Column | Type | Meaning |
|---|---|---|
| `asset_id` | text, key | The first 16 hex digits of the SHA-256 of: the owner's ID in UTF-8, one zero byte, the role in UTF-8, one zero byte, and then the bytes of the stored file. So an ID names a file as one owner's. The same bytes for two owners are two rows with two IDs, and neither row has to give way to the other. File 05 makes a clip's ID in its store by the same rule, so the two are equal. The build stops if two rows come out with one ID. |
| `sha256` | text | Full hash of the stored file alone. Two rows may share it. |
| `owner_id` | text | The node or phrase it illustrates or voices. |
| `role` | text | `picture` (on a concept), `clip` (on a word, sound or phrase, file 05), `origin_form` (on a character: a drawing of one of its earlier forms, section 4.6). |
| `path` | text | Relative to `content/media/`, under the asset's own ID: `ab/abcdef0123456789.webp`. |
| `media_type` | text | |
| `width`, `height`, `duration_ms` | integer or null | |
| `voice` | text or null | For clips (file 05). |
| `rank` | integer | 0 is the first choice. For earlier forms, the order in which they are shown: the oldest first. |
| `source_ref` | text | The source's own identifier for the item. |
| `licence`, `attribution` | text | Shown on a credits screen. |
| `detail` | JSON or null | For a generated image: model, model version, prompt, seed, settings. For a photo: author and source page. For a clip: its pace, its frame if it is one, the syllables it says, where each falls, its pitch curve, and who approved it (file 05). For an earlier form: its script, `oracle`, `bronze` or `seal`. |

**`voice`**: one row for each voice that has clips in the build. Its columns are defined in
file 05, whose `clips` hook writes it.

**`layout`**: `node_id`, `x`, `y`. Reserved for file 08.

**`gap`**: why a node or phrase is not ready.

| Column | Type | Meaning |
|---|---|---|
| `owner_id` | text | The node or phrase that is not ready. |
| `need` | text | `strokes`, `parts`, `host`, `concept`, `picture`, `pattern`, `phrases`, `clip`, `tones`, or `blocked`. |
| `via` | text or null | For `blocked`: the node it is waiting on. |

**`replaced`**: `old_id`, `new_id`. One row for each retired concept code whose registry
row names a replacement (2.3), followed through to a code that is still active. A code
retired with no replacement has no row. This is all the app can know of a retired ID. A
profile made on an earlier build may still hold one, and file 02 says what it then carries
over to the concept that replaced it.

## 3. Interfaces

### 3.1 Pipeline commands (developer-facing)

Run with `uv run pipeline <command>` from `pipeline/`.

| Command | Does |
|---|---|
| `fetch` | Downloads anything in the lock file not yet archived; verifies checksums. |
| `resolve strokes` / `resolve senses` / `resolve formation` / `resolve hints` / `resolve phrases` | Automatic. Accepts what independent sources agree on, writes those rows to the curation files with `verified_by = auto`, and adds any registry codes they need. |
| `review strokes` | Shows the two candidate stroke orders for a character side by side, animated, for comparison with the official table. Saves which is right. |
| `review pictures` | The learner's page. Shows the candidate pictures for one concept under its English name, with no Mandarin. Saves which are approved, rejected or referred. Refuses to approve a drawing that another concept already holds, and names that concept (section 4.6). Offers "no picture will do" only for a concept every one of whose words a pattern uses. |
| `review origins` | The learner's page. Shows, in a row, the approved picture of what a picture character means and the drawings of its earlier forms. The modern character is not shown, so the page teaches no character ahead of its lesson. Saves which drawings are approved (section 4.6). |
| `review senses` / `review formation` / `review hints` / `review phrases` | For a Mandarin speaker only. Shows what the resolvers could not settle. |
| `flags FILE` | Reads the marks a learner made in lessons on pictures, clips, earlier forms or stroke data that seemed wrong (exported by file 02's `learner flags`), and adds a line to `curation/flags.tsv` for each mark it has not read before, by the mark's `event_id`. The review pages show the items of the open lines again first: `review pictures`, `review clips`, `review origins` and `review strokes` (section 4.6). |
| `registry sync` | Adds the codes that the inputs need, that the registries lack and that no saved decision issues: a concept code for each hierarchy ancestor (4.5), and a pattern code for each grammar point of the syllabus (4.9). Ancestors are taken in the order of their `anchor` and grammar points in the order of their syllabus number, and each gets the next unused number, so the same inputs always give the same codes. Run a second time, it adds nothing. |
| `build` | Runs every stage and writes `data/build/content.db`, `media/` and `build.json`. Reads the registry and curation files; never writes them. |
| `report` | Prints counts, gaps, licences and disagreements between sources for the last build, and whether it reaches the launch minimums (section 4.1). |
| `install` | Puts a build into the app's data folder so that the app never finds it half-replaced. It writes the build into `content.new/` beside `content/` and checks that copy: the database opens, its `content_version` is the one in `build.json`, and every file named in `asset` is there with the hash its row gives. Then it renames `content/` to `content.old/` and `content.new/` to `content/`, and deletes `content.old/`. A first install finds no `content/` and makes the second rename alone. It takes the lock `run.lock`, in the app's data folder, before it touches anything, and holds it until it has finished. The app takes the same lock when it starts and holds it for as long as it runs (file 00 section 8). So `install` refuses while the app is running, and the app does not open anything while an install is at work: it waits, and says so. The holder writes what it is into the file, so that an app which finds the lock taken can tell an install, which it waits for, from another copy of itself, to which it hands over and then leaves. The lock is of the kind the system drops when its holder ends, so a crash or a kill leaves none behind. It refuses a build whose checks failed, and one below a launch minimum unless it is given `--partial` (section 4.1). Before it begins, it clears up after a run of itself that was cut short (section 6). |

Other modules add stages through named hooks: `clips` (file 05), `layout` (file 08),
`domains` (file 09). A hook reads the staging data and writes rows to tables this file
defines or lists. File 05 also adds commands of its own under `clips`, and a `review
clips` page. Its hook only copies in clips that were made, checked and approved
beforehand, so a build never runs a speech model.

### 3.2 Rust `graph` crate (used by the other crates)

| Call | Returns |
|---|---|
| `open(path)` | A graph, or an error if the file is missing or its schema version is not understood. |
| `content_version()` | The build identifier. |
| `clips_hash()` | The hash over the clips this build contains. It changes only when they do (file 06 ties the proof of its scorers to it). |
| `node(id)` | Kind, tier, origin, ready flag and the kind's own fields. |
| `parts(id)` | A character's tracked parts in order, each with path, role, sound match, and the hint it carries in this character: the link's own where it has one, otherwise the part's `hint`, or nothing where the link says `none`. A hint whose concept has no approved picture is held back, like every hint (below). |
| `pieces(id)` | A character's one-off pieces, each with path, glyph and strokes. |
| `slots(id)` | A character's arrangement with its slots, and for each slot the tracked part or one-off piece that fills it and where it sits in the box. |
| `wholes(id)` | Characters that contain this character or part. |
| `hint(id)` | The concept a character or part suggests in general: the first meaning of its one-character word where one is built; otherwise its own hint; for a reduced part, the hint of the character it is a form of. Nothing, for a shape-only piece. Nothing, either, while the concept has no approved picture: a meaning is only ever shown as a picture, so a hint with none cannot be shown, taught or charged for. A piece with no one-character word is then treated as shape only until its hint has a picture. A character that has a one-character word is never shape only: it is taught and asked through that word, whose own readiness covers its meaning. All this holds for a run in which the picture's file is missing, too. What a part hints at inside one particular character comes from `parts`. |
| `spelling(word)` / `words_using(char)` | Characters of a word; words written with a character. |
| `meanings(word)` / `words_for(concept)` | Concepts in sense order, the first meaning first; words that express a concept, each with the rank the concept has among its meanings. |
| `hinted_by(concept)` | The characters and parts whose `hint` is this concept, as `hint` returns it: those that carry it as a hint of their own, and those whose one-character word has it as its first meaning. A character of the second kind is shown and asked by that picture when its word could not come with it (file 07). A reduced part that has only its full character's hint is left out: it is never asked on its own, so no picture can be asking for it. With the words whose first meaning the concept is, from `words_for`, these are all the answers that its picture, shown alone, could be asking for. File 07 uses the two to keep such a question to one answer. |
| `near(concept, k)` / `kinds(concept)` / `narrower(concept)` | The `k` closest of the concepts it is linked to, closest first, with weights; broader concepts; narrower concepts, all the way down. |
| `domains_of(concept)` / `concepts_in(domain)` | The domains a concept belongs to; the concepts of a domain, its sub-domains included. |
| `full_form(part)` / `squeezed_forms(char)` | The character a squeezed form stands for, whether or not that character is in the tier, or both characters where one shape stands for two; the squeezed forms of a character. |
| `prerequisites(id)` | Every node this one needs (file 00 section 3), directly or through other nodes, ordered as below. |
| `dependents(id)` | Every node that needs this one, directly or through other nodes. |
| `strokes(id)` | Reference strokes in order. |
| `assets(id, role)` | Approved media in rank order. For clips, each with its voice and the fields of its `detail`. |
| `asset(asset_id)` | One asset by its ID: its owner, role, source, the source's own reference, licence and attribution. Nothing, where the build has no such asset. File 02 reads it when a learner marks something as seeming wrong, to record what the mark was made on (section 4.6). |
| `voices()` | The voices in the build, with what each supplies and covers (file 05). |
| `credits()` | What a credits page shows, since the UI may not open `content.db`. Two lists. `sources`: every source that contributed rows or media, each with its ID, name, version, licence, address and number of rows, from `source` and `meta.licences`. `media`: for each source of pictures or of earlier forms, and for each of those two roles, its licence and the attribution lines of its approved assets, each line given once, in a fixed order. Voices are credited through `voices` (file 05). |
| `frames(sound)` | For a neutral-tone sound: its frames in the order of their carriers' tones, each with its carrier's sound ID and its clips (file 05). Empty for any other sound. |
| `gaps(id)` | Why a node or phrase is not ready. |
| `sounds(word)` / `words_said_with(sound)` | Sounds of a word in order, as actually said, each with its dictionary syllable where a tone change applies; words said with a sound. |
| `close_sounds(sound)` | Sounds one step away: the same syllable with another tone; the same rest of syllable and tone with an easily confused opening consonant; the same opening consonant and tone with an easily confused ending; or, for the three pairs of consonants made in different places of the mouth, the syllable with the other consonant and the matching rest (section 4.8). Computed, not stored. |
| `lookalikes(id)` | Characters or parts easily taken for this one, closest first (section 4.3). |
| `pinyin(word)` | The word's written pinyin with tone marks, syllable by syllable: the dictionary tones, not the tones as said. A syllable with the `r` ending is written as one, `nǎr`, as pinyin writes it. |
| `phrases_for(node)` | Ready phrases that contain a word or show a pattern. |
| `phrase(id)` | A phrase with its text; its items in order, each with its place, its word, whether it is the pattern's word, and the place of its first syllable among the phrase's syllables as said; the pattern it shows, if it shows one; and how it is said: `reading`, `spoken_reading` and `spoken_alt`. |
| `contrasts(word)` | Phrase pairs that differ only by that word, both ready: the phrase that has the word, the place the word has in it, and the same phrase without it. |
| `tiers()` / `tier_nodes(n)` | The tiers present in the build; all nodes in a tier. |
| `replaced_by(id)` | The ID that stands in place of a retired one, from `replaced`. Nothing for any other ID. |

**One relation for what a node needs.** `prerequisites` and `dependents` follow exactly the
five edges that file 00 section 3 names as what a node needs: `built_from`,
`spelled_with`, `said_with`, `uses` and `form_of`. No module asks what a node needs in any
other way, so a route, a count of what something unlocks and a list of prerequisites
always agree. The spread of evidence is a different walk. It follows containment only and
never `form_of` (file 00 section 5.5), through `parts`, `wholes`, `spelling`,
`words_using`, `sounds` and `words_said_with`.

**Order of `prerequisites`.** A node always comes after everything it needs. Among nodes
with no such relation, the one with the shorter longest chain beneath it comes first, then
the one with fewer strokes (a node without strokes counts as having none), then the smaller
ID. This is a total order. The relation has no cycles; `build` stops if it finds one.

Links are loaded into memory when the graph opens; row details are read on demand.

### 3.3 Commands exposed to the UI

`graph_get_node`, `graph_get_parts`, `graph_get_strokes`, `graph_get_assets`,
`graph_get_neighbourhood` (a node with its links, for the map).

Rule: the Rust core never sends `concept.label_en` to the UI, and sends `word.gloss_en` only
when the word is marked `technical`. `domain.name` is interface text and is sent. The
no-English rule is enforced at this boundary, not left to each screen.

The same boundary keeps spellings back. The rule is about what is shown. A node's ID,
whose key may hold a reading, does cross to the UI as a key, and is never drawn (file
00 section 2.2). No reading, and no result of `pinyin`, is sent to
the UI for a word unless file 04's rule allows it: the learner has turned the pinyin tool
on, and the word's spelling has been shown or may now be shown under the same availability
check as a spelling lesson. Any surface that first displays it follows the display
acknowledgement in file 07. A phrase's readings, which
`phrase` returns for the speech scorer, are never sent to the UI at all. Nor are the
syllables a clip says, which `assets` returns in a clip's `detail`: they are a spelling
too. `graph_get_assets` sends asset IDs and what the UI needs to show or play them, and
never a file path.

What `credits` returns does go to the UI, for the credits page in settings (file 07),
which is the one place written in English. Its lines are grouped by source and not by
what they illustrate, so the page sets no word beside a meaning.

## 4. Internal design

### 4.1 Stages

```
fetch → parse → select → link → curate → assets → emit → check
```

- **parse**: each source into its own staging tables in `data/work/stage.db`, unchanged in
  meaning, normalised in form (NFC, readings in the notation of file 00). It reads no
  curation file.
- **select**: which rows of the syllabus are in the tier (4.2): its words, its
  characters, its grammar points with their example lines, and the words that
  `words.tsv` adds. It reads `readings.tsv`, `words.tsv` and `phonology.toml`. The rest
  of tier membership follows from structure and is settled in `link`: building blocks,
  concepts, sounds and accepted phrases.
- **link**: nodes and edges (4.3 to 4.5), how each word and phrase is actually said
  (4.8), and patterns, phrases and contrasts (4.9). It reads the four registries, `components.tsv`, `part_ids.tsv`, `strokes.tsv`,
  `formation.tsv`, `senses.tsv`, `hints.tsv`, `phrases.tsv`, `tone_changes.tsv`,
  `hierarchy_stop.tsv`, `config.toml` and `phonology.toml`.
- **curate**: the decisions that are not structure. It reads `pictures.tsv` for the
  concepts a curator marked unpicturable, which, with the particles `link` has already
  marked (4.5), settles which words are grammar words (4.6), and
  writes every gap of a node's own that rests on a missing decision or on structure
  (4.7).
- **assets**: collects approved pictures and earlier forms, from `pictures.tsv`,
  `origins.tsv` and `curation/generated/`, then runs the hooks. The `clips` hook reads
  file 05's store, and through it `clips.tsv` and `voices.toml`. The gaps that rest on
  media, `picture` and `clip`, are written here. What depends on other gaps is worked out
  last of all, once those are known: the inherited gaps, and a pattern's `phrases` gap
  (4.7).
- **emit**: writes `content.db` and media. It reads `licences.toml`, which decides
  `meta.redistributable` (2.2).
- **check**: the checks in section 8.

A curation file is an input, like a source. Each stage reads the output of the stages
before it and the files named for it above, and nothing else, and can be rerun alone. The
stage called `curate` is not where curation is first read: `select` and `link` already
read the files that decide what they build. `flags.tsv` is read by the review pages and
by no stage.

**What a version names.** The build computes a **content digest**: a hash over every table
written out in a fixed order (tables by name, rows by key, one fixed text form per value,
leaving out the `meta` row that holds the version itself) plus the sorted list of media
hashes. `content_version` is the first 12 hex digits of that digest. It names what was
built, not what it was built from: two builds with the same version have the same tables and
the same media, and replacing a single clip or picture changes it. The database file's raw
bytes are not compared.

**Same inputs, same build.** `build.json` also records an **inputs hash** over the lock
file, the registries, the curation files other than `flags.tsv`, which no stage reads,
`config.toml`, `phonology.toml`, `licences.toml`, `voices.toml`,
the clip store's hash of its approved clips (file 05 section 2.2), the pipeline's
version, and the pipeline's own dependency lock, which pins every tool a build runs.
Checking a clip again does not change that hash unless it changes what is approved.
`build.json` also names the cross-check tool a build runs, the tone-change tool of 4.8,
with its version, and a resolver names each tool it used, with its version, in the
`basis` of every row it writes. The data sets that only cross-check, CHISE and cnchar,
are pinned in the lock file like any source.
The build also writes `clips_hash` into `meta`: a hash over the clips the build
itself contains, which are the approved clips of active voices. It covers, for each such
clip, its ID and everything of it that a scorer reads: what it says, its syllable spans,
its pace, and its voice's range (file 05). A span corrected on a clip whose sound did not
change therefore changes the hash. File 06 ties the proof of
its scorers to it, so that a build which changes no clip leaves that proof standing, and
one that adds a clip or retires a voice does not. The stages this file owns are
deterministic. Speech cannot be generated the same
way twice, so it is not generated in a build at all: file 05 makes clips beforehand and
keeps them in a store, and the build copies in the approved ones, as generated pictures
are kept. The same inputs hash then gives the same version.

**Fit to install.** A build can be installed when its checks pass (section 8), and
`build.json` records whether they did. That says the build is sound, not that it is
enough to study from: the resolvers accept only what sources agree on, so an early build
may have little that is ready. Two **launch minimums**, kept in `config.toml`, say when
it is enough:

| Setting | Start | Counts | Where it comes from |
|---|---|---|---|
| `launch_min_words` | 100 | Ready syllabus words whose first meaning has a picture | Own guess: about a month of loops at three to five words each. A build with far fewer still runs. |
| `launch_min_patterns` | 5 | Ready patterns that can become known (4.9) | Own guess |

`report` prints both counts against their minimums. `install` refuses a build below
either unless it is given `--partial`, which is how the small builds of the scaffold are
installed. A partial build teaches what it has. The minimums are there so that it is not
mistaken for the tier.

### 4.2 Choosing tier 1

1. **Syllabus words.** The 500 rows of the word list for levels 1 and 2. Two quirks of the list are handled
   when it is parsed: a level label may be compound (`一级（四级）`), in which case the first
   level is the word's level; and a word may end in a sense number (`本1`), which is removed
   for matching and kept in the staging tables. Read naively, the list yields 463 rows
   instead of 500.
   Each row is matched to exactly one dictionary entry: the one whose reading equals the
   syllabus reading. Other readings of the same written form are not built. A failed match
   is settled by `readings.tsv`; a word the dictionary lacks is supplied by `words.tsv`.
   - **Readings are compared in one normal form**: tone marks turned to tone numbers,
     capitals lowered, spaces and apostrophes dropped, and the `r` ending joined to the
     syllable before it. The joining is the one of 4.8. It is a function of the reading
     and `phonology.toml` alone, so it is at hand here, before `link` has run. The list
     prints 哪儿 as `nǎr` and the dictionary lists it as `na3 r5`. Both are `nar3` in the
     normal form, so they match with no line in `readings.tsv`. The word keeps the
     dictionary's reading, in its row and in its ID.
   - **Where the normal forms differ, the row is compared once more**, with the
     dictionary reading after the rule for 一 and 不 (4.8) has been applied to it. The
     list prints those two as they are said: 一点儿 is `yìdiǎnr` and 不要 is `búyào`. It
     prints third tones as they are written, 你好 as `nǐ hǎo`, so no other rule is
     applied. Measured on the mirror, 11 of the 500 rows have the `r` ending and 9 print
     一 or 不 with a changed tone. The report counts the rows matched each way.
   - **Dictionary entries that differ only in capitals or in their traditional form**,
     with one simplified form and one reading, count as one entry, with all their
     glosses.
   - **Two rows told apart only by a sense number**, with one written form and one
     reading, are one word. The word's ID is its written form and its reading (file 00),
     and has no room for a sense number. Its level is the lower of the two. Its meanings
     are settled as for any word (4.5), with each row's part of speech counting as its
     own. Measured on the mirror there are two such pairs, 点 (`点1`, `点2`) and 花
     (`花1`, `花2`), so the 500 rows make 498 words. The report lists every such group.
     Rows that differ in reading are different words already: 过 is a verb, `guò`, on
     one row and a particle, `guo`, on another.
2. **Syllabus characters.** Every character in those words, plus the 371 recognition
   characters. Any difference between the two sets is reported. Measured on the mirror, each
   has 371 and they differ by one each way: 饺 comes from a level 1 word, and 留 is a level
   2 character with no level 1 or 2 word. Tier 1 therefore has 372 syllabus characters.
3. **Building blocks.** The tracked parts of the syllabus characters that are not syllabus
   characters themselves, found by the rule in 4.3: pieces that at least two syllabus
   characters share. Building blocks are form only: they get strokes, and a meaning hint
   where the sources agree on one (4.5). They do not get a word, a clip or a picture of
   their own. A piece used by only one syllabus character is a one-off piece and gets no
   node at all.
4. **Deliberate additions.** A building-block word enters only through a line in
   `words.tsv`, for example a part whose sound is worth teaching because many characters
   borrow it.
5. **Concepts.** The meanings of built words (`meaning`), the hints of parts (`hint`), and
   the ancestors kept by 4.5 (`hierarchy`).
6. **Sounds.** Every syllable, with its tone, that a built word is actually said with (4.8).
7. **Patterns.** The 148 grammar points of levels 1 and 2 (4.9).
8. **Phrases.** The example lines of those grammar points that are made up entirely of built
   words, and the contrast partners made from them (4.9).

Everything selected gets `tier = 1`. Tier 1 therefore has the `syllabus` words of the
list's 500 rows, which are 498 words on the mirror, plus only those `block` words that
`words.tsv` names, and 148 patterns.

### 4.3 Characters, parts and where decomposition stops

A structure description is a tree: `⿰女子` has two branches; others nest. Decomposition is
decided by structure and by curation. The formation field plays no part in it, because that
field is unaudited.

**Curation is read first.** A `whole` line in `components.tsv` keeps a character unsplit
whatever its description says. A `split` line splits it whatever the rules below say. The
line names the parts and the strokes that belong to each, so it also works for a character
the stroke source describes as overlaid or does not describe at all.

**Without a curation line, a character is not split** when either of these holds:

- It has no structure description, or the description is a single piece.
- Its outermost arrangement is overlaid (`⿻`), where the pieces cross and cannot be written
  or placed as separate chunks. This covers 子 (`⿻了一`) and 小 (`⿻亅八`).

**Splitting a syllabus character.** Walk the tree from the top. For each branch:

1. A branch of one stroke is never a piece. Neither is a branch the stroke source could not
   name, which it writes as `？`. Their strokes stay loose, and a `？` in one character is
   never treated as the same thing as a `？` in another.
2. A branch that is a nested cluster is opened, and these rules apply to its branches.
3. A branch whose strokes in this character do not number the same as the piece it names
   is not that piece: the strokes have been fused or cut short. They stay loose unless a
   curation line says otherwise. Nine tier-1 characters have such a branch.
4. Any other branch is a piece. It is a **tracked part**, with a node, when any of these
   holds:
   - it is a syllabus character of this tier;
   - it occurs as a direct piece in at least two syllabus characters of this tier;
   - `components.tsv` forces it in.
5. A piece that is not tracked is a **one-off piece**. It has no node, no edge and no state
   in any learner's record. It is listed in the `piece` table under its character, keeps
   its strokes there, and is shown and used only with that character (files 02 and 04).
6. Anything left is loose strokes of the character.

The first draft of this rule tested whether a branch "is a character with stroke data". On
the real data that test never separates anything: every symbol the stroke source uses in a
description has an entry of its own, reduced forms such as 亻 included. Measured on tier 1,
the 268 characters that can be built from pieces use 246 distinct pieces. Under the rule
above 138 of them are tracked parts (54 syllabus characters and 84 shared pieces) and 108
are one-off pieces. 168 characters are built entirely from tracked parts, 92 have one
one-off piece and 8 have two. A one-off piece that turns up in a second character in a
later tier becomes a tracked part then. These counts were taken on the stroke source's
own symbols, before the rule on part IDs (below) was applied. The few lines that rule
needs can move them by one or two: ⺼, which 能 and 脑 share, becomes 月. The report gives
the counts as built.

**Character or part.** A tracked part that is not a syllabus character gets a `char` node
when it stands alone in modern use, taken to mean that it appears in the character
frequency list. Otherwise it gets a `comp` node.

**Squeezed forms.** Some parts are a character reduced to fit: 亻 is 人, 氵 is 水.

- A `form_of` edge is built only when the full character is itself a syllabus character of
  this tier. Then the part needs it (file 00 section 3), and the learner meets the full
  character first.
- Where the full character is not in the tier, as for 辶, 纟 and 艹, no edge is built and no
  character is brought in. `comp.full_form` records the full character as data, and the
  part takes its meaning hint in its own right.
- The full character of a part is accepted automatically where two fields of Unihan agree:
  its semantic-variant field, and its radical index read through the radical table. Other
  cases need a line in `components.tsv`. A line is also the only way a shape is recorded
  as the squeezed form of two characters: the automatic rule finds one at most, so the
  line names both.
- **A shape that is the squeezed form of two characters gets no `form_of` edge at all**,
  whichever of the two the tier holds. 阝 is 阜 on the left of a character and 邑 on the
  right. An edge to both would make every character written with 阝 wait for both, though
  it uses one. An edge to one would say of every 阝 what is true only of some. Both
  characters are kept in `comp.full_form`, as data. Such a part is then like one whose
  full character is outside the tier: it needs nothing before it, and what it means in
  each character is on that character's link, as the next point describes.
- One shape can stand for two different things: 阝 on the left of a character and on the
  right, and 月 as moon and as flesh. It is still one node, because it is one shape to
  recognise and to write. What differs is the meaning it hints at in each character, and
  that is recorded on the `built_from` edge as `edge.hint`, settled in this order:
  1. A line in `hints.tsv` that names the host character and the position decides. It may
     give a concept, or `none` for a piece that hints at nothing there.
  2. Failing that, where the piece is its host character's indexing radical, and the host
     is indexed under a different radical from the one the piece is when it stands alone,
     the edge takes the meaning of the radical the host is indexed under. 脑 is indexed
     under 肉, flesh, though the piece has the shape of 月, so its 月 hints at flesh. 阝 on its
     own is no single radical, so it hints at a mound in a character indexed under 阜 and
     at a town in one indexed under 邑. The test compares radicals, which the index
     gives. It does not compare meanings, which may not have been accepted yet.
     - Where the sources agree on a meaning for that radical (4.5), `resolve hints` writes
       the row with that concept.
     - Where they do not, it writes `none`, with the radical index as its basis. That
       accepts no meaning. It withholds one, on the index's word that the piece is not
       what it looks like here. The lesson then shows the piece there as shape, which is
       better than showing the wrong meaning, and a Mandarin speaker can replace the row.
  3. Otherwise the edge is left empty and the piece's general hint applies: the one `hint`
     returns, which for a character with a word of its own is that word's meaning. This is
     the usual case, and it is right for 月 in 明.

  `parts` returns the hint in force for each part of a character, so nothing outside this
  file has to apply these rules.

**Splitting a building block.** A building block is split only into nodes that already exist.
If every piece of it (ignoring one-stroke pieces) is already in the build, the edges are
added; otherwise it stays whole in this tier. Building blocks never add nodes, so
decomposition goes exactly one level below the syllabus and cannot pull in a chain of
obscure characters. The result does not depend on the order characters are processed in.

**Edges, pieces and strokes.** Each `built_from` edge, and each row of `piece`, records its
`path` in the tree. The stroke source gives, per stroke, a path into the same tree; a
stroke's `part_path` is the longest leading portion of that path that equals the path of one
of the character's tracked parts or one-off pieces, or null. `fully_parted` is 1 when no
stroke is null. A character with loose strokes is taught and handwritten normally; it is
only left out of building exercises (file 04). For a character split by a curation line,
the paths and the stroke assignment come from the line itself.

**Slots.** `char.slots` is the character's arrangement with a slot for each tracked part or
one-off piece, written as a structure description with paths in place of pieces: `⿰[0][1]`
for 好, `⿰[0]⿱[1.0][1.1]` for a character with one piece beside two stacked. A stack inside
a stack is written as one taller stack, and likewise side by side, so two descriptions of
the same arrangement come out the same. Measured on tier 1, five arrangements cover 91% of
the characters that can be built, and seventeen characters have a slot that is itself
divided.

**Part IDs.** Some parts have two codepoints for the same shape: one in the radical blocks
(U+2E80 to U+2FDF) and one among the ordinary ideographs. The ordinary one is the ID.
This does not merge a reduced form with its full
character: 亻 and 人 are different shapes and stay different nodes, joined by `form_of`. It
does mean that two codepoints with one shape are one node: both kinds of 阝
are `comp:阝`, and 月 as flesh is `char:月`. No two nodes ever look alike, so no palette can
show two identical tiles.

Which ordinary codepoint has the same shape cannot be read straight from Unicode's table
of equivalents, in the `ucd` source. That table pairs a radical with an ideograph that is
identical or nearly so, and for some radicals the ideograph it names is the full
character the radical stands for. So each radical-block codepoint in the stroke source's
descriptions is settled in this order:

1. **A line in `part_ids.tsv` decides.** `same` gives the part the node of the ordinary
   codepoint it names. `own` keeps the radical-block codepoint as the ID, for a shape that
   no ordinary codepoint has. A `same` line whose two shapes differ in their number of
   strokes stops the build.
2. **With no line, Unicode's equivalent is taken where that is safe.** It is safe where
   the stroke source's own entries for the two have the same strokes: the same number,
   and in order the same `kind` and `turns`. It is safe, too, where the stroke source has
   no entry for the equivalent at all: nothing else in the build can then bear that
   codepoint, so taking it merges no two shapes.
3. **Otherwise `build` stops**, and names the codepoint, its equivalent and the first
   stroke where they differ. Nothing is merged, and nothing is kept apart, without a
   decision.

Read from Unicode 18.0 and the tier-1 descriptions, five radical-block codepoints are in
use:

| In the descriptions | In | Unicode's equivalent |
|---|---|---|
| ⺮ | 笑, 笔, 第, 等, 篮 | 𥫗, the squeezed shape itself, encoded outside the basic plane |
| ⺊ | 上 | 卜 |
| ⺈ | 色, 鱼 | 刀 |
| ⺍ | 兴, 学, 觉 | 小 |
| ⺼ | 能, 脑 | 肉 |

- 刀, 小 and 肉 are characters the tier also has in their own right. Taken as it stands,
  the table would have made ⺈ the same node as 刀 and ⺍ the same node as 小. It would
  have named the four-stroke piece of 脑 as 肉, which has six, so that the piece failed
  the stroke-count rule above and fell to loose strokes.
- Step 2 takes none of the five unless the strokes agree. The first build's report shows
  the verdict for each, and each that fails needs a line. ⺼ is expected to get `same`
  with 月, which is how 月 as flesh comes to be `char:月`.
- Both kinds of 阝 are written with one ordinary codepoint in these descriptions, so they
  need no line. The table pairs ⻖, the radical-block form for the left side, with 阝, and
  ⻏, the form for the right side, with the full character 邑. A later tier whose
  descriptions use ⻏ will therefore need a line that says it is the same shape as 阝.
- **Being paired by Unicode is not being a form of.** Whether a part kept under `own` is a
  squeezed form of the character the table names is settled as for any squeezed form
  (above), not by this table.

Pieces are counted, and one-off pieces are named, by ID, after this rule has been
applied. A one-off piece is therefore never the same shape as a tracked part under
another codepoint.

**Traditional forms.** Stored in `char.traditional` as data. No node and no `variant_of`
edge is built for them until a later tier chooses to teach traditional forms.

**Formation and roles.** The stroke source's formation data gives the first guess: in a
meaning-plus-sound character the two parts get `meaning` and `sound`; in a combined-meaning
character every part gets `meaning`. `formation.tsv` gives the final value.
`resolve formation` writes a row, and sets `formation_checked`, only where the stroke source
and a second source agree on the type and on every part's role. Where they disagree the
character waits for a Mandarin speaker. An unverified formation is not a gap: the character
is still taught, by its structure alone, and the lesson shows no roles and no formation
story for it.

**Sound match** is computed for parts with the role `sound`. The reading of a part is
`char.reading` if it is a character, or the reading of its `form_of` character if it is a
reduced form. A part with neither has no reading and cannot hold the role `sound`. The
part's reading is compared with the whole's `char.reading`:

| Value | Initial | Final | Tone |
|---|---|---|---|
| `exact` | same | same | same |
| `syllable` | same | same | different |
| `rhyme` | different | same | any |
| `initial` | same | different | any |
| `none` | different | different | any |

A sound part can be shown to the learner as one only where they have some way to know its
sound, which means a word of its own with a clip. Many building-block characters have
none. The report lists each part that holds the role `sound` with a match of `exact` or
`syllable` and has no word in the build, with the number of tier characters it serves.
File 07 says when adding its word through `words.tsv` is worth it: when it serves
`sound_hint_min` characters or more. That number is kept in `config.toml` and starts at
three.

**Coordinates.** Source strokes sit in a box whose upper-left corner is (0, 900) and whose
lower-right corner is (1024, −124), with `y` pointing up. Negative `y` is normal. Conversion
to the form in file 00, applied to every coordinate without clamping:
`x' = x / 1024`, `y' = (900 − y) / 1024`.

**Strokes for parts.** A `comp` takes the strokes that belong to it in one exemplar: the
syllabus character with the smallest codepoint in which all of the part's strokes are
mapped. They are moved and scaled, keeping proportions, to fill the part's own box. A part
whose cut is unusable is marked `writable = 0` in `components.tsv`.

**What this gives handwriting analysis.** For every character: stroke order (`idx`), stroke
direction (order of `median` points), stroke length, basic type, number of turns, and the
part each stroke belongs to. Part membership is what lets one handwritten character produce
separate evidence about each of its parts (file 00, section 5.7).

**Checking the stroke data.** Handwriting is judged strictly on stroke order, so a wrong
reference fails a learner who wrote the character correctly. The stroke source has known
faults: open reports of wrong order in several characters, and of centre lines that stray
outside their outlines. `resolve strokes` therefore checks every character in the build:

1. Each centre line lies inside its own outline.
2. The number of strokes equals the count in animCJK and in the cnchar dictionary.
3. The order of strokes equals animCJK's, matching strokes between the two by their
   outlines.

- Where all three hold, the character is accepted as it stands.
- Where the two stroke sources differ and cnchar's sequence of stroke types agrees with one
  of them, that one is used.
- Otherwise the character has a `strokes` gap until a line in `strokes.tsv` settles it. That
  line can come from anyone who compares the two candidates with the official stroke-order
  table for the mainland standard.
- A centre line that fails check 1 is replaced by animCJK's if that one passes.

When the corrected order is used, each stroke keeps its part: strokes are matched between
the sources by outline, so `part_path` follows the stroke and not its position.

`kind` and `turns` are computed from each centre line: the direction of each straight run,
and the number of sharp changes between runs. They are compared with cnchar's types, and
disagreements are listed in the report. cnchar itself contributes no rows.

**Lookalikes.** Two kinds of pair go into `lookalike`, both computed:

- `parts`: two characters with the same arrangement that differ in exactly one part (他 and
  她; 请 and 清). The score is the share of strokes they have in common.
- `strokes`: two characters or parts whose stroke counts differ by at most one and whose
  centre lines, compared stroke by stroke in writing order after resampling, lie within
  `lookalike_max` of each other on average (土 and 士; 己 and 已; 礻 and 衤). That
  setting starts at 0.08 of the box, in `config.toml`: an own guess, to be set by
  reading the closest pairs (section 7). Where the
  counts differ, the extra stroke that fits worst is left out of the comparison. The score
  falls as the distance grows.

Lookalikes are for contrasts and wrong-answer choices. They carry no evidence about what a
learner knows.

### 4.4 Words

One `word` node per selected dictionary entry, with `spelled_with` edges in order.
Dictionary notation is converted once: `u:` becomes `v`, capitals are lowered, tone 5 is
neutral. The ID keeps readings apart, so 东西 `dong1 xi1` (east and west) and 东西
`dong1 xi5` (thing) would be two nodes. Which of them exist in a build is decided by
selection alone: only the reading the syllabus lists.

### 4.5 Concepts and meanings

1. For each word, the wordnet gives candidate concepts.
2. Candidates are ranked: agreement between the dictionary gloss and the concept's English
   names, matching part of speech, and whether a pictogram exists for it.
3. **Accepting a meaning without a reviewer.** `resolve senses` accepts a candidate as the
   word's primary meaning only when at least two of these independent sources agree:
   - the wordnet lists the word under the concept;
   - a pictogram for the concept carries the word as its Chinese keyword;
   - one of the dictionary's glosses equals one of the concept's English names, after
     surname, variant and classifier notes are set aside and a leading "to" is dropped.
     The first gloss alone is too narrow a test: it is often a surname or a variant note.

   Anything less leaves the word with a `concept` gap until a Mandarin speaker decides on
   the `review senses` page.

   **Grammar words.** A particle (吗, 的, 了) gets a local concept marked unpicturable
   instead, and is a grammar word: its meaning is its use, and patterns teach it. This
   mark is `link`'s own, taken from the dictionary, and needs no line in `pictures.tsv`.
   The condition there, that a pattern uses every word of the concept, binds only the
   marks a curator makes. A particle that no pattern uses has the `pattern` gap (4.7). A word
   counts as a particle when the dictionary describes it as one and the syllabus, where it
   gives a part of speech, does not disagree. Being named by a pattern does not make a word
   a grammar word. The syllabus's grammar points name many ordinary words (是, 有, 想, 去),
   and those keep their meanings and their pictures. Section 4.6 gives the one other way a
   word becomes a grammar word.
4. **A concept's code is issued when the decision that needs it is saved**, by a resolver
   or a review page as it writes `senses.tsv`. The one exception is a hierarchy ancestor,
   which rests on no decision and gets its code from `registry sync` (step 5). `build`
   issues none and stops if a decision refers to a concept without an active code.
5. **Hierarchy.** An ancestor is kept when it is the lowest shared ancestor of at least one
   pair of built concepts and is not in `hierarchy_stop.tsv`. Each concept gets a `kind_of`
   edge to its nearest kept ancestor on each line of descent. Kept ancestors are concept
   nodes with origin `hierarchy`: internal label from the wordnet, no picture, never taught.
   `registry sync` gives them codes.
6. **Closeness.** A concept's vector is the average of the unit word vectors of its built
   words. For each `meaning` concept, the `near_k` closest others at or above `near_floor`
   are kept. A pair is kept when either of its two concepts keeps it, and is stored once
   (2.4). A concept that many others are close to can therefore have more than `near_k`
   links, and `near(concept, k)` returns its own closest `k` of them. Starting values are
   8 and 0.40, both in `config.toml`, to be tuned by the
   spot-check in section 7. A concept with no vector, or none close enough, has no `near`
   edges and is listed in the report.

Limit accepted for now: confidence is tracked per word, not per sense. A word's secondary
meanings are linked in the graph but not separately tested.

**Only the first meaning is shown.** A word's first meaning, which this file also calls
its primary meaning or primary concept, is its `means` link with
`ord` 0. Its picture is the word's picture wherever a lesson shows one: in an
introduction, in a field, and in a phrase's strip (4.9). A later meaning is never put in
front of the learner by its word being shown. So when a word is shown, the learner has
met its first meaning and no other.

**A word made from two rows of the list** (4.2), such as 花, has candidates under each
row's part of speech. Its first meaning is chosen among them all, by the same ranking and
the same two-source rule as for any word. The list's sense numbers do not order its
meanings.

**Hints for characters and parts.** Before a piece is left as shape only, it is checked for
a meaning worth teaching. This applies to every `comp`, and to every character that has no
one-character word in the build. A character with a word of its own takes its meaning from
that word, and gets no hint row.

- `resolve hints` looks in the sources that describe single characters: the stroke source's
  own definition and formation notes, Unihan's definition, the dictionary's entry for the
  character, and the wordnet.
- It accepts a concept as the piece's hint when at least two of them agree on it, and writes
  the row to `hints.tsv`.
- A reduced part takes the hint of the character it is a form of.
- Where a piece means something else inside one character (4.3), the row names that
  character and the position. The meaning of the host's radical is looked up in the same
  sources, under the radical's own character, and accepted under the same rule.
- A piece with no accepted hint of its own is **shape only** (file 00 section 4). The
  lessons introduce it inside the character that contains it and never ask it alone. A
  piece whose only hints belong to particular characters, as 阝 may turn out to be, is
  shape only taken alone and still shows a meaning inside each character that gives it
  one.

The report lists every shape-only piece with the number of syllabus characters that contain
it, most used first, so that a Mandarin speaker can look first at the ones that matter most.

**One picture, more than one answer.** A piece that is asked on its own through its hint
is prompted by that hint's picture and nothing else: it has no sound. Two such pieces may
have one hint. A piece may also hint at what a built word means first, as a part for
grass would beside a word for grass. And a character whose own word has not come with it
is shown and asked by that word's picture (file 07), which a piece may share as its
hint. A question that shows only that picture could then
be asking for either. Nothing is taken from either of them for this. `hinted_by` and
`words_for` return every answer a concept's picture could be asking for, so that file 07
can keep each question to one. The report lists every concept that has two or more.

### 4.6 Pictures

For each concept with origin `meaning` or `hint` that is not marked unpicturable, candidates
are gathered in this order:

1. ARASAAC pictograms, matched by WordNet identifier, then by Chinese keyword.
2. Emoji-style drawings, matched through Chinese keyword annotations.
3. Photos, through the concept's Wikidata item.
4. A locally generated image, made only on request from the review page, in the pictogram
   style, when nothing above fits. The file and its model, prompt and seed are saved under
   `curation/generated/`.

Candidates are tied to their concept by the sources' own identifiers. `review pictures`
shows the candidates for one concept side by side under the concept's English name, with no
Mandarin. The learner judges two things: does the picture show that concept, and is it
clear. They approve up to three in rank order and reject the rest, including any that shows
something else. Where the English name is not enough to judge by, because the idea has no
good English equivalent, they mark the concept `refer` and it waits for a Mandarin speaker.
Several pictures per concept are welcome for the same reason as several voices: the learner
should attach the word to the idea, not to one drawing.

**One drawing, one concept.** A picture is how a meaning is shown, so one drawing may
stand for one concept only: two concepts shown by the same drawing could not be told
apart in a field. Among approved pictures no stored file, by its `sha256`, belongs to two
concepts. `review pictures` refuses to approve a drawing that another concept already
holds, and says which concept that is. If a hand edit of `pictures.tsv` makes such a
pair, the `check` stage fails and names both. Clips and earlier forms have no such rule:
the same bytes may serve two owners, as two rows (2.4).

**Marks made in lessons.** A picture that passes review and still seems wrong in a lesson
can be marked there, and so can a clip, an earlier form and a character's strokes (file
02). Each mark has an `event_id` of its own and says what it was made on: the node, the
asset's ID and role, the asset's `source` and `source_ref` as its row gave them at that
moment, and the content version. `flags` reads the marks that file 02's `learner flags`
exports.

- A mark whose `event_id` is already in `flags.tsv` is passed over, whatever state its
  line is in. Reading the same marks twice adds nothing.
- Any other mark gets a line. A picture is found by its `source` and `source_ref`,
  which is how `pictures.tsv` keys its rows, and an earlier form by its character and
  `source_ref`, which is how `origins.tsv` does. Neither is found by its asset ID, which
  a rebuild may since have dropped. A clip is found by its
  ID in file 05's store, which keeps its clips across builds. Strokes are found by the
  character or part.
- A mark on a picture or an earlier form that is no longer approved gets its line as
  `resolved` at once: what it marked is no longer in use.
- The review pages show the items of open lines first. Saving a decision on an item sets
  its open lines to `resolved`. No line is removed, which is what lets the first rule
  work.

Approved files are copied into media under their asset ID (2.4). Vector files stay vector;
others are converted to WebP with the longer side at most 1024 pixels.

**Earlier forms.** File 07 introduces a picture character through the forms it had before:
the picture, the oldest drawn form, the seal form, and then the modern strokes.

- For each character whose formation is `picture` and checked (section 4.3), the pipeline
  looks in the `commons-acc` source for drawings of its oracle-bone, bronze and seal
  forms. The collection names each file by its character and its script.
- It keeps at most two: the oldest there is, oracle-bone before bronze, and the seal
  form. Each is redrawn in one colour inside a square box and stored as a vector file.
- `review origins` shows the learner the row: the first approved picture of what the
  character means, and each drawing. They approve or reject each drawing. The question
  is whether the drawing is clean and looks like the thing in the picture, which asks for
  no Mandarin. The modern character is left off the page, as the picture page leaves
  Mandarin off, so that nothing is taught ahead of its lesson. File 07 opens the
  character's introduction with that same first picture.
- An approved drawing becomes an `origin_form` asset on the character, with the
  collection's licence and attribution.
- **Earlier forms never make a gap.** A character with none is ready all the same, and
  the lesson introduces it without them.

**When no picture will do.** An unpicturable concept is not a failed picture search. Two
cases are kept apart:

- **A word that a pattern uses**, such as 不 or 很, can be handed to its patterns. The
  learner marks its concept `unpicturable` in review. The word then becomes a grammar word:
  taught form first, and understood through the pattern (4.9). The mark is on the
  concept, so it takes every built word whose first meaning that concept is. The page
  therefore offers it only where a pattern uses every one of those words, and otherwise
  names the word that stands in the way. If a later tier adds such a word, that word gets
  the `pattern` gap of 4.7, and the report lists it under the concept so that the mark
  can be looked at again.
- **A word that no pattern uses** cannot be marked that way, because nothing would then
  carry its meaning. It keeps a `picture` gap until a picture is found: one generated on
  request from the review page, or one a Mandarin speaker supplies. Abstract words such as
  知道 and 意思 are in this group. The pictogram set, made for people who communicate
  through symbols, covers many of them by convention.

### 4.7 Ready

Readiness applies to `char`, `comp`, `word`, `sound`, `pattern`, and picturable concepts with
origin `meaning`. For everything else `ready` is null. Phrases are not nodes, but they follow
the same rule through their own `ready` column and their own rows in `gap`.

**Own gaps**

| Kind | Gap | Raised when |
|---|---|---|
| `comp` | `strokes` | It has no stroke data at all. |
| `char` | `strokes` | It has no stroke data, or the sources disagree about its stroke order or count and no curation line settles it. |
| `char` | `parts` | Two sources disagree about its structure and no curation line settles it. |
| `char`, `comp` | `host` | No built word is written with it and no built character contains it. A character or part reaches a lesson only with the word or character that brings it (file 02), so nothing in the tier can teach this one, whether or not it has a hint. Measured on tier 1 this is 留 alone: it is a level 2 character, and the first word written with it comes at level 3. The gap goes when a later tier builds such a word. |
| `word` | `concept` | No meaning has been accepted, by agreement of sources or by a Mandarin speaker. |
| `word` | `pattern` | Its meaning is unpicturable and no pattern uses it. What stands in for understanding a grammar word is tracked on a pattern, so it needs one. |
| `word` | `clip` | It has no approved clip of an active voice at the careful pace, the pace an introduction uses (file 05). A one-syllable word said in the neutral tone needs no clip of its own: it is voiced through its sound's frames, and waits on that sound like any word. |
| `word` | `tones` | The tone-change rules and their cross-check disagree on how it is said, and no curation line settles it (section 4.8). |
| `sound` | `clip` | It has no approved clip of an active voice saying the syllable alone. For a neutral-tone syllable, which is never said alone: it has no approved frame of one (file 05). |
| `concept` | `picture` | It is picturable and has no approved picture. |
| `pattern` | `phrases` | It has no ready phrase. |
| phrase | `clip` | It has no approved clip at the careful pace. |
| phrase | `tones` | As for a word. |

Loose strokes are not a gap.

**Inherited gaps.** A node also gets a `blocked` row naming each node it waits on:

- A character waits on each of its parts.
- A word waits on each of its characters, each of its sounds, and its primary concept if
  that concept is picturable.
- A reduced part waits on the character it is a form of, where a `form_of` edge exists.
- A phrase waits on each of its words.
- A pattern waits on each word it uses, and on having a ready phrase.

The waits between nodes in this list run along the same five links that `prerequisites`
follows, so nothing that is ready can need something that is not. Three waits are added
to them: a word on its concept's picture, a pattern on having a ready phrase, and a
phrase, which is not a node, on its words. A
grammar word does not wait on a pattern being ready, only on a pattern using it, so a
grammar word and the pattern that teaches it still cannot wait on each other.

A part's hint concept never blocks anything.

**Rule.** `ready = 1` exactly when the node or phrase has no row in `gap`. Because blockage
is written as a row, the gap list alone explains everything that is not ready.

**What `ready` promises.** That the node can be taught: everything a lesson needs in order
to present it is there. For a pattern that is one ready phrase, so that it can be shown.
Whether a pattern can also be asked, and whether it can ever count as known, are counted
apart (4.9). A grammar word is ready as soon as a pattern uses it, so it can be ready
while none of its patterns is; 4.9 says what follows from that.

**At run time.** When the graph opens it checks that each asset file exists. A node or
phrase that has lost its only picture, or the last clip an introduction could use, gets
the matching gap in memory.
Inheritance is then applied again in memory, and each pattern's ready phrases are counted
again, so a pattern can lose readiness for the run. `node(id).ready`, `gaps(id)`,
`phrases_for` and `phrase` all report that result. The stored flags are not rewritten.

**Which skills apply.** Readiness says a node can be taught at all. These facts say which of
the skills in file 00 apply to it:

| Skill | Applies when |
|---|---|
| `write` on a part | `comp.writable = 1`. Always for characters. |
| `assemble` on a character | `buildable = 1` (2.4). Being fully parted with two slots is not enough: a piece of one stroke, or pieces that cross, rule a character out (file 04 section 4.1). |
| `read` on a character or part | It has its own hint, that hint's concept has an approved picture, and no one-character word is built for it. A squeezed form whose full character is in the tier has that character's hint, not one of its own, and tracks no `read`. |
| `listen`, `read` and `speak` on a word | Its primary concept is picturable. A grammar word has `read_aloud`, and `write` under the usual rule: on the word if it has several characters, on its character if it has one. |
| Being asked on its own | A character or part with a one-character word, or with a hint of its own whose concept has an approved picture. A hint with no picture gives a question nothing to show, so until it has one the piece is treated as shape only: taught inside its characters and not asked alone. A squeezed form whose full character is in the tier shares that character's meaning, so nothing can prompt it apart from the full character; it is asked only inside a character. Any other piece is shape only. |

### 4.8 Sounds and tone changes

**Tone changes have one owner.** The `link` stage works out how each built word and each
accepted phrase is actually said, with one function, and writes the result everywhere it is
needed in the same step: `spoken_reading` on the word or phrase, the target of each
`said_with` edge, and `cited_as` on an edge whose syllable changed. These cannot disagree,
and no later stage or hook writes any of them. Files 05 and 06 only read them. `select`
uses two steps of the same function, the joining of the `r` ending and the rule for 一
and 不, to compare readings with the syllabus list (4.2). It writes nothing with them.

The function applies, in this order:

1. The dictionary's own neutral tones, which are already part of `reading`.
2. The `r` ending is joined to the syllable before it (below). Every step after this one
   works on the syllables as they are said, so an `r` that the dictionary lists apart
   never stands between two syllables that meet.
3. A third tone directly before another third tone is said as a second tone. In a run of
   three or more the last but one always changes. Whether the earlier ones change depends
   on how the phrase is grouped, and more than one saying is correct. `spoken_reading`
   holds the saying that results from applying the rule inside each word first and then
   between words; `spoken_alt` lists the other correct sayings.
4. 不 before a fourth tone is said with a second tone. 一 before a fourth tone is said with
   a second tone and before any other tone with a fourth. It keeps its first tone when it
   is the last syllable of a longer word, as in 星期一, when it ends the phrase, and when
   it is read out as a digit or follows 第. Standing as a word of its own before another
   word, as before a measure word, it changes like any other 一. A following syllable in
   the neutral tone counts by the tone its character has on its own: 个 is a fourth tone
   underneath, so 一 in 一个 takes a second tone.
5. Lines in `curation/tone_changes.tsv`, which replace the result for a named word or
   phrase.

**Why the joining comes first.** The tone rules look at neighbours. 哪儿有 is
`na3 r5 you3` in the dictionary's notation. Joined first it is `nar3 you3`: two third
tones side by side, which step 3 turns into `nar2 you3`. Had step 3 run on the unjoined
reading, `r5` would have stood between the two and nothing would have changed. In the
same way 一点儿水, `yi1 dian3 r5 shui3`, is joined to `yi1 dianr3 shui3` and comes out as
`yi4 dianr2 shui3`. Only the spoken reading is joined. `reading` keeps the dictionary's
form, with the `r` apart.

**Cross-check.** The rule for 一 cannot be applied by pattern alone (in 一月 it is read out
as a number). So the result is compared with an independent tone-change tool. The tool's
answer has its `r` ending joined in the same way before the two are compared. It
counts as agreeing when it equals `spoken_reading` or any entry of `spoken_alt`.
Where the two
agree, the result stands. Where they differ, the word or phrase gets a `tones` gap until a
line in `tone_changes.tsv` settles it. This is the same rule as for meanings: accepted
automatically only where independent sources agree.

File 06 accepts `spoken_reading` and each entry of `spoken_alt`, and no other saying in
place of a tone change.

**Sound nodes.** One `sound` node for every syllable-with-tone that a built word is actually
said with. In 你好 two third tones meet, so the word's first `said_with` edge points at
`sound:ni2` and records `ni3` in `cited_as`. `sound:ni3` exists only if some built word is
said with it, as 你 on its own is. A change that arises only between the words of a phrase
is recorded in the phrase's `spoken_reading` and creates no node.

Each sound needs a clip of the syllable said alone. A neutral-tone syllable is the
exception: it is never said alone, and needs a frame instead, a two-syllable clip that
carries it after another syllable (file 05).

**Splitting a syllable.** `pipeline/phonology.toml`, kept in git, holds the rules:

- **Opening consonants.** `zh`, `ch` and `sh` are tried first, then
  `b p m f d t n l g k h j q x r z c s`. A syllable that starts with none of them, which
  includes every syllable spelled with `y` or `w`, has no opening consonant.
- **Rest of syllable.** Stored in one normalised spelling, so that the same sound is always
  written the same way. Spellings with `y` and `w` are rewritten to their `i`, `u` and `v`
  forms (`ye` to `ie`, `wo` to `uo`, `yue` to `ve`). `u` after `j`, `q` or `x` is `v`. The
  vowel of `zhi chi shi ri zi ci si` is kept apart from the `i` of `ji qi xi`. The shortened
  spellings `iu`, `ui` and `un` are written out in full. The complete table of rewrites is
  in the file. These normalised fields exist for comparing sounds. They are never used for
  spelling: file 04 works from the letters of the sound's key, which is the syllable as
  pinyin writes it.
- **The `r` ending.** Words such as 这儿, 哪儿 and 一点儿 end in a syllable with `r` curled
  onto it. The dictionary writes that `r` as if it were a syllable of its own (`na3 r5`).
  It is not one. The tone-change function joins it to the syllable before, as its second
  step (above): 哪儿 is written with two
  characters and said with one sound, `sound:nar3`. `phonology.toml` lists the rests of
  syllable that take the ending. The joining needs only the reading and that list, which
  is why `select` can use it too, to match the syllabus's spellings (4.2). The word's ID
  keeps the dictionary's reading. 儿 as a
  full syllable, as in 儿子, is unaffected.
- A reading that does not split under these rules stops the build.

**Close sounds** are computed from the three fields and three lists in the same file.
Nothing is curated per sound. The lists, as revised by the research for file 06:

- Easily confused opening consonants: `b`/`p`, `d`/`t`, `g`/`k`, `j`/`q`, `zh`/`ch`,
  `z`/`c` (with and without a puff of air); `zh`/`z`, `ch`/`c`, `sh`/`s` (tongue curled or
  flat); `n`/`l`, `l`/`r`, `f`/`h`.
- Easily confused endings: `an`/`ang`, `en`/`eng`, `in`/`ing`, and `u`/`v`, as in `lu` and
  `lü`.
- Consonants made in different places of the mouth: `zh`/`j`, `ch`/`q`, `sh`/`x`. These
  are the pairs an English-speaking beginner mixes up most. They never stand before the
  same rest of syllable, so the list carries a table of matching rests: `a` with `ia`, `u`
  with `v`, `ang` with `iang`, and so on. `zha` is one step from `jia`, and `zhu` from
  `ju`.

A close sound exists only where the matching syllable is itself a built sound.

**Written pinyin.** `pinyin(word)` turns a reading into pinyin with tone marks. It uses the
dictionary tones of `reading`, never `spoken_reading`: 你好 is written with two third tones.
`v` in a stored reading stands for ü only where the dots are written (`nv3`, `lv4`); after
`j`, `q`, `x` and `y` the stored letter is `u`, as the spelling is.

The `r` ending is the one place where written pinyin does not follow `reading` syllable for
syllable. The dictionary lists the `r` apart (`na3 r5`); pinyin writes it joined to the
syllable before (`nǎr`), and so does `pinyin`. The written form of 哪儿 is therefore the
written form of its one sound, `sound:nar3`, and file 04 can match the two.

**Misleading spellings.** `phonology.toml` also holds the list of spellings that mislead,
each with the contrast that teaches it. File 04 defines the list and uses it.

Sounds give the learner model a way to know which sounds have been met, and to notice that a
learner confuses two tones or two consonants across many words.

### 4.9 Patterns and phrases

**Patterns.** Each of the 148 grammar points of levels 1 and 2 becomes a `pattern` node,
with a code from `registry/patterns.tsv`, which `registry sync` issues (3.1). A `uses` edge
is added to each built word that the syllabus's statement of the pattern names.

**Phrases.** Each example line of those grammar points is a candidate phrase.
`resolve phrases` accepts it when:

1. it can be split, end to end, into built words, by longest match from the left;
2. no other way of splitting it into built words puts a word across one of those
   boundaries; and
3. an independent word-segmentation tool splits it the same way.

Dividing a longer word into shorter built words is not a different reading. 你好吗 is 你好
and 吗, even though 你 and 好 are words too, and it is accepted. What condition 2 refuses is
a phrase that reads as `AB` then `C` and equally as `A` then `BC`. The words recorded for a
phrase are those of the longest match.

A candidate that fails is recorded as rejected with the reason. Research measured 386
example lines for these levels, of which 333 can be covered by the words of the list;
conditions 2 and 3 will remove some of those.

**Which word, where two are written alike.** The words of a phrase are found by their
written forms, and two built words can share one. Tier 1 has 过 as a verb, `guo4`, and as
a particle, `guo5`. Splitting cannot say which of them stands in a phrase, and the item
has to name one (2.4). Two independent readers of the phrase can say:

- the tone-change tool of 4.8, which gives the syllable a reading in its place;
- the segmentation tool of condition 3, which gives the item a part of speech. It is held
  against the part of speech the syllabus prints beside each of the two rows.

The item is the word both point at. `resolve phrases` records it in the phrase's row, in
`picks`, and `link` reads it there. Where the two readers point at different words, or
either says nothing, the phrase is rejected with the reason recorded, and waits for a
Mandarin speaker like any other. Their decision is recorded in the same column. An
accepted phrase that holds such a form and has no pick stops the build.

The same holds for a pattern whose statement names a written form that two built words
share. Its `uses` edge goes to the word whose part of speech the grammar point gives.
Where it gives none that settles the matter, the edge goes to neither, and the report
lists the pattern.

**Which meaning.** A phrase records its words, not the sense each has in it. No source
says which sense a word has in a given phrase, and no tool is trusted to. A strip
therefore shows each word by the picture of its first meaning (4.5), also where the
phrase uses the word in another. This is part of the limit accepted in 4.5. Section 7
says how it is tested, and the report lists the accepted phrases that hold a word with
more than one meaning linked, which are the ones at risk.

**Thin patterns.** The examples come to about two phrases for each of the 148 patterns, so most cannot
have three, and at least 37 could not even if the examples were spread evenly. A pattern is
therefore ready with one ready phrase. A pattern with fewer than three is **thin**: it is
taught with what it has, the report lists it with its count, and the learner model does not
count it as known until it has been answered through two different phrases (file 02). More
phrases for thin patterns are the first thing to ask a Mandarin speaker for.

**What a ready pattern can and cannot do.** `ready` promises only that a pattern can be
shown (4.7). Two more things are counted apart, because a pattern can be ready without
them:

| A pattern | Needs | Without it |
|---|---|---|
| Can be shown: `ready` | One ready phrase | It has a `phrases` gap and is not taught. |
| Can be asked on a contrast of its own | A ready phrase with a ready contrast partner, or two ready phrases | A question on it needs the strip of some other pattern's phrase beside its own (file 07). Until the learner has met the words of one, nothing can be asked of it. |
| Has enough ready material for a new proof | Two ready phrases of its own | File 02 can teach the pattern and wait for a second playable phrase before proving it. |

The report gives the three counts, and lists the ready patterns that lack the second and
the third. A partner made by leaving a word out (below) is a phrase with no pattern, so
it counts as a contrast partner and not as one of a pattern's two phrases.

**A grammar word none of whose patterns is ready** is ready itself, since it waits only
on a pattern using it (4.7). Its shape and sound can be taught. The meaning its
introduction promises does not arrive until one of its patterns has a ready phrase. Its
form can still be asked wherever some other ready phrase contains it, since any phrase
that holds a word can be given with that word left out. Where no ready phrase contains
it at all, `phrases_for` returns nothing for it, and file 02 holds it back: nothing could
then ask for it or put it to use. The report lists every grammar word none of whose
patterns is ready, and marks those that no ready phrase contains.

The official examples need no judgement from the curator and each is tied to a named
pattern, which is why they come first. Tatoeba sentences are a later top-up under the same
three conditions, restricted to short sentences written by native speakers, and only after a
Mandarin speaker or a second automatic check has passed them.

**Contrasts.** A pair of accepted phrases, one of which is the other with one word left
out, is stored in `contrast`. These are how a grammar word is taught: the same phrase with
and without it.

- **The partner is often not among the syllabus's examples.** The examples of a grammar
  point show the pattern. Few show the same phrase without the pattern's word. So for
  each accepted phrase of a pattern, `resolve phrases` also tries the phrase with the
  pattern's own word left out: the marked item, or the first of them where the word
  stands twice.
- **What is left is accepted only where a source attests it.** Nothing here can judge
  whether it is sound Mandarin, and it often is not: 我的书 without 的 is no phrase. What
  is left must be a built word itself, as 你好 is; or an example line of the syllabus,
  at any level the mirror holds; or, once that source is in use, a Tatoeba sentence
  written by a native speaker. It must pass the three conditions above as well. And its words must be exactly the
  original's, in their order, with the one left out. Where leaving a word out makes its
  two neighbours read as one word, or splits one, what is left is another phrase and
  is rejected. How the neighbours are said where they now meet is worked out afresh, as
  for any phrase (4.8). Where
  what is left is already an accepted phrase, no new phrase is made, and the two are a
  contrast as they stand.
- **An accepted partner is a phrase like any other.** It has a code in the registry, a
  row in `phrases.tsv` whose `basis` names the phrase it was made from and what attests
  it, and a clip (file 05). Its source, with licence and attribution, is the one that
  attests it. It has no pattern: `pattern_id` is null, because it was written to show
  none. It ends with the punctuation its attesting source prints, and with a full stop
  where that source is the dictionary. So 你好吗？ gets 你好。 as its partner.
- The number of contrasts found for each grammar word is reported. A grammar word with
  none relies on its pattern's phrases alone.

**Picture strips** are not stored. The lesson engine builds one from the pictures of a
phrase's words, leaving a marked gap where a grammar word stands.

### 4.10 The shared example

- **Source rows.** The stroke source describes 好 as `⿰女子`, six strokes, the first three
  mapped to branch 0 and the last three to branch 1, with a first-guess formation of combined
  meaning. It gives 女 no structure and 子 an overlaid one. The dictionary has 好 `hao3`
  (good) and 好 `hao4` (to be fond of), and 你好 `ni3 hao3`.
- **Select.** 你好 and 好 are syllabus words, so `word:你好:ni3hao3` and `word:好:hao3` are
  built with origin `syllabus`. `word:好:hao4` is not built. Their characters 你 and 好 are
  syllabus characters.
- **Split.** 好 splits into 女 and 子, both syllabus characters and so tracked parts.
  Neither is split further: 女 has no structure and 子 is overlaid. 你 (`⿰亻尔`) has two
  pieces. 亻 is shared with 他, 们, 什 and others, so it is a tracked part; it is not in the
  frequency list, so it is a `comp`; and because 人 is a syllabus character, it gets a
  `form_of` edge to `char:人`. 尔 appears in no other tier-1 character and is not one
  itself, so it is a one-off piece: a row in `piece` under 你, with no node.
- **Link.** `char:好` gets `layout ⿰`, `slots ⿰[0][1]`, `fully_parted 1`, and two
  `built_from` edges: to `char:女` (`ord 0`, `path 0`) and to `char:子` (`ord 1`, `path 1`).
  Its six strokes get `part_path` 0, 0, 0, 1, 1, 1. `char:你` gets one `built_from` edge, to
  `comp:亻` at path 0, and one `piece` row at path 1; its strokes are all assigned, so it is
  fully parted too. `comp:亻` gets strokes cut from its exemplar.
- **Resolve.** If the second source agrees that 好 is a combined-meaning character,
  `resolve formation` records it and sets both roles to `meaning`; otherwise 好 is taught by
  structure alone. 女 and 子 each need a meaning for the roles to be shown: through their
  own word if the syllabus lists one, otherwise through a hint in `hints.tsv`, which
  `resolve hints` writes where two sources agree.
  `resolve senses` accepts "good" for `word:好:hao3` if two sources agree, for example the
  wordnet and a pictogram keyed to 好, and adds its code to the registry.
- **Sounds.** `word:好:hao3` is said with `sound:hao3`. `word:你好:ni3hao3` is said with
  `sound:ni2` and `sound:hao3`: two third tones meet, so the first is said as a second tone,
  and that edge records `ni3` as its dictionary syllable. `sound:ni3` is built as well,
  because 你 on its own is a syllabus word said with it.
- **Pattern and phrase.** The grammar point for questions with 吗 becomes a pattern that
  `uses` `word:吗:ma5`. Its example 你好吗 splits by longest match into 你好 and 吗. The only
  other split, 你 then 好 then 吗, divides 你好 without crossing a boundary, so the phrase is
  accepted. 吗 is its second item, `ord` 1, and is marked as the pattern's word. Leaving
  it out gives 你好, which is itself a built word, so the partner is accepted whether or
  not the syllabus prints it as an example: the phrase 你好。, with no pattern. The two
  form a contrast on 吗.
- **Pictures.** The concept "good" finds a pictogram through its WordNet identifier. The
  learner sees it under the concept's English name, with no Mandarin beside it, judges that
  it shows the concept clearly, and approves it. It is stored with its licence, attribution
  and full hash, under an ID made from the concept, the role `picture` and the file. The
  same drawing cannot then be approved for another concept.
- **Ready.** `char:好` is ready once 女 and 子 are.
  `word:你好:ni3hao3` has a `clip` gap until file 05's step has produced its audio, and a
  `blocked` row for any of its characters still waiting.
- **Read side.** `prerequisites(word:你好:ni3hao3)` contains the characters 你, 好, 女, 子 and
  人, the part 亻, and the sounds `sound:ni2` and `sound:hao3`. 人 is there because 亻 is a
  form of it. 尔 is not there: a one-off piece is not a node. Each comes after everything it
  needs, with no one-stroke node and no word in the list. `pieces(char:你)` returns 尔 at
  path 1.
- **Writing evidence.** When the learner handwrites 好, the stroke-to-part mapping lets the
  scorer report one score for the 女 strokes and one for the 子 strokes, which the learner
  model can credit to `char:女` and `char:子`.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| SQLite for `content.db` | One file, read-only, no server, readable from Python and Rust | Standard | None needed |
| Python 3.15 with `uv`; typed, `argparse`, `ruff`, tests | Matches the tools installed and the project's Python conventions | Installed versions checked | Python 3.14 if a dependency lacks 3.15 builds |
| `wn` package to load the wordnet | Reads the wordnet's native format; MIT | Confirmed in research | Parse the files directly |
| Word vectors read as plain text, filtered to the build's words | Avoids a native dependency; static vectors suit single words | Research cites a 2024 Mandarin study | `bge-small-zh` on word plus gloss |
| Local review pages served on this machine only | Curation needs pictures side by side; decisions land in text files | Design choice | Edit the files by hand |
| Rust reads through one crate with links held in memory | Graph walks must be fast and uniform | Design choice | Query SQLite directly |

Library versions for SQLite access in Rust and for serving media to the UI are confirmed when
the project is scaffolded; neither changes this design.

## 6. Failure cases

| Case | What happens |
|---|---|
| A source is missing or its checksum differs | `fetch` and `build` stop and name the source. Nothing is half-built. |
| A syllabus word matches no dictionary reading, in the normal form or with 一 and 不 as said | Reported; settled by a line in `readings.tsv`. |
| A syllabus word is not in the dictionary | Reported; supplied by a line in `words.tsv`. |
| A character has no stroke data | `strokes` gap. A piece with no stroke data cannot become a part and stays as loose strokes. |
| Two sources disagree on a character's structure | `parts` gap until a line in `components.tsv` settles it. |
| The stroke sources disagree on a character's stroke order or count, and the third does not settle it | `strokes` gap until a line in `strokes.tsv` settles it. |
| A centre line lies outside its outline in both stroke sources | `strokes` gap; listed in the report. |
| A stroke is mapped to no part | Loose stroke; `fully_parted = 0`. Not a gap. |
| A named piece has a different number of strokes inside the character than on its own | It is not treated as that piece. Its strokes stay loose, and the case is listed in the report. |
| Two characters come out with the same pieces in the same slots | `build` stops and names them. A curation line settles which description is wrong. |
| A squeezed form's full character is not in the tier | No `form_of` edge and no extra character. The part stands on its own. |
| A decision refers to a concept with no active code | `build` stops and names it. |
| A concept has no acceptable picture | `picture` gap on the concept; its words are blocked. |
| Sources do not agree on a word's meaning | `concept` gap. The word waits for a Mandarin speaker. |
| An example phrase can be split in two ways whose word boundaries cross | Rejected, with the reason recorded. A split that only divides a longer word is not a conflict. |
| A grammar word is used by no pattern | `pattern` gap on the word. |
| A picture shows something other than its concept | The learner rejects it in review, where the concept is named in English. One that slips through can be marked in a lesson and comes back to review. |
| A concept has no good English name to judge a picture by | Marked `refer`. `picture` gap until a Mandarin speaker decides. |
| A picture character has no usable drawing of an earlier form | No `origin_form` asset, and no gap. File 07 introduces the character without one. |
| A pattern has no example that survives the splitting conditions | `phrases` gap until a Mandarin speaker supplies one. |
| Two assets come out with one ID | `build` stops and names both. |
| One drawing is approved for two concepts | `review pictures` refuses the second approval and names the concept that holds the drawing. If a hand edit made the pair, the `check` stage fails and names both. |
| A radical-block codepoint has no line in `part_ids.tsv`, and its Unicode equivalent has other strokes | `build` stops and names the codepoint, the equivalent and the first stroke where they differ. |
| A syllabus character has no word in the tier, and no built character contains it | `host` gap: 留 in tier 1. It is built, with its strokes, and is not ready until a later tier builds a word written with it. |
| Two rows of the syllabus list share a written form and a reading | They are one word, listed in the report: 点 and 花 in tier 1. |
| A phrase holds a written form that two built words share, and the two readers do not agree on which stands there | Rejected, with the reason recorded. An accepted phrase with such a form and no pick stops the build. |
| Leaving the pattern's word out of a phrase gives something no source attests | No contrast is made from it. The grammar word relies on its pattern's phrases. |
| A concept marked unpicturable gains a word that no pattern uses | That word gets a `pattern` gap and is listed in the report under the concept. |
| A grammar word is ready and none of its patterns is | It is listed in the report. Its form can be taught, and nothing can be asked of it through a phrase yet. |
| `flags` reads the same marks a second time | Nothing is added: each mark's `event_id` is already in `flags.tsv`. |
| A mark names a picture or an earlier form that is no longer approved | Its line is added as `resolved`. |
| `install` is run while the app is running | It refuses, and changes nothing. |
| The app is started while `install` is at work | It waits for the lock, says that content is being installed, and opens nothing until the install has finished. |
| `install` is cut short | `content/` is never left holding part of one build and part of another. Cut short between its two renames, it leaves no `content/` and a `content.old/`: the app, as it starts, renames the old folder back and deletes `content.new/` (file 00 section 8), and so does `install` before it begins. Cut short while copying, it leaves a `content.new/` beside an untouched `content/`. Cut short after the swap, it leaves the old build in `content.old/` beside the new `content/`. Neither of those two leftovers is read by anything, and the next `install` deletes them before it begins. A first install cut short leaves a `content.new/` and no `content/`: the app finds no content and says so (the row on finding no `content.db`), and the next `install` begins again. |
| A build is below a launch minimum | `report` says so. `install` refuses it unless it is given `--partial`. |
| The app finds no `content.db`, or one with an unknown schema version | A full-screen message says content must be built and installed, and gives the commands. No lesson starts. |
| A media file named in `asset` is missing | The miss is logged. If it was the owner's only picture, or the last clip an introduction could use, the node or phrase gets a gap for this run, and so does whatever waits on it, including a pattern left with no ready phrase. |
| The tone-change rules and the cross-check disagree | `tones` gap on the word or phrase until a line in `tone_changes.tsv` settles it. |
| A curation line forces a split and names strokes the character does not have | `build` stops and names the line. |
| The needs relation contains a cycle | `build` stops and prints the cycle. |
| A profile refers to a node that the content no longer has | History is kept; the node is hidden from study and from the map. Where the node is a retired concept whose registry row names a replacement, `replaced_by` returns it, and file 02 says what is carried over. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| The stroke-to-part mapping is complete for syllabus characters | Count loose strokes; view a contact sheet with parts coloured | Map by hand for the failures |
| The three-way check catches the stroke-order faults in tier 1, and few characters are left unsettled | Count of disagreements and of `strokes` gaps, in the report | Settle them from the official table; they are expected to be few |
| Strokes can be matched between the two stroke sources by outline | Share matched, in the report | Match by centre line; settle the rest by hand |
| Basic stroke type can be computed from a centre line | Agreement with cnchar's types, in the report | Use cnchar's types where the stroke counts agree |
| The structure rule gives sensible parts without help from formation data | Read the full list of splits for tier 1. The measurement already found doubtful ones: 同 as 凡 and 口, 真 as 直 and 几, 我 described the same as 找. | Add `whole` or forced-split lines in `components.tsv` |
| Treating one-off pieces as untracked loses nothing a learner needs | Handwriting part scores on characters with a one-off piece (file 04) | Force the common ones in through `components.tsv` |
| The character frequency list separates stand-alone characters from parts well enough | Read the list of `comp` and `char` building blocks | Curate the exceptions |
| Bound parts can be cut cleanly from an exemplar | Render every cut part | Mark the part `writable = 0` |
| Building-block characters all have stroke data | Count in the report | They stay loose strokes |
| Unicode's table of equivalents can be taken where the two codepoints have the same strokes, and the five radical-block codepoints of tier 1 are settled by a handful of lines | Scaffold: the report lists each radical-block codepoint in the tier's descriptions with its equivalent and the verdict of the stroke test. The equivalents were read from Unicode 18.0 while this file was written. Whether the stroke source has an entry for 𥫗, and whether ⺊ has the strokes of 卜, are not yet checked. | A line in `part_ids.tsv` for each |
| The syllabus list prints the `r` ending joined, prints 一 and 不 as they are said, and prints third tones as written | Measured on the mirror while this file was written (4.2). The report counts the rows matched in the normal form, matched as said, and settled by hand. | More lines in `readings.tsv` |
| A reading in context and a part of speech, from two tools, are enough to say which of two words written alike stands in a phrase | Count of phrases that hold such a form, accepted and rejected, in the report. In tier 1 the form is 过. | Those phrases wait for a Mandarin speaker |
| The words of tier-1 phrases are used in their first meaning often enough for a strip of first-meaning pictures to read true | Nothing settles it without a Mandarin speaker, who samples 50 phrases. Until then the report lists the accepted phrases that hold a word with more than one meaning linked. | A reviewer's choice of meaning for a word in one phrase, kept in a curation file of its own and shown by the strip |
| A phrase with its pattern's word left out, where a source attests what is left, is a sound partner for a contrast | Share of grammar words that gain a contrast this way, in the report. A Mandarin speaker samples them. | Contrasts only between example lines as the syllabus prints them |
| The launch minimums mark a build worth starting on | The counts of the first builds, and how soon a learner on a partial build runs out of ready words | Move them |
| Most syllabus words match a dictionary reading automatically | Match rate in the report | More lines in `readings.tsv` |
| The second formation source can be downloaded in bulk | Try the published dump | Check by hand on its website, or use Wiktionary's templates |
| ARASAAC allows fetching candidates in bulk | Read its terms at fetch time | Fetch only what the reviewer opens, slowly, and cache |
| The wordnet covers most tier-1 words | Coverage count in the report | More local concepts, created by hand |
| The 3.0 to 3.1 bridge joins concepts to pictograms | Join rate in the report | Match by Chinese keyword only |
| Word vectors give sensible neighbours at the starting floor | Read the neighbours of 50 concepts | Tune `near_floor`, or switch to the sentence model |
| An image model runs acceptably on an M1 with 16 GB | Hands-on test 4, beside picture coverage, after the architecture is accepted | Drop generation; rely on the other three sources |
| The syllabus mirror matches the official lists | Spot-check 50 rows against the official query system | Correct from the official PDF |
| Two-source agreement settles the meaning of most tier-1 words | Share accepted, in the report | The rest wait for a Mandarin speaker; tier 1 is taught in part until then |
| Two-source agreement is rarely wrong | A Mandarin speaker samples 50 accepted rows | Require three sources, or review all |
| Most patterns keep at least one official example after the three splitting conditions | Count per pattern, in the report | The pattern waits for an example from a Mandarin speaker |
| Two sources agree on a hint for most pieces that carry a meaning | Share of pieces with a hint, and the list of shape-only pieces by use, in the report | A Mandarin speaker reviews the most used shape-only pieces |
| A concept's English name is enough to judge its picture by | Share of concepts marked `refer` | Those wait for a Mandarin speaker |
| Contrast pairs exist for the common grammar words | Count per word, in the report | Teach from the pattern's phrases alone |
| A segmentation tool with builds for this machine is available offline, and gives each word a part of speech | Scaffold | Rely on conditions 1 and 2 only. A phrase that holds a written form of two built words is then not accepted. |
| The drawings of earlier forms on Wikimedia Commons may be used, and each file is the character and script its name says | The licence is read at fetch. The learner looks through every drawing on the `review origins` page. | File 07 shows no earlier forms; or seal forms only, from a typeface that carries them |
| Three rules and an exceptions file give the spoken tones of tier-1 words and phrases | Share of items where the rules and the cross-check agree, in the report | More lines in `tone_changes.tsv`, from a Mandarin speaker |
| An independent tone-change tool is available offline for the cross-check, and reads a syllable by its place in a phrase | Scaffold | The rules stand alone, and every item they change is listed for a Mandarin speaker. A phrase that holds a written form of two built words is not accepted. |
| Part differences and stroke distance pick out the characters a learner really confuses | Read the 50 closest pairs; later, compare with learners' own mix-ups | Tune `lookalike_max`, or drop the `strokes` basis |

## 8. Build steps and acceptance checks

1. **Lock and fetch.** Every source has a checksum; a second `fetch` with the network off
   succeeds.
2. **Parsers.** 9,574 characters in each stroke-source file; dictionary and Unihan counts
   within a small tolerance of the research figures.
3. **Tier selection.**
   - Each of the 500 rows of the list, including those with compound level labels and
     sense numbers, maps to a word with origin `syllabus`. Rows that share a written form
     and a reading map to one word and are listed in the report: on the mirror these are
     点 and 花, so there are 498 such words. Exactly 148 patterns exist.
   - 哪儿, which the list prints as `nǎr`, is matched to the dictionary's `na3 r5` with no
     line in `readings.tsv`, and keeps that reading in its ID. 一点儿, printed
     `yìdiǎnr`, is matched to `yi1 dian3 r5`. The report counts the rows matched in the
     normal form, those matched with 一 or 不 as said, and those settled by
     `readings.tsv`.
   - Every word with origin `block` traces to a line in `words.tsv`.
   - All 371 recognition characters are present, 372 syllabus characters in all; the difference between them and the
     characters of the 498 words is reported. 留, which no tier-1 word is written with
     and no tier-1 character contains, is built, has a `host` gap and is not ready.
   - No word exists for a reading the syllabus does not list: `word:好:hao3` exists and
     `word:好:hao4` does not.
4. **Characters, parts, strokes.**
   - Every character has strokes. No coordinate was clamped; any outside −0.02 to 1.02 is
     reported.
   - 好 has parts 女 at path 0 and 子 at path 1, and its strokes map 0, 0, 0, 1, 1, 1.
   - 女 and 子 have no parts. No part anywhere has only one stroke.
   - Every `built_from` and `form_of` edge points at an existing node; `comp:亻` points at
     `char:人`.
   - No building block added a node. No `variant_of` edge exists.
   - Every tracked part that is not a syllabus character occurs in at least two syllabus
     characters or is named in `components.tsv`. No one-off piece has a node. Every stroke
     of a fully parted character belongs to a tracked part or a one-off piece.
   - Every `form_of` edge points at a syllabus character. 辶 has none and has a `full_form`.
     No part has two `form_of` edges: a shape that stands for two characters has none,
     and lists both in `full_form`.
   - Every radical-block codepoint in the tier's descriptions has a line in
     `part_ids.tsv`, or the same strokes as its Unicode equivalent, or an equivalent the
     stroke source has no entry for. With `part_ids.tsv` emptied, the build stops and
     names one whose equivalent has other strokes. With its lines in place, the piece
     that 能 and 脑 share is `char:月` and not `char:肉`. No one-off piece has the glyph
     of a tracked part.
   - No piece's strokes inside a character differ in number from the piece's own, unless a
     curation line allows it.
   - Two characters never have the same slots filled with the same pieces; 我 and 找, which
     the stroke source describes alike, are told apart by a curation line.
   - Every ready character has passed the stroke check or has a line in `strokes.tsv`. Every
     centre line lies inside its outline. 肠, which the first source orders wrongly, either
     uses the corrected order or has a `strokes` gap. Where a corrected order is used, each
     stroke's `part_path` is unchanged.
   - Every stroke has a `kind` and a `turns` value; disagreements with the checking source
     are listed.
5. **Words.** Every word resolves to characters and exactly one reading. 你好 reads
   `ni3 hao3`.
6. **Concepts.** Every syllabus word has a primary concept or a `concept` gap. Every
   automatically accepted meaning names at least two agreeing sources in its `basis`.
   `build` leaves the registries untouched, and every code it uses is active there. With
   one grammar point's row taken out of `registry/patterns.tsv`, `build` stops and names
   the point. `registry sync` then adds a row for it, and run a second time adds nothing.
7. **Pictures.** Every asset has licence, attribution and a full hash that matches its file.
   Its `asset_id` is the first 16 hex digits of the hash over its owner, its role and its
   file, and its file is stored under that ID. No approved picture's `sha256` belongs to
   two concepts, and `review pictures` refuses the approval that would make it so. The
   page offers "no picture will do" only for a concept every one of whose words a pattern
   uses.
   Every generated picture has model, prompt and seed. The report gives the share of
   picturable tier-1 concepts with at least one picture. Every `origin_form` asset
   belongs to a character whose formation is `picture` and checked, names its script,
   and has an approving line in `origins.tsv`. No character has more than two, and a
   character with none is still ready. The report gives the number of picture characters
   with and without earlier forms, lists the sound parts that have no word of their
   own, each with the number of characters it serves, and lists the pairs of built words
   whose first meaning is one concept, which file 07 does not ask to be said from their
   shared picture. `flags` queues a mark on a
   character's strokes for `review strokes`, and one on an earlier form for `review
   origins`. Reading the same export twice adds nothing the second time. A line whose
   item has since been decided on is `resolved`, stays in the file, and is not shown
   first again. A mark on a picture that is no longer approved gets its line as
   `resolved` from the start. After a rebuild that changed every asset ID, a mark on a picture still
   finds its row in `pictures.tsv`, by `source` and `source_ref`.
8. **Closeness and hierarchy.** Every `near` edge is at or above the floor, and is among
   the `near_k` closest of at least one of its two concepts. `near(concept, k)` never
   returns more than `k`, and for `k` up to `near_k` it returns the concept's own
   closest. Concepts with none are listed. Every `hierarchy` concept has no
   asset and null `ready`.
9. **Readiness, emit and check.**
   - `ready = 1` exactly when a node or phrase has no `gap` row, for every kind readiness
     applies to.
   - Every word that is not ready has a row saying why, its own or `blocked` with `via`.
   - Every ID is well-formed under file 00.
   - `meta.redistributable` is 0 unless `licences.toml` approves the exact source set.
   - Two builds from the same inputs, reusing the same kept clips and generated pictures,
     have the same `content_version`. Replacing one clip changes it.
   - Each stage runs alone, from the output of the stages before it and the curation
     files named for it in 4.1. `build.json` names the tone-change tool with its version
     and says whether the checks passed, and the inputs hash changes when the pipeline's
     dependency lock does.
   - `report` prints the two launch counts against their minimums. `install` puts a build
     below either in place only with `--partial`, and never one whose checks failed.
   - `install` refuses while the app holds `run.lock`, and changes nothing. The app,
     started while `install` holds it, opens nothing until the install has finished. A
     process that was killed leaves the lock free. Killed between its
     two renames it leaves no `content/`, and the next `install`, or the next start of
     the app, renames `content.old/` back. Killed while copying, it leaves `content/`
     untouched, and the next `install` deletes the leftover `content.new/`. At no moment
     does `content/` hold part of one build and part of another.
10. **Rust read side.**
    - For every node in tier 1, `prerequisites` returns exactly the nodes it needs under
      file 00 section 3, through all five edges, each after its own prerequisites, in the
      order defined in 3.2.
    - For 你好 the result is 你, 好, 亻, 女, 子, 人, `sound:ni2` and `sound:hao3`. It does not
      contain 尔, which `pieces(char:你)` returns.
    - `dependents(char:人)` includes `comp:亻` and every character built from it.
    - `parts` returns, for each part, the hint in force in that character: for 月 in 脑 the
      meaning of 脑's radical, and for 月 in 明 what `hint` returns for 月. A link marked
      `none` returns no hint. Every `hints.tsv` row that names a host names a real
      `built_from` link of that host.
    - `pinyin` writes 哪儿 as one syllable, `nǎr`, and 你好 with two third tones.
    - `phrase` returns `spoken_reading` and `spoken_alt` with the phrase's words. Each
      item comes with its place and the place of its first syllable among the syllables
      as said, both counted from 0: in 你好吗, 吗 is item 1 and its syllable is at place 2.
    - `contrasts(word:吗:ma5)` returns 你好吗？ as the phrase that has the word, 1 as the
      word's place in it, and 你好。 as the phrase without it. A pair one of whose phrases
      is not ready is not returned.
    - `asset` returns an asset's owner, role, source and source reference, and nothing
      for an ID the build does not have. `credits` lists every source in `meta.licences`,
      and every attribution of an approved picture or earlier form once.
    - `hinted_by` returns exactly the characters and parts whose `hint` is the concept:
      those with it as a hint of their own, and those whose one-character word has it as
      its first meaning. It does not return a reduced part that has only its full
      character's hint: for the concept of 人 it returns `char:人` and not 亻. `words_for` gives each word the rank the
      concept has among its meanings.
    - `replaced_by` returns the replacement of a retired concept whose registry row
      names one, followed to a code that is still active, and nothing for any other ID.
    - `voices` returns every voice in the build, with what it supplies and its coverage.
      `frames(sound:ma5)` returns that sound's frames in the order of their carriers'
      tones, each with its carrier and its clips. `frames(sound:hao3)` returns nothing.
    - The relation has no cycle.
    - `hint` and `parts` return no hint whose concept has no approved picture. Removing a
      hint's last picture file makes both stop returning it for that run.
    - `clips_hash` returns the value in `meta`. A build that corrects one clip's spans
      and changes no sound gives another value. A character split by a forced line into
      two pieces, one of them a single stroke, has `fully_parted` 1 and `buildable` 0,
      and tracks no `assemble`. A build that changes one picture and no
      clip keeps it. Approving one more clip changes it, and so does retiring a voice.
    - Removing a phrase's last careful clip file makes `phrases_for` stop returning it and
      lowers its pattern's count of ready phrases for that run. Removing its natural clip
      alone does neither.
11. **Sounds, patterns and phrases.**
    - Every syllable of every built word, as actually said, has a `sound` node and a
      `said_with` edge. 你好 points at `sound:ni2` and `sound:hao3`, and the first edge
      records `ni3`. On every word, `spoken_reading` equals the syllables its edges point at.
    - Every word or phrase on which the tone-change rules and the cross-check differ has a
      `tones` gap or a line in `tone_changes.tsv`.
    - The tone-change function turns `na3 r5 you3` into `nar2 you3`, and
      `yi1 dian3 r5 shui3` into `yi4 dianr2 shui3`. It leaves 一 in its first tone as the
      last syllable of 星期一, and gives it a second tone in 一个 and a fourth where it
      stands as a word of its own before a measure word in another tone. On a word or phrase with the `r`
      ending, `reading` still lists the `r` apart.
    - A `split` line for an overlaid character is applied. Every `lookalike` pair is two
      built characters or parts; 他 and 她 are a pair.
    - Every accepted phrase consists only of built words, and no alternative split of it
      crosses a boundary of its longest-match split. 你好吗 is accepted, as 你好 and 吗, and
      linked to its pattern.
    - An accepted phrase that holds 过 has a pick for it, and its item is the word the
      pick names. A phrase on which the two readers disagree is rejected. A pattern whose
      statement names 过 uses the one of the two words that its part of speech picks, or
      neither, and is then listed in the report.
    - Every `contrast` pair is a phrase and the same phrase with one item left out. The
      row names the phrase that has the word and the item's place in it. A partner made
      by leaving a word out names what attests it, has no pattern and has a clip gap
      until file 05 has voiced it. 你好。 is the partner of 你好吗？.
    - Where both are built, `close_sounds(sound:zha4)` includes `sound:jia4`, and
      `close_sounds(sound:lu4)` includes `sound:lv4`. No close sound is a sound that is
      not built.
    - The `review pictures` page names each concept in English and contains no Mandarin.
    - Every ready pattern has at least one ready phrase. Thin patterns are listed in the
      report with their counts. The report gives the number of patterns that can be
      shown, that can be asked on a contrast of their own, and that can become known. A
      ready pattern with one ready phrase and no contrast partner is in the first count
      only. The report lists every grammar word none of whose patterns is ready, marking
      those that no ready phrase contains, every
      word left with a `pattern` gap by a concept marked unpicturable, every accepted
      phrase that holds a word with more than one meaning linked, and every concept whose
      picture, shown alone, could be asking for two or more answers.
    - Every hint row that names a concept names at least two agreeing sources or a
      reviewer. A row that says `none` names the radical index it rests on, or a reviewer.
      Every shape-only piece is listed in the report. No grammar word is ready without a
      pattern that uses it.

## 9. Carried forward

- Grammar words (的, 了, 吗) are taught through patterns, phrases and contrasts. File 07,
  now written, defines how a contrast and a picture strip are presented (its section
  4.10). It records, as its largest open risk, that pictures cannot say what a pattern's
  word does.
- How much of tier 1 can be taught before a Mandarin speaker is involved depends on how
  often the sources agree. The first build's report gives that number.
- A building block is structure, not a lesson. File 02 settles how it is handled: a piece
  with no sound and no meaning is introduced inside the character that contains it and is
  never asked on its own. File 07 presents it, with a mark that says it is shape only.
- Stroke order matters. This file supplies it, as `stroke.idx` and the direction of each
  centre line. File 03 scores it, and file 07 introduces and corrects it.
- A part's sound can only be used as a hint if the learner has some way to know it. A
  building block has no clip unless `words.tsv` adds its word. File 07 says when that is
  worth doing: when the part carries the sound in three or more characters of the tier.
  The report lists such parts (section 4.3).
- File 07 introduces a picture character through its earlier forms, which this file now
  fetches, has the learner look through, and stores as `origin_form` assets (section
  4.6). It draws every studied character from this file's stroke outlines, and animates
  stroke order along the centre lines.
- The official syllabus asks for no handwriting at level 1 and 100 characters at level 2.
  This program weights handwriting earlier than that; `hsk_write` is stored for reference,
  and files 02 and 07 decide the actual order.
- Before any distribution, the licence mix in section 2 needs a proper review.
- File 05, now written, keeps the clips it makes in a store outside the build and reuses
  them on a rebuild, so the content version changes only when a clip really changes.
- File 06, now written, accepts `spoken_reading` and `spoken_alt` and nothing else, and has
  revised the lists of close sounds (section 4.8).
- **File 00**: an asset's ID is made from its owner, its role and its file, and `install`
  swaps a whole folder under the lock file `run.lock`; file 00 section 8 says the same of
  the app's side. The 500 rows of the word list make 498 words.
- **File 02**:
  - a mark made in a lesson carries its own `event_id` and what it was made on, which
    `asset` returns; `flags` relies on both;
  - a word being shown puts only its first meaning in front of the learner (section 4.5);
  - a retired concept that names a replacement can be followed with `replaced_by`. What
    is carried over is file 02's to say;
  - a character with the `host` gap, 留 in tier 1, is not ready. It is never brought,
    and no check can be put through a word or character that holds it, since there is
    none;
  - a grammar word can be ready while none of its patterns is. Where no other ready
    phrase contains it either, `phrases_for` returns nothing for it, and file 02 holds
    it back.
- **File 05**: a clip's ID in its store follows the rule of `asset_id`, with the role
  `clip`. A contrast partner made by leaving a word out is a phrase and needs its clips.
  A phrase with the `r` ending before a third tone now has the right spoken reading.
- **File 07**:
  - `contrasts` says which phrase has the word and where; `phrase` gives each item's
    place and the place of its first syllable; the gap of a phrase is the first marked
    item of the word asked for;
  - a strip shows each word by its first meaning, and which sense a phrase uses is not
    recorded (section 4.9);
  - `hinted_by` and `words_for` give every answer that a picture shown alone could be
    asking for, so that a piece asked through its hint is kept to one answer;
  - the credits page is built from `credits`;
  - a contrast partner may be a phrase with no pattern.

## 10. Change log

**Revision 2**, after an outside review of the first draft.

- Tier 1 words are exactly the 500 syllabus words. Building blocks no longer get a word,
  clip and picture automatically; a block word enters only through `words.tsv`.
- Decomposition stops by structure (no description, single piece, overlaid) and curation,
  not by the unaudited formation field. Building blocks never add nodes. One-stroke pieces
  are never parts.
- `form_of` targets join the build. Traditional forms are data only; no `variant_of` edges
  in tier 1.
- Readiness is written out per kind, blockage is recorded as `gap` rows with `via`, loose
  strokes are not a gap, and a missing media file is handled at run time.
- `node.origin`, `comp.writable`, `stroke.length`, `char.traditional`, `asset.sha256`,
  `asset.detail` and `gap.via` added. `domain.label_en` became `domain.name`.
- Winning sources named for character readings, radical and stroke count. Sound match
  defined, including for reduced-form parts.
- Concept codes are issued only on a saved decision or by `registry sync`; codes can be
  retired. `words.tsv`, `hierarchy_stop.tsv`, `config.toml` and `curation/generated/` added.
- Hierarchy ancestors and the closeness floor defined.
- `content_version` is a hash of the inputs; build time moved out of the database; builds
  are compared by content digest.
- `meta.redistributable` now depends on a recorded review. `--exclude-licence` became
  `--exclude-source`.
- The part-ID rule now says it concerns duplicate codepoints of one shape only.
- Stroke box corners stated; no clamping.
- Acceptance checks 3, 4, 5, 8, 9 and 10 rewritten to match the build rules.
- Reference strokes documented as the basis for handwriting analysis.

**Revision 3**, after the design rounds for file 02.

- The curator is the learner. Meanings, formations and phrases are accepted automatically
  only where independent sources agree; the learner's review is limited to picture clarity,
  on a page with no words. Review pages that show English are for a Mandarin speaker.
- An unverified formation is no longer a gap. The character is taught by structure alone.
- `sound` nodes, the `said_with` edge and `spoken_as` added (4.8).
- `pattern` nodes are built from the syllabus grammar points. Phrases, phrase items and
  contrasts added as material (4.9). The `scene` gap is gone; grammar words are taught
  through patterns.
- `asset.node_id` became `asset.owner_id`, since clips may belong to phrases.
- The syllabus parsing rule for compound level labels and sense numbers added.

**Revision 4**, corrections after two outside reviews of files 00 to 02.

- `prerequisites` and `dependents` follow all five edges that file 00 names as what a node
  needs, including `said_with`, `uses` and `form_of`. Before, they followed two.
- A `said_with` edge points at the sound actually said. `spoken_as` became `cited_as`, which
  holds the dictionary syllable.
- Tone changes are computed in one place, the `link` stage, for words and phrases, with
  stated rules, an exceptions file and a cross-check. `spoken_reading` is no longer filled by
  file 05. A `tones` gap added.
- Phrases have rows in `gap` (`gap.node_id` became `owner_id`), and the run-time check for
  missing media covers them and the patterns that count them.
- A curation `split` line overrides the overlay rule.
- `content_version` is the short form of the content digest, so it changes whenever a clip
  or picture does. The hash of the inputs is recorded separately.
- `word.bound` has a source. The syllable split and the lists of easily confused consonants
  and endings are written out, in `phonology.toml`.
- `lookalike` table and `lookalikes` call added.

**Revision 5**, after the fifth round of questions.

- A pattern is ready with one ready phrase. One with fewer than three is thin: taught,
  listed in the report, and not counted as known through a single phrase.
- The picture review names each concept in English, so the learner can reject a clear
  picture of the wrong thing. It shows no Mandarin. A concept English cannot name well
  enough is marked `refer`. Marks made in lessons come back through `flags`.
- Pieces are checked for a meaning before being left as shape only: `resolve hints`, under
  the same two-source rule, with its results in `hints.tsv`. The `hint` column left
  `components.tsv`. The report ranks shape-only pieces by use.
- A grammar word needs a pattern that uses it; a contrast alone is not enough. Which skills
  a grammar word has, and which pieces can be asked on their own, are stated in 4.7.

**Revision 6**, after the research for file 03.

- The stroke data is checked against two other sources, because handwriting is judged
  strictly on stroke order and the first source has known faults. `animcjk` added as a
  source and cnchar as a check; `resolve strokes`, `review strokes` and `strokes.tsv` added;
  the `strokes` gap now also covers an unsettled disagreement.
- `stroke.kind` and `stroke.turns` added, computed from the centre line.

**Revision 7**, after the measurement and research for file 04.

- The splitting rule is corrected. Its test for "a character with stroke data" never
  separated anything on the real data. A piece is now a tracked part only when it is a
  syllabus character or at least two syllabus characters share it. Any other is a one-off
  piece: no node, a row in the new `piece` table, used only with its character.
- A named piece whose strokes are fused or cut short inside a character is not treated as
  that piece.
- `char` or `comp` for a building block is decided by the character frequency list.
- A `form_of` edge is built only to a syllabus character, so a squeezed form no longer
  brings in an obscure full character. `comp.full_form` keeps the link as data.
- `char.slots`, and the calls `pieces`, `slots` and `pinyin`, added. Lookalikes now cover
  parts and stroke counts that differ by one.
- Tier 1 has 372 syllabus characters, not 371.
- Spellings are held back at the UI boundary under file 04's rule. The list of misleading
  spellings joins `phonology.toml`.
- The shared example: 尔 is a one-off piece of 你, not a node.

**Revision 8**, after a consistency audit of files 00 to 04.

- Phrase condition 2 refuses only splits whose boundaries cross. As first written it
  refused 你好吗, because 你 and 好 are also words.
- A word named by a pattern is no longer made a grammar word. Particles are, and so is a
  word a pattern uses whose concept the learner marks unpicturable. A word no pattern uses
  cannot be marked that way and keeps a `picture` gap.
- Sense matching uses any of the dictionary's glosses, cleaned, not the first alone.
- Readiness is inherited along all five links, `form_of` and `uses` included.
- One node per shape: both kinds of 阝, and 月 as flesh, are single nodes, with the
  differing meaning on the edge (`edge.hint`).
- `？` in a structure description is never a piece.
- The `r` ending joins the syllable before it. `spoken_alt` holds other correct sayings of
  a run of third tones, and 一 and 不 look through a neutral tone to the tone beneath.
- A squeezed form whose full character is in the tier is not asked on its own.
- Calls added: `narrower`, `domains_of`, `concepts_in`, `full_form`, `squeezed_forms`,
  `tiers`.

**Revision 9**, after the follow-up check on that audit (points C1 to C8).

- The hint a part carries inside one character, added in revision 8, could not be curated
  or read. `hints.tsv` gains `host` and `path`; the order in which a link's hint is settled
  is written out, with `none` for a piece that hints at nothing there; and `parts` returns
  the hint in force for each part.
- `pinyin` writes a syllable with the `r` ending joined, `nǎr`, so that a word's written
  form matches the written form of its sound.
- `phrase` returns how the phrase is said, for the speech scorer. A phrase's readings are
  never sent to the UI.

Further corrections in the same revision, from an independent read of those fixes:

- Whether a link takes its host's radical meaning is decided by comparing radicals, not
  meanings. A `none` row written by the resolver names the radical index as its basis,
  and acceptance check 11 allows for it.
- `spoken_reading` differs from `reading` for a word with the `r` ending, and its row now
  says so.
- `hint` gives a character's word meaning first and its own hint otherwise, as file 00
  says. Hint rows are made for every `comp` and for characters without a word of their
  own. What a link falls back on is called the piece's general hint, since a character
  with a word has no hint row of its own.
- `edge.ord` also orders `said_with`. The needs relation is said to be the one way of
  asking what a node needs; the spread of evidence is named as a separate walk.
- A squeezed form whose full character is in the tier tracks no `read`.
- `comp.full_form` can hold two characters, for a shape that stands for two.
- Lookalike pairs may be parts. The sentence on inherited gaps no longer calls a word's
  wait on its picture one of the five links.

**Revision 10**, after file 05.

- A word or phrase needs a clip at the careful pace, the one an introduction uses. A
  neutral-tone sound needs a frame, not a clip said alone. A one-syllable word said in the
  neutral tone needs no clip of its own.
- The `voice` table and the clip fields of `asset.detail` are listed; file 05 defines
  them. Calls `voices` and `frames` added.
- Sources added for recorded syllables, recorded words and the speech models. The models
  that only check clips are named among the cross-checks. `clips.tsv` and `voices.toml`
  listed.
- A build never generates speech. Clips are made beforehand and kept in a store whose
  approved clips are part of the inputs hash.
- The syllables a clip says are kept back at the UI boundary like any spelling, and no
  file path is sent to the UI. Losing a media file at run time raises a gap only when it
  was the last one an introduction could use.
- After a second independent read, of files 00 to 05 together: the inputs hash takes the
  store's hash of its approved clips, not its index, which changes whenever a clip is
  checked again. The read side's acceptance checks cover `voices` and `frames`. The image
  model's test is named as hands-on test 4. A clip counts towards readiness only when its
  voice is active, since a build leaves a retired voice out.

**Revision 11**, after file 06.

- The lists of close sounds gain the three pairs of consonants made in different places
  of the mouth, compared across a table of matching rests, and the vowel pair `u` and `ü`.
  The research for file 06 found them the commonest confusions of English-speaking
  beginners. `close_sounds` returns them.
- File 06 accepts `spoken_reading` and `spoken_alt`, and no other saying.
- The models the speech service loads are pinned in the lock file, like the models that
  check clips.
- After an outside audit of files 05 and 06
  ([05-06-consistency-check.md](archived-checks/05-06-consistency-check.md)): `curation/flags.tsv` holds
  the pictures and clips flagged in lessons until someone decides on them, so that a flag
  can wait without the item losing its approval. A character or part is asked on its own
  through a hint only when that hint's concept has an approved picture; without one there
  was nothing for the question to show.
- After that audit's follow-up points: `hint` and `parts` themselves hold back a hint
  with no picture, at build time and when its file is missing at run time. The rule had
  been put on the questions only, so a lesson could still be handed such a hint to show
  and be charged for it. The build writes `clips_hash` into `meta`, a hash over the clips
  it contains, and the graph returns it, for file 06's proof. It is in the content and
  not only beside it, because the installed app holds no `build.json`.

**Revision 12**, after file 07.

- A new source, `commons-acc`: drawings of the earlier forms of picture characters, from
  Wikimedia Commons. The `origin_form` role of an asset, reserved until now, holds them.
  The learner looks through them on a new page, `review origins`, and the decisions are
  kept in `curation/origins.tsv`. An earlier form never makes a gap. The assumption that
  such forms were openly available had not been researched; it now has a source, and a
  licence to confirm at fetch.
- `flags.tsv` and `flags` also take a mark on a character's strokes and on an earlier
  form. File 03 already relied on a learner being able to mark wrong stroke data, and
  nothing carried it.
- The report lists sound parts that have no word of their own, with the number of
  characters each serves. File 07 says a word is worth adding for one that serves
  `sound_hint_min` or more, which starts at three.
- Section 9 records what file 07 settled.
- After two independent reads of file 07's first draft: `review origins` no longer shows
  the modern character, so that it puts no character beside its meaning before the
  lesson does; a phrase's text keeps its closing punctuation, which file 07's contrasts
  show; the `assets` stage collects earlier forms as well as pictures; the report lists
  pairs of words that share a first meaning; the rule that keeps readings from the UI is
  said to govern what is shown, since node IDs cross as keys.

**Revision 13**, after the second outside check of files 01 to 07
([01-07-consistency-check.md](01-07-consistency-check.md)), and a last read of file 07's
rework. Each point was checked against this file, the archived syllabus list and Unicode
18.0 before anything was changed.

- **The `r` ending is joined before the tone rules run**, as the second step of the one
  function that makes a spoken reading. 哪儿有 now comes out as `nar2 you3`. Before, the
  dictionary's separate `r5` stood between the two third tones and nothing changed.
- **Syllabus readings are matched in a normal form**, with the `r` ending joined, and
  then with 一 and 不 as said, because the list prints `nǎr`, `yìdiǎnr` and `búyào` where
  the dictionary has `na3 r5`, `yi1 dian3 r5` and `bu4 yao4`. As first written, 18 rows
  would have needed a hand line each: the 11 with the `r` ending and the 9 that print 一
  or 不 as said, two rows being in both.
- **The 500 rows of the word list make 498 words.** 点 and 花 each stand on two rows told
  apart by a sense number, with one reading, and a word's ID has no room for one. "Exactly
  500 words" was wrong.
- **Phrases.**
  - Where two built words are written alike, as the verb and the particle 过 are, the
    phrase's item names one of them, chosen where two tools agree and recorded in
    `picks`. Otherwise the phrase is not accepted.
  - A strip shows a word by its first meaning. Which sense a phrase uses is not
    recorded, and that is named as a limit with a test.
  - A contrast partner is made by leaving the pattern's word out, and is accepted only
    where a source attests what is left. It may have no pattern. `contrast` says which
    phrase has the word and where, and `phrase_item` says how an occurrence is named.
- **Patterns.** `ready` promises that a pattern can be shown. Whether it can be asked on
  a contrast of its own, and whether it can become known, are counted apart, and the
  report lists the grammar words none of whose patterns is ready.
- **Parts.**
  - A radical-block codepoint is given an ordinary one only by a line in the new
    `part_ids.tsv`, or where the strokes agree. Unicode's table pairs the 月-shaped ⺼
    with 肉, and ⺈ and ⺍ with 刀 and 小, so taking it as it stood would have merged
    shapes or lost a piece. The outside check named ⻊, ⺮ and ⻖ as the cases. In Unicode
    18.0 those three are paired with shapes of their own.
  - A shape that is the squeezed form of two characters, as 阝 is, gets no `form_of`
    edge, so no character waits for both.
  - A character that nothing in the tier brings, which is 留 alone, has a new gap,
    `host`, and is not ready.
- **Closeness.** A `near` pair is kept when either concept keeps it, so a concept may
  have more than `near_k` links. Acceptance check 8 said none could.
- **Media.** An asset's ID is made from its owner, its role and its file, so the same
  bytes can serve two owners. One drawing may stand for one concept only. A concept is
  marked unpicturable only where a pattern uses every word that means it first.
- **Flags.** A line carries its mark's `event_id` and is never removed, so a flag that
  was dealt with does not return when the same marks are read again. A picture is found
  by its source's own reference, which a rebuild does not change. The kind `origin` is
  now `origin_form`, the asset's role.
- **The pipeline.** Each stage's curation inputs are named: `select` and `link` read
  curation, and the gaps that rest on media are written after the assets are collected.
  The inputs hash covers the dependency lock, and `build.json` names the cross-check
  tool. Two launch minimums say when a build is enough to study from. `install` swaps a
  whole folder under a lock, so the app never finds content half-replaced.
- **The read side.** New calls: `asset`, `credits`, `hinted_by` and `replaced_by`, with a
  `replaced` table that gives the registry's `replaced_by` column its first reader.
  `words_for` gives each word's rank for the concept. Only a word's first meaning is
  shown, and that is now said.
- After an independent read of this revision:
  - `phrases_for` returns nothing for a grammar word only where no ready phrase contains
    it at all. The text had said it did so whenever none of the word's patterns was
    ready, which is not what the call returns.
  - `install` holds `run.lock` while it works, so the app cannot start under it, and the
    lock is one that a killed process does not leave behind.
  - The stages' inputs are complete: `select` no longer claims the building blocks,
    section 4.9 belongs to `link`, and `licences.toml` is read by `emit` and is in the
    inputs hash. `flags.tsv`, which no stage reads, is out of that hash.
  - A line in `components.tsv` can name both characters of a shape that is the squeezed
    form of two. `hinted_by` also returns a character whose word has the concept as its
    first meaning. A one-off piece's `glyph` is stored after the part-ID rule.
  - 一 keeps its first tone as the last syllable of a longer word or of the phrase, not
    wherever it "ends a word": standing alone before a measure word it changes.
  - A particle's unpicturable mark is `link`'s own and needs no line in `pictures.tsv`.
  - `lookalike_max` has a starting value. An earlier form is found by its character and
    its source's reference. Three leftover counts of 500 words are corrected.
- After a further outside review: `char.buildable` holds the one rule of buildability,
  which `fully_parted` alone did not; a contrast partner made by leaving a word out must
  segment into exactly the words that were left; `clips_hash` covers what a scorer reads
  of a clip, its spans included, and not only its sound; `hinted_by` leaves out a
  reduced part that has only its full character's hint; the lock file says who holds
  it.
- Consolidation, 5 December 2026: every registry now names who adds its rows. Pattern
  codes come from `registry sync`, phrase codes from `resolve phrases`, and a code for
  a part Unicode does not encode is added by hand with its curation line. The rule for
  concept codes no longer says "only when a decision is saved" beside `registry sync`.
- Consolidation, 5 December 2026: a first install and a first install cut short are
  covered (3.1, section 6).
