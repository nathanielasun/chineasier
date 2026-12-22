"""Pitch: `track(audio, range)`, the pure function of file 06 section 3.2 that gives the curve
every later judgement is made on, for a learner's answer and for a reference clip alike
(file 05 section 4.5).

Two trackers of unrelated methods read the sound. Where they agree the curve has a value,
where they differ the instant is thrown out, and where the voice breaks into a low rattle
the stretch is marked as creak (file 06 section 4.5).
"""

from __future__ import annotations

import enum
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray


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
