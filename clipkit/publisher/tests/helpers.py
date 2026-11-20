import json
from datetime import datetime, timedelta
from pathlib import Path

from publisher.adapters.base import Adapter
from publisher.clock import PACIFIC


class FakeClock:
    def __init__(self, start="2026-11-20T18:00:00+00:00"):
        self._now = datetime.fromisoformat(start)

    def now(self):
        return self._now

    def today(self):
        return self._now.astimezone(PACIFIC).date().isoformat()

    def advance(self, **kwargs):
        self._now += timedelta(**kwargs)


class FakeAdapter(Adapter):
    def __init__(self, fail=False):
        self.calls = []
        self.fail = fail

    def upload(self, path, metadata):
        self.calls.append((str(path), metadata))
        if self.fail:
            raise RuntimeError("network gone")
        return f"remote{len(self.calls)}"

    def status(self, remote_id):
        return {"privacyStatus": "private"}


def make_clip(folder: Path, index: int, score: float = 0.9) -> str:
    clip_id = f"twitch_chan_{index:06d}_abcdef"
    (folder / f"{clip_id}.mp4").write_bytes(b"fake video bytes")
    (folder / f"{clip_id}.json").write_text(json.dumps({
        "schema_version": 1,
        "clip_id": clip_id,
        "video_file": f"{clip_id}.mp4",
        "created_at": "2026-11-20T18:00:00+00:00",
        "duration": 27.0,
        "source_url": "https://twitch.tv/chan",
        "platform": "twitch",
        "start_time": float(index),
        "end_time": float(index) + 27.0,
        "score": score,
        "transcript": "some words were spoken here",
        "title": f"Clip {index}",
        "description": "desc",
        "hashtags": ["#a", "#b", "#c"],
    }), encoding="utf-8")
    return clip_id
