# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18", "brotli>=1.1"]
# ///
"""下载：解压，读维基百科时排队。离线运行：uv run scripts/archive/test_download.py"""
import contextlib
import gzip
import io
import tempfile
import threading
import time
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import MagicMock, patch

import brotli

import archive
import download
import machine_lock

URL, WIKI = "https://a.example/", "https://zh.wikipedia.org/wiki/甲"
PAGE = "<html><body>正文</body></html>".encode()


def reply(body=PAGE, encoding=None):
    made = MagicMock(headers={"Content-Type": "text/html"} | ({"Content-Encoding": encoding} if encoding else {}))
    made.read.return_value = body
    made.__enter__.return_value = made
    return made


def refused(after=None):
    return urllib.error.HTTPError(WIKI, 429, "Too Many Requests", {"Retry-After": after} if after else {}, None)


class Download(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(machine_lock, "LOCK_FOLDER", Path(self.enterContext(tempfile.TemporaryDirectory()))))
        self.err = self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.sleep = self.enterContext(patch.object(download, "time", MagicMock(monotonic=time.monotonic))).sleep

    def get(self, *answers, url=URL):
        with patch.object(download, "open_direct_first", side_effect=answers) as self.call:
            return download.fetch(url)

    def paused(self):
        return [call.args[0] for call in self.sleep.call_args_list if call.args[0] != download.WIKI_GAP]

    def test_unpacks_what_the_site_sent(self):
        for body, encoding in ((PAGE, None), (PAGE, "UTF-8"), (gzip.compress(PAGE), "gzip"), (gzip.compress(PAGE), None), (gzip.compress(PAGE), "utf-8"),
                               (brotli.compress(PAGE), "br"), (brotli.compress(PAGE), "BR"), (gzip.compress(brotli.compress(PAGE)), "br, gzip"), (b"", "br")):
            with self.subTest(encoding):
                self.assertEqual(self.get(reply(body, encoding)), (body and PAGE, "text/html"))

    def test_garbage_is_an_error_and_not_retried(self):
        for body, encoding in ((b"\x03garbage", "br"), (brotli.compress(PAGE * 9)[:-9], "br"), (gzip.compress(PAGE)[:-9], "gzip"), (PAGE, "zstd")):
            with self.subTest(encoding):
                with self.assertRaisesRegex(OSError, f"解不开（{encoding}）"):
                    self.get(reply(body, encoding))
                self.assertEqual(self.call.call_count, 1)

    def test_wikimedia_gets_an_honest_agent(self):
        for url, agent in ((WIKI, download.ARCHIVE_UA), ("https://commons.wikimedia.org/wiki/File:A.svg", download.ARCHIVE_UA),
                           ("https://www.mediawiki.org/", download.ARCHIVE_UA), ("https://notwikipedia.org/", download.UA), ("https://wikipedia.org.example/", download.UA)):
            self.get(reply(), url=url)
            self.assertEqual(self.call.call_args.args[0].get_header("User-agent"), agent, url)

    def test_wikimedia_429_waits_as_told(self):
        for after, seconds in (("7", 7), (None, 60), ("99999", 600), ("Wed, 21 Oct 2026 07:28:00 GMT", 60)):
            with self.subTest(after):
                self.sleep.reset_mock()
                self.assertEqual(self.get(refused(after), reply(), url=WIKI)[0], PAGE)
                self.assertEqual(self.paused(), [seconds])

    def test_wikimedia_gives_up_after_three_and_never_opens_chrome(self):
        source = archive.Source(WIKI)
        with patch.object(download, "open_direct_first", side_effect=refused()) as call, patch.object(archive, "headless_fetch") as chrome:
            self.assertFalse(archive.download_original(source))
        self.assertEqual((call.call_count, chrome.called, source.body), (3, False, None))
        self.assertEqual(self.paused(), [60, 60])
        self.assertIn("429", source.notes[0])

    def test_wikimedia_pages_are_read_one_at_a_time(self):
        inside, most = [], []

        def answer(*_):
            inside.append(1)
            most.append(len(inside))
            time.sleep(0.02)
            inside.pop()
            return reply()

        with patch.object(download, "open_direct_first", side_effect=answer):
            threads = [threading.Thread(target=download.fetch, args=(WIKI,)) for _ in range(4)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
        self.assertEqual(most, [1] * 4)


if __name__ == "__main__":
    unittest.main()
