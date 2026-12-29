"""X（Twitter）。"""

from __future__ import annotations

import datetime as dt
import re
from html import unescape

from footnote import TWEET_URL, old_tweet, tweet_time
from site_rules.base import Site, without_fragment


def public_url(url: str) -> str:
    tweet = TWEET_URL.match(url)
    return f"https://x.com/{tweet[1]}/status/{tweet[2]}" if tweet else without_fragment(url)


def metadata(url: str, html: str) -> dict[str, str]:
    """发布时间写在推文编号里；通用识别会读到注册日期之类。"""
    tweet = TWEET_URL.match(url)
    if not tweet:
        return {}
    sent = dt.datetime.fromtimestamp(tweet_time(int(tweet[2])), dt.timezone(dt.timedelta(hours=8)))
    found = {"date": sent.date().isoformat(), "site": "Twitter" if old_tweet(url) else "X"}
    head = re.search(r"<title[^>]*>\s*(?:\(\d+\) )?(.+?) (?:on|在) (?:Twitter|X)(?:\s*[:：]\s*[\"“](.+?)[\"”]\s*(?:/ (?:Twitter|X))?\s*)?</title>", unescape(html), re.S)
    if head:
        text = re.sub(r"\s*https?://t\.co/\S+", "", head[2] or "").strip()
        found |= {"author": head[1].strip(), "title": re.sub(r"\s+", " ", text if len(text) <= 60 else text[:60] + "……")}
    return found


def post(url: str, folder):
    """推文用 FxTwitter 的公开接口，不需要账号。"""
    import requests

    from post import Post, beijing, download, fail

    user, number = TWEET_URL.match(url).group(1, 2)
    reply = requests.get(f"https://api.fxtwitter.com/{user}/status/{number}", timeout=30,
                         headers={"User-Agent": "ggame-archive"})
    try:
        tweet = reply.json().get("tweet")
    except ValueError:
        tweet = None
    if not tweet:
        fail(f"FxTwitter 没有返回推文（{reply.status_code}）。")
    text = tweet.get("text") or ""
    media = list((tweet.get("media") or {}).get("all") or [])
    if quote := tweet.get("quote"):
        text += f"\n\n引用 {quote['author']['name']}（@{quote['author']['screen_name']}）：\n{quote.get('text') or ''}"
        media += (quote.get("media") or {}).get("all") or []
    made = Post(public_url(tweet.get("url") or url), "", f"{tweet['author']['name']}（@{tweet['author']['screen_name']}）",
                beijing(tweet["created_timestamp"]), text.strip())
    download(made, folder, [(item["url"], ".jpg" if item["type"] == "photo" else ".mp4") for item in media])
    made.preview = made.url.replace("https://x.com/", "https://fxtwitter.com/", 1)  # x.com 的预览常常没有正文
    return made


RULES = {"public_url": public_url, "metadata": metadata, "post": post, "post_pattern": TWEET_URL}
SITES = [Site("X", ("x.com",), **RULES), Site("Twitter", ("twitter.com",), **RULES)]
