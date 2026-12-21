import unittest
from youtube_import import import_channel

class ImportTests(unittest.TestCase):
    def test_pagination(self):
        def fetch(resource, key, **params):
            if resource == "channels":
                return {"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "playlist"}}}]}
            if resource == "playlistItems":
                if "pageToken" not in params:
                    return {"items": [{"contentDetails": {"videoId": "a"}}], "nextPageToken": "next"}
                return {"items": [{"contentDetails": {"videoId": "a"}}, {"contentDetails": {"videoId": "b"}}]}
            return {"items": [{"id": params["id"], "snippet": {"title": "Example", "tags": ["test"]}}]}
        rows = list(import_channel("channel", "fake-key", fetch))
        self.assertEqual([row["video_id"] for row in rows], ["a", "b"])
        self.assertEqual(rows[0]["tags"], '["test"]')

    def test_missing_channel(self):
        with self.assertRaises(ValueError):
            list(import_channel("missing", "fake-key", lambda *a, **kw: {"items": []}))
