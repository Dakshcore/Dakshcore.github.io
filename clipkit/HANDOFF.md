# Handoff

Two projects, built but never run on real hardware. Treat every file as
reviewed-but-unexecuted.

## What the code does

clipper/ pulls a VOD or live stream, transcribes word-level, scores 15-60 s
windows on loudness/chat/text, and renders the best one as a captioned 1080x1920
clip with a JSON sidecar. publisher/ reads those sidecars and uploads to YouTube
Shorts via the Data API.

## What has been executed

Offline test suite in a browser CPython harness: 59 clipper tests, 20 publisher
tests, green. Plus an integration pass (synthetic transcript through
moments/scoring/select/ASS generation/sidecar validation/publisher decision) and
a 6 s colour render with burned captions via ffmpeg WASM.

## What has never been executed

clipper video end to end, watch, detect_layout (needs OpenCV), loudnorm two-pass,
the concat stage, any real upload.

## First five things to do

1. pip install -r requirements.txt in both. Pins faster-whisper==1.1.1 and
   google-api-python-client==2.149.0 may have moved; bump and note it.
2. pytest -q in each. Confirm the counts.
3. Run clipper video on a 90-second public clip.
4. ffmpeg -filters | grep subtitles  -> decides ASS vs drawtext. Do not guess.
5. Only then watch, with nvidia-smi running.

## Soft spots, in order of likely breakage

- edit._follow emits up to 60 nested if(). If ffmpeg rejects it, raise FACE_STEP
  to 1.0 to halve keyframes.
- force_original_aspect_ratio=increase then crop is wrong on anamorphic pixels.
  Add setsar=1 before the crop if it distorts.
- Kick chat is HTTP polling behind Cloudflare; a 403 silently degrades chat to
  None and shifts weighting. A Pusher websocket would be sturdier.
- ingest.record_segments treats a segment as closed when its successor appears.
  Untested against a real muxer.
- llm.RUBRIC is written for llama3.2. Verify scores spread 3-6 and that the
  three sample transcripts rate in order before trusting ranking.

## Constraints

No secret in code, config or logs. publisher reads clipper/out/ and never writes
there. Official APIs only for upload. videos.insert has its own 100/day bucket
separate from the 10,000-unit pool, resetting midnight Pacific:
https://developers.google.com/youtube/v3/determine_quota_cost (2026-11-12 UTC).
