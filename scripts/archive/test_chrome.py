# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "cryptography>=45", "ruamel.yaml>=0.18"]
# ///
"""离线运行：uv run scripts/archive/test_chrome.py"""
import contextlib
import sqlite3
import unittest
from unittest.mock import MagicMock, patch

import archive
import capture
import chrome
import site_rules

URL = "https://bbs.example.org/read?tid=1"
GOOD = ("<!DOCTYPE html><html><body><article><p>" + "帖子正文，写了事情的经过。" * 30 + "</p></article></body></html>").encode()
LOGIN = "<!DOCTYPE html><html><body><p>请登录后查看</p></body></html>".encode()


class HeadlessFetch(unittest.TestCase):
    def fetch(self, *bodies, cookies=({"name": "a"},), cloudflare=False):
        self.sessions = []

        @contextlib.contextmanager
        def session(jar=()):
            self.sessions.append(bool(jar))
            yield MagicMock()

        tab = MagicMock()
        tab.eval.return_value = cloudflare
        with (patch.object(capture, "headless_page", session), patch.object(capture, "HeadlessTab", return_value=tab),
              patch.object(capture, "read_cookies", return_value=list(cookies)) as self.read, patch.object(capture, "log"),
              patch.object(capture, "singlefile_snapshot", side_effect=bodies)):
            return capture.headless_fetch(URL)

    def test_account_is_not_used_when_not_needed(self):
        self.assertEqual(self.fetch(GOOD), GOOD)
        self.assertEqual(self.sessions, [False])
        self.read.assert_not_called()

    def test_huge_single_file_page_is_still_read(self):
        font = b"<style>@font-face{src:url(data:font/woff2;base64," + b"A" * 21_000_000 + b")}</style>"
        page = GOOD.replace(b"<body>", b"<head>" + font + b"</head><body>")
        self.assertEqual(self.fetch(page), page)  # 存下的还是完整的网页
        self.assertEqual(self.sessions, [False])  # 读到了就不去要登录

    def test_login_wall_uses_only_that_site(self):
        self.assertEqual(self.fetch(LOGIN, GOOD), GOOD)
        self.assertEqual(self.sessions, [False, True])
        self.read.assert_called_once_with(("bbs.example.org", ".bbs.example.org", "example.org", ".example.org"))

    def test_gives_up_when_blocked_or_without_login(self):
        self.assertEqual(self.fetch(LOGIN, LOGIN), b"")
        self.assertEqual(self.fetch(LOGIN, cookies=()), b"")
        self.assertEqual(self.sessions, [False])
        self.assertEqual(self.fetch(cloudflare=True), b"")

    def test_cookies_of_xiaohongshu_are_never_read(self):
        with patch.object(chrome.sqlite3, "connect", side_effect=AssertionError("读了 Cookie 数据库")) as database:
            for url in ("https://www.xiaohongshu.com/explore/1", "https://xiaohongshu.com/", "https://www.rednote.com/explore/1", "http://xhslink.com/a"):
                self.assertEqual(chrome.read_cookies(chrome.cookie_hosts(url)), [], url)
            database.assert_not_called()
            with self.assertRaises(AssertionError):  # 别的网站照常读
                chrome.read_cookies(chrome.cookie_hosts("https://www.zhihu.com/question/1"))

    def test_says_when_the_system_forbids_reading(self):
        hosts = chrome.cookie_hosts("https://www.zhihu.com/question/1")
        with patch.object(chrome.sqlite3, "connect", side_effect=sqlite3.OperationalError("unable to open database file")):
            with patch.object(chrome.Path, "open", side_effect=PermissionError(1, "Operation not permitted")), \
                    self.assertRaisesRegex(chrome.ChromeError, "系统不让读取.*终端面板"):
                chrome.read_cookies(hosts)
            with patch.object(chrome.Path, "open"), self.assertRaises(sqlite3.OperationalError):  # 读得到，是别的毛病
                chrome.read_cookies(hosts)

    def test_missing_note_is_not_taken_as_text(self):
        footer = f"<html><head><title>小红书 - 你访问的页面不见了</title></head><body><p>{'备案信息' * 40}</p></body></html>".encode()
        self.assertTrue(archive.looks_blocked(footer))
        self.assertFalse(archive.looks_blocked(GOOD))

    def test_nga_goes_to_the_domain_with_the_login(self):
        for host in ("ngabbs.com", "nga.178.com", "bbs.nga.cn"):
            self.assertEqual(site_rules.login_url(f"https://{host}/read.php?tid=1"), "https://bbs.nga.cn/read.php?tid=1")
        self.assertEqual(site_rules.login_url(URL), URL)


if __name__ == "__main__":
    unittest.main()
