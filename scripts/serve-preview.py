"""Serve the built Wiki locally, including its custom 404 page.

python3 scripts/serve-preview.py [端口]，默认 8765。
"""
import argparse
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"


class PreviewHandler(SimpleHTTPRequestHandler):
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

    def send_error(self, code, message=None, explain=None):
        if code != HTTPStatus.NOT_FOUND:
            return super().send_error(code, message, explain)
        try:
            page = (SITE / "404.html").read_bytes()
        except FileNotFoundError:
            return super().send_error(code, message, explain)
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(page)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="在本机预览 site/")
    parser.add_argument("port", nargs="?", type=int, default=8765, help="端口，默认 8765")
    port = parser.parse_args().port
    handler = partial(PreviewHandler, directory=SITE)
    with ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        server.serve_forever()
