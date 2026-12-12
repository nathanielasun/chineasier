# 00–04 Consistency and failure-point check

Audit of [README.md](../README.md), [00-contracts.md](../00-contracts.md),
[01-knowledge-graph.md](../01-knowledge-graph.md), [02-learner-model.md](../02-learner-model.md),
[03-writing-pad.md](../03-writing-pad.md) and [04-character-input.md](../04-character-input.md)
before drafting files 05–09.

---

## 1. Specification inconsistencies (`A1`–`A13`)

### `A1` — Phrase Condition 2 rejects `你好吗` and most compound-word sentences
- **Where:** `01` §4.9 (840–845), §4.10 (903), §8.11 (1073–1075); `00` §13 (578–587).
- **Issue:** `resolve phrases` requires that *"every other way of splitting it into built words gives the same words"*. Because `word:你好:ni3hao3`, `word:你:ni3`, `word:好:hao3` and `word:吗:ma5` are all built Tier-1 words, `你好吗` has two valid splits (`[你好, 吗]` and `[你, 好, 吗]`) and is rejected—falsifying `01` Check 11 and rejecting most HSK 1–2 sentences with compounds (`没有`, `不要`, `回家`, `吃饭`, `好看`, `生日`, `一点儿`, `出来`).
- **Fix:** Restrict Condition 2 to crossing-boundary ambiguities (`AB + C` vs `A + BC`), allowing compound-over-constituent splits (`AB` vs `A + B`) when longest-match and the external segmenter agree.

### `A2` — `uses` → `unpicturable` turns core HSK 1–2 content words into pictureless grammar words
- **Where:** `01` §2.3 (118), §4.5 (643–645), §4.6 (706), §4.7 (722, 760), §4.9 (836–838).
- **Issue:** `01` adds a `uses` edge to every built word named in any of the 148 grammar statements (837), forces every `uses` target to get an `unpicturable` local concept (643), and strips `listen`, `read`, `speak` and pictures from all unpicturable-concept words (706, 760). HSK 1–2 pattern headings name core lexical words (`是`, `有`, `在`, `来`, `去`, `想`, `要`, `能`, `会`, `可以`, `给`, `比`, `年`, `月`, `日`, `点`, `分`, `岁`, `谁`, `什么`, `哪儿`). Conversely, abstract words *not* named in a pattern heading (`知道`, `觉得`, `意思`, `事情`, `准备`, `可能`) get a permanent `pattern` gap (`ready = 0`, 722) if marked `unpicturable` in picture review.
- **Fix:** Restrict grammar-word status to closed-class function particles rather than all `uses` targets, and define how abstract lexical words without a pattern are taught or pictured.

### `A3` — One-character `write` exclusion breaks grammar words, family roll-ups (`0/0`), indirect credit and `spell_allowed`
- **Where:** `00` §4 (151, 161–171); `01` §4.7 (755–761); `02` §4.7 (424), §4.8 (460–463), §4.10 (567), §4.20 (831); `04` §4.9 (324–328).
- **Issue:**
  1. `00` (163) excludes `write` on 1-character words (tracking only `char`'s `write`), yet `00` (151, 169) and `01` (760) track `read_aloud` and `write` on `word` for grammar words (nearly all 1-char: `吗`, `的`, `了`), while `02` (567) practises `char`'s `write`—leaving `word`'s `write` permanently at `0` under `02` (461).
  2. `02` (460–463) defines family confidence as the average over tracked skills in that family (unpractised = `0`) and `combined` as the average of the three families. Most nodes have zero tracked skills in ≥1 family (1-char words: 0 Writing; grammar words: 0 Oral; `sound`: 0 Reading/Writing; `pattern`: 0 Writing; most `char`/`comp`: 0 Reading/Oral), yielding `0/0` (`NaN`) or capping `combined` at `1/3`–`2/3`.
  3. `04` (326) says `02`'s oral family averages only *practised* oral skills, contradicting `02` (461) where unpractised skills count as `0` (capping cold-checked `listen`-only words at `0.50 < spell_floor 0.85`).
  4. `02` (424, 831) credits *"A word or character, `write` → The same word, `read`"*, which is undefined when `char` spells zero (`子`) or multiple (`长`: `chang2`, `zhang3`) built words, and over-credits word meaning when `好` was written inside `你好`.
- **Fix:** Reconcile 1-char `write` ownership across `00`/`01`/`02`, average `combined` only over families with ≥1 tracked skill (or delegate 1-char word writing view to `char`), align `02` §4.8 and `04` §4.9 on unpractised skills, and tie `write → read` credit to the prompted node.

### `A4` — Missing `graph` and `learner` calls required across modules
- **Where:** `README` (384); `01` §1 (31), §2.4 (199–200), §3.2 (338–364), §3.3 (387); `02` §3.2–3.3 (125–156), §10 (1035); `03` §2.2 (97), §3.3 (154); `04` §3.2–3.3 (115–128).
- **Issue:**
  - `01` §3.2 has **no** functions for `in_domain` or `sub_domain` (`02` lines 116, 476, 595, 638, 700), **no** downward `kind_of` (`kinds` returns broader concepts, `02` line 475 needs narrower), **no** `tiers()` enumerator (`02` lines 477–479; `04` `spell_next`/`spell_candidates`), and **no** `form_of` / reduced-form accessor (`comp.full_form` is null when the full char is in Tier 1, breaking `02` line 565 and `04` lines 192, 252).
  - `02` §3.2 has **no** preference get/set commands (needed by `01` line 387 and `04` line 116 to check if the pinyin tool is on).
  - Caller lists omit required calls: `02` §3.3 omits `content_version`; `03` §3.3 omits `pieces` (leaving `stroke.part_path` for the 100 Tier-1 chars with one-off pieces unresolved in `ink_score`, where `03` line 97 expects `{ path, node, score }`); `04` §3.3 omits `node` and `tier_nodes` (needed for `word.zipf` sorting).
- **Fix:** Add domain, narrower-concept, `form_of`/reduced-form, and tier queries to `01` §3.2; add preference commands to `02` §3.2; update `§3.3` call lists and specify one-off piece handling in `03` `ink_score`.

### `A5` — Inherited readiness gaps omit `form_of` and `uses`
- **Where:** `00` §3 (118–126); `01` §3.2 (365), §4.7 (734–750); `02` §4.10 (565, 572, 587).
- **Issue:** `prerequisites` walks 5 edges (`built_from`, `spelled_with`, `said_with`, `uses`, `form_of`), but `01` §4.7 propagates `blocked` gaps across neither `form_of` nor `uses`. An unready `char:人` leaves `comp:亻` and `word:你:ni3` `ready = 1`, pulling unready `人` into a loop; a pattern with a ready phrase omitting an unready `uses` word stays `ready = 1` in `01` while `02` (572) never schedules it, locking Tier 2 closed.
- **Fix:** Propagate `blocked` gaps along `comp → form_of char` and `pattern → uses word` at build time and run time.

### `A6` — Loop item cost rule (`02` §4.10) omits hint concepts counted in `02` §4.20
- **Where:** `02` §4.10 (524–528) vs `02` §4.20 (813–818).
- **Issue:** `02` (524) defines brought nodes via `00` §3's five `needs` edges (which exclude `means`) plus the item's own concept—charging 2 meanings for `女` + `好`. The worked example (817) charges **3 meanings**, counting `char:子`'s hint `"child"`.
- **Fix:** Include unmet hint concepts of brought characters/parts in both brought nodes and Meaning cost.

### `A7` — Single cold-check pass on `check`-marked loop items leaves prerequisites unmet
- **Where:** `02` §4.4 (278–280), §4.5 (338–340, 347), §4.10 (531), §4.11 (618–628, 644), §4.20 (853–855).
- **Issue:** For a loop item at/below the oral or reading edge, `02` (854) asks *"one `listen` question, and if it passes, the lesson teaches only the characters"*. Yet `02` (347, 644) states one recognition pass (`guess_chance ≥ 1/12 > 0.01`) neither proves nor meets anything. With `listen` unproved and oral teaching skipped, `sound:ni2` and `sound:hao3` stay unmet, immediately re-queuing `你好` on the next loop (531).
- **Fix:** Require the opening cold check on a recognition side to reach `guess_left < 0.01` (two passes or a multi-item match) before skipping `teach`.

### `A8` — Phrase-loop `firm` requirement deadlocks non-reviewing learners and Tier 2
- **Where:** `02` §3.2 (128–131), §4.10 (572–589), §8.14 (961–965).
- **Issue:** `learner_propose` and `learner_request_loop` claim to return `all_met` *only* when no ready word or pattern is unmet, and Check 14 promises a learner who never reviews is never blocked. Once all ready Tier-1 words are met (no building-block loop possible) while ≥1 ready Tier-1 pattern is unmet (blocking Tier 2, line 587), a phrase loop requires every supporting word in a ready phrase to be `firm` (`confidence ≥ 0.70` right now). If a supporting word is `< 0.70`, neither loop kind can be built while `all_met` is false.
- **Fix:** Provide a fallback consolidation loop that re-firms blocking words when unmet patterns lack an all-firm phrase.

### `A9` — `rescore` cannot update or create `attempt_part` rows
- **Where:** `00` §6 (369–378); `02` §2.1 (67–77), §4.2 (211), §4.15 (711–713), §6 (879), §8.2 (910).
- **Issue:** `attempt_part` is immutable/append-only, and `rescore` has no companion `rescore_part` table. Scoring an initially `unscored` speech attempt later cannot add syllable scores, and rescoring a handwritten word (`你好`) updates `attempt` while leaving `whole = 1` direct tries (`char:你`, `char:好`) and component scores frozen at old values.
- **Fix:** Add an append-only `rescore_part` table read alongside `rescore` during replay.

### `A10` — Immutable `user.db` `meta` table conflicts with ID-free rule, duplication/import and migrations
- **Where:** `00` §6 (360), §8.1 (475); `02` §2.1 (67–74), §4.17 (735–739), §5 (863), §8.2 (910).
- **Issue:** `00` (360) says no record inside `user.db` carries `profile_id`, yet `02` (73) puts `profile_id` and `schema_version` in an immutable `meta` table. Duplicating or importing a colliding profile changes `profile_id` in `profile.json`, and `rusqlite_migration` updates `PRAGMA user_version`, making `meta` either stale or mutable.
- **Fix:** Keep `profile_id` only in `profile.json` and read schema version from `PRAGMA user_version` (or take `meta` out of the immutable `seq` tables).

### `A11` — Homographic parts (`阝` left/right, `月` moon/flesh) collide in IDs and `04` palettes
- **Where:** `00` §2.2 (75); `01` §4.3 (514–516, 540–543, 614), §6 (948), §8.4 (1028); `04` §4.4 (191), §6 (502).
- **Issue:** Mapping radical-block codepoints (`⻖`, `⻏`, `⺼`) to ordinary ideographs (`00` line 75; `01` line 541) collapses left/right `阝` back onto `U+961D` (`comp:阝`) and collides flesh-`月` with `char:月` (`U+6708`). If kept separate instead, `01` (614) marks them top stroke-lookalikes, so `04` §4.4 Rule 2 puts **two visually identical unlabeled `月` or `阝` tiles** in the same 8-tile palette. Also `01` (948, 1028) halts `build` on duplicate slots+pieces, whereas `04` (502) assumes such pairs exist at run time.
- **Fix:** Keep visual shapes unified per glyph (distinguishing role/hint on the `built_from` edge), or exclude homographic twins from co-appearing as distractors in `04`.

### `A12` — Four internal bugs in `04` Building (`attempt_id` seed, one-off `mixup`, `changes`, doubled tiles)
- **Where:** `00` §5.3 (228), §6 (335–337); `01` §4.3 (486); `02` §2.2 (106); `04` §3.1 (104), §4.3 (176), §4.4 (200–203), §4.6 (258, 268), §4.7 (282), §8 (533, 543).
- **Issue:**
  1. `build_begin(attempt_id, char)` seeds palette order by `attempt_id` *"so a second try sees the same palette"*, but tries 1–3 have distinct `attempt_id`s and share `question_id`.
  2. Wrong tile selections write one-off pieces (`piece:你:1`) into `02`'s `mixup(node_a, node_b, skill)`, violating the rule that one-off pieces have no node and no state in `user.db`.
  3. `changes` (268: *"piece placed over another in a filled slot, or arrangement chosen again"*) cannot occur because slots auto-fill in order (176) and keys only allow `Z` (`undos`) or `Shift+Z` (`restarts`).
  4. Guess chance `10 × 8 × 7 = 560` (258) assumes non-reusable tiles, making doubled-part Tier-1 characters (`朋`, `多`, `哥`, `回`, `比`) unbuildable unless tiles are reusable (`10 × 8 × 8 = 640`).
- **Fix:** Seed `build_begin` by `question_id`; skip `mixup` when either piece is `piece:*`; allow tile reuse across slots; remove or wire slot-overwrite UI for `changes`.

### `A13` — Inter-character `thinking_ms`, missing replay triggers and `README` build-order mismatches
- **Where:** `README` (354–363, 393); `00` §5.6 (292); `01` §4.7 (723–743); `02` §4.6 (370), §4.15–4.16 (715–729), §4.19 (772), §8.3 (914); `03` §4.9 (477–480).
- **Issue:**
  1. `02` (370) starts character `i`'s thinking time at `chars[i-1].done_at` (Shift tap), while `03` (478) starts it at character `i-1`'s last lift; word `active_ms` (`00` line 292) also folds inter-character pauses into working time.
  2. `02` (717) omits `preference_changed`, `restart` and `restart_cancelled` from full-rebuild triggers, breaking Check 3 (`incremental == full replay`) since settings apply retroactively (772).
  3. `README` builds Lesson Engine (step 3), Pad (step 4) and Map (step 5) before Reference Audio (step 6), though every word/sound/phrase/pattern is `ready = 0` without clips (`01` §4.7); `README` (393) also still says every character has components, a clip and an image.
- **Fix:** Align character thinking time on `done_at` and sum per-char `active_ms` for word working time; trigger full replay on model-setting changes and restarts; generate baseline clips in build step 1 and update `README` (393).

---

## 2. High-likelihood failure points (`B1`–`B9`)

### `B1` — `fsrs` `7.0.0` with 21-parameter FSRS-6 rounds `days_elapsed` internally
- **Where:** `02` §4.3 (245–257), §5 (860), §7 (902).
- **Risk:** `02` passes fractional days into 21-parameter FSRS-6 to model same-session repeats. In `fsrs` `7.0.0`, 21 parameters selects FSRS-6, which rounds `days_elapsed` to whole days internally during recall updates (`< 0.5` → `0`, `≥ 0.5` → `1`), while `FSRS::default()` selects 34-parameter FSRS-7. Only 34-parameter FSRS-7 preserves continuous fractional days (`stability_fast`).
- **Fix:** Start directly on the 34-parameter form (FSRS-7) in `fsrs` `7.0.0`.

### `B2` — Unsolvable prompts for homophonic grammar words (`的`/`得`/`地`) and reduced parts (`亻` vs `人`)
- **Where:** `00` §4 (168–176); `01` §3.2 (348), §4.5 (671), §4.7 (757–761); `02` §4.10 (567, 572), §4.13 (675), §9 (985).
- **Risk:** Grammar words are tested on `char`'s `write` in building-block loops *before* any phrase/pattern is eligible, with no picture, English or pinyin—playing `de5` cannot distinguish `的`, `得` and `地` (nor audio-only `ta1` for `他`/`她`/`它` without a picture). Likewise, reduced parts (`comp:亻`, `comp:氵`) inherit the exact same hint concept as `char:人`/`char:水` and have no audio clip, so asking `write` on `comp` alone from a picture cannot distinguish `人` from `亻`.
- **Fix:** Prompt `write` on homophonic grammar words only inside a phrase/blank context (or defer `write` recall to phrase loops), and visually frame `comp` prompts as a component slot inside a character box.

### `B3` — Handwriting scorer breaks on guided dot-initial chars, 1-stroke chars (`一`), stroke rescaling and `kuhn_munkres_min`
- **Where:** `03` §4.7 (344–348), §4.8 (373–404), §5 (565).
- **Risk:**
  1. Guided mode fits the character frame to *"strokes accepted so far"*: on the >25% of characters starting with a tiny dot (`氵`, `讠`, `宀`, `广`, `辶`, `字`, `家`, `说`, `请`, `高`, `文`, `六`) or a flat horizontal (`二`, `三`, `十`, `大`), fitting scale to Stroke 1 wildly distorts Stroke 2's expected position.
  2. Recalled 1-stroke chars (`一`, `乙`) scale any short horizontal scratch (`> 1/32`) up to 1.0× `一`.
  3. Step 5 (402) checks `length_min..length_max` *after* scaling the single stroke, making relative length tautologically ~1.0 and unable to separate `土` vs `士` in Step 5.
  4. In `(W + R) × (R + W)` dummy padding, unmatching a pair costs `2 × miss_cost` (not `miss_cost`), and `i64::MAX` / `i32::MAX` for forbidden pairs (`> place_max`) panics with integer overflow in `pathfinding::kuhn_munkres_min`.
- **Fix:** Regularize guided-mode scale toward the pad square until strokes span sufficient 2D extent; check stroke length in the character's fitted frame (with an absolute length floor for 1-stroke chars); use a finite sentinel (`> 2 × miss_cost`) in `kuhn_munkres_min`.

### `B4` — AppKit `appkit-touch` has zero pre-click force; `CGWarp` Y-flip and cursor-hide race traps
- **Where:** `03` §4.1 (177–212), §4.6 (299–312), §5 (560), §6 (575).
- **Risk:** macOS `NSEventTypePressure` only fires at `stage ≥ 1` (after a physical click), so no-click writing (`stage = 0`) never produces Force Touch pressure, and calling `[event pressure]` unguarded on touch `NSEvent`s returns dummy constants or throws `NSInternalInconsistencyException`. Also `CGWarpMouseCursorPosition` uses top-left Quartz global coordinates (with a default 250 ms event-suppression window unless zeroed) vs bottom-left AppKit coordinates, and `CGDisplayHideCursor` is connection-scoped (startup restore is a no-op, while intra-process `Escape` + `focus` races permanently hide the cursor unless guarded).
- **Fix:** Guard pressure reads by `NSEventType` and expect `force = null` on `appkit-touch`; convert AppKit→Quartz global Y via primary screen height and zero `CGEventSourceSetLocalEventsSuppressionInterval`; guard cursor hide/show with an atomic boolean.

### `B5` — Erhua (`儿`), normalised finals, sandhi-only `sound:ni2` and tone cross-checks break `build` and `spell`
- **Where:** `01` §4.8 (771–812); `04` §4.10–4.11 (345–401).
- **Risk:**
  1. Tier-1 erhua words (`这儿`, `那儿`, `哪儿`, `一点儿`, `一会儿`, `玩儿` — `na3 r5` in CEDICT, `nar3` in HSK) fail `01` (800–811) syllable splitting (`r5` has no final; `-r` finals unmodelled), stopping `build`—or if split into `zhe4 er5`, make speech scoring demand two syllables instead of one rhotic syllable.
  2. `01` normalises `you`/`liu` → `iou`, `wei`/`gui` → `uei`, `ju`/`nü`/`yu` → `v`, `y`/`w` → `initial = ""`. Tracking/scoring `04`'s `spell` on normalised fields unlocks `有` (`yǒu`) from `六` + `一` before `y`/`ou` is shown and accepts illegal pinyin (`liou`, `guei`, `jv`, `yv`).
  3. `你好` creates `sound:ni2`, which no Tier-1 word writes in dictionary pinyin (`ní`); once `n`, `i` and tone 2 are shown elsewhere, `04` §4.11 asks the learner to spell `ní` right after teaching `你好` = `nǐ hǎo`.
  4. Left-to-right 3rd-tone sandhi turns `[我][很][好]` into `wo2 hen2 hao3` (disagreeing with `pypinyin`'s `wo3 hen2 hao3`), and `一` before neutral `个` (`ge5`, underlying 4th) yields `yi4 ge5` instead of `yi2 ge5`, creating widespread `tones` gaps.
- **Fix:** Model rhotic finals in `phonology.toml`; separate surface orthographic onset/rime from phonological `initial`/`final` in `04`; restrict `spell` questions to citation syllables attested in spelled words; handle underlying tone before neutral tone for `一`/`不` and accept valid 3rd-tone bracketings.

### `B6` — Fluency math: negative thinking time on mid-clip answers and exponential `pace_record` lock-out
- **Where:** `00` §5.6 (290–293); `02` §4.6 (351–399).
- **Risk:** Answering before an audio clip finishes yields `thinking_time = first_action_ms - prompt_ms < 0`; at the 20th percentile (`fluent_percentile = 20`), `fluent_thinking_time` for 0-work-unit skills (`listen`, `speak`) drops `≤ 0`, dividing by zero or inverting `pace_ratio`. Separately, doubling `pace_record` every `30` days (`fluent_count = 0`) reaches `4096×` after a 1-year break; under EWMA (`fluency_smoothing = 0.4`), even 10 consecutive instant `easy` answers leave `pace_record ≈ 25` (`fluency ≈ 0.04`), permanently blocking `firm`.
- **Fix:** Floor `thinking_time` and `fluent_thinking_time` at a positive minimum (e.g. `150 ms`), and cap decayed `pace_record` (e.g. at `4.0`–`5.0`) before blending new observations.

### `B7` — Cold-check "shown" revert breaks taught dependents; allowance recall stalls or multi-steps
- **Where:** `00` §1 (30); `02` §4.3 (251), §4.4 (317), §4.5 (332–346), §4.9 (499–506), §4.12 (654).
- **Risk:** Proving `好` cold in session 1 marks `女` met (*shown*) without proving `女` directly; if a loop then teaches `她` (skipping `女`) and the learner fails `好` before session 2, `女` reverts to unmet—leaving taught `她` with an untaught unmet prerequisite, while unmet `好` (`status = learning`) still enters Due review (251, 654; note `00` line 30 also requires `met` for `Unsettled` while `02` line 317 omits it). Meanwhile `Recall` (499) counts only tries *outside* the introducing loop on the 30 most recently *taught* nodes: consecutive loops without review produce zero new observations (either flooring immediately or re-applying a stale `< 0.80` penalty every loop), and heritage learners whose oral side is always `check`ed have an empty taught oral set.
- **Fix:** Keep prerequisites met while any taught dependent needs them, gate Due review and `Unsettled` on `met`, and adjust allowances only when new post-loop observations arrive (including `shown` nodes).

### `B8` — Make Me a Hanzi `？` placeholders and strict 2-of-3 sense matching stall solo Tier-1 builds
- **Where:** `01` §2.3 (106, 129–142), §4.3 (475–492), §4.5 (635–643).
- **Risk:** Make Me a Hanzi `dictionary.txt` uses fullwidth `？` (`U+FF1F`) for unencoded components inside valid IDS strings (`⿱逢？`): under `01` §4.3, `？` either fails stroke-count matching (turning all unencoded parts into loose strokes and leaving `registry/components.tsv` unused) or, if unfiltered before Rule 4, merges unrelated `？` branches across characters. In `resolve senses`, requiring CC-CEDICT's *first* gloss (often surnames/variants or `"to …"` phrases) to match COW 1.1 (10–30 synsets on common verbs) or ARASAAC leaves a high share of Tier 1 blocked on `concept` gaps that the non-Mandarin-speaking curator (129) cannot resolve.
- **Fix:** Handle `？` explicitly in IDS parsing (via stroke-geometry matching or CHISE IDS), and match normalized non-surname CEDICT glosses across top senses rather than first-gloss string equality.

### `B9` — Physical-key `/` collision with `z` on Dvorak, `Option + Tab` ambiguity and WKWebView IME
- **Where:** `04` §4.12 (420), §4.13 (433–447).
- **Risk:** Reading `/` ("don't know") by physical position (`event.code === "Slash"`) in typing mode makes pressing the letter `z` on Dvorak (and characters on several non-US layouts) immediately submit `"don't know"`. In `04` (420), *"Shift with Tab goes back. Option with Tab does the same, as on macOS"* implies reverse order, whereas macOS's Pinyin IME uses `Option + Tab` to cycle tones **forward**. Finally, third-party CJK IMEs on macOS WKWebView can still emit `keyCode = 229` on non-editable elements, triggering the physical-position fallback (443) and silently forcing QWERTY.
- **Fix:** Match `"don't know"` in typing mode by produced character (or a non-character shortcut) rather than physical `Slash`, state explicitly that `Option + Tab` cycles tones forward like `Tab`, and guard `keyCode === 229` / composition events explicitly.

---

## 3. Post-fix cross-check and follow-up issues (`C1`–`C8`)

Cross-checked against `README.md`, `00-contracts.md`, `01-knowledge-graph.md` (Revision 8),
`02-learner-model.md` (Revision 5), `03-writing-pad.md` and `04-character-input.md`.

### 3.1 Verification of `A1`–`A13` and `B1`–`B9`

- **Cleanly closed (10/22):** `A1` (`01` 890–901, 1130–1132), `A5` (`01` 764–776), `A7` (`02` 656–662, 897–900, 1007–1009), `A10` (`02` 70–84), `A13` (`README` 355–357, 396–399; `00` 302; `02` 383–388, 759–762; `03` 492, 505–510), `B1` (`02` 252–266, 906–909), `B4` (`03` 185–193, 212–225, 622), `B6` (`02` 364–366, 416–421, 833), `B8` (`01` 479–481, 652–655), plus the core mechanics of the remaining 12 items.
- **Substantively fixed with residual or newly introduced edge cases (12/22):** `A2` (`→ C5`), `A3` (`→ C8`), `A4` (`→ C3, C8`), `A6` (`→ C3`), `A8` (`→ C1`), `A9` (`→ C6`), `A11` (`→ C3`), `A12` (`→ C1, C8`), `B2` (`→ C2, C5`), `B3` (`→ C4`), `B5` (`→ C7`), `B7` (`→ C8`), `B9` (`→ C1`).

### 3.2 Follow-up issues (`C1`–`C8`)

### `C1` — Stale acceptance checks contradict the new rules
- **Where:** `02` §8.12 (1000–1002) vs §8.14 (1014–1016); `04` §2.1 (69), §8.2 (561–564), §8.12 (588–589).
- **Issue:**
  1. `02` Check 12 (1000–1002) still asserts unconditionally *"No phrase is offered that contains… a word that is not firm for reading other than its one new thing"*, directly contradicting §4.10 Refreshers (612–615) and Check 14 (1014–1016).
  2. `04` Check 2 (562–563) still asserts *"The same attempt ID gives the same palette and order"*, though `build_begin(question_id, char)` (104, 203) now takes `question_id`.
  3. `04` (69) still says `steps` is *"where changes of mind are read from"* after `changes` was dropped (272), and Check 12 (588) assumes letters always arrive under a Chinese IME without allowing the §4.13 (472–475) stop-and-notice path.
- **Fix:** Qualify `02` Check 12 for refreshers; change `"attempt ID"` to `"question ID"` in `04` Check 2; update `04` (69) to `undos`/`restarts` and allow the IME notice path in `04` Check 12.

### `C2` — In-tier squeezed forms (`comp:亻`, `comp:氵`) enter `Ahead` cold checks and cap at `0.375` confidence
- **Where:** `00` §4 (179–181); `01` §4.7 (797–798); `02` §4.4 (312), §4.7 (466), §4.8 (476, 495–497), §4.10 (602), §4.12 (698).
- **Issue:** Squeezed forms whose full character is in Tier 1 (`comp:亻`, `氵`, `扌`, `忄`, `讠`, `钅`, `饣`) are now never asked on their own, yet are not shape-only pieces. With zero direct tries: (1) once indirect `write` credit reaches `0.3`, their status becomes `inferred` (*"awaiting a direct check"*), queuing impossible direct cold checks in Section 4 `Ahead` (`02` line 698 — same risk for shape-only pieces unless filtered); (2) with `p = 0` and `f = 0.5`, even `x = 1.0` caps adjusted memory at `0.50` and map confidence at `0.50 × 0.75 = 0.375` forever without the shape-only mark (495).
- **Fix:** Filter `Ahead` cold checks to nodes askable on their own, and return non-askable squeezed forms with an indirect-credit mark like shape-only pieces (or borrow from host/full-form writing) in `02` §4.8.

### `C3` — New `edge.hint` column lacks a curation column, a `graph` getter, and coverage on already-met parts
- **Where:** `01` §2.3 (114–116), §2.4 (279), §3.2 (345–349), §4.3 (520–525); `02` §4.10 (556–559).
- **Issue:**
  1. `01` added `edge.hint` on `built_from` (e.g. `char:月` as flesh in `脑`/`胖`, left vs right `comp:阝`), but `parts(id)` (345) returns only `(path, role, sound_match)` and `hint(id)` (349) takes only `node_id`, leaving `edge.hint` unreadable outside `content.db`.
  2. `01` (524) relies on *"a curation line"* when the piece is not the host's indexing radical (e.g. `月` in `明`, `有`, `朋友`, `能`), yet neither `hints.tsv` (114) nor `formation.tsv` (116) can key on `(char, path)`.
  3. `02` (557) charges *"the concepts its brought characters and parts hint at"*: if `char:月` was already met as `"moon"`, teaching `脑` or `胖` later does not bring `char:月`, so `edge.hint` (`"flesh"`) is neither brought nor charged.
- **Fix:** Return effective `hint` from `parts(char_id)`, add per-slot hints to `formation.tsv` (or `char, path` to `hints.tsv`), and include unmet `edge.hint` concepts of brought characters in `02` §4.5 and §4.10.

### `C4` — `frame_min_extent = 0.3` ("in either direction") breaks half-size flat and narrow multi-stroke characters
- **Where:** `03` §4.7 (359–364), §4.8 Step 2 (395–399), §4.11 (544), §8.6 (655–657).
- **Issue:** `03` (396) skips rescaling whenever ink spans `< 0.30` of the square *"in either direction"*. Flat characters (`二`: reference Y span `~0.40`) and narrow characters (`日`, `月`, `目`, `卜`, `亻`: reference X span `~0.35–0.45`) written at half size span `0.17–0.22 < 0.30` on their shorter axis, keeping them unscaled at `0.5×` against the `1.0×` reference—failing Check 6 (*"Half size and moved to a corner: the same result"*) and preventing Guided Mode (360) from refitting narrow characters.
- **Fix:** Require `max(x_span, y_span) >= frame_min_extent` when `strokes >= 2` (isotropic diagonal/max-extent scaling), keeping the no-rescale + `length_floor` rule for 1-stroke (or single-axis collinear) cases.

### `C5` — Stale `"grammar words"` filter in `02` §4.10, unfillable no-mic grammar check and missing File 07 phrase-write hook
- **Where:** `README` (359–363); `00` §4 (106, 178); `01` §4.5 (663); `02` §4.10 (601, 604–607), §9 (1030–1040).
- **Issue:**
  1. `02` (606) requires only that a pattern's *"own grammar words are met"*. Since `uses` now also targets ordinary words (`是`, `有`, `想`, `去`), an unmet `uses` word (`想`) brings an unmet character into a phrase loop, violating line 604 (*"It introduces no character"*).
  2. With grammar-word `write`/`assemble` forbidden outside phrases (601), a 1-char grammar word has only `read_aloud` outside phrases—leaving `02` (1036: *"a way to check a grammar word's form without the microphone"*) with no tracked skill to score (including in `README` Build Steps 3–5 before Step 6 speech scoring).
  3. `02` §9 omits carrying forward a phrase-cloze handwriting/building exercise to File 07 so `char:吗`/`的`/`得`/`地` can be tested inside phrases.
- **Fix:** Change `02` (606) to *"whose own `uses` words are met"*; carry forward phrase-cloze writing/building for grammar words in `02` §9 and clarify no-mic behaviour for `吗` prior to phrases.

### `C6` — `rescore` and `rescore_part` lack a `rescore_id` foreign key
- **Where:** `00` §6 (380–393); `02` §4.15 (752–755).
- **Issue:** `rescore_part` has the same fields as `attempt_part` (keyed on `attempt_id`), and `rescore` defines no `rescore_id`. Rescoring the same attempt twice (e.g. scorer `1.1`, then `1.2`) leaves two batches of `rescore_part` rows sharing one `attempt_id` with no foreign key tying each batch to its `rescore` row.
- **Fix:** Add `rescore_id` (or `rescore_seq`) to both `rescore` and `rescore_part` in `00` §6.

### `C7` — Erhua `word.reading` (`"na3 r5"`) vs `sound:nar3` breaks `pinyin(word)`, `spell` eligibility and IME typing
- **Where:** `01` §2.4 (226), §4.8 (854–859, 873); `04` §4.11 (410–415), §4.12 (452).
- **Issue:** `01` joins `r5` onto the preceding syllable for `sound:nar3` and `spoken_reading`, while `word.reading` keeps `"na3 r5"` and `pinyin(word)` formats `word.reading` syllable by syllable (`"nǎ"` + `"r"` instead of `"nǎr"`). That prevents `sound:nar3` from matching `04` (413: *"appears, exactly as written, in a word whose spelling has been shown"*), and in `04` §4.12's candidate bar standard desktop IMEs type `naer`/`zheer`/`yidianer`, which fails prefix matching against `"nǎr"` alone.
- **Fix:** Join `r5` in `pinyin(word)` (`"nǎr"`) and accept both `nar` and `naer` in `04` §4.12's candidate bar.

### `C8` — Four small cross-module loose ends
- **Where:** `01` §3.2 (365); `02` §4.5 (340–342), §4.8 (488–490), §4.13 (724); `04` §3.3 (124–126).
- **Issue:**
  1. `02` (340–342) says teaching an item *"presents everything the item needs, including nodes that were already met by being shown"*; clarify this stamps `introduced` (or shows structure briefly) rather than running full beginner trace/guided steps on already-proved prerequisites.
  2. `02` (488–490): specify that `char` borrows reading/oral only from its *met* 1-char words (ignoring unmet `zhang3` on `长`), and clarify 1-char word writing when proved cold via `listen` (`char` still unmet).
  3. `02` (724) should mirror `04` (287) in skipping `mixup` writes when either piece is `piece:*`.
  4. `01` `phrase(id)` (365) should return `spoken_reading` and `spoken_alt` for File 06, and `04` §3.3 (124) should list `tiers` alongside `tier_nodes`.

