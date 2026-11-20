from __future__ import annotations

import abc
from pathlib import Path


class Adapter(abc.ABC):
    @abc.abstractmethod
    def upload(self, path: Path, metadata: dict) -> str:
        """Upload and return the remote id."""

    @abc.abstractmethod
    def status(self, remote_id: str) -> dict:
        """Return at least {"privacyStatus": ...} for the remote video."""
