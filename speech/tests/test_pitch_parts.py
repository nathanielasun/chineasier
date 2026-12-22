"""The package's own tests of the pitch curve: the parts behind `track`, which the acceptance
tests of unit 06.6 see only from outside. Every sound is made from numbers."""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from speech import pitch
from speech.pitch import Audio, Curve, Params, Range, State

Floats = NDArray[np.float64]

RATE = 16_000
VOICES = Range(60.0, 600.0)
NONE = math.nan

# Brought by `uv run pipeline fetch`, from `pipeline/`.
MODELS = Path(__file__).resolve().parents[2] / "data" / "speech" / "models"
MODEL = MODELS / "swift_f0.onnx"


def need_model() -> None:
    if not MODEL.is_file():
        pytest.skip("needs data: data/speech/models/swift_f0.onnx")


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


@pytest.mark.parametrize("rate", [8_000, 22_050, 44_100, 48_000])
def test_pyin_and_track_have_the_same_frames(rate: int) -> None:
    for samples in (0, 1, rate // 100, rate // 100 + 1, rate // 7):
        audio = sound(np.zeros(samples), rate)
        read = pitch.pyin(audio, VOICES, 10.0)
        curve = pitch.track(audio, VOICES, trackers=(pitch.pyin, pitch.pyin))
        assert len(read) == len(curve.state) == len(curve.level_db)
        assert np.isnan(read).all()
        assert (curve.state == State.UNVOICED).all()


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


# --- pYIN --------------------------------------------------------------------------------------

# The glides of the acceptance tests: from, to, seconds and the range searched.
GLIDES = {
    "up": (150.0, 267.0, 0.5, Range(90.0, 400.0)),
    "down": (267.0, 150.0, 0.5, Range(90.0, 400.0)),
    "low-up": (95.0, 170.0, 0.6, Range(60.0, 600.0)),
    "low-down": (170.0, 95.0, 0.6, Range(60.0, 600.0)),
}


@pytest.mark.parametrize("rate", [16_000, 44_100, 48_000])
@pytest.mark.parametrize("frame_ms", [5.0, 10.0, 20.0])
@pytest.mark.parametrize("name", GLIDES)
def test_pyin_follows_a_glide(name: str, frame_ms: float, rate: int) -> None:
    # The step's own limit is half a semitone. A reading that stood for an instant 5 ms away
    # would be a tenth of one off, so that is asked here. All frames are read but those of the
    # first 10 ms, which have less than two periods under them.
    start, end, seconds, search = GLIDES[name]
    wave = 0.5 * voice(start * (end / start) ** (times(seconds, rate) / seconds), rate)
    read = pitch.pyin(sound(wave, rate), search, frame_ms)
    at = np.arange(len(read)) * frame_ms / 1000
    late = at >= 0.01
    assert np.isfinite(read[late & (at <= seconds - 0.01)]).all()
    got = np.isfinite(read)
    true = start * (end / start) ** (at / seconds)
    assert semitones(read[got], true[got]).max() < 0.1


@pytest.mark.parametrize("start", [160.0, 300.0])
def test_pyin_follows_a_fall_of_an_octave_in_a_quarter_of_a_second(
    start: float,
) -> None:
    read = pitch.pyin(
        sound(0.5 * voice(start * 2 ** (-times(0.25) / 0.25))), VOICES, 10.0
    )
    true = start * 2 ** (-np.arange(25) / 25)
    assert semitones(read[2:-1], true[2:-1]).max() < 0.5


@pytest.mark.parametrize("hz", [80.0, 110.0, 150.0, 220.0, 400.0])
def test_pyin_reads_a_voice_between_silences_and_nothing_beside_it(hz: float) -> None:
    # A room is never wholly silent. The voice fills frames 20 to 39.
    room = np.random.default_rng(1).normal(size=9600) * 1e-4
    wave = np.concatenate([silence(0.2), steady(hz, 0.2), silence(0.2)]) + room
    read = pitch.pyin(sound(wave), VOICES, 10.0)
    assert semitones(read[22:38], hz).max() < 0.1
    assert np.isnan(read[:19]).all()
    assert np.isnan(read[42:]).all()


def test_pyin_reads_a_voice_through_noise() -> None:
    noise = np.random.default_rng(2).normal(size=8000)
    wave = steady(120.0, 0.5)
    wave += noise * np.sqrt(np.square(wave).mean()) / 10  # 20 dB under the voice
    read = pitch.pyin(sound(wave), VOICES, 10.0)
    assert semitones(read[1:], 120.0).max() < 0.2


def test_pyin_is_not_misled_by_a_second_harmonic_stronger_than_the_first() -> None:
    at = 2 * np.pi * 130 * times(0.4)
    wave = 0.1 * np.sin(at) + 0.4 * np.sin(2 * at) + 0.2 * np.sin(3 * at)
    read = pitch.pyin(sound(wave), VOICES, 10.0)
    assert semitones(read[1:], 130.0).max() < 0.1


@pytest.mark.parametrize(
    "wave",
    [
        np.zeros(8000),
        np.full(8000, 0.3),
        np.random.default_rng(3).normal(size=8000) * 0.1,
    ],
    ids=["silence", "no-change", "noise"],
)
def test_pyin_reads_nothing_where_nothing_repeats(wave: Floats) -> None:
    assert np.isnan(pitch.pyin(sound(wave), VOICES, 10.0)).all()


def test_pyin_reads_only_pitches_of_the_range() -> None:
    search = Range(150.0, 300.0)
    for hz in (100.0, 151.0, 299.0, 450.0):
        read = pitch.pyin(sound(steady(hz, 0.3)), search, 10.0)
        got = read[np.isfinite(read)]
        assert ((got >= search.low_hz) & (got <= search.high_hz)).all()


def test_a_range_holds_a_pitch() -> None:
    for low, high in ((0.0, 400.0), (400.0, 90.0), (200.0, 200.0), (NONE, 200.0)):
        with pytest.raises(ValueError):
            Range(low, high)


# --- SwiftF0 -----------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def swift() -> pitch.Tracker:
    need_model()
    return pitch.swift_f0(MODEL)


@pytest.mark.parametrize("rate", [16_000, 44_100, 48_000])
def test_swift_f0_reads_stand_for_the_frames_own_instants(
    swift: pitch.Tracker, rate: int
) -> None:
    # The model is off by a little that depends on the pitch, and that is the same on a glide
    # up and on the same glide down. What is left when the two are set against each other is
    # what comes of a reading that stands for an earlier instant or a later one.
    low, high, seconds = 150.0, 300.0, 0.5
    slope = 12 / seconds  # semitones a second
    at = np.arange(50) / 100
    inner = slice(5, 46)
    off = []
    for start, end in ((low, high), (high, low)):
        wave = 0.5 * voice(
            start * (end / start) ** (times(seconds, rate) / seconds), rate
        )
        read = swift(sound(wave, rate), VOICES, 10.0)
        assert len(read) == 50
        error = 12 * np.log2(read / (start * (end / start) ** (at / seconds)))[inner]
        assert np.abs(error).max() < 0.25
        off.append(error.mean())
    late_ms = (off[0] - off[1]) / 2 / slope * 1000
    assert abs(late_ms) < 1.0


def test_swift_f0_is_carried_to_the_frames_along_the_logarithm(
    swift: pitch.Tracker,
) -> None:
    # At 16 ms the frames are the model's own steps, and at 8 ms every other one lies half-way
    # between two. The voice stops and starts again, so that some lie beside a step unread.
    wave = np.concatenate([steady(150.0, 0.2), silence(0.1), steady(220.0, 0.2)])
    steps = swift(sound(wave), VOICES, 16.0)
    halves = swift(sound(wave), VOICES, 8.0)
    np.testing.assert_allclose(halves[::2], steps, rtol=1e-12)
    between = halves[1::2][: len(steps) - 1]
    np.testing.assert_allclose(between, np.sqrt(steps[:-1] * steps[1:]), rtol=1e-12)
    beside = np.isnan(steps[:-1]) != np.isnan(steps[1:])
    assert beside.sum() >= 3
    assert np.isnan(between[beside]).all()


def test_swift_f0_reads_a_voice_up_to_the_end_of_the_sound(
    swift: pitch.Tracker,
) -> None:
    # Whatever part of the model's step the end falls in, and one answer for each frame.
    for samples in range(8000, 8256, 32):
        audio = sound(steady(140.0, samples / RATE))
        read = swift(audio, VOICES, 10.0)
        assert len(read) == len(pitch.pyin(audio, VOICES, 10.0))
        assert semitones(read[2:-2], 140.0).max() < 0.25


@pytest.mark.parametrize("weight", [0.0, 1e-5])
def test_swift_f0_reads_nothing_in_silence(swift: pitch.Tracker, weight: float) -> None:
    # Nor in noise too faint to be a voice. By its confidence alone the model finds voice in
    # both of these when it is searched over all the pitches it knows.
    noise = np.random.default_rng(1).normal(size=16_000) * weight
    for search in (VOICES, Range(46.875, 2093.75)):
        assert np.isnan(swift(sound(noise), search, 10.0)).all()


def test_swift_f0_reads_nothing_where_the_range_is_not_the_models(
    swift: pitch.Tracker,
) -> None:
    audio = sound(steady(200.0, 0.2))
    for search in (Range(20.0, 40.0), Range(3000.0, 4000.0), Range(300.0, 600.0)):
        assert np.isnan(swift(audio, search, 10.0)).all()
    assert semitones(swift(audio, Range(20.0, 4000.0), 10.0)[2:-2], 200.0).max() < 0.25


def test_swift_f0_answers_for_sounds_shorter_than_its_step(
    swift: pitch.Tracker,
) -> None:
    for samples, frames in ((0, 0), (1, 1), (160, 1), (161, 2), (256, 2)):
        assert len(swift(sound(np.full(samples, 0.1)), VOICES, 10.0)) == frames


def test_the_model_is_loaded_once(tmp_path: Path) -> None:
    need_model()
    copy = tmp_path / "swift_f0.onnx"
    shutil.copyfile(MODEL, copy)
    tracker = pitch.swift_f0(copy)
    copy.unlink()
    assert np.isfinite(tracker(sound(steady(200.0, 0.2)), VOICES, 10.0)).any()


# --- The states, and creak ---------------------------------------------------------------------


def reads(*values: float) -> pitch.Tracker:
    return lambda audio, search, frame_ms: np.array(values)


def curve_of(a: list[float], b: list[float]) -> Curve:
    count = len(a)
    return Curve(
        10.0,
        np.full(count, np.nan),
        np.zeros(count, dtype=np.uint8),
        np.full(count, -20.0),
        np.array([a, b]),
    )


def test_a_reading_outside_the_range_is_no_reading() -> None:
    audio = sound(steady(200.0, 0.06))
    a = reads(200.0, 200.0, 59.0, 200.0, math.inf, 200.0)
    b = reads(200.0, 601.0, 200.0, 200.0, 200.0, 0.0)
    curve = pitch.track(audio, VOICES, trackers=(a, b))
    np.testing.assert_array_equal(np.isnan(curve.readings[0]), [0, 0, 1, 0, 1, 0])
    np.testing.assert_array_equal(np.isnan(curve.readings[1]), [0, 1, 0, 0, 0, 1])
    unvoiced, tracked = State.UNVOICED, State.TRACKED
    expected = [tracked, unvoiced, unvoiced, tracked, unvoiced, unvoiced]
    np.testing.assert_array_equal(curve.state, expected)


def test_readings_that_agree_are_a_pitch_and_never_creak() -> None:
    # With settings under which an octave is both agreement and a ratio low enough.
    curve = curve_of([200.0] * 8, [100.0] * 8)
    marked = pitch.mark_creak(curve, 0, 7, Params(tracker_agree=12.0))
    assert (marked.state == State.TRACKED).all()


def test_mark_creak_counts_time_by_the_curves_own_step() -> None:
    # The step in the settings is of a curve still to be made, and here is another one.
    curve = curve_of([200.0, NONE, NONE, NONE], [200.0, NONE, NONE, NONE])
    marked = pitch.mark_creak(curve, 0, 3, Params(frame_ms=1.0))
    assert (marked.state[1:] == State.CREAK).all()


def test_mark_creak_leaves_the_curve_it_is_given_alone() -> None:
    curve = curve_of([200.0, NONE, NONE, NONE], [200.0, NONE, NONE, NONE])
    pitch.mark_creak(curve, 0, 3)
    assert (curve.state == 0).all()
    assert np.isnan(curve.hz).all()


@pytest.mark.parametrize(("first", "last"), [(-1, 2), (0, 4), (3, 2)])
def test_mark_creak_refuses_frames_that_the_curve_does_not_have(
    first: int, last: int
) -> None:
    with pytest.raises(ValueError):
        pitch.mark_creak(curve_of([200.0] * 4, [200.0] * 4), first, last)


# --- `track` -----------------------------------------------------------------------------------


def test_a_tracker_that_answers_on_other_frames_is_refused() -> None:
    audio = sound(steady(200.0, 0.05))
    with pytest.raises(ValueError):
        pitch.track(audio, VOICES, trackers=(reads(200.0), reads(200.0)))
    with pytest.raises(ValueError):
        pitch.track(audio, VOICES, trackers=(pitch.pyin, reads(200.0)))


def test_track_without_a_pair_uses_the_loaded_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    audio = sound(steady(200.0, 0.02))
    monkeypatch.setattr(pitch, "_loaded", None)
    with pytest.raises(RuntimeError, match=r"\bload\b"):
        pitch.track(audio, VOICES)
    monkeypatch.setattr(pitch, "_loaded", (reads(100.0, 100.0), reads(101.0, 101.0)))
    assert (pitch.track(audio, VOICES).readings == [[100.0], [101.0]]).all()


def test_a_voice_that_breaks_into_uneven_pulses_is_creak() -> None:
    need_model()
    # On the real pair: the rattle is loud enough by the level, and unread by the trackers.
    draw: Callable[[float, float], float] = np.random.default_rng(4).uniform
    ring = times(0.02)
    pulse = np.exp(-ring / 0.005) * np.sin(2 * np.pi * 600 * ring)
    rattle, at = silence(0.25), 0.0
    while at < 0.2:
        first = round(at * RATE)
        rattle[first : first + len(pulse)] += pulse
        at += draw(0.75, 1.25) / 45  # 45 pulses a second, more or less
    rattle = 0.5 * rattle[: round(0.2 * RATE)] / np.abs(rattle).max()
    wave = np.concatenate([steady(110.0, 0.2), rattle, steady(100.0, 0.2)])
    pair = (pitch.swift_f0(MODEL), pitch.pyin)
    curve = pitch.track(sound(wave), VOICES, trackers=pair)
    assert (curve.state[2:18] == State.TRACKED).all()
    assert (curve.state[22:38] == State.CREAK).all()
    assert (curve.state[42:58] == State.TRACKED).all()


def test_load_makes_the_pair_and_keeps_it(monkeypatch: pytest.MonkeyPatch) -> None:
    need_model()
    monkeypatch.setattr(pitch, "_loaded", None)
    pair = pitch.load(MODELS)
    assert pitch._loaded is pair
    assert pair[1] is pitch.pyin
    curve = pitch.track(sound(steady(200.0, 0.2)), VOICES)
    assert (curve.state[2:-2] == State.TRACKED).all()


def test_a_missing_model_is_named_with_the_command_that_brings_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(pitch, "_loaded", None)
    with pytest.raises(FileNotFoundError) as raised:
        pitch.load(tmp_path)
    assert str(tmp_path / "swift_f0.onnx") in str(raised.value)
    assert "uv run pipeline fetch" in str(raised.value)
    assert pitch._loaded is None


def python(script: str, *before: str, **places: str) -> str:
    """What a Python of its own prints, with `places` added to its environment."""
    # Without the variable that turns the runtime's telemetry off, were it set here: the test
    # below has to hold without it.
    kept = {k: v for k, v in os.environ.items() if k != "ORT_DISABLE_TELEMETRY"}
    done = subprocess.run(
        [*before, sys.executable, "-c", script, str(MODELS)],
        env=kept | places,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_the_runtime_is_imported_only_when_a_model_is_loaded() -> None:
    script = "import sys; from speech import pitch; print('onnxruntime' in sys.modules)"
    assert python(script).strip() == "False"


TRACK_ONCE = """
import sys
from pathlib import Path
import numpy as np
from speech import pitch

pitch.load(Path(sys.argv[1]))
phase = 2 * np.pi * 200 * np.arange(8000) / 16000
wave = 0.4 * np.sin(phase) + 0.2 * np.sin(2 * phase)
audio = pitch.Audio(wave.astype(np.float32), 16000)
print(int((pitch.track(audio, pitch.Range(60.0, 600.0)).state == 1).sum()))
"""


def test_loading_and_tracking_leave_nothing_in_the_home_folder(tmp_path: Path) -> None:
    need_model()
    # A guard for the day `onnxruntime` is raised past 1.28.0. From 1.29.0 its official builds
    # for macOS send telemetry to its maker, and when they start they write an identifier of
    # the device and a queue of events in the home folder. Nothing of the program may call the
    # network, so a runtime that does so must fail here, before anyone runs it for real. Its
    # network is denied, so that the test itself sends nothing.
    denied = "(version 1)(allow default)(deny network*)"
    home = tmp_path / "home"
    home.mkdir()
    printed = python(
        TRACK_ONCE,
        "sandbox-exec",
        "-p",
        denied,
        HOME=str(home),
        CFFIXED_USER_HOME=str(home),
    )
    assert int(printed) > 40  # of 50 frames
    assert list(home.rglob("*")) == []
