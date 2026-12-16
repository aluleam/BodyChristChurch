#!/usr/bin/env python3
"""Generate a public YouTube snapshot; never publish or log credentials."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

HANDLE = "@bodyofchristchurchkanisala8089"
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")


def api(resource, **params):
    key = os.environ["YOUTUBE_API_KEY"]
    url = "https://www.googleapis.com/youtube/v3/" + resource + "?" + urlencode(params)
    # Keep key out of URLs, generated data and logs.
    request = Request(url, headers={"X-Goog-Api-Key": key, "Accept": "application/json"})
    with urlopen(request, timeout=25) as response:
        return json.load(response)["items"]


def collect(fetch=api):
    channels = fetch("channels", part="contentDetails", forHandle=HANDLE)
    if len(channels) != 1:
        raise ValueError("Church channel not found")
    channel = channels[0]
    channel_id = channel["id"]
    uploads = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    recent = fetch("playlistItems", part="contentDetails", playlistId=uploads, maxResults=25)
    live = fetch("search", part="snippet", channelId=channel_id,
                 type="video", eventType="live", maxResults=5)
    ids = list(dict.fromkeys(
        [item["id"]["videoId"] for item in live] +
        [item["contentDetails"]["videoId"] for item in recent]
    ))
    ids = [value for value in ids if VIDEO_ID.fullmatch(value)]
    videos = fetch("videos", part="snippet,status,liveStreamingDetails,localizations",
                   id=",".join(ids)) if ids else []
    active, recorded = [], []
    for video in videos:
        snippet = video["snippet"]
        status = video["status"]
        if (snippet.get("channelId") != channel_id or
            status.get("privacyStatus") != "public" or
            not VIDEO_ID.fullmatch(video["id"])):
            continue
        state = snippet.get("liveBroadcastContent", "none")
        details = video.get("liveStreamingDetails", {})
        is_live = state == "live" and not details.get("actualEndTime")
        if state == "upcoming" or (details.get("scheduledStartTime") and
                not details.get("actualStartTime") and not is_live):
            continue
        thumb = snippet.get("thumbnails", {})
        thumbnail = next((thumb[k]["url"] for k in ("high", "medium", "default") if k in thumb), "")
        item = {"id": video["id"], "title": snippet["title"],
                "publishedAt": snippet["publishedAt"],
                "embeddable": status.get("embeddable") is True,
                "thumbnail": thumbnail,
                "translations": {lang: {"title": value["title"]}
                                 for lang, value in video.get("localizations", {}).items()
                                 if lang in ("en", "fr", "sw") and value.get("title")}}
        (active if is_live else recorded).append(item)
    active.sort(key=lambda v: v["publishedAt"], reverse=True)
    recorded.sort(key=lambda v: v["publishedAt"], reverse=True)
    return {"available": True, "updatedAt": datetime.now(timezone.utc).isoformat(),
            "live": next(iter(active), None), "videos": recorded[:6]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/youtube.json"))
    args = parser.parse_args()
    snapshot = {"available": False, "updatedAt": None, "live": None, "videos": []}
    if not os.environ.get("YOUTUBE_API_KEY", "").strip():
        print("YouTube API key not configured; keeping channel links available.")
    else:
        try:
            snapshot = collect()
            print(f"YouTube snapshot: {len(snapshot['videos'])} recent videos, live={bool(snapshot['live'])}")
        except HTTPError as error:
            print(f"YouTube API returned HTTP {error.code}; keeping channel links available.")
        except Exception as error:
            # Exception messages can contain request details. Log only the type.
            print(f"YouTube sync unavailable ({type(error).__name__}); keeping channel links available.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix(".tmp")
    temporary.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(args.output)


if __name__ == "__main__":
    main()
