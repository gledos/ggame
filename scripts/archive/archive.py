# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "playwright>=1.55", "cryptography>=45", "ruamel.yaml>=0.18", "brotli>=1.1", "requests>=2.32"]
# ///
"""把一个脚注来源（以及它的附件）存档，存进 Zotero，并生成脚注。

用法：
    uv run scripts/archive/archive.py 原网址 --page docs/路径/页面.md [--attach 附件网址 --attach-title 附件标题 ...]

加 --zotero-only 时，只下载原文和附件、存进 Zotero 并生成脚注，不查找或提交网络存档。

默认流程（详见 .github/LIA-ARCHIVE.md）：
1. 下载原网页，先查 Internet Archive 已有的快照，从最老的查起，正文对得上、又不早于所引内容的日期，就直接沿用，不再存新的（要存当天的样子时加 --fresh）。
   比较正文时拿不准的，交给本机常驻的 Qwen 服务判断。
2. 没有合用的旧快照，才用 Internet Archive 的 Save Page Now API 存档（密钥在 .secrets/ia-s3.env），存完同样核对。
3. 都不行时，在虚拟屏幕里提交到 archive.today（原网页已经 4xx 时不提交）。
   两样都没存成，或者漏了图的，另存一份没登录的单页文件，列入 ggame Archive 频道的待发清单，由 telegram.py 发。
4. 在 Zotero 的 ggame_mac/<页面路径> 建条目，加本地快照和存档链接。
5. 打印脚注。

各步的代码：
    download.py          直连、代理和重试
    capture.py           用 Chrome 打开网页，存成单页文件
    images.py            截存前加载图片，存完查漏图
    judge.py             看网页是正文、验证页、失效提示还是空壳
    internet_archive.py  查旧快照、提交、取回
    archive_today.py     看同域名近期能不能存，再提交、重试
    verify.py            核对快照和原文，拿不准时问 Qwen
    sites.py             哪些网站存不了，什么时候停手
    site_rules/          各网站的专门规则：网址、标题、日期，一个网站一个文件

本机设置放在主文件夹的 .secrets/（不进 git；在工作树里运行时也读主文件夹的）：
    ia-s3.env    IA_ACCESS_KEY=…、IA_SECRET_KEY=…
    archive.env  QWEN_BASE、QWEN_MODEL、QWEN_KEY_FILE：本机常驻 Qwen 服务的地址、模型名和密钥文件（可选；
                 不设、服务没响应或 eco 关着就不用 Qwen，拿不准的交给人看）
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field, replace
from html import unescape
from pathlib import Path

import trafilatura

sys.path.insert(0, str(Path(__file__).resolve().parent))
import footnote as footnote_mod  # noqa: E402
import box  # noqa: E402
import channel_queue  # noqa: E402
import ia_queue  # noqa: E402
import images  # noqa: E402
import open_tab  # noqa: E402
from capture import browser_fetch, headless_fetch, public_page  # noqa: E402
from internet_archive import (ExcludedFromWayback, SnapshotUnreachable, drop_unfinished, fetch_new_snapshot, first_capture, ia_existing, ia_raw, ia_save,  # noqa: E402
                              keep_unfinished, lost_images, minutes_old, tweet_snapshots, unfinished)
from verify import Qwen, Verdict, verify  # noqa: E402
from archive_today import ArchiveMismatch, NO_OLD, TWEET_UNKNOWN, CaptchaNeeded, at_old_note, at_save  # noqa: E402
from download import comparable_url, fetch, log  # noqa: E402
from judge import coverage, is_pdf, is_shell, looks_blocked, looks_gone, normalize, page_text, too_early, without_embeds  # noqa: E402
import site_rules  # noqa: E402
import uses  # noqa: E402
import sites  # noqa: E402
import spare  # noqa: E402
from sites import SiteRefused  # noqa: E402
from metadata import clean_author, decode_html, fallback_title, guessed_from_domain, is_domain, is_site_itself, missing_fields, published_date, short_site, site_from_title, url_date
import zotero_local as zot  # noqa: E402
from chrome import ChromeError  # noqa: E402
from machine_lock import machine_lock  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]


def secrets_folder() -> Path:
    """本机设置 .secrets/ 放在主文件夹（ggame）里；在工作树（ggame-zensical）里运行时也去主文件夹找。"""
    if (ROOT / ".secrets").is_dir():
        return ROOT / ".secrets"
    try:
        common = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--path-format=absolute", "--git-common-dir"],
                                capture_output=True, text=True, timeout=10).stdout.strip()
    except OSError:
        common = ""
    return Path(common).parent / ".secrets" if common else ROOT / ".secrets"


SECRETS = secrets_folder()


def load_env(name: str) -> dict:
    path = SECRETS / name
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            out[key.strip()] = value.strip()
    return out


# ---------------------------------------------------------------- 频道待发


def public_copy(source: Source) -> tuple[bytes, str]:
    """可以公开的单页文件和扩展名；没有时返回空内容和原因。

    先用没登录的会话重新存，图片更全；存不成就用手上的 body，登录后打开的也可以（Lia 说账号名露出来没关系）。"""
    if source.body and is_pdf(source.body, source.content_type):
        return source.body, ".pdf"  # PDF 都是不带账号直接下载的
    original, why = page_text(source.body) if source.body else "", ""
    for again in (False, True) if source.body and source.plain else (False,):
        try:
            body = public_page(source.url, source.body, source.content_type) if again else public_page(source.url)
        except (OSError, RuntimeError) as error:
            why = f"没登录的会话打不开（{error if isinstance(error, ChromeError) else type(error).__name__}）"
            continue
        text = page_text(body) if body else ""
        if not body or looks_blocked(body) or len(normalize(text)) < 50:
            why = "没登录时看不到正文"
        elif original and coverage(original, text) < 0.6:
            why = "没登录时看到的和存下的原文对不上"
        else:
            return body, ".html"
    if source.body and not source.plain:
        return source.body, ".html"
    return b"", why


def queue_for_channel(source: Source, page: Path) -> None:
    """两种网络存档都没存成的，或者漏了图的，列入频道待发清单。发不发由 Lia 看过再定。"""
    if source.dead and not source.body:
        return
    log(f"另存可以公开的单页文件：{source.url}")
    body, kind = public_copy(source)
    if not body and not site_rules.site_name(source.url):
        source.notes.append(f"没有可以发到频道的单页文件：{kind}")
        return
    info = {"title": source.title, "author": source.author, "date": source.date, "key": source.key, "page": str(page.resolve()), "why": source.lost}
    channel_queue.add(source.url, info, body, kind if body else "")
    source.notes.append("已列入 ggame Archive 频道待发" + ("" if body else f"（没有单页文件：{kind}）")
                        + ("。先别发：打开 archive.today 的旧快照看一下（没查到的过一会儿再查 archive.today/timemap/原网址），能用就引它，"
                           f"用 telegram.py '{source.url}' --discard 移出清单；不能用再发" if source.look else
                           f"，直接发：uv run scripts/archive/telegram.py '{source.url}'"))


# ---------------------------------------------------------------- 元数据与 Zotero


@dataclass
class Source:
    url: str
    title: str = ""
    author: str = ""
    site: str = ""
    date: str = ""
    since: str = ""  # 引的是这一天的内容，更早的快照不沿用
    body: bytes | None = None
    content_type: str = ""
    ia: str = ""
    at: tuple[str, str] | None = None
    verdict: Verdict | None = None
    notes: list[str] = field(default_factory=list)
    mismatch: bool = False
    dead: bool = False  # 原网址返回 404 或 410
    plain: bool = False  # body 是不带账号直接下载的，可以公开
    key: str = ""
    snapshot: bytes = b""  # Internet Archive 那份快照的网页
    submitted: float = 0.0  # 这次新存的快照是什么时候提交的
    stale: str = ""  # 加了 --fresh，Internet Archive 给的却是以前的快照
    look: bool = False  # archive.today 有没核对过的旧快照，或者没查到有没有
    lost: str = ""  # 网络存档漏了图，写明是哪一边、几张
    uses: tuple[str, ...] = ()  # 条目参考了来源里的什么（见 uses.py），空的是没有标过

    @property
    def cited(self) -> str:
        """写进 Zotero 和脚注的网址，不含临时的访问参数。"""
        return site_rules.cited_url(self.url)


def site_metadata(source: Source, html: str) -> None:
    """常见网站的专门规则（site_rules/），优先于通用识别。已经有的不改。"""
    for name, value in site_rules.metadata(source.url, html).items():
        if not getattr(source, name):
            setattr(source, name, value)


def date_in_page(date: str, url: str, html: str) -> bool:
    """网页或网址里确实写着这个日期。识别库找不到日期时会猜一个（例如 2018-01-01），不能直接用。"""
    try:
        day = dt.date.fromisoformat(date[:10])
    except ValueError:
        return False
    y, m, d = day.year, day.month, day.day
    # 指向别的网页的链接，网址里的日期是那一页的
    html = re.sub(r"""(<a\b[^>]*?\bhref=)("[^"]*"|'[^']*'|[^\s>"']+)""", lambda m: m[0] if comparable_url(m[2].strip("\"'")) == comparable_url(url) else m[1], html, flags=re.I | re.S)
    # 网站重新生成网页的时间，和样式、脚本网址里的版本号，都不是发布日期
    html = re.sub(r"页面生成时间[^\"'<>]*|\?[a-z]*=?\d{8,14}(?=[\"'\s>])", "", html)
    html = re.sub(r"[\u4e00-\u9fff][AB]\d(?:\.[AB]\d)*-\d{8}", "", html)  # 页脚的经营许可证号，如「粤B2-20180425」
    if re.search(rf"(?<!\d){y}\s?(?:[-/.]|年)\s?0?{m}\s?(?:[-/.]|月)\s?0?{d}(?!\d)|(?<!\d){y}{m:02}{d:02}(?!\d)", url + "\n" + html):
        return True
    if re.search(rf"/{y}/?{m:02}[-/]?{d:02}(?!\d)", url):
        return True
    month = rf"{day:%b}[a-z]*\.?"
    if re.search(rf"(?<!\d){d}(?:st|nd|rd|th)?\s+{month},?\s+{y}|{month}\s+0?{d}(?:st|nd|rd|th)?,?\s+{y}", html, re.I):
        return True
    # 隐藏的发布时间常写成 Unix 时间戳（秒或毫秒），按北京时间和 UTC 都算
    for stamp in set(re.findall(r"(?<![\d.])(1\d{9})(?:\d{3})?(?![\d.])", html)):
        for zone in (0, 8):
            if dt.datetime.fromtimestamp(int(stamp), dt.timezone(dt.timedelta(hours=zone))).date() == day:
                return True
    return False


def guess_metadata(source: Source, qwen: Qwen | None) -> None:
    if source.body and not is_pdf(source.body, source.content_type):
        html = decode_html(without_embeds(source.body))
        site_metadata(source, html)
        given_author = source.author
        known_date = source.date  # 手动指定的，或网站专门规则读到的，不用再核对
        domain = ""  # 只读到域名时先留着，找不到网站名再用
        meta = trafilatura.extract_metadata(html)
        if meta:
            if re.search(r"<title\b[^>]*>\s*[^<\s]|og:title", html):  # 都没有时，识别库会拿「相关视频」之类的小标题凑数
                found = meta.title or ""
                address = urllib.parse.urlsplit(source.url)
                if address.path not in ("", "/") and found.lower() in (address.hostname or "").lower().split("."):
                    # 识别库把站名「Reddit」当成了内页的标题，改看网页头部写的
                    head = re.search(r'\bproperty="?og:title"? content="([^"]+)"', html)
                    found = unescape(head[1]).strip() if head else ""
                if (address.hostname or "").endswith("reddit.com"):
                    found = re.sub(r"^r/\w+ - ", "", found)
                source.title = source.title or found
            if not re.search(r"://(?:www\.)?zhihu\.com/question/", source.url):  # 读到的是某个答主，还带着头衔和「关注」
                source.author = source.author or clean_author(meta.author or "")
            found = short_site(meta.sitename or "")
            if "Comsenz" in found:
                found = ""  # 论坛程序的版权行
            if is_domain(found, source.url) or guessed_from_domain(found, source.url, html):
                domain, found = found, site_from_title(html, source.title)
            source.site = source.site or found
            source.date = source.date or url_date(source.url) or published_date(html)
            if not source.date and meta.date and date_in_page(meta.date, source.url, html):
                source.date = meta.date
        if qwen and not (source.title and source.author and source.site and source.date) and qwen.available():
            try:
                answer = qwen.ask(
                    "从网页正文开头提取引用信息，只回答 JSON：{\"title\": \"\", \"author\": \"\", \"site\": \"\", \"date\": \"YYYY-MM-DD\"}。"
                    "author 是作者、发布机构或账号；site 是网站对外显示的名称（不是域名）；不知道的留空。",
                    f"网址：{source.url}\n已知：标题={source.title}；作者={source.author}；网站={source.site}；日期={source.date}\n\n"
                    + page_text(source.body)[:3000],
                )
                source.title = source.title or str(answer.get("title") or "")
                source.author = source.author or clean_author(str(answer.get("author") or ""))
                source.site = source.site or str(answer.get("site") or "")
                source.date = source.date or str(answer.get("date") or "")
            except (OSError, ValueError, KeyError) as error:
                source.notes.append(f"Qwen 提取元数据失败：{error}")
        if source.site == "GreatFire":
            source.author = ""  # 会误认成检测工具的名字
        if not given_author and is_site_itself(source.author, source.site, source.url):
            source.author = ""
        if not source.site and domain:
            source.site = domain
            source.notes.append(f"没有识别到网站名，先用域名 {domain}；可用 --site 指定")
        if source.date and source.date != known_date and not date_in_page(source.date, source.url, html):
            source.notes.append(f"识别到的日期 {source.date} 在网页里找不到依据，没有采用")
            source.date = ""
        address = urllib.parse.urlsplit(source.url)
        if source.date != known_date and address.path in ("", "/") and not address.query:
            source.date = ""  # 网站首页没有发布日期，读到的都是别的东西
        if not source.date:
            source.notes.append("没有识别到可靠的发布日期，日期留空；网页上有日期的话用 --date 指定")
    source.title = re.sub(r"\s+(?=[（《「〈])|(?<=[）》」〉])\s+", "", source.title.strip())
    if not source.title:
        source.title = fallback_title(source.url)


def save_to_zotero(source: Source, collection: str, accessed: str, publisher_default: str = "", fresh: bool = False) -> str:
    existing = zot.find_item(collection, source.cited)
    pdf = bool(source.body and is_pdf(source.body, source.content_type))
    untitled = site_rules.find(source.url).untitled
    fields = {
        "title": source.title,
        "creators": [{"creatorType": "author", "name": name.strip()} for name in re.split("[;；]", source.author) if name.strip()],
        "date": source.date,
    }
    if existing:
        key = existing["key"]
        kind = existing["itemType"]
        if kind in ("webpage", "document"):
            fields["publisher" if kind == "document" else "websiteTitle"] = source.site or publisher_default
            if source.title == fallback_title(source.url):
                fields.pop("title")
            changes = missing_fields(existing, fields, title_placeholder=True)  # 上次没读到标题、拿网址末尾代替的，换成真的
            if changes:
                zot.update_metadata(existing, changes)
                source.notes.append("已补齐 Zotero 字段 " + "、".join(changes))
    else:
        fields.update(itemType="forumPost" if untitled else "document" if pdf else "webpage", url=source.cited,
                      accessDate=accessed, collections=[collection], tags=[{"tag": "ggame"}])
        fields["forumTitle" if untitled else "publisher" if pdf else "websiteTitle"] = source.site or publisher_default
        key = zot.create_item(fields)
    if source.ia:
        zot.add_link(key, zot.IA, source.ia)
    if source.at:
        zot.add_link(key, zot.AT, source.at[0])
        zot.add_link(key, zot.AT_SHORT, source.at[1])
    again = fresh and bool(existing) and zot.has_file(key)
    if again and source.body:
        source.notes.append("Zotero 里已有旧的本地副本，新的另附一份")
    if source.body and (again or not zot.has_file(key)):
        suffix = ".pdf" if pdf else ".html"
        name = re.sub(r'[\\/:*?"<>|\s]+', "_", source.title)[:80] or "snapshot"
        if again:
            name += dt.datetime.now().strftime("_%Y%m%d-%H%M%S")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / f"{name}{suffix}"
            path.write_bytes(source.body)
            zot.attach_file(key, path)
    return key


# ---------------------------------------------------------------- 主流程


def download_original(source: Source, window: bool = False) -> bool:
    """下载原文供本地快照和元数据使用，返回原网页是否已失效。"""
    gone = refused = False
    if (special := site_rules.find(source.url).page) and (body := special(source.url)):
        source.body, source.content_type, source.plain = body, "text/html", True
        return False
    try:
        source.body, source.content_type = fetch(source.url)
        source.plain = True
    except OSError as error:
        code = error.code if isinstance(error, urllib.error.HTTPError) else 0
        # 401、403 多半是拦截脚本（Cloudflare 的验证页也是 403），网页还在，换浏览器打开
        refused = code in (401, 403)
        # 其它 4xx 说明原网页已经不在了，archive.today 只会存下错误页
        gone = 400 <= code < 500 and not refused
        source.dead = code in (404, 410)
        if not refused:
            source.notes.append(f"原网页下载失败：{error}")
    if not refused and is_shell(source.body, source.content_type):
        log(f"原网页要运行脚本才有正文，改用 Chrome 打开：{source.url}")
        if rendered := headless_fetch(source.url):
            source.body, source.plain = rendered, False
        return gone
    if refused or (source.body is not None and not is_pdf(source.body, source.content_type) and looks_blocked(source.body)):
        log(f"原网页拦截了脚本下载，改用 Chrome 打开：{source.url}")
        source.plain = False
        try:
            rendered = headless_fetch(source.url)
            if not rendered and window:
                log("  无窗口 Chrome 读不到正文，改用 agent-browser 的窗口")
                rendered = browser_fetch(source.url)
            source.body = rendered if rendered and not looks_blocked(rendered) else None
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            log(f"  浏览器打开失败：{error}")
            source.body = None
        if source.body is None:
            if window:
                source.notes.append("原网页在浏览器里也打不开正文；Zotero 里没有本地快照，需要手动补")
                gone = gone or refused  # 浏览器也被拒绝，archive.today 多半也只会存下错误页
            else:
                source.notes.append("无窗口 Chrome 读不到原网页的正文；加 --window 可以改用 agent-browser 的窗口，会打断正在用电脑的人，先问 Lia")
        else:
            source.content_type = "text/html"
    return gone


def reuse_snapshot(source: Source, candidates: list[str], qwen: Qwen, reason: str, statuses: tuple[str, ...],
                   unchecked: bool = True) -> bool:
    """逐个核对已有的快照，第一个结论在 statuses 里的就采用。暂时取不到的（常见 503）隔一会儿再试一次。
    都没有对上、又有取不到的，用其中最老的一份并注明待核对：Internet Archive 忙的时候存新的也核对不了。
    unchecked=False 时没核对过的不采用，只在提示里列出。"""
    queue, retried, unreachable = [(url, False) for url in candidates], False, []
    deadline = ia_queue.clock() + 90  # Internet Archive 忙的时候每份都要等到超时，不值得一直等
    while queue:
        existing, again = queue.pop(0)
        if ia_queue.clock() > deadline:
            unreachable.append(existing)
            continue
        if again and not retried:
            time.sleep(15)
            retried = True
        try:
            snapshot, snap_type = fetch(ia_raw(existing), tries=1, timeout=30)
        except OSError as error:
            if isinstance(error, urllib.error.HTTPError):  # 4xx：这份快照本身有问题，重试没用
                continue
            if again:
                unreachable.append(existing)
            else:
                queue.append((existing, True))
            continue
        verdict = verify(source.body, snapshot, snap_type or source.content_type, qwen)
        if verdict.status not in statuses:
            continue
        source.snapshot = snapshot
        source.ia, source.verdict = existing, Verdict(verdict.status, reason + verdict.reason)
        source.notes.append(f"沿用已有的快照：{existing}")
        if source.body is None or is_shell(source.body, source.content_type):
            source.body, source.content_type = snapshot, snap_type  # 手上的没有正文，标题也常不全
        return True
    if unreachable and not unchecked:
        source.notes.append(f"Internet Archive 有旧快照，但暂时取不到，没有核对，过一会儿打开看一下：{unreachable[0]}")
        return False
    if unreachable:
        source.ia, source.verdict = unreachable[0], Verdict("unchecked", "沿用已有的快照，但暂时取不到，没有核对正文")
        source.notes.append(f"过一会儿打开看一下有没有所引的内容，没有就加 --fresh 重跑：{source.ia}")
        return True
    return False


def verify_rendered(source: Source, qwen: Qwen) -> Verdict | None:
    """正文要运行脚本才有的网页，快照的源码只是空壳。用没登录的 Chrome 打开快照，再和原文核对；对不上返回空。"""
    log("  快照的源码没有正文，用 Chrome 打开快照再核对")
    try:
        with ia_queue.turn(source.ia):
            shown = public_page(re.sub(r"(/web/\d+)/", r"\1if_/", source.ia, count=1))
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        log(f"  快照打不开：{type(error).__name__}")
        return None
    verdict = verify(source.body, shown, "text/html", qwen) if shown else None
    return Verdict("ok", "用浏览器打开快照核对；" + verdict.reason) if verdict and verdict.status == "ok" else None


def spread(items: list[str], count: int) -> list[str]:
    """从头到尾均匀挑 count 个，头尾都在内。"""
    if len(items) <= count:
        return items
    return [items[round(i * (len(items) - 1) / (count - 1))] for i in range(count)]


def process_all(sources: list[Source], *options) -> None:
    """逐个存。停在人机验证时，把已经存好的快照记下来，重跑时接着用。"""
    try:
        for source in sources:
            process(source, *options)
    except CaptchaNeeded:
        for source in sources:
            if source.ia and source.submitted:
                keep_unfinished(source.url, source.ia, source.submitted)
        raise
    for source in sources:
        drop_unfinished(source.url)


def cited_day(source: Source) -> str:
    """引的是哪天的内容：--since、--date 指定的，没有就看网页上写的日期。"""
    if source.since or source.date or not source.body:
        return source.since or source.date
    guess_metadata(probe := replace(source, notes=[]), None)
    return probe.date


def process(source: Source, keys: dict | None, qwen: Qwen, skip_at: bool, fresh: bool = False,
            window: bool = False) -> None:
    gone = download_original(source, window)
    if not fresh and looks_gone(source.body):  # 要引用这张提示页本身时用 --fresh
        gone = source.dead = True
        source.body = None
        source.notes.append("原网页只剩「页面不存在」之类的提示，按已经失效处理；要存这张提示页就加 --fresh")
    if keys is None:  # --zotero-only 也跳过旧快照查询，包括推文。
        return

    ia_policy, at_policy, why = footnote_mod.policy_entry(source.url)
    why = f"：{why}" if why else ""
    ia_skip = ia_policy == "略"
    submit = ia_policy == "可"  # 存不了的网站只是不提交新的，以前存的仍可能有正文，都要找
    at_blocked = at_policy in ("否", "略")
    if not fresh:
        if submit and (stop := sites.stopped("ia", source.url)):
            submit = False
            source.notes.append(stop)
        if not at_blocked and (stop := sites.stopped("at", source.url)):
            at_blocked = True
            source.notes.append(stop)

    existing: list[str] = []
    if ia_skip:
        source.notes.append(f"Internet Archive 按名单跳过{why}")
    else:
        log(f"Internet Archive 查旧快照：{source.url}")
        try:
            failed: list[str] = []
            existing = tweet_snapshots(source.url, failed) if footnote_mod.TWEET_URL.match(source.url) else ia_existing(source.url, failed=failed)
            if failed:
                source.notes.append("Internet Archive 太忙，旧快照没查全，不能当成没有；不用等，先照别的提示做，过后重跑一次")
        except ExcludedFromWayback as error:
            source.notes.append(f"Internet Archive：{error}")
            ia_skip = True
    since = "" if fresh else cited_day(source)  # --fresh 本来就不沿用旧的
    early = [link for link in existing if too_early(link, since)]
    existing = [link for link in existing if link not in early]
    if not ia_skip and not submit:
        # 这些网站的旧快照有好有坏，从头到尾均匀挑几份核对；没核对过的不采用，留给 archive.today
        if fresh or not reuse_snapshot(source, spread(existing, 5), qwen, "沿用已有的快照；", ("ok", "uncertain"), unchecked=False):
            source.notes.append(f"Internet Archive 没有核对过能用的旧快照，不提交新的{why}")
    elif not ia_skip:
        # 越老的越接近发布时的样子。最老的几份常是验证页时，再试最新的一份；对得上就不存新的
        if fresh or not reuse_snapshot(source, list(dict.fromkeys(existing[:3] + existing[-1:])), qwen, "沿用已有的快照；", ("ok",)):
            if source.dead:
                source.notes.append("原网页已经不在了，Internet Archive 也没有对得上的旧快照，不提交新的")
                submit = False
            elif existing and not fresh:
                source.notes.append(f"已有的旧快照对不上现在的网页，改存新的；引用的是旧内容时请手动改用旧快照：最老 {existing[0]} 最新 {existing[-1]}")
            try:
                if not submit:
                    raise RuntimeError("没有提交")
                link, submitted = unfinished(source.url)
                if link:
                    log(f"接着用上次停在人机验证前存好的快照：{link}")
                else:
                    log(f"Internet Archive 存新快照：{source.url}")
                    submitted = time.time()
                source.ia = link or ia_save(source.url, keys, fresh)
                source.submitted = submitted
                if fresh and (old := minutes_old(source.ia, submitted)):
                    source.stale = f"Internet Archive 没有存新的，给的是 {old} 分钟前的快照。这期间网页改过就不能用，过几小时再加 --fresh 重跑"
                snapshot, snap_type = fetch_new_snapshot(source.ia)
                source.snapshot = snapshot
                source.verdict = verify(source.body, snapshot, snap_type or source.content_type, qwen)
                if source.verdict.status != "ok" and (first := first_capture(source.url, source.ia, submitted)):
                    log(f"  对不上，改看同一次存档里较早的一份：{first}")
                    with contextlib.suppress(OSError):
                        earlier, kind = fetch(ia_raw(first), tries=2, timeout=30)
                        verdict = verify(source.body, earlier, kind or source.content_type, qwen)
                        if verdict.status == "ok" or verdict.status == "uncertain" and source.verdict.status == "incomplete":
                            source.ia, source.verdict = first, verdict
                            snapshot, snap_type = earlier, kind
                            source.snapshot = snapshot
                if source.verdict.status != "ok" and source.body and not source.plain and not is_pdf(source.body, source.content_type):
                    source.verdict = verify_rendered(source, qwen) or source.verdict
                # 快照明明有长篇正文却对不上，多半是手上的原文不对，不能怪网站
                full = "正文覆盖" in source.verdict.reason and len(normalize(page_text(snapshot))) > 1000
                if source.verdict.status == "ok" or source.verdict.status == "incomplete" and not full:
                    sites.remember("ia", source.url, source.verdict.status == "ok", source.verdict.reason)
                if source.body is None and source.verdict.status == "ok":
                    source.body, source.content_type = snapshot, snap_type
            except SnapshotUnreachable as error:
                moved = comparable_url(re.sub(r"^https://web\.archive\.org/web/\d+/", "", source.ia)) != comparable_url(source.url)
                source.verdict = Verdict("incomplete", "存到了别的网址，又没法核对") if moved else Verdict("unchecked", str(error))
                if not moved:
                    source.notes.append(f"过一会儿打开看一下存全了没有：{source.ia}")
            except (SiteRefused, ExcludedFromWayback) as error:
                sites.remember("ia", source.url, False, str(error))
                source.verdict = Verdict("incomplete", str(error))
            except (RuntimeError, OSError) as error:
                source.verdict = Verdict("incomplete", str(error))
                if source.body is None and "resolve host" in str(error):
                    gone = source.dead = True  # 两边都找不到这个域名，archive.today 只找旧快照
            if source.verdict.status == "incomplete":
                if submit:
                    source.notes.append(f"Internet Archive 存档不可用：{source.verdict.reason}")
                source.ia, source.submitted = "", 0.0
                if not fresh:
                    reuse_snapshot(source, existing[:8], qwen, "沿用已有的快照；", ("ok", "uncertain"))

    needs_at = not source.ia or (source.verdict and source.verdict.status == "uncertain")
    if needs_at and not at_blocked and not skip_at:
        if gone:
            source.notes.append("原网页已经打不开，archive.today 只找旧快照，不存新的")
        try:
            log(f"archive.today：{source.url}")
            original = "" if gone or not source.body or is_pdf(source.body, source.content_type) else page_text(source.body)
            source.at = at_save(source.url, original, source.notes, fresh=fresh and not gone, existing_only=gone, lost=(lost := []), since=since)
            if lost and not source.ia:
                source.lost = f"archive.today 漏了 {lost[0]} 张图"
        except CaptchaNeeded:
            raise
        except ArchiveMismatch as error:
            source.mismatch = True
            source.notes.append(f"archive.today {error}")
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
            source.notes.append(f"archive.today 失败：{error}")
    if early and not (gone and not source.ia and not source.at  # 原网页没了，又没有别的，才用更早的
                      and reuse_snapshot(source, early[::-1][:3], qwen, f"快照早于 {since}，需要人工看一下；", ("ok", "uncertain"))):
        source.notes.append(f"Internet Archive 有早于 {since} 的旧快照，没有沿用；引用的是旧内容时请手动改用，最近的一份：{early[-1]}")
    if source.ia and source.snapshot[:5] != b"%PDF-":
        missing, seen = lost_images(source.ia, source.snapshot, new=source.ia not in existing + early, every="image" in source.uses) if source.snapshot else (0, 0)
        if missing:
            source.lost = f"Internet Archive 漏了图：查了 {seen} 张，缺 {missing} 张"
    if source.lost:
        source.notes.append(source.lost)
    if source.body and not source.plain and (missing := images.missing_in(source.body)):
        source.notes.append(f"本地副本也有 {missing} 张图没存下来，打开看一下")
    if not source.ia and not source.at:
        if at_blocked and not submit:
            source.notes.append(f"两种网络存档都不提交，只存进 Zotero；{(old := at_old_note(source.url))}")
            source.look = old != NO_OLD and not old.startswith(TWEET_UNKNOWN)
        else:
            source.notes.append("两种网络存档都没有成功；只存进 Zotero")


def channel_step(source: Source, page: Path, skip_at: bool) -> None:
    """存成了就从频道待发清单里移走；两样都没存成，或者漏了图，就列入。标明没有参考图片的，漏了图也算存成。"""
    policy = footnote_mod.archive_policy(source.url)
    if source.lost and uses.needs_images(source.uses):
        queue_for_channel(source, page)
    elif source.ia or source.at:
        channel_queue.drop(source.url)
    elif "略" not in policy and (not skip_at or policy[1] == "否"):  # --skip-at 时还没试过 archive.today，不算没存成
        queue_for_channel(source, page)


def saved_links(source: Source) -> str:
    """这次采用的存档链接，写法和脚注里的一样；batch.py --list 用它补脚注。"""
    links = {footnote_mod.IA: source.ia, **dict(zip((footnote_mod.AT, footnote_mod.AT_SHORT), source.at or ()))}
    return ", ".join(footnote_mod.archive_links([{"linkMode": "linked_url", "title": name, "url": url} for name, url in links.items()]))


def not_saved(source: Source, zotero_only: bool) -> str:
    """哪些没有存成；batch.py 会把这一行显示出来。名单上本来就不存网络存档的网站不算。"""
    lost = [] if source.body else ["Zotero 里没有正文"]
    if not zotero_only and not source.ia and not source.at and "可" in footnote_mod.archive_policy(source.url):
        lost.append("没有网络存档")
    if source.ia and source.stale:
        lost.append(source.stale)
    return "、".join(lost) + f"（{source.url}）" if lost else ""


def main() -> None:
    parser = argparse.ArgumentParser(description="存档一个脚注来源，存进 Zotero，并生成脚注。")
    parser.add_argument("url", help="来源的原网址")
    parser.add_argument("--page", type=Path, help="脚注要放入的页面，例如 docs/game/Steam.md；只有 --spare 可以不写")
    parser.add_argument("--spare", action="store_true", help="暂时不引用的审查资料：只存进 Zotero 的「备用」文件夹，不提交网络存档、不生成脚注；已经有的不存")
    parser.add_argument("--attach", action="append", default=[], metavar="URL", help="网页附件的网址（可重复）")
    parser.add_argument("--attach-title", action="append", default=[], metavar="标题", help="附件标题，按 --attach 的顺序")
    parser.add_argument("--title", default="", help="覆盖自动识别的标题")
    parser.add_argument("--author", default="", help="覆盖自动识别的作者")
    parser.add_argument("--site", default="", help="覆盖自动识别的网站名")
    parser.add_argument("--date", default="", help="覆盖自动识别的发布日期")
    parser.add_argument("--since", default="", metavar="日期", help="引的是这一天的内容，更早的快照不沿用（默认用 --date 或网页上的日期）")
    parser.add_argument("--uses", type=uses.parse, default=(), metavar="text,image", help=uses.HELP + "；在 Zotero 打上「参考……」标签")
    parser.add_argument("--zotero-folder", help="Zotero 文件夹（ggame_mac 之下），默认按页面路径")
    parser.add_argument("--skip-at", action="store_true", help="不使用 archive.today")
    parser.add_argument("--fresh", action="store_true", help="不沿用旧快照，直接存新的（检测结果、首页等会变的网页）")
    parser.add_argument("--wait", action="store_true", help="archive.today 停在人机验证时，先等 Lia 点完（最多 12 小时）再存，放在后台运行")
    parser.add_argument("--window", action="store_true", help="无窗口 Chrome 读不到正文时，改用 agent-browser 的窗口（会打断正在用电脑的人）")
    parser.add_argument("--no-qwen", action="store_true", help="这次不用本机 Qwen；eco 关着时本来就不用")
    parser.add_argument("--related", action="store_true", help="输出「相关链接」提示框里的一行，而不是脚注")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--zotero-only", action="store_true", help="只下载原文和附件存进 Zotero 并生成脚注，不查找或提交网络存档")
    mode.add_argument("--no-zotero", action="store_true", help="只存档和核对，不写 Zotero、不生成脚注（测试用）")
    mode.add_argument("--open-tab", action="store_true", help="要登录才能看的（锁推等）：从 Lia 平时的 Chrome 里已经打开的标签页取正文，只存进 Zotero")
    args = parser.parse_args()
    if not args.page and not args.spare:
        parser.error("要写 --page")
    if args.spare and (args.no_zotero or args.related):
        parser.error("--spare 不能和 --no-zotero、--related 一起用")
    if args.open_tab or args.spare:
        args.zotero_only = True  # 只有 Lia 看得到的内容和备用资料，不提交网络存档，也不列入频道
    if args.wait:
        box.wait()

    if not args.no_zotero:
        footnote_mod.open_zotero()  # 先确认能用，免得存完档才发现写不进去
    if args.spare and (place := spare.known(site_rules.cited_url(args.url))):
        print(f"备用：已经有了，没有再存：{place}")
        return
    keys = None if args.zotero_only else load_env("ia-s3.env")
    if keys is not None and not keys.get("IA_ACCESS_KEY"):
        sys.exit(f"archive.py: 缺少 Internet Archive 密钥（{SECRETS / 'ia-s3.env'}）。")
    qwen = Qwen({} if args.no_qwen else load_env("archive.env"))
    accessed = dt.date.today().isoformat()

    main_source = Source(site_rules.open_url(args.url), args.title, args.author, args.site or site_rules.find(args.url).default_site, args.date, args.since, uses=args.uses)
    attachments = [Source(site_rules.open_url(u), title) for u, title in zip(args.attach, args.attach_title + [""] * len(args.attach))]
    try:
        if args.open_tab:
            try:
                main_source.body, main_source.content_type = open_tab.read(args.url), "text/html"
            except open_tab.TabError as error:
                sys.exit(f"archive.py: {error}")
        try:
            process_all(attachments if args.open_tab else [main_source, *attachments], keys, qwen, args.skip_at, args.fresh, args.window)
        except CaptchaNeeded as error:
            print(f"archive.py: {error}", file=sys.stderr)
            sys.exit(3)
        guess_metadata(main_source, qwen)
        for source in attachments:
            source.author = source.author or main_source.author
            source.date = source.date or main_source.date
            source.site = source.site or main_source.site
            guess_metadata(source, None)
    finally:
        qwen.close()

    if args.spare and not main_source.body:
        sys.exit("archive.py: 没有读到正文，没有存进备用。")
    folder = spare.folder(args.page, args.zotero_folder) if args.spare else zot.page_folder(args.page, args.zotero_folder)
    if not args.no_zotero:
        with machine_lock("zotero"):
            footnote_mod.open_zotero()  # 前面可能排队很久，Zotero 中途关掉或崩溃了就再打开
            collection = zot.ensure_collection(folder)
            for source in [main_source, *attachments]:
                if not args.spare and spare.promote(source.cited, collection):
                    source.notes.append("这条原来在 Zotero 的「备用」里，已移到页面文件夹；本地快照是当时存的，核对一下所引的内容在不在里面")
                source.key = save_to_zotero(source, collection, accessed, fresh=args.fresh)
            main_source.uses = uses.mark(main_source.key, args.uses)
        if not args.related and not args.spare and (note := uses.reminder(main_source.uses)):
            main_source.notes.append(note)
        if not args.zotero_only:
            for source in [main_source, *attachments]:
                channel_step(source, args.page, args.skip_at)

    print(f"Zotero 文件夹：{folder}")
    for source in [main_source, *attachments]:
        print(f"\n- {source.title}\n  {source.url}\n  Zotero：{source.key}")
        print(f"  元数据：作者={source.author or '（无）'}；网站={source.site or '（无）'}；日期={source.date or '（无）'}")
        if not args.zotero_only:
            print(f"  Internet Archive：{source.ia or '（无）'}" + (f"（{source.verdict.reason}）" if source.verdict else ""))
        if source.at:
            print(f"  Archive Today：{source.at[0]}（短链 {source.at[1]}）")
        if not args.zotero_only:
            print(f"  这次存下：{saved_links(source) or '（无）'}")
        for note in source.notes:
            print(f"  注意：{note}")
        if missing := not_saved(source, args.zotero_only):
            print(f"没有存成：{missing}")
    if args.spare:
        print(f"\n备用：已存进 {folder}")
    elif not args.no_zotero:
        print("\n相关链接：" if args.related else "\n脚注：")
        print(footnote_mod.footnote(main_source.key, [s.key for s in attachments], args.page, args.related,
                                    zotero_only=args.zotero_only))
    if any(source.mismatch for source in [main_source, *attachments]):
        sys.exit("archive.py: archive.today 的快照和请求的网址对不上，见上面的「注意」。")


if __name__ == "__main__":
    main()
