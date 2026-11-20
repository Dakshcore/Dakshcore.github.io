from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

from .moments import dead_air_intervals

W, H = 1080, 1920
FACE_STEP = 0.5


def probe(path: str) -> dict:
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed: {proc.stderr.strip()[-400:]}")
    return json.loads(proc.stdout)


def _video(info: dict) -> dict:
    for stream in info.get("streams", []):
        if stream.get("codec_type") == "video":
            return stream
    raise RuntimeError("source has no video stream")


def _detect_faces(path: str, start: float, end: float) -> list[tuple]:
    import cv2

    net = None
    try:
        net = cv2.FaceDetectorYN.create(
            cv2.data.haarcascades + "face_detection_yunet_2023mar.onnx", "", (320, 320), 0.6, 0.3, 5000)
    except Exception:
        net = None
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    hits, t = [], start
    cap = cv2.VideoCapture(path)
    try:
        while t < end:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, frame = cap.read()
            if not ok:
                break
            height, width = frame.shape[:2]
            box = None
            if net is not None:
                net.setInputSize((width, height))
                _ret, faces = net.detect(frame)
                if faces is not None and len(faces):
                    box = max(faces, key=lambda f: f[2] * f[3])[:4]
            if box is None:
                found = cascade.detectMultiScale(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), 1.2, 5, minSize=(60, 60))
                if len(found):
                    box = max(found, key=lambda b: b[2] * b[3])
            if box is not None:
                x, y, bw, bh = box
                hits.append((t, (x + bw / 2) / width, (bw * bh) / (width * height)))
            t += FACE_STEP
    finally:
        cap.release()
    return hits


def detect_layout(path: str, start: float, end: float, cfg) -> dict:
    if cfg.facecam_region:
        return {"mode": "stack", "region": list(cfg.facecam_region)}
    hits = _detect_faces(path, start, end)
    if not hits:
        return {"mode": "center"}
    coverage = len(hits) / max(1, int((end - start) / FACE_STEP))
    size = sum(h[2] for h in hits) / len(hits)
    xs = [h[1] for h in hits]
    centred = abs(sum(xs) / len(xs) - 0.5) < 0.15
    if coverage > 0.6 and size < 0.06 and not centred and (max(xs) - min(xs)) < 0.25:
        return {"mode": "stack", "region": None}
    if coverage > 0.4:
        smoothed, acc = [], xs[0]
        for x in xs:
            acc = acc * 0.8 + x * 0.2
            smoothed.append(acc)
        return {"mode": "face", "track": smoothed}
    return {"mode": "center"}


def _cover(width: int, height: int) -> str:
    return f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"


def _follow(track: list[float], source_width: int, crop_width: int, start: float) -> str:
    points = [(start + i * FACE_STEP, x) for i, x in enumerate(track)][::2]
    if len(points) > 60:
        points = points[:: max(1, len(points) // 60)]
    inner = str(int(points[-1][1] * source_width) - crop_width // 2)
    for moment, x in reversed(points[:-1]):
        inner = f"if(lt(t,{moment:.2f}),{int(x * source_width) - crop_width // 2},{inner})"
    return f"max(0,min(iw-{crop_width},{inner}))"


def _vf(layout: dict, info: dict) -> str:
    stream = _video(info)
    w, h = int(stream["width"]), int(stream["height"])
    if layout["mode"] == "stack":
        region = layout.get("region")
        if region:
            fx, fy, fw, fh = region
        else:
            fw, fh = int(w * 0.28), int(h * 0.28)
            fx, fy = w - fw - int(w * 0.02), int(h * 0.02)
        fx, fy = max(0, min(fx, w - fw)), max(0, min(fy, h - fh))
        return (
            f"[0:v]split=2[a][b];"
            f"[a]crop={fw}:{fh}:{fx}:{fy},{_cover(W, 540)}[top];"
            f"[b]{_cover(W, 1380)}[bottom];"
            f"[top][bottom]vstack=inputs=2,setsar=1"
        )
    cw = int(h * 9 / 16)
    if layout["mode"] == "face" and layout.get("track"):
        x = _follow(layout["track"], w, cw, layout.get("start", 0.0))
        return f"crop={cw}:{h}:{x}:0,scale={W}:{H}:flags=lanczos,setsar=1"
    return f"crop={cw}:{h}:(iw-{cw})/2:0,scale={W}:{H}:flags=lanczos,setsar=1"


def _stamp(seconds: float) -> str:
    seconds = max(0.0, seconds)
    hours, rest = divmod(seconds, 3600)
    minutes, secs = divmod(rest, 60)
    return f"{int(hours)}:{int(minutes):02d}:{secs:05.2f}"


def _retime(words, start: float, cuts: list[tuple]) -> list[tuple]:
    out = []
    for word in words:
        shift = sum(min(b, word.start) - a for a, b in cuts if b <= word.start)
        out.append((max(0.0, word.start - start - shift), max(0.0, word.end - start - shift), word.text))
    return out


HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Italic, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,Arial Black,86,&H00FFFFFF,&H00000000,&H80000000,-1,0,1,6,0,2,70,70,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def build_ass(words, start: float, cuts, style: str, path: Path) -> None:
    timed = _retime(words, start, cuts)
    lines = []
    if style == "word":
        for s, e, text in timed:
            lines.append(f"Dialogue: 0,{_stamp(s)},{_stamp(e)},Base,,0,0,0,,"
                         f"{{\\c&H0000E5FF&}}{text}{{\\c&H00FFFFFF&}}")
    else:
        for i in range(0, len(timed), 3):
            group = timed[i:i + 3]
            for index, (s, e, _text) in enumerate(group):
                body = " ".join(
                    f"{{\\c&H0000E5FF&}}{word}{{\\c&H00FFFFFF&}}" if j == index else word
                    for j, (_s, _e, word) in enumerate(group)
                )
                lines.append(f"Dialogue: 0,{_stamp(s)},{_stamp(e)},Base,,0,0,0,,{body}")
    path.write_text(HEADER + "\n".join(lines) + "\n", encoding="utf-8")


def _run(args: list[str]) -> None:
    proc = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"{Path(args[0]).name} failed: {proc.stderr.strip()[-1200:]}")


def _escape(path: Path) -> str:
    return path.as_posix().replace(":", r"\:").replace("'", r"\'")


def measure_loudness(path: str, start: float, end: float) -> dict:
    proc = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
         "-i", path, "-vn", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
         "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    blob = proc.stderr[proc.stderr.rfind("{"):proc.stderr.rfind("}") + 1]
    try:
        return json.loads(blob)
    except Exception:
        return {}


def render(source: str, window, layout: dict, cfg, out_path: Path) -> float:
    info = probe(source)
    _video(info)
    layout = {**layout, "start": window.start}

    cuts = dead_air_intervals(window.words, window.start, window.end, cfg.dead_air_seconds)
    keep, cursor = [], window.start
    for a, b in cuts:
        if a > cursor:
            keep.append((cursor, a))
        cursor = max(cursor, b)
    if window.end > cursor:
        keep.append((cursor, window.end))
    keep = [(a, b) for a, b in keep if b - a >= 0.05]
    if not keep:
        raise RuntimeError("window collapsed to nothing after dead-air removal")

    measured = measure_loudness(source, window.start, window.end)
    norm = (
        f"loudnorm=I={cfg.loudness_lufs}:TP=-1.5:LRA=11"
        f":measured_I={measured.get('input_i', -23)}:measured_TP={measured.get('input_tp', -2)}"
        f":measured_LRA={measured.get('input_lra', 7)}:measured_thresh={measured.get('input_thresh', -33)}"
        f":offset={measured.get('target_offset', 0)}:linear=true"
    )
    vf = _vf(layout, info)

    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        ass = tmpdir / "cap.ass"
        build_ass(window.words, window.start, cuts, cfg.caption_style, ass)

        pieces = []
        for index, (a, b) in enumerate(keep):
            piece = tmpdir / f"p{index}.mp4"
            _run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                  "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", source, "-vf", vf,
                  "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                  "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(piece)])
            pieces.append(piece)

        listing = tmpdir / "list.txt"
        listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in pieces), encoding="utf-8")
        joined = tmpdir / "joined.mp4"
        _run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
              "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(joined)])

        _run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(joined),
              "-vf", f"subtitles=filename='{_escape(ass)}',setsar=1", "-af", norm,
              "-r", "30", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
              "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
              "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
              "-movflags", "+faststart", "-shortest", str(out_path)])

    return duration(out_path)


def duration(path) -> float:
    return float(probe(str(path)).get("format", {}).get("duration") or 0.0)
