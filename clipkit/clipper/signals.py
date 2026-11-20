from __future__ import annotations

import io
import subprocess
import wave

import numpy as np

RATE = 16000


class Audio:
    def __init__(self, samples: np.ndarray, baseline: float):
        self.samples = samples
        self.baseline = baseline

    @classmethod
    def from_path(cls, path: str) -> "Audio":
        proc = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", path, "-vn",
             "-ac", "1", "-ar", str(RATE), "-f", "wav", "pipe:1"],
            capture_output=True,
        )
        if proc.returncode != 0:
            raise RuntimeError("audio decode failed")
        with wave.open(io.BytesIO(proc.stdout), "rb") as wav:
            raw = wav.readframes(wav.getnframes())
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        return cls(samples, cls._db(samples))

    @staticmethod
    def _db(block: np.ndarray) -> float:
        if block.size == 0:
            return -90.0
        rms = float(np.sqrt(np.mean(np.square(block))))
        return 20 * np.log10(rms) if rms > 0 else -90.0

    def _slice(self, start: float, end: float) -> np.ndarray:
        a = max(0, int(start * RATE))
        b = min(self.samples.size, int(end * RATE))
        return self.samples[a:b] if b > a else self.samples[:0]

    def spike(self, start: float, end: float) -> float:
        block = self._slice(start, end)
        if block.size == 0:
            return 0.0
        return float(np.clip((self._db(block) - self.baseline) / 12.0, 0.0, 1.0))


def wall_span(media_end: float, media_length: float, start: float, end: float) -> tuple:
    """Clock times for media seconds start..end, given when the media stopped recording."""
    origin = media_end - media_length
    return (origin + start, origin + end)


def chat_rate(rate: float | None, baseline: float | None) -> float | None:
    if rate is None:
        return None
    if not baseline or baseline <= 0:
        return min(1.0, rate / 2.0)
    return max(0.0, min(1.0, rate / (2.0 * baseline)))
