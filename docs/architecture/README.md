# chineasier: architecture and module roadmap

## Context

chineasier teaches Mandarin from zero through sound, pictures and characters, organised as a
knowledge graph rather than a word list. The interface is in English. Everyday words have no
English gloss. This document fixes the overall architecture and
splits the work into nine modules. Before any code is written, each module gets its own
planning pass that produces an architecture file in this folder.

## Decisions settled

| Topic | Decision |
|---|---|
| Interface | Svelte 5 inside Tauri 2. No React. |
| Backend | Rust for the app core; Python for content preparation and speech scoring. |
| Network | Fully local. Neither the program nor a build of its content calls a hosted service or a model. Two things may be made elsewhere, and both arrive as files that are checked before use (file 09): the text of the passages, which models outside the program write and review, and a field's list of terms, which a model may draft and which only proposes. |
| Writing | Trackpad handwriting is a primary skill, on a cursor-free pad that maps the trackpad 1:1. One character at a time; either Shift marks it done. |
| Handwriting judged | Stroke order, direction and count strictly, and whether strokes that should meet do meet, by the ink the learner saw; the form loosely, since a character written with a brush may be more distorted than the printed one: each stroke must have the shape and the length of the stroke meant, and placement only lowers the grade; size and position not at all, except that ink too small to be a character is wrong and a one-stroke character is compared at the size written. A grade says how close the character is to an acceptable read. Force shapes the ink and is never judged for itself. |
| Typing | Build characters from their pieces first, choosing tiles with the trackpad. Building counts only as building, never as handwriting. |
| Pinyin | Kept out of the way until it is needed in practice. The program never proposes it on its default path. Once the learner turns it on, a word's spelling appears only when that word has high oral confidence, or, for a grammar word, when a pattern that uses it does. Tones are chosen by shape, not typed as digits. |
| English | Never for everyday vocabulary. Shown for technical terms. |
| Recording | Every stroke trace and voice recording is kept, so scoring can be re-run as it improves. |
| Learners | Each learner is a profile: one self-contained folder of state. Starting over creates a new profile and keeps the old one. |
| Intended use | Personal, with options kept open: every data row and picture records its source and licence. |
| First slice | Current HSK levels 1 and 2 (the 500 rows of the word list, which make 498 words, and 372 characters) plus the parts that at least two of those characters share. A piece only one character uses is not tracked. |
| Pictures | ARASAAC pictograms first; gaps filled by emoji-style drawings, photos or locally generated images. All reviewed. |
| Writing as evidence | Stroke and writing analysis feeds confidence, at the level of the character, each part, and each stroke. |
| Known and confident | Getting it right shows you know it; getting it right fast and cleanly shows confidence. Both are tracked, inferred passively, never self-rated. |
| No assumed knowledge | Nobody is asked what they know. Cold checks find each learner's edge, and no item counts as known on a guess. |
| Not a gated course | The program proposes; the learner chooses. Nothing is mandatory or locked, and anything may be attempted. |
| Building from the known | The program's own lessons never contain anything the learner has not met, apart from what they are introducing. Each loop has a budget of unfamiliar elements. |
| Words lead | A loop teaches words, or one grammar pattern. A word brings the characters, parts and sounds it needs. A piece with no sound and no meaning is shown inside its character and never asked alone. |
| Strength, not days | What comes next depends on how strongly and fluently an item is recalled, never on days waited. |
| Stroke order | Part of writing a character correctly. Introduced with every character, and corrected even when the finished shape looks right. |
| Immersion | Symbols for controls, Mandarin once known, no timers, streaks or numeric grades. Confidence is a colour. |
| Who curates | The learner judges whether a picture clearly shows its concept, named in English, whether a clip is clean, and whether the drawing of an earlier form looks like the thing in its picture. Meanings, hints and phrases come from sources that agree, or wait for a Mandarin speaker. |
| Voices | A human recording introduces single sounds and one generated voice introduces words and phrases. Other voices join an item once the learner is firm on it by ear. Two automatic checks, pitch and recognition, decide whether a clip is right. |
| Pace | Words and phrases are recorded at a careful pace and a natural one. The program chooses by how well the learner knows the item by ear: careful while it is new, natural once it is firm. No control in a lesson sets the pace; a setting does. A second replay of a natural clip plays the careful one, unless that is switched off. In a reading the learner can also make its sentences and statements slower or faster with two keys: each clip is stretched in time with its pitch kept (file 09). |
| Speaking | A spoken answer is right, wrong, or one the scorer could not tell, and wrong only when the scorer is confident. Tone is judged first, on one fixed bar: its height in the learner's voice counts, and a third tone need only be low, so long as it does not begin high. Consonants and vowels are not judged until their scorer is proven. There is no voice set-up step. |
| A sitting | The loop, of about ten minutes, is the unit of study: no daily goal and no session length. The program opens on one quiet screen that offers the next loop and review. The map is a tool for seeing what you know, one key away. A loop that was left resumes within half an hour, asking before it goes on; after that its loose ends open the next one. |
| In a lesson | No pointer: a choice is made by touching the trackpad where the thing is. Instructions are shown by example, never written. No sound effects: the only sounds are Mandarin. |
| Introducing | Sound with picture first, then the character alone, then both. The first question comes a few turns later. A picture character is shown through its real earlier forms, with nothing invented. A new character is watched, traced, written with guidance, and then written only from memory. A guess comes first only where a word's parts are known, and never counts. |
| The look | Paper, ink, one blue for the program's hand, and the confidence scale, whose colours mean nothing else. A brush-style script for Chinese and Gentium for Latin. The stage is the trackpad. |
| The map | One sheet of words laid out by meaning, each a plate as long as its word, with paper between the plates: in its confidence colour once met, white with pale characters until then. Threads join the words that are written with a same character. A word's place never changes. A picture marks each region, and pictures appear on a card. A second sheet holds the sounds, and a third the fields. No pointer, unless a setting gives the map one. The only steering from the map is a destination. |
| Fields | Computing, mathematics, physics with laser physics and with plasma and fusion, and daily speech. A technical term is a word that a field brought before any built tier of the syllabus listed it. Its English stands where a picture would, the opening screen apart, and it is offered only once the learner has set a destination in its field. Rude expressions are marked, and are on no route but their own. |
| Passages | Once about 150 words are met, short texts made only of met words, but for the one new term that a passage of a field may introduce: read, asked about with one question that needs two sentences, read aloud, and heard through. A passage is given at most twice, each time with a different question. Models outside the program write and review them under written rules. The program checks only that the learner has met a passage's words. |

## Working defaults

- Simplified characters and mainland pronunciation. Traditional forms are kept as data, and
  become linked variants only when a later tier chooses to teach them (file 01).
- "Fully local" still allows one-time downloads of open datasets and model weights.
- macOS on this laptop (M1, 16 GB) is the only target for now. 16 GB limits model size.
- Built data stays out of git. Several source datasets carry share-alike or non-commercial
  licences that do not fit the repo's MIT licence, so the pipeline rebuilds them locally.
- Pinyin exists inside the data from day one (dictionary keys, tone lookup) but is hidden in
  the interface until the learner turns the pinyin tool on, and then word by word.

## Architecture

```
Svelte 5 UI ── lesson screens · writing pad · knowledge map · clip playback
     │  Tauri commands and events
Rust core ──── graph queries · learner model · scheduler · stroke scoring
     │         lesson steps · clip choice · audio capture · raw trackpad capture
     ├── SQLite: content.db (read-only, built by pipeline) + one user.db per learner profile
     └── local pipe ── Python speech service (scoring; port to Rust once stable)

Python pipeline (run offline) ── open datasets → content.db, audio clips, images, stroke data
```

Proposed layout:

```
app/          SvelteKit (static, Svelte 5) UI
src-tauri/    Tauri shell and commands
crates/       contracts (file 00's names), graph, learner, lesson (what a loop does next),
              ink (stroke scoring), trackpad (macOS touch capture)
pipeline/     Python + uv: dataset import, graph build, audio and image preparation
speech/       Python + uv: pronunciation scoring service, also run by the pipeline's clip checks
data/         gitignored: downloaded sources, the clip store, and build output
docs/architecture/   00-contracts.md plus 01 to 09, one file per module
```

The pipeline targets Python 3.15 (installed). The speech package targets 3.14: the ONNX
runtime it needs had no 3.15 build when file 06 was researched. The pipeline reaches the
speech package's code by starting its service, so the two versions never meet.

## Sub-planning: one architecture file per module

The architecture phase produces documents only: no application code, no scaffolding and no
feasibility tests until the full set of files is accepted.

Files, written in this order:

```
00-contracts.md             shared names and formats every module relies on
01-knowledge-graph.md       05-reference-audio.md        08-knowledge-map.md
02-learner-model.md         06-pronunciation-scoring.md  09-fields-and-texts.md
03-writing-pad.md           07-lesson-engine.md
04-character-input.md
```

Each module gets its own pass:

1. **Research.** Check every technology and dataset candidate against its current
   documentation and licence. Record what was confirmed and what is still an untested
   assumption.
2. **Decisions.** Ask you the choices that are yours, before writing.
3. **Write** the file to the template below.
4. **Report** what the file decided and anything it changed in an earlier file, then pause for
   review before the next module.

Template for every module file:

1. Purpose and boundaries: what the module owns and what it leaves to others.
2. Data it owns: tables, file formats, field by field.
3. Interfaces: what it exposes and what it calls, with names and shapes.
4. Internal design: parts, algorithms, state and flow, traced through one shared example
   (好, built from 女 and 子, and the word 你好) so the nine files can be read end to end.
5. Technology choices: each with the evidence checked and the fallback if it fails.
6. Failure cases and what the user sees.
7. Untested assumptions and the test that would settle each.
8. Build steps in order, each with its acceptance check.
9. Carried forward: what the file still hands to files not yet written, to the hands-on
   tests and to the build. What a written file has taken up is stated in that file and is
   not repeated.

A file keeps no change log of its own. What changed and why is in the commit history
(`git log -- <file>`).

### Shared contracts

Node IDs, edge names, the skills, the rules of evidence, the attempt record, capture
formats, the interface principles, storage layout and process boundaries are defined in
[00-contracts.md](00-contracts.md) and nowhere else. Module files refer to it rather than
restating it.

## Feasibility tests (run only after the architecture is approved)

Each architecture file names its fallback in case its test fails.

1. Absolute trackpad capture inside a Tauri window, with the cursor parked, frozen and
   hidden. The test has been sat, and it decides module 3: the documented path captures,
   and the private framework gives the force that the ink follows.
   - Both capture paths, logged side by side, agree, at about 122 points a second.
   - The documented path gives no pressure below a click. The private framework gives a
     steady one during light, moving strokes, which was the test's first measurement.
   - Ink keeps up with the finger, and a tap of Shift is reported cleanly.
   - Touches at the corners and edges arrive as touches and not as resting.
   - A place on the ring of the stage (files 04 and 07), one word in a paragraph of 150
     characters set on the stage (file 09) and a tile on the map (file 08) were each
     chosen by touch, slide and lift. A word or a tile is found by the slide, and not by
     where the finger first lands. On the map the tile so found is selected by a press
     (file 08 section 4.8).
   - Scrolling and pinching still arrive while the cursor is frozen (file 08).
   - The trackpad was held through a whole loop, and through the window being moved,
     resized and taken to and from full screen from the keyboard.
   - Touches arrived again after sleep, and after the app was killed outright while
     writing the cursor was visible and moved.

   The other figures are in section 7 of files 03, 04, 07, 08 and 09. File 03 has most
   of them, and those of scrolling and pinching are there. The test's results are the
   files `harness/F.1/sNNN.json`, one for each thing it had to decide. A figure of the
   text that is not in them was worked out from the logs of its sittings. The logs stay
   out of git, and those of the first two sittings no longer exist, so a figure of theirs
   cannot be worked out again.
2. Local speech models for Mandarin on an M1 with 16 GB: each candidate voice run over
   everything tier 1 needs, at both paces, and the share of its clips that pass the pitch
   and recognition checks. Also fits the tone bands on recordings whose tones are known,
   and measures how often each check passes a wrong reading. It picks the pair of pitch
   trackers and fits the width of the learner's scale from the reference voices. Decides
   the generated voice (files 05 and 06). It also stretches a sample of generated
   sentences to each speed a reading offers and puts them through the same pitch check,
   which decides whether a passage's speed can be changed (file 09). A fixed part of the
   labelled recordings is kept out of every fit as a hold-out. The test also fits where a
   first or lone syllable is judged from, sets the length limit for a neutral syllable
   from recorded words, sets the limit on the cost of lining one voice up with another's
   clip of the same word (file 06's `align_cost_max`), and shows whether the generated
   voice can give each sound a second recording. What it fits and what it holds out are
   what `speech prove` runs on later, at build step 6: until a proof holds, no spoken
   answer is judged. Nothing is tuned on the hold-out.
3. Speaking, in your own voice: the microphone at your usual seat, four deliberate pitch
   gestures (high and level, rising, low, falling), the time scoring takes on this machine,
   and how often the scorer cannot tell (file 06). Also how a clip's tail fades in your
   room, and the middle of your voice from your answers, tones weighed alike, beside
   the one from a voice check.
4. Picture coverage: share of tier 1's concepts with a usable open pictogram, and
   whether a local image model runs acceptably on this machine for the rest (file 01).
5. Handwriting thresholds: a labelled set of your own finger-written characters, scored to
   set the scorer's starting values. It also measures slips: how often a character
   written with care by a finger on the trackpad is refused (files 03 and 07). Its
   traces of whole words give the gaps before "done" from which file 03's
   `lookover_max_ms` is set. You also set by eye how small a gap between two strokes
   counts as none, and the test counts how often careful writing leaves paper where
   strokes should meet (file 03 section 4.8).
6. The map at full size, in the app's own web view and worked by hand: made-up sheets of
   up to 60,000 tiles, placed and drawn as file 08 has them, in the bundled Chinese face.
   The test has been sat, and it showed the five things it had to show.
   - Speed: the sheet was slid and pinched at a steady 60 frames a second, with frame
     times logged, on mains power with Low Power Mode off, since on the battery in that
     mode a page draws thirty frames a second (file 07 section 4.22).
   - Steadiness: nothing blinked or came late, and nothing appeared or went while the
     sheet only slid.
   - Reading: the owner read the bundled face at the smallest size at which characters
     are drawn, and set that size, the height of a character and how pale an unmet word
     is.
   - A named tile was found by the finger, with a route's ring round it, and chosen at
     the lift.
   - The owner set the rest before the family of the word under a resting finger lights.

   It showed more besides. The web view's largest texture holds a page of the glyph
   atlas and it makes the atlas's mipmaps, the drawing was there after sleep, and the
   reply that holds every tile and thread arrived without a visible wait. The owner
   tried in use the trackpad's knock under a sliding finger, and kept it (file 08
   sections 4.8 and 7).

   One thing it did not show. Choosing a tile by a press, which the owner asked for
   during the test, was tried in its last sitting and fell short of the nineteen in
   twenty that were asked. The owner then decided that a light tap selects nothing and
   that a press forgives a slip. Neither has been tried by hand, and a check made by
   hand tries them on the sheet as built (file 08 section 8, step 4). In that sitting
   the owner also chose how a selected tile looks.

   The figures are in section 7 of file 08, and those that tell a press from a tap in
   section 7 of file 03. The test's results are the files `harness/F.6/sNNN.json`. A
   figure of the text that is not in them was worked out from the logs of its sittings,
   which stay out of git, or counted on its made-up sheets by the test's harness.
7. Texts written by models (file 09): the briefs of the first step, of 150 words, given to
   a candidate writer, with the share of its passages that end accepted; and candidate
   reviewers put through `texts prove` for both of its tasks: for `read`, on sentences by
   native speakers and on the same sentences damaged by rule; for `source`, on sentences
   of the fields' pages as they stand and with two of their terms exchanged. Decides
   whether the first passages can be as short as planned, and which models may review, and
   for which task. The models are run outside the program, by whoever makes the bank.

## Build order

0. Scaffold: Tauri 2 + SvelteKit, Rust workspace, two uv Python packages.
1. Graph and pipeline, for tier 1 (498 words, 372 characters, and their shared parts),
   with a first set of checked clips: recorded syllables for the sounds, and one generated
   voice for frames and for words and phrases at the careful pace. A word, sound or phrase
   with no such clip is not ready, so nothing after this step can run without them. The
   checks run on part of file 06: its pitch trackers, tone bands, forced choice and
   service are built here, ahead of the rest of that module.
2. Learner model and attempt log.
3. Lesson engine: building-block loops first, then phrase loops. At this step only
   recognition is checked. A grammar word's form is taught and not yet tested, which the
   phrase-loop rules allow for (file 02): its first test is written, inside a phrase, and
   arrives with step 4. A skill whose exercise does not exist yet is left unasked, and is
   asked when its step arrives. Three things are built here ahead of their own steps,
   because the lesson engine cannot run without them: file 03's capture layer, since
   choosing is by touch, its `ink_reference`, from which a character's strokes are drawn,
   and file 04's `build_reveal`, which an introduction uses. File 05's commands that play
   a clip are built here too, since picking a clip reads step 2's learner model (file 05
   section 8). File 07 section 8 has a table of what each step can teach, ask and
   capture.
4. Writing pad.
5. Knowledge map. Its placement, `layout place`, and the `layout` hook of `build` are
   built with step 1, since `build` stops for a word that has no place (file 08 section
   8).
6. Reference audio second pass: the natural pace and further voices. Scoring the learner's
   voice adds the microphone, the learner's scale, and tone verdicts. Install verified
   models and proof together (file 06). Enable assessment only for utterances whose
   proof holds: one proof for a single syllable said alone, and one for everything
   longer (file 06 section 4.13).
7. Building characters from pieces.
8. Fields and texts: the fields' terms and the fields sheet first, then readings. The bank
   of passages is written and reviewed outside the program. It can be begun once step 2's
   tool `learner order` has worked out the usual order of teaching over step 1's build,
   and it needs file 05's voices before a passage is in a build (file 09 section 8).
   File 05's `audio_stretched`, which only a reading asks for, is built here.
9. The pinyin tool.

## Settled during the build

Rare cases whose answer is better found by running the program than written in advance.
Each has a starting default, so no build step waits on a decision, and the owner sees the
default running before it is kept. A case that a test settles is in section 7 of its own
file and is not repeated here. A case is added here in one line, and is not specified in
the files (`AGENTS.md`, rule 7).

| Case | Where | Start with |
|---|---|---|
| The closing screen of a review run that asked about many nodes, or that ended before any question | File 07 section 4.17 | The loop's layout with the most recent items, and no closing screen for a run that asked nothing. |
| How the unasked skills, those waiting for proof and those a card opened in a reading left owed take turns inside their one place in three | File 02 section 4.12 | Each kind in turn, the one that has waited longest first. |
| A building-block loop whose first word shares no brought part or sound with any other candidate | File 02 section 4.10, step 3 | Fill it with the next best-ranked candidates that fit, up to five items. |
| The opening screen with no loop, no review, no spelling lesson and no reading on offer | File 07 section 4.12 | An empty stage with the map and settings keys live, and nothing for "go on" to start. |
| What a step's `show` holds for each of the step kinds | File 07 section 3.2 | The entries of file 07 section 2.1, each with where it stands on the stage. Each kind's list is fixed as its screen is built. |
| How a loop presents a word the learner has met whose first meaning a new build changed, which file 02 makes a candidate again | File 02 section 4.10, file 07 section 4.7 | As a word presented again is, with the new picture. |
| The order of the pipeline's commands around a first build, and what a resolver, a review page or a plan reads where no build exists yet | Section 3 of files 01, 05, 08 and 09 | The order of file 01's stages. A command that needs a stage's output runs the stages up to it, as `texts check` runs `select` (file 09 section 4.13). The order is written into file 01 as the commands are built. |
| How the model weights that `fetch` archives reach `data/speech/models/`, how a file's hash there is held against a lock that pins a source by one checksum, and who writes a new source's checksum and date into the lock | File 06 section 2.4, file 01 section 2.1 | One lock entry for each model file, which `fetch` writes into the models folder. A new entry's checksum and date are written by hand from what `fetch` reports. |
| Rows of a curation file that are transcribed from a share-alike source, which file 01 keeps apart under `curation/sharealike/` and no stage yet reads from there | File 01 section 2.3 | The whole file is kept there under its own name, with its licence note, and the stage that reads that file looks in both places. |
| An item whose clip cannot be played when its introduction is due | File 07 section 4.7 | The item is not introduced: it is named in `left_out` when the loop ends, and the miss is logged. |
| Sound is lost in the middle of a loop | File 05 section 6, file 07 section 6 | The loop pauses itself under the message, as a lesson left alone does. |
| A review, the opening checks, a spelling lesson or a try from the map is paused for longer than `recap_after` | File 07 sections 4.11 and 4.13 | As section 4.13 has it for a reading: the answer in hand is dropped and its question is asked afresh, and past `session_gap` the run ends. A run begun on the map ends on the map, and any other on the opening screen. |
| A loop is left open while the learner goes on using the map for longer than `session_gap`, with no break that long | File 02 section 2.1, file 07 section 4.11 | The loop is closed when the learner next comes to a lesson, as file 07 closes one. The session has gone on meanwhile, so the loop's `loop_ended` row is then not the last row of its session. |
| The opening checks on a new profile while no sound can be played | File 07 section 4.12 | The checks by sight and in writing only, and no loop after them until sound plays. |
| Two runs of strokes tie for the longest rising run, so which strokes are marked as out of order is open | File 03 section 4.8 | Keep the run that was written first. |
| What a joined or a broken stroke counts in the averages of the grade and of a part's score | File 03 section 4.8, steps 8 and 10 | The written stroke's `shape` score for each reference stroke it was matched against. The character fails with `count` either way. |
| Another trackpad is touched after a pause in the middle of a written answer | File 03 section 4.2 | End the answer as interrupted and ask it afresh. |
| What file 05's `timing_tolerance` of 20 ms is held against where a moment is known only to a frame, which is 17 ms long, or 33 ms on the battery in Low Power Mode | File 07 sections 4.22 and 7, file 05 section 4.11 | The check of the two clocks is run on mains power with the length of a frame logged, and a moment known only to a frame is held to the tolerance and one frame. |
| Whether a tone proof must hold for each tone and not only overall | File 06 section 4.13 | The overall limits, with the report by tone. Tighten if one tone is seen to lag. |
| The provisional scale puts a recording's median at 2.5, which is the middle only while `scale_below` and `scale_above` are equal | File 06 section 4.6 | Equal widths, as now. If a fit makes them unequal, put the median at the scale's own middle. |
| A ladder word whose check can never be played on this installation, as with a damaged clip | File 02 section 4.11 | Its family's search waits on that rung, and words are taught without a check first. Let the search pass the rung only if this is seen to happen. |
| How replay tells that nothing was confirmed between two cold checks of one node and skill, since a `confirm` step writes no row | File 02 section 4.4 | Cold first tries on that node and skill count as one where no other row that names the node stands between them. |
| A character with two one-character words, as 长 has, asked to be written from a picture | File 02 section 4.11, file 07 section 2.1 | The picture of the word that the offer, the rung or the map's tile is about, and otherwise of the commoner word the learner has met. How the offer names that word is the build's to choose. |
| The name of the profile made at the first run, and which profile is open after the open one is archived or deleted | File 02 section 4.17 | No name, shown as "Learner" where a list of profiles needs one. After the open one is gone, the profile used last before it, or a new one made as at the first run. |
| What the map's card and its detail view show for an item their tables have no row for: a part, a character or part chosen inside its word, a term that is not ready, and the left wing of a grammar word, a pattern, a sound or a shape-only piece | File 08 sections 4.9 and 4.10 | A part is shown as a character is. A character or part has a card with the picture of its hint, or file 07's empty mark where it has none. A term that is not ready shows its English with the later mark. The left wing holds the later mark for a grammar word, as its card does, and is empty for a pattern, a sound or a shape-only piece. |
| A sound is started over on the map while the pinyin tool is on, so that it tracks `spell` as well | File 08 section 4.13, file 02 section 4.16 | The sounds sheet starts a sound over in `oral` alone. The sound stays met, with the lowest colour, and its spelling is still reviewed. |
| How far an arrow key slides the map's sheet when nothing is selected, and whether the sheet follows a selection that an arrow key moves to a tile off the stage | File 08 section 4.8 | A third of the stage's width or height for each press. The sheet slides with the selection, in the same step, as far as brings the whole tile onto the stage. |
| A press of the trackpad on the map while something is laid over the sheet: the detail view, the key card or the candidate bar | File 08 section 4.8 | It does nothing. |
| A region of the map that is selected when its mark has gone, as the characters came | File 08 section 4.8 | Its selection is let go, since nothing would then show it. |
| What is drawn of the map's line where it was left on a tile and a key takes the view further out than a touch finds a tile, or was left on a region and a key brings the view nearer than a touch finds one | File 08 section 4.8 | The line is drawn where it was left, as at any distance, a region's ring going as its mark goes. |
| What stands for the learner's next touch where the map is worked with the pointer, for the tile just tried, which waits for that touch or a key before it turns blue | File 08 section 4.11 | A click, a slide of the sheet or a change of distance, by the mouse or by the trackpad. A movement of the cursor alone does not count. |
| The return from an attempt on an item that was opened in the map's detail view and has no tile of its own on the sheet that is shown, as a part has none: what is then selected, and where the line is | File 08 sections 4.10 and 4.11 | The selection and the line stay as they were before the attempt. |
| A destination set from the map's detail view on the item that the view shows, where that item is not the one selected on the sheet: whether its route is numbered, since file 08 numbers the route of the selected item | File 08 sections 4.10 and 4.12 | Its route is numbered, in place of the selected item's, until the selection changes: numbers are shown for one route at a time (file 08 section 4.12). |
| The later mark that answers "go on" or the destination key where the map's detail view is open and the key could not act on the item the view shows: where the mark stands, since the view covers the sheet and a part has no tile for a card to stand beside | File 08 sections 4.9 and 4.10 | It stands in the view, along the bottom of the square: where the later mark already stands for an item with no route, and after the route's tiles for an item that has one. No card comes on the sheet. |
| A rest's card and the card for the later mark alone on the map, where the one comes while the other is open | File 08 sections 4.8 and 4.9 | The one that comes second takes the first one's place, so one card is on the sheet at a time. A rest's card does not end the later mark by taking the place of the card for the mark alone, nor by closing as the line leaves its tile or as a second finger ends its touch. The mark lasts until a change of the selection, until Escape closes a card that shows it (file 08 section 4.9 says both of the card for the mark alone), or until a run starts (section 4.11 has no card open at the return). Where a rest's card closes and the later mark has not ended by then, the card for the later mark alone comes. Each press of a key that could not act brings the later mark afresh, so the card for the mark alone can be the one that comes second more than once. |
| The name of a region of the fields sheet that is under the finger or selected, where file 08 gives a picture's disc a ring or makes it Azurite | File 09 section 4.9, file 08 section 4.8 | The ring is drawn round the name's ground, and a selected region's name is in Blank on a ground of Azurite. |
| Whether the trackpad knocks when the region under the finger changes, further out than a touch finds a tile, and when the finger comes onto another small tile of an item's detail view | File 08 sections 4.8 and 4.10 | It does not: the knock is for the tiles of a sheet and the cells of the sounds sheet. Hands-on test 6 tried the knock on made-up meanings sheets alone. |
| How far the map's meanings sheet may slide past its edge, which no file says, and what gives way where that limit and the point that a change of distance keeps in place disagree | File 08 section 4.7 | The sheet slides until the centre of the stage is on an edge of the box round the sheet's blocks, and no further. Where a kept point would take it further, the limit gives way. A slide after that does not jump the sheet back, and never takes it further past the edge than it then stands. |
| The keys for nearer and further while the map's detail view is open | File 08 sections 4.8 and 4.10 | They do nothing. |
| A press of the trackpad or an arrow key during a glide of the map's sheet | File 08 section 4.7 | It acts as it would on the view at the glide's end. |
| What the distance does when a touch, or a slide with two fingers, ends the movement of the place during a glide of the map's sheet that a key began | File 08 section 4.7 | The distance stops with the place, so the view stays as it stands when the hand takes it. |
| Whether Tab shows the map's next sheet with a fade, and what the fade of a cut is with motion reduced | File 08 sections 4.8 and 4.12 | The next sheet is shown as a cut is, with its fade. With reduced motion a cut has no fade, and the one view gives way to the other at once. |
| On the map's sounds sheet: where the one quarter stands in the nearest view, how far the sheet slides past the edges of the table, and which of the two printed orders of the columns `layout.sound_columns` takes | File 08 sections 4.5 and 4.16 | The nearest view is a size and no place: a pinch or a press of nearer comes to it as any change of distance does (file 08 section 4.7), and reaching the nearest view brings no quarter to the middle of the stage's square. The sheet slides until the centre of the stage is on an edge of the table, and no further, and a kept point and the slides after it go by that edge as the line of this list on how far the meanings sheet slides has them. The columns take the order of the charts made for learners, which begins with a, o and e, and not that of the reference table, which begins with the vowel of zhi: no row that the opening shows has a sound in that column, so the table would seem to begin one place in from the stage's corner. Both orders are said here from memory, as the drawing that the owner reviewed had them, and each is checked against a printed table of its kind when the list is written. |
| Where the lines of a pitch shape run inside its box, which file 07 gives in words, for the one drawing that a lesson and the map's sounds sheet both show | File 07 section 4.15, file 08 section 4.5 | As the drawing of the sounds sheet that the owner reviewed had them, in shares of the box's side, across and then down from its upper left corner. The first tone is level, from (0.08, 0.2) to (0.92, 0.2). The second is straight, from (0.1, 0.56) to (0.9, 0.12), and so is the fourth, from (0.18, 0.14) to (0.88, 0.9). The third is a curve from (0.05, 0.52) down to the floor at (0.44, 0.92), then a line along the floor to (0.62, 0.92), and from there its dotted rise, which bends up to (0.96, 0.5). |
| A trackpad that reports no pressure, so that the click of a press cannot be told from the click of a tap as file 03 tells them | File 03 section 4.1 | A click whose down falls within the pen's touch counts as a press. |
| The system's tap-and-drag, which may send a click while a finger is down, with no pressure | File 03 section 4.1 | On a trackpad that reports pressure it is no press. On one that reports none it counts as a press, as any click within the pen's touch does there. |
| A learner with a trackpad who wants to use the mouse | File 03 section 4.2 | No way to choose it: the mouse stays the fallback for a machine with no trackpad. |
| A field of the top level added when no wedge of the fields sheet's reserve is left, or a sub-field whose parent's free arc is too narrow for it | File 09 section 4.9 | The field without a wedge is not placed, and the report of `layout place` names it and its words. `build` then stops for those words, as it does for any word with no row on a sheet it belongs to (file 08 section 3.1), so no build holds a field that is on no sheet. The curator (file 01) then leaves the field's row, and those of the fields beneath it, out of `curation/fields.tsv` (file 09 section 2.2), so that builds go on without the field, until the owner decides what a field without room is to be. The sub-field's words stand in the parent's own wedge, with no region of their own, and the report names it. |
| Two names of the fields sheet that would lie on each other, where file 08's rule by which a mark gives way is written for discs | File 09 section 4.9, file 08 section 4.7 | A name counts as a disc as wide as the name is long. |
| A term that two fields list with different English, or with a different short form, parts or mark of `rude` or `context`, or whose English one field's sources confirm and another's do not | File 09 sections 2.4 and 4.3 | Those of the field named first in `fields.tsv`. That English counts as confirmed where any field that lists the term with the same English confirms it. The report of `resolve terms` lists the term. |
| Two terms whose English differs only in what stands in brackets, as 全等 "congruence (geometry)" and 同余 "congruence (integers)" do | File 09 sections 4.3 and 4.6 | The rule stands, by the owner's decision: brackets are left out when the English of two terms is compared, so such a pair shares its English and is treated as section 4.6 treats any two terms with one English. Reword one of the two in its field's list when the lists are curated, so that they differ outside the brackets. |
| A technical word in a run where no list holds it and a tier's list does, and one whose concept's code was retired before a list names it again | File 09 section 4.2 | `resolve terms` stops and names the word, and goes on once a field's list holds it again: a learner who met it with its English must not find the English gone. A retired code is not taken up again: the word is given a new one, and the retired row names that as its replacement. |
| A person's sentence that `texts plan` wrote out as an answer is not yet filed when the version of `writer.md` is raised | File 09 sections 3.1 and 4.12 | Nothing more than the files have: the answer is refused, as any answer to a sheet of earlier instructions is, though a person's text follows none, and `texts sheet writer` writes the brief a sheet for a model. The next `texts plan` puts the sentence forward again if no text has answered the brief by then. |
| A fault is found in the splitting after texts were accepted with the items it gave them | File 09 section 4.13 | The texts keep their items. Raising the checker's version reads every text again on the items it has, and a tool written then lists the sentences that a fresh split would divide differently, for the texts to be refused or left. |
| Two wanted introducing passages whose terms belong to different open fields | File 09 section 4.17 | The term with the smaller place in its own field's order, then the field named first in `fields.tsv`. |
| A learner marks every introducing passage of a term before the term is taught | File 09 sections 4.7 and 4.17 | The term is held back for that learner, as file 09 section 4.5 holds one back, until a build brings another passage. It can still be tried from the map. |
| A click, or a digit that chooses, is sent before the web view has drawn a change made to its step under the same ID | File 07 sections 3.1 and 3.2 | Nothing more than taking reports in the order sent. The case to try when the screens are built: a slot is divided, and its old place is clicked before the new layout is drawn. If such a choice is seen to land on a changed layout, a step carries a count of its changes, a report names the count it was made on, and one made on an earlier count is ignored. |
| How a click names a word of a passage, where no trackpad can be read | File 09 section 4.18 | A click on a word opens its card, as a lift on it does. |
| A sentence read aloud whose first word could not be told, while other words of it could | File 09 section 4.20, file 06 section 2.3 | The whole answer counts for nothing. Let the other words count only if this is seen to waste many answers. The case to try first is a turn of a conversation read without its speaker's name, which the sentence's clip says. |
| "Don't know" where a sentence is to be read aloud | File 09 section 4.20, file 07 section 2.1 | Nothing more than the files have: it is a wrong first try of the sentence's first asked word, which is the attempt's node, and says nothing of its other words. The key does not say which word was not known, so let it count for nothing, as an answer whose first word could not be told does, if it is seen to mark down words the learner knows. |

## Status

A file is **accepted** when its text is on `main`. Changes reach `main` only as a branch
that the owner has reviewed (`AGENTS.md` at the repository root gives the rule). Until
then a file is under review, however often it has been revised. Before git, acceptance
was recorded in this table revision by revision. That record is in this file's history.

**What the merge waits for.** The owner's decision. No read of a text this size comes back
empty, so the merge that accepts these files does not wait for a review that finds
nothing. It waits for two things.

1. The scripted checks pass ("How the architecture files will be checked", below).
2. No decision of the owner's is open.

Whatever a later read finds does not hold the merge back, and has one of two homes. A rare
case with a workable default becomes one row of "Settled during the build" above. Anything
else is corrected in the text alongside the code that exposed it.

When the two hold, the owner merges the branches under review into `main`. That merge is
the owner saying that the architecture is accepted, which `AGENTS.md` makes the condition
for any code, and the feasibility tests begin after it.

| File | State |
|---|---|
| [00-contracts.md](00-contracts.md) | Written. |
| [01-knowledge-graph.md](01-knowledge-graph.md) | Written. |
| [02-learner-model.md](02-learner-model.md) | Written. |
| [03-writing-pad.md](03-writing-pad.md) | Written. |
| [04-character-input.md](04-character-input.md) | Written. |
| [05-reference-audio.md](05-reference-audio.md) | Written. |
| [06-pronunciation-scoring.md](06-pronunciation-scoring.md) | Written. |
| [07-lesson-engine.md](07-lesson-engine.md) | Written. |
| [08-knowledge-map.md](08-knowledge-map.md) | Written. |
| [09-fields-and-texts.md](09-fields-and-texts.md) | Written. |

Code starts only after the full set is accepted.

## How the architecture files will be checked

- Every interface named in one file appears with the same name and shape in the file on the
  other side of it.
- Shared names (IDs, skills, attempt record) are defined only in file 00 and referenced
  elsewhere.
- The 好 / 你好 example can be followed from dataset import through to a scored attempt and a
  changed map without a gap between files.
- Each technology choice cites what was checked, or is listed as an untested assumption.

**By script.** What a script can check, a script checks: that every section a file points
to exists, that every command is named in the file that owns it and is called with the
arguments that file gives it, and that every row of a table has the cells of its header.
These are the scripted checks that the merge waits for ("Status", above). One command
runs them, `python3 tools/gate`, and it prints nothing when they hold.

## How each module will be verified

- **Graph:** every tier-1 word resolves to its characters, a reading, its sounds, a clip
  or its sound's frames, and either a meaning with a picture or a pattern that teaches
  it; every character resolves to checked strokes and to its parts and one-off pieces. A
  report lists every gap and why.
- **Learner model:** replaying a recorded attempt log reproduces the same confidences and
  frontier.
- **Writing pad:** saved traces of correct and deliberately wrong characters score as expected.
- **Audio:** check each clip against file 05's approval rules. Lesson clips require a
  hearing. Bank clips can pass the screens and both automatic checks without one (file
  09 section 4.16). Flagged clips return to review.
- **Pronunciation:** test the unfiltered hold-out and paired reference recordings
  against their positive and negative limits, once for each of the two proofs. Verify that
  unsupported utterances stay in practice, isolated assessment can run on its own,
  and an interrupted speech install leaves a complete generation or unavailable
  assessment. Check the learner's deliberate pitch gestures and the can't-tell rate.
- **Lessons:** a committed turn of 女 and 好 survives reopening. With the same present
  evidence and capabilities, the next turn matches uninterrupted execution.
  Completed turns survive a late rescore. Test an opening screen with only fallback
  review, review of a two-phrase pattern until proof, and an interrupted last
  spelling presentation. Verify the stored answer key for choices and the declared
  guess chance for each exercise, including the projected accepted speech readings.
- **Map:** adding words to a build changes no row of the placement registries; the colour
  of sampled tiles matches the learner model in each view; a look is recorded once and
  the word is then passed over by the search for the edge; setting a destination rings
  its route.
- **Fields and texts:** a made-up term that fails each test of acceptance is refused by
  name; a term's English stands in each place where file 09 section 4.6 puts it, the
  opening screen shows none, and no everyday word shows any; no passage is given that
  holds a word the learner has not met, but for the one term an introducing passage
  teaches, and none with a question already used; a right answer on a passage credits only
  the words of the sentences it rests on, and a wrong one changes no memory; a text
  damaged by rule is refused by the checks or by a proved reviewer.
