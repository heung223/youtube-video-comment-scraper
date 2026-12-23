"""Offline checks for pagination, checkpoints, and failure handling."""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from youtube_collector import Collector, YouTubeAPI, YouTubeAPIError


def comment(identifier, text="Synthetic comment"):
    return {"id": identifier, "snippet": {"textDisplay": text, "publishedAt": "2026-01-01T00:00:00Z", "likeCount": 1}}


def thread(identifier, reply_count=0, replies=None):
    return {
        "snippet": {"topLevelComment": comment(identifier), "totalReplyCount": reply_count},
        "replies": {"comments": replies or []},
    }


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.database = self.root / "test.sqlite3"
        self.api = Mock()
        self.api.resolve_channel.return_value = ("UCsynthetic", "UUsynthetic")

    def test_video_pages_resume_and_include_comment_count(self):
        self.api.get.side_effect = [
            {"items": [{"contentDetails": {"videoId": "v1"}}], "nextPageToken": "next"},
            {"items": [{"id": "v1", "snippet": {"title": "Synthetic video"}, "statistics": {"commentCount": "3"}}]},
        ]
        with Collector(self.api, self.database) as collector:
            self.assertEqual(collector.collect_videos("@synthetic", max_pages=1), 1)
        self.api.get.reset_mock()
        self.api.get.side_effect = [
            {"items": [{"contentDetails": {"videoId": "v2"}}]},
            {"items": [{"id": "v2", "snippet": {"title": "Second video"}}]},
        ]
        with Collector(self.api, self.database) as collector:
            self.assertEqual(collector.collect_videos("@synthetic"), 1)
            self.assertEqual(self.api.get.call_args_list[0].kwargs["pageToken"], "next")
            self.assertEqual(collector.collect_videos("@synthetic"), 0)
            collector.export_csv(self.root)
        with (self.root / "videos.csv").open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual({row["video_id"] for row in rows}, {"v1", "v2"})
        self.assertEqual(rows[0]["comment_count"], "3")
        self.assertEqual(rows[1]["comment_count"], "")

    def test_partial_embedded_replies_are_fully_paginated(self):
        self.api.get.side_effect = [
            {"items": [thread("top", 3, [comment("r1")])]},
            {"items": [comment("r1"), comment("r2")], "nextPageToken": "reply-page"},
            {"items": [comment("r3")]},
        ]
        with Collector(self.api, self.database) as collector:
            self.assertEqual(collector.collect_comments("v1"), "complete")
            rows = collector.db.execute("SELECT comment_id, parent_id FROM comments").fetchall()
            self.assertEqual({tuple(row) for row in rows}, {("top", None), ("r1", "top"), ("r2", "top"), ("r3", "top")})
            self.assertEqual(self.api.get.call_args_list[2].kwargs["pageToken"], "reply-page")
            self.assertEqual(collector.collect_comments("v1"), "complete")
            self.assertEqual(self.api.get.call_count, 3)
            fields = self.api.get.call_args_list[0].kwargs["fields"]
            self.assertNotIn("author", fields)

    def test_quota_error_retains_checkpoint_without_skipping_video(self):
        self.api.get.side_effect = [
            {"items": [thread("first")], "nextPageToken": "page2"},
            YouTubeAPIError(403, "quotaExceeded"),
        ]
        with Collector(self.api, self.database) as collector:
            with self.assertRaises(YouTubeAPIError):
                collector.collect_comments("v1")
            state = collector._progress("comments", "v1")
            self.assertEqual(tuple(state), ("page2", "in_progress"))
            self.assertEqual(collector.db.execute("SELECT count(*) FROM comments").fetchone()[0], 1)
        self.api.get.reset_mock()
        self.api.get.side_effect = [{"items": [thread("first"), thread("second")]}]
        with Collector(self.api, self.database) as collector:
            self.assertEqual(collector.collect_comments("v1"), "complete")
            self.assertEqual(self.api.get.call_args.kwargs["pageToken"], "page2")
            self.assertEqual(collector.db.execute("SELECT count(*) FROM comments").fetchone()[0], 2)

    def test_disabled_and_empty_comments_have_distinct_status(self):
        self.api.get.side_effect = [YouTubeAPIError(403, "commentsDisabled"), {"items": []}]
        with Collector(self.api, self.database) as collector:
            self.assertEqual(collector.collect_comments("disabled"), "unavailable")
            self.assertEqual(collector.collect_comments("empty"), "complete")
            self.assertEqual(collector.db.execute("SELECT count(*) FROM comments").fetchone()[0], 0)
            self.assertEqual(collector.collect_comments("disabled"), "unavailable")
            self.assertEqual(self.api.get.call_count, 2)

    def test_repeated_token_does_not_overwrite_checkpoint(self):
        self.api.get.side_effect = [
            {"items": [thread("first")], "nextPageToken": "repeat"},
            {"items": [thread("second")], "nextPageToken": "repeat"},
        ]
        with Collector(self.api, self.database) as collector:
            with self.assertRaisesRegex(RuntimeError, "repeated page token"):
                collector.collect_comments("v1")
            self.assertEqual(collector.db.execute("SELECT count(*) FROM comments").fetchone()[0], 1)

    def test_exact_channel_lookup(self):
        with YouTubeAPI("synthetic-key") as api:
            api.get = Mock(return_value={"items": [{"id": "UCsynthetic", "contentDetails": {"relatedPlaylists": {"uploads": "UUsynthetic"}}}]})
            self.assertEqual(api.resolve_channel("@synthetic"), ("UCsynthetic", "UUsynthetic"))
            self.assertEqual(api.get.call_args.kwargs["forHandle"], "@synthetic")

    @patch("youtube_collector.time.sleep")
    def test_transient_api_error_is_retried_without_key_in_url(self, sleep):
        with YouTubeAPI("synthetic-key") as api:
            temporary_error = Mock(ok=False, status_code=503, headers={})
            temporary_error.json.return_value = {"error": {"errors": [{"reason": "backendError"}]}}
            success = Mock(ok=True)
            success.json.return_value = {"items": []}
            api.session.get = Mock(side_effect=[temporary_error, success])
            self.assertEqual(api.get("videos", part="snippet"), {"items": []})
            self.assertEqual(api.session.get.call_count, 2)
            self.assertNotIn("synthetic-key", str(api.session.get.call_args))
            self.assertEqual(api.session.headers["X-Goog-Api-Key"], "synthetic-key")
            sleep.assert_called_once()


if __name__ == "__main__":
    unittest.main()
