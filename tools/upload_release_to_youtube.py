#!/usr/bin/env python3
"""Upload MP4s from a GitHub Release straight to YouTube (runs on a GitHub runner).

Env:
  YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN  (required)
  GITHUB_TOKEN / GH_TOKEN                                          (required to read release assets)
  GITHUB_REPOSITORY  default: sayedyahyacreates-star/youtube-traveller-assets
  TAG                release tag (default: damascus-long-r39)
  WHICH              both | long | short (default: both)
  PRIVACY            private | unlisted | public (default: private)
"""
import json
import os
import sys
import time
import urllib.request

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as AuthRequest
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

REPO = os.environ.get("GITHUB_REPOSITORY", "sayedyahyacreates-star/youtube-traveller-assets")
TAG = os.environ.get("TAG", "damascus-long-r39")
WHICH = os.environ.get("WHICH", "both").strip().lower()
PRIVACY = os.environ.get("PRIVACY", "private").strip().lower()
GH_TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")

LONG_META = {
    "title": "Damascus: 11,000 Years in One City (3D Timelapse to 2027)",
    "tags": ["Damascus", "Syria", "history", "timelapse", "3D timelapse", "city timelapse",
             "Damascus history", "ancient cities", "urban history", "2027"],
}
SHORT_META = {
    "title": "Damascus: 11,000 Years in 100 Seconds (9000 BC → 2027) #shorts",
    "tags": ["Damascus", "Syria", "history", "timelapse", "shorts", "3D timelapse"],
}


def gh_json(url):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {GH_TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "yt-release-uploader",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def download_asset(asset, dest):
    req = urllib.request.Request(asset["url"], headers={
        "Authorization": f"Bearer {GH_TOKEN}",
        "Accept": "application/octet-stream",
        "User-Agent": "yt-release-uploader",
    })
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        while True:
            chunk = r.read(8 * 1024 * 1024)
            if not chunk:
                break
            f.write(chunk)
    mb = os.path.getsize(dest) / 1e6
    print(f"Downloaded {asset['name']}: {mb:.1f} MB in {time.time()-t0:.1f}s", flush=True)


def clean_description(md_text):
    lines = md_text.splitlines()
    out = []
    skip_titles = False
    for line in lines:
        s = line.strip()
        if s.startswith("# ") and not out:
            continue
        if s.startswith("**Title options**"):
            skip_titles = True
            continue
        if skip_titles:
            if s.startswith("- ") or not s:
                continue
            skip_titles = False
        if s.startswith("Duration:") and ".mp4" in s:
            continue
        if s.startswith("## "):
            out.append(s[3:].upper())
            out.append("")
            continue
        out.append(line.rstrip())
    text = "\n".join(out).strip()
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    return text[:4900]


def get_youtube():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube"],
    )
    creds.refresh(AuthRequest())
    print("Refreshed YouTube OAuth access token OK", flush=True)
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def upload_video(yt, path, title, description, tags):
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": "27",  # Education
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": PRIVACY,
            "selfDeclaredMadeForKids": False,
            "notifySubscribers": False,
            "embeddable": True,
            "publicStatsViewable": True,
        },
    }
    media = MediaFileUpload(path, mimetype="video/mp4", resumable=True, chunksize=16 * 1024 * 1024)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)

    resp = None
    attempt = 0
    t0 = time.time()
    while resp is None:
        try:
            status, resp = req.next_chunk(num_retries=2)
            attempt = 0
            if status:
                pct = int(status.progress() * 100)
                if pct % 10 < 2 or pct >= 99:
                    print(f"  [{title[:40]}] upload progress: {pct}% ({time.time()-t0:.0f}s)", flush=True)
        except HttpError as e:
            if e.resp.status in (500, 502, 503, 504, 429):
                attempt += 1
                if attempt > 6:
                    raise
                wait = 2 ** attempt
                print(f"  HttpError {e.resp.status}, retry {attempt}/6 in {wait}s", flush=True)
                time.sleep(wait)
                continue
            print(f"HttpError body: {e.content.decode('utf-8', errors='replace')[:500]}", flush=True)
            raise
        except Exception as e:
            attempt += 1
            if attempt > 6:
                raise
            wait = 2 ** attempt
            print(f"  Connection error ({type(e).__name__}: {e}), retry {attempt}/6 in {wait}s", flush=True)
            time.sleep(wait)
            continue

    vid = resp["id"]
    actual_privacy = resp.get("status", {}).get("privacyStatus", "unknown")
    url = f"https://youtu.be/{vid}"
    print(f"UPLOADED: {url} | requested={PRIVACY} actual={actual_privacy}", flush=True)
    if actual_privacy != PRIVACY:
        print("NOTE: YouTube overrode privacyStatus (unverified API projects force private until audited).", flush=True)
    return vid, url, actual_privacy


def upload_captions(yt, video_id, srt_path):
    try:
        yt.captions().insert(
            part="snippet",
            body={"snippet": {"videoId": video_id, "language": "en", "name": "English", "isDraft": False}},
            media_body=MediaFileUpload(srt_path, mimetype="application/octet-stream"),
        ).execute()
        print(f"Uploaded English captions to {video_id}", flush=True)
    except Exception as e:
        print(f"Caption upload skipped/failed (video is fine): {e}", flush=True)


def main():
    assert WHICH in ("both", "long", "short"), f"bad WHICH={WHICH}"
    assert PRIVACY in ("private", "unlisted", "public"), f"bad PRIVACY={PRIVACY}"

    rel = gh_json(f"https://api.github.com/repos/{REPO}/releases/tags/{TAG}")
    assets = {a["name"]: a for a in rel["assets"]}
    work = "/tmp/yt_upload"
    os.makedirs(work, exist_ok=True)

    yt = get_youtube()
    summary = [f"## YouTube upload from release `{TAG}`\n"]
    long_url = None

    if WHICH in ("both", "long"):
        mp4 = f"{work}/long.mp4"
        download_asset(assets["damascus-long.mp4"], mp4)
        desc = None
        if "description.md" in assets:
            p = f"{work}/description.md"
            download_asset(assets["description.md"], p)
            desc = clean_description(open(p, encoding="utf-8").read())
        if not desc:
            desc = "Damascus from 9000 BC to 2027 over real satellite imagery.\n\n#damascus #history #timelapse #syria"
        vid, long_url, priv = upload_video(yt, mp4, LONG_META["title"], desc, LONG_META["tags"])
        summary.append(f"- **Long (1920×1080)** — {long_url} (privacy: `{priv}`)")
        os.remove(mp4)

        if "captions-long.srt" in assets:
            srt = f"{work}/captions.srt"
            download_asset(assets["captions-long.srt"], srt)
            upload_captions(yt, vid, srt)

    if WHICH in ("both", "short"):
        mp4 = f"{work}/short.mp4"
        download_asset(assets["damascus-short.mp4"], mp4)
        desc = "Damascus grows from a Neolithic spring-side village (9000 BC) to a capital of ~2.7 million — 11,000 years over real satellite imagery.\n\n"
        if long_url:
            desc += f"Watch the full 8-minute film: {long_url}\n\n"
        desc += "Imagery: Esri World Imagery / NASA Blue Marble. Population figures are approximate historical estimates; 2027 footprint is a projection. Narration: synthetic voice.\n\n#damascus #history #timelapse #syria #shorts"
        vid, surl, priv = upload_video(yt, mp4, SHORT_META["title"], desc, SHORT_META["tags"])
        summary.append(f"- **Short (1080×1920)** — {surl} (privacy: `{priv}`)")
        os.remove(mp4)

    text = "\n".join(summary)
    print(text, flush=True)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
