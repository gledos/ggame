"""下载网址：先直连，不行再走代理，失败时按原因决定要不要重试。"""

from __future__ import annotations

import gzip
import http.client
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import ia_queue

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0 Safari/537.36"

ARCHIVE_UA = "archive-client/1.0"  # Internet Archive 对假装浏览器的程序一律回 503，如实写就正常（2026-12-29 各测六次）

# 存档里出现、原网页里没有的这些字样，说明存到的是验证页、登录页或错误页。
PROXY_HOSTS: set[str] = set()  # 直连不上的网站

STARTED = time.monotonic()


def log(message: str) -> None:
    print(f"[{time.monotonic() - STARTED:.0f} 秒] {message}", file=sys.stderr, flush=True)  # 看得出时间花在哪一步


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


def comparable_url(url: str) -> str:
    """比较两个网址是否指同一个网页：不管协议、www.、编码写法、结尾的斜杠和 # 后面的部分。"""
    parts = urllib.parse.urlsplit(ascii_url(url.strip()))
    host = (parts.hostname or "").removeprefix("www.")
    port = f":{parts.port}" if parts.port not in (None, 80, 443) else ""
    query = f"?{urllib.parse.unquote(parts.query)}" if parts.query else ""
    return host + port + urllib.parse.unquote(parts.path).rstrip("/") + query

# Python 3.13 起默认多查几项证书格式，台湾有的网站（ETtoday）不合格；签发机构、域名和有效期照样检查
TLS = ssl.create_default_context()

TLS.verify_flags &= ~ssl.VERIFY_X509_STRICT


def straight(request: urllib.request.Request, timeout: float):
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=TLS)).open(request, timeout=timeout)


def refused_by_ia(url: str) -> bool:
    """刚收到过 Internet Archive 的 429，又连不上：多半是被封了，不换路绕过去。"""
    return ia_queue.is_ia(url) and ia_queue.limited()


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
            if refused_by_ia(request.full_url):
                raise
            PROXY_HOSTS.add(host)  # 这次运行里，这个网站以后直接走代理
        except (TimeoutError, ConnectionError):
            if not retry or refused_by_ia(request.full_url):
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

        def download() -> tuple[bytes, str]:
            with open_direct_first(request, timeout) as response:
                body = response.read()
                if response.headers.get("Content-Encoding") == "gzip" or body[:2] == b"\x1f\x8b":
                    body = gzip.decompress(body)
                return body, response.headers.get("Content-Type", "")

        try:
            return ia_queue.run(url, download)
        except urllib.error.HTTPError as error:
            if error.code < 500 and error.code != 429:
                raise
            last = error
            if error.code == 429 and ia_queue.is_ia(url):
                break  # 队列里已经停过几次了
        except (OSError, http.client.HTTPException) as error:  # 后者是传到一半断了
            last = error
            if isinstance(getattr(error, "reason", None), (socket.gaierror, ssl.SSLCertVerificationError)):
                break  # 域名不存在、证书不对，再试也一样
        if attempt < tries - 1:
            time.sleep(5 * (attempt + 1))
    raise OSError(f"下载失败：{url}（{last}）")
