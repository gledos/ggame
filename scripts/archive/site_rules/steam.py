"""Steam 商店。"""

from __future__ import annotations

import re
from html import unescape

from site_rules.base import Site


def metadata(url: str, html: str) -> dict[str, str]:
    """打折时标题前面会多一句「Save 70% on」。"""
    title = re.search(r'<meta property="?og:title"? content="([^"]*)"', html)
    return {"title": re.sub(r"^Save \d+% on |^立省 \d+%\s*[-–]?\s*", "", unescape(title[1])).strip()} if title else {}


SITES = [Site("Steam", ("store.steampowered.com",), channel=False, metadata=metadata)]
