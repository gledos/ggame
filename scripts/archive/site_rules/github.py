"""GitHub。网页里的时间是 UTC，发布日期按北京时间算。"""

from __future__ import annotations

import datetime as dt
import re

from site_rules.base import Site

TIME = r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d))"
# (网址, 时间在网页里的写法)，都是建立时间，不是更新时间
DATES = [(re.compile(rf"https://github\.com/[^/?#]+/[^/?#]+{path}(?:[?#].*)?"), re.compile(pattern + TIME)) for path, pattern in (
    (r"/(?:issues|discussions)/\d+", r'"datePublished":"'),
    (r"/pull/\d+(?:/\w+)?", r'js-timestamp"[^>]*>\s*<relative-time[^>]*\bdatetime="'),
    (r"/commit/\w+", r'"authoredDate":"'),
    (r"/releases/tag/[^/?#]+", r'<relative-time[^>]*\bdatetime="'),
    (r"/?", r'"createdAt":"'),
    (r"/tree/[^?#]+", r'"createdAt":"'),
)]


def metadata(url: str, html: str) -> dict[str, str]:
    for page, pattern in DATES:
        if page.fullmatch(url) and (found := pattern.search(html)):
            sent = dt.datetime.fromisoformat(found[1]).astimezone(dt.timezone(dt.timedelta(hours=8)))
            return {"site": "GitHub", "date": sent.date().isoformat()}
    return {}


SITES = [Site("GitHub", ("github.com",), channel=False, metadata=metadata,
              profile="https://github.com/{}", handle=r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*")]
