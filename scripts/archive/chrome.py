"""正式版 Chrome 的无窗口临时会话。

会话是全新的，和 Lia 正在用的 Chrome 不共用任何东西；需要登录时，只把目标网站的 Cookie 读进内存再放进去，用完就关。
小红书除外：它把第三方脚本当成违规，警告过 Lia 的账号，任何时候都不读它的 Cookie。
archive.today 不走这里：它不认无窗口的浏览器，用虚拟屏幕（见 box.py）。
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import sqlite3
import subprocess
import time
import urllib.parse
from pathlib import Path

PROXIES = ("HTTPS_PROXY", "HTTP_PROXY", "ALL_PROXY", "https_proxy", "http_proxy", "all_proxy")
NO_COOKIES = ("xiaohongshu.com", "rednote.com", "xhslink.com")  # 小红书

NOT_ALLOWED = "系统不让读取 Chrome 的文件，没能带上登录。换到 Claude 的终端面板里运行同一条命令，见 LIA-ARCHIVE-DETAILS「登录」"


class ChromeError(RuntimeError):
    """无窗口 Chrome 或 Cookie 用不了。"""


@contextlib.contextmanager
def direct():
    """国内网站直连，不走代理变量。"""
    saved = {name: os.environ.pop(name) for name in PROXIES if name in os.environ}
    try:
        yield
    finally:
        os.environ.update(saved)


def cookie_hosts(url: str) -> tuple[str, ...]:
    """这个网址会用到哪些域名的 Cookie：自己和上级域名，不含别的网站。"""
    labels = (urllib.parse.urlsplit(url).hostname or "").split(".")
    names = [".".join(labels[i:]) for i in range(len(labels) - 1)]
    return tuple(prefix + name for name in names for prefix in ("", "."))


def read_cookies(hosts: tuple[str, ...], profile: str = "Default") -> list[dict]:
    """从本机 Chrome 读指定域名的 Cookie，只留在内存里。小红书的一律不读，当作没有登录。"""
    hosts = tuple(host for host in hosts if not f".{host.lstrip('.')}".endswith(tuple("." + site for site in NO_COOKIES)))
    if not hosts:
        return []
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

    database = Path.home() / "Library/Application Support/Google/Chrome" / profile / "Cookies"
    try:
        with contextlib.closing(sqlite3.connect(f"{database.as_uri()}?mode=ro", uri=True, timeout=5)) as con:
            rows = con.execute(f"SELECT host_key, name, path, value, encrypted_value FROM cookies WHERE host_key IN "
                               f"({','.join('?' * len(hosts))})", hosts).fetchall()
    except sqlite3.OperationalError:
        try:  # SQLite 只说打不开，分不出是不是系统不让读
            database.open("rb").close()
        except PermissionError:
            raise ChromeError(NOT_ALLOWED) from None
        raise
    if not rows:
        return []
    asked = subprocess.run(["/usr/bin/security", "find-generic-password", "-w", "-s", "Chrome Safe Storage"],
                           capture_output=True, timeout=120)
    if asked.returncode:
        raise ChromeError("钥匙串没有允许读取 Chrome 的 Cookie。")
    key = hashlib.pbkdf2_hmac("sha1", asked.stdout.strip(), b"saltysalt", 1003, 16)
    cookies = []
    for host, name, path, value, secret in rows:
        if secret[:3] == b"v10":
            cipher = Cipher(algorithms.AES(key), modes.CBC(b" " * 16)).decryptor()
            raw = cipher.update(secret[3:]) + cipher.finalize()
            raw = raw[:-raw[-1]].removeprefix(hashlib.sha256(host.encode()).digest())
            value = raw.decode("utf-8", "replace")
        if value:
            cookies.append({"name": name, "value": value, "domain": host, "path": path or "/"})
    return cookies


@contextlib.contextmanager
def headless_page(cookies: list[dict] = (), embed: bool = False):
    """打开一个无窗口临时会话，给出它的网页。
    embed：关掉跨域限制，让 SingleFile 能把别的域名上的图片存进文件。只能用于不带账号的会话。"""
    if embed and cookies:
        raise ValueError("带账号的会话不能关掉跨域限制")
    from playwright.sync_api import Error, sync_playwright

    try:
        with direct(), sync_playwright() as play:
            browser = play.chromium.launch(channel="chrome", headless=True, args=["--disable-web-security"] if embed else [])
            try:
                context = browser.new_context(locale="zh-CN", bypass_csp=embed)
                if cookies:
                    context.add_cookies(list(cookies))
                yield context.new_page()
            finally:
                browser.close()
    except Error as error:
        raise ChromeError(type(error).__name__) from None  # 原文可能带着网址里的令牌，不往外传


class HeadlessTab:
    """和 BrowserTab 一样能 open()、eval()，给 SingleFile 用。"""

    def __init__(self, page):
        self.page, self.session = page, page.context.new_cdp_session(page)

    def open(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded", timeout=40000)
        with contextlib.suppress(Exception):  # 有的网页一直有请求，等不到就算了
            self.page.wait_for_load_state("networkidle", timeout=8000)
        deadline = time.time() + 8  # Cloudflare 有时几秒后自己放行
        while self.eval("!!window._cf_chl_opt") and time.time() < deadline:
            self.page.wait_for_timeout(1000)

    def eval(self, js: str, timeout: int = 90):
        # 走调试接口，不受网页的内容安全策略限制
        answer = self.session.send("Runtime.evaluate", {"expression": js, "awaitPromise": True, "returnByValue": True,
                                                        "timeout": timeout * 1000})
        if "exceptionDetails" in answer:
            raise ChromeError("网页脚本执行失败")
        return answer["result"].get("value")
