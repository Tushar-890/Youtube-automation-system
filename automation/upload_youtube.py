import argparse
import hashlib
import json
import os

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

EXPECTED_CHANNEL_ID = "UCl39d9hs9V5uIJtdO7pDEbg"
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]


def find_existing_upload(youtube, fingerprint, title):
    """Find a prior upload of these exact bytes in this channel's recent uploads."""
    channel = youtube.channels().list(
        part="contentDetails", mine=True
    ).execute()["items"][0]
    uploads_playlist = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    page_token = None
    checked = 0
    while checked < 500:
        page = youtube.playlistItems().list(
            part="contentDetails", playlistId=uploads_playlist,
            maxResults=50, pageToken=page_token
        ).execute()
        ids = [
            item["contentDetails"]["videoId"]
            for item in page.get("items", [])
        ]
        for start in range(0, len(ids), 50):
            videos = youtube.videos().list(
                part="snippet", id=",".join(ids[start:start + 50])
            ).execute().get("items", [])
            marker = "BrambleBop-Upload-Fingerprint: " + fingerprint
            for video in videos:
                description = video.get("snippet", {}).get("description", "")
                existing_title = video.get("snippet", {}).get("title", "").strip()
                if marker in description or existing_title == title:
                    return video["id"]
        checked += len(ids)
        page_token = page.get("nextPageToken")
        if not page_token or not ids:
            break
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("video_path")
    parser.add_argument("--privacy", choices=("private", "unlisted", "public"), default="private")
    parser.add_argument("--story", help="Story JSON used for title and description")
    args = parser.parse_args()

    if not os.path.isfile(args.video_path):
        raise FileNotFoundError(args.video_path)

    digest = hashlib.sha256()
    with open(args.video_path, "rb") as video_file:
        for chunk in iter(lambda: video_file.read(1024 * 1024), b""):
            digest.update(chunk)
    fingerprint = digest.hexdigest()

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

    story = {}
    if args.story:
        with open(args.story, encoding="utf-8") as f:
            story = json.load(f)
    title = str(story.get("title") or "BrambleBop | Hindi Cartoon Story").strip()[:100]

    existing_id = find_existing_upload(youtube, fingerprint, title)
    if existing_id:
        url = "https://www.youtube.com/watch?v=" + existing_id
        print("YOUTUBE_UPLOAD_SKIPPED_DUPLICATE=true")
        print("Video ID:", existing_id)
        print("Privacy: already uploaded")
        print("Video URL:", url)
        output_path = os.environ.get("GITHUB_OUTPUT")
        if output_path:
            with open(output_path, "a", encoding="utf-8") as output:
                output.write("video_id=" + existing_id + "\\n")
                output.write("video_url=" + url + "\\n")
                output.write("already_exists=true\\n")
        return

    logline = str(story.get("logline") or "बच्चों के लिए एक मज़ेदार हिंदी कार्टून कहानी।").strip()
    ending = str(story.get("ending_message") or "").strip()
    description = (
        "BrambleBop की ओर से बच्चों और परिवार के लिए एक मज़ेदार हिंदी कार्टून कहानी.\\n\\n"
        + logline
        + ("\\n\\nसीख: " + ending if ending else "")
        + "\\n\\n#BrambleBop #HindiCartoon #KidsStories"
        + "\\n\\nBrambleBop-Upload-Fingerprint: " + fingerprint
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
            args.video_path, mimetype="video/mp4", resumable=True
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
            output.write("video_id=" + video_id + "\\n")
            output.write("video_url=" + video_url + "\\n")


if __name__ == "__main__":
    main()
