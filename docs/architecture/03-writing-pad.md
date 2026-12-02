# 03 Writing pad

Shared names come from [00-contracts.md](00-contracts.md). Reference strokes come from
[01-knowledge-graph.md](01-knowledge-graph.md). What a handwritten answer means for memory
and confidence is decided in [02-learner-model.md](02-learner-model.md). This file defines
how the trackpad becomes a writing surface, what is recorded, and how a handwritten
character is judged.

Decisions taken for this module, after two research passes and one round of questions:

| Topic | Decision |
|---|---|
| Surface | The trackpad maps 1:1 onto a blank pad with no cursor. Finger contact is pen down, lifting is pen up. |
| One at a time | One character is written at a time, in the largest centred square. A word is written character after character on the same pad. |
| Entering and leaving | A click on the pad, or a tap of Shift, starts write mode. Escape leaves it and the cursor returns at once. In a lesson, file 07 starts it when a run begins and holds it to the end, since every choice there is made by touch. |
| Done | Either Shift key, tapped on its own, so the hand that is not writing can reach it whichever hand writes. Nothing ends a character automatically. |
| Other keys | Delete removes the last stroke. Shift with Delete clears. The `/` key is "don't know". A key card shows the keys as symbols, and as Mandarin once the learner knows the words. |
| Three modes | Trace, guided and recall. Only recall is an answer. |
| What is judged | Order, direction and stroke count strictly. The shape of each stroke firmly. Placement and proportion loosely. Size and position on the pad not at all, with two exceptions: ink too small to be a character is wrong, and a character of one stroke is compared at the size it was written (4.8). |
| Stroke order | One accepted order, the mainland standard. A right shape in the wrong order is a failed answer. |
| Handwriting grade | Every character also gets a grade for how close it is to an acceptable read. |
| Force | Never part of scoring. It shapes the ink only: brush width follows force and, inversely, speed. The documented path is expected to give no force below a click, so force is to come from a second, optional reader on the private multitouch framework, used for ink and nothing else (4.1). Agreed after reading an open-source tool that reads force this way. It is built if hands-on test 1 finds steady pressure there during moving strokes, and none on the documented path. |
| Capture | Apple's documented touch events, through a native layer over the web view. No special permissions. The private multitouch framework stays a switchable fallback for capture as a whole. |
| Stray gestures | Accepted. When one takes focus away the pad pauses and the answer is marked as interrupted. |

## 1. Purpose and boundaries

**Owns**

- The `trackpad` crate: reading absolute touches, controlling the cursor, and the Tauri
  plugin that exposes them.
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
  "device": { "kind": "trackpad", "source": "appkit-touch",
              "width_mm": 132.0, "height_mm": 82.0, "rate_hz": 90,
              "force_source": "none", "force_full": null },
  "box": { "x": 0.189, "y": 0.0, "w": 0.621, "h": 1.0 },
  "chars": [ { "done_at": 5230 }, { "done_at": 9871 } ],
  "strokes": [
    { "char": 0, "removed_at": null, "cut": false,
      "points": [[0.412, 0.233, 0, null], [0.415, 0.241, 11, null]] }
  ],
  "events": [ { "t": 3100, "kind": "undo" }, { "t": 6200, "kind": "pause" } ]
}
```

| Field | Meaning |
|---|---|
| `mode` | `recall`, `guided` or `trace`. |
| `device.kind` | `trackpad` or `mouse`. The attempt carries the same value as its `device` signal (file 00 section 5.6), so that file 02 can keep a pace for each without opening the trace. |
| `device.source` | `appkit-touch`, `multitouch-private` or `pointer`. |
| `device.width_mm`, `height_mm` | Physical size of the surface, read from the device. |
| `device.rate_hz` | Median rate at which points arrived during this attempt. |
| `device.force_source` | Where the force in the points came from: `none`, `appkit-pressure` (the documented pad-level value) or `multitouch-private` (the force reader of 4.1). |
| `device.force_full` | The raw reading that is stored as a force of 1. A point's raw reading is its force times this. Null when there is no force. |
| `box` | The writing square, in pad coordinates. |
| `chars` | One entry per character written, with the time it was marked done. |
| `strokes[].char` | Which character the stroke belongs to. |
| `strokes[].removed_at` | When the learner removed the stroke, or null. Removed strokes stay in the file. |
| `strokes[].cut` | True when the touch was cancelled by the system instead of lifted. |
| `strokes[].points` | `[x, y, t, force]` as in file 00: pad coordinates from 0 to 1, top-left origin, milliseconds since the attempt's first contact, and force as a share of `device.force_full`, or null. A hard press may pass 1. |
| `events` | Everything that happened besides strokes: `undo`, `clear`, `done`, `pause`, `resume`, `help_open`, `help_close`, `stray_touch`, `dont_know`, `abort`. |

Points are stored exactly as the device delivered them: no smoothing, no resampling, no
merging. The file is the record; all processing happens in the scorer and can be redone.
Force is the one exception. It may be matched in from a second reader (4.1), and it is
stored as the reading divided by `device.force_full`, without a cap.

### 2.2 The scorer's result

The scorer is `ink.hand`. Its output fills the attempt's `score`, `correct` and `detail`,
and one attempt part for each character of a word and each part of each character.

`detail`, to the outline in file 00 section 5.7:

| Level | Fields |
|---|---|
| Whole answer | `scorer`, `scorer_version`, `params_version`, and the `content_version` of the reference it was scored against. |
| Per character | `node`, `score` (the handwriting grade), `correct`, `errors` (kinds, below), `read_as`, `strokes_expected`, `strokes_written`, `thinking_ms`, `working_ms`, the fitted frame (scale and offset), and lists of `missing`, `extra`, `joined`, `broken` and `noise` strokes. |
| Per part | `path`, `node`, `score`. For a one-off piece `node` is its `piece:` name; it is scored and shown in feedback like any part, and produces no attempt part, since it has no node. |
| Per stroke | `written` (its index as written), `reference` (the stroke it matched), `order_ok`, `direction` (`forward`, `reversed`, `unclear`), `shape` (0 to 1), `accepted`, `offset` (how far it sits from its place), `pause_before_ms`, `merged` (it was joined from an accidental lift). |

Error kinds, kept apart so that the correction can address the right thing:

| Kind | Meaning |
|---|---|
| `order` | Strokes written in the wrong sequence. |
| `direction` | A stroke written backwards. |
| `count` | A stroke missing, extra, joined to another, or broken in two. |
| `shape` | A stroke, or the whole character, too far from its form. |
| `misread` | The character reads as a different one. |

### 2.3 Settings

All scorer thresholds and pad settings are named values in one table (section 4.11),
versioned as `params_version`. A result records the version it used.

## 3. Interfaces

### 3.1 Pad commands (UI to Rust)

The Rust side holds the trace while it is being written. The web view receives a copy of
each point for drawing only, so what is saved is what the device reported, not what survived
a round trip through the interface.

| Command | Does |
|---|---|
| `pad_begin(attempt_id, mode, characters)` | Opens an empty trace for an attempt and says how many characters it will hold. |
| `pad_stream(channel)` | Opens the channel on which live events arrive (below). |
| `pad_enter(rect)` | Starts write mode over the given rectangle of the window. Returns the kind and size of the device last used. The device itself is settled by the first touch that follows (4.2). |
| `pad_leave()` | Ends write mode. |
| `pad_undo()` / `pad_clear()` | Marks the last stroke, or every stroke of the current character, as removed. |
| `pad_next()` | Marks the current character done and starts the next. |
| `pad_finish()` | Marks the last character done, writes the trace file, and returns its path and the attempt's signals. |
| `pad_give_up()` | Records "don't know". Writes the trace file if anything was written. |
| `pad_abort()` | For leaving an answer. The pad writes whatever was written as an unfinished trace, under the name the attempt would have had and with an `abort` event at its end, and returns its path, or nothing where nothing was written. No attempt follows, so nothing in the record points at the file. |
| `pad_strokes()` | The strokes of the answer in hand, removed ones left out, for drawing them again after the web view reloads (file 07). |
| `pad_help(open)` | Records that a card was opened or closed over the pad: the key card, or one of file 07's. While one is open no touch is a stroke. |

Live events on the channel: `down`, `move` and `up` with a point; `stroke_checked` with a
verdict, in guided and trace modes; `released` with a reason (`focus`, `sleep`, `leave`,
`error`). `leave` means that whoever held the pad gave it back with `pad_leave`. On any
other reason file 07 pauses the lesson.

**The pad reads no key.** The keyboard stays with the web view (4.5), so Escape reaches
whoever holds the pad, and it is the holder that calls `pad_leave`. In a lesson that is
file 07, which first lets Escape close a card or clear what was typed, and pauses only
when neither applies.

**Touches inside the core.** While the pad is held, every touch is also delivered inside
the core to its holder: `down`, `move` and `up`, each with its point and its time on the
core's clock, whether or not a trace is open. File 07 reads its choices there (its section
4.3), so that what a touch chose does not depend on the web view. The channel of
`pad_stream` carries a copy of the same events for drawing.

### 3.2 Scoring commands

| Command | Returns |
|---|---|
| `ink_score(capture_path, expected)` | Score, correctness, detail and attempt parts for a saved trace. `expected` is the list of characters asked for. |
| `ink_reference(char)` | The reference strokes prepared for drawing an outline and animating stroke order. |

Inside the `ink` crate the same work is three pure functions: `prepare(reference)`,
`score(trace, references, params)` and `check_stroke(stroke, references, state, params)`.
None of them reads a clock, a file or a setting other than what is passed in. Rescoring an
old attempt is a call to `score` with newer parameters.

### 3.3 What this module calls

The `graph` crate (file 01): `strokes`, `parts`, `pieces`, `lookalikes`. Nothing in the learner model.
The lesson engine carries a result from `ink_score` to `learner_record_attempt`.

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
physical size. The research pass found that neither WebKit's view nor Tauri's wrapper
handles these events, so they are not consumed before the layer sees them. That has been
read in source, not run.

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

**Clicks.** A physical click or tap-to-click still lands where the cursor is parked. The
capture layer takes every mouse, scroll and gesture event and does nothing with it, so no
button in the interface can be pressed by accident while writing. The layer also sets a
plain pressure behaviour, which stops a hard press from opening Look Up.

**Which touch is the pen.** The first touch that begins while no pen is down, and is not
resting, is the pen. It stays the pen until it lifts. Any other touch during that time is
ignored and noted as a `stray_touch`. A resting palm is therefore harmless, and two fingers
can never both draw.

**Coordinates and time.** AppKit's position has its origin at the lower left; the pad flips
`y` to match file 00. The device size arrives in points and is converted to millimetres.
Time is the event's own timestamp, re-based to the attempt's first contact.

**Force on the documented path.** It reports no force per finger. It reports one pressure
value for the whole pad, and that value is expected to exist only once the pad has been
pressed down to a click. A finger writing lightly, with no click, is therefore expected to
give no force at all. The pad reads pressure only from the events that carry it and
records `force` as null otherwise. If the hands-on test finds pressure below the click
after all, it is used.

**The force reader.** Real force while writing lightly is available from the private
multitouch framework. An open-source weighing tool, TrackWeight, reads it there, and its
source and the library under it were read for this design. For every scan of the pad the
framework hands over one record per finger in contact, with a position from 0 to 1, a
timestamp and a pressure value, whether or not the pad is clicked. So a second reader is
planned beside the documented path:

- **It is used for ink and nothing else.** Positions, the choice of the pen, the cursor
  and everything that is scored stay on the documented path. No scorer reads force.
- **Matching.** For each point from the documented path, the reader's newest scan is
  searched for the contact nearest in position. Both paths measure from 0 to 1 from the
  lower left. With one finger writing there is one candidate. If the nearest contact is
  farther than `force_match_max`, or the scan is older than `force_stale_ms`, the point's
  force is null. The two limits go together: at the fastest stroke the brush allows for,
  a scan of that age is still within that distance of the pen.
- **Scale.** The raw value is divided by `force_full`. The trace stores the result as it
  is, so a press harder than `force_full` is stored above 1 and nothing is lost; the brush
  caps it at 1 when it draws. The tool's author takes the raw value to be grams, with less
  than full confidence, and reports nothing on its range in writing. `force_full` is
  therefore set in the hands-on test, from the learner's own firm strokes.
- **It runs only in write mode.** The framework delivers touches whichever app is in
  front. The reader is started on entering write mode and stopped on leaving it. Sleep
  ends write mode, so the reader stops with it and is started afresh when write mode is
  next entered.
- **It reads the device the pen is on.** It takes the device whose size matches the one
  the documented path reports for the pen's touch, whether that is the built-in trackpad
  or an external one. With no match it stays off. The first device in the framework's
  list is not trusted: on a laptop with a Touch Bar, as this one is, the Touch Bar has
  been reported to come first.
- **It guards itself.** The binding is this project's own: about a dozen C declarations
  and one record of 96 bytes, with pressure at byte 52. Nothing in the framework says when
  that layout changes, and neither library read handles a change. So the reader checks its
  first scans: positions between 0 and 1, time moving forward, pressure not negative. If
  they fail, or a function is missing, it switches itself off for the session. Its
  callback is declared as returning a number and returns zero. One unconfirmed report says
  that a callback returning nothing stops the system's own swipes on a later system beta,
  and returning zero costs nothing.
- **Without it nothing breaks.** Force is null, and the ink follows speed alone (4.6).

The reader needs the app to run outside the system's sandbox, which it does. It asks for no
permission that the tools read were seen to request.

What no source shows is the pressure value while a finger moves. The weighing tool tells
its user to keep the finger still. Whether a light, moving stroke gives a steady, usable
value is the first thing hands-on test 1 measures.

**Leaving write mode.** Write mode ends when the app or window loses focus, when
the machine sleeps, when whoever took the pad gives it back (4.4), or when anything fails. In every case the
cursor is restored first. A guard restores it if the pad's code fails. A hidden cursor
belongs to the process that hid it, so it is expected to come back by itself when the app
exits or crashes; nothing done at the next start-up could restore it.

**System gestures.** macOS gives an app no documented way to switch off system gestures.
One finger writing does not trigger them. An accidental second finger can. The pad asks for
no extra permission to prevent this. If a gesture takes focus away, write mode ends, the
strokes so far are kept, and the answer is marked as interrupted (4.9).

### 4.2 Other devices and the fallbacks

| Situation | What happens |
|---|---|
| External trackpad | Same path. The pad takes its shape from the device the first touch came from after `pad_enter`, and ignores touches from any other device until the pad is given back. Where that device is not the size the stage was laid out for, file 07 lays the stage out again, and that first touch counts for nothing. |
| The documented path proves unreliable in the hands-on test | The private multitouch framework takes over capture as a whole, behind a build switch, through the same binding the force reader uses (4.1). It is undocumented, can break with a system update, captures touches whichever app is in front, and cannot be sandboxed. The pad would check that the app is in front before using any touch. |
| No trackpad, or the capture layer cannot be created | Press and drag with a mouse inside the pad, cursor visible. The trace records `mouse` and `pointer`. |

Windows and Linux both expose absolute touchpad positions at a lower level. They are out of
scope and noted only so that the trace format does not assume AppKit.

Handwriting speed depends on the device, so the learner model keeps a separate fluent pace
for each kind of device (file 02).

### 4.3 The pad and the square

- The pad on screen has the proportions of the trackpad, read from the device. On this
  laptop that is about 132 by 82 mm.
- The writing square is the largest centred square, about 82 mm a side here. Two faint lines
  mark its sides. Nothing else is drawn in the square during recall: no grid, no outline,
  no cursor, no stroke count. The margins beside it are the wings of file 07's stage: the
  left one holds the picture that prompts the answer, and the right one what has already
  been written. A traditional practice grid is a setting, off by default, kept as
  `lesson.grid` (file 07).
- Strokes that run into the side margins are recorded and scored like any others. The
  square is a guide, not a boundary.
- A touch maps to the same relative spot on the pad. There is no acceleration and no
  smoothing between finger and ink.

**Words.** A word is written one character at a time. When the learner marks a character
done, its ink shrinks to a small mark beside the square, in the right wing of file 07's
stage, and the pad clears for the next. The
last character's "done" ends the answer. The pad knows how many characters to expect, which
gives nothing away that the prompt has not already.

### 4.4 Write mode

```
idle ──click on pad, or Shift──▶ writing ──Escape, focus lost──▶ paused
  ▲                                 │  ▲                            │
  └────── writing step ends ────────┘  └──click on pad, or Shift────┘
```

- **Idle.** The pad is visible and the cursor is free.
- **Writing.** The cursor is parked, frozen and hidden. Touches draw.
- **Paused.** The cursor is back. Strokes written so far stay on the pad. Returning to
  writing continues the same answer.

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
| Leave the pad | Escape | Escape |

- **A tap of Shift** means Shift pressed and released with no other key in between, within
  `shift_tap_max`. Holding Shift to reach Shift + Delete and then letting go does nothing.
  This is the only place the pad looks at a duration, and it is not shown.
- "Done" with nothing written is ignored.
- Outside write mode, a tap of Shift on a visible pad enters it, as a click on the pad does.
- The keyboard stays with the web view throughout; the capture layer takes touches and
  mouse events only.
- These are the pad's own keys. File 07 holds the full list for a lesson, which adds
  "hear it again" on Space, Return as a second "done", and four more actions, and keeps
  every key here as it is.

**The key card.** The pad itself shows no key labels. The `` ` `` key, at the top left,
opens a small card that maps each
key to its action: as symbols at first, and as the Mandarin word once the learner knows it
(file 00 section 12). Opening the card counts as an interruption, so reading it is not timed
against the learner. Its look is for file 07.

### 4.6 Ink

Live ink is drawn in the web view on a canvas, from the points arriving on the channel. The
shape of a stroke is a filled outline of varying width.

**Brush width** follows force and, inversely, speed, blended smoothly:

- `F` is the point's force, capped at 1. A point with no force, inside a stroke that has
  some, takes the last force the stroke had. In a stroke with none at all, `F` is 0.5.
- `S` is the finger's speed across the pad in millimetres per second, divided by
  `brush_fast` and capped at 1.
- `g = 0.5 × F + 0.5 × (1 − S)`, then smoothed along the stroke (`brush_smoothing`).
- width is `brush_min + (brush_max − brush_min) × g`.

| | Slow | Fast |
|---|---|---|
| **Strong** | Thickest | Medium |
| **Weak** | Medium | Thinnest |

Without force the same formula varies width by speed alone, around the middle of the range.

**Force and scoring.** The scorer never reads force. It exists in the trace for drawing and
for curiosity. Two learners who draw the same lines with different pressure get the same
result.

**Latency.** A point travels from the touch event through Rust and a Tauri channel to the
canvas. No published figure exists for this route. If the hands-on test finds the ink lags
visibly, live ink moves into the native capture layer, which already sits above the web
view, and the canvas draws only finished strokes.

### 4.7 The three modes

| Mode | Pad shows | Checked | Counts as an answer |
|---|---|---|---|
| **Trace** | The character's outline. | Each stroke as it is written. | No |
| **Guided** | Nothing. | Each stroke as it is written. | No |
| **Recall** | Nothing. | Nothing until done; then the whole character. | Yes |

- **Trace** is how a character and its stroke order are introduced, and what follows a third
  wrong try. An accepted stroke settles into the outline. A wrong one fades.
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
written stroke is accepted when its direction and shape match (4.8, step 5) and it sits
roughly where it should. In trace mode "where it should" is the outline. In guided mode
there is no outline, so the frame is found as the learner writes:

- **The first stroke** is judged on direction and shape alone. Where it lands is where the
  character is. The frame, which starts at the size of the writing square, is moved to put
  that stroke on its reference. It is not yet scaled.
- **Later strokes** are also judged, loosely, on position against the frame.
- **The frame is scaled** once the accepted strokes can set a scale (4.8, step 2): there
  are at least two of them, and together they span at least `frame_min_extent` of the
  square in their larger direction. From then on it is refitted after every accepted
  stroke.
- **Length is judged only once the frame is scaled.** Before that the size of the writing
  is not known, and a stroke of a small character would be refused as too short. A
  character of one stroke is the exception, as in recall: its frame is never scaled, and
  its one stroke is judged for length at the size it was written.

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
assignment. Lengths below are in **box units**: the reference square has side 1.

**Step 0. Prepare the reference** (once per character). Each centre line is resampled to
`resample_n` points by length along the stroke. Its length, its number of turns and the
part it belongs to come from file 01.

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
- **Two passes, always.** After the first assignment, a written stroke that matched
  nothing and is shorter than `noise_length` in the fitted frame is set aside as noise.
  The fit is then redone by least squares over the matched points, and the assignment is
  run once more without the noise. Noise takes no part in anything after this: not the
  count, not the reading against lookalikes, not the grade. A short stroke that matched a
  reference stroke, such as a dot, is never noise.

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
stroke. A cost combines the average distance between matching points, the greatest
separation along the two lines, and the difference in length. Each cell holds the smaller
of the cost as written and the cost reversed.

- A small extra cost for distance in sequence (`order_tiebreak`) makes parallel strokes that
  could go either way resolve to "in order".
- Dummy rows and columns at `miss_cost` let a missing or extra stroke fall out of the
  solution instead of forcing a bad match. Leaving one written stroke and one reference
  stroke unmatched costs two of these, so `miss_cost` is set at half the highest cost a
  true match may have.
- A pair farther apart than `place_max` cannot be matched: a stroke on the wrong side of
  the character is not that stroke. Such a pair is given a large fixed cost, well above two
  `miss_cost`. It is not given the largest number the machine can hold, which would
  overflow when costs are added.
- The table is square, with as many rows and columns as written and reference strokes
  together, and the cheapest complete assignment is found exactly.
- Joined and broken strokes are then tested: one written stroke against two reference
  strokes end to end, and two written strokes against one reference stroke.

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
lookalikes (file 01).
If a lookalike fits better than the target by `read_margin`, the character is `misread`,
`read_as` names what it reads as, and the learner model records a mix-up. This is the direct
form of "would someone read this as what was meant".

**Step 8. The handwriting grade.** A number from 0 to 1 for how close the character is to an
acceptable read. It is the attempt's `score`.

| Part of the grade | Weight | From |
|---|---|---|
| Stroke shapes | 0.5 | The average `shape` score. |
| Placement and proportion | 0.3 | How far strokes sit from their places, and how each part's size and position compare with the reference. |
| Distinctness | 0.2 | How clearly the target fits better than its nearest lookalike. |

Placement and proportion are judged loosely: they lower the grade and never fail a
character on their own, short of `place_max`.

**Step 9. The verdict.** A character is correct when all of these hold:

- no `count`, `order`, `direction` or `misread` error;
- every stroke's shape is accepted;
- the grade is at least the exercise's pass mark, which is `legible_pass` for every
  handwriting exercise (file 07 sets no other).

A word is correct when every character is.

**Step 10. Parts.** A part's score is the average shape score of its strokes, blended with
how well the part sits and is sized inside the character (`part_place_weight`). A part with
a missing or extra stroke is scored low. These become the attempt parts that move each
part's credit in the learner model.

**Same input, same result.** The scorer must give identical output on any machine. Rust
documents its trigonometric functions as varying in precision between platforms, so the
scorer avoids them: directions are compared through products of coordinates, angle limits
are stored as cosines, and assignment costs are whole numbers. Each result records the
scorer version, the parameter version and the content version of the reference.

### 4.9 Signals and timing

The pad produces the signals of file 00 section 5.6 for a handwritten answer.

| Signal | Definition for handwriting |
|---|---|
| `first_action_ms` | From the start of the prompt to the first contact. |
| `active_ms` | For one character, from the first contact to the last lift, less any interruptions. For a word, the sum of its characters' working times; the gaps between characters are not working time. |
| `pauses` | A gap longer than `pause_ms` between one stroke's lift and the next contact, or a stall inside a stroke: slower than `stall_speed` for longer than `stall_ms`. Count and total length. |
| `undos` | Strokes removed with the remove key. One per stroke. |
| `restarts` | Uses of clear while at least one stroke was on the pad. |
| `interruptions` | Times write mode ended and resumed during the answer, or the key card was opened. Count and total length. |
| `device` | The trace's `device.kind`: `trackpad` or `mouse`. |

`changes` does not apply to handwriting. `replays` and `prompt_ms` come from the lesson
engine.

**An interrupted answer** keeps its strokes and is scored as usual. Its timing is not
trusted: the learner model takes its correctness and draws no fluency observation from it
(file 02).

**Timing each character of a word.** Thinking time for the first character runs from the end
of the prompt to its first contact; for a later character, from the moment the previous
character was marked done. Working time runs from a character's first contact to its last
lift. The time between a character's last lift and its being marked done is neither. Both are in
`detail` and on the character's attempt part, so each character can count as an answer of
its own.

### 4.10 What the learner sees after a recalled answer

No number is shown. The lesson engine moves the item's colour (file 07). The pad shows what
was wrong, by kind, on the learner's own ink:

| Kind | Shown |
|---|---|
| Correct | The ink stays as written. The reference character fades in behind it and out again, so that how much of it shows round the ink is the grade, with no number (file 07). |
| `order` or `direction` | Their own strokes replayed up to the first one out of place, which is marked. Then the right order, stroke by stroke. |
| `count` | A missing stroke appears faintly in its place. An extra stroke is marked. A join is marked at the point where the lift should have been. |
| `shape` | The weak strokes are picked out, with the reference stroke laid over each. Where the whole character was too small to judge, no stroke is picked out: the character is shown at full size over the ink. |
| `misread` | The character it reads as, beside the one that was asked. |

When several kinds apply, the first in this order is shown: `misread`, `count`, `order` or
`direction`, `shape`. Whatever the kind, the correction ends with the whole character in
outline under the ink (file 07). Then the question allows its second and third tries,
blank each time, and after a third wrong try the pad switches to trace mode (file 00
section 5.3). What was wrong is drawn in grey and what is right in blue: nothing on the
pad is marked in red, which file 07 keeps for the confidence scale. For a word of several
characters, file 07 says in what order its characters are brought back and corrected.

### 4.11 Settings and starting values

Thresholds borrowed from other tools were tuned for a pen or a finger on a screen with the
canvas in view. Here the finger lands unseen. Every value is a starting point until it has
been tested on real traces.

| Setting | Start | Used in | Where it comes from |
|---|---|---|---|
| `shift_tap_max` | 800 ms | 4.5 | Own guess |
| `brush_min`, `brush_max` | 0.025 and 0.075 of the square's side (file 07) | 4.6 | The width of the reference strokes; set by eye |
| `brush_fast`, `brush_smoothing` | 300 mm/s, 0.5 | 4.6 | Own guess |
| `force_match_max`, `force_stale_ms` | 8 mm, 25 ms | 4.1 | Own guess. They go together: at `brush_fast`, 300 mm/s, the finger travels 7.5 mm in 25 ms |
| `force_full` | Set in the hands-on test, from the learner's own firm strokes | 4.1 | No source gives the raw range while writing |
| `resample_n` | 32 | 4.8 | Surveyed tools use 22, 30 and 64 |
| `tap_length` | 1 mm | 4.8 | Own guess: above the drift of a finger that is not moving, and under the shortest dot of the smallest character still fitted, which is about 1.6 mm on this pad |
| `noise_length` | 1/32 | 4.8 | Inkstone. A share of the character, never of the pad: of the ink's larger span when its box is measured, and of the fitted frame when unmatched strokes are set aside |
| `lift_gap_ms`, `lift_gap_dist`, `lift_gap_angle` | 120 ms, 2.5 mm, 30° | 4.8 | Research agent's guess; no published source. The distance is on the pad, as `tap_length` is; 2.5 mm is what the earlier 0.03 of the square came to |
| `place_max` | 0.35 | 4.8 | Own guess, looser than Hanzi Writer's 0.24 |
| `frame_min_extent` | 0.2 | 4.7, 4.8 | Own guess. Measured on the ink's larger span. It must stay under half the larger span of the smallest reference character, so that half-size writing is always fitted. Check 6 tests this against the data. |
| `order_tiebreak`, `miss_cost` | To be set on real traces | 4.8 | |
| `dot_length` | 0.06 | 4.8 | Research agent's guess |
| `shape_max` | 0.4 | 4.8 | Hanzi Writer |
| `length_min`, `length_max` | 0.35, 4.5 | 4.8 | Hanzi Writer; Inkstone |
| `angle_first`, `angle_later` | 36°, 72° | 4.8 | Inkstone |
| `read_margin` | 0.15 | 4.8 | Own guess |
| Grade weights | 0.5, 0.3, 0.2 | 4.8 | Own guess |
| `legible_pass` | 0.6 | 4.8 | Own guess |
| `part_place_weight` | 0.3 | 4.8 | Own guess |
| `pause_ms`, `stall_speed`, `stall_ms` | 1000 ms, 2 mm/s, 400 ms | 4.9 | Own guess |
| `stale_touch_ms` | 2000 ms | 6 | Own guess |

### 4.12 The shared example

- **Entering.** A question plays the clip of 你好. In a lesson the pad has been held since
  the loop began (file 07), so the cursor is already parked at the pad's centre, frozen
  and hidden. Had the learner paused, a tap of left Shift would bring them back.
- **Writing 你.** Seven contacts, the pen being whichever finger touched first. Each point
  goes into the trace in Rust and, as a copy, to the canvas, where the brush thickens as
  the finger slows. A thumb brushing the pad's edge is noted as a stray touch and draws
  nothing.
- **An undo.** The fourth stroke goes wrong. The learner presses `Z`; the stroke disappears
  from the pad and stays in the trace with `removed_at` set. That is one undone stroke.
- **Done, twice.** A tap of Shift shrinks 你 to a mark in the right wing. The learner writes 好
  in six strokes and taps Shift again. `pad_finish` writes the trace and returns the signals.
- **Scoring 好.** The six strokes are cleaned, fitted over the reference and assigned. All
  six match in rising order and none is reversed. Suppose the three strokes of 女 are
  crisp and the three of 子 are cramped: their shapes are accepted, but 子 sits too small.
  The grade is 0.74, above `legible_pass`. Parts: 女 scores 0.9, 子 scores 0.4.
- **The result.** The attempt is about `word:你好:ni3hao3`, `write`, and is correct. Its
  parts are `char:你` and `char:好`, marked `whole`, each with its own thinking and working
  time, and the parts of each character with their scores. The learner model takes it from
  there: a direct answer for each character, credit to 女, a small debit to 子.
- **Had the order been wrong.** If the learner had written 子 before 女, every stroke would
  still match its reference with a good shape. The matched indices would run 3, 4, 5, 0, 1,
  2. They fall, so 好 fails with `order`, and three of the six strokes are marked out of
  order. The very first stroke was written ahead of three that should have preceded it, so
  the replay stops there, and then the pad shows the order.
- **Had it read as something else.** Asked for 士 and writing 土, the strokes fit 土 better
  than 士 by more than `read_margin`. The answer fails as `misread`, `read_as` is `char:土`,
  and the two are shown side by side.

## 5. Technology choices

| Choice | Why | Evidence | Fallback |
|---|---|---|---|
| AppKit touch events on a native layer above the web view | Documented, needs no permission, gives absolute positions and device size | Research pass: Apple's documentation; WebKit and Tauri source show the web view does not handle these events. One open-source demo combines them with a frozen, hidden cursor. Not run in Tauri. | The private multitouch framework behind a build switch; then mouse drag |
| A force reader on the private multitouch framework, through this project's own binding in Rust | The only known source of force below a click. Its interface is plain C, so no Swift or Objective-C is needed. | Read in source, not run: TrackWeight and the library under it (both MIT) take one pressure value per finger from the framework's contact callback, with no click, and the functions they call are all listed in this machine's macOS 26.5 SDK. A published Rust crate binds the same record with the same layout. No source shows the value during a moving stroke. | Ink from speed alone |
| `objc2` 0.6 and `objc2-app-kit` 0.3 for AppKit access | Already dependencies of Tauri 2.13 | Research pass: crate metadata | None needed |
| Direct system calls for the cursor | Tauri's cursor-position call re-attaches the cursor | Research pass: Tauri's window source | None needed |
| A Tauri channel for live points | Tauri's documentation describes channels as built for ordered, fast delivery, and events as not | Research pass | Draw live ink in the native layer |
| Canvas ink in the web view, outline built in the manner of `perfect-freehand` (MIT) | One drawing path, shared with the rest of the interface; the library accepts a pressure value per point | Research pass | Native layer for live ink |
| Exact assignment with `pathfinding`'s `kuhn_munkres_min` | Maintained; exact; takes whole-number costs, which suits a result that must repeat | Research pass: version 4.16, rows must not exceed columns | Write the algorithm in the crate |
| Line comparison written in the `ink` crate | The `geo` crate has the distance measures, but the scorer must avoid functions whose precision varies by platform | Research pass: Rust's own documentation | `geo` 0.33 with a pinned maths library |
| No handwriting recogniser | Comparing against a short list of lookalikes answers "what does it read as" with the scorer already built. macOS's on-device text recognition lists Chinese, but is untried on a single handwritten character. | Research pass | Add on-device recognition as a second opinion |

## 6. Failure cases

| Case | What happens |
|---|---|
| The capture layer cannot be created | The pad works by mouse drag, with a notice. Traces record the device. |
| Touches stop arriving, as one report describes after sleep | Sleep ends write mode. Re-entering it rebuilds the layer. |
| A touch never ends | A touch with no update for `stale_touch_ms` is ended when the next contact begins, and its stroke is marked `cut`. |
| The app loses focus, or a system gesture fires, while writing | Write mode ends, the cursor returns, strokes are kept, and the answer is marked interrupted. |
| The app crashes with the cursor hidden | The guard restores it where it can. The system is expected to restore it when the process ends, since the hiding belongs to the process. Untested. |
| A second finger or a palm touches the pad | Ignored and noted. |
| The force reader cannot start, or its first scans make no sense | It switches itself off for the session. Force is null and the ink follows speed. Nothing else changes, and the log says why. |
| The force reader's scan is stale, or no contact lies near the pen | That point's force is null, and the ink carries on from the stroke's last force. |
| A system update changes the private framework | The same as the reader failing to start. Capture and scoring do not depend on it. |
| A touch arrives from a different device than the one the run began with | Ignored until the pad is given back. |
| The learner leaves the pad and never returns | Nothing moves on by itself: the answer stays open, paused, until the learner leaves the lesson (file 07). `pad_abort` then saves whatever was written as an unfinished trace, and no attempt is recorded. |
| The trace file cannot be written | Nothing is recorded for the answer, as file 02 requires. The learner is told. |
| The reference for an expected character is missing | The attempt is stored unscored, with its trace. |
| More or fewer characters are marked done than expected | Cannot happen: the pad ends the answer on the last expected "done". |
| The reference strokes are themselves wrong | A correct answer fails. File 01 checks the stroke data against two other sources to keep this rare; a learner's flag on the item brings it back to review. |

## 7. Untested assumptions

| Assumption | Test that settles it | If it fails |
|---|---|---|
| Touches reach a native layer above the web view in a Tauri window while the cursor is parked, frozen and hidden, and still do after sleep and after switching apps | Hands-on test 1 | The private framework, or mouse drag |
| The trackpad delivers points fast enough to keep small hooks, and at a steady rate | Log the rate in the same test | Lower `resample_n`; lighter smoothing |
| The pad-level pressure value is absent below a click, as an outside review reports | Same test | If it is present after all, use it and leave the force reader out |
| The private framework reports a steady, usable pressure while a finger moves lightly, not only while it rests | The first measurement of the same test: log pressure against speed over real strokes | Ink from speed alone |
| The force reader's contacts can be matched to the documented path's touches by position | Same test: share of points that find a contact within `force_match_max` | Match by time as well; or take position from the reader too |
| A resting palm does not change the pressure reported for the writing finger | Same test, palm down and palm up | Ignore force while a second contact is down |
| The reader's checks on its first scans catch a changed record layout | Feed it records of a wrong size in a test | Tie the reader to system versions it has been run on |
| Reading the private framework in write mode does not disturb system gestures or other apps | Use over a week | Leave the reader out |
| The cursor comes back after a crash | Kill the app in write mode | A small watchdog process |
| One-finger writing rarely triggers a system gesture | Count interruptions over a week of use | Suggest turning the gestures off in System Settings |
| Ink through a channel to a canvas keeps up with the finger | Measure in the same test | Live ink in the native layer |
| A tap of Shift is reported cleanly to the web view | Same test | Detect keys in the native layer |
| Keys handled by the pad do not sound the system alert, and are read by position on any keyboard layout | Same test, with a second layout active | Detect keys in the native layer |
| Thresholds made for a visible canvas work for a finger that lands unseen | Score a labelled set of the learner's own traces | Refit the thresholds; all are settings |
| The lift-merge values tell an accidental lift from two strokes | The same labelled set | Tune, or drop merging |
| A short mark that matches nothing is a stray, and one that matches a dot is a dot | The same labelled set, with the learner's real stray marks | Tune `noise_length`; require a stray to lie outside the character |
| The order tie-break stops false order errors on parallel strokes (三) without hiding real ones | Synthetic and real traces of such characters | Tune; compare timing as a second signal |
| The frame fit survives a missing or badly misplaced stroke | Synthetic traces with one stroke removed or moved | Fit the frame without the worst-fitting stroke |
| Comparing against lookalikes is enough to say what a character reads as | Real misreadings as they occur | Add on-device text recognition |
| The handwriting grade agrees with a reader's sense of "readable" | A Mandarin reader rates a sample of traces | Refit the weights |
| Requiring the right stroke order does not make early failure discouragingly common | Share of first tries failed on order alone, on real use | Make a wrong order a milder fault. That changes one rule in the scorer's grading, and file 02 treats the answer either way. |
| A character written with care by a finger on the trackpad is refused no more than `slip_max` of the time, which file 07 sets at one character in twenty | Hands-on test 5: characters the learner knows well, each written ten times with care. The share of those writings refused, by kind of error. | Loosen the shape thresholds. If that lets wrong characters through, file 07 names a change to how a miss on one stroke's shape is graded. |

## 8. Build steps and acceptance checks

Steps 1 and 2 are built at step 3 of the overview's build order, ahead of the rest of this
module, because file 07 chooses by touch from its first lesson. The rest follow at step
4.

1. **Capture layer.** Touch positions are logged with the cursor parked, frozen and hidden.
   Giving the pad back, as a pause on Escape does, restores the cursor, and so do
   switching apps and sleep. Clicking while writing presses
   nothing. Killing the app in write mode leaves a visible cursor.
2. **Pen and strays.** With a palm resting on the pad, one finger still draws one stroke
   per contact, and the palm appears only as stray touches.
3. **Trace buffer and file.** A removed stroke stays in the file with `removed_at` set. The
   file exists before `pad_finish` returns. Reading a file back gives the same points. The
   axes are correct for a pad that is not square: a circle drawn on the trackpad is a circle
   after conversion to millimetres.
4. **Keys.** A tap of either Shift marks done. Shift with Delete clears and does not mark
   done. A long hold of Shift does nothing. `Z` and Delete both remove a stroke. The `` ` ``
   key opens the key card and records an interruption. Escape leaves and restores the
   cursor. No key pressed on the pad makes the system's alert sound.
5. **Ink.** At fixed force, a slow stroke is wider than a fast one. At fixed speed, a strong
   stroke is wider than a weak one. With no force reported, width varies with speed alone.
   Changing force changes no score.
6. **Scorer on synthetic traces**, made by sampling the reference centre lines.
   - Unchanged: correct, grade near 1.
   - Half size and moved to a corner: the same result, for a flat character (二), a
     narrow one (月) and one with a short dot (六) as well as a square one. No dot is lost
     as noise at half size.
   - For every tier-1 reference character, half its larger span is above
     `frame_min_extent`.
   - 一 at half size: correct. 一 at a third of its reference length: wrong, on length.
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
   - One stroke split by a short gap in line: merged, and correct.
   - One stroke moved by a tenth of the box: correct, with a lower grade.
   - 土 written for 士: fails with `misread`, `read_as` 土.
7. **Repeatable.** The same trace scored twice gives byte-identical detail. Results are
   identical on two machines.
8. **Parts.** 好 with good 女 strokes and distorted 子 strokes gives a high score for one
   part and a low score for the other, and the character can still pass.
9. **Words.** 你好 gives one result for the word, two characters marked `whole`, each with
   its own thinking and working time. The signals `pad_finish` returns carry `device`,
   equal to the trace's `device.kind`.
10. **Modes.** In guided mode a stroke that belongs later is refused as out of order, and
    after two misses the stroke is drawn. A half-size 月 written in a corner is followed:
    the frame refits after its second stroke, and the third is accepted where it was
    written. A first stroke that is a dot places the frame and does not scale it. In a
    character of two or more strokes, none is refused for its length before the frame is
    scaled. A one-stroke character is judged for length at the size it was written. Trace and guided steps
    are saved with the context `practice` and change nothing in the learner model.
11. **Interruptions.** Losing focus mid-answer pauses, keeps the strokes, and the finished
    answer carries the interruption. A touch made while a card is open (`pad_help`) adds
    no stroke. `pad_abort` writes what was written as an unfinished trace, and no attempt
    is stored. One `pad_enter` serves a run of several answers: `pad_leave` and a second
    `pad_enter` in the middle of an answer, as on a pause, lose no stroke. `pad_strokes`
    returns the strokes written so far and none that were removed.
12. **Real traces.** After the hands-on test, a labelled set of the learner's own traces is
    scored. The share of good characters refused and bad ones accepted is reported, and the
    thresholds are set from it. The same set gives the share of carefully written characters
    that were refused, by kind of error, which file 07 holds to `slip_max`.
13. **Force reader.** Built only if hands-on test 1 finds usable pressure from the private
    framework during moving strokes, and none on the documented path.
    - It runs in write mode and at no other time, and is running again after sleep.
    - It opens the device the pen is on, and never the Touch Bar.
    - A harder stroke at the same speed draws wider ink, and the trace's points carry
      force with `force_source` set to `multitouch-private`.
    - With the reader switched off, or fed a record of the wrong size, write mode works as
      before, force is null and no score changes.
    - A press harder than `force_full` is stored above 1 and drawn at full width.
    - The same trace scored with and without its force values gives the same result.

## 9. Carried forward

- **File 01**: check the stroke data against two other sources, record the basic type and
  number of turns of each stroke, and keep corrections in a curation file. Done in revision
  6 of that file.
- **File 02**: a fluent pace per kind of device; no fluency observation from an interrupted
  answer; a rough but acceptable character counts as a mark; an answer wrong only in order,
  direction or count still shows the shape was recalled. Done in revision 3 of that file.
- **File 04**, now written: building a character from parts reads the trackpad through this
  module's capture layer and uses the same keys where the action is the same. A word is
  built as one question for each character.
- **File 07**, now written, settles: when each mode is used; how stroke order is shown at
  introduction; the look of the pad, the ink and the key card, including `brush_min` and
  `brush_max`; how the handwriting grade is shown without a number; and the pass mark,
  which stays `legible_pass` for every handwriting exercise. It holds the pad through a
  whole lesson, puts a word's finished characters in the right wing, and ends every
  correction with the whole character in outline.
- **Hands-on test 1** (after the architecture is accepted) now covers: both capture paths
  logged side by side, the pressure value at writing force, ink latency, and the Shift tap.
  Its first measurement is the private framework's pressure during light, moving strokes,
  which decides whether the force reader is built. For file 07 it also holds the pad
  through a whole loop, measures how surely a place on the ring is found unseen, and logs
  whether touches at the corners and edges arrive as resting, since the pen is a touch
  that is not (4.1).
- **Hands-on test 5** also measures slips: the share of careful writings of known
  characters that are refused.

## 10. Change log

- First draft, after two research passes and one round of eleven questions.
- After file 04: the key card opens with the `` ` `` key, because Tab chooses a tone when
  typing. Keys are read by position, and an untested assumption about the system alert
  sound is recorded.
- After a consistency audit of files 00 to 04:
  - Force is now expected to be absent when writing without a click; three known traps in
    the cursor calls are written down; the start-up cursor restore, which could do nothing,
    is gone.
  - Guided mode and one-stroke characters no longer fit the frame to ink that says nothing
    about size. Stroke length is checked in the character's frame, where it means
    something. The assignment table's size and its cost for a forbidden pair are stated.
  - A character's thinking time starts when the previous one was marked done, as file 02
    says, and a word's working time is the sum of its characters'.
  - One-off pieces are scored and shown but produce no attempt part; `pieces` is called.
- After the follow-up check on that audit (point C4) and an independent read of the fixes:
  - Whether ink can set a scale is judged on its larger span, not on both. As written
    before, a flat or narrow character at half size, such as 二 or 月, was left unscaled
    and failed, and guided mode never refitted to one. A one-stroke character keeps its
    own rule.
  - `frame_min_extent` starts at 0.2, down from 0.3, so that half-size writing of a small
    character is still fitted.
  - In guided mode the first stroke fixes where the character is. Before, a first stroke
    was judged for position against the whole square, which refused a character begun in
    a corner. Length is not judged there until the frame is scaled.
  - Noise is no longer a share of the pad taken before the frame is fitted, which threw
    away the dots of small writing. A contact that did not move is a tap (`tap_length`,
    in millimetres). A short mark is noise only if it matches no stroke once the frame is
    fitted. It is then left out of the count, the reading against lookalikes and the
    grade, and it is kept out of the box the first fit is made from.
  - The distance for merging an accidental lift is a distance on the pad, in millimetres,
    for the same reason.
  - Ink too small to judge fails by an explicit rule, as a `shape` error with its own line
    in the feedback, instead of being left to fail on length, which it did not always do.
    That test comes before the one-stroke rule.
  - A one-stroke character is judged for length in guided mode as well.
  - A result's detail names the content version of its reference.
  - `length_floor` is gone. Once a one-stroke character is compared unscaled, the
    ordinary length check already refuses a short scratch.
  - The length check is no longer said to tell 土 from 士. Its band is too wide for that,
    and the comparison with lookalikes does it.
- After reading TrackWeight, an open-source tool that weighs objects on the trackpad:
  - Force for the ink is planned to come from a second, optional reader on the private
    multitouch framework, which reports pressure for each finger without a click. It is
    used for ink only. Capture and scoring stay on the documented path, and without the
    reader the ink follows speed.
  - The trace records where its force came from and the raw value that counts as full.
    Force is stored uncapped, as the one value in a trace that is not the device's own.
  - The reader takes the device the pen is on, built in or external, found by its size.
  - What remains unknown is the pressure value during a moving stroke, which hands-on
    test 1 now measures first.
  - The learner agreed to this. The reader goes into the normal program, for ink only, if
    the test finds steady pressure during moving strokes.
- After a second independent read, of files 00 to 05 together:
  - The table of a trace's fields still gave force a range of 0 to 1. It is stored
    uncapped, as the text beside it already said.
  - The decision on what is judged names the two cases where size counts.
  - The fallback for strict stroke order no longer speaks of a setting. None exists.
  - The trace's `device.kind` also reaches the attempt as its `device` signal (file 00),
    listed among the pad's signals and checked.
- After file 07:
  - In a lesson the pad is held from the start of a run to its end,
    because every choice there is made by touch. Write mode no longer ends with each
    writing step.
  - A finished character of a word waits in the right wing of file 07's stage, not above
    the pad.
  - After a right answer the reference fades in behind the ink and out again, which is
    how the grade is shown. Every correction ends with the whole character in outline,
    and nothing on the pad is marked in red.
  - `brush_min` and `brush_max` have their starting values.
  - A new assumption, with its measurement in hands-on test 5: how often a character
    written with care is refused.
  - After two independent reads of file 07's first draft: `pad_abort`, for leaving an
    answer, which the failure table promised and no command did; `pad_help` covers any
    card and stops touches drawing while one is open; the pad's order of work shows
    `pad_enter` once for a run and not once for each answer; the release reason
    `step_end` is `leave`; a pause is `pad_leave` with the trace kept open.
  - After the outside check of files 01 to 07, so far as it bears on the lesson engine:
    `pad_abort` says what it writes and returns; `pad_strokes` lets a reloaded web view
    draw an answer again; the slip measure counts characters, as file 07 and the overview
    do. That check's other points on this file are not yet taken up.
  - After a confirming read of file 07: the pad reads no key, so the release reason
    `escape` is gone and Escape is file 07's to interpret; touches are delivered inside
    the core to whoever holds the pad, which file 07's choosing relies on; the device is
    settled by the first touch of a run, not of an answer.
