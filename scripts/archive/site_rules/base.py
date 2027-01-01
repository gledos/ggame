"""一个网站的规则有哪些项目。每项都可以不写，不写就按普通网页处理。"""

from __future__ import annotations

import re
import urllib.parse
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Site:
    name: str = ""
    domains: tuple[str, ...] = ()  # 子域名也算
    channel: bool = True  # telegram.py 能取到这个网站的正文
    default_site: str = ""  # 不用看网页就能定下的网站名

    # 网址
    open_url: Callable[[str], str] | None = None  # 存档时改开哪个网址
    login_url: Callable[[str], str] | None = None  # 带账号打开时换成哪个网址
    cited_url: Callable[[str], str] | None = None  # 写进 Zotero 和脚注的网址
    public_url: Callable[[str], str] | None = None  # 发到频道、用来查重的网址

    # 存档：(网址, 网页) → title、author、site、date 里读得到的几项
    metadata: Callable[[str, str], dict[str, str]] | None = None
    page: Callable[[str], bytes] | None = None  # 网页打不开的网站：另外取正文，拼成单页 HTML；取不到时返回空
    untitled: bool = False  # 帖子没有标题：Zotero 里存成论坛帖子，脚注用「」括正文开头

    # 频道转存
    problem: Callable[[str], str] | None = None  # 这个网址不能转存的原因，能转存时为空
    post: Callable | None = None  # (网址, 文件夹) → Post；不写就交给 parsehub
    post_pattern: re.Pattern | None = None  # 只有符合的网址才用 post
    refine: Callable | None = None  # (Post, 网址, 原始数据)：补充 parsehub 的结果
    login: tuple[str, tuple[str, ...]] | None = None  # parsehub 要登录时：(登录后才有的 Cookie 名, 域名)
    profile: str = ""  # 正文里 @用户名 链接到哪里，{} 换成用户名；只凭用户名找不到主页的网站不写
    handle: str = r"[A-Za-z0-9_]+"  # 用户名的正则，要写到整个用户名为止，只认出半个会链接到别人

    def covers(self, host: str) -> bool:
        return any(host == domain or host.endswith("." + domain) for domain in self.domains)


def host_of(url: str) -> str:
    return (urllib.parse.urlsplit(url).hostname or "").lower()


def without_query(url: str) -> str:
    """查询参数只有分享和跟踪信息的网站，全部去掉。"""
    parts = urllib.parse.urlsplit(url)
    return urllib.parse.urlunsplit(("https", parts.netloc, parts.path.rstrip("/"), "", ""))


def without_fragment(url: str) -> str:
    return urllib.parse.urlunsplit(urllib.parse.urlsplit(url)._replace(fragment=""))
