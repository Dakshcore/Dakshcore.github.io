from __future__ import annotations

import subprocess
import threading
import time
from pathlib import Path

from . import chat, ingest, pipeline, platforms


def gpu_load() -> str:
    try:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            util, used, total = [x.strip() for x in proc.stdout.strip().splitlines()[0].split(",")]
            return f"gpu util {util}%, vram {used}/{total} MiB"
    except Exception:
        pass
    return "gpu load unknown"


class Worker(threading.Thread):
    daemon = True

    def __init__(self, source, cfg, stop):
        super().__init__(name=f"watch-{source.slug}", daemon=True)
        self.source, self.cfg, self.stop = source, cfg, stop
        self.previous: Path | None = None
        self.processed: set[Path] = set()
        self.reader = None
        self.clips = self.segments = self.messages = 0
        self.behind = 0.0
        self.note = ""
        self.session = ""

    def run(self) -> None:
        folder = self.cfg.work_dir / self.source.slug
        while not self.stop.is_set():
            try:
                live = ingest.is_live(self.source.url)
            except Exception as exc:
                self.note, live = f"liveness check failed: {type(exc).__name__}", False
            if not live:
                self.note = self.note or "offline"
                self.stop.wait(self.cfg.poll_seconds)
                continue

            self.note = "live"
            self.session = time.strftime("%Y%m%d%H%M%S")
            self.reader = chat.start(self.source)
            try:
                ingest.record_segments(self.source.url, folder, self.cfg.segment_seconds,
                                       self.cfg.poll_seconds * 60, self._on_segment)
            except Exception as exc:
                self.note = f"record failed: {type(exc).__name__}"
            finally:
                if self.reader is not None:
                    self.reader.stop()
                    self.messages += self.reader.count()
                    if self.reader.error:
                        self.note += f" (chat: {self.reader.error})"
                self.reader = None
                self.previous = None
                removed = ingest.prune(self.cfg.work_dir, self.cfg.raw_retention_hours,
                                       lambda p: p in self.processed)
                if removed:
                    print(f"[{self.source.slug}] pruned {removed} raw file(s)")
            if not self.stop.is_set():
                self.stop.wait(self.cfg.poll_seconds)

    def _on_segment(self, path: Path) -> None:
        self.segments += 1
        # The segment has just closed, so this is when its last frame was recorded.
        media_end = begin = time.monotonic()
        pair = path
        joined = self.previous is not None and self.previous.exists()
        if joined:
            pair = self._join(self.previous, path)
        load = gpu_load()
        try:
            # A joined pair starts one segment earlier than the newest segment.
            first = self.segments - (2 if joined else 1)
            made = pipeline.process(pair, self.source.url, self.source.platform, self.cfg,
                                    offset=first * self.cfg.segment_seconds,
                                    chat=self.reader, media_end=media_end, session=self.session)
            self.clips += len(made)
        except Exception as exc:
            self.note = f"pass failed: {type(exc).__name__}: {exc}"
        finally:
            self.behind = time.monotonic() - begin
            if pair != path:
                pair.unlink(missing_ok=True)
            self.processed.add(path)
        self.previous = path
        print(f"[{self.source.slug}] {self.segments * self.cfg.segment_seconds}s processed, "
              f"clips {self.clips}, chat {self.messages}, behind {self.behind:.0f}s, {load}")

    def _join(self, first: Path, second: Path) -> Path:
        out = second.with_name(second.stem + "_joined.mp4")
        listing = second.with_name(second.stem + ".txt")
        listing.write_text(f"file '{first.as_posix()}'\nfile '{second.as_posix()}'\n", encoding="utf-8")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "concat", "-safe", "0", "-i", str(listing),
                        "-c", "copy", str(out)], check=True)
        listing.unlink(missing_ok=True)
        return out


def run(cfg, minutes: int) -> int:
    pipeline.prepare(cfg)
    stop = threading.Event()
    workers = [Worker(platforms.source_from_config(p, i), cfg, stop)
               for p, idents in cfg.sources.items() for i in idents]
    if not workers:
        print("no sources configured in config.yaml")
        return 1
    for worker in workers:
        worker.start()
    try:
        stop.wait(minutes * 60)
    except KeyboardInterrupt:
        pass
    stop.set()
    for worker in workers:
        worker.join(timeout=30)

    print(f"\n{gpu_load()} when measured")
    for worker in workers:
        print(f"{worker.source.slug}: {worker.segments * cfg.segment_seconds}s processed, "
              f"clips {worker.clips}, chat {worker.messages}, behind {worker.behind:.0f}s, "
              f"{worker.note or 'ok'}")
    return 0
