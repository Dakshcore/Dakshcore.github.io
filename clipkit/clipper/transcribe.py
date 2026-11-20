from __future__ import annotations

import os
import site
import sys
import threading
from dataclasses import dataclass, field

_lock = threading.RLock()
_model = None
_device = "cpu"
_failed_cuda = False


@dataclass
class Word:
    start: float
    end: float
    text: str


@dataclass
class Transcript:
    words: list = field(default_factory=list)
    segments: list = field(default_factory=list)

    @property
    def is_empty(self) -> bool:
        return not self.words


def render_lock() -> threading.RLock:
    return _lock


def device() -> str:
    return _device


def _add_nvidia_dlls() -> None:
    if sys.platform != "win32":
        return
    roots = []
    for getter in (lambda: site.getsitepackages(), lambda: [site.getusersitepackages()]):
        try:
            roots.extend(getter())
        except AttributeError:
            pass
    for root in roots:
        for sub in ("nvidia/cublas/bin", "nvidia/cudnn/bin", "nvidia/cuda_nvrtc/bin"):
            path = os.path.join(root, *sub.split("/"))
            if os.path.isdir(path):
                try:
                    os.add_dll_directory(path)
                except OSError:
                    pass


def _build(device: str):
    from faster_whisper import WhisperModel

    compute = "float16" if device == "cuda" else "int8"
    return WhisperModel("small", device=device, compute_type=compute)


def _get():
    global _model, _device, _failed_cuda
    if _model is not None:
        return _model
    _add_nvidia_dlls()
    if not _failed_cuda:
        try:
            _model = _build("cuda")
            _device = "cuda"
            return _model
        except Exception as exc:
            print(f"[whisper] cuda unavailable at load ({type(exc).__name__}); using CPU")
            _failed_cuda = True
    _model = _build("cpu")
    _device = "cpu"
    return _model


def transcribe(path: str) -> Transcript:
    global _model, _device, _failed_cuda
    with _lock:
        for attempt in (1, 2):
            model = _get()
            try:
                segments, _info = model.transcribe(
                    path, word_timestamps=True, vad_filter=True,
                    vad_parameters={"min_silence_duration_ms": 400},
                    beam_size=5, condition_on_previous_text=False,
                )
                words, segs = [], []
                for seg in segments:
                    seg_words = [Word(w.start, w.end, w.word.strip())
                                 for w in (seg.words or []) if w.word.strip()]
                    if seg_words:
                        segs.append((seg_words[0].start, seg_words[-1].end, seg.text.strip()))
                        words.extend(seg_words)
                return Transcript(words=words, segments=segs)
            except Exception as exc:
                if _device != "cuda" or attempt == 2:
                    raise
                print(f"[whisper] cuda inference failed ({type(exc).__name__}); retrying on CPU")
                _failed_cuda = True
                _model = None
        return Transcript()
