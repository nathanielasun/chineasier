# Final consistency check of files README, 00 to 07

Taken on 5 December 2026 against the files as they stood on 3 December at 21:10. This
file is a record of a check. It is not part of the architecture, changes no rule, and is
not listed in `README.md`. No architecture file was edited while it was made.

## How it was made

- Seven independent readers, each given one area and told to read the body text from
  scratch, to ignore change logs, not to open `01-07-consistency-check.md`, and to quote
  and line-reference everything they reported. Their reports are appendices A to G,
  unedited.
- The author of this file then read the cited passages for the most severe items of each
  report, about 35 in all. Every one of them was there as quoted. Three were judged less
  severe than reported (noted below). The remaining items are as reported and were not
  re-read.
- Severity: **A** means two passages cannot both be followed, or a path has no way
  through. **B** means a builder would have to guess. **C** means wording, stale text or
  duplication.

## Totals

| Area | Appendix | Findings | A as reported | Reader's judgement |
|---|---|---|---|---|
| README, 00, 01 | A | 22 | 1 | 00 sound, 01 strained |
| 02, internal | B | 25 | 0 | strained |
| 02 and 07: review, proof, deferrals | C | 21 | 1 | strained |
| 02 and 07: loops, leaving, coming back | D | 24 | 1 | strained |
| 07, internal | E | 25 | 2 | strained |
| 05 and 06 | F | 20 | 3 | 05 sound, 06 needs consolidation |
| 03 and 04 | G | 24 | 3 | both strained |
| **All** | | **161** | **11** | |

Some findings appear in two reports. No reader found an arithmetic error: every worked
number, every guess chance and the 26-question first loop recompute correctly.

## The contradictions and dead ends (A), after re-reading

1. **Speech through a carrier phrase can never be scored in a first build, and the
   examples score it.** Proof is now needed per kind of spoken answer. Carrier phrases are
   generated in one voice, and file 05 says that kind "waits for paired proof recordings"
   (05:292-295, 06:1140-1142). Files 06 and 07 still show the repeated 吗 being scored
   (06:1276, 07:513, 07:2367-2369).
2. **Proof for every kind of speech other than a single syllable rests on recordings
   file 05 does not promise.** The second generated voice is optional, phrases are
   generated only, and the neutral-tone kind needs fifty pairs (06 section 4.13 against
   05 sections 4.2 and 7).
3. **File 06's failure table contradicts its own body.** Rows 06:1325 and 06:1331 say an
   answer is "recorded and stored unscored". The body (06:1033-1034, 06:1143-1144) and
   07:2824-2825 say the question is not asked at all.
4. **A loop can be offered that cannot run.** The reason `waiting` covers only the case of
   stroke order that cannot be taught. Nothing withholds a loop when captures cannot be
   saved or no sound can play (02:865-870, 02:1436-1438, 07:2423, 07:2430-2432).
5. **A mix-up on a built character cannot be recognised as drilled.** The follow-up names
   one piece in `against` and leaves `for` unset, so the rule that reads it finds nothing
   (02:1249-1253, 07:136, 07:911-912, 04:90).
6. **Coming back to a left loop is told two ways.** Items left out "go back to the queue"
   (07:1505-1509); after a good recap the loop "goes on to its remaining items"
   (07:1479-1481, 07:2671-2673).
7. **The `changes` signal for building has three answers.** The general rule counts a
   lift on an empty place (07:475-477). The table says building never produces it
   (07:632), and so do 04:388 and 00:357.
8. **Nothing issues the codes in `registry/patterns.tsv` and `components.tsv`,** and the
   rule for issuing them contradicts itself (01:109-116, 01:367, 01:900-907, 01:1245).
   This gap is original. Twelve rounds of checking did not find it.

Reported as A and judged B here: guess-first "the characters need no introducing"
against the stroke-order step (07:1107-1108, 07:956-960); "never both in one step" against
"the rows and then the ring" (07:351, 07:1960), which reads as a sequence that the text
never spells out; and file 07's restatement of when a character can be built, which drops
the single-stroke reason (07:996 against 04:160-168).

## What the B findings have in common

About 90 of the 161. Four kinds account for nearly all of them.

- **Shapes never given.** About twenty-five commands, payloads and fields are named and
  used on both sides of a seam with no fields: `learner_propose` and
  `learner_request_loop` returns, the prompt context and the `exclude` entry of
  `learner_review_next`, `availability` in the four spelling commands, `lesson_step`,
  `pad_begin`'s `characters`, `build_begin`'s tiles, the speech service's `voice_check`,
  `clip_tone` and `clip_choose`, `installed.json` and `proof.json`.
- **Central values missing.** The cold check's starting belief, "unsettled pressure",
  `age_gain`, `route_bonus`, `pattern_value`, `start_pace`, the rule behind
  `learner_frontier`, the reason-code list.
- **A rule with no counterpart on the other side.** File 02 names a case and file 07 has
  no script for it (a side neither taught nor checked, a promoted sense, a cold check of
  an inferred sound, the `echo` substitute), or the reverse.
- **One word, several meanings.** "Leave", "pause", "kind", "proof", "voice", "box",
  "item", "starting over", "accepted".

## The second reviewer's edit pass of 3 December (20:59 to 21:10)

All fifteen of its findings were real, and its fixes for six of them hold under a fresh
read (pattern proof needing two phrases, the below-gap fallback, spelling recorded on
display, `waiting` on a direct start, the speech guess chance, turn-by-turn recap).

What it cost:

- It edited all nine files, about 590 lines changed, and left no change-log entry
  anywhere.
- Its new text is in short imperative fragments that dropped definitions. Most readers
  located findings in those passages (04:137-141, 04:473-477, 07:316-317, 07:808-812,
  07:1655-1662, 02:1233-1291).
- It introduced shapes without defining them: `availability`, the prompt context,
  `exclude`, `allow_new`.
- It left restatements behind: 06:1325 and 06:1331, the scored 吗 examples, the singular
  gap at 07:1305 and 07:1312, the command lists at 07:324-327 and in 07 section 9, the
  indent at 02:473.
- Items 1 to 3 above follow from its per-kind speech proof. The root is shared: the
  per-kind floor came from an earlier outside review item that the first author applied.
  The second reviewer carried it to its conclusion, and nobody decided the consequence.

## Drift

Measured from the snapshot of 2 December 13:13 to now, about 32 hours of fix rounds and
no new module:

| | Before | Now | Change |
|---|---|---|---|
| Lines, nine files | 11,499 | 14,425 | +25% |
| Words in the bodies | 130,754 | 170,693 | +31% |
| Change-log lines | 1,022 | 1,455 | +42% |
| References between files | 718 | 902 | +26% |
| Acceptance checks | 376 | 487 | +30% |
| Commands | 94 | 99 | +5 |

The foundations have not moved: the stack, the module and process boundaries, the stores,
the decided principles, the arithmetic and the worked example are intact. The drift is of
four other kinds.

- **Scope.** The files moved from architecture into case-by-case specification. Readers
  traced chains where each fix needed the next: deferrals (askable, then per-context with
  five causes, then pair-wide, then `exclude` per scan), waiting for proof (seven patches
  on one rule), the cold check (seven mechanisms), sessions and the clock (six links).
- **Proportion.** Rare cases are specified at length (the order leak for 起 and 这, the
  optional force reader, three defences for a detached cursor) while central values and
  shapes are still missing.
- **Ownership.** Rules are restated instead of referenced: the speech guess chance in five
  files, "two phrases" in six, buildability in eight places, one of which has drifted.
  File 02 prescribes file 07's behaviour, file 07 restates file 02's proof arithmetic,
  file 06 holds lesson policy, file 00 carries install procedure.
- **Authority.** About 40,000 words were added that the owner never decided. The README
  still records file 01 as accepted at revision 7 of 13 and file 02 at revision 4 of 10.
  Several additions are product decisions made by reviewers: the review rhythm for
  unproved skills, per-kind speech proof, one-question checks.

The rounds are not converging. Five rounds fixed about 150 findings; a fresh read finds
161 more, and at least four of the eight A items sit in text the rounds themselves wrote.

## Appendices

Each appendix is one reader's report as delivered.


---

### Appendix A. README, 00-contracts and 01-knowledge-graph

CONSISTENCY CHECK OF README.md, 00-contracts.md AND 01-knowledge-graph.md (sections 1 to 9, read in full). Files 02 to 07 were spot-checked by grep and by reading the passages cited.

PART 1, FINDINGS (most severe first)

1. A. 01 has no writer for the pattern and component registries, and its code-issuing rule contradicts itself.
- 01:115-116: "`registry/components.tsv` ... Codes for parts Unicode does not encode. Same rules." and "`registry/patterns.tsv` ... Codes for grammar patterns."
- 01:109-110: "The pipeline reads these files and `build` never writes them."
- 01:367: "`registry sync` | Adds codes for concepts the current inputs need and the registry lacks (hierarchy ancestors)".
- 01:900-901: "**Codes are issued only when a decision is saved**, by a resolver or a review page as it writes `senses.tsv`. `build` issues none".
- 01:907, in the same list item: "`registry sync` gives them codes."
- 01:1245: "with a code from `registry/patterns.tsv`".
- Nothing issues the 148 pattern codes (`g0012`) or the `x0042` component codes, and `build` may issue none. 4.5 item 4 says "only when a decision is saved" and then names `registry sync`, which is not a saved decision. 3.1 limits `registry sync` to concepts, and "in a fixed order" is never defined.

2. B. First install of content is unspecified, although the speech install has the case.
- 00:604-607 and 01:370: "Then it renames `content/` to `content.old/` and `content.new/` to `content/`, and deletes `content.old/`."
- 00:614-615: repair applies only "where it finds no `content/` and a `content.old/`".
- 06:215: "A first install interrupted before publication leaves speech unavailable."
- On a fresh data folder (the normal state before step 1) there is no `content/` to rename. A kill after `content.new/` is written leaves no `content/` and no `content.old/`, which the repair rule does not cover. 01:1467 would then show "content must be rebuilt" beside a complete `content.new/`.

3. B. The scope of `run.lock` for `install` is stated three ways.
- 00:588: "held by the app while it runs and by either installer during publication".
- 00:607-608: "by `install` for as long as it works".
- 01:370: "before it touches anything, and holds it until it has finished".
- "During publication" would be the rename only. The other two cover staging, copying and checking too. An implementer must guess whether the app may start while `content.new/` is being copied.

4. B. 01 omits `read_aloud` for ordinary words and has no row for the other skills 00 delegates to it.
- 00:158: "`word` | `listen`, `read`, `read_aloud`, `speak`, and `write` when it has more than one character."
- 00:220: "File 01 states which of these conditions hold for each node."
- 01:1122: "`listen`, `read` and `speak` on a word | Its primary concept is picturable. A grammar word has `read_aloud`".
- 01 never says when an ordinary word tracks `read_aloud`. It also gives no condition for ordinary-word `write`, for sound skills or for pattern skills.

5. B. A single-stroke piece is both forbidden and expected.
- 01:620: "A branch of one stroke is never a piece."
- 01:1539: "No part anywhere has only one stroke."
- 01:205: "A forced split in `components.tsv` can make a character fully parted and still leave it not buildable."
- 01:1652-1653: "A character split by a forced line into two pieces, one of them a single stroke, has `fully_parted` 1 and `buildable` 0".
- The rule says a one-stroke piece is never made. The acceptance check requires one from a forced split. The text does not say whether it is a one-off piece, whether it is tracked, or how it squares with 01:1539.

6. B. Cross-check tools and sources are used but never defined.
- 01:1168: "an independent tone-change tool".
- 01:1254: "an independent word-segmentation tool".
- 01:784: "only where the stroke source and a second source agree".
- 01:154: "the official stroke-order table".
- 2.1 lists no source for any of these. 01:74-80 names only CHISE, cnchar and the speech models as cross-check-only.
- §7 rows 1494, 1507 and 1510 treat them as "Scaffold" or "published dump" unknowns.
- Four resolvers depend on them: `resolve formation`, `resolve phrases`, the tone cross-check and the stroke arbitration. An implementer cannot pin them in `sources.lock.toml`.

7. B. 00 says each part of a character becomes an attempt part, but a one-off piece cannot.
- 00:375-377: "Per part: a score for each part of the character ... as attempt parts."
- 00:781-782: "`write` on each of their parts."
- 01:632-633: a one-off piece "has no node, no edge and no state".
- 03:118: "produces no attempt part, since it has no node".
- 00 never states the exception, and 尔 in 00's own example is such a piece.

8. B. "Starting over" means two things.
- 00:654-655: "There is no erase-in-place. Starting over means archiving the profile and creating a new one."
- README:24: "Starting over creates a new profile and keeps the old one."
- README:193: "Partial restarts inside a profile".
- README:449: "starting over on part of the graph".
- 02:1401: "### 4.16 Starting over on part of the graph".
- 02 implements an in-profile `restart` event. 00 §8.1 gives only the whole-profile meaning, so a reader of 00 would reject the 02 feature.

9. B. Stale "unlocked units" in 00.
- 00:637: "Destinations, unlocked units".
- 00:744: "Nothing is mandatory or locked."
- README:257: "What unlocks the pinyin unit".
- No file from 02 to 07 defines "unlocked units". It is a leftover from a gated design, listed as profile state.

10. B/C. 00 says evidence follows four containment edges, but only three have a walk call.
- 00:135-137: "Evidence follows the four containment edges only".
- 01:421-422: the calls are "`parts`, `wholes`, `spelling`, `words_using`, `sounds` and `words_said_with`".
- 02:186-187 repeats the same list.
- Nothing walks `uses`, in either direction between a pattern and its words. Either the evidence rule drops `uses`, or a call is missing.

11. B. 01 treats a grammar word as an ordinary word with a one-character word.
- 01:390: "A character that has a one-character word is never shape only: it is taught and asked through that word, whose own readiness covers its meaning."
- 01:1104-1105: "A grammar word is ready as soon as a pattern uses it, so it can be ready while none of its patterns is".
- 00:186-188: "A grammar word is therefore asked from memory only inside a phrase".
- For 吗 or 的 there is no picturable meaning for readiness to cover. 01:1123's "Being asked on its own | A character or part with a one-character word" omits the grammar exception that 00 states.

12. B. `lookalike.score` has two scales in one column.
- 01:854: "The score is the share of strokes they have in common."
- 01:860-861: "The score falls as the distance grows."
- 01:408: "`lookalikes(id)` ... closest first".
- A `parts` pair and a `strokes` pair cannot be ranked "closest first" on one score. The resampling count and the distance-to-score map are also unspecified.

13. C. README states the spoken guess chance without the neutral case.
- README:354-355: "it is declared at one chance in four a syllable".
- 00:304-305: "one quarter per judged full tone and one half per judged neutral syllable".
- 07 (2264, 2829) agrees with 00. The README overview is wrong for neutral syllables.

14. C. README's source for contrasts is narrower than 01's.
- README:155-157: "contrasts between two phrases that differ only in that word, using the syllabus's own example phrases."
- 01:1337-1340: the partner may be "a built word itself, as 你好 is; or an example line of the syllabus, at any level the mirror holds; or ... a Tatoeba sentence".
- 01:1351-1352: "with a full stop where that source is the dictionary. So 你好吗？ gets 你好。 as its partner."
- A dictionary word given a full stop is a rule that no README decision accounts for.

15. C. "Checked" means different things.
- 01:311: "`checked` | integer | 1 when verified by a person."
- 01:203: "`formation_checked` | integer | 1 when `formation.tsv` has a row for it."
- 01:361: resolvers write rows "with `verified_by = auto`".
- An automatically accepted formation counts as checked in `char`, but an automatic edge would not count in `edge.checked`. 01:1021 (`origin_form` requires formation "checked") depends on the wider sense.

16. C. The call for crediting voices is named differently.
- 01:403: "Voices are credited through `voices` (file 05)."
- 05:254 and 07:231 use `audio_credits()`.
- 01:402 defines `voices()` as coverage, not licence.

17. C. Two names and layouts are not in 00.
- 01:464: "staging tables in `data/work/stage.db`". 00:565-572 and README:79 list no `data/work/`.
- `piece:你:1` (01:222, 03:118, 04:56, 04:73) is an ID form that 00 §2.2's grammar never mentions, although 00:3 says shared names are "defined here and only here".

18. C. "Bound" is used for two things.
- 01:247 `word.bound` means "not normally said on its own", and is also a `words.tsv` column.
- README:136 ("bound parts") and 01:1485 ("Bound parts can be cut cleanly") use it for `comp` nodes.
- 01:247 also says `bound` is 0 for every syllabus word, yet "that line's `bound` value" applies to a word that `words.tsv` supplies. For a syllabus word the dictionary lacks, both apply.

19. C. Section 8 and the body do not line up.
- Check 4 (01:1536-1537) tests "any outside −0.02 to 1.02 is reported". The body at 01:811-814 says only "without clamping".
- Step 7 (Pictures) holds the check on sound parts with no word. Step 11 holds the hint-row checks.
- No check covers `sound_match` (4.3 table), canonical `slots` form (01:714-716), `build --exclude-source` (01:103-105), or the lookalike score.

20. C. One idea has three names.
- 01:536: "Ready patterns that can become known".
- 01:1307: "Has enough ready material for a new proof".
- 01:1689: "that can become known".

21. C. README "must settle" lists have become summaries of settled decisions.
- README:412: "the pass mark of 0.5 that file 06 fixes for every spoken exercise".
- README:410-411: "how a third tone's shape is drawn, now that low is enough".
- README:479-481 (test 1) and 488-494 (test 2) carry file 03 and file 06 detail.
- Status rows 541-548 are change-log prose.

22. C. `sound_hint_min` is restated numerically.
- 01:808-809: "starts at three".
- 01:1716: "three or more characters".
- 07:2284: "3 characters".
- The default should have one home.

PART 2, DRIFT

a. Patch-on-patch.
- 01 §4.5 item 4 (900-907): the rule "only when a decision is saved" is followed in the same item by the `registry sync` exception. That exception is not carried into 2.3.
- 01 §4.3 `form_of` and hints, lines 653-697: a rule (edge only if the full character is in the tier), then an exception (阝 has two full characters, so no edge), then an `edge.hint` three-step order with sub-bullets. The part-ID rule (721-776) adds three steps and a five-row table.
- It is not always clear which governs. Rule 1 at 01:620 says "never a piece". Curation `split` lines, the 01:1653 check and 01:205 contradict it. 00:588 versus 00:607 is another case.
- 00:302-313, one paragraph of §5.4, stacks eight topics: handwriting, speech chance, several readings, recognition by repetition, matching, `speak` depends on `listen`, grammar words, and "The four full-tone bands give at most one passing tone". The last sentence belongs in 05 or 06.
- Formatting breaks (00:197, 00:471) show inserted text.

b. Rules restated in three or more places.
- The grammar-word readiness case ("ready itself ... none of its patterns is") appears at 01:1104, 1313, 1460, 1691 and 1742.
- The install and lock protocol appears at 00:604-617, 01:370, 01:1463-1465, 01:1610-1616 and 01:1730. 01:370 is a roughly 250-word table cell that copies 00.
- The rule that a hint without a picture is held back appears at 01:386, 390, 1121, 1123 and 1649.
- "Squeezed form is asked only inside a character" appears at 00:160, 188-190, 196-197 and 01:1121, 1123.
- The pinyin-withholding rule appears at README:21 and 247, 00:93-96 and 729-731, 01:440-450, and across 04. It uses three phrasings: "know well by ear", "high oral confidence" (README, 00:729) and "firm by ear" (04:588).
- The 498 / 372 / 138 / 108 counts and the asset-ID formula appear in several places.

c. Voice and terminology.
- Body prose contains history: 01:637 "The first draft of this rule tested whether...", 01:1211 "as revised by the research for file 06", and 01:1703-1728 "now written" / "now fetches".
- "item" has three meanings: 00's term (a word or pattern in a loop), the generic use in 00:744, and `phrase_item`.
- "layout" is a `char` column, a table and a pipeline hook, while 04 uses it for diagram shapes.
- "checked" has two meanings (finding 15). "bound" has two meanings (finding 18). "starting over" has two meanings (finding 8).
- The README says "budget" (32) and "allowance" (181). 02 uses both.
- Compare 00's compact definitions with 01's long narrative cells such as the `flags.tsv` row (01:130).

d. Cannot be built without guessing.
- Pattern and component code issuance (finding 1) and first install (finding 2).
- The cross-check tools (finding 6).
- "A tracked part gets a `char` node when it appears in the character frequency list" (01:649-651). No threshold or list is named beyond "SUBTLEX-CH".
- Stroke matching "by their outlines" (01:845) has no measure.
- Lookalike resampling and scoring (finding 12).
- Whether a `comp` building block can be split. 01:699-703 says "A building block is split only into nodes that already exist", but the `comp` table (01:212) has no structure columns.

e. Disproportion.
- Roughly 120 lines in 01 §4.3 for five radical-block codepoints, ⺼ and 阝, plus the `part_ids.tsv` machinery.
- The flags pipeline is about 25 lines of body plus 13 lines of acceptance (01:994-1013, 1584-1590).
- Against that, the central steps are one sentence or unnamed. These are: which tool decides a part-of-speech pick, how a stroke match is judged, and how `char` is told from `comp`.
- 01 §4.8 spends one list item on the `r` ending and one on 一/不 exceptions, but the cross-check tool is unnamed.

f. Boundaries.
- 00 now carries a procedure (the swap, with crash recovery, and the speech install). That is operational detail that 01 and 06 also own.
- 01 §4.7 "Which skills apply" and 01:1122-1123 restate 00 §4 and have drifted from it (findings 4, 11).
- The README feasibility tests and "must settle" lists carry content that belongs in 03, 06 and 07.
- 00 does not own the `piece:` ID or the clip and asset ID formula. 01:320 holds the formula and 05:103 restates it.
- Otherwise each file still does what its section 1 says. The counts reconcile. 138 = 54 + 84; 246 = 138 + 108; 168 + 92 + 8 = 268 (92 + 2×8 = 108); 371 + 1 = 372; 333 ÷ 148 gives 148 − 111 = 37 patterns that cannot have three phrases; the coordinate map (0, 900) to (1024, −124) is correct; 哪儿有 and 一点儿水 give the stated tone strings.

g. Intent versus decisions.
- No contradiction with the README purpose.
- Rules without a stated decision: the dictionary-attested contrast partner (finding 14), the local language model's "suspect" flag (01:158, absent from README and §5), and the launch minimums (mentioned only in the module outline).
- Fully local is respected.

Per-file judgement.
- README: strained. It has stale terms and a wrong overview line (findings 13, 18, 21). The "must settle" lists have turned into change summaries.
- 00: strained. It is mostly sound, but it carries omissions and leftovers (findings 3, 7, 8, 9, 10) and the long §5.4 paragraph. It would benefit from consolidating the lock rule and §5.4.
- 01: strained, with 4.3 and the grammar-word readiness rule needing consolidation. No arithmetic error was found. The drift is mainly new rules not propagated to restatements (findings 1, 4, 5, 11, 15, 19).

PART 3, NOT READ OR NOT VERIFIED
- I did not read the bodies of files 02 to 07 beyond the passages quoted above.
- I skipped the change-log sections (00 §14, 01 §10 past revision 7).
- I could not verify external facts: Unicode 18.0 equivalents, dataset counts (463, 386/333, 9,574, 371, 11, 9, nine tier-1 characters) and licence terms. The arithmetic checks above are internal only.
- Rule breach: I ran several greps whose file globs (`*.md`, `0[0-7]-*.md`) also matched 01-07-consistency-check.md. Their output was piped through `grep -v` filters, so I saw no lines from that file. I did not open it and did not touch archived-checks/.
- One earlier search command was denied by the permission system and did not run.
- I did not test every README status claim against files 02 to 07.

---

### Appendix B. 02-learner-model, internal

REPORT ON 02-learner-model.md (sections 1-9, lines 1-1970) AND ITS AGREEMENT WITH 00-contracts.md

I read all of 02 sections 1-9 and 00 sections 1, 4, 5, 6, 8, 9, 10 and 13. I spot-checked 01 by grep on the graph-call table, `phrases_for` and the grammar-word passages. I did not open the consistency-check file or archived-checks, and I did not read any change log.

Every number I recomputed in 02 is correct:
- one in 27 is 0.037, one in 81 is 0.012, and a field of four brings these to 0.009 and 0.003;
- 3 on a field of 8, 7 on a field of 2, 4 for a one-syllable word, 2 for two full tones, and 3 for 妈妈;
- the 4 to 15 allowance range;
- 0.3 then 0.51 for two passes by ear;
- 0.5 × 0.8 and 0.5 × 0.2 in the shared example;
- 45 s minus 1000 ms gives 44 s;
- rung 48 after a failure at 64 following a pass at 32;
- the three settings measured in days;
- the 4.19 values against the body.

So the findings below are gaps, restatement conflicts and untidiness. I found no arithmetic errors.

PART 1, FINDINGS (most severe first)

1. B. The cold-check "prior" has no starting value, and the first loop depends on it.
   - 02:1096-1102: "A cold check passed moves it up and one failed moves it down (`prior_smoothing`) ... While the estimate is under `prior_skip`, new items are taught directly; above it, they are marked `check` as well."
   - 02:1504 and 02:1508 list `prior_skip`, `prior_smoothing` and `breeze_weight`, but no initial estimate.
   - Three "don't know" answers at 0.2 smoothing take an initial value p0 to 0.512 × p0. That is under 0.1 only if p0 is below about 0.195.
   - So whether 4.20's first loop (02:1523-1527, "好 ... brings", all taught) teaches or marks sides `check` is decided by a number nobody states. Check 8.13 (02:1807) tests only that the first loop is reached.

2. B. A rule is promised in three places and given in none: close neighbours are "moved earlier" in the cold-check queue.
   - 02:188-189: "`near` is used only to order cold checks."
   - 02:659-660: "A close neighbour of something known is only moved earlier in the queue of cold checks."
   - 02:1023-1024: "one fixed list ... commonest first, ties broken by ID. It depends on the content alone."
   - 02:1065 and 02:1149 queue "Ahead" checks "commonest first".
   - Nothing in 4.11 or 4.12 uses `near`, so either the promise is dead or it contradicts the fixed ladder.
   - 00:341-342 also says closeness "only make[s] an item worth checking sooner".

3. B. The cause of "held back" for a grammar word contradicts the next paragraph, and 01 gives a narrower condition.
   - 02:849-851: "`phrases_for` returns no ready phrase for it, because none of its patterns is ready and no other phrase contains it."
   - 02:853-857: "A pattern that uses such a word does not wait for it either. None of the pattern's ready phrases holds the word ... so the pattern can be taught through them without it."
   - Check 8.14 (02:1819) tests "A pattern that uses two words, one of them held back, is offered once the other is met."
   - If "none of its patterns is ready" held, no pattern using the word could be taught, and the paragraph and the check would describe nothing.
   - 01:2027-2029 and 01:1318-1319 say `phrases_for` returns nothing "only where no ready phrase contains it at all". 02:850's "none of its patterns is ready" is a restriction 01 corrected away.

4. B. Review section 1 does not say how unasked and unproved skills are ordered against each other, and "among them" contradicts the definition of due.
   - 02:1139-1140: "Owed: due skills, lowest adjusted memory first, and among them the **unasked** ones and those **waiting for proof**."
   - 02:326-327 (4.3): "A skill that has never been asked is not due."
   - 02:1194-1196: unasked skills "take one place in three while anything is due". 02:1236-1238: proof-waiting skills "share the one place in three with the unasked skills ... Among them the one nearest to proof comes first: the lowest `guess_left`."
   - Unasked skills are ordered by "oldest teaching first" and unproved ones by lowest `guess_left`. No rule merges the two lists into the shared slot, and unasked skills are not due, so they cannot be "among" the due ones. This is the central output of `learner_review_next`.

5. B. "Unsettled pressure" is used as a trigger and an input but never defined.
   - 02:779-780: "all three allowances are scaled down as the number of unsettled nodes approaches `unsettled_max`, but never below their floors."
   - 02:798: "When pressure is high it is a floor-sized loop."
   - 02:1130: review is suggested "when unsettled pressure is high."
   - There is no scaling formula, no threshold for "high", and no statement of whether "floor-sized" means every kind at its floor. `unsettled_max` is 40 at 02:1503.
   - Both the allowance and the suggested activity depend on this.

6. B. A pattern with one ready phrase is never proved, never firm, and eventually counts as unsettled for ever. The text states the first part and not the rest.
   - 02:1569-1570 and 02:1693 say it "cannot become known" and "never becomes known". 02:1228-1231 says its `unproved` offer "waits for another playable phrase."
   - 02:438-442 excludes a proof-waiting skill from unsettled only "for as long as its adjusted memory is above `target_retention`".
   - Once such a skill is due it is not firm and never can be, so it adds to unsettled pressure permanently.
   - Nothing says whether it counts toward `prove_suggest`, or whether it is due-asked through its single phrase.

7. B. The numbers that rank candidates have no starting value, against the file's own rule.
   - 02:227-228: "Every number below marked as a setting is a named starting value in section 4.19."
   - 02:1504: "`age_gain`, `route_bonus`, `pattern_value` | To be set in simulation". `start_pace` (02:1494) is likewise "guesses" with no values.
   - So ranking, ageing, route bonus and a pattern's own value cannot be built or tested as written. Check 8.11's "bound set from `age_gain`" has no number to test.

8. B. How a loop's contents are chosen has holes.
   - 02:1005-1006: "The program proposes whichever kind offers more usefulness per unit of cost." A phrase loop that brings "no new pattern at all" (02:951-952) has no stated usefulness, so the two kinds cannot be compared.
   - 02:916-918: step 3 adds only candidates that "share a brought part or sound". Nothing says what happens when none does, or whether the loop may stop at one item.
   - 02:891: "A candidate must also fit the allowance." This is a one-line stub with no rule for fractional half costs or per-kind overrun.
   - 02:989-997: a tie among refresher phrases with equal "fewest not firm" has no tie-break. A tie-break (smaller ID) exists only for the "waits" case.

9. B. Commands whose return value or rule exists only in the 3.2 table.
   - `learner_frontier(max_cost)` at 02:172 ("closest to what the learner has met") has no rule in section 4 and no acceptance check. Neither the ordering nor the use of `max_cost` is stated.
   - `learner_unsettled()` at 02:173 ("What is still unsettled") has no return shape.
   - 02:145 says "Each has a reason code." No code list exists in 02, and `reason code` appears nowhere else in 02, 07 or README (checked by grep). Only `all_met` and `waiting` are named.
   - `learner_set_destination` returns "The route ... and what is missing on it" (02:161), but 4.14 (02:1344) says it "returns the route and its cost".

10. B. Parameters have no defaults, and shapes are given in passing.
    - `learner_request_loop(kind?, asked_by?)` (02:146): there is no default for either. Omitted `kind` presumably means "the more useful kind" (02:1005), but this is not said.
    - `learner_cold_check(node, skill?)` (02:148) has no default for `skill`.
    - `learner_mark_introduced(loop, nodes)` (02:151) must carry "for each character or part whether its stroke order was traced", but the element shape is not given.
    - `learner_review_next` returns "ordered prompt contexts (4.12)". The context's fields appear only scattered through 02:1168-1172.

11. B. The order of prompt contexts is unspecified, and the passage reads as a patch.
    - 02:1168-1169: "Return the eligible hosts, frames or phrases in preference order, using the current build and the learner's standing."
    - No preference criterion is given.
    - Elsewhere a host is "commonest ready" (02:148). For unproved pattern offers, "absent from that run" (02:1228-1229) tells you which phrases are eligible but not which comes first.
    - An implementer must guess.

12. B. The attempt context `free` is never named in 02.
    - 00:435 defines `free` ("the learner opened the item themselves"). 02 uses only `practice`, `diagnosis` and `cold` by name; `loop` and `review` appear only as the 02:74 loop-table column and the 4.12 stream name, never as contexts.
    - 02:1322-1323 says a follow-up is withheld after "an attempt with the context `cold`, or one a learner made of a node they opened that had not been taught." This tests taughtness, which is not what `free` means.
    - So a `free` attempt on a taught node has no stated follow-up rule. Whether it is interpreted at all is also unstated.

13. B. The session rule and check 8.14 can be read to conflict.
    - 02:85-86: "A row written by a loop that is still open stays in that loop's session, however late it comes."
    - 02:1882-1884: "A lid closed for 40 minutes in the middle of a loop: the next answer starts a new session."
    - 02:1799-1800: "A loop closed more than `session_gap` after its last row has its `loop_ended` event in the loop's own session."
    - The three agree only if file 07 closes the loop before the next answer, which "resumes only within `session_gap`" (02:88) implies. The text never says that order.
    - Taken alone, an answer to a still-open loop belongs to the old session by line 85.

14. B/C. A spoken skill that "waits only for the skill it leans on" is "not asked again", yet it is due like any skill.
    - 02:1239-1241: "is not asked again. Another right answer would prove nothing."
    - Check 8.14 (02:1840-1841): "is not returned."
    - 02:323-325 and 02:1139: a skill with direct history is due at or below `target_retention` and is then owed.
    - Neither the rule nor the check says "while memory holds".

15. C. Export wording conflicts with a build check.
    - 02:1447-1448: "An export includes them unless the learner chooses to leave them out."
    - 02:1648-1649 (check 8.1): "Every attempt row in a duplicate or an export has its capture."
    - Import checks (02:1431) do not say whether captures may be absent.

16. C. Stored fields have no stated reader, and one fact has no home.
    - `state.lapses`, `direct_count`, `known_at` (02:119) and `params.basis` (02:77) have no reader or rule anywhere in sections 3-8.
    - The `spelled` event is read by `learner_confidence` ("whether its spelling has been shown", 02:169), but `exposure` (02:118) lists no spelling flag.

17. C. "Item" means two things.
    - 02:803-804: "An item is one word or one pattern. Characters, parts, sounds and concepts are never items." 00:33 says the same.
    - 02:355 and 02:1690: "One clean handwritten answer proves an item". 02:1534-1535: "`char:好`, `write` ... the item is proved at once". 02:576: "An item's pace record".
    - The proof and fluency passages use "item" for a node and skill, often a character.

18. C. The layering claim is false.
    - 02:225: "Each layer reads only the ones above it."
    - But 4.3 (02:324-325) is due-tested "adjusted by indirect evidence (4.7)". Firm (4.4) uses confidence (4.8, 02:384). Grading (4.2) reads the pace ratio from 4.6.

19. C. 00 holds stale or incomplete statements about what 02 owns.
    - 00:637 lists "Destinations, unlocked units", but nothing is ever unlocked (00:744, 02:31).
    - 00:657-660 lists the lasting record as "sessions and loops, attempts, captures, calibrations, and events". 02:77 adds `params` as lasting, and 02:75 adds `rescore` and `rescore_part`.
    - 00:581 describes `user.db` as "attempts, calibrations, preferences, and the state derived".

20. C. Unsettled is narrower in 02 than in 00.
    - 02:433: "a met word, character, sound or pattern with at least one practised skill that is not firm".
    - 00:30: "A met node with a practised skill that is not firm."
    - Parts (`comp`) can track `read` and `write` (00:160), so 02 silently omits them.

21. C. A dangling reference in 4.5.
    - 02:495-497: "The link case is its own because file 01 records, on the link, the meaning a part carries ... 月 is flesh in 脑".
    - The "case" is never introduced in 4.5, only in 4.10.
    - The orphan bullets at 02:485-490 and the odd indentation at 02:473 point to a patch (see Part 2c).

22. C. The mix-up rule states a consequence as if it were fixed.
    - 02:1254-1255: "Each confusion therefore earns the pair two contrasts, one at once and one later."
    - This holds only with `mixup_drills` = 2 (02:1511). It also assumes a follow-up was returned. 4.13's row for a neutral syllable with no frame carrier met (02:1297) returns none, so such a pair needs two later contrasts.

23. C. "Fading is the one place time is counted" (02:609-610) is read in 4.7 context.
    - Memory (4.3) and fluency fade (4.6, `fluency_base_days`) also count days, as 02:1513-1514 admits.

24. C. Section 8 has no check for several commands or rules.
    - Missing: `learner_frontier`, `learner_unsettled`, `learner_mark_spelled`, `learner_preference_*`, `learner_attempt`, `profile_rename`, `profile_archive`.
    - Missing rules: the new-session trigger on content or app version change (02:87-88), and `pace_cap`.
    - Related: 4.19 says settings are "overridable per profile" (02:1477), but no table or command says how. `preference` (02:128) is for settings the learner has changed.

25. C. Every added rescore triggers a full rebuild.
    - 02:1395: "A full rebuild runs ... when a rescore row is added."
    - 02:150: `learner_record_rescore` "Starts the rebuild".
    - File 06 backfills speech in bulk (02:1376), so N rescores mean N whole-record rebuilds. Batching or coalescing is not mentioned.

PART 2, DRIFT

a. Patch-on-patch. Yes, in four places.
- 4.10 grammar-word hold-back is a rule plus exceptions, then exceptions to those.
  - 02:848-858 states the hold-back, then "a pattern that uses such a word does not wait".
  - Then 02:955 "a held-back word apart", and 02:1009 "held-back words apart", and "A word a pattern is waiting for" at 02:1014-1017 (a tier exception whose own reason is a held-back-style case).
  - "Held-back ... apart" is restated at 02:853, 955, 1009, 1741 and 1818, each with slightly different wording of the cause.
- 4.5 concept-met-by-proof (02:471-497) is a paragraph, then bullets that do not hang off any list lead-in, then a "link case" sentence about an unintroduced case.
- 4.10 candidates (02:830-846) are a five-bullet list whose punctuation shows insertion. Bullets 1-2 end "; or". Bullet 3 ends with a period and starts a separate story. Bullets 4-5 return to "; or".
- 4.12 Deferrals (02:1176-1186) is a cause list plus "These exclusions last for the caller's current scan even if the corresponding deferral expires."
- Related: 02:1239-1241 ("not asked again") vs "due" (finding 14). I cannot tell which governs.

b. Rules restated in three or more places.
- The "answers that cannot differ count once" rule is in 4.4 (02:367-372), 4.11 (02:1075-1078), 4.18 (02:1459-1464), section 6 (02:1621), check 8.13 (02:1812-1814) and 00:288-289. The "one chance in 512 vs one in eight" history is told in both 4.4 and 4.11.
- "Waiting for proof is not unsettled" is in 00:30, 02:388-392, 438-442, 1550, 1623, 1640 and 1693-1695.
- The two-phrase proof of a pattern is in 02:373-377, 382-383, 1002-1003, 1228-1232, 1568-1570, 1693, 1805-1806 and 1874-1879.
- "Carried once" is in 02:882-884, 1612, 1779-1784 and 1831.
- Speech leans on listen/read is in 00:308-312, 02:361-366, 1239-1241 and 1907-1908.
- Mostly consistent with each other, but there is no single owner, so any future change will drift again.

c. Terminology and voice.
- "Item" is overloaded (finding 17). "Owed" names both the section 1 category and the `owed` flag. The `unproved` fallback is in section 1 but "has `owed: false`" (02:1227).
- `prove_gap` is the gap for three unrelated things: proof return (02:1217), mix-up contrasts (02:1142, 1255) and speed offers (02:1147). It is also named in the 4.19 row as "20 first tries".
- "Block" and "building-block loop" are used for the same kind: 02:74 has `block`, prose has "building-block".
- "Asked", "taught", "introduced", "unasked" and "unproved" are all used as ordinary words and as terms.
- Style shifts to terse imperative fragments, with information lost:
  - 02:1128-1135 ("Otherwise suggest the loop when both activities are available.")
  - 02:1168-1186 ("Return the eligible hosts ... in preference order"; "fetch the next batch"; "Filter `exclude` by (node, skill, context) ...")
  - 02:479-483 ("Resolve retired concept IDs ...", "Credit the recorded cues ...")
  - 02:860-863 ("Introduce that side and retain the sides already taught or proved.")
  - 02:1375-1391
  - 02:373-377 ("keep the distinct IDs ...")
  - 02:1165-1166 ("The ordinary opening checks start with their own offer.")
- The terse passages lost: the context preference order, what "a batch of deferred offers" is, and what "ambiguous answer" means (02:1206-1207).

d. Cannot build without guessing. See findings 1, 4, 5, 8, 9, 10 and 11:
- the `prior` start value;
- the merge of unasked and unproved;
- the pressure scaling and threshold;
- the missing return shapes and reason codes;
- the preference order;
- the `kind` default.

e. Disproportion.
- Heavy machinery supports `known`, a standing used for display only: "Known | The status shown in an item's detail view. Nothing is withheld for lack of it." (02:411).
  - The machinery is session rules with wall-time and rescore exceptions (02:79-89), `state` holding sessions spanned, "known earned once", and 4.4's text.
  - `known_at` has no reader.
- Elaborate treatment of rare cases:
  - the rung-64/rung-48 clause (02:1263-1271);
  - the `against`/`for` drill bookkeeping (02:1245-1257);
  - five deferral causes plus per-scan excludes;
  - the check-fails overcharge bound (02:781-786).
- Central behaviour left vague:
  - the ranking constants are not given (finding 7);
  - allowance scaling is not given (finding 5);
  - phrase-loop usefulness is not given (finding 8);
  - `learner_frontier` has no rule (finding 9).

f. Boundaries.
- Mostly kept. The scorer boundary holds: only the developer tool calls scorers (02:191-193), and `part_fault_max` and `lookover_max_ms` are quoted from 03.
- Lesson-engine leakage:
  - The 4.10 table "What each kind of node gets inside an item" (02:923-932) specifies presentation: "Shown, highlighted ... traced once in stroke order, marked 'shape only'". 02:55 assigns presentation to 07 and 02:1941-1942 lists it as settled by 07.
  - 4.11 and 4.12 describe file 07's behaviour: "File 07 asks all of a loop's checks before the loop teaches anything ... confirms nothing about a word until the last check of it is answered" (02:1080-1082), and "File 07 varies the question" (02:1222-1224).
  - 02:1166-1171 prescribes `against`/`for` prompt fields for 07.

g. Can I state it from the text alone?
- (i) Proved and known. Yes.
  - Proved: the product of `guess_chance` over correct first tries since the last wrong one is under 0.01. Unscored tries and `diagnosis` follow-ups change nothing, and cold-check repeats count once. A word's `speak` and `read_aloud` also need `listen` and `read` proved. A pattern also needs two own-phrase IDs in the run.
  - Known: proved with a run that spans two sessions, earned once and kept.
  - Blocker: only the unwritten first-loop `prior` and the unreferenced `lapses` and `known_at`. The standings themselves are clear.
- (ii) `learner_review_next`. Partly.
  - Section 1 holds due skills by lowest adjusted memory, with unasked and unproved skills sharing one slot in three. After that, sections 2-4 rotate: mix-ups, speed and ahead.
  - Ladder checks come first within section 4 (02:1259-1271), and a new profile gets only the ladder.
  - Blockers: how unasked and unproved interleave (finding 4), the context preference order (finding 11), and the "unproved" fallback only as a last resort.
- (iii) Loop contents. Partly.
  - Carried items first (at most five), then candidates ranked by usefulness divided by 1 plus cost. A building-block loop takes the best word and adds the one-character word of each brought character if the allowance lasts, then sharers, up to five. A phrase loop takes one eligible pattern, up to five phrases, at most `phrase_new_words` new words, and refreshers where needed.
  - Blockers: the ranking constants (finding 7), "fit the allowance" (finding 8), phrase-loop usefulness (finding 8), and kind selection (finding 8).

Overall judgement: **strained**, not "needs consolidation".
- The core model (proof arithmetic, evidence rules, replay, lifecycle) is internally coherent, and every number I recomputed is right.
- The strain is concentrated in sections 4.10 and 4.12 and in four unreferenced interfaces:
  - 4.5's concept-by-proof passage is badly spliced.
  - The same rules are restated five to eight times with no single owner.
  - Terse patch fragments replaced explanatory prose where the implementer most needed the detail.
  - Several central quantities (the `prior` start, the ranking constants, pressure scaling and the frontier) are unspecified.
- One clean-up pass would fix this. It should consolidate the restated rules, expand the terse passages in 4.12 and 4.10, and add the missing parameter rows and defaults.

PART 3, NOT VERIFIED
- I did not read 02 section 10, or the change logs of the others, as instructed.
- I confirmed only by grep that 01 has every call named in 3.3 (all present) and that `phrases_for` is as 01 describes it. I did not check 01's statement of "thin", `host` gap or readiness beyond the passages cited.
- I did not check file 07 for the reason-code list, `start_pace` values (only that a "Starting pace" paragraph exists at 07:650), the claimed exercise catalogue entries beyond the table rows I saw, the 07 side of the 02-07 seam, or the speech-chance wording in 07 and 06. A quick grep for "one quarter" found nothing in 06 or 07, so the cross-file agreement on the quarter and half factors is unconfirmed.
- I did not verify FSRS crate facts, crate versions (`rusqlite` 0.43, `rusqlite_migration` 2.9) or the "34-parameter form" claims in section 5. They rest on the file's own evidence column.
- I did not run a line-by-line check of file 03's `part_fault_max` semantics beyond its value (0.3) and its use for `lookover_max_ms` (1000 ms).
- I did not check whether 07 closes a loop before the next answer (finding 13).
- I did not verify whether 07 uses `keys` as a device for assemble answers (a small gap against 00:363).

---

### Appendix C. Seam of 02 and 07: review, proof, deferrals

REPORT: 02 / 07 seam check (evidence, standings, review stream, deferrals, spelling, speech, flags). Read-only. I never opened 01-07-consistency-check.md or archived-checks/. Everything below was checked against both passages in the text.

I read all of 02 sections 2 to 8 and all of 07 sections 2 and 3, 4.4 to 4.15, 4.17 to 4.18, 4.22 to 4.24, and sections 6, 8 and 9. I read 00 sections 4 to 6. I opened 04 and 06 only by grep.

COMMAND TABLE (compressed). Only differences are listed. A command not mentioned agrees on both sides.
- `learner_propose()`: 02:145 returns a loop, a review batch, "a reason code", and one suggestion. 07:218 builds the offer from it, but 07 also adds a spelling offer that 02 knows nothing of (F3). Batch size, the reason-code values, and what happens when the suggested activity turns out to be unplayable are undefined (F2, F3, F11).
- `learner_review_next(n, exclude?)`: 07 calls it at 07:1596, 07:1637 and 07:1659. The shapes of "ordered prompt contexts" and of an `exclude` entry are not defined (F6). `edge` offers sit awkwardly in batches (F13).
- `learner_defer(node, skill, until, context?)`: it has no purpose parameter, but 02:1233 needs one (F4).
- `learner_undefer(until)`: the two files agree. 07's own list of "new" commands omits it (F15).
- `learner_set_askable(skills)`: the two files agree. 07:1534-1541 is the only complete statement of when it is called.
- `learner_record_attempt`: the follow-up it returns has no shape (F7). The `edge` search cannot be recovered from the attempts it stores (F5).
- `learner_confusables(node, skill, n)`: the return conflicts with how 07 uses it for sound tiles (F10).
- `learner_mark_spelled(words)`, `learner_flag(node, asset)`, `learner_exercises_seen()`: the two files agree.
- `learner_unsettled()`: the trigger and the return shape are undefined (F9).
- `learner_cold_check`: 07 calls it only for a node opened from the map (07:1672). Cold checks of a sound have no 07 design (F8).
- `learner_unscored`, `learner_record_rescore`, `learner_attempt`: file 06 calls them, not 07, which is correct (06:336-338). 02 never mentions it, but 07 never calls them either.

PART 1, FINDINGS

1. Severity A. A mix-up on a built character cannot be recognised as drilled, so the pair stays live.
   - 02:1249-1250: "File 07 names the partner in such a question's prompt, as `against`, and that is how a drill is known from the record."
   - 02:1252-1253: "A contrast put through a character that contains the piece names the piece as well, as `for`."
   - 07:911-912: "A `build` or a `spell` asked after file 04 has shown two things side by side names its partner as `against`".
   - 07:136: "`for` ... put through a whole that contains the node".
   - 04:90: the scorer's `mixups` are "the piece expected and the piece given".
   - A follow-up `build` has `node_id` = the whole character. Only `against` is set (one piece). `for` is not set, because 07:136 limits it to "a check, or the drill of a mix-up" put through a whole.
   - The pair is two pieces, so 02 cannot match it from the record. Nor can replay, because the follow-up's link to its pair is stored nowhere.
   - Which piece `against` names (expected or given) is also not stated.
   - 02:1256-1257 says an unrecognised drill means the pair is "offered for ever".

2. Severity B. The opening screen cannot draw as many owed squares as its source can supply.
   - 07:1562-1563: "Draw one confidence square for each owed item, up to `offer_squares`".
   - 07:2273-2274: `offer_squares` is 24 and `review_batch` is 10.
   - 02:145: `learner_propose()` takes no `n` and returns "a review batch".
   - No count of owed items is returned, and the batch cannot hold 24.

3. Severity B. The suggestion is made in 02 before 07's playability scan, and 07 has no rule for fixing it afterwards. The spelling offer is outside the suggestion altogether.
   - 02:1128-1135: review is suggested on `due_suggest` or `prove_suggest`, "If only one activity is available, suggest it even if its review consists entirely of extra practice".
   - 07:1565-1567: "Check the review batch for a playable context and fetch again ... before treating the right half as empty."
   - 07:1573-1576: the spelling offer is a "third offer" added by 07 from `spell_next` or `spell_askable`.
   - 07:19: "Return starts the one suggested."
   - If 02 suggests review and every context proves unplayable, no suggestion remains, and 07 does not say what Return does.
   - If spelling is the only available offer, nobody says what Return does.
   - "Reason code" has values only for `all_met` and `waiting`.

4. Severity B. A deferral cannot be scoped to one purpose, though 02 needs that.
   - 02:1233-1235: a context "whose declared guess chance is 1 cannot advance proof. The lesson engine rejects it for an `unproved` offer".
   - 02:157: `learner_defer(node, skill, until, context?)` has no purpose argument.
   - 07:793-795: "defer that context until `content` changes".
   - The deferral also removes the context from `due`, `unasked` and `speed` offers, where chance 1 does no harm.
   - 07's cause table (07:800-806) has no row for this cause.

5. Severity B. Nothing marks which `cold` attempts belong to an edge search, yet `edge` is derived state.
   - 02:125 lists `edge` among derived tables. 02:1349: "All derived state is a deterministic function of the lasting record".
   - 07:672: `cold` covers "An opening check, a check of a side marked `check`, and a check ahead in review".
   - 02:1259-1271 describes the search and "checks used".
   - The attempt record carries no search marker or rung, and `for` is set only for checks put through a whole. Replay must guess which `cold` attempts were ladder rungs.

6. Severity B. The "prompt context" type is used in three commands and never given a shape.
   - 02:147: "its ordered prompt contexts".
   - 02:1168-1172: "names the phrase ID, target word ID and word ordinal ... zero-based index in the word's ordered characters".
   - 02:1183-1185: `exclude` is "(node, skill, context)".
   - 02:157: `learner_defer(... context?)`.
   - 07:131 defines `phrase_target` as `word`, `ord` and `char_index`, a record 02 never names.
   - 07:1323-1324 says "its item ordinal".
   - 00:442 gives only prose.
   - An implementer must invent the context object, the `exclude` entry, and a rule for matching a context to a stored `phrase_target`. It is also unstated whether `ord` is zero-based.

7. Severity B. The follow-up returned by `learner_record_attempt` has no shape.
   - 02:149: "a follow-up if one is warranted". 02:1293-1302 is a prose table.
   - 07:899-909 maps the same cases to steps.
   - Not given: the kind enumeration, the nodes carried (weak part, neighbour, simpler phrase, new word), and who chooses the neighbour.
   - 02 has 8 rows and 07 has 7. The merge of 02's rows 6 and 7 is implicit.

8. Severity B. A `listen` failure on a word cannot produce a weak syllable.
   - 02:1297: "A word, `listen` or `speak`, with one weak syllable".
   - 07:905: "after a listening failure, `sound_pick` between the two".
   - 07:158-162: `lesson.pick` detail holds only `field.target` and the chosen place's `node`. Nothing is syllable-level.
   - A `hear_pick` failure yields a specific wrong item (02 row 4), not a weak syllable (row 3).
   - Neither file says which row applies, or how a syllable is identified for listening.

9. Severity B. The trigger for "the loop is small because much is unsettled" is undefined.
   - 02:173: `learner_unsettled()` "What is still unsettled, for the program to show when a loop is small."
   - 02:798-799: "`learner_unsettled` says why."
   - 07:1570-1572: "When the loop on offer is small because much is unsettled (file 02), the right half also shows those unsettled items".
   - There is no threshold and no flag from propose.
   - The return shape is unstated. 02:433 defines unsettled for nodes, while 07 draws "items".

10. Severity B. An ahead cold check of an `inferred` sound has no 07 design.
    - 02:1149-1152: section 4 holds "cold checks ... of `inferred` items that a question can reach".
    - 02:646-648 and 02:1725 show sounds reaching `inferred`.
    - 07:720-725 defines cold fields only as pictures of unmet concepts.
    - 07:546 declares `tone_pick` chance from "the number of tones the learner has met".
    - 07:1648: `ahead` is "A cold check".
    - For a sound there is no stated field, chance, `confirm`, or tone rule. A pattern or word cold check is covered; a sound's is not.

11. Severity B. A new primary meaning on a met word has no teaching script in 07, and 07's field rule would block the question meanwhile.
    - 02:838-840: "A build can promote a different sense. A loop presents the new meaning and charges it once, using the current picture as the word's cue."
    - 02:485-486: "The picture is the one actually used."
    - 07:683: "Every picture is of a concept the learner has met."
    - 07:509: `hear_pick` shows "The word's clip" and asks for "Its picture".
    - 07:1059-1063 describes a word "presented again" as steps 1 and 7, but only for refreshers and recaps.
    - After a reorder, review questions use an unmet concept's picture and violate 07:683. The same question is also unavailable until a loop presents the new meaning, and 07 defines no such presentation.

12. Severity B. Which try's wrong choice feeds the `mixup` table is unspecified.
    - 02:1304: "A specific wrong answer also adds to the `mixup` table".
    - 02:232-234: tries two and three "change nothing in memory".
    - 07:158-162: each try is scored with a detail naming the node chosen.
    - Up to three different wrong pictures can occur in one question (07:827).
    - The follow-up fires "When a first try is wrong" (02:1290), but the pair rule does not say first-try-only.

13. Severity B. `edge` checks arrive in review batches, but the one-at-a-time rule is stated only for the opening run.
    - 02:1261-1262: "Each check depends on the answer before it, so file 07 asks for one at a time."
    - 07:1596: `learner_review_next(1)` is used for checks.
    - 07:1649: "`edge` | An opening check, as in 4.12".
    - 07:1637: review is "in batches of `review_batch`".
    - A batch of 10 fetched before answering can hold stale ladder state. Nothing says to re-fetch after each `edge` offer in an ordinary review run.
    - 02:1044-1045 says a deferred rung is "passed over". 02:1185-1186 says an excluded check "leaves the search in place". 07 does both for one event.

14. Severity B. The mapping from `learner_confusables` to tiles and pictures is not defined.
    - 02:160: confusables are "Items ... then the graph's lookalikes and close sounds, and then ... other met items of the same kind that are not firm".
    - 07:751-753: tiles are "the sound itself, and the sounds close to it ... those they have mixed up with it first (`learner_confusables`), then file 01's `close_sounds`".
    - 02's tail of "other met items not firm" is not close sounds, which 07 does not want.
    - Items are nodes, but a field needs concepts and pictures. A lookalike character may have no picture.
    - Which tier applies to which skill is unstated.

15. Severity C. File 07 section 9 and its command list are stale.
    - 07:2934: "a deferral lasts until something more is met". Section 4.5 and 02:1176-1181 have five causes (07:800-806).
    - 07:324-327 and 07:2907 name five commands as added for 07. That omits `learner_undefer`, `learner_finish_recap` and `learner_mark_spelled`, which 02:154, 02:158 and 02:165 define and 07 calls (07:305-312).

16. Severity C. 07 weakens 02's phrase rule.
    - 07:1159-1160: "A phrase that needs such a word waits until it is proved (file 02)."
    - 02:960-961: every word other than the new thing must be "firm for reading".
    - Proved is not firm (02:384-386).

17. Severity C. Concept "met" is read through a command defined for words and other nodes.
    - 07:690-691: concepts "kept only where `learner_confidence_map` reports them met".
    - 00:163: concept nodes have no tracked skills, so their confidence is a roll-up.
    - 02:170: the map gives "One value per node for a view".
    - 02:471: a concept is met by an `introduced` event or a proof.
    - No 02 sentence says the map or `learner_confidence` returns a concept's met state.

18. Severity C. The boundary marker has an unclear scope.
    - 07:1663-1667: "Mark this transition once per review run. A run that starts with extra practice goes straight to its first question."
    - A run that starts as extra practice can later reach owed work. The fallback offers (02:1220-1227) flip between `owed: false` and `owed: true` as first tries accumulate.
    - It is unstated whether a later owed-then-extra transition pauses.

19. Severity C. 02 contradicts itself on speech gate takes.
    - 02:266: unscored rows including `speech.gate` are "kept for later scoring".
    - 02:168: "A take marked `speech.gate` has already been settled", so `learner_unscored` skips it.

20. Severity C. 00 is stale on build guess chances.
    - 00:302: "Handwriting and building have a guess chance near zero."
    - 07:549 and 07:614: a character built against its diagram's usual order is "1 in 64", which needs 2 answers.

21. Severity C. 02 offers neutral-tone `listen` that 07 cannot play.
    - 02:1273-1276: with one carrier met, a neutral sound is in the stream.
    - 07:586-588: `sound_pick` is evidence only with two carriers.
    - 07:1651-1653: otherwise it is deferred.
    - The offer is returned and deferred every scan. This is untidy, not wrong.

SCENARIO OUTCOMES (command by command)
- After the first loop: `lesson_offer` calls `learner_propose`, which returns a loop plus review. Review holds only below-gap proof fallback or speed items, so the suggestion is the loop. Walk is consistent apart from F2 and F3.
- After two more loops: review is suggested if 20 skills are waiting and can be asked, and is consistent.
- Pattern with two phrases: 02:1874-1879 assumes "a field of two". 07:738-741 would add the other ready phrase as a third strip, giving chance 1/3 and 5 answers. The two files agree only if the contrast partner is absent. There is no dead end.
- Review with due, unproved, mix-up and an unplayable first batch: due items come first and a mix-up appears only once nothing is owed (02:1154). The first-batch case works through defer plus `exclude`, but see F2, F4, F6 and F13.
- Small build, twelve unproved skills: this works. 02:1871-1873 and 07:2701-2702 agree on `owed: false`, the outline square, and "Go on" starting directly.
- Wrong picture, follow-up, later drill: the files agree for choices (follow-up counts as drill 1, review as drill 2). They break for built pieces (F1).
- Speech unavailable for some utterance kinds: the files agree. The loop gets a `say_free` practice step. Review omits the context (07:1892-1893). `speech` deferrals clear through `learner_undefer`. A caveat is that "turn off spoken assessment in the offers" (07:2428) is only decoded by 07:1534-1541.
- First spelling lesson, left just after the last spelling is displayed: 07:1722-1725 and 07:2861-2870 agree with 02:165 on one event per word and a question-only next lesson. Only the conditions in file 04 were not verified.
- Rebuild reordering meanings, then replay: 02 handles replay (`replaced_by`, "picture actually used"). 07 has the gap in F11.

PART 2, DRIFT

a. Division of labour. It is clean for proof arithmetic and follow-up semantics, and not clean for availability. "Can this be asked" is split across five places:
   - 02's `learner_set_askable` and defer memory;
   - 02's suggestion rule (02:1128-1135);
   - 07's per-prompt checks (07:776-795);
   - 07's re-fetch scan (07:1658-1662);
   - 07's opening-screen playability test (07:1565-1567).
   Neither file states the complete rule. Other splits:
   - 02 states 07 behaviour, for example "File 07 varies the question: other wrong pictures..." (02:1223-1225), and "File 07 tries the candidates in that order" (02:985).
   - 07 holds 02 logic, for example the written-skill rule (07:1645) and phrase-word rules (07:1159).
   - The spelling offer is decided in 07 outside propose.

b. State once.
   - Proof arithmetic appears in 00:286-313, 02:354-366 and 07:596-614. 00 should own the rule, 07 only declares chances.
   - The stroke-order eligibility rule appears at 02:1198-1203, 07:787-788, 07:1161-1163 and 07:1645. It should live only in 02.
   - "What a standing claims" appears in 00, 02:394-404 and 07:568-575. It should live in 00.
   - Deferral causes and expiry are split between 02:1176-1181 and 07:800-806. 02 should own one table.

c. Interface. It is nameable but has grown. The shapes an implementer must invent are:
   1. the prompt context object;
   2. the `exclude` entry;
   3. the follow-up object;
   4. the suggestion value and the reason codes;
   5. `learner_unsettled`;
   6. the owed-item count for the opening screen;
   7. the `for` and `against` rules for built pairs;
   8. the `learner_confusables` item and tier rules;
   9. a concept's met state;
   10. what `learner_set_askable` takes (skills or exercise kinds);
   11. whether `ord` is zero-based.

d. Patch chains.
   - Deferral chain.
     - The chain: skill-level askable, then per-context `learner_defer` with five causes, then pair-wide defer, then `exclude` "for this scan", then "start with an empty `exclude` on the next scan", then acceptance 02:1869-1870 (clear a deferral while its context is in `exclude`).
     - What each link patched: `exclude` patches mid-scan expiry of a deferral, and the empty-`exclude` rule patches `exclude` itself.
     - A simpler rule would work. 07 already holds the rejected set and passes it every call. Drop `learner_defer`/`learner_undefer` and 02's expiry table, and have 07 keep a session set of unplayable contexts keyed by cause, passed as `exclude`.
   - Waiting-for-proof chain.
     - The chain: a count-based rule, then the `unproved` stream, then exclusion from unsettled, then the `owed: false` fallback with `repeat_gap`, then field variation in 07:703-707, then rejecting chance-1 contexts, then the two-phrase restriction, then the "spoken skill is not asked again" exception.
     - Seven patches stack on one rule. Both files already name the simpler alternative: "ask until proved inside the loop" (02:1641, 07:2457).
   - Boundary chain.
     - The chain: `owed` flag, then fallback `owed: false`, then pause at the boundary, then "run that starts with extra practice goes straight", then the single outline square, then propose counting extra practice.
     - A simpler rule would be one "extra practice" flag on the batch.

e. Voice shifts.
   - Terse imperative fragments sit beside the explanatory prose at 02:1128-1135 ("Otherwise suggest the loop..."), 02:1168-1186, 02:1228-1235, and 07:216-221, 07:776-795, 07:1637-1667, 07:1884-1893.
   - Information was lost. "Preference order" and "standing" are never defined (02:1168). "Scan" is used as a term but never defined (07:1658-1662). The rationale for `exclude` is gone. "Item ordinal" (07:1323) replaces the earlier `ord`.
   - These are the passages where the seam findings above cluster.

JUDGEMENT: STRAINED, with the capability, deferral and review-scan area needing consolidation. The core evidence design is sound: proved, known and firm, follow-up semantics, and the spoken-skill rules agree on both sides. The review-stream seam has drifted: availability logic is spread over two files and several mechanisms, and its interface shapes are described only in passing.

PART 3: NOT VERIFIED
- I did not read 07 sections 4.1 to 4.3, 4.16, 4.19 to 4.21, or the lines 1370-1500 of section 4.11. I read 07 4.11 only from line 1500, because the recap and resuming seam belongs to another reviewer.
- I did not verify file 04's spell conditions, `spell_next`/`spell_askable` details, or whether 04 supplies the missing `for`/`against` data for F1. I grepped 04 and found no `against`.
- I did not read file 06 beyond grep hits on `learner_unscored`, `learner_record_rescore` and `learner_attempt`.
- I did not read 00 sections 7 to 14. I did not read file 01's `phrases_for`, `contrasts` or `hint` behaviour, so the "field of two strips" figure rests on 07's own text.
- F8 and F10 are inferences from absence. I searched both files for any rule and found none, but did not read 03 to 06 to rule out a rule held elsewhere.

---

### Appendix D. Seam of 02 and 07: loops, leaving, coming back

SEAM REVIEW, FILES 02 AND 07, LOOPS. Read-only, independent of earlier checks. Change logs not used.

Method note: I read 02 sections 2, 3, 4.2, 4.4, 4.5, 4.9 to 4.17, 4.19, 4.20, 6, 7, 8 and the carried-forward part of 9. I read 07 sections 2, 3, 4.4 to 4.12 (plus 4.13 start, 4.15, 4.22, 4.23, 4.24), 6, 7, 8 and 9. I read the 00 context table. "02:n" means file 02 line n, "07:n" means file 07 line n.

Overall: the two files agree on most numbers, the first-loop arithmetic and the recap table. The 26 questions of the 女/好 loop add up (16 choices, 6 spoken, 3 written, 1 built). 女 is asked by ear four times with the closing question, and 好 three times. The guess_left figures check out. The weak points are capabilities that are switched off, session and clock rules stated in three places, and shapes that are returned but never defined.

COMMAND TABLE (loop-related learner_* commands)
- learner_propose(). 02:145 returns "The available loop and review batch ... Each has a reason code", one suggestion, and loop absent with all_met or waiting. 07 calls it only through lesson_offer (07:218). Its payload shape is never given, and 07 reads only all_met and waiting from the reasons (finding 2).
- learner_request_loop(kind?, asked_by?). 02:146 gives the items, what each brings, side marks, keep nodes with skills, phrases, grammar occurrences, refreshers, carried items and cost. 02:74 says it writes the loop row. 07:1128 and 07:1264 describe the return but never name the parameters. asked_by is mentioned only as "told whether the learner took the suggestion" (07:2656). kind is never passed. The return carries no loop ID (finding 2).
- learner_loop(loop?). The two files agree. 02 does not return the session or the content version (finding 6).
- learner_mark_introduced(loop, nodes). The two files agree. How the stroke-order-traced flag is attached to each node has no shape (see 2c).
- learner_mark_recap(loop, items) and learner_finish_recap(loop, recap, skipped, allow_new). The two files agree. 07 section 3.3 and section 9 are stale (finding 21).
- learner_end_loop(loop, completed, left_out). The two files agree. 07 calls it at 07:1251, at 07:1456, and (by implication) from lesson_offer.
- learner_record_attempt(attempt, parts). 07 uses the follow-up (07:839) and the before and after confidence (07:2003). Both are in 02:149.
- learner_cold_check(node, skill?). 07 calls it only for a node opened from the map (07:1672). In-loop checks never use it (finding 16).
- learner_exercises_seen(), learner_set_askable(skills), learner_defer and learner_undefer. These are used consistently. 02 takes the positive set of askable skills. 07 speaks in exclusions (07:1536). Capability coverage has gaps (finding 1).
- learner_review_next, learner_confusables, learner_confidence, learner_confidence_map, learner_unsettled and learner_mark_spelled are used. learner_confidence_map has a gap (finding 15).
- 02 defines but 07 never calls, on loop subjects: the kind? parameter and the propose reason codes. learner_rollup and learner_frontier belong to file 08.
- 07 calls nothing that 02 does not define.

PART 1, FINDINGS

1. (A) A loop is offered that cannot be run when captures cannot be saved or no sound can play.
- 02:865-868: "In a build that cannot yet trace, or while traces cannot be saved, such a word is no candidate." This covers only a word whose sole remaining lack is stroke order. A word with new characters is still a candidate.
- 02:1437-1438: "exercises that need a capture pause until it works".
- 07:2431: "Written and spoken questions are left out until captures can be saved again".
- 07:1029: "Every new character and part is given its stroke order before anything asks for it."
- Nothing says what the introduction's `trace`, `guided` and `repeat` steps do when captures fail. They could pause, be skipped, or be recorded as traced. The step never moves on by itself (07:926).
- No sound: 07:1534-1541 lists exclusions for speech and for captures only. 07:2423 says "Questions that need a clip cannot be played and are deferred". Introductions (`meet`, `sound`) need clips. 02:1047-1048 handles "no sound can be played" only for the ladder search.
- Result: `waiting` models only the stroke-order case, so the learner can be offered a loop that cannot finish. I inferred this from absence on both sides.

2. (B) `learner_propose` and `learner_request_loop` have no defined payload, no loop ID, and no stated relation to each other.
- 07:1558-1559: "one picture for each word it would teach, a pattern as the strip of its first phrase, a grammar word as the later mark". The offer is built from `learner_propose` (07:218).
- 02:145 lists only "The available loop and review batch ... reason code". 02:74 says the loop row is "Written when the loop starts".
- 02:146 returns no loop ID, yet every other loop command takes `loop`.
- Nothing says whether request_loop reproduces what propose previewed, or whether previewing makes a row.

3. (B) The same stroke-order decision is made from two sources, and 07 ignores the `keep` skill.
- 02:146 returns "the `keep` nodes and the skills through which they were shown".
- 02:939-941: "A character or part shown through `read`, `read_aloud` or `assemble` has been recognised and never written. It gets its stroke order, traced, when the item's writing side is `teach`."
- 07:956-960 decides from the live flag instead: "Where file 02 reports that its stroke order has never been introduced ... `learner_confidence` says which characters those are".
- 07:1009 uses `keep` only to light a piece in place. The returned skill is never read.
- 02:512-517 already has the flag, so the `keep` skill is redundant for this decision. The plan and the live state can also disagree after a restart.

4. (B) 02 allows a side that is neither `teach` nor `check`, and 07 has no script for it.
- 02:860-862: "A candidate may cost nothing when only a side or skill remains to teach. Introduce that side and retain the sides already taught or proved."
- 02:838-840 adds a met word whose newly pictured primary concept is unmet: "A loop presents the new meaning and charges it once".
- 07:1129 knows only "to teach and which to check first". The step table in 07:933-941 has no rule for a retained side or for presenting a new meaning of an already met word (grep for "new meaning" and "promote" finds nothing).
- It is also unclear whether a loop for such an item runs steps 1 to 7.

5. (B) Closing a left loop because the content or app changed has no stated mechanism.
- 07:1461-1463: "File 02 also starts a new session when the content or the program has changed, so a loop that was left is closed as unfinished then too, however short the time".
- But `lesson_offer` closes only "a loop older than `session_gap`" (07:218), and the 4.11 table (07:1452-1456) tests only time.
- `learner_loop` is described (02:155) without session or content version.
- 02:88-89 says "a loop, which file 07 resumes only within `session_gap`, never runs across two sessions", which is incomplete without the content rule. 02:1612 ("Within `session_gap` file 07 resumes it. After that it is closed.") omits the content rule too.
- 02:85-87 also says a row of an open loop stays in the loop's session, while a content change starts a new session. Only 07's extra closing rule resolves that.

6. (B) The clock and session rules are told three ways, and the sets of rows that count differ.
- 02:79-85 counts "an attempt, or an event of their own choosing" and excludes rows "the program writes by itself". 02:76 calls events "the learner's choices and the program's teaching acts", and `introduced`, `recap`, `recap_ended` and `loop_ended` are never classified.
- 07:1443 says "There is one clock for it" (last key or touch). After a crash that clock is "the last thing the loop recorded" (07:1445-1448), which would include `introduced` and `recap` rows.
- 02:1882-1884: "A lid closed for 40 minutes in the middle of a loop: the next answer starts a new session". 07 never lets a loop answer follow a 40-minute gap. It closes the loop, so the sentence only works through 07's closing rule.
- 07:1487-1492 adds a third statement, that a self-pause is "already `recap_after` old".

7. (B) The first loop after the opening checks has no stated call or `asked_by`.
- 07:1593-1595: "the run goes straight on into the first loop without returning to this screen".
- 07:2656 says request_loop "is told whether the learner took the suggestion". 02:1903 sets `learner` only for a loop chosen against the suggestion.
- It is not stated which command starts this loop, or what `asked_by` is when the learner chose the checks and the program chained the loop.

8. (B) 02's `kind?` and the reason on the fallback loop are dead on the 07 side.
- 02:146: "the other kind is returned with a reason if it is available". 02:1607 and 02:1821-1822 test this.
- 07:219: `lesson_start` takes `loop`, `review`, `checks`, `spelling` or a free check, with no kind. 07:1264 and 07:1128 never pass or show one.
- Who picks the phrase or block kind is only 02:1005 ("whichever kind offers more usefulness per unit of cost").

9. (B) Is a grammar word's `read_aloud` practised or asked?
- 02:932: "Its `read_aloud` is practised and its character is traced." In the same cell, "That checks nothing about the word" is said of the neutral-tone frame repeat. 02:1092-1094 adds "without the microphone its first check comes inside a phrase".
- 07:1145: "`see_say` once, where it can be said alone."
- 07:1054-1057: "The word itself is read aloud, `see_say`, where it can be said alone."
- 07:2619-2620: "asked nothing in its loop but the `echo`" for the one that cannot be said alone.
- Under 07 the word gets a graded first try with a `speech.say` scorer. Under a plain reading of 02 it gets practice. This changes `unasked`, proof, and the `read_aloud` route to firm (02:962-963).

10. (B) "Target word" in the phrase loop is undefined, and selected phrases need not cover every grammar word.
- 02:982-988: "The plan records each target word's occurrences among the loop's selected phrases".
- 07:1297: "each planned grammar word with a playable occurrence".
- 07:1328-1331: "A word with no usable occurrence stays unasked for a later loop or review".
- Neither file says the planner must choose phrases that cover both grammar words of a two-word pattern.
- Neither says whether a grammar word already asked in an earlier loop is planned again.
- It does not strand the learner: the unasked skill is owed in review via any ready phrase (02:1205-1208).

11. (B) Carried words in a phrase loop, and the five-item cap there.
- 02:872-873: "The next loop, of either kind, holds the carried items ahead of its own".
- 07:1337-1338 covers only "A carried pattern ... inside a building-block loop".
- 07:1500: "The item's other questions take their turn".
- 07:1264-1266 ("It teaches no writing") and 07:1314 ("A new word's writing is not asked here") conflict with a carried word's remaining `write` or `build` questions.
- Five items in 02:877-878 is not defined for a phrase loop (a pattern, up to three new words, plus carried items).

12. (B) A recap that has nothing to ask.
- 07:2538-2540: killed after the closing question was answered, "the loop goes to its end".
- 07:1455: any return after more than `recap_after` and up to `session_gap` is "**with a recap**".
- 07:1498-1499 drops items with no question left, but the empty recap is not covered. The same case arises when a loop is left before anything is introduced.
- Neither file says whether `learner_mark_recap` with no items, or `learner_finish_recap`, is written.

13. (B) "Left out" is final in step 4 but provisional elsewhere.
- 07:1505-1507: "Items not yet introduced are left out, named in `left_out`, and go back to the queue."
- 07:1479-1481: a loop that took on nothing new, on a later good recap, "goes on to its remaining items".
- 07:2671-2673 tests the same.
- `left_out` exists only as a parameter of `learner_end_loop` (02:152), so step 4 must mean "held back until the loop ends".
- 02 `recap_ended` carries only `allow_new` (02:102, 02:154).

14. (B) `learner_confidence_map` is relied on for "met" and 02 does not return it.
- 07:690-691: concepts "kept only where `learner_confidence_map` reports them met".
- 02:170: "One value per node for a view ... with the same mark on a node whose value rests on inference alone." There is no met status, and it is not said whether concept nodes are covered. `learner_confidence` (02:169) does return met.

15. (B) The `prompt.for` field does not match in-loop checks.
- 07:136: "put through a whole that contains the node ... The lesson engine reads it back when it works out where a loop stands, to tell which planned check an attempt answered."
- Items are words or patterns only (02:803-804), and a word is asked directly. `for` is therefore null for any in-loop check.
- 07 never says what key matches an attempt to a planned turn. It implies context `cold`, node, skill, `recap`, `closing` and question ID, but never states it (07:2644 names only the context).

16. (B) The charge for `check` is per node and the marks are per side.
- 02:781-782: "A node marked `check` was charged half."
- 02:146 and 02:1066 mark sides. The 02:1086-1090 table has `listen` and `read` both covering the meaning.
- If the ear side is `check` and the sight side `teach`, the meaning's charge is not defined. Neither is the overrun (02:783-786) when the check cannot be played, which 07:1193-1194 treats as a teach.

17. (C) "Carried" is described more loosely in 07.
- 07:1456: "introduced and not fully asked".
- 02:844-846 and 02:1188-1194: a skill with no direct first try, askable now. An item whose skills were all asked once but are waiting for proof is carried by 07's words and not by 02's.

18. (C) "Next first try" versus "a first try".
- 02:1793-1795 (check): "has its next first try in that loop graded at most `good`".
- 02:290-293 caps every first try in a loop that has an `introduced` event for the item.
- It is also unstated that a resumed loop's post-break recap questions are capped, while the same questions in a carrying loop are not.

19. (C) The context `loop` is defined too narrowly.
- 07:670: "A question of a loop, about something the loop teaches or carries".
- 07:1346-1347: a loop with no new pattern asks about patterns "the learner has met".
- 07:1301 gives the phrase loop a closing question, while 07:1244-1249 gives the no-closing cases only for a block loop.

20. (C) The list of commands added for 07 is stale.
- 07:324-327 and 07:2907-2909 name five commands.
- It omits `learner_finish_recap`, `learner_undefer` and `learner_mark_spelled`, which are in 02:153-154, 158 and 165.
- Section 9 lists "the `recap` event" but not `recap_ended`.

21. (C) The numbers behind recap and idle are not kept together.
- 07:26 hard-codes "within half an hour" and 07:2272 sets `recap_after` at 5 minutes.
- 02:1483 `loop_idle` is also 5 minutes, for another purpose. 07:2285 lists `session_gap` as read from file 02 but not `loop_idle`.

22. (C) "Presented again" is described three ways.
- 07:1059-1061: "gets steps 1 and 7 only".
- 07:1503 adds a `watch` step for a missed written question.
- 02:989-990: "presenting those words again, as an introduction would".

23. (C) Rationale and history sit in the body.
- 07:1457: "file 02 now starts a new session only after such a gap".
- 07:735: "Files 00 and 02 spoke of matching ... They now speak of a field".
- 02:1075-1078: "The first design asked three times and counted one chance in 512".
- 02:1256-1257: "Before this rule a pair once recorded would have been offered for ever".

24. (C) The right-answers-to-prove table is restated in 07.
- 07:596-614 and 07:1154-1156 restate the guess-rule table that 02:354-356 and 02:1687-1695 own.
- 07:1152 itself says "Whether a skill is proved is file 02's to say."

PART 2, DRIFT

a. Division of labour. Mostly clean (02 decides, 07 stages), with these leaks.
- 02:923-932 holds a table of how each node kind is "introduced" (Heard and repeated, traced once, marked "shape only"). That is file 07's presentation, which 02:55 assigns to 07.
- 02:1080-1082 and 02:1264-1271 prescribe 07's ordering. 02:1271 says "File 07 relies on the order to hold back what was right".
- 02:1319-1320 says what 07 may ask in the turn after a miss.
- 07 restates 02's proof arithmetic (finding 24).
- Loop lifecycle is split across both. The clocks are in 02:79-89 and 07:1443-1492. The closing duty and the content rule are in 07. The data needed to apply them is in 02, and 02 does not expose it (findings 5 and 6). Neither side is complete.
- Recap threshold: 07 computes the share and 02 stores `allow_new` as given. That is a clean split but needs a one-line contract.

b. Rules stated twice in different words, which should be stated once.
- Carried items and their end: 02:844-846, 872-889, 1612; 07:1456, 1522-1532, 2434, 2665. State in 02 4.10 and cite.
- The in-loop check: 02:1062-1082 and 781-786; 07:961-971, 1173-1195, 2643-2650. State in 07 and keep only the marks in 02.
- Session and clock: 02:79-89; 07:1443-1463, 1487-1492; check items at 02:1799-1800 and 1882-1884. Name one owner and one clock.
- Waiting for proof: 02:388-392, 1210-1243; 07:1154-1160, 596-621.
- Grammar-word treatment: 02:932, 967-981; 07:1045-1057, 1297-1298.

c. Interface shapes an implementer must invent.
- The loop ID and the return of request_loop as an object.
- The `learner_propose` loop payload.
- Per-side marks, including the retained state.
- Keep entries (node and skill).
- The nodes argument of mark_introduced with the traced flag.
- The items argument of mark_recap and the skipped list.
- The grammar-occurrence structure.
- The refreshers entry.
- A carried entry "resolved against the build".
- The `learner_loop` return.
- The follow-up object returned by record_attempt.
- The `learner_exercises_seen` list.
- The `learner_set_askable` set.
- The attempt-to-planned-turn match key (finding 15).
- The reason codes.

d. Patch chains.
- Chain 1, sessions.
  - session_gap leads to "open loop's rows stay in its session" (02:85).
  - That leads to the key-or-touch clock (07:1443).
  - That leads to "already `recap_after` old" (07:1487).
  - That leads to "program rows neither start nor keep a session" (02:81-84).
  - That leads to "content change also splits the session" (02:87), which leads to a separate 07 closing rule (07:1461).
  - The aim is one invariant: a loop never spans two sessions. A simpler rule would let 07 open and close loops and make a session begin when a loop is requested or ended, with a single idle clock owned by one file.
- Chain 2, carried items.
  - Carry a left loop's items, but only once (02:882).
  - Re-carry if the carrying loop is also left.
  - Cap at five, the rest wait.
  - Skip an item if nothing can be asked.
  - Owe unasked skills in review "and nowhere else" (02:889).
  - Add a recap with a fail share to avoid a second teaching.
  - An untested assumption (07:2458) admits skills may stay unasked for a learner who never reviews.
  - A simpler rule would have review own every unasked skill, and use carry only to trigger the recap.
- Chain 3, cold check.
  - One cold check asked three times counted as 1 in 512 (02:1078).
  - It becomes asked once and counted as a sign.
  - It is then "presented briefly" and the loop proves it afterwards.
  - Confirms are held until the last check of a word (07:864).
  - The stream orders all checks of one word together (02:1266).
  - A first clause covers a failure that sends a search down (02:1267-1271).
  - 07:723-725 adds shared pictures dealt to new places.
  - Seven mechanisms exist to protect one fact: a pick on eight pictures proves little.
- Chain 4, `waiting`.
  - A stroke-order-only candidate exists only while writing can be taught.
  - That produces a `waiting` reason, an empty left half (07:1577-1580), and a first-call ordering of `learner_set_askable`.
  - It covers one case, not the general capability-off case (finding 1).

e. Voice shifts. Terse imperative fragments sit beside the explanatory prose.
- 07:1322-1331 ("Validate that the occurrence exists ... Skip a gap when ... Choose the first playable candidate"). It does not say who validates or what "compatible played syllables" means.
- 07:1470-1476 ("Keep the original verdicts ... recheck ... Skip ... Record ...").
- 07:2676-2678 ("Lose assessment ... Complete the recap").
- 02:1176-1186 (deferral rules).
- 02:1131-1133 ("Otherwise suggest the loop").
- The imperative passages carry the late patches. They lost the reason each exists, and in 07:1322-1331 they lost the definition of the operative terms.

Judgement: STRAINED. It is not broken. The first-loop arithmetic, recap table, contexts, late-score rule and orphan-capture rule agree. But loop lifecycle and capability-off handling now live in half-patches on both sides. Several returned items are described in passing, never given a shape (2c). I recommend consolidating before build: define the lifecycle (loop identity, clocks, closing, carried) in one place, and give every loop command a typed signature table.

PART 3, NOT READ OR VERIFIED
- I did not read 02 sections 4.3, 4.6 to 4.8 or 4.14 to 4.16 beyond loop mentions, nor section 5.
- I did not read 07 sections 4.1 to 4.3, 4.14, 4.16 to 4.21 or 5 in full.
- I did not open README or files 01 and 03 to 06. 00 was read only at the attempt record (lines 405-484) and by grep, not at its section 4 or 5.7. Claims about "file 00 section 4 or 5.7" are therefore as quoted in 02 and 07.
- Finding 1 rests on the absence of any rule in both files. It could not be checked against file 03 on whether a trace step needs a capture to proceed.
- I did not verify that `learner_record_attempt` returns the follow-up shape beyond the one-line description.
- I did not recompute the 07:1253-1260 timing estimates.
- Finding 10's "not stranded" claim relies on 02:1205-1208 and was not walked through every case.

---

### Appendix E. 07-lesson-engine, internal

REVIEW OF 07-lesson-engine.md, sections 1 to 9 (lines 1-2987), read in full. I checked the places where it leans on 00-contracts.md (sections 4, 5.3, 5.4, 5.6, 6, 12). I also looked at the command table of 02 (lines 135-165 and 1165-1190) to confirm that `learner_undefer` and `learner_finish_recap` exist.

PART 1, FINDINGS (most severe first)

1. [A] The guess-first script says "the characters need no introducing", but 4.7 says a met character can still need its stroke order introduced.
 - 1107-1108: "The introduction goes on from step 1 of 4.7: the sound with the picture, its sounds, the two together. The characters need no introducing."
 - 956-960: "A character the learner has met is not shown again, with one exception. Where file 02 reports that its stroke order has never been introduced, it gets step 6 when the item's writing is taught, whatever else is known of it."
 - 4.8 only requires characters that are "met" (1082). A character met in a phrase loop or by reading alone is met but untraced.
 - An implementer who follows 4.8 literally skips step 6 for a guessed word and then asks `write` on it. That breaks the invariant at 1161-1163 ("A written question is asked only when every character in it has had its stroke order introduced").

2. [A] Recap step 4 says items are left out and go back to the queue, but two other places say the same loop later goes on to introduce them.
 - 1505-1509: "If more than `recap_fail_share` ... the loop takes on nothing new. Items not yet introduced are left out, named in `left_out`, and go back to the queue."
 - 1479-1481: "A loop that took on nothing new after one break, and whose learner then answers a later recap well, goes on to its remaining items."
 - 2671-2673 (check 8.8) repeats the second statement.
 - The case table at 1518 ("The loop ends completed, with the third word in `left_out`") only works if `left_out` is computed at the end of the loop. Nothing says so.
 - If `left_out` is persisted at step 4, the later recovery cannot happen. It is also unclear whether the mechanism is `learner_finish_recap`'s `allow_new` (1475-1476) or `left_out`.

3. [B] The phrase-loop gap has two selection rules that can disagree, and two unclear counts.
 - 1297: "Once per word. Prefer a phrase other than the one shown in step 2 when available. Once the word's writing is firm, try `gap_build` once per buildable character ... Keep `gap_write` if writing can play and no build can."
 - 1327-1329: "File 02 gives the ordered candidates ... Choose the first playable candidate."
 - It is not said which rule governs.
 - It is also unclear whether `gap_build` replaces `gap_write` or adds to it. "Once per word" against "once per buildable character" gives no question count.

4. [B] A phrase loop for a pattern with two grammar words, one with no usable occurrence: the outcome is stated, but not the cause or the counts.
 - 1330-1331: "A word with no usable occurrence stays unasked for a later loop or review."
 - 2735-2737 (check 8.11): "A target that is absent or has no usable gap remains unasked."
 - The `learner_defer` cause table (800-806) has no cause for "no usable occurrence" or "ambiguous gap". `layout` covers only "cannot fit the current layout".
 - So it is unspecified whether `learner_defer` is called, with which cause, and what lifts it. Without a deferral, review would offer the word again on every scan.
 - The `see_say` row at 1298 also needs a "playable occurrence". Nothing says what the loop then asks or counts for that word.

5. [B] Contradiction about a pattern with only one strip.
 - 1348-1350: "A pattern for which no question can be played, because it has one phrase and no other strip can stand beside it, is still shown. Its skills stay unasked until a field can be made."
 - 2421: "Only one strip can be offered | `phrase_pick` is not asked. The phrase is still shown, and its gap is still asked."
 - "No question can be played" is false if the gap is asked. It is unclear whether "its skills" means all skills or only the pattern's listen and read.

6. [B] The `say` step is defined more narrowly than the rule that uses it, and the `echo` substitute has no step kind.
 - 271: "`say` | Something to say with nobody listening, while the microphone is not in use (4.15)". The same wording is at 536 and 2837.
 - 1881-1887: the rule applies when "A missing microphone, a stopped service or an unsupported utterance" leaves the clip playable, and the microphone may be in use.
 - 1888-1889: "Substitute a model-only practice step for an unsupported `echo` in a loop." No kind in the table at 265-285 is named for this, and it is not said whether it is `say`/`say_free`.
 - It is not said whether it counts as a turn, as `say` does at 1887.
 - Literal reading: with the microphone in use and the service down, no step kind exists.

7. [B] The turn-selection rule uses "waited longest", which is never defined, beside a different measure.
 - 1204-1206: "The question that has waited longest, ready or not ... Questions that have waited equally long are taken in the order given below for ready ones."
 - 1223: "Among ready questions the loop takes one from the item that was asked longest ago."
 - "Waited" is not defined: since introduction, since the last ask, or since a miss. It is not the same measure as "item asked longest ago".
 - This blocks stating the algorithm in a few lines (see 2g).

8. [B] The spelling lesson does not say where the `sounds` step sits, and a loss-on-leave gap follows.
 - 1687: "`spelling`, for each word". 1694: "`tones` ... before that word's own `spelling` step". 1699: "`sounds`, where a new spelling is one of file 04's traps".
 - It is not said whether `sounds` runs per word after its spelling, or once after all words.
 - 1722-1725: "A crash after it can leave the sound ready for a question-only lesson."
 - If the lesson is left after the last spelling is acknowledged and before the `sounds` or `spell` step, `learner_mark_spelled` has fired and the `sounds` step is never offered again. A question-only lesson skips it. No rule covers this loss.
 - 8.21 (2867-2870) tests only "before acknowledgement" and "after acknowledgement and before answering".

9. [B] The closing screen of a review run is not specified, and `lesson_summary()` has no return shape.
 - 1664-1665: "The closing screen shows an empty row of owed squares. 'Go on' enters extra practice and Escape leaves."
 - 4.17 (2023-2045) describes the closing screen only as loop items with written form, picture and three family squares.
 - 3.1 line 230 gives only "What the closing screen shows (4.17)".
 - For a review the content of the closing screen is guessed.

10. [B] The opening screen is not specified for the case where both halves are empty, and "suggested" and "selected" are not tied together.
 - 1577-1580: "With nothing left to teach the left half is empty ... With nothing that review could ask now, the right half is."
 - 1581: "There are no words on this screen."
 - Nothing says what the learner sees or can do when both halves are empty and there is no spelling offer. Section 6 line 2433 says only "Review goes on".
 - 19: "Return starts the one suggested." 1569: "'Go on' starts the selected offer."
 - It is not said that the selection starts on the suggestion.

11. [B] The motion rule in 4.20 contradicts motion described in the body.
 - 2177-2179: "Four things move by themselves: ... Nothing slides, bounces or grows."
 - 2189: "Only what answers the learner, or writes a stroke, moves."
 - 1007: "Its full character beside it, narrowing into the squeezed form"
 - 1841: "the ring turns slowly". 1848: "The ring closes to a full disc". 1976: "file 04's reveal brings the character together".
 - 4.7 and 4.15 also animate a pitch shape "as its clip plays" (1874) and pieces lighting in turn.
 - The reduced-motion rule (2180-2182) covers none of these.

12. [B] A building question uses the rows and the ring together although 4.1 forbids both in one step. The same statement is carried in section 9.
 - 351: "The stage is laid out in one of two ways, and never both in one step."
 - 1960-1975: building shows "the rows and then the ring"; `D` "divides a slot, and the rows return for that slot alone".
 - 2946 (section 9, File 04): "the palette stands on the ring and the arrangements in two rows with the prompt between them". This implies simultaneity, against 4.16's sequence.
 - 4.1 calls rows "a variant for one case", so it is a third layout.

13. [B] The shared example's 你 is "met" with a meaning, yet its sound is new.
 - 2350-2351: "你 and 好 are both met and both carry meanings, so the item opens with a guess."
 - 2355-2357: "Its first syllable is `sound:ni2`, which is new (file 01): its rising shape is drawn, and it is repeated."
 - 4.8 line 1094-1095 requires the characters to be met "through that character's word or as its hint". A met 你 word would mean ni2 is met.
 - 951-955 treats 你 as a character whose sound is unmet only as the case that brings 人.
 - The example does not say how 你 was met.

14. [B] The wrongly guessed picture must appear in the first question's field, but the ordered field recipe in 4.5 has no slot for it.
 - 1109-1110: "The item's first question comes at its usual distance, and its field holds the picture that was wrongly chosen." Check 8.14 (2774) restates it.
 - 685-691 lists the sources of wrong pictures. It does not include this one.
 - 1113-1114 says file 02 records no mix-up, so `learner_confusables` will not return it.
 - So the rule has no place in the order, and the field cap of eight is not addressed.

15. [B] The data and interface shapes an implementer needs are given only in passing.
 - 257-263: `lesson_step` "returns its ID, its kind, the item and node it concerns, what to draw ..." and `ahead`. There is no field list or schema for the central return value.
 - 135 says a `field` place holds "picture and concept, phrase ID, sound clip or pitch shape". The only example (110-117) shows a picture place, and the `pictures` array in the example is empty, so no entry shape is shown for strips, tiles, pitch shapes or `pictures`.
 - `lesson_key(step, action)` (223): the action names are not listed; 4.2 gives only labels.
 - `lesson_example(example)` (229): no identifiers are given. The 4.12 table has eight names in prose.
 - `lesson_shown(step, times)`, `lesson_start`'s `rect`, `lesson_offer`'s return and `lesson_more`'s return are described only in sentences.

16. [B] On an orderly leave, an unscored spoken answer consumes its turn; after a crash the question is asked again. The consequences are not stated.
 - 1395-1397: "An answer already given, whose score has not yet come back, is stored at once as unscored."
 - 1419-1420: "A committed unscored attempt still records its lesson turn."
 - 1436-1439: "A question that had no answer stored is asked afresh, under a new ID."
 - The killed-while-scoring case is covered, because the attempt is committed only after scoring (3.4). The orderly-leave case is not: whether the unscored try counts as a "first try" for the reask rule at 843-847, and what the learner sees on return (no `confirm`).

17. [C] Section 2.5 is stale. Line 207: "Every number below marked as a setting is a named starting value in section 4.23." Nothing follows it in 2.5. 4.23 sits at 2255.

18. [C] The "added for this file" lists undercount what the file itself uses.
 - 324-327: "Five of the learner model's commands were added for this file: `learner_loop`, `learner_set_askable`, `learner_defer`, `learner_mark_recap` and `learner_exercises_seen`. So were two of the pad's, `pad_abort` and `pad_strokes`".
 - 3.3 itself lists `learner_undefer` and `learner_finish_recap` (306-308), and 4.18 uses `pad_help`. Section 9 (2937-2939) lists `pad_help` as new. Section 9 (2906-2909) omits `learner_undefer` and `learner_finish_recap`.
 - Both commands exist in 02 (lines 154 and 158).

19. [C] Section 9 states a deferral rule that the body replaced. Line 2934: "a deferral lasts until something more is met". 4.5 (800-812) has five causes with different lifts. File 02 line 1177-1179 also says reopening the profile clears every deferral, which 07 does not mention.

20. [C] The "Choosing among 11 or more | 2" row at 605 cannot be reached. 698 says "Up to eight", and strips (741) and tiles (753) are capped at eight too.

21. [C] Stated question counts do not match the file's own table.
 - 1149: "That is about nine questions for a word". 2468 (section 7): "Nine questions on a word in one loop are not wearying".
 - By the 4.9 table, 女 gets 3+3+1+1+1+1 = 10 and 好 gets 11, plus 4 for 子. These sum to the stated 26 (4.9 line 1254, 8.7 line 2632).
 - Line 22 says "about three words early on", but the first loop has two items.

22. [C] "Cards" are forbidden and used. 2190: "No cards, no shadows, no textures and no decorative brushwork." Yet 2049: "Each of these opens a card over the stage", and there are the pause card, key card and speaking-paused card.

23. [C] Check 8.17 asserts speech-coverage behaviour the body never states.
 - 2818-2822: "With proof of `isolated` only ... a frame, an unsupported phrase and a question with an unsupported consecutive neutral use practice in a loop ... `phrase_word`".
 - 4.15 (1881-1893) and 4.5 (789-792) say only "`speech_can_score(expected)` covers the prepared utterance".
 - No check exists for the lifting of the `sound`, `layout` or `speech` deferrals, or for the rule "A sound tile can be chosen only once it has been heard" (481-482).

24. [C] The change-in-style anomaly is also a structural one: lines 2674-2678 in 8.8 are indented four spaces, unlike their neighbours at three. The first bullet duplicates the failure row at 2414.

25. [C] The decisions table (19-32) has 14 rows against "one round of thirteen questions" (line 14). The references to "the seventh question" (1511) and "the eleventh question" (1932) cannot be matched to rows. Verified only as far as the count.

PART 2, DRIFT

a. Patch-on-patch. Clearest cases:
 - Recap, in three places:
   - the Away-for table (1452-1456);
   - "A recap that was broken off is taken up under its own mark" (1470-1476);
   - "A new recap, with a new mark, begins" (1477-1478).
   Which governs for 10 minutes away with a recap unfinished is only derivable by combining all three. The answer is consistent (continue the old recap), but no single passage says so.
 - "Where it would not be evidence it is asked only as coaching" (589-592), a rule followed by sub-rules for `sound_pick`.
 - The deferral section 800-812: a table plus "Where all contexts ... pair-wide", then "The lesson engine calls `learner_undefer` on output, layout and speech".
 - The `sound` row of the table says "When sound plays again" while 811 says "output".
 - The `content` cause appears again at 794 for a different reason, "answer indistinguishable", which the table does not list.
 - The assessment-unavailable rules are scattered over 4.5 (789-792), 4.11 (1534-1541), 4.15 (1881-1897), section 6 (2426-2431) and 8.17. They agree in outline but no passage governs.

b. Rules restated three or more times:
 - "Nothing confirmed until the last check answered": 4.6, 4.9 (1195), 4.12 (1599), 8.5, section 7.
 - The closing question: the 3.2 kind table, 4.9 (rule 6 and its paragraph), 4.10 item 8, 2.1, 8.3, 8.7, 4.24.
 - "Asked again at least `again_gap` later": 4.6.7, 4.9, 8.5 (twice), 4.24.
 - The mic-off and `say` rules.
 - Time away: the decision row, 4.11 (three passages), 4.22, section 6, 8.8.
 - The 26-question figure (4.9 and 8.7).

c. Voice and terminology.
 - Two words for one thing: "side" in 4.7 and 4.9 against "family" in 4.17 (2038); "left out", "unasked", "deferred" and "excluded for this batch" for a question that is not asked.
 - One word for several things:
   - "context": attempt context, file 02's prompt contexts, typing context, assessment contexts, visible gap context.
   - "check": a side marked `check`, the opening checks, a cold check, the availability check of 4.5, and a check ahead.
   - "ring": the eight-place layout, and the blue microphone ring (1833, "a blue ring around the centre").
   - "mark": the recap mark, the later mark, the empty mark, mark as wrong, the right-wing mark, the pass mark.
   - "card".
 - Style:
   - Terse imperative fragments sit beside explanatory prose, and they lose reasons: 808-812, 1417-1432, 1465-1476, 1505-1509, 1639-1667, 1327-1331 ("Skip a gap when another accepted phrase with the same visible context and compatible played syllables would require a different written response"), 1884-1893, 1991-1992.
   - Section 8.3, 8.8, 8.10, 8.17 and 8.21 switch from declarative checks to imperative test scripts ("Kill the app ...", "Give the first offer two phrase contexts ...").
   - The terse passages lose information. 1327-1331 never defines "visible context" or "compatible played syllables". 1475 names `learner_finish_recap`'s result ("names skips and authorizes or withholds") without its fields. 1639-1641 does not say what `exclude` holds beyond "the rejected contexts".

d. Not buildable without guessing: findings 6, 7, 9, 10, 14 and 15. In addition, "the table of controls" (199, 2096) is "fixed when tier 1 is built", and the strength of "full strength" and "fainter" on the opening screen is unspecified.

e. Disproportion.
 - Heavy machinery for rare cases:
   - the review `exclude` scan (1658-1662);
   - the spelling crash semantics (1722-1725, 2861-2870);
   - the recap-skip bookkeeping (1470-1476, 1505-1509);
   - the sound-part `sound_match` tiers (1023-1025);
   - the neutral-tone carrier cases (977-988).
 - Central behaviour left loose:
   - the `lesson_step` shape;
   - the closing screen of a review;
   - the empty opening screen;
   - the phrase-loop question counts (the first loop has an explicit 26-count; a phrase loop has none).

f. Boundary. The file mostly holds. Four places read as learner-model or scorer logic:
 - 554-567: projecting accepted readings onto judged positions and summing tone vectors is the scorer's `expected` data (file 06) done in the lesson engine.
 - 568-575: "A spoken skill of a word leans on a heard one" restates file 02's proof rule.
 - 962-965: "one right answer is proof" encodes the proof threshold.
 - 1505-1509, the recap decision, and 2818-2822 (file 06's proof coverage categories).
 Section 1 also never lists the node-opened-from-the-map run (1671-1679), although the run definition at 49-50 includes it.

g. Can I state them from the text?
 (i) Next turn of a loop. Almost. The order is:
   1. recap (the next recap question, or re-present an item whose recap question was just missed);
   2. a check of a side marked `check`;
   3. an introduction if one is due (an item remains, and either a question has been asked since the last introduction or none is ready);
   4. a ready question (first_gap=2 turns after the item's introduction or re-presentation, again_gap=3 since the same node and skill was last asked), chosen as the item asked longest ago, never-asked first in teaching order, then a fixed skill order within the item;
   5. otherwise the question that has waited longest, ready or not, except one missed in the turn before;
   6. otherwise the closing question.
   Blockers: "waited longest" is undefined (finding 7), and what is in an item's plan is dynamic ("until proved or `pick_passes`").
 (ii) Introduction of one word. Yes:
   - `meet`: the picture alone, with the clip and a drawn pitch shape.
   - `sound`: each unmet sound heard alone, and repeated.
   - `repeat`: the word again, said by the learner.
   - `form`: each new character alone.
   - `origin` or `parts`.
   - `watch`, `trace`, `guided` for stroke order.
   - `bind`: the written word, its picture and the pitch shapes, with the clip.
   Every step waits for "go on", or for speech or writing in practice steps.
   Variants: briefly for a passed check, a guess first for known parts, and a part or character with no word.
   Blocker: the guess-first variant (finding 1).
 (iii) Opening screen. Yes, apart from the gaps in findings 10 and 15:
   - Left half: one picture per word of the next loop (a pattern's first strip, a grammar word's later mark), or the resumable loop with its items in their colours.
   - Right half: up to 24 confidence squares for owed review, or one outline square if only extra practice is playable. Unsettled items appear fainter after the owed ones.
   - A lower-edge pitch-shape-over-blank offer for spelling, when the pinyin tool is on and something can be asked.
   - Arrow keys or Tab move between offers, "go on" starts one, `M` opens the map, Command+`,` opens settings, and there are no words.
   - First run: the ear, eye and hand symbols on the right, the first loop faint on the left.

h. Usability at about 3,000 lines. Section 4 alone is lines 342-2376, about two thirds of the file. It is usable as a reference by someone who knows where to look. It is hard to read through to a single rule, because most rules are restated across 4.x, section 6, section 8 and the 4.24 example.
 What I would cut, merge or move:
 - Move 4.20-4.23 (look, settings, time, starting values, about 160 lines) to a separate look-and-settings file.
 - Turn section 8 (about 400 lines of mostly restatement) into a short list of checks that do not repeat the body, and drop section 9 (about 110 lines of history) in favour of the change log.
 - Put the recap and leave/resume material (4.11, about 175 lines) and the deferral and askability rules into one governing section.
 - Cut 4.24 down to the first run, or reference the 4.7 and 4.9 text instead of re-narrating it.
 - Merge the "assessment unavailable" rules (4.5, 4.11, 4.15, section 6 and 8.17) into one table: cause, effect in a loop, effect in review, what lifts it.

JUDGEMENT: strained. Most sums check out; the first-loop counts are consistent: 4.9 line 1254, 8.7 line 2632 and the 4.24 narrative all give 26 = 16+6+3+1, and I recomputed every guess chance and "needs N right answers" row (7/5/4/3/2, tones 7/5/4, speaking 4/2/3/7, build 2 for 1-in-64) as correct. The 4.24 walk-through and the recap case table agree with the rules. The strain is in three places:
 - the recap and askability rules, which now sit as exceptions to exceptions;
 - the dense imperative patches in 4.5, 4.10, 4.11 and 4.13, which dropped reasons and definitions;
 - the several restatements that now disagree (findings 2, 5, 6, 12, 19).
It does not need a redesign. It needs consolidation of the recap, deferral and assessment-unavailable rules, plus the shapes listed in finding 15.

PART 3, NOT VERIFIED OR NOT READ

- I did not read section 10 (change log), 01-07-consistency-check.md or archived-checks/, as instructed.
- I did not check file 07's claims about files 01, 03, 04, 05 and 06 (for example file 04's "1 in 640", the `sound_match` values, `pad_enter` and `voice_abort` signatures, `learner_review_next` `exclude` semantics, the 17 characters that need Space). Other reviewers have the seams.
- The first-loop case in the task lists 女, 子, 好 and 你好. File 07 does not put 你好 in a first loop. The first loop is 女 and 好 with 子 brought in as a piece, and 你好 comes later (4.24). I walked that version only. Whether a guess for 好 is offered in a first loop where 子 is unmet follows from 4.8's "met every character" condition, but no passage says it.
- The "ten minutes later" and "two days later" recap cases, I walked from the three recap passages (finding 2 and drift a). I found no dead end. What happens to the unfinished recap's mark at two days is not stated, and nothing needs it. The mark is never finished, and a new recap opens in the carrying loop.
- Findings 12 and 13 depend on my reading of "step" (3.2) and "met" (4.8). If the file means something looser by either, they drop to C.
- The 4.20 colour values, OKLCH steps and the contrast ratio of 6.2 are unchecked.

---

### Appendix F. 05-reference-audio and 06-pronunciation-scoring

REPORT: independent consistency check of 05-reference-audio.md and 06-pronunciation-scoring.md (read in full, sections 1-9), plus the seams in 07, 00, 01, 02 and README. I did not open 01-07-consistency-check.md or archived-checks/. Nothing was edited.

PART 1, FINDINGS

Inventory for check 1 (condensed; findings below carry the differences).

- Voice commands: all 15 are defined in 06 §3.1. Every one is called or described in 07 except none missing. Only `voice_begin`, `voice_end`, `voice_give_up`, `voice_hold`, `voice_retake`, `voice_abort`, `voice_resume`, `voice_check_*`, `voice_feedback`, `voice_play` and `voice_stream` have a described shape. The live-event payloads (`level`, `speech_started`, `speech_ended`, `stopped`, `paused`) have no shape.
- Scoring commands: `speech_prepare`, `speech_can_score`, `speech_score`, `speech_status`, `speech_calibration`, `speech_rest` and `speech_set_sounds` are defined in 06 §3.2 and listed in 07 line 320-322. The shape of the `calibration` argument to `speech_score` is never given.
- Service messages: only `score` has a request and reply shape (06:294-310). `voice_check`, `ping`, `clip_tone`, `clip_choose` and the `ready` line have none (06:312-315). See F5.
- Developer commands: `speech install` and `speech prove [--recordings]` are defined only in 06 (2.4, 3.2, 4.13), with no arguments. `learner speech` and `learner rescore` are in 02. The `clips` commands are all defined in 05 §3.1.
- Files: `installed.json` and `proof.json` are described in prose only. The `calibration` table is fine. `voices/{voice}.json` and the clip store are in 05.
- Defined but called by nobody: `audio_voices` is in 07's call list (07:318) but has no use described beyond the settings row at 07:2215. `speech_calibration` is used only by the voice-check screen (07:2220).

**1. (A) Scored speech through a frame can never be produced by the first build, and two worked examples show it working.**
- 05 gives frames one voice only and says frame speech stays practice.
  - 05:287: "A neutral-tone sound | Its frames (4.2), in the generated introducing voice".
  - 05:82: "Other generated voices that pass | Generated | Words and phrases at both paces" (no frames).
  - 05:292-295: "Scored speech through a frame needs file 06's coverage for that kind, including paired recordings of the same frame in different voices. Keep frame speech in practice until that proof material and coverage exist."
  - 06:1140-1142: "File 05's initial frames have only one voice, so `frame` assessment waits for paired proof recordings."
  - README:531: "The initial single-voice frames remain usable for listening and speaking practice."
- Nothing in 05 plans a second frame voice. Hands-on test 2 asks only about a second recording of each sound (05:1147).
- Yet 06:1276 says: "**吗.** The learner repeats the frame `shì ma`. Only `ma` is asked for. It is 0.6 of the length of `shì`, so it is right."
- 07:2367-2369 says: "the learner repeats it: that is `echo`, a question about `sound:ma5`, of which only the second syllable is judged."
- 07:513 defines `echo` on a neutral-tone sound as a scored `speech.say` question. Per 06:1141, 07:2818-2820 and 07:1888, it is always a model-only practice step.
- Consequence for 02: a neutral-tone sound's `speak` stays deferred or "waiting" for good, and is counted as zero in family values (02:683) while `speech.use` is on.

**2. (A) Proof for every non-isolated kind rests on material that file 05 does not promise, and cannot come from the hold-out.**
- The hold-out is described as the whole point of the proof.
  - 06:1103-1105: "The clips in a build are there because they passed file 05's pitch check... Scoring them again says little about the bands".
  - 06:1133-1136: "Isolated coverage uses the unfiltered hold-out. The other kinds use pairs of recordings of the same utterance with both sets of spans known and different voices."
- The hold-out is human recordings only (05:508). 05:289 says "A phrase | The same, from generated voices only", and no human collection has frames or phrases.
- So `phrase_word` pairs can only be two generated voices' clips. Those are build clips, which 06:1170 calls "no test of the bands".
- 05's only second generated voice is optional ("Other generated voices that pass", 05:82). `alignment` for words needs Shtooka plus the aligner, or a second generated voice. 05:894 says that without the aligner human multi-syllable recordings "stay out".
- `consecutive_neutral` (06:1127-1128) needs 50 paired recordings (06:1243). No file says any tier-1 utterance contains two neutrals except 妈妈的 and 漂亮吗 in examples, or where the pairs come from.
- Verdict per kind:
  - Isolated: assessable, from audio-cmn.
  - Multi-syllable word: contingent on a second voice or Shtooka and the aligner.
  - Phrase word: contingent on two generated phrase voices, with no hold-out behind it.
  - Frame: never.
  - Consecutive neutral: unknowable from the text, probably never.
- When a kind cannot be assessed, the learner gets a model-only `say` or `echo` practice step (07:1884-1893), or the question is omitted from review.

**3. (A) File 06's failure table contradicts its own body and file 07 on what happens with no proof or no service.**
- 06:1325: "Spoken answers are recorded and stored unscored."
- 06:1331: "spoken answers are recorded and stored unscored, and are scored once a proof holds (4.13)."
- Against that:
  - 06:1033-1034: "While assessment is unavailable, the lesson engine uses a practice substitute in a loop and omits the question from review."
  - 06:1143-1144: "`speech_can_score` rejects a question if any required kind lacks valid proof. File 07 checks before presenting it."
  - 07:2824-2825: "With service unavailable before presentation, present no scored question and open no microphone for it."
- If preflight works, no spoken answer is recorded in those two rows. Only an in-flight answer is stored unscored (06:1324, 07:2428). An implementer cannot tell which rule governs.

**4. (B) No preflight exists for microphone absence, refusal or pause, although 07 says to check them before presenting.**
- 07:789-790: "for a spoken question, the microphone and service can be used and `speech_can_score(expected)` covers the prepared utterance (file 06). Check this before presenting the question or opening the microphone."
- 06:259: `speech_can_score` "Returns the required proof kinds and whether each is covered, or the unavailable reason." The reasons are never listed.
- 06:376-377: "Refused, `voice_begin` fails with `voice.permission_denied`, the lesson goes on without speech".
- 07:1831-1832 falls back only after `voice_begin` fails: "If assessment became unavailable before the opening, use the practice or review fallback."
- So the first spoken question after a refusal is presented and then abandoned.

**5. (B) Interfaces named but shapeless, or missing entirely.**
- Service ops: 06:314-315 lists `voice_check`, `ping`, `clip_tone` and `clip_choose` with no request or reply shape. 05:218 depends on `clip_tone` and `clip_choose` (what does `clip_tone` return, and does it take spans and range?). Only 06:1595-1597 gives a one-line description of what they return.
- Open recognition (05:531-535, two recognisers) has no command, message or owner. The speech service's ops do not include it, and 05:893 says it installs beside the pipeline's Python.
- The aligner that produces spans for human multi-syllable clips (05:111, 415-416, 894) has no command or stage. It is not part of `clips ingest` or `clips check`.
- `installed.json` and "a manifest computed from their actual bytes" (06:195, 204) are never equated, and neither has a schema. `proof.json` contents are only listed loosely (06:1098-1102).
- The engine adapter's `"pauses": []` (05:235) has no shape: positions or durations? `careful_pause_ms` is not in the request, and the reply has no error shape (`ok:false`) and no spans for joined clips (05:394-395).
- How `data/speech/models` is populated is never said.

**6. (B) "Kind" names three different lists.**
- 06:266-267: "the configured utterance kind (`isolated`, `word`, `frame` or `phrase_word`)".
- 06:1124-1128: proof kinds are `isolated`, `alignment`, `frame`, `phrase_word`, `consecutive_neutral`.
- 06:1243: "50 for each kind of answer".
- 06:1573-1574 says "a phrase kind". 07:2819 says "an unsupported phrase", yet 06:174 says "A phrase is never the subject of a spoken question".
- It is never stated that `word` means more than one syllable, or that a one-syllable word is `isolated`. `alignment` and `consecutive_neutral` are not utterance kinds.
- 05 adds "kind of clip" (sound, frame, word, phrase) and "kinds of group", so the word is also overloaded across the two files.

**7. (B) 05 promises a tone-by-tone proof, and 06 gates by kind only.**
- 05:953: "The hold-out is large enough to prove a scorer on, tone by tone".
- 06:1137-1139 sets minimums and limits "for that kind". 06:1573 only reports rates "by kind and tone".
- A scorer could fail every fourth tone and still pass `tone_native_right` of 0.95 overall.
- 06:1161-1174 also never says whether tests 5-7 (`--recordings`, `learner speech`) gate the proof. The "What must hold" column reads as if they do.

**8. (B) `params_version` is broader than the proof needs.**
- 06:1116-1117: "`params_version`, which covers every threshold of 4.15 and the values shared with file 05".
- 4.15 includes `idle_close_ms`, `feedback_ms`, `service_mem_max`, `curve_points`, `end_silence_ms` and similar.
- Changing any of these voids the proof. Spoken questions then stop until `speech prove` and `speech install` are rerun, which needs the app closed (00:604-608).
- A band refit (06:1332) also changes 05's `tone_check` and so which clips are approved and `clips_hash`. That feedback is nowhere stated.

**9. (B) The install seam is incomplete.**
- 06:202-218 and 00:618-623 agree on the lock and the swap. But `speech install` never says what it reads (which `data/speech/` paths).
- 01's `install` (01:370) does not mention speech. Neither file says in what order content and speech are installed, nor that a stale proof is only discovered at run time.
- 06:206: "A models-only install is usable for the pipeline". The pipeline uses `data/speech/` (06:198, 1062), not the installed folder.
- 00:622 mentions "A standalone scorer using the installed directory" that holds the lock, which 06 never defines.
- Crash cases covered in 06: mid-copy, and between the two renames. Not covered: after the swap before the old directory is removed, or a leftover `speech.new/`. 00 and 01 state these for content (01:1465).

**10. (B) `place`, the key to the third-tone rows, is never defined in 06.**
- 06:282 gives `judge(curve, tone, place, scale, params)`. 05:440 has rows "said alone, at the end of a clip, or before a pause" and "before another syllable".
- 06:865-868 says only "At the end of an answer... Before another syllable".
- A learner who pauses mid-phrase (06:518) falls between the two. A word inside a phrase whose last syllable is followed by another word's syllable is not addressed either.

**11. (B) The scale's centre and the provisional rule disagree if the fitted widths differ.**
- 06:94-95: ends are "the middle less `scale_below` semitones, and plus `scale_above`".
- 06:685: provisionally "the recording's own median sits at 2.5".
- 06:1227: 6 and 6 "Fitted on the reference voices". If the fit is asymmetric, the median is not at 2.5 on a set scale.

**12. (B) An irreversible decision has no trigger.**
- 05:96, 410, 686: the voice's range and gain are "fixed once... from its first full batch".
- "Full batch" is never defined. Recomputing "would change every file of the voice" (05:687-688).

**13. (C) "After a pause" has different conditions in the two files.**
- 05:421 says "the first after a pause", with no threshold.
- 06:597-599 says "the first after a quiet stretch of `pause_ms` or more".
- 05's `careful_pause_ms` (300) and 06's `pause_ms` (300) agree only by coincidence.

**14. (C) Acceptance wording is looser than the rule it tests.**
- 05:440 says third "is not above 3.0 anywhere in the first half".
- 05:990 says "does not begin above 3.0".
- 05:1000 ("half-way between a voice's two ends... is 2.5") is a tautology on a scale defined linear in semitones.

**15. (C) One word, several things.**
- "aligner": 05's span aligner (MFA), 06's `align` (DTW), and 06's `choose` tool `aligner`.
- "`speech/`": the code package (README:78) and the installed folder (06:191).
- "voice": a reference speaker versus the learner's own voice (`voice_*`, "voice check").
- "proof": scorer coverage (06) versus a skill proved by the guess rule (00:286, 07:1156-1160). Both appear near each other at 07:1536-1541.
- "five-level scale" at 05:112 versus "0 to 5" elsewhere.

**16. (C) A missing reason code.** 06:157 lists the reasons for `unsure`, and 06:876-877 says a neutral syllable with nothing toned before it "is `unsure`" without naming one.

**17. (C) `voices()` shape and the "nothing called" claim.**
- 05:166-169 has `pitch_low`, `pitch_mid` and `pitch_high` in the voice table. 01:402 describes `voices()` as "what each supplies and covers".
- 06:340 says "Nothing in file 05 is called", but 06:1094-1096 reads the clip store.

**18. (C) A frame introduction is described three ways.**
- 05:330: "an introduction plays several in turn".
- 05:252 and 07:1790: only "the `sound` step".

**19. (C) Backfill has no starter.** 06:1044 backfills "when the service is up", but 06:1023 starts the service only through `speech_prepare` for a loop or review batch.

**20. (C) Hold-out stability.** 06:1094-1096 reads the hold-out "from the clip store". 05:975-977 says unmatched human files are "listed, not used". 05:513 says a recording "stays on the side it began on", which holds only if re-cutting keeps its raw bytes identical.

Items I checked and found consistent (so you need not re-check):
- The three contours (05:483-488).
- 4.4/3.6/2.9-then-creak.
- The creak 0.6 share.
- 0.15/0.75 score arithmetic and −0.7 margin.
- Guess chances: 0.25^4, 0.0625^2, 0.125^3 and 0.5^7 all give the stated counts.
- 93/131/185 Hz.
- 妈妈的 at 0.64 and 漂亮吗 at 0.65.
- The 140 ms span shift.
- The 9 dB tail and the 56/44 ms syllable.
- 5/16 holdout.
- 12 syllables × 333 ms.

PART 2, DRIFT

(a) Patch-on-patch.
- 05 §4.5 stacks four layers on one table: the table itself, "Five conditions were added there", "Four things were changed", and then the pair table and three contours (05:445-488).
- 05:440 ("Before a pause... it may instead pass as the row below") and 05:441 ("A fuller dip that passes the row above passes too") point at each other.
- 06 §4.13 is rules in imperative fragments, each adding a rule to the previous one: "Proof requirements", "Coverage is measured", "Enforce coverage", "Reference pairs". Which statement governs the minimum case count for a kind is unclear: 06:1137 versus 06:1243.
- 06:1325 and 06:1331 versus 06:1033 (F3).

(b) Rules restated three or more times.
- `neutral_len_right`: 05 4.5, 4.12, §6, §7, §9, plus 06 2.5, 4.7, 4.15, §9.
- "No contour passes as two tones": 05 4.5, §8, §9; 06 4.7, §8, §9; 00:313; 07:836-841.
- "An edge belongs to one band": 05 §4.5, 06 4.7, 06 §8, 05 §9, 06 §9.
- The forced-choice tool order: 05 4.6, §5, §6, §7 (three rows); 06 4.9, §5, §7; README.
- The three contours: four places. The `4.4,3.6,2.9` example: three places.
- Several of these restatements already diverge, as at 05:990 versus 05:440.

(c) Voice and terminology.
- The overloaded words are listed in F6, F15 and F17.
- Style shift: the explanatory prose of 06 §4.2-4.9 is visibly different from the later terse imperative text.
  - 06 2.4 ("Validate the model hashes... Flush the staged files... Readers use the published directory").
  - 06 3.2 rows 258-260.
  - 06 4.11 lines 1033-1036 and 1044-1054.
  - 06 4.13 lines 1124-1160.
  - 06 §8.14.
  - 05 4.1 lines 292-295.
  - 07:2428-2429.
- Those passages lost their rationale. They give no reason why a frame needs a separate proof, no definition of "eligible" or "exclusions", and no statement of where coverage material comes from.
- Revision history leaked into the body, as "before/now" narrative: 06:664-667, 837-840, 779-783, 427-428; 05:461, 765-768.

(d) Places an implementer would have to guess.
- Message and file shapes (F5).
- Which recordings feed each proof kind (F2).
- `place` (F10).
- "First full batch" (F12).
- Microphone preflight (F4).
- Reason codes (F16).
- Where models are installed from (F9).
- Where the aligner and open recognition run (F5).

(e) Disproportion.
- The opening-tail classification in 06 §4.2 (about 35 lines of dB arithmetic, five acceptance bullets, two failure rows), consecutive neutrals, and the creak-end rule are elaborate.
- Central behaviour is left vague or untested: the proof inputs for four of the five kinds, and the real-error test, which exists only "where they can be had" (06:1174).
- Tone judgement rests entirely on unmeasured numbers: the 1.0/1.5/2.0/3.0/3.5/0.4/0.85/0.5 bands and thresholds.
  - Both files say "Every value is a starting point" (05:819, 06:1200), and 05:828 says the bands are "to be fitted".
  - But §8 acceptance checks and the worked examples hard-code them (a 0.8 rise unsure, a 0.4 rise wrong, margin 0.3, score 0.15). They are not marked parameter-dependent, so a refit invalidates them silently.
  - "No contour passes as two tones" is a property of the starting numbers, and the guess chance of one in four depends on it (07:840). 05:471 notes this must hold after a refit. The text says nothing about re-deriving the examples.

(f) Boundaries.
- 05 stays within its §1 but narrates file 07's behaviour (05:252, 330-332). 06 §1 does not list installation, yet 2.4 holds the full publish protocol.
- 06's 4.13 encodes lesson-engine policy ("A supported isolated answer remains assessable while a frame or phrase is unsupported"), which is file 07's to decide.

Judgement: 05 is strained. It is mostly sound, and its worked examples recompute correctly, but 4.5 is layered and the clip-production side for frames and phrases is not committed. 06 needs consolidation: §4.13, §2.4 and §4.11 are patch layers, two failure rows are stale, and the kind and proof vocabulary is not one list.

PART 3, NOT READ OR VERIFIED

- I did not read 07 in full. I read §3.2, §4.4, §4.5, §4.6, §4.9, §4.14, §4.15, the shared example, the failure table, §8 items 17 and 19 and the table of exercises, but not the whole file. I did not read 02 or 01 in full, only the seam passages, nor 03, 04 or 00 outside sections 4-9. I did not check README beyond the speech, build-order and status passages.
- I did not check file 02's rules on the learner model beyond what the cited lines say, nor 01's tone-change function.
- The acoustic numbers in 06 §4.2 were checked only against a 9 dB linear fall. Nothing was tested against recordings.
- I did not simulate the band edge cases with code. The pair-by-pair exclusivity of the tone bands was checked by hand and found coherent, apart from the gaps noted above.
- Claims about MFA, Kokoro, Piper, the toolkit and library versions were not verified.

---

### Appendix G. 03-writing-pad and 04-character-input

PART 1, FINDINGS (most severe first)

Command coverage, in short (item 1 of the brief). I read both sides for every command.
- `pad_begin`, `pad_stream`, `pad_enter`, `pad_leave`, `pad_next`, `pad_finish`, `pad_abort`, `pad_strokes` and `pad_help` are defined in 03 3.1 and called or described by 07. `pad_undo`, `pad_clear` and `pad_give_up` are reached only through keys in 07 4.2.
- `ink_reference` is listed in 07:314 and has no use anywhere in 07.
- 07 never names the `stroke_checked` event. It does use `cancel` and `released`.
- `build_begin`, `build_score` and `build_reveal` are all called by 07.
- `spell_next`, `spell_show`, `spell_askable` and `spell_score` are all called by 07.
- `spell_allowed` and `spell_candidates` have no caller in files 00 to 07. File 08 is "Not started".
- The parameter shapes that are never given are listed in findings 6, 7 and 14.

1. A. Rows and ring: "never both" against "rows and then the ring".
 - 07:351 "The stage is laid out in one of two ways, and never both in one step." 07:389 "**The rows** are a variant for one case: file 04's arrangement diagrams".
 - 07:1960 "**Building.** The stage is the rows and then the ring." 04:191-193 "The diagrams stand in two rows of six, along the top and the bottom edge of file 07's stage".
 - A build question needs both layouts in one step, and the rows share edge places with the ring's N, NE, NW, S, SE and SW. Nothing in 04 or 07 says when the rows leave and the ring appears.
 - Nothing says what the stage shows when `D` brings "the rows return for that slot alone" (07:1974) while the ring tiles are meant to stay.

2. A. `changes` for building: 07's general rule against the same file's table and file 04.
 - 07:468 "As file 04 section 4.5 defines it for tiles, and now for every choice". 07:475-477 "Lifting on the centre, or on a place with nothing in it, chooses nothing. ... It is counted, as the `changes` signal".
 - 07:632 table row: "`changes` | Touches withdrawn (4.3) | No | No | No | No", where the Built column is "No". 04:388 "`changes` | Does not apply." 00:357 "Handwriting and building do not produce it".
 - A lift on the centre or on a blank diagram place can happen in building. The stated answers conflict, and `changes` feeds 02's marks.

3. A. Buildability is restated in 07 and the restatement drops a reason.
 - 01:205 "Files 00, 02, 04 and 07 read this flag and apply no test of their own." 04:160-161 "No other test is made anywhere".
 - 04:167 "one of its pieces is a single stroke (天, 太, 日)". 07:996 "Where the character cannot be built (file 04 section 4.1), because its pieces cross or leave strokes over, nothing is brought together".
 - 07 gives only two reasons, so a fully parted, single-stroke-piece character like 天 reads as one whose pieces are brought together. 04:118 defines `build_reveal(char)` with no restriction. 04 section 8 says it "only reads file 01's data".
 - Nothing says what `build_reveal` returns for `buildable = 0`.

4. B. The thinking time of a built answer has three possible definitions.
 - 04:386-387 "`first_action_ms` | From the start of the prompt to the first touch." and "`active_ms` | From the first touch to the last choice." 07:629 gives the Built column as "File 04".
 - 07:640-643 "For an answer that is chosen or typed, the learner has committed only at the lift that chose ... less `prompt_ms`". 02:527-531 and 02:544 "`assemble` | Thinking time, plus working time per part placed".
 - A build is chosen by lift, so the "finger lands and hovers" reasoning applies to it. Applying 07:640 to 04's two fields would count the whole build as thinking time and then count working time again per slot.

5. B. `pad_begin` takes `characters` but says only "how many".
 - 03:146 "`pad_begin(attempt_id, mode, characters)` | Opens an empty trace ... and says how many characters it will hold."
 - 03:510 `check_stroke(stroke, references, state, params)` and 03:497-499 trace and guided modes "Each stroke as it is written". Checking needs to know which character is expected.
 - A pad given a count cannot run trace or guided mode, which every introduction uses. 07:1913 gives no arguments either.

6. B. 03-side parameter and return shapes are missing.
 - `pad_enter(rect)` has no units or frame.
 - `pad_finish(prompt)` is only "when the prompt reached the screen, on the core's clock, and how long its first presentation ran" (03:152).
 - `ink_score(..., expected)` is "the list of characters" (03:189) with no ID form.
 - The returns of `pad_give_up`, `pad_next` and `pad_undo` are not stated.
 - The `stroke_checked` "verdict" has no fields. Nothing says who counts the "two misses" (03:499) or how "drawn for them" is signalled.
 - The names of the signals placed "on the character's attempt part" (03:4.9) are not given.

7. B. 04-side parameter and return shapes are missing.
 - `availability` (04:137-141) is described only as "read-only availability for presenting a word, playing a sound question, and assessing a word's spoken skill", with no type.
 - `spell_candidates(letters, tones)`: `tones` has no shape.
 - `spell_score(response, sound)`: 04:2.3 says "the letters, the tone chosen, and the keys pressed with their times", with no fields.
 - `build_begin`'s tile and diagram fields are not given.
 - The nested form of `arrangement` is not given (04:67 "written as a structure with slot paths when nested"; the example shows only "⿰").
 - The `steps` kinds are shown only as `arrange` and `place` (04:57-59). Removal, divide and clear are named nowhere (04:69).

8. B. The "Done" key with unfilled slots is undefined.
 - 04:317 "A filled character is not submitted until the learner marks it done." 03:442 "'Done' with nothing written is ignored."
 - 04 never says what Done does with empty slots. It does not say whether `slots[].piece` can be null or how `build_score` treats it.

9. B. `spell_next` semantics: how `n` relates to the budget, and which words qualify.
 - 04:134 "Up to `n` words whose spelling is eligible and whose prompt can be presented." 04:521-522 "no spelling lesson introduces more than `spell_new_max`".
 - It is not stated whether the budget applies to the n words jointly or to each.
 - It is not stated that words already acknowledged as shown are excluded. 07:1722-1725 depends on that exclusion.
 - How the new-spelling units (initial, rest, tone mark) are tracked is not stated. 02 stores only a `spelled` event per word (02:110).

10. B. A missing reference at lesson time: only half is covered, and 01 says it should not occur.
 - 03:953 "Return an unscored result synchronously, with its saved trace and the reason." 07:787 says only that for a written question "every character in it has its stroke order on record". That is the learner's record, not the reference.
 - 07:1398 mentions the case only at leave time. The failure table of 07 section 6 has no row for it.
 - 02:266 says an unscored first try leaves "the skill stays unasked, or due". The learner would be re-asked the same unscorable question.
 - 01:1064-1065 makes missing strokes a readiness gap, so the case is probably unreachable. 03 has no acceptance check for it.

11. B. `strokes[].cut` is recorded but never used.
 - 03:87 and 03:179 say a cancelled stroke "ends where it was and is marked `cut`". The word `cut` appears nowhere in 4.8 or 4.9.
 - It does not say whether a cut stroke is scored as an ordinary stroke, a candidate for lift-merging, or the "last lift" for working time and look-over.

12. B. Ties in "the longest rising run" are unresolved.
 - 03:691 "The strokes outside the longest rising run are marked as out of order". 03:909-912 gives indices "3, 4, 5, 0, 1, 2" and "three of the six strokes are marked".
 - Runs 3,4,5 and 0,1,2 tie. Which three are marked, and so what the learner sees, is undefined. The "replay stops at the first" rule is unaffected.

13. B. Escape is called "Leave" in the 03 and 04 key tables.
 - 03:437 "| Leave the pad | Escape | Escape |". 04:311 "| Leave | Escape | Escape |".
 - 07:432 "Close a card. With none open: pause; pressed again, leave." In a lesson Escape pauses first, and "leave" means `lesson_leave`.
 - The word "leave" means pad_leave in 03, a pause in 07, and lesson_leave in 07.

14. B. Which touches reach the holder.
 - 03:169-170 "While the pad is held, every touch is also delivered inside the core to its holder".
 - 03:268-272 "Any other touch during that time is ignored and noted as a `stray_touch`."
 - The delivered events carry no finger identity (03:170-171). If all touches reach 07, which "decides what a touch chose" (07:488), a palm or second finger could choose. 07:483 says "A second finger is ignored".

15. B. `pause` is used for three things in 03.
 - Trace `events` list `pause` and `resume` (03:89, example at 03:68). The signal `pauses` is a stroke gap or stall (03:789). The signal `interruptions` is "write mode ended and resumed" (03:792).
 - The signal `pauses` has no event. The event `pause` maps to the signal `interruptions`.
 - 03:789 also says "between one stroke's lift and the next contact" without saying whether that spans the boundary between characters, which 4.9 elsewhere excludes from working time.

16. B. Spelling follow-up has no definition in 04.
 - 07:909 "Two sounds heard and spelled side by side | What file 04 shows, then `spell`". 02:1302 "The two sounds heard and spelled side by side".
 - 04 contains no such presentation. Its only "side by side" uses are layouts at 04:185, 04:201 and 04:688. The trap contrasts (04:554) run under different conditions.

17. B. A cancelled touch in a build has nowhere to be recorded.
 - 07:487 "It is kept in `touches`, marked as cancelled." 04:2.1 has `steps` and no `touches`. 07:166 says a built `response` "is file 04's".

18. B. The device is settled "after `pad_enter`" in the body, but "of a run" elsewhere.
 - 03:363 "the device the first touch came from after `pad_enter`" and 03:148. A pause is `pad_leave` and then `pad_enter` (07:1374-1377).
 - 07:2942 and 03:1243 say "settled by the first touch of a run". A trace has one `device` and `box`, so a device change after a mid-answer pause would mix coordinate systems.

19. B/C. Mouse use when a trackpad exists.
 - 03:263-266 gives the parked cursor and click-swallowing. 03:365 allows a mouse only for "No trackpad, or the capture layer cannot be created".
 - 07:1378 "A click on the stage resumes too."
 - With a trackpad present the mouse is inert, and clicking resumes the pad. The text gives no way to choose a mouse.

20. C. Definitions with no use, or an undefined term.
 - `spell_allowed` and `spell_candidates` have no caller in 00 to 07.
 - `ink_reference` appears at 07:314 only.
 - `close_sounds` is listed at 04:147 and never used in the body.
 - "sound hint" in 04:257 is not a term in 01. 01 has `sound_match` and the part role `sound`.

21. C. "Accepted" means two things in 03.
 - 03:510-512 `check_stroke` "accepted when its direction and shape match". 03:673 "A stroke is accepted when it passes both firm checks, length and shape. Direction is reported apart."

22. C. Time bases are unstated.
 - 03:63 `done_at` and 03:86 `removed_at` have no stated base. Only `points[].t` is defined as "milliseconds since the attempt's first contact" (03:88). The timing rules in 4.9 need a shared base. Events before the first contact would be negative.

23. C. Misfiled or duplicated checks in 04.
 - 04:852-853 puts a `spell_askable` assertion inside check 12 "Keys".
 - The neutral-carrier behaviour is tested again in check 10 at 04:837-841.
 - 03 section 6 rows without a matching check: a missing reference, an unwritable trace, and a mismatched device.

24. C. Small slips.
 - 03:896 "Seven contacts" for 你, then the fourth stroke is undone, which implies eight contacts.
 - 03:17 summarises only the right-hand keys.

Worked numbers recomputed and found correct: the 0.51 / 0.765 / 0.58 examples; the 44,600 ms thinking time; 7.5 mm at 300 mm/s over 25 ms; 750 pt stage giving 5.7 and 14.2 pt; 0.189 and 0.621 for the box; 1/640, 3/5,120 and 1/64; 好 scoring 2/3 and 1/3; five new spellings for 你好; and `miss_cost` 3,000 / 6,000 / `forbid_cost`.

PART 2, DRIFT

a. Patch-on-patch.
 - 03 4.4 keeps a state diagram from before file 07 (idle, writing, paused, "writing step ends"). A paragraph below it reinterprets the diagram for lessons (03:418-423). The diagram's "idle" never occurs in a lesson, and 07 realises "paused" as `pad_leave` and `pad_enter`.
 - Escape is nested rules: card, then typed, then pause, then leave. It is stated in 03:164-167, 03:444-448, 04:632, 07:432, 07:460-461 and 07:2056-2058. 03 and 04 still say "Leave".
 - 03 4.8 step 2 puts the ordering test ("Two cases are tested first, in this order") after the long two-pass and noise text. A sequential reader does the passes first. 03:617 and 03:600 are related exceptions.
 - 04 4.10 has a rule, "no more than `spell_new_max`", and then an exception, "one word always comes", which is stated again in 3.2, 4.15, section 6, section 8 and section 9.
 - 04 4.3 and 4.6 hold the order-leak exception for 起 and 这, which changes the guess chance, adds a second right build, and adds a check.

b. Rules restated in three or more places.
 - Buildability: 00:159, 01:205, 04 4.1, 07:996, 07:1297, 07:1657, 07:3088 and 02:1206. 07:996 has drifted, as in finding 3.
 - "Palette chosen once / `build_begin` once": 04 3.1, 4.4, 6, 8, 9 and 4.15, and 07:1962, 07:2844 and 07 section 9.
 - The spelling gate: README:21 and 246, 00:93-96 and 727-731, 04 decisions table, 04 4.9 and 07. README, 00 and 04's example say "high oral confidence". 04:458 says the test "is its own, and is not the oral value the map shows".
 - Look-over: 03 4.9, 03 check 9, and 02:553-559. These agree.

c. Voice and terminology.
 - One word for several things:
   - "Leave" (finding 13).
   - "Pause" (finding 15).
   - "Box" has three senses in 03: the trace's `box`, "box units", and "the ink's box". "Frame" is the fitted frame, but 00 separates it from the neutral-tone frame.
   - "Typing" is used in README:20 for building and in 04 for pinyin.
   - "Piece" and "part" are used for the same 女 and 子, and "attempt part" is a third sense.
   - Two vocabularies in 04: verdicts `wrong_part` and `swapped`, against error kinds `part` and `swap`.
 - Terse imperative fragments sit beside explanatory prose.
   - 04:137-141: "Ignore queue priority and the spacing since the last trial for these lookups."
   - 04:473-477: "With assessment unavailable, use listening alone."
   - 04 check 8 at 04:822-827 and check 10 at 04:839-841.
   - 07:1655-1662, 07:808-812 and 07:316-317: "Supply availability from the same checks...".
   - These dropped the type of `availability`, which lookups are meant, and what "ignore" refers to.
 - History leaks into body text:
   - 04:313-315 "Dividing a slot was first given to Space and moved to `D` and `K`".
   - 07:439-441 and 07:402-403 "File 03 had write mode end with each writing step".
   - 07:1916-1917 "File 03 had put that mark above the pad".
   - Section 9 in both files now reads as a second change log ("Handed to it since:").

d. Places an implementer must guess: findings 5 to 9, 11, 12, 14 and 17; and the nested `arrangement` form.

e. Disproportion.
 - The optional force reader (about 50 lines, a separate section 7 cluster of 8 rows, and check 13) is built only if a test succeeds, and affects ink width only. It sits beside the vague `pad_begin`, `availability` and `build_begin` shapes.
 - Three layers of defence against a killed process leaving the cursor detached are untested.
 - The first-tile-lands order-leak machinery runs across 04 4.3, 4.6, sections 6, 7 and 8, and 07:549. It concerns two characters (起 and 这) and is out of proportion.
 - Palette-once is spread over seven or more places.

f. Boundaries.
 - 03 §1 owns "what feedback is shown after an answer" (03:34) yet leaves "how the handwriting grade is shown" to 07 (03:41). 03 4.10 and 4.6 specify colours and fade, and 07 4.16 repeats nearly the same text.
 - 04 §1 leaves "When a building or spelling question is asked" to 07 (04:44), yet 04's `spell_askable` and 4.11 decide when a first spelling question may be asked.
 - 04 4.9 explains 02 and 07's spoken-proof rules.
 - Both files otherwise do what §1 says.

Judgement
 - 03: strained. The scoring core (4.8) is internally sound and its numbers verify. The pad's seams with 07 (findings 5, 6, 11, 14, 15, 18) and the 4.4 diagram need consolidation.
 - 04: strained. Building is mostly sound. The spelling section carries restatements, imperative fragments and exception-on-exception text, and 3.2 is under-specified. Findings 1 to 4, 7 to 9 and 16 need consolidation.

PART 3, NOT READ OR VERIFIED
 - I did not read 05, 06, or 07 sections 4.8 to 4.11 beyond the passages quoted.
 - I did not read 07 sections 4.19 to 4.22 or the 07 change log.
 - I did not verify 01 content claims such as "ten of eleven" diagrams, "268 of 372" (it matches 01:640 and README:243), or "seventeen nested" (it matches 01:718).
 - I did not check whether trace and guided steps call `ink_score` or store a score.
 - I did not read 02 beyond its seam passages: interfaces, 4.2, 4.5 to 4.7, 4.12, 4.13 and the spelling mentions.
 - Whether 02 handles `device` "keys" for write and assemble was not checked.
 - I did not read 00's change log.
 - File 08, which would call `spell_allowed` and `spell_candidates`, is unwritten, so no caller could be checked.
