from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

REQUIRED = {
    "schema_version", "clip_id", "video_file", "created_at", "duration", "source_url",
    "platform", "start_time", "end_time", "score", "transcript", "title", "description", "hashtags",
}


@dataclass(frozen=True)
class Clip:
    clip_id: str
    path: Path
    sidecar: dict

    @property
    def score(self) -> float:
        return float(self.sidecar["score"])

    @property
    def title(self) -> str:
        return self.sidecar["title"]


def problems_for(data: dict, clip_id: str) -> list[str]:
    problems = []
    missing = sorted(REQUIRED - set(data))
    if missing:
        return [f"missing keys: {', '.join(missing)}"]
    if data["schema_version"] != 1:
        problems.append("schema_version must be 1")
    if data["clip_id"] != clip_id:
        problems.append("clip_id does not match the filename")
    if data["video_file"] != f"{clip_id}.mp4":
        problems.append("video_file does not match the filename")
    if not isinstance(data["duration"], (int, float)) or not 15 <= data["duration"] <= 60:
        problems.append("duration must be 15..60")
    if data["platform"] not in ("youtube", "twitch", "kick"):
        problems.append("bad platform")
    if not isinstance(data["score"], (int, float)) or not 0 <= data["score"] <= 1:
        problems.append("score must be 0..1")
    if not isinstance(data["title"], str) or not 1 <= len(data["title"]) <= 80:
        problems.append("title must be 1..80 characters")
    tags = data["hashtags"]
    if not isinstance(tags, list) or not 3 <= len(tags) <= 5:
        problems.append("hashtags must be 3..5")
    elif not all(isinstance(t, str) and t.startswith("#") and len(t) > 1 for t in tags):
        problems.append("hashtags must start with #")
    if not str(data["transcript"]).strip():
        problems.append("transcript is empty")
    return problems


def scan(out_dir: Path):
    if not out_dir.is_dir():
        return [], []
    clips, rejected = [], []
    for sidecar in sorted(out_dir.glob("*.json")):
        clip_id = sidecar.stem
        video = out_dir / f"{clip_id}.mp4"
        if not video.is_file() or video.stat().st_size == 0:
            rejected.append((clip_id, "no matching video"))
            continue
        try:
            data = json.loads(sidecar.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            rejected.append((clip_id, "unreadable sidecar"))
            continue
        problems = problems_for(data, clip_id)
        if problems:
            rejected.append((clip_id, "; ".join(problems)))
            continue
        clips.append(Clip(clip_id=clip_id, path=video, sidecar=data))
    return clips, rejected


def metadata(clip: Clip, category_id: str, privacy: str) -> dict:
    tags = [t.lstrip("#") for t in clip.sidecar["hashtags"]]
    body = clip.sidecar["description"].strip()
    return {
        "snippet": {
            "title": clip.sidecar["title"][:100],
            "description": (body + "\n\n" + " ".join(clip.sidecar["hashtags"])).strip(),
            "tags": tags,
            "categoryId": category_id,
        },
        "status": {"privacyStatus": privacy},
    }
