import unittest

from automation.upload_youtube import find_existing_upload


class Request:
    def __init__(self, value):
        self.value = value

    def execute(self):
        return self.value


class FakeYoutube:
    def __init__(self, video):
        self.video = video
    def channels(self):
        return self

    def playlistItems(self):
        return self

    def videos(self):
        return self

    def list(self, **kwargs):
        if "mine" in kwargs:
            return Request({"items": [{
                "contentDetails": {
                    "relatedPlaylists": {"uploads": "uploads-playlist"}
                }
            }]})
        if "playlistId" in kwargs:
            return Request({
                "items": [{"contentDetails": {"videoId": "existing-video"}}]
            })
        if "id" in kwargs:
            return Request({"items": [self.video] if self.video else []})
        raise AssertionError("Unexpected API request: " + repr(kwargs))


class UploadDedupeTests(unittest.TestCase):
    def test_same_fingerprint_is_skipped(self):
        video = {
            "id": "existing-video",
            "snippet": {
                "title": "Old title",
                "description": "BrambleBop-Upload-Fingerprint: abc123",
            },
        }
        self.assertEqual(
            find_existing_upload(FakeYoutube(video), "abc123", "New title"),
            "existing-video",
        )

    def test_legacy_same_title_is_skipped(self):
        video = {
            "id": "legacy-video",
            "snippet": {"title": "Kite Rescue", "description": "Old upload"},
        }
        self.assertEqual(
            find_existing_upload(FakeYoutube(video), "new-hash", "Kite Rescue"),
            "legacy-video",
        )

    def test_new_video_is_allowed(self):
        video = {
            "id": "different-video",
            "snippet": {"title": "A different story", "description": "Other"},
        }
        self.assertIsNone(
            find_existing_upload(FakeYoutube(video), "new-hash", "New story"),
        )


if __name__ == "__main__":
    unittest.main()
