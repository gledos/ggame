"""等着发到 ggame Archive 频道的来源：两种网络存档都没存成时由 archive.py 列入，telegram.py 发完移走。

每个来源一个文件夹，里面是 info.json 和可以公开的单页文件（没有合适的就只有 info.json）。几个会话、几个工作树共用。
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import urllib.parse
from pathlib import Path

FOLDER = Path.home() / ".local/share/ggame-archive/channel"
# telegram.py 能直接取到正文、图片的网站
SITES = {"xiaohongshu.com": "小红书", "xhslink.com": "小红书", "rednote.com": "小红书", "weibo.com": "微博", "weibo.cn": "微博",
         "zhihu.com": "知乎", "x.com": "X", "twitter.com": "Twitter", "douyin.com": "抖音", "bilibili.com": "哔哩哔哩",
         "weixin.qq.com": "微信", "douban.com": "豆瓣", "tieba.baidu.com": "百度贴吧", "coolapk.com": "酷安", "coolapk1s.com": "酷安",
         "nga.cn": "NGA", "nga.178.com": "NGA", "ngabbs.com": "NGA", "facebook.com": "Facebook", "threads.com": "Threads",
         "toutiao.com": "今日头条", "bgm.tv": "Bangumi", "bangumi.tv": "Bangumi", "youtube.com": "YouTube", "instagram.com": "Instagram"}


def site_name(url: str) -> str:
    """认识的网站返回名称，否则返回空。"""
    host = (urllib.parse.urlsplit(url).hostname or "").lower()
    return next((name for domain, name in SITES.items() if host == domain or host.endswith("." + domain)), "")


def place(url: str) -> Path:
    return FOLDER / hashlib.sha256(url.encode()).hexdigest()[:12]


def add(url: str, info: dict, body: bytes = b"", suffix: str = ".html") -> dict:
    """列入待发。同一网址重新列入时换掉旧的，也要重新预览。"""
    drop(url)
    folder = place(url)
    folder.mkdir(parents=True)
    name = ""
    if body:
        name = (re.sub(r'[\\/:*?"<>|\s]+', "_", info.get("title", "")).strip("._")[:60] or "网页") + suffix
        (folder / name).write_bytes(body)
    write({"url": url, "file": name, "previewed": False, **info})
    return read(folder)


def write(item: dict) -> None:
    path = place(item["url"]) / "info.json"
    draft = path.with_suffix(".tmp")
    draft.write_text(json.dumps(item | {"file": Path(item["file"]).name if item["file"] else ""}, ensure_ascii=False, indent=1), encoding="utf-8")
    draft.replace(path)


def read(folder: Path) -> dict:
    """file 换成完整路径，没有文件时是空的。"""
    item = json.loads((folder / "info.json").read_text(encoding="utf-8"))
    return item | {"file": str(folder / item["file"]) if item["file"] else ""}


def every() -> list[dict]:
    return [read(path.parent) for path in sorted(FOLDER.glob("*/info.json"), key=lambda path: path.stat().st_mtime)]


def drop(url: str) -> bool:
    folder = place(url)
    if not folder.exists():
        return False
    shutil.rmtree(folder)
    return True
