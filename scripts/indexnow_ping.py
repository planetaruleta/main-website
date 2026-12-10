#!/usr/bin/env python3
"""Tell IndexNow (Bing, Yandex, Seznam, Naver) that pages changed.

The IndexNow key lives in a file at the repo root named "<key>.txt" whose only
content is the key. After the site is published, that file is served at
https://www.planetaruleta.com/<key>.txt, which is how IndexNow checks that the
ping comes from the site owner.

Dry-run by default: it prints the JSON it would send and sends nothing.
Add --send to actually POST to https://api.indexnow.org/indexnow.

Usage:
  python3 scripts/indexnow_ping.py --sitemap                         # dry-run, all live sitemap URLs
  python3 scripts/indexnow_ping.py https://www.planetaruleta.com/retiros/
  python3 scripts/indexnow_ping.py --sitemap --send                  # send all live sitemap URLs
  python3 scripts/indexnow_ping.py --sitemap --sitemap-file sitemap.xml   # use a local sitemap copy

Exit codes: 0 ok (dry-run or IndexNow answered 200/202), 1 bad input, 2 IndexNow rejected or network error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
HOST = "www.planetaruleta.com"
ORIGIN = f"https://{HOST}"
LIVE_SITEMAP = f"{ORIGIN}/sitemap.xml"
ENDPOINT = "https://api.indexnow.org/indexnow"
KEY_FILE_RE = re.compile(r"^[a-f0-9]{8,128}$")
MAX_URLS = 10_000  # IndexNow limit per POST
USER_AGENT = "planetaruleta-indexnow/1.0 (+https://www.planetaruleta.com/)"


def find_key(root: Path) -> tuple[str, Path]:
    """Return (key, key file path) for the single <hex key>.txt file at the repo root."""
    found = []
    for f in sorted(root.glob("*.txt")):
        if not KEY_FILE_RE.match(f.stem):
            continue
        try:
            body = f.read_text(encoding="utf-8").strip()
        except UnicodeDecodeError:
            continue
        if body == f.stem:
            found.append(f)
    if not found:
        raise SystemExit("error: no IndexNow key file (<32-char hex>.txt containing the key) at the repo root")
    if len(found) > 1:
        names = ", ".join(f.name for f in found)
        raise SystemExit(f"error: more than one IndexNow key file at the repo root: {names}")
    return found[0].stem, found[0]


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def sitemap_urls(source: str | None) -> list[str]:
    if source:
        data = Path(source).read_bytes()
        label = source
    else:
        data = fetch(LIVE_SITEMAP)
        label = LIVE_SITEMAP
    tree = ET.fromstring(data)
    urls = [el.text.strip() for el in tree.iter() if el.tag.endswith("}loc") or el.tag == "loc"]
    urls = [u for u in urls if u]
    print(f"read {len(urls)} <loc> entries from {label}", file=sys.stderr)
    return urls


def normalize(url: str) -> str:
    url = url.strip()
    if url.startswith("/"):
        url = ORIGIN + url
    return url


def validate(urls: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for raw in urls:
        u = normalize(raw)
        parts = urlsplit(u)
        if parts.scheme != "https" or parts.hostname != HOST:
            raise SystemExit(f"error: URL is not on {ORIGIN}: {raw}")
        if u not in seen:
            seen.add(u)
            out.append(u)
    if not out:
        raise SystemExit("error: no URLs given (pass URLs or --sitemap)")
    if len(out) > MAX_URLS:
        raise SystemExit(f"error: {len(out)} URLs, IndexNow allows at most {MAX_URLS} per request")
    return out


def send(payload: dict) -> int:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT,
        data=body,
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            status = r.status
            text = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        status = e.code
        text = e.read().decode("utf-8", "replace")
    except urllib.error.URLError as e:
        print(f"network error: {e.reason}", file=sys.stderr)
        return 2
    meaning = {
        200: "OK, URLs submitted",
        202: "Accepted, key validation pending",
        400: "Bad request",
        403: "Forbidden: key not valid (key file missing or not matching yet)",
        422: "Unprocessable: URLs do not belong to the host or key mismatch",
        429: "Too many requests",
    }.get(status, "")
    print(f"IndexNow HTTP {status} {meaning}".rstrip())
    if text.strip():
        print(text.strip())
    return 0 if status in (200, 202) else 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("urls", nargs="*", help=f"URLs to ping (absolute on {ORIGIN}, or paths like /retiros/)")
    ap.add_argument("--sitemap", action="store_true", help=f"add every URL in the live sitemap ({LIVE_SITEMAP})")
    ap.add_argument("--sitemap-file", help="read the sitemap from a local file instead of the live site (implies --sitemap)")
    ap.add_argument("--send", action="store_true", help="actually POST to IndexNow (default: dry-run, send nothing)")
    args = ap.parse_args(argv)

    key, key_file = find_key(ROOT)
    urls = list(args.urls)
    if args.sitemap or args.sitemap_file:
        urls += sitemap_urls(args.sitemap_file)
    urls = validate(urls)

    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": f"{ORIGIN}/{key_file.name}",
        "urlList": urls,
    }
    print(f"key file: {key_file.name} ({len(key)} chars)")
    print(f"URLs: {len(urls)}")
    print(json.dumps(payload, indent=2))

    if not args.send:
        print("\nDRY RUN: nothing sent. Add --send to POST this to " + ENDPOINT)
        return 0
    print(f"\nPOST {ENDPOINT}")
    return send(payload)


if __name__ == "__main__":
    sys.exit(main())
