"""构建后运行 python3 scripts/test_preview_cache.py。只向本机预览发请求。"""
import http.client
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


class PreviewCacheTest(unittest.TestCase):
    def setUp(self):
        # 用独立根目录，避免启动或关闭维护者正在使用的预览。
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (root / "scripts").mkdir()
        self.server = root / "scripts/serve-preview.py"
        shutil.copyfile(ROOT / "scripts/serve-preview.py", self.server)
        (root / "site").symlink_to(ROOT / "site", target_is_directory=True)
        self.addCleanup(self.command, "--stop")

    def command(self, *flags):
        return subprocess.check_output([sys.executable, self.server, *flags], text=True).strip()

    def preview(self, *flags):
        url = self.command("--auto", *flags)
        self.assertEqual(self.command("--here", *flags), url)
        self.assertEqual(self.command("--auto", *flags), url)
        return url

    def request(self, url, path, method="GET", **headers):
        connection = http.client.HTTPConnection(urlsplit(url).netloc, timeout=5)
        try:
            connection.request(method, path, headers=headers)
            response = connection.getresponse()
            return response.status, response.headers, response.read()
        finally:
            connection.close()

    def test_modes(self):
        normal = self.preview()
        cached = self.preview("--cache")
        live = self.preview("--live", "--cache")
        self.assertEqual(len({normal, cached, live}), 3)
        _, headers, body = self.request(normal, "/")
        self.assertEqual(headers["Cache-Control"], "no-store")
        _, headers, quiet = self.request(cached, "/")
        self.assertEqual(quiet, body)
        self.assertEqual(headers["Cache-Control"], "public, max-age=0, must-revalidate")
        tag = headers["ETag"]
        status, headers, body = self.request(cached, "/", **{"If-None-Match": "W/" + tag})
        self.assertEqual((status, headers["ETag"], body), (304, tag, b""))
        status, _, body = self.request(live, "/", **{"If-None-Match": tag})
        self.assertEqual((status, body), (200, (ROOT / "site/index.html").read_bytes()))
        for directory in ("js", "css", "assets/javascripts", "assets/stylesheets",
                          "pagefind/fragment", "pagefind/index", "pagefind/filter"):
            asset = next(p for p in (ROOT / "site" / directory).iterdir() if p.is_file())
            path = f"/{directory}/{asset.name}?v=example"
            status, headers, body = self.request(cached, path, "HEAD")
            self.assertEqual((status, body), (200, b""))
            self.assertEqual(headers["Cache-Control"], "public, max-age=31536000, immutable")
            self.assertEqual(self.request(normal, path, "HEAD")[1]["Cache-Control"], "no-store")
        for path, expected in (("/js/missing-file.js", 404), ("/__preview", 200)):
            status, headers, _ = self.request(cached, path)
            self.assertEqual(status, expected)
            self.assertEqual(headers["Cache-Control"], "no-store")


if __name__ == "__main__":
    unittest.main()
