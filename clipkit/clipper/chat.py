from __future__ import annotations

import json
import random
import re
import socket
import threading
import time
import urllib.request

from .platforms import Source

USER_AGENT = "Mozilla/5.0 (compatible; clipper/1.0)"
MAX_MESSAGES = 200_000


class ChatReader(threading.Thread):
    daemon = True

    def __init__(self, source: Source):
        super().__init__(name=f"chat-{source.slug}", daemon=True)
        self.source = source
        self.started = time.monotonic()
        self.timestamps: list[float] = []
        self.error: str | None = None
        self._stop = threading.Event()
        self._lock = threading.Lock()

    def stop(self) -> None:
        self._stop.set()

    def count(self) -> int:
        with self._lock:
            return len(self.timestamps)

    def baseline_rate(self) -> float | None:
        span = time.monotonic() - self.started
        if span < 5 or not self.count():
            return None
        return self.count() / span

    def rate(self, start: float, end: float) -> float | None:
        with self._lock:
            if not self.timestamps:
                return None
            hits = sum(1 for t in self.timestamps if start <= t <= end)
        return hits / max(end - start, 1e-6)

    def _push(self) -> None:
        with self._lock:
            if len(self.timestamps) < MAX_MESSAGES:
                self.timestamps.append(time.monotonic())

    def run(self) -> None:
        handler = {"twitch": self._twitch, "kick": self._kick, "youtube": self._youtube}.get(self.source.platform)
        if handler is None:
            return
        try:
            handler()
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"

    def _twitch(self) -> None:
        sock = socket.create_connection(("irc.chat.twitch.tv", 6667), timeout=20)
        sock.settimeout(20)
        sock.sendall(b"PASS SCHMOOPIIE\r\n")
        sock.sendall(f"NICK justinfan{random.randint(10000, 99999)}\r\n".encode())
        sock.sendall(f"JOIN #{self.source.ident.lower()}\r\n".encode())
        buf = b""
        while not self._stop.is_set():
            try:
                chunk = sock.recv(4096)
            except socket.timeout:
                continue
            if not chunk:
                break
            buf += chunk
            while b"\r\n" in buf:
                line, buf = buf.split(b"\r\n", 1)
                text = line.decode("utf-8", "replace")
                if text.startswith("PING"):
                    sock.sendall(b"PONG :tmi.twitch.tv\r\n")
                elif " PRIVMSG " in text:
                    self._push()
        sock.close()

    def _kick(self) -> None:
        seen: set[str] = set()
        while not self._stop.is_set():
            try:
                request = urllib.request.Request(
                    f"https://kick.com/api/v2/channels/{self.source.ident}/messages",
                    headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
                )
                with urllib.request.urlopen(request, timeout=20) as response:
                    body = response.read().decode("utf-8", "replace")
                payload = json.loads(body)
                for message in payload.get("data", {}).get("messages", []):
                    key = str(message.get("id"))
                    if key not in seen:
                        seen.add(key)
                        self._push()
            except Exception:
                pass
            self._stop.wait(3.0)

    def _youtube(self) -> None:
        import subprocess
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.Popen(
                ["yt-dlp", "--no-warnings", "--skip-download", "--write-subs",
                 "--sub-langs", "live_chat", "--sub-format", "json3",
                 "-o", str(Path(tmp) / "chat"), self.source.url],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            offsets: set[int] = set()
            try:
                while not self._stop.is_set() and proc.poll() is None:
                    for path in Path(tmp).glob("chat*.json*"):
                        try:
                            text = path.read_text(encoding="utf-8", errors="replace")
                        except OSError:
                            continue
                        for match in re.finditer(r'"videoOffsetTimeMsec"\s*:\s*"?(\d+)', text):
                            offset = int(match.group(1))
                            if offset not in offsets:
                                offsets.add(offset)
                                self._push()
                    self._stop.wait(2.0)
            finally:
                proc.terminate()


def start(source: Source) -> ChatReader | None:
    reader = ChatReader(source)
    try:
        reader.start()
    except Exception:
        return None
    return reader
