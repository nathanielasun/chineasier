# 01–07 Consistency, blindspot, and failure-point check

Review of the architecture files 01–07, with the shared contracts and the roadmap as context. The findings below describe the issues before the follow-up edits. The resolution table records the resulting contracts and the acceptance cases to run during implementation. [Shared contracts](00-contracts.md) · [Roadmap](README.md)

## HIGH — Immediate address required

### H1. Two-phrase patterns can stop short of proof

Moving phrase diversity into proof closes the old single-phrase shortcut. The review exclusion can now retire a pattern as soon as every ready phrase has been answered correctly. With two phrases and two choices per question, one pass on each satisfies diversity but leaves `guess_left = 0.25`. Seven correct answers are needed to cross the threshold. Select an untested playable phrase while diversity is missing, then keep offering eligible phrases until the probability threshold is met. Exercise both `listen` and `read`. [Proof and review](02-learner-model.md) · [Phrase fields](07-lesson-engine.md)

### H2. Fallback review can disappear at the opening screen

The scheduler can return below-gap proof work, but the opening screen draws owed items only and the recommendation uses the full gap. At the end of a small build, no loop may exist and every available review question may be fallback work. Give that review a visible, selectable offer and recommend it when it is the only available study activity. Check the hand-off into extra practice with twelve skills and no other work. [Review stream](02-learner-model.md) · [Opening and review screens](07-lesson-engine.md)

### H3. Speech proof needs to gate the individual question

The speech proof can cover isolated syllables while withholding coverage for frames, phrases or consecutive neutrals. A global speech switch can still offer a question the scorer refuses, leaving the same skill owed and producing repeated unscored takes. Check the requirements of the full utterance before capture and again before scoring or backfill. The existing media plan supplies frames in one voice, while proof of alignment needs another voice. Keep those questions in practice until paired proof material exists. [Reference recordings](05-reference-audio.md) · [Speech proof](06-pronunciation-scoring.md) · [Lesson askability](07-lesson-engine.md)

### H4. Speech installation can leave models and proof out of sync

Installing the proof last leaves a crash window. Replacing one weight file can leave the old manifest and proof agreeing with each other over a partially changed model directory. Stage and verify one complete generation of models, manifest and proof, then publish it under the app's installation lock. Exercise a cut-off after the first model write. The existing clip fingerprint correctly covers a same-bytes correction to syllable spans. [Content installation](01-knowledge-graph.md) · [Model installation and proof](06-pronunciation-scoring.md)

### H5. Live evidence can change the next unstarted turn

The loop now reads original verdicts and rebuilds carried items against installed content. It also consults live standings. A late speech rescore can raise listening confidence through indirect credit and change the closing question. Preserve completed turns and the in-memory question. Define the next unstarted turn against current evidence and scope the recovery acceptance cases accordingly. [Evidence and replay](02-learner-model.md) · [Turn selection and recovery](07-lesson-engine.md)

## MEDIUM — A temporary fix can hold

### M1. Spelling exposure and question availability

The question-only spelling offer recovers a learner who leaves after seeing the last spelling. `spell_show` can still record exposure before display. Use a display acknowledgement for the durable event. Check the playable frame or clip before offering spelling questions. The one-frame listening waiver can otherwise admit a sound whose carrier has yet to be met. [Spelling API](04-character-input.md) · [Spelling lesson](07-lesson-engine.md)

### M2. An optional speech gate can block spelling while assessment is unavailable

With speech on, a previously practised spoken skill can block spelling after its scorer loses proof, the device becomes unavailable or the service stops for the session. The existing workaround is switching speech off. Apply the additional confidence floor while the relevant spoken exercise can run. [Spelling gate](04-character-input.md) · [Speech availability](07-lesson-engine.md)

### M3. Alternate readings need a joint guess probability

Counting acceptable tones at each position handles one judged syllable. For two accepted vectors `(2, 2)` and `(3, 3)`, multiplying the per-position counts gives `4/16` while only `2/16` of guesses match an accepted vector. Project every accepted reading onto the judged positions, deduplicate the resulting vectors and count their probability once each. [Shared proof contract](00-contracts.md) · [Whole-reading judgement](06-pronunciation-scoring.md) · [Exercise probabilities](07-lesson-engine.md)

### M4. A failed context can suppress valid review work

The new deferral reasons identify what can unblock a question. Deferring the entire node and skill after one failed phrase or host also suppresses its other contexts. Review can end after one unusable batch even with valid work later in the stream. Try alternative contexts before declaring the skill unavailable and fetch further batches after excluding rejected offers. [Review and deferral](02-learner-model.md) · [Review execution](07-lesson-engine.md)

### M5. A phrase question may lack a valid target or a character offset

The phrase, word and ordinal now identify a target. An introducing loop still promises a gap for each grammar word even when none of its phrases contains that word in a playable position. For a multi-character `gap_build`, the prompt blanks the whole word even though the response builds one character. Use a validated target for each question, skip an unavailable occurrence with its own reason, and specify the character offset and visible companions for each built character. [Phrase items and contrasts](01-knowledge-graph.md) · [Phrase loop and gap layout](07-lesson-engine.md)

### M6. Replay can confer exposure to a picture never shown

Cold handwriting now leaves a part's unshown hint unmet. The model still reads a shown word's rank-zero concept from current content, allowing a sense reorder to confer exposure to a different picture. Read the concept from the recorded prompt or correct choice, applying only an explicit content replacement. A historical attempt without a recoverable picture identity can still support the recorded skill. [Exposure and replay](02-learner-model.md) · [Stored prompt](07-lesson-engine.md)

### M7. Capture recovery and synchronous ink failures need explicit outcomes

Orderly leave saves pending speech. A hard kill before the attempt commit can leave an orphan, although the lesson spec says a crash comes to the same thing. State the durability boundary or commit a pending speech attempt before dispatch. Distinguish missing ink references, which can yield a synchronous unscored result and a developer rescore. [Ink failure cases](03-writing-pad.md) · [Capture persistence](02-learner-model.md) · [Leaving a lesson](07-lesson-engine.md)

## LOW — Small edge cases

- **L1. Loop start needs the same `waiting` result as the offer.** Handle direct start and a capability change between offer and start. [Learner commands](02-learner-model.md) · [Lesson commands](07-lesson-engine.md)
- **L2. Separate the durable verdict from choice attribution.** The saved answer place preserves correctness. A tone or phrase field may lack learner-node IDs for reconstructing mix-up detail. Preserve the attribution or define its source explicitly. The shared attempt table also still describes `correct` by the pass mark after the main rule made the scorer authoritative. [Scoring and attempt schema](00-contracts.md) · [Choice scorer](07-lesson-engine.md)
- **L3. Align the old arithmetic and speech acceptance.** A fixed cold guess on a shared eight-picture field succeeds once in eight across three repetitions. Three independent guesses succeed once in 512. For speech, distinguish a question suppressed before capture from an answer already in flight when proof or service becomes unavailable. [Cold-check proof](02-learner-model.md) · [Speech acceptance](07-lesson-engine.md)

## Resolutions and acceptance cases

| Finding | Contract adopted | Acceptance case |
|---|---|---|
| H1–H2 | Pattern proof has separate diversity and probability requirements. Extra-practice review has a visible offer and can be the default. | Prove `listen` and `read` independently through two phrases with two-option fields. Start review when the only available work is the below-gap queue. [Learner acceptance](02-learner-model.md) · [Lesson acceptance](07-lesson-engine.md) |
| H3–H4 | Each utterance requires proof for all applicable kinds. The app opens a verified, complete speech generation under the install lock. | Keep isolated assessment available while frames and phrase-word questions stay in practice. Skip unsupported backlog entries. Kill installation during copy and during the swap. [Speech acceptance](06-pronunciation-scoring.md) · [Audio coverage](05-reference-audio.md) |
| H5, M7 | Original attempts and completed recap decisions drive recovery. Next unstarted turns consult current evidence. Orderly leave persists pending speech, and the attempt commit defines hard-crash durability. A missing ink reference has a synchronous unscored outcome. | Change a closing ranking by a late rescore. Lose a recap context before completion and reopen after committing its decision. Kill the app on either side of the attempt commit. [Lesson recovery](07-lesson-engine.md) · [Learner journal](02-learner-model.md) · [Ink failures](03-writing-pad.md) |
| M1–M2 | Acknowledged display writes the spelling event. Offers require playable media. The optional spoken floor follows assessment availability for that word. | Leave on each side of the display acknowledgement. Verify idempotency, a neutral carrier still unmet, and a loss of spoken coverage while the preference stays on. [Spelling acceptance](04-character-input.md) · [Lesson acceptance](07-lesson-engine.md) |
| M3 | Guess probability sums distinct vectors projected onto the positions judged. Mixed full-tone and neutral alternatives use a capped upper bound. | Two accepted vectors `(2, 2)` and `(3, 3)` give `2/16`. A duplicate projected vector adds no probability. [Exercise acceptance](07-lesson-engine.md) |
| M4–M5 | Deferrals identify the rejected context. Review tries alternate contexts and further batches. Scan exclusions keep a rejected context from retaking a batch slot if its deferral expires during the scan. The actual phrase target, ordinal and assembly offset are stored. | Fail one candidate phrase, then a complete batch, clear a deferral and reach valid work. Check two targets in different phrases, a repeated occurrence, an absent target and one partially blanked multi-character word. [Review and phrase acceptance](07-lesson-engine.md) |
| M6, L2 | Replay grants concept exposure from the actual recorded cue. The scorer's verdict is authoritative, and choice attribution is saved with the answer key. | Promote sense B after proof through sense A. A remains met and B is eligible to be taught. Replace the graph and recover both the verdict and attribution of a recorded choice. [Learner acceptance](02-learner-model.md) · [Scoring contracts](00-contracts.md) · [Choice acceptance](07-lesson-engine.md) |
| L1, L3 | Proposal and direct start share the `waiting` result. The cold probability example and the distinction between preflight and in-flight speech failure are explicit. | Try to start a loop when trace-only work remains in the recognition build. Suppress unsupported questions before recording and preserve a submitted answer if assessment fails later. [Learner acceptance](02-learner-model.md) · [Lesson acceptance](07-lesson-engine.md) |

The checks for this edit pass were Markdown parsing, JSON example parsing, local link validation for the changed documents, and ten standalone rule fixtures. The fixtures check the written decisions and counterexamples. App, hardware and corpus acceptance remain implementation work.

## Verified closures

| Area | Result |
|---|---|
| Cold checks | One check per side. A recognition pass leads to a brief presentation and ordinary assessment. Repetition of the same unconfirmed guess earns one observation. [Proof and cold checks](02-learner-model.md) |
| Evidence claims | Word speech evidence covers tones alongside separate word recognition. A toned sound's listening exercise covers tone. Pattern standing concerns phrase discrimination. A test of grammar understanding and first-sense strip limitations remain explicit. [Shared standings](00-contracts.md) · [Phrase instruction](07-lesson-engine.md) |
| Assembly and contrasts | `char.buildable` is shared by skill tracking and exercise selection. A synthesized contrast must preserve the remaining word sequence. Whole-phrase repetition belongs to the phrase's own pattern. [Graph](01-knowledge-graph.md) · [Building](04-character-input.md) · [Phrase loop](07-lesson-engine.md) |
| Time and exports | The session clock runs through sleep and background rows do not bridge a gap. Orphan captures have an explicit retention policy and optional export exclusion. [Session and capture rules](02-learner-model.md) · [Lesson clocks](07-lesson-engine.md) |
| Scoring and media | The choice record holds the answer place. The numeric ink grade and scorer verdict have separate purposes. Clip identity includes its owner, and the proof fingerprint includes spans while a picture-only change leaves it valid. [Scoring contract](00-contracts.md) · [Graph media](01-knowledge-graph.md) · [Proof](06-pronunciation-scoring.md) · [Choice record](07-lesson-engine.md) |
| Earlier interface fixes | Hint-only `bind` and hand-back, frozen retry palettes, clip replay counts, erhua before sandhi, per-part occurrence ordinals, Credits and Show more, touch cancellation, placement floor, and capped handwriting look-over hold. [Shared record](00-contracts.md) · [Graph](01-knowledge-graph.md) · [Pad](03-writing-pad.md) · [Building](04-character-input.md) · [Audio](05-reference-audio.md) · [Lesson](07-lesson-engine.md) |

## Accepted limitations and feasibility checks

The cold ladder estimates an edge under uneven prior knowledge. A stored `near` hub can exceed `near_k` while its getter remains bounded. First-sense pictures can misrepresent a phrase's contextual sense, and strip discrimination is the current assessment boundary. The speech service assumes an offline-ready checkout. Kokoro token and speed handling, alignment spans, proof corpus coverage and hard-kill cursor recovery still need their planned tests. [Graph assumptions](01-knowledge-graph.md) · [Learner assumptions](02-learner-model.md) · [Audio feasibility](05-reference-audio.md) · [Pad feasibility](03-writing-pad.md) · [Roadmap](README.md)

The [00–04 audit](archived-checks/01-04-consistency-check.md) and [05–06 audit](archived-checks/05-06-consistency-check.md) contain the earlier issue inventories.
