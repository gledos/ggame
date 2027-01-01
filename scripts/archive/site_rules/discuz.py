"""Discuz 论坛程序，许多网站在用，看网页认，不看域名。"""

from __future__ import annotations

import re
from html import unescape


def is_thread(html: str) -> bool:
    return bool(re.search(r'\bid="?(?:authorposton|postmessage_)\d', html))


def metadata(url: str, html: str) -> dict[str, str]:
    """第一页第一层是楼主。识别库会把「发表于」当成作者。"""
    if not re.search(r'\bid="?authorposton\d', html) or not re.search(r"/thread-\d+-1-|[?&]tid=\d+(?!.*[?&]page=(?!1(?:&|$)))", url):
        return {}
    # 浏览器存下的网页会省掉属性的引号
    poster = re.search(r'class="?authi"?>\s*<a\b[^>]*>([^<]+)</a>', html)
    posted = re.search(r'\bid="?authorposton\d+"?[^>]*>(?:\s|&nbsp;|<[^>]*>|发表于|發表於)*?(?:<span title="|(?=\d))(\d{4})-(\d\d?)-(\d\d?)', html)
    return {"author": unescape(poster[1]).strip() if poster else "",
            "date": f"{posted[1]}-{int(posted[2]):02}-{int(posted[3]):02}" if posted else ""}
