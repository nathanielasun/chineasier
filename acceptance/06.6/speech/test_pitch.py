"""Unit 06.6: the pitch curve, `track` and `mark_creak`.

Every sound here is made from numbers. No file of sound is read, and nothing is recorded.

The settings' starting values are read from the tables of file 06 section 4.15 and, for
`tracker_agree`, of file 05 section 4.12, and no copy of them is held here. Frame `i` stands
at `i * frame_ms` from the start of a sound.

Statement 1 runs the pair that `load` makes from the model file in `data/`. Statements 2 and
3 give `track` two trackers of the test's own, which read at each frame what the test says,
over a sound whose level the test sets frame by frame. Their readings must be as many as the
frames that `track` counts, which the interface leaves to the unit. Every tracker answers on
the same frames, so each of the test's trackers asks `pyin` how many there are.
"""

from __future__ import annotations

import contextlib
import dataclasses
import functools
import math
import re
import signal
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from speech import pitch
from speech.pitch import Audio, Curve, Params, Range, State

ROOT = Path(__file__).resolve().parents[3]
DOCUMENTS = ROOT / "docs" / "architecture"
MODELS = ROOT / "data" / "speech" / "models"


# --- The settings, from the tables of the text -----------------------------------------------


def setting(document: str, section: str, name: str) -> float:
    """The starting value of a setting, as the table of `section` writes it. A row may name
    several settings, and then gives their values in the same order."""
    text = (DOCUMENTS / document).read_text(encoding="utf-8")
    table = text.split(f"### {section} ", 1)[1].split("\n### ", 1)[0]
    for line in table.split("\n"):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        names = re.findall(r"`(\w+)`", cells[0])
        if name in names:
            written = cells[1].split(", ")[names.index(name)]
            found = re.match(r"[\d.]+", written)
            assert found, f"{name} is not a number: {written}"
            return float(found.group(0))
    raise AssertionError(f"section {section} of {document} has no setting {name}")


SCORING = "06-pronunciation-scoring.md"
FRAME_MS = setting(SCORING, "4.15", "frame_ms")
CREAK_MIN_MS = setting(SCORING, "4.15", "creak_min_ms")
CREAK_RATIO = setting(SCORING, "4.15", "creak_ratio")
CREAK_LEVEL_DB = setting(SCORING, "4.15", "creak_level_db")
TRACKER_AGREE = setting("05-reference-audio.md", "4.12", "tracker_agree")

# The fewest frames that last `creak_min_ms`, a frame lasting `frame_ms`.
CREAK_FRAMES = math.ceil(CREAK_MIN_MS / FRAME_MS - 1e-9)
SHORT = CREAK_FRAMES - 1  # one frame short of creak
LONG = CREAK_FRAMES + 7  # long enough for a quiet gap to have an inside


# --- Sounds made from numbers ----------------------------------------------------------------


def voice(hz: np.ndarray, rate: int) -> np.ndarray:
    """A voice-like tone whose fundamental has the frequency `hz` at each sample: the
    fundamental and four weaker harmonics, with a peak of 1. The phase is the running sum of
    the frequency, so a glide has no jumps."""
    phase = 2 * np.pi * np.cumsum(hz) / rate
    harmonics = enumerate((1.0, 0.5, 0.35, 0.25, 0.15), 1)
    wave = sum(weight * np.sin(number * phase) for number, weight in harmonics)
    return wave / np.abs(wave).max()


# --- Statement 1: glides ---------------------------------------------------------------------


# The frames within this of either end of a sound are set apart. It is five frames of the
# starting `frame_ms`. A tracker has less sound under a frame there than its window takes:
# half of a window of two periods of a 60 Hz voice is 17 ms, half of a 64 ms window is 32 ms,
# and SwiftF0's own step is 16 ms, past whose last whole step it has no reading.
EDGE_MS = 50.0

# A test of statement 1 that has not ended by then has failed: it takes seconds.
LIMIT_S = 60.0


@dataclass(frozen=True)
class Glide:
    """A tone that glides from `start_hz` to `end_hz`, evenly in semitones."""

    start_hz: float
    end_hz: float
    seconds: float
    rate: int
    search: Range

    def true_hz(self, seconds: np.ndarray) -> np.ndarray:
        return self.start_hz * (self.end_hz / self.start_hz) ** (seconds / self.seconds)

    def audio(self) -> Audio:
        times = np.arange(round(self.seconds * self.rate)) / self.rate
        wave = 0.5 * voice(self.true_hz(times), self.rate)
        return Audio(wave.astype(np.float32), self.rate)


# Ten semitones up or down, at 17 to 20 semitones a second, at the rates a device may give.
GLIDES = {
    "up": Glide(150.0, 267.0, 0.5, 48_000, Range(90.0, 400.0)),
    "down": Glide(267.0, 150.0, 0.5, 44_100, Range(90.0, 400.0)),
    "low-up": Glide(95.0, 170.0, 0.6, 16_000, Range(60.0, 600.0)),
    "low-down": Glide(170.0, 95.0, 0.6, 48_000, Range(60.0, 600.0)),
}


@contextlib.contextmanager
def time_limit(seconds: float = LIMIT_S) -> Iterator[None]:
    def expired(number: int, frame: Any) -> None:
        raise TimeoutError(f"the test had not ended after {seconds:g} s")

    before = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, before)


def need_model() -> None:
    if not (MODELS / "swift_f0.onnx").is_file():
        pytest.fail(
            f"{MODELS / 'swift_f0.onnx'} is missing: bring it with "
            "`uv run pipeline fetch` from `pipeline/`"
        )


@functools.cache
def loaded_pair() -> tuple[pitch.Tracker, pitch.Tracker]:
    need_model()
    return pitch.load(MODELS)


def check_frame_count(count: int, glide: Glide, frame_ms: float) -> None:
    """One frame every `frame_ms`. The text does not say whether the last stands before the
    end of the sound or may stand on it, so one frame either way is allowed."""
    whole = glide.seconds * 1000 / frame_ms
    assert whole - 1 <= count <= whole + 1, f"{count} frames for {whole:g} steps"


def check_against_truth(
    hz: np.ndarray, glide: Glide, frame_ms: float, what: str
) -> np.ndarray:
    """Every frame away from the edges has a value within half a semitone of the pitch the
    tone has at its instant. Gives which frames those are."""
    at_ms = np.arange(len(hz)) * frame_ms
    inner = (at_ms >= EDGE_MS - 1e-6) & (at_ms <= glide.seconds * 1000 - EDGE_MS + 1e-6)
    assert np.isfinite(hz[inner]).all(), (
        f"{what} has no value at the frames {np.flatnonzero(inner & ~np.isfinite(hz))}"
    )
    off = 12 * np.log2(hz[inner] / glide.true_hz(at_ms[inner] / 1000))
    worst = int(np.argmax(np.abs(off)))
    assert np.abs(off).max() <= 0.5, (
        f"{what} is {off[worst]:+.2f} semitones from the truth at "
        f"{at_ms[inner][worst]:g} ms"
    )
    return inner


@pytest.mark.parametrize("which", [0, 1], ids=["first", "second"])
@pytest.mark.parametrize("name", GLIDES)
def test_s001_each_tracker_of_the_loaded_pair_follows_a_glide(
    name: str, which: int
) -> None:
    glide = GLIDES[name]
    with time_limit():
        pair = loaded_pair()
        assert len(pair) == 2
        read = pair[which](glide.audio(), glide.search, FRAME_MS)
        assert read.ndim == 1
        check_frame_count(len(read), glide, FRAME_MS)
        check_against_truth(read, glide, FRAME_MS, f"tracker {which}")


@pytest.mark.parametrize("name", GLIDES)
def test_s001_track_follows_a_glide_and_gives_the_same_curve_twice(name: str) -> None:
    glide = GLIDES[name]
    with time_limit():
        pair = loaded_pair()
        audio = glide.audio()
        curve = pitch.track(audio, glide.search, trackers=pair)

        count = len(curve.state)
        check_frame_count(count, glide, FRAME_MS)
        assert curve.frame_ms == FRAME_MS
        assert curve.hz.shape == curve.level_db.shape == (count,)
        assert curve.readings.shape == (2, count)

        inner = check_against_truth(curve.hz, glide, FRAME_MS, "the curve")
        assert (curve.state[inner] == State.TRACKED).all()
        assert np.isnan(curve.hz[curve.state != State.TRACKED]).all()
        assert np.isfinite(curve.hz[curve.state == State.TRACKED]).all()

        again = pitch.track(audio, glide.search, trackers=pair)
        assert again.frame_ms == curve.frame_ms
        for field in ("hz", "state", "level_db", "readings"):
            np.testing.assert_array_equal(getattr(again, field), getattr(curve, field))


@pytest.mark.parametrize("frame_ms", [FRAME_MS / 2, FRAME_MS * 2])
def test_s001_track_has_one_frame_every_frame_ms_that_it_is_given(
    frame_ms: float,
) -> None:
    glide = GLIDES["up"]
    with time_limit():
        curve = pitch.track(
            glide.audio(),
            glide.search,
            Params(frame_ms=frame_ms),
            trackers=loaded_pair(),
        )
        assert curve.frame_ms == frame_ms
        check_frame_count(len(curve.state), glide, frame_ms)
        check_against_truth(curve.hz, glide, frame_ms, "the curve")


def test_s001_track_without_a_pair_uses_the_one_that_load_made() -> None:
    glide = GLIDES["down"]
    with time_limit():
        need_model()
        pair = pitch.load(MODELS)
        audio = glide.audio()
        given = pitch.track(audio, glide.search, trackers=pair)
        kept = pitch.track(audio, glide.search)
        for field in ("hz", "state", "level_db", "readings"):
            np.testing.assert_array_equal(getattr(kept, field), getattr(given, field))


# Run in a process of its own, so that no `load` of another test can have come before it,
# in whatever order the tests are run.
BEFORE_ANY_LOAD = """
import numpy as np
from speech import pitch

times = np.arange(8000) / 16000
wave = (0.5 * np.sin(2 * np.pi * 200 * times)).astype(np.float32)
try:
    pitch.track(pitch.Audio(wave, 16000), pitch.Range(90.0, 400.0))
except Exception as error:
    print(type(error).__name__)
    print(error)
else:
    print("nothing was raised")
"""


def test_s001_without_a_pair_and_before_any_load_track_raises() -> None:
    done = subprocess.run(
        [sys.executable, "-c", BEFORE_ANY_LOAD],
        capture_output=True,
        text=True,
        timeout=LIMIT_S,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    raised, _, message = done.stdout.partition("\n")
    assert raised not in ("nothing was raised", "NotImplementedError"), done.stdout
    assert re.search(r"\bload\b", message), f"the error does not name `load`: {message}"


# --- Statements 2 and 3: trackers of the test's own ------------------------------------------


RATE = 16_000
TONE_HZ = 200.0  # two whole periods to a frame of 10 ms, so a block's level is even
NONE = math.nan  # no reading

# The sound's gain over the frames of a stretch.
LOUD = 1.0
SOFT = 10 ** (-(CREAK_LEVEL_DB / 2) / 20)  # quieter, and within `creak_level_db`
QUIET = 10 ** (-(CREAK_LEVEL_DB + 8) / 20)  # more than `creak_level_db` under
SILENT = 0.0

# The level at a frame is taken from some stretch of sound about its instant, whose length
# the text does not give. Within this many frames of a change of level nothing is asked.
GUARD = 3


@dataclass(frozen=True)
class Stretch:
    """A number of frames in which the two trackers read `a` and `b` and the sound has one
    gain."""

    frames: int
    a: float
    b: float
    gain: float = LOUD


def agreed(frames: int, hz: float = TONE_HZ, gain: float = LOUD) -> Stretch:
    return Stretch(frames, hz, hz, gain)


@functools.cache
def frame_count(samples: int, rate: int, frame_ms: float) -> int:
    """How many frames a sound of this length has, as `pyin` counts them."""
    silence = Audio(np.zeros(samples, dtype=np.float32), rate)
    return len(pitch.pyin(silence, Range(60.0, 600.0), frame_ms))


def scripted(values: np.ndarray) -> pitch.Tracker:
    """A tracker that reads `values`, frame by frame. A frame past the last of them, where
    the sound ends half a frame after it, reads as the last."""

    def tracker(audio: Audio, search: Range, frame_ms: float) -> np.ndarray:
        count = frame_count(len(audio.samples), audio.rate, frame_ms)
        return values[np.minimum(np.arange(count), len(values) - 1)].copy()

    return tracker


@dataclass(frozen=True)
class Run:
    curve: Curve
    a: np.ndarray  # what the first tracker was made to read
    b: np.ndarray


def run(*stretches: Stretch, params: Params | None = None) -> Run:
    """`track` on a steady tone with the gain of each stretch, and on the two trackers that
    read what the stretches say. Frame `i` has the gain of the block of `frame_ms` that is
    centred on its instant."""
    a = np.concatenate([np.full(s.frames, s.a) for s in stretches])
    b = np.concatenate([np.full(s.frames, s.b) for s in stretches])
    gains = np.concatenate([np.full(s.frames, s.gain) for s in stretches])

    step = round(FRAME_MS * RATE / 1000)
    samples = len(gains) * step + step // 2
    block = np.minimum((np.arange(samples) + step // 2) // step, len(gains) - 1)
    wave = 0.5 * voice(np.full(samples, TONE_HZ), RATE) * gains[block]
    audio = Audio(wave.astype(np.float32), RATE)

    settings = params if params is not None else Params()
    curve = pitch.track(
        audio,
        Range(60.0, 600.0),
        settings,
        trackers=(scripted(a), scripted(b)),
    )
    assert len(curve.state) >= len(a)
    assert curve.readings.shape == (2, len(curve.state))
    # Whatever the state of a frame, what each tracker read there is kept.
    np.testing.assert_array_equal(curve.readings[0][: len(a)], a)
    np.testing.assert_array_equal(curve.readings[1][: len(b)], b)
    return Run(curve, a, b)


def check(curve: Curve, first: int, frames: int, state: State) -> None:
    """The frames from `first` have this state. A tracked frame has the geometric mean of
    its two readings, and any other has no value."""
    part = slice(first, first + frames)
    found = [State(int(s)).name for s in curve.state[part]]
    assert found == [state.name] * frames, f"frames {first} to {first + frames - 1}"
    if state is State.TRACKED:
        mean = np.sqrt(curve.readings[0][part] * curve.readings[1][part])
        np.testing.assert_allclose(curve.hz[part], mean, rtol=1e-9)
    else:
        assert np.isnan(curve.hz[part]).all()


# --- Statement 2 -----------------------------------------------------------------------------


BASE = 180.0


def jumped(frames: int, factor: float, which: int, gain: float = LOUD) -> Stretch:
    """A stretch in which tracker `which` reads `factor` times what the other reads."""
    read = [BASE, BASE]
    read[which] = BASE * factor
    return Stretch(frames, read[0], read[1], gain)


@pytest.mark.parametrize("which", [0, 1], ids=["first", "second"])
@pytest.mark.parametrize("factor", [2.0, 0.5], ids=["octave-up", "octave-down"])
@pytest.mark.parametrize("frames", [1, SHORT])
def test_s002_a_short_octave_jump_is_dropped(
    frames: int, factor: float, which: int
) -> None:
    # Loud throughout. The jump's frames are candidates for creak, by the ratio where it
    # is downward and upward alike, and are too few to be creak: DROPPED. The frames on
    # either side have two readings that are equal: TRACKED.
    done = run(agreed(20, BASE), jumped(frames, factor, which), agreed(20, BASE))
    check(done.curve, 0, 20, State.TRACKED)
    check(done.curve, 20, frames, State.DROPPED)
    check(done.curve, 20 + frames, 20, State.TRACKED)


def test_s002_two_short_jumps_with_one_agreed_frame_between_are_not_one_run() -> None:
    # The agreed frame is no candidate, so neither run is long enough to be creak, though
    # the two together would be.
    done = run(
        agreed(15, BASE),
        jumped(SHORT, 0.5, 0),
        agreed(1, BASE),
        jumped(SHORT, 0.5, 0),
        agreed(15, BASE),
    )
    check(done.curve, 0, 15, State.TRACKED)
    check(done.curve, 15, SHORT, State.DROPPED)
    check(done.curve, 15 + SHORT, 1, State.TRACKED)
    check(done.curve, 16 + SHORT, SHORT, State.DROPPED)
    check(done.curve, 16 + 2 * SHORT, 15, State.TRACKED)


@pytest.mark.parametrize("which", [0, 1], ids=["first", "second"])
@pytest.mark.parametrize("factor", [2.0, 0.5], ids=["octave-up", "octave-down"])
def test_s002_a_long_octave_jump_in_quiet_sound_is_dropped(
    factor: float, which: int
) -> None:
    # The jump lasts longer than `creak_min_ms`, where the sound is more than
    # `creak_level_db` under its loudest, with four quiet frames on either side of it: no
    # candidate, so DROPPED. The agreed frames are TRACKED, the quiet ones among them.
    done = run(
        agreed(20, BASE),
        agreed(4, BASE, QUIET),
        jumped(LONG, factor, which, QUIET),
        agreed(4, BASE, QUIET),
        agreed(20, BASE),
    )
    check(done.curve, 0, 24, State.TRACKED)
    check(done.curve, 24, LONG, State.DROPPED)
    check(done.curve, 24 + LONG, 24, State.TRACKED)


@pytest.mark.parametrize("sign", [1, -1], ids=["above", "below"])
def test_s002_a_little_under_tracker_agree_agrees_and_a_little_over_does_not(
    sign: int,
) -> None:
    under = BASE * 2 ** (sign * (TRACKER_AGREE - 0.01) / 12)
    over = BASE * 2 ** (sign * (TRACKER_AGREE + 0.01) / 12)
    done = run(
        agreed(10, BASE),
        Stretch(10, BASE, under),
        agreed(10, BASE),
        Stretch(10, BASE, over),
        agreed(10, BASE),
    )
    check(done.curve, 0, 30, State.TRACKED)
    check(done.curve, 30, 10, State.DROPPED)
    check(done.curve, 40, 10, State.TRACKED)


@pytest.mark.parametrize(
    ("a", "b"), [(100.0, 200.0), (200.0, 100.0)], ids=["below", "above"]
)
def test_s002_a_difference_of_exactly_tracker_agree_is_agreement(
    a: float, b: float
) -> None:
    # The frequencies a semitone apart are no exact numbers of floating point, and those
    # an octave apart are. So `tracker_agree` is set to 12 here: 100 Hz and 200 Hz differ
    # by exactly that, however the difference is worked out. The stretch is too short to
    # be creak, whatever the ratio of the two.
    done = run(
        agreed(15, 150.0),
        Stretch(SHORT, a, b),
        agreed(15, 150.0),
        params=Params(tracker_agree=12.0),
    )
    check(done.curve, 0, 30 + SHORT, State.TRACKED)


# --- Statement 3: `track` --------------------------------------------------------------------


def broken(frames: int, who: str, gain: float = LOUD) -> Stretch:
    """A stretch in which the voicing has broken: one or both trackers read nothing."""
    a = TONE_HZ if who == "second" else NONE
    b = TONE_HZ if who == "first" else NONE
    return Stretch(frames, a, b, gain)


# The higher of the two readings where their ratio matters. 105 Hz is `creak_ratio` of it
# whether the two are compared as frequencies or through their logarithms, so that the test
# of exactly `creak_ratio` turns on no rounding. (200 Hz and 120 Hz would: the difference
# of their logarithms is not the logarithm of 0.6 in floating point.)
RATIO_HZ = 175.0


def halved(frames: int, factor: float, which: int) -> Stretch:
    """A stretch in which tracker `which` reads `factor` of what the other reads."""
    read = [RATIO_HZ, RATIO_HZ]
    read[which] = RATIO_HZ * factor
    return Stretch(frames, read[0], read[1])


@pytest.mark.parametrize("frames", [CREAK_FRAMES, LONG])
@pytest.mark.parametrize("who", ["both", "first", "second"])
def test_s003_voicing_that_breaks_after_tracked_voice_is_creak(
    who: str, frames: int
) -> None:
    # `who` names the tracker that loses the voice. Loud throughout, and the break comes
    # straight after tracked frames.
    done = run(agreed(20), broken(frames, who), agreed(20))
    check(done.curve, 0, 20, State.TRACKED)
    check(done.curve, 20, frames, State.CREAK)
    check(done.curve, 20 + frames, 20, State.TRACKED)


@pytest.mark.parametrize("which", [0, 1], ids=["first", "second"])
@pytest.mark.parametrize("factor", [CREAK_RATIO, 0.5], ids=["at-ratio", "half"])
def test_s003_one_tracker_at_creak_ratio_of_the_other_or_less_is_creak(
    factor: float, which: int
) -> None:
    done = run(agreed(20), halved(CREAK_FRAMES, factor, which), agreed(20))
    check(done.curve, 0, 20, State.TRACKED)
    check(done.curve, 20, CREAK_FRAMES, State.CREAK)
    check(done.curve, 20 + CREAK_FRAMES, 20, State.TRACKED)


def test_s003_a_ratio_a_little_over_creak_ratio_is_dropped_and_not_creak() -> None:
    done = run(agreed(20), halved(LONG, CREAK_RATIO + 0.02, 1), agreed(20))
    check(done.curve, 20, LONG, State.DROPPED)


@pytest.mark.parametrize("who", ["both", "first", "second"])
def test_s003_a_break_one_frame_short_of_creak_min_ms_is_not_creak(who: str) -> None:
    done = run(agreed(20), broken(SHORT, who), agreed(20))
    check(done.curve, 0, 20, State.TRACKED)
    check(done.curve, 20, SHORT, State.UNVOICED)
    check(done.curve, 20 + SHORT, 20, State.TRACKED)


def test_s003_a_ratio_one_frame_short_of_creak_min_ms_is_not_creak() -> None:
    done = run(agreed(20), halved(SHORT, 0.5, 0), agreed(20))
    check(done.curve, 20, SHORT, State.DROPPED)


@pytest.mark.parametrize("first", ["break", "ratio"])
def test_s003_a_run_of_candidates_of_both_kinds_is_one_stretch_of_creak(
    first: str,
) -> None:
    parts = [broken(1, "both"), halved(SHORT, 0.5, 0)]
    if first == "ratio":
        parts.reverse()
    done = run(agreed(20), *parts, agreed(20))
    check(done.curve, 0, 20, State.TRACKED)
    check(done.curve, 20, CREAK_FRAMES, State.CREAK)
    check(done.curve, 20 + CREAK_FRAMES, 20, State.TRACKED)


def test_s003_a_break_in_sound_within_creak_level_db_is_creak() -> None:
    # Half of `creak_level_db` under the loudest, with the voice about it loud.
    done = run(agreed(20), broken(LONG, "both", SOFT), agreed(20))
    check(done.curve, 20, LONG, State.CREAK)


def test_s003_the_ratio_makes_creak_before_any_tracked_voice() -> None:
    # Only the breaking of voicing needs voice before it. The first frame, which has half
    # its sound before the start, is not asked about.
    done = run(halved(LONG, 0.5, 0), agreed(20))
    check(done.curve, 1, LONG - 1, State.CREAK)
    check(done.curve, LONG, 20, State.TRACKED)


@pytest.mark.parametrize("gain", [QUIET, SILENT], ids=["quiet", "silent"])
def test_s003_a_quiet_gap_of_the_same_length_is_unvoiced(gain: float) -> None:
    # As long as a stretch that is creak where it is loud, and more than `creak_level_db`
    # under the loudest: no candidate inside it. Its edges are not asked about.
    done = run(agreed(20), broken(LONG, "both", gain), agreed(20))
    check(done.curve, 0, 20, State.TRACKED)
    check(done.curve, 20 + GUARD, LONG - 2 * GUARD, State.UNVOICED)
    check(done.curve, 20 + LONG, 20, State.TRACKED)
    level = done.curve.level_db
    loudest = level[: 40 + LONG].max()
    assert loudest < 0, "the level is in dB below full scale"
    assert (level[20 + GUARD : 20 + LONG - GUARD] < loudest - CREAK_LEVEL_DB).all()
    assert (level[GUARD : 20 - GUARD] >= loudest - 1).all()


@pytest.mark.parametrize("who", ["both", "first", "second"])
def test_s003_a_loud_stretch_without_a_reading_before_any_voice_is_not_creak(
    who: str,
) -> None:
    # As the `sh` that opens a syllable: loud, and voicing that never began has not broken.
    done = run(broken(LONG, who), agreed(20))
    check(done.curve, 0, LONG, State.UNVOICED)
    check(done.curve, LONG, 20, State.TRACKED)


def test_s003_a_loud_break_after_a_quiet_gap_is_not_creak() -> None:
    # The silent frames are no candidates, and stand between the tracked voice and the
    # loud frames without a reading.
    done = run(
        agreed(20),
        broken(LONG, "both", SILENT),
        broken(LONG, "both"),
        agreed(20),
    )
    check(done.curve, 20 + LONG, LONG, State.UNVOICED)


def test_s003_a_break_after_dropped_frames_that_are_no_candidates_is_not_creak() -> (
    None
):
    # Three semitones apart is dropped, and is far from `creak_ratio`: something other
    # than candidates stands between the tracked voice and the break.
    apart = Stretch(5, TONE_HZ, TONE_HZ * 2 ** (3 / 12))
    done = run(agreed(20), apart, broken(LONG, "both"), agreed(20))
    check(done.curve, 20, 5, State.DROPPED)
    check(done.curve, 25, LONG, State.UNVOICED)


# --- Statement 3: `mark_creak` ---------------------------------------------------------------


@dataclass(frozen=True)
class Frames:
    """A number of frames of a curve made by hand: the two readings and the level. `state`
    is what the curve holds there before `mark_creak`, where that is not what the two
    readings alone give."""

    count: int
    a: float
    b: float
    level: float
    state: State | None = None


def state_of_readings(a: float, b: float) -> State:
    if math.isnan(a) or math.isnan(b):
        return State.UNVOICED
    apart = abs(12 * math.log2(a / b))
    return State.TRACKED if apart <= TRACKER_AGREE else State.DROPPED


def made(*parts: Frames) -> Curve:
    a = np.concatenate([np.full(p.count, p.a) for p in parts])
    b = np.concatenate([np.full(p.count, p.b) for p in parts])
    level = np.concatenate([np.full(p.count, p.level) for p in parts])
    state = np.concatenate(
        [
            np.full(
                p.count,
                p.state if p.state is not None else state_of_readings(p.a, p.b),
                dtype=np.uint8,
            )
            for p in parts
        ]
    )
    hz = np.where(state == State.TRACKED, np.sqrt(a * b), np.nan)
    return Curve(FRAME_MS, hz, state, level, np.stack([a, b]))


def marked(curve: Curve, first: int, last: int) -> Curve:
    """`mark_creak`, on a copy, held to what it never changes: the readings, the levels,
    and the value and state of every frame outside `first` to `last`."""
    copy = Curve(
        curve.frame_ms,
        curve.hz.copy(),
        curve.state.copy(),
        curve.level_db.copy(),
        curve.readings.copy(),
    )
    found = pitch.mark_creak(copy, first, last)
    assert found.frame_ms == curve.frame_ms
    np.testing.assert_array_equal(found.readings, curve.readings)
    np.testing.assert_array_equal(found.level_db, curve.level_db)
    outside = np.ones(len(curve.state), dtype=bool)
    outside[first : last + 1] = False
    np.testing.assert_array_equal(found.state[outside], curve.state[outside])
    np.testing.assert_array_equal(found.hz[outside], curve.hz[outside])
    return found


def test_s003_mark_creak_marks_a_part_by_the_parts_own_loudest() -> None:
    # Frames 0 to 19 are loud. The part, frames 20 to 34, is a quiet syllable: its break
    # is far under the whole's loudest and close to its own. The frames outside hold what
    # the rule would not give them, so that a marking of them would be seen.
    loud, soft = -10.0, -30.0
    under = soft - 4.0
    assert under < loud - CREAK_LEVEL_DB
    curve = made(
        Frames(8, 200.0, 200.0, loud),
        Frames(6, NONE, NONE, loud),  # would be creak, and is not marked so
        Frames(6, 200.0, 200.0, loud, State.CREAK),  # would be tracked
        Frames(5, 200.0, 200.0, soft),
        Frames(5, NONE, NONE, under),
        Frames(5, 200.0, 200.0, soft),
        Frames(6, NONE, NONE, loud),  # would be creak
        Frames(4, 200.0, 200.0, loud, State.CREAK),
    )
    found = marked(curve, 20, 34)
    check(found, 20, 5, State.TRACKED)
    check(found, 25, 5, State.CREAK)
    check(found, 30, 5, State.TRACKED)


@pytest.mark.parametrize("kind", ["break", "ratio"])
@pytest.mark.parametrize(
    ("below", "expected"),
    [(CREAK_LEVEL_DB, "creak"), (CREAK_LEVEL_DB + 0.001, "not")],
    ids=["at-the-level", "just-under-it"],
)
def test_s003_a_level_exactly_creak_level_db_under_the_loudest_is_within_it(
    below: float, expected: str, kind: str
) -> None:
    loudest = -20.0
    a, b = (NONE, NONE) if kind == "break" else (100.0, 200.0)
    curve = made(
        Frames(10, 200.0, 200.0, loudest),
        Frames(CREAK_FRAMES, a, b, loudest - below),
        Frames(10, 200.0, 200.0, loudest),
    )
    found = marked(curve, 0, len(curve.state) - 1)
    other = State.UNVOICED if kind == "break" else State.DROPPED
    check(found, 10, CREAK_FRAMES, State.CREAK if expected == "creak" else other)


@pytest.mark.parametrize(
    ("frames", "state"),
    [(CREAK_FRAMES, State.CREAK), (SHORT, State.UNVOICED)],
    ids=["at-creak_min_ms", "one-frame-short"],
)
def test_s003_mark_creak_counts_the_frames_up_to_last_itself(
    frames: int, state: State
) -> None:
    # The break ends the part, and its last frame is `last`.
    curve = made(Frames(10, 200.0, 200.0, -20.0), Frames(frames, NONE, NONE, -20.0))
    found = marked(curve, 0, len(curve.state) - 1)
    check(found, 0, 10, State.TRACKED)
    check(found, 10, frames, state)


@pytest.mark.parametrize("which", [0, 1], ids=["first", "second"])
def test_s003_mark_creak_takes_a_ratio_of_exactly_creak_ratio(which: int) -> None:
    read = [RATIO_HZ, RATIO_HZ]
    read[which] = RATIO_HZ * CREAK_RATIO
    curve = made(
        Frames(10, 200.0, 200.0, -20.0),
        Frames(CREAK_FRAMES, read[0], read[1], -20.0),
        Frames(10, 200.0, 200.0, -20.0),
    )
    found = marked(curve, 0, len(curve.state) - 1)
    check(found, 10, CREAK_FRAMES, State.CREAK)


def test_s003_voice_outside_the_part_does_not_make_a_break_in_it_creak() -> None:
    # The part begins where the break does, so no tracked frame of this stretch comes
    # before it. The curve had it as creak, marked over the whole sound.
    curve = made(
        Frames(10, 200.0, 200.0, -20.0),
        Frames(LONG, NONE, NONE, -20.0, State.CREAK),
        Frames(10, 200.0, 200.0, -20.0),
    )
    found = marked(curve, 10, len(curve.state) - 1)
    check(found, 10, LONG, State.UNVOICED)
    check(found, 10 + LONG, 10, State.TRACKED)


def test_s003_mark_creak_marks_the_part_afresh() -> None:
    # The part begins inside a run that was creak, and takes too little of it for that:
    # those frames are dropped, and the ones before stay as they were. An agreed frame of
    # the part that was held as creak has its value again.
    curve = made(
        Frames(10, 200.0, 200.0, -20.0),
        Frames(LONG, 100.0, 200.0, -20.0, State.CREAK),
        Frames(10, 200.0, 200.0, -20.0, State.CREAK),
    )
    first = 10 + LONG - SHORT
    found = marked(curve, first, len(curve.state) - 1)
    check(found, first, SHORT, State.DROPPED)
    check(found, 10 + LONG, 10, State.TRACKED)


# --- What the review found no test to hold ---------------------------------------------------


def test_s001_the_loaded_pair_is_two_trackers_and_not_one_twice() -> None:
    # File 06 section 4.5: "Two trackers that must agree". Two unrelated methods differ by
    # some amount at nearly every frame, so their readings of one glide are equal at most
    # here and there. One method in both places gives the same numbers throughout.
    glide = GLIDES["up"]
    with time_limit():
        first, second = (
            tracker(glide.audio(), glide.search, FRAME_MS) for tracker in loaded_pair()
        )
        at_ms = np.arange(len(first)) * FRAME_MS
        inner = (at_ms >= EDGE_MS) & (at_ms <= glide.seconds * 1000 - EDGE_MS)
        assert first.shape == second.shape
        assert np.mean(first[inner] != second[inner]) > 0.5


# An octave in a quarter of a second, 48 semitones a second.
FAST_GLIDES = {
    "up": Glide(150.0, 300.0, 0.25, 48_000, Range(90.0, 400.0)),
    "down": Glide(300.0, 150.0, 0.25, 48_000, Range(90.0, 400.0)),
}


@pytest.mark.parametrize("name", FAST_GLIDES)
def test_s001_track_follows_an_octave_in_a_quarter_of_a_second(name: str) -> None:
    glide = FAST_GLIDES[name]
    with time_limit():
        curve = pitch.track(glide.audio(), glide.search, trackers=loaded_pair())
        check_frame_count(len(curve.state), glide, FRAME_MS)
        inner = check_against_truth(curve.hz, glide, FRAME_MS, "the curve")
        assert (curve.state[inner] == State.TRACKED).all()


def curve_of(
    a: np.ndarray, b: np.ndarray, search: Range, frame_ms: float = FRAME_MS
) -> Curve:
    """`track` on a steady loud tone of as many frames of `frame_ms` as there are readings,
    with two trackers that read `a` and `b`. Unlike `run`, it asks nothing of what the curve
    keeps of the readings."""
    step = round(frame_ms * RATE / 1000)
    samples = len(a) * step + step // 2
    wave = 0.5 * voice(np.full(samples, TONE_HZ), RATE)
    return pitch.track(
        Audio(wave.astype(np.float32), RATE),
        search,
        Params(frame_ms=frame_ms),
        trackers=(scripted(a), scripted(b)),
    )


def test_s002_a_reading_outside_the_range_is_no_reading() -> None:
    # Under statement 2, since it is about which frames keep a reading. A reading over
    # `high_hz` or under `low_hz` is none, in the curve and in `readings`, and the other
    # tracker's is kept. The bounds are inside. The pairs with one reading outside are
    # close enough to agree, so that a range that is not looked at gives a tracked frame.
    # They all come before any tracked voice and are far from `creak_ratio`, so that no
    # rule of creak has a say in their state.
    low, high = 100.0, 400.0
    outside = [
        (high + 1, high - 1),
        (high - 1, high + 1),
        (low - 1, low + 1),
        (low + 1, low - 1),
    ]
    bounds = [(low, low), (high, high)]
    each = 5
    a, b = (
        np.repeat([pair[which] for pair in outside + bounds], each) for which in (0, 1)
    )
    curve = curve_of(a, b, Range(low, high))

    for which, made_to_read in enumerate((a, b)):
        kept = np.where(
            (made_to_read >= low) & (made_to_read <= high), made_to_read, np.nan
        )
        np.testing.assert_array_equal(curve.readings[which][: len(a)], kept)
    unkept = len(outside) * each
    assert (curve.state[:unkept] == State.UNVOICED).all()
    assert np.isnan(curve.hz[:unkept]).all()
    assert (curve.state[unkept : len(a)] == State.TRACKED).all()
    np.testing.assert_allclose(curve.hz[unkept : len(a)], a[unkept:], rtol=1e-9)


# --- Creak's length is time, at other values of `frame_ms` -----------------------------------


def frames_that_last(milliseconds: float, frame_ms: float) -> int:
    """The fewest frames of `frame_ms` that last this long, a run of n frames lasting n
    times `frame_ms`."""
    return math.ceil(milliseconds / frame_ms - 1e-9)


# A break of the voicing one frame short of `creak_min_ms`, and the shortest that lasts it.
# At 20 ms no run lasts exactly 30 ms: the shortest that is long enough lasts 40.
LENGTHS = [
    pytest.param(frame_ms, short, state, id=f"{frame_ms:g}ms-{state.name}")
    for frame_ms in (5.0, 20.0)
    for short, state in ((1, State.UNVOICED), (0, State.CREAK))
]


@pytest.mark.parametrize(("frame_ms", "short", "state"), LENGTHS)
def test_s003_track_measures_a_stretch_of_creak_in_time(
    frame_ms: float, short: int, state: State
) -> None:
    frames = frames_that_last(CREAK_MIN_MS, frame_ms) - short
    read = np.concatenate(
        [np.full(20, TONE_HZ), np.full(frames, NONE), np.full(20, TONE_HZ)]
    )
    curve = curve_of(read, read, Range(60.0, 600.0), frame_ms)
    assert curve.frame_ms == frame_ms
    check(curve, 0, 20, State.TRACKED)
    check(curve, 20, frames, state)
    check(curve, 20 + frames, 20, State.TRACKED)


@pytest.mark.parametrize(("frame_ms", "short", "state"), LENGTHS)
def test_s003_mark_creak_measures_a_stretch_of_creak_in_time(
    frame_ms: float, short: int, state: State
) -> None:
    frames = frames_that_last(CREAK_MIN_MS, frame_ms) - short
    curve = dataclasses.replace(
        made(
            Frames(20, 200.0, 200.0, -20.0),
            Frames(frames, NONE, NONE, -20.0),
            Frames(20, 200.0, 200.0, -20.0),
        ),
        frame_ms=frame_ms,
    )
    found = pitch.mark_creak(curve, 0, len(curve.state) - 1, Params(frame_ms=frame_ms))
    check(found, 0, 20, State.TRACKED)
    check(found, 20, frames, state)
    check(found, 20 + frames, 20, State.TRACKED)
