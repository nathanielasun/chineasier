# 02 Learner model, scheduler and profiles

Shared names come from [00-contracts.md](00-contracts.md); the graph it reads is defined in
[01-knowledge-graph.md](01-knowledge-graph.md). This file defines how the program works out
what a learner knows from how they interact, what it proposes next, and how each learner's
state is stored.

The program behaves like a patient native speaker: it listens to what the learner struggles
with, never assumes knowledge, never locks anything, and builds each new thing from what is
already known.

Decisions taken for this module, over four rounds of questions:

| Topic | Decision |
|---|---|
| Two measures | Memory (will you get it right) and fluency (how fast and cleanly). Correctness decides known; speed and cleanliness decide confident. Fluency fades with disuse and has no finish line. |
| Passive | Everything is inferred from interaction. The learner is never asked to rate themselves. |
| Tries | Up to three tries per question. Only the first decides whether it counted as known. |
| Guessing | An item is known only when the chance its correct answers were all guesses is under one percent. |
| Indirect evidence | Kept separate from direct answers and weaker. Wholes credit parts, failed parts debit wholes, writing credits recognition, and a far item passed repeatedly credits the structural path back to known items. Closeness of meaning gives no credit. |
| No assumed knowledge | No question about prior knowledge. Cold checks find the learner's edge, per skill family and per domain. |
| Budget | Each loop may contain a limited number of unfamiliar elements, sized by recent recall of the same kind and by how much is still unsettled. |
| Default path | Automatic: most useful cluster per unfamiliar element; neglected items rise in priority; basic characters first, outward to colloquial Mandarin. |
| Steering | The learner sets a destination and the program routes through what is missing. |
| Not gated | Nothing is mandatory or locked. The learner can always ask for new material, skip review, or attempt any item. |
| Loops | Building-block loops are focused and include writing and speaking. Phrase loops are lighter, use only known characters, and add one new word or one new pattern. |
| Review | Open-ended and optional: due items, then mix-up contrasts, speed practice and cold checks ahead. |

## 1. Purpose and boundaries

**Owns**

- Profiles: creating, switching, duplicating, archiving, exporting, importing and deleting
  the per-learner folder, and the schema of `user.db`.
- Storing attempts, their companions and the learner's own choices.
- Interpreting attempts: what counted as known, the grade given to the memory engine, the
  fluency observation, indirect evidence, mix-ups.
- Memory, fluency and confidence for every node and skill, and their roll-ups.
- What to propose next: the budget, the default path, routes to destinations, cold checks,
  the review stream.
- Rebuilding all derived state by replay, refitting the memory engine to the learner, and
  simulated learners for testing.

**Leaves to others**

- Running an exercise, its pass mark, its guess chance and which signals it produces (file
  07). The lesson engine asks this module *what* to practise and decides *how*.
- How a loop is presented and in what order its steps run (file 07).
- Scoring of handwriting and speech (files 03 and 06).
- How confidence is drawn (file 08). This module supplies the values.
- Structure, readiness and usefulness inputs such as frequency (file 01).

## 2. Data it owns

Everything lives in the profile folder defined in file 00 section 8.1. `user.db` has two
kinds of table.

### 2.1 The lasting record

Written once. Never changed, never rebuilt.

| Table | Holds |
|---|---|
| `meta` | `schema_version`, `profile_id`, `created_at`. |
| `session` | `session_id`, `started_at`, `ended_at`, `content_version`, `app_version`. |
| `loop` | `loop_id`, `session_id`, `kind` (`block` or `phrase`), `started_at`, `ended_at`, `asked_by` (`program` or `learner`), the allowances in force and the cost charged. |
| `attempt`, `attempt_part`, `rescore`, `calibration` | As defined in file 00 section 6. |
| `event` | `event_id`, `at`, `kind`, `node_id`, `data`. The learner's choices and the program's teaching acts (below). |
| `params` | `params_id`, `family`, `engine`, `values`, `adopted_at`, `basis`. Each set of memory-engine parameters ever in force. |
| `preference` | `key`, `value`. Current lesson preferences. Each change is also an `event`. |

Event kinds:

| Kind | Meaning |
|---|---|
| `introduced` | A node was taught in a loop. This is exposure, not an answer. |
| `destination_set`, `destination_cleared` | The learner chose or dropped a destination. |
| `restart` | The learner asked to start over on a set of nodes and skills (section 4.15). |
| `params_adopted` | A new parameter set came into force. |
| `preference_changed` | A setting changed. |

### 2.2 Derived state

Rebuilt from the lasting record by replay (section 4.14). Safe to delete.

| Table | Key | Holds |
|---|---|---|
| `state` | `node_id`, `skill` | `status`, the memory engine's three state values, `last_direct_at`, `direct_count`, `lapses`, `guess_left`, `first_correct_day`, `params_id`. |
| `fluency` | `node_id`, `skill` | Smoothed unit time, `last_at`, count of observations, count of fluent ones. |
| `indirect` | `node_id`, `skill` | Accumulated indirect credit from −1 to 1, `updated_at`. |
| `mixup` | `node_a`, `node_b`, `skill` | Count and last time the learner gave one for the other. |
| `baseline` | `skill` | The learner's fluent pace for that skill, and how many observations it rests on. |
| `allowance` | `kind` | Current allowance for shapes, sounds and meanings, and the smoothed recall behind each. |
| `prior` | `family`, `region` | Running estimate of how likely an unmet item is to be known already. |
| `eligible` | `node_id` | The loop count at which a node first became a candidate, for the ageing rule. |
| `replay` | | `rules_version`, last attempt and event applied. |

Status of a node and skill:

| Status | Meaning |
|---|---|
| `unmet` | Never taught, never passed. |
| `inferred` | Probably known, from indirect evidence only. Awaiting a direct check. |
| `introduced` | Taught in a loop; not yet shown to be known. |
| `provisional` | Passed without being taught, or passed with too much room for a guess. |
| `known` | Meets the rule in file 00 section 5.4. |

A node and skill are **unsettled** when the status is `introduced` or `provisional`, or when
it is `known` with memory stability under `settle_days`.

## 3. Interfaces

### 3.1 Profile commands (UI)

`profile_list`, `profile_create`, `profile_open`, `profile_rename`, `profile_duplicate`,
`profile_archive`, `profile_export`, `profile_import`, `profile_delete`,
`profile_guest_start`, `profile_guest_end`.

### 3.2 Learner commands (UI and lesson engine)

| Command | Returns |
|---|---|
| `learner_propose()` | What could come next: a loop and a review batch, one of them marked as suggested, each with a reason code. Never an empty answer and never a refusal. |
| `learner_request_loop(kind?)` | A loop's items, in teaching order, with the cost charged. Always returns a loop. |
| `learner_review_next(n)` | The next `n` things to practise as (node, skill, purpose), and whether the stream has passed from due items into extra practice. |
| `learner_cold_check(node, skill?)` | A cold check for any node the learner opens. |
| `learner_record_attempt(attempt)` | Stores the attempt, updates state, and returns the item's confidence before and after, plus a follow-up if one is warranted. |
| `learner_mark_introduced(nodes, loop)` | Records that the loop has taught these nodes. |
| `learner_confusables(node, skill, n)` | Items the learner has mixed up with this one, then lookalikes and sound-alikes from the graph, for use as contrasts and distractors. |
| `learner_set_destination(node)` / `learner_clear_destination()` | The route and what is missing on it. |
| `learner_confidence(node)` | Per skill: status, memory, fluency, confidence, and the adjective step. |
| `learner_confidence_map(view, nodes)` | One value per node for a view: `reading`, `writing`, `oral` or `combined`. |
| `learner_rollup(node)` | For a concept, domain, pattern group, tier, or a tone or consonant across sounds: the share met and the average confidence of what is met. |
| `learner_unsettled()` | What is still unsettled, for the program to show when a loop is small. |

### 3.3 What this module calls

The `graph` crate (file 01): `prerequisites`, `dependents`, `parts`, `spelling`, `wholes`,
`tier_nodes`, `node` (for readiness, frequency, stroke lengths), `near`.

### 3.4 Developer tools

`learner replay` (rebuild derived state), `learner simulate` (section 4.17), `learner refit`
(force a refit, section 4.3).

## 4. Internal design

### 4.1 Layers

```
attempts and events (lasting record)
   → interpretation (4.2)
   → memory engine (4.3)        → known status (4.4)
   → fluency (4.5)
   → indirect evidence (4.6)
   → confidence and roll-ups (4.7)
   → what to propose: allowance (4.8), path (4.9), cold checks (4.10),
     proposals and review (4.11), follow-ups (4.12), destinations (4.13)
```

Each layer reads only the ones above it. Everything below the first line is derived.

Every number below marked as a setting is a named starting value in section 4.18, to be tuned
against simulated learners and then against real use.

### 4.2 Interpreting an attempt

Only the first try at a question is evidence of knowing. Tries two and three are recorded as
corrections and change nothing in memory; the lesson engine asks a failed item again later in
the same loop, and that later question's first try is new evidence.

The memory engine accepts one of four grades: `again` (not known), and `hard`, `good` or
`easy` (known, with decreasing effort). Grades are internal and never shown.

For a first try:

| Outcome | Memory grade | Fluency |
|---|---|---|
| Wrong, or "don't know" | `again` | No observation. Speed of a wrong answer is not evidence. |
| Correct | `hard`, `good` or `easy`, by struggle | One observation. |
| Unscored (no scorer could run) | None | None. The attempt is kept for later scoring. |

Struggle is measured on correct answers only, from the passive signals:

- **Pace ratio**: the time taken divided by the time expected at the learner's own fluent
  pace for that skill (section 4.5).
- **Marks**: pauses, changes of mind, undone strokes or parts, replays, and restarts
  (a restart counts double).

| Grade | Rule |
|---|---|
| `easy` | Pace ratio at most `easy_pace` and no marks. |
| `good` | Pace ratio at most `good_pace` and at most `good_marks` marks. |
| `hard` | Any other correct answer. Slow and correct lands here. |

Two limits:

- In the loop that introduces an item, a first try is graded at most `good`. An answer given
  moments after seeing the item is partly echo.
- Signals never turn a correct answer into `again`, and never rescue a wrong one.

### 4.3 Memory engine

One memory state per node and skill, run by FSRS through the `fsrs` Rust crate.

- **Input**: first tries only, as a grade and the time since the previous first try, in
  fractional days so that repeats inside one session are modelled.
- **Memory now** is the engine's recall probability for the state at the present moment.
- **Due** is the moment memory, adjusted by indirect evidence (4.6), falls to
  `target_retention`.
- **Version**: the 21-parameter form (FSRS-6) to begin with. It is the one with confirmed
  fitting tools, and the crate runs it and the newer 34-parameter form from the same code.
  All three state values the crate uses are stored, so moving to the newer form is a change
  of parameter set followed by a replay.
- **Parameter sets**: one per skill family. All start from the engine's defaults.
- **Refitting to the learner** is automatic and silent. When a family has at least
  `refit_min_reviews` direct first tries, and no more often than every `refit_days`, a
  background task fits new parameters on the older four fifths of that history and compares
  them with the current set on the newest fifth. The new set is adopted only if it predicts
  those answers better. Adoption is an event, followed by a replay.

Indirect evidence never enters the engine. Feeding it guesses about parts would corrupt the
history it is fitted to.

### 4.4 Known status

`guess_left` starts at 1. Each correct first try multiplies it by the attempt's
`guess_chance`. A wrong first try resets it to 1.

A node and skill become `known` when `guess_left` is under `known_guess_limit` and correct
first tries have fallen on at least two different days.

| Event | Status change |
|---|---|
| Taught in a loop | `unmet` or `inferred` → `introduced` |
| Correct cold check | `unmet` or `inferred` → `provisional` |
| Indirect inference (4.6, 4.10) | `unmet` → `inferred` |
| Rule above met | → `known` |
| Wrong first try while `provisional` or `inferred` | → `unmet`, flagged for teaching |
| Wrong first try while `known` | Stays `known`; memory lapses, so it is unsettled again |

Consequences worth stating:

- One clean handwritten or spoken answer is nearly guess-proof, but it still needs a second
  day. Being able to reproduce something a minute after seeing it is not knowing it.
- Recognition has to work for its standing: two passes on a twelve-picture field, or one
  matching exercise and a later repeat.
- Each skill is separate. Reading a character well says nothing about its `write` status.

### 4.5 Fluency

Each skill has one **unit time**, so that all its exercises measure the same thing:

| Skill | Unit time |
|---|---|
| `write` | Seconds from first contact to last lift, per unit of reference stroke length (file 01). |
| `assemble` | Seconds per part placed. |
| `speak`, `read_aloud` | Time from prompt to the start of speech. |
| `listen`, `read` | Time from prompt to commitment, per item answered. |

- **An observation** is the unit time of a correct first try, lengthened by
  `mark_penalty` for each mark, so that a hesitant answer counts as slower than its clock.
- **An item's fluency record** is a running average of its observations, weighted toward
  recent ones (`fluency_smoothing`).
- **The learner's fluent pace** for a skill is the fast end of their own recent performance:
  the `fluent_percentile` point of unit times over their last `fluent_window` correct first
  tries on known items. Until there are `fluent_min` such answers, a built-in starting pace
  is used and blended out.
- **Fluency** is the fluent pace divided by the item's record, capped at 1.

Three properties follow, each one asked for:

- **It allows for the device.** The bar is the learner's own best, so a trackpad being slower
  than a pen does not count against them.
- **No finish line.** The bar is the fast end of their own performance, so most items sit
  below it, and it moves as they get faster. An item that has not sped up falls behind.
- **It fades.** An item's record is lengthened by time unused: it doubles every
  `fluency_base_days` multiplied by one plus the number of fluent answers the item has had.
  Something written fluently many times fades slowly; something written fluently once
  fades fast.

### 4.6 Indirect evidence

Each node and skill has one accumulator from −1 to 1. It decays toward zero with a half-life
of `indirect_half_life`. A direct first try on the same node and skill sets it to zero:
direct evidence replaces inference.

Starting weights. A part score is turned into a signed strength, `2 × score − 1`.

| From an answer about | To | When | Weight |
|---|---|---|---|
| A word, `write` | Each of its characters, `write` | Always | 0.7 × strength of that character's score |
| A character, `write` | Each of its parts, `write` | Always | 0.5 × strength of that part's score |
| A word, `speak` or `read_aloud` | Each of its sounds, `speak` | Always | 0.5 × strength of that syllable's score |
| A word, `listen` | Each of its sounds, `listen` | Correct | 0.3 |
| A phrase question | The other words in the phrase, same skill | Correct | 0.2 |
| A character or part, `write` | Each character containing it, `write` | Wrong | −0.3 |
| A sound, `listen` | Each word said with it, `listen` | Wrong | −0.2 |
| A word or character, `write` | The same word, `read` | Correct | 0.3 |
| A word, `speak` | The same word, `listen` | Correct | 0.2 |

Nothing flows from recognition to production. The research on handwriting is mixed and
supports only a modest gain to recognition from writing.

**The inferred path.** When the learner has passed an item they were never taught, with a
grade of `good` or better, on `inferred_passes` different days, every node it is built from
that is still `unmet` becomes `inferred`, with credit of `inferred_credit` reduced by
`inferred_hop` for each further step down the structure. A later failure on the far item, or
a direct failure on any of those nodes, removes it. Inferred nodes are not taught; they are
checked directly at low priority.

**Closeness of meaning** carries no credit. A close neighbour of something known is only
moved earlier in the queue of cold checks.

**How credit is used.** It adjusts memory for display and for due times, never the engine's
state. With memory `p` and credit `x`:

- `x ≥ 0`: adjusted memory is `p + indirect_gain × x × (1 − p)`
- `x < 0`: adjusted memory is `p × (1 + indirect_gain × x)`

A node with no direct history has `p = 0`, so inference alone can never show more than
`indirect_gain` of full memory.

### 4.7 Confidence and roll-ups

**Per node and skill.** With adjusted memory `m` and fluency `f`:

`confidence = m × (fluency_floor + (1 − fluency_floor) × f)`

A perfectly remembered item produced very slowly shows `fluency_floor` of full confidence.
Before any fluency observation exists, `f` is taken as one half. An `unmet` node has no
confidence; it is reported as not yet met.

**Per node and family** (the map's view modes): the average over the family's skills that
apply to the node, counting a skill not yet met as zero once the node itself has been met.
`combined` is the average of the three families.

**Roll-ups** for a concept, domain, pattern group, tier, or a tone or consonant across
sounds return two numbers: the share of member nodes met, and the average confidence of
those met. Coverage and strength are kept apart so that a small, strong region and a large,
weak one do not look alike.

**Adjective steps** for the detail view, per skill: `new` (introduced or provisional), then
`shaky`, `steady`, `fluent` by confidence, split at `step_shaky` and `step_fluent`.

### 4.8 The allowance

Every loop has an allowance of unfamiliar elements in three kinds.

| Kind | An unfamiliar element is | Sized by recent recall in |
|---|---|---|
| Shapes | A character or part not yet met | The writing family |
| Sounds | A sound not yet met | The oral family |
| Meanings | A concept or pattern not yet met | The reading family |

- **Cost of an item**: the unmet shapes, sounds and meanings it brings, counting everything
  it is built from. An `inferred` element costs half. Every item costs at least one meaning.
- **Recall** for a kind is a smoothed share (`recall_smoothing`) of correct first tries on
  items of that family introduced in the last `recall_days`.
- **Adjustment**, once per completed loop: recall above `recall_high` raises that kind's
  allowance by one; below `recall_low` lowers it by one; in between it holds. Each kind
  stays within its floor and ceiling.
- **Unsettled pressure**: all three allowances are scaled down as unsettled items approach
  `unsettled_max`, but never below their floors.

Starting allowances are 3 shapes, 3 sounds and 3 meanings: three wholly new characters.
Floors are 1, 1 and 2, and ceilings 5 each, giving the agreed range of 4 to 15 in total.

How this answers the three failure modes found when the idea was pressure-tested:

- Recall is not one number, so each kind follows its own family.
- Smoothing, single steps and hard limits keep a bad day or a lucky streak from spiralling.
- A new learner starts from fixed values, not from data that does not exist yet.

A loop the learner asks for is always granted. When pressure is high it is a floor-sized
loop, and `learner_unsettled` says why.

### 4.9 The default path

**Candidates** are ready nodes with status `unmet` in the open tiers, whose cost fits the
allowance.

**Usefulness** of a candidate is the sum of:

- **Own value**: how common it is (file 01's frequency fields).
- **Unlock value**: for each unmet node built on it, that node's own value divided by the
  number of things that node still lacks. 人 scores highly because it completes many
  characters.
- **Ageing**: `age_gain` for every loop since the node first became a candidate without
  being chosen. This term has no ceiling, so no node can be neglected for ever.
- **Route bonus**: `route_bonus` if it lies on the route to a destination.

**Building a loop.** Take the candidate with the most usefulness per unit of cost. Add what
relates to it while the allowance lasts, up to five items: first anything it is built from
that is still unmet, then other candidates sharing a part or sound with it, then a word
spelled entirely with characters that will be known by the end of the loop. Items are
returned parts first, so each is built from what came before.

**Kinds of loop.**

- A **building-block loop** is built as above from characters, their one-character words and
  their sounds.
- A **phrase loop** is built from phrases in which every character has reading confidence of
  at least `phrase_read_floor`, and which bring exactly one unmet thing: a word spelled only
  with known characters, or a pattern. A phrase loop takes one pattern or up to three such
  words, with three to five phrases for each. A character never arrives through a phrase.

The program proposes whichever kind offers more usefulness per unit of cost. Ageing applies
to patterns and words as it does to characters, so neither kind starves the other.

**Tiers.** Candidates come from the next tier only when every ready node of the current one
has been met. A destination is the exception: nodes on its route may come from any tier, and
take up to `destination_share` of each allowance.

### 4.10 Cold checks and finding the edge

Nothing is assumed, and nobody is asked what they know.

**Opening.** A new profile begins with one cold check in each skill family at a shallow
point on the default path. A beginner answers "don't know" three times and the first loop
starts. Each pass sends the next check in that family further along, doubling the distance;
each failure halves it back. The search stops in a family when the gap between the furthest
pass and the nearest failure is under `edge_bracket` items, or after `edge_max_checks`.

- Items before the furthest pass become `inferred`. Each is still checked directly later.
- Items between pass and failure get a cold check before any teaching.
- Items beyond the failure are taught.

The same search runs whenever the learner enters a technical domain or sets a destination in
unfamiliar territory.

**During study.** For each skill family and region the model keeps a running estimate of how
likely an unmet item is to be known already, updated by every cold check and by loops the
learner breezes through. While it is under `prior_skip`, new items are taught directly;
above it, each is offered as a cold check first. A learner who absorbs material quickly is
thereby moved along faster without anyone declaring a level.

**Attempt anything.** `learner_cold_check` works on any node. A pass counts like any other. A
failure returns the route through what the node is built from.

Cold checks obey the guess rule like everything else, and a cold pass is `provisional` until
the second day.

### 4.11 Proposals and the review stream

`learner_propose` always returns both a loop and a review batch. It marks review as the
suggestion when at least `due_suggest` items are due or unsettled pressure is high, and a
loop otherwise. The suggestion is only a default.

The review stream, in order:

1. **Due**: lowest adjusted memory first.
2. **Mix-ups**: pairs from the `mixup` table, as direct contrasts.
3. **Speed**: known items with low fluency.
4. **Ahead**: cold checks of `inferred` items, then of unmet items the prior says may be
   known.

Skills are interleaved, and a node is not repeated within `repeat_gap` questions. The stream
reports the moment it passes from section 1 into the rest, so the interface can show that
nothing is owed. It never ends on its own and it is never required.

### 4.12 Follow-ups after a wrong answer

When a first try is wrong, `learner_record_attempt` may return one follow-up that isolates
the cause. At most one per failure, so it reads as a natural next question.

| Failure | Follow-up |
|---|---|
| A word, `write`, with one weak part | That character or part alone. |
| A word, `listen` or `speak`, with one weak syllable | That sound, against its closest neighbour by tone or consonant. |
| A recognition question answered with a specific wrong item | The right and wrong items side by side. |
| A phrase question | The pattern in a simpler phrase, or the one word that was new. |

A specific wrong answer also adds to the `mixup` table. Follow-up attempts are ordinary
attempts with the context `diagnosis`.

### 4.13 Destinations

A destination is any node. Its route is everything it is built from, in the order of file
01's `prerequisites`; for a pattern, also its words; for a technical term, also the
characters of its field's most common terms (file 09). Nodes already known are dropped.
`learner_set_destination` returns the route and its cost, so the learner can see how far
away it is. Several destinations may be active; they share `destination_share`.

### 4.14 Replay

All derived state is a deterministic function of the lasting record, the content, the rules
version and the parameter sets. Replay applies events and attempts in time order.

It runs when the rules version changes, when a parameter set is adopted, when attempts are
rescored, when content changes, or on request. If `user.db`'s derived tables are missing or
stale at open, they are rebuilt before the profile is used.

### 4.15 Starting over on part of the graph

A `restart` event names nodes and skills. Replay treats them as `unmet` from that moment and
ignores earlier evidence for them. Nothing is deleted, and removing the event restores the
old state.

### 4.16 Profile lifecycle

| Operation | What happens |
|---|---|
| First run | One `learner` profile is created without asking anything. No picker is shown while only one exists. |
| Open or switch | The current database is closed and the other opened. Migrations run, after a backup copy is taken. |
| Duplicate | The database is copied with SQLite's backup mechanism and the captures folder is copied. The copy gets a new ID and `copied_from`. |
| Archive | `archived_at` is set. The profile is hidden, not removed. |
| Export | The folder is packed into one file with a format number. |
| Import | The file is checked, then unpacked into a new folder. If its ID is already present, it gets a new one and `copied_from`. |
| Delete | After explicit confirmation, the folder is removed. |
| Guest | A profile of kind `guest` is created and removed when the guest session ends. Any left behind by a crash are removed at the next start. |

A capture is written to disk before its attempt row. The row is written in one transaction
with its attempt parts.

### 4.17 Simulated learners

Tuning the settings on a real learner would take months, so the model is first exercised
against profiles of kind `simulated`.

- **Ground truth deliberately unlike the memory engine.** Each simulated learner has a
  hidden strength per node and skill with its own forgetting law, and the chance of getting
  a whole right depends on the hidden strength of its parts. Testing the engine against a
  copy of itself would prove nothing, and the engine's own simulator has no graph.
- **Behaviour**: guesses succeed at each exercise's declared chance; response time is drawn
  from a spread whose centre shortens as hidden strength grows; a share of answers are
  attention lapses.
- **Starting points**: zero; strong oral and no reading or writing; a general level with
  one technical field already known.
- **Interface**: a simulated learner uses the same commands as the app, so the whole chain
  is exercised.
- **Measured**: true retention at a later test, questions per item learned, whether the
  allowance settles or oscillates, the longest any item waited as a candidate, how fast the
  edge is found, and how well shown confidence matches hidden strength.

### 4.18 Settings and starting values

Kept in one place in code and overridable per profile. All are starting values.

| Setting | Start | Used in |
|---|---|---|
| `target_retention` | 0.90 | 4.3 |
| `refit_min_reviews`, `refit_days` | 1000, 30 | 4.3 |
| `known_guess_limit` | 0.01 | 4.4 |
| `settle_days` | 4 | 2.2 |
| `easy_pace`, `good_pace`, `good_marks` | 1.2, 2.5, 2 | 4.2 |
| `mark_penalty` | 0.25 | 4.5 |
| `fluency_smoothing` | 0.4 | 4.5 |
| `fluent_percentile`, `fluent_window`, `fluent_min` | 20, 200, 30 | 4.5 |
| `fluency_base_days` | 30 | 4.5 |
| `indirect_half_life` | 30 days | 4.6 |
| `indirect_gain` | 0.5 | 4.6 |
| `inferred_passes`, `inferred_credit`, `inferred_hop` | 2, 0.6, 0.8 | 4.6 |
| `fluency_floor` | 0.5 | 4.7 |
| `step_shaky`, `step_fluent` | 0.5, 0.8 | 4.7 |
| Allowances: start, floor, ceiling | 3/3/3, 1/1/2, 5/5/5 | 4.8 |
| `recall_low`, `recall_high`, `recall_smoothing`, `recall_days` | 0.80, 0.90, 0.2, 14 | 4.8 |
| `unsettled_max` | 40 | 4.8 |
| `age_gain`, `route_bonus` | To be set in simulation | 4.9 |
| `phrase_read_floor` | 0.6 | 4.9 |
| `destination_share` | 0.4 | 4.9 |
| `edge_bracket`, `edge_max_checks` | 20, 12 | 4.10 |
| `prior_skip` | 0.1 | 4.10 |
| `due_suggest`, `repeat_gap` | 10, 5 | 4.11 |

### 4.19 The shared example

- **First run.** A profile is created silently. Three cold checks, one per family, are each
  answered "don't know". The search stops at zero.
- **First loop.** The best candidate per unit of cost in tier 1 pulls in what relates to it.
  Suppose the loop is 女, 子 and 好. Cost: three shapes; the sounds of the words among them;
  the meanings woman, child and good. That fits 3/3/3. Items come back parts first: 女, 子,
  then 好.
- **Teaching.** The lesson engine introduces each, has the learner say and write it, and
  records `introduced` for each node. First tries in this loop are graded at most `good`.
- **A handwritten answer.** Later in the loop the learner hears 好 and writes it. First try,
  correct, but with a long pause before the fourth stroke and one undone stroke. Grade:
  `hard` or `good` depending on pace. The memory state for `char:好`, `write` is created.
  `guess_left` drops to almost zero, but the status stays `introduced` until a correct answer
  on a second day.
- **Indirect evidence.** The scorer's part scores are high for the 女 strokes and low for
  the 子 strokes. `char:女`, `write` gains credit; `char:子`, `write` loses some. The answer
  also gives `word:好:hao3`, `read` a little credit.
- **Follow-up.** Had the answer been wrong with 子 as the weak part, the follow-up would be
  子 alone.
- **Next day.** `char:好`, `write` is due early because the grade was not `easy`. A clean,
  quick answer makes it `known`, gives a fluency observation near the learner's fluent pace,
  and the item's colour moves toward green. It stays unsettled until its stability passes
  `settle_days`.
- **Phrase loop.** Once 你, 好 and 吗 are read with confidence, the phrase 你好吗 becomes
  eligible as the one new thing "question with 吗". It costs one meaning.
- **A learner who is not at zero.** They pass the oral check, and the search runs outward
  through the oral family until it brackets their edge. Words before it become `inferred`
  for `listen`. Their `write` checks fail at once, so writing starts from zero while
  listening is only verified.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| `fsrs` crate 7.0.0 for the memory engine | Maintained reference implementation; BSD-3-Clause; no machine-learning framework since 7.0.0; runs both parameter forms; includes fitting | Research pass, crate pages | Implement the published formulas directly. The scheduler-only crate found is two versions behind. |
| Engine state stored as plain columns | The crate's state type is not reported to support loading from storage directly | Research pass | None needed |
| Fitting inside the Rust core, in the background | The crate ships its own fitting routine, so no Python is needed at run time | Research pass | Fit offline with the Python tools, which are confirmed for the 21-parameter form only |
| `rusqlite` with bundled SQLite, plus `rusqlite_migration` | One file per profile; backup mechanism for duplicate; migrations keyed on the database's own version number | Research pass: versions 0.43 and 2.9, which must be pinned together | `VACUUM INTO` for copying |
| UUID version 7 for IDs | Sortable by time, unique across profiles | `uuid` crate has a `v7` feature | None needed |
| Tauri's per-app data folder | Standard location, one call | Research pass | None needed |

Exact function names in these crates are confirmed when the project is scaffolded.

## 6. Failure cases

| Case | What happens |
|---|---|
| `user.db` is missing or unreadable | The profile is listed as damaged and is not opened. Captures are untouched. The learner can import an export. |
| A migration fails | The pre-migration backup is restored and the profile stays on the old schema, unopened, with an error. |
| Derived tables are stale or missing | Rebuilt by replay before use. |
| A capture cannot be written | The attempt is recorded with no capture and marked so. It can never be rescored. |
| No scorer can run (speech service down) | The attempt is stored unscored. No evidence is drawn. The skill stays unverified until it is scored later. |
| The clock moves backwards | Elapsed times are floored at zero and the session is flagged. |
| Content changes under a profile | State for retired nodes is kept and hidden. New nodes start `unmet`. Replay runs. |
| A refit predicts worse than the current parameters | It is discarded. Nothing changes. |
| The allowance cannot fit any candidate | The cheapest candidate is offered alone. A loop is never refused. |
| A guest session ends abnormally | The guest folder is removed at the next start. |
| The disk is full | The attempt is refused with an error before the question is marked answered. Nothing is half-written. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| The indirect weights help more than they mislead | Simulated learners with part dependence, with and without indirect evidence | Lower the weights, or drop a flow entirely |
| The allowance rule settles instead of oscillating | Allowance traces from simulated learners at three ability levels | Wider recall band or slower smoothing |
| The fluency model (own fast end as the bar, doubling time for fade) matches real behaviour | Real traces once they exist | Refit its two settings; the stored record does not change |
| Default engine parameters are tolerable for writing and speaking, which differ from flashcards | Calibration of predicted against simulated, then real, recall per family | Earlier refit, or hand-set starting parameters per family |
| One thousand reviews per family is enough to refit | The held-out comparison itself decides each time | The refit is simply not adopted |
| The edge search finds a real edge on a path that is not a simple difficulty order | Simulated learners with uneven prior knowledge | More checks, or search per region instead of per family |
| Response time on a trackpad is steady enough to separate `easy` from `good` | Spread of the learner's own times on known items | Widen the bands, or use marks only |
| A wide picture field is practical on screen with clear pictures | File 07's design | Rely on matching exercises and second-day repeats |
| The crate's interface is as reported (fractional days, both parameter forms, built-in fitting) | Scaffold | The fallback in section 5 |

## 8. Build steps and acceptance checks

1. **Profile store.** Create, duplicate, export and import. An exported and re-imported
   profile replays to identical derived state. A guest folder left behind is removed at
   start. A failed migration leaves the original intact.
2. **Lasting record.** Attempts, parts, events. A second write to the same attempt is
   rejected. A capture exists on disk before its row does.
3. **Replay.** Replaying the same record twice gives identical derived tables. Deleting the
   derived tables and reopening restores them.
4. **Interpretation and memory.** A wrong fast answer gives `again`. A slow correct answer
   gives `hard`. Only first tries reach the engine. A first try in the introducing loop is
   never `easy`.
5. **Known status.** Two correct answers on a four-choice exercise do not make an item
   known; two on a twelve-picture field on different days do. One clean handwritten answer
   does not, until the second day. A wrong answer resets `guess_left`.
6. **Fluency.** As a simulated learner speeds up, their fluent pace moves and the fluency of
   an unpractised item falls. Fluency of an idle item decays, more slowly for one with many
   fluent answers.
7. **Indirect evidence.** Writing 好 with a strong 女 and weak 子 raises credit on one and
   lowers it on the other. A direct answer on a node zeroes its credit. No indirect evidence
   appears in the history used for fitting. Passing a far item twice marks its unmet parts
   `inferred`; failing it afterwards removes that.
8. **Confidence.** A perfectly remembered, very slow item shows `fluency_floor`. The three
   family views differ for a learner with strong listening and no writing. Roll-ups return
   coverage and strength separately.
9. **Allowance and path, on simulated learners.** The allowance stays within its limits and
   settles. No candidate waits beyond a bound set from `age_gain`. Every ready tier-1 node
   is met before tier-2 candidates appear, except on a destination route. No loop contains
   an element that is neither known, inferred, nor being introduced.
10. **Phrase loops.** No phrase is offered with an unmet character. Each brings exactly one
    unmet word or pattern.
11. **Cold checks.** A zero-knowledge learner reaches the first loop after three answers. A
    learner with strong oral knowledge has the oral edge bracketed within
    `edge_max_checks`, and is taught writing from zero.
12. **Proposals and review.** `learner_propose` and `learner_request_loop` always return
    something. The review stream reports the boundary between due and extra. A learner who
    never reviews is never blocked, and their loops shrink to the floor.
13. **Refit.** A parameter set that predicts the newest fifth worse is not adopted. Adoption
    triggers a replay.

## 9. Carried forward

- **File 03**: precise definitions of pause, undone stroke and restart for handwriting, and
  per-part scores in the outline of file 00 section 5.7.
- **File 05**: clips for sounds and for phrases, as well as words.
- **File 06**: per-syllable scores for spoken words, and which of two sounds was produced
  when the wrong one was, so that tone and consonant mix-ups can be recorded.
- **File 07**: the exercise catalogue with pass mark, guess chance, signals and unit time for
  each type; wide picture fields and matching exercises; the opening cold checks; symbols and
  Mandarin labels for controls; presentation of follow-ups, picture strips and contrasts.
- **File 08**: the three family views and the combined one; a distinct look for `inferred`
  and for not yet met; attempting any node from the map; setting destinations and showing
  routes.
- **File 09**: cold checks on entering a field, where English may serve as the meaning side.

## 10. Change log

- First draft, written after four rounds of design questions and two research passes.
