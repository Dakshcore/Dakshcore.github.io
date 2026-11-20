from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

VERSION = 1


def load(path: Path) -> dict:
    if not path.is_file():
        return {"version": VERSION, "clips": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("version") != VERSION:
        raise ValueError(f"state version {data.get('version')} != {VERSION}")
    data.setdefault("clips", {})
    return data


def save(data: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(temp, path)
    except Exception:
        Path(temp).unlink(missing_ok=True)
        raise


def record(data: dict, clip_id: str, destination: str, **fields) -> None:
    clip = data["clips"].setdefault(clip_id, {"destination": {}})
    entry = clip["destination"].setdefault(destination, {})
    if fields.get("status") == "uploaded":
        entry.pop("detail", None)
        entry.pop("error", None)
    entry.update(fields)


def status_of(data: dict, clip_id: str, destination: str = "youtube") -> str | None:
    return data["clips"].get(clip_id, {}).get("destination", {}).get(destination, {}).get("status")


def record_at(data: dict, clip_id: str, destination: str = "youtube") -> str | None:
    return data["clips"].get(clip_id, {}).get("destination", {}).get(destination, {}).get("at")
