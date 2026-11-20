from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent


@dataclass
class YouTube:
    category_id: str = "22"
    api_daily_upload_limit: int = 100


@dataclass
class Config:
    dry_run: bool = True
    privacy_status: str = "private"
    min_score: float = 0.5
    max_uploads_per_day: int = 5
    min_gap_minutes: int = 60
    retry_failed: bool = False
    poll_seconds: int = 30
    youtube: YouTube = field(default_factory=YouTube)
    out_dir: Path = ROOT.parent / "clipper" / "out"
    state_file: Path = ROOT / "state.json"
    secrets_dir: Path = ROOT / ".secrets"

    def __post_init__(self):
        self.out_dir = Path(self.out_dir)
        self.state_file = Path(self.state_file)
        self.secrets_dir = Path(self.secrets_dir)
        if self.privacy_status not in ("private", "unlisted", "public"):
            raise ValueError("privacy_status must be private, unlisted or public")
        if not 0 <= self.min_score <= 1:
            raise ValueError("min_score must be 0..1")


def load(path=None) -> Config:
    data = {}
    if path is None:
        default = ROOT / "config.yaml"
        if default.is_file():
            data = yaml.safe_load(default.read_text(encoding="utf-8")) or {}
    else:
        p = Path(path)
        if not p.is_file():
            raise FileNotFoundError(f"config not found: {p}")
        data = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    raw_youtube = data.pop("youtube", {}) or {}
    unknown = set(data) - set(Config.__dataclass_fields__)
    if unknown:
        raise ValueError(f"unknown config keys: {sorted(unknown)}")
    return Config(youtube=YouTube(**raw_youtube), **data)
