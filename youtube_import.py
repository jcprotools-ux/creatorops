"""Export public YouTube video metadata using the official Data API."""
import argparse
import csv
import json
import os
from urllib.parse import urlencode
from urllib.request import urlopen
from urllib.error import HTTPError, URLError

FIELDS = ("video_id", "title", "description", "tags", "published_at")

def request(resource, key, **params):
    query = urlencode(dict(params, key=key))
    try:
        with urlopen("https://www.googleapis.com/youtube/v3/" + resource + "?" + query, timeout=30) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"YouTube API returned HTTP {exc.code}") from None
    except (URLError, TimeoutError):
        raise RuntimeError("Unable to connect to YouTube API") from None

def import_channel(channel_id, key, fetch=request):
    channels = fetch("channels", key, part="contentDetails", id=channel_id).get("items", [])
    if not channels:
        raise ValueError("Channel not found or unavailable.")
    playlist = channels[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    token = None
    seen = set()
    while True:
        params = dict(part="contentDetails", playlistId=playlist, maxResults=50)
        if token:
            params["pageToken"] = token
        page = fetch("playlistItems", key, **params)
        ids = [item["contentDetails"]["videoId"] for item in page.get("items", [])]
        ids = list(dict.fromkeys(i for i in ids if i not in seen))
        seen.update(ids)
        if ids:
            videos = fetch("videos", key, part="snippet", id=",".join(ids))
            for video in videos.get("items", []):
                snippet = video["snippet"]
                yield dict(video_id=video["id"], title=snippet.get("title", ""),
                           description=snippet.get("description", ""),
                           tags=json.dumps(snippet.get("tags", []), ensure_ascii=False),
                           published_at=snippet.get("publishedAt", ""))
        token = page.get("nextPageToken")
        if not token:
            break

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("channel_id")
    parser.add_argument("output")
    args = parser.parse_args()
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        parser.error("Set YOUTUBE_API_KEY in your environment.")
    try:
        rows = list(import_channel(args.channel_id, key))
        with open(args.output, "x", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    except (RuntimeError, ValueError, OSError) as exc:
        parser.exit(1, f"Import failed: {exc}\n")
    print(f"Exported {len(rows)} accessible videos.")

if __name__ == "__main__":
    main()
