"""The package's own tests of the pitch curve: the parts behind `track`, which the acceptance
tests of unit 06.6 see only from outside. Every sound is made from numbers."""

from __future__ import annotations

import math

import numpy as np
import pytest
from numpy.typing import NDArray

from speech import pitch
from speech.pitch import Audio, Params, Range

Floats = NDArray[np.float64]

RATE = 16_000
NONE = math.nan


def sound(samples: Floats, rate: int = RATE) -> Audio:
    return Audio(samples.astype(np.float32), rate)


def times(seconds: float, rate: int = RATE) -> Floats:
    return np.arange(round(seconds * rate)) / rate


def voice(hz: Floats, rate: int = RATE) -> Floats:
    """A fundamental and four weaker harmonics, as the acceptance tests make theirs."""
    phase = 2 * np.pi * np.cumsum(hz) / rate
    wave = np.zeros(len(hz))
    for number, weight in enumerate((1.0, 0.5, 0.35, 0.25, 0.15), 1):
        wave += weight * np.sin(number * phase)
    wave /= np.abs(wave).max()
    return wave


def steady(hz: float, seconds: float) -> Floats:
    return 0.5 * voice(np.full(round(seconds * RATE), hz))


def silence(seconds: float) -> Floats:
    return np.zeros(round(seconds * RATE))


def semitones(read: Floats, true: Floats | float) -> Floats:
    off: Floats = np.abs(12 * np.log2(read / true))
    return off


# --- The frames --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("samples", "rate", "frame_ms", "count"),
    [
        (0, 16_000, 10.0, 0),
        (1, 16_000, 10.0, 1),
        (160, 16_000, 10.0, 1),  # a frame that would stand on the end is not there
        (161, 16_000, 10.0, 2),
        (44_100, 44_100, 10.0, 100),
        (44_101, 44_100, 10.0, 101),
        (662, 44_100, 5.0, 4),  # the last stands at sample 661.5
        (48_000, 48_000, 0.1, 10_000),
    ],
)
def test_a_frame_stands_at_every_step_before_the_end(
    samples: int, rate: int, frame_ms: float, count: int
) -> None:
    audio = sound(np.zeros(samples), rate)
    at = pitch._frames(audio, frame_ms, rate)
    assert len(at) == count
    assert (at < samples).all()
    # The same frames, whatever rate the sound is then brought to.
    assert len(pitch._frames(audio, frame_ms, RATE)) == count
    assert len(pitch._level_db(audio, frame_ms)) == count


# --- The level ---------------------------------------------------------------------------------


def test_the_level_is_in_db_below_a_steady_1() -> None:
    whole = pitch._level_db(sound(np.ones(8000)), 10.0)
    np.testing.assert_allclose(whole, 0.0, atol=1e-9)  # the ends among them
    half = pitch._level_db(sound(np.full(8000, 0.5)), 10.0)
    np.testing.assert_allclose(half, 20 * math.log10(0.5), atol=1e-9)
    tone = pitch._level_db(sound(np.sin(2 * np.pi * 200 * times(0.5))), 10.0)
    np.testing.assert_allclose(tone[3:-3], 10 * math.log10(0.5), atol=0.05)


def test_silence_has_a_level_that_is_a_number() -> None:
    level = pitch._level_db(sound(np.zeros(1600)), 10.0)
    np.testing.assert_allclose(level, pitch.LEVEL_FLOOR_DB)


def test_the_level_falls_at_once_when_a_voice_stops() -> None:
    wave = np.concatenate([steady(150.0, 0.2), silence(0.2)])
    level = pitch._level_db(sound(wave), 10.0)
    assert level[22] < level[10] - Params().creak_level_db
    assert (level[23:] == pitch.LEVEL_FLOOR_DB).all()


def test_the_level_holds_between_pulses_40_ms_apart() -> None:
    wave = silence(0.4)
    wave[::640] = 1.0
    level = pitch._level_db(sound(wave), 10.0)[4:-4]
    assert level.max() - level.min() < Params().creak_level_db


# --- The one rate ------------------------------------------------------------------------------


@pytest.mark.parametrize("rate", [8_000, 11_025, 22_050, 44_100, 48_000, 96_000])
def test_a_tone_is_brought_to_the_one_rate_in_its_place(rate: int) -> None:
    # The same tone at the same instants: neither weaker nor later.
    hz = 1_000.0
    moved = pitch._at_track_rate(sound(np.sin(2 * np.pi * hz * times(0.3, rate)), rate))
    # As many samples as begin before the sound ends.
    assert len(moved) == math.ceil(round(0.3 * rate) * RATE / rate)
    true = np.sin(2 * np.pi * hz * times(0.3))
    np.testing.assert_allclose(moved[400:4400], true[400:4400], atol=1e-3)


@pytest.mark.parametrize("rate", [44_100, 48_000, 96_000])
def test_what_the_one_rate_cannot_hold_is_taken_away(rate: int) -> None:
    # It would come back as a tone at 16,000 Hz less its own frequency.
    for hz in (8_100.0, 9_000.0, 15_800.0):
        tone = np.sin(2 * np.pi * hz * times(0.3, rate))
        moved = pitch._at_track_rate(sound(tone, rate))
        assert np.abs(moved[400:-400]).max() < 1e-3


def test_a_sound_at_the_one_rate_is_left_as_it_is() -> None:
    wave = steady(200.0, 0.1).astype(np.float32)
    np.testing.assert_array_equal(pitch._at_track_rate(Audio(wave, RATE)), wave)


def test_a_range_holds_a_pitch() -> None:
    for low, high in ((0.0, 400.0), (400.0, 90.0), (200.0, 200.0), (NONE, 200.0)):
        with pytest.raises(ValueError):
            Range(low, high)
