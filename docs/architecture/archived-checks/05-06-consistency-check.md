# 05–06 Consistency and failure-point check

Audit of [05-reference-audio.md](../05-reference-audio.md) and
[06-pronunciation-scoring.md](../06-pronunciation-scoring.md) against [README.md](../README.md) and
[00-contracts.md](../00-contracts.md) through [04-character-input.md](../04-character-input.md)
(at `01` Revision 11 and `02` Revision 8).

---

## 1. Specification inconsistencies (`E1`–`E6`)

### `E1` — One-syllable neutral-tone grammar words (`吗`, `的`, `了`) cannot run `read_aloud` in building-block loops
- **Where:** `00` §4 (148, 158, 642); `02` §4.10 (646–650, 708, 739); `05` §3.3 (235), §4.1 (271), §4.2 (301–307); `06` §4.4 (338–342), §4.7 (445–449).
- **Issue:** `02` (708, 739) practises and checks a grammar word's `read_aloud` in its building-block loop before any phrase loop. However, `05` (271, 304) gives 1-syllable neutral-tone words (`吗`, `的`, `了`) no clips of their own—only 2-syllable `sound` frames whose carrier is a *sound* (bringing 0 characters, `02` line 649)—and `06` (341, 446–449) can only align and score a neutral syllable against a preceding spoken carrier syllable. In `read_aloud` (written prompt, no audio played), showing `吗` alone gives no carrier to speak (failing `06` alignment and length ratio), while showing `<carrier char> + 吗` would display an unmet character (`00` line 642). Also `05` (235) states `audio_prompt` returns usable frames *"for a neutral-tone sound"*, omitting 1-syllable neutral-tone *words*.
- **Fix:** Defer scored `read_aloud` on 1-syllable neutral-tone words until a phrase (or a carrier word whose character is already met) is available—making building-block speech for `吗` an uninterpreted frame repeat (`practice`)—and update `audio_prompt` (`05` line 235) to return frames for 1-syllable neutral-tone words too.

### `E2` — Three `score = null` states (`service_down`, `unusable`, `unsure`) are conflated in service-recovery rescoring and cold checks
- **Where:** `00` §6 (401–405); `02` §4.2 (229), §4.11 (801–806, 831); `06` §2.3 (104), §4.3 (300, 313), §4.6 (395–400), §4.8 (473–477), §4.11 (543, 566–568).
- **Issue:** `06` stores `score = null, correct = null` for (1) `unsure` ("can't tell" from `speech.say`, including a new learner's first ~12 first-tone and low third-tone answers while provisional), (2) `unusable` after `retake_max` failed takes judged in the Rust core without calling `speech.say` (`scorer` also `null` unless stamped), and (3) unscored attempts when the speech service is down or times out. Under `06` (567), when the service next comes up the core scores stored unscored attempts via `learner_record_rescore`: unless `service_down/timeout` is distinguished from `unusable` and `unsure`, recovery either re-scores `unsure`/`unusable` attempts in an infinite loop (triggering full `user.db` rebuilds) or sends `unusable` noise takes to `speech.say`. Also `02` (831: `learner_cold_check`) defines pass and failure outcomes only, leaving `unsure` (`correct = null`) unhandled on cold checks.
- **Fix:** Stamp `unusable` attempts in `scorer`/`detail` (e.g. `scorer = "speech.gate"`, `verdict = "unusable"`), restrict automatic service-recovery rescores to rows with `scorer = null`, and specify how `learner_cold_check` treats an `unsure` spoken answer.

### `E3` — Missing `learner` crate queries for `attempt_id`, historical `calibration_id`, pending rescores and `read_aloud` reference clips
- **Where:** `00` §5.1 (230–233), §6 (396, 407), §8 (516); `02` §3.2 (131–153), §3.4 (178); `06` §2.3 (113), §3.1 (169–170), §3.4 (223–228), §4.4 (338–340), §4.11 (567), §4.12 (597).
- **Issue:**
  1. Captures live in `captures/YYYY/MM/{attempt_id}.flac` (`00` line 516, `06` line 201), and `user.db` is owned solely by `02`. Yet `voice_play(attempt_id)` (`06` line 170), `voice_feedback(attempt_id)` (169) and `media://capture/{attempt_id}` (597) take only `attempt_id`, while `02` §3.2 exposes neither `learner_attempt(id)` nor a query for pending `service_down` attempts (`06` line 567).
  2. `02` (147: `learner_calibration()`) returns only the *newest* calibration, whereas rescoring old attempts (`00` line 231, `02` line 178) needs the calibration matching `attempt.calibration_id`.
  3. In `read_aloud`, no clip plays in `attempt.prompt` (`06` line 339), so the reference clip (`audio_model`) is recorded only in `attempt.detail.reference` (113)—which is `null` when the speech service is down, leaving recovery rescoring with no reference clip to align against.
- **Fix:** Add `learner_attempt(id)`, `learner_calibration(id?)` and a pending-unscored speech query to `02` §3.2 (and `06` §3.4), and record the `reference` clip ID in `attempt.prompt` (or `attempt`) even when `read_aloud` played no prompt clip.

### `E4` — Build-order dependency inversion between Step 1 (`05` checked clips) and Step 6 (`06` `speech/` service)
- **Where:** `README` §Build order (428–440) vs `05` §5 (762) and `06` §4.11 (573–577).
- **Issue:** `README` Step 1 requires *"a first set of checked clips… nothing after this step can run without them"*, while putting Module 06 (`speech/` / tone scoring) in Step 6. Per `05` (762) and `06` (573–577), `clips check` in Step 1 runs pitch and forced-choice checks by starting `06`'s `speech/` service (`clip_tone` and `clip_choose`).
- **Fix:** Move the `speech/` service's shared tracker and band checker (`clip_tone`, `clip_choose`) into Build Step 1 alongside clip generation, leaving microphone capture and `speech_score` for Step 6.

### `E5` — Spoken phrases in `06` lack a matching `pattern` skill in `00` §4 or indirect-evidence rule in `02` §4.7
- **Where:** `00` §2.1 (69), §4 (162); `02` §4.7 (481); `06` §2.3 (99, 131–133), §4.4 (341), §4.7 (447).
- **Issue:** `06` (99, 131) defines scoring and `speak` `attempt_part` rows *"for each judged syllable of a word or phrase"*, but phrases are not nodes (`00` line 69), `pattern` tracks only `listen` and `read` (162), and `02` §4.7 (481) limits phrase indirect credit to `listen` and `read`. If a phrase is spoken to test a single word inside it (e.g. `word:吗:ma5`'s `read_aloud` inside `你好吗` with `asked = [2]`), `06` §4.4 (341) and §4.7 (447) need to generalize frame carrier-length scoring to multi-word phrases so the preceding phrase syllable (`hao3`) serves as `ma5`'s length reference while emitting parts only for `asked`.
- **Fix:** State in `06` §2.3/§4.4 and `02` §4.2/§4.7 whether whole-phrase speaking is `practice`-only or tests a target word inside the phrase (using the preceding phrase syllable as neutral-tone length reference).

### `E6` — Flagged clips/pictures lack a pending-flag marker, plus two remaining `01`–`02` edge cases (`D1`, `D2`)
- **Where:** `01` §2.3 (125–126), §3.1 (339), §4.7 (791–792, 830, 849–851); `02` §4.10 (733, 742–743); `05` §2.2–2.3 (100–115, 128–145), §6 (784).
- **Issue:**
  1. `05` (784) requires a lesson-flagged clip (`learner_flag`) to return to both `review clips` and `review clips --speaker` while **staying `approved` and in use** until decided, yet neither `data/clips/index.sqlite` (`05` lines 100–115) nor `curation/clips.tsv` (`clean`/`not_clean`/`pass`/`wrong`) has a field to queue a flag without revoking `approved` (same for `pictures.tsv` in `01`).
  2. Still open from the `00`–`04` pass: (`D1`) `origin = hint` concepts in `01` (791, 849–851) with zero approved pictures still activate standalone `read`/`write` questions on clip-less parts, leaving nothing to render; (`D2`) multi-character grammar words (`因为`, `虽然`, `已经`) in phrase gaps (`02` line 743) should target `word.write` (with `whole = 1` char parts) rather than a single `char`, and prefer `write` over `assemble` until `write` is firm (line 733).
- **Fix:** Add a `flagged` marker in `index.sqlite` / `stage.db` cleared on the next post-flag decision; gate active hints in `01` on the hint concept having ≥1 approved picture; target `word.write` for multi-char grammar words in `02` §4.10.

---

## 2. High-likelihood failure points (`F1`–`F6`)

### `F1` — Pressing Replay while `voice_begin` is open records the speakers and self-scores the reference clip
- **Where:** `05` Decisions (27), §4.10 (658–666); `06` §3.1 (162), §3.5 (236–239), §4.1 (248–256), §4.2 (268–270).
- **Risk:** `06` (268) opens the microphone automatically as soon as the prompt clip finishes, on the raw hardware audio unit with echo cancellation explicitly disabled (250) and built-in MacBook speakers/mic by default (254). `05` (27, 658) allows pressing Replay at any time while answering (switching from `natural` to `careful` on the 2nd replay). Playing a replay while `voice_begin` is open records the reference clip off the speakers straight into the microphone—aligning against itself with `align_cost ≈ 0` and scoring `right` (while leaving `voice_begin`'s `reference` pointing at the old `natural` clip if the 2nd replay slowed down).
- **Fix:** Pressing Replay during an open recording must abort/discard the open buffer, keep the mic closed until the replay clip finishes, and re-open `voice_begin` with the newly played clip as `reference`.

### `F2` — Shared tone-band and scale flaws (`214` Tone 3 passes as Tone 2, steep Tone 4 passes as half-Tone 3, provisional `scale: null` lacks width, log-Hz unstated)
- **Where:** `05` §4.5 (377–398), §4.12 (699), §4.13 (720); `06` §2.3 (123), §3.3 (204, 218), §4.6 (367–399), §4.7 (415–438), §4.16 (670).
- **Risk:**
  1. `judge_from = 0.30` (`05` line 699, `06` line 651) discards the initial falling onset of a dipping-rising `214` citation third tone (`hǎo` said alone, `05` line 720). Over `[30%..100%]`, a `214` contour bottoming at `1.1` around `45%` of the syllable (`21%` of the judged stretch) and rising to `3.6` satisfies every Band 2 condition (`rise = 2.5 ≥ 1.0`, `end = 3.6 ≥ 3.0`, `min_pos = 0.21 ≤ 0.50`) with margin `+0.60`, beating Band 3 (`+0.25` when `45%` is `≤ 2.0`) by `> near_best (0.25)`—failing `05`'s swapped-tone check, marking valid learner imitations `unsure`/`wrong`, and leaving `06` (123) `rises_late` unreachable.
  2. Non-final Tone 3 (*"middle value ≤ 2.0"*, `05` line 396) has no peak/range cap, so a steep Tone 4 (`3.6 → 0.6`) passes it; also `05` (392, 396) uses *"middle value"* (median) while `06` (416) computes *"mean"*.
  3. Sending `"scale": null` when provisional (`06` line 218) omits `scale_below`/`scale_above` needed to measure Tone 2/4 rises and falls in semitones (394) and leaves `curve` (115) unanchored on `0..5`.
  4. Mapping `[low_hz, high_hz] → [0, 5]` does not explicitly specify linear-in-semitones (log-Hz): on `93–131–185 Hz` (`06` line 670), linear-Hz places `131 Hz` at `2.07` instead of `2.50`.
- **Fix:** Add a low-dip exclusion to Band 2 (e.g. `lowest ≥ 1.5` or `share_below_2.0 < t3_low_share`, triggering `rises_late`), bound peak/range on non-final Tone 3, standardize median vs mean, pass native semitone width when provisional (anchoring display curves on utterance median = `2.5`), and state log-Hz scaling in `05` §4.5 and `06` §4.6.

### `F3` — Silence trimming in `05` §4.8 invalidates raw engine `spans`; Kokoro v1.1-zh needs Bopomofo tokens and aligner spans
- **Where:** `05` §2.2 (110), §3.2 (220–230), §4.5 (382–384), §4.8 (570–572), §5 (750, 756).
- **Risk:**
  1. `05` §3.2 (226) collects syllable `spans` on the untrimmed `raw/*.wav`, then §4.8 (570–572) trims silence to `lead_ms = 60 ms` and `tail_ms = 120 ms` when writing `store/*.flac` and copies `spans` to `content.db`. Without subtracting the trimmed leading offset, all syllable boundaries in `05` and `06` are shifted by the raw TTS pre-roll.
  2. `Kokoro-82M-v1.1-zh` ONNX accepts `misaki[zh]` Bopomofo + sibilant token IDs rather than pinyin strings (its adapter must map `01`'s sandhied syllables directly to Bopomofo tokens without running `misaki`'s character G2P/sandhi, and must use the `float32` `speed` export rather than the `int32` export that truncates `0.8` to `0`) and outputs only `waveform` with no syllable `spans`—meaning generated multi-syllable clips also require the forced aligner (`05` line 383), contradicting `05` (756) that losing the aligner drops only extra human clips.
- **Fix:** Re-base engine `spans` after §4.8 trimming (or align on processed `store/*.flac`), document the direct pinyin→Bopomofo token mapping in the Kokoro adapter, and update `05` §5's aligner fallback.

### `F4` — Retaken spoken answers (`retakes > 0`) inflate `first_action_ms` and distort fluency
- **Where:** `02` §4.2 (249–250), §4.6 (402); `06` §3.1 (165), §4.2 (288), §4.3 (311).
- **Risk:** When `voice_retake()` re-records a noisy/clipped take under the same `attempt_id`, measuring `first_action_ms` from the original prompt start (`06` line 288) charges Take 1 and the retake notice as hesitation (grading a brisk Take 2 `hard`, while also giving a vocal rehearsal on Take 1).
- **Fix:** Treat attempts with `retakes > 0` like `interruptions > 0` in `02` §4.2 (keep correctness, grade a correct answer `good`, and record no fluency observation).

### `F5` — Two-syllable frames (`"wǒ ma"` / `"tā de"`) on 1-character words (`吗` / `的`) and 300 ms careful pauses in DTW
- **Where:** `02` §4.10 (646–650); `05` §4.2 (304–307), §4.4 (359–366), §4.13 (741–743); `06` §4.4 (329–337).
- **Risk:** Playing a 2-syllable frame (`"tā de"` after bringing isolated `sound:ta1` with no meaning) while showing only `的` or `吗` with no pinyin or English makes the character sound two-syllable to a beginner unless File 07 visually separates/dims the carrier syllable. Separately, in careful phrases with rule-inserted `300 ms` silence pauses (`05` §4.4), `06` §4.4's spectral DTW can fail `align_cost_max` when a learner speaks smoothly without pausing 300 ms unless inter-span silence gaps (`reference.spans`) are excluded or free-warped.
- **Fix:** Carry forward carrier-vs-target visual framing of neutral frames to File 07, and exclude inter-span silence pauses from `align_cost` in `06` §4.4.

### `F6` — Custom `media://` URI scheme CORS for Web Audio `fetch` and host-vs-path asymmetry
- **Where:** `00` §9 (581); `05` §3.3 (244), §4.11 (678); `06` §4.12 (597).
- **Risk:** `05` (678) fetches clips into Web Audio from origin `tauri://localhost` via `media://{asset_id}` (`asset_id` in URL **host**) and `media://capture/{attempt_id}` (`"capture"` in host, ID in **path**). In Tauri 2 on macOS `WKWebView`, `fetch()` to a custom scheme is cross-origin and fails unless the Rust protocol handler returns `Access-Control-Allow-Origin`, and using a uniform path layout (`media://localhost/asset/{asset_id}` and `media://localhost/capture/{attempt_id}`) matches Tauri 2's cross-platform URI convention.
- **Fix:** Use a uniform `media://localhost/...` path form and specify `Access-Control-Allow-Origin` on the Rust URI scheme handler.

---

## 3. Post-fix cross-check and follow-up issues (`P1`–`P4`)

Cross-checked against `README.md`, `00-contracts.md`, `01-knowledge-graph.md` (Revision 11),
`02-learner-model.md` (Revision 8), `05-reference-audio.md` and `06-pronunciation-scoring.md`.

### 3.1 Verification of `E1`–`E6` and `F1`–`F6`

- **Cleanly closed (10/12):**
  - `E1` (`02` 715, 746–750; `05` 236; `06` 444–447): 1-syllable neutral-tone grammar words (`吗`, `的`, `了`) use uninterpreted frame repeats (`practice`) in building-block loops until a met carrier character or phrase exists, and `audio_prompt` returns frames for 1-syllable neutral-tone words (minor carrier-string caveat in `P4`).
  - `E2` & `E3` (`00` 401; `02` 147–149, 847–849, 1168–1169; `06` 131, 287–297, 394–396, 430–434, 735–739): added `learner_attempt(attempt_id)`, `learner_calibration(id?)` and `learner_unscored(capture_kind)` (strictly attempts with no scorer named and not `"don't know"`); `attempt.prompt` records `reference` even on clip-less `read_aloud`; FLAC `FAULT` tags let `speech.say` stamp `unusable` once so recovery never loops; unscored spoken cold checks settle nothing; elapsed `ms` moved out of `detail` for byte-identical replay.
  - `E4` (`README` 442–447; `06` 953–956): Build Step 1 includes `speech/`'s shared pitch trackers, tone bands, forced choice and service.
  - `E5` (`02` 1280–1283; `06` 160–163, 440–443): phrases are never standalone subjects of spoken questions (either `practice` or testing one word's `asked` syllables inside the phrase, measuring neutral length against the preceding phrase syllable).
  - `F1` (`05` 678–680; `06` 209, 335–343, 969–971): `voice_hold` closes the raw mic before any replay, `open_guard_ms` (`80 ms`) skips room ring-down, and `voice_begin` re-opens with the newly played clip as `reference`.
  - `F3` (`05` 111, 392–393, 588–589, 612–614, 777–779, 888–890; `06` 897): raw engine `spans` shift by the trimmed front offset (`lead_ms`), aligner scope covers span-less generated multi-syllable clips, and GPL `parselmouth` stays isolated in its pipeline-only environment.
  - `F4` (`00` 324; `02` 261–262, 1170–1171; `06` 372): `retakes > 0` sets timing aside like `interruptions > 0` (graded `good`, no fluency observation).
  - `F5` (`README` 369–371; `06` 423–425, 996–997, 1117–1120): carrier-vs-target visual framing carried to File 07, and spectral DTW strips silence stretches so 300 ms careful-phrase pauses cost nothing.
  - `F6` (`00` 596; `05` 245–248, 840; `06` 769): standardized on `media://localhost/asset/{asset_id}` and `media://localhost/capture/{attempt_id}` with cross-origin fetch headers.
- **Substantively fixed with residual or newly introduced issues (2/12 + 2 new):** `E6` (`curation/flags.tsv` in `01` 127 and multi-char grammar-word `write` in `02` 753–757 are closed, leaving unpictured hint reads in `01` §3.2 `→ P3`), `F2` (semitone log-Hz scaling, median = *"middle value"*, provisional scale width/middle, and Band 2 vs Citation Band 3 mutual exclusion on `t3_low_share` are closed, leaving Row 4's escape hatch open `→ P2`), plus newly introduced `P1` and `P4`.

### 3.2 Follow-up issues (`P1`–`P4`)

### `P1` — Early-onset speech blinds `room_quiet`, hangs open for 2 minutes, and overwrites the utterance in the 1 s ring buffer
- **Where:** `06` §2.1 (60–63), §4.2 (344–359), §4.3 (385, 389), §4.15 (828–833).
- **Risk:** `room_quiet` is *"the lowest level seen over any `quiet_window_ms` [100 ms] so far"* (347), and `speech_started` requires staying `speech_rise_db` (`9 dB`) above `room_quiet` for `40 ms` (349). If an eager learner is already speaking when listening begins (`80 ms` after prompt end—the case `cut_off` at line 389 is meant to catch), the first `100 ms` sets `room_quiet` to the speech level itself (`~−22 dBFS`), so `speech_started` never fires during the syllable. Once the learner stops speaking and waits in silence (`−52 dBFS`), `room_quiet` drops to `−52 dBFS` while the current level is also `−52 dBFS`, so `speech_started` still never fires and `end_silence_ms` (*"after speech"*, 352) never triggers. Combined with raising `idle_close_ms` to `120,000 ms` (833) and keeping only a `1,000 ms` pre-speech ring buffer (`lead_keep_ms`, 345, 828), the mic hangs open up to 2 minutes, overwrites the spoken word in the ring buffer after 1 s of silence, reports `silent` on manual Done, and leaves early-onset `cut_off` (389) unreachable.
- **Fix:** Seed `room_quiet` from the session's prior ambient floor on the same input device, and whenever `room_quiet` drops to a new minimum, retroactively check the `lead_keep_ms` level history so speech already active at `t = 0` immediately closes with `FAULT = cut_off`.

### `P2` — Row 4's `"fuller dip"` escape hatch bypasses the `≤ 3.0` cap, so steep Fourth Tones (`3.6 → 0.8`) still pass as Third Tones
- **Where:** `05` §4.5 (403–404, 411), §8.4 (867–870); `06` §4.7 (528–530, 574, 580–581), §8.8 (1031–1032).
- **Issue:** Row 4 (*Third, before another syllable*, `05` line 404) added *"and it does not rise above 3.0"* so a steep fall from `3.6` fails (`05` Check 4 line 867; `06` Check 8 line 1031), yet kept *"A fuller dip that passes the row above passes too"*. Row 3 (*Third, said alone / at end*, `05` line 403) tests only `lowest ≤ 1.5` and `share_below_2.0 ≥ 0.40`, with no upper bound on initial height. A textbook `51` Fourth Tone falling from `3.6–3.8` into the bottom (`[3.6, 2.6, 1.9, 1.4, 1.0, 0.8]`) has `lowest = 0.8 ≤ 1.5` and `67% ≥ 0.40` below `2.0`, passing Row 3 (often with a larger margin than Tone 4) and thus passing Row 4 via the escape hatch—breaking both acceptance checks. (Also `05` line 411 summarizes Row 4's rule as *"does not start high"* while line 404 says *"does not rise above 3.0"*.)
- **Fix:** Add *"and its highest point in the first half of the judged stretch is at most 3.0"* to Row 3 (`05` line 403), preserving `214`'s second-half rise while making Band 3 and Band 4 (`peak ≥ 3.5` in the first half) mutually exclusive across both rows.

### `P3` — `graph.hint(id)` and `parts(id)` still return unpictured hint concepts (`D1` incomplete stitch)
- **Where:** `01` §3.2 (360, 364), §4.7 (851–853); `02` §4.10 (644–649, 711).
- **Issue:** `01` §4.7 (851, 853) gated `read` tracking and standalone questions on a piece's hint concept having an approved picture, but `01` §3.2 `parts(id)` (360) and `hint(id)` (364) still return the hint concept when it has zero approved pictures (or lost its file at run time). `02` §4.10 (644–649) therefore still brings and charges `1 Meaning` for unpictured part/link hints (e.g. `阝` → `mound`/`town`), and `02` (711) instructs lessons to show that meaning in place of `"shape only"` when no picture exists.
- **Fix:** Suppress unpictured hint concepts directly in `01` §3.2 `hint(id)` and `parts(id)` (at build time and after run-time missing-asset checks).

### `P4` — `proof.json` invalidated by picture/stroke edits, and ungrammatical `<carrier> + <particle>` `read_aloud` pairs
- **Where:** `00` §10 (617); `02` §4.10 (746–750); `06` §4.4 (444–447), §4.13 (779–784), §6 (926), §8.14 (1075).
- **Issue:**
  1. `06` (783, 926) ignores `proof.json` whenever `content_version` changes, resetting `speech.sounds` to `off` and marking the tone scorer unproven whenever a single picture, stroke or hint changes (`00` line 617), even when zero clips, voices or models changed.
  2. Allowing `read_aloud` of 1-syllable neutral-tone grammar words *"after a carrier whose own character the learner has met"* (`02` line 747, `06` line 445) produces ungrammatical written strings for aspect particles (`是过`, `他着`).
- **Fix:** Key `proof.json` to `(scorer_version, params_version, audio_clips_hash)` instead of full `content_version`, and restrict scored `read_aloud` of 1-syllable neutral-tone grammar words to ready phrases (keeping frames for oral repetition).

---

## 4. Second-round verification and final stitches (`Q1`–`Q3`)

Verified across `README.md` and `00-contracts.md` through `06-pronunciation-scoring.md`:

- **`P2` and `P4` cleanly closed:** Row 3 (`Third, said alone, at the end of a clip, or before a pause`, `05` 403, `06` 555–564, 571, 869, 1085–1088) now bounds `first_half_max ≤ 3.0`, separating Band 3 from Band 4 (`peak ≥ 3.5` in the first half) across both rows while keeping `214`'s second-half rise; `01` (`162, 359, 451–454, 1205–1206`) adds `meta.clips_hash` / `graph.clips_hash()` for `06`'s `proof.json` (`816–822, 1131–1132`); and 1-syllable neutral-tone grammar words are read aloud only inside ready phrases (`02` 753–756, `06` 469–473).
- **`P1` and `P3` core mechanics closed, with three final stitches (`Q1`–`Q3`) applied directly:**
  1. **`Q1` (`06` §2.1 60–62, §4.2 359–361, §4.4 435–437, §8.2 1018–1020):** Dropped ignored `≤ tail_max_ms` opening clip tails/knocks from the `lead_keep_ms` buffer and checked §4.4's first-instant `cut_off` rule before `vad_pad_ms` widening, so a 150 ms speaker tail followed by a prompt answer at 500 ms is not preserved at `t = 0` of `{attempt_id}.flac` and set aside by Silero VAD.
  2. **`Q2` (`02` §3.2 139, §4.5 375–382, §4.10 646–654 & 729–731, §8.11 1234–1237):** Named presented `concept` nodes in `introduced` events and checked the item's characters and their parts for any unmet hint in §4.10, so a hint that gains its picture after its piece was met stays unmet across a full §4.15 rebuild and is brought and charged by the next item using the piece.
  3. **`Q3` (`00` §6 394 & 397; `02` §3.2 149, §8.4 1175–1177; `06` §2.3 160–161, §4.11 770–772, §8.11 1117–1119):** Excluded `context = "practice"` from `learner_unscored(capture_kind)` (covering both guided/traced ink steps and uninterpreted speech repeats) and specified the phrase's pattern as `node_id` when a whole phrase is spoken as `practice`.


