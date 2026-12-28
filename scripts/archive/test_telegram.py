# /// script
# requires-python = ">=3.12"
# dependencies = ["requests>=2.32", "pillow>=11"]
# ///
"""离线运行：uv run scripts/archive/test_telegram.py"""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests
import telegram
from PIL import Image


class FakeBot(telegram.Bot):
    def __init__(self):
        super().__init__("1:SECRET", "@test")
        self.calls = []

    def call(self, method, data, files=()):
        self.calls.append((method, data, list(files)))
        number = len(self.calls)
        return [{"message_id": number}] if method == "sendMediaGroup" else {"message_id": number}


class Telegram(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def images(self, count, size=(40, 30)):
        paths = [self.folder / f"{i:02d}.jpg" for i in range(count)]
        for path in paths:
            Image.new("RGB", size).save(path)
        return paths

    def post(self, **values):
        return telegram.Post(**({"url": "https://weibo.com/1/A", "author": "甲", "date": "2026-01-02"} | values))

    def test_public_url_drops_share_parameters(self):
        for url, clean in (
            ("https://www.xiaohongshu.com/discovery/item/ab12?xsec_token=T&shareRedId=U", "https://www.xiaohongshu.com/explore/ab12"),
            ("https://twitter.com/a/status/12?s=20", "https://x.com/a/status/12"),
            ("https://m.weibo.cn/detail/46?x=1", "https://m.weibo.cn/detail/46"),
            ("https://example.org/a?id=3#b", "https://example.org/a?id=3"),
            ("https://notweibo.com/a?id=3", "https://notweibo.com/a?id=3"),
        ):
            self.assertEqual(telegram.public_url(url), clean)

    def test_author_and_date(self):
        note = {"user": {"nickName": "薯"}, "time": 1698750000000}
        self.assertEqual(telegram.author_and_date({"noteData": {"data": {"noteData": note}}}), ("薯", "2023-10-31 19:00"))
        detail = {"note": {"firstNoteId": "a", "noteDetailMap": {"a": {"note": note}}}}
        self.assertEqual(telegram.author_and_date(detail), ("薯", "2023-10-31 19:00"))
        weibo = {"user": {"screen_name": "博"}, "created_at": "Thu May 27 19:08:31 +0800 2021"}
        self.assertEqual(telegram.author_and_date(weibo), ("博", "2021-05-27 19:08"))
        self.assertEqual(telegram.author_and_date({"author": {"name": "知"}, "created_time": 1698750000}), ("知", "2023-10-31 19:00"))
        self.assertEqual(telegram.author_and_date({}), ("", ""))

    def test_weibo_keeps_repost_and_drops_link_cards(self):
        status = {"text_raw": "#话题# 甲", "page_info": {"object_type": "webpage"},
                  "retweeted_status": {"text_raw": "乙", "user": {"screen_name": "丙"}, "page_info": {"object_type": "video"}}}
        telegram.drop_link_cards(status, {"video"})
        self.assertNotIn("page_info", status)
        self.assertIn("page_info", status["retweeted_status"])
        self.assertEqual(telegram.weibo_text(status), "#话题# 甲\n\n转发 丙：\n乙")
        self.assertEqual(telegram.weibo_text({"title": "知乎"}), "")
        self.assertEqual(telegram.weibo_desktop({"user": {"idstr": "12"}, "mblogid": "Ab"}), "https://weibo.com/12/Ab")
        self.assertEqual(telegram.weibo_desktop({"author": {}}), "")

    def test_search_returns_only_the_same_note(self):
        base = "https://www.xiaohongshu.com/search_result/"
        links = [base + "b" * 24 + "?xsec_token=B", base + "a" * 24 + "?xsec_token=A%3D&xsec_source="]
        plain = "https://www.xiaohongshu.com/explore/" + "a" * 24
        with patch.object(telegram, "search_links", return_value=links):
            self.assertEqual(telegram.search_note(plain, "标题"), plain + "?xsec_token=A%3D&xsec_source=pc_search")
        with patch.object(telegram, "search_links", return_value=links[:1]), self.assertRaisesRegex(SystemExit, "没有这条笔记"):
            telegram.search_note(plain, "标题")

    def preview(self, body, retry=False):
        page = MagicMock(text='<div class="tgme_widget_message_bubble">' + body)
        bot, post = FakeBot(), self.post(url="https://x.com/a/status/1", text="今天的公告全文在这里，请看。")
        with (patch.object(telegram.requests, "get", return_value=page), patch.object(telegram.time, "sleep"),
              patch.object(telegram, "PREVIEWS", self.folder / "previews.json")):
            return telegram.send_preview(bot, post, 9, retry), bot, post

    def test_site_without_preview_is_not_tried_again(self):
        good = '<div class="link_preview_title">今天的公告全文在这里</div>'
        self.assertEqual(len(self.preview("")[1].calls), 2)
        self.assertEqual(self.preview(good)[1].calls, [])
        self.assertEqual(self.preview(good, retry=True)[0], 1)
        self.assertEqual(len(self.preview("")[1].calls), 2)
        self.assertEqual(self.preview(good)[0], 1)  # 成功过的网站，偶尔失败不记

    def test_preview_is_kept_only_when_it_matches(self):
        box = '<div class="link_preview_title" dir="auto">{}</div>'
        number, bot, _ = self.preview(box.format("甲：今天的<b>公告</b>全文在这里…"))
        self.assertEqual((number, len(bot.calls)), (1, 1))
        self.assertEqual(bot.calls[0][1]["text"], "https://fxtwitter.com/a/status/1")
        for body, reason in ((box.format("你访问的页面不见了，请登录"), "对不上"), ("", "没有生成")):
            number, bot, post = self.preview(body)
            self.assertIsNone(number)
            self.assertEqual([call[0] for call in bot.calls], ["sendMessage", "deleteMessage"])
            self.assertEqual(bot.calls[1][1]["message_id"], 1)
            self.assertIn(reason, post.notes[0])

    def test_plain_xiaohongshu_link_needs_search(self):
        with self.assertRaisesRegex(SystemExit, "--search"):
            self.run_main(self.post(url="https://www.xiaohongshu.com/explore/" + "a" * 24))

    def test_split_keeps_every_character(self):
        for text in ("段落。\n\n" * 3000, "字" * 9001, "😀" * 5000):
            parts = telegram.split_text(text, 4096)
            self.assertEqual("".join(parts), text)
            self.assertTrue(all(telegram.tg_length(part) <= 4096 for part in parts))

    def test_short_post_is_one_message(self):
        bot = FakeBot()
        self.assertEqual(telegram.send(bot, self.post(text="a < b", files=self.images(2)), "2026-12-28"), 1)
        self.assertEqual([call[0] for call in bot.calls], ["sendMediaGroup"])
        self.assertIn("a &lt; b", json.loads(bot.calls[0][1]["media"])[0]["caption"])

    def test_long_post_sends_text_first_then_replies(self):
        bot = FakeBot()
        text = "<甲>" * 3000
        self.assertEqual(telegram.send(bot, self.post(text=text, files=self.images(12)), "2026-12-28"), 1)
        self.assertEqual([call[0] for call in bot.calls],
                         ["sendMessage"] * (len(bot.calls) - 2) + ["sendMediaGroup"] * 2)
        self.assertEqual([len(call[2]) for call in bot.calls[-2:]], [10, 2])
        self.assertTrue(all(json.loads(call[1]["reply_parameters"])["message_id"] == 1 for call in bot.calls[1:]))
        sent = "".join(telegram.html.unescape(call[1]["text"]) for call in bot.calls if call[0] == "sendMessage")
        self.assertEqual(sent.count("<甲>"), 3000)
        self.assertTrue(all(telegram.tg_length(telegram.html.unescape(call[1]["text"])) <= 4096
                            for call in bot.calls if call[0] == "sendMessage"))

    def test_long_strip_goes_as_document_and_oversize_is_noted(self):
        strip = self.images(1, (10, 900))[0]
        self.assertEqual(telegram.media_kind(strip), "document")
        with patch.object(telegram, "FILE_BYTES", 10):
            bot, post = FakeBot(), self.post(text="甲", files=[strip])
            telegram.send(bot, post, "2026-12-28")
        self.assertEqual(bot.calls[0][0], "sendMessage")
        self.assertIn("没有上传", bot.calls[0][1]["text"])

    def test_token_never_printed_and_not_resent(self):
        broken = MagicMock(side_effect=requests.ConnectionError("https://api.telegram.org/bot1:SECRET/sendMessage"))
        with patch.object(telegram.requests, "post", broken), self.assertRaises(SystemExit) as stopped:
            telegram.Bot("1:SECRET", "@test").text("甲", None)
        self.assertNotIn("SECRET", str(stopped.exception))
        self.assertEqual(broken.call_count, 1)

    def run_main(self, post, *options):
        with (patch.object(telegram, "LEDGER", self.folder / "ledger.json"),
              patch.object(telegram, "parse_with_parsehub", return_value=post) as parse,
              patch.object(telegram, "secrets_folder", return_value=self.folder),
              patch.object(telegram, "send_preview", return_value=None),
              patch.object(telegram, "Bot", return_value=FakeBot()), patch.object(telegram, "machine_lock"),
              patch.object(sys, "argv", ["telegram.py", post.url, *options]), redirect_stdout(io.StringIO()) as out):
            telegram.main()
        return out.getvalue(), parse.called

    def test_second_run_reuses_the_link(self):
        (self.folder / "token.env").write_text("TELEGRAM_BOT_TOKEN='1:SECRET'\n")
        (self.folder / "telegram.env").write_text(f"TOKEN_FILE={self.folder / 'token.env'}\nCHANNEL=@test\n")
        self.assertIn("https://t.me/test/1", self.run_main(self.post(text="甲"))[0])
        out, parsed = self.run_main(self.post(text="甲"))
        self.assertIn("已经存过：https://t.me/test/1", out)
        self.assertFalse(parsed)

    def test_private_number_stops_without_printing_it(self):
        with self.assertRaises(SystemExit) as stopped:
            self.run_main(self.post(text="电话13800138000。"))
        self.assertNotIn("13800138000", str(stopped.exception))
        self.assertFalse((self.folder / "ledger.json").exists())


if __name__ == "__main__":
    unittest.main()
