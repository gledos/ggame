"""Serve the built Wiki locally, including its custom 404 page.

python3 scripts/serve-preview.py [端口] [--live] [--cache]，默认 8765。

在浏览器里直接打开的网址漏了 .html 会自动补上；页面里写错的链接照样是 404，和线上一致。

默认隐藏首页游客计数器。加 --live 保留计数器。加 --cache 模拟线上缓存，两项可独立使用。

几个工作树同时预览时，不用自己挑端口：
    --auto  在后台启动，自动找一个空端口，打印网址就返回；这个工作树已经有了就给出原来的网址。
            两小时没人访问，或工作树被删掉时，自己退出。
    --here  只打印这个工作树的网址，没有就以 1 退出。
    --stop  关掉这个工作树用 --auto 启动的服务。
    --list  列出正在运行的预览服务。
端口就是锁：同一个端口系统只给一个程序，程序退出就释放。不另外记文件，要查就当场去问各个端口。
"""
import argparse
import hashlib
import io
import json
import os
import re
import signal
import socket
import subprocess
import sys
import threading
import time
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
AUTO = range(8900, 9000)       # --auto 用的端口；8765、8766 留给人看
KNOWN = (8765, 8766, *AUTO)
IDLE = 2 * 60 * 60             # --auto 的服务多久没人访问就退出（秒）
WHOAMI = "/__preview"          # 问一个端口：你是哪个工作树的
VERSION = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:12]

COUNTER = re.compile(rb"<template data-gg-live>(?:(?!</template>).)*count\.getloli\.com.*?</template>", re.S)


def quiet(page):
    return COUNTER.sub(b"", page)


class PreviewServer(ThreadingHTTPServer):
    # 默认只让 5 个连接排队，浏览器或测试脚本同时多要几个文件就会被断开。128 是 macOS 默认的上限
    request_queue_size = 128


class PreviewHandler(SimpleHTTPRequestHandler):
    live = False
    auto = False
    cache = False
    cache_rules = ()
    started = seen = time.time()

    def do_GET(self):
        if self.path == WHOAMI:
            return self.whoami()
        if self.path == "/api/repo":  # 本地预览不连接 GitHub
            self.send_response(HTTPStatus.NO_CONTENT)
            self.end_headers()
            return
        PreviewHandler.seen = time.time()
        super().do_GET()

    def whoami(self):
        body = json.dumps({
            "root": str(ROOT), "pid": os.getpid(), "auto": self.auto, "live": self.live, "cache": self.cache,
            "started": self.started, "seen": self.seen, "version": VERSION,
        }).encode()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        if not self.auto:  # 后台运行时没人看
            super().log_message(*args)

    # 和线上一致（scripts/sitebuild/cloudflare_files.py 的 _headers）：Markdown 原文、.txt、转录稿和歌词写明 UTF-8，中文才不会乱码
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".md": "text/markdown; charset=utf-8",
        ".txt": "text/plain; charset=utf-8",
        ".vtt": "text/plain; charset=utf-8",
        ".lrc": "text/plain; charset=utf-8",
    }

    cache_control = "no-store"

    def end_headers(self):
        self.send_header("Cache-Control", self.cache_control)
        super().end_headers()

    def with_html(self):
        """在浏览器里直接打开的网址漏了 .html 时，返回补好的。从页面里点的、脚本查的不补：线上是 404，要让人看出链接写错了。"""
        if self.headers.get("Sec-Fetch-Site") != "none" or self.headers.get("Sec-Fetch-Dest") != "document":
            return None
        name, mark, query = self.path.partition("?")
        fixed = name.rstrip("/") + ".html"
        if Path(self.translate_path(name)).exists() or not Path(self.translate_path(fixed)).is_file():
            return None
        return fixed + mark + query

    def send_head(self):
        if fixed := self.with_html():
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", fixed)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return None
        path = Path(self.translate_path(self.path))
        if path.is_dir() and self.path.split("?")[0].endswith("/"):
            path /= "index.html"
        html = path.suffix == ".html" and not self.live
        if not path.is_file() or not (html or self.cache):
            return super().send_head()
        data = path.read_bytes()
        if html:
            data = quiet(data)
        if self.cache:
            # 构建产物的 _headers 按目录设置长缓存。其余文件每次用实际发出的内容核对。
            name = "/" + path.relative_to(SITE).as_posix()
            self.cache_control = next((value for prefix, value in self.cache_rules if name.startswith(prefix)),
                                      "public, max-age=0, must-revalidate")
            etag = '"' + hashlib.sha256(data).hexdigest() + '"'
            tags = self.headers.get("If-None-Match", "").split(",")
            if any(tag.strip().removeprefix("W/") in ("*", etag) for tag in tags):
                self.send_response(HTTPStatus.NOT_MODIFIED)
                self.send_header("ETag", etag)
                self.end_headers()
                return None
        self.send_response(HTTPStatus.OK)
        if self.cache:
            self.send_header("ETag", etag)
        self.send_header("Content-Type", "text/html; charset=utf-8" if path.suffix == ".html" else self.guess_type(str(path)))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        return io.BytesIO(data)

    def send_error(self, code, message=None, explain=None):
        if code != HTTPStatus.NOT_FOUND:
            return super().send_error(code, message, explain)
        try:
            page = (SITE / "404.html").read_bytes()
        except FileNotFoundError:
            return super().send_error(code, message, explain)
        if not self.live:
            page = quiet(page)
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(page)


def ask(port):
    """端口空着返回 None；是预览服务返回它的信息；被别的程序占着返回 {}。"""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1) as link:
            link.sendall(f"GET {WHOAMI} HTTP/1.0\r\n\r\n".encode())
            answer = b""
            while part := link.recv(65536):
                answer += part
                if len(answer) > 1_000_000:
                    return {}
    except ConnectionRefusedError:
        return None
    except OSError:
        return {}
    try:
        info = json.loads(answer.partition(b"\r\n\r\n")[2])
        return info if isinstance(info, dict) and "root" in info else {}
    except ValueError:
        return {}


def mine():
    """这个工作树用 --auto 启动的服务：[(端口, 信息)]。"""
    return [(port, info) for port in AUTO if (info := ask(port)) and info["root"] == str(ROOT) and info["auto"]]


def url(port):
    return f"http://127.0.0.1:{port}/"


def stop(port, info):
    os.kill(info["pid"], signal.SIGTERM)
    for _ in range(50):
        if ask(port) is None:
            return
        time.sleep(.1)
    sys.exit(f"{port} 上的预览服务（进程 {info['pid']}）没有退出")


def matches(info, live, cache):
    return info["live"] == live and info.get("cache", False) == cache


def start(live, cache):
    for port, info in mine():
        if matches(info, live, cache) and info["version"] == VERSION:
            return print(url(port))
        if matches(info, live, cache):  # 脚本更新过，换成新的
            stop(port, info)
    if not (SITE / "index.html").is_file():
        sys.exit("还没有 site/，先运行 ./build-preview.sh")
    command = [sys.executable, __file__, "--serve-auto", *(["--live"] if live else []), *(["--cache"] if cache else [])]
    child = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, start_new_session=True, cwd=ROOT, text=True)
    line = child.stdout.readline().strip()  # 开始监听以后才会打印
    print(line) if line else sys.exit("没有启动：8900～8999 都被占了，用 --list 看看")


def serve_auto(handler):
    """占住第一个空端口。先问一下再占：别的程序监听在 0.0.0.0 上时，系统会让两边都成功。"""
    for port in AUTO:
        if ask(port) is not None:
            continue
        try:
            server = PreviewServer(("127.0.0.1", port), handler)
        except OSError:  # 刚被别人抢先
            continue
        break
    else:
        sys.exit(1)

    def watch():
        while ROOT.is_dir() and time.time() - PreviewHandler.seen < IDLE:
            time.sleep(min(60, IDLE))
        server.shutdown()

    threading.Thread(target=watch, daemon=True).start()
    print(url(port), flush=True)
    os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
    with server:
        server.serve_forever()


def show_all():
    for port in KNOWN:
        info = ask(port)
        if info is None:
            continue
        if not info:
            print(url(port), "别的程序，或旧版预览脚本", sep="\t")
            continue
        branch = subprocess.run(["git", "-C", info["root"], "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
        quiet_for = int(time.time() - info["seen"]) // 60
        print(url(port), Path(info["root"]).name, branch or "（没有分支）", f"{quiet_for} 分钟没人访问",
              "会自动退出" if info["auto"] else "一直运行", *(["--live"] if info["live"] else []),
              *(["--cache"] if info.get("cache") else []), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="在本机预览 site/")
    parser.add_argument("port", nargs="?", type=int, default=8765, help="端口，默认 8765")
    parser.add_argument("--live", action="store_true", help="和线上一样：保留游客计数器")
    parser.add_argument("--cache", action="store_true", help="按 site/_headers 缓存静态资源，其他文件用 ETag 重新验证")
    what = parser.add_mutually_exclusive_group()
    what.add_argument("--auto", action="store_true", help="在后台启动，自动找空端口，打印网址")
    what.add_argument("--here", action="store_true", help="打印这个工作树的网址")
    what.add_argument("--stop", action="store_true", help="关掉这个工作树用 --auto 启动的服务")
    what.add_argument("--list", action="store_true", help="列出正在运行的预览服务")
    what.add_argument("--serve-auto", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    PreviewHandler.live = args.live
    PreviewHandler.auto = args.serve_auto
    PreviewHandler.cache = args.cache
    if args.cache and not (args.here or args.list or args.stop):
        headers = SITE / "_headers"
        if not headers.is_file():
            sys.exit("还没有 site/_headers，先运行 ./build-preview.sh")
        PreviewHandler.cache_rules = re.findall(
            r"^(/[^\s*]+/)\*\n(?: +! Cache-Control\n)? +Cache-Control: (.+)$",
            headers.read_text(encoding="utf-8"), re.MULTILINE,
        )
    handler = partial(PreviewHandler, directory=SITE)
    if args.auto:
        start(args.live, args.cache)
    elif args.here:
        found = [port for port, info in mine() if matches(info, args.live, args.cache)]
        print(url(found[0])) if found else sys.exit(1)
    elif args.stop:
        for port, info in mine():
            stop(port, info)
    elif args.list:
        show_all()
    elif args.serve_auto:
        serve_auto(handler)
    else:
        with PreviewServer(("127.0.0.1", args.port), handler) as server:
            server.serve_forever()
