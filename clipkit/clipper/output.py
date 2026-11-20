from __future__ import annotations

import hashlib
import json
import os
import secrets
import tempfile
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = 1
REQUIRED = {
    "schema_version", "clip_id", "video_file", "created_at", "duration", "source_url",
    "platform", "start_time", "end_time", "score", "transcript", "title", "description", "hashtags",
}


def clip_id(platform: str, tail: str, start: float, salt: str | None = None) -> str:
    """With a salt the id is repeatable, so the same moment is not clipped twice."""
    second = int(round(start))
    if salt is None:
        suffix = secrets.token_hex(3)
    else:
        suffix = hashlib.sha256(f"{salt}|{second}".encode("utf-8")).hexdigest()[:6]
    return f"{platform}_{tail}_{second:06d}_{suffix}"


def validate_sidecar(data) -> list[str]:
    if not isinstance(data, dict):
        return ["sidecar is not an object"]
    problems = []
    missing = sorted(REQUIRED - set(data))
    if missing:
        problems.append(f"missing keys: {', '.join(missing)}")
    extra = sorted(set(data) - REQUIRED)
    if extra:
        problems.append(f"unexpected keys: {', '.join(extra)}")
    if missing:
        return problems
    if data["schema_version"] != SCHEMA_VERSION:
        problems.append(f"schema_version must be {SCHEMA_VERSION}")

    cid = data["clip_id"]
    parts = cid.split("_") if isinstance(cid, str) else []
    if len(parts) < 4:
        problems.append("clip_id must be <platform>_<tail>_<6 digits>_<6 hex>")
    else:
        if not (len(parts[-1]) == 6 and all(c in "0123456789abcdef" for c in parts[-1])):
            problems.append("clip_id suffix must be 6 lowercase hex chars")
        if not (len(parts[-2]) == 6 and parts[-2].isdigit()):
            problems.append("clip_id start field must be 6 digits")
        if data["video_file"] != f"{cid}.mp4":
            problems.append("video_file must be <clip_id>.mp4")

    try:
        created = datetime.fromisoformat(str(data["created_at"]).replace("Z", "+00:00"))
        if created.tzinfo is None:
            problems.append("created_at must be timezone-aware")
    except ValueError:
        problems.append("created_at must be ISO 8601")

    if not isinstance(data["duration"], (int, float)) or not 15 <= data["duration"] <= 60:
        problems.append("duration must be 15..60")
    if data["platform"] not in ("youtube", "twitch", "kick"):
        problems.append("platform must be youtube, twitch or kick")
    if not str(data["source_url"]).startswith("http"):
        problems.append("source_url must be a URL")
    for key in ("start_time", "end_time"):
        if not isinstance(data[key], (int, float)) or data[key] < 0:
            problems.append(f"{key} must be a non-negative number")
    if isinstance(data["start_time"], (int, float)) and isinstance(data["end_time"], (int, float)):
        if data["end_time"] <= data["start_time"]:
            problems.append("end_time must exceed start_time")
    if not isinstance(data["score"], (int, float)) or not 0 <= data["score"] <= 1:
        problems.append("score must be 0..1")
    if not str(data["transcript"]).strip():
        problems.append("transcript must be non-empty")
    if not isinstance(data["title"], str) or not 1 <= len(data["title"]) <= 80:
        problems.append("title must be 1..80 characters")
    if not isinstance(data["description"], str):
        problems.append("description must be a string")
    tags = data["hashtags"]
    if not isinstance(tags, list) or not 3 <= len(tags) <= 5:
        problems.append("hashtags must be 3..5 entries")
    elif not all(isinstance(t, str) and t.startswith("#") and len(t) > 1 for t in tags):
        problems.append("every hashtag must start with #")
    return problems


def sidecar_for(clip: dict) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "clip_id": clip["clip_id"],
        "video_file": clip["video_file"],
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "duration": round(float(clip["duration"]), 3),
        "source_url": clip["source_url"],
        "platform": clip["platform"],
        "start_time": round(float(clip["start_time"]), 3),
        "end_time": round(float(clip["end_time"]), 3),
        "score": round(float(clip["score"]), 4),
        "transcript": clip["transcript"],
        "title": clip["title"][:80],
        "description": clip["description"],
        "hashtags": clip["hashtags"][:5],
    }


def write_sidecar(data: dict, out_dir: Path) -> Path:
    problems = validate_sidecar(data)
    if problems:
        raise ValueError("; ".join(problems))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{data['clip_id']}.json"
    handle, temp = tempfile.mkstemp(dir=out_dir, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(temp, target)
    except Exception:
        Path(temp).unlink(missing_ok=True)
        raise
    return target


def existing(out_dir: Path) -> set[str]:
    return {p.stem for p in out_dir.glob("*.json")} if out_dir.is_dir() else set()
