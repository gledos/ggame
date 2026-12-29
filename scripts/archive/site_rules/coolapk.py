"""酷安动态。网页版只写着「请用酷安手机APP扫码查看详情」，存档和取正文都用看得到正文的 Coolapk1s。"""

from __future__ import annotations

import json
import re
from pathlib import Path

from site_rules.base import Site, without_fragment

FEED = re.compile(r"https?://(?:www\.)?coolapk(?:1s)?\.com/feed/(\d+)")


def open_url(url: str) -> str:
    feed = FEED.match(url)
    return f"https://www.coolapk1s.com/feed/{feed[1]}" if feed else url


def public_url(url: str) -> str:
    feed = FEED.match(url)
    return f"https://www.coolapk.com/feed/{feed[1]}" if feed else without_fragment(url)


def post(url: str, folder: Path):
    """酷安用 Coolapk1s 的网页，不需要分享参数。"""
    import requests

    from chrome import direct
    from post import BROWSER, Post, beijing, download, fail, strip_html

    mirror = open_url(url)
    with direct():
        reply = requests.get(mirror, headers={"User-Agent": BROWSER}, timeout=30)
    found = re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', reply.text, re.S)
    feed = json.loads(found[1])["props"]["pageProps"].get("feed") if found else None
    if not feed:
        fail(f"Coolapk1s 没有这条动态，可能已经删除（{reply.status_code}）。")
    made = Post(public_url(url), feed.get("message_title") or "", feed.get("username") or "",
                beijing(feed["dateline"]) if feed.get("dateline") else "", preview=mirror)
    images = [image for image in feed.get("picArr") or [] if image]
    blocks = json.loads(feed.get("message_raw_output") or "[]") or []  # 图文混排的长文
    if blocks:
        made.text = "\n\n".join(strip_html(b.get("message") or "") if b.get("type") == "text" else "〔图〕" for b in blocks).strip()
        images = images or [b["url"] for b in blocks if b.get("type") == "image" and b.get("url")]
    made.text = made.text or strip_html(feed.get("message") or "")
    with direct():
        download(made, folder, [(image, Path(image).suffix or ".jpg") for image in images])
    return made


SITES = [Site("酷安", ("coolapk.com", "coolapk1s.com"), default_site="酷安", open_url=open_url, public_url=public_url, post=post, post_pattern=FEED)]
