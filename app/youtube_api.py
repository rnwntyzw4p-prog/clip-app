from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


@dataclass
class ViralCandidate:
    video_id: str
    title: str
    channel_title: str



def discover_viral_candidates(
    api_key: str,
    query: str,
    lookback_days: int,
    max_results: int,
) -> list[ViralCandidate]:
    youtube = build("youtube", "v3", developerKey=api_key)
    published_after = (datetime.now(timezone.utc) - timedelta(days=lookback_days)).isoformat()

    request = youtube.search().list(
        part="snippet",
        q=query,
        type="video",
        maxResults=max_results,
        order="viewCount",
        publishedAfter=published_after,
        safeSearch="none",
    )
    response = request.execute()

    candidates: list[ViralCandidate] = []
    for item in response.get("items", []):
        candidates.append(
            ViralCandidate(
                video_id=item["id"]["videoId"],
                title=item["snippet"]["title"],
                channel_title=item["snippet"]["channelTitle"],
            )
        )
    return candidates



def _load_or_create_credentials(client_secrets_file: Path, token_file: Path) -> Credentials:
    creds = None
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)

    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
        token_file.write_text(creds.to_json())
        return creds

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(str(client_secrets_file), SCOPES)
        creds = flow.run_local_server(port=0)
        token_file.write_text(creds.to_json())

    return creds



def upload_video(
    client_secrets_file: Path,
    token_file: Path,
    file_path: Path,
    title: str,
    description: str,
    privacy_status: str,
) -> dict:
    credentials = _load_or_create_credentials(client_secrets_file, token_file)
    youtube = build("youtube", "v3", credentials=credentials)

    media = MediaFileUpload(str(file_path), chunksize=-1, resumable=True)
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title,
                "description": description,
                "categoryId": "20",
            },
            "status": {"privacyStatus": privacy_status},
        },
        media_body=media,
    )

    response = None
    while response is None:
        _, response = request.next_chunk()

    return response
