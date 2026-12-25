"""Serve the built Wiki locally, including its custom 404 page.

python3 scripts/serve-preview.py [端口] [--live]，默认 8765。

默认发出的网页关掉三样东西，其它功能照常：Cookie 提示（会挡住自动化测试的点击）、
Google 统计和广告、首页的游客计数器。只改发出去的内容，site/ 里的文件不动。
加 --live 就和线上一样。
"""
import argparse
import io
import re
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"

# 放在主题的统计代码前面。读同意记录时总是得到空对象，等于全部拒绝，也不会弹出提示；
# 做法和 overrides/partials/archive-init.html 的存档模式一样，但不关掉灯箱、播放器等功能。
ANALYTICS = b'<script id="__analytics">'
QUIET = b"""<script>(() => {
  const get = window.__md_get;
  window.__md_get = (key, ...args) => key === "__consent" ? {} : get(key, ...args);
})();</script>
<style>#__consent:not(:target) { display: none !important; }</style>
"""
COUNTER = re.compile(rb"<template data-gg-live>(?:(?!</template>).)*count\.getloli\.com.*?</template>", re.S)


def quiet(page):
    return COUNTER.sub(b"", page.replace(ANALYTICS, QUIET + ANALYTICS, 1))


class PreviewHandler(SimpleHTTPRequestHandler):
    live = False

    # 和线上一致（scripts/cloudflare_files.py 的 _headers）：Markdown 原文、.txt、转录稿和歌词写明 UTF-8，中文才不会乱码
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".md": "text/markdown; charset=utf-8",
        ".txt": "text/plain; charset=utf-8",
        ".vtt": "text/plain; charset=utf-8",
        ".lrc": "text/plain; charset=utf-8",
    }

    def end_headers(self):
        # 本机预览经常重新构建：不让浏览器缓存，刷新就能看到最新的 CSS 和 JS
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_head(self):
        path = Path(self.translate_path(self.path))
        if path.is_dir() and self.path.split("?")[0].endswith("/"):
            path /= "index.html"
        if self.live or path.suffix != ".html" or not path.is_file():
            return super().send_head()
        page = quiet(path.read_bytes())
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        return io.BytesIO(page)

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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="在本机预览 site/")
    parser.add_argument("port", nargs="?", type=int, default=8765, help="端口，默认 8765")
    parser.add_argument("--live", action="store_true", help="和线上一样：保留 Cookie 提示、统计和游客计数器")
    args = parser.parse_args()
    PreviewHandler.live = args.live
    handler = partial(PreviewHandler, directory=SITE)
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        server.serve_forever()
