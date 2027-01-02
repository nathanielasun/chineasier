# 02 Learner model, scheduler and profiles

Shared names come from [00-contracts.md](00-contracts.md); the graph it reads is defined in
[01-knowledge-graph.md](01-knowledge-graph.md). This file defines how the program works out
what a learner knows from how they interact, what it proposes next, and how each learner's
state is stored.

The program behaves like a patient native speaker: it listens to what the learner struggles
with, never assumes knowledge, never locks anything, and builds each new thing from what is
already known.

Decisions taken for this module:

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
| `loop` | `loop_id`, `session_id`, `kind` (`block` or `phrase`), `started_at`, `asked_by` (`program` or `learner`), and the loop exactly as `learner_request_loop` returned it (3.5). Written by that command, so that the loop can be read back at any time (`learner_loop`). |
| `attempt`, `attempt_part`, `rescore`, `rescore_part`, `calibration` | As defined in file 00 section 6. |
| `event` | `event_id`, `at`, `kind`, `node_id`, `data`. The learner's choices and the program's teaching acts (below). `event_id` is a UUID of version 7, like an attempt's, so no two events of any two profiles share one. |
| `params` | `params_id`, `family`, `engine`, `values`, `fitted_at`, and `basis`, the number of first tries it was fitted on. Every set of memory-engine parameters ever fitted. |

**Sessions.** A session is a stretch of the learner's activity with no break longer than
`session_gap`. It is what "known" is counted in (4.4).

- **A new session starts** with a profile's first learner row; with the first learner row
  written more than `session_gap` after the last one; and with the first learner row
  written after the content version or the app's version has changed.
- **A learner row** is an attempt, the `loop` row of a loop begun, an event of the
  learner's own choosing, a look on the map among them (`looked`), or a teaching act they
  went through: `introduced`, `recap`, `recap_ended` and `spelled`. Rows the program
  writes by itself, a `loop_ended`, a rescore, a parameter set adopted or a calibration
  carried forward, neither start a session nor keep one going: a rescore written in the
  middle of a long break must not join the two sides of it.
- **The gap is wall time**, which runs while the machine sleeps. Closing the program and
  opening it again inside that time continues the session.
- **A loop stays in one session.** While a loop is open its rows go to its session,
  however late they come. A loop that was left for longer than `session_gap`, or that was
  begun under another content or app version, is closed before anything else is recorded.
  File 07 closes it when the learner comes back to a lesson (its section 4.11). A learner
  row can also reach this file without passing file 07, as a destination set on the map
  does. Where such a row would start a new session while a loop is open, this file closes
  the loop before it writes the row, as `learner_end_loop` closes one left unfinished,
  with the items it was to introduce and had not as `left_out`. So the first answer after
  a long break is never an answer in the old loop, and the `loop_ended` row of a loop
  closed late is the last row of its own session.

`user.db` holds nothing that identifies the profile and nothing that is edited in place. The
profile's ID and creation date live in `profile.json` (file 00 section 8.1), so duplicating
or importing a profile changes no row. The schema version is SQLite's own version number
for the file, which the migration tool keeps.

Event kinds. A kind of event that is about one node holds that node in `node_id`: the node
introduced, spelled, consulted or looked at, the destination set or cleared, and the node
whose picture, clip, earlier form or strokes were flagged. In every other event `node_id`
is null: a flagged sentence of a text has no node, and a `restart` or a `recap` keeps its
nodes as a list in `data`, even where the list holds one. `data` holds the rest, as the
table says.

| Kind | Meaning |
|---|---|
| `introduced` | A node was taught in a loop, or, for a term met in a passage, in a reading (file 09 section 4.22). This is exposure, not an answer. `data` names the loop or the passage, and for a character or part says whether its stroke order was traced (4.5). |
| `recap` | A loop that was left, or that carries items, began by asking them again (file 07). `data` names the loop and the items to be asked. |
| `recap_ended` | The recap finished. `data` names its mark, the loop, any items skipped and whether the remaining introductions may go ahead (file 07). |
| `loop_ended` | A loop finished, or was left unfinished. `data` names the loop, says which of the two (`completed`), and lists the items it was to introduce and did not (`left_out`). |
| `destination_set`, `destination_cleared` | The learner chose or dropped a destination. |
| `restart` | The learner asked to start over on a set of nodes and skills (section 4.16). `data` holds the two lists that `learner_restart` was given. |
| `restart_cancelled` | The learner took a named restart back. `data` names that restart's event. |
| `params_adopted` | A fitted parameter set came into force. `data` names its `params_id`. |
| `preference_changed` | A setting changed. `data` holds its key and its new value. |
| `flagged` | The learner marked a picture, a clip, an earlier form or a character's strokes as seeming wrong (section 4.13). `data` says what was marked, fully enough to find it again after the content has been rebuilt: the asset's ID, or none for strokes; its role (`picture`, `clip`, `origin_form`, or `strokes`); the `source` and `source_ref` of the asset's row as they then stood; and the content version. A sentence of a passage marked in a reading has the role `text`, and `data` then names the passage and the phrase (file 09 section 4.12). |
| `spelled` | A word's pinyin spelling was shown for the first time (file 04). |
| `consulted` | The learner opened the card of a word in a reading (file 09 section 4.21). `data` names the passage, the phrase and the word's place in it. It changes nothing in memory. What it changes is what is owed (4.12) and what that passage may ask of the word. |
| `looked` | The learner looked at an unmet node on the map, in one of the ways that file 08 section 4.9 lists. |

### 2.2 Derived state

Rebuilt from the lasting record by replay (section 4.15). Safe to delete.

| Table | Key | Holds |
|---|---|---|
| `exposure` | `node_id` | Whether the node is met, and whether by being taught or by being shown, with the skill it was shown through. For a character or part, whether its stroke order has been introduced (4.5). For a word, whether its spelling has been shown (a `spelled` event). Whether the learner has looked at it on the map (a `looked` event, 4.11). |
| `state` | `node_id`, `skill` | `status`, the memory engine's three state values, `last_direct_at`, `guess_left`, the sessions the current run of correct answers spans, the phrase IDs in that run for a pattern skill, `params_id`. |
| `fluency` | `node_id`, `skill` | The skill's pace record, kept as a time, and the kind of device it was made with (4.6); `last_at`; count of observations; count of fluent ones. |
| `indirect` | `node_id`, `skill` | Accumulated indirect credit from −1 to 1, `updated_at`. |
| `mixup` | `node_a`, `node_b`, `skill` | Count and last time the learner gave one for the other; how many times the pair has been drilled since, and when it last was (4.12). |
| `baseline` | `skill`, `device` | The learner's fluent thinking time and fluent working rate, and how many answers they rest on. For `write` and `assemble`, one per kind of input device, which is the attempt's `device` signal (file 00 section 5.6). |
| `allowance` | `kind` | Current allowance for shapes, sounds and meanings, and the smoothed recall behind each. |
| `edge` | `family`, `scope` | Where the edge search stands: furthest pass, nearest failure, checks used (4.11). |
| `prior` | `family`, `scope` | Running estimate of how likely an unmet word above the edge is to be known already (4.11). |
| `eligible` | `node_id` | The loop count at which a word or pattern last became a candidate, for the ageing rule (4.10). |
| `preference` | `key` | Current value of each setting the learner has changed. |
| `replay` | | Rules version, content version, parameter sets in force, the last `seq` applied, and whether the last rebuild completed. |

A **scope** is a tier (`tier:1`) or a domain.

## 3. Interfaces

### 3.1 Profile commands (UI)

The profile returned here has the fields of `profile.json` in file 00 section 8, and one
that the file does not hold: `damaged`, which is true where the profile's `user.db` is
missing or unreadable (section 6). That is how a list of profiles says so. `id`
means its `profile_id`, and `name` is its display name as text. Section 4.17 defines
when a profile becomes visible and how confirmation, copying and recovery work.

| Command | Successful result |
|---|---|
| `profile_list()` | The list of visible profiles. |
| `profile_create(name)` / `profile_rename(id, name)` | The created learner profile or the renamed profile. |
| `profile_open(id)` | The profile now open, after migration. |
| `profile_duplicate(id)` / `profile_import()` | The profile created by copying or importing, with its assigned ID. Null from `profile_import` where the learner chose no file. |
| `profile_export(id, include_unreferenced)` | True once the archive is complete, and false where the learner chose no place for it. `include_unreferenced` is true or false: whether the archive holds the captures that no attempt names (4.17). |
| `profile_archive(id)` / `profile_delete(id)` | Returns nothing on completion. Settings asks the learner to confirm before it sends `profile_delete` (4.17). |
| `profile_guest_start()` / `profile_guest_end()` | Start returns the temporary profile. End closes it and returns nothing. |

For import and export the core itself opens the system's file dialog, so the web view
holds no path of the archive. Errors use file 00 section 9.

### 3.2 Learner commands (UI and lesson engine)

The shape of what each takes and returns is in 3.5. The web view calls only the commands
that files 07 and 08 name for it, in their sections 3. Every other command is called
inside the core. Five are never opened to the web view, because what they carry holds
expected syllables, answer keys and capture paths: `learner_record_attempt`,
`learner_record_rescore`, `learner_attempt`, `learner_unscored` and `learner_loop`. A
screen is sent the step, the feedback or the map view that files 06 to 08 make from them.

| Command | Returns |
|---|---|
| `learner_propose()` | The loop on offer, as a preview, and what review holds. One activity is marked as suggested, or the opening checks on a new profile. The loop is absent with `all_met` when nothing is left to teach, held-back words and patterns that wait for a technical term apart (4.10). It is absent with `waiting` when what is left needs a teaching capability the lesson engine lacks (4.10). |
| `learner_request_loop(asked_by)` | The loop, planned against the build as it now is, with carried items resolved against it. `asked_by` records whose choice started the loop. An empty result uses the same `all_met` and `waiting` distinction as `learner_propose`. |
| `learner_review_next(n, exclude)` | The next batch of at most `n` offers. `exclude` lists the contexts the lesson engine has found unplayable in the run in hand, which are passed over (4.12). A live ladder search precedes other checks in its section and is all the stream holds on a new profile. An empty batch means there is currently no offer with those filters. |
| `learner_cold_check(node, skill)` | The check and its ordered contexts for a node the learner opens. A node asked through a whole starts with its commonest ready host. |
| `learner_record_attempt(attempt, parts)` | Stores the attempt and its parts and updates state. Returns how the skill stood before and after, and a follow-up if one is warranted. |
| `learner_record_rescore(attempt_id, result, parts)` | Appends a rescore and its parts for an attempt already stored: one stored unscored and scored later, or one scored again by a newer scorer. Starts the rebuild of 4.15. |
| `learner_mark_introduced(loop, nodes)` | Records that the loop has taught these nodes, brought concepts included, and for each character or part whether its stroke order was traced. A node the loop presents again, as a refresher or after a missed recap (file 07), is named again (4.2). For a term met in a reading, the passage's ID is passed in place of the loop's (file 09). |
| `learner_end_loop(loop, completed, left_out)` | Records the end of a loop: whether it ran to its end, and the items it was to introduce and did not, which are candidates again. |
| `learner_mark_recap(loop, items)` | Records the start of a recap and returns its event ID for the question prompts. |
| `learner_finish_recap(loop, recap, skipped, allow_new)` | Records one `recap_ended` decision per mark. A retry returns the recorded decision. File 07 uses the returned decision before planning additional introductions. |
| `learner_loop(loop)` | The loop as planned, its events, its original attempts in recorded order, and whether it has ended. |
| `learner_set_askable(skills)` | The skills the lesson engine can ask now: those with a generally available exercise, a skill that is switched off left out. The set is held in memory, between runs too, and is not recorded. A capability shared by only some questions of a skill is checked on the individual prompt. |
| `learner_exercises_seen()` | The exercise types that appear in the attempt record, so that file 07 can tell the first use of each. |
| `learner_confusables(node, skill, n)` | Items the learner has mixed up with this one, then the graph's lookalikes and close sounds, and then, where more are asked for, other met items of the same kind that are not firm for the skill. For use as contrasts and wrong-answer choices. Every item returned is met. |
| `learner_set_destination(node)` / `learner_route(node)` | The route to it and its cost (4.14). The first sets the destination unless it would steer nothing, and the second sets nothing: it is how the map shows the way to a node after a failed attempt at it. |
| `learner_clear_destination(node)` / `learner_destinations()` | Drops one destination; lists those active. |
| `learner_restart(nodes, skills)` / `learner_cancel_restart(event)` | Starts over on part of the graph; takes a restart back. |
| `learner_flag(node, asset)` | Records that a picture, a clip or an earlier form seemed wrong, or, with no asset, a character's strokes. It reads the asset's role, source and source reference from the content, through file 01's `asset`, and keeps them in the event (2.1). Changes nothing else. |
| `learner_mark_spelled(words)` | Appends a `spelled` event for each previously unseen word after file 07 acknowledges its display. Repeating the acknowledgement leaves one event per word. |
| `learner_spelled()` | The words whose spelling has been shown, for file 08's sounds sheet. |
| `learner_mark_consulted(passage, phrase, ord)` | Appends a `consulted` event for the word at that place of that phrase, unless the record already holds one for that word in that passage. Returns nothing. |
| `learner_flag_text(passage, phrase)` | Records that a sentence of a passage seemed wrong, as a `flagged` event with the role `text`. Changes nothing else. File 09 does not give that passage to the learner again. |
| `learner_readings()` | What the record holds about readings: the passage questions used, the passages marked, and the words whose cards were opened. File 09 chooses a passage from it (its section 4.17). |
| `learner_mark_looked(nodes)` | Appends a `looked` event for each of these nodes that is unmet and has none, when file 08's map reports a look. A node that is met, or was looked at before, gets no event. What a look changes is in 4.11. |
| `learner_calibration(id?)` / `learner_record_calibration(row)` | With no ID, the voice calibration in force, or, while none is, the newest provisional row. With an ID, that row, so that an old attempt can be scored on the scale it was made under. The second appends one. Rows are never changed (file 06). |
| `learner_attempt(attempt_id)` | One attempt as stored: its record, its own parts, and its newest rescore with that rescore's parts, where it has one. |
| `learner_unscored(capture_kind)` | Attempts of that capture kind with no scorer on the attempt or any rescore, oldest first. Excludes practice and "don't know". File 06 filters the returned speech rows by current proof coverage before backfill. A take marked `speech.gate` has already been settled. |
| `learner_confidence(node)` | How the node stands: whether and how it is met, whether its stroke order has been introduced and its spelling shown, how each of its skills stands, and which restarts of it the map may still take back (4.16). A value that rests on inference alone carries a mark (4.8). |
| `learner_confidence_map(view, nodes)` | One value per node for a view: `reading`, `writing`, `oral` or `combined`, with the same mark on a node whose value rests on inference alone. |
| `learner_rollup(target, view)` | The share met and the average confidence of what is met, for one target in one view (4.8). Where there is nothing to average it returns no average, and says so. |
| `learner_frontier(max_cost)` | The frontier of 4.10, for the map. |
| `learner_unsettled()` | The unsettled nodes, least confident first, for the program to show when pressure is high (4.9). |
| `learner_preference_get(key)` / `learner_preference_set(key, value)` | Reads a setting; changes one, recording the change as an event. This is how any module asks whether the pinyin tool is on. |

### 3.3 What this module calls

The `graph` crate (file 01): `content_version`, `tiers`, `narrower`, `concepts_in`,
`full_form`, `node`, `prerequisites`, `dependents`, `parts`, `wholes`, `strokes`,
`frames`, `spelling`, `words_using`, `sounds`, `words_said_with`, `close_sounds`,
`lookalikes`, `hint`, `meanings`, `words_for`, `kinds`, `phrases_for`, `phrase`,
`contrasts`, `tier_nodes`, `asset`, `replaced_by`, and file 09's `fields`, `field_terms`,
`term`, `introducing` and `passage`, for an open field, its order, its route and its
ladder.

Every walk of what a node needs goes through `prerequisites` and `dependents`, which
follow that relation as file 00 section 3 defines it. The spread of evidence is the one
walk that does not: it follows containment only, never `form_of`, and so uses `parts`,
`wholes`, `spelling`, `words_using`, `sounds` and `words_said_with`, and `phrase` for a
phrase's words. `strokes` gives the reference stroke length that handwriting is timed
against (4.6).

The developer tool `learner rescore` (3.4) also calls the scorers themselves: `ink_score`
(file 03), `build_score` and `spell_score` (file 04), and `speech_score` (file 06).
Nothing else in this module scores an answer.

### 3.4 Developer tools

`learner replay` (rebuild derived state), `learner simulate` (section 4.18), `learner
refit` (force a refit, section 4.3), `learner flags` (export the learner's `flagged`
events, each with its own ID and all that it holds, as a file the pipeline's review pages
read; the pipeline keeps the IDs it has taken, so a flag exported twice is taken once,
file 01), `learner rescore` (run the current scorers over saved captures and saved
responses, and append a rescore for each attempt whose result changes), `learner speech`
(over the profile's spoken attempts, the share of each verdict and the share with a
retake, which file 06 holds to a limit), `learner captures` (how many captures no attempt
names, and how much room they take, section 4.17), `learner loops` (for each loop: who
asked for it, how long it really took, worked out from the times of its own rows with any
gap longer than `loop_idle` left out, how many questions it asked, whether it ran to its
end, and what it left out; file 07 holds a loop to about ten minutes by these figures),
`learner order` (the words and patterns of the build in the order this file would teach
them to a learner who starts from nothing, answers everything rightly, sets no destination
and takes every loop suggested, written to `data/order.tsv` with one ID to a line, under a
first line that holds the content version it was worked out for; file 09 plans its
passages along it).

### 3.5 Shapes

What the commands of 3.2 take and return, field by field. A field that does not apply is
null. Three names are used throughout:

- a **side** of a word is named by the skill that checks it: `listen` by ear, `read` by
  sight, `write` in writing (4.11);
- a **cost** is `{ shapes, sounds, meanings }`, three numbers that may end in a half
  (4.9);
- a word's place in a phrase is `ord`, counted from 0 as file 01 counts it.

**A loop**, as `learner_propose` previews it, as `learner_request_loop` returns it, and
as the `loop` row keeps it:

| Field | Shape | Meaning |
|---|---|---|
| `loop_id` | text, or null in a preview | A UUID of version 7, given when the loop is asked for. |
| `kind` | `block` or `phrase` | |
| `items` | list of items, in teaching order | Carried items first (4.10). |
| `phrases` | list of `{ phrase, pattern }` | Every phrase the loop uses, in the order it holds them, each with the pattern it is a phrase of. A building-block loop has them only for a carried pattern. |
| `refreshers` | list of word IDs | Words to present again before the first phrase. |
| `targets` | list of `{ word, occurrences }` | Each grammar target, with its occurrences as a list of `{ phrase, ord }` in the order to try (4.10). |
| `cost`, `allowances` | a cost each | What was charged, and the allowances in force when it was planned. |

**An item** of a loop:

| Field | Shape | Meaning |
|---|---|---|
| `item` | a word or pattern ID | |
| `carried` | boolean | True where an earlier loop taught the item and this one carries it (4.10). The loop asks it and does not introduce it again, so it is never named in `left_out`. |
| `unasked` | list of `{ node, skill }` | For a carried item, its skills still unasked. Otherwise empty. |
| `brings` | list of node IDs | The unmet nodes it brings, a carrier sound included. A node that two items bring is listed with the first. |
| `sides` | `{ listen, read, write }`, or null for a pattern | Each is `teach` or `check`, or null for a side that has nothing left to teach, which the loop leaves alone (4.10). |
| `keep` | list of `{ node, through }` | Needed nodes met only by being shown, each with the skill it was shown through. |
| `held_back` | list of word IDs | For a pattern, the words it uses that are held back, which are not named when it is recorded (4.10). |

**`learner_propose()`** records nothing, and returns:

| Field | Shape | Meaning |
|---|---|---|
| `loop` | a loop, or null | The loop on offer, as a preview. |
| `loop_reason` | `all_met`, `waiting` or null | Why there is no loop (4.10). |
| `owed` | integer | How many owed offers the review stream holds. Which of them can be played is file 07's to find. |
| `extra` | boolean | Whether the stream holds any offer that is not owed. |
| `suggested` | `loop`, `review`, `checks` or null | The default (4.12). `checks` while the opening checks of a new profile are waiting. Null with nothing to offer. |
| `pressure_high` | boolean | Whether unsettled pressure is high (4.9). |

**`learner_request_loop(asked_by)`** takes `program` or `learner`. It plans the loop
afresh, writes its row and returns `{ loop, loop_reason }`. With nothing recorded since
the last `learner_propose`, the loop is the one that was previewed. The program chooses
the kind (4.10); nothing asks for one.

**An offer.** `learner_review_next(n, exclude)` returns at most `n`, in the stream's
order:

| Field | Shape | Meaning |
|---|---|---|
| `node`, `skill` | a node ID and a skill | What the offer is about. Where it is asked through a whole, the context names the whole. |
| `purpose` | `due`, `unasked`, `unproved`, `passage`, `consulted`, `mixup`, `speed`, `ahead` or `edge` | 4.12, which also says which purpose an offer carries where several apply. |
| `owed` | boolean | True for `due`, for `unasked`, for `passage`, for `consulted`, and for `unproved` once its gap has passed. False for every other offer. |
| `partner` | node ID or null | The other node of a mix-up's pair. |
| `contexts` | list of contexts | In the order to try (4.12). |

**A context** says what a question is put through. Two contexts are the same when all
their fields are equal, and with every field null the node is asked on its own.

| Field | Shape | Meaning |
|---|---|---|
| `host` | node ID or null | The word or character that contains the node, for a node asked through a whole. |
| `phrase` | phrase ID or null | The phrase that a pattern's question, or a word's, is put through. |
| `word`, `ord` | a word ID and an integer, or null | The word asked for inside that phrase, and its place. |
| `char_index` | integer or null | For a gap that is built: the character's place in `spelling(word)`, counted from 0. |

**An entry of `exclude`** is `{ node, skill, context }`. With `context` null it excludes
every context of that node and skill.

**`learner_cold_check(node, skill)`** returns `{ node, skill, contexts }`, or `{ reason }`
with `not_ready`, `no_host` or `shared_meaning` where nothing can be asked (4.11).
`not_ready` is for a node that is not ready, whatever its gap in file 01's `gaps`: 留, with
its `host` gap, gives this one. `no_host` is for a ready node that is never asked on its
own while nothing ready that contains it, or is said with it, can carry the question.
`shared_meaning` is for the `write` of an untaught word whose first meaning another built
word shares, and of the character of such a word that is written with one character, whose
writing is the character's. It is also for the `write` or `assemble` of an untaught
character or part asked by its hint, where another built word, character or part stands
for the same picture, as file 07 section 4.5 reads its rule for a piece asked as itself in
a cold check. Two technical terms with one English count as sharing a first meaning
(4.11). With `skill` null it takes the first of `listen`, `read` and `write` that the node
tracks.

**`learner_record_attempt(attempt, parts)`** takes file 00's attempt record without
`session_id` and `content_version`, which it stamps. It returns:

| Field | Shape | Meaning |
|---|---|---|
| `before`, `after` | a number, or null | The confidence of the attempt's node and skill. Null while the skill's status is `none`. The two are equal where the attempt is not interpreted. |
| `proved` | boolean | Whether that skill is now proved. |
| `follow_up` | a follow-up, or null | 4.13. |

**The other commands that record.** Each returns nothing unless the table says so.

| Command | Takes | Notes |
|---|---|---|
| `learner_mark_introduced(loop, nodes)` | `loop`: a loop's ID, or a passage's ID for a term met in a reading (file 09 section 4.22). `nodes`: a list of `{ node, traced }` | `traced` is true or false for a character or part, and null for any other node. |
| `learner_end_loop(loop, completed, left_out)` | `completed`: boolean. `left_out`: a list of item IDs | `completed` is false for a loop closed as unfinished. A second call for a loop that has ended records nothing. |
| `learner_mark_recap(loop, items)` | `items`: a list of item IDs | Returns `recap`, the ID of the `recap` event. File 07 calls it the recap's mark. |
| `learner_finish_recap(loop, recap, skipped, allow_new)` | `skipped`: a list of item IDs. `allow_new`: boolean, worked out by file 07 (its section 4.11) | Returns `{ skipped, allow_new }` as first recorded for that `recap`, whatever a later call passes. |
| `learner_mark_spelled(words)` | a list of word IDs | |
| `learner_mark_looked(nodes)` | a list of node IDs | |
| `learner_set_askable(skills)` | a list of skills | |
| `learner_set_destination(node)`, `learner_route(node)` | a node ID | Each returns `{ route, cost }`: the unmet nodes in order and their cost, with `route` null where there is no route yet (4.14). |
| `learner_restart(nodes, skills)` | two lists | Returns the ID of its `restart` event, which `learner_cancel_restart` takes. |
| `learner_record_rescore(attempt_id, result, parts)` | `result`: `{ scorer, scorer_version, score, correct, detail }`. `parts`: as for an attempt | File 02 stamps the rest of file 00's rescore row. |
| `learner_record_calibration(row)` | a row of file 06 section 2.2 | |
| `learner_flag(node, asset)` | `asset`: an asset ID, or null for a character's strokes | |
| `learner_flag_text(passage, phrase)` | a passage ID, and the phrase ID of one of its sentences or statements | |
| `learner_mark_consulted(passage, phrase, ord)` | a passage ID, the phrase ID of one of its sentences, and the `ord` of one of that phrase's items (file 01) | The event names the word of that item. |
| `learner_preference_set(key, value)` | both text | A key that no file lists is refused. So is a value that the key's file does not give it: a word outside the key's list, or, for a key whose values are numbers, a number outside its range or not written as that file says. |

**What the queries return.**

| Command | Returns |
|---|---|
| `learner_loop(loop)` | `{ loop, session_id, started_at, content_version, app_version, events, attempts, ended, answered_elsewhere }`. The versions are those of the loop's session. `events` are the loop's `introduced`, `recap`, `recap_ended` and `loop_ended` events in order. `attempts` are its attempts as first stored, in order. With `loop` null it is the newest loop that has not ended, or null. |
| `learner_confidence(node)` | `{ met, through, stroke_order, spelled, skills, restarts }`. `met` is `taught`, `shown` or null, and `through` is the skill a node met by being shown was shown through. `stroke_order` and `spelled` are true or false where they apply. `skills` has one entry for each skill the node tracks: `{ skill, status, memory, fluency, confidence, proved, firm, step, inferred }`, where `memory` is as adjusted (4.7) and `inferred` is true for a value that rests on inference alone. `restarts` is a list of `{ event, skills }`, newest first: the restarts of the node that the map may still take back (4.16). |
| `learner_confidence_map(view, nodes)` | A list of `{ node, met, value, inferred }`. `met` is as `learner_confidence` gives it. `value` is null for an unmet node, and for a family that does not apply to the node (4.8). |
| `learner_rollup(target, view)` | `{ share_met, average }`, with `average` null where there is nothing to average, and both null for a target with no members. `view` is as `learner_confidence_map` takes it. `target` is `{ kind, value }`: `kind` is `concept`, `domain`, `category`, `tier`, `tone`, `initial` or `final`, the targets of 4.8, the last three under the names of file 01's `sound` columns. `value` is the node's ID, the category's name, the tier's number, or that column's value. |
| `learner_confusables(node, skill, n)` | At most `n` of `{ node, why }`, where `why` is `mixed_up`, `lookalike`, `close_sound` or `not_firm`, in that order. |
| `learner_unsettled()` | A list of `{ node, skills }`. |
| `learner_frontier(max_cost)` | A list of `{ item, cost }`. |
| `learner_exercises_seen()` | A list of exercise type names. |
| `learner_destinations()` | A list of node IDs. |
| `learner_readings()` | `{ used, marked, consulted }`. `used` is a list of `{ passage, question }`, one for each passage question with an attempt of the type `passage_pick`, in the order of those attempts. `marked` is a list of passage IDs: those a `flagged` event of the role `text` names. `consulted` is a list of `{ passage, word }`, one for each `consulted` event. |
| `learner_spelled()` | A list of word IDs: every word with a `spelled` event. |
| `learner_attempt(attempt_id)` | `{ attempt, parts, rescore }`: the rows as stored. `parts` is the attempt's own parts, as it was first scored. `rescore` is null where there is none. Otherwise it is the newest rescore's row with a field `parts` added: the `rescore_part` rows that carry its ID, which may be none. Where `rescore` is not null, its score, its correctness and its parts are the ones in force (4.15), and the attempt's own are history. |
| `learner_unscored(capture_kind)` | A list of attempts as stored. `capture_kind` is `strokes` or `audio`. |
| `learner_calibration(id)` | A row of file 06 section 2.2, or null. `id` may be null (3.2). |
| `learner_preference_get(key)` | The value as text: the key's default where it was never changed. |

`answered_elsewhere` lists distinct `{ node, skill }` pairs with a direct first try in
force from an attempt recorded after the loop row in `seq` order and outside that loop.
This includes attempts with a null `loop_id`. Apply section 4.2 to the effective score and
parts, so a character written within a word counts and a practice or unscored answer
contributes nothing. File 07 reads this list afresh when choosing a turn.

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

The layers are described in this order. Everything below the first line is derived.

Every number below marked as a setting is a named starting value in section 4.19, to be tuned
against simulated learners and then against real use.

### 4.2 Interpreting an attempt

Only the first try at a question is evidence. Tries two and three are recorded as
corrections and change nothing in memory; the lesson engine asks a failed item again later in
the same loop, and that later question's first try is new evidence.

**One question can give several direct results.** The first is about the node the question
names. Others come from attempt parts marked `whole` in file 00 section 6: a node the
learner produced in full as part of the answer. There are two cases. The first is a
character handwritten inside a word. Each such character gets its own first try for
`write`, judged by its own score and timed by its own strokes. Without this, a character
that only ever appears inside longer words could never become known for writing. Building
from parts needs no such rule: a word is built as one question for each of its characters
(file 04). The second case is a word said inside a sentence that is read aloud, in a
reading (file 09 section 4.20). Each word asked for gets its own first try for
`read_aloud`, judged over its own syllables, with the guess chance that the prompt records
for it.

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
| Unscored: no scorer could run, the speech scorer could not tell, or the recording could not be judged at all, which the microphone's gate reports as `speech.gate` with the verdict `unusable` (file 06) | None | None. The attempt is kept, and is scored later where a scorer may yet judge it (4.15); a take the gate refused is settled as it stands. It has no parts, so nothing is learned about its syllables either. It is no first try for any rule of this file: no status changes, no count moves, and the skill stays unasked, or due, as it was. |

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
- So does a right word of a sentence read aloud (file 09). The time taken is the time to
  read a sentence, and says nothing of one word.
- A question on a passage, `passage_pick` (file 09), gives no direct result at all: no
  grade, no first try for the node it names, no fluency observation and no mix-up. What
  it gives is in 4.7 and 4.12.
- An attempt with the context `practice`, such as a traced or guided character, is stored
  and never interpreted.
- An attempt with the context `diagnosis`, a follow-up or the question after a mix-up is
  shown, is a correction (4.13): it gives no grade and no proof.

**Effort is counted twice, on purpose.** A slow, hesitant right answer gets a lower grade,
so its memory grows less, and it also gives a long fluency observation. The two answer
different questions: how long the memory will last, and how readily it comes now. The
memory engine was built to be told how hard a recall was. File 00 says that correctness
alone decides whether an answer counts as right, and effort never changes that. Section 7
records the risk that a learner who is slow and sure is held back by this, and what would
be done about it.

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
  below where they apply. File 07 section 4.4 declares each kind of answer's chance and
  tables how many right answers that comes to: one for handwriting, three on a field of
  eight pictures, four for one syllable said with its tone.
- **A word's spoken skills lean on its heard ones** (file 00 section 5.4). `speak` on a
  word counts as proved only while `listen` on it is proved, and `read_aloud` only while
  `read` is. A grammar word, which has neither, and a sound are proved by the guess rule
  alone.
- **Answers that cannot differ are one observation.** Where a cold check of one node and
  skill is asked again with nothing confirmed in between, a learner who chose by luck
  chooses the same again. Only the first right answer of such a run multiplies
  `guess_left`: three checks on one field of eight pictures are one chance in eight, and
  not one in 512. File 07 asks a side's check once (4.11).
- **A pattern is proved through two phrases.** For each skill keep the distinct IDs of
  its own phrases in the current run of correct first tries, using the phrase recorded
  for each answer. Clear the set with the guess product on a wrong first try or restart
  of that skill. Proof requires both two IDs and a product under the limit. Extra
  correct answers through either phrase still lower the product after the second ID.
- **Known**: the skill was proved by a run of correct answers that spanned at least two
  sessions. It has been recalled after a break, not only echoed. Known is earned once and
  kept: a later wrong answer lowers memory and ends the proof, and does not undo it. For
  a pattern the proof itself already needs two different phrases of its own (above). A
  contrast partner that file 01 made by leaving the pattern's word out has no pattern,
  and is not one of the two.
- **Firm**: proved, and confidence (4.8) is at least `firm_floor` right now. Firm is about
  the present. A skill answered quickly and cleanly is firm at once; one answered slowly is
  not; one left unpractised stops being firm as its memory and fluency fade.

**Waiting for proof.** A skill that is not proved, and whose last first try was right,
has been answered right at every first try of its present run and not yet often enough
to rule out luck. It needs more right answers, not more time. The review stream asks it
again after a gap (4.12), and it is not counted as unsettled while its memory holds
(below).

**What a standing claims** is what its questions could show, and no more. File 00 section
4 lists what each one claims, and whatever builds on a standing may rely on that much
only.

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
| Wrong first try | `guess_left` resets. Status stays where it is. The skill is not proved, and so not firm, until it is proved again. |
| Indirect credit crosses `inferred_min`, with no direct try in force | `none` ↔ `inferred` |
| Restart | → `none` |

A node is **unsettled** when it is met and has at least one practised skill that is not
firm. A skill is practised once it has a direct first try in force. Three things are
left out of this count.

- The tool skill `spell` (file 04): struggling with pinyin never shrinks a lesson.
- A skill that is only waiting for proof, for as long as its adjusted memory is above
  `target_retention`. Nothing about it is shaky: every answer so far was right, and what
  is missing is the program's own asking. Counted, such skills would pin every allowance
  to its floor within a few loops, since a spoken skill needs from two to seven right
  answers and a loop asks one. Once its memory has faded to the point of being due, and it is
  still not firm, it counts like any other.
- A pattern's skill while the build has fewer than two ready phrases of the pattern. It
  cannot be proved until a second phrase exists (above), so nothing the learner does
  would settle it.

Each skill is separate. Reading a word well says nothing about writing it.

### 4.5 What has been met

Being met is a fact about a node, not about a skill. It answers one question: would this be
unfamiliar if it appeared in a lesson?

A node is **met** when either of these holds:

- **Taught.** It has an `introduced` event in force. The lesson engine names every node a
  loop actually presented, and the term that a reading introduced, with its concept. A
  reading presents no more than that, so nothing the term needs is named there, and a
  later loop teaches what is still unmet of it (file 09 section 4.22). An item of a loop
  is shown whole, so everything it needs is in front of the learner, and the lesson engine
  names all of it. A needed node that was already met by being shown is not taught again
  in what the learner has proved of it. It appears in its place inside the item, is named
  with the rest, and so becomes taught as well. What was not proved is still taught: a
  character shown only through reading or building has been recognised and never written,
  so it gets its stroke order, traced, when the item's writing is taught. An item taught
  in a loop can therefore never be left resting on something that later goes back to
  unmet.
- **Shown.** The learner has proved it without being taught. A proved skill meets its own
  node and, with it, what the answer necessarily involved:

  | Proving | Also meets |
  |---|---|
  | A word, for `read` or `read_aloud` | Its characters |
  | A word or character, for `write` or `assemble` | Its characters and every part beneath them |
  | A word, for `listen`, `speak` or `read_aloud` | Its sounds |

A concept is met when an `introduced` event in force names it, or when something was
proved through its picture.

- **Which proofs.** A word's proving answers meet the concept whose picture stood for
  the word's meaning. A `read` proof of a character or part meets the concept whose
  picture stood for its hint.
- **Which picture.** The one the attempt's prompt records (file 07). In a choice that is
  the `concept` of the entry in `prompt.field.places` whose `place` matches
  `prompt.field.answer`. In any other answer it is the picture that `prompt.pictures`
  records as the cue of the node asked. Only a direct result for that node counts, and
  every correct first try of the proving run is read this way.
- **The picture is the one actually used.** The graph as it now is never supplies it, so
  promoting a different sense to rank zero cannot confer exposure to that sense from an
  old answer. A row whose prompt records no picture still counts for its skill and meets
  no concept, unless its own fields settle beyond doubt which picture was shown.
- **A hint is not met because the piece that carries it was written.** Writing 脑 from
  the picture of a brain shows that 月 can be written in it. It shows nothing about the
  flesh that 月 hints at there: that picture was never seen. The part's form is credited,
  and the hint stays to be presented by the next item that brings it.
- **A technical term has no picture.** Its English stands where a picture would (file
  09), and the prompt records its concept in the same places. A proof through that
  English meets the concept as a proof through a picture does.
- A concept met by proof is met by being shown, and lasts as that does (below). During
  replay a retired concept ID is read through file 01's `replaced_by` (4.15).

A taught hint is recorded on its concept. So a hint that had no picture when its piece
was taught, which file 01 holds back, has no `introduced` event. It stays unmet when its
picture arrives in a later build, even across a full rebuild, until the next item that
uses the piece brings it. The same holds for a meaning that a part carries in one
character only, which file 01 records on the link: 月 is flesh in 脑 and moon elsewhere.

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
  `fluent_percentile` point over their last `fluent_window` correct first tries on skills
  that were already proved. With `n` such answers, fewer than `fluent_min`, each number is
  `(n × own + (fluent_min − n) × start) / fluent_min`, where `own` is that point over the
  answers so far and `start` is the built-in `start_pace` for the skill and, for `write`
  and `assemble`, the device (file 07 section 4.4). The built-in pace so counts for less
  with each answer, and for nothing from `fluent_min` on. For handwriting and assembly it
  is kept separately for each kind of input device, since a mouse and a trackpad are not
  equally fast. The kind is read from the attempt's `device` signal, so it survives a
  replay and does not depend on a capture.
- **Expected time** for an answer is the fluent thinking time plus the fluent working rate
  times the answer's units of work.
- **Pace ratio** is the time taken divided by the expected time. For grading an answer
  (4.2) it is taken against the learner's fluent pace as it stood when the answer was
  given.
- **An observation** is the time a correct first try took, thinking and working together,
  lengthened by `mark_penalty` of itself for each mark: with two marks, by half.
- **A skill's pace record** is a running average of its observations, weighted toward
  recent ones. It starts at the first, and each later one moves it by `fluency_smoothing`
  of the difference between them. It is kept as a time, not as a ratio. For handwriting
  and assembly it is in the time of one kind of device, that of its latest observation: an
  observation made with the other kind starts the record afresh.
- **A fluent answer** is one graded `easy`.
- **Fluency** is the expected time for the skill at the learner's fluent pace as it now
  stands, divided by the skill's record, and capped at 1. Because the record is a time, a
  skill left unpractised falls behind as the learner's own pace quickens, which a stored
  ratio would not.

Three properties follow, each one asked for:

- **It allows for the device.** The bar is the learner's own best, so a trackpad being slower
  than a pen does not count against them.
- **No finish line.** The bar is the fast end of their own performance, so most skills sit
  below it, and it moves as they get faster. One that has not sped up falls behind.
- **It fades.** A skill's record is lengthened by time unused: it doubles every
  `fluency_base_days` multiplied by one plus the number of fluent answers the skill has
  had. Something written fluently many times fades slowly; something written fluently once
  fades fast. The faded record is never taken as more than `pace_cap` times the skill's
  expected time. Without that limit a year away would leave a record thousands of times
  too long, and no number of quick answers afterwards could bring the skill back to firm.

The learner's fluent thinking time is likewise never taken as less than `think_floor`, so
the expected time is never zero.

### 4.7 Indirect evidence

Each node and skill has one accumulator of credit from −1 to 1.

- Evidence of weight `w` moves credit `x` part of the way to the end it points at: for
  `w > 0`, `x` becomes `x + w × (1 − x)`; for `w < 0`, `x + w × (1 + x)`.
- Credit decays toward zero with a half-life of `indirect_half_life`, because forgetting
  happens in time.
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
| A question on a passage, `passage_pick` (file 09 section 4.19) | Each word the prompt lists as credited, `read` | Correct | `passage_credit` |
| Any whole, with no part scores, other than a passage or a built character | Parts that have only inferred standing | Wrong | −0.15 |
| A character or part, `write` | Every character and word that contains it, `write` | Wrong | −0.3, multiplied by `indirect_hop` for each further step up |
| A sound, `listen` or `speak` | Each word said with it, same skill | Wrong | −0.2 |
| A question answered by handwriting | `read` of the node that was asked for, where that node tracks `read`: the word the prompt named, or the character's own `read` where it was asked by its hint. A grammar word tracks none, so a word written into a gap earns nothing here. | Correct, or wrong only in stroke order, direction or count, or in strokes left apart that should meet (file 03's `apart`), with a grade that still reaches the pass mark: the shape was recalled | 0.3 |
| A word, `speak` | The same word, `listen` | Correct | 0.2 |

A part with a fault among its own strokes, one missing, joined, broken or reversed, or out
of order among themselves, or two left apart that should meet, comes from file 03 with its
score capped at that file's `part_fault_max`. At its 0.3 the first row has a weight of
−0.2, and moves the part's credit a fifth of the way to −1. Good shapes do not earn a part
credit when it was written wrongly. A part written rightly inside a character that failed
on the order of its parts keeps its score: that mistake is about the character.

A character written inside a word is not in this table. It is a direct answer (4.2). So is
a word said inside a sentence read aloud, and so is a grammar word written into the gap of
a phrase, and the words shown around that gap earn nothing from it: they were given, not
recalled.

Every row follows containment: a character contains its parts, a word its characters and
its sounds. None follows `form_of` (file 00 section 3). A failed 人 lowers the words and
characters written with 人. It does not lower 亻, or anything built on 亻.

A question on a passage that is answered wrongly gives nothing and takes nothing (file 00
section 5.5). A learner can miss the point of a passage with every word of it known, so
the miss is laid on no word. What it does is in 4.12.

Nothing flows from recognising to producing. The research on handwriting is mixed and
supports only a modest gain to recognition from writing.

**Probably known.** Credit builds up on a node from answers about the things that contain
it, through the rows above: on the sounds of a word a learner keeps passing without having
been taught it, and on a part each time a character containing it is written. When a node
and skill with no direct history reaches `inferred_min`, its status is `inferred`. A later
failure takes the credit back.

- **One pass is not enough.** The limit is set above what one recognition answer can give:
  one pass by ear gives 0.3, two give 0.51. A single pass may be a guess, and never marks
  anything as probably known. Only a produced answer scored at least 0.95, a handwritten part
  or a spoken syllable, reaches the limit at once, and that cannot be a guess.
- **Structure only.** This is the only way anything comes to be marked as probably known:
  through structure, never through position on a list or closeness of meaning.

**Closeness of meaning** carries no credit and orders nothing here: cold checks follow
commonness alone (4.11), so this module never reads file 01's `near`.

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

A perfectly remembered skill produced very slowly shows `fluency_floor` of full confidence.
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
of those met, taken over their values in the view asked for. Coverage and strength are
kept apart so that a small, strong region and a large, weak one do not look alike. The
targets:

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
`steady`, `fluent` by confidence once known, split at `step_shaky` and `step_fluent`. A
skill whose status is `none` or `inferred` has no step, and `learner_confidence` gives
its `step` as null.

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
  program expects is known already, and will check before teaching (4.11), costs half,
  where every side of the item that covers it is marked `check`. An item can cost nothing
  in a kind: a shape-only piece brings no sound and no meaning, and a grammar word brings
  no meaning. A one-off piece (file 01) costs nothing at all. It is not a node; it is part
  of what its character looks like, and the character's own cost covers it.
- **Recall** for a kind is a smoothed share of correct first tries, outside the
  introducing loop, on the `recall_items` nodes of that family most recently met, whether
  taught or shown. The share is taken when a loop ends completed. Recall starts at the
  first share taken, and each later one moves it by `recall_smoothing` of the difference.
- **Adjustment**, when a loop ends completed: recall above `recall_high` raises that kind's
  allowance by one; below `recall_low` lowers it by one; in between it holds. Each kind
  stays within its floor and ceiling. A kind is adjusted only if at least `recall_min_new`
  such answers have arrived since it was last adjusted. Otherwise it holds, so an old
  figure is never applied twice and a kind with no answers yet stays where it started.
- **Unsettled pressure** is the number of unsettled nodes in the profile (4.4) divided
  by `unsettled_max`, and never more than 1. It lowers the allowance **in force**, which
  is what a loop is planned against, and leaves the allowance that recall adjusts as it
  is. For each kind, the allowance in force is the floor, plus what the allowance holds
  above its floor multiplied by one less the pressure, rounded to the nearest whole
  element with a half going up. Pressure is **high** when it is 1: every allowance in
  force is then at its floor.
- **A check that fails is not charged again.** A node the loop checks before teaching was
  charged half. If its check fails, or cannot be played (file 07), it is taught in full,
  and the loop then holds half an element more than it was charged for. The charge stands
  as it was made: the loop's row keeps the cost as estimated, and the next loop's
  allowance is not cut for the overrun. It is bounded by half of what was marked `check`,
  and it happens only where the program had reason to think the learner knew the node.

Starting allowances are 3 shapes, 3 sounds and 3 meanings. Floors are 1, 1 and 2, and
ceilings 5 each, giving a range of 4 to 15 in total.

What keeps the allowance from going wrong:

- Recall is not one number, so each kind follows its own family.
- Smoothing, single steps and hard limits keep a bad day or a lucky streak from spiralling.
- A new learner starts from fixed values, not from data that does not exist yet.

A loop the learner asks for is granted while there is a candidate the current build
can teach. When pressure is high it is planned against the floors, `learner_propose`
says that pressure is high, and `learner_unsettled` lists what is unsettled.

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

**Candidates** are ready words and patterns in the open tiers, and ready words of an open
field (below), that are unmet, or that are met and still have something to teach:

- a node they need is unmet, as for the learner who knows a word by ear and not its
  characters; or
- a character they are spelled with has never had its stroke order introduced (4.5), as
  for the learner who can read a word and has never written it, for as long as writing
  can be taught at all (below); or
- its first meaning, as now pictured, is unmet, as after a build has promoted a
  different sense: a loop presents the new meaning and charges it once, with the current
  picture as the word's cue; or
- the word was met only by being shown, and one of its three sides, by ear, by sight or
  in writing (4.11), has been neither taught nor proved. A word known by ear whose
  characters happen to have been taught with other words has still never been read; or
- the word or pattern was taught in a loop that was left unfinished, a skill of it, or
  of a node it brought, is unasked (4.12), and no loop since has carried it. Such an
  item is **carried**.

**A grammar word with no phrase to be used in is held back.** Where file 01's
`phrases_for` returns no ready phrase for it, teaching it would show a form that nothing
could then ask for or put to use. It is not a candidate until a build brings such a
phrase. File 01's report lists these words. Wherever this file speaks of what a node needs
or of what is left to teach, a held-back word is not counted. It does not keep its tier
closed, and it does not keep `all_met` from being reported. A pattern that uses such a
word does not wait for it either. None of the pattern's ready phrases holds the word, or
it would not be held back, so the pattern can be taught through them without it. The word
is then not named when the pattern is recorded, and it is taught when a build brings a
phrase that holds it.

**What a loop does with each side of a word** is in the item's `sides` (3.5). A side has
something left to teach where the word is unmet. For a met word it has where what the side
rests on is not all met:

- `listen`: a sound the word needs, a carrier it brings, or its first meaning is unmet;
- `read`: a character or part it needs, a pictured hint it brings, or its first meaning is
  unmet;
- `write`: writing can be taught (below), and a character or part the word needs is unmet
  or has no stroke order on record.

For a word met only by being shown, a side that was neither taught nor proved has
something left as well. A side with something left is marked `teach`, or `check` where
4.11 has it checked first, which it never does for a word already taught. Every other side
is null: the loop leaves it alone, and what was taught or proved of it stands. So a word
taught in a phrase loop that traced no character, or a term taught in a reading that named
only the term and its meaning (file 09 section 4.22), comes back with the sides still owed
and no other. A candidate may cost nothing when only a side remains to teach. A word stops
being a candidate once nothing is left to teach of it. Naming a character in a phrase loop
still leaves its stroke order to be traced.

**Left to teach, and not teachable now.** An item is a candidate only while the lesson
engine can teach what is left of it, which it says with `learner_set_askable`. A word
with only its stroke order left is no candidate in a build that cannot yet trace, or
while traces cannot be saved. Nothing is a candidate while `listen` cannot be asked,
which is how file 07 says that no sound plays: every introduction begins with a clip.
When nothing that is left can be taught, no loop is offered, with the reason `waiting`
and not `all_met`: something is left, and it cannot be taught now.

**Carried items come first.** They are not ranked. The next loop, of either kind, holds
the carried items ahead of its own, oldest teaching first. Each is worked out afresh
against the build as it now is: what it brings today, a pattern's phrases chosen again,
and its skills still unasked. An item that the installed build no longer has, or no longer
has ready, is not carried. Nothing of the old loop's plan is reused, since that plan was
made for the content it began with. A loop holds no more than five items in all, so where
more than five are carried the rest wait for the loop after. File 07 asks each of them
before it introduces anything, and presents again what was missed.

- **An item is carried once**, by the first loop that holds it. When that loop ends,
  finished or left, the item is carried no longer, whatever the loop did or did not ask
  of it.
- This gives teaching that was cut short one more loop to be finished in. **It is not a
  promise about every skill.** A skill the carrying loop did not ask, because that loop
  was left too, the microphone was off, or no field of pictures could yet be made, is
  owed in review (4.12) and nowhere else. A learner who never reviews keeps it unasked.

**How common a word is**, wherever this file says commonest, is its `zipf` (file 01).
Higher is commoner, a word with none comes after every word that has one, and the smaller
ID breaks a tie.

**Usefulness** of a candidate is the sum of four terms on that one scale, on which one
unit is a factor of ten in how often a word is met:

- **Own value**: the word's `zipf`, or zero where it has none. For a pattern, the own
  value of the commonest word it uses, or `pattern_value` if it uses none.
- **Unlock value**: for each other candidate that needs a node this one would bring, that
  candidate's own value divided by the number of unmet nodes it still needs. 人 scores
  highly because 亻 is a form of it, so every character built on 亻 needs it.
- **Ageing**: `age_gain` for every loop begun since it became a candidate. A word that
  had nothing left to teach and becomes a candidate again, as for its stroke order,
  counts from that moment and not from its first. This term has no ceiling, so nothing
  can be neglected for ever.
- **Route bonus**: `route_bonus`, once, if it is on the route to an active destination
  or brings a node that is (4.14).

The three named values start as guesses, and simulation sets them (4.18). At 0.05 a
candidate passed over for twenty loops has gained what a word ten times commoner starts
with. A route bonus of 2 puts a destination's items level with words a hundred times
commoner, within the share of the allowance that `destination_share` gives them. A
`pattern_value` of 5 gives a pattern that turns on no word the standing of a common word.

Candidates are ranked by usefulness divided by one plus cost: the sum of the item's cost
over the three kinds (4.9), less whatever an item already in the loop brings.

**A candidate fits** when, kind by kind, the loop's cost with it added is no more than the
allowance in force (4.9). A node charged half counts as that half. Only candidates that
fit are added. Where not even the best-ranked one fits an empty loop, section 6 says what
is offered.

**The frontier**, which the map draws (`learner_frontier`), is the unmet candidates in
the order they are ranked, each with its cost by kind. `max_cost` leaves out those whose
cost, summed over the three kinds, is greater. A destination weighs on its order through
the route bonus alone, and lets in the nodes of its route from any tier (below).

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
| A shape-only character or part | Shown, highlighted inside the character that contains it, traced once in stroke order, and given file 07's empty mark where a picture would stand (its section 4.7). Never asked on its own. It costs one shape and nothing else. Where the character's link gives the piece a meaning there (file 01), that meaning is shown in place of the mark, and is charged with the character. |
| A one-off piece | Not brought as a node. It is shown as part of its character, in stroke order, and nothing more is made of it. |
| A squeezed form whose full character is in the tier (亻) | Shown as a form of that character (人), which must be met first or come earlier in the same loop, and traced once in stroke order. Never asked on its own: it shares the full character's meaning, so no prompt could tell the two apart. What is known of it comes from the characters written with it (4.8). |
| A sound | Heard and repeated. A neutral-tone sound is heard and repeated in a frame, or in the longer word that brought it, never alone (file 05). |
| A grammar word | Its shape and sound, with a mark that its meaning comes with a pattern. Its character is traced, and its `read_aloud` is asked once where it can be said alone. A one-syllable grammar word in the neutral tone cannot be read aloud alone, so its sound is repeated in a frame instead. That checks nothing about the word: it is practice, or, where the sound itself is new and a carrier is met, file 07's question about the sound. Writing it from memory is asked only later, inside a phrase, because its sound alone does not say which character is meant (的, 得 and 地 sound the same). Without the microphone nothing about it is checked before its first phrase. It is met, and that is all its pattern asks of it. |

**Needed and already shown.** A node the item needs that is met only by being shown is
marked `keep`, with the skill it was shown through. It is not brought and costs nothing.

- What the learner proved of it is not introduced again.
- What they did not prove still is. A character or part with no stroke order on record
  (4.5) gets it, traced, when the item's writing side is `teach`: one shown through
  `read`, `read_aloud` or `assemble` has been recognised and never written. That record,
  which `learner_confidence` returns, is what file 07 goes by. Where an item brings a
  newly pictured meaning for a piece already met, that picture is shown with the piece,
  without tracing its stroke order again if it was already introduced.
- Either way it is named with the rest when the item is taught, and so becomes taught
  (4.5). Becoming taught does not settle its stroke order. That is recorded apart, and a
  character named in a loop that taught no writing is still traced by the first item that
  does.

**A phrase loop** teaches use. It introduces no character.

- **The pattern.** It takes one ready, unmet pattern that needs nothing unmet, the
  best-ranked where there are several, or no new pattern at all. A pattern needs every
  word it `uses`, grammar word or ordinary, and through them their characters and sounds
  (file 00 section 3). While any of those is unmet the pattern waits, a held-back word
  apart (above). The missing word is a candidate for a building-block loop, a technical
  term apart (below), and gains unlock value from the pattern.
- **The phrases.** It uses up to five ready phrases, of that pattern or, when it brings no
  new pattern, of patterns already met. Where more are ready than it uses, they are taken
  fewest words that are not firm first, the smaller ID breaking a tie. New words are taken
  best-ranked first, each with the first phrase in that order that holds it. The order the
  phrases are taken in is the plan's order. A contrast partner that file 01 made by
  leaving the pattern's word out has no pattern: it is shown beside its phrase and stands
  among the wrong choices, and no question is about it. A partner that was already an
  accepted phrase of some pattern is a phrase of that pattern like any other. In each,
  every word other than the new thing must need nothing unmet and be firm for reading:
  `read` is firm, or for a grammar word, `read_aloud` on the word or `write` on its
  characters is firm. The first condition is not implied by the second. A word proved by
  sight alone can be firm for reading while its sounds are still unmet, and a phrase must
  not contain a word whose own sounds the learner has never met. A tone that changes only
  where two words meet is not a sound of either word and has no node (file 01), so it bars
  nothing.
- **The pattern's own grammar words need only be met.** Before its first phrase, the form
  of a grammar word can be checked only by reading it aloud, which takes the microphone. A
  one-syllable grammar word in the neutral tone, such as 吗, 的 or 了, cannot even be that:
  it is never said alone, and written after a carrier it would often not be Mandarin. It
  is read aloud only inside a phrase. Until then it is only repeated by ear in a frame,
  which is recorded and never interpreted as an answer about the word (files 06 and 07).
  Writing it from memory can be asked only inside a phrase (file 00 section 4), so it
  cannot be required before one. Inside the loop the phrase is given with the grammar word
  left out, and the learner writes or builds it. That is the check of its form that needs
  no microphone, and it is a direct answer for the character. A grammar word of several
  characters, such as 因为, is written as a word: the answer is a direct one for the word's
  `write`, and each character written in it is a direct answer too, as in any handwritten
  word. The gap is asked as writing until that writing is firm, because a built answer is
  evidence of building alone.
- **Grammar targets.** A target is a grammar word that a pattern of the loop's phrases
  uses. The plan records each target's occurrences among the loop's selected phrases, with
  the phrase ID and word ordinal. The first occurrence of that target in each phrase is
  enough. For the gap, a target's occurrences are listed in the plan's order of phrases,
  except that the one in the first phrase comes last: that is the one phrase the loop
  shows before asking it (file 07 section 4.10). File 07 tries them in that order and can
  leave a target unasked where none is playable. The target may still be asked later in
  review through any suitable ready phrase. For building, each question also identifies
  the character's index within the word.
- **Refreshers.** When an unmet pattern has no phrase that passes both conditions, the
  loop is still built. Among the phrases in which every word is met, along with everything
  the word needs, it takes the one with the fewest words that are not firm, the smaller ID
  breaking a tie, and opens by presenting those words again (file 07 section 4.7). Nothing
  in a refresher is new, so the loop still introduces no character. A learner who never
  reviews is therefore never left with nothing new on offer. Where every phrase of the
  pattern contains a word that is unmet, or that still needs something unmet, the pattern
  waits for the phrase that lacks the fewest such words, the smaller ID breaking a tie,
  and those words are candidates for a building-block loop. A phrase that holds an unmet
  technical term is left out of that comparison, since no loop brings such a term for a
  pattern (below). Where every phrase is left out, the pattern waits by the rule on tiers
  below.
- **One new thing.** Each phrase brings at most one new thing: the pattern, or a new word
  whose characters are met along with everything those characters need. Such a word brings
  only its sounds and its meaning, which are charged to the allowance like any others. A
  loop takes at most `phrase_new_words` such words, and fewer where carried items and the
  pattern leave fewer of its five places.
- A pattern with fewer than three ready phrases is thin (file 01). It is taught with what it
  has.

**Which kind is proposed.** The program plans one loop of each kind, and where only one
can be planned that one is proposed. A loop's usefulness is the sum of its items' and its
cost the sum of theirs, carried items left out of both. It proposes the loop with more
usefulness for each unit of one plus cost, and the building-block loop where the two are
level. A phrase loop that would bring nothing new is not proposed. Ageing applies to
patterns and words alike, so neither kind starves the other.

**Tiers.** Candidates come from the next tier only when every ready word and pattern of
the current one is met, held-back words apart. A pattern waits without keeping the tier
closed when it needs an unmet technical term kept outside the tier (file 09 section 4.2):
it `uses` the term, or every ready phrase of it holds one. Such a pattern is counted as a
held-back word is (above), so it does not keep `all_met` from being reported either. It
can be taught once what it needs and one of its phrases meet the phrase-loop rules above.
Two exceptions let a word be offered ahead of its tier.

- **A destination.** Nodes on its route may come from any tier, and take up to
  `destination_share` of each allowance in force, rounded up to a whole element, so that a
  destination still moves when an allowance is at a floor of one.
- **A word a pattern is waiting for.** When an unmet pattern of the current tier waits on
  a word, because it uses the word or because the phrase it is waiting for contains it,
  that word is a candidate whatever its tier. Without this a pattern could wait on a word
  from a tier that the pattern itself keeps closed. A technical term of file 09 is not
  made a candidate this way, though a tier has come to list it: it waits for its field to
  be open (below; file 09 section 4.2).

**Fields.** A word that only a field of file 09 brings has no tier. It is a candidate only
while its field is open: an active destination is the field, a field above it, or a
technical term of the field's own list (file 09 section 4.7). Two kinds of word of an open
field are never candidates: a rude expression, unless it is itself an active destination,
and an unmet term that needs its context, which a reading introduces and no loop does. A
term made of terms is not a candidate either while one of its parts is such a term and
unmet (file 09 section 4.4). A term is held back, like a grammar word with no phrase, in
the two cases of file 09 section 4.5: it needs its context and the build lacks its
introducing passage or a ready describing sentence, or it is made of terms and one of its
parts is held back.

### 4.11 Cold checks and finding the edge

Nothing is assumed, and nobody is asked what they know.

**The ladder.** For each skill family and scope there is one fixed list: the ready words
of the scope that can be checked cold, commonest first, ties broken by ID. It depends on
the content alone, so "further along" has a meaning. Where the scope is a field of file
09, the list is in that field's order, rude expressions left out, and its searches begin
with the first destination set in the field (file 09 section 4.7). The check is `listen`
for the oral family, `read` for reading and `write` for writing.

**The search**, per family:

1. Check rung 1.
2. After a pass, check the rung at double the position: 2, 4, 8, and so on. Where the
   ladder is shorter than that, check its top rung.
3. A failure with no pass before it ends the search. The edge is zero.
4. After a failure that follows a pass, check halfway between the furthest pass and the
   nearest failure, and repeat.
5. Stop when those two are fewer than `edge_bracket` rungs apart, when the top of the ladder
   is passed, or after `edge_max_checks`. The edge is the furthest pass.

No attempt is marked as a search's. In the record, a cold check is a first try with the
context `cold`, or with the context `free` on a node that had not then been taught, which
is how file 07 stores the check of a node the learner opened (its section 4.13). While a
search is running, a cold check by its family's skill of the word of the rung it is
waiting on is that rung's answer, whoever asked for it. For a one-character word on the
writing ladder the attempt names the character. Its saved `prompt.word` identifies the
word asked through it (file 07 section 2.1). A check of the character alone cannot stand
for any word written that way. The ladder and the rule identify the rung at each point,
so replay rebuilds the `edge` table from the record alone.

**A rung that cannot be asked.** The search asks only about words the learner has not
met, and only what can be played.

- A rung whose word has been met since the search began, or looked at on the map
  (below), is passed over for the next rung above it.
- A check that cannot be played, which file 07 names in `exclude` (4.12), is not replaced
  by the rung above it. Nothing in the record says that a check could not be played, so a
  search that moved on would not be rebuilt by replay. Its search stays on that rung and
  offers nothing more in that run.
- While a whole family cannot be asked, its search waits and holds nothing up. That is the
  writing family while the pad cannot yet score, and the oral family while no sound can be
  played. The oral ladder checks `listen`, which needs no microphone. When it runs later,
  the other families' checks of the same words were answered and confirmed long before, so
  nothing is being held back on its account.

**A node the learner has looked at.** On the map an unmet node can be looked at, in the
ways that file 08 section 4.9 lists, and a `looked` event records it. A look meets nothing
and gives no credit. The node stays unmet, and a loop teaches it in full. What a look
changes is what a right answer can show. From then on a right answer may come from the
look, so it says nothing of what the learner knew before:

- No search asks about a word that has been looked at, and no answer on it is a rung's
  answer. Its rung is passed over (above).
- An answer on it does not move the running estimate (below).
- It is not queued for a cold check, and as a loop item none of its sides is marked
  `check`.

In every other way an answer on such a node counts as any answer does. The learner may
try it from the map, and what they prove there is proved. A `looked` event is never taken
back, and starting over (4.16) leaves it in force.

A beginner answers "don't know" once in each family, three answers in all, and the first
loop starts. The search is not a test to sit through: it can be left at any point, what it
has found stands, and it resumes in the review stream.

The search takes for granted that what is known thins out along the ladder. Where
knowledge is patchy the edge is only a rough line, and the cost of that is small on both
sides. A word below the edge that is not known costs one failed check, and is then
taught. A word above it that is known is found by the running estimate described under
"During study".

**What the edge changes.** Words at or below it are not marked as probably known and get
no credit. They stay unmet. They are expected to be known, which has two effects, on every
such word but one the learner has looked at (above):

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
    count as one (4.4). Asked three times and counted as one chance in 512, the check
    would let a guesser skip the teaching one time in eight.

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
check comes inside a phrase. A word whose first meaning another built word shares is on no
writing ladder, and its writing side is never marked `check`: a cold check in writing
shows the picture alone, which would ask for either word (file 07 section 4.5). Two
technical terms whose English is the same are such words, though their concepts differ:
file 09's `term` names them (its sections 3.2 and 4.6). `learner_cold_check` gives no
question for its writing either while it is untaught, nor for that of its character where
it is written with one, and says `shared_meaning`, so the map goes on to another of its
skills (file 08 section 4.11). Its checks by ear and by sight are as any word's.

**During study.** For each family and scope the model keeps a running estimate of how
likely an unmet word above the edge is to be known already.

- **It starts at zero**, since nothing is assumed.
- **What moves it.** A cold check of a word above that family's edge, whether the lesson
  put it or the learner opened the word, counts 1 when it is passed and 0 when it is
  failed. An item the learner breezes through, with every first try in its introducing
  loop correct and none graded `hard`, counts as `breeze_weight` of a pass, for each
  family whose side that loop taught. Each moves the estimate `prior_smoothing` of the way
  to what it counts: the estimate becomes `estimate + prior_smoothing × (count −
  estimate)`.
- **What does not.** The checks of the search, and of words at or below the edge, say
  what lies under the edge and not above it. An answer that comes back unscored moves
  nothing, and nor does an answer on a word the learner had looked at (above).
- **What it changes.** While the estimate is at or under `prior_skip`, new items are
  taught directly. Above it, the side the family covers is marked `check`, as it is for
  a word under the edge. From zero, one item breezed through brings the estimate to 0.1,
  which changes nothing, and a second brings it to 0.18.

A learner who absorbs material quickly is thereby moved along faster without anyone
declaring a level.

The same search runs in the scope of a field of file 09, when the learner first sets a
destination in that field (file 09 section 4.7).

**Attempt anything.** `learner_cold_check` works on any node. A pass counts like any
other. After a failure `learner_route` gives the route through what the node needs. A
spoken check that comes back unscored, because the scorer could not tell or the recording
could not be judged, is neither: it settles nothing, uses up none of the search's checks,
and may be asked again by the learner. The program does not put the same check a second
time in one run. A node that is never asked on its own is checked through the commonest
ready character or word that contains it. Where no ready character or word contains it, as
can happen to a character that is in the tier and in none of its words, there is nothing
to check it through: `learner_cold_check` returns no question and says why, and file 08
shows the node as one that cannot be asked yet. File 01 gives such a character the `host`
gap, so it is not ready and is never brought or proposed: 留 in tier 1. A node that is not
ready is not checked. A neutral-tone sound with no carrier of its frames met is checked as
a node never asked on its own is, through the commonest ready word said with it. The
answer is recorded about that whole, and the node moves by its own part score. A grammar
word is checked through a ready phrase of a pattern that uses it, with the word left out
for the learner to write.

Cold checks obey the guess rule like everything else. One recognition pass proves nothing.

### 4.12 Proposals and the review stream

`learner_propose` previews the loop and says what review holds (3.5). It marks review as
the suggestion when at least `due_suggest` skills are due, when at least `prove_suggest`
skills are waiting for proof and owed (below), or when unsettled pressure is high.
Otherwise suggest the loop when both activities are available. Unasked skills count toward
neither number. If only one activity is available, suggest it even if its review consists
entirely of extra practice. On a new profile the opening checks take priority while they
are available. The suggestion is only a default.

The review stream, in order:

1. **Owed**: first the skills that a missed passage question points at (below). Then due
   skills, lowest adjusted memory first. The **unasked** skills, those **waiting for
   proof** and those of a word whose card was opened in a reading are owed too, and take
   one place in three beside the due (all below).
2. **Mix-ups**: live pairs from the `mixup` table (below), as direct contrasts, each
   offered only when at least `prove_gap` first tries have been made since the pair was
   last confused or drilled. The two are shown side by side before one is asked, so that
   question is coaching, as a follow-up is (4.13). Where one of a pair is never asked on
   its own, as with 亻 taken for 人, the contrast is put through a character that contains
   it.
3. **Speed**: proved skills that are not firm, the least fluent first. One is offered
   only when at least `prove_gap` first tries, of any node, have been made since its own
   last one.
4. **Ahead**: cold checks of words at or below an edge that the learner has not looked at
   (4.11), then of `inferred` items that a question can reach. A character that is never
   asked on its own is checked through a word spelled with it. A node that no question
   reaches (4.8) is left out: its `inferred` status is final, and nothing is owed on it.

**Sections 2 to 4 take turns.** Once nothing is owed, the stream deals one thing from
each of the three in rotation, passing over a section that has nothing. Taken strictly
in order, a learner with many slow items would never reach a check ahead.

Due `spell` items join section 1 while the pinyin tool is on and their prompt can play.
File 04's three learning conditions govern entry to a spelling lesson. A later review
still needs playable audio, including a met carrier for a neutral-tone frame.

**What a reading leaves owed** (file 09). Two kinds of skill are owed because of what
happened in a reading, each until its next first try. A skill that waits on a side still
to be taught (below) waits here too.

- **After a passage question answered wrongly**, or with "don't know": the `read` of each
  word the prompt lists as credited that was not firm when the answer was given. Purpose
  `passage`. These come before everything else in section 1, since the miss is fresh and
  one of them may be its cause.
- **After a card was opened**: the `read` and the `read_aloud` of the word a `consulted`
  event names, where the word tracks them. Purpose `consulted`. They share the one place
  in three.

Both are read from the record: the first from the attempt's prompt and the state as it
stood, the second from the event. Among themselves, the skills of the first kind stand in
the order of the attempts that left them, and then in the order of the prompt's list.
Those of the second stand in the order of their events, `read` before `read_aloud`.

A skill owed for more than one reason is offered once, under the first of these purposes
that applies: `passage`, `due`, `unproved`, `consulted`, `unasked`. A skill owed with the
purpose `passage` counts toward `due_suggest` (above) as a due skill does. One owed with
the purpose `consulted` counts toward neither number, like the unasked skills whose place
it shares.

Each thing the stream returns carries its purpose: `due`, `unasked`, `unproved`, `passage`
or `consulted` from section 1, `mixup` from section 2 with the partner it was taken for,
`speed` from section 3, `ahead` from section 4, and `edge` for a check of a search of
4.11. Its `owed` flag marks section 1 work at the normal gaps. A below-gap `unproved`
fallback is extra practice. On a new profile the checks of the searches are begun from
their own offer, `checks`, and not as review (file 07 section 4.12).

**Contexts.** Each offer lists the hosts or phrases it could be asked through (3.5), in
this order: hosts commonest first; of phrases, first any that a pattern's proving run
still needs (below), then those with the fewest words that are not firm, the smaller ID
breaking a tie. A question on its own has the one context with nothing in it. A
neutral-tone sound has that one too: which frame it is heard in is file 07's choice among
those whose carrier is met (file 05). File 07 checks the contexts in order and uses the
first that can be played.

**What cannot be played is left out for the run.** Whether a question can be played is
file 07's to decide (its section 4.5), and this file stores nothing about it. A context
that file 07 rejects comes back in `exclude` with every later request of the same run, or
the node and skill alone where no context of the pair can be played (3.5). Excluded offers
are passed over before any offer is selected or counted toward the batch. A rejected
context uses no answer and leaves the pair's other contexts on offer. An excluded ladder
check uses none of its search's checks and leaves the search on that rung (4.11). A new run
begins with nothing excluded, so whatever has changed since is found by asking again: more
met, a new build, sound that plays again.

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
  asking it is the loop's business. A term taught in a reading (file 09 section 4.22) has
  no loop: its skills are unasked from its `introduced` event.
- **A skill of such a term is not owed, under any purpose, while a side of the term that
  the skill rests on has something left to teach** (4.10): `listen` and `speak` rest on
  the side by ear, `read` on the side by sight, and `read_aloud`, which is seen and then
  said, on both. The reading named the term and its meaning and taught no side of it, and
  review is not where a sound or a character is first presented. A loop teaches the side,
  as one teaches a word's writing (above): the term is a candidate for it while its field
  is open. While the field is not open those skills wait, and the term can still be tried
  from the map (file 08 section 4.11). The owner's decision.
- `spell` is never unasked. Its first questions come from file 04's spelling lessons.
- A grammar word's unasked or due skills use ready phrases that meet the conditions of
  4.10. For assembly the target character must be buildable. A context with an absent
  target, ambiguous answer or unusable layout gives no offer once it is rejected.
  Pattern skills use phrases of their own pattern.

**Skills waiting for proof** (4.4) are owed too, with the purpose `unproved`. Left to the
memory engine, a skill answered right would come back only when its memory had faded,
days and then weeks apart. A one-syllable word's `speak`, which needs four right
answers, would take months to prove, and that would break the rule that nothing waits
on a count of days. So proof is spaced by questions:

- **A skill waiting for proof is owed once `prove_gap` first tries, on any node, have
  been made since its own last one.** Those are the skills counted toward
  `prove_suggest`. The one nearest to proof comes first, the lowest `guess_left`, and
  they share the unasked skills' one place in three while anything is due.
- **Before the gap has passed it is extra practice.** When nothing else at all can be
  offered, the skill that has waited longest is offered with `owed` false, though not
  within `repeat_gap` questions of its own last asking while another can be asked.
  Without this a learner who had met everything in a small build, with a dozen skills
  waiting and nothing due, would be offered nothing.
- **A pattern's offer takes a phrase its proving run has not used**, until the run holds
  two (4.4), separately for `listen` and for `read`. With no such phrase to play, the
  skill waits for one.
- **A spoken skill that waits only on the skill it leans on** (4.4) is not asked again as
  `unproved`. Another right answer would prove nothing: it is proved when that other
  skill is. Once its memory has faded it is due like any skill.
- Inside the loop that taught a node, asking is the loop's business (file 07). Review
  takes over once that loop has ended.

**A mix-up is drilled, and then left alone.** A pair is live from the moment the learner
gives one for the other until it has been drilled `mixup_drills` times since. A drill is
any question asked straight after the two were set side by side: the follow-up that came
at once (4.13), or the contrast in this stream. File 07 names the partner in such a
question's prompt, as `against`, and that is how a drill is known from the record. It does
so after a `pair` step, and also where file 04 has shown a piece beside the piece
expected, or two sounds heard and spelled together, before a character is built or a sound
spelled again. A question put through a character that contains the piece, whether the
contrast in this stream or the `build` asked again at once, also names the piece expected,
as `for`: the question's own node is then the whole character. The pair that was drilled
is `for` and `against`, or the question's node and `against` where `for` is not set. With
`mixup_drills` at 2 and a follow-up returned (4.13), each confusion earns the pair two
contrasts, one at once and one later, at least `prove_gap` first tries after the first.
Where no follow-up came, both are in this stream. Then the pair leaves the stream until
the two are confused again. A drill is coaching and changes no state, so without this rule
a pair once recorded would be offered for ever.

**The edge search in the stream.** While a search of 4.11 has a check left, its next check
is offered in section 4, ahead of the other cold checks. On a new profile, where nothing
has been met, it is the whole stream. Each check depends on the answer before it, so file
07 asks for one at a time. Every check of one word comes before any check of the next:
where more than one search has a check left, the stream first offers any check of the
word that was checked last, and then the check on the lowest rung, the oral family's
before the reading family's before the writing family's. The first clause matters when a
failure sends one search back down its ladder. File 07 relies on this order to hold back
what was right until the last check of a word is answered.

A neutral-tone sound is asked about only through one of its frames, and only once the
learner has met that frame's carrier (file 05). Until then it is left out of every
section, and nothing is owed on it. Its `listen` waits longer, for the carriers of two
frames, since the answer must be another recording than the prompt's (file 07 section
4.4). The same holds outside the stream. Until a carrier is met, a cold check of such a
sound goes through a word said with it (4.11), and a weak syllable said with it gets no
follow-up (4.13).

Skills are interleaved, and a node is not repeated within `repeat_gap` questions. When
fewer nodes are available than that allows, the gap shrinks to fit: it never brings an
offer that is not owed ahead of one that is. File 07 ends a run of owed work at the first
playable offer whose `owed` flag is false, and offers the rest as extra practice, a run of
its own (its section 4.13). Review remains available while there are playable offers.

**The stream can run dry while much has been met.** A skill that is firm and not due
stands in no section. Proof waiting on a currently unavailable question contributes
no offer. An empty stream can fill again as answers age, as new things are taught or
when a previously unavailable context becomes playable.

### 4.13 Follow-ups after a wrong answer

When a first try is wrong, `learner_record_attempt` may return one follow-up that isolates
the cause. At most one per failure, so it reads as a natural next question.

| Failure | Follow-up | Returned as |
|---|---|---|
| A word, `write`, with one weak character or part | That character or part alone, if it can be asked alone; otherwise the character that contains it. | `weak_part`: `node` is the character or part, and `host` the character to ask it through |
| A character written with the right shape in the wrong stroke order | The order shown again, then the same character once more. | `order`: `node` is the character |
| A word said, for `speak` or `read_aloud`, with one weak syllable | That sound against a close neighbour. Both sounds must be met. A neutral-tone syllable also needs a frame with a met carrier. Where a required sound is missing there is no follow-up: the word has just been heard again as the question ended (file 07). | `weak_sound`: `node` is the sound, and `against` its neighbour, the first of file 01's `close_sounds` that is met |
| A recognition question answered with a specific wrong item | The right and wrong items side by side. | `mixup`: `node` is the right item, and `against` the one chosen |
| A phrase question | The one word that was new, where the phrase brought one; otherwise the pattern in a shorter ready phrase. | `phrase`: `node` is the word; or `node` is the pattern and `phrase` the shorter phrase |
| A built character with a wrong piece | The piece given beside the piece expected. | `wrong_piece`: `node` is the character, `for` the piece expected, `against` the piece given |
| A built character with the right part in the wrong form | The full character narrowing into its squeezed form. | `wrong_form`: `node` is the character, `for` the form expected, `against` the form given |
| A misspelled sound, where what was typed is another real sound, other than a toned sound left with no tone mark | The two sounds heard and spelled side by side. | `misspelled`: `node` is the sound, and `against` the sound typed |

A follow-up is `{ kind, node, host, phrase, for, against }`, with null in the fields its
kind does not use. A character or a syllable is the weak one when it alone, among the
characters or the syllables of the answer, has `correct` 0. Where one part alone of that
character has `correct` 0 as well, the part is the weak one in its place.

A specific wrong answer at a first try also adds to the `mixup` table, with two
exceptions. A wrong choice at a second or third try adds nothing. In a choice, the right
item and the one chosen are the `target` and `chosen` of the result's `detail`, which
file 07's scorer of choices writes (its section 2.1).

- Either of the two is a one-off piece. Such a piece has no node: no state is kept for
  one, and the `mixup` table never names one (file 04).
- The answer is a spelling left with no tone mark for a sound that has a tone. What was
  typed spells a neutral-tone sound, but the tone may only have been forgotten, so file
  04's scorer names no other sound and nothing is added.

From a built answer the pairs added are those file 04's scorer names in `mixups`: none for
two right pieces put in each other's places, and under a wrong arrangement only where one
piece was plainly taken for another. From a handwritten answer the pair is, for `write`, a
character expected and the character that file 03's `read_as` says it reads as. From a
spoken answer that is `right` or `wrong` it is, for `speak`, the sound expected of an
asked syllable that came out `wrong` and the built sound said in its place, which file
06's result names as `heard`, or as `sound_heard` with the sound scorer on. A pair that
one answer names twice is added once.

**A follow-up is coaching.** Its attempt is stored with the context `diagnosis`. The
answer has just been shown, so it is interpreted as a correction, like a second try: it
gives no grade, no fluency and no proof, and adds no mix-up. Nothing follows a follow-up.
The item's next evidence is the question file 07 asks again later, which is never in the
turn straight after the miss.

**Nothing follows a cold check, or an answer in a reading.** A cold check, as 4.11 reads
one from the record, returns no follow-up and adds no mix-up. The other pictures in its
field stand for nothing the learner knows (file 07), so there is nothing to set beside the
answer. An answer with the context `reading` returns no follow-up either: a reading goes
on through its passage without breaking off to drill a pair (file 09 section 4.18). A
`free` attempt on a taught node is read like any other answer about it.

**Flags.** Separately from any answer, the learner can mark a picture, a clip, an earlier
form or a character's strokes as seeming wrong (file 07), and in a reading a sentence of
the text (file 09 section 4.12). `learner_flag` records a `flagged` event for the first
four and `learner_flag_text` one for a sentence, and neither changes anything about their
progress. `learner flags` exports these so the pipeline can put those items back in front
of a reviewer (file 01).

### 4.14 Destinations

A destination is any node. Several may be active; they share `destination_share`.

| Destination | Route |
|---|---|
| A word or pattern | The unmet nodes it needs, in the order of file 01's `prerequisites`, then itself. A term that needs its context also comes after the unmet words that its introduction in a passage waits for (file 09 section 4.7). |
| A character, part or sound | The commonest ready word that needs it, then as for a word. |
| A concept | Its words. |
| A domain | The words of its concepts, commonest first, up to `route_max`. For a field of file 09, that file's route: the field's words in the field's order (its section 4.7). |

`learner_set_destination` and `learner_route` return the route and its cost, so the
learner can see how far away it is. Where no ready word needs the node, there is no route
yet, and they say so. There is none to a term that is held back either (4.10; file 09
section 4.5). A destination with no route, or with nothing unmet on its route, would steer
nothing, so `learner_set_destination` then sets none and records no event.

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
- **Replay uses stored scores.** It takes each attempt at the original score or its newest
  rescore. File 06 backfills eligible speech. The developer command `learner rescore` can
  also revisit saved responses and captures, including ink whose reference was
  unavailable. Rescores use the installed references and name the content version in the
  result. Where the clip a spoken answer was first judged against is gone, the scorer uses
  another clip of the same owner that says the same syllables, and says so in its result,
  as `reference_substituted`, and the tool reports how many did (file 06). `speech_score`
  requires the proof that recording needs (file 06 section 4.13). Such a rescore is in
  force like any other: a corrected reference is a better judge of an old answer than one
  that was wrong.
- **A score that arrives late can change standing and future offers.** An answer
  stored unscored and scored afterwards is read by replay as the first try it was, at its
  place in the record. The loop it belonged to is not reopened, and which turn came next
  is not revisited: a loop reads each of its attempts as it was first stored (file 07
  section 4.11). Its next unstarted turn may use the updated standing. Only speech
  waits for an asynchronous reply. A missing ink reference leaves a synchronous
  unscored attempt for the developer tool.

In normal use each new row is applied as it is written, and the `replay` marker's last
`seq` moves with it in the same transaction. A full rebuild runs when the rules version or
the content version changes, when a parameter set is adopted, when rescore rows are added
(once for all that a tool or a backfill adds together), when a setting the model reads is
changed, when a restart is made or cancelled, when the marker and the record disagree, or
on request. A rebuild writes to fresh tables and swaps them in at the end, so an
interrupted one leaves the old state marked incomplete and is simply run again.

### 4.16 Starting over on part of the graph

A `restart` event names nodes and skills. From that moment replay ignores earlier evidence
for them. Nothing is deleted.

- **Their status is `none`**, and nothing recorded before the restart reaches them by any
  route: no direct try, no indirect credit, and no proof of something that contains them.
  A character proved for `write` before the `write` of one of its parts was restarted no
  longer shows that the part's stroke order is known.
- **A node stays met unless all of it has been restarted.** A skill of a node is restarted
  while an uncancelled `restart` names it and no answer to that skill on the node has
  followed (below). An `introduced` event stops counting once every skill tracked for the
  node is restarted after it, by one `restart` or by several (file 08 section 4.13).
  Starting over on fewer leaves the node met. Its other skills keep their state and are
  still reviewed, and the restarted skills are unasked (4.12).
- **Restarting `write` also clears the stroke order on record** for that character or
  part. The word it spells is then a candidate again (4.10), and a loop teaches its
  writing afresh.
- **A `restart_cancelled` event naming the restart** makes replay read the record as if
  that restart had never been made. The earlier evidence counts again, and so does
  whatever was answered in between: those attempts are in the record like any others, in
  their place in its order.
- **Which restarts the map offers to take back.** Any restart can be cancelled, whenever
  it was made. The map offers it only until the node is next answered (file 08 section
  4.13). So `learner_confidence` lists, for a node, the restarts that name it, that have
  not been cancelled, and that no answer on that node has followed in the record. An
  answer on a node is an attempt that names it, other than a `practice` or a
  `passage_pick`, or a part in force that names it with `whole` 1: the latest rescore's
  part where the attempt has one (4.15). Each is given with the skills it names that the
  node tracks.

### 4.17 Profile lifecycle

| Operation | What happens |
|---|---|
| First run | One `learner` profile is created without asking anything. No picker is shown while only one exists. |
| Open or switch | The current database is closed and the other opened. Migrations run, after a backup copy is taken. A run is left before a profile can be changed, and leaving stores or drops whatever was in hand (file 07), so no answer of the old profile is still in flight. |
| Duplicate | The database is copied first, with SQLite's backup mechanism, and the captures folder after it, so that every row in the copy has its capture. No run is in hand while this is done: profiles are managed from settings, which opens only from the opening screen. The copy gets a new ID and `copied_from`. |
| Archive | `archived_at` is set. The profile is hidden, not removed. |
| Export | The folder is packed into one file, an archive with a format number, in the same order: the database, then the captures. Before it is written the learner is told, in settings, that the file holds every recording of their voice and every stroke they have drawn. |
| Import | The file is checked before anything is unpacked. Its format number is one this program reads. It holds a `profile.json` and a `user.db`, and nothing outside the layout of file 00 section 8. No name in it is absolute or climbs out of the folder. The database opens, and its schema version is no newer than the program's. The capture of every attempt whose `capture_path` is not null is in the file. An attempt that has no capture, as a choice has none, is in order. So is a capture that no attempt names, and so is a file that holds none of those, which an export may leave out (below). Then the file is unpacked into a new folder and migrated. If its ID is already present, it gets a new one and `copied_from`. A file that fails any check is refused whole, with the reason. |
| Delete | After explicit confirmation, the folder is removed. |
| Guest | A profile of kind `guest` is created and removed when the guest session ends. Any left behind by a crash are removed at the next start. |

**A copy becomes a profile only when it is whole.** Duplicate and Import write into a
folder that is not yet a profile: one named by the new ID with `.partial` after it. The
database goes in first, then the captures, then `profile.json`, and the folder is renamed
to the ID only when all of it is there and, for an import, migrated. Only a folder named
by an ID is listed or opened. Where the copying fails, as when the disk fills, the
unfinished folder is removed and the learner is told. One left behind by a crash is
removed at the next start, as a guest's folder is. The original is untouched in every
case.

**Captures come first.** A capture is written to disk before its attempt is scored or
stored. If it cannot be written, for any reason, nothing is recorded: no attempt and no
evidence. The learner is told that recording has stopped, and exercises that need a capture
pause until it works. The attempt row and its parts are written in one transaction.

**A capture with no row is expected, and harmless.** Three things leave one: a take that
was set aside, a trace abandoned when a lesson was left (files 03 and 06), and an answer
lost to a crash between its capture and its row. Nothing reads such a file but the tools
that study raw captures, and it stays in the folder until the profile is deleted. They are
kept on purpose. Every stroke and every recording is kept so that scoring can be run again
as it improves, and a take that was set aside is part of how an answer was reached.
`learner captures` reports how many there are and how much room they take. Duplicating
copies the folder whole. An export includes these too, unless the learner chooses to leave
out the captures that no attempt names, which the export's own message offers. A voice
check's recording is one of those: its calibration row names it and no attempt does, and
the row already holds what was measured from it (file 06 section 2.2). Every attempt in an
export has its capture either way.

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

Kept in one place in code. All are starting values. Replay applies the current value of
each to the whole record, `session_gap` apart: a row keeps the session it was written in
(2.1).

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
| `passage_credit` | 0.1 | 4.7 |
| `indirect_gain`, `indirect_hop` | 0.5, 0.5 | 4.7 |
| `fluency_floor` | 0.5 | 4.8 |
| `step_shaky`, `step_fluent` | 0.5, 0.8 | 4.8 |
| Allowances: start, floor, ceiling | 3/3/3, 1/1/2, 5/5/5 | 4.9 |
| `recall_low`, `recall_high`, `recall_smoothing`, `recall_items`, `recall_min_new` | 0.80, 0.90, 0.2, 30, 5 | 4.9 |
| `unsettled_max` | 40 | 4.9 |
| `age_gain`, `route_bonus`, `pattern_value` | 0.05, 2, 5, in units of `zipf`: guesses, to be set in simulation | 4.10 |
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
- **Waiting for proof.** In that first loop 好 was chosen right by ear three times running
  from three pictures, and 女 four times, the closing question being the fourth.
  `guess_left` is one in twenty-seven for 好, 0.037, and one in eighty-one for 女, 0.012.
  Neither is under one in a hundred: `listen` on each is waiting for proof. So are their
  `read`, and the `speak` of each, right once at one chance in four. None of this is
  unsettled. Twenty first tries later, review offers each once more, as `unproved`. By
  then a second loop has brought the learner past four pictures. One more right answer on
  a field of four brings 好's 0.037 down to 0.009, and 女's 0.012 down to 0.003: both
  proved. `speak` needs three more.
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
  right, the word is heard once with its pictures in place of being taught by ear in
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
| The best-ranked candidate does not fit an empty loop, and neither does any other | The candidate that costs least is offered alone, the better-ranked where two cost the same. |
| An unmet pattern has no phrase whose other words all need nothing unmet and are firm for reading | Where some phrase has every word met, with all it needs, the phrase loop is built with refreshers (4.10). It is not refused. |
| An unmet pattern still needs an unmet word, or every one of its phrases contains one | No phrase loop takes it yet. Section 4.10 determines which missing words a building-block loop may offer and when the next tier opens. |
| The learner opens a node that is never asked on its own | The check is put through the commonest ready character or word that contains it. |
| Everything ready has been met and nothing is left to teach | No loop is offered, with the reason `all_met`. Review and cold checks continue. |
| A loop is left unfinished | Within `session_gap` file 07 resumes it. After that it is closed. Its items that were never introduced are candidates again. Its taught items with a skill still unasked are carried, once, by the next loop (4.10), and those skills are owed in review (4.12). |
| A skill of a taught node cannot be asked at the moment, as a spoken one cannot with the microphone off | It is left out of every proposal while `learner_set_askable` says so, and is owed as unasked once it can be asked. |
| A guest session ends abnormally | The guest folder is removed at the next start. |
| The content has gained a node beneath something already taught | It is unmet unless a proof covers it. The word is a candidate again, and a loop teaches what is new in it (4.15). |
| A node that is never asked on its own has no ready character or word that contains it | It cannot be checked or routed to. `learner_cold_check`, `learner_set_destination` and `learner_route` say so (4.11, 4.14). |
| A capture has no row | Expected (4.17). Nothing reads it. |
| A grammar word has no ready phrase to be used in | It is held back until a build brings one (4.10). |
| Everything is met, skills are waiting for proof, and nothing else can be asked | They are offered as extra practice, the one that has waited longest first (4.12). |
| What is left to teach cannot be taught in this build, or with what is switched on | No loop is offered, with the reason `waiting` (4.10). |
| A cold check is asked again with nothing confirmed in between | Its right answers count as one (4.4). |
| An import file fails a check | It is refused whole, with the reason. Nothing is unpacked. |
| A duplicate or an import is cut short, by a full disk or a crash | Its unfinished folder is removed, at once or at the next start (4.17). No profile is listed for it, and the original is as it was. |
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
| With a spoken syllable declared at one chance in four, spoken skills are still proved fast enough. A skill waiting for proof is asked again in review and is left out of the count of unsettled nodes while its memory holds, so it does not choke the flow of new material. | Simulated learners with file 07's guess chances: review questions and loops before a one-syllable word's `speak` is proved | File 07 asks spoken skills more often in a loop; or `prove_gap` is shortened |
| A gap of `prove_gap` first tries is long enough for a second right answer to be more than an echo of the first, and short enough that proof does not drag | Simulated, then real: the share of `unproved` questions failed, and the number of loops before a word of the first loop is firm | Move the gap; or ask until proved inside the loop, however small the field |
| Counting effort in the grade and again in fluency does not hold back a learner who is slow and sure | Simulated learners with long, steady response times: questions needed to reach firm, beside a quick learner's | Grade every right answer `good`, and leave effort to fluency alone |
| The crate's built-in fitting works for the 34-parameter form on a single learner's history | Scaffold | Keep the default parameters |

## 8. Build steps and acceptance checks

1. **Profile store.** Create, duplicate, export and import. An exported and re-imported
   profile replays to identical derived state. Every attempt row in a duplicate or an
   export has its capture. An import file that names a path outside its folder, or holds a
   database newer than the program, is refused and nothing is unpacked. So is one that
   lacks the capture of an attempt whose `capture_path` is not null. One that holds an
   attempt with no capture and a capture that no attempt names is taken. So is an export
   of a profile with a voice check, made without the captures that no attempt names. A
   capture with no row is left where it is and read by nothing. A guest folder left behind
   is removed at start. A duplicate stopped after its database is copied and before its
   captures are is in no list of profiles, and its folder is gone after the next start. A
   failed migration leaves the original intact.
2. **Lasting record.** No lasting row is ever updated or deleted; a second write to the same
   attempt is rejected. `seq` has no gaps or repeats. A capture exists on disk before its
   row does, and when the capture cannot be written no row appears.
3. **Replay.** Replaying the same record twice gives identical derived tables. Deleting
   the derived tables and reopening restores them. State built row by row equals state
   built by a full rebuild. Adding a rescore row triggers a rebuild that uses the new
   score. An attempt rescored twice is read with the parts of its second rescore only. For
   a recording whose rescore drops a syllable, `learner_attempt` returns the attempt's own
   parts in `parts` and the shorter list in `rescore.parts`. `learner rescore` run with
   unchanged scorers appends nothing; after a scorer changes it appends one rescore for
   each attempt whose result differs, a built answer among them. A rebuild stopped halfway
   is detected and run again. A restart followed by its cancellation gives the state from
   before the restart, with whatever was answered in between counted as well.
   `learner_confidence` lists a restart of a node until an answer on that node is recorded
   or the restart is cancelled, and not after. An attempt other than a `practice` or a
   `passage_pick` is such an answer, and so is a `whole` part, one that only a rescore
   brings included: tracing 好 leaves a restart of `char:好` listed, and handwriting 你好
   removes it. Restarting a one-character word's oral skills and then its reading skills,
   in two restarts, leaves the word unmet, since those are all it tracks. A word of two
   characters stays met until its `write` is restarted as well, and a word whose `listen`
   was answered between the two restarts stays met. Restarting `write` on a word's
   character leaves the word met and its `listen` still reviewed; the character has no
   stroke order on record, and the word is a candidate again. A part's `write` restarted
   after its character was proved has no stroke order on record either. A concept code
   retired with a replacement is read as that replacement. A part that a new build adds
   beneath a taught character is unmet, and its word is a candidate.
4. **Interpretation and memory.** A wrong fast answer gives `again`. A slow correct answer
   gives `hard`. Only first tries reach the engine. A first try in the introducing loop is
   never `easy`. A pause changes the pace ratio and is not counted as a mark. A right
   shape in the wrong stroke order is not correct. A spoken answer the scorer could not
   tell gives no grade and no fluency observation, and leaves every state as it was; when
   a rescore later judges it, replay reads that result as the question's first try. A
   calibration row, once appended, is never changed, and `learner_calibration` returns the
   newest, or the row with the ID asked for. `learner_unscored` lists an attempt stored
   while no scorer ran, and not a `practice` step, nor one a scorer saw and could not
   tell, nor a "don't know". A retake adds no mark, and a correct answer with a retake is
   graded `good` and gives no fluency observation. So does a right `sound_pick`. Two parts
   of one attempt that name the same node and skill, as the two 妈 of 妈妈 do, give that node
   one first try, right only if both are right. An unscored first try leaves a skill
   unasked.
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
   cold can lapse before the node reaches known standing. The recorded cue for the word's
   proof meets its pictured concept. A word proved cold in writing meets its characters
   and their parts. Their unseen hints still need exposure. No concept, character, part or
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
8. **Fluency.** A minute of hesitation before the first stroke lowers fluency. A character
   marked done forty-five seconds after its last lift adds forty-four of them to the
   thinking time of the next character, and none to its own. As a simulated learner speeds
   up, their fluent pace moves and the fluency of an unpractised item falls. Fluency of an
   idle item decays, more slowly for one with many fluent answers. An observation made
   with a mouse on an item whose record was made on the trackpad starts that record
   afresh. Handwriting done with a mouse leaves the trackpad's fluent pace unchanged, and
   a replay of the record, a simulated learner's included, keeps the two apart with no
   capture read.
9. **Indirect evidence.** Writing a correct 好 with a strong 女 and weak 子 raises credit on
   one and lowers it on the other. A failed 女 lowers 好 and, less, 你好. A direct answer on
   a node zeroes its credit. No indirect evidence appears in the history used for fitting.
   Repeated cold passes on a word by ear bring its sounds to `inferred`; a later failure
   lowers them again. 吗 written into a gap gives `word:吗:ma5` no `read` credit, since it
   tracks none.
10. **Confidence.** A perfectly remembered, very slow item shows `fluency_floor`. The
    three family views differ for a learner with strong listening and no writing. Roll-ups
    return coverage and strength separately, for each kind of target in 4.8. A character
    borrows reading and oral values only from its met one-character words. A one-character
    word met by ear alone shows zero for writing. 亻, whose full character is in the tier,
    is never the subject of a question: it is not queued for a cold check, and a mix-up of
    亻 with 人 is practised through a character that contains it. Its writing value is its
    indirect credit, returned with the mark, and passes one half once several characters
    containing it have been written well. Its `combined` value equals its writing value. A
    character with a hint of its own and no word, such as 子, shows its own `read` as its
    reading value. `learner_rollup` on a target none of whose members is met returns a
    share of zero and no average.
11. **Allowance and path, on simulated learners.** The allowance stays within its limits
    and settles. No candidate waits beyond a bound set from `age_gain`. Every ready tier-1
    word and pattern is met before tier-2 candidates appear, held-back words and patterns
    that wait for a technical term apart, except on a destination route and for a word
    that a tier-1 pattern is waiting for. No loop contains a node that is neither met nor
    being introduced in it. A shape-only piece costs one shape and nothing else; a meaning
    that a character's link gives it there is charged with the character. 人 gains unlock
    value from characters built on 亻. `learner_frontier` lists the unmet candidates in
    ranked order, and none that costs more than `max_cost`. The route to 你好 includes
    `sound:ni2`. A character whose part hints at something else there than elsewhere
    charges that meaning, even when the part itself was met long before. With two phrases
    that each lack a different tier-2 word, a tier-1 pattern waits for one of them, and
    that phrase's missing word is offered while tier 2 is otherwise closed. A part whose
    hint has no picture is brought as a shape and charged no meaning. When the picture
    arrives, a rebuild on the new build still leaves the meaning unmet, and the next item
    that uses the part brings and charges it. A node that two items of one loop both bring
    is charged once. A check that fails leaves the loop's charge as it was. `learner
    order` writes the build's content version and then each word and pattern it would
    teach once, and run again on the same build it writes the same file.
12. **Loops.** A building-block loop has at most five items, each a word, apart from a
    carried pattern. 尔, a one-off piece of 你, costs nothing and has no state. A shape-only
    part arrives inside its character and is never the target of a question. 吗 is taught
    with no meaning cost.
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
      that loop ends, finished or left, they are carried no longer, whatever it asked
      of them, and their skills still unasked are owed in review.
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
      `learner_mark_introduced` has its first tries in that loop graded at most `good`.
    - `learner_mark_recap` names the loop and items. `learner_finish_recap` commits
      one conclusion for that mark. Reopening returns the start and conclusion
      as well as teaching events and original attempts in recorded order.
    - A loop closed more than `session_gap` after its last row has its `loop_ended` event
      in the loop's own session, and the row after it starts a new one. A destination set
      on the map 40 minutes after a loop was left has the loop's `loop_ended` row written
      before its own, with the items it was to introduce and had not as `left_out`, and
      the opening screen then offers no loop to resume. A rescore written after the app's
      version changed starts no session, and the loop begun after it does.
    - When the allowance does not let the word 人 go ahead of 你, 人 is brought as a
      character with that word's first meaning, and the word 人 is still a candidate.
    - A grammar word for which `phrases_for` returns no ready phrase is not offered.
      Once a build brings a ready phrase that contains it, it is.
    - A contrast partner with no pattern of its own does not count as the second phrase
      a pattern must be answered through.
13. **Cold checks.** A zero-knowledge learner reaches the first loop after three answers.
    A learner with strong oral knowledge has the oral edge bracketed within
    `edge_max_checks`, sees no word marked `inferred` because of its position, and is
    taught writing from zero while the oral side of each item is checked with one question
    and, where that is right, presented briefly and not taught in full. Such an item does
    not come back as a candidate: it was named as taught, its sounds with it. Three right
    answers to one cold check asked three times with nothing confirmed between them leave
    `guess_left` at one in eight. A spoken cold check that comes back unscored settles
    nothing and uses up none of the search's checks. A word with a `looked` event is
    passed over by every search, has no side marked `check` in a loop, and a right answer
    on it leaves the running estimate where it was. `learner_mark_looked` appends nothing
    for a met node, and nothing the second time for an unmet one. `learner_cold_check`
    answers `shared_meaning` for the `write` of an untaught word whose first meaning is
    another built word's first meaning, and for the `write` of an untaught 艹 in a build
    that has the word 草, and gives a question for the `read` of each.
14. **Proposals and review.** `learner_propose` returns a loop whenever a ready word or
    pattern is unmet or still has something to teach that can be taught now. A word that
    is held back and a pattern that waits for a technical term are not counted among these
    (4.10). When something is left and none of it can be taught now, as while `listen` is
    not askable, it returns no loop with `waiting`. When nothing is left it returns
    `all_met`. A tier whose only unmet word is a held-back grammar word is finished, and
    the next tier opens. The same happens when the only unmet pattern has just one example
    and that example needs an unmet technical term in a closed field. The term is offered
    under the field rules. Give the pattern a second line waiting for a later-tier
    ordinary word. That word becomes a candidate even when the field term's line has the
    smaller ID. Now make the pattern itself `use` the closed-field term and give it an
    example containing only met words. The next tier opens, and with every tier met and
    that pattern the one thing left, `learner_propose` returns `all_met`. Once the term is
    met the pattern can be offered using that example. A pattern that uses two words, one
    of them held back, is offered once the other is met. Review distinguishes owed work
    from extra practice even with three met nodes. With every met skill firm and nothing
    due it is empty, and says so. A learner who never reviews is never blocked, and their
    loops shrink to the floor. With every tier-1 word met, an unmet pattern, and no firm
    words at all, a phrase loop is still returned, with refreshers. Several destinations
    can be set and cleared one at a time.
    - On a new profile `learner_review_next`, asked for one offer, returns the first
      opening check, and after each answer the next, until every search has ended.
    - A tracked skill of a taught node that was never asked is returned as unasked once
      the loop that taught it has ended, in no more than one place in three while anything
      is due. It does not count toward `due_suggest`. A grammar word's unasked writing is
      returned only when a ready phrase can carry it, and that phrase comes with it. The
      `write` of a word whose character has no stroke order on record is not returned: the
      word is a candidate for a loop instead. Neither is the `listen`, the `speak` or the
      `read_aloud` of a term taught in a reading while a sound it needs is unmet, nor its
      `read` or its `read_aloud` while a character it needs is, under any purpose: not as
      owed after its card was opened in a later reading either.
    - Every item `learner_review_next` returns names one of the nine purposes. A mix-up
      comes with its partner.
    - A skill answered right once at one chance in four is returned as `unproved` once
      `prove_gap` first tries have passed, with its memory still above
      `target_retention`, and then not again for another `prove_gap`. A word's `speak`
      that has four right answers and waits only for its `listen` is not returned.
      `learner_propose` suggests review when `prove_suggest` such skills can be asked.
    - A pair confused once and drilled at once in a follow-up is offered once more in
      review, `prove_gap` first tries later, and then not again until the two are
      confused again.
    - With thirty proved skills that are not firm and one check ahead, and nothing owed,
      that check is among the first three offers.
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
    - Exclude one phrase context of a skill. A different valid phrase for the same skill
      is still offered, and the excluded one does not take a place in the batch. A
      request with nothing excluded offers the first context again.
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
    - A lid closed for 40 minutes in the middle of a loop: file 07 closes the loop as
      unfinished, and the next answer starts a new session. A rescore written during the
      break starts none.
    - In a build that cannot trace, a word whose only lack is its stroke order is no
      candidate. With nothing else left, both `learner_propose` and a direct
      `learner_request_loop` give `waiting`. Restore tracing and the word becomes a
      candidate again, with `write` as `teach` and `listen` and `read` null.
    - Replay a proof whose prompt shows sense A after a content version promotes
      sense B to rank zero. A stays met under its saved ID or explicit replacement.
      B remains unmet and the changed word is a candidate to teach its new meaning.
    - A carried pattern takes its phrases from the installed build, and a carried item
      the build no longer has ready is not carried.
    - With the oral search at rung 2 and the reading and writing searches at rung 1,
      the stream offers the two checks of rung 1 before the oral check of rung 2.
    - With all three searches at rung 64 and the oral check of it failed, the stream
      offers the reading and writing checks of rung 64 before the oral check of rung 48.
    - A search whose next rung's word has been met since takes the rung above it. One
      whose check is excluded offers nothing more in that run, and offers the same rung
      in the next. With the pad unable to score, the writing search waits and the other
      two run.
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

What this file handed to files 03 to 07 is stated in those files, and is not repeated
here. What it handed to files 08 and 09 is settled in those two.
