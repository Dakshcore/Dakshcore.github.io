from __future__ import annotations

from datetime import datetime, timedelta

from .clock import PACIFIC


def daily_cap(cfg) -> int:
    return max(0, min(cfg.max_uploads_per_day, cfg.youtube.api_daily_upload_limit))


def uploaded_today(data: dict, clock) -> int:
    today = clock.today()
    count = 0
    for clip in data["clips"].values():
        entry = clip.get("destination", {}).get("youtube", {})
        stamp = entry.get("at")
        if entry.get("status") != "uploaded" or not stamp:
            continue
        if datetime.fromisoformat(stamp).astimezone(PACIFIC).date().isoformat() == today:
            count += 1
    return count


def last_upload(data: dict):
    stamps = [
        datetime.fromisoformat(entry["at"])
        for clip in data["clips"].values()
        for entry in [clip.get("destination", {}).get("youtube", {})]
        if entry.get("status") == "uploaded" and entry.get("at")
    ]
    return max(stamps) if stamps else None


def gap_open(data: dict, cfg, clock):
    last = last_upload(data)
    if last is None:
        return True, ""
    elapsed = clock.now() - last
    needed = timedelta(minutes=cfg.min_gap_minutes)
    if elapsed >= needed:
        return True, ""
    remaining = needed - elapsed
    return False, f"gap {int(remaining.total_seconds() // 60)}m{int(remaining.total_seconds() % 60):02d}s left"
