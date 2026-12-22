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
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import numpy as np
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


def pyin(audio: Audio, range: Range, frame_ms: float) -> NDArray[np.float64]:
    """The pYIN tracker (Mauch and Dixon, 2014), on numpy alone."""
    raise NotImplementedError


def swift_f0(model: Path) -> Tracker:
    """Loads the model file, once, and gives the tracker that runs it."""
    raise NotImplementedError


def load(models: Path) -> tuple[Tracker, Tracker]:
    """The pair that the service tracks with, made from the models folder it is given: SwiftF0
    from `swift_f0.onnx` there, and pYIN."""
    raise NotImplementedError


def track(
    audio: Audio,
    range: Range,
    params: Params = Params(),
    trackers: tuple[Tracker, Tracker] | None = None,
) -> Curve:
    """The pitch curve of a stretch of sound, searched over `range`. Without `trackers` it uses
    the pair that the last call of `load` in this process made, and raises an error that names
    `load` if there was none."""
    raise NotImplementedError


def mark_creak(curve: Curve, first: int, last: int, params: Params = Params()) -> Curve:
    """Marks the frames from `first` to `last` afresh, from the curve's own `readings` and
    `level_db`, against the loudest among them, and leaves the frames outside as they were."""
    raise NotImplementedError
