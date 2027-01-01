"""各网站的专门规则，一个网站一个文件。archive.py 和 telegram.py 都从这里查，不要在别处按域名另写判断。

加一个网站：
1. 在这个文件夹新建一个文件，写 SITES = [Site(...)]，能写哪些项目见 base.py。
2. 在下面的 MODULES 里加上它。只有名字、没有规则的网站，写进 PLAIN 就行；另外只知道用户主页网址的，写进 PROFILES。
3. 在 test_site_rules.py 里加一个例子。
回帖也要搜得到的网站，再写进 THREADS，并把 library.py 的 RULES 加一，旧的才会重新提取。

不在这里的：网站能不能网络存档，写在 archive_unavailable.yml；链接旁的图标，写在 scripts/link_icons.py。
"""

from __future__ import annotations

from site_rules import bilibili, bluesky, coolapk, discuz, facebook, github, greatfire, nga, steam, telegram_channel, v2ex, weibo, weixin, x, xiaohongshu, zhihu
from site_rules.base import Site, host_of, without_fragment

MODULES = (xiaohongshu, weibo, zhihu, x, bilibili, weixin, coolapk, nga, facebook, github, greatfire, telegram_channel, steam, v2ex, bluesky)
# 只有名字、没有专门规则的网站
PLAIN = {"douyin.com": "抖音", "douban.com": "豆瓣", "tieba.baidu.com": "百度贴吧", "toutiao.com": "今日头条",
         "bgm.tv": "Bangumi", "bangumi.tv": "Bangumi"}
DOTTED = r"[A-Za-z0-9_]+(?:\.+[A-Za-z0-9_]+)*"  # 用户名中间可以有点，句末的点不算
# 没有别的规则，只知道 @用户名 的主页在哪里
PROFILES = [Site("Misskey", ("misskey.io",), channel=False, profile="https://misskey.io/@{}"),
            Site("Mastodon", ("mastodon.social",), channel=False, profile="https://mastodon.social/@{}"),
            Site("Threads", ("threads.com", "threads.net"), profile="https://www.threads.com/@{}", handle=DOTTED),
            Site("Instagram", ("instagram.com",), profile="https://www.instagram.com/{}/", handle=DOTTED),
            Site("YouTube", ("youtube.com",), profile="https://www.youtube.com/@{}", handle=r"[A-Za-z0-9_]+(?:[.-]+[A-Za-z0-9_]+)*")]
# 回帖也有用的网站：search.py 提取文字时取整页，不挑正文（识别库会丢掉回帖）
THREADS = ("v2ex.com", "nga.cn", "nga.178.com", "ngabbs.com", "tieba.baidu.com", "bgm.tv", "bangumi.tv", "douban.com", "zhihu.com",
           "reddit.com", "jandan.net", "ptt.cc", "gamer.com.tw")
SITES = [site for module in MODULES for site in module.SITES] + PROFILES + [Site(name, (domain,)) for domain, name in PLAIN.items()]
UNKNOWN = Site(channel=False)


def find(url: str) -> Site:
    """这个网址的规则；不认识的网站返回一份空的。"""
    host = host_of(url)
    return next((site for site in SITES if site.covers(host)), UNKNOWN)


def is_thread(url: str, html: str) -> bool:
    """帖子和回复都要的网页：先看网站，再看是不是常见的论坛程序。"""
    return Site(domains=THREADS).covers(host_of(url)) or discuz.is_thread(html)


def site_name(url: str) -> str:
    """telegram.py 能取到正文的网站返回名称，否则返回空。"""
    site = find(url)
    return site.name if site.channel else ""


def open_url(url: str) -> str:
    rule = find(url).open_url
    return rule(url) if rule else url


def login_url(url: str) -> str:
    rule = find(url).login_url
    return rule(url) if rule else url


def cited_url(url: str) -> str:
    rule = find(url).cited_url
    return rule(url) if rule else url


def public_url(url: str) -> str:
    return (find(url).public_url or without_fragment)(url)


def problem(url: str) -> str:
    rule = find(url).problem
    return rule(url) if rule else ""


def poster(url: str):
    """这个网址专用的取正文函数；没有就返回 None，由 parsehub 处理。"""
    site = find(url)
    return site.post if site.post and (not site.post_pattern or site.post_pattern.match(url)) else None


def metadata(url: str, html: str) -> dict[str, str]:
    """网站专门规则读到的标题、作者、网站名和日期，读不到的不列。"""
    rule = find(url).metadata
    found = rule(url, html) if rule else {}
    # 论坛程序不分域名，看网页认
    return discuz.metadata(url, html) | {key: value for key, value in found.items() if value}
