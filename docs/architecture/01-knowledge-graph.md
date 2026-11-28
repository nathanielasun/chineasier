# 01 Knowledge graph and content pipeline

Shared names (node kinds, IDs, edges, skills, storage) come from
[00-contracts.md](00-contracts.md). This file defines what is built from which dataset, how it
is stored, and how the rest of the program reads it.

Decisions taken for this module:

| Topic | Decision |
|---|---|
| Intended use | Personal, with options kept open: every picture and every data row records its source and licence so a source can be removed later. |
| First slice | The current HSK syllabus levels 1 and 2 (500 words, 371 characters) plus the simpler characters and parts those characters are built from. Called tier 1. |
| Picture gaps | Emoji-style drawings, photos and locally generated images may all fill gaps. Every picture is reviewed before use. |
| Writing as evidence | Stroke and writing analysis feeds confidence, so reference strokes carry what part-level and stroke-level analysis needs. |
| Who curates | The curator is also the learner. They judge only what needs no Mandarin: whether a picture is clear and a clip is clean. Meanings, formations and phrases come from authoritative sources with automatic cross-checks, or wait for a Mandarin speaker. |
| Sounds | Each spoken syllable with its tone is a node, linked from the words said with it. |
| Patterns and phrases | Grammar patterns are nodes. Phrases are practice material taken first from the syllabus's own examples. |

## 1. Purpose and boundaries

**Owns**

- Downloading the source datasets once and archiving them with checksums.
- The Python pipeline that turns sources and hand decisions into one content build.
- The schema of `content.db` and the layout of `content/media/`.
- The registries that hold stable IDs, and the curation files that hold hand decisions.
- Sound nodes, grammar pattern nodes, and the phrases that exercise them.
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
| `unihan` | Unihan 18.0 | Character readings, radicals, stroke-count check, traditional forms | Unicode License V3 |
| `ucd` | Unicode Character Database | Mapping from radical-block codepoints to ordinary ones | Unicode License V3 |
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
| `generated` | Local image model | Pictures made on this machine | Own work; model, prompt and seed recorded |
| `curated` | Hand decisions in this repo | Corrections and choices | See 2.3 |

Used only to cross-check, contributing no rows: CHISE IDS (structure, GPL v2 or later).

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
reads these files and `build` never writes them.

| File | Columns | Holds |
|---|---|---|
| `registry/concepts.tsv` | `code`, `anchor`, `label_en`, `status`, `replaced_by` | Concept codes. Rows are never deleted or renumbered. A mistaken code is set to `retired`, optionally naming its replacement. |
| `registry/components.tsv` | `code`, `description`, `status` | Codes for parts Unicode does not encode. Same rules. |
| `registry/patterns.tsv` | `code`, `syllabus_number`, `status` | Codes for grammar patterns. Same rules. |
| `registry/phrases.tsv` | `code`, `source`, `text`, `status` | Codes for phrases. Same rules. |
| `curation/words.tsv` | `written`, `reading`, `gloss_en`, `origin`, `basis` | Words the dictionary lacks, and building-block words deliberately added. |
| `curation/readings.tsv` | `written`, `reading`, `basis` | Which dictionary reading a syllabus word uses when matching fails. |
| `curation/components.tsv` | `piece`, `action`, `form_of`, `hint`, `writable`, `basis` | Parts forced in or out, characters forced whole or split, the character a part is a reduced form of, the concept a part hints at. |
| `curation/formation.tsv` | `char`, `formation`, `roles`, `basis`, `verified_by` | Verified formation type and the role of each part. |
| `curation/senses.tsv` | `word`, `concept`, `rank`, `basis`, `verified_by` | Which concepts each word means, in order. |
| `curation/phrases.tsv` | `phrase`, `decision`, `basis`, `verified_by` | Phrases accepted or rejected, and why. |
| `curation/pictures.tsv` | `concept`, `decision`, `source`, `source_ref`, `rank` | `approve`, `reject`, or `unpicturable` (source columns empty). |
| `curation/hierarchy_stop.tsv` | `anchor` | Over-general ancestors to leave out of the hierarchy. |
| `curation/generated/` | image files plus `index.tsv` (`file`, `model`, `model_version`, `prompt`, `seed`, `settings`) | Generated images, kept because they cannot be fetched again. |
| `config.toml` | | Named parameters, such as `near_k` and `near_floor`. |

All paths are under `pipeline/`. Rows transcribed from a share-alike source go in
`curation/sharealike/` with its own licence note, so the MIT-licensed part of the repo stays
clean.

**Who decides what.** The person curating is the person learning. They cannot yet judge
Mandarin, and a review that shows them English glosses would undo what the lessons do.

| Decision | Made by | `verified_by` |
|---|---|---|
| Is this picture clear? Is this clip clean? | The learner, on a page that shows no words and no glosses | Not recorded; the decision is the row |
| What does this word mean? What formed this character? Is this phrase sound? | A resolver, accepting only where independent sources agree (sections 4.3, 4.5, 4.9) | `auto` |
| The same, where sources do not agree | A Mandarin speaker, on a separate review page that does show English | Their name |
| Anything unresolved | Nobody. The item has a gap and is not taught. | |

A local language model may flag an automatically accepted row as suspect, which sends it
back to unresolved. It never accepts a row and never writes content.

### 2.4 `content.db` schema

Schema version 1. Types are SQLite types. Tables marked † also have a `source_id` column.

**`meta`**: `key`, `value`. Keys: `content_version`, `schema_version`, `pipeline_version`,
`licences`, `redistributable`. No timestamps: the time of a build goes in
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
| `block` | char, comp, word | A building block: present because a syllabus character is built from it, or added on purpose through `words.tsv`. |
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
| `formation` | text | `picture`, `combined_meaning`, `meaning_sound`, `other`, `unknown`. First guess from the stroke source; final value from `formation.tsv`. |
| `formation_checked` | integer | 1 when `formation.tsv` has a row for it. |
| `fully_parted` | integer | 1 when every stroke belongs to a part (section 4.3). |
| `reading` | text | Unihan `kMandarin`, first value, in the notation of file 00. Data only; sound skills live on words. |
| `readings` | JSON | `kMandarin` values, then any further `kHanyuPinyin` values in the order given. |
| `traditional` | JSON | Unihan traditional forms. Data only (section 4.3). |
| `hsk_read`, `hsk_write` | integer or null | Syllabus level at which recognition and handwriting are required. |
| `freq_rank` | integer or null | Rank in SUBTLEX-CH's character list. |

**`comp`** †: `node_id`, `strokes`, `exemplar` (the character its strokes were cut from),
`writable` (1 when its strokes stand cleanly on their own).

**`stroke`** †: reference strokes for characters and parts. This is the reference for all
handwriting analysis.

| Column | Type | Meaning |
|---|---|---|
| `node_id`, `idx` | text, integer; key | Owner and position in stroke order, from 0. |
| `outline` | text | SVG path of the stroke's shape, in 0 to 1 coordinates. |
| `median` | JSON | Centre line as `[[x, y], …]`, listed in the direction the stroke is written. |
| `length` | real | Length of the centre line, in box widths. |
| `part_path` | text or null | The part the stroke belongs to, equal to one `edge.path` of the owner. Null for a loose stroke. |

**`word`** †

| Column | Type | Meaning |
|---|---|---|
| `node_id` | text, key | |
| `written` | text | Simplified form. |
| `reading` | text | Dictionary reading with spaces: `ni3 hao3`. |
| `spoken_reading` | text or null | Reading after tone changes. Filled by the step defined in file 05. |
| `bound` | integer | 1 if not normally said on its own. |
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
| `text` | text | The phrase, simplified. |
| `reading`, `spoken_reading` | text | As for words. |
| `pattern_id` | text or null | The pattern it was written to show. |
| `hsk_level` | integer or null | |
| `source_ref` | text | The source's own identifier for it. |
| `licence`, `attribution` | text | |
| `ready` | integer | 1 when every word in it is ready and it has a clip. |

**`phrase_item`**: `phrase_id`, `ord`, `node_id`, `is_pattern_word`. The words of the phrase
in order, with the pattern's own word marked.

**`contrast`**: `phrase_a`, `phrase_b`, `node_id`. Two phrases that differ only by the named
word, for teaching a grammar word by contrast.

**`edge`** †

| Column | Type | Meaning |
|---|---|---|
| `kind` | text | Edge name from file 00. |
| `from_id`, `to_id` | text | Node IDs. Both must exist in `node`. |
| `ord` | integer or null | Part order for `built_from`, position for `spelled_with`, sense rank for `means`. |
| `path` | text or null | `built_from` only. Position in the structure tree: `0`, `1`, `1.0`. |
| `role` | text or null | `built_from`: `meaning`, `sound`, `picture`, `shape`, `unknown`. `means`: `sense` or `hint`. |
| `sound_match` | text or null | For a `sound` part: `exact`, `syllable`, `rhyme`, `initial`, `none` (section 4.3). |
| `spoken_as` | text or null | `said_with` only. The sound actually said when a tone change applies. |
| `weight` | real or null | `near` only: closeness from 0 to 1. |
| `checked` | integer | 1 when verified by a person. |

Indexed on (`from_id`, `kind`) and (`to_id`, `kind`). A `near` pair is stored once, with the
smaller ID in `from_id`.

**`asset`** †: approved media only.

| Column | Type | Meaning |
|---|---|---|
| `asset_id` | text, key | First 16 hex digits of `sha256`. The build stops if two different files share them. |
| `sha256` | text | Full hash of the stored file. |
| `owner_id` | text | The node or phrase it illustrates or voices. |
| `role` | text | `picture` (on a concept), `clip` (on a word, sound or phrase, file 05), `origin_form` (on a character, reserved). |
| `path` | text | Relative to `content/media/`: `ab/abcdef0123456789.webp`. |
| `media_type` | text | |
| `width`, `height`, `duration_ms` | integer or null | |
| `voice` | text or null | For clips (file 05). |
| `rank` | integer | 0 is the first choice. |
| `source_ref` | text | The source's own identifier for the item. |
| `licence`, `attribution` | text | Shown on a credits screen. |
| `detail` | JSON or null | For a generated image: model, model version, prompt, seed, settings. For a photo: author and source page. |

**`layout`**: `node_id`, `x`, `y`. Reserved for file 08.

**`gap`**: why a node is not ready.

| Column | Type | Meaning |
|---|---|---|
| `node_id` | text | The node that is not ready. |
| `need` | text | `strokes`, `parts`, `concept`, `picture`, `pattern`, `phrases`, `clip`, or `blocked`. |
| `via` | text or null | For `blocked`: the node it is waiting on. |

## 3. Interfaces

### 3.1 Pipeline commands (developer-facing)

Run with `uv run pipeline <command>` from `pipeline/`.

| Command | Does |
|---|---|
| `fetch` | Downloads anything in the lock file not yet archived; verifies checksums. |
| `resolve senses` / `resolve formation` / `resolve phrases` | Automatic. Accepts what independent sources agree on, writes those rows to the curation files with `verified_by = auto`, and adds any registry codes they need. |
| `review pictures` | The learner's page. Shows pictures only, with no words or glosses; saves which are clear. |
| `review senses` / `review formation` / `review phrases` | For a Mandarin speaker only. Shows what the resolvers could not settle, with English. |
| `registry sync` | Adds codes for concepts the current inputs need and the registry lacks (hierarchy ancestors), in a fixed order. |
| `build` | Runs every stage and writes `data/build/content.db`, `media/` and `build.json`. Reads the registry and curation files; never writes them. |
| `report` | Prints counts, gaps, licences and disagreements between sources for the last build. |
| `install` | Copies a build into the app's `content/` folder. |

Other modules add stages through named hooks: `clips` (file 05), `layout` (file 08),
`domains` (file 09). A hook reads the staging data and writes rows to tables this file
defines.

### 3.2 Rust `graph` crate (used by the other crates)

| Call | Returns |
|---|---|
| `open(path)` | A graph, or an error if the file is missing or its schema version is not understood. |
| `content_version()` | The build identifier. |
| `node(id)` | Kind, tier, origin, ready flag and the kind's own fields. |
| `parts(id)` | A character's parts in order, each with path, role and sound match. |
| `wholes(id)` | Characters that contain this character or part. |
| `hint(id)` | The concept a part suggests: its own hint, or failing that the first meaning of its one-character word if one is built. |
| `spelling(word)` / `words_using(char)` | Characters of a word; words written with a character. |
| `meanings(word)` / `words_for(concept)` | Concepts in sense order; words that express a concept. |
| `near(concept, k)` / `kinds(concept)` | Closest concepts with weights; broader concepts. |
| `prerequisites(id)` | Every node reachable through `spelled_with` and `built_from`, ordered as below. |
| `dependents(id)` | Every node that reaches this one the same way. |
| `strokes(id)` | Reference strokes in order. |
| `assets(id, role)` | Approved media in rank order. |
| `gaps(id)` | Why a node is not ready. |
| `sounds(word)` / `words_said_with(sound)` | Sounds of a word in order, with any tone change; words that use a sound. |
| `close_sounds(sound)` | Sounds one step away: same syllable with another tone, or the same rest-of-syllable and tone with an easily confused opening consonant. Computed, not stored. |
| `phrases_for(node)` | Ready phrases that contain a word or show a pattern. |
| `phrase(id)` | A phrase with its words in order. |
| `contrasts(word)` | Phrase pairs that differ only by that word. |
| `tier_nodes(n)` | All nodes in a tier. |

**Order of `prerequisites`.** A node always comes after everything it is built from. Among
nodes with no such relation, the one with the shorter longest chain beneath it comes first,
then the one with fewer strokes, then the smaller ID. This is a total order.

Links are loaded into memory when the graph opens; row details are read on demand.

### 3.3 Commands exposed to the UI

`graph_get_node`, `graph_get_parts`, `graph_get_strokes`, `graph_get_assets`,
`graph_get_neighbourhood` (a node with its links, for the map).

Rule: the Rust core never sends `concept.label_en` to the UI, and sends `word.gloss_en` only
when the word is marked `technical`. `domain.name` is interface text and is sent. The
no-English rule is enforced at this boundary, not left to each screen.

## 4. Internal design

### 4.1 Stages

```
fetch → parse → select → link → curate → assets → emit → check
```

- **parse**: each source into its own staging tables in `data/work/stage.db`, unchanged in
  meaning, normalised in form (NFC, readings in the notation of file 00).
- **select**: tier membership (4.2).
- **link**: nodes and edges (4.3 to 4.5).
- **curate**: applies the curation files; whatever still needs a decision becomes a gap.
- **assets**: collects approved pictures, then runs the hooks.
- **emit**: writes `content.db` and media.
- **check**: the checks in section 8.

Each stage reads only the output of earlier stages and can be rerun alone.

**Same inputs, same build.** `content_version` is the first 12 hex digits of a hash over the
lock file, the registries, the curation files, `config.toml` and the pipeline's version. The
build also computes a **content digest**: a hash over every table written out in a fixed
order (tables by name, rows by key, one fixed text form per value) plus the sorted list of
media hashes. The digest is stored in `build.json`. Two builds are the same when their
digests match; the database file's raw bytes are not compared.

### 4.2 Choosing tier 1

1. **Syllabus words.** The 500 words of levels 1 and 2. Two quirks of the list are handled
   when it is parsed: a level label may be compound (`一级（四级）`), in which case the first
   level is the word's level; and a word may end in a sense number (`本1`), which is removed
   for matching and kept as data. Read naively, the list yields 463 rows instead of 500.
   Each word is matched to exactly one dictionary entry: the one whose reading equals the
   syllabus reading. Other readings of the same written form are not built. A failed match
   is settled by `readings.tsv`; a word the dictionary lacks is supplied by `words.tsv`.
2. **Syllabus characters.** Every character in those words, plus the 371 recognition
   characters. The two sets should be equal; any difference is reported.
3. **Building blocks.** The parts of each syllabus character, found by the rule in 4.3, plus
   the character each reduced-form part is a form of (人 for 亻). Building blocks are form
   only: they get strokes, and a meaning hint if curation gives one. They do not get a word,
   a clip or a picture of their own.
4. **Deliberate additions.** A building-block word enters only through a line in
   `words.tsv`, for example a part whose sound is worth teaching because many characters
   borrow it.
5. **Concepts.** The meanings of built words (`meaning`), the hints of parts (`hint`), and
   the ancestors kept by 4.5 (`hierarchy`).
6. **Sounds.** Every syllable, with its tone, that a built word is said with (4.8).
7. **Patterns.** The 148 grammar points of levels 1 and 2 (4.9).
8. **Phrases.** The example lines of those grammar points that are made up entirely of built
   words (4.9).

Everything selected gets `tier = 1`. Tier 1 therefore has exactly 500 `syllabus` words, plus
only those `block` words that `words.tsv` names, and 148 patterns.

### 4.3 Characters, parts and where decomposition stops

A structure description is a tree: `⿰女子` has two branches; others nest. Decomposition is
decided by structure and by curation. The formation field plays no part in it, because that
field is unaudited.

**A character is not split** when any of these holds:

- It has no structure description, or the description is a single piece.
- Its outermost arrangement is overlaid (`⿻`), where the pieces cross and cannot be written
  or placed as separate chunks. This covers 子 (`⿻了一`) and 小 (`⿻亅八`).
- `components.tsv` marks it `whole`.

**Splitting a syllabus character.** Walk the tree from the top. For each branch:

1. A branch of one stroke is never a part. Its stroke stays loose.
2. A branch that is a character with stroke data becomes a part. If it is not a syllabus
   character it is a building block.
3. A branch that is not a character becomes a part if it is approved: it occurs as a direct
   piece in at least two syllabus characters, or `components.tsv` forces it in. It gets a
   `comp` node, and a `form_of` edge when it is a reduced character (亻 of 人, 氵 of 水).
4. A branch that is an unencoded cluster is opened, and rules 1 to 4 apply to its branches.
5. Anything left is loose strokes of the character.

**Splitting a building block.** A building block is split only into nodes that already exist.
If every piece of it (ignoring one-stroke pieces) is already in the build, the edges are
added; otherwise it stays whole in this tier. Building blocks never add nodes, so
decomposition goes exactly one level below the syllabus and cannot pull in a chain of
obscure characters. The result does not depend on the order characters are processed in.

**Edges and strokes.** Each `built_from` edge records its `path` in the tree. The stroke
source gives, per stroke, a path into the same tree; a stroke's `part_path` is the longest
leading portion of that path that equals one of the character's edge paths, or null.
`fully_parted` is 1 when no stroke is null. A character with loose strokes is taught and
handwritten normally; it is only left out of assembly exercises (file 04).

**Part IDs.** Some parts have two codepoints for the same shape: one in the radical blocks
(U+2E80 to U+2FDF) and one among the ordinary ideographs. The ordinary one is the ID, using
the Unicode mapping between them. This does not merge a reduced form with its full
character: 亻 and 人 are different shapes and stay different nodes, joined by `form_of`.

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

**Coordinates.** Source strokes sit in a box whose upper-left corner is (0, 900) and whose
lower-right corner is (1024, −124), with `y` pointing up. Negative `y` is normal. Conversion
to the form in file 00, applied to every coordinate without clamping:
`x' = x / 1024`, `y' = (900 − y) / 1024`.

**Strokes for parts.** A `comp` takes the strokes that belong to it in one exemplar: the
syllabus character with the smallest codepoint in which all of the part's strokes are
mapped. They are moved and scaled, keeping proportions, to fill the part's own box. A part
whose cut is unusable is marked `writable = 0` in `components.tsv`.

**What this gives handwriting analysis.** For every character: stroke order (`idx`), stroke
direction (order of `median` points), stroke length, and the part each stroke belongs to.
Part membership is what lets one handwritten character produce separate evidence about each
of its parts (file 00, section 5.1). A basic stroke type per stroke (horizontal, hook, dot)
is not in the sources; if file 03 needs it, it is added there as a computed column.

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
   - the dictionary's first gloss matches one of the concept's English names.

   Anything less leaves the word with a `concept` gap until a Mandarin speaker decides on
   the `review senses` page. A word that a pattern `uses`, or that the dictionary marks as a
   particle, gets a local concept marked unpicturable instead.
4. **Codes are issued only when a decision is saved**, by a resolver or a review page as it
   writes `senses.tsv`. `build` issues none and stops if a decision refers to a concept
   without an active code.
5. **Hierarchy.** An ancestor is kept when it is the lowest shared ancestor of at least one
   pair of built concepts and is not in `hierarchy_stop.tsv`. Each concept gets a `kind_of`
   edge to its nearest kept ancestor on each line of descent. Kept ancestors are concept
   nodes with origin `hierarchy`: internal label from the wordnet, no picture, never taught.
   `registry sync` gives them codes.
6. **Closeness.** A concept's vector is the average of the unit word vectors of its built
   words. For each `meaning` concept, the `near_k` closest others at or above `near_floor`
   are kept. Starting values are 8 and 0.40, both in `config.toml`, to be tuned by the
   spot-check in section 7. A concept with no vector, or none close enough, has no `near`
   edges and is listed in the report.

Limit accepted for now: confidence is tracked per word, not per sense. A word's secondary
meanings are linked in the graph but not separately tested.

### 4.6 Pictures

For each concept with origin `meaning` or `hint` that is not marked unpicturable, candidates
are gathered in this order:

1. ARASAAC pictograms, matched by WordNet identifier, then by Chinese keyword.
2. Emoji-style drawings, matched through Chinese keyword annotations.
3. Photos, through the concept's Wikidata item.
4. A locally generated image, made only on request from the review page, in the pictogram
   style, when nothing above fits. The file and its model, prompt and seed are saved under
   `curation/generated/`.

Candidates are tied to their concept by the sources' own identifiers, not by the reviewer.
`review pictures` shows the candidates for one concept side by side with no word and no
gloss. The learner judges only clarity: they approve up to three in rank order and reject
the rest. Several pictures per concept are welcome for the same reason as several voices:
the learner should attach the word to the idea, not to one drawing.

Approved files are copied into media under their hash. Vector files stay vector; others are
converted to WebP with the longer side at most 1024 pixels.

An unpicturable concept is not a failed picture search. Its words are grammar words, and
their meaning is carried by patterns and contrasts (4.9).

### 4.7 Ready

Readiness applies to `char`, `comp`, `word`, `sound`, `pattern`, and picturable concepts with
origin `meaning`. For everything else `ready` is null. Phrases carry their own `ready` flag.

**Own gaps**

| Kind | Gap | Raised when |
|---|---|---|
| `comp` | `strokes` | It has no stroke data at all. |
| `char` | `strokes` | It has no stroke data. |
| `char` | `parts` | Two sources disagree about its structure and no curation line settles it. |
| `word` | `concept` | No meaning has been accepted, by agreement of sources or by a Mandarin speaker. |
| `word` | `pattern` | Its meaning is unpicturable and no pattern uses it and no contrast contains it. |
| `word` | `clip` | It has no approved clip. |
| `sound` | `clip` | It has no approved clip of the syllable said alone. |
| `concept` | `picture` | It is picturable and has no approved picture. |
| `pattern` | `phrases` | It has fewer than three ready phrases. |

Loose strokes are not a gap.

**Inherited gaps.** A node also gets a `blocked` row naming each node it waits on:

- A character waits on each of its parts.
- A word waits on each of its characters, each of its sounds, and its primary concept if
  that concept is picturable.
- A phrase waits on each of its words. A pattern waits on nothing but its phrase count, so a
  grammar word and the pattern that teaches it never wait on each other.

A part's hint concept never blocks anything.

**Rule.** `ready = 1` exactly when the node has no row in `gap`. Because blockage is written
as a row, the gap list alone explains every node that is not ready.

**At run time.** When the graph opens it checks that each asset file exists. A node that has
lost its only picture or only clip gets the matching gap in memory, and the inheritance rule
above is applied again in memory. `node(id).ready` and `gaps(id)` report that result. The
stored flags are not rewritten.

**Which skills apply.** Readiness says a node can be taught at all. These facts say which of
the skills in file 00 apply to it:

| Skill | Applies when |
|---|---|
| `write` on a part | `comp.writable = 1`. Always for characters. |
| `assemble` on a character | `fully_parted = 1` and it has at least two parts. |
| `read` on a character or part | It has its own hint and no one-character word is built for it. |

### 4.8 Sounds

One `sound` node for every syllable-with-tone that appears in the reading of a built word,
and for any further one that appears only in a `spoken_reading`.

- Each is split into opening consonant, rest of syllable and tone, using the fixed inventory
  of Mandarin syllables.
- Each built word gets `said_with` edges in order. Where a tone change applies, `spoken_as`
  names the sound actually said: in 你好 the first edge points at `sound:ni3` and is spoken
  as `sound:ni2`.
- Each sound needs a clip of the syllable said alone (file 05).
- Which sounds are close to which is computed from the three fields, using a fixed list of
  easily confused opening consonants. Nothing is curated.

Sounds give the learner model a way to know which sounds have been met, and to notice that a
learner confuses two tones or two consonants across many words.

### 4.9 Patterns and phrases

**Patterns.** Each of the 148 grammar points of levels 1 and 2 becomes a `pattern` node,
with a code from `registry/patterns.tsv`. A `uses` edge is added to each built word that the
syllabus's statement of the pattern names.

**Phrases.** Each example line of those grammar points is a candidate phrase.
`resolve phrases` accepts it when:

1. it can be split, end to end, into built words, by longest match from the left;
2. every other way of splitting it into built words gives the same words; and
3. an independent word-segmentation tool splits it the same way.

A candidate that fails is recorded as rejected with the reason. Research measured 386
example lines for these levels, of which 333 can be covered by the 500 words; conditions 2
and 3 will remove some of those.

The official examples need no judgement from the curator and each is tied to a named
pattern, which is why they come first. Tatoeba sentences are a later top-up under the same
three conditions, restricted to short sentences written by native speakers, and only after a
Mandarin speaker or a second automatic check has passed them.

**Contrasts.** A pair of accepted phrases whose words differ by exactly one word is stored in
`contrast`. These are how a grammar word is taught: the same phrase with and without it. The
number found for each grammar word is reported; a grammar word with none relies on its
pattern's phrases alone.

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
- **Split.** 好 splits into 女 and 子. Neither is split further: 女 has no structure and 子
  is overlaid. 你 (`⿰亻尔`) splits into the part 亻, approved because it also occurs in 他,
  and the character 尔, a building block. 亻 brings in `char:人` through `form_of`. Whether
  尔 is itself split depends on whether all its pieces are already nodes; the report says.
  尔 gets no word, clip or picture.
- **Link.** `char:好` gets `layout ⿰`, `fully_parted 1`, and two `built_from` edges: to
  `char:女` (`ord 0`, `path 0`) and to `char:子` (`ord 1`, `path 1`). Its six strokes get
  `part_path` 0, 0, 0, 1, 1, 1. `comp:亻` gets strokes cut from its exemplar.
- **Resolve.** If the second source agrees that 好 is a combined-meaning character,
  `resolve formation` records it and sets both roles to `meaning`; otherwise 好 is taught by
  structure alone. 女 and 子 each need a meaning for the roles to be shown: through their
  own word if the syllabus lists one, otherwise through a hint line in `components.tsv`.
  `resolve senses` accepts "good" for `word:好:hao3` if two sources agree, for example the
  wordnet and a pictogram keyed to 好, and adds its code to the registry.
- **Sounds.** `sound:ni3` and `sound:hao3` are built. `word:你好:ni3hao3` is said with both,
  the first spoken as `sound:ni2`.
- **Pattern and phrase.** The grammar point for questions with 吗 becomes a pattern that
  `uses` `word:吗:ma5`. Its example 你好吗 splits one way only, into 你好 and 吗, and is
  accepted. With 你好 it forms a contrast on 吗.
- **Pictures.** The concept "good" finds a pictogram through its WordNet identifier. The
  learner sees the picture with no word beside it, judges it clear, and approves it. It is
  stored with its licence, attribution and full hash.
- **Ready.** `char:好` is ready once 女 and 子 are.
  `word:你好:ni3hao3` has a `clip` gap until file 05's step has produced its audio, and a
  `blocked` row for any of its characters still waiting.
- **Read side.** `prerequisites(word:你好:ni3hao3)` contains 你, 好, 亻, 尔, 女 and 子, each
  after everything it is built from, with no one-stroke node and no word in the list.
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
| A syllabus word matches no dictionary reading | Reported; settled by a line in `readings.tsv`. |
| A syllabus word is not in the dictionary | Reported; supplied by a line in `words.tsv`. |
| A character has no stroke data | `strokes` gap. A piece with no stroke data cannot become a part and stays as loose strokes. |
| Two sources disagree on a character's structure | `parts` gap until a line in `components.tsv` settles it. |
| A stroke is mapped to no part | Loose stroke; `fully_parted = 0`. Not a gap. |
| A decision refers to a concept with no active code | `build` stops and names it. |
| A concept has no acceptable picture | `picture` gap on the concept; its words are blocked. |
| Sources do not agree on a word's meaning | `concept` gap. The word waits for a Mandarin speaker. |
| An example phrase can be split in more than one way | Rejected, with the reason recorded. |
| A grammar word has no pattern and no contrast | `pattern` gap on the word. |
| Two different media files share the first 16 hex digits of their hash | `build` stops. |
| The app finds no `content.db`, or one with an unknown schema version | A full-screen message says content must be rebuilt and gives the command. No lesson starts. |
| A media file named in `asset` is missing | The node gets a gap for this run and so do the nodes waiting on it; the miss is logged. |
| A profile refers to a node that the content no longer has | History is kept; the node is hidden from study and from the map. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| The stroke-to-part mapping is complete for syllabus characters | Count loose strokes; view a contact sheet with parts coloured | Map by hand for the failures |
| The structure rule gives sensible parts without help from formation data | Read the full list of splits for tier 1 | Add `whole` or forced-split lines in `components.tsv` |
| Bound parts can be cut cleanly from an exemplar | Render every cut part | Mark the part `writable = 0` |
| Building-block characters all have stroke data | Count in the report | They stay loose strokes |
| The Unicode mapping from radical-block codepoints gives same-shape ordinary ones | Inspect the mapping for the parts in tier 1 | Curate the few exceptions |
| Most syllabus words match a dictionary reading automatically | Match rate in the report | More lines in `readings.tsv` |
| The second formation source can be downloaded in bulk | Try the published dump | Check by hand on its website, or use Wiktionary's templates |
| ARASAAC allows fetching candidates in bulk | Read its terms at fetch time | Fetch only what the reviewer opens, slowly, and cache |
| The wordnet covers most tier-1 words | Coverage count in the report | More local concepts, created by hand |
| The 3.0 to 3.1 bridge joins concepts to pictograms | Join rate in the report | Match by Chinese keyword only |
| Word vectors give sensible neighbours at the starting floor | Read the neighbours of 50 concepts | Tune `near_floor`, or switch to the sentence model |
| An image model runs acceptably on an M1 with 16 GB | Feasibility test after the architecture is accepted | Drop generation; rely on the other three sources |
| The syllabus mirror matches the official lists | Spot-check 50 rows against the official query system | Correct from the official PDF |
| Two-source agreement settles the meaning of most tier-1 words | Share accepted, in the report | The rest wait for a Mandarin speaker; tier 1 is taught in part until then |
| Two-source agreement is rarely wrong | A Mandarin speaker samples 50 accepted rows | Require three sources, or review all |
| Enough official examples survive the three splitting conditions to give each pattern three phrases | Count per pattern, in the report | Top up from Tatoeba sooner |
| Contrast pairs exist for the common grammar words | Count per word, in the report | Teach from the pattern's phrases alone |
| A segmentation tool with builds for this machine is available offline | Scaffold | Rely on conditions 1 and 2 only |
| Ancient character forms for picture-like characters are openly available | Not yet researched | The picture-to-character morph in file 07 uses the modern strokes only |

## 8. Build steps and acceptance checks

1. **Lock and fetch.** Every source has a checksum; a second `fetch` with the network off
   succeeds.
2. **Parsers.** 9,574 characters in each stroke-source file; dictionary and Unihan counts
   within a small tolerance of the research figures.
3. **Tier selection.**
   - Exactly 500 words have origin `syllabus`, including those with compound level labels
     and sense numbers. Exactly 148 patterns exist.
   - Every word with origin `block` traces to a line in `words.tsv`.
   - All 371 recognition characters are present; the difference between them and the
     characters of the 500 words is reported.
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
5. **Words.** Every word resolves to characters and exactly one reading. 你好 reads
   `ni3 hao3`.
6. **Concepts.** Every syllabus word has a primary concept or a `concept` gap. Every
   automatically accepted meaning names at least two agreeing sources in its `basis`.
   `build` leaves the registry untouched, and every code it uses is active there.
7. **Pictures.** Every asset has licence, attribution and a full hash that matches its file.
   Every generated picture has model, prompt and seed. The report gives the share of
   picturable tier-1 concepts with at least one picture.
8. **Closeness and hierarchy.** Every `near` edge is at or above the floor and no concept
   has more than `near_k`. Concepts with none are listed. Every `hierarchy` concept has no
   asset and null `ready`.
9. **Readiness, emit and check.**
   - `ready = 1` exactly when a node has no `gap` row, for every kind readiness applies to.
   - Every word that is not ready has a row saying why, its own or `blocked` with `via`.
   - Every ID is well-formed under file 00.
   - `meta.redistributable` is 0 unless `licences.toml` approves the exact source set.
   - Two builds from the same inputs have the same `content_version` and content digest.
10. **Rust read side.** For every node in tier 1, `prerequisites` returns exactly the nodes
    reachable through `spelled_with` and `built_from`, each after its own prerequisites, in
    the order defined in 3.2. For 你好 the result includes 你, 好, 亻, 尔, 女 and 子.
11. **Sounds, patterns and phrases.**
    - Every syllable of every built word has a `sound` node and a `said_with` edge. 你好
      points at `sound:ni3` and `sound:hao3`, the first spoken as `sound:ni2`.
    - Every accepted phrase consists only of built words and has exactly one way of being
      split into them. 你好吗 is accepted and linked to its pattern.
    - Every `contrast` pair differs by exactly one word.
    - The `review pictures` page contains no Mandarin and no English text about the concept.

## 9. Carried forward

- Grammar words (的, 了, 吗) are taught through patterns, phrases and contrasts. File 07
  defines how a contrast and a picture strip are presented.
- How much of tier 1 can be taught before a Mandarin speaker is involved depends on how
  often the sources agree. The first build's report gives that number.
- A building block is structure, not a lesson. Whether one is practised alone before the
  character that contains it, or only inside it, is for files 02 and 07.
- A part's sound can only be used as a hint if the learner has some way to know it. A
  building block has no clip unless `words.tsv` adds its word. File 07 decides when that is
  worth doing.
- The official syllabus asks for no handwriting at level 1 and 100 characters at level 2.
  This program weights handwriting earlier than that; `hsk_write` is stored for reference,
  and files 02 and 07 decide the actual order.
- Before any distribution, the licence mix in section 2 needs a proper review.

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
