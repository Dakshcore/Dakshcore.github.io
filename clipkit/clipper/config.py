from __future__ import annotations

import importlib
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
DEFAULT_WEIGHTS = {"loudness": 0.3, "chat": 0.3, "text": 0.4}


@dataclass
class Config:
    sources: dict = field(default_factory=dict)
    poll_seconds: int = 30
    segment_seconds: int = 60
    raw_retention_hours: float = 2.0
    weights: dict = field(default_factory=lambda: dict(DEFAULT_WEIGHTS))
    min_score: float = 0.5
    min_clip_seconds: int = 15
    max_clip_seconds: int = 60
    window_min_seconds: int = 15
    window_max_seconds: int = 60
    max_clips_per_pass: int = 1
    dead_air_seconds: float = 0.5
    loudness_lufs: float = -14.0
    caption_style: str = "group"
    facecam_region: list | None = None
    scorer: str = "clipper.scoring:default_score"
    llm_backend: str = "local"
    ollama_url: str = "http://127.0.0.1:11434"
    local_model: str = "llama3.2"
    llm_max_candidates: int = 8
    llm_timeout: float = 60.0
    work_dir: Path = ROOT / "work"
    out_dir: Path = ROOT / "out"
    scorer_fn: object = None

    def __post_init__(self):
        self.work_dir = self._resolve(self.work_dir)
        self.out_dir = self._resolve(self.out_dir)
        if self.caption_style not in ("group", "word"):
            raise ValueError(f"caption_style must be group or word, got {self.caption_style!r}")
        if self.llm_backend not in ("local", "none"):
            raise ValueError(f"llm_backend must be local or none, got {self.llm_backend!r}")
        if not 0 < self.min_score <= 1:
            raise ValueError("min_score must be in (0, 1]")
        if self.min_clip_seconds >= self.max_clip_seconds:
            raise ValueError("min_clip_seconds must be below max_clip_seconds")
        if self.window_max_seconds < self.min_clip_seconds:
            raise ValueError("window_max_seconds must be at least min_clip_seconds")
        if not self.weights:
            raise ValueError("weights may not be empty")
        if self.max_clips_per_pass < 1:
            raise ValueError("max_clips_per_pass must be >= 1")

    @staticmethod
    def _resolve(value) -> Path:
        path = Path(value)
        return path if path.is_absolute() else (ROOT / path).resolve()


def load(path=None) -> Config:
    if path is None:
        default = ROOT / "config.yaml"
        data = yaml.safe_load(default.read_text(encoding="utf-8")) if default.is_file() else {}
    else:
        source = Path(path)
        if not source.is_file():
            raise FileNotFoundError(f"config not found: {source}")
        data = yaml.safe_load(source.read_text(encoding="utf-8"))
    data = data or {}
    if not isinstance(data, dict):
        raise ValueError("config root must be a mapping")
    unknown = set(data) - set(Config.__dataclass_fields__)
    if unknown:
        raise ValueError(f"unknown config keys: {sorted(unknown)}")
    return Config(**data)


def load_scorer(spec: str):
    if ":" not in spec:
        raise ValueError(f"scorer must be 'module:function', got {spec!r}")
    module_name, _, func_name = spec.partition(":")
    module = importlib.import_module(module_name)
    try:
        fn = getattr(module, func_name)
    except AttributeError as exc:
        raise ValueError(f"{module_name} has no attribute {func_name!r}") from exc
    if not callable(fn):
        raise ValueError(f"{spec} is not callable")
    return fn
