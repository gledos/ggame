# /// script
# requires-python = ">=3.12"
# dependencies = ["parsehub==2.4.15", "cryptography>=45", "requests>=2.32", "playwright>=1.55", "zhconv>=1.4"]
# ///
"""把小红书、微博、知乎、X 等不便存档的内容转存到 Telegram 频道，打印消息网址。

用法：
    uv run scripts/archive/telegram.py 原网址 [--dry-run] [--author 作者] [--date 2026-12-28]

--dry-run 只解析、下载并预览，不发送。同一网址发过就直接给出原来的消息网址，要再发一次加 --force。
小红书只认带 xsec_token 的链接（App 或网页上复制的完整链接），登录也打不开不带参数的。只有普通链接时加
--search 笔记标题，脚本搜索后从结果里找出同一条笔记的完整链接。发到频道的网址会去掉这些参数。
知乎、NGA 和小红书搜索需要登录，运行时从本机 Chrome 读取这个网站的 Cookie，钥匙串会询问；Cookie 不写文件、不显示。
两种网络存档都没存成的来源由 archive.py 列入待发清单（--queue 列出，--discard 去掉）。上面列的网站照常发正文和图片，
其它网站发没登录时存下的单页文件。清单里的要先 --dry-run 给 Lia 看过才能发，发完自动写进 Zotero 和条目的脚注。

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
import html
import json
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import channel_queue  # noqa: E402
import footnote  # noqa: E402
import zotero_local as zot  # noqa: E402
from chrome import ChromeError, direct, headless_page, read_cookies  # noqa: E402
from machine_lock import machine_lock  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LEDGER = Path.home() / ".local" / "share" / "ggame-archive" / "telegram.json"
PREVIEWS = LEDGER.with_name("telegram-previews.json")  # 各网站的链接预览：{"域名": true 成功过，false 不再试，数字是失败过几条}
PENDING = LEDGER.with_name("telegram-pending.json")  # 等着重新抓预览的消息
RETRY_AFTER = (180, 1800, 86400)  # 没有预览时，过 3 分钟、半小时、一天各重试一次
BILI_VIDEO = re.compile(r"bilibili\.com/video/(BV[A-Za-z0-9]{10}|av\d+)")
NO_PREVIEW = {"bbs.nga.cn"}  # 没登录一律 403，Telegram 抓不到（2026-12-28）
GIVE_UP = 3  # 从没成功过的网站，这么多条都等不到预览，以后就不再发链接
BEIJING = dt.timezone(dt.timedelta(hours=8))
BROWSER = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0 Safari/537.36"
COLUMN_JS = """() => {
    const text = s => document.querySelector(s)?.innerText?.trim() || "";
    const body = document.querySelector(".opus-module-content, #read-article-holder");
    return {title: text(".opus-module-title, .title-container .title"), author: text(".opus-module-author__name, .up-name"),
            date: text(".opus-module-author__pub, .publish-text"), text: body?.innerText || "",
            images: [...(body?.querySelectorAll("img") || [])].map(i => i.dataset.src || i.src)
                .filter(u => /hdslb\\.com\\/bfs\\/(article|new_dyn)/.test(u)).map(u => u.split("@")[0])};
}"""
TEXT_LIMIT, CAPTION_LIMIT, ALBUM = 4096, 1024, 10
PHOTO_BYTES, FILE_BYTES = 10_000_000, 50_000_000  # Bot API 的上传上限
TWEET = re.compile(r"https?://(?:www\.|mobile\.)?(?:twitter|x)\.com/([^/?#]+)/status(?:es)?/(\d+)")
COOLAPK = re.compile(r"https?://(?:www\.)?coolapk(?:1s)?\.com/feed/(\d+)")
COLUMN = re.compile(r"https?://(?:www\.)?bilibili\.com/read/(?:mobile/)?cv(\d+)")
NGA = re.compile(r"https?://(?:[\w-]+\.)?(?:nga\.cn|nga\.178\.com|ngabbs\.com|ngacn\.cc)/read\.php\?(?:.*&)?(pid|tid)=(\d+)")
# 手机号、身份证号。命中就停下，不把号码打印出来。
PRIVATE = re.compile(r"(?<!\d)(?:1[3-9]\d{9}|\d{17}[\dXx])(?!\d)")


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
    return channel_queue.site_name(url) or host_of(url).removeprefix("www.")


def public_url(url: str) -> str:
    """发到频道和用来查重的网址：这几个网站的查询参数只有分享和跟踪信息，全部去掉。"""
    if match := TWEET.match(url):
        return f"https://x.com/{match[1]}/status/{match[2]}"
    if NGA.match(url):
        query = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        kind = "pid" if query.get("pid") else "tid"  # 同时有 pid 时指的是那一层
        return f"https://bbs.nga.cn/read.php?{kind}={query[kind]}"
    if match := COOLAPK.match(url):
        return f"https://www.coolapk.com/feed/{match[1]}"
    parts = urllib.parse.urlsplit(url)
    path = parts.path
    if on_site(url, "xiaohongshu.com"):
        path = path.replace("/discovery/item/", "/explore/")
    elif not any(on_site(url, domain) for domain in ("weibo.com", "weibo.cn", "zhihu.com")):
        return urllib.parse.urlunsplit(parts._replace(fragment=""))
    return urllib.parse.urlunsplit(("https", parts.netloc, path.rstrip("/"), "", ""))


# ---------------------------------------------------------------- 解析


def beijing(seconds: float) -> str:
    return dt.datetime.fromtimestamp(seconds, BEIJING).strftime("%Y-%m-%d %H:%M")


def chrome_cookies(hosts: tuple[str, ...]) -> dict[str, str]:
    """从本机 Chrome 读指定域名的 Cookie，只留在内存里。"""
    try:
        return {item["name"]: item["value"] for item in read_cookies(hosts)}
    except ChromeError as error:
        fail(str(error))


@contextlib.contextmanager
def chrome_page(what: str, cookies: dict[str, str] | None = None, domain: str = ""):
    """正式版 Chrome 的无窗口临时会话，用完就关。cookies 只给 domain。"""
    try:
        with headless_page([{"name": k, "value": v, "domain": domain, "path": "/"} for k, v in (cookies or {}).items()]) as page:
            yield page
    except ChromeError as error:
        fail(f"{what}没有打开（{error}）。")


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
    cookies = chrome_cookies((".xiaohongshu.com", "www.xiaohongshu.com"))
    if "web_session" not in cookies:
        fail("Chrome 里没有登录小红书。")
    links: list[str] = []
    with chrome_page("小红书搜索页", cookies, ".xiaohongshu.com") as page:
        page.goto("https://www.xiaohongshu.com/search_result?keyword=" + urllib.parse.quote(title),
                  wait_until="domcontentloaded", timeout=30000)
        for _ in range(8):
            page.wait_for_timeout(1500)
            links = page.evaluate("[...document.querySelectorAll('a[href*=\"xsec_token=\"]')].map(a => a.href)")
            if pick_note(links, note):
                break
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
    if match := BILI_VIDEO.search(post.url) or BILI_VIDEO.search(url):
        bili_video(post, match[1])
    elif raw:
        post.author, post.date = author_and_date(raw[-1])
        post.text = weibo_text(raw[-1]) or post.text
        post.preview = weibo_desktop(raw[-1])
    post.files = files
    if problem:
        post.notes.append(f"图片或视频没有下载完整（{problem}）")
    return post


def bili_video(post: Post, number: str) -> None:
    """补上哔哩哔哩视频的标题、作者、日期和简介，公开接口，不用登录。取不到时不影响正文。"""
    query = {"bvid": number} if number.startswith("BV") else {"aid": number[2:]}
    with contextlib.suppress(requests.RequestException, ValueError), direct():
        data = requests.get("https://api.bilibili.com/x/web-interface/view", params=query, timeout=20,
                            headers={"User-Agent": BROWSER, "Referer": "https://www.bilibili.com/"}).json().get("data")
        if data:
            post.title, post.author, post.date = data["title"], data["owner"]["name"], beijing(data["pubdate"])
            post.text = (data.get("desc") or "").strip() or post.text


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
    download(post, folder, [(item["url"], ".jpg" if item["type"] == "photo" else ".mp4") for item in media])
    post.preview = post.url.replace("https://x.com/", "https://fxtwitter.com/", 1)  # x.com 的预览常常没有正文
    return post


def parse_coolapk(url: str, folder: Path) -> Post:
    """酷安用 Coolapk1s 的网页，不需要分享参数。"""
    mirror = f"https://www.coolapk1s.com/feed/{COOLAPK.match(url)[1]}"
    with direct():
        reply = requests.get(mirror, headers={"User-Agent": BROWSER}, timeout=30)
    found = re.search(r'id="__NEXT_DATA__"[^>]*>(.*?)</script>', reply.text, re.S)
    feed = json.loads(found[1])["props"]["pageProps"].get("feed") if found else None
    if not feed:
        fail(f"Coolapk1s 没有这条动态，可能已经删除（{reply.status_code}）。")
    post = Post(public_url(url), feed.get("message_title") or "", feed.get("username") or "",
                beijing(feed["dateline"]) if feed.get("dateline") else "", preview=mirror)
    images = [image for image in feed.get("picArr") or [] if image]
    blocks = json.loads(feed.get("message_raw_output") or "[]") or []  # 图文混排的长文
    if blocks:
        post.text = "\n\n".join(strip_html(b.get("message") or "") if b.get("type") == "text" else "〔图〕" for b in blocks).strip()
        images = images or [b["url"] for b in blocks if b.get("type") == "image" and b.get("url")]
    post.text = post.text or strip_html(feed.get("message") or "")
    with direct():
        download(post, folder, [(image, Path(image).suffix or ".jpg") for image in images])
    return post


def plain_nga(text: str) -> str:
    """NGA 的论坛代码转成纯文字。"""
    text = strip_html(text)
    text = re.sub(r"\[(img|flash|album)[^\]]*\].*?\[/\1\]", "〔图〕", text, flags=re.S)
    text = re.sub(r"\[url=([^\]]+)\](.*?)\[/url\]", lambda m: m[2] if m[1] == m[2] else f"{m[2]}（{m[1]}）", text, flags=re.S)
    text = re.sub(r"\[s:[^:\]]*:([^\]]+)\]", r"[\1]", text)
    text = re.sub(r"\[quote\]", "\n引用：", text).replace("[/quote]", "\n")
    text = re.sub(r"\[/?(?:b|i|u|del|url|h|size|color|font|align|list|\*|table|tr|td\d*|collapse|pid|tid|uid|code|l|r|dice|randomblock)(?:[= ][^\]]*)?\]", "", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def parse_nga(url: str, folder: Path) -> Post:
    """NGA 要登录，账号登录在 bbs.nga.cn，别的域名都换成它。只取主楼，网址有 pid 时取那一层。"""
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
    post = Post(clean, title, str(writer.get("username") or ""), str(floor.get("postdate") or ""), plain_nga(str(floor.get("content") or "")))
    files = floor.get("attachs") or []
    images = [item["attachurl"] for item in (files.values() if isinstance(files, dict) else files) if item.get("type") == "img"]
    images = images or re.findall(r"\[img\]\./(.+?)(?:\.(?:thumb|medium)\.jpg)?\[/img\]", str(floor.get("content") or ""))
    if images:
        download_in_chrome(post, folder, [(f"https://img.nga.cn/attachments/{image}", Path(image).suffix or ".jpg") for image in images])
    return post


def parse_facebook(url: str, folder: Path) -> Post:
    """Facebook 公开帖子用 facebed 的预览页，不需要账号。"""
    parts = urllib.parse.urlsplit(url)
    mirror = urllib.parse.urlunsplit(("https", "www.facebed.com", parts.path, parts.query, ""))
    page = requests.get(mirror, headers={"User-Agent": "TelegramBot (like TwitterBot)"}, timeout=40).text
    meta: dict[str, list[str]] = {}
    for name, value in re.findall(r'<meta property="(og:[\w:]+)" content="([^"]*)"', page):
        meta.setdefault(name, []).append(html.unescape(value))
    text = "".join(meta.get("og:description", []))
    if not text and not meta.get("og:image"):
        fail("facebed 没有取到这条帖子，可能要登录或已经删除。")
    when = re.search(r"(\d{4}/\d\d/\d\d \d\d:\d\d):\d\d UTC([+-]\d\d)", "".join(meta.get("og:site_name", [])))
    date = dt.datetime.strptime(when[1] + when[2] + "00", "%Y/%m/%d %H:%M%z").astimezone(BEIJING).strftime("%Y-%m-%d %H:%M") if when else ""
    post = Post(urllib.parse.urlunsplit(parts._replace(fragment="")), "", "".join(meta.get("og:title", [])), date, text.strip(), preview=mirror)
    download(post, folder, [(link, ".jpg") for link in meta.get("og:image", [])] + [(link, ".mp4") for link in meta.get("og:video", [])[:1]])
    return post


def parse_column(url: str, folder: Path) -> Post:
    """哔哩哔哩专栏：用 Chrome 打开网页取全文，parsehub 不支持专栏，图文接口又只有摘要。"""
    from playwright.sync_api import Error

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
    post = Post(page_url, data["title"], data["author"], f"{when[1]}-{when[2]}-{when[3]} {when[4] or ''}".strip() if when else "", data["text"].strip())
    post.preview = page_url.replace("www.bilibili.com", "www.vxbilibili.com")  # 哔哩哔哩给 Telegram 的是验证码页
    with direct():
        download(post, folder, [(link, Path(urllib.parse.urlsplit(link).path).suffix or ".jpg") for link in data["images"]])
    return post


def parser_for(url: str):
    for matches, parse in ((TWEET.match(url), parse_tweet), (COOLAPK.match(url), parse_coolapk), (COLUMN.match(url), parse_column), (NGA.match(url), parse_nga),
                           (on_site(url, "facebook.com") and not re.search(r"/videos/|/reel/|/share/[vr]/|/watch", url), parse_facebook)):
        if matches:
            return parse
    return parse_with_parsehub


# ---------------------------------------------------------------- 待发清单


def queued(url: str) -> dict | None:
    return next((item for item in channel_queue.every() if url == item["url"] or public_url(url) == public_url(item["url"])), None)


def page_words(path: Path) -> str:
    """单页文件里看得到的全部文字，用来查号码和预览；不是网页时返回空。"""
    if path.suffix != ".html":
        return ""
    body = re.sub(r"(?is)<(script|style|svg|head)\b.*?</\1>|<!--.*?-->", " ", path.read_text(encoding="utf-8", errors="replace"))
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body))).strip()


def page_post(item: dict) -> Post:
    return Post(public_url(item["url"]), item["title"], item["author"], item["date"], files=[Path(item["file"])],
                notes=["附件是网页当时的样子，下载后用浏览器打开"])


def parse(url: str, item: dict | None, folder: Path) -> Post:
    """认识的网站取正文和图片；不认识的，或没有取到时，用清单里的单页文件。"""
    if item and item["file"] and not channel_queue.site_name(url):
        return page_post(item)
    try:
        return parser_for(url)(url, folder)
    except SystemExit as error:
        if not item or not item["file"]:
            raise
        print(f"{error}\n改用单页文件。")
        return page_post(item)


def finish(item: dict, link: str) -> None:
    """发完以后：把消息网址写进 Zotero 和条目的脚注，再从清单里移走。中途失败时重跑同一条命令，会从这里接着做。"""
    if item["key"]:
        footnote.open_zotero()
        zot.add_link(item["key"], footnote.TELEGRAM, link)
    if line := footnote.add_telegram(Path(item["page"]), item["url"], link):
        print(f"已写进 {item['page']}：\n{line}")
    else:
        print(f"条目里没有找到可以自动改的脚注，在参照日期后手动加上：[{footnote.TELEGRAM}]({link})")
    channel_queue.drop(item["url"])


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

    def call(self, method: str, data: dict, files: list[Path] = (), optional: bool = False) -> object:
        """optional：Telegram 拒绝时返回空，不退出。"""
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
            if not wait and optional:
                return None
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
    import zhconv

    # vxbilibili 会把文字变成繁体，所以都转成简体再比
    ours, theirs = (zhconv.convert(re.sub(r"\W+", "", text).lower(), "zh-cn") for text in (post.title + post.text, preview))
    size = min(8, len(ours))
    return size > 1 and any(theirs[i:i + size] in ours for i in range(len(theirs) - size + 1))


def look(bot: Bot, message: int, tries: int = 5) -> tuple[str, bool]:
    """从频道网页读这条消息的预览，返回预览文字和网页有没有读到。"""
    preview, seen = "", False
    for _ in range(tries):
        time.sleep(3)
        with contextlib.suppress(requests.RequestException):
            page = requests.get(f"https://t.me/{bot.channel[1:]}/{message}?embed=1", timeout=20).text
            seen = seen or "tgme_widget_message_bubble" in page
            preview = preview_text(page)
        if preview:
            break
    return preview, seen


def settle(bot: Bot, link: str, message: int, preview: str, matched: bool) -> str:
    """有了预览，或不再等了：记下这个网站的情况，不合格的删掉。返回说明，合格时为空。"""
    host, known = host_of(link), read_json(PREVIEWS)
    if matched:
        write_json(PREVIEWS, known | {host: True})
        return ""
    if known.get(host) is not True:
        failed = int(known.get(host) or 0) + 1
        # 抓到的是登录页、出错页，再等也没用；只是没有预览时，多看几条再下结论
        write_json(PREVIEWS, known | {host: False if preview or failed >= GIVE_UP else failed})
    bot.call("deleteMessage", {"chat_id": bot.channel, "message_id": message}, optional=True)
    return "链接预览和正文对不上，已删掉那一条" if preview else "一直没有链接预览，已删掉那一条"


def send_preview(bot: Bot, post: Post, first: int, retry: bool = False) -> int | None:
    """再发一次原链接，留下 Telegram 自己抓取的预览。

    预览有时要过几分钟才有，暂时没有时先留着消息，记进 PENDING，以后由 retry_previews 重新抓。
    """
    link = post.preview or post.url
    if host_of(link) in NO_PREVIEW:
        return None
    if read_json(PREVIEWS).get(host_of(link)) is False and not retry:
        return None
    message = bot.call("sendMessage", {"chat_id": bot.channel, "text": link, "reply_parameters": json.dumps({"message_id": first}),
                                       "link_preview_options": json.dumps({"url": link, "prefer_large_media": True})})["message_id"]
    preview, seen = look(bot, message)
    if preview or not seen:
        if not seen:
            post.notes.append("没有读到频道网页，请自己看一下链接预览对不对")
        elif problem := settle(bot, link, message, preview, same_content(preview, post)):
            post.notes.append(problem)
            return None
        return message
    waiting = read_json(PENDING)
    waiting[str(message)] = {"link": link, "title": post.title, "text": post.text[:2000], "tries": 0, "next": time.time() + RETRY_AFTER[0]}
    write_json(PENDING, waiting)
    post.notes.append("暂时没有链接预览，稍后自动重试")
    return message


def retry_previews(bot: Bot) -> None:
    """到时间的消息，用编辑消息的办法让 Telegram 重新抓一次预览，不用重发。调用时要占着 telegram 锁。"""
    for number, item in read_json(PENDING).items():
        if item["next"] > time.time():
            continue
        message, link = int(number), item["link"]
        post = Post(link, item["title"], text=item["text"])
        preview, seen = look(bot, message, 1)  # 可能已经自己出来了
        if not preview:
            # 网址加一个参数，避开 Telegram 记住的「没有预览」；消息里显示的网址不变
            fresh = f"{link}{'&' if '?' in link else '?'}preview={item['tries'] + 1}"
            bot.call("editMessageText", {"chat_id": bot.channel, "message_id": message, "text": link,
                                         "link_preview_options": json.dumps({"url": fresh, "prefer_large_media": True})}, optional=True)
            preview, seen = look(bot, message, 3)
        waiting, tries = read_json(PENDING), item["tries"] + 1
        if preview or (seen and tries >= len(RETRY_AFTER)):
            waiting.pop(number, None)
            problem = settle(bot, link, message, preview, same_content(preview, post))
            print(f"https://t.me/{bot.channel[1:]}/{message}：{problem or '链接预览有了'}")
        else:
            tries = min(tries, len(RETRY_AFTER) - 1)
            waiting[number] = item | {"tries": tries, "next": time.time() + RETRY_AFTER[tries]}
        write_json(PENDING, waiting)


def open_bot() -> Bot:
    settings = load_env(secrets_folder() / "telegram.env")
    token = load_env(Path(settings.get("TOKEN_FILE", "")).expanduser()).get("TELEGRAM_BOT_TOKEN", "")
    channel = settings.get("CHANNEL", "")
    if not token or not channel.startswith("@"):
        fail("缺少 .secrets/telegram.env 里的 TOKEN_FILE 或 CHANNEL。")
    return Bot(token, channel)


def wait_and_retry(bot: Bot) -> None:
    """后台等到下一次重试；一小时内没有要做的就退出，剩下的由下次运行接着做。同时只有一个在等。"""
    try:
        with machine_lock("telegram-previews", wait=1):
            while (due := min((item["next"] for item in read_json(PENDING).values()), default=float("inf"))) < time.time() + 3600:
                time.sleep(max(0, due - time.time()))
                with machine_lock("telegram"):
                    retry_previews(bot)
    except TimeoutError:
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description="把一个网页的正文、图片和视频转存到 Telegram 频道。")
    parser.add_argument("url", nargs="?", help="原网址")
    parser.add_argument("--search", metavar="标题", help="小红书普通链接：用标题搜索出带 xsec_token 的链接")
    parser.add_argument("--title", help="覆盖标题")
    parser.add_argument("--author", help="覆盖作者")
    parser.add_argument("--date", help="覆盖发布日期")
    parser.add_argument("--dry-run", action="store_true", help="只解析和下载，不发送")
    parser.add_argument("--force", action="store_true", help="发过也再发一次")
    parser.add_argument("--preview", action="store_true", help="这个网站以前没有链接预览，也再试一次")
    parser.add_argument("--retry-previews", action="store_true", help="只重试还没有链接预览的消息，不用写网址")
    parser.add_argument("--queue", action="store_true", help="列出两种网络存档都没存成、等着发的来源")
    parser.add_argument("--discard", action="store_true", help="这个网址不发了，从待发清单里去掉")
    parser.add_argument("--background", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--allow-numbers", action="store_true", help="已看过，正文里像手机号、证件号的数字可以公开")
    args = parser.parse_args()

    if args.background:
        wait_and_retry(open_bot())
        return
    if args.retry_previews:
        with machine_lock("telegram"):
            retry_previews(open_bot())
        print(f"还在等预览的：{len(read_json(PENDING))} 条")
        return
    if args.queue:
        for item in channel_queue.every():
            print(f"{'已预览' if item['previewed'] else '未预览'}\t{item['title'] or '（无标题）'}\t{item['url']}\t{item['file'] or '没有单页文件'}")
        return
    if not args.url:
        parser.error("要写原网址")
    item = queued(args.url)
    if args.discard:
        print("已去掉" if item and channel_queue.drop(item["url"]) else "待发清单里没有这个网址")
        return
    if not args.dry_run and not args.force and (old := read_json(LEDGER).get(public_url(args.url))):
        print(f"已经存过：{old}")
        if item:
            finish(item, old)
        return
    if item and not item["previewed"] and not args.dry_run:
        fail("这一条还没有预览。先加 --dry-run，给 Lia 看过、同意了再发。")
    if needs_token(args.url):
        if not args.search:
            fail("小红书要用带 xsec_token 的完整链接；只有普通链接时加 --search 笔记标题。")
        args.url = search_note(args.url, args.search)
    with tempfile.TemporaryDirectory(prefix="ggame-telegram-") as folder:
        post = parse(args.url, item, Path(folder))
        words = " ".join(page_words(path) for path in post.files)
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
        if not args.allow_numbers and PRIVATE.search(f"{post.title}\n{post.text}\n{words}"):
            fail("正文里有像手机号或证件号的数字，没有发送。看过确认可以公开时加 --allow-numbers。")
        if args.dry_run:
            if item:
                channel_queue.write(item | {"previewed": True})
                if item["file"] and post.files == [Path(item["file"])]:
                    print(f"单页文件：{item['file']}\n开头：{words[:200]}")
            print("只预览，没有发送。")
            return
        bot = open_bot()
        channel = bot.channel
        with machine_lock("telegram"):
            ledger = read_json(LEDGER)
            if not args.force and (old := ledger.get(post.url)):
                print(f"已经存过：{old}")
                if item:
                    finish(item, old)
                return
            shown = len(post.notes)
            first = send(bot, post, saved)
            link = f"https://t.me/{channel[1:]}/{first}"
            ledger[post.url] = link
            write_json(LEDGER, ledger)
            for note in post.notes[shown:]:
                print(f"注意：{note}")
            post.notes.clear()
            preview = send_preview(bot, post, first, args.preview)
            retry_previews(bot)
    if read_json(PENDING):
        subprocess.Popen([sys.executable, __file__, "--background"], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if preview:
        print(f"原链接：https://t.me/{channel[1:]}/{preview}")
    for note in post.notes:
        print(f"注意：{note}")
    print(f"Telegram 转存：{link}")
    if item:
        finish(item, link)


if __name__ == "__main__":
    main()
