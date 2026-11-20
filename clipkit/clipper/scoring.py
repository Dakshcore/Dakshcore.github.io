from __future__ import annotations

DEFAULT_WEIGHTS = {"loudness": 0.3, "chat": 0.3, "text": 0.4}
_weights = dict(DEFAULT_WEIGHTS)


def configure(weights: dict | None = None) -> None:
    global _weights
    _weights = dict(weights or DEFAULT_WEIGHTS)


def default_score(window, signals: dict) -> float:
    total = used = 0.0
    for name, weight in _weights.items():
        value = signals.get(name)
        if value is None:
            continue
        total += weight * max(0.0, min(1.0, float(value)))
        used += weight
    return 0.0 if used <= 0 else max(0.0, min(1.0, total / used))
