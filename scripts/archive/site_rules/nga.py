"""NGA 论坛，要登录才能看。"""

from __future__ import annotations

import html
import json
import re
import urllib.parse
from pathlib import Path

from site_rules.base import Site, without_fragment

NGA = re.compile(r"https?://(?:[\w-]+\.)?(?:nga\.cn|nga\.178\.com|ngabbs\.com|ngacn\.cc)/read\.php\?(?:.*&)?(pid|tid)=(\d+)")


def login_url(url: str) -> str:
    """NGA 的账号登录在 bbs.nga.cn，别的域名都换成它；其它网站不变。"""
    return re.sub(r"^https?://(?:(?:bbs\.)?nga\.178\.com|(?:bbs\.)?ngabbs\.com|(?:bbs|g|www)\.nga\.cn|nga\.cn)(?=/)", "https://bbs.nga.cn", url)


def public_url(url: str) -> str:
    if not NGA.match(url):
        return without_fragment(url)
    query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
    kind = "pid" if query.get("pid") else "tid"  # 同时有 pid 时指的是那一层
    return f"https://bbs.nga.cn/read.php?{kind}={query[kind]}"


def plain(text: str) -> str:
    """NGA 的论坛代码转成纯文字。"""
    from post import strip_html

    text = strip_html(text)
    text = re.sub(r"\[(img|flash|album)[^\]]*\].*?\[/\1\]", "〔图〕", text, flags=re.S)
    text = re.sub(r"\[url=([^\]]+)\](.*?)\[/url\]", lambda m: m[2] if m[1] == m[2] else f"{m[2]}（{m[1]}）", text, flags=re.S)
    text = re.sub(r"\[s:[^:\]]*:([^\]]+)\]", r"[\1]", text)
    text = re.sub(r"\[quote\]", "\n引用：", text).replace("[/quote]", "\n")
    text = re.sub(r"\[/?(?:b|i|u|del|url|h|size|color|font|align|list|\*|table|tr|td\d*|collapse|pid|tid|uid|code|l|r|dice|randomblock)(?:[= ][^\]]*)?\]", "", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def post(url: str, folder: Path):
    """NGA 要登录，账号登录在 bbs.nga.cn，别的域名都换成它。只取主楼，网址有 pid 时取那一层。"""
    import requests

    from chrome import direct
    from post import BROWSER, Post, chrome_cookies, download_in_chrome, fail

    cookies = chrome_cookies((".nga.cn", "bbs.nga.cn"))
    if "ngaPassportCid" not in cookies:
        fail("Chrome 里没有登录 NGA（bbs.nga.cn）。")
    clean = public_url(url)
    with direct():
        reply = requests.get(clean + "&__output=11", cookies=cookies, headers={"User-Agent": BROWSER}, timeout=30)
    try:
        data = json.loads(reply.content.decode("gb18030", "replace"), strict=False)["data"]
    except (ValueError, KeyError, TypeError):
        fail(f"NGA 没有返回帖子（{reply.status_code}）。")
    floors = data.get("__R") or {}
    floor = next(iter(floors.values() if isinstance(floors, dict) else floors), None)
    if not floor:
        reason = data.get("__MESSAGE") or {}
        reason = (reason[1] if isinstance(reason, list) else reason.get("1")) if len(reason) > 1 else reply.status_code
        fail(f"NGA 没有这个帖子：{reason}")
    writer = (data.get("__U") or {}).get(str(floor.get("authorid"))) or {}
    title = html.unescape(str(floor.get("subject") or (data.get("__T") or {}).get("subject") or ""))
    if floor.get("lou"):
        title = f"{title}（{floor['lou']} 楼）"
    made = Post(clean, title, str(writer.get("username") or ""), str(floor.get("postdate") or ""), plain(str(floor.get("content") or "")))
    files = floor.get("attachs") or []
    images = [item["attachurl"] for item in (files.values() if isinstance(files, dict) else files) if item.get("type") == "img"]
    images = images or re.findall(r"\[img\]\./(.+?)(?:\.(?:thumb|medium)\.jpg)?\[/img\]", str(floor.get("content") or ""))
    if images:
        download_in_chrome(made, folder, [(f"https://img.nga.cn/attachments/{image}", Path(image).suffix or ".jpg") for image in images])
    return made


SITES = [Site("NGA", ("nga.cn", "nga.178.com", "ngabbs.com", "ngacn.cc"), login_url=login_url, public_url=public_url, post=post, post_pattern=NGA)]
