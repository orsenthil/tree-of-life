#!/usr/bin/env python3
"""Fetch Wikipedia summaries, canonical URLs, and high-res thumbnails for all organisms."""

import json
import os
import subprocess
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_IN = ROOT / "data" / "organisms.json"
DATA_OUT = ROOT / "data" / "organisms_enriched.json"
IMG_DIR = ROOT / "assets" / "images"
RAW_DIR = ROOT / "assets" / "raw"

HEADERS = {
    "User-Agent": "TreeOfLifeSVGBuilder/1.0 (https://github.com/local/tree-of-life; educational project)"
}


def http_get_json(url: str, retries: int = 3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            if attempt == retries - 1:
                raise
            time.sleep(0.6 * (attempt + 1))


def http_download(url: str, dest: Path, retries: int = 3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = resp.read()
                dest.write_bytes(data)
                return True
        except Exception as e:
            if attempt == retries - 1:
                return False
            time.sleep(0.8 * (attempt + 1))
    return False


def upscale_thumb_url(url: str, width: int = 480) -> str:
    """If Wikimedia thumb URL has /<N>px-, request a crisp 480px version."""
    import re
    return re.sub(r"/\d+px-", f"/{width}px-", url)


def search_commons_image(query: str):
    """Fallback: search Wikimedia Commons for a clean photo."""
    q = urllib.parse.quote(query)
    url = (
        f"https://commons.wikimedia.org/w/api.php?action=query&generator=search"
        f"&gsrnamespace=6&gsrsearch={q}&gsrlimit=5&prop=imageinfo&iiprop=url|mime"
        f"&iiurlwidth=480&format=json"
    )
    try:
        data = http_get_json(url)
        pages = data.get("query", {}).get("pages", {})
        for p in pages.values():
            ii = (p.get("imageinfo") or [{}])[0]
            mime = ii.get("mime", "")
            if mime in ("image/jpeg", "image/png", "image/webp"):
                return ii.get("thumburl") or ii.get("url")
    except Exception:
        pass
    return None


def fetch_one(org: dict) -> dict:
    oid = org["id"]
    wiki_title = org["wiki"]
    out_jpg = IMG_DIR / f"{oid}.jpg"

    encoded = urllib.parse.quote(wiki_title, safe="")
    summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{encoded}"
    wiki_url = f"https://en.wikipedia.org/wiki/{wiki_title}"
    extract = ""
    thumb_url = None
    orig_url = None

    try:
        summary = http_get_json(summary_url)
        wiki_url = summary.get("content_urls", {}).get("desktop", {}).get("page", wiki_url)
        extract = summary.get("extract", "")
        if "thumbnail" in summary and summary["thumbnail"].get("source"):
            thumb_url = summary["thumbnail"]["source"]
        if "originalimage" in summary and summary["originalimage"].get("source"):
            orig_url = summary["originalimage"]["source"]
    except Exception as e:
        print(f"  [WARN] summary failed for {oid} ({wiki_title}): {e}")

    img_ok = out_jpg.exists() and out_jpg.stat().st_size > 1500
    if not img_ok:
        time.sleep(0.15)
        raw_path = RAW_DIR / f"{oid}.img"
        candidates = [u for u in (thumb_url, orig_url) if u]
        ok = False
        for url in candidates:
            if http_download(url, raw_path):
                ok = True
                break
        if not ok:
            alt = search_commons_image(f"{org['name']} {org['sci']}") or search_commons_image(org["name"])
            if alt:
                ok = http_download(alt, raw_path)
        if ok and raw_path.exists() and raw_path.stat().st_size > 500:
            res = subprocess.run(
                [
                    "magick",
                    f"{raw_path}[0]",
                    "-background", "white",
                    "-alpha", "remove",
                    "-alpha", "off",
                    "-auto-orient",
                    "-resize", "320x320^",
                    "-gravity", "center",
                    "-extent", "320x320",
                    "-strip",
                    "-quality", "84",
                    str(out_jpg),
                ],
                capture_output=True,
                text=True,
            )
            img_ok = res.returncode == 0 and out_jpg.exists() and out_jpg.stat().st_size > 1000
            if not img_ok:
                print(f"  [WARN] magick failed for {oid}: {res.stderr.strip()[:120]}")

    enriched = dict(org)
    enriched["wiki_url"] = wiki_url
    enriched["extract"] = extract[:280].rsplit(" ", 1)[0] + ("..." if len(extract) > 280 else "") if extract else ""
    enriched["image_ok"] = img_ok
    enriched["image_file"] = f"assets/images/{oid}.jpg" if img_ok else None
    return enriched


def main():
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    orgs = json.loads(DATA_IN.read_text(encoding="utf-8"))
    print(f"Fetching Wikipedia metadata & photos for {len(orgs)} organisms...")

    results = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = {pool.submit(fetch_one, o): o["id"] for o in orgs}
        done = 0
        for fut in as_completed(futs):
            done += 1
            res = fut.result()
            results[res["id"]] = res
            if done % 20 == 0 or done == len(orgs):
                ok_count = sum(1 for r in results.values() if r["image_ok"])
                print(f"  Progress: {done}/{len(orgs)} ({ok_count} images OK)")

    ordered = [results[o["id"]] for o in orgs]
    DATA_OUT.write_text(json.dumps(ordered, indent=2, ensure_ascii=False), encoding="utf-8")

    missing = [r["id"] for r in ordered if not r["image_ok"]]
    print(f"\nDone! {len(ordered) - len(missing)}/{len(ordered)} images fetched.")
    if missing:
        print("Missing images:", missing)


if __name__ == "__main__":
    main()
