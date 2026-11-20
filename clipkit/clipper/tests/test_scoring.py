import pytest

from clipper import config, scoring
from clipper.moments import Window


def w():
    return Window(start=0, end=30, words=[])


@pytest.fixture(autouse=True)
def reset():
    scoring.configure()
    yield
    scoring.configure()


def test_score_stays_in_range():
    for loud in (0, 0.5, 1):
        score = scoring.default_score(w(), {"loudness": loud, "chat": 0.5, "text": 1})
        assert 0.0 <= score <= 1.0


def test_higher_signals_score_higher():
    low = scoring.default_score(w(), {"loudness": 0.1, "chat": 0.1, "text": 0.1})
    high = scoring.default_score(w(), {"loudness": 0.9, "chat": 0.9, "text": 0.9})
    assert high > low


def test_none_signal_donates_weight():
    all_present = scoring.default_score(w(), {"loudness": 1.0, "chat": 0.0, "text": 0.0})
    chat_missing = scoring.default_score(w(), {"loudness": 1.0, "chat": None, "text": 0.0})
    assert chat_missing > all_present
    assert chat_missing == pytest.approx(0.3 / 0.7)


def test_all_missing_is_zero():
    assert scoring.default_score(w(), {"loudness": None, "chat": None, "text": None}) == 0.0


def test_custom_scorer_loads_and_runs():
    fn = config.load_scorer("clipper.scoring:default_score")
    assert callable(fn)
    assert 0.0 <= fn(w(), {"loudness": 1, "chat": 1, "text": 1}) <= 1.0


def test_bad_scorer_specs():
    with pytest.raises(ValueError):
        config.load_scorer("no_colon")
    with pytest.raises(ValueError):
        config.load_scorer("clipper.scoring:does_not_exist")
