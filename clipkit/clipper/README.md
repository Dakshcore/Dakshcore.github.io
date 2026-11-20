# clipper

Finds the strongest moments in a video or live stream and cuts them into
1080x1920 captioned clips with a JSON sidecar. No paid API: text scoring runs on
a local Ollama model and degrades to a heuristic when it is unavailable.

## Commands

    python -m clipper video https://www.youtube.com/watch?v=...
    python -m clipper watch --minutes 30
    python -m clipper list

## Config keys

weights, min_score, min_clip_seconds, max_clip_seconds, window_min_seconds,
window_max_seconds, max_clips_per_pass, dead_air_seconds, loudness_lufs,
caption_style (group|word), facecam_region, scorer, llm_backend (local|none),
ollama_url, local_model, llm_max_candidates, poll_seconds, segment_seconds,
raw_retention_hours, sources.

## Sidecar schema (version 1, exact)

schema_version, clip_id, video_file, created_at, duration, source_url, platform,
start_time, end_time, score, transcript, title, description, hashtags

clip_id is <platform>_<source tail>_<start seconds, 6 digits>_<6 hex>.
validate_sidecar(dict) returns a list of problems, empty when valid.

## Swapping the scorer

Point scorer at any module:function taking (window, signals) and returning 0..1.
Signals are loudness, chat and text, each 0..1 or None; the default redistributes
the weight of any None.

## Verified

59 tests pass offline with no GPU. Integration pass covers dead-air filtering,
scoring, selection, ASS generation and sidecar validation. A 6 s 1080x1920 MP4
rendered with burned captions via ffmpeg.

## Not verified

Real download and render, detect_layout, loudnorm two-pass, the concat stage,
watch against a live channel, every chat backend.
