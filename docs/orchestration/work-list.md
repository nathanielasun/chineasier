# The work list

These are the units of the build. `README.md` in this folder is the home of what a unit is
and of what each line of an entry holds (its section 2), and nothing of that is repeated
here. Two things about how the lines are written:

- `reads` names sections by file. `02: 4.5; 00: 6` is section 4.5 of file 02 and section 6
  of file 00. A heading of the architecture's README is given by its opening words, in
  quotation marks.
- `builds` and `calls` name a command as section 3 of its file writes it, without its
  arguments. A hook has the word after its name: the `domains` hook of file 09 is
  `domains hook`.

Some steps are large, as step 14 of file 02 is. None is cut for its size yet: the pilot's
largest unit was held by one builder, which did not come to the end of what it could hold
(the outline's section 12).

`python3 tools/gate` compares every line below with what it points at, and
`tools/gate/README.md` says what it holds the list to.

## Stage 0

### `00.a` The scaffold

- reads: README: "Architecture", "Build order"; 00: 8, 9, 10; 01: 5; 02: 5; 03: 5; 04: 5;
  05: 5; 06: 5; 07: 5; 08: 5; 09: 5
- writes: `./`
- class: hard

### `00.b` The shared names of file 00, as code

- reads: 00: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12
- writes: `crates/`, `pipeline/`, `speech/`, `app/`, `src-tauri/`
- needs: `00.a`
- class: hard

## The feasibility tests

### `F.1` The trackpad

- reads: README: "Feasibility tests"; 03: 3.1, 4.1, 4.6, 7; 04: 7; 07: 4.3, 4.4, 7; 08: 7;
  09: 7
- writes: `harness/F.1/`
- needs: `00.a`
- class: hard, by hand

### `F.2` The voices

- reads: README: "Feasibility tests"; 05: 2.1, 4.9, 4.12, 7; 06: 4.4, 4.5, 4.6, 4.7, 4.13,
  4.15, 5, 7; 09: 7
- writes: `harness/F.2/`
- needs: `05.14`, `06.6`, `06.8`, `06.16`
- waits: `06.5`
- class: hard, by hand, long job

### `F.3` Speaking, in the owner's voice

- reads: README: "Feasibility tests"; 06: 4.15, 7
- writes: `harness/F.3/`
- needs: `06.1`, `06.2`, `06.7`, `06.9`
- class: routine, by hand

### `F.4` Picture coverage

- reads: README: "Feasibility tests"; 01: 4.6, 7
- writes: `harness/F.4/`
- needs: `01.6`
- class: routine, by hand

### `F.5` Handwriting thresholds

- reads: README: "Feasibility tests"; 01: 2.3, 2.4, 4.3; 03: 4.6, 4.8, 4.11, 7; 07: 4.4,
  4.16, 7
- writes: `harness/F.5/`
- needs: `03.6b`, `03.9`
- class: routine, by hand
- open: Unit `F.1` left three values of file 03 to this test, with the cases to hold.
  Two accidental lifts fell outside the lift-merge values: one came back 16.7 ms later,
  2.7 mm on and turned by 7 degrees, and one 67 to 74 ms later and 3.4 mm on, while a true
  next stroke began as soon as 49 ms later and never nearer than 3.4 mm. Of 286 taps, 18
  travelled 1 mm or more and one 4.2 mm, since the system holds back a touch's first move
  for about a millimetre, and no written stroke was shorter than 5.2 mm, so `tap_length`
  was not tried. Over a few points the raw line strays from a smooth path by 0.01 to
  0.03 mm, and a slow plain stroke lies 0.26 mm from a smooth arc as a root mean square
  over its whole length (0.75 mm at the most), which none of the filters tried took out.
  A filter that looks both ways over 2 mm of path pulls a corner in by about 0.7 mm, so
  whether step 1 of section 4.8 keeps its light smoothing, and how strong, is this test's
  to say. Section 4.8 holds a character to the places where its strokes should meet, by
  their ink, and this test holds the cases. Boxes whose corners the ink closes and boxes
  whose corners show paper, at the least weight, the starting one and the greatest, with
  thin ends and with full. `meet_slack`, which the owner sets by eye as the widest gap
  that is not seen. For the meetings of two ends and for those on a side, how often the
  owner's own careful writing shows paper there, first at the corners where two strokes
  both end, since each end tapers (section 4.8), so that a meeting which ordinary good
  writing leaves open is found, for a line of file 01's `meetings.tsv` to take out, before
  the test counts against a learner. This test sets the settings of the form, which
  section 4.11 names, on the lenient side: a character that the owner judges well
  written with the brush must pass even where its form departs from the printed
  reference, and it is the meetings, not the form, that are held strictly. One case of
  the form is known from unit `F.1`: of 618 stroke ends, 72 carried a tick under 2 mm
  long that turned by 60 degrees or more, 47 at lifts and 25 at landings, while the hooks
  that were meant ran 2.1 to 5.8 mm, so neither the count of a stroke's turns nor the
  angle of its last piece may see such a tick. And a small character at the greatest
  weight whose lookalike differs by a gap, as 己, 已 and 巳 do, since step 7 reads centre
  lines and the ink of one can look like another.

### `F.6` The map at full size

- reads: README: "Feasibility tests"; 03: 3.1, 4.1, 7; 07: 4.1, 4.3, 4.20, 4.22, 4.23;
  08: 2.1, 3.2, 4.1, 4.2, 4.3, 4.4, 4.6, 4.7, 4.8, 4.15, 4.16, 4.18, 5, 6, 7, 8
- writes: `harness/F.6/`
- needs: `00.a`
- class: hard, by hand

### `F.7` Texts written by models

- reads: README: "Feasibility tests"; 09: 7
- writes: `harness/F.7/`
- needs: `09.6`, `09.8`
- class: routine, by hand

## Stage 1

### `01.1` Lock and fetch

- reads: 01: 2.1, 2.2, 3.1, 4.1, 5, 6, 7; 00: 8
- builds: `fetch`
- writes: `pipeline/`
- class: routine
- open: Section 2.1 leaves three tools to be chosen at this step from what runs offline
  here: the second source of formations, the tone-change tool and the word segmenter.

### `01.2` Parsers

- reads: 01: 2.1, 4.1, 4.2, 4.4, 6; 00: 2.2, 11
- writes: `pipeline/`
- needs: `01.1`
- class: routine
- open: The step holds the counts of the dictionary and of Unihan to "a small tolerance of
  the research figures", and no file gives the figures or the tolerance.

### `01.3` Tier selection

- reads: 01: 2.1, 2.3, 2.4, 4.1, 4.2, 4.7, 4.8, 4.9, 6, 7; 00: 2.2
- writes: `pipeline/`
- needs: `01.2`
- waits: `01.9`, `01.11`
- class: routine

### `01.4` Characters, parts, strokes

- reads: 01: 2.3, 2.4, 3.1, 4.1, 4.3, 4.7, 4.10, 5, 6, 7; 00: 2.2, 3, 4, 5.7, 7.3
- builds: `resolve strokes`, `review strokes`, `resolve formation`, `review formation`
- writes: `pipeline/`
- needs: `01.3`
- waits: `01.9`
- class: hard

### `01.5` Words

- reads: 01: 2.4, 4.2, 4.4, 6; 00: 2.2, 3
- writes: `pipeline/`
- needs: `01.4`
- class: routine

### `01.6` Concepts

- reads: 01: 2.3, 2.4, 3.1, 4.1, 4.5, 4.7, 4.9, 6, 7; 00: 2.2
- builds: `resolve senses`, `review senses`, `registry sync`
- writes: `pipeline/`
- needs: `01.5`
- waits: `01.9`
- class: routine

### `01.7` Pictures

- reads: 01: 2.2, 2.3, 2.4, 3.1, 4.1, 4.5, 4.6, 4.7, 5, 6, 7; 02: 2.1, 3.4
- builds: `review pictures`, `review origins`, `flags`
- writes: `pipeline/`
- needs: `F.4`, `01.6`
- waits: `01.9`
- class: routine

### `01.8` Closeness and hierarchy

- reads: 01: 2.3, 2.4, 3.2, 4.5, 4.7, 5, 6, 7; 00: 3
- writes: `pipeline/`
- needs: `01.6`
- waits: `01.9`, `01.10`
- class: routine

### `01.9` Readiness, emit and check

- reads: 01: 2.2, 2.4, 3.1, 4.1, 4.7, 4.9, 5, 6, 7, 9; 00: 2.2, 8, 9
- builds: `build`, `report`, `install`
- calls: 05: `clips hook`; 08: `layout hook`; 09: `domains hook`
- writes: `pipeline/`, `src-tauri/`
- needs: `01.7`, `01.8`
- waits: `05.9`, `08.2`, `09.2`
- class: hard

### `01.11` Sounds, patterns and phrases

- reads: 01: 2.3, 2.4, 3.1, 3.2, 4.1, 4.3, 4.5, 4.7, 4.8, 4.9, 4.10, 5, 6, 7; 00: 2.2, 3
- builds: `resolve phrases`, `review phrases`, `resolve hints`, `review hints`
- writes: `pipeline/`
- needs: `01.7`, `01.9`
- waits: `01.10`
- class: hard

### `01.10` Rust read side

- reads: 01: 2.4, 3.2, 3.3, 4.1, 4.3, 4.5, 4.6, 4.7, 4.8, 4.9, 4.10, 5, 6; 00: 2.2, 3, 4,
  5.5, 12; 04: 4.9; 05: 2.4; 08: 3.2
- builds: `open`, `content_version`, `clips_hash`, `node`, `parts`, `pieces`, `slots`,
  `wholes`, `hint`, `spelling`, `words_using`, `meanings`, `words_for`, `hinted_by`,
  `domains_of`, `concepts_in`, `full_form`, `squeezed_forms`, `prerequisites`,
  `dependents`, `strokes`, `assets`, `asset`, `voices`, `credits`, `frames`, `gaps`,
  `sounds`, `words_said_with`, `pinyin`, `phrases_for`, `phrase`, `contrasts`, `tiers`,
  `tier_nodes`, `replaced_by`, `graph_get_node`, `graph_get_parts`, `graph_get_strokes`,
  `graph_get_assets`, `graph_get_neighbourhood`, `near`, `kinds`, `narrower`,
  `close_sounds`, `lookalikes`, `meetings`
- writes: `crates/graph/`, `src-tauri/`
- needs: `01.9`, `01.11`
- class: routine

### `05.1` Voices and store

- reads: 05: 2.1, 2.2, 2.3, 2.4, 3.1, 4.1, 4.7, 6; 01: 2.2, 2.4
- builds: `clips plan`, `clips report`
- writes: `pipeline/`
- needs: `01.11`
- class: routine

### `05.2` Human syllables

- reads: 05: 2.2, 3.1, 4.1, 4.3, 5, 6; 01: 2.1
- builds: `clips ingest`
- writes: `pipeline/`
- needs: `05.1`
- class: routine

### `05.3` Engine adapters

- reads: 05: 2.2, 3.1, 3.2, 4.3, 4.4, 4.9, 4.12, 5, 6; 00: 9
- builds: `clips make`
- writes: `pipeline/`
- needs: `05.1`
- class: hard

### `05.6` Screens and processing

- reads: 05: 2.2, 4.7, 4.8, 4.12, 6
- writes: `pipeline/`
- needs: `05.1`
- class: routine

### `05.7` Review pages

- reads: 05: 2.3, 3.1, 4.7, 4.12, 6; 01: 2.3, 3.1
- builds: `review clips`, `review clips --speaker`
- writes: `pipeline/`
- needs: `05.1`
- class: routine

### `05.9` The build hook

- reads: 05: 2.2, 2.4, 3.1, 4.7, 6; 01: 2.4, 4.1, 4.7
- builds: `clips hook`
- calls: 01: `tiers`, `tier_nodes`
- writes: `pipeline/`
- needs: `01.9`, `01.10`, `05.1`
- waits: `05.11`
- class: routine

### `05.10` Careful phrases

- reads: 05: 2.2, 3.2, 3.4, 4.4, 4.12; 01: 4.8
- writes: `pipeline/`
- needs: `05.3`
- class: routine

### `06.6` Pitch

- reads: 06: 3.2, 4.5, 4.15, 5, 6; 05: 4.5
- builds: `track`
- writes: `speech/`
- class: hard

### `06.8` Tones

- reads: 06: 2.3, 2.4, 3.2, 4.4, 4.5, 4.6, 4.7, 4.13, 4.15, 6; 05: 4.5, 4.12
- builds: `judge`
- writes: `speech/`
- needs: `06.6`
- waits: `06.5`, `06.9`, `06.14`
- class: routine

### `06.11a` The service

- part: the service itself: its first line, its loop of requests, `ping`, and its end when
  its input closes
- reads: 06: 3.3, 4.11, 4.15, 5, 6; 00: 9
- builds: `ping`
- writes: `speech/`
- class: routine

### `06.16` For the pipeline

- reads: 06: 3.2, 3.3, 4.5, 4.7, 4.9, 4.11, 4.15, 5, 6; 05: 3.1, 4.5, 4.6
- builds: `choose`, `clip_tone`, `clip_choose`
- writes: `speech/`
- needs: `01.1`, `06.6`, `06.8`, `06.11a`
- class: hard

### `05.4` Pitch check

- reads: 05: 2.2, 3.1, 4.5, 4.12, 5, 6; 06: 3.3, 4.5, 4.7, 4.11, 4.13
- builds: `clips check`
- calls: 06: `clip_tone`
- writes: `pipeline/`
- needs: `05.1`, `05.2`, `05.6`, `06.16`
- class: routine
- open: Where the forced aligner does not install, section 5 falls back on lining a clip
  up with another voice's clip whose spans are known, by file 06's `align`. File 06 builds
  `align` at stage 6, so until then the case is the one that section 5 calls having
  neither. No operation of the speech service gives `align` to the pipeline (file 06
  section 3.3), so the brief settles how `clips check` reaches it.

### `05.5` Recognition check

- reads: 05: 3.1, 4.6, 4.12, 5, 6; 01: 2.3; 06: 3.3, 4.9
- calls: 06: `clip_choose`
- writes: `pipeline/`
- needs: `05.4`, `06.16`
- class: routine, long job

### `05.8` Frames

- reads: 05: 2.2, 3.3, 4.1, 4.2, 4.5, 4.7, 6; 01: 4.7
- writes: `pipeline/`
- needs: `05.3`, `05.4`
- waits: `05.11`
- class: routine

### `05.14` Choosing the voice

- reads: 05: 3.1, 4.9, 4.12, 5
- builds: `clips trial`
- writes: `pipeline/`
- needs: `05.3`, `05.4`, `05.5`
- class: routine, long job

### `08.1` Placement

- reads: 08: 2.1, 3.1, 4.1, 4.2, 4.3, 4.4, 4.6, 4.16, 5; 00: 2.2; 01: 2.3, 2.4, 4.1, 4.5,
  4.9
- builds: `layout place`
- calls: 01: `build`
- writes: `pipeline/`
- needs: `01.9`, `01.11`
- waits: `08.2`
- class: hard

### `08.2` The hook

- reads: 08: 2.2, 3.1, 4.1, 4.2, 4.3, 4.5, 4.6, 4.16, 4.18; 01: 2.4, 4.1, 4.8
- builds: `layout hook`
- writes: `pipeline/`
- needs: `01.9`, `01.11`, `08.1`
- class: routine

## Stage 2

### `02.1` Profile store

- reads: 02: 2.1, 2.2, 3.1, 3.4, 4.17, 5, 6; 00: 7, 8, 8.1, 9, 10
- builds: `profile_list`, `profile_create`, `profile_rename`, `profile_open`,
  `profile_duplicate`, `profile_import`, `profile_export`, `profile_archive`,
  `profile_delete`, `profile_guest_start`, `profile_guest_end`, `learner captures`
- writes: `crates/learner/`, `src-tauri/`
- waits: `02.3`
- class: routine

### `02.2` Lasting record

- reads: 02: 2.1, 3.2, 3.5, 4.17, 5, 6; 00: 6, 7, 11
- builds: `learner_record_attempt`
- writes: `crates/learner/`, `src-tauri/`
- needs: `02.1`
- class: routine

### `02.3` Replay

- reads: 02: 2.2, 3.2, 3.3, 3.4, 3.5, 4.1, 4.5, 4.15, 4.16, 5, 6; 00: 6, 10; 01: 3.2; 03:
  3.2; 04: 3.1, 3.2; 06: 3.2
- builds: `learner_record_rescore`, `learner_attempt`, `learner_restart`,
  `learner_cancel_restart`, `learner replay`, `learner rescore`
- calls: 01: `content_version`, `replaced_by`, `node`; 03: `ink_score`; 04: `build_score`,
  `spell_score`; 06: `speech_score`
- writes: `crates/learner/`, `src-tauri/`
- needs: `01.10`, `02.2`
- waits: `02.7`, `02.10`, `02.11`, `02.14`, `03.6b`, `06.9`, `04.5`, `04.10`
- class: hard

### `02.4` Interpretation and memory

- reads: 02: 3.2, 3.5, 4.2, 4.3, 4.6, 4.19, 5, 6; 00: 5.1, 5.3, 5.6, 5.7, 5.8, 6; 06: 2.2;
  07: 4.4
- builds: `learner_unscored`, `learner_calibration`, `learner_record_calibration`,
  `learner speech`
- writes: `crates/learner/`, `src-tauri/`
- needs: `02.3`
- class: hard

### `02.5` Characters inside words

- reads: 02: 4.2, 4.4; 00: 5.5, 5.7, 6
- writes: `crates/learner/`
- needs: `02.4`
- waits: `02.6`
- class: routine

### `02.6` Proved, known, firm

- reads: 02: 4.4, 4.19; 00: 5.2, 5.4; 07: 4.4
- writes: `crates/learner/`
- needs: `02.4`
- waits: `02.10`, `02.11`
- class: routine

### `02.7` Met

- reads: 02: 2.1, 2.2, 3.2, 3.5, 4.5, 4.10; 00: 4, 5.7; 01: 3.2
- builds: `learner_mark_introduced`, `learner_mark_spelled`, `learner_spelled`
- calls: 01: `node`, `parts`, `spelling`, `sounds`, `wholes`
- writes: `crates/learner/`, `src-tauri/`
- needs: `01.10`, `02.6`
- waits: `02.11`, `02.12`
- class: routine

### `02.8` Fluency

- reads: 02: 2.2, 3.4, 4.2, 4.4, 4.6, 4.18, 4.19; 00: 5.6; 01: 3.2; 03: 4.9; 07: 4.4
- builds: `learner simulate`
- calls: 01: `strokes`
- writes: `crates/learner/`
- needs: `01.10`, `02.4`, `02.6`
- waits: `03.9`
- class: routine

### `02.9` Indirect evidence

- reads: 02: 4.2, 4.7, 4.19; 00: 3, 4, 5.5; 01: 3.2; 03: 2.2, 4.8
- calls: 01: `parts`, `wholes`, `spelling`, `words_using`, `sounds`, `words_said_with`,
  `phrase`, `node`
- writes: `crates/learner/`
- needs: `01.10`, `02.4`, `02.5`
- class: routine

### `02.10` Confidence

- reads: 02: 3.2, 3.5, 4.4, 4.8, 4.19; 00: 4, 5.2; 01: 3.2; 06: 2.4
- builds: `learner_confidence`, `learner_confidence_map`, `learner_rollup`
- calls: 01: `concepts_in`, `narrower`, `words_for`, `tier_nodes`, `node`, `words_using`,
  `spelling`, `full_form`
- writes: `crates/learner/`, `src-tauri/`
- needs: `01.10`, `02.6`, `02.7`, `02.8`, `02.9`
- waits: `02.14`
- class: routine

### `02.11` Allowance and path, on simulated learners

- reads: 02: 3.2, 3.4, 3.5, 4.9, 4.10, 4.14, 4.18, 4.19, 6; 00: 3, 4; 01: 3.2, 4.7
- builds: `learner_frontier`, `learner_unsettled`, `learner_set_destination`,
  `learner_route`, `learner_clear_destination`, `learner_destinations`, `learner order`
- calls: 01: `prerequisites`, `dependents`, `parts`, `hint`, `frames`, `tiers`,
  `tier_nodes`, `node`, `meanings`, `words_using`, `phrases_for`, `content_version`
- writes: `crates/learner/`, `src-tauri/`
- needs: `01.10`, `02.6`, `02.7`, `02.10`
- waits: `02.12`, `02.13`, `02.14`, `09.3`
- class: hard

### `02.12` Loops

- reads: 02: 2.1, 3.2, 3.5, 4.9, 4.10, 4.19, 6; 00: 3, 4; 01: 3.2, 4.9; 07: 4.11
- builds: `learner_request_loop`, `learner_end_loop`, `learner_mark_recap`,
  `learner_finish_recap`, `learner_loop`
- calls: 01: `phrases_for`, `phrase`, `contrasts`, `frames`, `prerequisites`, `hint`,
  `parts`, `meanings`, `sounds`, `node`
- writes: `crates/learner/`, `src-tauri/`
- needs: `01.10`, `02.11`
- class: hard

### `02.13` Cold checks

- reads: 02: 2.2, 3.2, 3.5, 4.4, 4.10, 4.11, 4.19, 6; 00: 4; 01: 3.2; 07: 2.1, 4.5, 4.13;
  08: 4.9
- builds: `learner_cold_check`, `learner_mark_looked`
- calls: 01: `node`, `tier_nodes`, `tiers`, `words_using`, `words_said_with`, `frames`,
  `phrases_for`, `phrase`, `words_for`, `meanings`, `hint`
- writes: `crates/learner/`, `src-tauri/`
- needs: `01.10`, `02.12`
- waits: `02.14`
- class: routine

### `02.14` Proposals and review

- reads: 02: 2.1, 3.2, 3.4, 3.5, 4.8, 4.9, 4.10, 4.11, 4.12, 4.13, 4.14, 4.19, 6; 00: 4,
  5.3; 01: 3.2; 03: 2.2; 04: 2.2; 06: 2.3, 2.4; 07: 2.1, 4.13; 09: 4.12, 4.17, 4.21, 4.22
- builds: `learner_propose`, `learner_review_next`, `learner_set_askable`,
  `learner_exercises_seen`, `learner_confusables`, `learner_flag`, `learner_flag_text`,
  `learner_mark_consulted`, `learner_readings`, `learner_preference_get`,
  `learner_preference_set`, `learner flags`, `learner loops`
- calls: 01: `lookalikes`, `close_sounds`, `asset`, `phrases_for`, `phrase`, `frames`,
  `words_using`, `node`, `sounds`, `spelling`, `parts`, `wholes`
- writes: `crates/learner/`, `src-tauri/`
- needs: `01.10`, `02.12`, `02.13`
- waits: `06.9`, `06.14`, `09.3`, `09.12`, `09.13`
- class: hard

### `02.15` Refit

- reads: 02: 2.1, 3.4, 4.3, 4.15, 4.19, 5, 7
- builds: `learner refit`
- writes: `crates/learner/`
- needs: `02.3`, `02.4`
- class: hard

## Stage 3

### `03.1` Capture layer

- reads: 03: 3.1, 4.1, 4.2, 4.4, 4.11, 5, 6
- builds: `pad_enter`, `pad_leave`, `pad_stream`, `pad_knock`
- writes: `crates/trackpad/`, `src-tauri/`, `harness/03.1/`
- needs: `F.1`
- waits: `03.3`, `07.1`
- class: hard, by hand

### `03.2` Pen and strays

- reads: 03: 2.1, 3.1, 4.1, 6
- writes: `crates/trackpad/`, `src-tauri/`, `harness/03.2/`
- needs: `03.1`
- waits: `03.3`
- class: hard, by hand
- open: Section 4.1 keeps its rule for which touch is the pen until this unit has tried
  it. In unit `F.1` a heel that landed first was the pen in 4 episodes of 20 where the
  finger was asked to land first and in each of 19 where it was not, the system's mark of
  resting told 1 heel touch of 20, and the system ended and began again a resting heel's
  touch 12 times, the two events 0 to 17 ms apart at one place. How long the pad waits
  after an `up` before it counts as a lift, how near the same place is, and whether a
  touch at the rim that has not travelled may take the pen are this unit's to find. A dot
  written beside a planted heel is the case to try.

### `03.6a` Scorer on synthetic traces

- part: `ink_reference`, which stage 3 builds ahead for the lesson engine
- reads: 03: 3.2; 01: 2.4, 3.2
- builds: `ink_reference`
- calls: 01: `strokes`
- writes: `crates/ink/`, `src-tauri/`
- needs: `01.10`
- class: routine

### `04.4a` Slots

- part: `build_reveal`, which stage 3 builds ahead for the lesson engine
- reads: 04: 3.1, 4.1, 4.15; 01: 2.4, 3.2
- builds: `build_reveal`
- calls: 01: `slots`, `strokes`, `node`
- writes: `crates/lesson/`, `src-tauri/`
- needs: `01.10`
- class: routine

### `05.11` Picking

- reads: 05: 2.1, 2.4, 2.5, 3.3, 3.4, 4.1, 4.2, 4.10, 4.12, 6; 00: 5.4
- builds: `audio_prompt`, `audio_model`, `audio_voices`, `audio_credits`
- calls: 01: `assets`, `voices`, `frames`, `node`, `sounds`, `phrase`, `meanings`,
  `dependents`; 02: `learner_confidence`, `learner_preference_get`
- writes: `src-tauri/`
- needs: `01.10`, `05.8`, `05.9`, `02.10`, `02.14`
- waits: `05.12`
- class: routine

### `05.12` Replays

- reads: 05: 2.5, 3.3, 4.10, 6; 00: 5.6
- builds: `audio_replay`
- calls: 02: `learner_preference_get`
- writes: `src-tauri/`
- needs: `02.14`, `05.11`
- class: routine

### `05.13a` Timing

- part: the two statements of the step
- reads: 05: 3.3, 4.11, 4.12, 5, 6; 00: 9
- writes: `app/`, `src-tauri/`, `harness/05.13a/`
- needs: `05.9`
- class: hard, by hand

### `07.1` The stage and touch

- reads: 07: 2.1, 3.1, 3.2, 4.1, 4.3, 4.22, 4.23, 5, 6; 00: 8; 03: 3.1, 4.1, 4.2, 4.4
- builds: `lesson_start`, `lesson_step`, `lesson_shown`, `lesson_pick`, `lesson_clock`,
  `settings_get`, `settings_set`, `lesson:step`
- calls: 03: `pad_enter`, `pad_leave`, `pad_stream`
- writes: `crates/lesson/`, `src-tauri/`, `app/`, `harness/07.1/`
- needs: `F.1`, `03.1`, `03.2`
- waits: `07.5`, `07.8`, `07.9`, `07.12`
- class: hard, by hand

### `07.2a` Keys

- part: all but the typing keys
- reads: 07: 3.1, 4.2, 4.18, 5, 6; 03: 4.5
- builds: `lesson_key`
- writes: `crates/lesson/`, `src-tauri/`, `app/`, `harness/07.2a/`
- needs: `07.1`
- waits: `07.5`, `07.8`, `07.12`, `07.15`, `07.16`, `07.17`, `07.18`, `09.10`
- class: routine, by hand

### `07.4` Fields

- reads: 07: 2.1, 4.4, 4.5, 4.23, 6; 00: 4, 5.4; 01: 3.2; 02: 3.2
- calls: 01: `near`, `kinds`, `narrower`, `hinted_by`, `words_for`, `phrases_for`,
  `contrasts`, `close_sounds`, `hint`, `meanings`, `node`, `assets`; 02:
  `learner_confusables`, `learner_confidence`
- writes: `crates/lesson/`
- needs: `01.10`, `02.10`, `02.14`, `07.1`
- waits: `07.5`, `07.7a`, `07.9`, `07.16`
- class: routine

### `07.5` Questions

- reads: 07: 2.1, 3.2, 3.4, 4.4, 4.6, 4.23, 6; 00: 5.3, 5.6; 02: 3.5, 4.13; 05: 3.3
- calls: 01: `spelling`; 02: `learner_record_attempt`, `learner_confidence`; 05:
  `audio_prompt`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `01.10`, `02.2`, `02.10`, `05.11`, `07.1`, `07.2a`, `07.4`
- waits: `07.7a`, `07.18`, `07.21`
- class: routine

### `07.12` Sound

- reads: 07: 2.1, 3.2, 4.4, 4.5, 4.14, 4.22, 5, 6; 05: 3.3, 4.2, 4.10, 4.11
- builds: `lesson:busy`
- calls: 01: `frames`, `assets`; 05: `audio_prompt`, `audio_replay`, `audio_model`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `01.10`, `05.11`, `05.12`, `07.1`, `07.4`, `07.5`
- waits: `07.6a`, `07.7a`, `07.17`
- class: hard

### `07.6a` Introductions

- part: all but tracing
- reads: 07: 3.2, 4.7, 4.14, 4.23, 6; 00: 5.7; 01: 3.2; 02: 4.5, 4.10; 03: 3.2; 04: 3.1,
  4.1; 05: 3.3, 4.2
- calls: 01: `node`, `parts`, `pieces`, `hint`, `meanings`, `words_using`, `strokes`,
  `assets`, `frames`, `full_form`, `sounds`; 02: `learner_mark_introduced`,
  `learner_confidence`, `learner_record_attempt`; 03: `ink_reference`; 04: `build_reveal`;
  05: `audio_model`
- writes: `crates/lesson/`, `app/`, `src-tauri/`
- needs: `01.10`, `02.2`, `02.7`, `02.10`, `03.6a`, `04.4a`, `05.11`, `07.1`, `07.2a`,
  `07.12`
- waits: `07.7a`, `07.17`
- class: routine

### `07.3` Turns from the record

- reads: 07: 2.1, 3.2, 3.4, 4.6, 4.9, 4.11, 5, 6; 00: 6; 02: 2.1, 3.5, 4.17
- calls: 02: `learner_loop`, `learner_record_attempt`, `learner_mark_introduced`,
  `learner_confidence`
- writes: `crates/lesson/`, `src-tauri/`
- needs: `02.2`, `02.7`, `02.10`, `02.12`, `07.1`, `07.4`, `07.5`, `07.6a`
- waits: `07.7a`, `07.16`
- class: hard

### `07.7a` The loop

- part: choices
- reads: 07: 3.4, 4.4, 4.6, 4.7, 4.9, 4.11, 4.23, 6; 02: 3.5, 4.10
- calls: 02: `learner_request_loop`, `learner_loop`, `learner_end_loop`,
  `learner_confidence`, `learner_mark_introduced`, `learner_record_attempt`
- writes: `crates/lesson/`, `src-tauri/`
- needs: `02.2`, `02.7`, `02.10`, `02.12`, `07.3`, `07.4`, `07.5`, `07.6a`, `07.12`
- waits: `07.16`
- class: hard

### `07.8` Leaving and coming back

- reads: 07: 3.1, 4.6, 4.11, 4.15, 5, 6; 00: 5.6; 02: 2.1, 3.5, 4.10, 4.17; 03: 3.1
- builds: `lesson_resume`, `lesson_leave`
- calls: 02: `learner_mark_recap`, `learner_finish_recap`, `learner_end_loop`,
  `learner_loop`, `learner_set_askable`, `learner_record_attempt`; 03: `pad_enter`,
  `pad_leave`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `02.2`, `02.12`, `02.14`, `03.1`, `07.3`, `07.5`, `07.7a`
- waits: `07.16`, `07.17`
- class: hard

### `07.11a` Phrase loops

- part: all but the gap
- reads: 07: 2.1, 4.4, 4.5, 4.7, 4.9, 4.10, 6; 01: 3.2; 02: 3.5, 4.10
- calls: 01: `phrase`, `phrases_for`, `contrasts`, `assets`; 02: `learner_request_loop`,
  `learner_mark_introduced`, `learner_record_attempt`; 05: `audio_model`
- writes: `crates/lesson/`, `app/`
- needs: `01.10`, `02.2`, `02.7`, `02.12`, `05.11`, `07.4`, `07.5`, `07.6a`, `07.7a`
- class: routine

### `07.14` The guess

- reads: 07: 3.2, 4.5, 4.6, 4.8, 4.9, 4.14, 4.23
- calls: 01: `spelling`, `hint`, `near`, `hinted_by`, `words_for`; 02:
  `learner_confidence`, `learner_record_attempt`, `learner_preference_get`; 05:
  `audio_model`
- writes: `crates/lesson/`, `app/`
- needs: `01.10`, `02.2`, `02.10`, `02.14`, `05.11`, `07.4`, `07.5`, `07.6a`, `07.7a`
- class: routine

### `07.20` The look

- reads: 07: 2.4, 4.19, 4.20, 5, 6; 00: 12; 03: 3.2, 4.6
- writes: `app/`, `harness/07.20/`
- needs: `07.1`, `07.6a`
- waits: `07.6b`
- class: routine, by hand

### `07.13` Feedback

- reads: 07: 3.1, 4.17, 4.20, 4.23; 02: 3.5
- builds: `lesson_summary`
- calls: 01: `assets`, `phrase`; 02: `learner_confidence_map`
- writes: `crates/lesson/`, `app/`, `src-tauri/`
- needs: `01.10`, `02.10`, `07.5`, `07.7a`, `07.11a`, `07.20`
- waits: `09.4`
- class: routine

### `07.10a` Review

- part: the review run
- reads: 07: 3.1, 4.5, 4.6, 4.13, 4.17, 6; 02: 3.5, 4.12, 4.13
- calls: 02: `learner_review_next`, `learner_record_attempt`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `02.2`, `02.14`, `07.4`, `07.5`, `07.13`
- waits: `07.9`
- class: routine

### `07.9` The opening screen, the checks and the examples

- reads: 07: 2.4, 3.1, 4.2, 4.12, 4.13, 4.19, 4.23, 6; 02: 3.5, 4.9, 4.11, 4.12
- builds: `lesson_offer`
- calls: 01: `assets`, `phrase`; 02: `learner_propose`, `learner_review_next`,
  `learner_unsettled`, `learner_confidence_map`, `learner_exercises_seen`,
  `learner_set_askable`, `learner_end_loop`, `learner_loop`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `01.10`, `02.10`, `02.11`, `02.12`, `02.14`, `07.1`, `07.5`, `07.7a`, `07.8`,
  `07.10a`, `07.20`
- waits: `07.16`, `09.3`
- class: routine

### `07.15` Cards

- reads: 07: 3.1, 4.2, 4.12, 4.18, 6; 00: 12; 02: 3.2
- builds: `lesson_more`, `lesson_flag`, `lesson_example`
- calls: 01: `kinds`, `near`, `assets`; 02: `learner_flag`, `learner_confidence`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `01.10`, `02.10`, `02.14`, `07.1`, `07.2a`, `07.5`, `07.9`
- waits: `07.16`, `07.17`
- class: routine

### `07.19a` Settings and credits

- part: all but the speaking controls
- reads: 07: 2.3, 2.5, 3.1, 4.19, 4.21, 6; 00: 8; 01: 3.2; 02: 3.1, 3.2, 3.5; 03: 2.3,
  3.2, 4.6, 4.11; 05: 3.3
- builds: `lesson_credits`
- calls: 01: `credits`, `content_version`; 02: `learner_preference_get`,
  `learner_preference_set`, `profile_list`, `profile_create`, `profile_rename`,
  `profile_open`, `profile_duplicate`, `profile_import`, `profile_export`,
  `profile_archive`, `profile_delete`, `profile_guest_start`, `profile_guest_end`; 03:
  `ink_reference`; 05: `audio_credits`, `audio_voices`
- writes: `src-tauri/`, `app/`
- needs: `01.10`, `02.1`, `02.14`, `03.6a`, `05.11`, `07.1`, `07.9`
- waits: `03.5`
- class: routine

## Stage 4

### `03.3` Trace buffer and file

- reads: 03: 2.1, 2.3, 3.1, 3.3, 3.4, 4.1, 4.2, 4.3, 4.9, 4.11; 00: 5.6, 6, 7.1; 02: 3.2
- builds: `pad_begin`, `pad_undo`, `pad_clear`, `pad_next`, `pad_finish`, `pad_give_up`
- calls: 02: `learner_preference_get`
- writes: `crates/ink/`, `src-tauri/`
- needs: `02.14`, `03.2`
- waits: `03.6b`, `03.9`
- class: routine

### `03.4` Keys

- reads: 03: 2.1, 3.1, 4.4, 4.5, 4.9
- builds: `pad_help`
- writes: `app/`, `src-tauri/`, `crates/ink/`, `harness/03.4/`
- needs: `03.1`, `03.3`
- class: routine, by hand

### `03.5` Ink

- reads: 03: 2.3, 3.1, 3.2, 4.6, 4.8, 4.11, 5; 02: 3.2
- calls: 02: `learner_preference_get`
- writes: `app/`
- needs: `02.14`, `03.1`, `03.3`, `03.6a`
- waits: `03.6b`
- class: routine

### `03.6b` Scorer on synthetic traces

- part: the scorer
- reads: 03: 2.1, 2.2, 3.2, 4.2, 4.6, 4.8, 4.11, 5, 6; 00: 5.7, 7.3; 01: 2.4, 3.2
- builds: `ink_score`, `prepare`, `score`
- calls: 01: `strokes`, `meetings`, `lookalikes`, `content_version`
- writes: `crates/ink/`, `src-tauri/`
- needs: `01.10`, `03.6a`, `03.3`
- class: hard

### `03.7` Repeatable

- reads: 03: 4.8
- writes: `crates/ink/`
- needs: `03.6b`
- class: routine
- open: The step asks for results that are identical on two machines, and there is one
  machine to build on.

### `03.8` Parts

- reads: 03: 2.2, 4.8, 4.11, 4.12; 00: 5.7, 6; 01: 3.2
- calls: 01: `parts`, `pieces`
- writes: `crates/ink/`
- needs: `01.10`, `03.6b`
- waits: `03.9`
- class: routine

### `03.9` Words

- reads: 03: 2.2, 3.1, 4.9, 4.11; 00: 5.6, 6
- writes: `crates/ink/`, `src-tauri/`
- needs: `03.3`, `03.8`
- class: routine

### `03.10` Modes

- reads: 03: 2.1, 3.1, 4.7, 4.8, 4.11; 00: 6; 01: 3.2
- builds: `check_stroke`
- calls: 01: `strokes`
- writes: `crates/ink/`, `src-tauri/`
- needs: `01.10`, `03.3`, `03.6b`
- waits: `07.6b`
- class: hard

### `03.11` Interruptions

- reads: 03: 2.1, 3.1, 4.1, 4.4, 4.9, 6
- builds: `pad_abort`, `pad_strokes`
- writes: `crates/ink/`, `src-tauri/`, `crates/trackpad/`
- needs: `03.1`, `03.3`, `03.4`
- class: routine
- open: In unit `F.1` a finger held still sent nothing for 5.5 s and then moved, and a
  system gesture of four fingers left three touches with neither a lift nor a cancel
  while write mode went on. So silence alone ends no touch, and section 6 ends a stale
  one only when the next contact begins. What becomes of a pen that is held still for
  longer than `stale_touch_ms` when a second contact begins is this unit's to try, and so
  is a sleep whose two notices from the system span several short sleeps, as one pair did
  in that test.

### `03.12` Real traces

- reads: 03: 4.8, 4.9, 4.11, 7
- writes: `crates/ink/`, `harness/03.12/`
- needs: `F.5`, `03.6b`, `03.8`, `03.9`, `03.10`
- class: routine, by hand

### `03.13` Force reader

- reads: 03: 2.1, 3.1, 4.1, 4.6, 4.8, 4.11, 5, 6, 7
- writes: `crates/trackpad/`, `src-tauri/`, `harness/03.13/`
- needs: `F.1`, `03.3`, `03.5`, `03.6b`, `03.11`
- class: hard, by hand

### `07.6b` Introductions

- part: tracing
- reads: 07: 4.4, 4.7, 4.16, 6; 02: 4.5; 03: 3.1, 3.2, 4.6, 4.7
- calls: 02: `learner_record_attempt`, `learner_confidence`, `learner_mark_introduced`;
  03: `pad_begin`, `pad_next`, `pad_finish`, `pad_undo`, `pad_clear`, `ink_reference`
- writes: `crates/lesson/`, `app/`
- needs: `02.2`, `02.7`, `02.10`, `03.6a`, `07.6a`, `03.3`, `03.5`, `03.10`
- class: routine

### `07.16` Writing joins

- reads: 07: 4.4, 4.5, 4.7, 4.16, 4.23, 6; 00: 5.7; 03: 3.1, 3.2, 4.6, 4.7, 4.10
- calls: 02: `learner_record_attempt`, `learner_confidence`; 03: `pad_begin`, `pad_next`,
  `pad_finish`, `pad_give_up`, `pad_undo`, `pad_clear`, `pad_abort`, `pad_help`,
  `pad_strokes`, `ink_score`, `ink_reference`
- writes: `crates/lesson/`, `app/`, `src-tauri/`, `harness/07.16/`
- needs: `02.2`, `02.10`, `03.6a`, `07.2a`, `07.4`, `07.5`, `03.3`, `03.4`, `03.6b`,
  `03.10`, `03.11`, `07.6b`
- waits: `07.11b`
- class: routine, by hand

### `07.11b` Phrase loops

- part: the gap
- reads: 07: 4.4, 4.10, 4.16; 01: 3.2; 02: 3.5
- calls: 01: `phrase`; 02: `learner_record_attempt`; 03: `pad_begin`, `pad_finish`,
  `ink_score`
- writes: `crates/lesson/`, `app/`
- needs: `01.10`, `02.2`, `07.11a`, `03.3`, `03.6b`, `07.16`
- waits: `07.18`
- class: routine

## Stage 5

### `07.10b` Review

- part: a node opened from the map
- reads: 07: 3.1, 4.13; 02: 3.5, 4.11; 08: 4.11
- calls: 02: `learner_cold_check`, `learner_record_attempt`
- writes: `crates/lesson/`, `src-tauri/`
- needs: `02.2`, `02.13`, `07.10a`
- class: routine

### `08.3` The sheet, drawn

- reads: 08: 2.2, 3.2, 3.3, 3.4, 4.1, 4.2, 4.5, 4.6, 4.7, 4.8, 4.15, 4.16, 4.17, 4.18, 5,
  7; 01: 3.2; 02: 4.8, 4.9; 04: 4.11; 07: 4.1, 4.15, 4.20
- builds: `map_sheet`, `map_spelled`, `regions`, `layout`
- calls: 01: `content_version`, `node`, `meanings`, `assets`, `prerequisites`, `sounds`,
  `words_said_with`, `pinyin`, `graph_get_strokes`, `graph_get_assets`; 02:
  `learner_confidence_map`, `learner_propose`, `learner_frontier`, `learner_spelled`,
  `learner_preference_get`
- writes: `app/`, `src-tauri/`, `crates/graph/`
- needs: `F.6`, `01.10`, `08.1`, `08.2`, `02.7`, `02.10`, `02.11`, `02.14`
- waits: `08.4`, `08.8`
- class: hard

### `08.4` The hand

- reads: 08: 2.3, 3.2, 3.4, 4.1, 4.3, 4.5, 4.6, 4.7, 4.8, 4.12, 4.14, 4.15, 4.16, 4.18,
  6, 7; 02: 3.2; 03: 3.1, 4.1, 4.2; 07: 4.1, 4.2, 4.20
- builds: `map_enter`, `map_leave`
- calls: 02: `learner_preference_get`, `learner_preference_set`; 03: `pad_enter`,
  `pad_leave`, `pad_stream`, `pad_knock`
- writes: `app/`, `src-tauri/`, `harness/08.4/`
- needs: `F.1`, `F.6`, `02.14`, `03.1`, `07.1`, `08.3`
- waits: `08.5`, `08.6`, `08.7`, `08.8`, `08.10`, `04.11`
- class: hard, by hand

### `08.5` The look

- reads: 08: 3.2, 4.8, 4.9, 4.10, 6; 01: 3.3; 02: 3.2, 4.11; 05: 3.3, 4.10
- builds: `map_item`, `map_looked`
- calls: 01: `meanings`, `assets`, `graph_get_neighbourhood`; 02: `learner_mark_looked`,
  `learner_confidence`; 04: `spell_show`; 05: `audio_model`
- writes: `app/`, `src-tauri/`
- needs: `01.10`, `02.10`, `02.13`, `05.11`, `08.4`
- waits: `08.7`, `04.8`
- class: routine

### `08.6` The detail view

- reads: 08: 3.2, 3.4, 4.6, 4.8, 4.9, 4.10, 4.11, 4.12; 00: 4; 01: 3.3; 02: 3.5, 4.8; 04:
  3.2, 4.9; 07: 4.3, 4.18, 4.20
- calls: 01: `graph_get_strokes`, `graph_get_assets`; 02: `learner_confidence`,
  `learner_confidence_map`, `learner_route`, `learner_flag`; 04: `spell_show`
- writes: `app/`, `src-tauri/`
- needs: `01.10`, `02.10`, `02.11`, `02.14`, `08.5`
- waits: `08.7`, `08.8`, `04.8`
- class: routine

### `08.7` Trying

- reads: 08: 3.2, 4.6, 4.8, 4.9, 4.10, 4.11, 4.12, 4.18; 00: 4; 02: 3.2; 07: 3.1, 4.11,
  4.13
- builds: `map_try`
- calls: 02: `learner_confidence`, `learner_route`, `learner_confidence_map`; 03:
  `pad_enter`, `pad_leave`; 07: `lesson_start`
- writes: `src-tauri/`, `app/`, `harness/08.7/`
- needs: `02.10`, `02.11`, `03.1`, `07.1`, `07.8`, `07.16`, `07.10b`, `08.4`, `08.6`
- class: routine, by hand

### `08.8` Destinations

- reads: 08: 3.2, 3.4, 4.6, 4.7, 4.8, 4.9, 4.10, 4.12; 02: 3.2, 4.14; 09: 4.5, 4.7
- calls: 02: `learner_set_destination`, `learner_clear_destination`,
  `learner_destinations`, `learner_route`
- writes: `app/`
- needs: `02.11`, `08.4`, `08.6`
- waits: `09.3`
- class: routine

### `08.9` Starting over

- reads: 08: 3.2, 4.6, 4.13; 02: 3.2, 4.16
- calls: 02: `learner_restart`, `learner_cancel_restart`, `learner_confidence`
- writes: `app/`
- needs: `02.3`, `02.10`, `08.6`
- class: routine

### `08.10` Search

- reads: 08: 3.3, 4.7, 4.8, 4.14; 02: 3.2; 04: 3.2, 4.9, 4.12
- calls: 02: `learner_preference_get`, `learner_preference_set`; 04: `spell_candidates`
- writes: `app/`
- needs: `02.14`, `08.4`
- waits: `04.11`
- class: routine

### `08.11` Size

- reads: 08: 3.2, 4.7, 4.15, 4.18, 5, 7
- writes: `app/`, `harness/08.11/`
- needs: `F.6`, `08.3`, `08.4`
- class: routine, by hand

## Stage 6

### `06.1` Microphone

- reads: 06: 2.1, 2.4, 3.1, 4.1, 4.15, 5, 6; 00: 7.2
- builds: `voice_begin`, `voice_end`
- calls: 02: `learner_preference_get`
- writes: `src-tauri/`, `harness/06.1/`
- needs: `02.14`
- class: hard, by hand

### `06.2` Opening and closing

- reads: 06: 2.1, 3.1, 4.2, 4.3, 4.15, 6
- builds: `voice_stream`, `voice_hold`
- calls: 01: `assets`
- writes: `src-tauri/`
- needs: `01.10`, `06.1`
- class: hard

### `06.5` Syllables

- reads: 06: 2.3, 3.2, 3.3, 4.4, 4.5, 4.7, 4.15, 6; 05: 2.2
- builds: `align`
- writes: `speech/`
- needs: `06.6`, `06.8`
- class: hard

### `06.9` Answers

- reads: 06: 2.3, 3.2, 3.3, 3.4, 3.5, 4.4, 4.7, 4.8, 4.15, 6; 00: 5.8, 6; 09: 4.20
- builds: `speech_score`, `score`
- calls: 01: `content_version`, `node`, `assets`; 02: `learner_calibration`
- writes: `src-tauri/`, `speech/`
- needs: `01.10`, `06.6`, `06.8`, `06.11a`, `02.4`, `06.5`
- class: routine

### `06.3` Takes

- reads: 06: 2.1, 2.3, 3.1, 4.3, 4.15, 6
- builds: `voice_retake`, `voice_give_up`, `voice_abort`, `voice_resume`
- calls: 02: `learner_unscored`
- writes: `src-tauri/`
- needs: `02.4`, `06.1`, `06.2`, `06.9`
- class: routine

### `06.4` Signals

- reads: 06: 3.1, 4.2, 4.3; 00: 5.6
- writes: `src-tauri/`
- needs: `06.1`, `06.2`, `06.3`
- class: routine

### `06.10` Repeatable

- reads: 06: 2.3, 3.2, 3.3, 4.4, 4.10, 6; 02: 3.5
- calls: 01: `assets`, `frames`; 02: `learner_record_rescore`
- writes: `src-tauri/`, `speech/`
- needs: `01.10`, `02.3`, `06.9`
- class: routine

### `06.11b` The service

- part: the core's side: starting the service, what happens when it fails, catching up,
  its status and the calibration
- reads: 06: 2.4, 3.2, 3.3, 3.4, 3.5, 4.10, 4.11, 4.15, 5, 6; 00: 9; 02: 3.5
- builds: `speech_prepare`, `speech_status`, `speech_calibration`
- calls: 02: `learner_preference_get`, `learner_calibration`, `learner_unscored`,
  `learner_record_rescore`
- writes: `src-tauri/`
- needs: `06.11a`, `02.3`, `02.4`, `02.14`, `06.9`
- waits: `06.14`
- class: hard

### `06.7` The scale

- reads: 06: 2.2, 3.1, 3.2, 3.3, 4.6, 4.15, 6; 00: 6; 02: 3.5
- builds: `voice_check_begin`, `voice_check_end`, `speech_rest`, `voice_check`
- calls: 02: `learner_calibration`, `learner_record_calibration`
- writes: `src-tauri/`, `speech/`
- needs: `06.8`, `02.4`, `06.1`, `06.5`, `06.9`, `06.11b`
- class: routine

### `06.12` Speed

- reads: 06: 3.3, 4.10, 4.15
- writes: `src-tauri/`, `speech/`
- needs: `06.9`
- class: routine

### `06.13` What is shown

- reads: 06: 2.3, 3.1, 4.5, 4.12, 4.15; 05: 2.2
- builds: `voice_feedback`, `voice_play`
- calls: 01: `assets`; 02: `learner_attempt`
- writes: `src-tauri/`
- needs: `01.10`, `02.3`, `06.9`
- class: routine

### `06.14` Proving and installing the tone scorer

- reads: 06: 2.4, 3.2, 4.9, 4.11, 4.13, 4.15, 6; 00: 8; 01: 2.1; 02: 3.5; 05: 4.5
- builds: `speech_can_score`, `speech install`, `speech prove`
- calls: 01: `clips_hash`, `content_version`, `voices`, `close_sounds`; 02:
  `learner_unscored`, `learner_record_rescore`, `learner_preference_get`
- writes: `speech/`, `src-tauri/`
- needs: `F.2`, `01.10`, `06.8`, `02.3`, `02.4`, `02.14`, `06.3`, `06.5`, `06.9`, `06.11b`
- class: hard, long job

### `06.15` The sound scorer

- reads: 06: 2.3, 2.4, 3.2, 3.3, 4.9, 4.13, 4.15, 6; 01: 3.2, 4.8
- builds: `speech_set_sounds`
- calls: 01: `close_sounds`, `node`; 02: `learner_preference_get`,
  `learner_preference_set`
- writes: `src-tauri/`, `speech/`
- needs: `01.10`, `06.16`, `02.14`, `06.9`, `06.14`
- class: hard

### `07.17` Speech joins

- reads: 07: 2.1, 3.1, 4.4, 4.11, 4.14, 4.15, 4.23, 6; 00: 5.8; 06: 3.1, 3.2, 3.5, 4.2,
  4.12, 4.13
- calls: 02: `learner_record_attempt`, `learner_set_askable`, `learner_confidence`; 05:
  `audio_model`; 06: `speech_prepare`, `speech_can_score`, `speech_score`, `speech_rest`,
  `voice_begin`, `voice_end`, `voice_give_up`, `voice_retake`, `voice_hold`,
  `voice_abort`, `voice_resume`, `voice_stream`, `voice_feedback`, `voice_play`
- writes: `crates/lesson/`, `src-tauri/`, `app/`, `harness/07.17/`
- needs: `02.2`, `02.10`, `02.14`, `05.11`, `07.2a`, `07.5`, `07.6a`, `07.7a`, `07.8`,
  `07.10a`, `07.11a`, `07.12`, `06.1`, `06.2`, `06.3`, `06.7`, `06.9`, `06.11b`, `06.13`,
  `06.14`
- class: hard, by hand

### `07.19b` Settings and credits

- part: the speaking controls
- reads: 07: 4.15, 4.21; 06: 3.1, 3.2
- calls: 06: `voice_check_begin`, `voice_check_end`, `speech_status`,
  `speech_calibration`, `speech_set_sounds`
- writes: `src-tauri/`, `app/`, `harness/07.19b/`
- needs: `07.19a`, `06.7`, `06.11b`, `06.15`
- class: routine, by hand

## Stage 7

### `04.1` Arrangements

- reads: 04: 2.1, 3.1, 4.2; 01: 3.2
- calls: 01: `tiers`, `tier_nodes`, `slots`
- writes: `crates/lesson/`, `app/`
- needs: `01.10`
- waits: `04.5`
- class: routine

### `04.2` Palette

- reads: 04: 2.1, 3.1, 4.1, 4.4, 4.6, 4.8, 6; 00: 2.2; 01: 3.2; 02: 3.2; 03: 3.2
- builds: `build_begin`
- calls: 01: `node`, `parts`, `pieces`, `slots`, `strokes`, `lookalikes`, `hint`,
  `full_form`, `squeezed_forms`; 02: `learner_confusables`, `learner_confidence`; 03:
  `ink_reference`
- writes: `crates/lesson/`, `src-tauri/`
- needs: `01.10`, `02.10`, `02.14`, `03.6a`, `04.1`
- waits: `04.5`
- class: routine

### `04.3` Choosing

- reads: 04: 2.1, 3.1, 4.5, 6; 00: 5.6; 03: 3.1; 07: 2.1, 4.3
- writes: `crates/lesson/`, `app/`, `harness/04.3/`
- needs: `F.1`, `07.1`, `07.2a`, `04.1`, `04.2`
- waits: `07.18`, `07.21`
- class: routine, by hand

### `04.4b` Slots

- part: filling the slots in order
- reads: 04: 2.1, 4.2, 4.3, 4.5, 6; 01: 3.2
- calls: 01: `slots`, `strokes`
- writes: `crates/lesson/`, `app/`
- needs: `01.10`, `04.4a`, `04.1`, `04.3`
- class: routine

### `04.5` Scoring

- reads: 04: 2.2, 3.1, 4.6, 4.8, 6; 00: 5.4; 01: 3.2
- builds: `build_score`
- calls: 01: `slots`, `parts`, `pieces`, `full_form`, `squeezed_forms`
- writes: `crates/lesson/`, `src-tauri/`
- needs: `01.10`, `04.2`, `04.4b`
- class: routine

### `04.6` Evidence

- reads: 04: 2.2, 4.6, 4.7, 4.8; 00: 5.5, 5.6, 6; 02: 4.2, 4.7
- writes: `crates/lesson/`
- needs: `04.5`
- waits: `07.18`
- class: routine

### `04.7` One-off pieces

- reads: 04: 2.1, 4.1, 4.4, 4.7, 4.15; 00: 2.2; 01: 3.2; 02: 4.5
- calls: 01: `pieces`, `node`; 02: `learner_confidence`
- writes: `crates/lesson/`
- needs: `01.10`, `02.10`, `04.2`, `04.5`
- class: routine

### `07.18` Building joins

- reads: 07: 4.3, 4.4, 4.5, 4.9, 4.16, 6; 04: 3.1, 4.2, 4.3, 4.5
- calls: 02: `learner_record_attempt`; 04: `build_begin`, `build_score`, `build_reveal`
- writes: `crates/lesson/`, `app/`
- needs: `02.2`, `04.4a`, `07.2a`, `07.5`, `07.7a`, `07.11b`, `07.16`, `04.2`, `04.5`
- class: routine

### `07.7b` The loop

- part: the full count
- reads: 07: 4.4, 4.9
- writes: `crates/lesson/`
- needs: `07.7a`, `07.16`, `07.17`, `07.18`
- class: routine

## Stage 8

### `05.13b` Timing

- part: `audio_stretched`, which a reading asks for
- reads: 05: 3.3, 4.10, 5, 6; 00: 9; 09: 4.16
- builds: `audio_stretched`
- calls: 01: `asset`
- writes: `src-tauri/`
- needs: `F.2`, `01.10`, `05.11`
- class: routine

### `09.1` `resolve terms`

- reads: 09: 2.1, 2.2, 3.1, 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.8, 4.25; 00: 2.2; 01:
  2.1, 2.3, 4.5, 4.9
- builds: `resolve terms`
- writes: `pipeline/`
- needs: `01.3`, `01.6`, `08.1`
- waits: `09.2`, `09.3`
- class: routine

### `09.2` The build

- reads: 09: 2.2, 2.4, 3.1, 3.2, 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 4.23; 00: 3; 01: 2.4, 3.2,
  4.1, 4.5, 4.7
- builds: `domains hook`, `fields`, `field_terms`, `term`
- calls: 01: `prerequisites`
- writes: `pipeline/`, `crates/graph/`
- needs: `01.9`, `01.10`, `02.11`, `09.1`
- waits: `09.3`, `09.9`
- class: routine
- open: `build` stops for a word of a field that has no row on the fields sheet. Those
  rows are made by `layout place`, which step 5 extends, and step 5 needs this step's
  build.

### `09.3` Offering

- reads: 09: 4.4, 4.5, 4.7, 4.8; 02: 3.2, 4.10, 4.11, 4.14
- calls: 02: `learner_set_destination`, `learner_clear_destination`, `learner_route`,
  `learner_destinations`, `learner_request_loop`
- writes: `crates/learner/`
- needs: `02.11`, `02.12`, `02.13`, `09.2`
- class: routine

### `09.4` Teaching a term

- reads: 09: 3.2, 4.4, 4.5, 4.6, 4.8; 02: 4.11; 07: 2.1, 4.5, 4.7, 4.8, 4.12, 4.17
- calls: 02: `learner_cold_check`, `learner_confusables`
- writes: `crates/lesson/`, `crates/learner/`, `app/`
- needs: `02.13`, `02.14`, `07.6a`, `07.9`, `07.13`, `07.14`, `07.15`, `07.16`, `07.17`,
  `07.18`, `09.2`, `09.3`
- class: routine

### `09.5` The fields sheet

- reads: 09: 2.5, 3.1, 3.2, 3.3, 4.3, 4.6, 4.7, 4.9, 4.25; 02: 4.11; 04: 4.12; 08: 2.1,
  2.2, 3.1, 3.2, 4.1, 4.2, 4.3, 4.4, 4.7, 4.9, 4.14
- builds: `find_english`, `field_find`
- calls: 02: `learner_mark_looked`; 08: `map_sheet`, `map_item`, `map_looked`, `layout
  place`
- writes: `pipeline/`, `crates/graph/`, `src-tauri/`, `app/`
- needs: `08.1`, `02.13`, `08.3`, `08.5`, `09.2`
- waits: `04.11`
- class: routine

### `09.6` `texts plan`

- reads: 09: 2.3, 3.1, 4.4, 4.8, 4.10, 4.11, 4.12, 4.23, 4.25; 01: 2.4; 02: 3.4
- builds: `texts plan`
- calls: 02: `learner order`
- writes: `pipeline/`
- needs: `02.11`, `09.2`
- waits: `09.8`, `09.9`
- class: routine

### `09.7` `texts check`

- reads: 09: 2.1, 2.3, 3.1, 4.4, 4.8, 4.12, 4.13, 4.23, 4.25; 01: 4.1, 4.8, 4.9
- builds: `texts check`
- writes: `pipeline/`
- needs: `09.2`, `09.6`
- waits: `09.8`
- class: routine

### `09.8` Review

- reads: 09: 2.1, 2.3, 3.1, 4.12, 4.13, 4.14, 4.15, 4.25, 6; 01: 2.3, 3.1; 02: 3.4
- builds: `texts sheet`, `texts take`, `texts prove`, `texts report`
- calls: 01: `flags`; 02: `learner flags`
- writes: `pipeline/`
- needs: `01.7`, `02.14`, `09.6`, `09.7`
- class: hard

### `09.9` The bank in a build

- reads: 09: 2.3, 2.4, 3.1, 3.2, 4.5, 4.12, 4.16, 6; 01: 2.3, 2.4, 3.2, 4.7, 4.9; 05: 4.1,
  4.7
- builds: `passages`, `passage`, `introducing`
- calls: 01: `phrases_for`, `phrase`; 05: `clips make`, `clips check`
- writes: `pipeline/`, `crates/graph/`
- needs: `01.10`, `05.3`, `05.4`, `05.5`, `05.9`, `09.2`, `09.7`, `09.8`
- class: routine

### `09.10` A reading

- reads: 09: 2.6, 3.2, 3.3, 4.16, 4.17, 4.18, 4.20, 4.25; 02: 3.5, 4.4, 4.5; 05: 3.3,
  4.10, 4.11; 07: 2.1, 2.3, 3.1, 3.2, 4.2, 4.11, 4.14
- calls: 02: `learner_readings`, `learner_confidence`, `learner_destinations`,
  `learner_preference_get`, `learner_preference_set`, `learner_record_attempt`; 05:
  `audio_stretched`, `audio_model`; 07: `lesson_start`, `lesson_offer`, `lesson_key`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `F.1`, `02.2`, `02.10`, `02.11`, `02.14`, `05.11`, `07.1`, `07.2a`, `07.5`,
  `07.8`, `07.9`, `05.13b`, `09.3`, `09.9`
- waits: `09.11`
- class: routine

### `09.11` What a reading records

- reads: 09: 2.6, 4.19, 4.20, 4.25; 00: 5.5, 6; 02: 4.7, 4.12, 4.15; 06: 2.3, 4.8; 07:
  2.1, 4.4, 4.15
- calls: 02: `learner_record_attempt`, `learner_review_next`, `learner_confidence`; 06:
  `speech_score`, `speech_can_score`
- writes: `crates/lesson/`, `crates/learner/`
- needs: `02.2`, `02.10`, `02.14`, `06.9`, `06.14`, `09.10`
- class: routine

### `09.12` Cards

- reads: 09: 4.19, 4.20, 4.21; 02: 4.12; 07: 4.18; 08: 4.9
- calls: 02: `learner_mark_consulted`, `learner_confidence`, `learner_review_next`; 05:
  `audio_model`
- writes: `crates/lesson/`, `crates/learner/`, `app/`
- needs: `02.10`, `02.14`, `05.11`, `07.15`, `09.10`, `09.11`
- class: routine

### `09.13` Introducing a term

- reads: 09: 4.5, 4.17, 4.18, 4.22; 02: 4.5, 4.10, 4.12; 07: 4.18
- calls: 02: `learner_mark_introduced`, `learner_request_loop`, `learner_review_next`; 05:
  `audio_model`
- writes: `crates/lesson/`, `crates/learner/`, `app/`, `harness/09.13/`
- needs: `02.7`, `02.12`, `02.14`, `05.11`, `09.10`, `09.12`
- class: routine, by hand

### `09.14` The opening screen

- reads: 09: 4.17, 4.24; 07: 3.1, 4.12
- writes: `crates/lesson/`, `app/`, `harness/09.14/`
- needs: `07.9`, `09.10`
- class: routine, by hand

## Stage 9

### `04.8` Spelling gate

- reads: 04: 2.4, 3.2, 4.9, 4.14, 6; 00: 4; 02: 4.4, 4.8; 07: 4.13
- builds: `spell_allowed`, `spell_show`
- calls: 01: `node`, `pinyin`, `meanings`, `dependents`; 02: `learner_preference_get`,
  `learner_confidence`, `learner_spelled`
- writes: `crates/lesson/`, `src-tauri/`
- needs: `01.10`, `02.7`, `02.10`, `02.14`
- class: routine

### `04.9` Spelling lessons

- reads: 04: 2.3, 3.2, 4.9, 4.10, 4.14, 6; 01: 4.8; 02: 4.4; 07: 4.13
- builds: `spell_next`
- calls: 01: `pinyin`, `sounds`; 02: `learner_spelled`, `learner_confidence`
- writes: `crates/lesson/`, `src-tauri/`, `pipeline/`
- needs: `01.10`, `02.7`, `02.10`, `04.8`
- waits: `07.21`
- class: routine

### `04.10` The `spell` skill

- reads: 04: 2.3, 3.2, 4.10, 4.11, 4.12, 6; 00: 4, 5.4; 01: 4.8
- builds: `spell_score`, `spell_askable`
- calls: 01: `sounds`, `frames`, `pinyin`, `close_sounds`; 02: `learner_confidence`,
  `learner_spelled`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `01.10`, `02.7`, `02.10`, `04.8`, `04.9`
- class: routine

### `04.11` Candidate bar

- reads: 04: 3.2, 4.9, 4.11, 4.12, 6
- builds: `spell_candidates`
- calls: 01: `node`, `pinyin`; 02: `learner_spelled`; 09: `field_find`
- writes: `crates/lesson/`, `app/`
- needs: `01.10`, `02.7`, `09.5`, `04.8`, `04.10`
- class: routine

### `04.12` Keys

- reads: 04: 3.2, 4.11, 4.12, 4.13, 5, 6, 7; 07: 4.2
- writes: `app/`, `harness/04.12/`
- needs: `04.10`, `04.11`
- waits: `07.2b`, `07.21`
- class: hard, by hand

### `07.2b` Keys

- part: the typing keys
- reads: 07: 3.1, 4.2, 5, 6; 04: 2.3, 4.13
- builds: `lesson_typed`
- writes: `crates/lesson/`, `src-tauri/`, `app/`
- needs: `07.2a`, `07.8`
- waits: `07.21`
- class: routine

### `07.21` Spelling

- reads: 07: 2.1, 3.2, 4.2, 4.12, 4.13, 4.19, 6; 04: 3.2, 4.9, 4.10, 4.11, 4.12, 4.13
- calls: 02: `learner_mark_spelled`, `learner_preference_get`, `learner_record_attempt`;
  04: `spell_next`, `spell_show`, `spell_askable`, `spell_score`, `spell_candidates`; 05:
  `audio_model`
- writes: `crates/lesson/`, `app/`, `src-tauri/`
- needs: `02.2`, `02.7`, `02.14`, `05.11`, `07.5`, `07.9`, `07.15`, `04.8`, `04.9`,
  `04.10`, `04.11`, `07.2b`
- class: routine
