# /// script
# requires-python = ">=3.12"
# dependencies = ["requests>=2.32", "cryptography>=45", "ruamel.yaml>=0.18", "playwright>=1.55"]
# ///
"""哔哩哔哩字幕。离线运行：uv run scripts/archive/test_subtitle.py"""
import unittest
from unittest.mock import MagicMock, patch

import subtitle

VIEW = {"bvid": "BV1e72ezQEhD", "aid": 1, "title": "题", "owner": {"name": "甲"}, "pubdate": 1798732800, "pages": [{"page": 1, "part": "一", "cid": 7}]}
MANUAL = {"lan": "zh-CN", "lan_doc": "中文", "subtitle_url": "//a.example/1"}
AUTO = {"lan": "ai-zh", "lan_doc": "中文", "subtitle_url": "//a.example/2"}


class Subtitle(unittest.TestCase):
    def read(self, found, login_needed=False):
        answers = {"web-interface/view": VIEW, "player/wbi/v2": {"subtitle": {"subtitles": found}, "need_login_subtitle": login_needed}}
        body = MagicMock(json=lambda: {"body": [{"from": 65.9, "content": " 一句 "}]})
        with patch.object(subtitle, "ask", side_effect=lambda path, *_a, **_k: answers[path]), patch.object(subtitle.requests, "get", return_value=body) as get:
            return subtitle.read("https://www.bilibili.com/video/BV1e72ezQEhD/?p=1", {}), get

    def test_text(self):
        text, get = self.read([AUTO])
        self.assertEqual(text, "URL https://www.bilibili.com/video/BV1e72ezQEhD/\nTITLE 题\nAUTHOR 甲\nDATE 2027-01-01\n〔字幕：中文，自动生成〕\n1:05 一句\n")
        self.assertNotIn("cookies", get.call_args.kwargs)  # 登录只发给接口

    def test_written_by_a_person_comes_first(self):
        english = {"lan": "en-US", "lan_doc": "英语", "subtitle_url": "//a.example/3"}
        self.assertIs(subtitle.choose([AUTO, english, MANUAL]), MANUAL)
        self.assertIsNone(subtitle.choose([{**AUTO, "subtitle_url": ""}]))

    def test_reasons(self):
        for args, said in ((([], True), "登录"), (([],), "没有字幕")):
            with self.assertRaisesRegex(subtitle.Missing, said):
                self.read(*args)
        with self.assertRaisesRegex(subtitle.Missing, "不是 B 站"):
            subtitle.read("https://example.org/", {})


if __name__ == "__main__":
    unittest.main()
