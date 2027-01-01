# /// script
# requires-python = ">=3.12"
# dependencies = ["parsehub==2.4.15", "cryptography>=45", "requests[socks]>=2.32", "playwright>=1.55", "zhconv>=1.4", "ruamel.yaml>=0.18", "telethon==1.46.0", "cryptg>=0.5", "python-socks[asyncio]>=2.4"]
# ///
"""把小红书、微博、知乎、X 等不便存档的内容转存到 Telegram 频道，打印消息网址。

用法：
    uv run scripts/archive/telegram.py 原网址 [--dry-run] [--author 作者] [--date 2026-12-28]

--dry-run 只解析、下载并预览，不发送。同一网址发过就直接给出原来的消息网址，要再发一次加 --force。
小红书只认带 xsec_token 的链接（App 或网页上复制的完整链接），登录也打不开不带参数的。发到频道的网址会去掉这些参数。
小红书不用 Lia 的账号，也不读它的 Cookie：它警告过第三方脚本。知乎、NGA 需要登录，运行时从本机 Chrome 读取这个网站的 Cookie，钥匙串会询问；Cookie 不写文件、不显示。
两种网络存档都没存成的来源由 archive.py 列入待发清单（--queue 列出，--discard 去掉）。上面列的网站照常发正文和图片，
其它网站发没登录时存下的单页文件。发完马上写进 Zotero 和条目的脚注，再发原链接、等预览；以前的消息补预览在后台做。
中途断了就重跑同一条命令：发完了的接着写脚注，不会再发；发到一半断的会停下来，说明怎么查、怎么接着做。

各网站怎么整理网址、取正文，写在 site_rules/，一个网站一个文件；其它网站用 parsehub（parsehub_post.py）。

本机设置（主文件夹 .secrets/telegram.env）：
    TOKEN_FILE   含 bot 密钥的文件，里面有一行 TELEGRAM_BOT_TOKEN=…
    CHANNEL      频道，例如 @ggame_archive
    API_ID、API_HASH  可选，my.telegram.org 申请的。有了才能发超过 50 MB 的文件
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import html
import json
import re
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
import big_file  # noqa: E402
import channel_queue  # noqa: E402
import footnote  # noqa: E402
import zotero_local as zot  # noqa: E402
import site_rules  # noqa: E402
from machine_lock import drop_proxies, machine_lock  # noqa: E402
from mentions import markup, plain  # noqa: E402
from parsehub_post import parse_with_parsehub  # noqa: E402
from post import BEIJING, Post, fail  # noqa: E402
from site_rules import public_url  # noqa: E402
from site_rules.base import host_of  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LEDGER = Path.home() / ".local" / "share" / "ggame-archive" / "telegram.json"
PREVIEWS = LEDGER.with_name("telegram-previews.json")  # 各网站的链接预览：{"域名": true 成功过，false 不再试，数字是失败过几条}
PENDING = LEDGER.with_name("telegram-pending.json")  # 等着重新抓预览的消息
SENDING = LEDGER.with_name("telegram-sending.json")  # 正在发的：{"原网址": "开始的时间"}，发完去掉；留下来的就是发到一半断了
RETRY_AFTER = (180, 1800, 86400)  # 没有预览时，过 3 分钟、半小时、一天各重试一次
NO_PREVIEW = {"bbs.nga.cn"}  # 没登录一律 403，Telegram 抓不到（2026-12-28）
GIVE_UP = 3  # 从没成功过的网站，这么多条都等不到预览，以后就不再发链接
TEXT_LIMIT, CAPTION_LIMIT, ALBUM = 4096, 1024, 10
PHOTO_BYTES, FILE_BYTES = 10_000_000, 50_000_000  # Bot API 的上传上限
GEPH = ("127.0.0.1", 9909)  # 迷雾通，流量不另计。会话里的 7901 是付费节点，不拿来传文件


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


def site_name(url: str) -> str:
    return site_rules.site_name(url) or host_of(url).removeprefix("www.")


# ---------------------------------------------------------------- 待发清单


def queued(url: str) -> dict | None:
    return next((item for item in channel_queue.every() if url == item["url"] or public_url(url) == public_url(item["url"])), None)


def page_words(path: Path) -> str:
    """单页文件里看得到的文字，用来预览；不是网页时返回空。"""
    if path.suffix != ".html":
        return ""
    body = re.sub(r"(?is)<(script|style|svg|head)\b.*?</\1>|<!--.*?-->", " ", path.read_text(encoding="utf-8", errors="replace"))
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body))).strip()


def page_post(item: dict) -> Post:
    return Post(public_url(item["url"]), item["title"], item["author"], item["date"], files=[Path(item["file"])])


def parse(url: str, item: dict | None, folder: Path) -> Post:
    """认识的网站取正文和图片；不认识的，或没有取到时，用清单里的单页文件。"""
    if item and item["file"] and not site_rules.site_name(url):
        return page_post(item)
    try:
        return (site_rules.poster(url) or parse_with_parsehub)(url, folder)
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
    if line := next(filter(None, (footnote.add_telegram(Path(item["page"]), url, link, beside=bool(item.get("why")))
                                  for url in dict.fromkeys((item["url"], public_url(item["url"]))))), ""):  # 脚注里的小红书网址不带访问参数
        print(f"已写进 {item['page']}：\n{line}")
    else:
        print(f"条目里没有找到可以自动改的脚注，在参照日期后手动加上：[{footnote.TELEGRAM}]({link})")
    channel_queue.drop(item["url"])


# ---------------------------------------------------------------- 排版


def header(post: Post, saved: str) -> str:
    """消息开头：标题、作者、日期、原网址。返回 HTML。"""
    lines = [markup(post.title, post.url, "b")] if post.title else []
    lines.append(markup("，".join(x for x in (post.author, site_name(post.url), post.date) if x), post.url))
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
        if place > cut // 2:
            cut = place + 1
        elif (name := re.search(r"@[\w.@-]*$", text[:cut])) and name.start() > cut // 2:
            cut = name.start()  # 不把 @用户名 切成两半，半个会链接到别人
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


def geph_proxy() -> dict[str, str] | None:
    """迷雾通开着就走它，不然返回空，跟随系统的代理。"""
    try:
        socket.create_connection(GEPH, timeout=2).close()
    except OSError:
        return None
    return dict.fromkeys(("http", "https"), f"socks5h://{GEPH[0]}:{GEPH[1]}")


def too_big(bot: Bot, post: Post) -> list[Path]:
    """Bot API 发不了、但能用 big_file.py 发的文件。"""
    return [path for path in post.files if FILE_BYTES < path.stat().st_size <= bot.limit]


def send_big(bot: Bot, post: Post, first: int) -> bool:
    """发超过 50 MB 的文件，回复在正文后面。正文已经发出，所以失败只记下来，不退出。
    可能传很久，不占 telegram 锁，免得挡住别的会话。"""
    done = True
    for path in too_big(bot, post):
        try:
            bot.big_file(path, first)
        except Exception as error:  # noqa: BLE001 —— 错误信息可能带密钥，只报类型
            post.notes.append(f"大文件没有发成（{type(error).__name__}）。先到频道看有没有，没有再用 --big-files 补发")
            done = False
    return done


def send_missing_big(bot: Bot, post: Post) -> None:
    """--big-files：正文发过了，只补发当时太大的文件。"""
    link = read_json(LEDGER).get(post.url) or fail("这个网址还没发过，去掉 --big-files。")
    if not too_big(bot, post):
        fail("没有要补发的大文件，或者 .secrets/telegram.env 里没有 API_ID、API_HASH。")
    if not send_big(bot, post, int(link.rsplit("/", 1)[1])):
        fail(post.notes[-1])
    print(f"已补发到：{link}")


class Bot:
    def __init__(self, token: str, channel: str, api: tuple[int, str] | None = None) -> None:
        self._base, self.channel = f"https://api.telegram.org/bot{token}/", channel
        self.maybe_sent = False  # 有消息发出去了，或者说不准
        self._token, self._api = token, api
        self.limit = big_file.LIMIT if api else FILE_BYTES

    def call(self, method: str, data: dict, files: list[Path] = (), optional: bool = False) -> object:
        """optional：Telegram 拒绝时返回空，不退出。发消息一律静音，连着发很多条也不打扰订阅的人。"""
        if method.startswith("send"):
            data = data | {"disable_notification": "true"}
        for _ in range(4):
            with contextlib.ExitStack() as stack:
                handles = {f"file{i}": (path.name, stack.enter_context(path.open("rb"))) for i, path in enumerate(files)}
                try:
                    reply = requests.post(self._base + method, data=data, files=handles or None, timeout=300, proxies=geph_proxy()).json()
                except (requests.RequestException, ValueError) as error:
                    # 错误信息里有带密钥的网址，只报类型。没收到回复不等于没发出，不自动重发。
                    problem = type(error).__name__
                    reply = None
            if method.startswith("send") and (reply is None or reply.get("ok")):
                self.maybe_sent = True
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

    def big_file(self, path: Path, reply_to: int) -> None:
        big_file.send(path, self.channel, reply_to, self._token, self._api, GEPH)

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
        elif not FILE_BYTES < path.stat().st_size <= bot.limit:
            post.notes.append(f"{path.suffix.lstrip('.')} 文件超过 {bot.limit // 1_000_000} MB 或为空，没有上传")
    head, groups, first = header(post, saved), albums(files), None
    whole = f"{head}\n\n{markup(post.text, post.url)}".strip()
    if groups and tg_length(plain(whole)) <= CAPTION_LIMIT:
        first = bot.album(groups.pop(0), whole, None)
    else:
        room = TEXT_LIMIT - tg_length(plain(head)) - 2
        start = split_text(post.text, room)[:1]
        rest = post.text[len(start[0]):] if start else ""
        first = bot.text(f"{head}\n\n{markup(start[0], post.url) if start else ''}".strip(), None)
        for part in split_text(rest, TEXT_LIMIT):
            bot.text(markup(part, post.url), first)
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


def retry_preview(bot: Bot, number: str, item: dict) -> None:
    """用编辑消息的办法让 Telegram 重新抓一次预览，不用重发。"""
    message, link = int(number), item["link"]
    post = Post(link, item["title"], text=item["text"])
    tries, settled = item["tries"] + 1, False
    try:
        preview, seen = look(bot, message, 1)  # 可能已经自己出来了
        if not preview:
            # 网址加一个参数，避开 Telegram 记住的「没有预览」；消息里显示的网址不变
            fresh = f"{link}{'&' if '?' in link else '?'}preview={tries}"
            bot.call("editMessageText", {"chat_id": bot.channel, "message_id": message, "text": link,
                                         "link_preview_options": json.dumps({"url": fresh, "prefer_large_media": True})}, optional=True)
            preview, seen = look(bot, message, 3)
        if preview or (seen and tries >= len(RETRY_AFTER)):
            problem = settle(bot, link, message, preview, same_content(preview, post))
            print(f"https://t.me/{bot.channel[1:]}/{message}：{problem or '链接预览有了'}")
            settled = True
    except SystemExit as error:  # 一条没有回复，不耽误后面的，这条下次再试
        print(error)
    waiting = read_json(PENDING)
    if settled:
        waiting.pop(number, None)
    else:
        tries = min(tries, len(RETRY_AFTER) - 1)
        waiting[number] = item | {"tries": tries, "next": time.time() + RETRY_AFTER[tries]}
    write_json(PENDING, waiting)


def retry_previews(bot: Bot) -> None:
    """重试到时间的消息。一条要十几秒，所以每条单独排队，做完让一让，不挡住正要发的。"""
    for number in read_json(PENDING):
        with machine_lock("telegram"):
            item = read_json(PENDING).get(number)  # 排队时别的进程可能做过了
            if not item or item["next"] > time.time():
                continue
            retry_preview(bot, number, item)
        time.sleep(1)  # 排队的每半秒看一次，不停一下别人抢不到


def open_bot() -> Bot:
    settings = load_env(secrets_folder() / "telegram.env")
    token = load_env(Path(settings.get("TOKEN_FILE", "")).expanduser()).get("TELEGRAM_BOT_TOKEN", "")
    channel = settings.get("CHANNEL", "")
    if not token or not channel.startswith("@"):
        fail("缺少 .secrets/telegram.env 里的 TOKEN_FILE 或 CHANNEL。")
    api = (int(settings["API_ID"]), settings["API_HASH"]) if settings.get("API_ID") and settings.get("API_HASH") else None
    return Bot(token, channel, api)


def wait_and_retry(bot: Bot) -> None:
    """后台等到下一次重试；一小时内没有要做的就退出，剩下的由下次运行接着做。同时只有一个在等。"""
    try:
        with machine_lock("telegram-previews", wait=1):
            while (due := min((item["next"] for item in read_json(PENDING).values()), default=float("inf"))) < time.time() + 3600:
                time.sleep(max(0, due - time.time()))
                retry_previews(bot)
    except TimeoutError:
        pass


def start_background() -> None:
    """有等着预览的消息时，在后台接着做，不占用这次运行的时间。"""
    if read_json(PENDING):
        subprocess.Popen([sys.executable, __file__, "--background"], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def mark(path: Path, url: str, value: str | None) -> None:
    """在记录里写上或去掉一个网址。调用时要占着 telegram 锁。"""
    data = read_json(path)
    data.pop(url, None)
    write_json(path, data | ({url: value} if value else {}))


def send_once(bot: Bot, post: Post, force: bool) -> tuple[str, int]:
    """发正文，返回消息网址和编号；发过的编号是 0。调用时要占着 telegram 锁。"""
    if not force and (old := read_json(LEDGER).get(post.url)):
        return old, 0
    if not force and (began := read_json(SENDING).get(post.url)):
        fail(f"{began} 发这个网址时中断了，不知道发出了多少。先到 https://t.me/s/{bot.channel[1:]} 找有没有这个网址的消息：\n"
             f"已经发完整：telegram.py '{post.url}' --sent 第一条消息的网址，记下来并接着写脚注，不会再发。\n"
             "没有发出：加 --force 重发。只发出一部分：请 Lia 删掉那几条，再加 --force。")
    mark(SENDING, post.url, dt.datetime.now(BEIJING).strftime("%Y-%m-%d %H:%M"))
    try:
        first = send(bot, post, dt.datetime.now(BEIJING).date().isoformat())
    except SystemExit:
        if not bot.maybe_sent:  # Telegram 明确拒绝，什么都没发出
            mark(SENDING, post.url, None)
        raise
    link = f"https://t.me/{bot.channel[1:]}/{first}"
    mark(LEDGER, post.url, link)
    mark(SENDING, post.url, None)
    return link, first


def main() -> None:
    parser = argparse.ArgumentParser(description="把一个网页的正文、图片和视频转存到 Telegram 频道。")
    parser.add_argument("url", nargs="?", help="原网址")
    parser.add_argument("--title", help="覆盖标题")
    parser.add_argument("--author", help="覆盖作者")
    parser.add_argument("--date", help="覆盖发布日期")
    parser.add_argument("--dry-run", action="store_true", help="只解析和下载，不发送")
    parser.add_argument("--big-files", action="store_true", help="发过的网址，补发当时太大没发成的文件")
    parser.add_argument("--force", action="store_true", help="发过也再发一次")
    parser.add_argument("--sent", metavar="消息网址", help="上次中断前其实已经发完整了：记下第一条消息的网址，接着写脚注，不再发")
    parser.add_argument("--preview", action="store_true", help="这个网站以前没有链接预览，也再试一次")
    parser.add_argument("--retry-previews", action="store_true", help="只重试还没有链接预览的消息，不用写网址")
    parser.add_argument("--queue", action="store_true", help="列出两种网络存档都没存成、等着发的来源")
    parser.add_argument("--discard", action="store_true", help="这个网址不发了，从待发清单里去掉")
    parser.add_argument("--background", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    drop_proxies()

    if args.background:
        wait_and_retry(open_bot())
        return
    if args.retry_previews:
        retry_previews(open_bot())
        print(f"还在等预览的：{len(read_json(PENDING))} 条")
        return
    if args.queue:
        for item in channel_queue.every():
            print(f"{item['title'] or '（无标题）'}\t{item['url']}\t{item['file'] or '没有单页文件'}\t{item.get('why') or '网络存档没存成'}")
        return
    if not args.url:
        parser.error("要写原网址")
    item = queued(args.url)
    if args.discard:
        print("已去掉" if item and channel_queue.drop(item["url"]) else "待发清单里没有这个网址")
        return
    if args.sent:
        if not re.fullmatch(r"https://t\.me/\w+/\d+", args.sent):
            parser.error("--sent 要写消息网址，例如 https://t.me/ggame_archive/268")
        with machine_lock("telegram"):
            mark(LEDGER, public_url(args.url), args.sent)
            mark(SENDING, public_url(args.url), None)
    if not args.dry_run and not args.force and not args.big_files and (old := read_json(LEDGER).get(public_url(args.url))):
        print(f"已经存过：{old}")
        start_background()
        if item:
            finish(item, old)
        return
    if why := site_rules.problem(args.url):
        fail(why)
    with tempfile.TemporaryDirectory(prefix="ggame-telegram-") as folder:
        post = parse(args.url, item, Path(folder))
        for name in ("title", "author", "date"):
            if getattr(args, name) is not None:
                setattr(post, name, getattr(args, name))
        if not (post.title or post.text or post.files):
            fail("没有取到正文，也没有图片或视频，不发送。")
        print(f"标题：{post.title or '（无）'}\n作者：{post.author or '（无）'}\n日期：{post.date or '（无）'}\n网址：{post.url}\n"
              f"正文：{len(post.text)} 字\n文件：{len(post.files)} 个，{sum(p.stat().st_size for p in post.files) // 1024} KB")
        for note in post.notes:
            print(f"注意：{note}")
        if not (post.author and post.date):
            missing = "、".join(word for word, value in (("作者", post.author), ("日期", post.date)) if not value)
            print(f"注意：没有取到{missing}" + ("，网页上有的话，发送时用 --author、--date 补上。" if args.dry_run else "，照样发出。"))
        if args.dry_run:
            if item and item["file"] and post.files == [Path(item["file"])]:
                print(f"单页文件：{item['file']}\n开头：{page_words(post.files[0])[:200]}")
            print("只预览，没有发送。")
            return
        if sum(p.stat().st_size for p in post.files) > PHOTO_BYTES and not geph_proxy():
            fail("文件超过 10 MB，迷雾通没开，没有发送。打开迷雾通再重跑，不用付费节点传。")
        bot = open_bot()
        if args.big_files:
            send_missing_big(bot, post)
            return
        shown = len(post.notes)
        with machine_lock("telegram"):
            link, first = send_once(bot, post, args.force)
        if first:
            send_big(bot, post, first)  # 下载的文件在临时文件夹里，要在删掉之前发
    print(f"Telegram 转存：{link}" if first else f"已经存过：{link}")
    for note in post.notes[shown:]:
        print(f"注意：{note}")
    post.notes.clear()
    try:
        if item:
            finish(item, link)  # 先写脚注，再等预览：预览慢，也可能没有
    finally:
        if first:
            with machine_lock("telegram"):
                preview = send_preview(bot, post, first, args.preview)
            if preview:
                print(f"原链接：https://t.me/{bot.channel[1:]}/{preview}")
            for note in post.notes:
                print(f"注意：{note}")
        start_background()


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)  # 输出存进文件时也逐行写，中途断了看得到做到哪一步
    main()
