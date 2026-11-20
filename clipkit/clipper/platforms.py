from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlparse

HOSTS = {
    "youtube": ("youtube.com", "youtu.be"),
    "twitch": ("twitch.tv",),
    "kick": ("kick.com",),
}

PATTERNS = {
    "youtube": (
        re.compile(r"youtu\.be/([A-Za-z0-9_-]{6,})"),
        re.compile(r"youtube\.com/watch\?(?:[^#]*&)?v=([A-Za-z0-9_-]{6,})"),
        re.compile(r"youtube\.com/(?:live|shorts|embed)/([A-Za-z0-9_-]{6,})"),
        re.compile(r"youtube\.com/channel/([A-Za-z0-9_-]{6,})"),
        re.compile(r"youtube\.com/@([A-Za-z0-9_.-]{3,})"),
    ),
    "twitch": (re.compile(r"twitch\.tv/([A-Za-z0-9_]{3,})"),),
    "kick": (re.compile(r"kick\.com/([A-Za-z0-9_-]{3,})"),),
}


@dataclass(frozen=True)
class Source:
    url: str
    platform: str
    ident: str

    @property
    def slug(self) -> str:
        safe = re.sub(r"[^A-Za-z0-9_-]", "", self.ident)[:40] or "unknown"
        return f"{self.platform}_{safe}"

    @property
    def tail(self) -> str:
        safe = re.sub(r"[^A-Za-z0-9_-]", "", self.ident)
        return safe[-20:] or "unknown"


def _host(url: str) -> str:
    netloc = urlparse(url).netloc.lower()
    if netloc.startswith("www."):
        netloc = netloc[4:]
    return netloc


def parse(url: str) -> Source:
    url = url.strip()
    host = _host(url)
    if not host:
        raise ValueError(f"not a url: {url}")
    for platform, suffixes in HOSTS.items():
        if not any(host == suffix or host.endswith("." + suffix) for suffix in suffixes):
            continue
        for pattern in PATTERNS[platform]:
            match = pattern.search(url)
            if match:
                return Source(url=url, platform=platform, ident=match.group(1))
        raise ValueError(f"could not read a channel or video id from {url}")
    raise ValueError(f"unsupported source url: {url}")


def source_from_config(platform: str, ident: str) -> Source:
    ident = ident.strip()
    if platform == "youtube":
        if ident.startswith("@"):
            url = f"https://www.youtube.com/{ident}"
        elif ident.startswith("UC") and len(ident) >= 20:
            url = f"https://www.youtube.com/channel/{ident}"
        else:
            url = f"https://www.youtube.com/@{ident}"
    elif platform == "twitch":
        url = f"https://twitch.tv/{ident}"
    elif platform == "kick":
        url = f"https://kick.com/{ident}"
    else:
        raise ValueError(f"unsupported platform: {platform}")
    return Source(url=url, platform=platform, ident=ident)
