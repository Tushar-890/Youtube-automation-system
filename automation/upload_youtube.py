import argparse
import json
import os
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

EXPECTED_CHANNEL_ID = "UCl39d9hs9V5uIJtdO7pDEbg"
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("video_path")
    parser.add_argument("--privacy", choices=("private", "unlisted", "public"), default="private")
    parser.add_argument("--story", help="Story JSON used for title and description")
    args = parser.parse_args()

    token_json = os.environ.get("YOUTUBE_TOKEN_JSON")
    if not token_json:
        raise RuntimeError("YOUTUBE_TOKEN_JSON secret is missing.")
    token_data = json.loads(token_json)
    credentials = Credentials.from_authorized_user_info(token_data, SCOPES)
    youtube = build("youtube", "v3", credentials=credentials)

    response = youtube.channels().list(part="snippet", mine=True).execute()
    channels = response.get("items", [])
    if not any(c["id"] == EXPECTED_CHANNEL_ID for c in channels):
        raise RuntimeError("Wrong YouTube channel. Upload cancelled.")

    if not os.path.isfile(args.video_path):
        raise FileNotFoundError(args.video_path)

    story = {}
    if args.story:
        with open(args.story, encoding="utf-8") as f:
            story = json.load(f)

    title = str(story.get("title") or "BrambleBop | Hindi Cartoon Story").strip()
    title = title[:100]
    logline = str(story.get("logline") or "बच्चों के लिए एक मज़ेदार हिंदी कार्टून कहानी।").strip()
    ending = str(story.get("ending_message") or "").strip()
    description = (
        "BrambleBop की ओर से बच्चों और परिवार के लिए एक मज़ेदार हिंदी कार्टून कहानी।\n\n"
        + logline
        + ("\n\nसीख: " + ending if ending else "")
        + "\n\n#BrambleBop #HindiCartoon #KidsStories"
    )

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title,
                "description": description,
                "categoryId": "1",
                "tags": ["BrambleBop", "Hindi Cartoon", "Kids Stories", "Hindi Kahani"],
            },
            "status": {
                "privacyStatus": args.privacy,
                "selfDeclaredMadeForKids": True,
            },
        },
        media_body=MediaFileUpload(
            args.video_path,
            mimetype="video/mp4",
            resumable=True,
        ),
    )
    result = request.execute()
    video_id = result["id"]
    video_url = "https://www.youtube.com/watch?v=" + video_id
    print("YOUTUBE_UPLOAD_SUCCESS=true")
    print("Video ID:", video_id)
    print("Privacy:", args.privacy)
    print("Video URL:", video_url)
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as output:
            output.write("video_id=" + video_id + chr(10))
            output.write("video_url=" + video_url + chr(10))

if __name__ == "__main__":
    main()
