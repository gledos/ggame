"""Telegram 频道的网页版。"""

from __future__ import annotations

import datetime as dt
import re

from site_rules.base import Site


def metadata(url: str, html: str) -> dict[str, str]:
    """频道页一次列出许多条消息，日期用网址里那一条的。"""
    message = re.match(r"https?://t\.me/s/([^/?#]+)/(\d+)", url)
    sent = message and re.search(rf'href="https://t\.me/{re.escape(message[1])}/{message[2]}"[^>]*>\s*<time datetime="([^"]+)"', html, re.I)
    if not sent:
        return {}
    return {"date": dt.datetime.fromisoformat(sent[1]).astimezone(dt.timezone(dt.timedelta(hours=8))).date().isoformat()}


SITES = [Site("Telegram", ("t.me",), channel=False, metadata=metadata)]
