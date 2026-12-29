# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "playwright>=1.55", "cryptography>=45"]
# ///
"""用真实链接试出来的特殊情况。离线运行：uv run scripts/archive/test_cases.py"""
import contextlib
import http.client
import socket
import unittest
import urllib.error
from unittest.mock import MagicMock, patch

import archive

TEXT = "这是一段正文，写了活动时间和处理结果。" * 10


def page(title, text=TEXT):
    return f"<html><head><title>{title}</title></head><body><article><p>{text}</p></article></body></html>".encode()


class Cases(unittest.TestCase):
    def setUp(self):
        self.enterContext(contextlib.redirect_stderr(None))
        self.sleep = self.enterContext(patch.object(archive.time, "sleep"))

    def test_broken_download_is_an_ordinary_failure(self):
        with patch.object(archive, "open_direct_first", side_effect=http.client.IncompleteRead(b"x", 9)) as get, self.assertRaises(OSError):
            archive.fetch("https://example.org/a.pdf")
        self.assertEqual(get.call_count, 3)

    def test_missing_domain_is_not_retried(self):
        with patch.object(archive, "open_direct_first", side_effect=urllib.error.URLError(socket.gaierror(8, "x"))) as get, self.assertRaises(OSError):
            archive.fetch("https://no.example/")
        self.assertEqual(get.call_count, 1)

    def test_soft_404(self):
        for title in ("条目不存在", "页面不存在 - 某网", "404 Not Found", "Page not found · GitHub", "抱歉，您访问的页面不存在", "404"):
            self.assertTrue(archive.looks_gone(page(title)), title)
        for title in ("为什么说自由不存在", "404 Media 报道审查", "这个条目不存在争议 - 某网", "关于已删除的帖子", ""):
            self.assertFalse(archive.looks_gone(page(title)), title)
        qwen = MagicMock()
        self.assertEqual(archive.verify(None, page("条目不存在"), "text/html", qwen).status, "incomplete")
        self.assertEqual(archive.verify(page("条目不存在"), page("条目不存在"), "text/html", qwen).status, "ok")  # --fresh 要存提示页

    def test_missing_domain_only_looks_for_old_copies(self):
        source = archive.Source("https://no.example/a")
        with (patch.object(archive, "download_original", return_value=False), patch.object(archive, "ia_existing", return_value=[]),
              patch.object(archive.footnote_mod, "policy_entry", return_value=("可", "可", "")), patch.object(archive.sites, "stopped", return_value=""),
              patch.object(archive, "ia_save", side_effect=RuntimeError("Cannot resolve host no.example")),
              patch.object(archive, "at_save", side_effect=RuntimeError("没有找到旧快照")) as at):
            archive.process(source, {"IA_ACCESS_KEY": "x"}, MagicMock(), False)
        self.assertTrue(at.call_args.kwargs["existing_only"])

    def test_tweet_metadata_comes_from_the_number_and_title(self):
        source = archive.Source("https://twitter.com/BangXiao_/status/1371681976638267400")
        source.body, source.content_type = page('甲 on Twitter: &quot;今天的消息 https://t.co/abc&quot; / Twitter'), "text/html"
        archive.guess_metadata(source, None)
        self.assertEqual((source.title, source.author, source.site, source.date), ("今天的消息", "甲", "Twitter", "2021-03-16"))

    def test_weibo_visitor_page_is_blocked(self):
        self.assertTrue(archive.looks_blocked(page("Sina Visitor System", "<script>" + "var a = 1;" * 900 + "</script>")))


if __name__ == "__main__":
    unittest.main()
