# Change logs kept before git

Until 5 December 2026 each architecture file ended with a change log. The logs were moved
here, unedited, when the files came under git. From that date the commit history is the
record of what changed and why.

The earlier states of each file were also rebuilt as commits, from the versions saved by
the session that wrote them, so `git log -- <file>` shows each revision with the same
entries in its message. This file keeps the logs in one place, in their original order.

## 00-contracts.md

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

## 01-knowledge-graph.md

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

## 02-learner-model.md

- First draft, written after four rounds of design questions and two research passes.

**Revision 2**, after two outside reviews and a fifth round of questions.

- Being met is now a fact about a node, defined in 4.5, apart from the status of each skill.
  Statuses are `none`, `inferred`, `learning` and `known`.
- Words and patterns are the only loop items. A word brings its characters, parts and
  sounds. Concepts are never candidates and no longer hold a tier closed.
- Shape-only pieces are introduced inside the character that contains them and never asked
  alone. An item no longer costs "at least one meaning".
- Grammar words are taught form first; understanding is tracked on the pattern. The phrase
  that teaches 吗 no longer waits on 吗 being understood.
- Nothing waits on a count of days. "Settled" and its four-day threshold are gone. Phrase
  eligibility and unsettled pressure use firm: proved, and confident now. Known needs a run
  across two sessions, not two days, and withholds nothing.
- A character written inside a word is a direct answer for that character.
- Part scores move parts whether or not the whole passed, as the worked example always did.
  The separate "inferred path" rule is gone: repeated passes build the same credit through
  the ordinary rows. A failed part now lowers words as well as characters. A phrase counts
  as a whole of its words.
- Stroke order is part of a correct handwritten answer, with its own follow-up.
- Fluency counts thinking time before the first action, which the first draft did not see.
  Pauses are counted once, as time. The starting pace is a setting, and a fluent answer is
  defined.
- Due is a test made now. The engine's own review dates are not used.
- The edge search walks a fixed ladder, and the beginner's three answers are a case of it.
  Words below an edge are checked first, not marked as probably known.
- The lasting record is append-only with one sequence. Loop ends, restart cancellations and
  preference changes are events; current preferences are derived. Replay reads rescores and
  loop ends, applies the newest parameter set to the whole history, and survives
  interruption.
- A capture that cannot be written means nothing is recorded; the two conflicting rules are
  gone.
- Commands: destinations are cleared one at a time; a loop request and a proposal say
  plainly when they cannot deliver; `learner_end_loop`, `learner_restart`,
  `learner_cancel_restart`, `learner_flag`, `learner_destinations` and `learner_frontier`
  added. The list of graph calls is complete.
- "Region" is a tier or a domain. "Pattern group" is the syllabus's own category.
- Simulated learners start with an empty record.

**Revision 3**, small changes after file 03.

- The fluent pace for handwriting and assembly is kept per kind of input device.
- An interrupted answer keeps its correctness and gives no fluency observation.
- A handwritten character that passes with a low grade counts one mark (`neat_mark`).
- A handwritten answer wrong only in order, direction or count still credits reading.
- Attempts with the context `practice` are stored and never interpreted.

**Revision 4**, small changes after file 04.

- A one-off piece is not a node and costs nothing. 尔 in the worked example is one.
- A built word is one question for each character, so only a handwritten character inside a
  word is a direct answer of its own. A built character gives no credit to anything else.
- The tool skill `spell` is left out of the unsettled count and of every family value, and
  its due items appear in review only while the pinyin tool is on.
- The `spelled` event and `learner_mark_spelled` added. Follow-ups added for building and
  spelling errors.

**Revision 5**, after a consistency audit of files 00 to 04.

- The engine starts on its 34-parameter form. The crate's source shows the 21-parameter
  form rounds elapsed time to whole days.
- `user.db` has no `meta` table: the profile's ID lives in `profile.json` and the schema
  version is SQLite's own. `rescore_part` rows carry a rescore's parts.
- Family values: a family with no tracked skill for a node has no value, not zero; a
  one-character word and its character borrow each other's values; `combined` averages the
  families that apply.
- Credit from handwriting to reading goes to the node that was asked for.
- An item's cost includes the meanings its brought characters and parts hint at, as the
  worked example always counted.
- An opening cold check runs until its side is proved, so a passed check leaves nothing
  unmet behind it.
- A phrase loop is built with refreshers when no phrase has all its other words firm. No
  state remains in which something is unmet and nothing can be offered.
- Teaching an item makes everything it needs taught, so a shown node cannot lapse beneath
  a taught one. Due review and unsettled apply only to met nodes.
- Recall is adjusted only on new answers, and counts shown nodes.
- Thinking time has a floor and the faded pace record a cap.
- A grammar word is written from memory only inside a phrase. A squeezed form whose full
  character is in the tier is never asked on its own.
- A full rebuild also runs when a model setting changes and when a restart is made or
  cancelled. Preference commands added; the list of graph calls completed.

**Revision 6**, after the follow-up check on that audit (points C1 to C8).

- A phrase loop takes a pattern only when everything the pattern needs is met. As written
  before, it looked at the pattern's grammar words alone, and a pattern that uses an
  ordinary word such as 想 could have brought an unmet character into a loop that
  introduces none.
- The pattern's own grammar words need only be met, not firm. Their form cannot be checked
  before a phrase without the microphone. Inside the loop the grammar word is written into
  a gap in the phrase, which is a direct answer for its character.
- Refreshers are drawn only from phrases whose words are all met. A word that an unmet
  pattern is waiting for is a candidate whatever its tier, so a pattern can never wait on
  a tier that it is itself holding closed.
- Nodes that no question reaches, shape-only pieces and squeezed forms whose full character
  is in the tier, show their indirect credit as their writing value, with a mark. They are
  never queued for a cold check. Before, a squeezed form such as 亻 was held under four
  tenths of full confidence for good and queued for a check that could not be asked.
- A cold check of a node that is never asked on its own is put through a whole that
  contains it.
- An item brings, and is charged for, the meaning a part carries inside a brought
  character where file 01 records one on the link. A concept is met in the same way.
- A needed node already met by being shown is marked `keep`: named when the item is
  taught, and taught only in what the learner has not proved of it. A character they have
  read and never written still gets its stroke order.
- A character borrows reading and oral values only from its met one-character words. A
  one-character word met by ear alone shows zero for writing.
- No mix-up is recorded when either side is a one-off piece. Credit through a phrase is
  limited to `listen` and `read` questions.
- Replay matches rescore parts to their rescore by `rescore_id`.
  `learner_record_rescore` and the `learner rescore` tool added: nothing wrote a rescore
  before.
- Acceptance check 12 no longer contradicts the refresher rule.

Further corrections in the same revision, from an independent read of those fixes:

- A word in a phrase must need nothing unmet as well as being firm for reading, so that a
  word proved by sight alone cannot bring an unintroduced sound into a phrase. A phrase's
  one new word may bring only its sounds and its meaning.
- The tier exception covers the words of the phrase a pattern is waiting for. As first
  written it covered only a word found in every phrase, which two phrases lacking
  different words would have defeated.
- Failed parts lower what contains them, not what needs them: evidence never follows
  `form_of`. A failed 人 no longer lowers characters built on 亻.
- `inferred_min` starts at 0.45, up from 0.3, which a single pass by ear reached.
- A grammar word is never on a ladder and never marked `check`; a cold check of one goes
  through a phrase. A mix-up involving a node that is never asked on its own is practised
  through a character that contains it.
- A shape-only piece that has a meaning inside one character shows that meaning there,
  charged with the character. The table of brought nodes lists squeezed forms once.
- The statement that inference never shows more than half of full memory now names its
  exception. A one-character word is no longer listed as having no writing value. A node
  known by inference alone has no value but its writing value.
- Whether a character's stroke order has been introduced is kept as its own fact. A
  character met through reading is traced by the first item that teaches its writing,
  even if a phrase loop named it in between, and a word spelled with one stays a
  candidate. Before, a word proved by sight and by ear was never offered again, and its
  writing was never taught.
- The refresher rule is triggered when no phrase passes both conditions, not only when
  none has all its words firm.
- A phrase is barred by a word whose own sounds are unmet, not by a tone that changes
  where two words meet.
- `learner_confidence` says how a node was met. `strokes` and the scorers that `learner
  rescore` runs are listed among the calls. Proving by matching is worded the same in 4.4
  and 4.11. Acceptance check 14 counts a word that still has something to teach.
- Carried to file 07: what becomes of the questions of an unfinished loop.

**Revision 7**, after file 05.

- A one-syllable word said in the neutral tone may bring the carrier sound of the frame it
  is heard in, charged as one sound, when none of its frames' carriers is met. `frames`
  added to the graph calls.
- Nothing else changes: the pace and the voice of a clip do not alter what an answer is
  evidence of. Both are written into the attempt's prompt, beside the clip.
- After an independent read: a word met only by being shown stays a candidate until each
  of its sides is taught or proved, so a word known by ear is still taught to be read even
  when its characters came with other words. A part's stroke order counts as shown when a
  character containing it was proved for `write`. The stroke-order rule names its one
  exception, the cold check.
- After a second independent read, of files 00 to 05 together:
  - A question about a neutral-tone sound waits until a carrier of one of its frames is
    met. File 05 stated this and no file owned it.
  - The `all_met` row of the failure table matches the proposal rule: nothing is left to
    teach.
  - The fluent pace takes the kind of input device from the attempt's `device` signal.
    Before, the kind was recorded only inside a stroke trace.
  - A word stops being a candidate when nothing is left to teach, not when it is first
    taught.
  - `learner rescore` reads saved responses as well as captures, and has an acceptance
    check.
  - A spelling left with no tone mark for a toned sound adds no mix-up and gets no
    follow-up, as file 04 lays down. The rule on neutral-tone sounds also covers cold
    checks, follow-ups and the way such a sound is introduced.

**Revision 8**, after file 06.

- `learner_calibration` and `learner_record_calibration` added: file 06 reads and appends
  voice calibrations through them.
- A spoken answer the scorer could not tell is unscored, like one no scorer could run: no
  grade and no fluency. A later rescore may judge it.
- File 06 keeps two preferences here, `speech.use` and `speech.sounds`, as the entry for
  file 06 in section 9 now says.
- Acceptance check 4 covers both.
- After an independent read of file 06: `learner_attempt` and `learner_unscored` added,
  so that file 06 can show an answer again and can score what was stored while its
  service was down. An unscored answer has no parts. A retake is not a mark.
- After that reader's confirming pass and an outside audit of files 05 and 06
  ([05-06-consistency-check.md](archived-checks/05-06-consistency-check.md)):
  - `learner_calibration` returns a row by its ID. `learner_unscored` takes a kind of
    capture and leaves out `practice` steps and a "don't know". The tool `learner speech`
    added.
  - A spoken answer with a retake loses its timing, as an interrupted one does.
  - A spoken cold check that comes back unscored settles nothing.
  - A one-syllable grammar word in the neutral tone cannot be read aloud alone. It is read
    aloud only inside a phrase, and until then its sound is repeated in a frame as
    practice. (The audit's follow-up took out reading it after a carrier, which would
    often have shown a pair of characters that is not Mandarin.)
  - A hint with no picture is not brought, charged or shown: file 01 no longer returns
    one. Every presented concept gets an `introduced` event of its own, and an item
    checks the characters it uses and their parts for any unmet hint, so a hint that gains
    its picture after its piece was met stays unmet across a rebuild until the next item
    using the piece brings it. Acceptance check 11 covers both.
  - A grammar word of several characters is written into a gap as a word, and the gap is
    asked as writing until that writing is firm.
  - A phrase is never the subject of a spoken question.

**Revision 9**, after file 07.

- A word or pattern taught in a loop that was left unfinished, with a skill never asked,
  is a candidate of a fourth kind. It is carried, once: it stands first in the next loop
  and counts toward its five items.
- A skill of a taught node that has never been asked is owed in review as unasked, in one
  place in three while anything is due. Before, only skills asked at least once were ever
  queued, and file 07 was left to see that none was missed.
- The opening checks are fetched through the review stream, one at a time.
  `learner_review_next` had been described as empty while nothing was met, which left a
  new profile's checks with no way to be asked for.
- New commands: `learner_loop`, from which file 07 works out where a loop stands;
  `learner_set_askable`, by which it says which skills it can ask at the moment; and
  `learner_exercises_seen`. `learner_end_loop` takes the items a loop left out, which the
  `loop_ended` event stores. A new tool, `learner loops`, works out how long each loop
  really took.
- A node presented again is named again to `learner_mark_introduced`, and the loop that
  did so counts as one that introduces it, so an answer given just after is graded as
  partly an echo.
- Recognition is proved by three right answers on a field of eight pictures. Matching is
  no longer named as a way to prove it: its last pair is forced, so no item's guess
  chance can be declared.
- A spoken answer is declared at one chance in four for each syllable with a tone, and
  one in two for a neutral one, since file 06 judges tone alone. A word of one syllable
  needs four right spoken answers to be proved. Section 7 records the risk that this
  slows the settling of spoken skills.
- `learner_flag` also takes an earlier form and, with no asset, a character's strokes.
- `spell` has a row in the table of how skills are timed.
- After two independent reads of file 07's first draft:
  - The loop's row keeps everything `learner_request_loop` returned, and that call
    returns a phrase loop's phrases. Without both, where a loop stood could not be worked
    out after a restart, and the phrases file 02 chose were never handed over.
  - A session continues when the program is opened again within `session_gap`. A loop
    resumed after a quick restart had otherwise run across two sessions, and an item
    could have become known inside the loop that taught it.
  - An item is carried once, and no more than five to a loop. The claim that no skill is
    ever left unasked for a learner who never reviews is withdrawn: it holds for a loop
    that was cut short, and not for a skill a finished loop could not ask.
  - A written skill is not owed in review while its character has no stroke order on
    record.
  - Nothing follows a cold check: no follow-up and no mix-up.
  - `learner_review_next` names its six purposes and returns a mix-up's partner and the
    whole or phrase a question goes through. `learner_confidence` reports proved.
    `learner_record_attempt` stamps the session and the content version and returns the
    confidence of the node and skill asked. `learner_confusables` goes on to other met
    items that are not firm. `learner_request_loop` is told who asked for the loop.
  - A skill that needs the microphone is left out of a family's value while `speech.use`
    is off. Counted as zero it held a silent learner's oral and reading values under one
    half for good.
  - For a chosen or typed answer, thinking time runs to the moment of committing.
  - An event's `data` names its loop.
- After the outside check of files 01 to 07
  ([01-07-consistency-check.md](01-07-consistency-check.md)), so far as it bears on the
  lesson engine: `learner_defer`, so that one question that cannot be played is not
  returned for ever; a word's spoken skills are proved only while its heard ones are; a
  follow-up is coaching and earns no proof. The rest of that check's points on this file
  are not yet taken up.
- After a confirming read of file 07: a `recap` event and `learner_mark_recap`, so that
  a recap can be worked out from the record after a restart; `learner_loop` returns a
  loop's rows in the order written; a row written by a loop still open stays in that
  loop's session.
- After the second confirming read of file 07: the opening checks are offered a word at a
  time, lowest rung first, so that file 07 can hold back what was right; a written skill
  is not owed, as due or as unasked, before its stroke order; a deferred pair is left out
  while the profile stays open, not for a session it could not outlast; the question
  after a mix-up is shown is a correction; section 4.2 names `diagnosis` beside
  `practice`.

**Revision 10**, after a last independent read of file 07's rework and the second outside
check of files 01 to 07.

- **Skills waiting for proof.** A skill answered right and not yet proved had no place in
  the review stream until its memory faded, which the memory engine spaces days, then
  weeks, then months apart. It is now owed as `unproved`, asked once and then again
  after `prove_gap` first tries, and counts toward suggesting a review. It is not counted
  as unsettled while its memory holds, so slow proof no longer pins the allowances.
- **Mix-ups** are drilled twice after each confusion and then leave the stream. Sections
  2 to 4 of the stream take turns, so that speed practice cannot starve the checks
  ahead. Speed is defined: proved skills that are not firm.
- **The checks of one word are offered together**, even after a failure sends one search
  back down its ladder.
- **A deferral** lasts until a node is newly met. `learner_set_askable` holds between
  runs.
- **The same node twice in one answer** is one piece of evidence. An unscored first try
  is no first try. A right `sound_pick` gives no fluency observation.
- **Fluency** keeps each item's record as a time, so an unpractised item falls behind a
  quickening pace. Looking a character over is free only up to `lookover_max_ms`. Effort
  is counted in the grade and in fluency on purpose, and section 7 says so.
- **Met.** Only a word's first meaning is met by the word being shown. A character with a
  hint of its own has a reading value. A roll-up may have no average.
- **The allowance.** Cost as one number, a shared node charged once, a failed check not
  charged again, a destination's share rounded up. A character whose own word could not
  come with it is brought as a character.
- **Replay** reads the record against today's content: a replaced ID, a node gained
  beneath something taught, and a rescore against a reference that has changed.
- **Starting over** on one skill leaves the node met, reaches no evidence from before by
  any route, and can be taken back without losing what was answered since.
- **Profiles.** A copy is made database first. An import is checked before it is
  unpacked. A capture with no row is expected. The `flagged` event says where its asset
  came from.
- A grammar word with no ready phrase to be used in is not a candidate. A contrast
  partner is not one of the two phrases a pattern must be answered through. A part
  written wrongly comes from file 03 capped, so it loses credit. The mix-ups of a built
  answer are the pairs file 04's scorer names.
- Smaller: the ladder's top rung; a node with nothing ready to be checked through; a
  neutral syllable with no carrier gets no follow-up; `spell` has its own parameter set;
  simulated guessers repeat a choice that was not confirmed; a grammar word written into
  a gap earns no `read` credit; acceptance checks for the `recap` event and for a loop's
  rows staying in its session.
- After two independent reads of this revision: a held-back word does not keep its tier
  closed; the review stream can run dry, and says so; a live pair waits `prove_gap` like
  a skill waiting for proof; a rung that cannot be asked is passed over, and a family
  that cannot be asked waits; `learner loops` reports who asked for a loop; an event's
  ID is unique across profiles; only a contrast partner with no pattern is barred from
  being a pattern's second phrase; the worked example of waiting for proof counts the
  closing question.
- After a confirming read of those fixes: a pattern does not wait for a held-back word,
  which would have kept its tier closed for ever.
- After a further outside review of the files as they then stood:
  - **A cold check is one question.** Asked again with nothing confirmed, its answers
    are one observation. A side that passes by ear or by sight is presented briefly and
    proved by the loop's own questions. Only a written check proves by itself.
  - **The gap for proof gives way** when nothing else can be asked, so that proof never
    waits on forgetting. A pattern needs two phrases to be proved, and one that cannot
    be proved is not offered.
  - **What a standing claims** is written down: a word's spoken skills are its tones, a
    toned sound's `listen` is its tone, a pattern's standing is telling its phrases
    apart.
  - **A concept is met by being shown only where its picture was in the question.** A
    hint carried inside a character that was written is not.
  - **A deferral says what would lift it**: more met, another build, or sound.
  - **A session is bounded by what the learner did**, in wall time. Rows the program
    writes by itself do not count.
  - A carried item is worked out against the installed build. What is left and cannot be
    taught has its own reason, `waiting`. A due `spell` skill needs only the pinyin
    tool. A late score never changes a lesson's course. Captures with no row are kept on
    purpose and can be left out of an export.

## 03-writing-pad.md

- First draft, after two research passes and one round of eleven questions.
- After file 04: the key card opens with the `` ` `` key, because Tab chooses a tone when
  typing. Keys are read by position, and an untested assumption about the system alert
  sound is recorded.
- After a consistency audit of files 00 to 04:
  - Force is now expected to be absent when writing without a click; three known traps in
    the cursor calls are written down; the start-up cursor restore, which could do nothing,
    is gone.
  - Guided mode and one-stroke characters no longer fit the frame to ink that says nothing
    about size. Stroke length is checked in the character's frame, where it means
    something. The assignment table's size and its cost for a forbidden pair are stated.
  - A character's thinking time starts when the previous one was marked done, as file 02
    says, and a word's working time is the sum of its characters'.
  - One-off pieces are scored and shown but produce no attempt part; `pieces` is called.
- After the follow-up check on that audit (point C4) and an independent read of the fixes:
  - Whether ink can set a scale is judged on its larger span, not on both. As written
    before, a flat or narrow character at half size, such as 二 or 月, was left unscaled
    and failed, and guided mode never refitted to one. A one-stroke character keeps its
    own rule.
  - `frame_min_extent` starts at 0.2, down from 0.3, so that half-size writing of a small
    character is still fitted.
  - In guided mode the first stroke fixes where the character is. Before, a first stroke
    was judged for position against the whole square, which refused a character begun in
    a corner. Length is not judged there until the frame is scaled.
  - Noise is no longer a share of the pad taken before the frame is fitted, which threw
    away the dots of small writing. A contact that did not move is a tap (`tap_length`,
    in millimetres). A short mark is noise only if it matches no stroke once the frame is
    fitted. It is then left out of the count, the reading against lookalikes and the
    grade, and it is kept out of the box the first fit is made from.
  - The distance for merging an accidental lift is a distance on the pad, in millimetres,
    for the same reason.
  - Ink too small to judge fails by an explicit rule, as a `shape` error with its own line
    in the feedback, instead of being left to fail on length, which it did not always do.
    That test comes before the one-stroke rule.
  - A one-stroke character is judged for length in guided mode as well.
  - A result's detail names the content version of its reference.
  - `length_floor` is gone. Once a one-stroke character is compared unscaled, the
    ordinary length check already refuses a short scratch.
  - The length check is no longer said to tell 土 from 士. Its band is too wide for that,
    and the comparison with lookalikes does it.
- After reading TrackWeight, an open-source tool that weighs objects on the trackpad:
  - Force for the ink is planned to come from a second, optional reader on the private
    multitouch framework, which reports pressure for each finger without a click. It is
    used for ink only. Capture and scoring stay on the documented path, and without the
    reader the ink follows speed.
  - The trace records where its force came from and the raw value that counts as full.
    Force is stored uncapped, as the one value in a trace that is not the device's own.
  - The reader takes the device the pen is on, built in or external, found by its size.
  - What remains unknown is the pressure value during a moving stroke, which hands-on
    test 1 now measures first.
  - The learner agreed to this. The reader goes into the normal program, for ink only, if
    the test finds steady pressure during moving strokes.
- After a second independent read, of files 00 to 05 together:
  - The table of a trace's fields still gave force a range of 0 to 1. It is stored
    uncapped, as the text beside it already said.
  - The decision on what is judged names the two cases where size counts.
  - The fallback for strict stroke order no longer speaks of a setting. None exists.
  - The trace's `device.kind` also reaches the attempt as its `device` signal (file 00),
    listed among the pad's signals and checked.
- After file 07:
  - In a lesson the pad is held from the start of a run to its end,
    because every choice there is made by touch. Write mode no longer ends with each
    writing step.
  - A finished character of a word waits in the right wing of file 07's stage, not above
    the pad.
  - After a right answer the reference fades in behind the ink and out again, which is
    how the grade is shown. Every correction ends with the whole character in outline,
    and nothing on the pad is marked in red.
  - `brush_min` and `brush_max` have their starting values.
  - A new assumption, with its measurement in hands-on test 5: how often a character
    written with care is refused.
  - After two independent reads of file 07's first draft: `pad_abort`, for leaving an
    answer, which the failure table promised and no command did; `pad_help` covers any
    card and stops touches drawing while one is open; the pad's order of work shows
    `pad_enter` once for a run and not once for each answer; the release reason
    `step_end` is `leave`; a pause is `pad_leave` with the trace kept open.
  - After the outside check of files 01 to 07, so far as it bears on the lesson engine:
    `pad_abort` says what it writes and returns; `pad_strokes` lets a reloaded web view
    draw an answer again; the slip measure counts characters, as file 07 and the overview
    do. That check's other points on this file are not yet taken up.
  - After a confirming read of file 07: the pad reads no key, so the release reason
    `escape` is gone and Escape is file 07's to interpret; touches are delivered inside
    the core to whoever holds the pad, which file 07's choosing relies on; the device is
    settled by the first touch of a run, not of an answer.
- After the second outside check of files 01 to 07, and a last read of file 07's rework:
  - **Placement cannot fail a character.** The text said so and the weighted sum did not
    keep to it: strokes accepted at 0.65 with a placement of 0.15 came to 0.51. The grade
    now has a floor at `legible_pass` wherever the strokes and the distinctness alone
    would pass.
  - **No answer is wrong without a named error.** A stroke is accepted only when it
    passes both the length and the shape check. One refused for its length is a `shape`
    error, says `short` or `long`, and counts as 0 in the averages. A grade under the
    pass mark with every stroke accepted is a `shape` error on the whole character.
  - **The assignment table** states its size and that a dummy row against a dummy column
    costs nothing. Charged, those cells halved the cost at which a stroke could still be
    matched. Costs are whole numbers by a stated scale and rounding, and the forbidden
    cost has a name.
  - **Nothing to refit by.** Where the first assignment matches no stroke, or only a
    dot, the first fit stands. Ink that matches nothing is wrong with `count`, a grade
    of 0 and no parts.
  - **Guided mode** judges a stroke's side, not its place, until the frame has a scale.
    A place in an unscaled frame is wrong for small writing.
  - **The scorer needs nothing but the trace.** The trace keeps the time from the prompt
    to the first contact and the prompt's length, which `pad_finish` is now given, since
    the pad cannot see the prompt. Before, the first character's thinking time could not
    be worked out from the file.
  - **A word's score** is the lowest of its characters' grades.
  - **Parts.** They are listed in a fixed order, which is what file 00's new `ord`
    counts. A part's `correct` is defined. A part written wrongly among its own strokes
    is capped at `part_fault_max`, so it no longer earns credit for good shapes in the
    wrong order; a part written rightly keeps its score when the character failed on the
    order of its parts. A missing stroke counts as 0, and an extra stroke lowers no
    part.
  - **Looking over.** More than `lookover_max_ms` between a character's last lift and its
    "done" is charged to the next character's thinking time. Before, a learner could
    hide any amount of recall there.
  - **With a mouse** the trace records the size the stage was laid out for, so the
    values given in millimetres have a meaning.
  - **A cancelled touch** is delivered as `cancel`, not `up`, so that file 07 does not
    read a choice from it.
  - **The window.** The cursor is parked again whenever the window moves or changes size
    while the pad is held.
  - **The force reader** runs only while a trace is open, now that write mode lasts a
    whole run.
  - **A killed app.** Detaching the cursor is named beside hiding it as something that
    must end with the process, with the test that shows whether it does, and the app
    attaches the cursor each time it starts.
  - **Keys.** Check 4 and one assumption still had the pad reading Escape. An answer
    left paused longer than file 07's `recap_after` is dropped, where the failure table
    had it stay open until the learner left the lesson.
  - The audit's doubt about a part written out of order was half right: only an error
    among the part's own strokes is the part's fault.
- After an independent read of that round: `miss_cost`, `order_tiebreak` and the weights
  of the three measures in a cost have starting values, where two had none and the
  third was unstated; `dot_length` is 0.12, above the length of an ordinary dot, so that
  a dot written the other way passes as check 6 says; a touch that never ends and the
  cursor attached at each start each have an acceptance check; three sentences reworded
  (the tap of Shift, the two passes, what `pad_finish` is given).

## 04-character-input.md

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
- After the second outside check of files 01 to 07, and a last read of file 07's rework:
  - **The palette is chosen once for a question.** A wrong tile at the first try adds a
    mix-up at once, and a palette chosen again for the second try could have differed.
    The question's ID still seeds the places.
  - **A wrong arrangement** has a stated order for its slots, by diagram. Before, the
    order was defined only by strokes the wrong arrangement does not have. The pieces
    under it are compared as a multiset, so one 月 no longer passes for the two of 朋,
    and the score under it is stated.
  - **Where the first tile lands** can show that an arrangement was right, for a
    character written against its diagram's usual order. The declared guess chance
    leaves the arrangement out for such a character. It also counts each way an
    arrangement can be given, three for a three-stack. `build_begin` returns the figure.
  - **Mix-ups** are named by the scorer. A swap gives none, and a wrong arrangement
    gives one only where the pairing is beyond doubt. The mix-up record was said to keep
    form and piece apart, and it has no field for that: the pair itself says which.
  - **No two tiles look alike**, by glyph, and pieces are scored by glyph.
  - **`spell_next` always returns a word**, alone where none fits under `spell_new_max`.
    Held strictly, the limit shut out most words of two syllables at the start.
  - **A spelling waits on confidence in speaking, not on proof of it**, and not on
    speaking at all while `speech.use` is off. Before, one spoken answer made a learner
    wait for a proof that a learner who never spoke was not asked for.
  - `build.parts` and `spell.syllable` are said to return no attempt parts.
- After an independent read of that round: a built answer's score is always out of the
  character's own decisions, whatever diagram was chosen; a right piece given twice is a
  `part` error; glyphs are compared as file 01 stores them, which is after its part-ID
  rule; the note on touches no longer reads as if the web view decided anything; the
  claim about two-syllable words is narrowed.
- After a further outside review: buildability is one stored flag, `char.buildable`,
  read by every file; the first condition for spelling a sound says what it claims, and
  is waived where no question can reach the sound's `listen`.

## 05-reference-audio.md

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

## 06-pronunciation-scoring.md

- First draft, after three research passes and two rounds of questions.
- Corrected after an independent read of the draft against the other files:
  - The forced choice is one function with a named tool, the same list in this file and
    in file 05. A learner's sound needs a tool that gives scores.
  - The time scoring took is no longer in the detail, which has to come out the same each
    time.
  - A can't-tell answer has no parts. As first written its right syllables still gave
    evidence.
  - A take's fault and the reason it ended are written into the file, so that `unusable`
    can be read back from the recording alone.
  - There is no limit on thinking before speech. The limit on length runs from the start
    of speech, a phrase gets a longer quiet, and a microphone left idle closes without
    counting anything.
  - An answer never waits past its timeout. The service is restarted behind the lesson.
  - Each fault is tied to the condition that gives it, and one that nothing produced is
    gone. The measures match what the bands test.
  - What a wrong sound does to a syllable is stated. The proof of a scorer has a tool
    that writes it, a file that holds it, and a command that guards the switch.
  - Commands added for preparing the service, lifting a pause, and reading stored
    attempts. The reference clip is written into the prompt. Memory is addressed. The
    parts that judge clips are built with the pipeline.
- Corrected again after that reader's confirming pass and an outside audit
  ([05-06-consistency-check.md](archived-checks/05-06-consistency-check.md)):
  - **A replay closes the microphone.** As written, a clip replayed through the speakers
    while the microphone was open would have been recorded and scored as the learner.
    The microphone also waits a moment after any clip.
  - **A full third tone no longer passes as a second.** A second tone may not stay low,
    and a third must: the two conditions exclude each other. A third tone before another
    syllable may not start high, so a fourth does not pass as one.
  - The scale counts in semitones. A provisional scale has a width and a middle of its
    own, so shape can be measured before the learner's middle is known.
  - A phrase is never the subject of a spoken question. A neutral syllable is measured
    against whatever syllable comes before it. A one-syllable word in the neutral tone is
    not read aloud alone.
  - Lining up leaves silence out, so a learner who does not pause where a careful clip
    does still lines up.
  - Catching up scores only spoken answers no scorer has seen, never a "don't know", each
    on the calibration its attempt names. The core, not the service, reads the proof.
  - A pause has its own error code. A voice check takes over the pool. The creak test's
    thresholds are named. Memory has a limit. The models have a tool that installs them
    and a folder on the development side. Media addresses take one form.
- After the audit's follow-up points (its section 3.2):
  - **A learner who starts before the microphone opens is no longer left waiting.** Their
    voice was taken for the room's quiet, so nothing ever seemed to start, and the
    microphone stayed open on someone who had already answered. Sound that is there when
    the microphone opens is now sorted when it stops: a moment of it is the clip dying
    away, more is the learner, and sound that never stops is the room. A first attempt at
    this carried the room's quiet over from the last opening, which took a kettle, or the
    clip's own tail, for a voice. An ignored opening tail is dropped from the lead buffer,
    and the scorer checks the unwidened bounds from its model, so a clip's tail is not
    later taken for a cut-off word; a take the model finds cut off or empty is asked again
    like any other.
  - **A fourth tone no longer passes as a third.** A third tone said alone may not be high
    in its first half. The exception for a fuller dip had let a steep fall through.
  - A proof is tied to the clips it was made on, not to the whole content version, so a
    new picture does not undo it. The hash that says which clips those are is in the
    content, where the installed app can read it, and covers the clips a build contains,
    so retiring a voice does undo it.
  - A one-syllable word in the neutral tone is read aloud only inside a phrase. Written
    after a carrier it would often not be Mandarin.
  - Spoken `practice` on a whole phrase is recorded under its pattern, and `practice`
    recordings are left out when catching up unscored answers.
- After file 07: section 9 records what that file settled for this one, and the guess
  chance it declares for a spoken answer. Nothing else here changes.
- After the second outside check of files 01 to 07, and a last read of file 07's rework:
  - **No curve is `right` for two tones.** The check found three that were: 3.0, 3.5,
    4.0 as a first tone and a second; 4.2, 3.7, 3.2, before another syllable, as a first
    and a fourth; and 4.7, 4.6, 2.2, 2.3, 3.4 as a second and a fourth. A first tone's
    range is now under 1.0, a second tone ends less than 1.0 below its highest point, a
    fourth tone's fall is measured from its peak to its end, and creak counts as low
    time. File 05 lists what keeps each pair apart. `near_best`, which let the tone
    expected pass when another fitted a little better, had nothing left to decide and
    is gone.
  - **An edge belongs to one band.** A verdict of `right` now needs every condition met,
    and a condition worded "under" or "less than" is missed at its edge. A syllable low
    for exactly `t3_low_share` of its stretch had been `right` as a second tone here
    while file 05 failed it.
  - **A syllable with nothing before it is judged from its start**, by
    `judge_from_first`. A brisk fourth tone said alone had lost its peak to a cut made
    for a neighbour that was not there.
  - **A provisional scale judges shape, and the shapes are stated.** No condition on
    height is applied to a scale centred on one recording.
  - **A neutral syllable is measured against the nearest full syllable before it**, not
    against another neutral one, and file 05 holds its clips to the same limit.
  - **Lining up is bounded**, by a limit on how far the path may stretch and a check of
    each syllable's own stretch, and the two voices are compared about their own
    averages.
  - **The scale.** The middle is taken with the tones weighed alike, so a run of third
    tones does not pull it down. The pool is carried between runs by `carried` rows, and
    starts again on a change of microphone. A practice recording does not feed it.
  - **A brisk syllable said as the clip ends is no longer dropped as the clip's tail.**
    A tail fades. Anything else is the learner.
  - **The proof rests on a hold-out**: labelled human recordings kept out of every fit
    and not sifted by the pitch check. It also names the model files, and for the sound
    scorer the lists of close sounds. While none holds, nothing spoken is judged.
  - **In flight.** A request names its attempt, and a reply nobody is waiting for is
    discarded. Catching up stops when a profile closes.
  - A take the core's gate refused is settled by the core, as `speech.gate`. A rescore
    against a clip that stands in for a lost one says so, in `reference_substituted`.
    Parts come in syllable order, and the syllables asked for are named by place.
    `voice_end` is given the prompt's time. What the default command assumes is said: a
    checkout, `uv`, and an environment made beforehand.
- After an independent read of that round:
  - **On a provisional scale a third tone is never `wrong`.** A correct low dip had a
    second tone's shape, and a correct low fall a fourth's, and each was marked wrong.
    Without height they cannot be told apart, so they are `unsure`. A stretch in creak
    for `t3_low_share` or more is no second tone.
  - **A stretch that ends in creak after it has already fallen** ends at 2.0 or lower on
    a set scale, so a fourth tone that falls into creak is no longer marked wrong for
    falling too little. On a provisional scale such a fourth is `unsure`. A confirming
    read caught the first wording, which applied to any stretch ending in creak and let
    a level tone pass as a first and as a fourth.
  - **Instants the trackers threw out are no part of a share.** Counted in, they let one
    curve pass as a second tone and as a third.
  - **The hold-out is kept out of every setting.** The tests that move `warp_max`, the
    middle and the provisional shapes run on the fitting side, and a proof counts how
    often the hold-out has been used.
  - **A tail fades all the way**, third by third. The test on halves dropped a syllable
    that was caught only as it ended.
  - A neutral syllable whose measure was not found is `unsure`. A check's row leaves
    the pool empty after a restart. A run that ends writes its pool out, through
    `speech_rest`. A stand-in for a lost clip says the same syllables, and the lost
    clip's voice and pace come from the prompt. The proof says what a recording of
    several syllables is lined up with. `align_cost_max` has a starting value, and the
    cost it limits a scale. `speech prove` runs at the overview's step 6, not in
    hands-on test 2.
- After a further outside review: a proof covers each kind of answer only where it holds
  `proof_min_cases` cases of that kind; `clips_hash` takes in a clip's spans and the
  other fields the scorer reads; models are installed before the proof; and the lesson
  engine puts no spoken question while the tone scorer has no proof.
- Consolidation, decided by the owner on 5 December 2026: the five kinds of proof
  become two. `isolated` covers a single syllable said alone and `connected` covers every
  other spoken answer, measured on any utterances recorded in two voices. A frame needs
  no second voice of its own. Rows of section 6 that still had unproven or down speech
  "recorded and stored unscored" now agree with 4.11 and 4.13: such a question is not
  put as a scored one.

## 07-lesson-engine.md

- First draft, after three research passes and one round of thirteen questions.
- After two independent reads of that draft, which raised 78 points between them:
  - **Checks.** A side marked `check` is now fully specified: all of a loop's checks come
    before it teaches, each step of an introduction belongs to a side, and a side that
    passed has its steps left out. Nothing about a word is confirmed until its last check
    is answered, since the first draft's `confirm` showed the picture that the next check
    asked for.
  - **`confirm`** shows the prompt and the answer, and another side of the item only
    where the learner has met it. The first draft showed every side, which put unmet
    characters in front of a learner who knew a word by ear.
  - **The order of turns** is stated as rules that give the run the text describes. The
    first draft's rules asked every question of the first two words before the third was
    met.
  - **Nothing in an introduction is a question.** The first repeat of a new sound is
    practice, and its `echo` comes later in the loop.
  - **Where a loop stands** can now be worked out: file 02 keeps the whole of what it
    returned in the loop's row, phrases included. The time away is tested whenever the
    learner next acts, and a loop never runs across two sessions.
  - **Carrying** is once, by the next loop, and is no longer claimed to cover skills that
    a finished loop could not ask.
  - **No written question before stroke order.** A phrase loop's new word is not written
    in it, and a met character whose stroke order was never introduced is traced.
  - **Neutral-tone sounds.** A frame's carrier is drawn with no character, since the
    content knows it only as a sound. `tone_pick` is not asked of a neutral-tone sound,
    because hearing two syllables gave the answer away. Its sound-part clip is a frame.
  - **Speech.** The reference of a question that plays no clip is the clip `audio_model`
    would play to correct it, as file 06 says, and that same clip is what `confirm`
    plays. The idle close, `voice_retake` and `expected` are named.
  - **Building** has a layout that fits: the ring has no wings, and the picture, the word
    and the slots stand at the centre.
  - **The pad** has agreed calls for a pause, for leaving and for a card.
  - **Review** names its purposes. A node opened from the map and a spelling lesson are
    runs of their own.
  - **Fields** keep a prompt to one answer by ear and by sight. A field's candidates come
    from named calls. A choice's thinking time runs to the lift.
  - **The verdict** is a square beside the answer, for the skill that was asked. The row
    under the stage shows each item as a whole.
  - Smaller: Escape in a typing context; fetching ahead by step; examples by way of
    answering; the settings table; `lesson.theme` removed until a night theme exists;
    build steps tagged by the overview step at which each can first be checked.
- After the outside check of files 01 to 07, so far as it bears on this file:
  - **A question is checked for whether it can be played** before it is asked, and one
    that cannot is deferred with file 02, so that review does not hand it back for ever.
    The closing question, the opening checks and review each have a stated empty case.
  - **What each build step can teach, ask and capture** is a table, and a profile begun
    before the pad exists gets its stroke order and written questions later.
  - **A wrong word in the right tone.** A word's spoken skills are proved only while its
    heard ones are. The prompt of a spoken answer holds the reference and exactly what
    the scorer is given.
  - **Patterns.** No two strips in a field are drawn alike. What a pattern's standing
    claims is stated, and is less than understanding.
  - **Follow-ups** are coaching and earn no proof. A missed question is never asked again
    in the very next turn.
  - **After a crash** a loop takes up at the start of a turn, the same whichever side of
    a `confirm` the crash fell.
  - **The core decides what a touch chose**, and every report from the web view names its
    step. Digit keys choose where the trackpad cannot.
  - **The verdict** is two squares that stay, not one that changes.
  - `sound_pick` with one recording is practice. The clocks are compared by a round
    trip. `slip_max` is a share of characters.
- After a confirming read by two fresh reviewers, 67 points between them:
  - **A recap is recorded**, so that a loop closed in the middle of one takes it up
    rightly. A lesson left alone pauses itself, and a loop still open keeps its session.
  - **A follow-up is not a turn.** Turns are counted, and the lone-item case, where a
    first question does follow its introduction, is named.
  - **`tone_pick`** is declared by the tones the learner has met and waits until there
    are two, so the first loop of 女 and 好 has 26 questions and not 28.
  - **`sound_pick`** is evidence only against another recording, which for now means a
    neutral-tone sound on two carriers; elsewhere it is practice and is never put in
    answer to a skill that is owed.
  - **A passed check** leaves out only what the check covered: parts beneath a character
    are still introduced.
  - **Escape** is the lesson engine's to read, not the pad's. The core is handed the
    touches, and counts one only if it began after its step was shown.
  - **Settings of the installation** have their own two commands.
  - A mix-up drilled in review is coaching. A contrast with no pair shows one phrase. A
    question is one frame, never several. Fetching ahead is two turns. Digit keys choose
    on the ring only.
- After a last independent read of the rework, which raised 22 points, and the second
  outside check of files 01 to 07:
  - **`sound_pick`** that could not be evidence is asked only as coaching after a `pair`,
    and is stored as a `diagnosis`. It had been given two contexts.
  - **The closing question is the loop's last**, and is marked in its prompt, so that a
    restart does not ask it twice. A recap that was broken off goes on under its own
    mark, and the latest recap decides whether the loop takes on anything new. What
    counts as a turn can be read from the record.
  - **A deferral lasts until something more is met**, not until the profile is closed.
  - **Skills waiting for proof** are asked again in review, as `unproved`.
  - **A piece shown with a meaning, with no word the learner has met**, has its own
    closing step and is written from its picture: a hinted piece, and a character whose
    word could not come with it. A piece whose picture a met word shares is not asked to
    be written alone. A wrong guess that chose a hinted piece's picture hands it back to
    the piece.
  - **A cancelled touch chooses nothing.** An answer still being scored when a run is
    left is stored unscored.
  - `lesson_more` takes the step and the place, and `lesson_credits` is added. The prompt
    names what a drilled question was set beside. A gap's phrase runs on into further
    columns. A mark made in an `origin` step names the form on the stage. The "don't
    know" control reads 不知道, not 不. `gap_build` is only for a character that can be
    built. A `spelling` step puts one shape over the two characters of 哪儿.
  - Smaller: the stage is laid out from `lesson_offer` and corrected by the first touch,
    in the checks as in the text; a loop's own checks are no longer called opening
    checks; the key table lists the digits and what Escape does to a card; `tone_pick`
    has its rows in the table of right answers; `sound_pick` gives no fluency
    observation.
  - Following the other files' own fixes: `pad_finish` is passed when the prompt reached
    the screen, since the pad cannot see it; a built answer's guess chance is the figure
    `build_begin` returns, which leaves the arrangement out for a character written
    against its diagram's usual order; `spell_next` may return one word alone; a
    contrast partner made by leaving a word out is a phrase with no pattern and no
    question of its own; a picture
    names a word only where the concept is that word's first meaning; `voice_end` is
    passed the prompt's time; a repeated sound or word is recorded and not scored; a
    spoken answer is not judged while the tone scorer has no proof.
- After three independent reads of that round, and a confirming read of the fixes: a
  picture is handed back without a sound wherever its character has no word the learner
  has met, not only where it has no word at all; `against` is also written after file
  04's own side-by-side showings, and `for` on a contrast put through a character; the
  time away has one clock, the learner's last key or touch, and runs through sleep; a
  lesson that pauses itself is already `recap_after` old; rule 5 has a tie-break; review
  ends when the stream runs dry; a spoken answer's `reference` is written with its voice
  and pace; `speech_rest` is called when a run ends; a pattern does not wait for a
  held-back word, and is recorded without it; all frames play in turn only in the
  `sound` step of an introduction.
- After a further outside review of the files as they then stood:
  - **A loop checks a side with one question.** By ear or by sight a right answer is a
    sign, not proof: the side is presented briefly, the item is named as taught, and the
    loop's own questions do the proving. Three checks with nothing confirmed between
    them had been counted as three guesses and were one.
  - **A choice's prompt names its right place**, so that an old choice can be checked
    from the record alone.
  - **What is read from the record and what is worked out afresh** is said: a loop reads
    its attempts as first stored, asks the present for what is proved and what can be
    asked, and a carried item is worked out against the installed build.
  - **A deferral says what would lift it.** No spoken question is asked while the tone
    scorer has no proof or the service is down for the session.
  - **A first spelling question cannot be lost**: sounds waiting to be asked are reason
    for the spelling offer.
  - A spoken guess chance counts every accepted saying. A question asked again soon
    takes other pictures. A question through a phrase is fixed by phrase, word and
    place. A strip's first-meaning pictures are a stated limit. The left half is empty
    when what is left cannot be taught in this build.
- Consolidation, 5 December 2026: a touch taken back while building is not counted as
  `changes` (4.3). The general rule had counted it, against the table of 4.4, file 04
  and file 00.
