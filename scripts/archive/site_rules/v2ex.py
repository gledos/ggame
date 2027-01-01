"""V2EX：帖子网页拦截脚本，改用公开接口取正文和回复，不用登录。"""

from __future__ import annotations

import datetime as dt
import json
import re
import urllib.request
from html import escape, unescape

from download import ARCHIVE_UA
from site_rules.base import Site

THREAD = re.compile(r"https?://(?:www\.)?v2ex\.com/(?:amp/)?t/(\d+)")
BEIJING = dt.timezone(dt.timedelta(hours=8))


def ask(path: str) -> list[dict]:
    request = urllib.request.Request(f"https://www.v2ex.com/api/{path}", headers={"User-Agent": ARCHIVE_UA})
    with urllib.request.urlopen(request, timeout=30) as answer:
        return json.load(answer)


def written(item: dict) -> str:
    """作者和发布时间。"""
    return (f'<b>{escape((item.get("member") or {}).get("username") or "（账号已注销）")}</b> '
            f'<time>{dt.datetime.fromtimestamp(item["created"], BEIJING):%Y-%m-%d %H:%M:%S}</time>')


def text(item: dict) -> str:
    return re.sub(r"(?is)<script\b.*?</script\s*>", "", item.get("content_rendered") or "")


def page(url: str) -> bytes:
    """帖子和全部回复，拼成单页 HTML。主楼或回复有一样取不到就返回空，不存半份。"""
    if not (thread := THREAD.match(url)):
        return b""
    try:
        topics = ask(f"topics/show.json?id={thread[1]}")
        if not topics:
            return b""
        topic, replies = topics[0], ask(f"replies/show.json?topic_id={thread[1]}")
        count = f"{len(replies)} 条回复" + ("" if len(replies) == topic["replies"] else f"（网站显示 {topic['replies']} 条）")
        said = "".join(f'<li id="r_{reply["id"]}">{written(reply)}<div>{text(reply)}</div></li>\n' for reply in replies)
        return f"""<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>{escape(topic["title"])} - V2EX</title></head><body>
<article data-v2ex="{thread[1]}"><h1>{escape(topic["title"])}</h1>
<p>{escape(topic["node"]["title"])} · {written(topic)}</p>
{text(topic)}</article>
<h2>{count}</h2><ol>
{said}</ol>
<footer>由 V2EX 公开接口的内容拼成，时间为北京时间。原网址：<a href="{escape(url)}">{escape(url)}</a></footer></body></html>""".encode()
    except (OSError, ValueError, KeyError, TypeError):
        return b""


def metadata(url: str, html: str) -> dict[str, str]:
    """只认上面拼成的网页。"""
    found = re.search(r'<article data-v2ex="?\d+"?><h1>(.*?)</h1>\s*<p>.*?<b>(.*?)</b> <time>(\d{4}-\d\d-\d\d)', html, re.S)
    return {"title": unescape(found[1]), "author": unescape(found[2]), "site": "V2EX", "date": found[3]} if found else {}


SITES = [Site("V2EX", ("v2ex.com",), channel=False, metadata=metadata, page=page, profile="https://www.v2ex.com/member/{}")]
