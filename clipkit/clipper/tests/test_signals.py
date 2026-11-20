import numpy as np

from clipper import signals


def test_spike_floors_on_quiet():
    quiet = np.full(16000, 100, dtype=np.float32)
    audio = signals.Audio(quiet, signals.Audio._db(quiet))
    assert audio.spike(0, 0.5) == 0.0


def test_spike_rises_on_louder_section():
    quiet = np.full(16000, 100, dtype=np.float32)
    loud = np.concatenate([quiet, np.full(8000, 20000, dtype=np.float32)])
    audio = signals.Audio(loud, signals.Audio._db(loud))
    assert audio.spike(1.0, 1.5) > 0.0
    assert 0.0 <= audio.spike(1.0, 1.5) <= 1.0


def test_spike_empty_slice_is_zero():
    audio = signals.Audio(np.zeros(10, dtype=np.float32), -90.0)
    assert audio.spike(100, 200) == 0.0


def test_chat_rate_none_and_scaling():
    assert signals.chat_rate(None, 1.0) is None
    assert signals.chat_rate(1.0, 1.0) == 0.5
    assert signals.chat_rate(9.0, 1.0) == 1.0
    assert signals.chat_rate(0.5, None) == 0.25


def test_wall_span_maps_media_time_to_clock_time():
    # 120 s of media that finished recording at clock time 1000
    assert signals.wall_span(1000.0, 120.0, 30.0, 50.0) == (910.0, 930.0)
