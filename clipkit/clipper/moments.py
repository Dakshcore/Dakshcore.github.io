from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Window:
    start: float
    end: float
    words: list
    kept: float = 0.0
    signals: dict = field(default_factory=dict)
    score: float = 0.0
    rated: dict | None = None


def dead_air_intervals(words, start: float, end: float, gap: float) -> list[tuple]:
    cuts, cursor = [], start
    for word in words:
        if word.start > cursor + gap:
            cuts.append((cursor + gap, word.start))
        cursor = max(cursor, word.end)
    if end > cursor + gap:
        cuts.append((cursor + gap, end))
    return cuts


def kept_duration(start: float, end: float, cuts: list[tuple]) -> float:
    return max(0.0, (end - start) - sum(b - a for a, b in cuts))


def candidates(segments, low: float, high: float) -> list[tuple]:
    spans = []
    for i in range(len(segments)):
        for j in range(i, len(segments)):
            start, end = segments[i][0], segments[j][1]
            if end - start < low:
                continue
            if end - start > high:
                break
            spans.append((start, end))
    return spans


def build(transcript, cfg) -> list[Window]:
    windows = []
    for start, end in candidates(transcript.segments, cfg.window_min_seconds, cfg.window_max_seconds):
        words = [w for w in transcript.words if w.start >= start and w.end <= end]
        if not words:
            continue
        kept = kept_duration(start, end, dead_air_intervals(words, start, end, cfg.dead_air_seconds))
        if kept < cfg.min_clip_seconds:
            continue
        windows.append(Window(start=start, end=end, words=words, kept=kept))
    return windows


def select(windows: list[Window], cfg, limit: int | None = None) -> list[Window]:
    chosen: list[Window] = []
    for window in sorted(windows, key=lambda w: w.score, reverse=True):
        if window.score < cfg.min_score:
            break
        if any(window.start < other.end and other.start < window.end for other in chosen):
            continue
        chosen.append(window)
        if limit is not None and len(chosen) >= limit:
            break
    return chosen
