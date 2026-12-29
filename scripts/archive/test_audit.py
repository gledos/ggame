# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "requests>=2.32", "ruamel.yaml>=0.18"]
# ///
"""离线运行：uv run scripts/archive/test_audit.py"""
import tempfile
import unittest
import unittest.mock
from pathlib import Path

import requests

import audit


class Audit(unittest.TestCase):
    def test_links_keep_brackets_and_places(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.md").write_text(
                "[^1]: 参照, [Internet Archive](https://web.archive.org/web/20200102030405/https://e.org/wiki/A_(b)?x=1))\n"
                "<https://web.archive.org/web/2021/http://f.org/>\n[x](https://web.archive.org/web/2021/http://f.org/)\n", encoding="utf-8")
            self.assertEqual(audit.links(Path(folder)), {("20200102030405", "https://e.org/wiki/A_(b)?x=1"): ["a.md:1"],
                                                         ("2021", "http://f.org/"): ["a.md:2", "a.md:3"]})

    def test_links_with_spaces(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "a.md").write_text(
                "[x](<https://web.archive.org/web/2021/http://f.org/a b （c）.htm>)\n"
                "[x](https://web.archive.org/web/2022/http://f.org/a b[c].html) [y](https://f.org \"说明\")\n"
                "[x](https://web.archive.org/web/2023/http://f.org/c \"说明 (d)\")\n", encoding="utf-8")
            self.assertEqual(set(audit.links(Path(folder))), {
                ("2021", "http://f.org/a b （c）.htm"), ("2022", "http://f.org/a b[c].html"), ("2023", "http://f.org/c")})

    def test_judge(self):
        page = "<html><head><title>A &amp; B</title></head><body><p>{}</p></body></html>"
        self.assertEqual(audit.judge(403, "text/html", b"")[0], "打不开")
        self.assertEqual(audit.judge(200, "application/pdf", b"%PDF-1.4")[0], "文件")
        self.assertEqual(audit.judge(200, "application/vnd.openxmlformats-officedocument.wordprocessingml.document", b"PK")[0], "文件")
        self.assertEqual(audit.judge(200, "text/plain", b"a.com")[0], "有正文")
        self.assertEqual(audit.judge(200, "text/html", page.format("").encode())[0], "空白")
        self.assertEqual(audit.judge(200, "text/html", page.format("请登录后查看").encode())[0], "验证页或错误页")
        self.assertEqual(audit.judge(200, "text/html", page.format("新闻正文写了事情的经过。" * 20).encode())[:2], ("有正文", "A & B"))
        self.assertEqual(audit.judge(200, "text/html", page.format("请登录后查看。" + "".join(f"第{n}天写了事情的经过。" for n in range(80))).encode())[0], "有正文")

    def test_done_keeps_odd_line_breaks(self):
        with tempfile.TemporaryDirectory() as folder, unittest.mock.patch.object(audit, "RESULTS", Path(folder) / "a.jsonl"):
            audit.RESULTS.write_text('{"stamp": "1", "url": "u", "title": "a\u2028b\x85c"}\n', encoding="utf-8")
            self.assertEqual(audit.done()["1", "u"]["title"], "a\u2028b\x85c")

    def test_get_stops_early(self):
        class Reply(requests.Response):
            def iter_content(self, chunk_size=1, decode_unicode=False):
                while True:
                    yield b"x" * chunk_size

        reply = Reply()
        reply.status_code, reply.close = 200, lambda: None
        session = unittest.mock.Mock()
        session.get.return_value = reply
        size = len(audit.get(session, "https://e.org/a.mp4").content)
        self.assertTrue(audit.LARGEST <= size < audit.LARGEST + 100_000)


if __name__ == "__main__":
    unittest.main()
