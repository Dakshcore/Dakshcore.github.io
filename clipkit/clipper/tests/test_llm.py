import urllib.error

import pytest

from clipper import llm
from clipper.config import Config


@pytest.fixture(autouse=True)
def clear():
    llm.reset()


def cfg(**kw):
    base = dict(llm_backend="local", ollama_url="http://x", local_model="llama3.2")
    base.update(kw)
    return Config(**base)


def test_parses_clean_json():
    parsed = llm.parse_reply('{"hook": 7, "standalone": 5, "title": "T", '
                             '"description": "D", "hashtags": ["#a", "#b", "#c"]}')
    assert parsed["hook"] == 7 and parsed["standalone"] == 5


def test_parses_json_wrapped_in_prose():
    parsed = llm.parse_reply('Sure! here you go:\n{"hook": 3, "standalone": 9, "title": "T", '
                             '"description": "D", "hashtags": ["#a", "#b", "#c"]}\nDone.')
    assert parsed["hook"] == 3


def test_clamps_out_of_range():
    parsed = llm.parse_reply('{"hook": 42, "standalone": -7, "title": "T", '
                             '"description": "", "hashtags": ["#a", "#b", "#c"]}')
    assert parsed["hook"] == 10 and parsed["standalone"] == 0


def test_hashtags_are_repaired():
    parsed = llm.parse_reply('{"hook": 5, "standalone": 5, "title": "T", '
                             '"description": "", "hashtags": ["clips"]}')
    assert all(t.startswith("#") for t in parsed["hashtags"])
    assert len(parsed["hashtags"]) == 3


@pytest.mark.parametrize("reply", ["", "no braces", "{broken", '{"hook": "x", "standalone": 5}'])
def test_garbage_is_none(reply):
    assert llm.parse_reply(reply) is None


def test_unreachable_ollama_falls_back(monkeypatch):
    def boom(*a, **k):
        raise urllib.error.URLError("refused")
    monkeypatch.setattr(llm, "_post", boom)
    assert llm.rate("some text here", cfg()) is None
    assert 0.0 <= llm.text_score(None, "some text here") <= 1.0


def test_missing_model_404_is_none(monkeypatch):
    def boom(*a, **k):
        raise urllib.error.HTTPError("u", 404, "not found", {}, None)
    monkeypatch.setattr(llm, "_post", boom)
    assert llm.rate("text", cfg()) is None


def test_400_drops_think_and_retries(monkeypatch):
    seen = []

    def flaky(url, payload, timeout):
        seen.append("think" in payload)
        if "think" in payload:
            raise urllib.error.HTTPError("u", 400, "bad", {}, None)
        return {"message": {"content": '{"hook": 8, "standalone": 8, "title": "T", '
                                       '"description": "", "hashtags": ["#a", "#b", "#c"]}'}}

    monkeypatch.setattr(llm, "_post", flaky)
    result = llm.rate("a different text", cfg())
    assert seen == [True, False]
    assert result["hook"] == 8
    assert "llama3.2" in llm._rejects_think


def test_circuit_breaker_stops_after_three(monkeypatch):
    calls = []

    def boom(*a, **k):
        calls.append(1)
        raise urllib.error.URLError("refused")
    monkeypatch.setattr(llm, "_post", boom)
    for i in range(6):
        llm.rate(f"text number {i}", cfg())
    assert len(calls) == 3
    assert llm._offline is True


def test_cache_hits_do_not_reprompt(monkeypatch):
    calls = []

    def once(url, payload, timeout):
        calls.append(1)
        return {"message": {"content": '{"hook": 5, "standalone": 5, "title": "T", '
                                       '"description": "", "hashtags": ["#a", "#b", "#c"]}'}}

    monkeypatch.setattr(llm, "_post", once)
    llm.rate("same", cfg())
    llm.rate("same", cfg())
    assert len(calls) == 1


def test_heuristic_penalises_mid_thought_openers():
    fresh = llm.heuristic("Why did the server melt down completely today")
    mid = llm.heuristic("and so then it melted down completely today")
    assert fresh["hook"] > mid["hook"]
