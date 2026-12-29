"""哔哩哔哩：视频和专栏。动态由 parsehub 处理。"""

from __future__ import annotations

import contextlib
import re
import urllib.parse
from pathlib import Path

from site_rules.base import Site

BILI_VIDEO = re.compile(r"bilibili\.com/video/(BV[A-Za-z0-9]{10}|av\d+)")
COLUMN = re.compile(r"https?://(?:www\.)?bilibili\.com/read/(?:mobile/)?cv(\d+)")
COLUMN_JS = """() => {
    const text = s => document.querySelector(s)?.innerText?.trim() || "";
    const body = document.querySelector(".opus-module-content, #read-article-holder");
    return {title: text(".opus-module-title, .title-container .title"), author: text(".opus-module-author__name, .up-name"),
            date: text(".opus-module-author__pub, .publish-text"), text: body?.innerText || "",
            images: [...(body?.querySelectorAll("img") || [])].map(i => i.dataset.src || i.src)
                .filter(u => /hdslb\\.com\\/bfs\\/(article|new_dyn)/.test(u)).map(u => u.split("@")[0])};
}"""


def metadata(url: str, html: str) -> dict[str, str]:
    from judge import bilibili_video

    video = bilibili_video(html)
    return {"title": video["title"], "author": video["author"], "site": "哔哩哔哩", "date": video["date"]} if video else {}


def refine(post, url: str, raw: dict) -> None:
    """补上哔哩哔哩视频的标题、作者、日期和简介，公开接口，不用登录。取不到时不影响正文。"""
    import requests

    from chrome import direct
    from post import BROWSER, beijing

    match = BILI_VIDEO.search(post.url) or BILI_VIDEO.search(url)
    if not match:
        return
    number = match[1]
    query = {"bvid": number} if number.startswith("BV") else {"aid": number[2:]}
    with contextlib.suppress(requests.RequestException, ValueError), direct():
        data = requests.get("https://api.bilibili.com/x/web-interface/view", params=query, timeout=20,
                            headers={"User-Agent": BROWSER, "Referer": "https://www.bilibili.com/"}).json().get("data")
        if data:
            post.title, post.author, post.date = data["title"], data["owner"]["name"], beijing(data["pubdate"])
            post.text = (data.get("desc") or "").strip() or post.text


def post(url: str, folder: Path):
    """哔哩哔哩专栏：用 Chrome 打开网页取全文，parsehub 不支持专栏，图文接口又只有摘要。"""
    from playwright.sync_api import Error

    from chrome import direct
    from post import Post, chrome_page, download, fail

    page_url = f"https://www.bilibili.com/read/cv{COLUMN.match(url)[1]}"
    data: dict = {}
    with chrome_page("专栏网页") as page:
        page.goto(page_url, wait_until="domcontentloaded", timeout=30000)
        for second in range(1, 25):
            page.wait_for_timeout(1000)
            if second % 8 == 0:  # 有时只出来一个空壳，重新加载就好
                page.goto(page_url, wait_until="domcontentloaded", timeout=30000)
            if "/read/error" in page.url:
                fail("这篇专栏不存在或已经删除。")
            with contextlib.suppress(Error):  # 正在跳转时读不到
                data = page.evaluate(COLUMN_JS)
            if data.get("text"):
                break
    if not data.get("text"):
        fail("专栏网页里没有找到正文，可能已经删除，或要人机验证。")
    when = re.search(r"(\d{4})年(\d\d)月(\d\d)日(?: (\d\d:\d\d))?", data["date"])
    made = Post(page_url, data["title"], data["author"], f"{when[1]}-{when[2]}-{when[3]} {when[4] or ''}".strip() if when else "", data["text"].strip())
    made.preview = page_url.replace("www.bilibili.com", "www.vxbilibili.com")  # 哔哩哔哩给 Telegram 的是验证码页
    with direct():
        download(made, folder, [(link, Path(urllib.parse.urlsplit(link).path).suffix or ".jpg") for link in data["images"]])
    return made


SITES = [Site("哔哩哔哩", ("bilibili.com",), metadata=metadata, post=post, post_pattern=COLUMN, refine=refine)]
