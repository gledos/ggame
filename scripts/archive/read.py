# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "playwright>=1.55", "cryptography>=45", "ruamel.yaml>=0.18", "brotli>=1.1", "requests>=2.32"]
# ///
"""读原网页和旧快照，存成网页和文本，供写稿时查。只读：不提交存档，不写 Zotero，不改条目。

在工作树根目录运行：

    uv run scripts/archive/read.py 输出目录 名字=来源 [名字=来源 …]
    uv run scripts/archive/read.py 输出目录 --page 标签=板块/页面 [--page …] [--base origin/master]
    uv run scripts/archive/read.py 输出目录 --wait 名字=来源 …    archive.today 要验证时等 Lia 点完再接着读，放在后台运行

来源可以是：
    https://web.archive.org/web/时间/网址   Internet Archive 的快照
    AbCdE 或 https://archive.today/AbCdE    archive.today 的快照，在虚拟屏幕里打开
    其它网址                                原网页，直接下载不行时改用无窗口的 Chrome
    已经存下的 .html 文件                   只转文本
    Internet Archive 的查询网址             列出一个网址有哪些快照，一行一份，存成 名字.txt。照抄时换掉「原网址」，外面的单引号要留着：
        名字='https://web.archive.org/cdx/search/cdx?url=原网址&fl=timestamp,statuscode,original&collapse=digest&limit=50'
        从最早的列起，相邻的同样内容只列一份；limit=-50 是最近的 50 份。原网址里的 & 写成 %26
--page 读旧页里引用的全部 Internet Archive 快照，旧页取自 --base 那一版（默认看环境变量 BASE，没有就是 origin/master）。

存成 名字.html 和 名字.txt（--page 的是 标签-时间，archive.today 的是 at-名字）。PDF 存成 .pdf，要另外读；
JSON、纯文本原样存。已有的跳过，可以原样重跑。
要读的一次全写上，不用拆成几条命令：原网页同时读三个，Internet Archive 和 archive.today 有限流，逐份读。

验证页、出错页、离线页和只有脚本的空壳一律报错，留在 名字.坏页.html 里，不当成正文。
要引的就是这种提示页时加 --any。

退出码：1 有没读到的；3 archive.today 要人机验证，请 Lia 点一次，同时加 --wait 在后台重跑；4 Internet Archive 一直限流，过一阵再重跑。
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import subprocess
import sys
import time
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass
from html import unescape
from pathlib import Path

import archive_today
import box
from box import SCREEN, BoxError, BoxTab
from download import fetch
from internet_archive import excluded, ia_raw
from judge import BLOCK_MARKERS, GONE_TITLE, WEAK, blocked_title, is_pdf, is_shell, looks_blocked, looks_gone, normalize, page_text
from metadata import decode_html

SNAPSHOT = re.compile(r"https?://web\.archive\.org/web/(\d{4,14})(?:\w\w_)?/(.+)")
CITED = re.compile(r'https?://web\.archive\.org/web/(\d{14})(?:\w\w_)?/(.*?)(?=\)[\s,，。.》」）*\]]|\)$| ")', re.M)  # 脚注里的，网址本身可能带括号
SHORT = re.compile(r"[A-Za-z0-9]{4,6}(?:#\S*)?")
AT = re.compile(r"(?:https?://)?archive\.(?:today|is|ph|li|md|vn|fo)/(.+)")
BROKEN = re.compile(r"(?:^|\W)(?:error\W*[45]\d\d|[45]\d\d\W+(?:error|bad gateway|service|web server))|temporarily offline|^wayback machine$", re.I)
PAGES = 3  # 同时读几个原网页
TABS = 4  # archive.today 每读几份放开一次排队，让别的会话用
AGAIN = 3  # --wait 时，点完验证一份都没读到又要验证，连着几次就停


class Unread(RuntimeError):
    """这一份没读到，写明原因。"""


class Limited(RuntimeError):
    """Internet Archive 一直回 429。"""


@dataclass
class Item:
    name: str
    kind: str  # ia、at、web、file
    url: str


def parse(argument: str) -> Item:
    named = re.fullmatch(r"([\w-]+)=(.+)", argument)
    name, source = (named[1], named[2]) if named else ("", argument)
    name = name or re.sub(r"\W+", "_", source)[-40:]
    if SNAPSHOT.fullmatch(source):
        return Item(name, "ia", source)
    if found := AT.fullmatch(source):
        return Item(f"at-{name}", "at", archive_today.AT_HOME + found[1])
    if re.match(r"https?://", source):
        return Item(name, "web", source)
    if source.endswith((".html", ".htm")):
        return Item(name if named else Path(source).stem, "file", source)
    if SHORT.fullmatch(source):
        return Item(f"at-{name}", "at", archive_today.AT_HOME + source)
    raise ValueError(f"看不懂来源：{argument}" + ("（读旧页里的快照要写成 --page 标签=板块/页面）" if "/" in source else ""))


def cited(argument: str, base: str) -> list[Item]:
    """旧页里引用的 Internet Archive 快照。"""
    label, _, page = argument.partition("=")
    if not page or not re.fullmatch(r"[\w-]+", label):
        raise ValueError(f"--page 要写成 标签=板块/页面：{argument}")
    path = f"docs/{page.removeprefix('docs/').removesuffix('.md')}.md"
    shown = subprocess.run(["git", "show", f"{base}:{path}"], capture_output=True, text=True)
    if shown.returncode:
        raise ValueError(f"{base} 里没有 {path}")
    found = list(dict.fromkeys(CITED.findall(shown.stdout)))
    if not found:
        print(f"{label} 这一页没有引用 Internet Archive 的快照", flush=True)
    items, used = [], set()
    for stamp, url in found:
        name = base_name = f"{label}-{stamp}"
        number = 1
        while name in used:  # 两个网址恰好在同一秒存的
            name = f"{base_name}-{(number := number + 1)}"
        used.add(name)
        items.append(Item(name, "ia", f"https://web.archive.org/web/{stamp}/{url}"))
    return items


def whole_text(html: str) -> tuple[str, str]:
    """标题，和页面上的全部文字。不挑正文：导航、评论也可能是依据。"""
    title = re.search(r"(?s)<title[^>]*>(.*?)</title>", html)
    text = re.sub(r"(?s)<(script|style|svg|noscript)\b.*?</\1>", "", html)
    text = re.sub(r"<(br|/p|/div|/li|/tr|/h\d)[^>]*>", "\n", text)
    text = unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\r]+", " ", text))
    return unescape(title[1].strip()) if title else "", text.strip()


def problem(title: str, text: str, body: bytes = b"") -> tuple[str, bool]:
    """(哪里不对, 是不是肯定不能用)。没有问题时是空的。body 只在有原网页时给。"""
    title, size = " ".join(title.split()), len(normalize(text))
    if blocked_title(title) or BROKEN.search(title):
        return f"是验证页或出错页（{title[:40]}）", True
    if GONE_TITLE.fullmatch(title) or looks_gone(body):
        return f"只剩内容不存在的提示（{title[:40]}）", True
    if size < 200 and is_shell(body, "text/html"):
        return "只有脚本，没有正文", True
    if size < 50:
        return f"几乎没有字：{' '.join(text.split())[:60]}" if size else "是空白页", True
    if body and looks_blocked(body):
        marks = [mark for mark in BLOCK_MARKERS if mark in page_text(body).lower()]
        if size >= 200 and marks and set(marks) <= WEAK:  # 可能是正常网页，只是边角里有这些字
            return f"里面有「{marks[0]}」，看一眼是不是验证页、登录页", False
        return f"是验证页或登录页（{'、'.join(marks[:2]) or title[:40]}）", True
    return "", False


def is_html(body: bytes, content_type: str) -> bool:
    return "html" in content_type or bool(re.search(rb"<(?:!doctype html|html|head|body|title)\b", body[:3000], re.I))


def keep(out: Path, item: Item, body: bytes, content_type: str, anything: bool) -> str:
    """存下来，返回要打印的一句。坏页另存，并报错。"""
    if is_pdf(body, content_type):
        (out / f"{item.name}.pdf").write_bytes(body)
        return f"{len(body)} PDF，要另外读"
    if not is_html(body, content_type):
        if not re.search(r"json|xml|^text/|^$", content_type) or b"\0" in body[:1000]:
            raise Unread(f"不是网页（{content_type}）")
        listing = item.url.startswith("https://web.archive.org/cdx/")  # 只有一份快照时很短，也是有用的
        if listing and not body.strip():
            raise Unread("Internet Archive 没有符合条件的快照")
        if len(body.strip()) < 50 and not listing and not anything:
            raise Unread(f"几乎没有字：{body.strip().decode('utf-8', 'replace')}")
        (out / f"{item.name}{'.json' if 'json' in content_type else '.txt'}").write_bytes(body)
        return f"{len(body)} 原样存下"
    title, text = whole_text(decode_html(body))
    wrong, certain = problem(title, text, body)
    bad = out / f"{item.name}.坏页.html"
    if certain and not anything:
        bad.write_bytes(body)
        raise Unread(f"{wrong}，网页在 {bad}")
    (out / f"{item.name}.html").write_bytes(body)
    (out / f"{item.name}.txt").write_text(f"URL {item.url}\nTITLE {title}\n{text}", encoding="utf-8")
    bad.unlink(missing_ok=True)
    return f"{len(body)} 字{len(text)}" + (f" ⚠️ {wrong}" if wrong else "")


def had(out: Path, item: Item, anything: bool) -> bool:
    """以前存过、能用。以前的工具把坏页也当成正文存了，这里挪开，重新读。"""
    if item.kind == "at":
        return (out / f"{item.name}.txt").exists()
    if any((out / f"{item.name}{suffix}").exists() for suffix in (".pdf", ".json")):
        return True
    page, text = out / f"{item.name}.html", out / f"{item.name}.txt"
    if not page.exists():
        return text.exists()
    title, words = whole_text(decode_html(body := page.read_bytes()))
    if problem(title, words, body)[1] and not anything:
        page.replace(out / f"{item.name}.坏页.html")
        if text.exists():
            text.replace(out / f"{item.name}.坏页.txt")
        return False
    if not text.exists():
        keep(out, item, body, "text/html", anything)
    return True


def download(item: Item) -> tuple[bytes, str]:
    if item.kind == "file":
        return Path(item.url).read_bytes(), "text/html"
    if item.kind == "ia":
        try:
            return fetch(ia_raw(item.url), tries=1)
        except OSError as error:
            if "HTTP Error 429" in str(error):  # 只看状态码：网址里也可能有 429
                raise Limited from error
            raise Unread("这个网站不让 Internet Archive 公开快照" if excluded(error) else str(error)) from error
    import archive  # 只有读原网页才用得到

    source = archive.Source(item.url)
    archive.download_original(source)
    if source.body is None:
        failed = [note for note in source.notes if "下载失败" in note]
        raise Unread(failed[0] if failed else "原网页拦截脚本，无窗口的 Chrome 也读不到正文")
    return source.body, source.content_type


def read_one(out: Path, item: Item, anything: bool) -> str:
    return f"{item.name} {keep(out, item, *download(item), anything)} {item.url[:120]}"


def read_at(tab: BoxTab, out: Path, item: Item, anything: bool) -> str:
    page, _ = archive_today.at_visit(tab, item.url, "", time.time() + 180)
    if not page:
        raise Unread("没有给出快照")
    html = tab.html()
    wrong, certain = problem(page["title"], page["text"])
    if certain and not anything:
        (bad := out / f"{item.name}.坏页.html").write_text(html, encoding="utf-8")
        raise Unread(f"{wrong}，网页在 {bad}")
    original = re.match(r"https?://archive\.[a-z]+/[\d.\-]+/(.+)", page["l"])
    head = {"o": page["from"][0] if page["from"] else original[1] if original else "", "l": page["l"], "t": page["title"]}
    (out / f"{item.name}.html").write_text(html, encoding="utf-8")
    (out / f"{item.name}.txt").write_text(json.dumps(head, ensure_ascii=False) + "\n\n" + page["text"], encoding="utf-8")
    return f"字{len(page['text'])} {page['title'][:50]} {page['l'][:100]}" + (f" 缺图 {page['lost']}" if page["lost"] else "")


def run(out: Path, items: list[Item], anything: bool = False, wait: bool = False) -> int:
    """逐份读，返回退出码。一边停下时，另一边照常读完。"""
    todo, unread, code = [], [], 0
    for item in items:
        if had(out, item, anything):
            print(f"{item.name} 已有", flush=True)
        else:
            todo.append(item)

    def failed(item: Item, reason: object) -> None:
        unread.append(item.name)
        print(f"{item.name} 没读到：{str(reason)[:300]}", flush=True)

    limited = False

    def settle(item: Item, result: Callable[[], str]) -> None:
        nonlocal limited
        try:
            print(result(), flush=True)
        except Limited:
            limited = True
            failed(item, "Internet Archive 一直限流，已经自动停过几次，其余的快照先不读")
        except (Unread, OSError, RuntimeError) as error:
            failed(item, error)

    pages = [item for item in todo if item.kind == "web"]
    # 用进程，不用线程：无窗口 Chrome 打开期间会改整个进程的代理变量（chrome.direct）
    with ProcessPoolExecutor(min(PAGES, len(pages))) if len(pages) > 1 else contextlib.nullcontext() as pool:
        running = {pool.submit(read_one, out, item, anything): item for item in pages} if pool else {}
        for item in todo:
            if item.kind == "at" or item in running.values():
                continue
            if limited and item.kind == "ia":
                unread.append(item.name)
            else:
                settle(item, lambda item=item: read_one(out, item, anything))
        for done in as_completed(running):
            settle(running[done], done.result)

    later = [item for item in todo if item.kind == "at"]
    waiting, stuck = list(later), 0
    try:
        while waiting and not code:
            captcha = False
            with BoxTab() as tab:
                for item in waiting[:TABS]:
                    try:
                        print(item.name, read_at(tab, out, item, anything), flush=True)
                    except archive_today.CaptchaNeeded:
                        captcha = True
                        break
                    except BoxError:
                        raise
                    except (Unread, RuntimeError) as error:
                        failed(item, error)
                    waiting.remove(item)
                    stuck = 0
            if captcha and wait and (stuck := stuck + 1) <= AGAIN:
                print(f"archive.today 要人机验证，还剩 {len(waiting)} 份，等 Lia 点完接着读", flush=True)
                box.wait()
            elif captcha:
                left = [item.name for item in waiting]
                unread += left
                print(f"archive.today 要人机验证，停下。请在对话里告诉 Lia 打开 {SCREEN} 点一次，同时加 --wait 在后台重跑，通过后会接着读。没读的：{' '.join(left)}", flush=True)
                code = 3
    except BoxError as error:
        print(f"虚拟屏幕用不了：{error}", flush=True)
        unread += [item.name for item in later if not (out / f"{item.name}.txt").exists() and item.name not in unread]
    if unread:
        print(f"没读到 {len(unread)} 份：{' '.join(unread)}。没读到的不能算核实过", flush=True)
    return code or (4 if limited else 1 if unread else 0)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("out", type=Path, metavar="输出目录")
    parser.add_argument("sources", nargs="*", metavar="名字=来源")
    parser.add_argument("--page", action="append", default=[], metavar="标签=板块/页面", help="读旧页里引用的 Internet Archive 快照，可以写几次")
    parser.add_argument("--base", default=os.environ.get("BASE") or "origin/master", help="旧页取自哪一版")
    parser.add_argument("--any", action="store_true", help="验证页、出错页也照存，引的就是这种提示页时用")
    parser.add_argument("--wait", action="store_true", help="archive.today 要人机验证时，等 Lia 点完（最多 12 小时）再接着读，放在后台运行")
    args = parser.parse_args()
    try:
        items = [item for page in args.page for item in cited(page, args.base)] + [parse(source) for source in args.sources]
    except ValueError as error:
        parser.error(str(error))
    if len({item.name for item in items}) != len(items):
        parser.error("有重复的名字")
    if not args.page and not items:
        parser.error("没有写要读什么")
    args.out.mkdir(parents=True, exist_ok=True)
    sys.exit(run(args.out, items, args.any, args.wait))


if __name__ == "__main__":
    main()
