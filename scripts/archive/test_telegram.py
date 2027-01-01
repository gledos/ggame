# /// script
# requires-python = ">=3.12"
# dependencies = ["requests>=2.32", "pillow>=11", "zhconv>=1.4", "ruamel.yaml>=0.18"]
# ///
"""离线运行：uv run scripts/archive/test_telegram.py"""
import asyncio
import io
import json
import re
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch

import big_file
import parsehub_post
import requests
import telegram
from PIL import Image
from site_rules import coolapk, facebook, nga, weibo


class FakeBot(telegram.Bot):
    def __init__(self):
        super().__init__("1:SECRET", "@test")
        self.calls = []

    def call(self, method, data, files=(), optional=False):
        self.calls.append((method, data, list(files)))
        number = len(self.calls)
        return [{"message_id": number}] if method == "sendMediaGroup" else {"message_id": number}


class Telegram(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for name in ("LEDGER", "SENDING"):
            self.enterContext(patch.object(telegram, name, self.folder / f"{name}.json"))
        self.enterContext(patch.object(telegram, "machine_lock"))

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
            ("https://coolapk1s.com/feed/739?s=1", "https://www.coolapk.com/feed/739"),
            ("http://nga.178.com/read.php?tid=35&rand=2", "https://bbs.nga.cn/read.php?tid=35"),
            ("https://ngabbs.com/read.php?tid=35&pid=77&to=1", "https://bbs.nga.cn/read.php?pid=77"),
            ("https://notweibo.com/a?id=3", "https://notweibo.com/a?id=3"),
        ):
            self.assertEqual(telegram.public_url(url), clean)

    def test_author_and_date(self):
        note = {"user": {"nickName": "薯"}, "time": 1698750000000}
        self.assertEqual(parsehub_post.author_and_date({"noteData": {"data": {"noteData": note}}}), ("薯", "2023-10-31 19:00"))
        detail = {"note": {"firstNoteId": "a", "noteDetailMap": {"a": {"note": note}}}}
        self.assertEqual(parsehub_post.author_and_date(detail), ("薯", "2023-10-31 19:00"))
        weibo = {"user": {"screen_name": "博"}, "created_at": "Thu May 27 19:08:31 +0800 2021"}
        self.assertEqual(parsehub_post.author_and_date(weibo), ("博", "2021-05-27 19:08"))
        self.assertEqual(parsehub_post.author_and_date({"author": {"name": "知"}, "created_time": 1698750000}), ("知", "2023-10-31 19:00"))
        self.assertEqual(parsehub_post.author_and_date({"thread": {"author": {"name_show": "吧"}, "create_time": 1698750000}}), ("吧", "2023-10-31 19:00"))
        self.assertEqual(parsehub_post.author_and_date({}), ("", ""))

    def test_weibo_keeps_repost_and_drops_link_cards(self):
        status = {"text_raw": "#话题# 甲", "page_info": {"object_type": "webpage"},
                  "retweeted_status": {"text_raw": "乙", "user": {"screen_name": "丙"}, "page_info": {"object_type": "video"}}}
        weibo.drop_link_cards(status, {"video"})
        self.assertNotIn("page_info", status)
        self.assertIn("page_info", status["retweeted_status"])
        self.assertEqual(weibo.weibo_text(status), "#话题# 甲\n\n转发 丙：\n乙")
        self.assertEqual(weibo.weibo_text({"title": "知乎"}), "")
        self.assertEqual(weibo.weibo_desktop({"user": {"idstr": "12"}, "mblogid": "Ab"}), "https://weibo.com/12/Ab")
        self.assertEqual(weibo.weibo_desktop({"author": {}}), "")

    GOOD = '<div class="link_preview_title" dir="auto">甲：今天的<b>公告</b>全文在这里…</div>'
    LOGIN = '<div class="link_preview_title">你访问的页面不见了，请登录</div>'

    def previews(self, *bodies):
        """依次作为频道网页的内容，最后一个一直重复。"""
        pages = [MagicMock(text='<div class="tgme_widget_message_bubble">' + body) for body in bodies]
        self.enterContext(patch.object(telegram.requests, "get", side_effect=lambda *_a, **_k: pages.pop(0) if len(pages) > 1 else pages[0]))
        self.enterContext(patch.object(telegram.time, "sleep"))
        for name in ("PREVIEWS", "PENDING"):
            self.enterContext(patch.object(telegram, name, self.folder / f"{name}.json"))

    def one_preview(self, retry=False):
        bot = FakeBot()
        post = self.post(preview="https://mirror.example/1", text="今天的公告全文在这里，请看。")
        return telegram.send_preview(bot, post, 9, retry), [call[0] for call in bot.calls], post

    def due(self):
        """把等待中的都改成已经到时间，重试一轮。"""
        waiting = telegram.read_json(telegram.PENDING)
        telegram.write_json(telegram.PENDING, {key: item | {"next": 0} for key, item in waiting.items()})
        bot = FakeBot()
        with redirect_stdout(io.StringIO()):
            telegram.retry_previews(bot)
        return bot.calls

    def test_matching_preview_is_kept(self):
        self.previews(self.GOOD)
        number, calls, _ = self.one_preview()
        self.assertEqual((number, calls), (1, ["sendMessage"]))
        self.assertEqual(telegram.read_json(telegram.PREVIEWS), {"mirror.example": True})

    def test_login_page_is_deleted_and_site_skipped(self):
        self.previews(self.LOGIN)
        number, calls, post = self.one_preview()
        self.assertEqual((number, calls), (None, ["sendMessage", "deleteMessage"]))
        self.assertIn("对不上", post.notes[0])
        self.assertEqual(self.one_preview()[1], [])
        self.assertEqual(self.one_preview(retry=True)[1], ["sendMessage", "deleteMessage"])

    def test_traditional_text_matches_and_nga_is_skipped(self):
        post = self.post(title="没有任何理由能为删减辩护")
        self.assertTrue(telegram.same_content("沒有任何理由能為刪減辯護", post))
        self.assertFalse(telegram.same_content("验证码", post))
        bot = FakeBot()
        self.assertIsNone(telegram.send_preview(bot, self.post(preview="https://bbs.nga.cn/read.php?tid=1"), 9))
        self.assertEqual(bot.calls, [])

    def test_late_preview_is_refetched_by_editing(self):
        self.previews(*[""] * 6, self.GOOD)
        number, calls, _ = self.one_preview()
        self.assertEqual((number, calls), (1, ["sendMessage"]))
        edited = self.due()
        self.assertEqual([call[0] for call in edited], ["editMessageText"])
        self.assertEqual(edited[0][1]["text"], "https://mirror.example/1")
        self.assertIn("preview=1", edited[0][1]["link_preview_options"])
        self.assertEqual(telegram.read_json(telegram.PENDING), {})
        self.assertEqual(telegram.read_json(telegram.PREVIEWS), {"mirror.example": True})

    def test_site_is_dropped_only_after_several_posts(self):
        self.previews("")
        for count in (1, 2, False):
            self.assertEqual(self.one_preview()[1], ["sendMessage"])
            for _ in telegram.RETRY_AFTER:
                calls = self.due()
            self.assertEqual(calls[-1][0], "deleteMessage")
            self.assertIs(telegram.read_json(telegram.PREVIEWS)["mirror.example"] is False, count is False)
        self.assertEqual(self.one_preview()[1], [])

    def test_site_that_worked_before_is_never_dropped(self):
        self.previews("")
        telegram.write_json(telegram.PREVIEWS, {"mirror.example": True})
        for _ in range(4):
            self.assertEqual(self.one_preview()[1], ["sendMessage"])
            for _ in telegram.RETRY_AFTER:
                self.due()
        self.assertEqual(telegram.read_json(telegram.PREVIEWS), {"mirror.example": True})

    def test_coolapk_and_facebook_pages(self):
        feed = {"username": "甲", "dateline": 1698750000, "message": '<a href="/t/x">#话题#</a>\n一 &lt; 二', "picArr": [], "message_raw_output": "[]"}
        page = '<script id="__NEXT_DATA__" type="application/json">' + json.dumps({"props": {"pageProps": {"feed": feed}}}) + "</script>"
        with patch.object(telegram.requests, "get", return_value=MagicMock(text=page)):
            post = coolapk.post("https://coolapk1s.com/feed/7", self.folder)
        self.assertEqual((post.url, post.author, post.date, post.text), ("https://www.coolapk.com/feed/7", "甲", "2023-10-31 19:00", "#话题#\n一 < 二"))
        page = ('<meta property="og:title" content="碧藍"/><meta property="og:description" content="第一行\n&quot;第二行&quot;"/>'
                '<meta property="og:site_name" content="facebed\n⌚ 2020/04/03 23:52:04 UTC+07"/>')
        with patch.object(telegram.requests, "get", return_value=MagicMock(text=page)):
            post = facebook.post("https://www.facebook.com/a/posts/1", self.folder)
        self.assertEqual((post.author, post.date, post.text), ("碧藍", "2020-04-04 00:52", '第一行\n"第二行"'))

    def test_plain_xiaohongshu_link_is_refused(self):
        with self.assertRaisesRegex(SystemExit, "xsec_token"):
            self.run_main(self.post(url="https://www.xiaohongshu.com/explore/" + "a" * 24))

    def test_nga_code_becomes_plain_text(self):
        text = "[quote][b]甲[/b]：一[/quote]二[s:ac:晕]<br/>[img]./a.jpg[/img][url=https://e.org]链接[/url] a &lt; b [国服相关]"
        self.assertEqual(nga.plain(text), "引用：甲：一\n二[晕]\n〔图〕链接（https://e.org） a < b [国服相关]")

    def test_nga_reads_the_first_floor_and_reports_deleted_posts(self):
        def read(data):
            reply = MagicMock(content=json.dumps({"data": data}, ensure_ascii=False).encode("gb18030"), status_code=200)
            with (patch("post.chrome_cookies", return_value={"ngaPassportCid": "x"}), patch("post.download_in_chrome") as get,
                  patch.object(telegram.requests, "get", return_value=reply)):
                return nga.post("https://ngabbs.com/read.php?tid=35", self.folder), get.call_args.args[2]
        floor = {"authorid": 5, "subject": "题", "postdate": "2021-01-28 16:52", "lou": 0, "content": "文", "attachs": [{"attachurl": "m/a.png", "type": "img"}]}
        post, files = read({"__U": {"5": {"username": "甲"}}, "__R": [floor]})
        self.assertEqual((post.title, post.author, post.date, post.text), ("题", "甲", "2021-01-28 16:52", "文"))
        self.assertEqual(files, [("https://img.nga.cn/attachments/m/a.png", ".png")])
        with self.assertRaisesRegex(SystemExit, "帖子被删除"):
            read({"__MESSAGE": [62, "帖子被删除", "", 403]})

    def test_split_keeps_every_character(self):
        for text in ("段落。\n\n" * 3000, "字" * 9001, "😀" * 5000):
            parts = telegram.split_text(text, 4096)
            self.assertEqual("".join(parts), text)
            self.assertTrue(all(telegram.tg_length(part) <= 4096 for part in parts))

    def test_mentions_link_to_the_original_site(self):
        weibo, x, other = "https://m.weibo.cn/detail/1", "https://x.com/a/status/1", "https://example.org/1"
        for url, text, marks in (
            (weibo, "转发@abc：好//@a_b-1://@中文名abc:", {"@abc": "https://weibo.com/n/abc", "@a_b-1": "https://weibo.com/n/a_b-1",
                                                     "@中文名abc": "https://weibo.com/n/%E4%B8%AD%E6%96%87%E5%90%8Dabc"}),
            (x, "甲（@abc）谢谢@d_e转发 @fg.", {"@abc": "https://x.com/abc", "@d_e": "https://x.com/d_e", "@fg": "https://x.com/fg"}),
            ("https://twitter.com/a/status/1", "@abc", {"@abc": "https://x.com/abc"}),
            (x, "@sixteen_letters_ 被截断的 @abc… @abd...", {"@sixteen_letters_": "", "@abc": "", "@abd": ""}),
            (x, "@me.bsky.social 和 @me@mastodon.social", {"@me.bsky.social": "https://bsky.app/profile/me.bsky.social",
                                                          "@me@mastodon.social": "https://mastodon.social/@me"}),
            ("https://bsky.app/profile/a/post/1", "@jay.bsky.team @abc", {"@jay.bsky.team": "https://bsky.app/profile/jay.bsky.team", "@abc": ""}),
            ("https://www.threads.com/@a/post/1", "@a.b.", {"@a.b": "https://www.threads.com/@a.b"}),
            ("https://www.instagram.com/p/1", "@a.b", {"@a.b": "https://www.instagram.com/a.b/"}),
            ("https://www.youtube.com/watch?v=1", "@a-b", {"@a-b": "https://www.youtube.com/@a-b"}),
            ("https://github.com/a/b", "@a-b", {"@a-b": "https://github.com/a-b"}),
            ("https://www.v2ex.com/t/1", "@abc", {"@abc": "https://www.v2ex.com/member/abc"}),
            ("https://misskey.io/notes/1", "@abc", {"@abc": "https://misskey.io/@abc"}),
            (other, "//@abc: @中文名", {"@abc": ""}),
            (x, "https://t.cn/A6x转发@abc", {"@abc": "https://x.com/abc"}),
            *((url, text, {}) for url in (weibo, x, other) for text in (
                "联系a.b+c@example.com，或 x-y@mail.example.co.uk", "mailto:a@example.com", "icon@2x.png、5 @ 3",
                "https://www.youtube.com/@abc youtube.com/@abc https://a:b@example.com/?q=@abc")),
        ):
            with self.subTest(url=url, text=text):
                marked = telegram.markup(text, url)
                found = {name or code: link for link, name, code in re.findall('<a href="(.*?)">(.*?)</a>|<code>(.*?)</code>', marked)}
                self.assertEqual(found, marks)
                self.assertEqual(telegram.plain(marked), text)
                self.assertEqual(telegram.tg_length(telegram.plain(marked)), telegram.tg_length(text))
        self.assertEqual(telegram.markup("a<b @abc & c", other, "b"), "<b>a&lt;b </b><code>@abc</code><b> &amp; c</b>")

    def test_mentions_everywhere_in_a_post(self):
        bot = FakeBot()
        telegram.send(bot, self.post(title="题 @t1", author="甲 @a1", text="@b1\n" + "字" * 5000 + "\n@c1"), "2026-12-28")
        sent = "".join(call[1]["text"] for call in bot.calls)
        self.assertEqual(re.findall('<a href="https://weibo.com/n/.*?">(.*?)</a>', sent), ["@t1", "@a1", "@b1", "@c1"])
        self.assertTrue(all(telegram.tg_length(telegram.plain(call[1]["text"])) <= 4096 for call in bot.calls))

    def test_split_does_not_cut_a_name(self):
        text = "字" * 4090 + "@abcdefghij 好"
        self.assertEqual(telegram.split_text(text, 4096), ["字" * 4090, "@abcdefghij 好"])

    def test_broken_images_are_dropped(self):
        good, bad = self.images(2)
        bad.write_bytes(b"<script>")
        self.assertEqual(parsehub_post.drop_broken([good, bad]), ([good], 1))

    def test_messages_are_silent(self):
        reply = MagicMock(json=lambda: {"ok": True, "result": {"message_id": 1}})
        with patch.object(telegram.requests, "post", return_value=reply) as post:
            bot = telegram.Bot("1:SECRET", "@test")
            bot.text("甲", None)
            bot.call("deleteMessage", {"message_id": 1})
        self.assertEqual([call.kwargs["data"].get("disable_notification") for call in post.call_args_list], ["true", None])

    def test_big_files_follow_the_text(self):
        big = self.folder / "a.mp4"
        big.write_bytes(b"0" * 11)
        for api, sent in ((None, 0), ((1, "h"), 1)):
            bot, post = FakeBot(), self.post(text="甲", files=[big])
            bot.big_file = MagicMock()
            with patch.object(telegram, "FILE_BYTES", 10):
                bot.limit = 100 if api else 10
                first = telegram.send(bot, post, "2026-12-28")
                self.assertTrue(telegram.send_big(bot, post, first))
            self.assertEqual(bot.big_file.call_count, sent)
            self.assertEqual("没有上传" in bot.calls[0][1]["text"], not sent)
            if sent:
                bot.big_file.assert_called_with(big, 1)

    def test_failed_big_file_hides_the_reason(self):
        big = self.folder / "a.mp4"
        big.write_bytes(b"0" * 11)
        bot, post = FakeBot(), self.post(files=[big])
        bot.limit, bot.big_file = 100, MagicMock(side_effect=ValueError("SECRET"))
        with patch.object(telegram, "FILE_BYTES", 10):
            self.assertFalse(telegram.send_big(bot, post, 1))
        self.assertIn("--big-files", post.notes[0])
        self.assertNotIn("SECRET", post.notes[0])

    def test_big_file_gives_up_when_stuck(self):
        with patch.object(big_file, "STALL", 0.05), self.assertRaises(TimeoutError):
            asyncio.run(big_file.until_stalled(asyncio.sleep(30), [time.monotonic()]))

    def test_big_file_parts_are_complete(self):
        types = MagicMock(InputFileBig=lambda *values: values)
        calls = MagicMock(SaveBigFilePartRequest=lambda *values: values)
        path, got = self.folder / "a.mp4", {}
        path.write_bytes(bytes(range(256)) * 41)

        async def client(request):
            await asyncio.sleep(0)
            got[request[1]] = request[3]
            return True

        with (patch.object(big_file, "part_size", return_value=1000), patch.dict(sys.modules, {"telethon.tl.types": types, "telethon.tl.functions.upload": calls})):
            _, count, name = asyncio.run(big_file.upload([client] * 2, path, lambda *_: None))
        self.assertEqual((count, name, sorted(got)), (11, "a.mp4", list(range(11))))
        for size in (1, 524_288_001, big_file.LIMIT):
            self.assertLessEqual(size, big_file.part_size(size) * big_file.PARTS)
        self.assertEqual(b"".join(got[i] for i in range(count)), path.read_bytes())

    def test_big_files_are_sent_before_cleanup(self):
        big = self.folder / "a.mp4"
        big.write_bytes(b"0" * 11)
        bot = FakeBot()
        bot.limit, seen = 100, []
        bot.big_file = lambda path, first: seen.append((path.exists(), first))
        (self.folder / "token.env").write_text("TELEGRAM_BOT_TOKEN='1:SECRET'\n")
        (self.folder / "telegram.env").write_text(f"TOKEN_FILE={self.folder / 'token.env'}\nCHANNEL=@test\n")
        with patch.object(telegram, "FILE_BYTES", 10):
            self.run_main(self.post(text="甲", files=[big]), bot=bot)
            self.assertEqual(seen, [(True, 1)])
            self.run_main(self.post(text="甲", files=[big]), "--big-files", bot=bot)
        self.assertEqual(seen, [(True, 1)] * 2)

    def test_big_files_wait_for_geph(self):
        big = self.folder / "a.mp4"
        big.write_bytes(b"0" * (telegram.PHOTO_BYTES + 1))
        with patch.object(telegram, "geph_proxy", return_value=None), self.assertRaises(SystemExit) as stopped:
            self.run_main(self.post(text="甲", files=[big]))
        self.assertIn("迷雾通没开", str(stopped.exception))

    def test_requests_go_through_geph(self):
        reply = MagicMock(json=lambda: {"ok": True, "result": {"message_id": 1}})
        with (patch.object(telegram.requests, "post", return_value=reply) as post,
              patch.object(telegram.socket, "create_connection")):
            telegram.Bot("1:SECRET", "@test").text("甲", None)
        self.assertEqual(post.call_args.kwargs["proxies"]["https"], "socks5h://127.0.0.1:9909")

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

    def test_marker_stays_only_when_something_may_be_out(self):
        refused = MagicMock(json=lambda: {"ok": False, "description": "Bad Request"})
        ok = MagicMock(json=lambda: {"ok": True, "result": {"message_id": 1}})
        long = self.post(text="甲" * 5000)  # 要发两条
        for replies, kept in (([refused], False), ([ok, refused], True), ([requests.Timeout()], True)):
            telegram.write_json(telegram.SENDING, {})
            with patch.object(telegram.requests, "post", side_effect=replies), self.assertRaises(SystemExit):
                telegram.send_once(telegram.Bot("1:SECRET", "@test"), long, False)
            self.assertEqual(long.url in telegram.read_json(telegram.SENDING), kept)
            self.assertEqual(telegram.read_json(telegram.LEDGER), {})
        link, _ = telegram.send_once(FakeBot(), long, True)
        self.assertEqual((telegram.read_json(telegram.LEDGER), telegram.read_json(telegram.SENDING)), ({long.url: link}, {}))

    def test_one_failed_retry_does_not_stop_the_rest(self):
        self.previews("")
        item = {"link": "https://mirror.example/1", "title": "", "text": "甲", "tries": 0, "next": 0}
        telegram.write_json(telegram.PENDING, {"1": item, "2": item})
        bot = FakeBot()
        with patch.object(bot, "call", side_effect=[SystemExit("没有收到回复"), None]) as call, redirect_stdout(io.StringIO()):
            telegram.retry_previews(bot)
        self.assertEqual(call.call_count, 2)
        self.assertTrue(all(one["tries"] == 1 and one["next"] > 0 for one in telegram.read_json(telegram.PENDING).values()))

    def run_main(self, post, *options, bot=None):
        with (patch.object(telegram, "parse_with_parsehub", return_value=post) as parse,
              patch.object(telegram, "secrets_folder", return_value=self.folder),
              patch.object(telegram, "send_preview", return_value=None), patch.object(telegram, "PENDING", self.folder / "pending.json"),
              patch.object(telegram, "Bot", return_value=bot or FakeBot()),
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
