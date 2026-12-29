"""微信公众号。"""

from __future__ import annotations

import datetime as dt
import re
from html import unescape

from site_rules.base import Site, host_of


def metadata(url: str, html: str) -> dict[str, str]:
    if host_of(url) != "mp.weixin.qq.com":
        return {}
    nickname = (re.search(r'var nickname = htmlDecode\("([^"]+)"\)', html)
                or re.search(r"\bnick_name: '([^'\\]+)',\s*round_head_img", html))
    created = re.search(r'var ct = "(\d{9,11})"', html)
    title = re.search(r'<meta property="og:title" content="([^"]*)"', html)
    text = unescape(title[1]).split("\\n")[0].strip() if title else ""
    return {"author": nickname[1] if nickname else "", "site": "微信公众号",
            "date": dt.datetime.fromtimestamp(int(created[1]), dt.timezone(dt.timedelta(hours=8))).date().isoformat() if created else "",
            "title": text if len(text) <= 100 else text[:60] + "……"}  # 短文没有标题，这里是全文


SITES = [Site("微信", ("weixin.qq.com",), metadata=metadata)]
