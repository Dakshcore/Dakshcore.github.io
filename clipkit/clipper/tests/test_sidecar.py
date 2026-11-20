import pytest

from clipper.output import clip_id, sidecar_for, validate_sidecar


def good():
    cid = clip_id("twitch", "somechannel", 1234.6)
    return sidecar_for({
        "clip_id": cid, "video_file": f"{cid}.mp4", "duration": 27.5,
        "source_url": "https://twitch.tv/somechannel", "platform": "twitch",
        "start_time": 1234.6, "end_time": 1262.1, "score": 0.71,
        "transcript": "hello world", "title": "A title",
        "description": "desc", "hashtags": ["#a", "#b", "#c"],
    })


def test_clip_id_shape():
    cid = clip_id("kick", "abc", 61.4)
    parts = cid.split("_")
    assert parts[0] == "kick"
    assert parts[-2] == "000061"
    assert len(parts[-1]) == 6


def test_valid_sidecar_has_no_problems():
    assert validate_sidecar(good()) == []


@pytest.mark.parametrize("key,value,needle", [
    ("schema_version", 2, "schema_version"),
    ("duration", 61, "duration"),
    ("duration", 4, "duration"),
    ("score", 1.5, "score"),
    ("platform", "vimeo", "platform"),
    ("title", "", "title"),
    ("title", "x" * 81, "title"),
    ("hashtags", ["#a", "#b"], "hashtags"),
    ("hashtags", ["a", "#b", "#c"], "hashtag"),
    ("transcript", "   ", "transcript"),
    ("end_time", 10, "end_time"),
    ("source_url", "notaurl", "source_url"),
])
def test_bad_values_are_reported(key, value, needle):
    data = good()
    data[key] = value
    problems = validate_sidecar(data)
    assert any(needle in p for p in problems)


def test_missing_and_extra_keys():
    data = good()
    del data["title"]
    assert any("missing" in p for p in validate_sidecar(data))
    data = good()
    data["bonus"] = 1
    assert any("unexpected" in p for p in validate_sidecar(data))


def test_video_file_must_match():
    data = good()
    data["video_file"] = "other.mp4"
    assert any("video_file" in p for p in validate_sidecar(data))


def test_clip_id_is_repeatable_with_a_salt():
    first = clip_id("youtube", "abc", 61.4, salt="https://youtu.be/abcdefgh")
    again = clip_id("youtube", "abc", 61.4, salt="https://youtu.be/abcdefgh")
    other = clip_id("youtube", "abc", 61.4, salt="https://youtu.be/zzzzzzzz")
    assert first == again
    assert first != other
    data = good()
    data["clip_id"], data["video_file"] = first, f"{first}.mp4"
    assert validate_sidecar(data) == []
