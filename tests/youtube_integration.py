#!/usr/bin/env python3
"""Install YouTube snapshot generation and browser rendering. Run from repo root."""
from pathlib import Path
import json

SYNC = r'''#!/usr/bin/env python3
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
'''

# Browser never calls the authenticated API. It reads only the generated snapshot.
BROWSER = r'''
    /* Automatic YouTube snapshot (public metadata only). */
    let youtubeSnapshot = null;
    let renderedVideo = "";
    let youtubeRequest = 0;
    const yt = (key, fallback) => window.churchI18n?.t(`youtube.${key}`, fallback) ?? fallback;
    const videoIdValid = value => typeof value === "string" && /^[A-Za-z0-9_-]{11}$/.test(value);
    function freshSnapshot() {
        const age = Date.now() - Date.parse(youtubeSnapshot?.updatedAt);
        return youtubeSnapshot?.available === true && age >= -300000 && age < 90 * 60000;
    }
    function currentLive() {
        return freshSnapshot() && videoIdValid(youtubeSnapshot?.live?.id) ? youtubeSnapshot.live : null;
    }
    function videoTitle(video) {
        return video.translations?.[language()]?.title || video.title || yt("video", "YouTube video");
    }
    function renderRecentVideos() {
        const grid = document.getElementById("sermon-grid");
        if (!grid) return;
        const videos = freshSnapshot() && Array.isArray(youtubeSnapshot.videos)
            ? youtubeSnapshot.videos.filter(v => v && videoIdValid(v.id)).slice(0, 6) : [];
        grid.replaceChildren();
        for (const video of videos) {
            const card = document.createElement("article");
            card.className = "archive-card";
            const heading = document.createElement("h3");
            heading.textContent = videoTitle(video);
            const link = document.createElement("a");
            link.href = `https://www.youtube.com/watch?v=${video.id}`;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.className = "btn btn-secondary";
            link.textContent = yt("watch", "Watch on YouTube");
            // Only accept actual YouTube thumbnail hosts.
            if (typeof video.thumbnail === "string" && /^https:\/\/(?:i\.ytimg\.com|img\.youtube\.com)\//.test(video.thumbnail)) {
                const img = document.createElement("img");
                img.src = video.thumbnail;
                img.alt = "";
                img.loading = "lazy";
                img.style.cssText = "width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:8px;margin-bottom:12px";
                card.append(img);
            }
            card.append(heading);
            const published = new Date(video.publishedAt);
            if (Number.isFinite(published.getTime())) {
                const time = document.createElement("time");
                time.dateTime = published.toISOString();
                time.textContent = new Intl.DateTimeFormat(locale(), {dateStyle:"medium",timeZone:config.timezone}).format(published);
                card.append(time);
            }
            card.append(link);
            grid.append(card);
        }
        grid.hidden = !videos.length;
    }
    function renderYouTube(force = false) {
        const live = currentLive();
        const nextId = live?.embeddable ? live.id : "";
        if (nextId !== renderedVideo || force) {
            renderedVideo = nextId;
            config.videoId = nextId;
            loadPlayer();
        }
        // When there is a confirmed live result, link to that exact video.
        document.querySelectorAll('.livestream-main a[href*="/live"], .livestream-main a[data-youtube-live]').forEach(link => {
            link.dataset.youtubeLive = "true";
            link.href = live ? `https://www.youtube.com/watch?v=${live.id}` : liveURL;
        });
        updateServiceStatus();
        renderRecentVideos();
    }
    async function refreshYouTube() {
        const request = ++youtubeRequest;
        try {
            const response = await fetch("../data/youtube.json", {cache:"no-store"});
            if (!response.ok) throw new Error("Snapshot unavailable");
            const data = await response.json();
            if (request !== youtubeRequest) return;
            youtubeSnapshot = data;
        } catch (error) {
            if (request !== youtubeRequest) return;
            youtubeSnapshot = null;
        }
        renderYouTube();
    }
'''

MESSAGES = {
    "live": ("Live broadcast detected on YouTube", "Diffusion en direct détectée sur YouTube", "Matangazo ya moja kwa moja yamegunduliwa kwenye YouTube"),
    "video": ("YouTube video", "Vidéo YouTube", "Video ya YouTube"),
    "watch": ("Watch on YouTube", "Regarder sur YouTube", "Tazama kwenye YouTube"),
}


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one match: {old[:90]!r}; no files changed")
    return text.replace(old, new, 1)


def main():
    root = Path.cwd()
    js = root / "js/livestream.js"
    workflow = root / ".github/workflows/deploy.yml"
    html = root / "pages/livestream.html"
    s = js.read_text(encoding="utf-8")
    w = workflow.read_text(encoding="utf-8")
    h = html.read_text(encoding="utf-8")
    if 'id="sermon-grid"' not in h or 'id="youtube-player-template"' not in h:
        raise ValueError("Livestream HTML is missing expected elements")
    if "/* Automatic YouTube snapshot" not in s:
        s = replace_once(s, '    function updateServiceStatus() {\n', '''    function updateServiceStatus() {
        if (currentLive()) {
            status.dataset.status = "live";
            statusText.textContent = yt("live", "Live broadcast detected on YouTube");
            return;
        }
''')
        s = replace_once(s, '    const liveURL = `${config.channelURL}/live`;\n', '    const liveURL = `${config.channelURL}/live`;\n' + BROWSER)
        # Refresh only reloads an active embed; otherwise fallback links remain.
        s = replace_once(s, '        loadPlayer();\n\n        if (message)', '        renderYouTube(true);\n\n        if (message)')
        s = replace_once(s, '        updateServiceStatus();\n        if (playerFeedback)', '        renderYouTube();\n        if (playerFeedback)')
        s = replace_once(s, '    setInterval(updateServiceStatus, 1000);\n\n    loadPlayer();', '''    setInterval(updateServiceStatus, 1000);
    // If the published snapshot ages out, stop claiming it is live.
    setInterval(renderYouTube, 60000);
    setInterval(refreshYouTube, 5 * 60000);
    document.addEventListener("visibilitychange", () => {
        if (!document.hidden) refreshYouTube();
    });
    loadPlayer();
    refreshYouTube();''')
        # Remove the static marker from the dynamic status to avoid language-engine overwrites.
    import re
    h = re.sub(r'(<span\s+id="broadcast-status-text")\s+data-i18n="[^"]+"', r'\1', h)
    if "Generate YouTube snapshot" not in w:
        w = replace_once(w, "  workflow_dispatch:\n", "  workflow_dispatch:\n  schedule:\n    - cron: '7,37 * * * *'\n")
        if "\nconcurrency:" not in w:
            w = replace_once(w, "\njobs:\n", "\nconcurrency:\n  group: website-${{ github.ref }}\n  cancel-in-progress: true\n\njobs:\n")
        w = replace_once(w, "      - name: Upload website\n", '''      - name: Set up Python for YouTube sync
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Generate YouTube snapshot
        env:
          YOUTUBE_API_KEY: ${{ secrets.YOUTUBE_API_KEY }}
        run: python3 scripts/sync_youtube.py --output _site/data/youtube.json

      - name: Upload website
''')
    changes = {js:s, workflow:w, html:h, root / "scripts/sync_youtube.py":SYNC}
    for index, lang in enumerate(("en", "fr", "sw")):
        file = root / f"data/translations/{lang}.json"
        catalog = json.loads(file.read_text(encoding="utf-8"))
        catalog.setdefault("youtube", {}).update({k: v[index] for k,v in MESSAGES.items()})
        changes[file] = json.dumps(catalog, ensure_ascii=False, indent=4) + "\n"
    snapshot = root / "data/youtube.json"
    if not snapshot.exists():
        changes[snapshot] = json.dumps({"available":False,"updatedAt":None,"live":None,"videos":[]}, indent=2) + "\n"
    for path, text in changes.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
            print(f"UPDATED: {path.relative_to(root)}")
    print("YouTube integration installed. Add YOUTUBE_API_KEY to GitHub Actions secrets to activate.")


if __name__ == "__main__":
    main()
