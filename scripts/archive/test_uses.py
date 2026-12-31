# /// script
# requires-python = ">=3.12"
# dependencies = ["ruamel.yaml>=0.18", "requests>=2.32"]
# ///
"""「参考……」标签怎样读写，标完怎样处理频道待发清单。离线运行：uv run scripts/archive/test_uses.py"""
import argparse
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
        self.assertEqual(uses.parse("image,text"), ("text", "image"))
        for wrong in ("", "图片", "text,photo", "text，image"):
            self.assertRaises(argparse.ArgumentTypeError, uses.parse, wrong)

    def test_add_and_replace_keep_other_tags(self):
        self.assertEqual(uses.of(self.item), ())
        uses.mark("K", ("text",))
        self.assertEqual(uses.mark("K", ("image",)), ("text", "image"))
        version = self.item["version"]
        uses.mark("K", ())  # archive.py 没写 --uses 时不改旧标签
        self.assertEqual(self.item["version"], version)
        self.assertEqual(uses.mark("K", ("audio",), replace=True), ("audio",))
        self.assertEqual(self.item["tags"], [{"tag": "ggame"}, {"tag": "自动", "type": 1}, {"tag": "参考声音"}])

    def test_queue(self):
        for why, kinds, left in (("漏了图", "text", 0), ("漏了图", "text,image", 1), ("", "text", 1)):
            channel_queue.add(URL, {"title": "题", "why": why})
            self.run_main(kinds, URL)
            self.assertEqual(len(channel_queue.every()), left, (why, kinds))
        self.found.assert_called_with("ggame_mac/game/甲")

    def test_temporary_parameters_are_ignored(self):
        self.item["url"] = "https://www.xiaohongshu.com/explore/65f000000000000000000001"
        self.run_main("text", self.item["url"] + "?xsec_token=abc")
        self.assertEqual(uses.of(self.item), ("text",))

    def test_list_and_missing(self):
        self.run_main()
        self.assertIn("没有标\t题", self.out.getvalue())
        with self.assertRaises(SystemExit):
            self.run_main("text", "https://example.org/other")


if __name__ == "__main__":
    unittest.main()
