"""Pitch: `track(audio, range)`, the pure function of file 06 section 3.2 that gives the curve
every later judgement is made on, for a learner's answer and for a reference clip alike
(file 05 section 4.5).

Two trackers of unrelated methods read the sound. Where they agree the curve has a value,
where they differ the instant is thrown out, and where the voice breaks into a low rattle
the stretch is marked as creak (file 06 section 4.5).

At the ends of a sound every tracker reads from what sound there is, and finds a voice there
or does not. No frame is left out for being near an end.
"""

from __future__ import annotations

import enum
import math
from collections.abc import Callable
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray

# Both trackers are given the sound at this many samples a second. The pitch model knows no
# other rate, and a voice's harmonics up to 7 kHz are more than pYIN needs.
TRACK_RATE = 16_000


@dataclass(frozen=True)
class Audio:
    """One channel of sound: samples from -1 to 1, and how many there are in a second."""

    samples: NDArray[np.float32]
    rate: int


@dataclass(frozen=True)
class Range:
    """The pitches a tracker searches, in hertz (section 4.5, "Where to look")."""

    low_hz: float
    high_hz: float

    def __post_init__(self) -> None:
        if not 0 < self.low_hz < self.high_hz:
            raise ValueError(f"no pitch lies from {self.low_hz} to {self.high_hz} Hz")


@dataclass(frozen=True)
class Params:
    """The settings of section 4.15 and of file 05 section 4.12 that `track` reads, with their
    starting values as defaults."""

    frame_ms: float = 10.0
    tracker_agree: float = 1.0
    creak_min_ms: float = 30.0
    creak_ratio: float = 0.6
    creak_level_db: float = 12.0


class State(enum.IntEnum):
    # No agreed pitch and no creak: quiet, or a sound made without the voice.
    UNVOICED = 0
    TRACKED = 1  # the two trackers agree, and the curve has a value here
    DROPPED = 2  # the two differ by more than tracker_agree: thrown out
    CREAK = 3  # marked as creak: no value, and evidence of a low pitch


@dataclass(frozen=True)
class Curve:
    """What `track` returns: one entry for each frame, frame i standing at i * frame_ms from the
    start of the sound."""

    frame_ms: float
    hz: NDArray[np.float64]  # the pitch where state is TRACKED, NaN elsewhere
    state: NDArray[np.uint8]  # a State for each frame
    # The sound's level at each frame, in dB below full scale.
    level_db: NDArray[np.float64]
    # Shape (2, frames): what each tracker read, NaN for none.
    readings: NDArray[np.float64]


# A tracker: the sound, the range and the frame step in, and one reading for each frame out, in
# hertz, NaN where it finds no voice. Every tracker answers on the same frames, so the two can be
# compared frame by frame.
Tracker = Callable[[Audio, Range, float], NDArray[np.float64]]


# --- The frames, the level of each, and the one rate -------------------------------------------


def _frames(audio: Audio, frame_ms: float, rate: int) -> NDArray[np.intp]:
    """The frames of a sound, each as the sample that its instant falls in when the sound has
    `rate` samples a second.

    This is the one place that says how many frames a sound has: one at every multiple of
    `frame_ms` that comes before the end of the sound as it was given. It counts in fractions,
    so that no rounding adds a frame, loses one, or puts one past the last sample.
    """
    step = Fraction(frame_ms) * rate / 1000
    count = math.ceil(Fraction(len(audio.samples) * rate, audio.rate) / step)
    return np.array([int(frame * step) for frame in range(count)], dtype=np.intp)


# The level at a frame is that of the 50 ms about it, weighed by a bell (a Hann window). The
# pulses of a creak can lie 40 ms apart, and with this much under it the level half-way between
# two of them is 7 dB under the level at each, which is inside `creak_level_db`. The bell keeps
# a voice that stops from holding the level up for more than two frames after it.
LEVEL_WINDOW_MS = 50.0

# The level given to digital silence, which has none: far under the quietest step of a
# recording of 16 bits, at -96 dB.
LEVEL_FLOOR_DB = -140.0


def _level_db(audio: Audio, frame_ms: float) -> NDArray[np.float64]:
    """The root mean square of the sound about each frame, in dB. A steady 1 is full scale, 0 dB.
    At the ends the mean is taken over the part of the window that the sound fills."""
    at = _frames(audio, frame_ms, audio.rate)
    half = round(LEVEL_WINDOW_MS / 2 * audio.rate / 1000)
    # Without the two zeros that `np.hanning` puts at the ends.
    bell = np.hanning(2 * half + 3)[1:-1]
    power = np.pad(np.square(audio.samples, dtype=np.float64), half)
    # `sum`, and not a matrix product: a product goes through a library that may add up in an
    # order of its own, and the same sound must give the same curve.
    level: NDArray[np.float64] = np.array(
        [(power[i : i + len(bell)] * bell).sum() for i in at]
    )
    weight = np.concatenate(([0.0], np.cumsum(bell)))
    end = np.minimum(len(audio.samples) - at + half, len(bell))
    level /= weight[end] - weight[np.maximum(half - at, 0)]
    return 10 * np.log10(np.maximum(level, 10 ** (LEVEL_FLOOR_DB / 10)))


# The filter that brings a sound to `TRACK_RATE` lets through what lies under this share of the
# highest frequency that both rates can hold, and is down by 80 dB at that frequency.
PASS_SHARE = 0.9
# The Kaiser window's shape and length for 80 dB, from Kaiser's own formulas.
KAISER_BETA = 0.1102 * (80 - 8.7)
KAISER_WIDTH = (80 - 7.95) / 14.36


def _at_track_rate(audio: Audio) -> NDArray[np.float64]:
    """The sound at `TRACK_RATE` samples a second, sample n still standing n / TRACK_RATE
    seconds from the start. Beyond its ends the sound is taken as silent."""
    samples = np.asarray(audio.samples, dtype=np.float64)
    if audio.rate == TRACK_RATE:
        return samples
    shared = math.gcd(audio.rate, TRACK_RATE)
    up, down = TRACK_RATE // shared, audio.rate // shared
    count = -(-len(samples) * up // down)
    # Sample n of the result stands `down * n / up` samples into the sound: a whole number of
    # them, and one of `up` fractions, each of which has weights of its own.
    whole, part = np.divmod(np.arange(count) * down, up)
    # Frequencies here are shares of the sound's own rate.
    top = min(audio.rate, TRACK_RATE) / 2 / audio.rate
    half = math.ceil(KAISER_WIDTH / (top * (1 - PASS_SHARE)) / 2)
    cut = top * (1 + PASS_SHARE) / 2
    offsets = np.arange(-half, half + 1)
    away = offsets - np.arange(up)[:, None] / up
    kaiser = np.i0(KAISER_BETA * np.sqrt(1 - np.square(away / (half + 1))))
    weights = np.sinc(2 * cut * away) * kaiser
    weights /= weights.sum(axis=1, keepdims=True)

    padded = np.pad(samples, half)
    result = np.zeros(count)
    for index in range(len(offsets)):
        result += weights[part, index] * padded[whole + index]
    return result


# --- pYIN --------------------------------------------------------------------------------------

# The threshold under which a trough of the difference function is taken for the period is not
# one number: it is spread from 0 to 1 by a prior, the Beta distribution of 2 and this, whose
# mean is 2 / (2 + THRESHOLD_BETA), here 0.2. An own guess, and a willing one: a higher mean
# finds more voice, and the other tracker guards against what is not voice.
THRESHOLD_BETA = 8.0

# What is left of a threshold's weight for the deepest trough, where none is under it.
NO_TROUGH_SHARE = 0.01

# However well the sound repeats itself, this much is left for the frame being unvoiced all the
# same. Without it one frame that seems certain, and is wrong, would outweigh any number of good
# ones about it: the path would give those up to reach it.
DOUBT = 0.01

# The path runs through pitches this many to the semitone, each voiced or unvoiced.
BINS = 10

# From frame to frame the voicing changes with this probability,
VOICING_CHANGE = 0.01
# and the pitch moves by any interval up to this many semitones a second, the less likely the
# wider it is. An own guess: five times a fall of an octave in a quarter of a second.
MOVE_MAX = 250.0


def pyin(audio: Audio, range: Range, frame_ms: float) -> NDArray[np.float64]:
    """The pYIN tracker (Mauch and Dixon, 2014), on numpy alone.

    For each frame, the lags at which the sound best repeats itself are candidates for its
    period, each with a probability. The readings are the candidates that lie on the likeliest
    path through all the frames.
    """
    sound = _at_track_rate(audio)
    at = _frames(audio, frame_ms, TRACK_RATE)
    # One lag more than the longest period, so that a trough there has both its neighbours.
    longest = math.ceil(TRACK_RATE / range.low_hz) + 1
    weight, hz = _candidates(_normalised_difference(sound, at, longest), range)

    bins = math.ceil(12 * BINS * math.log2(range.high_hz / range.low_hz)) + 1
    frame, _ = found = np.nonzero(weight)
    # The lighter first, since of two candidates in one bin the last written gives the pitch.
    order = np.argsort(weight[found], kind="stable")
    frame, weights, pitches = frame[order], weight[found][order], hz[found][order]
    bin_of = np.rint(12 * BINS * np.log2(pitches / range.low_hz)).astype(np.intp)
    likely = np.zeros((len(at), bins))
    np.add.at(likely, (frame, bin_of), weights)
    pitch = np.full((len(at), bins), np.nan)
    pitch[frame, bin_of] = pitches

    voiced, path = _likeliest_path(likely, round(MOVE_MAX * frame_ms / 1000 * BINS))
    return np.where(voiced, pitch[np.arange(len(at)), path], np.nan)


def _normalised_difference(
    sound: NDArray[np.float64], at: NDArray[np.intp], longest: int
) -> NDArray[np.float64]:
    """YIN's difference function, cumulative mean normalised, of shape (frames, longest + 1):
    how far the sound about each frame is from itself a lag of so many samples later. It is
    near 0 where the lag is a period, and about 1 where the sound does not repeat.

    The sound is compared over as many pairs of samples as the longest lag, so the whole window
    holds two of the longest periods. The pairs of every lag lie evenly about the frame's
    instant. YIN's first form starts them all at one sample, and its reading then stands for an
    instant that moves with the pitch.

    Near the ends of the sound the mean is over the pairs that the sound holds. A lag with
    fewer pairs than it is long is NaN: that is less than two periods of sound.
    """
    difference = np.full((len(at), longest + 1), np.nan)
    difference[:, 0] = 0.0
    for lag in range(1, min(longest, len(sound) - 1) + 1):
        squares = np.square(sound[lag:] - sound[:-lag])
        running = np.concatenate(([0.0], np.cumsum(squares)))
        # Pair j is of the samples j and j + lag, and its middle lies between them.
        first = at - (longest + lag) // 2
        start = np.clip(first, 0, len(squares))
        end = np.clip(first + longest, 0, len(squares))
        enough = end - start >= lag
        start, end = start[enough], end[enough]
        difference[enough, lag] = (running[end] - running[start]) / (end - start)
    mean = np.cumsum(difference, axis=1) / np.maximum(np.arange(longest + 1), 1)
    # Silence is no nearer to itself at one lag than at another.
    normalised: NDArray[np.float64] = np.ones_like(mean)
    np.divide(difference, mean, out=normalised, where=mean != 0)
    return normalised


def _candidates(
    difference: NDArray[np.float64], search: Range
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """The probability that each lag of each frame is the period, and the pitch it stands for.

    YIN takes the first trough that is deeper than a threshold. Here every threshold from 0 to
    1 is tried at once, and a trough has the prior's weight of those that would take it: the
    ones between its own depth and that of the deepest trough before it.
    """
    before, here, after = difference[:, :-2], difference[:, 1:-1], difference[:, 2:]
    trough = (here < before) & (here <= after)
    # The lag is that of the lowest point of the parabola through a trough and its neighbours.
    # The depth is the trough's own: beside a steep edge, as where a voice stops in the middle of
    # the window, the parabola's would be far below any point of the function.
    bend = np.where(trough, before - 2 * here + after, 1.0)
    shift = np.where(trough, (before - after) / (2 * bend), 0.0)
    hz = TRACK_RATE / (np.arange(1, difference.shape[1] - 1) + shift)
    trough &= (hz >= search.low_hz) & (hz <= search.high_hz)

    depth = np.where(trough, np.minimum(here, 1.0), 1.0)
    deepest = np.minimum.accumulate(depth, axis=1)
    earlier = np.pad(deepest[:, :-1], ((0, 0), (1, 0)), constant_values=1.0)
    weight = _prior_under(earlier) - _prior_under(deepest)
    rows = np.arange(len(depth))
    lowest = depth.argmin(axis=1)
    left = _prior_under(depth[rows, lowest]) * NO_TROUGH_SHARE
    weight[rows, lowest] += np.where(trough[rows, lowest], left, 0.0)
    return weight, hz


def _prior_under(threshold: NDArray[np.float64]) -> NDArray[np.float64]:
    """The weight that the prior gives to the thresholds under this one."""
    rest: NDArray[np.float64] = (1 - threshold) ** THRESHOLD_BETA
    return 1 - rest * (1 + THRESHOLD_BETA * threshold)


def _likeliest_path(
    likely: NDArray[np.float64], reach: int
) -> tuple[NDArray[np.bool_], NDArray[np.intp]]:
    """Viterbi's path through the frames: whether each is voiced, and its bin.

    `likely` has the probability of each bin's pitch at each frame. It is believed but for
    `DOUBT`, and what is then left of 1 is the probability that the frame is unvoiced, whatever
    the bin: an unvoiced frame has a bin too, which is where the voice would come back. `reach`
    is how many bins the pitch may move by from a frame to the next.
    """
    frames, bins = likely.shape
    likely = (1 - DOUBT) * likely
    unvoiced = 1 - likely.sum(axis=1, keepdims=True)
    seen = np.stack([np.broadcast_to(unvoiced, likely.shape), likely])
    # A pitch with no candidate is all but impossible, and not wholly, so that its logarithm is
    # a number.
    seen = np.log(np.maximum(seen, np.finfo(np.float64).tiny))
    triangle = reach + 1 - np.abs(np.arange(-reach, reach + 1))
    move = np.log(triangle / triangle.sum())
    voicing = np.log([1 - VOICING_CHANGE, VOICING_CHANGE])

    score = np.zeros((2, bins))
    # Where the best way into each state came from: the voicing, and the bin.
    came_voicing = np.zeros((frames, 2, bins), dtype=np.int8)
    came_bin = np.zeros((frames, 2, bins), dtype=np.int32)
    for frame in range(frames):
        if frame > 0:
            padded = np.pad(score, ((0, 0), (reach, reach)), constant_values=-np.inf)
            moved = sliding_window_view(padded, 2 * reach + 1, axis=1) + move
            step = moved.argmax(axis=2)
            best = np.take_along_axis(moved, step[:, :, None], axis=2)[:, :, 0]
            source = np.arange(bins) + step - reach
            # Row by row: into unvoiced, into voiced.
            changed = best[::-1] + voicing[1] > best + voicing[0]
            score = np.where(changed, best[::-1] + voicing[1], best + voicing[0])
            came_voicing[frame] = np.where(changed, [[1], [0]], [[0], [1]])
            came_bin[frame] = np.where(changed, source[::-1], source)
        score = score + seen[:, frame]

    voiced = np.zeros(frames, dtype=np.bool_)
    path = np.zeros(frames, dtype=np.intp)
    if frames > 0:
        row, at = divmod(int(score.argmax()), bins)
        for frame in range(frames - 1, -1, -1):
            voiced[frame], path[frame] = row, at
            row, at = int(came_voicing[frame, row, at]), int(came_bin[frame, row, at])
    return voiced, path


# --- The pitch model ---------------------------------------------------------------------------


# The model answers once for every 256 samples of its sound, and answer k stands for the instant
# of sample 256 * k: on glides, up and down, to within a quarter of a millisecond.
MODEL_STEP = 256

# The model's answers count as voice from this confidence on. This and the rule for silence are
# its author's, from `core.py` and the README of the package `swift-f0` 0.3.0: where a frame's
# own 256 samples all stay under this peak there is no voice, whatever the confidence, since
# digital silence is nothing the model was taught, and it can answer with voice at random.
MODEL_VOICED = 0.5
MODEL_SILENT = 0.001


def swift_f0(model: Path) -> Tracker:
    """Loads the model file, once, and gives the tracker that runs it."""
    if not model.is_file():
        raise FileNotFoundError(
            f"{model} is missing: bring it with `uv run pipeline fetch` from `pipeline/`"
        )
    # Imported here, so that what tracks nothing does not wait for it or hold it in memory.
    import onnxruntime

    # One thread, on the processor alone: the same sound gives the same curve.
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = 1
    options.inter_op_num_threads = 1
    session = onnxruntime.InferenceSession(
        model, options, providers=["CPUExecutionProvider"]
    )

    def read(audio: Audio, range: Range, frame_ms: float) -> NDArray[np.float64]:
        at = _frames(audio, frame_ms, TRACK_RATE)
        sound = _at_track_rate(audio).astype(np.float32)
        # Silence up to a whole step and for one more, so that one of the model's answers
        # stands at the end of the sound or after it. Without it the last 32 to 48 ms of a voice
        # that runs to the end are not read, and with it 20 at the most.
        steps = -(-len(sound) // MODEL_STEP) + 1
        sound = np.pad(sound, (0, steps * MODEL_STEP - len(sound)))
        # For hands-on test 2: the model's author advises scaling up a recording whose peak is
        # under about -35 dB before the model hears it, and `min_level_db` lets quieter takes
        # through.
        pitch, confidence = session.run(
            ["pitch", "confidence"],
            {
                "audio": sound[None, :],
                "fmin": np.array(range.low_hz, dtype=np.float32),
                "fmax": np.array(range.high_hz, dtype=np.float32),
            },
        )
        peak = np.abs(sound).reshape(steps, MODEL_STEP).max(axis=1)
        voiced = (confidence[0] >= MODEL_VOICED) & (peak >= MODEL_SILENT)
        tone = np.log2(np.where(voiced, pitch[0], np.nan))
        # From the model's steps to the curve's: along a straight line in the logarithm between
        # the two answers about a frame, and none where either is none. A frame that stands on
        # an answer has that one alone.
        before, past = np.divmod(at, MODEL_STEP)
        after = before + (past > 0)
        share = past / MODEL_STEP
        reading: NDArray[np.float64] = 2 ** (
            tone[before] * (1 - share) + tone[after] * share
        )
        return reading

    return read


def load(models: Path) -> tuple[Tracker, Tracker]:
    """The pair that the service tracks with, made from the models folder it is given: SwiftF0
    from `swift_f0.onnx` there, and pYIN."""
    raise NotImplementedError(
        "the runtime that runs the pitch model is not yet decided"
    )


# --- The curve ---------------------------------------------------------------------------------

# The pair that the last call of `load` in this process made.
_loaded: tuple[Tracker, Tracker] | None = None


def track(
    audio: Audio,
    range: Range,
    params: Params = Params(),
    trackers: tuple[Tracker, Tracker] | None = None,
) -> Curve:
    """The pitch curve of a stretch of sound, searched over `range`. Without `trackers` it uses
    the pair that the last call of `load` in this process made, and raises an error that names
    `load` if there was none."""
    pair = _loaded if trackers is None else trackers
    if pair is None:
        raise RuntimeError("no trackers: call `load` first, or pass `trackers`")
    level_db = _level_db(audio, params.frame_ms)
    readings = np.stack([read(audio, range, params.frame_ms) for read in pair])
    if readings.shape != (2, len(level_db)):
        raise ValueError(
            f"readings of shape {readings.shape} for {len(level_db)} frames"
        )
    # A reading outside the range is no reading.
    inside = (readings >= range.low_hz) & (readings <= range.high_hz)
    readings = np.where(inside, readings, np.nan)
    hz, state = _states(readings, level_db, params.frame_ms, params)
    return Curve(params.frame_ms, hz, state, level_db, readings)


def mark_creak(curve: Curve, first: int, last: int, params: Params = Params()) -> Curve:
    """Marks the frames from `first` to `last` afresh, from the curve's own `readings` and
    `level_db`, against the loudest among them, and leaves the frames outside as they were."""
    if not 0 <= first <= last < len(curve.state):
        raise ValueError(f"no frames {first} to {last} in {len(curve.state)}")
    part = slice(first, last + 1)
    hz, state = curve.hz.copy(), curve.state.copy()
    hz[part], state[part] = _states(
        curve.readings[:, part], curve.level_db[part], curve.frame_ms, params
    )
    return replace(curve, hz=hz, state=state)


def _states(
    readings: NDArray[np.float64],
    level_db: NDArray[np.float64],
    frame_ms: float,
    params: Params,
) -> tuple[NDArray[np.float64], NDArray[np.uint8]]:
    """The value and the state of each frame of a stretch, from the two readings and the level
    of each (section 4.5)."""
    both = np.isfinite(readings).all(axis=0)
    apart = np.abs(12 * np.log2(readings[0] / readings[1]))
    agreed = both & (apart <= params.tracker_agree)
    state = np.where(both, State.DROPPED, State.UNVOICED).astype(np.uint8)
    state[agreed] = State.TRACKED
    hz = np.where(agreed, np.sqrt(readings[0] * readings[1]), np.nan)

    # The frames that would be creak if enough of them came together. Two readings that agree
    # are a pitch, whatever their ratio.
    low, high = readings.min(axis=0), readings.max(axis=0)
    halved = ~agreed & (low <= params.creak_ratio * high)
    loud = level_db >= level_db.max(initial=-np.inf) - params.creak_level_db
    start = 0  # the frame after the last that was no candidate
    broke = False  # whether that last one was tracked, so that a voice may have broken
    for frame in range(len(state) + 1):
        ended = frame == len(state)
        if not ended and loud[frame] and (halved[frame] or broke and not both[frame]):
            continue
        if (frame - start) * frame_ms >= params.creak_min_ms:
            state[start:frame] = State.CREAK
        start, broke = frame + 1, not ended and bool(agreed[frame])
    return hz, state
