"""Collect public YouTube video metadata, comment threads and replies via Data API v3."""

from __future__ import annotations

import csv
import os
import re
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path

import requests


API_URL = "https://www.googleapis.com/youtube/v3"
VIDEO_COLUMNS = (
    "video_id", "channel_id", "publishedAt", "title", "description",
    "thumbnail_url", "comment_count", "collected_at",
)
COMMENT_COLUMNS = (
    "comment_id", "video_id", "parent_id", "comment", "date", "num_likes",
    "collected_at",
)
COMMENT_FIELDS = "id,snippet(textDisplay,publishedAt,likeCount)"
THREAD_FIELDS = (
    f"nextPageToken,items(snippet(topLevelComment({COMMENT_FIELDS}),totalReplyCount),"
    f"replies(comments({COMMENT_FIELDS})))"
)
UNAVAILABLE_REASONS = {"commentsDisabled", "videoNotFound"}
RETRYABLE_STATUS = {429, 500, 502, 503, 504}


class YouTubeAPIError(RuntimeError):
    """An API failure with a credential-free error message."""

    def __init__(self, status: int, reason: str):
        self.status = status
        self.reason = reason if re.fullmatch(r"[A-Za-z0-9_.-]+", reason) else "unknown"
        super().__init__(f"YouTube Data API HTTP {status}: {self.reason}")


class YouTubeAPI:
    def __init__(self, api_key: str | None = None, *, max_retries: int = 3):
        key = (api_key or os.getenv("YOUTUBE_API_KEY", "")).strip()
        if not key:
            raise ValueError("Set YOUTUBE_API_KEY or provide an API key interactively.")
        if max_retries < 0:
            raise ValueError("max_retries must be nonnegative")
        self.session = requests.Session()
        self.session.headers["X-Goog-Api-Key"] = key
        self.max_retries = max_retries

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.session.close()

    def get(self, endpoint: str, **params) -> dict:
        """Retry transient failures; surface quota and authentication errors."""
        for attempt in range(self.max_retries + 1):
            try:
                response = self.session.get(
                    f"{API_URL}/{endpoint}", params=params, timeout=(10, 60)
                )
            except (requests.ConnectionError, requests.Timeout):
                if attempt == self.max_retries:
                    raise RuntimeError("YouTube API connection failed after retries.") from None
                time.sleep(2 ** attempt)
                continue
            if response.ok:
                return response.json()
            try:
                errors = response.json().get("error", {}).get("errors", [])
                reason = errors[0].get("reason", "unknown") if errors else "unknown"
            except (ValueError, AttributeError, TypeError):
                reason = "unknown"
            if response.status_code not in RETRYABLE_STATUS or attempt == self.max_retries:
                raise YouTubeAPIError(response.status_code, str(reason)) from None
            retry_after = response.headers.get("Retry-After", "")
            delay = max(2 ** attempt, int(retry_after)) if retry_after.isdigit() else 2 ** attempt
            time.sleep(delay)
        raise RuntimeError("YouTube API request failed.")

    def resolve_channel(self, identifier: str) -> tuple[str, str]:
        """Return the exact channel ID and uploads playlist for a handle or ID."""
        identifier = identifier.strip()
        if not identifier:
            raise ValueError("Provide a channel ID or handle.")
        filters = {"id": identifier} if identifier.startswith("UC") else {"forHandle": identifier}
        response = self.get(
            "channels", part="contentDetails", **filters,
            fields="items(id,contentDetails/relatedPlaylists/uploads)",
        )
        items = response.get("items", [])
        if len(items) != 1:
            raise ValueError("A unique channel could not be found.")
        channel = items[0]
        return channel["id"], channel["contentDetails"]["relatedPlaylists"]["uploads"]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Collector:
    """Store each completed page and its next-page token in one SQLite transaction."""

    def __init__(self, api: YouTubeAPI, database: str | Path = "data/youtube.sqlite3"):
        database = Path(database)
        database.parent.mkdir(parents=True, exist_ok=True)
        self.api = api
        self.db = sqlite3.connect(database)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS videos (
                video_id TEXT PRIMARY KEY, channel_id TEXT NOT NULL,
                publishedAt TEXT, title TEXT, description TEXT, thumbnail_url TEXT,
                comment_count INTEGER, collected_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS comments (
                comment_id TEXT PRIMARY KEY, video_id TEXT NOT NULL, parent_id TEXT,
                comment TEXT NOT NULL, date TEXT, num_likes INTEGER,
                collected_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS progress (
                collection TEXT NOT NULL, resource_id TEXT NOT NULL,
                next_token TEXT, status TEXT NOT NULL, reason TEXT,
                updated_at TEXT NOT NULL, PRIMARY KEY (collection, resource_id)
            );
            CREATE INDEX IF NOT EXISTS comments_video ON comments(video_id);
        """)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        self.db.close()

    def _progress(self, collection: str, resource_id: str):
        return self.db.execute(
            "SELECT next_token, status FROM progress WHERE collection=? AND resource_id=?",
            (collection, resource_id),
        ).fetchone()

    def _save_progress(self, collection: str, resource_id: str, token: str | None,
                       status: str, reason: str | None = None):
        self.db.execute("""
            INSERT INTO progress VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(collection, resource_id) DO UPDATE SET
                next_token=excluded.next_token, status=excluded.status,
                reason=excluded.reason, updated_at=excluded.updated_at
        """, (collection, resource_id, token, status, reason, utc_now()))

    def _save_page(self, table: str, collection: str, resource_id: str,
                   current_token: str | None, rows: list[tuple], next_token: str | None):
        """Only advance a checkpoint after the associated rows are saved."""
        if next_token is not None and next_token == current_token:
            raise RuntimeError("API returned a repeated page token; checkpoint retained.")
        columns = VIDEO_COLUMNS if table == "videos" else COMMENT_COLUMNS
        placeholders = ",".join("?" for _ in columns)
        with self.db:
            # The write lock prevents two workers from advancing the same checkpoint.
            self.db.execute("BEGIN IMMEDIATE")
            current = self._progress(collection, resource_id)
            if current is not None and (current["next_token"] != current_token or current["status"] != "in_progress"):
                raise RuntimeError("Collection checkpoint changed; rerun to resume.")
            self.db.executemany(
                f"INSERT OR REPLACE INTO {table} VALUES ({placeholders})", rows
            )
            status = "in_progress" if next_token is not None else "complete"
            self._save_progress(collection, resource_id, next_token, status)

    def collect_videos(self, channel: str, *, max_pages: int = 50) -> int:
        """Resume the channel's uploads playlist and retrieve current video metadata."""
        if max_pages < 1:
            raise ValueError("max_pages must be positive")
        channel_id, playlist_id = self.api.resolve_channel(channel)
        progress = self._progress("videos", channel_id)
        if progress is not None and progress["status"] == "complete":
            return 0
        token = progress["next_token"] if progress is not None else None
        pages_saved = 0
        for _ in range(max_pages):
            params = {"pageToken": token} if token else {}
            response = self.api.get(
                "playlistItems", part="contentDetails", playlistId=playlist_id,
                maxResults=50, fields="nextPageToken,items(contentDetails/videoId)",
                **params,
            )
            video_ids = [item["contentDetails"]["videoId"] for item in response.get("items", [])]
            rows = []
            if video_ids:
                details = self.api.get(
                    "videos", part="snippet,statistics", id=",".join(video_ids),
                    fields="items(id,snippet(publishedAt,title,description,thumbnails/default/url),statistics/commentCount)",
                )
                collected_at = utc_now()
                for item in details.get("items", []):
                    snippet = item["snippet"]
                    count = item.get("statistics", {}).get("commentCount")
                    rows.append((
                        item["id"], channel_id, snippet.get("publishedAt"),
                        snippet.get("title"), snippet.get("description"),
                        snippet.get("thumbnails", {}).get("default", {}).get("url"),
                        int(count) if count is not None else None, collected_at,
                    ))
            next_token = response.get("nextPageToken")
            self._save_page("videos", "videos", channel_id, token, rows, next_token)
            pages_saved += 1
            token = next_token
            if token is None:
                break
        return pages_saved

    @staticmethod
    def _comment_row(item: dict, video_id: str, parent_id: str | None) -> tuple:
        snippet = item["snippet"]
        return (item["id"], video_id, parent_id, snippet["textDisplay"],
                snippet.get("publishedAt"), snippet.get("likeCount"), utc_now())

    def _all_replies(self, top_id: str) -> list[dict]:
        """Paginate replies when the thread contains only a subset."""
        token = None
        seen_tokens = set()
        replies = []
        while True:
            params = {"pageToken": token} if token else {}
            response = self.api.get(
                "comments", part="snippet", parentId=top_id, textFormat="plainText",
                maxResults=100, fields=f"nextPageToken,items({COMMENT_FIELDS})", **params,
            )
            replies.extend(response.get("items", []))
            token = response.get("nextPageToken")
            if token is None:
                return replies
            if token in seen_tokens:
                raise RuntimeError("API returned a repeated reply page token.")
            seen_tokens.add(token)

    def collect_comments(self, video_id: str) -> str:
        """Resume one video, capturing all available top-level comments and replies."""
        progress = self._progress("comments", video_id)
        if progress is not None and progress["status"] in {"complete", "unavailable"}:
            return progress["status"]
        token = progress["next_token"] if progress is not None else None
        while True:
            params = {"pageToken": token} if token else {}
            try:
                response = self.api.get(
                    "commentThreads", part="snippet,replies", videoId=video_id,
                    order="time", maxResults=100, textFormat="plainText",
                    fields=THREAD_FIELDS, **params,
                )
            except YouTubeAPIError as error:
                if error.reason not in UNAVAILABLE_REASONS:
                    raise
                # This is a video-specific terminal condition, unlike quota/auth failures.
                with self.db:
                    self._save_progress("comments", video_id, token, "unavailable", error.reason)
                return "unavailable"
            rows = []
            for thread in response.get("items", []):
                snippet = thread["snippet"]
                top = snippet["topLevelComment"]
                top_id = top["id"]
                rows.append(self._comment_row(top, video_id, None))
                replies = thread.get("replies", {}).get("comments", [])
                if len(replies) < snippet.get("totalReplyCount", 0):
                    replies = self._all_replies(top_id)
                rows.extend(self._comment_row(reply, video_id, top_id) for reply in replies)
            next_token = response.get("nextPageToken")
            self._save_page("comments", "comments", video_id, token, rows, next_token)
            token = next_token
            if token is None:
                return "complete"

    def export_csv(self, output_dir: str | Path = "data") -> None:
        """Export local snapshots; progress.csv distinguishes completed and unavailable items."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        for table in ("videos", "comments", "progress"):
            destination = output_dir / f"{table}.csv"
            temporary = destination.with_suffix(".tmp")
            cursor = self.db.execute(f"SELECT * FROM {table}")
            with temporary.open("w", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file)
                writer.writerow([column[0] for column in cursor.description])
                writer.writerows(cursor)
            temporary.replace(destination)
