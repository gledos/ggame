"""GreatFire 的检测页会不断更新，日期用最近一次检测的，不用「从某天起受干扰」的那个。"""

from __future__ import annotations

import re

from site_rules.base import Site


def metadata(url: str, html: str) -> dict[str, str]:
    tested = re.search(r"last test(?:ed)?(?: on)? (\d{4}-\d\d-\d\d)", html)
    return {"site": "GreatFire", "date": tested[1] if tested else ""}


SITES = [Site("GreatFire", ("greatfire.org",), channel=False, metadata=metadata)]
