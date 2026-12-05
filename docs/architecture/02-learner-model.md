# 02 Learner model, scheduler and profiles

Shared names come from [00-contracts.md](00-contracts.md); the graph it reads is defined in
[01-knowledge-graph.md](01-knowledge-graph.md). This file defines how the program works out
what a learner knows from how they interact, what it proposes next, and how each learner's
state is stored.

The program behaves like a patient native speaker: it listens to what the learner struggles
with, never assumes knowledge, never locks anything, and builds each new thing from what is
already known.

Decisions taken for this module, over four rounds of questions and a fifth after two outside
reviews of the first draft:

| Topic | Decision |
|---|---|
| Two measures | Memory (will you get it right) and fluency (how fast and cleanly). Correctness decides known; speed and cleanliness decide confident. Fluency fades with disuse and has no finish line. |
| Passive | Everything is inferred from interaction. The learner is never asked to rate themselves. |
| Tries | Up to three tries per question. Only the first decides whether it counted as known. |
| Guessing | An item counts only when the chance its correct answers were all guesses is under one percent. |
| Strength, not days | What the program offers next depends on how strongly an item is recalled and how fluently, never on a number of days waited. A learner who takes something in at once moves on at once. |
| Words lead | A loop teaches words, or one pattern. A word brings whatever it needs that the learner has not met: characters, their parts, sounds. Those are never lessons on their own. |
| Shape-only pieces | A piece with no sound and no meaning is introduced inside the character that contains it and is never asked on its own. |
| Grammar words | Form first, in an ordinary loop. Use second, in the phrase loop for a pattern. What stands in for understanding, that the pattern's phrases are followed, is tracked on the pattern. |
| Handwriting | A character written inside a word counts as a direct answer for that character. Each part of a character moves by its own score. Stroke order is part of being right. |
| Indirect evidence | Kept separate from direct answers and weaker. Wholes credit parts, failed parts debit wholes, producing credits recognising, and repeated passes light the structure beneath an item. Closeness of meaning gives no credit. |
| No assumed knowledge | No question about prior knowledge. Cold checks find the learner's edge, per skill family and per tier or domain. Position alone never marks anything as probably known. |
| Budget | Each loop may contain a limited number of unfamiliar elements, sized by recent recall of the same kind and by how much is still unsettled. |
| Default path | Automatic: most useful words per unfamiliar element; neglected items rise in priority; basic characters first, outward to colloquial Mandarin. |
| Steering | The learner sets destinations and the program routes through what is missing. |
| Not gated | Nothing is mandatory or locked. The learner can always ask for new material, skip review, or attempt any item. |
| Review | Open-ended and optional: due items, then mix-up contrasts, speed practice and cold checks ahead. |

## 1. Purpose and boundaries

**Owns**

- Profiles: creating, switching, duplicating, archiving, exporting, importing and deleting
  the per-learner folder, and the schema of `user.db`.
- Storing attempts, their companions and the learner's own choices.
- Interpreting attempts: what counted, the grade given to the memory engine, the fluency
  observation, indirect evidence, mix-ups.
- What has been met, and memory, fluency and confidence for every node and skill, with their
  roll-ups.
- What to propose next: the allowance, the default path, routes to destinations, cold
  checks, the review stream.
- Rebuilding all derived state by replay, refitting the memory engine to the learner, and
  simulated learners for testing.

**Leaves to others**

- Running an exercise, its pass mark, its guess chance, its unit of work and which signals
  it produces (file 07). The lesson engine asks this module *what* to practise and decides
  *how*.
- How a loop is presented and in what order its steps run (file 07).
- Scoring of handwriting and speech, including how strictly stroke order counts (files 03
  and 06).
- How confidence is drawn (file 08). This module supplies the values.
- Structure, readiness and usefulness inputs such as frequency (file 01).

## 2. Data it owns

Everything lives in the profile folder defined in file 00 section 8.1. `user.db` has two
kinds of table.

### 2.1 The lasting record

Append-only. A row is added once and never edited or removed. Every row in every lasting
table takes the next number from one counter, `seq`, so the whole record has a single order.

| Table | Holds |
|---|---|
| `session` | `session_id`, `started_at`, `content_version`, `app_version`. Written when the session starts. `learner_record_attempt` stamps each attempt with the session it falls in. |
| `loop` | `loop_id`, `session_id`, `kind` (`block` or `phrase`), `started_at`, `asked_by` (`program` or `learner`), the whole of what `learner_request_loop` returned (its items in order, what each brought, which sides to teach and which to check, the nodes marked `keep`, the phrases of a phrase loop, the words to present again, and the carried items with their skills still unasked), the allowances in force and the cost charged. Written when the loop starts, so that the loop can be read back at any time (`learner_loop`). |
| `attempt`, `attempt_part`, `rescore`, `rescore_part`, `calibration` | As defined in file 00 section 6. |
| `event` | `event_id`, `at`, `kind`, `node_id`, `data`. The learner's choices and the program's teaching acts (below). `event_id` is a UUID of version 7, like an attempt's, so no two events of any two profiles share one. |
| `params` | `params_id`, `family`, `engine`, `values`, `fitted_at`, `basis`. Every set of memory-engine parameters ever fitted. |

A new session starts with a profile's first row, and with the first row of something the
learner did that is written more than `session_gap` after the last such row. What the
learner did is an attempt, or an event of their own choosing. Rows the program writes by
itself, a rescore, a parameter set adopted or a calibration carried forward, neither
start a session nor keep one going: a rescore written in the middle of a long break must
not join the two sides of it. The gap is counted in wall time, which runs while the
machine sleeps. Closing the program and opening it again inside that time continues the
session. A row written by a loop that is still open stays in that loop's session,
however late it comes. A new session also starts when the content version or the app's
version has changed. So a loop, which file 07 resumes only within `session_gap`, never
runs across two sessions.

`user.db` holds nothing that identifies the profile and nothing that is edited in place. The
profile's ID and creation date live in `profile.json` (file 00 section 8.1), so duplicating
or importing a profile changes no row. The schema version is SQLite's own version number
for the file, which the migration tool keeps.

Event kinds:

| Kind | Meaning |
|---|---|
| `introduced` | A node was taught in a loop. This is exposure, not an answer. `data` names the loop, and for a character or part says whether its stroke order was traced (4.5). |
| `recap` | A loop that was left, or that carries items, began by asking them again (file 07). `data` names the loop and the items to be asked. |
| `recap_ended` | The recap finished. `data` names its mark, the loop, any items skipped and whether the remaining introductions may go ahead (file 07). |
| `loop_ended` | A loop finished, or was left unfinished. `data` names the loop, says which of the two (`completed`), and lists the items it held and did not introduce (`left_out`). |
| `destination_set`, `destination_cleared` | The learner chose or dropped a destination. |
| `restart` | The learner asked to start over on a set of nodes and skills (section 4.16). |
| `restart_cancelled` | The learner took a named restart back. |
| `params_adopted` | A fitted parameter set came into force. |
| `preference_changed` | A setting changed. |
| `flagged` | The learner marked a picture, a clip, an earlier form or a character's strokes as seeming wrong (section 4.13). `data` says what was marked, fully enough to find it again after the content has been rebuilt: the asset's ID, or none for strokes; its role (`picture`, `clip`, `origin_form`, or `strokes`); the `source` and `source_ref` of the asset's row as they then stood; and the content version. |
| `spelled` | A word's pinyin spelling was shown for the first time (file 04). |

### 2.2 Derived state

Rebuilt from the lasting record by replay (section 4.15). Safe to delete.

| Table | Key | Holds |
|---|---|---|
| `exposure` | `node_id` | Whether the node is met, and whether by being taught or by being shown, with the skill it was shown through. For a character or part, whether its stroke order has been introduced (4.5). |
| `state` | `node_id`, `skill` | `status`, the memory engine's three state values, `last_direct_at`, `direct_count`, `lapses`, `guess_left`, the sessions the current run of correct answers spans, the phrase IDs in that run for a pattern skill, `known_at`, `params_id`. |
| `fluency` | `node_id`, `skill` | The item's pace record, kept as a time, and the kind of device it was made with (4.6); `last_at`; count of observations; count of fluent ones. |
| `indirect` | `node_id`, `skill` | Accumulated indirect credit from −1 to 1, `updated_at`. |
| `mixup` | `node_a`, `node_b`, `skill` | Count and last time the learner gave one for the other; how many times the pair has been drilled since, and when it last was (4.12). |
| `baseline` | `skill`, `device` | The learner's fluent thinking time and fluent working rate, and how many answers they rest on. For `write` and `assemble`, one per kind of input device, which is the attempt's `device` signal (file 00 section 5.6). |
| `allowance` | `kind` | Current allowance for shapes, sounds and meanings, and the smoothed recall behind each. |
| `edge` | `family`, `scope` | Where the edge search stands: furthest pass, nearest failure, checks used (4.11). |
| `prior` | `family`, `scope` | Running estimate of how likely an unmet item is to be known already. |
| `eligible` | `node_id` | The loop count at which a word or pattern first became a candidate, for the ageing rule. |
| `preference` | `key` | Current value of each setting the learner has changed. |
| `replay` | | Rules version, content version, parameter sets in force, the last `seq` applied, and whether the last rebuild completed. |

A **scope** is a tier (`tier:1`) or a domain.

## 3. Interfaces

### 3.1 Profile commands (UI)

`profile_list`, `profile_create`, `profile_open`, `profile_rename`, `profile_duplicate`,
`profile_archive`, `profile_export`, `profile_import`, `profile_delete`,
`profile_guest_start`, `profile_guest_end`.

### 3.2 Learner commands (UI and lesson engine)

| Command | Returns |
|---|---|
| `learner_propose()` | The available loop and review batch, including review that contains only extra practice. Each has a reason code. One available activity is marked as suggested, or the opening checks on a new profile. The loop is absent with `all_met` when nothing is left to teach, held-back words apart. It is absent with `waiting` when what is left needs a teaching capability the lesson engine lacks (4.10). |
| `learner_request_loop(kind?, asked_by?)` | The loop's items in teaching order, what each brings, which sides to teach or check, the `keep` nodes and the skills through which they were shown, the ordered phrases, the grammar question's candidate occurrences (4.10), refreshers, carried items resolved against the installed build, and the charged cost. `asked_by` records whose choice started the loop. When the requested kind is unavailable, the other kind is returned with a reason if it is available. An empty result uses the same `all_met` and `waiting` distinction as `learner_propose`. |
| `learner_review_next(n, exclude?)` | The next batch of at most `n` things to practise, filtered by the optional list of rejected contexts for this scan. Each has a node, a skill, a purpose (`due`, `unasked`, `unproved`, `mixup`, `speed`, `ahead` or `edge`), an `owed` flag and its ordered prompt contexts (4.12). A mix-up also names its partner. A live ladder search precedes other checks in its section and is the only review on a new profile. An empty batch means there is currently no offer with those filters. |
| `learner_cold_check(node, skill?)` | The check and its ordered prompt contexts for a node the learner opens. A node asked through a whole starts with its commonest ready host. |
| `learner_record_attempt(attempt, parts)` | Stores the attempt and its parts, stamping it with the session and the content version, and updates state. Returns the confidence of the attempt's node and skill before and after, whether that skill is now proved, and a follow-up if one is warranted. |
| `learner_record_rescore(attempt_id, result, parts)` | Appends a rescore and its parts for an attempt already stored: one stored unscored and scored later, or one scored again by a newer scorer. Starts the rebuild of 4.15. |
| `learner_mark_introduced(loop, nodes)` | Records that the loop has taught these nodes, brought concepts included, and for each character or part whether its stroke order was traced. A node the loop presents again, as a refresher or after a missed recap (file 07), is named again (4.2). |
| `learner_end_loop(loop, completed, left_out)` | Records the end of a loop: whether it ran to its end, and the items it held and did not introduce, which are candidates again. |
| `learner_mark_recap(loop, items)` | Records the start of a recap and returns its event ID for the question prompts. |
| `learner_finish_recap(loop, recap, skipped, allow_new)` | Records one `recap_ended` decision per mark. A retry returns the recorded decision. File 07 uses the returned decision before planning additional introductions. |
| `learner_loop(loop?)` | The loop as planned, its `introduced`, `recap` and `recap_ended` events, its original attempts in recorded order, and whether it has ended. With no ID, the newest open loop if any. |
| `learner_set_askable(skills)` | The skills with a generally available exercise. The engine excludes disabled skills and records the current set in memory across runs. A capability shared by only some questions of a skill is checked on the individual prompt. |
| `learner_defer(node, skill, until, context?)` | Excludes the named prompt context from proposals and review batches until the cause changes. Omit `context` only for a cause shared by every prompt for the pair. The causes and their expiry are defined in 4.12. Deferrals are in memory and affect offers only. |
| `learner_undefer(until)` | Clears deferrals for a cause that changed, such as restored sound, a changed stage layout or renewed speech assessment. |
| `learner_exercises_seen()` | The exercise types that appear in the attempt record, so that file 07 can tell the first use of each. |
| `learner_confusables(node, skill, n)` | Items the learner has mixed up with this one, then the graph's lookalikes and close sounds, and then, where more are asked for, other met items of the same kind that are not firm for the skill. For use as contrasts and wrong-answer choices. Every item returned is met. |
| `learner_set_destination(node)` | The route to it and what is missing on it. |
| `learner_clear_destination(node)` / `learner_destinations()` | Drops one destination; lists those active. |
| `learner_restart(nodes, skills)` / `learner_cancel_restart(event)` | Starts over on part of the graph; takes a restart back. |
| `learner_flag(node, asset)` | Records that a picture, a clip or an earlier form seemed wrong, or, with no asset, a character's strokes. It reads the asset's role, source and source reference from the content, through file 01's `asset`, and keeps them in the event (2.1). Changes nothing else. |
| `learner_mark_spelled(words)` | Appends a `spelled` event for each previously unseen word after file 07 acknowledges its display. Repeating the acknowledgement leaves one event per word. |
| `learner_calibration(id?)` / `learner_record_calibration(row)` | With no ID, the voice calibration in force, or, while none is, the newest provisional row. With an ID, that row, so that an old attempt can be scored on the scale it was made under. The second appends one. Rows are never changed (file 06). |
| `learner_attempt(attempt_id)` | One attempt as stored: its record, its parts, and its newest rescore where it has one. |
| `learner_unscored(capture_kind)` | Attempts of that capture kind with no scorer on the attempt or any rescore, oldest first. Excludes practice and "don't know". File 06 filters the returned speech rows by current proof coverage before backfill. A take marked `speech.gate` has already been settled. |
| `learner_confidence(node)` | Whether the node is met, and how: taught, or shown through which skill. Whether its stroke order has been introduced and whether its spelling has been shown. Per skill: status, memory, fluency, confidence, whether it is proved, whether it is firm, and the adjective step. A value that rests on inference alone carries a mark (4.8). |
| `learner_confidence_map(view, nodes)` | One value per node for a view: `reading`, `writing`, `oral` or `combined`, with the same mark on a node whose value rests on inference alone. |
| `learner_rollup(target)` | The share met and the average confidence of what is met, for one target (4.8). Where there is nothing to average it returns no average, and says so. |
| `learner_frontier(max_cost)` | The unmet words and patterns closest to what the learner has met, each with its cost, for the map. |
| `learner_unsettled()` | What is still unsettled, for the program to show when a loop is small. |
| `learner_preference_get(key)` / `learner_preference_set(key, value)` | Reads a setting; changes one, recording the change as an event. This is how any module asks whether the pinyin tool is on. |

### 3.3 What this module calls

The `graph` crate (file 01): `content_version`, `tiers`, `narrower`, `concepts_in`,
`full_form`, `node`, `prerequisites`, `dependents`, `parts`, `wholes`, `strokes`, `frames`,
`spelling`, `words_using`, `sounds`, `words_said_with`, `close_sounds`, `lookalikes`, `hint`,
`meanings`, `words_for`, `kinds`, `near`, `phrases_for`, `phrase`, `contrasts`,
`tier_nodes`, `asset`, `replaced_by`.

Every walk of what a node needs goes through `prerequisites` and `dependents`, which follow
that relation as file 00 section 3 defines it. The spread of evidence is the one walk that
does not: it follows containment only, never `form_of`, and so uses `parts`, `wholes`,
`spelling`, `words_using`, `sounds` and `words_said_with`. `strokes` gives the reference
stroke length that handwriting is timed against (4.6). `near` is used only to order cold
checks.

The developer tool `learner rescore` (3.4) also calls the scorers themselves: `ink_score`
(file 03), `build_score` and `spell_score` (file 04), and `speech_score` (file 06).
Nothing else in this module scores an answer.

### 3.4 Developer tools

`learner replay` (rebuild derived state), `learner simulate` (section 4.18), `learner refit`
(force a refit, section 4.3), `learner flags` (export the learner's `flagged` events, each with its
own ID and all that it holds, as a file the pipeline's review pages read; the pipeline
keeps the IDs it has taken, so a flag exported twice is taken once, file 01), `learner rescore` (run the current scorers over
saved captures and saved responses, and append a rescore for each attempt whose result
changes), `learner speech` (over the profile's spoken attempts, the share of each verdict
and the share with a retake, which file 06 holds to a limit), `learner captures` (how
many captures no attempt names, and how much room they take, section 4.17), `learner loops` (for each
loop: who asked for it, how long it really took, worked out from the times of its own rows with any gap
longer than `loop_idle` left out, how many questions it asked, whether it ran to its end,
and what it left out; file 07 holds a loop to about ten minutes by these figures).

## 4. Internal design

### 4.1 Layers

```
attempts and events (lasting record)
   → interpretation (4.2)
   → memory engine (4.3)        → proved, known, firm (4.4)
   → what has been met (4.5)
   → fluency (4.6)
   → indirect evidence (4.7)
   → confidence and roll-ups (4.8)
   → what to propose: allowance (4.9), path and loops (4.10), cold checks (4.11),
     proposals and review (4.12), follow-ups (4.13), destinations (4.14)
```

Each layer reads only the ones above it. Everything below the first line is derived.

Every number below marked as a setting is a named starting value in section 4.19, to be tuned
against simulated learners and then against real use.

### 4.2 Interpreting an attempt

Only the first try at a question is evidence. Tries two and three are recorded as
corrections and change nothing in memory; the lesson engine asks a failed item again later in
the same loop, and that later question's first try is new evidence.

**One question can give several direct results.** The first is about the node the question
names. Others come from attempt parts marked `whole` in file 00 section 6: a node the
learner produced in full as part of the answer. The case that matters is a character
handwritten inside a word. Each such character gets its own first try for `write`, judged by
its own score and timed by its own strokes. Without this, a character that only ever appears
inside longer words could never become known for writing. Building from parts needs no such
rule: a word is built as one question for each of its characters (file 04).

Parts not marked `whole` (a part inside a character, a syllable inside a spoken word) give
indirect evidence only (4.7).

**The same node twice in one answer.** A word may hold one character twice, as 妈妈 and
爸爸 do, and a character one part twice, as 朋 does. The scorer then returns two parts
that name the same node and skill, told apart by their place, `ord` (file 00 section 6).
They are one piece of evidence, not two.

- For a direct result, the node is right only if every one of them is right. Its score is
  the lowest of them, its thinking and working times and its units of work are their
  sums, and the memory engine is given one first try.
- For indirect evidence (4.7), the lowest score is used, once.

The memory engine accepts one of four grades: `again` (not right), and `hard`, `good` or
`easy` (right, with decreasing effort). Grades are internal and never shown.

For a first try:

| Outcome | Memory grade | Fluency |
|---|---|---|
| Wrong, or "don't know" | `again` | No observation. Speed of a wrong answer is not evidence. |
| Correct | `hard`, `good` or `easy`, by struggle | One observation. |
| Unscored: no scorer could run, the speech scorer could not tell, or the recording could not be judged at all, which the microphone's gate reports as `speech.gate` with the verdict `unusable` (file 06) | None | None. The attempt is kept for later scoring. It has no parts, so nothing is learned about its syllables either. It is no first try for any rule of this file: no status changes, no count moves, and the skill stays unasked, or due, as it was. |

For handwriting, correct includes stroke order and direction. A character with the right
shape written in the wrong order is not a correct answer (file 00 section 5.7; file 03 sets
the tolerance). It is recorded as an order error, so the correction shows the order.

Struggle is measured on correct answers only, from the passive signals:

- **Pace ratio**: the time taken divided by the time expected at the learner's own fluent
  pace for that skill (4.6). Hesitation of any kind lengthens it.
- **Marks**: changes of mind, undone strokes or parts, replays, and restarts (a restart
  counts double). Pauses are not marks. They are already in the time. A retake of a
  spoken answer (file 06) is not a mark either: it is the room's doing. For handwriting, a
  character that passes with a grade below `neat_mark` counts one mark: acceptable but
  rough is not clean.

| Grade | Rule |
|---|---|
| `easy` | Pace ratio at most `easy_pace` and no marks. |
| `good` | Pace ratio at most `good_pace` and at most `good_marks` marks. |
| `hard` | Any other correct answer. Slow and correct lands here. |

Limits and exceptions:

- In the loop that introduces an item, a first try is graded at most `good`. An answer given
  moments after seeing the item is partly echo. A loop introduces an item when it has an
  `introduced` event for it. That is the loop that first taught it, and also any later
  loop that presented it again, as a refresher or after a missed recap (file 07).
- Signals never turn a correct answer into `again`, and never rescue a wrong one.
- An interrupted answer (file 00 section 5.6) keeps its correctness and loses its timing. If
  correct it is graded `good` and gives no fluency observation.
- So does a spoken answer with a retake (file 06). The take that was set aside was a
  rehearsal for the one that was kept, and the wait between them was not the learner's.
- So does a right answer given by `sound_pick`. Its tiles have to be heard before one can
  be chosen, so its time measures listening and not knowing (file 07).
- An attempt with the context `practice`, such as a traced or guided character, is stored
  and never interpreted.
- An attempt with the context `diagnosis`, a follow-up or the question after a mix-up is
  shown, is a correction (4.13): it gives no grade and no proof.

**Effort is counted twice, on purpose.** A slow, hesitant right answer gets a lower grade,
so its memory grows less, and it also gives a long fluency observation. The two answer
different questions: how long the memory will last, and how readily it comes now. The
memory engine was built to be told how hard a recall was. File 00 says that correctness
alone decides whether an answer counts as right, and effort never changes that. Section 7 records the risk that a learner who is slow and sure is held back by
this, and what would be done about it.

### 4.3 Memory engine

One memory state per node and skill, run by FSRS through the `fsrs` Rust crate.

- **Input**: direct first tries only, as a grade and the time since the previous one, in
  fractional days so that repeats inside one session are modelled. The crate's call that
  takes whole days is not used.
- **Memory now** is the engine's recall probability for the state at the present moment.
  This is the only thing taken from the engine. The program does not use the engine's own
  next-review dates.
- **Due** is a test made at the present moment, not a stored date: a skill with direct
  history, on a node that is met, is due when its memory, adjusted by indirect evidence
  (4.7), is at or below `target_retention`. A node that has gone back to unmet is taught
  again, not reviewed. A skill that has never been asked is not due. Where it belongs to
  a taught node it is **unasked**, and 4.12 says where it is asked.
- **Version**: the 34-parameter form (FSRS-7), which is also the crate's default. The
  crate's source shows that the 21-parameter form rounds elapsed time to whole days, so a
  repeat after two minutes and one after eleven hours look the same to it. The 34-parameter
  form keeps fractions of a day and has a fast-fading component for exactly this. All three
  state values it uses are stored.
- **Parameter sets**: one per skill family, and one for the tool skill `spell`, which
  belongs to no family. All start from the engine's defaults.
- **Refitting to the learner** is automatic and silent. When a family has at least
  `refit_min_reviews` direct first tries, and no more often than every `refit_days`, a
  background task fits new parameters on the older four fifths of that history and compares
  them with the current set on the newest fifth. The new set is adopted only if it predicts
  those answers better. Adoption is an event, followed by a replay.
- **One set at a time.** The newest adopted set for a family is applied to that family's
  whole history. Earlier sets stay in `params` as a record, and so that an adoption can be
  reversed by adopting an earlier one again.

Indirect evidence never enters the engine. Feeding it guesses about parts would corrupt the
history it is fitted to.

### 4.4 Proved, known and firm

Three standings, all per node and skill. None of them counts days.

`guess_left` starts at 1. Each correct first try multiplies it by the attempt's
`guess_chance`. A wrong first try resets it to 1.

- **Proved**: `guess_left` is under `known_guess_limit`, with the additional requirements
  below where they apply. One clean handwritten answer proves an item. Recognition needs
  three independent right answers on fields of eight pictures, and more on smaller ones.
  For speech, file 07 declares the chance from the accepted readings at the syllables
  judged. For one accepted reading the factors are one quarter per full tone and one half
  per neutral syllable. Thus one full-tone syllable needs four right answers, two full-tone
  syllables need two, and 妈妈 needs three.
- **A word's spoken skills lean on its heard ones.** A spoken answer in the right tone
  does not show which word was said. So `speak` on a word counts as proved only while
  `listen` on it is proved, and `read_aloud` only while `read` is. A grammar word, which
  has neither, and a sound, which is repeated and not recalled, are proved by the guess
  rule alone. Without this, a learner who said some other syllable in the right tone four
  times over would be credited with the word.
- **Answers that cannot differ are one observation.** Where a cold check of one node and
  skill is asked again with nothing confirmed in between, a learner who chose by luck
  chooses the same again. Only the first right answer of such a run multiplies
  `guess_left`. Three checks on one field of eight pictures had been counted as one
  chance in 512, and a guesser passes them one time in eight. File 07 therefore asks a
  side's check once (4.11).
- **A pattern is proved through two phrases.** For each skill keep the distinct IDs of
  its own phrases in the current run of correct first tries, using the phrase recorded
  for each answer. Clear the set with the guess product on a wrong first try or restart
  of that skill. Proof requires both two IDs and a product under the limit. Extra
  correct answers through either phrase still lower the product after the second ID.
- **Known**: the item was proved by a run of correct answers that spanned at least two
  sessions. It has been recalled after a break, not only echoed. Known is earned once and
  kept: a later wrong answer lowers memory and ends the proof, and does not undo it. For
  a pattern the proof itself already needs two different phrases of its own (above). A
  contrast partner that file 01 made by leaving the pattern's word out has no pattern,
  and is not one of the two.
- **Firm**: proved, and confidence (4.8) is at least `firm_floor` right now. Firm is about
  the present. An item answered quickly and cleanly is firm at once; one answered slowly is
  not; one left unpractised stops being firm as its memory and fluency fade.

**Waiting for proof.** A skill that is not proved, and whose last first try was right,
has been answered right at every first try of its present run and not yet often enough
to rule out luck. It needs more right answers, not more time. The review stream asks it
again after a gap (4.12), and it is not counted as unsettled while its memory holds
(below).

**What a standing claims** is what its questions could show, and no more (file 00 section
4, file 07 section 4.4). Whatever builds on a standing may rely on that much only.

- A word's `speak` or `read_aloud`: its tones were produced, and the word itself is known
  by ear or by sight. Not that its consonants and vowels were said rightly: nothing
  judges those until file 06's sound scorer is proven and switched on.
- A sound's `listen`, for a sound with a tone: its tone is heard. Not that it is told
  from another sound in the same tone. What shows the learner's ear for consonants and
  vowels is a word's `listen`, whose fields hold the words that sound close to it.
- A pattern's `listen` or `read`: phrases of the pattern are told from their neighbours.
  Not that the construction is understood.

What each is for:

| Standing | Used for |
|---|---|
| Proved | Counting a node as met without teaching it (4.5). Which answers set the learner's fluent pace (4.6). |
| Known | The status shown in an item's detail view. Nothing is withheld for lack of it. |
| Firm | Which words a phrase may use (4.10). How much is unsettled (4.9). |

Status, stored per node and skill:

| Status | Meaning |
|---|---|
| `none` | No direct first try in force, and too little indirect credit to say anything. |
| `inferred` | No direct first try in force, and indirect credit of at least `inferred_min`. Probably known. Where a question can reach the node it awaits a direct check. Where none ever can (4.8), this is as far as its status goes. |
| `learning` | At least one direct first try in force, and not yet known. |
| `known` | As defined above. |

"In force" means since the last restart that names the node and skill (4.16).

| Event | Change |
|---|---|
| First direct first try that was scored, right or wrong | `none` or `inferred` → `learning`. An unscored try changes nothing (4.2). |
| A proving run spans two sessions | → `known` |
| Wrong first try | `guess_left` resets. Status stays where it is. The item is not proved, and so not firm, until it is proved again. |
| Indirect credit crosses `inferred_min`, with no direct try in force | `none` ↔ `inferred` |
| Restart | → `none` |

A node is **unsettled** when it is a met word, character, sound or pattern with at least one
practised skill that is not firm. Two things are left out of this count.

- The tool skill `spell` (file 04): struggling with pinyin never shrinks a lesson.
- A skill that is only waiting for proof, for as long as its adjusted memory is above
  `target_retention`. Nothing about it is shaky: every answer so far was right, and what
  is missing is the program's own asking. Counted, such skills would pin every allowance
  to its floor within a few loops, since a spoken skill needs from two to seven right
  answers and a loop asks one. Once its memory has faded to the point of being due, and it is
  still not firm, it counts like any other.

Each skill is separate. Reading a word well says nothing about writing it.

### 4.5 What has been met

Being met is a fact about a node, not about a skill. It answers one question: would this be
unfamiliar if it appeared in a lesson?

A node is **met** when either of these holds:

- **Taught.** It has an `introduced` event in force. The lesson engine names every node a
  loop actually presented. An item is shown whole, so everything it needs is in front of
  the learner, and the lesson engine names all of it. A needed node that was already met by
  being shown is not taught again in what the learner has proved of it. It appears in its
  place inside the item, is named with the rest, and so becomes taught as well. What was
  not proved is still taught: a character shown only through reading or building has been
  recognised and never written, so it gets its stroke order, traced, when the item's
  writing is taught. A taught item can therefore never be left resting on something that
  later goes back to unmet.
- **Shown.** The learner has proved it without being taught. A proved skill meets its own
  node and, with it, what the answer necessarily involved:

  | Proving | Also meets |
  |---|---|
  | A word, for `read` or `read_aloud` | Its characters |
  | A word or character, for `write` or `assemble` | Its characters and every part beneath them |
  | A word, for `listen`, `speak` or `read_aloud` | Its sounds |

A concept is met when an `introduced` event in force names it, or by proof through its
recorded picture. A word's proving answer can meet the concept of its own meaning
  picture. A character's or part's `read` proof can meet the concept of its own hint
picture. In a choice this is the concept at `prompt.field.answer`. For other answers it
is the picture recorded as the target's cue in `prompt.pictures` (file 07). Credit
applies only to a direct result for that picture's target. Without a recoverable target
picture the answer can still affect the skill and its forms. Resolve retired concept
IDs through file 01's explicit `replaced_by` mapping during replay.
Credit the recorded cues in the correct first tries of the proving run. The exposure
then lasts with that proof or the known standing it earned, like other shown exposure.
An old row with no saved answer place or explicit cue may use an unambiguous direct
target picture established by its own fields. A current graph lookup alone cannot
supply the cue.

- The picture is the one actually used. Promoting a different sense to rank zero
  cannot confer exposure to that sense from an old answer.
- A hint is not met because the piece that carries it was written. Writing 脑 from the
  picture of a brain shows that 月 can be written in it. It shows nothing about the flesh
  that 月 hints at there: that picture was never seen. The part's form is credited, and
  the hint stays to be presented by the next item that brings it.

Because a taught hint is recorded on its concept, one that had no picture when
its piece was taught (which file 01 held back) has no `introduced` event and stays unmet
when its picture arrives in a later build, even across a full rebuild, until the next item
that uses the piece brings it. The link case is its own because file 01
records, on the link, the meaning a part carries in one character where that differs from
its usual one: 月 is flesh in 脑 and moon elsewhere.

Being shown lasts only while a proof or a known status supports it. If a learner passes a
word cold and later fails it before anything about it is known, the node is unmet again and
becomes a candidate for teaching. Being taught is not undone by a wrong answer.

A single pass on a recognition exercise does not meet anything. It is not yet proof.

**Stroke order is its own fact.** Being met says a character would not be unfamiliar. It
does not say the learner has ever been shown how to write it: a character met through
reading has not. So for every character and part the model also keeps whether its stroke
order has been introduced. It has when a loop traced it, which the lesson engine reports
as it names the node, or when the learner has proved `write` on it or on a character that
contains it: they wrote it, in order, without being shown.

- A character or part still without its stroke order is traced the first time an item
  teaches its writing, whatever else is known of it.
- Naming a character in a loop that teaches no writing, such as a phrase loop, does not
  count as introducing its stroke order.
- A word spelled with such a character stays a candidate (4.10), so its writing is taught
  even when nothing it needs is unmet.

This is how file 00's rule is kept, that every character and part is introduced with its
stroke order before a lesson asks for it. A cold check asks without teaching, and a
character proved by one has shown its stroke order.

### 4.6 Fluency

Every answer is timed in two parts, from the signals in file 00 section 5.6:

- **Thinking time**: from the end of the prompt to the first stroke, sound or selection. An
  answer begun before the prompt has finished would make this negative, so it is never
  taken as less than `think_floor`. For an answer that is chosen or typed, the selection
  is the moment the learner commits: the lift that chose, or confirming. A finger that
  lands at once and then hovers has not answered at once (file 07).
- **Working time**: from that first action to the last one.

Thinking time is counted because a minute of hesitation before a single stroke is exactly
what fluency is meant to see.

Each exercise type declares its **unit of work** (file 07): reference stroke length for
handwriting (file 01), parts placed for assembly, and none for an answer given in one
action. For spoken answers only thinking time counts; speaking slowly is not a fault.

| Skill | Timed as |
|---|---|
| `write` | Thinking time, plus working time per unit of reference stroke length |
| `assemble` | Thinking time, plus working time per part placed |
| `speak`, `read_aloud` | Thinking time: prompt to the start of speech |
| `listen`, `read` | Thinking time: prompt to commitment. Not timed at all when asked by `sound_pick` (4.2). |
| `spell` | Thinking time: prompt to confirming (file 04) |

A character written inside a word is timed by its own strokes: thinking time runs from the
moment the previous character was marked done, working time from its first contact to its
last lift. The word as a whole is timed as the sum of its characters' thinking and working
times, and its expected time allows one fluent thinking time for each character. The gap
between a character's last lift and its being marked done is looking it over. Up to
`lookover_max_ms` of it (file 03) counts as neither. Anything beyond that is added to the
thinking time of the next character of the word: a learner who finishes 你 and waits
forty-five seconds before marking it done has spent that time recalling 好, and it must
not vanish from the record. After the last character, or an only one, nothing is added:
the answer is complete. File 03's scorer does the adding: the thinking time on a
character's attempt part already includes it.

- **The learner's fluent pace** for a skill is two numbers: a fluent thinking time and a
  fluent working rate. Each is the fast end of their own recent performance: the
  `fluent_percentile` point over their last `fluent_window` correct first tries on items
  that were already proved. Until there are `fluent_min` such answers, the built-in
  `start_pace` for the skill is used and blended out as answers arrive. For handwriting and
  assembly it is kept separately for each kind of input device, since a mouse and a
  trackpad are not equally fast. The kind is read from the attempt's `device` signal, so
  it survives a replay and does not depend on a capture.
- **Expected time** for an answer is the fluent thinking time plus the fluent working rate
  times the answer's units of work.
- **Pace ratio** is the time taken divided by the expected time. For grading an answer
  (4.2) it is taken against the learner's fluent pace as it stood when the answer was
  given.
- **An observation** is the time a correct first try took, thinking and working together,
  lengthened by `mark_penalty` for each mark.
- **An item's pace record** is a running average of its observations, weighted toward recent
  ones (`fluency_smoothing`). It is kept as a time, not as a ratio. For handwriting and
  assembly it is in the time of one kind of device, that of its latest observation: an
  observation made with the other kind starts the record afresh.
- **A fluent answer** is one graded `easy`.
- **Fluency** is the expected time for the item at the learner's fluent pace as it now
  stands, divided by the item's record, and capped at 1. Because the record is a time, an
  item left unpractised falls behind as the learner's own pace quickens, which a stored
  ratio would not.

Three properties follow, each one asked for:

- **It allows for the device.** The bar is the learner's own best, so a trackpad being slower
  than a pen does not count against them.
- **No finish line.** The bar is the fast end of their own performance, so most items sit
  below it, and it moves as they get faster. An item that has not sped up falls behind.
- **It fades.** An item's record is lengthened by time unused: it doubles every
  `fluency_base_days` multiplied by one plus the number of fluent answers the item has had.
  Something written fluently many times fades slowly; something written fluently once
  fades fast. The faded record is never taken as more than `pace_cap` times the item's expected
  time. Without that limit
  a year away would leave a record thousands of times too long, and no number of quick
  answers afterwards could bring the item back to firm.

The learner's fluent thinking time is likewise never taken as less than `think_floor`, so
the expected time is never zero.

### 4.7 Indirect evidence

Each node and skill has one accumulator of credit from −1 to 1.

- Evidence of weight `w` moves credit `x` part of the way to the end it points at: for
  `w > 0`, `x` becomes `x + w × (1 − x)`; for `w < 0`, `x + w × (1 + x)`.
- Credit decays toward zero with a half-life of `indirect_half_life`. Fading is the one
  place time is counted, because forgetting happens in time.
- A direct first try on the same node and skill sets it to zero: direct evidence replaces
  inference.

A part score is turned into a signed strength, `2 × score − 1`.

| From an answer about | To | When | Weight |
|---|---|---|---|
| A character, `write`, alone or inside a word | Each of its parts, `write` | The scorer reports part scores | 0.5 × strength of that part's score, whether or not the character passed |
| The same | Each of its parts, `write` | No part scores; character correct | 0.3 |
| A word, `speak` or `read_aloud` | Each of its sounds, `speak` | Syllable scores reported | 0.5 × strength of that syllable's score |
| A word, `listen` | Each of its sounds, `listen` | Correct | 0.3 |
| A `listen` or `read` question asked through a phrase | Each other word in the phrase, same skill | Correct | 0.2 |
| Any whole, with no part scores | Parts that have only inferred standing | Wrong | −0.15 |
| A character or part, `write` | Every character and word that contains it, `write` | Wrong | −0.3, reduced by `indirect_hop` for each further step up |
| A sound, `listen` or `speak` | Each word said with it, same skill | Wrong | −0.2 |
| A question answered by handwriting | `read` of the node that was asked for, where that node tracks `read`: the word the prompt named, or the character's own `read` where it was asked by its hint. A grammar word tracks none, so a word written into a gap earns nothing here. | Correct, or wrong only in stroke order, direction or count: the shape was still recalled | 0.3 |
| A word, `speak` | The same word, `listen` | Correct | 0.2 |

A part with a fault among its own strokes, one missing, joined, broken or reversed, or
out of order among themselves, comes from file 03 with its score capped at
`part_fault_max`, 0.3, so the first row takes at least 0.2 from it. Good shapes do not earn a part credit when it was written
wrongly. A part written rightly inside a character that failed on the order of its parts
keeps its score: that mistake is about the character.

A character written inside a word is not in this table. It is a direct answer (4.2). So is
a grammar word written into the gap of a phrase, and the words shown around that gap earn
nothing from it: they were given, not recalled.

Every row follows containment: a character contains its parts, a word its characters and
its sounds. None follows `form_of` (file 00 section 3). A failed 人 lowers the words and
characters written with 人. It does not lower 亻, or anything built on 亻.

Nothing flows from recognising to producing. The research on handwriting is mixed and
supports only a modest gain to recognition from writing.

**Probably known.** Credit builds up on a node from answers about the things that contain
it, through the rows above: on the sounds of a word a learner keeps passing without having
been taught it, and on a part each time a character containing it is written. When a node
and skill with no direct history reaches `inferred_min`, its status is `inferred`. A later
failure takes the credit back.

- **One pass is not enough.** The limit is set above what one recognition answer can give:
  one pass by ear gives 0.3, two give 0.51. A single pass may be a guess, and never marks
  anything as probably known. Only a produced answer scored above 0.95, a handwritten part
  or a spoken syllable, reaches the limit at once, and that cannot be a guess.
- **Structure only.** This is the only way anything comes to be marked as probably known:
  through structure, never through position on a list or closeness of meaning.

**Closeness of meaning** carries no credit. A close neighbour of something known is only
moved earlier in the queue of cold checks.

**How credit is used.** It adjusts memory for display and for the due test, never the
engine's state. With memory `p` and credit `x`:

- `x ≥ 0`: adjusted memory is `p + indirect_gain × x × (1 − p)`
- `x < 0`: adjusted memory is `p × (1 + indirect_gain × x)`

A node with no direct history has `p = 0`, so inference alone can never show more than
`indirect_gain` of full memory. The one exception is a node that no question reaches,
whose value is the credit itself (4.8).

### 4.8 Confidence and roll-ups

**Per node and skill.** With adjusted memory `m` and fluency `f`:

`confidence = m × (fluency_floor + (1 − fluency_floor) × f)`

A perfectly remembered item produced very slowly shows `fluency_floor` of full confidence.
Before any fluency observation exists, `f` is taken as one half. A skill with status `none`
has no confidence.

**Per node and family** (the map's view modes): the average over the family's skills that
are tracked for the node, counting a skill not yet practised as zero once the node is met.
An unmet node is reported as not yet met.

- **A learner who does not use the microphone.** While `speech.use` is off (file 06), a
  skill that needs the microphone, `speak` or `read_aloud`, is left out of the average
  unless it has been practised. Counted as zero, it would hold the oral and the reading
  value of every word under one half for good, for a learner who has chosen not to
  speak. When the microphone is turned on those skills count again, as unasked skills
  still to be practised (4.12).

- **A family that does not apply.** Many nodes track no skill in some family: a sound has
  none for reading or writing, and a pattern none for writing. Such a family has no value
  for that node. It is not zero. A one-character word tracks no writing skill either, but
  its writing is not without a value: it borrows one, as the next point says.
- **Borrowed values.** A one-character word takes its writing value from its character. A
  character takes its reading and oral values from those of its one-character words that
  are met, averaged where more than one is. An unmet word lends nothing, so 长 is not
  pulled down by a second word, read differently, that the learner has not reached. A
  character or part with a hint of its own and no word tracks `read` itself (file 00
  section 4): that is its reading value, and it has no oral value. A character with
  neither a met word nor a hint of its own has no reading or oral value. So 好 the word
  and 好 the character show the same three values.
- **A one-character word met by ear alone.** Its character is still unmet, so there is
  nothing to borrow. Its writing value is zero, as it is for a longer word met by ear: the
  word is met and its written form is not.
- **`combined`** is the average of the families that have a value for the node.

`spell` belongs to no family and enters none of these values.

**Nodes known by inference alone.** Some nodes are never asked on their own (file 00
section 4): a shape-only piece, and a squeezed form whose full character is in the tier,
such as 亻 or 氵. A shape-only character that some word is spelled with still gets direct
answers, each time that word is handwritten or built. The rest are reached by no question
at all. All that is ever known about one of them comes from the part scores of the
characters that contain it, as indirect credit for `write`.

- **Its writing value is that credit itself**, never taken as less than zero. The credit is
  not passed through the formulas above. Those discount inference against a direct answer
  still to come, and with none ever coming they would hold such a node under four tenths
  of full confidence for good. `assemble` does not enter the value: no question reaches
  that skill on such a node either, and counting it as zero would halve the figure.
- **It has no other value.** Such a node tracks no `read` (file 00 section 4), so the
  reading family does not apply to it and `combined` is its writing value. A part whose
  `write` is not tracked at all, because it cannot be written alone (file 01), has no
  value in any view.
- **The value carries a mark** saying that it rests on inference. File 08 decides how such
  a node is drawn.
- **Its status is `none` or `inferred` and goes no further.** It is never queued for a cold
  check (4.12). It has no practised skill, so it is never unsettled, and nothing waits on
  it.

**Roll-ups** return two numbers: the share of member nodes met, and the average confidence
of those met. Coverage and strength are kept apart so that a small, strong region and a
large, weak one do not look alike. The targets:

| Target | Members |
|---|---|
| A concept | The words that mean it or any narrower concept |
| A domain | The words of its concepts, sub-domains included |
| A pattern category | The patterns that share one value of file 01's `pattern.category` |
| A tier | Its words and patterns |
| A tone, an opening consonant, or a rest of syllable | The sounds that have it |

"No average" is an answer of its own, not zero, so that file 08 can draw an empty region
differently from a weak one. A target with no members returns neither number. One with
members and none met returns a share of zero and no average. In a family view where no
met member has a value, the share is returned and no average.

**Adjective steps** for the detail view, per skill: `new` (status `learning`), then `shaky`,
`steady`, `fluent` by confidence once known, split at `step_shaky` and `step_fluent`.

### 4.9 The allowance

Every loop has an allowance of unfamiliar elements in three kinds.

| Kind | An unfamiliar element is | Sized by recent recall in |
|---|---|---|
| Shapes | A character or part not yet met | The writing family |
| Sounds | A sound not yet met | The oral family |
| Meanings | A concept or pattern not yet met | The reading family |

- **Cost of an item**: the unmet nodes it brings (4.10), counted by kind. Where one number
  is needed, as for ranking, it is the sum over the three kinds. A node that two items of
  one loop both bring is charged once, to the first of them in teaching order. A node the
  program expects is known already, and will check before teaching (4.11), costs half. An item can
  cost nothing in a kind: a shape-only piece brings no sound and no meaning, and a grammar
  word brings no meaning. A one-off piece (file 01) costs nothing at all. It is not a node;
  it is part of what its character looks like, and the character's own cost covers it.
- **Recall** for a kind is a smoothed share (`recall_smoothing`) of correct first tries,
  outside the introducing loop, on the `recall_items` nodes of that family most recently
  met, whether taught or shown.
- **Adjustment**, when a loop ends completed: recall above `recall_high` raises that kind's
  allowance by one; below `recall_low` lowers it by one; in between it holds. Each kind
  stays within its floor and ceiling. A kind is adjusted only if at least `recall_min_new`
  such answers have arrived since it was last adjusted. Otherwise it holds, so an old
  figure is never applied twice and a kind with no answers yet stays where it started.
- **Unsettled pressure**: all three allowances are scaled down as the number of unsettled
  nodes approaches `unsettled_max`, but never below their floors.
- **A check that fails is not charged again.** A node marked `check` was charged half. If
  its check fails it is taught in full, and the loop then holds half an element more than
  it was charged for. The charge stands as it was made: the loop's row keeps the cost as
  estimated, and the next loop's allowance is not cut for the overrun. It is bounded by
  half of what was marked `check`, and it happens only where the program had reason to
  think the learner knew the node.

Starting allowances are 3 shapes, 3 sounds and 3 meanings. Floors are 1, 1 and 2, and
ceilings 5 each, giving the agreed range of 4 to 15 in total.

How this answers the three failure modes found when the idea was pressure-tested:

- Recall is not one number, so each kind follows its own family.
- Smoothing, single steps and hard limits keep a bad day or a lucky streak from spiralling.
- A new learner starts from fixed values, not from data that does not exist yet.

A loop the learner asks for is granted while there is a candidate the current build
can teach. When pressure is high it is a floor-sized loop, and `learner_unsettled`
says why.

### 4.10 The default path and the two kinds of loop

**An item** is one word or one pattern. Characters, parts, sounds and concepts are never
items.

**What an item brings** is every node it needs (file 00 section 3) that is unmet, plus
these concepts where they are unmet:

- its own;
- those the characters it is spelled with and the parts beneath them hint at, in general
  or inside those characters (file 01's `hint` and `parts`). 脑 brings the meaning flesh
  for its 月, even for a learner who met 月 long ago as moon, and an item using a met
  piece whose own hint gained its picture later brings that meaning too.

File 01 returns a hint only while its concept has a picture to show it by. One with none
is not brought, not charged and not shown: the piece counts as shape only until it has
one.

One item can bring a sound it does not need. A one-syllable word said in the neutral tone,
such as 的 or 吗, cannot be said alone. It is heard in a frame, after a carrier syllable
(file 05). When the learner has met none of the carriers of its sound's frames, the first
frame's carrier is brought with the word and charged as one sound. File 01's `frames`
gives the carriers.

All of these count toward the cost. For 你 that is the character, its part 亻, the
character 人 that 亻 is a form of, the sound, the meaning of 你, and the meaning that 人
carries, unless the word 人 has gone ahead and been met. Its other piece, 尔, is a one-off
piece: no other tier-1 character has it, so it is not a node. It simply comes with 你.

**Candidates** are ready words and patterns in the open tiers that are unmet, or that are
met and still have something to teach:

- a node they need is unmet, as for the learner who knows a word by ear and not its
  characters; or
- a character they are spelled with has never had its stroke order introduced (4.5), as
  for the learner who can read a word and has never written it, for as long as writing
  can be taught at all (below); or
- a previously met word's pictured primary concept is still unmet. A build can
  promote a different sense. A loop presents the new meaning and charges it once,
  using the current picture as the word's cue.
- the word was met only by being shown, and one of its three sides, by ear, by sight or
  in writing (4.11), has been neither taught nor proved. A word known by ear whose
  characters happen to have been taught with other words has still never been read; or
- the word or pattern was taught in a loop that was left unfinished, a skill of it, or
  of a node it brought, is unasked (4.12), and no loop since has run to its end with the
  item among those it carried. Such an item is **carried**.

**A grammar word with no phrase to be used in is held back.** Where file 01's
`phrases_for` returns no ready phrase for it, because none of its patterns is ready and
no other phrase contains it, teaching it would show a form that nothing could then ask
for or put to use. It is not a candidate until a build brings such a phrase. File 01's
report lists these words. Wherever this file speaks of what a node needs or of what is
left to teach, a held-back word is not counted. It does not keep its tier closed, and
it does not keep `all_met` from being reported. A pattern that uses such a word does
not wait for it either. None of the pattern's ready phrases holds the word, or it would
not be held back, so the pattern can be taught through them without it. The word is
then not named when the pattern is recorded, and it is taught when a build brings a
phrase that holds it.

A candidate may cost nothing when only a side or skill remains to teach. Introduce
that side and retain the sides already taught or proved. A word stops being a
candidate once its outstanding teaching conditions are satisfied. Naming a character
in a phrase loop still leaves its stroke order to be traced.

**Left to teach, and not teachable now.** A word is a candidate for its stroke order
only while the lesson engine can teach writing, which it says with
`learner_set_askable`. In a build that cannot yet trace, or while traces cannot be
saved, such a word is no candidate. When words of that kind are all that is left, no
loop is offered, with the reason `waiting` and not `all_met`: something is left, and
this build cannot teach it. They are candidates again when writing can be taught.

**Carried items come first.** They are not ranked. The next loop, of either kind, holds
the carried items ahead of its own, oldest teaching first. Each is worked out afresh
against the build as it now is: what it brings today, a pattern's phrases chosen again,
and its skills still unasked. An item that the installed build no longer has, or no
longer has ready, is not carried. Nothing of the old loop's plan is reused, since that
plan was made for the content it began with. A
loop holds no more than five items in all, so where more than five are carried the rest
wait for the loop after. File 07 asks each of them before it introduces anything, and
presents again what was missed.

- **An item is carried once.** When a loop that carried it runs to its end, the item is
  carried no longer, whatever that loop did or did not ask of it. If that loop is left
  unfinished too, the loop after it carries the item.
- This is how the teaching of an item is not left half done by a loop that was cut
  short, even for a learner who never reviews.
- **It is not a promise about every skill.** A skill that a finished loop could not ask,
  because the microphone was off or no field of pictures could yet be made, is owed in
  review (4.12) and nowhere else. A learner who never reviews keeps it unasked.

A candidate must also fit the allowance.

**Usefulness** of a candidate is the sum of:

- **Own value**: how common the word is (file 01's frequency fields). For a pattern, the own
  value of the commonest word it uses, or `pattern_value` if it uses none.
- **Unlock value**: for each other candidate that needs a node this one would bring, that
  candidate's own value divided by the number of unmet nodes it still needs. 人 scores
  highly because 亻 is a form of it, so every character built on 亻 needs it.
- **Ageing**: `age_gain` for every loop since it first became a candidate without being
  chosen. This term has no ceiling, so nothing can be neglected for ever.
- **Route bonus**: `route_bonus` if it lies on the route to a destination.

Candidates are ranked by usefulness divided by one plus cost: the sum of the item's cost
over the three kinds (4.9), less whatever an item already in the loop brings.

**A building-block loop** teaches words together with everything they bring.

1. Take the best-ranked word.
2. For each character it brings that has a one-character word of its own, ready and unmet,
   put that word ahead of it, if the allowance lasts. Where it does not last, the word
   comes without it. The character is then brought as a character only. It is shown with
   the meaning file 01's `hint` gives it, which is that word's first meaning, and is
   written from that picture (file 07 section 4.9). Its own word stays a candidate, and
   when it is taught only its sound is new.
3. Add further candidates that share a brought part or sound with what is already in the
   loop, best first, while the allowance lasts.
4. Stop at five items, counting any that are carried.

Items are returned so that each comes after every item whose character it uses. Within an
item, parts come before the characters built from them.

What each kind of node gets inside an item:

| Brought node | How it is introduced |
|---|---|
| A character or part with a one-character word or a hint of its own | Its shape, stroke order, and the meaning it carries. Written and practised. |
| A shape-only character or part | Shown, highlighted inside the character that contains it, traced once in stroke order, marked "shape only". Never asked on its own. It costs one shape and nothing else. Where the character's link gives the piece a meaning there (file 01), that meaning is shown in place of the mark, and is charged with the character. |
| A one-off piece | Not brought as a node. It is shown as part of its character, in stroke order, and nothing more is made of it. |
| A squeezed form whose full character is in the tier (亻) | Shown as a form of that character (人), which must be met first or come earlier in the same loop, and traced once in stroke order. Never asked on its own: it shares the full character's meaning, so no prompt could tell the two apart. What is known of it comes from the characters written with it (4.8). |
| A sound | Heard and repeated. A neutral-tone sound is heard and repeated in a frame, or in the longer word that brought it, never alone (file 05). |
| A grammar word | Its shape and sound, with a mark that its meaning comes with a pattern. Its `read_aloud` is practised and its character is traced. A one-syllable grammar word in the neutral tone cannot be read aloud alone, so its sound is repeated in a frame instead. That checks nothing about the word: it is practice, or, where the sound itself is new and a carrier is met, file 07's question about the sound. Writing it from memory is asked only later, inside a phrase, because its sound alone does not say which character is meant (的, 得 and 地 sound the same). Without the microphone nothing about it is checked before its first phrase. It is met, and that is all its pattern asks of it. |

**Needed and already shown.** A node the item needs that is met only by being shown is
marked `keep`, with the skill it was shown through. It is not brought and costs nothing.

- What the learner proved of it is not introduced again.
- What they did not prove still is. A character or part shown through `read`, `read_aloud`
  or `assemble` has been recognised and never written. It gets its stroke order, traced,
  when the item's writing side is `teach`. Only one shown through `write` skips that.
  Where an item brings a newly pictured meaning for a piece already met, that picture is
  shown with the piece, without tracing its stroke order again if it was already
  introduced.
- Either way it is named with the rest when the item is taught, and so becomes taught
  (4.5). Becoming taught does not settle its stroke order. That is recorded apart, and a
  character named in a loop that taught no writing is still traced by the first item that
  does.

**A phrase loop** teaches use. It introduces no character.

- **The pattern.** It takes one ready, unmet pattern that needs nothing unmet, or no new
  pattern at all. A pattern needs every word it `uses`, grammar word or ordinary, and
  through them their characters and sounds (file 00 section 3). While any of those is
  unmet the pattern waits, a held-back word apart (above). The missing word is a
  candidate for a building-block loop, and gains unlock value from the pattern.
- **The phrases.** It uses up to five ready phrases, of that pattern or, when it brings no
  new pattern, of patterns already met. A contrast partner that file 01 made by leaving the
  pattern's word out has no pattern: it is shown beside its phrase and stands among the
  wrong choices, and no question is about it. A partner that was already an accepted
  phrase of some pattern is a phrase of that pattern like any other. In each, every word other than the new thing must
  need nothing unmet and be firm for reading: `read` is firm, or for a grammar word,
  `read_aloud` on the word or `write` on its characters is firm. The first condition is
  not implied by the second. A word proved by sight alone can be firm for reading while
  its sounds are still unmet, and a phrase must not contain a word whose own sounds the
  learner has never met. A tone that changes only where two words meet is not a sound of
  either word and has no node (file 01), so it bars nothing.
- **The pattern's own grammar words need only be met.** Before its first phrase, the form
  of a grammar word can be checked only by reading it aloud, which takes the microphone.
  A one-syllable grammar word in the neutral tone, such as 吗, 的 or 了, cannot even be
  that: it is never said alone, and written after a carrier it would often not be
  Mandarin. It is read aloud only inside a phrase. Until then it is only repeated by ear
  in a frame, which is recorded and never interpreted as an answer about the word (files
  06 and 07).
  Writing it from memory can be asked only inside a phrase (file 00 section 4), so it
  cannot be required before one. Inside the loop the phrase is given with the grammar word
  left out, and the learner writes or builds it. That is the check of its form that needs
  no microphone, and it is a direct answer for the character. A grammar word of several
  characters, such as 因为, is written as a word: the answer is a direct one for the
  word's `write`, and each character written in it is a direct answer too, as in any
  handwritten word. The gap is asked as writing until that writing is firm, because a
  built answer is evidence of building alone.
- **Grammar targets.** The plan records each target word's occurrences among the
  loop's selected phrases, with the phrase ID and word ordinal. The first occurrence
  of that target in each phrase is enough. Order phrases other than the first one
  shown ahead of it for the gap, then keep plan order. File 07 tries the candidates in
  that order and can leave a target unasked where none is playable. The target may
  still be asked later in review through any suitable ready phrase. For building,
  each question also identifies the character's index within the word.
- **Refreshers.** When an unmet pattern has no phrase that passes both conditions, the
  loop is still built. Among the phrases in which every word is met, along with everything
  the word needs, it takes the one with the fewest words that are not firm, and opens by
  presenting those words again, as an introduction would. Nothing in a refresher is new,
  so the loop still introduces no character. A learner who never reviews is therefore
  never left with nothing new on offer. Where every phrase of the pattern contains a word
  that is unmet, or that still needs something unmet, the pattern waits for the phrase
  that lacks the fewest such words, the smaller ID breaking a tie. Those words are
  candidates for a building-block loop.
- **One new thing.** Each phrase brings at most one new thing: the pattern, or a new word
  whose characters are met along with everything those characters need. Such a word brings
  only its sounds and its meaning, which are charged to the allowance like any others. A
  loop takes at most `phrase_new_words` such words.
- A pattern with fewer than three ready phrases is thin (file 01). It is taught with what it
  has.

The program proposes whichever kind offers more usefulness per unit of cost. Ageing applies
to patterns and words alike, so neither kind starves the other.

**Tiers.** Candidates come from the next tier only when every ready word and pattern of the
current one is met, held-back words apart. There are two exceptions.

- **A destination.** Nodes on its route may come from any tier, and take up to
  `destination_share` of each allowance, rounded up to a whole element, so that a
  destination still moves when an allowance is at a floor of one.
- **A word a pattern is waiting for.** When an unmet pattern of the current tier waits on a
  word, because it uses the word or because the phrase it is waiting for contains it, that
  word is a candidate whatever its tier. Without this a pattern could wait on a word from a
  tier that the pattern itself keeps closed.

### 4.11 Cold checks and finding the edge

Nothing is assumed, and nobody is asked what they know.

**The ladder.** For each skill family and scope there is one fixed list: the ready words of
the scope that can be checked cold, commonest first, ties broken by ID. It depends on the
content alone, so "further along" has a meaning. The check is `listen` for the oral family,
`read` for reading and `write` for writing.

**The search**, per family:

1. Check rung 1.
2. After a pass, check the rung at double the position: 2, 4, 8, and so on. Where the
   ladder is shorter than that, check its top rung.
3. A failure with no pass before it ends the search. The edge is zero.
4. After a failure that follows a pass, check halfway between the furthest pass and the
   nearest failure, and repeat.
5. Stop when those two are fewer than `edge_bracket` rungs apart, when the top of the ladder
   is passed, or after `edge_max_checks`. The edge is the furthest pass.

**A rung that cannot be asked.** The search asks only about words the learner has not
met, and only what can be played.

- A rung whose word has been met since the search began is passed over for the next rung
  above it.
- A check that cannot be played, which file 07 defers, is passed over in the same way. So
  no check of a word is left waiting to come back after other words have been asked.
- While a whole family cannot be asked, its search waits and holds nothing up. That is
  the writing family while the pad cannot yet score, and the oral family while no sound
  can be played. The oral ladder checks `listen`, which needs no microphone. When it runs later, the other
  families' checks of the same words were answered and confirmed long before, so nothing
  is being held back on its account.

A beginner answers "don't know" once in each family, three answers in all, and the first
loop starts. The search is not a test to sit through: it can be left at any point, what it
has found stands, and it resumes in the review stream.

The search takes for granted that what is known thins out along the ladder. Where
knowledge is patchy the edge is only a rough line, and the cost of that is small on both
sides. A word below the edge that is not known costs one failed check, and is then
taught. A word above it that is known is found by the running estimate described under
"During study".

**What the edge changes.** Words at or below it are not marked as probably known and get no
credit. They stay unmet. They are expected to be known, which has two effects:

- They are queued for cold checks in the review stream, commonest first.
- When one comes up as a loop item, the side of it that the family covers is marked `check`
  instead of `teach`. The lesson opens with a cold check of that side, one question, and teaches
  the side in full only if the check fails.
  - **In writing**, one right answer proves the side: it cannot be a guess. The side is
    not taught.
  - **By ear or by sight**, one right answer on a field of eight pictures proves nothing.
    It is taken as a sign. The side is presented briefly in place of being taught in full
    (file 07), the item is named as taught, and the loop's own questions, each of which
    ends on its answer, do the proving.
  - **The check is not asked again to gather proof.** With nothing confirmed between
    them, the answers of a learner who chose by luck would all be the same, and they
    count as one (4.4). The first design asked three times and counted one chance in
    512, which let a guesser skip the teaching one time in eight.

  File 07 asks all of a loop's checks before the loop teaches anything, the questions of
  its items taking turns, and confirms nothing about a word until the last check of it
  is answered.

One check covers one side of a word:

| Check | Covers |
|---|---|
| `listen` | The word by ear, its sounds, its meaning |
| `read` | The word by sight, its characters, its meaning |
| `write` | Its characters and their parts |

A grammar word is never on a ladder and never marked `check`. No cold check can ask for it
outside a phrase (file 00 section 4). It is taught, and without the microphone its first
check comes inside a phrase.

**During study.** For each family and scope the model keeps a running estimate of how likely
an unmet item above the edge is to be known already. A cold check passed moves it up and
one failed moves it down (`prior_smoothing`). An item the learner breezes through, with
every first try in its introducing loop correct and none graded `hard`, counts as
`breeze_weight` of a pass. While the estimate is under `prior_skip`, new items are taught
directly; above it, they are marked `check` as well. A learner who absorbs material quickly
is thereby moved along faster without anyone declaring a level.

The same search runs whenever the learner enters a technical domain or sets a destination in
unfamiliar territory.

**Attempt anything.** `learner_cold_check` works on any node. A pass counts like any other. A
failure returns the route through what the node needs. A spoken check that comes back
unscored, because the scorer could not tell or the recording could not be judged, is
neither: it settles nothing, uses up none of the search's checks, and may be asked again
by the learner. The program does not put the same check a second time in one run. A node that is never asked on its
own is checked through the commonest ready character or word that contains it. Where no
ready character or word contains it, as can happen to a character that is in the tier
and in none of its words, there is nothing to check it through: `learner_cold_check`
returns no question and says why, and file 08 shows the node as one that cannot be asked
yet. File 01 gives such a character the `host` gap, so it is not ready and is never
brought or proposed: 留 in tier 1. A node that is not ready is not checked. So is a
neutral-tone sound while no carrier of its frames is met: it is checked through the
commonest ready word said with it. The answer
is recorded about that whole, and the node moves by its own part score. A grammar word is
checked through a ready phrase of a pattern that uses it, with the word left out for the
learner to write.

Cold checks obey the guess rule like everything else. One recognition pass proves nothing.

### 4.12 Proposals and the review stream

`learner_propose` returns a loop and a review batch. It marks review as the suggestion
when at least `due_suggest` skills are due, when at least `prove_suggest` skills are
waiting for proof and can be asked now (below), or when unsettled pressure is high.
Otherwise suggest the loop when both activities are available. Unasked skills count
toward neither number.
If only one activity is available, suggest it even if its review consists entirely of
extra practice. On a new profile the opening checks take priority while they are
available. The suggestion is only a default.

The review stream, in order:

1. **Owed**: due skills, lowest adjusted memory first, and among them the **unasked**
   ones and those **waiting for proof** (both below).
2. **Mix-ups**: live pairs from the `mixup` table (below), as direct contrasts, each
   offered only when at least `prove_gap` first tries have been made since the pair was
   last confused or drilled. The two are shown side by side before one is asked, so that question is coaching, as a
   follow-up is (4.13). Where one of a pair is never asked on its own, as with 亻 taken
   for 人, the contrast is put through a character that contains it.
3. **Speed**: proved skills that are not firm, the least fluent first. One is offered
   only when at least `prove_gap` first tries, of any node, have been made since its own
   last one.
4. **Ahead**: cold checks of words at or below an edge, then of `inferred` items that a
   question can reach. A character that is never asked on its own is checked through a
   word spelled with it. A node that no question reaches (4.8) is left out: its `inferred`
   status is final, and nothing is owed on it.

**Sections 2 to 4 take turns.** Once nothing is owed, the stream deals one thing from
each of the three in rotation, passing over a section that has nothing. Taken strictly
in order, a learner with many slow items would never reach a check ahead.

Due `spell` items join section 1 while the pinyin tool is on and their prompt can play.
File 04's three learning conditions govern entry to a spelling lesson. A later review
still needs playable audio, including a met carrier for a neutral-tone frame.

Each thing the stream returns carries its purpose: `due`, `unasked` or `unproved` from
section 1, `mixup` from section 2 with the partner it was taken for, `speed` from section
3, `ahead` from section 4, and `edge` for a check of a search of 4.11. Its `owed` flag
marks section 1 work at the normal gaps. A below-gap `unproved` fallback is extra
practice. The ordinary opening checks start with their own offer.

**Prompt contexts.** Return the eligible hosts, frames or phrases in preference order,
using the current build and the learner's standing. A question on its own has one
direct context. A question about a whole pattern names the phrase. A question about a
word inside a phrase names the phrase ID, target word ID and word ordinal. A gap build
also names the zero-based index in the word's ordered characters (`spelling(word)`).
File 07 checks the contexts
in order, uses the first playable one and reports the rejected ones individually.

**Deferrals.** A deferred context is left out until its named cause changes. `met`
expires when a node is newly met. `content` expires when the profile is opened again,
which also clears every other deferral. `sound`, `layout` and `speech` expire when
file 07 signals a change to output, layout or assessment capability with
`learner_undefer`. The whole pair may be deferred when the cause applies to all its
contexts. After exhausting a batch of deferred offers, fetch the next batch. A rejected
context uses no answer and leaves other eligible contexts available.
Filter `exclude` by `(node, skill, context)` before selecting or counting offers toward
the batch limit. A pair-wide exclusion omits `context`. These exclusions last for the
caller's current scan even if the corresponding deferral expires. Excluding a ladder
check consumes none of its search allowance and leaves the search in place.

**Unasked skills.** A skill is unasked when it is tracked for a taught node, a question
can reach it, the lesson engine can ask it now (`learner_set_askable`), and it has no
direct first try in force. A loop may end with such skills: it was left unfinished, a
field of pictures could not yet be made (file 07), or the skill needs the microphone and
that was off.

- Unasked skills are owed, and stand in section 1, oldest teaching first. They take one
  place in three while anything is due and stand on their own after that. So a skill
  that becomes askable across many nodes at once, as speaking does when the microphone
  is first turned on, cannot crowd out what is fading.
- **A written skill is not owed, whether as due or as unasked, while a character it would
  have the learner write has no stroke order on record** (4.5). Nothing may ask for a
  character before its stroke order has been introduced, a cold check apart (file 00
  section 5.7). The word is a candidate instead (4.10), and a loop teaches its writing.
- A skill is unasked only once the loop that taught its node has ended. Inside that loop,
  asking it is the loop's business.
- `spell` is never unasked. Its first questions come from file 04's spelling lessons.
- A grammar word's unasked or due skills use ready phrases that meet the conditions of
  4.10. For assembly the target character must be buildable. A context with an absent
  target, ambiguous answer or unusable layout gives no offer once it is rejected.
  Pattern skills use phrases of their own pattern.

**Skills waiting for proof** (4.4) are owed too, with the purpose `unproved`. Without this
a skill answered right would not come back until its memory had faded to the point of
being due, and the memory engine spaces those points days, then weeks, then months apart.
A one-syllable word's `speak`, which needs four right answers, would take months to
prove, and a neutral syllable read aloud in a phrase, which needs seven, would take
years. That would break the rule that nothing waits on a count of days.

- At the normal gap, a skill waiting for proof joins the owed section after at least
  `prove_gap` first tries on any node have elapsed since its last first try. That is
  what counts toward `prove_suggest`.
- **The gap gives way before the stream runs dry.** Where nothing else at all can be
  offered, the skill that has waited longest for proof is offered, though never within
  `repeat_gap` questions of its own last asking while another can be asked instead. File
  07 varies the question: other wrong pictures where the learner has met enough, another
  approved picture of the same thing, the places dealt afresh. Without this a learner
  who had met everything, with a dozen skills waiting for proof and nothing due, was
  offered each of them once and then nothing, since none could ever have twenty first
  tries behind it. The fallback keeps its `unproved` purpose and has `owed: false`.
- While a pattern skill has fewer than two phrase IDs in its proving run, its
  `unproved` offer uses only eligible phrases absent from that run. If none can be
  asked, the proof offer waits for another playable phrase. After two IDs are recorded,
  any eligible phrase can contribute further passes until the product is low enough.
  Use this rule independently for the pattern's `listen` and `read`.
- A context whose declared guess chance is 1 cannot advance proof. The lesson engine
  rejects it for an `unproved` offer and checks the other contexts before leaving the
  skill waiting.
- They share the one place in three with the unasked skills while anything is due, and
  stand on their own after that. Among them the one nearest to proof comes first: the
  lowest `guess_left`.
- A spoken skill of a word that has enough right answers of its own, and waits only for
  the skill it leans on (4.4), is not asked again. Another right answer would prove
  nothing. It is proved when that other skill is.
- The loop that taught a node asks what it asks (file 07). Review takes over only once
  that loop has ended.

**A mix-up is drilled, and then left alone.** A pair is live from the moment the learner
gives one for the other until it has been drilled `mixup_drills` times since. A drill is
any question asked straight after the two were set side by side: the follow-up that came
at once (4.13), or the contrast in this stream. File 07 names the partner in such a
question's prompt, as `against`, and that is how a drill is known from the record. It
does so after a `pair` step, and also where file 04 has shown a piece beside the piece
expected, or two sounds heard and spelled together, before a character is built or a
sound spelled again. A contrast put through a character that contains the piece names
the piece as well, as `for`. Each
confusion therefore earns the pair two contrasts, one at once and one later, at least
`prove_gap` first tries after the first. Then the pair leaves the stream until the two
are confused again. Before this rule a pair once recorded would have been offered for
ever, since a drill is coaching and changes no state.

**The edge search in the stream.** While a search of 4.11 has a check left, its next check
is offered in section 4, ahead of the other cold checks. On a new profile, where nothing
has been met, it is the whole stream. Each check depends on the answer before it, so file
07 asks for one at a time. Where more than one search has a check left, the stream first
offers any check of the word that was checked last, and only then the check on the lowest
rung. Among checks on one rung it takes the oral family's, then the reading family's,
then the writing family's. The ladders of one scope hold the same words in the same
order, so every check of one word comes before any check of the next. The first clause
is needed because a failure can send a search back down its ladder. With all three
searches at rung 64, a failed oral check moves that search to rung 48, which is lower
than the 64 the other two have still to ask. Without the clause the stream would turn to
another word with two checks of this one still to come. File 07 relies on the order to
hold back what was right until the last check of a word is answered.

A neutral-tone sound is asked about only through one of its frames, and only once the
learner has met that frame's carrier (file 05). Until then it is left out of every section,
and nothing is owed on it. The same holds outside the stream: a follow-up or a cold check
that would ask about such a sound goes through a word said with it (4.11, 4.13).

Skills are interleaved, and a node is not repeated within `repeat_gap` questions. When fewer
nodes are available than that allows, the gap shrinks to fit. File 07 uses the `owed`
flags on playable questions to mark the transition to extra practice. Review remains
available while there are playable offers.

**The stream can run dry while much has been met.** A skill that is firm and not due
stands in no section. Proof waiting on a currently unavailable question contributes
no offer. An empty stream can fill again as answers age, as new things are taught or
when a previously unavailable context becomes playable.

### 4.13 Follow-ups after a wrong answer

When a first try is wrong, `learner_record_attempt` may return one follow-up that isolates
the cause. At most one per failure, so it reads as a natural next question.

| Failure | Follow-up |
|---|---|
| A word, `write`, with one weak character or part | That character or part alone, if it can be asked alone; otherwise the character that contains it. |
| A character written with the right shape in the wrong stroke order | The order shown again, then the same character once more. |
| A word, `listen` or `speak`, with one weak syllable | That sound, against its closest neighbour by tone or consonant. A neutral-tone syllable is put in a frame whose carrier is met. With none met there is no follow-up: the word has just been heard again as the question ended (file 07). |
| A recognition question answered with a specific wrong item | The right and wrong items side by side. |
| A phrase question | The pattern in a simpler phrase, or the one word that was new. |
| A built character with a wrong piece | The piece given beside the piece expected. |
| A built character with the right part in the wrong form | The full character narrowing into its squeezed form. |
| A misspelled sound, where what was typed is another real sound, other than a toned sound left with no tone mark | The two sounds heard and spelled side by side. |

A specific wrong answer also adds to the `mixup` table, with two exceptions.

- Either of the two is a one-off piece. Such a piece has no node: no state is kept for
  one, and the `mixup` table never names one (file 04).
- The answer is a spelling left with no tone mark for a sound that has a tone. What was
  typed spells a neutral-tone sound, but the tone may only have been forgotten, so file
  04's scorer names no other sound and nothing is added.

From a built answer the pairs added are those file 04's scorer names in `mixups`: none
for two right pieces put in each other's places, and under a wrong arrangement only where
one piece was plainly taken for another.

**A follow-up is coaching.** Its attempt is stored with the context `diagnosis`. The
answer has just been shown, so it is interpreted as a correction, like a second try: it
gives no grade, no fluency and no proof, and adds no mix-up. Nothing follows a follow-up.
The item's next evidence is the question file 07 asks again later, which is never in the
turn straight after the miss.

**Nothing follows a cold check.** An attempt with the context `cold`, or one a learner
made of a node they opened that had not been taught, returns no follow-up and adds no
mix-up. The other pictures in its field stand for nothing the learner knows (file 07), so
there is nothing to set beside the answer.

**Flags.** Separately from any answer, the learner can mark a picture, a clip, an earlier
form or a character's strokes as seeming wrong (file 07).
`learner_flag` records a `flagged` event and changes nothing about their progress.
`learner flags` exports these so the pipeline can put those items back in front of a
reviewer (file 01).

### 4.14 Destinations

A destination is any node. Several may be active; they share `destination_share`.

| Destination | Route |
|---|---|
| A word or pattern | The unmet nodes it needs, in the order of file 01's `prerequisites`, then itself. |
| A character, part or sound | The commonest ready word that needs it, then as for a word. |
| A concept | Its words. |
| A domain | The words of its concepts, commonest first, up to `route_max`; for a technical field, as file 09 defines. |

`learner_set_destination` returns the route and its cost, so the learner can see how far
away it is. Where no ready word needs the node, there is no route yet, and it says so.

### 4.15 Replay

All derived state is a deterministic function of the lasting record, the content, the rules
version, the parameter sets in force and the current settings. Replay reads the whole
record in `seq` order:

- sessions and loops, with their `loop_ended` events, which drive the allowance;
- attempts with their parts, each taken at its latest score: where an attempt has rescore
  rows, the newest by `seq` replaces the original score and correctness, and the
  `rescore_part` rows that carry its `rescore_id` replace the attempt's original parts.
  Parts of an earlier rescore of the same attempt are ignored;
- every other event.

**The record is read against the content as it now is.** Replay does not reproduce what
the program believed on some past day. It gives what the record means under the content,
the rules and the settings of today. Three things follow.

- **A node the content no longer has.** Its rows stay in the record. Where file 01's
  registry names a replacement for a retired ID, which it can for a concept code
  (`replaced_by`), replay reads every row that names the old ID as naming the new one,
  so a meaning that was taught under the old code is met under the new. Where it names
  none, the node's state is kept and hidden (section 6). Nothing else rests on it: a node
  that is gone is needed by nothing in the content as it now is.
- **A node the content has gained beneath something already taught**, as when a later
  build tracks a part that an earlier one left as a one-off piece. It has no `introduced`
  event, so it is unmet unless a proof covers it (4.5): a learner who has proved the
  character's `write` has written the part. Otherwise its word is a candidate again
  (4.10), and a loop teaches what is new in it and keeps the rest.
- **Replay uses stored scores.** It takes each attempt at the original score or its
  newest rescore. File 06 backfills eligible speech. The developer command
  `learner rescore` can also revisit saved responses and captures, including ink whose
  reference was unavailable. Rescores use the installed references and name the
  content version in the result. Where the clip a spoken answer was first judged against is gone, the scorer
  uses another clip of the same owner that says the same syllables, and says so in its
  result, as `reference_substituted`, and the tool reports how many did (file 06).
  `speech_score` requires the proof that recording needs (file 06 section 4.13). Such a
  rescore is in force like any other: a corrected reference is a better judge of an old
  answer than one that was wrong.
- **A score that arrives late can change standing and future offers.** An answer
  stored unscored and scored afterwards is read by replay as the first try it was, at its
  place in the record. The loop it belonged to is not reopened, and which turn came next
  is not revisited: a loop reads each of its attempts as it was first stored (file 07
  section 4.11). Its next unstarted turn may use the updated standing. Only speech
  waits for an asynchronous reply. A missing ink reference leaves a synchronous
  unscored attempt for the developer tool.

In normal use each new row is applied as it is written, and the `replay` marker's last `seq`
moves with it in the same transaction. A full rebuild runs when the rules version or the
content version changes, when a parameter set is adopted, when a rescore row is added, when
a setting the model reads is changed, when a restart is made or cancelled, when the marker
and the record disagree, or on request. A rebuild writes to fresh tables and
swaps them in at the end, so an interrupted one leaves the old state marked incomplete and
is simply run again.

### 4.16 Starting over on part of the graph

A `restart` event names nodes and skills. From that moment replay ignores earlier evidence
for them. Nothing is deleted.

- **Their status is `none`**, and nothing recorded before the restart reaches them by any
  route: no direct try, no indirect credit, and no proof of something that contains them.
  A character proved for `write` before the `write` of one of its parts was restarted no
  longer shows that the part's stroke order is known.
- **A node stays met unless all of it was restarted.** An `introduced` event stops
  counting only when the restart names every skill tracked for the node. Starting over on
  one skill leaves the node met. Its other skills keep their state and are still
  reviewed, and the restarted skill is unasked (4.12).
- **Restarting `write` also clears the stroke order on record** for that character or
  part. The word it spells is then a candidate again (4.10), and a loop teaches its
  writing afresh.
- **A `restart_cancelled` event naming the restart** makes replay read the record as if
  that restart had never been made. The earlier evidence counts again, and so does
  whatever was answered in between: those attempts are in the record like any others, in
  their place in its order.

### 4.17 Profile lifecycle

| Operation | What happens |
|---|---|
| First run | One `learner` profile is created without asking anything. No picker is shown while only one exists. |
| Open or switch | The current database is closed and the other opened. Migrations run, after a backup copy is taken. A run is left before a profile can be changed, and leaving stores or drops whatever was in hand (file 07), so no answer of the old profile is still in flight. |
| Duplicate | The database is copied first, with SQLite's backup mechanism, and the captures folder after it, so that every row in the copy has its capture. No run is in hand while this is done: profiles are managed from settings, which opens only from the opening screen. The copy gets a new ID and `copied_from`. |
| Archive | `archived_at` is set. The profile is hidden, not removed. |
| Export | The folder is packed into one file, an archive with a format number, in the same order: the database, then the captures. Before it is written the learner is told, in settings, that the file holds every recording of their voice and every stroke they have drawn. |
| Import | The file is checked before anything is unpacked. Its format number is one this program reads. It holds a `profile.json` and a `user.db`, and nothing outside the layout of file 00 section 8. No name in it is absolute or climbs out of the folder. The database opens, and its schema version is no newer than the program's. Then it is unpacked into a new folder and migrated. If its ID is already present, it gets a new one and `copied_from`. A file that fails any check is refused whole, with the reason. |
| Delete | After explicit confirmation, the folder is removed. |
| Guest | A profile of kind `guest` is created and removed when the guest session ends. Any left behind by a crash are removed at the next start. |

**Captures come first.** A capture is written to disk before its attempt is scored or
stored. If it cannot be written, for any reason, nothing is recorded: no attempt and no
evidence. The learner is told that recording has stopped, and exercises that need a capture
pause until it works. The attempt row and its parts are written in one transaction.

**A capture with no row is expected, and harmless.** Three things leave one: a take that
was set aside, a trace abandoned when a lesson was left (files 03 and 06), and an answer
lost to a crash between its capture and its row. Nothing reads such a file but the tools
that study raw captures, and it stays in the folder until the profile is deleted.
They are kept on purpose. Every stroke and every recording is kept so that scoring can be
run again as it improves, and a take that was set aside is part of how an answer was
reached. `learner captures` reports how many there are and how much room they take.
Duplicating copies the folder whole. An export includes them unless the learner chooses
to leave them out, which the export's own message offers.

### 4.18 Simulated learners

Tuning the settings on a real learner would take months, so the model is first exercised
against profiles of kind `simulated`.

- **Ground truth deliberately unlike the memory engine.** Each simulated learner has a
  hidden strength per node and skill with its own forgetting law, and the chance of getting
  a whole right depends on the hidden strength of its parts. Testing the engine against a
  copy of itself would prove nothing, and the engine's own simulator has no graph.
- **Behaviour**: guesses succeed at each exercise's declared chance; response time is drawn
  from a spread whose centre shortens as hidden strength grows; a share of answers are
  attention lapses. A simulated learner who guesses at a cold check that is asked again
  with nothing confirmed in between repeats its first choice, as a person would. The
  repeated checks of one side are then one draw and not three, which is how often a real
  guesser would pass them (file 07 section 7).
- **Starting points** set the hidden strengths only: zero; strong oral and no reading or
  writing; a general level with one technical field already strong. The program's own record
  for a simulated learner always starts empty. Everything it comes to believe, it has to
  find out through generated attempts.
- **Interface**: a simulated learner uses the same commands as the app, so the whole chain
  is exercised.
- **Measured**: true retention at a later test, questions per item learned, whether the
  allowance settles or oscillates, the longest any item waited as a candidate, how fast the
  edge is found, and how well shown confidence matches hidden strength.

### 4.19 Settings and starting values

Kept in one place in code and overridable per profile. All are starting values. Replay
applies the current value of each to the whole record.

| Setting | Start | Used in |
|---|---|---|
| `session_gap` | 30 minutes | 2.1 |
| `loop_idle` | 5 minutes | 3.4 |
| `target_retention` | 0.90 | 4.3 |
| `refit_min_reviews`, `refit_days` | 1000, 30 | 4.3 |
| `known_guess_limit` | 0.01 | 4.4 |
| `firm_floor` | 0.7 | 4.4 |
| `inferred_min` | 0.45 | 4.4, 4.7 |
| `easy_pace`, `good_pace`, `good_marks` | 1.2, 2.5, 2 | 4.2 |
| `neat_mark` | 0.8 | 4.2 |
| `mark_penalty` | 0.25 | 4.6 |
| `fluency_smoothing` | 0.4 | 4.6 |
| `fluent_percentile`, `fluent_window`, `fluent_min` | 20, 200, 30 | 4.6 |
| `start_pace`, per skill | Set in file 07 section 4.4: guesses, to be replaced from the first recorded traces | 4.6 |
| `fluency_base_days` | 30 | 4.6 |
| `think_floor`, `pace_cap` | 150 ms, 4.0 | 4.6 |
| `indirect_half_life` | 30 days | 4.7 |
| `indirect_gain`, `indirect_hop` | 0.5, 0.5 | 4.7 |
| `fluency_floor` | 0.5 | 4.8 |
| `step_shaky`, `step_fluent` | 0.5, 0.8 | 4.8 |
| Allowances: start, floor, ceiling | 3/3/3, 1/1/2, 5/5/5 | 4.9 |
| `recall_low`, `recall_high`, `recall_smoothing`, `recall_items`, `recall_min_new` | 0.80, 0.90, 0.2, 30, 5 | 4.9 |
| `unsettled_max` | 40 | 4.9 |
| `age_gain`, `route_bonus`, `pattern_value` | To be set in simulation | 4.10 |
| `phrase_new_words` | 3 | 4.10 |
| `destination_share`, `route_max` | 0.4, 50 | 4.10, 4.14 |
| `edge_bracket`, `edge_max_checks` | 20, 16 | 4.11 |
| `prior_skip`, `prior_smoothing`, `breeze_weight` | 0.1, 0.2, 0.5 | 4.11 |
| `due_suggest`, `repeat_gap` | 10, 5 | 4.12 |
| `prove_gap`, `prove_suggest` | 20 first tries, 20 skills | 4.12 |
| `mixup_drills` | 2 | 4.12 |

The three settings measured in days are rates of fading and a limit on how often a
background task runs. None of them makes the learner wait.

### 4.20 The shared example

Suppose the build has a one-character word for 女 and none for 子, and that 子 carries the
hint "child".

- **First run.** A profile is created silently. The opening checks are rung 1 of each
  family's ladder. Each is answered "don't know". All three edges are zero.
- **First loop.** Suppose the best-ranked word is 好. It brings `char:好`, `char:女`,
  `char:子`, `sound:hao3` and the meaning good. 女 has a word of its own, which goes ahead
  and brings `sound:nv3` and the meaning woman. 子 has none, so it arrives inside 好's item
  with its hint. Cost: three shapes, two sounds, three meanings. That fits 3/3/3. The loop
  is two items: 女, then 好.
- **Teaching.** The lesson engine introduces each node, showing stroke order, has the
  learner say and write the words, and records `introduced` for every node it presented.
  First tries in this loop are graded at most `good`.
- **A handwritten answer.** Later in the loop the learner hears 好 and writes it. First try,
  correct, strokes in order, but with a long pause before the fourth stroke and one undone
  stroke. The pause lengthens the pace ratio; the undone stroke is one mark. Grade: `hard`
  or `good` depending on pace. The memory state for `char:好`, `write` is created and the
  item is proved at once. If the answer was quick enough for confidence to reach
  `firm_floor`, it is also firm at once. It is `learning`, not `known`, until a proving run
  reaches into a second session.
- **Indirect evidence.** The scorer's part scores are 0.9 for the 女 strokes and 0.4 for the
  子 strokes. `char:女`, `write` gains 0.5 × 0.8; `char:子`, `write` loses 0.5 × 0.2, even
  though 好 passed. The answer also gives `word:好:hao3`, `read` credit of 0.3.
- **Stroke order.** Had the shape been right with two strokes in the wrong order, the answer
  would not have been correct, and the follow-up would show the order and ask for 好 again.
- **Next session.** A clean, quick 好 makes `char:好`, `write` known, gives a fluency
  observation near the learner's fluent pace, and the item's colour moves toward green.
- **Waiting for proof.** In that first loop 好 was chosen by ear three times from three
  pictures, all right, and 女 four times, the closing question being the fourth.
  `guess_left` is one in twenty-seven for 好, 0.037, and one in eighty-one for 女, 0.012.
  Neither is under one in a hundred: `listen` on each is waiting for proof. So are their
  `read`, and the `speak` of each, right once at one chance in four. None of this is
  unsettled. Twenty first tries later, review offers each once more, as `unproved`. By
  then a second loop has brought the learner past four pictures. One more right answer
  on a field of four brings 好's 0.037 down to 0.009, and 女's 0.012 down to 0.003:
  both proved. `speak` needs three more.
- **你 and its pieces.** When 你 is taught it brings 亻 and `sound:ni3`. 亻 is shown as a
  form of 人, which is met already or comes first. Its other piece, 尔, is a one-off piece:
  it is shown as part of 你 and costs nothing. It has no node, no state and no questions.
- **A character inside a word.** Hearing 你好 and writing both characters is one question
  about `word:你好:ni3hao3`, `write`, and also a direct first try for `char:你`, `write` and
  for `char:好`, `write`, each judged and timed by its own strokes. The word brings
  `sound:ni2`, the sound 你 takes before a third tone, if the learner has not met it.
- **A grammar word.** 吗 is taught in a building-block loop: its shape, its parts, its sound,
  and a mark that its meaning comes with a pattern. It costs no meaning.
- **Phrase loop.** Once 吗 is met and 你好 is firm for reading, the pattern "question with
  吗" is eligible through the phrase 你好吗. 吗 is the pattern's own grammar word, so being
  met is enough: without the microphone nothing could have checked its form before a
  phrase. The pattern costs one meaning. If the learner took in 你好 quickly and cleanly,
  that can be the same sitting. In the loop they hear 你好吗, see 你好 with a gap after it,
  and write 吗. That is a direct first try for `char:吗`, `write`. If 你好吗 is the
  pattern's only ready phrase, the pattern is thin: it is taught, and cannot become known
  until a second phrase exists.
- **A learner who is not at zero.** They pass rung 1 of the oral ladder, then rungs 2, 4, 8,
  16 and 32, and fail rung 64. Checks between 32 and 64 bracket the edge. Words below it
  stay unmet and are queued for cold checks. Their `write` check fails at rung 1, so the
  writing edge is zero. When 你好 comes up as a loop item, its oral side is marked `check`
  and its shapes `teach`: one `listen` question on a field of eight pictures. If it is
  right, the word is heard once with its picture in place of being taught by ear in
  full, the lesson teaches the characters, and the loop's own questions prove the ear.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| `fsrs` crate 7.0.0 for the memory engine | Maintained reference implementation; BSD-3-Clause; no machine-learning framework since 7.0.0; runs both parameter forms; includes fitting | Research pass, crate pages | Implement the published formulas directly. The scheduler-only crate found is two versions behind. |
| Engine state stored as plain columns | The crate's state type is not reported to support loading from storage directly | Research pass | None needed |
| The 34-parameter form of the engine | It keeps fractions of a day; the 21-parameter form rounds to whole days | Read in the crate's source for 7.0.0: the older form rounds elapsed time, the newer does not, and the newer is the default | The 21-parameter form, accepting that repeats within half a day look alike |
| Fitting inside the Rust core, in the background | The crate ships its own fitting routine, so no Python is needed at run time | Research pass | Keep the default parameters. The Python fitting tools are confirmed for the 21-parameter form only, so they are no fallback here. |
| `rusqlite` with bundled SQLite, plus `rusqlite_migration` | One file per profile; backup mechanism for duplicate; migrations keyed on the database's own version number | Research pass: versions 0.43 and 2.9, which must be pinned together | `VACUUM INTO` for copying |
| UUID version 7 for IDs | Sortable by time, unique across profiles | `uuid` crate has a `v7` feature | None needed |
| Tauri's per-app data folder | Standard location, one call | Research pass | None needed |

Exact function names in these crates are confirmed when the project is scaffolded.

## 6. Failure cases

| Case | What happens |
|---|---|
| `user.db` is missing or unreadable | The profile is listed as damaged and is not opened. Captures are untouched. The learner can import an export. |
| A migration fails | The pre-migration backup is restored and the profile stays on the old schema, unopened, with an error. |
| Derived tables are stale, missing or marked incomplete | Rebuilt by replay before use. |
| A capture cannot be written, including when the disk is full | Nothing is recorded for that answer. The learner is told, and exercises that need a capture pause. Nothing is half-written. |
| The database cannot be written | The answer is refused with an error before the question is marked answered. A capture already written is kept and logged. |
| Speech assessment becomes unavailable after submission | The attempt is stored unscored with its capture. It supplies evidence after an eligible rescore. |
| The clock moves backwards | Elapsed times are floored at zero and the session is flagged. |
| Content changes under a profile | State for retired nodes is kept and hidden. New nodes start unmet. Replay runs. |
| A refit predicts worse than the current parameters | It is discarded. Nothing changes. |
| The allowance cannot fit any candidate | The cheapest candidate is offered alone. |
| A phrase loop is asked for and no pattern or new word is available for one | A building-block loop is returned, with the reason. |
| An unmet pattern has no phrase whose other words all need nothing unmet and are firm for reading | Where some phrase has every word met, with all it needs, the phrase loop is built with refreshers (4.10). It is not refused. |
| An unmet pattern still needs an unmet word, or every one of its phrases contains one | No phrase loop takes it yet. The words it is waiting for, those it uses and those of the phrase that lacks the fewest, are offered in a building-block loop, whatever their tier. |
| The learner opens a node that is never asked on its own | The check is put through the commonest ready character or word that contains it. |
| Everything ready has been met and nothing is left to teach | No loop is offered, with the reason `all_met`. Review and cold checks continue. |
| A loop is left unfinished | Within `session_gap` file 07 resumes it. After that it is closed. Its items that were never introduced are candidates again. Its taught items with a skill still unasked are carried, once, by the next loop (4.10), and those skills are owed in review (4.12). |
| A skill of a taught node cannot be asked at the moment, as a spoken one cannot with the microphone off | It is left out of every proposal while `learner_set_askable` says so, and is owed as unasked once it can be asked. |
| A guest session ends abnormally | The guest folder is removed at the next start. |
| The content has gained a node beneath something already taught | It is unmet unless a proof covers it. The word is a candidate again, and a loop teaches what is new in it (4.15). |
| A node that is never asked on its own has no ready character or word that contains it | It cannot be checked or routed to. `learner_cold_check` and `learner_set_destination` say so (4.11, 4.14). |
| A capture has no row | Expected (4.17). Nothing reads it. |
| A grammar word has no ready phrase to be used in | It is held back until a build brings one (4.10). |
| Everything is met, skills are waiting for proof, and nothing else can be asked | The gap gives way, and the stream goes on with them (4.12). |
| What is left to teach cannot be taught in this build, or with what is switched on | No loop is offered, with the reason `waiting` (4.10). |
| A cold check is asked again with nothing confirmed in between | Its right answers count as one (4.4). |
| An import file fails a check | It is refused whole, with the reason. Nothing is unpacked. |
| A skill is right every time it is asked and still not proved | It is waiting for proof (4.4). Review asks it again after `prove_gap`, and it is not counted as unsettled while its memory holds. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| The indirect weights help more than they mislead | Simulated learners with part dependence, with and without indirect evidence | Lower the weights, or drop a flow entirely |
| A character written inside a word is as good a sign of knowing it as one written alone | Simulated, then real: compare recall of characters first proved inside words with those proved alone | Count it at a reduced weight |
| The allowance rule settles instead of oscillating | Allowance traces from simulated learners at three ability levels | Wider recall band or slower smoothing |
| `firm_floor` separates words that hold up inside a phrase from words that do not | Failure rate of known-word positions in phrase questions, by confidence at the time | Move the floor |
| A run of correct answers across two sessions is a fair sign of recall after a break | Recall at a later test for items known by that rule | Require a longer run, or a minimum memory fade between the answers |
| The fluency model (own fast end as the bar, thinking plus working time, doubling time for fade) matches real behaviour | Real traces once they exist | Refit its settings; the stored record does not change |
| Default engine parameters are tolerable for writing and speaking, which differ from flashcards | Calibration of predicted against simulated, then real, recall per family | Earlier refit, or hand-set starting parameters per family |
| One thousand reviews per family is enough to refit | The held-out comparison itself decides each time | The refit is simply not adopted |
| A ladder ordered by commonness has a usable edge | Simulated learners with uneven prior knowledge | More checks, or ladders per domain |
| Response time on a trackpad is steady enough to separate `easy` from `good` | Spread of the learner's own times on proved items | Widen the bands, or use marks only |
| A field of eight pictures is practical on screen with clear pictures | File 07's design, then real use | A smaller field and more repeats |
| With a spoken syllable declared at one chance in four, spoken skills are still proved fast enough. A skill waiting for proof is asked again in review and is left out of the count of unsettled nodes while its memory holds, so it no longer chokes the flow of new material. | Simulated learners with file 07's guess chances: review questions and loops before a one-syllable word's `speak` is proved | File 07 asks spoken skills more often in a loop; or `prove_gap` is shortened |
| A gap of `prove_gap` first tries is long enough for a second right answer to be more than an echo of the first, and short enough that proof does not drag | Simulated, then real: the share of `unproved` questions failed, and the number of loops before a word of the first loop is firm | Move the gap; or ask until proved inside the loop, however small the field |
| Counting effort in the grade and again in fluency does not hold back a learner who is slow and sure | Simulated learners with long, steady response times: questions needed to reach firm, beside a quick learner's | Grade every right answer `good`, and leave effort to fluency alone |
| The crate's built-in fitting works for the 34-parameter form on a single learner's history | Scaffold | Keep the default parameters |

## 8. Build steps and acceptance checks

1. **Profile store.** Create, duplicate, export and import. An exported and re-imported
   profile replays to identical derived state. Every attempt row in a duplicate or an
   export has its capture. An import file that names a path outside its folder, or
   holds a database newer than the program, is refused and nothing is unpacked. A
   capture with no row is left where it is and read by nothing. A guest folder left behind is removed at
   start. A failed migration leaves the original intact.
2. **Lasting record.** No lasting row is ever updated or deleted; a second write to the same
   attempt is rejected. `seq` has no gaps or repeats. A capture exists on disk before its
   row does, and when the capture cannot be written no row appears.
3. **Replay.** Replaying the same record twice gives identical derived tables. Deleting the
   derived tables and reopening restores them. State built row by row equals state built by
   a full rebuild. Adding a rescore row triggers a rebuild that uses the new score. An
   attempt rescored twice is read with the parts of its second rescore only. `learner
   rescore` run with unchanged scorers appends nothing; after a scorer changes it appends
   one rescore for each attempt whose result differs, a built answer among them. A rebuild
   stopped halfway is detected and run again. A restart followed by its cancellation gives
   the state from before the restart, with whatever was answered in between counted as
   well. Restarting `write` on a word's character leaves the word met and its `listen`
   still reviewed; the character has no stroke order on record, and the word is a
   candidate again. A part's `write` restarted after its character was proved has no
   stroke order on record either. A concept code retired with a replacement is read as
   that replacement. A part that a new build adds beneath a taught character is unmet,
   and its word is a candidate.
4. **Interpretation and memory.** A wrong fast answer gives `again`. A slow correct answer
   gives `hard`. Only first tries reach the engine. A first try in the introducing loop is
   never `easy`. A pause changes the pace ratio and is not counted as a mark. A right shape
   in the wrong stroke order is not correct. A spoken answer the scorer could not tell
   gives no grade and no fluency observation, and leaves every state as it was; when a
   rescore later judges it, replay reads that result as the question's first try. A
   calibration row, once appended, is never changed, and `learner_calibration` returns the
   newest, or the row with the ID asked for. `learner_unscored` lists an attempt stored
   while no scorer ran, and not a `practice` step, nor one a scorer saw and could not
   tell, nor a "don't know".
   A retake adds no mark, and a correct answer with a retake is graded `good` and gives
   no fluency observation. So does a right `sound_pick`. Two parts of one attempt that
   name the same node and skill, as the two 妈 of 妈妈 do, give that node one first try,
   right only if both are right. An unscored first try leaves a skill unasked.
5. **Characters inside words.** Writing 你好 gives one first try for the word and one each
   for 你 and 好. A character that appears only inside two-character words can become known
   for writing.
6. **Proved, known, firm.** Two correct answers on a four-choice exercise prove nothing; two
   on a twelve-picture field do, and so do three on the field of eight that file 07 uses.
   One right spoken answer of one syllable, declared at one chance in four, proves
   nothing; four do. One clean handwritten answer proves an item and, if quick,
   makes it firm in the same session; it becomes known only when the run reaches a second
   session. A wrong answer on a known item leaves it known, not proved and not firm. A
   pattern answered through one phrase only never becomes known. Three right answers on
   a field of three leave a skill waiting for proof, and its node is not unsettled. Once
   its memory has fallen to `target_retention` with nothing more asked, it is.
7. **Met.** A taught node is met. A word proved for `listen` meets its sounds, while its
   characters need separate evidence. One recognition pass meets nothing. A proof gained
   cold can lapse before the node reaches known standing. The recorded cue for the
   word's proof meets its pictured concept. A word proved cold in writing meets its
   characters and their parts. Their unseen hints still need exposure. No concept, character, part or
   sound is ever returned as a loop item. A word taught on top of a character that was met
   only by being shown makes that character taught, and the loop marks it `keep`. A
   character shown through `write` is named and not introduced again. One shown only
   through `read` is named and still traced in stroke order when the word's writing is
   taught. A character met through reading and then named in a phrase loop still has no
   stroke order on record: the word it spells stays a candidate, and the first item that
   teaches its writing traces it. A word proved by sight and by ear, needing nothing
   unmet, is still offered so that its writing is taught. A word proved by ear whose
   characters were all taught with other words is still offered so that reading it is
   taught. A part is not traced again when the learner has proved `write` on a character
   that contains it.
8. **Fluency.** A minute of hesitation before the first stroke lowers fluency. A
   character marked done forty-five seconds after its last lift adds forty-four of them
   to the thinking time of the next character, and none to its own. As a
   simulated learner speeds up, their fluent pace moves and the fluency of an unpractised
   item falls. Fluency of an idle item decays, more slowly for one with many fluent answers.
   An observation made with a mouse on an item whose record was made on the trackpad
   starts that record afresh. Handwriting done with a mouse leaves the trackpad's fluent
   pace unchanged, and a replay
   of the record, a simulated learner's included, keeps the two apart with no capture
   read.
9. **Indirect evidence.** Writing a correct 好 with a strong 女 and weak 子 raises credit on
   one and lowers it on the other. A failed 女 lowers 好 and, less, 你好. A direct answer on
   a node zeroes its credit. No indirect evidence appears in the history used for fitting.
   Repeated cold passes on a word by ear bring its sounds to `inferred`; a later failure
   lowers them again. 吗 written into a gap gives `word:吗:ma5` no `read` credit, since it
   tracks none.
10. **Confidence.** A perfectly remembered, very slow item shows `fluency_floor`. The three
    family views differ for a learner with strong listening and no writing. Roll-ups return
    coverage and strength separately, for each kind of target in 4.8. A character borrows
    reading and oral values only from its met one-character words. A one-character word met
    by ear alone shows zero for writing. 亻, whose full character is in the tier, is never
    the subject of a question: it is not queued for a cold check, and a mix-up of 亻 with
    人 is practised through a character that contains it. Its writing value is its indirect
    credit, returned with the mark, and passes one half once several characters containing
    it have been written well. Its `combined` value equals its writing value. A character with a hint of its own and
    no word, such as 子, shows its own `read` as its reading value. `learner_rollup` on a
    target none of whose members is met returns a share of zero and no average.
11. **Allowance and path, on simulated learners.** The allowance stays within its limits and
    settles. No candidate waits beyond a bound set from `age_gain`. Every ready tier-1 word
    and pattern is met before tier-2 candidates appear, held-back words apart, except on
    a destination route and for a word that a tier-1 pattern is waiting for. No loop contains a node that is
    neither met nor being introduced in it. A shape-only piece costs one shape and nothing
    else; a meaning that a character's link gives it there is charged with the character.
    人 gains unlock value from characters built on 亻. The route to 你好 includes
    `sound:ni2`. A character whose part hints at something else there than elsewhere
    charges that meaning, even when the part itself was met long before. With two phrases
    that each lack a different tier-2 word, a tier-1 pattern waits for one of them, and
    that phrase's missing word is offered while tier 2 is otherwise closed. A part whose
    hint has no picture is brought as a shape and charged no meaning. When the picture
    arrives, a rebuild on the new build still leaves the meaning unmet, and the next item
    that uses the part brings and charges it. A node that two items of one loop both
    bring is charged once. A check that fails leaves the loop's charge as it was.
12. **Loops.** A building-block loop has at most five items, each a word, apart from a carried pattern. 尔, a one-off
    piece of 你, costs nothing and has no state. A shape-only part arrives inside its
    character and is never the target of a question. 吗 is taught with no meaning cost.
    - No phrase loop introduces a character, and none takes a pattern that still needs
      something unmet: a pattern that uses 想 waits until 想 is met, and 想 is on offer in a
      building-block loop meanwhile.
    - No phrase is offered that contains an unmet character, or a word said with a sound
      not yet met, apart from its one new word. A tone that changes only where two words
      meet bars nothing: 我很好 is offered once its three words are. Apart from its one new
      thing and its pattern's own grammar words, every word of an offered phrase is firm
      for reading, unless the loop was built with refreshers, in which case it names the
      words it presents again. A word proved by sight alone, with its sounds unmet, keeps
      a phrase out until those sounds are met.
    - With one phrase whose words are all firm but one of them proved by sight alone, and
      another whose words are all fully met but one not firm, the loop is built from the
      second, with that word as a refresher.
    - The pattern for 吗 is offered to a learner who has never used the microphone, as soon
      as 吗 is met and 你好 needs nothing unmet and is firm for reading. In that loop 吗 is
      written into the gap of 你好吗, and the answer is a direct one for `char:吗`, `write`.
    - A learner who answers a loop quickly and cleanly can be offered a phrase using its
      words in the same session.
    - 的 taught before the learner has met any carrier of its sound's frames is charged
      one sound for the first frame's carrier. Taught after, it is not.
    - No question is put about a neutral-tone sound while the learner has met no carrier
      of its frames. Once one is met, the question plays that frame.
    - A loop of three words is left after two are introduced and closed as unfinished.
      The third word is a candidate again. The first two, each with a skill unasked,
      stand first in the next loop as carried items and count toward its five. When
      that loop runs to its end they are carried no longer, whatever it asked of them.
      If it is left unfinished too, the loop after it carries them.
    - With seven items carried, a loop holds five of them and the loop after it two.
    - `learner_loop` returns everything `learner_request_loop` returned when the loop
      began: the teach and check marks, the `keep` nodes, a phrase loop's phrases and
      the carried items, with the nodes it has introduced and its attempts. For a loop
      that has ended it says so. `learner_end_loop` stores `completed` and `left_out` in
      the `loop_ended` event, and the items left out are candidates again.
    - A profile closed and opened again within `session_gap` goes on in the same
      session, so two right answers on either side of that are not a run across two
      sessions. Opened after longer, a new session starts.
    - A word presented again in a later loop and named again to
      `learner_mark_introduced` has its next first try in that loop graded at most
      `good`.
    - `learner_mark_recap` names the loop and items. `learner_finish_recap` commits
      one conclusion for that mark. Reopening returns the start and conclusion
      as well as teaching events and original attempts in recorded order.
    - A loop closed more than `session_gap` after its last row has its `loop_ended`
      event in the loop's own session, and the row after it starts a new one.
    - When the allowance does not let the word 人 go ahead of 你, 人 is brought as a
      character with that word's first meaning, and the word 人 is still a candidate.
    - A grammar word for which `phrases_for` returns no ready phrase is not offered.
      Once a build brings a ready phrase that contains it, it is.
    - A contrast partner with no pattern of its own does not count as the second phrase
      a pattern must be answered through.
13. **Cold checks.** A zero-knowledge learner reaches the first loop after three answers. A
    learner with strong oral knowledge has the oral edge bracketed within
    `edge_max_checks`, sees no word marked `inferred` because of its position, and is taught
    writing from zero while the oral side of each item is checked with one question and, where
    that is right, presented briefly and not taught in full. Such an item does not come
    back as a candidate: it was named as taught, its sounds with it. Three right answers
    to one cold check asked three times with nothing confirmed between them leave
    `guess_left` at one in eight. A spoken cold check that comes back unscored settles nothing and uses up none of
    the search's checks.
14. **Proposals and review.** `learner_propose` returns a loop whenever a ready word or
    pattern that is not held back is unmet or still has something to teach, and `all_met`
    when none is. A tier whose only unmet word is a held-back grammar word is finished,
    and the next tier opens. A pattern that uses two words, one of them held back, is
    offered once the other is met. A request
    for a phrase loop that cannot be built returns the other kind with a reason. Review
    distinguishes owed work from extra practice even with three met nodes.
    With every met skill firm and nothing due it is empty, and says so. A
    learner who never reviews is never blocked, and their loops shrink to the floor. With
    every tier-1 word met, an unmet pattern, and no firm words at all, a phrase loop is
    still returned, with refreshers. Several destinations can be set and cleared one at a
    time.
    - On a new profile `learner_review_next(1)` returns the first opening check, and
      after each answer the next, until every search has ended.
    - A tracked skill of a taught node that was never asked is returned as unasked once
      the loop that taught it has ended, in no more than one place in three while
      anything is due. It does not count toward `due_suggest`. A grammar word's unasked
      writing is returned only when a ready phrase can carry it, and that phrase comes
      with it. The `write` of a word whose character has no stroke order on record is
      not returned: the word is a candidate for a loop instead.
    - Every item `learner_review_next` returns names one of the seven purposes. A mix-up
      comes with its partner.
    - A skill answered right once at one chance in four is returned as `unproved` once
      `prove_gap` first tries have passed, with its memory still above
      `target_retention`, and then not again for another `prove_gap`. A word's `speak`
      that has four right answers and waits only for its `listen` is not returned.
      `learner_propose` suggests review when `prove_suggest` such skills can be asked.
    - A pair confused once and drilled at once in a follow-up is offered once more in
      review, `prove_gap` first tries later, and then not again until the two are
      confused again.
    - With thirty proved skills that are not firm and one check ahead, that check is
      offered within three questions of the boundary.
    - A proved skill that is not firm is offered for speed once, and again only after
      `prove_gap` more first tries.
    - With an allowance of one and a destination set, the route still gets that one
      element.
    - `learner rescore` reports how many rescores judged against a clip that stood in for
      a lost one, and leaves a spoken attempt as it is while no proof of the scorer
      holds.
    - `learner_confidence` says whether each skill is proved, and
      `learner_record_attempt` returns the confidence of the attempt's own node and
      skill before and after. `learner_confusables` asked for eight returns only met
      items, those not firm for the skill after the mix-ups and lookalikes.
    - An attempt with the context `cold` that chose a wrong picture returns no follow-up
      and adds no mix-up.
    - With `speech.use` off, a word whose `listen` and `read` are firm and whose `speak`
      and `read_aloud` were never practised shows oral and reading values above one
      half. With it on, the same word shows them at half that.
    - `learner loops` gives a loop's length with a pause of ten minutes left out.
    - Defer one phrase context with `met`. A different valid phrase for the same skill
      is still offered. The first context returns after a new node is met, or the
      profile is reopened. A `content` deferral survives new things met.
      `learner_undefer(sound)` restores the contexts blocked by output.
    - Clear a sound deferral while its context is in `exclude`. Fetching another batch
      in the same scan skips that context. A later scan can consider it again.
    - With twelve skills waiting for proof, everything met and nothing else to ask, the
      stream offers the longest-waiting eligible skill below the normal gap and gives
      it `owed: false`. `learner_propose` recommends this review when no loop exists.
    - A pattern has exactly two playable phrases and a field of two. For each of
      `listen` and `read`, one pass per phrase leaves `guess_left = 0.25`. Either
      phrase continues to be offered until the seventh consecutive correct answer
      proves that skill. Before the second phrase is asked, only a previously unused
      playable phrase can advance diversity. A pattern with just one playable phrase
      waits for another context if its current run already contains that phrase.
    - Due `spell` ignores the initial teaching conditions. It waits while the tool
      is off or its audio is unavailable.
    - A lid closed for 40 minutes in the middle of a loop: the next answer starts a new
      session, although a rescore was written during the break, and that rescore's row
      starts none.
    - In a build that cannot trace, a word whose only lack is its stroke order is no
      candidate. With nothing else left, both `learner_propose` and a direct
      `learner_request_loop` give `waiting`. Restore tracing and the word becomes a
      candidate again.
    - Replay a proof whose prompt shows sense A after a content version promotes
      sense B to rank zero. A stays met under its saved ID or explicit replacement.
      B remains unmet and the changed word is a candidate to teach its new meaning.
    - A carried pattern takes its phrases from the installed build, and a carried item
      the build no longer has ready is not carried.
    - With the oral search at rung 2 and the reading and writing searches at rung 1,
      the stream offers the two checks of rung 1 before the oral check of rung 2.
    - With all three searches at rung 64 and the oral check of it failed, the stream
      offers the reading and writing checks of rung 64 before the oral check of rung 48.
    - A search whose next rung's word has been met since takes the rung above it, and so
      does one whose check was deferred. With the pad unable to score, the writing
      search waits and the other two run.
    - What `learner_set_askable` leaves out stays out on the opening screen, between
      runs, until it is told otherwise.
    - A loop the learner chose against the program's suggestion has `asked_by` set to
      `learner` in its row.
    - The question that follows a mix-up shown in review is stored as a `diagnosis` and
      leaves `guess_left` as it was.
    - A learner whose `listen` on a word is not proved gives four right spoken answers
      for it: `speak` is not proved. Once `listen` is proved, it is.
    - A follow-up answered right leaves `guess_left` and the memory state as they were.
    - After `learner_set_askable` leaves out `speak` and `read_aloud`, no proposal, review
      batch or carried item names either, and a word whose only unasked skills are those
      is not carried.
    - `learner_exercises_seen` lists exactly the exercise types in the attempt record.
    - `learner_flag` with no asset records a mark on a character's strokes. With an
      asset, the event holds the asset's role, `source` and `source_ref`, and `learner
      flags` exports each event with its ID.
15. **Refit.** A parameter set that predicts the newest fifth worse is not adopted. Adoption
    triggers a replay that applies the new set to the whole history.

## 9. Carried forward

- **File 03**, now written, settles: how strictly stroke order and direction count and how
  an order error is reported apart from a shape error; the thinking and working time of
  each character written inside a word; the definitions of pause, undone stroke, restart
  and interruption; per-part scores; and the handwriting grade.
- **File 05**, now written, supplies clips for sounds and for phrases as well as words. It
  reads `listen` firmness from this file to choose a clip's pace and voice, and keeps its
  four audio settings as preferences here.
- **File 06**, now written, gives a score for each syllable of a spoken word and names the
  sound that was said when the wrong one was, so that tone and consonant mix-ups are
  recorded. It keeps two preferences here, `speech.use` and `speech.sounds`, and reaches
  calibrations and stored attempts through the commands of 3.2. Section 4.7 has a row for
  the syllables of a spoken word and needs none for a spoken phrase: a phrase is never the
  subject of a spoken question. It is spoken as practice, or to ask about one word in it,
  which is the case that row covers.
- **File 07**, now written, settles what this file left to it:
  - the exercise catalogue with pass mark, guess chance, signals and unit of work for each
    type, and the `start_pace` values;
  - how stroke order is introduced with each new character and part, and how an order error
    is corrected;
  - how a shape-only piece and a grammar word are presented, including the mark that a
    meaning comes later;
  - the phrase exercise that leaves a grammar word out for the learner to write or build.
    It is the one check of a grammar word's form that needs no microphone, and the only
    way such a word is ever written from memory;
  - what a read-aloud step becomes when the microphone is not in use: practice that is
    recorded and never interpreted, so it is no second check;
  - how a node marked `keep` appears inside its item: named, with its stroke order still
    traced where the learner has never written it; and how a refresher is presented;
  - how an item opens with a cold check of a side marked `check`;
  - fields of pictures, with matching dropped; the opening checks; symbols and Mandarin
    labels for controls; follow-ups, picture strips and contrasts;
  - the control for marking a picture or clip as seeming wrong, which now also takes an
    earlier form and a character's strokes.
- **For a loop left unfinished**, file 07 relies on three things added here in revision
  9: carried items (4.10), so that the teaching of an item is not left half done;
  unasked skills in review (4.12); and `learner_loop`, from which it works out where a
  loop stands.
- **File 08**: how a roll-up with no average is drawn, and a node that cannot be asked
  yet because nothing ready contains it; starting over on part of the graph, which file
  07 leaves to the map, with what a restart of one skill does and does not undo (4.16);
  how
  the route to a node is shown after a failed attempt at it, which 4.11 promises and no
  command returns short of setting a destination; the three family views and the
  combined one; a distinct look for `inferred`
  and for not yet met; how a node known by inference alone is drawn, whether a shape-only
  piece or a squeezed form such as 亻; the frontier from `learner_frontier`; attempting any
  node from the map; setting destinations and showing routes.
- **File 09**: cold checks on entering a field, where English may serve as the meaning side.

## 10. Change log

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
