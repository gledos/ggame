"""发到频道的一条内容，以及各网站取正文时共用的下载、打开网页等功能。"""

from __future__ import annotations

import contextlib
import datetime as dt
import html
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import requests

from chrome import ChromeError, headless_page, read_cookies

BEIJING = dt.timezone(dt.timedelta(hours=8))
BROWSER = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0 Safari/537.36"


@dataclass
class Post:
    url: str
    title: str = ""
    author: str = ""
    date: str = ""
    text: str = ""
    files: list[Path] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    preview: str = ""  # 用来生成预览的网址，默认和 url 相同


def fail(message: str) -> None:
    sys.exit(f"telegram.py: {message}")


def beijing(seconds: float) -> str:
    return dt.datetime.fromtimestamp(seconds, BEIJING).strftime("%Y-%m-%d %H:%M")


def chrome_cookies(hosts: tuple[str, ...]) -> dict[str, str]:
    """从本机 Chrome 读指定域名的 Cookie，只留在内存里。"""
    try:
        return {item["name"]: item["value"] for item in read_cookies(hosts)}
    except ChromeError as error:
        fail(str(error))


@contextlib.contextmanager
def chrome_page(what: str):
    """正式版 Chrome 的无窗口临时会话，没有登录，用完就关。"""
    try:
        with headless_page() as page:
            yield page
    except ChromeError as error:
        fail(f"{what}没有打开（{error}）。")


def strip_html(text: str) -> str:
    text = re.sub(r"<br\s*/?>", "\n", text)
    return html.unescape(re.sub(r"</?[a-zA-Z][^>]*>", "", text)).strip()


def download(post: Post, folder: Path, items: list[tuple[str, str]]) -> None:
    """按顺序下载，失败的写进消息的注。"""
    for index, (link, suffix) in enumerate(items):
        path = folder / f"{index:02d}{suffix}"
        try:
            with requests.get(link, timeout=60, stream=True, headers={"User-Agent": BROWSER, "Referer": post.url}) as body:
                body.raise_for_status()
                with path.open("wb") as out:
                    for chunk in body.iter_content(1 << 16):
                        out.write(chunk)
            post.files.append(path)
        except requests.RequestException as error:
            path.unlink(missing_ok=True)
            post.notes.append(f"第 {index + 1} 个图片或视频没有下载成功（{type(error).__name__}）")


def download_in_chrome(post: Post, folder: Path, items: list[tuple[str, str]]) -> None:
    """有的图片服务器只接受浏览器，用 Chrome 逐个打开再存下。"""
    from playwright.sync_api import Error

    with chrome_page("图片") as page:
        for index, (link, suffix) in enumerate(items):
            try:
                reply = page.goto(link, referer=post.url, timeout=30000)
                if not reply or not reply.ok or not reply.headers.get("content-type", "").startswith("image/"):
                    raise ValueError(reply.status if reply else "没有回复")
                path = folder / f"{index:02d}{suffix}"
                path.write_bytes(reply.body())
                post.files.append(path)
            except (Error, ValueError) as error:
                post.notes.append(f"第 {index + 1} 张图片没有下载成功（{error if isinstance(error, ValueError) else type(error).__name__}）")
