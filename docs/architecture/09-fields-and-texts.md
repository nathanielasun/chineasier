# 09 Fields and texts: technical terms, daily speech, and passages to read

Shared names come from [00-contracts.md](00-contracts.md). A term is a word, built as
[01-knowledge-graph.md](01-knowledge-graph.md) builds every word, and a sentence of a
passage is a phrase of that file. What the learner knows is kept by
[02-learner-model.md](02-learner-model.md). Clips are made and checked as
[05-reference-audio.md](05-reference-audio.md) lays down, and speech is judged by
[06-pronunciation-scoring.md](06-pronunciation-scoring.md). Lessons and the stage are
those of [07-lesson-engine.md](07-lesson-engine.md), and the map is that of
[08-knowledge-map.md](08-knowledge-map.md). This file defines two things. The first is the
fields: which there are, what makes a term fit to teach, where its English stands and when
it is offered. The second is the texts: passages of connected Mandarin that a learner
reads once they have the words, how such a passage is made and checked with no Mandarin
speaker at hand, and what a reading tells the program.

Decisions taken for this module:

| Topic | Decision |
|---|---|
| The fields | Computing; mathematics; physics, with laser physics and plasma and fusion beneath it; and daily speech. Any other field is added as data, with no change to the program. |
| Daily speech | A field like the others, though it is no science: what people say in conversation today and a syllabus leaves out. It keeps the learner from ending with textbook Mandarin alone. A rude expression is built and marked as rude. It is on no route but its own, and comes up only when the learner chooses it. It may stand in a passage of daily speech where the context fits, set there like any other expression: its shown English, which ends "(rude)", is what says that it is rude. |
| Which words are technical | Only a word that a field brought before any built tier of the syllabus listed it. A syllabus word such as 电脑 belongs to its field too, and it keeps its picture and never shows English. |
| English | A technical term's English stands where an everyday word's picture stands: in its introduction, in a question, on its card and on the closing screen. The opening screen has no words, and shows a mark in its place. By the time a learner reaches a field, English beside a term confuses nothing. |
| A guess first | A term whose characters the learner has all met opens with a guess among up to four English terms of its field. It counts for nothing, and the setting of file 07 turns it off. |
| When a term is offered | Never by the ordinary loop. A field's terms come only once the learner has set a destination in that field. |
| A field partly known | Setting a first destination in a field starts the usual search for the learner's edge, over that field's terms. |
| The map | A third sheet, for the fields. Each field is a wedge with its English name, its sub-fields inside it, and its most basic terms nearest the middle. |
| Finding a term | By typing its English on the fields sheet. No pinyin tool is needed. |
| Where terms come from | Each field has a list kept in this repository, which anybody may add to. The list only proposes. A term is built when sources downloaded once bear it out: it is written in characters alone, it is in the mainland's form, it is in the dictionary or occurs in the field's pages of Chinese Wikipedia, and its reading can be worked out. |
| A term whose English only its list vouches for | It is taught, and its English is shown with a question mark, except among the choices of a question. |
| The full term | The term is its full form, as "lithium blanket" is and "blanket" is not. In a passage its first mention is the full form and can be touched for its card. Later mentions may use the short form people use. |
| A term made of other terms | It is built from them, and they are learned first: 聚变反应堆 from 聚变 and 反应堆. |
| A term that needs its context | A term whose meaning in the field is not what its words mean elsewhere, as 包层 is a blanket only in fusion, is not introduced on a card. It is met in a passage of its field that holds that one new term, in full and marked, with its English once and one or two sentences in Mandarin that say what it is. That reading asks nothing: the term is first asked later, in review, or in the loop that teaches what the reading did not present. Every other term keeps the ordinary introduction in a loop. |
| Passages | Reading a passage is a practice of its own, apart from the loop and never part of one. A passage is built only from words the learner has already met, and teaches no word. The one exception is the passage that introduces a term, in the row above. A passage tells the program how well the words learned so far are understood in running text. |
| When reading begins | At about 150 words, with passages of full length from the first. Passages are written in steps of 50 words along the usual order of teaching. The first steps' passages are held to 80 to 100 characters, and later ones run to 150. |
| How many passages | Enough that nothing can be answered from memory of an earlier reading: about one passage for every three words taught (4.11). |
| The question | A statement about the passage with a word or phrase left out. Every choice is taken from the passage, and the statement cannot be completed from any one sentence. The passage stays in view while the question is asked, and there is one try. |
| Which passage is given | Of the passages the learner can read, one that introduces a wanted term comes first, then the passages never asked, then those asked once long enough ago. Among several that introduce a term, the one given is the one whose term comes first in its field. Among several of either other kind, it is the one with the most words that are not yet firm. |
| What an answer counts for | A right answer credits every word of the sentences the statement rests on, as indirect evidence. A wrong answer changes no word's memory: the words of those sentences that are not yet firm go to the front of review. Words read past earn nothing. |
| Once only | A passage is shown with a given question once, counted from the answer: a reading left before its question is answered may come again. It may come back once more, after at least 30 other passage questions have been used (4.17), with a different question whose answer differs. When everything readable has been shown, reading is not on offer until more words are learned. |
| Reading aloud | A sentence of the passage is read aloud and judged tone by tone. A sentence may also be repeated after its clip, as practice that is not judged. No free answer is ever judged. |
| What a reading shows of its results | No score, no colour squares and no closing screen. After a sentence is read aloud its pitch curve is drawn, whatever the result. |
| Cards | A technical term in a passage can always be touched for its card. An everyday word can be until the program holds it as firm, and after that it has no card. A card that is opened is recorded, and brings the word back sooner in review. A card opens at any step of a reading except while a sentence waits to be read aloud. |
| The offer | Reading is an offer of its own on the opening screen, drawn in blue when it would introduce a term. It is never the suggested activity. A missed passage question counts toward suggesting review. |
| Names | A small fixed set of personal names. A name is not a word to learn: it has no picture, no card and earns nothing. It carries the underline Chinese print gives a proper name, and is touched to be heard. A text with a name outside the set is refused (4.23). |
| Who writes the passages | A text written by a person is used where one fits. The rest are written by a model and kept in this repository with their origin marked. Models write and review outside the program, before a build. The program chooses among accepted passages by checking which ones the learner can read (4.17). |
| How a text is checked | Four rules. Nobody checks their own work: writer and reviewer are different models, and the reviewer who reads a text sees only its Chinese. What can be checked exactly is checked by the pipeline and not by a model. A checker counts only once it has been proved on known answers. Each text keeps its record. Nothing waits on a Mandarin speaker. |
| The voice | A generated voice speaks every sentence of a passage. The clips are made beforehand, with the engine file 05 already chooses, and pass its automatic checks. The learner does not listen through them first, as they do for the clips of lessons. A sentence plays at the careful pace or the natural one, as file 05 chooses for any phrase, and the learner can make it slower or faster still: the clip is then stretched in time with its pitch kept. |
| Saying an unmet character from its sound part | Left out of this design. The record of why is in section 9. |

## 1. Purpose and boundaries

A field is a subject the learner wants the working vocabulary of. A passage is a short
text of connected Mandarin. This module lets a learner who has the everyday basics reach a
field's vocabulary directly, and it gives every learner something to read that is made of
what they know. It is the one place in the program where English stands for a meaning, and
the one place where the learner is asked about more than a word or a phrase.

This module owns:

- The fields, their names, and which words belong to each.
- The rule by which a proposed term is accepted, refused, or accepted with its English
  unconfirmed.
- Which words are technical, and so may show English, and what stands where a picture
  would on every screen.
- The order of a field's words, which the search for the learner's edge, the route to a
  field and the fields sheet all follow.
- The fields sheet of the map, and finding a term by its English.
- The bank of passages: how many there must be, the brief each is written to, the
  instructions to the models that write and review them, the checks, and the record each
  text keeps.
- A reading: which passage is given, its steps, its question, the sentences read aloud,
  the cards, and what each of these is evidence of.
- The names.

It does not own:

- How a word, its characters, its sounds and its meaning are built, or how a sentence is
  split into words (file 01).
- Confidence, memory, cold checks, review and how a route is followed (file 02).
- How a clip is made, checked and chosen (file 05), or how speech is judged (file 06).
- The stage, the keys, how a question is run and how a choice is made by touch (file 07).
- How a sheet is drawn and worked by hand, and the rule that places tiles (file 08).

## 2. Data it owns

### 2.1 Sources

These join the table of file 01 section 2.1 and its lock file, and are fetched once like
the rest.

| ID | Source | Contributes | Licence of the data |
|---|---|---|---|
| `cedict` | CC-CEDICT, which file 01 already holds | Whether a term is a word in use, its reading, the glosses that confirm its English, and its mark for a Taiwan word | CC BY-SA 4.0 |
| `zhwiki` | Chinese Wikipedia, the dump named `pages-articles` | The text of each field's pages, in which a term may be found; the site's own tables of how terms differ by region; and text written by people, for the checks of 4.13 | CC BY-SA 4.0 and GFDL, as the dumps' legal page states |
| `zhwiki-langlinks` | Chinese Wikipedia, the dump named `langlinks` | The title of the English page that matches a Chinese page | As above |
| `opencc` | OpenCC and the tables it ships | Turning Traditional characters into Simplified, and Taiwan's phrases into the mainland's. It is a tool, pinned in the pipeline's dependency lock. | Apache 2.0 |
| `tatoeba` | The Mandarin sentences of Tatoeba, which file 01 already lists | Sentences written by people: the known answers a reviewer is proved on (4.14), and word pairs that people use (4.13) | As file 01 lists it |

Measured in December 2026, the first dump is about 3.5 GB and the second about 0.3 GB.
Tatoeba held 89,381 Mandarin sentences, of which 39,281 were in Traditional characters.

- **The tables of regional terms** are pages of the dump in the Module namespace whose
  titles begin `CGroup/`. Chinese Wikipedia uses them to turn a page into each region's
  wording. A row holds an English original and the term of each region. This file calls
  one such page a **conversion group**. In December 2026 the group `IT` held 1,690 rows,
  `Math` 318, `Physics` 272 and `Electronics` 181.
- **A page's categories** are read from its own text, where they are written as links. No
  further dump is needed for them.

Not used, and why:

- **Wikidata.** Its dump is about 130 GiB, and its Chinese labels are uneven. Of 17 items
  looked at, the plain Chinese label held the Taiwan or the Traditional form on five, and
  the mainland label was missing on eight. File 01 already declines those labels as
  vocabulary.
- **THUOCL**, Tsinghua's open word lists. They are Chinese only. Their counts of use could
  rank the terms of computing, and section 7 keeps them in mind for that.
- **The national terminology database.** Its terms of use could not be read.
- **Wiktionary's categories** of slang and colloquial words. Mandarin, Cantonese and
  Taiwan entries are mixed in them.
- **Writing or reviewing passages inside the program.** The owner chose to do both
  before a build. The research is in section 5.

### 2.2 Curation files for the fields (kept in git)

| File | Columns | Holds |
|---|---|---|
| `curation/fields.tsv` | `domain`, `name`, `groups` | One row for each field. `domain` is the slug of file 00, such as `physics.plasma`: a field is a sub-field of the field whose slug it extends by one part. `name` is the field's English name, which is interface text. `groups` names the conversion groups that may confirm the field's terms, with `;` between them, and may be empty. |
| `curation/field_pages.tsv` | `domain`, `kind`, `title` | The pages of Chinese Wikipedia that count as the field's text. `kind` is `page` or `category`, and `title` is the title as the dump has it. A category stands for every page whose text names it. |
| `curation/terms/`, with a file for each field named by its slug | `written`, `english`, `level`, `rude`, `reading`, `short`, `parts`, `context`, `reworded_from`, `source` | The field's list. `written` is the term in full, in Simplified characters as the mainland writes it. `english` is one English equivalent. `level` is 1 for a term a school leaver knows, 2 for one a first-year student of the field knows, and 3 for one used daily in the field and unknown outside it. `rude` is 1 for an expression that is vulgar or offensive, and otherwise 0. `reading` is empty unless 4.3 asks for it. `short` is the short form people use once the term has been named, or empty. `parts` and `context` are empty unless a person overrides the rules of 4.4 and 4.5. `reworded_from` is empty unless the row's `english` was changed in its wording alone: it then names the English the row had before, with `;` between them where there were several (4.12). `source` says where the row came from, for whoever reads the list later, and no stage reads it. |
| `registry/field_words.tsv` | `word`, `technical` | The word ID and first classification of every word accepted from a field. `resolve terms` keeps the row when the word leaves every field (4.2). |
| `curation/terms.tsv` | `domain`, `written`, `reading`, `english`, `level`, `rude`, `short`, `parts`, `context`, `reworded_from`, `technical`, `confirmed`, `basis` | What `resolve terms` accepted (4.3), one row for each term in each field that lists it. `technical`, `confirmed` and `context` are 1 or 0. `technical` is the word's own, the same in every field that lists it (4.2). `parts` is the words the term is made of, with `+` between them, or empty. `reworded_from` is the list's, as it stands there. `basis` names what bore the term out, as file 01's resolvers do. |
| `curation/names.tsv` | `written`, `reading` | The names (4.23). |

- **A list proposes and proves nothing.** A row may come from a person, from a page, or
  from a model's own knowledge, and the research for this file found all three in one
  list. Nothing is built from a list directly.
- `resolve terms` writes `terms.tsv` afresh from the lists on every run, with one
  exception: a word keeps the `technical` value it was first given (4.2).
- **The first lists** are the six files of the branch `research/field-terms`: 181 rows for
  computing, 175 for mathematics, 239 for physics, 134 for laser physics, 178 for plasma
  and fusion, and 225 for daily speech. Their README states what they took from Chinese
  Wikipedia and from CC-CEDICT, which the repository's MIT licence does not cover.
- **Those lists have other columns**, so each is converted, row for row, into a file of
  `curation/terms/` named by its field's slug when this module is built. No row is
  dropped: 4.3 decides what is built.
  - The five technical lists have `zh_cn`, `en`, `zh_tw`, `level`, `source_page` and
    `note`. `zh_cn` becomes `written`, `en` becomes `english`, and `level` is kept.
    `source_page` and `note` together become `source`. `zh_tw` is not carried, since the
    test `form` of 4.3 works from its own sources. `rude` is 0.
  - The list of daily speech has `zh`, `en`, `register`, `currency`, `year`, `vulgar`,
    `source` and `note`. `zh` becomes `written` and `en` becomes `english`. `level` is 1
    for the register `filler`, 2 for `colloquial`, and 3 for `internet` and
    `chat-shorthand`, by the reading of 4.8. `rude` is 1 where `vulgar` is `yes`, as it is
    in 21 rows. `currency`, `year`, `source` and `note` together become `source`.
  - `reading`, `short`, `parts`, `context` and `reworded_from` start empty in all six.

### 2.3 The texts (kept in git)

| File | Holds |
|---|---|
| `pipeline/texts/writer.md`, `pipeline/texts/reviewer.md` | The instructions to the two roles, in full in 4.15. Each opens with a line `version:` and a whole number, which is raised with every change to the text. |
| `curation/texts/`, with a file for each text named by its code | One text as it was proposed, and everything that has happened to it since (below). |
| `curation/texts/reviewers.tsv` | `model`, `version`, `task`, `instructions`, `draw`, `proved_at`, `sound`, `damaged`, `passed_sound`, `refused_damaged`: one row for each draw of proving sheets that was scored, with `draw` as that draw's ID (4.14). Where a reviewer has several rows for one task and one version of the instructions, the one with the latest `proved_at` is its proof. `model` and `version` name the reviewer as the `by` of its answers does (below), each in a column of its own: a proof is of one version, and a reviewer is kept from a text by its model alone (4.12). `task` is `read` or `source`, the task the proof was made on. `instructions` is the version of `reviewer.md` it was made under, and `proved_at` the time, written as file 00 section 11 writes one. `sound` and `damaged` are how many sentences of each kind it was given, and the last two are the shares it judged rightly. |
| `registry/passages.tsv` | `code`, `status`: the passages' codes, in the form that file 00 section 2.2 gives them. A code is given when `texts take` files a text (3.1), and is never reused, as with every registry of file 01. `status` is `proposed`, `accepted`, `refused` or `withdrawn`. A build takes the texts that are `accepted` here and works no status out from their records: each command that adds a record sets the status as it does so (4.12). It makes sure first that `texts check` has run where the row of the stage `link` asks for it (3.1). |

A question has **passed** when its latest `answer` record is `pass` and belongs to the
text's present revision (4.12). Only the statements of passed questions are linked, voiced
or counted for passage readiness. A sentence of a passage is a phrase, and takes its code
from file 01's `registry/phrases.tsv` with the source `bank`.

**One text's file** is JSON, written with one field to a line and its Chinese as it is, so
that a change shows as a small diff. It holds:

| Part | Fields |
|---|---|
| The head | `code`; `kind`, which is `passage`, `introduce` or `describe` (4.10); `step`, the step it was planned for (4.11), which is a step of the usual order, or for a text of a field a step of that field's order; `domain`, for a text of a field; `term`, where the text is about one term, as an `introduce` or a `describe` is, and such a text has no step; `origin`, which is `human` or `model`; `writer`, the model and its version, or for a person's text the source, its licence and its line of attribution; `instructions`, the version of the writer's instructions; and `brief`, the brief it answers, copied in whole. |
| `sentence`, once for each | `text`; `meaning`, what the writer says it means, in English, which a model always gives and which is null where a person's text came with none, as a sentence taken from a page does; for a sentence taken from a source, `source_ref`; and `items`, which `texts check` writes when the sentence first splits: the words it is made of, in order, each as `{ text, node, short }`. `text` is the characters as they stand in the sentence, `node` the ID of the built word they stand for, and `short` 1 where they are a term's short form and 0 otherwise (4.13). |
| `facts` | The separate facts the writer says the passage states, in English. |
| `question`, at most two | `statement`, the whole true statement in Mandarin; `gap`, `{ text, occurrence }`, the word or phrase to leave out and its zero-based occurrence among whole-item matches in the statement, counted from the left; `wrong`, three other choices; `rests_on`, the numbers of the sentences it rests on; and `meaning` and `items`, each as a sentence has it. |
| `record`, one for each thing done to the text, in the order done | `step`, which is `write`, `rule`, `read`, `compare`, `answer`, `source` or `use`; `by`, the checker and its version for `rule` and `use`, the `by` supplied on the answer for `write`, `read`, `compare` and `source`, or the list of those values in `sheets` order for the runs of an `answer`; `instructions`, for a model; `at`, the time the record was added, written as file 00 section 11 writes a time; `outcome`, which is `pass` or `refuse`; `findings`; `sheets`, the IDs of the sheets whose answers the record was made from, whoever gave them, a person included, and empty for a `rule` and a `use` record, which answer no sheet; for an `answer`, `question`, the number of the question it is about; and, for a `read`, `says`, what the reviewer wrote that each sentence and statement says, in English, from which the `compare` sheet is made (4.14). A `write` record is added each time a writer's answer is filed. Its `at` is later than that of every `write` record already in `curation/texts/`: where the clock does not give such a time, `texts take` sets it one millisecond after the latest of them. So no two are of one moment, and the order of their times is the order in which they were filed. Its outcome is `pass` where the answer holds a text, and `refuse`, with the writer's reason as its `findings`, where the writer refused the task (3.1). The text's **revision** is the number of its `write` records that are `pass`: the first writing is revision 1, and each rewrite makes the next. What became of a sentence's clips is file 05's to record, and the text's file holds none of it. |

The English in such a file is for the checks. No build carries it, and no learner sees it.

**A sheet and its answer** are JSON files too. They are working files under `data/texts/`,
and are not kept in git. Emptying that folder loses only work in hand, which is then done
again: the runs of a question that were answered and not yet recorded, and a proving draw
that was not yet scored (4.14).

| File | Fields |
|---|---|
| A sheet, in `data/texts/sheets/` | `sheet`, its ID, which is made from what the sheet asks and the version of the instructions it is made under, for a second review (4.12) from the `use` record it follows as well, for a run of the task `answer` from its place among the runs, and for a proving sheet from its draw (4.14). A second run of `texts sheet` then writes the same sheets under the same IDs and no duplicate, and two runs that show the same thing are still two sheets; `role`, which is `writer` or `reviewer`; `task`, which is `write`, `rewrite`, `read`, `compare`, `answer` or `source`; `instructions`, the version of the role's instructions it was made under; `text` and `revision`, the code of the text the task is about and the revision it was made from, both null on a `write` sheet, whose text does not exist yet; and `input`, what the task gives: a brief, and for a `rewrite` the earlier text with its findings; or what 4.14 says each of the reviewer's tasks is given. |
| An answer, wherever the model's runner leaves it | `sheet`, the ID of the sheet it answers; `by`, which for a model is `{ model, version }`, and for a text that a person wrote `{ source, licence, attribution }`: where the text was taken from or who wrote it, the licence it is under, and the line of attribution to be printed; and `answer`. For `write` and `rewrite` that is `{ sentences, facts, questions }`, with each sentence and question as the text's file has it, or `{ refused }` with the writer's reason. An answer gives no `items`: `texts check` alone writes them (4.13), and `texts take` drops any that an answer holds. For a reviewer's task it is the list 4.14 gives for the task. |

### 2.4 Tables in `content.db`

The `domains` hook of file 01's `build` writes them (3.1).

| Table | Columns | Holds |
|---|---|---|
| `domain` | `node_id`, `name`, `ord` | `ord` is the field's place among the fields of `fields.tsv`, counted from 0. File 01's table: one row for each field that has at least one built word, sub-fields' included. |
| `domain_term` | `domain_id`, `word_id`, `ord`, `level`, `own`, `confirmed`, `rude`, `context`, `short`, `english_key` | One row for each built word of the field, sub-fields' included. `ord` is the word's place in the field's order (4.7), from 0. `own` is 1 where the field's own list holds the word, and 0 where it comes from a sub-field alone. `level` is the level in the field's own list, and for a word that comes from sub-fields alone the level in the list of the first of them in `fields.tsv`. `confirmed`, `rude`, `context` and `short`, the term's short form or null, are the word's own and the same in each of its rows: which list gives them where two differ is on the README's list for the build. `english_key` is the word's own too: a technical term's accepted English in normal form (4.3), and null for any other word. Two terms share an English where their keys are the same (4.6). |
| `term_line` | `word_id`, `ord`, `phrase_id` | The sentences in Mandarin that say what a term is (4.5), in order. |
| `passage` | `passage_id`, `step`, `domain_id`, `teaches`, `origin` | One row for each accepted passage. A passage is **in the build** when its sentences and the statements of its passed questions (2.3) are all ready. Each is a phrase, and file 01 works a phrase's readiness out after the hooks have run (its section 4.7). `passages()`, `passage(id)` and `introducing` return no other. `passage_id` is `passage:` and the code. `step` is the step the passage was planned for: one of the usual order where `domain_id` is null, and one of the field's order otherwise. It is null for an introducing passage. `domain_id` is null for a passage of no field. `teaches` is the term a passage introduces, or null. |
| `passage_item` | `passage_id`, `ord`, `phrase_id` | The passage's sentences, in order from 0. |
| `passage_question` | `passage_id`, `ord`, `phrase_id`, `gap_from`, `gap_to`, `rests_on` | A question: the statement, which is a phrase like any sentence of the bank; the first and last of its items that are left out, by their `ord`; and the `ord`s of the passage's sentences it rests on, as a JSON list. `ord` is the question's number in its text's file, 0 or 1, and only a passed question (2.3) has a row. |
| `passage_choice` | `passage_id`, `question`, `ord`, `text` | The three wrong choices of a question. The right one is the text of the statement's gap. |

- **Edges.** File 00's `sub_domain` joins a field to the field it is a sub-field of. Its
  `in_domain` joins the first meaning of each built word of a field to that field and to
  every field above it. Its `made_of` joins a term to each word it is made of, in order
  (4.4).
- **`word.technical`** is 1 for a technical term (4.2), and `word.gloss_en` then holds the
  English that 4.3 accepted, and not the dictionary's whole entry. Both columns are file
  01's.
- **`word.name`**, a column of file 01, is 1 for a name (4.23).
- **`phrase.lesson`**, a column of file 01, is 1 for an example line of the syllabus and
  for a contrast partner, and 0 for a sentence of the bank: a sentence of a passage, a
  question's statement, or a sentence that describes a term. File 01's `phrases_for`
  returns phrases with `lesson` 1 alone, so no loop and no review question is ever put
  through a sentence of the bank. Such a phrase has as its `source_ref` the code of the
  accepted text that holds it, and check 5 of 4.13 sees that no build has two such texts.
  The reference a sentence taken from a source carries in the text's file (2.3) stays
  there, where the code leads to it. The phrase's `licence` and `attribution` are those of
  the text's head for a person's text, and for a model's text this repository's licence
  and the writer's name.
- **`phrase_item.short`**, a column of file 01, is 1 where the item is written with a
  term's short form (4.4).
- **`node.tier`** is null for a word that only a field brings, and for a character, part
  or sound that only such words need. **`node.origin`** is `field` for them. A technical
  term that a later tier lists counts as such a word (4.2).
- A passage is not a node, as a phrase is not. Its ID is there so that a record can name
  it.

### 2.5 The registries of the fields sheet

Four files, kept in git beside those of file 08 section 2.1 and under its rule: a row is
never deleted and never changed once a build made from them has been installed for use.

| File | Columns | Holds |
|---|---|---|
| `registry/field_regions.tsv` | `region`, `parent`, `anchor` | One row for each region of the fields sheet. `region` is a code, `f` and four digits. `anchor` is a field's slug. |
| `registry/field_spans.tsv` | `region`, `from`, `to`, `inner` | As file 08's `spans.tsv`. |
| `registry/field_lanes.tsv` | `tick`, `begins` | As file 08's `lanes.tsv`. |
| `registry/field_layout.tsv` | `node`, `ord`, `i`, `j`, `w`, `region` | The block of each word on the fields sheet, as file 08's `layout.tsv` holds one. |

In `content.db`, file 08's tables `layout`, `region`, `lane` and `thread` have a column
`sheet`, which is `meanings`, `sounds` or `fields`, since one word may stand on two
sheets. `region` has a
column `domain`: the field's node, or null. The `layout` hook runs before the `domains`
hook, and writes that ID before the node has its row: a field's ID follows from its slug
in `fields.tsv`.

### 2.6 In the learner's profile

This module adds no table. File 02 keeps what a reading leaves behind: its attempts, of
which a question's names the passage in its `prompt` and a sentence read aloud names its
sentence as the `phrase` (file 07 section 2.1); a `consulted` event for a card opened in a
reading (4.21); an `introduced` event for a term met in a passage (4.22); and a `flagged`
event for a text marked as seeming wrong (4.12). Which passages have been shown, and how
long ago, is read from the attempts (4.17). One preference is kept through file 02's
preference commands: `reading.speed`, whose values are the steps of `reading_speeds`
written as text, and whose default is `1` (4.16).

### 2.7 Settings

Section 4.25 lists them with their starting values. Those of the pipeline are in
`config.toml` (file 01).

## 3. Interfaces

### 3.1 Pipeline

| Command | Does |
|---|---|
| `resolve terms` | Reads the files of 2.2. It reads `registry/field_words.tsv` and adds a row for each word it accepts for the first time (4.2), and it finds the concept of a technical word that comes back in file 01's registry of concepts. Reads the sources of 2.1, and the parsed syllabus, which says which words a built tier lists. Writes `curation/terms.tsv`, and for each technical term the concept code and the line of `senses.tsv` that 4.5 gives it. Prints a report: for each field its terms accepted, those accepted with their English unconfirmed, those that need their context, those that share their English with another term (4.6), those whose accepted English this run changed, each with the English it had (4.12), those refused with the reason of 4.3, and those whose list gives them a lower level than one of their parts (4.7); and the dictionary entries and conversion-group rows of the field that no list holds, as suggestions for the list. It is run before `build`, like file 01's resolvers, and a build never reads the dumps. |
| The stage `select` (file 01) | Reads `terms.tsv` and `names.tsv`, and adds each term and each name to the build as a word, as it adds the words of `words.tsv`. A word that `terms.tsv` holds as technical is built as a word of its field alone, with no tier, even where a tier's list has since come to hold it (4.2). |
| The stage `link` (file 01) | Builds a term's `made_of` edges from its `parts`, and each accepted text's sentences and the statements of its passed questions as phrases with `lesson` 0. Each is made of the `items` its file holds and is not split again (4.13). It stops the build, and names `texts check`, where the present revision of an accepted text has no `rule` record under the version of the checker in use: a build made after the checker changed and before that command ran would carry texts that the new version has not read (4.12). It stops in the same way where an item of an accepted text is no longer in the build, which that command refuses the text for (4.13). And it stops where an accepted text is read with an earlier English of one of its terms, or where file 01's `curation/flags.tsv` holds an open line of the kind `text` for an accepted text, each of which that command withdraws (4.12). |
| The `domains` hook | Runs inside `build`, last of the hooks (file 01 section 3.1). Writes the tables of 2.4, with a `passage` row for every accepted passage, the `domain` nodes with their `sub_domain` and `in_domain` edges, the `technical` and `gloss_en` of each technical term, and the spelling table of 4.3 into `meta`. |
| `layout place` (file 08) | Places the fields sheet as well (4.9), into the registries of 2.5. For that it also reads `fields.tsv` and `terms.tsv`, and works out the field's order itself (4.7), since no table holds it yet. |
| `texts plan` | Reads the build, the usual order of teaching (4.11) and the bank, works out what the bank lacks (4.11), with every text that is not `refused` counted as written (4.12), and writes one brief for each text wanted into `data/texts/briefs/` (4.12), which then holds this plan's briefs and no other. It writes no text of its own. Where a page of a field already holds a sentence that says what a term is, it writes that sentence out as an answer, with the `write` sheet of its brief (4.12). |
| `texts check` | Runs the stage `select` for the build's words (4.13), then the checks by rule on every text that is not `refused` and whose present revision has no `rule` record under the version of the checker in use, or has a `pass` as its latest one while an item of the text is no longer in the build (4.13), and adds the record. Where that record is the last thing a text lacked to be accepted, the command sets it to `accepted` and gives its sentences and passed statements their codes, as `texts take` does (4.12). Where that record refuses a text for good by 4.12, the command sets it to `refused`: a person's text, a model's text with no rewrite left, and a text already accepted or withdrawn, which a new version of the checker is so run on, as is one that has lost a word. It then withdraws each text still `accepted` that file 01's `curation/flags.tsv` holds an open line of the kind `text` for, or that is read with an earlier English of one of its terms, with a `use` record that names those lines and those terms, and closes such a line on a text that is `refused` (4.12). |
| `texts sheet ROLE` | Writes, into `data/texts/sheets/`, the task sheets that a model outside the program is to answer: for the reviewer, every task of 4.14 that the present revision of a text has no record of yet, where the text is not `refused`, has passed the checks by rule in that revision, and has not been refused in review there, by a `read`, `compare` or `source` record that is `refuse` or by its questions (4.14); a `compare` only once the `read` it sets beside the writer's is filed; and the second review of each withdrawn text (4.12); for the writer, each brief of `data/texts/briefs/` that no text holds in its head, and each model's text sent back with its findings (4.12). It removes each sheet made under an earlier version of its role's instructions that no record names, with any answer kept beside it, so that every task still open is written under the version in use (4.14). A sheet holds only what its role may see. |
| `texts take FILE` | Files an answer to a sheet (2.3). It refuses an answer whose sheet is not in `data/texts/sheets/`, one to a `write` sheet whose brief is no longer in `data/texts/briefs/`, which a later plan has stopped asking for, one whose sheet was answered before, one whose sheet was made from an earlier revision than the text now has, a run of a question's earlier round (4.14), and one for a text that is `refused`. It refuses three more, each tested as the answer is taken and not as its sheet was made: one whose sheet was made under an earlier version of its role's instructions than the one in use (4.14); one to a `write` sheet whose brief a text already holds in its head; and one to a `rewrite` sheet whose text no longer waits to be written again. That is a text that is not `proposed`, or one whose present revision nothing refuses any longer: its latest `rule` record there is `pass`, and it has not been refused in review, as the row of `texts sheet` has that. It comes about when a later version of the checker passes what an earlier one failed (4.12). A sheet was answered before where a record of a text names it in `sheets`, or, for a run of the task `answer` whose record is not yet made, where its answer is kept beside it (4.14). The first of these is in git, so it still holds after the working files have been removed and made again. A writer's answer to a `write` sheet becomes a new file of `curation/texts/`, under a new code, with the status `proposed`. Its answer to a `rewrite` sheet replaces the sentences, facts and questions of the text's file and keeps its records. Either adds a `write` record. A writer may answer `{ refused }` instead, having written nothing (4.15). For a `write` sheet the new file then holds its head, with the brief, and no sentence. For a `rewrite` sheet the text keeps the sentences, facts and questions it has. In both cases the `write` record that is added is `refuse`, and the text is `refused`. A person's text is taken through the same door, as an answer to the `write` sheet of its brief, written by hand or by `texts plan` (4.12), whose `by` gives its source, licence and attribution. The head's `origin` and `writer` are set from the `by` of the answer that holds the text's present sentences, or, where the text holds none, of the answer that made its file. A reviewer's answer is refused if the reviewer has no proof in force for the task (4.14), or if a `write` record of the text has the reviewer's `model` in its `by`, whatever the `version`: no model reviews a text of which it wrote any revision (4.12). So is the `read` of a text withdrawn on a mark, from the reviewer whose `read` record last passed it, at whatever `version` (4.12). Any other answer adds its records. The record that settles a withdrawn text also closes the marks that withdrew it (4.12). A text that then meets the rule of 4.12 is set to `accepted` and given its codes, as that section has it. A question that passes when its text is `accepted` already gets its statement's code as its `answer` record is filed. A text that 4.12 refuses for good becomes `refused` there. |
| `texts prove MODEL VERSION TASK [DIR]` | `MODEL` and `VERSION` name the reviewer as the `by` of its answers does (2.3), and `TASK` is `read` or `source`. With no `DIR` it makes the proving sheets of that task for the reviewer. With `DIR`, a folder that holds the reviewer's answers to them, it scores the answers and adds a row to `reviewers.tsv` (4.14). A proof on `read` is also the one that `compare` and `answer` need. |
| `texts report` | For each step of the usual order and of each field's order: the passages accepted and those still wanted; each word's count of passages against `encounters_min`; the measured share of target words; how often each check refused, by writer and by reviewer, with each reviewer's two shares from its proof (4.14); how often each writer refused a brief or a rewrite; the texts withdrawn on a mark, counted by the reviewer whose `read` passed them, with those among them that no proved reviewer may read again (4.12); the texts withdrawn for a term's changed English, each with the term and the two Englishes that its `use` record names, and the accepted texts that a list's `reworded_from` keeps, each with the term, the English the text is read with and the term's accepted English (4.12); the passages left out of the build for a sentence with no approved clip (4.16); and the terms held back, each with what it lacks (4.5). |
| `clips make` and `clips check` (file 05) | Voice the sentences of the bank (4.16). |

The bank's writer and reviewer run separately. Whoever makes the bank gives each its
sheet and files the answer with `texts take`. The content build and the running program
need neither of those models. File 05's clip generation and file 06's speech scoring
use their own local models.

### 3.2 The `graph` crate

These join the functions of file 01 section 3.2.

| Function | Returns |
|---|---|
| `fields()` | Every field in `domain.ord` order, as `{ domain, name, parent }`, with `parent` null for a field of the top level. |
| `field_terms(domain)` | The rows of `domain_term` for that field, in the field's order. |
| `term(word)` | `{ technical, english, unmarked, same_english, short, parts, context, lines, domains }`. `english` is the shown English of 4.5, and `unmarked` is the same English without its marks, as a ring of choices shows it (4.6). Both are null unless the word is technical. `same_english` lists, by their word IDs, the other technical terms whose `english_key` is this word's (2.4), which 4.6 treats as sharing its meaning, and is empty for most. `parts` is the words it is made of, and `lines` the ready phrases that describe it, in order, each a list that may be empty. `domains` lists the fields whose own lists hold the word. |
| `find_english(text, limit)` | What 4.9 finds for the text typed: a list of candidates, at most `limit`. Each is the list of the word IDs of the technical terms it stands for, which is one term for most. |
| `passages()` | Every passage in the build (2.4), as `{ passage, step, domain, teaches, words }`. `words` is the distinct words of its sentences, names left out, with a short form counted as its term. |
| `passage(id)` | `{ passage, step, domain, teaches, sentences, questions }`. `sentences` is the phrase IDs in order. A question is `{ ord, phrase, gap_from, gap_to, rests_on, wrong, words }`, with `words` the distinct words of its statement. |
| `introducing(word)` | The passages in the build whose `teaches` is that word, in the order of their IDs. |

File 01's rule at the boundary stands and is met here: the core sends a word's English to
the web view only for a technical term, and only the shown English of 4.5, with its marks
or, for a ring of choices, without them.

### 3.3 Commands for the UI

A reading is a run of the lesson engine, started and reported through file 07's lesson
commands. Four parts of them serve a reading, and file 07 defines each:

| Part | What it is |
|---|---|
| `reading`, as a value of `what` in `lesson_start` | Starts a reading (4.18). It returns `{ step }`, or `{ offer, reason }` with the reason `unplayable` where no passage can be given. |
| `reading`, a field of the offer that `lesson_offer` returns | `{ introduces }`, or null where no reading is on offer (4.24). `introduces` is true where the reading would introduce a term of an open field. |
| The step kind `page` | A passage on the stage, to be read (4.18). It waits for "go on". |
| The exercise types `passage_pick` and `sentence_say` | 4.19 and 4.20. |

Two commands are this module's own:

| Command | Does |
|---|---|
| `field_find(text)` | Returns a list of `{ english, nodes }`, at most `finder_max` long: the candidates that `find_english` finds, each with the shown English that its terms share and their word IDs. |
| `map_sheet("fields")` (file 08) | Returns `{ content_version, tiles, regions, spans, lanes, threads }` as for the meanings sheet. A tile's `kind` is `word`. A region is `{ region, parent, domain, name, x, y }`: the field's node and its English name. |

### 3.4 What this module calls

- The `graph` crate (file 01): `node`, `phrase`, `spelling`, `sounds`, `meanings`,
  `assets`, `prerequisites`, and the functions of 3.2.
- File 02: `learner_set_destination`, `learner_route` and `learner_confidence`, through
  the map, as file 08 calls them; `learner_cold_check`, `learner_confidence`,
  `learner_destinations`, `learner_record_attempt` and `learner_mark_introduced`, through
  the lesson engine; and three commands of file 02 that exist for this module,
  `learner_readings` (4.17), `learner_mark_consulted` (4.21) and `learner_flag_text`
  (4.12). File 02's developer tool `learner order` serves `texts plan` (4.11).
- File 05: `audio_model`, for a sentence's clip, a name's and a card's, and
  `audio_stretched`, for a sentence or a statement at the learner's speed (4.16).
- File 06, through the lesson engine: what `see_say` calls.
- File 07: the stage, the keys, the running of a question and the card of a word.

## 4. Internal design

Sections 4.1 to 4.9 are the fields. Sections 4.10 to 4.16 are how the bank of texts is
made, and 4.17 to 4.24 are a reading.

### 4.1 The fields

| Field | Slug | Under | Conversion groups | Rows proposed | In the dictionary | In the dictionary or a group |
|---|---|---|---|---|---|---|
| Computing | `computing` | | `IT`; `Electronics` | 181 | 119 | 137 |
| Mathematics | `mathematics` | | `Math` | 175 | 132 | 137 |
| Physics | `physics` | | `Physics` | 239 | 171 | 176 |
| Laser physics | `physics.laser` | `physics` | `Physics` | 134 | 37 | 37 |
| Plasma and fusion | `physics.plasma` | `physics` | `Physics` | 178 | 58 | 58 |
| Daily speech | `speech` | | | 225 | 165 | 165 |

The counts were taken in December 2026 against CC-CEDICT and the conversion groups alone.
The text of each field's pages had not been counted, so they are floors: the terms of
laser physics and of plasma and fusion that no dictionary holds are the ones that text is
there to bear out.

- **The level of plasma and fusion** is what a person who follows the subject says and
  reads, and not yet the vocabulary of its research papers. That is a matter of what its
  list holds, and nothing in the program knows it.
- **A field is added as data**: a row of `fields.tsv`, its pages, and a list. Nothing in
  the program names a field.
- **A sub-field's words are also its parent's.** Physics is its own list together with
  those of laser physics and of plasma and fusion.

### 4.2 Which words are technical

A word is **technical** when a field's list brought it into the build and, on the day
`resolve terms` first accepted it, no built tier of the syllabus listed it. Only a
technical word ever shows English.

- **A syllabus word of a field stays an everyday word.** 电脑 is on the list for computing
  and in tier 1. It belongs to the field, stands on the fields sheet, and counts in the
  field's order. It keeps its picture, and its English is never shown.
- **Once technical, always.** A learner who met a term with its English must not find the
  English gone because a later tier happens to list the word. Such a word stays technical,
  with its English, and stays a word of its field alone. The build gives it no tier, so
  every rule for a technical term goes on holding for it: no loop offers it unasked (4.7),
  and it stands on the fields sheet only (4.9). The tier that lists it is then taught
  without it, and the report of `resolve terms` names each such word.
- **Where the first answer is kept.** `technical` is the word's own: one value, in every
  field that lists the word. When `resolve terms` first accepts a word it writes that 0 or
  1 into `registry/field_words.tsv`, and every later run copies it from there into each of
  the word's rows of `terms.tsv`. A word that left every list and comes back therefore has
  the value it had. The concept of a technical word is remembered separately. The concept
  that `resolve terms` issued for it (4.5) stays in file 01's registry of concepts, whose
  rows are never deleted, with the word's ID as its `anchor`. The README gives the build
  defaults for a technical word that no field lists while a tier lists it, and for a
  retired concept code.
- **The other direction needs no rule.** A word that was in a built tier before any list
  named it was never technical.

### 4.3 Accepting a term

`resolve terms` puts every row of every list through six tests, in this order. A row that
fails one is refused, and the report gives the test's name as the reason.

1. **`script`.** The term is written in Han characters alone. A term with a Latin letter
   or a digit in it, as X射线 has, is refused: nothing in the program can ask for it by
   hand.
2. **`form`.** It is the mainland's form. OpenCC's conversion from Taiwan's wording to the
   mainland's leaves it as it is, the dictionary does not mark it as a Taiwan word, and
   where a conversion group of the field holds it, it stands there as the mainland's term.
3. **`use`.** It is in use: it is a headword of the dictionary, or it occurs at least
   `attest_min` times in the field's text. The field's text is the pages that
   `field_pages.tsv` names, turned into Simplified characters before counting.
4. **`reading`.** Its reading can be worked out. A headword with one reading has that one.
   A headword with several takes the one the list's `reading` names. A term that is no
   headword is read character by character, where each character has one reading in the
   dictionary or the list's `reading` gives the whole. Tone changes are file 01's to work
   out, as for any word.
5. **`duplicate`.** No earlier row of the same field's list holds the same written form.
6. **`english`.** Its `english` holds no Han character and is not empty in normal form
   (below). A Han character there would put Chinese on the stage where English stands for
   a picture (4.6), and an empty key would match any other empty key.

A term that passes is accepted. Its English is then **confirmed**, or not:

- The English is confirmed when, in normal form, it is one of these: a gloss of the
  dictionary's entry for the term; the English original of a conversion-group row, among
  the field's groups, whose mainland term is the term; or the title of the English page
  that `zhwiki-langlinks` joins to a Chinese page whose title is the term.
- **Normal form** is made in four steps, in this order. First the text is put in lower
  case, its accented Latin letters become the plain ones, its apostrophes are dropped,
  straight or curled, and text in brackets goes with its brackets. Then a leading "a",
  "an", "the" or "to" is removed where a space follows it. Then every character left that
  is neither a letter nor a digit is read as a space, a run of spaces becomes one, and a
  space at either end is dropped. Last, British and American spellings are read alike
  through a short table in `config.toml`. The order is part of the rule. "A/D converter"
  keeps its first letter, since no space follows it when the article is looked for, and
  what a learner has typed loses an article only once a space has followed it (4.9). The
  table is pairs: a spelling, and the spelling it is read as. The `domains` hook copies it
  into the build's `meta`, as a JSON list of those pairs under the key `english_spelling`,
  for the one place where the program itself puts text into normal form, which is what a
  learner types into the search (4.9).
- **A term whose English is not confirmed is still taught**, since its Chinese was borne
  out by test 3. Its English came from the list alone, and is shown with a question mark
  (4.5).

A term that a built tier lists, and that is not technical already (4.2), is accepted with
`technical` 0. Its English is checked like any other, for the report, and is never shown.

### 4.4 The full term, its short form, and a term made of terms

**The full term is the term.** A list holds 锂包层, lithium blanket, and not 包层 as a way of
saying it. The node, its tile, its card and its questions are all the full form.

**The short form** is what people write once the full term has been named: 包层, after 增殖包层
has stood earlier in the text. The list gives it in `short`.

- It belongs to passages alone (4.13). There the first mention of a term is its full form,
  and a later mention may be the short one.
- A short form that is a built word of its own, as 包层 would be if a list held it as a
  term, is simply that word wherever it stands in a text. What is said here of a short
  form in a text does not apply to it, and no brief gives it as one (4.12). The term's
  list, its row and its card keep it as the list gives it.
- Any other short form is no node. It is written with characters of the full form, in the
  order they have there, and each is read as it is read in the term. `resolve terms` drops
  a `short` that is not made so, and its report says so. In a passage of the term's field,
  after the full form has occurred, and in the statements of that passage's questions,
  file 01's splitting takes the short form as an item of the term's own word, with
  `phrase_item.short` set to 1. Such an item is said with the syllables of its own
  characters and no others. File 01 makes the sentence's reading from them, with the tone
  changes at its edges worked out as for any phrase, and starts the next item where they
  end. It is never asked for: a learner who reads 包层 aloud has not said 增殖包层.
- **Two terms may have one short form.** 增殖包层 and 锂包层 are both called 包层 once named. After
  the full form of one of them alone, the short form is that term's. After the full forms
  of both, nothing on the page says which is meant: the item would have to be one word or
  the other, with that word's card. No text may hold a short form there, and check 4 of
  4.13 fails it.
- The term's card shows the short form beneath the full one.

**A term made of terms** is a term whose written form is two or more built words set end
to end, each of them a term of one of its fields. 聚变反应堆 is 聚变 and 反应堆.

- `resolve terms` finds the parts by file 01's first two conditions for a phrase: the form
  splits end to end into built words by longest match, and no other split competes across
  a boundary. Each part must have two characters or more and be a term in a list of the
  term's field, of a field above it or of a sub-field. A part of one character is left to
  the term's own characters, which every word is already shown through.
- The list's `parts` overrides the rule. Parts written there with `+` between them are
  taken as given, where each is a built word. A `-` there says the term has no parts.
- **The edge `made_of`** joins the term to each part, in order. It joins file 00's needs
  relation: a term needs its parts, so they come before it on every route, and a loop that
  teaches the term brings a part that is still unmet. Evidence does not follow it, as it
  does not follow `uses`: reading 聚变反应堆 rightly says nothing sure about 反应堆 alone. One
  kind of part no loop can bring: a term that needs its context, which only a reading
  introduces (4.5). A term with such a part still unmet is not a candidate until the part
  is met, and where the part is held back the term is held back with it.
- **In its introduction** the term is shown divided into its parts, each lit in turn with
  what it means, which the learner knows: its English, or its picture where the part is a
  word of the syllabus. Then the term is shown whole, with its own English. This is file
  07's `parts` step, used on words.

### 4.5 A term's meaning, its English, and a term that needs its context

**Meaning.** A technical term means a concept of its own. `resolve terms` issues the
concept's code when it first accepts the term, with the term's word ID as the `anchor` of
the registry's row and the accepted English as its label, and writes the term's line of
file 01's `senses.tsv`. The term keeps that code on every later run (4.2), and a run that
accepts another English for it writes that into the row's label, which the briefs give as
the term's taught meaning (4.12). A text that was read with the earlier English is then
read afresh before it is used again, unless the list says that the wording alone was
changed (4.12). File 01's `resolve senses` passes over technical terms. The concept is
marked `english` in file 01's `concept.picturable`: it is shown by its word's English,
needs no picture and never has the `picture` gap, and its word is not a grammar word. The
concept has no parent: no `kind_of` link is made for it, and it has no place in file 01's
hierarchy of meanings. That hierarchy lays out the meanings sheet, where a technical term
does not stand (4.9). A term is joined to the everyday graph through its characters and
its parts, and to its field by `in_domain`.

**The shown English** is the string the program shows for a term: the accepted English,
followed by ` ?` where it is not confirmed, and by ` (rude)` for a rude expression. So
`tokamak`, `cladding ?`, `damn (rude)`. A ring of choices alone shows it without either
mark (4.6). It is set in the Latin face of file 07.

**A term needs its context** when its meaning in the field is not what the same written
form means elsewhere. `context` is 1 for it.

- The rule: the term is a headword of the dictionary, and no gloss of that entry is the
  list's English in normal form. 包层 is in the dictionary as a cladding or covering, and
  its list says blanket. 约束 is there as restricting, and its list says confinement.
- A term that is no headword has no other meaning to be taken for, and does not need its
  context.
- The list's `context` overrides the rule either way: 1 or 0 there is taken as given.
- **Why it matters.** A card that pairs 约束 with "confinement" teaches a second meaning as
  if it were the only one. Met in a sentence about a plasma held by a magnetic field, the
  word shows which of its meanings is at work.

Such a term is not introduced in a loop. It is met in a passage (4.22), and the bank is to
hold two things for it:

- **An introducing passage**: an accepted passage of its field whose `teaches` names it.
- **One or two describing sentences**: sentences in Mandarin that say what the term is,
  built from the words its introducing passage may use. They are the rows of `term_line`,
  and stand on the term's card under its English. One is shown only where the learner has
  met every other word of it.

A term that needs its context is **held back** while the build lacks either of the two: an
introducing passage, or a describing sentence that is ready. So is a term made of terms
while one of its parts is held back (4.4). File 02 holds back a grammar word that has no
phrase to be used in, and this is the same. No loop teaches the term and no reading can.
It is on no route, its own included: set as a destination it has no route yet (file 02
section 4.14). It is ready all the same, so it can be checked cold and tried from the map.
`texts report` lists the terms held back, each with what it lacks. No other term has
describing sentences in this design.

### 4.6 How a term is taught and asked

A technical term is a word with a meaning. It tracks the skills such a word tracks (file
00 section 4) and is asked by the same exercises. One thing differs: where file 07 would
show the picture of the word's meaning, it shows the term's English.

| Where | An everyday word | A technical term |
|---|---|---|
| Its introduction: the steps `meet` and `bind` | Its pictures in `meet` and the first of them in `bind` (file 07 section 4.7) | Its shown English |
| The prompt of `picture_say`, `write` and `build` | Its picture | Its shown English |
| The choices of `hear_pick` and `see_pick` | Pictures | English without its marks, in every place of the ring |
| Its card, on the map and in a reading | Its picture | Its shown English, its short form, and its describing sentences |
| The closing screen (file 07 section 4.17) | Its picture | Its shown English |
| The loop on offer, on the opening screen (file 07 section 4.12) | Its picture | File 07's later mark, on its own and in a pattern's strip: that screen has no words |

- **A field of choices holds English only.** A picture among English strings, or one
  English string among pictures, would give the answer away. So the wrong choices of a
  question about a term are other technical terms, each shown by its English. They are
  chosen in file 07's order for a field: the other items of the loop; what
  `learner_confusables` returns; and then, in place of the concepts nearest in meaning,
  the met terms of the same field that stand nearest in the field's order.
- **In a ring the English stands without its marks.** No choice shows ` ?` or ` (rude)`. A
  mark belongs to one term and was seen where that term was taught, so it could be
  recognised in place of the English. And a rude expression is never a wrong choice (4.8),
  so its mark would name the answer. The marks stay wherever one English is shown by
  itself: the introduction, a prompt, the card and the closing screen. `term` returns the
  English in both forms (3.2). The owner's decision.
- **The same rules of a field hold.** Every choice is of a term the learner has met, and
  in a cold check of one they have not. No two choices are of terms that share an English,
  as the next point counts it and as `term` returns them. With fewer than two there is no
  question.
- **Two terms with one English.** Two terms may be accepted with the same English: 可控核聚变
  and 受控核聚变 are both controlled nuclear fusion. Each has a concept of its own (4.5), and
  the English shown is still one cue for two answers. So wherever file 07's rules of one
  answer (its section 4.5) or file 02's cold check (its section 4.11) ask whether another
  word has the same first meaning, or the same picture, two terms have it where their
  accepted English is the same in normal form (4.3). The build settles which terms those
  are: it holds each term's English in that form as `english_key` (2.4), `term` returns
  the terms that share one (3.2), and the program works out no normal form of a term's
  English. Such a term is not checked cold in writing and is on no writing ladder, and it
  is not asked by `picture_say` while both are met. It is still recognised by ear and by
  sight, and its writing is taught, with the clip that says which of the two is meant. The
  report of `resolve terms` lists the terms that share an English. The search by English
  shows some of them as one candidate, by a narrower rule of its own (4.9).
- **A rude expression is never a wrong choice**, in any question. 4.8 has the whole rule.
- **A guess first** is offered for a technical term on the four conditions of file 07
  section 4.8, with a term standing where that section has a word with a picture. The ring
  shows the term's English and that of up to three met terms of its field: the nearest in
  the field's order of those that share no English with it or with one another. That is
  two to four choices. With no such term there is no guess. All else is as file 07 has it:
  the answer follows at once, each character then lights with its own picture, and an
  English wrongly chosen is handed back to its own term, written and spoken.
- **A term that needs its context has no guess and no `meet` step.** It is introduced in a
  passage (4.22).
- **What an attempt records.** File 07 section 2.1 keeps the string that was shown, as
  `shown_english`, in each entry of a prompt and each place of a field where a term stood.
  The entry's concept says which meaning that was, for file 02, also once a later build
  gives the concept another English.

### 4.7 When a term is offered

**The field's order** is the one order of a field's words. It is worked out from the
content alone, by one function of the pipeline that needs only what the stage `link`
leaves: the levels in `terms.tsv`, the `made_of` edges, `zipf` and the IDs. `layout place`
calls it to place the fields sheet, and the `domains` hook calls it to write
`domain_term.ord`. The order is:

1. by `level`, lowest first, with a term made of terms taken at the highest level among
   itself and every term of the field that it is made of, the parts of its parts included,
   so that this rule never sets it before a part;
2. a term made of terms after each of its parts;
3. the commoner first, by file 01's `zipf`, a word with none coming after every word that
   has one;
4. the smaller ID.

Rules 1, 3 and 4 are one sort key, and rule 2 is kept by taking words one at a time: the
next word is the first by that key among those whose parts in the field are all taken.
A field's order is worked out over that field's own words, sub-fields' included, so a
parent and a sub-field may order the same two words differently.

Everything that orders a field uses it: the route, the search for the edge, the fields
sheet and the choices of 4.6.

**No loop offers a term unasked.** A word that only a field brings has no tier, and file
02's candidates are words of the open tiers. A field is **open** while the learner has an
active destination that is the field itself, a field above it, or a technical term of the
field's own list. A destination on a word of the syllabus that a field also lists, as 电脑
is, opens nothing: it is an everyday word, reached as one. The ready words of an open
field are candidates on file 02's conditions, as the words of an open tier are, with two
kinds left out: a rude expression that is not itself a destination, and an unmet term that
needs its context (below). When the destination is cleared the field is closed again, and
its unmet words are offered no longer.

**The route to a field** is the field's words in the field's order, sub-fields' included,
each after what it needs, up to `route_max` words that are unmet. Rude expressions are
left out, and so are terms that are held back (4.5). As its words are met the route
reaches further along the order. This is the route file 02 section 4.14 leaves to this
file. The words on a route have file 02's route bonus, so among the candidates of an open
field they are favoured.

**The route to one term** is file 02's route to a word: what it needs, then itself. For a
term that needs its context it also holds the unmet words that must be met before its
introducing passage can be read (4.17): those of that passage and those of its first
describing sentence. Where the term has two introducing passages, the route takes the one
with the smaller ID among those this learner has not marked (4.12). The term cannot be met
until one of its passages can be read, and 4.17 gives the first that can. Where the other
is ready sooner the term is met through it, and the route ends before its words are all
met. A held-back term has no route (4.5).

**What must be known first** is no more than this. A term brings its unmet characters,
parts and sounds as any word does, a term made of terms waits for its parts, and a term
that needs its context waits until its introducing passage can be read (4.17). Nothing
else is asked of the learner before a field, and nothing is locked.

**A term that needs its context is never an item of a loop while it is unmet.** When its
introducing passage is wanted and can be read (4.17), the reading on offer is that
passage. Until then the field's other words are taught as usual. On a route it stands
after the unmet words that reading waits for, as after anything it needs.

**The search for the edge.** A learner who sets a destination in a field may know part of
it already. The first `destination_set` event that names a field, or a technical term of a
field's own list, starts file 02's search (its section 4.11) in the scope of that field,
for each of the three families.

- The ladder is the field's ready words that can be checked cold, in the field's order,
  rude expressions left out. A term that shares its English with another is on no writing
  ladder (4.6).
- A cold check of a technical term shows English where a check shows pictures: the term
  heard or shown with a ring of English, unmarked as in any ring (4.6), or its shown
  English with a blank square to write in.
- A field under another has its own search. A destination set on physics searches physics,
  sub-fields' words included.
- A term proved cold is met by being shown, as any word is, whether or not it needs its
  context. Its introducing passage is then never given.

**The pinyin tool.** File 04 mentions the tool once, where typing would first help.
Nothing in a field calls for it: a term is found by its English (4.9). So opening a field
mentions nothing, and file 04's mention is made at the search of the meanings sheet alone.

### 4.8 Daily speech and rude expressions

Daily speech is the field `speech`. Its list holds what is said in conversation now and
what a syllabus leaves out: set replies, fillers, casual forms, and the slang of recent
years. Everything of 4.2 to 4.7 applies to it as to any field. An expression that the
syllabus lists in a built tier is an everyday word with a picture. Any other shows its
English.

- **`level`** is read for speech as: 1 for what anybody says, 2 for casual speech among
  friends, and 3 for slang tied to a group or to recent years.
- **An expression of several words is one word node**, as file 01 builds any word.
- **A rude expression** has `rude` 1 in its list. It is built, since a learner will hear
  it and should know what was said. Its shown English ends ` (rude)`.
  - It is on no route to its field and on no ladder.
  - **In questions.** It is never a wrong choice, in any question. In a question about the
    expression itself, which only a learner who chose it is asked, it is the right answer
    and stands in the ring as that, without its mark, as every choice does (4.6). A
    reading's question holds none at all, in its statement or among its four choices, the
    right one included: a passage may let a speaker say one, and the question about the
    passage is not to turn on it (check 6 of 4.13).
  - It comes up when the learner chooses it: by a destination set on its own tile, or by
    trying it from the map. A destination set on it makes it a candidate, which it is in
    no other case (file 02 section 4.10). Where it needs its context, that destination is
    likewise the one thing that makes its introducing passage wanted (4.17).
  - It may stand in a passage of daily speech where the context fits. `texts plan` puts it
    in a brief's `allowed`, marked `rude`, only for a passage of this field, and never
    among the words to carry. The writer's instructions say where one may stand (4.15). On
    the page it is set like any other term, with no mark of its own, and its card shows
    its English with ` (rude)`. The owner's decision: telling the learner is enough. Such
    a passage is readable only once the learner has met the expression, which they will
    have done only by choosing it.

### 4.9 The fields sheet, and finding a term by its English

The map gains a third sheet, `fields`. It is drawn and worked by hand as file 08's
meanings sheet is. What differs is which words stand on it, where, and what marks a
region.

- **Which words.** Every built word of a field's own list, technical or not, rude or not.
  A technical term stands on this sheet alone. A word of the syllabus that a field lists
  stands on the meanings sheet too, which is why `layout` carries the sheet.
- **Regions are fields.** The regions of this sheet are the fields of `fields.tsv` that
  have a built word, and no others: file 08's tree of meanings and its `region_min` play
  no part here. Each field of the top level is a wedge, and a sub-field is a region inside
  its parent's. A span is divided as file 08 divides one (its section 4.3), with the count
  of the words under a field as its weight and a wedge kept for the field's own words.
  Among the fields whose own lists hold a word, the one named first in `fields.tsv` is
  taken, and the word stands in the region of the deepest field at or beneath that one
  whose own list holds it. Of two equally deep, it is the one named first.
- **Where a word stands.** By file 08's rule of placement (its section 4.3), with one
  change: where that rule takes the commonest word first, the fields sheet takes words in
  the field's order, each region in the order of its own field (4.7). The order of placing
  is one order over the whole sheet, as file 08 has it. It takes the first of every
  region's own words, which are those in none of its sub-regions (file 08 section 4.2),
  with the regions in the order of their codes, then the second of each, and so on. A
  sub-field's region counts for itself here, since its field has an order of its own. A
  later run takes the words it places in the same way. A field's most basic terms are then
  nearest the middle. A place once given is never changed. Lanes part the fields of the
  top level, as they part file 08's regions.
- **Room for later fields.** At the first placement the last `field_reserve` ticks of the
  turn are kept as a reserve that holds no word, and the fields of the top level divide
  what comes before it. The reserve is ruled at once into wedges, each as wide as file
  08's `top_span_min`, which makes six of them, and the lane along every such wedge's
  boundary is made then: file 08 makes no lane across standing tiles (its section 4.3), so
  the lanes of the fields to come have to be there before the first word is placed. Such a
  lane begins where a wedge of that width has room for it, 13 units from the middle. A
  field of the top level that is added later takes the first free wedge of the reserve,
  whole, with the `inner` that file 08 gives a slice (its section 4.4). It is recorded
  with no parent, and divides its wedge among its own sub-fields as a span is divided. A
  sub-field added later takes its slice from its parent's free arc by file 08's rule for a
  later build (its section 4.4). No span given before is narrowed. What becomes of a field
  for which no wedge of the reserve is left, or of a sub-field for which its parent's free
  arc is too narrow, is on the README's list for the build.
- **A region's mark is its field's English name**, in the Latin face, where the meanings
  sheet marks a region with a picture. The name stands on a ground of Paper, as a picture
  stands on its disc, and it comes and goes with distance as a mark does (file 08 section
  4.7): a sub-field's name takes over from its parent's as a sub-region's mark does. In
  the table `region` such a row has an empty list for `marks`, and its `x` and `y` are the
  centre of the tile on which the name stands, chosen as file 08 chooses the tile of a
  mark (its section 4.2).
- **A tile** shows its characters, as every tile does. A rude expression's tile is drawn
  like any other: the mark is on its card.
- **A card** on the fields sheet is file 08's card. For a technical term it holds the row
  of 4.6. Resting on an unmet term shows its English, which is a look, and is recorded as
  file 08 records any look.
- **Destinations, routes, trying an item and the detail view** work as on the meanings
  sheet. The destination key on a region sets the field as a destination.

**Finding a term.** The search key on the fields sheet opens file 04's candidate bar, as
on the meanings sheet. Here the letters typed are English.

- `find_english` puts the text typed into normal form, by the build's copy of the spelling
  table (4.3), and returns the technical terms whose `english_key` begins with it, then
  those in which a later word of the key begins with it. Normal form drops a leading
  article or "to" only where a space follows it, so the letters "to" still find a tokamak.
  Text that is empty in normal form finds nothing. Within each group the fields come in
  `domain.ord` order and their words in `domain_term.ord` order. A word listed in several
  fields takes its first place in that order and appears once.
- **Terms shown by the same English are one candidate.** 可控核聚变 and 受控核聚变 are both shown as
  "controlled nuclear fusion" (4.6), and two candidates that read alike could not be told
  apart. So the terms found whose shown English is the same string stand together as one
  candidate, at the place of the first of them and in their order. This goes by the string
  and not by the key of 4.6, which takes in more: "The laser" and "laser" share a key, and
  so do two terms of which one alone bears a mark of 4.5. Each such pair is two
  candidates, since the learner can tell them apart. At most `finder_max` candidates are
  returned, and each holds every term found for it.
- A space is part of the text typed. Return takes the highlighted candidate, and a digit
  takes one by its place.
- A candidate is drawn as its English alone, so a list of candidates gives nothing away.
  One that stands for several terms also shows how many it stands for. Taking a candidate
  of one term closes the bar, shows the sheet with that tile at the centre and its
  characters readable, as file 08's search does (its section 4.14), and selects it. Taking
  the candidate of an unmet term is a look (file 08 section 4.9), since it shows which
  characters that English belongs to. Nothing is set by typing: the destination key then
  works on the tile as on any other.
- **Taking a candidate of several terms** puts those terms in the bar in place of the
  candidates, each drawn as its characters, and the keys of the bar work on them as they
  do on candidates: the first is highlighted, and the highlight and the pages move as they
  do there. Taking one, by Return or a digit, does what taking a candidate of one term
  does. Any key that changes the text typed brings the candidates back. The owner's
  decision: a look is recorded of the one term the learner takes there, where it is unmet,
  and of none that only stood beside it in the bar. Such a term has not been looked at
  (file 02 section 4.11).
- A word of a field that is not technical shows no English, and cannot be found this way.
  It is found on the meanings sheet, as file 08 has it.
- The bar here works with the pinyin tool on or off, and says nothing of the tool.

### 4.10 Passages, and why they are the size they are

A lesson teaches words one at a time, and a phrase loop shows a pattern in a line. Neither
shows whether a learner can follow Mandarin that runs on for a paragraph. A **passage**
does: five to eight short sentences that tell one connected thing, made only of words the
learner has met.

**The texts of the bank** are of three kinds.

| Kind | What it is | New words in it |
|---|---|---|
| `passage` | A passage for reading. It belongs to a step of the teaching order, or to a field. | None |
| `introduce` | A passage of a field in which one term that needs its context is met (4.22) | That term, once |
| `describe` | One sentence that says what such a term is, for its card (4.5) | That term |

**A passage's shape**, which the owner set:

- **80 to 150 characters** (`passage_chars`), in five to eight short sentences
  (`passage_sentences`). The passages of the first steps, up to the step `early_until`,
  are held to 80 to 100 (`passage_chars_early`; 4.11).
- **At least six separate facts or events**, spread across the sentences so that answering
  a question means joining them: who did what before what, why someone changed a plan, how
  two people's choices differ.
- **Content before length.** A passage is not a run of unrelated sentences, and no one
  sentence holds what it is about.
- **A passage of daily speech may be a conversation.** Each turn then opens with a name of
  the set and a colon.

**Why this size.** The aim is that a passage can be answered only by understanding it.

- **Too long to hold as a string.** Working memory holds about four chunks (Cowan 2001).
  An item of one or two sentences, 15 to 40 characters, fits in it whole, and a learner
  can match a question against its surface without understanding it. Memory for the exact
  wording of a sentence fades within the next sentence or two, while memory for what it
  meant lasts (Sachs 1967, on spoken English). That study is a motive here and gives no
  number for Mandarin.
- **Short enough to read through.** The national standard for teaching Chinese (GF
  0025-2021, read from a copy and not from the issuing body) asks for at least 80
  characters a minute at its level 1 and 100 at level 2, and sets texts of up to 100 and
  200 characters at those levels. A passage of 120 characters is then a minute and a half
  of reading.
- **No shorter passages first.** The sources on the machine hold nothing shorter that
  would serve: with the 500 words known that the 2021 standard lists for its level 1,
  4,437 of Tatoeba's sentences can be read in full, 1,111 of them have eight characters or
  more, 14 have fifteen or more, and none has twenty-five. Reading therefore begins when a
  full passage can be written, and not before. These counts, and those of 4.13 and section
  7, were made with the 2021 standard's word list, which is longer at each level than the
  build's syllabus: its level 1 has 500 words where the syllabus has 300.

### 4.11 How large the bank must be

A learner who meets the same passage and question twice can answer the second time from
memory of the first. Spaced repetition lets a person hold many thousands of such pairs, so
a small bank would turn reading into one more deck of cards. The owner's two bounds
prevent it. Let `N` be the number of passages in the bank.

- **`N ≥ E / r`.** `E` is the number of readings a learner does in all, and `r` the most
  times any one passage is answered with any one question. This design sets `r` to 1, and
  enforces it in the program (4.17). What is counted is an answer, a "don't know"
  included. A reading left before its question is answered has told the learner nothing
  about any choice, with the passage in view all the while, and may come again. The bound
  counts passages and not questions: a passage's second question, which may be asked once
  much later, is room to spare and is not counted on. Nothing published sets `r`. What is
  known is that practice effects are largest when the same form is met again.
- **`N ≥ max(V × m / (L × p), V_new / k)`.** `V` is the number of words to be practised
  and `m` the number of times each should be met in running text. `L` is the words in a
  passage, and `p` the share of them that are words still being practised and not the
  commonest few. `V_new` is the number of words that are to be met for the first time in a
  passage, and `k` how many of those one passage may hold. When no new words are wanted,
  only the first term applies. If new words are wanted, they need introducing passages,
  which have a positive `k`.

| Value | Set to | Why |
|---|---|---|
| `m` | 10, the setting `encounters_min` | Ten meetings gave sizeable gains in one study of learning from reading (Webb 2007), and full knowledge of a word may need more. The figure is a setting, not a finding. |
| `L` | 75 words for a passage of about 120 characters; 56 for one of about 90 | The owner's figure of 1.6 characters to a word, the setting `chars_per_word` |
| `p` | 0.4, the setting `target_share` | The owner's figure for writing under control. `texts report` measures the real share. |
| `k` | 0 for a passage; 1 for an introducing passage | Understanding rises with the share of known words and has no threshold (Hu and Nation 2000; Schmitt, Jiang and Grabe 2011, with 661 readers). No study of the kind was found for Chinese. So a passage holds nothing new, and the one kind that must hold a new word holds one. |

With these values the first term of the bound comes to one passage for every three words.
The second term is one introducing passage for each term that needs its context.

**Steps.** Passages are written against the **usual order of teaching**: the order in
which file 02 teaches the build to a learner who starts from nothing, answers everything
rightly, sets no destination and takes every loop it suggests. File 02's tool `learner
order` writes that order to `data/order.tsv`, and `texts plan` reads it. The file names
the content version it was worked out for, and `texts plan` stops, and names `learner
order`, where that is not the build's: a step counted along an earlier build's order would
allow a passage words that this build teaches later.

- A **step** is a count of words along that order: 150, 200, 250 and on by `step_size`. A
  passage of step `s` may use the first `s` words of the order and no other, names apart.
- The first step is `reading_start`. Below it a passage of this shape cannot be written
  without strain.
- A step must hold `W × m / (L × p)` passages, rounded up, where `W` is the words the step
  adds.

| Step | Words it adds | Characters to a passage | Passages |
|---|---|---|---|
| 150 | 150 | 80 to 100 | 67 |
| 200, 250, 300 | 50 each | 80 to 100 | 23 each |
| 350 and each step after | 50 | 80 to 150 | 17 |

Up to step 300, where level 1 of the build's syllabus ends, the passages keep to the 100
characters that the standard sets for its own level 1. For tier 1, which ends near step
500, that is 204 passages. For the whole syllabus of 11,000 words it would be about 3,800.

**Which words a passage is to carry.** `texts plan` gives each brief `brief_targets` words
to carry: the words of the first `s` with the fewest passages so far, the later in the
order first where two are level. A brief counts as soon as it is made: each word it is
given to carry is taken to stand in one passage more when the words of every later brief
of the same plan are chosen. Otherwise every brief of a step would be given the same
words. The briefs of a plan are made in one order, which a plan made again from the same
bank repeats: the steps of the usual order from the first, then the fields in the order of
`fields.tsv`, each with its steps from the first and then its terms that need their
context, in the field's order; and within a step one brief after another. A new plan
counts afresh, from the bank as it then is (4.12). The newest words are therefore written
in first, and an older word that has fallen short is topped up by later steps.

**The check on the bank.** `texts report` counts, for every word, the accepted passages it
stands in. When the bank has been written up to a step, every word that entered the order
`target_window` steps earlier or more must stand in at least `encounters_min` of them. The
report lists each word that falls short, and the next run of `texts plan` writes briefs
for them where its own count, which takes in every text that is not `refused` (4.12),
finds them short as well.

**A real learner's order differs from the usual one**, more so with a destination set.
Nothing depends on the step at the moment of reading: a passage is given when its own
words are met (4.17), whatever its step. A learner off the usual order reaches the first
passages somewhat later than 150 words.

**A field's passages** are planned in the same way along the field's order. They are of
full length at every step of a field, `passage_chars`, so `L` is 75.

- A step is `step_size` terms. A passage of a field's step may use the field's terms up to
  that step, and the first `field_base` words of the usual order. The words it is given to
  carry are terms, chosen among the field's terms up to that step as a passage's are among
  the first `s` words.
- The count is by the same formula, with the terms the step adds as `W`.
- Each term that needs its context also gets one introducing passage and one or two
  describing sentences. An introducing passage may use the first `field_base` words of the
  usual order, the term, and the terms before it in the field's order.
- **The grammar of a field's text** stops where its everyday words stop. A field's step
  counts terms and says nothing of grammar. So the brief of every text of a field, whether
  a passage of a step, an introducing passage or a describing sentence, gives the patterns
  that stand in the usual order before its `field_base`th word.

### 4.12 The making of a text

Most of the bank is written by a model, and nobody who speaks Mandarin reads it before a
learner does. Four rules stand in for that reader. They are the owner's.

1. **Nobody checks their own work.** The writer and the reviewer are different models. The
   reviewer who reads a text is given the Chinese and never the writer's account of what
   it means. That account is used once, in the task `compare` (4.14): there it stands
   unnamed beside the reader's own, and the Chinese is not shown.
2. **What can be checked exactly is checked by the pipeline, and not by a model.** Whether
   every word is on a list is a matter of fact. No model is asked it.
3. **A checker counts only once it is proved on known answers.** A reviewer's verdict is
   taken only while that reviewer has shown, on sentences whose soundness is known, that
   it passes the sound and refuses the damaged (4.14). The checks by rule are proved the
   same way, by the tests of section 8.
4. **Each text keeps its record**: who wrote it, under which version of the instructions,
   and what each check and each reviewer found (2.3).

All of this happens before a build. At reading time the program chooses among the
accepted passages by the rules of 4.17.

**The steps.**

1. **Plan.** `texts plan` lists what the bank lacks and writes a brief for each text
   wanted. It counts as written every text that is not `refused`, one still under review
   or withdrawn included, so that a plan made during a review asks for no text a second
   time. That holds for the passages a step has and for the passages a word stands in
   (4.11). A passage that has its row in the build's `passage` table (2.4), ready or not,
   counts for the words of its sentences there. A text with no such row yet, or no longer,
   counts for the words its brief gave it to carry, which check 3 of 4.13 holds it to, and
   for none where its brief names none. Each plan works its briefs out afresh, because
   every text filed changes what is still lacking, and it replaces the briefs of the last
   plan that are still open. The answers already written to the last plan's sheets are
   therefore filed before a new plan is made: one that arrives after it is turned away,
   unless the new plan holds the same brief under the same ID (3.1).
2. **Write.** A person's text is taken where one fits the brief (below). Otherwise the
   writer, a model following `writer.md`, answers the brief. It states in English what
   each sentence means. That English is used in review and nowhere else. A writer that
   cannot meet the brief with natural sentences says so and writes nothing. That answer is
   filed as a text with no sentence, which is `refused`, and the next plan asks again for
   what is still lacking.
3. **Check by rule.** `texts check` (4.13). A model's text that fails goes back to its
   writer with the findings (step 5).
4. **Review.** A proved reviewer, following `reviewer.md`, reads the Chinese and answers a
   fixed list (4.14). Its reading of each sentence is then compared with the writer's,
   where the writer gave one. A text about a term is also held against its sources.
5. **Revise or drop.** A model's text refused at step 3 or 4 may be written again
   `rewrites_max` times, which its `write` records count. The writer is given the findings
   and never a corrected text: a reviewer does not repair. After one refusal more the text
   is `refused` for good, and the next plan writes a new brief for what is still lacking.
   A person's text is not written again: a model's rewrite would no longer be the text
   that its source, licence and attribution name. Refused once at step 3 or 4, it is
   `refused` for good.
6. **Voice.** The sentences of an accepted text are made into clips and checked (4.16).
7. **In use.** A text is withdrawn until it has been reviewed again where a learner marks
   it as seeming wrong, and where a list gives one of its terms another English and does
   not say that the wording alone was changed (both below).

**When a text is accepted.** Only the records of its present revision count: those made
since its last `write` record (2.3). Among them its latest `rule`, `read` and `compare`
records are all `pass`, a text with no `meaning` to compare needing no `compare` record
(4.14), and, where it is a `passage`, the latest `answer` record of at least one of its
questions is `pass`. A text about a term, which is an `introduce` or a `describe` text,
also needs its latest `source` record to be `pass`. A question whose latest `answer`
record is `refuse` stays in the file with that record, and is not built: a passage may go
into a build with one question. The `rule` record counts only where it was made under the
version of the checker in use and every item of the text is still in the build (4.13). A
text whose review ends after either has changed therefore keeps the status it has until
`texts check` has read it again. A `proposed` one that fails then goes back to its writer
as any proposed text does: no build has carried it. A text that was withdrawn has a
further condition (below). A rewrite therefore starts every check again. A verdict on an
earlier revision accepts nothing of a later one, and a question written again under the
same number has to pass again.

**An accepted text can stop being accepted.** The registry's `status` is what a build
reads (2.3), so it must never say `accepted` of a text whose records no longer meet the
rule above. A learner's mark is one way a text leaves the build, and a change to the
English of one of its terms, where it is more than one of wording, is another (both
below). A new version of the checker is the third: `texts check` runs it on every text
that is not `refused`. The loss of a word is the fourth: `texts check` reads again a text
that holds a word, or uses a short form, which is no longer in the build (4.13). Either
way a text that is `accepted` or `withdrawn` and fails becomes `refused`. Such a text is
not sent back to be written again, for the reason that one which failed in use is not: a
build has carried it under its code, and learners' records name that passage and its
questions. A text still `proposed` that fails is dealt with as at step 3. A passing
recheck can complete all the conditions of acceptance as well. Whichever command completes
them sets `accepted` in the registry and assigns codes to its sentences and passed
statements in file 01's `registry/phrases.tsv` in the same update. During a build, `link`
stops where an accepted text has no `rule` record under the checker in use, and where it
holds an item that is no longer in the build (3.1). The registry and the texts are in git,
so a version of the checker that refused in error is undone by reverting what its run
wrote. The checker then in use is another version than the one that erred, so it reads
again every text filed since, and one of those that holds a sentence of a text the revert
brought back fails check 5 (4.13). A word taken out of the build in error is put back, and
what the run wrote is reverted with it.

**The brief** is a JSON file. It holds:

| Field | Holds |
|---|---|
| `brief`, `kind` | Its ID, and the kind of text wanted. The ID is a string made from what the brief asks, which is every other field it has, and a number: the first that no earlier brief of the plan has, and that no text of `curation/texts/` has in the brief of its head, for the same asking. Two briefs that ask the same are then two briefs, with two sheets. A plan made again from the same bank gives each brief the ID it had. A brief asked again, after the text written for it was refused, has a new one. |
| `step`, `domain` | The step. For a text of a field, the field as well, and the step is then one of the field's order. A text about one term has no step. |
| `allowed` | Every word the text may use, each with the meaning it was taught with, in English: file 01's `concept.label_en` for the concept of its first meaning, which for a technical term is its accepted English (4.5). A technical term's entry also gives its short form, where it has one that is no built word of its own (4.4), and a rude expression's is marked `rude` (4.8). |
| `carry` | The words the text must use. |
| `names` | The names it may use (4.23). |
| `patterns` | The patterns that stand in the usual order before the last of its words that the text may use: before the word that the step counts to, and for any text of a field before the `field_base`th word (4.11). Each comes with its statement and one example line from the syllabus. |
| `length`, `sentences`, `facts_min` | The least and most characters and sentences, and the least facts. A `describe` brief asks for one sentence and for no facts, and sets no length. |
| `term`, `english`, `short`, `sources` | For a text about a term: the term, its accepted English, its short form as its entry in `allowed` would give it, and up to `brief_sources` stretches of text, written by people, in which the term occurs. They are taken from the field's pages. The text may say of the term only what they say. |

**A person's text first.** Where a sentence of a field's pages says what a term is and
passes the checks by rule as it stands, `texts plan` writes it out as an answer whose `by`
names the page, the licence of the dump and the attribution that licence asks for. With it
`texts plan` writes the `write` sheet of the brief, which the answer names as every answer
names its sheet (2.3), and `texts sheet writer` makes no other for that brief. A sentence
is put forward in this way once only: not where a text of `curation/texts/`, whatever its
status, already holds it for that term, so that a sentence the review refused does not
come back with every plan. `texts take` files the answer as that term's describing
sentence. A passage that a person writes is taken the same way, as an answer to the
`write` sheet of its brief. Every text passes the same checks, whoever wrote it: a person
who adds one need not be a Mandarin speaker. For passages the sources on the machine offer
nothing (4.10), so nearly all are a model's.

**A text marked in use.** In a reading the learner can mark the sentence in hand (4.18) as
seeming wrong, with the key that marks a picture or a clip in a lesson (file 07).

- `learner_flag_text(passage, phrase)` records a `flagged` event with the role `text`.
- That learner is not given the passage again.
- File 02's tool `learner flags` exports it, and file 01's `flags` command writes it into
  `curation/flags.tsv` as a line of the kind `text`, with the passage as its `node` and
  the sentence's phrase as its `asset`. `texts check` then acts by the passage's status.
  Where it is `accepted`, the command sets it to `withdrawn` and adds one `use` record to
  its file, whose `findings` name each open mark as `{ event_id, phrase }`, its line's
  `event_id` and the phrase marked, and whose `outcome` is `refuse`. The next build leaves
  the passage out. Where it is `withdrawn` already, the command does nothing: a second run
  adds no record, and a mark that arrives while the second review is under way waits for
  it to end. Where it is `refused`, the command sets the line to `resolved`: nothing is
  left to decide.
- **The second review.** For a withdrawn text `texts sheet reviewer` writes each of these
  tasks that has no record after the text's latest `use` record: the `read`, once more;
  the `compare`, once that `read` is filed and where the text has a `meaning` to compare
  (4.14), which sets the new reading beside the writer's as in any review; the `source`,
  for a text about a term; and, for each question whose statement that `use` record names,
  its `answer` runs. The `read` sheet names the marked sentences and statements as places
  to look, as it names the pairs of check 7, and does not say that a learner marked them.
  One second review answers every mark that the `use` record names.
- **Another reviewer reads it.** A sheet is written for a role and not for one reviewer,
  so the rule is kept where the answer is filed: `texts take` refuses the `read` of a text
  withdrawn on a mark from the reviewer whose `read` record last passed it. That is the
  reviewer that accepted the text, and after a second review that put it back, the
  reviewer of that one. It is known by its `model`, whatever the `version`, as a writer is
  where it is kept from reviewing (3.1): a later version of the model that passed the text
  is no second reader of it.
- **What settles it.** The records that count are those made after the text's latest `use`
  record: a `read`, a `compare` and a `source` where each is made, and an `answer` for
  each question whose statement that record names. The text is `refused` for good as soon
  as one of the first three is `refuse`: a text that failed in use is not written again.
  It is `accepted` again when each of those three that is made is `pass`, every such
  `answer` record is filed, and, where it is a passage, one of its questions has passed
  (2.3). So no passage goes back into a build while a marked question is still unjudged. A
  question whose new `answer` record is `refuse` is dropped as 4.14 drops any. A passage
  left with no passed question waits for one still to be judged, and is `refused` for good
  once each is judged and none has passed.
- **Closing the marks.** When `texts take` files the record that settles the text either
  way, it also sets to `resolved` every line of `flags.tsv` that the latest `use` record
  names. A text that passes this review while its `rule` record no longer counts (above)
  is settled so too, though it stays `withdrawn` until `texts check` has read it again.
  That record is the decision file 01 asks for before a line is closed, and without it the
  next `texts check` would withdraw the text again for the same mark. A mark that arrived
  during the review, or arrives later, is named by no `use` record and stays open. Where
  the text was put back, the next `texts check` withdraws it again for that mark, and the
  review after it goes to a reviewer other than the last. Where the text was refused, the
  next `texts check` closes the mark.
- A sentence's clip is marked apart, as any clip is, and goes file 05's way.

**A text read with an earlier English.** A term keeps its concept when a list changes its
English (4.5). An accepted text that uses the term was then judged against a meaning the
learner is no longer shown: the `sense` row of its review held each word to the meaning on
its sheet (4.14). The owner's decision: such a text is read afresh before a learner is
given it again, unless the list says that the wording alone was changed (the last point
below).

- **The English a text is read with** is, for each technical term, what the text's brief
  gives: the term's entry in `allowed`, or `english` for the term the text is about. Once
  a `use` record of the text names the term, it is the English that the latest such record
  gives as `now`. Every `read` sheet of the text gives the term with that English, where
  the term is a word of the text. A text that is not yet `accepted` is therefore written
  and reviewed with its brief's English, whatever has become of the term since, and is
  withdrawn by this rule in the run that accepts it or the next: its sheets are not made
  again as the English moves. The same holds of an English changed a second time while a
  review is under way, which the review after it answers.
- **Withdrawing it.** `texts check` takes each text that is `accepted`, and of it the term
  it is about and each technical term that is an item of one of its sentences, or of the
  statement of one of its passed questions, in full or by its short form (4.13). The items
  are in the text's file, so the command and `link` find the same terms whatever words a
  build has, and neither reads the text again by rule to find them. The text is read with
  an earlier English of such a term where the English it is read with is not the term's
  accepted English (4.5), letter for letter, unless the list gives the first as a
  rewording (below). Normal form (4.3) is not used for this: it drops what stands in
  brackets, which is often what tells two meanings apart. The command then sets the text
  to `withdrawn` and adds a `use` record whose `outcome` is `refuse`, as it does on a
  mark. The record's `findings` name each such term as `{ term, was, now }`: its word ID,
  the English the text was read with, and the accepted English, which the text is read
  with from then on. One run adds one record to a text. Its `findings` are one list of the
  marks and the terms the run found, and an entry is a mark or a term by the fields it
  has. A text that is `withdrawn` already waits for its review to end, as it does with a
  later mark. Until the command has run, a build stops at `link` (3.1).
- **The second review** is the one above, with two differences. From the `use` record that
  names a term, the text has no `meaning` to compare (4.14), so no `compare` is made in
  this review or in any later one of the text. The writer's account of each sentence was
  written with the earlier English, and would differ in that one word from any reading
  made since, where one `differ` refuses a text. And where the record names no mark, the
  reviewer whose `read` last passed the text may read it again. That reading was not at
  fault, and to ask for another reviewer would keep every such text out of the build until
  a second one was proved. For a term the record names no sentence and no statement, so
  the `read` sheet has no place to look on its account, and no question is answered again:
  the sheets of a question show no English. What decides is the `sense` row of the new
  `read` (4.14), which holds the term as the sentences use it to the English the learner
  is now shown. Where the record names a mark as well, the rest is as it is for a mark:
  another reviewer reads, and the questions it names are answered again.
- **A change of wording only** needs no review. Where a list changes a term's English
  without changing what it says, as when a misspelling is put right, the row names the
  English it had before in `reworded_from` (2.2). A text read with an English that the
  term's row of `terms.tsv` names there, letter for letter, is not withdrawn, and `texts
  report` lists it. Where two fields list the term, the row is that of the field whose
  English the term has, which is the field named first in `fields.tsv` (the README's
  list): another field's row clears nothing. The English stays named for as long as the
  report lists a text for it, since the next run withdraws such a text once it is gone.
  Whoever changes the list decides this, and the report of `resolve terms` names each term
  whose English a run changed, so that it is decided then. Where texts were withdrawn
  before it was decided, what that run of `texts check` wrote is reverted in git, as after
  a checker that refused in error (above).

### 4.13 The checks by rule

`texts check` runs these on a text, in this order, and records the first that fails with
what failed. The checker has a version: a whole number kept in the pipeline's code beside
the checks, and raised with any change to them. The record carries it, and `link` holds it
against the number in the code it runs with (3.1).

1. **Form.** Simplified Han characters and Chinese punctuation only: no Latin letter, no
   digit. The count of characters, punctuation left out, and the count of sentences are
   within the brief's limits.
2. **Split.** Every sentence, and every question's statement, splits into built words by
   file 01's three conditions for a phrase. The lexicon for this is the build's words,
   names among them, with the short form of every term the brief names, as `terms.tsv` now
   gives it and not as the brief did. A short form is taken wherever it stands, unless it
   is a built word of its own, which is that word and no short form (4.4). So 包层 is one
   item and is never taken as 包 and 层, and check 4 says where a short form may stand.
   Where an item is a written form that two built words share, as 过 is, the two readers of
   file 01 section 4.9 must point at the same one of them, and the check fails where they
   differ or either says nothing. The words found are written into the sentence's `items`
   (2.3). A sentence that has its `items` is not split again: the check then tests only
   that each of them is still in the build (below).
3. **Allowed.** Every word of the split is in the brief's `allowed`, is a name of the set,
   or is the brief's `term`. Every word of `carry` occurs. Every sentence holds a word
   that is not a name. In a conversation, what stands before the colon of each turn is one
   name of the set.
4. **Terms.** The first mention of any technical term is its full form: a short form, as
   check 2 takes one, fails where no term that has it has stood in full before it. One
   that two terms of the brief share fails as well where both have stood in full before
   it, since nothing then says which is meant (4.4). The statement of a question counts as
   standing after the whole passage. In an `introduce` text the term occurs exactly once,
   in full, and no other word is outside `allowed`. In a `describe` text the term occurs
   once.
5. **New to the bank.** No sentence of the text, and no statement of its questions, stands
   as a sentence or a statement in another text that is not `refused` and comes before it.
   A text that is `accepted` or `withdrawn` comes before one that is `proposed`, since a
   build may have carried it. Otherwise the one whose last `write` record is the earlier
   comes first, and no two such records are of one moment (2.3). The statuses are those
   the texts had when the run began, so that the outcome does not turn on the order in
   which a run takes the texts. One bank sentence is one phrase, with one text's code,
   licence, attribution and voice (2.4, 4.16), so no two texts that may reach a build can
   hold the same one. A pass at this check holds for as long as the revision and the
   checker's version do: a text filed later that shares a sentence with it comes after it,
   and fails here itself. A sentence of a text that is `refused` is free again.
6. **The questions.** A `passage` has two, and a text of another kind has none. For each:
   the statement is not a sentence of the passage, does not contain one, and is not
   contained in one. The statement holds a word that tracks `read`. The gap's `text`
   stands in the statement as whole items, and its `occurrence` names one of the places
   where it does, counted from 0: a number with no such place fails. The right choice and
   the three wrong ones are different texts, and each stands in the passage as whole
   items. The right choice stands in a sentence the question rests on. It rests on at
   least two sentences. Neither the statement nor any choice holds a rude expression
   (4.8). The statements of the two differ, and so do their right choices.
7. **Pairs to look at.** This one refuses nothing. For each two words that stand side by
   side in a sentence or a statement, the checker looks for the same two side by side in
   text written by people: Tatoeba's sentences and the first `pair_pages` pages of Chinese
   Wikipedia, split by the same lexicon. The pairs found nowhere are listed for the
   reviewer as places to look. The table of pairs is built once from those sources, with
   the words the build has that day, and kept under `data/texts/`. It is not made again
   when they change: the check only points.

**Why the last check only points.** Used as a refusal, with Tatoeba alone, it would refuse
sound sentences. Measured in December 2026 on Tatoeba's own sentences, each checked
against all the others: 21 in 100 of those readable with level 1 of the 2021 standard's
list (4.10) hold a pair found nowhere else, 32 in 100 with two levels, and 60 in 100 over
the whole list. A passage of six sentences would almost never pass. A pair nobody has
written is a reason to look and not a fault.

**What these checks cannot see** is whether a text uses a construction the learner has not
met. A pattern that turns on a word, as a 把 sentence does, is caught by check 3 when its
word is not yet allowed. One that is a matter of word order alone is left to the reviewer
(4.14).

**The split is kept.** The owner's decision: a text keeps the split it passed with. The
words that check 2 finds in a sentence or a statement are written into its `items` once,
and they stay until a rewrite replaces the sentence (3.1). A build makes each phrase of
the bank from those items and splits none again. So a learner is given a text with the
words its reviewer read it with, whatever words the build has gained since.

- **A word added changes nothing.** A later tier may add a word written as two words that
  stand side by side in a sentence of the bank, as 吃饭 is beside 吃 and 饭. The sentence
  keeps its two items, and a sentence written after that has the one. The two then stand
  differently in the bank, each as it was read. A short form that a later list makes a
  built word of its own stays, in the same way, the short form it was read as (4.4).
- **A word lost refuses the text.** An item is in the build while its `node` is a built
  word and, where `short` is 1, while the term's row of `terms.tsv` still gives its `text`
  as the short form. The items that count are those of a text's sentences and of its
  questions' statements, the statement of a question that was refused left out, since no
  build makes a phrase of it (4.12). `link` stops, and names `texts check`, where such an
  item of an accepted text is not in the build (3.1). That command reads the text again,
  check 2 fails on the item, and the text is dealt with as 4.12 deals with any that fails:
  one that is `accepted` or `withdrawn` becomes `refused`.
- **Which words a sentence is first split with.** `texts check` first runs the stage
  `select`, which can be run alone (file 01 section 4.1), and takes the words that stage
  gives: those of the curation files as they stand, with the sources as a build last
  parsed them. Where no build has parsed the sources yet, the command says so and reads no
  text. A sentence split with a word that the next build turns out not to have is caught
  there, as any lost word is. `texts take` runs that stage too, for the same words, where
  it has to tell whether an item is still in the build (4.12).
- **A later version of the checker** runs every check on the items a sentence has. It
  splits only a sentence that has none.

### 4.14 The reviewer

A reviewer is a model run outside the program on task sheets that `texts sheet reviewer`
writes. Each task is a file of its own, to be answered in a fresh session, so that one
answer cannot lean on another. There are four tasks.

**`read`: what the Chinese says.** The sheet gives the sentences of one text, then the
statement of each of its questions, whole and marked as a statement. It gives the taught
meaning of each of their words, which for a technical term is the English the text is read
with (4.12), the names of the brief, its patterns, and the pairs of check 7. On a second
review it also names the sentences to look at (4.12). It does not give the writer's
English, the facts or the brief's purpose. The reviewer answers a fixed list.

| Asked | Refuses the text when |
|---|---|
| What each sentence says, in English | (Used by `compare`, below) |
| `grammar`, for each sentence: `sound`, `faulty` or `unsure` | Any sentence is not `sound` |
| `natural`, for each sentence: `yes`, `no` or `unsure` | Any sentence is not `yes` |
| `sense`: each word used in a meaning other than its taught one | Any word is listed |
| `names`: each personal name that is not among the names given | Any name is listed |
| For each pair to look at: natural side by side here, or not | Any pair is not |
| `constructions`, for each sentence: any construction outside the patterns given | Any is named |
| `joined`: whether the sentences tell one connected thing | The answer is no |
| `facts`: the separate facts the passage states | There are fewer than `facts_min` |

An `unsure` refuses. A text that a reviewer cannot vouch for is not put before a learner.
A statement is judged as a sentence is, by every row but `joined` and `facts`: a learner
reads it and hears it as they do a sentence of the passage. Those two rows are asked of a
text of more than one sentence. A `describe` text is one sentence, so neither is asked of
it and neither can refuse it.

**`compare`: whether the reviewer read what the writer meant.** The sheet gives, for each
sentence and each statement, two English renderings with nothing to say whose they are:
the reviewer's, from the `says` of its `read` record (2.3), and the writer's. A proved
reviewer says `same` or `differ`, and as in every task it is one that wrote no revision of
the text (3.1). One `differ` refuses the text. A sentence that two readers take
differently is a sentence a learner may take wrongly. A sentence or statement with no
`meaning` (2.3) is left out, and a text with none at all is given no `compare` task: there
is no second rendering to set beside the reviewer's. Such a text was written by a person
for readers of Chinese, and is held to every other task asked of its kind. A text one of
whose terms has been given another English counts as having no `meaning` either, from the
`use` record that names the term (4.12).

**`answer`: whether a question needs the passage, and all of it.** The sheet gives a
statement with the place that its `gap` names left blank, and no other place where the
same text stands, the four choices in an order set by the sheet, and some text. The
reviewer chooses, or says the text does not settle it.

| The text given | Runs | Refuses the question when |
|---|---|---|
| None | `blind_runs`, the choices in a new order each time | The right choice is made in two or more: the question can be answered without reading |
| One sentence of the passage, for each sentence in turn | `single_runs` each | The right choice is made in every run on any one sentence: the question does not need the passage joined |
| The sentences the question rests on, and no others | `blind_runs` | The right choice is not made in every run: the sentences the writer named do not settle it |
| Where it rests on more than two sentences: those sentences with one left out, for each in turn | `single_runs` each | The right choice is made in every run with any one left out: that sentence is not needed |
| The whole passage | `blind_runs` | The right choice is not made in every run: the question is unclear, or its answer is wrong |

- The first test is the standard one for whether a reading question depends on its passage
  (Tuinman 1973 to 1974; Katz and others 1990; both read in summary only). The second is
  this design's own rule, and published work on whether such items measure more than one
  sentence is divided (Shanahan, Kamil and Tobin 1982). The third is there because of what
  an answer counts for: a right answer credits the words of the sentences named, and a
  wrong one sends them to review (4.19), so those sentences must be the ones that settle
  it. Check 6 of 4.13 can see only that two are named. The fourth is the third turned
  round: a sentence that is named and not needed would have its words credited for
  nothing. Where two are named, the second test has asked this already.
- Each run is a sheet of its own. Its ID includes the version of `reviewer.md`, the text
  code and revision, the review round (the initial review or its `use` record), the
  question number, the row of the table above, the sentence positions that row selects,
  and the run number counted from zero within that case. A question stays in its initial
  round until a `use` record names its statement. Its round then follows the latest such
  record in this revision. A withdrawal over another sentence leaves this question's
  sheets, and the answers filed so far, in the round they were in. `texts take` refuses a
  run of an earlier round than the question is now in, and makes the record from the runs
  of one round. The choice order is fixed for that run. Two runs therefore keep separate
  answers even if they show the same text and choices in the same order. Generating the
  sheets again reproduces the same IDs and choice orders. `texts take` keeps each answer
  beside its sheet and adds the question's one `answer` record when every required run of
  this review is filed. The record names those sheets.
- A text of the kind `passage` keeps the questions that pass (4.12). Once each of its
  questions is judged and none has passed, the review has refused the text, as a `read`
  that fails refuses it (4.12, step 5). An `introduce` or a `describe` text has no
  question, and needs none.

**`source`: whether a text about a term says only what its sources say.** It is asked of
an `introduce` and of a `describe` text. The sheet gives the text's sentences and the
`sources` of its brief: the stretches written by people in which the term occurs (4.12).
The reviewer lists each thing the text says of the term, and marks it `stated` where the
sources say it, `contradicted` where they say otherwise, and `absent` where they do not
say it. One `contradicted` or one `absent` refuses the text. So does a list with nothing
`stated` in it: a text that names its term and says nothing of it gives a learner nothing
to take, and a describing sentence is there to say what the term is. The writer is told to
say of a term only what its sources say, and no other task holds the text against them: a
definition that reads well and turns a relation round would pass `read`, `compare` and
every check by rule.

**Proving a reviewer.** `texts prove MODEL VERSION read` writes `prove_n` sheets, each a
`read` task of one sentence, and nothing on a sheet says which kind its sentence is.

- **Which answers belong to a proof.** Each run of the command without `DIR` makes a new
  draw. It gives the draw an ID, which every sheet's ID includes, and keeps the draw's key
  under `data/texts/prove/`: `{ draw, model, version, task, instructions, cases }`, where
  `cases` pairs each sheet's ID with `sound` or `damaged`. The key stays there, and only
  the sheets go to the reviewer. A new draw replaces the last for that reviewer and task.
  With `DIR`, the command scores the folder only where it holds one answer to each sheet
  of that draw and no other answer, each with the reviewer's `by` (2.3), and where the
  instructions are still those the draw was made under. Otherwise it adds no row. Nor does
  a second scoring of one folder, since the row names its draw.
- **Half are sound**: sentences from Tatoeba that split in full into built words, have
  eight characters or more, and were written by contributors Tatoeba lists as native
  speakers, as file 01 requires of any sentence from that source.
- **Half are damaged by rule.** Each is such a sentence with one change, chosen by the
  sentence's own hash: two neighbouring words exchanged; a measure word replaced by
  another measure word of the build; a grammar word left out; or a word replaced by a
  built word of another part of speech, as the syllabus gives it. A damaged sentence that
  is itself a sentence of Tatoeba is not used.
- **Scoring.** A sound sentence is passed when its `grammar` is `sound` and its `natural`
  is `yes`. A damaged one is refused when either is anything else.
- **The bar.** The reviewer is proved when it passes at least `prove_pass_min` of the
  sound and refuses at least `prove_refuse_min` of the damaged. Both shares go into
  `reviewers.tsv`.
- **How long a proof holds.** For that model, that version of it, and that version of
  `reviewer.md`. A change to any of the three needs a new proof, on a new draw of
  sentences. An answer is taken only where a proof is in force for that reviewer, for the
  task, and for the instructions its sheet was made under, which are those in use: 3.1
  says what becomes of a sheet made under earlier ones. A record already filed stands,
  since its proof was in force when its answer was taken, and no text is reviewed again
  because the instructions have changed. The runs of a question that were answered under
  earlier instructions and have no record yet go with their sheets, and every run of that
  question is asked again.
- **The task `source` has a proof of its own**, and a `source` verdict is taken only while
  one is in force. `texts prove MODEL VERSION source` makes its `prove_n` sheets from the
  fields' pages. The text on each is one sentence of a page that holds two terms of its
  field, and the sources are the stretch of the page around it, that sentence included. On
  half the sheets the sentence is as the page has it, and on the other half the two terms
  have changed places. A sheet is scored by the task's own rule: it is passed when at
  least one thing is `stated` and nothing is `contradicted` or `absent`, and refused
  otherwise. The bars are the same two, and the row of `reviewers.tsv` has the task
  `source`. The proof on `read` is the one that `compare` and `answer` need as well.

A damaged sentence can happen to be sound, so the second share cannot reach one. The two
shares are also what `texts report` shows beside every reviewer's verdicts, so that a
reviewer that begins refusing everything, or nothing, is seen.

**What the proof on `source` does not show.** Its sound sentences stand in their sources
word for word, and its damaged ones differ from theirs by two terms that changed places.
So it shows that a reviewer finds what is plainly there and refuses a relation turned
round. A model's text asks two things more, which it does not show: that a reviewer takes
a faithful rewording as `stated`, and that it catches a false claim worded freely. No
rewording with a known answer, true or false, can be made by rule from the sources on the
machine. A reviewer that fails at the first refuses sound texts and passes no false one.
`texts report` shows how often each reviewer refused at `source`, and `reviewer.md` says
that the words need not be the same. A reviewer that fails at the second passes a false
text, and only a learner's mark would show it. Section 7 has both assumptions, and says
how far each can be tested.

### 4.15 The instructions

The two files below are the whole of what a model is told, besides its sheet. They are
kept in `pipeline/texts/`, and a text's record names the version it was written or
reviewed under. The voice is not a model that reads instructions: its rules are the
settings and checks of 4.16.

**`writer.md`**

```
version: 7

You are writing a short text in Mandarin for a learner who can read only the words listed
in your brief. Nobody who speaks Mandarin will correct your text before a learner reads
it. Write only what you are sure is ordinary, correct Mandarin as it is written on the
mainland. Where the brief cannot be met with natural sentences, say so and write nothing.
A refusal costs little. An awkward text teaches a learner something false.

Your brief gives you:

- `allowed`: every word you may use, each with the meaning the learner was taught. Use no
  other word, and use each word only in that meaning. A word is not allowed because it
  seems easy. A technical term's entry may give a short form. An entry may be marked
  `rude`.
- `carry`: words the text must use at least once. Use them more than once where that is
  natural.
- `names`: the only personal names you may use.
- `patterns`: the grammar the learner has met, each with an example. Use no construction
  outside it.
- `length`, `sentences`, `facts_min`: the least and most characters, not counting
  punctuation; the least and most sentences; and the least number of separate facts.
- `kind`: `passage`, `introduce` or `describe`.
- for a text about a term: `term`, `english`, `short`, and `sources`, which are passages
  written by people in which the term occurs.

For every kind:

1. Simplified characters and Chinese punctuation. No Latin letter and no digit: write a
   number as its word.
2. Plain statements in short sentences. No idiom, no saying, no figure of speech.
3. Do not address the reader. Do not explain what a word means: only a `describe` text
   does that, and only for its `term`.
4. Do not copy a sentence from anywhere.

For a `passage`:

1. Tell one small connected thing in five to eight sentences: who did what, in what order,
   and why.
2. State at least `facts_min` separate facts, and spread them. No single sentence may hold
   what the passage is about. A reader must have to join sentences: who did what before
   what, why someone changed a plan, how two people's choices differ.
3. Where the brief has a `domain`, the first time you use a technical term write its full
   form. After that you may use the short form its entry in `allowed` gives. Where two
   terms of your text have the same short form, write both in full every time.
4. Then write two questions. Each is a true statement about the passage, in Mandarin, made
   of `allowed` words. It must not be a sentence of the passage, hold one whole, or be a
   part of one. It must be true only because of what two or more sentences say together.
   Mark one word or phrase of it as the gap, and give the gap's place as a number. That
   is 0 where the gap's text stands in the statement once. Where it stands there more
   than once, count from the left, from 0, and count only the places where it is a word
   or phrase of its own and not part of a longer word.
5. For each question give three wrong choices. The right choice and the wrong ones must
   all be words or phrases that stand in the passage, and of one kind: four people, four
   places, four times, four things. Each wrong choice must make the statement false.
6. The two questions must have different right choices.
7. Name the sentences each question rests on, at least two. The right choice must stand in
   one of them.
8. Where the brief's `domain` is `speech`, the passage may be a conversation. Begin each
   turn with one of `names` and a colon.
9. Use a word marked `rude` only as something one person says to another in a
   conversation, where a speaker might well say it. Never use one otherwise, and never
   in a question or among its choices.

For an `introduce` text: write a passage as above, with these changes. Use `term` exactly
once, in full, in a sentence whose other words show what kind of thing it is. Use no other
word outside `allowed`. Say of the term only what `sources` say. Write no questions.

For a `describe` text: write one sentence that says what `term` is, using `term` once and
otherwise only `allowed` words. Say only what `sources` say.

Return, in the format your sheet shows: the sentences, one to a line; for each sentence,
what it says in plain English; the facts, numbered, in English, unless the text is a
`describe` text; and, for a `passage`, each question with its gap, its wrong choices, the
sentences it rests on, and its English. The English is for the checks. No learner sees it.

If you are sent findings on a text of yours, write the text again so that the findings no
longer hold. Do not argue with a finding. Where that cannot be done in natural sentences,
say so and write nothing.

Do not judge your own text, and do not say it is good. Others check it.
```

**`reviewer.md`**

```
version: 4

You are checking Mandarin written for learners. Nobody who speaks Mandarin checks after
you, and your answers decide whether a learner reads this text. You are not told who wrote
it or what it was meant to say. Some of the sentences you are given were written by native
speakers, and some have had an error put into them on purpose. You are not told which.

Judge only what is on the page. Do not repair anything and do not suggest another wording.
Where you are not sure, answer `unsure` and say what you are unsure of: an honest `unsure`
is worth more than a guess. Do not be kind. A sound text refused costs a little work. A
faulty text accepted teaches a learner an error.

Each sheet is one task, of one of four kinds.

Task `read`. You are given sentences, the meaning each of their words was taught with, the
personal names that may stand in them, a list of patterns, and perhaps some pairs of words
to look at. A sentence may be marked as a statement: it is a separate sentence about the
others. A sheet may also name sentences to read with special care: judge them as you judge
the rest. For each sentence, statements included:

1. Write in plain English what the sentence says: exactly what it says, not what was
   probably meant.
2. `grammar`: `sound`, `faulty` or `unsure`. It is faulty where a native reader would see
   an error: a wrong measure word, a wrong order of words, a particle missing or not
   wanted, a verb with an object it does not take.
3. `natural`: `yes`, `no` or `unsure`. It is not natural where it is correct and still not
   how it is said: words that people do not put together, or a turn of phrase carried over
   from another language.
4. `sense`: list every word used in a meaning other than the one given for it.
5. `names`: list every personal name in it that is not among the names given.
6. For each pair to look at in this sentence: are the two words natural side by side here,
   `yes` or `no`.
7. `constructions`: name every construction used in it that is not among the patterns
   given.

Then, where there is more than one sentence, for the text as a whole, with any statement
left out:

8. `joined`: do the sentences tell one connected thing, in an order that makes sense,
   `yes` or `no`.
9. `facts`: list the separate facts the text states, in English.

Task `answer`. You are given a statement with a gap, four choices, and some text. The text
may be nothing at all, one sentence, a few sentences, or a whole passage. Choose the one
choice that makes the statement true according to the text you were given, or answer
`cannot tell` where that text does not settle it. Use nothing you know of the world, and
do not guess.

Task `compare`. You are given pairs of English sentences. For each pair answer `same`
where the two state the same facts, and otherwise `differ`, with what differs.

Task `source`. You are given a text about one term, and passages written by people in
which that term occurs. List each thing the text says of the term. Where the text names
the term and says nothing of it, list nothing. For each thing you list, answer `stated`
where the passages say it, `contradicted` where they say otherwise, or `absent` where they
do not say it. A thing is `stated` where the passages say the same in other words: the
wording need not match, and the meaning must. Use nothing you know of the subject. Only
what the passages say counts.

Answer in the format your sheet shows, and add nothing to it.
```

### 4.16 Voicing a text

**The voice's rules.** The owner asked for written rules, and a loop of making and
checking, for each of the three kinds of model: the one that writes, the one that reviews
and the one that voices. The first two read instructions (4.15). A voice reads none: it is
an engine that turns what is dictated to it into sound. Its rules are therefore what it is
given, what is checked of what it returns, and what happens when a check fails. File 05
holds all three, and they apply to a sentence of the bank as to any phrase.

| Part of the loop | The rule | Where |
|---|---|---|
| What the voice is given | The sentence as pinyin as it is said, tone changes included, and never its characters, once at each pace | File 05 sections 4.1, 4.3 and 4.4 |
| What is checked | The pitch of every syllable against its tone, and what a recogniser hears against what was dictated, after the screens for damage | File 05 sections 4.5 to 4.7 |
| On a failure | Where the engine can vary a rendering, up to `make_tries` are made, and the first that passes is kept. A sentence with no approved clip at the careful pace is not ready. | File 05 sections 4.3 and 4.7 |
| In use | The learner's mark, which stands in for a hearing beforehand (below) | File 05 section 4.7 |

Three things differ for the bank.

- **One voice to a passage.** Every sentence of a passage, and the statement of each of
  its passed questions, are made in one generated voice, and the bank's passages are dealt
  among the generated voices that have both paces by their codes. A passage read by two
  voices in turn would be a strange thing to hear, and making every sentence in every
  voice would double a store that is already large.
- **Approved without a hearing.** A clip of a lesson is approved only after the learner
  has heard it through and found no damage. A clip of the bank is approved on file 05's
  screens and its two checks alone, by the rule of file 05 section 4.7. The owner's
  decision: for tier 1 the bank is about four hours of sound, against one hour for the
  lessons' clips, and nobody should have to sit through it.
- **A sentence with no approved clip at the careful pace** after file 05's `make_tries` is
  not ready, as file 05 has it for any phrase. Its passage is then not in the build, and
  `texts report` lists it.

**What stands in for the hearing** is the learner's mark in use. A clip marked in a
reading is played first on the learner's review page, as file 05 has it for a clip marked
in a lesson, and is made again if they reject it there.

**Nothing is spoken by a model while the program runs.** The clips are files like any
others, fetched and decoded a step ahead as file 07 does for a lesson. The owner's
condition was that voicing must not slow the program, and it adds no work to it.

**Speed.** Two things set how fast a sentence of a passage is heard.

**The pace is file 05's**, as for any phrase, and both paces are the voice's own speech.

- The pace a sentence plays at is file 05's rule for a phrase: careful until the learner
  is firm by ear on each of its words, natural after.
- "Hear it again", in a step that only plays a sentence, plays the careful clip of the
  same voice, where file 05's setting `audio.replay_slows` is on. Nothing is being
  answered there, so the slower clip comes at the first asking. It is asked of
  `audio_model` with the pace named.
- File 05's setting `audio.pace` fixes one pace for everything, passages included.

**The speed is the learner's.** The owner's decision: a passage is to play at a speed the
learner can change, by stretching the clip in time with its pitch kept.

- In a reading two keys, "slower" and "faster", step through `reading_speeds`: 0.75, 0.85,
  1, 1.15 and 1.3 times the clip's own speed. At the slowest step "slower" does nothing,
  and at the fastest "faster" does nothing. The band under the stage shows the two keys
  and no number.
- The choice is kept as the preference `reading.speed`, which starts at 1. It holds in
  this reading and the next, until the learner changes it. Settings show it too (file 07
  section 4.21).
- **What it changes** is every play of a sentence of the passage or of a question's
  statement. By file 07's moments (its section 4.14) these are the statement at `confirm`
  after the question, the sentence at `model` after it is read aloud, and each `sentence`
  heard through (4.18). The sentence that "hear yourself" plays after the learner's own
  recording, which is no moment, follows the speed too (file 07 section 4.15).
- **What it does not change.** Nothing a card plays is stretched, and nor is the clip of a
  name that was touched (the moments `card` and `name`): a card's word clip and its
  describing sentences play as they were made. Nothing outside a reading is. And no answer
  is ever lined up with a stretched sound: file 06 judges a sentence read aloud against
  the clip as it was made, and the curve drawn is that clip's, whatever speed the sentence
  is then heard at.
- A change is heard from the next step, and "hear it again" plays the sentence in hand at
  the new speed: the core makes that sound when "hear it again" is pressed, and the step
  that file 07's `lesson_key` returns carries its clip.
- The sound is made by file 05's `audio_stretched` (its sections 3.3 and 4.10). Where the
  words light as they are said, in step 4 of 4.18, the lesson engine divides the clip's
  spans by the speed that command returns before it sets when each word lights. An attempt
  that lists such a play among its `clips` records the same speed with it (file 07 section
  2.1), so that two plays of one clip at two speeds can be told apart. Its `reference`
  names no speed: an answer is compared with the clip as it was made.
- **The tones must come through unchanged**, since pitch carries them. Section 8 tests
  that: a clip stretched to each speed has to pass file 05's pitch check as the clip
  itself did.
- **Why the steps stop where they do, and what the speed is for.** The library's author
  says it sounds best between 0.75 and 1.5 times (file 05 section 5), so the slowest step
  is 0.75. Nothing in what file 05 records of slowed speech (its sections 4.3 and 4.12)
  says a stretched sentence teaches more. The speed is the learner's convenience, and the
  careful clip, with its pauses, stays the better way to hear a sentence slowly. The
  careful clip at the slowest step is 0.6 of natural speed, and nothing plays slower.

**Size.** As an order of size, tier 1's 204 passages hold about 26,000 syllables with
their questions. At both paces that is about four hours, and about 0.4 GB as the FLAC
files of file 05.

### 4.17 Which passage a learner is given

The program checks one thing about a text: that the learner can read it.

**A passage can be read** when it is in the build, this learner has not marked it (4.12),
and every word of its sentences is met (file 02 section 4.5). Names are left out of that
count, and a short form counts as its term. An introducing passage can be read when every
word of it but the term it teaches is met, and every other word of the term's first
describing sentence is met as well: the card that opens in that reading is then able to
say what the term is.

**A question can be asked** when every word of its statement is met, and it has not been
**used**. A question is used once an attempt at it exists: an answer, or a "don't know".

`lesson_start("reading", rect)` takes the first of these that exists:

1. **An introducing passage that is wanted**: one that can be read, whose term is unmet
   and belongs to an open field (4.7). The passage of a rude expression is wanted only
   while the expression is itself a destination, as a loop would bring it in no other case
   (4.8). Among several, the one whose term comes first in its field's order, and of two
   for one term the one with the smaller ID.
2. **A passage never asked**: one that can be read, with no question used and a question
   that can be asked. Its first such question is the one asked.
3. **A passage asked once, long enough ago**: one that can be read, with one question used
   and the other able to be asked, where at least `reading_again` passage questions have
   been used since. That other question is asked.

Where none exists, no reading is on offer (4.24). More words learned bring more passages
into reach, and nothing else does.

**Among several passages** of rule 2 or of rule 3, the one taken has the most words whose
`read` is not firm, by `learner_confidence`. The smaller ID settles a tie. A reading is
there to tell the program something, and a passage made wholly of words held firm tells it
least. A learner who starts reading late is therefore given passages near their edge
first, and the early steps' passages last.

**This is where `r` is kept at 1.** No passage is ever shown with a question that was
used. It comes back at most once, with the other question, whose answer the making of the
text has ensured is different (4.13).

- **A reading left before its question is answered uses nothing.** The same passage and
  question may be given next time.
- **What was shown is read from the record.** File 02's `learner_readings` returns the
  questions used, in order, the passages this learner marked, and the words whose cards
  were opened (its section 3.5). The attempts of `passage_pick` name their passage and
  question in the prompt, and the events name theirs, so no table is kept and replay needs
  none.

### 4.18 A reading, step by step

A reading is a run of the lesson engine. Its steps are these.

1. **The page** (the step kind `page`). The passage stands on the stage whole, in the
   Chinese face, as a paragraph. A conversation starts each turn on a line of its own.
   There is no picture, no spelling and no English. A name carries the line that Chinese
   print sets under a proper name. The first mention of a technical term carries the dots
   that Chinese print sets under a word to mark it. The learner reads at their own pace,
   and nothing is timed. A word may be touched for its card (4.21). "Go on" ends the step.
2. **The question** (4.19). The passage stays where it is. The statement appears beneath
   it with its gap, and the four choices beneath that, in a row along the lower edge of
   the stage (file 07 section 4.1). After the answer, a `confirm` step shows the statement
   complete, plays its clip, and lights the sentences it rests on. The passage stays on
   the stage through it, and no verdict squares are drawn: the answer is about no one
   item.
3. **Reading aloud** (4.20). For each sentence chosen, at most `reading_says`: the
   sentence is lit, a blue line round it shows the open microphone, and the learner reads
   it aloud. The result is drawn in the foot of the stage, as file 07 draws a spoken
   answer's (its section 4.15): the learner's curve over the clip's, a box to each
   syllable asked, with each syllable at fault outlined. It is drawn whatever the first
   word's verdict was, since a sentence's result is its words'. The sentence's clip then
   plays.
4. **Hearing it through.** One `repeat` step for each sentence, in order: its clip plays,
   each word lighting as it is said, by the clip's spans, as in file 07's `strip` step.
   The learner may say the sentence after it, as practice that nothing judges, or go on.
5. **The end.** The run ends without a closing screen: no score, no count. The opening
   screen returns. The row beneath the stage is empty throughout: a reading has no items.

- **Leaving.** A reading is paused and left as any run is (file 07 section 4.11). What was
  answered stands.
- **Speed.** The keys "slower" and "faster" act at every step of a reading (4.16).
- **A reading that introduces a term** has steps 1 and 4, with the term's card opened
  within step 1 (4.22). It asks nothing.
- **Marking.** The marking key offers the sentence in hand, as a text, and the clip last
  played (4.12; file 07 section 4.18). On the page the sentence in hand is that of the
  word a finger last lit, and there is none until a word has been lit. In the question and
  its `confirm` it is the statement. In steps 3 and 4 it is the sentence being read or
  played.
- **Where the learner touches the stage** is read by the core, as every touch is in a
  lesson: a finger lights the word under it, a slide moves the light, and a lift on a word
  asks for its card. How a click names a word where no trackpad can be read is on the
  README's list for the build.
- **An example first.** Before the first `page` step of a profile that has no
  `passage_pick` attempt, file 07 plays one more of its silent examples: the program's
  hand rests on a word of a blank text, lifts, and a card opens.

### 4.19 The question: `passage_pick`

| | |
|---|---|
| Prompt | The passage, and beneath it the statement with its gap |
| Answer | One of four written choices, each a word or phrase of the passage |
| Evidence for | The `read` of every word in the sentences the statement rests on, as indirect evidence |
| Pass mark | 1 |
| Guess chance | One in four |
| Scorer | `lesson.pick` |
| Tries | One |
| Context | `reading` (file 00 section 6) |

- **The statement is not in the passage.** It says something that is true because of two
  or more sentences together (4.13, 4.14). A learner who finds the choices in the text has
  found nothing: all four are there.
- **One try.** A second choice among three, after the first was shown wrong, would be
  worth little, and nothing here needs it.
- **What the attempt names.** An attempt must name a node (file 00 section 6), and a
  passage is none. It names the first word of the statement that tracks `read`, with that
  skill. Check 6 of 4.13 sees that a statement holds such a word. A choice would not
  serve: it may be a name, which tracks nothing. File 02 takes no direct result from an
  attempt of this type: no grade, no first try for that word, no observation of pace, and
  no mix-up.
- **The prompt records** the statement as its `phrase`, and, in a field `passage`, `{
  passage, question, rests_on, words }`: the passage, the question's `ord`, the phrase IDs
  of the sentences it rests on, and the words that a right answer credits. The places of
  the choices hold their text.
- **A right answer** gives each word in `words` indirect credit for `read`, of the weight
  `passage_credit`. `words` is every word of the sentences rested on that tracks `read`,
  with three kinds left out: names, short forms, and any word whose card the learner
  opened in this passage (4.21). The list is settled when the answer is given. A card
  opened while the question waits leaves its word out. A card opened after the answer
  changes nothing of an attempt already recorded: file 02 credits the words that the
  prompt names, and replay reads the same list.
- **A wrong answer, or "don't know", changes nothing in memory.** A learner can miss the
  point of a passage with every word of it known, so the miss is laid on no word. Each
  word in `words` whose `read` is not firm becomes owed in review, with the purpose
  `passage`, until its next first try, at the front of the stream, where file 02 section
  4.12 places it. That is how the miss reaches the words that may have caused it: each is
  asked on its own, soon.
- **The words of the statement itself earn nothing**, and neither do words in sentences
  the statement does not rest on. They were read past, and file 00 gives nothing for that.
- **The weight is small.** A right choice among four may be a guess, and some twenty words
  share it. Two right answers that rest on the same word give it 0.19, which is below what
  file 02 asks before it marks anything as probably known.

### 4.20 Reading a sentence aloud: `sentence_say`

Nowhere else is a phrase the subject of a spoken question. File 06 section 2.3 makes this
exercise the one case.

| | |
|---|---|
| Prompt | A sentence of the passage, lit. Nothing is played before the answer. |
| Answer | Spoken |
| Evidence for | The `read_aloud` of each word asked |
| Pass mark | 0.5, which file 06 fixes |
| Scorer | `speech.say`, under file 06's proof `connected` |
| Tries | One. A second reading, with the result of the first on the stage, would be an echo. |
| Context | `reading` |

- **The words asked** are the words of the sentence that track `read_aloud`, with three
  kinds left out: names, short forms, and any word whose card the learner opened in this
  passage. Every syllable of an asked word is asked for, and no other syllable is. A word
  that stands more than once in the sentence is asked at its first place alone, so that
  each word asked has one part and one chance.
- **Which sentences.** Those with at least one asked word, ranked by how many of their
  asked words are not firm for `read_aloud`, then by how many asked words they have, then
  by their place in the passage. The first `reading_says` are read aloud, in the order of
  the passage.
- **The attempt's node** is the first asked word of the sentence. Its score and
  correctness are that word's: file 06's rule for an answer, taken over that word's own
  syllables. Where that word cannot be told, the answer cannot (file 06 section 2.3), and
  the sentence gives nothing. Whether its other words should still count is on the
  README's list for the build.
- **The clip the answer is lined up with** is the sentence's own, chosen as file 07
  chooses it for any spoken question that plays nothing first (its section 4.15). It is
  the clip that plays after the answer, and it plays at the learner's speed, though the
  answer is lined up with it as it was made (4.16).
- **Each other asked word is an attempt part** with the skill `read_aloud`, its own score
  and correctness by the same rule over its own syllables, and `whole` 1: the learner said
  that word in full. File 02 takes it as a direct first try for the word, as it takes a
  character handwritten inside a word. A word that file 06's rule cannot tell gives no
  part, and none for its syllables.
- **The syllables' own parts** are as file 06 lists them, for the sounds of the words that
  came out `right` or `wrong`. They stand first, in the order said, and the words' parts
  after them, in the order of their items (file 06 section 2.3).
- **The guess chance of each word** is worked out by file 07's rule for a spoken answer,
  from that word's judged syllables. The attempt's own `guess_chance` is the first word's.
  The prompt records every asked word in a field `said`, as `{ word, ord, guess_chance }`,
  where `ord` is the `ord` of the word's item in the sentence (file 01). File 02 reads a
  part's chance there, by its word.
- **A right word is graded `good` and gives no observation of pace.** The time taken is
  the time to read a sentence, and says nothing of one word.
- **Where it cannot be judged**, because no proof holds or the microphone is not in use,
  step 3 of a reading is left out. Nothing takes its place.

**Saying a sentence after its clip**, in step 4, is file 07's `repeat`: stored with its
recording and the context `practice`, and never scored. A sentence of the bank has no
pattern for the attempt to name, so it names the sentence's first word that is not a name.

### 4.21 Cards in a reading

Touching a word of the passage asks for its card. The card is the word's card of file 08
section 4.9, laid beside the word.

| The word | What a touch does |
|---|---|
| A technical term | Its card, always: its shown English, its short form, its describing sentences, and its clip |
| A word with a meaning, not firm for `read` | Its card: the picture of its first meaning, and its clip |
| A grammar word, not firm for `read_aloud` | Its card: file 07's later mark, and its clip |
| Any other word | Nothing. The program holds that the learner knows it. |
| A name | Its clip plays. There is no card. |

A card opens at any step of a reading, except while a sentence waits to be read aloud.

**Consulting.** Opening a card in a reading is recorded. `learner_mark_consulted(passage,
phrase, ord)` appends a `consulted` event that names the word, once for each word in each
passage. The one card that is not recorded is that of the term an introducing passage
teaches (4.22).

- **Nothing in memory changes.** A card opened is not an answer.
- **The word is owed.** Its `read` and its `read_aloud`, where it tracks them, are owed in
  review, with the purpose `consulted`, until each has its next first try. Where they
  stand in the stream, and when one of them has to wait, is file 02's to say (its section
  4.12).
- **The word is not asked in this passage.** It earns nothing from the passage's question,
  and its syllables are not asked for when its sentence is read aloud, in this reading or
  in a later one of the same passage. An answer given just after the picture was seen and
  the sound heard would show nothing.

### 4.22 A passage that introduces a term

A term that needs its context (4.5) is met in an introducing passage of its field.

1. The passage is shown as any other. Every other word of it is met. The term stands once,
   in full, with the dots of a first mention under it, in the program's blue.
2. "Go on" opens the term's card by itself, laid beside the term as a touch on it would
   lay it (file 07 section 4.18): its shown English, its short form where it has one, and
   its describing sentences. Its clip plays. A describing sentence plays when touched. The
   reading is still in its `page` step.
3. "Go on" again closes the card, ends the `page` step and records the term as taught:
   `learner_mark_introduced`, called with the passage in place of a loop, names the term
   and its concept, which the card showed by its English. It names nothing else. A loop
   shows each thing an item needs, and a reading does not: no character, part or sound of
   the term was presented here, no picture of what a character hints at was shown, and no
   stroke order was traced. What the learner had not met of these stays unmet (file 02
   section 4.5).
4. The passage is heard through, as in step 4 of 4.18.

- **The term's card is never a consulting in this reading**, whether it opens by itself or
  at a touch on the term. The term is being taught here, and what review owes it
  afterwards is the next point's.
- **The term is not asked in the reading that introduced it.** Its skills are unasked from
  then on. Review asks them, with English where a picture would stand (4.6), and asks each
  only once the sides of the term that it rests on, by ear, by sight or in writing, have
  nothing left to teach (file 02 section 4.12).
- **What the reading did not present is taught later, in a loop.** The term is then a met
  word with something left to teach, which makes it a candidate while its field is open
  (file 02 sections 4.5 and 4.10): a character, part or sound it needs is unmet, or a
  character of it has never had its stroke order introduced. The loop that brings it
  teaches what is still owed. Writing alone is due when all the term's prerequisites
  are met and only stroke order remains to be taught.
- **A term already proved cold** is met, and its introducing passage is then never wanted
  (4.17).

### 4.23 Names

A text about people needs names, and a name is not vocabulary.

- **A small fixed set**: `curation/names.tsv`, at most `names_max` rows, drawn up when the
  first bank is planned. Each is a full personal name as the mainland writes one, with its
  reading.
- **A name is built as a word** with `word.name` 1, so that it has a reading and clips. It
  means no concept and tracks no skill. It is never a candidate, has no tile on the map
  and no card, and counts as met wherever this file asks whether a text's words are met.
  Its characters need not be met.
- **On the stage** it carries the line that Chinese print sets under a proper name, so the
  learner sees that it is a name and not a word they have forgotten. A touch plays its
  clip.
- **It is never asked.** No syllable of a name is asked for when a sentence is read aloud,
  and a name earns nothing.
- **A text with a name outside the set is refused.** A name that is no built word does not
  split, so check 2 of 4.13 refuses it, and check 3 refuses a speaker who is not of the
  set. A name written with built words, as 小明 is with 小 and 明, splits into those words,
  and where it is no speaker it passes both, so the reviewer is asked to list any name
  that was not given to it (4.14).

### 4.24 The offer on the opening screen

Reading is an offer of its own on file 07's opening screen, beside the loop and review.

- **Where.** At the upper edge of the screen between the two halves, as the spelling
  lesson's offer stands at the lower edge.
- **What is drawn.** Three short rows of pale bars, as lines of text are. Where the
  reading would introduce a term of an open field, the bars are in the program's blue, the
  colour of a route.
- **It is never the suggestion.** File 02 suggests a loop, review, or the opening checks.
  Reading is there to be chosen. The arrow keys or Tab reach it, and "go on" starts it.
- **It is absent** while `lesson_start("reading", rect)` would find nothing (4.17).

There are still no words on that screen.

### 4.25 Settings and starting values

In `config.toml`:

| Name | Starts at | Used in |
|---|---|---|
| `attest_min` | 2 | 4.3 |
| `field_reserve` | 1,800 ticks, a quarter of the turn, which is six wedges of file 08's `top_span_min` | 4.9 |
| `reading_start`, `step_size` | 150, 50 | 4.11 |
| `encounters_min` | 10 | 4.11 |
| `target_share`, `chars_per_word` | 0.4, 1.6 | 4.11 |
| `passage_chars`, `passage_chars_early`, `early_until` | 80 to 150; 80 to 100; step 300 | 4.10, 4.11 |
| `passage_sentences`, `facts_min` | 5 to 8; 6 | 4.10 |
| `brief_targets`, `target_window` | 15; 3 | 4.11 |
| `field_base` | 300 | 4.11 |
| `brief_sources` | 3 | 4.12 |
| `rewrites_max` | 2 | 4.12 |
| `pair_pages` | 200,000 | 4.13 |
| `blind_runs`, `single_runs` | 3, 2 | 4.14 |
| `prove_n`, `prove_pass_min`, `prove_refuse_min` | 200; 0.85; 0.8 | 4.14 |
| `names_max` | 12 | 4.23 |

In the program:

| Name | Starts at | Used in |
|---|---|---|
| `finder_max` | 9 | 4.9 |
| `reading_says` | 2 | 4.18, 4.20 |
| `reading_speeds` | 0.75, 0.85, 1, 1.15, 1.3 | 4.16 |
| `reading_again` | 30 | 4.17 |
| `passage_credit` | 0.1, kept with file 02's weights | 4.19 |

With `brief_targets` at 15, the 17 passages of a step are written to carry 255 words
between them, about five passages for each of the 50 words the step adds. A word also
stands in passages that were not written to carry it, and the steps after its own top it
up where it is still short (4.11). `encounters_min` is therefore asked only of a word that
entered the order `target_window` steps before, and `texts report` shows what the bank
really gives each word.

### 4.26 The shared example

- **The field.** 电脑 is on the list for computing and in tier 1. `resolve terms` accepts it
  with `technical` 0: it stands on the fields sheet in the wedge of computing, and its
  card there shows the picture of a computer. 软件 is on the same list and in no built tier.
  It is technical, and its card shows `software`.
- **The usual order.** `learner order` puts 你好 and 好 among the first 150 words. Both are
  in the `allowed` of every brief of step 150, 好 with the meaning "good" and 你好 with
  "greeting".
- **A brief** of step 150 has 好 among the words to carry. The writer returns six sentences
  about two people who meet. One has 你好 in it, and a later one has 好.
- **The checks by rule.** Check 2 splits the first of those so that 你好 is one item,
  `word:你好:ni3hao3`, by longest match. The 好 of the later sentence is `word:好:hao3`. Both
  are on the list, so check 3 passes.
- **The reviewer** is given the six sentences and the taught meanings. It reads them,
  finds them sound, and lists no word under `sense`: 好 means good where it stands. Its
  English agrees with the writer's.
- **The clips.** `clips make` voices each sentence at both paces. The sentence with 你好 is
  dictated as `ni2 hao3`, as file 05 dictates the word.
- **A reading.** A learner who has met 160 words is offered reading, and takes it. They
  touch 好: nothing opens, since their `read` of 好 is firm. The statement rests on the
  sentence with 好 and on one other. They choose rightly, and 好 gains 0.1 of indirect
  credit for `read` with the other words of those two sentences.
- **Aloud.** The sentence with 你好 is lit. They read it, and each syllable is judged. 你好 is
  the first word asked, so the attempt names it. It was said rightly, and file 02 takes a
  direct first try for its `read_aloud`, graded `good`. Each other asked word has a part
  with `whole` 1, and is taken in the same way.

## 5. Technology choices

| Choice | Why | Evidence checked | Fallback |
|---|---|---|---|
| The bank is written and reviewed before a build, by models run outside the program. | The owner's decision. It also keeps the program fully local and fast, and lets every text be checked before a learner sees it. | Two published studies, read in December 2026. One had a 70-billion-parameter model write Chinese stories at HSK levels 3 to 5 and found 1.72% of characters outside the list, and did not test levels 1 and 2 (arXiv 2512.18362). The other rewrote text to a level, and on the easy levels of Chinese its methods kept between 33% and 66% of content words inside the list, with none keeping all (arXiv 2604.05302). Sizes of models that fit this machine were taken from their cards by a research pass and not read again. | None is needed: the bank is data |
| Whether a text keeps to its list is checked by rule | Both studies show that a model's own word for it is not enough | As above | |
| A reviewer's verdict counts only after it is proved on known answers | A model that judges Chinese may not agree with people | In the first study, a model's ratings of Chinese grammar agreed weakly with human raters: a correlation of 0.281 | A Mandarin speaker's reading of a sample, where one is ever at hand. Nothing waits for it. |
| No check of grammar by rule | Nothing open was found to make one from | The research pass found no open lexicon of which Chinese verbs take which objects. The one treebank of Simplified text with an open licence holds 4,997 sentences (UD Chinese-GSDSimp, CC BY-SA 4.0). | The pairs of 4.13, which only point |
| A text is split by file 01's three conditions, with the build's own lexicon | A sentence of the bank is a phrase, and one rule for all phrases is one rule to test | File 01 | |
| OpenCC, for turning Traditional and Taiwan forms into the mainland's | It ships phrase tables as well as character tables | Apache 2.0, from its repository. Its conversion `tw2sp` is the one used. | The conversion groups alone |
| The dumps are read as a stream by `resolve terms` and `texts check`, never by `build` | A build must not need 4 GB of sources | Sizes measured in December 2026 | A cut of the dump kept beside it |
| A text's file is JSON, one field to a line, with its Chinese written as it is | Python's standard library reads and writes it, and a change shows as a small diff | Design choice | |
| A passage's pace is one of file 05's two, and its speed is the learner's, changed by file 05's `audio_stretched` | The owner's decision. The careful clip is kept because its pauses help and no stretching makes them (file 05 section 4.4). | File 05 section 5 has what was read about stretching sound with its pitch kept | The two paces alone, if no method keeps the tones |
| The dots under a term and the line under a name are set by CSS | The web view sets text, and both are ordinary marks of Chinese print | MDN lists `text-emphasis-style` as available in all current browsers since March 2022. A W3C table of tests shows WebKit placing the marks over and under. Not tried in this app's web view. | The page draws them itself, from the positions of the characters |
| No new crate | A reading is a run of the `lesson` crate, and terms and passages are read through the `graph` crate | Design choice | |
| A term is found by a scan of the English strings in memory | A few thousand short strings | Design choice | An index, if a field ever holds far more |

## 6. Failure cases

| What happens | What the learner sees |
|---|---|
| A build has no field | The fields sheet is not offered, and the map has two sheets. |
| A build has no passage | No reading is on offer. Nothing else changes. |
| A term's English is not confirmed | The English with a question mark, wherever it is shown by itself. A ring of choices shows no mark (4.6). |
| A term that needs its context has no introducing passage in the build, or no describing sentence that is ready | The term is held back (4.5). Its tile is on the fields sheet and its card shows its English. It is on no route, and set as a destination it has no route yet. It can be tried from the map. |
| A field has fewer than two met terms | A question about a term cannot make a field of choices. Its skill stays unasked until it can, as file 07 has it for pictures. |
| The learner sets a destination in a field at a few dozen words | The route teaches the terms with their characters, as any word is taught. Reading in the field waits until the words of its passages are met. Nothing is refused. |
| Every readable passage has been asked | The reading offer is absent from the opening screen. |
| A clip cannot be stretched to the speed asked | It plays at its own speed, and its words light by its own spans. |
| A passage's clip is missing or cannot be played | Steps 3 and 4 leave that sentence out. The page and the question are as they were. |
| The microphone is off, or no proof of `connected` holds | No sentence is read aloud. The rest of the reading is the same. |
| The learner leaves a reading | The opening screen. What was answered stands, and an unanswered question may come again. |
| A passage in a profile is no longer in the build, because it was withdrawn or refused | It is never given. Attempts that name it are kept. |
| The learner marks a sentence | The reading goes on. That passage is not given to them again. |
| The content changes while a reading is open | The open program holds `run.lock`, so `install` refuses (file 01 section 3.1). |
| A word of a passage was met and has since gone back to unmet (file 02 section 4.5) | The passage can no longer be read, and is not given until the word is met again. |

In the pipeline:

| What happens | What `texts` does |
|---|---|
| A reviewer's answers arrive with no proof in force, or from a model that wrote a revision of the text, or a text withdrawn on a mark is read again by the reviewer whose `read` last passed it | `texts take` refuses the file and changes nothing. |
| A text is withdrawn on a mark, and every reviewer with a proof in force is of the model whose `read` last passed it | It stays `withdrawn` and out of the build until a reviewer of another model is proved. `texts report` lists it as waiting for one. |
| An answer arrives for a sheet that was made before its text was written again, for one made under earlier instructions, for one answered before, for a run of a question's earlier round, for a brief that a text already answers, or for a rewrite that its text no longer waits for | `texts take` refuses the file and changes nothing. An answer is taken only under the instructions in use, and an answer to a sheet of a text only where that sheet was made from the text's present revision. A record already filed stands (4.12, 4.14). |
| A sheet's answers do not have the format asked | `texts take` refuses the file and changes nothing, and names the line at fault. |
| A text is refused a third time | It is `refused` in the registry. The next plan writes a new brief for what the bank still lacks. |
| A new version of the checker fails a text that is already accepted or withdrawn, or a word that such a text holds leaves the build | The text is `refused` and the next build leaves it out (4.12). `texts check` prints each such text, and the next plan writes a brief for what the bank then lacks. A build started before that run stops at `link` and names `texts check` (3.1). |
| A list gives a term another English, without naming the earlier one in `reworded_from`, while accepted texts use the term | `texts check` sets each such text to `withdrawn` and prints it with the term and both Englishes. The next build leaves it out until its second review has passed (4.12). A build started before that run stops at `link` and names `texts check` (3.1). |
| A writer answers that a brief, or a rewrite, cannot be done in natural sentences | The answer is filed with the writer's reason, and the text is `refused` (3.1). The next plan writes a brief for what the bank still lacks, under a new ID, and `texts report` counts each writer's refusals. |
| Too few sentences fit a proving sheet's needs: of Tatoeba at the build's size, or of the fields' pages with two terms in one sentence | `texts prove` says how many it found, and makes no sheet with fewer than `prove_n`. |
| The order of teaching, or a field's order, has changed since a passage was written | Nothing. A passage's step is a note of when it was planned, and the report counts it under that step. |

## 7. Untested assumptions

| Assumption | Test | If it fails |
|---|---|---|
| A model can write a natural passage of 80 to 100 characters, with six facts and two questions, from the first 150 words | Hands-on test 7 of the README: the briefs of step 150 given to a writer, and the share that end accepted | Raise `reading_start`. Put the shape of the first passages to the owner again. |
| A model can be proved as a reviewer at 0.85 and 0.8 | Hands-on test 7: `texts prove` on candidate models | Another model. The bars are lowered only with the owner's say. |
| Sentences damaged by rule are like a writer's real faults, and two terms that have changed places are like a writer's false claim about a term, so that a proved reviewer catches those too | Not testable without a Mandarin speaker. The learner's marks in use are the later sign, and `texts report` counts them by reviewer. | More kinds of damage. A Mandarin speaker's reading of a sample, where one is at hand. |
| A reviewer proved on `source`, with sentences that stand in their sources word for word, also takes a faithful rewording of its sources as `stated` | `texts report`: the share of a model's texts about terms that each reviewer refuses at `source`. A sample of the refused is put to a second proved reviewer, and the texts on which the two differ are counted. | Another reviewer. More describing sentences taken from the pages as they stand (4.12), which need no rewording. |
| The `answer` task errs toward refusing a question, so a question it passes does need the passage | A sample of passed questions put to a second proved reviewer | More runs, by `blind_runs` and `single_runs` |
| Writing under control reaches a share of 0.4 for target words | `texts report` | More passages to a step, by the formula of 4.11 |
| The usual order is close enough to a real learner's that the first passages can be read near 150 words | File 02's simulated learners: the number of words met when the first passage can be read | Plan each step against fewer words than its count, by a margin |
| A clip stretched to 0.75 or to 1.3 of its speed keeps its tones, and sounds like the same voice | Hands-on test 2: file 05's pitch check on a sample of generated sentences stretched to each step of `reading_speeds`, and the owner's ear on the slowest and the fastest | Fewer or narrower steps. Then the fallbacks of file 05 section 5. |
| A passage with the most words not yet firm is not too hard to follow | The share of right answers, by how many such words the passage held | A ceiling on that number in the choice of 4.17 |
| A credit of 0.1 from a right answer moves confidence toward the truth | File 02's simulated learners | Tune `passage_credit` |
| A word in a paragraph of 150 characters can be chosen by touch | Hands-on test 1 found it so by touch, slide and lift, and not by where the finger lands: at each of two sizes of the stage 30 words of 30 were chosen right, in 1.5 to 1.7 s at the median, and the first touch was on the word 4 times and once. A word was about 8 mm wide on the pad | Larger characters and a passage that slides; or choosing the sentence first |
| The text written by people is enough that few pairs are listed for a sound sentence | `texts check` run over Tatoeba's own sentences: pairs listed for each | Raise `pair_pages` |
| The fields' pages bear out the terms the dictionary lacks: 97 of laser physics and 120 of plasma and fusion | The report of `resolve terms` | More pages in `field_pages.tsv`. A term still not found is left out. |
| The dictionary's glosses, in normal form, sort terms that need their context from those that do not | Read the report's list for each field | Mark the list's `context` by hand |
| File 06's proof `connected`, which is made mostly on words, holds for a sentence of fifteen to twenty-five syllables read by a learner who pauses where they like | File 06's pair test, counted on sentences alone. For a sample of the bank's sentences a clip is made in a second voice, for the test and for no build, and silences of lengths set by rule are put between some of its words, so that its spans are still known. It stands as the learner against the sentence's own clip. Three things are counted: the test's two shares, with each syllable asked as its own tone and as a wrong one; the share of syllables found at a place that does not overlap the place its spans give, which is the fault that a confident wrong alignment makes and that no `unsure` shows; and how many of those were laid on another word. The assumption holds where, over at least as many sentences as file 06 asks recordings of a proof (`proof_min_cases`), both shares meet the bars that file 06 sets for a proof (its section 4.13: `tone_native_right` and `tone_swapped_right_max`) and no more than `tone_swapped_right_max` of the syllables are found at a place that does not overlap their own. A syllable found there is judged on another's sound, so its verdict is right by chance alone, and the bound is the one a proof puts on a wrong tone taken for right. These bars are fixed before the test is run, and fewer sentences settle nothing. In use, the share of syllables left `unsure` for the reason `alignment` in sentences read aloud is set beside the same share in words. | Reading aloud asks for one word of the sentence, as file 06's `phrase_word` does, or step 3 is left out |
| A sentence of the bank passes both of file 05's checks as often as a lesson's phrase | `clips report` | Shorter sentences, by the writer's instructions |
| The store stays a reasonable size past tier 1 | Measured on tier 1 | Passages at the careful pace alone, which is the pace a passage needs to be in the build (4.16). Where a natural clip would play, the careful one plays in its place, by the order of file 05 section 4.10, and the speed keys make it faster. Or a smaller format when file 05 has one. |
| The dots and the line are drawn by the web view as in a browser | The scaffold | The page draws them |
| Tatoeba holds enough sentences by native speakers, readable with tier 1, for proofs to be drawn afresh | Count them. With the first two levels of the 2021 standard's list (4.10), 3,763 sentences of eight characters or more could be read in full, native or not. | A lower floor on length |
| Learners want a second showing of a passage at all | The owner's use | Set `reading_again` beyond reach |

## 8. Build steps and acceptance checks

Fields and texts are step 8 of the overview's build order. The fields are built first. The
bank needs a build, review and file 05's voices, and reading aloud needs file 06's proof
for connected speech.

1. **`resolve terms`.**
   - A made-up row that fails each test of 4.3 is refused with that test's name, and one
     that fails two is refused with the first.
   - A term found only in the field's text, `attest_min` times, is accepted, and its
     `basis` says so. Found once, it is refused with `use`.
   - English is confirmed by a dictionary gloss, by a conversion-group row and by a linked
     page's title, each in a row made for it. "The laser", "Laser" and "laser" are one
     normal form; "Ohm's law", "Schrödinger equation" and "Wave–particle duality" fold to
     `ohms law`, `schrodinger equation` and `wave particle duality`; "A/D converter" and
     "reliable, trustworthy" to `a d converter` and `reliable trustworthy`; and an
     `english` that holds a Han character or reduces to nothing in normal form is refused
     with `english`.
   - A row whose English nothing confirms is accepted with `confirmed` 0.
   - On a first import with tier 1 present, 电脑 has `technical` 0. Remove it from every
     field for one run, then restore it with tier 1 absent. Its mark is still 0. In a
     separate fixture its first import is with tier 1 absent, so it has 1. Adding tier 1
     keeps it at 1. It then has no tier in the build and no tile on the meanings sheet, no
     loop holds it while no destination is set, and the report names it. Taken off its
     list while tier 1 is present, it stops `resolve terms`, which names it, as the
     README's list has it. Put back, it has `technical` 1 and the concept code it had.
     Added then to the list of a second field, it has 1 in that field's row too. A term
     whose list changes its English keeps its concept's code, the row's label is the new
     English, and the report names the term with the English it had. Its row of
     `terms.tsv` has the list's `reworded_from`.
   - 约束 with the English "confinement" has `context` 1. With "constraint" it has 0. A 0 or
     1 in the list's own column wins over the rule.
   - 聚变反应堆, with 聚变 and 反应堆 on the list, has those two as its parts. With `-` in the
     list's `parts` it has none.
   - Run twice, it writes the same file.
   - The six first lists, converted as 2.2 lays down, hold 181, 175, 239, 134, 178 and 225
     rows, and 21 rows of daily speech have `rude` 1.
2. **The build.**
   - `domain_term.ord` follows the four rules of 4.7 on a made-up field: levels in order,
     a term after its parts, commoner first, then by ID. A term of level 1 with a part of
     level 2 stands after that part, among the words of level 2. So does a term of level 1
     whose part of level 1 has itself a part of level 2. Where a part is rarer than an
     unrelated word of its level and the term commoner than both, the unrelated word comes
     first, then the part, then the term. A word that a field lists at level 2 and its
     sub-field at level 1 has each level in that field's own row. A word that two fields
     list has one `confirmed`, `rude`, `context` and `short` in both its rows, also where
     only one of the two fields has a conversion group that bears its English out. 可控核聚变
     and 受控核聚变, accepted with one English, have one `english_key`, and `term` returns each
     in the other's `same_english`. A term whose English is "The laser" has the key of one
     whose English is "laser".
   - A term's first meaning has `in_domain` to its field and to each field above it, and a
     term made of terms has `made_of` edges in order. `prerequisites` of 聚变反应堆 holds 聚变
     and 反应堆.
   - A technical term with no picture is ready, and its concept is marked `english`. A
     term that needs its context is in no route while the build lacks its introducing
     passage or a ready describing sentence. With both, it is in the route after the unmet
     words of that passage and of its first describing sentence.
   - A name is a word with `name` 1, no meaning and no row of `layout`.
3. **Offering.**
   - With no destination set, no loop holds a word of no tier, after any number of loops.
   - With a destination on a field, `learner_route` returns its first `route_max` unmet
     words in the field's order, each after what it needs, and no rude expression. A loop
     then holds words of the route.
   - With the destination cleared, no further loop holds an unmet word of the field.
   - The first destination in a field starts three searches whose ladders are the field's
     words in the field's order. A second destination in it starts none.
   - No loop ever holds an unmet term that needs its context.
4. **Teaching a term.**
   - Each row of the table of 4.6 holds: English stands where the picture would on the
     stage, on a card and on the closing screen, and the later mark stands for the term in
     the loop on offer.
   - A field of choices for a term holds English in every place, no two of terms that
     share an English, and none of a rude expression unless that expression is the term
     asked. No place shows ` ?` or ` (rude)`, even for a term whose shown English ends
     with one. The ring of a guess keeps the same rules.
   - With three met terms in the field that share no English with it or with one another,
     a term that meets file 07's conditions for a guess opens with a guess among four, and
     with one such term, among two. With none, it opens without one. A met term that
     shares its English is not in the ring.
   - A term made of terms shows its parts in turn before it is shown whole.
   - 可控核聚变 and 受控核聚变, accepted with one English, are on no writing ladder.
     `learner_cold_check` answers `shared_meaning` for the `write` of either while it is
     untaught, and neither is asked by `picture_say` while both are met. Each is still
     checked by ear and by sight, and the report of `resolve terms` lists the two.
5. **The fields sheet.**
   - `layout place` gives every word of a field's own list one row on the sheet `fields`,
     in the region that 4.9 gives it, and leaves the last `field_reserve` ticks of the
     turn free. Run again it adds nothing.
   - In a region, no word is nearer the middle than a word before it in the field's order,
     except at equal distance.
   - After the first placement `field_lanes.tsv` has a row for every boundary of the top
     level, those of the reserve's six wedges among them, and no block lies in a lane.
   - A field of the top level added later takes the first free wedge of the reserve, a
     sub-field added later a span inside its parent's, and no earlier row has changed, of
     the lanes either.
   - A region's mark is its field's name. A term's card shows its shown English, and a
     syllabus word's card its picture.
   - `field_find("las")` returns the terms whose English begins with it before those in
     which a later word does. A word that is not technical is never returned. With a pair
     of the spelling table in the build, the text typed in either spelling finds the same
     terms. `field_find("the las")` returns what `field_find("las")` does, and
     `field_find("to")` returns what those two letters find, a term whose English begins
     with them among the first. `field_find("the ")` returns none. With two fields in
     reverse slug order and a match in both, search follows file order and returns the
     shared word once before applying its limit.
   - With 可控核聚变 and 受控核聚变 both built and shown by one English, `field_find("controlled")`
     returns one candidate that holds both, in the field's order, and it counts once
     toward `finder_max`. Taking that candidate appends no `looked` event. Taking 受控核聚变
     from it then appends one for that term and none for 可控核聚变. A letter typed while the
     two are in the bar brings the candidates back. Two terms with one English of which
     one alone is unconfirmed are two candidates.
6. **`texts plan`.**
   - With `data/order.tsv` written for an earlier content version, it stops and names
     `learner order`, and writes no brief.
   - On a made-up order, the briefs of step 150 number 67, those of step 200 number 23,
     and those of step 350 number 17.
   - A brief's `allowed` is the first words of the order up to its step, each with its
     taught meaning, and its `carry` holds the words with the fewest passages.
   - With 150 equally uncovered words and 15 targets per brief, the first ten briefs
     together target every word once. Repeating the plan from the same bank gives the
     same sets. With every word at `encounters_min`, it writes no brief.
   - The brief for a passage of a field holds the field and a step of the field's order.
     The text filed for it keeps both, and so does its row of `passage`.
   - The brief of a passage of a field's step 50, and the `describe` brief of a term of
     that field, hold the same patterns: those before the `field_base`th word of the
     order, and none after it.
7. **`texts check`.**
   - For each of checks 1 to 6, a made-up text that breaks that check alone is refused
     with it, and the same text mended passes. A question with a rude expression in its
     statement or among its choices breaks check 6. Two texts that share a sentence are
     filed before either is checked: the later written fails check 5, the other passes,
     and the same holds where the shared sentence is a statement in one of them. No new
     text may hold a sentence of a withdrawn text, and one may hold a sentence of a text
     that is `refused`.
   - Two answers filed within one millisecond give `write` records of different times, the
     later filed the later. A text that has passed check 5 keeps its pass when a text of a
     smaller code is then written again with one of its sentences: the rewrite fails the
     check.
   - Give a statement containing its gap text twice and select occurrence 1. The reviewer
     sees the second occurrence blank, and the built `gap_from` and `gap_to` name those
     same items. Occurrence 2 fails check 6.
   - A text with a pair found nowhere passes, and the pair is on the reviewer's sheet.
   - A new version of the checker that fails an accepted text with no mark against it sets
     it to `refused`: the next build has no row for it, and no `rewrite` sheet is written.
     One that fails a withdrawn text, or an accepted text with an open mark, sets it to
     `refused` too: the run adds no `use` record, and it sets the text's open lines of
     `flags.tsv` to `resolved`. The same version sends a model's text that is still
     `proposed` back to its writer, and adds no record to a text that is `refused`. A
     build started after the checker's version is raised, and before `texts check` has
     run, stops at `link` and names that command.
   - A text keeps the split it passed with. Add a word written as two words that stand
     side by side in an accepted sentence, as 吃饭 is beside 吃 and 饭: the build does not
     stop, `texts check` adds no record, and the sentence's phrase has the two items it
     had. A text written after that has the one word. Give a second reading to a written
     form that an accepted sentence holds: its item is the word it was accepted with.
     Raise the checker's version after either change: the text is read again on the items
     it has, and stays `accepted`. Take a word that an accepted sentence holds out of the
     build, drop a short form that one uses, or take out of its list a term that one
     holds: the build stops at `link` and names `texts check`, that command sets the text
     to `refused`, and the next build goes through without it. A model's text still
     `proposed` that holds such a word goes back to its writer. A second run of `texts
     check` after any of these adds no record.
   - A person's text that fails a check is set to `refused` by that run of `texts check`,
     and so is a model's text that fails one after its last rewrite. The next plan holds a
     brief for what either was to supply.
   - A term's short form before its full form is refused at check 4, also where its
     characters are built words of their own. After it, the short form is an item of the
     term with `short` 1. With 包层 standing for 增殖包层, the sentence's `spoken_reading` holds
     two syllables for that item, the item after it has a `syllable_start` two further on,
     and a word asked there is judged on its own syllables. With 锂包层 in the same text,
     which has the same short form, 包层 after 增殖包层 alone is still that term's item, and 包层
     after both full forms is refused at check 4. A short form in a question's statement
     is taken as it would be at the end of the passage. Where a list holds 包层 as a term of
     its own, it is that word wherever it stands, neither check treats it as a short form,
     and no brief gives it as the short form of 增殖包层.
   - A name outside the set that is no built word is refused. So is a turn whose speaker
     is not of the set, and a sentence that holds a name and no other word.
   - In a conversation turn with a name, a colon and a comma between two words, the items
     that `texts check` writes are the name and the words, and no mark. The punctuation
     stays on the page. It takes no place among the items that a question's gap counts,
     nor among the syllables of the recording, and a third tone before the comma keeps its
     tone though a third tone follows the mark (file 01 section 4.8).
8. **Review.**
   - `texts sheet reviewer` writes no sheet for a text that is `refused`, for one that has
     not passed the checks by rule in its present revision, or for one whose `read` there
     is `refuse`. For a passage one of whose questions is refused and the other not yet
     judged, it still writes the runs of the other. For one both of whose questions are
     refused there, it writes no further sheet.
   - `texts take` refuses answers from a reviewer with no proof in force, with a proof
     under an older `reviewer.md`, or whose model one of the text's `write` records names,
     at another version or for an earlier revision as much as for the present one. An old
     sheet is still refused after that same reviewer qualifies under the new instructions.
   - One `unsure`, one word under `sense`, one name under `names`, one `differ`, or fewer
     facts than `facts_min` each refuses the text.
   - Two runs on one sentence with identical displayed choices have distinct IDs.
     Generating the same batch again reproduces both IDs. Submitting the first twice
     leaves the second outstanding.
   - A question answered rightly in two of three runs with no text is refused. So is one
     answered rightly in both runs on a single sentence, and one missed in any run on the
     whole passage. A question that names two sentences, and is settled only by one of
     them with a third, is refused on the runs that give it the two it names. One that
     names three sentences and is settled by two of them is refused on the runs that leave
     the third out.
   - A passage both of whose questions are refused is refused in review, and a model's is
     written again where a rewrite is left. A passage filed with one question, or with
     none, fails check 6.
   - A `describe` text of one sound sentence is filed by `texts take`, passes `texts
     check` and a review that lists no fact, and stands in the build as its term's
     describing sentence. One that `texts plan` took from a page has no `meaning`, is
     given no `compare` task, and is accepted without a `compare` record. One that says
     the reverse of what its source says is refused at `source`, with every other task
     passed. One that `texts plan` took from a page and that is refused at `read` is
     `refused` at once, with no `rewrite` sheet. The next plan does not put that sentence
     forward again, and its brief for the term has a writer's sheet.
   - `texts prove`, given made-up answers, writes the two shares it should, and a reviewer
     under either bar is not proved. A folder of answers adds no row where another version
     of the model gave them, where the instructions changed between the drawing and the
     scoring, or where an answer is missing, is there twice or is to a sheet of an earlier
     draw. One whole draw scored twice adds one row, and a second draw that falls under a
     bar leaves the reviewer not proved. A `source` answer from a reviewer proved on
     `read` alone is refused. A `source` answer whose list has nothing `stated` refuses
     its text, as one `absent` does. On a proving sheet an empty list is no pass where the
     sentence is as its page has it, and is a refusal where its two terms have changed
     places.
   - A text refused three times is `refused`, and the next plan holds a brief for what it
     was to carry.
   - A writer's `{ refused }` to a `write` sheet files a text with the brief in its head
     and no sentence. It is `refused`, and its one `write` record is `refuse` and names
     the sheet. The next plan holds a brief that asks the same under another ID, and an
     answer to that brief's sheet is taken. A `{ refused }` to a `rewrite` sheet adds a
     `write` record that is `refuse` and names the sheet, and changes nothing else in the
     text's file: the text is `refused`, with the revision it had.
   - A person's `write` record keeps the answer's source, licence and attribution as well
     as its sheet ID. When two proved reviewers answer runs of one question, its record
     identifies the reviewer of each sheet.
   - Raise the version of `writer.md` while a `write` sheet is unanswered. `texts sheet
     writer` writes the brief's sheet under a new ID and removes the old one, and `texts
     take` refuses an answer to the old sheet and takes one to the new. A second answer
     for that brief is refused, whichever sheet it names. With a rewrite pending after a
     rule failure, let a new version of the checker pass that revision. With every review
     passed, `texts check` sets the text to `accepted` and gives it its codes. With a
     review still to come, the text stays `proposed`. Either way `texts take` refuses the
     late rewrite, and the writer's late refusal, and changes nothing.
   - Two briefs of one plan that ask the same have two IDs, and their sheets two.
   - With `data/texts/` emptied and the bank as it was, `texts plan` and `texts sheet`
     write the same briefs and sheets, under the IDs they had. Once an answer to one of
     them is filed, a new plan holds no brief for what that text supplies, while it is
     under review as after it is accepted, and none for a word that the text's brief gave
     it to carry and that is short by that one passage. The briefs still open are worked
     out afresh and may ask otherwise than before, and `texts take` refuses an answer to a
     `write` sheet whose brief the new plan does not hold.
   - With `data/texts/` emptied after a `read` is filed, `texts sheet reviewer` still
     writes the `compare` sheet, with the reviewer's English from the `read` record.
   - `texts take` refuses an answer to a sheet made from an earlier revision, and a second
     answer to one sheet. A text whose first revision passed `read` and was then written
     again is not accepted until the new revision has passed every review, and a question
     that passed under the same number is not built until it passes again.
   - With two sentences of an accepted passage marked, and the marks read in by `flags`, a
     build stops at `link` and names `texts check`. After that command the passage is
     `withdrawn`, and one `read` sheet names both sentences. `texts take` refuses that
     sheet's answer from the reviewer whose `read` accepted the passage, and from a later
     version of that model with a proof of its own, and takes the answer of a proved
     reviewer that is another model. With `read` and `compare` passed after the `use`
     record it is `accepted` again and both lines of `flags.tsv` are `resolved`. With
     either refused it is `refused`, and the lines are `resolved` all the same. A marked
     passage that introduces a term needs a `source` record that is `pass` after the `use`
     record as well. A second run of `texts check` before the review adds no `use` record.
     Where a statement was marked, the passage stays `withdrawn` until its question's new
     `answer` record is filed. Where that record is `refuse` and the other question was
     refused before it, the passage is `refused`. Where the other is not yet judged, the
     passage stays `withdrawn` until it is. File some runs of that other question before
     the withdrawal and the rest during it. Their sheet IDs stay the same and together
     they give one verdict. If a later mark names that question's own statement, all its
     runs get new IDs and a late answer to its old round is refused. A mark on a passage
     that is `refused` already is `resolved` and changes nothing else. A third mark that
     arrives before the review's answers are filed adds no record, is still open when the
     passage is put back, and withdraws it again at the next `texts check`. A build run
     before that command stops at `link` and names it.
   - Change the English of a technical term that an accepted passage uses and that an
     accepted `describe` text is about, keeping the word and its concept. A build stops at
     `link` and names `texts check`. That command sets both texts to `withdrawn`, each
     with a `use` record that names the term and both Englishes, and a second run adds no
     record. The `read` sheet of each gives the term its new English and names no
     sentence, no `compare` and no `answer` sheet is written, and `texts take` takes the
     `read` from the reviewer whose `read` passed the text before. With `read` passed, and
     `source` for the `describe` text, each is `accepted` again, and a further `texts
     check` adds no record. A learner's mark on the passage after that brings a `read`
     from another reviewer and still no `compare`. Where one run finds a mark and a
     changed English on one text, its one `use` record names both, the `read` goes to
     another reviewer, the runs of a marked statement are asked again, and no `compare`
     sheet is written. With the earlier English in the row's `reworded_from`, the same
     change withdraws neither, the build goes ahead, and `texts report` lists both. A
     change of what stands in brackets alone, or of one capital letter, withdraws both as
     any other change does. With the earlier English taken out of `reworded_from` again,
     the next `texts check` withdraws both. Where two fields list the term, the earlier
     English named in the row of the field named second clears nothing. A passage still
     `proposed` when the English is changed is reviewed with its brief's English, and is
     withdrawn in the run that accepts it or the next. A passage that holds the term's
     characters only inside a longer word is not withdrawn: the term is no item of it.
9. **The bank in a build.**
   - A sentence of the bank is a phrase with `lesson` 0, and `phrases_for` never returns
     it.
   - A passage is accepted with one question passed and the other not yet judged. When the
     second passes, its statement gets a phrase code, and the next build has the question.
   - Give a passage one passed question and one refused question. With the passage and
     the passed statement ready, the passage is available even though the refused
     statement has no phrase code or clip.
   - Every accepted passage has a row, and a withdrawn one has none. A passage with a
     sentence or a statement that is not ready is in no result of `passages()`,
     `passage(id)` or `introducing`, and a describing sentence that is not ready is in no
     `lines` of `term`.
   - A clip of the bank is approved with the screens and both checks passed and no
     decision of the learner's. A lesson's clip in the same state is not.
   - Every clip of one passage is in one voice.
   - A describing sentence taken from a field's page, and a passage that a person wrote,
     are each filed from an answer whose `by` gives a source, a licence and an
     attribution. Their phrases carry that licence and attribution in the build.
10. **A reading.**
    - With one word of a passage unmet, the passage is not given, unless it is an
      introducing passage and that word is the term it teaches. A name in it changes
      nothing.
    - A passage is never given with a question that has an attempt. After its first
      question, it is not given again until `reading_again` passage questions have been
      used, and then with its second.
    - With every question used, the offer's `reading` is null.
    - A reading left at the page gives the same passage and question next time.
    - A wanted introducing passage is given before any other, and of two in one field the
      one whose term comes first in the field's order. With daily speech open, the
      introducing passage of a rude expression is given only while that expression is
      itself a destination. A passage that holds a rude expression the learner has met is
      given like any other.
    - Among passages never asked, the one given has the most words not firm for `read`.
    - A clip stretched to each step of `reading_speeds` lasts its own length over the
      speed, to within 20 ms, and passes file 05's pitch check on every syllable with its
      spans divided by the speed. The clip returned names the asset it was made from, and
      its `url` serves the stretched sound until the run ends.
    - With `reading.speed` at `0.85`, every sentence and statement of a reading plays at
      that speed, each word of a sentence heard through lights at its span divided by
      0.85, "hear yourself" plays the sentence at that speed, nothing a card plays is
      stretched, a sentence read aloud is judged against the clip as it was made, and the
      next reading starts at `0.85`.
    - "Slower" at 0.75 and "faster" at 1.3 change nothing. Where a clip cannot be
      stretched, its sentence plays at its own speed and its words light by its own spans.
    - A sentence said after its clip at 0.85 is stored with that clip in its `clips` at
      `speed` 0.85. Said again after the same clip where the sound could not be stretched,
      it is stored with `speed` 1, and the two entries differ in nothing else but their
      times.
11. **What a reading records.**
    - A right `passage_pick` adds `passage_credit` to the `read` of each word in the
      sentences rested on, and nothing to any other word, to a name, or to a word
      consulted in the passage. It gives no grade and no first try.
    - A wrong one changes no `state` row. Each of those words that is not firm is at the
      front of the review stream with the purpose `passage`, and leaves it after its next
      first try.
    - A `passage_pick` attempt has a `guess_chance` of 0.25.
    - A `sentence_say` on a sentence of three asked words gives one attempt and two parts
      with `whole` 1, each right word graded `good` with no observation of pace, and
      returns no follow-up. A word that file 06's rule cannot tell gives no part and no
      syllable parts, and one with a syllable judged wrong is wrong whatever its other
      syllables were.
    - In a `sentence_say`, each word in `said` has the `guess_chance` that file 07 section
      4.4 works out from that word's own syllables, and the attempt's own is the first
      word's.
    - Replay of the record rebuilds the same state.
12. **Cards.**
    - A touch on an everyday word firm for `read` opens nothing. On one not firm it opens
      the card and writes one `consulted` event. A second touch writes none.
    - The consulted word's `read` and `read_aloud` are owed with the purpose `consulted`,
      and its syllables are not asked for in that passage. A card opened while the
      question waits leaves its word out of the attempt's `words`. One opened after the
      answer leaves that attempt as it was.
    - A touch on a name plays its clip and writes nothing.
13. **Introducing a term.**
    - The reading shows the term once, dotted and blue. After the card, the term has an
      `introduced` event that names the passage, the term and its concept, and no other
      node, and its skills are unasked.
    - Where every prerequisite was met and only stroke order was missing, a later loop
      teaches the writing alone. With all characters met but a sound still unmet, the loop
      introduces that sound too, and until it has, review returns none of the term's
      `listen`, `speak` and `read_aloud`. Where a character was unmet, it is still unmet
      after the reading, on replay as well, and the loop presents it in full, with the
      picture of what it hints at.
14. **The opening screen.** The reading offer stands at the upper edge while a passage can
    be given, is blue while an introducing passage is wanted, and is never the offer
    selected when the screen opens.

## 9. Carried forward

What this file asked of files 00 to 08 is stated in those files. Two things are recorded
here because no other file is their home.

**Saying an unmet character from its sound part.** The owner asked whether the program
should practise this, and asked that the published work be read first. It is left out of
this design. File 07's showing of a sound part when a character is introduced, where the
part gives the whole syllable, stays as it is.

- **What the count showed.** Counted in December 2026 over the 2025 syllabus and the
  decompositions of Make Me a Hanzi. The words of tier 1 are written with 371 characters,
  of which 151 are built of a meaning part and a sound part. File 01 counts one character
  more in the tier, 留, which is in none of its words. Those decompositions give it no
  sound part, so the figures are the same over all 372. Among the 143 whose sound part has
  a known reading, the part gives the character's syllable and tone in 15 of 100, its
  syllable in another tone in 24, its rhyme alone in 27, its opening consonant alone in
  11, and nothing in 23.
- **What a learner at the end of tier 1 could use.** Of the 2,717 characters of the later
  levels, 311 have a sound part that such a learner knows. Saying the part's syllable
  would give the character's syllable for 44 in 100 of them, and its tone as well for 21.
  A guess would lead wrong more often than right. At level 3, 30 characters qualify.
- **Sound parts that can be relied on are few.** Four parts known at the end of tier 1
  serve three or more later characters and give the syllable in at least four of five: 里,
  长, 正 and 星. With level 3 there are ten.
- **What the published work says.** Among intermediate and advanced learners, characters
  whose sound part gives the reading were recalled no better than words learned with no
  character, and characters whose part half gives it were recalled worse (Zhang, Li and
  Liu 2021, in Studies in Second Language Acquisition). Among 83 adult learners, awareness
  of sounds predicted reading and writing, and awareness of sound parts did not (Zhang and
  Roberts 2019, in System). The characters taught first and met most often are the least
  regular (Shu and others 2003, in Child Development, on 2,570 school characters). No
  study was found that tried this practice on adult beginners.
- **When to weigh it again.** When tiers past level 3 are built. The share of regular
  characters rises with the level, and a learner then knows more parts.

**The first lists.** The six lists on the branch `research/field-terms` are proposals.
That branch's README says what they took from Chinese Wikipedia and from CC-CEDICT.
Whether they may be published under this repository's licence has not been reviewed by a
person, and is to be before the branch is pushed.
