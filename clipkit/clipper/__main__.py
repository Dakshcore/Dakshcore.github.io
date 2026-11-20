from __future__ import annotations

import argparse
import json
import sys

from . import config, edit, ingest, pipeline, platforms, transcribe, watch


def _video(args, cfg):
    pipeline.prepare(cfg)
    source = platforms.parse(args.url)
    media = ingest.download(args.url, cfg.work_dir)
    print(f"downloaded {media.name}, {edit.duration(media):.1f}s")
    made = pipeline.process(media, args.url, source.platform, cfg)
    if not made:
        print("no window cleared min_score")
        return 0
    scorer = f"{cfg.local_model} via Ollama" if cfg.llm_backend == "local" else "heuristic only"
    for clip in made:
        loud = edit.measure_loudness(str(cfg.out_dir / clip["video_file"]), 0, clip["duration"])
        print(f"clip {clip['video_file']} score {clip['score']:.3f} "
              f"duration {clip['duration']:.2f}s layout {clip['layout']}")
        print(f"measured loudness {loud.get('input_i', 'n/a')} LUFS, "
              f"true peak {loud.get('input_tp', 'n/a')} dBTP")
        print(f"text scored with {scorer}")
    print(f"whisper device: {transcribe.device()}")
    return 0


def _list(args, cfg):
    rows = sorted(cfg.out_dir.glob("*.json")) if cfg.out_dir.is_dir() else []
    if not rows:
        print("no clips")
        return 0
    for path in rows:
        data = json.loads(path.read_text(encoding="utf-8"))
        print(f"{data['clip_id']}  {data['duration']:>6.2f}s  {data['score']:.3f}  {data['title']}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="clipper")
    parser.add_argument("--config", default=None, help="defaults to clipper/config.yaml")
    sub = parser.add_subparsers(dest="cmd", required=True)
    video = sub.add_parser("video", help="clip a finished video")
    video.add_argument("url")
    watch_cmd = sub.add_parser("watch", help="poll channels and clip while live")
    watch_cmd.add_argument("--minutes", type=int, default=60)
    sub.add_parser("list", help="list clips in out/")
    args = parser.parse_args(argv)

    try:
        cfg = config.load(args.config)
    except Exception as exc:
        print(f"config error: {exc}", file=sys.stderr)
        return 2

    handlers = {"video": _video, "watch": lambda a, c: watch.run(c, a.minutes), "list": _list}
    try:
        return handlers[args.cmd](args, cfg)
    except Exception as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
