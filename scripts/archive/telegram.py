# /// script
# requires-python = ">=3.12"
# dependencies = ["parsehub==2.4.15", "cryptography>=45", "requests>=2.32", "playwright>=1.55"]
# ///
"""把小红书、微博、知乎、X 等不便存档的内容转存到 Telegram 频道，打印消息网址。

用法：
    uv run scripts/archive/telegram.py 原网址 [--dry-run] [--author 作者] [--date 2026-12-28]

--dry-run 只解析、下载并预览，不发送。同一网址发过就直接给出原来的消息网址，要再发一次加 --force。
小红书只认带 xsec_token 的链接（App 或网页上复制的完整链接），登录也打不开不带参数的。只有普通链接时加
--search 笔记标题，脚本搜索后从结果里找出同一条笔记的完整链接。发到频道的网址会去掉这些参数。
知乎和小红书搜索需要登录，运行时从本机 Chrome 读取这个网站的 Cookie，钥匙串会询问；Cookie 不写文件、不显示。
小红书搜索用正式版 Chrome 的无窗口临时会话：agent-browser 的测试版 Chrome 不信任小红书的证书（2026-12-28）。

本机设置（主文件夹 .secrets/telegram.env）：
    TOKEN_FILE   含 bot 密钥的文件，里面有一行 TELEGRAM_BOT_TOKEN=…
    CHANNEL      频道，例如 @ggame_archive
"""

from __future__ import annotations

import argparse
import asyncio
import contextlib
import copy
import datetime as dt
import hashlib
import html
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from machine_lock import machine_lock  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LEDGER = Path.home() / ".local" / "share" / "ggame-archive" / "telegram.json"
PREVIEWS = LEDGER.with_name("telegram-previews.json")  # 哪些网站有合格的链接预览：{"域名": true 或 false}
BEIJING = dt.timezone(dt.timedelta(hours=8))
TEXT_LIMIT, CAPTION_LIMIT, ALBUM = 4096, 1024, 10
PHOTO_BYTES, FILE_BYTES = 10_000_000, 50_000_000  # Bot API 的上传上限
TWEET = re.compile(r"https?://(?:www\.|mobile\.)?(?:twitter|x)\.com/([^/?#]+)/status(?:es)?/(\d+)")
# 手机号、身份证号。命中就停下，不把号码打印出来。
PRIVATE = re.compile(r"(?<!\d)(?:1[3-9]\d{9}|\d{17}[\dXx])(?!\d)")
PROXIES = ("HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY", "https_proxy", "http_proxy", "all_proxy")
SITES = {"xiaohongshu.com": "小红书", "xhslink.com": "小红书", "rednote.com": "小红书", "weibo.com": "微博", "weibo.cn": "微博",
         "zhihu.com": "知乎", "x.com": "X", "twitter.com": "Twitter", "douyin.com": "抖音", "bilibili.com": "哔哩哔哩",
         "weixin.qq.com": "微信", "douban.com": "豆瓣", "tieba.baidu.com": "百度贴吧", "coolapk.com": "酷安"}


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


def secrets_folder() -> Path:
    common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            capture_output=True, text=True, timeout=10).stdout.strip()
    return (Path(common).parent if common else ROOT) / ".secrets"


def load_env(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    pairs = (line.split("=", 1) for line in path.read_text(encoding="utf-8").splitlines()
             if "=" in line and not line.lstrip().startswith("#"))
    return {key.strip(): value.strip().strip("'\"") for key, value in pairs}


# ---------------------------------------------------------------- 网址


def host_of(url: str) -> str:
    return (urllib.parse.urlsplit(url).hostname or "").lower()


def on_site(url: str, domain: str) -> bool:
    host = host_of(url)
    return host == domain or host.endswith("." + domain)


def site_name(url: str) -> str:
    return next((name for domain, name in SITES.items() if on_site(url, domain)), host_of(url).removeprefix("www."))


def public_url(url: str) -> str:
    """发到频道和用来查重的网址：这几个网站的查询参数只有分享和跟踪信息，全部去掉。"""
    if match := TWEET.match(url):
        return f"https://x.com/{match[1]}/status/{match[2]}"
    parts = urllib.parse.urlsplit(url)
    path = parts.path
    if on_site(url, "xiaohongshu.com"):
        path = path.replace("/discovery/item/", "/explore/")
    elif not any(on_site(url, domain) for domain in ("weibo.com", "weibo.cn", "zhihu.com")):
        return urllib.parse.urlunsplit(parts._replace(fragment=""))
    return urllib.parse.urlunsplit(("https", parts.netloc, path.rstrip("/"), "", ""))


# ---------------------------------------------------------------- 解析


@contextlib.contextmanager
def direct():
    """国内网站直连，不走代理变量。"""
    saved = {name: os.environ.pop(name) for name in PROXIES if name in os.environ}
    try:
        yield
    finally:
        os.environ.update(saved)


def beijing(seconds: float) -> str:
    return dt.datetime.fromtimestamp(seconds, BEIJING).strftime("%Y-%m-%d %H:%M")


def chrome_cookies(hosts: tuple[str, ...], profile: str = "Default") -> dict[str, str]:
    """从本机 Chrome 读指定域名的 Cookie，只留在内存里。"""
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    asked = subprocess.run(["/usr/bin/security", "find-generic-password", "-w", "-s", "Chrome Safe Storage"],
                           capture_output=True, timeout=120)
    if asked.returncode:
        fail("钥匙串没有允许读取 Chrome 的 Cookie。")
    key = hashlib.pbkdf2_hmac("sha1", asked.stdout.strip(), b"saltysalt", 1003, 16)
    database = Path.home() / "Library/Application Support/Google/Chrome" / profile / "Cookies"
    con = sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True, timeout=5)
    try:
        rows = con.execute(f"SELECT host_key, name, value, encrypted_value FROM cookies WHERE host_key IN "
                           f"({','.join('?' * len(hosts))})", hosts).fetchall()
    finally:
        con.close()
    jar = {}
    for host, name, value, secret in rows:
        if secret[:3] == b"v10":
            cipher = Cipher(algorithms.AES(key), modes.CBC(b" " * 16)).decryptor()
            raw = cipher.update(secret[3:]) + cipher.finalize()
            raw = raw[:-raw[-1]].removeprefix(hashlib.sha256(host.encode()).digest())
            value = raw.decode("utf-8", "replace")
        if value:
            jar[name] = value
    return jar


def author_and_date(raw: dict) -> tuple[str, str]:
    """从小红书、微博、知乎的原始数据里取作者和发布时间；parsehub 的结果里没有这两项。"""
    note = ((raw.get("noteData") or {}).get("data") or {}).get("noteData")
    if not note and isinstance(raw.get("note"), dict):
        detail = raw["note"]
        note = ((detail.get("noteDetailMap") or {}).get(detail.get("firstNoteId")) or {}).get("note")
    data = note or raw
    person = data.get("user") or data.get("author") or {}
    author = next((person[k] for k in ("nickname", "nickName", "screen_name", "name") if person.get(k)), "")
    stamp = next((data[k] for k in ("time", "created_time", "created", "created_at") if data.get(k)), "")
    if isinstance(stamp, str) and not stamp.isdigit():
        try:
            return author, dt.datetime.strptime(stamp, "%a %b %d %H:%M:%S %z %Y").astimezone(BEIJING).strftime("%Y-%m-%d %H:%M")
        except ValueError:
            return author, ""
    seconds = int(stamp)
    return author, beijing(seconds / 1000 if seconds > 10**11 else seconds)


def needs_token(url: str) -> bool:
    return any(on_site(url, domain) for domain in ("xiaohongshu.com", "rednote.com")) and "xsec_token=" not in url


def pick_note(links: list[str], note: str) -> str:
    """从搜索结果的链接里找出同一条笔记，返回带 xsec_token 的网址。"""
    for link in links:
        parts = urllib.parse.urlsplit(link)
        token = urllib.parse.parse_qs(parts.query).get("xsec_token")
        if parts.path.rstrip("/").endswith("/" + note) and token:
            query = urllib.parse.urlencode({"xsec_token": token[0], "xsec_source": "pc_search"})
            return f"https://www.xiaohongshu.com/explore/{note}?{query}"
    return ""


def search_links(title: str, note: str) -> list[str]:
    """登录状态下搜索标题，返回结果里的笔记链接。"""
    from playwright.sync_api import Error, sync_playwright

    cookies = chrome_cookies((".xiaohongshu.com", "www.xiaohongshu.com"))
    if "web_session" not in cookies:
        fail("Chrome 里没有登录小红书。")
    links: list[str] = []
    try:
        with direct(), sync_playwright() as play:
            browser = play.chromium.launch(channel="chrome", headless=True)
            try:
                context = browser.new_context(locale="zh-CN")
                context.add_cookies([{"name": k, "value": v, "domain": ".xiaohongshu.com", "path": "/"} for k, v in cookies.items()])
                page = context.new_page()
                page.goto("https://www.xiaohongshu.com/search_result?keyword=" + urllib.parse.quote(title),
                          wait_until="domcontentloaded", timeout=30000)
                for _ in range(8):
                    page.wait_for_timeout(1500)
                    links = page.evaluate("[...document.querySelectorAll('a[href*=\"xsec_token=\"]')].map(a => a.href)")
                    if pick_note(links, note):
                        break
            finally:
                browser.close()
    except Error as error:
        fail(f"小红书搜索页没有打开（{type(error).__name__}）。")
    return links


def search_note(url: str, title: str) -> str:
    note = urllib.parse.urlsplit(url).path.rstrip("/").rsplit("/", 1)[-1]
    if not re.fullmatch(r"[0-9a-f]{24}", note):
        fail("网址里没有小红书笔记编号。")
    links = search_links(title, note)
    return pick_note(links, note) or fail(
        f"搜到 {len(links)} 个链接，没有这条笔记。换个更准确的标题再试，也可能已经删除，或登录已经过期。")


def drop_link_cards(status: dict, known: set[str]) -> None:
    """去掉微博里 parsehub 不认识的附加卡片（例如网页链接），否则整条解析失败。"""
    for item in (status, status.get("retweeted_status") or {}):
        if item.get("page_info") and item["page_info"].get("object_type") not in known:
            del item["page_info"]


def weibo_text(status: dict) -> str:
    """微博原文和转发的原微博。parsehub 会改写话题标签，也不带转发的文字，所以用原始数据。"""
    text = status.get("text_raw") or ""
    if source := status.get("retweeted_status"):
        text += f"\n\n转发 {(source.get('user') or {}).get('screen_name', '')}：\n{source.get('text_raw') or ''}"
    return text.strip()


def weibo_desktop(status: dict) -> str:
    """微博电脑版网址：手机版 m.weibo.cn 没有 Telegram 预览。"""
    user, number = (status.get("user") or {}).get("idstr"), status.get("mblogid")
    return f"https://weibo.com/{user}/{number}" if user and number else ""


@contextlib.contextmanager
def capture_raw(found: list[dict]):
    """记下 parsehub 取到的原始数据。库改了内部名称时只是取不到作者和日期，不影响正文。"""
    from parsehub.provider_api import weibo, xhs, zhihu

    undo = []

    def keep(value):
        if isinstance(value, dict):
            found.append(copy.deepcopy(value))  # parsehub 会就地改写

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


def parse_with_parsehub(url: str, folder: Path) -> Post:
    from loguru import logger
    from parsehub import ParseHub

    logger.remove()  # 它的日志可能带 Cookie
    cookie = None
    if on_site(url, "zhihu.com"):
        cookie = chrome_cookies((".zhihu.com", "www.zhihu.com", "zhuanlan.zhihu.com"))
        if "z_c0" not in cookie:
            fail("Chrome 里没有登录知乎。")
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
    post = Post(public_url(getattr(result, "raw_url", "") or url), result.title or "", text=plain(text))
    if raw:
        post.author, post.date = author_and_date(raw[-1])
        post.text = weibo_text(raw[-1]) or post.text
        post.preview = weibo_desktop(raw[-1])
    post.files = files
    if problem:
        post.notes.append(f"图片或视频没有下载完整（{problem}）")
    return post


def parse_tweet(url: str, folder: Path) -> Post:
    """推文用 FxTwitter 的公开接口，不需要账号。"""
    user, number = TWEET.match(url).groups()
    reply = requests.get(f"https://api.fxtwitter.com/{user}/status/{number}", timeout=30,
                         headers={"User-Agent": "ggame-archive"})
    try:
        tweet = reply.json().get("tweet")
    except ValueError:
        tweet = None
    if not tweet:
        fail(f"FxTwitter 没有返回推文（{reply.status_code}）。")
    text = tweet.get("text") or ""
    media = list((tweet.get("media") or {}).get("all") or [])
    if quote := tweet.get("quote"):
        text += f"\n\n引用 {quote['author']['name']}（@{quote['author']['screen_name']}）：\n{quote.get('text') or ''}"
        media += (quote.get("media") or {}).get("all") or []
    post = Post(public_url(tweet.get("url") or url), "", f"{tweet['author']['name']}（@{tweet['author']['screen_name']}）",
                beijing(tweet["created_timestamp"]), text.strip())
    for index, item in enumerate(media):
        suffix = ".jpg" if item["type"] == "photo" else ".mp4"
        path = folder / f"{index:02d}{suffix}"
        try:
            with requests.get(item["url"], timeout=60, stream=True) as body:
                body.raise_for_status()
                with path.open("wb") as out:
                    for chunk in body.iter_content(1 << 16):
                        out.write(chunk)
            post.files.append(path)
        except requests.RequestException as error:
            path.unlink(missing_ok=True)
            post.notes.append(f"第 {index + 1} 个图片或视频没有下载成功（{type(error).__name__}）")
    return post


# ---------------------------------------------------------------- 排版


def header(post: Post, saved: str) -> str:
    """消息开头：标题、作者、日期、原网址。返回 HTML。"""
    lines = [f"<b>{html.escape(post.title)}</b>"] if post.title else []
    lines.append(html.escape("，".join(x for x in (post.author, site_name(post.url), post.date) if x)))
    lines += [html.escape(post.url), f"存档日期：{saved}", *(f"注：{html.escape(note)}" for note in post.notes)]
    return "\n".join(lines)


def tg_length(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2  # Telegram 按 UTF-16 计数


def split_text(text: str, limit: int) -> list[str]:
    """按段落、换行切开，切不开时硬切；不丢字。"""
    parts = []
    while tg_length(text) > limit:
        cut = limit
        while tg_length(text[:cut]) > limit:
            cut -= 1
        place = max(text.rfind("\n\n", 0, cut), text.rfind("\n", 0, cut))
        cut = place + 1 if place > cut // 2 else cut
        parts.append(text[:cut])
        text = text[cut:]
    return [part for part in (*parts, text) if part.strip()]


def media_kind(path: Path) -> str:
    """photo、video、document；超过上限返回空。"""
    size = path.stat().st_size
    if size > FILE_BYTES or not size:
        return ""
    suffix = path.suffix.lower()
    if suffix in (".mp4", ".mov"):
        return "video"
    if suffix in (".jpg", ".jpeg", ".png", ".webp") and size <= PHOTO_BYTES:
        from PIL import Image

        with Image.open(path) as image:
            width, height = image.size
        if width + height <= 10000 and max(width, height) <= 20 * min(width, height):
            return "photo"
    return "document"


def albums(files: list[tuple[Path, str]]) -> list[list[tuple[Path, str]]]:
    """每组最多十个；文件不能和图片、视频混在一组。"""
    groups: list[list[tuple[Path, str]]] = []
    for item in files:
        if groups and len(groups[-1]) < ALBUM and (groups[-1][0][1] == "document") == (item[1] == "document"):
            groups[-1].append(item)
        else:
            groups.append([item])
    return groups


# ---------------------------------------------------------------- 发送


class Bot:
    def __init__(self, token: str, channel: str) -> None:
        self._base, self.channel = f"https://api.telegram.org/bot{token}/", channel

    def call(self, method: str, data: dict, files: list[Path] = ()) -> object:
        for _ in range(4):
            with contextlib.ExitStack() as stack:
                handles = {f"file{i}": (path.name, stack.enter_context(path.open("rb"))) for i, path in enumerate(files)}
                try:
                    reply = requests.post(self._base + method, data=data, files=handles or None, timeout=300).json()
                except (requests.RequestException, ValueError) as error:
                    # 错误信息里有带密钥的网址，只报类型。没收到回复不等于没发出，不自动重发。
                    problem = type(error).__name__
                    reply = None
            if reply is None:
                fail(f"Telegram {method} 没有收到回复（{problem}），先到频道看有没有发出，再决定重试。")
            if reply.get("ok"):
                return reply["result"]
            wait = (reply.get("parameters") or {}).get("retry_after")
            if not wait:
                fail(f"Telegram {method} 失败：{reply.get('description')}")
            time.sleep(wait + 1)
        fail(f"Telegram {method} 一直限速，稍后再试。")

    def text(self, body: str, reply_to: int | None) -> int:
        data = {"chat_id": self.channel, "text": body, "parse_mode": "HTML", "link_preview_options": '{"is_disabled":true}'}
        if reply_to:
            data["reply_parameters"] = json.dumps({"message_id": reply_to})
        return self.call("sendMessage", data)["message_id"]

    def album(self, group: list[tuple[Path, str]], caption: str, reply_to: int | None) -> int:
        data = {"chat_id": self.channel}
        if reply_to:
            data["reply_parameters"] = json.dumps({"message_id": reply_to})
        paths = [path for path, _ in group]
        if len(group) == 1:
            kind = group[0][1]
            data |= {kind: "attach://file0", "caption": caption, "parse_mode": "HTML"}
            return self.call("send" + kind.capitalize(), data, paths)["message_id"]
        media = [{"type": kind, "media": f"attach://file{i}"} for i, (_, kind) in enumerate(group)]
        if caption:
            media[0] |= {"caption": caption, "parse_mode": "HTML"}
        data["media"] = json.dumps(media)
        return self.call("sendMediaGroup", data, paths)[0]["message_id"]


def send(bot: Bot, post: Post, saved: str) -> int:
    """返回第一条消息的编号。短的和图片放在一条里，长的先发全文，图片回复在后面。"""
    files = []
    for path in post.files:
        if kind := media_kind(path):
            files.append((path, kind))
        else:
            post.notes.append(f"{path.suffix.lstrip('.')} 文件超过 50 MB 或为空，没有上传")
    head, groups, first = header(post, saved), albums(files), None
    whole = f"{head}\n\n{html.escape(post.text)}".strip()
    visible = tg_length(html.unescape(re.sub(r"</?b>", "", whole)))
    if groups and visible <= CAPTION_LIMIT:
        first = bot.album(groups.pop(0), whole, None)
    else:
        room = TEXT_LIMIT - tg_length(html.unescape(head)) - 2
        start = split_text(post.text, room)[:1]
        rest = post.text[len(start[0]):] if start else ""
        first = bot.text(f"{head}\n\n{html.escape(start[0]) if start else ''}".strip(), None)
        for part in split_text(rest, TEXT_LIMIT):
            bot.text(html.escape(part), first)
    for group in groups:
        bot.album(group, "", first)
    return first


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_suffix(".tmp")
    draft.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    draft.replace(path)


def preview_text(page: str) -> str:
    """从消息的网页版取 Telegram 链接预览的标题和简介；没有预览时返回空。"""
    found = re.findall(r'<div class="link_preview_(?:title|description)[^"]*"[^>]*>(.*?)</div>', page, re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", " ".join(found)))


def same_content(preview: str, post: Post) -> bool:
    """预览里有连续几个字和标题或正文相同才算对得上，排除登录页、出错页。"""
    ours, theirs = (re.sub(r"\W+", "", text).lower() for text in (post.title + post.text, preview))
    size = min(8, len(ours))
    return size > 1 and any(theirs[i:i + size] in ours for i in range(len(theirs) - size + 1))


def send_preview(bot: Bot, post: Post, first: int, retry: bool = False) -> int | None:
    """再发一次原链接，留下 Telegram 自己抓取的预览。没有预览或内容对不上就删掉这一条。

    按域名记住结果：试过没有、也从没成功过的网站，以后不再发；成功过的偶尔失败不算。
    """
    link = (post.preview or post.url).replace("https://x.com/", "https://fxtwitter.com/", 1)  # x.com 的预览常常没有正文
    host, known = host_of(link), read_json(PREVIEWS)
    if known.get(host) is False and not retry:
        return None
    message = bot.call("sendMessage", {"chat_id": bot.channel, "text": link, "reply_parameters": json.dumps({"message_id": first}),
                                       "link_preview_options": json.dumps({"url": link, "prefer_large_media": True})})["message_id"]
    preview, seen = "", False
    for _ in range(5):
        time.sleep(3)
        with contextlib.suppress(requests.RequestException):
            page = requests.get(f"https://t.me/{bot.channel[1:]}/{message}?embed=1", timeout=20).text
            seen = seen or "tgme_widget_message_bubble" in page
            preview = preview_text(page)
        if preview:
            break
    if same_content(preview, post):
        write_json(PREVIEWS, known | {host: True})
        return message
    if not seen:
        post.notes.append("没有读到频道网页，请自己看一下链接预览对不对")
        return message
    if not known.get(host):
        write_json(PREVIEWS, known | {host: False})
    bot.call("deleteMessage", {"chat_id": bot.channel, "message_id": message})
    post.notes.append("链接预览和正文对不上，已删掉那一条" if preview else "Telegram 没有生成链接预览")
    return None



def main() -> None:
    parser = argparse.ArgumentParser(description="把一个网页的正文、图片和视频转存到 Telegram 频道。")
    parser.add_argument("url", help="原网址")
    parser.add_argument("--search", metavar="标题", help="小红书普通链接：用标题搜索出带 xsec_token 的链接")
    parser.add_argument("--title", help="覆盖标题")
    parser.add_argument("--author", help="覆盖作者")
    parser.add_argument("--date", help="覆盖发布日期")
    parser.add_argument("--dry-run", action="store_true", help="只解析和下载，不发送")
    parser.add_argument("--force", action="store_true", help="发过也再发一次")
    parser.add_argument("--preview", action="store_true", help="这个网站以前没有链接预览，也再试一次")
    parser.add_argument("--allow-numbers", action="store_true", help="已看过，正文里像手机号、证件号的数字可以公开")
    args = parser.parse_args()

    if not args.dry_run and not args.force and (old := read_json(LEDGER).get(public_url(args.url))):
        print(f"已经存过：{old}")
        return
    if needs_token(args.url):
        if not args.search:
            fail("小红书要用带 xsec_token 的完整链接；只有普通链接时加 --search 笔记标题。")
        args.url = search_note(args.url, args.search)
    with tempfile.TemporaryDirectory(prefix="ggame-telegram-") as folder:
        post = (parse_tweet if TWEET.match(args.url) else parse_with_parsehub)(args.url, Path(folder))
        for name in ("title", "author", "date"):
            if getattr(args, name) is not None:
                setattr(post, name, getattr(args, name))
        if not (post.title or post.text or post.files):
            fail("没有取到正文，也没有图片或视频，不发送。")
        saved = dt.datetime.now(BEIJING).date().isoformat()
        print(f"标题：{post.title or '（无）'}\n作者：{post.author or '（无）'}\n日期：{post.date or '（无）'}\n网址：{post.url}\n"
              f"正文：{len(post.text)} 字\n文件：{len(post.files)} 个，{sum(p.stat().st_size for p in post.files) // 1024} KB")
        for note in post.notes:
            print(f"注意：{note}")
        if not (post.author and post.date):
            print("注意：没有取到作者或日期，正式发送前核对原网页，用 --author、--date 补上。")
        if not args.allow_numbers and PRIVATE.search(f"{post.title}\n{post.text}"):
            fail("正文里有像手机号或证件号的数字，没有发送。看过确认可以公开时加 --allow-numbers。")
        if args.dry_run:
            print("只预览，没有发送。")
            return
        settings = load_env(secrets_folder() / "telegram.env")
        token = load_env(Path(settings.get("TOKEN_FILE", "")).expanduser()).get("TELEGRAM_BOT_TOKEN", "")
        channel = settings.get("CHANNEL", "")
        if not token or not channel.startswith("@"):
            fail("缺少 .secrets/telegram.env 里的 TOKEN_FILE 或 CHANNEL。")
        with machine_lock("telegram"):
            ledger = read_json(LEDGER)
            if not args.force and (old := ledger.get(post.url)):
                print(f"已经存过：{old}")
                return
            bot, shown = Bot(token, channel), len(post.notes)
            first = send(bot, post, saved)
            link = f"https://t.me/{channel[1:]}/{first}"
            ledger[post.url] = link
            write_json(LEDGER, ledger)
            for note in post.notes[shown:]:
                print(f"注意：{note}")
            post.notes.clear()
            preview = send_preview(bot, post, first, args.preview)
    if preview:
        print(f"链接预览：https://t.me/{channel[1:]}/{preview}")
    for note in post.notes:
        print(f"注意：{note}")
    print(f"Telegram 转存：{link}")


if __name__ == "__main__":
    main()
