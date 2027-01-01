"""没有专门写法的网站，用 parsehub 取正文、图片和视频。"""

from __future__ import annotations

import asyncio
import contextlib
import copy
import datetime as dt
import re
from pathlib import Path

import site_rules
from chrome import direct
from post import BEIJING, Post, beijing, chrome_cookies, fail
from site_rules.weibo import drop_link_cards


def author_and_date(raw: dict) -> tuple[str, str]:
    """从小红书、微博、知乎的原始数据里取作者和发布时间；parsehub 的结果里没有这两项。"""
    note = ((raw.get("noteData") or {}).get("data") or {}).get("noteData")
    if not note and isinstance(raw.get("note"), dict):
        detail = raw["note"]
        note = ((detail.get("noteDetailMap") or {}).get(detail.get("firstNoteId")) or {}).get("note")
    data = note or raw.get("thread") or raw
    person = data.get("user") or data.get("author") or {}
    author = next((person[k] for k in ("nickname", "nickName", "screen_name", "name_show", "name") if person.get(k)), "")
    stamp = next((data[k] for k in ("time", "created_time", "created", "created_at", "create_time") if data.get(k)), "")
    if isinstance(stamp, str) and not stamp.isdigit():
        try:
            return author, dt.datetime.strptime(stamp, "%a %b %d %H:%M:%S %z %Y").astimezone(BEIJING).strftime("%Y-%m-%d %H:%M")
        except ValueError:
            return author, ""
    seconds = int(stamp or 0)
    if not seconds:
        return author, ""
    return author, beijing(seconds / 1000 if seconds > 10**11 else seconds)


@contextlib.contextmanager
def capture_raw(found: list[dict]):
    """记下 parsehub 取到的原始数据。库改了内部名称时只是取不到作者和日期，不影响正文。"""
    from parsehub.provider_api import bilibili, tieba, weibo, xhs, zhihu

    undo = []

    def keep(value):
        if isinstance(value, dict):
            found.append(copy.deepcopy(value))  # parsehub 会就地改写

    parse_dynamic = bilibili.BiliDynamic.__dict__.get("parse")
    if isinstance(parse_dynamic, classmethod):
        def new_parse(cls, data):
            modules = ((data.get("item") or {}).get("modules") or {}) if isinstance(data, dict) else {}
            keep({"author": (writer := modules.get("module_author") or {}), "created": writer.get("pub_ts")})
            return parse_dynamic.__func__(cls, data)
        bilibili.BiliDynamic.parse = classmethod(new_parse)
        undo.append((bilibili.BiliDynamic, "parse", parse_dynamic))

    def wrap(cls, name, of_argument=False):
        old = getattr(cls, name, None)
        if old is None:
            return
        if of_argument:
            def new(self, data):
                keep(data)
                return old(self, data)
        else:
            async def new(self, *args):
                result = await old(self, *args)
                keep(result)
                if name == "statuses_show":
                    drop_link_cards(result, {kind.value for kind in weibo.MediaType})
                return result
        setattr(cls, name, new)
        undo.append((cls, name, old))

    wrap(xhs.XHSAPI, "_XHSAPI__parse", of_argument=True)
    wrap(weibo.WeiboAPI, "statuses_show")
    wrap(tieba.TieBa, "fetch_post_data")
    for name in ("_answers", "_zl", "_pin"):
        wrap(zhihu.ZhihuAPI, name)
    try:
        yield
    finally:
        for cls, name, old in undo:
            setattr(cls, name, old)


def plain(markdown: str) -> str:
    """知乎正文是 Markdown，图片另外发，这里只留位置。"""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "〔图〕", markdown)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def is_image(path: Path) -> bool:
    from PIL import Image

    try:
        with Image.open(path):
            return True
    except OSError:
        return False


def drop_broken(files: list[Path]) -> tuple[list[Path], int]:
    """豆瓣等网站有时不给图片，下载到的是验证脚本。去掉这种文件，返回留下的和去掉的数量。"""
    kept = [path for path in files if path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp") or is_image(path)]
    return kept, len(files) - len(kept)


def parse_with_parsehub(url: str, folder: Path) -> Post:
    from loguru import logger
    from parsehub import ParseHub

    logger.remove()  # 它的日志可能带 Cookie
    cookie = None
    site = site_rules.find(url)
    if site.login:
        name, hosts = site.login
        cookie = chrome_cookies(hosts)
        if name not in cookie:
            fail(f"Chrome 里没有登录{site.name}。")
    url = re.sub(r"^https?://(?:www\.)?threads\.net/", "https://www.threads.com/", url)  # 旧域名，parsehub 不认识
    raw: list[dict] = []

    async def run() -> tuple[object, list[Path], str]:
        result = await asyncio.wait_for(ParseHub().parse(url, cookie=cookie), 90)
        files, problem = [], ""
        if result.media:
            try:
                media = (await asyncio.wait_for(result.download(folder), 600)).media
                for item in media if isinstance(media, (list, tuple)) else [media]:  # 按原来的顺序
                    files += [Path(p) for p in (item.path, getattr(item, "video_path", None)) if p]  # 实况照片另有视频
            except Exception as error:  # noqa: BLE001
                problem = type(error).__name__
        return result, files, problem

    try:
        with direct(), capture_raw(raw):
            result, files, problem = asyncio.run(run())
    except Exception as error:  # noqa: BLE001
        reason = str(error)
        for value in (cookie or {}).values():
            if len(value) > 5:
                reason = reason.replace(value, "〈已隐去〉")
        fail(f"没有解析成功：{type(error).__name__} {reason[:200]}")
    text = getattr(result, "markdown_content", "") or result.content or ""
    post = Post(site_rules.public_url(getattr(result, "raw_url", "") or url), result.title or "", text=plain(text))
    if raw:
        post.author, post.date = author_and_date(raw[-1])
    refine = site_rules.find(post.url).refine or site.refine  # 短链接要看展开后的网址
    if refine:
        refine(post, url, raw[-1] if raw else {})
    post.files, lost = drop_broken(files)
    if lost:
        post.notes.append(f"有 {lost} 张图片没有下载成功")
    if problem:
        post.notes.append(f"图片或视频没有下载完整（{problem}）")
    return post
