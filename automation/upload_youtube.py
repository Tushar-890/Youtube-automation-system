import json
import os
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

EXPECTED_CHANNEL_ID = "UCl39d9hs9V5uIJtdO7pDEbg"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly"
]

token_data = json.loads(os.environ["YOUTUBE_TOKEN_JSON"])

credentials = Credentials.from_authorized_user_info(
    token_data,
    SCOPES
)

youtube = build("youtube", "v3", credentials=credentials)

# Verify the correct channel.
response = youtube.channels().list(
    part="snippet",
    mine=True
).execute()

channels = response.get("items", [])

if not any(c["id"] == EXPECTED_CHANNEL_ID for c in channels):
    raise RuntimeError("Wrong YouTube channel. Upload cancelled.")

if len(sys.argv) < 2:
    raise RuntimeError("Video file path is missing.")

video_path = sys.argv[1]

if not os.path.isfile(video_path):
    raise FileNotFoundError(video_path)

request = youtube.videos().insert(
    part="snippet,status",
    body={
        "snippet": {
            "title": "BrambleBop | Quality Test Episode",
            "description": "Private quality-test upload for BrambleBop. This video is not public.",
            "categoryId": "1"
        },
        "status": {
            "privacyStatus": "private",
            "selfDeclaredMadeForKids": True
        }
    },
    media_body=MediaFileUpload(
        video_path,
        mimetype="video/mp4",
        resumable=True
    )
)

result = request.execute()

print("Private upload successful!")
print("Video ID:", result["id"])
print("Privacy: Private")