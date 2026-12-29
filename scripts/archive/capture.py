"""用 Chrome 打开网页，存成单个 HTML 文件：无窗口的、没登录的，和要人操作的 agent-browser 窗口。"""

from __future__ import annotations

import contextlib
import json
import re
import sqlite3
import subprocess
import time
from pathlib import Path

from chrome import ChromeError, HeadlessTab, cookie_hosts, headless_page, read_cookies
from download import ascii_url, log
import images
from judge import looks_blocked, normalize, page_text
from machine_lock import browser_env, machine_lock
import site_rules

AB_SESSION = "ggame-archive"
AB_PROFILE = Path.home() / ".agent-browser" / "profiles" / "ggame-archive"
# agent-browser 启动时加载的扩展（从 Chrome 网上应用店下载后解压）：Zotero Connector，以及 SingleFile。
# SingleFile 的库也用来把网页存成单个 HTML 文件（图片、样式都内嵌），见 singlefile_snapshot()。
AB_EXTENSIONS = [Path.home() / ".agent-browser" / "extensions" / name for name in ("zotero-connector", "singlefile")]
SITE_CHALLENGE_WAIT = 180  # 来源网页自己的人机验证最多等多久（秒）
SINGLEFILE_OPTIONS = {
    "removeHiddenElements": True, "removeUnusedStyles": True, "removeUnusedFonts": True, "compressHTML": True,
    "removeAlternativeFonts": True, "removeAlternativeMedias": True, "removeAlternativeImages": True,
    "groupDuplicateImages": True, "loadDeferredImages": True, "loadDeferredImagesMaxIdleTime": 1500,
    "blockScripts": True, "saveFavicon": True, "insertSingleFileComment": True, "insertMetaCSP": True,
}


def notify(message: str) -> None:
    subprocess.run(["osascript", "-e", f'display notification "{message}" with title "ggame 存档"'], capture_output=True)


def launch_options() -> list[str]:
    """第一次启动 ggame-archive 窗口时用的参数：显示窗口，加载登录状态和扩展。"""
    AB_PROFILE.mkdir(parents=True, exist_ok=True)
    # 不用 agent-browser 的 --extension：它会加上 --disable-extensions-except，Lia 就不能在窗口里从商店安装别的扩展
    extensions = ",".join(str(path) for path in AB_EXTENSIONS if (path / "manifest.json").exists())
    return ["--headed", "--profile", str(AB_PROFILE), *(["--args", f"--load-extension={extensions}"] if extensions else [])]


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


def singlefile_snapshot(tab: BrowserTab | HeadlessTab, **options) -> bytes:
    """把标签页里的网页用 SingleFile 存成单个 HTML 文件；做不到时返回空。"""
    library = AB_EXTENSIONS[1] / "lib" / "single-file.js"
    if not library.exists():
        return b""
    script = (library.read_text(encoding="utf-8") + "\n;(async () => (await singlefile.getPageData("
              + json.dumps(SINGLEFILE_OPTIONS | options) + ")).content)()")
    try:
        with contextlib.suppress(OSError, RuntimeError, subprocess.TimeoutExpired):
            tab.eval(images.LOAD, timeout=30)
        content = tab.eval(script, timeout=300)
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        return b""
    return content.encode() if isinstance(content, str) and content.startswith("<!DOCTYPE") else b""


def headless_fetch(url: str) -> bytes:
    """用无窗口的 Chrome 打开网页，存成单个 HTML 文件。先不带账号，被拦才带上那个网站的登录；还是不行就返回空。"""
    url = site_rules.login_url(url)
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
