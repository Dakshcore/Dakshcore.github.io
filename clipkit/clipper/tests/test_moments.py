from clipper import moments
from clipper.config import Config
from clipper.transcribe import Transcript, Word


def word(start, end, text="x"):
    return Word(start, end, text)


def test_dead_air_intervals_found():
    words = [word(0, 1), word(9, 10)]
    cuts = moments.dead_air_intervals(words, 0, 10, 0.5)
    assert cuts == [(1.5, 9)]


def test_kept_duration_subtracts_cuts():
    assert moments.kept_duration(0, 10, [(1.5, 9)]) == 2.5


def test_window_dropped_when_trimming_goes_under_floor():
    cfg = Config(dead_air_seconds=0.5, min_clip_seconds=15, window_min_seconds=15, window_max_seconds=60)
    transcript = Transcript(words=[word(0, 0.5), word(16.5, 17.0)],
                            segments=[(0, 0.5, "a"), (16.5, 17.0, "b")])
    assert moments.build(transcript, cfg) == []


def test_window_kept_when_speech_fills_it():
    cfg = Config(dead_air_seconds=0.5, min_clip_seconds=15, window_min_seconds=15, window_max_seconds=60)
    words = [word(i, i + 0.9) for i in range(0, 20)]
    transcript = Transcript(words=words, segments=[(0, 19.9, "speech")])
    windows = moments.build(transcript, cfg)
    assert len(windows) == 1
    assert windows[0].kept >= 15


def test_candidates_respect_bounds():
    segments = [(0, 10, "a"), (10, 20, "b"), (20, 40, "c")]
    spans = moments.candidates(segments, 15, 30)
    assert all(15 <= end - start <= 30 for start, end in spans)


def test_select_returns_best_first():
    cfg = Config(min_score=0.5)
    best = moments.Window(30, 50, [], score=0.8)
    earlier = moments.Window(0, 20, [], score=0.9)
    picked = moments.select([best, earlier], cfg)
    assert [w.score for w in picked] == [0.9, 0.8]


def test_select_drops_overlaps():
    cfg = Config(min_score=0.5)
    low = moments.Window(start=0, end=20, words=[], score=0.9)
    overlapping = moments.Window(start=5, end=25, words=[], score=0.6)
    later = moments.Window(start=30, end=50, words=[], score=0.8)
    picked = moments.select([low, overlapping, later], cfg)
    assert [w.start for w in picked] == [0, 30]


def test_select_honours_limit():
    cfg = Config(min_score=0.5)
    windows = [moments.Window(i * 30, i * 30 + 20, [], score=0.9 - i / 10) for i in range(4)]
    assert len(moments.select(windows, cfg, limit=2)) == 2


def test_select_empty_when_all_below_threshold():
    assert moments.select([moments.Window(0, 20, [], score=0.2)], Config(min_score=0.5)) == []
