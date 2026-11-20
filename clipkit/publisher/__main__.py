from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

from . import config, limits, queue, state
from .clock import Clock

ROOT = Path(__file__).resolve().parent


def _decide(clips, data, cfg, clock):
    eligible, skipped = [], []
    cap = limits.daily_cap(cfg)
    used = limits.uploaded_today(data, clock)
    for clip in clips:
        status = state.status_of(data, clip.clip_id)
        if status == "uploaded":
            skipped.append((clip, "already uploaded"))
        elif status == "pending" and not cfg.retry_failed:
            skipped.append((clip, "interrupted during upload; check the channel before retrying"))
        elif status == "failed" and not cfg.retry_failed:
            skipped.append((clip, "failed earlier; retry_failed is off"))
        elif clip.score < cfg.min_score:
            skipped.append((clip, f"score {clip.score:.2f} below {cfg.min_score}"))
        else:
            eligible.append(clip)

    if used >= cap:
        waiting = [(c, f"daily cap {cap} reached ({used} used)") for c in eligible]
        return [], skipped, waiting

    waiting = []
    if len(eligible) > cap - used:
        waiting = [(c, f"over daily cap {cap} ({used} used)") for c in eligible[cap - used:]]
        eligible = eligible[: cap - used]

    gap_ok, gap_note = limits.gap_open(data, cfg, clock)
    if not gap_ok and eligible:
        waiting.extend((c, gap_note) for c in eligible)
        eligible = []
    return eligible, skipped, waiting


def _adapter(cfg):
    load_dotenv(ROOT / ".env")
    client_id = os.environ.get("YOUTUBE_CLIENT_ID", "")
    client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        raise SystemExit("YOUTUBE_CLIENT_ID and YOUTUBE_CLIENT_SECRET missing from publisher/.env")
    from .adapters.youtube import YouTubeAdapter

    return YouTubeAdapter(cfg.secrets_dir, client_id, client_secret)


def pass_once(cfg, clock, adapter=None) -> dict:
    clips, rejected = queue.scan(cfg.out_dir)
    data = state.load(cfg.state_file)
    eligible, skipped, waiting = _decide(clips, data, cfg, clock)

    print(f"scanned {len(clips)} clip(s), rejected {len(rejected)}")
    for clip_id, reason in rejected:
        print(f"  reject {clip_id}: {reason}")
    for clip, reason in skipped:
        print(f"  skip   {clip.clip_id}: {reason}")
    for clip, reason in waiting:
        print(f"  wait   {clip.clip_id}: {reason}")
    print(f"would upload {len(eligible)}")

    if cfg.dry_run or not eligible:
        return {"uploaded": 0, "skipped": len(skipped), "waiting": len(waiting), "eligible": len(eligible)}

    adapter = adapter or _adapter(cfg)
    done = held = 0
    for clip in eligible:
        if done and cfg.min_gap_minutes > 0:
            # The gap applies between uploads in the same pass too.
            print(f"  wait   {clip.clip_id}: gap {cfg.min_gap_minutes}m after the last upload")
            held += 1
            continue
        print(f"  upload {clip.clip_id}: {clip.title}")
        state.record(data, clip.clip_id, "youtube", status="pending",
                     detail="interrupted during upload; check the channel before retrying")
        state.save(data, cfg.state_file)
        try:
            remote = adapter.upload(clip.path, queue.metadata(clip, cfg.youtube.category_id, cfg.privacy_status))
        except Exception as exc:
            state.record(data, clip.clip_id, "youtube", status="failed", error=f"{type(exc).__name__}: {exc}")
            state.save(data, cfg.state_file)
            print(f"    failed: {type(exc).__name__}")
            continue
        state.record(data, clip.clip_id, "youtube", status="uploaded", remote_id=remote,
                     at=clock.now().isoformat(), privacy=cfg.privacy_status)
        state.save(data, cfg.state_file)
        done += 1
        print(f"    uploaded {remote}")
    return {"uploaded": done, "skipped": len(skipped), "waiting": len(waiting) + held,
            "eligible": len(eligible)}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="publisher")
    parser.add_argument("--config", default=None)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("once")
    sub.add_parser("run")
    sub.add_parser("status")
    args = parser.parse_args(argv)

    cfg = config.load(args.config)
    clock = Clock()

    if args.cmd == "status":
        data = state.load(cfg.state_file)
        counts = {}
        for clip in data["clips"].values():
            status = clip.get("destination", {}).get("youtube", {}).get("status", "unknown")
            counts[status] = counts.get(status, 0) + 1
        print(f"dry_run={cfg.dry_run} cap={limits.daily_cap(cfg)} used_today={limits.uploaded_today(data, clock)}")
        for status, count in sorted(counts.items()):
            print(f"  {status}: {count}")
        return 0

    if args.cmd == "once":
        result = pass_once(cfg, clock)
        print(f"uploaded {result['uploaded']}, skipped {result['skipped']}, waiting {result['waiting']}")
        return 0

    try:
        while True:
            result = pass_once(cfg, clock)
            print(f"uploaded {result['uploaded']}, skipped {result['skipped']}, waiting {result['waiting']}")
            time.sleep(cfg.poll_seconds)
    except KeyboardInterrupt:
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
