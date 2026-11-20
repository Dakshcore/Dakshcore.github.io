from __future__ import annotations

from pathlib import Path

from . import edit, llm, moments, output, platforms, scoring, signals, transcribe
from .config import load_scorer


def prepare(cfg) -> None:
    scoring.configure(cfg.weights)
    cfg.scorer_fn = load_scorer(cfg.scorer)


def _scorer(cfg):
    if cfg.scorer_fn is None:
        cfg.scorer_fn = load_scorer(cfg.scorer)
    return cfg.scorer_fn


def _rate(windows, cfg) -> None:
    if cfg.llm_backend == "none":
        return
    ranked = sorted(
        windows,
        key=lambda w: llm.text_score(None, " ".join(x.text for x in w.words)),
        reverse=True,
    )[: cfg.llm_max_candidates]
    for window in ranked:
        window.rated = llm.rate(" ".join(w.text for w in window.words), cfg)


def process(media: Path, source_url: str, platform: str, cfg, offset: float = 0.0,
            chat=None, media_end: float | None = None, session: str = "") -> list[dict]:
    """media_end is the clock time (time.monotonic) at which the media stopped
    recording; it lines chat up with each window. session separates one live
    recording from the next so their clip ids do not collide."""
    with transcribe.render_lock():
        transcript = transcribe.transcribe(str(media))
    if transcript.is_empty:
        return []

    windows = moments.build(transcript, cfg)
    if not windows:
        return []
    _rate(windows, cfg)

    audio = signals.Audio.from_path(str(media))
    chat_baseline = chat.baseline_rate() if chat is not None else None
    use_chat = chat is not None and media_end is not None
    media_length = edit.duration(media) if use_chat else 0.0

    for window in windows:
        window.signals = {
            "loudness": audio.spike(window.start, window.end),
            "chat": signals.chat_rate(
                chat.rate(*signals.wall_span(media_end, media_length, window.start, window.end))
                if use_chat else None,
                chat_baseline,
            ),
            "text": llm.text_score(window.rated, " ".join(w.text for w in window.words)),
        }
        window.score = float(_scorer(cfg)(window, window.signals))

    made = []
    tail = platforms.parse(source_url).tail
    for window in moments.select(windows, cfg, limit=cfg.max_clips_per_pass):
        cid = output.clip_id(platform, tail, window.start + offset, salt=f"{source_url}|{session}")
        if cid in output.existing(cfg.out_dir):
            continue
        final = cfg.out_dir / f"{cid}.mp4"
        cfg.out_dir.mkdir(parents=True, exist_ok=True)
        layout = edit.detect_layout(str(media), window.start, window.end, cfg)
        with transcribe.render_lock():
            length = edit.render(str(media), window, layout, cfg, final)
        if length < cfg.min_clip_seconds:
            final.unlink(missing_ok=True)
            continue
        meta = window.rated or llm.heuristic(" ".join(w.text for w in window.words))
        clip = {
            "clip_id": cid,
            "video_file": f"{cid}.mp4",
            "duration": length,
            "source_url": source_url,
            "platform": platform,
            "start_time": window.start + offset,
            "end_time": window.end + offset,
            "score": window.score,
            "transcript": " ".join(w.text for w in window.words),
            "title": meta["title"],
            "description": meta["description"],
            "hashtags": meta["hashtags"],
        }
        output.write_sidecar(output.sidecar_for(clip), cfg.out_dir)
        made.append({**clip, "layout": layout["mode"]})
    return made
