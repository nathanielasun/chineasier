# 01 Knowledge graph and content pipeline

Shared names (node kinds, IDs, edges, skills, storage) come from
[00-contracts.md](00-contracts.md). This file defines what is built from which dataset, how it
is stored, and how the rest of the program reads it.

Decisions taken for this module:

| Topic | Decision |
|---|---|
| Intended use | Personal, with options kept open: every picture and every data row records its source and licence so a source can be removed later. |
| First slice | The current HSK syllabus levels 1 and 2 (500 words, 371 characters) plus every simpler character and part they are built from. Called tier 1. |
| Picture gaps | Emoji-style drawings, photos and locally generated images may all fill gaps. Every picture is reviewed before use. |

## 1. Purpose and boundaries

**Owns**

- Downloading the source datasets once and archiving them with checksums.
- The Python pipeline that turns sources and hand decisions into one content build.
- The schema of `content.db` and the layout of `content/media/`.
- The registries that issue stable IDs, and the curation files that hold hand decisions.
- The review tools for choosing meanings and pictures.
- The Rust `graph` crate: the only code in the app that reads `content.db`.

**Leaves to others**

- Which voices and clips exist (file 05). This module provides the asset table they go into.
- Map positions (file 08). This module provides the table and the build hook.
- Technical vocabulary sources (file 09). They add nodes through the same schema.
- Teaching order, scheduling and confidence (files 02 and 07). This module supplies the facts
  they order by: structure, frequency, syllabus level, stroke count.
- Scenes for words that cannot be pictured (reserved `pattern` nodes, designed with file 07).

## 2. Data it owns

### 2.1 Sources

| ID | Source | Used for | Licence |
|---|---|---|---|
| `mmah-dict` | Make Me a Hanzi `dictionary.txt` | Decomposition, stroke-to-part mapping, formation type | LGPL v3 or later |
| `mmah-graphics` | Make Me a Hanzi `graphics.txt` | Stroke outlines and centre lines | Arphic Public License |
| `unihan` | Unihan 18.0 | Stroke counts, radicals, readings, traditional variants | Unicode License V3 |
| `chise-ids` | CHISE IDS | Cross-check of decomposition | GPL v2 or later |
| `cedict` | CC-CEDICT | Words, readings, internal English gloss | CC BY-SA 4.0 |
| `hsk` | `ofou/hsk` mirror of the 2025 syllabus | Tier membership, syllabus levels | Repackaging MIT; the official lists state no licence |
| `wordfreq` | `wordfreq` 3.1.1 data | Word frequency | CC BY-SA 4.0 |
| `subtlex` | SUBTLEX-CH | Character frequency; check on word frequency | No formal licence; free for research |
| `cow` | Chinese Open Wordnet 1.1 | Concepts and the kind-of hierarchy | WordNet-style permissive |
| `cili` | CILI mapping files | Bridge between WordNet 3.0 and 3.1 identifiers | To confirm at fetch |
| `fasttext` | fastText `cc.zh.300.vec` | Closeness of meaning | CC BY-SA 3.0 |
| `arasaac` | ARASAAC pictograms | Pictures, first choice | CC BY-NC-SA 4.0 |
| `openmoji`, `noto-emoji` | OpenMoji 17, Noto Emoji | Pictures, emoji-style | CC BY-SA 4.0; Apache 2.0 |
| `cldr` | Unicode CLDR Chinese annotations | Finding emoji by Chinese keyword | Unicode License V3 |
| `wikidata`, `commons` | Wikidata, Wikimedia Commons | Identifiers and photo links; photos | CC0; per file |
| `generated` | Local image model | Pictures made on this machine | Recorded per image with model, prompt and seed |
| `curated` | Hand decisions in this repo | Corrections and choices | See 2.3 |

`pipeline/sources.lock.toml`, kept in git, pins each source: address, version or date,
checksum, licence, and date retrieved. Downloads land in `data/sources/{id}/{version}/` and
are never fetched again unless the lock changes. Several sources degraded or went offline
during research, so the archive is the working copy.

Not used: Wikidata's Chinese labels as vocabulary (they are unreliable as learner words),
Jun Da's character list (research and teaching terms only, dated 2004), cjk-decomp
(unmaintained, numbered intermediate parts), ConceptNet and OpenHowNet (stale or unreachable).

### 2.2 Licence handling

The sources cannot be merged into one redistributable file. The build is for use on this
machine, and it is built so a clean subset can be cut later:

- Every table row that comes from a source carries its `source_id`.
- Every picture carries source, source reference, licence and attribution text.
- `meta.redistributable` is 0 whenever a build contains non-commercial or mixed share-alike
  material. Nothing in the app offers to export `content.db`.
- `build --exclude-licence nc` produces a build without non-commercial material and reports
  which concepts lose their only picture.

### 2.3 Registries and curation files (kept in git)

Tab-separated text, one decision per line, so changes read clearly in a diff.

| File | Holds |
|---|---|
| `pipeline/registry/concepts.tsv` | Concept code, anchor (an interlingual index ID or `local`), internal English label. Append-only. |
| `pipeline/registry/components.tsv` | Codes for parts Unicode does not encode. Append-only. |
| `pipeline/curation/readings.tsv` | Which dictionary reading a tier word uses when there are several. |
| `pipeline/curation/components.tsv` | Parts forced in or out, the character each is a form of, the meaning each hints at. |
| `pipeline/curation/formation.tsv` | Checked formation type and the role of each part, with the basis for the decision. |
| `pipeline/curation/senses.tsv` | Which concept or concepts each word means, in order. |
| `pipeline/curation/pictures.tsv` | Approved, ranked and rejected pictures per concept. |

Rows transcribed from a share-alike source (for example a formation taken from a
share-alike wiki) go in a sibling folder `pipeline/curation/sharealike/` with its own licence
note, so the MIT-licensed part of the repo stays clean.

### 2.4 `content.db` schema

Schema version 1. Types are SQLite types. Every table except `meta`, `node`, `gap` and
`layout` also has a `source_id` column, omitted below for space.

**`meta`**: `key`, `value`. Keys: `content_version`, `schema_version`, `built_at`,
`redistributable`, `licences`.

**`source`**: `source_id`, `name`, `version`, `licence`, `url`, `retrieved_at`, `sha256`.

**`node`**: one row for every node of every kind.

| Column | Type | Meaning |
|---|---|---|
| `node_id` | text, key | ID as defined in file 00. |
| `kind` | text | `char`, `comp`, `word`, `concept`, `domain`, `pattern`. |
| `tier` | integer or null | 1 for the first slice. Later slices take higher numbers. |
| `ready` | integer | 1 when everything needed to teach the node is present (section 4.7). |

**`char`**

| Column | Type | Meaning |
|---|---|---|
| `node_id` | text, key | |
| `strokes` | integer | Number of strokes in the stored stroke data. |
| `radical` | text | Dictionary radical. |
| `ids` | text or null | Full structure description, such as `⿰女子`. Null for a character with no parts. |
| `layout` | text or null | The outermost arrangement: `⿰` side by side, `⿱` stacked, and so on. |
| `formation` | text | `picture`, `combined_meaning`, `meaning_sound`, `other`, `unknown`. |
| `formation_checked` | integer | 1 when a person has verified formation and part roles. |
| `fully_parted` | integer | 1 when every stroke belongs to a part that is a node. |
| `reading` | text | Customary reading, such as `hao3`. Data only; sound skills live on words. |
| `readings` | JSON | All readings. |
| `hsk_read`, `hsk_write` | integer or null | Syllabus level at which recognition and handwriting are required. |
| `freq_rank` | integer or null | Rank by frequency in film subtitles. |

**`comp`**: `node_id`, `strokes`, `exemplar` (the character its strokes were cut from, or
null if it has stroke data of its own).

**`stroke`**: reference strokes for characters and parts.

| Column | Type | Meaning |
|---|---|---|
| `node_id`, `idx` | text, integer; key | Owner and stroke order, starting at 0. |
| `outline` | text | SVG path of the stroke's shape, in 0 to 1 coordinates. |
| `median` | JSON | Centre line as `[[x, y], …]`, in writing direction. |
| `part_path` | text or null | Which part the stroke belongs to, matching `edge.path`. |

**`word`**

| Column | Type | Meaning |
|---|---|---|
| `node_id` | text, key | |
| `written` | text | Simplified form. |
| `reading` | text | Dictionary reading with spaces: `ni3 hao3`. |
| `spoken_reading` | text or null | Reading after tone changes. Filled by the step defined in file 05. |
| `bound` | integer | 1 if not normally said on its own. |
| `hsk_level` | integer or null | |
| `zipf` | real or null | Frequency on the Zipf scale. |
| `gloss_en` | text | Internal English gloss. |
| `technical` | integer | 1 for technical terms, the only words whose English may be shown. |

**`concept`**: `node_id`, `ili` (interlingual index ID), `wn30`, `wn31` (WordNet
identifiers, the second used to match pictures), `wikidata`, `pos`, `label_en` (internal),
`picturable` (`yes`, `no`, `unset`).

**`domain`**: `node_id`, `label_en`. Extended by file 09.

**`edge`**

| Column | Type | Meaning |
|---|---|---|
| `kind` | text | Edge name from file 00. |
| `from_id`, `to_id` | text | Node IDs. |
| `ord` | integer or null | Order: part order for `built_from`, position for `spelled_with`, sense rank for `means`. |
| `path` | text or null | `built_from` only. Position in the structure tree: `0`, `1`, `1.0`. |
| `role` | text or null | `built_from`: `meaning`, `sound`, `picture`, `shape`, `unknown`. `means`: `sense` or `hint`. |
| `sound_match` | text or null | For a sound part: `exact`, `syllable`, `rhyme`, `initial`, `none`. |
| `weight` | real or null | `near` only: closeness from 0 to 1. |
| `checked` | integer | 1 when verified by a person. |

Indexed on (`from_id`, `kind`) and (`to_id`, `kind`). A `near` pair is stored once, with the
smaller ID in `from_id`.

**`asset`**: approved media only.

| Column | Type | Meaning |
|---|---|---|
| `asset_id` | text, key | First 16 hex digits of the file's SHA-256. |
| `node_id` | text | The node it illustrates or voices. |
| `role` | text | `picture` (on a concept), `clip` (on a word, file 05), `origin_form` (on a character, reserved). |
| `path` | text | Relative to `content/media/`: `ab/abcdef0123456789.webp`. |
| `media_type` | text | |
| `width`, `height`, `duration_ms` | integer or null | |
| `voice` | text or null | For clips (file 05). |
| `rank` | integer | 0 is the first choice. |
| `source_ref` | text | The source's own identifier for the item. |
| `licence`, `attribution` | text | Shown on a credits screen. |

**`layout`**: `node_id`, `x`, `y`. Reserved for file 08.

**`gap`**: `node_id`, `need`. One row per thing a node still lacks: `strokes`, `parts`,
`formation_check`, `concept`, `picture`, `clip`, `scene`.

## 3. Interfaces

### 3.1 Pipeline commands (developer-facing)

Run with `uv run pipeline <command>` from `pipeline/`.

| Command | Does |
|---|---|
| `fetch` | Downloads anything in the lock file not yet archived; verifies checksums. |
| `build` | Runs every stage and writes `data/build/content.db`, `media/` and a build report. |
| `review senses` / `review pictures` / `review formation` | Opens a local review page; saves decisions to the curation files. |
| `report` | Prints counts, gaps and licences for the last build. |
| `install` | Copies a build into the app's `content/` folder. |

Other modules add stages through named hooks: `clips` (file 05), `layout` (file 08),
`domains` (file 09). A hook reads the staging data and writes rows to tables this file
defines.

### 3.2 Rust `graph` crate (used by the other crates)

| Call | Returns |
|---|---|
| `open(path)` | A graph, or an error if the file is missing or its schema version is not understood. |
| `content_version()` | The build identifier. |
| `node(id)` | Kind, tier, ready flag and the kind's own fields. |
| `parts(id)` | A character's parts in order, each with path, role and sound match. |
| `wholes(id)` | Characters that contain this character or part. |
| `spelling(word)` / `words_using(char)` | Characters of a word; words written with a character. |
| `meanings(word)` / `words_for(concept)` | Concepts in sense order; words that express a concept. |
| `near(concept, k)` / `kinds(concept)` | Closest concepts with weights; broader concepts. |
| `prerequisites(id)` | Everything the node is built from, all the way down, simplest first. |
| `dependents(id)` | Everything built on the node, all the way up. |
| `strokes(id)` | Reference strokes in order. |
| `assets(id, role)` | Approved media in rank order. |
| `tier_nodes(n)` | All nodes in a tier. |

Links are loaded into memory when the graph opens; row details are read on demand.

### 3.3 Commands exposed to the UI

`graph_get_node`, `graph_get_parts`, `graph_get_strokes`, `graph_get_assets`,
`graph_get_neighbourhood` (a node with its links, for the map).

Rule: the Rust core removes `gloss_en` and `label_en` from anything sent to the UI unless the
word is marked `technical`. The no-English rule is enforced at this boundary, not left to
each screen.

## 4. Internal design

### 4.1 Stages

```
fetch → parse → select → link → curate → assets → emit → check
```

- **parse**: each source into its own staging tables in `data/work/stage.db`, unchanged in
  meaning, normalised in form (NFC, readings in the notation of file 00).
- **select**: tier membership (4.2).
- **link**: nodes and edges (4.3 to 4.5).
- **curate**: applies the curation files; whatever still needs a decision goes to a review
  queue and to the `gap` table.
- **assets**: collects approved pictures, then runs the hooks.
- **emit**: writes `content.db` and media in a fixed order so the same inputs give the same
  file.
- **check**: the integrity checks in section 8.

Each stage reads only the output of earlier stages and can be rerun alone.

### 4.2 Choosing tier 1

1. Take the 500 words of syllabus levels 1 and 2.
2. Match each to its dictionary entry. Where the dictionary has several readings, the
   syllabus reading chooses; otherwise `readings.tsv` does.
3. Collect every character in those words, plus the 371 recognition characters.
4. Add each character's parts, and their parts, until nothing new appears. Characters added
   this way are building blocks.
5. Give every building-block character its one-character word (customary reading) when the
   dictionary has one, so that it has a sound and a meaning to teach.
6. Add the concepts those words mean.

Everything collected gets `tier = 1`. The first build contains tier 1 only.

### 4.3 Characters, parts and where decomposition stops

The structure description is a tree. `⿰女子` has two branches; others nest. The rule for
turning it into `built_from` edges:

1. Walk the tree from the top. A branch becomes a part if it is **a character in the build**
   or **an approved part**.
2. A branch that is neither is opened and its own branches are tried, one level at a time.
3. A non-character piece becomes an approved part when it recurs in at least two characters
   of the build, or when `components.tsv` forces it in. It gets a `comp` node, a `form_of`
   edge when it is a reduced character (氵 of 水), and a `means` hint when it has one.
4. A piece that never qualifies is left as loose strokes of the parent. The parent gets
   `fully_parted = 0` and is not offered for assembly (file 04), only for handwriting.
5. A character whose description is a single piece, or whose formation is `picture`, has no
   parts. That is where the graph bottoms out.

Each edge records its `path` in the tree. The source also says, stroke by stroke, which
branch each stroke belongs to; that becomes `stroke.part_path`, so the writing pad and the
assembly exercise can light up one part of a character.

Where Unicode has both a radical-block codepoint and an ordinary one for the same part, the
ordinary one is the ID.

**Roles.** The source's formation data sets the first guess: in a meaning-plus-sound
character the two parts get `meaning` and `sound`; in a combined-meaning character every part
gets `meaning`. All tier-1 characters are then checked by a person against a second source,
because the first source has been frozen since 2018 and was never audited. Until checked,
`formation_checked` is 0 and the lesson engine must not present the formation as fact.

**Sound match** is computed, not curated: the part's customary reading is compared with the
whole's.

**Coordinates.** Source strokes use a 1024 grid with `y` pointing up. Conversion to the form
in file 00: `x' = x / 1024`, `y' = (900 − y) / 1024`.

**Strokes for parts.** A part with no stroke data of its own takes the strokes that belong to
it in one exemplar character, rescaled to fill its own box.

### 4.4 Words

A `word` node per dictionary entry in scope, with `spelled_with` edges in order. Dictionary
notation is converted once: `u:` becomes `v`, capitals are lowered, tone 5 is neutral. Words
the dictionary splits by reading stay split: 东西 `dong1 xi1` (east and west) and 东西
`dong1 xi5` (thing) are two nodes.

### 4.5 Concepts and meanings

1. For each word, the wordnet gives candidate concepts.
2. Candidates are ranked: agreement between the dictionary gloss and the concept's English
   names, matching part of speech, and whether a pictogram exists for it.
3. The `review senses` page shows the word with its candidates and their pictures. The
   reviewer picks the primary meaning and any secondary ones, or creates a `local` concept
   when none fits (particles, some pronouns).
4. The registry issues a code the first time a concept is used.
5. `kind_of` edges come from the wordnet's hierarchy, kept only between concepts in the build
   and their nearest shared ancestors.
6. `near` edges: each concept's vector is the average of the word vectors of its words in the
   build; the eight closest concepts above a similarity floor are kept.

Limit accepted for now: confidence is tracked per word, not per sense. A word's secondary
meanings are linked in the graph but not separately tested.

### 4.6 Pictures

For each concept not marked unpicturable, candidates are gathered in this order:

1. ARASAAC pictograms, matched by WordNet identifier, then by Chinese keyword.
2. Emoji-style drawings, matched through Chinese keyword annotations.
3. Photos, through the concept's Wikidata item.
4. A locally generated image, made only on request from the review page, in the pictogram
   style, when nothing above fits.

`review pictures` shows all candidates for a concept side by side. The reviewer approves up
to three in rank order, rejects the rest, or marks the concept unpicturable. Several pictures
per concept are welcome for the same reason as several voices: the learner should attach the
word to the idea, not to one drawing.

Approved files are copied into media under their content hash. Vector files stay vector;
others are converted to WebP with the longer side at most 1024 pixels.

A concept marked unpicturable is not a failure of the picture search. Its words need a scene
or contrast to carry meaning, which is the reserved `pattern` work. They get a `scene` gap.

### 4.7 Ready

A node is ready when nothing in `gap` names it:

| Kind | Ready when |
|---|---|
| `comp` | Has strokes. |
| `char` | Has strokes; all parts resolved and ready; formation checked. |
| `word` | All its characters ready; a primary concept chosen; that concept has an approved picture; at least one approved clip. |

Only ready nodes are offered for study. The build report lists every gap, so "how much of
tier 1 can be taught today" is a number, not a guess.

### 4.8 The shared example

- **Source rows.** The stroke source describes 好 as `⿰女子`, formation combined meaning
  ("a woman with a son"), six strokes, the first three mapped to branch 0 and the last three
  to branch 1. The dictionary has 好 `hao3` (good) and 好 `hao4` (to be fond of), and 你好
  `ni3 hao3`. The syllabus lists 好 and 你好 at level 1.
- **Select.** 你好 and 好 are tier-1 words. Their characters 你 and 好 join. 好 brings in 女
  and 子 as building blocks; 你 (`⿰亻尔`) brings in the part 亻 and the character 尔.
  女 and 子 get one-character words `word:女:nv3` and `word:子:zi3`. `word:好:hao4` is not in
  tier 1 and is not built.
- **Link.** `char:好` gets `layout ⿰`, `fully_parted 1`, and two `built_from` edges: to
  `char:女` (`ord 0`, `path 0`, role `meaning`) and to `char:子` (`ord 1`, `path 1`, role
  `meaning`). Its six strokes get `part_path` 0, 0, 0, 1, 1, 1. `comp:亻` gets a `form_of`
  edge to `char:人` and strokes cut from 你.
- **Curate.** The reviewer confirms the formation of 好, picks the concept "good" for
  `word:好:hao3` and "greeting" for `word:你好:ni3hao3`; the registry issues their codes.
- **Pictures.** The concept "good" finds a pictogram through its WordNet identifier; the
  reviewer approves it; it is stored with its licence and attribution.
- **Ready.** `char:好` is ready once 女 and 子 are. `word:你好:ni3hao3` shows a `clip` gap
  until file 05's step has produced and checked its audio.
- **Read side.** `prerequisites(word:你好:ni3hao3)` returns 亻, 尔, 女, 子, 你, 好, simplest
  first.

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
| A tier word is not in the dictionary | Listed in the report; fixed by a line in `readings.tsv` or a curated entry. |
| A character has no stroke data | `strokes` gap; the character and its words are not ready. |
| Two sources disagree on a character's structure | Goes to `review formation`; the stroke source wins meanwhile because its strokes are what scoring uses. |
| A stroke is mapped to no part | Left as a loose stroke; `fully_parted = 0`. |
| A concept has no acceptable picture | `picture` gap, or `scene` gap if marked unpicturable. |
| The app finds no `content.db`, or one with an unknown schema version | A full-screen message says content must be rebuilt and gives the command. No lesson starts. |
| A media file named in `asset` is missing | The node is treated as not ready for this run and the miss is logged. |
| A profile refers to a node that the content no longer has | History is kept; the node is hidden from study and from the map. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| The stroke-to-part mapping is complete for tier-1 characters | Count unmapped strokes; view a contact sheet with parts coloured | Map by hand for the failures |
| Bound parts can be cut cleanly from an exemplar | Render every cut part | Draw from a second exemplar, or mark the part as not handwritable alone |
| The second formation source can be downloaded in bulk | Try the published dump | Check the roughly 450 characters by hand on its website, or use Wiktionary's templates |
| ARASAAC allows fetching candidates in bulk | Read its terms at fetch time | Fetch only what the reviewer opens, slowly, and cache |
| The wordnet covers most tier-1 words | Coverage count in the report | More `local` concepts, created by hand |
| The 3.0 to 3.1 bridge joins concepts to pictograms | Join rate in the report | Match by Chinese keyword only |
| Word vectors give sensible neighbours | Read the eight neighbours of 50 concepts | Switch to the sentence model |
| An image model runs acceptably on an M1 with 16 GB | Feasibility test after the architecture is accepted | Drop generation; rely on the other three sources |
| The syllabus mirror matches the official lists | Spot-check 50 rows against the official query system | Correct from the official PDF |
| Ancient character forms for picture-like characters are openly available | Not yet researched | The picture-to-character morph in file 07 uses the modern strokes only |

## 8. Build steps and acceptance checks

1. **Lock and fetch.** Every source has a checksum; a second `fetch` with the network off
   succeeds.
2. **Parsers.** Row counts match the published ones: 9,574 characters in each stroke-source
   file; dictionary and Unihan counts within a small tolerance of the research figures.
3. **Tier selection.** Exactly 500 tier words; all 371 recognition characters present; the
   report lists the building blocks added.
4. **Characters, parts, strokes.** Every tier character has strokes with all coordinates in
   0 to 1. 好 has parts 女 at path 0 and 子 at path 1, and its strokes map 0, 0, 0, 1, 1, 1.
   No `built_from` edge points at a missing node.
5. **Words.** Every tier word resolves to characters and a reading. 你好 reads `ni3 hao3`.
   东西 yields two nodes.
6. **Concepts.** Every tier word has a primary concept or a `concept` gap. Rebuilding from a
   clean checkout issues the same concept codes.
7. **Pictures.** Every approved picture has licence and attribution. The report gives the
   share of picturable tier-1 concepts with at least one picture.
8. **Closeness and hierarchy.** Every concept with a vector has neighbours; the spot-check in
   section 7 passes.
9. **Emit and check.** No dangling edges; every ID is well-formed under file 00; every asset
   file exists and matches its hash; two builds from the same inputs are byte-identical.
10. **Rust read side.** The crate opens the build, and `prerequisites` for 你好 returns
    亻, 尔, 女, 子, 你, 好 in that order.

## 9. Carried forward

- Words that cannot be pictured (particles such as 的, 了, 吗 are in level 1) stay not ready
  until scene-based teaching exists. File 07 has to decide how soon that is needed.
- The official syllabus asks for no handwriting at level 1 and 100 characters at level 2.
  This program weights handwriting earlier than that; `hsk_write` is stored for reference,
  and files 02 and 07 decide the actual order.
- Before any distribution, the licence mix in section 2 needs a proper review.
