"""Facebook 公开帖子。视频由 parsehub 处理。"""

from __future__ import annotations

import datetime as dt
import html
import re
import urllib.parse
from pathlib import Path

from site_rules.base import Site

POST = re.compile(r"(?!.*(?:/videos/|/reel/|/share/[vr]/|/watch))")


def post(url: str, folder: Path):
    """Facebook 公开帖子用 facebed 的预览页，不需要账号。"""
    import requests

    from post import BEIJING, Post, download, fail

    parts = urllib.parse.urlsplit(url)
    mirror = urllib.parse.urlunsplit(("https", "www.facebed.com", parts.path, parts.query, ""))
    page = requests.get(mirror, headers={"User-Agent": "TelegramBot (like TwitterBot)"}, timeout=40).text
    meta: dict[str, list[str]] = {}
    for name, value in re.findall(r'<meta property="(og:[\w:]+)" content="([^"]*)"', page):
        meta.setdefault(name, []).append(html.unescape(value))
    text = "".join(meta.get("og:description", []))
    if not text and not meta.get("og:image"):
        fail("facebed 没有取到这条帖子，可能要登录或已经删除。")
    when = re.search(r"(\d{4}/\d\d/\d\d \d\d:\d\d):\d\d UTC([+-]\d\d)", "".join(meta.get("og:site_name", [])))
    date = dt.datetime.strptime(when[1] + when[2] + "00", "%Y/%m/%d %H:%M%z").astimezone(BEIJING).strftime("%Y-%m-%d %H:%M") if when else ""
    made = Post(urllib.parse.urlunsplit(parts._replace(fragment="")), "", "".join(meta.get("og:title", [])), date, text.strip(), preview=mirror)
    download(made, folder, [(link, ".jpg") for link in meta.get("og:image", [])] + [(link, ".mp4") for link in meta.get("og:video", [])[:1]])
    return made


SITES = [Site("Facebook", ("facebook.com",), post=post, post_pattern=POST)]
