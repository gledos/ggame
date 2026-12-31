"""「参考……」标签怎样读写，标完怎样处理频道待发清单。离线运行：python3 scripts/archive/test_uses.py"""
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import channel_queue
import uses
import zotero_local as zot

URL = "https://example.org/news/1"


class Uses(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.object(channel_queue, "FOLDER", Path(self.enterContext(tempfile.TemporaryDirectory())) / "channel"))
        self.out = self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.item = {"key": "K", "version": 1, "url": URL, "title": "题", "tags": [{"tag": "ggame"}, {"tag": "自动", "type": 1}]}
        self.enterContext(patch.object(zot, "_request", side_effect=self.request))

    def request(self, method, path, body=None, extra=None):
        if method == "PATCH":
            self.assertEqual(body["version"], self.item["version"])
            self.item |= {"tags": body["tags"], "version": body["version"] + 1}
            return None
        return [{"data": self.item}] if "/collections/" in path else {"data": self.item}

    def run_main(self, *args):
        with patch("sys.argv", ["uses.py", "docs/game/甲.md", *args]), patch.object(zot, "find_collection", return_value="C") as self.found:
            uses.main()

    def test_parse(self):
        self.assertEqual(zot.parse_uses("图片，文字"), ("文字", "图片"))
        for wrong in ("", "照片", "文字,照片"):
            self.assertRaises(ValueError, zot.parse_uses, wrong)

    def test_add_and_replace_keep_other_tags(self):
        self.assertEqual(zot.uses(self.item), ())
        zot.set_uses("K", ("文字",))
        self.assertEqual(zot.set_uses("K", ("图片",)), ("文字", "图片"))
        version = self.item["version"]
        zot.set_uses("K", ())  # archive.py 没写 --uses 时不改旧标签
        self.assertEqual(self.item["version"], version)
        self.assertEqual(zot.set_uses("K", ("声音",), replace=True), ("声音",))
        self.assertEqual(self.item["tags"], [{"tag": "ggame"}, {"tag": "自动", "type": 1}, {"tag": "参考声音"}])

    def test_queue(self):
        for why, kinds, left in (("漏了图", "文字", 0), ("漏了图", "文字,图片", 1), ("", "文字", 1)):
            channel_queue.add(URL, {"title": "题", "why": why})
            self.run_main(kinds, URL)
            self.assertEqual(len(channel_queue.every()), left, (why, kinds))
        self.found.assert_called_with("ggame_mac/game/甲")

    def test_list_and_missing(self):
        self.run_main()
        self.assertIn("没有标\t题", self.out.getvalue())
        with self.assertRaises(SystemExit):
            self.run_main("文字", "https://example.org/other")


if __name__ == "__main__":
    unittest.main()
