from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

from . import platforms

MEDIA_SUFFIXES = (".mp4", ".mkv", ".webm", ".ts")


class IngestError(RuntimeError):
    pass


def download(url: str, work_dir: Path) -> Path:
    source = platforms.parse(url)
    dest = work_dir / source.slug
    dest.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["yt-dlp", "--no-progress", "--newline",
         "-f", "bv*[height<=1080]+ba/b[height<=1080]/b",
         "--merge-output-format", "mp4",
         "-o", str(dest / "%(id)s.%(ext)s"),
         "--print", "after_move:filepath", url],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise IngestError(f"yt-dlp failed ({proc.returncode}): {proc.stderr.strip()[-800:]}")
    for line in reversed(proc.stdout.splitlines()):
        candidate = Path(line.strip())
        if candidate.is_file() and candidate.suffix.lower() in MEDIA_SUFFIXES:
            return candidate
    for found in sorted(dest.iterdir(), key=lambda f: f.stat().st_mtime, reverse=True):
        if found.suffix.lower() in MEDIA_SUFFIXES:
            return found
    raise IngestError(f"yt-dlp succeeded but wrote no media into {dest}")


def is_live(url: str) -> bool:
    proc = subprocess.run(
        ["yt-dlp", "--no-warnings", "--skip-download", "--print", "is_live", url],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    return proc.returncode == 0 and proc.stdout.strip() == "True"


def record_segments(url: str, dest: Path, segment_seconds: int, run_seconds: int, on_segment) -> None:
    if shutil.which("streamlink") is None:
        raise IngestError("streamlink is not on PATH")
    dest.mkdir(parents=True, exist_ok=True)
    pattern = str(dest / "seg_%Y%m%d_%H%M%S.mp4")

    ff = subprocess.Popen(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", "pipe:0",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-r", "30",
         "-c:a", "aac", "-b:a", "160k",
         "-f", "segment", "-segment_time", str(segment_seconds),
         "-reset_timestamps", "1", pattern],
        stdin=subprocess.PIPE,
    )
    sl = subprocess.Popen(["streamlink", "--stdout", url, "best"],
                          stdout=ff.stdin, stderr=subprocess.DEVNULL)
    handled: set[Path] = set()
    deadline = time.monotonic() + run_seconds
    try:
        while time.monotonic() < deadline and ff.poll() is None:
            time.sleep(1.0)
            files = sorted(dest.glob("seg_*.mp4"))
            for path in files[:-1]:
                if path in handled and path.exists():
                    continue
                handled.add(path)
                on_segment(path)
        for path in sorted(dest.glob("seg_*.mp4")):
            if path not in handled:
                handled.add(path)
                on_segment(path)
    finally:
        sl.terminate()
        try:
            sl.wait(timeout=10)
        except subprocess.TimeoutExpired:
            sl.kill()
        if ff.stdin:
            try:
                ff.stdin.close()
            except OSError:
                pass
        try:
            ff.wait(timeout=20)
        except subprocess.TimeoutExpired:
            ff.kill()


def prune(work_dir: Path, retention_hours: float, is_processed) -> int:
    root = work_dir.resolve()
    if not root.is_dir():
        return 0
    cutoff = time.time() - retention_hours * 3600
    removed = 0
    for path in root.rglob("*"):
        if not path.is_file() or path.stat().st_mtime > cutoff:
            continue
        if root not in path.resolve().parents or not is_processed(path):
            continue
        try:
            path.unlink()
            removed += 1
        except OSError:
            pass
    return removed
