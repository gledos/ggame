"""小红书。它把第三方脚本当成违规，警告过 Lia 的账号：不用账号，不读 Cookie（chrome.py 的 NO_COOKIES）。"""

from __future__ import annotations

import datetime as dt
import re
import urllib.parse
from html import unescape

from site_rules.base import Site, without_query

BEIJING = dt.timezone(dt.timedelta(hours=8))
NOTE = re.compile(r"^https?://(?:www\.)?(xiaohongshu|rednote)\.com/(?:explore|discovery/item)/([0-9a-f]{24})\b.*$")


def cited_url(url: str) -> str:
    """要带 xsec_token 才打得开，但那是临时的访问参数，不写进脚注，也不发出去。"""
    if note := NOTE.match(url):
        return f"https://www.{note[1]}.com/explore/{note[2]}"
    parts = urllib.parse.urlsplit(url)
    query = "&".join(part for part in parts.query.split("&") if not part.startswith("xsec_"))
    return urllib.parse.urlunsplit(parts._replace(query=query))


def public_url(url: str) -> str:
    return without_query(cited_url(url)).replace("/discovery/item/", "/explore/")


def problem(url: str) -> str:
    return "" if "xsec_token=" in url else "小红书要用带 xsec_token 的完整链接，请在 App 或网页上复制。"


def metadata(url: str, html: str) -> dict[str, str]:
    """笔记编号前 8 位是发布时间，网页上只写「昨天」「2 天前」；没有标题的笔记，og:title 是用制表符分段的全文。"""
    note = NOTE.match(url)
    if not note:
        return {}
    found = {"site": "小红书", "date": dt.datetime.fromtimestamp(int(note[2][:8], 16), BEIJING).date().isoformat()}
    if title := re.search(r'<meta property="?og:title"? content="([^"]*)"', html):
        text = re.split(r"\s*[\t\n]\s*", re.sub(r"\s*- 小红书$", "", unescape(title[1])).strip())[0]
        found["title"] = text if len(text) <= 100 else text[:60] + "……"
    return found


SITES = [
    Site("小红书", ("xiaohongshu.com", "rednote.com"), cited_url=cited_url, public_url=public_url, metadata=metadata, problem=problem),
    Site("小红书", ("xhslink.com",)),
]
