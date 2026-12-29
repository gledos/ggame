# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "playwright>=1.55", "cryptography>=45"]
# ///
"""把一个脚注来源（以及它的附件）存档，存进 Zotero，并生成脚注。

用法：
    uv run scripts/archive/archive.py 原网址 --page docs/路径/页面.md [--attach 附件网址 --attach-title 附件标题 ...]

加 --zotero-only 时，只下载原文和附件、存进 Zotero 并生成脚注，不查找或提交网络存档。

默认流程（详见 .github/LIA-ARCHIVE.md）：
1. 下载原网页，先查 Internet Archive 已有的快照，从最老的查起，正文对得上就直接沿用，不再存新的（要存当天的样子时加 --fresh）。
   比较正文时拿不准的，交给本机常驻的 Qwen 服务判断。
2. 没有合用的旧快照，才用 Internet Archive 的 Save Page Now API 存档（密钥在 .secrets/ia-s3.env），存完同样核对。
3. 都不行时，在虚拟屏幕里提交到 archive.today（原网页已经 4xx 时不提交）。
   两样都没存成的，另存一份没登录的单页文件，列入 ggame Archive 频道的待发清单，由 telegram.py 发。
4. 在 Zotero 的 ggame_mac/<页面路径> 建条目，加本地快照和存档链接。
5. 打印脚注。

本机设置放在主文件夹的 .secrets/（不进 git；在工作树里运行时也读主文件夹的）：
    ia-s3.env    IA_ACCESS_KEY=…、IA_SECRET_KEY=…
    archive.env  QWEN_BASE、QWEN_MODEL、QWEN_KEY_FILE：本机常驻 Qwen 服务的地址、模型名和密钥文件（可选；
                 不设或服务没响应就不用 Qwen，拿不准的交给人看）
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import gzip
import hashlib
import http.client
import json
import os
import re
import socket
import sqlite3
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from html import unescape
from pathlib import Path

import lxml.html
import trafilatura

sys.path.insert(0, str(Path(__file__).resolve().parent))
import footnote as footnote_mod  # noqa: E402
import box  # noqa: E402
import channel_queue  # noqa: E402
from box import SCREEN, BoxTab  # noqa: E402
import sites  # noqa: E402
from metadata import clean_author, decode_html, fallback_title, guessed_from_domain, is_domain, is_site_itself, missing_fields, site_from_title, url_date
import zotero_local as zot  # noqa: E402
from chrome import ChromeError, HeadlessTab, cookie_hosts, headless_page, login_url, read_cookies  # noqa: E402
from machine_lock import browser_env, machine_lock  # noqa: E402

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
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0 Safari/537.36"
ARCHIVE_UA = "archive-client/1.0"  # Internet Archive 对假装浏览器的程序一律回 503，如实写就正常（2026-12-29 各测六次）
LOCAL = urllib.request.build_opener(urllib.request.ProxyHandler({}))
AB_SESSION = "ggame-archive"
AB_PROFILE = Path.home() / ".agent-browser" / "profiles" / "ggame-archive"
# agent-browser 启动时加载的扩展（从 Chrome 网上应用店下载后解压）：Zotero Connector，以及 SingleFile。
# SingleFile 的库也用来把网页存成单个 HTML 文件（图片、样式都内嵌），见 singlefile_snapshot()。
AB_EXTENSIONS = [Path.home() / ".agent-browser" / "extensions" / name for name in ("zotero-connector", "singlefile")]

# 存档里出现、原网页里没有的这些字样，说明存到的是验证页、登录页或错误页。
PROXY_HOSTS: set[str] = set()  # 直连不上的网站
BLOCK_MARKERS = (
    "环境异常", "完成验证", "请完成验证", "安全验证", "人机验证", "验证码", "请登录", "登录后查看", "扫码登录", "阅读权限", "没有权限",
    "captcha", "are you a robot", "verify you are human", "just a moment", "access denied",
    "正在进行安全检测",  # 36氪
    "安全风控策略", "request was rejected",  # 哔哩哔哩 412
    "请求存在异常", "当前网络存在风险", "当前笔记暂时无法浏览",  # 知乎、小红书
    "请稍候", "請稍候", "sign in to continue", "log in to continue", "enable javascript", "403 forbidden", "404 not found",
)


STARTED = time.monotonic()


def log(message: str) -> None:
    print(f"[{time.monotonic() - STARTED:.0f} 秒] {message}", file=sys.stderr, flush=True)  # 看得出时间花在哪一步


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


def notify(message: str) -> None:
    subprocess.run(["osascript", "-e", f'display notification "{message}" with title "ggame 存档"'], capture_output=True)


# ---------------------------------------------------------------- 下载


def ascii_url(url: str) -> str:
    """把网址里的中文等字符按 UTF-8 百分号编码（域名用 IDNA）；已经编码的部分不动。"""
    if url.isascii() and " " not in url:
        return url
    parts = urllib.parse.urlsplit(url)
    netloc = parts.netloc
    if not netloc.isascii():
        netloc = netloc.encode("idna").decode()
    safe = "%/:=&?~#+!$,;'@()*[]"
    path, query, fragment = (urllib.parse.quote(part, safe=safe) for part in (parts.path, parts.query, parts.fragment))
    return urllib.parse.urlunsplit((parts.scheme, netloc, path, query, fragment))


# Python 3.13 起默认多查几项证书格式，台湾有的网站（ETtoday）不合格；签发机构、域名和有效期照样检查
TLS = ssl.create_default_context()
TLS.verify_flags &= ~ssl.VERIFY_X509_STRICT


def straight(request: urllib.request.Request, timeout: float):
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=TLS)).open(request, timeout=timeout)


def open_direct_first(request: urllib.request.Request, timeout: float, retry: bool = True):
    """先直连，连不上再走代理（环境变量或系统设置里的）。代理常常断线，直连多半更快（2026-12-28）。

    retry=False 用于提交：连接已经建立时不换路重发，免得重复提交。
    """
    host = urllib.parse.urlsplit(request.full_url).hostname or ""
    proxied = bool(urllib.request.getproxies().get(request.type)) and not urllib.request.proxy_bypass(host)
    if not proxied:
        return straight(request, timeout)
    if host not in PROXY_HOSTS:
        copy = urllib.request.Request(request.full_url, request.data, dict(request.header_items()), method=request.get_method())
        try:
            return straight(copy, min(timeout, 45))
        except urllib.error.HTTPError:
            raise  # 已经连上了，是网站自己的回答
        except urllib.error.URLError as error:
            if not retry and isinstance(error.reason, TimeoutError):
                raise
            PROXY_HOSTS.add(host)  # 这次运行里，这个网站以后直接走代理
        except (TimeoutError, ConnectionError):
            if not retry:
                raise
            PROXY_HOSTS.add(host)
    return urllib.request.urlopen(request, timeout=timeout, context=TLS)


def fetch(url: str, headers: dict | None = None, tries: int = 3, timeout: int = 60) -> tuple[bytes, str]:
    """下载网址（先直连，不行再走代理），返回 (内容, Content-Type)。"""
    last = None
    url = ascii_url(url)
    for attempt in range(tries):
        host = urllib.parse.urlsplit(url).hostname or ""
        agent = ARCHIVE_UA if re.search(r"(^|\.)archive\.(org|today)$", host) else UA
        request = urllib.request.Request(url, headers={"User-Agent": agent, "Accept-Encoding": "gzip", **(headers or {})})
        try:
            with open_direct_first(request, timeout) as response:
                body = response.read()
                if response.headers.get("Content-Encoding") == "gzip" or body[:2] == b"\x1f\x8b":
                    body = gzip.decompress(body)
                return body, response.headers.get("Content-Type", "")
        except urllib.error.HTTPError as error:
            if error.code < 500 and error.code != 429:
                raise
            last = error
        except (OSError, http.client.HTTPException) as error:  # 后者是传到一半断了
            last = error
            if isinstance(getattr(error, "reason", None), (socket.gaierror, ssl.SSLCertVerificationError)):
                break  # 域名不存在、证书不对，再试也一样
        if attempt < tries - 1:
            time.sleep(5 * (attempt + 1))
    raise OSError(f"下载失败：{url}（{last}）")


GONE_TITLE = re.compile(r"\W*(?:(?:404|error|出错了?|抱歉|对不起|[您你]访问的|该|此)\W*)*(?:条目|页面|网页|文章|内容|帖子|主题|视频|page)?\s*"
                        r"(?:不存在|未找到|没有找到|已被删除|已删除|not found|404)\W*(?:\s*[-_|–—·].*)?", re.I)


def looks_gone(body: bytes | None) -> bool:
    """网站正常返回，标题却写着「条目不存在」「Page not found」：原来的内容已经不在了。"""
    title = re.search(r"<title[^>]*>([^<]*)</title>", decode_html(body), re.I) if body and body[:5] != b"%PDF-" else None
    return bool(title and GONE_TITLE.fullmatch(unescape(title[1]).strip()))


def is_shell(body: bytes | None, content_type: str) -> bool:
    """下载到的网页只有脚本，没有正文。"""
    return bool(body and "html" in content_type and b"<script" in body.lower() and not looks_blocked(body) and not looks_gone(body)
                and not youtube_video(decode_html(body)) and len(normalize(page_text(body))) < 50)


def looks_blocked(body: bytes) -> bool:
    """下载到的是验证页、登录页之类，而不是正文。"""
    html = decode_html(body)
    if re.search(r"<title[^>]*>[^<]*(?:你访问的页面不见了|Sina Visitor System|Weixin Official Accounts Platform)", html):  # 小红书、微博的验证页，脚本或页脚很长
        return True
    if "CF_APP_WAF" in html or "aliyun_waf" in html:  # 阿里云防火墙的验证页（虎嗅），全是脚本，没有提示文字
        return True
    text = (page_text(body) or html[:5000]).lower()
    return len(normalize(text)) < 2000 and any(m in text for m in BLOCK_MARKERS)


# ---------------------------------------------------------------- agent-browser 窗口


def launch_options() -> list[str]:
    """第一次启动 ggame-archive 窗口时用的参数：显示窗口，加载登录状态和扩展。"""
    AB_PROFILE.mkdir(parents=True, exist_ok=True)
    # 不用 agent-browser 的 --extension：它会加上 --disable-extensions-except，Lia 就不能在窗口里从商店安装别的扩展
    extensions = ",".join(str(path) for path in AB_EXTENSIONS if (path / "manifest.json").exists())
    return ["--headed", "--profile", str(AB_PROFILE), *(["--args", f"--load-extension={extensions}"] if extensions else [])]


SITE_CHALLENGE_WAIT = 180  # 来源网页自己的人机验证最多等多久（秒）


class BrowserTab:
    """ggame-archive 窗口里存档专用的一个标签页。

    窗口只有一个，「当前标签页」也只有一个：几个进程同时用，就会读到别人的网页。所以整个使用期间占着
    machine_lock，只在专用标签页里操作，不动别的标签页。新开、关闭、切换标签页都会把窗口抢到前台，
    所以这个标签页一直留着，每次在里面跳转，用完换成空白页；它被关掉了才重新开一个。
    """

    label = "ggame-archive-tab"

    def __enter__(self) -> BrowserTab:
        self._lock = machine_lock("browser")
        self._lock.__enter__()
        try:
            if not any(t.get("label") == self.label for t in self._tabs()):
                # 窗口已经开着时不再带启动参数：和原来的不同会重启浏览器，关掉 Lia 打开的网页
                options = None if self._running() else launch_options()
                self._command("tab", "new", "--label", self.label, "about:blank", options=options, timeout=120)
                if not any(t.get("label") == self.label for t in self._tabs()):
                    raise RuntimeError("agent-browser 没能打开新标签页")
            self.open("about:blank")  # 上次可能中途退出，别把留下的网页当成这次的
        except BaseException:
            self._lock.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *_exc) -> None:
        try:
            with contextlib.suppress(OSError, RuntimeError, subprocess.TimeoutExpired):
                self.open("about:blank")
        finally:
            self._lock.__exit__(None, None, None)

    def _command(self, *args: str, options: list[str] | None = None, stdin: str | None = None, timeout: int = 90):
        result = subprocess.run(["agent-browser", "--session", AB_SESSION, "--json", *(options or []), *args],
                                input=stdin, capture_output=True, text=True, timeout=timeout, env=browser_env())
        try:
            answer = json.loads(result.stdout)
        except ValueError:
            answer = {}
        if not answer.get("success"):
            raise RuntimeError(f"agent-browser {args[0]} 失败：{str(answer.get('error') or result.stderr or result.stdout)[:200]}")
        return answer.get("data") or {}

    @staticmethod
    def _running() -> bool:
        listed = subprocess.run(["agent-browser", "session", "list"], capture_output=True, text=True, timeout=30,
                                env=browser_env()).stdout
        return AB_SESSION in listed.split()

    def _tabs(self) -> list[dict]:
        if not self._running():  # 窗口没开时不要为了列标签页去启动它（那样会缺启动参数）
            return []
        return self._command("tab", "list").get("tabs") or []

    def _switch(self, tab: str) -> None:
        """切换到指定的标签页（编号或标签）；已经是当前标签页时什么都不做。"""
        current = next((t for t in self._command("tab", "list").get("tabs") or [] if t.get("active")), {})
        if tab not in (current.get("tabId"), current.get("label")):
            self._command("tab", tab)

    def command(self, *args: str, **kwargs):
        """在自己的标签页里执行；当前标签页被别人切走时才切回来。

        每次切换标签页都会把窗口抢到前台，所以已经在自己的标签页就不切换。
        """
        self._switch(self.label)
        return self._command(*args, **kwargs)

    def open(self, url: str) -> None:
        self.command("open", ascii_url(url), timeout=120)

    def url(self) -> str:
        return self.command("get", "url").get("url", "")

    def eval(self, js: str, timeout: int = 90):
        return self.command("eval", "--stdin", stdin=js, timeout=timeout).get("result")


SINGLEFILE_OPTIONS = {
    "removeHiddenElements": True, "removeUnusedStyles": True, "removeUnusedFonts": True, "compressHTML": True,
    "removeAlternativeFonts": True, "removeAlternativeMedias": True, "removeAlternativeImages": True,
    "groupDuplicateImages": True, "loadDeferredImages": True, "loadDeferredImagesMaxIdleTime": 1500,
    "blockScripts": True, "saveFavicon": True, "insertSingleFileComment": True, "insertMetaCSP": True,
}


def singlefile_snapshot(tab: BrowserTab | HeadlessTab, **options) -> bytes:
    """把标签页里的网页用 SingleFile 存成单个 HTML 文件；做不到时返回空。"""
    library = AB_EXTENSIONS[1] / "lib" / "single-file.js"
    if not library.exists():
        return b""
    script = (library.read_text(encoding="utf-8") + "\n;(async () => (await singlefile.getPageData("
              + json.dumps(SINGLEFILE_OPTIONS | options) + ")).content)()")
    try:
        content = tab.eval(script, timeout=300)
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        return b""
    return content.encode() if isinstance(content, str) and content.startswith("<!DOCTYPE") else b""


def headless_fetch(url: str) -> bytes:
    """用无窗口的 Chrome 打开网页，存成单个 HTML 文件。先不带账号，被拦才带上那个网站的登录；还是不行就返回空。"""
    url = login_url(url)
    for login in (False, True):
        try:
            cookies = read_cookies(cookie_hosts(url)) if login else []
            if login and not cookies:
                break
            with headless_page(cookies) as page:
                tab = HeadlessTab(page)
                tab.open(url)
                if tab.eval("!!window._cf_chl_opt"):
                    continue
                body = singlefile_snapshot(tab) or page.content().encode()
        except (OSError, RuntimeError, sqlite3.Error, subprocess.TimeoutExpired) as error:
            log(f"  无窗口 Chrome 打不开：{error if isinstance(error, ChromeError) else type(error).__name__}")
            continue
        if not looks_blocked(body) and len(normalize(page_text(body))) >= 50:
            return body
    return b""


def still_page(body: bytes) -> bytes:
    """去掉脚本，免得它跳去验证页或改掉正文；滚动到才加载的图片改成马上加载。"""
    body = re.sub(rb"(?is)<script\b.*?</script\s*>|<meta[^>]+http-equiv=[\"']?refresh[^>]*>", b"", body)

    def eager(match: re.Match) -> bytes:
        tag = re.sub(rb"(?i)\sloading=[\"']?lazy[\"']?", b"", match[0])
        if real := re.search(rb"(?i)\sdata-(?:src|original|lazy-src)=([\"'])(.+?)\1", tag):
            tag = re.sub(rb"(?i)\ssrc=([\"']).*?\1", b"", tag)
            tag = tag[:4] + b' src="' + real[2] + b'"' + tag[4:]
        return tag

    return re.sub(rb"(?i)<img\b[^>]*>", eager, body)


def public_page(url: str, body: bytes = b"", content_type: str = "") -> bytes:
    """用没登录的会话打开网页，存成单个 HTML 文件。给了 body 就显示它，不再向网站要网页，只另取图片和样式。"""
    with headless_page(embed=True) as page:
        if body:
            shown = still_page(body)
            page.route(lambda link: link.split("#")[0] == ascii_url(url).split("#")[0],
                       lambda route: route.fulfill(status=200, body=shown, headers={"Content-Type": content_type or "text/html"}))
        tab = HeadlessTab(page)
        tab.open(ascii_url(url))
        return singlefile_snapshot(tab, insertSingleFileComment=False)  # 注释里有存档时间和时区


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
    """两种网络存档都没存成的，列入频道待发清单。发不发由 Lia 看过再定。"""
    if source.dead and not source.body:
        return
    log(f"另存可以公开的单页文件：{source.url}")
    body, kind = public_copy(source)
    if not body and not channel_queue.site_name(source.url):
        source.notes.append(f"没有可以发到频道的单页文件：{kind}")
        return
    info = {"title": source.title, "author": source.author, "date": source.date, "key": source.key, "page": str(page.resolve())}
    channel_queue.add(source.url, info, body, kind if body else "")
    source.notes.append("已列入 ggame Archive 频道待发" + ("" if body else f"（没有单页文件：{kind}）")
                        + f"，先预览给 Lia 看：uv run scripts/archive/telegram.py '{source.url}' --dry-run")


def browser_fetch(url: str) -> bytes:
    """用 agent-browser 的窗口打开网页，存成单个 HTML 文件（给拦截脚本下载、或要登录才能看的网站用）。"""
    with BrowserTab() as tab:
        tab.open(url)
        time.sleep(4)
        start, told = time.time(), False
        while tab.eval("!!window._cf_chl_opt"):  # Cloudflare 验证页才有这个变量；标题随浏览器语言变，不能拿来认
            waited = time.time() - start
            if waited > SITE_CHALLENGE_WAIT:
                raise RuntimeError("网页停在人机验证，没有等到人来完成")
            if waited > 8 and not told:  # 有时几秒后自己放行，不用惊动人
                notify("请在 agent-browser 的窗口里完成网页的人机验证")
                log("  网页要求人机验证，等你在 agent-browser 的窗口里完成……")
                told = True
            time.sleep(3)
        snapshot = singlefile_snapshot(tab)
        if snapshot:
            return snapshot
        html = tab.eval("document.documentElement.outerHTML")
        return f"<!DOCTYPE html>\n{html}".encode() if html else b""


def is_pdf(body: bytes, content_type: str) -> bool:
    return body[:5] == b"%PDF-" or "pdf" in content_type


def bilibili_video(html: str) -> dict:
    """哔哩哔哩视频页的标题、简介、作者和发布日期；不是视频页就返回空字典。
    通用识别读到的是旁边的推荐视频和合集名，每次打开都不一样，不能用来核对。"""
    title = re.search(r"<title[^>]*>([^<]*)_哔哩哔哩_bilibili</title>", html)
    about = re.search(r'<meta[^>]*\bname="description"[^>]*\bcontent="([^"]*?), 视频播放量 .*?视频作者 (.*?), 作者简介', html, re.S)
    if not title or not about:
        return {}
    found = {"title": title[1], "about": about[1], "author": about[2], "date": ""}
    if stamp := re.search(r'"uploadDate":"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)[^"]*Z"', html):
        day = dt.datetime.fromisoformat(stamp[1]) + dt.timedelta(hours=8)  # 原来是 UTC
        found["date"] = day.date().isoformat()
    return {key: unescape(value).strip() for key, value in found.items()}


def youtube_video(html: str) -> dict:
    """YouTube 视频页的标题、频道和视频编号；不是视频页，或视频已经看不了，就返回空字典。"""
    video = re.search(r'<meta[^>]*\bproperty="og:url"[^>]*\bcontent="[^"]*[?&;]v=([\w-]{11})|<link rel="canonical" href="[^"]*[?&;]v=([\w-]{11})', html)
    title = re.search(r'<meta[^>]*\b(?:name="title"|property="og:title")[^>]*\bcontent="([^"]+)"', html)
    author = re.search(r'"(?:ownerChannelName|author)":"((?:[^"\\]|\\.)+)"', html)
    if not video or not title or not author:
        return {}
    return {"id": video[1] or video[2], "title": unescape(title[1]).strip(), "author": json.loads(f'"{author[1]}"').strip()}


def page_text(body: bytes) -> str:
    # 有的网页（中国政府网的页头）中途多写了 </html>，解析器读到那里就停，正文全丢；这两种结束标签本来就可以省略
    html = re.sub(r"(?i)</(?:html|body)\s*>", "", decode_html(body))
    return trafilatura.extract(html, include_comments=False, include_tables=True, favor_recall=True) or ""


# ---------------------------------------------------------------- Internet Archive


def ia_save(url: str, keys: dict) -> str:
    """用 SPN2 API 存档，返回存档地址。"""
    auth = {"Authorization": f"LOW {keys['IA_ACCESS_KEY']}:{keys['IA_SECRET_KEY']}", "Accept": "application/json"}
    data = urllib.parse.urlencode({"url": url, "capture_all": "1", "skip_first_archive": "1"}).encode()
    for attempt in range(3):
        try:
            request = urllib.request.Request("https://web.archive.org/save", data=data, headers=auth, method="POST")
            with open_direct_first(request, 60, retry=False) as response:
                job = json.load(response)
            break
        except OSError as error:
            if attempt == 2:
                raise RuntimeError(f"提交到 Internet Archive 失败：{error}") from error
            time.sleep(10)
    if not job.get("job_id"):
        raise RuntimeError(f"Internet Archive 拒绝了提交：{job.get('message') or job}")
    deadline = time.time() + 300  # 正常一两分钟；再等多半也存不成
    while time.time() < deadline:
        time.sleep(6)
        try:
            body, _ = fetch(f"https://web.archive.org/save/status/{job['job_id']}", auth, tries=2)
        except OSError:
            continue
        status = json.loads(body)
        if status.get("status") == "success":
            return f"https://web.archive.org/web/{status['timestamp']}/{ascii_url(status.get('original_url') or url)}"
        if status.get("status") == "error":
            reason = str(status.get("message") or status.get("status_ext"))
            busy = sites.BUSY.search(reason)
            raise (RuntimeError if busy else SiteRefused)(f"Internet Archive 存档出错：{reason}")
    raise RuntimeError("Internet Archive 存档超时（5 分钟）。")


def ia_existing(url: str) -> list[str]:
    """Internet Archive 里已有的快照，从旧到新。查询失败时当作没有。"""
    query = urllib.parse.urlencode({"url": url, "output": "json", "filter": "statuscode:200",
                                    "fl": "timestamp,original", "collapse": "digest"})
    try:
        body, _ = fetch(f"https://web.archive.org/cdx/search/cdx?{query}", tries=2, timeout=30)
        rows = json.loads(body or b"[]")[1:]
    except (OSError, ValueError) as error:
        if isinstance(error, urllib.error.HTTPError) and error.code == 403:  # 查询接口只给 403，原因写在快照页上
            try:
                fetch(f"https://web.archive.org/web/2/{url}", tries=1, timeout=30)
            except OSError as reason:
                if excluded(reason):
                    raise ExcludedFromWayback() from reason
        log(f"  旧快照没查成，当作没有：{error}")
        return []
    return [f"https://web.archive.org/web/{t}/{ascii_url(o)}" for t, o in rows]


# 2023年6月30日 起 Twitter 要求登录才能看推文，此后 Internet Archive 基本存不到推文正文。
TWEET_ARCHIVABLE_BEFORE = 1688083200  # 2023-06-30 00:00 UTC
TWEET_URL = re.compile(r"https?://(?:www\.|mobile\.)?(?:twitter|x)\.com/([^/?#]+)/status(?:es)?/(\d+)")


def tweet_time(tweet_id: int) -> int:
    """推文 ID（Snowflake）里的发布时间，Unix 秒。"""
    return ((tweet_id >> 22) + 1288834974657) // 1000


def tweet_snapshots(url: str) -> list[str]:
    """登录墙之前发布的推文：到 Internet Archive 找 twitter.com、x.com 等几种地址的已有快照。
    账号改过名时，旧用户名下的快照找不到，需要手动查。"""
    match = TWEET_URL.match(url)
    if not match or tweet_time(int(match.group(2))) >= TWEET_ARCHIVABLE_BEFORE:
        return []
    user, tweet = match.groups()
    found: list[str] = []
    for host in ("twitter.com", "mobile.twitter.com", "x.com"):
        found += [s for s in ia_existing(f"https://{host}/{user}/status/{tweet}") if s not in found]
    return found[:8]


class ExcludedFromWayback(RuntimeError):
    """网站要求 Wayback Machine 排除它：旧快照看不到，存了新的也打不开。"""

    def __init__(self) -> None:
        super().__init__("这个网站已被 Wayback Machine 排除，旧的看不到，新的也打不开")


def excluded(error: OSError) -> bool:
    if not isinstance(error, urllib.error.HTTPError) or error.code != 403:
        return False
    body = error.read()
    if body[:2] == b"\x1f\x8b":
        body = gzip.decompress(body)
    return b"excluded from the Wayback Machine" in body


class SiteRefused(RuntimeError):
    """网站不让 Internet Archive 抓，或者抓到的就是 403 之类的出错页，再试也一样。"""


class SnapshotUnreachable(RuntimeError):
    """快照存上了，只是现在打不开。"""


def fetch_new_snapshot(archive_url: str, waits: tuple[int, ...] = (5, 10, 20, 30, 30)) -> tuple[bytes, str]:
    """刚存好的快照常常要过一会儿才能取到；在那之前 Wayback 返回它自己的提示页，不要拿去核对。"""
    for wait in (*waits, 0):
        try:
            snapshot, snap_type = fetch(ia_raw(archive_url), tries=1)
            if b"<title>Wayback Machine</title>" not in snapshot[:3000]:
                return snapshot, snap_type
        except OSError as error:  # 忙的时候常返回 503，不等于没存上
            if excluded(error):
                raise ExcludedFromWayback() from error
            # 404 可能只是还没就绪；403、412 等是网站当时给 Internet Archive 的回答，已经存成这样了
            if isinstance(error, urllib.error.HTTPError) and 400 <= error.code < 500 and error.code not in (404, 408, 429):
                raise SiteRefused(f"存下的是出错页（HTTP {error.code}）") from error
            log(f"  {error}")
        if wait:
            log(f"  快照还没就绪，{wait} 秒后重取")
            time.sleep(wait)
    raise SnapshotUnreachable("已经存好，但暂时取不到，没有核对正文")


def ia_raw(archive_url: str) -> str:
    return re.sub(r"(/web/\d+)/", r"\1id_/", archive_url, count=1)


# ---------------------------------------------------------------- 核对


def normalize(text: str) -> str:
    """去掉空白和引号再比较：同一篇文章前后存的，弯引号和直引号常常不同。"""
    return re.sub(r"[\s\"'“”‘’「」『』]+", "", text).lower()


def coverage(original: str, snapshot: str) -> float:
    """原网页正文里的句段，有多少出现在存档里。"""
    snap = normalize(snapshot)
    pieces = [normalize(p) for p in re.split(r"[\n。！？!?]", original)]
    pieces = [p for p in pieces if len(p) >= 10]
    if not pieces:
        return 1.0 if normalize(original) in snap else 0.0
    return sum(p in snap for p in pieces) / len(pieces)


@dataclass
class Verdict:
    status: str  # ok / incomplete / uncertain / unchecked（存上了，暂时打不开）
    reason: str


class Qwen:
    """本机常驻的 Qwen 4 服务（OpenAI 兼容接口），只用来判断存档是否完整、补元数据。

    服务由维护者另外运行，这里绝不自己加载模型：再加载一份会挤爆内存。
    设置见 .secrets/archive.env：QWEN_BASE、QWEN_MODEL、QWEN_KEY_FILE（密钥文件路径，运行时读取，不打印）。
    """

    def __init__(self, settings: dict):
        self.base = settings.get("QWEN_BASE", "").rstrip("/")
        self.model = settings.get("QWEN_MODEL", "")
        self.key_file = Path(os.path.expanduser(settings.get("QWEN_KEY_FILE", ""))) if settings.get("QWEN_KEY_FILE") else None
        self._ready: bool | None = None

    def _headers(self) -> dict:
        headers = {"Content-Type": "application/json"}
        if self.key_file and self.key_file.exists():
            headers["Authorization"] = "Bearer " + self.key_file.read_text(encoding="utf-8").strip()
        return headers

    def available(self) -> bool:
        if self._ready is None:
            self._ready = False
            if self.base and self.model:
                try:
                    request = urllib.request.Request(self.base + "/models", headers=self._headers())
                    with LOCAL.open(request, timeout=10) as response:
                        self._ready = response.status == 200
                except OSError as error:
                    log(f"本地 Qwen 服务没有响应（{error}），这次不用 Qwen。")
        return self._ready

    def ask(self, system: str, user: str) -> dict:
        # system 固定放最前面、每次不变，让服务复用前缀缓存；只用一路并发。
        body = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0,
            "reasoning_effort": "none",
        }
        request = urllib.request.Request(self.base + "/chat/completions", data=json.dumps(body).encode(), headers=self._headers())
        with LOCAL.open(request, timeout=300) as response:
            content = json.load(response)["choices"][0]["message"]["content"] or ""
        content = re.sub(r"<think>.*?</think>", "", content, flags=re.S).strip()
        return json.loads(content[content.find("{"): content.rfind("}") + 1])

    def close(self) -> None:
        """服务常驻，不需要关闭。"""


def verify(original: bytes | None, snapshot: bytes, content_type: str, qwen: Qwen) -> Verdict:
    if is_pdf(snapshot, content_type) or (original and is_pdf(original, "")):
        if original is None:
            return Verdict("ok" if snapshot[:5] == b"%PDF-" else "incomplete", "PDF（原文件下载失败，只检查了存档是 PDF）")
        same = hashlib.sha256(original).digest() == hashlib.sha256(snapshot).digest()
        return Verdict("ok" if same else "incomplete", "PDF 与原文件" + ("完全一致" if same else "不一致"))

    video = bilibili_video(decode_html(original)) if original else {}
    if video and (saved := bilibili_video(decode_html(snapshot))):
        same = all(normalize(video[key]) == normalize(saved[key]) for key in ("title", "author"))
        return Verdict("ok" if same else "incomplete",
                       "视频页的标题和作者" + ("一致，简介也在；视频本身存不到" if same else "与现在的不一致"))

    if content_type.startswith(("image/", "video/", "audio/")):
        return Verdict("ok", "图片或影音文件，没有正文可以核对")
    if saved := youtube_video(decode_html(snapshot)):  # 页面文字很少，视频文件由 Internet Archive 在后台慢慢存
        now = youtube_video(decode_html(original)) if original else {}
        same = not now or now["id"] == saved["id"]
        return Verdict("ok" if same else "incomplete", f"YouTube 视频页，标题「{saved['title']}」、频道「{saved['author']}」都在；视频可能过几周才存好，"
                       f"查看：https://web.archive.org/web/2oe_/http://wayback-fakeurl.archive.org/yt/{saved['id']}" if same else "存成了别的 YouTube 视频")

    if looks_gone(snapshot) and not looks_gone(original):
        return Verdict("incomplete", "存档是「页面不存在」之类的提示页")
    snap_text = page_text(snapshot)
    orig_text = page_text(original) if original else ""
    lowered_snap, lowered_orig = snap_text.lower(), orig_text.lower()
    hits = [m for m in BLOCK_MARKERS if m in lowered_snap and m not in lowered_orig]
    if hits and len(normalize(snap_text)) < 2000:
        return Verdict("incomplete", f"存档像是验证页或错误页（出现「{hits[0]}」）")
    if len(normalize(snap_text)) < 50:
        return Verdict("incomplete", "存档几乎没有正文")
    if len(normalize(orig_text)) >= 50:  # 现在的网页只剩空壳时没法对照，不能拿它否定旧快照
        ratio = coverage(orig_text, snap_text)
        if ratio >= 0.85 and len(normalize(snap_text)) >= 150:  # 很短又一样的，可能两边都是验证页，交给 Qwen 看
            return Verdict("ok", f"正文覆盖 {ratio:.0%}")
        if ratio < 0.4:
            return Verdict("incomplete", f"正文覆盖只有 {ratio:.0%}")
        reason = f"正文覆盖 {ratio:.0%}"
    else:
        reason = "现在的网页读不到正文，无法对照"

    if qwen.available():
        try:
            answer = qwen.ask(
                "你负责检查网页存档是否完整。只回答 JSON：{\"complete\": true 或 false, \"reason\": \"一句中文理由\"}。"
                "存档是验证页、登录页、错误页，或缺少正文主体时，complete 为 false。导航、广告、评论缺失不算不完整。",
                f"【原网页正文】\n{orig_text[:6000] or '（下载失败）'}\n\n【存档正文】\n{snap_text[:6000]}",
            )
            return Verdict("ok" if answer.get("complete") else "incomplete", f"{reason}；Qwen：{answer.get('reason', '')}")
        except (OSError, ValueError, KeyError) as error:
            reason += f"；Qwen 判断失败（{error}）"
    return Verdict("uncertain", reason + "，需要人工看一下")


# ---------------------------------------------------------------- archive.today（Chrome）


class ArchiveMismatch(RuntimeError):
    """archive.today 给出的快照不是请求的网址。"""


def comparable_url(url: str) -> str:
    """比较两个网址是否指同一个网页：不管协议、www.、编码写法、结尾的斜杠和 # 后面的部分。"""
    parts = urllib.parse.urlsplit(ascii_url(url.strip()))
    host = (parts.hostname or "").removeprefix("www.")
    port = f":{parts.port}" if parts.port not in (None, 80, 443) else ""
    query = f"?{urllib.parse.unquote(parts.query)}" if parts.query else ""
    return host + port + urllib.parse.unquote(parts.path).rstrip("/") + query


def check_at_original(url: str, long_link: str, saved_from: list[str]) -> None:
    """快照的原网址（写在完整地址里，或快照页顶部「Saved from」「Redirected from」）要和请求的一致，否则报错。"""
    match = re.match(r"https?://archive\.[a-z]+/[\d.\-]+/(.+)", long_link)
    originals = [o for o in [match.group(1) if match else "", *saved_from] if o]
    if comparable_url(url) not in {comparable_url(o) for o in originals}:
        raise ArchiveMismatch(f"快照对不上：请求的是 {url}，得到的是 {originals[0] if originals else long_link}，没有采用")


AT_HOME = box.HOME
AT_SNAPSHOT = re.compile(r"https?://archive\.[a-z]+/(?:[A-Za-z0-9]{4,6}|\d{4}[\d.\-]+/.+)")


def at_page(html: str) -> dict:
    """从 archive.today 的网页里取短地址、完整地址、原网址、正文和已有存档的链接。"""
    if not html.strip():
        return {}
    tree = lxml.html.document_fromstring(html)
    title = " ".join(tree.xpath("string(//title)").split())
    value = lambda name: next(iter(tree.xpath(f'//*[@id="{name}"]/@value')), "")  # noqa: E731
    for node in tree.xpath("//script | //style"):
        node.drop_tree()
    content = next(iter(tree.xpath('//*[@id="CONTENT"]')), None)
    return {
        "title": title, "s": value("SHARE_SHORTLINK"), "l": value("SHARE_LONGLINK"),
        "from": [v for v in tree.xpath('//*[@id="HEADER"]//input/@value') if re.match("https?:", v)],
        "old": [h for h in tree.xpath("//a/@href") if re.fullmatch(r"https?://archive\.[a-z]+/[A-Za-z0-9]{4,6}", h)],
        "text": "\n".join(t.strip() for t in (content if content is not None else tree).itertext() if isinstance(t, str) and t.strip()),
    }


def check_at_content(original: str, saved: str) -> str:
    """archive.today 存下的是验证页、出错页就报错；和原网页差得多，返回一句提醒。"""
    lowered = saved.lower()
    hits = [m for m in BLOCK_MARKERS if m in lowered and m not in original.lower()]
    if hits and len(normalize(saved)) < 2000:
        raise RuntimeError(f"存下的像是验证页或错误页（出现「{hits[0]}」），没有采用")
    if len(normalize(saved)) < 50:
        return "archive.today 的快照几乎没有文字，打开看一下存全了没有"
    if original and (ratio := coverage(original, saved)) < 0.4:
        return f"archive.today 的快照只对上原网页正文的 {ratio:.0%}，打开看一下存全了没有"
    return ""


class CaptchaNeeded(RuntimeError):
    """要 Lia 做人机验证。不弹通知，由会话在对话里告诉 Lia；这一条先不写脚注，免得漏掉 archive.today。"""

    def __str__(self) -> str:
        return (f"archive.today 要人机验证，这一条还没有存完。请在对话里告诉 Lia 打开 {SCREEN} 点一次，"
                "同时在后台用原来的命令加 --wait 重跑，通过后会自动接着存")


def at_mementos(url: str) -> list[str]:
    """archive.today 已有的快照，从旧到新。用它的 TimeMap 查，不开浏览器，也不用人机验证。"""
    try:
        body, _ = fetch(f"https://archive.today/timemap/{url}", tries=2, timeout=25)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return []
        raise
    return [re.sub(r"^http:", "https:", link) for link in
            re.findall(r'<([^>]+)>;\s*rel="[^"]*\bmemento\b[^"]*"', body.decode("utf-8", "replace"))]


def at_refused(progress: str, url: str) -> int:
    """进度页（/wip/）列着每个请求的状态码。原网址最后一次得到 401、403、412、451 之类时返回状态码，否则返回 0。"""
    text = re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", progress)))
    codes = [int(m[1]) for m in re.finditer(r"\b([1-5]\d\d) \S+/\S+ \d+ GET (\S+)", text) if comparable_url(m[2]) == comparable_url(url)]
    return codes[-1] if codes and 400 <= codes[-1] < 500 and codes[-1] not in (404, 408, 410, 429) else 0


AT_REFUSED_WAIT = 90  # 有的验证页过一会儿自己放行，被拒绝后再等这么久（秒）


def at_wait(tab: BoxTab, deadline: float, url: str = "") -> tuple[str, dict, bool]:
    """等到出现存档页，返回 (网址, 网页内容, 是不是新存的)。没有存档页时内容是空的。
    原网址一直拒绝 archive.today 时抛出 SiteRefused，不用等到超时。"""
    made, polls, refused_at = False, 0, 0.0
    last, steady, misread = None, 0, 0
    while time.time() < deadline:
        time.sleep(1)
        now = loading, current, title = tab.state()
        steady = steady + 1 if now == last else 0
        last = now
        if "/wip/" in current:
            made = True
            polls += 1
            if url and polls % 15 == 0:
                code = at_refused(tab.html(), url)
                refused_at = (refused_at or time.time()) if code else 0.0
                if code and time.time() - refused_at >= AT_REFUSED_WAIT:
                    raise SiteRefused(f"原网站拒绝了 archive.today（HTTP {code}）")
            continue
        if loading or current == "about:blank" or not steady:
            continue
        if box.is_captcha(current, title):
            tab.keep()
            raise CaptchaNeeded()
        if not AT_SNAPSHOT.fullmatch(current):
            if steady < 8:  # 可能还要跳转
                continue
            return current, at_page(tab.html()) if "/submit" in current else {}, made
        page = at_page(tab.html())
        # 刚跳转时可能读到上一页，所以网页里写的地址要和标签页的网址一致
        # 日期有 2023.09.22-061933 和 20230922061933 两种写法
        path = lambda u: re.sub(r"^/[\d.\-]{14,}(?=/)", lambda m: re.sub(r"[.\-]", "", m[0]),  # noqa: E731
                                urllib.parse.unquote(urllib.parse.urlsplit(u).path).rstrip("/"))
        if path(current) in {path(page.get("s", "")), path(page.get("l", "").partition("?")[0])}:
            return current, page, made
        misread += 1
        if misread >= 4:
            raise RuntimeError(f"读到的网页和标签页的网址对不上：{current}")
    raise RuntimeError("archive.today 存档超时（15 分钟）。")


def at_old_note(url: str) -> str:
    try:
        old = at_mementos(url)
    except OSError as error:
        return f"archive.today 的旧快照暂时查不到（{error}）"
    return f"archive.today 有旧快照，没有核对，能用就引用：{old[-1]}" if old else "archive.today 没有旧快照"


# 随机拦 archive.today 的网站：同一网址重存几次多半能成。微信约有一半存成验证页（2026-12-29）
AT_FLAKY, AT_TRIES = re.compile(r"https?://mp\.weixin\.qq\.com/"), 3


def judge_at(original: str, page: dict) -> tuple[str, RuntimeError | None]:
    """(提醒, 不能采用的原因)。验证页看标题就知道。"""
    try:
        if page.get("title") == "Weixin Official Accounts Platform":
            raise RuntimeError("存下的是微信的验证页，没有采用")
        return check_at_content(original, page["text"]), None
    except RuntimeError as error:
        return str(error), error


def at_save(url: str, original: str = "", notes: list[str] | None = None, fresh: bool = False,
            existing_only: bool = False) -> tuple[str, str]:
    """在虚拟屏幕里提交到 archive.today，返回 (完整地址, 短地址)。original 是原网页正文，用来核对。

    已有旧快照时：和 original 对得上就用旧的；对不上，或 fresh，就存新的（等于点提示里的「again」）。
    existing_only 只找旧快照，不提交，用于原网页已经打不开时。
    """
    notes = [] if notes is None else notes
    quoted = urllib.parse.quote(url, safe="")
    fix = lambda u: re.sub(r"^https?://archive\.[a-z]+/", "https://archive.today/", u)  # noqa: E731
    if existing_only and not at_mementos(url):
        raise RuntimeError("没有找到旧快照")
    with BoxTab() as tab:
        deadline = time.time() + 900  # 重存也算在里面
        tab.open(f"{AT_HOME}newest/{url}" if existing_only else f"{AT_HOME}submit/?url={quoted}")
        try:
            current, page, made = at_wait(tab, deadline, url)
        except SiteRefused as error:
            sites.remember("at", url, False, str(error))
            raise
        if not page.get("s") and page.get("old") and not existing_only:
            tab.open(page["old"][0])  # 列出了已有的存档：打开最新的那份
            current, page, _ = at_wait(tab, deadline)
        if not page.get("s") or not page.get("l"):
            raise RuntimeError("没有找到旧快照" if existing_only else f"没有得到存档页，停在 {current}")
        check_at_original(url, page["l"], page["from"])
        reminder, broken = judge_at(original, page)
        saves, spare = int(made), None
        while not existing_only and (not made and (fresh or reminder) or broken and saves < AT_TRIES and AT_FLAKY.match(url)):
            old = fix(page["l"])
            log(f"archive.today 的{f'第 {saves} 份存成了验证页，重存' if made else '旧快照按要求不用，存新的' if fresh else '旧快照对不上，存新的'}")
            if not made and not broken:
                spare = None if fresh else page
                notes.append(f"archive.today 另有旧快照，引用旧内容时请改用：{old}")
            tab.open(f"{AT_HOME}submit/?url={quoted}&anyway=1")
            _, page, _ = at_wait(tab, deadline)
            if spare and (not page.get("s") or not page.get("l")):
                break
            if not page.get("s") or not page.get("l") or fix(page["l"]) == old:
                raise RuntimeError("没有存成新快照")
            check_at_original(url, page["l"], page["from"])
            made, saves = True, saves + 1
            reminder, broken = judge_at(original, page)
        full = "只对上原网页" in reminder and len(normalize(page["text"])) > 1000  # 多半是手上的原文不对
        if made and original and not full:  # 没有原文对照时，正文里提到「验证码」也会误判，不算数
            sites.remember("at", url, not reminder, reminder)
        if spare and (broken or not page.get("s") or not page.get("l")):
            notes.append("archive.today 新存的不能用，沿用那份旧快照；它和现在的网页对不上，请打开看有没有所引的内容")
            return fix(spare["l"]), fix(spare["s"])
        if broken:
            raise broken
        if reminder:
            notes.append(reminder)
        if not made and not original:
            day = re.search(r"/(\d{4}\.\d\d\.\d\d)-", page["l"])
            notes.append(f"沿用 archive.today {day[1] if day else ''} 的旧快照，没有原文可以核对，请打开看一下")
        elif not original:
            notes.append("archive.today 存了新的，没有原文可以核对，请打开看一下")
        return fix(page["l"]), fix(page["s"])


# ---------------------------------------------------------------- 元数据与 Zotero


@dataclass
class Source:
    url: str
    title: str = ""
    author: str = ""
    site: str = ""
    date: str = ""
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


def site_metadata(source: Source, html: str) -> None:
    """常见网站的专门规则，优先于通用识别。"""
    host = urllib.parse.urlsplit(source.url).hostname or ""
    if host == "bilibili.com" or host.endswith(".bilibili.com"):
        if video := bilibili_video(html):
            source.title = source.title or video["title"]
            source.author = source.author or video["author"]
            source.site = source.site or "哔哩哔哩"
            source.date = source.date or video["date"]
    if host == "greatfire.org" or host.endswith(".greatfire.org"):
        # 检测页会不断更新，日期用最近一次检测的，不用「从某天起受干扰」的那个
        source.site = source.site or "GreatFire"
        tested = re.search(r"last test(?:ed)?(?: on)? (\d{4}-\d\d-\d\d)", html)
        source.date = source.date or (tested[1] if tested else "")
    if tweet := TWEET_URL.match(source.url):
        # 发布时间写在推文编号里；通用识别会读到注册日期之类
        sent = dt.datetime.fromtimestamp(tweet_time(int(tweet[2])), dt.timezone(dt.timedelta(hours=8)))
        source.date = source.date or sent.date().isoformat()
        source.site = source.site or ("Twitter" if footnote_mod.old_tweet(source.url) else "X")
        head = re.search(r"<title[^>]*>\s*(?:\(\d+\) )?(.+?) (?:on|在) (?:Twitter|X)(?:\s*[:：]\s*[\"“](.+?)[\"”]\s*(?:/ (?:Twitter|X))?\s*)?</title>", unescape(html), re.S)
        if head:
            source.author = source.author or head[1].strip()
            text = re.sub(r"\s*https?://t\.co/\S+", "", head[2] or "").strip()
            source.title = source.title or re.sub(r"\s+", " ", text if len(text) <= 60 else text[:60] + "……")
    if message := re.search(r"^https?://t\.me/s/([^/?#]+)/(\d+)", source.url):
        # 频道页一次列出许多条消息，日期用网址里那一条的
        sent = re.search(rf'href="https://t\.me/{re.escape(message[1])}/{message[2]}"[^>]*>\s*<time datetime="([^"]+)"', html, re.I)
        if sent and not source.date:
            beijing = dt.datetime.fromisoformat(sent[1]).astimezone(dt.timezone(dt.timedelta(hours=8)))
            source.date = beijing.date().isoformat()
    if re.search(r'\bid="?authorposton\d', html) and re.search(r"/thread-\d+-1-|[?&]tid=\d+(?!.*[?&]page=(?!1(?:&|$)))", source.url):
        # Discuz 论坛：第一页第一层是楼主。识别库会把「发表于」当成作者
        # 浏览器存下的网页会省掉属性的引号
        poster = re.search(r'class="?authi"?>\s*<a\b[^>]*>([^<]+)</a>', html)
        posted = re.search(r'\bid="?authorposton\d+"?[^>]*>(?:\s|&nbsp;|<[^>]*>|发表于|發表於)*?(?:<span title="|(?=\d))(\d{4})-(\d\d?)-(\d\d?)', html)
        source.author = source.author or (unescape(poster[1]).strip() if poster else "")
        source.date = source.date or (f"{posted[1]}-{int(posted[2]):02}-{int(posted[3]):02}" if posted else "")
    if host == "mp.weixin.qq.com":
        nickname = re.search(r'var nickname = htmlDecode\("([^"]*)"\)', html)
        created = re.search(r'var ct = "(\d{9,11})"', html)
        title = re.search(r'<meta property="og:title" content="([^"]*)"', html)
        source.author = source.author or (nickname.group(1) if nickname else "")
        source.site = source.site or "微信公众号"
        if created and not source.date:
            stamp = dt.datetime.fromtimestamp(int(created.group(1)), dt.timezone(dt.timedelta(hours=8)))
            source.date = stamp.date().isoformat()
        source.title = source.title or (title.group(1) if title else "")


def date_in_page(date: str, url: str, html: str) -> bool:
    """网页或网址里确实写着这个日期。识别库找不到日期时会猜一个（例如 2018-01-01），不能直接用。"""
    try:
        day = dt.date.fromisoformat(date[:10])
    except ValueError:
        return False
    y, m, d = day.year, day.month, day.day
    # 指向别的网页的链接，网址里的日期是那一页的
    html = re.sub(r"""(<a\b[^>]*?\bhref=)("[^"]*"|'[^']*'|[^\s>"']+)""", lambda m: m[0] if comparable_url(m[2].strip("\"'")) == comparable_url(url) else m[1], html, flags=re.I | re.S)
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
        html = decode_html(source.body)
        site_metadata(source, html)
        given_author = source.author
        known_date = source.date  # 手动指定的，或网站专门规则读到的，不用再核对
        domain = ""  # 只读到域名时先留着，找不到网站名再用
        meta = trafilatura.extract_metadata(html)
        if meta:
            source.title = source.title or (meta.title or "")
            source.author = source.author or clean_author(meta.author or "")
            found = meta.sitename or ""
            if "Comsenz" in found:
                found = ""  # 论坛程序的版权行
            if is_domain(found, source.url) or guessed_from_domain(found, source.url, html):
                domain, found = found, site_from_title(html, source.title)
            source.site = source.site or found
            source.date = source.date or url_date(source.url)
            if not source.date and meta.date and date_in_page(meta.date, source.url, html):
                source.date = meta.date
        if qwen and not (source.author and source.site and source.date) and qwen.available():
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


def zotero_folder(page: Path, override: str | None) -> str:
    if override:
        return "ggame_mac/" + override.strip("/")
    relative = page.resolve().relative_to((ROOT / "docs").resolve())
    return "/".join(["ggame_mac", *relative.parent.parts, relative.stem])


def save_to_zotero(source: Source, collection: str, accessed: str, publisher_default: str = "") -> str:
    existing = zot.find_item(collection, source.url)
    pdf = bool(source.body and is_pdf(source.body, source.content_type))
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
            changes = missing_fields(existing, fields)
            if changes:
                zot.update_metadata(existing, changes)
                source.notes.append("已补齐 Zotero 字段 " + "、".join(changes))
    else:
        fields.update(itemType="document" if pdf else "webpage", url=source.url,
                      accessDate=accessed, collections=[collection], tags=[{"tag": "ggame"}])
        fields["publisher" if pdf else "websiteTitle"] = source.site or publisher_default
        key = zot.create_item(fields)
    if source.ia:
        zot.add_link(key, zot.IA, source.ia)
    if source.at:
        zot.add_link(key, zot.AT, source.at[0])
        zot.add_link(key, zot.AT_SHORT, source.at[1])
    if source.body and not zot.has_file(key):
        suffix = ".pdf" if pdf else ".html"
        name = re.sub(r'[\\/:*?"<>|\s]+', "_", source.title)[:80] or "snapshot"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / f"{name}{suffix}"
            path.write_bytes(source.body)
            zot.attach_file(key, path)
    return key


# ---------------------------------------------------------------- 主流程


def download_original(source: Source, window: bool = False) -> bool:
    """下载原文供本地快照和元数据使用，返回原网页是否已失效。"""
    gone = refused = False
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
    while queue:
        existing, again = queue.pop(0)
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
        source.ia, source.verdict = existing, Verdict(verdict.status, reason + verdict.reason)
        source.notes.append(f"沿用已有的快照：{existing}")
        if source.body is None:
            source.body, source.content_type = snapshot, snap_type
        return True
    if unreachable and not unchecked:
        source.notes.append(f"Internet Archive 有旧快照，但暂时取不到，没有核对，过一会儿打开看一下：{unreachable[0]}")
        return False
    if unreachable:
        source.ia, source.verdict = unreachable[0], Verdict("unchecked", "沿用已有的快照，但暂时取不到，没有核对正文")
        source.notes.append(f"过一会儿打开看一下有没有所引的内容，没有就加 --fresh 重跑：{source.ia}")
        return True
    return False


def spread(items: list[str], count: int) -> list[str]:
    """从头到尾均匀挑 count 个，头尾都在内。"""
    if len(items) <= count:
        return items
    return [items[round(i * (len(items) - 1) / (count - 1))] for i in range(count)]


def readable_url(url: str) -> str:
    """酷安动态的网页版只写着「请用酷安手机APP扫码查看详情」，换成能看到正文的 Coolapk1s；其它网址不变。"""
    return re.sub(r"^https?://(?:www\.)?coolapk(?:1s)?\.com/feed/(\d+).*", r"https://www.coolapk1s.com/feed/\1", url)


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
            existing = tweet_snapshots(source.url) or ia_existing(source.url)
        except ExcludedFromWayback as error:
            source.notes.append(f"Internet Archive：{error}")
            ia_skip = True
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
                log(f"Internet Archive 存新快照：{source.url}")
                source.ia = ia_save(source.url, keys)
                snapshot, snap_type = fetch_new_snapshot(source.ia)
                source.verdict = verify(source.body, snapshot, snap_type or source.content_type, qwen)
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
                source.ia = ""
                reuse_snapshot(source, existing[:8], qwen, "沿用已有的快照；", ("ok", "uncertain"))

    needs_at = not source.ia or (source.verdict and source.verdict.status == "uncertain")
    if needs_at and not at_blocked and not skip_at:
        if gone:
            source.notes.append("原网页已经打不开，archive.today 只找旧快照，不存新的")
        try:
            log(f"archive.today：{source.url}")
            original = "" if gone or not source.body or is_pdf(source.body, source.content_type) else page_text(source.body)
            source.at = at_save(source.url, original, source.notes, fresh=fresh and not gone, existing_only=gone)
        except CaptchaNeeded:
            raise
        except ArchiveMismatch as error:
            source.mismatch = True
            source.notes.append(f"archive.today {error}")
        except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
            source.notes.append(f"archive.today 失败：{error}")
    if not source.ia and not source.at:
        if at_blocked and not submit:
            source.notes.append(f"两种网络存档都不提交，只存进 Zotero；{at_old_note(source.url)}")
        else:
            source.notes.append("两种网络存档都没有成功；只存进 Zotero")


def channel_step(source: Source, page: Path, skip_at: bool) -> None:
    """存成了就从频道待发清单里移走；两样都没存成就列入。"""
    policy = footnote_mod.archive_policy(source.url)
    if source.ia or source.at:
        channel_queue.drop(source.url)
    elif "略" not in policy and (not skip_at or policy[1] == "否"):  # --skip-at 时还没试过 archive.today，不算没存成
        queue_for_channel(source, page)


def main() -> None:
    parser = argparse.ArgumentParser(description="存档一个脚注来源，存进 Zotero，并生成脚注。")
    parser.add_argument("url", help="来源的原网址")
    parser.add_argument("--page", type=Path, required=True, help="脚注要放入的页面，例如 docs/game/Steam.md")
    parser.add_argument("--attach", action="append", default=[], metavar="URL", help="网页附件的网址（可重复）")
    parser.add_argument("--attach-title", action="append", default=[], metavar="标题", help="附件标题，按 --attach 的顺序")
    parser.add_argument("--title", default="", help="覆盖自动识别的标题")
    parser.add_argument("--author", default="", help="覆盖自动识别的作者")
    parser.add_argument("--site", default="", help="覆盖自动识别的网站名")
    parser.add_argument("--date", default="", help="覆盖自动识别的发布日期")
    parser.add_argument("--zotero-folder", help="Zotero 文件夹（ggame_mac 之下），默认按页面路径")
    parser.add_argument("--skip-at", action="store_true", help="不使用 archive.today")
    parser.add_argument("--fresh", action="store_true", help="不沿用旧快照，直接存新的（检测结果、首页等会变的网页）")
    parser.add_argument("--wait", action="store_true", help="先等 Lia 通过 archive.today 的人机验证（最多 12 小时）再存，放在后台运行")
    parser.add_argument("--window", action="store_true", help="无窗口 Chrome 读不到正文时，改用 agent-browser 的窗口（会打断正在用电脑的人）")
    parser.add_argument("--no-qwen", action="store_true", help="不使用本地 Qwen")
    parser.add_argument("--related", action="store_true", help="输出「相关链接」提示框里的一行，而不是脚注")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--zotero-only", action="store_true", help="只下载原文和附件存进 Zotero 并生成脚注，不查找或提交网络存档")
    mode.add_argument("--no-zotero", action="store_true", help="只存档和核对，不写 Zotero、不生成脚注（测试用）")
    args = parser.parse_args()
    if args.wait:
        box.wait()

    if not args.no_zotero:
        footnote_mod.open_zotero()  # 先确认能用，免得存完档才发现写不进去
    keys = None if args.zotero_only else load_env("ia-s3.env")
    if keys is not None and not keys.get("IA_ACCESS_KEY"):
        sys.exit(f"archive.py: 缺少 Internet Archive 密钥（{SECRETS / 'ia-s3.env'}）。")
    qwen = Qwen({} if args.no_qwen else load_env("archive.env"))
    accessed = dt.date.today().isoformat()

    main_source = Source(readable_url(args.url), args.title, args.author, args.site or ("酷安" if "coolapk1s.com/feed/" in readable_url(args.url) else ""), args.date)
    attachments = [Source(readable_url(u), title) for u, title in zip(args.attach, args.attach_title + [""] * len(args.attach))]
    try:
        for source in [main_source, *attachments]:
            try:
                process(source, keys, qwen, args.skip_at, args.fresh, args.window)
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

    folder = zotero_folder(args.page, args.zotero_folder)
    if not args.no_zotero:
        with machine_lock("zotero"):
            collection = zot.ensure_collection(folder)
            for source in [main_source, *attachments]:
                source.key = save_to_zotero(source, collection, accessed)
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
        for note in source.notes:
            print(f"  注意：{note}")
    if not args.no_zotero:
        print("\n相关链接：" if args.related else "\n脚注：")
        print(footnote_mod.footnote(main_source.key, [s.key for s in attachments], args.page, args.related,
                                    zotero_only=args.zotero_only))
    if any(source.mismatch for source in [main_source, *attachments]):
        sys.exit("archive.py: archive.today 的快照和请求的网址对不上，见上面的「注意」。")


if __name__ == "__main__":
    main()
