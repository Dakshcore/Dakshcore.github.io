from __future__ import annotations

from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from .base import Adapter

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
TOKEN = "token.json"


class YouTubeAdapter(Adapter):
    def __init__(self, secrets_dir: Path, client_id: str, client_secret: str):
        self.secrets_dir = secrets_dir
        self.client_id = client_id
        self.client_secret = client_secret
        self._service = None

    def _creds(self) -> Credentials:
        self.secrets_dir.mkdir(parents=True, exist_ok=True)
        token_path = self.secrets_dir / TOKEN
        creds = None
        if token_path.is_file():
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        if not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_config(
                {
                    "installed": {
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": ["http://localhost"],
                    }
                },
                SCOPES,
            )
            creds = flow.run_local_server(port=0, prompt="consent")
        token_path.write_text(creds.to_json(), encoding="utf-8")
        return creds

    def service(self):
        if self._service is None:
            self._service = build("youtube", "v3", credentials=self._creds(), cache_discovery=False)
        return self._service

    def upload(self, path: Path, metadata: dict) -> str:
        media = MediaFileUpload(str(path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
        request = self.service().videos().insert(
            part="snippet,status", body=metadata, media_body=media, notifySubscribers=False,
        )
        response = None
        while response is None:
            _status, response = request.next_chunk()
        return response["id"]

    def status(self, remote_id: str) -> dict:
        result = self.service().videos().list(part="status,processingDetails", id=remote_id).execute()
        items = result.get("items") or []
        return items[0] if items else {}
