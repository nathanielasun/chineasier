# 07 Lesson engine

Shared names come from [00-contracts.md](00-contracts.md). What to teach next, and what an
answer means, are decided in [02-learner-model.md](02-learner-model.md). Pictures, strokes,
earlier forms and phrases come from [01-knowledge-graph.md](01-knowledge-graph.md). The
trackpad is read as [03-writing-pad.md](03-writing-pad.md) describes, characters are built
and spelled as in [04-character-input.md](04-character-input.md), clips are chosen by
[05-reference-audio.md](05-reference-audio.md), and the learner's voice is judged by
[06-pronunciation-scoring.md](06-pronunciation-scoring.md). This file defines what the
learner sees and does: how a new thing is introduced, every kind of exercise, how a loop
runs and how it is picked up again, every screen outside the map, and how the program
looks.

Decisions taken for this module:

| Topic | Decision |
|---|---|
| What opens | One quiet screen: the next loop, shown as the pictures of the words it would teach, and review. Return starts the one suggested. The map is a tool for seeing what you know. It is one key away and is never the first thing shown. |
| Keys | The program is worked from the keyboard and from the surface of the trackpad. That also keeps English off the screen. |
| The unit of study | The loop. There is no daily goal and no session length. A short closing screen shows the loop's items in their colours, and then the next offer. |
| Length | A loop is about ten minutes: about three words early on, five later. The real times are worked out from the record. |
| Choosing | No pointer in a lesson. A choice is made by touching the trackpad where the thing is: touch, slide, lift. Keys do the rest. A click of a mouse is the fallback. |
| Instructions | Shown, never written. Each way of answering is played once as an example, and one key plays it again. |
| Sound | No sound effects. The only sounds are Mandarin. |
| Coming back | A loop left unfinished resumes within half an hour (`session_gap`). After that it is closed and its loose ends open the next one. What was taught before the break may have gone, so the loop asks before it goes on, shows again what was missed, and takes on nothing new if most of it was (4.11). To be looked at again in use. |
| First question | A few turns after a word is introduced, wherever the loop has something else to show or ask in between. An answer given sooner is graded as partly an echo (4.9). |
| An unclear picture | A key shows more: other pictures of the same thing, what it is a kind of, and the nearest things it is not. The picture can be marked for review. No English. |
| A word's pictures | When a word is first taught, every approved picture of its meaning is shown together, up to three (4.7). A question that shows the word's picture shows one of them, in turn (4.5). |
| A guess first | Only where a word's parts are already known, and it never counts. A wrong guess must leave the right answer stronger: the answer is shown at once, and the picture wrongly chosen is handed back to its own word (4.8). |
| A new character | Watched once, traced once, written once with guidance, then only from memory, with the character in grey to trace again after a miss. A finger on a trackpad may slip more often than a pen does, so that is measured (hands-on test 5). |
| The look | Paper, ink, one blue for the program's hand, and the confidence scale. A brush-style script for Chinese and Gentium for Latin. The stage is the trackpad. |
| Origins | Real earlier forms: the picture, then the oracle-bone form, then the seal form, then the modern character written stroke by stroke. No morphing between shapes, and nothing invented. |

Settled from the research without a question, and listed so that nothing is silent:

| Topic | What was settled | On what |
|---|---|---|
| Order of an introduction | Sound with the pictures first and no character. Then the character alone. Then the two together. | In the one direct test, characters shown while a spoken word was being learned never helped and sometimes hurt. A character shown before its sound was learned faster than both at once. |
| Nothing in an introduction is a question | A sound repeated as it is first heard is practice. Its first question comes later in the loop. | An answer given moments after a thing is shown is an echo of it. |
| Recognition | Choosing among up to eight pictures, set around the centre of the stage. Three right answers on eight prove a skill. Matching is not used as evidence (4.5). | The guess rule of file 00. Research: plausible wrong choices with feedback teach, and implausible ones inflate scores. |
| Every question ends on the right answer | Right or wrong, the answer is shown and heard before the next step. A cold check is the exception (4.6). | Showing the answer after an error is among the best-supported findings; right-or-wrong alone corrects little. |
| Grammar | Phrases set against each other, with a choice that turns on the pattern's word. No explanation. | Structured practice did as well as practice with explanation in several studies. Explicit teaching still did better overall, which is recorded as a risk in section 7. |
| The close of a loop | Its last question is an easy one. | An easier closing stretch made a hard session one that people chose to repeat. |
| What a spoken answer shows | Its tones, and not which word was said. Its guess chance is declared accordingly (4.4). | File 06 judges tone alone until its sound scorer is proven. |
| Where a loop stands | Worked out from the record, not saved apart. | The web view can be reloaded under the lesson at any time (section 5). |

Three words are used in one sense throughout this file:

- **A run** is what the learner starts: from the opening screen a loop, a review, the
  opening checks, a spelling lesson or a reading (file 09), and from the map one node they
  opened themselves.
- **A step** is one thing put on the stage (3.2).
- **A turn** is the unit a loop is counted in: one item's whole introduction, or one
  question with its tries and its follow-up (4.9).

## 1. Purpose and boundaries

**Owns**

- The `lesson` crate: what a run does next, worked out from what file 02 proposes and
  from the record.
- The exercise catalogue: for each type its prompt, how it is answered, the skill it is
  evidence for, its pass mark, its guess chance, the signals it produces and its unit of
  work.
- The scripts by which a word, a character, a part, a sound and a pattern are introduced.
- Running one question: its tries, the confirmation, the follow-up, and everything that is
  written into the attempt apart from the scorer's result.
- A run on screen: the offer, a loop, review, the opening checks, a spelling lesson,
  pausing, resuming, and what becomes of a loop that was left.
- Every screen outside the map and the detail view of one item, and the visual direction
  for all screens, those two included.
- The examples that stand in for written instructions.
- The settings screens for every module's preferences, and the credits.

**Leaves to others**

- Which items a loop holds, what is reviewed, and what any answer means (file 02).
- Scoring handwriting, built characters, spellings and speech (files 03, 04 and 06).
- Which clip is played (file 05).
- The pictures, strokes, earlier forms, phrases and contrasts themselves (file 01).
- The map, the detail view of one item, and starting over on part of the graph (file
  08).
- Technical terms and their English, and the passages of a reading: which passage is
  given, what is asked on it, and what a touch on one of its words opens (file 09).

## 2. Data it owns

This module adds no table. What it owns is the shape of what it writes into records that
other files define, three preferences, and what ships inside the app.

### 2.1 What it writes into an attempt

The lesson engine fills the attempt record of file 00 section 6, except for the scorer's
own fields (`score`, `correct`, `scorer`, `scorer_version`, `detail`, and the parts) and
for `session_id` and `content_version`, which file 02 stamps as it stores the row. Two of
the fields have a shape that is fixed here.

**`prompt`** records what was shown and played, with the core's scoring data. In this
example the learner hears 女 and chooses its picture.

```json
{
  "pictures": [],
  "written": null,
  "word": null,
  "phrase": null,
  "phrase_target": null,
  "clips": [ { "asset": "3f9c21aa04be7d55", "voice": "chaowen", "pace": "careful",
               "speed": 1, "at": 0, "replay": false } ],
  "reference": null,
  "expected": null,
  "field": { "layout": "ring", "places": [
      { "place": "NW", "concept": "concept:c000017", "asset": "9a41c0de77b2f310",
        "node": "word:好:hao3" },
      { "place": "E",  "concept": "concept:c000042", "asset": "5be0177c2d90aa41",
        "node": "word:女:nv3" },
      { "place": "S",  "concept": "concept:c000108", "asset": "c27d5e9014ab63f0",
        "node": "char:子" } ],
      "answer": "E", "target": "word:女:nv3" },
  "for": null,
  "against": null,
  "recap": null,
  "passage": null,
  "said": null,
  "closing": false
}
```

| Field | Meaning |
|---|---|
| `pictures` | Prompt pictures, each as `{ concept, asset, target }`. `target` is the node the picture cues, for a picture that cues the direct answer, and null for an incidental one. A spoken or written prompt may have an empty list. For a technical term the entry's `asset` is null, and the entry has one field more, `shown_english`: the string that stood where the picture would, which is the term's shown English with its marks (file 09 sections 4.5 and 4.6). |
| `written` | The characters shown as the prompt, as text, or null. A phrase with a word left out is written with one `□` for each character of the gap. |
| `word` | When the node is a character and the question was put through a word, the word that was asked for (file 00). A character cued by the picture of its one-character word is asked through that word, the one whose first meaning the picture shows: file 02 reads it to tell which rung of the writing ladder a check answered (its section 4.11). Otherwise null. |
| `phrase` | The phrase the question was asked through, or null. |
| `phrase_target` | For a word asked inside a phrase, `{ word, ord, char_index }`, as file 02's context names them (its section 3.5), with `char_index` null except in a gap build. Where the node is a character, `word` above holds the same word. Null for a whole-phrase choice and for prompts without a phrase target. |
| `clips` | Every clip played up to the answer, in order, each as `{ asset, voice, pace, speed, at, replay }`: its asset, its voice and its pace written out (file 05), the speed it played at, the time it started in milliseconds from the start of the prompt, and whether the learner asked for it. `speed` is 1 for a clip played as it was made. Where a reading played the clip stretched, it is the speed that file 05's `audio_stretched` returned for that play (file 09 section 4.16), which is 1 again where the sound could not be stretched. |
| `reference` | For a spoken answer, the clip it is to be compared with, as `{ asset, voice, pace }`. It is the clip last heard before the take that was kept, or, where the question played none, the clip of 4.15. The voice and the pace are written out because a later build may no longer hold the clip, and a rescore then needs them to choose the clip that stands in (file 06). Null for any other answer. |
| `expected` | The saved speech specification from file 06 section 3.2, including utterance kind, accepted readings, judged positions and reference. Its judged positions come from `phrase_target` where applicable. This is core-only scoring data. Null for other exercises. |
| `field` | The layout, which is `ring`, or `page` for a question on a passage (4.1), its places, the correct place as `answer`, and the expected learner node as `target`. Each entry of `places` has its `place` and what stands there: a picture's `concept` and `asset`; a strip's `phrase`; a sound tile's `clip`, as `{ asset, voice, pace }`; a pitch shape's `tone`, from 1 to 4; or, on a page, a written choice's `text`. A technical term stands as a picture does, with its `concept`, a null `asset`, and `shown_english`, the string that stood there: in a ring, the term's English without its marks (file 09 section 4.6). It also records `node` for mix-up attribution when an identifiable learner node applies. For a picture this is the named word of that first meaning or the character or part represented. For a strip it is the strip's pattern, if any. For a sound tile it is the tile's sound. For a pitch shape it is the built sound with the asked syllable and that shape's tone, where the build has one and the learner has met it: a mix-up is drilled by setting the two side by side (4.6), and a sound never met is not played there. A cold distractor or other unattributed place has a null node. So has every place of a question on a passage, whose `target` is null as well, so that nothing there is read as a mix-up. A field stays fixed for every try and is null for written, built, typed or spoken answers. A built response holds its own palette (file 04). |
| `for` | For a check, a follow-up or the drill of a mix-up that is put through a whole containing the node (file 02), the node it was made for. In a `build` asked again after a wrong piece, that is the piece expected. The attempt's `node_id` is then that whole. The lesson engine reads it back when it works out where a loop stands (4.11). Otherwise null. |
| `against` | For a question asked straight after two things were set side by side, the node the answer was set beside. That is a question after a `pair` step, in a follow-up or in the drill of a mix-up in review, and also the `build` or `spell` that follows file 04's showing of one piece beside another, or of two sounds heard and spelled together (4.6, 4.13). In a `build` asked again after a wrong piece, that is the piece given. File 02 reads it, with `for` or else the attempt's own node, to know which pair has been drilled. Otherwise null. |
| `recap` | For a recap question, `{ recap, item }`: the ID that `learner_mark_recap` returned, and the loop item the question counts for. The item ID can differ from the node being tested. Null otherwise. |
| `passage` | For a question on a passage, `{ passage, question, rests_on, words }`: the passage, the question's `ord`, the sentences it rests on and the words a right answer credits, as file 09 section 4.19 defines them. Null otherwise. |
| `said` | For a sentence read aloud, the words asked for, each as `{ word, ord, guess_chance }`, `ord` being the `ord` of the word's item in the sentence (file 09 section 4.20). Null otherwise. |
| `closing` | True for a loop's closing question (4.9), false for every other. The lesson engine reads it back when it works out where a loop stands, so that a closing question already answered is never asked twice. |

**`response`**, for an answer given by choosing:

```json
{ "place": "E",
  "touches": [ { "t": 1320, "lit": ["W", "NW"], "lift": "centre" },
               { "t": 2950, "lit": ["E"], "lift": "E" } ] }
```

| Field | Meaning |
|---|---|
| `place` | The place that was lit when the finger lifted to choose (4.3). |
| `touches` | Every touch of the answer in order: when it began, in milliseconds from the start of the prompt, the places it lit, and as `lift` the place under its last sample before the lift (4.3). That is the place lit at that moment, or `centre`, which is never among the places lit, since it is never a choice (4.1). A touch whose `lift` is `centre`, or a place with nothing in it, chose nothing. A click or a digit key is listed like a touch, with the one place it chose as both. A touch the system cancelled is listed with `lift` set to `cancelled`, and counts for nothing (4.3). For sound tiles a touch also lists, as `heard`, the places whose clips it played (4.3). |

"Don't know" is `{ "dont_know": true }`. The attempt then has `correct` 0, with no score
and no scorer. A handwritten or spoken "don't know" is recorded by the pad and the
microphone, as files 03 and 06 lay down.

A choice is scored by the lesson engine itself. The scorer is `lesson.pick`, version
`1.0`. The score is 1 when the place chosen is the one the prompt names as the field's
`answer`, and 0 otherwise. Its `detail` is `{ target, chosen }`: the saved `field.target`
and the chosen place's `node`. File 02 reads those two IDs as the mix-up pair (its section
4.13). The rest of the installed graph is irrelevant to replay of this result. The live
web view receives the places for drawing. The answer key stays in the core until feedback.

A built answer's `response` is file 04's. The lesson engine puts its `steps` together from
the touches and keys it is sent.

### 2.2 What it adds to a loop's end

`learner_end_loop(loop, completed, left_out)`. `left_out` names the items the loop was to
introduce and did not (4.11). File 02 stores it in the `loop_ended` event, and those items
are candidates again (file 02 section 4.10).

The length of a loop is not passed. File 02 works it out from the times of the loop's own
rows, leaving out any long gap, in its tool `learner loops`. That is how the real times
that the fourth decision asks for are kept.

### 2.3 Preferences

Read and changed through file 02's preference commands, like every other setting of a
profile.

| Key | Values |
|---|---|
| `lesson.guess` | `on` (the default) or `off`. Off, no item opens with a guess (4.8). |
| `lesson.grid` | `off` (the default) or `on`. On, the writing square shows a practice grid (file 03 section 4.3). |
| `lesson.motion` | `system` (the default) or `reduced`. |

The settings screen also shows the preferences of files 03, 04, 05, 06, 08 and 09, which
stay theirs (4.21). A night theme, when it is designed, adds a preference of its own (4.20).

### 2.4 Inside the app

| Thing | Holds |
|---|---|
| Two typefaces | The Chinese and the Latin face of 4.20, each with its licence file. |
| The symbols | One small set of line drawings for the controls (4.20). |
| The table of controls | Which Mandarin word may stand on which control once the learner knows it (4.18). |
| The examples | One for each way of answering: a short script of touches and keys that the stage plays without sound (4.12). |

None of these is content. They are the same for every learner and every build of the
content.

### 2.5 Settings

Every number in this file that is called a setting is a named starting value in section
4.23.

## 3. Interfaces

### 3.1 Lesson commands (UI to Rust)

The state of a lesson is held in the Rust core. The web view draws what it is told and
reports what happened. It decides nothing about what comes next.

| Command | Does |
|---|---|
| `lesson_offer()` | The opening offer built from `learner_propose`, the available activities, their suggestion, the resumable loop if any, and the last known trackpad proportions. Review availability includes playable extra practice. It first closes a loop that was left for longer than `session_gap`, or that was begun under another content or app version (4.11), and asks file 02 for its proposal after that, so that the proposal already counts the loop's items. |
| `lesson_start(what, rect)` | Starts `loop`, `review`, `checks`, `spelling`, `reading` (file 09 section 4.18), or a free check identified by `{ node, skill }`. Recheck availability before taking the pad. Resume a resumable loop. For an absent loop return the refreshed offer and the model's `waiting` or `all_met` reason. For an available run, take the pad for `rect`, prepare speech where needed and return the first step. |
| `lesson_step()` | The step in hand, in full (3.2), or null where no run is on the screen. It may be asked at any time and changes nothing. It is how the screen is rebuilt after the web view reloads. |
| `lesson_shown(step, times)` | Reports when the prompt appeared and each clip started and ended. For a spelling step, a report with `spelling_visible_at` acknowledges that all of the spelling was drawn. For the current step only, this calls the idempotent `learner_mark_spelled`. |
| `lesson_pick(step, place, at)` | A choice made without the trackpad: a click with a mouse, or a digit key (4.3). A choice made by touch needs no command: the core reads the touches itself. Returns the step now in hand, or the offer where the run has ended. |
| `lesson_key(step, action, at)` | One of the action keys of 4.2. Returns as `lesson_pick` does. |
| `lesson_typed(step, keys)` | The keys of a typed spelling with their times, for the exercise of file 04. The core puts the response together from them. Returns as `lesson_pick` does. |
| `lesson_resume(rect)` | Lifts a pause, taking the trackpad again. Where the loop was closed in the meantime (4.11), it returns the opening screen's offer instead of a step. |
| `lesson_leave()` | Leaves the run. Nothing is ended by it (4.11). |
| `lesson_more(step, place?)` | The pictures for "show more" (4.18): for the picture at that place of the step in hand, or, with no place, for the one concept whose picture or pictures the step shows. The core knows which concept the picture is of, so nothing has to be looked up from an asset. |
| `lesson_flag(node, asset?)` | Marks a picture, a clip or an earlier form as seeming wrong, or, with no asset, a character's strokes. Passed to `learner_flag`. In a reading `node` may be a sentence's phrase ID, with no asset: the sentence is then marked as a text, through `learner_flag_text` (file 09 section 4.12). |
| `lesson_example(example)` | One of the examples, as a step of the kind `example`, for the key card to play again (4.18). The step in hand stays as it is. |
| `lesson_clock()` | The core's time in milliseconds, for the round trip that measures how far the web view's clock stands from it (4.22). |
| `lesson_summary()` | What the closing screen shows (4.17). |
| `lesson_credits()` | What the credits page shows (4.21): file 01's `credits`, file 05's `audio_credits`, and the app's own list. The web view opens no database, so this is how the page gets them. |

Two more commands serve the settings screen and the stage's layout: `settings_get(key)`
and `settings_set(key, value)`. They read and write the installation's `settings.json`
(file 00 section 8). Its keys are `microphone` and `output`, each a device's name;
`trackpad`, the size of the one last used, as `{ width_mm, height_mm }`; `window`, as `{
x, y, w, h }`; `last_profile`, a profile ID; and `speech_command`, the command that starts
the speech service. A key not yet set is null. `settings_set` returns nothing, and refuses
a key that is not one of these. The Rust core is its only writer. A profile's own
preferences go through file 02 instead.

**Shapes.** A field that does not apply is null. A place is one of the ring's eight, or
`centre` (4.1). In the rows the places are `T1` to `T6` along the top and `B1` to `B6`
along the bottom, each from the left. On a page the four places of the choices are `B1` to
`B4`, from the left.

- `what`, of `lesson_start`, is `loop`, `review`, `checks`, `spelling`, `reading` or `{
  node, skill }`, where `skill` may be null as file 02's `learner_cold_check` allows.
  `rect` is as file 03's `pad_enter` takes it.
- `lesson_start` and `lesson_resume` return `{ step }`, or `{ offer, reason }` where no
  step could be started. The reason is file 02's: `all_met` or `waiting` for a loop,
  `not_ready`, `no_host` or `shared_meaning` for a node. It is `unplayable` where nothing
  of the run can be played, and null where a loop was closed during a pause.
- `times`, of `lesson_shown`, is `{ offset, shown_at, clips, spelling_visible_at }`, in
  the web view's own time. `offset` is the number of milliseconds to add to reach the
  core's time, as last measured (4.22), and the core converts every time the web view
  reports with it. `clips` has `{ asset, started_at, ended_at }` for each clip played so
  far, with `ended_at` null while it plays, so a step is reported again as its clips end.
- `lesson_pick`, `lesson_key` and `lesson_typed` return `{ step }`: the step now in hand,
  which is the same one where the report ended nothing. Where the report ended the run and
  no closing screen follows (4.13), they return `{ offer, ended }` instead. `offer` is the
  opening screen's, as `lesson_offer` returns it. `ended` is null, except after a run
  begun on one node, where it is `{ node, correct }`: `correct` is the verdict of the
  first try, true or false, or null for an answer that came back unscored. The web view
  goes back to the map, which then knows whether to ask file 02 for the route.
- `at`, of `lesson_pick` and `lesson_key`, is the time of the click or the key press,
  in the web view's own time (4.22).
- `action`, of `lesson_key`, names an action of 4.2: `go_on`, `again`, `remove`, `clear`,
  `divide`, `dont_know`, `more`, `hear_self`, `mark`, `card`, `slower`, `faster` or
  `escape`. The web view turns a key into its action, by position or, in a typing context,
  by the character it types (file 04 section 4.13).
- `keys`, of `lesson_typed`, is the keys pressed since the last report, each as
  `{ t, key }` in the web view's own time. In the stored response `t` is counted from
  the start of the prompt (file 04 section 2.3).
- `lesson_more` returns `{ same, kind, others }`: lists of pictures as `{ concept, asset
  }`, with at most one in `kind` (4.18).
- `example`, of `lesson_example`, is `ring`, `shapes`, `tiles`, `pad`, `build`, `speak`,
  `gap`, `typing` or `page`, in the order of the table of 4.12. It returns `{ step }`.
  That step is not put in hand, and nothing is reported for it. An example that a run
  plays before a first use is an ordinary step of the run, and needs no call.
- `lesson_summary()` returns `{ items, offer }`. Each item is `{ item, written, picture,
  phrase, tone, ear, eye, hand }`: `written` is its written form as text, the first
  phrase's text for a pattern, or null for a sound; `picture` is `{ concept, asset }`,
  with `asset` null and `shown_english` added for a technical term as in 2.1, or null for
  a grammar word, a pattern, a sound or a piece with no picture; `phrase`, for a pattern,
  is its first phrase's words in order, each as a `picture` entry or null for a grammar
  word, and null otherwise; `tone`, for a sound, is 1 to 5, and null otherwise; and `ear`,
  `eye` and `hand` are file 02's values for the `oral`, `reading` and `writing` families,
  each null where the family does not apply (4.17). `offer` is as `lesson_offer` returns
  it.
- `lesson_leave`, `lesson_flag` and `lesson_shown` return nothing. `asset`, of
  `lesson_flag`, is null for a character's strokes and for a sentence.
- `lesson_credits()` returns `{ sources, media, voices, app, content_version }`. The first
  two are the lists of file 01's `credits` and the third is the list of file 05's
  `audio_credits`, each as its own file returns it. `app` is the app's own list, with each
  entry as `{ name, licence, attribution }`. `content_version` is file 01's, which the
  About page shows (4.21).

**The offer**, which `lesson_offer()` returns:

| Field | Shape | Meaning |
|---|---|---|
| `loop` | file 02's loop, as `learner_propose` previews it, or null | The loop on offer. |
| `loop_shows` | list of `{ item, picture, phrase, taught }` | What the left half draws for each item. `picture` is a word's picture as `{ concept, asset }`, and null for a grammar word or a technical term, each of which is drawn as the later mark (4.12). `phrase` is null for a word, and for a pattern the pictures of its first phrase's words in order, each as `{ concept, asset }`, or null for a grammar word or a technical term. `taught` says, for a loop that can be resumed, whether the item was taught already. |
| `loop_reason` | `all_met`, `waiting` or null | Why there is no loop (file 02). |
| `resume` | boolean | Whether the loop on offer is one that was left and can be resumed. |
| `review` | `owed`, `extra` or null | What a review started now would be (4.13). Null where nothing in it can be played, and while `checks` is true: a new profile's stream holds only the checks of the search, and they are offered as themselves (4.12). |
| `squares` | list of `{ node, value }` | The owed offers that can be played, at most `offer_squares`, each with file 02's combined value. |
| `more_owed` | boolean | Whether more is owed than the squares show, so that the row fades. |
| `unsettled` | list of `{ node, value }` | The unsettled nodes, while pressure is high, each with the same combined value, from `learner_confidence_map`. Otherwise empty. |
| `checks`, `spelling` | boolean each | `checks` is true on a new profile, where nothing has been met, while a check of the edge search can be played: that is when file 02 can suggest `checks`. `spelling` says whether a spelling lesson can be played. |
| `reading` | `{ introduces }`, or null | The reading on offer (file 09 section 4.24), or null where no passage can be given. `introduces` is true where it would introduce a term of an open field. |
| `selected` | `loop`, `review`, `checks`, `spelling` or null | The offer selected when the screen opens (4.12). A reading is on offer without ever being the one selected. |
| `stage` | `{ width_mm, height_mm }` | The trackpad's size as last known. |

Events: `lesson:step`, when the step in hand changes without the web view having asked, as
when a touch chooses or the microphone closes and the verdict arrives; `lesson:busy`, when
scoring has passed `busy_after_ms` (file 06), or when a step is waiting for its pictures
and clips. `lesson:step` carries what a report returns (above): `{ step }` with the new
step in full, or `{ offer, ended }` where the run has ended. `lesson:busy` carries `{
step, why }`, with the ID of the step in hand and `scoring` or `loading`, and holds until
the next step arrives, as that event or as a command's return.

**Every report names the step it belongs to.** One that names a step no longer in hand is
ignored. A late key, click or clip can then never land on the step after the one it was
meant for. The core takes reports one at a time, in the order the web view sent them. The
ID does not guard a step that changes while it keeps its ID (3.2): a choice sent before
the web view has drawn such a change names a place of the earlier layout. What is done if
that is ever seen is on the README's list for the build.

The pad's and the microphone's own commands stay as files 03 and 06 define them. In a
lesson the web view opens their live channels, `pad_stream` and `voice_stream`, to draw
the ink and the level. It sends every key to `lesson_key`, except a digit that chooses,
which goes to `lesson_pick`, and the keys of a typed spelling, which go to
`lesson_typed`. The lesson engine makes the other calls itself inside the core:
`pad_begin`, `pad_next`, `pad_finish`, `voice_begin`, `voice_end` and the rest. The order
of work of one answer then never depends on the web view being there.

### 3.2 The step

A step is the one thing the web view is ever told to show. `lesson_step` returns it:

| Field | Shape | Meaning |
|---|---|---|
| `step` | text | The step's ID, which every report names. A new try is a new step. |
| `kind` | a kind of the table below | |
| `item`, `node` | IDs, or null | The loop item and the node the step concerns. |
| `exercise` | an exercise type of 4.4, or null | For a `question`. |
| `layout` | `square`, `ring`, `rows` or `page` | How the stage is laid out (4.1). |
| `show` | by kind | What to draw: pictures, characters, strokes, a field's places, pitch shapes and marks, each as section 2.1 writes such an entry, and without a field's `answer`, `target` and `node`. |
| `clips` | list of `{ moment, clip, frames }` | What to play, in order: the moment's name (4.14), and its clip or its frames as file 05 returns them. |
| `waits` | `go_on`, `choice`, `pad`, `speech`, `build` or `typing` | The answer it waits for. A step that waits for speech as practice takes "go on" as well. |
| `keys` | list of action names (3.1) | The keys that act, for the band. |
| `ahead` | list of asset IDs | The pictures and clips that the next two turns may need (4.14), to be fetched while this step is on the screen. |
| `ink` | as file 03's `pad_strokes` returns, or null | For a writing step, the ink so far, so that a reloaded web view can draw what was already written. |

What `show` holds for each kind is settled with that kind's screen, and is on the README's
list for the build.

A step keeps its ID while its answer is being made. A diagram chosen, a slot divided, a
tile placed or taken back, a stroke undone: each changes the step's `layout`, `show` or
`ink`, and the changed step arrives under the same ID. In `{ step }` the name means the
whole step. As an argument, and in `lesson:busy`, it means the step's ID.

| Kind | What it is | Waits for |
|---|---|---|
| `example` | A way of answering played without sound, before its first use (4.12) | Go on |
| `meet` | A word's pictures and its sound, with no character (4.7) | Go on |
| `sound` | A new sound heard alone, and repeated as practice (4.7) | Speech, or go on |
| `repeat` | A word or a phrase said after the model, as practice | Speech, or go on |
| `say` | Something to say with nobody listening, where a spoken answer cannot be assessed (4.15) | Go on |
| `form` | A character alone | Go on |
| `origin` | The earlier forms of a character, then its strokes (4.7) | Go on |
| `parts` | A character's pieces pointed out in turn (4.7), or the words a technical term is made of (file 09 section 4.4) | Go on |
| `watch` | A character written stroke by stroke by the program, from file 03's `ink_reference` | Go on |
| `trace`, `guided` | The learner writes over the character in grey, then without it (file 03) | The pad |
| `bind` | Character, pictures and sound together. For a piece that is shown with a meaning and has no word the learner has met: the piece and its picture, with no sound (4.7). | Go on |
| `guess` | A guess before an item is taught (4.8) | A choice |
| `question` | One try at one question, by its exercise type (4.4) | A choice, the pad, speech, a build or typing |
| `correction` | What was wrong, shown on the answer (4.6, 4.15, 4.16). A wrong choice has no such step: the picture loses its colour and the next try is open at once. | Go on |
| `confirm` | The right answer, shown and heard (4.6) | Go on |
| `pair` | Two things that were taken for each other, each shown and heard in turn (4.6) | Go on |
| `strip`, `contrast` | A phrase with its pictures; two phrases set against each other (4.10) | Go on |
| `spelling`, `tones`, `sounds` | A word's spelling; tones as said beside tones as written; sound tiles with their spellings (4.13) | Go on |
| `page` | A passage on the stage, to be read (file 09 section 4.18) | Go on |
| `closing` | The run's items in their colours (4.17) | Go on |

A step that only shows something is not recorded. An item's introduction is recorded when
its last step ends, by `learner_mark_introduced`.

A step carries no English, and no spelling outside a spelling lesson, under the rule of
file 01 section 3.3. The one English a step may carry is a technical term's, where file 09
section 4.6 puts it. A sound is named by its node and its tone, and is drawn as a pitch
shape. In a spelling lesson a step carries what `spell_show` has allowed. Node IDs do
cross to the web view, and some hold a reading in their key. They cross as keys and are
never drawn: file 01's rule is about what is shown.

### 3.3 What this module calls

- The `graph` crate (file 01): `node`, `parts`, `pieces`, `hint`, `meanings`,
  `words_for`, `words_using`, `near`, `kinds`, `narrower`, `spelling`, `sounds`,
  `strokes`, `assets`, `frames`, `full_form`, `phrase`, `phrases_for`, `contrasts`,
  `close_sounds`, `hinted_by`, `credits` and `content_version` for the open loop and
  the About page.
- The learner model (file 02): `learner_propose`, `learner_request_loop`,
  `learner_review_next`, `learner_cold_check`, `learner_set_askable`, `learner_loop`,
  `learner_exercises_seen`, `learner_mark_introduced`, `learner_mark_recap`,
  `learner_finish_recap`, `learner_mark_spelled`, `learner_record_attempt`,
  `learner_end_loop`, `learner_confusables`, `learner_confidence`,
  `learner_confidence_map`, `learner_unsettled`, `learner_flag`, the preference commands
  and, from the settings screen, the profile commands.
- The pad (file 03): the pad commands of its section 3.1, `ink_score` and
  `ink_reference`.
- Building and spelling (file 04): `build_begin`, `build_score`, `build_reveal`,
  `spell_next`, `spell_show`, `spell_askable`, `spell_score`. Supply availability
  from the same checks used to prepare a question, without changing scheduler state.
- Audio (file 05): `audio_prompt`, `audio_replay`, `audio_model`, `audio_stretched`,
  `audio_voices`, `audio_credits`.
- Speech (file 06): the voice commands of its section 3.1, `speech_prepare`,
  `speech_can_score`, `speech_score`, `speech_rest`, `speech_status`, `speech_calibration`,
  `speech_set_sounds`.
- For technical terms and readings (file 09): the `graph` crate's `fields`, `field_terms`,
  `term`, `passages`, `passage` and `introducing`, and file 02's `learner_destinations`,
  `learner_readings`, `learner_mark_consulted` and `learner_flag_text`.

### 3.4 Order of work for one question

```
lesson_step → prompt on screen, clips played → lesson_shown
   → the answer: a touch read by the core, or a click or a key; the pad; the microphone;
     a build; typing
   → capture on disk, where there is one → the scorer → learner_record_attempt
   → correction, if the try was wrong → the next try, or confirm
   → the follow-up, if file 02 returned one → the next turn
```

A capture is on disk before anything is scored or stored, as file 02 requires.

## 4. Internal design

### 4.1 The stage

Everything in a lesson happens on one rectangle, the **stage**. It has the proportions of
the trackpad, read from the device: 127 by 77 mm on this laptop. It is the pad of file 03,
in use for the whole of a lesson and not only for writing. A spot on the trackpad is the
same spot on the stage.

The stage is laid out in one of three ways, and never two at once.

**The square and its wings**, for showing and for writing:

```
┌─────────┬──────────────────────────────┬─────────┐
│         │                              │         │
│  left   │            square            │  right  │
│  wing   │                              │  wing   │
│         │                              │         │
└─────────┴──────────────────────────────┴─────────┘
   0.197                0.606               0.197
```

- **The square** is the largest centred square, where a character is written (file 03
  section 4.3) and where the one large thing of a step is shown, or the pictures of a
  word in the steps by ear of its introduction (4.7).
- **The left wing** holds what a written question is about: the picture that prompts it.
  In a word's introduction it holds the word's pictures, one above another, in the last
  step and where they return after a character's pieces (4.7). **The right wing** holds
  what has been written: the characters of a word already done, each shrunk to a small
  mark.

**The ring**, for choosing and for building:

```
┌────────────────┬────────────────┬────────────────┐
│       NW       │       N        │       NE       │
├────────────────┼────────────────┼────────────────┤
│       W        │     centre     │       E        │
├────────────────┼────────────────┼────────────────┤
│       SW       │       S        │       SE       │
└────────────────┴────────────────┴────────────────┘
```

- **The ring** is the eight places around the centre. They are the four corners and the
  four edges of the trackpad, which a finger finds without being looked at. Their order,
  wherever one is needed, is clockwise from the top left: NW, N, NE, E, SE, S, SW, W.
- **The centre** holds the prompt and is never a choice: a written word, the mark of a
  sound, or, in a building question, the picture with the character taking shape under
  it.
- **The rows** are a variant for one case: file 04's arrangement diagrams, six along the
  top edge and six along the bottom. The band between them is the centre, and holds the
  same things.

**The page**, for a passage to be read (file 09 section 4.18):

- **The text** fills the stage from its upper edge, set as a paragraph in the Chinese
  face. A finger on it lights the word under it, the light follows a slide, and a lift on
  a lit word asks for that word's card (4.18).
- **The foot of the stage** holds a question, while one is asked: the statement on a line
  of its own, and under it four places in a row along the lower edge, each holding one
  written choice. A choice is made as on the ring (4.3).

**The window.** The stage is centred and takes `stage_width` of the window's width, or as
much as its height allows. The window cannot be made smaller than `window_min`. Beneath
the stage runs one band. At its left is the **row**: a small square for each item of the
run, in its colour (4.17). At its right are the keys that act in the step in hand, as
symbols. Nothing stands above the stage.

**Touch.** `lesson_start` takes file 03's capture layer for the stage with `pad_enter`,
asking for no gestures, and the lesson engine gives it back with `pad_leave` when the run
ends. In between the cursor is parked, frozen and hidden, whatever the step. This is how a
lesson has no pointer: write mode lasts as long as the lesson engine holds the pad (file
03 section 4.4).

**The proportions** have to be known before the pad is taken, since the opening screen
already draws the stage. `lesson_offer` returns them as last known, kept in
`settings.json`, and for a first start this laptop's own. The device a run uses is
settled by its first touch (file 03). If that touch comes from a trackpad of other
proportions, the stage is laid out again, the new size is kept, and that touch chooses
nothing.

**With a mouse**, where no trackpad can be read, the cursor stays visible, a click chooses
and a drag writes, as file 03 section 4.2 lays down.

### 4.2 Keys

One hand is on the trackpad, so every action has a key under each hand.

| Action | Left side | Right side | Acts |
|---|---|---|---|
| Go on, done | Left Shift, tapped alone | Right Shift, tapped alone; Return | Everywhere but in a typing context, where Return and Space confirm (file 04 section 4.13) |
| Hear it again | Space | Space | Where a clip has played, or a sequence can be played again |
| Remove the last stroke or piece | `Z` | Delete | Writing, building |
| Clear and start again | Shift + `Z` | Shift + Delete | Writing, building |
| Divide the current slot | `D` | `K` | Building |
| "Don't know" | `Q` | `/` | Any question |
| Show more | `W` | `.` | Where a picture is on the stage |
| Hear yourself, then the model | `E` | `,` | After a spoken answer |
| Mark as seeming wrong | `F` | `J` | Where a picture or a character is shown, or a clip has played |
| Choose a place on the ring, or on a page | `1` to `8` | `1` to `8` | A choosing question, where the trackpad is not in use (4.3) |
| Slower, faster | `-`, `=` | `-`, `=` | In a reading: the speed of its sentences and statements (file 09 section 4.16) |
| The key card, with the example | `` ` `` | `` ` `` | Everywhere |
| Close a card. With none open: pause; pressed again, leave. On a closing screen, leave at once (4.17). | Escape | Escape | Everywhere |

- These are the keys file 03 lists for the pad, with seven actions added: hear again,
  divide, show more, hear yourself, mark, the digits that choose, and the pair that
  changes speed in a reading, which are the map's keys for nearer and further (file 08).
  Return is added as a second "go on" for the right hand. A tap of Shift is as file 03
  defines it. Keys are read by position, so another keyboard layout moves nothing.
- **Space is "hear it again".** It is the commonest action after "go on" and the one key
  either thumb reaches. Dividing a slot, which seventeen characters of tier 1 need, is
  on `D` and `K` (file 04).
- **"Show more" sits beside "don't know"** on both sides, because it is what to reach for
  before giving up on a picture.
- **A key that has nothing to act on is ignored**, and a held key does not repeat.
- **On the opening screen** the arrow keys or Tab move between the offers, `M` opens the
  map, and Command with `,` opens settings.

**In a typing context** letters are letters, as file 04 section 4.13 lays down, so the
actions that sit on letters move:

| Action | Key in a typing context |
|---|---|
| Confirm | Return or Space |
| Hear it again | `;` |
| "Don't know" | The key that types `/` |
| Mark as seeming wrong | `\` |
| Clear what was typed. With nothing typed, pause. | Escape |
| The key card | `` ` `` |

Tab, Delete and the keys of the candidate bar are file 04's. Escape has one meaning at a
time: it clears while something is typed, and pauses only when nothing is.

The band under the stage shows only the keys that act in the step in hand. The key card
shows them all (4.18).

### 4.3 Choosing by touch

As file 04 section 4.5 defines it for tiles, so for every choice:

1. Touch anywhere. The place under the finger lights.
2. Slide. The light follows.
3. Lift. The lit place is chosen.

- Nothing is chosen without being seen first.
- **A lift has no place of its own.** What is chosen is the place that was lit when the
  finger lifted: the place under the touch's last sample before the lift. The position
  that the system gives with the lift itself is not read. In hands-on test 1 it lay
  0.14 mm from the last sample at the median and up to 1.1 mm from it, and in 4 lifts of
  284 it lay on a place that had never been lit. Read by the lit place, the same touches
  chose what was meant.
- **Lifting on the centre, or on a place with nothing in it, chooses nothing.** By the
  rule above, that is a touch whose last sample before the lift lies there, wherever the
  lift's own position falls. That is how a touch is taken back. It is counted, as the
  `changes` signal: a choice considered and withdrawn. Building is the exception. A touch
  taken back there is not counted, because a change of mind in building shows as a piece
  removed (file 04 section 4.6).
- A sound tile plays when the finger has rested on it for `tile_dwell_ms`, so sliding
  across several does not set them all off. Those plays are part of answering. They are
  kept in the response's `touches`, and are neither prompt clips nor replays.
- **A sound tile can be chosen only once it has been heard.** A lift before its clip has
  started chooses nothing.
- A second finger is ignored, as on the pad.
- **A touch made with the pad pressed down** is a touch like any other, as file 03 has it
  (its section 4.1). It lights as it slides and chooses at its lift, and the attempt's
  `device` is `trackpad`. The press itself changes nothing: on the trackpad a choice in a
  lesson is made by touch, slide and lift. That is the owner's decision, and the owner
  keeps open letting a press choose in a lesson as well, to be decided after the map has
  been used.
- **A touch the system cancels** is as if it had not been made. A gesture that takes the
  fingers over ends a touch without a lift, and file 03 reports that as `cancel` and not
  as `up`. Nothing is chosen by it, and it is not counted as a choice
  withdrawn. It is kept in `touches`, marked as cancelled.
- **The core decides what a touch chose.** It receives the touches (file 03), knows the
  layout of the step in hand, and works out which place is lit, and so which was lit at
  the lift, on its own clock. The web view lights the place under each point it is sent on
  the pad's channel. That is drawing, and decides nothing.
- **A touch counts for a step only if it began after the web view reported that step as
  shown** (`lesson_shown`). One that began earlier chooses nothing. So nothing is chosen
  before it could be seen, and a touch meant for one step cannot land on the next.
- **Without the trackpad** a choice is a click with a mouse, or, on the ring of a choosing
  question, a digit key: 1 to 8 choose the eight places in the ring's order. On a page, 1
  to 4 choose its four places from the left. These reach the core through `lesson_pick`,
  and the attempt's `device` is then `mouse` or `keys`. Nothing on the stage shows the
  digits; for such a step the key card does. Building has no digit keys: its fallback is
  the mouse, as file 04 lays down.
- **A sound tile without the trackpad** is played by a first click or key on it and
  chosen by a second on the same tile. Both are kept in `touches`.

### 4.4 The exercise catalogue

Every type tests one named skill.

| Type | Evidence for | Prompt | Answer |
|---|---|---|---|
| `hear_pick` | A word's `listen` | The word's clip | Its picture, chosen on the ring |
| `see_pick` | A word's `read`. A character's or part's `read`, through its hint. | The written form at the centre. Inside a phrase, the phrase with that word marked. | Its picture, chosen on the ring |
| `picture_say` | A word's `speak` | Its picture. Nothing is played. | Spoken |
| `see_say` | A word's `read_aloud`. Inside a phrase, the phrase is read and only that word's syllables are asked for (file 06). | The written form | Spoken |
| `echo` | A sound's `speak` | The sound's clip. For a neutral-tone sound, one of its frames. | Spoken: the sound repeated. For a frame, both syllables, of which only the second is asked for. |
| `tone_pick` | The `listen` of a sound that has a tone | The sound's clip | Its pitch shape, among the four in their fixed places |
| `sound_pick` | A sound's `listen` | The sound's clip. For a neutral-tone sound, one of its frames. | The same sound, found among tiles that each play when touched |
| `write` | The `write` of a word of several characters, of a character, or of a part that can be written alone | The picture and the word's clip. In a cold check, the picture alone. For a character or part asked as itself, which has no word or whose word the learner has not met, the picture it was shown with, and no clip (4.9). | Handwritten, in recall mode (file 03) |
| `build` | A character's `assemble` | The picture and clip of the word that brought the character. For a character asked as itself, the picture it was shown with, and no clip. | Built from pieces (file 04) |
| `gap_write`, `gap_build` | The `write` or `assemble` of a grammar word's character. The `write` of a grammar word of several characters. | A phrase's clip, and the phrase written with the word left out | Handwritten, or built |
| `phrase_pick` | A pattern's `listen` when the phrase is heard, its `read` when it is shown | A phrase | Its strip of pictures, chosen among strips |
| `passage_pick` | The `read` of the words that a passage's statement rests on, as indirect evidence only (file 09 section 4.19) | A passage, and under it a statement with a gap | One of four written choices, chosen on the page |
| `sentence_say` | The `read_aloud` of each word asked for in a sentence of a passage (file 09 section 4.20) | The sentence, lit in its passage. Nothing is played. | Spoken |
| `spell` | A sound's `spell` (file 04) | The sound's clip. For a neutral-tone sound, one of its frames. | Typed, with its tone |

**Asked through a word.** A character that has no word and no hint of its own cannot be
prompted alone (file 00 section 4). It is written and built through the word that brought
it. A word of several characters is written as one question, which is a direct answer for
each of its characters (file 00 section 5.5). It is built as one question for each
character, in order (file 04): characters that are not being asked stand already in
place.

Steps that are practice. Each is stored with the context `practice` and is never evidence
(file 02):

| Type | What it is |
|---|---|
| `trace`, `guided` | The pad's two practice modes (file 03). |
| `repeat` | A new sound, a word or a phrase said after the model. Stored with its recording, which is not scored: it is never sent to `speech_score` and does not feed the learner's scale (file 06 section 4.6). The attempt's node is the sound or the word, and for a phrase its pattern (file 00). A sentence of a passage has no pattern, and its attempt names the sentence's first word that is not a name (file 09 section 4.20). |
| `say_free` | A speaking step where a spoken answer cannot be assessed (4.15). No capture. |
| `guess` | A guess before an item is taught (4.8). |

The spelling steps that file 04 calls practice are stored the same way.

**What each type declares.**

| Type | Pass mark | Guess chance | Unit of work | Pause threshold | Scorer |
|---|---|---|---|---|---|
| `hear_pick`, `see_pick`, `phrase_pick`, `sound_pick`, `passage_pick` | 1 | One over the number of choices shown | None | None | `lesson.pick` |
| `tone_pick` | 1 | One over the number of tones the learner has met, which is at most four | None | None | `lesson.pick` |
| `picture_say`, `see_say`, `echo`, `sentence_say` | 0.5, which file 06 fixes | Sum the probabilities of the distinct accepted tone vectors on the judged positions (below). `sentence_say` declares one for each word asked, over that word's own syllables (file 09 section 4.20). | None. Only thinking time counts (file 02). | File 06's `quiet_ms` | `speech.say` |
| `write`, `gap_write` | `legible_pass`, with every stroke accepted, in length as in shape, and no error of count, order, direction, strokes left apart or misreading (file 03 section 4.8) | 0.001 | The reference stroke length of the characters asked for, in box widths (file 01) | File 03's `pause_ms` | `ink.hand` |
| `build`, `gap_build` | 1: every decision right (file 04) | The figure `build_begin` returns (file 04): one over the arrangements shown, taken once for each way the arrangement can be given, times one over the tiles shown for each slot. That is 1 in 640 for two slots. For a character written against its diagram's usual order the arrangement is left out, since the order of filling gives it away: 1 in 64. | One slot | File 03's `pause_ms` | `build.parts` |
| `spell` | 1 | 0.001 | None | None | `spell.syllable` |

- **Handwriting has one pass mark**, file 03's `legible_pass`. No exercise sets another.
- **A spoken answer shows its tones, not its word.** File 06 judges tone alone until its
  sound scorer is proven and switched on. A learner who has forgotten a word and says
  another with the same tones is judged right. So the chance a spoken answer declares
  is worked out from the tones it is judged on:
  - one quarter for each judged syllable with a full tone, and one half for each judged
    neutral syllable, which is judged only as short or long;
  - where several readings are accepted, project the primary reading and each accepted
    alternate onto the judged positions and keep each distinct tone vector once.
    Multiply each vector's factors, add the products and cap the sum at 1. Two allowed
    vectors `(2, 2)` and `(3, 3)` come to `2/16`. Where a position can be neutral in
    one saying and full in another, the sum is a conservative bound.

  The table below says what that comes to. The figures do not change when the sound
  scorer comes on: that scorer catches a near-miss of the right syllable, not a
  different word.
- **A word's spoken skills lean on its heard ones** (file 00 section 5.4): `speak` is
  proved only while `listen` is, and `read_aloud` only while `read` is. So what `speak`
  claims in the end is that the learner knows which word it is and produces its tones.
- **A one-syllable word in the neutral tone is not asked by `picture_say`**, and by
  `see_say` only inside a phrase (file 06). It cannot be said alone.
- **`sound_pick` is evidence only when the answer is another recording than the one just
  heard.** Otherwise it could be answered by matching two copies of one recording.
  - For a sound with a tone, the tile that holds the answer is asked of file 05 with the
    prompt's own clip ruled out. On the clips file 05 plans, a sound said alone has one
    recording. So for now this question is never evidence for such a sound, and what
    proves its `listen` is `tone_pick`. That narrows what the standing claims: the tone
    is heard, and not that the sound is told from another in the same tone. Files 00 and
    02 say so, and file 04's test for spelling a sound does not rest on more.
  - For a neutral-tone sound the tiles are frames on a carrier other than the prompt's,
    which are other recordings. The question is evidence wherever the learner has met two
    carriers of the sound's frames.
  - **Where it would not be evidence it is asked only as coaching**: after a `pair` step,
    in a follow-up or in the drill of a mix-up in review. There it is stored with the
    context `diagnosis`, like every question asked after a `pair` (4.6). It is never put
    in answer to a skill that is owed (4.5), and it is never stored as `practice`.
- **A value of 0.001** stands for an answer that cannot be guessed: a right one that was
  not known is an accident, not a guess.

**How many right answers prove a skill**, by file 00's rule that the chances multiplied
together must fall under one in a hundred:

| Answered by | Right answers needed |
|---|---|
| Choosing among 2 | 7 |
| Choosing among 3 | 5 |
| Choosing among 4 | 4 |
| Choosing among 5 to 8, the most a field holds | 3 |
| Choosing a tone, with two tones met | 7 |
| Choosing a tone, with three met | 5 |
| Choosing a tone, with all four met | 4 |
| Speaking one syllable with a tone | 4 |
| Speaking two syllables with tones | 2 |
| Speaking one syllable with a tone and one neutral | 3 |
| Speaking a neutral syllable alone, in a frame or a phrase | 7 |
| Writing or spelling | 1 |
| Building two ordinary slots with ten diagrams and eight tiles | 1 |
| Building two slots with eight tiles when the filling order gives away the arrangement | 2 |

For any other build, file 04 declares the chance from the choices actually shown. With
only two tiles and two slots whose filling order gives away the arrangement, the chance is
one in four. Four such right answers take the product below one in a hundred. A loop does
not always ask as many times as this table calls for (4.9). The run of right answers is
kept by file 02 across loops and sessions, so a skill not proved when its loop ends goes
on toward proof whenever it is next asked, in review.

**Signals.** Which of the signals of file 00 section 5.6 each kind of answer produces:

| Signal | Chosen | Spoken | Handwritten | Built | Typed |
|---|---|---|---|---|---|
| `prompt_ms` | File 00 section 5.6. Subtract `shown_at` from the audible end of the initial prompt. While its clip is playing, that end is its reported `started_at` plus the clip's `ms` (file 05 section 4.11). | The same | The same | The same | The same |
| `first_action_ms` | To the first touch | File 06 | File 03 | File 04 | To the first key |
| `active_ms` | From the first touch to the lift that chose | File 06 | File 03 | File 04 | From the first key to confirming |
| `total_ms` | Yes | Yes | Yes | Yes | Yes |
| `pauses` | No | File 06 | File 03 | File 04 | No |
| `changes` | Touches withdrawn (4.3) | No | No | No | No |
| `undos` | No | No | File 03 | File 04 | Letters removed |
| `restarts` | No | No | File 03 | File 04 | Times what was typed was cleared |
| `replays` | Uses of "hear it again" | The same | The same | The same | The same |
| `interruptions` | A pause, a card of 4.18, or the window losing focus | Those, and file 06's | Those, and file 03's | Those | Those |
| `retakes` | No | File 06 | No | No | No |
| `device` | `trackpad`; `mouse` for a click; `keys` for a digit key | Null | File 03 | File 04 | `keys` |

For an answer that is chosen or typed, the learner has committed only at the lift that
chose, or at confirming. File 02 therefore takes its thinking time as running from the end
of the prompt to that moment: `first_action_ms` and `active_ms` together, less
`prompt_ms`. A finger that lands at once and then hovers has not answered at once. A built
answer is not of this kind. Like a written one it has working time of its own: its
thinking time ends at the first touch, and `active_ms` is paced per part placed (file 02
section 4.6). For example, a clip that starts 200 ms after display and lasts 900 ms gives
`prompt_ms` of 1,100. A choice at 1,400 ms took 300 ms after the prompt ended.

`sound_pick` is the one exception. Its tiles have to be heard before one can be chosen,
so its time measures listening and not knowing. File 02 sets its timing aside, as it does
for an interrupted answer: a right answer is graded `good` and gives no fluency
observation.

**Starting pace.** File 02 uses these for a skill until the learner has given `fluent_min`
answers of their own, and blends them out as those arrive.

| Skill | Fluent thinking time | Fluent working rate |
|---|---|---|
| `listen`, `read` | 1,500 ms, from the end of the prompt to the lift | None |
| `speak`, `read_aloud` | 1,200 ms, to the start of speech | None |
| `write` | 1,500 ms | 1,200 ms for each box width of reference stroke on a trackpad; 1,800 ms with a mouse |
| `assemble` | 1,500 ms | 1,200 ms a slot on a trackpad; 1,500 ms with a mouse |
| `spell` | 1,500 ms, to confirming | None |

All nine numbers are guesses, to be replaced from the first traces recorded. Hands-on
test 1 has given the hand's part of the first row, with nothing to recognise: a marked
place on the ring was chosen 0.83 to 0.91 s after it was shown, at the median, and 1.4 s
at the 90th choice in 100. A word or a tile that had to be found by sliding took 1.4 to
1.8 s. The guess of 1,500 ms stands beside those until a learner's own answers come.
Hands-on test 5 gives the first traces of writing.

**Tries and contexts.** A question about something taught allows up to three tries. A cold
check allows one: a second try at something never taught would be a guess. The two
questions of a reading allow one each (file 09 sections 4.19 and 4.20). A recording that
could not be judged uses up no try (file 06).

| Context | Used for |
|---|---|
| `loop` | A question of a loop that is not a check, a follow-up or practice: about what the loop teaches or carries, or, in a phrase loop with no new pattern, through a phrase of a pattern already met (4.9 to 4.11). |
| `review` | A question from the review stream, other than the one that follows a mix-up being shown, or of a spelling lesson (4.13). |
| `cold` | An opening check, a check of a side marked `check`, and a check ahead in review. |
| `diagnosis` | A follow-up (4.6), and the question that follows a mix-up being shown in review (4.13). Both are coaching. |
| `free` | A node the learner opened themselves, from the map (4.13). Three tries where the node has been taught, and one where it has not. |
| `reading` | The two questions of a reading, `passage_pick` and `sentence_say` (file 09). |
| `practice` | The steps listed above. |

### 4.5 Fields

A field is the set of choices a question offers.

**Pictures, for a question about something taught.**

- **Every picture is of a concept the learner has met.** A picture of something never
  taught could be ruled out for that reason alone.
- **The wrong ones are chosen to be hard to rule out**, in this order:
  1. the picture wrongly chosen at the item's guess, where there was one (4.8); then the
     other items of the loop, with what they brought, which the lesson engine knows;
  2. what `learner_confusables` returns: what the learner has taken for this item before,
     then lookalikes and close sounds, then other met items that are not firm for the
     skill asked. Each is shown by the picture of its own meaning or hint, and one that
     has none is passed over;
  3. the concepts nearest in meaning (`near`), nearest first, kept only where
     `learner_confidence` reports them met.
- **Two kinds are left out.** A concept the answer is a kind of, or one that is a kind of
  the answer (`kinds`, `narrower`): both pictures would be right. And a concept closer to
  the answer than `field_near_max`: two drawings of nearly the same idea make a question
  about the drawings.
- **A concept is shown by one of its approved pictures in turn**, picked by the question's
  ID, so that the idea is recognised and not one drawing (file 01).
- **Up to eight.** With fewer concepts to draw on, the field is smaller and the places not
  needed stay empty. With fewer than two pictures there is no question: its skill stays
  unasked, and review asks it once a field can be made (file 02).
- **Places are fixed by the question's ID**, which all its tries share, as for file 04's
  palette. They do not depend on which picture is right.
- **A question asked again soon is not the same picture puzzle.** Where a skill comes back
  within a few questions, as one waiting for proof may when little else is left to ask
  (file 02), its field takes other wrong pictures where the learner has met enough, and
  a concept's other approved picture where it has one. The places are dealt afresh in
  any case.

**English, for a question about a technical term.** Every place then holds a term's
English, without its marks, and none a picture. File 09 section 4.6 says which terms the
wrong ones are, and why the marks are left off. Otherwise the rules above hold.

**Written choices, for a question on a passage.** The four are the passage's own words,
fixed when the text was made (file 09 section 4.19). They take their places by the
question's ID.

**One answer.** File 00 section 4 requires a prompt to point at one answer. For a written
or built answer the picture does that. For the rest:

| Type | Rule |
|---|---|
| `hear_pick` | No picture in the field is of a met word said the same way as the answer. 他 and 她 never stand in one field by ear. |
| `see_pick` | None is of a met word written the same way, as the two words written 长 are. |
| `see_say` | A word whose written form another met word shares is read aloud only inside a phrase, which says which word it is. |
| `picture_say` | A word whose picture another met word also means is not asked this way while both are met. File 01's report lists such pairs. |
| `write` of a word, in a cold check | The picture stands alone there (4.4), with no clip to say which word is meant. A word whose first meaning is also the first meaning of another built word is therefore not checked cold in writing, by the program or from the map: it is on no writing ladder, `learner_cold_check` gives no question for it, nor for its character where it is written with one (file 02 section 4.11), and its writing is taught and never marked `check`. |
| `write`, `build` of a piece asked as itself | Its picture is the picture of no met word and of no other met character or part whose `hint` is that concept. Where it is, as the picture for grass would be for 艹 once 草 is met, the picture no longer says which of the two to write, and the piece is not asked to be written alone. It is still recognised, by `see_pick`, and its writing is still credited from the characters that contain it (file 02). The answers a picture could be asking for are found with file 01's `hinted_by`, for characters and parts, whether the concept is their own hint or the first meaning of their word, and `words_for` at rank 0, for words. File 01's report lists pieces that share a hint. |

A technical term's English stands where a picture would (file 09 section 4.6). In the
rules of this table that turn on a picture or on a first meaning, two terms whose English
is the same are two words with one picture, though each has a concept of its own. File
09's `term` returns the terms that share a term's English (its section 3.2), and the
report of its `resolve terms` lists them.

**Pictures, for a cold check.** The learner has not been taught the word, so the first
rule is turned round: every other picture is of a concept they have not met. Nothing can
then be ruled out by knowing its word. The nearest in meaning come first, with the same
two kinds left out. The rules of **One answer** above are read here with every built word,
character or part in the place of a met one, since the learner may know one they were
never taught: no picture is of any word said the same way as the answer, by ear, or
written the same way, by sight. Where one word has several checks in a run, by ear and by
sight, they share one set of pictures, dealt to new places each time, so that the picture
the two fields have in common does not give the answer away.

**The guess chance of a field** is one over the number of pictures shown. In the first
loop three concepts are met, so three pictures are shown, the chance is one in three, and
a skill is proved by five right answers. On a full field of eight it is proved by three.

**Why matching is not used.** In a matching exercise the last pair is forced and the one
before it is a choice of two, so no item's guess chance can be declared honestly. Where
several things are asked over one field, each is a question of its own: every picture
stays in its place and can be chosen again, and the size of the field is what counts.

**Strips**, for `phrase_pick`: the phrase's own strip; the strip of its contrast partner
(file 01's `contrasts`), which differs only where the pattern's word stands; then the
strips of other ready phrases whose words the learner has all met (`phrases_for`), those
sharing the most words first. At least two, at most eight.

- Every strip in a field is of a phrase whose words the learner has all met, the contrast
  partner's included.
- **No two strips in a field are drawn alike.** Two phrases that differ only in their
  grammar words would give the same pictures and the same mark. So the later mark of a
  grammar word the learner has met carries that word's character inside it, small. Where
  two strips would still be the same drawing, one is left out, and with fewer than two
  left the question is not asked.

**Sound tiles**, for `sound_pick`: the sound itself, and the sounds close to it that the
learner has met, as `learner_confusables` orders them: those they have mixed up with it,
then file 01's close sounds. At least two tiles, at most eight. A tile carries no mark. It
is known only by how it sounds. Each tile's clip is chosen by file 05, through
`audio_model` with the tile's place as its moment (4.14). The tile that holds the answer
is asked for with the prompt's own clip ruled out (4.4). For a neutral-tone sound the
prompt is one frame, and every tile is a frame on another carrier that the learner has
met: the sound's own, and those of the neutral-tone sounds close to it. With one carrier
met, the tiles are on that carrier. Where there are not two tiles the sound's `listen` is
not asked.

**Pitch shapes**, for `tone_pick`: always the four, always in the same places, so that the
hand learns them: the first tone at N, the second at E, the third at S, the fourth at W.
High is up and low is down. A neutral-tone sound is never asked this way. It is heard
only in a frame, and two syllables heard would give the answer away.

The four are always drawn, but a shape in which the learner has never heard a sound could
be ruled out for that alone, as a picture never taught could. So the guess chance of
`tone_pick` is one over the number of tones the learner has met, and it is asked only
once that is at least two. In a first loop whose sounds all have one tone it is not
asked.

**The palette and the arrangements** of a building question are chosen as file 04 lays
down. The tiles stand on the ring in the ring's order, and the diagrams in the
rows (4.16).

**Whether a question can be played** is checked before it is asked, for every kind of
question and in every run:

- its exercise exists in this build. A skill that `learner_set_askable` rules out as a
  whole is not asked at all; in a loop a `say` step stands in for a spoken question
  (4.15);
- it would be evidence. `sound_pick` on a single recording would not be (4.4), and is
  not put in answer to a skill that is owed;
- a choice has at least two distinct options and points at exactly one. A written or
  built gap must identify the one requested written form from the supplied context;
- its pictures and its clip are there;
- for a written question, every character in it has its stroke order on record, a cold
  check apart;
- for a spoken question, `speech_can_score(expected)` passes the prepared utterance:
  the microphone and the service can be used, and the proof it needs holds (file 06).
  This is checked before the question is presented or the microphone opened. What stands
  in for a question that fails it is in 4.15.
- an `unproved` offer needs a chance below 1. A built context whose answer cannot be
  told from another, by its grammar or its sounds, is not played.

A question that fails is not asked, and nothing is recorded about it. The lesson engine
keeps the rejected prompt context for the rest of the run, tries the next context of the
same offer, and in review names what it has rejected in `exclude` on every later request
of the run (file 02 section 4.12), so that nothing is offered to it twice. Where no
context of a node and skill can be played, it excludes the pair. A new run begins with
nothing excluded. Whatever has changed since is found by checking again: more has been
met, the build has a picture or a clip it lacked, sound plays again, the layout is
another, or speech can be scored. A capability that rules out a whole skill is said once,
with `learner_set_askable`.

### 4.6 Running a question

1. **The prompt.** The step is shown and its clip plays. `audio_prompt` is asked at the
   start of each try, as file 05 requires, with the purpose `cold` for a cold check and
   `ask` otherwise.
2. **The answer** is given, scored and stored: one attempt for each try, sharing a
   `question_id`.
3. **A wrong try is corrected on the answer itself**, and the next try follows. Where the
   prompt has a clip, it plays again at the start of the try. That is the program's own
   repeat and is not counted as a replay.

   | Answer | What a wrong try shows |
   |---|---|
   | Chosen | The picture chosen loses its colour and cannot be chosen again. Nothing else is given away. |
   | Handwritten | What was wrong, by kind, on the learner's own ink, and then the whole character (4.16). |
   | Built | What file 04 section 4.7 shows for the kind of error. |
   | Spoken | The learner's pitch curve over the model's, and the model's sound (4.15). |
   | Typed | Which part did not match: the beginning, the rest or the tone (file 04). |

4. **Every question ends on the right answer.** After a right try, after the third wrong
   one, and after "don't know", the `confirm` step shows it with everything else gone
   from the stage. After a third wrong try at writing the pad goes to trace mode first, as
   file 00 section 5.3 lays down.
5. **The verdict** is two squares beside the answer in the `confirm` step, before and
   after, and the item's square in the row moves with it (4.17).
6. **A follow-up**, where `learner_record_attempt` returns one, comes at once, with the
   context `diagnosis`. It is coaching: the answer has just been shown. File 02 records
   it as a correction, like a second try, so it earns no proof, and it is never itself
   followed up.
7. **A question whose first try was wrong, or was "don't know", is asked again** later in
   the loop, as a new question, at least `again_gap` turns on and at most `reask_max`
   times. Where the loop has too little left to fill that gap, the gap shrinks, but never
   to nothing: a question is not asked again in the turn straight after it was missed.
   If no other turn can come between, it is left for review.

**"Don't know"** ends the question at once and goes to step 4.

**In a reading** steps 4 and 5 differ, as file 09 section 4.18 lays down: the passage
stays on the stage through `confirm`, and no verdict squares are drawn.

**What `confirm` shows.** The prompt and the right answer, always. To those it adds the
item's other side only where the learner has met it: the written form where the word's
characters are met, and the sound where its sounds are.

- So a word known only by ear is confirmed with its picture and its clip, and its
  characters stay unseen until a loop teaches them. This is file 00's rule that a lesson
  holds nothing the learner has not met.
- For a spoken question, the clip that `confirm` plays is the reference the answer was
  compared with (4.15). That holds too for a spoken answer that could not be judged.
- A character or part asked through its hint has no word and no clip. Its `confirm` is
  the hint's picture and the character, and nothing is played.
- A question that could not be played was never asked, and has no `confirm`.

**After the program was closed or lost, a loop takes up at the start of a turn** (4.11).
A `confirm`, a correction or a follow-up that was on the screen at that moment is not
shown again, and tries not yet made at a question are dropped with it. The answer itself
is in the record either way.

**A cold check** differs in these ways.

- It has one try.
- After "don't know" nothing is shown. No wrong idea has been formed, and the item is
  about to be taught or left for later.
- After an answer, right or wrong, `confirm` shows only the prompt and the answer, and
  never another side of the word.
- **Checks of one word give nothing away until the last of them is answered.** A word may
  be checked by ear, by sight and in writing one after the other, as the opening checks do
  (4.12) and as an item with two sides marked `check` does (4.9). A `confirm` after the
  first would show the picture that the others ask for. So the confirms are held, and
  shown together after the last. The lesson engine knows the next check before it shows
  anything, because it fetches it first, and file 02 offers every check of one word
  before any check of another (its section 4.12).
- File 02 returns no follow-up and records no mix-up from a cold check. The other
  pictures of its field stand for nothing the learner knows.

**A spoken answer that could not be judged, or that the scorer could not tell**, is
handled as 4.15 says.

**The `pair` step** sets two things that were taken for each other side by side. Each is
shown and heard in turn: its picture, its written form where that is met, and its sound.

- A piece that has no word the learner has met is shown with its picture, and nothing
  is heard.
- A neutral-tone sound is heard in one frame, and both sides on the same carrier, one
  the learner has met (4.14).
- The question that follows a `pair` names in its prompt, as `against`, what its answer
  was set beside (2.1). That is how file 02 knows the pair was drilled.

**The follow-up that file 02 names, as steps:**

| Follow-up (file 02 section 4.13) | Steps |
|---|---|
| The weak character or part alone, or the character that contains it | `write` |
| The order shown again, then the same character once more | `watch`, then `write` |
| A sound against a close neighbour | `pair`, then `echo`. |
| The right and wrong items side by side | `pair`, then the question again as a choice between the two |
| The pattern in a simpler phrase, or the one new word | `phrase_pick` on the shorter phrase, or the word's own `hear_pick` or `see_pick` |
| The piece given beside the piece expected; the full character narrowing into its squeezed form | What file 04 shows, then `build` again |
| Two sounds heard and spelled side by side | A `sounds` step holding the two (4.13), then `spell` |

A `build` or a `spell` asked after file 04 has shown two things side by side names its
partner as `against`, as a question after a `pair` does. The `build` also names the
piece expected, as `for`, since its own node is the whole character.

A weak neutral-tone syllable whose sound has no carrier the learner has met gets no
follow-up. The word has just been heard again in its `confirm`, and there is nothing
more that could be played (file 02).

### 4.7 Introducing an item

An item is taught whole, and then recorded whole: when its last step ends,
`learner_mark_introduced` names every node the item needs and every meaning that was put
in front of the learner, and says of each character and part whether its stroke order was
traced. Until that call the item has not been taught. An introduction cut short starts
again.

Every step waits for the learner: for "go on", or, in a practice step, for what they say
or write. Nothing moves on by itself. Nothing in an introduction is a
question: what the learner says or writes in it is practice.

**A word with a meaning**, in a building-block loop. File 02 speaks of a word's three
sides: by ear, by sight and in writing (its section 4.11). Each step belongs to one.

| | Step | Side | On the stage | Heard |
|---|---|---|---|---|
| 1 | `meet` | Ear | Every approved picture of the word's first meaning, side by side in the square in rank order: up to three, and one alone where the meaning has one (file 01 section 4.6). No character. | The word's clip. Its pitch is drawn under the pictures as it plays, one shape to a syllable. |
| 2 | `sound` | Ear | The same pictures. For each sound the learner has not met, its pitch shape. | That sound said alone, which the learner repeats. With the microphone in use the repeat is recorded, as `repeat`. Without it the sound is heard twice. |
| 3 | `repeat` | Ear | The same pictures | The whole word again, and the learner says it. Left out where the word is the one sound just repeated, and when the microphone is not in use. |
| 4 | `form` | Sight | For each character the item brings, parts before wholes: the character alone in the square, drawn from its strokes. No picture. | Nothing |
| 5 | `origin` or `parts` | Sight | Where the character comes from, or what it is made of, by its kind (below) | By kind |
| 6 | `watch`, `trace`, `guided` | Writing | Its stroke order (below) | Nothing |
| 7 | `bind` | All | The written word in the square, the pictures of step 1 in the left wing, one above another in rank order, and a pitch shape for each syllable, over the character or characters said with it | The word's clip |

- **A word is first taught through every approved picture of its meaning at once**, and
  not through one of them. File 01 approves up to three for a concept, so that the learner
  attaches the word to the idea and not to one drawing (its section 4.6). Published
  studies of comparison favour examples seen side by side for forming the meaning that
  they share, most of them with young children. One study of adults learning words found
  that varied pictures cost recall of the word itself, and section 7 lists the matter as
  untested. The last step shows the same pictures beside the written word, so that what
  is written is tied to the idea as what was heard is: with two or three pictures
  together, the learner sees what they share. A question that shows the word's picture
  shows one of them, in turn (4.5).
- Steps 4 to 6 run once for each character the item brings, and for each part it brings
  that can be asked on its own, parts before wholes. A part that cannot be written alone
  (file 01) has no step 6 of its own: it is traced inside its character.
- **A character or part that is shown with a meaning, and has no word the learner has
  met, closes its own steps with its picture**, in a `bind` step with no sound: the piece
  in the square and its picture in the left wing. It has no word to be bound to, and this
  is where its meaning is first shown. There are two such cases.
  - A piece with a hint and no word, such as 子.
  - A character whose own word could not come with it. 你 brings 人, since 亻 is a form
    of it. Where the allowance had room, the word 人 went ahead (file 02 section 4.10).
    Where it had none, 人 comes as a character only: its picture is the one file 01's
    `hint` returns, the first meaning of its word, and nothing is heard, because the
    learner has not met its sound.
- **A character the learner has met is not shown again, with one exception.** Where file
  02 reports that its stroke order has never been introduced, it gets step 6 when the
  item's writing is taught, whatever else is known of it. `learner_confidence` says which
  characters those are. A character met in a phrase loop, or by reading alone, is such a
  one (file 02 section 4.5).
- **A side that passed its check is not taught in full** (4.9). What that means depends
  on what the check could show.
  - In writing, one right answer is proof, and step 6 is left out.
  - By ear or by sight, one right choice among eight is a sign and not proof. The side is
    presented briefly: step 1 for the ear, with steps 2 and 3 left out, and step 4 for
    sight, with step 5 left out. A part the learner has not met is still introduced, so
    step 5 is kept for a character that brings one.
  - Step 7 closes every introduction. So an item all of whose sides passed still has a
    short one, step 1 and then step 7, and it is named to `learner_mark_introduced` like
    any other. No item is taken as known on the strength of its checks alone.
- Which clip a step plays is file 05's choice. For something new that is the careful
  pace, unless the learner has set `audio.pace` to `natural`, which holds at an
  introduction and in a cold check too (file 05 section 4.10). For a sound said alone it
  is the recorded human voice.

**A neutral-tone sound** is never said alone, so step 2 differs for one (files 02 and
05).

- Where the learner has met a carrier of its frames, the frames are heard in turn and one
  is repeated, as 4.14 describes.
- Where the item brings a carrier with it, as file 02 lets a one-syllable word in the
  neutral tone do, that carrier's sound is introduced first, like any new sound: heard
  alone and repeated before the first step that plays a frame. Once the carrier has been
  heard, pass its sound ID as `introduced_carrier` to `audio_model` for this item's frames.
  If the introduction starts over, the carrier is heard again.
- Where the sound comes inside a longer word and no carrier is met, as the second
  syllable of 妈妈 may, it is heard only inside that word. Nothing is asked about it
  until a carrier is met.

**What step 5 shows, by what the character is.** File 01 gives each character a
formation, and says whether it has been checked.

| The character | Shown |
|---|---|
| `picture`, checked, with earlier forms | `origin`. The concept's first picture; then, in the same place and at the same size, its oldest drawn form; then its seal form; then the modern character, written stroke by stroke, which is its `watch` step. Each gives way to the next by fading. No shape is bent into another. The whole sequence plays once, and "hear it again" plays it once more. |
| `combined_meaning`, checked | `parts`, with the sum. Each piece lights in turn while the rest go grey, with its picture in the left wing. Then file 04's `build_reveal` brings the pieces together in their true proportions, and the word's own pictures return, as step 7 of 4.7 shows them. Where the character cannot be built (`char.buildable` is 0, file 04 section 4.1), nothing is brought together: the pieces light inside the whole character and the word's pictures return in the same way. |
| `meaning_sound`, checked | `parts`, with the sum, and with the sound part presented as one (below). |
| Any other: `picture` with no earlier forms, `other`, `unknown`, or a formation not checked | `parts`, without the sum, where the character has pieces: each lights with what the table of pieces gives it, and nothing is drawn together. A character with no pieces gets nothing here. This is file 01's rule: no roles and no story where the formation is not verified. Nothing is invented. |

**Pieces, inside a `parts` step.** What a piece shows is what file 01's `parts` returns
for it in this character.

| The piece | Shown |
|---|---|
| A character or part with a meaning here | Its picture. That is its usual meaning unless the link gives it another in this character, as 月 means flesh in 脑. |
| A piece with no meaning here: a shape-only part, or one whose link says it hints at nothing | The **empty mark** where its picture would be: a small plain circle with nothing in it. No story is made up for it. |
| A squeezed form whose full character is in the tier, such as 亻 | Its full character beside it, narrowing into the squeezed form, with the full character's picture. |
| A one-off piece | Lit with the rest and given no mark. It is part of what the character looks like. |
| A part marked `keep` (file 02) | Lit in its place like a piece just taught. Nothing the learner has proved about it is taught again. |

A piece's role, which file 01 records on its link, adds one thing only. A piece with the
role `sound` in a checked `meaning_sound` character is presented as a sound part. Every
other role shows what the table above gives.

**A sound part** lights with a small wave mark. Then two clips are heard one after the
other: the part's own word, and then the sound this character has in the item, as step 2
gave it: alone, or in the first of its frames.

- **Only where the learner has met the part's own word**, which `words_using` finds, and
  only where the character's sound is one of the item's own. Otherwise the part lights as
  the table of pieces gives it and nothing is heard: the lesson may not play a sound the
  learner has not met.
- How much is drawn follows file 01's `sound_match`. For `exact` and `syllable` the two
  pitch shapes stand side by side. For `rhyme` and `initial` the clips are heard and
  nothing is drawn. For `none` the part is not presented as a sound part at all.
- A meaning part is never played aloud, even where the learner knows its word. Its sound
  has nothing to do with this character.

**Stroke order.** Every new character and part is given its stroke order before anything
asks for it.

| Step | What happens |
|---|---|
| `watch` | The program writes the character once, stroke by stroke, at `watch_rate`. A blue dot, the program's hand, leads each stroke along its centre line and the ink follows it. No numbers are drawn on the strokes: marks laid over a character made it harder to recognise in the one study that looked. |
| `trace` | The character is on the pad in grey, drawn with the learner's own brush (file 03 section 4.6), and the learner writes over it. Each stroke is checked as it is written (file 03). The dot waits at the start of the next stroke. |
| `guided` | The pad is blank. Each stroke is still checked, and after two misses it is drawn for the learner to write over (file 03). |

- **A piece that can be asked on its own** and can be written alone is watched, traced and
  guided alone first, and then again inside the whole character.
- **A piece that is never asked on its own**, whether shape only, squeezed or one-off, is
  traced inside its character. As the trace reaches its strokes the piece lights. That
  counts as its stroke order having been traced.
- After these three steps the character is written only from memory.

**A grammar word**, such as 吗, has no picture.

- **Where its picture would be stands the later mark**: a small circle drawn with a broken
  line. It says that a meaning comes later, with a pattern. When that pattern is taught,
  the same mark stands in the phrase's strip where the word is (4.10).
- Its sound is heard and repeated like any other, by step 2. A one-syllable grammar word
  in the neutral tone is heard and repeated in its frames, since it is never said alone.
  Repeating checks nothing about the word. It is practice.
- Its character is shown, watched, traced and guided like any other.
- **Almost nothing is asked about it in this loop.** Its sound is asked like any new sound
  (4.9). The word itself is read aloud, `see_say`, where it can be said alone. One that
  cannot is not asked at all: its first question is the gap of a phrase (4.10). That is
  file 02's rule.

**A technical term** (file 09) is introduced by the steps of a word with a meaning, with
its English, once in a step, wherever its pictures would stand (file 09 section 4.6). A
term made of terms has one step more before its `bind`: a `parts` step that shows it
divided into its words (file 09 section 4.4). A term that needs its context is never
introduced in a loop. A reading introduces it (file 09 section 4.22).

**A word presented again**, as a refresher in a phrase loop or after a missed recap
(4.11), gets steps 1 and 7 only: the meaning's pictures with the sound, then the written
word with the same pictures and the sound. After a missed written question in a recap it
gets its `watch` step as well. A grammar word presented again is its character with the
later mark, and its sound. The word is named again to `learner_mark_introduced`, so that
an answer given just after counts as partly an echo (file 02).

**A sound part that has no word.** A building-block character often has no word in the
build, and so no clip, and the script above then says nothing about the sound it lends.
File 01 left it to this file to say when adding its word is worth it. The answer: when the
part carries the sound, with a match of `exact` or `syllable`, in at least
`sound_hint_min` characters of the tier. File 01 keeps that number and its report lists
such parts.

### 4.8 A guess first

Asking before teaching helps where a guess can be reasoned out, and does nothing or does
harm where it cannot. So a guess is offered in one case only.

**When.** All of these hold:

- `lesson.guess` is on;
- the item is a word with a picture, its side by sight is to be taught, and none of its
  sides is marked `check`;
- the learner has met every character it is spelled with;
- at least one of those characters carries a meaning they have met, through its own word
  or its hint.

A word with nothing familiar in it never opens with a guess. Nor does a grammar word or a
pattern. A technical term is guessed among English, on these conditions as file 09 section
4.6 reads them.

**How.**

1. The word's characters appear at the centre of the ring. The learner knows each of them.
   There is no picture and no sound.
2. The ring shows `guess_field` pictures: the word's own; the pictures of its own
   characters, each of which the learner has met, through that character's word or as
   its hint; and then the nearest other meanings, each of a concept the learner has met.
   The learner chooses, or presses "don't know".
3. **The answer follows at once, whatever was chosen.** The other pictures go. The right
   one stays, and the word is heard. Then each character lights in turn with its own
   picture, so that how the word is made can be seen.
4. **After a wrong guess the picture that was chosen is handed back to what it belongs
   to.** Before it leaves the stage it is shown with its own word, written and spoken,
   which the learner already knows. Where it belongs to a character that has no
   word the learner has met, as the child's picture belongs to 子, and as a picture would
   to a character that came without its word (4.7), it is shown with that character and
   nothing is heard. The picture is then tied to what it belongs to and not to the new word. Then
   the right picture and the new word are shown once more.
5. The introduction goes on from step 1 of 4.7: the sound with the meaning's pictures,
   its sounds, the two together. The characters are met and are not shown again, except
   one whose stroke order is still to be introduced (4.7).
6. **The loop remembers a wrong guess.** The item's first question comes at its usual
   distance, and its field holds the picture that was wrongly chosen.

**What is recorded.** One attempt with the context `practice` and the exercise `guess`,
whose response is the choice. File 02 never interprets it: a right guess earns nothing and
a wrong one records no mix-up. The record is what lets section 7 ask later whether
guessing first helped.

**Why four pictures.** A guess is not evidence, so it needs no full field. The research
found that more wrong choices teach less and are themselves remembered.

**What a guess cannot be.** The answer is the one picture the learner has not seen
before, and they may choose it for that reason alone. Nothing is lost by that, since a
guess is not evidence. What the step is for is the moment of reasoning from the
characters, and the showing of how the word is made. The answer of step 3 is a `confirm`
step, and the hand-back of step 4 is a `pair` step.

### 4.9 A building-block loop

`learner_request_loop` returns the loop (file 02 section 3.5), and file 02 keeps it in the
loop's row, so that it can be read back at any time (`learner_loop`). The lesson engine
decides what to do with it, and says whether the learner took the program's suggestion or
chose the loop against it. A side of an item that is marked neither `teach` nor `check`
has nothing left to teach (file 02 section 4.10), and the loop leaves it alone.

**What a loop asks.**

| For | Asked in the loop |
|---|---|
| A word, by ear | `hear_pick`, until file 02 reports `listen` proved or it has been answered right `pick_passes` times. `picture_say` once. |
| A word, by sight | `see_pick`, on the same rule. `see_say` once. |
| A word, in writing | `build` once for each of its new characters that can be built. Then `write` once: of the word where it has several characters, of its character where it has one. |
| A new sound | `echo` once, and `tone_pick` once where the learner has met sounds in two tones or more (4.5). A neutral-tone sound gets its `echo` only where a carrier of its frames is met, and no `tone_pick`. |
| A new character or part with a hint and no word | `see_pick`, on the same rule. `write` once, where it can be written alone and its picture points at it alone (4.5). |
| A new character whose own word is neither in the loop nor met, as 人 is when 你 brings it alone | `write` once, from its picture, with no clip. Its reading belongs to its word, and is asked when that word is taught. |
| A grammar word | `see_say` once, where it can be said alone. |
| A shape-only part, a squeezed form, a one-off piece | Nothing. These are never asked on their own (file 00). |
| The loop as a whole | One closing question (below). |

- That is about nine questions for a word, most of them a choice made in a few seconds.
  Research found five to seven recalls of an item in one sitting better than one to
  three.
- **Whether a skill is proved is file 02's to say.** `learner_confidence` reports it, and
  the lesson engine never works the guess rule out for itself.
- **In the first loops nothing is proved by choosing.** A field of three pictures needs
  five right answers and the loop asks three. A spoken skill needs from two to seven right
  answers and the loop asks one. Such skills end the loop **waiting for proof**. Review
  asks each of them again after a gap, with the purpose `unproved` (4.13), and does not
  wait for its memory to fade first. File 02 does not count a skill that is only waiting
  for proof as unsettled. A phrase that needs such a word waits until the word is firm
  for reading (file 02 section 4.10).
- **A written question is asked only when every character in it has had its stroke order
  introduced** (file 00 section 5.7). In a loop that teaches the word's writing that is
  always so by the time it is asked. A cold check is the one exception.
- **Before a first question the loop checks that review has not asked it meanwhile.**
  Where `learner_loop` lists that node and skill in `answered_elsewhere`, the question is
  skipped.
- **A recognition skill's own questions are at most five in one loop**: `pick_passes` and
  `reask_max` together, however often it is missed. Three things are not counted in the
  five: the one check of a side marked `check`; the closing question; and questions asked
  after a recap presented the item again, where the count starts afresh.

**A loop's own checks.** Sides marked `check` (file 02 section 4.11) are not taught
straight away. All of a loop's checks come before it teaches anything. These are not the
opening checks of 4.12, which are file 02's search for the learner's edge and belong to
no loop.

- The checks of different items take turns, so that two questions about one word are
  spaced by questions about others wherever there are others.
- Within one item the order is by ear, then by sight, then in writing. Each side is
  checked with one question. A check is not asked again to gather proof: with nothing
  confirmed between them, the answers of a learner who chose by luck would all be the
  same, and file 02 counts them as one.
- **A wrong answer or "don't know" ends that side's check, and the side is taught**, as if
  it had been marked `teach`.
- **A side that passes in writing is proved**, and is not taught (4.7). Its `build` is
  still asked.
- **A side that passes by ear or by sight is presented briefly** (4.7), and is then asked
  like a side that was taught: `hear_pick` or `see_pick` until proved or `pick_passes`,
  and the rest of the table above. Those questions end on their answers, so their right
  answers are independent in the way the guess rule needs, and they are what proves the
  side.
- **A side whose check cannot be played** (4.5) is taught, as if it had been marked
  `teach`.
- Nothing about a word is confirmed until its last check is answered (4.6).

**The order of turns.** After each turn the next is the first of these that exists:

1. The recap (4.11): an item whose recap question was just missed is presented again;
   otherwise the next recap question.
2. A check of a side marked `check`.
3. An introduction, when one is due.
4. A question that is ready.
5. The question that has waited longest, ready or not, other than one that was missed in
   the turn just before. A question waits from the turn its node and skill was last asked,
   or, never asked, from its item's latest introduction. Questions that have waited
   equally long are taken in the order given below for ready ones.
6. The closing question. It is the loop's last. After it nothing more is asked: the
   `closing` step follows, and a missed question still waiting is left for review.

- **A follow-up is not a turn.** It belongs to the turn of the question it follows, and
  comes straight after it (4.6).
- **What counts as a turn can be read from the record**, so that turns are counted the
  same after a restart. A turn is an introduction or a presentation again, which leaves
  an `introduced` event; or the first try of a question; or a `say` step standing in for
  a spoken question (4.15), which leaves a `say_free` attempt. Practice inside an
  introduction, later tries and follow-ups belong to the turn they fall in.
- **An introduction is due** when an item remains to be introduced and either a question
  has been asked since the last introduction, or no question is ready.
- **A question is ready** at a turn when its item's latest introduction, or presentation
  again, came at least `first_gap` turns before that turn, and the same node and skill
  was last asked, if it ever was, at least `again_gap` turns before it. Turns are counted
  one, two, three: an item introduced at the first turn is ready at the third.
- **Among ready questions** the loop takes one from the item that was asked longest ago,
  an item never yet asked coming first, in teaching order. Within that item it takes the
  first in a fixed order: the word by ear; the word by sight; each new sound's
  `tone_pick`, then its `echo`; each hinted piece by sight; building; speaking; reading
  aloud; each hinted piece in writing; the word in writing; and then the further passes by
  ear and by sight. So the same loop and the same answers always give the same turn.

So a loop of three words runs: meet the first, meet the second, a question on the first,
meet the third, a question on the second, and then questions that go round the three.
The first question on a word does not follow its introduction directly, items are mixed,
and so are skills.

**A loop with nothing else to ask** is the exception. That is a loop of one item, and
also a loop whose earlier items have no question that can be asked: a grammar word that
cannot be said alone, say, followed by one word, with the microphone off. With nothing
else to show or ask, rule 5 puts the first question straight after the introduction, and
a missed question waits only for another question to pass (4.6). File 02 already takes
such answers for what they are: a first try in the loop that introduced an item is
graded as partly an echo. The same holds where a recap leaves one item to be taught
again (4.11).

**The closing question** is one more `hear_pick`, over and above `pick_passes`, of the
item whose `listen` stands highest among those the loop asked by ear. It is a real
question, and its prompt says that it is the closing one (2.1). It is there so that the
loop ends on something that goes well. A loop that asked nothing by ear has none, and
nor has one whose closing question cannot be played (4.5), or would be the very question
that was missed in the turn just before.

**The end.** `learner_end_loop(loop, true, left_out)`, then the closing screen (4.17).

**How long.** For the first loop of file 02's example, the words 女 and 好, which bring
three characters and two sounds: 26 questions, of which 16 are choices, 6 are spoken, 3
are handwritten and 1 is built. Both sounds have the third tone, so `tone_pick` is not
yet asked. At six seconds for a choice, ten for a spoken answer and
thirty-five for a character, the questions take about five minutes and the introductions
about six. A later loop of five words whose characters are mostly known comes to about
50 questions and twelve minutes. Both figures are sums of guesses. File 02 works out the
real length of every loop (2.2).

### 4.10 A phrase loop

A phrase loop teaches use. `learner_request_loop` returns one pattern or none, up to five
phrases, the words to present again, and up to `phrase_new_words` new words whose
characters the learner has all met. It teaches no writing: no character is traced in it.

1. **Words presented again**, each as 4.7 describes.
2. **`strip`.** The first phrase is written in the square. Under each word is its picture.
   Under a grammar word is the later mark of 4.7: this is where its meaning was promised.
   The clip plays, and each word lights as it is said, by the clip's spans (file 05).
3. **`contrast`.** Where file 01 has a contrast pair for the pattern's word, the two
   phrases are set one above the other, word under word, each with the punctuation file
   01 keeps for it, and the place where they differ is lit in blue. Each is heard in
   turn. So 你好。 stands over 你好吗？, and the learner hears and sees what 吗 changed.
   Where there is no pair, the first phrase is shown once more with the pattern's word
   lit in blue, and nothing is set beside it: the other phrases are kept to be met as
   questions.
4. **`repeat`.** The first phrase is said after the model, as practice, and is stored
   under that phrase's own pattern, which here is the loop's. A phrase with no pattern
   is never said as practice. Left out when the microphone is not in use.
5. **The pattern is recorded.** `learner_mark_introduced` names the pattern and everything
   it needs (file 00 section 3): the words it uses, with their characters and sounds, a
   held-back word apart (file 02 section 4.10). A node among them that was met only by
   being shown becomes taught by this, as file 02 section 4.5 requires. Naming a character
   here does not count as introducing its stroke order (file 02).
6. **A new word** is introduced when the rule of 4.9 makes an introduction due, and in any
   case before the first question on a phrase that holds it, by steps 1, 2, 3 and 7 of
   4.7. It is named when that ends. Its characters are met, so nothing is traced.
7. **Questions**, in the order of turns of 4.9:

   | Asked | How often |
   |---|---|
   | `phrase_pick`, heard: the pattern's `listen` | Once for each phrase |
   | `phrase_pick`, shown: the pattern's `read` | Once for each phrase |
   | `gap_write`: each planned grammar word with a playable occurrence | Once per word. Prefer a phrase other than the one shown in step 2 when available. Once the word's writing is firm, `gap_build` takes its place, once per buildable character (file 04 section 4.1). `gap_write` is kept where writing can play and no build can. |
   | `see_say`: each planned grammar word with a playable occurrence | Once per word. With a usable model and unavailable assessment, use `say` (4.15). |
   | A new word, by ear and by sight | `hear_pick` and `see_pick` as in 4.9, `picture_say` and `see_say` once each. It is not written or built here. |

8. **The closing question** is `phrase_pick`, heard, of the phrase that was answered best.
   Then the closing screen.

Within the pattern, questions come in a fixed order: each phrase heard, in the order the
loop holds them; each phrase shown; the gap; and the pattern's word read aloud. The loop
mixes them with a new word's questions as 4.9 mixes items.

- **Only the first phrase is shown before it is asked.** The others are met as questions.
  That is the point: file 02 does not count a pattern as proved until it has been answered
  through two different phrases, so that a sentence learned by heart does not pass for a
  pattern.
- **`gap_write` is the one written question of a phrase loop.** A grammar word's
  character was traced when the word was taught (4.7), so the rule on stroke order holds.
- **A new word's writing is not asked here.** It stays unasked, and review asks it once
  its characters have their stroke order (file 02).
- **A strip** is built, not stored (file 01): the pictures of the phrase's words in order,
  one approved picture of each word's first meaning, with the later mark where a grammar
  word stands. Where a phrase uses a word in another of its senses the strip is a little
  off. Nothing in the build can tell: file 01's report lists the phrases that hold such
  a word, they are the first thing to show a Mandarin speaker, and nothing waits on
  that.
- **A question through a phrase has a recorded target.** For the pattern itself, reference
  the phrase ID. For a word, use the phrase ID, target word ID and its item ordinal. For
  building add the zero-based index of the character within the word. File 02 gives the
  ordered candidates. Validate that the occurrence exists, the visible context identifies
  a unique written answer for a gap, and the gap fits the layout. Skip a gap when another
  accepted phrase with the same visible context and compatible played syllables would
  require a different written response. Choose the first playable candidate. A word with
  no usable occurrence stays unasked for a later loop or review. A phrase's failure leaves
  the other candidates available.
- **A contrast partner** that file 01 made by leaving the word out is a phrase with no
  pattern of its own. It is shown and heard beside its phrase and stands among the wrong
  strips, and no `phrase_pick` is ever about it. A partner that was already an accepted
  phrase of some pattern is asked like any phrase of that pattern. File 01's `contrasts`
  returns the phrase that has the word, the place the word has in it, and the partner.
- **A carried pattern** (4.11) is run by this section's steps even inside a
  building-block loop: its phrases come with it. A carried word is asked by 4.9's
  questions even inside a phrase loop, its written ones included: its characters were
  traced by the loop that taught it.
- **The gap** stands at the selected occurrence of the target word. If the word repeats,
  use its first occurrence in that phrase. Use the same occurrence to derive the asked
  syllable positions from file 01's `phrase` for a speaking question (file 06). The whole
  phrase is heard, so the missing word is heard too: the question is whether the learner
  can write the word that this phrase calls for, which is what tells 的 from 得 and 地. It is
  dictation in its context, and is evidence for the word's written form and nothing more.
- **A loop with no new pattern** asks the same questions through phrases of patterns the
  learner has met, each `phrase_pick` being about the pattern of its own phrase.
- **A pattern whose `phrase_pick` cannot be played**, because it has one phrase and no
  other strip can stand beside it, is still shown, and its gap is still asked: the gap is
  about the word. The pattern's own skills stay unasked until a field can be made (4.5).

**Nothing is explained.** The lesson shows no statement of the pattern. The syllabus's own
statement of it (file 01's `pattern.form`) is in Mandarin that the learner may not have
met. The learner sees the pattern in phrases set against each other.

**What `phrase_pick` shows, and what it cannot.** A right answer shows that the learner
caught the phrase's words in their order and noticed the pattern's word, well enough to
tell the phrase from its nearest neighbour. It does not show that they know what the
pattern's word does. No row of pictures can say that a phrase is a question. Section 7
records this as the largest open risk of the module.

**What a pattern's standing means, then.** That the learner can follow phrases of the
pattern by ear and by sight, well enough to tell them from their neighbours. It is not a
claim that they understand the construction or could use it. The files that build on that
standing use it for no more: file 05 to quicken a phrase's pace, and file 04 to let a
grammar word be spelled. A test of understanding would need a choice between two
meanings, which needs drawn scenes. That is the fallback named in section 7.

### 4.11 Leaving, resuming, and loose ends

**Pausing.** Escape pauses. The pad reads no key itself (file 03): Escape comes to the
lesson engine, which closes a card if one is open, clears what was typed if anything was,
and otherwise pauses. It gives the trackpad back with `pad_leave`, so the cursor returns;
a trace in hand stays open, as file 03's paused state keeps it. Where the microphone is
open it is closed with `voice_hold`. The stage dims under a card with two symbols: "go on"
resumes, through `lesson_resume`, which takes the pad again; Escape again leaves. A click
on the stage resumes too.

- A pause in the middle of a question is an interruption (file 00 section 5.6): the
  answer still counts, and its timing does not.
- **The pad may also let go by itself**: when the window loses focus, the machine sleeps
  or the capture fails (file 03's `released` event). The lesson then pauses in the same
  way.
- **A take broken off by a pause** is set aside (file 06), and the microphone opens again
  only when the pause is lifted, not at once.
- **An answer in hand does not outlive a long pause.** Lifted within `recap_after` of the
  learner's last key or touch, the pause leaves the answer as it was. Lifted later, the
  answer is dropped as on leaving, with `pad_abort` or `voice_abort`, and the table below
  applies: the loop resumes with a recap, or, past `session_gap`, is closed, and the
  opening screen is shown.

**Leaving** is `lesson_leave`. A question in hand is dropped: the pad writes what was
written as an unfinished trace and records no attempt (`pad_abort`, file 03), the
microphone sets its take aside (`voice_abort`, file 06), and a choice not yet made is
nothing. An answer already given, whose score has not yet come back, is stored at once
as unscored, with its capture. Only speech waits for an asynchronous reply. Discard a
reply to an ended request and let file 06 catch up in the original profile.
Synchronous ink can also return an unscored result when a reference is missing
(file 03). That capture is available to the developer rescore tool.

An orderly app close uses this same leave path. After a hard crash, only attempts
committed before the crash are durable. A capture saved before its attempt commit
can be an orphan. The loop is still open and can ask an unanswered turn afresh
(file 02 section 4.17).

**Where a loop stands is worked out from the record.** `learner_loop` returns the loop as
it was when it began, then its teaching and recap events and its attempts, in the order
they were written. The items already taught are those the loop has named as introduced.
The questions already asked are its attempts. What comes next is worked out from those. So
nothing can be lost that was not in the step in hand, and the web view can be reloaded
under a lesson without the lesson noticing: `lesson_step` returns the same step, with the
same field in the same places.

**What is read from the record, and what is worked out afresh.**

- **What has happened is read from the loop's record.** The plan, introductions,
  recap marks and attempts as first stored determine which turns occurred and how
  they ended. A committed unscored attempt still records its lesson turn. A later
  rescore can change the evidence in file 02 while leaving the original verdict,
  recap outcome and completed turns intact.
- **An attempt answers the turn it matches** in node, skill and context, and in its
  prompt's `phrase`, `for`, `recap` and `closing`. The tries of one question share its
  `question_id` and are ordered by `try` (file 00), so a word's second `hear_pick` is a
  second turn, and not a later try of the first.
- **Select the next unstarted turn from the record and the present.** Use current
  proof and confidence, first tries from outside the loop and current askability.
  A late rescore can change the ranking for a closing question that has yet to be
  selected. A turn already presented stays in hand while the program runs. A new
  process checks again whether a question can be played as it prepares an unstarted turn.
- So the same loop, the same answers and the same present give the same next turn. The
  present can differ: a learner who reviews between two halves of a loop, or turns the
  microphone off, comes back to a plan with fewer questions in it.
- **A carried item is worked out against the build that is installed** when the next loop
  is asked for (file 02). Nothing of the old loop's plan is reused: not what the item
  brought, and not a pattern's phrases.

- **While the program runs, the core holds the step in hand**, with its question's ID,
  its field and its clips. A reload of the web view changes none of it.
- **After the program was closed or lost, the loop takes up at the start of a turn.**
  Whether a `confirm` had been dismissed makes no difference: either way the next turn is
  the same. A question that had no answer stored is asked afresh, under a new ID. A
  follow-up that was pending is dropped.
- A second copy of the loop's place, saved apart, could disagree with the record. That is
  why there is none.

**Coming back.** There is one clock for it. While the program runs, the time away is
counted from the learner's last key or touch in the run, which the core notes. The key
that begins a pause is such a key. After the program was closed or lost, that moment is
not known, and the time away is counted from the last thing the loop recorded. The
practice steps of an introduction are recorded too, so that is never long before the
learner really stopped. The time away is tested whenever the learner next acts in a
lesson: when a pause is lifted, when the machine wakes, when the opening screen is shown,
and when a run of any kind is started, the map's included. A row that reaches file 02
without passing this module, as a look, a destination or a restart on the map does, closes
such a loop there (file 02 section 2.1). So a loop that must be closed is closed before
anything else is written.

| Away for | What happens |
|---|---|
| Up to `recap_after` | The loop goes on where it stopped. |
| Longer, up to `session_gap` | The loop resumes, **with a recap** (below). |
| Longer than `session_gap` | The loop is **closed as unfinished**, with `learner_end_loop(loop, false, left_out)`. Its items that were never introduced are candidates again: they were not taught, and they cost nothing. Its items that were introduced and still have a skill unasked are **carried**, once (file 02 section 4.10): file 02 puts them first in the next loop the learner starts that can ask something of them, and counts them toward its five. |

`session_gap` is file 02's, and a loop stays in one session (file 02 section 2.1), so an
item cannot become known inside the loop that taught it. A loop that was left is closed
as unfinished too when the content or the program has changed since it began, however
short the time: its plan was made for the content it began with, and file 02 starts a
new session then.

**A recap is recorded.** `learner_mark_recap` names the items eligible at the start
and returns their mark. Each recap question records the mark and the loop item
(`prompt.recap`). Its first try counts for that item even when the question tests a
character or sound it brought.

- **A recap that was broken off is taken up under its own mark**, within
  `session_gap`. Keep the original verdicts of questions already answered and
  recheck the remaining contexts. Skip a remaining item if its assessment has become
  unavailable. Record the completed recap with `learner_finish_recap` before
  selecting any new introduction. The result names skips and authorizes or withholds
  those introductions. Late scores can supply future evidence while preserving the
  recorded recap decision.
- **A new recap, with a new mark, begins** when a loop that carries items starts, and
  when a loop is resumed after more than `recap_after` with no recap unfinished.
- **A recap that withholds new items does so for the rest of the loop** (step 4 below).
  The loop introduces none of them, and names them in `left_out` when it ends. A later
  recap of the same loop, under its own mark, passes `allow_new` false whatever its
  answers.

So a loop whose recap was cut off, by leaving or by the program being closed, takes it
up where it stopped, and does not go on to introduce what the recap would have left
out.

**A lesson left alone pauses itself**, after `recap_after` with no key and no touch, as
Escape would pause it. No key was pressed, though: the time away is still counted from
the learner's last real key or touch, so such a pause is already `recap_after` old when
it begins. A loop resumed just inside `session_gap` does not slip into a second session
with its next answer, since an open loop's rows stay in its session (file 02 section
2.1).

**The recap** is the same for a loop that resumes and for a loop that carries items.

1. Before anything new is introduced, each item already taught is asked one question: the
   first in its plan that is still unasked. A carried item's plan is the questions of 4.9
   or 4.10 for its skills that are still unasked. An item with no question left that can
   be played is not in the recap, and its mark does not name it. A recap that would name
   no item is not made: nothing is recorded, and the loop goes on.
2. **Right**: nothing more. The item's other questions take their turn.
3. **Wrong, or "don't know"**: the question runs its tries and ends on the answer, as any
   question does. Then the item is presented again, as the next turn (4.9): a word as 4.7
   describes, with its `watch` step where the question was a written one, and a pattern by
   the `strip` and `contrast` steps of 4.10. The item's plan starts again from its first
   question.
4. **If more than `recap_fail_share` of the recap's first tries were wrong, the loop takes
   on nothing new.** Items not yet introduced are left out, named in `left_out`, and are
   candidates again. The loop goes on with what it has. Calculate the share among judged
   first tries, including "don't know" as wrong. Skip unavailable or unscored questions in
   that denominator. With no judged tries, allow the remaining introductions. Where an
   earlier recap of the loop withheld them, that stands (above).

This is the answer to the caution in the decision on coming back (section 1). A loop whose
material has faded is made longer by exactly what was missed, and when most of it was
missed the loop becomes a second teaching of the same items and nothing else.

| Case | What happens |
|---|---|
| A loop of three words. The first two are introduced, the first is asked once and the second not at all. The learner is away for 20 minutes. | The recap asks the first word's next question and the second word's first. One right, one wrong: that is not more than half. The second word is presented again and its plan starts over. The third word is introduced. |
| The same, and both are wrong | Two of two. The third word is left out and is a candidate again. The first two are presented again and asked in full. The loop ends completed, with the third word in `left_out`. |
| The same, away for two minutes | Under `recap_after`. The loop goes on where it stopped, and the third word is introduced next. |
| The same, away for two days | The loop is closed as unfinished. The third word was never taught and is a candidate again. The first two are carried: the next loop holds them first and up to three new items. They are recapped as above, and if both are missed the new loop introduces none of its own. |
| One carried item, and it is missed | One of one. The loop is that item taught again, takes two or three minutes, and the next offer follows. |
| A carried item whose only unasked skills are spoken, with the microphone off | It is not carried: nothing can be asked of it now (`learner_set_askable`). Its spoken skills wait in review until speaking is on. |
| The learner goes to review instead of starting a loop | The loop is closed first if it is past `session_gap`. Its unasked skills are then owed in review (4.13). Whatever review asks is not asked again by the loop that carries the items. |
| The carrying loop is left unfinished too | Within `session_gap` it resumes like any loop. Once it is closed the items are not carried again: an item is carried once, and its skills still unasked are owed in review (file 02). |

Nothing here is a lock. Any recap question can be answered "don't know", and the learner
can leave again.

**What is not covered.** Carrying is for a loop that was cut short. A skill that a
finished loop could not ask, because the microphone was off or no field could yet be
made, is owed in review and nowhere else. A learner who never reviews keeps such skills
unasked (file 02).

**What the lesson engine can ask** changes, between runs and during one. It tells file 02
with `learner_set_askable`, first before the opening screen's offer is built and then
whenever it changes. Exclude `speak` and `read_aloud` while speaking as a whole is out,
which is the first row of the table in 4.15. Exclude handwritten and spoken questions
while their captures cannot be saved. Exclude `listen` while no sound can be played, which
is while the audio output is unavailable (file 05 section 6): file 02 then offers no loop,
since every introduction begins with a clip.

### 4.12 The opening screen, the opening checks and the examples

**The opening screen.**

```
┌──────────────────────────┬───────────────────────┐
│                          │                       │
│      ▢    ▢    ▢         │      ▪ ▪ ▪ ▪ ▪ ▪      │
│                          │      ▪ ▪ ▪            │
│                          │                       │
└──────────────────────────┴───────────────────────┘
   the next loop, as the        review, as the colours
   pictures of its words        of what is owed
```

- **The left half of the stage is the loop on offer**: one picture for each word it would
  teach, a pattern as the strip of its first phrase, a grammar word as the later mark. A
  technical term is drawn as the later mark as well, on its own and inside a strip: its
  English is words, and this screen has none. For a term the mark stands in for its
  English, which the lesson itself shows. The owner's decision. Pictures give away no
  Mandarin. A loop that was left and can still be resumed is shown here in its place, with
  the items already taught in their colours.
- **The right half shows available review.** The offers are fetched `offer_squares` at a
  time with `learner_review_next`. Draw one confidence square for each owed one that can
  be played, then fade the row where `learner_propose` counts more owed. When only extra
  practice is playable, draw a single outline square as the selectable review offer. A
  below-gap proof question counts as playable extra practice (file 02). Check the review
  batch for a playable context and fetch again with the rejected contexts excluded (4.13)
  before treating the right half as empty.
- **Draw the suggested offer at full strength.** It is the one selected when the screen
  opens. Arrow keys or Tab move among available offers, and "go on" starts the selected
  one. File 02 makes its suggestion without knowing what can be played. Where the
  suggested offer is absent or cannot be played, the first that can is selected: the loop,
  then review, then the spelling lesson.
- **When `learner_propose` says unsettled pressure is high** (file 02 section 4.9), the
  loop on offer is as small as loops get. The right half then also shows the unsettled
  nodes, from `learner_unsettled`, after the owed ones and fainter. That is how the
  screen says why.
- **With the pinyin tool on**, and either playable word presentations (`spell_next`) or
  playable first spelling questions (`spell_askable`), a third offer stands at the lower
  edge between the halves: a pitch shape over a blank. It starts a spelling lesson (4.13).
- **A reading** is on offer wherever a passage can be given (file 09 section 4.24): three
  short rows of pale bars at the upper edge between the halves. It is never the offer
  selected when the screen opens.
- With nothing left to teach the left half is empty. It is empty too when what is left
  cannot be taught in this build or with what is switched on, which file 02 reports as
  `waiting`. With nothing that review could ask now, the right half is.
- There are no words on this screen. The map is `M` and settings are Command with `,`.

**The first run.** On a new profile file 02 suggests the opening checks. The right half
shows them, lit, as the symbols of an ear, an eye and a hand, in place of review:
everything the stream then holds is a check of the search, and none of it is drawn as a
square. The left half shows the first loop, faintly: a learner may start it at once, since
nothing is required. Taking the suggestion:

1. the example of choosing;
2. the check by ear, then the check by sight: a word heard or shown, and eight pictures;
3. the example of the pad;
4. the check in writing: a picture, and a blank square.

- A learner at zero presses "don't know" three times. Nothing is shown after any of
  them, and the run goes straight on into the first loop without returning to this
  screen. That loop is asked for as the program's own choice (`asked_by` is `program`).
- Each check is fetched alone with `learner_review_next`, after the answer before it,
  since the next rung depends on that answer (file 02 section 4.11). The run goes on while
  what comes back has the purpose `edge`, and ends when it does not.
- The three ladders are built by one rule, so their first rungs are the same word. That
  is the case 4.6 provides for: nothing about the word is confirmed until its last check
  is answered.
- A learner who knows something is taken further up each ladder. They can leave at any
  point and what was found stands. What remains of the search then comes up in review.
- **A check that cannot be played** is left out of the run: the next request names it
  in `exclude` (4.5), and its search goes on from the same rung in a later run (file 02
  section 4.11). Before the pad can score, no check in writing is asked at all (section
  8).

**Examples: shown, not told.** No step carries a written instruction.

- **An example is a short silent script played on the stage.** A blue dot, the program's
  hand, touches down, slides and lifts, and the stage answers as it would to a finger. The
  key that acts lights in the band below. The content is blank: grey tiles for pictures, a
  plain stroke for a character, and the mark of a sound that pulses where a clip would
  play. It holds no Mandarin, so it teaches nothing and gives nothing away.
- **It lasts five to eight seconds** and "go on" ends it. The key card plays it again
  (4.18).
- **Each example plays before the first use of the way of answering it shows.** "First" is
  read from the record: no attempt of any of its types exists yet
  (`learner_exercises_seen`). So nothing has to be remembered about which examples were
  seen.

| Example | Plays before the first of |
|---|---|
| Choosing on the ring | `hear_pick`, `see_pick`, `phrase_pick`, `guess` |
| Pitch shapes | `tone_pick` |
| Sound tiles | `sound_pick` |
| The pad, with its keys | `trace`, `guided`, `write` |
| Building | `build` |
| Speaking | `repeat`, `echo`, `picture_say`, `see_say` |
| The gap in a phrase | `gap_write`, `gap_build` |
| Typing a spelling | `spell` |
| A word touched on a page | The first `page` step, while no `passage_pick` has been answered (file 09 section 4.18) |

"Show more", marking and "hear yourself" have no example of their own. The key card shows
them.

### 4.13 Review, a node opened from the map, and a spelling lesson

**Review** is asked for in batches of `review_batch` with `learner_review_next`. Each
offer carries its node, skill, purpose, owed flag and ordered contexts (file 02 section
3.5). Prepare the first playable context for the exercise. After a failure try the
remaining contexts, and exclude only the one that failed (4.5). An offer is used up by its
first submitted answer, or excluded for the run when none of its contexts can be played.

| Purpose | Asked as |
|---|---|
| `due`, `unasked`, `unproved`, `passage`, `consulted` | The skill's exercise, with the context `review`. `passage` and `consulted` are what a reading leaves owed (file 02 section 4.12). `unproved` is a skill answered right so far, and not yet often enough to rule out luck: it is asked again after a gap, without waiting for its memory to fade (file 02). A written skill is owed only where its stroke order is on record, and a skill of a term taught in a reading only once the sides it rests on have been taught (file 02 section 4.12). The check of 4.5 holds for whatever is returned. |
| `mixup` | `pair`, then one question by the skill's own exercise about one of the two. For a skill answered by choosing, that is a choice between the two. Through a character that contains them, where file 02 says so. It is coaching, as a follow-up is: the answer has just been shown, so the question is stored with the context `diagnosis` and earns no proof. Its prompt names the partner as `against` (2.1), which is how file 02 knows the pair was drilled and need not be offered again until it is confused again. |
| `speed` | The skill's exercise once more, with the context `review`. Nothing on the screen says that speed is the point. There are no timers. |
| `ahead` | A cold check, with the context `cold` |
| `edge` | A check of the edge search, fetched and asked as the opening checks are (4.12), with the context `cold`. |

- A sound's `listen` is asked by `tone_pick`, also where it is a check ahead of a sound
  that is `inferred`: one try then, as for any cold check. A neutral-tone sound's `listen`
  is asked by `sound_pick` where two carriers of its frames are met, and is otherwise not
  asked (4.5). `sound_pick` is also what a mix-up between two sounds is drilled with.
  There it is coaching, like every question after a `pair`, whichever sound it is about.
- A pattern skill uses any playable phrase offered by file 02. A grammar word uses a
  validated occurrence for `see_say` or `gap_write`. A `gap_build` offer also identifies
  the buildable character within that word (4.10, 4.16).
- **When a batch has no playable offers**, fetch the next batch, with everything rejected
  so far in this run named in `exclude`. Go on until a question can be played or file 02
  returns no offer. A run ends when the stream has no playable offer left, and a run of
  owed work sooner (next). The opening screen finds its review offer in the same way, and
  begins with nothing excluded.
- **A run is owed work or extra practice, and not both.** `lesson_start` with `review`
  begins whichever the first playable offer is: owed work where its `owed` flag is true
  (file 02), extra practice where it is false. A run of owed work ends on its closing
  screen (4.17) when the next playable offer is not owed. Extra practice is begun from
  the outline square, which the opening screen draws once nothing owed can be played
  (4.12), and goes on until it is left or nothing can be played. Work that falls due
  during it is asked when the stream returns it, and does not end the run.
- Review holds the trackpad as a loop does, and can be left at any moment. Nothing about
  it needs resuming: the stream is worked out afresh each time it is asked.

**A node the learner opened** on the map (file 08) is started with `lesson_start` and its
node. `learner_cold_check` returns the question to ask, put through a whole that contains
the node where it cannot be asked alone. The attempt's context is `free`. A node that has
been taught gets three tries and its `confirm`. One that has not is asked as a cold check
is: one try, and nothing shown after "don't know". A node about which nothing can be
played is not started, and the map is told why. After the answer the run ends and the
learner is back on the map. The run's last report says whether the answer was right (3.1),
and after a failure the map can show the route to the node, from file 02's
`learner_route`. File 08 section 4.11 says how it is shown. A run begun on the map and
left with `lesson_leave` goes back to the map as well.

**A reading** is a run of its own kind, and file 09 section 4.18 lays out its steps. It
holds the trackpad as a loop does, ends on the opening screen, and needs no resuming. It
is paused as a loop is (4.11), with no recap: a pause lifted after `recap_after` drops an
answer in hand and goes on from the step in hand, and one lifted after `session_gap`
leaves the reading.

**A spelling lesson** exists only while the pinyin tool is on (file 04). It is its own
kind of run.

1. `spell_next` gives the words whose spellings are ready to be shown, in file 04's
   order, bringing no more than `spell_new_max` new spellings, or one word alone where
   none fits under that (file 04).
2. **`spelling`**, for each word. The word stands in the square with a pitch shape for
   each syllable, over the character or characters said with it, as in a `bind` step:
   哪儿 is one syllable, and has one shape over its two characters. Its clip plays, and
   its spelling, from `spell_show`, appears under each shape, syllable by syllable, in
   the Latin face. Preparing the step with `spell_show` records nothing. Once all of
   the syllables are visible, the web view acknowledges the current step through
   `lesson_shown`. The core then records the word once through `learner_mark_spelled`.
3. **`tones`**, the first time a word with a tone change is spelled (file 04), and before
   that word's own `spelling` step: two rows over the same word, the shapes as said and
   the marks as written, with the syllable where they differ lit in blue, and the same
   for a few more words. The rule is shown by those examples and is not stated. From then
   on the `spelling` step of such a word lights the syllable whose mark is not its shape.
4. **`sounds`**, straight after the `spelling` step of a word whose new spelling is one of
   file 04's traps, where its conditions hold: two or three sound tiles on the ring, each
   playing when touched, each with its spelling under it once heard.
5. **`spell` questions**, once for each playable first question that `spell_askable`
   returns for the acknowledged spellings, with the context `review`. Recheck availability
   before presenting each question. The mark of a sound stands at the centre while the
   clip plays. Under it are the letters as they are typed, in the Latin face, and over
   them a box for the pitch shape, empty until Tab is pressed and then cycling through the
   shapes. A wrong try lights the part that did not match. `confirm` shows the spelling.

After that, a due `spell` skill comes through review like any other, for as long as the
pinyin tool is on (file 02).

A lesson may have no word to show and only questions to ask. A sound can come to meet
file 04's conditions in ordinary study, after the lesson that showed its spelling; and a
lesson can be left between a spelling shown and its question. `spell_askable` returns
such sounds, and they are reason enough for the offer (4.12). Without that, a first
spelling question could be lost for good: review asks only spellings that have been
asked before.

- **A spelling lesson, like the opening checks, ends on the opening screen**, unless the
  checks go straight on into a loop (4.12). Only a loop and a review have a closing
  screen.
- **Spelling resumes from acknowledged presentations.** A crash before the display
  acknowledgement leaves the word in `spell_next`. A crash after it can leave the
  sound ready for a question-only lesson. Multiple reports for one presentation
  produce one event. A stale report for a step already left cannot mark a word shown.

- **Tone marks and pitch shapes are not quite the same drawings.** The marks for the
  first, second and fourth tones are those shapes drawn small. The third tone's mark
  shows the full dip and rise, which its pitch shape draws only faintly (4.15), and the
  neutral tone has a shape and no mark. The `spelling` step shows each mark beside its
  shape, so the learner sees which stands for which.
- **A spelling appears nowhere else in a lesson**: not in a loop, not in review of another
  skill, not on the closing screen. Outside a lesson it is seen only on the map, in the
  two places file 08 allows (its sections 4.5 and 4.10).
- **The candidate bar**, which file 04 defines and file 08 uses for search, runs along
  the bottom edge of the stage. What has been typed is at its left, in the Latin face.
  The candidates follow in the Chinese face, each with its number, which is a key here
  and not a score. The highlighted one is underlined in blue.

### 4.14 Sound in a lesson

**When a clip plays.** In a question the prompt's clip comes from `audio_prompt`, asked
at the start of each try, and a repeat from `audio_replay`. Everywhere else a clip is
chosen by `audio_model`, which needs an ID for the moment (file 05).

| Moment | Clip |
|---|---|
| `meet`, `bind` | The word |
| `sound` | A sound said alone, or its frames |
| `part` | A sound part's own word, then the sound the character has in the item (4.7) |
| `strip`, `contrast`, `repeat` | A phrase, or a word to say again |
| `guess`, `back` | The word, after a guess; the word that a wrongly guessed picture belongs to, and nothing where it belongs to a character with no word the learner has met (4.8) |
| `confirm` | The answer, after a question that was not spoken |
| `model` | The reference of a spoken question that played no clip, and the model heard after a `say` step (4.15) |
| `pair` | Each side of a mix-up (4.6) |
| `tile` | A sound tile, with its place |
| `spelling` | A word, in a spelling lesson |
| `sentence`, `card`, `name` | In a reading (file 09): a sentence heard through, the word of a card or a describing sentence on it, and a name that was touched. Which of a reading's clips play at the learner's speed, at these moments and at `confirm` and `model`, is file 09's rule (its section 4.16). |

- **The ID of a moment** names what the moment belongs to, then the moment, then a count
  where one moment comes more than once. An introduction's moment belongs to the loop and
  the item's place in it. A moment of a question belongs to the question, by its ID. A
  moment of a spelling lesson belongs to the word. A moment of a reading belongs to the
  passage, and to the place in it of the sentence or the word. The same moment therefore
  always has the same ID, and so always the same clip.
- **A clip starts when its step is on the screen**, and never before its picture has been
  decoded and drawn.

**"Hear it again."** In a question, Space asks `audio_replay` and the replay is counted.
In any step that only shows, an introduction's, a `correction`, a `pair` or a `confirm`,
it plays the step's clip again and nothing is counted.

- In `picture_say` and `see_say` the prompt plays nothing, so Space does nothing while
  the question waits for its answer, at any try. The model is heard in the correction
  after a wrong try, and there Space plays it again like the clip of any step that only
  shows.
- For a question that played a frame, `audio_replay` returns the frames and the lesson
  engine plays again the one it played (file 05).
- While the microphone is open, the lesson engine first calls `voice_hold`, plays the
  clip, and calls `voice_begin` again when it ends, with that clip as the reference (file
  06). Otherwise the clip would be recorded and scored as the learner.

**Pace and voice.** Nothing on the screen says which pace is playing, that it has changed,
or whose voice it is. A second "hear it again" of a natural clip brings the careful one
(file 05), and that is not marked either. In the step of a reading that only plays a
sentence, the first already does (file 09 section 4.16). The learner hears it.

**Frames.** A neutral-tone sound is heard only in a frame, after a carrier syllable (file
05), and the carrier must not be taken for part of the word.

- A frame is drawn as two pitch-shape boxes side by side. The carrier's is grey and the
  neutral syllable's is black. No character stands over the carrier: file 05 knows a
  carrier as a sound, and the word it came from may be one the learner has not met.
- **In the `sound` step of an introduction** the usable frames play in turn,
  `frame_gap_ms` apart, so that the same syllable is heard sitting high after one tone and
  low after another. "Hear it again" plays the set again.
- **In a question, of any kind, one frame plays**, picked by the question's ID among the
  frames `audio_prompt` returned. A prompt is one thing to hold in mind, and a spoken
  answer is lined up with one clip. In `echo` the learner says both syllables, and only
  the second is judged (file 06).
- **In a `pair` step** one frame plays for each side, both on the same carrier, one the
  learner has met (4.6). `audio_model` returns the usable frames and the lesson engine
  picks.

**No sound effects** (file 00 section 12). A lesson plays nothing but reference clips and
the learner's own recording: no chime for a right answer, no tone for a wrong one, no
click on a key.

**Fetching ahead.** No step is shown before its pictures and clips are decoded (file 05
section 4.11). Every step lists, as `ahead`, what the next two turns may need: their
fields and clips, the next item's introduction, and the careful clip beside each natural
one. Some steps cannot be listed ahead: the first of a run, a check that is fetched only
after the answer before it, and a follow-up. Such a step arrives once its own pictures and
clips are ready. Until then the stage holds what it had, and `lesson:busy` says so. A clip
that a reading plays at another speed (file 09 section 4.16) is no asset, so it is not in
`ahead`: the core makes the stretched sound when it builds the step that plays it, or when
"hear it again" asks for it at a new speed, and the step is shown, or the clip played
again, once the sound is decoded.

**After a reload of the web view**, a step is shown again from its start. Where the
microphone was open it is closed first with `voice_hold`, then the prompt plays, then it
opens again: the same guard as for a replay.

### 4.15 Speaking in a lesson

**One spoken question**, in the order of work that file 06 lays down:

1. `speech_prepare` starts the service early where assessment is possible. When the run
   ends or is left, call `speech_rest` to keep the voice pool (file 06).
2. **The prompt and the reference.** For `echo` the clip plays, and it is the reference.
   For `picture_say` and `see_say` nothing plays. The reference is then the clip that
   `audio_model` would play to correct the answer, at the moment `model` (file 06 section
   4.4). It is chosen when the question starts, written into the prompt as `reference`,
   and it is the clip the learner hears afterwards. Before presenting the question,
   prepare `expected` with the utterance kind and judged positions (file 06 section
   3.2). Use `speech_can_score` on it and store it with the attempt when submitted.
3. **The microphone opens** when the prompt's clip ends, or, where nothing plays, when
   the prompt is on the screen, through `voice_begin(attempt_id, reference)`. Where
   assessment has become unavailable before the opening, or fails afterwards, the table
   at the end of this section applies.
4. **The open microphone is a blue ring around the centre**, whose thickness follows the
   `level` event. Blue is the program's hand, and here its ear. On a page, which has no
   centre, it is a blue line round the sentence being read.
5. The answer ends by quiet (file 06), by "go on", which is `voice_end`, or by "don't
   know", which is `voice_give_up`. These are the pad's keys. The lesson engine gives
   each of the two calls the time the prompt reached the screen, on the core's clock:
   the microphone cannot see the prompt, any more than the pad can.
6. **Left with nothing said**, the microphone closes by itself (`stopped`, with `idle`).
   The ring goes grey. "Go on" opens it again, and nothing is counted.
7. **While scoring takes long**, past `busy_after_ms`, the ring turns slowly. Past
   `score_timeout_ms` the answer is stored unscored and shown as one the scorer could not
   tell.
8. The verdict:

| Verdict | Shown |
|---|---|
| Right | The ring closes to a full disc for a moment. Then `confirm`, which plays the reference once: the scorer vouches only for the tones, so the learner checks the word against it by ear. |
| Wrong | The curve (below), and the reference is heard. For `echo` that hearing is the next try's own prompt. The ring opens for the next try. The "hear yourself" key is pointed out in the band. |
| Could not tell | The ring breaks into a dotted ring, in grey. No colour moves. Then `confirm`, and the "hear yourself" key is pointed out. There is no second try, because nothing was found wrong. |
| A take that cannot be judged | Beside the ring, a small grey symbol for the reason: nothing heard, too quiet, too loud, noise, cut off, interrupted. The microphone opens again at once, with `voice_retake`, and no try is used. After `retake_max` retakes the answer is stored unjudged and shown as one the scorer could not tell. |
| Speaking paused for the session | File 06 sends `paused` after `unusable_run` unjudgeable answers in a row. A card shows the microphone's symbol with a bar through it, and the reasons seen. "Go on" lifts the pause with `voice_resume`. "Don't know" carries on without speaking, and file 02 is told (4.11). |

**The curve.**

- Each syllable asked has a box as tall as the scale of file 06, 0 to 5, and as wide as
  the syllable lasts. One that was said and not asked, as a frame's carrier is, has none:
  `voice_feedback` marks each syllable `asked` or not (file 06 section 3.1). The model's
  curve is a wide grey line and the learner's is black, over it. Each is on its own
  speaker's scale.
- A stretch where the voice had no pitch is bridged with a dotted line, which
  `voice_feedback` flags, so that a gap does not read as a fault.
- The syllable at fault is outlined in blue.
- **Where the voice had to be is tinted**, faintly, in blue. For a third tone that tint is
  a flat band along the floor of the box, with no rise in it. The model's own rise at the
  end, where it has one, is drawn dotted: it is there, and it is not asked for. That is
  how "low is enough" is drawn.
- After a right answer the curve is shown only when the learner presses "hear yourself". A
  sentence read aloud in a reading is the exception: it has one try, so no next try opens,
  and its curve is drawn after every answer (file 09 section 4.18).

**Pitch shapes** are the program's way of writing a tone. Each is a small drawing in a
box: a level line near the top for the first tone; a line rising from the middle to the
top for the second; a line dipping along the floor for the third, with a faint dotted rise
at its end; a line falling from the top to the floor for the fourth; and a single short
dot for the neutral tone. The four with a tone are what `tone_pick` offers. All five are
what stands over the characters in a `bind` step, and what file 04's tone key cycles
through. A new sound's shape is drawn as its clip plays, so the shapes are learned by ear
and eye together and never explained.

**"Hear yourself."** `E` or `,` plays the learner's own recording, from `voice_play`, and
then the reference, at one loudness (file 06), with both curves on the stage. It never
plays by itself. In a reading the reference plays at the learner's speed (file 09 section
4.16).

**When a spoken answer cannot be assessed.** The model clip may still be playable, so the
learner can still say the word and hear it. What the lesson does depends on how much is
out, and this table is the one place that says so:

| What is out | The lesson engine | In a loop | In review | Until |
|---|---|---|---|---|
| Speaking as a whole. `speech.use` is off or paused for the session, no microphone is found or permission was refused, the service is down for the session, or neither tone proof holds (file 06 section 4.13). | Takes `speak` and `read_aloud` out of the askable set with `learner_set_askable` (4.11). | A substitute stands in for each spoken question (below). | No spoken skill is returned. | The cause ends. The askable set is sent again whenever it changes. |
| One utterance. One proof holds and this utterance needs the other, so `speech_can_score(expected)` does not cover it. | Checks each spoken context before presenting it or opening the microphone (4.5). | A substitute stands in for that question. | The context is excluded for the run. Another context of the same skill that is covered is still asked. | An install brings the missing proof. |
| Assessment fails with the answer already in hand. The service dies, a request passes `score_timeout_ms`, or the recheck made at scoring finds no coverage. | Stores the answer unscored with its recording, plays the model and moves on (file 06 section 4.10). | Nothing more. | Nothing more. | A later rescore may supply the evidence (file 02). A second failure in one session marks the service down, which is the first row. |

The substitutes, in a loop:

- `picture_say` and `see_say` become a `say` step. The prompt is shown, the learner says
  it to themselves, and "go on" plays the model. It is stored as practice, with the
  exercise `say_free` and no recording, and is never interpreted (file 02). It counts as
  a turn (4.9).
- An `echo` becomes a `sound` step with no repeating: the model plays and nothing is
  asked. It leaves no record and is not a turn.
- An introduction's `repeat` still records unscored practice while the microphone is
  available and enabled. With the microphone off or unavailable, the `sound` step plays
  twice and the `repeat` is omitted.
- A `sentence_say` has no substitute. The reading goes on without it (file 09 section
  4.20).

**Where permission was refused or no microphone was found**, the message that says so
offers to switch `speech.use` off. File 02 leaves spoken skills out of an item's values
only while that preference is off, so until it is, the closing screen and the map count
them as never practised.

### 4.16 Writing and building in a lesson

**When each of the pad's modes is used**, which file 03 left to this file:

| Mode | Used |
|---|---|
| Trace | In an introduction, after `watch`. After a third wrong try at a written question (file 00). |
| Guided | In an introduction, after the trace. |
| Recall | Every `write` and `gap_write` question. Nothing else is an answer. |

**A written question.** The stage is the square with its wings. The picture is in the
left wing and the clip plays. The square is blank but for the two faint lines at its
sides (file 03). "Go on" marks a character done. In a word, the finished character
shrinks to a small mark in the right wing and the square clears for the next. The lesson
engine opens the trace with `pad_begin` once `lesson_shown` has reported the prompt, and
ends the answer with `pad_finish`, to which it passes when the prompt reached the screen
and the `prompt_ms` it writes into the attempt. The pad cannot see the prompt for itself
(file 03).

**After a right answer the ink stays as it was written.** Behind it the reference
character fades in, in grey, and out again. It is drawn with the learner's own brush, at
the weight they chose and about as wide as an ordinary stroke (file 03 section 4.6). A
neat character covers it along its strokes. A rough one leaves grey showing beside its
strokes, where they are off their places. That is how the handwriting grade is shown: no
number and no mark, only how much grey can be seen and where. Grey also shows however
well a stroke lies, as a thin rim round one drawn thinner than an ordinary stroke and a
little where a lift tapers (file 03 section 4.6), and that grey is no part of the grade.
Whether the two are told apart at a glance is judged by eye in the first build (file 03
section 7).

**After a wrong try** the pad shows what file 03 section 4.10 lays down for the kind of
error, on the learner's own ink.

- What was wrong goes grey. What is right is drawn in blue.
- **Nothing is ever marked in red.** Red is the weak end of the confidence scale and means
  nothing else anywhere in the program.
- Whatever the kind of error, the correction ends with the whole character in grey
  under the ink, drawn as it is to trace. Then the pad clears, and the next try is again
  from memory. This is the "again after a miss" of the decision on a new character
  (section 1).
- A wrong stroke order is shown as file 03 gives it: the learner's own strokes replayed
  to the first one out of place, and then the right order. File 02's follow-up then asks
  for the character once more.

**A word of several characters** is one question, so its characters are judged together
when the last is done.

- Right: the fade plays behind the last character in the square, and at the same moment,
  small, behind each mark in the right wing.
- Wrong: each character that was wrong is brought back to the square in turn, in the
  order written, with its own ink, and is corrected as above. "Go on" moves to the next.
  Its mark in the right wing is outlined in blue. Characters that were right stay as
  marks. Then the wing and the square clear, and the next try starts from the first
  character: the question is about the word.

**A slip is not a mistake to be charged twice.** A finger on glass slips more than a pen
on paper. Three things soften it. The remove key takes a stroke back before "done", at
the cost of one mark against fluency and never of the answer. File 03 joins an accidental
lift and sets stray marks aside. And only the first try is evidence, with a missed item
asked again in the same loop. How often a character written with care is refused is not
known. Hands-on test 5 measures it against `slip_max`, which is a share of the times a
character is written, and section 7 says what changes if it is too high.

**Ink** is black on the paper ground. How wide it is drawn, and which of its values the
learner sets, is file 03's (its section 4.6). So is the grey reference of a character,
which is drawn with the same brush.

**Building.** The stage is the rows and then the ring, one after the other. A building
question opens on the rows alone. When a diagram is chosen the rows leave, and the ring
takes their place for the rest of the question. Neither has wings.

- `build_begin` gives the palette and the arrangements, once for a question. Every try
  shows the same tiles in the same places and the same diagrams, whatever the first try
  did to the learner's record of mix-ups (file 04). The rows show the arrangement
  diagrams. Each diagram is a small square divided by thin lines into its slots, with
  nothing in them. A touch chooses one.
- The ring then shows the offered tiles, each drawn from its strokes, in the order file 04
  gives them.
- **The centre holds everything else.** The picture stands small at its top. Under it the
  word stands in a row: characters already built in black, the character being built as
  its slots, plain outlines that fill in the order file 04 gives, and characters still to
  come as empty boxes. A character of the word that is not being asked stands already in
  place.
- `D` or `K` divides a slot. The rows return in place of the ring, for that slot alone and
  with the slot lit at the centre, and the ring comes back when a diagram is chosen. `Z`
  or Delete takes back the last thing done, a tile or a division.
- After the answer, file 04's reveal brings the character together at the centre in its
  true proportions.

**When building is used.** In an introduction, as the coming-together of a `parts` step
(4.7). As a question, once in the loop for each new character that can be built, before
its first written question: a lighter step on the way to writing. And in review, for the
`assemble` skill.

**The gap.** For `gap_write` the phrase's clip plays, and the phrase is set vertically in
the left wing, as Chinese can be, with an empty box where the word is missing. A column
holds twelve characters at the size of 4.20. A longer phrase runs on into a second column
and a third, each to the left of the one before, as vertical Chinese does. A phrase too
long for three columns is not used for a gap. The learner writes the word in the square.
For `gap_build` the phrase stands at the centre in place of the picture. Show the other
characters of the target word and put the slots only at the planned character's offset.
The assembled character takes that place when the answer is in. Each character is a
separate question and attempt.

### 4.17 Feedback without numbers

**The row** under the stage has one small square for each item of a loop, or for each
node of a review batch. A square shows how the item stands as a whole: file 02's combined
value for it, from `learner_confidence_map`, on the scale of 4.20. Before anything about
the item has been asked the square is an empty outline.

**The verdict** stands beside the answer in the `confirm` step, as two squares: a small
one in the colour the skill just asked had before the answer, and a full-sized one in
the colour it has after. `learner_record_attempt` returns both. The second fills over
`shift_ms`, running from the first colour to its own. Lighter and greener is better,
darker and redder is worse, and how far apart the two are says how much. A skill
answered for the first time has an empty outline for its first square.

- Both squares stay until "go on", so the verdict can be read with motion reduced, and
  does not rest on having watched a colour change.
- The scale runs from dark to light as well as from red to green (4.20), so the two
  squares differ in lightness and not in hue alone.

- That is the whole of the verdict. There is no tick, no cross, no word and no sound.
- An answer the scorer could not tell moves nothing.
- The item's square in the row then moves too, by as much as that answer moved the item
  as a whole. This is file 00's rule that after an answer the item's colour is seen to
  move.

**The weak part** is shown where it is. A correction marks the stroke, the piece, the
syllable, or, in a word, the character, whose mark in the right wing is outlined in blue.
The closing screen then shows which side of each item is weak.

**The closing screen.**

```
┌──────────────────────────────────────────────────┐
│          女                       好             │
│       (picture)                (picture)         │
│                                                  │
│   ear   ▪                         ▪              │
│   eye   ▪                         ▪              │
│   hand  ▪                         ▪              │
└──────────────────────────────────────────────────┘
        below, in the band: the next offer
```

- Each item stands with its written form and its picture, or with what stands in place of
  one: a technical term's shown English (file 09 section 4.6), a grammar word's later
  mark, a pattern's first phrase and strip, or, in review, a sound's pitch shape or a
  shape-only piece's empty mark.
- Under it are up to three squares: by ear, by sight and in writing. They are file 02's
  oral, reading and writing values for the item, from `learner_confidence_map`, each in
  its colour. A family that does not apply has no square. The three rows are named once,
  at the left, by three symbols: an ear, an eye and a hand.
- The darkest square is the item's weak side. Nothing else is said about it.
- The next offer stands below, as on the opening screen, so "go on" starts it. Escape
  goes to the opening screen at once: the run has ended, and nothing is left to pause.
- It shows no count of right answers, no time taken, no run of days and no praise.

### 4.18 "Show more", marking, and the key card

Each of these opens a card over the stage.

- **A card suspends the answer in hand.** While it is open during a question, the answer
  is interrupted (file 00 section 5.6): it still counts and its timing does not. On the
  pad the lesson engine calls `pad_help`, and while a card is open no touch is a stroke
  (file 03). An open microphone is closed with `voice_hold` first, and opened again when
  the card closes, as for a replay.
- **A card closes** with its own key pressed again, with "go on", or with Escape, which
  then closes the card and does not pause. The step is then exactly as it was before the
  card opened.

**"Show more"**, on `W` or `.`, is about one concept: that of the picture lit under the
finger, or the one concept whose picture or pictures stand on the stage.

- The approved pictures of the same concept that are not on the stage. File 01 approves
  up to three, so a step that shows them all (4.7) has none to add.
- One picture of what it is a kind of (`kinds`), where that broader concept has a picture
  of its own. Many do not: file 01 keeps most broader concepts for structure only.
- Up to `more_others` of the nearest things it is not (`near`), each with one line struck
  through it.

The card holds no Mandarin and no English, and plays nothing. In a question it says
nothing about which picture is the answer, because it describes whichever picture was
asked about.

**Marking as seeming wrong**, on `F` or `J`. The card offers what can be marked in the
step, each at a place on the ring:

| Place | What is marked |
|---|---|
| W | The picture that is lit or shown. Where a step shows several pictures of one concept (4.7), each has a place of its own on the card, fixed as the screen is built. |
| E | The clip last played, as the mark of a sound. Lighting it plays it again. |
| N | The character on the stage. In an `origin` step that is whichever form stood on the stage when the card was opened: the oldest form or the seal form, each marked by its own asset, or the strokes once the modern character is being written. Anywhere else, its strokes. |
| N, in a reading | The sentence in hand, as a text (file 09 section 4.18 says which sentence that is) |

A touch and a lift marks one, through `lesson_flag`. Lifting on the centre marks nothing.
A mark changes nothing in the lesson and nothing in the learner's progress (file 02). It
sends the item back to the review pages of files 01 and 05. A character's strokes can be
marked too: file 03 relies on that, and files 01 and 02 carry the mark.

**The card of a word**, in a reading, is file 08's card of that word (its section 4.9),
laid beside the word and closed as any card is. A touch lifted on the word opens it. File
09 section 4.21 says which words have one, and what opening it records.

**The key card**, on `` ` ``, is a drawing of the two groups of keys with each key's
symbol on it. The keys that act in the step in hand are black and the rest grey. With the
card open, "hear it again" plays the step's example once more (4.12).

**Mandarin on the controls.** A control shows its Mandarin in place of its symbol once the
learner is firm for reading on every word in it, in file 02's sense: a word's `read` is
firm, or, for a grammar word, its `read_aloud` or the `write` of its character is. File 00
section 12 names 好 for "go on", 再 for "hear it again" and 不知道 for "don't know". 不 alone
would say "no" and not "I don't know". The table of controls and words ships with the app
(2.4). It is fixed when tier 1 is built, from the words that tier has, and a control whose
word is not in the tier keeps its symbol.

### 4.19 Screens

| Screen | Holds | Words on it |
|---|---|---|
| The opening screen | The offers (4.12) | None |
| The stage | Every step of 3.2 | Mandarin only; pinyin in a spelling lesson; a technical term's English (file 09) |
| The pause card | "Go on" and "leave" | None |
| The key card, the "show more" card, the marking card | 4.18 | None |
| The card for speaking paused | 4.15 | None |
| The card of a word, in a reading | 4.18 | A technical term's English |
| The closing screen | 4.17 | Mandarin only; a technical term's English (file 09) |
| Settings, with the voice check, the profiles and the credits | 4.21 | English, and names as the licences require |
| Messages | No content installed (file 01). A damaged profile, or recordings that cannot be saved (file 02). The trackpad cannot be read, so the mouse is in use (file 03). The input-method notice (file 04). No sound can be played (file 05). Microphone permission (file 06). | English |
| The map, and one item's detail view | File 08 | Mandarin only; a spelling where file 08 allows one; on the fields sheet a field's English name, a technical term's English, and what the learner types to find a term (file 09) |

A profile picker is shown at the start only when more than one profile exists (file 02).

**A message** says what happened and what to do about it, in a sentence each. For example:
"Recordings can't be saved. The disk may be full. Writing and speaking questions are
switched off until this is fixed."

### 4.20 Visual direction

**What the screen is for.** One adult at a laptop, about ten minutes at a time, learning
to hear, read and write. The screen's work is to hold one thing still while it is looked
at, heard or written, and otherwise to keep out of the way.

**Colour.**

| Name | Value | Used for |
|---|---|---|
| Paper | `#F3F4F2` | The ground. A neutral near-white with no cream in it, so that the confidence colours read true. |
| Ink | `#000000` | Every character, every stroke written by the learner or by the program, every symbol. |
| Guide | `#C8CBC7` | What is there to be written over or looked past: the square's side lines, a character to trace, the model's curve, a carrier syllable's box, a picture wrongly chosen. |
| Azurite | `#1E5AA8` | The program's hand: the place under the finger, the dot that leads a stroke, the open microphone, what a correction points at, and on the map the plate of a selected tile, the cell of a selected sound and the disc of a selected region (file 08 sections 4.5, 4.6 and 4.8). |
| Ember to Leaf | `#8C2A1E` to `#A9D99C` | The confidence scale, and nothing else. |
| Blank | `#FFFFFF` | On the map alone (file 08 sections 4.5 and 4.6): the ground of a word or a sound that is unmet, and of a word, a character or a sound known by inference alone; a character or a pitch shape on the dark end of the scale; what stands on the plate of a selected tile, and a pitch shape and a spelling on the cell of a selected sound; and the number on a route's disc. |

The scale has seven stops, with values between them interpolated in OKLCH:

| Confidence | 0 | 1/6 | 1/3 | 1/2 | 2/3 | 5/6 | 1 |
|---|---|---|---|---|---|---|---|
| Value | `#8C2A1E` | `#9E4602` | `#A76604` | `#AF8306` | `#AFA22B` | `#A9BF68` | `#A9D99C` |

- **It runs from dark to light as well as from red to green**, as file 00 section 12
  requires. The stops were computed with equal steps of lightness while the hue turns
  through ochre. Their lightness still rises at every step under simulated loss of red,
  of green and of blue sensitivity, the smallest step being 0.064 on a scale of 0 to 1.
  This was checked by calculation while the file was written, and is checked again with a
  colour library in the scaffold (section 7).
- **Azurite is blue so that nobody can take it for a point on the scale.**
- **Nothing the program draws uses a colour of the scale except a confidence square**,
  and on the map the shapes that file 08 gives a value (its sections 4.5 and 4.6): a
  plate, a sound's cell, the band of a value that is inferred, and the square behind a
  character. Each shows the same value in another shape. A wrong answer is not red and a
  right one is not green. Pictures are the one exception to a screen of black, grey and
  blue: they keep the colours they were drawn in.
- The light end of the scale is close to Paper, so every confidence square carries a thin
  outline of Ink at a quarter strength.
- Text is never set in Guide. Azurite on Paper has a contrast of 6.2 to 1.

**Type.**

| Role | Face | Why |
|---|---|---|
| A character being studied | None: it is drawn from the stroke outlines of file 01 | What is read then has the strokes that are traced: the grey reference to trace runs along the centre lines of the same strokes (file 03 section 4.6). |
| All other Chinese: phrases, strips, the opening and closing screens, Mandarin on controls | AR PL UKai | It is the brush-style face the stroke data was cut from, so text and studied characters are one design. Bundled whole. Chinese text is marked as simplified, so that the web view picks mainland forms. |
| Latin: settings, messages, credits, and pinyin in a spelling lesson | Gentium | For its tone marks, and a warmth that sits beside a brush face. |

Sizes follow the stage, not the window. A studied character fills 0.7 of the square. A
written word at the centre of the ring is 0.6 of a cell's height. Phrase and strip text is
a twelfth of the stage's height. Latin text is 17 px on a 26 px line, with 13 px for
small print and 22 px for a heading, in lines of under 75 characters.

**Layout.** The stage of 4.1 is the whole of it: one centred rectangle in the proportions
of the trackpad, with everything a step needs inside it and one band beneath.

**Symbols.** One set of line drawings, in Ink, at one stroke weight, with no fill: the
controls of 4.2, the microphone and its six reasons, the mark of a sound, the ear, eye and
hand, the empty mark, the later mark and the wave of a sound part. The map adds seven of
its own, in the same hand (file 08 section 4.8). No emoji and no icons from a kit.

**Motion.** These move by themselves, and nothing else does: a stroke being written by
the program; a square's colour shifting; the earlier forms of a character giving way to
each other; a picture or a correction fading in or out, over `fade_ms`; the ring that
marks an open microphone or a wait (4.15); a full character narrowing into its squeezed
form or a built character coming together (4.16); and, on the map, a family of threads
coming in or going out and one view of the sheet giving way to another at a cut, each
over `fade_ms` (file 08 sections 4.18 and 4.12), and the sheet gliding to a selected tile
whose middle is off the stage while the learner changes the distance (file 08 section
4.7). Nothing bounces, and nothing else slides across the stage. With reduced motion, set
in the system or by `lesson.motion`, strokes appear whole and one at a time, a colour
changes at once, the earlier forms are stepped through with "go on", a ring or a
character is drawn in its end state, and on the map a family comes and goes at once and
the sheet is put in its place in one step. The glide is the owner's decision.

**Principles.**

1. The character is the only large thing on the screen.
2. Colour means confidence and nothing else. Apart from the pictures, the rest is black,
   grey, paper and one blue.
3. Only what answers the learner, or writes a stroke, moves.
4. No framed panels, no shadows, no textures and no decorative brushwork. The four cards
   of 4.18 are plain paper laid over the stage.
5. A lesson shows no number about the learner (4.17), and its words follow the language
   rule of each screen (4.19).

**What was turned down**, so that the look is a choice and not a default. A cream ground
with a serif and a clay accent: it is the commonest look of the moment, and a tinted
ground would shift every colour on the scale. A dark ground with one bright accent. Round
cards with soft shadows. And the decoration that Chinese courses reach for, red and gold,
lanterns, ink-wash textures: red here means weak, and the subject is the characters
themselves, which the stroke data already draws.

**A night theme** follows the same rules on a slate ground with chalk-white ink. It is
designed once the day theme is right, with its scale worked out again for a dark ground,
a counterpart for Blank, which cannot stay white beside chalk-white ink, and a preference
of its own.

**The map** (file 08) uses these colours, faces and symbols.

### 4.21 Settings and credits

Settings are the one part of the program written in English. They open with Command and
`,` from the opening screen.

| Section | Control | Kept as |
|---|---|---|
| Sound | Pace: follow my progress, always careful, always natural | `audio.pace` (file 05) |
| | Play the careful clip on a second "hear it again" | `audio.replay_slows` |
| | Speed of a reading's sentences and statements: one of five steps | `reading.speed` (file 09) |
| | Introducing voice. Shown only when more than one voice qualifies. | `audio.intro_voice` |
| | Other voices: as I get stronger, only where needed, from the start | `audio.variety` |
| | Output device | `settings.json` |
| Speaking | Use the microphone | `speech.use` (file 06) |
| | Microphone | `settings.json` |
| | Voice check: ten seconds of talking, in any language, sets the scale at once. It shows the level ring while it records, and afterwards only whether the scale is set, from `speech_calibration`. | A calibration row, through `voice_check_begin` and `voice_check_end` |
| | Judge consonants and vowels. Greyed until `speech_status` says the scorer is ready. The proof's report is shown beside it, because the choice is the learner's. | `speech.sounds`, through `speech_set_sounds` |
| Writing | Practice grid in the square | `lesson.grid` |
| | Stroke weight: a slider from thin to thick, which shows no number | `ink.weight` (file 03 section 2.3) |
| | Stroke ends: thin or full | `ink.ends` |
| | Pressure for a full stroke: a slider from light to firm, which shows no number | `ink.full` |
| | A sample stroke, drawn with the brush as these three stand, and again as a slider moves (file 03 section 4.6) | Nothing: it is drawn and not kept |
| Lessons | A guess first, where a word's parts are known | `lesson.guess` |
| | Motion: as the system, or reduced | `lesson.motion` |
| Pinyin | The pinyin tool. The map's search offers it as well, once (file 08 section 4.14). | `pinyin.use` (file 04) |
| Map | Use a pointer on the map. It changes nothing in a lesson. | `map.pointer` (file 08 section 4.8) |
| | The trackpad's knock as the finger comes onto each tile of the map: on or off | `map.knock` (file 08 section 4.8) |
| Profiles | Create, switch, rename, duplicate, archive, export, import, delete, and a guest | The profile commands of file 02 |
| About | The content version, the state of the speech service and of its proof, and the credits | |

**A slider** stands for a setting that is continuous: the stroke's weight and the
pressure for a full stroke, by the owner's decision. Its two ends are named in words and
it shows no number, since the sample stroke beside it is what shows the learner where it
stands.

- **Its left end is the least value of its preference and its right end the greatest**
  (file 03 section 4.11). The weight runs from thin to thick. The pressure for a full
  stroke runs from light, where a light press already draws a stroke at its full width,
  to firm, where only a firm press does.
- Settings are outside every run, so the cursor is free on this screen (file 03 section
  4.4), and a slider is dragged with the pointer.
- From the keyboard, Tab moves from one control to the next, as it moves between the
  offers of the opening screen (4.2). The right arrow key moves the slider in hand
  toward its right end and the left arrow key toward its left, one step at each press
  and never past an end. A step is a tenth of a millimetre of weight, or 10 of the force
  reader's unit of pressure, counted from the value as it stands. That is about a
  twentieth of either slider's length.
- **The value written has the shape that file 03 gives its preference** (its section
  2.3): the weight is rounded to two decimal places, and the pressure to a whole
  number. The slider then stands where the value that was written puts it.
- The preference is written when a drag is let go, and at each press of an arrow key.
  File 02 then records one change for a drag, and not one for every place the slider
  passed. While a drag lasts, the sample stroke is drawn from where the slider is.

**Credits** are the last page of settings, built by `lesson_credits` from the content and
from the app's own list: every source with its licence, and the pictures and earlier
forms by source with the attribution each asks for (file 01's `credits`); the voices
(`audio_credits`); the stroke data, the two typefaces, and the libraries. The web view
opens no database (file 00), so the core hands the page what it shows.

### 4.22 Time

- **One clock: the core's.** A touch has the system's own time for it, which file 03 puts
  on that clock (its section 4.1): it is not the moment the core heard of the touch. The
  microphone is stamped on the same clock (file 06).
- **The web view's times are converted to it.** When a prompt reached the screen, when a
  clip started and ended (file 05 section 4.11) and when a key went down are reported by
  the web view in its own time. The difference between the two clocks is measured as each
  step is shown, by a round trip: the web view notes its time, asks the core for its own
  with `lesson_clock`, and notes when the answer arrives. The middle of the trip is
  taken, so that the delay of delivery cancels, and the web view reports the difference
  with the step's times (3.1).
- **How fine.** The web view's clock is cut to whole milliseconds and its frames come
  sixty to the second at most, so the moment a prompt appeared is known to about 17 ms.
  On the battery in Low Power Mode the page of hands-on test 1 drew thirty frames to the
  second, and the moment is then known to about 33 ms. A key's
  time is the system's own time for the press, not the time the page heard of it.
  Thinking times run to hundreds of milliseconds and file 02's `think_floor` is 150 ms,
  so this is fine enough.
- Both clocks stop while the machine sleeps, and only for as long as it is halted. That
  can be much less than the time between the system's notice of sleep and its notice of
  waking: in hands-on test 1 one pair of notices lay 84 s apart and the clock stood still
  for 15.5 s of them, the machine having woken in the dark six times. So the length of a
  sleep is never taken from the core's clock. A step that spans a sleep is an
  interruption, and on waking the time away is tested as 4.11 says. The time away is
  the one thing counted on the wall clock, which runs through sleep: a machine asleep
  for an hour has been away for an hour.

### 4.23 Settings and starting values

Every value is a starting point.

| Setting | Start | Used in | Where it comes from |
|---|---|---|---|
| `stage_width` | 0.78 of the window's width | 4.1 | Design |
| `window_min` | 960 by 600 points | 4.1 | Design: a ring cell still holds a picture |
| `tile_dwell_ms` | 150 ms | 4.3 | Own guess. In hands-on test 1 a finger sliding across a word about 8 mm wide or a tile 5 to 7 mm wide stayed on it 66 to 98 ms at the median, and over 150 ms in a quarter to a third of crossings. Places of the ring's size were not measured |
| Guess chance of a spoken syllable | 0.25 with a tone, 0.5 neutral | 4.4 | There are four tones. A neutral syllable is judged only as short or long. |
| Starting pace, for each skill | The table in 4.4 | 4.4 | Own guesses, replaced from the first traces |
| `field_near_max` | 0.75 | 4.5 | Own guess, on file 01's scale of closeness |
| `again_gap`, `reask_max` | 3 turns, 2 | 4.6, 4.9 | Own guess |
| `watch_rate` | 600 ms for each box width of stroke | 4.7 | Own guess |
| `guess_field` | 4 pictures | 4.8 | Research: three wrong choices are enough, and more are themselves remembered |
| `pick_passes` | 3 | 4.9 | Three right answers on eight pictures meet file 00's guess rule |
| `first_gap` | 2 turns | 4.9 | Research: a first question a few items later is kept better. The number is a guess. |
| `recap_after`, `recap_fail_share` | 5 minutes, 0.5 | 4.11 | Own guess |
| `offer_squares` | 24 | 4.12 | Design |
| `review_batch` | 10 | 4.13 | Own guess |
| `frame_gap_ms` | 600 ms | 4.14 | Own guess |
| `slip_max` | 0.05 | 4.16 | Own guess |
| `shift_ms`, `fade_ms` | 400 ms, 150 ms | 4.17, 4.20 | Design |
| `more_others` | 3 | 4.18 | Own guess |

Kept in other files and read or set here:

| Setting | File | What this file does with it |
|---|---|---|
| `sound_hint_min` | 01 | Read in 4.7. File 01 keeps it, with its starting value, and its report reads it. |
| `session_gap`, `phrase_new_words`, `fluent_min`, `think_floor` | 02 | Reads or cites them (4.4, 4.10, 4.11, 4.22). |
| `shift_tap_max`, `legible_pass`, `pause_ms` | 03 | Reads them (4.2, 4.4). |
| `spell_new_max` | 04 | Reads it (4.13). |
| `timing_tolerance` | 05 | Holds its clocks to it (section 7). |
| `quiet_ms`, `busy_after_ms`, `score_timeout_ms`, `retake_max`, `unusable_run` | 06 | Reads them (4.4, 4.15). |

### 4.24 The shared example

- **The first run.** A profile is made without a question (file 02). The opening screen
  shows the first loop faintly on the left, and on the right, lit, an ear, an eye and a
  hand. The learner taps Shift. The example of choosing plays: a blue dot touches a
  corner, slides along the edge and lifts. Then a word is heard, and eight pictures stand
  on the ring, none of anything the learner has met. They press `Q`. The same word is
  shown, with the same eight pictures in new places, and they press `Q`. The example of
  the pad plays, a picture stands beside a blank square, and they press `Q` again. Nothing
  was shown after any of the three. The first loop starts: 女, then 好.
- **女 is met.** The picture of a woman, alone: that meaning has one approved picture,
  and a meaning with two or three is shown by all of them side by side (4.7). The clip
  plays, and the dipping shape of its tone is drawn under the picture. Then the sound
  said alone. The example of speaking
  plays, and then the blue ring opens: macOS asks for the microphone, once. The learner
  says it. That is practice and is judged by nobody.
- **Its character.** 女 stands alone in the square. If file 01 has checked it as a picture
  character and holds its earlier forms, the woman's picture returns, gives way to the
  oldest drawn form, then to the seal form, and then the blue dot writes the modern
  character in three strokes. The learner traces it over the character in grey, and
  writes it once more on a blank pad with each stroke checked. Then 女, the picture and
  the clip together. The loop records the word, the character, the sound and the meaning
  as introduced, with the stroke order traced.
- **好 is met.** Its one picture and clip, and its sound repeated. Its pieces come first.
  子 is new and has a hint: it is shown alone, is watched, traced and guided, and then
  stands with a picture of a child beside it. Then 好 alone. Then its parts: 女 lights
  beside the woman, 子 beside the child, `build_reveal` draws them together side by side,
  and the picture for "good" returns. Had the formation of 好 not been checked, the pieces
  would have lit and nothing would have been drawn together. Six strokes are watched,
  traced and guided. Then 好, its picture and its clip together.
- **The first question** comes only now, two turns after 女 was met: its clip plays and
  three pictures stand on the ring, the woman, the child and "good". Three pictures are
  all the learner has met, so the guess chance is declared as one in three. They lift on
  the woman. The other two go, the clip plays, and 女 stands at the centre with two
  squares beside it: an empty outline, and the skill's first colour.
- **A wrong choice.** Later the learner hears `hǎo` and lifts on the woman. That picture
  loses its colour. The clip plays again, and they lift on "good". The stage clears to
  that picture, 好 and the clip, and of the two squares beside it the second is the darker
  and redder: only the first try counted (file 02). File 02 returns a follow-up. 女 and 好
  are each shown and heard, one of them is heard again, and the choice is between two
  pictures. 好 by ear is asked again three turns on.
- **Its sound.** `hǎo` is heard alone and the ring opens. The learner says it low, with a
  creak at the bottom. The scale is still provisional, since the loop has only third
  tones, but a third tone that creaks is right even so (file 06). Asked the same way with
  a plain low voice it would have come back as one the scorer could not tell: the ring
  breaks into dots, no colour moves, and the clip plays again.
- **Built, then written.** The rows show the arrangements, and the learner lifts on side
  by side. The ring shows the pieces they have met, fewer than eight, so the guess chance
  is declared from what is shown (file 04). At the centre, under the picture, two outlines
  wait. They place 女 and 子 and tap Shift. A few turns later the picture for "good"
  stands in the left wing, the clip plays, and the square is blank. Six strokes, one of
  them removed with `Z`, and a tap of Shift. The answer is right. The reference fades in
  behind the ink, and grey shows round the cramped 子.
- **Spoken.** The picture for "good" and the blue ring. Nothing has played. The learner
  says it. The scorer finds a third tone: right. Then the clip is heard once, because
  only the tone was judged. The answer is declared at a guess chance of one in four, so
  `speak` on 好 is not yet proved. It is waiting for proof: review asks it again later,
  as `unproved`, and meanwhile it is not counted against the learner (file 02).
- **The close.** The last question is 女 by ear once more, which has gone best. The
  closing screen shows 女 and 好, each over three squares.
- **你好, in a later loop.** 你 and 好 are both met and both carry meanings, so the item opens
  with a guess. 你好 stands at the centre, and four pictures are on the ring: a greeting,
  "good", "you", and the nearest other meaning. The learner lifts on "good". At once the
  greeting's picture stays and the word is heard, and 你 and 好 light in turn with their own
  pictures. The picture for "good" is shown with 好, written and spoken, which is the word
  it belongs to, and leaves. Then the word is met in the usual order. Its first syllable
  is `sound:ni2`, which is new, since 你 alone is said `ni3` (file 01): its rising shape is
  drawn, and it is repeated. The first time 你好 is asked by ear, the picture for "good" is
  in the field. Written, 你好 is one question: 你 shrinks to a mark in the right wing when it
  is done, and 好 follows.
- **A break.** With 你好 and one other word introduced and a third to come, the learner
  is called away for twenty minutes. On return the loop asks one question on each of the
  two before anything else. One is missed: it is presented again and its questions start
  over. Then the third word is met.
- **吗.** In its own loop 吗 has no picture. Where one would be stands the later mark. Its
  sound is heard in two frames, `wǒ ma` and `shì ma`: each is two boxes, the first grey
  and the second black, with its dot sitting at a different height each time. Its
  character is watched, traced and guided. Later in the loop one frame is heard again and
  the learner repeats it: that is `echo`, a question about `sound:ma5`, of which only the
  second syllable is judged. In a build without file 06's `connected` proof the frame is
  only heard again: the step plays the model and asks for nothing (4.15). Nothing is
  asked about the word.
- **你好吗.** The phrase loop for the question pattern shows 你好吗 with the greeting's
  picture under 你好 and the later mark under 吗. Then 你好。 stands over 你好吗？, with 吗
  lit in blue, and each is heard. Asked by ear, the learner chooses between two strips,
  one with the mark and one without. Then the clip plays, 你好 stands in the left wing,
  set vertically over an empty box, and the learner writes 吗 in the square. That is a
  direct answer for `char:吗`, `write` (file 02).

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| The lesson's state held in the Rust core, and a loop's place worked out from the record | The web view can be reloaded under a lesson, and a second copy of the state could disagree with the record | Research pass, read in source: since Tauri 2.11 the web view is reloaded by default when its content process ends | Save a snapshot of the step in hand after every answer |
| A new `lesson` crate beside `graph`, `learner`, `ink` and `trackpad` | What comes next is a pure function of the loop and the record, and can be tested without a window | Design choice | Keep it inside the app's command layer |
| Svelte 5 runes for what the web view holds; no state-machine library | The web view only draws the step it is given | Research pass: the one small library found calls itself deliberately minimal, and the larger one returns stores, not runes | That small library |
| Types generated from Rust with `tauri-specta` | Commands, events and channels typed once, as file 00 requires | Research pass: version 2.0.0-rc.29 of 13 November 2026, still a release candidate, pinned to exact Tauri versions; its tests cover channels. The scaffold pinned 2.0.0-rc.30, which requires Tauri 2.13 or later | `ts-rs` 12.0.1 for the types, with command wrappers written by hand |
| The program's own stroke animation: the stroke's outline as a clip over its centre line drawn thick, with the dash offset animated | Small enough to own, and it draws from file 01's strokes, which are already in the coordinates of file 00 | Research pass: this is how Hanzi Writer draws (MIT, read in source at 3.7.3). Its data has open faults that file 01's stroke check already screens for. | Hanzi Writer itself |
| No shape morphing | Bending a picture into a character gives blobs between unrelated shapes, and the libraries are stale or limited | Research pass: one library untouched since 2019 and blind to holes; one that animates only the first sub-path; one whose free licence is not open source. Safari has no CSS `d` property. | None needed: a fade between real forms |
| Earlier forms from Wikimedia Commons' collection of ancient Chinese characters | Real forms, as drawings, for the characters that are pictures | Research pass: 263 oracle-bone, 1,558 bronze and 3,123 seal drawings, declared public domain by the collection's own template. The site the drawings were made from states that its rights are reserved, so the licence is confirmed at fetch (file 01). | Seal forms from a typeface that carries them, and no older form; or no earlier forms at all |
| AR PL UKai for Chinese text, with studied characters drawn from stroke outlines | One design for the character that is read and for the strokes that are traced, which run along its centre lines (4.20) | Research pass: the stroke data was cut from this face. Arphic Public License; unchanged since 2008; it covers the simplified and traditional standard sets. | LXGW WenKai GB 1.530 (OFL), whose pen-like strokes differ visibly from the outlines |
| Gentium for Latin | Open, with the full set of tone marks | Research pass: OFL; its makers describe the range of marks as comprehensive | Andika, from the same makers |
| Both faces bundled whole, not cut down | A few megabytes, and no step that depends on which characters the content holds | Research pass: the system's own kai face may not be installed | Cut down to the build's characters with `pyftsubset` |
| Colours given in OKLCH | A scale with even steps of lightness can be stated directly | Research pass: supported in Safari since 15.4, and the web view follows the system's | Hex values worked out ahead, as in 4.20 |
| Keys heard on the window, read by position, with the default action stopped | No editable element has focus, so an input method cannot take the keys | Research pass, read in WebKit's source: no input context exists for content that is not editable; a modifier pressed alone arrives as its own key event | Read keys in the native layer, as file 03 holds in reserve |
| The cursor hidden by file 03's capture layer, not by Tauri's own calls | One owner of the cursor for the whole lesson | File 03 | Tauri's calls to hide and hold the cursor, which the research pass confirmed exist |
| Pictures fetched and decoded before a step is shown | The app's own URL scheme gets none of the browser's caching | Research pass: a WebKit developer's statement on scheme handlers; `decode()` on an image has been in Safari since 11.1 | Draw pictograms inline as vector graphics |
| Loads never cancelled part-way | Answering a request the web view has already cancelled ends the process | Research pass: an open defect in the web view library Tauri uses | None needed |
| One clock, the core's | The web view's time is cut to a millisecond and tied to frames | Research pass, read in WebKit's source | Take key times in the native layer too |

Exact versions of Svelte, SvelteKit and Tauri are fixed when the project is scaffolded.

## 6. Failure cases

| Case | What happens |
|---|---|
| The web view reloads during a lesson | `lesson_step` returns the step in hand, with the same field. Strokes already written are still in the core and are drawn again. An open microphone is closed, the prompt plays, and it opens again. |
| A key, a click or a clip's report arrives for a step that is no longer in hand | It is ignored. |
| The app closes, or is lost to a crash, during a loop | Nothing that was recorded is lost. Coming back follows 4.11, and the loop takes up at the start of a turn. |
| The content or the program is changed while a loop is left | The loop is closed as unfinished. Its taught items are carried like any others. |
| An introduction is cut short | It starts again from its first step. Practice attempts already stored stay as they are. |
| Fewer than eight pictures can be put in a field | The field is smaller, and the guess chance is declared from the number shown. |
| Fewer than two | The question cannot be played (4.5). It is not asked, and its skill stays unasked until a field can be made. |
| Two strips, or two choices of any kind, would be drawn alike | One is left out. With fewer than two left the question is not asked. |
| Nothing that a review batch returns can be played | Review ends on its closing screen. |
| The system cancels a touch | Nothing is chosen, and nothing is counted (4.3). |
| A run is left while an answer is still being scored | The answer is stored unscored and is scored later. The late reply changes nothing (4.11). |
| A phrase is too long for three columns in the left wing | It is not used for a gap. |
| A concept has only one approved picture | That picture is shown each time. |
| A picture fails to load | Its place is left empty and the miss is logged. If it was the answer's picture the question cannot be played, and is not asked (4.5). |
| A character has no earlier forms | There is no `origin` step. It is introduced through its parts, or simply shown. |
| A sound part's own word has not been met | The part lights as a piece and nothing is played. |
| A pattern has no contrast pair | The first phrase is shown once more with the pattern's word lit. |
| Only one strip can be offered | `phrase_pick` is not asked. The phrase is still shown, and its gap is still asked. |
| The trackpad cannot be read | The mouse is used, with the cursor visible, and a message says so (file 03). |
| No sound can be played | A message says so (file 05). No loop is offered or resumed meanwhile (file 02 reports `waiting`), a loop in hand waits as file 05 section 6 says, and review leaves out the questions that need a clip (4.5). |
| Another trackpad is in use than the one the stage was laid out for | The run's first touch shows it. The stage is laid out again, the new size is kept in `settings.json`, and that touch chooses nothing. |
| A system gesture or another app takes the focus, or the machine sleeps | The pad lets go, the lesson pauses, and the answer in hand is interrupted. On coming back the time away is tested (4.11). |
| No microphone, or permission refused | A message says what to allow. The run goes on as 4.15 describes for a lesson without the microphone. |
| The microphone is left open with nothing said | It closes by itself and the ring goes grey. "Go on" opens it again. |
| The speech service is down, or the proof does not cover the prepared utterance | The table of 4.15. An answer the recheck at scoring turned away stays unscored until there is matching coverage (file 06 section 4.13). |
| Speaking is paused for the session | The card of 4.15. |
| A recording or a trace cannot be written | Nothing is recorded for that answer (file 02). A message says so. Written and spoken questions are left out until captures can be saved again, and file 02 is told with `learner_set_askable`. An introduction leaves out its `trace` and `guided` steps meanwhile, so the character's stroke order stays to be introduced (file 02 section 4.10). |
| The database cannot be written | The answer is refused (file 02) and the step stays on the screen under a message. |
| Nothing is left to teach | The left half of the opening screen is empty. Review goes on. |
| A learner never reviews | Loops shrink (file 02). Items of a loop that was cut short still open the next one. Skills that a finished loop could not ask stay unasked. |
| The recap finds that nearly everything has gone | The loop takes on nothing new and teaches the same items again (4.11). |
| The learner opens a node from the map while a loop is open | It runs as an attempt with the context `free`. The loop stays open and is offered again afterwards. |
| An input method is active | The keys still act, since nothing editable has focus. In a typing context file 04's notice applies. |
| A typeface file is missing | The system's kai face is used, then its default face, and the miss is logged. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| A learner can follow every way of answering from a silent example | The first real loops: whether the first question of each kind is answered with no wrong key and no card opened, and where the learner stalls | A line of English under an example, shown once. That would put English beside a lesson, so it is the learner's decision. |
| Phrases set against each other are enough for a learner to work out what a pattern's word does | After ten patterns: `phrase_pick` on phrases not seen before, and the learner's own account of each pattern | Drawn scenes for the patterns that fail, made and reviewed like other pictures; or a note in English in a pattern's detail view, outside the lesson. Either is the learner's decision. |
| A guess first helps, and a wrong guess does not stick | Compare, from the record, later recall of words taught with and without a guess, and how often a wrongly guessed picture comes back as a mix-up | Switch `lesson.guess` off by default |
| Asking first, showing again what was missed, and taking on nothing new past one half is the right way back into a loop | The share of recap questions missed, by time away; recall of carried items later | Move `recap_after` and `recap_fail_share`; or always present every item again |
| Of the times a known character is written with care on the trackpad, no more than one in twenty is refused | Hands-on test 5: characters the learner knows well, each written ten times with care. The share of those writings refused, by kind of error. | Loosen file 03's shape thresholds. If that lets wrong characters through, a first try that fails on the shape of one stroke alone and is right at the next try is graded as a hard pass and not as a miss, which is a change to file 02's rules. |
| A place on the ring can be found quickly by a finger that is not looked at | Hands-on test 1 found it so. On the ring 39 choices of 40 were right in the smallest window and 40 of 40 at full screen, in 0.87 and 0.83 s at the median and 1.4 s at the 90th in 100. The first touch was on the place in 8 or 9 of 10 and a slide mended the rest, and one touch of 80 was withdrawn. On the rows of six, 23 of 24 were right, in 0.91 s. A ring place is 42 by 26 mm on this pad. The four places at the foot of the stage were not tried | Larger cells, with fewer of them; or keys for the eight places |
| A touch at a corner or an edge of the trackpad arrives as an ordinary touch. File 03 takes as its pen a touch that is not resting, and the system may mark touches near the edge as resting. | Hands-on test 1 found it so: of 80 touches at the rim, ten at each ring place, 78 arrived as ordinary touches and two were not sensed, and all 40 made a little inward arrived. None was marked as resting | Draw the ring's places inward from the edges; or take a resting touch as a choice while the ring is shown |
| A loop takes about ten minutes | The lengths file 02 works out for real loops | Lower `pick_passes`, or have file 02 lower the number of items |
| A spoken answer is right by chance about one time in four for each syllable | Score recordings of the wrong word against each prompt, with `speech prove --recordings` | Declare the measured figure |
| Slow proof of spoken skills does not choke the flow of new material. File 02 asks a skill waiting for proof again in review and does not count it as unsettled while it waits. File 04 does not wait for a spoken skill to be proved before a word may be spelled, and leaves speaking out while `speech.use` is off. | File 02's simulated learners, with these guess chances: the number of review questions before a one-syllable word's `speak` is proved | Ask spoken skills more often in a loop; or shorten file 02's `prove_gap` |
| One right answer to a loop's check by ear or by sight is a fair sign that a brief presentation will do in place of the full one. It is not counted as proof: three answers with nothing confirmed between them were one guess, not three. | The share of sides so passed whose first questions in the loop are then missed | Teach every side in full |
| Holding back what was right until a word's last check is answered does not puzzle the learner | The first runs of a learner who knows something | Check one side of a word in a run, and the others in later runs |
| A learner cannot work out a choice from the other pictures alone | Compare skills proved by choosing with the same word's spoken and written answers | Count only the pictures the learner is not firm on when declaring a field's guess chance |
| Recognition left unproved by the small fields of the first loops is proved soon enough afterwards, by review's `unproved` questions | The number of loops before the first phrase loop can be offered | Ask by choosing until proved, however small the field |
| Skills that a finished loop could not ask are few, for a learner who never reviews | Count them in the record | Have each loop take up a few of them |
| The earlier forms may be used, and look like what they come from | Read the licence at fetch. The learner looks through them beside their pictures (file 01). | Seal forms from a typeface, or no earlier forms |
| The centre lines of tier 1 animate cleanly | Play every tier-1 character once | File 01's replacement centre lines; draw a stroke whole where its line is still bad |
| The Chinese face reads well at the size of a strip and covers every character of the build | Scaffold | LXGW WenKai GB |
| The confidence scale reads in order, to this learner and under simulated colour blindness | The seven stops checked with a colour library; shown to the learner in order and shuffled | Fewer, wider steps; or one of the published scales that run dark red to pale green |
| The two clocks agree to within file 05's `timing_tolerance`, also while pictures are being decoded | Scaffold: a key pressed in time with a recorded click, with and without load | Take every time in the native layer |
| The cursor stays hidden and frozen through a whole loop | Hands-on test 1 found it so: with the pad held for ten minutes, the cursor did not move in 601 readings and was not seen, and all 172 prompts were answered by touch | Take the trackpad again at each step |
| The generated types work with the Tauri version in use | Scaffold | `ts-rs`, with wrappers by hand |
| Leaning a word's spoken skills on its heard ones is enough to keep a wrong word in the right tone from being credited | The share of spoken answers the learner, hearing themselves beside the model, finds were the wrong word | A forced choice between the word and the other words the learner has met, once file 06's sound scorer is proven |
| `F` and `J` are not pressed by accident | The share of marks that the learner then cancels on the review page | Ask for the key twice |
| Nine questions on a word in one loop are not wearying | The share of loops left unfinished, by place in the loop | Lower `pick_passes` |
| Teaching a word through all its approved pictures at once helps its meaning form, and their variety does not cost recall of the word | Compare, by the pictures that the content holds for each word, the first questions on words taught through one picture with those on words taught through two or three. The comparison is a rough one, since the two groups of words differ in kind | Put to the owner: the first approved picture alone in steps 1 to 3 and in step 7 (4.7), with the others still met in questions and through "show more" |

## 8. Build steps and acceptance checks

The lesson engine comes at step 3 of the overview's build order. That step also builds,
ahead of their own steps, the three things it cannot run without: file 03's capture layer,
because choosing is by touch, its `ink_reference`, from which a `watch` step draws, and
file 04's `build_reveal`, which a `parts` step uses. The last two only read file 01's
data. The pad's scoring and modes arrive at step 4, speech at step 6, building at step 7,
fields and readings at step 8, and the pinyin tool at step 9. Until a kind of exercise
exists, `learner_set_askable` leaves its skills out, and they are asked as unasked skills
once it does. Each group below names the step at which it can first be checked.

| Overview step | Taught | Asked | Captured |
|---|---|---|---|
| 3 | Sound and picture. The character, with its earlier forms or its parts. Stroke order watched, and not yet traced. Patterns, by strip and contrast. | By choosing: `hear_pick`, `see_pick`, `tone_pick`, `sound_pick`, `phrase_pick`, and the guess | Nothing: a choice is a response |
| 4 | Also `trace` and `guided`, so that a character's stroke order counts as introduced | Also `write` and `gap_write`, and the opening check in writing | Stroke traces |
| 6 | Also sounds and words said after the model | Also `echo`, `picture_say`, `see_say` | Recordings |
| 7 | Nothing more | Also `build` and `gap_build` | Nothing more |
| 8 | Technical terms, with their English where a picture would stand, and a term that needs its context in a reading (file 09) | Also `passage_pick` and `sentence_say` | Nothing more |
| 9 | Spellings | Also `spell` | Nothing more |

**A profile begun at an earlier step loses nothing.** A character that was watched and
never traced has no stroke order on record, so file 02 keeps its word a candidate, and a
loop teaches its writing once the pad can (file 02 section 4.10). Every other skill that
could not be asked is owed as unasked once it can be.

1. **The stage and touch** (step 3).
   - The stage has the device's proportions. The square's place on it equals the `box` a
     trace records: `x` 0.197 and `w` 0.606 on this pad.
   - `lesson_offer` returns the proportions last known, and the stage is laid out from
     them. With another trackpad attached, the first touch of the run lays the stage out
     again, the new size is kept in `settings.json`, and that touch chooses nothing.
   - The cursor is hidden from `lesson_start` to the end of a run, through steps of every
     kind. It returns on a pause, on leaving, and when the run ends.
   - A touch in a corner of the trackpad lights the ring place in that corner. Sliding
     moves the light. Lifting chooses. Lifting on the centre chooses nothing, and the
     attempt's `changes` is 1. A second finger chooses nothing.
   - A touch whose last sample lies inside one place, and whose `up` carries a position
     half a millimetre inside the next, chooses the first.
   - A sound tile plays only once the finger has rested `tile_dwell_ms`. Its plays are in
     the response's `touches` and not in `replays`.
   - With a mouse a click chooses, and the attempt's `device` is `mouse`. A digit key
     chooses the place of its number, and the `device` is `keys`.
   - The place a touch chose is worked out in the core: with the web view stopped, a
     touch and a lift still store the attempt.
   - A report that names a step no longer in hand changes nothing.
   - A touch that began before `lesson_shown` was reported for its step chooses nothing.
   - A touch that file 03 reports as cancelled chooses nothing, leaves `changes` as it
     was, and is listed in `touches` as cancelled.
   - A touch that rests on a ring place and is ended and begun again there 17 ms later,
     as the system does under a resting hand (file 03 section 4.1), chooses nothing by
     that end and leaves `changes` as it was.
   - The window cannot be made smaller than `window_min`.
2. **Keys** (step 3; the typing keys at step 9). Every action of 4.2 works from either
   side, and Return goes on as a tap of Shift does. Under another keyboard layout the same
   physical keys act. Space plays the clip again and does not divide a slot; `D` and `K`
   do. A held key acts once. A key with nothing to act on does nothing and makes no sound.
   With a Chinese input source active every key still acts. In a typing context Escape
   clears what was typed, and pauses only when nothing is typed. With a card open, Escape
   closes the card and does not pause. The key card lists the digits for a choosing step.
3. **Turns from the record** (step 3).
   - The same loop record and present state give the same next unstarted turn. A
     late score that changes the closing ranking can change an unstarted closing
     question. Completed turns, the original recap decision and the question already
     in hand keep their observed results and identity.
   - Kill the app after a committed turn and reopen it within `recap_after` with
     the same present state. The next turn matches uninterrupted execution and
     the initial teach and check marks, `keep` nodes and phrases survive. A kill
     before the end of an introduction restarts that introduction.
   - The web view is reloaded in the middle of a question: the same question is shown,
     with the same pictures in the same places. With the pad (step 4), strokes already
     written are drawn again.
   - The app is killed while a `confirm` is on the screen, and again just after it was
     dismissed: both times the loop takes up at the same next turn, and the answer is in
     the record once.
   - The app is killed after the closing question was answered and before the loop was
     ended. On return the closing question is not asked again, because its attempt's
     prompt has `closing` true, and the loop goes to its end.
   - Count completed turns from the original record before and after a restart, with
     the same result. A presentation again and a `say` step each count as one.
   - The lesson engine writes nothing about a lesson to disk except through file 02's
     commands.
4. **Fields** (step 3).
   - In a question about something taught, every picture is of a met concept. In a cold
     check every other picture is of an unmet one, and its `node` in the prompt is null. A
     cold check of 他 by ear never shows the picture of 她, taught or not, and of two words
     that share a first meaning neither is checked cold in writing.
   - No field holds a concept and one it is a kind of, or two concepts closer than
     `field_near_max`.
   - 他 and 她 never stand in one field for `hear_pick`.
   - Three pictures shown give a `guess_chance` of 0.333. Eight give 0.125.
   - A field of strips, for a `phrase_pick`, and a field of tiles, for a `sound_pick`,
     give a `guess_chance` of one over the number of strips or tiles shown.
   - Where only one picture could be shown, the question is not asked, and review
     returns its skill as unasked once the learner has met something more.
   - The places are the same on each try of a question and differ between questions.
   - A concept with three approved pictures is shown by each of them over time.
   - Two checks of one word in one run, by ear and by sight, show the same eight
     pictures in different places.
   - A field with fewer than two distinct choices is not asked, and is asked in a later
     run once new material makes a field possible.
   - Rescore a saved `tone_pick` after removing or changing the source clip and graph
     nodes. The stored `answer`, `target` and selected place's attribution produce the
     same score and detail.
   - With two tones met, a `tone_pick` attempt has a `guess_chance` of 0.5. With all four
     it has 0.25. With one it is not asked, and the sound's `listen` waits until a second
     tone is met. A wrong shape whose sound the learner has met gives the pair as a
     mix-up, and one whose sound is unmet or not built gives none. A wrong tile of a
     `sound_pick` gives the tile's sound as `chosen`.
   - A piece whose hint is also the picture of a met word is not asked to be written
     alone.
   - In a build that can only ask by choosing, with one pictured word met, the opening
     checks and the loop both run to their end, and nothing calls the pad's scorer or
     file 04's.
5. **Questions** (step 3).
   - A wrong choice loses its colour, the prompt plays again without `replays` rising,
     and the next try is offered. After a third wrong try the answer is shown.
   - Every question about something taught ends with a `confirm` step. For a word known
     only by ear, `confirm` shows its picture and plays its clip and shows no character.
   - "Don't know" stores `correct` 0 with no score and no scorer, and is followed by
     `confirm`. In a cold check it is followed by nothing.
   - A cold check has one try. Where two checks of one word follow each other, nothing
     is confirmed after the first: both are confirmed after the second. No follow-up
     comes after a cold check and no mix-up is recorded from one.
   - A choice is scored by `lesson.pick`, whose detail names the node chosen. The
     attempt's `prompt` has `pictures`, `written`, `word` and `phrase` filled as the step
     showed them, lists the field with a node for each picture, and lists every clip with
     its voice, its pace and its speed. Its `response` lists every touch.
   - A check put through a whole has that whole as its `node_id` and the node it was made
     for in `prompt.for`.
   - A question whose first try was wrong comes back at least `again_gap` turns later, or
     sooner where the loop has too little left, never in the turn straight after, and no
     more than `reask_max` times.
   - A follow-up comes straight after its question, inside the same turn, and has the
     context `diagnosis`. Answered right, it proves nothing, and nothing follows it up.
   - With one item and nothing else to ask, a missed question is not asked again in the
     turn after it.
   - A try's prompt holds the same field as the first try's.
   - The prompt of a question asked straight after a `pair` step names what it was set
     beside, as `against`. So does a `build` asked again after file 04 has shown the
     piece given beside the piece expected, and a `spell` asked after two sounds were
     heard and spelled together. The drill of a mix-up put through a character names
     the piece it was made for, as `for`, and so does that `build`. After 亻 is given for
     人 in a character and the `build` is asked again, the pair counts one drill.
6. **Introductions** (step 3; tracing at step 4).
   - In `meet` no character is on the stage. In `form` there is no picture and no sound.
     No step moves on without "go on". No attempt made inside an introduction has a
     context other than `practice`.
   - A word whose first meaning has three approved pictures is shown with all three, in
     rank order, in `meet`, `sound`, `repeat` and `bind`: side by side in the square in
     the first three of these steps, and one above another in the left wing in `bind`.
     A word whose meaning has one approved picture is shown with that one in each.
   - `learner_mark_introduced` is called once, after the last step, naming the word, its
     characters and parts, its sounds and every meaning shown. An item left before that
     has no `introduced` event.
   - A checked picture character with earlier forms shows the concept's first picture,
     the oldest form, the seal form and then its strokes. One without them has no
     `origin` step.
   - A checked `combined_meaning` character has its parts lit with their pictures and
     then drawn together. A character whose formation is `other`, or is not checked, has
     its parts lit and nothing more.
   - A sound part plays its two clips only when the part's word is met and the
     character's sound is one of the item's. For 吗 the second clip is a frame.
   - A shape-only part shows the empty mark, a squeezed form shows its full character
     narrowing, and a one-off piece shows no mark. 月 in 脑 shows the picture its link
     gives it there.
   - A grammar word shows the later mark. One that cannot be said alone is asked nothing
     in its loop but the `echo` of its sound.
   - A word that brings the carrier of a frame has that carrier's sound heard alone
     before the frames.
   - A part that can be asked on its own gets its own `form` step, and a `bind` step
     with its picture and no sound. So does 人 when 你 brings it without its word.
   - With the pad: a character the learner has met by reading, whose stroke order file
     02 reports as never introduced, is watched, traced and guided when an item teaches
     its writing. One whose stroke order is on record is not.
7. **The loop** (step 3 for choices; the full count at step 7).
   - A loop of three words runs: introduction, introduction, question, introduction,
     question. In a loop of more than one item, no first question follows its item's
     introduction directly, wherever an earlier item has a question that can be asked.
   - In the loop of 女 and 好, with every first try right, there are 26 questions: 16
     choices, 6 spoken, 3 handwritten and 1 built. `tone_pick` is not among them, since
     both sounds have the third tone. With a sound in another tone already met, there
     are 28.
   - On fields of eight, a recognition skill answered right each time is asked exactly
     three times, apart from the closing question. On fields of three it is also asked
     three times, and file 02 does not report it proved.
   - The last question is `hear_pick` of the item whose `listen` stands highest, and its
     prompt has `closing` true. Nothing is asked after it: a question missed in the turn
     before it is left for review. A loop that asked nothing by ear has no closing
     question.
   - A loop with a side marked `check` asks that side one question before it introduces
     anything, with the context `cold`. A wrong answer has the side taught in full. A
     right answer in writing leaves step 6 out. A right answer by ear or by sight has
     the side presented briefly: its `sound`, `repeat` and `origin` or `parts` steps are
     left out, except that a character which brings a part the learner has not met keeps
     its `parts` step. An item all of whose sides passed still has a `meet` and a `bind`
     step and an `introduced` event, and its `hear_pick` is asked in the loop until
     proved or `pick_passes`.
   - A skill that review asked while the loop was left is not asked again by the loop.
   - When 你 brings 人 and the word 人 is not in the loop, 人 is asked once in writing,
     from its picture, and no clip plays.
   - A recognition skill missed every time is asked five times in the loop, not counting
     the closing question.
   - `learner_request_loop` is told whether the learner took the suggestion.
8. **Leaving and coming back** (step 3). Each of the eight cases in the table of 4.11
   behaves as its row says.
   - A pause calls `pad_leave` and keeps the trace in hand open; resuming calls
     `pad_enter`. Leaving calls `pad_abort`, and no attempt is stored.
   - A loop left paused for longer than `session_gap` is closed when the pause is
     lifted, not resumed.
   - A loop closed as unfinished has a `loop_ended` event with `completed` false and the
     items left out.
   - A carried item stands first in the next loop, and is not carried again once that
     loop has ended, finished or left.
   - The app is killed in the middle of a recap and opened again at once: the recap goes
     on with the items not yet asked, and an item the recap would leave out is not
     introduced. Each recap has one `recap` event in the record: a recap taken up again
     ten minutes later writes no second one.
   - A loop that took on nothing new after one recap is left again for ten minutes, and
     every question of the next recap is answered right: it still introduces nothing
     new, and the items it left out are candidates for the next loop.
   - A run left while a spoken answer is still being scored stores that answer unscored,
     and the reply that arrives afterwards changes nothing.
   - Assessment is lost for an unasked item during an open recap. The recap is completed
     with that skip recorded before another introduction. After assessment returns, the
     recorded recap is complete and its decision holds.
   - Kill the app between saving a capture and committing the attempt. Reopen the loop
     and verify that the orphan grants no evidence and the question can be asked
     afresh. Kill it after the attempt commit and verify the answer is present once.
   - A loop that was left is closed when the content has changed, however short the
     time.
   - Leave a loop before a character's first writing question. Write that character in a
     word during review and reopen the loop. Its first writing question for the character
     is skipped. With only a guided trace in between, the question is still due.
   - A lesson left untouched for `recap_after` pauses itself.
   - A pause begun four minutes into an answer and lifted two minutes later keeps the
     answer and owes no recap: the time away is counted from the key that paused.
   - With captures failing, `learner_set_askable` leaves out the written and the spoken
     skills, and no such question is asked until one can be saved again.
9. **The opening screen, the checks and the examples** (step 3).
   - On a new profile the screen shows the checks lit and the first loop faintly. At step 3 two
     "don't know" answers, by ear and by sight, lead straight into the first loop. Once
     the pad can score there is a third, in writing. Nothing is shown after any of them.
   - The checks run ends when `learner_review_next` returns something whose purpose is
     not `edge`.
   - Each example of the table in 4.12 plays before the first attempt of any of its
     types and not again. The choosing example does not play a second time before the
     first `see_pick`. An example contains no Mandarin and makes no sound.
   - The opening screen has no words: a technical term in the loop on offer is drawn as
     the later mark, in a strip too. The suggested offer is at full strength. A loop that
     can be resumed stands in place of a new one. With nothing left to teach the left half
     is empty. With unsettled pressure high, the unsettled nodes stand on the right,
     fainter.
   - With only below-gap proof work left, the right half shows an outline offer and
     "Go on" begins at the first playable extra question.
   - With trace-only teaching left at step 3, direct loop start returns a refreshed
     offer with `waiting`. At step 4 the word can be offered for writing.
10. **Review** (step 3; a node opened from the map at step 5). Each purpose is asked as
    the table of 4.13 says. A mix-up is asked with its partner, and its question is stored
    as a `diagnosis`. A pattern's skill is asked through the phrase file 02 returned. An
    unasked skill is returned and asked. A skill waiting for proof is returned as
    `unproved` and asked with the context `review`. When the stream returns nothing,
    review ends on its closing screen. With the microphone off no spoken skill is
    returned. When the next playable offer is not owed, a run of owed work ends on its
    closing screen. A node opened from the map has the context `free`, three tries if it
    was taught and one if it was not.
    - Give the first offer two phrase contexts, the first unplayable and the second
      playable. Review uses the second. Give it a whole batch of unplayable offers
      followed by one valid offer. Review reaches the valid offer, and the next run
      checks the rejected contexts again. With no sound, `listen` is not askable, and
      the opening screen's left half is empty with the reason `waiting`.
    - With two owed offers and three that are not, a run begun from the owed squares
      asks two questions and ends. The opening screen then draws the outline square,
      and a run begun from it asks the other three.
11. **Phrase loops** (step 3; the gap at step 4).
    - A strip shows the later mark where a grammar word stands. A contrast sets the two
      phrases word under word, with their punctuation, and lights where they differ.
    - `learner_mark_introduced` names the pattern with the words it uses and their
      characters and sounds. A new word is named when its own introduction ends.
    - The field of a `phrase_pick` holds the strip of the phrase's contrast partner.
    - Only the first phrase is shown before it is asked. A pattern with two phrases is
      asked through both.
    - Two phrases that differ only in a grammar word the learner has met have strips that
      differ, by the character in the later mark. Two that would be drawn alike never
      stand in one field.
    - A new word is asked by ear and by sight and is not written. No character is traced
      in a phrase loop.
    - `gap_write` in 你好吗 gives a direct answer for `char:吗`, `write`.
    - A pattern has two target words. Its selected phrases contain the two in different
      places, with one repeating a target. Record the first occurrence of each
      requested word. A target that is absent or has no usable gap remains unasked.
      For a two-character gap build, the other character stays visible and the saved
      offset selects the character that is scored.
    - A word presented again is named again to `learner_mark_introduced`.
12. **Sound** (step 3).
    - The same moment always plays the same clip.
    - No clip starts before its picture is drawn, and no step is shown before its
      pictures and clips are decoded. What a turn needs was listed as `ahead` no more
      than two turns before, except for the first step of a run, a check fetched after
      the answer before it, and a follow-up, which wait for their own.
    - "Hear it again" raises `replays` in a question and nothing in a step that only
      shows. In `picture_say` it does nothing while the question waits.
    - In the `sound` step of an introduction a sound's frames play in turn. A question
      plays one frame. The carrier's box is grey each time, with no character over it.
    - A sound tile's clip is asked of file 05 with the prompt's clip ruled out.
    - A `sound_pick` asked after a `pair` step is stored with the context `diagnosis`.
      None is asked for a skill that is owed while its answering tile would play the
      prompt's own recording.
    - A `pair` of two neutral-tone sounds plays one frame for each, on one carrier.
    - Nothing sounds except reference clips and the learner's own recording.
13. **Feedback** (step 3).
    - In `confirm` two squares stand beside the answer: the colour of the skill before
      the answer, and its colour after. For a first answer the first is an outline. Both
      stay until "go on", with motion reduced as without.
    - The row has a square for each item, at file 02's combined value, and an outline
      before anything about the item was asked.
    - The closing screen shows up to three squares for each item, by ear, by sight and in
      writing, and none for a family that does not apply. A technical term stands there
      with its shown English, a grammar word with the later mark, and a phrase loop's
      pattern with its first phrase and strip.
    - No number, tick, cross or word appears on any of them.
14. **The guess** (step 3).
    - A word whose characters are all met, one of them with a met meaning, opens with a
      guess of `guess_field` pictures. A word with a character not met does not, nor a
      grammar word, nor any word with `lesson.guess` off.
    - The answer is shown at once whatever was chosen. After a wrong guess the chosen
      picture is shown with its own word before it leaves.
    - The guess is stored with the context `practice`, and file 02 records no mix-up.
    - The word's first question by ear has the wrongly guessed picture in its field.
    - After a wrong guess that chose the picture of a character with no word the learner
      has met, that picture is shown with the character and nothing is played.
15. **Cards** (step 3).
    - "Show more" shows no Mandarin and plays nothing. `lesson_more` is given the step
      and the place, and no asset.
    - A mark records a `flagged` event and changes nothing else. Marking a character
      records its strokes, or, in an `origin` step, the one earlier form that was on the
      stage when the card was opened, by its asset.
    - The key card plays the step's example again.
    - Opening any card during a question marks the answer as interrupted. With the pad,
      a touch made while a card is open adds no stroke. With speech, the microphone is
      closed while a card is open.
    - A control shows its Mandarin word only once file 02 reports that word firm for
      reading, and the table that pairs them ships with the app.
16. **Writing joins** (step 4).
    - Trace and guided run only in introductions and after a third wrong try. Every
      written question is in recall mode.
    - No written question is asked of a character whose stroke order is not on record,
      a cold check apart.
    - After a right answer the reference fades in behind the ink and out again. Nothing
      on the pad is drawn in a colour of the scale.
    - Every correction ends with the whole character in grey under the ink, drawn as it
      is to trace.
    - In 你好, 你 stands in the right wing while 好 is written. With 你 wrong and 好
      right, 你 is brought back to the square and corrected, and the next try starts
      from 你.
    - With `lesson.grid` on, the square shows the practice grid.
    - For `gap_write`, a phrase of fourteen characters stands in the left wing in two
      columns, the second to the left of the first.
    - A `write` or `gap_write` attempt has a `guess_chance` of 0.001.
17. **Speech joins** (step 6).
    - For `echo` the microphone opens when the clip ends. For `picture_say` it opens
      when the picture is shown, and the attempt's prompt names as `reference` the clip
      that is then heard in `confirm`.
    - A replay while the microphone is open calls `voice_hold` first.
    - A right answer closes the ring and is followed by `confirm`. A wrong one shows the
      curve, with a third tone's band flat along the floor, and with no box for a frame's
      carrier. One the scorer could not tell moves no colour and offers no second try. A
      take that cannot be judged shows its reason, calls `voice_retake` and uses no try.
    - Left idle, the microphone closes, the ring goes grey, and "go on" opens it again.
    - While scoring is slow the web view receives `lesson:busy`.
    - A spoken attempt's `reference` holds the clip's voice and pace beside its asset.
      When a run ends, by its last step or by leaving, `speech_rest` is called.
    - A brisk syllable said just as the clip ends comes back as cut off, and is asked
      again with no try used.
    - With the `isolated` proof alone (file 06 section 4.13), a single syllable said
      alone opens the microphone as a scored question. A word of several syllables, a
      frame and a word inside a phrase use practice in a loop and are skipped in
      review, also where only one syllable would be judged. With `connected` as well, all
      of them are scored.
    - If the service becomes unavailable after submission, store the attempt unscored
      and show the model. With service unavailable before presentation, present no
      scored question and open no microphone for it.
    - Where accepted readings allow two full tones at one judged syllable,
      `guess_chance` is 0.5. The projected sets `(2, 2)` and `(3, 3)` give 0.125.
      Repeating a reading that projects to an existing vector leaves that value.
    - A spoken answer of one syllable has a `guess_chance` of 0.25, 你好 has 0.0625,
      妈妈 has 0.125, and a neutral syllable asked in a frame has 0.5.
    - A spoken attempt's prompt holds its `reference` and its `expected`, so that one
      stored while the service was down is later scored on exactly those.
    - Four spoken answers in the right tone for a word whose `listen` is not proved leave
      `speak` on it not proved.
    - After a reload with the microphone open, nothing of the prompt is in the
      recording.
    - With the microphone off, a `say` step stands in for `picture_say` in a loop. It is
      stored as `say_free`, with the context `practice` and no capture. A `sound` step
      records nothing, and file 02 proposes no spoken skill.
18. **Building joins** (step 7). The rows show the arrangements, and after them the ring
    shows the tiles, in file 04's order clockwise from the top left. The picture and the
    word stand at the centre, with the slots of the character being built. `D` and `K`
    divide a slot, and `Z` takes a division back. `build` is asked once for a new
    character before its first written question. `build_begin` is called once for a
    question, and the second try's tiles and diagrams are the first's. For `gap_build` the
    phrase stands at the centre, and it is not asked of a character that cannot be built.
    A `build` or `gap_build` attempt has the `guess_chance` that `build_begin` returned.
19. **Settings and credits** (step 3; the speaking controls at step 6). Each control
    changes its preference through file 02, which records the change, or, for a setting of
    the installation, through `settings_set`. `speech.sounds` cannot be switched on while
    its scorer is not ready. The voice check writes a calibration row. The credits list
    every source in the build with its licence, from `lesson_credits`, and the web view
    opens no database to show them. Neither slider shows a number. Moving one draws the
    sample stroke again before the preference is written: a heavier weight widens its
    middle, a greater pressure for a full stroke thins it, and full ends leave its lift
    wider than thin ends do. A drag writes its preference once, when it is let go, and
    an arrow key moves the slider in hand by one step, the right arrow toward the
    greater value, and not past an end. The left end of each slider writes the least
    value of its preference and the right end the greatest. Wherever a drag is let go,
    the value written is one that `learner_preference_set` takes: a weight with two
    decimal places at most, and a whole number for the pressure.
20. **The look** (step 3).
    - The seven stops rise in lightness under each simulated colour-vision deficiency,
      checked with a colour library.
    - Nothing the program draws uses a colour of the scale but a confidence square, and
      on the map the shapes that file 08 sections 4.5 and 4.6 give a value.
    - With the network off and no kai face installed in the system, Chinese text is in
      the bundled face.
    - A studied character on the stage lies over its grey reference to trace: each
      stroke of the reference runs along the centre line of the stroke it stands for.
    - With reduced motion, no stroke is animated and no colour fades.
21. **Spelling** (step 9). The third offer appears only with `pinyin.use` on, and with
    either words waiting to be shown or sounds waiting for their first question. A sound
    that came to meet file 04's conditions after its word's lesson is asked in a lesson
    that shows no word. In a `spell` question `;` plays the clip again and `\` opens the
    marking card. For a word with a tone change the `tones` step comes before its
    `spelling` step. First questions come from the playable `spell_askable` results. Stop
    after preparing the last spelling and before its display acknowledgement. It is
    offered again as unseen. Stop after acknowledging display and before answering. The
    next offer can be a question-only lesson. Repeating the acknowledgement writes one
    `spelled` event, and a neutral sound without a met carrier gives no such offer. A
    spelling appears under its pitch shape, syllable by syllable, and nowhere in a loop or
    in review of another skill. 哪儿 has one shape and one spelling over its two characters.
    The lesson on written tones shows no sentence of explanation. A `spell` question of a
    spelling lesson has the context `review`. The candidate bar numbers its candidates and
    underlines the highlighted one. A `spell` attempt has a `guess_chance` of 0.001,
    whatever its context.

## 9. Carried forward

What this file handed to files 00 to 06 is stated in those files, and is not repeated
here. What it handed to files 08 and 09 is settled in those two. What it hands to hands-on
tests 1 and 5 is in section 7 and in the README's list of feasibility tests.
