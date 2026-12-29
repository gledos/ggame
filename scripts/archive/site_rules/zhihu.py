"""知乎，正文要登录才能看。"""

from __future__ import annotations

from site_rules.base import Site, without_query

SITES = [Site("知乎", ("zhihu.com",), public_url=without_query, login=("z_c0", (".zhihu.com", "www.zhihu.com", "zhuanlan.zhihu.com")))]
