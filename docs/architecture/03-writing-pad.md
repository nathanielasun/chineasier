# 03 Writing pad

Shared names come from [00-contracts.md](00-contracts.md). Reference strokes come from
[01-knowledge-graph.md](01-knowledge-graph.md). What a handwritten answer means for memory
and confidence is decided in [02-learner-model.md](02-learner-model.md). This file defines
how the trackpad becomes a writing surface, what is recorded, and how a handwritten
character is judged.

Decisions taken for this module:

| Topic | Decision |
|---|---|
| Surface | The trackpad maps 1:1 onto a blank pad with no cursor. Finger contact is pen down, lifting is pen up. |
| One at a time | One character is written at a time, in the largest centred square. A word is written character after character on the same pad. |
| Entering and leaving | A click on the pad, or a tap of Shift, starts write mode. Escape leaves it and the cursor returns at once. In a lesson, file 07 starts it when a run begins and holds it to the end, since every choice there is made by touch. |
| Done | Either Shift key, tapped on its own, so the hand that is not writing can reach it whichever hand writes. Nothing ends a character automatically. |
| Other keys | Delete removes the last stroke. Shift with Delete clears. The `/` key is "don't know". A key card shows the keys as symbols, and as Mandarin once the learner knows the words. |
| Three modes | Trace, guided and recall. Only recall is an answer. |
| What is judged | Order, direction and stroke count strictly. Whether strokes that should meet do meet, strictly, by the ink that the learner saw (4.8). The form loosely, since a character written with a brush may be more distorted than the printed one and still be well written: the shape and the length of each stroke must be those of the stroke meant, placement and proportion only lower the grade, and every limit on them is to be set on the lenient side by hands-on test 5 (4.11). Size and position on the pad not at all, with two exceptions: ink too small to be a character is wrong, and a character of one stroke is compared at the size it was written (4.8). |
| Stroke order | One accepted order, the mainland standard. A right shape in the wrong order is a failed answer. |
| Handwriting grade | Every character also gets a grade for how close it is to an acceptable read. |
| Ink | The line runs through the points as they came and is not smoothed: it is drawn thick and steady instead. The brush is the one the owner approved in hands-on test 1 (4.6). Its weight, its ends and the force taken as full are the learner's to set, in the program's settings and with no key on the pad. The grey reference of a character, to trace or behind a right answer, is drawn with the same brush at the learner's weight, about as wide as an ordinary stroke (4.6). |
| Force | Never judged for itself. It shapes the ink: brush width follows force and, inversely, speed, and falls to a hair where the force falls to nothing. The ink is asked one thing when a character is scored: whether strokes that should meet do meet (4.8). The documented path gives no force below a click, so force comes from a second, optional reader on the private multitouch framework, used for ink and nothing else (4.1). Agreed after reading an open-source tool that reads force this way. It was to be built if hands-on test 1 found steady pressure there during moving strokes, and none on the documented path. The test found both (section 7). |
| Capture | Apple's documented touch events, through a native layer over the web view. No special permissions. The private multitouch framework stays a switchable fallback for capture as a whole. |
| Stray gestures | Accepted. When one takes focus away the pad pauses and the answer is marked as interrupted. One that takes no focus is not seen by the pad (4.1). |

## 1. Purpose and boundaries

**Owns**

- The `trackpad` crate: reading absolute touches, controlling the cursor, making the
  trackpad knock for file 08's map, and the Tauri plugin that exposes them.
- The `ink` crate: the trace buffer, the stroke trace file, and the handwriting scorer.
- The pad's behaviour in the interface: geometry, write mode, keys, live ink, the three
  modes, and what feedback is shown after an answer.
- The definitions of the handwriting signals: pause, undone stroke, restart, interruption.

**Leaves to others**

- When a writing question is asked and which mode a lesson uses (files 02 and 07).
- The pad's visual styling, the look of the key card, and how the handwriting grade is
  shown (file 07).
- Reference strokes, their checking against other sources, and lookalikes (file 01).
- What a result means for memory, fluency and confidence (file 02).
- Building characters from parts (file 04).

## 2. Data it owns

### 2.1 The stroke trace

One file per attempt, `{attempt_id}.strokes.json`, as file 00 section 7.1 defines. This file
fixes every field.

```json
{
  "format": 1,
  "mode": "recall",
  "first_action_ms": 2140,
  "prompt_ms": 900,
  "device": { "kind": "trackpad", "source": "appkit-touch",
              "width_mm": 127.0, "height_mm": 77.0, "rate_hz": 122,
              "force_source": "none" },
  "box": { "x": 0.197, "y": 0.0, "w": 0.606, "h": 1.0 },
  "brush": { "hi": 3.8, "fall_ms": 10, "force_full": 120, "hair": 0.15,
             "gamma": 0.7, "thin": 0.4, "fast": 250, "speed_ms": 30,
             "rise_ms": 10, "step_cap_ms": 50, "no_force": 0.6 },
  "chars": [ { "done_at": 5230 } ],
  "strokes": [
    { "char": 0, "removed_at": 3100, "cut": false,
      "points": [[0.412, 0.233, 0, null], [0.42, 0.245, 8, null]] },
    { "char": 0, "removed_at": null, "cut": false,
      "points": [[0.41, 0.24, 3700, null], [0.42, 0.24, 3708, null]] }
  ],
  "events": [ { "t": 3100, "kind": "undo" }, { "t": 5230, "kind": "done" } ]
}
```

| Field | Meaning |
|---|---|
| `mode` | `recall`, `guided` or `trace`. |
| `first_action_ms` | From the moment the prompt reached the screen to the first contact. It is the attempt's signal of the same name (file 00 section 5.6). The pad cannot see the prompt, so the holder gives its time to `pad_finish` (3.1). Null in a trace written without it: an unfinished one, or one kept after "don't know". |
| `prompt_ms` | The attempt's `prompt_ms` from file 00 section 5.6, as the holder gave it. Together with `first_action_ms` it lets the scorer time the first character from the trace alone (4.9). Null as above. |
| `device.kind` | `trackpad` or `mouse`. The attempt carries the same value as its `device` signal (file 00 section 5.6), so that file 02 can keep a pace for each without opening the trace. |
| `device.source` | `appkit-touch`, `multitouch-private` or `pointer`. |
| `device.width_mm`, `height_mm` | Physical size of the surface, read from the device. With a mouse there is no surface, and this is the size the stage was laid out for (4.2). |
| `device.rate_hz` | Median rate at which points arrived during this attempt. |
| `device.force_source` | Where the force in the points came from, which is also what says the unit it is in: `none`, or `multitouch-private` (the force reader of 4.1). The documented path's pressure is never stored as a force (4.1). |
| `box` | The writing square, in pad coordinates. |
| `brush` | The brush that this answer's ink was drawn with: every value that the width of 4.6 follows from, as it stood when `pad_begin` opened the trace. `hi` and `force_full` are the values of those names in 4.6. Each of the other nine is the value of the name in 4.11 that is `brush_` followed by the field's own name, as `fall_ms` is `brush_fall_ms`. `hi` and `hair` are in millimetres of the pad, `fast` in millimetres a second, and `force_full` in the force reader's unit. Three of the values are the learner's to set (2.3), and the others are starting values that a later build may move, so a trace keeps them all: it says how its own ink was drawn. |
| `chars` | One entry per character written, with the time it was marked done. |
| `strokes[].char` | Which character the stroke belongs to. |
| `strokes[].removed_at` | When the learner removed the stroke, or null. Removed strokes stay in the file. |
| `strokes[].cut` | True when the touch ended without a lift: the system cancelled it, or the pad ended one that never ended (section 6). Such a touch is delivered as `cancel`, not as `up` (3.1). |
| `strokes[].points` | `[x, y, t, force]` as in file 00: pad coordinates from 0 to 1, top-left origin, milliseconds since the attempt's first contact, and force as its source gave it, or null. |
| `events` | Everything that happened besides strokes: `undo`, `clear`, `done`, `pause`, `resume`, `help_open`, `help_close`, `stray_touch`, `dont_know`, `abort`. A `pause` and its `resume` are write mode ending and starting again, which the signal `interruptions` counts. The signal `pauses` is something else, a gap or a stall while writing (4.9), and has no event. |

Points are stored exactly as the device delivered them: no smoothing, no resampling, no
merging. The file is the record; all processing happens in the scorer and can be redone.
Force is the one value that does not come with its point: it may be matched in from a
second reader (4.1). It too is stored as that reader gave it, in the reader's own unit,
neither scaled nor capped. What the drawing made of a force is not stored with the
points: the trace holds the brush once, in `brush`, and the widths follow from the two
(4.6).

### 2.2 The scorer's result

The scorer is `ink.hand`. Its output fills the attempt's `score`, `correct` and `detail`,
and one attempt part for each character of a word and each part of each character. For a
word the `score` is the lowest of its characters' grades (4.8, step 9).

**The parts come in a fixed order**, and file 00's `ord` numbers them in it, from 0.

- Characters come in the order they were asked for.
- For a word of several characters, each character is listed itself first, marked
  `whole`, and its parts follow it. A character asked alone has only its parts.
- A character's parts come in the order of their paths, each number of a path compared
  as a number: `0`, `1.0`, `1.1`, `2`.
- So two parts of one answer may name the same node: the two 月 of 朋, or 妈 twice in
  妈妈. `ord` is what tells them apart. File 02 takes them as one piece of evidence.

`detail`, to the outline in file 00 section 5.7:

| Level | Fields |
|---|---|
| Whole answer | `scorer`, `scorer_version`, `params_version`, and the `content_version` of the reference it was scored against. |
| Per character | `node`, `score` (the handwriting grade), `correct`, `errors` (kinds, below), `read_as`, `strokes_expected`, `strokes_written`, `thinking_ms`, `working_ms`, `lookover_ms` (4.9), the fitted frame (scale and offset), and lists of `missing`, `extra`, `joined`, `broken` and `noise` strokes. An entry of `broken` is `{ reference, a, b, at }`: the reference stroke; the two written strokes that were found to be it, each by its index as written, `a` the one written first; and `at`, the last saved point of `a`, as `[x, y]` in pad coordinates as a point of the trace has them, which is where the finger lifted. Also `meetings`, a list with one entry for each meeting that was asked (4.8), as `{ meeting, a, b, paper, at, open }`. `meeting` is the meeting's `idx` in file 01's `meeting` table. `a` and `b` are the written strokes matched to the meeting's reference strokes `a` and `b`, each by its index as written, as a stroke's `written` is. `paper` is the paper between their ink in millimetres of the pad, less than nothing where the ink overlaps. `at` is where that paper lies, as `[x, y]` in pad coordinates as a point of the trace has them: midway between the two points of the centre lines from which the scorer found `paper` (4.8). `open` is true or false. |
| Per part | `path`, `node`, `score`, `correct` (4.8, step 10). For a one-off piece `node` is its `piece:` name; it is scored and shown in feedback like any part, and produces no attempt part, since it has no node. |
| Per stroke | `written` (its index as written), `reference` (the stroke it matched), `order_ok`, `direction` (`forward`, `reversed`, `unclear`), `shape` (0 to 1), `length` (`ok`, `short` or `long`), `accepted`, `offset` (how far it sits from its place), `pause_before_ms`, `merged` (it was joined from an accidental lift, 4.8). |

Error kinds, kept apart so that the correction can address the right thing:

| Kind | Meaning |
|---|---|
| `order` | Strokes written in the wrong sequence. |
| `direction` | A stroke written backwards. |
| `count` | A stroke missing, extra, joined to another, or broken in two. |
| `apart` | Two strokes that should meet were written with paper showing between them (4.8). |
| `shape` | A stroke too far from its form, or of the wrong length for its place. Or the whole character too far from its form: too small to judge, or under the pass mark with every stroke accepted (4.8, step 9). |
| `misread` | The character reads as a different one. |

### 2.3 Settings

All scorer thresholds and pad settings are named values in one table (section 4.11),
versioned as `params_version`. A result records the version it used. The brush is the
exception when a trace is scored: the scorer takes it from the trace (2.1), and not from
the table.

**Three values of the brush are the learner's to choose** (4.6). Each choice is a
preference of the profile, read and changed through file 02's preference commands as
`lesson.grid` is, and file 07's settings screen shows the three (its section 4.21).

| Key | Values |
|---|---|
| `ink.weight` | A number of millimetres from `2.9` to `5.0`, with two decimal places at most. The default is `3.8`. It is the weight: the greatest width the brush has, `hi`. |
| `ink.ends` | `thin` (the default) or `full`: how fast the width follows a falling force, which is `brush_fall_ms`. |
| `ink.full` | A whole number from `120` to `320`, in the force reader's unit. The default is `120`. It is the force taken as full, `force_full`. |

A preference's value is text (file 02 section 3.5), so a number is written in digits,
with a full stop before its decimals, as `4.25` is. Two of the three are continuous: the
learner moves each with a slider that shows no number (4.6). Section 4.11 holds the two
ranges with where they come from, and the times that the ends choose between. A preference
belongs to a profile (file 00 section 8.1), so each learner on a machine has a brush of
their own. A trace keeps the brush it was written under (2.1), so a choice that is
changed later changes no trace already written (4.6).

## 3. Interfaces

### 3.1 Pad commands (UI to Rust)

The Rust side holds the trace while it is being written. The web view receives a copy of
each point for drawing only, so what is saved is what the device reported, not what survived
a round trip through the interface.

| Command | Does |
|---|---|
| `pad_begin(attempt_id, mode, characters)` | Opens an empty trace for an attempt and says which characters it will hold. A touch that began before the call is not a stroke of it. It writes into the trace the brush in force (2.1): the three values that are the profile's preferences (2.3), and the others as 4.11 has them. Where there is a force reader, this starts it (4.1). |
| `pad_stream(channel)` | Opens the channel on which live events arrive (below). |
| `pad_enter(rect, gestures)` | Starts write mode over the given rectangle of the window. `gestures` says whether two-finger sliding, pinching and a press of the trackpad are passed on (4.1): a lesson does not ask for them, and file 08's map does. Returns the kind and size of the device the pad expects: `mouse` where no trackpad can be read (4.2), and otherwise the trackpad last used. The trackpad itself is settled by the first touch that follows (4.2). While the pad is held it parks the cursor again whenever the window moves or changes size (4.1), so no second call is needed for that. |
| `pad_leave()` | Ends write mode. |
| `pad_knock()` | Has the trackpad give one knock while the pad is held, for file 08's map, which alone asks for one (4.1). |
| `pad_undo()` / `pad_clear()` | Marks the last stroke, or every stroke of the current character, as removed. Returns how many strokes that was. |
| `pad_next()` | Marks the current character done and starts the next. Refused on the last character, which `pad_finish` ends. |
| `pad_finish(prompt)` | Marks the last character done, writes the trace file, and returns its path and the attempt's signals. Refused before the last character. `prompt` is what the pad cannot see for itself: when the prompt reached the screen, and how long its first presentation ran. The pad counts `first_action_ms` from the first and writes both into the trace (2.1). |
| `pad_give_up()` | Records "don't know". Writes the trace file if anything was written, and returns as `pad_finish` does. |
| `pad_abort()` | For leaving an answer. The pad writes whatever was written as an unfinished trace, under the name the attempt would have had and with an `abort` event at its end, and returns its path, or nothing where nothing was written. No attempt follows, so nothing in the record points at the file. |
| `pad_strokes()` | The strokes of the answer in hand, removed ones left out, for drawing them again after the web view reloads (file 07). |
| `pad_help(open)` | Records that a card was opened or closed over the pad: the key card, or one of file 07's. While one is open no touch is a stroke. |

**Shapes.** A field that does not apply is null.

- `attempt_id` is the ID the attempt will have (file 00 section 6), and `mode` is the
  trace's (2.1). `characters` lists the IDs to write in order. A word supplies its
  character IDs. An exercise on a writable part supplies that part's own ID (file 00
  section 4). The pad counts these entries and in `guided` and `trace` modes checks each
  stroke against its entry.
- `rect` is `{ x, y, w, h }`, the stage's place in the window: in the window's own points,
  from the top left of its content. `gestures` is true or false. `pad_enter` returns `{
  kind, width_mm, height_mm }`, as the trace's `device` has them.
- `prompt` is `{ shown_at, prompt_ms }`. `shown_at` is a time on the core's clock, in
  milliseconds. `prompt_ms` is the figure the holder will write in the attempt.
- `pad_finish` and `pad_give_up` return `{ path, signals }`. `path` is the trace's, as
  the attempt's `capture_path` has it, and null where nothing was written. `signals`
  holds the seven of 4.9 under their names. After "don't know" its `first_action_ms` is
  null, since no time of the prompt was given: nothing is timed from a "don't know".
  `pad_abort` returns `{ path }`.
- `pad_knock` returns `{ on }`. `on` is false where the knock is switched off until the
  program is next started, and true otherwise, whether or not the pad is held (4.1).
- `pad_strokes()` returns a list of `{ char, points }`, as the trace's `strokes` have
  them, in the order written.
- `open`, of `pad_help`, is true or false.

**Live events on the channel.** Each is `{ kind, … }`.

| `kind` | Also carries | Sent when |
|---|---|---|
| `down`, `move`, `up` | `x`, `y` and `force` as a point of the trace has them, and `at`, the sample's time on the core's clock in milliseconds. It is the touch event's own time, not the moment the core received the event (4.1). The trace's `t` is the same time, counted from the answer's first contact. | The pen touches, moves and lifts. |
| `cancel` | The same | A touch ends without a lift (below). |
| `scroll` | `dx` and `dy`, how far the system says the content moves, in points, and `at` | Two fingers slide, where `pad_enter` asked for gestures (4.1). |
| `magnify` | `by`, the system's change of size since the last such event, so that the new size is the old one times 1 + `by`. `x` and `y`, the point midway between the two touches, as a point of the trace has them. `at`. | Two fingers pinch, where `pad_enter` asked for gestures. |
| `press` | `at`, the time of the click's down on the core's clock, in milliseconds: the click event's own time, as a touch's `at` is the touch's | The trackpad is pressed down to its click while the pen's touch is down, where `pad_enter` asked for gestures (4.1). The click that the system makes of a tap sends none. |
| `stroke_checked` | `char`, the character's place in `characters`. `expected`, the number of the reference stroke that was due. `accepted`, true or false. `why`: null, or `direction`, `shape`, `length`, `place` or `order` for a stroke refused (4.7). `misses`, how often this stroke has now been refused. | A stroke ends in `guided` or `trace` mode. |
| `released` | `reason`: `focus`, `sleep`, `leave` or `error` | Write mode ends. `leave` means that whoever held the pad gave it back with `pad_leave`. On any other reason file 07 pauses the lesson. |

An undo, a clear and a "done" have no event: whoever made the call tells the web view
(in a lesson, file 07's step).

**The pad reads no key.** The keyboard stays with the web view (4.5), so Escape reaches
whoever holds the pad, and it is the holder that calls `pad_leave`. That rests on the web
view having the keyboard, which the pad sees to after the window leaves full screen
(4.1). In a lesson that is
file 07, which first lets Escape close a card or clear what was typed, and pauses only
when neither applies.

**Touches inside the core.** While the pad is held, every touch of the pen is also
delivered inside the core to its holder, and a stray touch (4.1) is not: `down`, `move`,
and then `up` or `cancel`, each with its point and its time on the core's clock, whether
or not a trace is open. File 07 reads its choices there (its section 4.3), so that what a
touch chose does not depend on the web view. It reads them from the samples before the
`up` and not from the position the `up` carries, as that section lays down. The channel of `pad_stream` carries a copy of
the same events for drawing.

**A `cancel` is not a lift.** AppKit reports a touch as cancelled when the system stops
tracking it without the finger having lifted. The pad itself ends a touch that never
ended (section 6). Both arrive as `cancel`. A touch that the system ends and begins again
under a finger that stays down is neither: the pad makes one touch of the two and
delivers no end (4.1).

- For writing nothing changes: the stroke ends where it was and is marked `cut` in the
  trace.
- A holder that reads a choice at a lift must read none from a `cancel`. Delivered as `up`, a cancelled touch would choose whatever lay under it. File
  07 treats it as a touch that did not happen: nothing is chosen and nothing is counted.

### 3.2 Scoring commands

| Command | Returns |
|---|---|
| `ink_score(capture_path, expected)` | `{ score, correct, detail, parts }` for a saved trace: the attempt's fields of those names and its attempt parts (2.2). `expected` takes the same ordered IDs as `pad_begin`, including the part's own ID when a writable part was asked on its own. The trace supplies the timing (2.1). To rescore, the caller supplies the expected IDs again and the scorer looks up their reference strokes and the meetings of those strokes (4.8). Where a reference is missing, the result is unscored: `score` and `correct` are null, `parts` is empty, and `detail` is `{ reason, missing }`, with the reason `no_reference` and the expected IDs whose strokes are missing. |
| `ink_reference(char)` | For a character or writable part ID, its reference strokes prepared for drawing: a list, in stroke order, of `{ outline, median }` as file 01's `stroke` table has them, in coordinates from 0 to 1. The pad draws the grey reference along `median` with the brush (4.6). File 07 draws a studied character, and the animation of its stroke order, from the two. |

Inside the `ink` crate the same work is three pure functions: `prepare(reference)`,
`score(trace, references, params)` and `check_stroke(stroke, references, state, params)`.
A reference, as they take it, is the strokes of one character or part and its meetings,
as file 01's `strokes` and `meetings` return them. None of them reads a clock, a file or a setting other than what is passed in. Rescoring an
old attempt is a call to `score` with newer parameters.

### 3.3 What this module calls

The `graph` crate (file 01): `strokes`, `meetings`, `parts`, `pieces`, `lookalikes`, and
`content_version`, which identifies the reference in each result (2.2). The lesson engine
carries the result from `ink_score` to `learner_record_attempt`. The three preferences
of the brush (2.3) are read with file 02's `learner_preference_get` in two places:
`pad_begin` reads them for the trace, and the web view reads them before it draws ink.
The two agree, because a preference is changed on the settings screen alone and no answer
is open there: file 07 drops the answer in hand when a lesson is left (section 6).

### 3.4 Order of work for one answer

```
pad_enter, once, when the lesson takes the pad
   pad_begin → (strokes, undo, clear, pad_next)… → pad_finish
             → trace file on disk → ink_score → learner_record_attempt
   … and so for each written answer …
pad_leave, when the run ends or is paused
```

The trace is on disk before anything is scored or stored, as file 02 requires.

## 4. Internal design

### 4.1 Reading the trackpad

**The path.** A transparent native view sits above the web view for as long as write mode
lasts. It opts in to indirect touches and to resting touches, and reads every touch event
AppKit delivers. Each touch carries a position from 0 to 1 across the trackpad, an identity
that follows one finger from contact to lift, whether it is resting, and the device's
physical size. The identity has one exception: the system can end a touch and begin a new
one while the finger stays down (below). The research pass found that neither WebKit's view nor Tauri's wrapper
handles these events, so they are not consumed before the layer sees them. That was read
in source, and hands-on test 1 then ran it: the touches reach the layer (section 7).

**The cursor.** AppKit sends touches to the view under the cursor. Hiding the cursor is
therefore not enough. On entering write mode the pad:

1. moves the cursor to the centre of the capture layer;
2. detaches it from the trackpad, so it stays there;
3. hides it.

Three traps in these calls are known in advance:

- The call that moves the cursor measures from the top left of the main screen, while
  AppKit measures from the bottom left. The pad converts between them.
- After moving the cursor the system ignores input for a quarter of a second unless told
  not to. The pad sets that interval to zero.
- Hiding is counted: two hides need two shows. Escape and loss of focus can arrive
  together, so entering and leaving go through one guarded switch that can only be on or
  off.

On leaving, the three are undone in reverse. Tauri's own cursor-position call re-attaches
the cursor as a side effect, so the pad calls the system directly and never uses it.

**When the window moves.** The capture layer belongs to the window, resizes with its
content and goes where it goes. The parked cursor is a point on the screen and does not.
A lesson holds the pad for ten minutes or more, and in that time the window can move or
change size without the pointer: by a keyboard shortcut, by a window manager, by going to
or from full screen, or when a display is attached or taken away. The cursor would then
lie outside the layer, and touches would go to whatever view was under it.

- While the pad is held it listens for the window moving, changing size, changing screen,
  and entering or leaving full screen. Each time, it parks the cursor again at the centre
  of the layer.
- The cursor stays detached and hidden throughout. This is the first of the three steps
  done again. It is not the switch turned off and on.
- Only that one point matters. Every touch and every click goes to the view under the
  cursor, and the cursor does not move, so the layer need not follow the stage exactly
  once the pad is taken. Where a touch falls on the stage comes from its place on the
  trackpad, not from any rectangle on the screen.
- **Leaving full screen needs one thing more: the keyboard.** In hands-on test 1, after
  the window left full screen, the window itself and not the web view was left as the
  one that receives keys. The page then heard none of 52 key presses, while the cursor
  stayed hidden and frozen, and a press on the pad could not mend it. The cause lies in
  the window library and not in the system, so it comes back at every such exit. Each
  time the window leaves full screen, the pad therefore makes the web view the receiver
  of keys again, once the exit has ended. With that done, in the second sitting, the one
  key pressed after the return reached the page. The build tries it again (section 8,
  step 1).

**Clicks.** A physical click or tap-to-click still lands where the cursor is parked. The
capture layer takes every mouse, scroll and gesture event, so no button in the interface
can be pressed by accident while writing. It does nothing with them, except with the
three that the map asks for (below): the events of a slide with two fingers, those of a
pinch, and the click of a press.

**A touch with the pad pressed is a touch like any other.** A learner may press the pad
down to a click while touching it. In hands-on test 1 the owner chose that way in 208
choices of 286 in the first sitting, nearly all by a short click in place, and in 277 of
284 in the second, where three presses in four were held along a slide and the rest were
clicks in place. The touch goes on as it was, with the same samples and the same lift,
and in writing and in a lesson the click is one of the events that the layer takes and
does nothing with. So a press changes nothing there: not a stroke, and not a choice. That
is the owner's decision. File 07 section 4.3 holds the rule for a choice, and says what
the owner keeps open there. On file 08's map a press is reported (below), and the touch
goes on as it was all the same. While the pad is held, the click that the system makes
of a tap, where tap-to-click is on, comes after the lift and does nothing, on the map as
in writing and in a lesson: the layer passes it on nowhere.

The layer also sets a plain pressure behaviour, which is meant to stop a hard press
from opening Look Up. In hands-on test 1 the view reported the behaviour as set at every
start, and the second stage of a press was still reported on this machine. The layer
takes those events too, and nothing in the logs shows that anything opened.

**Which touch is the pen.** The first touch that begins while no pen is down, and is not
resting, is the pen. It stays the pen until it lifts or is cancelled. Any other touch
during that time is ignored and noted as a `stray_touch`. So two fingers can never both
draw, and a palm or the heel of the hand is harmless where it lands after the pen, or
lands marked as resting.

It is not harmless where it lands first. The system's mark of a resting touch does not
tell a heel: in hands-on test 1 the heel of the owner's hand began as resting in 1 touch
of 20. A heel that lands first and is not so marked is the pen, and the finger that
follows it is the stray and draws nothing. That happened in 4 episodes of 20 where the
finger was asked to land first, and in each of the 19 where it was not. The heel was on
the pad only where the test asked for it, so how often a learner's own writing meets the
case is not known. The rule stays as it is, and the build tries it (unit 03.2).

**A touch the system ends and begins again.** Where a heel rested on the pad and a finger
landed beside it, the system ended the heel's touch and began a new one at the same
place 0 to 17 ms later, though the heel had not left the pad: 12 times in the two
sittings. An `up` followed soon after by a `down` at the same place is therefore one
touch. How long the pad waits for that `down`, which must cover the 17 ms seen, and how
near the same place is, the build finds (unit 03.2). What was the pen stays the pen,
what was a stray stays a stray, a stroke is not broken, and a holder is given one touch,
which can make one choice and not two.

**Two fingers, for the map.** File 08's map is held as a lesson holds the pad, and also
needs the sheet slid and pinched. Where `pad_enter` was called with `gestures` true:

- The layer passes on the system's scroll and magnify events as `scroll` and `magnify`
  on the channel (3.1). They carry the system's own speed and the learner's own
  scrolling direction, and the coasting after the fingers lift arrives as further
  `scroll` events.
- A second touch that is not resting, begun while the pen is down, ends the pen's touch
  with `cancel`. It is not a stray touch. No touch is the pen again until every finger
  has lifted, so a slide or a pinch never chooses anything.
- A second touch can begin as resting and stop resting a moment later. In hands-on test
  1 that happened in one gesture of ten: the second finger was marked as resting for
  34 ms, the pen was not cancelled, and it ran on to a lift while the pinch's events
  arrived. So the pen's touch is ended with `cancel` in two more cases: when a touch that
  began as resting stops resting while the pen is down, and at the first `scroll` or
  `magnify` event of a gesture, whichever comes first.

With `gestures` false, as in every lesson, nothing here applies.

**A press, for the map.** A tile of file 08's map is selected by a **press**: the
trackpad pushed down to its click with the finger on it. Where `pad_enter` was called
with `gestures` true, the layer passes a press on as a `press` event on the channel
(3.1), with the time of the click's down as its `at`. The touch under it goes on as it
was. What a press does on the map is file 08's (its section 4.8).

- **A press is told from a tap by what the trackpad reports.** The click of a press comes
  while the pen's touch is down, and the pad reports a pressure with it: an event of the
  pad's own pressure value (below), whose time lies within that touch and is at or before
  that of the click's down. The click that the system makes of a tap has neither. It
  comes after the lift, and no pressure event comes with it. So the layer sends `press`
  for a click that has both, and for no other. A light tap is therefore never a press,
  whatever the system's "Tap to click" is set to.
- **By the events' own times.** A pressure event can reach the layer after the click it
  came before, as about half of them did in hands-on test 6 (section 7). So the layer
  compares the times that the events carry, and not the order in which it received them,
  and it sends `press` once the pressure event has been seen, though the pen's lift may
  by then have been delivered. The `at` it sends is that of the click's down all the
  same. How long the layer waits for a pressure event, the build finds.
- **No pen, no press.** While two fingers are down no touch is the pen (above), so a click
  made then sends no `press`.

With `gestures` false no `press` is sent.

**The knock, for the map.** The layer also makes the trackpad knock, a short beat under
the finger, whenever file 08's map asks for one with `pad_knock` (3.1). What a knock is
for, and when the map asks for one, are file 08's (its section 4.8). The pad never asks
for one itself: writing has no knock, and neither has any choice of a lesson.

- **The call.** A knock is AppKit's haptic feedback, the one documented call by which a
  program makes the trackpad give a beat: the default performer of
  `NSHapticFeedbackManager`, asked to perform a pattern with the performance time `now`,
  so that the beat is made at once and not held for the screen's next drawing. The call
  takes one of three patterns, `generic`, `alignment` and `levelChange`, and no
  strength. The three felt alike in hands-on test 6, so any of them would do. The layer
  gives every knock `alignment`, the pattern that the harness of that test uses where
  the three are found alike.
- **Only while the pad is held.** A call of `pad_knock` while the pad is not held gives
  no knock, and is not refused. The map asks for one only while it holds the pad (file 08
  section 4.8), so such a call is one that crossed the pad's letting go.
- **A slow call switches the knock off.** The call is made on the main thread, on which
  every touch also reaches the layer, so a call that held the thread up would hold the
  touches up with it. A call that takes more than `knock_slow_ms` therefore switches the
  knock off until the program is next started, and `pad_knock` then gives none. The first
  call after the program starts is not held to that, since the system may make itself
  ready in it.

**Coordinates and time.** AppKit's position has its origin at the lower left; the pad flips
`y` to match file 00. The device size arrives in points and is converted to millimetres.
Time is the event's own timestamp, put on the core's clock, and never the moment at
which the core received the event. In hands-on test 1 an event reached the core a median
10 ms after its own time and up to 37 ms after it, and in bursts: about half the points
came within a millisecond of the one before, and the rest about 16 ms apart, at the pace
of the display. Read by receipt, a stroke's points would have false speeds and a choice a
false time. The trace's `t` is the event's time counted from the attempt's first contact.

**The start of a touch.** The system holds back the first move of every touch. In
hands-on test 1 a written stroke's first move came a median 40 ms after the touch began,
with the finger by then about 1.3 mm away, and under a touch made with the pad pressed
it came later still. So a touch that moves at all has usually moved a millimetre before
its second point, live ink begins that much behind the finger, and a light stays where
the finger landed until then. The pad delivers what the system gives and makes up
nothing for the gap.

**Force on the documented path.** It reports no force per finger. It reports one pressure
value for the whole pad, and that value comes only as the pad is pressed down to a
click. Hands-on test 1 measured it: of 3,271 moving samples of light strokes and 1,063
of normal ones, none carried a pressure. The value begins as the pad reaches its click:
in hands-on test 6 every press had a pressure event stamped 3 to 16 ms before the
click's own down (section 7). It counts from 0 within each of the pad's two stages, and
starts from 0 again at the second. A finger writing lightly, with no click, therefore
gives no force at all on this path, and the pressure of a click says nothing of the
pressure of writing. The pad stores no force from this path.

**The force reader.** Real force while writing lightly is available from the private
multitouch framework. An open-source weighing tool, TrackWeight, reads it there, and its
source and the library under it were read for this design. For every scan of the pad the
framework hands over one record per finger in contact, with a position from 0 to 1, a
timestamp and a pressure value, whether or not the pad is clicked. So a second reader
runs beside the documented path, as it did in hands-on test 1:

- **It is used for ink and nothing else.** Positions, the choice of the pen, the cursor
  and every point that is scored stay on the documented path. The scorer reads force for
  the ink's width alone, where it asks whether strokes that should meet do meet (4.8).
- **Matching.** For each point from the documented path, the reader's newest scan is
  searched for the contact nearest in position. Both paths measure from 0 to 1 from the
  lower left. With one finger writing there is one candidate; with a palm down beside it
  there are two, and the nearest is taken. If the nearest contact is farther than
  `force_match_max`, or the scan is older than `force_stale_ms`, the point's force is
  null. The two limits are guards, and they go together: at `brush_fast`, the speed at
  which the brush is thinned most (4.6), the finger travels less than `force_match_max`
  in `force_stale_ms`. In hands-on test 1 they were seldom reached: 997 points in 1,000
  found a contact, 0.4 mm away at the median, in a scan 4 ms old. A scan's age is counted
  from the moment the reader received it, since the record's own time runs about 2 in
  100 slow. The newest scan is often the later of the two, because a point of the
  documented path reaches the core after its own time (above).
- **Scale.** The trace stores the raw value as it is (2.1). The tool's author takes it
  to be grams, with less than full confidence. In hands-on test 1 it was a whole number
  from 0 to 1,710. What the brush makes of it rests on `force_full`, the force taken as
  full (4.6). That value cannot be taken from firm strokes: pressed firmly on request,
  the owner's strokes read 977, which is past the pad's second click, while the owner's
  writing read between 50 and 80 at the median. At 977 the ink would not follow force at
  all. So `force_full` is the learner's to set (4.6), and it starts at the value the
  owner chose by eye with the brush drawn.
- **It runs only while a trace is open.** The framework delivers touches whichever app is
  in front, and force is wanted for ink alone. In a lesson write mode lasts a whole run
  (4.4), and most of a run is choosing. So the reader is started by `pad_begin` and
  stopped by `pad_finish`, `pad_give_up` or `pad_abort`. It is also stopped whenever
  write mode ends in the middle of an answer, as on a pause or on sleep, and started
  again when writing resumes. During a step that only shows or chooses, nothing reads
  the private framework.
- **It reads the device the pen is on.** It takes the device whose size matches the one
  the documented path reports for the pen's touch, whether that is the built-in trackpad
  or an external one. The framework gives a surface's size in a unit of its own, which
  reads as hundredths of a millimetre: its figure for this laptop's pad is 12,740 by
  7,759, up to 0.8 in 100 larger than the documented path's 127.0 by 77.0 mm. A size
  therefore matches within 2 in 100, since an exact match would leave the reader off. With no match it stays off. The first device in the framework's
  list is not trusted: on a laptop with a Touch Bar, as this one is, the Touch Bar has
  been reported to come first.
- **It guards itself.** The binding is this project's own: about a dozen C declarations
  and one record of 96 bytes, with pressure at byte 52. Nothing in the framework says when
  that layout changes, and neither library read handles a change. So the reader checks its
  first scans: positions between 0 and 1, the time of receipt moving forward, pressure
  not negative. If
  they fail, or a function is missing, it switches itself off for the session. Its
  callback is declared as returning a number and returns zero. One unconfirmed report says
  that a callback returning nothing stops the system's own swipes on a later system beta,
  and returning zero costs nothing.
- **Without it nothing breaks.** Force is null, and the ink follows speed alone (4.6).

The reader needs the app to run outside the system's sandbox, which it does. It asks for no
permission that the tools read were seen to request.

No source showed the pressure value while a finger moves: the weighing tool tells its
user to keep the finger still. Hands-on test 1 measured it. Of the samples of moving
strokes, 998 in 1,000 carried a pressure. The value was steady along a stroke, told
light, normal and firm strokes apart, with medians of 16, 139 and 715, and followed the
finger's speed little. In the owner's writing with the brush drawn, 98 moving points in
100 carried a force.

**Leaving write mode.** Write mode ends when the app or window loses focus, when the
machine sleeps, when whoever took the pad gives it back (4.4), or when anything fails. In
every case the cursor is restored first. A guard restores it if the pad's code fails.

**If the process is killed**, no guard runs, and what was done to the cursor has to end
with the process. Hiding belongs to the process that hid it, so the cursor shows again by
itself. Detaching ends the same way: Apple describes the call as acting while the
calling application is in front, and hands-on test 1 bore that reading out. The app was
killed outright in write mode twice, and each time the cursor was visible and moved
(section 7). The app attaches the cursor
once every time it starts, which does nothing where it was never detached.

**System gestures.** macOS gives an app no documented way to switch off system gestures.
One finger writing does not trigger them. An accidental second finger can. The pad asks for
no extra permission to prevent this. If a gesture takes focus away, write mode ends, the
strokes so far are kept, and the answer is marked as interrupted (4.9).

A gesture can also take the fingers and leave the focus where it was, and the pad cannot
see that. In hands-on test 1 four fingers landed together and a system gesture stood
open for about 5 s. The window kept focus, so write mode went on with the cursor hidden,
and three of the four touches never ended: the system sent neither a lift nor a cancel
for them. Section 6 says how the pad ends a touch that was left so.

### 4.2 Other devices and the fallbacks

| Situation | What happens |
|---|---|
| External trackpad | Same path. The pad takes its shape from the device the first touch came from after `pad_enter`, and ignores touches from any other device until the pad is given back. Where that device is not the size the stage was laid out for, file 07 lays the stage out again, and that first touch counts for nothing. |
| The documented path proves unreliable, which it did not in hands-on test 1 | The private multitouch framework takes over capture as a whole, behind a build switch, through the same binding the force reader uses (4.1). It is undocumented, can break with a system update, captures touches whichever app is in front, and cannot be sandboxed. The pad would check that the app is in front before using any touch. |
| No trackpad, or the capture layer cannot be created | Press and drag with a mouse inside the pad, cursor visible. The trace records `mouse` and `pointer`. |

**A mouse has no surface to measure**, and several values in this file are in
millimetres: `tap_length`, `lift_gap_dist`, `brush_fast`, `stall_speed`, `meet_slack`
and the brush's widths. With a mouse the
trace records, as the device's size, the size the stage was laid out for: the trackpad
last used, or 127 by 77 mm where there never was one (file 07). A millimetre is then a
millimetre of that pad as it is drawn on the screen, which is the same share of the stage
whichever device draws. On a stage 750 points wide, `tap_length` comes to under 6 points
and `lift_gap_dist` to about 15. The scorer converts a mouse's points with that size
exactly as it converts a finger's.

Windows and Linux both expose absolute touchpad positions at a lower level. They are out of
scope and noted only so that the trace format does not assume AppKit.

Handwriting speed depends on the device, so the learner model keeps a separate fluent pace
for each kind of device (file 02).

### 4.3 The pad and the square

- The pad on screen has the proportions of the trackpad, read from the device. On this
  laptop that is 127 by 77 mm.
- The writing square is the largest centred square, 77 mm a side here. Two faint lines
  mark its sides. Nothing else is drawn in the square during recall: no grid, no
  reference, no cursor, no stroke count. The margins beside it are the wings of file 07's stage: the
  left one holds the picture that prompts the answer, and the right one what has already
  been written. A traditional practice grid is a setting, off by default, kept as
  `lesson.grid` (file 07).
- Strokes that run into the side margins are recorded and scored like any others. The
  square is a guide, not a boundary.
- A touch maps to the same relative spot on the pad. There is no acceleration and no
  smoothing between finger and ink.

**Words.** A word is written one character at a time. When the learner marks a character
done, its ink shrinks to a small mark beside the square, in the right wing of file 07's
stage, and the pad clears for the next. The last character's "done" ends the answer. The
pad knows how many characters to expect, which gives nothing away that the prompt has not
already.

### 4.4 Write mode

```
idle ──click on pad, or Shift──▶ writing ──Escape, focus lost, sleep──▶ paused
  ▲                                 │  ▲                                   │
  └────── writing step ends ────────┘  └──click on pad, or Shift───────────┘
```

- **Idle.** The pad is visible and the cursor is free.
- **Writing.** The cursor is parked, frozen and hidden. Touches draw.
- **Paused.** The cursor is back. Strokes written so far stay on the pad. Returning to
  writing continues the same answer, unless whoever holds the pad has dropped it in the
  meantime with `pad_abort`. File 07 does so when a pause has lasted longer than its
  `recap_after` (section 6).

**In a lesson the pad is held throughout.** File 07 takes the pad with `pad_enter` when a
run starts, whatever its kind, and gives it back with `pad_leave` when that ends,
because every choice in a lesson is made by touch and not only the writing. Write mode
then lasts through steps of every kind, and no step has to enter it. In the diagram,
"writing step ends" is that giving back. A pause and a return work as shown: Escape
brings the cursor back, and a click on the pad or a tap of Shift resumes.

### 4.5 Keys

One hand writes; the other rests on the keyboard. Each action has a key on both sides, so
neither a right-handed nor a left-handed writer has to reach across.

| Action | Left side | Right side |
|---|---|---|
| Done | Left Shift, tapped alone | Right Shift, tapped alone |
| Remove the last stroke | `Z` | Delete |
| Clear and start the character again | Shift + `Z` | Shift + Delete |
| "Don't know" | `Q` | `/` |
| Show or hide the key card | `` ` `` | `` ` `` |
| Leave the pad. In a lesson this pauses, and pressed again leaves (file 07 section 4.2) | Escape | Escape |

- **A tap of Shift** means Shift pressed and released with no other key in between, within
  `shift_tap_max`. Holding Shift to reach Shift + Delete and then letting go does nothing.
  A tap is told from a hold by its length alone, and that length is never shown.
- "Done" with nothing written is ignored.
- The key card is on `` ` `` and not on Tab, because Tab is the tone key when typing (file
  04).
- Outside write mode, a tap of Shift on a visible pad enters it, as a click on the pad does.
- The keyboard stays with the web view throughout, and is given back to it after the
  window leaves full screen (4.1); the capture layer takes touches and mouse events only. So the pad reads none of these keys itself (3.1). The web view hears
  a key and whoever holds the pad makes the call it stands for: `pad_next` or
  `pad_finish`, `pad_undo`, `pad_clear`, `pad_give_up`, `pad_help`, and for Escape
  `pad_leave`.
- These are the pad's own keys. File 07 holds the full list for a lesson, which adds
  "hear it again" on Space, Return as a second "done", and the actions that only a lesson
  has, and keeps every key here as it is.

**The key card.** The pad itself shows no key labels. The `` ` `` key, at the top left,
opens a small card that maps each key to its action: as symbols at first, and as the
Mandarin word once the learner knows it (file 00 section 12). Opening the card counts as
an interruption, so reading it is not timed against the learner. Its look is for file 07.

### 4.6 Ink

Live ink is drawn in the web view on a canvas, from the points arriving on the channel. The
shape of a stroke is a filled outline of varying width. The brush is the one the owner
approved as hands-on test 1 drew it.

**The line is not smoothed.** The ink runs through the points as they came, each at its
own place. Between two neighbouring points it is a disc at each, as wide as the brush is
there, and the straight band that touches both. The pieces of a stroke are filled
together as one shape, so its ends are round. No point is moved, filtered or held back,
while the finger writes or after it lifts. What is steadied is the width, below, and
never the path. This is the owner's decision, on what the test found. Over a few points
the raw line strays sideways from a smooth path by 0.01 to 0.03 mm, which is the grain
of the pad. A slow stroke wavers more over a longer stretch: plain strokes 64 mm long,
drawn at about 30 mm a second, lay 0.26 mm from a smooth arc as a root mean square, and
0.75 mm at the most. That waver is the hand's, and none of the filters tried took it
out. A filter strong enough to be seen trails the finger by 2 mm or more and pulls
corners in.

**Brush width** follows force and, inversely, speed. It is worked out for the points of
one stroke in order, from their own times (the trace's `t`), their places in millimetres
of the pad, and their forces. Section 4.11 holds the value of `force_full` and of each
name below that begins `brush_`.

- **The share of force.** A point's raw share is its force divided by `force_full`, and
  never more than 1. A force of 0 is a reading like any other, and its share is 0. A
  point whose force is null takes the last force the stroke had, or, in a stroke that has
  had none, the raw share `brush_no_force`. A stroke's first point is read before the
  finger has settled, so once the second point has come the first takes the second's raw
  share.
- **`F` follows the raw share.** At a stroke's first point `F` is the raw share. At each
  later point it moves toward the raw share by `1 − exp(−dt / τ)` of the difference
  between them, where `dt` is the time since the point before, in milliseconds. `τ` is
  `brush_rise_ms` where the raw share is above `F`, and `brush_fall_ms` where it is
  below.
- **`S` is the speed.** `V` starts at 0 at the first point and follows the finger's speed
  across the pad, in millimetres a second, in the same way, with `brush_speed_ms` for
  `τ`. `S` is `V` divided by `brush_fast`, and never more than 1.
- **A pause.** The pad sends nothing while the finger is still, so a pause is one long
  `dt`. In the two steps above `dt` is counted as `brush_step_cap_ms` at most, so that
  after a pause the width picks up where it left off. The speed itself is the distance
  from the point before over the whole of the time between the two, and 0 where no time
  lies between them.
- `g = F^brush_gamma × (1 − brush_thin × S)`. The power is under 1, so that light
  pressure already shows: a tenth of the full force is a fifth of the way up.
- The width, in millimetres of the pad, is `brush_hair + (hi − brush_hair) × g`, where
  `hi` is the greatest width of the weight in use.

| | At rest | At `brush_fast` or faster |
|---|---|---|
| **Full force** | The weight's greatest width, `hi` | `brush_hair` plus 0.6 of the difference between `hi` and `brush_hair` |
| **A light touch** | Thin | Thinnest |
| **A force of 0** | A hair, `brush_hair` | A hair |

A stroke therefore swells as the finger presses and tapers to nearly nothing where it
leaves the glass. In the test the pressure fell over about the last 4 mm of every stroke,
flicked or not.

**Three values are the learner's**, set in the program's settings and by no key on the
pad. That is the owner's decision. Section 2.3 gives the preference that keeps each, and
section 4.11 the values each can take and the one it starts at.

- **The weight** is `hi`. It can be set anywhere from the thinnest to the thickest of
  the three widths that the owner tried in hands-on test 1.
- **The ends** choose `brush_fall_ms`. With thin ends the width follows a falling force
  at once, so a lift tapers. With full ends it follows slowly, so a lift stays wide.
- **The force taken as full** is `force_full`. It can be set anywhere from the least to
  the greatest of the three values tried in the same test.

**The settings show what each does, and no number.** This too is the owner's decision.
The weight and the force taken as full are each moved by a slider whose two ends are
named in words, and the ends are a choice of two, in words. File 07 lays the controls
out and says how a slider is moved (its section 4.21). Beside them the screen draws a
**sample stroke** with the brush as the three values stand, and draws it again as a
slider moves, so that the learner sees what each does.

- **Its path** is the centre line of one reference stroke: the second stroke of 人,
  which falls to the right, from `ink_reference` (3.2). It is drawn at the scale of file
  07's stage, so that the sample is as wide on the screen as the learner's ink will be.
- **Its course is made up** and ships with the app: a time and a force for each point
  along the line. It is nobody's handwriting, and no trace of a hand is kept for it.
- **What it must show.** A hair where the stroke lands, since the force there rises from
  nothing. The greatest width in its middle, where the course is slow and the force
  reaches 120 in the reader's unit, the least value that can be taken as full. An end
  where the force falls away before the lift, which thin ends draw as a taper and full
  ends leave wide. So a heavier weight widens the middle, a greater force taken as full
  thins it, since the course's forces stay as they are, and the choice of ends changes
  the lift.
- The times and forces themselves are the build's to set within that.

**What a landing draws.** A stroke that has one point and has not ended is a dot as wide
as `brush_hair`: the finger has landed and its force is not yet known. When the second
point comes, the first is drawn by the rule. A stroke that ends with one point is drawn
by the rule too, at that point's own share. A stroke that ends with no point carrying a
force, as a tap does, is a dot at the share `brush_no_force`. Nothing is drawn narrower
than one point of the screen, so a hair can be seen.

**Without force**, where the reader is off or finds no contact (4.1), every point has the
raw share `brush_no_force`, and the width varies with speed alone.

**The grey reference is drawn with the same brush.** Where the pad shows a character in
grey for the learner's ink to be written over or held against, it draws the character
from the centre lines of its reference strokes (`ink_reference`, 3.2) with the brush, and
not from their printed outlines. That is the character to trace (4.7), the reference
that fades in behind a right answer, and the whole character under the ink that ends a
correction (4.10). This is the owner's decision. A single reference stroke that the pad
shows is drawn in the same way, along its own centre line: the stroke drawn for the
learner in guided mode after two misses (4.7), and in a correction a missing stroke and
a reference stroke laid over a weak one (4.10). Each keeps the colour and the strength
that its own section gives it.

- **Its weight is the learner's own**: `hi`, as the preference stands.
- **It is about as wide as an ordinary stroke.** That is the owner's decision. The
  reference has no hand, so it has a share of force of its own, `reference_share`, whose
  value section 4.11 holds, and no speed: every point takes that share, and `S` is 0. So
  `g` is `reference_share` to the power `brush_gamma`, which is 0.51 at the starting
  values, and the reference is 2.0 mm wide on the pad at the starting weight, 1.5 mm at
  the least and 2.6 mm at the greatest. The share of a stroke without force,
  `brush_no_force`, is not used for it: it would draw the reference 2.7 mm wide at the
  starting weight, which is wider than most written strokes.
- **It is one width from end to end, with round ends.** A taper is made by a hand, and
  the reference has none. Neither the ends nor the force taken as full changes it.
- **It is measured as the ink is**, in millimetres of the pad, so the two keep their
  widths beside each other in a window of any size. Where ink is shown smaller, as the
  mark of a finished character is (4.3), the reference behind it is made smaller with
  it.
- Its colour is file 07's (its section 4.20).

A printed outline is as wide as its typeface cut it, whatever brush the learner writes
with. Drawn with the brush, the reference keeps one proportion to the learner's ink at
every weight: a little over half of the widest stroke that the weight can draw. The
owner's strokes in hands-on test 1 were 2.0 mm wide at the middle, at the median (4.11),
which is the reference's width at the starting weight. A stroke of that width that lies
on its place covers its reference along its body, and grey that shows beside it says
that the line was off its place there (4.10). Two things still leave grey where the
line is true. A stroke drawn thinner than an ordinary one, by a light press or a quick
hand, leaves a thin rim on both its sides: one stroke in twenty of the owner's was
0.9 mm wide or less (4.11), and such a stroke leaves about half a millimetre. And a lift
tapers where the reference keeps its width, so a little grey shows at the ends of
strokes. Whether a grey of that width reads well under such ink, as a guide to trace and
as the grade behind a right answer, has not been tried: it is judged by eye in the first
build (section 7).

**A trace keeps the brush it was drawn with.** Changing a setting of the brush changes
how ink is drawn from then on, and nothing in a trace already written.

- **What is stored.** A trace holds each force as its reader gave it, and holds the brush
  once, apart from the points, as it stood when the trace was opened (2.1). No width is
  stored. The force is divided by `force_full` and held to 1 only when a width is worked
  out, so a press harder than `force_full` is whole in the record.
- **One thing of it is scored.** Pressure is never judged for itself. The scorer works
  the widths out again from the trace for one question: whether the ink of two strokes
  that should meet did meet (4.8). There the width counts as it was seen, so wider ink,
  from a harder press, a heavier weight or full ends, closes a meeting that narrower ink
  leaves open. Two learners who draw the same lines get the same result under any
  pressure and any settings, unless a meeting that the ink of one closed shows paper
  under the ink of the other.
- **Its widths can be worked out again.** The width follows from a stroke's saved
  points, the pad's size and the trace's `brush`, and from nothing else: not from when a
  point was received, not from what was drawn before, and not from a preference as it
  stands later. So the scorer, which works the widths out from the trace (4.8), finds
  the ink as it was written, however long after and whatever brush the learner has
  chosen since.
- **The web view is not handed the trace's `brush`.** It draws the answer in hand from
  the preferences it read, which are that brush for as long as the answer is open
  (3.3): as the points arrive, again after it reloads (`pad_strokes`), and in the replay
  of a correction (4.10). Nothing in the program draws the trace of an earlier answer.
  Whatever comes to do so takes the brush from that trace.

**Latency.** A point travels from the touch event through Rust and a Tauri channel to the
canvas. Hands-on test 1 measured this route, and the owner saw no lag on it. Both figures
below run from the moment the core received a point to the start of the frame that drew
it.

- With a plain line, on a page that painted sixty frames a second: 7 ms at the median,
  and 9 ms at the 95th point in 100.
- With the brush drawn, on a page that painted thirty frames a second: 12 ms at the
  median, and 26 ms at the 95th point in 100. The longer wait is the frame's and not the
  brush's. Painting a frame of the brush took 2 ms at most, and thirty frames a second is
  what a page is given on the battery in Low Power Mode (file 07 section 4.22).

Before the core has a point, its event has been on the way for about 10 ms (4.1). From
the touch's own time, the plain line's frame began 17.5 ms later at the median and 25 ms
later at the 95th point in 100. No figure counts the screen's own refresh. Live ink
therefore stays in the web view. The native capture layer, which sits above the web
view, remains the fallback, and could save only the part of the delay that comes after
the core.

### 4.7 The three modes

| Mode | Pad shows | Checked | Counts as an answer |
|---|---|---|---|
| **Trace** | The character in grey, drawn with the brush (4.6). | Each stroke as it is written. | No |
| **Guided** | Nothing. | Each stroke as it is written. | No |
| **Recall** | Nothing. | Nothing until done; then the whole character. | Yes |

- **Trace** is how a character and its stroke order are introduced, and what follows a third
  wrong try. An accepted stroke settles onto its stroke of the grey reference. A wrong
  one fades.
- **Guided** is practice straight after an introduction. A wrong stroke fades and the
  learner tries again. After two misses the stroke is drawn for them, in its direction, and
  they write over it.
- **Recall** is the question. Nothing is checked or shown until the learner marks the
  character done, because a check after every stroke tells them where they went wrong
  before they have finished.

Trace and guided steps are recorded as attempts with the context `practice` (file 00
section 6), so their traces are kept. The learner model stores them and draws no evidence
from them.

**Checking one stroke** (`check_stroke`). The expected stroke is the next one in order. The
written stroke is accepted when its direction and shape match, and its length where
length can be judged (4.8, step 5), and it sits roughly where it should. In trace mode
"where it should" is the grey reference on the pad. In guided mode there is none, so the
frame is found as the learner writes:

- **The first stroke** is judged on direction and shape alone. Where it lands is where the
  character is. The frame, which starts at the size of the writing square, is moved to put
  that stroke on its reference. It is not yet scaled.
- **Later strokes** are also judged, loosely, on position. Once the frame is scaled, that
  is the stroke's offset from its place in the frame, up to `place_max`.
- **Until the frame is scaled, only the side is judged.** The size of the writing is not
  yet known, and a place in an unscaled frame is the wrong place for a character written
  small: at half size the second stroke lands half as far from the first as the frame
  expects. So the test is this. Take the line from the middle of the strokes accepted so
  far to the middle of the new stroke, on the pad and in the reference. The two lines
  must point less than a quarter turn apart, whatever their lengths. That is the sign of
  one product of coordinates, so no angle is computed. A second stroke on the wrong side
  of the first is refused, and one on the right side is accepted at any distance.
- **Where there is no side, position is not judged.** If the reference's own line is
  shorter than `side_min`, the new stroke lies over the earlier ones, as the second
  stroke of 十 crosses the first. Until the frame is scaled such a stroke is judged on
  direction and shape alone.
- **The frame is scaled** once the accepted strokes can set a scale (4.8, step 2): there
  are at least two of them, and together they span at least `frame_min_extent` of the
  square in their larger direction. From then on it is refitted after every accepted
  stroke.
- **Length is judged only once the frame is scaled.** Before that the size of the writing
  is not known, and a stroke of a small character would be refused as too short. A
  character of one stroke is the exception, as in recall: its frame is never scaled, and
  its one stroke is judged for length at the size it was written.
- **Meetings are not asked.** A stroke is not refused for leaving paper where it should
  meet an earlier stroke. Whether strokes meet is asked of a recalled character alone
  (4.8). The owner has decided this: the two modes teach order and shape a stroke at a
  time and are no answer, and in trace mode the grey reference already shows where the
  stroke should end.

A first stroke that is a dot or a single line says nothing reliable about the size of the
character, and scaling the frame to it would put every later stroke in the wrong place.
The test is on the larger direction because many characters are flat or narrow. 二 has
little height and 月 little width, and neither should be kept from fitting for that.

A stroke that fits a later stroke better than the expected one is refused as out of order,
and the verdict says so.

### 4.8 Scoring a recalled character

The research pass read three open-source matchers. All check one stroke at a time in a
fixed order, and none reports order apart from shape after the fact. This scorer assigns
the written strokes to the reference strokes as a set, then reads the order off the
assignment. It reads the strokes that stand when the answer is given: one the learner
removed stays in the trace (2.1) and is not scored. Lengths below are in **box units**:
the reference square has side 1.

**Step 0. Prepare the reference** (once per character). Each centre line is resampled to
`resample_n` points by length along the stroke. Its length, its number of turns and the
part it belongs to come from file 01. So do the meetings of the character, or of the part
where a part is asked for on its own ("Strokes that should meet", below).

**Step 1. Clean each written stroke.**

- Convert pad coordinates to millimetres with the device size, so that the two axes are on
  the same scale, then to box units.
- Drop repeated points.
- Set aside as a tap any contact that travels less than `tap_length` on the pad. This is a
  physical measure, in millimetres: a finger that touched and did not move. It is not a
  share of the square, because a dot in a character written small is short on the pad and
  is still a stroke. A tap is listed with the noise and not scored. Short stray marks are
  dealt with in step 2, once the size of the writing is known.
- **Merge an accidental lift.** Two contacts become one stroke when the second begins within
  `lift_gap_ms` of the first ending, within `lift_gap_dist` on the pad, heading the same
  way to within `lift_gap_angle`. The distance is physical too: a finger that skips does
  so by millimetres, whatever the size of the writing. The stroke is flagged `merged` and
  nothing is held against it.
- Resample to `resample_n` points and smooth lightly with a filter that looks both ways.
- Find the turns in the stroke.

**Step 2. Fit the frame.** Size and position on the pad are not judged, so the written
character is moved and scaled to lie over the reference: one scale for both axes and a
shift. The scale is the larger span of the reference's bounding box divided by the larger
span of the ink's, so a flat character is sized by its width and a narrow one by its
height.

- **Stray marks are kept out of the box.** The ink's box is measured twice: over every
  stroke, and then again without any stroke shorter than `noise_length` of the first box's
  larger span. A stray mark beside the character then cannot stretch the box. A dot is
  about three times that long and stays in.
- **Two passes, wherever there is something to refit by.** After the first assignment, a
  written stroke that matched nothing and is shorter than `noise_length` in the fitted
  frame is set aside as noise. The fit is then redone by least squares over the matched
  points, and the assignment is run once more without the noise. Noise takes no part in
  anything after this: not the count, not the reading against lookalikes, not the grade. A
  short stroke that matched a reference stroke, such as a dot, is never noise.
- **Where there is nothing to refit by.** The second fit needs matched strokes that can
  set a scale. If the first assignment matched none, or only strokes that together span
  less than `frame_min_extent` of the box in their larger direction, as a single dot
  does, the first fit stands. Nothing is set aside as noise and the assignment is not
  run again.
- **Where the first assignment matched nothing at all**, the ink is not this character in
  any frame the scorer can find. It is not scored stroke by stroke. The answer is wrong
  with a `count` error: every reference stroke is `missing` and every written stroke is
  `extra`. The grade is 0, there are no part scores, and nothing is read against the
  lookalikes, since step 7 compares two fits and here there is none.

The ink has to be able to set a scale before it is rescaled. Two cases are tested first,
in this order.

1. **Ink whose larger span is under `frame_min_extent` of the square.** That is smaller
   than a fingertip can draw with any control. It is not scored stroke by stroke. The
   answer is wrong, as a `shape` error on the whole character, with a grade of 0 and no
   part scores, and the correction shows the character at full size.
2. **A character of one stroke.** Any single line can be stretched to match another. The
   frame therefore keeps the scale of the writing square, and only its position is
   fitted. A stroke of 一 is compared at the size it was written, and the length check of
   step 5 does the rest: a scratch shorter than `length_min` of the reference's length is
   refused. Stretched to fit, the same scratch would have been a perfect 一.

Neither case looks at the smaller span. A character written at half size anywhere on the
pad is fitted like any other, however flat or narrow it is.

**Step 3. Assign strokes.** A table of costs is built, written stroke against reference
stroke. A cost is a weighted sum of three measures, each in box widths of the fitted
frame: the average distance between matching points, the greatest separation along the
two lines, and the difference in length. The weights are `cost_weights`. Each cell holds the smaller
of the cost as written and the cost reversed.

- A small extra cost for distance in sequence (`order_tiebreak`) makes parallel strokes that
  could go either way resolve to "in order".
- **The table is square**, with as many rows and columns as written and reference strokes
  together. With W written strokes and R reference strokes it has W real rows and R dummy
  rows, R real columns and W dummy columns. The cheapest complete assignment is found
  exactly.
- **Dummy rows and columns** let a missing or extra stroke fall out of the solution
  instead of forcing a bad match. A written stroke set against a dummy column costs
  `miss_cost`: it is extra. A reference stroke set against a dummy row costs `miss_cost`:
  it is missing.
- **A dummy row set against a dummy column costs nothing.** Every true match leaves one
  such pair over, so charging for it would add one `miss_cost` to every match. A stroke
  would then be matched only where its cost was under one `miss_cost`, when the rule
  intended is two: leaving one written stroke and one reference stroke unmatched costs
  two `miss_cost`, matching them costs their own cost and no more, and so `miss_cost` is
  set at half the highest cost a true match may have.
- A pair farther apart than `place_max` cannot be matched: a stroke on the wrong side of
  the character is not that stroke. Such a pair costs `forbid_cost`, a fixed number far
  above two `miss_cost`. It is not given the largest number the machine can hold, which
  would overflow when costs are added.
- **Costs are whole numbers.** Each is worked out in box units, multiplied by
  `cost_scale` and rounded to the nearest whole number, an exact half going up.
  `miss_cost`, `order_tiebreak` and `forbid_cost` are whole numbers on the same scale.
  An assignment of a hundred strokes, each at `forbid_cost`, still sums to far less than
  a 64-bit number holds.
- Joined and broken strokes are then tested: one written stroke against two reference
  strokes end to end, and two written strokes against one reference stroke.
- **A stroke lifted and gone on with is a broken stroke, whatever its ink.** Two written
  strokes that are found to be one reference stroke are not made one because their ink
  touches. The second stroke of 口 runs across and turns down in one contact. Written
  as a stroke across, a lift, and a stroke down from where the stroke across ended, it
  is a stroke wrongly gone on with after a lift, or a stroke that the character does not
  have, and a `count` error (step 4). This is the owner's decision. The one joining of
  two contacts is step 1's, of an accidental lift.

**Step 4. Count.** Unmatched reference strokes are `missing`. Unmatched written strokes are
`extra`. Strokes set aside as noise in step 2 are neither: they are reported and not held
against the answer. Any missing, extra, joined or unmerged broken stroke is a `count`
error.

**Step 5. Judge each matched stroke.**

| Check | Passes when | Strictness |
|---|---|---|
| Direction | The cost as written is lower than the cost reversed. A stroke shorter than `dot_length` has no clear direction and always passes. | Strict |
| Length | In the fitted frame, before the stroke is scaled on its own: its length is between `length_min` and `length_max` times the reference. This refuses a stroke far too short or too long for its place. The band is too wide to tell 土 from 士, where only the relative lengths differ; step 7 does that. | Firm |
| Shape | After centring and scaling the single stroke: its separation from the reference is at most `shape_max`, trying a few small rotations; each segment's angle is within `angle_first` or `angle_later`; and it has the expected number of turns. | Firm |
| Placement | Its offset from its place in the fitted frame, used for the grade only, up to `place_max`. | Loose |

Each stroke gets a `shape` score: 1 for a perfect match, 0.5 at the threshold of
acceptance, falling to 0.

**A stroke is accepted when it passes both firm checks**, length and shape. Direction is
reported apart, as its own kind of error. A firm check is one that can refuse a stroke,
where placement only lowers the grade. Its limits are not meant to be narrow for that:
they are to be set on the lenient side (4.11).

- The two firm checks can disagree. Shape is judged after the stroke has been scaled on
  its own, so a 一 written at a third of its length has a perfect shape. Only the length
  check sees what is wrong with it.
- A stroke refused on either check is not accepted, and is a `shape` error: the kind
  covers a stroke of the wrong length for its place as well as one too far from its
  form. The stroke's `length` says which way it failed, `short` or `long`, so that the
  correction can lay the reference stroke over it at its true length.
- In the averages of steps 8 and 10, a stroke refused for its length counts as 0,
  whatever its shape score. A stroke of the wrong length for its place is not that
  stroke. The shape as measured stays in the detail.

**Step 6. Read the order.** Take the reference index of each written stroke, in the order
written. The order is right when those numbers only rise.

- Any fall is an `order` error.
- The strokes outside the longest rising run are marked as out of order, which says how
  much of the character was misordered.
- The replay (4.10) stops at the first stroke that was written ahead of one that should
  have come before it.

A reversed stroke is a `direction` error.

**Step 7. Does it read as the right character?** The same strokes, noise left out, are
compared, without regard to order, against the target and against each of the target's
lookalikes (file 01). If a lookalike fits better than the target by `read_margin`, the
character is `misread`, `read_as` names what it reads as, and the learner model records a
mix-up. This is the direct form of "would someone read this as what was meant".

**Step 8. The handwriting grade.** A number from 0 to 1 for how close the character is to an
acceptable read. It is the attempt's `score`.

| Part of the grade | Weight | From |
|---|---|---|
| Stroke shapes | 0.5 | The average `shape` score over the reference strokes, counted as step 10 counts a part's: a stroke that is missing, or was refused for its length, is 0, and an extra stroke counts for nothing. |
| Placement and proportion | 0.3 | How far strokes sit from their places, and how each part's size and position compare with the reference. |
| Distinctness | 0.2 | How clearly the target fits better than its nearest lookalike. Full marks for a character that file 01 gives no lookalike. |

Each of the three runs from 0 to 1.

**Placement and proportion lower the grade and never fail a character**, short of
`place_max`, beyond which a stroke is not matched at all (step 3). The weighted sum does
not keep that promise by itself, so the grade has a floor.

- Take strokes accepted at 0.65, a distinctness of 0.70 and a placement of 0.15. The sum
  is 0.325 + 0.045 + 0.14 = 0.51. That is under `legible_pass`, though every other test
  passed: placement alone would have failed the character.
- So the sum is worked out a second time with the placement part at full marks: here
  0.325 + 0.3 + 0.14 = 0.765.
- **Where that second figure reaches `legible_pass`, the grade is not allowed below
  `legible_pass`.** This character's grade is 0.60. It passes, as roughly as a character
  can, and file 02 counts it as rough (its `neat_mark`).
- Where the second figure is itself under `legible_pass`, the strokes and the
  distinctness are not enough whatever the placement, and the grade stands as first
  worked out. With strokes at 0.52 and a distinctness of 0.10, even perfect placement
  gives 0.26 + 0.3 + 0.02 = 0.58.

**Step 9. The verdict.** A character is correct when all of these hold:

- no `count`, `order`, `direction`, `apart` or `misread` error, where `apart` is an open
  meeting ("Strokes that should meet", below);
- every stroke is accepted (step 5);
- the grade is at least the exercise's pass mark, which is `legible_pass` for every
  handwriting exercise (file 07 sets no other).

**No character is wrong without a named error.** A stroke that is not accepted is a
`shape` error. So is a grade under the pass mark where every stroke was accepted: the
character as a whole is too far from its form. By step 8 that comes only from strokes
barely accepted in a character barely told from its lookalike, and never from placement.

**A word** is correct when every character is. Its `score` is the lowest of its
characters' grades: a word that is correct then has no character under the pass mark,
and the number shows the weakest character, as a spoken word's does its weakest syllable
(file 06).

**Step 10. Parts.** A part's score is the average shape score of its strokes, blended with
how well the part sits and is sized inside the character (`part_place_weight`). A stroke
of the part that is missing, or was refused for its length, counts as 0 in that average.
An extra stroke belongs to no part and lowers none.

- **The strict checks then apply to the part's own strokes.** Where one of them is
  missing, joined, broken or reversed, or their reference numbers do not rise in the order
  they were written, or a meeting between two of them is open, the part was not written
  rightly, however good its shapes. Its score is capped at `part_fault_max`. That is under
  one half, so file 02 takes a little credit from the part and gives it none (its section
  4.7).
- **Only the part's own strokes count for this.** A meeting is the part's where both its
  strokes carry the part's path. The scorer finds it among the character's meetings
  (step 0), and never in the part's own list, whose strokes are numbered as the part's
  exemplar has them. An open meeting between a stroke of one part and a stroke of
  another is a mistake about the character. So is an order wrong
  between parts: writing 子 before 女 is a mistake about 好 and not about either part. Each
  part's strokes still rise among themselves, each part keeps its score, and each is
  credited. 女 written with its own strokes in the wrong order is another matter: its score
  is capped whatever the rest of 好 was like.
- **A part's `correct`** is 1 when none of its strokes is missing, joined, broken,
  refused, reversed or out of order among themselves, and no meeting between two of them
  is open. It is 0 otherwise. A part is not an answer of its own and has no pass mark.
  File 02 moves its credit by the score, and reads this only to find the one weak part of
  an answer (its section 4.13).

These become the attempt parts that move each part's credit in the learner model, in the
order of 2.2.

**Strokes that should meet.** The ink is paint, and what the learner saw on the pad is
what is judged. Where the printed character has one stroke end on another, as at each
corner of 口, the written strokes must meet there too, and it is their ink that says
whether they do, never their centre lines alone. This is the owner's decision, and it
holds both ways.

- **A learner who saw a corner closed is never told that it was open**, however far
  apart the two centre lines stopped.
- **A corner that shows paper is a character wrongly written.** It comes of a hand that
  was careless or of a form that was not known, and the answer is wrong.

The test is made on a recalled character, once step 5 has judged its strokes. It reads
the ink of each stroke, the meetings of the reference, and one setting.

**The ink of a stroke** is the shape that 4.6 draws: a disc at each saved point, as wide
as the brush was there, and the band between neighbours.

- **It is worked out from the trace and nothing else.** The scorer finds the widths by
  the rule of 4.6 from the stroke's points as they were saved, before step 1 cleans
  them, with their times and their forces; from the device's size; and from the trace's
  `brush` (2.1). It takes no value of the brush from its parameters or from a
  preference, so a trace scored again later gives the same answer whatever the settings
  have become.
- **Between two saved points** the centre line is straight, and the width runs evenly
  from the one point's to the other's. A stroke's round ends are the discs at its first
  and last points, and count like the rest.
- **Without force** the rule gives a width all the same, from the share `brush_no_force`
  (4.6), and that is the ink that was on the screen. A trace with no force, a mouse's
  among them, is read so.
- **The screen's floor is left out.** Nothing was drawn narrower than one point of the
  screen (4.6), and the stage's size on the screen is no part of a trace. The scorer
  takes the width as the rule gives it. On a stage 750 points wide a point is 0.17 mm of
  the pad, so the floor touches a hair alone, and by 0.02 mm.

**The meetings** are the reference's. File 01 lists, for each character and part, the
places where one stroke ends on another (its `meeting` table), and the scorer reads them
with `meetings`. A meeting names a stroke `a` with one of its ends, `start` or `end`,
and a stroke `b` with the place on it where that end lies: its `start`, its `end` or its
`side`. A crossing, where neither stroke ends, is no meeting, and nothing is asked of
it.

**A meeting is asked** where each of its two reference strokes has one written stroke
matched to it and to no other (step 3), and that written stroke was accepted and is not
reversed (step 5).

- A stroke that is missing, joined, broken, refused or reversed has an error of its
  own. Where its ends lie is not held against it as well.
- An extra stroke and a stray mark are matched to no reference stroke, and stand in no
  meeting.
- A stroke out of order is asked like any other, since its ink lies where it lies.
- Where a character is not scored stroke by stroke (step 2), no meeting is asked.

**Whether the two strokes meet** is read from the ink near the meeting.

- **The end piece** of a written stroke, at one of its ends, is the ink of its saved
  points from that end as far as the first point at which half of the stroke's length on
  the pad has been passed, that point included. A stroke too short to have a direction
  (step 5) is its own end piece whole, at either end. A stroke that step 1 joined from
  two contacts has the ink of both, and its length runs through the two in order.
- **What is held against what.** The end piece of `a`, at the end that the meeting
  names, is held against the end piece of `b` at the end named for it, or against all
  the ink of `b` where the meeting lies on its side.
- **The paper between them** is found in one fixed way, so that a result repeats. From
  each saved point of either piece, take the nearest point of the other piece's centre
  line, the one first along it where two are as near, and the distance between the two
  points less the half widths at them. Where the two centre lines cross, take the
  crossing as well, where the distance is nothing. The paper is the least of these, in
  millimetres of the pad, and is less than nothing where the ink overlaps.
- **Where the paper is `meet_slack` or less, the strokes meet.** A gap too small to be
  seen is no gap. That is the owner's decision, and the owner sets the value by eye
  (4.11). Where the paper is more, the meeting is open.

Half of the stroke is held, and not its last point alone, because a stroke that runs on
through the one it should end on has met it, and its last point then stands clear on the
far side. Half is held, and not the whole, because a stroke that crosses the other far
from the meeting has not closed it.

**An open meeting is an error of its own kind, `apart`** (2.2), and the character is
wrong (step 9). The grade of step 8 is worked out as it would be without it: like
order, direction and count, a meeting is judged apart from the grade, and strictly.
Every meeting that was asked is in the result with its paper, open or not (2.2), so that
`meet_slack` can be tried against saved answers.

**Four corners, at the starting values.** Take the last corner of 口, where the end of
the third stroke lies on the end of the second. Let the second stroke end at the corner,
and the third stop with its last point 1.2 mm from the second's centre line. Both are
drawn at 90 mm a second, with their points 0.72 mm and 8 ms apart, and with a force of 57
in the reader's unit along their bodies.

- **The force held to the lift.** The share of force is 0.475, and `g` is 0.475 to the
  power 0.7, times 1 − 0.4 × 90 / 250, which is 0.51. The ink is 0.15 + 3.65 × 0.51 =
  2.0 mm wide to the last point. The paper is 1.2 − 1.0 − 1.0 = −0.8 mm: the ink
  overlaps, and the strokes meet.
- **The same ink, 3.5 mm away.** The paper is 3.5 − 2.0 = 1.5 mm. The meeting is open,
  and the character is wrong.
- **1.2 mm again, with the force falling before each lift as a hand's does.** Over its
  last nine points each stroke's force goes to 1.03, 0.97, 0.85, 0.69, 0.51, 0.29, 0.15,
  0.04 and 0 of what it was along the body, which is the course of the owner's strokes
  in hands-on test 1 at the median. With thin ends the width follows it down: the last
  point of each stroke is 0.43 mm wide, the one before it 0.64 mm. The least paper is
  between the two last points, 1.2 − 0.215 − 0.215 = 0.77 mm, and the meeting is open.
  With full ends the last point is 1.53 mm wide, the paper is −0.33 mm, and the strokes
  meet.
- **1.2 mm again, written so lightly that both ends are a hair**, 0.15 mm wide. The
  paper is 1.2 − 0.15 = 1.05 mm, and the meeting is open.

The centre lines are the same in the first, third and fourth corners, and each verdict is
what the learner saw. So where two strokes both end at a corner, as here, their ink meets
only where the ends come close: at the starting values, within about 0.6 mm of each other
with thin ends, and within about 1.7 mm with full ends. A tapered end that meets the body
of another stroke, or its start, which no falling force tapers since a stroke's first
point takes the share of its second (4.6), meets it with thin ends while its last point
is within about 1.4 to 1.5 mm of that stroke's centre line. The ends of strokes are
therefore where careful writing is likeliest to show paper. Hands-on test 5 counts how
often, with thin ends and with full, and looks first at the corners where two strokes
both end (section 7). The owner has decided that the test above stands as it is until
hands-on test 5 has counted, with no allowance for thin ends, and that an end which
should lie on another stroke's side is held as strictly as a corner: 人 written with its
two strokes apart is wrongly written.

**The ink is asked nothing else.** It joins no two contacts into one stroke (step 3).
The reading against lookalikes compares centre lines, in step 7 and in the distinctness
of step 8. Where a lookalike differs from the target by a gap alone, as 己, 已 and 巳
differ from one another, the ink of one can look like another under a heavy brush.
Whether step 7 should ask the ink in such a pair is left to unit `F.5`, which holds the
case.

**Same input, same result.** The scorer must give identical output on any machine. Rust
documents its trigonometric functions as varying in precision between platforms, so the
scorer avoids them: directions are compared through products of coordinates, angle limits
are stored as cosines, and assignment costs are whole numbers (step 3). What comes before
the rounding uses only addition, subtraction, multiplication, division and square roots
on 64-bit numbers, each done as its own step and never fused with another. Those give
the same bits on every machine. The width of the ink needs a power and an exponential
(4.6), which Rust documents as varying in the same way. The scorer therefore works both
out itself from those five operations, in a fixed number of steps, and calls the
platform's for neither. The web view may call its own when it draws: the two widths then
differ by far less than a screen can show, and the scorer's alone decides. Each result
records the scorer version, the parameter version and the content version of the
reference.

### 4.9 Signals and timing

The pad produces the signals of file 00 section 5.6 for a handwritten answer.

| Signal | Definition for handwriting |
|---|---|
| `first_action_ms` | From the start of the prompt to the first contact. The pad does not see the prompt: the holder gives its time to `pad_finish`, and the trace keeps the figure (2.1). |
| `active_ms` | For one character, from the first contact to the last lift, less any interruptions. For a word, the sum of its characters' working times; the gaps between characters are not working time. |
| `pauses` | A gap longer than `pause_ms` between one stroke's lift and the next contact, or a stall inside a stroke: slower than `stall_speed` for longer than `stall_ms`. The pad sends no point while the finger is still, so a stall is read from two neighbouring points, by the time between them and the distance between them, and not from a run of slow points. Count and total length. |
| `undos` | Strokes removed with the remove key. One per stroke. |
| `restarts` | Uses of clear while at least one stroke was on the pad. |
| `interruptions` | Times write mode ended and resumed during the answer, or the key card was opened. Count and total length. |
| `device` | The trace's `device.kind`: `trackpad` or `mouse`. |

`changes` and `retakes` do not apply to handwriting. `replays`, `prompt_ms` and `total_ms`
come from the lesson engine.

**An interrupted answer** keeps its strokes and is scored as usual. Its timing is not
trusted: the learner model takes its correctness and draws no fluency observation from it
(file 02).

**Timing each character of a word.** Thinking time for the first character runs from the
end of the prompt to its first contact: the trace's `first_action_ms` less its
`prompt_ms`, and never less than nothing. The scorer therefore needs no clock but the
trace's own. For a later character it runs from the moment the previous character was
marked done. Working time runs from a character's first contact to its last lift. Both are
in `detail`, and they are the `signals` of the character's attempt part, as `{
thinking_ms, working_ms }`, so each character can count as an answer of its own.

**Looking a character over.** The time between a character's last lift and its being
marked done is looking it over. Up to `lookover_max_ms` of it is neither thinking nor
working. Anything beyond that is no longer a look at what was written. It is thinking
about what comes next, and it is added to the thinking time of the next character. After
the last character of an answer, or the only one, nothing comes next and nothing is
added.

- Without this rule a learner could write 你, stop for 45 seconds to recall 好 before
  tapping Shift, then tap and write 好 at once. The 45 seconds would be counted nowhere,
  and the word would look fluent.
- With it: 你's last lift; 45,000 ms; the tap; 600 ms; 好's first contact. Of 你's
  look-over, 1,000 ms is left out and 44,000 ms goes forward. 好's thinking time is
  600 + 44,000 = 44,600 ms. 你's own times are untouched.
- `detail` gives each character's `lookover_ms` as it was, before any of it was moved, so
  the sum can be checked. File 02 states the same rule for how a word is timed (its
  section 4.6).

### 4.10 What the learner sees after a recalled answer

No number is shown. The lesson engine moves the item's colour (file 07). The pad shows what
was wrong, by kind, on the learner's own ink:

| Kind | Shown |
|---|---|
| Correct | The ink stays as written. The reference character, drawn with the brush (4.6), fades in behind it and out again. Where a stroke lies off its place, the reference shows beside it, and that is how the grade is shown, with no number (file 07). A thin rim of the reference also shows round a stroke that was drawn thinner than an ordinary one, and a little of it where a lift tapers, wherever the stroke lies (4.6). |
| `order` or `direction` | Their own strokes replayed up to the first one out of place, which is marked. Then the right order, stroke by stroke. |
| `count` | A missing stroke appears faintly in its place. An extra stroke is marked. A join is marked at the point where the lift should have been. A broken stroke is marked at its lift, on the learner's own ink: the place that its entry's `at` gives (2.2). The ink there may show no gap, and the mark says where a stroke that should be written in one contact was lifted. The owner's decision. |
| `apart` | Each open meeting is marked on the learner's own ink, at the paper between the two strokes that should have met there: the place that the meeting's `at` gives (2.2), so that the mark stands where the scorer found the gap and nothing is worked out again to draw it. |
| `shape` | The weak strokes are picked out, with the reference stroke laid over each at its true length, which is what shows a stroke that was too short or too long. Where every stroke was accepted and the character still fell under the pass mark, the strokes with the lowest shape scores are the ones picked out. Where the whole character was too small to judge, no stroke is picked out: the character is shown at full size over the ink. |
| `misread` | The character it reads as, beside the one that was asked. |

When several kinds apply, the first in this order is shown: `misread`, `count`, `order` or
`direction`, `apart`, `shape`. Whatever the kind, the correction ends with the whole
character in grey under the ink, drawn as the character to trace is (4.6, and file 07).
Then the question allows its second and third tries, blank each time, and after a third
wrong try the pad switches to trace mode (file 00 section 5.3). What was wrong is drawn in
grey and what is right in blue: nothing on the pad is marked in red, which file 07 keeps
for the confidence scale. For a word of several characters, file 07 says in what order its
characters are brought back and corrected.

### 4.11 Settings and starting values

Thresholds borrowed from other tools were tuned for a pen or a finger on a screen with the
canvas in view. Here the finger lands unseen. Every value is a starting point until it has
been tested on real traces.

**The settings that hold the written form to the reference form are to be set on the
lenient side.** A character written with a brush may be more distorted than the printed
form and still be well written, and a form judged strictly would fail good writing. This
is the owner's decision.

- **Which settings.** Those of a stroke's shape and length: `shape_max`, `angle_first`,
  `angle_later`, `length_min` and `length_max`. Those of its place: `place_max` and
  `miss_cost`. And those of the grade: its weights, `legible_pass` and
  `part_place_weight`. The rule by which step 1 finds the turns of a written stroke,
  which step 5 counts, is held to the same side, but this file gives it no value: unit
  `03.6b` writes it, and hands-on test 5 sets what values it has.
- **No value is changed for it.** Each keeps its starting value until hands-on test 5
  has traces to set it on. What the decision fixes is the side to err on: wherever that
  test leaves a choice, the value is taken at which a character that the owner judges
  well written with the brush passes, even where its form departs from the printed
  reference.
- **What is not loosened.** The meetings are held strictly and not the form, so
  `meet_slack` is not one of these settings. Neither is `read_margin`, which tells one
  character from another. Nor are the rules of order, direction and count: each stroke of
  the character written once, in one contact, in its place in the order and in its
  direction. `place_max` and `miss_cost` decide only how far a stroke may stray from its
  place and its form and still be matched as the stroke meant (step 3). Set leniently,
  they match a stroke that is far off its place or its form where it would otherwise have
  been counted missing and extra. That is the form judged loosely: the rule of count is
  the same, and fewer distorted strokes fall under it. The owner has confirmed, for now,
  that a stroke far off its place or its form may be matched so: if hands-on test 5 or
  the first build's use shows carelessly written characters accepted, these two are made
  stricter.

| Setting | Start | Used in | Where it comes from |
|---|---|---|---|
| `shift_tap_max` | 800 ms | 4.5 | Own guess |
| The weight, `hi` | From 2.9 to 5.0 mm on the pad. It starts at 3.8 mm | 4.6 | The owner's choice in hands-on test 1, which tried the widths 2.9, 3.8 and 5.0 mm, and kept 3.8 mm eight times in nine. The range runs from the thinnest tried to the thickest. The strokes of the fourth sitting were drawn under several settings. Each reckoned as at a greatest width of 3.8 mm with thin ends, and with the force taken as full that stood when it was drawn (120 for three strokes in four, 320 for the rest), a stroke was 2.0 mm wide at its middle at the median, and from 0.9 to 2.9 mm between the 5th stroke in 100 and the 95th. That is not the width at the starting values alone |
| `brush_fall_ms` | 10 ms for thin ends and 80 ms for full ends. It starts at thin | 4.6 | The owner's choice in the same test: force thins the lift |
| `force_full` | From 120 to 320, in the force reader's unit. It starts at 120 | 4.1, 4.6 | The owner's choice in the same test, by eye, with the brush drawn: 120, 200 and 320 were tried, and 120 was kept seven times in nine. The range runs from the least tried to the greatest. Firm strokes are no measure of it (4.1) |
| `brush_hair` | 0.15 mm on the pad | 4.6 | The owner's decision in the same test: where the force falls to nothing, the width falls to nearly nothing |
| `brush_gamma`, `brush_thin` | 0.7, 0.4 | 4.6 | Hands-on test 1, as the owner approved the brush |
| `brush_fast`, `brush_speed_ms` | 250 mm/s, 30 ms | 4.6 | Hands-on test 1: the owner's writing moved at 90 mm/s at the median, and at 233 mm/s at the 95th point in 100 |
| `brush_rise_ms`, `brush_step_cap_ms`, `brush_no_force` | 10 ms, 50 ms, 0.6 | 4.6 | Hands-on test 1, as the owner approved the brush |
| `reference_share` | 0.38 | 4.6 | The owner's decision: the grey reference is about as wide as an ordinary stroke. At the starting weight the share gives 2.0 mm, which was the width of the owner's strokes at the middle, at the median, in hands-on test 1. The owner judges it by eye in the first build (section 7) |
| `force_match_max`, `force_stale_ms` | 8 mm, 25 ms | 4.1 | Own guess. They go together: at `brush_fast`, 250 mm/s, the finger travels 6.25 mm in 25 ms |
| `resample_n` | 32 | 4.8 | Surveyed tools use 22, 30 and 64 |
| `tap_length` | 1 mm | 4.8 | Own guess: above the drift of a finger that is not moving, and under the shortest dot of the smallest character still fitted, which is about 1.5 mm on this pad |
| `noise_length` | 1/32 | 4.8 | Inkstone. A share of the character, never of the pad: of the ink's larger span when its box is measured, and of the fitted frame when unmatched strokes are set aside |
| `lift_gap_ms`, `lift_gap_dist`, `lift_gap_angle` | 120 ms, 2.5 mm, 30° | 4.8 | Research agent's guess; no published source. The distance is on the pad, as `tap_length` is |
| `meet_slack` | 0.2 mm on the pad | 4.8 | The owner's decision: a gap too small to be seen is no gap. The value is a guess until the owner sets it by eye in hands-on test 5. On the stage of hands-on test 1, which was 1,084 points wide, 0.2 mm of the pad is 1.7 points of the screen |
| `place_max` | 0.35 | 4.8 | Own guess, looser than Hanzi Writer's 0.24 |
| `frame_min_extent` | 0.2 | 4.7, 4.8 | Own guess. Measured on the ink's larger span. It must stay under half the larger span of the smallest reference character, so that half-size writing is always fitted. Check 6 tests this against the data. |
| `side_min` | 0.15 | 4.7 | Own guess: under this, two strokes lie over each other and neither is to one side |
| `cost_scale` | 10,000 for one box width | 4.8 | Design: a ten-thousandth of the box is far finer than a finger |
| `cost_weights` | 1, 0.5, 0.5 | 4.8 | Own guess: the average distance leads, and the other two tell apart strokes that lie close together |
| `miss_cost` | 3,000, which is 0.3 of a box width | 4.8 | Own guess. A written stroke is paired with a reference stroke only when their cost is under twice this, 0.6 of a box width. To be set on the traces of hands-on test 5 |
| `order_tiebreak` | 20 for each place apart in sequence | 4.8 | Own guess: far below any real difference between two strokes, so it decides only between pairings that are otherwise equal |
| `forbid_cost` | 1,000 times `miss_cost` | 4.8 | Design: far above any true cost, far below what a 64-bit number holds |
| `dot_length` | 0.12 | 4.8 | Own guess. It has to be longer than an ordinary dot, which is about 0.09 of the ink's span (three times `noise_length`), or a dot written the other way would fail on direction. The research agent's 0.06 was under that |
| `shape_max` | 0.4 | 4.8 | Hanzi Writer |
| `length_min`, `length_max` | 0.35, 4.5 | 4.8 | Hanzi Writer; Inkstone |
| `angle_first`, `angle_later` | 36°, 72° | 4.8 | Inkstone |
| `read_margin` | 0.15 | 4.8 | Own guess |
| Grade weights | 0.5, 0.3, 0.2 | 4.8 | Own guess |
| `legible_pass` | 0.6 | 4.8 | Own guess |
| `part_place_weight` | 0.3 | 4.8 | Own guess |
| `part_fault_max` | 0.3 | 4.8 | Own guess. It must stay under one half, so that a part written wrongly loses credit in file 02 and never gains it; at 0.3 it loses a little more than a part about which nothing was reported |
| `pause_ms`, `stall_speed`, `stall_ms` | 1000 ms, 2 mm/s, 400 ms | 4.9 | Own guess. In hands-on test 1 the owner's strokes held 138 gaps of over 12 ms between points, the longest 1.1 s, with 0.06 mm moved across them |
| `lookover_max_ms` | 1000 ms | 4.9 | Own guess, set equal to `pause_ms`: a look of a second is a look, and longer is thinking |
| `stale_touch_ms` | 2000 ms | 6 | Own guess. It is acted on only when the next contact begins, since a finger held still is silent: for 5.5 s in hands-on test 1 |
| `knock_slow_ms` | 50 ms | 4.1 | The guard of the harness of hands-on test 6, which is three frames of the display at 60 a second |

### 4.12 The shared example

- **Entering.** A question plays the clip of 你好. In a lesson the pad has been held since
  the loop began (file 07), so the cursor is already parked at the pad's centre, frozen
  and hidden. Had the learner paused, a tap of left Shift would bring them back.
- **Writing 你.** Eight contacts for its seven strokes, one of them undone below, the pen
  being whichever finger touched first. Each point goes into the trace in Rust and, as a
  copy, to the canvas, where the brush thickens as the finger presses and slows, and
  thins to a hair where it lifts. A thumb that
  brushes the pad's edge while the finger is down is noted as a stray touch and draws
  nothing.
- **An undo.** The fourth stroke goes wrong. The learner presses `Z`; the stroke disappears
  from the pad and stays in the trace with `removed_at` set. That is one undone stroke.
- **Done, twice.** A tap of Shift shrinks 你 to a mark in the right wing. The learner writes 好
  in six strokes and taps Shift again. `pad_finish` writes the trace and returns the signals.
- **Scoring 好.** The six strokes are cleaned, fitted over the reference and assigned. All
  six match in rising order and none is reversed, and where two of them should meet, as
  the first stroke of 子 ends where its second begins, their ink does. Suppose the three
  strokes of 女 are crisp and the three of 子 are cramped: their shapes are accepted, but 子
  sits too small. The grade is 0.74, above `legible_pass`. Parts: 女 scores 0.9, 子 scores
  0.4.
- **The result.** The attempt is about `word:你好:ni3hao3`, `write`, and is correct. Its
  score is the lower of the two characters' grades. Its parts are listed in a fixed
  order: `char:你`, marked `whole`, then 亻, its one tracked part, since a one-off piece
  gives none; `char:好`, marked `whole`, then 女 and 子. Each character has its own
  thinking and working time, and each part its score. The learner model takes it from
  there: a direct answer for each character, credit to 女, a small debit to 子.
- **Had the order been wrong.** If the learner had written 子 before 女, every stroke would
  still match its reference with a good shape. The matched indices would run 3, 4, 5, 0, 1,
  2. They fall, so 好 fails with `order`, and three of the six strokes are marked out of
  order. The very first stroke was written ahead of three that should have preceded it, so
  the replay stops there, and then the pad shows the order. Inside each part the numbers
  still rise, 3, 4, 5 and 0, 1, 2, so neither part's score is capped: the mistake is
  about 好, not about 女 or 子.
- **Had it read as something else.** Asked for 士 and writing 土, the strokes fit 土 better
  than 士 by more than `read_margin`. The answer fails as `misread`, `read_as` is `char:土`,
  and the two are shown side by side.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| AppKit touch events on a native layer above the web view | Documented, needs no permission, gives absolute positions and device size | Research pass: Apple's documentation; WebKit and Tauri source show the web view does not handle these events. One open-source demo combines them with a frozen, hidden cursor. Run in a Tauri window in hands-on test 1 (section 7). | The private multitouch framework behind a build switch; then mouse drag |
| A force reader on the private multitouch framework, through this project's own binding in Rust | The only known source of force below a click. Its interface is plain C, so no Swift or Objective-C is needed. | Read in source: TrackWeight and the library under it (both MIT) take one pressure value per finger from the framework's contact callback, with no click, and the functions they call are all listed in this machine's macOS 26.5 SDK. A published Rust crate binds the same record with the same layout. Run in hands-on test 1: the record's size and the place of its pressure held on this machine, and the value was steady during moving strokes (4.1). | Ink from speed alone |
| `objc2` 0.6 and `objc2-app-kit` 0.3 for AppKit access | Already dependencies of Tauri 2.13 | Research pass: crate metadata | None needed |
| Direct system calls for the cursor | Tauri's cursor-position call re-attaches the cursor | Research pass: Tauri's window source | None needed |
| A Tauri channel for live points | Tauri's documentation describes channels as built for ordered, fast delivery, and events as not | Research pass | Draw live ink in the native layer |
| Canvas ink in the web view, with an outline of this project's own: a disc at each point and the band between neighbours (4.6) | One drawing path, shared with the rest of the interface, and a line that passes through every point as it came | Hands-on test 1 drew the ink so, and the owner approved it. The manner of `perfect-freehand` (MIT), which the research pass had named, is not followed: that library's defaults streamline and smooth the path, which 4.6 forbids | Native layer for live ink |
| Exact assignment with `pathfinding`'s `kuhn_munkres_min` | Maintained; exact; takes whole-number costs, which suits a result that must repeat | Research pass: version 4.16, rows must not exceed columns | Write the algorithm in the crate |
| Line comparison written in the `ink` crate | The `geo` crate has the distance measures, but the scorer must avoid functions whose precision varies by platform | Research pass: Rust's own documentation | `geo` 0.33 with a pinned maths library |
| No handwriting recogniser | Comparing against a short list of lookalikes answers "what does it read as" with the scorer already built. macOS's on-device text recognition lists Chinese, but is untried on a single handwritten character. | Research pass | Add on-device recognition as a second opinion |

## 6. Failure cases

| Case | What happens |
|---|---|
| The capture layer cannot be created | The pad works by mouse drag, with a notice. Traces record the device. |
| Touches stop arriving, as one report describes after sleep | Sleep ends write mode. Re-entering it rebuilds the layer. |
| A touch never ends, as after a system gesture that takes the fingers and no focus (4.1) | A touch with no update for `stale_touch_ms` is ended when the next contact begins. It is delivered as `cancel`, and its stroke is marked `cut`. Silence alone ends nothing, because a finger held still sends nothing: in hands-on test 1 a live touch was silent for 5.5 s and then moved on. The pad also forgets every touch it holds each time write mode begins or ends, so that a finger still down then is not carried over. |
| The system cancels a touch | It is delivered as `cancel` and not as `up`. A stroke in hand ends there, marked `cut`. A choice is not made (file 07). |
| The app loses focus while writing, as when a system gesture takes it | Write mode ends, the cursor returns, strokes are kept, and the answer is marked interrupted. |
| A system gesture takes the fingers and leaves the focus | Write mode goes on, since the pad cannot see the gesture (4.1). A touch that the gesture left without an end is ended as the row "A touch never ends" has it. |
| The window is moved or resized while the pad is held | The cursor is parked again at the centre of the capture layer, still detached and hidden. Touches keep arriving (4.1). |
| The app crashes or is killed with the cursor hidden and detached | The guard restores it where it runs. Killed outright, the system shows the cursor and attaches it again, since both belong to the process: hands-on test 1 found it so on two kills (4.1). The app also attaches the cursor each time it starts. |
| A second finger or a palm touches the pad | Where it lands after the pen, or lands marked as resting, it is ignored and noted. A palm that lands first and is not so marked is the pen, and the finger after it is the one ignored (4.1). On the map, which asks for gestures, a second finger ends the pen's touch instead (4.1). |
| The system ends a touch and begins it again while the finger stays down | The pad makes one touch of the two: no stroke is broken and no choice is made by the end (4.1). |
| The force reader cannot start, or its first scans make no sense | It switches itself off for the session. Force is null and the ink follows speed. Nothing else changes, and the log says why. |
| The force reader's scan is stale, or no contact lies near the pen | That point's force is null, and the ink carries on from the stroke's last force. |
| A system update changes the private framework | The same as the reader failing to start. Capture does not depend on it, and the scorer reads the ink as it was drawn without force (4.8). |
| A touch arrives from a different device than the one the run began with | Ignored until the pad is given back. |
| The learner pauses in the middle of an answer and is away | The answer stays open while the lesson is paused. Back within file 07's `recap_after`, it is as it was, and carries the interruption. Back later, or on leaving the lesson, file 07 drops it: `pad_abort` saves whatever was written as an unfinished trace, and no attempt is recorded. A lesson left alone without a pause pauses itself after the same time (file 07), so the same holds for a learner who simply walks away. |
| Nothing the learner wrote matches any stroke of the character | The answer is wrong with a `count` error, a grade of 0 and no part scores. Nothing is read against lookalikes (4.8, step 2). |
| The trace file cannot be written | Nothing is recorded for the answer, as file 02 requires. The learner is told. |
| The reference for an expected character is missing | Return an unscored result synchronously, with the reason (3.2). The trace is kept. The learner's standing stays as it was. The developer can rescore it after restoring a suitable reference (file 02). |
| More or fewer characters are marked done than expected | Cannot happen: `pad_next` is refused on the last character and `pad_finish` before it (3.1). |
| The reference strokes are themselves wrong | A correct answer fails. File 01 checks the stroke data against two other sources to keep this rare; a learner's flag on the item brings it back to review. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| Touches reach a native layer above the web view in a Tauri window while the cursor is parked, frozen and hidden, and still do after sleep and after switching apps | Hands-on test 1 found it so. Touches arrived before and after a switch of apps, and through ten minutes of a loop with every prompt answered; the cursor did not move while held and was not seen. After a sleep the pad was taken again and touches arrived. One unbroken sleep of a minute, standby and a closed lid were not tried | The private framework, or mouse drag |
| The trackpad delivers points fast enough to keep small hooks, and at a steady rate | Hands-on test 1 found it so: points came 8.2 ms apart at the median and no more than 8.7 ms at the 95th in 100, about 122 a second, on both paths. The hooks drawn, at 34 to 138 mm/s, kept 4 to 13 points in their last 4 mm; faster hooks were not tried. The start of a touch is the exception (4.1) | Lower `resample_n`; lighter smoothing |
| The pad-level pressure value is absent below a click | Hands-on test 1 found it so: none of 4,334 moving samples below a click carried a pressure, and no event of the pad's unpressed stage carried a value | Not needed |
| The private framework reports a steady, usable pressure while a finger moves lightly, not only while it rests | Hands-on test 1 found it so: 998 moving samples in 1,000 carried a pressure, light, normal and firm strokes read 16, 139 and 715 at the median, and the value followed speed little (4.1) | Ink from speed alone, which is still what is drawn where the reader is off |
| The force reader's contacts can be matched to the documented path's touches by position | Hands-on test 1 found it so: 997 points in 1,000 found a contact, 0.4 mm away at the median and 1.3 mm at the 95th point in 100, and every stroke was seen by both paths | Match by the scan's time of receipt as well; or take position from the reader too |
| A resting palm does not change the pressure reported for the writing finger | Hands-on test 1 found it so for a light heel at the pad's right rim: the finger read 47 at the median with the heel down and 49 with it free. The manner of the hand moved the reading more than the heel did. A heavier palm, and a heel wholly on the glass, were not tried | Ignore force while a second contact is down |
| The reader's checks on its first scans catch a changed record layout | Feed it records of a wrong size in a test | Tie the reader to system versions it has been run on |
| Reading the private framework while a character is being written does not disturb system gestures or other apps | Use over a week | Leave the reader out |
| The cursor comes back after the app is killed: visible, and moving with the trackpad. Hiding and detaching both end with the process (4.1). | Hands-on test 1 found it so: the app was killed outright in write mode, once in a step that chooses and once in the middle of a character, and each time the cursor was seen and moved with no help from a watcher | A small watchdog process, which shows the cursor and attaches it when the app's process ends. Not needed on this system |
| Parking the cursor again when the window moves keeps touches arriving, with no flash of the cursor | Hands-on test 1 found it so, with the pad held, for a move and a change of size from the keyboard and for going to and from full screen, three times each: every touch asked for arrived, the cursor was parked again within 36 ms, and it was not seen. A change of screen was not tried | Give the pad back when the window moves, and take it again at the next touch on the stage |
| Where gestures are asked for, the system's scroll and magnify events still reach the layer while the cursor is parked, frozen and hidden | Hands-on test 1 found it so: each of five slides sent 55 to 76 scroll events and coasted on after the lift, and each of five pinches sent 14 to 18 magnify events | The layer works both out from the two touches it sees, and sends the same `scroll` and `magnify` events. Not needed |
| On the map, a press of the trackpad is told from a light tap by what the trackpad reports: the click of a press comes while the touch is down and with a pressure event stamped within that touch, at or before the click's down, and the click made of a tap has neither (4.1) | Hands-on test 6 found it so on this machine's trackpad, in its last sitting, with tap-to-click on: each of 112 presses had a pressure event stamped 3 to 16 ms before its click's down, and none of 8 light taps had one. Each tap's click came 5 to 17 ms after its lift. Of the 112 pressure events, 52 were received after the click they came before, which is why the layer goes by the events' own times. These figures count every click of the sitting. The test's result for choosing by a click (`harness/F.6/s021.json`) counts the clicks of the test's parts alone: 110 presses, 59 with the event received before the click and 51 with it received after, and the same 8 taps. The test read the events in a harness of its own, and the layer's `press` is tried when it is built (section 8, step 2) | Not needed on this trackpad. The README's list for the build has the default for one that reports no pressure |
| One-finger writing rarely triggers a system gesture | Count interruptions over a week of use | Suggest turning the gestures off in System Settings |
| The grey reference drawn with the brush, at the learner's weight and at the share `reference_share`, which makes it about as wide as an ordinary stroke (4.6), reads well under the ink: as a guide to trace, and as the grade behind a right answer, where the rim of grey round a stroke pressed lightly must not be taken for a stroke off its place | The owner's eye in the first build that draws it, with strokes pressed lightly and firmly at the least weight, the starting one and the greatest | Move `reference_share`; or go back to the printed outline |
| Ink through a channel to a canvas keeps up with the finger | Hands-on test 1 found it so: the owner saw no lag, with a plain line and with the brush drawn. Section 4.6 has the figures | Live ink in the native layer |
| A tap of Shift is reported cleanly to the web view | Hands-on test 1 found it so: 62 taps of 62 were reported, held from 43 to 148 ms. It holds while the web view has the keyboard, which the pad sees to after full screen (4.1) | Detect keys in the native layer |
| The keys that act on the pad, which the web view reads (4.5), do not sound the system alert, and are read by position on any keyboard layout | Hands-on test 1 found it so: under the usual layout, a French one and a pinyin input source, 105 presses of 105 were read at the same position, and no alert sounded | Detect keys in the native layer |
| Thresholds made for a visible canvas work for a finger that lands unseen | Score a labelled set of the learner's own traces | Refit the thresholds; all are settings |
| The lift-merge values tell an accidental lift from two strokes | The same labelled set | Tune, or drop merging |
| The ink worked out from a trace is the ink that was on the screen, and careful writing closes the meetings that the reference has, so that no character the owner judges well written fails with `apart` (4.8) | The same labelled set, with the cases of unit `F.5`: boxes whose corners the ink closes and boxes whose corners show paper, at the least weight, the starting one and the greatest, with thin ends and with full; `meet_slack` set by the owner's eye; and, for the meetings of two ends and for those on a side, how often the owner's careful writing shows paper, first at the corners where two strokes both end, since each end tapers (4.8) | Take out the meetings that good writing leaves open: each by a `drop` line in file 01's `meetings.tsv`, or a kind as a whole by a change of the rule that lists the meetings (file 01 section 4.3), which the owner is told of; raise `meet_slack`; or hold an open meeting against the grade and not against the answer, which is the owner's to say |
| A short mark that matches nothing is a stray, and one that matches a dot is a dot | The same labelled set, with the learner's real stray marks | Tune `noise_length`; require a stray to lie outside the character |
| The order tie-break stops false order errors on parallel strokes (三) without hiding real ones | Synthetic and real traces of such characters | Tune; compare timing as a second signal |
| The frame fit survives a missing or badly misplaced stroke | Synthetic traces with one stroke removed or moved | Fit the frame without the worst-fitting stroke |
| Judging only the side of a stroke, before the frame has a scale, refuses misplaced strokes without refusing small writing | Guided traces of the learner's own, at full size, at half size and in a corner | Judge no position at all until the frame is scaled |
| A character whose strokes are each accepted is readable however they sit, short of `place_max`, so that placement need never fail one | The labelled set: characters that passed only because of the grade's floor, read by eye beside their references | Drop the floor and let the weighted sum decide, or lower `place_max` |
| A look of up to a second after the last stroke is checking, and a longer one is recalling what comes next | The gaps before "done" in the traces of hands-on test 5, for characters inside words | Move `lookover_max_ms` |
| Comparing against lookalikes is enough to say what a character reads as | Real misreadings as they occur | Add on-device text recognition |
| The handwriting grade agrees with a reader's sense of "readable" | A Mandarin reader rates a sample of traces | Refit the weights |
| Requiring the right stroke order does not make early failure discouragingly common | Share of first tries failed on order alone, on real use | Make a wrong order a milder fault. That changes one rule in the scorer's grading, and file 02 treats the answer either way. |
| A character written with care by a finger on the trackpad is refused no more than `slip_max` of the time, which file 07 sets at one character in twenty | Hands-on test 5: characters the learner knows well, each written ten times with care. The share of those writings refused, by kind of error. | Loosen the shape thresholds. If that lets wrong characters through, file 07 names a change to how a miss on one stroke's shape is graded. |

## 8. Build steps and acceptance checks

Steps 1 and 2 are built at step 3 of the overview's build order, ahead of the rest of this
module, because file 07 chooses by touch from its first lesson. So is `ink_reference`,
from which file 07 draws a character stroke by stroke, and which only reads file 01's
data. The rest follow at step 4.

1. **Capture layer.** Touch positions are logged with the cursor parked, frozen and
   hidden. Giving the pad back, as a pause on Escape does, restores the cursor, and so do
   switching apps and sleep. Clicking while writing presses nothing. Killing the app
   outright in write mode leaves a cursor that is visible and moves. With the window moved
   and resized from the keyboard, and taken to full screen and back, while the pad is
   held, touches still arrive and the cursor stays hidden, and a key pressed after the
   return from full screen reaches the web view. The app attaches the cursor
   once at every start: started with the cursor left detached, by a test hook, it moves
   again. `pad_knock` gives one knock and returns `on` true while the pad is held, and
   gives none and returns `on` true while it is not. The rule that switches the
   knock off is tried as a function of two things given to it, how long a call took and
   whether it was the first since the program started: a first call leaves the knock on
   however long it took, a later call of more than `knock_slow_ms` switches it off, and
   one of exactly `knock_slow_ms` does not. Once it is off, every call gives no knock and
   returns `on` false, until the program is next started. Writing an answer and running a
   lesson ask for no knock.
2. **Pen and strays.** With a palm set down after the finger, or marked as resting, one
   finger still draws one stroke per contact, and the palm appears only as stray touches.
   A touch that is ended and begun again at the same place 17 ms later gives one touch:
   one stroke, and inside the core one `down` and one `up`. A touch the system cancels
   arrives as `cancel` and never as `up`, on the channel and inside the core, and a stroke
   it ends is marked `cut`. So does a touch that never ends: with no update for
   `stale_touch_ms`, it is ended as `cancel` when the next contact begins. With `gestures`
   true, a second finger put down beside the pen sends `cancel` and no `stray_touch`, two
   fingers sliding send `scroll` events and no `down`, and a pinch sends `magnify` events.
   A second finger that begins as resting and then stops resting sends the same `cancel`,
   and no `up` follows for the pen.
   With `gestures` true, a click whose down falls within the pen's touch, with a pressure
   event stamped within that touch and at or before the click's down, sends one `press`
   whose `at` is the time of the click's down, and it sends the same where that pressure
   event is delivered after the click. A click within the pen's touch that has no such
   event sends none, though an earlier touch had a pressure event. A click that follows a
   lift, as the system makes of a tap, sends none, and neither does a click made with two
   fingers down.
   With `gestures` false none of the four is sent: no `cancel` for a second finger, no
   `scroll`, no `magnify` and no `press`.
3. **Trace buffer and file.** A removed stroke stays in the file with `removed_at` set.
   The file exists before `pad_finish` returns. Reading a file back gives the same points.
   The file's `brush` holds the profile's three preferences as they stood at `pad_begin`
   and the brush's other values as 4.11 has them.
   The axes are correct for a pad that is not square: a circle drawn on the trackpad is a
   circle after conversion to millimetres. The file holds `prompt_ms` as `pad_finish` was
   given it, and `first_action_ms` as counted from the prompt's time that `pad_finish` was
   given, and `ink_score`, handed the file and the characters and nothing else, returns
   the first character's thinking time as the one less the other. A touch that began
   before `pad_begin` adds no stroke. A trace made with a mouse records the size the stage
   was laid out for, and a click that does not move is a tap.
4. **Keys.** A tap of either Shift marks done. Shift with Delete clears and does not mark
   done. A long hold of Shift does nothing. `Z` and Delete both remove a stroke. The `` ` ``
   key opens the key card and records an interruption. Neither the capture layer nor the
   `trackpad` crate reads a key: each comes through the web view to whoever holds the
   pad. Escape, so delivered, has the holder call `pad_leave`, which restores the cursor.
   No key pressed on the pad makes the system's alert sound.
5. **Ink.** At fixed force, a slow stroke is wider than a fast one. At fixed speed, a strong
   stroke is wider than a weak one. With no force reported, width varies with speed alone.
   - At the least weight, the starting one and the greatest, a point at `force_full` and
     at rest is as wide as `hi`, and one with a force of 0 is as wide as `brush_hair`.
   - The sample stroke of the settings, drawn at the starting values, is within 0.3 mm
     of `hi` at its widest, and under a millimetre wide at its first point and at its
     last. With full ends its last point is wider than with thin.
   - Where the force falls before a lift, the stroke's last point is narrower than its
     body with thin ends, and with full ends it is wider than with thin.
   - A stroke's first point is drawn at its second point's share of force. A stroke of
     one point that has not ended is a dot as wide as `brush_hair`.
   - Between two points at one place, a gap of a second leaves the next width where a
     gap of `brush_step_cap_ms` leaves it. Between two points a millimetre apart it does
     not, since the speed is taken over the whole of the gap.
   - The drawn line passes through every point of the trace, and none is moved.
   - The grey reference of a character runs along its reference strokes' centre lines
     at one width from end to end: `brush_hair` plus the share `reference_share` to the
     power `brush_gamma` of what lies between `brush_hair` and `hi`, which is 2.0 mm at
     the starting weight. It changes with the weight, and with neither the ends nor the
     force taken as full.
   - The widths worked out twice from a trace and its own `brush` are the same,
     whatever the profile's preferences have become in between.
   - The web view's brush and the scorer's are one rule written twice (4.8). For one
     set of strokes with force, the width that the web view draws at a point and the
     width that the scorer works out there differ by under 0.01 mm at every point: at
     the starting values, at the least weight and the greatest, with full ends, and
     with the greatest force taken as full.
   - Changing any of the learner's three preferences changes nothing in a trace already
     written, and the trace scores as it did. A trace written under one `force_full`
     holds the same forces as one written under another, and differs from it in its
     `brush` alone.
6. **Scorer on synthetic traces**, made by sampling the reference centre lines.
   - Unchanged: correct, grade near 1.
   - Half size and moved to a corner: the same result, for a flat character (二), a
     narrow one (月) and one with a short dot (六) as well as a square one. No dot is lost
     as noise at half size.
   - For every tier-1 reference character, half its larger span is above
     `frame_min_extent`.
   - 一 at half size: correct. 一 at a third of its reference length: wrong. Its stroke
     has a `shape` score near 1, a `length` of `short` and is not accepted, and the
     character's `errors` hold `shape`. In a character of several strokes, one stroke at
     a third of its length in the fitted frame gives the same.
   - No answer is wrong with an empty list of errors.
   - The grade, given strokes at 0.65, a placement of 0.15 and a distinctness of 0.70,
     is 0.60 and not 0.51, and the character is correct. Given strokes at 0.52, perfect
     placement and a distinctness of 0.10 it is 0.58, and the character is wrong with
     `shape`.
   - The assignment table for W written and R reference strokes has W + R rows and
     columns, and its dummy-against-dummy cells are 0: a written stroke whose cost
     against its reference stroke lies between one `miss_cost` and two is matched, not
     reported as one extra and one missing. Every cost in the table is a whole number.
   - Ink that matches no reference stroke at all: wrong with `count`, a grade of 0, no
     part scores and no `read_as`. Ink of which only a dot matches is scored in the
     first frame, with no second pass.
   - A whole character written smaller than `frame_min_extent`: wrong with `shape`, a
     grade of 0 and no part scores, and not stretched to fit.
   - A stray mark shorter than `noise_length` that matches no stroke, placed inside the
     character and then outside it: listed as noise both times, and the answer is still
     correct. A short mark on 大 where 太 has its dot is noise, and 大 still reads as 大.
     A contact that did not move: a tap, not a stroke.
   - For every tier-1 reference character at the smallest size still fitted, its shortest
     stroke is longer than `tap_length`. Any that is not is listed.
   - Two strokes swapped in time: fails with `order` only; every shape score unchanged.
   - One stroke reversed: fails with `direction` only. A reversed dot passes.
   - Two strokes joined in one contact: fails with `count`.
   - One stroke of a four-stroke character written well and the other three left out:
     fails with `count`, and the shapes part of its grade is a quarter of that stroke's
     `shape` score.
   - One stroke split by a short gap in line: merged, and correct.
   - One stroke written in two contacts whose ends lie 0.6 mm apart, the second begun
     later than `lift_gap_ms` after the first: a broken stroke, and the character fails
     with `count`, with forces under which the ink of the two touches as with forces so
     light that paper shows between them. `broken` holds one entry, which names the two
     written strokes, with `at` at the last saved point of the first.
   - 口 with its second stroke written as a stroke across and then, a second later, a
     stroke down that begins where the first ended, so that their ink touches at the
     corner: the character fails with `count`, and no stroke is flagged `merged`.
   - 口 at the starting values, each stroke's points 0.72 mm and 8 ms apart with a
     force of 57, and its third stroke stopped with its last point 1.2 mm from the
     second stroke's centre line: the ink is 2.0 mm wide at both places, the meeting's
     `paper` is −0.8 mm to the nearest tenth, and the character is correct. With 3.5 mm
     in place of 1.2: `paper` is 1.5 mm, its `at` lies midway between the third stroke's
     last point and the second stroke's centre line, the meeting is open, and the
     character is wrong
     with `apart` and no other error, at the grade it has when scored with `meet_slack`
     set above 1.5 mm. With 1.2 mm again and every force 0: the ink is as wide as
     `brush_hair`, `paper` is 1.05 mm, and the meeting is open.
   - The same 口 at 1.2 mm, with the second stroke ending at the corner and each
     stroke's force falling over its last nine points as in the third of 4.8's four
     corners: with thin ends each last point is 0.43 mm wide, `paper` is 0.77 mm, and the
     meeting is open; with full ends `paper` is −0.33 mm, and the strokes meet.
   - The same 口 with the last point 2.1 mm from the centre line: `paper` is 0.1 mm, and
     the strokes meet. At 2.3 mm they do not.
   - The same 口 with no force in its trace: the ink is 2.3 mm wide, from
     `brush_no_force`, the strokes meet at 1.2 mm and are apart at 3.5 mm.
   - The third stroke of 口 run on 3 mm through the second: the strokes meet. 十, whose
     strokes cross and nowhere end on one another: no meeting is asked, and `meetings`
     is empty.
   - 口 with its third stroke left out, and 口 with its third stroke written backwards
     and stopped 3.5 mm short: `count` in the one and `direction` in the other, no
     meeting of the third stroke is asked, and `errors` holds no `apart`.
   - The second stroke of 人 begun with 1 mm of paper between its ink and the first
     stroke's: the entry of `meetings` for that meeting is open, and the character is
     wrong with `apart` and no other error, as 口 is with an open corner.
   - One stroke moved by a tenth of the box: correct, with a lower grade.
   - 土 written for 士: fails with `misread`, `read_as` 土.
7. **Repeatable.** The same trace scored twice gives byte-identical detail. Results are
   identical on two machines.
8. **Parts.** 好 with good 女 strokes and distorted 子 strokes gives a high score for one
   part and a low score for the other, and the character can still pass.
   - 好 written 子 first: the character fails with `order`, and neither part's score is
     capped. 好 with the strokes of 女 in the wrong order among themselves: the score of
     女 is at most `part_fault_max`, its `correct` is 0, and 子 keeps its score.
   - A part with a stroke missing counts that stroke as 0 and is capped as well. An extra
     stroke lowers no part.
   - 吗 with one corner of its 口 left open: the score of 口 is at most `part_fault_max`
     and its `correct` is 0, and 马 keeps its score. A character with an open meeting
     between a stroke of one part and a stroke of another fails with `apart`, and
     neither part's score is capped.
   - 朋 scored alone gives two parts that name 月, with `ord` 0 and 1. Inside 朋友 they
     follow the character itself, with `ord` 1 and 2. The parts of any answer are in the
     order of 2.2, and scoring the same trace twice gives them the same `ord`.
9. **Words.** 你好 gives one result for the word, two characters marked `whole`, each with
   its own thinking and working time. The signals `pad_finish` returns carry `device`,
   equal to the trace's `device.kind`.
   - The word's `score` is the lower of its two characters' grades.
   - With 45 seconds between 你's last lift and its "done", and 好 begun 600 ms after
     that, 好's thinking time is 44,600 ms, 你's `lookover_ms` is 45,000 and 你's own
     thinking and working times are what they were without the wait. The same wait
     before the last character's "done" changes no time. A look of under
     `lookover_max_ms` moves nothing.
10. **Modes.** In guided mode a stroke that belongs later is refused as out of order, and
    after two misses the stroke is drawn. A half-size 月 written in a corner is followed:
    the frame refits after its second stroke, and the third is accepted where it was
    written. A first stroke that is a dot places the frame and does not scale it. Before
    the frame is scaled, a second stroke written on the wrong side of the first is
    refused, one on the right side is accepted at any distance, and the second stroke of
    十 is not judged for position at all. In a character of two or more strokes, none is
    refused for its length before the frame is scaled. A one-stroke character is judged
    for length at the size it was written. In both modes a stroke that leaves more than
    `meet_slack` of paper before the stroke it should meet, and is otherwise as it should
    be, is accepted. Trace and guided steps are saved with the context `practice` and
    change nothing in the learner model.
11. **Interruptions.** Losing focus mid-answer pauses, keeps the strokes, and the finished
    answer carries the interruption. A touch made while a card is open (`pad_help`) adds
    no stroke. `pad_abort` writes what was written as an unfinished trace, and no attempt
    is stored. One `pad_enter` serves a run of several answers: `pad_leave` and a second
    `pad_enter` in the middle of an answer, as on a pause, lose no stroke. `pad_strokes`
    returns the strokes written so far and none that were removed. `pad_abort` called
    during a pause, as file 07 does when a pause has outlasted its `recap_after`, writes
    the unfinished trace, and the next `pad_begin` opens a clean one.
12. **Real traces.** After the hands-on test, a labelled set of the learner's own traces
    is scored. The share of good characters refused and bad ones accepted is reported, and
    the thresholds are set from it, those of the form on the lenient side (4.11). The same
    set gives the share of carefully written characters that were refused, by kind of
    error, which file 07 holds to `slip_max`.
13. **Force reader.** Built because hands-on test 1 found usable pressure from the private
    framework during moving strokes, and none on the documented path (section 7).
    - It runs while a trace is open and at no other time. With the pad held through a
      step that only chooses, it is not running. It is running again for the next written
      answer, and after sleep once writing resumes.
    - It opens the device the pen is on, and never the Touch Bar.
    - A harder stroke at the same speed draws wider ink, and the trace's points carry
      force with `force_source` set to `multitouch-private`.
    - With the reader switched off, or fed a record of the wrong size, write mode works as
      before and force is null. The ink is drawn from `brush_no_force`, and the scorer
      reads that ink.
    - A press harder than `force_full` is stored as the reader gave it and drawn as a
      press of `force_full` is.
    - A trace of a character that has no meeting, as 三 has none, gives the same result
      with its force values and without them: force reaches a score only through the ink
      at a meeting (4.8).

## 9. Carried forward

What this file handed to files 00, 01, 02, 04 and 07 is stated in those files, and is
not repeated here. What it hands to the hands-on tests is in section 7, test by test, and
in the README's list of feasibility tests, where tests 1 and 5 are this file's.
