import json

from helpers import make_clip
from publisher import queue


def test_scan_accepts_good_clip(folder):
    clip_id = make_clip(folder, 1)
    clips, rejected = queue.scan(folder)
    assert [c.clip_id for c in clips] == [clip_id]
    assert rejected == []


def test_missing_video_is_rejected(folder):
    clip_id = make_clip(folder, 2)
    (folder / f"{clip_id}.mp4").unlink()
    clips, rejected = queue.scan(folder)
    assert clips == []
    assert rejected[0][1] == "no matching video"


def test_empty_video_is_rejected(folder):
    clip_id = make_clip(folder, 3)
    (folder / f"{clip_id}.mp4").write_bytes(b"")
    assert queue.scan(folder)[0] == []


def test_bad_score_is_rejected(folder):
    clip_id = make_clip(folder, 4)
    path = folder / f"{clip_id}.json"
    data = json.loads(path.read_text())
    data["score"] = 3.0
    path.write_text(json.dumps(data))
    clips, rejected = queue.scan(folder)
    assert clips == []
    assert "score" in rejected[0][1]


def test_short_duration_is_rejected(folder):
    clip_id = make_clip(folder, 5)
    path = folder / f"{clip_id}.json"
    data = json.loads(path.read_text())
    data["duration"] = 8
    path.write_text(json.dumps(data))
    assert "duration" in queue.scan(folder)[1][0][1]


def test_filename_mismatch_is_rejected(folder):
    clip_id = make_clip(folder, 6)
    path = folder / f"{clip_id}.json"
    data = json.loads(path.read_text())
    data["clip_id"] = "twitch_other_000099_ffffff"
    path.write_text(json.dumps(data))
    assert "clip_id" in queue.scan(folder)[1][0][1]


def test_metadata_always_sets_privacy(folder):
    make_clip(folder, 7)
    clip = queue.scan(folder)[0][0]
    meta = queue.metadata(clip, "22", "private")
    assert meta["status"]["privacyStatus"] == "private"
    assert meta["snippet"]["categoryId"] == "22"
    assert "#a" in meta["snippet"]["description"]
